# Chapter 8. Scaling laws


Pretraining loss falls as a smooth, predictable power law in model size, data and compute across many orders of magnitude. This regularity lets a lab fit curves on small runs, choose the size and token budget of a large run before spending on it, and forecast its loss within a few percent.

## 8.1 Kaplan et al. (2020)

[Kaplan et al.](https://arxiv.org/abs/2001.08361) trained hundreds of transformers and found that test loss follows separate power laws when only one resource limits it:

$$
L(N) \approx \left(\frac{N_c}{N}\right)^{\alpha_N}, \qquad L(D) \approx \left(\frac{D_c}{D}\right)^{\alpha_D}, \qquad L(C) \approx \left(\frac{C_c}{C}\right)^{\alpha_C}
$$


with small exponents (roughly 0.05 to 0.1). Architecture details such as depth versus width mattered little at fixed parameter count. Their analysis implied that, as compute grows, most of it should go into bigger models trained on relatively few tokens, which guided GPT-3’s design (175 billion parameters, 300 billion tokens).

## 8.2 Chinchilla: compute-optimal training

[Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) revisited the question with learning-rate schedules matched to each run’s length (a flaw in the earlier setup) and fitted a joint form:

$$
L(N, D) = E + \frac{A}{N^{\alpha}} + \frac{B}{D^{\beta}}
$$


E is the irreducible loss (the entropy of natural text), and the other terms are the penalties for a finite model and finite data. Their fit gave E ≈ 1.69, A ≈ 406.4, B ≈ 410.7, α ≈ 0.34 and β ≈ 0.28. Minimizing L subject to C = 6ND gives the compute-optimal split, and all three of their methods agreed that N and D should grow in roughly equal proportion, about **20 training tokens per parameter**. Chinchilla (70 billion parameters, 1.4 trillion tokens) beat the four-times-larger Gopher on the same compute. A later replication by [Besiroglu et al. (2024)](https://arxiv.org/abs/2404.10102) found errors in the original parametric fit; the corrected fit agrees with the roughly 20-to-1 ratio.

**Worked example.** A team has C = 10²⁴ FLOPs. With D = 20N and C = 6ND, C = 120N², so N = √(10²⁴ / 120) ≈ 9.1 × 10¹⁰. The compute-optimal model has about 91 billion parameters trained on about 1.8 trillion tokens.

## 8.3 Beyond compute-optimal: training for inference

Chinchilla optimizes training compute only. A model that will serve billions of requests is cheaper overall if it is smaller and trained much longer, because inference cost scales with parameters ([Sardana et al., 2023](https://arxiv.org/abs/2401.00448)). Modern small models are therefore trained far past the 20-to-1 ratio: Llama 3 8B saw over 15 trillion tokens, nearly 2,000 tokens per parameter, and was still improving. Loss keeps falling with more data; it just falls more slowly per FLOP than it would for a larger model.

## 8.4 What scales predictably and what does not

- **Loss on held-out text** is highly predictable from small runs.
- **Downstream benchmarks** are less predictable. Some appear to jump abruptly at a certain scale; [Wei et al. (2022)](https://arxiv.org/abs/2206.07682) called these emergent abilities. [Schaeffer et al. (2023)](https://arxiv.org/abs/2304.15004) showed many such jumps are artifacts of all-or-nothing metrics such as exact match: with a continuous metric, the same capability improves smoothly. Practical forecasting fits benchmark accuracy as a function of loss, then loss as a function of compute.
- **Data quality shifts the curve.** Better data lowers the line rather than changing its slope much, which is why curation (Chapter 6) acts like a compute multiplier.
- **Data limits bend the curve.** With repeated data, returns diminish after a few epochs ([Muennighoff et al., 2023](https://arxiv.org/abs/2305.16264)).
- **MoE models** follow their own laws in total and active parameters; at fixed active compute, more experts lower the loss with diminishing returns ([Clark et al., 2022](https://arxiv.org/abs/2202.01169)).

## 8.5 New scaling axes

Since 2024, two further axes have been documented:

1. **Reinforcement-learning compute.** Performance on verifiable tasks such as competition mathematics improves steadily with the amount of RL training (Chapter 9).
2. **Test-time compute.** Letting a model generate longer reasoning or sample many answers improves accuracy roughly log-linearly in the number of thinking tokens over a wide range ([Snell et al., 2024](https://arxiv.org/abs/2408.03314); Chapter 10).

The overall picture in late 2026 is that capability is bought with compute spent in three places: pretraining, post-training reinforcement learning, and inference. Labs balance all three against cost.

## 8.6 Using scaling laws in practice

1. Fix the architecture, data mixture and tokenizer.
2. Train a ladder of small models (for example 10 million to 1 billion parameters) at several token budgets, with correctly matched schedules.
3. Fit L(N, D) and check the fit’s error on held-out larger runs.
4. Choose N and D for the target compute, adjusted for expected inference volume.
5. Fit downstream metrics against loss to forecast benchmark results.
6. During the large run, compare the loss curve to the prediction; a deviation is an early sign of a bug or instability.

## Key takeaways

Loss is a power law in parameters, data and compute; at fixed training compute, parameters and tokens should grow together at about 20 tokens per parameter, but models meant for heavy use are deliberately trained far longer. Benchmarks scale less predictably than loss, apparent emergence is often a metric artifact, and reinforcement learning and inference-time computation are now scaling axes of their own.
