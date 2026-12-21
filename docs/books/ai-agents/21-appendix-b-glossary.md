# Appendix B: Glossary


- **Agent.** A system in which a model chooses its own next action in a feedback loop toward a goal.
- **Agent Card.** In A2A, a published description of an agent’s identity, skills and endpoint.
- **Compaction.** Summarising an agent’s history to continue in a fresh context window.
- **Context engineering.** Deciding what information occupies the model’s context at each step.
- **Harness.** The code around the model that runs the loop, executes tools and enforces budgets and permissions.
- **Idempotency key.** A unique identifier that lets a system recognise and ignore a repeated request.
- **Indirect prompt injection.** Instructions embedded in content an agent processes, rather than given by its user.
- **Lethal trifecta.** The combination of private data access, untrusted content exposure and external communication.
- **MCP.** Model Context Protocol, the open standard for connecting agents to tools, resources and prompts.
- **pass@k.** Probability that at least one of *k* attempts succeeds.
- **pass^k.** Probability that all *k* attempts succeed; a reliability measure.
- **Reward hacking.** Achieving a high score by exploiting the grader rather than doing the intended task.
- **Taint.** A marker that data came from an untrusted source, used to restrict what may be done with it.
- **Time horizon.** The human task duration at which an agent succeeds 50% of the time (METR).
- **VLA.** Vision-language-action model, mapping images and instructions to robot actions.
- **Workflow.** A system in which model calls follow code paths fixed by the developer.
