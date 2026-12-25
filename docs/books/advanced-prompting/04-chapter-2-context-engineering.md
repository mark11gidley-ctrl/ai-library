# Chapter 2: Context engineering


Context engineering is the work of deciding which tokens a model sees on each call, in what order, and in what form. For a single chat prompt it barely matters. For an assistant with tools, retrieved documents, a user profile and a long conversation, it is the main lever on quality, cost and speed, because the context window fills up long before the task is done. The term has been popularised by vendor engineering teams ([Anthropic, 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)); the underlying idea is older and simple: context is a scarce resource, so spend it deliberately.

## 2.1 Context is a budget

Every token in the context has three costs.

1. **Attention.** Models do not use all context equally well. Accuracy drops when the relevant fact sits in the middle of a long input (PAW Ch. 7), and irrelevant material in the prompt measurably distracts models from the right answer ([Shi et al., 2023](https://arxiv.org/abs/2302.00093)). A larger window raises the ceiling on what fits; it does not make filler free.
2. **Money.** Input tokens are billed on every call. A 30,000-token system prompt sent with each of a million requests is 30 billion input tokens.
3. **Latency.** Time to first token grows with input length, which users feel directly in interactive products.

The working rule follows: every block of context must earn its place by changing the answer on some realistic share of requests. If you cannot name the requests a block helps, test removing it (Section 3.6 shows the method).

## 2.2 What goes where

Sort context by how often it changes, and lay it out from most stable to most volatile:

| Layer | Changes | Examples | Placement |
| --- | --- | --- | --- |
| Static | Per release | Role, rules, output format, examples, tool definitions | First (system prompt) |
| Per user or tenant | Per session | Profile, permissions, preferences, account facts | After static |
| Per task | Per request | Retrieved documents, attached files | After per-user, before the question |
| Per turn | Every call | Recent conversation, latest tool results, the current request | Last |

This order serves three purposes at once: it puts long material before the question, which long-context guidance recommends (PAW Ch. 7); it keeps the most recent and most specific information closest to where the model starts writing; and it makes the prompt cache-friendly (Section 2.3).

Within each layer, give each block a label and a one-line note on what it is and how to use it, for example `<account_facts source="billing system, read 2 minutes ago">`. Provenance helps the model weigh conflicting information and helps you debug.

## 2.3 Design for prompt caching

Most major vendors offer *prompt caching*: when a new request begins with exactly the same tokens as a recent one, the provider reuses the computation for that shared prefix. Cached input is processed faster and billed at a discount; the size of the discount, the minimum cacheable length and how long entries live differ by vendor and change over time, so read the current pricing page. What does not change is the design rule: **the cache only helps for a byte-identical prefix.** In practice:

- Keep the static layer first and identical across requests. A timestamp, request id or user name near the top of the system prompt defeats the cache for everything after it. Put such values in the volatile layer.
- Serialise deterministically. Sort tool definitions and JSON keys in a fixed order; a dictionary that iterates differently between processes silently breaks caching.
- Append, do not rewrite. In a conversation, add new turns at the end rather than re-summarising earlier ones on every call; summarise in occasional large steps (Section 2.5) so that the prefix stays stable between them.
- Measure the cache hit rate. Vendors report cached and uncached input tokens per response; log them. A sudden drop usually means someone added a dynamic value to the static layer.

## 2.4 Just-in-time context

There are two ways to get information into the model: preload it into the prompt, or give the model a tool to fetch it when needed. Preloading is predictable and fast for small, always-relevant material. Fetching scales to large corpora (a codebase, a document store, a database) and keeps the context focused, at the cost of extra steps and the risk that the model does not look.

A strong default for agents is a hybrid: preload a compact *map* (a file tree, a table of contents, a list of available records with one-line descriptions) and give tools to open what the map points to. The map tells the model what exists; the tools bring in only what the task needs. Coding agents that load a directory listing and search on demand, rather than whole repositories, follow this pattern.

## 2.5 Compaction

Long tasks overflow any window. Three compaction techniques, from least to most lossy:

1. **Clear stale tool results.** A 5,000-token file listing that informed a decision twenty steps ago can usually be replaced by a one-line note of what was learned from it.
2. **Summarise history.** Replace older turns with a structured summary: decisions made, facts established, open questions, user preferences. Keep the most recent turns verbatim. Chapter 5 gives a working implementation.
3. **Externalise notes.** Have the model keep a progress file or notes document outside the context window and re-read it when needed. This is how long-running agents survive context resets (Chapter 9).

Compaction prompts deserve their own test set: check that a summary preserves every decision and constraint that later turns depend on. A summary that drops “the user is allergic to peanuts” is a bug, not a style issue.

## 2.6 A context packer

When the material available exceeds the budget, something must decide what goes in. Doing this in code makes the decision explicit and testable. The packer below fills a token budget by priority, lets designated sections be truncated rather than dropped, and then restores prompt order.

```python
def est_tokens(text):
    """Rough estimate: about 4 characters per token for English prose.
    Use your vendor's token counter for real budgets."""
    return max(1, len(text) // 4)

def pack_context(sections, budget):
    """sections: list of dicts with name, text, priority (lower = more important),
    min_tokens (0 means the section may be dropped), and order (position in prompt).
    Returns the sections that fit, trimmed where allowed, in prompt order."""
    remaining = budget
    chosen = []
    for s in sorted(sections, key=lambda s: s["priority"]):
        need = est_tokens(s["text"])
        if need <= remaining:
            chosen.append((s, s["text"])); remaining -= need
        elif s["min_tokens"] and remaining >= s["min_tokens"]:
            keep_chars = (remaining - 3) * 4   # leave room for the marker
            chosen.append((s, s["text"][:keep_chars] + " [truncated]"))
            remaining = 0
        # otherwise the section is dropped
    chosen.sort(key=lambda pair: pair[0]["order"])
    report = [(s["name"], est_tokens(t)) for s, t in chosen]
    dropped = [s["name"] for s in sections if s["name"] not in dict(report)]
    return report, dropped, budget - remaining

sections = [
    {"name": "system rules",     "text": "r" * 6000,  "priority": 0, "min_tokens": 0,   "order": 0},
    {"name": "tool definitions", "text": "t" * 8000,  "priority": 0, "min_tokens": 0,   "order": 1},
    {"name": "user profile",     "text": "p" * 1200,  "priority": 3, "min_tokens": 0,   "order": 2},
    {"name": "retrieved docs",   "text": "d" * 40000, "priority": 2, "min_tokens": 2000, "order": 3},
    {"name": "old history",      "text": "h" * 30000, "priority": 4, "min_tokens": 0,   "order": 4},
    {"name": "recent turns",     "text": "n" * 6000,  "priority": 1, "min_tokens": 0,   "order": 5},
    {"name": "current request",  "text": "q" * 800,   "priority": 0, "min_tokens": 0,   "order": 6},
]
report, dropped, used = pack_context(sections, budget=12000)
for name, toks in report:
    print(f"{name:17s} {toks:6d}")
print("dropped:", dropped, "| used:", used, "of 12000")
```

Output:

```text
system rules        1500
tool definitions    2000
retrieved docs      6800
recent turns        1500
current request      200
dropped: ['user profile', 'old history'] | used: 12000 of 12000
```

The rules, tools, recent turns and request always fit; retrieved documents take what is left, truncated; the profile and old history are dropped. Two improvements matter in real systems. First, truncate retrieved material at document boundaries, lowest-ranked documents first, rather than cutting mid-text. Second, never drop silently: log what was dropped, and for history, replace it with a summary rather than nothing.

## Worked example: the assistant that knew too much

A team’s internal coding assistant pasted the 40 most recently changed files into every request, about 90,000 tokens. Answers were slow and often referred to the wrong module. Reading 50 failures showed the model confusing two similarly named services, both of which were always in context.

The team rebuilt the context in three layers: static rules and tool definitions (about 4,000 tokens, cached); a repository map with one line per directory and the files the user had open (about 3,000 tokens); and tools to search code and open files. Median input fell by roughly 90%, time to first token fell with it, and on their 120-task test set the share of answers that edited the right file rose from 71% to 86%. The failures that remained were tasks where the model did not search before answering, which they addressed with one rule: “Before changing code, open every file you will edit and read the functions you will call.”

## Exercises

**2.1** Your system prompt begins with “Today is \{\{date\}\}. You are speaking with \{\{user\_name\}\}.” followed by 12,000 tokens of rules. What is wrong from a caching point of view, and how would you fix it?

**2.2** Give one kind of information you would preload and one you would fetch just in time for a travel-booking assistant, and justify each.

**2.3** Write five checks for a test set that evaluates a conversation-summary (compaction) prompt.
