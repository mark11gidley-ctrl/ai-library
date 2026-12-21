# Chapter 7. Model-based RL and world models


Model-based RL learns a model of the environment and uses it to plan, to generate synthetic experience, or both. It is the most sample-efficient family of methods and the basis of the strongest game-playing systems, from AlphaZero to MuZero, and of agents trained entirely inside learned world models.

## 7.1 What a model is

A model predicts the consequences of actions: a transition model p̂(s′ ∣ s, a) and a reward model r̂(s, a). It may be known exactly (board games, physics simulators) or learned from data. Learned models are used in three main ways:

1. **Background planning.** Generate imagined transitions and train a model-free learner on them (Dyna, MBPO, Dreamer).
2. **Decision-time planning.** Search over imagined futures before each action (Monte Carlo tree search in AlphaZero and MuZero; model-predictive control in TD-MPC).
3. **Representation learning.** Predicting the future is a rich training signal that shapes the agent’s internal state, even when the model is not used for planning.

## 7.2 Dyna: a tested example

Dyna-Q (Sutton, 1991) interleaves real Q-learning updates with n planning updates replayed from a learned table model. On the 6×9 maze of Sutton and Barto (Figure 8.2), with reward 1 at the goal and γ = 0.95:

```python
import numpy as np

ROWS, COLS, START, GOAL = 6, 9, (2, 0), (0, 8)
WALLS = {(1, 2), (2, 2), (3, 2), (4, 5), (0, 7), (1, 7), (2, 7)}
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def step(s, a):
    r, c = s[0] + MOVES[a][0], s[1] + MOVES[a][1]
    if not (0 <= r < ROWS and 0 <= c < COLS) or (r, c) in WALLS:
        r, c = s
    return (r, c), float((r, c) == GOAL), (r, c) == GOAL

def dyna_q(n_plan, episodes=50, alpha=0.1, gamma=0.95, eps=0.1, seed=0):
    rng = np.random.default_rng(seed)
    Q, model, lengths = np.zeros((ROWS, COLS, 4)), {}, []
    for _ in range(episodes):
        s, done, n = START, False, 0
        while not done:
            q = Q[s]
            a = int(rng.integers(4)) if rng.random() < eps else int(rng.choice(np.flatnonzero(q == q.max())))
            s2, r, done = step(s, a)
            Q[s][a] += alpha * (r + gamma * (0 if done else Q[s2].max()) - Q[s][a])
            model[(s, a)] = (r, s2, done)            # learn a deterministic model
            keys = list(model)
            for _ in range(n_plan):                  # planning on simulated experience
                ps, pa = keys[rng.integers(len(keys))]
                pr, ps2, pd = model[(ps, pa)]
                Q[ps][pa] += alpha * (pr + gamma * (0 if pd else Q[ps2].max()) - Q[ps][pa])
            s, n = s2, n + 1
        lengths.append(n)
    return lengths

for n in [0, 5, 50]:
    L = np.mean([dyna_q(n, seed=k) for k in range(10)], axis=0)
    print(f"n={n:2d}: episode 2 length = {L[1]:6.1f}, mean of episodes 10-50 = {L[9:].mean():5.1f}")
```

Output:

```
n= 0: episode 2 length =  605.0, mean of episodes 10-50 =  40.0
n= 5: episode 2 length =  186.3, mean of episodes 10-50 =  16.4
n=50: episode 2 length =   40.0, mean of episodes 10-50 =  17.4
```

With 50 planning steps the agent nearly solves the maze after a single real episode, where pure Q-learning still wanders for 605 steps. The shortest path is 14 steps; the remaining gap comes from ε-greedy exploration.

## 7.3 The central difficulty: model error

With function approximation, models are imperfect, and a policy optimised against a model will find and exploit its errors, the same way an optimiser exploits a flawed reward function. Compounding error makes long imagined rollouts unreliable. The standard defences are:

- **Short rollouts from real states.** MBPO (Janner, Fu, Zhang and Levine, 2019) branches imagined rollouts of only 1 to 5 steps from states in the replay buffer and proves a bound that trades rollout length against model error.
- **Uncertainty-aware models.** PETS (Chua, Calandra, McAllister and Levine, 2018) uses an ensemble of probabilistic networks and plans with trajectory sampling; disagreement between ensemble members flags unreliable predictions.
- **Value-equivalent models.** Learn a model that only needs to predict what matters for planning, namely rewards, values and policies, rather than every pixel (Grimm, Barreto, Singh and Silver, 2020). MuZero takes this route.

## 7.4 Planning with search: AlphaZero and MuZero

**AlphaGo** (Silver et al., 2016) combined policy and value networks with Monte Carlo tree search (MCTS) and defeated a world-champion Go player. **AlphaZero** (Silver et al., 2018) removed human data entirely and mastered chess, shogi and Go by self-play. Each move, MCTS runs simulations guided by the PUCT rule, which picks the child maximising Q(s, a) + c · P(s, a) √(N(s)) / (1 + N(s, a)), where P is the network’s prior and N counts visits. The network is then trained to predict the search’s visit distribution (a policy-improvement operator) and the game outcome.

**MuZero** (Schrittwieser et al., 2020) learned its own latent model, so it could plan in Atari games whose rules were unknown, while matching AlphaZero in board games. It has three learned functions: a representation h mapping observations to a latent state, a dynamics function g predicting the next latent state and reward, and a prediction function f outputting policy and value. Training unrolls g for K steps (K = 5) and matches predicted rewards, values and policies to observed rewards, n-step value targets and MCTS visit distributions. No pixel reconstruction is required. Follow-ups include Sampled MuZero for large action spaces (Hubert et al., 2021), EfficientZero for sample efficiency (Ye et al., 2021), and Gumbel MuZero for planning with few simulations (Danihelka et al., 2022).

The same template of learned network plus search has since solved problems far from games: AlphaTensor discovered faster matrix-multiplication algorithms (Fawzi et al., 2022), AlphaDev found faster sorting routines (Mankowitz et al., 2023), and AlphaProof reached silver-medal standard on the 2024 International Mathematical Olympiad by combining RL with the Lean proof assistant (Hubert et al., *Nature*, 2025).

## 7.5 Learning inside world models: the Dreamer line

Ha and Schmidhuber (2018) showed that an agent could learn a controller inside a learned “dream” of a game. The Dreamer series turned this into a general algorithm:

- **Recurrent state-space model (RSSM).** PlaNet (Hafner et al., 2019) introduced a latent model with both a deterministic recurrent path and stochastic latent variables, trained as a sequential variational autoencoder.
- **Actor-critic in imagination.** DreamerV1 (Hafner et al., 2020) trained policy and value networks entirely on imagined latent trajectories, backpropagating value gradients through the model. DreamerV2 (2021) used discrete latents and reached human-level Atari.
- **One configuration for everything.** DreamerV3 (Hafner, Pasukonis, Ba and Lillicrap; published in *Nature*, 2025) used fixed hyperparameters across more than 150 tasks, with robustness tricks such as symlog prediction, free bits and return normalisation by percentiles. It was the first algorithm to collect diamonds in Minecraft from scratch without human data or curricula.
- **Scalable world models.** Dreamer 4 (Hafner, Yan and Lillicrap, arXiv, September 2025) trained a transformer world model fast enough for real-time interactive inference on one GPU and learned to obtain Minecraft diamonds purely from offline data, without environment interaction, using about 100 times less data than OpenAI’s VPT agent (Baker et al., 2022) according to its authors.

## 7.6 Model-predictive control and TD-MPC

Model-predictive control (MPC) re-plans at every step: optimise a short action sequence in the model, execute the first action, repeat. TD-MPC (Hansen, Wang and Su, 2022) and TD-MPC2 (Hansen, Su and Wang, 2024) plan in a learned latent space with the MPPI trajectory optimiser and bootstrap beyond the planning horizon with a learned Q-function. TD-MPC2 trained a single 317-million-parameter agent across 80 continuous-control tasks.

## 7.7 Generative world models

Video-generation models trained on internet-scale data are increasingly framed as interactive world models. DeepMind’s Genie 3 (August 2025) generated navigable 3D worlds in real time from text prompts, and Genie 4 (announced 27 October 2026) added native audio and real-time language steering, with access limited to testers at announcement. These systems can, in principle, provide unlimited training environments for embodied agents; DeepMind’s announcements describe that goal, but the published Genie 4 material does not report RL agents trained in it, and whether such models are faithful enough for reliable policy learning remains an open question (Chapter 14).

## Summary

- Models enable planning, synthetic experience and better representations; they buy sample efficiency at the price of model error.
- Short branched rollouts, ensembles and value-equivalent models limit the damage from model error.
- AlphaZero and MuZero pair learned networks with tree search; Dreamer and TD-MPC learn policies inside latent world models.

## Exercises

1. Change the Dyna-Q maze halfway through training by opening a shortcut. Does the agent find it? Implement Dyna-Q+ with an exploration bonus for long-untried actions (Sutton and Barto, Section 8.3).
2. Implement MCTS with UCT for tic-tac-toe and measure win rate against a random player as simulations increase.
3. Derive the MBPO bound’s dependence on rollout length k and explain why short rollouts are preferred.

## Reading list

- Sutton, “Dyna, an Integrated Architecture for Learning, Planning, and Reacting,” *SIGART Bulletin*, 1991.
- Silver et al., “A General Reinforcement Learning Algorithm that Masters Chess, Shogi, and Go through Self-Play,” *Science*, 2018.
- Schrittwieser et al., “Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model,” *Nature*, 2020.
- Hafner, Pasukonis, Ba and Lillicrap, “Mastering Diverse Control Tasks through World Models,” *Nature*, 2025 (arXiv 2301.04104).
- Hafner, Yan and Lillicrap, “Training Agents Inside of Scalable World Models,” arXiv 2509.24527, 2025.
- Moerland, Broekens, Plaat and Jonker, “Model-based Reinforcement Learning: A Survey,” *Foundations and Trends in Machine Learning*, 2023.
