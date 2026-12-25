# Chapter 1: Prompts as systems


In production, the thing you are engineering is never just the prompt. It is the prompt plus everything that surrounds it at the moment of the call: the model and its version, the sampling settings, the template variables, the retrieved documents, the tool results, the conversation so far, and the parser that reads the output. A change to any of these changes behaviour. This chapter gives you the mental model and the arithmetic for treating that whole bundle as one system with a measurable failure rate.

## 1.1 The prompt system

A useful definition: a *prompt system* is the function from an input (a user request, a document, an event) to an output that your application acts on. It has these parts:

| Part | Examples | Typical way it breaks |
| --- | --- | --- |
| Model | Model family, version, snapshot date | A silent upgrade changes tone, length or format |
| Settings | Temperature, maximum output tokens, reasoning effort | Output cut off; more variation than expected |
| Static instructions | System prompt, rules, examples | Rules conflict; examples overfit |
| Dynamic context | Retrieved passages, tool results, user profile, history | Wrong or stale context; too much context |
| Template | How variables are inserted, escaping, ordering | A variable is empty; user text breaks a delimiter |
| Output handling | Parser, validator, retries, fallbacks | A valid-looking output is silently misread |

Two consequences follow. First, a test set must exercise the whole system, not the static prompt in isolation: a prompt tested with hand-picked context will behave differently with what your retriever actually returns. Second, every part is a place to fix a problem. A prompt change is often not the cheapest or most reliable fix (Section 1.4).

## 1.2 Errors compound

Suppose a pipeline has five steps, each correct 95% of the time, and an error in any step ruins the result. If errors are independent, the pipeline is correct with probability 0.95⁵ ≈ 0.77. Nearly one result in four is wrong, although every step “works well”.

The general rule: for *n* independent steps with success rates *p₁ … pₙ*, end-to-end success is their product. This has three practical uses.

1. **Budgeting.** If the product needs 90% end to end across four steps, each step needs about 97.4% (the fourth root of 0.9). That tells you which steps need the most work before you write a word.
2. **Fewer, stronger steps.** Splitting a task into steps helps when each step becomes much more reliable (PAW Ch. 6). It hurts when it only adds more places to fail. Merge steps that are individually weak and tightly coupled.
3. **Checks between steps.** A validator that catches a step’s errors and retries converts a 95% step into a much better one. If a check catches 80% of the errors and a retry succeeds 95% of the time, the step’s failure rate falls from 5% to roughly 1.2%.

Real errors are rarely independent: a hard input tends to break several steps at once. Treat the product rule as a first estimate, and measure the end-to-end rate directly.

## 1.3 Variance is part of quality

A prompt that passes a case on four runs out of five is not 80% good on that case; it is unreliable on that case. Users see one run, not the average. Two measures make this concrete for a case where a single run passes with probability *p*:

- **pass@k**, the chance that *at least one* of *k* runs passes: 1 − (1 − p)ᵏ. This is the right measure when a person or a verifier can pick the best of several attempts.
- **pass^k** (read “pass hat k”), the chance that *all k* runs pass: pᵏ. This is the right measure when every run reaches a user. It was popularised by the τ-bench agent benchmark ([Yao et al., 2024](https://arxiv.org/abs/2406.12045)), which found agents whose single-run success looked acceptable but fell steeply when required to succeed consistently.

The listing below estimates both from repeated runs of a test set and shows how a small per-run failure rate turns into a large consistency problem.

```python
from math import comb

def pass_at_k(n, c, k):
    """Unbiased pass@k from n runs with c passes (Chen et al., 2021 estimator)."""
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)

def pass_hat_k(n, c, k):
    """Estimate of P(all k runs pass) from n runs with c passes."""
    if c < k:
        return 0.0
    return comb(c, k) / comb(n, k)

# 10 runs per case on a 6-case test set: number of passing runs per case
passes = {"refund-1": 10, "refund-2": 10, "outage-1": 9,
          "outage-2": 8, "vague-1": 6, "legal-1": 10}
n = 10
for k in (1, 3, 5):
    at = sum(pass_at_k(n, c, k) for c in passes.values()) / len(passes)
    hat = sum(pass_hat_k(n, c, k) for c in passes.values()) / len(passes)
    print(f"k={k}: pass@k={at:.3f}  pass^k={hat:.3f}")
```

Output:

```text
k=1: pass@k=0.883  pass^k=0.883
k=3: pass@k=0.994  pass^k=0.722
k=5: pass@k=1.000  pass^k=0.624
```

At k = 1 the two measures agree at 88%. Ask for five consistent runs in a row and the expected rate falls to 62%, while pass@5 rises to 100%. The same prompt looks excellent or mediocre depending on which question you ask. The cases at 6/10 and 8/10 are where the prompt is underspecified, and they are where to look first. The unbiased pass@k estimator is from the HumanEval paper ([Chen et al., 2021](https://arxiv.org/abs/2107.03374)).

## 1.4 Where to fix a problem

When a prompt system fails, there are usually several possible fixes. Prefer the one that is most reliable and cheapest to maintain:

1. **Fix the input.** Clean, complete, correctly retrieved context beats any instruction telling the model to cope with bad context.
2. **Fix it in code.** Anything deterministic (date arithmetic, unit conversion, sorting, a lookup, a format check) belongs in code or a tool, not in an instruction.
3. **Constrain the output.** Use schemas and constrained decoding (Chapter 7) rather than instructions about format.
4. **Fix the prompt.** Clarify, add a rule with its reason, add a contrasting example.
5. **Change the model or its settings.** A stronger model, more reasoning effort, or lower temperature.
6. **Change the product.** Ask the user a question, show uncertainty, or route the case to a person.

A rule of thumb: if the fix you are about to write starts “always remember to…” or “never forget…”, ask whether code could make the mistake impossible instead.

## 1.5 The specification stack

Treat a prompt system as four layers that must agree:

- **Intent:** what the business or user actually needs (“support leads can act on the summary without opening the ticket”).
- **Specification:** checkable success criteria (“the summary names the customer’s requested action, or says none was requested”).
- **Prompt:** the instructions, context and examples.
- **Tests:** cases that check the specification, including hard and adversarial ones.

Most production failures are a disagreement between two layers: a prompt that encodes an outdated specification, or tests that check fluency when the intent was actionability. When something goes wrong, ask which layer is out of step before editing the prompt.

## Worked example: budgeting a four-step pipeline

A team builds a pipeline that reads an inbound sales email, classifies it, extracts the order details, drafts a reply and checks the draft. Measured on 300 real emails, the steps score 98% (classify), 91% (extract), 96% (draft) and 97% (check). The product goal is 90% end to end.

- **Predicted end to end:** 0.98 × 0.91 × 0.96 × 0.97 ≈ 0.83. The measured end-to-end rate was 0.81, slightly lower because the hardest emails broke more than one step.
- **Where the gap is:** extraction is the weakest step. Raising it to 97% alone predicts 0.98 × 0.97 × 0.96 × 0.97 ≈ 0.885; adding a validator that checks extracted totals against line items and retries brings extraction to about 98.5% and the pipeline to about 0.90.
- **What not to do:** rewriting the drafting prompt, which reviewers complained about most because drafts are what they read, would have moved the end-to-end rate by at most a point or two.

The lesson is general: complaints come from the most visible step; failures come from the weakest. Measure each step.

## Exercises

**1.1** A three-step pipeline has step accuracies 0.99, 0.93 and 0.97. What end-to-end accuracy do you expect if errors are independent? Which step would you improve first, and why?

**1.2** A case passes on 7 of 10 runs. Estimate pass@3 and pass^3 for that case. Which matters for a customer-facing chatbot, and which for a code generator whose outputs are checked by unit tests?

**1.3** A model sometimes writes dates in the wrong format, and a teammate proposes adding “ALWAYS use ISO 8601 dates” to the system prompt. Using Section 1.4, propose a more reliable fix.
