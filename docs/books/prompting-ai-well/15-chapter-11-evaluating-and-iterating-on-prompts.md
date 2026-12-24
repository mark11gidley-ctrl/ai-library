# Chapter 11: Evaluating and iterating on prompts


A prompt is not finished when it works on the example you had in mind; it is finished when it passes a test set of realistic cases, including the hard ones, at a rate you have measured. Evaluation turns prompting from guesswork into engineering.

## 11.1 Define success before writing the prompt

Write down what a good output is, in terms you can check. Strong success criteria are:

- **Specific:** “Classifies tickets into the correct category” rather than “works well”.
- **Measurable:** “At least 95% category accuracy on the test set; no urgent ticket labelled low.”
- **Tied to the real goal:** if the goal is that support leads act on summaries, measure whether a summary contains the action needed, not just whether it is fluent.
- **Inclusive of costs:** latency, token cost and failure rate matter alongside quality.

## 11.2 Build a test set

A test set is a collection of inputs, each with an expected output or a way to judge the output.

1. **Start from real data.** Sample real inputs (anonymized where needed). Synthetic inputs miss the strange things real users send.
2. **Cover the distribution and the edges.** Include typical cases, rare categories, empty or very long inputs, ambiguous cases, inputs in other languages and adversarial inputs.
3. **Size it to the decision.** Twenty well-chosen cases catch gross problems during development. A few hundred are needed to detect a change of a few percentage points with any confidence.
4. **Keep examples and tests separate.** Never put a test case in the prompt as a few-shot example.
5. **Add every production failure** as a new test case, so it cannot silently come back.

## 11.3 Ways to grade

| Method | Good for | Watch out for |
| --- | --- | --- |
| Exact or rule-based match | Labels, extracted fields, JSON validity, length limits | Too strict for free text |
| Code execution | Generated code (run the tests), maths (check the number) | Needs a safe sandbox |
| Model-graded (LLM as judge) | Tone, helpfulness, faithfulness to sources, rubric scoring | Judge biases; must be validated against humans |
| Human review | Final quality bar, subtle domain judgment, calibrating the judge | Slow and costly; reviewers disagree too |

**Model grading** is now standard practice. A study using strong models as judges of chatbot answers found over 80% agreement with human preferences, similar to the agreement between humans, but also documented position bias (favouring the first answer), verbosity bias (favouring longer answers) and self-enhancement bias ([Zheng et al., 2023](https://arxiv.org/abs/2306.05685)). To use judges well:

- Give a specific rubric with a scale and definitions, not “rate the quality 1 to 10”.
- Ask for a short justification before the score.
- For pairwise comparisons, run both orders and count only consistent preferences.
- Check the judge against 30 to 50 human-graded cases before trusting it.

## 11.4 The iteration loop

Prompt improvement is a loop:

1. Run the current prompt on the full test set, several times if outputs vary.
2. Read the failures, not just the score. Group them by cause.
3. Change one thing that addresses the largest group.
4. Re-run the full set and compare with the previous version.
5. Keep the change only if it helps overall without new regressions; record the result.
6. Return to step 2.

Reading failures is the step most people skip and the one that matters most. A score tells you that something is wrong; only the outputs tell you what.

## 11.5 A minimal evaluation harness

```python
import json, statistics

def run_eval(prompt_version, cases, call_model, grade, runs=3):
    """cases: list of {"id", "input", "expected"}; grade returns 0 or 1."""
    results = []
    for case in cases:
        scores = []
        for _ in range(runs):
            output = call_model(prompt_version["system"],
                                [{"role": "user", "content": case["input"]}])
            scores.append(grade(output, case["expected"]))
        results.append({"id": case["id"], "mean": statistics.mean(scores),
                        "flaky": 0 < sum(scores) < runs})
    overall = statistics.mean(r["mean"] for r in results)
    failures = [r["id"] for r in results if r["mean"] < 1]
    flaky = [r["id"] for r in results if r["flaky"]]
    return {"version": prompt_version["name"], "score": round(overall, 3),
            "failures": failures, "flaky": flaky}
```

The `flaky` list matters: a case that passes on some runs and fails on others is telling you the prompt is underspecified for that input. Open-source tools such as promptfoo, and the evaluation consoles in most vendor platforms, provide the same loop with dashboards and versioning.

## 11.6 Automatic prompt optimization

Models can write and improve prompts. Early work showed a model could generate and select instructions that matched or beat human-written prompts on many benchmark tasks ([Zhou et al., 2022](https://arxiv.org/abs/2211.01910)). Frameworks such as DSPy treat prompts as parameters of a program and optimize instructions and examples against a metric ([Khattab et al., 2023](https://arxiv.org/abs/2310.03714)). A simple, practical version: give a strong model your prompt, a set of failing cases with the correct outputs, and ask it to propose a revised prompt and explain each change. Always validate the proposal on the full test set; optimizers can overfit to the cases they see.

## Worked example: from “looks good” to measured

A team’s ticket classifier “looked good” on ten tickets. They built a 200-ticket test set from last month’s real tickets. The first run scored 86%. Reading the 28 failures showed two groups: 15 were tickets mentioning a refund for a bug, split inconsistently between *billing* and *bug*, and 9 were very short tickets (“help!!”) labelled with confident categories. Two changes followed, one at a time: a rule (“if a ticket reports a malfunction, label it bug even if it mentions money; add the tag refund\_requested”) and a new category *needs\_info* for tickets too short to classify. The score rose to 94%, and the remaining failures were genuinely ambiguous tickets that human agents also disagreed on.

## Exercises

**11.1** Write three measurable success criteria for a prompt that drafts replies to customer reviews.

**11.2** Your judge model prefers answer A in order (A, B) and answer B in order (B, A). What does this mean and how should you record it?

**11.3** A prompt change raises your score from 90% to 91% on a 50-case test set. Should you ship it? What else would you check?
