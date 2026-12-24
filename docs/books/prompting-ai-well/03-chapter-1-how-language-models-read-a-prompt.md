# Chapter 1: How language models read a prompt


A language model turns your prompt into tokens and predicts, one token at a time, the most fitting continuation of everything it has seen so far. Every prompting technique works by changing what “most fitting” means for that model, in that context.

## 1.1 Tokens, context and the conversation

A model never sees words. A tokenizer splits text into tokens, which are usually word pieces: “unbelievable” might become three tokens, while a common word like “the” is one. Most English prose averages around three to four characters per token, but code, numbers and non-English text often use more tokens per character.

Everything the model can use for a single response lives in its **context window**: the system prompt, the conversation so far, any documents or tool results, and the response being written. Nothing outside the window exists for the model on that call. Two practical consequences follow:

- **The model has no memory between calls unless you send it.** A chat application that “remembers” earlier turns is re-sending them every time.
- **Every token in the window competes for attention.** A long, cluttered context makes it harder for the model to find what matters, even when the window is large enough to hold it all.

Modern chat models receive a structured conversation rather than one block of text. A typical request has a **system** message (standing instructions from the application), alternating **user** and **assistant** messages, and sometimes **tool** messages that carry results back from functions the model called. The model was trained to treat these roles differently: system instructions as the operator’s standing rules, user messages as requests, and tool output as data.

## 1.2 What training does to how a model reads

A model goes through two broad stages before you use it. **Pre-training** on large amounts of text teaches it language, facts and patterns. **Post-training**, which includes instruction tuning and reinforcement learning from human or AI feedback, teaches it to follow instructions, hold a conversation, refuse harmful requests and use tools. *Large Language Models in Depth* covers both stages in detail.

For prompting, post-training matters most. It is why a modern model responds to a direct request (“Summarize this in three bullet points”) rather than continuing your text as if it were the start of a web page. It also explains several habits you will meet throughout this book:

- **Models follow instructions literally.** Ask for “suggestions” and you get suggestions, not edits. Newer models tend to do exactly what was asked and no more, so scope has to be stated.
- **Models match the style of the prompt.** A prompt written in Markdown tends to produce Markdown. A formal prompt tends to produce formal prose.
- **Models generalize from reasons.** An instruction that explains why (“the output is read aloud, so avoid symbols”) is followed more intelligently than a bare rule, because the model can apply the reason to cases the rule did not list. Anthropic’s prompting guide makes this point with a text-to-speech example ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)).
- **Models fill gaps with defaults.** Whatever the prompt leaves unstated (length, audience, tone, format), the model fills with its most typical choice. Generic output is usually the symptom of an under-specified prompt, not a weak model.

## 1.3 Sampling: why the same prompt gives different answers

At each step the model produces a probability for every possible next token. A **sampler** then picks one. Two settings control the sampler on most APIs:

| Setting | What it does | Typical use |
| --- | --- | --- |
| Temperature | Scales how peaked the distribution is. Near 0 almost always picks the top token; higher values pick less likely tokens more often. | Low for extraction, classification and code; moderate for writing and brainstorming |
| Top-p (nucleus) | Samples only from the smallest set of tokens whose probabilities add up to p | Usually left at the default; change temperature or top-p, not both |

Even at temperature 0, outputs are not always identical across calls, because of batching and floating-point effects on the provider’s servers. Some newer reasoning models also fix or ignore these settings. Design your evaluation (Chapter 11) on the assumption that outputs vary, and test each prompt on several runs.

## 1.4 Reasoning models

Since late 2024, major providers have offered models that produce an internal chain of reasoning before their visible answer. OpenAI introduced this with its o1 series in September 2024; Anthropic calls the feature extended or adaptive thinking; Google offers thinking modes in Gemini. On current models you often set an **effort** level rather than a token budget. For example, Anthropic’s documentation as of December 2026 describes an adaptive thinking mode controlled by an effort setting and marks the older fixed thinking budget as deprecated on recent models ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)).

Reasoning models change prompting in two ways. First, you rarely need to tell them to “think step by step”; they already do. Second, over-specifying *how* to reason can hurt, because it replaces the model’s own strategy with a worse one. Give them the goal, the constraints and the success criteria, and let them plan. Chapter 6 covers this in depth.

## 1.5 The mental model this book uses

The most useful way to think about a capable model is as a brilliant new colleague who has read almost everything but knows nothing about your situation. They do not know your users, your product, your quality bar, what you tried last week, or what the output is for. They will not ask unless you invite them to.

This gives a simple test, also recommended in Anthropic’s guide: **show your prompt to a capable colleague who has no context. If they would be confused or would need to ask questions, the model will be too.**

## Worked example: the missing context

**Before.**

```text
Write a product description for our new water bottle.
```

The model writes 150 words of pleasant, generic copy about staying hydrated, with invented features. Nothing in it is wrong, and almost none of it is usable.

**After.**

```text
Write a product description for the Ridgeline 750, a 750 ml insulated
steel water bottle. It goes on our online shop's product page.

Audience: day hikers aged 25 to 45 who compare specs before buying.
Facts you may use (use no others):
- Keeps drinks cold for 24 hours and hot for 12 hours
- Weighs 340 g empty
- Leak-proof lid, tested upside down for 48 hours
- Dishwasher safe
- Price: $34

Tone: confident and specific, no exclamation marks, no clichés such as
"stay hydrated on the go".
Length: 80 to 110 words, as one paragraph, followed by the five facts
as a bulleted list.
```

The revision adds the four things the colleague test would surface: what the product actually is, who reads the output and where, what facts are allowed, and what a good result looks like. The “use no others” line also prevents invented features.

## Exercises

**1.1** A teammate’s prompt is “Make this email better” followed by a draft. List four questions a capable colleague would need answered before editing it.

**1.2** You run the same classification prompt 20 times at temperature 0 and get the same label 18 times and a different label twice. Give two possible explanations and what each means for how you deploy the prompt.

**1.3** Rewrite this instruction so the model can generalize from it: “Never use tables.”
