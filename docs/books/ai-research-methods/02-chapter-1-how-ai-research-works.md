# Chapter 1. How AI Research Works


AI research moves through peer-reviewed conferences, not journals, and almost every paper appears first as a preprint. A paper’s path from idea to publication usually takes 6 to 18 months, and the review step alone takes about five months at a large conference. Knowing how that system works lets you plan a project around its deadlines instead of being surprised by them.

## 1.1 Conferences first, journals second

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

## 1.2 Preprints and arXiv

Most AI papers are posted to [arXiv](https://arxiv.org) before or during review. A preprint establishes priority, gets feedback early and makes the work citable. The major conferences allow it, with two limits. Your public version must not say it is under review at the venue, and you must not advertise the submission aggressively during review. NeurIPS states both rules in its [2026 Main Track Handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook); ICML states them in its [2026 call for papers](https://icml.cc/Conferences/2026/CallForPapers).

One arXiv rule changed recently and catches many first-time authors. Since 31 October 2025, the arXiv computer science category accepts review (survey) articles and position papers only after they have been accepted at a peer-reviewed journal or conference ([arXiv blog](https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/embed)). Research papers with new results are not affected. If your first project is a literature survey, plan to publish it at a venue first and post it to arXiv afterwards.

First-time arXiv submitters in a category may also need an endorsement from an established author. Ask a co-author or advisor to submit if you can.

## 1.3 The review cycle, step by step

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

## 1.4 How reviewing changed by 2026

Submission numbers grew faster than the supply of experienced reviewers. ICLR 2026 received 19,525 valid submissions, collected 76,139 reviews from 18,054 reviewers, and accepted 27.4% of the papers that reached a decision ([ICLR retrospective](https://blog.iclr.cc/?p=1116)). Venues responded with rules every author now has to know.

- **Reciprocal reviewing.** Authors are expected to review. At ICML 2026, every paper had to nominate a qualified reciprocal reviewer, and authors with four or more submissions had to take a reviewing or organizing role ([ICML blog](https://blog.icml.cc/?p=1091)). At NeurIPS 2026, reviewer-authors who file late lose access to their own reviews, and grossly negligent ones can have their papers desk rejected ([handbook](https://neurips.cc/Conferences/2026/MainTrackHandbook)).
- **Language model policies.** Authors may use LLMs, but they are fully responsible for the content, and LLMs cannot be authors. ICLR 2026 required authors and reviewers to disclose any LLM use ([ICLR blog](https://blog.iclr.cc/?p=1046)). NeurIPS 2026 lets reviewers use only a sanctioned LLM, and only on papers where that is allowed.
- **Prompt injection is misconduct.** Hidden text meant to sway an LLM reviewer leads to desk rejection at ICML 2026 and is treated as attempted collusion at ICLR 2026.
- **Fabricated references are fatal.** ICLR 2026 desk rejected papers with confirmed hallucinated references ([retrospective](https://blog.iclr.cc/?p=1116)). Check every reference against the real paper before you submit.
- **Cascading penalties.** At ICML 2026, review abuse or thinly sliced duplicate papers by one author could lead to desk rejection of every paper by every author on the offending paper.

The review system also showed a weakness in late 2025. Midway through the ICLR 2026 discussion period, an attacker used an OpenReview API flaw to scrape the identities of authors, reviewers and area chairs for many submissions. ICLR reset scores to their pre-rebuttal state, froze discussion and reassigned area chairs ([retrospective](https://blog.iclr.cc/?p=1116)). The practical lesson is simple: write reviews and rebuttals you would be comfortable seeing published with your name on them.

## 1.5 The wider research ecosystem

The tools around papers matter almost as much as the venues.

- **OpenReview** hosts submissions, reviews and discussion for NeurIPS, ICML, ICLR, COLM, TMLR and many workshops. ICLR makes reviews public, which makes its archive one of the best places to learn how reviewers think.
- **Semantic Scholar, Google Scholar and arXiv listings** are the main discovery tools. Chapter 2 covers how to use them.
- **Hugging Face** hosts most open models, datasets and daily paper discussions. Meta shut down Papers with Code in July 2025, and its traffic now points to Hugging Face ([Codesota record](https://www.codesota.com/papers-with-code/shutdown)). Older papers that cite Papers with Code leaderboards may link to pages that no longer update.
- **Industry labs** publish a large share of top-venue papers and many technical reports outside peer review. A technical report is not peer reviewed, even when it comes from a famous lab; read it with the same care as any preprint.

## 1.6 Worked example: planning around a deadline

The running example in this book is a three-person team testing a cheap data-filtering method for instruction tuning. In February, they decide to aim for NeurIPS.

1. **Count back from the deadline.** Six weeks before 6 May, all main experiments must be finished. Two weeks before, the full draft must exist so that a colleague outside the project can read it.
2. **Pick a fallback.** If results are not ready, ICLR’s autumn deadline is the next large general venue. A workshop is a lower-stakes option for early results.
3. **Plan the review period.** Between May and July, they run the extra baselines most likely to be requested, so the rebuttal can report numbers instead of promises.
4. **Decide on a preprint.** They post to arXiv after submission, without mentioning NeurIPS, because the area moves quickly and priority matters.

## Checklist for Chapter 1

- [ ] I know the two or three venues that fit my work and their next deadlines.
- [ ] I have read the current call for papers and author guide for my target venue.
- [ ] All co-authors have OpenReview profiles.
- [ ] I know the venue’s rules on preprints, LLM use, reciprocal reviewing and dual submission.
- [ ] I have a fallback venue if the work is not ready.
