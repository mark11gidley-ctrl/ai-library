# Appendix F: What Was and Was Not Run


| Chapter | Run | Not run, and why |
| --- | --- | --- |
| 1 | None | Research design and ethics only |
| 2 | Crawl against the fake repository, snapshot; exercises 2.1 and 2.2 | No real site was crawled; 2.3 is arithmetic |
| 3 | Reach, PageRank, cycles, author reach; all three exercises | None |
| 4 | Kaplan-Meier hand check, ecosystem survival, log-rank, ten-seed experiment; all three exercises | None |
| 5 | Scanner and API usage index; all three exercises | None |
| 6 | Static rules against the dynamic check on all 41,328 pairs; all three exercises | Real game launches are replaced by `FakeGame` |
| 7 | Capability audit and evasion examples; exercise 7.1 | 7.2 and 7.3 are writing |
| 8 | Blind and guided fuzzing, minimisation; exercises 8.1 and 8.2 | libFuzzer, AFL++ and Atheris are described from their documentation, not run; 8.3 is writing |
| 9 | Property, differential and metamorphic tests; all three exercises | Hypothesis is described, not run |
| 10 | Covering suites, pair isolation, group testing; all three exercises | Real game launches are simulated |
| 11 | Naive Bayes, logistic regression, leakage, calibration; all three exercises | None |
| 12 | Assistant session with a stub model; all three exercises | No real language model was called; the stub replays fixed answers |
| 13 | Room generation and provenance; exercise 13.1 | 13.2 and 13.3 are writing |
| 14 | Full study; exercises 14.1 and 14.2 | 14.3 is writing |

All code was run with Python 3.13 on Linux, using only the standard library. Output is shown exactly as printed. Timings depend on the machine.
