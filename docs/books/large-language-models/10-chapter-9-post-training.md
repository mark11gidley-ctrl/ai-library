# Chapter 9. Post-training


A pretrained model continues text; post-training turns it into an assistant that follows instructions, refuses harmful requests, uses tools and reasons. It takes a small fraction of pretraining compute, though that fraction has grown sharply since 2024 as reinforcement learning on verifiable tasks scaled. The usual pipeline is supervised fine-tuning, then preference optimization, then reinforcement learning, often iterated several times.

## 9.1 Supervised fine-tuning (SFT)

SFT continues next-token training on curated (prompt, response) pairs formatted in a chat template with role markers. The loss is computed only on the response tokens (prompt tokens are masked), so the model learns to answer rather than to imitate users. [FLAN (Wei et al., 2021)](https://arxiv.org/abs/2109.01652) showed that fine-tuning on many tasks phrased as instructions improved zero-shot performance on unseen tasks. Quality beats quantity: tens of thousands of excellent examples can outperform millions of mediocre ones. SFT data now mixes human-written demonstrations, outputs from stronger models (distillation) and filtered synthetic data, covering conversation, coding, math, tool calls, refusals and multi-turn behaviour.

## 9.2 Reinforcement learning from human feedback (RLHF)

RLHF, developed by [Christiano et al. (2017)](https://arxiv.org/abs/1706.03741), applied to summarization by [Stiennon et al. (2020)](https://arxiv.org/abs/2009.01325) and to assistants by [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155), has three steps.

**1. Collect preferences.** Annotators see a prompt x and two responses and pick the better one, giving pairs (y\_w, y\_l).

**2. Train a reward model.** A copy of the model with a scalar head learns r(x, y) under the Bradley–Terry model, where the probability that y\_w is preferred is a sigmoid of the reward difference:

$$
\mathcal{L}_{RM} = -\,\mathbb{E}_{(x, y_w, y_l)} \left[ \log \sigma\big( r(x, y_w) - r(x, y_l) \big) \right]
$$


**3. Optimize the policy.** The model (policy π) is trained with reinforcement learning, classically [PPO (Schulman et al., 2017)](https://arxiv.org/abs/1707.06347), to maximize reward while staying close to the SFT model π\_ref:

$$
\max_{\pi} \; \mathbb{E}_{x,\, y \sim \pi} \left[ r(x, y) \right] - \beta\, \mathrm{KL}\big( \pi(\cdot \mid x) \,\|\, \pi_{\mathrm{ref}}(\cdot \mid x) \big)
$$


The KL penalty matters: the reward model is an imperfect proxy, and pushing too hard exploits its errors. [Gao et al. (2022)](https://arxiv.org/abs/2210.10760) measured this overoptimization: true quality rises, peaks and then falls as the policy drifts from the reference. Familiar symptoms of reward hacking include excessive length, flattery and hedging.

## 9.3 Direct preference optimization (DPO) and successors

[Rafailov et al. (2023)](https://arxiv.org/abs/2305.18290) showed that the KL-regularized objective above has a closed-form optimal policy, so the reward can be written in terms of the policy itself: r(x, y) = β log(π(y|x) / π\_ref(y|x)) plus a term that cancels in comparisons. Substituting into the Bradley–Terry loss gives a simple classification loss on preference pairs, with no reward model and no sampling:

$$
\mathcal{L}_{DPO} = -\,\mathbb{E} \left[ \log \sigma\!\left( \beta \log \frac{\pi_\theta(y_w \mid x)}{\pi_{\mathrm{ref}}(y_w \mid x)} - \beta \log \frac{\pi_\theta(y_l \mid x)}{\pi_{\mathrm{ref}}(y_l \mid x)} \right) \right]
$$


DPO is stable, cheap and widely used, especially in open models. Its limitation is that it learns from a fixed dataset, so it cannot explore beyond the responses it was given; online and iterative variants regenerate pairs from the current model.

| Method | Change from DPO |
| --- | --- |
| [IPO (Azar et al., 2023)](https://arxiv.org/abs/2310.12036) | Squared loss that avoids overfitting when preferences are nearly deterministic |
| [KTO (Ethayarajh et al., 2024)](https://arxiv.org/abs/2402.01306) | Learns from single responses labelled good or bad, not pairs |
| [ORPO (Hong et al., 2024)](https://arxiv.org/abs/2403.07691) | Folds a preference term into SFT; no reference model |
| [SimPO (Meng et al., 2024)](https://arxiv.org/abs/2405.14734) | Uses length-normalized log-probability as the implicit reward; no reference model |

## 9.4 AI feedback and constitutions

Human labels are slow and costly. [Constitutional AI (Bai et al., 2022)](https://arxiv.org/abs/2212.08073) used a written set of principles: the model critiques and revises its own outputs against them for SFT data, then an AI judge produces preference labels for RL (RL from AI feedback, RLAIF). Most production pipelines now combine human and AI judgments, with humans concentrated on hard, high-stakes or disputed cases.

## 9.5 Reinforcement learning with verifiable rewards

For math, code and other tasks with checkable answers, the reward can come from a program instead of a learned model: 1 if the final answer matches or the tests pass, 0 otherwise. Such rewards are hard to hack and can be generated at enormous scale. OpenAI’s o1 (September 2024) and [DeepSeek-R1 (2025)](https://arxiv.org/abs/2501.12948) showed that large-scale RL of this kind teaches models to produce long chains of reasoning, check their work and backtrack. DeepSeek reported that a model trained with RL alone from a base model (R1-Zero) developed long reasoning and self-verification without supervised reasoning examples.

The workhorse algorithm in open work is **group relative policy optimization** (GRPO), from [DeepSeekMath (Shao et al., 2024)](https://arxiv.org/abs/2402.03300). For each prompt it samples a group of G responses, scores them, and uses each response’s standardized score as its advantage, removing PPO’s separate value network:

$$
A_i = \frac{r_i - \mathrm{mean}(r_1, \dots, r_G)}{\mathrm{std}(r_1, \dots, r_G)}
$$


The policy is then updated with PPO’s clipped objective using these advantages, plus a KL term. Later work refined the recipe; [DAPO (Yu et al., 2025)](https://arxiv.org/abs/2503.14476), for example, decouples the clipping bounds, drops prompts whose samples are all right or all wrong (they give zero advantage), and normalizes the loss per token so long responses are not under-weighted.

By 2026, RL environments extended well beyond math: software engineering tasks graded by test suites, agentic tasks in sandboxed computers and tool environments (DeepSeek-V4’s agent training used real tool environments), and rubric-graded tasks where a model judge scores open-ended answers against detailed criteria. Process reward models, which score each reasoning step rather than only the final answer ([Lightman et al., 2023](https://arxiv.org/abs/2305.20050)), are an alternative where step labels are available.

## 9.6 A modern post-training recipe

The fully open [Tülu 3 report (Lambert et al., 2024)](https://arxiv.org/abs/2411.15124) documents one complete pipeline: curated SFT, then DPO on on-policy preference pairs, then RL with verifiable rewards for math and instruction-following constraints. Frontier labs add large-scale reasoning RL, safety training (refusing dangerous requests while avoiding over-refusal), tool-use and agent training, and several rounds of distillation in which the strongest internal model generates training data for smaller ones.

## 9.7 What post-training can and cannot do

Post-training mostly elicits and shapes capabilities learned in pretraining; it rarely adds much new knowledge, and fine-tuning on unfamiliar facts can increase hallucination. Reasoning RL is the notable exception, producing large gains on tasks where verification is possible. Post-training also introduces its own failures: sycophancy, overconfidence, reward hacking (such as editing tests instead of fixing code) and alignment that a small amount of adversarial fine-tuning can remove from open-weight models (Chapter 15).

## Key takeaways

SFT teaches format and behaviour; preference optimization (RLHF with PPO, or DPO and its variants) aligns outputs with human judgments under a KL leash; reinforcement learning with verifiable rewards, typically with GRPO-style algorithms, teaches extended reasoning and agentic skills. Every stage optimizes a proxy, so guarding against reward hacking is part of the method.
