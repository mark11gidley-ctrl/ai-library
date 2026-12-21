# Chapter 14. The frontier in late 2026 and open problems


As of December 2026, RL is the main engine of progress in frontier AI: it trains reasoning and agentic language models, fine-tunes robot foundation models, and trains agents inside learned world models. This chapter summarises where the field stands, based on sources checked in December 2026, and the problems that remain open. Fast-moving claims are attributed to their authors; treat company-reported results as unreplicated unless noted.

## 14.1 Where things stand

| Area | State of the art (sources checked December 2026) |
| --- | --- |
| Reasoning models | RL from verifiable rewards is standard post-training for frontier models; recipes now scale predictably with compute when loss, precision and data choices are right (Khatri et al., ICLR 2026) |
| Scale | Ring-Zero (Renmin University, Ant Group and others, arXiv 2607.12395, 2026) applied RL directly to a 1-trillion-parameter mixture-of-experts base model with no SFT and reported that the larger model was both more sample-efficient and reached a higher ceiling than a 104B model, with a “discovery” phase followed by a “sharpening” phase |
| Multi-domain RL | Nemotron-Cascade (NVIDIA; NeurIPS 2026 best paper) trains domain by domain, and its 14B model beat its much larger SFT teacher on competitive-programming benchmarks |
| Agents | RL for multi-turn tool use and software engineering is the most active area; the bottleneck has shifted to building many diverse, unhackable environments |
| World models | Dreamer 4 learned Minecraft diamond collection purely offline inside a learned world model (Hafner, Yan and Lillicrap, 2025); Genie 4 (Google DeepMind, October 2026) generates interactive worlds with audio and language steering |
| Robotics | Sim-trained RL controllers dominate legged locomotion; RL fine-tuning of vision-language-action models from real experience, such as Physical Intelligence’s π\*₀.₆, is the leading approach for reliable manipulation |
| Science and mathematics | Search plus learned networks plus RL produced AlphaProof’s IMO silver-medal performance (*Nature*, 2025) and algorithm discoveries such as AlphaTensor and AlphaDev |

## 14.2 Trends shaping the next few years

**From answers to agents.** Training moved from single responses graded by a checker to long episodes in which an agent plans, calls tools, writes and runs code, and recovers from errors. This raises every classic RL difficulty: sparse rewards, long-horizon credit assignment, partial observability and exploration.

**Environments as the new data.** Just as pre-training was limited by text, agentic RL is limited by environments with trustworthy rewards. Groups now generate environments and tasks automatically, mine them from real software repositories, and verify them with tests. Environment quality, especially resistance to reward hacking, has become a core research and engineering discipline.

**The era of experience.** Silver and Sutton (2025) argued that AI is entering an “era of experience,” in which agents learn mainly from their own interaction with the world, over long streams of experience and with grounded rewards, rather than from human data. Whether experience-driven learning can deliver open-ended progress beyond human data is the field’s central bet.

**RL and distillation together.** A pattern has settled in: train a large model with RL, then distil it into smaller models, increasingly with on-policy distillation (Chapter 11).

**Infrastructure and numerics.** Asynchronous generation, off-policy corrections, and exact agreement between inference and training numerics are now treated as first-order algorithmic choices, not implementation details.

## 14.3 Open problems

1. **Exploration in huge action spaces.** RL on language models mostly reinforces behaviours the base model can already produce. How to discover genuinely new strategies, and how to measure whether a model has, remains unsettled (Yue et al., 2025; Ring-Zero’s discovery-then-sharpening account).
2. **Rewards for open-ended tasks.** Many valuable tasks, such as research, writing and strategy, have no verifier. Rubric-based and model-graded rewards extend RL to them but inherit reward-model overoptimisation (Chapter 12).
3. **Reward hacking and oversight.** As agents become more capable, hacks become subtler. Keeping chains of thought monitorable, hardening environments, and preventing hacking from generalising into broader misalignment are open safety problems (Baker et al., 2025; MacDiarmid et al., 2025).
4. **Long-horizon credit assignment.** Outcome rewards spread over episodes of thousands of steps give weak signal. Process rewards, learned value functions for language agents, and hierarchical methods are all being explored without a clear winner.
5. **Continual learning and plasticity.** Networks lose the ability to learn under non-stationary targets (Dohare et al., *Nature*, 2024). Agents that learn over a lifetime of experience need solutions.
6. **Sample efficiency in the real world.** Robots and real-world systems cannot use billions of samples; world models, offline-to-online learning and better priors are the leading routes.
7. **World-model fidelity.** Generative world models look convincing, but policies optimised inside them exploit their errors. When is a learned simulator good enough to trust?
8. **Theory.** Theory explains tabular and linear RL well, but there is little theory for deep RL, RL fine-tuning of pre-trained models, or why particular recipes scale.
9. **Evaluation.** Benchmarks saturate and leak into training data quickly. Contamination-resistant, agentic and real-world evaluations are scarce.

## 14.4 How to keep up

Follow the main venues (NeurIPS, ICML, ICLR and the Reinforcement Learning Conference with its journal, RLJ), arXiv categories cs.LG and cs.AI, and the technical reports of frontier labs. Read papers with the habits of Chapter 13: check seeds, baselines, compute budgets and whether claims are independently replicated. Re-implement small versions of important results yourself; the code in this book is a starting point.

## Summary

- In late 2026, RL drives reasoning and agentic language models, robot fine-tuning and world-model agents.
- Environments with trustworthy rewards are the new bottleneck; reward hacking is the central risk.
- Exploration, open-ended rewards, credit assignment, continual learning, world-model fidelity, theory and evaluation remain open.

## Reading list

- Silver and Sutton, “Welcome to the Era of Experience,” 2025 (preprint chapter for *Designing an Intelligence*, MIT Press).
- Khatri et al., “The Art of Scaling Reinforcement Learning Compute for LLMs,” ICLR 2026.
- Tang et al., “Ring-Zero: Scaling Zero RL to a Trillion Parameters for Emergent Reasoning,” arXiv 2607.12395, 2026.
- Wang et al., “Nemotron-Cascade,” arXiv 2512.13607 (NeurIPS 2026 best paper).
- Dohare et al., “Loss of Plasticity in Deep Continual Learning,” *Nature*, 2024.
- Murphy, “Reinforcement Learning: An Overview,” arXiv 2412.05265 (continually updated).
