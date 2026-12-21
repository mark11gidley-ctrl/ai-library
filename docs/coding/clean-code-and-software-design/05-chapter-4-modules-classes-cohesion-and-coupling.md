# Chapter 4: Modules, classes, cohesion and coupling


A module should hide a decision behind a small, stable interface, so that the decision can change without the rest of the program noticing. Classes, packages and services are all ways of drawing those boundaries; cohesion and coupling are how you judge whether you drew them well.

## 4.1 Information hiding

In 1972 David Parnas compared two ways of splitting the same small program into modules ([Parnas, 1972](https://doi.org/10.1145/361598.361623)). The first followed the steps of the processing: input, shift, sort, output. The second gave each module one **design decision likely to change**, such as how lines are stored, and hid that decision from everyone else. When requirements changed, the first design needed edits across every module; the second needed edits in one.

That idea, **information hiding**, is the root of most modular design. Ask of each module: what does it know that nobody else needs to know? If the answer is “nothing”, the module is just a folder.

## 4.2 Cohesion and coupling

Two measures, introduced by Larry Constantine and colleagues in the 1970s ([Stevens, Myers and Constantine, 1974](https://doi.org/10.1147/sj.132.0115)), still describe the goal:

- **Cohesion** is how closely the things inside a module belong together. High cohesion means a module's parts change for the same reasons.
- **Coupling** is how much one module depends on the internals of another. Low coupling means you can change one without touching the other.

Aim for high cohesion and low coupling. A `utils.py` that holds date parsing, string padding and an HTTP retry helper has low cohesion: it changes for three unrelated reasons, and everything imports it. A `billing` package whose callers reach into its database tables has high coupling: any schema change breaks them.

## 4.3 Deep modules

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

## 4.4 Public and private in Python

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

## 4.5 Classes: when and how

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

## 4.6 Tell, don't ask, and the Law of Demeter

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

## 4.7 Composition over inheritance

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

## 4.8 Package structure and import direction

Two rules keep a Python package healthy.

1. **Organise by feature, not by kind.** `orders/`, `billing/` and `catalogue/` each holding their own models, logic and tests age better than `models/`, `services/` and `utils/`, because a change to billing then touches one folder.
2. **Make imports flow one way.** If `orders` imports `billing` and `billing` imports `orders`, you have a cycle. Python may raise `ImportError` at start-up, and even when it does not, neither module can be understood or reused alone. Break cycles by moving the shared concept into a third module both depend on, or by inverting one dependency with an interface (Chapter 9).

Tools such as `import-linter` can enforce allowed import directions in continuous integration ([import-linter](https://import-linter.readthedocs.io/)).

## 4.9 Exercises

1. Pick a module in a codebase you know. Write down the one design decision it hides. If you cannot name one, propose how to merge it into its callers or split it.
2. Extend `Account` with a `transfer_to(other, amount)` method. What must be true if the withdrawal succeeds and the deposit fails? Write code and tests that keep the invariant.
3. Find a chain of three or more attribute accesses through different classes in your code. Refactor it with “tell, don't ask”, and decide whether the result is clearer.
4. Draw the import graph of a small package (tools like `pydeps` can help). Mark any cycles and sketch how you would remove them.
