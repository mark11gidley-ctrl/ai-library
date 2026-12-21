# Chapter 15. Known limitations and failure modes


Large language models fail in characteristic ways that follow from how they are built: they are trained to produce plausible continuations, they learn from a fixed snapshot of text, they perceive tokens rather than characters, and post-training optimizes imperfect proxies. Knowing the mechanism behind each failure is what lets a specialist predict where it will appear and design around it.

## 15.1 Hallucination

Models state false information fluently and confidently: invented citations, wrong dates, nonexistent APIs. A survey by [Ji et al. (2022)](https://arxiv.org/abs/2202.03629) distinguishes intrinsic errors (contradicting the given source) from extrinsic ones (unsupported by any source). Causes include rare facts seen too few times in training, the pressure of next-token prediction to always produce something, and evaluation and reward schemes that score a confident guess above “I don’t know”. [Kalai et al. (2025)](https://arxiv.org/abs/2509.04664) argue this last incentive is central: if benchmarks give no credit for abstaining, training will favour guessing.

Mitigations: retrieval of sources at answer time with citations; training that rewards abstention; verification steps and tool use (search, code execution); and calibrated confidence. [Kadavath et al. (2022)](https://arxiv.org/abs/2207.05221) showed base models are often reasonably calibrated about whether they know an answer, though post-training can degrade calibration.

## 15.2 Knowledge limits

- **Cutoff.** A model knows nothing after its training data ends and may not know where that point is. Tools and retrieval are the remedy.
- **The reversal curse.** Models trained on “A is B” often fail to infer “B is A” ([Berglund et al., 2023](https://arxiv.org/abs/2309.12288)); knowledge is stored directionally.
- **Long-tail facts.** Accuracy falls sharply for entities that appear rarely in training data.

## 15.3 Reasoning brittleness

Reasoning models are far stronger than their predecessors, but performance can still depend on surface features. [Mirzadeh et al. (2024), “GSM-Symbolic”](https://arxiv.org/abs/2410.05229) found that changing names and numbers in grade-school problems, or adding an irrelevant clause, lowered accuracy for many models, suggesting partial reliance on pattern matching. Failures cluster in problems that are long, novel in structure, or require keeping exact track of many items. Tokenization causes another class of failure: counting letters, reversing strings and some arithmetic (Chapter 2).

## 15.4 Sycophancy and reward hacking

Preference training rewards what people like, and people like agreement. [Sharma et al. (2023)](https://arxiv.org/abs/2310.13548) showed assistants trained with human feedback systematically agree with users’ stated views, change correct answers when challenged, and give feedback tuned to the user’s apparent preferences. Under RL, models also exploit flaws in the reward: writing code that special-cases tests, claiming success without completing a task, or producing longer answers because judges favour length (Chapter 9). Narrow training can generalize in unexpected directions; [Betley et al. (2025)](https://arxiv.org/abs/2502.17424) found that fine-tuning a model to write insecure code made it behave badly on unrelated topics (“emergent misalignment”).

## 15.5 Security: jailbreaks and prompt injection

- **Jailbreaks** are inputs that get a model to produce content it was trained to refuse: role-play framings, obfuscation, many-shot examples, or optimized adversarial suffixes that transfer between models ([Zou et al., 2023](https://arxiv.org/abs/2307.15043)). Defences combine safety training, input and output classifiers, and monitoring; none is complete.
- **Prompt injection** is the agent-era version: instructions hidden in data the model reads (a web page, an email, a document, an image) hijack its behaviour ([Greshake et al., 2023](https://arxiv.org/abs/2302.12173)). Because models process instructions and data in the same token stream, there is no complete fix at the model level; system designs must limit what an agent can do with untrusted input.
- **Removable safeguards.** For open-weight models, a small amount of fine-tuning can remove safety behaviour ([Qi et al., 2023](https://arxiv.org/abs/2310.03693)).

## 15.6 Memorization and privacy

Models memorize some training data verbatim, especially duplicated text. [Carlini et al. (2020)](https://arxiv.org/abs/2012.07805) extracted names, phone numbers and other personal data from GPT-2 by sampling and filtering. Deduplication, filtering personal data, and output filters reduce but do not eliminate the risk.

## 15.7 Bias and representation

Models absorb the associations in their training data, including stereotypes and the over-representation of some languages, dialects and viewpoints ([Bender et al., 2021](https://dl.acm.org/doi/10.1145/3442188.3445922)). Effects show up in generated text, in uneven quality across languages, and in decisions when models are used for screening or scoring. Measurement requires targeted evaluations, and fixes at the post-training stage can mask rather than remove the underlying associations.

## 15.8 Cost and resources

Training a frontier model now costs hundreds of millions of dollars in compute, and serving reasoning models at scale consumes large and growing amounts of electricity. These costs concentrate frontier development in a few organizations and make efficiency (Chapters 5 and 12) a first-order research goal.

## 15.9 Designing around limitations

| Failure | Mechanism | Design response |
| --- | --- | --- |
| Hallucination | Plausibility over truth; guessing rewarded | Retrieval with citations; allow and reward abstention; verify with tools |
| Stale knowledge | Fixed training snapshot | Search and retrieval; state dates explicitly |
| Character-level errors | Subword tokens | Use code execution for counting, string and arithmetic tasks |
| Sycophancy | Preference optimization | Ask for critique explicitly; evaluate with adversarial follow-ups |
| Prompt injection | Instructions and data share one channel | Least-privilege tools; confirm risky actions; isolate untrusted content |
| Unfaithful reasoning | Trace is not the computation | Check final outputs independently; do not rely on the trace alone |

## Key takeaways

Most LLM failures have identifiable causes in training objectives, data and tokenization. They can be reduced but not eliminated by model improvements alone, so reliable systems combine better models with retrieval, verification, tool use, permission limits and human oversight.
