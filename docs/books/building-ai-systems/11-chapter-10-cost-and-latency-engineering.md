# Chapter 10: Cost and latency engineering


The cheapest token is the one you never send, and the fastest response is the one already computed. Model cost scales with tokens, so most savings come from sending fewer of them, sending them to a cheaper model, or reusing work through caching. Measure cost per successful task, not cost per call: a cheap model that fails half the time and triggers retries or human escalation is expensive.

## 10.1 Where the money goes

Hosted models charge per million input tokens and per million output tokens, and output tokens typically cost several times more than input. Reasoning (“thinking”) tokens are billed as output. Long system prompts and retrieved context dominate input cost; verbose answers and reasoning dominate output cost. Build a per-feature cost dashboard from the token counts you log (Chapter 9) before optimising anything.

## 10.2 The main levers

| Lever | Typical effect | Watch out for |
| --- | --- | --- |
| Prompt caching | Large input-cost and TTFT savings on repeated prefixes | Only stable prefixes cache; order prompts stable-first |
| Batch APIs | 50% off at Anthropic and OpenAI, for jobs that can wait up to 24 hours | Not for interactive traffic |
| Model routing and cascades | Most traffic handled by a small model | Needs a reliable router and per-route evaluation |
| Shorter outputs | Direct output-cost and latency cut | Do not cut content users need |
| Less context | Fewer input tokens; often better accuracy | Retrieval must stay precise |
| Lower reasoning budget | Big savings on simple requests | Hurts hard requests; set per route |
| Distillation to a small model | Lower cost and latency at scale (Chapter 5) | Training and maintenance effort |

**Prompt caching details** (official docs, December 2026). Anthropic caches prompt prefixes you mark: writing to the 5-minute cache costs 1.25× the base input price, the 1-hour cache costs 2×, and reads cost 0.1× or less depending on the model, with a model-dependent minimum prompt length ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). OpenAI caches automatically for prompts of at least 1,024 tokens; its pricing rules changed with recent models, which now carry a cache-write charge, so check the current table ([OpenAI docs](https://developers.openai.com/api/docs/guides/prompt-caching)). **Batch processing:** Anthropic’s Message Batches API ([docs](https://platform.claude.com/docs/en/build-with-claude/batch-processing)) and OpenAI’s Batch API ([docs](https://developers.openai.com/api/docs/guides/batch)) both charge 50 percent of standard prices for asynchronous jobs completed within 24 hours.

## 10.3 A cost model you can reason with

This calculator prices one request with optional caching and batch discounts. Prices are inputs: the $3 and $15 per million tokens below are illustrative, not a quote. For a request with 12,000 input tokens, 10,000 of them a cached prefix, and 400 output tokens, caching cuts cost by about 64 percent, and batching halves what remains. **Tested**:

```python
"""Per-request cost model with prompt caching and batch discounts.
Prices are inputs; read current ones from your provider's pricing page."""
def request_cost(inp, out, price_in, price_out, cached=0, cache_read_mult=0.1,
                 cache_write=0, cache_write_mult=1.25, batch=False):
    """Token counts are per request; prices are $ per million tokens."""
    uncached = inp - cached - cache_write
    cost = (uncached * price_in + cached * price_in * cache_read_mult
            + cache_write * price_in * cache_write_mult + out * price_out) / 1e6
    return cost * (0.5 if batch else 1.0)

if __name__ == "__main__":
    p_in, p_out = 3.00, 15.00            # illustrative $/MTok, not a quote
    base = request_cost(12_000, 400, p_in, p_out)
    cached = request_cost(12_000, 400, p_in, p_out, cached=10_000)
    batched = request_cost(12_000, 400, p_in, p_out, cached=10_000, batch=True)
    print(f"base ${base:.4f}  cached ${cached:.4f}  cached+batch ${batched:.4f}")
    print(f"1M requests/month: ${base*1e6:,.0f} -> ${cached*1e6:,.0f}")
    assert batched < cached < base
# prints: base $0.0420  cached $0.0150  cached+batch $0.0075
#         1M requests/month: $42,000 -> $15,000
```

Check whether your provider allows caching and batch discounts to stack before relying on the combined figure.

## 10.4 Routing and cascades

A router sends each request to the cheapest model that can handle it. Start with simple rules (request type, input length, customer tier), then consider a small classifier trained on which requests the small model got right in your evaluation logs. A cascade tries the small model first and escalates when a check fails: the output does not validate, a confidence signal is low, or a judge rejects it. Cascades work well when checks are cheap and reliable; they add latency on escalated requests.

## 10.5 Latency levers

- **Stream** tokens to the user. A response that starts in 400 ms and finishes in 6 seconds feels faster than one that appears complete after 4 seconds.
- **Parallelise** independent calls, such as retrieval and a classification step, instead of chaining them.
- **Cache prefixes** to cut TTFT on long prompts.
- **Right-size reasoning:** turn extended reasoning off for simple requests.
- **Use smaller models** for intermediate steps (query rewriting, routing, summarising tool results).
- **Move work off the critical path:** precompute embeddings, summaries and classifications at ingest time.
- **Serve close to users** and keep connections warm.

## 10.6 Reliability under rate limits

Providers enforce request and token rate limits. Retry rate-limit and server errors with exponential backoff and random jitter, cap total retries, and respect any retry-after header. Put a queue in front of batch-like work. Set per-user and per-feature spending limits in your own code, so a bug or an abusive user cannot run up an unbounded bill; the OWASP LLM Top 10 lists unbounded consumption as a top risk ([OWASP 2026](https://genai.owasp.org/2026/08/03/owasp-genai-llm-top-10-2026)).
