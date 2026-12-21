# Chapter 5. NPUs in phones and laptops


A neural processing unit (NPU) is a low-power matrix engine built into a phone or laptop chip, and it lets a device run vision, speech and small language models for a few watts. NPU TOPS ratings have climbed past 50 on laptops, but for language models the binding limit is usually memory bandwidth and capacity, not TOPS.

## 5.1 What an NPU is

Most NPUs combine an array of INT8 (and increasingly INT4, INT2 and FP8/FP16) multiply-accumulate units, a large local SRAM buffer, DMA engines that stream tiles in and out of LPDDR memory, and a small control processor. They are designed for performance per watt rather than peak performance: aggressive clock and power gating, weight compression, and fixed dataflows tuned for convolutions, matrix multiplies and attention.

A modern client chip is heterogeneous. The CPU handles control flow and small or unusual operators. The GPU handles large floating-point work and graphics. The NPU handles sustained, low-power inference such as background transcription, camera effects and always-available assistants. A runtime decides which unit runs each part of the model.

## 5.2 The major client NPUs

| Platform | NPU rating | Notes | Source |
| --- | --- | --- | --- |
| Qualcomm Snapdragon X2 Elite (laptop) | 80 TOPS | 3 nm; laptops from first half of 2026 | Qualcomm via 9to5Google, Sept 2025 |
| Intel Core Ultra series 3, Panther Lake (laptop) | Up to 180 platform TOPS (CPU + GPU + NPU) | Intel 18A process; launched January 2026 | Intel newsroom |
| Intel Core Ultra 200V, Lunar Lake (laptop) | 48 TOPS NPU | 2024 | Intel, 2024 |
| AMD Ryzen AI 300 series (laptop) | 50 TOPS NPU (XDNA 2) | 2024 | AMD, 2024 |
| Apple M5 (laptop and tablet) | 16-core Neural Engine plus a Neural Accelerator in each of 10 GPU cores | More than 4× peak GPU AI compute of M4; 153 GB/s memory | Apple, October 2025 |
| Qualcomm Snapdragon 8 Elite Gen 5 (phone) | Hexagon NPU 37% faster than previous generation | Adds INT2 and FP8 support; 16% better performance per watt | Qualcomm product page |

Microsoft’s Copilot+ PC programme (2024) set 40 NPU TOPS as the bar for its on-device Windows AI features, which is why laptop NPUs clustered between 40 and 50 TOPS in 2024 and moved higher after. Apple’s M5 is notable for a different strategy: rather than only enlarging the Neural Engine, it put matrix acceleration into every GPU core, so the GPU becomes the main engine for large models while the Neural Engine handles low-power tasks.

## 5.3 Reading a TOPS number critically

A TOPS figure is peak operations per second at a stated precision. Before comparing two, check:

1. Precision: INT8 versus INT4 doubles the number.
2. Sparsity: some ratings assume structured sparsity, doubling it again.
3. Scope: NPU only, or the whole platform (CPU + GPU + NPU) as in Intel’s 180 TOPS.
4. Sustained versus burst: phones throttle within minutes when the chip heats up.
5. Operator coverage: a model that uses an operator the NPU lacks falls back to the CPU, and the slowest part dominates.
6. Memory bandwidth: phone LPDDR5X typically gives tens of GB/s. A 64-bit LPDDR5X-9600 interface, for example, gives 9,600 MT/s × 8 bytes = 76.8 GB/s.

## 5.4 Worked calculation: an on-device language model

Take a 3-billion-parameter model quantized to 4 bits (about 1.5 GB of weights) on a phone with 76.8 GB/s of memory bandwidth.

Decode (generating tokens) is memory-bound:

$$
\text{tokens/s} \le \frac{76.8\ \text{GB/s}}{1.5\ \text{GB}} \approx 51
$$


In practice 50 to 70% of peak bandwidth is achievable, so expect roughly 25 to 35 tokens per second, comfortably faster than reading speed.

Prefill (reading the prompt) is compute-bound. A 1,000-token prompt costs about 2 × 3 × 10^9 × 1,000 = 6 × 10^12 operations. At 20 TOPS effective, that is 0.3 seconds before the first output token. Long prompts, images or documents make prefill the dominant latency on device.

Memory capacity is the other wall. A phone with 12 GB of RAM shares it with the operating system and apps, so a model plus its KV cache must usually stay under a few gigabytes. This is why production on-device models cluster around 1 to 4 billion parameters at 2 to 4 bits per weight (Chapter 9).

## 5.5 Why on-device at all

- Latency: no network round trip, and it works offline.
- Privacy: data such as messages, photos and audio need not leave the device.
- Cost: the user’s hardware pays for inference, not the provider’s data center.
- Availability: the feature works in a subway or a plane.

The costs are battery, heat, smaller models with less capability, and fragmentation across many chips and runtimes (Chapter 10). Most products therefore use a hybrid: a small on-device model for fast, private, common tasks, and a cloud model for hard ones. Apple’s 2024 foundation-model report describes exactly this split, with an on-device model of about 3 billion parameters and a larger server model (Gunter et al., 2024).

## Summary

- NPUs are integer-first, SRAM-heavy matrix engines optimized for performance per watt.
- Laptop NPUs reached 40 to 80 TOPS by 2026; platforms combine NPU, GPU and CPU.
- For on-device LLMs, bandwidth and RAM set the limits; TOPS mostly affects prefill.
- Hybrid device-plus-cloud designs are the norm.

## Exercises

1. Redo the worked calculation for a 1-billion-parameter model at 2 bits per weight. What changes for decode and for prefill?
2. A laptop offers 135 GB/s. What is the decode ceiling for an 8-billion-parameter model at 4 bits?

## Reading list

- Gunter et al. (2024). Apple Intelligence Foundation Language Models. arXiv:2407.21075.
- Ignatov et al. (2019). AI Benchmark: All About Deep Learning on Smartphones in 2019. arXiv:1910.06663.
- Apple (2025). Apple unleashes M5. Apple Newsroom, 15 October 2025.
- Qualcomm. Snapdragon 8 Elite Gen 5 product page.
- Intel (2026). Introducing Panther Lake by the numbers. Intel Newsroom.
