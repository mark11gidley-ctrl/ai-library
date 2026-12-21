# Chapter 6: Functions


A **function** is a named, reusable piece of code that takes inputs and produces a result. Functions are how you apply decomposition (Section 1.3) in code: each step of a solution becomes a function with a clear job. This chapter shows how to define functions, pass data in and out, document them, and design them well.

## 6.1 Defining and calling a function

You define a function with `def`, a name, parameters in parentheses, a colon and an indented body.

```python
def greet(name):
    print(f"Hello, {name}!")

greet("Ada")
greet("Grace")
```

Output:

```text
Hello, Ada!
Hello, Grace!
```

Defining a function does not run it; it only creates it. The body runs each time the function is **called**. `name` is a **parameter**, a variable that exists inside the function. `"Ada"` is the **argument**, the value passed in for that call.

## 6.2 Returning a value

Most useful functions compute something and hand it back with `return`. The call then becomes that value, so you can store it, print it or use it in a bigger expression.

```python
def area(width, height):
    return width * height

print(area(3, 4))
room = area(5.5, 4)
print(f"Room: {room} square metres")
print(area(2, 3) + area(4, 5))
```

Output:

```text
12
Room: 22.0 square metres
26
```

`return` ends the function immediately. A function that finishes without reaching a `return` gives back `None`:

```python
def shout(text):
    print(text.upper())

result = shout("hi")
print(result)
```

Output:

```text
HI
None
```

There is an important difference between **printing** a value and **returning** it. Printing shows it to a person and then it is gone. Returning gives it to the code that called the function, which can keep working with it. Prefer functions that return values and leave printing to the top level of the program: they are easier to reuse and much easier to test.

A function can return several values at once by returning a tuple, which the caller unpacks:

```python
def min_max(numbers):
    return min(numbers), max(numbers)

low, high = min_max([4, 1, 9, 7])
print(low, high)
```

Output:

```text
1 9
```

## 6.3 Defaults, keywords and type hints

Parameters can have **default values**, used when the caller leaves them out. Callers can also pass arguments by name, as **keyword arguments**, which makes calls easier to read and lets them skip to the parameter they care about.

```python
def split_bill(total: float, people: int = 2, tip_percent: float = 10) -> float:
    """Return each person's share of a bill, including the tip."""
    if people < 1:
        raise ValueError("people must be at least 1")
    return total * (1 + tip_percent / 100) / people

print(f"{split_bill(84.00, 3, 15):.2f}")
print(f"{split_bill(50.00):.2f}")
print(f"{split_bill(50.00, tip_percent=0):.2f}")
print(f"{split_bill(total=120, people=4, tip_percent=12.5):.2f}")
```

Output:

```text
32.20
27.50
25.00
33.75
```

Three new things appear here.

1. **Type hints** (`total: float`, `-> float`) document what goes in and what comes out. Python does not enforce them, but editors and type checkers use them, and readers rely on them.
2. The string just under the `def` line is a **docstring**. It says what the function does. `help(split_bill)` displays it, and editors show it when you hover over a call. Conventions for docstrings are in [PEP 257](https://peps.python.org/pep-0257/).
3. `raise ValueError(...)` refuses bad input loudly instead of returning a wrong answer. Chapter 10 explains exceptions fully.

This function also fixes both problems found when looking back at the bill splitter in Section 1.7: the money is formatted to two places, and zero people is refused.

## 6.4 Scope: where names live

Variables created inside a function are **local**: they exist only while the function runs and cannot be seen outside. Variables created at the top level of a file are **global**. A local variable with the same name as a global one hides it inside the function; it does not change it.

```python
counter = 0

def try_to_change():
    counter = 99          # a new local variable, not the global one
    print("inside:", counter)

try_to_change()
print("outside:", counter)
```

Output:

```text
inside: 99
outside: 0
```

Python has a `global` statement that lets a function change a global variable. Avoid it. Functions that quietly change shared state are a major source of bugs. Pass data in through parameters and send results out with `return`, and every function can be understood on its own.

## 6.5 Designing a function

The textbook *How to Design Programs* (Felleisen and colleagues, MIT Press, free online at [htdp.org](https://htdp.org/)) teaches a **design recipe** that works for any function. Adapted to Python:

1. **Name and signature:** choose a name that says what it does, and write the parameters and their types.
2. **Purpose:** write a one-line docstring saying what it returns.
3. **Examples:** write two or three calls with the answers you expect, worked out by hand, including an edge case.
4. **Body:** write the code.
5. **Test:** turn the examples into checks and run them.

```python
def fahrenheit_to_celsius(fahrenheit: float) -> float:
    """Convert a temperature from degrees Fahrenheit to degrees Celsius."""
    return (fahrenheit - 32) * 5 / 9


assert fahrenheit_to_celsius(32) == 0
assert fahrenheit_to_celsius(212) == 100
assert round(fahrenheit_to_celsius(98.6), 1) == 37.0
assert fahrenheit_to_celsius(-40) == -40   # the scales cross here
print("All checks passed.")
```

Output:

```text
All checks passed.
```

An `assert` statement does nothing if its condition is true, and stops the program with an `AssertionError` if it is false. It is the simplest form of automated testing. Chapter 13 builds a proper test suite on the same idea.

Good functions share a few properties:

- **They do one thing.** If you need “and” to describe it, consider splitting it.
- **They are short.** Most functions fit on one screen; many are under ten lines.
- **They have no surprises.** Given the same arguments they return the same result, and they do not change things the caller did not expect. A function like this is called **pure**.
- **Their names are verbs or questions:** `calculate_tax`, `send_invoice`, `is_valid_email`.

## 6.6 Functions are values

In Python a function is a value like any other. You can store it in a variable or pass it to another function. The built-in `sorted` uses this: its `key` parameter takes a function that says what to sort by.

```python
words = ["banana", "Fig", "apple", "cherry"]

print(sorted(words))                  # capitals sort first
print(sorted(words, key=str.lower))   # ignore case
print(sorted(words, key=len))         # shortest first
print(sorted(words, key=lambda word: word[-1]))   # by last letter
```

Output:

```text
['Fig', 'apple', 'banana', 'cherry']
['apple', 'banana', 'cherry', 'Fig']
['Fig', 'apple', 'banana', 'cherry']
['banana', 'apple', 'Fig', 'cherry']
```

`lambda word: word[-1]` is a **lambda**, a small unnamed function written in one expression. It is handy for a `key`, but give anything longer a proper name with `def`.

## 6.7 A function that calls itself

A function may call itself. This is **recursion**, and it suits problems that contain smaller copies of themselves. The factorial of n, written n!, is n × (n − 1) × … × 1, and also n × (n − 1)!:

```python
def factorial(n: int) -> int:
    """Return n! for a whole number n >= 0."""
    if n == 0:
        return 1                      # the base case stops the recursion
    return n * factorial(n - 1)       # the recursive case shrinks the problem

print(factorial(5))
print(factorial(20))
```

Output:

```text
120
2432902008176640000
```

Every recursive function needs a **base case** that returns without recursing, and each recursive call must move closer to it. Python limits recursion depth (to 1,000 calls by default) to protect against runaway recursion. Recursion is central to trees, searching and sorting, which the *Data Structures and Algorithms* book covers.

## 6.8 Flexible arguments

A parameter written `*name` collects any number of positional arguments into a tuple, and `**name` collects keyword arguments into a dictionary. You will see these in library code; use them sparingly in your own.

```python
def average(*numbers: float) -> float:
    return sum(numbers) / len(numbers)

print(average(2, 4, 9))
print(average(10))
```

Output:

```text
5.0
10.0
```

## Common mistakes

The most surprising function bug in Python comes from a mutable default value. The default is created **once**, when the function is defined, and shared by every call:

```python
def add_item(item, basket=[]):          # wrong: one list shared by all calls
    basket.append(item)
    return basket

print(add_item("apple"))
print(add_item("pear"))                 # the apple is still there!


def add_item_fixed(item, basket=None):  # right: make a new list per call
    if basket is None:
        basket = []
    basket.append(item)
    return basket

print(add_item_fixed("apple"))
print(add_item_fixed("pear"))
```

Output:

```text
['apple']
['apple', 'pear']
['apple']
['pear']
```

Other common mistakes:

- Forgetting the parentheses: `greet` refers to the function, `greet()` calls it.
- Printing inside a function instead of returning, then finding the caller gets `None`.
- Forgetting `return` in one branch, so the function sometimes returns `None`.
- Writing one huge function that does everything. Split it.

## Summary

- `def` creates a function; calling it runs the body with parameters bound to arguments.
- `return` sends a value back; no `return` means `None`.
- Use defaults, keyword arguments, type hints and docstrings to make functions clear.
- Variables inside a function are local; pass data in and return it out.
- Follow the design recipe: signature, purpose, examples, body, tests.
- Never use a mutable value such as `[]` as a default; use `None`.

## Exercises

6.1 Write `is_even(n)` that returns `True` or `False`. Test it with `assert` on 0, 7, −4.

6.2 Write `celsius_to_fahrenheit(c)` using the design recipe, with at least three examples turned into asserts.

6.3 Write `count_vowels(text)` that returns the number of vowels (a, e, i, o, u, either case) in a string.

6.4 Write `clamp(value, low, high)` that returns `low` if `value` is below it, `high` if above it, and `value` otherwise.

6.5 Write a recursive function `sum_digits(n)` that returns the sum of the digits of a non-negative integer, for example 9045 gives 18. Hint: `n % 10` is the last digit and `n // 10` removes it.
