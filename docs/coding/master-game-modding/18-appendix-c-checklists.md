# Appendix C: Checklists


## Before collecting data

- [ ] The research question is written down, with population, measurement and the decision it informs.
- [ ] An official API is used if one exists, and its terms allow the use.
- [ ] robots.txt has been read and is respected.
- [ ] The client sends an identifying User-Agent and stays under the rate limit.
- [ ] Only the fields the question needs are collected.
- [ ] Author names will be pseudonymised before analysis.
- [ ] An ethics review has been asked for, if your institution requires one.

## Before analysing

- [ ] The snapshot is saved, sorted and hashed, with a provenance record.
- [ ] Cleaning is code, run from the raw snapshot, and counts what each rule changes.
- [ ] Censoring is handled for any time-to-event measure.
- [ ] The comparisons you will make are listed before you look at results.

## Before trusting a static analysis

- [ ] Its precision and recall are measured against an independent check.
- [ ] What the independent check cannot see (settings, run-time paths, loaded code) is written down.
- [ ] Findings are graded: certain against possible.
- [ ] Dynamic code is sent to a person, not passed.

## Before trusting a model

- [ ] The test set is later in time than the training set.
- [ ] Every feature is available before the outcome it predicts.
- [ ] Scores are reported with intervals, and calibration is checked.
- [ ] The model orders work; it does not judge people in public.

## Before shipping assistant-written or generated content

- [ ] Every answer passed mechanical checks: parse, scan, grants, tests.
- [ ] Grants came from the task, not from the model or the text it read.
- [ ] A person reviewed the result.
- [ ] Provenance is recorded and the platform's AI disclosure is filled in.
- [ ] No real person's voice or likeness is used without their permission.

## Before publishing a study

- [ ] Every number in the paper comes from a script in the replication package.
- [ ] Threats to validity are written as a sceptical reviewer would.
- [ ] Results about individuals are aggregated or shared privately with them.
- [ ] Security findings went through responsible disclosure first.
