# Chapter 1. Why compute matters


Every AI workload is limited either by arithmetic or by data movement, and the roofline model tells you which in one line of algebra. Most large-model inference on modern chips is limited by memory bandwidth, not by FLOPs, which is why so much of this book is about moving fewer bytes.

## 1.1 Counting the work

A dense layer that multiplies an M×K matrix by a K×N matrix performs M·K·N multiply-accumulates, which is 2·M·K·N FLOP. For transformer language models, two approximations from the scaling-law literature are accurate enough for planning (Kaplan et al., 2020):

$$
C_{\text{train}} \approx 6\,N\,D \qquad C_{\text{infer}} \approx 2\,N \ \text{FLOP per generated token}
$$


Here N is the number of parameters and D is the number of training tokens. The factor 6 is 2 for the forward pass plus 4 for the backward pass. Attention adds a term that grows with context length; it is small for short contexts and dominant for very long ones.

## 1.2 Counting the bytes

The second quantity is bytes moved between memory levels. The key ratio is arithmetic intensity:

$$
I = \frac{\text{FLOP performed}}{\text{bytes moved from memory}}
$$


For the M×K by K×N matrix multiply with b bytes per element, if each matrix is read or written once:

$$
I_{\text{matmul}} = \frac{2MKN}{b\,(MK + KN + MN)}
$$


Large square matrices have high intensity (it grows with the dimension). A matrix-vector product (N = 1) has intensity near 2/b, about 1 FLOP per byte at 16-bit precision. That single fact explains why generating one token at a time is slow.

## 1.3 The roofline model

The roofline model (Williams, Waterman and Patterson, 2009) bounds attainable throughput by the lower of two ceilings:

$$
P_{\text{attainable}} = \min\left(P_{\text{peak}},\; I \times B_{\text{mem}}\right) \qquad I^{*} = \frac{P_{\text{peak}}}{B_{\text{mem}}}
$$


The ridge point I\* is the intensity at which a kernel stops being memory-bound. Below it, buying more FLOPs does nothing; only more bandwidth or fewer bytes helps. Above it, the kernel is compute-bound. Real chips have several rooflines, one per memory level (registers, shared memory, L2 cache, HBM, host memory, network), and one compute ceiling per numeric format.

| Chip (2025 to 2026) | Dense FP8 peak | Memory bandwidth | Ridge point I\* |
| --- | --- | --- | --- |
| NVIDIA Blackwell Ultra (GB300, per GPU) | about 5 PFLOP/s | about 8 TB/s | about 625 FLOP/byte |
| Google TPU7x Ironwood (per chip) | 4.614 PFLOP/s | 7.38 TB/s | about 625 FLOP/byte |
| NVIDIA Rubin (per GPU) | 17.5 PFLOP/s | 19.2 TB/s | about 911 FLOP/byte |

GB300 per-GPU values are derived by dividing NVIDIA’s NVL72 rack figures by 72 and halving the sparse FP8 number; the other rows use vendor per-chip figures. Sources are listed in Chapter 13. The trend is clear: compute is growing faster than bandwidth, so ridge points keep rising and more workloads fall under the memory roof (Gholami et al., 2024, call this the memory wall).

## 1.4 Worked calculation: decode speed

A 70-billion-parameter model stored in FP8 occupies about 70 GB. At batch size 1, every generated token must read all weights once. On one GPU with 8 TB/s of HBM bandwidth:

$$
\text{tokens/s} \le \frac{B_{\text{mem}}}{N\,b} = \frac{8\times10^{12}\ \text{B/s}}{70\times10^{9}\times 1\ \text{B}} \approx 114
$$


The compute needed is only 2 × 70 × 10^9 × 114 ≈ 16 TFLOP/s, about 0.3% of the chip’s FP8 peak. The arithmetic units are idle more than 99% of the time. Batching B requests reuses each weight B times, raising intensity to roughly 2B/b FLOP per byte. Even a batch of 64 (intensity about 128) stays well under the ridge point of about 625, and the KV cache (Chapter 8) adds bytes per request that batching cannot amortize. This is the economic core of LLM serving.

## 1.5 Worked calculation: training time

Training a 70-billion-parameter model on 15 trillion tokens costs:

$$
C = 6 \times 70\times10^{9} \times 15\times10^{12} = 6.3\times10^{24}\ \text{FLOP}
$$


Assume GPUs with 2.5 PFLOP/s dense BF16 running at 40% model FLOPs utilization (MFU, achieved model FLOPs divided by peak), giving 1 PFLOP/s effective per GPU:

$$
\frac{6.3\times10^{24}}{10^{15}} = 6.3\times10^{9}\ \text{GPU-seconds} \approx 1.75\ \text{million GPU-hours}
$$


On 8,192 GPUs that is about 214 hours, roughly 9 days, before restarts and failures. MFU of 35 to 50% is typical for well-tuned large training runs; reaching it is the subject of Chapters 6 and 7.

## 1.6 Memory capacity

Capacity decides whether a model fits at all. Mixed-precision training with the Adam optimizer needs about 16 bytes per parameter for weights, gradients and optimizer state, before activations (Rajbhandari et al., 2020). A 70-billion-parameter model therefore needs about 1.1 TB of state, which is why training is always spread across many chips. For inference, weights alone need N × b bytes: 140 GB in BF16, 70 GB in FP8, 35 GB in 4-bit.

## 1.7 Energy follows bytes

Moving data costs far more energy than computing on it. Figures for a 45 nm process, widely cited from Horowitz (2014) by Han et al. (2016), make the point:

| Operation (45 nm) | Energy |
| --- | --- |
| 32-bit integer add | 0.1 pJ |
| 32-bit float multiply | 3.7 pJ |
| 32-bit read from small SRAM cache | 5 pJ |
| 32-bit read from off-chip DRAM | 640 pJ |

Absolute values have fallen with newer processes, but the ratio of roughly 100× or more between a DRAM access and an arithmetic operation has persisted. Every efficiency technique in this book (data reuse, low precision, compression, keeping data on chip) is ultimately a way to avoid that 640 pJ.

## Summary

- Training costs about 6ND FLOP; inference about 2N FLOP per token.
- Arithmetic intensity (FLOP per byte) against the chip’s ridge point tells you whether you are compute-bound or memory-bound.
- Single-stream LLM decoding is deeply memory-bound; batching, quantization and caching are the levers.
- Data movement dominates energy as well as time.

## Exercises

1. A phone NPU offers 45 TOPS INT8 and 77 GB/s of memory bandwidth. What is its ridge point, and what is the decode-speed ceiling for a 3-billion-parameter model at 4 bits per weight?
2. Recompute the training-time example at 25% MFU. How many more GPU-hours does it take?

## Reading list

- Williams, Waterman and Patterson (2009). Roofline: an insightful visual performance model for multicore architectures. Communications of the ACM 52(4).
- Kaplan et al. (2020). Scaling Laws for Neural Language Models. arXiv:2001.08361.
- Gholami et al. (2024). AI and Memory Wall. IEEE Micro.
- Rajbhandari et al. (2020). ZeRO: Memory Optimizations Toward Training Trillion Parameter Models. SC20.
- Horowitz (2014). Computing’s energy problem (and what we can do about it). ISSCC 2014.
- Han, Mao and Dally (2016). Deep Compression: Compressing Deep Neural Networks with Pruning, Trained Quantization and Huffman Coding. ICLR 2016.
