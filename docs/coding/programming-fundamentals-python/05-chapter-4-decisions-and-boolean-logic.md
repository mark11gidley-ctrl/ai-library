# Chapter 4: Decisions and boolean logic


Programs become useful when they behave differently in different situations. This chapter shows how a program makes decisions: comparing values, combining conditions with `and`, `or` and `not`, and choosing between paths with `if`, `elif`, `else` and `match`.

## 4.1 Comparisons

A **comparison** produces a boolean, `True` or `False`.

| Operator | Meaning | Example | Result |
| --- | --- | --- | --- |
| `==` | equal to | `3 == 3` | `True` |
| `!=` | not equal to | `3 != 4` | `True` |
| `<` | less than | `3 < 2` | `False` |
| `<=` | less than or equal to | `3 <= 3` | `True` |
| `>` | greater than | `5 > 2` | `True` |
| `>=` | greater than or equal to | `2 >= 5` | `False` |

Strings compare alphabetically, character by character, using each character’s code number. All capital letters come before all lower-case letters, which surprises people:

```python
print("apple" < "banana")
print("Zebra" < "apple")
print("apple" == "Apple")
print("apple".lower() == "Apple".lower())
```

Output:

```text
True
True
False
True
```

When you compare text that people typed, convert both sides to the same case first, as in the last line.

Python lets you chain comparisons the way mathematicians write them. `18 <= age < 65` means `18 <= age and age < 65`.

## 4.2 The if statement

An `if` statement runs a block of code only when a condition is true.

```python
temperature = 31
if temperature > 30:
    print("It's hot. Drink water.")
    print("Find some shade.")
print("Done.")
```

Output:

```text
It's hot. Drink water.
Find some shade.
Done.
```

Three details matter:

1. The condition ends with a colon `:`.
2. The lines that belong to the `if` are **indented**, by four spaces. Together they form a **block**.
3. The block ends where the indentation ends. `print("Done.")` is not indented, so it always runs.

In Python, indentation is not decoration; it is the structure of the program. Get it wrong and Python refuses to run:

```python
if True:
print("not indented")   # raises IndentationError
```

Python reports `IndentationError: expected an indented block after 'if' statement on line 1`. Let your editor indent for you, and never mix tabs and spaces.

## 4.3 else and elif

`else` gives the block to run when the condition is false. `elif` (short for “else if”) adds further conditions, checked in order. Python runs the block of the **first** true condition and skips the rest.

```python
score = 73

if score >= 90:
    letter = "A"
elif score >= 80:
    letter = "B"
elif score >= 70:
    letter = "C"
elif score >= 60:
    letter = "D"
else:
    letter = "F"

print(f"Score {score} is a {letter}")
```

Output:

```text
Score 73 is a C
```

Because only the first true branch runs, order matters. A score of 95 is also `>= 70`, but it never reaches that test because `>= 90` came first. If you wrote the tests from lowest to highest, every passing score would get a D. When you write a chain of `elif`, ask: “for each branch, what do I already know is false by the time we get here?”

## 4.4 Combining conditions: and, or, not

| Expression | True when |
| --- | --- |
| `a and b` | both `a` and `b` are true |
| `a or b` | at least one of `a`, `b` is true |
| `not a` | `a` is false |

```python
age = 25
has_ticket = True
is_banned = False

if age >= 18 and has_ticket and not is_banned:
    print("Welcome in.")

print(18 <= age < 65)
```

Output:

```text
Welcome in.
True
```

`not` binds tightest, then `and`, then `or`. So `a or b and c` means `a or (b and c)`. Add parentheses whenever a reader might have to think about it.

**Short-circuit evaluation.** Python stops evaluating as soon as the answer is known. In `a and b`, if `a` is false, `b` is never looked at; in `a or b`, if `a` is true, `b` is skipped. This lets you guard a risky test with a safe one:

```python
x = 0
if x != 0 and 10 / x > 1:   # the division never runs when x is 0
    print("big")
else:
    print("zero or small")

name = ""
display_name = name or "Anonymous"   # use a default when name is empty
print(display_name)
```

Output:

```text
zero or small
Anonymous
```

## 4.5 Worked example: leap years

Exercise 1.5 asked for the leap year rule. Here it is as one boolean expression, checked against the four test years. The `for` line repeats the body for each year; loops are the subject of the next chapter.

```python
for year in [1900, 2000, 2024, 2026]:
    is_leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    print(year, is_leap)
```

Output:

```text
1900 False
2000 True
2024 True
2026 False
```

Check the reasoning for each year against the rule. 1900 is divisible by 4 and by 100 but not by 400, so it is not a leap year. 2000 is divisible by 400, so it is. Testing the awkward cases, not just 2024, is what gives you confidence in the expression.

## 4.6 Nested and flat decisions

You can put an `if` inside another `if`. Deep nesting quickly becomes hard to read, though, and it is usually possible to flatten it.

```python
# Nested: three levels deep
age, has_licence, insured = 30, True, False
if age >= 17:
    if has_licence:
        if insured:
            print("You may drive.")
        else:
            print("You need insurance.")
    else:
        print("You need a licence.")
else:
    print("You are too young.")

# Flat: each problem handled once, in order
if age < 17:
    print("You are too young.")
elif not has_licence:
    print("You need a licence.")
elif not insured:
    print("You need insurance.")
else:
    print("You may drive.")
```

Output:

```text
You need insurance.
You need insurance.
```

The flat version checks each failure in turn and reaches the success case only when every check has passed. Most readers find it easier to follow, and it is easier to add a fourth rule to.

## 4.7 The conditional expression

For a simple choice between two values, Python has a one-line form: `value_if_true if condition else value_if_false`.

```python
n = 7
parity = "even" if n % 2 == 0 else "odd"
print(f"{n} is {parity}")
```

Output:

```text
7 is odd
```

Use it for short choices of a value. If either side needs more than a few words, use a normal `if` statement.

## 4.8 The match statement

Python 3.10 added `match`, which compares a value against a series of **patterns**. For simple values it reads like a tidy `elif` chain, but it can also take apart structured data, which makes it excellent for commands:

```python
command = "go north"

match command.split():
    case ["go", direction]:
        print(f"You walk {direction}.")
    case ["look"]:
        print("You see a dark corridor.")
    case ["quit"]:
        print("Goodbye.")
    case _:
        print("I don't understand.")
```

Output:

```text
You walk north.
```

`command.split()` turns the text into a list of words, `["go", "north"]`. The first pattern matches any two-word list starting with `"go"` and captures the second word in the name `direction`. The final `case _` matches anything, like `else`. The full rules are in the official tutorial ([match statements](https://docs.python.org/3/tutorial/controlflow.html#match-statements)) and [PEP 636](https://peps.python.org/pep-0636/).

## Common mistakes

The most famous beginner bug with conditions is this one:

```python
x = 5
if x == 1 or 2:           # wrong: means (x == 1) or (2), and 2 is truthy
    print("This always prints!")

if x == 1 or x == 2:      # right
    print("x is 1 or 2")
else:
    print("x is neither 1 nor 2")
```

Output:

```text
This always prints!
x is neither 1 nor 2
```

Other mistakes to watch for:

- Forgetting the colon at the end of `if`, `elif` and `else` lines.
- Inconsistent indentation inside one block.
- Putting a broad test before a narrow one in an `elif` chain, so the narrow branch can never run.
- Writing `if is_ready == True:` when `if is_ready:` says the same thing more simply.
- Comparing user text without normalising case: `answer == "yes"` fails for `"Yes"`.

## Summary

- Comparisons give `True` or `False`; strings compare alphabetically with capitals first.
- `if`, `elif` and `else` choose one block; only the first true branch runs.
- Indentation defines blocks. Use four spaces.
- `and`, `or` and `not` combine conditions, and short-circuit.
- Prefer flat decision chains to deep nesting. Use `match` for structured choices.

## Exercises

4.1 Write a program that stores a number and prints whether it is positive, negative or zero.

4.2 A cinema charges 6 for children under 12, 8 for people aged 65 and over, and 11 for everyone else. Write the decision chain and test it with the ages 0, 11, 12, 64, 65 and 90.

4.3 Rewrite this without nesting: `if a: if b: print("both")`.

4.4 Predict the value of each expression, then check: `not True or True`, `not (True or True)`, `3 < 5 < 4`, `"" or "default"`, `0 and 1/0`.

4.5 Write a `match` statement that responds to the commands `"help"`, `"take <item>"` and `"drop <item>"`, with a fallback for anything else.
