# Chapter 5. Interpretability


Interpretability tries to explain what a model computes and why, so that we can check its reasoning instead of trusting its outputs. The field has made real progress in finding human-understandable features inside large models, but it cannot yet give a complete account of any frontier model’s behaviour.

## 5.1 Three families of methods

| Family | Question it answers | Typical tools | Main weakness |
| --- | --- | --- | --- |
| Attribution | Which inputs mattered for this output? | Saliency maps, Integrated Gradients, SHAP, LIME | Can look plausible while being unfaithful to the model |
| Probing and representation methods | Is a concept encoded in the activations, and can we steer it? | Linear probes, contrast-consistent search, steering vectors | Finding information is not proof the model uses it |
| Mechanistic interpretability | What algorithm do the weights implement? | Circuit analysis, sparse autoencoders, attribution graphs | Labour-intensive and hard to scale to whole models |

## 5.2 Attribution

Attribution methods score how much each input feature contributed to a prediction. Gradient saliency ([Simonyan et al., arXiv:1312.6034](https://arxiv.org/abs/1312.6034)) and Integrated Gradients ([Sundararajan et al., arXiv:1703.01365](https://arxiv.org/abs/1703.01365)) use gradients; LIME ([Ribeiro et al., arXiv:1602.04938](https://arxiv.org/abs/1602.04938)) and SHAP ([Lundberg and Lee, arXiv:1705.07874](https://arxiv.org/abs/1705.07874)) fit local surrogate models or game-theoretic contributions. They are common in regulated settings such as credit scoring because they produce per-decision explanations.

Use them with care. Adebayo et al.’s *Sanity Checks for Saliency Maps* showed that some popular methods produce nearly the same map even when the model’s weights are randomized, so the map reflects the input more than the model ([arXiv:1810.03292](https://arxiv.org/abs/1810.03292)).

## 5.3 Probing and representation engineering

A probe is a small classifier trained on a model’s internal activations to test whether a property is linearly decodable ([Alain and Bengio, arXiv:1610.01644](https://arxiv.org/abs/1610.01644)). Belinkov’s review covers its pitfalls, chief among them that a decodable property may not be one the model actually uses ([arXiv:2102.12452](https://arxiv.org/abs/2102.12452)). Hewitt and Liang proposed control tasks to check that a probe is not simply learning the task itself ([arXiv:1909.03368](https://arxiv.org/abs/1909.03368)).

Safety-relevant probing work includes:

- **Latent knowledge.** Burns et al. found a direction in activations that tracks truth without labels, using contrast-consistent search ([arXiv:2212.03827](https://arxiv.org/abs/2212.03827)). Marks and Tegmark found linear structure for true and false statements ([arXiv:2310.06824](https://arxiv.org/abs/2310.06824)).
- **Steering.** Adding a vector to the activations can change behaviour, for example making outputs more or less honest ([Zou et al., Representation Engineering, arXiv:2310.01405](https://arxiv.org/abs/2310.01405); [Turner et al., arXiv:2308.10248](https://arxiv.org/abs/2308.10248)).
- **Refusal.** Arditi et al. showed that refusal in several chat models is mediated by a single direction; removing it disables refusals ([arXiv:2406.11717](https://arxiv.org/abs/2406.11717)). This is useful for understanding safety training, and a reminder that open weights make such safeguards easy to strip.

## 5.4 Mechanistic interpretability

Mechanistic interpretability reverse-engineers networks into understandable components. Key milestones:

1. **Circuits.** Olah et al.’s *Zoom In* argued that networks are made of meaningful features connected by circuits ([Distill, 2020](https://distill.pub/2020/circuits/zoom-in/)). Elhage et al. built a mathematical framework for transformer circuits ([2021](https://transformer-circuits.pub/2021/framework/index.html)), and Olsson et al. linked induction heads to in-context learning ([arXiv:2209.11895](https://arxiv.org/abs/2209.11895)).
2. **Circuit discovery.** Wang et al. traced the circuit GPT-2 small uses to identify indirect objects ([arXiv:2211.00593](https://arxiv.org/abs/2211.00593)). Conmy et al. automated parts of this search ([arXiv:2304.14997](https://arxiv.org/abs/2304.14997)). Meng et al.’s causal tracing located factual associations in mid-layer MLPs ([arXiv:2202.05262](https://arxiv.org/abs/2202.05262)).
3. **Superposition.** Elhage et al.’s *Toy Models of Superposition* showed that networks represent more features than they have neurons by packing them into overlapping directions, which explains why single neurons are often polysemantic ([arXiv:2209.10652](https://arxiv.org/abs/2209.10652)).
4. **Sparse autoencoders (SAEs).** SAEs decompose activations into a larger set of sparsely active, more interpretable features ([Bricken et al., 2023](https://transformer-circuits.pub/2023/monosemantic-features/index.html); [Cunningham et al., arXiv:2309.08600](https://arxiv.org/abs/2309.08600)). Templeton et al. scaled this to a production model and found features for concepts such as deception, bias and dangerous content ([2024](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html)). Gao et al. studied SAE scaling laws ([arXiv:2406.04093](https://arxiv.org/abs/2406.04093)), and Google DeepMind released Gemma Scope, open SAEs for its Gemma 2 models ([arXiv:2408.05147](https://arxiv.org/abs/2408.05147)).
5. **Attribution graphs.** In 2025 Anthropic researchers used replacement models built from transcoders to trace how features interact on specific prompts, for example multi-step reasoning and planning ahead when writing rhyming poetry ([Lindsey et al., On the Biology of a Large Language Model](https://transformer-circuits.pub/2025/attribution-graphs/biology.html)).

## 5.5 Limits and open problems

Sharkey et al.’s *Open Problems in Mechanistic Interpretability*, written by researchers across many labs, is the best current map of the field ([arXiv:2501.16496](https://arxiv.org/abs/2501.16496)). Its main concerns:

- **Coverage.** Current methods explain only a fraction of a model’s computation, and SAE reconstructions lose some of the model’s performance.
- **Validation.** It is hard to confirm that an explanation is faithful rather than a convincing story.
- **Scale.** Manual circuit analysis does not scale to trillion-parameter models.
- **Usefulness.** Interpretability has not yet consistently beaten simpler baselines, such as probes or black-box tests, on practical safety tasks.

Models’ own explanations are no substitute. Turpin et al. showed that chain-of-thought explanations can omit the real reason for an answer, such as a bias planted in the prompt ([arXiv:2305.04388](https://arxiv.org/abs/2305.04388)).

## 5.6 Practical guidance

- For regulated per-decision explanations, use established attribution methods, but run sanity checks before trusting them.
- For safety monitoring, linear probes on activations are a cheap, strong baseline worth trying before heavier methods.
- Treat any interpretability claim as a hypothesis, and test it with causal interventions such as ablation or patching.
