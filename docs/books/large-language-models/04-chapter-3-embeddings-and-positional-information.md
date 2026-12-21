# Chapter 3. Embeddings and positional information


The first layer of a language model turns token ids into vectors, and something must tell the model where each token sits, because attention on its own treats its input as an unordered set. Modern models handle position almost universally with rotary embeddings (RoPE), which encode relative distance directly into the attention scores.

## 3.1 Token embeddings

The embedding matrix E has one row of width d per vocabulary entry. Looking up token id i selects row E\_i; mathematically this is multiplying a one-hot vector by E. At the output, an unembedding matrix W\_U of shape d × V maps the final hidden vector to V logits, and a softmax turns logits into next-token probabilities:

$$
p_\theta(x_{t+1} = v \mid x_{\le t}) = \frac{\exp(h_t W_U[:, v])}{\sum_{u=1}^{V} \exp(h_t W_U[:, u])}
$$


Many models **tie** the two matrices (W\_U = Eᵀ), which saves V × d parameters, a meaningful share in small models (a 128,000-token vocabulary at d = 2,048 is 262 million parameters per matrix). Large models usually untie them. Embeddings are learned end to end; nothing about them is fixed in advance.

## 3.2 Why position must be injected

Self-attention computes a weighted sum over positions with weights that depend only on content. Permute the input tokens and the outputs permute identically. Without positional information, “dog bites man” and “man bites dog” would look the same. (A causal mask, which stops each token seeing later ones, does leak some positional signal, and some models train without explicit positions, but every frontier model adds them.)

## 3.3 Absolute positional encodings

The original transformer added a fixed sinusoidal vector to each token embedding:

$$
PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d}}\right), \qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d}}\right)
$$


Each pair of dimensions oscillates at a different frequency, from fast (local position) to very slow (coarse position). GPT-2 and BERT instead learned a separate embedding per position. Both approaches generalize poorly past the longest length seen in training, and both make the model infer relative distance indirectly.

## 3.4 Rotary position embedding (RoPE)

[RoPE (Su et al., 2021)](https://arxiv.org/abs/2104.09864) applies position to the query and key vectors inside attention rather than to the input. Split a query or key vector into d/2 pairs of coordinates. Treat each pair as a point in a plane and rotate it by an angle proportional to the token’s position m:

$$
\begin{pmatrix} q'_{2i} \\ q'_{2i+1} \end{pmatrix} = \begin{pmatrix} \cos m\theta_i & -\sin m\theta_i \\ \sin m\theta_i & \cos m\theta_i \end{pmatrix} \begin{pmatrix} q_{2i} \\ q_{2i+1} \end{pmatrix}, \qquad \theta_i = b^{-2i/d}
$$


The base b is 10,000 in the original paper; long-context models raise it to 500,000 or more. Because rotations compose, the dot product between a query rotated by position m and a key rotated by position n depends only on their offset:

$$
\langle R_m q,\; R_n k \rangle = \langle q,\; R_{n-m}\, k \rangle
$$


So the attention score depends on content and on relative distance n − m, never on absolute position. RoPE adds no parameters, works with any sequence length, and keeps the residual stream free of positional vectors.

**Worked example.** Take a 2-dimensional query q = (1, 0) at position m = 3 and a key k = (1, 0) at position n = 5, with θ = 0.5 radians. The query rotates by 1.5 rad to (cos 1.5, sin 1.5) ≈ (0.071, 0.997); the key rotates by 2.5 rad to (−0.801, 0.598). Their dot product is 0.071 × (−0.801) + 0.997 × 0.598 ≈ 0.54, which equals cos(2.5 − 1.5) = cos 1.0 ≈ 0.54. Shift both tokens by any amount and the score is unchanged: only the gap of 2 positions matters.

Low-index pairs rotate quickly and resolve fine local order; high-index pairs rotate slowly and carry long-range position. A side effect is a gentle decay of attention with distance for unrelated content.

## 3.5 ALiBi and relative biases

[ALiBi (Press et al., 2021)](https://arxiv.org/abs/2108.12409) adds no positional vectors at all. It subtracts a penalty proportional to distance from each attention score, with a different slope per head, so some heads look locally and others globally. ALiBi extrapolates to longer sequences than it was trained on better than sinusoidal encodings, though RoPE with the extension methods below became the dominant choice.

## 3.6 Extending context length

A model trained at 8,000 tokens sees unfamiliar rotation angles at 100,000 tokens and degrades. Three families of fixes let a pretrained model be extended cheaply, usually with a short continued-training phase on long documents:

| Method | Idea |
| --- | --- |
| [Position interpolation (Chen et al., 2023)](https://arxiv.org/abs/2306.15595) | Scale positions down so a longer sequence maps into the trained range of angles |
| Base (θ) scaling, also called NTK-aware scaling | Raise the RoPE base so slow frequencies stretch while fast, local frequencies barely change |
| [YaRN (Peng et al., 2023)](https://arxiv.org/abs/2309.00071) | Interpolate each frequency band differently and rescale attention temperature; extends context with a small fraction of the original training tokens |

Some recent models also mix RoPE layers with layers that use no positional encoding at all (sometimes written NoPE), which appears to help retrieval over very long inputs. Chapter 5 covers the architectural side of long context.

## Key takeaways

Embeddings turn ids into learned vectors, and unembeddings turn the final vector back into a distribution over the vocabulary. Position is now mostly handled by RoPE, which makes attention scores depend on relative distance; context extension works by adjusting how RoPE’s frequencies map onto longer sequences.
