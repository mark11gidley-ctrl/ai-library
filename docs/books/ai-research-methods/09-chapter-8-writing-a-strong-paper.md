# Chapter 8. Writing a Strong Paper


A paper is an argument, not a lab notebook. It should state one main claim early, support it with the minimum evidence a skeptic needs, and make every section serve that claim. Reviewers often spend under an hour on a paper, so the title, abstract, introduction and Figure 1 decide most outcomes before the experiments are read closely.

## 8.1 Start from the story

Before writing prose, write three things on one page.

1. **The one-sentence claim.** What should a reader believe after reading the paper that they did not believe before?
2. **Three to five contributions.** Each a concrete, checkable statement.
3. **The key evidence.** For each contribution, the figure or table that proves it.

Simon Peyton Jones’s widely shared talk *How to Write a Great Research Paper* (Microsoft Research) argues for writing the paper early, even before the research is finished, because writing exposes gaps in the argument. Brett Mensh and Konrad Kording’s [Ten Simple Rules for Structuring Papers](https://doi.org/10.1371/journal.pcbi.1005619) (2017) give a compatible structure: focus the paper on one central contribution, write for a reader who is smart but not a specialist, and give every section and paragraph a context–content–conclusion shape.

A practical order of writing is: figures and tables first, then the method and experiments, then the introduction, and the abstract and title last.

## 8.2 Title and abstract

The title should say what you found or did, in words a reader would search for. “Cheap Filters Match Costly Selectors for Instruction Tuning” is better than a clever name with no content.

A strong abstract usually has five sentences, each with one job.

1. **Context:** the problem and why it matters.
2. **Gap:** what is missing or wrong in current approaches.
3. **Approach:** what you did.
4. **Results:** the main findings, with numbers.
5. **Implication:** why it matters, or what it enables.

**Worked example.** The running-example team’s first draft and final version of their abstract show the difference.

> *First draft:* Data quality is important for large language models. In this work, we explore data filtering for instruction tuning. We conduct extensive experiments with various methods and find interesting results. Our findings provide insights for the community.

> *Final:* Instruction-tuned language models benefit from training on smaller, higher-quality datasets, but the best-known selection methods require a strong grader model or gradient computation. We ask whether a cheap perplexity filter can match these costly selectors when both receive the same tuning budget. Across six benchmarks, two model sizes and five seeds per setting, the perplexity filter comes within 0.4 points of an LLM-graded filter (95% CI −0.9 to 0.1) at less than 1% of its selection cost, and both beat random subsets by more than 2 points. Most of the gain comes from deduplication, which a simple ablation isolates. Practitioners can obtain most of the benefit of data selection without a grader model.

The numbers in the final version are illustrative, but the structure is the point: every sentence carries information, and the claims are specific enough to check.

## 8.3 Introduction

The introduction is the most-read part after the abstract. A reliable structure takes about one page.

- **Paragraph 1:** the problem and why it matters, concretely.
- **Paragraph 2:** what existing approaches do and exactly where they fall short.
- **Paragraph 3:** your key idea, in plain language, and why it should work.
- **Paragraph 4:** a preview of the evidence, with the headline result.
- **Contributions list:** three to five bullets, each a concrete claim linked to a section.

Avoid vague contributions such as “we conduct extensive experiments”. Write what the experiments show.

## 8.4 Related work

Organize related work by theme, not as a list of summaries, and end each theme by stating how your work differs. Be generous and accurate: reviewers are often authors of the work you cite, and a missing or misrepresented close paper is one of the most common reasons for a low score. Place related work after the introduction if readers need it to understand your method, or before the conclusion if they do not.

## 8.5 Method

Describe the method so that a competent reader could reimplement it. Define notation once, keep it consistent, and use an algorithm box if the procedure has several steps. Explain why each design choice was made, and point to the ablation that tests it. Put long derivations and proofs in the appendix with a short sketch in the main text.

## 8.6 Experiments and results

The experiments section should read as a series of questions, each answered by one figure or table. A common structure:

1. **Setup:** datasets, models, baselines, metrics, tuning protocol, seeds and compute. Keep enough here for a reader to judge fairness; move the rest to the appendix.
2. **Main result:** the experiment that supports the central claim.
3. **Ablations:** which components matter (Chapter 5).
4. **Analysis:** when and why the method works or fails, including scaling, robustness and qualitative examples.

State results precisely. Write “improves the suite mean from 49.8 to 52.4 (95% CI of the difference 1.9 to 3.3, five seeds)” rather than “significantly improves”. Report failures and cases where baselines win; reviewers trust papers that show their limits.

## 8.7 Limitations, impact and conclusion

A limitations section is expected at the major venues and is part of the NeurIPS checklist. Name the real limits: scales not tested, settings where the method may fail, assumptions that may not hold. Honest limitations rarely hurt a paper; limitations a reviewer has to find for you often do.

Some venues require more. ICML 2026 required an impact statement in a separate section before the references, not counted toward the page limit ([call for papers](https://icml.cc/Conferences/2026/CallForPapers)). For work with well-established impacts, a short standard statement was acceptable.

The conclusion should restate the main finding in light of the evidence and name the most important open question. It should not introduce new results.

## 8.8 Figures

Figures carry more of the argument than any paragraph. Nicolas Rougier and colleagues’ [Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833) (2014) is a short, practical guide. The rules that matter most in ML papers:

- **Figure 1 tells the story.** A reader who looks only at Figure 1 and its caption should understand the problem, the idea and the main result.
- **One message per figure,** stated in the caption’s first sentence: “Perplexity filtering matches LLM grading at every data size.”
- **Show uncertainty:** error bars or shaded intervals, with the caption saying what they represent and over how many runs.
- **Make it readable in print:** axis labels and legends at roughly the size of body text, vector formats (PDF or SVG), and no reliance on color alone.
- **Use colorblind-safe palettes** and keep the same color for the same method across every figure.
- **Prefer direct labels** on lines to separate legends when there are few series.

## 8.9 Tables

- Put the comparison the reader cares about in adjacent columns.
- Report means with intervals or standard deviations, and state the number of seeds in the caption.
- Bold the best result only when the difference is meaningful, and say how you decided.
- Align numbers on the decimal point and use the same precision throughout; three significant figures is usually enough.
- Use horizontal rules sparingly (the LaTeX booktabs package) and no vertical rules.

## 8.10 The appendix and supplementary material

Use the appendix for full hyperparameters, extra results, proofs, dataset details, prompts, compute and qualitative examples. Reviewers are not required to read it, so anything necessary for the main claim must be in the main text. At NeurIPS 2026 the main text was limited to nine content pages, with references, appendices and the checklist not counted ([handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)); ICML 2026 allowed eight pages.

## 8.11 Style and process

- **Short sentences and active voice.** “We train five seeds” is clearer than “Five seeds were trained.”
- **Define every term** and acronym at first use; do not rely on shorthand from your lab.
- **One idea per paragraph,** with the point in the first sentence.
- **Precise hedging.** Say “on these six benchmarks” rather than implying a general law.
- **LLM assistance** with writing is allowed at major venues, but you are responsible for every word, and some venues require disclosure (Chapter 1). Check every claim and citation an assistant suggests.
- **Get outside readers.** Two weeks before the deadline, give the draft to someone outside the project. Ask them to state your main claim back to you; if they cannot, the paper is not finished.

## Checklist for Chapter 8

- [ ] The main claim fits in one sentence and appears in the abstract and introduction.
- [ ] Every contribution bullet points to the figure or table that supports it.
- [ ] Figure 1 and its caption tell the whole story.
- [ ] All results report uncertainty and the number of runs.
- [ ] The paper has an honest limitations section and any required impact statement.
- [ ] Someone outside the project has read the draft and summarized it correctly.
