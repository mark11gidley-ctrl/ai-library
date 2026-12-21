# Part V: Transformers and large language models


A large language model (LLM) is a transformer trained to predict the next token on trillions of tokens of text, then adapted with instruction tuning, preference optimization and reinforcement learning into an assistant that can reason, write code and use tools. This is the fastest-moving area in the field and the one most AI roles now touch.

## 1. The transformer

The transformer (Vaswani et al., arXiv:1706.03762) processes all tokens in parallel. Each layer has two sub-blocks, each wrapped in a residual connection and normalization: multi-head self-attention, which lets every token gather information from others, and a position-wise feed-forward network.

**Scaled dot-product attention.** Queries Q, keys K and values V are linear projections of the token representations. With key dimension d\_k:

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left( \frac{QK^{\top}}{\sqrt{d_k}} + M \right) V
$$


The mask M sets future positions to negative infinity in a decoder, so each token sees only the past. Multi-head attention runs several attention operations in parallel on smaller projections and concatenates them, letting different heads track different relations.

**Three families.**

| Family | Attention | Training objective | Examples | Typical use |
| --- | --- | --- | --- | --- |
| Encoder-only | Bidirectional | Masked language modelling | BERT (arXiv:1810.04805), RoBERTa | Classification, embeddings, search |
| Decoder-only | Causal | Next-token prediction | GPT series (GPT-3, arXiv:2005.14165), Llama (arXiv:2302.13971) | Generation, chat, reasoning, code |
| Encoder–decoder | Both, plus cross-attention | Span corruption, translation | T5 (arXiv:1910.10683), BART | Translation, summarization |

Almost all frontier assistants are decoder-only.

**Modern refinements** you will see in current model cards:

- **Positional encoding:** rotary embeddings, RoPE (Su et al., arXiv:2104.09864), with scaling methods to extend context.
- **Pre-normalization with RMSNorm** and **SwiGLU** feed-forward layers.
- **Efficient attention:** multi-query and grouped-query attention share keys and values across heads to shrink the inference cache (Shazeer, arXiv:1911.02150; Ainslie et al., arXiv:2305.13245); multi-head latent attention compresses it further (DeepSeek-V2, arXiv:2405.04434).
- **Mixture of experts (MoE):** each token is routed to a few expert feed-forward networks, so total parameters grow without proportional compute (Shazeer et al., arXiv:1701.06538; Switch Transformer, arXiv:2101.03961; Mixtral, arXiv:2401.04088; DeepSeek-V3, arXiv:2412.19437).
- **Long context:** windows of hundreds of thousands to millions of tokens, enabled by better position handling, FlashAttention and sequence parallelism. Long-context recall still degrades in the middle of very long inputs (Liu et al., *Lost in the Middle*, arXiv:2307.03172).

## 2. Tokenization

Models read integer token IDs, not characters. Byte-pair encoding (Sennrich et al., arXiv:1508.07909) and SentencePiece (arXiv:1808.06226) learn sub-word vocabularies, typically 32,000 to over 200,000 entries. Tokenization explains many odd model behaviours: weak character counting, uneven cost across languages, and arithmetic errors on long numbers.

## 3. Pretraining

- **Objective.** Minimize next-token cross-entropy over a huge corpus:

$$
\mathcal{L}(\theta) = -\sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})
$$


- **Data.** Web crawls filtered for quality and deduplicated, plus code, books, papers, mathematics and synthetic data. Data curation is now a core research area; FineWeb documents a modern open pipeline (Penedo et al., arXiv:2406.17557).
- **Scaling laws.** Loss falls predictably as a power law in parameters, data and compute (Kaplan et al., arXiv:2001.08361). The Chinchilla study found compute-optimal training uses roughly 20 tokens per parameter (Hoffmann et al., arXiv:2203.15556). Practitioners now train well past that ratio because smaller, longer-trained models are cheaper to serve.
- **Stability.** Large runs need careful learning-rate schedules, loss-spike handling, checkpointing and monitoring across thousands of accelerators.

## 4. Post-training: from base model to assistant

A base model continues text; post-training makes it follow instructions, be helpful and honest, and refuse harmful requests.

1. **Supervised fine-tuning (SFT)** on curated instruction–response pairs.
2. **Reinforcement learning from human feedback (RLHF).** Train a reward model on human preference comparisons, then optimize the policy against it with PPO while a KL penalty keeps it close to the SFT model (Christiano et al., arXiv:1706.03741; Ouyang et al., *InstructGPT*, arXiv:2203.02155; Schulman et al., *PPO*, arXiv:1707.06347). The objective is:

$$
\max_{\pi_\theta} \; \mathbb{E}_{x, y \sim \pi_\theta}\big[ r_\phi(x, y) \big] - \beta\, D_{\mathrm{KL}}\big( \pi_\theta(\cdot \mid x) \,\Vert\, \pi_{\mathrm{ref}}(\cdot \mid x) \big)
$$


3. **Direct preference optimization (DPO)** solves the same KL-regularized problem in closed form and trains directly on preference pairs, with no separate reward model or RL loop (Rafailov et al., arXiv:2305.18290). Variants include IPO, KTO (arXiv:2402.01306) and ORPO.
4. **AI feedback.** Constitutional AI uses a written set of principles and model-generated critiques to supply much of the feedback signal (Bai et al., arXiv:2212.08073).
5. **Reinforcement learning with verifiable rewards (RLVR).** For mathematics, code and other checkable tasks, the reward is whether the answer is correct or the tests pass. Group Relative Policy Optimization (GRPO) removes PPO’s value network by normalizing rewards within a group of samples for the same prompt (Shao et al., *DeepSeekMath*, arXiv:2402.03300). This recipe drove the 2024–2025 wave of reasoning models (DeepSeek-AI, *DeepSeek-R1*, arXiv:2501.12948).

## 5. Reasoning and test-time compute

Models reason better when they generate intermediate steps. Chain-of-thought prompting showed this first (Wei et al., arXiv:2201.11903), and self-consistency samples several chains and takes a majority vote (Wang et al., arXiv:2203.11171). Reasoning models are now trained with RL to produce long internal chains before answering, and accuracy rises with the amount of computation spent at inference (Snell et al., arXiv:2408.03314). Process reward models score individual reasoning steps (Lightman et al., *Let’s Verify Step by Step*, arXiv:2305.20050). Open questions include how faithfully a written chain of thought reflects the model’s actual computation (Part XI).

## 6. Adapting models efficiently

- **Prompting** (zero-shot, few-shot, structured instructions, examples) is the cheapest adaptation and should be tried first.
- **Parameter-efficient fine-tuning.** LoRA trains small low-rank updates W + BA instead of the full matrix (Hu et al., arXiv:2106.09685). QLoRA fine-tunes on a 4-bit quantized base, making large models trainable on one GPU (Dettmers et al., arXiv:2305.14314).
- **Distillation** trains a small model to match a larger model’s outputs (Hinton et al., arXiv:1503.02531).
- **When to fine-tune versus prompt or retrieve.** Fine-tune for format, style, domain vocabulary or narrow skills; use retrieval for facts that change; use prompting for everything else first.

## 7. Inference and serving

- **Decoding:** greedy, temperature sampling, top-k, nucleus (top-p) sampling (Holtzman et al., arXiv:1904.09751), and constrained decoding for structured output such as JSON.
- **KV cache.** Storing past keys and values makes generation linear per token but dominates memory at long context. PagedAttention manages it like virtual memory (arXiv:2309.06180).
- **Speculative decoding.** A small draft model proposes tokens that the large model verifies in one pass, cutting latency without changing outputs (Leviathan et al., arXiv:2211.17192).
- **Quantization** to 8, 4 or fewer bits: GPTQ (arXiv:2210.17323), AWQ (arXiv:2306.00978) and FP8 or FP4 hardware formats.
- **Batching:** continuous batching keeps GPUs saturated across requests with different lengths.
- **Metrics:** time to first token, tokens per second, throughput per GPU and cost per million tokens.

## 8. Retrieval-augmented generation (RAG)

RAG grounds a model in external documents (Lewis et al., arXiv:2005.11401). A typical pipeline:

1. Chunk documents and embed them with an embedding model.
2. Store vectors in an index (FAISS, a vector database, or a hybrid with BM25 keyword search).
3. At query time, retrieve candidates, rerank them with a cross-encoder, and place the best in the prompt.
4. Generate an answer that cites its sources, and evaluate both retrieval quality (recall@k) and answer faithfulness.

Most RAG failures are retrieval failures: poor chunking, missing metadata filters or queries that do not match document wording.

## 9. Agents and tool use

An agent is an LLM in a loop: it plans, calls tools (search, code execution, APIs, a browser or a computer interface), observes results and continues until the task is done. Foundations include ReAct, which interleaves reasoning and actions (Yao et al., arXiv:2210.03629), and Toolformer (Schick et al., arXiv:2302.04761).

- **Function calling.** Models emit structured calls against a JSON schema; your code executes them and returns results.
- **Protocols.** The Model Context Protocol (MCP), introduced by Anthropic in November 2024, standardizes how applications expose tools and data to models. In December 2025 it was donated to the Linux Foundation’s new Agentic AI Foundation alongside Block’s goose and OpenAI’s AGENTS.md ([SD Times](https://sdtimes.com/ai/linux-foundation-forms-agentic-ai-foundation-to-be-new-home-for-mcp-goose-and-agents-md/)).
- **Design principles.** Keep tools few and well described, give the agent clear stopping criteria, log every step, sandbox code execution, and require human approval for irreversible actions.
- **Evaluation.** Agent benchmarks measure end-to-end task success, for example SWE-bench for real GitHub issues (Jimenez et al., arXiv:2310.06770). Reliability over many steps, not single-step skill, is the usual bottleneck.
- **Risks.** Prompt injection, where text in a web page or document hijacks the agent, is the central security problem for agents (Greshake et al., arXiv:2302.12173).

## 10. The model landscape

The field has closed frontier models from labs such as Anthropic, Google DeepMind and OpenAI, and strong open-weight families such as Llama, Mistral, Qwen, DeepSeek and Gemma. Releases arrive monthly and rankings change quickly, so this book does not list current leaders. Check model cards, independent evaluations and the leaderboards discussed in Part IX before choosing a model.

## Summary

- Transformers use attention to relate tokens; decoder-only models trained on next-token prediction dominate.
- Capability comes from scale, data quality and post-training (SFT, RLHF or DPO, and RL with verifiable rewards).
- Practical LLM work is mostly prompting, retrieval, efficient fine-tuning, serving and evaluation.
- Agents add tools and loops; reliability and prompt-injection defence are the open engineering problems.

## Further reading

- Jurafsky and Martin, *Speech and Language Processing*, 3rd ed. draft (free online).
- Raschka, *Build a Large Language Model (From Scratch)* (Manning, 2024).
- Tunstall, von Werra and Wolf, *Natural Language Processing with Transformers* (O’Reilly, revised 2022).
- Stanford CS224N (NLP with deep learning) and CS336 (language modelling from scratch), both with free materials online.
- Zhao et al., *A Survey of Large Language Models* (arXiv:2303.18223), regularly updated.
- Lambert, *Reinforcement Learning from Human Feedback* (free online book, rlhfbook.com).
