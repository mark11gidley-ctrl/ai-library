# Chapter 13. Templates and Checklists


This chapter collects the working documents from the book in one place. Copy them into your project repository and adapt them. They are deliberately short: a template you actually fill in beats a thorough one you skip.

## 13.1 Project one-pager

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

## 13.2 Experiment log entry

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

## 13.3 Pre-submission checklist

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

## 13.4 Rebuttal tracker

Keep one row per reviewer point during the response period. It prevents missed points and records promises for the camera-ready.

| Reviewer | Point (short) | Type | Score-driving? | Response and evidence | Paper change promised | Done |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Reference model may share data with benchmarks | Evidence request | Yes | New run with out-of-domain reference model | Add table to Sec. 5; limitation to Sec. 7 |  |
| R2 | Unclear how ties are broken in filtering | Misunderstanding | No | Quote Sec. 3.2; clarify wording | Reword Sec. 3.2 |  |

The two rows are examples from the running project.

## 13.5 Review template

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

## 13.6 A typical project timeline

A first paper commonly takes six to nine months from start to submission. The phases below assume a NeurIPS-style May deadline; shift them to fit your venue.

1. **Months 1 to 2:** literature map, problem selection, one-pager and kill experiment (Chapters 2 and 3).
2. **Month 3:** hypotheses, pre-analysis plan, compute budget, data audit, baselines reproduced (Chapters 4 to 6).
3. **Months 4 to 5:** main experiments and ablations; figures drafted as results arrive (Chapter 5).
4. **Month 6:** full draft six weeks before the deadline; outside readers two weeks before; reproducibility pass (Chapters 7 and 8).
5. **Deadline week:** final checks from 13.3; submit a day early.
6. **Review period:** run anticipated experiments, then respond (Chapter 9).
7. **After decision:** camera-ready, release, poster, talk and public summary (Chapter 11).

## 13.7 The one-page summary of this book

- Choose problems deliberately: important, tractable, suited to you, and informative even if they fail.
- Write hypotheses and analysis plans before results exist.
- Beat strong, equally tuned baselines; ablate every component; run enough seeds; report intervals.
- Audit data for leakage, contamination and label errors before trusting any number.
- Make every result reproducible from a config, a commit and a seed.
- Write papers as arguments: one claim, the evidence for it, honest limits.
- Respond to reviews with evidence and courtesy; review others as you want to be reviewed.
- Respect people, licenses and the public; disclose vulnerabilities responsibly.
- Communicate with the same scope and uncertainty as the paper.
