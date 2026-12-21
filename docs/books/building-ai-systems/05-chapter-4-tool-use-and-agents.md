# Chapter 4: Tool use and agents


An agent is a model that decides, step by step, which tools to call until a task is done. Agents can handle open-ended work that no fixed pipeline anticipates. They are also slower, costlier, harder to test and easier to manipulate than a fixed workflow. Use the least autonomy that solves the problem.

## 4.1 From function calling to agents

Native tool calling works the same way across major providers. You describe each tool with a name, a description and a JSON Schema for its inputs. The model replies either with text or with a request to call a tool. Your code runs the tool and returns the result, and the model continues. Research such as ReAct, which interleaves reasoning and actions ([Yao et al., 2022](https://arxiv.org/abs/2210.03629)), and Toolformer ([Schick et al., 2023](https://arxiv.org/abs/2302.04761)) established the pattern; current models are trained for it directly.

## 4.2 Workflow or agent?

| Pattern | Who decides the steps | Use when |
| --- | --- | --- |
| Single call | Nobody; one prompt | The task fits one well-specified prompt |
| Chain | You, in code | Steps are known and always the same |
| Router | The model picks one branch | Inputs fall into distinct categories with different handling |
| Orchestrator and workers | The model splits the task; workers run in parallel | Subtasks are independent, such as researching several sources |
| Evaluator and optimiser loop | The model drafts; a second call critiques | Quality improves measurably with revision |
| Autonomous agent | The model, until it decides it is done | Steps cannot be known in advance |

Most production systems are chains and routers with one agentic step inside. Start there.

## 4.3 Designing tools models use well

- **One clear job per tool**, with a name and description a new engineer would understand. The description is a prompt: say when to use the tool and when not to.
- **Typed, minimal inputs.** Use enums for fixed choices, and do not ask the model for values your code already knows, such as the user id.
- **Useful errors.** Return “order A17 not found; ids look like A123” instead of a stack trace, so the model can correct itself.
- **Compact results.** Return the fields the model needs, not a 50 KB API response. Paginate large results.
- **Idempotency.** Accept an idempotency key on any tool that creates or changes something, so a retry cannot charge a customer twice.
- **Least privilege.** Give the agent read-only tools unless the task requires writes, and scope credentials to the current user.

## 4.4 A guarded agent loop

The loop below shows the controls every production agent needs: a step budget, a tool registry that generates schemas from type hints, errors fed back instead of crashing, and a human approval gate on tools with side effects. It uses a scripted model so it runs offline; in production, the `model` function wraps your provider’s tool-calling API. **Tested**:

```python
"""A minimal, guarded tool-calling agent loop."""
import inspect, json
from typing import Callable

TOOLS: dict[str, dict] = {}

def tool(side_effect: bool = False):
    def wrap(fn: Callable):
        params = {n: {"type": {int: "integer", float: "number", str: "string"}.get(p.annotation, "string")}
                  for n, p in inspect.signature(fn).parameters.items()}
        TOOLS[fn.__name__] = {"fn": fn, "side_effect": side_effect, "schema": {
            "name": fn.__name__, "description": (fn.__doc__ or "").strip(),
            "input_schema": {"type": "object", "properties": params, "required": list(params)}}}
        return fn
    return wrap

@tool()
def get_order(order_id: str) -> dict:
    """Look up an order by id."""
    return {"order_id": order_id, "status": "delivered", "total": 42.50}

@tool(side_effect=True)
def issue_refund(order_id: str, amount: float) -> dict:
    """Refund an order. Requires human approval."""
    return {"refunded": amount}

def run_agent(task: str, model: Callable[[list], dict], approve: Callable[[str, dict], bool],
              max_steps: int = 8) -> str:
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = model(messages)                       # {"text": ...} or {"tool": name, "args": {...}}
        if "tool" not in reply:
            return reply["text"]
        name, args = reply["tool"], reply["args"]
        spec = TOOLS.get(name)
        if spec is None:
            result = {"error": f"unknown tool {name}"}
        elif spec["side_effect"] and not approve(name, args):
            result = {"error": "action declined by the user"}
        else:
            try:
                result = spec["fn"](**args)
            except Exception as e:                    # feed errors back; never crash the loop
                result = {"error": str(e)}
        messages += [{"role": "assistant", "tool_call": reply},
                     {"role": "tool", "name": name, "content": json.dumps(result)}]
    return "Stopped: step budget exhausted."

if __name__ == "__main__":
    script = iter([{"tool": "get_order", "args": {"order_id": "A17"}},
                   {"tool": "issue_refund", "args": {"order_id": "A17", "amount": 42.5}},
                   {"text": "Refund declined by you, so I left order A17 unchanged."}])
    out = run_agent("Refund order A17", lambda m: next(script), approve=lambda n, a: False)
    print(out); assert "declined" in out
    print(json.dumps(TOOLS["issue_refund"]["schema"])[:120])
```

In a real system, also cap total tokens and wall-clock time, log every step as a trace (Chapter 9), and validate tool arguments against the schema before execution.

## 4.5 The Model Context Protocol

The Model Context Protocol (MCP) is an open standard for connecting models to tools and data through servers that any compatible client can use. Anthropic donated MCP to the Agentic AI Foundation, a directed fund under the Linux Foundation, on 2025-12-09 ([MCP blog](https://blog.modelcontextprotocol.io/posts/2025-12-09-mcp-joins-agentic-ai-foundation/)). The current specification revision, 2026-07-28, is a significant redesign: it removes protocol-level sessions and the initialize handshake so every request is self-describing, adds a `server/discover` call, moves long-running tasks into an extension, and deprecates the Roots, Sampling and Logging features under a new twelve-month deprecation policy ([changelog](https://modelcontextprotocol.io/specification/latest/changelog)). If you built on an earlier revision, read the changelog before upgrading.

Build an MCP server when you want one integration to serve many AI clients. Write tools directly in your application when only your application uses them. Treat third-party MCP servers as third-party code with access to your data: review them, pin versions and scope their credentials (Chapter 11).

## 4.6 Memory and context management

Long-running agents fill their context window. Three techniques keep them on track:

- **Summarise and truncate.** Replace old turns with a running summary, keeping the original task and recent steps verbatim.
- **External memory.** Let the agent write notes to a file or database tool and read them back, instead of keeping everything in context.
- **Sub-agents.** Hand a self-contained subtask to a fresh context with only the brief it needs, and return only the result.

## 4.7 Testing agents

Grade outcomes and trajectories. An outcome check asks whether the final state is right: was the refund issued for the right amount? A trajectory check asks whether the path was acceptable: did it call a write tool without approval, loop, or take 30 steps for a 3-step task? Run each test several times, because agents are stochastic, and report the pass rate rather than a single pass or fail. Build test environments with mocked tools and seeded data so runs are reproducible and side-effect free.

For threats specific to agents, such as goal hijacking, tool misuse and memory poisoning, see the [OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) and Chapter 11.
