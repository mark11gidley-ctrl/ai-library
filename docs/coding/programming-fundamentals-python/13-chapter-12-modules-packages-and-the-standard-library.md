# Chapter 12: Modules, packages and the standard library


No one writes large programs in a single file, and no one writes everything from scratch. **Modules** let you split your code into files and reuse it; the **standard library** gives you hundreds of ready-made modules; and **packages** from the wider community cover almost everything else. This chapter shows how to use all three, and how to keep each project’s dependencies tidy with virtual environments.

## 12.1 Importing modules

A **module** is a Python file whose functions, classes and variables other code can use. `import` loads it.

| Form | Use it as | When |
| --- | --- | --- |
| `import math` | `math.sqrt(2)` | the usual choice: the prefix shows where a name comes from |
| `from math import sqrt, pi` | `sqrt(2)` | a few names used often |
| `import statistics as stats` | `stats.mean(xs)` | a long module name |
| `from math import *` | `sqrt(2)` | avoid: you cannot tell where names came from |

Put imports at the top of the file, standard library first, then third-party packages, then your own modules, as [PEP 8](https://peps.python.org/pep-0008/#imports) recommends. Python runs a module’s code only the first time it is imported in a program; later imports reuse it.

## 12.2 A tour of the standard library

Python is described as having “batteries included” because its standard library is so broad. A few modules you will use often:

```python
import math
import random
import statistics
from datetime import date, timedelta

print(math.sqrt(2), math.pi, math.floor(3.7), math.ceil(3.2))

random.seed(42)        # fix the sequence so the output is repeatable
print(random.randint(1, 100), random.choice(["rock", "paper", "scissors"]))
cards = list(range(1, 11))
random.shuffle(cards)
print(cards)

scores = [91, 87, 48, 73, 55]
print(statistics.mean(scores), statistics.median(scores), round(statistics.stdev(scores), 1))

launch = date(2026, 12, 25)
today = date(2026, 12, 21)
print((launch - today).days, launch.strftime("%A %d %B %Y"))
print(today + timedelta(weeks=6))
print(date.fromisoformat("2027-03-01").isoformat())
```

Output:

```text
1.4142135623730951 3.141592653589793 3 4
82 rock
[8, 6, 3, 9, 10, 7, 2, 4, 5, 1]
70.8 73 19.0
4 Friday 25 December 2026
2027-02-01
2027-03-01
```

`random.seed(42)` makes the “random” numbers repeat exactly from run to run, which is invaluable for testing. Leave it out and you get different numbers each time. To finish the guessing game from Section 5.2, add `import random` at the top and replace `secret = 34` with `secret = random.randint(1, 100)`. Note that `random` is fine for games and simulations but not for passwords or security tokens; use the `secrets` module for those.

Other modules worth knowing:

| Module | What it is for |
| --- | --- |
| `pathlib`, `shutil` | paths, copying and moving files (Chapter 9) |
| `csv`, `json` | data files (Chapter 9) |
| `collections` | `Counter`, `defaultdict`, `deque` and other specialised containers |
| `itertools` | building blocks for loops: combinations, permutations, grouping |
| `datetime`, `zoneinfo` | dates, times and time zones |
| `re` | regular expressions, a mini-language for searching text |
| `logging` | recording what a program does, more flexibly than `print` |
| `argparse` | command-line options for your scripts |
| `sqlite3` | a complete SQL database in a single file |
| `unittest` | a testing framework (Chapter 13 uses pytest instead) |

The [Python Standard Library](https://docs.python.org/3/library/index.html) documentation lists them all. Before writing a general-purpose function, spend two minutes checking whether the standard library already has it.

## 12.3 Writing your own module

Any `.py` file is a module. Save this as `temperature.py`:

```python
# file: temperature.py
"""Convert temperatures between Celsius and Fahrenheit."""


def c_to_f(celsius: float) -> float:
    return celsius * 9 / 5 + 32


def f_to_c(fahrenheit: float) -> float:
    return (fahrenheit - 32) * 5 / 9


def main() -> None:
    for celsius in (0, 21, 100):
        print(f"{celsius} C = {c_to_f(celsius):.1f} F")


if __name__ == "__main__":
    main()
```

The first line is a comment naming the file. Run the module directly and `main` runs:

```console
$ python temperature.py
```

Output:

```text
0 C = 32.0 F
21 C = 69.8 F
100 C = 212.0 F
```

Import it from another file in the same folder and you get the functions, but `main` does not run:

```python
import temperature
from temperature import c_to_f as to_fahrenheit

print(round(temperature.f_to_c(98.6), 1))
print(to_fahrenheit(-40))
```

Output:

```text
37.0
-40.0
```

The last two lines of `temperature.py` make the difference. Python sets the special variable `__name__` to `"__main__"` in the file you run, and to the module’s name (`"temperature"`) when it is imported. The **main guard** `if __name__ == "__main__":` therefore means “only when run as a program”. Put it at the bottom of every script, so the file can be both a program and a reusable, testable module.

## 12.4 Packages

A **package** is a folder of modules. It usually contains a file named `__init__.py`, which runs when the package is first imported and can be empty or hold a docstring. Here is a small package for a shop:

```text
shop/
    __init__.py
    pricing.py
    receipts.py
main.py
```

```python
# file: shop/__init__.py
"""Tools for a small shop."""
```

```python
# file: shop/pricing.py
VAT_RATE = 0.20


def with_vat(net: float) -> float:
    """Return the price including VAT, rounded to the nearest cent."""
    return round(net * (1 + VAT_RATE), 2)
```

```python
# file: shop/receipts.py
from .pricing import with_vat     # the dot means "from this package"


def receipt_line(name: str, net: float) -> str:
    return f"{name:<12}{with_vat(net):>8.2f}"
```

And `main.py`, next to the `shop` folder, uses it:

```python
from shop import pricing
from shop.receipts import receipt_line

print(receipt_line("Notebook", 2.50))
print(receipt_line("Desk lamp", 24.99))
print(pricing.VAT_RATE)
```

Output:

```text
Notebook        3.00
Desk lamp      29.99
0.2
```

Python finds `shop` because it is in the same folder as the script being run. The list of places Python searches for modules is `sys.path`, and it starts with the folder of the script you ran.

That search order causes a classic beginner puzzle. If you save your own file as `random.py` or `json.py`, then `import random` anywhere in that folder imports **your** file instead of the standard library, and you get baffling errors such as `AttributeError: module 'random' has no attribute 'randint'`. Never name your files after standard library modules.

## 12.5 Third-party packages and pip

The [Python Package Index](https://pypi.org/) (PyPI) hosts hundreds of thousands of packages written by the community: `requests` for the web, `numpy` and `pandas` for data, `pytest` for testing, `pygame` for games. You install them with **pip**, Python’s package installer. Always run it as `python -m pip`, which guarantees it installs into the Python you are actually using.

```console
# not run: installs from the internet
$ python -m pip install requests
$ python -m pip list
```

Installing a package runs code written by strangers on your computer, so treat it with care. Copy package names from the official project page rather than typing them from memory, because attackers publish look-alike names (“typosquatting”) hoping for a slip. Prefer well-known, actively maintained packages, and do not install a package just because a web page, an email or an AI assistant tells you to.

## 12.6 Virtual environments

Different projects need different packages, sometimes different versions of the same package. A **virtual environment** is a private folder of packages for one project, so projects cannot break each other. The standard library’s `venv` module creates one. This is the routine for every new project:

```console
# not run: creates and activates an environment
$ python -m venv .venv
$ source .venv/bin/activate            # macOS and Linux
$ .venv\Scripts\activate               # Windows
(.venv) $ python -m pip install pytest
(.venv) $ python -m pip freeze > requirements.txt
```

While the environment is active, the terminal prompt shows its name, and `python` and `pip` refer to the environment’s copies. `pip freeze` writes the exact installed versions to `requirements.txt`, so someone else can recreate the same setup with `python -m pip install -r requirements.txt`. Type `deactivate` to leave the environment. The [Python Packaging User Guide](https://packaging.python.org/) is the official reference, including how to publish your own packages. Tools such as uv and Poetry automate the same steps, and the *Git, the Command Line and Developer Tools* book in this series covers them.

## Common mistakes

- Naming a file after a standard module (`random.py`, `math.py`, `json.py`, `string.py`).
- Forgetting the main guard, so importing a module runs its whole program.
- Using `from module import *`, which hides where names come from and can overwrite your own names.
- Installing packages into the system Python instead of a virtual environment.
- Running `pip install` and `python` from different Python installations. `python -m pip` avoids this.
- Using `random` for anything security-related. Use `secrets`.

## Summary

- `import module` and `from module import name` bring in code from other files.
- The standard library covers maths, randomness, dates, data formats, files, text, databases and testing.
- Every `.py` file is a module; the `if __name__ == "__main__":` guard makes it both a script and a library.
- A package is a folder of modules with an `__init__.py`.
- Install third-party packages with `python -m pip`, inside a virtual environment, and record them in `requirements.txt`.

## Exercises

12.1 Use `random` to simulate rolling two six-sided dice 10,000 times, and print how often each total from 2 to 12 came up. Which total is most common, and why?

12.2 Move the `is_palindrome` and `password_problems` functions from Chapter 8 into a module `textcheck.py` with a main guard that demonstrates them. Import and use them from a second file.

12.3 Use `datetime` to write `days_until(month, day)` that returns how many days remain until the next occurrence of a date, such as a birthday, from today.

12.4 Use `collections.Counter` and `pathlib` to print the five most common file extensions in a folder.

12.5 Create a virtual environment, install `pytest` into it, write the `requirements.txt` file, then delete the environment and recreate it from the file.
