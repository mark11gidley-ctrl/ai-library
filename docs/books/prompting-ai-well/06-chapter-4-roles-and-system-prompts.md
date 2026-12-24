# Chapter 4: Roles and system prompts


The system prompt is where an application sets the standing rules for every conversation: who the assistant serves, what it does, how it behaves and what it must never do. A role helps focus tone and judgment, but it does not add knowledge the model lacks.

## 4.1 What the system prompt is for

Most chat APIs accept a **system** message separate from the user’s messages. Post-training teaches models to give system instructions priority over conflicting user requests. OpenAI has described this as an **instruction hierarchy**, in which system messages outrank user messages, which outrank tool outputs, and trained models to resist lower-priority instructions that try to override higher ones ([Wallace et al., 2024](https://arxiv.org/abs/2404.13208)). Other vendors train similar behaviour.

Use the system prompt for things that hold across the whole conversation:

- The assistant’s purpose and the people it serves.
- Facts about the product or organization that every answer may need.
- Behavioural rules: tone, format, what to do when uncertain, when to refuse or escalate.
- Tool descriptions and policies for using them.

Use the user turn for the specific request and the material it concerns. Mixing the two makes prompts harder to maintain and harder to cache.

## 4.2 Roles: what they do and do not do

A one-line role such as “You are a senior tax accountant reviewing a small business’s records” does three useful things. It sets the vocabulary and register. It tells the model which considerations matter (compliance, deductions, audit risk). And it sets the depth of the answer. Anthropic’s guide notes that even a single sentence of role in the system prompt changes behaviour and tone ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)).

What a role does not do is make the model more knowledgeable. A systematic study of personas in system prompts found that adding roles such as “You are a helpful assistant” or domain expert personas did not reliably improve accuracy on factual questions, and the best persona varied unpredictably by question ([Zheng et al., 2023](https://arxiv.org/abs/2311.10054)). Superlatives (“the world’s best programmer”) add nothing measurable.

The practical rule: **a role is cheap context about perspective and audience. Pair it with the actual information and criteria the task needs.** “You are a senior editor” helps; “You are a senior editor for a children’s science magazine; readers are 9 to 12; every claim must be checkable in a standard encyclopedia” helps far more.

## 4.3 Anatomy of a production system prompt

A good production system prompt reads like a briefing document for a new team member. A reliable layout:

1. **Purpose and audience.** What the assistant is for, and who it talks to.
2. **Background.** Product facts, policies and terms the assistant needs.
3. **How to behave.** Tone, level of detail, how to handle uncertainty.
4. **Boundaries.** What it must not do, with reasons, and what to do instead (escalate, refer, decline politely).
5. **Output conventions.** Format, length, language.
6. **Tools.** When to use each, and when not to (Chapter 8).
7. **Examples.** A few short exchanges for tricky cases (Chapter 3).

Write it in prose and clear sections, not a wall of capitalized rules. Shouting (“YOU MUST ALWAYS”) was sometimes needed with older models. Current models are highly responsive to instructions, and aggressive emphasis now tends to cause over-application: a rule written in capitals gets applied in situations where it should not.

## 4.4 The system prompt is not a secret

Assume users can extract your system prompt. OWASP’s 2025 Top 10 for LLM applications added **System Prompt Leakage** (LLM07) as a new entry and advises never treating the system prompt as a secret or a security control ([OWASP summary](https://securityboulevard.com/2026/03/the-owasp-top-10-for-llm-applications-2025-explained-simply/)). Keep credentials, internal URLs and sensitive business rules out of it. Enforce permissions in code, not in instructions (Chapter 14).

## 4.5 Practical engineering notes

- **Put stable content first.** Most providers offer prompt caching, which reuses the computation for an unchanged prefix of the prompt and cuts cost and latency. Place the fixed system prompt and reference documents at the start, and variable content at the end.
- **Version your system prompts** like code, with a changelog and the evaluation results for each version (Chapters 11 and 12).
- **Watch for drift in long conversations.** Over many turns, early instructions can carry less weight. For long-running sessions, consider restating key rules in a short reminder, or summarizing the conversation and starting fresh.
- **Test conflicts deliberately.** Write evaluation cases where a user asks for something the system prompt forbids, and check the assistant handles it gracefully.

## Worked example: a support assistant

**Before.**

```text
You are a helpful customer support agent for CloudNote. Be friendly.
NEVER give refunds. ALWAYS be accurate.
```

The assistant invents features, tells a customer asking for a refund “I cannot do that” with no next step, and answers questions about competitors’ products.

**After.**

```text
You are the support assistant for CloudNote, a note-taking app for
small teams. You chat with customers on the help page. Many are
non-technical and contact us when something is not working.

<product_facts>
{{plans_and_features}}
</product_facts>

How to help:
- Answer only from <product_facts> and the help articles provided in
  each conversation. If the answer is not there, say you are not sure
  and offer to connect them with the team. Wrong answers cost customers
  time and trust, so an honest "I don't know" is better than a guess.
- Keep replies short: two to five sentences, plain language, numbered
  steps when giving instructions.

Refunds and billing: you cannot issue refunds or change plans yourself.
When a customer asks, explain that the billing team handles this and
give them the form link from <product_facts>. Be warm about it; the
customer is often frustrated.

Stay on CloudNote topics. If asked about other products, say you can
only help with CloudNote.
```

The revision states the audience, grounds answers in supplied facts, explains why guessing is harmful, turns the refund prohibition into a helpful next step, and replaces capitals with reasons.

## Exercises

**4.1** A system prompt says “You are a world-class physician.” What does this add, what does it fail to add, and what would you replace it with for a symptom-information app?

**4.2** Your system prompt contains an API key so the model can “use it if needed”. Explain the risk and the fix.

**4.3** Reorder these system prompt parts for best prompt caching: (a) today’s date, (b) a 6,000-token product manual, (c) behavioural rules, (d) the user’s name.
