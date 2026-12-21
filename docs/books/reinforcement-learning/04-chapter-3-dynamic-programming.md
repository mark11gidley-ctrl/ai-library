# Chapter 3. Dynamic programming


Dynamic programming (DP) computes optimal policies exactly when the full model p(s′, r ∣ s, a) is known. Real problems rarely give us the model, but every learning method in this book can be read as an approximation of a DP algorithm using samples instead of expectations.

## 3.1 Policy evaluation

To compute V^π, turn the Bellman expectation equation into an update rule and sweep over states:

$$
V_{k+1}(s) \leftarrow \sum_a \pi(a \mid s) \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma V_k(s') \right]
$$


Because the Bellman expectation operator is a γ-contraction, V\_k converges to V^π from any initial guess. Updating V in place, so later states in a sweep use already-updated values, usually converges faster; this is the Gauss–Seidel variant.

## 3.2 Policy improvement

Given V^π, define a new greedy policy π′(s) = argmax\_a Q^π(s, a). The **policy improvement theorem** says π′ is at least as good as π everywhere. The proof unrolls one step at a time:

$$
V^\pi(s) \le Q^\pi(s, \pi'(s)) = \mathbb{E}\left[R_{t+1} + \gamma V^\pi(S_{t+1}) \mid S_t = s, A_t = \pi'(s)\right] \le \mathbb{E}_{\pi'}\left[R_{t+1} + \gamma Q^\pi(S_{t+1}, \pi'(S_{t+1})) \mid S_t = s\right] \le \dots \le V^{\pi'}(s)
$$


If π′ is no better than π, then V^π already satisfies the Bellman optimality equation, so π is optimal.

## 3.3 Policy iteration and value iteration

**Policy iteration** alternates full evaluation and greedy improvement. A finite MDP has finitely many deterministic policies and each step strictly improves until optimal, so it terminates, typically in very few iterations.

**Value iteration** truncates evaluation to a single sweep and folds the max into it:

$$
V_{k+1}(s) \leftarrow \max_a \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma V_k(s') \right]
$$


This is just repeated application of the Bellman optimality operator, so it converges to V\* at rate γ^k. A useful stopping rule: if ‖V\_\{k+1\} − V\_k‖\_∞ < ε(1 − γ)/(2γ), the greedy policy is ε-optimal (Williams and Baird, 1993).

Both are special cases of **generalised policy iteration** (GPI): any interleaving of making the value consistent with the policy and making the policy greedy with respect to the value. Almost every RL algorithm, from Q-learning to PPO, is a form of GPI.

## 3.4 Worked example: value iteration on a gridworld

A 4×4 grid, start anywhere, goal in the bottom-right corner (terminal), reward −1 per step, moves off the edge leave the agent in place, γ = 1.

```python
import numpy as np

N, GAMMA = 4, 1.0
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # up, down, left, right
S, GOAL = N * N, N * N - 1

def step(s, a):
    if s == GOAL:
        return s, 0.0
    r, c = divmod(s, N)
    dr, dc = ACTIONS[a]
    r2, c2 = min(max(r + dr, 0), N - 1), min(max(c + dc, 0), N - 1)
    return r2 * N + c2, -1.0

def q_values(V, s):
    return [rew + GAMMA * V[s2] for s2, rew in (step(s, a) for a in range(4))]

def value_iteration(theta=1e-8):
    V, sweeps = np.zeros(S), 0
    while True:
        delta = 0.0
        for s in range(S):
            v_new = max(q_values(V, s))
            delta = max(delta, abs(v_new - V[s]))
            V[s] = v_new                        # in-place (Gauss-Seidel) update
        sweeps += 1
        if delta < theta:
            return V, sweeps

V, sweeps = value_iteration()
policy = np.array(list("^v<>"))[[int(np.argmax(q_values(V, s))) for s in range(S)]]
policy[GOAL] = "G"
print(f"converged in {sweeps} sweeps")
print(V.reshape(N, N))
print(policy.reshape(N, N))
```

Output:

```
converged in 7 sweeps
[[-6. -5. -4. -3.]
 [-5. -4. -3. -2.]
 [-4. -3. -2. -1.]
 [-3. -2. -1.  0.]]
[['v' 'v' 'v' 'v']
 ['v' 'v' 'v' 'v']
 ['v' 'v' 'v' 'v']
 ['>' '>' '>' 'G']]
```

Each value is minus the Manhattan distance to the goal, as expected. Many actions are tied (moving right is just as good as down in most cells); argmax breaks ties toward the first action, which is why the policy goes down first.

## 3.5 Cost and the curse of dimensionality

One sweep of value iteration costs O(|𝒮|²|𝒜|). That is fine for thousands of states but useless for Go (about 10^170 legal positions) or continuous robot states. Bellman (1957) named this the **curse of dimensionality**. Two escapes define the rest of the book:

1. **Sampling** instead of summing over all next states (Chapter 4).
2. **Function approximation** instead of a table of values (Chapters 5 and 6).

Asynchronous DP, which updates states in any order and as often as wanted, also helps: prioritised sweeping (Moore and Atkeson, 1993) updates the states whose values are changing most, an idea that returns as prioritised experience replay.

## 3.6 Linear programming view

V\* is also the solution of a linear program: minimise the sum of V(s) over all states, subject to V(s) ≥ r(s, a) + γ · (sum over s′ of p(s′ ∣ s, a) V(s′)) for every state s and action a. The dual variables are discounted state–action visitation frequencies. This view underlies several offline RL and imitation-learning methods, such as the DICE family (Nachum et al., 2019).

## Summary

- With a known model, policy evaluation, policy iteration and value iteration compute exact optimal policies.
- The policy improvement theorem guarantees that acting greedily on a correct value function never hurts.
- Generalised policy iteration, the interplay of evaluation and improvement, is the template for nearly all RL algorithms.

## Exercises

1. Implement policy iteration on the gridworld above and count improvement steps.
2. Make the grid slippery: each action moves in the intended direction with probability 0.8 and sideways otherwise. How do the values and policy change?
3. Solve the gridworld as a linear program with `scipy.optimize.linprog` and compare.

## Reading list

- Sutton and Barto (2018), Chapter 4.
- Bertsekas, *Dynamic Programming and Optimal Control*, Vol. I (2017).
- Puterman (1994), Chapters 6 and 8.
- Moore and Atkeson, “Prioritized Sweeping: Reinforcement Learning with Less Data and Less Time,” *Machine Learning*, 1993.
