# Chapter 13: Testing


You test every program you write, even if only by running it and looking at the output. **Automated tests** make that checking repeatable: a few seconds after any change, they tell you whether everything still works. This chapter shows how to write tests with pytest, the most widely used Python testing tool, what to test, and how testing changes the way you design code.

## 13.1 Why automate testing?

Checking by hand works for a ten-line script. It breaks down quickly as programs grow:

- **You forget cases.** By the third change you no longer re-check the empty list or the negative number.
- **Changes break distant code.** Fixing one function can quietly break another that depends on it. This is called a **regression**.
- **Fear slows you down.** Without tests, improving working code feels risky, so it never gets improved.

A test suite turns all of your past checks into a safety net that runs in seconds. It also documents how your code is meant to behave, in a form that cannot go out of date without someone noticing.

## 13.2 Installing and running pytest

You met `assert` in Section 6.5. pytest builds on it: you write plain functions full of `assert` statements, and pytest finds them, runs them and reports the results clearly. Install it into your project’s virtual environment (Section 12.6):

```console
# not run: installs from the internet
$ python -m pip install pytest
```

pytest’s rules for finding tests are simple: files named `test_*.py`, and functions inside them named `test_*`. The [pytest documentation](https://docs.pytest.org/) covers everything in this chapter in more depth.

## 13.3 A first test suite

Here is a small module to test, `textstats.py`:

```python
# file: textstats.py
"""Simple statistics about text."""
from collections import Counter
from pathlib import Path
import string


def word_count(text: str) -> int:
    """Return the number of whitespace-separated words in text."""
    return len(text.split())


def average_word_length(text: str) -> float:
    """Return the mean length of the words in text."""
    words = text.split()
    if not words:
        raise ValueError("text contains no words")
    return sum(len(word) for word in words) / len(words)


def most_common_word(text: str) -> str:
    """Return the most frequent word, ignoring case and punctuation.

    If several words are equally common, the one that appears first wins.
    """
    words = [word.strip(string.punctuation).lower() for word in text.split()]
    words = [word for word in words if word]
    if not words:
        raise ValueError("text contains no words")
    return Counter(words).most_common(1)[0][0]


def count_words_in_file(path: Path) -> int:
    """Return the number of words in a UTF-8 text file."""
    return word_count(path.read_text(encoding="utf-8"))
```

And its tests, in `test_textstats.py` in the same folder:

```python
# file: test_textstats.py
import pytest

from textstats import (
    average_word_length,
    count_words_in_file,
    most_common_word,
    word_count,
)


def test_word_count_simple():
    assert word_count("the cat sat") == 3


def test_word_count_ignores_extra_whitespace():
    assert word_count("  the   cat \n sat ") == 3


def test_word_count_empty_string():
    assert word_count("") == 0


@pytest.mark.parametrize(
    "text, expected",
    [("a bb ccc", 2.0), ("hello", 5.0), ("hi there", 3.5)],
)
def test_average_word_length(text, expected):
    assert average_word_length(text) == pytest.approx(expected)


def test_average_word_length_rejects_empty_text():
    with pytest.raises(ValueError, match="no words"):
        average_word_length("   ")


def test_most_common_word_ignores_case_and_punctuation():
    assert most_common_word("The cat. the hat! THE bat?") == "the"


def test_most_common_word_tie_goes_to_first_word():
    assert most_common_word("dog cat") == "dog"


def test_count_words_in_file(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("one two\nthree\n", encoding="utf-8")
    assert count_words_in_file(path) == 3
```

Run pytest from the folder. `-q` means quiet; `-v` lists every test by name.

```console
$ python -m pytest -q test_textstats.py
```

Output (the timing will differ):

```text
..........                                                               [100%]
10 passed in 0.02s
```

Each dot is a passing test. There are ten, because the parametrized test runs once for each of its three cases. Four features of pytest appear in this file:

1. **Plain `assert`.** When an assertion fails, pytest shows the values on both sides, so you rarely need extra messages.
2. **`pytest.approx`** compares floats with a small tolerance, avoiding the problem from Section 3.2.
3. **`pytest.raises`** checks that code raises the exception you expect. Testing failure behaviour is as important as testing success.
4. **`@pytest.mark.parametrize`** runs one test with many inputs, so adding a case is one line.

The last test asks for an argument named `tmp_path`. pytest notices the name and supplies a fresh temporary folder, deleted afterwards. Helpers provided this way are called **fixtures**, and they let tests use files without leaving a mess.

## 13.4 Reading a failure

A test that fails is doing its job. Here is a test that cannot pass, because it compares floats exactly:

```python
# file: test_money.py
def test_adding_prices():
    assert 0.1 + 0.2 == 0.3
```

```console
# exits non-zero: this test fails on purpose
$ python -m pytest -q test_money.py
```

Output (abridged):

```text
F                                                                        [100%]
=================================== FAILURES ===================================
______________________________ test_adding_prices ______________________________

    def test_adding_prices():
>       assert 0.1 + 0.2 == 0.3
E       assert (0.1 + 0.2) == 0.3

test_money.py:2: AssertionError
=========================== short test summary info ============================
FAILED test_money.py::test_adding_prices - assert (0.1 + 0.2) == 0.3
1 failed in 0.01s
```

The `F` marks the failure, the `>` marks the failing line, and the `E` lines explain it. The fix is to compare with a tolerance:

```python
# file: test_money.py
import pytest


def test_adding_prices():
    assert 0.1 + 0.2 == pytest.approx(0.3)
```

Now the whole suite passes:

```console
$ python -m pytest -q
```

Output (the timing will differ):

```text
...........                                                              [100%]
11 passed in 0.02s
```

When a test fails, first decide which is wrong: the code or the test. Both happen. Never “fix” a failing test by deleting it or loosening it until it passes without understanding why it failed.

## 13.5 What to test

You cannot test every possible input, so choose inputs that are most likely to reveal bugs:

- **Typical cases:** ordinary input, to show the function works at all.
- **Edge cases:** empty strings and lists, zero, one item, the first and last positions, the largest allowed value.
- **Error cases:** invalid input should raise the right exception with a useful message.
- **Every branch:** each `if`, `elif` and `else` should be exercised by at least one test.
- **Every bug you fix:** write a test that reproduces the bug before fixing it, so it can never return unnoticed.

Keep each test small and focused on one behaviour, and give it a name that says what it checks, such as `test_word_count_empty_string`. When it fails, the name alone should tell you what broke. Many testers lay out each test in three steps, **arrange, act, assert**: set up the inputs, call the code, check the result.

A tool called coverage.py (`python -m pip install coverage`) reports which lines your tests never ran. High coverage does not prove code is correct, but low coverage shows exactly where you are flying blind.

## 13.6 Designing code that is easy to test

Code that mixes calculation with `input`, `print`, files, randomness or the current time is hard to test. The cure is to separate them: keep the logic in pure functions that take arguments and return values, and keep the input and output in a thin outer layer.

| Hard to test | Easy to test |
| --- | --- |
| A function that calls `input()`, computes and prints | `compute(values)` returns a result; `main()` does the input and printing |
| A function that reads a fixed file path | A function that takes the path, or the text, as an argument |
| A function that calls `random.randint` inside | A function that takes the random source or number as an argument |
| A function that uses today’s date | A function that takes the date as an argument |

This is not just a testing trick. Code shaped this way is also easier to read, reuse and change. Every project in Chapter 15 is built like this.

## 13.7 Test-driven development

**Test-driven development** (TDD) reverses the usual order. You write a failing test first, then the least code that makes it pass, then tidy the code while the tests stay green. Practitioners describe the cycle as red, green, refactor. Kent Beck’s *Test-Driven Development: By Example* (2002) is the classic introduction.

TDD forces you to decide what a function should do before you decide how, which is the design recipe of Section 6.5 again. You do not have to use it for everything, but try it on your next small function: many programmers find it produces simpler code with fewer bugs.

Python’s standard library includes its own testing framework, `unittest`, in which tests are methods of classes. You will meet it in older projects. pytest can run `unittest` tests too, so you can use pytest everywhere.

## Common mistakes

- Testing only the happy path. The bugs live in the edge cases.
- Tests that depend on each other or on the order they run in. Each test should set up what it needs.
- Comparing floats with `==` instead of `pytest.approx`.
- Naming a test file `textstats_test.py` or a test function `check_count`, so pytest never finds it. Use the `test_` prefix.
- Testing implementation details rather than behaviour, so every small refactor breaks dozens of tests.
- Treating a passing suite as proof of correctness. Tests can only show the presence of bugs they were written to catch.

## Summary

- Automated tests catch regressions in seconds and document intended behaviour.
- pytest runs functions named `test_*` in files named `test_*.py`; use plain `assert`.
- Use `pytest.approx` for floats, `pytest.raises` for exceptions, `parametrize` for many cases and `tmp_path` for files.
- Test typical, edge and error cases, every branch, and every bug you fix.
- Separate logic from input and output so the logic can be tested.

## Exercises

13.1 Write pytest tests for the `is_palindrome` function from Section 8.6, including at least two edge cases.

13.2 Write tests for the `withdraw` function from Section 10.7 that check both successful withdrawals and both kinds of error.

13.3 The function `def grade(score): ...` from Section 4.3 should return a letter for scores 0 to 100. Write it as a function, then write a parametrized test covering every boundary (59, 60, 69, 70, and so on).

13.4 Use TDD to write `reading_time(text, words_per_minute=200)`, which returns the minutes needed to read a text, rounded up to a whole minute, with a minimum of 1. Write each test before the code that makes it pass.

13.5 Take a program you wrote for an earlier exercise that uses `input` and `print`, separate its logic into a pure function, and write tests for that function.
