# Chapter 8. Offline reinforcement learning


Offline RL learns a policy from a fixed dataset of past interactions, with no further data collection. It is how RL reaches domains where exploration is expensive or dangerous, such as healthcare, logistics, recommendation, autonomous driving and robotics with logged demonstrations. Its core problem is easy to state: the learned policy will want to take actions the data never shows, and the value estimates for those actions are pure guesswork.

## 8.1 Setting

We are given a dataset 𝒟 = \{(s, a, r, s′)\} collected by one or more unknown behaviour policies π\_β. The goal is a policy that performs as well as possible when deployed. Two easy baselines anchor everything: **behaviour cloning** (supervised learning of π\_β) and **filtered behaviour cloning** (cloning only the best trajectories). A surprising number of offline RL papers are beaten by well-tuned versions of these (Emmons, Eysenbach, Kostrikov and Levine, 2022).

## 8.2 Why naive off-policy RL fails offline

In principle Q-learning is off-policy and should work on any dataset. In practice the target r + γ max\_\{a′\} Q(s′, a′) queries Q at actions outside the data. Function approximators produce arbitrary values there; the max selects the most over-estimated one; bootstrapping spreads the error; and with no new data, nothing ever corrects it. This is **extrapolation error** from **distributional shift** (Fujimoto, Meger and Precup, 2019; Kumar, Fu, Tucker and Levine, 2019).

The same failure appears in its simplest form when choosing one action from logged data. The snippet below picks among 8 actions using 200 samples each for three of them and only 2 samples for the other five.

```python
import numpy as np

true_mean = np.array([0.50, 0.45, 0.40, 0.30, 0.30, 0.30, 0.30, 0.30])
counts    = np.array([ 200,  200,  200,    2,    2,    2,    2,    2])
rng = np.random.default_rng(0)

greedy_val, lcb_val = [], []
for trial in range(2000):
    est = np.array([rng.normal(m, 1.0, n).mean() for m, n in zip(true_mean, counts)])
    greedy = np.argmax(est)                          # trust the estimates
    lcb = np.argmax(est - 2.0 / np.sqrt(counts))     # pessimism: lower confidence bound
    greedy_val.append(true_mean[greedy]); lcb_val.append(true_mean[lcb])

print(f"greedy on estimates : true value of chosen action = {np.mean(greedy_val):.3f}")
print(f"pessimistic (LCB)   : true value of chosen action = {np.mean(lcb_val):.3f}")
```

Output:

```
greedy on estimates : true value of chosen action = 0.317
pessimistic (LCB)   : true value of chosen action = 0.462
```

Trusting the estimates usually picks a rarely-tried action that got lucky. Penalising uncertainty, the reverse of the optimism used for online exploration in Chapter 1, recovers most of the available value. Pessimism is provably the right principle offline (Jin, Yang and Wang, 2021).

## 8.3 Three families of solutions

**Policy constraints** keep the learned policy close to the data. BCQ (Fujimoto, Meger and Precup, 2019) only considers actions proposed by a generative model of π\_β. BEAR (Kumar et al., 2019) constrains the support of the policy. TD3+BC (Fujimoto and Gu, 2021) simply adds a behaviour-cloning term to the TD3 actor loss, maximising λQ(s, π(s)) − (π(s) − a)², and is a strong, minimal baseline.

**Value regularisation** makes the Q-function itself pessimistic. Conservative Q-Learning (CQL; Kumar, Zhou, Tucker and Levine, 2020) adds a term that pushes Q down on actions the policy favours and up on actions in the data:

$$
\min_Q \; \alpha \left( \mathbb{E}_{s \sim \mathcal{D}}\left[ \log \sum_a \exp Q(s, a) \right] - \mathbb{E}_{(s,a) \sim \mathcal{D}}\left[ Q(s, a) \right] \right) + \frac{1}{2} \mathbb{E}_{(s,a,s') \sim \mathcal{D}}\left[ \left( Q(s,a) - \hat{\mathcal{B}}^\pi \hat{Q}(s,a) \right)^2 \right]
$$


The log-sum-exp is a soft maximum over all actions, so the first bracket is large exactly when Q assigns high values to actions not in the data. The authors prove that, in expectation under the policy, the learned values lower-bound the true values.

**In-sample learning** never queries unseen actions at all. Implicit Q-Learning (IQL; Kostrikov, Nair and Levine, 2022) learns V with **expectile regression** on dataset actions only, so V approximates a high expectile of Q over in-data actions, a soft in-support maximum. The policy is then extracted with advantage-weighted regression, maximising 𝔼\_𝒟\[exp(βA(s, a)) log π(a ∣ s)\] (Peng, Kumar, Zhang and Levine, 2019). Expectile regression with τ between 0.5 and 1 uses the asymmetric loss |τ − 𝟙(u < 0)|u².

## 8.4 RL as sequence modelling

Decision Transformer (Chen et al., 2021) recast offline RL as conditional sequence modelling: a GPT-style model reads (return-to-go, state, action) tokens and predicts actions; at test time you condition on a high desired return. Trajectory Transformer (Janner, Li and Levine, 2021) instead modelled whole trajectories and planned with beam search. These methods are simple and stable but do not perform dynamic programming, so they struggle to “stitch” good segments from different suboptimal trajectories, which is where TD-based methods excel (Brandfonbrener et al., 2022).

More recently, expressive generative policies have replaced Gaussian ones. Diffusion-QL (Wang, Hunt and Zhou, 2023) uses a diffusion policy with a Q-learning term; Flow Q-Learning (Park, Li and Levine, 2025) trains a one-step policy distilled from a flow-matching behaviour model. Expressive policies matter because real datasets are multimodal: human demonstrators solve the same task in several distinct ways.

## 8.5 Offline-to-online fine-tuning

Offline pre-training followed by online fine-tuning is the most practical pattern. The difficulty is that conservative values cause an initial performance dip when online data arrives. Remedies include AWAC (Nair, Gupta, Dalal and Levine, 2020), Cal-QL, which calibrates conservative values against a reference policy’s values (Nakamoto et al., 2023), and RLPD, which simply mixes offline and online data 50/50 in a well-regularised SAC (Ball, Smith, Kostrikov and Levine, 2023).

## 8.6 Off-policy evaluation

Before deploying, you must estimate how well a policy will do using logged data only. The main estimators are:

| Estimator | Idea | Trade-off |
| --- | --- | --- |
| Importance sampling (IS) | Reweight logged returns by the product of π/π\_β ratios | Unbiased, but variance explodes with horizon |
| Weighted / per-decision IS | Normalise weights or apply them per step | Lower variance, small bias |
| Fitted Q evaluation (FQE) | Fit Q^π by regression on the data, then average Q^π(s₀, π(s₀)) | Low variance; biased by model error (Le, Voloshin and Yue, 2019) |
| Doubly robust | Combine a model estimate with an IS correction | Accurate if either part is accurate (Jiang and Li, 2016) |

Fu et al. (2021) found that FQE is often the most reliable choice for deep offline RL. In any real deployment, combine OPE with a staged rollout: shadow mode, then a small traffic fraction, then wider release.

## 8.7 Benchmarks

D4RL (Fu et al., 2020) defined the standard locomotion, AntMaze, kitchen and Adroit datasets; the Farama Foundation’s Minari library now maintains them. OGBench (Park et al., 2025) adds goal-conditioned tasks designed to test stitching and long-horizon reasoning.

## Summary

- Offline RL fails naively because Q-functions extrapolate wildly to actions the data does not cover.
- Pessimism is the unifying principle: constrain the policy (BCQ, TD3+BC), penalise out-of-data values (CQL), or learn only in-sample (IQL).
- Always compare with (filtered) behaviour cloning, evaluate with FQE or doubly robust estimators, and deploy in stages.

## Exercises

1. Rerun the pessimism snippet with bonus constants 0.5, 1, 2 and 4. Explain the shape of the result.
2. Show that expectile regression with τ → 1 approaches the maximum over the support of the data.
3. Implement TD3+BC on a D4RL dataset through Minari and compare with behaviour cloning on the “medium-replay” and “expert” splits.

## Reading list

- Levine, Kumar, Tucker and Fu, “Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems,” arXiv 2020.
- Kumar, Zhou, Tucker and Levine, “Conservative Q-Learning for Offline Reinforcement Learning,” NeurIPS 2020.
- Kostrikov, Nair and Levine, “Offline Reinforcement Learning with Implicit Q-Learning,” ICLR 2022.
- Fujimoto and Gu, “A Minimalist Approach to Offline Reinforcement Learning,” NeurIPS 2021.
- Chen et al., “Decision Transformer: Reinforcement Learning via Sequence Modeling,” NeurIPS 2021.
- Jin, Yang and Wang, “Is Pessimism Provably Efficient for Offline RL?,” ICML 2021.
