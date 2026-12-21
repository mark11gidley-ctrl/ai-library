# Chapter 4. Monte Carlo and temporal-difference learning


Without a model, the agent must learn from experience. Monte Carlo (MC) methods wait until the end of an episode and average actual returns; temporal-difference (TD) methods update after every step using their own current estimates. TD learning is arguably the most distinctive idea in RL (Sutton, 1988).

## 4.1 Monte Carlo prediction

To estimate V^π(s), run episodes with π and average the returns observed after visiting s. Every-visit MC uses all visits, first-visit MC only the first in each episode; both converge to V^π. As an incremental update with step size α:

$$
V(S_t) \leftarrow V(S_t) + \alpha \left[ G_t - V(S_t) \right]
$$


MC estimates are unbiased because G\_t is a true sample of the return, but they have high variance because G\_t sums many random rewards, and they need complete episodes.

For control, MC estimates Q(s, a) and improves the policy greedily, keeping exploration alive with ε-greedy action selection or exploring starts.

## 4.2 TD(0)

TD replaces the full return with a one-step bootstrapped target:

$$
V(S_t) \leftarrow V(S_t) + \alpha \left[ \underbrace{R_{t+1} + \gamma V(S_{t+1})}_{\text{TD target}} - V(S_t) \right], \qquad \delta_t = R_{t+1} + \gamma V(S_{t+1}) - V(S_t)
$$


The TD error δ\_t compares a prediction with a slightly better-informed prediction one step later. TD(0) learns online, works in continuing tasks, and has much lower variance than MC, at the cost of bias from the imperfect estimate V(S\_\{t+1\}). In the tabular case with suitably decaying step sizes it converges to V^π. Neuroscience found a striking parallel: phasic dopamine responses in the primate brain behave like TD errors (Schultz, Dayan and Montague, 1997).

A classic illustration of TD versus MC is batch training on a fixed dataset: batch MC finds the values that minimise squared error on observed returns, while batch TD finds the values of the maximum-likelihood Markov model of the data (the certainty-equivalence estimate). When the process really is Markov, TD’s answer generalises better.

## 4.3 n-step returns and TD(λ)

MC and TD(0) are the two ends of a spectrum. The n-step return bootstraps after n rewards:

$$
G_{t:t+n} = R_{t+1} + \gamma R_{t+2} + \dots + \gamma^{n-1} R_{t+n} + \gamma^n V(S_{t+n})
$$


The λ-return averages all n-step returns with weights (1 − λ)λ^(n−1):

$$
G_t^\lambda = (1 - \lambda) \sum_{n=1}^{\infty} \lambda^{n-1} G_{t:t+n}
$$


λ = 0 gives TD(0) and λ = 1 gives MC. TD(λ) implements this online with **eligibility traces**: a decaying memory e(s) of recently visited states, updated as e ← γλe + ∇V(S\_t), with every state then moved by αδ\_t e(s). The same bias–variance dial reappears as generalised advantage estimation (GAE) in Chapter 6, where λ ≈ 0.95 is the usual default.

## 4.4 On-policy control: SARSA

SARSA learns Q-values for the policy it is actually following, using the quintuple (S\_t, A\_t, R\_\{t+1\}, S\_\{t+1\}, A\_\{t+1\}):

$$
Q(S_t, A_t) \leftarrow Q(S_t, A_t) + \alpha \left[ R_{t+1} + \gamma Q(S_{t+1}, A_{t+1}) - Q(S_t, A_t) \right]
$$


With ε-greedy exploration whose ε decays to zero (the GLIE condition: greedy in the limit with infinite exploration), SARSA converges to Q\*. **Expected SARSA** replaces Q(S\_\{t+1\}, A\_\{t+1\}) with its expectation under the policy, which removes the variance from sampling A\_\{t+1\}.

## 4.5 Off-policy control: Q-learning

Q-learning (Watkins, 1989; Watkins and Dayan, 1992) uses the greedy target regardless of which action is taken next:

$$
Q(S_t, A_t) \leftarrow Q(S_t, A_t) + \alpha \left[ R_{t+1} + \gamma \max_{a'} Q(S_{t+1}, a') - Q(S_t, A_t) \right]
$$


It is a sampled version of value iteration on Q, so it learns Q\* while following any sufficiently exploratory behaviour policy. That off-policy property is what makes experience replay, and therefore DQN, possible.

## 4.6 Worked example: cliff walking

The cliff-walking task (Sutton and Barto, Example 6.6) is a 4×12 grid. The agent walks from the bottom-left to the bottom-right corner; each step costs −1, and stepping into the cliff along the bottom edge costs −100 and sends it back to the start.

```python
import numpy as np

ROWS, COLS = 4, 12
START, GOAL = (3, 0), (3, 11)
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def env_step(s, a):
    r = min(max(s[0] + MOVES[a][0], 0), ROWS - 1)
    c = min(max(s[1] + MOVES[a][1], 0), COLS - 1)
    if r == 3 and 0 < c < 11:                  # fell off the cliff
        return START, -100.0, False
    return (r, c), -1.0, (r, c) == GOAL

def eps_greedy(Q, s, eps, rng):
    if rng.random() < eps:
        return int(rng.integers(4))
    q = Q[s]
    return int(rng.choice(np.flatnonzero(q == q.max())))   # random tie-break

def train(method, episodes=500, alpha=0.5, eps=0.1, seed=0):
    rng = np.random.default_rng(seed)
    Q = np.zeros((ROWS, COLS, 4))
    returns = []
    for _ in range(episodes):
        s, G, done = START, 0.0, False
        a = eps_greedy(Q, s, eps, rng)
        while not done:
            s2, r, done = env_step(s, a)
            a2 = eps_greedy(Q, s2, eps, rng)
            nxt = Q[s2][a2] if method == "sarsa" else Q[s2].max()
            target = r + (0.0 if done else nxt)
            Q[s][a] += alpha * (target - Q[s][a])
            s, a, G = s2, a2, G + r
        returns.append(G)
    return np.mean(returns[-100:])

for m in ["sarsa", "q"]:
    avg = np.mean([train(m, seed=k) for k in range(10)])
    print(f"{m:>5}: average return over last 100 episodes = {avg:6.1f}")
```

Output:

```
sarsa: average return over last 100 episodes =  -25.6
    q: average return over last 100 episodes =  -54.6
```

The result looks paradoxical: Q-learning learns the optimal path, right along the cliff edge, yet earns less while learning. Because it still explores with ε = 0.1, random steps on that path sometimes drop it into the cliff. SARSA evaluates the exploring policy it actually follows, so it learns a safer route one or two rows up. This is the clearest demonstration of the difference between on-policy and off-policy learning, and it previews a theme of safe RL: the best policy in theory may not be the best policy to follow while still learning.

## 4.7 Maximisation bias and Double Q-learning

The max in Q-learning’s target is biased upward when estimates are noisy: the maximum of noisy estimates overestimates the maximum of the true values. Double Q-learning (van Hasselt, 2010) keeps two tables, using one to choose the argmax action and the other to evaluate it. The idea carries over to deep RL as Double DQN in Chapter 5 and the clipped double-Q trick in TD3 and SAC in Chapter 6.

## Summary

- MC uses complete returns: unbiased, high variance, episodic only. TD bootstraps from current estimates: biased, low variance, fully online.
- n-step returns and TD(λ) interpolate between the two; eligibility traces implement TD(λ) efficiently.
- SARSA is on-policy, Q-learning is off-policy; the cliff-walking example shows why the difference matters during learning.

## Exercises

1. Add Expected SARSA to the cliff-walking code and compare all three methods across several values of α.
2. Implement n-step SARSA and plot the average return for n = 1, 2, 4, 8.
3. Construct a two-state example in which Q-learning’s maximisation bias leads to a wrong action, then fix it with Double Q-learning.

## Reading list

- Sutton, “Learning to Predict by the Methods of Temporal Differences,” *Machine Learning*, 1988.
- Watkins and Dayan, “Q-learning,” *Machine Learning*, 1992.
- Rummery and Niranjan, “On-line Q-learning Using Connectionist Systems,” Cambridge University technical report, 1994 (origin of SARSA).
- Sutton and Barto (2018), Chapters 5, 6, 7 and 12.
- Schultz, Dayan and Montague, “A Neural Substrate of Prediction and Reward,” *Science*, 1997.
