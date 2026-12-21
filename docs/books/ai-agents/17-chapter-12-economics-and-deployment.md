# Chapter 12: Economics and deployment


An agent is worth deploying when the value of the work it completes, net of the cost of its errors, exceeds the cost of running and supervising it. Agents change the cost structure of AI systems: one task may take dozens of model calls over a growing context, so cost, latency and failure handling have to be engineered as deliberately as accuracy.

## 12.1 The unit economics of an agent task

The right unit is the *successful task*, not the token or the request:

> cost per successful task = (model cost + tool and infrastructure cost + human review cost) / success rate

Two consequences surprise teams new to agents. First, a cheaper model with a lower success rate can cost more per successful task once retries and human clean-up are counted. Second, human review is often the largest cost line; an agent that needs every output checked line by line may save little. Track all three terms, plus the cost of errors that reach users.

## 12.2 Where the tokens go

In a loop, every step resends the whole context, so input tokens grow roughly quadratically with the number of steps if nothing is done. Four levers control this:

1. **Prompt caching.** Providers charge much less for input tokens that repeat a cached prefix. Anthropic, for example, bills cache reads at 0.1 times the base input price for most models (lower for some current models) and 5-minute cache writes at 1.25 times ([prompt caching documentation, read December 2026](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). Keep the system prompt and tool definitions stable and at the front, append rather than rewrite history, and return tools in a deterministic order (the 2026-07-28 MCP revision recommends this for exactly this reason).
2. **Context management.** Clearing stale tool results and compacting (Chapter 4) cut the growth term directly.
3. **Model routing.** Use small, fast models for routine steps (classification, extraction, simple tool calls) and reserve frontier models for planning and hard judgement.
4. **Batch processing.** For work that need not finish in seconds, batch APIs typically offer large discounts.

The listing estimates the input cost of a 40-step run whose context grows by 2,500 tokens per step. With illustrative prices of $5 and $25 per million input and output tokens, caching cuts the cost from $11.75 to $2.14, an 82% saving. Substitute your provider’s current prices. *Tested.*

```python
"""Estimate the input-token cost of an agent run, with and without prompt caching (Chapter 12)."""

def run_cost(steps: int, prefix: int, growth: int, output: int, price_in: float, price_out: float,
             cache_read_mult: float = 0.1, cache_write_mult: float = 1.25, cached: bool = True) -> float:
    """Context at step t = prefix + growth * t tokens. With caching, everything sent before is a cache
    read and only the new tokens are written. Prices are dollars per million tokens."""
    total = 0.0
    for t in range(steps):
        context = prefix + growth * t
        if cached:
            previous = prefix + growth * (t - 1) if t else 0
            new = context - previous
            total += (previous * cache_read_mult + new * cache_write_mult) * price_in
        else:
            total += context * price_in
        total += output * price_out
    return total / 1_000_000

if __name__ == "__main__":
    args = dict(steps=40, prefix=8_000, growth=2_500, output=400, price_in=5.0, price_out=25.0)
    plain, cached = run_cost(cached=False, **args), run_cost(**args)
    print(f"no cache ${plain:.2f}  with cache ${cached:.2f}  saving {1 - cached / plain:.0%}")
    assert cached < plain * 0.4
    print("all checks passed")
```

## 12.3 Latency

Agent latency is the sum of model calls in sequence plus tool time. Users tolerate minutes for work they would otherwise spend an hour on, but only if they can see progress and are not blocked. Design accordingly:

- **Run independent tool calls in parallel** within a step, and independent subtasks in parallel sub-agents.
- **Stream progress** so users see what the agent is doing, and let them steer or stop it.
- **Make long work asynchronous.** Let the user leave and be notified when the result is ready or a decision is needed.
- **Cache tool results** that do not change within a task, such as documentation pages or repository structure.

## 12.4 Observability

You cannot operate what you cannot see. Every production agent needs tracing in which each model call and tool call is a span carrying inputs, outputs, token counts, cost, latency and errors, linked into one trace per task. OpenTelemetry’s generative-AI semantic conventions define standard attribute names for model calls and agent steps; they are still marked as in development ([semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai)), and the 2026-07-28 MCP revision documents how to propagate trace context through MCP requests ([changelog](https://modelcontextprotocol.io/specification/latest/changelog)). Build dashboards for task success rate, cost per successful task, steps per task, escalation rate and approval-denial rate, and alert on sudden changes.

## 12.5 Rolling out

1. **Shadow mode.** The agent proposes actions; humans execute them. Measure how often the proposal was right.
2. **Assisted mode.** The agent acts, with approval required for every consequential step.
3. **Graduated autonomy.** Remove approval for action types whose measured error rate is acceptable, one type at a time (Chapter 1, levels of autonomy).
4. **Canary and rollback.** Route a small share of traffic to a new model or prompt version, compare against the evaluation suite and live metrics, and roll back quickly if needed.
5. **Kill switch.** One control that stops all instances of an agent, plus per-user and global spending caps.

Treat every model upgrade as a new system. Behaviour can change in ways the provider’s release notes do not mention, and an agent tuned on one model version may over- or under-use tools on the next.

## 12.6 Organisational fit

The most common reason agent projects fail is not technology but scoping. Successful deployments share three features: a task that is frequent, well bounded and valuable enough to repay the engineering; a clear owner who decides what the agent may do and reviews its failures; and a feedback loop in which failures become evaluation cases and fixes. Agents that act for people also change jobs: plan for who reviews the agent’s work, how accountability is assigned when it errs, and how staff build skill rather than only supervising.

## Chapter summary

- Measure cost per successful task, including human review and error cost.
- Input tokens dominate; prompt caching, context management, model routing and batching are the main levers.
- Design for visible, interruptible, asynchronous progress; trace every model and tool call.
- Roll out from shadow mode to graduated autonomy, with canaries, rollback and a kill switch.

## Further reading

- Kapoor et al., [AI Agents That Matter](https://arxiv.org/abs/2407.01502), on cost-aware evaluation.
- Anthropic, [Prompt caching documentation](https://platform.claude.com/docs/en/build-with-claude/prompt-caching).
- OpenTelemetry, [Generative AI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai).
- *Building AI Systems*, the companion volume, for production engineering in general.
