# AI Research Methods: A Practitioner’s Handbook

Dec 19, 2026 · @Mark Gidley

## Preface

This book teaches the craft of AI research: how to pick a problem worth a year of your life, test it honestly, and publish it so others can build on it. It assumes you can already train and evaluate models. It does not teach machine learning itself; that is the job of *The AI Specialist’s Handbook* and its companions on mathematics, building systems, safety and governance, and large language models.

Research skill is different from engineering skill. A strong engineer makes a system work. A strong researcher finds out *why* it works, whether it works for the reason claimed, and whether the result would survive someone else trying to break it. Most rejected papers fail on the second and third questions, not the first.

### Who this book is for

- Graduate students and early-career researchers preparing a first or second paper.
- Engineers in industry moving into research roles.
- Independent researchers who want their work to meet the bar of a top venue without a lab behind them.

### How the book is organized

The chapters follow the life of a project. Chapters 1 and 2 cover the field you are entering and how to read its literature. Chapters 3 to 7 cover the research itself: choosing a problem, stating a hypothesis, designing experiments, handling data, and making the work reproducible. Chapters 8 to 11 cover writing, peer review, ethics and communication. Chapter 12 is for researchers without large compute budgets. Chapter 13 collects templates and checklists you can copy into a project.

Each chapter ends with a short checklist. Worked examples run through the book, built around one fictional but realistic project: a small team testing whether a cheap data-filtering method improves instruction-tuned language models.

### A note on currency and sources

Venue rules change every year. Facts about conferences, preprint servers and review policies were checked against official pages in December 2026, and each one names its source. Where a rule could not be confirmed, the text says so. Before you submit anywhere, read that venue’s current call for papers; it overrides anything here.

Every citation in this book is to a real, published work. Nothing was invented, and the reference list at the end gives enough detail to find each one.

## Chapter 1. How AI Research Works

AI research moves through peer-reviewed conferences, not journals, and almost every paper appears first as a preprint. A paper’s path from idea to publication usually takes 6 to 18 months, and the review step alone takes about five months at a large conference. Knowing how that system works lets you plan a project around its deadlines instead of being surprised by them.

### 1.1 Conferences first, journals second

In most sciences, the journal article is the unit of credit. In machine learning, the unit of credit is a paper accepted at a selective conference. Conference papers are archival, peer reviewed, and cited like journal articles. Journals still matter for long, careful work and for fields that sit next to AI, such as statistics and robotics.

The venues below are the ones most researchers aim for. Deadlines move each year, so treat the timing column as a rough season, not a date.

| Venue | Focus | Usual submission season | Review model |
| --- | --- | --- | --- |
| NeurIPS | All of machine learning | May | Double-blind, OpenReview, author discussion phase |
| ICML | All of machine learning | January | Double-blind, OpenReview |
| ICLR | Representation learning, deep learning | Late September to early October | Double-blind, reviews public on OpenReview |
| CVPR, ICCV, ECCV | Computer vision | November (CVPR); March (ICCV and ECCV, alternating years) | Double-blind |
| ACL, EMNLP, NAACL, EACL | Natural language processing | Several cycles a year through ACL Rolling Review | Double-blind; reviews can move between conferences |
| AAAI, IJCAI | Broad artificial intelligence | August (AAAI); January (IJCAI) | Double-blind |
| COLM | Language modeling | Spring | Double-blind, OpenReview |
| TMLR | All of machine learning (journal) | Rolling | Double-blind; judges correctness, not novelty |
| JMLR | All of machine learning (journal) | Rolling | Long-form, slower, high bar |

Workshops at the big conferences are smaller, faster and usually non-archival. A non-archival workshop paper can still be submitted to a main conference later, which makes workshops a good place to test an early idea in public.

### 1.2 Preprints and arXiv

Most AI papers are posted to [arXiv](https://arxiv.org) before or during review. A preprint establishes priority, gets feedback early and makes the work citable. The major conferences allow it, with two limits. Your public version must not say it is under review at the venue, and you must not advertise the submission aggressively during review. NeurIPS states both rules in its [2026 Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook); ICML states them in its [2026 call for papers](https://icml.cc/Conferences/2026/CallForPapers).

One arXiv rule changed recently and catches many first-time authors. Since 31 October 2025, the arXiv computer science category accepts review (survey) articles and position papers only after they have been accepted at a peer-reviewed journal or conference ([arXiv blog](https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/embed)). Research papers with new results are not affected. If your first project is a literature survey, plan to publish it at a venue first and post it to arXiv afterwards.

First-time arXiv submitters in a category may also need an endorsement from an established author. Ask a co-author or advisor to submit if you can.

### 1.3 The review cycle, step by step

At a large conference, a submission passes through the same stages every year. NeurIPS 2026 is the worked example in the table, with dates from its [official dates page](https://neurips.cc/Conferences/2026/Dates) and [call for papers](https://neurips.cc/Conferences/2026/CallForPapers).

| Stage | What happens | NeurIPS 2026 date |
| --- | --- | --- |
| Abstract registration | Title, abstract, authors and subject areas entered on OpenReview; every author needs a profile | 4 May 2026 |
| Full paper | PDF with checklist, plus supplementary material | 6 May 2026 |
| Desk review | Format, anonymity and policy checks; violations are rejected without review | May to June |
| Reviewing | Typically three to five reviewers per paper, coordinated by an area chair | June to July |
| Reviews released | Authors see scores and comments | 22 July 2026 |
| Author, reviewer and area chair discussion | Authors reply; reviewers may revise scores | 27 July to 3 August 2026 |
| Reviewer and area chair discussion | Closed to authors; area chair writes a meta-review | 3 to 10 August 2026 |
| Decisions | Accept (poster, spotlight or oral) or reject | 24 September 2026 |
| Camera-ready | Final version with one extra content page | 6 November 2026 |
| Conference | Three sites: Sydney, Atlanta and Paris | 6 to 13 December 2026 |

The gap between submission and decision is about four and a half months. During it, you cannot submit the same work to another archival venue. Plan the next project to start the day after the deadline, not the day after the decision.

NeurIPS 2026 was the first edition held across three sites. Each accepted paper is tied to one site, and its presenting author is expected to attend that site ([NeurIPS blog](https://blog.neurips.cc/?p=1716)).

### 1.4 How reviewing changed by 2026

Submission numbers grew faster than the supply of experienced reviewers. ICLR 2026 received 19,525 valid submissions, collected 76,139 reviews from 18,054 reviewers, and accepted 27.4% of the papers that reached a decision ([ICLR retrospective](https://blog.iclr.cc/?p=1116)). Venues responded with rules every author now has to know.

- **Reciprocal reviewing.** Authors are expected to review. At ICML 2026, every paper had to nominate a qualified reciprocal reviewer, and authors with four or more submissions had to take a reviewing or organizing role ([ICML blog](https://blog.icml.cc/?p=1091)). At NeurIPS 2026, reviewer-authors who file late lose access to their own reviews, and grossly negligent ones can have their papers desk rejected ([handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)).
- **Language model policies.** Authors may use LLMs, but they are fully responsible for the content, and LLMs cannot be authors. ICLR 2026 required authors and reviewers to disclose any LLM use ([ICLR blog](https://blog.iclr.cc/?p=1046)). NeurIPS 2026 lets reviewers use only a sanctioned LLM, and only on papers where that is allowed.
- **Prompt injection is misconduct.** Hidden text meant to sway an LLM reviewer leads to desk rejection at ICML 2026 and is treated as attempted collusion at ICLR 2026.
- **Fabricated references are fatal.** ICLR 2026 desk rejected papers with confirmed hallucinated references ([retrospective](https://blog.iclr.cc/?p=1116)). Check every reference against the real paper before you submit.
- **Cascading penalties.** At ICML 2026, review abuse or thinly sliced duplicate papers by one author could lead to desk rejection of every paper by every author on the offending paper.

The review system also showed a weakness in late 2025. Midway through the ICLR 2026 discussion period, an attacker used an OpenReview API flaw to scrape the identities of authors, reviewers and area chairs for many submissions. ICLR reset scores to their pre-rebuttal state, froze discussion and reassigned area chairs ([retrospective](https://blog.iclr.cc/?p=1116)). The practical lesson is simple: write reviews and rebuttals you would be comfortable seeing published with your name on them.

### 1.5 The wider research ecosystem

The tools around papers matter almost as much as the venues.

- **OpenReview** hosts submissions, reviews and discussion for NeurIPS, ICML, ICLR, COLM, TMLR and many workshops. ICLR makes reviews public, which makes its archive one of the best places to learn how reviewers think.
- **Semantic Scholar, Google Scholar and arXiv listings** are the main discovery tools. Chapter 2 covers how to use them.
- **Hugging Face** hosts most open models, datasets and daily paper discussions. Meta shut down Papers with Code in July 2025, and its traffic now points to Hugging Face ([Codesota record](https://www.codesota.com/papers-with-code/shutdown)). Older papers that cite Papers with Code leaderboards may link to pages that no longer update.
- **Industry labs** publish a large share of top-venue papers and many technical reports outside peer review. A technical report is not peer reviewed, even when it comes from a famous lab; read it with the same care as any preprint.

### 1.6 Worked example: planning around a deadline

The running example in this book is a three-person team testing a cheap data-filtering method for instruction tuning. In February, they decide to aim for NeurIPS.

1. **Count back from the deadline.** Six weeks before 6 May, all main experiments must be finished. Two weeks before, the full draft must exist so that a colleague outside the project can read it.
2. **Pick a fallback.** If results are not ready, ICLR’s autumn deadline is the next large general venue. A workshop is a lower-stakes option for early results.
3. **Plan the review period.** Between May and July, they run the extra baselines most likely to be requested, so the rebuttal can report numbers instead of promises.
4. **Decide on a preprint.** They post to arXiv after submission, without mentioning NeurIPS, because the area moves quickly and priority matters.

### Checklist for Chapter 1

- [ ] I know the two or three venues that fit my work and their next deadlines.
- [ ] I have read the current call for papers and author guide for my target venue.
- [ ] All co-authors have OpenReview profiles.
- [ ] I know the venue’s rules on preprints, LLM use, reciprocal reviewing and dual submission.
- [ ] I have a fallback venue if the work is not ready.

## Chapter 2. Reading Papers and Reviewing the Literature

You cannot read everything, so read in layers: skim many papers, study a few, and reproduce one or two. A good literature review is not a list of summaries. It is a map of what is known, what is contested and where the gaps are, and it should tell you what your project can add.

### 2.1 The three-pass method

S. Keshav’s short guide [How to Read a Paper](https://doi.org/10.1145/1273445.1273458) (2007) remains the most useful reading method for research papers. Each pass has a different goal, and most papers never need the third.

1. **First pass, about 10 minutes.** Read the title, abstract, introduction, section headings, figures and conclusion. Glance at the references. Decide: what kind of paper is this, what does it claim, is it relevant, and is it well written?
2. **Second pass, about an hour.** Read the whole paper, but skip proofs and fine detail. Study every figure and table: are axes labelled, are there error bars, does the evidence match the claim? Mark references you need to read next.
3. **Third pass, several hours.** Re-create the paper in your head, or in code, as if you had to write it yourself. This is where you find hidden assumptions, missing baselines and claims that go further than the evidence.

For ML papers, add one habit to the second pass: read the experimental setup before the results. Knowing how many seeds, which baselines and what tuning budget were used tells you how much to trust the headline number.

### 2.2 Questions to ask of every paper

Keep the same short list beside you when you read. Answers go straight into your notes.

- **Claim:** What exactly is claimed, in one sentence? Is it a claim about a method, a phenomenon or a dataset?
- **Evidence:** Which experiment supports each claim? Would a skeptic accept it?
- **Comparison:** Are the baselines strong, recent and tuned with the same effort as the proposed method?
- **Variance:** How many runs? Are differences larger than the run-to-run noise?
- **Scope:** On what data, model sizes and settings does the result hold? Where might it fail?
- **Novelty:** What is new compared with the closest prior work? Is that prior work cited?
- **Reproducibility:** Is code released? Are hyperparameters and compute reported?

Zachary Lipton and Jacob Steinhardt’s [Troubling Trends in Machine Learning Scholarship](https://queue.acm.org/detail.cfm?id=3328534) (2019) is worth reading once for the patterns it names: failing to separate explanation from speculation, failing to identify the source of an empirical gain, misusing mathematics, and misusing language. You will start to see them everywhere, including in your own drafts.

### 2.3 Finding papers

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

### 2.4 Narrative and systematic reviews

Most related-work sections are narrative reviews: an expert selection of the work that matters, organized by theme. A systematic review is different. It defines search terms, sources and inclusion criteria in advance, records how many papers were found and excluded at each step, and reports the process so that others could repeat it.

Systematic methods come from medicine and software engineering. The [PRISMA 2020 statement](https://doi.org/10.1136/bmj.n71) (Page et al., 2021) is the standard reporting guideline, and Barbara Kitchenham’s guidelines adapted the approach for software engineering. Use a systematic review when the question is empirical and contested, for example “does method X reliably beat method Y across published benchmarks?” Use a narrative review for a related-work section.

If you plan to publish a survey, remember the arXiv rule from Chapter 1: surveys in arXiv CS must be accepted at a peer-reviewed venue first.

### 2.5 Keeping notes you can use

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

### 2.6 Worked example: mapping a literature

The running-example team wants to test whether a cheap filter improves instruction tuning. Their two-week review produced a map, not a list.

1. **Seed papers.** [LIMA](https://arxiv.org/abs/2305.11206) (Zhou et al., 2023) argued that about a thousand carefully curated examples can align a strong base model. [AlpaGasus](https://arxiv.org/abs/2307.08701) (Chen et al., 2023) filtered a larger instruction set using an LLM grader and reported better results with less data.
2. **Snowballing.** Forward citations led to selection methods based on example difficulty, such as the instruction-following difficulty score of [Li et al. (2024)](https://arxiv.org/abs/2308.12032), and gradient-based selection such as [LESS](https://arxiv.org/abs/2402.04333) (Xia et al., 2024).
3. **Themes.** The papers sorted into three groups: quality scoring by a stronger model, difficulty or complexity scoring, and influence or gradient-based selection.
4. **Gaps.** Most methods needed a strong model or gradient computation. Few compared against simple heuristics with equal effort, and few reported variance across seeds.
5. **Project.** The gap became their question: does a cheap heuristic filter match costly selectors when both get the same tuning budget and are tested over several seeds?

The map took two weeks. It saved months, because it showed the team which baselines reviewers would expect and which claims were already settled.

### Checklist for Chapter 2

- [ ] I have read the closest 10 to 20 papers at least to the second pass.
- [ ] I have snowballed forward and backward from my core papers until results repeated.
- [ ] Every paper I cite has been checked against its real title, authors, venue and year.
- [ ] My notes record what I doubt, not only what each paper says.
- [ ] I can draw the field as themes and name the gap my project fills.

## Chapter 3. Finding and Choosing Research Problems

Choosing the problem is the most important decision in a project, and the one researchers spend least time on. A well-chosen problem makes average execution publishable. A poorly chosen one wastes excellent execution. Spend days choosing, not hours.

### 3.1 What makes a problem worth working on

Richard Hamming’s 1986 talk [You and Your Research](https://www.cs.virginia.edu/~robins/YouAndYourResearch.html) asked scientists to name the important problems in their field and then asked why they were not working on them. His point was not that every project must be grand. It was that importance should be a deliberate choice, weighed against your chance of success.

Five questions help you judge a candidate problem.

1. **Importance:** If it works, who changes what they do? A result that changes practice, or settles a contested question, beats a small gain on one benchmark.
2. **Tractability:** Can you get a clear answer with the time, data and compute you have? A smaller question answered cleanly beats a large one answered vaguely.
3. **Comparative advantage:** Why you? Unusual data, skills from another field, access to a domain, or a contrarian insight all count. Large labs are better placed for problems that need only scale.
4. **Timeliness:** Is the field ready? Too early and nobody cares; too late and the obvious ideas are taken.
5. **Informativeness of failure:** If the main idea fails, will you still learn something publishable? Projects with a good negative-result fallback are much safer.

DARPA’s Heilmeier Catechism asks similar questions in plain language: what are you trying to do, how is it done today, what is new in your approach, who cares, what are the risks, and how will you know you have succeeded. Answering them in a page is a good test of a project before it starts.

### 3.2 Kinds of contribution

Not every paper proposes a new method. Reviewers value several kinds of contribution, and the right kind depends on your resources.

| Contribution | What it delivers | Fits limited compute? |
| --- | --- | --- |
| New method | A technique that beats strong baselines or enables something new | Sometimes, at small scale |
| Empirical analysis | A careful study explaining when and why something works | Yes |
| Benchmark or dataset | A new way to measure progress or a missing resource | Yes |
| Theory | A proof, bound or framework that explains behavior | Yes |
| Reproduction or negative result | Evidence that a published claim holds, fails or needs limits | Yes |
| Position paper | An argued case for a direction or change in practice | Yes |
| System or tool | Software that makes research faster or possible | Yes |

NeurIPS runs separate tracks for evaluations and datasets and for position papers ([2026 call for papers](https://neurips.cc/Conferences/2026/CallForPapers)), and TMLR publishes sound work regardless of novelty. These outlets exist because the field needs contributions other than new methods.

### 3.3 Where good problems come from

Good ideas rarely arrive from thinking hard about a topic in general. They come from contact with specific evidence.

- **Doubts written while reading.** The “What I doubt” line from Chapter 2 is a list of research questions.
- **Failures in your own experiments.** When something breaks unexpectedly, the explanation is often a paper.
- **Gaps between papers.** Two lines of work that never cite each other, or two papers with conflicting results, signal an open question.
- **Limitations sections.** Authors often name the next problem themselves.
- **Transfer from another field.** A method standard in statistics, neuroscience or control may be unknown in your corner of ML.
- **New capabilities.** Each new model generation makes some old problems easy and creates new ones, such as evaluating agents or detecting contamination.
- **Practice.** Engineers in industry hit problems that academic benchmarks miss.

John Schulman’s essay [An Opinionated Guide to ML Research](http://joschu.net/blog/opinionated-guide-ml-research.html) (2020) distinguishes goal-driven research, which aims at a capability and solves what blocks it, from idea-driven research, which starts from a technique and looks for uses. He argues that goal-driven work tends to be more distinctive, because your goal leads you to problems others are not looking at.

### 3.4 Avoiding common traps

- **The crowded problem.** If ten groups announced the same idea last month, your version needs a clear edge. Check arXiv and recent workshop programs before committing.
- **The benchmark treadmill.** A 0.3-point gain on a saturated leaderboard rarely interests reviewers, and it may be noise.
- **The scale trap.** Rich Sutton’s essay [The Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) (2019) argues that general methods that use more computation have repeatedly beaten clever hand-built ones. Be careful with ideas whose benefit may vanish as models grow, and test that risk early.
- **The unfalsifiable project.** If no possible result would count against your idea, it is not yet a research question. Chapter 4 shows how to fix this.
- **The sunk cost.** Set a kill date. If the key signal has not appeared by then, change direction.

### 3.5 A one-week problem selection process

1. **Days 1 to 2:** List 10 to 20 candidate questions from your reading notes and experiments.
2. **Day 3:** Score each from 1 to 5 on importance, tractability, comparative advantage and informativeness of failure. Drop anything scoring 2 or less on tractability.
3. **Day 4:** For the top three, write a one-page Heilmeier-style pitch and search hard for prior work. Many candidates die here, which is the point.
4. **Day 5:** Design the smallest experiment that could kill each surviving idea in under a week.
5. **Days 6 to 7:** Discuss the pitches with someone who will disagree with you. Choose one, and write down the kill date.

### 3.6 Worked example: scoring three candidates

The running-example team scored three candidates that came out of their literature map.

| Candidate | Importance | Tractability | Advantage | Failure still useful | Decision |
| --- | --- | --- | --- | --- | --- |
| A new gradient-based selector for 70B models | 4 | 1 | 1 | 2 | Drop: needs compute they lack |
| Do cheap heuristic filters match costly selectors at equal tuning budget? | 4 | 4 | 3 | 5 | Choose |
| A new instruction dataset in a low-resource language | 4 | 3 | 4 | 3 | Keep as next project |

Candidate two won because every outcome teaches something. If cheap filters match costly ones, practitioners save money. If they do not, the paper quantifies what the cost buys. The team set a kill date: if a pilot at 1B parameters showed no difference larger than seed noise in either direction by week three, they would reframe the work as a variance study.

### Checklist for Chapter 3

- [ ] I can state why the problem matters and who would act on the answer.
- [ ] I have searched for prior work specifically to prove my idea is not new.
- [ ] The project is feasible with my data, time and compute.
- [ ] A negative result would still be informative.
- [ ] I have a kill date and a smallest-possible first experiment.

## Chapter 4. Research Questions and Hypotheses

A research question becomes testable only when you can name the result that would prove you wrong. Writing hypotheses before running experiments protects you from the most common failure in empirical ML: finding a pattern after the fact and presenting it as if you had predicted it.

### 4.1 From topic to testable prediction

Each step narrows the one before it. Work down the chain on paper before writing code.

1. **Topic:** data selection for instruction tuning.
2. **Question:** Do cheap filters work as well as costly selectors?
3. **Hypothesis:** A perplexity-based filter gives instruction-tuned models within one point of an LLM-graded filter, at equal data size and tuning budget.
4. **Prediction:** On a fixed evaluation suite, the mean score difference across five seeds will be smaller than one point, with a 95% confidence interval that excludes a two-point gap.
5. **Test:** Train both, evaluate both, compute the interval.

The hypothesis names the comparison, the conditions and the size of effect that matters. The prediction names the measurement and the decision rule. Without them, any result can be read as support.

### 4.2 Kinds of hypotheses in ML

| Kind | Form | Example |
| --- | --- | --- |
| Comparative | Method A beats B on task T under conditions C | A filtered set beats the full set at equal training steps |
| Equivalence | A and B differ by less than a margin that matters | Cheap and costly filters are within one point |
| Scaling | An effect grows, shrinks or holds as size changes | The filter’s benefit shrinks as model size grows |
| Mechanistic | X causes Y through Z | The filter helps by removing near-duplicate examples |
| Existence | A behavior can occur | Models can memorize a test set seen once in pretraining |

Equivalence hypotheses deserve special attention. Showing that two methods perform the same needs a stated margin and enough runs to detect a gap of that size; “no significant difference” with three seeds proves nothing. Chapter 5 shows how to plan for this.

### 4.3 Making a hypothesis falsifiable

Karl Popper argued that a scientific claim must say what observations would refute it. In ML terms, check your hypothesis against four tests.

- **It names a measurable outcome.** “Better reasoning” is not measurable until you name the benchmark, metric and split.
- **It names a size.** “Improves accuracy” is true of a 0.01-point gain. Say what gain matters and why.
- **It names the conditions.** Model family, scale, data and budget all limit where a claim holds.
- **It could fail.** Write down the result that would count against it before you see any results.

### 4.4 Confirmatory and exploratory work

Both kinds of work are legitimate. The problem is mixing them up. Exploratory work looks for patterns and generates hypotheses. Confirmatory work tests hypotheses stated in advance, on data not used to form them.

Andrew Gelman and Eric Loken called the hidden danger the [garden of forking paths](https://www.americanscientist.org/node/3579) (2014). Even without deliberate cheating, a researcher makes many small choices after seeing data: which metric, which checkpoint, which subset, which seed. Each choice is reasonable, but together they make chance findings look real. Norbert Kerr named the related habit of presenting post-hoc hypotheses as if they were planned [HARKing](https://doi.org/10.1207/s15327957pspr0203_4), hypothesizing after the results are known (1998).

Three habits keep the two apart.

- **Write a short pre-analysis plan.** Before the main runs, record the hypotheses, metrics, baselines, number of seeds, checkpoint rule and statistical test. A dated file in your repository is enough.
- **Hold out a final test set you touch once.** Do all development on validation data.
- **Label findings honestly.** In the paper, separate “we predicted” from “we observed”. Exploratory findings are valuable when they are called exploratory.

Formal pre-registration, where a plan is reviewed before results exist, is common in psychology and medicine and rare in ML. Even an informal, dated plan makes your paper more credible and your rebuttal easier.

### 4.5 Worked example: a pre-analysis plan

The running-example team wrote this one-page plan before their main runs and committed it to their repository.

```markdown
# Pre-analysis plan, version 1 (dated before main runs)

H1 (equivalence): Perplexity filter (PPL) is within 1.0 point of LLM-graded
filter (LLMG) on the mean of the evaluation suite, at 10k examples, 1B model.
H2 (comparative): Both filters beat random 10k subsets by at least 1.0 point.
H3 (scaling, exploratory): The PPL-LLMG gap changes between 1B and 7B.

Metrics: suite mean (fixed list of tasks), per-task scores reported.
Baselines: full data; random subset (5 draws); LLMG; PPL; deduplication only.
Seeds: 5 training seeds per configuration.
Checkpoint rule: final checkpoint, no selection on test.
Tuning: same learning-rate sweep (3 values) for every method, chosen on validation.
Test: paired bootstrap 95% CI on seed-level differences (Chapter 5).
Decision: H1 supported if the CI lies inside [-1.0, +1.0].
Anything not listed here is reported as exploratory.
```

The plan cost an afternoon. When a reviewer later asked whether the 7B result had been cherry-picked, the team pointed to the dated file.

### Checklist for Chapter 4

- [ ] My hypothesis names the comparison, the conditions and the effect size that matters.
- [ ] I have written down the result that would count against it.
- [ ] I have a dated pre-analysis plan with metrics, seeds, baselines and the test.
- [ ] My test set is untouched until the final evaluation.
- [ ] The paper will label exploratory findings as exploratory.

## Chapter 5. Experiment Design

A good experiment isolates the effect you claim and shows that it is larger than the noise. Four elements do most of the work: strong baselines tuned as carefully as your method, ablations that remove one component at a time, enough random seeds to measure variance, and a statistical test planned in advance. A compute budget written down before you start keeps all four affordable.

### 5.1 Baselines

A new method is only as impressive as the strongest thing it beats. History shows that weak baselines inflate progress.

- [Melis, Dyer and Blunsom (2018)](https://arxiv.org/abs/1707.05589) found that a carefully tuned standard LSTM outperformed several more complex, newer language-model architectures.
- [Lucic et al. (2018)](https://arxiv.org/abs/1711.10337) found that, given enough hyperparameter search and random restarts, most GAN variants reached similar scores, so many reported improvements reflected tuning budget rather than method.
- [Musgrave, Belongie and Lim (2020)](https://arxiv.org/abs/2003.08505) found that, under a fair protocol, many metric-learning advances over a decade were much smaller than claimed.
- [Henderson et al. (2018)](https://arxiv.org/abs/1709.06560) showed that in deep reinforcement learning, random seeds and implementation details alone could change conclusions.

A good baseline set usually has four parts.

1. **Trivial baselines:** random, majority class, or “no intervention”. They show the task is not trivially solved.
2. **The standard method:** what practitioners actually use today.
3. **The strongest recent competitor:** the best published method that addresses the same problem, run by you under your protocol.
4. **Simple alternatives that could explain your gain:** if your method adds compute, data or parameters, compare against a baseline given the same extra resources.

Give every method the same tuning budget, measured in trials or GPU-hours. Jesse Dodge and colleagues’ [Show Your Work](https://arxiv.org/abs/1909.03004) (2019) recommends reporting expected validation performance as a function of the number of tuning trials. That curve shows whether a method wins only after much more tuning.

### 5.2 Ablations

An ablation removes or replaces one part of your method to measure its contribution. Ablations answer the reviewer’s question “which part of this actually matters?”

- **Remove one component at a time** from the full method, keeping everything else fixed.
- **Replace components with simple stand-ins,** such as a random selector in place of a learned one, to test whether the specific design matters or only its presence.
- **Check interactions.** If two components help only together, a one-at-a-time table will hide it; add the pairwise row.
- **Use the same seeds and budget** as the main runs, or the ablation table measures noise.

A typical ablation table looks like this, with every row averaged over the same seeds.

| Variant | Suite mean (±95% CI) | Change from full |
| --- | --- | --- |
| Full method | 52.4 ± 0.6 | — |
| Without deduplication step | 51.1 ± 0.7 | −1.3 |
| Perplexity from a smaller reference model | 52.0 ± 0.5 | −0.4 |
| Random selector in place of perplexity | 49.8 ± 0.9 | −2.6 |

The numbers above are illustrative only; they show the format, not real results.

### 5.3 Seeds and sources of variance

Deep learning results vary with the random seed, and the variation is often as large as the improvements papers report. [Dodge et al. (2020)](https://arxiv.org/abs/2002.06305) showed that weight initialization and data order alone changed BERT fine-tuning results substantially on small tasks. [Bouthillier et al. (2021)](https://arxiv.org/abs/2103.03098) went further: variance comes from data sampling, initialization, data order, augmentation and hyperparameter choice, and benchmarks that vary only the seed understate true variance.

Practical rules follow.

- **Run at least three seeds, and preferably five or more,** for every configuration you compare. Small evaluation sets and unstable training need more.
- **Vary what you claim robustness to.** If you claim the method works for any data sample, vary the data sample too, not only the initialization.
- **Report the spread,** as a confidence interval or standard error, and say what it measures.
- **Never report the best seed** as if it were typical.

For reinforcement learning and other high-variance settings, [Agarwal et al. (2021)](https://arxiv.org/abs/2108.13264) recommend interquartile means, stratified bootstrap confidence intervals and performance profiles over point estimates, and provide the open-source rliable library.

### 5.4 Statistical significance

Statistics answers one question: is the difference you see larger than what chance alone would produce? Two kinds of chance matter in ML. Training variance comes from seeds and data order. Evaluation sampling error comes from testing on a finite set of examples.

For accuracy on n independent test examples, the standard error of the observed accuracy p is:

```latex
\mathrm{SE}(\hat{p}) = \sqrt{\frac{\hat{p}\,(1-\hat{p})}{n}}
```

On a 500-question benchmark at 70% accuracy, the standard error is about 2 points, so a 95% interval is roughly ±4 points. A 1-point gain on that benchmark means little on its own. Evan Miller’s [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) (2024) gives a fuller treatment for language-model evaluations, including clustered standard errors when questions come in related groups and paired comparisons when two models answer the same questions.

Prefer paired comparisons. When two methods are evaluated on the same examples or the same seeds, compare per-item or per-seed differences, not two separate averages. Pairing removes shared noise and often makes a real effect visible with far fewer runs.

| Situation | Recommended approach |
| --- | --- |
| Two models, same test items | Paired bootstrap or permutation test on per-item differences; McNemar’s test for binary outcomes |
| Two methods, several seeds | Bootstrap CI on seed-level differences; report all seeds |
| Many methods across many datasets | Rank-based tests (Friedman, then a post-hoc test), as reviewed by [Demšar (2006)](https://jmlr.org/papers/v7/demsar06a.html) |
| Many comparisons at once | Correct for multiple testing (Holm or Benjamini–Hochberg) or report as exploratory |
| Claiming two methods are the same | Equivalence test with a stated margin (two one-sided tests, or a CI inside the margin) |

[Dror et al. (2018)](https://aclanthology.org/P18-1128/) survey significance testing in NLP and give a decision guide for choosing tests. Three cautions apply whatever test you use.

- **Statistical significance is not importance.** Report effect sizes with intervals, and say why the size matters.
- **Decide the test before you see results** (Chapter 4), or the test is part of the garden of forking paths.
- **Seeds are not independent of everything.** If all seeds share one data split, your interval says nothing about other splits.

A paired bootstrap on seed-level results takes a few lines of Python.

```python
import numpy as np

def paired_bootstrap_ci(a, b, n_boot=10_000, alpha=0.05, seed=0):
    """95% CI for mean(a - b); a[i] and b[i] share seed i."""
    rng = np.random.default_rng(seed)
    d = np.asarray(a) - np.asarray(b)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    means = d[idx].mean(axis=1)
    return d.mean(), np.quantile(means, [alpha / 2, 1 - alpha / 2])

# Example: suite means for 5 seeds of two filters
ppl  = [52.1, 51.8, 52.6, 52.0, 52.3]
llmg = [52.4, 52.0, 52.2, 52.5, 52.6]
print(paired_bootstrap_ci(ppl, llmg))
```

With only five seeds, a bootstrap interval is rough. When the decision is close, add seeds rather than arguing about which test to use.

### 5.5 How many runs do you need?

Plan the number of runs before you start. A simple rule: to detect a difference of size δ between paired runs whose differences have standard deviation σ, with 80% power at the 5% level, you need about this many pairs:

```latex
n \approx \left( \frac{(z_{0.975} + z_{0.8})\,\sigma}{\delta} \right)^2 \approx \left( \frac{2.8\,\sigma}{\delta} \right)^2
```

If seed-to-seed differences have σ = 0.5 points and you care about δ = 0.5 points, you need about 8 paired runs. If you care about δ = 1 point, about 2 is enough in principle, though 3 to 5 is a safer floor because σ is itself estimated from few runs. Run a small pilot to estimate σ first.

### 5.6 Compute budgeting

Write a compute budget before the main runs. It forces you to cut configurations early instead of running out of money halfway through. A training run’s cost can be estimated with the common approximation from [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361): training a dense transformer with N parameters on D tokens takes about 6ND floating-point operations.

```latex
C_{\text{train}} \approx 6\,N\,D \qquad t \approx \frac{C_{\text{train}}}{\text{peak FLOP/s} \times \text{utilization}}
```

For pretraining from scratch, [Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) found that compute-optimal training uses roughly 20 tokens per parameter. Most research projects fine-tune instead, so D is much smaller and cost is dominated by the number of runs.

A budget sheet has four steps.

1. **Cost one run** with the formula, then confirm it with a short timed pilot. Measured throughput beats theory.
2. **Count runs:** methods × seeds × hyperparameter settings × model sizes, plus ablations.
3. **Add evaluation and data-processing costs,** including API calls if a model is used as a grader.
4. **Add 50% for failures, bugs and reruns.** Every project needs it.

### 5.7 Worked example: the team’s budget

The team fine-tunes a 1B-parameter model on 10,000 examples of about 500 tokens for 3 epochs, which is 15 million tokens.

- One run costs about 6 × 10⁹ × 1.5 × 10⁷ = 9 × 10¹⁶ FLOPs. On one A100 (312 TFLOP/s peak in bf16) at 40% utilization, that is about 12 minutes. Their timed pilot took 15 minutes, which they used instead.
- Five data conditions (random, LLM-graded, perplexity, deduplication only, and the 50,000-example full set) × 5 seeds × 3 learning rates gives 75 runs. Four conditions cost 15 minutes each; the full set costs 75 minutes. Total: 60 × 0.25 + 15 × 1.25 ≈ 34 GPU-hours.
- Evaluation adds about 10 GPU-hours; LLM grading of 50,000 examples was a one-off API cost they priced separately.
- With the 50% margin, the 1B study needs about 66 GPU-hours. Repeating the key comparison at 7B for three conditions, 3 seeds and 1 learning rate adds about 30 more, since each 7B run costs roughly seven times as much.

The budget showed the study was affordable on rented GPUs and told them exactly which configurations to drop if money ran short: the 7B scaling check first, since it was exploratory in their plan.

### Checklist for Chapter 5

- [ ] My baselines include trivial, standard and strongest-recent methods, all tuned with the same budget.
- [ ] Every component of my method has an ablation run on the same seeds.
- [ ] I run enough seeds to detect the effect size I care about, estimated from a pilot.
- [ ] I report intervals, use paired comparisons where possible and correct for multiple comparisons.
- [ ] I have a written compute budget with a 50% margin and a list of what to cut first.

## Chapter 6. Datasets and Benchmarks

A benchmark result is only as trustworthy as the data behind it. Three problems undermine more ML papers than any modeling error: leakage between training and test data, contamination of test sets in the pretraining data of large models, and label errors in the benchmarks themselves. Check for all three before you believe a number, including your own.

### 6.1 What a benchmark measures

A benchmark is a proxy for a capability, not the capability itself. Inioluwa Deborah Raji and colleagues, in [AI and the Everything in the Whole Wide World Benchmark](https://arxiv.org/abs/2111.15366) (2021), argued that the field often treats narrow benchmarks as measures of general ability they were never designed to capture. Before using a benchmark, ask three questions.

- **Construct validity:** Does a higher score really mean more of the ability you care about, or could a model score well another way?
- **Headroom:** Is the benchmark saturated? When top systems are near human or ceiling performance, small gains are mostly noise and label error.
- **Fit:** Was it built for the population, language and task you study?

Benchmarks also age. [Recht et al. (2019)](https://arxiv.org/abs/1902.10811) built new test sets for CIFAR-10 and ImageNet following the original procedures and found accuracy drops of 3 to 15 points on CIFAR-10 and 11 to 14 points on ImageNet across many models, although models that did better on the original test sets still did better on the new ones. Years of reuse had tuned the field to the original test sets.

### 6.2 Leakage

Leakage happens when information that would not be available at prediction time reaches the model during training or model selection. Sayash Kapoor and Arvind Narayanan’s review [Leakage and the Reproducibility Crisis in Machine-Learning-Based Science](https://doi.org/10.1016/j.patter.2023.100804) (2023) found leakage affecting 294 papers across 17 fields and proposed a taxonomy. The common forms in ML research are listed below.

| Leakage type | Example | Prevention |
| --- | --- | --- |
| Train–test overlap | Duplicate or near-duplicate items in both splits | Deduplicate across splits before training |
| Group leakage | Images of the same patient, or code from the same repository, in both splits | Split by group, not by item |
| Temporal leakage | Training on data from after the test period | Split by time for any forecasting or “future” claim |
| Preprocessing leakage | Normalizing or selecting features using statistics from the full dataset | Fit preprocessing on training data only |
| Selection on test | Choosing checkpoints, prompts or hyperparameters by test score | Use a validation set; touch the test set once |
| Target leakage | A feature that encodes the label, such as a hospital code that reveals diagnosis | Audit features for what they reveal |

Deduplication is the cheapest defense. [Lee et al. (2022)](https://arxiv.org/abs/2107.06499) found that common language-modeling datasets contain many near-duplicates, that train–test overlap affected over 4% of the validation sets of standard datasets, and that deduplication cut verbatim memorization about tenfold while giving more honest evaluation.

### 6.3 Contamination in the era of large models

When a model is pretrained on much of the public web, its pretraining data may include your benchmark’s test set, its answers, or close paraphrases. This is contamination. It is a special case of leakage that you often cannot see, because pretraining data for many models is not public. [Sainz et al. (2023)](https://arxiv.org/abs/2310.18018) argued that contamination should be measured and reported for each benchmark and model, not assumed away.

Several detection methods exist. None is conclusive alone, so use more than one.

- **Direct search.** If training data is available, search it for exact and near-exact matches using n-gram overlap.
- **Completion probes.** Give the model the start of a test item and see whether it reproduces the rest verbatim. [Golchin and Surdeanu (2023)](https://arxiv.org/abs/2308.08493) used guided prompts that name the dataset and split.
- **Statistical tests for black-box models.** [Oren et al. (2023)](https://arxiv.org/abs/2310.17623) showed that a model which has memorized a benchmark assigns higher likelihood to its items in their canonical order than in shuffled orders, which gives a test with provable false-positive rates.
- **Membership scores.** The Min-K% Prob method of [Shi et al. (2023)](https://arxiv.org/abs/2310.16789) flags text on which a model’s least likely tokens are unusually likely, a sign it was seen in training.
- **Fresh parallel sets.** Build a new test set that mirrors the original. [Zhang et al. (2024)](https://arxiv.org/abs/2405.00332) built GSM1k to mirror the GSM8K math benchmark and found accuracy drops of up to 8 points, with several model families showing signs of overfitting to the original, while most frontier models showed little.
- **Time-based holdouts.** Use only test items created after a model’s training cutoff. [LiveCodeBench](https://arxiv.org/abs/2403.07974) (Jain et al., 2024) collects new programming problems continuously for this reason.

If you release a benchmark, help future researchers avoid contaminating it. Do not post test answers in plain text where crawlers can read them, consider keeping a private test split, and include a unique canary string in your files, as the [BIG-bench](https://arxiv.org/abs/2206.04615) authors did, so that training-data filters can find and exclude them.

### 6.4 Label errors and annotation quality

Test sets contain mistakes. [Northcutt, Athalye and Mueller (2021)](https://arxiv.org/abs/2103.14749) estimated an average of at least 3.3% label errors across ten widely used test sets, including about 6% in the ImageNet validation set, enough to change which model ranks first in some cases. Before trusting small gains:

- **Read examples.** Look at 50 to 100 random test items and the ones your model gets wrong. Many “errors” turn out to be ambiguous or mislabeled.
- **Measure annotator agreement** for any labels you create, with Cohen’s or Fleiss’ kappa or Krippendorff’s alpha, and report it.
- **Report how labels were made:** who annotated, with what instructions, at what pay, and how disagreements were resolved.

### 6.5 Building a new dataset or benchmark

New benchmarks are a valuable contribution, and NeurIPS runs a dedicated Evaluations and Datasets track for them ([2026 call for papers](https://neurips.cc/Conferences/2026/CallForPapers)). Strong dataset papers share several features.

1. **A clear purpose:** which capability it measures and why existing benchmarks fail to.
2. **Documented collection:** sources, licenses, consent, filtering and annotation, following [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) (Gebru et al., 2021).
3. **Validation of the construct:** evidence that scores track the capability, such as correlation with human judgments or expert review.
4. **Strong baselines,** including current frontier models where possible, and human performance.
5. **A plan against decay:** private test sets, periodic refreshes, or dynamic collection. [Dynabench](https://arxiv.org/abs/2104.14337) (Kiela et al., 2021) collects new adversarial examples with humans in the loop for this reason.
6. **Maintenance:** a named maintainer, a versioning scheme and a way to report errors.

For broad evaluation of language models, holistic frameworks such as [HELM](https://arxiv.org/abs/2211.09110) (Liang et al., 2022) report many metrics, including calibration, robustness and efficiency, across many scenarios rather than a single accuracy number. Borrow the idea even for small studies: one number rarely tells the whole story.

### 6.6 Worked example: auditing an evaluation suite

Before the main runs, the running-example team audited the six benchmarks in their evaluation suite.

1. **Overlap with training data.** They ran 13-gram overlap between every instruction-tuning example and every test item. Overlap was found for 41 items from one benchmark; those items were removed from training and the removal was reported.
2. **Contamination of the base model.** Its pretraining data was not public, so they ran completion probes on 200 items per benchmark and compared each original benchmark against a small set of freshly written items in the same style. One benchmark showed verbatim completions for 9% of items, so they reported it separately and did not use it for the main claim.
3. **Saturation.** One task already had base-model accuracy above 95%, so they dropped it from the suite mean.
4. **Label check.** They read 100 items per remaining benchmark and found ambiguous answers in 2 to 4% of items, which set a floor on what differences they would call meaningful.
5. **Reporting.** All four steps went into an appendix, with the scripts in the code release.

The audit took four days and removed the two weakest parts of their evaluation before a reviewer could find them.

### Checklist for Chapter 6

- [ ] I have deduplicated across splits and split by group or time where needed.
- [ ] No model, prompt or checkpoint was selected using the test set.
- [ ] I have checked my benchmarks for contamination with at least two methods and reported the results.
- [ ] I have read examples from every test set and know its approximate label-error rate.
- [ ] Any dataset I release has a datasheet, a license, a maintainer and a plan against contamination.

## Chapter 7. Reproducibility

A result that others cannot reproduce cannot be built on, and increasingly it cannot be published. Reproducibility is cheapest when designed in from the first experiment: version everything, drive every run from a saved configuration, log every result automatically, and document models and data in standard cards. Retrofitting it the week before a deadline is painful and rarely complete.

### 7.1 Why it matters and how often it fails

Edward Raff tried to reproduce 255 ML papers without using the authors’ code and succeeded for about 63.5% of them ([Raff, 2019](https://arxiv.org/abs/1909.06674)). Papers that were more readable, gave hyperparameters and answered author emails were more likely to reproduce. The NeurIPS 2019 reproducibility program, reported by [Pineau et al. (2021)](https://arxiv.org/abs/2003.12206), introduced a code submission policy, a community reproducibility challenge and the checklist that became today’s NeurIPS paper checklist.

Three terms are worth keeping apart.

- **Repeatable:** you get the same result when you rerun your own code.
- **Reproducible:** someone else gets the same result with your code and data.
- **Replicable:** someone else reaches the same conclusion with their own implementation or new data.

The last is what science ultimately needs. The first two are what you control directly.

### 7.2 Code

Venues now expect code. The [NeurIPS 2026 Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook) asks that supplementary code include training and evaluation code and dependency specifications, be self-contained and executable or explain why not, and be anonymized at submission. Accepted papers should provide public links.

A layout that works for most projects:

```text
project/
  README.md            # what, how to install, how to reproduce each table
  pyproject.toml       # pinned dependencies (or environment.yml / uv.lock)
  configs/             # one file per experiment; nothing hard-coded
  src/                 # library code: data, models, training, evaluation
  scripts/             # entry points: train.py, evaluate.py, make_tables.py
  analysis/            # notebooks and scripts that build figures from logs
  results/             # raw per-seed outputs (or a link to where they live)
  docs/                # model card, datasheet, pre-analysis plan
  LICENSE
```

The README should map every table and figure in the paper to the exact command that produces it. The ML Code Completeness Checklist, published by Papers with Code in its [releasing-research-code](https://github.com/paperswithcode/releasing-research-code) repository, lists five items worth meeting: dependency specification, training code, evaluation code, pretrained models, and a README with a results table and the commands that produce it.

### 7.3 Configurations and experiment tracking

Every run should be fully described by a configuration file plus a code version. If you cannot rerun a number from last month exactly, it is not yet a result.

- **Drive runs from configs,** never from edited code. Tools such as Hydra or plain YAML files work well.
- **Record the git commit** with every run, and refuse to launch from a dirty working tree for final runs.
- **Log automatically:** configuration, commit, seed, hardware, wall time, all metrics and the path to every checkpoint. Weights & Biases, MLflow, or a simple JSON-lines file all work.
- **Version data:** store a hash or version of each dataset with the run. DVC or dataset versions on Hugging Face help.
- **Pin environments:** lock files for Python packages, plus CUDA and driver versions; a container image for anything complex.

A minimal configuration for one run of the running example:

```yaml
experiment: filter_comparison_v1
model: base-1b              # exact checkpoint name and revision
data:
  pool: instruct-pool-50k@v3   # dataset version
  filter: perplexity
  n_examples: 10000
  dedup: true
train:
  epochs: 3
  lr: 2.0e-5
  batch_size: 64
  seed: 3
eval:
  suite: core6-v2
  checkpoint: final
```

### 7.4 Determinism and its limits

Bit-identical reruns on GPUs are often impossible. Some GPU kernels are non-deterministic, and results can change with hardware, library versions and batch layout. Do what is reasonable and report the rest.

- Set seeds for Python, NumPy and your framework, and record them.
- In PyTorch, deterministic algorithms can be requested with `torch.use_deterministic_algorithms(True)`, at some cost in speed.
- Keep data order fixed per seed.
- Accept that small run-to-run differences remain, and handle them statistically with multiple seeds (Chapter 5).

For language-model evaluation, small choices change scores: prompt format, few-shot examples, answer extraction, tokenization and generation settings. [Biderman et al. (2024)](https://arxiv.org/abs/2405.14782), drawing on experience maintaining the open-source lm-evaluation-harness, recommend sharing exact prompts and evaluation code, reporting all settings, and comparing models only under identical evaluation setups.

### 7.5 Model cards and datasheets

Model cards and datasheets are short, standard documents that tell others what an artifact is for, how it was made and where it fails.

- **Model cards**, proposed by [Mitchell et al. (2019)](https://arxiv.org/abs/1810.03993), describe a trained model: intended use, training data, evaluation results broken down by relevant groups, limitations and ethical considerations. Hugging Face uses this format for model repositories.
- **Datasheets for datasets**, proposed by [Gebru et al. (2021)](https://arxiv.org/abs/1803.09010), answer questions about a dataset’s motivation, composition, collection process, preprocessing, uses, distribution and maintenance.

A condensed model card for a research release:

```markdown
# Model card: <name> (<version>)
Developed by / contact:
Base model and license:
Intended use: research on <topic>; not intended for <out-of-scope uses>
Training data: <datasets with versions and licenses>; filtering: <method>
Training procedure: <config link>, <compute: GPU type x hours>
Evaluation: <suite, metrics, seeds, CIs>; per-subgroup results if relevant
Known limitations and failure modes:
Risks and mitigations:
Citation:
```

### 7.6 Reporting compute

Report the compute behind your results: GPU or accelerator type, number, hours per run, and total hours including failed and preliminary runs where you can. The NeurIPS checklist asks for this explicitly. Compute reporting lets readers judge whether they can reproduce the work and puts efficiency claims in context. Emma Strubell and colleagues’ [Energy and Policy Considerations for Deep Learning in NLP](https://arxiv.org/abs/1906.02243) (2019) helped make energy and cost a standard part of reporting.

### 7.7 Worked example: a reproducibility pass

Two weeks before submission, the running-example team spent two days on a reproducibility pass.

1. **A clean-machine test.** A team member who had not written the training code cloned the repository onto a fresh cloud machine and reproduced one row of the main table from the README alone. It failed twice: a missing dependency and a hard-coded path. Both were fixed.
2. **Table scripts.** Every table was regenerated from raw logs by `make_tables.py`. One number in the draft did not match; it had been copied by hand from an older run.
3. **Cards.** They wrote a model card for the released checkpoints and a datasheet for the filtered dataset.
4. **Anonymization.** They removed names from code comments, git history and file paths, and uploaded an anonymized copy as supplementary material.

The mismatched number would have been an embarrassing erratum after publication. The pass found it for the cost of two days.

### Checklist for Chapter 7

- [ ] Every result can be regenerated from a config file, a commit and a seed.
- [ ] The README maps each table and figure to a command.
- [ ] Dependencies are pinned and a clean-machine test has passed.
- [ ] Evaluation prompts, settings and code are released exactly as used.
- [ ] Released models and datasets have model cards and datasheets, and compute is reported.

## Chapter 8. Writing a Strong Paper

A paper is an argument, not a lab notebook. It should state one main claim early, support it with the minimum evidence a skeptic needs, and make every section serve that claim. Reviewers often spend under an hour on a paper, so the title, abstract, introduction and Figure 1 decide most outcomes before the experiments are read closely.

### 8.1 Start from the story

Before writing prose, write three things on one page.

1. **The one-sentence claim.** What should a reader believe after reading the paper that they did not believe before?
2. **Three to five contributions.** Each a concrete, checkable statement.
3. **The key evidence.** For each contribution, the figure or table that proves it.

Simon Peyton Jones’s widely shared talk *How to Write a Great Research Paper* (Microsoft Research) argues for writing the paper early, even before the research is finished, because writing exposes gaps in the argument. Brett Mensh and Konrad Kording’s [Ten Simple Rules for Structuring Papers](https://doi.org/10.1371/journal.pcbi.1005619) (2017) give a compatible structure: focus the paper on one central contribution, write for a reader who is smart but not a specialist, and give every section and paragraph a context–content–conclusion shape.

A practical order of writing is: figures and tables first, then the method and experiments, then the introduction, and the abstract and title last.

### 8.2 Title and abstract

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

### 8.3 Introduction

The introduction is the most-read part after the abstract. A reliable structure takes about one page.

- **Paragraph 1:** the problem and why it matters, concretely.
- **Paragraph 2:** what existing approaches do and exactly where they fall short.
- **Paragraph 3:** your key idea, in plain language, and why it should work.
- **Paragraph 4:** a preview of the evidence, with the headline result.
- **Contributions list:** three to five bullets, each a concrete claim linked to a section.

Avoid vague contributions such as “we conduct extensive experiments”. Write what the experiments show.

### 8.4 Related work

Organize related work by theme, not as a list of summaries, and end each theme by stating how your work differs. Be generous and accurate: reviewers are often authors of the work you cite, and a missing or misrepresented close paper is one of the most common reasons for a low score. Place related work after the introduction if readers need it to understand your method, or before the conclusion if they do not.

### 8.5 Method

Describe the method so that a competent reader could reimplement it. Define notation once, keep it consistent, and use an algorithm box if the procedure has several steps. Explain why each design choice was made, and point to the ablation that tests it. Put long derivations and proofs in the appendix with a short sketch in the main text.

### 8.6 Experiments and results

The experiments section should read as a series of questions, each answered by one figure or table. A common structure:

1. **Setup:** datasets, models, baselines, metrics, tuning protocol, seeds and compute. Keep enough here for a reader to judge fairness; move the rest to the appendix.
2. **Main result:** the experiment that supports the central claim.
3. **Ablations:** which components matter (Chapter 5).
4. **Analysis:** when and why the method works or fails, including scaling, robustness and qualitative examples.

State results precisely. Write “improves the suite mean from 49.8 to 52.4 (95% CI of the difference 1.9 to 3.3, five seeds)” rather than “significantly improves”. Report failures and cases where baselines win; reviewers trust papers that show their limits.

### 8.7 Limitations, impact and conclusion

A limitations section is expected at the major venues and is part of the NeurIPS checklist. Name the real limits: scales not tested, settings where the method may fail, assumptions that may not hold. Honest limitations rarely hurt a paper; limitations a reviewer has to find for you often do.

Some venues require more. ICML 2026 required an impact statement in a separate section before the references, not counted toward the page limit ([call for papers](https://icml.cc/Conferences/2026/CallForPapers)). For work with well-established impacts, a short standard statement was acceptable.

The conclusion should restate the main finding in light of the evidence and name the most important open question. It should not introduce new results.

### 8.8 Figures

Figures carry more of the argument than any paragraph. Nicolas Rougier and colleagues’ [Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833) (2014) is a short, practical guide. The rules that matter most in ML papers:

- **Figure 1 tells the story.** A reader who looks only at Figure 1 and its caption should understand the problem, the idea and the main result.
- **One message per figure,** stated in the caption’s first sentence: “Perplexity filtering matches LLM grading at every data size.”
- **Show uncertainty:** error bars or shaded intervals, with the caption saying what they represent and over how many runs.
- **Make it readable in print:** axis labels and legends at roughly the size of body text, vector formats (PDF or SVG), and no reliance on color alone.
- **Use colorblind-safe palettes** and keep the same color for the same method across every figure.
- **Prefer direct labels** on lines to separate legends when there are few series.

### 8.9 Tables

- Put the comparison the reader cares about in adjacent columns.
- Report means with intervals or standard deviations, and state the number of seeds in the caption.
- Bold the best result only when the difference is meaningful, and say how you decided.
- Align numbers on the decimal point and use the same precision throughout; three significant figures is usually enough.
- Use horizontal rules sparingly (the LaTeX booktabs package) and no vertical rules.

### 8.10 The appendix and supplementary material

Use the appendix for full hyperparameters, extra results, proofs, dataset details, prompts, compute and qualitative examples. Reviewers are not required to read it, so anything necessary for the main claim must be in the main text. At NeurIPS 2026 the main text was limited to nine content pages, with references, appendices and the checklist not counted ([handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)); ICML 2026 allowed eight pages.

### 8.11 Style and process

- **Short sentences and active voice.** “We train five seeds” is clearer than “Five seeds were trained.”
- **Define every term** and acronym at first use; do not rely on shorthand from your lab.
- **One idea per paragraph,** with the point in the first sentence.
- **Precise hedging.** Say “on these six benchmarks” rather than implying a general law.
- **LLM assistance** with writing is allowed at major venues, but you are responsible for every word, and some venues require disclosure (Chapter 1). Check every claim and citation an assistant suggests.
- **Get outside readers.** Two weeks before the deadline, give the draft to someone outside the project. Ask them to state your main claim back to you; if they cannot, the paper is not finished.

### Checklist for Chapter 8

- [ ] The main claim fits in one sentence and appears in the abstract and introduction.
- [ ] Every contribution bullet points to the figure or table that supports it.
- [ ] Figure 1 and its caption tell the whole story.
- [ ] All results report uncertainty and the number of runs.
- [ ] The paper has an honest limitations section and any required impact statement.
- [ ] Someone outside the project has read the draft and summarized it correctly.

## Chapter 9. Submitting, Rebuttals and Reviewing

Peer review at large AI conferences is useful but noisy. When NeurIPS 2021 sent 10% of its submissions to two independent committees, the committees disagreed on 23% of papers, and about half of the accepted list would have changed if review were rerun ([Beygelzimer et al., 2023](https://arxiv.org/abs/2306.03262)). The 2014 experiment found the same pattern ([Cortes and Lawrence, 2021](https://arxiv.org/abs/2109.09774)). Your job is to give the process the best chance of reaching the right decision: submit a clean paper, respond to reviews with evidence, and review others the way you want to be reviewed.

### 9.1 Before you press submit

Most desk rejections are avoidable. Run through this list a day before the deadline, not an hour before.

- **Format:** the current year’s style file, unmodified margins and fonts, within the page limit. NeurIPS 2026 warned that style or page-limit violations may be desk rejected.
- **Anonymity:** no names, affiliations or acknowledgments; self-citations in the third person; no identifying links, file paths or repository names in code. NeurIPS desk rejects anonymity violations.
- **Checklist and required statements:** the NeurIPS paper checklist, an ICML impact statement, or the equivalent at your venue.
- **References:** every citation checked against the real paper. Fabricated references led to desk rejections at ICLR 2026.
- **No hidden text** of any kind. Prompt injections aimed at LLM reviewers are treated as misconduct.
- **Dual submission:** the same work is not under review at another archival venue.
- **Supplementary material:** anonymized, within size limits (100 MB at NeurIPS 2026), and runnable.
- **Authors and conflicts:** all authors have complete OpenReview profiles with accurate conflicts of interest.
- **Reviewing commitments:** the reciprocal reviewer your venue requires is registered and will deliver on time.

### 9.2 Reading your reviews

Reviews arrive with scores and comments. Read them once, then wait a day before replying. Then sort every point into one of four groups.

| Type of point | Example | Best response |
| --- | --- | --- |
| Misunderstanding | “The method requires labeled data” when it does not | Clarify politely, quote the relevant section, and fix the text for the camera-ready |
| Request for evidence you can supply | “Compare with method X” | Run it and report the numbers |
| Valid limitation you cannot fix now | “Only tested up to 7B parameters” | Acknowledge it, explain the constraint, add it to the limitations |
| Disagreement on importance or taste | “The contribution is incremental” | Restate the contribution with evidence; do not argue |

Find the one or two concerns that drive each reviewer’s score. Most rebuttals succeed or fail on those, not on the minor points.

### 9.3 Writing the rebuttal

Rebuttal formats are tight, and the rules matter. At NeurIPS 2026, each response to a review was limited to 10,000 characters of plain text or supported Markdown, with no file uploads, no links except an anonymized code link sent to the area chair when reviewers had asked for code, and no revised paper during the response period ([handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)). Check your venue’s rules every year; they change.

Good rebuttals share a pattern.

1. **Open with thanks and a short summary** of the main changes and new results, so the area chair can see them at a glance.
2. **Answer the score-driving concerns first,** with new numbers where possible.
3. **Quote each point briefly, then answer it directly.** Start with the answer, not with background.
4. **Be specific about changes:** “We will add this table to Section 5 and the limitation to Section 7.”
5. **Stay courteous,** even when a reviewer is wrong. The area chair reads everything, and tone affects how your evidence is received.
6. **Never promise what you cannot deliver,** and never add claims that the new evidence does not support.

A rebuttal reply template:

```markdown
We thank the reviewer for the careful reading. In summary, we have (1) added
<new experiment> showing <result>, and (2) clarified <misunderstood point>.

**W1: "<short quote of concern>"**
<Direct answer in one sentence.> <Evidence: numbers, table, or section reference.>
We will add <change> to Section <n>.

**W2: "<short quote>"**
...

We hope these results address the reviewer's main concerns about <topic>,
and would be glad to answer further questions during the discussion.
```

**Worked example.** One reviewer of the running-example paper wrote: “The perplexity filter may only work because the reference model was trained on similar data to the evaluation benchmarks.” The team had anticipated this during the review period and replied:

> **W1: “The perplexity filter may only work because the reference model was trained on similar data to the benchmarks.”** We tested this directly. Using a reference model trained only on a code corpus that excludes all six benchmark domains, the perplexity filter still comes within 0.6 points of the LLM-graded filter (95% CI −1.1 to −0.1, five seeds; new table below). The gap widens slightly, which we will report and discuss as a limitation in Section 7.

The reply opens with the answer, gives the new number with its interval, concedes the small effect honestly and states the change to the paper.

### 9.4 After the decision

- **If accepted:** address every promise from the rebuttal in the camera-ready, de-anonymize, add acknowledgments and release code and models.
- **If rejected:** read the meta-review for the decisive concerns. Fix them, not only the wording, before resubmitting. Given how noisy review is, rejection of a sound paper is common; it is not a verdict on the work’s value.
- **Resubmission:** most venues treat a resubmission as a new paper with new reviewers, but you may meet the same reviewers again. A paper that ignores last cycle’s well-founded criticisms makes a poor second impression.
- **Consider the venue:** a paper rejected twice for “limited novelty” may be a good fit for TMLR, which judges whether claims are supported rather than how novel they are.

### 9.5 Reviewing others’ work

Reviewing is part of the job and, with reciprocal reviewing, often a condition of submitting. It is also the fastest way to learn what makes a paper convincing. A good review helps the area chair decide and helps the authors improve the work, whatever the decision.

A review structure used, with small variations, by most venues:

```markdown
Summary: <2-4 sentences in your own words: the problem, method and claims.>

Strengths:
- <specific, with reasons>

Weaknesses:
- <specific; say whether each is major or minor and why>

Questions for the authors:
- <answers that could change your score>

Limitations and ethics: <adequately addressed? anything missing?>

Overall assessment: <score> - <one paragraph explaining how strengths and
weaknesses lead to the score, and what would change it>
Confidence: <score> - <your expertise in this area>
```

Principles that make reviews useful:

- **Summarize fairly first.** If the authors would not recognize your summary, you may have misread the paper.
- **Judge the claims the paper makes,** not the paper you would have written.
- **Be specific.** “Missing baselines” is unhelpful; “no comparison to method X, which addresses the same setting” is actionable.
- **Separate fatal flaws from fixable ones,** and say which questions could change your score.
- **Do not demand experiments at a scale the problem does not need,** and do not penalize a paper for not citing work that appeared after the deadline.
- **Be kind in tone.** Many authors are students. Critique the work, not the people.
- **Engage in the discussion.** Read the rebuttal, reply, and update your score if your concerns were answered.

### 9.6 Reviewer ethics and confidentiality

A submitted paper is confidential. You must not share it, use its ideas before publication, or upload it to tools that may retain it. ICLR 2026 allowed reviewers to use LLMs to improve the grammar and clarity of a review, with disclosure, but warned that generating a review with an LLM breaches the duty to protect confidentiality and makes the reviewer responsible for any errors ([ICLR blog](https://blog.iclr.cc/?p=1046)). NeurIPS 2026 allowed reviewers to use only a sanctioned LLM, and only on papers where its use was specifically allowed. Reviewers who breached confidentiality risked desk rejection of their own submissions.

Declare conflicts of interest honestly. If you recognize the authors and have a conflict, tell the area chair. If you discover misconduct, such as plagiarism or fabricated results, report it confidentially to the area chair rather than in the review.

### Checklist for Chapter 9

- [ ] The submission passes format, anonymity, checklist and reference checks a day early.
- [ ] I have run the extra experiments reviewers are most likely to request.
- [ ] My rebuttal answers the score-driving concerns first, with evidence, within the venue’s limits.
- [ ] Every rebuttal promise is tracked for the camera-ready.
- [ ] My reviews summarize fairly, separate major from minor issues and respect confidentiality.

## Chapter 10. Research Ethics and Responsible Disclosure

Research ethics in AI covers three areas: integrity in how you do and report research, care for the people your research touches, and responsibility for what your results enable. Venues now enforce all three. Ethics reviewers can flag papers, codes of ethics are grounds for rejection, and misconduct can cost every co-author their submissions.

### 10.1 Research integrity

The classic forms of misconduct are fabrication, falsification and plagiarism. In ML they take familiar forms.

- **Fabrication:** reporting runs that never happened, or invented citations. ICLR 2026 desk rejected papers with confirmed hallucinated references ([retrospective](https://blog.iclr.cc/?p=1116)).
- **Falsification:** selecting the best seed, tuning on the test set, dropping datasets where the method loses without saying so, or editing figures to hide inconvenient results.
- **Plagiarism:** copying text, figures or ideas without credit, including from papers you reviewed and text generated by an LLM from someone else’s work.
- **Review manipulation:** collusion rings, hidden prompt injections and thinly sliced duplicate submissions. ICML 2026 warned that these could lead to desk rejection of all papers by any author of an offending paper ([ICML blog](https://blog.icml.cc/?p=1091)).

Most integrity failures are not deliberate fraud. They are the accumulated small choices described in Chapter 4. The defenses are the same: plans written in advance, automated logging and honest reporting of everything you ran.

### 10.2 Authorship and credit

Agree on authorship early and revisit it when roles change. A common standard is that every author made a substantial contribution, helped write or revise the paper, approved the final version and can answer for its content. Many venues now ask for contribution statements, and the CRediT taxonomy gives standard role names such as conceptualization, software, investigation and writing.

Language models cannot be authors at ICML, NeurIPS or ICLR. Using an LLM for writing, coding or analysis is allowed under each venue’s policy, but humans remain responsible for every claim, and disclosure rules differ by venue (Chapter 1).

### 10.3 Human participants and crowdworkers

Research that involves people, such as annotation, user studies, human evaluation or data about individuals, raises duties that the NeurIPS checklist asks about directly.

- **Ethics approval.** Many universities require review by an Institutional Review Board (IRB) or equivalent for human-subjects research, including some crowdsourcing. Ask before you start, not after.
- **Informed consent.** Participants should know what they are doing, what data you collect and how it will be used.
- **Fair pay.** Pay at least the minimum wage where the workers live, and report the rate.
- **Harm from the task itself.** Annotating toxic, violent or disturbing content can harm workers. [Shmueli et al. (2021)](https://arxiv.org/abs/2104.10097) argued that NLP research often overlooks such risks, and recommended applying the Belmont Report’s principles of respect for persons, beneficence and justice. Warn workers, let them stop at any time, limit exposure and offer support.
- **Privacy.** Remove personal information you do not need, store what you keep securely, and describe your protections in the paper.

### 10.4 Data, licenses and consent

Data you did not create comes with conditions. Before using or releasing a dataset:

- **Check the license** of every dataset and model you use, and respect restrictions such as non-commercial or research-only use. The NeurIPS checklist asks you to credit owners and state licenses.
- **Check terms of service** of any website or API you collect from.
- **Consider consent and expectations.** Public data is not automatically fair to use for every purpose; people who posted online did not necessarily expect their words to train models or appear in a benchmark.
- **Document everything** in a datasheet (Chapter 7), including any personal or sensitive content and the steps taken to handle it.

### 10.5 Broader impacts and dual use

Many AI results can be used for harm as well as good. Venues ask you to think about this explicitly: NeurIPS through its checklist items on broader impacts and safeguards, ICML through its required impact statement. A useful impact section is specific. It names who could benefit, who could be harmed, how likely and severe the harms are, and what you did to reduce them.

Release decisions are part of this. OpenAI’s staged release of GPT-2 in 2019, described by [Solaiman et al. (2019)](https://arxiv.org/abs/1908.09203), was an early, much-debated example of releasing a model in steps to study risks between them. Options between full release and no release include gated access, releasing code but not weights, releasing smaller models first, and usage licenses.

### 10.6 Responsible disclosure of vulnerabilities

Security and safety research on AI systems often finds real weaknesses: jailbreaks, training-data extraction, privacy leaks or ways to bypass safeguards. The security community’s norm of coordinated disclosure applies.

1. **Notify the affected developer privately** with enough detail to reproduce the problem.
2. **Agree a disclosure window,** commonly about 90 days, before publishing.
3. **Publish with care.** Give enough detail for others to verify and defend, and consider withholding ready-to-use attack strings or data that would mainly help attackers.
4. **Report what you did,** including the disclosure, in the paper’s ethics or impact section.

Two well-known papers show the pattern. [Nasr et al. (2023)](https://arxiv.org/abs/2311.17035) showed that a divergence attack could make ChatGPT emit memorized training data; the authors notified OpenAI and waited through a 90-day disclosure period before publishing. [Zou et al. (2023)](https://arxiv.org/abs/2307.15043) found automatically generated adversarial suffixes that transferred to commercial chat models and reported sharing their findings with the affected companies before release.

Independent evaluation of commercial models can conflict with their terms of service. [Longpre et al. (2024)](https://arxiv.org/abs/2403.04893) proposed that AI developers offer a legal and technical safe harbor for good-faith safety research. Until such protections are universal, read the terms of the systems you test, use official researcher-access programs where they exist, and get advice from your institution before testing systems in ways their terms prohibit.

### 10.7 Worked example: an ethics review of the running project

The running-example team listed the ethical questions their project raised and how they handled each one.

| Issue | Risk | What they did |
| --- | --- | --- |
| Instruction data from public sources | License and consent | Used only datasets with permissive licenses; listed each license in the appendix |
| LLM grader | Terms of service | Checked the provider’s terms allowed scoring data for research |
| Filtered dataset release | Personal information in examples | Ran automated PII detection, manually checked a sample, removed flagged items |
| Human evaluation of outputs | Worker welfare | Paid above local minimum wage, no harmful content, obtained IRB exemption |
| Writing assistance | Disclosure rules | Disclosed LLM use for editing as the venue required |

None of these took long. Together they filled the checklist items that most often draw ethics flags.

### Checklist for Chapter 10

- [ ] Every reported result came from a logged run, and no result was selected using the test set.
- [ ] Authorship and contributions are agreed and documented.
- [ ] Human-subjects work has ethics approval, consent and fair pay.
- [ ] Licenses and terms of service for all data and models are checked and reported.
- [ ] The paper discusses broader impacts specifically, and any vulnerability was disclosed before publication.

## Chapter 11. Presenting and Communicating Results

Most people who learn about your work never read the paper. They see a poster, hear a talk, read a thread or skim a blog post. Each format needs the same discipline as the paper, one main message supported by the key evidence, but delivered in far less time and with no chance for the audience to reread.

### 11.1 One message, many formats

Before making any talk or poster, write the paper’s message at three lengths.

- **One sentence:** what you found. This is your poster title and your answer to “what’s your paper about?”
- **Thirty seconds:** the problem, the finding and why it matters, for someone walking past a poster.
- **Three minutes:** the above plus the key evidence and the main limitation.

Patrick Winston’s MIT lecture *How to Speak* (2018) gives advice that applies to every format: tell the audience at the start what they will know by the end, and finish on your contributions rather than a slide that says “Questions?”.

### 11.2 Posters

At large conferences, most accepted papers are presented as posters. Visitors give each poster a few seconds before deciding whether to stop.

- **Lead with the finding.** A title such as “Cheap filters match costly selectors for instruction tuning” works better than a paper title full of method names. Mike Morrison’s widely used #betterposter template puts the main finding in large plain language at the center for this reason.
- **One figure that carries the result,** large enough to read from two meters away.
- **Minimal text.** Short labels and bullets, not paragraphs from the paper.
- **A QR code** to the paper, code and project page.
- **Practise the 30-second and three-minute versions** aloud. Most conversations at a poster are one of the two.

### 11.3 Talks

Spotlight talks are often five minutes; oral presentations are longer. Whatever the length, the structure is the same.

1. **The problem,** with a concrete example the audience can picture.
2. **Why current approaches fall short,** in one slide.
3. **The key idea,** in plain words and one diagram.
4. **The main result,** one figure, with the takeaway written as the slide title.
5. **One limitation or open question.**
6. **The contributions,** on the final slide that stays up during questions.

Use one idea per slide, put the message in the slide title, and keep text to what you would want someone to photograph. Rehearse with a timer; running over is the most common and most avoidable failure. For questions, repeat the question so everyone hears it, answer briefly, and say “I don’t know, but here is how I would find out” when that is true.

### 11.4 Writing for a wider audience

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

### 11.5 Project pages and artifacts

A project page that collects the paper, code, data, models, a short summary and a figure makes the work easier to find and cite. Include a BibTeX entry, the exact versions of released artifacts, and a contact. Keep the page updated with errata; correcting a public mistake promptly builds more trust than it costs.

### 11.6 Talking to journalists and non-experts

When explaining your work to non-specialists, start with the question your research answers, use one concrete example, and avoid jargon entirely. Ask to check technical quotes for accuracy. If a reporter’s framing goes beyond your results, say clearly what your study did not show; it is far easier to correct a framing before publication than after.

### Checklist for Chapter 11

- [ ] I can state my result in one sentence, 30 seconds and three minutes.
- [ ] My poster leads with the finding and one readable figure.
- [ ] My talk fits the time limit and ends on the contributions.
- [ ] Public posts keep the paper’s scope, uncertainty and main limitation.
- [ ] A project page links the paper, code, data, models and a citation.

## Chapter 12. Independent Research Without Big Compute

You do not need a large cluster to publish at a top venue. You need a question that small-scale evidence can answer convincingly. Analysis, evaluation, interpretability, data and theory papers routinely run on one or a few GPUs, and some of the most cited methodology papers in this book, such as the reality checks in Chapter 5, are about measuring others’ claims more carefully.

### 12.1 Choose questions that fit your scale

The question “does my method beat the frontier?” needs frontier compute. Many other questions do not.

| Kind of question | Why small compute works | Example resources |
| --- | --- | --- |
| How do models learn or change during training? | Small, fully open model suites with saved checkpoints | [Pythia](https://arxiv.org/abs/2304.01373): 16 models from 70M to 12B parameters, 154 checkpoints each, trained on public data in a known order |
| What mechanism produces a behavior? | Interpretability often works on small models first | Open small models; toy settings such as [TinyStories](https://arxiv.org/abs/2305.07759), where models under 10M parameters write fluent stories |
| Is a published claim robust? | Re-evaluation needs inference, not training | Released checkpoints, open evaluation harnesses |
| How should we measure capability X? | Benchmarks need careful data, not big training runs | Model APIs and open models as test subjects |
| Does a fine-tuning method help? | Parameter-efficient methods fit on one GPU | [LoRA](https://arxiv.org/abs/2106.09685); [QLoRA](https://arxiv.org/abs/2305.14314), which fine-tuned a 65B model on a single 48 GB GPU |
| Why does an algorithm work? | Theory and controlled synthetic experiments | Toy tasks, small MLPs and transformers |

When your claim is about large models, state clearly what scale you tested and design for trends. Showing that an effect holds, grows or shrinks across three or four sizes is far more convincing than one point at the smallest size.

### 12.2 Getting compute

- **Free and low-cost notebooks.** Google Colab and Kaggle notebooks offer limited free GPU time, enough for small experiments and pilots.
- **Rented GPUs.** Cloud and GPU-rental marketplaces charge by the hour. With the budgeting method of Chapter 5, a well-designed small study often costs less than a conference registration.
- **Research programs.** Google’s TPU Research Cloud gives free TPU access to accepted researchers. In the United States, the National AI Research Resource (NAIRR), started by NSF as a pilot in 2024, provides compute, models and data to researchers, educators and students and was moving to a sustained national program in 2026 ([NSF](https://www.nsf.gov/cise/updates/nairr-2-years-advancing-american-artificial-intelligence)). Check [nairrpilot.org](https://nairrpilot.org) for current calls.
- **Cloud credits.** Cloud providers and some AI labs run credit programs for academics and startups. Terms change often; check each program’s current page.
- **Collaboration.** Open research communities such as EleutherAI coordinate volunteer projects and sometimes share compute. A collaborator in a lab can run the one large experiment a strong paper needs.

### 12.3 Make every run count

Limited compute rewards careful design more than abundant compute does.

1. **Start tiny.** Debug the full pipeline on a model and dataset small enough to run in minutes. Andrej Karpathy’s [A Recipe for Training Neural Networks](https://karpathy.github.io/2019/04/25/recipe/) (2019) recommends beginning by overfitting a single batch to verify that the code can learn at all.
2. **Use minimal, readable training code.** Small reference implementations such as Karpathy’s [nanoGPT](https://github.com/karpathy/nanoGPT) are easier to modify and verify than large frameworks.
3. **Pilot before you scale.** Estimate variance and cost on a fraction of the budget (Chapter 5) before committing to the main runs.
4. **Cache everything expensive:** tokenized data, model outputs, embeddings and evaluation results.
5. **Use mixed precision, gradient checkpointing and parameter-efficient fine-tuning** where they fit the question.
6. **Kill bad runs early.** [Dodge et al. (2020)](https://arxiv.org/abs/2002.06305) found that many fine-tuning runs on small datasets diverge partway and showed that stopping unpromising runs early saves substantial compute.

### 12.4 Publishing as an independent researcher

- **Workshops first.** Non-archival workshop papers give feedback and visibility, and the work can still go to a main conference later.
- **TMLR** judges whether claims are supported, not whether results are state of the art, which suits careful small-scale studies.
- **Reproducibility work** is a recognized contribution. Venues and community challenges publish reproduction reports.
- **arXiv endorsement.** First-time submitters may need an endorsement from an established author in their category; collaborators and community members can help.
- **Affiliation.** You can list yourself as an independent researcher. Double-blind review means reviewers do not see affiliations during review.
- **Open everything.** Released code, data and model cards are how independent researchers build a reputation quickly.

### 12.5 Worked example: a one-GPU research plan

A researcher with one rented 24 GB GPU and a budget of about 200 GPU-hours wants to study how instruction-tuning data quality affects small models. Their plan:

1. **Question:** Does deduplication explain most of the benefit of data filtering at small scale, and does the share change with model size?
2. **Models:** four Pythia sizes from 160M to 1.4B parameters, so the trend can be measured, fine-tuned with LoRA.
3. **Design:** four data conditions × four sizes × five seeds = 80 runs, each costing between 10 minutes and 2 hours, for about 120 GPU-hours with evaluation.
4. **Margin:** the remaining budget covers the 50% failure margin from Chapter 5.
5. **Venue:** a workshop at the next major conference, then an extended version for TMLR.

The plan cannot say what happens at 70B, and the paper will say so. It can give a clean, well-powered answer about a trend across a tenfold range of sizes, which is a genuine contribution.

### Checklist for Chapter 12

- [ ] My question can be answered convincingly at the scale I can afford.
- [ ] I test at several sizes to show a trend, not one point.
- [ ] I have checked free, research and community compute options.
- [ ] My pipeline is debugged on a tiny setup before any expensive run.
- [ ] My target venue values careful evidence over state-of-the-art numbers.

## Chapter 13. Templates and Checklists

This chapter collects the working documents from the book in one place. Copy them into your project repository and adapt them. They are deliberately short: a template you actually fill in beats a thorough one you skip.

### 13.1 Project one-pager

Write this before any main experiment (Chapter 3). If you cannot fill a line, the project is not ready.

```markdown
# <Project name> - one-pager (date)
Question: <one sentence>
Why it matters / who acts on the answer:
Current best approaches and their gap:
Our idea and why it should work:
Main hypothesis and the result that would refute it:
Contribution type: method / analysis / benchmark / theory / reproduction
Smallest experiment that could kill the idea (under one week):
Resources: data, models, compute budget (GPU-hours), people
Target venue and deadline; fallback venue:
Kill date and what we do if we hit it:
```

### 13.2 Experiment log entry

One entry per experiment, written before the run and completed after it.

```markdown
## EXP-<id>: <short name> (date)
Question this run answers:
Prediction before running:
Config: configs/<file>.yaml   Commit: <hash>   Seeds: <list>
Compute: <GPU type> x <n>, est. <h> h, actual <h> h
Result (with CI):
Matches prediction? yes / no / partly
Surprises and notes:
Next step:
```

### 13.3 Pre-submission checklist

The NeurIPS paper checklist is the most widely used reproducibility and ethics checklist in ML, and it is a good standard even for venues that do not require it. The 2024 version had 15 questions, listed by [Goldberg et al. (2024)](https://arxiv.org/abs/2411.03417) in their study of an LLM checklist assistant; each is answered Yes, No or NA with a short justification. Later versions add items, so use the template for the year you submit.

| Checklist item | What it asks | Where this book covers it |
| --- | --- | --- |
| Claims | Do the abstract and introduction accurately state the contributions and scope? | Chapters 4 and 8 |
| Limitations | Does the paper discuss its limitations? | Chapter 8 |
| Theory assumptions and proofs | Are assumptions stated and proofs complete? | Chapter 8 |
| Experimental result reproducibility | Is enough information given to reproduce the main results? | Chapter 7 |
| Open access to data and code | Are data and code released with instructions? | Chapter 7 |
| Experimental setting and details | Are splits, hyperparameters and their selection described? | Chapters 5 and 7 |
| Experiment statistical significance | Are error bars or significance tests reported and explained? | Chapter 5 |
| Experiments compute resources | Is the compute for each experiment reported? | Chapters 5 and 7 |
| Code of ethics | Does the research conform to the venue’s code of ethics? | Chapter 10 |
| Broader impacts | Are positive and negative societal impacts discussed? | Chapter 10 |
| Safeguards | Are safeguards described for high-risk models or data? | Chapter 10 |
| Licenses for existing assets | Are creators credited and licenses respected? | Chapter 10 |
| New assets | Are new datasets, code or models documented? | Chapter 7 |
| Crowdsourcing and human subjects | Are instructions, pay and procedures reported? | Chapter 10 |
| IRB approvals or equivalent | Were risks disclosed and approvals obtained? | Chapter 10 |

Add the venue-specific items from Chapter 9: format, anonymity, references checked, no hidden text, dual-submission status, supplementary size and reviewer registration.

### 13.4 Rebuttal tracker

Keep one row per reviewer point during the response period. It prevents missed points and records promises for the camera-ready.

| Reviewer | Point (short) | Type | Score-driving? | Response and evidence | Paper change promised | Done |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Reference model may share data with benchmarks | Evidence request | Yes | New run with out-of-domain reference model | Add table to Sec. 5; limitation to Sec. 7 |  |
| R2 | Unclear how ties are broken in filtering | Misunderstanding | No | Quote Sec. 3.2; clarify wording | Reword Sec. 3.2 |  |

The two rows are examples from the running project.

### 13.5 Review template

The review structure from Chapter 9, ready to copy.

```markdown
Summary:
Strengths:
-
Weaknesses (mark major / minor):
-
Questions that could change my score:
-
Limitations and ethics:
Overall score and reasoning:
Confidence and expertise:
```

### 13.6 A typical project timeline

A first paper commonly takes six to nine months from start to submission. The phases below assume a NeurIPS-style May deadline; shift them to fit your venue.

1. **Months 1 to 2:** literature map, problem selection, one-pager and kill experiment (Chapters 2 and 3).
2. **Month 3:** hypotheses, pre-analysis plan, compute budget, data audit, baselines reproduced (Chapters 4 to 6).
3. **Months 4 to 5:** main experiments and ablations; figures drafted as results arrive (Chapter 5).
4. **Month 6:** full draft six weeks before the deadline; outside readers two weeks before; reproducibility pass (Chapters 7 and 8).
5. **Deadline week:** final checks from 13.3; submit a day early.
6. **Review period:** run anticipated experiments, then respond (Chapter 9).
7. **After decision:** camera-ready, release, poster, talk and public summary (Chapter 11).

### 13.7 The one-page summary of this book

- Choose problems deliberately: important, tractable, suited to you, and informative even if they fail.
- Write hypotheses and analysis plans before results exist.
- Beat strong, equally tuned baselines; ablate every component; run enough seeds; report intervals.
- Audit data for leakage, contamination and label errors before trusting any number.
- Make every result reproducible from a config, a commit and a seed.
- Write papers as arguments: one claim, the evidence for it, honest limits.
- Respond to reviews with evidence and courtesy; review others as you want to be reviewed.
- Respect people, licenses and the public; disclose vulnerabilities responsibly.
- Communicate with the same scope and uncertainty as the paper.

## References and Further Reading

Every work below is real and was cited in the text. Papers with arXiv identifiers had their titles and authors checked against arXiv metadata in December 2026. Venue policies were read on the official pages listed under “Venue and policy sources”.

### Research practice and reading

- Gelman, A., and Loken, E. (2014). [The statistical crisis in science](https://www.americanscientist.org/node/3579). *American Scientist*, 102(6), 460–465.
- Hamming, R. (1986). [You and your research](https://www.cs.virginia.edu/~robins/YouAndYourResearch.html). Talk at Bell Communications Research, transcript.
- Karpathy, A. (2019). [A recipe for training neural networks](https://karpathy.github.io/2019/04/25/recipe/). Blog post.
- Kerr, N. L. (1998). [HARKing: Hypothesizing after the results are known](https://doi.org/10.1207/s15327957pspr0203_4). *Personality and Social Psychology Review*, 2(3), 196–217.
- Keshav, S. (2007). [How to read a paper](https://doi.org/10.1145/1273445.1273458). *ACM SIGCOMM Computer Communication Review*, 37(3), 83–84.
- Lipton, Z. C., and Steinhardt, J. (2019). [Troubling trends in machine learning scholarship](https://queue.acm.org/detail.cfm?id=3328534). *ACM Queue*, 17(1). Preprint arXiv:1807.03341.
- Page, M. J., et al. (2021). [The PRISMA 2020 statement](https://doi.org/10.1136/bmj.n71). *BMJ*, 372, n71.
- Schulman, J. (2020). [An opinionated guide to ML research](http://joschu.net/blog/opinionated-guide-ml-research.html). Blog post.
- Sutton, R. (2019). [The bitter lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html). Essay.
- Wohlin, C. (2014). [Guidelines for snowballing in systematic literature studies](https://doi.org/10.1145/2601248.2601268). *Proceedings of EASE 2014*.

### Experiment design and statistics

- Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., and Bellemare, M. G. (2021). [Deep reinforcement learning at the edge of the statistical precipice](https://arxiv.org/abs/2108.13264). *NeurIPS 2021*.
- Bouthillier, X., et al. (2021). [Accounting for variance in machine learning benchmarks](https://arxiv.org/abs/2103.03098). *MLSys 2021*.
- Demšar, J. (2006). [Statistical comparisons of classifiers over multiple data sets](https://jmlr.org/papers/v7/demsar06a.html). *JMLR*, 7, 1–30.
- Dodge, J., Gururangan, S., Card, D., Schwartz, R., and Smith, N. A. (2019). [Show your work: Improved reporting of experimental results](https://arxiv.org/abs/1909.03004). *EMNLP 2019*.
- Dodge, J., Ilharco, G., Schwartz, R., Farhadi, A., Hajishirzi, H., and Smith, N. (2020). [Fine-tuning pretrained language models: Weight initializations, data orders, and early stopping](https://arxiv.org/abs/2002.06305). arXiv:2002.06305.
- Dror, R., Baumer, G., Shlomov, S., and Reichart, R. (2018). [The hitchhiker’s guide to testing statistical significance in natural language processing](https://aclanthology.org/P18-1128/). *ACL 2018*.
- Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., and Meger, D. (2018). [Deep reinforcement learning that matters](https://arxiv.org/abs/1709.06560). *AAAI 2018*.
- Hoffmann, J., et al. (2022). [Training compute-optimal large language models](https://arxiv.org/abs/2203.15556). *NeurIPS 2022*.
- Kaplan, J., et al. (2020). [Scaling laws for neural language models](https://arxiv.org/abs/2001.08361). arXiv:2001.08361.
- Lucic, M., Kurach, K., Michalski, M., Gelly, S., and Bousquet, O. (2018). [Are GANs created equal? A large-scale study](https://arxiv.org/abs/1711.10337). *NeurIPS 2018*.
- Melis, G., Dyer, C., and Blunsom, P. (2018). [On the state of the art of evaluation in neural language models](https://arxiv.org/abs/1707.05589). *ICLR 2018*.
- Miller, E. (2024). [Adding error bars to evals: A statistical approach to language model evaluations](https://arxiv.org/abs/2411.00640). arXiv:2411.00640.
- Musgrave, K., Belongie, S., and Lim, S.-N. (2020). [A metric learning reality check](https://arxiv.org/abs/2003.08505). *ECCV 2020*.

### Data, benchmarks and contamination

- Gebru, T., et al. (2021). [Datasheets for datasets](https://arxiv.org/abs/1803.09010). *Communications of the ACM*, 64(12).
- Golchin, S., and Surdeanu, M. (2024). [Time travel in LLMs: Tracing data contamination in large language models](https://arxiv.org/abs/2308.08493). *ICLR 2024*.
- Jain, N., et al. (2024). [LiveCodeBench: Holistic and contamination free evaluation of large language models for code](https://arxiv.org/abs/2403.07974). arXiv:2403.07974.
- Kapoor, S., and Narayanan, A. (2023). [Leakage and the reproducibility crisis in machine-learning-based science](https://doi.org/10.1016/j.patter.2023.100804). *Patterns*, 4(9).
- Kiela, D., et al. (2021). [Dynabench: Rethinking benchmarking in NLP](https://arxiv.org/abs/2104.14337). *NAACL 2021*.
- Lee, K., et al. (2022). [Deduplicating training data makes language models better](https://arxiv.org/abs/2107.06499). *ACL 2022*.
- Liang, P., et al. (2022). [Holistic evaluation of language models](https://arxiv.org/abs/2211.09110). arXiv:2211.09110; *TMLR* 2023.
- Northcutt, C. G., Athalye, A., and Mueller, J. (2021). [Pervasive label errors in test sets destabilize machine learning benchmarks](https://arxiv.org/abs/2103.14749). *NeurIPS 2021 Datasets and Benchmarks*.
- Oren, Y., Meister, N., Chatterji, N., Ladhak, F., and Hashimoto, T. B. (2024). [Proving test set contamination in black box language models](https://arxiv.org/abs/2310.17623). *ICLR 2024*.
- Raji, I. D., Bender, E. M., Paullada, A., Denton, E., and Hanna, A. (2021). [AI and the everything in the whole wide world benchmark](https://arxiv.org/abs/2111.15366). *NeurIPS 2021 Datasets and Benchmarks*.
- Recht, B., Roelofs, R., Schmidt, L., and Shankar, V. (2019). [Do ImageNet classifiers generalize to ImageNet?](https://arxiv.org/abs/1902.10811) *ICML 2019*.
- Sainz, O., et al. (2023). [NLP evaluation in trouble: On the need to measure LLM data contamination for each benchmark](https://arxiv.org/abs/2310.18018). *Findings of EMNLP 2023*.
- Shi, W., et al. (2024). [Detecting pretraining data from large language models](https://arxiv.org/abs/2310.16789). *ICLR 2024*.
- Srivastava, A., et al. (2022). [Beyond the imitation game: Quantifying and extrapolating the capabilities of language models (BIG-bench)](https://arxiv.org/abs/2206.04615). arXiv:2206.04615; *TMLR* 2023.
- Zhang, H., et al. (2024). [A careful examination of large language model performance on grade school arithmetic](https://arxiv.org/abs/2405.00332). arXiv:2405.00332.

### Reproducibility and documentation

- Biderman, S., et al. (2024). [Lessons from the trenches on reproducible evaluation of language models](https://arxiv.org/abs/2405.14782). arXiv:2405.14782.
- Mitchell, M., et al. (2019). [Model cards for model reporting](https://arxiv.org/abs/1810.03993). *FAT\* 2019*.
- Papers with Code. [Releasing research code: ML Code Completeness Checklist](https://github.com/paperswithcode/releasing-research-code). GitHub repository.
- Pineau, J., et al. (2021). [Improving reproducibility in machine learning research (a report from the NeurIPS 2019 reproducibility program)](https://arxiv.org/abs/2003.12206). *JMLR*, 22.
- Raff, E. (2019). [A step toward quantifying independently reproducible machine learning research](https://arxiv.org/abs/1909.06674). *NeurIPS 2019*.
- Strubell, E., Ganesh, A., and McCallum, A. (2019). [Energy and policy considerations for deep learning in NLP](https://arxiv.org/abs/1906.02243). *ACL 2019*.

### Writing, review and communication

- Beygelzimer, A., Dauphin, Y. N., Liang, P., and Vaughan, J. W. (2023). [Has the machine learning review process become more arbitrary as the field has grown? The NeurIPS 2021 consistency experiment](https://arxiv.org/abs/2306.03262). arXiv:2306.03262.
- Cortes, C., and Lawrence, N. D. (2021). [Inconsistency in conference peer review: Revisiting the 2014 NeurIPS experiment](https://arxiv.org/abs/2109.09774). arXiv:2109.09774.
- Goldberg, A., et al. (2024). [Usefulness of LLMs as an author checklist assistant for scientific papers: NeurIPS’24 experiment](https://arxiv.org/abs/2411.03417). arXiv:2411.03417.
- Mensh, B., and Kording, K. (2017). [Ten simple rules for structuring papers](https://doi.org/10.1371/journal.pcbi.1005619). *PLOS Computational Biology*, 13(9), e1005619.
- Rougier, N. P., Droettboom, M., and Bourne, P. E. (2014). [Ten simple rules for better figures](https://doi.org/10.1371/journal.pcbi.1003833). *PLOS Computational Biology*, 10(9), e1003833.
- Sumner, P., et al. (2014). [The association between exaggeration in health related science news and academic press releases](https://doi.org/10.1136/bmj.g7015). *BMJ*, 349, g7015.
- Talks cited by title only, because no single canonical text exists: Simon Peyton Jones, *How to Write a Great Research Paper* (Microsoft Research); Patrick Winston, *How to Speak* (MIT, 2018).

### Ethics, safety and disclosure

- Longpre, S., et al. (2024). [A safe harbor for AI evaluation and red teaming](https://arxiv.org/abs/2403.04893). arXiv:2403.04893.
- Nasr, M., et al. (2023). [Scalable extraction of training data from (production) language models](https://arxiv.org/abs/2311.17035). arXiv:2311.17035.
- Shmueli, B., Fell, J., Ray, S., and Ku, L.-W. (2021). [Beyond fair pay: Ethical implications of NLP crowdsourcing](https://arxiv.org/abs/2104.10097). *NAACL 2021*.
- Solaiman, I., et al. (2019). [Release strategies and the social impacts of language models](https://arxiv.org/abs/1908.09203). arXiv:1908.09203.
- Zou, A., Wang, Z., Carlini, N., Nasr, M., Kolter, J. Z., and Fredrikson, M. (2023). [Universal and transferable adversarial attacks on aligned language models](https://arxiv.org/abs/2307.15043). arXiv:2307.15043.

### Small-compute research resources

- Biderman, S., et al. (2023). [Pythia: A suite for analyzing large language models across training and scaling](https://arxiv.org/abs/2304.01373). *ICML 2023*.
- Dettmers, T., Pagnoni, A., Holtzman, A., and Zettlemoyer, L. (2023). [QLoRA: Efficient finetuning of quantized LLMs](https://arxiv.org/abs/2305.14314). *NeurIPS 2023*.
- Eldan, R., and Li, Y. (2023). [TinyStories: How small can language models be and still speak coherent English?](https://arxiv.org/abs/2305.07759) arXiv:2305.07759.
- Hu, E. J., et al. (2021). [LoRA: Low-rank adaptation of large language models](https://arxiv.org/abs/2106.09685). *ICLR 2022*.
- Karpathy, A. [nanoGPT](https://github.com/karpathy/nanoGPT). GitHub repository.

### Worked-example literature (Chapter 2)

- Chen, L., et al. (2024). [AlpaGasus: Training a better Alpaca with fewer data](https://arxiv.org/abs/2307.08701). *ICLR 2024*.
- Li, M., et al. (2024). [From quantity to quality: Boosting LLM performance with self-guided data selection for instruction tuning](https://arxiv.org/abs/2308.12032). *NAACL 2024*.
- Xia, M., Malladi, S., Gururangan, S., Arora, S., and Chen, D. (2024). [LESS: Selecting influential data for targeted instruction tuning](https://arxiv.org/abs/2402.04333). *ICML 2024*.
- Zhou, C., et al. (2023). [LIMA: Less is more for alignment](https://arxiv.org/abs/2305.11206). *NeurIPS 2023*.

### Venue and policy sources (read December 2026)

- arXiv blog (31 October 2025). [Updated practice for review articles and position papers in arXiv CS category](https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/embed).
- ICLR blog. [Policies on large language model usage at ICLR 2026](https://blog.iclr.cc/?p=1046).
- ICLR blog (31 March 2026). [A retrospective on the ICLR 2026 review process](https://blog.iclr.cc/?p=1116).
- ICML. [ICML 2026 call for papers](https://icml.cc/Conferences/2026/CallForPapers).
- ICML blog (8 January 2026). [What’s new in ICML 2026 peer review](https://blog.icml.cc/?p=1091).
- NeurIPS. [2026 call for papers](https://neurips.cc/Conferences/2026/CallForPapers), [dates](https://neurips.cc/Conferences/2026/Dates) and [Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook).
- NeurIPS blog. [Navigating NeurIPS 2026: the multi-site registration process](https://blog.neurips.cc/?p=1716).
- NSF (2026). [NAIRR at 2 years](https://www.nsf.gov/cise/updates/nairr-2-years-advancing-american-artificial-intelligence).
- Codesota. [Papers with Code shutdown record](https://www.codesota.com/papers-with-code/shutdown).

### Not verified

- The venue submission seasons in the Chapter 1 venue table for CVPR, ICCV, ECCV, ACL Rolling Review venues, AAAI, IJCAI and COLM are typical patterns from recent years, not 2027 dates. Check each venue’s site.
- Barbara Kitchenham’s systematic-review guidelines and DARPA’s Heilmeier Catechism are mentioned by name without a checked link.
- The disclosure timelines described for Nasr et al. (2023) and Zou et al. (2023) come from the authors’ own accounts and were not re-read for this edition.
