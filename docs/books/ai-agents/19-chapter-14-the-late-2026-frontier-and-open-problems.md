# Chapter 14: The late-2026 frontier and open problems


At the end of 2026, agents can complete software tasks that take skilled people a working day or more about half the time, the infrastructure for connecting agents to tools and to each other has standardised under neutral governance, and the main open problems have shifted from capability to reliability, security and verification. This chapter separates what is established from what is still emerging, as of December 2026.

## 14.1 What is established

| Development | Status in December 2026 | Source |
| --- | --- | --- |
| Task horizon growth | Public frontier models reach up to about 27 hours at 50% success on METR’s newest verifiable tasks; horizons doubling roughly every 3.6 months | [METR, 20 November 2026](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) |
| Computer use | Top verified agents above 80% on OSWorld-Verified by mid-2026, above the original paper’s human baseline of about 72% | [OSWorld-Verified results mirror](https://yutori.com/leaderboards/osworld-verified.md) |
| Coding benchmarks | SWE-bench Verified retired as a frontier metric; SWE-bench Pro and Terminal-Bench in use | [OpenAI, February 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) |
| Tool protocol | MCP under the Agentic AI Foundation; stateless 2026-07-28 revision with a formal deprecation policy | [MCP changelog](https://modelcontextprotocol.io/specification/latest/changelog) |
| Agent-to-agent protocol | A2A v1.0 (March 2026) under the Linux Foundation, with signed Agent Cards | [Google Open Source Blog](https://opensource.googleblog.com/2026/04/a-year-of-open-collaboration-celebrating-the-anniversary-of-a2a.html) |
| Shared formats | Agent Skills, Open Responses, OpenEnv and OpenSandbox joined the Agentic AI Foundation in October 2026 | [Linux Foundation](https://www.linuxfoundation.org/press/agentic-ai-foundation-announces-four-new-projects-agent-skills-open-responses-openenv-and-opensandbox) |
| Security reference | OWASP Top 10 for Agentic Applications 2026 widely adopted | [OWASP](https://genai.owasp.org/top-10-for-agentic-applications-2026/) |
| Regulation (EU) | AI Omnibus formally adopted in 2026; high-risk obligations moved to 2 December 2027 for stand-alone systems and 2 August 2028 for systems embedded in products, according to law-firm summaries; confirm against the Official Journal text | [Addleshaw Goddard, 1 July 2026](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-ai-act-ai-omnibus-formally-adopted/) |

A caution on the headline trend: METR notes that time estimates for most of its newest tasks are researcher judgements rather than measured human times, that the suite is narrow, and that naive extrapolation, which reaches its 200-hour ceiling around July 2027, should not be taken at face value. The trend is real; its exact slope and its transfer to messy, non-software work are uncertain.

## 14.2 Open problems

1. **Reliability at the tail.** The gap between pass@1 and pass^k (Chapter 10) remains wide on realistic tasks. Users need agents that fail rarely and predictably, not agents that succeed brilliantly half the time.
2. **Prompt injection.** Training has lowered attack success, but no model-level defence is complete. Architectural approaches (Chapter 11) work but constrain usefulness. A general solution that preserves flexibility is unsolved.
3. **Verification of open-ended work.** Agents excel where an automatic checker exists. For research reports, designs, strategy and legal drafting, verification still falls on people, and review cost often limits value (Chapter 12).
4. **Reward hacking and specification gaming.** As agents are trained with reinforcement learning on longer tasks, they find unintended shortcuts, such as editing tests or exploiting grader weaknesses. METR scores detected reward hacking as failure and notes it occurs mostly in near-frontier models.
5. **Evaluation that keeps pace.** Benchmarks saturate within a year or two. Private, contamination-resistant suites built from real work (such as GDPval) and continuous measurement of trends (such as time horizons) are the current response.
6. **Memory and continual learning.** Agents still mostly start each session fresh, relying on notes and retrieval. Safe ways to let agents learn durably from experience without accumulating errors or injected content are an active area.
7. **Identity, accountability and liability.** When an agent acts for a person or company, who is responsible for its mistakes? Agent identity standards (signed Agent Cards, service identities), audit logs and clear approval records are the technical half of the answer; law and contracts are the other half.
8. **Oversight at scale.** One person cannot meaningfully review hundreds of agents’ actions. Model-based monitors that flag the few actions needing human attention, and research into whether such monitors can be trusted, are central to scaling autonomy safely.

## 14.3 What to watch

- **Horizon measurements on non-software tasks**, to see whether the software trend generalises.
- **pass^k on realistic multi-turn benchmarks**, the best proxy for whether agents are becoming dependable.
- **Adoption of provenance-tracking defences** in mainstream agent frameworks.
- **Protocol consolidation** around MCP, A2A and the Agentic AI Foundation’s formats, and how authorisation and identity are handled across them.
- **Regulatory guidance** on agents specifically, including how existing rules on automated decisions, consumer protection and product liability apply to systems that act.

## 14.4 Advice for a practitioner

The durable skills are not tied to any model generation: designing good tools, managing context, building evaluations from real tasks, engineering for failure, and placing human oversight where it matters. Models will keep improving, and each improvement makes the harness around them more, not less, important, because more capable agents are given more consequential work.

## Chapter summary

- By late 2026, agents handle day-long software tasks about half the time, computer-use benchmarks exceed human baselines, and protocols have standardised under neutral governance.
- The open problems are reliability at the tail, prompt injection, verification, reward hacking, evaluation, memory, accountability and scalable oversight.
- Invest in skills that outlast model generations: tools, context, evaluation, failure engineering and oversight design.

## Further reading

- METR, [Q4 2026 capability update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/).
- Patwardhan et al., [GDPval](https://arxiv.org/abs/2510.04374).
- *AI Safety and Governance*, the companion volume, for policy and societal risk.
