# Part VII: Reinforcement learning


Reinforcement learning (RL) trains an agent to choose actions that maximize long-term reward through trial and error. Once a specialist niche for games and robotics, it is now central to LLM post-training, so every AI specialist needs its basics.

## 1. The framework

An RL problem is a Markov decision process (MDP): states s, actions a, transition probabilities p(s’ | s, a), rewards r and a discount factor γ between 0 and 1. A policy π(a | s) chooses actions. The goal is to maximize the expected discounted return G\_t = r\_\{t+1\} + γ r\_\{t+2\} + γ² r\_\{t+3\} + …

Value functions measure how good states and actions are under a policy, and they satisfy the Bellman equation:

$$
Q^{\pi}(s, a) = \mathbb{E}\big[ r + \gamma \, Q^{\pi}(s', a') \big], \qquad Q^{*}(s, a) = \mathbb{E}\big[ r + \gamma \max_{a'} Q^{*}(s', a') \big]
$$


**Key tensions**

- **Exploration versus exploitation:** try new actions to learn, or use what you know works.
- **Credit assignment:** which earlier action caused a reward that arrived much later?
- **Sample efficiency:** RL often needs far more interaction than supervised learning needs labelled examples.

## 2. Families of methods

| Family | Idea | Examples | Good for |
| --- | --- | --- | --- |
| Dynamic programming | Solve the Bellman equation with a known model | Value iteration, policy iteration | Small known MDPs; teaching |
| Value-based | Learn Q and act greedily | Q-learning, DQN (Mnih et al., Nature 2015; arXiv:1312.5602) | Discrete actions |
| Policy gradient | Directly adjust the policy toward higher return | REINFORCE (Williams, 1992), PPO (arXiv:1707.06347) | Continuous actions, LLM fine-tuning |
| Actor–critic | A policy plus a learned value baseline to cut variance | A2C/A3C (arXiv:1602.01783), SAC (arXiv:1801.01290) | Robotics and control |
| Model-based | Learn a model of the environment and plan with it | AlphaZero (arXiv:1712.01815), MuZero (arXiv:1911.08265), DreamerV3 (arXiv:2301.04104) | Games, sample efficiency |
| Offline RL | Learn from a fixed dataset without new interaction | CQL (arXiv:2006.04779), Decision Transformer (arXiv:2106.01345) | Healthcare, logged data |
| Imitation learning | Learn from demonstrations | Behaviour cloning, inverse RL | Robotics, driving |

**The policy gradient theorem** underlies PPO, GRPO and RLHF. With advantage estimate A\_t (how much better an action was than expected):

$$
\nabla_\theta J(\theta) = \mathbb{E}_{\pi_\theta}\Big[ \sum_t \nabla_\theta \log \pi_\theta(a_t \mid s_t) \, A_t \Big]
$$


PPO keeps each update small by clipping the probability ratio between new and old policies, which made policy gradients stable enough for wide use. Generalized advantage estimation (Schulman et al., arXiv:1506.02438) gives low-variance advantage estimates.

## 3. Landmark results

- **Atari from pixels** with DQN (2015).
- **Go:** AlphaGo (Silver et al., Nature 2016) and AlphaGo Zero, which learned without human games (Nature 2017).
- **StarCraft II** with AlphaStar (Nature 2019) and **Dota 2** with OpenAI Five (arXiv:1912.06680).
- **Science:** RL-designed matrix multiplication algorithms (AlphaTensor, Nature 2022) and faster sorting routines (AlphaDev, Nature 2023).
- **Language models:** RLHF made assistants helpful (2022); RL with verifiable rewards made reasoning models (2024–2025).

## 4. RL for language models

In LLM training the state is the prompt plus tokens so far, an action is the next token, and the reward usually arrives once at the end from a reward model, a verifier or a test suite. Practical issues include:

- **Reward hacking:** the policy exploits flaws in the reward, such as writing long answers a reward model likes or special-casing unit tests (Gao et al., *Scaling Laws for Reward Model Overoptimization*, arXiv:2210.10760).
- **KL regularization** to a reference model to prevent drift.
- **Group-based baselines** (GRPO) and leave-one-out estimators that avoid training a value network.
- **Environment design** for agents: realistic tasks, robust graders and sandboxes are now a significant engineering discipline.

## 5. Practical advice

- RL is fragile. Use established implementations (Stable-Baselines3, CleanRL, TRL for language models) before writing your own.
- Run several random seeds; single-seed RL results are often misleading (Henderson et al., *Deep Reinforcement Learning that Matters*, arXiv:1709.06560).
- Plot episode returns, policy entropy, KL to the reference and value loss; most bugs show up there.
- Start with simple environments (Gymnasium’s CartPole, MuJoCo tasks) before your real problem.

## Summary

- RL optimizes long-term reward through interaction, formalized as an MDP with value functions and the Bellman equation.
- Policy gradient methods, especially PPO and its group-based variants, connect classic RL to modern LLM training.
- Reward design and reward hacking are the main practical and safety concerns.

## Further reading

- Sutton and Barto, *Reinforcement Learning: An Introduction*, 2nd ed. (MIT Press, 2018; free online). The standard text.
- OpenAI *Spinning Up in Deep RL* (free online).
- David Silver’s UCL RL lectures and the Hugging Face Deep RL course (free online).
- Lambert, *Reinforcement Learning from Human Feedback* (rlhfbook.com).
