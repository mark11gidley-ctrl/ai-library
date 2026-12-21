# Chapter 8: Refactoring


Refactoring is changing the structure of code without changing what it does, in small steps, with the tests passing after every step. It is how a codebase keeps its cost of change low as it grows, and it is a daily habit, not a project.

## 8.1 What refactoring is, and is not

Martin Fowler's definition is precise: a refactoring is “a change made to the internal structure of software to make it easier to understand and cheaper to modify without changing its observable behavior” ([Fowler, 2018](https://martinfowler.com/books/refactoring.html)). Two things follow.

- **Refactoring is not rewriting.** If the behaviour changes, or the code is broken for a day, it is not refactoring. Each step is small enough to keep everything working.
- **Refactoring needs tests.** Without tests, you cannot know that behaviour stayed the same. On untested code, write tests first (Section 8.5 and Chapter 15).

Keep refactoring and behaviour changes in separate commits. A reviewer can check a pure refactoring quickly (“does this change anything?”) and a pure feature change clearly (“is this the right behaviour?”). Mixed together, both checks get harder. Kent Beck's *Tidy First?* argues for exactly this separation of small structural “tidyings” from behaviour changes ([Beck, 2023](https://www.oreilly.com/library/view/tidy-first/9781098151232/)).

## 8.2 When to refactor

- **Before a change:** “make the change easy, then make the easy change”, in Kent Beck's phrase. If a feature is awkward to add, first reshape the code so it fits naturally, then add it. This is **preparatory refactoring**.
- **While reading:** when you finally understand a confusing function, put that understanding into the code with a better name or an extracted function, so the next reader does not have to rebuild it.
- **On the third repetition:** the **rule of three** says tolerate duplication once, wince at it twice, and remove it the third time, when you can see what really varies ([Fowler, 2018](https://martinfowler.com/books/refactoring.html)).

Do not refactor code you are not changing and nobody reads, or code about to be deleted. Do not refactor without tests on code where a mistake would be costly.

## 8.3 Code smells

A **code smell** is a surface sign that often, not always, points to a deeper design problem. Fowler and Beck's catalogue gave them memorable names ([Fowler, 2018](https://martinfowler.com/books/refactoring.html)). These are the ones you will meet most.

| Smell | What you see | Usual refactorings |
| --- | --- | --- |
| Mysterious name | You must read the body to know what it does | Rename |
| Duplicated code | The same logic in several places | Extract Function, Pull Up Method |
| Long function | Scrolling, comments over blocks | Extract Function, Split Phase |
| Long parameter list | Many arguments, often travelling together | Introduce Parameter Object |
| Feature envy | A function uses another object's data more than its own | Move Function |
| Data clumps | The same few fields appear together everywhere | Extract Class |
| Primitive obsession | Strings and ints standing for money, codes, ranges | Replace Primitive with Object |
| Repeated switches | The same `if`/`match` on a type code in many places | Replace Conditional with Polymorphism |
| Shotgun surgery | One change needs edits in many modules | Move Function, Combine into Class |
| Divergent change | One module changes for many unrelated reasons | Split Phase, Extract Class |
| Speculative generality | Hooks and parameters “in case we need them” | Inline, Remove Dead Code |

## 8.4 A worked refactoring

Here is a function that bills members of a climbing gym. It works, and a test suite pins its behaviour down. We will refactor it in small steps, running the tests after each.

```python
# file: billing_v0.py
def bill(member, visits):
    total = 0
    lines = []
    for v in visits:
        if member["plan"] == "basic":
            cost = 12
            if v["hours"] > 2:
                cost += (v["hours"] - 2) * 4
        elif member["plan"] == "student":
            cost = 8
            if v["hours"] > 2:
                cost += (v["hours"] - 2) * 3
        elif member["plan"] == "unlimited":
            cost = 0
        else:
            raise ValueError("bad plan")
        if v["guest"]:
            cost += 10
        total += cost
        lines.append(f"{v['date']}: {cost:.2f}")
    if member["plan"] == "unlimited":
        total += 60
        lines.append(f"monthly fee: {60:.2f}")
    lines.append(f"total: {total:.2f}")
    return "\n".join(lines)
```

The tests are **characterisation tests**: they record what the code does today, so any accidental change shows up ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)). The module name is a parameter so the same tests run against each version.

```python
# file: test_billing.py
import importlib

import pytest

VISITS = [
    {"date": "2026-11-02", "hours": 1, "guest": False},
    {"date": "2026-11-09", "hours": 3, "guest": True},
    {"date": "2026-11-16", "hours": 4, "guest": False},
]

EXPECTED = {
    "basic": "2026-11-02: 12.00\n2026-11-09: 26.00\n2026-11-16: 20.00\ntotal: 58.00",
    "student": "2026-11-02: 8.00\n2026-11-09: 21.00\n2026-11-16: 14.00\ntotal: 43.00",
    "unlimited": "2026-11-02: 0.00\n2026-11-09: 10.00\n2026-11-16: 0.00\nmonthly fee: 60.00\ntotal: 70.00",
}


@pytest.fixture(params=["billing_v0", "billing_v1"])
def billing(request):
    return importlib.import_module(request.param)


@pytest.mark.parametrize("plan", sorted(EXPECTED))
def test_statement_is_unchanged(billing, plan):
    assert billing.bill({"plan": plan}, VISITS) == EXPECTED[plan]


def test_unknown_plan_is_rejected(billing):
    with pytest.raises(ValueError):
        billing.bill({"plan": "platinum"}, VISITS)
```

The smells: a long function, a repeated switch on `plan` (it appears twice), magic numbers, and calculation mixed with formatting. The steps, each followed by a green test run, were:

1. **Extract Function:** move the per-visit price into `visit_cost(plan, visit)`.
2. **Replace Primitive with Object:** describe each plan as data (`Plan` with a base price, included hours, hourly rate and monthly fee) instead of branching on a string.
3. **Replace Conditional with lookup:** a dictionary from plan name to `Plan`, which also gives one place to reject unknown plans.
4. **Split Phase:** compute a list of priced lines first, then format them, so calculation and presentation can change separately.
5. **Rename** the remaining short names.

```python
# file: billing_v1.py
from dataclasses import dataclass

GUEST_FEE = 10


@dataclass(frozen=True)
class Plan:
    base_price: float
    included_hours: int
    extra_hour_rate: float
    monthly_fee: float = 0

    def visit_cost(self, hours: int, with_guest: bool) -> float:
        extra_hours = max(0, hours - self.included_hours)
        guest = GUEST_FEE if with_guest else 0
        return self.base_price + extra_hours * self.extra_hour_rate + guest


PLANS = {
    "basic": Plan(base_price=12, included_hours=2, extra_hour_rate=4),
    "student": Plan(base_price=8, included_hours=2, extra_hour_rate=3),
    "unlimited": Plan(base_price=0, included_hours=0, extra_hour_rate=0, monthly_fee=60),
}


def bill(member: dict, visits: list[dict]) -> str:
    charges = price_visits(plan_for(member), visits)
    return format_statement(charges)


def plan_for(member: dict) -> Plan:
    try:
        return PLANS[member["plan"]]
    except KeyError:
        raise ValueError(f"unknown plan: {member['plan']!r}") from None


def price_visits(plan: Plan, visits: list[dict]) -> list[tuple[str, float]]:
    charges = [(v["date"], plan.visit_cost(v["hours"], v["guest"])) for v in visits]
    if plan.monthly_fee:
        charges.append(("monthly fee", plan.monthly_fee))
    return charges


def format_statement(charges: list[tuple[str, float]]) -> str:
    lines = [f"{label}: {amount:.2f}" for label, amount in charges]
    lines.append(f"total: {sum(amount for _, amount in charges):.2f}")
    return "\n".join(lines)
```

Adding a new plan is now one line of data. Adding an HTML statement is one new function beside `format_statement`. Neither change touches the pricing rules. Note what we did *not* do: we did not invent a class hierarchy with a `BasicPlan` and a `StudentPlan`, because the plans differ only in numbers. Polymorphism earns its place when the variants differ in behaviour, not just in parameters (Chapter 10 shows that case with the Strategy pattern).

## 8.5 Safe steps on code without tests

When code has no tests and is hard to test, you need a few refactorings safe enough to do without them, purely to make tests possible. Feathers calls the places where you can change behaviour without editing the code itself **seams** ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)). The most common moves:

- **Extract a pure function** from the middle of a long, untestable one, using your editor's automated extraction, and test the pure part.
- **Parameterise a dependency:** turn a hard-coded `datetime.now()`, `open()` or `requests.get()` into a parameter with the old behaviour as its default, so tests can pass a fake.
- **Wrap a global or a singleton** in a small function you can replace in tests.

Chapter 15 returns to legacy code at larger scale.

## 8.6 Let tools do the mechanical part

Modern editors perform rename, extract variable, extract function, inline and move automatically, updating every reference. PyCharm and VS Code with Pylance, or the `rope` library, do this for Python. Automated refactorings are safer than hand edits because the tool proves each reference is updated, though in a dynamic language like Python it can still miss uses through strings or `getattr`, so run the tests anyway.

Commit after each successful small step. If a step goes wrong, `git restore` takes you back to the last green state in seconds, which is far cheaper than debugging a half-finished change (the Git book in this series covers this workflow).

## 8.7 Exercises

1. Add a “family” plan to `billing_v1`: 20 per visit, 3 included hours, 5 per extra hour, guests free. What had to change? Now try adding it to `billing_v0`.
2. The statement must also be available as JSON. Add `format_statement_json` and a test, without touching `price_visits`.
3. Find a function in your own code with a repeated `if` on a type or status string. Decide whether the variants differ in data or in behaviour, and refactor to a lookup table or to polymorphism accordingly.
4. Pick one smell from the table in Section 8.3 that you have seen in real code. Write the before and after versions and a test that stays green across the change.
