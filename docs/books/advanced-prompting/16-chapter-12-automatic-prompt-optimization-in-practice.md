# Chapter 12: Automatic prompt optimization in practice


PAW Ch. 11 introduced the idea that models can write and improve prompts, citing early work on automatic instruction generation and the DSPy framework. This chapter covers how the main optimisation methods work, how to run an optimisation loop that produces gains you can trust, and when not to bother. The central danger is the same one Chapter 11 warned about, magnified: an optimiser that tries hundreds of variants against a small test set will find a variant that fits that set’s quirks rather than the task.

## 12.1 The methods

| Method | What it searches | How it proposes changes | Source |
| --- | --- | --- | --- |
| Instruction induction (APE) | Instruction text | A model proposes candidates from examples; the best-scoring are kept | PAW Ch. 11 |
| Optimisation by prompting (OPRO) | Instruction text | A meta-prompt shows past candidates with their scores; the model proposes better ones | [Yang et al., 2023](https://arxiv.org/abs/2309.03409) |
| Evolutionary (Promptbreeder) | Instructions and the mutation prompts themselves | Mutation and selection over a population of prompts | [Fernando et al., 2023](https://arxiv.org/abs/2309.16797) |
| Program optimisation (DSPy, MIPRO) | Instructions and few-shot examples for every step of a pipeline | Bootstraps examples from successful runs; searches instruction and example combinations | [Khattab et al., 2023](https://arxiv.org/abs/2310.03714); [Opsahl-Ong et al., 2024](https://arxiv.org/abs/2406.11695) |
| Textual gradients (TextGrad) | Any text variable in a system | A model writes critiques (“gradients”) that are applied as edits | [Yuksekgonul et al., 2024](https://arxiv.org/abs/2406.07496) |

All of them share one structure: a space of candidate prompts, a way to propose new candidates, a metric, and a selection rule. The differences matter less in practice than the quality of the metric and the data. An optimiser is only as good as the thing it optimises against.

## 12.2 A practical optimisation loop

The version most teams should run first is simple and can be built in an afternoon:

1. **Freeze a metric** you trust (Chapter 11: validated judge or exact checks) and a cost limit.
2. **Split the data three ways:** a training pool (examples the optimiser may use as few-shot demonstrations and read failures from), a development set (to score candidates), and a test set the optimiser never sees.
3. **Propose.** Give a strong model the current prompt, a sample of failures from the training pool with the correct outputs, and instructions to propose a few revised prompts, each with a one-line rationale. Also try selecting different few-shot examples from the training pool.
4. **Score** each candidate on the development set, with several runs per case if outputs vary.
5. **Keep the best,** and loop for a fixed number of rounds or until improvements stop.
6. **Confirm once** on the test set, with a paired comparison against the original (Ch. 11). Report the test score, not the development score.
7. **Read the winning prompt.** Optimisers sometimes find degenerate tricks: hard-coding an answer that is common in the data, or instructions that only make sense for one dataset. A person must approve the prompt before it ships.

## 12.3 Overfitting, demonstrated

The toy model below makes the danger concrete. A prompt is a set of optional components. Each component has a true effect on the pass rate, plus case-specific quirks that do not generalise. A hill-climbing optimiser sees only development-set scores.

```python
import random

# A toy world: a prompt is a set of optional components (rules or examples).
# Each component has a true effect on pass probability, plus case-specific
# quirks that do not generalise. The optimiser only sees dev-set scores.
rng = random.Random(42)
COMPONENTS = [f"c{i}" for i in range(12)]
TRUE = {c: rng.choice([0.04, 0.02, 0.0, 0.0, -0.01, -0.03]) for c in COMPONENTS}

def make_cases(n, seed):
    r = random.Random(seed)
    return [{"base": r.uniform(0.5, 0.8), "u": r.random(),
             "quirk": {c: r.gauss(0, 0.08) for c in COMPONENTS}} for _ in range(n)]

def score(prompt, cases):
    total = 0
    for case in cases:
        p = case["base"] + sum(TRUE[c] + case["quirk"][c] for c in prompt)
        total += case["u"] < min(1, max(0, p))      # fixed draw per case: deterministic
    return total / len(cases)

def hill_climb(cases, rounds=20):
    best, best_s = set(), score(set(), cases)
    for _ in range(rounds):
        improved = False
        for c in COMPONENTS:
            cand = best ^ {c}                        # try adding or removing one component
            s = score(cand, cases)
            if s > best_s:
                best, best_s, improved = cand, s, True
        if not improved:
            break
    return best, best_s

dev, test = make_cases(30, seed=1), make_cases(2000, seed=2)
chosen, dev_s = hill_climb(dev)
truly_good = {c for c in COMPONENTS if TRUE[c] > 0}
print(f"baseline:  dev {score(set(), dev):.3f}  test {score(set(), test):.3f}")
print(f"optimised: dev {dev_s:.3f}  test {score(chosen, test):.3f}   components {sorted(chosen)}")
print(f"oracle:    dev {score(truly_good, dev):.3f}  test {score(truly_good, test):.3f}   components {sorted(truly_good)}")
big_dev = make_cases(300, seed=3)
chosen2, dev2 = hill_climb(big_dev)
print(f"optimised on 300 dev cases: dev {dev2:.3f}  test {score(chosen2, test):.3f}   components {sorted(chosen2)}")
```

Output:

```text
baseline:  dev 0.600  test 0.658
optimised: dev 0.867  test 0.759   components ['c1', 'c2', 'c7']
oracle:    dev 0.833  test 0.802   components ['c1', 'c2', 'c5', 'c6', 'c7', 'c9']
optimised on 300 dev cases: dev 0.827  test 0.802   components ['c1', 'c2', 'c5', 'c6', 'c7', 'c9']
```

Optimising on 30 cases reports a development score of 86.7%, higher than the truly best prompt achieves on the same cases, but delivers only 75.9% on fresh data: it found a combination that suits those 30 cases’ quirks and missed three genuinely helpful components. With 300 development cases, the same optimiser finds exactly the truly helpful set, and its development score (82.7%) is an honest guide to the test score (80.2%). The lesson: the development set must be large enough for the number of candidates you try, and the only trustworthy number is the one from data the optimiser never saw.

## 12.4 What to optimise, and what to leave alone

- **Good targets:** few-shot example selection; instruction wording for well-defined tasks with exact or reliable metrics (classification, extraction, routing); per-step prompts in a pipeline where each step has its own metric.
- **Poor targets:** open-ended writing where the metric is a judge you have not validated; safety and policy instructions, where an optimiser may trade correctness on rare but critical cases for average gains; and anything where the data is small.
- **Constrain the search.** Fix the parts that encode requirements (format, safety rules, scope) and let the optimiser change only the rest. Review every diff.
- **Watch cost.** An optimisation run multiplies the evaluation cost by the number of candidates and rounds. Estimate it before starting, and use a cheaper model for proposals if the scoring model is expensive.

## 12.5 Prompts across models

Optimised prompts often transfer poorly between models: wording tuned to one model’s quirks may not suit another. Treat a model change as a reason to re-run optimisation, starting from the readable, human-approved prompt rather than the last optimised variant. Keeping the clean, human-authored version alongside the optimised one makes this possible (Ch. 13).

## Worked example: optimising a routing prompt

A support platform routed tickets to 14 queues with a hand-written prompt scoring 88% on a 600-ticket development set. The team ran a DSPy-style loop: a strong model proposed instruction revisions from batches of misrouted tickets, and a search chose 8 few-shot examples from a 2,000-ticket training pool. After six rounds the development score was 94%.

On the untouched 800-ticket test set, the optimised prompt scored 92.6% against the original’s 88.4%, a paired improvement with a bootstrap interval of roughly 2.9 to 5.5 points. A reviewer read the new prompt and removed one instruction (“Tickets mentioning ‘Zeta’ go to Enterprise”), which encoded a single large customer’s name: it was true for the past quarter’s data and would have misrouted tickets once that customer moved plans. Removing it cost 0.3 points on the test set, a price worth paying.

## Exercises

**12.1** Why is the development score of the winning candidate an overestimate of its true performance, even if the optimiser never saw the test set?

**12.2** You can afford 5,000 model calls for optimisation. Your development set has 100 cases and you plan 3 runs per case. How many candidate prompts can you score? Would you rather have more candidates or more development cases?

**12.3** Name two instructions an optimiser might add that should be rejected in review, and explain why.
