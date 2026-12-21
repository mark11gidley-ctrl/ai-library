# Chapter 13. Practical RL: debugging, evaluation, environments and tooling


Deep RL is notoriously fragile: the same algorithm can succeed or fail depending on seeds, implementation details and hyperparameters (Henderson et al., 2018). This chapter collects the practices that separate working projects from failed ones.

## 13.1 Before you train anything

1. **Ask whether you need RL.** If you have good demonstrations, try behaviour cloning first. If decisions do not affect future states, use a contextual bandit (Chapter 1). If a model is known and small, use planning (Chapters 3 and 7).
2. **Write the environment carefully.** Check observation and action spaces, termination versus truncation, reward scale, and determinism under a fixed seed. Most “algorithm bugs” are environment bugs.
3. **Start from a trusted implementation.** Single-file implementations in CleanRL (Huang et al., 2022) or the modular Stable-Baselines3 (Raffin et al., 2021) reproduce published results; reimplementing PPO from a paper alone usually misses crucial details.
4. **Get a baseline on an easy task.** Confirm your pipeline solves CartPole or Pendulum before moving to your real problem.

## 13.2 A debugging checklist

| Symptom | Likely causes | What to check |
| --- | --- | --- |
| Return never improves | Reward bug, wrong sign, observations not reaching the network, learning rate far off | Train on a trivial version of the task; overfit one batch; print a few transitions by hand |
| Learns, then collapses | Step size too large, value targets exploding, entropy collapse, plasticity loss | Track KL between successive policies, value loss, entropy and gradient norms |
| Value loss grows without bound | Deadly triad, missing done masks, reward scale too large | Clip or normalise rewards; check terminal handling; use target networks |
| Good training return, poor evaluation | Evaluating with exploration noise or without the same observation normalisation | Use deterministic or mean actions; save and load normaliser statistics |
| Wildly different results across seeds | High variance is normal in RL | Run at least 5 to 10 seeds; report intervals, not best runs |
| Policy finds a strange shortcut | Reward hacking or environment exploit | Watch videos of episodes; see Chapter 12 |

The single most valuable habit is to **look at your agent**: record videos or transcripts of episodes regularly, not just reward curves.

## 13.3 What to log

For any policy-gradient method, log episode return and length, policy entropy, approximate KL divergence between old and new policy, clip fraction (PPO), value loss and explained variance of the value function, gradient norm, learning rate, and environment steps per second. For value-based methods, add mean Q-values (a steady climb beyond plausible returns signals overestimation) and TD-error statistics. For language-model RL, add response length, reward broken down by component, KL to the reference model, and the fraction of groups with zero reward variance.

## 13.4 Hyperparameters that matter most

| Algorithm | Highest-impact settings | Sensible starting points |
| --- | --- | --- |
| PPO | Learning rate, rollout length × number of environments, epochs per batch, clip ε, GAE λ, entropy coefficient | lr 3e-4 annealed, ε 0.2, λ 0.95, γ 0.99, 4 to 10 epochs, advantage normalisation on |
| SAC | Learning rate, batch size, target entropy, update-to-data ratio | lr 3e-4, batch 256, τ 0.005, target entropy −dim(A), auto-tuned α |
| DQN | Learning rate, target update period, replay size, ε schedule, n-step | Adam lr 1e-4 to 6.25e-5, replay 1M, 3-step returns, Double DQN on |
| GRPO-style LM RL | Learning rate, group size, KL coefficient, clipping bounds, max response length | Small lr (around 1e-6), group 8 to 16, verify zero-variance filtering |

Always normalise observations (running mean and variance), and either normalise or scale rewards so returns are of order 1 to 100.

## 13.5 Evaluating fairly

Agarwal et al. (2021) showed that many published RL comparisons were statistically unreliable because they used few seeds and point estimates. Their recommendations, implemented in the `rliable` library, are now standard:

- Report the **interquartile mean** (IQM) across runs and tasks rather than the mean or median.
- Show **stratified bootstrap confidence intervals**.
- Plot **performance profiles**, the fraction of runs above each score threshold.
- Use enough seeds; five is a minimum, more for noisy tasks.

Also separate training and evaluation environments where generalisation matters (procedurally generated levels such as Procgen; Cobbe et al., 2020), use sticky actions in Atari to prevent memorising action sequences (Machado et al., 2018), and report environment steps and wall-clock time together.

## 13.6 Environments

| Environment suite | Domain | Notes |
| --- | --- | --- |
| Gymnasium (Towers et al., 2024) | Classic control, Box2D, MuJoCo, Atari via ALE | The standard single-agent API, maintained by the Farama Foundation |
| DeepMind Control Suite (Tassa et al., 2018) | Continuous control | Common benchmark for SAC, DreamerV3 and TD-MPC |
| Arcade Learning Environment (Bellemare et al., 2013) | 57 Atari games | Use version 5 settings with sticky actions |
| Procgen; Craftax (Matthews et al., 2024) | Procedurally generated games | Tests generalisation; Craftax runs entirely in JAX |
| NetHack Learning Environment (Küttler et al., 2020) | Roguelike game | Extremely long horizons, still far from solved |
| Meta-World (Yu et al., 2020) | Robot manipulation | Multi-task and meta-RL |
| Isaac Lab, MuJoCo Playground, Brax | GPU-parallel robotics | Thousands of environments per GPU (Chapter 10) |
| PettingZoo, OpenSpiel | Multi-agent and games | See Chapter 9 |
| Minari, OGBench | Offline datasets | See Chapter 8 |

## 13.7 Libraries and infrastructure

- **Reference implementations:** CleanRL (readable single files), Stable-Baselines3 (reliable, documented), TorchRL (composable PyTorch components; Bou et al., 2024), Tianshou.
- **JAX for speed:** writing both environment and agent in JAX and compiling the whole training loop can run thousands of times faster than CPU-bound pipelines on small tasks (Lu et al., 2022, PureJaxRL); Gymnax, Brax and Craftax provide JAX environments.
- **Vectorised environments:** EnvPool (Weng et al., 2022) and Gymnasium’s vector API run many environments in parallel.
- **Distributed RL:** Ray RLlib for clusters; actor–learner architectures such as IMPALA with V-trace off-policy correction (Espeholt et al., 2018).
- **Language-model RL:** Hugging Face TRL, OpenRLHF and veRL (Chapter 11).
- **Experiment tracking:** Weights & Biases, TensorBoard or MLflow; log configuration and code version with every run.

## 13.8 A minimal Gymnasium loop

Every modern environment follows the same interface. The skeleton below needs `pip install gymnasium` (not executed here, because the book’s test environment had only NumPy):

```python
import gymnasium as gym

env = gym.make("CartPole-v1")
obs, info = env.reset(seed=0)
total = 0.0
for t in range(500):
    action = env.action_space.sample()            # replace with your policy
    obs, reward, terminated, truncated, info = env.step(action)
    total += reward
    if terminated or truncated:                   # terminated: true end; truncated: time limit
        print(f"episode return {total}")
        obs, info = env.reset()
        total = 0.0
env.close()
```

Remember the distinction the API makes explicit: bootstrap from the next state’s value when an episode is **truncated** by a time limit, but not when it is **terminated** by reaching a true end state.

## Summary

- Most failures are environment or implementation bugs; start from trusted code and easy tasks, and watch your agent.
- Log entropy, KL, value loss and explained variance, not just return.
- Evaluate with many seeds, interquartile means and bootstrap confidence intervals.

## Exercises

1. Introduce a deliberate bug into a CleanRL PPO script (for example, wrong done masking) and identify it using only the logged diagnostics.
2. Compare PPO on CartPole across 10 seeds and report IQM with 95% confidence intervals using `rliable`.
3. Port a NumPy environment from earlier in this book to JAX and measure the speed-up when running 1,024 copies in parallel.

## Reading list

- Henderson et al., “Deep Reinforcement Learning that Matters,” AAAI 2018.
- Agarwal, Schwarzer, Castro, Courville and Bellemare, “Deep Reinforcement Learning at the Edge of the Statistical Precipice,” NeurIPS 2021.
- Engstrom et al., “Implementation Matters in Deep Policy Gradients: A Case Study on PPO and TRPO,” ICLR 2020.
- Huang et al., “CleanRL: High-quality Single-file Implementations of Deep Reinforcement Learning Algorithms,” *JMLR*, 2022.
- Raffin et al., “Stable-Baselines3: Reliable Reinforcement Learning Implementations,” *JMLR*, 2021.
- Andrychowicz et al., “What Matters in On-Policy Reinforcement Learning? A Large-Scale Empirical Study,” ICLR 2021.
