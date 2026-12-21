# Chapter 8. Efficient inference


Inference cost is set by bytes per token, so the most effective techniques shrink the weights, shrink the KV cache, or produce more tokens per pass over the weights. Combined well, quantization, caching, batching and speculative decoding cut serving cost by an order of magnitude without a meaningful loss of quality.

## 8.1 Quantization

Quantization stores and computes with fewer bits (Chapter 3). There are two families.

- Post-training quantization (PTQ) converts a trained model using a small calibration set. It is cheap and the default.
- Quantization-aware training (QAT) simulates low precision during training or fine-tuning so the model adapts. It recovers more accuracy at very low bit widths and is how most 2-bit and 3-bit production models are made.

Language models raise two specific problems. First, a few activation channels carry outliers far larger than the rest, which ruin a shared INT8 scale (Dettmers et al., 2022). Second, errors compound across dozens of layers. Key methods and what they solve:

| Method | Quantizes | Core idea | Reference |
| --- | --- | --- | --- |
| LLM.int8() | Weights and activations to 8 bits | Keep outlier channels in 16-bit | Dettmers et al., 2022 |
| SmoothQuant | W8A8 | Move activation outliers into weights with a per-channel scale | Xiao et al., 2023 |
| GPTQ | Weights to 3 to 4 bits | Second-order (Hessian-based) error compensation, layer by layer | Frantar et al., 2023 |
| AWQ | Weights to 4 bits | Protect the weights that see large activations | Lin et al., 2024 |
| QLoRA (NF4) | Weights to 4 bits for fine-tuning | Normal-float data type plus low-rank adapters | Dettmers et al., 2023 |
| KIVI | KV cache to 2 bits | Per-channel keys, per-token values | Liu et al., 2024 |
| BitNet b1.58 | Weights to ternary \{−1, 0, +1\} | Trained from scratch at 1.58 bits | Ma et al., 2024 |

Practical guidance: FP8 or INT8 weights and activations are near-lossless for most models; 4-bit weights with 16-bit or 8-bit activations are standard; below 4 bits, use QAT and evaluate on your real tasks.

## 8.2 Pruning and sparsity

Pruning removes weights. Unstructured pruning zeroes individual weights by magnitude or by an error estimate; large networks tolerate high sparsity (Han et al., 2015), and the lottery-ticket hypothesis suggests sparse subnetworks can train well from the start (Frankle and Carbin, 2019). SparseGPT prunes large language models to 50% or more in one shot with modest loss (Frantar and Alistarh, 2023), and Wanda does so using weights times activation norms with no weight update (Sun et al., 2024).

Unstructured sparsity rarely speeds up dense hardware. Speedups need structure:

- 2:4 structured sparsity (two non-zeros in every group of four) is supported by NVIDIA tensor cores since Ampere and doubles peak throughput (Mishra et al., 2021). Vendor “sparse” peaks assume it.
- Structured pruning removes whole channels, attention heads or layers, producing a smaller dense model. Pruning followed by distillation can create a family of smaller models from one large one at a fraction of the training cost (Muralidharan et al., 2024).
- Mixture-of-experts models are sparse by design: each token activates only a few experts, so compute per token tracks active parameters while memory tracks total parameters.

## 8.3 Distillation

Knowledge distillation trains a small student to match a large teacher’s output distribution, which carries more information per example than hard labels (Hinton, Vinyals and Dean, 2015):

$$
\mathcal{L} = (1-\lambda)\,\mathcal{L}_{\text{CE}}(y, p_s) + \lambda\,T^{2}\,\mathrm{KL}\!\left(p_t^{(T)} \,\|\, p_s^{(T)}\right)
$$


where p^(T) are softmax outputs at temperature T. DistilBERT kept about 97% of BERT’s language-understanding performance with 40% fewer parameters (Sanh et al., 2019). Most strong small language models today are distilled from larger ones, either on logits or on teacher-generated data (Chapter 9).

## 8.4 The KV cache

During generation, each layer stores the keys and values of all previous tokens so they are not recomputed. Its size is:

$$
M_{\text{KV}} = 2 \times L \times n_{\text{kv}} \times d_{\text{head}} \times S \times B \times b
$$


for L layers, n\_kv key-value heads of dimension d\_head, sequence length S, batch B and b bytes per value.

Worked example: a 70-billion-parameter-class model with L = 80, n\_kv = 8, d\_head = 128, in BF16 (b = 2), needs 2 × 80 × 8 × 128 × 2 = 327,680 bytes, about 0.33 MB per token. A single 128,000-token context needs about 42 GB, more than half the size of the FP8 weights. With 64 full attention heads instead of 8 shared ones, it would be eight times larger.

Techniques that shrink or manage it:

1. Fewer KV heads: multi-query attention (Shazeer, 2019) and grouped-query attention (Ainslie et al., 2023) share keys and values across query heads.
2. Latent compression: multi-head latent attention stores a low-rank latent instead of full keys and values (DeepSeek-AI, 2024, DeepSeek-V2).
3. Paging: PagedAttention allocates the cache in fixed blocks like virtual memory, removing fragmentation and allowing sharing between requests (Kwon et al., 2023).
4. Prefix caching: reuse the cache for shared system prompts and documents across requests.
5. Quantized KV: 8-bit or lower (KIVI, above).
6. Eviction: keep recent tokens plus a few important or initial “sink” tokens (Zhang et al., 2023; Xiao et al., 2024). This changes outputs, so evaluate carefully.

## 8.5 Batching and scheduling

Continuous (iteration-level) batching adds and removes requests at every generation step rather than waiting for a whole batch to finish (Yu et al., 2022). It is standard in vLLM, SGLang and TensorRT-LLM. Disaggregated serving runs the compute-bound prefill phase and the memory-bound decode phase on separate pools of hardware tuned for each (Patel et al., 2024; Zhong et al., 2024). NVIDIA’s Rubin CPX, a GDDR7-based part for long-context prefill, is a hardware version of the same idea.

## 8.6 Speculative decoding

A small draft model proposes k tokens; the large model verifies all of them in one forward pass and accepts the longest correct prefix, using a rejection rule that leaves the output distribution exactly unchanged (Leviathan, Kalman and Matias, 2023; Chen et al., 2023). If each draft token is accepted with probability α, the expected tokens produced per large-model pass is:

$$
E[\text{tokens}] = \frac{1-\alpha^{k+1}}{1-\alpha}
$$


With α = 0.8 and k = 4, that is about 3.4 tokens per pass. Because decode is memory-bound, verifying several tokens costs little more than generating one, so a 2× to 3× speedup is common. Medusa adds extra prediction heads instead of a separate draft model (Cai et al., 2024); EAGLE drafts at the feature level (Li et al., 2024).

## 8.7 A serving optimization playbook

1. Pick the smallest model that meets the quality bar (Chapter 9).
2. Quantize weights to FP8 or 4-bit; quantize the KV cache if contexts are long.
3. Use an engine with paged KV cache, continuous batching and prefix caching.
4. Choose GQA or MLA architectures when training your own model.
5. Add speculative decoding for latency-sensitive traffic.
6. Separate prefill and decode at large scale.
7. Measure cost per million tokens at your latency target, not peak throughput.

## Summary

- Quantization is the single biggest lever; outliers are the main obstacle in LLMs.
- Sparsity helps only when hardware can exploit its structure.
- The KV cache can exceed the weights for long contexts; GQA, MLA, paging and quantization tame it.
- Speculative decoding converts idle compute into extra tokens without changing outputs.

## Reading list

- Dettmers et al. (2022). LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale. NeurIPS 2022.
- Xiao et al. (2023). SmoothQuant. ICML 2023.
- Frantar et al. (2023). GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers. ICLR 2023.
- Lin et al. (2024). AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration. MLSys 2024.
- Dettmers et al. (2023). QLoRA: Efficient Finetuning of Quantized LLMs. NeurIPS 2023.
- Liu et al. (2024). KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache. ICML 2024.
- Ma et al. (2024). The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits. arXiv:2402.17764.
- Han et al. (2015). Learning both Weights and Connections for Efficient Neural Networks. NeurIPS 2015.
- Frankle and Carbin (2019). The Lottery Ticket Hypothesis. ICLR 2019.
- Frantar and Alistarh (2023). SparseGPT. ICML 2023.
- Sun et al. (2024). A Simple and Effective Pruning Approach for Large Language Models (Wanda). ICLR 2024.
- Mishra et al. (2021). Accelerating Sparse Deep Neural Networks. arXiv:2104.08378.
- Muralidharan et al. (2024). Compact Language Models via Pruning and Knowledge Distillation. NeurIPS 2024.
- Hinton, Vinyals and Dean (2015). Distilling the Knowledge in a Neural Network. arXiv:1503.02531.
- Sanh et al. (2019). DistilBERT. arXiv:1910.01108.
- Shazeer (2019). Fast Transformer Decoding: One Write-Head is All You Need. arXiv:1911.02150.
- Ainslie et al. (2023). GQA. EMNLP 2023.
- DeepSeek-AI (2024). DeepSeek-V2. arXiv:2405.04434.
- Kwon et al. (2023). Efficient Memory Management for Large Language Model Serving with PagedAttention. SOSP 2023.
- Zhang et al. (2023). H2O: Heavy-Hitter Oracle for Efficient Generative Inference. NeurIPS 2023.
- Xiao et al. (2024). Efficient Streaming Language Models with Attention Sinks. ICLR 2024.
- Yu et al. (2022). Orca: A Distributed Serving System for Transformer-Based Generative Models. OSDI 2022.
- Patel et al. (2024). Splitwise: Efficient Generative LLM Inference Using Phase Splitting. ISCA 2024.
- Zhong et al. (2024). DistServe. OSDI 2024.
- Leviathan, Kalman and Matias (2023). Fast Inference from Transformers via Speculative Decoding. ICML 2023.
- Chen et al. (2023). Accelerating Large Language Model Decoding with Speculative Sampling. arXiv:2302.01318.
- Cai et al. (2024). Medusa. ICML 2024.
- Li et al. (2024). EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty. ICML 2024.
