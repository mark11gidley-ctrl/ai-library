# Chapter 14: Debugging


Every programmer writes bugs; the skill is finding them quickly. Debugging is not guessing and changing things until the problem goes away. It is a systematic search, much like a scientific experiment. This chapter teaches that method and the tools that support it: print statements, logging, the debugger, and a catalogue of common bugs.

## 14.1 The debugging method

Work through these steps in order, and resist the urge to skip to “change something and see”.

1. **Reproduce it.** Find the exact input and steps that make the bug happen every time. A bug you cannot reproduce, you cannot confirm you have fixed.
2. **Read the evidence.** Read the whole error message and traceback (Section 10.2). If there is no error, write down precisely what you expected and what happened instead.
3. **Form a hypothesis.** Make a specific guess about the cause: “the slice skips the last item”.
4. **Test the hypothesis.** Add a print, run a tiny experiment, or step through in a debugger to confirm or refute it. Change one thing at a time.
5. **Fix the cause, not the symptom.** If a function gets bad data, find where the bad data came from.
6. **Prevent its return.** Add a test that fails without your fix (Section 13.5), and run the whole suite.

When you are stuck, the bug is almost always in the part you are sure is correct. Question your assumptions one by one.

## 14.2 Worked example: a wrong average

This function should return the average of the three highest scores. It runs without error, but the answer is clearly wrong: the top three of these scores are 95, 88 and 80, whose average is about 87.67.

```python
def top_three_average(scores):
    ordered = sorted(scores)
    top = ordered[-3:-1]
    return sum(top) / 3

print(top_three_average([70, 95, 80, 60, 88]))
```

Output:

```text
56.0
```

**Reproduce:** done; this input fails every time. **Evidence:** 56.0 instead of 87.67, so the sum is too small. **Hypothesis:** the wrong items are being summed. **Test:** print the intermediate values. The `=` form of an f-string from Section 3.9 prints each name with its value:

```python
def top_three_average(scores):
    ordered = sorted(scores)
    top = ordered[-3:-1]
    print(f"{ordered=}")
    print(f"{top=}")
    return sum(top) / 3

print(top_three_average([70, 95, 80, 60, 88]))
```

Output:

```text
ordered=[60, 70, 80, 88, 95]
top=[80, 88]
56.0
```

The evidence confirms it: `top` has only two items, and 95 is missing. The slice `[-3:-1]` stops before the last item, because the stop index is excluded (Section 5.4). There is a second, quieter bug too: dividing by a fixed 3 gives a wrong answer whenever there are fewer than three scores.

**Fix the cause** and remove the debugging prints:

```python
def top_three_average(scores: list[float]) -> float:
    """Return the mean of the (up to) three highest scores."""
    if not scores:
        raise ValueError("no scores given")
    top = sorted(scores, reverse=True)[:3]
    return sum(top) / len(top)

print(f"{top_three_average([70, 95, 80, 60, 88]):.2f}")
print(top_three_average([50, 70]))

assert top_three_average([70, 95, 80, 60, 88]) == (95 + 88 + 80) / 3
assert top_three_average([50, 70]) == 60
```

Output:

```text
87.67
60.0
```

The two asserts are the **prevent** step: they would have caught both bugs, and they will catch them if they ever come back.

## 14.3 Print debugging and logging

Adding `print` calls is the oldest debugging tool and still one of the best. Print the values your hypothesis is about, label them (`f"{name=}"` does that for free), and delete the prints when you are done.

For programs that run for a long time, or that you will keep debugging over months, use the standard `logging` module instead. Log messages have **levels** (DEBUG, INFO, WARNING, ERROR, CRITICAL), so you can leave detailed messages in the code and choose how many to see without editing it.

```python
import logging
import sys

logging.basicConfig(stream=sys.stdout, level=logging.DEBUG,
                    format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)


def parse_scores(lines: list[str]) -> list[int]:
    scores = []
    for number, line in enumerate(lines, start=1):
        try:
            scores.append(int(line))
        except ValueError:
            log.warning("line %d: skipped %r", number, line)
    log.debug("parsed %d scores", len(scores))
    return scores


print(parse_scores(["91", "eighty", "73"]))
```

Output:

```text
WARNING line 2: skipped 'eighty'
DEBUG parsed 2 scores
[91, 73]
```

Change `level=logging.DEBUG` to `level=logging.WARNING` and the DEBUG line disappears, while the warning stays. In real programs logs usually go to standard error or to a file rather than standard output; this example sends them to standard output so you can see them next to the result. The [Logging HOWTO](https://docs.python.org/3/howto/logging.html) is the official guide.

## 14.4 The debugger

A **debugger** pauses your program at a line you choose and lets you inspect every variable, then run one line at a time. Python’s built-in debugger is `pdb`. Put `breakpoint()` in your code where you want to stop, then run the program normally:

```python
# not run: breakpoint() pauses for interactive input
def top_three_average(scores):
    ordered = sorted(scores)
    breakpoint()                 # execution stops here
    top = ordered[-3:-1]
    return sum(top) / 3
```

At the `(Pdb)` prompt you type commands:

| Command | Does |
| --- | --- |
| `p ordered` | print the value of an expression |
| `n` | run the next line, stepping over function calls |
| `s` | step into the function called on this line |
| `c` | continue running until the next breakpoint |
| `l` | list the code around the current line |
| `w` | show where you are: the call stack |
| `q` | quit |

The debuggers built into VS Code, PyCharm and other editors do the same things with buttons: click in the margin to set a breakpoint, then step through and watch variables update in a side panel. Learning one of them well pays off for the rest of your career. The [pdb documentation](https://docs.python.org/3/library/pdb.html) lists every command.

## 14.5 More techniques

- **Rubber duck debugging.** Explain the code, line by line, out loud, to a colleague or to a rubber duck on your desk. Saying what each line does often reveals the line that does not do what you think. The name comes from *The Pragmatic Programmer* by Andrew Hunt and David Thomas.
- **Divide and conquer.** If you do not know where the bug is, cut the search space in half: check the data at the midpoint of the program. If it is already wrong there, the bug is in the first half; otherwise the second. Repeat. This is binary search again, applied to code. With version control you can do the same across history: `git bisect` finds the commit that introduced a bug (see the *Git, the Command Line and Developer Tools* book).
- **Make the failing case smaller.** Shrink the input that triggers the bug until removing anything more makes the bug vanish. A tiny failing example often points straight at the cause.
- **Check your assumptions explicitly.** Add `assert` statements for what must be true: `assert len(top) == 3`. Failing asserts locate bugs early.
- **Take a break.** A short walk solves an astonishing number of bugs.
- **Ask well.** When you ask a person or an AI assistant for help, give the smallest code that reproduces the problem, the full error message, what you expected and what you have tried. Then check the suggested fix by understanding it and testing it, not by trusting it.

## 14.6 A catalogue of common bugs

Most bugs are old friends. When something goes wrong, check this list.

| Symptom | Likely cause | Chapter |
| --- | --- | --- |
| `TypeError` adding a number and a string | forgot to convert `input` or file data with `int` or `float` | 2, 3 |
| Result off by one item, or loop runs one time too many or few | `range` or slice stop is excluded | 5, 7 |
| A list changes “by itself” | two names refer to the same list (aliasing) | 7 |
| Data from a previous call reappears | mutable default argument | 6 |
| Function result is `None` | forgot `return`, or used the result of `.sort()` | 6, 7 |
| A condition is always true | `x == 1 or 2`, or `=` mixed up with `==` | 4 |
| Float comparison fails | exact `==` on floats | 3 |
| `NameError` | typo, or variable used before assignment, or outside its scope | 2, 6 |
| `KeyError` / `IndexError` | missing key or index past the end | 7 |
| `FileNotFoundError` for a file that exists | wrong current working directory | 9 |
| Changes to code have no effect | running a different file, or an old copy, than the one you edited | 2 |
| Import finds the wrong module | a file of yours named like a standard module | 12 |
| Program hangs | infinite loop: the condition never changes | 5 |

## Common mistakes

- Changing several things at once, so you cannot tell which change mattered.
- Fixing the symptom (special-casing one input) instead of the cause.
- Not reading the whole error message.
- Forgetting to remove debugging prints before sharing code.
- Fixing a bug without adding a test, so it comes back later.

## Summary

- Debug systematically: reproduce, read, hypothesise, test, fix the cause, prevent.
- Print intermediate values with `f"{name=}"`; use `logging` for lasting diagnostics.
- Use `breakpoint()` or your editor’s debugger to pause and inspect a running program.
- Divide and conquer, shrink the failing case, and explain the code aloud.
- Learn the common bug patterns; most bugs are ones you have seen before.

## Exercises

14.1 This function should count the vowels in a word but returns the wrong answer for `"Education"`. Find and fix the bug, and add a test:

```python
# not run: exercise code with a bug for you to find
def count_vowels(word):
    count = 0
    for letter in word:
        if letter in "aeiou":
            count += 1
    return count
```

14.2 This function should return the positions of every occurrence of `target` in `items`, but it sometimes misses items. Find out when, explain why, and fix it:

```python
# not run: exercise code with a bug for you to find
def positions(items, target):
    result = []
    for i in range(1, len(items)):
        if items[i] == target:
            result.append(i)
    return result
```

14.3 Add logging to the `ask_number` function from Section 10.4 so that every rejected input is logged at INFO level.

14.4 Set a breakpoint inside the `split_bill` function from Section 6.3, run it, and use `p`, `n` and `c` to inspect `total`, `people` and `tip_percent`.

14.5 Write a short checklist, in your own words, that you will follow the next time a program gives a wrong answer without an error message.
