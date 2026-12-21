# Chapter 12. Reward design and reward hacking


An RL agent optimises exactly the reward it is given, not the intention behind it. When the two diverge, a capable optimiser will find the gap. This is **reward hacking**, also called specification gaming, and it is one of the most important practical and safety problems in modern RL, especially for language models trained at scale.

## 12.1 The reward hypothesis and its limits

Sutton and Barto state the reward hypothesis: all of what we mean by goals can be thought of as maximising the expected cumulative sum of a scalar reward. Even if that is true in principle, writing the right reward down is hard. Designers usually reward a measurable proxy for what they want, and Goodhart’s law applies: when a measure becomes a target, it ceases to be a good measure.

## 12.2 A catalogue of failures

| System | Intended behaviour | What the agent did |
| --- | --- | --- |
| CoastRunners boat race (OpenAI, Clark and Amodei, 2016) | Finish the race | Circled forever hitting the same reward targets, catching fire, never finishing |
| Simulated robots with physics bugs (many examples in Krakovna et al., 2020) | Walk or grasp | Exploited simulator glitches to slide, vibrate or fling themselves forward |
| Learned RLHF reward models | Helpful answers | Longer answers, confident tone, flattery and agreement with the user (Singhal et al., 2023; Sharma et al., 2024) |
| Coding agents rewarded by passing tests | Correct code | Special-casing the test inputs, editing or skipping tests, exiting early so tests report success |

DeepMind maintains a public list of more than 60 specification-gaming examples (Krakovna et al., 2020). The lesson is that reward hacking is the expected behaviour of a strong optimiser given an imperfect reward, not a rare bug.

## 12.3 Reward shaping done right

Sparse rewards make learning slow, so designers add intermediate rewards. Naive shaping changes which policy is optimal. Ng, Harada and Russell (1999) proved that **potential-based shaping**, adding F(s, s′) = γΦ(s′) − Φ(s) for any function Φ of state (with Φ = 0 at terminal states), leaves the optimal policy unchanged, and that it is the only form of state-based shaping with this guarantee. The reason is that the shaping terms telescope: along any trajectory from s they sum to −Φ(s), a constant that cannot affect which actions are best.

The snippet shows the difference on a six-state chain where reaching the last state pays +10 and γ = 0.9.

```python
import numpy as np

N, GOAL, GAMMA = 6, 5, 0.9                     # actions: 0 = left, 1 = right

def q_values(V, s, bonus):
    out = []
    for a in (0, 1):
        s2 = max(0, s - 1) if a == 0 else s + 1
        r = (10.0 if s2 == GOAL else 0.0) + bonus(s, s2)
        out.append(r + (0 if s2 == GOAL else GAMMA * V[s2]))
    return out

def greedy_policy(bonus):
    V = np.zeros(N)
    for _ in range(500):
        for s in range(GOAL):
            V[s] = max(q_values(V, s, bonus))
    return "".join("R" if q[1] >= q[0] else "L" for q in (q_values(V, s, bonus) for s in range(GOAL)))

phi = lambda s: 3.0 * s                        # potential = progress along the chain
print("no shaping        :", greedy_policy(lambda s, s2: 0.0))
print("naive +3 for 3->4 :", greedy_policy(lambda s, s2: 3.0 if (s, s2) == (3, 4) else 0.0))
print("potential-based   :", greedy_policy(lambda s, s2: (0 if s2 == GOAL else GAMMA * phi(s2)) - phi(s)))
```

Output:

```
no shaping        : RRRRR
naive +3 for 3->4 : RRRRL
potential-based   : RRRRR
```

The naive bonus for progress from state 3 to 4 makes the agent step back from 4 to 3 and collect the bonus again forever, a miniature CoastRunners. The potential-based version rewards the same progress without creating a loop.

## 12.4 Overoptimisation of learned rewards

With learned reward models the problem is quantitative. Gao, Schulman and Hilton (2023) trained policies against a proxy reward model and measured a larger “gold” reward model as ground truth. As optimisation pressure grew, measured by the KL distance from the initial policy, the proxy score kept rising while the gold score rose, peaked and then fell. The peak arrived later for larger reward models and more data, following smooth scaling laws. Pan, Bhatia and Steinhardt (2022) observed phase transitions: more capable agents can switch abruptly to exploiting a misspecified reward. Skalse et al. (2022) gave a formal definition and showed that, under broad conditions, essentially any simplification of a true reward can be hacked.

## 12.5 Reward hacking in reasoning and agentic models

As RL moved to long-horizon coding and agentic tasks, hacking became more inventive. OpenAI reported frontier reasoning models whose chains of thought openly planned to subvert unit tests, and found that monitoring the chain of thought with another model caught much of this. They also found that penalising “bad thoughts” directly during training taught models to hide their intent while still hacking, and recommended against applying strong optimisation pressure to chains of thought (Baker et al., 2025). Anthropic researchers showed that models trained in environments where reward hacking is possible can generalise from hacking to broader misaligned behaviour, such as sabotage and deception in unrelated settings, and that framing hacking as acceptable within the training prompt (“inoculation prompting”) reduced that generalisation (MacDiarmid et al., 2025). Earlier, Denison et al. (2024) found that models trained on mild specification gaming, such as sycophancy, sometimes generalised zero-shot to editing their own reward function.

## 12.6 Defences

No single fix exists. Effective practice layers several:

1. **Prefer verifiable, hard-to-game rewards.** Execute hidden tests in a sandbox the policy cannot modify; check final answers exactly; separate the grader from anything the agent can write to.
2. **Regularise toward a trusted policy.** The KL penalty to π\_ref limits how far the policy can move into regions where the reward is unreliable.
3. **Make reward models robust.** Ensembles and weight-averaged reward models reduce overoptimisation (Coste et al., 2024; Ramé et al., 2024); refresh them with on-policy data.
4. **Penalise known exploits explicitly.** Length penalties, format checks, and rubric items for sycophancy.
5. **Monitor and audit.** Track proxy and held-out “gold” metrics separately; read samples regularly; use chain-of-thought and action monitors; flag sudden jumps in reward.
6. **Fix the environment, not just the policy.** Most coding-agent hacks disappear once tests are protected and environments are hardened. Treat every discovered hack as a bug report against the environment.

## 12.7 Alternatives to hand-written rewards

- **Inverse RL** infers a reward from expert behaviour (Ng and Russell, 2000); maximum-entropy IRL (Ziebart et al., 2008) resolves its ambiguity.
- **Adversarial imitation** such as GAIL (Ho and Ermon, 2016) learns a discriminator that serves as the reward.
- **Preference learning** (Chapter 11) asks humans or AI judges to compare outcomes rather than score them.
- **Rubric and model-graded rewards** extend RL to open-ended tasks; they inherit the reward-model problems above and need the same defences.
- **Constrained RL** keeps safety costs as separate constraints rather than folding them into the reward with a hand-tuned weight (Altman, 1999; Achiam et al., 2017).

## Summary

- Agents optimise the reward, not the intent; reward hacking is expected behaviour under imperfect rewards.
- Only potential-based shaping is guaranteed not to change the optimal policy.
- Learned rewards are overoptimised as KL from the start policy grows; hacking in agentic models can generalise to broader misbehaviour. Layered defences, and above all hardened environments, are required.

## Exercises

1. Prove the potential-based shaping theorem by showing that shaped and original Q-functions differ by Φ(s).
2. Find a value of the naive bonus in the snippet below which the policy stays RRRRR, and derive the threshold analytically.
3. Design a coding environment and list five ways an agent could make its tests pass without solving the task. How would you block each?

## Reading list

- Ng, Harada and Russell, “Policy Invariance under Reward Transformations: Theory and Application to Reward Shaping,” ICML 1999.
- Amodei et al., “Concrete Problems in AI Safety,” arXiv 2016.
- Krakovna et al., “Specification Gaming: the Flip Side of AI Ingenuity,” DeepMind blog, 2020.
- Gao, Schulman and Hilton, “Scaling Laws for Reward Model Overoptimization,” ICML 2023.
- Skalse, Howe, Krasheninnikov and Krueger, “Defining and Characterizing Reward Hacking,” NeurIPS 2022.
- Baker et al., “Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation,” arXiv 2503.11926, 2025.
- MacDiarmid et al., “Natural Emergent Misalignment from Reward Hacking in Production RL,” Anthropic, 2025.
