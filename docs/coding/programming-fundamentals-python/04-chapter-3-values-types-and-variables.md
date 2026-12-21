# Chapter 3: Values, types and variables


Every piece of data in a program is a **value**, and every value has a **type** that decides what you can do with it. Variables are the names you give values so you can use them later. This chapter covers Python’s basic types, how variables really work, and how to convert between types safely.

## 3.1 The basic types

Python has five basic types you will use constantly.

| Type | What it holds | Examples |
| --- | --- | --- |
| `int` | whole numbers of any size | `0`, `42`, `-7`, `1_000_000` |
| `float` | numbers with a decimal point | `3.14`, `-0.5`, `2.0`, `1e6` |
| `str` | text (a string of characters) | `"hello"`, `'Ada'`, `""` |
| `bool` | truth values | `True`, `False` |
| `NoneType` | the absence of a value | `None` |

The built-in `type` function tells you the type of any value:

```python
print(type(42))
print(type(3.14))
print(type("hello"))
print(type(True))
print(type(None))
```

Output:

```text
<class 'int'>
<class 'float'>
<class 'str'>
<class 'bool'>
<class 'NoneType'>
```

The type matters because operations mean different things for different types. `+` adds numbers but joins strings, and `*` multiplies numbers but repeats strings:

```python
print(3 + 4, "3" + "4")
print(3 * 4, "3" * 4)
```

Output:

```text
7 34
12 3333
```

## 3.2 Integers and floats

Python integers have no fixed size limit. They grow as large as your computer’s memory allows, which is unusual among languages:

```python
print(2 ** 100)
print(1_000_000 * 1_000_000)   # underscores make big numbers readable
```

Output:

```text
1267650600228229401496703205376
1000000000000
```

Floats are different. They are stored in binary with a fixed amount of precision (about 15 to 17 significant decimal digits), so most decimal fractions cannot be stored exactly. This surprises everyone once:

```python
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(round(0.1 + 0.2, 10) == 0.3)
```

Output:

```text
0.30000000000000004
False
True
```

This is not a Python bug. It is how almost every computer stores decimals, following the IEEE 754 standard, and the Python tutorial has a clear chapter on it ([Floating-Point Arithmetic: Issues and Limitations](https://docs.python.org/3/tutorial/floatingpoint.html)). Two rules follow:

1. Never test floats for exact equality. Use `math.isclose(a, b)` or compare after rounding.
2. For money, where every cent must be exact, use whole numbers of cents or the `decimal` module.

```python
import math
from decimal import Decimal

print(math.isclose(0.1 + 0.2, 0.3))
print(Decimal("0.10") + Decimal("0.20"))
print(1999 + 1)   # 19.99 + 0.01 stored as whole cents
```

Output:

```text
True
0.30
2000
```

The *How Computers Work, with C* book in this series explains how integers and floats are laid out in memory, bit by bit.

## 3.3 Variables are names

A **variable** is a name that refers to a value. You create one with an **assignment statement**: a name, an equals sign, and an expression.

```python
width = 8
height = 5
area = width * height
print("Area:", area)
```

Output:

```text
Area: 40
```

Read `=` as “now refers to”, not “equals”. Python first works out the value on the right, then attaches the name on the left to it. That is why this line, nonsense in algebra, makes perfect sense in a program:

```python
count = 10
count = count + 1   # take the value of count, add 1, rename the result count
print(count)
```

Output:

```text
11
```

A useful mental picture: values are objects in memory, and variables are labels tied to them. Assignment moves a label; it never copies or changes the object. So after `y = x`, both names point at the same value, and reassigning `x` later moves only the `x` label:

```python
x = 5
y = x
x = x + 1
print(x, y)
```

Output:

```text
6 5
```

This picture becomes important in Chapter 7, when two names can point at the same list and a change through one name is visible through the other.

## 3.4 Shortcuts for assignment

**Augmented assignment** combines an operation with assignment: `total += 5` means `total = total + 5`. The same works for `-=`, `*=`, `/=`, `//=` and `%=`.

You can assign several names at once, and swap two values without a temporary variable:

```python
score = 0
score += 10
score *= 3
print(score)

x, y = 1, 2
x, y = y, x      # swap
print(x, y)
```

Output:

```text
30
2 1
```

## 3.5 Naming variables well

Python’s rules for names: letters, digits and underscores only; they cannot start with a digit; they are case sensitive (`total` and `Total` are different); and they cannot be one of Python’s reserved **keywords**, such as `if`, `for`, `def`, `class`, `return`, `True` or `None`.

The rules are easy. Choosing good names is a lifelong skill. A good name says what the value means:

| Weak | Better | Why |
| --- | --- | --- |
| `x` | `price` | says what it is |
| `d` | `days_until_deadline` | says what it measures |
| `list1` | `unpaid_invoices` | says why it exists |
| `temp` | `celsius` | gives the unit |

By convention, a name written in capitals, such as `MAX_PLAYERS = 4`, is a **constant**: a value that should not change while the program runs. Python does not enforce this; it is a promise to the reader.

Avoid naming your variables after built-in functions such as `list`, `str`, `sum`, `max`, `input` or `type`. It works, but it hides the built-in for the rest of the program, which causes confusing errors later.

## 3.6 Converting between types

The type names double as conversion functions.

```python
print(int("42") + 1)     # string to int
print(float("2.5") * 2)  # string to float
print(str(42) + "!")     # int to string
print(int(3.99))         # float to int drops the fraction
print(round(3.99))       # round to the nearest whole number
print(round(2.5), round(3.5))
```

Output:

```text
43
5.0
42!
3
4
2 4
```

The last line catches people out. Python’s `round` uses “round half to even”, also called banker’s rounding: a value exactly halfway rounds to the nearest even number. This avoids a bias toward rounding up when you round many numbers.

A conversion that makes no sense raises an error:

```python
age = int("forty")   # raises ValueError
```

The error says `ValueError: invalid literal for int() with base 10: 'forty'`. You will learn to catch and handle it in Chapter 10.

## 3.7 Booleans and truthiness

A **boolean** is `True` or `False`. Comparisons produce booleans: `5 > 3` is `True`, `"a" == "b"` is `False`. You will use them constantly in the next chapter.

Every value in Python can also be treated as true or false. The “falsy” values are `False`, `None`, zero (`0`, `0.0`) and empty collections (`""`, `[]`, `{}`). Everything else is “truthy”. The `bool` function shows the result:

```python
print(bool(0), bool(7), bool(-1))
print(bool(""), bool("hello"), bool("0"))
print(bool(None), bool([]))
```

Output:

```text
False True True
False True True
False False
```

Note that the string `"0"` is truthy: it is not empty. Only its contents look like zero.

## 3.8 None

`None` means “no value here”. It is used for things that are missing, unknown or not yet set: a middle name a person does not have, a search that found nothing. There is only one `None`, and you test for it with `is`, not `==`:

```python
middle_name = None
if middle_name is None:
    print("No middle name recorded")
```

Output:

```text
No middle name recorded
```

## 3.9 Putting values into text with f-strings

An **f-string** is a string with an `f` before the opening quote. Inside it, anything in curly braces is evaluated and inserted. It is the clearest way to build messages, and you will use it in almost every program from now on. Chapter 8 covers it in depth; here are the essentials.

```python
name = "Ada"
languages = 3
price = 4.5

print(f"{name} knows {languages} languages.")
print(f"Next year she will know {languages + 1}.")
print(f"Price: {price:.2f}")       # two decimal places
print(f"{name=}, {languages=}")     # handy for debugging
```

Output:

```text
Ada knows 3 languages.
Next year she will know 4.
Price: 4.50
name='Ada', languages=3
```

Now the bill-splitting program from Chapter 1 can show money properly:

```python
bill, tip_percent, people = 84.00, 15, 3
total = bill * (1 + tip_percent / 100)
print(f"Each person pays {total / people:.2f}")
```

Output:

```text
Each person pays 32.20
```

## 3.10 Dynamic typing and type hints

Python is **dynamically typed**: a variable has no fixed type, and the same name can refer to an int now and a string later. The value carries the type, not the name. This makes Python quick to write, but it means type mistakes show up only when the line runs.

You can add optional **type hints** that document what a name is meant to hold. Python itself ignores them when running, but editors and checkers such as mypy use them to catch mistakes before you run anything. They are described in [PEP 484](https://peps.python.org/pep-0484/).

```python
temperature: float = 21.5
city: str = "Leeds"
print(f"{city}: {temperature} C")
```

Output:

```text
Leeds: 21.5 C
```

This book uses type hints on functions from Chapter 6 onward, where they help most.

## Common mistakes

- Comparing floats with `==`. Use `math.isclose` or work in whole units.
- Using `=` (assignment) where you meant `==` (comparison). Python usually refuses this inside an `if`, with a `SyntaxError`.
- Forgetting to convert `input` results with `int` or `float`.
- Naming a variable `list`, `str`, `sum` or `max`, and then finding the built-in no longer works.
- Expecting `round(2.5)` to be 3.

## Summary

- Every value has a type; the type decides what operations mean.
- `int` is exact and unlimited; `float` is approximate. Use `decimal` or whole cents for money.
- A variable is a name attached to a value; `=` moves the name.
- `int`, `float`, `str` and `bool` convert between types.
- f-strings put values into text: `f"{value:.2f}"`.

## Exercises

3.1 Predict the type and value of each: `7 / 7`, `7 // 7`, `"7" * 2`, `7 > 7`, `bool("False")`. Check in the REPL.

3.2 Write a program that stores the length and width of a room in metres and prints its area and perimeter using f-strings, with one decimal place.

3.3 Without running it, work out what this prints, then check: `a = 3`, `b = a`, `a = a * 2`, `b += 1`, `print(a, b)`.

3.4 A shop sells pens at 0.35 each. Write a program that calculates the cost of 3 pens exactly, without float rounding errors, in two different ways.

3.5 Rename the variables in this program so a stranger could understand it: `a = 1.5`, `b = 40`, `c = a * b`, `print(c)`. It calculates weekly pay from an hourly rate and hours worked.
