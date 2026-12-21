# Chapter 7. Kernels and compilers


Hardware peaks are only reached through software: kernels that tile data into fast memory and compilers that fuse operations so intermediate results never touch HBM. The same model can run several times faster after kernel and compiler work, with no change to the hardware.

## 7.1 The kernel programming model

A kernel is a function launched on the accelerator over a grid of thread blocks. In CUDA, each block runs on one SM, its threads share fast on-chip shared memory, and threads in a warp execute together (Chapter 2). AMD’s HIP mirrors CUDA closely, which makes porting largely mechanical; ROCm is the surrounding software stack. Vendor libraries supply tuned kernels: cuBLAS and CUTLASS (matrix multiply), cuDNN (neural-network primitives), NCCL and RCCL (collectives).

## 7.2 Tiling

A naive matrix multiply re-reads every input from HBM many times. A tiled kernel loads a T×T tile of A and of B into shared memory once (2T² elements) and performs 2T³ FLOP with them, so the intensity with respect to HBM grows with the tile size:

$$
I_{\text{tile}} \approx \frac{2T^{3}}{2T^{2}\,b} = \frac{T}{b}
$$


With T = 128 and BF16 (b = 2), that is 64 FLOP per byte from shared-memory reuse alone; register blocking inside the tile raises effective reuse further. Larger tiles need more on-chip memory, which is why SRAM size per SM matters.

## 7.3 Fusion

Most operations in a network other than matrix multiplies are elementwise or reductions (activation functions, normalization, residual adds, softmax). Each has intensity near 1 FLOP per byte or less, so run separately they are purely memory-bound. Fusing a chain of them into one kernel reads the input once and writes the output once. For a chain of k elementwise operations on a tensor of S bytes, fusion cuts traffic from about 2kS to about 2S.

## 7.4 FlashAttention: the canonical IO-aware kernel

Standard attention materializes the N×N score matrix in HBM, costing O(N²) memory traffic. FlashAttention computes attention block by block in on-chip SRAM, using an online softmax that keeps a running maximum and normalizer, so the full matrix is never written out (Dao et al., 2022). Memory use becomes linear in sequence length and wall-clock time falls substantially for long sequences, with exactly the same result. FlashAttention-2 improved work partitioning across warps (Dao, 2023). FlashAttention-3 exploited Hopper’s asynchronous tensor cores and data-movement units and added FP8 support (Shah et al., 2024). The idea generalizes: count the bytes, then restructure the algorithm so they stay on chip.

## 7.5 Kernel languages above CUDA

- Triton: a Python-embedded language in which you write block-level programs and the compiler handles thread-level details, shared memory and many optimizations (Tillet, Kung and Cox, 2019). Most custom kernels in PyTorch’s compiler stack are generated as Triton.
- CUTLASS and CuTe: C++ template libraries for building high-performance matrix kernels from composable tiles.
- Pallas (JAX) and similar tile languages target TPUs and GPUs from Python.

## 7.6 Graph compilers

Graph compilers take a whole model and optimize across operators: fusion, layout selection, memory planning, scheduling and code generation.

- XLA compiles JAX, TensorFlow and PyTorch/XLA programs and is the native path to TPUs.
- torch.compile (PyTorch 2) captures Python programs into graphs with TorchDynamo and generates fused kernels with TorchInductor, mostly as Triton (Ansel et al., 2024).
- MLIR is a reusable compiler infrastructure with a hierarchy of dialects for representing programs at many levels, used inside XLA, IREE and many vendor toolchains (Lattner et al., 2021).
- TVM introduced learned cost models for tuning kernels across diverse hardware back ends (Chen et al., 2018).
- Inference engines such as TensorRT and TensorRT-LLM, vLLM, SGLang and ONNX Runtime combine graph optimization with specialized serving kernels (Chapter 8 and 10).

## 7.7 A practical optimization workflow

1. Measure first. Profile with NVIDIA Nsight Systems and Nsight Compute, the PyTorch profiler, or AMD’s rocprof. Find where time goes.
2. Classify each hot kernel with the roofline: memory-bound or compute-bound?
3. Memory-bound: fuse, reduce precision, improve data layout and reuse.
4. Compute-bound: use tensor cores at the lowest acceptable precision, pick shapes that are multiples of the tile size, raise occupancy.
5. Remove gaps: overlap communication with computation, use CUDA graphs to cut launch overhead, keep the input pipeline ahead of the accelerator.
6. Only then write custom kernels, starting in Triton.

## Summary

- Tiling and fusion turn memory-bound code into compute-bound code by keeping data on chip.
- FlashAttention shows that an exact algorithm can be made much faster purely by reducing memory traffic.
- Triton, torch.compile, XLA and MLIR make most optimization automatic; profiling tells you where it is not.

## Reading list

- Dao et al. (2022). FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness. NeurIPS 2022.
- Dao (2023). FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning. arXiv:2307.08691.
- Shah et al. (2024). FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision. arXiv:2407.08608.
- Tillet, Kung and Cox (2019). Triton: An Intermediate Language and Compiler for Tiled Neural Network Computations. MAPL 2019.
- Ansel et al. (2024). PyTorch 2: Faster Machine Learning Through Dynamic Python Bytecode Transformation and Graph Compilation. ASPLOS 2024.
- Lattner et al. (2021). MLIR: Scaling Compiler Infrastructure for Domain Specific Computation. CGO 2021.
- Chen et al. (2018). TVM: An Automated End-to-End Optimizing Compiler for Deep Learning. OSDI 2018.
