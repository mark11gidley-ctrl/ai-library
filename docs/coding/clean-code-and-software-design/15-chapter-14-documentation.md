# Chapter 14: Documentation


Good documentation answers the questions code cannot: why it is the way it is, how to start using it, and what you may rely on. Write the right kind of document for each reader, keep it next to the code, and test it where you can, because documentation that has drifted from the code is worse than none.

## 14.1 Four kinds of documentation

Daniele Procida's **Diátaxis** framework sorts documentation by what the reader is trying to do ([Diátaxis](https://diataxis.fr/)). Most bad documentation mixes the four kinds, so that nobody finds what they need.

| Kind | Reader's goal | Example |
| --- | --- | --- |
| Tutorial | Learn by doing, guided | “Build your first report in ten minutes” |
| How-to guide | Solve a specific problem | “How to rotate the API keys” |
| Reference | Look up exact facts | API reference, configuration options |
| Explanation | Understand why | Architecture overview, design decisions |

Reference documentation can often be generated from the code itself. Explanation is the kind most often missing, and the kind that ages best, because reasons change more slowly than details.

## 14.2 Comments: say why, not what

Code says what happens. A comment should add what the code cannot: why this approach, what was ruled out, what the reader must not change without understanding. A comment that restates the code is noise, and worse, it goes stale while the code changes.

```python
from datetime import date, timedelta

# Before: comments that repeat the code, and one that is now false.

def due_date_noisy(start):
    # add 30 to start
    d = start + timedelta(days=30)
    # if it is a weekend
    if d.weekday() >= 5:
        # move to Friday           <- the code moves to Monday
        d += timedelta(days=7 - d.weekday())
    return d


# After: names carry the "what"; the comment carries the "why".

PAYMENT_TERMS = timedelta(days=30)


def due_date(invoice_date: date) -> date:
    due = invoice_date + PAYMENT_TERMS
    # Contract clause 4.2: a due date falling on a weekend moves to the next
    # business day. Bank holidays are deliberately ignored (finance, 2026-03).
    if due.weekday() >= 5:
        due += timedelta(days=7 - due.weekday())
    return due


assert due_date(date(2026, 11, 6)) == date(2026, 12, 7)     # Sunday -> Monday
assert due_date(date(2026, 11, 10)) == date(2026, 12, 10)   # Thursday stays
assert due_date_noisy(date(2026, 11, 6)) == due_date(date(2026, 11, 6))
```

Comments worth writing:

- **Intent and constraints:** a business rule's source, a performance reason, a deliberate choice that looks like a mistake.
- **Warnings:** “not thread-safe”, “called from a signal handler: do not allocate”.
- **References:** a link to the bug report, the RFC section or the algorithm's paper.
- **TODO with an owner or ticket:** `# TODO(PAY-812): remove after the v1 API is retired`. A bare `TODO` becomes permanent.

Comments to delete: commented-out code (version control remembers it), journal comments listing who changed what (that is `git log`), and section banners that a well-named function would replace.

## 14.3 Docstrings

A **docstring** is the first statement in a module, class or function, and becomes its `__doc__` attribute, shown by `help()`, editors and documentation generators. PEP 257 sets the basic conventions: a one-line summary in the imperative mood, then a blank line and details if needed ([PEP 257](https://peps.python.org/pep-0257/)). Popular layouts for the details are the Google and NumPy styles ([Google Python Style Guide](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings); [numpydoc](https://numpydoc.readthedocs.io/en/latest/format.html)).

A docstring describes the contract: what the function does, what each parameter means beyond its type, what it returns, what it raises and any side effects. It does not describe the implementation, which can change.

Examples in a docstring can be executed by the standard library's `doctest` module, which turns documentation into tests that fail when the examples stop being true ([Python, doctest](https://docs.python.org/3/library/doctest.html)).

```python
def split_amount(total_cents: int, parts: int) -> list[int]:
    """Split an amount into nearly equal parts that add up exactly.

    Remainder cents go to the first parts, so no cent is lost or invented.

    Args:
        total_cents: Amount to split, in cents. Must not be negative.
        parts: Number of parts. Must be at least 1.

    Returns:
        A list of ``parts`` integers whose sum is ``total_cents``.

    Raises:
        ValueError: If ``parts`` is less than 1 or ``total_cents`` is negative.

    Examples:
        >>> split_amount(1000, 3)
        [334, 333, 333]
        >>> sum(split_amount(1001, 4))
        1001
    """
    if parts < 1 or total_cents < 0:
        raise ValueError("parts must be >= 1 and total_cents >= 0")
    base, remainder = divmod(total_cents, parts)
    return [base + 1 if i < remainder else base for i in range(parts)]


if __name__ == "__main__":
    import doctest
    failures, tried = doctest.testmod()
    assert failures == 0 and tried == 2, (failures, tried)
```

pytest can run doctests across a project with `pytest --doctest-modules`.

## 14.4 The README

The README is the front door of a project. A newcomer should be able to answer four questions from it within a few minutes: what is this, why would I use it, how do I install and run it, and where do I go next. A workable outline:

```markdown
# order-service

Prices and places customer orders for the web shop. Owns the `orders` and
`order_lines` tables; publishes `order_placed` events.

## Quick start
    git clone ... && cd order-service
    python -m venv .venv && . .venv/bin/activate
    pip install -e ".[dev]"
    pytest                      # all tests should pass
    python -m orders.api        # serves on http://localhost:8000

## Configuration
| Variable       | Default            | Meaning                 |
| DATABASE_URL   | sqlite:///dev.db   | Where orders are stored |

## Architecture
Ports-and-adapters layout; see docs/architecture.md and docs/adr/.

## Contributing
Run `pre-commit install`. Changes need a test and a review; see CONTRIBUTING.md.
```

Test the quick start regularly on a clean machine, or better, in continuous integration. A setup guide that does not work costs every new team member a day.

## 14.5 Architecture decision records

Chapter 11 introduced **ADRs**. Here is the shape Michael Nygard proposed ([Nygard, 2011](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)), filled in for a realistic decision. Keep ADRs short, numbered and in the repository, for example under `docs/adr/`.

```markdown
# ADR 0007: Use PostgreSQL for order data

Status: Accepted (2026-10-14). Supersedes ADR 0002.

## Context
Order volume reached 40,000 a day. SQLite write locking now delays checkout
at peak. We need concurrent writes, point-in-time recovery and JSON queries.
The team already runs PostgreSQL for the catalogue service.

## Decision
Move order data to a managed PostgreSQL 17 instance. Access stays behind the
`Orders` repository port, so only the adapter changes.

## Consequences
+ Concurrent writes; managed backups; one database technology to operate.
- Local development needs Docker for integration tests (Testcontainers).
- Migration requires a dual-write period; see the migration plan in PAY-901.
```

## 14.6 Documentation as code

Keep documentation in the same repository as the code, in plain text such as Markdown or reStructuredText, built by a tool such as Sphinx or MkDocs, and reviewed in the same pull requests ([Sphinx](https://www.sphinx-doc.org/); [MkDocs](https://www.mkdocs.org/)). Then a change that alters behaviour can update its documentation in the same commit, the reviewer can see both, and the documentation's history lives alongside the code's.

A few rules keep it current:

- **Generate what can be generated:** API reference from docstrings and type hints, HTTP reference from the OpenAPI document (Chapter 12), command-line help from the argument parser.
- **Test what can be tested:** doctests, a CI job that runs the README's quick start, and link checkers.
- **Delete what is wrong:** an outdated page actively misleads. Remove or mark it rather than leaving it to rot.
- **Write for the reader who arrives cold,** often from a search engine, in the middle of a problem. Put the answer first and the background after.

## 14.7 Exercises

1. Find ten comments in a codebase you know. Classify each as “why”, “what” or “wrong”. Rewrite or delete the “what” and “wrong” ones.
2. Add a Google-style docstring with at least two doctest examples to a function from an earlier chapter, and run it with `python -m doctest -v file.py`.
3. Write an ADR for a decision your team made in the last year that is not written down anywhere. Who did you need to ask to fill in the context?
4. Sort your project's existing documentation into the four Diátaxis kinds. Which kind is missing, and what is the first page of that kind you would write?
