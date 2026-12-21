# Chapter 6: Unit testing


A unit test is a small, fast, automated check that one piece of behaviour works, and a good suite of them is what makes every later change in this book safe. Write tests that describe behaviour in the language of the problem, so they survive refactoring and explain the code to the next reader.

## 6.1 Why automate tests

Manual testing checks today's code once. Automated tests check every future version, in seconds, every time anyone changes anything. That is the real payoff: tests are not mainly about finding bugs in new code but about letting you change old code without fear. Michael Feathers goes as far as defining legacy code as “code without tests” ([Feathers, 2004](https://www.oreilly.com/library/view/working-effectively-with/0131177052/)).

Tests also design and document. Code that is hard to test is usually hard to use, because it hides its dependencies or does too much. A clear test is an example of the code being used correctly, and unlike a comment it fails when it stops being true.

## 6.2 What is a unit?

Two schools answer differently, and both work.

- **The classical (Detroit) school** treats a unit as a unit of *behaviour*. A test may exercise several real classes together; only slow or shared resources, such as databases, networks and the clock, are replaced.
- **The mockist (London) school** treats a unit as one class, and replaces every collaborator with a test double, so each test isolates exactly one object ([Freeman and Pryce, 2009](https://www.informit.com/store/growing-object-oriented-software-guided-by-tests-9780321503626)).

Classical tests tend to survive refactoring better, because they do not encode which object calls which. Mockist tests point more precisely at the broken class and push you toward small interfaces. This book leans classical and uses test doubles at the edges of the system; Chapter 7 covers doubles in detail. Martin Fowler's essay “Mocks Aren't Stubs” lays out the trade-off ([Fowler, 2007](https://martinfowler.com/articles/mocksArentStubs.html)).

## 6.3 A first test suite with pytest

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

## 6.4 Properties of good unit tests

The FIRST mnemonic, popularised by Tim Ottinger and Jeff Langr, summarises what keeps a suite useful ([Langr, Hunt and Thomas, 2015](https://pragprog.com/titles/utj2/pragmatic-unit-testing-in-java-8-with-junit/)):

- **Fast:** milliseconds each, so the whole suite runs on every save.
- **Isolated:** no test depends on another having run first, or on shared state it leaves behind.
- **Repeatable:** the same result every run, on every machine. No real clock, network, randomness without a fixed seed, or test order dependence.
- **Self-validating:** pass or fail, with no human reading output.
- **Timely:** written with the code, not months later.

A test that fails now and then for no code change, a **flaky test**, is worse than no test, because people learn to ignore red builds. Google reported that about 1.5 percent of all test runs in its systems showed flakiness, and that almost 16 percent of its tests had shown some ([Micco, Google Testing Blog, 2016](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html)). Fix or delete flaky tests quickly.

## 6.5 Test behaviour, not implementation

A test should break when behaviour changes and survive when only structure changes. Tests that assert on private attributes, call private helpers or check the exact sequence of internal calls make refactoring expensive, because every structural change breaks tests that were not wrong.

Ask: if I rewrote this function's body in a completely different way with the same results, would this test still pass? If not, it is testing implementation.

## 6.6 Fixtures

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

## 6.7 Coverage: a floor, not a goal

Coverage tools, such as `coverage.py`, report which lines and branches the tests executed ([coverage.py](https://coverage.readthedocs.io/)). Low coverage reliably points at untested code. High coverage does not prove good tests: a test that calls every function and asserts nothing reaches 100 percent. Use coverage to find gaps, look at branch coverage rather than line coverage, and do not turn a percentage into a target people game.

**Mutation testing** asks a sharper question: if I introduce a small bug, does any test fail? Tools such as `mutmut` change operators and constants one at a time and rerun the suite ([mutmut](https://mutmut.readthedocs.io/)). Surviving mutants show assertions that are missing.

## 6.8 Property-based testing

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

## 6.9 Exercises

1. Add a test to `test_pricing.py` for a coupon applied to an amount that does not divide evenly, such as 9.99 with 25 percent off. Decide what rounding rule the business wants and make the test say so.
2. Write a property-based test for `subtotal`: the subtotal of two orders combined equals the sum of their subtotals.
3. Take a test suite you know and run it in random order (the `pytest-randomly` plugin does this). Did anything fail? What shared state did you find?
4. Introduce a deliberate bug into `apply_coupon`, such as using `>` where `>=` was meant in some new rule. Did the existing tests catch it? If not, what test was missing?
