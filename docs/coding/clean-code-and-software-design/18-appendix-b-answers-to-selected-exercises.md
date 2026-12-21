# Appendix B: Answers to selected exercises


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
