# Chapter 10: Design patterns in Python


A design pattern is a named, reusable answer to a design problem that keeps recurring. The value is mostly the shared vocabulary: saying “put an adapter in front of the vendor client” communicates a whole design in five words. In Python, many classic patterns shrink to a function or a few lines, so learn the problem each one solves rather than its class diagram.

## 10.1 Where patterns come from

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

## 10.2 Strategy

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

## 10.3 Factory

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

## 10.4 Adapter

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

## 10.5 Decorator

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

## 10.6 Observer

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

## 10.7 Command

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

## 10.8 Iterator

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

## 10.9 Singleton, and why to be wary

**Problem:** exactly one instance should exist, such as a configuration or a connection pool. In Python, a module is already a singleton: it is imported once, and every importer shares it. A module-level instance (`settings = Settings()`) is usually all you need.

Be cautious, though. A singleton is global state. Code that reaches for it hides a dependency, and tests that change it leak into each other. Prefer creating the one instance at the composition root and passing it in (Chapter 9), which gives you a single instance without the hidden coupling.

## 10.10 Using patterns well

- **Start from the problem.** Reach for a pattern when you feel the pain it addresses, such as a growing `if` chain over algorithms (Strategy) or a vendor API leaking everywhere (Adapter).
- **Prefer the lightest form.** A function beats a one-method class; a dictionary of functions beats a class hierarchy when variants differ only in behaviour.
- **Name it.** If you do use a pattern, say so in a name or docstring (`PaymentGatewayAdapter`), so readers recognise the shape.
- **Beyond the Gang of Four.** For business applications, Martin Fowler's *Patterns of Enterprise Application Architecture* names patterns such as Repository, Unit of Work and Data Mapper ([Fowler, 2002](https://martinfowler.com/books/eaa.html)); *Architecture Patterns with Python* applies several of them in Python ([Percival and Gregory, 2020](https://www.cosmicpython.com/)).

## 10.11 Exercises

1. Turn the `if plan == ...` chain from Chapter 8's original billing code into the Strategy pattern using functions. Compare it with the data-driven version from Chapter 8. When would each be better?
2. Write a `CachingWeather` object decorator for the `Weather` protocol that remembers results for the same coordinates. Test that the wrapped client is called only once for repeated requests.
3. Make the `EventBus` robust: if one handler raises, the others should still run, and the errors should be collected and reported. Write the tests first.
4. Add a `Delete` command to the editor with working undo. Then add `redo`.
