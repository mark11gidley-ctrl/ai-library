# Chapter 13. Evaluation


Evaluating a language model is harder than training it, because general capability has no single metric and every popular benchmark eventually saturates or leaks into training data. Sound evaluation combines held-out loss, diverse task benchmarks, agentic and long-horizon tests, human and model judgments, and honest statistics. (The companion book on research methods treats experimental design in general; this chapter covers what is specific to LLMs.)

## 13.1 Intrinsic metrics

Held-out loss, perplexity and bits per byte (Chapter 1) are the most reliable signals during pretraining: cheap, smooth and predictive of downstream quality for a fixed data distribution. They say little about instruction following, safety or reasoning after post-training, and cannot be compared across different tokenizers unless converted to bits per byte.

## 13.2 Capability benchmarks

| Area | Representative benchmarks | Notes |
| --- | --- | --- |
| Knowledge | [MMLU (Hendrycks et al., 2020)](https://arxiv.org/abs/2009.03300), [MMLU-Pro (Wang et al., 2024)](https://arxiv.org/abs/2406.01574) | MMLU is saturated at the frontier; MMLU-Pro is harder with 10 options |
| Math | [GSM8K](https://arxiv.org/abs/2110.14168), [MATH (Hendrycks et al., 2021)](https://arxiv.org/abs/2103.03874), AIME competition problems, [FrontierMath (Epoch AI, 2024)](https://arxiv.org/abs/2411.04872) | GSM8K and MATH are largely solved; research-level problems remain hard |
| Expert science | [GPQA (Rein et al., 2023)](https://arxiv.org/abs/2311.12022), [Humanity’s Last Exam (Phan et al., 2025)](https://arxiv.org/abs/2501.14249) | Questions written to resist web search |
| Code | [HumanEval (Chen et al., 2021)](https://arxiv.org/abs/2107.03374), [SWE-bench (Jimenez et al., 2023)](https://arxiv.org/abs/2310.06770) | SWE-bench uses real GitHub issues graded by tests |
| Agents and computer use | [OSWorld (Xie et al., 2024)](https://arxiv.org/abs/2404.07972), [τ-bench (Yao et al., 2024)](https://arxiv.org/abs/2406.12045) | Multi-step tasks in real software or simulated customer service |
| Long context | [RULER (Hsieh et al., 2024)](https://arxiv.org/abs/2404.06654) | Tests retrieval, multi-hop tracing and aggregation, not just a single needle |

Newer versions of several of these (for example later OSWorld and SWE-style suites) are regularly released as models saturate the old ones; when comparing reported numbers, check the exact benchmark version and harness.

## 13.3 How a benchmark is scored matters

- **Log-likelihood versus generation.** Multiple-choice tests can be scored by which option the model assigns the highest probability, or by parsing a generated answer. The two can rank models differently.
- **Prompt format.** Few-shot examples, chat templates, answer extraction rules and even option ordering can shift scores by several points.
- **pass@k.** For code, generate n samples per problem, count c correct, and estimate the probability that at least one of k samples passes with the unbiased estimator of Chen et al. (2021):

$$
\mathrm{pass@}k = \mathbb{E}_{\text{problems}}\left[ 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}} \right]
$$


- **Test-time compute.** Reasoning models score differently at different effort levels and token budgets, so a fair comparison states the budget, or reports accuracy against cost.

## 13.4 Statistics

Benchmarks are samples, and small ones are noisy.

**Worked example.** A model scores 80% on 500 questions. The standard error is √(0.8 × 0.2 / 500) ≈ 0.018, so a 95% confidence interval is about ±3.5 percentage points. A 2-point gap between two models on this benchmark is not evidence that one is better. [Miller (2024)](https://arxiv.org/abs/2411.00640) recommends reporting standard errors, clustering them when questions share a passage, and using paired comparisons on the same questions, which cancel much of the per-question variance.

## 13.5 Contamination and saturation

Web-scale pretraining sweeps in benchmark questions and answers, so high scores may reflect memorization. Signals of contamination include much higher accuracy on older test items than on newer ones, verbatim completion of test questions, and gaps between a public test set and a fresh private one. Mitigations: n-gram decontamination of training data, private held-out sets, benchmarks refreshed with problems created after the training cutoff, and dynamic or procedurally generated tasks. Saturated benchmarks (near-perfect scores at the frontier) stop discriminating between models and should be retired.

## 13.6 Human and model judges

For open-ended quality, there is no answer key. [Chatbot Arena (Chiang et al., 2024)](https://arxiv.org/abs/2403.04132) collects blind pairwise votes from users and fits Bradley–Terry ratings. It captures real preferences but rewards style (length, formatting, confident tone) and can be gamed by submitting many private variants. **LLM-as-judge** uses a strong model to score or compare outputs; [Zheng et al. (2023)](https://arxiv.org/abs/2306.05685) found strong judges agree with humans about as often as humans agree with each other, but also documented position bias, verbosity bias and self-preference. Good practice is to randomize answer order, use detailed rubrics, and validate judges against human labels on a sample.

## 13.7 Holistic, safety and real-world evaluation

[HELM (Liang et al., 2022)](https://arxiv.org/abs/2211.09110) evaluated many models across many scenarios and metrics (accuracy, calibration, robustness, fairness, efficiency) to make trade-offs visible. Frontier labs also run dangerous-capability evaluations (cybersecurity, biology, autonomous replication) and publish results in system cards; the companion safety and governance book covers these. Increasingly, the most informative evaluations measure economically meaningful work: completing realistic tasks end to end, measured in success rate and in the human time the task would take ([METR, 2025](https://arxiv.org/abs/2503.14499)).

## 13.8 A practical evaluation checklist

1. Define the decision the evaluation informs (which model to ship, whether a change helped).
2. Use a held-out loss curve plus a small, fixed suite run on every checkpoint.
3. Add task-specific evaluations built from your own data, kept private.
4. Fix prompts, templates, decoding settings and token budgets, and record them.
5. Report confidence intervals and paired differences.
6. Check for contamination on any public benchmark you rely on.
7. Read model outputs directly; aggregate scores hide failure modes.

## Key takeaways

Loss is the most reliable training signal; benchmarks are noisy, format-sensitive, prone to contamination and short-lived. Report uncertainty, state the scoring method and compute budget, validate model judges against people, and prefer private and realistic task evaluations for decisions that matter.
