# Part IX: Evaluation and benchmarks


Evaluation decides what you believe about a model, so it is the most important and most underrated skill in AI. A model is only as good as the evidence that it works on the task and data you actually care about, measured with honest uncertainty.

## 1. Principles

- **Measure the real task.** Define success the way a user or business would, then find metrics that track it. Public benchmarks are proxies.
- **Hold out properly.** Keep a test set you never tune on. When you iterate heavily on a validation set, refresh it or keep a final untouched set.
- **Report uncertainty.** Give confidence intervals (bootstrap or binomial) and run multiple seeds. A 1-point gain on a 500-item test set is usually noise; at 80% accuracy the 95% interval is roughly ±3.5 points.
- **Compare like with like.** Same data, prompts, decoding settings and compute budget across systems.
- **Look at errors.** Read failure cases by hand and group them. Error analysis tells you what to fix; aggregate scores do not.
- **Beware Goodhart’s law.** When a measure becomes a target, it stops being a good measure.

## 2. Metrics by task type

| Task | Metrics |
| --- | --- |
| Classification | Accuracy, precision, recall, F1, ROC-AUC, PR-AUC, calibration error |
| Regression and forecasting | MAE, RMSE, MAPE, quantile loss, interval coverage |
| Ranking and retrieval | Recall@k, precision@k, MRR, nDCG |
| Language modelling | Perplexity, bits per byte |
| Generation (text) | Exact match, pass@k for code (Chen et al., arXiv:2107.03374), human ratings, LLM-as-judge |
| Translation and summarization | BLEU, chrF, COMET; human evaluation remains essential |
| Speech | Word error rate, mean opinion score |
| Image generation | FID, CLIP score, human preference |
| Agents | Task success rate, cost and steps per success, reliability across repeated runs |

## 3. LLM benchmarks you should know

Benchmarks saturate quickly: tests that once separated models are now near ceiling, so the field keeps building harder ones. Know what each measures and its weaknesses.

| Benchmark | What it measures | Reference |
| --- | --- | --- |
| MMLU, MMLU-Pro | Broad multiple-choice knowledge across 57+ subjects | arXiv:2009.03300; arXiv:2406.01574 |
| GPQA | Graduate-level science questions written to resist web search | arXiv:2311.12022 |
| Humanity’s Last Exam | Very hard expert-written questions across fields | arXiv:2501.14249 |
| GSM8K, MATH | Grade-school and competition mathematics | arXiv:2110.14168; arXiv:2103.03874 |
| HumanEval, MBPP | Short code generation from docstrings | arXiv:2107.03374; arXiv:2108.07732 |
| SWE-bench (and Verified) | Resolving real GitHub issues in Python repositories | arXiv:2310.06770 |
| ARC-AGI | Abstract reasoning puzzles that are easy for people | Chollet, *On the Measure of Intelligence* (arXiv:1911.01547) |
| HELM | Holistic evaluation across many scenarios and metrics | arXiv:2211.09110 |
| Chatbot Arena (LMArena) | Crowd-sourced pairwise human preference, Elo-style ratings | arXiv:2403.04132 |
| METR task-length measure | Length of software tasks (in human time) that agents complete reliably | arXiv:2503.14499 |

## 4. Pitfalls specific to LLMs

- **Contamination.** Test items leak into pretraining data, inflating scores. Use recent, private or dynamically generated test sets and check for verbatim overlap.
- **Prompt sensitivity.** Small changes in format, few-shot examples or answer extraction can move scores by several points. Fix and publish your evaluation harness (for example EleutherAI’s lm-evaluation-harness or Inspect).
- **LLM-as-judge bias.** Model judges favour longer answers, their own outputs and the first option shown (Zheng et al., arXiv:2306.05685). Calibrate judges against human labels, randomize order and use clear rubrics.
- **Sampling variance.** With temperature above zero, run several samples and report mean and spread, or pass@k.
- **Benchmark-to-product gap.** High benchmark scores do not guarantee good behaviour on your users’ messy inputs.

## 5. Building your own evaluation set

1. Collect 100 to 500 real examples that represent your use case, including hard and edge cases.
2. Write clear grading criteria; get two people to label a sample and measure agreement.
3. Automate grading where possible (exact match, unit tests, schema checks), and use calibrated model judges where not.
4. Track results per slice (language, user type, difficulty) to catch regressions hidden by averages.
5. Version the set and rerun it on every model or prompt change, like a test suite.

## 6. Beyond accuracy

A production evaluation also measures latency, cost, robustness to perturbations and adversarial inputs, fairness across groups, calibration, and safety behaviour (refusals of harmful requests, absence of over-refusal). Safety evaluations and red teaming are covered in Part XI.

## Summary

- Evaluate the real task with held-out data, uncertainty estimates and error analysis.
- Public benchmarks saturate and leak; treat them as rough signals and build private evaluations for decisions.
- For LLMs, control prompts, sampling, contamination and judge bias.

## Further reading

- Liang et al., *Holistic Evaluation of Language Models* (arXiv:2211.09110).
- Raschka, *Model Evaluation, Model Selection, and Algorithm Selection in Machine Learning* (arXiv:1811.12808).
- Hamel Husain’s writing on LLM evaluation and error analysis (blog, 2024–2025).
- The UK AI Security Institute’s open-source Inspect evaluation framework documentation.
