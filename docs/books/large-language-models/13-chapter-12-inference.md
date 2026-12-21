# Chapter 12. Inference


Serving a language model is limited mostly by memory bandwidth, not arithmetic: each new token requires reading every active weight and the whole KV cache from memory once. Nearly every inference optimization either reads less (quantization, smaller caches, sparsity), reads once for many requests (batching), or produces several tokens per read (speculative decoding).

## 12.1 Prefill and decode

Generation has two phases with opposite profiles.

- **Prefill** processes the whole prompt in one parallel pass, filling the KV cache. It is compute-bound, like training, and determines time to first token (TTFT).
- **Decode** generates one token at a time. Each step does little arithmetic per byte of weights read, so it is bandwidth-bound and determines time per output token (TPOT).

**Worked example.** A dense 70-billion-parameter model in BF16 occupies 140 GB. An accelerator with about 3.35 TB/s of memory bandwidth (an H100 SXM) can read those weights at most about 24 times per second, so a single request cannot decode faster than roughly 24 tokens per second on one such chip, however much compute it has. Spreading the model across several chips, quantizing it, or batching many requests are the only ways around this ceiling.

Because the phases differ, large deployments increasingly run them on separate pools of machines and transfer the KV cache between them (disaggregated serving, analysed in [DistServe, Zhong et al., 2024](https://arxiv.org/abs/2401.09670)).

## 12.2 The KV cache

The cache stores keys and values for every layer and every prior token:

$$
\text{KV bytes per token} = 2 \times L \times n_{kv} \times d_h \times \text{bytes per value}
$$


For a model with 80 layers, 8 KV heads (GQA), head width 128 and BF16 values, that is 2 × 80 × 8 × 128 × 2 = 327,680 bytes, about 0.33 MB per token. A single 128,000-token context therefore needs about 42 GB of cache; with full multi-head attention (64 KV heads) it would need eight times as much. This is why GQA, MLA, sliding windows, hybrid linear layers and cache quantization matter so much (Chapter 5).

**Cache management.** [PagedAttention (Kwon et al., 2023, the vLLM paper)](https://arxiv.org/abs/2309.06180) stores the cache in fixed-size blocks, like virtual memory pages, eliminating fragmentation and letting requests share blocks. **Prefix caching** reuses the cache for identical prompt prefixes (system prompts, long documents, earlier conversation turns), which is why providers charge much less for cached input tokens.

## 12.3 Batching

Batching amortizes each read of the weights across many requests. Static batching wastes capacity when sequences finish at different times. **Continuous batching** (introduced by the Orca serving system, OSDI 2022) adds and removes requests at every decode step, keeping the batch full. The operator’s trade-off is throughput versus latency: bigger batches give more tokens per second per chip but slower tokens for each user.

## 12.4 Sampling

The model outputs logits; a decoding rule picks the token.

| Method | Rule | Effect |
| --- | --- | --- |
| Greedy | Take the highest-probability token | Deterministic; prone to repetition |
| Temperature τ | Divide logits by τ before the softmax | τ < 1 sharpens, τ > 1 flattens the distribution |
| Top-k | Sample from the k most likely tokens | Cuts off the long tail |
| Top-p (nucleus) | Sample from the smallest set whose probabilities sum to p | Adapts the candidate set to the model’s confidence |
| Min-p | Keep tokens with probability at least a fraction of the top token’s | Stable at higher temperatures |

**Constrained decoding** masks tokens that would violate a grammar or JSON schema at each step, guaranteeing valid structured output.

## 12.5 Speculative decoding

A small draft model proposes k tokens cheaply; the large target model checks all of them in one parallel pass, which costs about the same as generating one token. [Leviathan et al. (2022)](https://arxiv.org/abs/2211.17192) and [Chen et al. (2023)](https://arxiv.org/abs/2302.01318) gave an acceptance rule that leaves the output distribution exactly unchanged: accept draft token x with probability min(1, p(x)/q(x)), where p is the target’s probability and q the draft’s; on rejection, resample from the normalized positive part of p − q and discard the rest of the draft.

If each token is accepted with probability α, the expected number of tokens per target pass is (1 − α^(k+1)) / (1 − α). With α = 0.8 and k = 4 drafts, that is (1 − 0.328) / 0.2 ≈ 3.4 tokens per pass. Variants avoid a separate draft model: [Medusa (Cai et al., 2024)](https://arxiv.org/abs/2401.10774) adds extra prediction heads, [EAGLE (Li et al., 2024)](https://arxiv.org/abs/2401.15077) drafts from the target’s own hidden features, and models trained with multi-token prediction (Chapter 5) can draft with their MTP modules.

## 12.6 Quantization

Storing weights in fewer bits reduces memory and bandwidth proportionally.

- **8-bit.** [LLM.int8() (Dettmers et al., 2022)](https://arxiv.org/abs/2208.07339) found that a few outlier feature dimensions break naive 8-bit quantization and handled them in higher precision. [SmoothQuant (Xiao et al., 2022)](https://arxiv.org/abs/2211.10438) migrates outliers from activations into weights so both can be 8-bit. FP8 is now a standard serving format on recent hardware.
- **4-bit weights.** [GPTQ (Frantar et al., 2022)](https://arxiv.org/abs/2210.17323) quantizes layer by layer using second-order information to compensate errors; [AWQ (Lin et al., 2023)](https://arxiv.org/abs/2306.00978) protects the weights that matter most for activations. 4-bit weight-only quantization usually costs little quality on large models. Hardware support for 4-bit floating-point formats arrived with NVIDIA’s Blackwell generation, and DeepSeek-V4 ships expert weights in FP4.
- **KV cache quantization.** Storing keys and values in 8 or even 2 to 4 bits ([KIVI, Liu et al., 2024](https://arxiv.org/abs/2402.02750)) multiplies the context or batch a chip can hold.
- **Fine-tuning quantized models.** [QLoRA (Dettmers et al., 2023)](https://arxiv.org/abs/2305.14314) trains low-rank adapters on top of a frozen 4-bit model, putting fine-tuning of large models within reach of a single GPU.

Quality loss grows as bits fall and is usually larger on smaller models, long reasoning, and less common languages; always evaluate the quantized model on the target tasks.

## 12.7 Serving metrics

| Metric | Meaning |
| --- | --- |
| TTFT | Time to first token; dominated by prefill and queueing |
| TPOT or ITL | Time per output token (inter-token latency) |
| Throughput | Output tokens per second per chip, at a stated latency target |
| Goodput | Requests served within their latency targets per second |
| Cost per million tokens | The figure that pricing is built on, separately for input, cached input and output |

Reasoning models shift the balance toward decode: a single answer may involve tens of thousands of thinking tokens, making TPOT and cache size the dominant costs.

## Key takeaways

Decoding is bandwidth-bound, so serving speed depends on how many bytes must be read per token. The KV cache is the central object, managed with paging, prefix reuse and compression; continuous batching keeps chips busy; speculative decoding produces several tokens per expensive pass without changing outputs; and quantization to 8 or 4 bits cuts memory with small, task-dependent quality losses.
