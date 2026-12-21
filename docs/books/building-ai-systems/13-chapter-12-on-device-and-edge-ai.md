# Chapter 12: On-device and edge AI


Run a model on the device when privacy, offline use, latency or per-request cost matters more than peak capability. Small open-weight models, now available from 2 to 4 billion effective parameters, handle classification, extraction, summarisation, autocomplete and simple assistants well on phones and laptops. Route hard requests to the cloud.

## 12.1 Why and why not

| On device wins | Cloud wins |
| --- | --- |
| Data never leaves the device | Highest capability and largest context |
| Works offline and in poor connectivity | No device memory, battery or thermal limits |
| No per-request serving cost | One model version for every user; instant updates |
| Lowest latency for short tasks | Easier monitoring and evaluation |

## 12.2 The constraints

- **Memory** is the hard limit. Weights plus KV cache must fit alongside the operating system and other apps.
- **Bandwidth** sets decode speed: tokens per second is roughly memory bandwidth divided by model size in bytes.
- **Power and heat:** sustained generation drains batteries and triggers thermal throttling, so measure over minutes, not seconds.
- **Download size:** a multi-gigabyte model is a significant first-run cost for users on mobile data.

A quick estimate tells you whether a model can fit at all. Weights take parameters × bits ÷ 8 bytes, plus runtime overhead; add the KV cache from Chapter 8. **Tested**:

```python
"""Will this model fit on the device? Rough memory estimate."""
def model_memory_gb(params_b: float, bits: float, overhead: float = 1.2) -> float:
    """Weights only, plus ~20% for runtime buffers; KV cache comes on top (see ch8)."""
    return params_b * 1e9 * bits / 8 / 1e9 * overhead

if __name__ == "__main__":
    for p, bits in [(3, 16), (3, 4), (8, 4), (27, 4)]:
        print(f"{p}B @ {bits}-bit ~ {model_memory_gb(p, bits):.1f} GB")
    assert round(model_memory_gb(8, 4), 1) == 4.8
# prints: 3B @ 16-bit ~ 7.2 GB / 3B @ 4-bit ~ 1.8 GB / 8B @ 4-bit ~ 4.8 GB / 27B @ 4-bit ~ 16.2 GB
```

The 20 percent overhead is a rule of thumb; measure peak memory on the target device.

## 12.3 Making models small

1. **Start small.** Pick a model designed for devices, such as the Gemma 4 E2B and E4B variants ([Gemma 4 announcement](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)).
2. **Quantize** to 4 or 8 bits (Chapter 8). On devices, 4-bit weights are the usual starting point.
3. **Distil** a task-specific model from a larger one (Chapter 5). A small model fine-tuned for one job often beats a larger general model on that job.
4. **Evaluate on the device,** with the exact runtime and quantization you ship. Kernels differ across hardware, and quality can differ too.

## 12.4 Runtimes

| Runtime | Platforms | Notes |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | CPU, GPU, Apple silicon, many devices | GGUF quantized models; the base of many local apps |
| [MLX](https://pypi.org/project/mlx/) | Apple silicon | Apple’s array framework; v0.33.0 released 2026-12-18 |
| [ExecuTorch](https://pytorch.org/blog/introducing-executorch-1-0/) | iOS, Android, embedded | PyTorch’s on-device runtime; 1.0 announced 2025-10-22 |
| [LiteRT](https://developers.googleblog.com/en/tensorflow-lite-is-now-litert/) | Android, iOS, embedded, web | The new name for TensorFlow Lite since September 2024 |
| [ONNX Runtime](https://pypi.org/project/onnxruntime/) | Cross-platform, many hardware accelerators | Portable format; v1.32.0 released 2026-11-13 |
| [Apple Foundation Models framework](https://developer.apple.com/foundation-models-framework/) | Apple platforms | Swift API to Apple’s on-device model, with guided generation and tool calling |

Core ML remains Apple’s format for running your own models on Apple neural engines; Android devices expose NPUs through vendor and platform delegates. Choose the runtime your target hardware accelerates best, and benchmark before committing.

## 12.5 Hybrid designs

The most practical pattern is a local model with a cloud fallback. The device model handles common, privacy-sensitive or latency-critical requests; a router escalates hard requests, with the user’s consent where data leaves the device. Keep the interface identical on both paths so the app does not care which model answered.

## 12.6 Shipping and updating

- Download models after install, on Wi-Fi by default, with integrity checks and resumable transfers.
- Version models separately from the app, and keep the ability to roll back.
- Collect opt-in, privacy-preserving telemetry on latency, memory, crashes and aggregate quality signals.
- Test on the oldest and cheapest devices you support, not only the newest.
