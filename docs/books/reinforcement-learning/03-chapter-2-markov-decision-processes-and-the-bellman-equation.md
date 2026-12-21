# Chapter 2. Markov decision processes and the Bellman equations


A Markov decision process (MDP) is the standard mathematical model of an RL problem, and the Bellman equations are the recursive identities that almost every RL algorithm tries to satisfy.

## 2.1 The agent–environment loop

At each step t = 0, 1, 2, … the agent observes state S\_t, picks action A\_t, and the environment returns reward R\_\{t+1\} and next state S\_\{t+1\}. A finite MDP is the tuple (𝒮, 𝒜, p, γ), where p(s′, r ∣ s, a) is the probability of moving to s′ with reward r. The **Markov property** says this distribution depends only on the current state and action, not on earlier history. When the agent cannot see the full state, the problem is a partially observable MDP (POMDP), and the agent must build a belief or memory; recurrent and transformer policies are the usual practical answer.

## 2.2 Returns and discounting

The return from time t is

$$
G_t = R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \dots = \sum_{k=0}^{\infty} \gamma^k R_{t+k+1} = R_{t+1} + \gamma G_{t+1}
$$


The last identity, G\_t = R\_\{t+1\} + γG\_\{t+1\}, is the seed of every Bellman equation. Discounting with γ < 1 keeps the sum finite for bounded rewards (it is at most R\_max / (1 − γ)), expresses a preference for sooner reward, and gives an effective horizon of roughly 1 / (1 − γ) steps: γ = 0.99 looks about 100 steps ahead. Episodic tasks, which end in a terminal state, may use γ = 1.

## 2.3 Policies and value functions

A policy π(a ∣ s) maps states to action probabilities. Its value functions are expected returns:

$$
V^\pi(s) = \mathbb{E}_\pi\left[G_t \mid S_t = s\right], \qquad Q^\pi(s,a) = \mathbb{E}_\pi\left[G_t \mid S_t = s, A_t = a\right]
$$


They are related by V^π(s) = ∑\_a π(a ∣ s) Q^π(s, a). The advantage A^π(s, a) = Q^π(s, a) − V^π(s) says how much better action a is than the policy’s average behaviour in s; it is central to policy-gradient methods in Chapter 6.

## 2.4 Deriving the Bellman expectation equation

Start from the definition and apply G\_t = R\_\{t+1\} + γG\_\{t+1\}:

$$
\begin{aligned}
V^\pi(s) &= \mathbb{E}_\pi[R_{t+1} + \gamma G_{t+1} \mid S_t = s] \\
&= \sum_a \pi(a \mid s) \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma \, \mathbb{E}_\pi[G_{t+1} \mid S_{t+1} = s'] \right] \\
&= \sum_a \pi(a \mid s) \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma V^\pi(s') \right]
\end{aligned}
$$


The second line uses the law of total expectation over the first action and transition; the third uses the Markov property, so the expected future return from s′ does not depend on how we got there. The same argument gives

$$
Q^\pi(s,a) = \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma \sum_{a'} \pi(a' \mid s') Q^\pi(s', a') \right]
$$


In matrix form for a finite MDP with n states, V^π = r^π + γP^πV^π, where P^π is the state-transition matrix under π and r^π the expected one-step reward. Since γ < 1 and P^π is stochastic, I − γP^π is invertible and V^π = (I − γP^π)⁻¹ r^π. Direct inversion costs O(n³), which is why iterative methods are preferred for large n.

## 2.5 Optimality

Policies are partially ordered: π ≥ π′ if V^π(s) ≥ V^π′(s) for every s. Every finite discounted MDP has at least one optimal deterministic policy π\* that dominates all others (Puterman, 1994). The optimal values satisfy the **Bellman optimality equations**:

$$
V^*(s) = \max_a \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma V^*(s') \right]
$$


$$
Q^*(s,a) = \sum_{s', r} p(s', r \mid s, a)\left[ r + \gamma \max_{a'} Q^*(s', a') \right]
$$


The max replaces the average over the policy, which makes these equations non-linear. Once Q\* is known, acting optimally needs no model and no look-ahead: π\*(s) = argmax\_a Q\*(s, a). This is why so many algorithms learn Q-functions.

## 2.6 Bellman operators and contraction

Define the Bellman optimality operator 𝒯 on value functions by (𝒯V)(s) = max\_a ∑ p(s′, r ∣ s, a)\[r + γV(s′)\]. For any two value functions U and V,

$$
\lVert \mathcal{T}U - \mathcal{T}V \rVert_\infty \le \gamma \lVert U - V \rVert_\infty
$$


Proof sketch: for each s, the difference of two maxima is at most the maximum difference, |max\_a f(a) − max\_a g(a)| ≤ max\_a |f(a) − g(a)|, and each f(a) − g(a) is γ times an average of U(s′) − V(s′), which is bounded by γ‖U − V‖\_∞. By Banach’s fixed-point theorem, 𝒯 has a unique fixed point, V\*, and repeated application from any start converges to it geometrically. This one fact justifies value iteration (Chapter 3) and motivates Q-learning (Chapter 5).

## 2.7 Worked example: a two-state MDP

State A pays reward 1 and stays in A with probability 0.9 (else moves to B); state B pays 0 and stays in B with probability 0.5 (else moves to A). There is only one action, γ = 0.9. The Bellman equations are V(A) = 1 + 0.9\[0.9V(A) + 0.1V(B)\] and V(B) = 0 + 0.9\[0.5V(A) + 0.5V(B)\]. From the second, V(B) = 0.45V(A)/0.55 ≈ 0.818V(A). Substituting into the first gives V(A)(1 − 0.81 − 0.0736) = 1, so V(A) ≈ 8.59 and V(B) ≈ 7.03. You can verify this numerically with `np.linalg.solve(np.eye(2) - 0.9*P, r)`.

## 2.8 Variants you will meet

- **Average-reward MDPs** maximise long-run reward per step rather than a discounted sum; used in continuing control tasks and queueing.
- **Finite-horizon MDPs** have a fixed number of steps H; optimal policies are time-dependent. RL for language models is usually framed this way, with one episode per response.
- **Constrained MDPs** maximise reward subject to expected-cost limits (Altman, 1999), the standard formalism for safe RL.
- **POMDPs** add an observation function; the belief state turns a POMDP into a (continuous) MDP.

## Summary

- An MDP specifies states, actions, dynamics, rewards and a discount; the Markov property makes the future depend only on the present.
- Value functions satisfy linear Bellman expectation equations; optimal values satisfy non-linear Bellman optimality equations.
- The Bellman optimality operator is a γ-contraction, so it has a unique fixed point that iteration finds.

## Exercises

1. Derive the Bellman equation for the advantage function.
2. Show that adding a constant c to every reward changes V^π by c/(1 − γ) in a continuing task. What can go wrong in an episodic task?
3. Prove that the Bellman expectation operator for a fixed policy is also a γ-contraction.

## Reading list

- Sutton and Barto, *Reinforcement Learning: An Introduction*, 2nd ed. (MIT Press, 2018), Chapters 3 and 4.
- Puterman, *Markov Decision Processes: Discrete Stochastic Dynamic Programming* (Wiley, 1994).
- Bellman, *Dynamic Programming* (Princeton University Press, 1957).
- Bertsekas, *Dynamic Programming and Optimal Control*, Vol. I and II (Athena Scientific, 4th ed., 2017).
