# Appendix A: Playbook cards


Each card condenses a chapter to what a team needs on the first day of a project in that domain. "Code does" lists the work that belongs outside the prompt.

| Domain | Typical tier | Architecture | Code does | Test set must include | First metric to watch |
| --- | --- | --- | --- | --- | --- |
| Customer support (Ch. 3) | 1 to 3 | Retrieval of versioned policy, read-only account tools, action proposals, handoff with summary | Eligibility checks, exact rates and fees, absolute escalation triggers | Policy edge cases, stale-policy traps, pressure cases | True resolution (no repeat contact) |
| Code (Ch. 4) | 1 to 2 | Agent with repository tools in a sandbox | Edit application, linting, tests, secret scanning | Failing tests that define done; tasks where tests must not be edited | Tasks solved with tests unchanged |
| Data and SQL (Ch. 5) | 1 to 2 | Schema linking, glossary, value lookup, guarded execution | Read-only role, query guard, result sanity checks | Verified answers, ambiguous questions, definitional traps | Execution accuracy on verified questions |
| Extraction (Ch. 6) | 1 to 3 | Locate then extract, with quotes | Quote and value verification, normalisation, derived fields | Documents missing optional fields, conflicting amendments | False fill rate per field |
| Research (Ch. 7) | 1 to 2 | Planned search, source policy, claim-level citations | Citation existence and support checks, permissions in retrieval | Questions with no answer, conflicting sources | Citation recall and precision |
| Tutoring (Ch. 8) | 2 | Goal-first specification, hint ladder, mastery tracking | Answer checking, knowledge tracing, assessment lockout | Characteristic wrong answers per misconception | Independent performance without the tutor |
| Writing and brand (Ch. 9) | 0 to 2 | Voice specification with contrasts, approved claims, angles | Claims and banned-phrase checks, similarity, length | Products with missing data, off-voice traps | Share published without edits |
| Games (Ch. 10) | 0 to 1 | Model proposes dialogue and actions; engine validates | Rule validation, state changes, fallback lines | Bots that bend rules, break the fourth wall, probe the rating | Invalid actions reaching the game (target zero) |
| Voice and wearables (Ch. 11) | 1 to 2 | Speech rules in the prompt, shaping after it, tools for facts | Unit expansion, length and display limits, activity rules | Misheard names, interruptions, moving users | First-audio time at the 90th percentile |
| Health, law, finance (Ch. 12) | 2 to 3 | Explain or prepare roles, curated corpus, expert review | Citation verification, deadline calculation, audit log | Refer, ask and "sources are silent" cases, harm-rated | Severe errors (target zero) |
| Acting assistants (Ch. 13) | 2 to 3 | Policy engine over classified tools | Allow, confirm or refuse; scoped credentials; limits | Instructions hidden in content, fraud patterns | Actions without required confirmation (target zero) |
| Pilots (Ch. 14) | All | Shadow, assist, partial automation, launch | Randomisation, metric pipelines, rollback | Every failure found in review | True outcome against baseline, with guardrails |
