# Chapter 12: Prompt templates and libraries


Once a prompt matters to a product or a team, treat it as a versioned artifact: kept outside application code, filled by a template engine, tied to its evaluation results, and re-tested whenever the model or the prompt changes. Individuals benefit from the same habit on a smaller scale.

## 12.1 Separate prompts from code

Prompts buried in string literals across a codebase are hard to review, compare and improve. Keep each prompt in its own file (or a prompt management system) with:

- A stable name and a version number.
- The template text, with clearly named variables.
- Metadata: owner, target model, date, the evaluation set used and its latest score.
- A short changelog explaining why each version changed.

This makes prompt changes reviewable in the same way as code changes, and lets non-engineers (domain experts, writers) edit prompts without touching application logic.

## 12.2 Templating

A template engine such as Jinja2 fills variables, loops over lists of documents and handles optional sections.

```text
{# prompts/ticket_triage/v4.j2 #}
{# owner: support-platform | model: see config | eval: triage-200 = 0.94 #}
You classify support tickets for {{ company_name }}.

<categories>
{% for c in categories %}- {{ c.name }}: {{ c.definition }}
{% endfor %}</categories>

{% if recent_incident %}
There is a known incident right now: {{ recent_incident }}. Tickets
about it should be labelled "incident".
{% endif %}

<ticket>
{{ ticket_text }}
</ticket>
```

```python
from jinja2 import Environment, FileSystemLoader, StrictUndefined

env = Environment(loader=FileSystemLoader("prompts"),
                  undefined=StrictUndefined,  # fail loudly on a missing variable
                  autoescape=False)

def render(name: str, version: str, **variables) -> str:
    return env.get_template(f"{name}/{version}.j2").render(**variables)
```

Two engineering details matter:

- **Fail on missing variables.** A template that silently renders an empty `{{ ticket_text }}` produces confident nonsense. `StrictUndefined` raises an error instead.
- **Neutralize delimiters in user content.** If a user’s text contains `</ticket>`, it can break your structure. Escape or strip your delimiter tags from inserted content, or use delimiters unlikely to appear naturally. This is also a first-line defence against injection (Chapter 14).

## 12.3 Reusable components

Teams often find the same paragraphs repeated across prompts: the house tone, the formatting rules, the uncertainty policy (“say when you are not sure”), the injection notice for untrusted content. Factor these into shared snippets that templates include. When the house style changes, one edit updates every prompt, and your evaluations show which prompts it affected.

## 12.4 Model changes and migrations

A prompt tuned for one model is not guaranteed to work the same way on another, or on a newer version of the same model. Newer models often follow instructions more literally and need less emphasis, so prompts written with heavy capitals and repetition for an older model may over-apply rules on a new one. Features also change: Chapter 5 noted that assistant prefill, a common technique, is unsupported on some newer models.

When you change models:

1. Run your full evaluation suite on the new model with the unchanged prompt.
2. Read the differences, not just the score.
3. Remove workarounds that the new model no longer needs (excess emphasis, repeated rules).
4. Re-tune, re-evaluate and record the new baseline.

Pin model versions in production where your provider allows it, so that the model does not change underneath a tested prompt.

## 12.5 A personal prompt library

If you mostly use chat assistants, keep a small library of prompts that worked, in a notes app or a text file. Most assistants also support standing instructions (custom instructions, project instructions or saved styles) that apply to every conversation. Useful entries:

```text
EDIT FOR CLARITY
Edit the text below for clarity and concision. Keep my meaning, voice
and any technical terms. Show the edited version, then list the three
most important changes and why. Do not add new content.

<text>
...
</text>
```

```text
CRITIQUE MY PLAN
Here is a plan I'm considering. Act as a sceptical, experienced
reviewer. List the three biggest risks or weak assumptions, the
evidence that would show each one is a real problem, and what I could
do to reduce it. Be direct; I want problems found now rather than later.

<plan>
...
</plan>
```

```text
EXPLAIN AT MY LEVEL
Explain {{topic}} to me. I know {{what I already know}} but not
{{what I don't}}. Start with a one-paragraph overview, then go deeper.
Use one concrete example. Tell me which parts are well established and
which are debated.
```

## 12.6 Prompts that write prompts

A strong model is a good first-draft prompt writer. A meta-prompt:

```text
I need a prompt for a language model to do this task:
<task>{{description}}</task>

The output will be used by: {{audience and purpose}}.
Here are three real inputs: {{inputs}}

Write a complete prompt following good practice: state the goal and
context, separate instructions from input with tags, specify the
output format, and handle missing or ambiguous input. Then list the
assumptions you made that I should check.
```

Treat the result as a draft: run it through your evaluation set before using it. Several vendor consoles include prompt generators and improvers that work the same way.

## Exercises

**12.1** A template renders ` Summarize the following:  ` followed by nothing because a variable name was misspelled. Which engine setting prevents this?

**12.2** Design the metadata header for a prompt file used in a legal-document summarizer.

**12.3** Your team is moving to a newer model. Write a four-step migration checklist for your 15 production prompts.
