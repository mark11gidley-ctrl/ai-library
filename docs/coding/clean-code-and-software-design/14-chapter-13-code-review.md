# Chapter 13: Code review


Code review is a second person reading a change before it merges, and its biggest payoffs are shared understanding and a consistently readable codebase, more than caught bugs. Keep changes small, automate everything a machine can check, and spend human attention on design, correctness and clarity.

## 13.1 What review is for

Teams often say review is for finding defects. The research tells a fuller story. A study of code review at Microsoft found that finding defects was the top expectation, but that most review comments were about readability and maintainability, and that knowledge transfer and shared awareness of the code were major outcomes ([Bacchelli and Bird, 2013](https://doi.org/10.1109/ICSE.2013.6606617)). A later Microsoft analysis titled its findings bluntly: *Code Reviews Do Not Find Bugs*, arguing that only a small share of review comments concern functional defects ([Czerwonka, Greiler and Tilford, 2015](https://doi.org/10.1109/ICSE.2015.131)). A case study at Google found its reviews valued for education, maintaining norms and keeping changes understandable, with most changes small and most reviews completed within hours ([Sadowski et al., 2018](https://doi.org/10.1145/3183519.3183525)).

So treat review as four things at once: a check that the change is correct and well designed, a way to keep the codebase consistent, a way to spread knowledge so no part of the system has only one person who understands it, and a mentoring channel in both directions.

## 13.2 For authors: make the change easy to review

- **Keep it small.** A reviewer can hold a 100-line change in their head; a 2,000-line change gets skimmed. Google's public guidance asks for small, self-contained changes for exactly this reason ([Google Engineering Practices, small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html)). Split refactoring from behaviour changes (Chapter 8), and split large features into steps behind a feature flag if needed.
- **Explain why.** The description says what problem the change solves, how, what alternatives you rejected, and how you tested it. The diff shows what changed; only you can say why.
- **Review it yourself first.** Read your own diff as a reviewer would, before asking anyone. You will catch the debug print, the leftover TODO and the unclear name.
- **Make the machines pass first.** Formatter, linter, type checker and tests should be green before a human looks.
- **Point at what matters.** “The interesting part is the retry logic in `client.py`; the rest is renaming” saves the reviewer time and focuses attention.

## 13.3 For reviewers: what to look for

Review in priority order. Do not spend your attention on what a tool could have caught.

1. **Is this the right change?** Does it solve the stated problem? Is there a simpler approach? Does it belong in this part of the system?
2. **Is it correct?** Edge cases, error handling, concurrency, security (input validation, injection, secrets in code, authorisation checks), and data that could be lost or corrupted.
3. **Is it tested?** Do tests cover the new behaviour and the failure paths, and would they fail if the code were wrong?
4. **Is it clear?** Would a new team member understand it? Are names honest? Is anything surprising left unexplained?
5. **Does it fit?** Consistency with the codebase's existing patterns, unless the change is deliberately improving them.

Google's reviewer guide states the standard well: approve a change once it definitely improves the overall health of the code, even if it is not perfect ([Google Engineering Practices, the standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html)). Waiting for perfection slows everyone down and discourages small improvements.

**Respond quickly.** A change waiting days for review blocks its author, grows stale and invites conflicts. Google's guidance is to respond within one business day at most ([Google Engineering Practices, speed of code reviews](https://google.github.io/eng-practices/review/reviewer/speed.html)).

## 13.4 Writing review comments

How a comment is written decides whether it helps. Review the code, not the person, and make the weight of each comment clear. **Conventional Comments** proposes a small set of labels for that purpose ([Conventional Comments](https://conventionalcomments.org/)):

- **issue:** something that must change before merging, with the reason.
- **suggestion:** a proposed improvement the author may decline.
- **question:** you do not understand something; often the answer belongs in the code as a better name or comment.
- **nitpick:** trivial and optional. Better still, make a tool enforce it.
- **praise:** something done well. Say so; it teaches as much as criticism does.

Compare two comments on the same line.

> “This is wrong.”

> “issue: if `items` is empty this divides by zero, because `len(items)` is 0. Could we return 0.0 early, and add a test for the empty case?”

The second says what is wrong, why, and a way forward. Ask questions instead of issuing commands when you might be missing context. When a thread goes back and forth more than twice, talk in person or on a call, then record the outcome in the review.

## 13.5 A small review, start to finish

Here is a change submitted for review: a function that summarises response times for a monitoring dashboard.

```python
def stats(times):
    times.sort()
    avg = sum(times) / len(times)
    p95 = times[int(len(times) * 0.95)]
    return {"avg": avg, "p95": p95, "max": times[-1]}


assert stats([100, 300, 200]) == {"avg": 200.0, "p95": 300, "max": 300}
```

The review raised four points:

- **issue:** `times.sort()` sorts the caller's list in place, a hidden side effect (Chapter 3). Use `sorted(times)`.
- **issue:** an empty list raises `ZeroDivisionError`. A dashboard with no traffic in a minute is normal, not exceptional; return `None` values or raise a clear error, and test it.
- **question:** is `int(len * 0.95)` the percentile definition we want? For 20 values it picks the largest one, not the 19th. The standard library's `statistics.quantiles` documents its method ([Python, statistics.quantiles](https://docs.python.org/3/library/statistics.html#statistics.quantiles)).
- **suggestion:** a name such as `latency_summary` and a typed result would say what this is.

The revised change, with tests for each point:

```python
import statistics
from dataclasses import dataclass


@dataclass(frozen=True)
class LatencySummary:
    mean_ms: float
    p95_ms: float
    max_ms: float


def latency_summary(times_ms: list[float]) -> LatencySummary | None:
    """Summary of response times, or None when there were no requests."""
    if not times_ms:
        return None
    ordered = sorted(times_ms)
    p95 = statistics.quantiles(ordered, n=100, method="inclusive")[94] if len(ordered) > 1 else ordered[0]
    return LatencySummary(statistics.fmean(ordered), p95, ordered[-1])


samples = [100.0, 300.0, 200.0]
summary = latency_summary(samples)
assert samples == [100.0, 300.0, 200.0]                  # caller's list untouched
assert summary == LatencySummary(mean_ms=200.0, p95_ms=290.0, max_ms=300.0)
assert latency_summary([]) is None
assert latency_summary([42.0]) == LatencySummary(42.0, 42.0, 42.0)
assert latency_summary([float(n) for n in range(1, 21)]).p95_ms == 19.05
```

Every comment led to a test. That is a good sign in a review: the discussion produced knowledge the codebase now keeps.

## 13.6 Automate the boring parts

Anything a tool can check reliably should never appear in a human review comment. A typical Python project runs these on every change, locally through **pre-commit** hooks and again in continuous integration ([pre-commit](https://pre-commit.com/)):

| Check | Example tools |
| --- | --- |
| Formatting | Ruff formatter, Black |
| Linting and common bugs | Ruff, Pylint |
| Types | mypy, Pyright |
| Tests and coverage | pytest, coverage.py |
| Security | Bandit, pip-audit, secret scanners |
| Dependency updates | Dependabot, Renovate |

AI review assistants, which became common in 2024 to 2026, can flag likely bugs and summarise large diffs. Treat their comments like a linter's: useful prompts to check, not a substitute for a human who understands the system's purpose and owns the decision to merge.

## 13.7 Review culture

Review works when people feel safe both giving and receiving it. Some habits help: everyone's code is reviewed, including the most senior engineers'; reviewers explain their reasoning; authors treat comments as information, not attacks; and the team writes down its conventions (a style guide, a definition of done) so reviews argue about substance, not taste. A good review leaves the author knowing more and the code better than either would have alone.

## 13.8 Exercises

1. Take a recent pull request of yours over 400 lines. Show how you could have split it into three or more independently reviewable changes.
2. Rewrite these comments to be specific and kind: “Why would you do it like this?”, “Bad name.”, “Needs tests.”
3. Write a pre-commit configuration that runs a formatter, a linter and the fast unit tests. Time how long it takes and decide what belongs in pre-commit versus continuous integration.
4. Review the `latency_summary` revision yourself. Find one more thing you would comment on, label it, and write the comment.
