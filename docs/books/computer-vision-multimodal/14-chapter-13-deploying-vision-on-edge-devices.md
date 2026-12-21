# Chapter 13. Deploying vision on edge devices


Most cameras are not attached to data centres. Phones, cars, drones, factory sensors, medical devices and smart glasses must run perception locally for latency, privacy, bandwidth and reliability. Edge deployment is a co-design problem across model, numerics, runtime and hardware, and the target chip, not a desktop GPU, is the only valid benchmark.

## 13.1 The constraints

| Constraint | Typical range | Consequence |
| --- | --- | --- |
| Latency | 1–33 ms per frame for real-time (30 fps); under 20 ms motion-to-photon for AR rendering | Budget every stage, including pre- and post-processing |
| Memory | Kilobytes (microcontrollers) to a few GB (phones) | Weights plus activations must fit; activations often dominate at high resolution |
| Power and thermals | Milliwatts (always-on sensors) to tens of watts (automotive) | Sustained throughput under thermal throttling is lower than burst |
| Compute | Under 1 to several hundred TOPS (INT8) on mobile and automotive NPUs | Vendor TOPS figures assume ideal operators and sparsity |
| Operator support | Varies by NPU and runtime | Unsupported layers fall back to CPU and destroy latency |

Many vision models on edge accelerators are **memory-bandwidth bound**, not compute bound: moving weights and activations costs more time and energy than multiplying them. The roofline model makes this explicit: attainable throughput = min(peak compute, memory bandwidth × arithmetic intensity), where arithmetic intensity is operations per byte moved. Depthwise convolutions and attention at high resolution have low intensity, which is why FLOP counts mispredict real latency.

## 13.2 Quantization

Uniform affine quantization maps a real value x to an integer q with scale s and zero point z:

$$
q = \mathrm{clamp}\left( \mathrm{round}\!\left( \frac{x}{s} \right) + z,\; q_{min},\; q_{max} \right), \qquad \hat{x} = s\,(q - z)
$$


**Worked example.** Activations in a layer range from −2.0 to 6.0. For unsigned 8-bit (0 to 255), s = 8.0 / 255 ≈ 0.0314 and z = round(2.0 / 0.0314) = 64. The value 1.5 maps to round(1.5 / 0.0314) + 64 = 48 + 64 = 112, which dequantizes to 0.0314 × 48 ≈ 1.506. One outlier activation at 60.0 would stretch the range tenfold and lose most precision for ordinary values, which is why outlier handling (clipping, per-channel scales, SmoothQuant-style rebalancing) matters.

- **Post-training quantization (PTQ):** calibrate ranges on a few hundred representative images. INT8 PTQ usually costs under 1 point of accuracy for CNNs; ViTs are more sensitive because of LayerNorm and softmax outliers.
- **Quantization-aware training (QAT):** simulate quantization in the forward pass with a straight-through estimator for gradients. Recovers most of the accuracy lost to INT8 and enables INT4 weights.
- **Granularity:** per-channel weight scales are standard; per-token or per-group scales help transformers.
- **Mixed precision:** keep sensitive layers (first, last, attention softmax) in FP16.
- **Calibration data must match deployment:** night-time images, a new sensor or a new ISP can push activations outside the calibrated range.

## 13.3 Other compression methods

- **Knowledge distillation** (Hinton et al., 2015): train a small student to match a large teacher’s soft outputs or features. For detection and segmentation, feature distillation and distilled foundation encoders (MobileSAM, EfficientViT-SAM, distilled DINOv2/DINOv3 students) are highly effective.
- **Pruning:** unstructured sparsity rarely speeds up real hardware unless the accelerator supports it; structured pruning (whole channels, heads or blocks) gives real speedups. 2:4 semi-structured sparsity is supported on recent NVIDIA GPUs.
- **Efficient architecture search:** hardware-aware NAS (MnasNet, Tan et al., CVPR 2019; Once-for-All, Cai et al., ICLR 2020) optimizes directly for measured latency on a target device.
- **Token reduction** for ViTs and VLMs: token merging, lower input resolution, region-of-interest cropping and early exits.
- **Temporal reuse:** for video, run the heavy model every Nth frame and track in between, or skip computation where the image has not changed.

## 13.4 Runtimes and toolchains

| Target | Common toolchain |
| --- | --- |
| NVIDIA Jetson, automotive DRIVE, data-centre GPUs | TensorRT, often via ONNX export |
| Apple devices | Core ML (via coremltools), running on the Neural Engine, GPU or CPU |
| Android and cross-platform mobile | LiteRT (formerly TensorFlow Lite), ExecuTorch (PyTorch), ONNX Runtime Mobile, vendor NPU SDKs such as Qualcomm AI Engine Direct |
| Intel CPUs, GPUs and NPUs | OpenVINO |
| Microcontrollers | LiteRT for Microcontrollers, vendor-specific compilers |
| Browsers | WebGPU and WebAssembly backends (ONNX Runtime Web, Transformers.js) |

Export is where many projects lose weeks. Freeze dynamic shapes where possible, replace exotic operators, validate numerical parity layer by layer against the training framework, and keep a regression test that compares outputs on a fixed image set after every conversion.

## 13.5 On-device vision-language models

Small VLMs now run on phones and laptops. The bottleneck is usually the vision encoder’s time to first token at high resolution, not LLM decoding. FastVLM (Vasu et al., CVPR 2025) reduces this with a hybrid encoder that emits fewer, higher-quality tokens. General strategies: a compact encoder (SigLIP-small class or a hybrid), aggressive token merging, an LLM of 0.5–4B parameters with 4-bit weights, and caching image embeddings across turns. For always-on wearables, split the work: a tiny always-on detector or wake model on a low-power core, with the VLM invoked only on user request or on a trigger, possibly offloaded to a paired phone.

## 13.6 A deployment workflow

1. Define the operating envelope: target device, frame rate, resolution, power budget, accuracy floor on a deployment-like test set.
2. Benchmark candidate architectures on the device early, before training at scale.
3. Train or fine-tune with the deployment resolution and augmentations matching the device camera and ISP.
4. Distil and quantize; compare accuracy and latency at each step.
5. Export, verify numerical parity and check that every operator runs on the accelerator.
6. Profile the whole pipeline: capture, ISP, resize, colour conversion, inference, post-processing, rendering.
7. Test sustained performance under thermal load and battery saver modes.
8. Monitor in the field: log confidence distributions and sampled failures (with consent) to catch drift.

## Chapter summary

- Edge vision is bound by latency, memory, power and operator support; measure on the target chip.
- Many models are memory-bandwidth bound; FLOPs mispredict latency.
- INT8 quantization is routine; calibrate on deployment-like data and watch for outliers, especially in ViTs.
- Distillation, structured pruning, hardware-aware NAS and token reduction are the main compression levers.
- On-device VLMs are limited by encoder latency; split always-on sensing from on-demand reasoning.

## Reading list

- Jacob, B. et al. “Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference.” *CVPR*, 2018.
- Hinton, G., Vinyals, O. and Dean, J. “Distilling the Knowledge in a Neural Network.” arXiv:1503.02531, 2015.
- Tan, M. et al. “MnasNet: Platform-Aware Neural Architecture Search for Mobile.” *CVPR*, 2019.
- Cai, H. et al. “Once-for-All: Train One Network and Specialize it for Efficient Deployment.” *ICLR*, 2020.
- Williams, S., Waterman, A. and Patterson, D. “Roofline: An Insightful Visual Performance Model for Multicore Architectures.” *Communications of the ACM*, 2009.
- Vasu, P. K. A. et al. “FastVLM: Efficient Vision Encoding for Vision Language Models.” *CVPR*, 2025 ([arXiv:2412.13303](https://arxiv.org/abs/2412.13303)).
