# Chapter 9. Submitting, Rebuttals and Reviewing


Peer review at large AI conferences is useful but noisy. When NeurIPS 2021 sent 10% of its submissions to two independent committees, the committees disagreed on 23% of papers, and about half of the accepted list would have changed if review were rerun ([Beygelzimer et al., 2023](https://arxiv.org/abs/2306.03262)). The 2014 experiment found the same pattern ([Cortes and Lawrence, 2021](https://arxiv.org/abs/2109.09774)). Your job is to give the process the best chance of reaching the right decision: submit a clean paper, respond to reviews with evidence, and review others the way you want to be reviewed.

## 9.1 Before you press submit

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

## 9.2 Reading your reviews

Reviews arrive with scores and comments. Read them once, then wait a day before replying. Then sort every point into one of four groups.

| Type of point | Example | Best response |
| --- | --- | --- |
| Misunderstanding | “The method requires labeled data” when it does not | Clarify politely, quote the relevant section, and fix the text for the camera-ready |
| Request for evidence you can supply | “Compare with method X” | Run it and report the numbers |
| Valid limitation you cannot fix now | “Only tested up to 7B parameters” | Acknowledge it, explain the constraint, add it to the limitations |
| Disagreement on importance or taste | “The contribution is incremental” | Restate the contribution with evidence; do not argue |

Find the one or two concerns that drive each reviewer’s score. Most rebuttals succeed or fail on those, not on the minor points.

## 9.3 Writing the rebuttal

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

## 9.4 After the decision

- **If accepted:** address every promise from the rebuttal in the camera-ready, de-anonymize, add acknowledgments and release code and models.
- **If rejected:** read the meta-review for the decisive concerns. Fix them, not only the wording, before resubmitting. Given how noisy review is, rejection of a sound paper is common; it is not a verdict on the work’s value.
- **Resubmission:** most venues treat a resubmission as a new paper with new reviewers, but you may meet the same reviewers again. A paper that ignores last cycle’s well-founded criticisms makes a poor second impression.
- **Consider the venue:** a paper rejected twice for “limited novelty” may be a good fit for TMLR, which judges whether claims are supported rather than how novel they are.

## 9.5 Reviewing others’ work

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

## 9.6 Reviewer ethics and confidentiality

A submitted paper is confidential. You must not share it, use its ideas before publication, or upload it to tools that may retain it. ICLR 2026 allowed reviewers to use LLMs to improve the grammar and clarity of a review, with disclosure, but warned that generating a review with an LLM breaches the duty to protect confidentiality and makes the reviewer responsible for any errors ([ICLR blog](https://blog.iclr.cc/?p=1046)). NeurIPS 2026 allowed reviewers to use only a sanctioned LLM, and only on papers where its use was specifically allowed. Reviewers who breached confidentiality risked desk rejection of their own submissions.

Declare conflicts of interest honestly. If you recognize the authors and have a conflict, tell the area chair. If you discover misconduct, such as plagiarism or fabricated results, report it confidentially to the area chair rather than in the review.

## Checklist for Chapter 9

- [ ] The submission passes format, anonymity, checklist and reference checks a day early.
- [ ] I have run the extra experiments reviewers are most likely to request.
- [ ] My rebuttal answers the score-driving concerns first, with evidence, within the venue’s limits.
- [ ] Every rebuttal promise is tracked for the camera-ready.
- [ ] My reviews summarize fairly, separate major from minor issues and respect confidentiality.
