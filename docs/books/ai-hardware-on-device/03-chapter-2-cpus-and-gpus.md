# Chapter 2. CPUs and GPUs


GPUs dominate AI because neural networks are mostly large, regular matrix multiplications, and GPUs trade the CPU’s single-thread cleverness for thousands of simple lanes fed by very wide memory. Understanding how a GPU hides latency and where its memory hierarchy sits lets you predict which code will be fast.

## 2.1 What a CPU optimizes for

A CPU core is built to finish one instruction stream as fast as possible. It spends most of its transistors on branch prediction, out-of-order execution, deep cache hierarchies and high clock speeds. Server CPUs have tens to around two hundred cores. Each core also has vector (SIMD) units: AVX-512 on x86, NEON and SVE on Arm. Recent designs add matrix engines, such as Intel’s Advanced Matrix Extensions (AMX) and Arm’s Scalable Matrix Extension (SME), which make CPUs reasonable for small-batch inference and preprocessing.

CPUs still matter in AI systems. They run data loading, tokenization, orchestration and the operating system; they host the accelerators; and on laptops and servers without accelerators they run quantized models through libraries such as llama.cpp. NVIDIA’s Grace and Vera CPUs exist mainly to feed GPUs with memory bandwidth and coherent links.

## 2.2 What a GPU optimizes for

A GPU is built for throughput. It is organized as many streaming multiprocessors (SMs on NVIDIA, compute units on AMD). Each SM runs many threads grouped into warps of 32 (NVIDIA) or wavefronts of 32 or 64 (AMD) that execute the same instruction in lockstep. This is the single-instruction, multiple-thread (SIMT) model.

The central trick is latency hiding. A memory load from HBM takes hundreds of cycles. Instead of waiting, the SM switches instantly to another warp whose data is ready, because every resident warp keeps its registers on chip. Keeping enough warps resident (occupancy) and enough independent work in flight is what lets a GPU keep its arithmetic units busy.

## 2.3 The GPU memory hierarchy

The NVIDIA H100 (2022) is a useful teaching reference because its specifications are stable and widely documented:

| Level (H100 SXM) | Size | Scope | Notes |
| --- | --- | --- | --- |
| Registers | 256 KB per SM | One thread | Fastest; spills cost performance |
| Shared memory / L1 | Up to 228 KB per SM | One thread block | Programmer-managed tile buffer |
| L2 cache | 50 MB | Whole chip | Shared by all 132 SMs |
| HBM3 | 80 GB at 3.35 TB/s | Whole chip | Off-die, stacked DRAM |
| Host memory over PCIe or NVLink-C2C | Hundreds of GB | Node | Ten to a hundred times slower than HBM |

Fast kernels move a tile of data from HBM into shared memory once, reuse it many times from registers, and write results back once. FlashAttention (Chapter 7) is the canonical example.

## 2.4 High-bandwidth memory

HBM stacks 8 to 16 DRAM dies vertically, connected by through-silicon vias, and places the stack beside the processor on a silicon interposer. The very wide interface (1,024 bits per stack for HBM3 and 2,048 bits for HBM4) delivers far more bandwidth per watt than board-mounted memory. The cost is complex 2.5D packaging, such as TSMC’s CoWoS, which has been a supply bottleneck since 2023 (Chapter 13). Consumer GPUs and edge chips use GDDR or LPDDR instead: cheaper and larger per dollar, but slower.

## 2.5 Why GPUs won

Three events made the GPU the default AI processor. NVIDIA released CUDA in 2007, making GPUs programmable in a C-like language. In 2012, AlexNet was trained on two consumer GPUs and won the ImageNet competition by a wide margin (Krizhevsky, Sutskever and Hinton, 2012). From 2017, NVIDIA added tensor cores, dedicated matrix units that multiplied throughput for deep learning (Chapter 3). A software ecosystem of cuDNN, cuBLAS, NCCL and framework support followed, and that ecosystem is now as important a moat as the silicon.

## 2.6 Modern GPU design trends

- Multi-die packages: reticle limits cap a single die at roughly 800 mm², so flagship accelerators join two or more compute dies with a high-bandwidth die-to-die link. NVIDIA’s Blackwell (2024) and Rubin (2026) both use two reticle-sized GPU dies per package; AMD’s Instinct line uses many smaller chiplets.
- Memory per package keeps rising: 80 GB (H100), 288 GB (Blackwell Ultra and Rubin), 432 GB (AMD MI455X).
- Power per package keeps rising: from about 700 W (H100) to well over 1 kW, forcing liquid cooling (Chapter 6).
- Lower-precision tensor cores give the largest gains per generation (Chapter 3).

## 2.7 Unified memory on client chips

Apple silicon, Qualcomm Snapdragon X and Intel Lunar Lake and Panther Lake put CPU, GPU and NPU on one package sharing LPDDR memory. There is no copy across PCIe, and a laptop with 64 to 128 GB of unified memory can hold models that would not fit on a consumer GPU. The trade-off is bandwidth: Apple’s base M5 offers 153 GB/s (Apple, October 2025), versus several TB/s on data-center parts, so these machines are excellent for fitting large models and slower at generating tokens.

## Summary

- CPUs minimize latency for one thread; GPUs maximize throughput across thousands.
- GPUs hide memory latency by switching between resident warps.
- Performance comes from reusing data in registers and shared memory, not from raw HBM traffic.
- HBM and advanced packaging are as important to AI hardware as the compute dies.

## Reading list

- Krizhevsky, Sutskever and Hinton (2012). ImageNet Classification with Deep Convolutional Neural Networks. NeurIPS 2012.
- NVIDIA (2022). NVIDIA H100 Tensor Core GPU Architecture whitepaper.
- Hennessy and Patterson. Computer Architecture: A Quantitative Approach, 6th edition (2017), chapters on data-level parallelism and domain-specific architectures.
- Kirk, Hwu and El Hajj. Programming Massively Parallel Processors, 4th edition (2022).
