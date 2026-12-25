# Chapter 13: Production prompt operations


A prompt in production is a dependency like any library: it has versions, it can break, and changes to it should go through review, testing and staged release. PAW Ch. 12 covered keeping prompts in versioned template files. This chapter covers the operational system around them: release gates, staged rollouts, monitoring, model migrations, cost control and incident response.

## 13.1 The prompt lifecycle

1. **Author** the change in a branch, with the reason and the expected effect.
2. **Review** it like code: a second person reads the diff and the evaluation report (Ch. 11).
3. **Gate** it automatically: the evaluation suite runs in continuous integration, and a release gate blocks regressions (Section 13.2).
4. **Roll out** in stages: shadow traffic, then a small share of live traffic, then everyone (Section 13.3).
5. **Monitor** live behaviour against the expectations set in testing (Section 13.4).
6. **Retire** old versions only when nothing depends on them, keeping the record of what each version did.

Every production response should log the prompt version, the model identifier, the settings and the template variables (or a privacy-safe reference to them). Without that, you cannot reproduce a reported failure or know which change caused it.

## 13.2 Release gates

A release gate turns your evaluation into a decision rule that runs on every change. A good gate checks more than the overall score:

- **No significant overall regression,** using a paired test on the same cases (Ch. 11).
- **No regression at all on critical cases:** safety, legal, high-value customers, previously fixed incidents. These are often a small share of the test set, which is exactly why an overall score hides them.
- **Cost and latency within limits,** because a prompt change that adds 2,000 tokens of instructions is also a budget change.

```python
import math

def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2**n)

def release_gate(baseline, candidate, critical_groups, max_cost_ratio=1.15, max_p95_ms=4000):
    """baseline/candidate: {case_id: {"pass": 0/1, "group": str, "cost": float, "ms": int}}
    on the same cases. Returns (ok, reasons)."""
    reasons = []
    ids = baseline.keys() & candidate.keys()
    b = sum(baseline[i]["pass"] and not candidate[i]["pass"] for i in ids)   # regressions
    c = sum(candidate[i]["pass"] and not baseline[i]["pass"] for i in ids)   # fixes
    p = mcnemar_exact(b, c)
    if b > c and p < 0.10:
        reasons.append(f"overall regression: {b} broken vs {c} fixed (p={p:.3f})")
    for g in critical_groups:
        broken = [i for i in ids if baseline[i]["group"] == g
                  and baseline[i]["pass"] and not candidate[i]["pass"]]
        if broken:
            reasons.append(f"critical group '{g}' regressed on {sorted(broken)}")
    cost_ratio = sum(candidate[i]["cost"] for i in ids) / sum(baseline[i]["cost"] for i in ids)
    if cost_ratio > max_cost_ratio:
        reasons.append(f"cost up {cost_ratio - 1:.0%} (limit {max_cost_ratio - 1:.0%})")
    lat = sorted(candidate[i]["ms"] for i in ids)
    p95 = lat[min(len(lat) - 1, math.ceil(0.95 * len(lat)) - 1)]
    if p95 > max_p95_ms:
        reasons.append(f"p95 latency {p95} ms (limit {max_p95_ms} ms)")
    summary = f"fixed {c}, broke {b}, cost x{cost_ratio:.2f}, p95 {p95} ms"
    return (not reasons), reasons, summary

# Illustrative results on 8 cases (real gates run hundreds)
base = {f"t{i}": {"pass": 1, "group": "general", "cost": 1.0, "ms": 1800} for i in range(1, 9)}
base["t2"]["pass"] = 0; base["t7"]["group"] = "safety"; base["t8"]["group"] = "safety"
cand = {k: dict(v) for k, v in base.items()}
cand["t2"]["pass"] = 1                       # fixed
cand["t8"]["pass"] = 0                       # broke a safety case
for v in cand.values():
    v["cost"], v["ms"] = 1.08, 2100
ok, reasons, summary = release_gate(base, cand, critical_groups=["safety"])
print("PASS" if ok else "BLOCK", "|", summary)
for r in reasons:
    print(" -", r)
```

Output:

```text
BLOCK | fixed 1, broke 1, cost x1.08, p95 2100 ms
 - critical group 'safety' regressed on ['t8']
```

The overall picture is neutral (one fixed, one broken) and cost and latency are within limits, but the broken case is a safety case, so the gate blocks the release and names the case. A person can still override a gate, but the override should be explicit and recorded.

## 13.3 Staged rollout

Offline tests never cover everything users send. Stage the release:

- **Shadow mode:** the new prompt runs on a copy of live traffic, its outputs are logged and graded, and users still see the old version. This finds failures on real inputs at no user risk, at the cost of double inference on the shadowed share.
- **Canary:** a small share of users (for example 1% to 5%) receive the new version. Compare online metrics between the groups, with automatic rollback if a guard metric crosses a threshold.
- **Full rollout** once the canary is stable for long enough to cover daily and weekly patterns.

## 13.4 Monitoring

Good monitoring combines cheap signals on all traffic with expensive signals on a sample:

| Signal | Example | Coverage |
| --- | --- | --- |
| Operational | Errors, timeouts, latency, tokens per request, cache hit rate | All traffic |
| Format | Parse failures, schema-validation retries, empty outputs | All traffic |
| Behavioural | Refusal rate, abstention rate, average length, tool calls per task, language mismatch | All traffic |
| User | Thumbs down, rephrased questions, escalations to a person, abandonment | All traffic |
| Quality | Rubric scores from a validated judge; human review | A sample, for example 1% plus all flagged cases |

Alert on *changes* in these signals, not only on absolute thresholds: a sudden rise in average length or refusal rate is often the first sign of a model update or an upstream data change. Feed every confirmed failure back into the test set (PAW Ch. 11).

## 13.5 Model migrations

Models are updated and retired regularly, and a prompt tuned for one model is a hypothesis about the next. A migration playbook:

1. Run the full evaluation suite on the new model with the current prompt, several runs per case.
2. Compare per group, and read the differences, not just the scores. New models often differ in length, formatting, refusal behaviour and how literally they follow instructions.
3. Simplify before adding. Instructions that compensated for an old model’s weaknesses (forceful emphasis, repeated warnings, step-by-step scaffolding) may now cause over-application on a stronger model (Ch. 3). Try removing them first.
4. Re-run optimisation if you use it (Ch. 12), starting from the human-authored prompt.
5. Roll out in stages as for any change, and keep the old model available for rollback until the new one is proven.

Pin model versions in production where the vendor allows it, so that upgrades happen when you choose rather than when the vendor does.

## 13.6 Cost and latency engineering

The main levers, roughly in order of effort:

- **Prompt caching** for stable prefixes (Ch. 2).
- **Shorter prompts** through ablation (Ch. 3): every removed instruction saves tokens on every call.
- **Output limits:** cap maximum tokens and ask for concise formats; output tokens usually cost more than input tokens and dominate latency.
- **Routing** easy requests to smaller, cheaper models (Ch. 6), with quality measured per route.
- **Batch interfaces** for work that is not interactive; vendors typically price batch processing below real-time calls.
- **Fewer calls:** collapse pipeline steps that do not earn their cost (Ch. 6).

## 13.7 Incidents

When a prompt system misbehaves in production, treat it like any incident: contain (roll back to the last good prompt or model version, which is why versions must be deployable in minutes), diagnose with logged prompts and outputs, fix, add the triggering cases to the test set and the release gate, and write a short review that records what the gate missed and why.

## Worked example: a silent model update

A company’s document-summary feature used a model alias that always pointed to the vendor’s latest version. One Monday, the format-failure monitor showed parse errors rising from 0.2% to 3%, and the average summary length had grown by 40%. Logs showed a new model version behind the alias. The on-call engineer pinned the previous version within 20 minutes, and errors returned to normal.

The migration was then done properly. The suite showed the new model was better on content quality but often wrapped JSON in explanatory text, and treated “be thorough” (added a year earlier to coax longer summaries from the old model) as licence to write at length. Two changes fixed both: structured outputs replaced instruction-only JSON formatting, and the “thorough” instruction was replaced with explicit length limits. After a week in canary, the new model went to everyone, pinned, and the team added a weekly check for new versions behind every alias they used.

## Exercises

**13.1** List the fields you would log with every production response to make failures reproducible, and say which ones need privacy protection.

**13.2** Your refusal rate rises from 1.5% to 4% overnight with no deploy on your side. List three possible causes and the first check for each.

**13.3** Write a release-gate policy (in words) for a medical-appointment booking assistant, including which groups are critical.
