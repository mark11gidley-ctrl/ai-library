# Chapter 7. Data for Fine-Tuning and Preference Learning


Post-training data is small, expensive and decisive: a few thousand excellent examples can change a model’s behavior more than billions of pretraining tokens. Quality, diversity and consistency matter far more than volume here, and every flaw in the data becomes a habit of the model.

## 7.1 The post-training data stack

| Stage | Data format | Typical size | Who or what produces it |
| --- | --- | --- | --- |
| Supervised fine-tuning (SFT) | Prompt and ideal response, often multi-turn | Thousands to a few million | Expert writers, curated public sets, filtered synthetic data |
| Reward modeling | Prompt with two or more ranked responses | Tens of thousands to millions of comparisons | Human raters, AI feedback |
| Direct preference optimization | Prompt, chosen, rejected | Same as reward modeling | Same |
| Unpaired feedback (KTO) | Prompt, response, thumbs up or down | Any | Product feedback |
| RL with verifiable rewards | Prompt plus a checkable answer or test suite | Thousands to hundreds of thousands | Math and code problem sets, generated tasks |
| Process supervision | Step-by-step solutions with per-step labels | Hundreds of thousands of steps | Expert raters |

Landmarks:

- [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155) used about 13,000 SFT prompts and 33,000 comparison prompts from a team of about 40 contractors; labelers preferred outputs of the 1.3B InstructGPT model over the 175B GPT-3 base model.
- [LIMA (Zhou et al., 2023)](https://arxiv.org/abs/2305.11206) fine-tuned a 65B model on just 1,000 carefully curated examples and proposed the *superficial alignment hypothesis*: most knowledge comes from pretraining, and fine-tuning mainly teaches format and style.
- [The Flan Collection (Longpre et al., 2023)](https://arxiv.org/abs/2301.13688) showed that mixing many tasks and prompt templates, including few-shot and chain-of-thought formats, improves generalization.
- [DPO (Rafailov et al., 2023)](https://arxiv.org/abs/2305.18290) trains directly on preference pairs without a separate reward model, and [KTO (Ethayarajh et al., 2024)](https://arxiv.org/abs/2402.01306) learns from unpaired good and bad labels.
- [Lightman et al. (2023)](https://arxiv.org/abs/2305.20050) released PRM800K, about 800,000 step-level labels, and found process supervision beat outcome supervision for math reward models.
- [DeepSeek-R1 (Guo et al., 2025)](https://arxiv.org/abs/2501.12948) showed that reinforcement learning with rule-checked rewards on math and code prompts can elicit long chains of reasoning, which put large, verified problem sets at the center of reasoning-model data.

## 7.2 SFT data: what good looks like

- **Correct and complete:** every response is something you would be proud to ship. One wrong answer teaches the model to be confidently wrong.
- **Diverse:** cover task types, domains, lengths, languages and difficulty. Cluster prompts by embedding and fill thin clusters.
- **Consistent style:** a written style guide (tone, formatting, when to ask clarifying questions, when to refuse) applied by all writers.
- **Honest about limits:** include examples where the right answer is “I don’t know”, a clarifying question, or a refusal of a harmful request, and examples of *not* refusing benign requests that look risky.
- **Formatted for training:** apply the model’s chat template exactly, and compute the loss only on response tokens, not on the prompt.

A typical record in JSON Lines:

```json
{"messages": [{"role": "system", "content": "You are a concise assistant."}, {"role": "user", "content": "Is 91 prime?"}, {"role": "assistant", "content": "No. 91 = 7 x 13."}], "source": "expert-v3", "license": "internal", "created": "2026-11-02"}
```

## 7.3 Preference data: collecting comparisons

Preferences are usually modeled with the Bradley-Terry model: the probability that response A beats response B is a logistic function of the difference in their latent rewards.

$$
P(A \succ B) = \sigma\big(r(A) - r(B)\big)
$$


Design choices that change the data:

- **Where responses come from.** Sample both responses from the current model (on-policy) for the most useful signal; comparing a strong model against a weak one teaches little.
- **Rating scheme.** Pairwise choice is easiest and most reliable; add a “tie” and a strength-of-preference scale; collect per-criterion ratings (helpfulness, honesty, harmlessness) when they conflict.
- **Rater expertise.** Raters must be able to verify correctness. For code, math, medicine or law, use domain experts or give raters tools such as execution and search.
- **AI feedback.** Datasets such as [UltraFeedback (Cui et al., 2023)](https://arxiv.org/abs/2310.01377) use a strong model as rater. This scales cheaply but imports the judge’s biases, including preference for its own style.

## 7.4 Known biases in preference data

- **Length bias.** Raters and reward models favor longer answers. [Singhal et al. (2023)](https://arxiv.org/abs/2310.03716) found that much of the reward improvement in several RLHF setups could be explained by increased length alone.
- **Sycophancy.** Raters prefer answers that agree with them. [Sharma et al. (2023)](https://arxiv.org/abs/2310.13548) showed that human preference data rewards sycophantic responses and that models trained on it learn the behavior.
- **Confident wrong answers.** Fluent, assertive text wins over hedged, correct text when raters cannot check facts.

Audit before training. This check measures how often the chosen response is longer:

```python
import numpy as np

def length_audit(pairs):
    diffs = np.array([len(p["chosen"].split()) - len(p["rejected"].split()) for p in pairs])
    return {"pairs": len(pairs),
            "chosen_longer_share": float(np.mean(diffs > 0)),
            "median_word_diff": float(np.median(diffs))}
```

On a balanced four-pair sample it returned a chosen-longer share of 0.5. On a real dataset, a share well above 0.5 combined with a large median difference suggests length is driving preferences; rebalance with pairs where the shorter answer wins, or control for length when training the reward model.

## 7.5 Data for reinforcement learning with verifiable rewards

When rewards come from checks (unit tests, exact-match answers, proof checkers), the data work shifts to the problems:

- **Verifier correctness:** a wrong answer key or weak test suite rewards wrong behavior. Audit keys and add adversarial tests.
- **Difficulty calibration:** problems the model always solves or never solves give no learning signal. Filter to the band where the current model sometimes succeeds, and refresh as it improves.
- **Reward hacking:** models exploit loopholes, such as editing tests or printing expected output. Sandbox execution and review samples of high-reward trajectories by hand.
- **Breadth:** math and code dominate because they are easy to check; deliberately build verifiable tasks in other domains.

## 7.6 Product feedback

Thumbs up and down, edits, regenerations and abandonment are cheap and plentiful. They are also biased toward vocal users, conflate many reasons for dissatisfaction, and can contain personal data. Use them to find failure clusters, then write proper training examples for those clusters, and check consent and privacy terms before training on any user content (Chapter 11).

## Summary

- Post-training data is small and decisive; correctness, diversity and consistent style beat volume.
- Preference data carries length, sycophancy and fluency biases; audit and rebalance before training.
- For verifiable-reward RL, the problems and verifiers are the dataset: check keys, calibrate difficulty, guard against reward hacking.

## Exercises

1. Write a one-page style guide for an assistant’s SFT data. Include five rules about when to ask a clarifying question.
2. Design a preference-collection task for code review comments. What tools must raters have?

## Reading list

- Ouyang et al. (2022), *Training language models to follow instructions with human feedback*.
- Zhou et al. (2023), *LIMA: Less Is More for Alignment*.
- Rafailov et al. (2023), *Direct Preference Optimization*.
- Lightman et al. (2023), *Let’s Verify Step by Step*.
- Singhal et al. (2023), *A Long Way to Go: Investigating Length Correlations in RLHF*.
- Sharma et al. (2023), *Towards Understanding Sycophancy in Language Models*.
