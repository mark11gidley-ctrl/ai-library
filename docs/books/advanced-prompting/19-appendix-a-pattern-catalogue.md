# Appendix A: Pattern catalogue


These patterns extend the catalogue in PAW Appendix A.

| Pattern | Use it when | Core move | Chapter |
| --- | --- | --- | --- |
| Reliability budget | Designing a multi-step system | Multiply step success rates; set per-step targets from the end-to-end goal | 1 |
| pass^k reporting | Every run reaches a user | Run cases several times; report the chance all k runs pass | 1 |
| Fix-location ladder | Any failure | Prefer input, code and constraints over prompt wording | 1 |
| Stable-to-volatile layout | Long or repeated prompts | Static, then per-user, then per-task, then per-turn content | 2 |
| Cache-safe prefix | High-volume prompts | Byte-identical static prefix; dynamic values at the end | 2 |
| Map plus fetch | Large corpora and agents | Preload a compact map; give tools to open what it points to | 2 |
| Context packer | Material exceeds the budget | Priority-ordered packing in code, with logged drops | 2 |
| Scoped rule unit | Every rule in a long prompt | Behaviour, trigger, reason, boundary | 3 |
| Written precedence | Possible conflicts | Explicit order of authority; specific beats general | 3 |
| Rule coverage matrix | Long system prompts | A firing test and a boundary test for every rule | 3 |
| Rule ablation | Pruning a prompt | Remove one rule at a time; compare overall and per group | 3 |
| Anchored confidence labels | Confidence the product acts on | Labels defined by evidence, not feelings | 4 |
| Risk–coverage threshold | Deciding when to abstain | Choose the threshold from measured accuracy and costs | 4 |
| Paired stance test | Checking sycophancy | Same question leaning both ways; report the flip rate | 4 |
| Structured conversation summary | Long conversations | Facts, decisions, preferences, open questions; fold in large steps | 5 |
| Reminder block | Long sessions | Short restatement of drifting rules before the latest turn | 5 |
| Clarify-or-proceed policy | Ambiguous requests | Ask when a wrong guess is costly; otherwise assume and say so | 5 |
| Generator–verifier | Checking is easier than producing | Verify, retry, escalate; measure verifier recall and false alarms | 6 |
| Attributable map-reduce | Large inputs | Map to claims with ids and quotes; reduce only from those | 6 |
| Grounded critique | Revising outputs | Critique only against tests, evidence or a rubric | 6 |
| Reason, then structure | Reasoning tasks with structured output | Free-text reasoning first, or a reasoning field before the answer | 7 |
| Evidence-checked extraction | Extraction | Verbatim quote per field, checked in code; compute derived values | 7 |
| Retrieval failure split | Debugging RAG | Classify failures as retrieval miss, grounding failure or knowledge gap | 8 |
| Query rewrite | Conversational search | Standalone queries in the corpus’s vocabulary; one per sub-question | 8 |
| Contextual chunks | Indexing documents | Prepend a situating description to each chunk | 8 |
| Citation verification | Grounded answers | Screen cheaply, then confirm with an entailment judge | 8 |
| Actionable tool errors | Agent tools | Say what went wrong and what to do next | 9 |
| Subagent brief | Delegation | Objective, context, boundaries, sources, output format, stopping rule | 9 |
| Loop guard | Agent loops | Step budget and repeated-call detection in code | 9 |
| Attribute grid | Synthetic data | Specify each example by sampled attributes | 10 |
| Dedupe, validate, judge, inspect | Synthetic data quality | Four filters, the last by a person | 10 |
| Paired significance test | Comparing prompts | Same cases; McNemar test and paired bootstrap | 11 |
| Validated judge | Model grading | Kappa against human labels before use | 11 |
| Three-way split | Optimisation | Train pool, development set, untouched test set | 12 |
| Human-approved optimum | Optimised prompts | Read and edit the winner before shipping | 12 |
| Release gate | Every prompt change | Paired regression test, zero critical regressions, cost and latency limits | 13 |
| Shadow then canary | Rollout | Grade on copied traffic, then a small live share with rollback | 13 |
| Migration playbook | Model changes | Re-evaluate, simplify first, roll out in stages, pin versions | 13 |
| Perturbation suite | Robustness | Meaning-preserving variants; flip rate per family | 14 |
| Two-sided refusal metrics | Safety tuning | Measure over- and under-refusal together | 14 |
| Benign injection markers | Injection testing | Detectable, harmless payloads per untrusted channel | 14 |
