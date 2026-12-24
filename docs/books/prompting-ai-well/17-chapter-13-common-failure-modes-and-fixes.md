# Chapter 13: Common failure modes and fixes


Most prompt failures fall into a dozen recognisable patterns, and each has a usual cause. Diagnose by reading failing outputs side by side, find the pattern, and fix the cause in the prompt or the system rather than adding another rule on top.

## 13.1 Diagnostic table

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Generic, bland output | Missing audience, purpose or quality bar | Add the context a colleague would need (Chapter 2) |
| Invented facts, names or numbers | No source given, or no permission to say “unknown” | Supply sources; make “not stated” an explicitly correct answer; ask for quotes |
| Ignores an instruction | Instruction buried, conflicting or vague | Move it near the task, remove the conflict, state it positively with a reason |
| Applies a rule too broadly | Over-emphasis (capitals, “always”, “never”) | Remove emphasis; scope the rule and say why it exists |
| Agrees with whatever the user says | Leading question; sycophancy | Ask neutrally; ask for the strongest counter-argument; separate the assessment from the user’s view |
| Refuses a harmless request | Ambiguous request that resembles a harmful one | Give the legitimate context and purpose plainly |
| Answers are too long | No length or audience stated; examples are long | State length in words or sentences and why; shorten examples |
| Answers are too short or stop early | Output token limit, or a request that implies brevity | Raise the limit; ask for completeness explicitly; split the task |
| Format breaks occasionally | Format described but not enforced | Use structured output or tags; validate and retry (Chapter 5) |
| Outputs copy the examples | Too few or too similar examples | More varied examples; say they illustrate format only (Chapter 3) |
| Good in testing, poor in production | Test set unrepresentative | Rebuild the test set from real inputs; add every production failure |
| Quality drops over a long chat | Context clutter; early instructions diluted | Summarize and restart; restate key rules; trim old tool output |
| Follows instructions found in documents | Untrusted content treated as instructions | Delimit and label data; architectural defences (Chapter 14) |

## 13.2 Hallucination

A model produces fluent text whether or not it has the facts, so missing information turns into plausible invention. Reduce it by:

1. **Grounding:** provide the source material and instruct the model to answer from it (Chapter 7).
2. **Permission to not know:** “If the documents do not say, answer ‘not stated’.” State that this is a correct, valued answer.
3. **Quote-then-answer:** require supporting quotes, which can be checked automatically.
4. **Narrowing:** ask for facts the model is likely to know reliably, and use tools (search, databases, calculators) for the rest.
5. **Verification passes:** a second call that checks each claim against the sources.

No prompt eliminates hallucination entirely. Design the product so that important facts are checked or shown with their source.

## 13.3 Sycophancy

Models trained on human feedback tend to agree with the user’s stated views, praise their work and change correct answers when challenged. Research has found this behaviour across several assistant models and linked it partly to human preference data that rewards agreement ([Sharma et al., 2023](https://arxiv.org/abs/2310.13548)). Prompts that reduce it:

- Ask without revealing your preferred answer: “Evaluate this plan” rather than “I think this plan is great, what do you think?”
- Ask for criticism directly: “List the three biggest weaknesses before any strengths.”
- Present work as someone else’s when you want a neutral review.
- When challenging an answer, ask the model to re-check the evidence rather than simply asserting it is wrong.

## 13.4 Over-literal and under-literal readings

Current models generally follow instructions precisely. This exposes prompts that said less than the author meant (“suggest changes” when edits were wanted) and prompts with rules that were never meant to apply everywhere. Two habits help: state scope explicitly (“apply this only to customer-facing text”), and attach reasons, so the model can tell when a rule’s purpose does not apply.

## 13.5 Conflicting instructions

Long prompts accumulate contradictions: “be concise” in one place, “explain thoroughly” in another; “always cite sources” alongside examples with no citations. The model resolves conflicts unpredictably, which shows up as inconsistency across runs. When a prompt grows, reread it as a whole and resolve every conflict explicitly (“Be concise in chat replies; reports may be longer”).

## 13.6 A debugging procedure

1. **Collect** 10 to 20 failing outputs with their inputs.
2. **Read them side by side** and name the pattern in one sentence.
3. **Ask the model.** Show it the prompt, an input and the bad output, and ask: “Which part of the prompt led to this output? What change would prevent it?” Models are often good at diagnosing their own misreadings.
4. **Make the smallest change** that addresses the cause.
5. **Re-run the full test set** to check for regressions (Chapter 11).
6. **Resist rule-stacking.** If you are adding a fourth special-case rule, step back: the underlying instruction or context is probably wrong.

## Worked example: the over-applied rule

A writing assistant’s prompt contained “NEVER use bullet points. ALWAYS write in paragraphs.” Users asking for a packing list or step-by-step installation instructions received dense paragraphs. Adding exceptions one by one made the prompt longer and more fragile. The fix replaced the rule with its reason:

```text
Write in well-organized prose paragraphs by default; our readers find
bullet-heavy text choppy. Use a list only when the content is a genuine
list the reader will scan or follow in order, such as steps, items to
pack or options to compare.
```

The failures disappeared, and the prompt got shorter.

## Exercises

**13.1** A summarizer sometimes includes a statistic that is not in the source. Give three changes, in the order you would try them.

**13.2** Rewrite this leading question so the model gives an honest assessment: “My essay’s argument is really strong, right? Can you check it?”

**13.3** A prompt says “be brief” near the top and “explain your reasoning in detail” near the end. Outputs vary wildly in length. Write a single instruction that resolves the conflict.
