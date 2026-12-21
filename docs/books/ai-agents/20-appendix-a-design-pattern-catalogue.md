# Appendix A: Design pattern catalogue


| Pattern | Use when | Avoid when | Chapter |
| --- | --- | --- | --- |
| Prompt chaining | Steps are fixed and known | Path depends on intermediate results | 2 |
| Routing | Inputs fall into distinct categories needing different handling | Categories overlap heavily | 2 |
| Parallelisation | Independent subtasks, or voting improves accuracy | Subtasks depend on each other | 2, 8 |
| ReAct loop | Each observation changes the next step | Steps are known in advance | 2 |
| Plan-and-execute | Plans need review, or tools are slow and costly | Environment changes unpredictably | 2, 11 |
| Reflection with external feedback | A test, validator or critic can judge attempts | Only self-critique is available | 2, 7 |
| Sampling and verifier | Answers can be checked automatically | No reliable checker; cost is tight | 2, 10 |
| Tool search and skills | Toolset is large or specialised | A handful of tools suffices | 3 |
| Code as action | Many small operations, filtering or loops over data | No sandbox available | 3 |
| Compaction and notes | Task outgrows one context window | Short tasks | 4, 9 |
| Just-in-time retrieval | Large corpora or repositories | All needed data is small | 4, 5 |
| Orchestrator-workers | Broad exploration with separable threads | Tightly coupled writes | 8 |
| Generator-critic | Clear acceptance criteria | Critic shares the generator’s blind spots | 8 |
| Checkpoint and idempotency keys | Long runs with external side effects | Pure read-only tasks | 9 |
| Acceptance-criteria list | Long tasks prone to early victory claims | Single-step tasks | 9 |
| Taint tracking and plan-then-execute security | Agent reads untrusted content and holds sensitive capabilities | Fully trusted inputs only | 11 |
| Consequence-based approval gates | Irreversible or outward-facing actions | Reads and reversible actions | 11 |
| Shadow mode then graduated autonomy | Rolling out a new agent or model | Prototypes | 12 |
