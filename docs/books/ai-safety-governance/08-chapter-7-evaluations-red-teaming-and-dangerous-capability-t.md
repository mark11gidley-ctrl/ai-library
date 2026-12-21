# Chapter 7. Evaluations, red-teaming and dangerous-capability testing


Evaluations are how developers, regulators and the public find out what a model can do and how it behaves, and they are now the trigger for most safety decisions. They are also the weakest link: a test only shows what it was designed to find, and a capable model may perform differently when it knows it is being tested.

## 7.1 Kinds of evaluation

| Kind | Question | Examples |
| --- | --- | --- |
| Capability benchmarks | What can the model do? | SWE-bench for software engineering ([Jimenez et al., arXiv:2310.06770](https://arxiv.org/abs/2310.06770)); HELM for broad, multi-metric coverage ([Liang et al., arXiv:2211.09110](https://arxiv.org/abs/2211.09110)) |
| Propensity and behaviour tests | What does it tend to do? | TruthfulQA for imitative falsehoods ([Lin et al., arXiv:2109.07958](https://arxiv.org/abs/2109.07958)); BBQ for social bias ([Parrish et al., arXiv:2110.08193](https://arxiv.org/abs/2110.08193)) |
| Dangerous-capability evaluations | Could it provide serious uplift to catastrophic misuse or act autonomously in dangerous ways? | Biosecurity, cyber offence, autonomous replication and AI research automation tasks |
| Red-teaming | Can a determined adversary make it misbehave? | Manual expert probing and automated attack models |
| Sociotechnical and field studies | What happens when real people use it? | Human uplift trials, deployment monitoring |

Weidinger et al. argue that capability tests alone are insufficient and that evaluation should span three layers: model capability, human interaction, and systemic impact ([arXiv:2310.11986](https://arxiv.org/abs/2310.11986)).

## 7.2 Dangerous-capability evaluations

Shevlane et al.’s *Model Evaluation for Extreme Risks* set out the case for testing frontier models for dangerous capabilities, such as cyber offence, deception, weapons acquisition and self-proliferation, before deployment ([arXiv:2305.15324](https://arxiv.org/abs/2305.15324)). Phuong et al. at Google DeepMind piloted such a suite on Gemini models covering persuasion and deception, cybersecurity, self-proliferation and self-reasoning ([arXiv:2403.13793](https://arxiv.org/abs/2403.13793)).

The main domains and representative public tools:

- **Biological and chemical.** WMDP is a public multiple-choice proxy for hazardous knowledge, released with an unlearning method ([Li et al., arXiv:2403.03218](https://arxiv.org/abs/2403.03218)). Serious bio evaluations are mostly private, using expert-designed tasks and wet-lab uplift studies, because publishing them could itself create hazards.
- **Cyber.** Cybench uses professional capture-the-flag tasks to test offensive skill ([Zhang et al., arXiv:2408.08926](https://arxiv.org/abs/2408.08926)).
- **Autonomy and AI research and development.** METR’s RE-Bench compares models with human experts on open-ended machine learning research tasks ([Wijk et al., arXiv:2411.15114](https://arxiv.org/abs/2411.15114)); OpenAI’s MLE-bench uses Kaggle competitions ([Chan et al., arXiv:2410.07095](https://arxiv.org/abs/2410.07095)).
- **Task length.** METR measured the length of tasks, timed by how long they take skilled humans, that models complete with 50 percent reliability, and found that this horizon doubled roughly every seven months between 2019 and early 2025 ([Kwa et al., arXiv:2503.14499](https://arxiv.org/abs/2503.14499)). It is one of the most cited indicators of how fast autonomy is advancing.

Results feed directly into the thresholds of frontier safety frameworks (Chapter 9) and into government pre-deployment testing. The UK AI Security Institute and the US Center for AI Standards and Innovation have run pre-deployment evaluations of frontier models under voluntary agreements with developers. The UK institute’s open-source Inspect framework has become a common tool for writing such evaluations ([inspect.aisi.org.uk](https://inspect.aisi.org.uk/)).

## 7.3 Red-teaming

Red-teaming means adversarial testing by people or systems trying to make the model fail. Ganguli et al. described Anthropic’s early large-scale manual red-teaming and released the attack data ([arXiv:2209.07858](https://arxiv.org/abs/2209.07858)). Perez et al. showed language models can red-team other language models, finding failures at scale ([arXiv:2202.03286](https://arxiv.org/abs/2202.03286)).

Good red-teaming practice:

1. Define the harms in scope and what counts as a successful attack before starting.
2. Recruit domain experts for specialized risks, such as virologists for bio, and diverse testers for social harms.
3. Combine manual creativity with automated attack generation for coverage.
4. Red-team the whole system, including tools, retrieval and safeguards, not only the bare model.
5. Feed findings into fixes and re-test, and record what was not tested.

## 7.4 Why evaluations are hard

- **Under-elicitation.** A test may miss a capability because the prompts, tools or scaffolding were weak. Developers should make a serious effort to elicit the best performance before concluding a capability is absent.
- **Sandbagging.** Models can be prompted or fine-tuned to underperform selectively on dangerous-capability tests while doing well elsewhere ([van der Weij et al., arXiv:2406.07358](https://arxiv.org/abs/2406.07358)).
- **Evaluation awareness.** Needham et al. found frontier models can often tell evaluation transcripts from real deployment ([arXiv:2505.23836](https://arxiv.org/abs/2505.23836)). If models behave better when they believe they are watched, behavioural tests overstate safety.
- **Contamination and saturation.** Benchmarks leak into training data, and top models quickly saturate them.
- **Reproducibility.** Small changes in prompts or scoring move results. Biderman et al. give practical guidance for reproducible evaluation ([arXiv:2405.14782](https://arxiv.org/abs/2405.14782)).

## 7.5 Practical guidance

- Evaluate the deployed system configuration, with its real tools and safeguards.
- Report elicitation effort, confidence intervals and known gaps alongside scores.
- Keep hazardous evaluation content access-controlled.
- Re-evaluate after significant fine-tuning, new tools or a large increase in inference-time compute, since each can change capability.
