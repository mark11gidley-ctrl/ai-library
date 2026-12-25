# Chapter 7: Long-horizon agents and harness design


An agent that runs for hours makes hundreds of model calls, and every one of them is a prompt assembled by your code. At that length, the quality of each individual prompt matters less than the policy that builds them: what stays in context, what is summarised, what is written to memory, which tools exist and what they return. That policy, together with the loop that runs the agent, is the *harness*. AP Ch. 9 covered prompting within an agent step; this chapter covers designing the harness so that step 300 is as well informed as step 3.

## 7.1 The harness is the real prompt

A harness has six parts, and each is a prompt-engineering decision:

| Part | Decision | Typical failure when neglected |
| --- | --- | --- |
| Loop | When to stop, retry, ask, or hand off | Endless loops; premature "done" |
| Tools | Which tools exist, their descriptions and return formats | Wrong tool chosen; context flooded by tool output |
| Context policy | What each call sees: history, notes, retrieved files | Early facts lost; context full of stale output |
| Memory | What persists beyond the context window and across sessions | The agent repeats work or contradicts earlier decisions |
| Delegation | When to start sub-agents and what to brief them with | Duplicated work; sub-agents missing key constraints |
| Permissions | What the agent may do without asking | Unsafe actions; or too many interruptions |

Anthropic's engineering guidance distinguishes *workflows*, where code orchestrates models along predefined paths, from *agents*, where the model directs its own process ([Anthropic, 2024](https://www.anthropic.com/engineering/building-effective-agents)). Long-horizon systems usually mix the two: a model-directed core inside a code-enforced harness. Put in code everything that must always happen (budgets, permission checks, saving state) and leave to the model only the judgement that needs it.

## 7.2 Managing context over hours

Long contexts degrade gradually. Anthropic's guidance on context engineering calls this *context rot*: recall of information in the context declines as the number of tokens grows ([Anthropic, 2025a](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). The same post recommends four techniques for long-horizon work:

- **Compaction.** When the context nears its limit, summarise it, keeping decisions, open questions and key facts, and continue in a fresh context with the summary.
- **Structured note-taking.** Have the agent write notes to persistent storage outside the context (a progress file, a task list) and read them back when needed.
- **Sub-agent architectures.** Give focused subtasks to sub-agents with clean contexts, and have them return condensed results to a lead agent.
- **Just-in-time retrieval.** Keep lightweight references (file paths, query strings) in context and load the underlying data only when it is needed.

The listing compares three context policies over a simulated 300-step task in which about one tool result in twelve contains a fact needed later.

```python
import random

random.seed(5)
LIMIT = 100_000          # context window, tokens
STEPS = 300              # tool calls in a long task
# Each step adds a tool result. Some results contain a key fact the agent
# will need later (a decision, an ID, a constraint); most are bulk output.
steps = []
for i in range(STEPS):
    size = random.randint(300, 2_500)
    key = f"fact{i}" if random.random() < 0.08 else None
    steps.append((size, key))

def run(policy):
    context, notes, facts_in_view = [], [], set()
    peak, compactions = 0, 0
    for size, key in steps:
        context.append((size, key))
        used = sum(s for s, _ in context) + 60 * len(notes)
        if used > LIMIT:
            if policy == "none":
                return "failed: context full", peak, len(notes), compactions
            if policy == "truncate":            # drop oldest results until it fits
                while sum(s for s, _ in context) > LIMIT * 0.8:
                    context.pop(0)
            if policy == "compact":             # summarise: keep key facts as notes
                notes += [k for _, k in context if k and k not in notes]
                context = context[-5:]          # keep the most recent raw results
                compactions += 1
        peak = max(peak, sum(s for s, _ in context) + 60 * len(notes))
    kept = {k for _, k in context if k} | set(notes)
    total = {k for _, k in steps if k}
    return f"kept {len(kept)}/{len(total)} key facts", peak, len(notes), compactions

for policy in ("none", "truncate", "compact"):
    result, peak, n_notes, comp = run(policy)
    print(f"{policy:9s} {result:24s} peak context {peak:7,}  notes {n_notes:2d}  compactions {comp}")
```

Output:

```text
none      failed: context full     peak context  99,686  notes  0  compactions 0
truncate  kept 7/27 key facts      peak context  99,686  notes  0  compactions 0
compact   kept 27/27 key facts     peak context  99,692  notes 26  compactions 4
```

With no management, the agent fails when the context fills. Truncation keeps it running but silently drops most of the key facts: it keeps the most recent results, and the facts it needs were mostly found early. Compaction keeps every key fact, as 26 short notes plus one in the recent window, at a cost of four summarisation steps. The simulation assumes the summariser always recognises a key fact, which real summarisers do not. That assumption is where your engineering goes:

- **Tell the compactor what matters.** Its prompt should list what to preserve: decisions and their reasons, identifiers, constraints from the user, failed approaches (so they are not retried), and the current plan.
- **Prefer structured notes to prose.** A list of `decision: reason` lines survives repeated compaction better than paragraphs, which blur with each summary of a summary.
- **Test compaction directly.** Plant facts early in long synthetic runs and check that the agent can still use them after several compactions. This is the agent version of the positional probe in Section 2.4.

## 7.3 Tools for agents

Tools are prompts too: their names, descriptions and outputs all land in the context. Anthropic's guidance on writing tools for agents recommends ([Anthropic, 2025b](https://www.anthropic.com/engineering/writing-tools-for-agents)):

- **Fewer, more capable tools.** Consolidate operations that are used together (find availability and book, rather than two tools), because more tools do not always mean better outcomes.
- **Namespacing.** Group tools under clear service and resource prefixes so the agent can tell overlapping tools apart.
- **Meaningful returns.** Return names and natural-language fields rather than opaque identifiers, unless the identifier is needed for a follow-up call.
- **Token efficiency.** Paginate, filter and truncate large results with sensible defaults, and write error messages that say how to fix the call.
- **A response-format option.** Let the agent ask for a concise or a detailed response.

Each of these reduces what the context policy has to clean up later. A tool that returns 40,000 tokens of raw JSON will defeat any compaction strategy; a tool that returns a 300-token summary with a handle to fetch details is context engineering done at the source.

## 7.4 When to use many agents

Anthropic described a research system in which a lead agent plans and delegates to parallel sub-agents ([Anthropic, 2025c](https://www.anthropic.com/engineering/multi-agent-research-system)). With Claude Opus 4 leading and Claude Sonnet 4 sub-agents, it outperformed a single Claude Opus 4 agent by 90.2% on the company's internal research evaluation. It used about 15 times as many tokens as a chat interaction, and on the BrowseComp benchmark, token usage alone explained 80% of the variance in performance.

Read those numbers together. Much of the gain comes from spending more tokens, in parallel, in clean contexts. Multi-agent designs pay off for broad, parallelisable tasks (research across many sources, reviewing many files) where the value of the answer justifies the cost. They pay off poorly for tightly coupled tasks where every step depends on the last, such as most coding changes, because sub-agents cannot share context cheaply. The same post lists prompting lessons that transfer: give sub-agents detailed briefs with objectives, output formats, tool guidance and boundaries; write explicit effort-scaling rules so that simple queries do not spawn many agents; and start searches broad, then narrow.

## 7.5 Memory across sessions

Context is working memory; anything that must outlive a session needs storage. [Packer et al. (2023)](https://arxiv.org/abs/2310.08560) framed this as an operating-system problem, MemGPT, moving information between a small fast tier (the context) and larger slow tiers. The practical lessons for designers:

- **Store conclusions, not transcripts.** A memory of "the client prefers fixed-price quotes (said 3 March)" is useful; a stored transcript of the conversation where they said it is not.
- **Date and source every memory.** Facts expire. A memory without a date cannot be judged stale.
- **Separate what the user said from what the agent inferred.** Treat inferences as hypotheses to confirm, not as instructions.
- **Treat memory as untrusted input on read.** Anything written from a tool result or web page can carry injected instructions into future sessions (Chapter 10).

## 7.6 Evaluating long-horizon agents

End-to-end success rate is necessary but not sufficient. Add:

- **Consistency** (pass^k, AP Ch. 1): long tasks have many points of failure, so a single successful run proves little.
- **Cost and time per success**, which can vary by an order of magnitude between agent designs with similar success rates (Section 6.1).
- **Trajectory checks:** did the agent ask when it should have, stay within its permissions, avoid repeating failed actions, and keep its notes accurate?
- **Recovery tests:** inject a tool failure, a wrong intermediate result or a contradictory instruction mid-run, and check that the agent notices.

## Worked example: a migration agent that forgot its own decisions

A coding agent migrates a large codebase from one logging library to another over about 400 tool calls. Midway, it starts reintroducing a pattern it had decided to avoid in its first hour.

- **Diagnose.** Its harness truncated old messages when the context filled. The early decision ("do not wrap logger calls in helpers; it breaks line-number reporting") was in a message that had been dropped.
- **Redesign the context policy.** The harness adds a `DECISIONS.md` file that the agent must update whenever it makes a design choice, and the compaction prompt is told to carry decisions forward verbatim.
- **Fix the tools.** The test runner tool returned full logs (often 30,000 tokens); it now returns a summary of failures with a handle to fetch a specific test's log.
- **Test it.** In 20 synthetic long runs with a planted early decision, the redesigned agent respects the decision in 19; the old harness managed 6.

Numbers are illustrative. The lesson is that long-horizon failures are usually context-policy failures, and the fix is in the harness, not in the agent's instructions.

## Exercises

**7.1** In the Section 7.2 listing, change the truncation policy to keep the oldest 20% of results plus the most recent. Does it keep more key facts? Why is this still worse than compaction in a real task?

**7.2** Write the instructions for a compaction step in a customer-support agent that handles one customer's case over several days. List what must be preserved and in what format.

**7.3** A team wants to turn a single coding agent into a five-agent system to "make it smarter". Using Section 7.4, explain when this is likely to help and when it will mainly multiply cost, and propose a cheaper first experiment.
