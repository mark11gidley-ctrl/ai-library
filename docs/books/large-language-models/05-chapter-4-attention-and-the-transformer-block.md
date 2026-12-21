# Chapter 4. Attention and the transformer block


A decoder-only transformer is a stack of identical blocks, each reading from and writing to a shared vector per token called the residual stream. Each block has two sublayers: attention, which moves information between positions, and a feed-forward network (MLP), which transforms information within each position.

## 4.1 Scaled dot-product attention

For a sequence of T token vectors stacked into X (shape T × d), attention projects three views of each token: queries Q = XW\_Q, keys K = XW\_K and values V = XW\_V. A query asks “what am I looking for”, a key advertises “what I contain”, and a value is “what I hand over if selected”.

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M\right) V
$$


QKᵀ is a T × T matrix of similarity scores. Dividing by √d\_k keeps the scores’ variance near 1 regardless of width; without it, large dot products push softmax into a near one-hot regime with vanishing gradients. M is the **causal mask**: 0 where position j ≤ i and −∞ where j > i, so no token can see the future. The softmax turns each row into weights that sum to 1, and each output row is a weighted average of value vectors.

**Worked example.** Three tokens, d\_k = 2. The third token’s query is q = (1, 1). The keys are k₁ = (1, 0), k₂ = (0, 1), k₃ = (1, 1); the values are v₁ = (1, 0), v₂ = (0, 1), v₃ = (1, 1).

1. Raw scores q·k: 1, 1, 2.
2. Scaled by 1/√2: 0.707, 0.707, 1.414.
3. Softmax: exp gives 2.03, 2.03, 4.11, summing to 8.17, so the weights are 0.248, 0.248, 0.503.
4. Output: 0.248 v₁ + 0.248 v₂ + 0.503 v₃ = (0.751, 0.751).

The token attends most to the key that best matches its query, but blends in the others. For the first token, the mask leaves only itself, so its weight on itself is 1.

## 4.2 Multi-head attention

One attention pattern per layer is limiting: a token may need to look at its syntactic head, a matching bracket and a name mentioned earlier, all at once. Multi-head attention runs h attentions in parallel, each on its own d\_h = d/h dimensional projections, then concatenates the results and mixes them with an output matrix W\_O:

$$
\mathrm{MHA}(X) = \mathrm{Concat}(\mathrm{head}_1, \dots, \mathrm{head}_h)\, W_O, \qquad \mathrm{head}_i = \mathrm{Attention}(XW_Q^{(i)}, XW_K^{(i)}, XW_V^{(i)})
$$


The total cost is about the same as one full-width head. Interpretability work (Chapter 14) finds heads specializing in previous-token lookup, copying, and pattern completion.

## 4.3 The feed-forward network

The MLP applies the same two- or three-matrix network to every position independently. The original design was W₂ · ReLU(W₁x) with a hidden width of 4d. Most current models use a gated variant, SwiGLU, from [Shazeer (2020)](https://arxiv.org/abs/2002.05202):

$$
\mathrm{FFN}_{\mathrm{SwiGLU}}(x) = \big(\mathrm{SiLU}(xW_1) \odot xW_3\big)\, W_2
$$


Here ⊙ is elementwise multiplication and SiLU(z) = z · σ(z). With three matrices, the hidden width is usually set near (8/3)d so the parameter count matches the classic 4d design. The MLPs hold roughly two-thirds of a dense model’s parameters and are where much factual knowledge appears to be stored.

## 4.4 Residual connections and normalization

Each sublayer adds its output to its input instead of replacing it. Modern models use the **pre-norm** arrangement analysed by [Xiong et al. (2020)](https://arxiv.org/abs/2002.04745), which normalizes the input to each sublayer and leaves the residual path untouched:

$$
h' = h + \mathrm{Attn}(\mathrm{Norm}(h)), \qquad h'' = h' + \mathrm{FFN}(\mathrm{Norm}(h'))
$$


The untouched residual path gives gradients a direct route from the loss to the first layer, which makes deep stacks trainable without careful warm-up. The original post-norm design (normalize after adding) reaches slightly better quality when it trains but is less stable. For normalization, [RMSNorm (Zhang and Sennrich, 2019)](https://arxiv.org/abs/1910.07467) has largely replaced [LayerNorm (Ba et al., 2016)](https://arxiv.org/abs/1607.06450): it rescales by the root mean square and skips mean subtraction, which is cheaper and works as well.

$$
\mathrm{RMSNorm}(x) = \frac{x}{\sqrt{\tfrac{1}{d}\sum_i x_i^2 + \epsilon}} \odot g
$$


A final norm is applied after the last block, before the unembedding.

## 4.5 The whole forward pass

1. Tokenize the text into ids x₁ … x\_T.
2. Look up embeddings to form the residual stream h⁰ (T × d).
3. For each of L blocks: apply attention (with RoPE on queries and keys and a causal mask), add; apply the MLP, add.
4. Apply the final norm and the unembedding to get T × V logits.
5. During training, compute cross-entropy against the next token at every position at once. During generation, sample from the last position’s distribution, append the token and repeat.

Step 5 is why training is parallel and generation is sequential: a sequence of T tokens yields T training examples in one pass, but each generated token depends on the previous one.

<figure markdown="span">
  ![Pre-norm decoder block repeated L times: RMSNorm, multi-head attention and a SwiGLU feed-forward network each add their output to the residual stream.](../../assets/diagrams/pre-norm-decoder-block.png){ loading=lazy }
  <figcaption>Diagram: Each block adds attention and MLP outputs to the residual stream (pre-norm decoder block · repeated L times)</figcaption>
</figure>

The residual stream runs straight from the embedding to the output; each block only adds to it, which is what keeps deep stacks trainable.

## 4.6 Counting parameters and compute

For a dense model with width d, L layers and a 4d (or equivalent SwiGLU) MLP, each layer has about 4d² attention parameters (Q, K, V, O) and 8d² MLP parameters, so the non-embedding count is roughly N ≈ 12Ld². A forward pass costs about 2N floating-point operations per token (one multiply and one add per weight), plus an attention term that grows with context length; a backward pass costs about twice the forward. This gives the rule of thumb used throughout the scaling literature: training compute C ≈ 6ND.

As a check: a model with d = 4,096 and L = 32 has 12 × 32 × 4,096² ≈ 6.4 billion non-embedding parameters, close to the 7-billion-parameter class once embeddings are added. Training it on 2 trillion tokens costs about 6 × 6.4×10⁹ × 2×10¹² ≈ 7.7×10²² FLOPs.

## 4.7 The cost of attention

Attention’s score matrix is T × T per head, so compute grows as O(T²d) and naive memory as O(T²). At short contexts the MLPs dominate; past a few tens of thousands of tokens, attention does. [FlashAttention (Dao et al., 2022)](https://arxiv.org/abs/2205.14135) and [FlashAttention-2 (Dao, 2023)](https://arxiv.org/abs/2307.08691) compute exact attention in tiles that stay in fast on-chip memory and never write the full T × T matrix out, cutting memory to O(T) and making long-context training practical. The FLOPs remain quadratic; Chapter 5 covers designs that change that.

## Key takeaways

Attention routes information between tokens by content-based weighted averaging; the MLP transforms each token’s vector; residual connections and pre-norm make deep stacks trainable. Parameter count, compute per token and the 6ND training estimate all follow directly from the block’s shape.
