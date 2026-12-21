# Chapter 1: What good code is


Good code is code that is cheap to change correctly. Correctness on the day it ships is the entry fee; what separates good code from bad is how much it costs, a month or five years later, to understand it, change it and be sure the change did not break something else.

## 1.1 Code is read far more than it is written

Every line you write will be read many times: by reviewers, by teammates fixing bugs, by you in six months with no memory of why you wrote it. Guido van Rossum put this at the centre of Python's style guide, PEP 8, which opens with the observation that code is read much more often than it is written ([PEP 8](https://peps.python.org/pep-0008/)). A design that saves the writer five minutes and costs every reader one minute is a bad trade after the fifth reading.

Reading cost has two parts. The first is the time to understand what the code does. The second, and more dangerous, is the chance of understanding it wrongly. Code that looks like it does one thing but does another causes most of the bugs that survive review.

## 1.2 Two kinds of value

Kent Beck describes software as having two kinds of value: its behaviour, what it does for users today, and its structure, how easily it can be made to do new things tomorrow ([Beck, 2023](https://www.oreilly.com/library/view/tidy-first/9781098151232/)). Users see only behaviour, so deadlines push teams to trade structure for behaviour. A little of that trade is fine. A lot of it, compounded over years, produces systems where every change takes weeks and breaks something unrelated.

Ward Cunningham named this trade **technical debt** in a 1992 experience report ([Cunningham, 1992](https://c2.com/doc/oopsla92.html)). His point was precise: shipping code that reflects your current, partial understanding is like borrowing money. It is useful, as long as you pay it back by refactoring the code as your understanding improves. Debt that is never repaid charges interest on every future change.

## 1.3 What makes code hard to change

John Ousterhout's *A Philosophy of Software Design* names three symptoms of complexity ([Ousterhout, 2021](https://web.stanford.edu/~ouster/cgi-bin/book.php)):

1. **Change amplification:** a simple change needs edits in many places.
2. **Cognitive load:** a developer must hold a lot in mind to make a change safely.
3. **Unknown unknowns:** it is not obvious which code must change, or what a change might break.

The third is the worst, because you cannot plan for it. Most techniques in this book attack one of these three. Good names and small functions cut cognitive load. Removing duplication and hiding decisions inside modules cut change amplification. Tests and clear dependencies turn unknown unknowns into known ones.

## 1.4 A first example

Here is a function of the kind found in many young codebases. It works and is tested by hand. Try to say what it does before reading on.

```python
def calc(d, t):
    r = 0
    for i in d:
        if i[2] == True:
            if t == 1:
                r = r + i[1] * i[3] * 0.9
            else:
                r = r + i[1] * i[3]
        else:
            pass
    if t == 1 and r > 100:
        r = r - 5
    return round(r, 2)

items = [("pen", 1.50, True, 10), ("ink", 8.00, False, 2), ("pad", 4.00, True, 25)]
assert calc(items, 1) == 98.5
assert calc(items, 0) == 115.0
```

It totals the in-stock items in an order. Members (`t == 1`) get 10 percent off, and a further 5 off once the discounted total passes 100. Here is the same behaviour written for a reader.

```python
from dataclasses import dataclass

MEMBER_DISCOUNT_RATE = 0.10
MEMBER_BONUS_THRESHOLD = 100.00
MEMBER_BONUS = 5.00


@dataclass(frozen=True)
class LineItem:
    name: str
    unit_price: float
    in_stock: bool
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.unit_price * self.quantity


def order_total(items: list[LineItem], is_member: bool) -> float:
    """Total of in-stock items, with member pricing applied."""
    total = sum(item.subtotal for item in items if item.in_stock)
    if is_member:
        total *= 1 - MEMBER_DISCOUNT_RATE
        if total > MEMBER_BONUS_THRESHOLD:
            total -= MEMBER_BONUS
    return round(total, 2)


items = [
    LineItem("pen", 1.50, in_stock=True, quantity=10),
    LineItem("ink", 8.00, in_stock=False, quantity=2),
    LineItem("pad", 4.00, in_stock=True, quantity=25),
]
assert order_total(items, is_member=True) == 98.5
assert order_total(items, is_member=False) == 115.0
```

Nothing clever happened. Names replaced positions (`item.quantity` instead of `i[3]`), named constants replaced magic numbers, a boolean replaced the code `t == 1`, and the dead `else: pass` went away. The second version is longer, but a reader can check it against the business rule in one pass. The first version needs a reader to rebuild the rule from the arithmetic.

One problem survives both versions: money held in binary floating point. `0.1 + 0.2` is not exactly `0.3` in floating point, so real billing code uses `decimal.Decimal` or integer cents. Chapter 2 returns to choosing types that make wrong states hard to express.

## 1.5 Can you measure it?

Partly. **Cyclomatic complexity**, introduced by Thomas McCabe in 1976, counts the independent paths through a function: roughly one plus the number of decision points ([McCabe, 1976](https://doi.org/10.1109/TSE.1976.233837)). It correlates with how many tests a function needs and, loosely, with defect rates. Tools such as Ruff's `C901` rule report it ([Ruff rules](https://docs.astral.sh/ruff/rules/complex-structure/)). Line counts, nesting depth and the number of parameters are cruder signals that point at the same thing.

Treat these numbers as smoke alarms, not grades. A function with a complexity of 25 deserves a look. A function with a complexity of 4 can still be confusing if its names lie.

The measures that matter most are about the team, not the code. The DevOps Research and Assessment (DORA) programme found that how often a team deploys, how long a change takes to reach production, how often changes fail and how fast the team recovers all improve together, and that loosely coupled architecture and good test automation predict them ([Forsgren, Humble and Kim, 2018](https://itrevolution.com/product/accelerate/)). Clean code is how you get there one change at a time.

## 1.6 Good enough is a real target

No codebase is clean everywhere, and trying to make it so is its own waste. Spend care in proportion to how often code is read and changed. A one-off data migration script can be rough. The function at the heart of your billing system cannot. Code that is about to be deleted deserves no polish at all. The rest of this book gives you tools; judgement about where to use them is yours.

## 1.7 Exercises

1. Pick a function from a project you wrote more than six months ago. Before reading it closely, write one sentence saying what you think it does. Then check. Note every place where your first guess was wrong and why.
2. In the `order_total` example, a product manager asks for a new rule: members get free shipping, worth 4.99, on orders over 50. Add it to both versions. Which was easier, and how confident are you in each change?
3. Rewrite `order_total` to use integer cents instead of floats. What changes in the function signature, and who has to change because of it?
4. List three places in a codebase you know where a single business rule is written in more than one place. For each, describe what would happen if someone changed one copy and missed the other.
