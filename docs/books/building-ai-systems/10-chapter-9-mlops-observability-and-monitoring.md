# Chapter 9: MLOps, observability and monitoring


In production, an AI system fails quietly: the service stays up while answers get worse. Classic monitoring catches outages. AI monitoring must also catch quality drift, cost spikes and unsafe outputs, which means logging enough to reconstruct and grade any response after the fact.

## 9.1 What to record for every request

| Field | Why |
| --- | --- |
| Request and trace id, user or tenant id (pseudonymous) | Join logs across services; investigate complaints |
| Model id, prompt id and version, configuration | Know exactly what produced the output |
| Retrieved document ids and scores | Diagnose retrieval versus generation failures |
| Tool calls, arguments and results | Audit agent behaviour |
| Input and output tokens, cached tokens | Cost attribution |
| TTFT, total latency, retries, errors | Performance and reliability |
| Guardrail and filter decisions | Safety auditing |
| User feedback and downstream outcome | Quality signal |

Full prompts and outputs are the most useful field and the most sensitive. Store them with access controls, a retention limit and personal-data redaction, and get legal and privacy sign-off on what you keep.

## 9.2 Tracing

A single user request may involve query rewriting, two searches, a reranker, three model calls and a tool call. Record each step as a span in a trace so you can see where time, money and errors went. OpenTelemetry has generative-AI semantic conventions defining standard attribute names for model calls, token usage and agent steps; they now live in their own repository and are still marked as in development, so expect changes ([semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai)). Many LLM observability platforms ingest OpenTelemetry data.

The minimal span logger below shows the shape of the data. In production, replace the `print` with an OpenTelemetry exporter.

## 9.3 Detecting drift

Inputs change: new products launch, users find new uses, an upstream system changes its format. Track the distribution of simple features over time, such as prompt length, language, topic classifier output and retrieval scores, and alert when it shifts. The population stability index (PSI) compares binned distributions; a common rule of thumb treats values below 0.1 as stable and above 0.25 as a significant shift. Drift is a prompt to look, not proof of a problem; confirm with quality metrics. **Tested**:

```python
"""Population stability index for drift, and a minimal span logger."""
import json, time, uuid, contextlib, numpy as np

def psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    edges = np.quantile(expected, np.linspace(0, 1, bins + 1)); edges[0], edges[-1] = -np.inf, np.inf
    e = np.histogram(expected, edges)[0] / len(expected)
    a = np.histogram(actual, edges)[0] / len(actual)
    e, a = np.clip(e, 1e-6, None), np.clip(a, 1e-6, None)
    return float(np.sum((a - e) * np.log(a / e)))

@contextlib.contextmanager
def span(name: str, trace_id: str, **attrs):
    start = time.perf_counter(); rec = {"trace_id": trace_id, "span": name, **attrs}
    try:
        yield rec
        rec["status"] = "ok"
    except Exception as e:
        rec["status"] = f"error: {e}"; raise
    finally:
        rec["ms"] = round(1000 * (time.perf_counter() - start), 2)
        print(json.dumps(rec))          # ship to your log pipeline / OpenTelemetry exporter

if __name__ == "__main__":
    rng = np.random.default_rng(1)
    base = rng.normal(400, 80, 5000)            # e.g. prompt length last month
    print("same:", round(psi(base, rng.normal(400, 80, 5000)), 3),
          "shifted:", round(psi(base, rng.normal(520, 80, 5000)), 3))
    assert psi(base, rng.normal(520, 80, 5000)) > 0.25 > psi(base, rng.normal(400, 80, 5000))
    tid = uuid.uuid4().hex
    with span("rag.answer", tid, model="example-model") as s:
        s["input_tokens"], s["output_tokens"] = 1830, 212
```

## 9.4 Monitoring quality online

- Run a calibrated model judge (Chapter 6) on a random sample of live traffic every day, and chart the pass rate by intent.
- Track proxy signals: refusal rate, “I don’t know” rate, answer length, citation rate, retry and abandonment rates, escalations to humans.
- Alert on sudden changes, not only on thresholds. A refusal rate that doubles overnight usually means a prompt, model or retrieval change.
- Feed confirmed failures back into the evaluation set.

## 9.5 Releasing changes safely

1. Keep prompts, model ids, retrieval settings and guardrail settings in versioned configuration, not code constants.
2. Every change passes the offline evaluation gate in CI.
3. Roll out behind a feature flag to a small percentage of traffic, comparing quality, cost and latency with the current version.
4. Keep the previous configuration deployable for instant rollback.
5. Document each released model or system with a model card: intended use, evaluation results by subgroup, known limitations ([Mitchell et al., 2018](https://arxiv.org/abs/1810.03993)).

## 9.6 Incidents

Prepare for AI-specific incidents before they happen: harmful or embarrassing outputs, data leaking between users, runaway agent loops, a provider outage or a sudden cost spike. Have a kill switch per feature, a fallback model or provider, per-user and global spending limits, and a runbook that says who decides to switch off a feature. After each incident, add the triggering inputs to the evaluation set.

## 9.7 Watch for hidden technical debt

Machine-learning systems accumulate debt in ways ordinary code does not: tangled dependencies on data, feedback loops where a model’s outputs become its future inputs, configuration sprawl and glue code ([Sculley et al., NeurIPS 2015](https://proceedings.neurips.cc/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf)). The warning applies with extra force to systems built from prompts, retrieval indexes and third-party models, which change underneath you. Budget time each quarter to delete unused prompts, consolidate configuration and refresh the evaluation set.
