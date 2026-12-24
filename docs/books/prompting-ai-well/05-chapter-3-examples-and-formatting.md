# Chapter 3: Examples and formatting


Examples are the most reliable way to show a model the format, tone and level of detail you want, but they teach everything they contain, including patterns you did not intend. Use a few, make them varied, and check what they are really teaching.

## 3.1 Zero-shot, one-shot and few-shot

A **zero-shot** prompt describes the task with no examples. A **few-shot** prompt adds worked input-output pairs. The GPT-3 paper made few-shot prompting famous by showing that a large model could pick up many tasks from a handful of examples in the prompt, with no retraining ([Brown et al., 2020](https://arxiv.org/abs/2005.14165)). Instruction-tuned models now handle most tasks zero-shot, so examples are less about teaching the task and more about pinning down details that are hard to describe: a house style, an exact output shape, a judgment threshold.

Use examples when:

- The output format is unusual or strict.
- The tone or voice is easier to show than to describe.
- The task involves a judgment call where the boundary matters (what counts as “urgent”).
- Zero-shot results are inconsistent across runs.

Anthropic’s guide recommends three to five examples for best results and suggests wrapping each in `<example>` tags ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)). More examples cost tokens and give diminishing returns; a dozen near-identical examples teach less than four varied ones.

## 3.2 What examples actually teach

Research on in-context learning shows that models learn a surprising amount from the *form* of examples. In one study, replacing the correct labels in demonstrations with random labels barely reduced accuracy on many classification tasks, while removing the format or the set of possible labels hurt much more ([Min et al., 2022](https://arxiv.org/abs/2202.12837)). The practical lesson is that examples mainly communicate the input distribution, the label space and the output format. They are a weak way to teach facts and a strong way to teach shape.

This cuts both ways. If every example summary is exactly two sentences, the model will write two sentences even when the input needs four. If every example ticket is about billing, the model may over-assign the billing label. Known biases include:

| Bias | What happens | Source |
| --- | --- | --- |
| Majority label | The model favours whichever label appears most often in the examples | [Zhao et al., 2021](https://arxiv.org/abs/2102.09690) |
| Recency | Labels near the end of the prompt are favoured | [Zhao et al., 2021](https://arxiv.org/abs/2102.09690) |
| Order sensitivity | Reordering the same examples can swing accuracy widely | [Lu et al., 2022](https://arxiv.org/abs/2104.08786) |
| Surface copying | Length, phrasing and topic of examples are copied into outputs | Common observation; see Chapter 13 |

These effects were measured mostly on older and smaller models and are weaker on current instruction-tuned models, but they have not disappeared. Treat them as things to test for, not as settled numbers.

## 3.3 Designing good examples

1. **Make them representative.** Draw them from real inputs, not idealized ones.
2. **Make them diverse.** Cover different labels, lengths and edge cases, including at least one hard or borderline case.
3. **Balance the labels.** Avoid letting one class dominate unless that reflects reality and you want that prior.
4. **Vary surface features.** Change length, topic and phrasing so the model cannot latch onto an accidental pattern.
5. **Mark them clearly as examples.** Wrap them in tags and say they illustrate the format, so the model does not treat their content as facts about the current input.
6. **Keep them out of the test set.** An example that is also an evaluation case inflates your scores (Chapter 11).

A useful variation is the **contrastive example**: a bad output with a note on why it is bad, next to a good one. This is especially effective for tone (“too salesy” versus “right”) and for judgment boundaries.

## 3.4 Controlling output format

Four techniques, in rough order of strength:

1. **Describe the format in words**, positively and precisely: “Three paragraphs of plain prose, no headings, no bullet points.”
2. **Match your prompt’s own style to the output you want.** A prompt full of Markdown headings and bullets tends to produce Markdown. If you want flowing prose, write the prompt in prose.
3. **Show the format** with an example or a template the model fills in.
4. **Use tags or a schema** for machine-readable output: “Put the final answer inside \&lt;answer> tags” or, for JSON, the structured output features covered in Chapter 5.

Small formatting choices can matter more than you expect. A 2023 study found that changes as minor as separators and spacing in a few-shot prompt changed accuracy by large margins on some open models ([Sclar et al., 2023](https://arxiv.org/abs/2310.11324)). If a prompt is fragile, test a few format variants rather than assuming the first one is fine.

## Worked example: teaching a tone with examples

**Before.**

```text
Reply to this customer review in a friendly, professional tone.

{{review}}
```

Replies are warm but long, open with “Thank you so much for your feedback!” every time, and promise refunds the company does not offer.

**After.**

```text
You write replies to public reviews of Harbour Bakery on behalf of the
owner, Priya. Replies are short (2 to 4 sentences), specific to what the
reviewer said, and never promise refunds, discounts or anything else.
If a review raises a problem, invite them to email hello@harbourbakery.example.

<examples>
<example>
<review>The sourdough was amazing but the queue took 25 minutes.</review>
<reply>Glad the sourdough hit the spot. Saturday mornings are our busiest
time; weekdays before 9 are much quieter if you'd like to skip the queue.</reply>
</example>
<example>
<review>Croissant was stale and the staff seemed annoyed when I mentioned it.</review>
<reply>I'm sorry, that isn't the visit we want anyone to have. Please email
hello@harbourbakery.example so I can hear more about what happened. Priya</reply>
</example>
<example>
<review>Best cinnamon buns in town!!</review>
<reply>That made our morning. The buns come out at 8 and 11 if you want
them warm.</reply>
</example>
</examples>

The examples show tone and length only. Write a new reply for this review:

<review>{{review}}</review>
```

The three examples cover a mixed review, a complaint and pure praise, each with a different opening. The explicit rule about refunds handles the factual constraint, which examples alone teach poorly.

## Exercises

**3.1** You have six examples for a sentiment classifier: five positive, one negative. What problem might this cause and how would you fix it?

**3.2** Your few-shot examples all have one-sentence answers, and the model now gives one-sentence answers to complex questions. Suggest two fixes.

**3.3** Write a contrastive example pair that teaches the difference between a “summary” and a “recommendation” for a weekly sales report.
