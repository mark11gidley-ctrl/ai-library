# Chapter 14. Interpretability basics


Interpretability asks what computation a trained model actually performs. Mechanistic interpretability tries to reverse-engineer it into human-understandable features and circuits. The field has moved from studying single neurons in toy models to tracing multi-step reasoning inside production models, but most of a frontier model’s computation is still unexplained.

## 14.1 The residual stream view

[Elhage et al. (2021), “A Mathematical Framework for Transformer Circuits”](https://transformer-circuits.pub/2021/framework/index.html) recast the transformer as a residual stream that every component reads from and writes to additively. Each attention head and MLP is a small program that reads a subspace, computes, and adds its result back. Because everything is a sum, the final logits can be decomposed into contributions from each component, and paths through the network can be analysed separately.

A simple consequence is the **logit lens** (introduced by the pseudonymous researcher nostalgebraist in 2020): apply the final norm and unembedding to the residual stream at an intermediate layer and read off what the model “currently predicts”. Predictions typically sharpen layer by layer toward the final answer.

## 14.2 Probing and the linear representation hypothesis

A **probe** is a simple classifier (often linear) trained to read a property, such as part of speech, truth value or a board position, from hidden activations. Successful linear probes for many concepts support the **linear representation hypothesis**: concepts are encoded as directions in activation space ([Park et al., 2023](https://arxiv.org/abs/2311.03658)). A probe shows information is present, not that the model uses it; causal interventions are needed for that.

## 14.3 Circuits: induction heads

The best-understood circuit is the **induction head** ([Olsson et al., 2022](https://arxiv.org/abs/2209.11895)). Given a sequence containing “… A B … A”, it predicts B. Two heads cooperate across layers:

1. A previous-token head copies into each position information about the token before it, so the position holding B now “knows” it follows A.
2. An induction head at the second A searches for positions whose previous token was A, attends to B, and copies B into the prediction.

Induction heads appear abruptly during training, at the same moment in-context learning ability jumps, which suggests they are a core mechanism of in-context learning.

## 14.4 Superposition and sparse features

Individual neurons are usually **polysemantic**: one neuron fires for unrelated concepts. [Elhage et al. (2022), “Toy Models of Superposition”](https://arxiv.org/abs/2209.10652) explained why: a model can represent more features than it has dimensions by storing them as nearly orthogonal directions, as long as each feature is rarely active. The price is interference, and the result is that neurons are the wrong unit of analysis.

**Sparse autoencoders** (SAEs) recover the features. An SAE maps an activation vector x to a much wider, sparse code f and reconstructs x from it:

$$
f = \mathrm{ReLU}(W_e x + b_e), \qquad \hat{x} = W_d f + b_d, \qquad \mathcal{L} = \lVert x - \hat{x} \rVert_2^2 + \lambda \lVert f \rVert_1
$$


The L1 penalty forces each activation to be explained by a few active features. [Bricken et al. (2023)](https://transformer-circuits.pub/2023/monosemantic-features/index.html) and [Cunningham et al. (2023)](https://arxiv.org/abs/2309.08600) showed SAE features are far more interpretable than neurons. [Templeton et al. (2024)](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html) scaled SAEs to a production model (Claude 3 Sonnet) and found millions of features, including abstract, multilingual and multimodal ones (for example, a feature for the Golden Gate Bridge that responds to text and images and, when amplified, makes the model steer every conversation toward the bridge).

## 14.5 Tracing computation

Features alone do not show how they combine. Anthropic’s 2025 circuit-tracing work ([Ameisen et al.](https://transformer-circuits.pub/2025/attribution-graphs/methods.html); [Lindsey et al.](https://transformer-circuits.pub/2025/attribution-graphs/biology.html)) replaced MLPs with interpretable transcoders and built **attribution graphs** showing which features cause which, for individual prompts. Case studies found genuine multi-step reasoning (retrieving an intermediate fact, then using it), planning ahead of rhyming words in poetry, shared language-independent concept features, and cases where a model’s stated arithmetic method differs from the one its internals actually use, which bears directly on chain-of-thought faithfulness (Chapter 10).

## 14.6 Causal methods

- **Activation patching.** Run a clean and a corrupted prompt, copy one component’s activation from the clean run into the corrupted run, and measure how much of the correct behaviour returns. This localizes where information is processed; [ROME (Meng et al., 2022)](https://arxiv.org/abs/2202.05262) used it to locate factual associations in middle-layer MLPs and then edit them.
- **Steering.** Adding a direction to the residual stream changes behaviour in predictable ways ([Turner et al., 2023](https://arxiv.org/abs/2308.10248); [Zou et al., 2023, representation engineering](https://arxiv.org/abs/2310.01405)), for instance making outputs more honest or changing their sentiment.

## 14.7 Limits

SAEs do not reconstruct activations perfectly, and the unexplained error can carry important computation. Features depend on SAE size and training choices. Attribution graphs explain one prompt at a time and cover only part of the computation even then. Interpretability results are hypotheses that need causal tests, and simple baselines such as linear probes sometimes match SAE-based methods on practical tasks. Still, interpretability is increasingly used in practice, for auditing models for hidden objectives and for investigating unexpected behaviour.

## Key takeaways

A transformer is a sum of components writing to a shared residual stream. Concepts are mostly linear directions, stored in superposition, which sparse autoencoders can partly disentangle; circuits such as induction heads and attribution graphs show how features combine. The tools are real and improving, but they explain only a fraction of what large models do.
