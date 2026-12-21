# Chapter 3: Tool use and protocols


Tools are an agent’s hands, and the tool interface is the single biggest lever on agent quality that a developer controls directly. A model can only choose well among actions it understands, so every tool name, description, parameter and error message is part of the prompt.

## 3.1 How function calling works

In native function calling, the developer sends the model a list of tool definitions, each with a name, a natural-language description and a JSON Schema for its input. The model may respond with a structured request to call one or more tools. The application, not the model, executes the call and returns the result in a following message. The model never runs code itself; it only emits a request that the harness can accept, modify or refuse. That separation is what makes permissions and auditing possible (Chapter 11).

Research established the capability before products standardised it. Toolformer showed that a model can learn when to call APIs from self-generated examples ([Schick et al., 2023](https://arxiv.org/abs/2302.04761)). Gorilla and ToolLLM scaled tool use to thousands of real APIs ([Patil et al., 2023](https://arxiv.org/abs/2305.15334); [Qin et al., 2023](https://arxiv.org/abs/2307.16789)). The Berkeley Function Calling Leaderboard tracks accuracy across simple, parallel, multi-turn and abstention cases ([BFCL](https://gorilla.cs.berkeley.edu/leaderboard.html)).

## 3.2 Designing tools agents use well

Anthropic’s engineering guidance, drawn from building and evaluating many agents, reduces to five rules ([Writing effective tools for agents, September 2025](https://www.anthropic.com/engineering/writing-tools-for-agents)): choose a small set of high-impact tools; namespace related tools with shared prefixes; return high-signal, human-readable information rather than opaque IDs; limit response size with pagination, filtering or truncation; and write error messages that tell the agent how to fix the call. Add three from classical planning:

- **State preconditions and effects.** “Deletes the file permanently. Fails if the path is a directory.” This is the STRIPS idea from Chapter 1, written in prose.
- **Design for the task, not the API.** One `schedule_meeting` tool that finds a free slot and books it beats three thin wrappers (`list_calendars`, `get_free_busy`, `create_event`) that the model must sequence correctly.
- **Make destructive tools distinct.** Separate `read_*` from `write_*` and `delete_*` tools so permissions can be set per tool and humans can see at a glance what an agent is allowed to do.

| Anti-pattern | Symptom | Fix |
| --- | --- | --- |
| Vague description | Model calls the wrong tool or invents arguments | Say what it does, when to use it, what it returns, and when not to use it |
| Huge raw output | Context fills; model loses the thread | Paginate, summarise, return only needed fields |
| Opaque IDs only | Model confuses entities | Return names alongside IDs |
| Silent failure | Model assumes success | Return an explicit error with a suggested fix |
| Overlapping tools | Inconsistent choices between near-duplicates | Merge them, or sharpen the boundary in both descriptions |
| Free-text enums | Arguments drift (“pending”, “Pending”, “in progress”) | Use a schema `enum` |

## 3.3 A typed tool registry

The listing generates each schema from Python type hints and the docstring, validates arguments before execution, and turns every failure into an error message the model can act on. It is the core of any harness. *Tested.*

```python
"""Typed tools with schema generation, validation and agent-friendly errors (Chapter 3)."""
import inspect, json
from typing import Callable, Literal, get_args, get_origin

PY_TO_JSON = {str: "string", int: "integer", float: "number", bool: "boolean"}
REGISTRY: dict[str, dict] = {}

def tool(fn: Callable) -> Callable:
    """Register fn; its docstring and type hints become the schema the model sees."""
    props, required = {}, []
    for name, p in inspect.signature(fn).parameters.items():
        ann = p.annotation
        if get_origin(ann) is Literal:
            props[name] = {"type": "string", "enum": list(get_args(ann))}
        else:
            props[name] = {"type": PY_TO_JSON[ann]}
        if p.default is inspect.Parameter.empty:
            required.append(name)
    REGISTRY[fn.__name__] = {"fn": fn, "schema": {
        "name": fn.__name__, "description": inspect.getdoc(fn),
        "input_schema": {"type": "object", "properties": props,
                         "required": required, "additionalProperties": False}}}
    return fn

def call(name: str, args: dict) -> dict:
    """Validate arguments against the schema, run the tool, and return a structured result."""
    if name not in REGISTRY:
        return {"ok": False, "error": f"Unknown tool '{name}'. Available: {sorted(REGISTRY)}"}
    schema = REGISTRY[name]["schema"]["input_schema"]
    missing = [k for k in schema["required"] if k not in args]
    extra = [k for k in args if k not in schema["properties"]]
    if missing or extra:
        return {"ok": False, "error": f"Missing {missing}, unexpected {extra}. Expected {schema['properties']}"}
    for k, v in args.items():
        spec = schema["properties"][k]
        expected = {"string": str, "integer": int, "number": (int, float), "boolean": bool}[spec["type"]]
        if not isinstance(v, expected) or (spec["type"] != "boolean" and isinstance(v, bool)):
            return {"ok": False, "error": f"'{k}' must be {spec['type']}, got {type(v).__name__}"}
        if "enum" in spec and v not in spec["enum"]:
            return {"ok": False, "error": f"'{k}' must be one of {spec['enum']}, got '{v}'"}
    try:
        return {"ok": True, "result": REGISTRY[name]["fn"](**args)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

@tool
def search_tickets(query: str, status: Literal["open", "closed", "any"] = "open", limit: int = 5) -> list:
    """Search support tickets by keyword. Returns at most `limit` tickets (title, id, status),
    newest first. Use status="any" to include closed tickets."""
    data = [{"id": "T-104", "title": "Login fails on Safari", "status": "open"},
            {"id": "T-099", "title": "Login slow after update", "status": "closed"}]
    hits = [t for t in data if query.lower() in t["title"].lower()
            and (status == "any" or t["status"] == status)]
    return hits[:limit]

if __name__ == "__main__":
    assert call("search_tickets", {"query": "login"})["result"][0]["id"] == "T-104"
    assert len(call("search_tickets", {"query": "login", "status": "any"})["result"]) == 2
    err = call("search_tickets", {"query": "login", "status": "pending"})
    print(err); assert not err["ok"] and "one of" in err["error"]
    assert "Missing ['query']" in call("search_tickets", {})["error"]
    assert "must be integer" in call("search_tickets", {"query": "x", "limit": "3"})["error"]
    print("all checks passed")
```

Most model APIs now also offer *strict* or *structured* tool calling, where the model’s output is constrained to match the schema during generation. Use it where available; keep the server-side validation anyway, because the harness must never trust input it did not check.

## 3.4 Scaling the toolset

Accuracy falls as the number of tools grows: definitions crowd the context and similar tools are confused. Four techniques keep large toolsets usable:

1. **Tool search.** Expose a `search_tools` meta-tool and load full definitions only for the tools the agent asks for.
2. **Progressive disclosure through skills.** Package instructions, scripts and resources for a specialised job in a folder that the agent loads only when the task calls for it. Anthropic introduced this format as Agent Skills and contributed it to the Agentic AI Foundation in October 2026 ([Linux Foundation, 22 October 2026](https://www.linuxfoundation.org/press/agentic-ai-foundation-announces-four-new-projects-agent-skills-open-responses-openenv-and-opensandbox)).
3. **Code as the action.** Instead of many narrow tools, give the agent a sandboxed interpreter and a library. One generated script can call ten functions, filter their results and return a short summary, which saves both steps and context ([Wang et al., CodeAct, 2024](https://arxiv.org/abs/2402.01030)).
4. **Sub-agents.** Give a specialist agent its own small toolset and expose it to the main agent as a single tool (Chapter 8).

## 3.5 The Model Context Protocol

MCP is an open protocol that standardises how applications expose tools, resources (readable data) and prompts to models, so that one server works with any compatible client ([specification](https://modelcontextprotocol.io/specification/latest)). Before MCP, every agent framework needed its own adapter for every service: an M-by-N integration problem. MCP turns it into M plus N. It is governed by the Agentic AI Foundation, a directed fund of the Linux Foundation whose founding projects were MCP, goose and AGENTS.md ([Linux Foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)).

The current specification revision, dated 2026-07-28, is a substantial redesign of the 2025-11-25 revision ([changelog](https://modelcontextprotocol.io/specification/latest/changelog)). The changes an agent builder needs to know:

- **Stateless by default.** The initialize handshake and protocol-level sessions are gone. Each request carries its protocol version and client capabilities in metadata, and servers that need state across calls mint explicit handles passed as ordinary arguments.
- **Discovery.** Servers must implement `server/discover` to advertise versions, capabilities and identity.
- **Multi round-trip requests.** Instead of the server calling back to the client mid-request (for sampling or elicitation), a server returns an `input_required` result and the client retries with the requested information.
- **Long-running tasks** moved from the core into an official extension.
- **Deprecations** under a new twelve-month policy: Roots, Sampling and Logging; dynamic client registration in favour of Client ID Metadata Documents for OAuth.
- **Caching hints.** List and read results carry `ttlMs` and `cacheScope`, and servers should return tools in a deterministic order to improve prompt-cache hit rates.

If you maintain an MCP server or client built on an earlier revision, read the full changelog before upgrading; the transport and lifecycle changes are not backward compatible at the wire level.

## 3.6 Agent-to-agent protocols

MCP connects an agent to tools. The Agent2Agent protocol (A2A) connects agents to *each other*: an agent publishes an Agent Card describing its skills and endpoint, and clients delegate tasks to it and receive status updates and artefacts. Google contributed A2A to the Linux Foundation in June 2025, and version 1.0, described as the first stable production release, shipped in March 2026 with signed Agent Cards for identity verification ([Google Open Source Blog, April 2026](https://opensource.googleblog.com/2026/04/a-year-of-open-collaboration-celebrating-the-anniversary-of-a2a.html)). A useful mental model: use MCP when the remote side is a capability you control the use of, and A2A when the remote side is an autonomous party that plans its own work and may take time.

## Chapter summary

- The model requests tool calls; the harness validates and executes them. That boundary is where safety and quality live.
- Few, task-shaped, well-described tools with concise outputs and corrective errors beat many thin API wrappers.
- Large toolsets need tool search, skills, code execution or sub-agents.
- MCP standardises agent-to-tool connections (current revision 2026-07-28, stateless); A2A standardises agent-to-agent delegation (v1.0, March 2026).

## Further reading

- Anthropic, [Writing effective tools for agents, with agents](https://www.anthropic.com/engineering/writing-tools-for-agents).
- [Model Context Protocol specification and changelog](https://modelcontextprotocol.io/specification/latest/changelog).
- Wang et al., [Executable Code Actions Elicit Better LLM Agents (CodeAct)](https://arxiv.org/abs/2402.01030).
- Patil et al., [Gorilla: Large Language Model Connected with Massive APIs](https://arxiv.org/abs/2305.15334).
