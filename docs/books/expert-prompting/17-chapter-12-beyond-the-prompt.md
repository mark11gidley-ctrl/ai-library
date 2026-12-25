# Chapter 12: Beyond the prompt


Prompting is one way to adapt a model to a task, and not always the best one. An expert knows the alternatives, what each costs, and the signs that a problem has outgrown the prompt. This chapter surveys the adaptation ladder from prompting to fine-tuning and activation steering, works through the economics with a break-even model, and ends with a decision guide. It is written for someone who must recommend an approach, not implement a training run; *Large Language Models in Depth* covers the training methods themselves.

## 12.1 The adaptation ladder

| Rung | What changes | Needs | Strengths | Weaknesses |
| --- | --- | --- | --- | --- |
| Prompting | The context | Nothing | Instant, readable, editable | Token cost on every call; limited reach |
| Retrieval | The context, per request | An index | Current, citable knowledge | Retrieval quality caps answers (AP Ch. 8) |
| Many-shot examples | The context, at length | Examples, long context | Teaches mappings without training | High token cost; caching helps |
| Prompt optimisation | The prompt's text | A metric and data | Cheap, readable result (Chapter 11) | Overfits small sets |
| Soft prompts | Learned vectors fed with the input | Weight access, gradients | Tiny number of trained parameters | Unreadable; tied to one model |
| Fine-tuning and distillation | The weights | Data, compute, access | No prompt tokens; can reach new behaviours | Retraining per model upgrade; opaque |
| Activation steering | Internal activations at run time | Model internals | Strong, uniform control of a trait | Research-grade; may harm other abilities |

Each rung has research behind it:

- **Many-shot prompting.** [Agarwal et al. (2024)](https://arxiv.org/abs/2404.11018) showed that hundreds or thousands of in-context examples keep improving many tasks, narrowing the gap to fine-tuning for some of them.
- **Soft prompts and prefixes.** [Lester et al. (2021)](https://arxiv.org/abs/2104.08691) trained continuous "soft prompts" by backpropagation through a frozen model; as T5 models grew past billions of parameters, this matched tuning all the weights. [Li and Liang (2021)](https://arxiv.org/abs/2101.00190) trained a prefix of about 0.1% of the parameters and matched full fine-tuning with full data, doing better in low-data settings.
- **Context distillation.** [Snell et al. (2022)](https://arxiv.org/abs/2209.15189) fine-tuned models to produce, without the prompt, the outputs they produced with it, internalising instructions, reasoning and examples; on the Spider text-to-SQL task this beat learning directly by gradient descent by 9%.
- **Activation steering.** [Turner et al. (2023)](https://arxiv.org/abs/2308.10248) added a steering vector computed from contrasting prompts to a model's activations at inference time, and [Zou et al. (2023)](https://arxiv.org/abs/2310.01405) used representation engineering to monitor and control traits such as honesty (Section 3.4).

## 12.2 Signs that a problem has outgrown the prompt

Consider moving up the ladder when one of these holds and prompt work has stopped moving the metric:

- **The prompt dominates cost or latency.** Tens of thousands of tokens of instructions and examples on every call, at high volume, with a low cache hit rate.
- **The behaviour is a skill, not an instruction.** A house style, a specialised notation or a domain's judgement that examples convey only partly, and that the model forgets in long contexts.
- **Consistency matters more than flexibility.** Fine-tuned behaviour is applied the same way on every call; prompted behaviour competes with everything else in the context.
- **Latency budgets are tight.** A smaller fine-tuned model may match a larger prompted one at a fraction of the latency.

And stay with prompting when the task changes often, when you need to read and audit the instructions, when data is scarce, or when you cannot commit to retraining at every model upgrade.

## 12.3 The economics

The cost comparison is less obvious than it looks, because caching changes it. The listing compares three designs for a task with a 12,000-token stable prompt: the prompt uncached, the prompt with a cached prefix, and a distilled model that needs no prompt but costs more per token and must be retrained at each base-model upgrade. All prices are illustrative units.

```python
# When does replacing a long prompt with a fine-tuned (context-distilled) model
# pay off? All prices are illustrative units, not any vendor's list prices.
PRICE_IN, PRICE_OUT = 1.0, 5.0            # per 1M tokens, base model
FT_MARKUP = 1.5                           # fine-tuned model per-token price multiplier
CACHE_READ = 0.1                          # cached prefix read price multiplier

PROMPT_TOKENS, TASK_TOKENS, OUT_TOKENS = 12_000, 1_500, 400
TRAIN_COST = 4_000                        # one-off: data, training, evaluation (units)
RETRAINS_PER_YEAR = 3                     # each base-model upgrade needs a retrain

def monthly_cost(requests, design):
    if design == "long prompt, uncached":
        per_req = ((PROMPT_TOKENS + TASK_TOKENS) * PRICE_IN + OUT_TOKENS * PRICE_OUT) / 1e6
        return requests * per_req
    if design == "long prompt, cached":
        inp = PROMPT_TOKENS * CACHE_READ + TASK_TOKENS
        per_req = (inp * PRICE_IN + OUT_TOKENS * PRICE_OUT) / 1e6
        return requests * per_req
    if design == "distilled model":
        per_req = (TASK_TOKENS * PRICE_IN + OUT_TOKENS * PRICE_OUT) * FT_MARKUP / 1e6
        return requests * per_req + TRAIN_COST * (1 + RETRAINS_PER_YEAR) / 12

designs = ("long prompt, uncached", "long prompt, cached", "distilled model")
print("req/month     uncached     cached  distilled  cheapest")
for requests in (10_000, 100_000, 1_000_000, 10_000_000):
    costs = {d: monthly_cost(requests, d) for d in designs}
    print(f"{requests:>10,} " + " ".join(f"{costs[d]:10,.0f}" for d in designs)
          + f"  {min(costs, key=costs.get)}")
```

Output:

```text
req/month     uncached     cached  distilled  cheapest
    10,000        155         47      1,386  long prompt, cached
   100,000      1,550        470      1,858  long prompt, cached
 1,000,000     15,500      4,700      6,583  long prompt, cached
10,000,000    155,000     47,000     53,833  long prompt, cached
```

Against an *uncached* prompt, distillation wins above about 130,000 requests a month (where 0.0155 per request equals 0.00525 per request plus 1,333 a month of training). Against a *cached* prompt, with these assumptions it never wins, because a cached read of the long prefix costs less than the fine-tuned model's per-token markup on the remaining tokens. The decision turns on four numbers you can measure: the cache hit rate you actually achieve, the fine-tuned price markup, the retraining cost, and how often the base model changes. Run this model with your own numbers before anyone proposes fine-tuning for cost reasons alone. Cost is rarely the best reason to fine-tune; reach, consistency and latency more often are.

## 12.4 Distillation in practice

If you do distil a prompt into weights, carry over the disciplines of prompt engineering:

- **The prompt becomes the teacher.** Use your best prompted system to generate training outputs, filter them with your evaluation (only correct, on-policy outputs), and include hard and boundary cases from your specification (Chapter 9).
- **Keep the prompt as the specification.** The trained model is an implementation of the prompt; the prompt and its test suite remain the source of truth, so you can retrain when the base model changes.
- **Evaluate for what training can break.** Fine-tuning can erode behaviours that were never in the training data: refusals, calibration, multilingual ability, safety properties. Run the full regression suite (AP Ch. 13), not only the task metric.
- **Keep a prompted fallback.** If the distilled model regresses after a data change, the prompted system should still be deployable.

## 12.5 Steering: promise and caution

Activation steering is the most direct way to set a trait, and it is the least mature. It needs access to model internals, which most hosted APIs do not provide. Steering vectors found for one model do not transfer to another. Strong steering can damage unrelated abilities: the clamped "Golden Gate" feature in Section 3.4 changed far more than the model's interest in bridges. Treat steering as a research tool and a promising direction for monitoring (detecting a trait) before control (forcing one), and do not plan products around it unless your team works with open-weight models and has interpretability expertise.

## 12.6 A decision guide

| If your main problem is | Try first | Then consider |
| --- | --- | --- |
| The model does not know your facts | Retrieval | Updating retrieval, not weights; fine-tuning rarely teaches facts reliably |
| Output format or schema | Structured outputs and validation (AP Ch. 7) | Nothing more is usually needed |
| A style or skill examples only partly convey | Many-shot examples; prompt optimisation | Fine-tuning or distillation |
| A long prompt's cost | Caching and context selection | Distillation, if Section 12.3's model says so |
| Latency | A smaller model with an optimised prompt; effort policy (Chapter 4) | Distilling into a smaller model |
| A trait you cannot reliably prompt (tone, verbosity) | Specification with cases (Chapter 9) | Fine-tuning; steering only with open weights and expertise |

## Worked example: a radiology report formatter

A hospital's system turns dictated findings into structured radiology reports in the department's house style. The prompt is 18,000 tokens: a style guide plus 40 examples. Quality is good, latency is 9 seconds, and the cache hit rate is low because many requests arrive alone overnight.

- **Diagnose.** The behaviour is a skill (house style), the prompt dominates latency, and the volume is steady. Two signs from Section 12.2 hold.
- **Run the economics.** With a 12% hit rate, the prompt is effectively uncached; Section 12.3's model shows distillation paying back within four months even with three retrains a year.
- **Distil.** The prompted system generates outputs for 6,000 historical dictations; radiologists' corrections filter them; a smaller model is fine-tuned on the result.
- **Evaluate broadly.** On a 500-report test set the distilled model matches the prompted system's style scores, latency falls to 2 seconds, and the regression suite catches one problem: the distilled model had stopped flagging dictations with missing laterality (left or right). Fifty such cases are added to training and the flag returns.

The numbers are illustrative. The sequence (diagnose, model the economics, distil from the best prompt, evaluate for what training breaks) is the general one.

## Exercises

**12.1** In the Section 12.3 listing, set `FT_MARKUP = 1.0` (the fine-tuned model costs the same per token as the base model). At what volume does distillation now beat the cached prompt?

**12.2** A team wants to fine-tune a model on the company's product catalogue so it "knows" all prices. Using Section 12.6, explain why retrieval is the better first choice, and what could go wrong with fine-tuning.

**12.3** List three behaviours that a context-distilled model might lose even though the training data covered the main task, and how you would test for each.
