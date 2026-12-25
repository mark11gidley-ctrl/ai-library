# Chapter 11: Prompt optimisation research


AP Ch. 12 treated automatic prompt optimisation as a practical tool: a loop of proposals and evaluations, with strong warnings about overfitting. This chapter looks at the research behind it. Knowing how the methods differ, and why some work better, lets you choose and configure an optimiser rather than run one as a black box, and tells you when optimisation is likely to beat careful manual work and when it is not.

## 11.1 The problem, stated precisely

Prompt optimisation searches a space of discrete texts for the one that maximises an expected score:

- **The objective** is the average of a metric over a distribution of inputs, estimated from a finite training set. It is noisy (models sample) and expensive (every evaluation is many model calls).
- **The search space** is enormous and unstructured: you cannot take a gradient with respect to a word.
- **The credit assignment problem** is hard. When a prompt scores 70%, the score alone does not say which sentence helped and which hurt.
- **The objective is usually multiple.** Accuracy, length, cost, safety and consistency all matter, and improving one often costs another.

Every method in this chapter is a different answer to the last three points: how to propose candidates, how to use feedback richer than a single score, and how to select which candidates to build on.

## 11.2 The main families

| Family | Representative work | How it proposes | What feedback it uses |
| --- | --- | --- | --- |
| Generate and select | APE ([Zhou et al., 2022](https://arxiv.org/abs/2211.01910)) | A model proposes many instructions from examples | Scores on a dev set |
| Model as optimiser | OPRO ([Yang et al., 2023](https://arxiv.org/abs/2309.03409)) | A model proposes new prompts given past prompts and their scores | Score history |
| Textual gradients | ProTeGi ([Pryzant et al., 2023](https://arxiv.org/abs/2305.03495)); TextGrad ([Yuksekgonul et al., 2024](https://arxiv.org/abs/2406.07496)) | A model critiques failures in words and edits the prompt "against" the critique | Natural-language critiques of failures |
| Evolution | Promptbreeder ([Fernando et al., 2023](https://arxiv.org/abs/2309.16797)) | Mutation and selection, with the mutation prompts themselves evolving | Fitness scores |
| Program compilation | DSPy ([Khattab et al., 2023](https://arxiv.org/abs/2310.03714)); MIPRO ([Opsahl-Ong et al., 2024](https://arxiv.org/abs/2406.11695)) | Optimise instructions and demonstrations for each module of a multi-step program | Program-level metric, with surrogate models to save evaluations |
| Reflective evolution | GEPA ([Agrawal et al., 2025](https://arxiv.org/abs/2507.19457)) | A model reflects on execution traces to propose edits; candidates kept on a Pareto front | Traces, errors and per-example scores |

Headline results give a sense of scale, with the caveats of Section 1.5. APE's instructions matched or beat human-written ones on 19 of 24 tasks. OPRO's best prompts beat human-designed prompts by up to 8% on GSM8K and up to 50% on Big-Bench Hard tasks. ProTeGi improved initial prompts by up to 31%. TextGrad raised GPT-4o's zero-shot accuracy on Google-Proof QA from 51% to 55%. MIPRO beat baseline optimisers on five of seven multi-stage tasks with Llama-3-8B, by up to 13%. GEPA beat the reinforcement learning method GRPO by 6% on average and up to 20% across six tasks while using up to 35 times fewer rollouts, and beat MIPROv2 by over 10%.

## 11.3 Two ideas that explain the progress

Two ideas recur in the methods that work best.

**Rich feedback beats scalar feedback.** A score tells the optimiser *that* a prompt failed; a trace tells it *why*. Methods that let a model read the failing inputs, the outputs and any error messages (textual gradients, reflective mutation) can propose targeted edits, which makes each expensive evaluation count for more. This is also why GEPA can compete with reinforcement learning on sample efficiency: a weight update learns from a scalar reward, while a reflective edit learns from the whole trace.

**Diversity beats greed.** An optimiser that always builds on the single best candidate can get trapped. Some edits fix several examples at once but block a better combination that fixes more. GEPA's selection keeps candidates that are best on at least one example, a per-example Pareto front, and samples parents from it, so that specialised partial solutions survive long enough to be combined.

The listing makes the second idea concrete with a toy problem built to contain a trap. Component X fixes three examples on its own but clashes with Y, Z and W, which fix two each and work together. The best prompt is \{W, Y, Z\}.

```python
import random

# Toy prompt-optimisation problem. A prompt is a set of instruction components.
# Component X ("always answer in one sentence") quickly fixes 3 examples but
# clashes with Y, Z and W (which each need detail); Y, Z, W fix 2 examples each
# and work together. Best prompt: {Y, Z, W}, solving 6 of 9. A trap: {X} solves 3.
NEEDS = ["X"] * 3 + ["Y"] * 2 + ["Z"] * 2 + ["W"] * 2
CLASHES = {"X": {"Y", "Z", "W"}, "Y": {"X"}, "Z": {"X"}, "W": {"X"}}
COMPONENTS = ["X", "Y", "Z", "W", "V"]          # V does nothing

def per_example(prompt):
    clash = any(CLASHES.get(a, set()) & prompt for a in prompt)
    return tuple(int(n in prompt and not clash) for n in NEEDS)

def mean(xs): return sum(xs) / len(xs)

def mutate(prompt, rng, reflective):
    if reflective:                       # read one failed example and add what it lacked,
        fails = [i for i, s in enumerate(per_example(prompt)) if not s]   # dropping clashes
        need = NEEDS[rng.choice(fails)] if fails else rng.choice(COMPONENTS)
        return frozenset((prompt - CLASHES.get(need, set())) | {need})
    return frozenset(prompt ^ {rng.choice(COMPONENTS)})   # blind: toggle one component

def optimise(strategy, budget=30, seed=0):
    rng = random.Random(seed)
    pool = {frozenset(): per_example(frozenset())}
    for _ in range(budget):
        if strategy == "reflective-pareto":
            # Parent: any candidate that is best on at least one example
            # (the per-example Pareto idea behind GEPA's candidate selection).
            best_on = [max(s[i] for s in pool.values()) for i in range(len(NEEDS))]
            front = [p for p, s in pool.items()
                     if any(s[i] and s[i] == best_on[i] for i in range(len(NEEDS)))]
            parent = rng.choice(front or list(pool))
        else:                            # greedy: always extend the best mean so far
            parent = max(pool, key=lambda p: (mean(pool[p]), -len(p)))
        child = mutate(parent, rng, reflective=strategy != "blind-greedy")
        pool.setdefault(child, per_example(child))
    best = max(pool, key=lambda p: mean(pool[p]))
    return mean(pool[best]), "".join(sorted(best))

for strategy in ("blind-greedy", "reflective-greedy", "reflective-pareto"):
    runs = [optimise(strategy, seed=s) for s in range(50)]
    found = sum(r[0] >= 6 / 9 for r in runs)
    print(f"{strategy:18s} mean best {mean([r[0] for r in runs]):.3f}; "
          f"found the 6/9 prompt in {found}/50 runs")
```

Output:

```text
blind-greedy       mean best 0.573; found the 6/9 prompt in 36/50 runs
reflective-greedy  mean best 0.447; found the 6/9 prompt in 17/50 runs
reflective-pareto  mean best 0.667; found the 6/9 prompt in 50/50 runs
```

The result is worth reading closely, because it is not the one people expect. Reflection with greedy selection does *worst*: by reading failures and fixing the most common one, it finds the trap (X) quickly and then keeps extending it, so it reaches the best prompt in only 17 of 50 runs. Blind mutation does better here by luck of wandering. Reflection combined with Pareto selection finds the best prompt in every run, because a candidate containing only Y is kept (it is best on the Y examples) and later extended with Z and W. Rich feedback makes an optimiser efficient; diversity keeps that efficiency from walking it into a dead end. Real optimisation landscapes have many such traps: an instruction like "be concise" fixes several verbose failures and quietly blocks the detailed answers other examples need.

## 11.4 Optimisation and training

GEPA's comparison with GRPO raises a strategic question: for adapting a model to a task, when should you optimise prompts and when should you train weights? Chapter 12 develops this. In brief, prompt optimisation needs no access to weights, is cheap per experiment, produces an artefact you can read and edit, and transfers (imperfectly) to new model versions. Weight training can reach behaviours prompts cannot and removes the prompt's token cost, but needs data, compute and access, and its result is opaque. The research trend since 2023 has been that, for many tasks, a good optimiser over prompts gets surprisingly close to fine-tuning at a fraction of the cost.

## 11.5 Using optimisers well

The research suggests six practical rules, which extend those in AP Ch. 12:

1. **Give the optimiser traces, not just scores.** Log inputs, outputs, intermediate steps and validator messages, and let the proposer read them.
2. **Keep a diverse pool.** Prefer optimisers with Pareto or per-example selection, or run several independent searches.
3. **Optimise against a held-out validation set, and report on a separate test set.** Optimisers overfit dev sets efficiently (AP Ch. 12 demonstrates this).
4. **Constrain the search.** Fix the parts of the prompt that encode policy or safety (Chapter 9) and let the optimiser change only task instructions and examples.
5. **Optimise for several objectives at once** where you can, or at least report cost and length alongside accuracy, so that a gain is not bought with a doubled prompt.
6. **Read the winner.** An optimised prompt is a hypothesis about what the model needs. Read it, keep the parts that make sense, and test whether the strange parts generalise before shipping them.

## Worked example: optimising a three-stage claims pipeline

An insurer's pipeline extracts facts from a claim, checks them against the policy, and drafts a decision letter. End-to-end accuracy on a 400-case labelled set is 74%.

- **Choose the method.** Because it is a multi-stage program, the team uses a module-aware optimiser that tunes each stage's instructions and examples against the end-to-end metric, with reflective proposals that read each stage's trace.
- **Protect the policy.** The legal wording in the letter stage is frozen; only the extraction and checking stages' instructions and examples may change.
- **Guard against overfitting.** 200 cases for optimisation, 100 for validation and selection, 100 locked away for the final test.
- **Result.** After about 1,500 pipeline runs, validation accuracy is 83% and test accuracy 81%. Reading the winning extraction prompt, the team finds one valuable new instruction (dates of loss must be taken from the claimant's statement, not the email date) and one odd one (a repeated phrase) that an ablation shows to be noise; they keep the first and drop the second.

The numbers are illustrative. The pattern of constraining the search, holding out data and reading the result applies to any optimiser.

## Exercises

**11.1** For each family in Section 11.2, name the kind of task it would suit best and one way it can fail.

**11.2** In the Section 11.3 listing, remove the clashes (set every entry of `CLASHES` to an empty set). Predict which strategy now does best, then run it. What does this say about when Pareto selection is worth its extra bookkeeping?

**11.3** An optimiser produces a prompt that scores 6 points higher on validation and contains the sentence "Answers that mention the word 'policy' are preferred." Using Section 11.5, decide what to do with it and how you would test your decision.
