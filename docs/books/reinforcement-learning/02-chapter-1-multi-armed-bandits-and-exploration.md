# Chapter 1. Multi-armed bandits and exploration


The bandit problem isolates the exploration–exploitation trade-off: there are actions and rewards, but no states and no delayed consequences. Everything later in the book inherits the tools developed here.

## 1.1 The problem

A K-armed bandit has K actions (arms). Pulling arm a at round t yields a reward R\_t drawn from an unknown distribution with mean μ\_a. The agent wants to maximise total reward over T rounds, or equivalently minimise **regret**, the reward lost by not always pulling the best arm μ\* = max\_a μ\_a:

$$
\mathrm{Regret}(T) = T\mu^* - \mathbb{E}\left[\sum_{t=1}^{T} \mu_{A_t}\right] = \sum_{a} \Delta_a \, \mathbb{E}[N_a(T)]
$$


Here Δ\_a = μ\* − μ\_a is the gap of arm a and N\_a(T) is how often it was pulled. The second form, the regret decomposition, shows what a good algorithm must do: pull each suboptimal arm only as often as needed to rule it out.

## 1.2 Action-value estimates

The sample-average estimate of arm a’s value is Q\_t(a) = (sum of rewards from a) / N\_t(a). It can be updated incrementally, a pattern that recurs throughout RL:

$$
Q_{n+1} = Q_n + \frac{1}{n}\left(R_n - Q_n\right)
$$


Read this as: new estimate = old estimate + step size × (target − old estimate). For non-stationary problems, replace 1/n with a constant step size α, which weights recent rewards exponentially more.

## 1.3 Three exploration strategies

**ε-greedy.** With probability ε pick a random arm; otherwise pick argmax\_a Q(a). It is simple and robust but explores blindly forever, so its regret grows linearly in T unless ε decays.

**Upper Confidence Bound (UCB1).** Act optimistically: pick the arm whose plausible value is highest. Using Hoeffding’s inequality, Auer, Cesa-Bianchi and Fischer (2002) proposed

$$
A_t = \arg\max_a \left[ Q_t(a) + \sqrt{\frac{2 \ln t}{N_t(a)}} \right]
$$


The bonus shrinks as an arm is tried and grows slowly with time, so neglected arms are eventually revisited. UCB1’s regret is O(∑\_a ln T / Δ\_a), which matches the Lai–Robbins (1985) lower bound up to constants: no consistent algorithm can do better than logarithmic regret.

**Thompson sampling.** Keep a posterior over each arm’s mean, sample one value per arm, and pull the arm with the highest sample (Thompson, 1933). For Bernoulli rewards with Beta(1, 1) priors, a success on arm a increments α\_a and a failure increments β\_a. Thompson sampling also achieves logarithmic regret (Agrawal and Goyal, 2012) and is usually the strongest of the three in practice.

## 1.4 Worked example

The snippet below compares the three strategies on four Bernoulli arms with means 0.20, 0.50, 0.55 and 0.60, averaged over 20 seeds.

```python
import numpy as np

def run(agent, means, T=10_000, seed=0):
    rng = np.random.default_rng(seed)
    K = len(means)
    counts, values = np.zeros(K), np.zeros(K)
    alpha, beta = np.ones(K), np.ones(K)        # Beta(1,1) priors for Thompson
    regret, best = 0.0, max(means)
    for t in range(1, T + 1):
        if agent == "eps":
            a = rng.integers(K) if rng.random() < 0.1 else np.argmax(values)
        elif agent == "ucb":
            a = t - 1 if t <= K else np.argmax(values + np.sqrt(2 * np.log(t) / counts))
        elif agent == "ts":
            a = np.argmax(rng.beta(alpha, beta))
        r = float(rng.random() < means[a])         # Bernoulli reward
        counts[a] += 1
        values[a] += (r - values[a]) / counts[a]    # incremental mean
        alpha[a] += r; beta[a] += 1 - r
        regret += best - means[a]
    return regret

means = [0.20, 0.50, 0.55, 0.60]
for agent in ["eps", "ucb", "ts"]:
    avg = np.mean([run(agent, means, seed=s) for s in range(20)])
    print(f"{agent:>3}: mean regret after 10,000 pulls = {avg:7.1f}")
```

Output when run for this book:

```
eps: mean regret after 10,000 pulls =   207.9
ucb: mean regret after 10,000 pulls =   203.9
 ts: mean regret after 10,000 pulls =    57.0
```

Thompson sampling loses about a quarter as much reward as the others. UCB1 matches ε-greedy here because its bonus constant is conservative for close gaps of 0.05; tuned variants such as KL-UCB (Garivier and Cappé, 2011) close much of the difference. Unlike ε-greedy, UCB’s regret keeps growing only logarithmically as T increases.

## 1.5 Contextual bandits

In a contextual bandit the agent sees a feature vector x\_t before choosing, and the reward depends on both. This is the model behind most production recommendation and ad-selection systems. LinUCB (Li, Chu, Langford and Schapire, 2010) assumes 𝔼\[r ∣ x, a\] = xᵀθ\_a, fits θ\_a by ridge regression, and adds an exploration bonus α√(xᵀA\_a⁻¹x) from the estimate’s covariance. Neural and Thompson variants replace the linear model with a network and an approximate posterior.

Two practical points matter more than the algorithm choice. First, log the probability with which each action was chosen, because it enables off-policy evaluation later. Second, evaluate new policies offline with inverse propensity scoring or doubly robust estimators (Dudík, Langford and Li, 2011) before deploying them.

## 1.6 Exploration beyond bandits

In full RL problems, exploration must reach states, not just try actions. The bandit ideas carry over: optimism becomes count-based bonuses and their deep-learning approximations such as pseudo-counts (Bellemare et al., 2016) and Random Network Distillation (Burda et al., 2019); posterior sampling becomes bootstrapped ensembles (Osband et al., 2016). Chapter 13 discusses when these help in practice.

## Summary

- Regret measures the cost of learning; good algorithms achieve regret logarithmic in T.
- ε-greedy explores blindly, UCB explores optimistically, Thompson sampling explores in proportion to its uncertainty.
- Contextual bandits power real recommendation systems; logging action probabilities makes offline evaluation possible.

## Exercises

1. Prove that ε-greedy with fixed ε > 0 has regret that grows linearly in T.
2. Modify the snippet so ε decays as min(1, cK/t). How sensitive is the result to c?
3. Implement LinUCB on synthetic data with 10 arms and 5 features, and plot regret against a uniformly random policy.

## Reading list

- Lattimore and Szepesvári, *Bandit Algorithms* (Cambridge University Press, 2020). The definitive modern text.
- Auer, Cesa-Bianchi and Fischer, “Finite-time Analysis of the Multiarmed Bandit Problem,” *Machine Learning*, 2002.
- Russo, Van Roy, Kazerouni, Osband and Wen, “A Tutorial on Thompson Sampling,” *Foundations and Trends in Machine Learning*, 2018.
- Li, Chu, Langford and Schapire, “A Contextual-Bandit Approach to Personalized News Article Recommendation,” WWW 2010.
