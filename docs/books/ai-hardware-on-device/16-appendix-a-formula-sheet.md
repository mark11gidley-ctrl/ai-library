# Appendix A. Formula sheet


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
