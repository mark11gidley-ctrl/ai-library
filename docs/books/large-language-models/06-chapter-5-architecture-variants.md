# Chapter 5. Architecture variants


Almost every frontier language model in 2026 is a decoder-only transformer with three modifications to the 2017 design: grouped or latent attention to shrink the key–value cache, a sparse mixture of experts to decouple parameters from compute, and, increasingly, a hybrid of full attention with linear-time sequence layers for long context. This chapter explains each.

## 5.1 Encoder, decoder and encoder–decoder

| Family | Attention | Training objective | Typical use |
| --- | --- | --- | --- |
| Encoder-only (BERT) | Bidirectional | Masked-token prediction | Embeddings, classification, retrieval, reranking |
| Encoder–decoder (T5, original transformer) | Bidirectional encoder, causal decoder with cross-attention | Span corruption or translation | Translation, speech recognition (Whisper) |
| Decoder-only (GPT, Llama, Claude, Gemini, Qwen, DeepSeek) | Causal | Next-token prediction | General-purpose generation |

Decoder-only won for general models because one objective covers every task that can be written as text continuation, every token in the corpus provides a training signal, and the same weights handle the prompt and the answer. Encoders remain the workhorse for embedding and retrieval models.

## 5.2 Shrinking the KV cache: MQA, GQA and MLA

During generation, each layer stores the keys and values of every previous token (the KV cache, Chapter 12) so they are not recomputed. Its size per token is 2 × L × (number of KV heads) × d\_h values, and at long contexts it, not the weights, limits batch size and speed.

- **Multi-query attention** ([Shazeer, 2019](https://arxiv.org/abs/1911.02150)) shares one key head and one value head across all query heads, cutting the cache by a factor of h at some cost in quality.
- **Grouped-query attention** ([Ainslie et al., 2023](https://arxiv.org/abs/2305.13245)) shares each KV head among a group of query heads, for example 8 KV heads for 64 query heads. It recovers nearly full quality with an 8× smaller cache and is the default in most open models.
- **Multi-head latent attention** (MLA), introduced in [DeepSeek-V2 (2024)](https://arxiv.org/abs/2405.04434), compresses keys and values jointly into a small latent vector per token and caches only that latent, reconstructing per-head keys and values on the fly. A separate small RoPE component is carried alongside because rotation does not commute with the compression. MLA caches less than GQA while matching or exceeding full multi-head quality, and has spread to several other model families.

## 5.3 Local and sparse attention

**Sliding-window attention** restricts each token to the previous W tokens, so cost per token is constant. Stacking layers still lets information travel W × L positions. Many models interleave sliding-window layers with full-attention layers (for example, several local layers per global layer), which cuts the cache sharply while keeping some layers able to see everything. [StreamingLLM (Xiao et al., 2023)](https://arxiv.org/abs/2309.17453) found that models dump large attention weight on the first few tokens (“attention sinks”), so windowed inference must keep those tokens.

**Learned sparse attention** selects which past tokens each query attends to. DeepSeek’s V3.2 release introduced a small “lightning indexer” that scores past tokens cheaply and passes only the top-k to full attention. [DeepSeek-V4 (April 2026)](https://huggingface.co/blog/deepseekv4) alternates two compressed schemes: one compresses keys and values 4× and attends sparsely to the top-scoring compressed blocks, the other compresses 128× and attends densely. DeepSeek reports that at a 1-million-token context, V4-Pro uses about 27% of V3.2’s per-token inference FLOPs and about 10% of its KV cache (company-reported figures).

## 5.4 Mixture of experts

A mixture-of-experts (MoE) layer replaces the single MLP with E expert MLPs and a router. For each token, the router scores all experts and only the top k run:

$$
y = \sum_{i \in \mathrm{TopK}(g(x),\,k)} g_i(x)\, \mathrm{FFN}_i(x), \qquad g(x) = \mathrm{softmax}(x W_r)
$$


The idea dates to [Shazeer et al. (2017)](https://arxiv.org/abs/1701.06538) and was scaled in [GShard (2020)](https://arxiv.org/abs/2006.16668) and the [Switch Transformer (Fedus et al., 2021)](https://arxiv.org/abs/2101.03961), which routed each token to a single expert. [Mixtral 8x7B (2024)](https://arxiv.org/abs/2401.04088) brought it to strong open models (8 experts, top-2). The appeal is that **total** parameters (knowledge capacity) grow with E while **active** parameters (compute per token) grow only with k.

The trend has been toward many small experts. [DeepSeek-V3 (2024)](https://arxiv.org/abs/2412.19437) uses 256 routed experts plus one always-on shared expert, activating 8 routed experts per token, for 671 billion total and 37 billion active parameters. Alibaba’s [Qwen3.8-2.4T-A95B](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B) (open weights, 2026) uses 512 experts per layer with 10 routed and 1 shared active, for 2.4 trillion total and 95 billion active parameters.

MoE brings three engineering problems:

1. **Load balance.** Routers collapse onto a few favourite experts unless discouraged. The classic fix is an auxiliary loss rewarding uniform use. DeepSeek-V3 instead adds a per-expert bias to routing scores, nudged up for underused experts and down for overused ones, which balances load without a loss term that fights the main objective.
2. **Communication.** Experts are spread across devices, so every MoE layer performs all-to-all exchanges of tokens (expert parallelism, Chapter 7).
3. **Memory.** All experts must sit in accelerator memory at inference even though few run, so MoE models are cheap per token but expensive to host.

## 5.5 State-space models and linear attention

Linear-time sequence layers replace the T × T attention matrix with a fixed-size recurrent state. A linear recurrence updates a state matrix S as each token arrives and reads it with the query:

$$
S_t = \alpha_t\, S_{t-1} + v_t k_t^\top, \qquad o_t = S_t\, q_t
$$


Training can still be parallel (the recurrence unrolls into a structured matrix product computed in chunks), and generation needs constant memory per token instead of a growing cache. The weakness is recall: a fixed state cannot store an arbitrarily long context exactly, so pure linear models lag attention on tasks that require retrieving a specific earlier detail.

- **Structured state spaces.** [S4 (Gu et al., 2021)](https://arxiv.org/abs/2111.00396) showed state-space models could handle long sequences. [Mamba (Gu and Dao, 2023)](https://arxiv.org/abs/2312.00752) made the state update depend on the input (selectivity), letting the model choose what to remember. [Mamba-2 (Dao and Gu, 2024)](https://arxiv.org/abs/2405.21060) showed that such models and linear attention are two views of one family.
- **Delta-rule layers.** [Gated DeltaNet (Yang et al., 2024)](https://arxiv.org/abs/2412.06464) updates the state by correcting what it currently stores for a key, rather than only adding to it, plus a gate that forgets. This greatly improves recall for a linear layer.

## 5.6 Hybrid models

Since 2024 the strongest results have come from mixing a minority of full-attention layers (for exact retrieval) with a majority of linear layers (for cheap long context). [Jamba (2024)](https://arxiv.org/abs/2403.19887) interleaved Mamba and attention layers. In 2025–2026 hybrids reached the frontier of open models:

| Model | Linear layer type | Linear : full attention |
| --- | --- | --- |
| [Qwen3.8-2.4T-A95B](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B) (Alibaba, 2026) | Gated DeltaNet | 3 : 1 |
| [Kimi Linear 48B-A3B](https://arxiv.org/abs/2510.26692) (Moonshot, 2025) | Kimi Delta Attention, with MLA for full layers | about 3 : 1 |
| [Nemotron 3 Super 120B-A12B](https://arxiv.org/abs/2604.12374) (NVIDIA, 2026) | Mamba-2 | 40 : 8 |

Layer counts are taken from the models’ own cards and reports, as compiled in Sebastian Raschka’s [architecture gallery](https://sebastianraschka.com/llm-architecture-gallery/hybrid-attention/). Closed frontier labs rarely publish architectures, so whether their models are hybrid is generally unknown.

## 5.7 Long context in practice

Advertised context windows reached 1 million tokens at several labs by 2025–2026. Supporting a long window needs four things together: positional encodings that extend (Chapter 3), memory-efficient attention kernels such as FlashAttention, sequence parallelism that splits one long sequence across devices ([Ring Attention, Liu et al., 2023](https://arxiv.org/abs/2310.01889)), and continued training on genuinely long documents. A window is not the same as usable context: [Liu et al. (2023), “Lost in the Middle”](https://arxiv.org/abs/2307.03172) showed models retrieve facts at the start and end of a long input better than in the middle, and multi-step reasoning over long inputs degrades faster than simple retrieval. Long-context claims should be checked with tasks that require using many scattered facts, not just finding one.

## 5.8 Other recurring modifications

- **Multi-token prediction.** Extra heads predict tokens 2, 3 … ahead during training ([Gloeckle et al., 2024](https://arxiv.org/abs/2404.19737)); DeepSeek-V3 and several 2026 models use it to densify the training signal and to draft tokens for speculative decoding.
- **Gated attention.** Multiplying each attention head’s output by a learned sigmoid gate ([Qiu et al., 2025](https://arxiv.org/abs/2505.06708)) improves stability and reduces attention sinks; Qwen’s hybrids use it for their full-attention layers.
- **QK normalization.** Normalizing queries and keys before the dot product prevents attention logits from growing without bound, a common source of training spikes (Chapter 7).

## Key takeaways

The decoder-only transformer remains the base, but three changes dominate current designs: compressed KV caches (GQA, MLA, compressed sparse attention), sparse experts that separate knowledge capacity from per-token compute, and hybrids that keep a few full-attention layers among many linear-time layers. Each trades some simplicity for large savings at long context and large scale.
