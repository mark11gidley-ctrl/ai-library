# Chapter 11. RL for language models


RL has become the main lever for improving large language models after pre-training. It first aligned chat models with human preferences (RLHF), and since 2024 it has trained “reasoning” models that think at length before answering, using rewards that can be checked automatically (RL from verifiable rewards, RLVR). This chapter covers the methods, the mathematics behind them, and what is known about how they change a model.

## 11.1 Language generation as an RL problem

A prompt x is the initial state; each generated token is an action; the state is the prompt plus all tokens so far; the episode ends at an end-of-sequence token. Dynamics are deterministic and known (append the token). Usually the reward r(x, y) arrives only once, for the complete response y. Because the transition is trivial, it is often simpler to treat the whole response as one action in a contextual bandit, with the policy π\_θ(y ∣ x) given by the product of token probabilities. Both views appear below: PPO assigns credit per token with a critic, while GRPO-style methods treat the response as a unit.

## 11.2 RLHF: reward models and PPO

The RLHF pipeline (Christiano et al., 2017; Ziegler et al., 2019; Stiennon et al., 2020; Ouyang et al., 2022) has three stages:

1. **Supervised fine-tuning (SFT)** on demonstrations gives a starting policy π\_ref.
2. **Reward modelling.** Annotators compare two responses to the same prompt. A reward model r\_φ is trained with the Bradley–Terry model, which says the preferred response y\_w beats y\_l with probability σ(r(x, y\_w) − r(x, y\_l)):

$$
\mathcal{L}_{\mathrm{RM}}(\phi) = -\mathbb{E}_{(x, y_w, y_l)}\left[ \log \sigma\left( r_\phi(x, y_w) - r_\phi(x, y_l) \right) \right]
$$


3. **RL fine-tuning** maximises reward while staying close to the reference policy:

$$
\max_\theta \; \mathbb{E}_{x \sim \mathcal{D}, \, y \sim \pi_\theta(\cdot \mid x)}\left[ r_\phi(x, y) \right] - \beta \, \mathrm{KL}\left( \pi_\theta(\cdot \mid x) \,\Vert\, \pi_{\mathrm{ref}}(\cdot \mid x) \right)
$$


The KL term is essential. The reward model is only accurate near the data it was trained on, and without the penalty the policy drifts into regions where the reward model is wrong (Chapter 12). In practice the KL is applied per token as part of the reward, and PPO (Chapter 6) optimises the result with a learned value head. InstructGPT showed that a 1.3-billion-parameter model trained this way was preferred by labellers over the 175-billion-parameter GPT-3 (Ouyang et al., 2022). Anthropic’s Constitutional AI (Bai et al., 2022) replaced most human harmlessness labels with AI feedback guided by written principles (RLAIF).

## 11.3 Direct preference optimisation

The KL-regularised objective above has a closed-form optimum. For a fixed reward, the maximising policy is

$$
\pi^*(y \mid x) = \frac{1}{Z(x)} \, \pi_{\mathrm{ref}}(y \mid x) \exp\left( \frac{r(x, y)}{\beta} \right)
$$


where Z(x) normalises over responses. (Proof: the objective equals −β KL(π ‖ π\*) plus a constant, which is maximised at π = π\*.) Solving for the reward gives r(x, y) = β log(π\*(y ∣ x) / π\_ref(y ∣ x)) + β log Z(x). Substituting this into the Bradley–Terry likelihood, the intractable β log Z(x) cancels because both responses share the same prompt. Rafailov et al. (2023) thereby obtained the **DPO** loss, which trains the policy directly on preference pairs with no reward model and no sampling:

$$
\mathcal{L}_{\mathrm{DPO}}(\theta) = -\mathbb{E}\left[ \log \sigma\left( \beta \log \frac{\pi_\theta(y_w \mid x)}{\pi_{\mathrm{ref}}(y_w \mid x)} - \beta \log \frac{\pi_\theta(y_l \mid x)}{\pi_{\mathrm{ref}}(y_l \mid x)} \right) \right]
$$


DPO is cheap and stable, and variants such as IPO (Azar et al., 2024), KTO (Ethayarajh et al., 2024) and SimPO (Meng, Xia and Chen, 2024) address its tendency to overfit deterministic preferences. Its limitation is that it is offline: it learns only from fixed pairs, and studies comparing it with well-tuned online PPO generally found online methods stronger on hard tasks (Xu et al., 2024). Iterative or online DPO, which regenerates pairs from the current policy, narrows the gap.

## 11.4 RL from verifiable rewards and reasoning models

For mathematics, code and other domains with checkable answers, the reward can be a program: 1 if the final answer matches the reference or the code passes its unit tests, 0 otherwise. Lambert et al. (2024, Tülu 3) named this RLVR. Verifiable rewards are much harder to hack than learned reward models, so training can run far longer.

OpenAI’s o1 (September 2024) showed that RL on chains of thought produced models whose accuracy improved with both training compute and the amount of thinking at test time. DeepSeek-R1 (DeepSeek-AI, 2025; published in *Nature*, September 2025) made the recipe public. Its R1-Zero variant applied RL with rule-based rewards directly to a base model with no SFT, and long chains of thought, self-verification and backtracking emerged on their own, along with readability problems such as language mixing. The final R1 added a small “cold-start” SFT stage, reasoning-focused RL, rejection-sampled SFT, and a final RL stage for general helpfulness. DeepSeek also reported that distilling R1’s outputs into smaller models worked better than running RL on those small models directly.

## 11.5 GRPO and critic-free policy gradients

A value network as large as the policy doubles memory, and per-token values are hard to learn when reward arrives only at the end. **Group Relative Policy Optimization** (GRPO; Shao et al., 2024, DeepSeekMath) samples a group of G responses per prompt and uses the group as the baseline:

$$
\hat{A}_i = \frac{r_i - \mathrm{mean}(r_1, \dots, r_G)}{\mathrm{std}(r_1, \dots, r_G)}
$$


Every token in response i receives advantage Â\_i inside a PPO-style clipped objective, usually with a KL penalty to π\_ref. RLOO (Ahmadian et al., 2024) instead uses the leave-one-out mean of the other G − 1 rewards, which keeps the estimator unbiased. The snippet computes GRPO advantages and runs a toy RLVR loop in which each of 500 prompts has 8 candidate answers, one correct, and the policy is a softmax per prompt.

```python
import numpy as np

def grpo_advantages(rewards, eps=1e-6):
    """Group-relative advantages; rewards has shape (num_prompts, group_size)."""
    mean = rewards.mean(axis=1, keepdims=True)
    std = rewards.std(axis=1, keepdims=True)
    return (rewards - mean) / (std + eps)

print(grpo_advantages(np.array([[1., 0., 0., 1.], [0., 0., 0., 0.]])).round(3))
# [[ 1. -1. -1.  1.]
#  [ 0.  0.  0.  0.]]    <- a group with no successes gives no learning signal

rng = np.random.default_rng(0)
P, K, G, lr = 500, 8, 8, 0.5
logits = rng.normal(0, 1.0, (P, K))
correct = rng.integers(0, K, P)

def stats(logits):
    p = np.exp(logits - logits.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
    pc = p[np.arange(P), correct]
    ent = -(p * np.log(p + 1e-12)).sum(1).mean()
    return pc.mean(), (1 - (1 - pc) ** 16).mean(), ent

print("before: pass@1=%.3f pass@16=%.3f entropy=%.3f" % stats(logits))
for step in range(200):
    p = np.exp(logits - logits.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
    samples = np.array([rng.choice(K, G, p=p[i]) for i in range(P)])
    adv = grpo_advantages((samples == correct[:, None]).astype(float))
    grad = np.zeros_like(logits)
    for g in range(G):                         # gradient of log-softmax = onehot - p
        grad += adv[:, g:g+1] * (np.eye(K)[samples[:, g]] - p)
    logits += lr * grad / G
print("after:  pass@1=%.3f pass@16=%.3f entropy=%.3f" % stats(logits))
```

Output:

```
before: pass@1=0.130 pass@16=0.709 entropy=1.722
after:  pass@1=0.996 pass@16=1.000 entropy=0.032
```

The toy shows the two signature effects of RLVR: pass@1 rises sharply and entropy collapses as the policy concentrates on rewarded answers. Real models share parameters across prompts, so the effects interact in ways this toy cannot show (Section 11.8).

Practitioners found several weaknesses in vanilla GRPO and fixed them:

| Method | Change | Problem addressed |
| --- | --- | --- |
| DAPO (Yu et al., 2025) | Asymmetric “clip-higher” bounds, dynamic sampling that drops all-correct or all-wrong groups, token-level loss averaging, soft penalty for over-long outputs | Entropy collapse, wasted batches, length bias |
| Dr. GRPO (Liu et al., 2025) | Removes per-response length normalisation and std scaling | Biases that inflate wrong answers’ length and overweight easy or hard prompts |
| GSPO (Zheng et al., 2025, Qwen) | Importance ratio and clipping at sequence level instead of token level | Instability in long responses and mixture-of-experts models |
| CISPO (MiniMax, 2025) | Clips the importance-sampling weight but keeps gradients for all tokens | Rare but important tokens being clipped out of the update |

## 11.6 Scaling RL compute

Khatri et al. (“The Art of Scaling Reinforcement Learning Compute for LLMs,” ICLR 2026) ran more than 400,000 GPU-hours of controlled experiments. They found that reward versus compute follows a saturating sigmoid, so a recipe has both an efficiency and a ceiling, and recipes that look best at small scale can lose at large scale. Loss type and numerical precision moved the ceiling most; computing the language-model head in FP32 raised the asymptotic reward from about 0.52 to 0.61 in their ablation, because small mismatches between inference and training numerics corrupt importance ratios. Their ScaleRL recipe (asynchronous pipelined generation, the CISPO loss, FP32 head, prompt-level loss aggregation, batch-level advantage normalisation and filtering of zero-variance prompts) scaled predictably to a 100,000 GPU-hour run.

NVIDIA’s **Nemotron-Cascade** (Wang et al., arXiv 2512.13607), a NeurIPS 2026 best paper, trains one domain at a time: RLHF first, then a sequence of domain-specific RLVR stages, so each stage can use settings suited to its response lengths and verifier speed. The authors report that later stages rarely degrade earlier domains, and their 14-billion-parameter model surpassed its SFT teacher, DeepSeek-R1-0528, on the LiveCodeBench v5, v6 and Pro coding benchmarks and reached silver-medal level on 2025 International Olympiad in Informatics problems.

Open infrastructure for this work includes Hugging Face TRL, OpenRLHF (Hu et al., 2024) and veRL, which implements the HybridFlow design (Sheng et al., 2025); all pair a training framework with a fast inference engine such as vLLM for rollouts.

## 11.7 Outcome versus process rewards

Outcome rewards judge only the final answer. **Process reward models** (PRMs) score each reasoning step. OpenAI’s PRM800K study found process supervision outperformed outcome supervision for selecting solutions to MATH problems (Lightman et al., 2023), and Math-Shepherd (Wang et al., 2024) produced step labels automatically from Monte Carlo rollouts. However, DeepSeek-R1’s authors reported that PRMs were hard to define, prone to reward hacking and costly at scale, and most large reasoning-model recipes since have relied on outcome rewards for RL, using PRMs mainly for search and verification at inference time.

## 11.8 What RL does to a model

- **Sharpening versus new capability.** Yue et al. (2025) found that RLVR-trained models beat their base models at pass@1 but that base models often matched or beat them at pass@k for large k, suggesting RL mainly concentrates probability on reasoning paths the base model can already produce. Others report that prolonged training and broader data expand what the model can solve; the question remains actively debated.
- **Entropy collapse.** Policy entropy falls quickly early in training, limiting exploration and capping gains; Cui et al. (2025) linked the drop to the covariance between log-probabilities and advantages and proposed targeted fixes. Clip-higher bounds, entropy bonuses and filtering are common remedies.
- **Length growth.** Response length tends to rise during reasoning RL, which helps up to a point and then wastes compute; length penalties and interruption-based limits control it.
- **Test-time compute.** Longer thinking and more samples improve accuracy, and allocating test-time compute well can substitute for much larger models (Snell et al., 2024).

## 11.9 Agentic and multi-turn RL

The frontier has moved from single answers to multi-step agents that call tools, browse, run code and edit repositories. Each episode now spans many model calls and environment steps, rewards come from task completion (for example, a repository’s tests passing), and the bottleneck becomes building many diverse, robust environments with rewards that cannot be gamed. Credit assignment across turns, long-context rollouts and asynchronous environment execution are the main engineering challenges. Chapter 12 explains why reward hacking is especially acute here, and Chapter 14 surveys the state of the art.

## 11.10 RL and distillation

RL and distillation are complementary. A strong RL-trained teacher can be distilled into smaller students, often more cheaply than running RL on the student. **On-policy distillation**, where the student generates and the teacher scores each token of the student’s own output, combines the dense signal of distillation with the on-policy data of RL (Agarwal et al., 2024, GKD). NVIDIA’s follow-up, Nemotron-Cascade 2 (arXiv 2603.19220), combines cascade RL with multi-domain on-policy distillation.

## Summary

- RLHF trains a Bradley–Terry reward model and optimises it with KL-regularised PPO; DPO solves the same objective in closed form from preference pairs.
- RLVR with automatically checkable rewards trains reasoning models; GRPO and its descendants (DAPO, Dr. GRPO, GSPO, CISPO) remove the critic and fix its biases.
- Scaling RL depends on details: loss choice, numerical consistency between inference and training, and data curricula set both efficiency and the performance ceiling.

## Exercises

1. Complete the DPO derivation: show that β log Z(x) cancels in the Bradley–Terry likelihood.
2. Prove that the RLOO baseline gives an unbiased gradient estimate and that GRPO’s mean baseline does not when the response’s own reward is included. How large is the bias for G = 8?
3. Modify the toy loop to add a KL penalty toward the initial logits. Plot final entropy and pass@1 against β.
4. Fine-tune a small open model on grade-school maths with GRPO using TRL, and track pass@1, pass@16 and response length during training.

## Reading list

- Ouyang et al., “Training Language Models to Follow Instructions with Human Feedback,” NeurIPS 2022.
- Rafailov et al., “Direct Preference Optimization: Your Language Model is Secretly a Reward Model,” NeurIPS 2023.
- Shao et al., “DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models,” arXiv 2402.03300, 2024.
- DeepSeek-AI, “DeepSeek-R1 Incentivizes Reasoning in LLMs through Reinforcement Learning,” *Nature*, 2025.
- Yu et al., “DAPO: An Open-Source LLM Reinforcement Learning System at Scale,” arXiv 2503.14476, 2025.
- Khatri et al., “The Art of Scaling Reinforcement Learning Compute for LLMs,” ICLR 2026.
- Wang et al., “Nemotron-Cascade: Scaling Cascaded Reinforcement Learning for General-Purpose Reasoning Models,” arXiv 2512.13607 (NeurIPS 2026).
- Lambert, *Reinforcement Learning from Human Feedback* (online book, rlhfbook.com).
