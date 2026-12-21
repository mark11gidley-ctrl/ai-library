# Chapter 4. TPUs and other accelerators


Domain-specific accelerators win by removing everything a neural network does not need and spending the silicon on matrix units and on-chip memory. By 2026 the major alternatives to NVIDIA GPUs are Google’s TPUs, AMD’s Instinct GPUs, AWS Trainium, and a set of specialist architectures built around wafer-scale or SRAM-only designs.

## 4.1 Systolic arrays

A systolic array is a grid of multiply-accumulate cells in which data flows rhythmically from neighbour to neighbour (Kung, 1982). In a weight-stationary design, each cell holds one weight; activations stream in from one side and partial sums flow down. Each value fetched from memory is reused across a whole row or column, so the array achieves very high arithmetic intensity with short, cheap wires. The cost is flexibility: shapes that do not fill the array waste cells, and irregular operations need other units.

## 4.2 Google TPU generations

The first TPU was an inference chip deployed in 2015: a 256×256 array of 65,536 8-bit MACs giving 92 TOPS, described in Jouppi et al. (2017). Later generations added floating point for training, HBM, and a dedicated inter-chip interconnect (ICI). TPU v4 introduced optical circuit switches that reconfigure the topology of a 4,096-chip pod (Jouppi et al., 2023).

The seventh generation, Ironwood (TPU7x), is Google’s first TPU designed primarily for inference. Google Cloud’s documentation (read December 2026) lists per chip:

- 2,307 TFLOP/s BF16 and 4,614 TFLOP/s FP8 peak.
- 192 GiB HBM at 7.38 TB/s.
- 1.2 TB/s bidirectional ICI across six links; two TensorCores and four SparseCores per chip (SparseCores accelerate embedding lookups).
- Pods of up to 9,216 chips, built from 4×4×4 cubes in a 3D torus.

TPUs are programmed through XLA (Chapter 7) from JAX, PyTorch/XLA or TensorFlow, and are available only through Google Cloud.

## 4.3 Current data-center accelerators

| Accelerator | Memory | Bandwidth | Headline low-precision peak | Source |
| --- | --- | --- | --- | --- |
| NVIDIA Rubin (per GPU) | 288 GB HBM4 | 19.2 TB/s | 50 PFLOP/s NVFP4 sparse; 35 dense | NVIDIA Vera Rubin NVL72 page |
| AMD Instinct MI455X | 432 GB HBM4 | 23.3 TB/s | 40.3 PFLOP/s MXFP4 | Tom’s Hardware, July 2026 |
| NVIDIA Blackwell Ultra (GB300, per GPU) | about 288 GB HBM3E | about 8 TB/s | about 20 PFLOP/s FP4 sparse | Derived from NVIDIA GB300 NVL72 page |
| AMD Instinct MI355X | 288 GB HBM3E | 8 TB/s | 10.1 PFLOP/s MXFP4 | AMD, 2025 |
| Google TPU7x Ironwood | 192 GiB HBM | 7.38 TB/s | 4.6 PFLOP/s FP8 | Google Cloud docs |
| AWS Trainium3 | 144 GB HBM3e | 4.9 TB/s | about 2.5 PFLOP/s MXFP8 (362 PF per 144-chip UltraServer) | AWS Trn3 page |

The Trainium3 per-chip figure is the UltraServer total divided by 144. Peaks are not comparable across vendors without care: sparse versus dense, MX versus NVFP4, and boost versus sustained clocks all differ. Compare on measured benchmarks such as MLPerf (Reddi et al., 2020) and on your own workload.

## 4.4 AMD Instinct

AMD’s Instinct GPUs use chiplets: several accelerator compute dies stacked on base dies, with HBM around them. The MI355X (2025) matched NVIDIA’s 288 GB capacity; the MI455X (CDNA 5) moves the compute dies to TSMC’s 2 nm-class process with about 320 billion transistors and 432 GB of HBM4 (Tom’s Hardware, July 2026). AMD’s Helios rack joins 72 MI400-series GPUs in one coherent scale-up domain using the Ultra Accelerator Link standard (AMD, 2025). Software is ROCm, which has closed much of the gap with CUDA for mainstream PyTorch workloads.

## 4.5 AWS Trainium

Trainium is Amazon’s training and inference chip, programmed through the Neuron SDK. Trainium3 is AWS’s first 3 nm AI chip. A Trn3 UltraServer links up to 144 chips through NeuronSwitch at 2 TB/s per chip, with 20.7 TB of HBM3e and 706 TB/s aggregate bandwidth. AWS claims up to 4× better performance per watt than Trainium2 (AWS, December 2025; vendor claim, test conditions not stated).

## 4.6 Specialist architectures

- Wafer-scale: Cerebras builds one processor from an entire wafer, keeping tens of gigabytes of SRAM on chip so weights and activations rarely leave the silicon. This trades manufacturing complexity for extreme on-chip bandwidth.
- SRAM-only deterministic designs: Groq’s tensor streaming processor has no caches or HBM; the compiler schedules every data movement in advance (Abts et al., 2020). Models are spread across many chips, giving very low latency per token.
- In-house hyperscaler chips: Meta (MTIA) and Microsoft (Maia) build their own accelerators for internal inference, mainly to control cost and supply.
- Intel’s Gaudi line and a range of start-ups target specific price points or workloads.

The pattern: each design moves the memory-compute boundary. More on-chip SRAM means fewer HBM bytes per FLOP, which helps the memory-bound decode phase from Chapter 1.

## 4.7 How to choose

1. Start from the workload: training or inference, model size, context length, batch size, latency target.
2. Check that the model fits in memory per chip or per scale-up domain at the chosen precision.
3. Estimate cost per token or per training run from measured throughput, not peak FLOPs.
4. Weigh software maturity, availability, and lock-in (TPUs and Trainium are cloud-only).

## Summary

- Systolic arrays reuse data spatially and are the basis of TPUs and many NPUs.
- 2026 flagship accelerators carry 192 to 432 GB of HBM and 7 to 23 TB/s of bandwidth.
- Vendor peaks differ in format and sparsity; compare measured results.
- Specialist designs trade flexibility for on-chip memory and latency.

## Reading list

- Kung (1982). Why Systolic Architectures? IEEE Computer 15(1).
- Jouppi et al. (2017). In-Datacenter Performance Analysis of a Tensor Processing Unit. ISCA 2017.
- Jouppi et al. (2023). TPU v4: An Optically Reconfigurable Supercomputer for Machine Learning with Hardware Support for Embeddings. ISCA 2023.
- Abts et al. (2020). Think Fast: A Tensor Streaming Processor (TSP) for Accelerating Deep Learning Workloads. ISCA 2020.
- Reddi et al. (2020). MLPerf Inference Benchmark. ISCA 2020.
- Google Cloud. TPU7x (Ironwood) documentation. docs.cloud.google.com/tpu/docs/tpu7x
