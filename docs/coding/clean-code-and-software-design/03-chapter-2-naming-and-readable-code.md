# Chapter 2: Naming and readable code


A good name tells the reader what a thing is for, so they do not have to read how it works. Names are the cheapest documentation you will ever write, and the only documentation that is guaranteed to be next to the code when it changes.

## 2.1 Names reveal intent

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

## 2.2 Length follows scope

A name's length should grow with the distance between where it is defined and where it is used. A loop index used on the next line can be `i`. A module-level setting read from twenty files needs a full, searchable name.

```python
# A short name is fine when its whole life fits on screen.
squares = [n * n for n in range(5)]

# A long-lived name must stand on its own wherever it is read.
MAX_LOGIN_ATTEMPTS_BEFORE_LOCKOUT = 5

assert squares == [0, 1, 4, 9, 16]
assert MAX_LOGIN_ATTEMPTS_BEFORE_LOCKOUT == 5
```

## 2.3 Use the language of the problem

Eric Evans calls the shared vocabulary of developers and domain experts the **ubiquitous language** ([Evans, 2003](https://www.domainlanguage.com/ddd/)). If the accountants say “invoice”, “credit note” and “ledger”, the code should too. When code says `Record` and `process_record` while the business says “claim” and “adjudicate”, every conversation needs a translator, and the translation is where bugs hide.

Choose one word per concept and keep it. A codebase where the same action is called `fetch`, `get`, `retrieve` and `load` in different modules forces readers to wonder whether they differ. If they do differ, the difference should be written down. If they do not, pick one.

Avoid names that add no meaning: `data`, `info`, `manager`, `handler`, `processor`, `util`, `helper`, `do_stuff`. Each describes almost any code. `OrderManager` says nothing that `Orders` does not, while `OrderRepository` or `OrderPricer` says what the class is responsible for.

## 2.4 Let types carry meaning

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

## 2.5 Magic numbers and strings

A literal whose meaning is not obvious from context is a **magic number**. Give it a name, define it once and import it where needed. Do not overdo it: `0`, `1`, `100` as a percentage, and `2` in `x / 2` for a midpoint are clear on their own. `ZERO = 0` adds noise, not meaning.

## 2.6 Layout is solved; let a tool do it

Arguments about where braces or line breaks go waste review time. Use an automatic formatter and stop discussing it. In Python, Black and Ruff's formatter produce nearly identical output ([Black](https://black.readthedocs.io/en/stable/), [Ruff formatter](https://docs.astral.sh/ruff/formatter/)). Go ships `gofmt`, Rust ships `rustfmt`, and JavaScript projects commonly use Prettier. Run the formatter in your editor on save and check it in continuous integration (the tools book in this series covers CI). Then spend review attention on names and structure, which no tool can fix.

Within the freedom a formatter leaves, use vertical space to group. A blank line inside a function says “a new step starts here”. If you find yourself writing a comment above each block of a long function, those blocks probably want to be functions with those comments as their names (Chapter 3).

## 2.7 Before and after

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

## 2.8 Exercises

1. Find five names in your own code that use `data`, `info`, `manager`, `util` or `handle`. Rename each to say what it is responsible for. Which were hard to rename, and what did that tell you about the code?
2. Replace the `plan: str` field in `User` with an `Enum`. What new mistakes can the type checker now catch?
3. Write a `Money` value type that wraps a `Decimal` amount and a currency code, and refuses to add amounts in different currencies.
4. Choose a domain you know (a library, a gym, a clinic). List ten nouns and five verbs a domain expert would use. Sketch the class and function names that would follow.
