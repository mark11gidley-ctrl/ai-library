# Chapter 2: The agent loop and reasoning patterns


Every agent runs the same loop: read the context, decide, act, observe, repeat until a stopping rule fires. Reasoning patterns are different ways of structuring the *decide* step, and the right choice depends on how costly mistakes are and how predictable the task is.

## 2.1 The loop

At step *t* the harness builds a context from the goal, the history of actions and observations, and any retrieved memory. The model returns either an action (a tool call with arguments) or a final answer. The harness executes the action, appends the observation, and loops. Three stopping rules belong in every loop:

1. **The model declares completion** by returning an answer instead of an action.
2. **A budget runs out**: steps, tokens, wall-clock time or money.
3. **A progress check fails**: the same action repeats, or no new information has arrived for several steps.

The listing below is a complete loop with all three rules. Errors from tools come back as observations, because a model that sees “ERROR: only arithmetic is allowed” can correct itself, while a crashed loop cannot. *Tested.*

```python
"""A minimal agent loop with explicit stopping rules (Chapter 2)."""
import json
from dataclasses import dataclass, field
from typing import Callable

@dataclass
class Step:
    thought: str
    action: str | None = None          # tool name, or None for a final answer
    args: dict = field(default_factory=dict)
    answer: str | None = None

def calculator(expression: str) -> str:
    """Evaluate +, -, *, / on numbers only."""
    if not set(expression) <= set("0123456789+-*/(). "):
        raise ValueError("only arithmetic is allowed")
    return str(eval(expression, {"__builtins__": {}}))

def lookup(key: str) -> str:
    """Read a fact from a tiny knowledge base."""
    kb = {"eiffel_height_m": "330", "statue_liberty_height_m": "93"}
    return kb.get(key, "not found")

TOOLS: dict[str, Callable[..., str]] = {"calculator": calculator, "lookup": lookup}

def run(goal: str, policy: Callable[[list[dict]], Step], max_steps: int = 10,
        max_repeats: int = 2) -> tuple[str, list[dict]]:
    """Run thought -> action -> observation until an answer, a budget or a loop stops it."""
    trace: list[dict] = [{"role": "goal", "content": goal}]
    seen: dict[str, int] = {}
    for _ in range(max_steps):
        step = policy(trace)
        trace.append({"role": "thought", "content": step.thought})
        if step.answer is not None:                    # stopping rule 1: the model says it is done
            return step.answer, trace
        key = json.dumps([step.action, step.args], sort_keys=True)
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > max_repeats:                    # stopping rule 2: identical call repeated
            return "Stopped: repeated the same action without progress.", trace
        try:
            obs = TOOLS[step.action](**step.args)
        except Exception as exc:                       # errors become observations, not crashes
            obs = f"ERROR: {exc}"
        trace.append({"role": "action", "content": key})
        trace.append({"role": "observation", "content": obs})
    return "Stopped: step budget exhausted.", trace     # stopping rule 3: budget

if __name__ == "__main__":
    script = iter([
        Step("I need both heights.", "lookup", {"key": "eiffel_height_m"}),
        Step("Now the statue.", "lookup", {"key": "statue_liberty_height_m"}),
        Step("Divide to get the ratio.", "calculator", {"expression": "330 / 93"}),
        Step("I have the ratio.", answer="The Eiffel Tower is about 3.5 times as tall."),
    ])
    answer, trace = run("How many times taller is the Eiffel Tower than the Statue of Liberty?",
                        lambda t: next(script))
    print(answer)
    assert any(m["content"].startswith("3.548") for m in trace if m["role"] == "observation")
    looping = run("Loop test", lambda t: Step("again", "lookup", {"key": "x"}))
    print(looping[0]); assert looping[0].startswith("Stopped: repeated")
```

In production, `policy` wraps a model API: it serialises `trace` into messages, passes the tool schemas, and parses the returned tool call. Everything else stays the same.

## 2.2 Reasoning patterns

The patterns below differ in when the agent thinks, how far ahead it commits, and whether it checks its own work. They combine freely.

| Pattern | How it works | Strength | Weakness | Key source |
| --- | --- | --- | --- | --- |
| Chain of thought | Reason in text before answering | Better multi-step accuracy at low cost | No contact with the world; errors compound silently | [Wei et al., 2022](https://arxiv.org/abs/2201.11903) |
| ReAct | Interleave a thought, an action and an observation at every step | Grounds reasoning in fresh observations; easy to trace | Myopic: plans one step at a time | [Yao et al., 2022](https://arxiv.org/abs/2210.03629) |
| Plan-and-execute | Write a full plan first, then execute steps, replanning on failure | Fewer model calls; plan can be reviewed or approved | Plan goes stale when the world surprises it | [Wang et al., Plan-and-Solve, 2023](https://arxiv.org/abs/2305.04091); [Xu et al., ReWOO, 2023](https://arxiv.org/abs/2305.18323) |
| Reflection | After an attempt, critique it in words and retry with the critique in context | Learns within an episode without weight updates | Self-critique can be confidently wrong without an external signal | [Shinn et al., Reflexion, 2023](https://arxiv.org/abs/2303.11366); [Madaan et al., Self-Refine, 2023](https://arxiv.org/abs/2303.17651) |
| Sampling and voting | Generate several solutions and take the majority or the best by a verifier | Strong where answers can be checked | Multiplies cost | [Wang et al., Self-Consistency, 2022](https://arxiv.org/abs/2203.11171) |
| Tree search | Expand alternative thoughts or actions, evaluate them, back up and explore | Solves problems that need lookahead | Expensive; needs a good value estimate | [Yao et al., Tree of Thoughts, 2023](https://arxiv.org/abs/2305.10601); [Zhou et al., LATS, 2023](https://arxiv.org/abs/2310.04406) |

## 2.3 Reasoning models changed the defaults

Since late 2024, frontier models have been trained with reinforcement learning to produce long internal reasoning before answering ([OpenAI, Learning to reason with LLMs, September 2024](https://openai.com/index/learning-to-reason-with-llms/)). Most current models can also reason *between* tool calls, so a single model turn can contain think, call, think, call. Two consequences for agent design:

- **Prompted scaffolds matter less.** Explicit “Thought:” fields, hand-written plan templates and elaborate self-critique prompts that helped 2023 models often add little to a reasoning model and can hurt by constraining it. Start with a plain loop and add structure only where evaluation shows a gain.
- **External verification matters more.** A model that reasons well also rationalises well. The most reliable reflection signal is an external one: a test that fails, a compiler error, a schema violation, a second model with different instructions. Reflection works best when the critic has information the actor lacked.

## 2.4 Choosing a pattern

Use this decision sequence:

1. If the steps are known, write a workflow, not an agent (Chapter 1).
2. If each step’s result changes what comes next, start with a ReAct-style loop on a reasoning model.
3. If a human must review the intended actions before any run, or the tools are slow and costly, use plan-and-execute with an approval gate on the plan.
4. If success can be checked automatically (tests, a validator, a known answer), add a verify-and-retry step or sample several attempts and keep the one that passes.
5. Use tree search only when the task genuinely needs lookahead and you can afford it, such as puzzles, proofs or game-like environments.

## 2.5 Five workflow patterns agents are built from

Anthropic’s guide names five composable patterns that sit between a single call and a full agent: *prompt chaining* (fixed sequence of calls), *routing* (classify, then dispatch), *parallelisation* (fan out sections or votes), *orchestrator-workers* (a model breaks a task into subtasks for workers) and *evaluator-optimizer* (one model generates, another critiques, loop) ([Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)). Treat these as the standard vocabulary for describing an agentic system’s architecture in design reviews; Appendix A lists them with when to use each.

## Chapter summary

- The loop is read, decide, act, observe. Every loop needs three stopping rules: completion, budget and lack of progress.
- ReAct, plan-and-execute, reflection, sampling and search are ways to structure the decision. They combine.
- With reasoning models, start simple; invest in external verification rather than elaborate prompted scaffolds.

## Further reading

- Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629).
- Shinn et al., [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366).
- Yao et al., [Tree of Thoughts](https://arxiv.org/abs/2305.10601).
- Huang et al., [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798), on the limits of reflection without external feedback.
