# Chapter 9: Prompting for code


Code prompts succeed when they give the model the same things a new engineer would need: the language and versions, the relevant code, the exact error, the conventions to follow and a way to check the result. The best single habit is to define “done” as passing tests you can run.

## 9.1 Give the technical context

A model will write plausible code for whatever environment it imagines. Tell it the real one:

- **Language and versions:** “Python 3.12, Django 5.1, PostgreSQL 16.”
- **Constraints:** “No new dependencies.” “Must run on a Raspberry Pi 4.” “Keep the public API unchanged.”
- **Conventions:** naming, error handling, logging, test framework, formatting tools.
- **The relevant code:** the function to change, the types it uses, the caller, and an example of similar code in the project that shows the house style.

In coding tools and agents, much of this lives in a repository instructions file that the tool loads automatically (for example `CLAUDE.md` or `AGENTS.md`). Keep that file short and factual: build and test commands, project layout, conventions and known pitfalls.

## 9.2 Specify behaviour, not just a feature name

“Add caching” leaves every important decision to the model. A precise request says what is cached, for how long, how it is invalidated, what happens on failure and how to test it. Better still, give the interface and the tests:

```text
Implement get_exchange_rate(base: str, quote: str) -> Decimal in
rates/service.py.

Behaviour:
- Fetch from the existing RatesClient.
- Cache results in memory for 10 minutes per (base, quote) pair.
- If the client raises RatesUnavailable and a cached value exists that
  is less than 24 hours old, return it and log a warning.
- Otherwise re-raise.

Write pytest tests covering: cache hit, cache expiry, fallback to stale
value, and failure with no cached value. Use the existing fake clock in
tests/helpers.py rather than sleeping.
```

## 9.3 Debugging prompts

Give the model what you would give a colleague at your desk:

1. What you expected to happen.
2. What actually happened, with the **full** error message and stack trace (not a paraphrase).
3. The code involved and how to reproduce the problem.
4. What you have already tried.

Then ask it to diagnose before fixing: “Explain the most likely root cause and how you would confirm it, then propose a fix.” This avoids the common failure where the model patches the symptom (catching and ignoring an exception) instead of the cause.

## 9.4 Plan, then change, then check

For larger changes:

1. **Ask for a plan first.** “Before writing code, list the files you will change and why.” Review it; a wrong plan is cheap to fix and expensive to implement.
2. **Change one thing at a time.** Small diffs are easier to review and to roll back.
3. **Verify with tests.** Ask the model to run the tests (in an agent) or to tell you exactly how to run them. Ask for a test that fails before the fix and passes after.
4. **Watch for test tampering.** Instruct models not to modify tests to make them pass (Chapter 8), and check diffs for it.

## 9.5 Reviewing model-written code

Treat generated code like a pull request from a fast, well-read colleague who has never seen your codebase. Common problems to check for:

| Problem | What to look for |
| --- | --- |
| Invented APIs | Functions, parameters or packages that do not exist; verify against docs, or have the agent run the code |
| Outdated patterns | Deprecated library calls from older training data; state versions in the prompt |
| Silent error handling | Broad `except` blocks that hide failures |
| Security issues | SQL built from strings, unsanitized input, secrets in code, over-broad permissions |
| Over-engineering | Extra abstractions, configuration or files nobody asked for |
| Hard-coding to the tests | Logic that special-cases test inputs instead of solving the general problem |

A useful instruction against the last two: “Write a general solution that works for all valid inputs, not just the test cases. Keep it as simple as the requirements allow.”

## 9.6 Prompts for code review

Models are good reviewers when given a focus. “Review this diff” yields a mix of nitpicks and real issues. A focused prompt yields fewer, more useful findings:

```text
Review the diff below for correctness bugs and security problems only.
Ignore style. For each finding give: file and line, what is wrong, a
concrete input or scenario that triggers it, and a suggested fix.
If you find nothing serious, say so; do not invent findings.
```

## Worked example: a debugging request

**Before.**

```text
My code doesn't work, can you fix it?

[200 lines of code]
```

The model guesses at three possible problems, rewrites half the file in a different style and introduces a new bug.

**After.**

```text
Python 3.11, pandas 2.2.

Expected: monthly_totals() returns one row per month for 2025.
Actual: December is missing. No error is raised.

Repro: run python report.py with data/sales_2025.csv (sample of the
last 5 rows below).

<code file="report.py">
[the 25-line function]
</code>

<sample_data>
[5 rows]
</sample_data>

I checked that the CSV contains December rows. Explain the root cause
first, then give the smallest fix. Keep the rest of the function as is.
```

The revision narrows the code to the function involved, states expected versus actual behaviour, gives data to reproduce it, rules out one cause, and asks for diagnosis first and a minimal change.

## Exercises

**9.1** Rewrite “Make the upload endpoint more secure” into a precise request.

**9.2** A model’s fix wraps the failing line in `try/except: pass`. What did the prompt probably lack, and what would you add?

**9.3** List five facts you would put in a repository instructions file for a small web app.
