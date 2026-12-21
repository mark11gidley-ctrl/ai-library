# Chapter 9. Multi-agent reinforcement learning


When several learning agents share an environment, each one’s best behaviour depends on what the others do, and the others keep changing. Multi-agent RL (MARL) combines RL with game theory to handle this. It produced some of the field’s most famous results, in Go, poker, StarCraft II, Dota 2, Stratego and Diplomacy, and it is increasingly relevant as AI agents interact with each other.

## 9.1 Formal models

A **Markov game** (stochastic game; Shapley, 1953; Littman, 1994) generalises the MDP to n agents: each agent i picks action aⁱ, the joint action drives the transition, and each agent receives its own reward rⁱ(s, a¹, …, aⁿ). Important special cases:

| Setting | Rewards | Examples |
| --- | --- | --- |
| Fully cooperative | All agents share one reward | Robot teams, SMAC, Hanabi, Overcooked |
| Two-player zero-sum | r¹ = −r² | Chess, Go, heads-up poker, Stratego |
| General-sum (mixed) | Arbitrary | Negotiation, Diplomacy, traffic, markets |

With partial observability per agent, the cooperative case becomes a Dec-POMDP (Bernstein et al., 2002), which is NEXP-complete to solve exactly.

## 9.2 Solution concepts

There is no single “optimal policy” in a game. A **Nash equilibrium** is a joint policy in which no agent can gain by deviating alone. In two-player zero-sum games, Nash equilibria are interchangeable and guarantee the minimax value, so “solve the game” is well defined. In general-sum games there can be many equilibria with very different payoffs, and choosing among them is itself a coordination problem. **Correlated equilibria** and **coarse correlated equilibria** are weaker concepts that no-regret learners reach naturally. **Exploitability**, the total amount best responders could gain against a policy, is the standard progress measure in zero-sum games.

## 9.3 Why MARL is hard

- **Non-stationarity.** From each agent’s viewpoint, the environment changes as other agents learn, breaking the convergence guarantees of single-agent RL.
- **Credit assignment.** With a shared team reward, which agent’s action caused the outcome?
- **Cycling.** In games such as rock-paper-scissors, best-responding to the current opponent chases a moving target forever.
- **Equilibrium selection and generalisation.** A policy that works with the partners it trained with may fail with new partners, including humans.

The cycling problem is easy to see. Below, two agents play rock-paper-scissors against each other, each updating with multiplicative weights (the Hedge algorithm, a no-regret learner).

```python
import numpy as np

A = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], dtype=float)  # row player's payoff
eta, T = 0.1, 5000
w1, w2 = np.array([1.0, 2.0, 3.0]), np.ones(3)    # player 1 starts off-equilibrium
avg1 = np.zeros(3)
for t in range(1, T + 1):
    p, q = w1 / w1.sum(), w2 / w2.sum()
    avg1 += (p - avg1) / t
    w1 *= np.exp(eta * (A @ q))                    # payoff of each action against q
    w2 *= np.exp(eta * (-A.T @ p))                 # zero-sum: column player gets -A
    w1 /= w1.sum(); w2 /= w2.sum()
    if t in (10, 100, 5000):
        print(f"t={t:5d}  last iterate p = {np.round(p, 3)}  time-average = {np.round(avg1, 3)}")
```

Output:

```
t=   10  last iterate p = [0.18  0.339 0.481]  time-average = [0.171 0.335 0.494]
t=  100  last iterate p = [0.205 0.358 0.436]  time-average = [0.361 0.33  0.309]
t= 5000  last iterate p = [0. 1. 0.]  time-average = [0.328 0.333 0.339]
```

The current strategies spiral outward and end up nearly deterministic, the opposite of the equilibrium, while the time-averaged strategy converges to the Nash equilibrium (1/3, 1/3, 1/3). This is a general result: in two-player zero-sum games, the average strategies of no-regret learners converge to a Nash equilibrium. It is why counterfactual regret minimisation (CFR) and population methods track an average or a mixture of policies, not just the latest one.

## 9.4 Cooperative MARL

The dominant paradigm is **centralised training with decentralised execution** (CTDE): during training, a critic may use global state and all agents’ actions; at execution, each agent acts on its own observations.

- **Value factorisation.** VDN (Sunehag et al., 2018) writes the team Q as a sum of per-agent Qs; QMIX (Rashid et al., 2018) uses a monotonic mixing network, so each agent’s greedy action is consistent with the team’s greedy joint action.
- **Centralised critics.** MADDPG (Lowe et al., 2017) gives each agent a critic that sees everyone’s actions; COMA (Foerster et al., 2018) uses a counterfactual baseline that marginalises out one agent’s action to solve credit assignment.
- **Simple baselines win often.** MAPPO, plain PPO with a centralised value function and careful tuning, matched or beat specialised methods across standard benchmarks (Yu et al., 2022). Independent PPO, which ignores other agents entirely, is also surprisingly strong (de Witt et al., 2020).

## 9.5 Competitive MARL and self-play

**Self-play** trains an agent against copies of itself, producing an automatic curriculum: as the agent improves, so does its opponent. It powered TD-Gammon (Tesauro, 1995) and AlphaZero. Pure self-play against only the latest self can cycle or forget, so large systems train against populations:

- **Fictitious self-play** and **PSRO** (Lanctot et al., 2017) repeatedly add a best response to a meta-strategy mixture over a growing population.
- **AlphaStar** (Vinyals et al., *Nature*, 2019) reached Grandmaster level in StarCraft II with a league of main agents and “exploiters” whose job was to find weaknesses in the main agents.
- **OpenAI Five** (Berner et al., 2019) defeated the reigning Dota 2 world champions in April 2019 using PPO at massive scale, with 80% of games against the current self and 20% against past versions.

## 9.6 Imperfect-information games

In poker the optimal action depends on beliefs about hidden cards, so the value of a state depends on the policy that led to it. **Counterfactual regret minimisation** (Zinkevich, Johanson, Bowling and Piccione, 2007) minimises regret separately at each information set and converges to equilibrium in two-player zero-sum games. Libratus (Brown and Sandholm, *Science*, 2018) beat top professionals at heads-up no-limit Texas hold’em, and Pluribus (*Science*, 2019) beat professionals in six-player games. DeepNash (Perolat et al., *Science*, 2022) reached human expert level at Stratego with a model-free method called R-NaD, and Cicero (Meta FAIR, *Science*, 2022) reached human-level play in the negotiation game Diplomacy by combining a language model with strategic planning.

## 9.7 Mixed motives and emergent behaviour

In general-sum settings, independent learners often fall into poor equilibria, such as mutual defection in social dilemmas. Research directions include opponent shaping, where an agent accounts for how its behaviour changes others’ learning (LOLA; Foerster et al., 2018), and zero-shot coordination, which trains policies that work with unfamiliar partners (other-play; Hu, Lerer, Peysakhovich and Foerster, 2020). OpenAI’s hide-and-seek experiments (Baker et al., 2020) showed how multi-agent competition can produce a sequence of emergent strategies, including tool use, without any reward for those strategies.

## 9.8 Benchmarks and tools

PettingZoo (Terry et al., 2021) is the standard multi-agent API, analogous to Gymnasium. Common benchmarks include SMAC and the harder SMACv2 (Ellis et al., 2023) for cooperative StarCraft micromanagement, the Hanabi Learning Environment (Bard et al., 2020), Overcooked for human–AI coordination (Carroll et al., 2019), Melting Pot for social generalisation (Leibo et al., 2021), and OpenSpiel (Lanctot et al., 2019) for games and game-theoretic algorithms.

## Summary

- Markov games extend MDPs to many agents; Nash equilibria and exploitability replace optimality.
- Learning dynamics can cycle; averaging (no-regret learning, CFR) and populations (PSRO, leagues) fix this in zero-sum games.
- Cooperative MARL relies on centralised training with decentralised execution; MAPPO is a strong default.

## Exercises

1. Replace Hedge with plain best response (fictitious play without averaging) in the snippet. What happens?
2. Implement vanilla CFR for Kuhn poker using OpenSpiel and plot exploitability over iterations.
3. Construct a two-agent cooperative matrix game where VDN’s additive factorisation cannot represent the optimal joint Q, and check whether QMIX can.

## Reading list

- Albrecht, Christianos and Schäfer, *Multi-Agent Reinforcement Learning: Foundations and Modern Approaches* (MIT Press, 2024).
- Shoham and Leyton-Brown, *Multiagent Systems* (Cambridge University Press, 2009).
- Vinyals et al., “Grandmaster Level in StarCraft II using Multi-agent Reinforcement Learning,” *Nature*, 2019.
- Brown and Sandholm, “Superhuman AI for Multiplayer Poker,” *Science*, 2019.
- Yu et al., “The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games,” NeurIPS Datasets and Benchmarks, 2022.
