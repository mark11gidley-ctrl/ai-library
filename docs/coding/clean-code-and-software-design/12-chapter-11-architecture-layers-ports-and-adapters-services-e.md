# Chapter 11: Architecture: layers, ports and adapters, services, events


Architecture is the set of decisions that are expensive to change later: how the system is split into parts, which parts may depend on which, and how they communicate. The goal is the same as at the function level, only bigger: keep the business rules independent of the details, so that databases, frameworks and delivery mechanisms can change without rewriting what the business actually does.

## 11.1 Layers

The oldest architectural pattern is the **layered architecture**: presentation (user interface or HTTP), application (use cases), domain (business rules) and infrastructure (databases, email, external APIs). The rule is that each layer may depend only on the layers below it.

Layers give a first, easy split, but the classic version has a flaw: if the domain sits above infrastructure, the business rules import the database code. A change of database, or a slow database in tests, then reaches the heart of the system.

## 11.2 Ports and adapters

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

## 11.3 Monolith, modular monolith, services

A **monolith** is one deployable unit. A **microservice architecture** splits the system into independently deployable services, each owning its data and communicating over the network ([Lewis and Fowler, 2014](https://martinfowler.com/articles/microservices.html)).

Services buy independent deployment and scaling, and let teams work without stepping on each other. They cost a great deal: network calls fail and are slow, data is spread across databases so transactions are hard, and debugging spans many processes. Martin Fowler's advice is **monolith first**: start with a well-structured monolith and split out services only when you understand where the boundaries are and have a reason to pay the cost ([Fowler, 2015](https://martinfowler.com/bliki/MonolithFirst.html)).

The middle ground is a **modular monolith**: one deployable unit, divided internally into modules with enforced boundaries (Chapter 4's import rules), each owning its own tables. It gives most of the design benefits of services at a fraction of the operational cost, and makes a later split far easier because the seams already exist.

Whatever you choose, **Conway's law** applies: systems tend to mirror the communication structure of the organisations that build them ([Conway, 1968](https://www.melconway.com/Home/Committees_Paper.html)). Draw service boundaries where team boundaries are, or expect friction.

## 11.4 Event-driven architecture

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

## 11.5 Recording decisions

Architectural decisions outlive the people who made them. An **architecture decision record (ADR)** is a short document, kept in the repository, that records one decision: its context, the decision, and its consequences. Michael Nygard proposed the format in 2011, and it is now widespread ([Nygard, 2011](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)). Chapter 14 gives a template.

When a decision is later reversed, write a new ADR that supersedes the old one rather than editing history. The trail of reasons is the valuable part.

## 11.6 Exercises

1. Add a `return_book` use case to the library. Which files change? Did any adapter change?
2. Write an in-memory `Members` adapter and run the same tests against both adapters, as in Chapter 7's contract tests.
3. List the modules of a system you know, and draw the dependencies between them. Which arrows point from business rules to technology? Pick one and invert it with a port.
4. Your team wants to split a monolith into five microservices. Write the list of questions you would want answered first, covering data ownership, transactions, deployment and team structure.
