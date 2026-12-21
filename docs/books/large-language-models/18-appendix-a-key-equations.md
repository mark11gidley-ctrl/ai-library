# Appendix A. Key equations


| Quantity | Equation | Chapter |
| --- | --- | --- |
| Sequence probability | p(x₁…x\_T) = ∏ p(x\_t \| x\_\<t) | 1 |
| Training loss | L = −(1/T) Σ log pθ(x\_t \| x\_\<t); perplexity = exp(L) | 1 |
| Attention | softmax(QKᵀ/√d\_k + M) V | 4 |
| RoPE relative property | ⟨R\_m q, R\_n k⟩ = ⟨q, R\_(n−m) k⟩ | 3 |
| Pre-norm block | h’ = h + Attn(Norm(h)); h’’ = h’ + FFN(Norm(h’)) | 4 |
| Dense parameter count | N ≈ 12 L d² | 4 |
| Training compute | C ≈ 6ND | 4, 8 |
| Chinchilla loss | L(N, D) = E + A/N^α + B/D^β; optimum near D ≈ 20N | 8 |
| MoE layer | y = Σ over top-k of g\_i(x) FFN\_i(x) | 5 |
| Bradley–Terry reward loss | −log σ(r(x, y\_w) − r(x, y\_l)) | 9 |
| RLHF objective | max E\[r(x, y)\] − β KL(π \|\| π\_ref) | 9 |
| DPO loss | −log σ(β log(π/π\_ref)(y\_w) − β log(π/π\_ref)(y\_l)) | 9 |
| GRPO advantage | A\_i = (r\_i − mean r) / std r over a group of G samples | 9 |
| KV cache per token | 2 × L × n\_kv × d\_h × bytes | 12 |
| Speculative decoding yield | (1 − α^(k+1)) / (1 − α) tokens per target pass | 12 |
| pass@k | 1 − C(n−c, k) / C(n, k) | 13 |
| Sparse autoencoder | f = ReLU(W\_e x + b\_e); loss = \|\|x − W\_d f\|\|² + λ\|\|f\|\|₁ | 14 |
