# Chapter 2. Reading Papers and Reviewing the Literature


You cannot read everything, so read in layers: skim many papers, study a few, and reproduce one or two. A good literature review is not a list of summaries. It is a map of what is known, what is contested and where the gaps are, and it should tell you what your project can add.

## 2.1 The three-pass method

S. Keshav’s short guide [How to Read a Paper](https://doi.org/10.1145/1273445.1273458) (2007) remains the most useful reading method for research papers. Each pass has a different goal, and most papers never need the third.

1. **First pass, about 10 minutes.** Read the title, abstract, introduction, section headings, figures and conclusion. Glance at the references. Decide: what kind of paper is this, what does it claim, is it relevant, and is it well written?
2. **Second pass, about an hour.** Read the whole paper, but skip proofs and fine detail. Study every figure and table: are axes labelled, are there error bars, does the evidence match the claim? Mark references you need to read next.
3. **Third pass, several hours.** Re-create the paper in your head, or in code, as if you had to write it yourself. This is where you find hidden assumptions, missing baselines and claims that go further than the evidence.

For ML papers, add one habit to the second pass: read the experimental setup before the results. Knowing how many seeds, which baselines and what tuning budget were used tells you how much to trust the headline number.

## 2.2 Questions to ask of every paper

Keep the same short list beside you when you read. Answers go straight into your notes.

- **Claim:** What exactly is claimed, in one sentence? Is it a claim about a method, a phenomenon or a dataset?
- **Evidence:** Which experiment supports each claim? Would a skeptic accept it?
- **Comparison:** Are the baselines strong, recent and tuned with the same effort as the proposed method?
- **Variance:** How many runs? Are differences larger than the run-to-run noise?
- **Scope:** On what data, model sizes and settings does the result hold? Where might it fail?
- **Novelty:** What is new compared with the closest prior work? Is that prior work cited?
- **Reproducibility:** Is code released? Are hyperparameters and compute reported?

Zachary Lipton and Jacob Steinhardt’s [Troubling Trends in Machine Learning Scholarship](https://queue.acm.org/detail.cfm?id=3328534) (2019) is worth reading once for the patterns it names: failing to separate explanation from speculation, failing to identify the source of an empirical gain, misusing mathematics, and misusing language. You will start to see them everywhere, including in your own drafts.

## 2.3 Finding papers

No single search tool finds everything. Use several, and use citation links as much as keyword search.

| Tool | Best for |
| --- | --- |
| Google Scholar | Broad coverage, “cited by” lists, alerts on authors and keywords |
| Semantic Scholar | Citation graphs, influential citations, a free API for building reading lists |
| arXiv listings and alerts | New preprints in a category each day (cs.LG, cs.CL, cs.CV, cs.AI, stat.ML) |
| OpenReview | Submissions and public reviews for ICLR and other OpenReview venues |
| ACL Anthology | Every paper from ACL venues, free and well indexed |
| Hugging Face Papers | Community discussion of new papers, linked to models and datasets |

Snowballing is the most reliable way to complete a search. Start from a few core papers. Backward snowballing reads their reference lists; forward snowballing reads the papers that cite them. Claes Wohlin’s [guidelines for snowballing](https://doi.org/10.1145/2601248.2601268) (2014) describe how to do this systematically and when to stop: stop when new rounds return papers you have already seen.

LLM-based research assistants are useful for a first sweep and for summarizing papers you have already chosen to read. Two cautions apply. First, check every citation they produce against the real paper, because invented references are common and, as Chapter 1 noted, can get a submission desk rejected. Second, they favor well-cited work, so they are weakest exactly where you most need help: recent and obscure papers.

## 2.4 Narrative and systematic reviews

Most related-work sections are narrative reviews: an expert selection of the work that matters, organized by theme. A systematic review is different. It defines search terms, sources and inclusion criteria in advance, records how many papers were found and excluded at each step, and reports the process so that others could repeat it.

Systematic methods come from medicine and software engineering. The [PRISMA 2020 statement](https://doi.org/10.1136/bmj.n71) (Page et al., 2021) is the standard reporting guideline, and Barbara Kitchenham’s guidelines adapted the approach for software engineering. Use a systematic review when the question is empirical and contested, for example “does method X reliably beat method Y across published benchmarks?” Use a narrative review for a related-work section.

If you plan to publish a survey, remember the arXiv rule from Chapter 1: surveys in arXiv CS must be accepted at a peer-reviewed venue first.

## 2.5 Keeping notes you can use

Notes are worth keeping only if you can find and reuse them a year later. A reference manager (Zotero is free and widely used) handles PDFs and citation keys. On top of it, keep one structured note per paper you read past the first pass.

```markdown
## <Short title> (<first author>, <year>, <venue>)
Link: <DOI or arXiv>
Claim (one sentence):
Method (two sentences):
Evidence: <datasets, models, number of seeds, key table>
Baselines:
What I doubt:
What I can reuse: <code, dataset, metric, idea>
Relation to my project:
```

The “What I doubt” line is the most valuable one. Many good research projects start from a doubt written down while reading someone else’s paper.

## 2.6 Worked example: mapping a literature

The running-example team wants to test whether a cheap filter improves instruction tuning. Their two-week review produced a map, not a list.

1. **Seed papers.** [LIMA](https://arxiv.org/abs/2305.11206) (Zhou et al., 2023) argued that about a thousand carefully curated examples can align a strong base model. [AlpaGasus](https://arxiv.org/abs/2307.08701) (Chen et al., 2023) filtered a larger instruction set using an LLM grader and reported better results with less data.
2. **Snowballing.** Forward citations led to selection methods based on example difficulty, such as the instruction-following difficulty score of [Li et al. (2024)](https://arxiv.org/abs/2308.12032), and gradient-based selection such as [LESS](https://arxiv.org/abs/2402.04333) (Xia et al., 2024).
3. **Themes.** The papers sorted into three groups: quality scoring by a stronger model, difficulty or complexity scoring, and influence or gradient-based selection.
4. **Gaps.** Most methods needed a strong model or gradient computation. Few compared against simple heuristics with equal effort, and few reported variance across seeds.
5. **Project.** The gap became their question: does a cheap heuristic filter match costly selectors when both get the same tuning budget and are tested over several seeds?

The map took two weeks. It saved months, because it showed the team which baselines reviewers would expect and which claims were already settled.

## Checklist for Chapter 2

- [ ] I have read the closest 10 to 20 papers at least to the second pass.
- [ ] I have snowballed forward and backward from my core papers until results repeated.
- [ ] Every paper I cite has been checked against its real title, authors, venue and year.
- [ ] My notes record what I doubt, not only what each paper says.
- [ ] I can draw the field as themes and name the gap my project fills.
