# Chapter 6: Cascades, routing and inference economics


At scale, the cost of a prompted system is set less by the price list than by its architecture: which model handles which request, how much of each prompt is reused, and how often work is repeated. An expert treats cost as a design variable with the same seriousness as accuracy, and measures both together. This chapter covers the three biggest levers: cascades, routers and prompt caching. AP Ch. 13 introduced cost and latency engineering; this chapter does the arithmetic.

## 6.1 Measure cost per success, not cost per call

The quantity that matters is the cost of a correct outcome, including retries, escalations, human review and the cost of errors. [Kapoor et al. (2024)](https://arxiv.org/abs/2407.01502) argued that agent benchmarks focused on accuracy alone have produced needlessly complex and expensive agents, and showed that optimising cost alongside accuracy can cut costs sharply without losing performance. The same holds for any prompted system. Report every design on two axes, accuracy and cost per request, and prefer designs on the *Pareto frontier*: those for which no alternative is both cheaper and at least as accurate.

Cost has several components that behave differently:

| Component | Driven by | Main lever |
| --- | --- | --- |
| Input tokens | Prompt length, retrieved context, conversation history | Caching; context selection (AP Ch. 2) |
| Output tokens | Answer length, reasoning effort | Output limits; effort policy (Chapter 4) |
| Model tier | Which model answers | Cascades and routing (this chapter) |
| Repetition | Retries, sampling, agent steps | Test-time compute policy (Chapter 5); agent budgets (AP Ch. 9) |
| Errors | Wrong answers that reach users or reviewers | Better selection and escalation |

## 6.2 Cascades

A cascade sends each request to a cheap model first and escalates to an expensive model only when the cheap answer is not trustworthy. [Chen et al. (2023)](https://arxiv.org/abs/2305.05176) built FrugalGPT, which learns a sequence of models to query; it matched GPT-4's performance with cost reductions of up to 98%, or improved accuracy by 4% at the same cost.

A cascade needs a confidence signal for the cheap model's answer. The signals from Chapter 2 serve: label probability, P(True), vote agreement across a few samples, or semantic entropy. The listing simulates a cheap model whose confidence score is informative but noisy, and sweeps the escalation threshold.

```python
import random

random.seed(11)
# Simulated test set: for each request, the small model's answer is right or
# wrong, and it reports a confidence score (e.g. vote agreement or P(True)).
# Confidence is informative but imperfect.
N = 5000
cases = []
for _ in range(N):
    hard = random.random() < 0.3
    small_ok = random.random() < (0.55 if hard else 0.95)
    conf = min(1.0, max(0.0, random.gauss(0.8 if small_ok else 0.45, 0.15)))
    large_ok = random.random() < (0.85 if hard else 0.98)
    cases.append((small_ok, conf, large_ok))

COST_SMALL, COST_LARGE = 1.0, 15.0     # relative cost per request

def cascade(threshold):
    """Answer with the small model if its confidence >= threshold, else escalate."""
    correct = cost = escalated = 0
    for small_ok, conf, large_ok in cases:
        cost += COST_SMALL
        if conf >= threshold:
            correct += small_ok
        else:
            cost += COST_LARGE
            correct += large_ok
            escalated += 1
    return correct / N, cost / N, escalated / N

acc_large = sum(c[2] for c in cases) / N
print(f"large only : accuracy {acc_large:.3f}  cost {COST_LARGE:5.2f}")
print(f"small only : accuracy {sum(c[0] for c in cases) / N:.3f}  cost {COST_SMALL:5.2f}")
for t in (0.5, 0.6, 0.7, 0.8):
    acc, cost, esc = cascade(t)
    print(f"cascade t={t}: accuracy {acc:.3f}  cost {cost:5.2f}  escalated {esc:.0%}")
```

Output:

```text
large only : accuracy 0.942  cost 15.00
small only : accuracy 0.832  cost  1.00
cascade t=0.5: accuracy 0.927  cost  2.85  escalated 12%
cascade t=0.6: accuracy 0.954  cost  4.14  escalated 21%
cascade t=0.7: accuracy 0.962  cost  6.42  escalated 36%
cascade t=0.8: accuracy 0.957  cost  9.66  escalated 58%
```

At a threshold of 0.6, the cascade is *more* accurate than the large model alone (95.4% against 94.2%) at under a third of the cost, escalating 21% of requests. It beats the large model because on the many easy requests where the small model is confident, it is almost always right, and the large model occasionally is not. Raising the threshold further buys little: at 0.8 the cascade escalates 58% of requests and accuracy has stopped improving. The threshold is a business decision, and the sweep is the evidence you bring to it. Two practical points:

- **Calibrate on held-out data and re-check after any model change.** The confidence distribution of the cheap model shifts when it is upgraded.
- **Watch latency.** Escalated requests pay for two calls in sequence. If tail latency matters, consider running both models in parallel for requests a router predicts will need escalation.

## 6.3 Routers

A router decides *before* any model is called, from the request alone. [Ong et al. (2024)](https://arxiv.org/abs/2406.18665) trained routers on human preference data to choose between a strong and a weak model, and reported cost reductions of more than 2x in some cases without losing response quality.

Routers and cascades are complementary:

| | Router | Cascade |
| --- | --- | --- |
| Decides from | The request | The cheap model's answer and confidence |
| Extra latency | Small (router call) | Large on escalated requests |
| Fails when | Requests look easy but are hard | The cheap model is confidently wrong |
| Best for | Clear request types with stable difficulty | Mixed traffic where difficulty only shows in the answer |

A common production design combines them: a router sends obviously hard requests straight to the strong model and everything else into a cascade. The router can be a small classifier, rules over metadata, or a small model with a short prompt; whatever it is, evaluate its errors as asymmetric. Sending an easy request to the strong model wastes money; sending a hard request to the weak model may produce a wrong answer that a cascade's confidence check fails to catch.

## 6.4 Prompt caching arithmetic

Prompt caching stores the processed form of a prompt prefix so that later requests sharing it are cheaper and faster. As of December 2026, Anthropic's documentation prices a 5-minute cache write at 1.25 times the base input price, a 1-hour write at 2 times, and cache reads at 0.1 times for most models (lower for some newer models); the cache is built in the order tools, then system prompt, then messages, and a change at one level invalidates that level and everything after it ([Anthropic: prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). Other vendors offer similar mechanisms with different prices.

Whether caching pays depends on the hit rate, which depends on traffic and on prompt design (AP Ch. 2 covers ordering a prompt for caching). The listing computes the expected input cost per request for a prompt with a large stable prefix.

```python
# Expected input cost per request with and without a cached prefix.
# Multipliers relative to the base input price, from Anthropic's documentation
# as of December 2026 (most models): 5-minute cache write 1.25x, cache read 0.1x.
WRITE, READ = 1.25, 0.10

def cost_per_request(prefix, suffix, hit_rate, cached=True):
    if not cached:
        return prefix + suffix
    # On a miss we pay to write the prefix; on a hit we pay the read price.
    prefix_cost = hit_rate * READ * prefix + (1 - hit_rate) * WRITE * prefix
    return prefix_cost + suffix

prefix, suffix = 20_000, 800            # tokens: stable instructions vs per-request text
base = cost_per_request(prefix, suffix, 0, cached=False)
print(f"no caching           : {base:8,.0f} token-equivalents per request")
for hit in (0.0, 0.5, 0.9, 0.99):
    c = cost_per_request(prefix, suffix, hit)
    print(f"cached, hit rate {hit:4.0%}: {c:8,.0f}  ({c / base:.0%} of uncached)")
# Break-even hit rate: where caching starts to save money
be = (WRITE - 1) / (WRITE - READ)
print(f"break-even hit rate  : {be:.1%}")
```

Output:

```text
no caching           :   20,800 token-equivalents per request
cached, hit rate   0%:   25,800  (124% of uncached)
cached, hit rate  50%:   14,300  (69% of uncached)
cached, hit rate  90%:    5,100  (25% of uncached)
cached, hit rate  99%:    3,030  (15% of uncached)
break-even hit rate  : 21.7%
```

With these multipliers, caching costs *more* than not caching at hit rates below about 22%, because every miss pays the write premium. Above that, savings grow quickly: at a 90% hit rate the input cost falls to a quarter. Three design consequences:

1. **Keep the prefix byte-identical.** A timestamp, a user name or a reordered tool list at the top of the prompt drops the hit rate to zero.
2. **Batch traffic that shares a prefix in time.** With a 5-minute lifetime, a prefix used once an hour never hits; consider the longer lifetime or schedule the work together.
3. **Keep settings stable within a conversation.** Changing tool definitions or reasoning settings mid-conversation can invalidate the cache (Section 4.1).

## 6.5 Putting the levers together

The levers interact. A cascade changes the hit rate of each model's cache. A higher effort level raises output cost but may cut escalations. Sampling for confidence adds calls to the cheap tier. Model the whole system, then measure it: a spreadsheet with request mix, per-tier accuracy, escalation rate, token counts and cache hit rates will predict cost per success within a few percent, and it lets you test a design change before you build it.

## Worked example: a document-question service under a budget cut

A service answers questions about customers' uploaded policy documents. Finance asks for a 60% cost reduction without loss of accuracy.

- **Profile.** 78% of spend is input tokens: every request sends a 6,000-token system prompt and about 9,000 tokens of retrieved text to the largest model. Measured accuracy is 91%.
- **Cache.** The system prompt is moved to a byte-stable prefix and the per-customer document set is cached for the length of a session. Measured hit rate is 83%; input cost falls by 54%.
- **Cascade.** A mid-tier model answers first, with P(True) as its confidence signal; requests below the threshold escalate. On 1,200 held-out questions, 27% escalate and accuracy is 91.6%.
- **Result.** Total cost falls by 68%, accuracy is unchanged within its confidence interval, and median latency falls because most requests no longer use the largest model.

The figures are illustrative; profiling before optimising, and measuring accuracy with every cost change, are the parts to copy.

## Exercises

**6.1** In the Section 6.2 listing, what threshold would you choose if the product requirement is "at least as accurate as the large model, as cheaply as possible"? What extra evidence would you want before shipping it?

**6.2** Using the Section 6.4 listing, compute the break-even hit rate for a 1-hour cache write at 2 times the base price, with reads at 0.1 times. When would the 1-hour lifetime still be the better choice?

**6.3** A router sends 40% of traffic to the weak model. A spot check shows that 5% of those requests were hard and got wrong answers. Describe how you would combine the router with a cascade to catch these, and what the combined design costs.
