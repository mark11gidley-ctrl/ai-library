# Chapter 10: Errors and exceptions


Things go wrong in every real program: users type nonsense, files go missing, networks drop. A robust program expects this and responds sensibly instead of crashing or, worse, carrying on with wrong data. This chapter explains Python’s **exceptions**: how to read them, catch them, raise your own and design code that fails clearly.

## 10.1 Three kinds of error

1. **Syntax errors** stop the program before it starts, because the code is not valid Python. Python names the line; you fix the typing.
2. **Runtime errors**, called **exceptions**, happen while the program runs: dividing by zero, opening a missing file, converting `"abc"` to an int. They are the subject of this chapter.
3. **Logic errors** are the hardest. The program runs and finishes, but gives the wrong answer. Nothing tells you about them except testing (Chapter 13) and careful debugging (Chapter 14).

## 10.2 Reading a traceback across functions

When an exception is not handled, Python prints a traceback showing every function call that was active, outermost first.

```python
def average(numbers):
    return sum(numbers) / len(numbers)


def report(scores):
    print(f"Average: {average(scores):.1f}")


report([])   # raises ZeroDivisionError
```

```text
Traceback (most recent call last):
  File "/home/ada/report.py", line 9, in <module>
    report([])   # raises ZeroDivisionError
    ~~~~~~^^^^
  File "/home/ada/report.py", line 6, in report
    print(f"Average: {average(scores):.1f}")
                      ~~~~~~~^^^^^^^^
  File "/home/ada/report.py", line 2, in average
    return sum(numbers) / len(numbers)
           ~~~~~~~~~~~~~^~~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

Read it bottom up. The error is a division by zero, in `average`, at line 2. `average` was called by `report` at line 6, which was called by the main program at line 9. The bug is not really in `average`: it is that `report` was given an empty list. A traceback tells you where the program noticed the problem; you must work out where the problem began.

## 10.3 Catching exceptions with try and except

Put code that might fail in a `try` block, and the response in an `except` block naming the exception you expect.

```python
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None

print(safe_divide(10, 4), safe_divide(1, 0))
```

Output:

```text
2.5 None
```

If the `try` block runs without an exception, the `except` block is skipped. If a `ZeroDivisionError` occurs, Python jumps straight to the `except` block. Any other exception is not caught and travels on as usual.

## 10.4 Worked example: asking until the answer is valid

Chapter 2 left a gap: `int(input(...))` crashes when the user types a word. Combining a loop with `try` closes it.

```python
def ask_number(prompt: str, low: int, high: int) -> int:
    """Ask until the user types a whole number from low to high, and return it."""
    while True:
        text = input(prompt)
        try:
            number = int(text)
        except ValueError:
            print(f"'{text}' is not a whole number. Try again.")
            continue
        if low <= number <= high:
            return number
        print(f"Please enter a number from {low} to {high}.")


age = ask_number("Age: ", 0, 130)
print(f"Thanks, you are {age}.")
```

A sample run:

```text
Age: abc
'abc' is not a whole number. Try again.
Age: -3
Please enter a number from 0 to 130.
Age: 150
Please enter a number from 0 to 130.
Age: 42
Thanks, you are 42.
```

Notice how little is inside the `try`: only the line that can raise the `ValueError`. Keep `try` blocks small, so you never catch an error from a line you did not mean to protect.

## 10.5 Several handlers, else and finally

A `try` statement can have several `except` blocks, an `else` block that runs only when no exception happened, and a `finally` block that runs no matter what, even after a `return`. `finally` is for clean-up that must always happen.

```python
from pathlib import Path

Path("good.txt").write_text("42\n", encoding="utf-8")
Path("bad.txt").write_text("forty-two\n", encoding="utf-8")


def read_number(path: str) -> int | None:
    try:
        with open(path, encoding="utf-8") as f:
            value = int(f.read().strip())
    except FileNotFoundError:
        print(f"{path}: file not found")
        return None
    except ValueError:
        print(f"{path}: does not contain a whole number")
        return None
    else:
        print(f"{path}: read {value}")
        return value
    finally:
        print(f"{path}: done")


for name in ["good.txt", "bad.txt", "missing.txt"]:
    read_number(name)
```

Output:

```text
good.txt: read 42
good.txt: done
bad.txt: does not contain a whole number
bad.txt: done
missing.txt: file not found
missing.txt: done
```

The type hint `int | None` means “an int, or None”. To handle several exceptions the same way, list them in a tuple: `except (ValueError, TypeError):`. To look at the exception itself, name it: `except ValueError as error:`.

## 10.6 The exception family tree

Exceptions are organised in a hierarchy, and an `except` clause catches the named class and everything below it. Part of the tree:

```text
BaseException
 ├── KeyboardInterrupt        (the user pressed Ctrl+C)
 ├── SystemExit               (sys.exit() was called)
 └── Exception                (all ordinary errors)
      ├── ArithmeticError
      │    └── ZeroDivisionError
      ├── LookupError
      │    ├── IndexError
      │    └── KeyError
      ├── OSError
      │    ├── FileNotFoundError
      │    └── PermissionError
      ├── TypeError
      └── ValueError
```

So `except OSError` catches both a missing file and a permission problem, and `except LookupError` catches both bad list indexes and missing dictionary keys. The complete tree is in the documentation under [Built-in Exceptions](https://docs.python.org/3/library/exceptions.html).

Catch the most specific exception that fits. Never write a bare `except:` with nothing after it, and be wary of `except Exception:`. They catch everything, including your own typos (a `NameError` from a misspelt variable is an `Exception` too), and hide real bugs behind a friendly message. A bare `except:` even catches `KeyboardInterrupt`, so the user cannot stop the program with Ctrl+C.

## 10.7 Raising your own exceptions

When your function receives input it cannot handle, `raise` an exception rather than returning a strange value. You did this in Section 6.3. You can also define your own exception classes for errors specific to your program. The `class` syntax is explained in the next chapter; for now, this pattern is all you need:

```python
class InsufficientFundsError(Exception):
    """Raised when a withdrawal is larger than the balance."""


def withdraw(balance: float, amount: float) -> float:
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")
    if amount > balance:
        raise InsufficientFundsError(f"cannot withdraw {amount:.2f} from {balance:.2f}")
    return balance - amount


print(withdraw(100, 30))
for amount in [-5, 500]:
    try:
        withdraw(100, amount)
    except (ValueError, InsufficientFundsError) as error:
        print(f"{type(error).__name__}: {error}")
```

Output:

```text
70
ValueError: amount must be positive, got -5
InsufficientFundsError: cannot withdraw 500.00 from 100.00
```

Good error messages say what was wrong and include the offending value. “Invalid input” helps nobody; “amount must be positive, got -5” tells the reader exactly what to fix.

When you catch one exception and raise a different one, link them with `raise NewError(...) from error`. The traceback then shows both, so the original cause is not lost.

## 10.8 Ask permission or ask forgiveness?

There are two styles of defensive code. **Look before you leap** checks first: `if key in prices: price = prices[key]`. **Easier to ask forgiveness than permission** (EAFP) tries and handles failure: `try: price = prices[key]` with `except KeyError:`. Python programmers usually prefer EAFP when the failure is rare, and it is the only correct choice when the situation can change between the check and the action, as with files that another program might delete. For simple cases a method like `dict.get` beats both.

## 10.9 Exceptions, assertions and validation

Three tools, three jobs:

| Tool | Use it for | Example |
| --- | --- | --- |
| `raise` an exception | bad input from outside your code: users, files, callers | `raise ValueError("age cannot be negative")` |
| `try` / `except` | recovering from a failure you can do something about | ask the user again, use a default, skip a bad row |
| `assert` | checking your own assumptions while developing and testing | `assert total >= 0` |

Do not use `assert` to validate user input. Python can be run with assertions switched off (the `-O` option), and then those checks silently disappear.

## Common mistakes

- Catching everything with a bare `except:` and hiding real bugs.
- Wrapping huge blocks of code in one `try`, so you cannot tell which line failed.
- Catching an exception and doing nothing (`except: pass`). At least report it.
- Returning error codes such as `-1` instead of raising, so callers can forget to check.
- Writing vague messages like “Error!” instead of saying what went wrong and with which value.

## Summary

- Syntax errors stop a program before it runs; exceptions happen while it runs; logic errors give wrong answers silently.
- Read tracebacks bottom up, then trace back to where the bad data began.
- `try` / `except` handles failures; keep the `try` small and catch specific exceptions.
- `else` runs when nothing failed; `finally` always runs.
- `raise` exceptions for bad input, with clear messages; define your own exception classes when it helps callers.

## Exercises

10.1 Write `parse_price(text)` that converts strings like `"4.99"` or `"  12 "` to a float and raises `ValueError` with a clear message for anything else, including negative prices.

10.2 Write a program that reads a file of numbers, one per line, and prints their total, skipping and reporting any line that is not a number (with its line number).

10.3 Modify `ask_number` so the user gets at most three attempts, after which it raises a `ValueError`.

10.4 Write `get_item(items, index)` that returns `items[index]`, or `None` if the index is out of range, first with an `if` check and then with `try`/`except`. Which do you find clearer?

10.5 Define an exception class `InvalidMoveError` for a board game, and a function `make_move(board, row, col)` that raises it, with a helpful message, when the square is outside a 3 × 3 board or already taken.
