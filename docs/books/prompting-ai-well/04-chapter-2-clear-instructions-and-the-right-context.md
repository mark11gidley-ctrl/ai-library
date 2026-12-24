# Chapter 2: Clear instructions and the right context


Most poor results come from prompts that leave out the goal, the audience or the definition of done. The fix is rarely clever wording; it is completeness and precision.

## 2.1 The six parts of a complete prompt

Not every prompt needs every part, but checking against this list catches most gaps.

| Part | Question it answers | Example |
| --- | --- | --- |
| Goal | Why does this output exist? | “So the support lead can decide which tickets to escalate today” |
| Context | What does the model need to know about the situation? | Product, users, prior decisions, what was already tried |
| Task | What exactly should the model do? | “Classify each ticket and draft a one-line summary” |
| Constraints | What must it avoid or stay within? | Length, facts allowed, tone, things not to change |
| Output format | What shape should the answer take? | “A JSON array” or “three short paragraphs” |
| Quality bar | How will we judge it? | “A support lead should be able to act on each summary without opening the ticket” |

The goal and the quality bar are the two parts people most often leave out, and they carry the most information. A model that knows *why* the output exists can make sensible choices you did not anticipate.

## 2.2 Say what action you want

Models distinguish sharply between kinds of request. “Can you suggest some improvements to this function?” produces suggestions. “Rewrite this function to run faster; keep its signature and behaviour unchanged” produces a rewrite. If you want the model to act, use an imperative verb that names the action: *rewrite, classify, extract, translate, list, compare, decide*.

The same applies to scope. If you want more than the minimum, ask for it: “Include error handling and type hints” or “Go beyond the basics: cover edge cases and explain trade-offs.” Current models tend to do what was asked and no more, which is usually what you want, but only if what you asked is what you meant.

## 2.3 Prefer positive instructions

Tell the model what to do rather than only what not to do. “Do not use Markdown” leaves the model guessing what you do want; “Write in plain prose paragraphs with no headings or bullet points” names the target. Negative instructions also have a known failure mode: mentioning a thing can make it more salient. Keep prohibitions for genuine hard limits and pair each with the positive alternative.

## 2.4 Explain the reason

A rule with a reason is followed more intelligently than a bare rule.

- Bare rule: “Keep answers under 50 words.”
- With reason: “Answers appear in a phone notification that shows about 50 words, so keep them under 50 and put the key fact first.”

The second version tells the model what matters (the first words are seen) and lets it handle cases the rule did not foresee, such as an answer that cannot fit: it will lead with the essential fact rather than truncate arbitrarily.

## 2.5 Give the context a colleague would need

Useful context falls into a few categories:

- **Audience:** who reads the output and what they already know.
- **Purpose:** what the output will be used for and what decision it supports.
- **Background:** facts about the product, organization or situation that the model cannot know.
- **History:** what has been tried, what failed and why.
- **Source material:** the documents, data or code the task is about, clearly separated from instructions.

Leave out context that does not change the output. Padding a prompt with company history or motivational language (“You are the world’s best...”) adds tokens and dilutes attention without improving results.

## 2.6 Structure and delimiters

When a prompt mixes instructions with material to work on, separate them clearly. The most robust method is to wrap each kind of content in labelled tags, which Anthropic’s guide recommends for Claude and which works well across vendors:

```text
<instructions>
Summarize the customer email below for the account manager.
</instructions>

<email>
{{email_text}}
</email>
```

Tags remove ambiguity about where the material starts and ends, let you refer to parts by name (“using the facts in \&lt;email>”), and make prompts easy to fill from code. Triple backticks, triple quotes or Markdown headings also work; consistency matters more than the choice.

For long material, put the material first and the instructions and question last (Chapter 7 gives the evidence). For short prompts, order matters less than clarity.

## 2.7 Invite questions when the task is ambiguous

For open-ended or high-stakes tasks, tell the model it may ask before starting: “If anything essential is missing or ambiguous, ask up to three questions before you begin. Otherwise, start.” This turns hidden guesses into visible questions. For automated pipelines where nobody can answer, instead tell the model to state its assumptions at the top of the output.

## Worked example: a vague request made precise

**Before.**

```text
Summarize this meeting transcript.

{{transcript}}
```

The model writes a chronological recap of who said what. The reader, a manager who missed the meeting, wanted decisions and action items.

**After.**

```text
<transcript>
{{transcript}}
</transcript>

The transcript above is from a 45-minute product planning meeting.
Write a summary for Dana, the engineering manager, who missed it and
needs to know what was decided and what her team must do this week.

Include, in this order:
1. Decisions made (one line each).
2. Action items as "Owner: task (due date)". If no owner or date was
   stated, write "unassigned" or "no date". Do not guess.
3. Open questions that still need a decision.

Leave out discussion that led to no decision. Keep it under 250 words.
If the transcript contains no decisions, say so in one line.
```

The revision names the reader and her purpose, defines the three things that matter, forbids invented owners and dates, sets a length, and handles the empty case.

## Checklist: before you send a prompt

- [ ] Would a capable colleague with no context understand the task?
- [ ] Is the goal stated, not just the task?
- [ ] Is the action verb clear (suggest versus do)?
- [ ] Are instructions positive, with reasons for the important ones?
- [ ] Is source material separated from instructions?
- [ ] Is the output format and length specified?
- [ ] Is the empty or edge case handled?

## Exercises

**2.1** Rewrite “Don’t be too technical and don’t make it long” as a positive, reasoned instruction for a summary aimed at a hospital board.

**2.2** Identify which of the six parts are missing from this prompt: “You are an expert marketer. Write five taglines for our app.”

**2.3** A pipeline asks a model to extract invoice totals, but some documents are receipts with no invoice number. Write one sentence that handles this case.
