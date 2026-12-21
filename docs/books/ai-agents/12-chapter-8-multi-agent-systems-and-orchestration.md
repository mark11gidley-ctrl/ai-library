# Chapter 8: Multi-agent systems and orchestration


A multi-agent system splits work across several model instances, each with its own instructions, tools and context window. Done well, it buys parallelism and focus. Done badly, it multiplies cost, introduces coordination failures and makes behaviour much harder to debug. The default should be one agent; add more only for a reason you can name.

## 8.1 Why use more than one agent

There are four legitimate reasons:

1. **Context isolation.** A sub-agent explores a subtask in a clean window and returns a short summary, keeping the lead agent’s context small (Chapter 4).
2. **Parallelism.** Independent subtasks, such as researching ten companies, run at the same time, cutting wall-clock time.
3. **Specialisation.** Different agents get different instructions, tools, permissions or even models, for example a cheap fast model for triage and a strong model for final judgement.
4. **Independent checking.** A reviewer agent that did not write the work, and sees it fresh, catches errors the author rationalised away.

The main argument against is equally concrete. Cognition, the maker of the Devin coding agent, argues that sub-agents working from partial context make conflicting implicit decisions, so context should be shared fully and writes should stay single-threaded ([Yan, Don’t Build Multi-Agents, June 2025](https://cognition.com/blog/dont-build-multi-agents)). The two positions reconcile: **parallelise reading and exploration; keep writing and decision-making in one place.**

## 8.2 Topologies

| Topology | Structure | Good for | Main risk |
| --- | --- | --- | --- |
| Orchestrator-workers | A lead agent plans, delegates subtasks with briefs, and synthesises results | Research, analysis, broad search | Lead writes poor briefs; duplicated or missed work |
| Pipeline | Agents in fixed sequence, each transforming the output of the previous one | Well-understood multi-stage processes | Errors propagate; no backtracking |
| Generator-critic | One agent produces, another evaluates, loop until accepted | Writing, code, plans with clear criteria | Endless loops; critic and generator collude on a shared blind spot |
| Debate or ensemble | Several agents answer independently, then discuss or vote | Reasoning questions with a single correct answer | Cost; convergence on a confident wrong answer |
| Peer network | Agents message each other freely | Simulations of social behaviour | Very hard to control or evaluate |
| Hierarchical | Orchestrators of orchestrators | Very large tasks | Overhead dominates; failures hide in middle layers |

Research frameworks explored these shapes early: role-playing agent pairs in CAMEL ([Li et al., 2023](https://arxiv.org/abs/2303.17760)), conversable agents in AutoGen ([Wu et al., 2023](https://arxiv.org/abs/2308.08155)), software-company role structures in MetaGPT ([Hong et al., 2023](https://arxiv.org/abs/2308.00352)) and multi-agent debate to improve factuality and reasoning ([Du et al., 2023](https://arxiv.org/abs/2305.14325)). Sampling many agents and voting improves accuracy on some tasks with diminishing returns ([Li et al., More Agents Is All You Need, 2024](https://arxiv.org/abs/2402.05120)).

## 8.3 Writing briefs

The quality of a multi-agent system is set mostly by the quality of the briefs the orchestrator writes. A sub-agent starts with nothing but its brief, so a good brief contains:

- **The objective** and why it matters, so the worker can make sensible judgement calls.
- **Scope boundaries**: what is in, what is out, and which other workers cover adjacent ground.
- **The output format**, including a word limit for the summary returned.
- **Known facts and decisions** already made, so the worker builds on them rather than repeating work.
- **The tools and permissions** it has, and what to do if blocked.
- **A stopping rule**: when its part is done.

Anthropic reported that early versions of its research system spawned dozens of sub-agents for simple queries and duplicated each other’s searches, and that teaching the lead agent to scale effort to query complexity and to write detailed briefs fixed much of this ([How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)).

## 8.4 A minimal orchestrator

The listing fans out briefs to workers in parallel, enforces a word limit on what each worker returns, survives worker failures and timeouts, and reports gaps to the synthesiser rather than hiding them. *Tested.*

```python
"""Orchestrator-workers: fan out briefs to isolated workers, gather condensed results (Chapter 8)."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError as Timeout
from dataclasses import dataclass

@dataclass
class Brief:
    task: str
    context: str            # only what this worker needs, never the whole conversation
    max_words: int = 60     # workers return condensed findings, not transcripts

@dataclass
class Result:
    task: str
    ok: bool
    summary: str

def run_worker(worker, brief: Brief) -> Result:
    try:
        text = worker(brief)
        words = text.split()
        return Result(brief.task, True, " ".join(words[: brief.max_words]))
    except Exception as exc:
        return Result(brief.task, False, f"worker failed: {exc}")

def orchestrate(plan, worker, synthesise, goal: str, timeout_s: float = 30.0) -> str:
    briefs = plan(goal)
    with ThreadPoolExecutor(max_workers=min(4, len(briefs))) as pool:
        futures = [pool.submit(run_worker, worker, b) for b in briefs]
        results = []
        for b, f in zip(briefs, futures):
            try:
                results.append(f.result(timeout=timeout_s))
            except Timeout:
                results.append(Result(b.task, False, "worker timed out"))
    return synthesise(goal, results)

if __name__ == "__main__":
    plan = lambda goal: [Brief(f"Survey {t} for: {goal}", context=f"Focus only on {t}.")
                         for t in ("memory", "tool use", "evaluation")]
    def worker(b: Brief) -> str:
        if "evaluation" in b.task:
            raise RuntimeError("search tool unavailable")
        return f"Findings on {b.context.split()[2]}: " + "detail " * 100
    def synthesise(goal, results):
        done = [r for r in results if r.ok]
        gaps = [r.task for r in results if not r.ok]
        return f"{len(done)} of {len(results)} threads done; gaps: {gaps}"
    report = orchestrate(plan, worker, synthesise, "agent design")
    print(report)
    assert report.startswith("2 of 3") and "evaluation" in report
    assert len(run_worker(worker, plan("x")[0]).summary.split()) == 60
    print("all checks passed")
```

## 8.5 Why multi-agent systems fail

Cemri and colleagues annotated over 1,600 execution traces from seven popular multi-agent frameworks and found 14 distinct failure modes in three groups: system design issues (such as disobeying role specifications or losing conversation history), inter-agent misalignment (such as withholding information or ignoring another agent’s input) and task verification failures (such as stopping too early or checking incompletely) ([Why Do Multi-Agent LLM Systems Fail?, 2025](https://arxiv.org/abs/2503.13657)). They also report that gains from multi-agent designs on popular benchmarks are often small. Three design responses follow:

- **Make verification someone’s explicit job**, with concrete acceptance criteria, rather than assuming the last agent checked.
- **Pass structured state, not chat.** Workers return typed results (findings, sources, confidence, open questions) that the orchestrator can merge mechanically.
- **Log every message between agents** with the same tracing you use for tool calls, so a failure can be traced to the agent and step that caused it.

## 8.6 Communication and trust between agents

When agents from different owners interact, for example a purchasing agent negotiating with a supplier’s sales agent over A2A (Chapter 3), messages from the other agent are untrusted input exactly like a web page. OWASP lists Insecure Inter-Agent Communication (ASI07) and Cascading Failures (ASI08) among the top ten agentic risks ([OWASP](https://genai.owasp.org/top-10-for-agentic-applications-2026/)). Authenticate agents (signed Agent Cards in A2A v1.0), authorise each request against the caller’s permissions, and never let one agent’s output become another agent’s instruction without passing through the receiver’s own policy checks.

## Chapter summary

- Use multiple agents for context isolation, parallelism, specialisation or independent checking, and not otherwise.
- Parallelise reading and exploration; keep writes and final decisions in one agent.
- Brief quality determines system quality. Workers return condensed, structured results.
- Multi-agent failures cluster in design, inter-agent misalignment and verification; make verification explicit.

## Further reading

- Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system).
- Cognition, [Don’t Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents).
- Cemri et al., [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657).
- Wu et al., [AutoGen](https://arxiv.org/abs/2308.08155).
