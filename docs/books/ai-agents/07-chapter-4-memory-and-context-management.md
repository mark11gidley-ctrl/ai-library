# Chapter 4: Memory and context management


An agent knows only what is in its context window at the moment it decides. Memory engineering, now usually called *context engineering*, is the discipline of putting the right information in that window at each step, and keeping the wrong information out.

## 4.1 Why more context is not enough

Context windows grew from a few thousand tokens in 2022 to a million or more for several frontier models. Long windows did not remove the problem, for three reasons:

- **Attention degrades with length.** Models retrieve facts placed in the middle of long inputs less reliably than facts at the start or end ([Liu et al., Lost in the Middle, 2023](https://arxiv.org/abs/2307.03172)). Chroma’s 2025 study of 18 models found performance falling as input grows even on simple tasks, a pattern it called *context rot* ([Chroma Research](https://research.trychroma.com/context-rot)). Treat this as a vendor research report, not peer-reviewed work, but it matches what practitioners see.
- **Agents generate context fast.** Tool results, file contents and screenshots can add tens of thousands of tokens per step. A long task exhausts any window.
- **Cost and latency scale with input.** Every step re-reads the whole context. Prompt caching softens this (Chapter 12), but only for the unchanged prefix.

## 4.2 A taxonomy of agent memory

The CoALA framework maps agent memory onto categories from cognitive science ([Sumers et al., 2023](https://arxiv.org/abs/2309.02427)):

| Memory type | What it holds | Typical implementation | Lifetime |
| --- | --- | --- | --- |
| Working | The current goal, plan, recent actions and observations | The context window itself | One step to one task |
| Episodic | Records of past episodes: what was tried and what happened | Logs, summaries, a searchable store of past trajectories | Across tasks |
| Semantic | Facts about the world and the user | Notes files, knowledge bases, vector or graph stores | Long term |
| Procedural | How to do things | System prompt, skills, tool code, and the model’s weights | Long term; changes slowly |

A useful engineering rule: **working memory is scarce and expensive; everything else is cheap storage that must earn its way into the window.**

## 4.3 Managing working memory

Anthropic’s guide to context engineering describes the main techniques in use in 2025 and 2026 ([Effective context engineering for AI agents, September 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). In order of how often you should reach for them:

1. **Keep tool outputs small at the source.** Paginate, filter and summarise inside the tool (Chapter 3). This prevents most context problems before they start.
2. **Clear stale tool results.** Once an agent has acted on a large observation, replace it with a one-line stub (“read config.yaml, 240 lines”). The agent can re-read it if needed.
3. **Just-in-time retrieval.** Keep references (file paths, URLs, query strings) in context rather than contents, and load content when needed. Coding agents navigating with `grep` and `ls` rather than loading whole repositories is the canonical example.
4. **Compaction.** When the window nears its limit, summarise the history into a structured digest (goal, decisions, current state, open problems, next step) and continue in a fresh window with that digest plus the most recent turns.
5. **Structured note-taking.** Have the agent maintain an external file of progress, decisions and to-dos that it re-reads. Notes survive compaction and even a full restart.
6. **Sub-agents.** Send a self-contained subtask to a fresh context and return only the result (Chapter 8).

The listing implements compaction and a scored long-term store. The summariser is injected, so in production it is a model call with a template asking for goal, decisions, state and next step. *Tested.*

```python
"""Context budgeting with compaction, plus a scored long-term memory (Chapter 4)."""
import math, re
from dataclasses import dataclass

def tokens(text: str) -> int:
    """Rough token count (about 4 characters per token); use the provider's counter in production."""
    return max(1, len(text) // 4)

class Context:
    """Keeps the system prompt and recent turns verbatim; folds older turns into a running summary."""
    def __init__(self, system: str, budget: int, keep_recent: int, summarise):
        self.system, self.budget, self.keep_recent, self.summarise = system, budget, keep_recent, summarise
        self.summary, self.turns = "", []

    def add(self, role: str, text: str) -> None:
        self.turns.append((role, text))
        while self.size() > self.budget and len(self.turns) > self.keep_recent:
            old = self.turns[: len(self.turns) - self.keep_recent]
            self.turns = self.turns[len(old):]
            self.summary = self.summarise(self.summary, old)

    def size(self) -> int:
        return tokens(self.system) + tokens(self.summary) + sum(tokens(t) for _, t in self.turns)

    def render(self) -> list[tuple[str, str]]:
        head = [("system", self.system)]
        if self.summary:
            head.append(("system", f"Summary of earlier work: {self.summary}"))
        return head + self.turns

@dataclass
class Memory:
    text: str
    created: float      # hours since the agent started
    importance: float   # 0..1, assigned when the memory is written

def retrieve(memories: list[Memory], query: str, now: float, k: int = 2,
             half_life_h: float = 24.0) -> list[Memory]:
    """Score = recency x importance x relevance, after Park et al. (2023), with word-overlap relevance."""
    q = set(re.findall(r"\w+", query.lower()))
    def score(m: Memory) -> float:
        words = set(re.findall(r"\w+", m.text.lower()))
        relevance = len(q & words) / math.sqrt(len(q) * len(words) or 1)
        recency = 0.5 ** ((now - m.created) / half_life_h)
        return recency * m.importance * relevance
    return sorted((m for m in memories if score(m) > 0), key=score, reverse=True)[:k]

if __name__ == "__main__":
    fake_summary = lambda prev, old: (prev + " " + "; ".join(t[:20] for _, t in old)).strip()
    ctx = Context("You are a research agent.", budget=60, keep_recent=2, summarise=fake_summary)
    for i in range(8):
        ctx.add("tool", f"Result {i}: " + "data " * 15)
    assert len(ctx.turns) == 2 and "Result 0" in ctx.summary
    mem = [Memory("User prefers metric units in reports", 1, 0.9),
           Memory("The staging database password rotated", 2, 0.6),
           Memory("User asked for a report on bridge heights", 47, 0.5)]
    top = retrieve(mem, "write the bridge report in the units the user prefers", now=48)
    assert {m.text for m in top} == {mem[0].text, mem[2].text}
    print("all checks passed")
```

The retrieval score follows the *Generative Agents* memory stream, which ranks memories by a weighted combination of recency, importance and relevance ([Park et al., 2023](https://arxiv.org/abs/2304.03442)). In production, replace word overlap with embedding similarity and let the model rate importance when a memory is written.

## 4.4 Long-term memory

Persistent memory lets an agent improve across sessions and personalise its work. The main designs:

- **Notes files.** A plain markdown file the agent reads at the start of each session and edits as it learns. Simple, auditable and editable by humans; the default choice. Project instruction files such as AGENTS.md are a shared, human-written form of this.
- **Virtual context management.** MemGPT treats the context window like RAM and external storage like disk, with the agent paging information in and out through function calls ([Packer et al., 2023](https://arxiv.org/abs/2310.08560)).
- **Retrieval stores.** Embeddings of past interactions or facts, searched per step (Chapter 5).
- **Reflection and consolidation.** Periodically have the agent distil raw episodes into higher-level lessons (“the staging API rate-limits at 10 requests per second”), as in Generative Agents and Reflexion.

## 4.5 Memory hazards

Memory creates failure modes that do not exist in stateless systems:

- **Poisoning.** Text from an untrusted source (a web page, an email) written into memory becomes a persistent instruction that reappears in later sessions. OWASP lists this as ASI06, Memory and Context Poisoning ([OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/)). Mitigate by recording provenance with every memory, never storing instructions from untrusted content, and letting users inspect and delete memories.
- **Staleness.** A memory true last month may be false now. Store dates and verify facts that matter before acting on them.
- **Privacy.** Memory accumulates personal data. Apply data minimisation, retention limits and the right to deletion as you would for any personal data store.
- **Self-reinforcing errors.** A wrong conclusion written to memory gets retrieved and reinforced. Mark inferred memories as inferred, separately from facts the user stated.

## Chapter summary

- Long windows degrade with length; context is a scarce resource to be curated each step.
- Use the working, episodic, semantic and procedural taxonomy to decide where each kind of information lives.
- Techniques in order of preference: small tool outputs, clearing stale results, just-in-time retrieval, compaction, notes, sub-agents.
- Persistent memory needs provenance, dates, user control and protection against poisoning.

## Further reading

- Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).
- Park et al., [Generative Agents: Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442).
- Packer et al., [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560).
- Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172).
