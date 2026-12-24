# Appendix A: Pattern catalogue


| Pattern | Use it when | Core move | Chapter |
| --- | --- | --- | --- |
| Colleague test | Before sending any important prompt | Would a capable person with no context understand it? | 1 |
| Six-part prompt | Writing a new prompt | Goal, context, task, constraints, format, quality bar | 2 |
| Rule with reason | Any important constraint | State the rule and why it exists | 2 |
| Tagged sections | Mixing instructions and material | Wrap each kind of content in labelled tags | 2 |
| Invite questions | Ambiguous, high-stakes tasks | Allow up to N clarifying questions before starting | 2 |
| Few-shot examples | Format, tone or judgment is hard to describe | 3 to 5 varied, tagged examples | 3 |
| Contrastive example | Teaching a boundary or tone | Show a bad output, why it is bad, and a good one | 3 |
| Briefing-style system prompt | Building an assistant | Purpose, background, behaviour, boundaries, format, tools | 4 |
| Schema plus validation | Code consumes the output | Structured output, nullable fields, validate and retry once | 5 |
| Reasoning before answer | Multi-step problems on standard models | Reasoning in tags, then answer in tags | 6 |
| Goal, not method | Reasoning models | State goal and criteria; let the model plan | 6 |
| Prompt chain | Large or mixed tasks | Split into focused steps with checks between | 6 |
| Self-consistency | Answers you can vote on | Sample several, take the majority, flag disagreement | 6 |
| Documents first, question last | Long inputs | Material at top, instructions and question at bottom | 7 |
| Quote then answer | Questions over documents | Extract verbatim quotes, answer from them | 7 |
| Grounded RAG | Answering from a knowledge base | Answer only from sources, cite ids, say when not found | 7 |
| Tool description as documentation | Defining tools | What, when, when not, parameters, side effects | 8 |
| Agent with a stopping rule | Autonomous tasks | Goal, done condition, action boundaries, stuck rule | 8 |
| Diagnose before fixing | Debugging code | Expected, actual, full error, repro; ask for root cause | 9 |
| Describe then analyse | Images and charts | List what is visible before drawing conclusions | 10 |
| Test set and loop | Any prompt that matters | Real cases, measured score, read failures, one change at a time | 11 |
| Rubric judge | Grading free text | Specific rubric, justification first, both orders | 11 |
| Versioned template | Production prompts | Files, strict variables, metadata, changelog | 12 |
| Permission to not know | Factual tasks | Make “not stated” an explicitly correct answer | 13 |
| Neutral question | Getting honest assessments | Hide your preferred answer; ask for weaknesses first | 13 |
| Untrusted-data framing | Processing outside content | Label it as data; surface, do not follow, embedded instructions | 14 |
| Least privilege and confirmation | Agents that act | Minimal tools; human approval for consequential actions | 14 |
