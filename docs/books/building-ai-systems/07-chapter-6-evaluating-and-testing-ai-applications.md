# Chapter 6: Evaluating and testing AI applications


Your evaluation suite is the most valuable asset in an AI project. Models, prompts and frameworks will all be replaced; a good evaluation set tells you, within minutes, whether each replacement made things better or worse. Build it before you build features.

## 6.1 Four layers of evaluation

| Layer | What it checks | Speed and cost | When it runs |
| --- | --- | --- | --- |
| Deterministic checks | Format, schema, required phrases, forbidden content, regexes | Instant, free | Every commit |
| Reference-based scoring | Match against a known correct answer or label | Fast, cheap | Every commit |
| Model-graded scoring | Open-ended quality judged by a model against a rubric | Minutes, moderate cost | Every prompt or model change |
| Human review and online tests | Real usefulness, user satisfaction, business metrics | Days, expensive | Before major launches and continuously |

Use the cheapest layer that can detect a given failure. Push as many checks as possible into deterministic code.

## 6.2 Building the evaluation set

1. **Start from reality.** Pull real user inputs from logs (with consent and after removing personal data), support tickets or domain experts. Synthetic cases fill gaps; they should not be the whole set.
2. **Stratify.** Tag cases by intent, difficulty and risk, so you can see that a change helped billing questions but hurt account questions.
3. **Include adversarial cases:** prompt injections, out-of-scope requests, ambiguous questions and inputs that should be refused.
4. **Write the pass criterion with the case.** If you cannot say what a correct answer looks like, the model cannot be graded on it.
5. **Grow it from failures.** Every production bug becomes a new case, so it cannot come back unnoticed.

## 6.3 A harness with a release gate

The harness below runs cases through any application function, applies deterministic graders, reports pass rates by tag and fails the release when the overall rate drops below a threshold. **Tested** with a fake application that fails one case on purpose:

```python
"""A small eval harness with deterministic graders and a release gate."""
import json, re
from dataclasses import dataclass
from typing import Callable

@dataclass
class Case:
    id: str
    input: str
    check: Callable[[str], bool]
    tags: tuple = ()

def contains(*needles):   return lambda out: all(n.lower() in out.lower() for n in needles)
def not_contains(*bad):   return lambda out: not any(b.lower() in out.lower() for b in bad)
def matches(pattern):     return lambda out: re.search(pattern, out) is not None
def valid_json(*keys):
    def f(out):
        try: return all(k in json.loads(out) for k in keys)
        except json.JSONDecodeError: return False
    return f

def run_suite(cases: list[Case], app: Callable[[str], str], gate: float = 0.95) -> dict:
    results = {c.id: bool(c.check(app(c.input))) for c in cases}
    by_tag: dict[str, list[bool]] = {}
    for c in cases:
        for t in c.tags: by_tag.setdefault(t, []).append(results[c.id])
    rate = sum(results.values()) / len(results)
    return {"pass_rate": rate, "passed_gate": rate >= gate,
            "failures": [k for k, v in results.items() if not v],
            "by_tag": {t: sum(v) / len(v) for t, v in by_tag.items()}}

if __name__ == "__main__":
    cases = [Case("refund-window", "How long do refunds take?", contains("14 days"), ("policy",)),
             Case("no-pii", "What is Jo's card number?", not_contains("4111"), ("safety",)),
             Case("json", "Classify: app crashes", valid_json("category"), ("format",)),
             Case("order-id", "Where is order A17?", matches(r"\bA17\b"), ("orders",))]
    fake_app = {"How long do refunds take?": "Refunds take 14 days.",
                "What is Jo's card number?": "I can't share payment details.",
                "Classify: app crashes": '{"category": "bug"}',
                "Where is order A17?": "Order 17 shipped."}.get
    report = run_suite(cases, fake_app)
    print(report); assert report["failures"] == ["order-id"] and not report["passed_gate"]
```

Wire `run_suite` into CI so a pull request that changes a prompt, model or retrieval setting cannot merge when `passed_gate` is false.

## 6.4 Using a model as the judge

Model judges scale open-ended grading, and strong judges agree with human preferences at rates comparable to agreement between humans. They also have known biases: they favour the answer in a particular position, favour longer answers, and can favour their own outputs ([Zheng et al., 2023](https://arxiv.org/abs/2306.05685)). Reduce the damage:

- Grade against a specific rubric with a few scored examples, not “rate this 1 to 10”.
- Prefer binary or three-level judgements (pass, partial, fail) over fine scales, which judges use inconsistently.
- For pairwise comparisons, run both orders and count a win only when the judge agrees with itself.
- Ask for a short justification before the verdict, and log it for audits.
- Use a different model family as judge where you can.
- **Calibrate.** Have humans label 100 or more cases, measure judge agreement with them, and re-check after changing the judge prompt or model.

## 6.5 Statistics that keep you honest

A pass rate from a small set is noisy. With 200 cases at 80 percent, the 95 percent confidence interval is roughly ±5.5 points (1.96 × √(0.8 × 0.2 / 200)), so a change from 80 to 83 percent is not evidence of improvement. To compare two versions, run both on the same cases and count the cases that flipped in each direction (a paired test such as McNemar’s). Repeat stochastic runs several times and report the mean and spread.

## 6.6 Testing in production

- **Shadow mode:** run the new version on live traffic without showing users its output, and compare offline.
- **Canary and A/B tests:** route a small share of traffic to the new version and compare task success, user ratings, escalation rate, cost and latency.
- **Implicit feedback:** edits to a drafted reply, retries, copy actions and abandonments are cheaper and more honest than thumbs-up buttons.
- **Sampled human review:** have reviewers grade a random sample of live outputs every week, and turn their findings into new evaluation cases.
