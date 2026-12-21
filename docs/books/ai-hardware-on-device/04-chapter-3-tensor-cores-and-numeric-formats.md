# Chapter 3. Tensor cores and numeric formats


Halving the bits per number roughly doubles matrix throughput and halves memory traffic, which is why precision has fallen from 32 bits to 4 bits in a decade. The engineering challenge is keeping accuracy while doing it, and the answer has been ever finer-grained scaling.

## 3.1 Tensor cores

A tensor core is a hardware unit that performs a small matrix multiply-accumulate, D = A×B + C, as a single operation across a warp or a group of warps. Instead of one fused multiply-add per lane per cycle, it completes hundreds or thousands of multiply-adds per instruction. NVIDIA introduced them with Volta in 2017; AMD calls theirs matrix cores, Intel calls theirs XMX, and TPUs use systolic arrays to the same end (Chapter 4).

The ratio across formats is close to 2× per halving of width. NVIDIA’s GB300 NVL72 rack, for example, is rated (with sparsity) at 180 PFLOP/s TF32, 360 BF16, 720 FP8 and 1,440 FP4 (NVIDIA product page, read December 2026). Inputs are low precision; accumulation is normally FP32 to avoid losing small contributions in long sums.

## 3.2 Floating-point anatomy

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

## 3.3 Integer formats and the quantization equation

Integer formats store evenly spaced values. Affine quantization maps a real value x to an integer q with a scale s and zero point z:

$$
q = \operatorname{clip}\!\left(\operatorname{round}\!\left(\frac{x}{s}\right) + z,\; q_{\min},\; q_{\max}\right) \qquad \hat{x} = s\,(q - z)
$$


For symmetric quantization z = 0 and s = max|x| / (2^(n−1) − 1). Rounding error is roughly uniform on \[−s/2, s/2\], so its variance is s²/12. One large outlier inflates s for the whole group and wastes resolution on everyone else, which motivates per-channel and per-block scales.

INT8 is the workhorse of edge NPUs. INT4 is common for LLM weights (Chapter 8). Mobile NPUs such as the Snapdragon 8 Elite Gen 5 now also accept INT2 and FP8 (Qualcomm, 2025).

## 3.4 Block scaling: MX and NVFP4

The Open Compute Project Microscaling (MX) specification groups 32 consecutive elements and gives them one shared 8-bit power-of-two scale (Rouhani et al., 2023). MXFP8, MXFP6, MXFP4 and MXINT8 are defined this way, and AMD’s MI355X and MI455X and AWS Trainium3 quote performance in MX formats.

NVIDIA’s NVFP4, introduced with Blackwell, uses smaller blocks of 16 elements with an FP8 (E4M3) scale per block plus a per-tensor FP32 scale. The finer, non-power-of-two scale tracks local magnitudes more closely, at the cost of slightly more metadata. Effective storage per value is therefore:

$$
b_{\text{eff}} = b_{\text{elem}} + \frac{b_{\text{scale}}}{G} \qquad \text{MXFP4: } 4 + \tfrac{8}{32} = 4.25 \text{ bits} \qquad \text{NVFP4: } 4 + \tfrac{8}{16} = 4.5 \text{ bits}
$$


## 3.5 Training in low precision

The recipe has evolved in steps:

1. FP32 everywhere (before 2017).
2. Mixed precision: FP16 or BF16 compute with FP32 master weights (Micikevicius et al., 2018).
3. FP8 for matrix multiplies with per-tensor scaling, using E4M3 forward and E5M2 for gradients (Micikevicius et al., 2022).
4. FP8 with fine-grained block scaling at frontier scale: DeepSeek-V3 trained with tile-wise and block-wise FP8 scaling and higher-precision accumulation (DeepSeek-AI, 2024).
5. FP4 training with block formats such as NVFP4, which NVIDIA rates separately for Rubin (35 PFLOP/s dense NVFP4 training per GPU, NVIDIA product page). Treat FP4 pretraining as an active research area: published recipes keep sensitive layers and accumulations at higher precision.

## 3.6 Choosing a format

- Training: BF16 is the safe default. FP8 is production-ready on Hopper, Blackwell, MI300-series and later parts with a tested recipe. FP4 needs care.
- Data-center inference: FP8 is near-lossless for most LLMs; FP4 and INT4 weights are standard for cost-sensitive serving after calibration.
- Edge inference: INT8 activations with INT8 or INT4 weights, because NPUs are built around integer arithmetic.
- Always measure task accuracy, not just perplexity, after changing format.

## Summary

- Each halving of bit width roughly doubles tensor-core throughput and halves bytes moved.
- Exponent bits buy range; mantissa bits buy precision; BF16 won training by keeping range.
- Block scaling (MX, NVFP4) makes 4-bit and 6-bit formats usable.
- Accumulate in FP32 and keep a few sensitive operations in higher precision.

## Reading list

- Micikevicius et al. (2018). Mixed Precision Training. ICLR 2018.
- Micikevicius et al. (2022). FP8 Formats for Deep Learning. arXiv:2209.05433.
- Rouhani et al. (2023). Microscaling Data Formats for Deep Learning. arXiv:2310.10537.
- DeepSeek-AI (2024). DeepSeek-V3 Technical Report. arXiv:2412.19437.
- Kalamkar et al. (2019). A Study of BFLOAT16 for Deep Learning Training. arXiv:1905.12322.
