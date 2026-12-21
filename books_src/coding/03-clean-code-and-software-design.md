# Clean Code and Software Design: A Practical Guide in Python

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches you to write code that other people, and your future self, can read, test and change safely. It covers the craft at three scales: the line and the function, the module and the class, and the system. Each chapter shows working code before and after a change, explains why the change helps, and ends with exercises.

### Who it is for

It is for programmers who can already make things work and now want them to stay working as they grow. You should be comfortable writing Python functions, classes and modules. If you are not there yet, start with the programming fundamentals book in this Coding series and come back. Students, self-taught developers, researchers whose scripts have turned into software, and engineers joining a team with a large codebase will all find their problems here.

### What “clean” means in this book

Clean code is not a style or a set of rules to obey. It is code whose cost of change stays low. Every chapter returns to four habits that keep it low.

1. **Write for the reader.** Code is read many more times than it is written. Names, structure and comments exist to make the next reading fast and correct (Chapters 2 to 4 and 14).
2. **Make change safe before you make it.** Tests are what let you change code with confidence. Without them, every edit is a gamble (Chapters 6 to 8).
3. **Manage dependencies on purpose.** Most design advice, from SOLID to layered architecture, is advice about which code may know about which other code (Chapters 9 to 12).
4. **Improve in small steps.** Large rewrites usually fail. Small, reversible, reviewed changes add up (Chapters 8, 13 and 15).

The book treats rules of thumb as rules of thumb. When well-known authors disagree, for example on how short a function should be, the text says so and gives you the trade-off rather than a verdict.

### How the book is organised

- **Part I, Code that reads well (Chapters 1 to 5):** what good code is, naming, functions, modules and classes, and error handling.
- **Part II, Code you can change safely (Chapters 6 to 8):** unit testing, integration testing and test-driven development, and refactoring.
- **Part III, Design (Chapters 9 to 12):** design principles, design patterns, architecture and API design.
- **Part IV, Working with people and large codebases (Chapters 13 to 15):** code review, documentation, and legacy and large codebases.
- **Appendices:** review checklists, answers to selected exercises, a glossary, references and notes on how the code was checked.

Read Part I and Part II in order. After that, chapters stand alone, and you can jump to whatever your current project needs.

### How to use the code

The examples are in Python unless a point is clearer in another language. A few short examples use TypeScript, Java and Go to show how the same idea looks with a different type system. Every Python example uses only the standard library, pytest and Hypothesis, so it runs offline. Install the two libraries with `pip install pytest hypothesis`.

Every code block in this book was executed. Python blocks ran under Python 3.13.18 with pytest 9.1.1 and Hypothesis 6.177.1 on 2026-12-21. TypeScript blocks ran under Node.js 22.24 with type stripping, Java blocks under the JDK's single-file launcher and Go blocks under Go 1.27.5. Examples end in `assert` statements or are pytest test files, so “it ran” means its checks passed. A few blocks are deliberately incomplete, such as a fragment of a larger file. Each of those starts with the comment `# not run`. Appendix E lists the counts.

### Where this book sits in the series

This is the third of five general coding books. The others cover programming fundamentals with Python; data structures and algorithms; Git, the command line and developer tools; and how computers work, taught with C. This book assumes the fundamentals, and points to the others where they go deeper: to the algorithms book on performance, to the tools book on version control and continuous integration, and to the C book on memory and what happens under the interpreter.

### A note on sources

The ideas here come from decades of practice and a smaller body of research. Appendix D lists every book, paper and standard cited, with links. Where a claim rests on one author's experience rather than on evidence, the text says so.

## Chapter 1: What good code is

Good code is code that is cheap to change correctly. Correctness on the day it ships is the entry fee; what separates good code from bad is how much it costs, a month or five years later, to understand it, change it and be sure the change did not break something else.

### 1.1 Code is read far more than it is written

Every line you write will be read many times: by reviewers, by teammates fixing bugs, by you in six months with no memory of why you wrote it. Guido van Rossum put this at the centre of Python's style guide, PEP 8, which opens with the observation that code is read much more often than it is written ([PEP 8](https://peps.python.org/pep-0008/)). A design that saves the writer five minutes and costs every reader one minute is a bad trade after the fifth reading.

Reading cost has two parts. The first is the time to understand what the code does. The second, and more dangerous, is the chance of understanding it wrongly. Code that looks like it does one thing but does another causes most of the bugs that survive review.

### 1.2 Two kinds of value

Kent Beck describes software as having two kinds of value: its behaviour, what it does for users today, and its structure, how easily it can be made to do new things tomorrow ([Beck, 2023](https://www.oreilly.com/library/view/tidy-first/9781098151232/)). Users see only behaviour, so deadlines push teams to trade structure for behaviour. A little of that trade is fine. A lot of it, compounded over years, produces systems where every change takes weeks and breaks something unrelated.

Ward Cunningham named this trade **technical debt** in a 1992 experience report ([Cunningham, 1992](https://c2.com/doc/oopsla92.html)). His point was precise: shipping code that reflects your current, partial understanding is like borrowing money. It is useful, as long as you pay it back by refactoring the code as your understanding improves. Debt that is never repaid charges interest on every future change.

### 1.3 What makes code hard to change

John Ousterhout's *A Philosophy of Software Design* names three symptoms of complexity ([Ousterhout, 2021](https://web.stanford.edu/~ouster/cgi-bin/book.php)):

1. **Change amplification:** a simple change needs edits in many places.
2. **Cognitive load:** a developer must hold a lot in mind to make a change safely.
3. **Unknown unknowns:** it is not obvious which code must change, or what a change might break.

The third is the worst, because you cannot plan for it. Most techniques in this book attack one of these three. Good names and small functions cut cognitive load. Removing duplication and hiding decisions inside modules cut change amplification. Tests and clear dependencies turn unknown unknowns into known ones.

### 1.4 A first example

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

### 1.5 Can you measure it?

Partly. **Cyclomatic complexity**, introduced by Thomas McCabe in 1976, counts the independent paths through a function: roughly one plus the number of decision points ([McCabe, 1976](https://doi.org/10.1109/TSE.1976.233837)). It correlates with how many tests a function needs and, loosely, with defect rates. Tools such as Ruff's `C901` rule report it ([Ruff rules](https://docs.astral.sh/ruff/rules/complex-structure/)). Line counts, nesting depth and the number of parameters are cruder signals that point at the same thing.

Treat these numbers as smoke alarms, not grades. A function with a complexity of 25 deserves a look. A function with a complexity of 4 can still be confusing if its names lie.

The measures that matter most are about the team, not the code. The DevOps Research and Assessment (DORA) programme found that how often a team deploys, how long a change takes to reach production, how often changes fail and how fast the team recovers all improve together, and that loosely coupled architecture and good test automation predict them ([Forsgren, Humble and Kim, 2018](https://itrevolution.com/product/accelerate/)). Clean code is how you get there one change at a time.

### 1.6 Good enough is a real target

No codebase is clean everywhere, and trying to make it so is its own waste. Spend care in proportion to how often code is read and changed. A one-off data migration script can be rough. The function at the heart of your billing system cannot. Code that is about to be deleted deserves no polish at all. The rest of this book gives you tools; judgement about where to use them is yours.

### 1.7 Exercises

1. Pick a function from a project you wrote more than six months ago. Before reading it closely, write one sentence saying what you think it does. Then check. Note every place where your first guess was wrong and why.
2. In the `order_total` example, a product manager asks for a new rule: members get free shipping, worth 4.99, on orders over 50. Add it to both versions. Which was easier, and how confident are you in each change?
3. Rewrite `order_total` to use integer cents instead of floats. What changes in the function signature, and who has to change because of it?
4. List three places in a codebase you know where a single business rule is written in more than one place. For each, describe what would happen if someone changed one copy and missed the other.

## Chapter 2: Naming and readable code

A good name tells the reader what a thing is for, so they do not have to read how it works. Names are the cheapest documentation you will ever write, and the only documentation that is guaranteed to be next to the code when it changes.

### 2.1 Names reveal intent

Compare these two lines.

```python
# not run: fragment
d = 86400
SECONDS_PER_DAY = 86_400
```

The second needs no comment. A name should answer three questions: why the thing exists, what it does and how it is used. If a name needs a comment to explain it, try a better name first.

Some practical rules, most of them from PEP 8 and from long practice ([PEP 8, naming conventions](https://peps.python.org/pep-0008/#naming-conventions)):

- **Variables and functions** use `snake_case`; **classes** use `CapWords`; **constants** use `UPPER_SNAKE_CASE`; a leading underscore marks a name as internal.
- **Functions are verbs or verb phrases:** `send_invoice`, `parse_header`, `load_config`. A function that returns a value without side effects can be a noun phrase describing what it returns: `total_price`, `active_users`.
- **Booleans read as yes-or-no questions:** `is_active`, `has_children`, `can_retry`, `should_flush`. Avoid negatives such as `not_found`, because `if not not_found` is a trap.
- **Collections are plural:** `users`, `pending_orders`. A dictionary can name its mapping: `price_by_sku`, `user_by_id`.
- **Units go in the name when the type does not carry them:** `timeout_seconds`, `distance_km`, `size_bytes`. NASA lost the Mars Climate Orbiter in 1999 because one team's software produced thruster data in pound-force seconds where another expected newton-seconds ([NASA, Mars Climate Orbiter](https://science.nasa.gov/mission/mars-climate-orbiter/)).

### 2.2 Length follows scope

A name's length should grow with the distance between where it is defined and where it is used. A loop index used on the next line can be `i`. A module-level setting read from twenty files needs a full, searchable name.

```python
# A short name is fine when its whole life fits on screen.
squares = [n * n for n in range(5)]

# A long-lived name must stand on its own wherever it is read.
MAX_LOGIN_ATTEMPTS_BEFORE_LOCKOUT = 5

assert squares == [0, 1, 4, 9, 16]
assert MAX_LOGIN_ATTEMPTS_BEFORE_LOCKOUT == 5
```

### 2.3 Use the language of the problem

Eric Evans calls the shared vocabulary of developers and domain experts the **ubiquitous language** ([Evans, 2003](https://www.domainlanguage.com/ddd/)). If the accountants say “invoice”, “credit note” and “ledger”, the code should too. When code says `Record` and `process_record` while the business says “claim” and “adjudicate”, every conversation needs a translator, and the translation is where bugs hide.

Choose one word per concept and keep it. A codebase where the same action is called `fetch`, `get`, `retrieve` and `load` in different modules forces readers to wonder whether they differ. If they do differ, the difference should be written down. If they do not, pick one.

Avoid names that add no meaning: `data`, `info`, `manager`, `handler`, `processor`, `util`, `helper`, `do_stuff`. Each describes almost any code. `OrderManager` says nothing that `Orders` does not, while `OrderRepository` or `OrderPricer` says what the class is responsible for.

### 2.4 Let types carry meaning

Names help a reader; types also help tools. Python's type hints ([PEP 484](https://peps.python.org/pep-0484/)) are not enforced at run time, but checkers such as mypy and Pyright use them to catch mistakes before the code runs. Three standard-library tools turn loose values into precise ones.

An `Enum` replaces magic strings, so a typo becomes an error instead of a silent new state.

```python
from enum import Enum


class OrderStatus(Enum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


def can_cancel(status: OrderStatus) -> bool:
    return status in {OrderStatus.PENDING, OrderStatus.PAID}


assert can_cancel(OrderStatus.PAID)
assert not can_cancel(OrderStatus.SHIPPED)
assert OrderStatus("paid") is OrderStatus.PAID
try:
    OrderStatus("payed")          # the typo fails loudly
except ValueError:
    pass
else:
    raise AssertionError("expected ValueError")
```

`NewType` gives distinct names to values that share a representation, so a type checker can stop you passing a customer's ID where an order's ID belongs. At run time it costs nothing.

```python
from typing import NewType

CustomerId = NewType("CustomerId", int)
OrderId = NewType("OrderId", int)


def orders_for(customer: CustomerId) -> list[OrderId]:
    return [OrderId(customer * 10 + n) for n in range(2)]


assert orders_for(CustomerId(7)) == [70, 71]
# orders_for(OrderId(70)) runs, but mypy reports:
#   Argument 1 to "orders_for" has incompatible type "OrderId"; expected "CustomerId"
```

`Decimal` replaces `float` for money, because decimal fractions such as 0.10 have no exact binary representation.

```python
from decimal import Decimal

assert 0.1 + 0.2 != 0.3
assert Decimal("0.10") + Decimal("0.20") == Decimal("0.30")
```

The general idea has a slogan, due to Yaron Minsky: **make illegal states unrepresentable** ([Minsky, 2011](https://blog.janestreet.com/effective-ml-revisited/)). If an order can be paid or unpaid, a single `status` field beats two booleans `is_paid` and `is_refunded` that can both be true at once.

Languages with stricter types take this further. TypeScript can “brand” a string so that a plain string will not pass as an email address until it has been validated.

```typescript
type Email = string & { readonly __brand: "Email" };

function parseEmail(raw: string): Email {
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(raw)) {
    throw new Error(`not an email: ${raw}`);
  }
  return raw as Email;
}

function sendWelcome(to: Email): string {
  return `welcome mail queued for ${to}`;
}

const email = parseEmail("ada@example.com");
if (sendWelcome(email) !== "welcome mail queued for ada@example.com") throw new Error("check failed");
// sendWelcome("ada@example.com") is a compile-time error: string is not Email.
```

This is “parse, don't validate”: check input once at the edge and return a type that proves the check happened ([King, 2019](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/)).

### 2.5 Magic numbers and strings

A literal whose meaning is not obvious from context is a **magic number**. Give it a name, define it once and import it where needed. Do not overdo it: `0`, `1`, `100` as a percentage, and `2` in `x / 2` for a midpoint are clear on their own. `ZERO = 0` adds noise, not meaning.

### 2.6 Layout is solved; let a tool do it

Arguments about where braces or line breaks go waste review time. Use an automatic formatter and stop discussing it. In Python, Black and Ruff's formatter produce nearly identical output ([Black](https://black.readthedocs.io/en/stable/), [Ruff formatter](https://docs.astral.sh/ruff/formatter/)). Go ships `gofmt`, Rust ships `rustfmt`, and JavaScript projects commonly use Prettier. Run the formatter in your editor on save and check it in continuous integration (the tools book in this series covers CI). Then spend review attention on names and structure, which no tool can fix.

Within the freedom a formatter leaves, use vertical space to group. A blank line inside a function says “a new step starts here”. If you find yourself writing a comment above each block of a long function, those blocks probably want to be functions with those comments as their names (Chapter 3).

### 2.7 Before and after

```python
def proc(lst, f):
    out = []
    for x in lst:
        if x["a"] and (f or x["t"] != "trial"):
            out.append(x["e"])
    return out


users = [
    {"e": "a@x.io", "a": True, "t": "paid"},
    {"e": "b@x.io", "a": True, "t": "trial"},
    {"e": "c@x.io", "a": False, "t": "paid"},
]
assert proc(users, False) == ["a@x.io"]
assert proc(users, True) == ["a@x.io", "b@x.io"]
```

After renaming, the code states its own purpose: the email addresses of active users, optionally including users on a trial plan.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    email: str
    is_active: bool
    plan: str


def mailing_list(users: list[User], include_trials: bool) -> list[str]:
    return [
        user.email
        for user in users
        if user.is_active and (include_trials or user.plan != "trial")
    ]


users = [
    User("a@x.io", is_active=True, plan="paid"),
    User("b@x.io", is_active=True, plan="trial"),
    User("c@x.io", is_active=False, plan="paid"),
]
assert mailing_list(users, include_trials=False) == ["a@x.io"]
assert mailing_list(users, include_trials=True) == ["a@x.io", "b@x.io"]
```

Note the keyword argument at the call site: `include_trials=True` reads clearly where a bare `True` would not. Chapter 3 shows how to force callers to name such flags.

### 2.8 Exercises

1. Find five names in your own code that use `data`, `info`, `manager`, `util` or `handle`. Rename each to say what it is responsible for. Which were hard to rename, and what did that tell you about the code?
2. Replace the `plan: str` field in `User` with an `Enum`. What new mistakes can the type checker now catch?
3. Write a `Money` value type that wraps a `Decimal` amount and a currency code, and refuses to add amounts in different currencies.
4. Choose a domain you know (a library, a gym, a clinic). List ten nouns and five verbs a domain expert would use. Sketch the class and function names that would follow.

## Chapter 3: Functions

A good function does one job at one level of detail, takes few inputs, and makes any side effects obvious from its name. Functions are where most reading happens, so most of the gains in readability come from shaping them well.

### 3.1 One job, one level of abstraction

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

### 3.2 How long should a function be?

Authors disagree, and the disagreement is useful. Robert C. Martin argues for very small functions, often under ten lines ([Martin, 2008](https://www.oreilly.com/library/view/clean-code-a/9780136083238/)). John Ousterhout argues that splitting a function into many tiny pieces can make code worse, because the reader must now jump between functions whose interfaces are almost as complex as their bodies. He prefers **deep** functions and modules: a simple interface hiding a lot of work ([Ousterhout, 2021](https://web.stanford.edu/~ouster/cgi-bin/book.php)).

Both are right about the failure they are warning against. A useful middle rule: extract a function when the extracted piece has a name that is clearer than its body, or when you need to test or reuse it on its own. Do not extract a piece whose best name is a paraphrase of its one line, and do not extract pieces that must always be read together to make sense.

### 3.3 Parameters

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

### 3.4 Side effects and command-query separation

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

### 3.5 Guard clauses instead of nesting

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

### 3.6 Return values

- **Return one kind of thing.** A function that returns a list, or `None`, or sometimes a string error message, makes every caller check all three. Return an empty list instead of `None` when there are no results, and raise an exception for errors (Chapter 5).
- **Prefer returning new values to mutating arguments.** A caller who passes a list into `normalise(names)` does not expect it to change. If you must mutate, say so in the name: `sort_in_place`.
- **Return a small typed object instead of a long tuple.** `return user, True, 3` forces callers to remember positions. A `NamedTuple` or frozen `dataclass` names them.

### 3.7 Exercises

1. Take the nested `shipping_cost_nested` and add a rule: orders over 100 ship free even above 30 kg. Now add the same rule to the guard-clause version. Compare the two diffs.
2. Find a function in your code that reads the clock, a random number generator or an environment variable in the middle of its logic. Refactor it so those values are passed in, and write a test that was impossible before.
3. Write a function `paginate(items, *, page, per_page)` that returns a typed object containing the page's items, the total number of pages and whether there is a next page. Decide and document what happens when `page` is out of range.
4. The original `monthly_report` and the refactored one behave the same. Write three tests that would catch a regression in each extracted function. Which tests would have been hard to write against the original?

## Chapter 4: Modules, classes, cohesion and coupling

A module should hide a decision behind a small, stable interface, so that the decision can change without the rest of the program noticing. Classes, packages and services are all ways of drawing those boundaries; cohesion and coupling are how you judge whether you drew them well.

### 4.1 Information hiding

In 1972 David Parnas compared two ways of splitting the same small program into modules ([Parnas, 1972](https://doi.org/10.1145/361598.361623)). The first followed the steps of the processing: input, shift, sort, output. The second gave each module one **design decision likely to change**, such as how lines are stored, and hid that decision from everyone else. When requirements changed, the first design needed edits across every module; the second needed edits in one.

That idea, **information hiding**, is the root of most modular design. Ask of each module: what does it know that nobody else needs to know? If the answer is “nothing”, the module is just a folder.

### 4.2 Cohesion and coupling

Two measures, introduced by Larry Constantine and colleagues in the 1970s ([Stevens, Myers and Constantine, 1974](https://doi.org/10.1147/sj.132.0115)), still describe the goal:

- **Cohesion** is how closely the things inside a module belong together. High cohesion means a module's parts change for the same reasons.
- **Coupling** is how much one module depends on the internals of another. Low coupling means you can change one without touching the other.

Aim for high cohesion and low coupling. A `utils.py` that holds date parsing, string padding and an HTTP retry helper has low cohesion: it changes for three unrelated reasons, and everything imports it. A `billing` package whose callers reach into its database tables has high coupling: any schema change breaks them.

### 4.3 Deep modules

Ousterhout's image is useful here. Picture each module as a rectangle: its width is the interface, its area the functionality. A **deep** module has a narrow interface over a lot of functionality. Unix file I/O is his example: five calls (`open`, `read`, `write`, `lseek`, `close`) hide disks, caches, permissions and file systems ([Ousterhout, 2021](https://web.stanford.edu/~ouster/cgi-bin/book.php)). A **shallow** module's interface is nearly as complex as what it does, so it adds a layer to learn without saving any work.

Here is a shallow wrapper and a deeper one for the same job, a small settings store.

```python
import json
import tempfile
from pathlib import Path


class ShallowConfigFile:
    """Every caller must open, parse, mutate and save in the right order."""

    def __init__(self, path: Path):
        self.path = path

    def read_text(self) -> str:
        return self.path.read_text()

    def write_text(self, text: str) -> None:
        self.path.write_text(text)


class Settings:
    """Callers ask for values; file format, defaults and saving are hidden."""

    DEFAULTS = {"theme": "light", "font_size": 12}

    def __init__(self, path: Path):
        self._path = path
        self._values = dict(self.DEFAULTS)
        if path.exists():
            self._values.update(json.loads(path.read_text()))

    def get(self, key: str):
        return self._values[key]

    def set(self, key: str, value) -> None:
        if key not in self.DEFAULTS:
            raise KeyError(f"unknown setting: {key}")
        self._values[key] = value
        self._path.write_text(json.dumps(self._values, indent=2))


with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "settings.json"
    settings = Settings(path)
    assert settings.get("theme") == "light"
    settings.set("theme", "dark")
    assert Settings(path).get("theme") == "dark"   # persisted
    assert Settings(path).get("font_size") == 12   # default filled in
```

`Settings` could switch from JSON to TOML or to a database and no caller would change. With `ShallowConfigFile`, every caller would.

### 4.4 Public and private in Python

Python has no enforced `private` keyword. Its conventions do the same job if you follow them.

- A leading underscore (`_cache`, `_parse_row`) marks a name as internal. Tools and readers treat it as “not part of the interface”.
- A module's `__all__` list names what `from module import *` exports and documents the public surface.
- A package's `__init__.py` can re-export the few names callers should use, so internal modules can be reorganised freely.

```python
# not run: package layout fragment
# shop/pricing/__init__.py
from ._rules import price_order
from ._money import Money

__all__ = ["price_order", "Money"]
```

Other languages enforce the boundary. Java and C# have `private`, `protected` and package-level access; Go exports a name only if it starts with a capital letter; Rust items are private unless marked `pub`. The design question is the same in all of them: keep the public surface as small as the callers need.

### 4.5 Classes: when and how

Use a class when data and the rules that protect it belong together. The test is an **invariant**: a condition that must always hold. If there is no invariant to protect and no state to manage, plain functions and simple data types are often clearer.

```python
from decimal import Decimal


class InsufficientFunds(Exception):
    pass


class Account:
    """Invariant: the balance is never negative."""

    def __init__(self, owner: str, opening_balance: Decimal = Decimal("0")):
        if opening_balance < 0:
            raise ValueError("opening balance cannot be negative")
        self.owner = owner
        self._balance = opening_balance

    @property
    def balance(self) -> Decimal:
        return self._balance

    def deposit(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount

    def withdraw(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self._balance:
            raise InsufficientFunds(f"{self.owner} has {self._balance}, asked for {amount}")
        self._balance -= amount


acct = Account("ada", Decimal("50"))
acct.withdraw(Decimal("20"))
assert acct.balance == Decimal("30")
try:
    acct.withdraw(Decimal("31"))
except InsufficientFunds:
    pass
assert acct.balance == Decimal("30")   # the failed withdrawal changed nothing
```

The read-only `balance` property is the point. If callers could assign `acct.balance = -100`, the invariant would hold only as long as every caller in the codebase behaved.

For plain records with no invariants, use `@dataclass` (with `frozen=True` when the value should not change after creation), `NamedTuple` or `TypedDict`. A class with a constructor, eight getters and no behaviour is a record wearing a costume.

### 4.6 Tell, don't ask, and the Law of Demeter

When code asks an object for its data and then makes a decision the object could have made, the rule lives in the wrong place. “Tell, don't ask” means: tell objects what to do, and let them use their own data ([Hunt and Thomas, 2019](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)).

The **Law of Demeter**, from a 1987 project at Northeastern University, puts a related rule in structural terms: a method should talk only to its immediate collaborators, not to the collaborators' collaborators ([Lieberherr, Holland and Riel, 1988](https://doi.org/10.1145/62084.62113)). A chain such as `order.customer.address.country.vat_rate` couples the caller to four classes' internals.

```python
from dataclasses import dataclass


@dataclass
class Address:
    country: str


@dataclass
class Customer:
    address: Address

    def vat_rate(self, rates: dict[str, float]) -> float:
        return rates[self.address.country]


@dataclass
class Order:
    customer: Customer
    net: float

    def gross(self, rates: dict[str, float]) -> float:
        return round(self.net * (1 + self.customer.vat_rate(rates)), 2)


RATES = {"GB": 0.20, "DE": 0.19}
order = Order(Customer(Address("DE")), net=100.0)

# Before: the caller walks the object graph.
assert round(order.net * (1 + RATES[order.customer.address.country]), 2) == 119.0
# After: the caller asks the order, which asks its customer.
assert order.gross(RATES) == 119.0
```

Treat Demeter as a smell detector, not an absolute law. Chains over plain data, such as `config["db"]["host"]` or a fluent builder, are fine.

### 4.7 Composition over inheritance

Inheritance couples a subclass to its parent's implementation, not just its interface. A change to the parent can break subclasses that relied on details, a problem known as the **fragile base class** ([Mikhajlov and Sekerinski, 1998](https://doi.org/10.1007/BFb0054099)). The Gang of Four's advice, “favor object composition over class inheritance”, comes from this ([Gamma et al., 1994](https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610)).

Inheritance is right when the subclass truly is a substitutable kind of the parent (Chapter 9 makes this precise as the Liskov substitution principle). When you want to reuse behaviour, hold an object that has it.

```python
class Notifier:
    def __init__(self, transport):
        self._transport = transport      # composed, swappable

    def welcome(self, user: str) -> str:
        return self._transport.send(user, "Welcome aboard")


class EmailTransport:
    def send(self, to: str, body: str) -> str:
        return f"email to {to}: {body}"


class SmsTransport:
    def send(self, to: str, body: str) -> str:
        return f"sms to {to}: {body[:20]}"


assert Notifier(EmailTransport()).welcome("ada") == "email to ada: Welcome aboard"
assert Notifier(SmsTransport()).welcome("ada") == "sms to ada: Welcome aboard"
```

An inheritance version would need `EmailNotifier`, `SmsNotifier` and, once a second axis such as “batched” appears, `BatchedEmailNotifier` and `BatchedSmsNotifier`. Composition grows by addition instead of by multiplication.

### 4.8 Package structure and import direction

Two rules keep a Python package healthy.

1. **Organise by feature, not by kind.** `orders/`, `billing/` and `catalogue/` each holding their own models, logic and tests age better than `models/`, `services/` and `utils/`, because a change to billing then touches one folder.
2. **Make imports flow one way.** If `orders` imports `billing` and `billing` imports `orders`, you have a cycle. Python may raise `ImportError` at start-up, and even when it does not, neither module can be understood or reused alone. Break cycles by moving the shared concept into a third module both depend on, or by inverting one dependency with an interface (Chapter 9).

Tools such as `import-linter` can enforce allowed import directions in continuous integration ([import-linter](https://import-linter.readthedocs.io/)).

### 4.9 Exercises

1. Pick a module in a codebase you know. Write down the one design decision it hides. If you cannot name one, propose how to merge it into its callers or split it.
2. Extend `Account` with a `transfer_to(other, amount)` method. What must be true if the withdrawal succeeds and the deposit fails? Write code and tests that keep the invariant.
3. Find a chain of three or more attribute accesses through different classes in your code. Refactor it with “tell, don't ask”, and decide whether the result is clearer.
4. Draw the import graph of a small package (tools like `pydeps` can help). Mark any cycles and sketch how you would remove them.

## Chapter 5: Error handling

Treat errors as part of a function's interface: decide which failures callers can act on, report those precisely, and let everything else fail loudly and early. Most error-handling bugs come from the opposite habits: catching too much, saying too little, and carrying on in a state nobody planned for.

### 5.1 Fail fast and loudly

A program that hits an impossible state should stop, not limp on. Jim Shore's argument for failing fast is that an error noticed at its source is cheap to diagnose, while the same error noticed three modules later, as corrupted data, is expensive ([Shore, 2004](https://doi.org/10.1109/MS.2004.1331296)).

Check inputs where they enter your code, and say exactly what was wrong.

```python
def set_discount(percent: float) -> float:
    if not 0 <= percent <= 100:
        raise ValueError(f"discount must be between 0 and 100, got {percent}")
    return percent / 100


assert set_discount(15) == 0.15
try:
    set_discount(150)
except ValueError as err:
    assert "got 150" in str(err)
```

A good message says what was expected, what was received and, where it helps, what to do next. “Invalid input” is a puzzle; “discount must be between 0 and 100, got 150” is a fix.

`assert` statements are for conditions that indicate a bug in your own code, not for validating input: Python removes them when run with the `-O` flag ([Python reference, the assert statement](https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement)).

### 5.2 Exceptions or return values?

Languages split here. Python, Java and C# use exceptions for errors. Go returns an error value alongside the result and expects the caller to check it. Rust and many functional languages return a `Result` type that must be unpacked. Each makes a different failure hard: exceptions make it hard to ignore an error silently; explicit error values make it hard to miss that a call can fail.

Here is the Go style. Every call site sees, and must handle, the error.

```go
package main

import (
	"errors"
	"fmt"
	"strconv"
)

var ErrNegative = errors.New("quantity cannot be negative")

func parseQuantity(raw string) (int, error) {
	n, err := strconv.Atoi(raw)
	if err != nil {
		return 0, fmt.Errorf("parse quantity %q: %w", raw, err)
	}
	if n < 0 {
		return 0, ErrNegative
	}
	return n, nil
}

func main() {
	if n, err := parseQuantity("12"); err != nil || n != 12 {
		panic("expected 12")
	}
	if _, err := parseQuantity("-1"); !errors.Is(err, ErrNegative) {
		panic("expected ErrNegative")
	}
	if _, err := parseQuantity("ten"); err == nil {
		panic("expected parse error")
	}
	fmt.Println("ok")
}
```

In Python, follow the language: raise exceptions for errors, and return values for results. Do not return `-1`, `None` or an error string to mean failure from a function that normally returns data, because callers will forget to check.

### 5.3 Design an exception hierarchy for your callers

Raise exceptions that let callers catch exactly what they can handle. For a library or a significant module, define one base exception and a few specific ones beneath it.

```python
class PaymentError(Exception):
    """Base class for everything this payments module raises."""


class CardDeclined(PaymentError):
    def __init__(self, reason: str):
        super().__init__(f"card declined: {reason}")
        self.reason = reason


class GatewayUnavailable(PaymentError):
    """Temporary: the caller may retry."""


def charge(card: str, amount_cents: int) -> str:
    if card.endswith("0000"):
        raise CardDeclined("insufficient funds")
    if card.endswith("9999"):
        raise GatewayUnavailable("payment gateway timed out")
    return f"ch_{amount_cents}"


assert charge("4242", 500) == "ch_500"
for card, expected in [("1110000", CardDeclined), ("1119999", GatewayUnavailable)]:
    try:
        charge(card, 500)
    except PaymentError as err:          # callers can catch the whole family...
        assert isinstance(err, expected)  # ...or one member
```

The hierarchy encodes a decision callers need: `GatewayUnavailable` is worth retrying, `CardDeclined` is not. Built-in exceptions work well where they fit; `ValueError`, `KeyError`, `TypeError` and `FileNotFoundError` already mean something to every Python reader ([Python built-in exceptions](https://docs.python.org/3/library/exceptions.html)).

### 5.4 Never swallow errors

The most damaging line in error handling is a bare `except: pass`. It hides bugs, including `KeyboardInterrupt` and `SystemExit` when written as a bare `except:`, and leaves the program in an unknown state.

```python
import logging

log = logging.getLogger("import")


def import_rows_bad(rows):
    imported = []
    for row in rows:
        try:
            imported.append(int(row))
        except:                       # hides every error, including bugs
            pass
    return imported


def import_rows(rows):
    imported, rejected = [], []
    for line_no, row in enumerate(rows, start=1):
        try:
            imported.append(int(row))
        except ValueError:            # only the failure we expect
            log.warning("line %d: not an integer: %r", line_no, row)
            rejected.append(line_no)
    return imported, rejected


assert import_rows_bad(["1", "x", "3"]) == [1, 3]       # the bad row just vanished
assert import_rows(["1", "x", "3"]) == ([1, 3], [2])    # the bad row is reported
```

Catch the narrowest exception you can handle, at the level that knows what to do about it. If a function cannot do anything useful about an error, it should let the error pass up.

### 5.5 Add context with `raise ... from`

When you translate a low-level error into one that fits your module's interface, keep the original as the cause. Python's `raise NewError(...) from err` records it, and the traceback shows both ([PEP 3134](https://peps.python.org/pep-3134/)).

```python
import json


class ConfigError(Exception):
    pass


def load_config(text: str, source: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError as err:
        raise ConfigError(f"{source}: invalid JSON at line {err.lineno}") from err


try:
    load_config('{"debug": tru}', "settings.json")
except ConfigError as err:
    assert str(err) == "settings.json: invalid JSON at line 1"
    assert isinstance(err.__cause__, json.JSONDecodeError)
```

The caller deals with one error type, `ConfigError`, and the person debugging still sees exactly what the JSON parser complained about.

### 5.6 Clean up with context managers

Resources such as files, locks, network connections and database transactions must be released even when an error occurs. The `with` statement guarantees it ([PEP 343](https://peps.python.org/pep-0343/)), and `contextlib.contextmanager` turns a generator into your own context manager.

```python
from contextlib import contextmanager


class FakeDb:
    def __init__(self):
        self.rows, self.pending, self.log = [], [], []

    def begin(self):
        self.pending = []
        self.log.append("begin")

    def commit(self):
        self.rows += self.pending
        self.log.append("commit")

    def rollback(self):
        self.pending = []
        self.log.append("rollback")


@contextmanager
def transaction(db):
    db.begin()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    else:
        db.commit()


db = FakeDb()
with transaction(db):
    db.pending.append("order 1")
try:
    with transaction(db):
        db.pending.append("order 2")
        raise RuntimeError("payment failed")
except RuntimeError:
    pass
assert db.rows == ["order 1"]
assert db.log == ["begin", "commit", "begin", "rollback"]
```

### 5.7 Ask forgiveness or permission?

Python style often prefers **EAFP**, “easier to ask forgiveness than permission”: try the operation and handle the exception, rather than checking first (**LBYL**, “look before you leap”) ([Python glossary, EAFP](https://docs.python.org/3/glossary.html#term-EAFP)). EAFP also avoids a race: between checking that a file exists and opening it, another process can delete it.

```python
from pathlib import Path


def read_or_default(path: Path, default: str = "") -> str:
    try:
        return path.read_text()
    except FileNotFoundError:
        return default


assert read_or_default(Path("/no/such/file.txt"), "empty") == "empty"
```

Use LBYL when the check is cheap, has no race, and makes the code clearer, such as `if key in mapping` for an ordinary branch.

### 5.8 Transient failures: retry carefully

Network calls fail for reasons that go away: timeouts, rate limits, a server restarting. Retrying with **exponential backoff and jitter** spreads retries out so that many clients do not hammer a recovering service at the same moment ([Brooker, AWS Architecture Blog, 2015](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)).

Two rules keep retries safe. Retry only errors that are known to be temporary. And retry only operations that are **idempotent**, meaning that doing them twice has the same effect as doing them once. Charging a card is not idempotent unless the payment API accepts an idempotency key ([Stripe API, idempotent requests](https://docs.stripe.com/api/idempotent_requests)).

```python
import random


def with_retries(operation, *, retry_on, attempts=4, base_delay=0.1, sleep, rng=random.random):
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except retry_on:
            if attempt == attempts:
                raise
            delay = base_delay * 2 ** (attempt - 1)
            sleep(delay * rng())            # "full jitter"


class Flaky:
    def __init__(self, failures: int):
        self.failures = failures

    def __call__(self):
        if self.failures:
            self.failures -= 1
            raise TimeoutError("upstream timed out")
        return "done"


waits: list[float] = []
result = with_retries(Flaky(2), retry_on=TimeoutError, sleep=waits.append, rng=lambda: 1.0)
assert result == "done" and waits == [0.1, 0.2]

try:
    with_retries(Flaky(9), retry_on=TimeoutError, sleep=lambda s: None)
except TimeoutError:
    pass
else:
    raise AssertionError("expected the last failure to propagate")
```

Passing `sleep` and `rng` in, as Chapter 3 recommended for the clock, is what lets the test run instantly and deterministically.

### 5.9 Where to report errors

Log or report an error once, at the boundary where it is handled, such as the top of a web request handler or a command-line program's `main`. Logging the same error at every level it passes through fills logs with duplicates and hides the original. At that boundary, decide what the user sees (a friendly message and a reference number) and what operators see (the full traceback and context).

### 5.10 Exercises

1. Search a codebase you know for `except Exception`, `except:` and `except ...: pass`. For each, decide which exceptions it really meant to catch, and fix one.
2. Extend the payments example with an `InvalidAmount` error raised for zero or negative amounts. Should it inherit from `PaymentError`, `ValueError`, or both? Justify your choice.
3. Change `with_retries` to stop retrying once a total time budget is spent, not just after a number of attempts. Write tests using a fake clock.
4. Write the `parseQuantity` example in Python twice: once raising exceptions, once returning a small `Result` object. Which call sites read better?

## Chapter 6: Unit testing

A unit test is a small, fast, automated check that one piece of behaviour works, and a good suite of them is what makes every later change in this book safe. Write tests that describe behaviour in the language of the problem, so they survive refactoring and explain the code to the next reader.

### 6.1 Why automate tests

Manual testing checks today's code once. Automated tests check every future version, in seconds, every time anyone changes anything. That is the real payoff: tests are not mainly about finding bugs in new code but about letting you change old code without fear. Michael Feathers goes as far as defining legacy code as “code without tests” ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)).

Tests also design and document. Code that is hard to test is usually hard to use, because it hides its dependencies or does too much. A clear test is an example of the code being used correctly, and unlike a comment it fails when it stops being true.

### 6.2 What is a unit?

Two schools answer differently, and both work.

- **The classical (Detroit) school** treats a unit as a unit of *behaviour*. A test may exercise several real classes together; only slow or shared resources, such as databases, networks and the clock, are replaced.
- **The mockist (London) school** treats a unit as one class, and replaces every collaborator with a test double, so each test isolates exactly one object ([Freeman and Pryce, 2009](https://www.informit.com/store/growing-object-oriented-software-guided-by-tests-9780321503626)).

Classical tests tend to survive refactoring better, because they do not encode which object calls which. Mockist tests point more precisely at the broken class and push you toward small interfaces. This book leans classical and uses test doubles at the edges of the system; Chapter 7 covers doubles in detail. Martin Fowler's essay “Mocks Aren't Stubs” lays out the trade-off ([Fowler, 2007](https://martinfowler.com/articles/mocksArentStubs.html)).

### 6.3 A first test suite with pytest

pytest is the most widely used Python test runner. A test is any function whose name starts with `test_`, in a file whose name starts with `test_`, using plain `assert` ([pytest documentation](https://docs.pytest.org/en/stable/)). Here is a small module to test.

```python
# file: pricing.py
from dataclasses import dataclass
from decimal import Decimal


class UnknownCoupon(Exception):
    pass


COUPONS = {"WELCOME10": Decimal("0.10"), "VIP25": Decimal("0.25")}


@dataclass(frozen=True)
class Line:
    sku: str
    unit_price: Decimal
    quantity: int


def subtotal(lines: list[Line]) -> Decimal:
    return sum((line.unit_price * line.quantity for line in lines), Decimal("0"))


def apply_coupon(amount: Decimal, code: str | None) -> Decimal:
    if code is None:
        return amount
    try:
        rate = COUPONS[code.upper()]
    except KeyError:
        raise UnknownCoupon(code) from None
    return (amount * (1 - rate)).quantize(Decimal("0.01"))
```

And its tests.

```python
# file: test_pricing.py
from decimal import Decimal

import pytest

from pricing import Line, UnknownCoupon, apply_coupon, subtotal


def test_subtotal_of_empty_order_is_zero():
    assert subtotal([]) == Decimal("0")


def test_subtotal_multiplies_price_by_quantity_and_sums_lines():
    lines = [Line("pen", Decimal("1.50"), 4), Line("pad", Decimal("3.00"), 1)]

    result = subtotal(lines)

    assert result == Decimal("9.00")


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (None, Decimal("40.00")),
        ("WELCOME10", Decimal("36.00")),
        ("welcome10", Decimal("36.00")),   # codes are case-insensitive
        ("VIP25", Decimal("30.00")),
    ],
)
def test_apply_coupon(code, expected):
    assert apply_coupon(Decimal("40.00"), code) == expected


def test_unknown_coupon_is_rejected_with_the_code_in_the_error():
    with pytest.raises(UnknownCoupon, match="SUMMER"):
        apply_coupon(Decimal("40.00"), "SUMMER")
```

Four habits are visible here.

1. **Names state the behaviour.** When `test_unknown_coupon_is_rejected_with_the_code_in_the_error` fails, the report already tells you what broke.
2. **Arrange, act, assert.** The second test separates setting up, doing the one thing under test, and checking. Blank lines make the three steps visible ([Bill Wake, 2011](https://xp123.com/3a-arrange-act-assert/)).
3. **Parametrise instead of copying.** `pytest.mark.parametrize` runs one test body over a table of cases. Adding a case is one line ([pytest parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html)).
4. **Test the error path.** `pytest.raises` checks that the right exception is raised, and `match` checks its message.

### 6.4 Properties of good unit tests

The FIRST mnemonic, popularised by Tim Ottinger and Jeff Langr, summarises what keeps a suite useful ([Langr, Hunt and Thomas, 2015](https://pragprog.com/titles/utj2/pragmatic-unit-testing-in-java-8-with-junit/)):

- **Fast:** milliseconds each, so the whole suite runs on every save.
- **Isolated:** no test depends on another having run first, or on shared state it leaves behind.
- **Repeatable:** the same result every run, on every machine. No real clock, network, randomness without a fixed seed, or test order dependence.
- **Self-validating:** pass or fail, with no human reading output.
- **Timely:** written with the code, not months later.

A test that fails now and then for no code change, a **flaky test**, is worse than no test, because people learn to ignore red builds. Google reported that about 1.5 percent of all test runs in its systems showed flakiness, and that almost 16 percent of its tests had shown some ([Micco, Google Testing Blog, 2016](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html)). Fix or delete flaky tests quickly.

### 6.5 Test behaviour, not implementation

A test should break when behaviour changes and survive when only structure changes. Tests that assert on private attributes, call private helpers or check the exact sequence of internal calls make refactoring expensive, because every structural change breaks tests that were not wrong.

Ask: if I rewrote this function's body in a completely different way with the same results, would this test still pass? If not, it is testing implementation.

### 6.6 Fixtures

pytest **fixtures** supply the objects a test needs and clean them up afterwards. A test asks for a fixture by naming it as a parameter. pytest's built-in `tmp_path` fixture, for example, gives each test a fresh temporary directory ([pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)).

```python
# file: inventory.py
import json
from pathlib import Path


class Inventory:
    def __init__(self, path: Path):
        self._path = path
        self._stock: dict[str, int] = json.loads(path.read_text()) if path.exists() else {}

    def add(self, sku: str, quantity: int) -> None:
        self._stock[sku] = self._stock.get(sku, 0) + quantity
        self._path.write_text(json.dumps(self._stock))

    def count(self, sku: str) -> int:
        return self._stock.get(sku, 0)
```

```python
# file: test_inventory.py
import pytest

from inventory import Inventory


@pytest.fixture
def inventory(tmp_path):
    return Inventory(tmp_path / "stock.json")


def test_new_inventory_is_empty(inventory):
    assert inventory.count("pen") == 0


def test_added_stock_survives_reload(inventory, tmp_path):
    inventory.add("pen", 3)
    inventory.add("pen", 2)

    reloaded = Inventory(tmp_path / "stock.json")

    assert reloaded.count("pen") == 5
```

Keep fixtures small and obvious. A fixture that builds a whole world of fifty objects makes each test hard to read, because the reader cannot see which of those objects matter.

### 6.7 Coverage: a floor, not a goal

Coverage tools, such as `coverage.py`, report which lines and branches the tests executed ([coverage.py](https://coverage.readthedocs.io/)). Low coverage reliably points at untested code. High coverage does not prove good tests: a test that calls every function and asserts nothing reaches 100 percent. Use coverage to find gaps, look at branch coverage rather than line coverage, and do not turn a percentage into a target people game.

**Mutation testing** asks a sharper question: if I introduce a small bug, does any test fail? Tools such as `mutmut` change operators and constants one at a time and rerun the suite ([mutmut](https://mutmut.readthedocs.io/)). Surviving mutants show assertions that are missing.

### 6.8 Property-based testing

Example-based tests check the cases you thought of. **Property-based tests** state a rule that must hold for all inputs and let a library search for counterexamples. The idea comes from QuickCheck for Haskell ([Claessen and Hughes, 2000](https://doi.org/10.1145/351240.351266)); in Python the standard tool is Hypothesis ([Hypothesis documentation](https://hypothesis.readthedocs.io/)).

```python
# file: rle.py
def encode(text: str) -> list[tuple[str, int]]:
    runs: list[tuple[str, int]] = []
    for char in text:
        if runs and runs[-1][0] == char:
            runs[-1] = (char, runs[-1][1] + 1)
        else:
            runs.append((char, 1))
    return runs


def decode(runs: list[tuple[str, int]]) -> str:
    return "".join(char * count for char, count in runs)
```

```python
# file: test_rle.py
from hypothesis import given, strategies as st

from rle import decode, encode


def test_encode_example():
    assert encode("aaab") == [("a", 3), ("b", 1)]


@given(st.text())
def test_decode_reverses_encode(text):
    assert decode(encode(text)) == text


@given(st.text())
def test_no_two_adjacent_runs_share_a_character(text):
    runs = encode(text)
    assert all(a[0] != b[0] for a, b in zip(runs, runs[1:]))
```

Hypothesis runs each property against a hundred generated strings by default, including empty strings and unusual Unicode, and when one fails it **shrinks** the input to the smallest failing case. Round trips (decode of encode), invariants (sorted output has the same items) and comparison with a simple but slow reference implementation are the most productive properties to start with.

### 6.9 Exercises

1. Add a test to `test_pricing.py` for a coupon applied to an amount that does not divide evenly, such as 9.99 with 25 percent off. Decide what rounding rule the business wants and make the test say so.
2. Write a property-based test for `subtotal`: the subtotal of two orders combined equals the sum of their subtotals.
3. Take a test suite you know and run it in random order (the `pytest-randomly` plugin does this). Did anything fail? What shared state did you find?
4. Introduce a deliberate bug into `apply_coupon`, such as using `>` where `>=` was meant in some new rule. Did the existing tests catch it? If not, what test was missing?

## Chapter 7: Integration tests, test doubles and TDD

Unit tests check pieces; integration tests check that the pieces, and the real systems they talk to, fit together. Test doubles let you choose which real parts to include in a test, and test-driven development uses tests to drive the design itself.

### 7.1 The shape of a test suite

Mike Cohn's **test pyramid** recommends many fast unit tests, fewer service-level integration tests, and a handful of slow end-to-end tests through the user interface ([Cohn, 2009](https://www.mountaingoatsoftware.com/books/succeeding-with-agile-software-development-using-scrum); [Vocke, 2018](https://martinfowler.com/articles/practical-test-pyramid.html)). The reasoning is cost: higher-level tests are slower, flakier and harder to diagnose, but they catch wiring mistakes no unit test can.

Others draw the shape differently. Kent C. Dodds's “testing trophy” puts most effort into integration tests for front-end code, where units alone say little ([Dodds, 2021](https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications)). The useful common rule: push each test as low as it can go while still catching the bug you care about, and keep a few tests at the top that prove the whole system starts and serves a real request.

### 7.2 Test doubles

A **test double** stands in for a real collaborator during a test. Gerard Meszaros's names are standard ([Meszaros, 2007](http://xunitpatterns.com/Test%20Double.html)):

| Double | What it does | Typical use |
| --- | --- | --- |
| Dummy | Fills a parameter; never used | A required argument irrelevant to this test |
| Stub | Returns canned answers | Make a dependency return “card declined” |
| Spy | Records how it was called | Check an email was sent, after the fact |
| Mock | Pre-programmed with expectations it verifies | Strict interaction checks |
| Fake | A working, simplified implementation | In-memory repository, fake clock |

Fakes are underrated. A fake repository backed by a dictionary behaves like the real one for most purposes, makes tests fast, and does not break when you refactor how the code calls it.

Here is a small service with two collaborators, a repository and a mailer.

```python
# file: signup.py
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class User:
    email: str
    name: str


class UserRepository(Protocol):
    def get(self, email: str) -> User | None: ...
    def add(self, user: User) -> None: ...


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class EmailTaken(Exception):
    pass


class SignupService:
    def __init__(self, users: UserRepository, mailer: Mailer):
        self._users = users
        self._mailer = mailer

    def sign_up(self, email: str, name: str) -> User:
        email = email.strip().lower()
        if self._users.get(email) is not None:
            raise EmailTaken(email)
        user = User(email, name)
        self._users.add(user)
        self._mailer.send(email, "Welcome", f"Hi {name}, thanks for joining.")
        return user


class InMemoryUserRepository:
    """A fake: real behaviour, no database."""

    def __init__(self):
        self._by_email: dict[str, User] = {}

    def get(self, email: str) -> User | None:
        return self._by_email.get(email)

    def add(self, user: User) -> None:
        self._by_email[user.email] = user
```

The `Protocol` classes describe what the service needs without tying it to any implementation ([PEP 544](https://peps.python.org/pep-0544/)). The tests use the fake repository and a `unittest.mock` spy for the mailer.

```python
# file: test_signup.py
from unittest.mock import create_autospec

import pytest

from signup import EmailTaken, InMemoryUserRepository, Mailer, SignupService


@pytest.fixture
def mailer():
    return create_autospec(Mailer, instance=True)


@pytest.fixture
def service(mailer):
    return SignupService(InMemoryUserRepository(), mailer)


def test_sign_up_normalises_email_and_sends_welcome(service, mailer):
    user = service.sign_up("  Ada@Example.COM ", "Ada")

    assert user.email == "ada@example.com"
    mailer.send.assert_called_once_with(
        "ada@example.com", "Welcome", "Hi Ada, thanks for joining."
    )


def test_duplicate_email_is_rejected_and_no_mail_sent(service, mailer):
    service.sign_up("ada@example.com", "Ada")
    mailer.reset_mock()

    with pytest.raises(EmailTaken):
        service.sign_up("ADA@example.com", "Ada again")

    mailer.send.assert_not_called()


def test_autospec_catches_calls_that_do_not_match_the_interface(mailer):
    with pytest.raises(TypeError):
        mailer.send("only-one-argument")
```

`create_autospec` builds a mock that has the same method signatures as the real interface, so a test cannot pass by calling a method that does not exist or with the wrong arguments ([unittest.mock, autospeccing](https://docs.python.org/3/library/unittest.mock.html#autospeccing)). A plain `Mock()` accepts any call at all, which lets tests drift away from reality.

Two cautions from long experience. First, **don't mock what you don't own**: wrap a third-party library behind your own small interface and mock that, rather than mocking the library's API directly ([Freeman and Pryce, 2009](https://www.informit.com/store/growing-object-oriented-software-guided-by-tests-9780321503626)). Second, if a test needs five mocks, the code under test probably has too many dependencies. Listen to the test.

### 7.3 Integration tests against real dependencies

The fake proves the service's logic. It does not prove that a real database adapter works. That needs an integration test against the real technology. SQLite ships with Python and runs in memory, which makes it ideal for a fast example ([sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html)).

```python
# file: sqlite_users.py
import sqlite3

from signup import User


class SqliteUserRepository:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, name TEXT NOT NULL)")

    def get(self, email: str) -> User | None:
        row = self._conn.execute("SELECT email, name FROM users WHERE email = ?", (email,)).fetchone()
        return User(*row) if row else None

    def add(self, user: User) -> None:
        with self._conn:
            self._conn.execute("INSERT INTO users (email, name) VALUES (?, ?)", (user.email, user.name))
```

A useful trick is to run the same **contract tests** against every implementation of an interface, so the fake and the real repository are proven to behave alike.

```python
# file: test_user_repository_contract.py
import sqlite3

import pytest

from signup import InMemoryUserRepository, User
from sqlite_users import SqliteUserRepository


@pytest.fixture(params=["memory", "sqlite"])
def repo(request):
    if request.param == "memory":
        yield InMemoryUserRepository()
    else:
        conn = sqlite3.connect(":memory:")
        yield SqliteUserRepository(conn)
        conn.close()


def test_missing_user_is_none(repo):
    assert repo.get("nobody@example.com") is None


def test_added_user_can_be_read_back(repo):
    repo.add(User("ada@example.com", "Ada"))
    assert repo.get("ada@example.com") == User("ada@example.com", "Ada")
```

For databases that cannot run in memory, such as PostgreSQL, the Testcontainers project starts a real database in a throwaway container for the test run ([Testcontainers](https://testcontainers.com/)). Real is slower than fake, so run these tests in continuous integration and before release, not on every keystroke.

Note the parameterised SQL (`?` placeholders). Building SQL by formatting strings invites SQL injection, one of the most common security flaws in web software ([OWASP, SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)).

### 7.4 Test-driven development

**Test-driven development (TDD)**, as described by Kent Beck, repeats a short cycle ([Beck, 2002](https://www.informit.com/store/test-driven-development-by-example-9780321146533)):

1. **Red:** write a small test for the next bit of behaviour, and watch it fail.
2. **Green:** write the simplest code that makes it pass.
3. **Refactor:** clean up the code and the tests while everything stays green.

Watching the test fail first matters: it proves the test can fail, and that it is checking what you think. Here is a compressed TDD session for a function that formats durations for a user interface. Each step added one test, then just enough code.

```python
# file: test_durations.py
import pytest

from durations import human_duration


# Step 1 (red, then green with: return f"{seconds}s")
def test_seconds_under_a_minute():
    assert human_duration(45) == "45s"


# Step 2: minutes appear; drove the divmod
def test_minutes_and_seconds():
    assert human_duration(125) == "2m 5s"


# Step 3: zero parts are dropped, except a lone zero
@pytest.mark.parametrize(("seconds", "text"), [(60, "1m"), (3600, "1h"), (0, "0s")])
def test_zero_parts_are_omitted(seconds, text):
    assert human_duration(seconds) == text


# Step 4: hours
def test_hours_minutes_seconds():
    assert human_duration(3725) == "1h 2m 5s"


# Step 5: the error case
def test_negative_durations_are_rejected():
    with pytest.raises(ValueError):
        human_duration(-1)
```

```python
# file: durations.py
def human_duration(seconds: int) -> str:
    """Format a whole number of seconds as e.g. '1h 2m 5s'."""
    if seconds < 0:
        raise ValueError(f"duration cannot be negative: {seconds}")
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    parts = [f"{value}{unit}" for value, unit in ((hours, "h"), (minutes, "m"), (secs, "s")) if value]
    return " ".join(parts) or "0s"
```

The final code came out of the refactor step after test 4: the first versions had a chain of `if` statements, which the table-driven comprehension replaced once all the tests were green.

What does the evidence say? Studies of TDD give mixed results. A careful 2017 experiment by Fucci and colleagues found that working in short, steady cycles explained the quality and productivity gains better than writing the test first did ([Fucci et al., 2017](https://doi.org/10.1109/TSE.2016.2616877)). A reasonable reading: small steps with fast feedback are what matter. TDD is one disciplined way to get them, and it is especially good for logic with clear inputs and outputs, bug fixes (write the failing test that reproduces the bug first) and code whose design you are unsure of.

### 7.5 End-to-end tests

End-to-end tests drive the real system as a user would: through a browser with Playwright or Selenium, or through the public HTTP API. Keep them few and focused on the paths that would hurt most if broken, such as sign-up, checkout and log-in. Give each test its own data so tests do not interfere, and treat a flaky end-to-end test as a bug in the test or the system, not as noise.

### 7.6 Exercises

1. Add a `SignupService` rule: names must be 1 to 50 characters. Drive it with TDD. How many red-green-refactor cycles did it take?
2. Write a fake `Clock` with `now()` and `advance(seconds)` methods, and use it to test a session that expires after 30 minutes.
3. Replace `create_autospec(Mailer, instance=True)` with a plain `Mock()` and change the service to call `mailer.sned(...)` by mistake. Which version of the test catches the typo?
4. Add a `delete(email)` method to the repository interface. Write the contract test first, then make both implementations pass it.

## Chapter 8: Refactoring

Refactoring is changing the structure of code without changing what it does, in small steps, with the tests passing after every step. It is how a codebase keeps its cost of change low as it grows, and it is a daily habit, not a project.

### 8.1 What refactoring is, and is not

Martin Fowler's definition is precise: a refactoring is “a change made to the internal structure of software to make it easier to understand and cheaper to modify without changing its observable behavior” ([Fowler, 2018](https://martinfowler.com/books/refactoring.html)). Two things follow.

- **Refactoring is not rewriting.** If the behaviour changes, or the code is broken for a day, it is not refactoring. Each step is small enough to keep everything working.
- **Refactoring needs tests.** Without tests, you cannot know that behaviour stayed the same. On untested code, write tests first (Section 8.5 and Chapter 15).

Keep refactoring and behaviour changes in separate commits. A reviewer can check a pure refactoring quickly (“does this change anything?”) and a pure feature change clearly (“is this the right behaviour?”). Mixed together, both checks get harder. Kent Beck's *Tidy First?* argues for exactly this separation of small structural “tidyings” from behaviour changes ([Beck, 2023](https://www.oreilly.com/library/view/tidy-first/9781098151232/)).

### 8.2 When to refactor

- **Before a change:** “make the change easy, then make the easy change”, in Kent Beck's phrase. If a feature is awkward to add, first reshape the code so it fits naturally, then add it. This is **preparatory refactoring**.
- **While reading:** when you finally understand a confusing function, put that understanding into the code with a better name or an extracted function, so the next reader does not have to rebuild it.
- **On the third repetition:** the **rule of three** says tolerate duplication once, wince at it twice, and remove it the third time, when you can see what really varies ([Fowler, 2018](https://martinfowler.com/books/refactoring.html)).

Do not refactor code you are not changing and nobody reads, or code about to be deleted. Do not refactor without tests on code where a mistake would be costly.

### 8.3 Code smells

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

### 8.4 A worked refactoring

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

### 8.5 Safe steps on code without tests

When code has no tests and is hard to test, you need a few refactorings safe enough to do without them, purely to make tests possible. Feathers calls the places where you can change behaviour without editing the code itself **seams** ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)). The most common moves:

- **Extract a pure function** from the middle of a long, untestable one, using your editor's automated extraction, and test the pure part.
- **Parameterise a dependency:** turn a hard-coded `datetime.now()`, `open()` or `requests.get()` into a parameter with the old behaviour as its default, so tests can pass a fake.
- **Wrap a global or a singleton** in a small function you can replace in tests.

Chapter 15 returns to legacy code at larger scale.

### 8.6 Let tools do the mechanical part

Modern editors perform rename, extract variable, extract function, inline and move automatically, updating every reference. PyCharm and VS Code with Pylance, or the `rope` library, do this for Python. Automated refactorings are safer than hand edits because the tool proves each reference is updated, though in a dynamic language like Python it can still miss uses through strings or `getattr`, so run the tests anyway.

Commit after each successful small step. If a step goes wrong, `git restore` takes you back to the last green state in seconds, which is far cheaper than debugging a half-finished change (the Git book in this series covers this workflow).

### 8.7 Exercises

1. Add a “family” plan to `billing_v1`: 20 per visit, 3 included hours, 5 per extra hour, guests free. What had to change? Now try adding it to `billing_v0`.
2. The statement must also be available as JSON. Add `format_statement_json` and a test, without touching `price_visits`.
3. Find a function in your own code with a repeated `if` on a type or status string. Decide whether the variants differ in data or in behaviour, and refactor to a lookup table or to polymorphism accordingly.
4. Pick one smell from the table in Section 8.3 that you have seen in real code. Write the before and after versions and a test that stays green across the change.

## Chapter 9: Design principles: SOLID and beyond

Design principles are compressed experience about one question: which code should depend on which, so that likely changes stay local. Use them to explain and test a design decision, not as rules to satisfy for their own sake.

### 9.1 The SOLID principles

Robert C. Martin gathered five object-oriented design principles in the early 2000s; Michael Feathers noticed their initials spelled SOLID ([Martin, 2000](https://web.archive.org/web/20150906155800/http://www.objectmentor.com/resources/articles/Principles_and_Patterns.pdf); [Martin, 2002](https://www.informit.com/store/agile-software-development-principles-patterns-and-9780135974445)). Each is described below with a Python example. Python's duck typing and first-class functions make several of them lighter to apply than in Java or C#, but the reasoning carries over.

### 9.2 Single responsibility principle

The usual slogan, “a class should do one thing”, is vague. Martin's later wording is sharper: **a module should be responsible to one, and only one, actor**, meaning one group of people who would ask for it to change ([Martin, 2017](https://www.pearson.com/en-us/subject-catalog/p/clean-architecture-a-craftsmans-guide-to-software-structure-and-design/P200000009528)).

An `Employee` class with `calculate_pay` (wanted by finance), `report_hours` (wanted by operations) and `save` (wanted by the database team) has three reasons to change. If pay and hours share a helper for counting overtime, a change requested by finance can silently break the operations report. Split along the lines of who asks for changes.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Timesheet:
    regular_hours: float
    overtime_hours: float


class PayCalculator:            # changes when finance changes pay rules
    def __init__(self, hourly_rate: float, overtime_multiplier: float = 1.5):
        self.hourly_rate = hourly_rate
        self.overtime_multiplier = overtime_multiplier

    def pay(self, sheet: Timesheet) -> float:
        overtime_rate = self.hourly_rate * self.overtime_multiplier
        return sheet.regular_hours * self.hourly_rate + sheet.overtime_hours * overtime_rate


class HoursReport:              # changes when operations changes the report
    def line(self, name: str, sheet: Timesheet) -> str:
        return f"{name}: {sheet.regular_hours + sheet.overtime_hours:g}h"


sheet = Timesheet(regular_hours=37.5, overtime_hours=4)
assert PayCalculator(20).pay(sheet) == 870.0
assert HoursReport().line("Ada", sheet) == "Ada: 41.5h"
```

### 9.3 Open–closed principle

Bertrand Meyer stated it in 1988: software entities should be **open for extension but closed for modification** ([Meyer, 1997](https://bertrandmeyer.com/OOSC2/)). In practice: when a new variant arrives, you should be able to add code rather than edit tested code. A registry of handlers is a common Python form.

```python
from typing import Callable

Exporter = Callable[[list[dict]], str]
EXPORTERS: dict[str, Exporter] = {}


def exporter(fmt: str):
    def register(func: Exporter) -> Exporter:
        EXPORTERS[fmt] = func
        return func
    return register


@exporter("csv")
def to_csv(rows: list[dict]) -> str:
    keys = list(rows[0])
    return "\n".join([",".join(keys)] + [",".join(str(r[k]) for k in keys) for r in rows])


@exporter("tsv")
def to_tsv(rows: list[dict]) -> str:
    return to_csv(rows).replace(",", "\t")


def export(rows: list[dict], fmt: str) -> str:
    try:
        return EXPORTERS[fmt](rows)
    except KeyError:
        raise ValueError(f"unsupported format {fmt!r}; choose from {sorted(EXPORTERS)}") from None


rows = [{"id": 1, "name": "Ada"}]
assert export(rows, "tsv") == "id\tname\n1\tAda"
# Adding JSON later means adding one decorated function; export() never changes.
```

Do not apply this everywhere in advance. Building extension points for variants that never arrive is speculative generality (Chapter 8). Apply it when a second variant appears and a third looks likely.

### 9.4 Liskov substitution principle

Barbara Liskov and Jeannette Wing defined the idea behind sound subtyping: anything true of objects of a base type should be true of objects of a subtype ([Liskov and Wing, 1994](https://doi.org/10.1145/197320.197383)). Code written against the base class must keep working, unchanged, when handed a subclass. In practice a subclass must not:

- demand more of its inputs than the parent (stronger preconditions),
- promise less about its results (weaker postconditions),
- break the parent's invariants, or
- raise exceptions the parent's callers do not expect.

The classic trap is a subclass that inherits methods it cannot honour.

```python
class Storage:
    def __init__(self):
        self._data: dict[str, bytes] = {}

    def read(self, key: str) -> bytes:
        return self._data[key]

    def write(self, key: str, value: bytes) -> None:
        self._data[key] = value


class ReadOnlyStorage(Storage):           # looks reasonable, violates LSP
    def write(self, key: str, value: bytes) -> None:
        raise PermissionError("read-only")


def save_report(storage: Storage, text: str) -> None:
    storage.write("report", text.encode())    # written against Storage's promise


save_report(Storage(), "ok")
try:
    save_report(ReadOnlyStorage(), "boom")
except PermissionError:
    pass   # code that worked for every Storage breaks for this "Storage"
```

The fix is to model the capabilities honestly: a `Readable` interface that both satisfy, and a `Writable` one that only the writable store satisfies. That is the next principle.

### 9.5 Interface segregation principle

**Clients should not be forced to depend on methods they do not use.** Many small, role-shaped interfaces beat one large one. Python's `typing.Protocol` makes role interfaces cheap: a class satisfies a protocol simply by having the right methods ([PEP 544](https://peps.python.org/pep-0544/)).

```python
from typing import Protocol


class Readable(Protocol):
    def read(self, key: str) -> bytes: ...


class Writable(Protocol):
    def write(self, key: str, value: bytes) -> None: ...


class MemoryStore:
    def __init__(self):
        self._data: dict[str, bytes] = {}

    def read(self, key: str) -> bytes:
        return self._data[key]

    def write(self, key: str, value: bytes) -> None:
        self._data[key] = value


class SnapshotStore:
    def __init__(self, data: dict[str, bytes]):
        self._data = dict(data)

    def read(self, key: str) -> bytes:
        return self._data[key]


def render(source: Readable, key: str) -> str:     # needs only reading
    return source.read(key).decode()


def save_report(target: Writable, text: str) -> None:
    target.write("report", text.encode())


live = MemoryStore()
save_report(live, "hello")
assert render(live, "report") == "hello"
assert render(SnapshotStore({"report": b"frozen"}), "report") == "frozen"
# save_report(SnapshotStore({}), "x") is rejected by a type checker, before it runs.
```

The same idea in Java, where interfaces are explicit, looks like this.

```java
import java.util.HashMap;
import java.util.Map;

public class Segregation {
    interface Readable { String read(String key); }
    interface Writable { void write(String key, String value); }

    static class MemoryStore implements Readable, Writable {
        private final Map<String, String> data = new HashMap<>();
        public String read(String key) { return data.get(key); }
        public void write(String key, String value) { data.put(key, value); }
    }

    static String render(Readable source) { return source.read("report"); }

    public static void main(String[] args) {
        MemoryStore store = new MemoryStore();
        store.write("report", "hello");
        if (!render(store).equals("hello")) throw new AssertionError();
        System.out.println("ok");
    }
}
```

### 9.6 Dependency inversion principle

**High-level policy should not depend on low-level details; both should depend on abstractions.** The business rule “send overdue invoices a reminder” should not import an SMTP library. It should depend on a small `Notifier` interface that it owns, and the SMTP adapter should implement that interface. The source-code dependency then points from the detail to the policy, the opposite of the flow of control, which is why it is called inversion.

```python
from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class Invoice:
    number: str
    customer_email: str
    due: date
    paid: bool


class Notifier(Protocol):                    # owned by the policy
    def notify(self, to: str, message: str) -> None: ...


def remind_overdue(invoices: list[Invoice], today: date, notifier: Notifier) -> int:
    overdue = [inv for inv in invoices if not inv.paid and inv.due < today]
    for inv in overdue:
        notifier.notify(inv.customer_email, f"Invoice {inv.number} was due on {inv.due}.")
    return len(overdue)


class RecordingNotifier:                     # a detail; SMTP or SMS would be others
    def __init__(self):
        self.sent: list[tuple[str, str]] = []

    def notify(self, to: str, message: str) -> None:
        self.sent.append((to, message))


notifier = RecordingNotifier()
invoices = [
    Invoice("A-1", "a@x.io", date(2026, 11, 30), paid=False),
    Invoice("A-2", "b@x.io", date(2026, 11, 30), paid=True),
    Invoice("A-3", "c@x.io", date(2027, 1, 15), paid=False),
]
assert remind_overdue(invoices, date(2026, 12, 21), notifier) == 1
assert notifier.sent == [("a@x.io", "Invoice A-1 was due on 2026-11-30.")]
```

Passing collaborators in through the constructor or as parameters, as here, is called **dependency injection**. In Python you rarely need a framework for it: build the real objects in one place near the program's entry point (the **composition root**) and pass them down.

### 9.7 Principles beyond SOLID

- **DRY, “don't repeat yourself”:** “every piece of knowledge must have a single, unambiguous, authoritative representation within a system” ([Hunt and Thomas, 2019](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)). DRY is about knowledge, not text. Two functions that look alike but encode different business rules should stay separate, because they will change for different reasons. Merging them creates coupling that is worse than the duplication.
- **YAGNI, “you aren't gonna need it”:** from Extreme Programming. Do not build features or flexibility until a real need arrives; the cost of carrying unused code is paid every day ([Fowler, 2015](https://martinfowler.com/bliki/Yagni.html)).
- **KISS, “keep it simple”:** prefer the simplest design that meets today's needs. Simple is not the same as easy or short; it means few interwoven concepts.
- **Separation of concerns:** Edsger Dijkstra's term for studying one aspect of a problem in isolation from others ([Dijkstra, 1974](https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD447.html)). Layers, modules and the functional-core pattern of Chapter 3 all apply it.
- **Principle of least astonishment:** a function, API or user interface should behave the way its users expect. If a reasonable reader would be surprised, change the behaviour or the name.
- **Be careful with Postel's law.** “Be liberal in what you accept” made early internet protocols interoperable, but accepting malformed input also creates ambiguity and security holes. RFC 9413 discusses the costs ([Thomson and Schinazi, 2023](https://www.rfc-editor.org/rfc/rfc9413)). Inside your own system, prefer to reject bad input clearly.

### 9.8 When principles conflict

They often do. DRY pushes toward shared code; SRP and loose coupling push toward separate code. YAGNI says do not add the extension point; OCP says design for extension. The way through is to ask the underlying question each principle answers: **when this likely change arrives, how many places must I edit, and how sure can I be that nothing else broke?** Prefer the design that makes the answer “one, and very sure” for the changes you actually expect.

### 9.9 Exercises

1. Find a class in your code that more than one group of people would ask to change. Sketch how you would split it along those lines.
2. Add a `json` exporter to the registry in Section 9.3 without editing `export`. Then write a test that fails if someone registers two exporters under the same name.
3. Write a `Rectangle` class with `set_width` and `set_height`, and a `Square` subclass. Write a function that works for rectangles but breaks for squares. How would you redesign the types so the problem cannot occur?
4. Take a function in your code that imports a database or HTTP library directly. Introduce a protocol for what it needs, inject the real implementation from the entry point, and write a test with a fake.

## Chapter 10: Design patterns in Python

A design pattern is a named, reusable answer to a design problem that keeps recurring. The value is mostly the shared vocabulary: saying “put an adapter in front of the vendor client” communicates a whole design in five words. In Python, many classic patterns shrink to a function or a few lines, so learn the problem each one solves rather than its class diagram.

### 10.1 Where patterns come from

The architect Christopher Alexander described patterns for buildings and towns in the 1970s. Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, the “Gang of Four”, applied the idea to object-oriented software in 1994 and catalogued 23 patterns in three groups: **creational** (how objects are made), **structural** (how they are composed) and **behavioural** (how they share responsibility) ([Gamma et al., 1994](https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610)).

Many of those patterns work around limits of C++ and early Java. In 1996 Peter Norvig showed that 16 of the 23 become invisible or much simpler in languages with first-class functions and dynamic types ([Norvig, 1996](https://norvig.com/design-patterns/)). Python is such a language. Brandon Rhodes's *Python Patterns Guide* walks through which patterns Python makes unnecessary and which still matter ([Rhodes](https://python-patterns.guide/)).

| Pattern | Problem it solves | Usual Python form |
| --- | --- | --- |
| Strategy | Swap an algorithm at run time | Pass a function |
| Factory | Decide which class to build | A function or `@classmethod` |
| Adapter | Make an existing interface fit the one you need | A small wrapper class |
| Decorator | Add behaviour around an object without changing it | Wrapper class, or a `@decorator` for functions |
| Facade | Give a complex subsystem a simple front | A module or class with a few functions |
| Observer | Notify many listeners of an event | A list of callbacks |
| Command | Treat a request as an object (queue, log, undo) | A small object or a closure |
| Iterator | Walk a collection without exposing its structure | A generator |
| Template method | Fix an algorithm's skeleton, vary steps | Pass step functions, or override hooks |
| Singleton | Exactly one instance | A module-level object; usually avoid |

### 10.2 Strategy

**Problem:** several interchangeable algorithms, chosen at run time. In Java the classic answer is an interface with one class per algorithm. In Python, a function already is an object you can pass around.

```python
from typing import Callable

Pricing = Callable[[float], float]


def regular(amount: float) -> float:
    return amount


def black_friday(amount: float) -> float:
    return round(amount * 0.7, 2)


def bulk(threshold: float, rate: float) -> Pricing:
    """A strategy factory: returns a configured strategy."""
    def price(amount: float) -> float:
        return round(amount * (1 - rate), 2) if amount >= threshold else amount
    return price


def checkout(amount: float, pricing: Pricing = regular) -> float:
    return pricing(amount)


assert checkout(100) == 100
assert checkout(100, black_friday) == 70.0
assert checkout(100, bulk(threshold=80, rate=0.1)) == 90.0
assert checkout(50, bulk(threshold=80, rate=0.1)) == 50
```

Use a class when a strategy needs several related methods or carries significant state. Otherwise a function, or a closure as in `bulk`, is the simplest strategy there is.

### 10.3 Factory

**Problem:** callers need an object but should not decide, or know, which concrete class to build. A plain function is a factory, and an alternative constructor as a `@classmethod` is the idiomatic way to offer several ways of making the same class.

```python
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class DateRange:
    start: date
    end: date

    def __post_init__(self):
        if self.end < self.start:
            raise ValueError("end before start")

    @classmethod
    def from_iso(cls, text: str) -> "DateRange":
        start, end = text.split("/")
        return cls(date.fromisoformat(start), date.fromisoformat(end))

    @classmethod
    def single_day(cls, day: date) -> "DateRange":
        return cls(day, day)

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1


assert DateRange.from_iso("2026-12-24/2026-12-26").days == 3
assert DateRange.single_day(date(2026, 12, 25)).days == 1
```

The standard library does the same: `datetime.fromisoformat`, `dict.fromkeys` and `int.from_bytes` are all alternative constructors.

### 10.4 Adapter

**Problem:** you have code that expects one interface and a class (often third-party) that offers another. An adapter translates between them. Adapters are also how you follow “don't mock what you don't own” (Chapter 7): your code depends on your interface, and only the adapter knows the vendor.

```python
from typing import Protocol


class VendorWeatherClient:                     # third-party; we cannot change it
    def fetch(self, lat: float, lon: float) -> dict:
        return {"main": {"temp": 291.15}, "name": "Bristol"}   # kelvin


class Weather(Protocol):                       # the interface our code wants
    def celsius_at(self, lat: float, lon: float) -> float: ...


class VendorWeatherAdapter:
    def __init__(self, client: VendorWeatherClient):
        self._client = client

    def celsius_at(self, lat: float, lon: float) -> float:
        kelvin = self._client.fetch(lat, lon)["main"]["temp"]
        return round(kelvin - 273.15, 1)


def coat_advice(weather: Weather, lat: float, lon: float) -> str:
    return "bring a coat" if weather.celsius_at(lat, lon) < 15 else "no coat needed"


assert coat_advice(VendorWeatherAdapter(VendorWeatherClient()), 51.45, -2.59) == "no coat needed"
```

If the vendor changes its response format or you switch vendors, only the adapter changes.

### 10.5 Decorator

**Problem:** add behaviour such as caching, logging, timing or retries around something, without changing it or its callers. The Gang of Four decorator wraps an object behind the same interface. Python's `@decorator` syntax is a related language feature for wrapping functions ([PEP 318](https://peps.python.org/pep-0318/)).

```python
import functools


class Stats:
    def __init__(self):
        self.calls = 0


def counted(stats: Stats):
    def decorate(func):
        @functools.wraps(func)                 # keeps name and docstring
        def wrapper(*args, **kwargs):
            stats.calls += 1
            return func(*args, **kwargs)
        return wrapper
    return decorate


stats = Stats()


@functools.lru_cache(maxsize=None)
@counted(stats)          # counts real computations, below the cache
def fib(n: int) -> int:
    """nth Fibonacci number."""
    return n if n < 2 else fib(n - 1) + fib(n - 2)


assert fib(30) == 832040
assert fib.__name__ == "fib" and fib.__doc__ == "nth Fibonacci number."
assert stats.calls == 31   # fib(0)..fib(30), each computed once
```

Object decorators follow the same idea with classes: a `CachingWeather` that implements `Weather`, holds another `Weather`, and adds a cache. Because both share the interface, callers cannot tell the difference, and decorators can be stacked.

### 10.6 Observer

**Problem:** when something happens, several unrelated parts of the program need to react, and the source should not know about them. Keep a list of listeners and call each one.

```python
from collections import defaultdict
from typing import Callable

Handler = Callable[[dict], None]


class EventBus:
    def __init__(self):
        self._handlers: dict[str, list[Handler]] = defaultdict(list)

    def subscribe(self, event: str, handler: Handler) -> None:
        self._handlers[event].append(handler)

    def publish(self, event: str, payload: dict) -> None:
        for handler in self._handlers[event]:
            handler(payload)


bus = EventBus()
emails, stock_changes = [], []
bus.subscribe("order_placed", lambda o: emails.append(f"confirm {o['id']} to {o['email']}"))
bus.subscribe("order_placed", lambda o: stock_changes.append((o["sku"], -o["qty"])))

bus.publish("order_placed", {"id": 7, "email": "ada@x.io", "sku": "pen", "qty": 2})

assert emails == ["confirm 7 to ada@x.io"]
assert stock_changes == [("pen", -2)]
```

The ordering code no longer imports email or stock code. The cost is that control flow is now indirect: reading `publish` does not tell you what happens. Keep event names few and documented, and watch for handlers that fail, since one exception here stops the remaining handlers. Chapter 11 scales this idea up to event-driven architecture.

### 10.7 Command

**Problem:** you want to queue, log, retry or undo requests. Turn each request into an object with an `execute` method, and, for undo, an `undo` method.

```python
from dataclasses import dataclass, field


@dataclass
class Document:
    text: str = ""


@dataclass
class Insert:
    position: int
    content: str

    def execute(self, doc: Document) -> None:
        doc.text = doc.text[: self.position] + self.content + doc.text[self.position :]

    def undo(self, doc: Document) -> None:
        doc.text = doc.text[: self.position] + doc.text[self.position + len(self.content) :]


@dataclass
class Editor:
    doc: Document = field(default_factory=Document)
    history: list = field(default_factory=list)

    def run(self, command) -> None:
        command.execute(self.doc)
        self.history.append(command)

    def undo(self) -> None:
        self.history.pop().undo(self.doc)


editor = Editor()
editor.run(Insert(0, "Hello"))
editor.run(Insert(5, " world"))
assert editor.doc.text == "Hello world"
editor.undo()
assert editor.doc.text == "Hello"
```

Task queues such as Celery, and event-sourced systems, are this pattern at system scale: requests become serialisable messages that can be stored and replayed.

### 10.8 Iterator

**Problem:** walk through items one at a time without exposing how they are stored, and without loading everything into memory. Python builds this into the language: any generator function is an iterator ([Python glossary, generator](https://docs.python.org/3/glossary.html#term-generator)).

```python
from typing import Iterator


def read_batches(lines: Iterator[str], size: int) -> Iterator[list[str]]:
    batch: list[str] = []
    for line in lines:
        batch.append(line.rstrip("\n"))
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


lines = iter(f"row {n}\n" for n in range(5))
assert list(read_batches(lines, 2)) == [["row 0", "row 1"], ["row 2", "row 3"], ["row 4"]]
```

Because it is lazy, the same function processes a file of ten billion lines in constant memory.

### 10.9 Singleton, and why to be wary

**Problem:** exactly one instance should exist, such as a configuration or a connection pool. In Python, a module is already a singleton: it is imported once, and every importer shares it. A module-level instance (`settings = Settings()`) is usually all you need.

Be cautious, though. A singleton is global state. Code that reaches for it hides a dependency, and tests that change it leak into each other. Prefer creating the one instance at the composition root and passing it in (Chapter 9), which gives you a single instance without the hidden coupling.

### 10.10 Using patterns well

- **Start from the problem.** Reach for a pattern when you feel the pain it addresses, such as a growing `if` chain over algorithms (Strategy) or a vendor API leaking everywhere (Adapter).
- **Prefer the lightest form.** A function beats a one-method class; a dictionary of functions beats a class hierarchy when variants differ only in behaviour.
- **Name it.** If you do use a pattern, say so in a name or docstring (`PaymentGatewayAdapter`), so readers recognise the shape.
- **Beyond the Gang of Four.** For business applications, Martin Fowler's *Patterns of Enterprise Application Architecture* names patterns such as Repository, Unit of Work and Data Mapper ([Fowler, 2002](https://martinfowler.com/books/eaa.html)); *Architecture Patterns with Python* applies several of them in Python ([Percival and Gregory, 2020](https://www.cosmicpython.com/)).

### 10.11 Exercises

1. Turn the `if plan == ...` chain from Chapter 8's original billing code into the Strategy pattern using functions. Compare it with the data-driven version from Chapter 8. When would each be better?
2. Write a `CachingWeather` object decorator for the `Weather` protocol that remembers results for the same coordinates. Test that the wrapped client is called only once for repeated requests.
3. Make the `EventBus` robust: if one handler raises, the others should still run, and the errors should be collected and reported. Write the tests first.
4. Add a `Delete` command to the editor with working undo. Then add `redo`.

## Chapter 11: Architecture: layers, ports and adapters, services, events

Architecture is the set of decisions that are expensive to change later: how the system is split into parts, which parts may depend on which, and how they communicate. The goal is the same as at the function level, only bigger: keep the business rules independent of the details, so that databases, frameworks and delivery mechanisms can change without rewriting what the business actually does.

### 11.1 Layers

The oldest architectural pattern is the **layered architecture**: presentation (user interface or HTTP), application (use cases), domain (business rules) and infrastructure (databases, email, external APIs). The rule is that each layer may depend only on the layers below it.

Layers give a first, easy split, but the classic version has a flaw: if the domain sits above infrastructure, the business rules import the database code. A change of database, or a slow database in tests, then reaches the heart of the system.

### 11.2 Ports and adapters

Alistair Cockburn's **hexagonal architecture**, also called **ports and adapters**, fixes that flaw by inverting the bottom dependency ([Cockburn, 2005](https://alistair.cockburn.us/hexagonal-architecture/)). The application core, holding the domain and use cases, sits in the middle and depends on nothing outside itself. It declares **ports**: interfaces for what it needs (a repository, a payment gateway, a clock) and for what it offers (its use cases). **Adapters** on the outside implement those ports for specific technologies: a PostgreSQL repository, a Stripe gateway, a Flask HTTP handler, a command-line interface.

Robert C. Martin's **clean architecture** and Jeffrey Palermo's **onion architecture** are variations on the same idea. Martin states it as the **dependency rule**: source-code dependencies point only inward, toward higher-level policy ([Martin, 2017](https://www.pearson.com/en-us/subject-catalog/p/clean-architecture-a-craftsmans-guide-to-software-structure-and-design/P200000009528)). It is the dependency inversion principle of Chapter 9 applied to a whole system.

Here is a small library-loans system built that way. The layout would be four packages; for the book they are shown as consecutive files.

```python
# file: library/domain.py
"""Pure business rules. Imports nothing from the rest of the system."""
from dataclasses import dataclass, field
from datetime import date, timedelta

LOAN_PERIOD = timedelta(days=21)
MAX_LOANS = 3


class LoanRefused(Exception):
    pass


@dataclass
class Member:
    member_id: str
    loans: dict[str, date] = field(default_factory=dict)   # isbn -> due date

    def borrow(self, isbn: str, today: date) -> date:
        if any(due < today for due in self.loans.values()):
            raise LoanRefused("member has overdue books")
        if len(self.loans) >= MAX_LOANS:
            raise LoanRefused(f"limit of {MAX_LOANS} loans reached")
        due = today + LOAN_PERIOD
        self.loans[isbn] = due
        return due


@dataclass(frozen=True)
class BookBorrowed:
    member_id: str
    isbn: str
    due: date
```

```python
# file: library/ports.py
"""Interfaces the application needs. Owned by the core, implemented outside."""
from datetime import date
from typing import Protocol

from library.domain import Member


class Members(Protocol):
    def get(self, member_id: str) -> Member: ...
    def save(self, member: Member) -> None: ...


class Clock(Protocol):
    def today(self) -> date: ...


class EventPublisher(Protocol):
    def publish(self, event: object) -> None: ...
```

```python
# file: library/service.py
"""Use cases: orchestrate domain objects through ports. No technology here."""
from library.domain import BookBorrowed
from library.ports import Clock, EventPublisher, Members


class LoanService:
    def __init__(self, members: Members, clock: Clock, events: EventPublisher):
        self._members, self._clock, self._events = members, clock, events

    def borrow(self, member_id: str, isbn: str) -> str:
        member = self._members.get(member_id)
        due = member.borrow(isbn, self._clock.today())
        self._members.save(member)
        self._events.publish(BookBorrowed(member_id, isbn, due))
        return due.isoformat()
```

```python
# file: library/adapters.py
"""Technology-specific implementations of the ports."""
import json
import sqlite3
from datetime import date

from library.domain import Member


class SqliteMembers:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS members (id TEXT PRIMARY KEY, loans TEXT NOT NULL)")

    def get(self, member_id: str) -> Member:
        row = self._conn.execute("SELECT loans FROM members WHERE id = ?", (member_id,)).fetchone()
        loans = {isbn: date.fromisoformat(d) for isbn, d in json.loads(row[0]).items()} if row else {}
        return Member(member_id, loans)

    def save(self, member: Member) -> None:
        loans = json.dumps({isbn: d.isoformat() for isbn, d in member.loans.items()})
        with self._conn:
            self._conn.execute("INSERT OR REPLACE INTO members (id, loans) VALUES (?, ?)", (member.member_id, loans))


class FixedClock:
    def __init__(self, day: date):
        self.day = day

    def today(self) -> date:
        return self.day


class ListPublisher:
    def __init__(self):
        self.events: list[object] = []

    def publish(self, event: object) -> None:
        self.events.append(event)
```

The **composition root** wires adapters into the core. In a real program it lives in `main.py` or the web framework's start-up code; here it is a test.

```python
# file: test_library.py
import sqlite3
from datetime import date

import pytest

from library.adapters import FixedClock, ListPublisher, SqliteMembers
from library.domain import BookBorrowed, LoanRefused
from library.service import LoanService


@pytest.fixture
def parts():
    conn = sqlite3.connect(":memory:")
    clock, events = FixedClock(date(2026, 12, 1)), ListPublisher()
    yield LoanService(SqliteMembers(conn), clock, events), clock, events
    conn.close()


def test_borrowing_sets_a_due_date_and_publishes_an_event(parts):
    service, _, events = parts
    assert service.borrow("m1", "978-0201633610") == "2026-12-22"
    assert events.events == [BookBorrowed("m1", "978-0201633610", date(2026, 12, 22))]


def test_members_with_overdue_books_cannot_borrow(parts):
    service, clock, _ = parts
    service.borrow("m1", "isbn-1")
    clock.day = date(2027, 1, 5)            # the first loan is now overdue
    with pytest.raises(LoanRefused, match="overdue"):
        service.borrow("m1", "isbn-2")


def test_loan_limit(parts):
    service, _, _ = parts
    for n in range(3):
        service.borrow("m2", f"isbn-{n}")
    with pytest.raises(LoanRefused, match="limit"):
        service.borrow("m2", "isbn-9")
```

Look at the imports: `domain.py` imports nothing of ours; `service.py` imports only the domain and ports; only `adapters.py` imports `sqlite3`. Swapping SQLite for PostgreSQL, or adding a web interface beside the command line, touches only the outer ring. The trade-off is more files and some indirection, so this structure pays off for systems with real business rules and a long life, not for a fifty-line script.

### 11.3 Monolith, modular monolith, services

A **monolith** is one deployable unit. A **microservice architecture** splits the system into independently deployable services, each owning its data and communicating over the network ([Lewis and Fowler, 2014](https://martinfowler.com/articles/microservices.html)).

Services buy independent deployment and scaling, and let teams work without stepping on each other. They cost a great deal: network calls fail and are slow, data is spread across databases so transactions are hard, and debugging spans many processes. Martin Fowler's advice is **monolith first**: start with a well-structured monolith and split out services only when you understand where the boundaries are and have a reason to pay the cost ([Fowler, 2015](https://martinfowler.com/bliki/MonolithFirst.html)).

The middle ground is a **modular monolith**: one deployable unit, divided internally into modules with enforced boundaries (Chapter 4's import rules), each owning its own tables. It gives most of the design benefits of services at a fraction of the operational cost, and makes a later split far easier because the seams already exist.

Whatever you choose, **Conway's law** applies: systems tend to mirror the communication structure of the organisations that build them ([Conway, 1968](https://www.melconway.com/Home/Committees_Paper.html)). Draw service boundaries where team boundaries are, or expect friction.

### 11.4 Event-driven architecture

In the library example, `LoanService` publishes a `BookBorrowed` event instead of calling the email and analytics code directly. That is the Observer pattern from Chapter 10 at system scale. Other parts of the system subscribe and react: one sends a confirmation email, another updates a reading-statistics dashboard.

Events decouple the producer from consumers it does not need to know about, and make it easy to add consumers later. Their costs are real:

- **Eventual consistency:** consumers react a little later, so different parts of the system briefly disagree. The user interface must cope with that.
- **Harder debugging:** a request's effects are scattered over handlers and time. Correlation IDs in every event and log line make the trail followable.
- **Delivery guarantees:** message brokers usually deliver **at least once**, so consumers must be idempotent (Chapter 5).
- **The dual-write problem:** if a service saves to its database and then publishes to a broker, a crash between the two loses the event or publishes one for a change that never committed. The **transactional outbox** pattern solves this: write the event to an `outbox` table in the same database transaction as the change, and have a separate process relay outbox rows to the broker ([Richardson, microservices.io](https://microservices.io/patterns/data/transactional-outbox.html)).

```python
import json
import sqlite3

conn = sqlite3.connect(":memory:")
conn.executescript("""
    CREATE TABLE stock (sku TEXT PRIMARY KEY, qty INTEGER NOT NULL);
    CREATE TABLE outbox (id INTEGER PRIMARY KEY, topic TEXT, payload TEXT, sent INTEGER DEFAULT 0);
    INSERT INTO stock VALUES ('pen', 10);
""")


def reserve(sku: str, qty: int) -> None:
    with conn:   # one transaction: both rows commit, or neither does
        conn.execute("UPDATE stock SET qty = qty - ? WHERE sku = ?", (qty, sku))
        conn.execute("INSERT INTO outbox (topic, payload) VALUES (?, ?)",
                     ("stock_reserved", json.dumps({"sku": sku, "qty": qty})))


def relay(publish) -> int:
    rows = conn.execute("SELECT id, topic, payload FROM outbox WHERE sent = 0 ORDER BY id").fetchall()
    for row_id, topic, payload in rows:
        publish(topic, json.loads(payload))     # may be retried: consumers must be idempotent
        with conn:
            conn.execute("UPDATE outbox SET sent = 1 WHERE id = ?", (row_id,))
    return len(rows)


reserve("pen", 3)
published = []
assert relay(lambda topic, payload: published.append((topic, payload))) == 1
assert published == [("stock_reserved", {"sku": "pen", "qty": 3})]
assert conn.execute("SELECT qty FROM stock").fetchone() == (7,)
assert relay(lambda *a: None) == 0     # nothing left to send
```

### 11.5 Recording decisions

Architectural decisions outlive the people who made them. An **architecture decision record (ADR)** is a short document, kept in the repository, that records one decision: its context, the decision, and its consequences. Michael Nygard proposed the format in 2011, and it is now widespread ([Nygard, 2011](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)). Chapter 14 gives a template.

When a decision is later reversed, write a new ADR that supersedes the old one rather than editing history. The trail of reasons is the valuable part.

### 11.6 Exercises

1. Add a `return_book` use case to the library. Which files change? Did any adapter change?
2. Write an in-memory `Members` adapter and run the same tests against both adapters, as in Chapter 7's contract tests.
3. List the modules of a system you know, and draw the dependencies between them. Which arrows point from business rules to technology? Pick one and invert it with a port.
4. Your team wants to split a monolith into five microservices. Write the list of questions you would want answered first, covering data ownership, transactions, deployment and team structure.

## Chapter 12: Designing APIs

An API is a promise to other programmers, and promises are hard to take back. Design every public interface, from a function signature to an HTTP endpoint, so that it is easy to use correctly, hard to use wrongly, and able to grow without breaking the people who already depend on it.

### 12.1 What makes an API good

Joshua Bloch's talk *How to Design a Good API and Why it Matters* summarises decades of library design at Sun and Google ([Bloch, 2006](https://doi.org/10.1145/1176617.1176622)). Its main points hold for any language:

- **Easy to learn and use, even without documentation.** Names and shapes should follow the conventions of the language and of the rest of the API.
- **Hard to misuse.** The easiest call to write should be the correct one. Invalid combinations should be impossible to express or should fail immediately.
- **As small as possible, but no smaller.** “When in doubt, leave it out.” You can add a function later; you can almost never remove one.
- **Implementation details stay hidden.** Anything callers can observe, they will come to rely on.

That last point has a name. **Hyrum's law**: with enough users, every observable behaviour of your system will be depended on by somebody, whatever the documentation promises ([Wright, hyrumslaw.com](https://www.hyrumslaw.com/)). The order of a dictionary you return, the exact text of an error message and how long a call takes all become part of your API in practice.

### 12.2 Function and library APIs in Python

Earlier chapters covered the building blocks: clear names (Chapter 2), few parameters and keyword-only flags (Chapter 3), and precise exceptions (Chapter 5). Three more habits matter for code other people import.

**Accept general types, return specific ones.** A function that only iterates should accept any `Iterable`, not just `list`. A function should return a concrete, documented type, so callers know what they can do with it.

**Make the safe choice the default.** If a function can verify TLS certificates, verification is on unless a caller explicitly turns it off, and the parameter to turn it off has an alarming name.

**Evolve without breaking.** Add new parameters with defaults at the end, or as keyword-only. When you must remove or rename something, deprecate it first: keep it working for at least one release, emit a `DeprecationWarning` that says what to use instead, and remove it later ([Python, warnings module](https://docs.python.org/3/library/warnings.html)).

```python
import warnings


def fetch_report(report_id: str, *, timeout_seconds: float = 30.0, timeout: float | None = None) -> str:
    if timeout is not None:
        warnings.warn(
            "fetch_report(timeout=...) is deprecated; use timeout_seconds=... instead",
            DeprecationWarning,
            stacklevel=2,           # point the warning at the caller's line
        )
        timeout_seconds = timeout
    return f"report {report_id} (timeout {timeout_seconds:g}s)"


assert fetch_report("r1") == "report r1 (timeout 30s)"
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    assert fetch_report("r1", timeout=5) == "report r1 (timeout 5s)"
assert caught[0].category is DeprecationWarning
assert "timeout_seconds" in str(caught[0].message)
```

### 12.3 Version numbers that mean something

**Semantic Versioning** gives version numbers a contract: MAJOR.MINOR.PATCH, where you bump PATCH for backwards-compatible bug fixes, MINOR for backwards-compatible additions, and MAJOR for anything that breaks existing callers ([Semantic Versioning 2.0.0](https://semver.org/)). Python packaging uses its own version scheme, which is compatible with this style ([PEP 440](https://peps.python.org/pep-0440/)).

The hard part is honesty about what counts as breaking. Removing a function obviously breaks callers. So, by Hyrum's law, can changing a default, raising a different exception, or returning results in a different order. Keep a changelog that lists such changes under each release ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/)).

### 12.4 HTTP APIs: resources and methods

For web APIs, the most common style organises the API around **resources** (nouns such as `/orders` and `/orders/42`) acted on by the standard HTTP **methods**. The meanings of the methods are defined in RFC 9110, *HTTP Semantics* ([Fielding, Nottingham and Reschke, 2022](https://www.rfc-editor.org/rfc/rfc9110)). The style descends from Roy Fielding's description of REST ([Fielding, 2000](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm)), although most “REST APIs” use only part of it.

| Method | Use | Safe | Idempotent |
| --- | --- | --- | --- |
| GET | Read a resource or collection | Yes | Yes |
| POST | Create a resource, or run an action | No | No |
| PUT | Replace a resource completely | No | Yes |
| PATCH | Change part of a resource | No | Not necessarily |
| DELETE | Remove a resource | No | Yes |

**Safe** means the request does not change server state, so clients, caches and crawlers may repeat it freely. **Idempotent** means sending it twice has the same effect as sending it once, so clients may retry it after a timeout. A `GET` that deletes something, a pattern that turns up surprisingly often, breaks both promises.

Status codes tell clients what happened without parsing the body: `200 OK`, `201 Created` (with a `Location` header), `204 No Content`, `400 Bad Request` for malformed input, `401` for missing authentication, `403` for an authenticated caller without permission, `404 Not Found`, `409 Conflict`, `422 Unprocessable Content` for well-formed but invalid input, `429 Too Many Requests`, and `5xx` for server failures.

### 12.5 Errors that clients can act on

Return errors in one consistent, machine-readable shape. RFC 9457, *Problem Details for HTTP APIs*, defines a standard JSON format with `type`, `title`, `status`, `detail` and `instance` fields, plus any extension fields you need ([Nottingham, Wilde and Dalal, 2023](https://www.rfc-editor.org/rfc/rfc9457)).

Here is a small orders API written as a WSGI application, using only the standard library so it can be tested without a network ([PEP 3333](https://peps.python.org/pep-3333/)). Real projects would use a framework such as Flask, FastAPI or Django, but the design questions are the same.

```python
import io
import json
from wsgiref.util import setup_testing_defaults

ORDERS: dict[int, dict] = {}


def problem(start_response, status: int, title: str, detail: str, **extra):
    body = json.dumps({"type": "about:blank", "title": title, "status": status, "detail": detail, **extra})
    start_response(f"{status} {title}", [("Content-Type", "application/problem+json")])
    return [body.encode()]


def send_json(start_response, status: str, payload, headers=()):
    start_response(status, [("Content-Type", "application/json"), *headers])
    return [json.dumps(payload).encode()]


def app(environ, start_response):
    method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
    if path == "/orders" and method == "POST":
        try:
            size = int(environ.get("CONTENT_LENGTH") or 0)
            data = json.loads(environ["wsgi.input"].read(size))
        except json.JSONDecodeError:
            return problem(start_response, 400, "Bad Request", "body is not valid JSON")
        errors = {}
        if not isinstance(data.get("sku"), str) or not data["sku"]:
            errors["sku"] = "required, non-empty string"
        if not isinstance(data.get("quantity"), int) or data["quantity"] < 1:
            errors["quantity"] = "required, integer of at least 1"
        if errors:
            return problem(start_response, 422, "Unprocessable Content", "order is invalid", errors=errors)
        order_id = len(ORDERS) + 1
        ORDERS[order_id] = {"id": order_id, "sku": data["sku"], "quantity": data["quantity"]}
        return send_json(start_response, "201 Created", ORDERS[order_id], [("Location", f"/orders/{order_id}")])
    if path.startswith("/orders/") and method == "GET":
        order = ORDERS.get(int(path.rsplit("/", 1)[1])) if path.rsplit("/", 1)[1].isdigit() else None
        if order is None:
            return problem(start_response, 404, "Not Found", f"no order at {path}")
        return send_json(start_response, "200 OK", order)
    return problem(start_response, 405, "Method Not Allowed", f"{method} {path} is not supported")


def call(method: str, path: str, body: dict | bytes | None = None):
    raw = body if isinstance(body, bytes) else json.dumps(body).encode() if body is not None else b""
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path,
               "CONTENT_LENGTH": str(len(raw)), "wsgi.input": io.BytesIO(raw)}
    setup_testing_defaults(environ)
    seen = {}
    def start_response(status, headers):
        seen["status"], seen["headers"] = status, dict(headers)
    payload = json.loads(b"".join(app(environ, start_response)))
    return seen["status"], seen["headers"], payload


status, headers, order = call("POST", "/orders", {"sku": "pen", "quantity": 2})
assert status == "201 Created" and headers["Location"] == "/orders/1"
assert call("GET", "/orders/1")[2] == {"id": 1, "sku": "pen", "quantity": 2}

status, headers, err = call("POST", "/orders", {"sku": "", "quantity": 0})
assert status.startswith("422") and headers["Content-Type"] == "application/problem+json"
assert set(err["errors"]) == {"sku", "quantity"}           # every problem reported at once

assert call("POST", "/orders", b"{not json")[0].startswith("400")
assert call("GET", "/orders/99")[0].startswith("404")
```

Notice three choices. Validation reports every invalid field at once, so a client fixes them in one round trip. The `201` response says where the new resource lives. And every error, whatever went wrong, has the same shape, so a client needs one error-handling path.

### 12.6 Pagination, retries and versioning

**Paginate every collection** from day one. Adding pagination later breaks every client that assumed it got everything. **Cursor-based pagination** returns an opaque token pointing just past the last item; unlike page numbers, it stays correct when items are inserted or deleted between requests.

```python
import base64
import json


def encode_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"after": last_id}).encode()).decode()


def decode_cursor(cursor: str | None) -> int:
    return json.loads(base64.urlsafe_b64decode(cursor))["after"] if cursor else 0


def list_page(items: list[dict], cursor: str | None = None, limit: int = 2) -> dict:
    after = decode_cursor(cursor)
    page = [item for item in items if item["id"] > after][:limit]
    more = bool(page) and any(item["id"] > page[-1]["id"] for item in items)
    return {"items": page, "next_cursor": encode_cursor(page[-1]["id"]) if more else None}


items = [{"id": n} for n in range(1, 6)]
first = list_page(items)
items.insert(0, {"id": 0})                    # a new item arrives between requests
second = list_page(items, first["next_cursor"])
assert [i["id"] for i in first["items"]] == [1, 2]
assert [i["id"] for i in second["items"]] == [3, 4]    # nothing skipped or repeated
```

The cursor is base64-encoded so clients treat it as opaque. That leaves you free to change what is inside it later, which is the whole point.

**Make unsafe requests retryable.** Networks drop responses, so clients retry. For `POST` requests that create things or move money, accept an **idempotency key** header: the server stores the result for each key and returns the same result if the key is seen again, as payment providers such as Stripe do ([Stripe API, idempotent requests](https://docs.stripe.com/api/idempotent_requests)).

**Version only when you must break.** Most changes can be additive: new endpoints, new optional fields, new optional parameters. Clients should ignore fields they do not recognise. When you truly must break compatibility, put the major version in the path (`/v2/orders`) or a header, run old and new side by side, and give clients a published deprecation date.

### 12.7 Describe the contract

An API's contract should be written down in a machine-readable form that generates documentation, client libraries and tests. For HTTP APIs the standard is the **OpenAPI Specification** ([OpenAPI Initiative](https://spec.openapis.org/oas/latest.html)); for RPC-style APIs, Protocol Buffers with gRPC is common. Frameworks such as FastAPI generate OpenAPI documents from type hints. Whether you write the specification first or generate it, check it into the repository and review changes to it as carefully as changes to code, because it is the part other teams depend on.

### 12.8 Exercises

1. Add `GET /orders` to the WSGI example, returning a page of orders with a cursor. Write tests for the first page, a middle page and the last page.
2. Add idempotency-key support to `POST /orders`: the same key with the same body returns the original order, and the same key with a different body returns `409 Conflict`.
3. Look at a public API you use (GitHub, Stripe, a weather service). List three design decisions it made about errors, pagination or versioning, and say whether you would copy them.
4. A colleague wants to rename a widely used function `get_users(active)` to `list_users(*, include_inactive=False)`. Plan the deprecation: what ships in each release, what warnings say, and when the old name disappears.

## Chapter 13: Code review

Code review is a second person reading a change before it merges, and its biggest payoffs are shared understanding and a consistently readable codebase, more than caught bugs. Keep changes small, automate everything a machine can check, and spend human attention on design, correctness and clarity.

### 13.1 What review is for

Teams often say review is for finding defects. The research tells a fuller story. A study of code review at Microsoft found that finding defects was the top expectation, but that most review comments were about readability and maintainability, and that knowledge transfer and shared awareness of the code were major outcomes ([Bacchelli and Bird, 2013](https://doi.org/10.1109/ICSE.2013.6606617)). A later Microsoft analysis titled its findings bluntly: *Code Reviews Do Not Find Bugs*, arguing that only a small share of review comments concern functional defects ([Czerwonka, Greiler and Tilford, 2015](https://doi.org/10.1109/ICSE.2015.131)). A case study at Google found its reviews valued for education, maintaining norms and keeping changes understandable, with most changes small and most reviews completed within hours ([Sadowski et al., 2018](https://doi.org/10.1145/3183519.3183525)).

So treat review as four things at once: a check that the change is correct and well designed, a way to keep the codebase consistent, a way to spread knowledge so no part of the system has only one person who understands it, and a mentoring channel in both directions.

### 13.2 For authors: make the change easy to review

- **Keep it small.** A reviewer can hold a 100-line change in their head; a 2,000-line change gets skimmed. Google's public guidance asks for small, self-contained changes for exactly this reason ([Google Engineering Practices, small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html)). Split refactoring from behaviour changes (Chapter 8), and split large features into steps behind a feature flag if needed.
- **Explain why.** The description says what problem the change solves, how, what alternatives you rejected, and how you tested it. The diff shows what changed; only you can say why.
- **Review it yourself first.** Read your own diff as a reviewer would, before asking anyone. You will catch the debug print, the leftover TODO and the unclear name.
- **Make the machines pass first.** Formatter, linter, type checker and tests should be green before a human looks.
- **Point at what matters.** “The interesting part is the retry logic in `client.py`; the rest is renaming” saves the reviewer time and focuses attention.

### 13.3 For reviewers: what to look for

Review in priority order. Do not spend your attention on what a tool could have caught.

1. **Is this the right change?** Does it solve the stated problem? Is there a simpler approach? Does it belong in this part of the system?
2. **Is it correct?** Edge cases, error handling, concurrency, security (input validation, injection, secrets in code, authorisation checks), and data that could be lost or corrupted.
3. **Is it tested?** Do tests cover the new behaviour and the failure paths, and would they fail if the code were wrong?
4. **Is it clear?** Would a new team member understand it? Are names honest? Is anything surprising left unexplained?
5. **Does it fit?** Consistency with the codebase's existing patterns, unless the change is deliberately improving them.

Google's reviewer guide states the standard well: approve a change once it definitely improves the overall health of the code, even if it is not perfect ([Google Engineering Practices, the standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html)). Waiting for perfection slows everyone down and discourages small improvements.

**Respond quickly.** A change waiting days for review blocks its author, grows stale and invites conflicts. Google's guidance is to respond within one business day at most ([Google Engineering Practices, speed of code reviews](https://google.github.io/eng-practices/review/reviewer/speed.html)).

### 13.4 Writing review comments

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

### 13.5 A small review, start to finish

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

### 13.6 Automate the boring parts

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

### 13.7 Review culture

Review works when people feel safe both giving and receiving it. Some habits help: everyone's code is reviewed, including the most senior engineers'; reviewers explain their reasoning; authors treat comments as information, not attacks; and the team writes down its conventions (a style guide, a definition of done) so reviews argue about substance, not taste. A good review leaves the author knowing more and the code better than either would have alone.

### 13.8 Exercises

1. Take a recent pull request of yours over 400 lines. Show how you could have split it into three or more independently reviewable changes.
2. Rewrite these comments to be specific and kind: “Why would you do it like this?”, “Bad name.”, “Needs tests.”
3. Write a pre-commit configuration that runs a formatter, a linter and the fast unit tests. Time how long it takes and decide what belongs in pre-commit versus continuous integration.
4. Review the `latency_summary` revision yourself. Find one more thing you would comment on, label it, and write the comment.

## Chapter 14: Documentation

Good documentation answers the questions code cannot: why it is the way it is, how to start using it, and what you may rely on. Write the right kind of document for each reader, keep it next to the code, and test it where you can, because documentation that has drifted from the code is worse than none.

### 14.1 Four kinds of documentation

Daniele Procida's **Diátaxis** framework sorts documentation by what the reader is trying to do ([Diátaxis](https://diataxis.fr/)). Most bad documentation mixes the four kinds, so that nobody finds what they need.

| Kind | Reader's goal | Example |
| --- | --- | --- |
| Tutorial | Learn by doing, guided | “Build your first report in ten minutes” |
| How-to guide | Solve a specific problem | “How to rotate the API keys” |
| Reference | Look up exact facts | API reference, configuration options |
| Explanation | Understand why | Architecture overview, design decisions |

Reference documentation can often be generated from the code itself. Explanation is the kind most often missing, and the kind that ages best, because reasons change more slowly than details.

### 14.2 Comments: say why, not what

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

### 14.3 Docstrings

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

### 14.4 The README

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

### 14.5 Architecture decision records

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

### 14.6 Documentation as code

Keep documentation in the same repository as the code, in plain text such as Markdown or reStructuredText, built by a tool such as Sphinx or MkDocs, and reviewed in the same pull requests ([Sphinx](https://www.sphinx-doc.org/); [MkDocs](https://www.mkdocs.org/)). Then a change that alters behaviour can update its documentation in the same commit, the reviewer can see both, and the documentation's history lives alongside the code's.

A few rules keep it current:

- **Generate what can be generated:** API reference from docstrings and type hints, HTTP reference from the OpenAPI document (Chapter 12), command-line help from the argument parser.
- **Test what can be tested:** doctests, a CI job that runs the README's quick start, and link checkers.
- **Delete what is wrong:** an outdated page actively misleads. Remove or mark it rather than leaving it to rot.
- **Write for the reader who arrives cold,** often from a search engine, in the middle of a problem. Put the answer first and the background after.

### 14.7 Exercises

1. Find ten comments in a codebase you know. Classify each as “why”, “what” or “wrong”. Rewrite or delete the “what” and “wrong” ones.
2. Add a Google-style docstring with at least two doctest examples to a function from an earlier chapter, and run it with `python -m doctest -v file.py`.
3. Write an ADR for a decision your team made in the last year that is not written down anywhere. Who did you need to ask to fill in the context?
4. Sort your project's existing documentation into the four Diátaxis kinds. Which kind is missing, and what is the first page of that kind you would write?

## Chapter 15: Working in large and legacy codebases

Most professional programming happens in code someone else wrote, often long ago, often without tests. The skills that matter there are reading before writing, making the code safe to change before changing it, and replacing old parts gradually instead of rewriting everything at once.

### 15.1 Software that is used must change

In 1980 Meir Lehman set out his **laws of software evolution**, drawn from studying large systems over many years ([Lehman, 1980](https://doi.org/10.1109/PROC.1980.11805)). Two matter most here. A program used in the real world must keep changing or become progressively less useful (**continuing change**). And as it changes, its complexity grows unless work is done to reduce it (**increasing complexity**). Legacy code is not a failure; it is what successful software becomes. The question is whether you keep paying down the complexity as you go.

### 15.2 Reading an unfamiliar codebase

Reading comes before changing, and it can be done systematically.

1. **Run it.** Get the project building and its tests passing on your machine first. If you cannot, that is your first finding and your first fix.
2. **Start at the entry points.** The `main` function, the web routes, the command-line commands and the scheduled jobs show what the system does for the outside world.
3. **Read the tests,** where they exist. They are executable examples of intended behaviour.
4. **Follow one real request end to end** with a debugger, setting breakpoints and stepping through, rather than reading files in alphabetical order.
5. **Use version control history.** `git log` on a confusing file and `git blame` on a confusing line usually lead to the commit and the ticket that explain why (the Git book in this series covers these tools).
6. **Write down what you learn** as you go, and turn it into documentation for the next person (Chapter 14).

### 15.3 Find the hotspots

Not all legacy code deserves attention. Code that is complex but never changes is cheap to leave alone. Code that is simple and changes often is fine. The expensive code is complex **and** frequently changed. Adam Tornhill calls these **hotspots** and finds them by combining version-control history with a complexity measure ([Tornhill, 2024](https://pragprog.com/titles/atcrime2/your-code-as-a-crime-scene-second-edition/)).

```python
from collections import Counter

# In practice: git log --format= --name-only --since=12.months | grep '\.py$'
changed_files = """
billing/invoice.py
billing/invoice.py
orders/api.py
billing/invoice.py
reports/monthly.py
orders/api.py
billing/invoice.py
billing/tax.py
""".split()

# In practice: lines of code or a complexity tool such as radon, per file.
complexity = {
    "billing/invoice.py": 48,
    "orders/api.py": 12,
    "reports/monthly.py": 35,
    "billing/tax.py": 9,
}


def hotspots(changes: list[str], complexity: dict[str, int], top: int = 3) -> list[tuple[str, int]]:
    churn = Counter(changes)
    scores = {path: churn[path] * complexity.get(path, 0) for path in churn}
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top]


assert hotspots(changed_files, complexity) == [
    ("billing/invoice.py", 192),
    ("reports/monthly.py", 35),
    ("orders/api.py", 24),
]
```

Spend refactoring and testing effort on the top of that list. It is where the team loses most time, so it is where improvement pays back fastest.

### 15.4 The legacy code change algorithm

Michael Feathers gives a step-by-step method for changing code without tests ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)):

1. Identify the points you need to change.
2. Find where you can test them.
3. Break the dependencies that stop you testing (the safe, mechanical moves of Chapter 8).
4. Write tests that pin down the current behaviour.
5. Make your change and refactor, with those tests protecting you.

Step 4 often uses a **golden master**, also called an approval or snapshot test: run the existing code over many inputs, save its outputs, and assert that the new code produces the same outputs. You do not need to know whether the current behaviour is right, only that you have not changed it by accident.

```python
import json
from pathlib import Path
import tempfile


def legacy_shipping_label(order: dict) -> str:
    """Old code nobody fully understands; we must not change its output."""
    name = order["name"].upper()
    if order.get("express"):
        name = "** " + name + " **"
    lines = [name] + [l.strip() for l in order["address"].split(",")]
    if order["country"] != "GB":
        lines.append(order["country"])
    return "\n".join(lines)


SAMPLE_ORDERS = [
    {"name": "Ada Lovelace", "address": "12 St James's Sq, London", "country": "GB"},
    {"name": "Grace Hopper", "address": "1 Navy Way, Arlington", "country": "US", "express": True},
    {"name": "Linus", "address": "Kalevankatu 1,Helsinki", "country": "FI"},
]


def check_against_golden_master(render, orders, path: Path) -> None:
    actual = [render(order) for order in orders]
    if not path.exists():                       # first run records the master
        path.write_text(json.dumps(actual, indent=2))
    expected = json.loads(path.read_text())
    mismatches = [i for i, (a, e) in enumerate(zip(actual, expected)) if a != e]
    assert not mismatches and len(actual) == len(expected), f"changed outputs: {mismatches}"


def refactored_shipping_label(order: dict) -> str:
    name = order["name"].upper()
    header = f"** {name} **" if order.get("express") else name
    address_lines = [part.strip() for part in order["address"].split(",")]
    country = [] if order["country"] == "GB" else [order["country"]]
    return "\n".join([header, *address_lines, *country])


with tempfile.TemporaryDirectory() as tmp:
    master = Path(tmp) / "labels.golden.json"
    check_against_golden_master(legacy_shipping_label, SAMPLE_ORDERS, master)      # record
    check_against_golden_master(refactored_shipping_label, SAMPLE_ORDERS, master)  # verify
```

In real projects, record outputs from a large sample of production-like inputs, and keep the golden file in version control so that any intended change in output is visible in review.

### 15.5 Replace gradually: strangler fig and branch by abstraction

Rewriting a large system from scratch is tempting and usually a mistake. The old system encodes years of bug fixes and edge cases nobody remembers, and while the rewrite catches up, the business keeps asking for features in the old one. Joel Spolsky's 2000 essay on Netscape's rewrite is the best-known warning ([Spolsky, 2000](https://www.joelonsoftware.com/2000/04/06/things-you-should-never-do-part-i/)).

Two techniques let you replace a system piece by piece while it keeps running.

**Strangler fig.** Named by Martin Fowler after vines that grow around a tree until they replace it ([Fowler, 2004](https://martinfowler.com/bliki/StranglerFigApplication.html)). Put a routing layer in front of the old system. Build new functionality, or rebuild one old feature at a time, in the new system, and route those requests there. The old system shrinks until it can be switched off.

**Branch by abstraction.** For a component deep inside the code, introduce an interface in front of the old implementation, move all callers onto the interface, build the new implementation behind it, switch over (often with a flag), and finally delete the old one ([Hammant, 2007](https://paulhammant.com/blog/branch_by_abstraction.html)). Every step is small and merged to the main branch, so there is no long-lived branch to merge at the end.

```python
from typing import Protocol


class TaxCalculator(Protocol):
    def tax(self, net_cents: int, country: str) -> int: ...


class LegacyTax:                                   # step 1: old code behind the interface
    RATES = {"GB": 20, "DE": 19}

    def tax(self, net_cents: int, country: str) -> int:
        return net_cents * self.RATES[country] // 100


class NewTax:                                      # step 3: new implementation
    RATES = {"GB": 20, "DE": 19, "FR": 20}

    def tax(self, net_cents: int, country: str) -> int:
        return (net_cents * self.RATES[country] + 50) // 100    # rounds half up


class ComparingTax:
    """Step 4: run both, serve the old result, record any disagreement."""

    def __init__(self, old: TaxCalculator, new: TaxCalculator):
        self.old, self.new, self.mismatches = old, new, []

    def tax(self, net_cents: int, country: str) -> int:
        expected = self.old.tax(net_cents, country)
        try:
            candidate = self.new.tax(net_cents, country)
            if candidate != expected:
                self.mismatches.append((net_cents, country, expected, candidate))
        except Exception as err:                   # the new code must never break production
            self.mismatches.append((net_cents, country, expected, repr(err)))
        return expected


def tax_calculator(flags: dict) -> TaxCalculator:  # step 2: callers depend on this factory
    mode = flags.get("tax_engine", "legacy")
    if mode == "new":
        return NewTax()
    if mode == "compare":
        return ComparingTax(LegacyTax(), NewTax())
    return LegacyTax()


calc = tax_calculator({"tax_engine": "compare"})
assert [calc.tax(1000, "GB"), calc.tax(999, "GB")] == [200, 199]
assert calc.mismatches == [(999, "GB", 199, 200)]   # a rounding difference found safely
assert tax_calculator({"tax_engine": "new"}).tax(1000, "FR") == 200
```

The comparing mode is a **parallel run**: the new code sees real traffic, but users still get the old answers until the mismatches are understood. GitHub's open-source *Scientist* library popularised this approach for risky rewrites ([GitHub, Scientist](https://github.com/github/scientist)). Here it found that the new engine rounds half up where the old one truncated. Whether that is a bug fix or a regression is a business decision, and now it can be made deliberately.

### 15.6 Changes across a large codebase

At scale, some changes touch thousands of files: renaming a widely used function, upgrading a library, removing a deprecated API. Google keeps most of its code in a single repository and has written about the tools and habits that make such **large-scale changes** possible ([Potvin and Levenberg, 2016](https://doi.org/10.1145/2854146); [Winters, Manshreck and Wright, 2020](https://abseil.io/resources/swe-book)). The ideas apply at any size.

- **Find every use mechanically.** Text search misses dynamic uses and finds false matches. Parsing the code is more reliable. Python's `ast` module can find calls precisely.
- **Change mechanically.** Automated rewriting tools, often called **codemods**, apply the same edit everywhere; for Python, LibCST preserves formatting and comments while rewriting ([LibCST](https://libcst.readthedocs.io/)).
- **Split the change** into independently reviewable and revertible pieces, usually by directory or owning team.
- **Make old and new coexist** during the migration, as with deprecation in Chapter 12, so the change never needs to land all at once.

```python
import ast

SOURCE = '''
from reports import legacy_export, export

def nightly():
    legacy_export("sales", fmt="csv")

def adhoc(kind):
    data = export(kind)
    text = "legacy_export is deprecated"      # a string, not a call
    return legacy_export(kind)
'''


def find_calls(source: str, function_name: str) -> list[tuple[int, str]]:
    """Return (line, enclosing function) for each call to function_name."""
    found = []
    for func in ast.walk(ast.parse(source)):
        if isinstance(func, ast.FunctionDef):
            for node in ast.walk(func):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == function_name):
                    found.append((node.lineno, func.name))
    return sorted(found)


assert find_calls(SOURCE, "legacy_export") == [(5, "nightly"), (10, "adhoc")]
```

A plain text search for `legacy_export` would also have matched the import line and the string; the parser finds exactly the two calls that need migrating.

### 15.7 Ownership and knowledge

Large codebases fail socially before they fail technically. Make ownership explicit: a `CODEOWNERS` file maps directories to the teams who review changes there ([GitHub Docs, about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)). Watch for areas only one person understands, and spread that knowledge deliberately through review (Chapter 13), pairing and written explanation (Chapter 14). And keep paying down complexity in the hotspots every sprint, a little at a time, as Lehman's second law says you must.

### 15.8 Exercises

1. Run the hotspot analysis on a real repository you have access to, using `git log` for churn and line counts or `radon cc` for complexity. Are the top three files the ones your team complains about?
2. Write a golden-master test for an untested function in a codebase you know. Use at least 50 inputs, including edge cases. Then refactor the function with the test protecting you.
3. Extend `find_calls` to also find calls written as `reports.legacy_export(...)` after `import reports`. Then sketch how a codemod would rewrite each call to the new API.
4. Plan a strangler-fig migration for a system you know: what is the routing layer, which feature moves first and why, and how will you know when the old system can be switched off?

## Appendix A: Checklists

Use these as prompts, not as forms. Each item points back to the chapter that explains it.

### A.1 Before you open a pull request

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

### A.2 When reviewing

1. Is this the right change, in the right place?
2. Is it correct, including edge cases, concurrency, security and data safety?
3. Is it tested, and would the tests catch a regression?
4. Is it clear to someone new to this code?
5. Does it fit the codebase's conventions?
6. Are your comments labelled (issue, suggestion, question, nitpick, praise) and kind?

### A.3 Design smells to question

- A module you cannot describe by the one decision it hides (Chapter 4).
- Business rules importing database, HTTP or framework code (Chapters 9 and 11).
- The same `if` on a type or status string in several places (Chapters 8 and 10).
- A class that several different groups of people would ask to change (Chapter 9).
- A subclass that refuses or weakens a method of its parent (Chapter 9).
- A test that needs more than two or three mocks (Chapter 7).
- Two modules that import each other (Chapter 4).
- A collection API without pagination, or an unsafe request without an idempotency key (Chapter 12).

### A.4 Before changing legacy code

1. Get it running, with its tests, on your machine (Chapter 15).
2. Check whether the code is a hotspot: complex and frequently changed.
3. Pin current behaviour with characterisation or golden-master tests.
4. Break dependencies with small, mechanical, safe refactorings.
5. Change in small steps, committing on green.
6. For replacements, prefer strangler fig or branch by abstraction to a rewrite, with a parallel run where results matter.

## Appendix B: Answers to selected exercises

Many exercises ask you to work on your own code and have no single answer. These notes cover the ones that do.

**1.3 (integer cents).** `LineItem.unit_price` becomes `unit_price_cents: int`, the constants become `MEMBER_BONUS_THRESHOLD_CENTS = 10_000` and `MEMBER_BONUS_CENTS = 500`, and the 10 percent discount needs an explicit rounding rule, for example `total - (total * 10 + 50) // 100` to round half up. Every caller that builds a `LineItem` or displays a total must change, which is why the type of money is best decided early.

**3.1 (free shipping above 100).** In the guard-clause version, the new rule is one line placed before the weight check: `if order["total"] > 100: return 0.0`. In the nested version it must be threaded through two branches, and it is easy to put it inside the `<= 30` branch by mistake, which silently fails to apply to heavy orders.

**5.2 (`InvalidAmount`).** Inherit from both: `class InvalidAmount(PaymentError, ValueError)`. Callers catching `PaymentError` see all payment failures, and generic code catching `ValueError` still recognises bad input. Python allows this because both bases derive from `Exception`.

**6.2 (subtotal property).**

```python
# not run: sketch to add to test_pricing.py
from hypothesis import given, strategies as st

lines = st.lists(st.builds(Line, st.text(max_size=3),
                           st.decimals(min_value=0, max_value=1000, places=2),
                           st.integers(min_value=0, max_value=50)))

@given(lines, lines)
def test_subtotal_is_additive(a, b):
    assert subtotal(a + b) == subtotal(a) + subtotal(b)
```

**7.3 (plain `Mock`).** With `Mock()`, the typo `mailer.sned(...)` succeeds silently and `assert_called_once_with` on `send` fails, but only if the test asserts on `send`; a test that only checks the return value passes. With `create_autospec(Mailer)`, `mailer.sned` raises `AttributeError` at the moment it is called.

**8.1 (family plan).** In `billing_v1`, one line: `"family": Plan(base_price=20, included_hours=3, extra_hour_rate=5)` plus a way to waive the guest fee, such as a `guest_fee` field on `Plan` with a default of 10. In `billing_v0`, a new `elif` branch, and the guest logic must gain a plan check, touching code shared by every plan.

**9.3 (rectangles and squares).** A function such as `def stretch(r): r.set_width(10); r.set_height(5); assert r.area() == 50` fails for a `Square` whose setters keep both sides equal. Fixes: make shapes immutable values (`Rectangle(10, 5)` returns a new object), or do not make `Square` a subclass of a mutable `Rectangle`; give both a common read-only `Shape` interface with `area()`.

**10.3 (robust event bus).** Wrap each handler call in `try/except Exception as err`, append `(handler, err)` to a list, continue the loop, and after the loop raise an `ExceptionGroup` (Python 3.11+) if the list is not empty, so callers see every failure ([PEP 654](https://peps.python.org/pep-0654/)).

**15.3 (attribute calls).** Also match `ast.Call` nodes whose `func` is an `ast.Attribute` with `attr == "legacy_export"` and whose `value` is an `ast.Name` bound to the `reports` module. Track `import reports as r` aliases by first walking `ast.Import` nodes and recording `alias.asname or alias.name`.

## Appendix C: Glossary

- **Adapter:** code that translates one interface into another, often wrapping a third-party library behind your own port (Chapters 10 and 11).
- **ADR (architecture decision record):** a short document recording one architectural decision with its context and consequences (Chapters 11 and 14).
- **Arrange, act, assert:** a layout for tests: set up, perform one action, check the result (Chapter 6).
- **Branch by abstraction:** replacing a component gradually by putting an interface in front of it and swapping implementations behind it (Chapter 15).
- **Characterisation test:** a test that records what existing code does today, so accidental changes show up (Chapters 8 and 15).
- **Code smell:** a surface sign that often points to a deeper design problem (Chapter 8).
- **Cohesion:** how closely the parts of a module belong together (Chapter 4).
- **Command-query separation:** a function should either change state or return information, not both (Chapter 3).
- **Composition root:** the one place, near the program's entry point, where concrete objects are created and wired together (Chapter 9).
- **Contract test:** a test suite run against every implementation of an interface to prove they behave alike (Chapter 7).
- **Coupling:** how much one module depends on the internals of another (Chapter 4).
- **Cyclomatic complexity:** a count of independent paths through a function (Chapter 1).
- **Deep module:** a module whose simple interface hides substantial functionality (Chapter 4).
- **Dependency injection:** passing a component's collaborators in, rather than having it create or look them up (Chapter 9).
- **Dependency inversion:** high-level policy and low-level details both depend on abstractions owned by the policy (Chapter 9).
- **DRY:** every piece of knowledge has one authoritative representation (Chapter 9).
- **EAFP:** “easier to ask forgiveness than permission”; try an operation and handle the exception (Chapter 5).
- **Eventual consistency:** different parts of a system agree only after a delay (Chapter 11).
- **Fake:** a working but simplified implementation used in tests, such as an in-memory repository (Chapter 7).
- **Flaky test:** a test that passes or fails without any code change (Chapter 6).
- **Functional core, imperative shell:** pure decision logic surrounded by a thin layer that does input and output (Chapter 3).
- **Golden master:** saved outputs of existing code used to detect changes during refactoring (Chapter 15).
- **Hexagonal architecture (ports and adapters):** an application core that depends only on its own ports, with technology-specific adapters outside (Chapter 11).
- **Hotspot:** code that is both complex and frequently changed (Chapter 15).
- **Hyrum's law:** with enough users, every observable behaviour of a system is depended on by someone (Chapter 12).
- **Idempotent:** an operation that has the same effect whether performed once or several times (Chapters 5 and 12).
- **Information hiding:** designing modules around decisions likely to change, hidden from other modules (Chapter 4).
- **Invariant:** a condition an object guarantees is always true (Chapter 4).
- **Law of Demeter:** a method should talk only to its immediate collaborators (Chapter 4).
- **Liskov substitution principle:** code written for a base type must work unchanged with any subtype (Chapter 9).
- **Mock:** a test double that verifies how it was called (Chapter 7).
- **Modular monolith:** a single deployable application divided into modules with enforced boundaries (Chapter 11).
- **Parallel run:** running old and new implementations side by side and comparing results before switching (Chapter 15).
- **Port:** an interface owned by the application core that adapters implement (Chapter 11).
- **Property-based test:** a test that checks a rule over many generated inputs (Chapter 6).
- **Pure function:** a function whose result depends only on its inputs and which has no side effects (Chapter 3).
- **Refactoring:** changing code's structure without changing its observable behaviour (Chapter 8).
- **Semantic Versioning:** MAJOR.MINOR.PATCH version numbers that signal breaking changes, additions and fixes (Chapter 12).
- **Strangler fig:** replacing a system gradually by routing features one at a time to a new implementation (Chapter 15).
- **Stub:** a test double that returns canned answers (Chapter 7).
- **Technical debt:** the future cost of code that reflects a past, partial understanding (Chapter 1).
- **Test double:** any object that stands in for a real collaborator in a test (Chapter 7).
- **Transactional outbox:** writing events to a database table in the same transaction as the change, then relaying them (Chapter 11).
- **YAGNI:** “you aren't gonna need it”; do not build for needs that have not arrived (Chapter 9).

## Appendix D: References

All links were checked on 2026-12-21. Book links go to the publisher's or author's page for the edition cited.

### Books

1. Beck, K. (2002). [*Test-Driven Development: By Example*](https://www.informit.com/store/test-driven-development-by-example-9780321146533). Addison-Wesley.
2. Beck, K. (2023). [*Tidy First? A Personal Exercise in Empirical Software Design*](https://www.oreilly.com/library/view/tidy-first/9781098151232/). O'Reilly.
3. Cohn, M. (2009). [*Succeeding with Agile: Software Development Using Scrum*](https://www.mountaingoatsoftware.com/books/succeeding-with-agile-software-development-using-scrum). Addison-Wesley.
4. Evans, E. (2003). [*Domain-Driven Design: Tackling Complexity in the Heart of Software*](https://www.domainlanguage.com/ddd/). Addison-Wesley.
5. Feathers, M. (2004). [*Working Effectively with Legacy Code*](https://www.oreilly.com/library/view/working-effectively-with/0131177052/). Prentice Hall.
6. Forsgren, N., Humble, J. and Kim, G. (2018). [*Accelerate: The Science of Lean Software and DevOps*](https://itrevolution.com/product/accelerate/). IT Revolution.
7. Fowler, M. (2002). [*Patterns of Enterprise Application Architecture*](https://martinfowler.com/books/eaa.html). Addison-Wesley.
8. Fowler, M. (2018). [*Refactoring: Improving the Design of Existing Code*](https://martinfowler.com/books/refactoring.html), 2nd edition. Addison-Wesley.
9. Freeman, S. and Pryce, N. (2009). [*Growing Object-Oriented Software, Guided by Tests*](https://www.informit.com/store/growing-object-oriented-software-guided-by-tests-9780321503626). Addison-Wesley.
10. Gamma, E., Helm, R., Johnson, R. and Vlissides, J. (1994). [*Design Patterns: Elements of Reusable Object-Oriented Software*](https://www.informit.com/store/design-patterns-elements-of-reusable-object-oriented-9780201633610). Addison-Wesley.
11. Hunt, A. and Thomas, D. (2019). [*The Pragmatic Programmer*](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/), 20th anniversary edition. Addison-Wesley.
12. Langr, J., Hunt, A. and Thomas, D. (2015). [*Pragmatic Unit Testing in Java 8 with JUnit*](https://pragprog.com/titles/utj2/pragmatic-unit-testing-in-java-8-with-junit/). Pragmatic Bookshelf.
13. Martin, R. C. (2002). [*Agile Software Development: Principles, Patterns, and Practices*](https://www.informit.com/store/agile-software-development-principles-patterns-and-9780135974445). Prentice Hall.
14. Martin, R. C. (2008). [*Clean Code: A Handbook of Agile Software Craftsmanship*](https://www.oreilly.com/library/view/clean-code-a/9780136083238/). Prentice Hall.
15. Martin, R. C. (2017). [*Clean Architecture: A Craftsman's Guide to Software Structure and Design*](https://www.pearson.com/en-us/subject-catalog/p/clean-architecture-a-craftsmans-guide-to-software-structure-and-design/P200000009528). Prentice Hall.
16. Meszaros, G. (2007). [*xUnit Test Patterns: Refactoring Test Code*](http://xunitpatterns.com/Test%20Double.html). Addison-Wesley.
17. Meyer, B. (1997). [*Object-Oriented Software Construction*](https://bertrandmeyer.com/OOSC2/), 2nd edition. Prentice Hall.
18. Ousterhout, J. (2021). [*A Philosophy of Software Design*](https://web.stanford.edu/~ouster/cgi-bin/book.php), 2nd edition. Yaknyam Press.
19. Percival, H. and Gregory, B. (2020). [*Architecture Patterns with Python*](https://www.cosmicpython.com/). O'Reilly.
20. Tornhill, A. (2024). [*Your Code as a Crime Scene*](https://pragprog.com/titles/atcrime2/your-code-as-a-crime-scene-second-edition/), 2nd edition. Pragmatic Bookshelf.
21. Winters, T., Manshreck, T. and Wright, H. (2020). [*Software Engineering at Google*](https://abseil.io/resources/swe-book). O'Reilly.

### Papers

22. Bacchelli, A. and Bird, C. (2013). [Expectations, outcomes, and challenges of modern code review](https://doi.org/10.1109/ICSE.2013.6606617). ICSE 2013.
23. Bloch, J. (2006). [How to design a good API and why it matters](https://doi.org/10.1145/1176617.1176622). OOPSLA 2006 Companion.
24. Claessen, K. and Hughes, J. (2000). [QuickCheck: a lightweight tool for random testing of Haskell programs](https://doi.org/10.1145/351240.351266). ICFP 2000.
25. Conway, M. E. (1968). [How do committees invent?](https://www.melconway.com/Home/Committees_Paper.html) *Datamation*.
26. Cunningham, W. (1992). [The WyCash portfolio management system](https://c2.com/doc/oopsla92.html). OOPSLA 1992 experience report.
27. Czerwonka, J., Greiler, M. and Tilford, J. (2015). [Code reviews do not find bugs](https://doi.org/10.1109/ICSE.2015.131). ICSE 2015.
28. Dijkstra, E. W. (1974). [On the role of scientific thought (EWD447)](https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD447.html).
29. Fielding, R. T. (2000). [Architectural Styles and the Design of Network-based Software Architectures](https://ics.uci.edu/~fielding/pubs/dissertation/top.htm). PhD dissertation, UC Irvine.
30. Fucci, D., Erdogmus, H., Turhan, B., Oivo, M. and Juristo, N. (2017). [A dissection of the test-driven development process](https://doi.org/10.1109/TSE.2016.2616877). *IEEE Transactions on Software Engineering* 43(7).
31. Lehman, M. M. (1980). [Programs, life cycles, and laws of software evolution](https://doi.org/10.1109/PROC.1980.11805). *Proceedings of the IEEE* 68(9).
32. Lieberherr, K., Holland, I. and Riel, A. (1988). [Object-oriented programming: an objective sense of style](https://doi.org/10.1145/62084.62113). OOPSLA 1988.
33. Liskov, B. and Wing, J. (1994). [A behavioral notion of subtyping](https://doi.org/10.1145/197320.197383). *ACM TOPLAS* 16(6).
34. Martin, R. C. (2000). [Design principles and design patterns](https://web.archive.org/web/20150906155800/http://www.objectmentor.com/resources/articles/Principles_and_Patterns.pdf). Object Mentor (archived copy).
35. McCabe, T. J. (1976). [A complexity measure](https://doi.org/10.1109/TSE.1976.233837). *IEEE Transactions on Software Engineering* SE-2(4).
36. Mikhajlov, L. and Sekerinski, E. (1998). [A study of the fragile base class problem](https://doi.org/10.1007/BFb0054099). ECOOP 1998.
37. Parnas, D. L. (1972). [On the criteria to be used in decomposing systems into modules](https://doi.org/10.1145/361598.361623). *Communications of the ACM* 15(12).
38. Potvin, R. and Levenberg, J. (2016). [Why Google stores billions of lines of code in a single repository](https://doi.org/10.1145/2854146). *Communications of the ACM* 59(7).
39. Sadowski, C., Söderberg, E., Church, L., Sipko, M. and Bacchelli, A. (2018). [Modern code review: a case study at Google](https://doi.org/10.1145/3183519.3183525). ICSE-SEIP 2018.
40. Shore, J. (2004). [Fail fast](https://doi.org/10.1109/MS.2004.1331296). *IEEE Software* 21(5).
41. Stevens, W. P., Myers, G. J. and Constantine, L. L. (1974). [Structured design](https://doi.org/10.1147/sj.132.0115). *IBM Systems Journal* 13(2).

### Standards and specifications

42. [PEP 8: Style Guide for Python Code](https://peps.python.org/pep-0008/); [PEP 257: Docstring Conventions](https://peps.python.org/pep-0257/); [PEP 318: Decorators](https://peps.python.org/pep-0318/); [PEP 343: The “with” statement](https://peps.python.org/pep-0343/); [PEP 440: Version identification](https://peps.python.org/pep-0440/); [PEP 484: Type hints](https://peps.python.org/pep-0484/); [PEP 544: Protocols](https://peps.python.org/pep-0544/); [PEP 654: Exception groups](https://peps.python.org/pep-0654/); [PEP 3134: Exception chaining](https://peps.python.org/pep-3134/); [PEP 3333: WSGI](https://peps.python.org/pep-3333/).
43. Fielding, R., Nottingham, M. and Reschke, J. (2022). [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110).
44. Nottingham, M., Wilde, E. and Dalal, S. (2023). [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457).
45. Thomson, M. and Schinazi, D. (2023). [RFC 9413: Maintaining Robust Protocols](https://www.rfc-editor.org/rfc/rfc9413).
46. [Semantic Versioning 2.0.0](https://semver.org/); [OpenAPI Specification](https://spec.openapis.org/oas/latest.html); [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/).

### Articles and guides

47. Bernhardt, G. (2012). [Functional Core, Imperative Shell](https://www.destroyallsoftware.com/screencasts/catalog/functional-core-imperative-shell).
48. Brooker, M. (2015). [Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/). AWS Architecture Blog.
49. Cockburn, A. (2005). [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/).
50. Dodds, K. C. (2021). [The Testing Trophy and Testing Classifications](https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications).
51. Fowler, M. [Mocks Aren't Stubs](https://martinfowler.com/articles/mocksArentStubs.html) (2007); [StranglerFigApplication](https://martinfowler.com/bliki/StranglerFigApplication.html) (2004); [Yagni](https://martinfowler.com/bliki/Yagni.html) (2015); [MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html) (2015).
52. Google. [Engineering Practices: code review guides](https://google.github.io/eng-practices/review/reviewer/standard.html) and [Python Style Guide](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings).
53. Hammant, P. (2007). [Introducing Branch By Abstraction](https://paulhammant.com/blog/branch_by_abstraction.html).
54. King, A. (2019). [Parse, don't validate](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/).
55. Lewis, J. and Fowler, M. (2014). [Microservices](https://martinfowler.com/articles/microservices.html).
56. Micco, J. (2016). [Flaky Tests at Google and How We Mitigate Them](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html). Google Testing Blog.
57. Minsky, Y. (2011). [Effective ML Revisited](https://blog.janestreet.com/effective-ml-revisited/). Jane Street blog.
58. Norvig, P. (1996). [Design Patterns in Dynamic Languages](https://norvig.com/design-patterns/).
59. Nygard, M. (2011). [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).
60. Procida, D. [Diátaxis](https://diataxis.fr/).
61. Rhodes, B. [Python Patterns Guide](https://python-patterns.guide/).
62. Richardson, C. [Pattern: Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html). microservices.io.
63. Spolsky, J. (2000). [Things You Should Never Do, Part I](https://www.joelonsoftware.com/2000/04/06/things-you-should-never-do-part-i/).
64. Vocke, H. (2018). [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html).
65. Wake, B. (2011). [3A: Arrange, Act, Assert](https://xp123.com/3a-arrange-act-assert/).
66. Wright, H. [Hyrum's Law](https://www.hyrumslaw.com/).
67. [Conventional Comments](https://conventionalcomments.org/); [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html); [NASA, Mars Climate Orbiter](https://science.nasa.gov/mission/mars-climate-orbiter/); [Stripe API: idempotent requests](https://docs.stripe.com/api/idempotent_requests); [GitHub Scientist](https://github.com/github/scientist); [GitHub Docs: about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).

### Tool documentation

68. [Python documentation](https://docs.python.org/3/) (doctest, exceptions, sqlite3, statistics, unittest.mock, warnings, the tutorial and glossary); [pytest](https://docs.pytest.org/en/stable/); [Hypothesis](https://hypothesis.readthedocs.io/); [coverage.py](https://coverage.readthedocs.io/); [mutmut](https://mutmut.readthedocs.io/); [Ruff](https://docs.astral.sh/ruff/formatter/); [Black](https://black.readthedocs.io/en/stable/); [import-linter](https://import-linter.readthedocs.io/); [LibCST](https://libcst.readthedocs.io/); [Testcontainers](https://testcontainers.com/); [pre-commit](https://pre-commit.com/); [Sphinx](https://www.sphinx-doc.org/); [MkDocs](https://www.mkdocs.org/); [numpydoc](https://numpydoc.readthedocs.io/en/latest/format.html).

## Appendix E: How the code was checked

Every code block in this book was extracted from the manuscript and executed by a script on 2026-12-21.

- **Environment:** Python 3.13.18, pytest 9.1.1, Hypothesis 6.177.1; Node.js 22.24 with `--experimental-strip-types` for TypeScript; the JDK single-file launcher for Java; Go 1.27.5.
- **Method:** standalone Python blocks were run as scripts and pass only if every `assert` holds. Blocks marked `# file:` were written to disk as modules, and the test files among them were run with pytest. TypeScript, Java and Go blocks are complete programs that throw or exit non-zero if a check fails.
- **Results:** 60 executable checks ran and all 60 passed: 49 standalone Python scripts; 8 pytest test files holding 37 tests, built on 12 supporting module files; and one program each in TypeScript, Java and Go. Hypothesis ran each of the two property-based tests on its default 100 generated inputs.
- **Not run:** blocks that begin with `# not run` are fragments (a package layout, a two-line naming comparison, an exercise sketch). Markdown blocks such as the README and ADR templates are documents, not code.
- **Type checks:** the mypy and TypeScript compiler messages quoted in Chapter 2 were produced by running mypy and `tsc --strict` on the commented-out calls.

