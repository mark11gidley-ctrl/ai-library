# Chapter 10. On-device and edge AI frameworks


Getting a trained model onto a device is a compile-and-validate pipeline, not a file copy: export, convert, quantize, compile for each target chip, and then re-check accuracy, speed, power and heat on the real hardware. The framework you pick is mostly decided by which devices you must support.

## 10.1 The landscape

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

## 10.2 The deployment pipeline

1. Freeze the model: pick architecture choices that the target supports (operator coverage is the most common blocker).
2. Export: capture a static graph (torch.export, ONNX export, or the framework’s converter).
3. Quantize: PTQ with a calibration set that matches real inputs, or QAT if accuracy drops (Chapter 8).
4. Compile for each target: the converter maps operators to the NPU, GPU or CPU, fuses them, plans memory, and may split the graph across units.
5. Validate accuracy on device: numerical results can differ from the server because of different kernels and rounding.
6. Profile on device: latency (first token and steady state), peak memory, energy per inference, and sustained performance after 10 or more minutes when the chip is warm.
7. Package: model size affects download size and app-store limits; consider downloading weights after install.
8. Monitor and update: track crashes, fallbacks to CPU, latency percentiles and battery impact in the field.

## 10.3 Partitioning and fallback

When an operator is not supported by the NPU, the runtime falls back to the GPU or CPU for that part. Each switch costs a data copy and synchronization, and the CPU part is often much slower. A model that is 95% on the NPU can spend most of its time in the 5% that is not. Inspect the partition report your converter produces and redesign or replace unsupported operators (for example, a custom activation) before deployment.

## 10.4 Memory techniques on device

- Memory mapping: weights stay in flash storage and are paged in on demand, so the app does not hold a full copy in RAM.
- Flash-aware inference: Apple researchers showed that loading only needed weights from flash, with sparsity prediction and windowing, can run models up to twice the size of available DRAM (Alizadeh et al., 2024).
- Weight sharing across features: one base model with small adapters (for example LoRA) per task avoids shipping many full models; Apple’s on-device design uses this pattern (Gunter et al., 2024).
- Static memory planning: compilers reuse activation buffers whose lifetimes do not overlap.

## 10.5 Microcontrollers and TinyML

At the far edge, microcontrollers with hundreds of kilobytes of SRAM and a few megabytes of flash run keyword spotting, anomaly detection and simple vision at milliwatt power. Joint design of the network and the inference scheduler makes ImageNet-scale classification feasible on such parts (Lin et al., 2020, MCUNet). MLPerf Tiny provides standard benchmarks for this class (Banbury et al., 2021). These techniques matter for wearables, where an always-on sensor hub must run continuously on almost no power (Chapter 11).

## 10.6 Choosing a stack

- Apple only: Core ML, plus the Foundation Models framework for text tasks.
- Android and cross-platform mobile: LiteRT or ExecuTorch, with vendor NPU back ends.
- Windows PCs: ONNX Runtime with vendor execution providers.
- LLMs on many kinds of hardware: llama.cpp or MLC LLM for reach; vendor SDKs for peak NPU performance.
- Custom silicon or wearables: the chip vendor’s SDK, usually layered under ExecuTorch, LiteRT or ONNX.

## Summary

- Deployment is export, quantize, compile, validate and profile, per target.
- Operator coverage and CPU fallback are the most common performance traps.
- Measure sustained, warm-device performance and energy, not just a cold benchmark.
- Memory mapping, flash-aware loading and shared adapters stretch limited RAM.

## Reading list

- David et al. (2021). TensorFlow Lite Micro: Embedded Machine Learning for TinyML Systems. MLSys 2021.
- Lin et al. (2020). MCUNet: Tiny Deep Learning on IoT Devices. NeurIPS 2020.
- Banbury et al. (2021). MLPerf Tiny Benchmark. NeurIPS Datasets and Benchmarks 2021.
- Alizadeh et al. (2024). LLM in a Flash: Efficient Large Language Model Inference with Limited Memory. ACL 2024.
- Gunter et al. (2024). Apple Intelligence Foundation Language Models. arXiv:2407.21075.
- Project documentation: Core ML, LiteRT, ExecuTorch, ONNX Runtime, Qualcomm AI Hub, OpenVINO, llama.cpp, MLC LLM.
