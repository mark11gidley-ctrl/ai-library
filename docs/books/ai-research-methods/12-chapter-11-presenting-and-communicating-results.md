# Chapter 11. Presenting and Communicating Results


Most people who learn about your work never read the paper. They see a poster, hear a talk, read a thread or skim a blog post. Each format needs the same discipline as the paper, one main message supported by the key evidence, but delivered in far less time and with no chance for the audience to reread.

## 11.1 One message, many formats

Before making any talk or poster, write the paper’s message at three lengths.

- **One sentence:** what you found. This is your poster title and your answer to “what’s your paper about?”
- **Thirty seconds:** the problem, the finding and why it matters, for someone walking past a poster.
- **Three minutes:** the above plus the key evidence and the main limitation.

Patrick Winston’s MIT lecture *How to Speak* (2018) gives advice that applies to every format: tell the audience at the start what they will know by the end, and finish on your contributions rather than a slide that says “Questions?”.

## 11.2 Posters

At large conferences, most accepted papers are presented as posters. Visitors give each poster a few seconds before deciding whether to stop.

- **Lead with the finding.** A title such as “Cheap filters match costly selectors for instruction tuning” works better than a paper title full of method names. Mike Morrison’s widely used #betterposter template puts the main finding in large plain language at the center for this reason.
- **One figure that carries the result,** large enough to read from two meters away.
- **Minimal text.** Short labels and bullets, not paragraphs from the paper.
- **A QR code** to the paper, code and project page.
- **Practise the 30-second and three-minute versions** aloud. Most conversations at a poster are one of the two.

## 11.3 Talks

Spotlight talks are often five minutes; oral presentations are longer. Whatever the length, the structure is the same.

1. **The problem,** with a concrete example the audience can picture.
2. **Why current approaches fall short,** in one slide.
3. **The key idea,** in plain words and one diagram.
4. **The main result,** one figure, with the takeaway written as the slide title.
5. **One limitation or open question.**
6. **The contributions,** on the final slide that stays up during questions.

Use one idea per slide, put the message in the slide title, and keep text to what you would want someone to photograph. Rehearse with a timer; running over is the most common and most avoidable failure. For questions, repeat the question so everyone hears it, answer briefly, and say “I don’t know, but here is how I would find out” when that is true.

## 11.4 Writing for a wider audience

Blog posts, project pages and social media threads reach many more readers than the paper. They also carry the greatest risk of overstating results.

A study of health research found that exaggerations in academic press releases were strongly associated with exaggerations in the news coverage that followed ([Sumner et al., 2014](https://doi.org/10.1136/bmj.g7015)). The same risk applies to AI research, so the accuracy of public claims starts with the researchers. Before posting anything public:

- **Keep the scope.** If you tested six benchmarks and two model sizes, say so.
- **Show uncertainty.** “Within 0.4 points on average” is accurate; “just as good” may not be.
- **Name the main limitation** in the post itself, not only in the paper.
- **Avoid words the evidence cannot carry,** such as “understands”, “reasons”, “solves” or “human-level”, unless your study measured exactly that.

**Worked example.** The running-example team’s thread for their paper read:

```text
1/ New paper: do you need an expensive grader model to select instruction-
tuning data? On 6 benchmarks and 2 model sizes, a cheap perplexity filter came
within 0.4 points of an LLM-graded filter, at under 1% of the selection cost.

2/ Both filters beat random subsets by 2+ points. An ablation shows most of
the gain comes from deduplication.

3/ Limits: we tested 1B and 7B models and English instruction data only. The
gap widened slightly when the reference model was trained on very different
data.

4/ Paper, code, filtered data and model cards: <link>
```

Every claim in the thread appears in the paper with the same scope.

## 11.5 Project pages and artifacts

A project page that collects the paper, code, data, models, a short summary and a figure makes the work easier to find and cite. Include a BibTeX entry, the exact versions of released artifacts, and a contact. Keep the page updated with errata; correcting a public mistake promptly builds more trust than it costs.

## 11.6 Talking to journalists and non-experts

When explaining your work to non-specialists, start with the question your research answers, use one concrete example, and avoid jargon entirely. Ask to check technical quotes for accuracy. If a reporter’s framing goes beyond your results, say clearly what your study did not show; it is far easier to correct a framing before publication than after.

## Checklist for Chapter 11

- [ ] I can state my result in one sentence, 30 seconds and three minutes.
- [ ] My poster leads with the finding and one readable figure.
- [ ] My talk fits the time limit and ends on the contributions.
- [ ] Public posts keep the paper’s scope, uncertainty and main limitation.
- [ ] A project page links the paper, code, data, models and a citation.
