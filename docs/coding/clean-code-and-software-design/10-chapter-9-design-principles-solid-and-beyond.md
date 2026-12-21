# Chapter 9: Design principles: SOLID and beyond


Design principles are compressed experience about one question: which code should depend on which, so that likely changes stay local. Use them to explain and test a design decision, not as rules to satisfy for their own sake.

## 9.1 The SOLID principles

Robert C. Martin gathered five object-oriented design principles in the early 2000s; Michael Feathers noticed their initials spelled SOLID ([Martin, 2000](https://web.archive.org/web/20150906155800/http://www.objectmentor.com/resources/articles/Principles_and_Patterns.pdf); [Martin, 2002](https://www.informit.com/store/agile-software-development-principles-patterns-and-9780135974445)). Each is described below with a Python example. Python's duck typing and first-class functions make several of them lighter to apply than in Java or C#, but the reasoning carries over.

## 9.2 Single responsibility principle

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

## 9.3 Open–closed principle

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

## 9.4 Liskov substitution principle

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

## 9.5 Interface segregation principle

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

## 9.6 Dependency inversion principle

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

## 9.7 Principles beyond SOLID

- **DRY, “don't repeat yourself”:** “every piece of knowledge must have a single, unambiguous, authoritative representation within a system” ([Hunt and Thomas, 2019](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)). DRY is about knowledge, not text. Two functions that look alike but encode different business rules should stay separate, because they will change for different reasons. Merging them creates coupling that is worse than the duplication.
- **YAGNI, “you aren't gonna need it”:** from Extreme Programming. Do not build features or flexibility until a real need arrives; the cost of carrying unused code is paid every day ([Fowler, 2015](https://martinfowler.com/bliki/Yagni.html)).
- **KISS, “keep it simple”:** prefer the simplest design that meets today's needs. Simple is not the same as easy or short; it means few interwoven concepts.
- **Separation of concerns:** Edsger Dijkstra's term for studying one aspect of a problem in isolation from others ([Dijkstra, 1974](https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD447.html)). Layers, modules and the functional-core pattern of Chapter 3 all apply it.
- **Principle of least astonishment:** a function, API or user interface should behave the way its users expect. If a reasonable reader would be surprised, change the behaviour or the name.
- **Be careful with Postel's law.** “Be liberal in what you accept” made early internet protocols interoperable, but accepting malformed input also creates ambiguity and security holes. RFC 9413 discusses the costs ([Thomson and Schinazi, 2023](https://www.rfc-editor.org/rfc/rfc9413)). Inside your own system, prefer to reject bad input clearly.

## 9.8 When principles conflict

They often do. DRY pushes toward shared code; SRP and loose coupling push toward separate code. YAGNI says do not add the extension point; OCP says design for extension. The way through is to ask the underlying question each principle answers: **when this likely change arrives, how many places must I edit, and how sure can I be that nothing else broke?** Prefer the design that makes the answer “one, and very sure” for the changes you actually expect.

## 9.9 Exercises

1. Find a class in your code that more than one group of people would ask to change. Sketch how you would split it along those lines.
2. Add a `json` exporter to the registry in Section 9.3 without editing `export`. Then write a test that fails if someone registers two exporters under the same name.
3. Write a `Rectangle` class with `set_width` and `set_height`, and a `Square` subclass. Write a function that works for rectangles but breaks for squares. How would you redesign the types so the problem cannot occur?
4. Take a function in your code that imports a database or HTTP library directly. Introduce a protocol for what it needs, inject the real implementation from the entry point, and write a test with a fake.
