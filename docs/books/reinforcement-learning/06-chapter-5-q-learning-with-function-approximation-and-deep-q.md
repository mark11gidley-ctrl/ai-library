# Chapter 5. Q-learning with function approximation and deep Q-networks


Deep Q-networks (DQN) showed in 2015 that one algorithm with one set of hyperparameters could learn dozens of Atari games from pixels (Mnih et al., 2015). This chapter explains why combining Q-learning with neural networks is hard, which tricks made it work, and how the line of improvements culminated in Rainbow and beyond.

## 5.1 Function approximation

A table cannot store values for images or continuous states, so we approximate Q(s, a) ≈ Q\_θ(s, a) with parameters θ. Semi-gradient Q-learning minimises the squared TD error while treating the target as a constant:

$$
L(\theta) = \mathbb{E}\left[\left(y - Q_\theta(s, a)\right)^2\right], \qquad y = r + \gamma \max_{a'} Q_\theta(s', a') \;\; \text{(no gradient through } y\text{)}
$$


It is “semi” gradient because the target also depends on θ but we do not differentiate through it. The update is not the gradient of any fixed objective, which is the root of the instability discussed next.

## 5.2 The deadly triad

Sutton and Barto (2018, Section 11.3) identify three ingredients that together can make value estimates diverge: **function approximation**, **bootstrapping** and **off-policy training**. Any two are safe; all three are not. Baird’s counterexample (Baird, 1995) shows divergence even with a linear approximator that can represent the true values exactly.

```python
import numpy as np

# Baird's counterexample: 7 states, 8 weights, all rewards zero,
# so the true value of every state is 0 and w = 0 is a perfect solution.
X = np.zeros((7, 8))
for i in range(6):
    X[i, i], X[i, 7] = 2.0, 1.0      # upper states: v = 2*w_i + w_8
X[6, 6], X[6, 7] = 1.0, 2.0          # lower state:  v = w_7 + 2*w_8
gamma, alpha = 0.99, 0.01
w = np.array([1, 1, 1, 1, 1, 1, 10, 1], dtype=float)

for sweep in range(1, 1001):
    v = X @ w
    td_err = 0.0 + gamma * v[6] - v          # target policy always goes to the lower state
    w += alpha * (X.T @ td_err) / 7          # states weighted uniformly by the behaviour policy
    if sweep in (1, 10, 100, 1000):
        print(f"sweep {sweep:4d}: |w| = {np.linalg.norm(w):.3e}")
```

Output:

```
sweep    1: |w| = 1.037e+01
sweep   10: |w| = 1.061e+01
sweep  100: |w| = 1.683e+01
sweep 1000: |w| = 4.369e+02
```

The weights grow without bound even though these are exact expected updates with no sampling noise. Gradient-TD methods such as GTD2 and TDC (Sutton et al., 2009) fix this with true gradient objectives, but deep RL practice took a more empirical route.

## 5.3 DQN

DQN tamed the triad with two engineering ideas:

1. **Experience replay.** Store transitions (s, a, r, s′, done) in a large buffer (1 million in the original work) and train on random minibatches. This breaks the strong correlation between consecutive samples and reuses each transition many times (Lin, 1992).
2. **Target network.** Compute targets with a frozen copy θ⁻ of the network, synchronised every C steps (10,000 in the original). The regression target then stays fixed for a while, which turns each phase into an ordinary supervised problem.

Other details mattered too: preprocessing frames to 84×84 greyscale and stacking 4 frames to restore the Markov property, clipping rewards to \[−1, 1\], the Huber loss instead of squared error, and ε annealed from 1.0 to 0.1. PyTorch-style pseudocode of the core update:

```python
# PyTorch-style pseudocode, not executed here
s, a, r, s2, done = buffer.sample(batch_size=32)
with torch.no_grad():
    y = r + gamma * (1 - done) * target_net(s2).max(dim=1).values
q = online_net(s).gather(1, a.unsqueeze(1)).squeeze(1)
loss = F.smooth_l1_loss(q, y)                  # Huber loss
optimizer.zero_grad(); loss.backward(); optimizer.step()
if step % C == 0:
    target_net.load_state_dict(online_net.state_dict())
```

Many modern implementations replace hard target updates with **Polyak averaging**, θ⁻ ← τθ + (1 − τ)θ⁻ with τ around 0.005.

## 5.4 The DQN family

| Improvement | Idea | Paper |
| --- | --- | --- |
| Double DQN | Online network picks argmax action, target network evaluates it; reduces overestimation | van Hasselt, Guez and Silver, 2016 |
| Prioritised replay | Sample transitions with probability proportional to TD error, with importance weights to correct bias | Schaul et al., 2016 |
| Dueling networks | Separate streams for V(s) and A(s, a), recombined as Q = V + A − mean(A) | Wang et al., 2016 |
| Multi-step targets | Use n-step returns in the target | Sutton, 1988; used in Rainbow |
| Distributional RL (C51) | Learn the full distribution of returns over 51 atoms instead of its mean | Bellemare, Dabney and Munos, 2017 |
| Noisy nets | Learned parametric noise in weights replaces ε-greedy exploration | Fortunato et al., 2018 |
| Rainbow | All six combined; each contributes, prioritised replay and multi-step most | Hessel et al., 2018 |

The Double DQN target, the most widely adopted fix, is

$$
y = r + \gamma \, Q_{\theta^-}\!\left(s', \arg\max_{a'} Q_\theta(s', a')\right)
$$


## 5.5 Distributional RL

Instead of the expected return, distributional methods learn the random return Z(s, a) itself, which satisfies a distributional Bellman equation Z(s, a) = R + γZ(S′, A′) in distribution. C51 represents Z with a fixed categorical support; QR-DQN (Dabney et al., 2018) learns quantiles with a quantile-regression loss; IQN (Dabney et al., 2018) samples quantile fractions. Learning the whole distribution acts as a powerful auxiliary task and enables risk-sensitive policies, such as acting on a lower quantile in safety-critical settings.

## 5.6 Beyond Atari: scale and sample efficiency

Distributed agents such as Ape-X (Horgan et al., 2018) and R2D2 (Kapturowski et al., 2019) ran many actors feeding one learner; Agent57 (Badia et al., 2020) was the first agent to exceed the human baseline on all 57 Atari games. At the other extreme, the Atari 100k benchmark (100,000 environment steps, about two hours of play) drives sample-efficiency research. BBF (Schwarzer et al., 2023) reached super-human median scores there by scaling the network while periodically resetting parts of it, a response to the **loss of plasticity** that networks suffer when trained on non-stationary targets (Nikishin et al., 2022; Dohare et al., 2024).

Discrete-action value methods remain the right default when the action space is small and discrete and replay is cheap; for continuous actions, see the actor-critic methods of Chapter 6.

## Summary

- Function approximation, bootstrapping and off-policy learning together can diverge (the deadly triad); Baird’s counterexample proves it.
- DQN stabilises training with experience replay and a target network; Huber loss, frame stacking and reward clipping also matter.
- Double DQN, prioritised replay, dueling heads, n-step returns, distributional values and noisy nets combine into Rainbow.

## Exercises

1. Show that the expected update in Baird’s counterexample has an unstable linear-system matrix by computing its eigenvalues.
2. Implement linear Q-learning with tile coding on Mountain Car (Gymnasium) and compare with a two-layer network.
3. Derive the projection step in C51 that maps the shifted, scaled distribution back onto the fixed support.

## Reading list

- Mnih et al., “Human-level Control through Deep Reinforcement Learning,” *Nature*, 2015.
- van Hasselt, Guez and Silver, “Deep Reinforcement Learning with Double Q-learning,” AAAI 2016.
- Hessel et al., “Rainbow: Combining Improvements in Deep Reinforcement Learning,” AAAI 2018.
- Bellemare, Dabney and Rowland, *Distributional Reinforcement Learning* (MIT Press, 2023).
- Baird, “Residual Algorithms: Reinforcement Learning with Function Approximation,” ICML 1995.
