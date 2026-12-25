# Appendix A: Decision guides


These guides condense the book's recommendations. Each line points to the chapter that explains it.

**Before trusting a prompting claim** (Chapter 1)

1. Grade it: mechanism, regularity or tip.
2. Check the eight questions in Section 1.5: models and date, prompt variants, baseline, uncertainty, matched compute, contamination, task similarity, consistency across models.
3. Test it on your task with several wordings and formats before adopting it.

**Choosing how to spend extra inference** (Chapters 4 to 6)

| Situation | First choice |
| --- | --- |
| An exact checker exists | Sample many; select with the checker |
| Short, comparable answers | Majority vote; use the split as confidence |
| Long answers, good verifier | Best-of-n, capped at the measured peak |
| Reasoning-heavy request types | Higher effort for those types only |
| Mixed easy and hard traffic | Cascade with a calibrated confidence threshold |
| Clear request types | Router, possibly feeding a cascade |
| Large stable prefix, steady traffic | Prompt caching (check the break-even hit rate) |

**Designing a long-horizon agent** (Chapter 7)

- Code enforces budgets, permissions and saving state; the model supplies judgement.
- Compaction preserves decisions, identifiers, constraints, failed approaches and the plan, in structured notes.
- Tools are few, namespaced, token-efficient and return meaningful fields.
- Sub-agents only for parallel, loosely coupled work.
- Memory stores dated conclusions, marks inferences, and is untrusted on read.

**Securing an agent that reads untrusted content** (Chapter 10)

- Remove one leg of the dangerous combination: private data, untrusted content, a way out.
- Track provenance; let policy decide which arguments accept untrusted data.
- Least privilege per agent; confirm consequential actions showing real parameters.
- Test with known attacks, adaptive red teaming and an "assume the model is fully compromised" review.

**Choosing an adaptation method** (Chapter 12)

| Main problem | Try first | Then |
| --- | --- | --- |
| Missing facts | Retrieval | Better retrieval |
| Format | Structured outputs | Validation |
| Style or skill | Many-shot examples, prompt optimisation | Fine-tuning or distillation |
| Long-prompt cost | Caching | Distillation if the break-even model agrees |
| Latency | Smaller model, effort policy | Distil into a smaller model |

**Running a prompt experiment** (Chapter 14)

- Decide whether the question is a product question or a scientific one.
- Use several independently written wordings per condition and at least two model families for general claims.
- Fix hypothesis, metric, sample size, analysis and stopping rule in advance.
- Put wordings into the uncertainty estimate; report effect sizes with intervals, spread across models, cost, failures and scope.
