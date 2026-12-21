# Appendix A: Checklists


Use these as prompts, not as forms. Each item points back to the chapter that explains it.

## A.1 Before you open a pull request

- [ ] The change does one thing, and its description says what problem it solves and why this approach (Chapter 13).
- [ ] Refactoring and behaviour changes are in separate commits (Chapter 8).
- [ ] Names say what things are for; no `data`, `info`, `manager` or `util` without a reason (Chapter 2).
- [ ] Functions stay at one level of abstraction; flags are keyword-only (Chapter 3).
- [ ] Errors are specific, carry context, and none are swallowed (Chapter 5).
- [ ] New behaviour and failure paths have tests that would fail if the code were wrong (Chapters 6 and 7).
- [ ] Formatter, linter, type checker and tests pass locally (Chapter 13).
- [ ] Public interfaces changed only additively, or with a deprecation path (Chapter 12).
- [ ] Comments explain why; docstrings describe contracts; the README and ADRs are updated if needed (Chapter 14).
- [ ] You have read your own diff from top to bottom.

## A.2 When reviewing

1. Is this the right change, in the right place?
2. Is it correct, including edge cases, concurrency, security and data safety?
3. Is it tested, and would the tests catch a regression?
4. Is it clear to someone new to this code?
5. Does it fit the codebase's conventions?
6. Are your comments labelled (issue, suggestion, question, nitpick, praise) and kind?

## A.3 Design smells to question

- A module you cannot describe by the one decision it hides (Chapter 4).
- Business rules importing database, HTTP or framework code (Chapters 9 and 11).
- The same `if` on a type or status string in several places (Chapters 8 and 10).
- A class that several different groups of people would ask to change (Chapter 9).
- A subclass that refuses or weakens a method of its parent (Chapter 9).
- A test that needs more than two or three mocks (Chapter 7).
- Two modules that import each other (Chapter 4).
- A collection API without pagination, or an unsafe request without an idempotency key (Chapter 12).

## A.4 Before changing legacy code

1. Get it running, with its tests, on your machine (Chapter 15).
2. Check whether the code is a hotspot: complex and frequently changed.
3. Pin current behaviour with characterisation or golden-master tests.
4. Break dependencies with small, mechanical, safe refactorings.
5. Change in small steps, committing on green.
6. For replacements, prefer strangler fig or branch by abstraction to a rewrite, with a parallel run where results matter.
