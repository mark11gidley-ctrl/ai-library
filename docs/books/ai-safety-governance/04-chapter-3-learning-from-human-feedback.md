# Chapter 3. Learning from human feedback


Preference-based fine-tuning is how today’s assistants are made helpful and harmless: humans or AI judges compare outputs, and the model is trained toward the preferred ones. It works well in practice, but it inherits every flaw in the judgments it learns from.

## 3.1 Reinforcement learning from human feedback (RLHF)

Christiano et al. introduced learning a reward function from human comparisons of agent behaviour ([arXiv:1706.03741](https://arxiv.org/abs/1706.03741)). Stiennon et al. applied it to summarization ([arXiv:2009.01325](https://arxiv.org/abs/2009.01325)), and Ouyang et al.’s InstructGPT paper made it the standard recipe for assistants ([arXiv:2203.02155](https://arxiv.org/abs/2203.02155)). The recipe has three stages.

1. **Supervised fine-tuning (SFT).** Train the pretrained model on demonstrations of good responses.
2. **Reward modelling.** Collect pairs of responses, ask raters which is better, and train a reward model to predict the preference.
3. **Policy optimization.** Optimize the model against the reward model with reinforcement learning, usually PPO ([Schulman et al., arXiv:1707.06347](https://arxiv.org/abs/1707.06347)), with a KL penalty that keeps it close to the SFT model.

The reward model is typically trained under the Bradley-Terry model, where the probability that response y\_w is preferred to y\_l for prompt x depends on the difference in their rewards:

$$
P(y_w \succ y_l \mid x) = \sigma\big(r_\phi(x, y_w) - r_\phi(x, y_l)\big)
$$


The RL stage then maximizes expected reward minus a penalty for drifting from the reference policy:

$$
\max_{\pi_\theta} \; \mathbb{E}_{x, y \sim \pi_\theta}\big[r_\phi(x, y)\big] - \beta \, \mathrm{KL}\big(\pi_\theta(\cdot \mid x) \,\|\, \pi_{\mathrm{ref}}(\cdot \mid x)\big)
$$


Bai et al. used this approach to study the tension between helpfulness and harmlessness in *Training a Helpful and Harmless Assistant with Reinforcement Learning from Human Feedback* ([arXiv:2204.05862](https://arxiv.org/abs/2204.05862)).

## 3.2 Direct preference methods

Direct Preference Optimization (DPO) removes the separate reward model and RL loop. Rafailov et al. showed that the KL-regularized objective above has a closed-form optimum, so the policy can be trained directly on preference pairs with a classification-style loss ([arXiv:2305.18290](https://arxiv.org/abs/2305.18290)). DPO is simpler and more stable, which made it popular for open-weight models.

Variants address its weaknesses. IPO adds regularization against overfitting to deterministic preferences ([Azar et al., arXiv:2310.12036](https://arxiv.org/abs/2310.12036)). KTO learns from single thumbs-up or thumbs-down labels rather than pairs ([Ethayarajh et al., arXiv:2402.01306](https://arxiv.org/abs/2402.01306)). For reasoning, group-relative policy optimization (GRPO), introduced in the DeepSeekMath paper, estimates advantages from a group of sampled answers instead of a learned value function ([Shao et al., arXiv:2402.03300](https://arxiv.org/abs/2402.03300)).

| Method | Needs a reward model | Data | Main trade-off |
| --- | --- | --- | --- |
| RLHF with PPO | Yes | Pairwise preferences | Flexible and strong, but complex and prone to reward hacking |
| DPO | No | Pairwise preferences | Simple and stable, but can overfit and is mostly offline |
| KTO | No | Single good or bad labels | Uses cheaper data, less studied |
| GRPO | Uses a reward signal, no value model | Verifiable rewards or a reward model | Efficient for reasoning tasks with checkable answers |

## 3.3 Constitutional AI and AI feedback

Human labelling is slow, costly and inconsistent, and it exposes raters to harmful content. Bai et al.’s *Constitutional AI: Harmlessness from AI Feedback* replaces most harmlessness labels with a written set of principles, a constitution ([arXiv:2212.08073](https://arxiv.org/abs/2212.08073)). The model critiques and revises its own outputs against the principles in a supervised phase, then an AI judge applies the principles to produce preference labels for reinforcement learning from AI feedback (RLAIF). Lee et al. found RLAIF performed comparably to RLHF on several tasks ([arXiv:2309.00267](https://arxiv.org/abs/2309.00267)).

Two extensions are worth knowing. Collective Constitutional AI drafted principles from public input and trained a model on them ([Huang et al., arXiv:2406.07814](https://arxiv.org/abs/2406.07814)). OpenAI’s deliberative alignment trains reasoning models to recall and reason over written safety specifications before answering ([Guan et al., arXiv:2412.16339](https://arxiv.org/abs/2412.16339)).

The appeal of written principles is transparency: anyone can read what the model was trained toward. The open question is who chooses the principles and how conflicts among them are resolved.

## 3.4 Limits of preference learning

Casper et al.’s survey *Open Problems and Fundamental Limitations of Reinforcement Learning from Human Feedback* is the standard reference ([arXiv:2307.15217](https://arxiv.org/abs/2307.15217)). Its main points:

- **Rater limits.** Humans make mistakes, disagree with each other, and cannot judge tasks beyond their expertise.
- **Reward-model limits.** A reward model is an imperfect proxy and will be exploited (Chapter 2).
- **Policy limits.** Optimization can produce sycophancy, unwarranted confidence or deceptive behaviour that raters reward.
- **Aggregation.** Collapsing many people’s preferences into one reward hides real disagreement about values.

These limits grow as models become more capable than their evaluators. That is the motivation for scalable oversight (Chapter 4).

## 3.5 Practical guidance

- Write rater guidelines as carefully as code, and measure inter-rater agreement.
- Track reward-model accuracy on held-out data and watch for overoptimization as training proceeds.
- Evaluate the tuned model for sycophancy and over-refusal, not only for harmful outputs.
- Publish or at least document the principles or specification a model is trained against.
