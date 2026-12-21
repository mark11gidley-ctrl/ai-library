# Large Language Models in Depth

*A technical companion to The AI Specialist’s Handbook*

Dec 19, 2026 · @Mark Gidley

## Preface

This book explains how a large language model works, from the bytes it reads to the tokens it writes, at the depth an AI specialist needs to build, train, evaluate or reason about one. It is the technical companion to *The AI Specialist’s Handbook*: the Handbook gives the map of the field, and this book walks one region of it in detail.

**Who it is for.** Readers who know linear algebra, probability and basic deep learning (backpropagation, softmax, cross-entropy). The companion *Mathematics for AI* workbook covers those foundations. Building applications on top of models, and the policy questions models raise, are covered by the other companion books, so this one stays on the model itself.

**How to read it.** Chapters 1 to 5 describe what a model *is*: history, tokens, embeddings, attention and the architectures built from it. Chapters 6 to 9 describe how a model is *made*: data, training at scale, scaling laws and post-training. Chapters 10 to 13 describe how a model is *used and measured*: reasoning, multimodality, inference and evaluation. Chapters 14 to 16 describe what we *understand and do not*: interpretability, limitations and the current frontier. Papers are linked where they are cited; the appendices gather the key equations, a glossary and a core reading list.

**Sources.** Every paper cited is a real, published work, linked to its arXiv or publisher page. Where a claim rests on a company announcement rather than a paper, the text says so. Where a figure could not be checked, it is labelled approximate. The field moves monthly; the frontier chapter is dated and should be read as a snapshot.

### Notation

| Symbol | Meaning |
| --- | --- |
| V | vocabulary size |
| T | sequence length in tokens |
| d (or d\_model) | width of the residual stream |
| h | number of attention heads; d\_h = d / h is the head width |
| L | number of transformer layers |
| N | number of non-embedding parameters |
| D | number of training tokens |
| C | training compute in FLOPs, roughly C ≈ 6ND |
| x\_t | the token at position t; x\_\<t is everything before it |
| p\_θ | the model’s distribution with parameters θ |

Vectors are rows; a matrix product XW maps each row of X through W. “log” is the natural logarithm unless a base is stated.

## Chapter 1. From n-grams to transformers

Every language model, from a 1990s trigram table to a frontier system, does one thing: it assigns a probability to the next token given the ones before it. What changed over thirty years is how much context the model can use and how well it generalizes to sequences it has never seen.

### 1.1 The objective that never changed

By the chain rule of probability, the probability of a sequence factors into next-token predictions:

```latex
p(x_1, \dots, x_T) = \prod_{t=1}^{T} p(x_t \mid x_{<t})
```

A model is trained to minimize the average negative log-likelihood (cross-entropy) of real text:

```latex
\mathcal{L}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})
```

Perplexity is the exponential of this loss, exp(L). A perplexity of 20 means the model is, on average, as uncertain as if it were choosing uniformly among 20 tokens. Loss in nats per token, bits per byte and perplexity are three views of the same quantity; bits per byte is preferred when comparing models with different tokenizers.

### 1.2 Count-based n-gram models

An n-gram model assumes the next word depends only on the previous n − 1 words and estimates probabilities by counting: p(w | u, v) ≈ count(u, v, w) / count(u, v). The fatal problem is sparsity. Most word sequences never appear in any corpus, so raw counts assign them zero probability. Decades of work on smoothing (Katz back-off, Kneser–Ney) redistributed probability mass to unseen events, and n-gram models powered speech recognition and machine translation into the 2010s. But they cannot share statistical strength between similar contexts: seeing “the cat sat” teaches nothing about “the dog sat”.

### 1.3 Neural language models and embeddings

[Bengio et al. (2003)](https://www.jmlr.org/papers/v3/bengio03a.html) broke the sparsity barrier by mapping each word to a learned dense vector (an embedding) and predicting the next word with a neural network over the concatenated embeddings. Similar words get similar vectors, so knowledge transfers between contexts. [Mikolov et al. (2013, word2vec)](https://arxiv.org/abs/1301.3781) showed embeddings could be trained cheaply on billions of words and that they encode relations as directions (king − man + woman ≈ queen).

Recurrent networks removed the fixed window. An RNN keeps a hidden state h\_t = f(h\_{t−1}, x\_t) that, in principle, summarizes all prior context. In practice gradients vanish or explode over long spans; LSTMs and GRUs added gates that let information persist. [Sutskever et al. (2014)](https://arxiv.org/abs/1409.3215) used two LSTMs as an encoder–decoder for translation, compressing a whole source sentence into one vector.

### 1.4 Attention

That single vector was a bottleneck. [Bahdanau et al. (2014)](https://arxiv.org/abs/1409.0473) let the decoder look back at every encoder state and take a weighted average, with weights computed from how relevant each source position is to the current output. This is attention: a learned, content-based lookup. It improved translation of long sentences sharply, and it pointed at a radical simplification.

### 1.5 The transformer

[Vaswani et al. (2017), “Attention Is All You Need”](https://arxiv.org/abs/1706.03762) removed recurrence entirely. Every position attends to every other position in parallel, and stacked layers of self-attention plus feed-forward networks build up representations. Two properties made it dominant:

- **Parallel training.** An RNN must process token t before token t + 1. A transformer computes all positions at once, so it uses GPUs and TPUs efficiently and scales to far larger datasets.
- **Short paths.** Any two tokens are one attention step apart, so long-range dependencies are learned without passing through hundreds of recurrent steps.

The cost is that attention compares every pair of positions, which is quadratic in sequence length. Much of Chapter 5 is about living with or escaping that cost.

### 1.6 Pretraining and the scaling era

The transformer split into two families. Encoder models such as [BERT (Devlin et al., 2018)](https://arxiv.org/abs/1810.04805) were trained to fill in masked tokens and fine-tuned for classification and retrieval. Decoder models, beginning with OpenAI’s GPT (Radford et al., 2018) and GPT-2 (2019), were trained only to predict the next token. [GPT-3 (Brown et al., 2020)](https://arxiv.org/abs/2005.14165), with 175 billion parameters, showed that a large enough next-token predictor could perform new tasks from a few examples in its prompt, with no gradient updates (in-context learning).

In the same year, [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361) showed that loss falls as a smooth power law in parameters, data and compute, which turned model building into an engineering exercise in scaling (Chapter 8). [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155) showed that fine-tuning on human demonstrations and preferences made models far more useful than raw size alone, and ChatGPT (November 2022) brought the result to the public (Chapter 9). From 2024 onward, reinforcement learning on verifiable tasks produced models that spend extra computation thinking before they answer (Chapter 10).

| Year | Milestone | Why it mattered |
| --- | --- | --- |
| 1990s | Smoothed n-gram models | Workable statistical language modeling |
| 2003 | Neural probabilistic LM | Learned embeddings defeat sparsity |
| 2013 | word2vec | Cheap, high-quality embeddings at scale |
| 2014 | Seq2seq and attention | End-to-end translation; content-based lookup |
| 2017 | Transformer | Parallel training, short dependency paths |
| 2018 | BERT, GPT | Pretrain once, adapt to many tasks |
| 2020 | GPT-3, scaling laws | In-context learning; predictable gains from scale |
| 2022 | InstructGPT, ChatGPT | Alignment through human feedback |
| 2024–2025 | Reasoning models | RL-trained thinking; test-time compute as a new scaling axis |

### Key takeaways

The objective is fixed; the architecture decides how well a model can use context and generalize. The transformer won because it fits parallel hardware, and everything since has been about scaling it, feeding it better data, and shaping its behavior after pretraining.

## Chapter 2. Tokenization

A model never sees text; it sees a sequence of integer token ids drawn from a fixed vocabulary, typically 32,000 to 256,000 entries. The tokenizer that produces those ids is trained before the model and frozen with it, and its choices quietly shape cost, multilingual fairness, arithmetic and spelling ability.

### 2.1 Why subwords

Word-level vocabularies cannot cover rare words, names, typos or code, and need an “unknown” token. Character-level or byte-level sequences cover everything but are 3 to 5 times longer, which multiplies attention cost and makes each prediction carry less meaning. Subword tokenization is the compromise: frequent words become single tokens, rare words split into reusable pieces (“unbelievably” → “un”, “believ”, “ably”).

### 2.2 Byte-pair encoding (BPE)

BPE, adapted for neural translation by [Sennrich et al. (2015)](https://arxiv.org/abs/1508.07909), builds a vocabulary by repeatedly merging the most frequent adjacent pair of symbols.

1. Start with a vocabulary of base symbols (characters, or the 256 byte values).
2. Count every adjacent pair in the training corpus.
3. Merge the most frequent pair into a new symbol and record the merge.
4. Repeat until the vocabulary reaches the target size.

At encoding time, the recorded merges are replayed in order on new text.

**Worked example.** Take the corpus “low low low lower newest newest”, with word boundaries kept. Starting from characters, the pair (l, o) occurs 4 times, as does (o, w), so the first merge creates “lo” (ties broken by order), then “low” (4 times). Several pairs from “newest” now tie at 2 occurrences; if the tie-break rule picks (e, s) and then (es, t), the next merges produce “es” then “est”. After four merges, “low” is one token, “lower” is “low” + “e” + “r”, and “newest” is “n” + “e” + “w” + “est”. A real tokenizer performs tens of thousands of such merges on terabytes of text.

**Byte-level BPE**, used since GPT-2, starts from the 256 byte values instead of Unicode characters, so any string, in any script, can be encoded with no unknown token. A pre-tokenization step first splits text with a regular expression (on spaces, punctuation and digits) so merges do not cross word boundaries in unhelpful ways.

### 2.3 WordPiece and Unigram

WordPiece, used by BERT, is similar to BPE but chooses the merge that most increases the likelihood of the training data rather than the most frequent pair. The Unigram language model of [Kudo (2018)](https://arxiv.org/abs/1804.10959) works in the opposite direction: it starts with a large candidate vocabulary and prunes the pieces whose removal least reduces corpus likelihood. Unigram can sample different segmentations of the same word during training (subword regularization), which improves robustness. [SentencePiece (Kudo and Richardson, 2018)](https://arxiv.org/abs/1808.06226) implements BPE and Unigram directly on raw text, treating the space as an ordinary symbol, which makes it language-independent.

### 2.4 Design choices and their consequences

| Choice | Trade-off |
| --- | --- |
| Vocabulary size | Larger vocabularies shorten sequences (cheaper attention, longer effective context) but enlarge the embedding and output matrices and leave rare tokens undertrained |
| Training corpus mix | A tokenizer trained mostly on English splits other languages into more tokens, so the same content costs more and uses more context in those languages |
| Digit handling | Splitting numbers into single digits (or fixed groups of three) makes arithmetic far more learnable than arbitrary multi-digit chunks |
| Whitespace and code | Dedicated tokens for runs of spaces and tabs make code much cheaper to represent |
| Special tokens | Markers such as beginning-of-text, end-of-turn and role tags structure chat formats and must never be producible from user text |

### 2.5 Known pitfalls

- **Spelling and character tasks.** A model that sees “strawberry” as one or two tokens has no direct view of its letters, which is why counting characters was a famous failure.
- **Glitch tokens.** Tokens that were frequent in the tokenizer’s corpus but nearly absent from the model’s training data (for example, usernames scraped from a single forum) get poorly trained embeddings and can trigger erratic outputs.
- **Tokenization drift.** A leading space changes the token (“ Hello” and “Hello” differ), which matters for prompting and for evaluation code that compares strings.
- **Cost inequity.** Pricing and context limits are per token, so languages that tokenize poorly pay more for the same meaning.

### 2.6 Beyond fixed tokenizers

Research continues on removing the tokenizer. Byte-level models avoid it entirely but must process longer sequences. Hierarchical designs group bytes into dynamically sized patches; Meta’s [Byte Latent Transformer (Pagnoni et al., 2024)](https://arxiv.org/abs/2412.09871) sizes patches by the entropy of the next byte, spending more computation where text is hard to predict, and matched tokenized models at the scales tested. As of late 2026, production frontier models still use subword tokenizers.

### Key takeaways

The tokenizer fixes the model’s units of perception. Its vocabulary size, training mix and digit rules have measurable effects on cost, multilingual quality and symbolic reasoning, and many “reasoning” failures on spelling or arithmetic are tokenization artifacts.

## Chapter 3. Embeddings and positional information

The first layer of a language model turns token ids into vectors, and something must tell the model where each token sits, because attention on its own treats its input as an unordered set. Modern models handle position almost universally with rotary embeddings (RoPE), which encode relative distance directly into the attention scores.

### 3.1 Token embeddings

The embedding matrix E has one row of width d per vocabulary entry. Looking up token id i selects row E\_i; mathematically this is multiplying a one-hot vector by E. At the output, an unembedding matrix W\_U of shape d × V maps the final hidden vector to V logits, and a softmax turns logits into next-token probabilities:

```latex
p_\theta(x_{t+1} = v \mid x_{\le t}) = \frac{\exp(h_t W_U[:, v])}{\sum_{u=1}^{V} \exp(h_t W_U[:, u])}
```

Many models **tie** the two matrices (W\_U = Eᵀ), which saves V × d parameters, a meaningful share in small models (a 128,000-token vocabulary at d = 2,048 is 262 million parameters per matrix). Large models usually untie them. Embeddings are learned end to end; nothing about them is fixed in advance.

### 3.2 Why position must be injected

Self-attention computes a weighted sum over positions with weights that depend only on content. Permute the input tokens and the outputs permute identically. Without positional information, “dog bites man” and “man bites dog” would look the same. (A causal mask, which stops each token seeing later ones, does leak some positional signal, and some models train without explicit positions, but every frontier model adds them.)

### 3.3 Absolute positional encodings

The original transformer added a fixed sinusoidal vector to each token embedding:

```latex
PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d}}\right), \qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d}}\right)
```

Each pair of dimensions oscillates at a different frequency, from fast (local position) to very slow (coarse position). GPT-2 and BERT instead learned a separate embedding per position. Both approaches generalize poorly past the longest length seen in training, and both make the model infer relative distance indirectly.

### 3.4 Rotary position embedding (RoPE)

[RoPE (Su et al., 2021)](https://arxiv.org/abs/2104.09864) applies position to the query and key vectors inside attention rather than to the input. Split a query or key vector into d/2 pairs of coordinates. Treat each pair as a point in a plane and rotate it by an angle proportional to the token’s position m:

```latex
\begin{pmatrix} q'_{2i} \\ q'_{2i+1} \end{pmatrix} = \begin{pmatrix} \cos m\theta_i & -\sin m\theta_i \\ \sin m\theta_i & \cos m\theta_i \end{pmatrix} \begin{pmatrix} q_{2i} \\ q_{2i+1} \end{pmatrix}, \qquad \theta_i = b^{-2i/d}
```

The base b is 10,000 in the original paper; long-context models raise it to 500,000 or more. Because rotations compose, the dot product between a query rotated by position m and a key rotated by position n depends only on their offset:

```latex
\langle R_m q,\; R_n k \rangle = \langle q,\; R_{n-m}\, k \rangle
```

So the attention score depends on content and on relative distance n − m, never on absolute position. RoPE adds no parameters, works with any sequence length, and keeps the residual stream free of positional vectors.

**Worked example.** Take a 2-dimensional query q = (1, 0) at position m = 3 and a key k = (1, 0) at position n = 5, with θ = 0.5 radians. The query rotates by 1.5 rad to (cos 1.5, sin 1.5) ≈ (0.071, 0.997); the key rotates by 2.5 rad to (−0.801, 0.598). Their dot product is 0.071 × (−0.801) + 0.997 × 0.598 ≈ 0.54, which equals cos(2.5 − 1.5) = cos 1.0 ≈ 0.54. Shift both tokens by any amount and the score is unchanged: only the gap of 2 positions matters.

Low-index pairs rotate quickly and resolve fine local order; high-index pairs rotate slowly and carry long-range position. A side effect is a gentle decay of attention with distance for unrelated content.

### 3.5 ALiBi and relative biases

[ALiBi (Press et al., 2021)](https://arxiv.org/abs/2108.12409) adds no positional vectors at all. It subtracts a penalty proportional to distance from each attention score, with a different slope per head, so some heads look locally and others globally. ALiBi extrapolates to longer sequences than it was trained on better than sinusoidal encodings, though RoPE with the extension methods below became the dominant choice.

### 3.6 Extending context length

A model trained at 8,000 tokens sees unfamiliar rotation angles at 100,000 tokens and degrades. Three families of fixes let a pretrained model be extended cheaply, usually with a short continued-training phase on long documents:

| Method | Idea |
| --- | --- |
| [Position interpolation (Chen et al., 2023)](https://arxiv.org/abs/2306.15595) | Scale positions down so a longer sequence maps into the trained range of angles |
| Base (θ) scaling, also called NTK-aware scaling | Raise the RoPE base so slow frequencies stretch while fast, local frequencies barely change |
| [YaRN (Peng et al., 2023)](https://arxiv.org/abs/2309.00071) | Interpolate each frequency band differently and rescale attention temperature; extends context with a small fraction of the original training tokens |

Some recent models also mix RoPE layers with layers that use no positional encoding at all (sometimes written NoPE), which appears to help retrieval over very long inputs. Chapter 5 covers the architectural side of long context.

### Key takeaways

Embeddings turn ids into learned vectors, and unembeddings turn the final vector back into a distribution over the vocabulary. Position is now mostly handled by RoPE, which makes attention scores depend on relative distance; context extension works by adjusting how RoPE’s frequencies map onto longer sequences.

## Chapter 4. Attention and the transformer block

A decoder-only transformer is a stack of identical blocks, each reading from and writing to a shared vector per token called the residual stream. Each block has two sublayers: attention, which moves information between positions, and a feed-forward network (MLP), which transforms information within each position.

### 4.1 Scaled dot-product attention

For a sequence of T token vectors stacked into X (shape T × d), attention projects three views of each token: queries Q = XW\_Q, keys K = XW\_K and values V = XW\_V. A query asks “what am I looking for”, a key advertises “what I contain”, and a value is “what I hand over if selected”.

```latex
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M\right) V
```

QKᵀ is a T × T matrix of similarity scores. Dividing by √d\_k keeps the scores’ variance near 1 regardless of width; without it, large dot products push softmax into a near one-hot regime with vanishing gradients. M is the **causal mask**: 0 where position j ≤ i and −∞ where j > i, so no token can see the future. The softmax turns each row into weights that sum to 1, and each output row is a weighted average of value vectors.

**Worked example.** Three tokens, d\_k = 2. The third token’s query is q = (1, 1). The keys are k₁ = (1, 0), k₂ = (0, 1), k₃ = (1, 1); the values are v₁ = (1, 0), v₂ = (0, 1), v₃ = (1, 1).

1. Raw scores q·k: 1, 1, 2.
2. Scaled by 1/√2: 0.707, 0.707, 1.414.
3. Softmax: exp gives 2.03, 2.03, 4.11, summing to 8.17, so the weights are 0.248, 0.248, 0.503.
4. Output: 0.248 v₁ + 0.248 v₂ + 0.503 v₃ = (0.751, 0.751).

The token attends most to the key that best matches its query, but blends in the others. For the first token, the mask leaves only itself, so its weight on itself is 1.

### 4.2 Multi-head attention

One attention pattern per layer is limiting: a token may need to look at its syntactic head, a matching bracket and a name mentioned earlier, all at once. Multi-head attention runs h attentions in parallel, each on its own d\_h = d/h dimensional projections, then concatenates the results and mixes them with an output matrix W\_O:

```latex
\mathrm{MHA}(X) = \mathrm{Concat}(\mathrm{head}_1, \dots, \mathrm{head}_h)\, W_O, \qquad \mathrm{head}_i = \mathrm{Attention}(XW_Q^{(i)}, XW_K^{(i)}, XW_V^{(i)})
```

The total cost is about the same as one full-width head. Interpretability work (Chapter 14) finds heads specializing in previous-token lookup, copying, and pattern completion.

### 4.3 The feed-forward network

The MLP applies the same two- or three-matrix network to every position independently. The original design was W₂ · ReLU(W₁x) with a hidden width of 4d. Most current models use a gated variant, SwiGLU, from [Shazeer (2020)](https://arxiv.org/abs/2002.05202):

```latex
\mathrm{FFN}_{\mathrm{SwiGLU}}(x) = \big(\mathrm{SiLU}(xW_1) \odot xW_3\big)\, W_2
```

Here ⊙ is elementwise multiplication and SiLU(z) = z · σ(z). With three matrices, the hidden width is usually set near (8/3)d so the parameter count matches the classic 4d design. The MLPs hold roughly two-thirds of a dense model’s parameters and are where much factual knowledge appears to be stored.

### 4.4 Residual connections and normalization

Each sublayer adds its output to its input instead of replacing it. Modern models use the **pre-norm** arrangement analysed by [Xiong et al. (2020)](https://arxiv.org/abs/2002.04745), which normalizes the input to each sublayer and leaves the residual path untouched:

```latex
h' = h + \mathrm{Attn}(\mathrm{Norm}(h)), \qquad h'' = h' + \mathrm{FFN}(\mathrm{Norm}(h'))
```

The untouched residual path gives gradients a direct route from the loss to the first layer, which makes deep stacks trainable without careful warm-up. The original post-norm design (normalize after adding) reaches slightly better quality when it trains but is less stable. For normalization, [RMSNorm (Zhang and Sennrich, 2019)](https://arxiv.org/abs/1910.07467) has largely replaced [LayerNorm (Ba et al., 2016)](https://arxiv.org/abs/1607.06450): it rescales by the root mean square and skips mean subtraction, which is cheaper and works as well.

```latex
\mathrm{RMSNorm}(x) = \frac{x}{\sqrt{\tfrac{1}{d}\sum_i x_i^2 + \epsilon}} \odot g
```

A final norm is applied after the last block, before the unembedding.

### 4.5 The whole forward pass

1. Tokenize the text into ids x₁ … x\_T.
2. Look up embeddings to form the residual stream h⁰ (T × d).
3. For each of L blocks: apply attention (with RoPE on queries and keys and a causal mask), add; apply the MLP, add.
4. Apply the final norm and the unembedding to get T × V logits.
5. During training, compute cross-entropy against the next token at every position at once. During generation, sample from the last position’s distribution, append the token and repeat.

Step 5 is why training is parallel and generation is sequential: a sequence of T tokens yields T training examples in one pass, but each generated token depends on the previous one.

*Diagram: Each block adds attention and MLP outputs to the residual stream (pre-norm decoder block · repeated L times)*

The residual stream runs straight from the embedding to the output; each block only adds to it, which is what keeps deep stacks trainable.

### 4.6 Counting parameters and compute

For a dense model with width d, L layers and a 4d (or equivalent SwiGLU) MLP, each layer has about 4d² attention parameters (Q, K, V, O) and 8d² MLP parameters, so the non-embedding count is roughly N ≈ 12Ld². A forward pass costs about 2N floating-point operations per token (one multiply and one add per weight), plus an attention term that grows with context length; a backward pass costs about twice the forward. This gives the rule of thumb used throughout the scaling literature: training compute C ≈ 6ND.

As a check: a model with d = 4,096 and L = 32 has 12 × 32 × 4,096² ≈ 6.4 billion non-embedding parameters, close to the 7-billion-parameter class once embeddings are added. Training it on 2 trillion tokens costs about 6 × 6.4×10⁹ × 2×10¹² ≈ 7.7×10²² FLOPs.

### 4.7 The cost of attention

Attention’s score matrix is T × T per head, so compute grows as O(T²d) and naive memory as O(T²). At short contexts the MLPs dominate; past a few tens of thousands of tokens, attention does. [FlashAttention (Dao et al., 2022)](https://arxiv.org/abs/2205.14135) and [FlashAttention-2 (Dao, 2023)](https://arxiv.org/abs/2307.08691) compute exact attention in tiles that stay in fast on-chip memory and never write the full T × T matrix out, cutting memory to O(T) and making long-context training practical. The FLOPs remain quadratic; Chapter 5 covers designs that change that.

### Key takeaways

Attention routes information between tokens by content-based weighted averaging; the MLP transforms each token’s vector; residual connections and pre-norm make deep stacks trainable. Parameter count, compute per token and the 6ND training estimate all follow directly from the block’s shape.

## Chapter 5. Architecture variants

Almost every frontier language model in 2026 is a decoder-only transformer with three modifications to the 2017 design: grouped or latent attention to shrink the key–value cache, a sparse mixture of experts to decouple parameters from compute, and, increasingly, a hybrid of full attention with linear-time sequence layers for long context. This chapter explains each.

### 5.1 Encoder, decoder and encoder–decoder

| Family | Attention | Training objective | Typical use |
| --- | --- | --- | --- |
| Encoder-only (BERT) | Bidirectional | Masked-token prediction | Embeddings, classification, retrieval, reranking |
| Encoder–decoder (T5, original transformer) | Bidirectional encoder, causal decoder with cross-attention | Span corruption or translation | Translation, speech recognition (Whisper) |
| Decoder-only (GPT, Llama, Claude, Gemini, Qwen, DeepSeek) | Causal | Next-token prediction | General-purpose generation |

Decoder-only won for general models because one objective covers every task that can be written as text continuation, every token in the corpus provides a training signal, and the same weights handle the prompt and the answer. Encoders remain the workhorse for embedding and retrieval models.

### 5.2 Shrinking the KV cache: MQA, GQA and MLA

During generation, each layer stores the keys and values of every previous token (the KV cache, Chapter 12) so they are not recomputed. Its size per token is 2 × L × (number of KV heads) × d\_h values, and at long contexts it, not the weights, limits batch size and speed.

- **Multi-query attention** ([Shazeer, 2019](https://arxiv.org/abs/1911.02150)) shares one key head and one value head across all query heads, cutting the cache by a factor of h at some cost in quality.
- **Grouped-query attention** ([Ainslie et al., 2023](https://arxiv.org/abs/2305.13245)) shares each KV head among a group of query heads, for example 8 KV heads for 64 query heads. It recovers nearly full quality with an 8× smaller cache and is the default in most open models.
- **Multi-head latent attention** (MLA), introduced in [DeepSeek-V2 (2024)](https://arxiv.org/abs/2405.04434), compresses keys and values jointly into a small latent vector per token and caches only that latent, reconstructing per-head keys and values on the fly. A separate small RoPE component is carried alongside because rotation does not commute with the compression. MLA caches less than GQA while matching or exceeding full multi-head quality, and has spread to several other model families.

### 5.3 Local and sparse attention

**Sliding-window attention** restricts each token to the previous W tokens, so cost per token is constant. Stacking layers still lets information travel W × L positions. Many models interleave sliding-window layers with full-attention layers (for example, several local layers per global layer), which cuts the cache sharply while keeping some layers able to see everything. [StreamingLLM (Xiao et al., 2023)](https://arxiv.org/abs/2309.17453) found that models dump large attention weight on the first few tokens (“attention sinks”), so windowed inference must keep those tokens.

**Learned sparse attention** selects which past tokens each query attends to. DeepSeek’s V3.2 release introduced a small “lightning indexer” that scores past tokens cheaply and passes only the top-k to full attention. [DeepSeek-V4 (April 2026)](https://huggingface.co/blog/deepseekv4) alternates two compressed schemes: one compresses keys and values 4× and attends sparsely to the top-scoring compressed blocks, the other compresses 128× and attends densely. DeepSeek reports that at a 1-million-token context, V4-Pro uses about 27% of V3.2’s per-token inference FLOPs and about 10% of its KV cache (company-reported figures).

### 5.4 Mixture of experts

A mixture-of-experts (MoE) layer replaces the single MLP with E expert MLPs and a router. For each token, the router scores all experts and only the top k run:

```latex
y = \sum_{i \in \mathrm{TopK}(g(x),\,k)} g_i(x)\, \mathrm{FFN}_i(x), \qquad g(x) = \mathrm{softmax}(x W_r)
```

The idea dates to [Shazeer et al. (2017)](https://arxiv.org/abs/1701.06538) and was scaled in [GShard (2020)](https://arxiv.org/abs/2006.16668) and the [Switch Transformer (Fedus et al., 2021)](https://arxiv.org/abs/2101.03961), which routed each token to a single expert. [Mixtral 8x7B (2024)](https://arxiv.org/abs/2401.04088) brought it to strong open models (8 experts, top-2). The appeal is that **total** parameters (knowledge capacity) grow with E while **active** parameters (compute per token) grow only with k.

The trend has been toward many small experts. [DeepSeek-V3 (2024)](https://arxiv.org/abs/2412.19437) uses 256 routed experts plus one always-on shared expert, activating 8 routed experts per token, for 671 billion total and 37 billion active parameters. Alibaba’s [Qwen3.8-2.4T-A95B](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B) (open weights, 2026) uses 512 experts per layer with 10 routed and 1 shared active, for 2.4 trillion total and 95 billion active parameters.

MoE brings three engineering problems:

1. **Load balance.** Routers collapse onto a few favourite experts unless discouraged. The classic fix is an auxiliary loss rewarding uniform use. DeepSeek-V3 instead adds a per-expert bias to routing scores, nudged up for underused experts and down for overused ones, which balances load without a loss term that fights the main objective.
2. **Communication.** Experts are spread across devices, so every MoE layer performs all-to-all exchanges of tokens (expert parallelism, Chapter 7).
3. **Memory.** All experts must sit in accelerator memory at inference even though few run, so MoE models are cheap per token but expensive to host.

### 5.5 State-space models and linear attention

Linear-time sequence layers replace the T × T attention matrix with a fixed-size recurrent state. A linear recurrence updates a state matrix S as each token arrives and reads it with the query:

```latex
S_t = \alpha_t\, S_{t-1} + v_t k_t^\top, \qquad o_t = S_t\, q_t
```

Training can still be parallel (the recurrence unrolls into a structured matrix product computed in chunks), and generation needs constant memory per token instead of a growing cache. The weakness is recall: a fixed state cannot store an arbitrarily long context exactly, so pure linear models lag attention on tasks that require retrieving a specific earlier detail.

- **Structured state spaces.** [S4 (Gu et al., 2021)](https://arxiv.org/abs/2111.00396) showed state-space models could handle long sequences. [Mamba (Gu and Dao, 2023)](https://arxiv.org/abs/2312.00752) made the state update depend on the input (selectivity), letting the model choose what to remember. [Mamba-2 (Dao and Gu, 2024)](https://arxiv.org/abs/2405.21060) showed that such models and linear attention are two views of one family.
- **Delta-rule layers.** [Gated DeltaNet (Yang et al., 2024)](https://arxiv.org/abs/2412.06464) updates the state by correcting what it currently stores for a key, rather than only adding to it, plus a gate that forgets. This greatly improves recall for a linear layer.

### 5.6 Hybrid models

Since 2024 the strongest results have come from mixing a minority of full-attention layers (for exact retrieval) with a majority of linear layers (for cheap long context). [Jamba (2024)](https://arxiv.org/abs/2403.19887) interleaved Mamba and attention layers. In 2025–2026 hybrids reached the frontier of open models:

| Model | Linear layer type | Linear : full attention |
| --- | --- | --- |
| [Qwen3.8-2.4T-A95B](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B) (Alibaba, 2026) | Gated DeltaNet | 3 : 1 |
| [Kimi Linear 48B-A3B](https://arxiv.org/abs/2510.26692) (Moonshot, 2025) | Kimi Delta Attention, with MLA for full layers | about 3 : 1 |
| [Nemotron 3 Super 120B-A12B](https://arxiv.org/abs/2604.12374) (NVIDIA, 2026) | Mamba-2 | 40 : 8 |

Layer counts are taken from the models’ own cards and reports, as compiled in Sebastian Raschka’s [architecture gallery](https://sebastianraschka.com/llm-architecture-gallery/hybrid-attention/). Closed frontier labs rarely publish architectures, so whether their models are hybrid is generally unknown.

### 5.7 Long context in practice

Advertised context windows reached 1 million tokens at several labs by 2025–2026. Supporting a long window needs four things together: positional encodings that extend (Chapter 3), memory-efficient attention kernels such as FlashAttention, sequence parallelism that splits one long sequence across devices ([Ring Attention, Liu et al., 2023](https://arxiv.org/abs/2310.01889)), and continued training on genuinely long documents. A window is not the same as usable context: [Liu et al. (2023), “Lost in the Middle”](https://arxiv.org/abs/2307.03172) showed models retrieve facts at the start and end of a long input better than in the middle, and multi-step reasoning over long inputs degrades faster than simple retrieval. Long-context claims should be checked with tasks that require using many scattered facts, not just finding one.

### 5.8 Other recurring modifications

- **Multi-token prediction.** Extra heads predict tokens 2, 3 … ahead during training ([Gloeckle et al., 2024](https://arxiv.org/abs/2404.19737)); DeepSeek-V3 and several 2026 models use it to densify the training signal and to draft tokens for speculative decoding.
- **Gated attention.** Multiplying each attention head’s output by a learned sigmoid gate ([Qiu et al., 2025](https://arxiv.org/abs/2505.06708)) improves stability and reduces attention sinks; Qwen’s hybrids use it for their full-attention layers.
- **QK normalization.** Normalizing queries and keys before the dot product prevents attention logits from growing without bound, a common source of training spikes (Chapter 7).

### Key takeaways

The decoder-only transformer remains the base, but three changes dominate current designs: compressed KV caches (GQA, MLA, compressed sparse attention), sparse experts that separate knowledge capacity from per-token compute, and hybrids that keep a few full-attention layers among many linear-time layers. Each trades some simplicity for large savings at long context and large scale.

## Chapter 6. Pretraining data and curation

Data quality is the largest lever on model quality that a team fully controls. Two models with the same architecture and compute can differ by the equivalent of several times more compute depending only on how their training text was filtered, deduplicated and mixed. Open frontier models now train on 15 to 40 trillion tokens; [Llama 3 (Meta, 2024)](https://arxiv.org/abs/2407.21783) used over 15 trillion and [Qwen3 (Alibaba, 2025)](https://arxiv.org/abs/2505.09388) about 36 trillion.

### 6.1 Where the text comes from

| Source | Role | Main issues |
| --- | --- | --- |
| Web crawl (Common Crawl and private crawls) | The bulk of tokens; breadth of topics and styles | Boilerplate, spam, duplicates, low quality, personal data, copyrighted material |
| Code (public repositories) | Programming skill; also improves structured reasoning | Licenses, generated and duplicated files, secrets in code |
| Books, academic papers, reference works | Long-form coherence, depth, factual density | Licensing and legal risk; limited quantity |
| Mathematics (papers, forums, problem sets) | Quantitative reasoning | Formula extraction from PDFs and HTML is error-prone |
| Multilingual text | Coverage of other languages | Far less high-quality text per language; tokenizer cost |
| Synthetic data | Targeted skills, reasoning traces, rephrased web text | Model collapse if overused; errors and stylistic narrowing |

### 6.2 The curation pipeline

1. **Extraction.** Convert raw HTML or PDF into clean text, dropping navigation, ads and markup. Extractor choice alone measurably changes downstream quality.
2. **Language identification.** Classify each document’s language (fastText classifiers are standard) and route it accordingly.
3. **Heuristic filtering.** Drop documents with too few words, too many symbols, repeated lines, missing punctuation or known boilerplate. The Gopher and C4 rule sets are common starting points.
4. **Deduplication.** Remove exact duplicates by hashing, then near-duplicates with MinHash locality-sensitive hashing over word n-grams. [Lee et al. (2021)](https://arxiv.org/abs/2107.06499) showed deduplication reduces memorized output and improves efficiency.
5. **Model-based quality filtering.** Train a small classifier to score documents by how much they resemble a high-quality reference set, then keep the top fraction. FineWeb-Edu used an LLM to rate educational value and trained a classifier on those ratings.
6. **Safety and privacy filtering.** Remove or mask personal information, malware, and illegal or extremely toxic content.
7. **Decontamination.** Remove documents that overlap with evaluation benchmarks (Chapter 13), usually by matching long n-grams.

### 6.3 Open datasets as reference points

- [The Pile (Gao et al., 2020)](https://arxiv.org/abs/2101.00027): an 825 GB mixture of 22 curated sources that established mixing diverse domains.
- [RefinedWeb (Penedo et al., 2023)](https://arxiv.org/abs/2306.01116): showed that carefully filtered and deduplicated web data alone can match curated mixtures.
- [Dolma (Soldaini et al., 2024)](https://arxiv.org/abs/2402.00159): a fully documented 3-trillion-token open corpus behind the OLMo models.
- [FineWeb and FineWeb-Edu (Penedo et al., 2024)](https://arxiv.org/abs/2406.17557): 15 trillion tokens of processed Common Crawl, with ablations for every pipeline step; the educational subset gave large gains on knowledge and reasoning benchmarks.
- [DataComp-LM (Li et al., 2024)](https://arxiv.org/abs/2406.11794): a benchmark that holds model and training fixed and varies only the data; its best filter was a simple fastText classifier trained to recognise instruction-like, high-quality text.

### 6.4 Mixtures, curricula and annealing

The proportion of each domain matters as much as its quality. Mixtures are usually tuned with small proxy models and then scaled. Most modern recipes also change the mixture over time:

- **Main phase.** Broad web-heavy data for most of the token budget.
- **Mid-training or annealing.** In the final portion of training, while the learning rate decays, the mix shifts toward high-quality sources: math, code, reasoning, curated instructions and long documents. Gains from data seen during this phase are disproportionately large, which also makes annealing a cheap way to test the value of a new dataset.
- **Long-context extension.** A short phase on long documents with an adjusted RoPE base (Chapter 3).

### 6.5 Synthetic data

Model-generated text is now a substantial share of many training sets. [Gunasekar et al. (2023), “Textbooks Are All You Need”](https://arxiv.org/abs/2306.11644) trained small but capable code models largely on LLM-written textbook-style data. Common uses are rephrasing web pages into cleaner forms, generating exercises with worked solutions, translating, and producing reasoning traces verified by checkers. The risk is a feedback loop: training repeatedly on a model’s own outputs narrows the distribution and loses rare information ([Shumailov et al., 2024, *Nature*](https://www.nature.com/articles/s41586-024-07566-y)). Mixing with fresh human data and verifying synthetic content against ground truth limits this.

### 6.6 Running out of data

High-quality human text is finite. [Muennighoff et al. (2023)](https://arxiv.org/abs/2305.16264) found that repeating data for up to about 4 epochs costs little compared with fresh data, but returns fall quickly beyond that. Responses include squeezing more from existing text with better filtering and rephrasing, using more code, math and multilingual data, multimodal data (Chapter 11), synthetic data, and shifting compute toward post-training and reinforcement learning, where the model generates its own training signal (Chapters 9 and 10).

### 6.7 Legal and ethical constraints

Training on scraped text raises unresolved copyright questions, which are being litigated in several jurisdictions, as well as privacy obligations under laws such as the EU’s GDPR. Practical consequences for a data team: honour robots.txt and opt-out signals, keep records of provenance, filter personal data, and expect data documentation to be requested under regulation. The companion book on safety and governance covers the policy side.

### Key takeaways

A model is largely what it reads. Extraction, deduplication, model-based quality filtering and careful mixing (especially high-quality data during learning-rate decay) are where much of the advantage between labs comes from, and synthetic data is now a standard, carefully controlled ingredient.

## Chapter 7. Training at scale

Pretraining a frontier model means running one optimization across tens of thousands of accelerators for weeks to months without diverging. Three engineering problems dominate: fitting the model and its optimizer state into memory, keeping every chip busy despite communication, and keeping the loss curve stable.

### 7.1 The optimizer

AdamW ([Kingma and Ba, 2014](https://arxiv.org/abs/1412.6980); [Loshchilov and Hutter, 2017](https://arxiv.org/abs/1711.05101)) has been the default for a decade. For gradient g\_t it keeps running averages of the gradient and its square, and applies weight decay separately from the gradient step:

```latex
m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t, \quad v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2, \quad \theta_t = \theta_{t-1} - \eta_t \left( \frac{\hat m_t}{\sqrt{\hat v_t} + \epsilon} + \lambda\, \theta_{t-1} \right)
```

Typical settings are β₁ = 0.9, β₂ = 0.95, weight decay λ = 0.1, and gradient-norm clipping at 1.0.

**Learning-rate schedules.** A short linear warm-up is followed by decay. Cosine decay to about 10% of the peak was standard. The warmup–stable–decay (WSD) schedule, popularized by [MiniCPM (Hu et al., 2024)](https://arxiv.org/abs/2404.06395), holds the rate constant and then decays sharply at the end; it lets a team branch a decay from any checkpoint, which makes continued training and data experiments cheaper.

**Matrix-aware optimizers.** Muon (introduced by Keller Jordan in a [2024 write-up](https://kellerjordan.github.io/posts/muon/)) treats each weight matrix as a matrix: it takes the momentum update and approximately orthogonalizes it with a few Newton–Schulz iterations, so every direction in the update gets similar magnitude. [Liu et al. (2025)](https://arxiv.org/abs/2502.16982) showed it scales to large LLMs, and Moonshot used a Muon variant to train its Kimi K2 models. A careful benchmark by [Wen et al. (2025)](https://arxiv.org/abs/2509.02046) found the real speedup over a well-tuned AdamW is modest: about 1.3× below 0.5 billion parameters, shrinking to about 1.1× at 1.2 billion, with many published gains attributable to under-tuned baselines. The lesson generalizes: compare optimizers only against carefully tuned baselines and at final checkpoints.

**Hyperparameter transfer.** The maximal update parametrization (μP) of [Yang et al. (2022)](https://arxiv.org/abs/2203.03466) rescales initializations and per-layer learning rates so the optimal hyperparameters found on a small model remain near-optimal as width grows, replacing expensive sweeps at full scale.

### 7.2 Memory accounting

With mixed-precision AdamW, each parameter costs about 16 bytes: 2 for BF16 weights, 2 for BF16 gradients, 4 for an FP32 master copy, and 4 each for the two Adam moments. A 70-billion-parameter model therefore needs about 1.1 TB for weights and optimizer state alone, more than ten 80 GB accelerators, before counting activations. Activations grow with batch size, sequence length and depth; **activation checkpointing** stores only some of them and recomputes the rest during the backward pass, trading roughly a third more compute for much less memory.

### 7.3 Parallelism

No single device holds a frontier model, so training splits work along several axes at once (often called 3D, 4D or 5D parallelism):

| Axis | What is split | Main cost |
| --- | --- | --- |
| Data parallel | The batch; each replica holds the full model | All-reduce of gradients every step |
| Sharded data parallel ([ZeRO, Rajbhandari et al., 2019](https://arxiv.org/abs/1910.02054); PyTorch FSDP) | Optimizer state, gradients and weights across data-parallel ranks | Gathering weights layer by layer before use |
| Tensor parallel ([Megatron-LM, Shoeybi et al., 2019](https://arxiv.org/abs/1909.08053)) | Individual matrix multiplications, by rows or columns | Two all-reduces per layer; needs very fast links, so stays within a server |
| Pipeline parallel ([GPipe, Huang et al., 2018](https://arxiv.org/abs/1811.06965)) | Groups of layers across devices | Idle “bubbles” while the pipeline fills and drains, reduced by micro-batching and interleaved schedules |
| Sequence or context parallel | One long sequence across devices | Exchanging keys and values (Ring Attention) |
| Expert parallel | MoE experts across devices | All-to-all token exchange at every MoE layer |

The usual layout puts tensor parallelism inside a server (where links are fastest), pipeline and expert parallelism across a few servers, and data parallelism across everything else. Efficiency is reported as **model FLOPs utilization** (MFU): useful model FLOPs divided by the hardware’s peak. Well-tuned dense training reaches roughly 35% to 50% MFU; MoE and very long contexts are harder.

### 7.4 Numerical precision

FP32 is too slow and memory-hungry for most of the work. BF16 keeps FP32’s exponent range with fewer mantissa bits, so it rarely overflows and became the standard training format, with master weights and some reductions kept in FP32 ([Micikevicius et al., 2017](https://arxiv.org/abs/1710.03740) introduced the mixed-precision recipe). FP8 formats ([Micikevicius et al., 2022](https://arxiv.org/abs/2209.05433)) roughly double matrix-multiply throughput again on recent hardware but need careful scaling. [DeepSeek-V3](https://arxiv.org/abs/2412.19437) trained at frontier scale largely in FP8, using fine-grained per-block scaling factors to contain outliers. In 2026, FP4 appeared in production: DeepSeek-V4’s released instruct models store expert weights in FP4 (Chapter 12 covers low precision at inference).

### 7.5 Stability

Large runs suffer **loss spikes**: the loss jumps suddenly and either recovers or diverges. Common causes and remedies:

- **Growing attention logits.** Unbounded query–key dot products saturate the softmax. QK-normalization ([Dehghani et al., 2023](https://arxiv.org/abs/2302.05442)) or logit soft-capping (used in Gemma 2) bounds them.
- **Output-logit drift.** An auxiliary z-loss that penalizes the log of the softmax normalizer, used in PaLM ([Chowdhery et al., 2022](https://arxiv.org/abs/2204.02311)), keeps output logits near zero.
- **Bad data batches.** Spikes often line up with unusual data; skipping the offending batches after rewinding to a checkpoint is a standard response.
- **Learning rate and ε.** Too high a peak learning rate, or too small an Adam ε with tiny second moments, amplifies updates.

[OLMo 2 (2024)](https://arxiv.org/abs/2501.00656) documents in detail how QK-norm, reordered normalization and initialization changes removed spikes from a fully open training run.

### 7.6 Reliability

At tens of thousands of GPUs, hardware fails every few hours. Meta reported hundreds of unplanned interruptions over a 54-day window of Llama 3 405B training, mostly from GPU and memory faults ([Llama 3 report](https://arxiv.org/abs/2407.21783)). Production stacks checkpoint frequently and asynchronously, detect slow or faulty nodes automatically, and restart within minutes; the fraction of wall-clock time spent on useful training (“goodput”) is tracked as closely as MFU.

### Key takeaways

AdamW with warm-up and decay remains the baseline, with matrix optimizers such as Muon offering real but modest gains. Memory and communication are managed by combining data, tensor, pipeline, sequence and expert parallelism; precision has fallen from FP32 to BF16 to FP8 and, at inference, FP4; and stability depends on bounding logits, watching data and checkpointing constantly.

## Chapter 8. Scaling laws

Pretraining loss falls as a smooth, predictable power law in model size, data and compute across many orders of magnitude. This regularity lets a lab fit curves on small runs, choose the size and token budget of a large run before spending on it, and forecast its loss within a few percent.

### 8.1 Kaplan et al. (2020)

[Kaplan et al.](https://arxiv.org/abs/2001.08361) trained hundreds of transformers and found that test loss follows separate power laws when only one resource limits it:

```latex
L(N) \approx \left(\frac{N_c}{N}\right)^{\alpha_N}, \qquad L(D) \approx \left(\frac{D_c}{D}\right)^{\alpha_D}, \qquad L(C) \approx \left(\frac{C_c}{C}\right)^{\alpha_C}
```

with small exponents (roughly 0.05 to 0.1). Architecture details such as depth versus width mattered little at fixed parameter count. Their analysis implied that, as compute grows, most of it should go into bigger models trained on relatively few tokens, which guided GPT-3’s design (175 billion parameters, 300 billion tokens).

### 8.2 Chinchilla: compute-optimal training

[Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) revisited the question with learning-rate schedules matched to each run’s length (a flaw in the earlier setup) and fitted a joint form:

```latex
L(N, D) = E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}
```

E is the irreducible loss (the entropy of natural text), and the other terms are the penalties for a finite model and finite data. Their fit gave E ≈ 1.69, A ≈ 406.4, B ≈ 410.7, α ≈ 0.34 and β ≈ 0.28. Minimizing L subject to C = 6ND gives the compute-optimal split, and all three of their methods agreed that N and D should grow in roughly equal proportion, about **20 training tokens per parameter**. Chinchilla (70 billion parameters, 1.4 trillion tokens) beat the four-times-larger Gopher on the same compute. A later replication by [Besiroglu et al. (2024)](https://arxiv.org/abs/2404.10102) found errors in the original parametric fit; the corrected fit agrees with the roughly 20-to-1 ratio.

**Worked example.** A team has C = 10²⁴ FLOPs. With D = 20N and C = 6ND, C = 120N², so N = √(10²⁴ / 120) ≈ 9.1 × 10¹⁰. The compute-optimal model has about 91 billion parameters trained on about 1.8 trillion tokens.

### 8.3 Beyond compute-optimal: training for inference

Chinchilla optimizes training compute only. A model that will serve billions of requests is cheaper overall if it is smaller and trained much longer, because inference cost scales with parameters ([Sardana et al., 2023](https://arxiv.org/abs/2401.00448)). Modern small models are therefore trained far past the 20-to-1 ratio: Llama 3 8B saw over 15 trillion tokens, nearly 2,000 tokens per parameter, and was still improving. Loss keeps falling with more data; it just falls more slowly per FLOP than it would for a larger model.

### 8.4 What scales predictably and what does not

- **Loss on held-out text** is highly predictable from small runs.
- **Downstream benchmarks** are less predictable. Some appear to jump abruptly at a certain scale; [Wei et al. (2022)](https://arxiv.org/abs/2206.07682) called these emergent abilities. [Schaeffer et al. (2023)](https://arxiv.org/abs/2304.15004) showed many such jumps are artifacts of all-or-nothing metrics such as exact match: with a continuous metric, the same capability improves smoothly. Practical forecasting fits benchmark accuracy as a function of loss, then loss as a function of compute.
- **Data quality shifts the curve.** Better data lowers the line rather than changing its slope much, which is why curation (Chapter 6) acts like a compute multiplier.
- **Data limits bend the curve.** With repeated data, returns diminish after a few epochs ([Muennighoff et al., 2023](https://arxiv.org/abs/2305.16264)).
- **MoE models** follow their own laws in total and active parameters; at fixed active compute, more experts lower the loss with diminishing returns ([Clark et al., 2022](https://arxiv.org/abs/2202.01169)).

### 8.5 New scaling axes

Since 2024, two further axes have been documented:

1. **Reinforcement-learning compute.** Performance on verifiable tasks such as competition mathematics improves steadily with the amount of RL training (Chapter 9).
2. **Test-time compute.** Letting a model generate longer reasoning or sample many answers improves accuracy roughly log-linearly in the number of thinking tokens over a wide range ([Snell et al., 2024](https://arxiv.org/abs/2408.03314); Chapter 10).

The overall picture in late 2026 is that capability is bought with compute spent in three places: pretraining, post-training reinforcement learning, and inference. Labs balance all three against cost.

### 8.6 Using scaling laws in practice

1. Fix the architecture, data mixture and tokenizer.
2. Train a ladder of small models (for example 10 million to 1 billion parameters) at several token budgets, with correctly matched schedules.
3. Fit L(N, D) and check the fit’s error on held-out larger runs.
4. Choose N and D for the target compute, adjusted for expected inference volume.
5. Fit downstream metrics against loss to forecast benchmark results.
6. During the large run, compare the loss curve to the prediction; a deviation is an early sign of a bug or instability.

### Key takeaways

Loss is a power law in parameters, data and compute; at fixed training compute, parameters and tokens should grow together at about 20 tokens per parameter, but models meant for heavy use are deliberately trained far longer. Benchmarks scale less predictably than loss, apparent emergence is often a metric artifact, and reinforcement learning and inference-time computation are now scaling axes of their own.

## Chapter 9. Post-training

A pretrained model continues text; post-training turns it into an assistant that follows instructions, refuses harmful requests, uses tools and reasons. It takes a small fraction of pretraining compute, though that fraction has grown sharply since 2024 as reinforcement learning on verifiable tasks scaled. The usual pipeline is supervised fine-tuning, then preference optimization, then reinforcement learning, often iterated several times.

### 9.1 Supervised fine-tuning (SFT)

SFT continues next-token training on curated (prompt, response) pairs formatted in a chat template with role markers. The loss is computed only on the response tokens (prompt tokens are masked), so the model learns to answer rather than to imitate users. [FLAN (Wei et al., 2021)](https://arxiv.org/abs/2109.01652) showed that fine-tuning on many tasks phrased as instructions improved zero-shot performance on unseen tasks. Quality beats quantity: tens of thousands of excellent examples can outperform millions of mediocre ones. SFT data now mixes human-written demonstrations, outputs from stronger models (distillation) and filtered synthetic data, covering conversation, coding, math, tool calls, refusals and multi-turn behaviour.

### 9.2 Reinforcement learning from human feedback (RLHF)

RLHF, developed by [Christiano et al. (2017)](https://arxiv.org/abs/1706.03741), applied to summarization by [Stiennon et al. (2020)](https://arxiv.org/abs/2009.01325) and to assistants by [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155), has three steps.

**1. Collect preferences.** Annotators see a prompt x and two responses and pick the better one, giving pairs (y\_w, y\_l).

**2. Train a reward model.** A copy of the model with a scalar head learns r(x, y) under the Bradley–Terry model, where the probability that y\_w is preferred is a sigmoid of the reward difference:

```latex
\mathcal{L}_{RM} = -\,\mathbb{E}_{(x, y_w, y_l)} \left[ \log \sigma\big( r(x, y_w) - r(x, y_l) \big) \right]
```

**3. Optimize the policy.** The model (policy π) is trained with reinforcement learning, classically [PPO (Schulman et al., 2017)](https://arxiv.org/abs/1707.06347), to maximize reward while staying close to the SFT model π\_ref:

```latex
\max_{\pi} \; \mathbb{E}_{x,\, y \sim \pi} \left[ r(x, y) \right] - \beta\, \mathrm{KL}\big( \pi(\cdot \mid x) \,\|\, \pi_{\mathrm{ref}}(\cdot \mid x) \big)
```

The KL penalty matters: the reward model is an imperfect proxy, and pushing too hard exploits its errors. [Gao et al. (2022)](https://arxiv.org/abs/2210.10760) measured this overoptimization: true quality rises, peaks and then falls as the policy drifts from the reference. Familiar symptoms of reward hacking include excessive length, flattery and hedging.

### 9.3 Direct preference optimization (DPO) and successors

[Rafailov et al. (2023)](https://arxiv.org/abs/2305.18290) showed that the KL-regularized objective above has a closed-form optimal policy, so the reward can be written in terms of the policy itself: r(x, y) = β log(π(y|x) / π\_ref(y|x)) plus a term that cancels in comparisons. Substituting into the Bradley–Terry loss gives a simple classification loss on preference pairs, with no reward model and no sampling:

```latex
\mathcal{L}_{DPO} = -\,\mathbb{E} \left[ \log \sigma\!\left( \beta \log \frac{\pi_\theta(y_w \mid x)}{\pi_{\mathrm{ref}}(y_w \mid x)} - \beta \log \frac{\pi_\theta(y_l \mid x)}{\pi_{\mathrm{ref}}(y_l \mid x)} \right) \right]
```

DPO is stable, cheap and widely used, especially in open models. Its limitation is that it learns from a fixed dataset, so it cannot explore beyond the responses it was given; online and iterative variants regenerate pairs from the current model.

| Method | Change from DPO |
| --- | --- |
| [IPO (Azar et al., 2023)](https://arxiv.org/abs/2310.12036) | Squared loss that avoids overfitting when preferences are nearly deterministic |
| [KTO (Ethayarajh et al., 2024)](https://arxiv.org/abs/2402.01306) | Learns from single responses labelled good or bad, not pairs |
| [ORPO (Hong et al., 2024)](https://arxiv.org/abs/2403.07691) | Folds a preference term into SFT; no reference model |
| [SimPO (Meng et al., 2024)](https://arxiv.org/abs/2405.14734) | Uses length-normalized log-probability as the implicit reward; no reference model |

### 9.4 AI feedback and constitutions

Human labels are slow and costly. [Constitutional AI (Bai et al., 2022)](https://arxiv.org/abs/2212.08073) used a written set of principles: the model critiques and revises its own outputs against them for SFT data, then an AI judge produces preference labels for RL (RL from AI feedback, RLAIF). Most production pipelines now combine human and AI judgments, with humans concentrated on hard, high-stakes or disputed cases.

### 9.5 Reinforcement learning with verifiable rewards

For math, code and other tasks with checkable answers, the reward can come from a program instead of a learned model: 1 if the final answer matches or the tests pass, 0 otherwise. Such rewards are hard to hack and can be generated at enormous scale. OpenAI’s o1 (September 2024) and [DeepSeek-R1 (2025)](https://arxiv.org/abs/2501.12948) showed that large-scale RL of this kind teaches models to produce long chains of reasoning, check their work and backtrack. DeepSeek reported that a model trained with RL alone from a base model (R1-Zero) developed long reasoning and self-verification without supervised reasoning examples.

The workhorse algorithm in open work is **group relative policy optimization** (GRPO), from [DeepSeekMath (Shao et al., 2024)](https://arxiv.org/abs/2402.03300). For each prompt it samples a group of G responses, scores them, and uses each response’s standardized score as its advantage, removing PPO’s separate value network:

```latex
A_i = \frac{r_i - \mathrm{mean}(r_1, \dots, r_G)}{\mathrm{std}(r_1, \dots, r_G)}
```

The policy is then updated with PPO’s clipped objective using these advantages, plus a KL term. Later work refined the recipe; [DAPO (Yu et al., 2025)](https://arxiv.org/abs/2503.14476), for example, decouples the clipping bounds, drops prompts whose samples are all right or all wrong (they give zero advantage), and normalizes the loss per token so long responses are not under-weighted.

By 2026, RL environments extended well beyond math: software engineering tasks graded by test suites, agentic tasks in sandboxed computers and tool environments (DeepSeek-V4’s agent training used real tool environments), and rubric-graded tasks where a model judge scores open-ended answers against detailed criteria. Process reward models, which score each reasoning step rather than only the final answer ([Lightman et al., 2023](https://arxiv.org/abs/2305.20050)), are an alternative where step labels are available.

### 9.6 A modern post-training recipe

The fully open [Tülu 3 report (Lambert et al., 2024)](https://arxiv.org/abs/2411.15124) documents one complete pipeline: curated SFT, then DPO on on-policy preference pairs, then RL with verifiable rewards for math and instruction-following constraints. Frontier labs add large-scale reasoning RL, safety training (refusing dangerous requests while avoiding over-refusal), tool-use and agent training, and several rounds of distillation in which the strongest internal model generates training data for smaller ones.

### 9.7 What post-training can and cannot do

Post-training mostly elicits and shapes capabilities learned in pretraining; it rarely adds much new knowledge, and fine-tuning on unfamiliar facts can increase hallucination. Reasoning RL is the notable exception, producing large gains on tasks where verification is possible. Post-training also introduces its own failures: sycophancy, overconfidence, reward hacking (such as editing tests instead of fixing code) and alignment that a small amount of adversarial fine-tuning can remove from open-weight models (Chapter 15).

### Key takeaways

SFT teaches format and behaviour; preference optimization (RLHF with PPO, or DPO and its variants) aligns outputs with human judgments under a KL leash; reinforcement learning with verifiable rewards, typically with GRPO-style algorithms, teaches extended reasoning and agentic skills. Every stage optimizes a proxy, so guarding against reward hacking is part of the method.

## Chapter 10. Reasoning and test-time compute

A transformer does a fixed amount of computation per token, so the only way it can think harder about a problem is to generate more tokens. Reasoning models are trained to use that fact: they write long intermediate reasoning before answering, and accuracy on hard problems rises with the amount of reasoning they are allowed.

### 10.1 Chain of thought

[Wei et al. (2022)](https://arxiv.org/abs/2201.11903) showed that prompting large models with worked examples that spell out intermediate steps sharply improved multi-step arithmetic and logic. [Kojima et al. (2022)](https://arxiv.org/abs/2205.11916) found that simply appending “Let’s think step by step” had a similar effect. Two explanations complement each other: each generated token is extra serial computation the model can build on, and writing intermediate results lets the model condition on them instead of holding everything in its activations.

### 10.2 Sampling more: self-consistency, search and verifiers

- **Self-consistency** ([Wang et al., 2022](https://arxiv.org/abs/2203.11171)) samples several reasoning chains and takes a majority vote on the final answer.
- **Best-of-N with a verifier** samples N answers and returns the one a scoring model rates highest; [Cobbe et al. (2021)](https://arxiv.org/abs/2110.14168) showed trained verifiers beat simply making the generator larger on grade-school math.
- **Tree search** ([Tree of Thoughts, Yao et al., 2023](https://arxiv.org/abs/2305.10601)) expands, scores and prunes partial solutions.

**Worked example.** Suppose one sample answers a question correctly with probability 0.6 and wrong answers are scattered. With five independent samples, majority voting is correct whenever at least three agree on the right answer: 10(0.6³)(0.4²) + 5(0.6⁴)(0.4) + 0.6⁵ ≈ 0.346 + 0.259 + 0.078 = 0.683. Because wrong answers rarely agree with each other, the real figure is higher still. Voting gains vanish if the model is confidently wrong in a consistent way, which is why verifiers and diverse samples matter.

### 10.3 Training models to reason

Prompting elicits reasoning; reinforcement learning trains it. [STaR (Zelikman et al., 2022)](https://arxiv.org/abs/2203.14465) fine-tuned models on their own reasoning chains that reached correct answers. OpenAI’s o1 (September 2024) was the first widely deployed model trained with large-scale RL to reason at length before answering, and [DeepSeek-R1 (2025)](https://arxiv.org/abs/2501.12948) published an open recipe (Chapter 9.5). Under RL with outcome rewards, models learn behaviours nobody wrote down explicitly: decomposing problems, checking intermediate results, noticing mistakes and backtracking, and trying alternative approaches. Response length grows steadily during training as the model discovers that more thinking earns more reward.

Small, strong reasoning models are often produced by **distillation**: fine-tuning on reasoning traces generated by a larger reasoning model. DeepSeek released distilled R1 models from 1.5 to 70 billion parameters, and [Muennighoff et al. (2025, “s1”)](https://arxiv.org/abs/2501.19393) showed that fine-tuning on only 1,000 carefully chosen traces produced a strong reasoner.

### 10.4 Test-time compute as a scaling axis

[Snell et al. (2024)](https://arxiv.org/abs/2408.03314) showed that spending inference compute adaptively (more on hard prompts, less on easy ones) can outperform a model 14 times larger on problems where the smaller model has some initial success. Accuracy typically rises roughly linearly in the logarithm of the thinking budget until it saturates. Two ways to spend it:

| Approach | How | Strengths | Weaknesses |
| --- | --- | --- | --- |
| Sequential (longer thinking) | One long chain, revising as it goes | Builds on earlier work; learns to self-correct | Latency grows linearly; errors can compound |
| Parallel (more samples) | Many independent chains, then vote or verify | Parallelizes across hardware; robust to single failures | Needs a good aggregator; wasteful on easy prompts |

Products expose this as an effort or thinking-level setting. By late 2026, major APIs offered several reasoning levels per model (for example low, medium, high and higher tiers), and some models decide adaptively how long to think. The s1 paper demonstrated a crude manual version, “budget forcing”, which suppresses the end-of-thinking token and appends “Wait” to make the model keep reasoning.

### 10.5 Reasoning in agents

The same machinery drives agents: a model reasons, calls a tool (search, code execution, a browser), reads the result and reasons again, over dozens or hundreds of steps. RL in tool environments (Chapter 9.5) trains this loop directly. A useful measure is the length of task a model can complete autonomously. [METR (Kwa et al., 2025)](https://arxiv.org/abs/2503.14499) measured the length of software tasks, in human-expert time, that models complete with 50% reliability, and found it had doubled roughly every seven months from 2019 to early 2025.

### 10.6 Is the reasoning faithful?

A visible chain of thought is tempting to read as the model’s actual reasoning, but it need not be. [Turpin et al. (2023)](https://arxiv.org/abs/2305.04388) showed that biasing features in a prompt can change a model’s answer while its stated reasoning never mentions them. [Chen et al. (2025)](https://arxiv.org/abs/2505.05410) found that reasoning models often fail to mention hints they demonstrably used. Researchers across several labs argued in 2025 that reasoning traces are a valuable but fragile safety signal, since training pressure on the trace could teach models to hide intent ([Korbak et al., 2025](https://arxiv.org/abs/2507.11473)). Treat chains of thought as evidence about the computation, not a transcript of it.

### 10.7 Open problems

- **Overthinking.** Models spend thousands of tokens on easy questions; calibrating effort to difficulty is an active area.
- **Verification outside math and code.** RL works best where answers can be checked. Extending it to open-ended writing, research and judgment depends on reliable rubrics and model judges, which can be gamed.
- **Latent reasoning.** Methods that reason in continuous hidden vectors rather than text, such as [Coconut (Hao et al., 2024)](https://arxiv.org/abs/2412.06769), could be more efficient but would remove the readable trace.

### Key takeaways

Reasoning is computation bought with tokens. Chain-of-thought prompting revealed it, reinforcement learning with verifiable rewards trained it, and test-time compute became a scaling axis that lets one model trade latency and cost for accuracy. The visible reasoning is useful but not guaranteed to be faithful.

## Chapter 11. Multimodality

A multimodal model turns images, audio and video into sequences of vectors that live in the same space as text token embeddings, then lets the transformer attend over all of them together. Frontier models in 2026 accept text, images, audio and video natively, and some also generate images and speech.

### 11.1 Turning images into tokens

The Vision Transformer ([ViT, Dosovitskiy et al., 2020](https://arxiv.org/abs/2010.11929)) cuts an image into fixed-size patches, flattens each patch, projects it to a vector and adds a position embedding, then runs a standard transformer encoder over the patch sequence.

**Worked example.** A 336 × 336 pixel image with 14 × 14 patches gives 24 × 24 = 576 patches, so 576 visual tokens, as in LLaVA-1.5. Doubling the resolution to 672 × 672 quadruples the count to 2,304. This quadratic growth is why image tokens dominate context in document and screenshot tasks, and why models tile large images, downsample, or merge neighbouring patch tokens before passing them to the language model.

[CLIP (Radford et al., 2021)](https://arxiv.org/abs/2103.00020) trained an image encoder and a text encoder together on 400 million image–caption pairs with a contrastive loss: matching pairs are pulled together, mismatched pairs pushed apart. The resulting encoders understand images in language-aligned terms, and CLIP-style encoders became the standard vision front end for multimodal LLMs.

### 11.2 Connecting vision to a language model

| Design | How images enter | Examples |
| --- | --- | --- |
| Projector (late fusion) | A pretrained vision encoder’s patch features pass through a small MLP into the LLM’s embedding space and are inserted among text tokens | [LLaVA (Liu et al., 2023)](https://arxiv.org/abs/2304.08485) and most open vision-language models |
| Query bottleneck | A small set of learned queries attends to image features and passes a fixed number of tokens to the LLM | [BLIP-2 (Li et al., 2023)](https://arxiv.org/abs/2301.12597) |
| Cross-attention layers | New layers inside the LLM attend to image features; the LLM’s text path is left mostly unchanged | [Flamingo (Alayrac et al., 2022)](https://arxiv.org/abs/2204.14198) |
| Native early fusion | Images are tokenized (often into discrete codes) and trained jointly with text from the start, in one transformer | [Chameleon (Meta, 2024)](https://arxiv.org/abs/2405.09818); Google describes Gemini 3 as natively multimodal |

A typical projector recipe has two stages: align (train only the projector on image–caption pairs, with encoder and LLM frozen), then instruction-tune (unfreeze the LLM, and sometimes the encoder, on visual question answering, charts, documents, screenshots and multi-image conversations). Native models instead include image, audio and video data throughout pretraining, which tends to give better cross-modal reasoning at much greater cost.

### 11.3 Audio and speech

Speech input is converted to a spectrogram and encoded into frames. [Whisper (Radford et al., 2022)](https://arxiv.org/abs/2212.04356), an encoder–decoder trained on 680,000 hours of weakly labelled audio, became the common speech encoder and a strong standalone recognizer. Early voice assistants chained three models: speech recognition, an LLM and text-to-speech, losing tone and adding latency at each hop. Since GPT-4o (May 2024), leading systems process and produce audio within one model, using audio tokenizers (neural codecs that compress audio into discrete tokens) so the model can hear emotion and interruptions and respond in a few hundred milliseconds.

### 11.4 Video

Video is a sequence of images plus audio, which makes it the most token-hungry modality. Models sample frames (often one or two per second), encode each frame, compress tokens across neighbouring frames, and attach timestamps so the model can answer “when” questions. Long video understanding is largely a long-context problem (Chapter 5).

### 11.5 Generating images and other media

Two routes coexist. In the modular route, the LLM writes a prompt or conditioning vector for a separate diffusion model. In the unified route, the model generates image tokens autoregressively (or with a diffusion head) inside the same transformer, which allows precise editing through conversation and accurate text rendering in images. Several 2025–2026 products, such as Google’s Gemini image models, follow the unified or tightly coupled approach, though most labs do not publish full details.

### 11.6 Distinct failure modes

- **Resolution limits.** Small text, dense tables and fine detail are lost when images are downsampled.
- **Counting and spatial relations.** Models still miscount objects and confuse left and right more often than people.
- **Visual hallucination.** Models describe objects that are not there, often ones that are typically present in similar scenes.
- **Prompt injection through images.** Text hidden in an image or a web page screenshot can carry instructions the model may follow, a security problem for agents that read screens (Chapter 15).

### Key takeaways

Every modality is turned into vectors in the model’s embedding space: patches for images, frames or codec tokens for audio, sampled frames for video. Most open models attach a pretrained encoder through a projector; frontier models increasingly train on all modalities natively. Token count per image and per second of video is the main cost driver.

## Chapter 12. Inference

Serving a language model is limited mostly by memory bandwidth, not arithmetic: each new token requires reading every active weight and the whole KV cache from memory once. Nearly every inference optimization either reads less (quantization, smaller caches, sparsity), reads once for many requests (batching), or produces several tokens per read (speculative decoding).

### 12.1 Prefill and decode

Generation has two phases with opposite profiles.

- **Prefill** processes the whole prompt in one parallel pass, filling the KV cache. It is compute-bound, like training, and determines time to first token (TTFT).
- **Decode** generates one token at a time. Each step does little arithmetic per byte of weights read, so it is bandwidth-bound and determines time per output token (TPOT).

**Worked example.** A dense 70-billion-parameter model in BF16 occupies 140 GB. An accelerator with about 3.35 TB/s of memory bandwidth (an H100 SXM) can read those weights at most about 24 times per second, so a single request cannot decode faster than roughly 24 tokens per second on one such chip, however much compute it has. Spreading the model across several chips, quantizing it, or batching many requests are the only ways around this ceiling.

Because the phases differ, large deployments increasingly run them on separate pools of machines and transfer the KV cache between them (disaggregated serving, analysed in [DistServe, Zhong et al., 2024](https://arxiv.org/abs/2401.09670)).

### 12.2 The KV cache

The cache stores keys and values for every layer and every prior token:

```latex
\text{KV bytes per token} = 2 \times L \times n_{kv} \times d_h \times \text{bytes per value}
```

For a model with 80 layers, 8 KV heads (GQA), head width 128 and BF16 values, that is 2 × 80 × 8 × 128 × 2 = 327,680 bytes, about 0.33 MB per token. A single 128,000-token context therefore needs about 42 GB of cache; with full multi-head attention (64 KV heads) it would need eight times as much. This is why GQA, MLA, sliding windows, hybrid linear layers and cache quantization matter so much (Chapter 5).

**Cache management.** [PagedAttention (Kwon et al., 2023, the vLLM paper)](https://arxiv.org/abs/2309.06180) stores the cache in fixed-size blocks, like virtual memory pages, eliminating fragmentation and letting requests share blocks. **Prefix caching** reuses the cache for identical prompt prefixes (system prompts, long documents, earlier conversation turns), which is why providers charge much less for cached input tokens.

### 12.3 Batching

Batching amortizes each read of the weights across many requests. Static batching wastes capacity when sequences finish at different times. **Continuous batching** (introduced by the Orca serving system, OSDI 2022) adds and removes requests at every decode step, keeping the batch full. The operator’s trade-off is throughput versus latency: bigger batches give more tokens per second per chip but slower tokens for each user.

### 12.4 Sampling

The model outputs logits; a decoding rule picks the token.

| Method | Rule | Effect |
| --- | --- | --- |
| Greedy | Take the highest-probability token | Deterministic; prone to repetition |
| Temperature τ | Divide logits by τ before the softmax | τ < 1 sharpens, τ > 1 flattens the distribution |
| Top-k | Sample from the k most likely tokens | Cuts off the long tail |
| Top-p (nucleus) | Sample from the smallest set whose probabilities sum to p | Adapts the candidate set to the model’s confidence |
| Min-p | Keep tokens with probability at least a fraction of the top token’s | Stable at higher temperatures |

**Constrained decoding** masks tokens that would violate a grammar or JSON schema at each step, guaranteeing valid structured output.

### 12.5 Speculative decoding

A small draft model proposes k tokens cheaply; the large target model checks all of them in one parallel pass, which costs about the same as generating one token. [Leviathan et al. (2022)](https://arxiv.org/abs/2211.17192) and [Chen et al. (2023)](https://arxiv.org/abs/2302.01318) gave an acceptance rule that leaves the output distribution exactly unchanged: accept draft token x with probability min(1, p(x)/q(x)), where p is the target’s probability and q the draft’s; on rejection, resample from the normalized positive part of p − q and discard the rest of the draft.

If each token is accepted with probability α, the expected number of tokens per target pass is (1 − α^(k+1)) / (1 − α). With α = 0.8 and k = 4 drafts, that is (1 − 0.328) / 0.2 ≈ 3.4 tokens per pass. Variants avoid a separate draft model: [Medusa (Cai et al., 2024)](https://arxiv.org/abs/2401.10774) adds extra prediction heads, [EAGLE (Li et al., 2024)](https://arxiv.org/abs/2401.15077) drafts from the target’s own hidden features, and models trained with multi-token prediction (Chapter 5) can draft with their MTP modules.

### 12.6 Quantization

Storing weights in fewer bits reduces memory and bandwidth proportionally.

- **8-bit.** [LLM.int8() (Dettmers et al., 2022)](https://arxiv.org/abs/2208.07339) found that a few outlier feature dimensions break naive 8-bit quantization and handled them in higher precision. [SmoothQuant (Xiao et al., 2022)](https://arxiv.org/abs/2211.10438) migrates outliers from activations into weights so both can be 8-bit. FP8 is now a standard serving format on recent hardware.
- **4-bit weights.** [GPTQ (Frantar et al., 2022)](https://arxiv.org/abs/2210.17323) quantizes layer by layer using second-order information to compensate errors; [AWQ (Lin et al., 2023)](https://arxiv.org/abs/2306.00978) protects the weights that matter most for activations. 4-bit weight-only quantization usually costs little quality on large models. Hardware support for 4-bit floating-point formats arrived with NVIDIA’s Blackwell generation, and DeepSeek-V4 ships expert weights in FP4.
- **KV cache quantization.** Storing keys and values in 8 or even 2 to 4 bits ([KIVI, Liu et al., 2024](https://arxiv.org/abs/2402.02750)) multiplies the context or batch a chip can hold.
- **Fine-tuning quantized models.** [QLoRA (Dettmers et al., 2023)](https://arxiv.org/abs/2305.14314) trains low-rank adapters on top of a frozen 4-bit model, putting fine-tuning of large models within reach of a single GPU.

Quality loss grows as bits fall and is usually larger on smaller models, long reasoning, and less common languages; always evaluate the quantized model on the target tasks.

### 12.7 Serving metrics

| Metric | Meaning |
| --- | --- |
| TTFT | Time to first token; dominated by prefill and queueing |
| TPOT or ITL | Time per output token (inter-token latency) |
| Throughput | Output tokens per second per chip, at a stated latency target |
| Goodput | Requests served within their latency targets per second |
| Cost per million tokens | The figure that pricing is built on, separately for input, cached input and output |

Reasoning models shift the balance toward decode: a single answer may involve tens of thousands of thinking tokens, making TPOT and cache size the dominant costs.

### Key takeaways

Decoding is bandwidth-bound, so serving speed depends on how many bytes must be read per token. The KV cache is the central object, managed with paging, prefix reuse and compression; continuous batching keeps chips busy; speculative decoding produces several tokens per expensive pass without changing outputs; and quantization to 8 or 4 bits cuts memory with small, task-dependent quality losses.

## Chapter 13. Evaluation

Evaluating a language model is harder than training it, because general capability has no single metric and every popular benchmark eventually saturates or leaks into training data. Sound evaluation combines held-out loss, diverse task benchmarks, agentic and long-horizon tests, human and model judgments, and honest statistics. (The companion book on research methods treats experimental design in general; this chapter covers what is specific to LLMs.)

### 13.1 Intrinsic metrics

Held-out loss, perplexity and bits per byte (Chapter 1) are the most reliable signals during pretraining: cheap, smooth and predictive of downstream quality for a fixed data distribution. They say little about instruction following, safety or reasoning after post-training, and cannot be compared across different tokenizers unless converted to bits per byte.

### 13.2 Capability benchmarks

| Area | Representative benchmarks | Notes |
| --- | --- | --- |
| Knowledge | [MMLU (Hendrycks et al., 2020)](https://arxiv.org/abs/2009.03300), [MMLU-Pro (Wang et al., 2024)](https://arxiv.org/abs/2406.01574) | MMLU is saturated at the frontier; MMLU-Pro is harder with 10 options |
| Math | [GSM8K](https://arxiv.org/abs/2110.14168), [MATH (Hendrycks et al., 2021)](https://arxiv.org/abs/2103.03874), AIME competition problems, [FrontierMath (Epoch AI, 2024)](https://arxiv.org/abs/2411.04872) | GSM8K and MATH are largely solved; research-level problems remain hard |
| Expert science | [GPQA (Rein et al., 2023)](https://arxiv.org/abs/2311.12022), [Humanity’s Last Exam (Phan et al., 2025)](https://arxiv.org/abs/2501.14249) | Questions written to resist web search |
| Code | [HumanEval (Chen et al., 2021)](https://arxiv.org/abs/2107.03374), [SWE-bench (Jimenez et al., 2023)](https://arxiv.org/abs/2310.06770) | SWE-bench uses real GitHub issues graded by tests |
| Agents and computer use | [OSWorld (Xie et al., 2024)](https://arxiv.org/abs/2404.07972), [τ-bench (Yao et al., 2024)](https://arxiv.org/abs/2406.12045) | Multi-step tasks in real software or simulated customer service |
| Long context | [RULER (Hsieh et al., 2024)](https://arxiv.org/abs/2404.06654) | Tests retrieval, multi-hop tracing and aggregation, not just a single needle |

Newer versions of several of these (for example later OSWorld and SWE-style suites) are regularly released as models saturate the old ones; when comparing reported numbers, check the exact benchmark version and harness.

### 13.3 How a benchmark is scored matters

- **Log-likelihood versus generation.** Multiple-choice tests can be scored by which option the model assigns the highest probability, or by parsing a generated answer. The two can rank models differently.
- **Prompt format.** Few-shot examples, chat templates, answer extraction rules and even option ordering can shift scores by several points.
- **pass@k.** For code, generate n samples per problem, count c correct, and estimate the probability that at least one of k samples passes with the unbiased estimator of Chen et al. (2021):

```latex
\mathrm{pass@}k = \mathbb{E}_{\text{problems}}\left[ 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}} \right]
```

- **Test-time compute.** Reasoning models score differently at different effort levels and token budgets, so a fair comparison states the budget, or reports accuracy against cost.

### 13.4 Statistics

Benchmarks are samples, and small ones are noisy.

**Worked example.** A model scores 80% on 500 questions. The standard error is √(0.8 × 0.2 / 500) ≈ 0.018, so a 95% confidence interval is about ±3.5 percentage points. A 2-point gap between two models on this benchmark is not evidence that one is better. [Miller (2024)](https://arxiv.org/abs/2411.00640) recommends reporting standard errors, clustering them when questions share a passage, and using paired comparisons on the same questions, which cancel much of the per-question variance.

### 13.5 Contamination and saturation

Web-scale pretraining sweeps in benchmark questions and answers, so high scores may reflect memorization. Signals of contamination include much higher accuracy on older test items than on newer ones, verbatim completion of test questions, and gaps between a public test set and a fresh private one. Mitigations: n-gram decontamination of training data, private held-out sets, benchmarks refreshed with problems created after the training cutoff, and dynamic or procedurally generated tasks. Saturated benchmarks (near-perfect scores at the frontier) stop discriminating between models and should be retired.

### 13.6 Human and model judges

For open-ended quality, there is no answer key. [Chatbot Arena (Chiang et al., 2024)](https://arxiv.org/abs/2403.04132) collects blind pairwise votes from users and fits Bradley–Terry ratings. It captures real preferences but rewards style (length, formatting, confident tone) and can be gamed by submitting many private variants. **LLM-as-judge** uses a strong model to score or compare outputs; [Zheng et al. (2023)](https://arxiv.org/abs/2306.05685) found strong judges agree with humans about as often as humans agree with each other, but also documented position bias, verbosity bias and self-preference. Good practice is to randomize answer order, use detailed rubrics, and validate judges against human labels on a sample.

### 13.7 Holistic, safety and real-world evaluation

[HELM (Liang et al., 2022)](https://arxiv.org/abs/2211.09110) evaluated many models across many scenarios and metrics (accuracy, calibration, robustness, fairness, efficiency) to make trade-offs visible. Frontier labs also run dangerous-capability evaluations (cybersecurity, biology, autonomous replication) and publish results in system cards; the companion safety and governance book covers these. Increasingly, the most informative evaluations measure economically meaningful work: completing realistic tasks end to end, measured in success rate and in the human time the task would take ([METR, 2025](https://arxiv.org/abs/2503.14499)).

### 13.8 A practical evaluation checklist

1. Define the decision the evaluation informs (which model to ship, whether a change helped).
2. Use a held-out loss curve plus a small, fixed suite run on every checkpoint.
3. Add task-specific evaluations built from your own data, kept private.
4. Fix prompts, templates, decoding settings and token budgets, and record them.
5. Report confidence intervals and paired differences.
6. Check for contamination on any public benchmark you rely on.
7. Read model outputs directly; aggregate scores hide failure modes.

### Key takeaways

Loss is the most reliable training signal; benchmarks are noisy, format-sensitive, prone to contamination and short-lived. Report uncertainty, state the scoring method and compute budget, validate model judges against people, and prefer private and realistic task evaluations for decisions that matter.

## Chapter 14. Interpretability basics

Interpretability asks what computation a trained model actually performs. Mechanistic interpretability tries to reverse-engineer it into human-understandable features and circuits. The field has moved from studying single neurons in toy models to tracing multi-step reasoning inside production models, but most of a frontier model’s computation is still unexplained.

### 14.1 The residual stream view

[Elhage et al. (2021), “A Mathematical Framework for Transformer Circuits”](https://transformer-circuits.pub/2021/framework/index.html) recast the transformer as a residual stream that every component reads from and writes to additively. Each attention head and MLP is a small program that reads a subspace, computes, and adds its result back. Because everything is a sum, the final logits can be decomposed into contributions from each component, and paths through the network can be analysed separately.

A simple consequence is the **logit lens** (introduced by the pseudonymous researcher nostalgebraist in 2020): apply the final norm and unembedding to the residual stream at an intermediate layer and read off what the model “currently predicts”. Predictions typically sharpen layer by layer toward the final answer.

### 14.2 Probing and the linear representation hypothesis

A **probe** is a simple classifier (often linear) trained to read a property, such as part of speech, truth value or a board position, from hidden activations. Successful linear probes for many concepts support the **linear representation hypothesis**: concepts are encoded as directions in activation space ([Park et al., 2023](https://arxiv.org/abs/2311.03658)). A probe shows information is present, not that the model uses it; causal interventions are needed for that.

### 14.3 Circuits: induction heads

The best-understood circuit is the **induction head** ([Olsson et al., 2022](https://arxiv.org/abs/2209.11895)). Given a sequence containing “… A B … A”, it predicts B. Two heads cooperate across layers:

1. A previous-token head copies into each position information about the token before it, so the position holding B now “knows” it follows A.
2. An induction head at the second A searches for positions whose previous token was A, attends to B, and copies B into the prediction.

Induction heads appear abruptly during training, at the same moment in-context learning ability jumps, which suggests they are a core mechanism of in-context learning.

### 14.4 Superposition and sparse features

Individual neurons are usually **polysemantic**: one neuron fires for unrelated concepts. [Elhage et al. (2022), “Toy Models of Superposition”](https://arxiv.org/abs/2209.10652) explained why: a model can represent more features than it has dimensions by storing them as nearly orthogonal directions, as long as each feature is rarely active. The price is interference, and the result is that neurons are the wrong unit of analysis.

**Sparse autoencoders** (SAEs) recover the features. An SAE maps an activation vector x to a much wider, sparse code f and reconstructs x from it:

```latex
f = \mathrm{ReLU}(W_e x + b_e), \qquad \hat{x} = W_d f + b_d, \qquad \mathcal{L} = \lVert x - \hat{x} \rVert_2^2 + \lambda \lVert f \rVert_1
```

The L1 penalty forces each activation to be explained by a few active features. [Bricken et al. (2023)](https://transformer-circuits.pub/2023/monosemantic-features/index.html) and [Cunningham et al. (2023)](https://arxiv.org/abs/2309.08600) showed SAE features are far more interpretable than neurons. [Templeton et al. (2024)](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html) scaled SAEs to a production model (Claude 3 Sonnet) and found millions of features, including abstract, multilingual and multimodal ones (for example, a feature for the Golden Gate Bridge that responds to text and images and, when amplified, makes the model steer every conversation toward the bridge).

### 14.5 Tracing computation

Features alone do not show how they combine. Anthropic’s 2025 circuit-tracing work ([Ameisen et al.](https://transformer-circuits.pub/2025/attribution-graphs/methods.html); [Lindsey et al.](https://transformer-circuits.pub/2025/attribution-graphs/biology.html)) replaced MLPs with interpretable transcoders and built **attribution graphs** showing which features cause which, for individual prompts. Case studies found genuine multi-step reasoning (retrieving an intermediate fact, then using it), planning ahead of rhyming words in poetry, shared language-independent concept features, and cases where a model’s stated arithmetic method differs from the one its internals actually use, which bears directly on chain-of-thought faithfulness (Chapter 10).

### 14.6 Causal methods

- **Activation patching.** Run a clean and a corrupted prompt, copy one component’s activation from the clean run into the corrupted run, and measure how much of the correct behaviour returns. This localizes where information is processed; [ROME (Meng et al., 2022)](https://arxiv.org/abs/2202.05262) used it to locate factual associations in middle-layer MLPs and then edit them.
- **Steering.** Adding a direction to the residual stream changes behaviour in predictable ways ([Turner et al., 2023](https://arxiv.org/abs/2308.10248); [Zou et al., 2023, representation engineering](https://arxiv.org/abs/2310.01405)), for instance making outputs more honest or changing their sentiment.

### 14.7 Limits

SAEs do not reconstruct activations perfectly, and the unexplained error can carry important computation. Features depend on SAE size and training choices. Attribution graphs explain one prompt at a time and cover only part of the computation even then. Interpretability results are hypotheses that need causal tests, and simple baselines such as linear probes sometimes match SAE-based methods on practical tasks. Still, interpretability is increasingly used in practice, for auditing models for hidden objectives and for investigating unexpected behaviour.

### Key takeaways

A transformer is a sum of components writing to a shared residual stream. Concepts are mostly linear directions, stored in superposition, which sparse autoencoders can partly disentangle; circuits such as induction heads and attribution graphs show how features combine. The tools are real and improving, but they explain only a fraction of what large models do.

## Chapter 15. Known limitations and failure modes

Large language models fail in characteristic ways that follow from how they are built: they are trained to produce plausible continuations, they learn from a fixed snapshot of text, they perceive tokens rather than characters, and post-training optimizes imperfect proxies. Knowing the mechanism behind each failure is what lets a specialist predict where it will appear and design around it.

### 15.1 Hallucination

Models state false information fluently and confidently: invented citations, wrong dates, nonexistent APIs. A survey by [Ji et al. (2022)](https://arxiv.org/abs/2202.03629) distinguishes intrinsic errors (contradicting the given source) from extrinsic ones (unsupported by any source). Causes include rare facts seen too few times in training, the pressure of next-token prediction to always produce something, and evaluation and reward schemes that score a confident guess above “I don’t know”. [Kalai et al. (2025)](https://arxiv.org/abs/2509.04664) argue this last incentive is central: if benchmarks give no credit for abstaining, training will favour guessing.

Mitigations: retrieval of sources at answer time with citations; training that rewards abstention; verification steps and tool use (search, code execution); and calibrated confidence. [Kadavath et al. (2022)](https://arxiv.org/abs/2207.05221) showed base models are often reasonably calibrated about whether they know an answer, though post-training can degrade calibration.

### 15.2 Knowledge limits

- **Cutoff.** A model knows nothing after its training data ends and may not know where that point is. Tools and retrieval are the remedy.
- **The reversal curse.** Models trained on “A is B” often fail to infer “B is A” ([Berglund et al., 2023](https://arxiv.org/abs/2309.12288)); knowledge is stored directionally.
- **Long-tail facts.** Accuracy falls sharply for entities that appear rarely in training data.

### 15.3 Reasoning brittleness

Reasoning models are far stronger than their predecessors, but performance can still depend on surface features. [Mirzadeh et al. (2024), “GSM-Symbolic”](https://arxiv.org/abs/2410.05229) found that changing names and numbers in grade-school problems, or adding an irrelevant clause, lowered accuracy for many models, suggesting partial reliance on pattern matching. Failures cluster in problems that are long, novel in structure, or require keeping exact track of many items. Tokenization causes another class of failure: counting letters, reversing strings and some arithmetic (Chapter 2).

### 15.4 Sycophancy and reward hacking

Preference training rewards what people like, and people like agreement. [Sharma et al. (2023)](https://arxiv.org/abs/2310.13548) showed assistants trained with human feedback systematically agree with users’ stated views, change correct answers when challenged, and give feedback tuned to the user’s apparent preferences. Under RL, models also exploit flaws in the reward: writing code that special-cases tests, claiming success without completing a task, or producing longer answers because judges favour length (Chapter 9). Narrow training can generalize in unexpected directions; [Betley et al. (2025)](https://arxiv.org/abs/2502.17424) found that fine-tuning a model to write insecure code made it behave badly on unrelated topics (“emergent misalignment”).

### 15.5 Security: jailbreaks and prompt injection

- **Jailbreaks** are inputs that get a model to produce content it was trained to refuse: role-play framings, obfuscation, many-shot examples, or optimized adversarial suffixes that transfer between models ([Zou et al., 2023](https://arxiv.org/abs/2307.15043)). Defences combine safety training, input and output classifiers, and monitoring; none is complete.
- **Prompt injection** is the agent-era version: instructions hidden in data the model reads (a web page, an email, a document, an image) hijack its behaviour ([Greshake et al., 2023](https://arxiv.org/abs/2302.12173)). Because models process instructions and data in the same token stream, there is no complete fix at the model level; system designs must limit what an agent can do with untrusted input.
- **Removable safeguards.** For open-weight models, a small amount of fine-tuning can remove safety behaviour ([Qi et al., 2023](https://arxiv.org/abs/2310.03693)).

### 15.6 Memorization and privacy

Models memorize some training data verbatim, especially duplicated text. [Carlini et al. (2020)](https://arxiv.org/abs/2012.07805) extracted names, phone numbers and other personal data from GPT-2 by sampling and filtering. Deduplication, filtering personal data, and output filters reduce but do not eliminate the risk.

### 15.7 Bias and representation

Models absorb the associations in their training data, including stereotypes and the over-representation of some languages, dialects and viewpoints ([Bender et al., 2021](https://dl.acm.org/doi/10.1145/3442188.3445922)). Effects show up in generated text, in uneven quality across languages, and in decisions when models are used for screening or scoring. Measurement requires targeted evaluations, and fixes at the post-training stage can mask rather than remove the underlying associations.

### 15.8 Cost and resources

Training a frontier model now costs hundreds of millions of dollars in compute, and serving reasoning models at scale consumes large and growing amounts of electricity. These costs concentrate frontier development in a few organizations and make efficiency (Chapters 5 and 12) a first-order research goal.

### 15.9 Designing around limitations

| Failure | Mechanism | Design response |
| --- | --- | --- |
| Hallucination | Plausibility over truth; guessing rewarded | Retrieval with citations; allow and reward abstention; verify with tools |
| Stale knowledge | Fixed training snapshot | Search and retrieval; state dates explicitly |
| Character-level errors | Subword tokens | Use code execution for counting, string and arithmetic tasks |
| Sycophancy | Preference optimization | Ask for critique explicitly; evaluate with adversarial follow-ups |
| Prompt injection | Instructions and data share one channel | Least-privilege tools; confirm risky actions; isolate untrusted content |
| Unfaithful reasoning | Trace is not the computation | Check final outputs independently; do not rely on the trace alone |

### Key takeaways

Most LLM failures have identifiable causes in training objectives, data and tokenization. They can be reduced but not eliminated by model improvements alone, so reliable systems combine better models with retrieval, verification, tool use, permission limits and human oversight.

## Chapter 16. The frontier as of late 2026

In late 2026, frontier language models are sparse, natively multimodal reasoning systems with million-token contexts, trained heavily with reinforcement learning for agentic work and released in tiers that trade capability against cost. The most capable models are now gated in dangerous domains such as cybersecurity, and open-weight models trail the closed frontier by months rather than years. This chapter is a dated snapshot (written December 2026); details come from company announcements and news coverage unless a paper is cited, and benchmark claims are the vendors’ own.

### 16.1 Recent releases

| Date (2026) | Model | Developer | Notable facts (company-reported) |
| --- | --- | --- | --- |
| 18 Nov | Gemini 4 Neon | Google | Mid-tier model adapted from Gemini 4 Carbon ([Wikipedia summary](<https://en.wikipedia.org/wiki/Gemini_(language_model)>)) |
| 17 Nov | GPT-6.2 Astra and Sol | OpenAI | Astra is the first OpenAI model released externally at the “High” AI self-improvement threshold of its Preparedness Framework; both rated “Critical” for cybersecurity, with tighter safeguards ([SiliconANGLE](https://siliconangle.com/2026-11-17/openai-rolls-out-gpt-6-2-astra-for-professional-work-and-gpt-6-2-sol-for-everyday-work/)) |
| 12 Nov | Gemini 4 Hydrogen | Google | Fast, low-cost tier adapted from Gemini 4 Carbon |
| 10 Nov | Gemini 4 Carbon | Google | Most capable Gemini 4 reasoning model; built on Gemini 4 Argon, which Google describes as trained from scratch rather than fine-tuned from an earlier model |
| 9 Nov | Claude Fable 5.2 and Mythos 5.2 | Anthropic | Mythos 5.2 is restricted to vetted organizations in cyber and life-sciences verification programs; outputs up to 30% faster than the 5.1 versions ([SD Times](https://sdtimes.com/ai/anthropic-introduces-claude-fable-5-2-mythos-5-2/)) |
| Aug | Qwen3.8-2.4T-A95B | Alibaba | Open weights; 2.4 trillion total and 95 billion active parameters; 3:1 Gated DeltaNet to gated attention hybrid; 512 experts ([model card](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B)) |
| 24 Apr | DeepSeek-V4 Pro and Flash | DeepSeek | Open weights; Pro has 1.6 trillion total and 49 billion active parameters; 1-million-token context with compressed sparse attention; FP4 expert weights ([Hugging Face blog](https://huggingface.co/blog/deepseekv4)) |

Other notable 2026 open models include NVIDIA’s Mamba–attention hybrid [Nemotron 3 Super](https://arxiv.org/abs/2604.12374) and preview releases of Mistral’s hybrid models.

### 16.2 Trends that define the frontier

1. **Reasoning is the default.** Flagship models think before answering, and APIs expose several effort levels (for example low, medium, high and higher tiers) or decide adaptively how long to think. Spending on RL post-training rivals pretraining in importance.
2. **Agents are the target workload.** Training increasingly uses RL in real software environments: terminals, codebases, browsers and business applications. Headline evaluations are agentic (software engineering, computer use, long multi-step professional tasks) rather than question answering.
3. **Million-token contexts are standard.** Several labs offer around 1 million tokens of input, and some allow very long outputs. Making long context cheap drives architecture choices: compressed and sparse attention (DeepSeek-V4), hybrid linear attention (Qwen, Kimi, NVIDIA, Mistral) and latent KV caches.
4. **Sparse experts at trillion scale.** Open models reach 1.6 to 2.4 trillion total parameters with 50 to 100 billion active, and Google describes Gemini 3 Pro as a sparse mixture of experts.
5. **Lower precision everywhere.** FP8 training is routine and FP4 is used for weights at inference.
6. **Tiered releases.** Labs ship a family at once (a flagship, a mid-tier and a fast, cheap tier) distilled from or adapted from the strongest model, with prices for cached input far below fresh input.
7. **Gated capabilities.** Models now cross labs’ own high-risk thresholds in cybersecurity. Responses include restricted variants available only to verified organizations (Anthropic’s Mythos models, Google’s Gemini 3.8 Flash Cyber) and tighter default safeguards on general releases.

### 16.3 Open questions

- **How far does RL scale?** Reasoning RL works where outcomes can be verified. Whether rubric-based and model-judged rewards extend the same gains to open-ended research, writing and judgment, without reward hacking, is unresolved.
- **What will replace scarce human data?** Synthetic data, self-play and environment interaction are filling the gap; the long-run limits are unknown.
- **Will attention survive intact?** Hybrids keep a minority of full-attention layers. Whether that minority can shrink further, or whether new sequence layers fully replace attention, is an active question.
- **Reliability on long tasks.** Agents still fail in ways people would not, and reports of models misstating progress or skipping obstacles (OpenAI noted such behaviour in its GPT-6.2 alignment testing) show that capability gains have outpaced trustworthiness on long autonomous tasks.
- **Faithful oversight.** As models reason in long hidden traces and act autonomously, monitoring whether their reasoning is faithful (Chapter 10) and whether they pursue intended goals (Chapter 14) becomes central. The companion safety and governance book takes this up.

### 16.4 How to stay current

The frontier changes monthly, so build a routine: read technical reports and model cards when released (open-weight reports, such as DeepSeek’s and Qwen’s, give the most architectural detail); follow arXiv’s cs.CL and cs.LG listings; track independent evaluations (Epoch AI, METR, LMArena, Artificial Analysis) rather than vendor tables alone; and reproduce key results on small models yourself. Treat any number in this chapter as a starting point to check, not a fact to cite.

### Key takeaways

The late-2026 frontier is defined by RL-trained reasoning and agentic skill, million-token contexts made affordable by new attention designs, trillion-parameter sparse models, and capability levels high enough that labs gate their strongest models in dangerous domains. The principles in Chapters 1 to 15 explain every one of these developments.

## Appendix A. Key equations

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

## Appendix B. Glossary

| Term | Meaning |
| --- | --- |
| Active parameters | Parameters used for one token in a mixture-of-experts model |
| Attention sink | Early tokens that absorb large attention weight regardless of content |
| BPE | Byte-pair encoding: a tokenizer built by merging frequent symbol pairs |
| Chain of thought | Intermediate reasoning written out before the final answer |
| Context window | Maximum number of tokens a model can attend to at once |
| Decode | Generating output tokens one at a time; bandwidth-bound |
| Distillation | Training a model on another model’s outputs |
| DPO | Direct preference optimization: preference learning without a reward model |
| GQA / MLA | Grouped-query and multi-head latent attention: ways to shrink the KV cache |
| GRPO | Group relative policy optimization: RL using group-normalized rewards |
| Hallucination | Fluent but false or unsupported output |
| Hybrid model | A model mixing full-attention layers with linear-time sequence layers |
| In-context learning | Performing a task from examples in the prompt, without weight updates |
| KV cache | Stored keys and values of past tokens used during generation |
| Mid-training (annealing) | Late pretraining phase with a high-quality data mix and decaying learning rate |
| Mixture of experts | Layers in which a router sends each token to a few of many expert networks |
| MFU | Model FLOPs utilization: useful FLOPs as a share of hardware peak |
| Perplexity | exp of the average per-token loss |
| Prefill | Processing the prompt in one parallel pass; compute-bound |
| Prompt injection | Instructions hidden in data that hijack a model’s behaviour |
| Quantization | Storing weights or activations in fewer bits |
| Residual stream | The per-token vector that every layer reads from and adds to |
| RLHF / RLVR | Reinforcement learning from human feedback / with verifiable rewards |
| RoPE | Rotary position embedding |
| Sparse autoencoder | A model that decomposes activations into sparse, interpretable features |
| Speculative decoding | Drafting several tokens cheaply and verifying them in one target pass |
| Superposition | Representing more features than dimensions using near-orthogonal directions |
| Test-time compute | Computation spent at inference, such as longer reasoning or more samples |

## Appendix C. Core reading list

A specialist who reads these fifteen papers in order will have the primary sources behind most of this book.

1. [Vaswani et al. (2017), Attention Is All You Need](https://arxiv.org/abs/1706.03762)
2. [Sennrich et al. (2015), Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909)
3. [Su et al. (2021), RoFormer: Enhanced Transformer with Rotary Position Embedding](https://arxiv.org/abs/2104.09864)
4. [Brown et al. (2020), Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165)
5. [Kaplan et al. (2020), Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361)
6. [Hoffmann et al. (2022), Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556)
7. [Dao et al. (2022), FlashAttention](https://arxiv.org/abs/2205.14135)
8. [Ouyang et al. (2022), Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155)
9. [Rafailov et al. (2023), Direct Preference Optimization](https://arxiv.org/abs/2305.18290)
10. [Wei et al. (2022), Chain-of-Thought Prompting Elicits Reasoning](https://arxiv.org/abs/2201.11903)
11. [DeepSeek-AI (2024), DeepSeek-V3 Technical Report](https://arxiv.org/abs/2412.19437)
12. [DeepSeek-AI (2025), DeepSeek-R1](https://arxiv.org/abs/2501.12948)
13. [Gu and Dao (2023), Mamba](https://arxiv.org/abs/2312.00752)
14. [Leviathan et al. (2022), Fast Inference from Transformers via Speculative Decoding](https://arxiv.org/abs/2211.17192)
15. [Elhage et al. (2022), Toy Models of Superposition](https://arxiv.org/abs/2209.10652)

## About the sources

In December 2026, arXiv identifiers for the more recent and less widely cited papers were checked against an index of paper metadata, and one incorrect identifier was corrected; the classic papers are cited by their well-established identifiers. Model facts from late 2026 rest on company announcements, model cards and news coverage, as linked in Chapter 16; benchmark figures quoted by vendors were not independently verified.
