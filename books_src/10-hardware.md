# AI Hardware and Efficient On-Device AI

Dec 19, 2026 · @Mark Gidley

## Preface

AI capability is bounded by three physical quantities: how many arithmetic operations a chip can do per second, how many bytes it can move per second, and how many joules each of those costs. This book teaches you to reason with those three numbers, from a 1,000-watt data-center GPU down to a smart-glasses chip that must stay under about a watt.

### Who this book is for

- Engineers and researchers specializing in AI who need to choose hardware, estimate cost and latency, or make models run faster.
- Product builders shipping AI on phones, laptops, robots and wearables, where power and heat decide what is possible.
- Readers of the companion volumes (The AI Specialist’s Handbook, Mathematics for AI, Building AI Systems, Large Language Models in Depth) who want the hardware layer underneath.

You need comfortable algebra, basic linear algebra (matrix multiplication), and a working idea of how a neural network runs. No circuit design is assumed.

### How to use it

1. Chapters 1 to 3 are the core. Read them in order: they give you the roofline model and numeric formats that every later chapter uses.
2. Chapters 4 to 7 cover the hardware and software stack: accelerators, phone and laptop NPUs, data-center scale, and the kernels and compilers that make chips useful.
3. Chapters 8 to 11 are about efficiency and the edge: compression, small models, deployment frameworks, and wearables including AR glasses.
4. Chapters 12 to 14 widen the view: energy and environment, the 2026 chip industry, and future computing paradigms.

Each chapter ends with a summary, exercises where useful, and a reading list. Appendix A collects every formula on one page.

### Conventions

- FLOP means one floating-point operation; FLOP/s (or FLOPS) means operations per second. A multiply-accumulate (MAC) counts as 2 FLOP.
- TOPS means tera (10^12) operations per second, usually integer. Prefixes are decimal: 1 PFLOP/s = 10^15 FLOP/s. Memory capacity follows vendor usage (GB or GiB as stated).
- Vendor peak figures are labelled sparse or dense. Sparse figures assume 2:4 structured sparsity and are double the dense figure; real workloads rarely reach either.
- Worked calculations show every step so you can redo them with new numbers.

### How facts were checked

Hardware moves fast, so every 2025 to 2026 specification in this book was taken from the vendor’s own product page, datasheet, press release, or a named technical outlet, read in December 2026. Where sources disagree, both values are given and the disagreement is flagged. Classic results are cited to the original peer-reviewed paper or preprint. Estimates and rules of thumb are labelled as such. Appendix D lists what could not be fully verified.

## Chapter 1. Why compute matters

Every AI workload is limited either by arithmetic or by data movement, and the roofline model tells you which in one line of algebra. Most large-model inference on modern chips is limited by memory bandwidth, not by FLOPs, which is why so much of this book is about moving fewer bytes.

### 1.1 Counting the work

A dense layer that multiplies an M×K matrix by a K×N matrix performs M·K·N multiply-accumulates, which is 2·M·K·N FLOP. For transformer language models, two approximations from the scaling-law literature are accurate enough for planning (Kaplan et al., 2020):

```latex
C_{\text{train}} \approx 6\,N\,D \qquad C_{\text{infer}} \approx 2\,N \ \text{FLOP per generated token}
```

Here N is the number of parameters and D is the number of training tokens. The factor 6 is 2 for the forward pass plus 4 for the backward pass. Attention adds a term that grows with context length; it is small for short contexts and dominant for very long ones.

### 1.2 Counting the bytes

The second quantity is bytes moved between memory levels. The key ratio is arithmetic intensity:

```latex
I = \frac{\text{FLOP performed}}{\text{bytes moved from memory}}
```

For the M×K by K×N matrix multiply with b bytes per element, if each matrix is read or written once:

```latex
I_{\text{matmul}} = \frac{2MKN}{b\,(MK + KN + MN)}
```

Large square matrices have high intensity (it grows with the dimension). A matrix-vector product (N = 1) has intensity near 2/b, about 1 FLOP per byte at 16-bit precision. That single fact explains why generating one token at a time is slow.

### 1.3 The roofline model

The roofline model (Williams, Waterman and Patterson, 2009) bounds attainable throughput by the lower of two ceilings:

```latex
P_{\text{attainable}} = \min\left(P_{\text{peak}},\; I \times B_{\text{mem}}\right) \qquad I^{*} = \frac{P_{\text{peak}}}{B_{\text{mem}}}
```

The ridge point I\* is the intensity at which a kernel stops being memory-bound. Below it, buying more FLOPs does nothing; only more bandwidth or fewer bytes helps. Above it, the kernel is compute-bound. Real chips have several rooflines, one per memory level (registers, shared memory, L2 cache, HBM, host memory, network), and one compute ceiling per numeric format.

| Chip (2025 to 2026) | Dense FP8 peak | Memory bandwidth | Ridge point I\* |
| --- | --- | --- | --- |
| NVIDIA Blackwell Ultra (GB300, per GPU) | about 5 PFLOP/s | about 8 TB/s | about 625 FLOP/byte |
| Google TPU7x Ironwood (per chip) | 4.614 PFLOP/s | 7.38 TB/s | about 625 FLOP/byte |
| NVIDIA Rubin (per GPU) | 17.5 PFLOP/s | 19.2 TB/s | about 911 FLOP/byte |

GB300 per-GPU values are derived by dividing NVIDIA’s NVL72 rack figures by 72 and halving the sparse FP8 number; the other rows use vendor per-chip figures. Sources are listed in Chapter 13. The trend is clear: compute is growing faster than bandwidth, so ridge points keep rising and more workloads fall under the memory roof (Gholami et al., 2024, call this the memory wall).

### 1.4 Worked calculation: decode speed

A 70-billion-parameter model stored in FP8 occupies about 70 GB. At batch size 1, every generated token must read all weights once. On one GPU with 8 TB/s of HBM bandwidth:

```latex
\text{tokens/s} \le \frac{B_{\text{mem}}}{N\,b} = \frac{8\times10^{12}\ \text{B/s}}{70\times10^{9}\times 1\ \text{B}} \approx 114
```

The compute needed is only 2 × 70 × 10^9 × 114 ≈ 16 TFLOP/s, about 0.3% of the chip’s FP8 peak. The arithmetic units are idle more than 99% of the time. Batching B requests reuses each weight B times, raising intensity to roughly 2B/b FLOP per byte. Even a batch of 64 (intensity about 128) stays well under the ridge point of about 625, and the KV cache (Chapter 8) adds bytes per request that batching cannot amortize. This is the economic core of LLM serving.

### 1.5 Worked calculation: training time

Training a 70-billion-parameter model on 15 trillion tokens costs:

```latex
C = 6 \times 70\times10^{9} \times 15\times10^{12} = 6.3\times10^{24}\ \text{FLOP}
```

Assume GPUs with 2.5 PFLOP/s dense BF16 running at 40% model FLOPs utilization (MFU, achieved model FLOPs divided by peak), giving 1 PFLOP/s effective per GPU:

```latex
\frac{6.3\times10^{24}}{10^{15}} = 6.3\times10^{9}\ \text{GPU-seconds} \approx 1.75\ \text{million GPU-hours}
```

On 8,192 GPUs that is about 214 hours, roughly 9 days, before restarts and failures. MFU of 35 to 50% is typical for well-tuned large training runs; reaching it is the subject of Chapters 6 and 7.

### 1.6 Memory capacity

Capacity decides whether a model fits at all. Mixed-precision training with the Adam optimizer needs about 16 bytes per parameter for weights, gradients and optimizer state, before activations (Rajbhandari et al., 2020). A 70-billion-parameter model therefore needs about 1.1 TB of state, which is why training is always spread across many chips. For inference, weights alone need N × b bytes: 140 GB in BF16, 70 GB in FP8, 35 GB in 4-bit.

### 1.7 Energy follows bytes

Moving data costs far more energy than computing on it. Figures for a 45 nm process, widely cited from Horowitz (2014) by Han et al. (2016), make the point:

| Operation (45 nm) | Energy |
| --- | --- |
| 32-bit integer add | 0.1 pJ |
| 32-bit float multiply | 3.7 pJ |
| 32-bit read from small SRAM cache | 5 pJ |
| 32-bit read from off-chip DRAM | 640 pJ |

Absolute values have fallen with newer processes, but the ratio of roughly 100× or more between a DRAM access and an arithmetic operation has persisted. Every efficiency technique in this book (data reuse, low precision, compression, keeping data on chip) is ultimately a way to avoid that 640 pJ.

### Summary

- Training costs about 6ND FLOP; inference about 2N FLOP per token.
- Arithmetic intensity (FLOP per byte) against the chip’s ridge point tells you whether you are compute-bound or memory-bound.
- Single-stream LLM decoding is deeply memory-bound; batching, quantization and caching are the levers.
- Data movement dominates energy as well as time.

### Exercises

1. A phone NPU offers 45 TOPS INT8 and 77 GB/s of memory bandwidth. What is its ridge point, and what is the decode-speed ceiling for a 3-billion-parameter model at 4 bits per weight?
2. Recompute the training-time example at 25% MFU. How many more GPU-hours does it take?

### Reading list

- Williams, Waterman and Patterson (2009). Roofline: an insightful visual performance model for multicore architectures. Communications of the ACM 52(4).
- Kaplan et al. (2020). Scaling Laws for Neural Language Models. arXiv:2001.08361.
- Gholami et al. (2024). AI and Memory Wall. IEEE Micro.
- Rajbhandari et al. (2020). ZeRO: Memory Optimizations Toward Training Trillion Parameter Models. SC20.
- Horowitz (2014). Computing’s energy problem (and what we can do about it). ISSCC 2014.
- Han, Mao and Dally (2016). Deep Compression: Compressing Deep Neural Networks with Pruning, Trained Quantization and Huffman Coding. ICLR 2016.

## Chapter 2. CPUs and GPUs

GPUs dominate AI because neural networks are mostly large, regular matrix multiplications, and GPUs trade the CPU’s single-thread cleverness for thousands of simple lanes fed by very wide memory. Understanding how a GPU hides latency and where its memory hierarchy sits lets you predict which code will be fast.

### 2.1 What a CPU optimizes for

A CPU core is built to finish one instruction stream as fast as possible. It spends most of its transistors on branch prediction, out-of-order execution, deep cache hierarchies and high clock speeds. Server CPUs have tens to around two hundred cores. Each core also has vector (SIMD) units: AVX-512 on x86, NEON and SVE on Arm. Recent designs add matrix engines, such as Intel’s Advanced Matrix Extensions (AMX) and Arm’s Scalable Matrix Extension (SME), which make CPUs reasonable for small-batch inference and preprocessing.

CPUs still matter in AI systems. They run data loading, tokenization, orchestration and the operating system; they host the accelerators; and on laptops and servers without accelerators they run quantized models through libraries such as llama.cpp. NVIDIA’s Grace and Vera CPUs exist mainly to feed GPUs with memory bandwidth and coherent links.

### 2.2 What a GPU optimizes for

A GPU is built for throughput. It is organized as many streaming multiprocessors (SMs on NVIDIA, compute units on AMD). Each SM runs many threads grouped into warps of 32 (NVIDIA) or wavefronts of 32 or 64 (AMD) that execute the same instruction in lockstep. This is the single-instruction, multiple-thread (SIMT) model.

The central trick is latency hiding. A memory load from HBM takes hundreds of cycles. Instead of waiting, the SM switches instantly to another warp whose data is ready, because every resident warp keeps its registers on chip. Keeping enough warps resident (occupancy) and enough independent work in flight is what lets a GPU keep its arithmetic units busy.

### 2.3 The GPU memory hierarchy

The NVIDIA H100 (2022) is a useful teaching reference because its specifications are stable and widely documented:

| Level (H100 SXM) | Size | Scope | Notes |
| --- | --- | --- | --- |
| Registers | 256 KB per SM | One thread | Fastest; spills cost performance |
| Shared memory / L1 | Up to 228 KB per SM | One thread block | Programmer-managed tile buffer |
| L2 cache | 50 MB | Whole chip | Shared by all 132 SMs |
| HBM3 | 80 GB at 3.35 TB/s | Whole chip | Off-die, stacked DRAM |
| Host memory over PCIe or NVLink-C2C | Hundreds of GB | Node | Ten to a hundred times slower than HBM |

Fast kernels move a tile of data from HBM into shared memory once, reuse it many times from registers, and write results back once. FlashAttention (Chapter 7) is the canonical example.

### 2.4 High-bandwidth memory

HBM stacks 8 to 16 DRAM dies vertically, connected by through-silicon vias, and places the stack beside the processor on a silicon interposer. The very wide interface (1,024 bits per stack for HBM3 and 2,048 bits for HBM4) delivers far more bandwidth per watt than board-mounted memory. The cost is complex 2.5D packaging, such as TSMC’s CoWoS, which has been a supply bottleneck since 2023 (Chapter 13). Consumer GPUs and edge chips use GDDR or LPDDR instead: cheaper and larger per dollar, but slower.

### 2.5 Why GPUs won

Three events made the GPU the default AI processor. NVIDIA released CUDA in 2007, making GPUs programmable in a C-like language. In 2012, AlexNet was trained on two consumer GPUs and won the ImageNet competition by a wide margin (Krizhevsky, Sutskever and Hinton, 2012). From 2017, NVIDIA added tensor cores, dedicated matrix units that multiplied throughput for deep learning (Chapter 3). A software ecosystem of cuDNN, cuBLAS, NCCL and framework support followed, and that ecosystem is now as important a moat as the silicon.

### 2.6 Modern GPU design trends

- Multi-die packages: reticle limits cap a single die at roughly 800 mm², so flagship accelerators join two or more compute dies with a high-bandwidth die-to-die link. NVIDIA’s Blackwell (2024) and Rubin (2026) both use two reticle-sized GPU dies per package; AMD’s Instinct line uses many smaller chiplets.
- Memory per package keeps rising: 80 GB (H100), 288 GB (Blackwell Ultra and Rubin), 432 GB (AMD MI455X).
- Power per package keeps rising: from about 700 W (H100) to well over 1 kW, forcing liquid cooling (Chapter 6).
- Lower-precision tensor cores give the largest gains per generation (Chapter 3).

### 2.7 Unified memory on client chips

Apple silicon, Qualcomm Snapdragon X and Intel Lunar Lake and Panther Lake put CPU, GPU and NPU on one package sharing LPDDR memory. There is no copy across PCIe, and a laptop with 64 to 128 GB of unified memory can hold models that would not fit on a consumer GPU. The trade-off is bandwidth: Apple’s base M5 offers 153 GB/s (Apple, October 2025), versus several TB/s on data-center parts, so these machines are excellent for fitting large models and slower at generating tokens.

### Summary

- CPUs minimize latency for one thread; GPUs maximize throughput across thousands.
- GPUs hide memory latency by switching between resident warps.
- Performance comes from reusing data in registers and shared memory, not from raw HBM traffic.
- HBM and advanced packaging are as important to AI hardware as the compute dies.

### Reading list

- Krizhevsky, Sutskever and Hinton (2012). ImageNet Classification with Deep Convolutional Neural Networks. NeurIPS 2012.
- NVIDIA (2022). NVIDIA H100 Tensor Core GPU Architecture whitepaper.
- Hennessy and Patterson. Computer Architecture: A Quantitative Approach, 6th edition (2017), chapters on data-level parallelism and domain-specific architectures.
- Kirk, Hwu and El Hajj. Programming Massively Parallel Processors, 4th edition (2022).

## Chapter 3. Tensor cores and numeric formats

Halving the bits per number roughly doubles matrix throughput and halves memory traffic, which is why precision has fallen from 32 bits to 4 bits in a decade. The engineering challenge is keeping accuracy while doing it, and the answer has been ever finer-grained scaling.

### 3.1 Tensor cores

A tensor core is a hardware unit that performs a small matrix multiply-accumulate, D = A×B + C, as a single operation across a warp or a group of warps. Instead of one fused multiply-add per lane per cycle, it completes hundreds or thousands of multiply-adds per instruction. NVIDIA introduced them with Volta in 2017; AMD calls theirs matrix cores, Intel calls theirs XMX, and TPUs use systolic arrays to the same end (Chapter 4).

The ratio across formats is close to 2× per halving of width. NVIDIA’s GB300 NVL72 rack, for example, is rated (with sparsity) at 180 PFLOP/s TF32, 360 BF16, 720 FP8 and 1,440 FP4 (NVIDIA product page, read December 2026). Inputs are low precision; accumulation is normally FP32 to avoid losing small contributions in long sums.

### 3.2 Floating-point anatomy

A floating-point number is sign × mantissa × 2^exponent. Exponent bits set the range; mantissa bits set the precision (relative step between neighbouring values).

| Format | Sign / exponent / mantissa bits | Largest normal value | Typical use |
| --- | --- | --- | --- |
| FP32 | 1 / 8 / 23 | about 3.4 × 10^38 | Master weights, optimizer state, accumulation |
| TF32 | 1 / 8 / 10 | about 3.4 × 10^38 | NVIDIA tensor-core input for FP32 code |
| FP16 | 1 / 5 / 10 | 65,504 | Inference; training with loss scaling |
| BF16 | 1 / 8 / 7 | about 3.4 × 10^38 | Default training format since about 2020 |
| FP8 E4M3 | 1 / 4 / 3 | 448 | Weights and activations |
| FP8 E5M2 | 1 / 5 / 2 | 57,344 | Gradients (needs range) |
| FP6 E2M3 / E3M2 | 1 / 2 / 3 and 1 / 3 / 2 | 7.5 and 28 | MX block formats |
| FP4 E2M1 | 1 / 2 / 1 | 6 | Inference and, increasingly, training |

FP4 E2M1 can represent only 0, 0.5, 1, 1.5, 2, 3, 4 and 6 (and their negatives). It works only because each small block of values carries its own scale factor.

BF16 kept FP32’s 8-bit exponent and cut the mantissa, so it covers the same range and almost never overflows. That is why it displaced FP16 for training: FP16 training needs dynamic loss scaling to keep small gradients from underflowing (Micikevicius et al., 2018).

### 3.3 Integer formats and the quantization equation

Integer formats store evenly spaced values. Affine quantization maps a real value x to an integer q with a scale s and zero point z:

```latex
q = \operatorname{clip}\!\left(\operatorname{round}\!\left(\frac{x}{s}\right) + z,\; q_{\min},\; q_{\max}\right) \qquad \hat{x} = s\,(q - z)
```

For symmetric quantization z = 0 and s = max|x| / (2^(n−1) − 1). Rounding error is roughly uniform on \[−s/2, s/2\], so its variance is s²/12. One large outlier inflates s for the whole group and wastes resolution on everyone else, which motivates per-channel and per-block scales.

INT8 is the workhorse of edge NPUs. INT4 is common for LLM weights (Chapter 8). Mobile NPUs such as the Snapdragon 8 Elite Gen 5 now also accept INT2 and FP8 (Qualcomm, 2025).

### 3.4 Block scaling: MX and NVFP4

The Open Compute Project Microscaling (MX) specification groups 32 consecutive elements and gives them one shared 8-bit power-of-two scale (Rouhani et al., 2023). MXFP8, MXFP6, MXFP4 and MXINT8 are defined this way, and AMD’s MI355X and MI455X and AWS Trainium3 quote performance in MX formats.

NVIDIA’s NVFP4, introduced with Blackwell, uses smaller blocks of 16 elements with an FP8 (E4M3) scale per block plus a per-tensor FP32 scale. The finer, non-power-of-two scale tracks local magnitudes more closely, at the cost of slightly more metadata. Effective storage per value is therefore:

```latex
b_{\text{eff}} = b_{\text{elem}} + \frac{b_{\text{scale}}}{G} \qquad \text{MXFP4: } 4 + \tfrac{8}{32} = 4.25 \text{ bits} \qquad \text{NVFP4: } 4 + \tfrac{8}{16} = 4.5 \text{ bits}
```

### 3.5 Training in low precision

The recipe has evolved in steps:

1. FP32 everywhere (before 2017).
2. Mixed precision: FP16 or BF16 compute with FP32 master weights (Micikevicius et al., 2018).
3. FP8 for matrix multiplies with per-tensor scaling, using E4M3 forward and E5M2 for gradients (Micikevicius et al., 2022).
4. FP8 with fine-grained block scaling at frontier scale: DeepSeek-V3 trained with tile-wise and block-wise FP8 scaling and higher-precision accumulation (DeepSeek-AI, 2024).
5. FP4 training with block formats such as NVFP4, which NVIDIA rates separately for Rubin (35 PFLOP/s dense NVFP4 training per GPU, NVIDIA product page). Treat FP4 pretraining as an active research area: published recipes keep sensitive layers and accumulations at higher precision.

### 3.6 Choosing a format

- Training: BF16 is the safe default. FP8 is production-ready on Hopper, Blackwell, MI300-series and later parts with a tested recipe. FP4 needs care.
- Data-center inference: FP8 is near-lossless for most LLMs; FP4 and INT4 weights are standard for cost-sensitive serving after calibration.
- Edge inference: INT8 activations with INT8 or INT4 weights, because NPUs are built around integer arithmetic.
- Always measure task accuracy, not just perplexity, after changing format.

### Summary

- Each halving of bit width roughly doubles tensor-core throughput and halves bytes moved.
- Exponent bits buy range; mantissa bits buy precision; BF16 won training by keeping range.
- Block scaling (MX, NVFP4) makes 4-bit and 6-bit formats usable.
- Accumulate in FP32 and keep a few sensitive operations in higher precision.

### Reading list

- Micikevicius et al. (2018). Mixed Precision Training. ICLR 2018.
- Micikevicius et al. (2022). FP8 Formats for Deep Learning. arXiv:2209.05433.
- Rouhani et al. (2023). Microscaling Data Formats for Deep Learning. arXiv:2310.10537.
- DeepSeek-AI (2024). DeepSeek-V3 Technical Report. arXiv:2412.19437.
- Kalamkar et al. (2019). A Study of BFLOAT16 for Deep Learning Training. arXiv:1905.12322.

## Chapter 4. TPUs and other accelerators

Domain-specific accelerators win by removing everything a neural network does not need and spending the silicon on matrix units and on-chip memory. By 2026 the major alternatives to NVIDIA GPUs are Google’s TPUs, AMD’s Instinct GPUs, AWS Trainium, and a set of specialist architectures built around wafer-scale or SRAM-only designs.

### 4.1 Systolic arrays

A systolic array is a grid of multiply-accumulate cells in which data flows rhythmically from neighbour to neighbour (Kung, 1982). In a weight-stationary design, each cell holds one weight; activations stream in from one side and partial sums flow down. Each value fetched from memory is reused across a whole row or column, so the array achieves very high arithmetic intensity with short, cheap wires. The cost is flexibility: shapes that do not fill the array waste cells, and irregular operations need other units.

### 4.2 Google TPU generations

The first TPU was an inference chip deployed in 2015: a 256×256 array of 65,536 8-bit MACs giving 92 TOPS, described in Jouppi et al. (2017). Later generations added floating point for training, HBM, and a dedicated inter-chip interconnect (ICI). TPU v4 introduced optical circuit switches that reconfigure the topology of a 4,096-chip pod (Jouppi et al., 2023).

The seventh generation, Ironwood (TPU7x), is Google’s first TPU designed primarily for inference. Google Cloud’s documentation (read December 2026) lists per chip:

- 2,307 TFLOP/s BF16 and 4,614 TFLOP/s FP8 peak.
- 192 GiB HBM at 7.38 TB/s.
- 1.2 TB/s bidirectional ICI across six links; two TensorCores and four SparseCores per chip (SparseCores accelerate embedding lookups).
- Pods of up to 9,216 chips, built from 4×4×4 cubes in a 3D torus.

TPUs are programmed through XLA (Chapter 7) from JAX, PyTorch/XLA or TensorFlow, and are available only through Google Cloud.

### 4.3 Current data-center accelerators

| Accelerator | Memory | Bandwidth | Headline low-precision peak | Source |
| --- | --- | --- | --- | --- |
| NVIDIA Rubin (per GPU) | 288 GB HBM4 | 19.2 TB/s | 50 PFLOP/s NVFP4 sparse; 35 dense | NVIDIA Vera Rubin NVL72 page |
| AMD Instinct MI455X | 432 GB HBM4 | 23.3 TB/s | 40.3 PFLOP/s MXFP4 | Tom’s Hardware, July 2026 |
| NVIDIA Blackwell Ultra (GB300, per GPU) | about 288 GB HBM3E | about 8 TB/s | about 20 PFLOP/s FP4 sparse | Derived from NVIDIA GB300 NVL72 page |
| AMD Instinct MI355X | 288 GB HBM3E | 8 TB/s | 10.1 PFLOP/s MXFP4 | AMD, 2025 |
| Google TPU7x Ironwood | 192 GiB HBM | 7.38 TB/s | 4.6 PFLOP/s FP8 | Google Cloud docs |
| AWS Trainium3 | 144 GB HBM3e | 4.9 TB/s | about 2.5 PFLOP/s MXFP8 (362 PF per 144-chip UltraServer) | AWS Trn3 page |

The Trainium3 per-chip figure is the UltraServer total divided by 144. Peaks are not comparable across vendors without care: sparse versus dense, MX versus NVFP4, and boost versus sustained clocks all differ. Compare on measured benchmarks such as MLPerf (Reddi et al., 2020) and on your own workload.

### 4.4 AMD Instinct

AMD’s Instinct GPUs use chiplets: several accelerator compute dies stacked on base dies, with HBM around them. The MI355X (2025) matched NVIDIA’s 288 GB capacity; the MI455X (CDNA 5) moves the compute dies to TSMC’s 2 nm-class process with about 320 billion transistors and 432 GB of HBM4 (Tom’s Hardware, July 2026). AMD’s Helios rack joins 72 MI400-series GPUs in one coherent scale-up domain using the Ultra Accelerator Link standard (AMD, 2025). Software is ROCm, which has closed much of the gap with CUDA for mainstream PyTorch workloads.

### 4.5 AWS Trainium

Trainium is Amazon’s training and inference chip, programmed through the Neuron SDK. Trainium3 is AWS’s first 3 nm AI chip. A Trn3 UltraServer links up to 144 chips through NeuronSwitch at 2 TB/s per chip, with 20.7 TB of HBM3e and 706 TB/s aggregate bandwidth. AWS claims up to 4× better performance per watt than Trainium2 (AWS, December 2025; vendor claim, test conditions not stated).

### 4.6 Specialist architectures

- Wafer-scale: Cerebras builds one processor from an entire wafer, keeping tens of gigabytes of SRAM on chip so weights and activations rarely leave the silicon. This trades manufacturing complexity for extreme on-chip bandwidth.
- SRAM-only deterministic designs: Groq’s tensor streaming processor has no caches or HBM; the compiler schedules every data movement in advance (Abts et al., 2020). Models are spread across many chips, giving very low latency per token.
- In-house hyperscaler chips: Meta (MTIA) and Microsoft (Maia) build their own accelerators for internal inference, mainly to control cost and supply.
- Intel’s Gaudi line and a range of start-ups target specific price points or workloads.

The pattern: each design moves the memory-compute boundary. More on-chip SRAM means fewer HBM bytes per FLOP, which helps the memory-bound decode phase from Chapter 1.

### 4.7 How to choose

1. Start from the workload: training or inference, model size, context length, batch size, latency target.
2. Check that the model fits in memory per chip or per scale-up domain at the chosen precision.
3. Estimate cost per token or per training run from measured throughput, not peak FLOPs.
4. Weigh software maturity, availability, and lock-in (TPUs and Trainium are cloud-only).

### Summary

- Systolic arrays reuse data spatially and are the basis of TPUs and many NPUs.
- 2026 flagship accelerators carry 192 to 432 GB of HBM and 7 to 23 TB/s of bandwidth.
- Vendor peaks differ in format and sparsity; compare measured results.
- Specialist designs trade flexibility for on-chip memory and latency.

### Reading list

- Kung (1982). Why Systolic Architectures? IEEE Computer 15(1).
- Jouppi et al. (2017). In-Datacenter Performance Analysis of a Tensor Processing Unit. ISCA 2017.
- Jouppi et al. (2023). TPU v4: An Optically Reconfigurable Supercomputer for Machine Learning with Hardware Support for Embeddings. ISCA 2023.
- Abts et al. (2020). Think Fast: A Tensor Streaming Processor (TSP) for Accelerating Deep Learning Workloads. ISCA 2020.
- Reddi et al. (2020). MLPerf Inference Benchmark. ISCA 2020.
- Google Cloud. TPU7x (Ironwood) documentation. docs.cloud.google.com/tpu/docs/tpu7x

## Chapter 5. NPUs in phones and laptops

A neural processing unit (NPU) is a low-power matrix engine built into a phone or laptop chip, and it lets a device run vision, speech and small language models for a few watts. NPU TOPS ratings have climbed past 50 on laptops, but for language models the binding limit is usually memory bandwidth and capacity, not TOPS.

### 5.1 What an NPU is

Most NPUs combine an array of INT8 (and increasingly INT4, INT2 and FP8/FP16) multiply-accumulate units, a large local SRAM buffer, DMA engines that stream tiles in and out of LPDDR memory, and a small control processor. They are designed for performance per watt rather than peak performance: aggressive clock and power gating, weight compression, and fixed dataflows tuned for convolutions, matrix multiplies and attention.

A modern client chip is heterogeneous. The CPU handles control flow and small or unusual operators. The GPU handles large floating-point work and graphics. The NPU handles sustained, low-power inference such as background transcription, camera effects and always-available assistants. A runtime decides which unit runs each part of the model.

### 5.2 The major client NPUs

| Platform | NPU rating | Notes | Source |
| --- | --- | --- | --- |
| Qualcomm Snapdragon X2 Elite (laptop) | 80 TOPS | 3 nm; laptops from first half of 2026 | Qualcomm via 9to5Google, Sept 2025 |
| Intel Core Ultra series 3, Panther Lake (laptop) | Up to 180 platform TOPS (CPU + GPU + NPU) | Intel 18A process; launched January 2026 | Intel newsroom |
| Intel Core Ultra 200V, Lunar Lake (laptop) | 48 TOPS NPU | 2024 | Intel, 2024 |
| AMD Ryzen AI 300 series (laptop) | 50 TOPS NPU (XDNA 2) | 2024 | AMD, 2024 |
| Apple M5 (laptop and tablet) | 16-core Neural Engine plus a Neural Accelerator in each of 10 GPU cores | More than 4× peak GPU AI compute of M4; 153 GB/s memory | Apple, October 2025 |
| Qualcomm Snapdragon 8 Elite Gen 5 (phone) | Hexagon NPU 37% faster than previous generation | Adds INT2 and FP8 support; 16% better performance per watt | Qualcomm product page |

Microsoft’s Copilot+ PC programme (2024) set 40 NPU TOPS as the bar for its on-device Windows AI features, which is why laptop NPUs clustered between 40 and 50 TOPS in 2024 and moved higher after. Apple’s M5 is notable for a different strategy: rather than only enlarging the Neural Engine, it put matrix acceleration into every GPU core, so the GPU becomes the main engine for large models while the Neural Engine handles low-power tasks.

### 5.3 Reading a TOPS number critically

A TOPS figure is peak operations per second at a stated precision. Before comparing two, check:

1. Precision: INT8 versus INT4 doubles the number.
2. Sparsity: some ratings assume structured sparsity, doubling it again.
3. Scope: NPU only, or the whole platform (CPU + GPU + NPU) as in Intel’s 180 TOPS.
4. Sustained versus burst: phones throttle within minutes when the chip heats up.
5. Operator coverage: a model that uses an operator the NPU lacks falls back to the CPU, and the slowest part dominates.
6. Memory bandwidth: phone LPDDR5X typically gives tens of GB/s. A 64-bit LPDDR5X-9600 interface, for example, gives 9,600 MT/s × 8 bytes = 76.8 GB/s.

### 5.4 Worked calculation: an on-device language model

Take a 3-billion-parameter model quantized to 4 bits (about 1.5 GB of weights) on a phone with 76.8 GB/s of memory bandwidth.

Decode (generating tokens) is memory-bound:

```latex
\text{tokens/s} \le \frac{76.8\ \text{GB/s}}{1.5\ \text{GB}} \approx 51
```

In practice 50 to 70% of peak bandwidth is achievable, so expect roughly 25 to 35 tokens per second, comfortably faster than reading speed.

Prefill (reading the prompt) is compute-bound. A 1,000-token prompt costs about 2 × 3 × 10^9 × 1,000 = 6 × 10^12 operations. At 20 TOPS effective, that is 0.3 seconds before the first output token. Long prompts, images or documents make prefill the dominant latency on device.

Memory capacity is the other wall. A phone with 12 GB of RAM shares it with the operating system and apps, so a model plus its KV cache must usually stay under a few gigabytes. This is why production on-device models cluster around 1 to 4 billion parameters at 2 to 4 bits per weight (Chapter 9).

### 5.5 Why on-device at all

- Latency: no network round trip, and it works offline.
- Privacy: data such as messages, photos and audio need not leave the device.
- Cost: the user’s hardware pays for inference, not the provider’s data center.
- Availability: the feature works in a subway or a plane.

The costs are battery, heat, smaller models with less capability, and fragmentation across many chips and runtimes (Chapter 10). Most products therefore use a hybrid: a small on-device model for fast, private, common tasks, and a cloud model for hard ones. Apple’s 2024 foundation-model report describes exactly this split, with an on-device model of about 3 billion parameters and a larger server model (Gunter et al., 2024).

### Summary

- NPUs are integer-first, SRAM-heavy matrix engines optimized for performance per watt.
- Laptop NPUs reached 40 to 80 TOPS by 2026; platforms combine NPU, GPU and CPU.
- For on-device LLMs, bandwidth and RAM set the limits; TOPS mostly affects prefill.
- Hybrid device-plus-cloud designs are the norm.

### Exercises

1. Redo the worked calculation for a 1-billion-parameter model at 2 bits per weight. What changes for decode and for prefill?
2. A laptop offers 135 GB/s. What is the decode ceiling for an 8-billion-parameter model at 4 bits?

### Reading list

- Gunter et al. (2024). Apple Intelligence Foundation Language Models. arXiv:2407.21075.
- Ignatov et al. (2019). AI Benchmark: All About Deep Learning on Smartphones in 2019. arXiv:1910.06663.
- Apple (2025). Apple unleashes M5. Apple Newsroom, 15 October 2025.
- Qualcomm. Snapdragon 8 Elite Gen 5 product page.
- Intel (2026). Introducing Panther Lake by the numbers. Intel Newsroom.

## Chapter 6. Interconnects and data-center scale

Frontier models are trained and served on tens of thousands of chips, so the network between chips, the electricity feeding them and the cooling around them are now first-order design limits. The unit of compute has moved from the chip to the rack: a 72-GPU rack wired as one scale-up domain.

### 6.1 Scale-up and scale-out

Two networks coexist in an AI cluster:

- Scale-up links a small group of accelerators with very high bandwidth and low latency, so they can act almost as one large chip. Examples: NVIDIA NVLink and NVSwitch, Google’s TPU ICI, AWS NeuronLink, and the open Ultra Accelerator Link (UALink) used in AMD’s Helios.
- Scale-out links many such groups across the data center, at lower bandwidth per chip. Examples: InfiniBand and Ethernet with RDMA (RoCE). The Ultra Ethernet Consortium published its first specification in 2025 to make Ethernet competitive for AI.

| System | Scale-up domain | Scale-up bandwidth | Source |
| --- | --- | --- | --- |
| NVIDIA GB300 NVL72 | 72 GPUs | 130 TB/s total | NVIDIA product page |
| NVIDIA Vera Rubin NVL72 | 72 GPUs | 260 TB/s (CES press release) or 216 TB/s (product page) | NVIDIA, Jan and Dec 2026 |
| AMD Helios | 72 MI400-series GPUs | 260 TB/s | AMD, 2025 |
| AWS Trn3 UltraServer | 144 chips | 2 TB/s per chip | AWS Trn3 page |
| Google TPU7x pod | 9,216 chips | 1.2 TB/s per chip, 3D torus | Google Cloud docs |

The two NVIDIA Rubin bandwidth figures disagree (3.6 TB/s per GPU in the January 2026 press release, 3 TB/s per GPU on the December 2026 product page); treat the product page as current and check the final datasheet.

### 6.2 Collective communication

Distributed training depends on collectives: all-reduce (sum gradients across workers), all-gather, reduce-scatter and all-to-all. For a ring all-reduce of S bytes over p workers, each worker sends and receives about:

```latex
V = \frac{2(p-1)}{p}\,S \qquad T_{\text{all-reduce}} \approx \frac{2(p-1)}{p}\cdot\frac{S}{B_{\text{link}}} + 2(p-1)\,\alpha
```

where B\_link is per-worker bandwidth and α is per-step latency. The bandwidth term is almost independent of p, which is why ring and tree algorithms (implemented in libraries such as NCCL) scale well.

### 6.3 Worked calculation: why tensor parallelism stays inside the rack

The BF16 gradients of a 70-billion-parameter model are 140 GB. All-reducing them once per step:

- Over a 400 Gb/s scale-out link (50 GB/s): about 2 × 140 / 50 = 5.6 seconds.
- Over a scale-up link of about 1.8 TB/s per GPU: about 2 × 140 / 1,800 ≈ 0.16 seconds.

The 35× gap is why the most communication-heavy parallelism runs inside the scale-up domain, and why data-parallel gradient traffic is sharded, compressed and overlapped with computation.

### 6.4 Parallelism strategies

1. Data parallelism: each worker holds a full model copy and processes different data; gradients are all-reduced. ZeRO and FSDP shard optimizer state, gradients and weights across workers to save memory (Rajbhandari et al., 2020).
2. Tensor parallelism: individual matrix multiplies are split across chips, with an all-reduce inside every layer (Shoeybi et al., 2019). Needs scale-up bandwidth.
3. Pipeline parallelism: layers are split into stages on different chips, and micro-batches flow through them (Huang et al., 2019). With p stages and m micro-batches, the idle bubble fraction is about (p − 1)/(m + p − 1).
4. Expert parallelism: in mixture-of-experts models, experts live on different chips and tokens are routed with all-to-all communication (Lepikhin et al., 2021; Fedus, Zoph and Shazeer, 2022).
5. Sequence or context parallelism: very long sequences are split across chips, for example with ring attention (Liu, Zaharia and Abbeel, 2023).

Large runs combine all of these (Narayanan et al., 2021). The rule of thumb: put the most bandwidth-hungry dimension (tensor, then expert) on the fastest links.

### 6.5 Power

Power is now the scarcest input. Flagship accelerators draw well over 1 kW each, and dense 72-GPU racks draw on the order of 100 kW or more (approximate industry figure for Blackwell-generation racks), against perhaps 10 to 20 kW for a traditional server rack. Operators are building campuses measured in hundreds of megawatts to gigawatts, and grid connection has become a gating item for new capacity (IEA, 2025). NVIDIA has announced a move to 800-volt DC power distribution inside future AI facilities to cut conversion losses and copper.

### 6.6 Cooling

Air cooling cannot remove 100 kW from a rack. Blackwell- and Rubin-class racks use direct-to-chip liquid cooling: cold plates on each processor with coolant loops to facility heat exchangers. Immersion cooling is used in some deployments. Facility efficiency is measured by power usage effectiveness:

```latex
\text{PUE} = \frac{\text{total facility energy}}{\text{IT equipment energy}}
```

A PUE of 1.1, typical of the best hyperscale sites, means 10% overhead for cooling and power conversion. Liquid cooling can also save water when it allows dry coolers instead of evaporative towers, a trade-off discussed in Chapter 12.

### 6.7 Reliability at scale

With tens of thousands of components, something fails every few hours. Meta reported 466 job interruptions during a 54-day period of Llama 3 pretraining on 16,384 H100 GPUs, most caused by hardware, with GPUs and HBM the largest single category (Dubey et al., 2024). Large-scale training therefore depends on fast checkpointing, automatic detection of slow or faulty nodes, and spare capacity.

### Summary

- Scale-up domains (NVLink, ICI, UALink) carry tensor and expert parallelism; scale-out networks carry data parallelism.
- All-reduce cost is about 2S/B per step, nearly independent of worker count.
- Racks of 100 kW and more require liquid cooling; power availability gates new clusters.
- Failures are routine at scale and must be engineered for.

### Reading list

- Shoeybi et al. (2019). Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism. arXiv:1909.08053.
- Narayanan et al. (2021). Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM. SC21.
- Huang et al. (2019). GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism. NeurIPS 2019.
- Lepikhin et al. (2021). GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding. ICLR 2021.
- Fedus, Zoph and Shazeer (2022). Switch Transformers. JMLR 23.
- Liu, Zaharia and Abbeel (2023). Ring Attention with Blockwise Transformers for Near-Infinite Context. arXiv:2310.01889.
- Dubey et al. (2024). The Llama 3 Herd of Models. arXiv:2407.21783.
- Barroso, Hölzle and Ranganathan. The Datacenter as a Computer, 3rd edition (2018).

## Chapter 7. Kernels and compilers

Hardware peaks are only reached through software: kernels that tile data into fast memory and compilers that fuse operations so intermediate results never touch HBM. The same model can run several times faster after kernel and compiler work, with no change to the hardware.

### 7.1 The kernel programming model

A kernel is a function launched on the accelerator over a grid of thread blocks. In CUDA, each block runs on one SM, its threads share fast on-chip shared memory, and threads in a warp execute together (Chapter 2). AMD’s HIP mirrors CUDA closely, which makes porting largely mechanical; ROCm is the surrounding software stack. Vendor libraries supply tuned kernels: cuBLAS and CUTLASS (matrix multiply), cuDNN (neural-network primitives), NCCL and RCCL (collectives).

### 7.2 Tiling

A naive matrix multiply re-reads every input from HBM many times. A tiled kernel loads a T×T tile of A and of B into shared memory once (2T² elements) and performs 2T³ FLOP with them, so the intensity with respect to HBM grows with the tile size:

```latex
I_{\text{tile}} \approx \frac{2T^{3}}{2T^{2}\,b} = \frac{T}{b}
```

With T = 128 and BF16 (b = 2), that is 64 FLOP per byte from shared-memory reuse alone; register blocking inside the tile raises effective reuse further. Larger tiles need more on-chip memory, which is why SRAM size per SM matters.

### 7.3 Fusion

Most operations in a network other than matrix multiplies are elementwise or reductions (activation functions, normalization, residual adds, softmax). Each has intensity near 1 FLOP per byte or less, so run separately they are purely memory-bound. Fusing a chain of them into one kernel reads the input once and writes the output once. For a chain of k elementwise operations on a tensor of S bytes, fusion cuts traffic from about 2kS to about 2S.

### 7.4 FlashAttention: the canonical IO-aware kernel

Standard attention materializes the N×N score matrix in HBM, costing O(N²) memory traffic. FlashAttention computes attention block by block in on-chip SRAM, using an online softmax that keeps a running maximum and normalizer, so the full matrix is never written out (Dao et al., 2022). Memory use becomes linear in sequence length and wall-clock time falls substantially for long sequences, with exactly the same result. FlashAttention-2 improved work partitioning across warps (Dao, 2023). FlashAttention-3 exploited Hopper’s asynchronous tensor cores and data-movement units and added FP8 support (Shah et al., 2024). The idea generalizes: count the bytes, then restructure the algorithm so they stay on chip.

### 7.5 Kernel languages above CUDA

- Triton: a Python-embedded language in which you write block-level programs and the compiler handles thread-level details, shared memory and many optimizations (Tillet, Kung and Cox, 2019). Most custom kernels in PyTorch’s compiler stack are generated as Triton.
- CUTLASS and CuTe: C++ template libraries for building high-performance matrix kernels from composable tiles.
- Pallas (JAX) and similar tile languages target TPUs and GPUs from Python.

### 7.6 Graph compilers

Graph compilers take a whole model and optimize across operators: fusion, layout selection, memory planning, scheduling and code generation.

- XLA compiles JAX, TensorFlow and PyTorch/XLA programs and is the native path to TPUs.
- torch.compile (PyTorch 2) captures Python programs into graphs with TorchDynamo and generates fused kernels with TorchInductor, mostly as Triton (Ansel et al., 2024).
- MLIR is a reusable compiler infrastructure with a hierarchy of dialects for representing programs at many levels, used inside XLA, IREE and many vendor toolchains (Lattner et al., 2021).
- TVM introduced learned cost models for tuning kernels across diverse hardware back ends (Chen et al., 2018).
- Inference engines such as TensorRT and TensorRT-LLM, vLLM, SGLang and ONNX Runtime combine graph optimization with specialized serving kernels (Chapter 8 and 10).

### 7.7 A practical optimization workflow

1. Measure first. Profile with NVIDIA Nsight Systems and Nsight Compute, the PyTorch profiler, or AMD’s rocprof. Find where time goes.
2. Classify each hot kernel with the roofline: memory-bound or compute-bound?
3. Memory-bound: fuse, reduce precision, improve data layout and reuse.
4. Compute-bound: use tensor cores at the lowest acceptable precision, pick shapes that are multiples of the tile size, raise occupancy.
5. Remove gaps: overlap communication with computation, use CUDA graphs to cut launch overhead, keep the input pipeline ahead of the accelerator.
6. Only then write custom kernels, starting in Triton.

### Summary

- Tiling and fusion turn memory-bound code into compute-bound code by keeping data on chip.
- FlashAttention shows that an exact algorithm can be made much faster purely by reducing memory traffic.
- Triton, torch.compile, XLA and MLIR make most optimization automatic; profiling tells you where it is not.

### Reading list

- Dao et al. (2022). FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness. NeurIPS 2022.
- Dao (2023). FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning. arXiv:2307.08691.
- Shah et al. (2024). FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision. arXiv:2407.08608.
- Tillet, Kung and Cox (2019). Triton: An Intermediate Language and Compiler for Tiled Neural Network Computations. MAPL 2019.
- Ansel et al. (2024). PyTorch 2: Faster Machine Learning Through Dynamic Python Bytecode Transformation and Graph Compilation. ASPLOS 2024.
- Lattner et al. (2021). MLIR: Scaling Compiler Infrastructure for Domain Specific Computation. CGO 2021.
- Chen et al. (2018). TVM: An Automated End-to-End Optimizing Compiler for Deep Learning. OSDI 2018.

## Chapter 8. Efficient inference

Inference cost is set by bytes per token, so the most effective techniques shrink the weights, shrink the KV cache, or produce more tokens per pass over the weights. Combined well, quantization, caching, batching and speculative decoding cut serving cost by an order of magnitude without a meaningful loss of quality.

### 8.1 Quantization

Quantization stores and computes with fewer bits (Chapter 3). There are two families.

- Post-training quantization (PTQ) converts a trained model using a small calibration set. It is cheap and the default.
- Quantization-aware training (QAT) simulates low precision during training or fine-tuning so the model adapts. It recovers more accuracy at very low bit widths and is how most 2-bit and 3-bit production models are made.

Language models raise two specific problems. First, a few activation channels carry outliers far larger than the rest, which ruin a shared INT8 scale (Dettmers et al., 2022). Second, errors compound across dozens of layers. Key methods and what they solve:

| Method | Quantizes | Core idea | Reference |
| --- | --- | --- | --- |
| LLM.int8() | Weights and activations to 8 bits | Keep outlier channels in 16-bit | Dettmers et al., 2022 |
| SmoothQuant | W8A8 | Move activation outliers into weights with a per-channel scale | Xiao et al., 2023 |
| GPTQ | Weights to 3 to 4 bits | Second-order (Hessian-based) error compensation, layer by layer | Frantar et al., 2023 |
| AWQ | Weights to 4 bits | Protect the weights that see large activations | Lin et al., 2024 |
| QLoRA (NF4) | Weights to 4 bits for fine-tuning | Normal-float data type plus low-rank adapters | Dettmers et al., 2023 |
| KIVI | KV cache to 2 bits | Per-channel keys, per-token values | Liu et al., 2024 |
| BitNet b1.58 | Weights to ternary {−1, 0, +1} | Trained from scratch at 1.58 bits | Ma et al., 2024 |

Practical guidance: FP8 or INT8 weights and activations are near-lossless for most models; 4-bit weights with 16-bit or 8-bit activations are standard; below 4 bits, use QAT and evaluate on your real tasks.

### 8.2 Pruning and sparsity

Pruning removes weights. Unstructured pruning zeroes individual weights by magnitude or by an error estimate; large networks tolerate high sparsity (Han et al., 2015), and the lottery-ticket hypothesis suggests sparse subnetworks can train well from the start (Frankle and Carbin, 2019). SparseGPT prunes large language models to 50% or more in one shot with modest loss (Frantar and Alistarh, 2023), and Wanda does so using weights times activation norms with no weight update (Sun et al., 2024).

Unstructured sparsity rarely speeds up dense hardware. Speedups need structure:

- 2:4 structured sparsity (two non-zeros in every group of four) is supported by NVIDIA tensor cores since Ampere and doubles peak throughput (Mishra et al., 2021). Vendor “sparse” peaks assume it.
- Structured pruning removes whole channels, attention heads or layers, producing a smaller dense model. Pruning followed by distillation can create a family of smaller models from one large one at a fraction of the training cost (Muralidharan et al., 2024).
- Mixture-of-experts models are sparse by design: each token activates only a few experts, so compute per token tracks active parameters while memory tracks total parameters.

### 8.3 Distillation

Knowledge distillation trains a small student to match a large teacher’s output distribution, which carries more information per example than hard labels (Hinton, Vinyals and Dean, 2015):

```latex
\mathcal{L} = (1-\lambda)\,\mathcal{L}_{\text{CE}}(y, p_s) + \lambda\,T^{2}\,\mathrm{KL}\!\left(p_t^{(T)} \,\|\, p_s^{(T)}\right)
```

where p^(T) are softmax outputs at temperature T. DistilBERT kept about 97% of BERT’s language-understanding performance with 40% fewer parameters (Sanh et al., 2019). Most strong small language models today are distilled from larger ones, either on logits or on teacher-generated data (Chapter 9).

### 8.4 The KV cache

During generation, each layer stores the keys and values of all previous tokens so they are not recomputed. Its size is:

```latex
M_{\text{KV}} = 2 \times L \times n_{\text{kv}} \times d_{\text{head}} \times S \times B \times b
```

for L layers, n\_kv key-value heads of dimension d\_head, sequence length S, batch B and b bytes per value.

Worked example: a 70-billion-parameter-class model with L = 80, n\_kv = 8, d\_head = 128, in BF16 (b = 2), needs 2 × 80 × 8 × 128 × 2 = 327,680 bytes, about 0.33 MB per token. A single 128,000-token context needs about 42 GB, more than half the size of the FP8 weights. With 64 full attention heads instead of 8 shared ones, it would be eight times larger.

Techniques that shrink or manage it:

1. Fewer KV heads: multi-query attention (Shazeer, 2019) and grouped-query attention (Ainslie et al., 2023) share keys and values across query heads.
2. Latent compression: multi-head latent attention stores a low-rank latent instead of full keys and values (DeepSeek-AI, 2024, DeepSeek-V2).
3. Paging: PagedAttention allocates the cache in fixed blocks like virtual memory, removing fragmentation and allowing sharing between requests (Kwon et al., 2023).
4. Prefix caching: reuse the cache for shared system prompts and documents across requests.
5. Quantized KV: 8-bit or lower (KIVI, above).
6. Eviction: keep recent tokens plus a few important or initial “sink” tokens (Zhang et al., 2023; Xiao et al., 2024). This changes outputs, so evaluate carefully.

### 8.5 Batching and scheduling

Continuous (iteration-level) batching adds and removes requests at every generation step rather than waiting for a whole batch to finish (Yu et al., 2022). It is standard in vLLM, SGLang and TensorRT-LLM. Disaggregated serving runs the compute-bound prefill phase and the memory-bound decode phase on separate pools of hardware tuned for each (Patel et al., 2024; Zhong et al., 2024). NVIDIA’s Rubin CPX, a GDDR7-based part for long-context prefill, is a hardware version of the same idea.

### 8.6 Speculative decoding

A small draft model proposes k tokens; the large model verifies all of them in one forward pass and accepts the longest correct prefix, using a rejection rule that leaves the output distribution exactly unchanged (Leviathan, Kalman and Matias, 2023; Chen et al., 2023). If each draft token is accepted with probability α, the expected tokens produced per large-model pass is:

```latex
E[\text{tokens}] = \frac{1-\alpha^{k+1}}{1-\alpha}
```

With α = 0.8 and k = 4, that is about 3.4 tokens per pass. Because decode is memory-bound, verifying several tokens costs little more than generating one, so a 2× to 3× speedup is common. Medusa adds extra prediction heads instead of a separate draft model (Cai et al., 2024); EAGLE drafts at the feature level (Li et al., 2024).

### 8.7 A serving optimization playbook

1. Pick the smallest model that meets the quality bar (Chapter 9).
2. Quantize weights to FP8 or 4-bit; quantize the KV cache if contexts are long.
3. Use an engine with paged KV cache, continuous batching and prefix caching.
4. Choose GQA or MLA architectures when training your own model.
5. Add speculative decoding for latency-sensitive traffic.
6. Separate prefill and decode at large scale.
7. Measure cost per million tokens at your latency target, not peak throughput.

### Summary

- Quantization is the single biggest lever; outliers are the main obstacle in LLMs.
- Sparsity helps only when hardware can exploit its structure.
- The KV cache can exceed the weights for long contexts; GQA, MLA, paging and quantization tame it.
- Speculative decoding converts idle compute into extra tokens without changing outputs.

### Reading list

- Dettmers et al. (2022). LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale. NeurIPS 2022.
- Xiao et al. (2023). SmoothQuant. ICML 2023.
- Frantar et al. (2023). GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers. ICLR 2023.
- Lin et al. (2024). AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration. MLSys 2024.
- Dettmers et al. (2023). QLoRA: Efficient Finetuning of Quantized LLMs. NeurIPS 2023.
- Liu et al. (2024). KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache. ICML 2024.
- Ma et al. (2024). The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits. arXiv:2402.17764.
- Han et al. (2015). Learning both Weights and Connections for Efficient Neural Networks. NeurIPS 2015.
- Frankle and Carbin (2019). The Lottery Ticket Hypothesis. ICLR 2019.
- Frantar and Alistarh (2023). SparseGPT. ICML 2023.
- Sun et al. (2024). A Simple and Effective Pruning Approach for Large Language Models (Wanda). ICLR 2024.
- Mishra et al. (2021). Accelerating Sparse Deep Neural Networks. arXiv:2104.08378.
- Muralidharan et al. (2024). Compact Language Models via Pruning and Knowledge Distillation. NeurIPS 2024.
- Hinton, Vinyals and Dean (2015). Distilling the Knowledge in a Neural Network. arXiv:1503.02531.
- Sanh et al. (2019). DistilBERT. arXiv:1910.01108.
- Shazeer (2019). Fast Transformer Decoding: One Write-Head is All You Need. arXiv:1911.02150.
- Ainslie et al. (2023). GQA. EMNLP 2023.
- DeepSeek-AI (2024). DeepSeek-V2. arXiv:2405.04434.
- Kwon et al. (2023). Efficient Memory Management for Large Language Model Serving with PagedAttention. SOSP 2023.
- Zhang et al. (2023). H2O: Heavy-Hitter Oracle for Efficient Generative Inference. NeurIPS 2023.
- Xiao et al. (2024). Efficient Streaming Language Models with Attention Sinks. ICLR 2024.
- Yu et al. (2022). Orca: A Distributed Serving System for Transformer-Based Generative Models. OSDI 2022.
- Patel et al. (2024). Splitwise: Efficient Generative LLM Inference Using Phase Splitting. ISCA 2024.
- Zhong et al. (2024). DistServe. OSDI 2024.
- Leviathan, Kalman and Matias (2023). Fast Inference from Transformers via Speculative Decoding. ICML 2023.
- Chen et al. (2023). Accelerating Large Language Model Decoding with Speculative Sampling. arXiv:2302.01318.
- Cai et al. (2024). Medusa. ICML 2024.
- Li et al. (2024). EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty. ICML 2024.

## Chapter 9. Small models

A model that is used billions of times should be trained well past the compute-optimal point, because inference cost scales with model size while training is paid once. This is why small models of roughly 1 to 10 billion parameters, trained on very large datasets and distilled from larger teachers, now power most on-device and high-volume AI.

### 9.1 Scaling for inference, not just training

The Chinchilla study found that, for a fixed training budget, parameters and tokens should grow together, at roughly 20 tokens per parameter (Hoffmann et al., 2022). That rule minimizes training cost alone. Once lifetime inference is included, the optimum shifts toward smaller models trained on far more data (Sardana and Frankle, 2024):

```latex
C_{\text{lifetime}} \approx 6\,N\,D_{\text{train}} + 2\,N\,D_{\text{infer}}
```

Worked example: serving 10^13 tokens (ten trillion) over a model’s life costs 2N × 10^13 FLOP. For an 8-billion-parameter model that is 1.6 × 10^23 FLOP, already more than training it on 3 trillion tokens (6 × 8 × 10^9 × 3 × 10^12 = 1.44 × 10^23). Halving parameters halves every future inference, so spending extra training tokens to keep quality at a smaller size pays back quickly. Open model families followed this logic: Llama 3’s 8-billion-parameter model was trained on about 15 trillion tokens, nearly 100 times the Chinchilla ratio (Dubey et al., 2024).

### 9.2 Where small-model quality comes from

1. Data quality: heavily filtered and synthetic “textbook-quality” data let small models punch above their size (Gunasekar et al., 2023; Abdin et al., 2024).
2. Distillation: training on a larger teacher’s outputs or logits (Chapter 8). Gemma 2’s smaller models were trained with distillation from a larger model (Gemma Team, 2024).
3. Over-training: many more tokens per parameter, as above.
4. Pruning plus distillation: carving a smaller model out of a larger trained one (Muralidharan et al., 2024).
5. Post-training: instruction tuning and preference optimization, which matter as much at small scale as at large.

### 9.3 Architecture choices for efficiency

At small scale, architecture details have outsized effects on speed and memory:

- Depth versus width: for sub-billion models, deeper and thinner networks with shared embeddings performed better at equal size (Liu et al., 2024, MobileLLM).
- Grouped-query or multi-query attention to shrink the KV cache (Chapter 8).
- Embedding and output-layer sharing: with large vocabularies, embeddings can be a large share of a small model’s parameters.
- Sliding-window or local attention, and hybrid designs mixing attention with linear-time recurrent or state-space layers, to bound memory on long inputs.
- Mixture-of-experts for servers, where memory is plentiful but compute per token matters. On phones, total parameters must fit in RAM, so dense models usually win.

Vision models went through the same journey earlier: MobileNets replaced standard convolutions with depthwise-separable ones, cutting multiply-adds by about 8 to 9 times for a 3×3 kernel (Howard et al., 2017; Sandler et al., 2018), and EfficientNet scaled depth, width and resolution together (Tan and Le, 2019).

### 9.4 When small beats large

| Situation | Why a small model wins |
| --- | --- |
| High volume, narrow task (classification, extraction, routing) | A fine-tuned small model often matches a general large one at a small fraction of the cost |
| Latency-critical interaction (voice, AR overlays, autocomplete) | Fewer bytes per token means faster responses |
| Private or offline use | Fits on the device |
| Draft model for speculative decoding | Speed matters more than standalone quality |
| Agent sub-steps (tool selection, formatting) | Simple decisions do not need frontier reasoning |

Large models still win on open-ended reasoning, broad knowledge, long multi-step tasks and rare languages. A common production pattern is a router: a small model answers what it can and escalates the rest.

### 9.5 Sizing a small model for a device

Worked example: a phone app can spare 2.5 GB of RAM for the model and its cache.

1. Budget 0.5 GB for KV cache, activations and runtime.
2. That leaves 2.0 GB for weights. At 4 bits per weight (0.5 bytes), the model can have about 4 billion parameters; at 2 to 3 bits, about 5 to 8 billion, with QAT required.
3. Check decode speed with the bandwidth formula from Chapter 5, and prefill latency with the TOPS formula.
4. Evaluate on the actual tasks; then decide whether the remaining gap justifies cloud fallback.

### Summary

- Include inference in the scaling calculation; it favours smaller, longer-trained models.
- Data quality, distillation and over-training drive small-model quality.
- On devices, total parameters must fit RAM, which favours dense models at 2 to 4 bits.
- Route easy work to small models and hard work to large ones.

### Reading list

- Hoffmann et al. (2022). Training Compute-Optimal Large Language Models. NeurIPS 2022.
- Sardana and Frankle (2024). Beyond Chinchilla-Optimal: Accounting for Inference in Language Model Scaling Laws. ICML 2024.
- Gunasekar et al. (2023). Textbooks Are All You Need. arXiv:2306.11644.
- Abdin et al. (2024). Phi-3 Technical Report. arXiv:2404.14219.
- Gemma Team (2024). Gemma 2: Improving Open Language Models at a Practical Size. arXiv:2408.00118.
- Liu et al. (2024). MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases. ICML 2024.
- Howard et al. (2017). MobileNets. arXiv:1704.04861.
- Sandler et al. (2018). MobileNetV2. CVPR 2018.
- Tan and Le (2019). EfficientNet. ICML 2019.

## Chapter 10. On-device and edge AI frameworks

Getting a trained model onto a device is a compile-and-validate pipeline, not a file copy: export, convert, quantize, compile for each target chip, and then re-check accuracy, speed, power and heat on the real hardware. The framework you pick is mostly decided by which devices you must support.

### 10.1 The landscape

| Framework | Main targets | Typical input | Strengths |
| --- | --- | --- | --- |
| Core ML (Apple) | iPhone, iPad, Mac, Vision Pro | PyTorch via coremltools | Uses CPU, GPU and Neural Engine automatically; tight OS integration |
| Apple Foundation Models framework | Apple devices with Apple Intelligence | Swift API | Calls Apple’s built-in on-device language model without shipping weights |
| MLX (Apple) | Apple-silicon Macs | Python or Swift | Research and local LLMs using unified memory |
| LiteRT (formerly TensorFlow Lite, Google) | Android, embedded Linux, microcontrollers | TensorFlow, JAX, PyTorch | Broad device reach; GPU and NPU delegates |
| ExecuTorch (PyTorch) | Phones, wearables, embedded | PyTorch | Native PyTorch export; back ends for Apple, Qualcomm, Arm, MediaTek and others |
| ONNX Runtime | Windows, Linux, Android, web | ONNX | Execution providers for many vendors (Qualcomm QNN, Intel OpenVINO, DirectML and others) |
| Qualcomm AI Engine Direct (QNN) and AI Hub | Snapdragon phones, PCs, XR | ONNX, PyTorch, LiteRT | Direct access to the Hexagon NPU |
| OpenVINO (Intel) | Intel CPUs, GPUs, NPUs | ONNX, PyTorch | Strong on Intel client and edge hardware |
| llama.cpp and GGUF | CPUs and GPUs everywhere | Converted LLM checkpoints | Simple, portable LLM inference with many quantization types |
| MLC LLM | Phones, browsers (WebGPU), GPUs | Hugging Face models | Compiler-based (TVM lineage), runs LLMs in the browser |
| TensorFlow Lite Micro | Microcontrollers with kilobytes of RAM | LiteRT models | Runs with no operating system (David et al., 2021) |

Names and version numbers in this space change often; check each project’s documentation before committing.

### 10.2 The deployment pipeline

1. Freeze the model: pick architecture choices that the target supports (operator coverage is the most common blocker).
2. Export: capture a static graph (torch.export, ONNX export, or the framework’s converter).
3. Quantize: PTQ with a calibration set that matches real inputs, or QAT if accuracy drops (Chapter 8).
4. Compile for each target: the converter maps operators to the NPU, GPU or CPU, fuses them, plans memory, and may split the graph across units.
5. Validate accuracy on device: numerical results can differ from the server because of different kernels and rounding.
6. Profile on device: latency (first token and steady state), peak memory, energy per inference, and sustained performance after 10 or more minutes when the chip is warm.
7. Package: model size affects download size and app-store limits; consider downloading weights after install.
8. Monitor and update: track crashes, fallbacks to CPU, latency percentiles and battery impact in the field.

### 10.3 Partitioning and fallback

When an operator is not supported by the NPU, the runtime falls back to the GPU or CPU for that part. Each switch costs a data copy and synchronization, and the CPU part is often much slower. A model that is 95% on the NPU can spend most of its time in the 5% that is not. Inspect the partition report your converter produces and redesign or replace unsupported operators (for example, a custom activation) before deployment.

### 10.4 Memory techniques on device

- Memory mapping: weights stay in flash storage and are paged in on demand, so the app does not hold a full copy in RAM.
- Flash-aware inference: Apple researchers showed that loading only needed weights from flash, with sparsity prediction and windowing, can run models up to twice the size of available DRAM (Alizadeh et al., 2024).
- Weight sharing across features: one base model with small adapters (for example LoRA) per task avoids shipping many full models; Apple’s on-device design uses this pattern (Gunter et al., 2024).
- Static memory planning: compilers reuse activation buffers whose lifetimes do not overlap.

### 10.5 Microcontrollers and TinyML

At the far edge, microcontrollers with hundreds of kilobytes of SRAM and a few megabytes of flash run keyword spotting, anomaly detection and simple vision at milliwatt power. Joint design of the network and the inference scheduler makes ImageNet-scale classification feasible on such parts (Lin et al., 2020, MCUNet). MLPerf Tiny provides standard benchmarks for this class (Banbury et al., 2021). These techniques matter for wearables, where an always-on sensor hub must run continuously on almost no power (Chapter 11).

### 10.6 Choosing a stack

- Apple only: Core ML, plus the Foundation Models framework for text tasks.
- Android and cross-platform mobile: LiteRT or ExecuTorch, with vendor NPU back ends.
- Windows PCs: ONNX Runtime with vendor execution providers.
- LLMs on many kinds of hardware: llama.cpp or MLC LLM for reach; vendor SDKs for peak NPU performance.
- Custom silicon or wearables: the chip vendor’s SDK, usually layered under ExecuTorch, LiteRT or ONNX.

### Summary

- Deployment is export, quantize, compile, validate and profile, per target.
- Operator coverage and CPU fallback are the most common performance traps.
- Measure sustained, warm-device performance and energy, not just a cold benchmark.
- Memory mapping, flash-aware loading and shared adapters stretch limited RAM.

### Reading list

- David et al. (2021). TensorFlow Lite Micro: Embedded Machine Learning for TinyML Systems. MLSys 2021.
- Lin et al. (2020). MCUNet: Tiny Deep Learning on IoT Devices. NeurIPS 2020.
- Banbury et al. (2021). MLPerf Tiny Benchmark. NeurIPS Datasets and Benchmarks 2021.
- Alizadeh et al. (2024). LLM in a Flash: Efficient Large Language Model Inference with Limited Memory. ACL 2024.
- Gunter et al. (2024). Apple Intelligence Foundation Language Models. arXiv:2407.21075.
- Project documentation: Core ML, LiteRT, ExecuTorch, ONNX Runtime, Qualcomm AI Hub, OpenVINO, llama.cpp, MLC LLM.

## Chapter 11. Wearables and AR glasses

Smart glasses are the hardest AI device to build: a battery of around a watt-hour, a frame that must stay comfortable against the skin, and users who expect an assistant that sees, hears and answers instantly. The winning architecture splits the work: glasses do always-on sensing and display, the phone runs mid-size models, and the cloud handles the hardest requests.

### 11.1 The constraints

- Weight: ordinary glasses weigh roughly 20 to 40 g. Meta’s Ray-Ban Display, with an in-lens colour display, weighs 69 g (Meta, September 2025). Every gram of battery competes with comfort.
- Energy: the battery must fit in thin temple arms. Capacities on the order of 0.5 to 1.5 Wh are typical of current designs (an estimate for planning, not a sourced specification for any product).
- Heat: the device touches the face and head for hours. Safety standards for equipment in prolonged skin contact limit surface temperatures to the low 40s °C (IEC 62368-1 touch-temperature limits; check the current edition for your product class). In practice this caps sustained dissipation to well under a few watts, and engineers commonly plan for about 1 W or less in the frame (rule of thumb).
- Always-on expectations: wake word, voice, camera capture and notifications must respond instantly without draining the battery.
- Social and privacy expectations: visible capture indicators, minimal retention of bystander data.

### 11.2 The energy budget equation

Battery life is energy divided by average power, and average power is the duty-cycle-weighted sum of every component:

```latex
t_{\text{battery}} = \frac{E_{\text{batt}}}{P_{\text{avg}}} \qquad P_{\text{avg}} = \sum_i d_i\,P_i
```

where d\_i is the fraction of time component i is active and P\_i its active power.

### 11.3 Worked budget: a camera-and-display AI glasses design

The values below are illustrative assumptions for a mid-2020s design, chosen to show the method. Replace them with measurements from your own hardware.

| Component | Active power | Duty cycle | Average power |
| --- | --- | --- | --- |
| SoC idle, sensors, always-on sensing hub (wake word, IMU) | 20 mW | 100% | 20 mW |
| Display and its driver | 150 mW | 20% | 30 mW |
| Camera and ISP (photos, visual queries) | 500 mW | 5% | 25 mW |
| NPU bursts for on-glass models | 800 mW | 3% | 24 mW |
| Radio to phone (Bluetooth and Wi-Fi) | 200 mW | 10% | 20 mW |
| Microphones, audio processing, speakers | 100 mW | 10% | 10 mW |
| Total |  |  | 129 mW |

With a 0.8 Wh battery, t = 0.8 / 0.129 ≈ 6.2 hours. This happens to resemble the “up to 6 hours of mixed use” Meta quotes for Ray-Ban Display, which shows the method gives plausible answers, though Meta has not published its component budget. Three lessons follow directly:

1. Always-on loads dominate. Cutting the 20 mW baseline to 10 mW adds more battery life than halving the NPU’s power.
2. Display duty cycle matters more than display peak power; show information briefly and turn it off.
3. Offloading to the phone is not free: the radio is a large line item.

### 11.4 Split compute: glasses, phone, cloud

Whether to compute locally or send data elsewhere is an energy and latency trade (Kang et al., 2017). Offload a task when:

```latex
E_{\text{local}} > E_{\text{tx}} + E_{\text{idle-wait}} \quad\text{and}\quad T_{\text{tx}} + T_{\text{remote}} + T_{\text{rx}} \le T_{\text{budget}}
```

where E\_tx is roughly the bits sent times the radio’s energy per bit. Compressing or summarizing on the glasses before sending (for example, sending text from on-glass speech recognition rather than raw audio, or embeddings rather than images) shrinks E\_tx.

A practical division of labour:

| Tier | Typical power available | Runs |
| --- | --- | --- |
| Glasses | Tens of mW sustained, short bursts near 1 W | Wake word, voice activity detection, IMU and gaze processing, image capture and compression, display composition, small models for translation captions or simple recognition |
| Phone | A few watts | Speech recognition, 1 to 4-billion-parameter language and vision models, personal context, rendering assistance |
| Cloud | Effectively unlimited | Frontier multimodal models, search, long-context reasoning, heavy generation |

Qualcomm’s Snapdragon AR1+ Gen 1 (announced June 2025) moves the boundary toward the glasses: it is about 26% smaller than its predecessor, uses a third-generation Hexagon NPU, runs small language models entirely on the glasses for assistant and translation features without a phone, has dual ISPs (12 MP photos, 6 MP video), and supports single or binocular displays up to 1280 × 1280 per eye at 60 fps (Qualcomm product page, read December 2026).

### 11.5 Latency targets

- Head-locked information (captions, notifications): a few hundred milliseconds is acceptable.
- World-locked AR content: the virtual image must track head motion. Motion-to-photon latency of around 20 ms or less is the commonly cited target to avoid visible swim and discomfort (industry rule of thumb), which is why pose tracking and late-stage reprojection must run on the glasses, never over a radio link.
- Conversational answers: about one second to the first word feels natural; speculative decoding (Chapter 8) and streaming text-to-speech help.

### 11.6 Design techniques

1. Cascades: a microwatt-to-milliwatt detector (motion, voice activity, wake word) gates a larger model, which gates the phone or cloud. Most of the time only the first stage runs.
2. Race to sleep: finish bursts quickly at high efficiency, then power-gate everything. Measure energy per task, not power.
3. Event-driven sensing: capture images only on request or on a strong trigger; this also respects bystanders.
4. Low-bit models: INT4 and INT2 weights shrink both memory and energy (Chapters 3 and 8); NPUs such as the Snapdragon 8 Elite Gen 5 now support INT2.
5. Thermal layout: place the SoC and battery to spread heat along the frame, away from the hottest skin-contact points; use the frame as a heat spreader.
6. Display efficiency: small, bright, short-duration content; monocular displays save power and cost, binocular ones improve comfort and depth.
7. Input efficiency: Meta pairs Ray-Ban Display with an EMG wristband (Neural Band, up to 18 hours of battery) that processes raw signals on the band and sends compact gesture events, keeping that work off the glasses.

### 11.7 Products and platforms to study

| Product or platform | What it shows | Source |
| --- | --- | --- |
| Meta Ray-Ban Display (Sept 2025, $799 with Neural Band) | Monocular in-lens display at 42 pixels per degree, 69 g, up to 6 h mixed use, 30 h with case | Meta, September 2025 |
| Snapdragon AR1+ Gen 1 (2025) | On-glass small language models; binocular display support | Qualcomm |
| Snapdragon AR1 Gen 1 (2023) | Camera-first AI glasses chip used in earlier Ray-Ban Meta glasses | Qualcomm |
| Project Aria (Meta research) | Egocentric sensing research glasses and datasets | Engel et al., 2023 |
| Ego4D | Large first-person video dataset for training glasses perception | Grauman et al., 2022 |

### 11.8 A design checklist for AI glasses

1. Write the target battery life and weight first; derive the average power budget.
2. List every always-on load and drive it down before optimizing peak loads.
3. Decide the split across glasses, phone and cloud for each feature, with latency and energy for each path.
4. Choose the on-glass model sizes from memory and energy per inference, not TOPS.
5. Validate surface temperatures over long sessions in warm ambient conditions.
6. Design privacy in: capture indicators, on-device processing where possible, short retention.
7. Test in sunlight, in noise, and on poor connections, because the cloud is not always there.

### Summary

- Glasses live on roughly a watt-hour and well under a few watts of sustained heat.
- Battery life is the duty-cycle-weighted sum of component powers; always-on loads dominate.
- Split compute across glasses, phone and cloud by energy and latency, keeping pose tracking local.
- Cascades, race-to-sleep, low-bit models and careful thermal layout make all-day AI feasible.

### Reading list

- Kang et al. (2017). Neurosurgeon: Collaborative Intelligence Between the Cloud and Mobile Edge. ASPLOS 2017.
- Engel et al. (2023). Project Aria: A New Tool for Egocentric Multi-Modal AI Research. arXiv:2308.13561.
- Grauman et al. (2022). Ego4D: Around the World in 3,000 Hours of Egocentric Video. CVPR 2022.
- Meta (2025). Meta Ray-Ban Display: AI glasses with an EMG wristband. Meta blog, 17 September 2025.
- Qualcomm. Snapdragon AR1+ Gen 1 Platform product page.
- IEC 62368-1. Audio/video, information and communication technology equipment, Part 1: Safety requirements (touch-temperature limits).

## Chapter 12. Energy and environmental cost

Data centres used about 415 TWh of electricity in 2024, roughly 1.5% of global consumption, and the International Energy Agency projects about 945 TWh by 2030, driven mainly by AI (IEA, 2025). Per-query energy has fallen fast, but total demand is rising faster, so measuring and reducing energy is now part of the AI engineer’s job.

### 12.1 The big picture

Key figures from the IEA’s Energy and AI report (April 2025, read December 2026):

- 2024 data-centre electricity: about 415 TWh, around 1.5% of world electricity, growing about 12% per year since 2017.
- 2030 projection: about 945 TWh in the base case; data centres account for nearly half of US electricity-demand growth to 2030.
- Regional shares in 2024: United States 45%, China 25%, Europe 15%.
- Emissions: about 180 Mt CO2 today, rising to about 300 Mt by 2035 in the base case.

These are projections with wide uncertainty; the IEA’s 2035 range runs from 700 to 1,700 TWh across scenarios.

### 12.2 The accounting equations

```latex
E_{\text{facility}} = E_{\text{IT}} \times \text{PUE} \qquad \text{CO}_2\text{e} = E_{\text{facility}} \times CI_{\text{grid}} + \text{embodied}
```

CI\_grid is the carbon intensity of the electricity (kg CO2e per kWh), which varies by more than a factor of ten between grids and by hour of day. Embodied emissions come from manufacturing chips, servers and buildings; for efficient, low-carbon-powered data centres they can be a large share of the total (Gupta et al., 2021). Water use has two parts: water evaporated for cooling at the site, and water consumed generating the electricity (Li et al., 2023).

### 12.3 Worked calculation: a training run

Take the run from Chapter 1: about 1.75 million GPU-hours. Assume 1.2 kW per GPU including its share of host, network and storage (an assumption), PUE 1.1, and two grid scenarios.

1. IT energy: 1.75 × 10^6 h × 1.2 kW = 2.1 GWh.
2. Facility energy: 2.1 × 1.1 ≈ 2.3 GWh.
3. Emissions at 0.4 kg CO2e/kWh (a fossil-heavy grid): about 920 t CO2e.
4. Emissions at 0.05 kg CO2e/kWh (a low-carbon grid): about 115 t CO2e.

Location and timing change operational emissions by eight times here, more than most algorithmic tweaks. For historical calibration, Patterson et al. (2021) estimated GPT-3’s training at about 1,287 MWh and 552 t CO2e, and Luccioni et al. (2023) estimated BLOOM’s at about 433 MWh with much lower emissions on France’s low-carbon grid.

### 12.4 Inference now dominates

Training is a one-time cost; inference repeats for every user, every day. Google reported that the median Gemini Apps text prompt in May 2025 used 0.24 Wh, emitted 0.03 g CO2e and consumed 0.26 mL of water, counting idle capacity, host CPUs and data-centre overhead; counting only active accelerators gave 0.10 Wh (Google, August 2025; not independently verified). Google also reported a 33× reduction in energy per median prompt over the preceding 12 months.

Scale it up: one billion such prompts a day is 0.24 Wh × 10^9 = 240 MWh per day, about 88 GWh per year. Long reasoning traces, image and video generation and long contexts cost far more per request than a median text prompt; generative tasks use substantially more energy than classification tasks of similar purpose (Luccioni, Jernite and Strubell, 2024).

### 12.5 How to measure

- Read accelerator power through vendor interfaces (for example NVML on NVIDIA GPUs) and integrate over time; add host, network and PUE overheads.
- Use tools such as CodeCarbon or Zeus (You, Chung and Chowdhury, 2023) for automated tracking and energy-aware tuning.
- Report energy per unit of useful output (per training run, per 1,000 queries, per million tokens), with hardware, location and boundary stated, as Google’s methodology note does.
- On devices, measure energy per inference and sustained thermal behaviour (Chapters 10 and 11).

### 12.6 How to reduce

| Lever | Typical effect | Chapter |
| --- | --- | --- |
| Use a smaller or distilled model where quality allows | Proportional to parameters per token | 9 |
| Quantize to FP8 or 4-bit | Fewer bytes and cheaper arithmetic per token | 3, 8 |
| Batch and cache (KV, prefix) | Amortizes weight reads across requests | 8 |
| Speculative decoding | More tokens per weight read | 8 |
| Raise utilization (MFU) | Less idle power per useful FLOP | 6, 7 |
| Run where and when the grid is cleaner | Large changes in CO2e for the same energy | 12 |
| Choose efficient cooling and siting | Lower PUE and water use | 6 |
| Extend hardware life | Spreads embodied emissions | 12 |

Beware the rebound effect: cheaper inference tends to increase total use. Efficiency is necessary but not sufficient for lower total impact.

### Summary

- Data centres used about 415 TWh in 2024; the IEA projects about 945 TWh by 2030.
- Emissions = energy × PUE × grid carbon intensity, plus embodied manufacturing emissions.
- Inference now dominates lifetime energy for widely used models.
- Measure energy per useful output with a stated boundary; the same levers that cut cost cut energy.

### Reading list

- International Energy Agency (2025). Energy and AI. iea.org/reports/energy-and-ai
- Strubell, Ganesh and McCallum (2019). Energy and Policy Considerations for Deep Learning in NLP. ACL 2019.
- Patterson et al. (2021). Carbon Emissions and Large Neural Network Training. arXiv:2104.10350.
- Luccioni, Viguier and Ligozat (2023). Estimating the Carbon Footprint of BLOOM, a 176B Parameter Language Model. JMLR 24.
- Luccioni, Jernite and Strubell (2024). Power Hungry Processing: Watts Driving the Cost of AI Deployment? FAccT 2024.
- Li et al. (2023). Making AI Less “Thirsty”: Uncovering and Addressing the Secret Water Footprint of AI Models. arXiv:2304.03271.
- Gupta et al. (2021). Chasing Carbon: The Elusive Environmental Footprint of Computing. HPCA 2021.
- You, Chung and Chowdhury (2023). Zeus: Understanding and Optimizing GPU Energy Consumption of DNN Training. NSDI 2023.
- Google Cloud (2025). Measuring the environmental impact of AI inference. Google Cloud blog; technical paper arXiv:2508.15734.

## Chapter 13. The chip industry and supply chain as of late 2026

AI chips depend on a short chain of near-monopoly suppliers: TSMC for leading-edge manufacturing and advanced packaging, three companies for HBM, and ASML for extreme-ultraviolet lithography. As of December 2026, the binding constraints on AI compute are HBM supply, advanced packaging, electricity, and export policy, more than chip design itself.

### 13.1 How a chip gets made

| Stage | What happens | Key companies |
| --- | --- | --- |
| Architecture and design | Chip and system design | NVIDIA, AMD, Apple, Qualcomm, Intel; hyperscaler teams at Google, AWS, Microsoft, Meta, often with Broadcom or Marvell as custom-chip partners |
| Design software and IP | EDA tools and licensed cores | Synopsys, Cadence, Siemens EDA; Arm |
| Lithography and fab equipment | Machines that pattern and process wafers | ASML (sole supplier of EUV scanners), Applied Materials, Lam Research, Tokyo Electron, KLA |
| Wafer fabrication | Leading-edge logic manufacturing | TSMC (dominant), Samsung Foundry, Intel Foundry; SMIC in China |
| Memory | HBM and LPDDR | SK hynix, Samsung, Micron; CXMT developing HBM in China |
| Advanced packaging | Joining compute dies and HBM on an interposer (2.5D) or by stacking (3D) | TSMC (CoWoS, SoIC), with OSATs such as ASE and Amkor |
| Systems | Boards, racks, liquid cooling | Foxconn, Quanta, Wistron, Supermicro, Dell and others |
| Data centres | Power, cooling, buildings | Hyperscalers, neoclouds and colocation providers |

### 13.2 Leading-edge process technology

- TSMC began volume production of its N2 (2 nm-class) process in the fourth quarter of 2025, its first node with gate-all-around nanosheet transistors. TSMC claims 10 to 15% higher performance at the same power, or 25 to 30% lower power at the same performance, versus N3E, and roughly 15% higher density for mixed designs (Tom’s Hardware, December 2025). N2P and A16 (with backside power delivery) follow from late 2026.
- AMD’s MI455X uses TSMC 2 nm-class compute dies (Tom’s Hardware, July 2026); NVIDIA’s Rubin uses a 3 nm-class TSMC process (Tom’s Hardware, November 2025); AWS Trainium3 is 3 nm (AWS).
- Intel shipped Core Ultra series 3 (Panther Lake) on its 18A process in January 2026 (Intel), the first high-volume product on that node.

### 13.3 HBM: the tightest input

Every flagship accelerator needs six to twelve HBM stacks, and HBM consumes several times the wafer area of ordinary DRAM per bit. HBM4, with a 2,048-bit interface per stack, ships in 2026 parts such as NVIDIA Rubin and AMD MI455X. TrendForce reported in August 2026 that Samsung’s HBM4 yield had reached about 80% after mass production began in February, that SK hynix’s was also estimated around 80%, and that Samsung was targeting roughly 38% of the HBM market by year-end. TrendForce expects suppliers to keep pricing power through 2027 and HBM bit shipments to grow 50 to 60% in 2027 while still trailing demand. These are analyst reports, not company disclosures.

### 13.4 Advanced packaging

TSMC’s CoWoS (chip-on-wafer-on-substrate) places compute dies and HBM stacks on a silicon interposer or bridge. Capacity has been a bottleneck since the 2023 demand surge and TSMC has expanded it repeatedly. Larger packages (NVIDIA’s two-die Rubin, AMD’s 12-stack MI455X, the four-die Rubin Ultra planned for 2027) consume more interposer area each, so packaging demand grows faster than unit demand.

### 13.5 Export controls and geopolitics

US controls on advanced AI chips and chipmaking equipment, first imposed in October 2022 and tightened in 2023 and December 2024, shape where AI compute can be deployed. The Congressional Research Service summarized the state of play in December 2026 (CRS report R48642):

- January 2026: licensing for NVIDIA H200 and equivalent chips (including AMD MI325X) to China moved from a presumption of denial to case-by-case review, under conditions including third-party testing; a 25% share of proceeds was collected through a Section 232 tariff mechanism. Congress has questioned the legal authority for this.
- Approvals were reportedly granted to about ten Chinese firms by May 2026, with roughly 880,000 chips cited across applications.
- The 2025 AI Diffusion Rule was formally rescinded in November 2026, removing model-weight controls and adding remote-access requirements for data centres and licence requirements for several Southeast Asian countries and Brazil.
- HBM and advanced DRAM exports to China have been controlled since December 2024. China is pushing domestic alternatives, including Huawei’s Ascend accelerators and CXMT memory, and reportedly steers purchases toward domestic chips.

Policy in this area changes month to month; check the current rules before any decision.

### 13.6 Market structure

- NVIDIA remains the dominant supplier of AI accelerators, with its advantage resting on full-rack systems (Vera Rubin NVL72), networking and the CUDA software ecosystem as much as on chips.
- AMD competes at rack scale with Helios and an open-standards pitch (UALink, Ultra Ethernet).
- Hyperscalers increasingly deploy in-house silicon (Google TPU, AWS Trainium, Microsoft Maia, Meta MTIA) for cost and supply security, usually alongside NVIDIA GPUs.
- Client AI is led by Apple, Qualcomm, Intel, AMD and MediaTek, competing on NPU performance per watt and memory bandwidth.

### 13.7 Risks to watch

1. Geographic concentration: most leading-edge logic and advanced packaging is in Taiwan.
2. HBM and packaging supply: limits shipments regardless of chip demand.
3. Electricity: grid connections and generation for gigawatt campuses (Chapter 12).
4. Policy volatility: export controls, tariffs and licensing conditions.
5. Single-supplier tools: EUV lithography from ASML alone.

### Sources for the 2026 hardware figures in this book

- NVIDIA. Vera Rubin NVL72 product page; GB300 NVL72 product page (both read December 2026).
- NVIDIA (5 January 2026). NVIDIA Kicks Off the Next Generation of AI With Rubin. Press release.
- Tom’s Hardware (17 November 2025). Nvidia’s Vera Rubin platform in depth. Tom’s Hardware (23 July 2026). AMD takes the wraps off its Instinct MI455X. Tom’s Hardware (29 December 2025). TSMC begins volume production of 2nm-class chips.
- AMD (2025). AMD Instinct MI350 Series and Beyond. AMD blog.
- Google Cloud. TPU7x (Ironwood) documentation.
- AWS. Amazon EC2 Trn3 instance page.
- Qualcomm. Snapdragon AR1+ Gen 1 and Snapdragon 8 Elite Gen 5 product pages; X2 Elite announcement (via 9to5Google, 24 September 2025).
- Apple Newsroom (15 October 2025). Apple unleashes M5.
- Intel Newsroom (2026). Introducing Panther Lake by the numbers.
- Meta (17 September 2025). Meta Ray-Ban Display blog post.
- TrendForce (10 August 2026). Samsung’s HBM4 yield reportedly hits 80%.
- Congressional Research Service (December 2026). U.S. Export Controls and China: Advanced Semiconductors, R48642.

## Chapter 14. Future directions

The next decade of AI hardware will be shaped less by faster transistors than by moving data more cheaply: light instead of copper between chips, memory and compute merged, and three-dimensional stacking. Photonic, neuromorphic and analog computing each attack the energy of data movement, but as of 2026 only optical interconnect is in mainstream deployment.

### 14.1 Where today’s scaling runs out

- Transistor density still improves, but cost per transistor at the leading edge has stopped falling quickly, and gains per node have shrunk to tens of percent (Chapter 13).
- Reticle size caps a single die, so performance growth now comes from more dies per package and more packages per rack.
- Memory bandwidth grows more slowly than compute (Chapter 1), and energy per bit moved off-chip dominates.
- Power per rack and per campus is approaching the limits of cooling and grid supply (Chapters 6 and 12).

### 14.2 Chiplets, 3D stacking and memory

The nearest-term changes are evolutionary and already under way:

- Chiplets with standard die-to-die interfaces (such as UCIe) let designers mix process nodes and reuse dies.
- 3D stacking places SRAM or logic directly on top of compute dies, shortening wires; TSMC’s SoIC is one example.
- HBM continues to widen and stack higher (HBM4 in 2026, HBM4E planned for NVIDIA’s Rubin Ultra in 2027 per Tom’s Hardware), and memory pooling over CXL extends capacity at lower bandwidth.
- Processing near or in memory puts simple arithmetic inside memory devices to avoid moving data at all.

### 14.3 Photonics

Light carries data over distance with little loss and no resistive heating, and can multiply by interference.

- Optical interconnect is the mature application. Co-packaged optics place optical engines beside switch chips to cut the power of electrical links; NVIDIA announced silicon-photonics networking switches in 2025, with the first InfiniBand versions expected in early 2026 (Tom’s Hardware, November 2025). Google’s TPU pods have used optical circuit switches to reconfigure topology since TPU v4 (Jouppi et al., 2023).
- Optical computing performs matrix-vector products with interferometer meshes or other photonic circuits (Shen et al., 2017). Lightmatter reported a photonic processor running unmodified neural networks such as ResNet and BERT with near-electronic accuracy (Ahmed et al., 2025). Challenges remain: converting between electrical and optical signals is costly, precision is limited, and nonlinear operations are hard to do optically.

### 14.4 Neuromorphic computing

Neuromorphic chips imitate the brain’s event-driven, sparse spiking computation, spending energy only when signals change. IBM’s TrueNorth (Merolla et al., 2014) and Intel’s Loihi (Davies et al., 2018) demonstrated very low power for suitable tasks, and Intel’s Hala Point system (2024) scaled Loihi 2 to about 1.15 billion neurons. Strengths are always-on sensing, event cameras and low-power control; weaknesses are a difficult programming model and limited advantage on dense workloads such as transformers. Watch neuromorphic ideas for wearable sensing hubs (Chapter 11) rather than for training large models.

### 14.5 Analog and in-memory computing

In analog in-memory computing, weights are stored as conductances in arrays of resistive memory devices (phase-change memory, RRAM, flash). Applying input voltages to the rows produces output currents on the columns that equal the matrix-vector product, by Ohm’s and Kirchhoff’s laws, in a single step with no weight movement:

```latex
I_j = \sum_i G_{ij}\,V_i
```

IBM demonstrated an analog AI chip with tens of millions of phase-change devices performing speech recognition with competitive accuracy and high energy efficiency (Ambrogio et al., 2023), and RRAM-based chips have run diverse models (Wan et al., 2022). The obstacles are device noise and drift, limited precision, the energy and area of analog-to-digital converters, and programming the weights. The most likely first market is low-power edge inference with fixed weights, such as wearables and sensors.

### 14.6 What to watch

| Direction | Maturity in late 2026 | What would change the picture |
| --- | --- | --- |
| Chiplets and 3D stacking | Mainstream | Standard die-to-die interfaces across vendors |
| HBM4E and memory pooling | Next generation (2027) | Cost per GB and supply growth |
| Co-packaged optics for networking | Early deployment | Reliability and serviceability at data-centre scale |
| Photonic compute | Research and first products | Cheap electro-optic conversion; on-chip nonlinearity |
| Analog in-memory compute | Research prototypes | Stable, precise devices; efficient converters; compiler support |
| Neuromorphic | Research systems | A killer application in always-on sensing |
| Algorithm-hardware co-design (low-bit, sparse, linear-time models) | Mainstream and growing | Hardware that exploits unstructured sparsity efficiently |

The safest prediction is the one this book has made throughout: whatever reduces bytes moved per useful result, in software or hardware, wins.

### Summary

- Data movement, not arithmetic, limits future efficiency; new paradigms target it directly.
- Chiplets, 3D stacking, HBM growth and optical interconnect are the near-term path.
- Photonic, neuromorphic and analog compute are promising but face precision, conversion and programmability hurdles.
- Edge and wearable inference is the most likely first home for analog and neuromorphic chips.

### Reading list

- Shen et al. (2017). Deep Learning with Coherent Nanophotonic Circuits. Nature Photonics 11.
- Ahmed et al. (2025). Universal Photonic Artificial Intelligence Acceleration. Nature 640.
- Merolla et al. (2014). A Million Spiking-Neuron Integrated Circuit with a Scalable Communication Network and Interface. Science 345.
- Davies et al. (2018). Loihi: A Neuromorphic Manycore Processor with On-Chip Learning. IEEE Micro 38(1).
- Ambrogio et al. (2023). An Analog-AI Chip for Energy-Efficient Speech Recognition and Transcription. Nature 620.
- Wan et al. (2022). A Compute-in-Memory Chip Based on Resistive Random-Access Memory. Nature 608.
- Sebastian et al. (2020). Memory Devices and Applications for In-Memory Computing. Nature Nanotechnology 15.

## Appendix A. Formula sheet

| Quantity | Formula | Chapter |
| --- | --- | --- |
| Training compute | C ≈ 6ND FLOP | 1 |
| Inference compute | about 2N FLOP per token | 1 |
| Arithmetic intensity | I = FLOP / bytes moved | 1 |
| Roofline | P = min(P\_peak, I × B\_mem); ridge I\* = P\_peak / B\_mem | 1 |
| Matmul intensity | 2MKN / (b(MK + KN + MN)) | 1 |
| Decode ceiling | tokens/s ≤ B\_mem / (N × b) | 1, 5 |
| Training time | C / (chips × P\_peak × MFU) | 1 |
| Training memory (Adam, mixed precision) | about 16 bytes per parameter plus activations | 1 |
| Quantization | q = clip(round(x/s) + z); x̂ = s(q − z); error variance s²/12 | 3 |
| Block-format bits | b\_eff = b\_elem + b\_scale / G | 3 |
| Tile intensity | about T / b | 7 |
| Ring all-reduce | 2(p − 1)/p × S / B\_link + latency | 6 |
| Pipeline bubble | (p − 1) / (m + p − 1) | 6 |
| KV cache | 2 × L × n\_kv × d\_head × S × B × b | 8 |
| Speculative decoding | E\[tokens per pass\] = (1 − α^(k+1)) / (1 − α) | 8 |
| Distillation loss | (1 − λ)CE + λT² KL(p\_t^(T) ‖ p\_s^(T)) | 8 |
| Lifetime compute | 6ND\_train + 2ND\_infer | 9 |
| Battery life | t = E\_batt / Σ d\_i P\_i | 11 |
| Offload rule | offload if E\_local > E\_tx + E\_wait and latency fits | 11 |
| PUE | facility energy / IT energy | 6, 12 |
| Emissions | E\_IT × PUE × CI\_grid + embodied | 12 |
| Analog matrix-vector product | I\_j = Σ\_i G\_ij V\_i | 14 |

## Appendix B. Answers to exercises

1. Exercise 1.1: ridge point = 45 × 10^12 / 77 × 10^9 ≈ 584 operations per byte. Weights are 1.5 GB, so decode is at most 77 / 1.5 ≈ 51 tokens per second.
2. Exercise 1.2: at 25% MFU, effective throughput is 0.625 PFLOP/s per GPU, so 6.3 × 10^24 / 6.25 × 10^14 ≈ 1.0 × 10^10 GPU-seconds ≈ 2.8 million GPU-hours, about 1.05 million more.
3. Exercise 5.1: weights are 0.25 GB, so the decode ceiling rises to about 307 tokens per second (in practice other overheads dominate). Prefill for 1,000 tokens drops to 2 × 10^12 operations, about 0.1 s at 20 TOPS.
4. Exercise 5.2: 8 billion parameters at 4 bits is 4 GB, so the ceiling is 135 / 4 ≈ 34 tokens per second.

## Appendix C. Glossary

- Arithmetic intensity: FLOP performed per byte moved from a given memory level.
- BF16: 16-bit floating point with 8 exponent bits; the default training format.
- CoWoS: TSMC’s 2.5D packaging that joins compute dies and HBM on an interposer.
- Dense vs sparse peak: sparse figures assume 2:4 structured sparsity and are twice the dense figure.
- HBM: high-bandwidth memory, stacked DRAM placed beside the processor.
- KV cache: stored keys and values of past tokens used during generation.
- MFU: model FLOPs utilization, achieved model FLOP/s divided by peak.
- MX formats: OCP microscaling formats with a shared scale per 32-element block.
- NPU: neural processing unit, a low-power matrix engine in client chips.
- NVFP4: NVIDIA’s 4-bit format with an FP8 scale per 16-element block.
- PUE: power usage effectiveness, facility energy divided by IT energy.
- Roofline: performance bound set by the lower of peak compute and intensity times bandwidth.
- Scale-up / scale-out: high-bandwidth links within a rack-scale group versus the data-centre network.
- SIMT: single instruction, multiple threads; the GPU execution model.
- Systolic array: a grid of MAC cells passing data between neighbours, used in TPUs.
- Tensor core: a hardware unit performing small matrix multiply-accumulates per instruction.
- TOPS: tera (10^12) operations per second, usually INT8.

## Appendix D. Verification notes

What was checked: all 2025 to 2026 hardware specifications, product facts, energy statistics and policy facts were taken from pages opened in December 2026 and listed at the end of Chapter 13. Classic papers are cited from the literature by author, title, venue and year; they were not each re-opened during writing, so confirm page and volume numbers before formal citation.

Items that are derived, disputed or estimated:

1. GB300 per-GPU figures are derived by dividing NVIDIA’s NVL72 rack totals by 72 and halving sparse values; NVIDIA’s page lists only rack totals.
2. NVIDIA Rubin: the product page lists 19.2 TB/s HBM4 bandwidth and 3 TB/s NVLink per GPU (216 TB/s per rack); the January 2026 press release cited 3.6 TB/s per GPU (260 TB/s per rack), and earlier press reports gave other HBM4 bandwidths. This book uses the product page and flags the difference.
3. Trainium3 per-chip FP8 throughput is derived from the 144-chip UltraServer total.
4. Rack power on the order of 100 kW for Blackwell-generation racks is an approximate industry figure, not a vendor specification.
5. Wearable battery capacities, the roughly 1 W sustained heat budget for glasses, the 20 ms motion-to-photon target and the Chapter 11 power budget are planning estimates and rules of thumb; Meta has not published Ray-Ban Display’s component power budget or field of view in degrees.
6. Skin-contact temperature limits should be checked against the current edition of IEC 62368-1 for your product class.
7. The energy-per-operation table (Chapter 1) is for a 45 nm process; absolute values are lower on modern nodes.
8. HBM yields and market shares are analyst reports (TrendForce), not company disclosures. Export-control figures such as the number of approved chips are as reported by the Congressional Research Service.
9. Vendor performance and efficiency claims (for example AWS’s 4× performance per watt for Trainium3, Google’s per-prompt energy) are the vendors’ own and were not independently verified.

Hardware and policy change quickly. Treat every 2026 figure as a snapshot as of 19 December 2026.

## Appendix E. Core references

Each chapter’s reading list gives full references. If you read only ten:

1. Williams, Waterman and Patterson (2009). Roofline. Communications of the ACM.
2. Jouppi et al. (2017). In-Datacenter Performance Analysis of a Tensor Processing Unit. ISCA.
3. Micikevicius et al. (2018). Mixed Precision Training. ICLR.
4. Rouhani et al. (2023). Microscaling Data Formats for Deep Learning. arXiv:2310.10537.
5. Dao et al. (2022). FlashAttention. NeurIPS.
6. Narayanan et al. (2021). Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM. SC21.
7. Kwon et al. (2023). PagedAttention. SOSP.
8. Frantar et al. (2023). GPTQ. ICLR.
9. Sardana and Frankle (2024). Beyond Chinchilla-Optimal. ICML.
10. International Energy Agency (2025). Energy and AI.
