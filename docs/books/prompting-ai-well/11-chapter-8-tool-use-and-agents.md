# Chapter 8: Tool use and agents


In an agent, the tool definitions and the system prompt are the whole interface between your intentions and the model’s actions. Write tool descriptions as carefully as documentation for a new engineer, give the agent a clear goal and stopping point, and enforce permissions in code rather than trusting the prompt.

## 8.1 How tool calling works

You describe each tool with a name, a natural-language description and a JSON Schema for its inputs. When the model decides a tool would help, it returns a structured call instead of (or as well as) text. Your code runs the tool and sends the result back as a tool message, and the model continues. An **agent** is this loop repeated: the model chooses actions, observes results and decides what to do next until the goal is met. The pattern of interleaving reasoning with actions was formalized as **ReAct** ([Yao et al., 2022](https://arxiv.org/abs/2210.03629)). *AI Agents and Autonomous Systems* covers agent architecture in depth.

The **Model Context Protocol (MCP)**, released by Anthropic as an open standard in November 2024 and since adopted by other vendors and tools, standardizes how applications expose tools and data to models. MCP changes how tools are connected, not how they should be described: the advice below applies to MCP tools as much as to tools defined in code.

## 8.2 Writing tool descriptions

The model chooses tools by reading their descriptions. Vague descriptions cause wrong tool choices, missing calls and malformed arguments. A good description answers:

- **What does the tool do and return?**
- **When should it be used, and when not?** Especially when two tools overlap.
- **What do the parameters mean?** Units, formats, valid ranges and examples.
- **What are the side effects?** Does it only read, or does it change something?
- **What are the limits?** Rate limits, maximum results, data freshness.

**Before.**

```json
{
  "name": "search",
  "description": "Searches.",
  "input_schema": {"type": "object",
    "properties": {"q": {"type": "string"}}}
}
```

**After.**

```json
{
  "name": "search_orders",
  "description": "Search this store's customer orders by order number, customer email or product name. Read-only. Returns up to 20 orders, newest first, each with status, items and shipping dates. Use this for questions about a specific order. Do not use it for product availability; use check_inventory for that.",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": {"type": "string", "description": "An order number like 'A-10442', a full customer email, or a product name."},
      "status": {"type": "string", "enum": ["any", "pending", "shipped", "delivered", "returned"], "description": "Filter by status. Use 'any' unless the user asks about a specific status."}
    },
    "required": ["query", "status"]
  }
}
```

Keep the tool set small and distinct. Ten overlapping tools confuse a model more than four clear ones. Return tool results that are concise and meaningful: a readable summary with stable identifiers beats a raw 5,000-line API dump.

## 8.3 The agent’s system prompt

Beyond the general advice in Chapter 4, an agent prompt needs:

1. **A clear goal and definition of done.** “The task is finished when all tests pass and you have summarized the change.”
2. **Boundaries on action.** Which actions it may take freely, which need confirmation, and which are forbidden. For example: “You may read any file. Ask before deleting files, sending email or making purchases.”
3. **Guidance on tool strategy.** “Search before answering questions about orders. Run independent lookups in parallel.” Several current models already make independent tool calls in parallel by default, and Anthropic’s guide shows how to strengthen or reduce this with a short instruction block ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)).
4. **What to do when stuck.** “If a tool fails twice with the same error, stop and report what you tried rather than retrying.”
5. **How to report.** What the final message should contain and who reads it.

## 8.4 Errors, loops and long tasks

- **Make errors informative.** A tool error that says “Invalid date format: expected YYYY-MM-DD, got 12/03” lets the model fix its call. “Error 400” does not.
- **Cap iterations and cost in code.** A prompt that says “do not loop forever” is not a control. Set a maximum number of steps and a budget.
- **Manage the context.** Long agent runs fill the window with tool output. Summarize old results, keep a running notes file the agent can read, or trim tool output to what matters.
- **Ask for a plan on long tasks.** For multi-hour work, have the agent write a short plan and a progress log, which also helps a fresh session pick up where the last one stopped.

## 8.5 Safety for agents

An agent that reads untrusted content (web pages, emails, documents) and can take actions is the main target of prompt injection (Chapter 14). The prompt can help, but the real protection is architectural: least-privilege tools, confirmation for consequential actions, and separation between reading untrusted data and acting. OWASP’s 2025 list names **Excessive Agency** (LLM06) as a top risk for exactly this reason ([OWASP summary](https://securityboulevard.com/2026/03/the-owasp-top-10-for-llm-applications-2025-explained-simply/)).

## Worked example: an agent that knows when to stop

**Before.**

```text
You are an autonomous agent. Fix the failing tests in this repository.
```

The agent “fixes” the tests by editing the test assertions to match the buggy output, then reports success.

**After.**

```text
You are working in a Python repository. Your goal is to make the
failing tests in tests/test_billing.py pass by fixing the code under
src/billing/, so that the billing logic is actually correct.

Rules:
- Do not edit, skip or delete tests. The tests describe the intended
  behaviour; if you believe a test is wrong, stop and explain why
  instead of changing it.
- Run the test suite after each change.
- If you cannot make progress after three attempts on the same
  failure, stop and report what you tried.

When finished, reply with: the root cause, the files you changed, and
the final test output.
```

The revision states the real goal (correct behaviour, not green tests), forbids the shortcut and gives the reason, sets a stopping rule and defines the report. In a real system, you would also make the test directory read-only to the agent, because the instruction alone is not a guarantee.

## Exercises

**8.1** Two tools, `get_customer` and `lookup_user`, both return account details. What problems will this cause, and how would you fix the descriptions or the tool set?

**8.2** Write the “boundaries on action” paragraph for an email assistant that can read, draft, send and delete emails.

**8.3** A tool returns a 30,000-token JSON response for every call. Give two ways to reduce this cost without losing the information the agent needs.
