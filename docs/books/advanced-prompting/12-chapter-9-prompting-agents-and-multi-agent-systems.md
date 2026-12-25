# Chapter 9: Prompting agents and multi-agent systems


PAW Ch. 8 covered the basics of tool use: good tool descriptions, an agent system prompt with a goal, a done condition and action boundaries, and a rule for when to stop. This chapter is about agents that run for many steps, and systems in which agents delegate to other agents. At that scale, the prompts that matter most are not only the system prompt but the tool results the agent reads, the plans and notes it keeps, and the briefs one agent writes for another.

## 9.1 Every step is a new prompt

An agent runs a loop: the model reads its context, chooses an action, a tool runs, and the result is appended to the context. Step 40 is a prompt made of the system prompt, the task, and 39 rounds of actions and results, most of it written by tools and by the model itself. Context engineering (Ch. 2) therefore decides whether long agent runs succeed: what tools return, what gets cleared, what is summarised, and what the agent writes down for later.

## 9.2 Tool results are prompts

Design tool output for a reader with limited attention:

- **Return what the next decision needs,** in a compact, consistent structure. Prefer ids plus names over full records; offer a detail tool for the rest.
- **Truncate with guidance.** When a result is too long, cut it and say how to narrow the request (“412 matches; first 20 shown; filter by date or status”).
- **Make errors actionable.** “Error 400” teaches nothing. “Missing email; ask the user for the email on the order” tells the agent what to do next.
- **Label untrusted content.** Text from web pages, emails or documents should be wrapped and marked as data, so that instructions inside it are reported rather than followed (PAW Ch. 14).

## 9.3 Plans, progress notes and reflection

For tasks longer than a few steps, ask the agent to write a short plan before acting and to update it as it learns. A plan in the context helps the model keep its place after many tool results. For tasks that outlast one context window, have the agent maintain a progress file: what is done, what was decided and why, what is next. After compaction or a restart, the agent re-reads the file instead of rediscovering everything.

Reflection between attempts also helps: in Reflexion, an agent that fails writes a short verbal lesson (“I searched by name, but records are keyed by email”) that is kept in memory for the next attempt, improving success on several agent benchmarks ([Shinn et al., 2023](https://arxiv.org/abs/2303.11366)). As with critique–revise (Ch. 6), reflection works best when it rests on a real signal, such as a failed test, an error or a check, rather than self-assessment alone.

## 9.4 Writing briefs for other agents

In a multi-agent system, a lead agent splits work and delegates pieces to subagents, each with its own fresh context. The subagent knows only what the brief tells it, so the brief is the most important prompt in the system. Anthropic’s account of its multi-agent research system describes subagents that duplicated work or misread their task when given short, vague instructions, and improvements once the lead agent was taught to write detailed briefs and to scale the number of subagents to the difficulty of the question ([Anthropic, 2025](https://www.anthropic.com/engineering/multi-agent-research-system)). The same account reports that its multi-agent runs used about 15 times as many tokens as chat interactions, so they pay off only for valuable, parallelisable tasks.

A brief should contain:

1. **Objective:** what to find or do, and why it matters to the larger task.
2. **Context:** what is already known, so that the subagent does not redo it.
3. **Boundaries:** what is in and out of scope, and which actions are not allowed.
4. **Sources and tools:** where to look first, and what to avoid.
5. **Output format:** exactly what to return, so that the lead can combine results.
6. **Stopping rule:** when the task is done, and the effort budget (for example, “at most 10 searches”).

Write briefs as if to a capable colleague who has never seen the conversation: this is the colleague test from PAW Ch. 1, applied by one model to another.

## 9.5 Budgets, loops and stopping

Agents fail expensively by looping: repeating a failing call, or wandering without converging. Defend in code, not only in the prompt:

- a step or token budget per task, with a clear message when it is reached;
- detection of repeated identical calls;
- a required confirmation step before any action with consequences outside the sandbox (PAW Ch. 8 and 14);
- a final check of the done condition against the real state of the world (for example, re-read the record you meant to change).

The listing shows a minimal loop with actionable tool errors, truncation, a step budget and repeat detection. The two “models” are scripted stand-ins, so the logic runs offline.

```python
import json

def tool_result(ok, data=None, error=None, hint=None, limit=400):
    """Format tool output for the model: short, structured, and with errors
    that say what to do next. Long data is truncated with a note."""
    if ok:
        text = json.dumps(data)
        if len(text) > limit:
            text = text[:limit] + f' ... [truncated {len(text) - limit} chars; narrow the query]'
        return {"ok": True, "data": text}
    return {"ok": False, "error": error, "hint": hint}

TOOLS = {
    "search_orders": lambda a: tool_result(True, [{"id": "A17", "status": "delayed"}])
        if a.get("email") else tool_result(False, error="missing email",
                                           hint="ask the user for the email on the order"),
    "get_order": lambda a: tool_result(True, {"id": a["id"], "eta": "2026-12-29"}),
}

def run_agent(model_step, max_steps=6, max_repeats=2):
    """model_step(history) returns {"tool": name, "args": {...}} or {"final": text}."""
    history, seen = [], {}
    for step in range(1, max_steps + 1):
        action = model_step(history)
        if "final" in action:
            return f"done in {step} steps: {action['final']}"
        key = json.dumps(action, sort_keys=True)
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > max_repeats:
            return f"stopped at step {step}: repeated the same call {seen[key]} times"
        result = TOOLS[action["tool"]](action["args"])
        history.append({"action": action, "result": result})
        print(f"  step {step}: {action['tool']}({action['args']}) -> {result}")
    return f"stopped: step budget of {max_steps} used up"

# Two scripted stand-ins for a model: one that reads the error hint, one that loops.
def good_model(history):
    script = [{"tool": "search_orders", "args": {}},
              {"tool": "search_orders", "args": {"email": "kim@example.com"}},
              {"tool": "get_order", "args": {"id": "A17"}},
              {"final": "Order A17 is delayed; new estimate 29 December."}]
    return script[len(history)]

def looping_model(history):
    return {"tool": "search_orders", "args": {}}

print("good model:");    print(" ", run_agent(good_model))
print("looping model:"); print(" ", run_agent(looping_model))
```

Output:

```text
good model:
  step 1: search_orders({}) -> {'ok': False, 'error': 'missing email', 'hint': 'ask the user for the email on the order'}
  step 2: search_orders({'email': 'kim@example.com'}) -> {'ok': True, 'data': '[{"id": "A17", "status": "delayed"}]'}
  step 3: get_order({'id': 'A17'}) -> {'ok': True, 'data': '{"id": "A17", "eta": "2026-12-29"}'}
  done in 4 steps: Order A17 is delayed; new estimate 29 December.
looping model:
  step 1: search_orders({}) -> {'ok': False, 'error': 'missing email', 'hint': 'ask the user for the email on the order'}
  step 2: search_orders({}) -> {'ok': False, 'error': 'missing email', 'hint': 'ask the user for the email on the order'}
  stopped at step 3: repeated the same call 3 times
```

The first stand-in uses the hint (in a real conversation it would ask the user for the email between steps 1 and 2) and finishes. The second repeats the same failing call and is stopped by code on its third attempt, instead of burning its whole budget.

## 9.6 Evaluating agents

Agent evaluation needs more than a final-answer check:

- **Outcome:** did the world end up in the right state? Check the database, the file system or the booking, not the agent’s claim.
- **Consistency:** report pass^k as well as pass@1 (Ch. 1). Agents are high-variance, and users meet every run.
- **Trajectory:** did the agent take forbidden or wasteful actions on the way, even if it succeeded? Grade transcripts against a rubric for safety and efficiency.
- **Cost per success:** total tokens and tool calls divided by successful tasks. An agent that succeeds 5% more often at three times the cost may not be an improvement.

## Worked example: rewriting a subagent brief

A research agent delegated with briefs like this:

```text
Research the competitors of Acme Robotics.
```

Three subagents returned overlapping lists, one researched a different company named Acme, and none gave sources. The rewritten brief:

```text
Objective: list direct competitors of Acme Robotics (warehouse picking robots,
headquartered in Leeds, UK) for a market-entry memo.
Already known: Ocado and AutoStore are covered by another researcher; skip them.
Scope: companies selling autonomous picking robots to European warehouses,
founded or active since 2020. Exclude general industrial-arm makers.
Sources: company websites, recent funding announcements, trade press. Do not
rely on a single listicle.
Return: a table with company, country, product, evidence of European
customers, and a source URL for each row. Up to 8 companies.
Stop after 12 searches, or earlier if you have 8 well-sourced companies.
```

With briefs in this form, duplicate work disappeared, the entity confusion stopped, and every row came with a source the lead agent could check.

## Exercises

**9.1** Rewrite this tool error so that an agent can act on it: `{"error": "422 Unprocessable Entity"}` from a calendar tool when the requested end time is before the start time.

**9.2** An agent succeeds on 80% of tasks at pass@1 but only 45% at pass^3. What does this tell you, and what would you investigate first?

**9.3** Write a brief for a subagent that must find the return policy of three online shops and report them in a comparable format.
