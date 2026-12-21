# Chapter 5: Error handling


Treat errors as part of a function's interface: decide which failures callers can act on, report those precisely, and let everything else fail loudly and early. Most error-handling bugs come from the opposite habits: catching too much, saying too little, and carrying on in a state nobody planned for.

## 5.1 Fail fast and loudly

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

## 5.2 Exceptions or return values?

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

## 5.3 Design an exception hierarchy for your callers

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

## 5.4 Never swallow errors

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

## 5.5 Add context with `raise ... from`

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

## 5.6 Clean up with context managers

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

## 5.7 Ask forgiveness or permission?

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

## 5.8 Transient failures: retry carefully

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

## 5.9 Where to report errors

Log or report an error once, at the boundary where it is handled, such as the top of a web request handler or a command-line program's `main`. Logging the same error at every level it passes through fills logs with duplicates and hides the original. At that boundary, decide what the user sees (a friendly message and a reference number) and what operators see (the full traceback and context).

## 5.10 Exercises

1. Search a codebase you know for `except Exception`, `except:` and `except ...: pass`. For each, decide which exceptions it really meant to catch, and fix one.
2. Extend the payments example with an `InvalidAmount` error raised for zero or negative amounts. Should it inherit from `PaymentError`, `ValueError`, or both? Justify your choice.
3. Change `with_retries` to stop retrying once a total time budget is spent, not just after a number of attempts. Write tests using a fake clock.
4. Write the `parseQuantity` example in Python twice: once raising exceptions, once returning a small `Result` object. Which call sites read better?
