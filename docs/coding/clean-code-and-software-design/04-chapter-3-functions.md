# Chapter 3: Functions


A good function does one job at one level of detail, takes few inputs, and makes any side effects obvious from its name. Functions are where most reading happens, so most of the gains in readability come from shaping them well.

## 3.1 One job, one level of abstraction

“A function should do one thing” is the most quoted rule in this area and the hardest to apply, because “one thing” depends on how far you zoom out. A more usable test: **every statement in a function should sit at the same level of abstraction**. A function that mixes a business decision (“refund if within 30 days”) with byte-level details (“strip the BOM and split on commas”) makes the reader switch levels on every line.

Here is a report function that mixes four levels.

```python
import csv
import io


def monthly_report(raw_csv: str) -> str:
    rows = list(csv.DictReader(io.StringIO(raw_csv.lstrip("\ufeff"))))
    totals: dict[str, float] = {}
    for row in rows:
        if row["status"] != "refunded":
            month = row["date"][:7]
            totals[month] = totals.get(month, 0.0) + float(row["amount"])
    lines = ["month,total"]
    for month in sorted(totals):
        lines.append(f"{month},{totals[month]:.2f}")
    return "\n".join(lines)


DATA = "\ufeffdate,amount,status\n2026-01-03,10.00,paid\n2026-01-20,5.50,refunded\n2026-02-01,7.25,paid\n"
assert monthly_report(DATA) == "month,total\n2026-01,10.00\n2026-02,7.25"
```

After extracting functions, the top-level function reads like the sentence you would use to describe it: parse the sales, keep the ones that count, total them by month, format the result.

```python
import csv
import io
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Sale:
    date: str
    amount: float
    status: str


def monthly_report(raw_csv: str) -> str:
    sales = parse_sales(raw_csv)
    counted = [sale for sale in sales if sale.status != "refunded"]
    return format_totals(totals_by_month(counted))


def parse_sales(raw_csv: str) -> list[Sale]:
    reader = csv.DictReader(io.StringIO(raw_csv.lstrip("\ufeff")))
    return [Sale(row["date"], float(row["amount"]), row["status"]) for row in reader]


def totals_by_month(sales: list[Sale]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for sale in sales:
        totals[sale.date[:7]] += sale.amount
    return dict(totals)


def format_totals(totals: dict[str, float]) -> str:
    lines = ["month,total"] + [f"{month},{totals[month]:.2f}" for month in sorted(totals)]
    return "\n".join(lines)


DATA = "\ufeffdate,amount,status\n2026-01-03,10.00,paid\n2026-01-20,5.50,refunded\n2026-02-01,7.25,paid\n"
assert monthly_report(DATA) == "month,total\n2026-01,10.00\n2026-02,7.25"
assert totals_by_month([Sale("2026-03-01", 2.0, "paid")] * 3) == {"2026-03": 6.0}
```

The payoff is not only reading. Each piece can now be tested alone, `parse_sales` can be reused by other reports, and a change to the output format touches one small function.

## 3.2 How long should a function be?

Authors disagree, and the disagreement is useful. Robert C. Martin argues for very small functions, often under ten lines ([Martin, 2008](https://www.oreilly.com/library/view/clean-code-a/9780136083238/)). John Ousterhout argues that splitting a function into many tiny pieces can make code worse, because the reader must now jump between functions whose interfaces are almost as complex as their bodies. He prefers **deep** functions and modules: a simple interface hiding a lot of work ([Ousterhout, 2021](https://web.stanford.edu/~ouster/cgi-bin/book.php)).

Both are right about the failure they are warning against. A useful middle rule: extract a function when the extracted piece has a name that is clearer than its body, or when you need to test or reuse it on its own. Do not extract a piece whose best name is a paraphrase of its one line, and do not extract pieces that must always be read together to make sense.

## 3.3 Parameters

Every parameter is something a caller must understand and get right. Fewer is better, and some kinds are worse than others.

**Boolean flag arguments** are a warning sign. `render(page, True)` hides what `True` means, and a flag often means the function does two things. Either split it into two functions, or force the caller to name the flag. In Python, parameters after a bare `*` must be passed by keyword.

```python
def export(rows: list[dict], *, include_header: bool = True, delimiter: str = ",") -> str:
    keys = list(rows[0]) if rows else []
    lines = [delimiter.join(keys)] if include_header else []
    lines += [delimiter.join(str(row[key]) for key in keys) for row in rows]
    return "\n".join(lines)


rows = [{"id": 1, "name": "Ada"}]
assert export(rows, include_header=False) == "1,Ada"
try:
    export(rows, False)            # positional flag is rejected
except TypeError:
    pass
else:
    raise AssertionError("expected TypeError")
```

**Long parameter lists** usually hide a missing concept. If `book_room(start, end, room, guest_name, guest_email, guest_phone)` keeps travelling with the same three guest fields, introduce a `Guest` object (this refactoring is called *Introduce Parameter Object*, Chapter 8).

**Mutable default arguments** are a classic Python bug. A default value is evaluated once, when the function is defined, so a default list is shared between calls.

```python
def add_tag_buggy(tag, tags=[]):
    tags.append(tag)
    return tags


assert add_tag_buggy("a") == ["a"]
assert add_tag_buggy("b") == ["a", "b"]     # surprise: state leaked between calls


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    tags = [] if tags is None else list(tags)
    tags.append(tag)
    return tags


assert add_tag("a") == ["a"]
assert add_tag("b") == ["b"]
```

The Python tutorial documents this behaviour ([Python tutorial, default argument values](https://docs.python.org/3/tutorial/controlflow.html#default-argument-values)). Linters such as Ruff flag it (rule `B006`).

## 3.4 Side effects and command-query separation

A **pure function** returns a value computed only from its inputs and changes nothing else. Pure functions are the easiest code to test, reuse and reason about, because calling one twice with the same input gives the same answer and breaks nothing.

Real programs must have side effects: they write files, send email and update databases. The aim is not to remove side effects but to make them visible and keep them at the edges. Bertrand Meyer's **command-query separation** principle helps: a function should either change state (a command) or answer a question (a query), not both ([Meyer, 1997](https://bertrandmeyer.com/OOSC2/)). A method called `get_user` that also updates a `last_seen` timestamp will surprise someone, probably during an incident.

A practical pattern is the **functional core, imperative shell**: put decisions in pure functions, and keep the code that talks to the outside world thin and dull ([Bernhardt, 2012](https://www.destroyallsoftware.com/screencasts/catalog/functional-core-imperative-shell)).

```python
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Subscription:
    email: str
    renews_on: date


def due_reminders(subs: list[Subscription], today: date, days_ahead: int = 7) -> list[str]:
    """Pure: decides who to remind. Easy to test with any date."""
    return [s.email for s in subs if 0 <= (s.renews_on - today).days <= days_ahead]


def send_reminders(subs: list[Subscription], mailer) -> int:
    """Shell: reads the clock and does the I/O; no decisions of its own."""
    emails = due_reminders(subs, date.today())
    for email in emails:
        mailer.send(email, "Your subscription renews soon")
    return len(emails)


subs = [Subscription("a@x.io", date(2026, 12, 25)), Subscription("b@x.io", date(2027, 3, 1))]
assert due_reminders(subs, today=date(2026, 12, 21)) == ["a@x.io"]
```

Notice that `due_reminders` takes `today` as a parameter instead of calling `date.today()` itself. Passing in the clock is what makes the decision testable for any date, including leap days and year ends.

## 3.5 Guard clauses instead of nesting

Deep nesting forces the reader to keep a stack of conditions in mind. Handle the special cases first and return early, so the main path runs down the left margin.

```python
def shipping_cost_nested(order) -> float:
    if order["country"] == "GB":
        if order["weight_kg"] <= 30:
            if order["total"] >= 50:
                return 0.0
            else:
                return 4.99
        else:
            raise ValueError("too heavy")
    else:
        raise ValueError("domestic orders only")


def shipping_cost(order) -> float:
    if order["country"] != "GB":
        raise ValueError("domestic orders only")
    if order["weight_kg"] > 30:
        raise ValueError("too heavy")
    if order["total"] >= 50:
        return 0.0
    return 4.99


for o in [{"country": "GB", "weight_kg": 2, "total": 60}, {"country": "GB", "weight_kg": 2, "total": 10}]:
    assert shipping_cost(o) == shipping_cost_nested(o)
```

Some older style guides required a single `return` per function. That rule came from languages where an early return could skip cleanup code. Python's `with` statement and `try/finally` handle cleanup, so the rule no longer pays for itself.

## 3.6 Return values

- **Return one kind of thing.** A function that returns a list, or `None`, or sometimes a string error message, makes every caller check all three. Return an empty list instead of `None` when there are no results, and raise an exception for errors (Chapter 5).
- **Prefer returning new values to mutating arguments.** A caller who passes a list into `normalise(names)` does not expect it to change. If you must mutate, say so in the name: `sort_in_place`.
- **Return a small typed object instead of a long tuple.** `return user, True, 3` forces callers to remember positions. A `NamedTuple` or frozen `dataclass` names them.

## 3.7 Exercises

1. Take the nested `shipping_cost_nested` and add a rule: orders over 100 ship free even above 30 kg. Now add the same rule to the guard-clause version. Compare the two diffs.
2. Find a function in your code that reads the clock, a random number generator or an environment variable in the middle of its logic. Refactor it so those values are passed in, and write a test that was impossible before.
3. Write a function `paginate(items, *, page, per_page)` that returns a typed object containing the page's items, the total number of pages and whether there is a next page. Decide and document what happens when `page` is out of range.
4. The original `monthly_report` and the refactored one behave the same. Write three tests that would catch a regression in each extracted function. Which tests would have been hard to write against the original?
