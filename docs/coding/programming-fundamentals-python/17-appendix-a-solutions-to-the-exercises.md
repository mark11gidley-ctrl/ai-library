# Appendix A: Solutions to the exercises


These are model answers, not the only correct ones. If your solution is different, it may be just as good: check it against the same edge cases. Every code solution here was run, and most end with `assert` statements that check the answer, so a solution that runs silently has passed its own checks. Solutions that need keyboard input are written with a fixed value instead, with a comment showing where `input` would go.

## Chapter 1

**1.1** Input: a temperature in degrees Celsius. Processing: multiply by 9/5 and add 32. Output: the temperature in degrees Fahrenheit.

**1.2** (1) If the list is empty, there is no smallest number; stop and say so. (2) Remember the first number as the smallest so far. (3) For each remaining number, if it is smaller than the smallest so far, remember it instead. (4) When no numbers are left, the remembered number is the smallest.

**1.3**

| Step | item | item > best? | best |
| --- | --- | --- | --- |
| start | none | none | 4 |
| 1 | 4 | no | 4 |
| 2 | 1 | no | 4 |
| 3 | 8 | yes | 8 |
| 4 | 8 | no | 8 |
| end | none | none | 8 (returned) |

Equal values never replace `best`, because `>` is strict. That does not change the answer here, but it matters when you need the position of the first largest item.

**1.4** (1) Open the file and read it line by line. (2) Convert each non-blank line to a number. (3) Add the numbers and divide by how many there are for the average. (4) Find the highest. (5) Count the scores of 50 or more. (6) Print the three results. Edge cases to decide: an empty file, blank lines, and lines that are not numbers. Section 9.4 solves this problem in code.

**1.5**

```text
function is_leap(year):
    if year divisible by 400: return true
    if year divisible by 100: return false
    if year divisible by 4: return true
    return false
```

Checking: 1900 is divisible by 100 but not 400, so false. 2000 is divisible by 400, so true. 2024 is divisible by 4 and not by 100, so true. 2026 is not divisible by 4, so false. Testing the most specific rule first keeps the logic simple.

## Chapter 2

**2.1** `366 * 24 * 60` gives 527040 minutes.

**2.2**

```python
print("Ada Lovelace")
print("=" * 30)
print("I am learning to program so I can build my own tools.")
```

**2.3**

```python
minutes = 135          # in a real program: minutes = int(input("Minutes: "))
hours = minutes // 60
leftover = minutes % 60
print(hours, "hours and", leftover, "minutes")
```

Output:

```text
2 hours and 15 minutes
```

**2.4** `2.5 2 2 -3`. Floor division rounds toward minus infinity, so −10 // 4 is −3, not −2.

**2.5** A `TypeError`: you cannot add a string and an int. Fixes: `print("I am " + str(30) + " years old")`, or, more simply, `print("I am", 30, "years old")`.

## Chapter 3

**3.1**

```python
for value in [7 / 7, 7 // 7, "7" * 2, 7 > 7, bool("False")]:
    print(repr(value), type(value).__name__)
```

Output:

```text
1.0 float
1 int
'77' str
False bool
True bool
```

`bool("False")` is `True` because any non-empty string is truthy, whatever it says.

**3.2**

```python
length = 4.2
width = 3.5
print(f"Area: {length * width:.1f} square metres")
print(f"Perimeter: {2 * (length + width):.1f} metres")
```

Output:

```text
Area: 14.7 square metres
Perimeter: 15.4 metres
```

**3.3** It prints `6 4`. `b = a` makes `b` refer to 3; `a = a * 2` moves `a` to 6 without affecting `b`; then `b` becomes 4.

**3.4**

```python
from decimal import Decimal

cents = 35 * 3
print(f"{cents // 100}.{cents % 100:02d}")
print(Decimal("0.35") * 3)
```

Output:

```text
1.05
1.05
```

**3.5** `hourly_rate = 1.5`, `hours_worked = 40`, `weekly_pay = hourly_rate * hours_worked`, `print(weekly_pay)`.

## Chapter 4

**4.1**

```python
for number in [5, -2, 0]:
    if number > 0:
        print(number, "is positive")
    elif number < 0:
        print(number, "is negative")
    else:
        print(number, "is zero")
```

**4.2**

```python
def ticket_price(age: int) -> int:
    if age < 12:
        return 6
    elif age >= 65:
        return 8
    else:
        return 11

for age, expected in [(0, 6), (11, 6), (12, 11), (64, 11), (65, 8), (90, 8)]:
    assert ticket_price(age) == expected, age
```

The test ages sit on each side of every boundary, which is where mistakes such as `<=` for `<` show up.

**4.3** `if a and b: print("both")`.

**4.4** `True` (it means `(not True) or True`), `False`, `False` (5 < 4 fails), `'default'`, and `0`. The last one never divides by zero, because `and` stops at the falsy `0` and returns it.

**4.5**

```python
def respond(command: str) -> str:
    match command.split():
        case ["help"]:
            return "Commands: help, take <item>, drop <item>"
        case ["take", item]:
            return f"You take the {item}."
        case ["drop", item]:
            return f"You drop the {item}."
        case _:
            return "I don't understand."

assert respond("take lamp") == "You take the lamp."
assert respond("drop key") == "You drop the key."
assert respond("dance") == "I don't understand."
assert respond("take") == "I don't understand."
```

## Chapter 5

**5.1**

```python
n = 2
while n <= 20:
    print(n, end=" ")
    n += 2
print()

for n in range(2, 21, 2):
    print(n, end=" ")
print()
```

Output:

```text
2 4 6 8 10 12 14 16 18 20
2 4 6 8 10 12 14 16 18 20
```

`end=" "` tells `print` to finish with a space instead of a new line.

**5.2**

```python
total = 0
for n in range(1, 101):
    total += n
print(total)
assert total == 100 * 101 // 2
```

Output:

```text
5050
```

**5.3**

```python
words = ["sky", "ocean", "tree", "mountain", "ant"]
longest = words[0]
for word in words[1:]:
    if len(word) > len(longest):
        longest = word
print(longest)
```

Output:

```text
mountain
```

**5.4**

```python
for row in range(1, 6):
    print("*" * row)
```

Output:

```text
*
**
***
****
*****
```

**5.5**

```python
import math

primes = []
for n in range(2, 50):
    for divisor in range(2, math.isqrt(n) + 1):
        if n % divisor == 0:
            break
    else:
        primes.append(n)
print(primes)
```

Output:

```text
[2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
```

`math.isqrt(n)` is the whole-number square root. If `n` has a divisor larger than its square root, it also has one smaller, so the smaller one is found first.

## Chapter 6

**6.1**

```python
def is_even(n: int) -> bool:
    return n % 2 == 0

assert is_even(0)
assert not is_even(7)
assert is_even(-4)
```

**6.2**

```python
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from degrees Celsius to degrees Fahrenheit."""
    return celsius * 9 / 5 + 32

assert celsius_to_fahrenheit(0) == 32
assert celsius_to_fahrenheit(100) == 212
assert celsius_to_fahrenheit(-40) == -40
```

**6.3**

```python
def count_vowels(text: str) -> int:
    """Return how many of the letters a, e, i, o, u (either case) text contains."""
    return sum(1 for ch in text.lower() if ch in "aeiou")

assert count_vowels("Education") == 5
assert count_vowels("rhythm") == 0
assert count_vowels("") == 0
```

**6.4**

```python
def clamp(value: float, low: float, high: float) -> float:
    if value < low:
        return low
    if value > high:
        return high
    return value

assert clamp(5, 0, 10) == 5
assert clamp(-3, 0, 10) == 0
assert clamp(99, 0, 10) == 10
assert clamp(10, 0, 10) == 10
```

The same thing in one line is `max(low, min(value, high))`.

**6.5**

```python
def sum_digits(n: int) -> int:
    """Return the sum of the decimal digits of a non-negative integer."""
    if n < 10:
        return n
    return n % 10 + sum_digits(n // 10)

assert sum_digits(9045) == 18
assert sum_digits(0) == 0
assert sum_digits(7) == 7
```

## Chapter 7

**7.1**

```python
temps = [12, 15, 9, 20, 18]
average = sum(temps) / len(temps)
print(max(temps), min(temps), average)
print([t for t in temps if t > average])
```

Output:

```text
20 9 14.8
[15, 20, 18]
```

**7.2**

```python
def remove_duplicates(items: list) -> list:
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result

assert remove_duplicates([3, 1, 3, 2, 1]) == [3, 1, 2]
assert remove_duplicates([]) == []
```

The set makes each “have I seen it?” check fast; the list keeps the order.

**7.3**

```python
counts = {}
for letter in "mississippi":
    counts[letter] = counts.get(letter, 0) + 1
for letter in sorted(counts):
    print(letter, counts[letter])
```

Output:

```text
i 4
m 1
p 2
s 4
```

**7.4**

```python
products = [
    {"name": "Lamp", "price": 24.99},
    {"name": "Pen", "price": 1.25},
    {"name": "Desk", "price": 149.00},
    {"name": "Mug", "price": 6.50},
]
for product in sorted(products, key=lambda p: p["price"]):
    print(product["name"])
```

Output:

```text
Pen
Mug
Lamp
Desk
```

**7.5**

```python
mine = {"Dune", "Alien", "Up", "Heat"}
yours = {"Up", "Heat", "Jaws"}
print(sorted(mine & yours), sorted(mine - yours), len(mine | yours))
```

Output:

```text
['Heat', 'Up'] ['Alien', 'Dune'] 5
```

## Chapter 8

**8.1**

```python
def initials(full_name: str) -> str:
    return "".join(word[0].upper() for word in full_name.split())

assert initials("ada king lovelace") == "AKL"
assert initials("  grace   hopper ") == "GH"
```

**8.2**

```python
def word_count(text: str) -> int:
    return len(text.split())

assert word_count("one  two\nthree\tfour") == 4
assert word_count("   ") == 0
```

**8.3**

```python
for row in range(1, 10):
    print("".join(f"{row * col:4}" for col in range(1, 10)))
```

Output:

```text
   1   2   3   4   5   6   7   8   9
   2   4   6   8  10  12  14  16  18
   3   6   9  12  15  18  21  24  27
   4   8  12  16  20  24  28  32  36
   5  10  15  20  25  30  35  40  45
   6  12  18  24  30  36  42  48  54
   7  14  21  28  35  42  49  56  63
   8  16  24  32  40  48  56  64  72
   9  18  27  36  45  54  63  72  81
```

**8.4**

```python
import string

def censor(text: str, banned: list[str]) -> str:
    banned_lower = {word.lower() for word in banned}
    result = []
    for word in text.split(" "):
        core = word.strip(string.punctuation)
        if core.lower() in banned_lower:
            word = word.replace(core, "*" * len(core))
        result.append(word)
    return " ".join(result)

assert censor("Darn it, DARN!", ["darn"]) == "**** it, ****!"
assert censor("nothing to hide", ["darn"]) == "nothing to hide"
```

Stripping punctuation before comparing, and putting it back afterwards, keeps “DARN!” from slipping through. Splitting on a single space (rather than any whitespace) preserves the original spacing.

**8.5**

```python
def caesar(text: str, shift: int) -> str:
    result = []
    for ch in text:
        if ch.isascii() and ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            result.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            result.append(ch)
    return "".join(result)

assert caesar("Hello, World!", 3) == "Khoor, Zruog!"
assert caesar("xyz", 3) == "abc"
text = "Attack at dawn."
assert caesar(caesar(text, 3), -3) == text
```

The `% 26` does the wrapping, and it works for negative shifts too, because Python’s `%` always returns a non-negative result for a positive divisor.

## Chapter 9

**9.1**

```python
from pathlib import Path

def wc(path: Path) -> tuple[int, int, int]:
    text = path.read_text(encoding="utf-8")
    return len(text.splitlines()), len(text.split()), len(text)

sample = Path("wc_sample.txt")
sample.write_text("one two\nthree\n", encoding="utf-8")
assert wc(sample) == (2, 3, 14)
```

**9.2**

```python
from pathlib import Path

def save_list(path: Path, items: list[str]) -> None:
    path.write_text("".join(item + "\n" for item in items), encoding="utf-8")

def load_list(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()

path = Path("items.txt")
items = ["apples", "bread", "cheese"]
save_list(path, items)
assert load_list(path) == items
```

This format cannot store an item that itself contains a newline. If that matters, use JSON.

**9.3**

```python
import csv
from pathlib import Path

Path("expenses.csv").write_text(
    "date,category,amount\n"
    "2026-12-01,food,12.50\n2026-12-02,travel,30.00\n2026-12-03,food,8.25\n"
    "2026-12-05,books,15.99\n2026-12-07,travel,4.50\n",
    encoding="utf-8",
)

totals = {}
with open("expenses.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        totals[row["category"]] = totals.get(row["category"], 0) + float(row["amount"])

for category, total in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
    print(f"{category:<8}{total:>8.2f}")
```

Output:

```text
travel     34.50
food       20.75
books      15.99
```

**9.4**

```python
import json
from pathlib import Path

def add_score(path: Path, score: int, keep: int = 5) -> list[int]:
    scores = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    scores = sorted(scores + [score], reverse=True)[:keep]
    path.write_text(json.dumps(scores), encoding="utf-8")
    return scores

path = Path("high_scores.json")
for score in [50, 90, 70, 10, 80, 60]:
    add_score(path, score)
assert add_score(path, 75) == [90, 80, 75, 70, 60]
```

**9.5**

```python
from pathlib import Path

for path in sorted(Path(".").rglob("*.py")):
    print(f"{path.stat().st_size:>8} {path}")
```

The output depends on your folder. `rglob` searches subfolders recursively; `glob` does not.

## Chapter 10

**10.1**

```python
def parse_price(text: str) -> float:
    try:
        price = float(text)
    except ValueError:
        raise ValueError(f"not a price: {text!r}") from None
    if price < 0:
        raise ValueError(f"price cannot be negative: {text!r}")
    return price

assert parse_price("4.99") == 4.99
assert parse_price("  12 ") == 12.0
for bad in ["abc", "-1", ""]:
    try:
        parse_price(bad)
    except ValueError as error:
        print(error)
```

Output:

```text
not a price: 'abc'
price cannot be negative: '-1'
not a price: ''
```

`float` already ignores surrounding spaces. `!r` inside an f-string shows the value with `repr`, so an empty string is visible as `''`. `from None` hides the original, less helpful error from the traceback.

**10.2**

```python
from pathlib import Path

Path("numbers.txt").write_text("10\n2.5\nseven\n\n-3\n", encoding="utf-8")

total = 0.0
with open("numbers.txt", encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):
        line = line.strip()
        if not line:
            continue
        try:
            total += float(line)
        except ValueError:
            print(f"line {number}: {line!r} is not a number")
print(f"Total: {total}")
```

Output:

```text
line 3: 'seven' is not a number
Total: 9.5
```

**10.3** Passing the input function in as a parameter makes the function testable without a keyboard, which is the design idea of Section 13.6:

```python
def ask_number(prompt: str, low: int, high: int, attempts: int = 3, ask=input) -> int:
    for _ in range(attempts):
        text = ask(prompt)
        try:
            number = int(text)
        except ValueError:
            print(f"'{text}' is not a whole number.")
            continue
        if low <= number <= high:
            return number
        print(f"Please enter a number from {low} to {high}.")
    raise ValueError(f"no valid number after {attempts} attempts")

answers = iter(["x", "200", "5"])
assert ask_number("? ", 1, 10, ask=lambda prompt: next(answers)) == 5

answers = iter(["x", "y", "z"])
try:
    ask_number("? ", 1, 10, ask=lambda prompt: next(answers))
except ValueError as error:
    print(error)
```

Output:

```text
'x' is not a whole number.
Please enter a number from 1 to 10.
'x' is not a whole number.
'y' is not a whole number.
'z' is not a whole number.
no valid number after 3 attempts
```

**10.4**

```python
def get_item_check(items: list, index: int):
    if -len(items) <= index < len(items):
        return items[index]
    return None

def get_item_try(items: list, index: int):
    try:
        return items[index]
    except IndexError:
        return None

for get_item in (get_item_check, get_item_try):
    assert get_item([1, 2, 3], 1) == 2
    assert get_item([1, 2, 3], -1) == 3
    assert get_item([1, 2, 3], 5) is None
    assert get_item([], 0) is None
```

Most people find the `try` version clearer: the check version has to reproduce Python’s own rules for negative indexes, and it is easy to get them wrong.

**10.5**

```python
class InvalidMoveError(Exception):
    """Raised when a move is not allowed on the board."""

def make_move(board: list[list[str]], row: int, col: int, mark: str = "X") -> None:
    if not (0 <= row < 3 and 0 <= col < 3):
        raise InvalidMoveError(f"square ({row}, {col}) is off the board")
    if board[row][col] != " ":
        raise InvalidMoveError(f"square ({row}, {col}) is already taken by {board[row][col]}")
    board[row][col] = mark

board = [[" "] * 3 for _ in range(3)]
make_move(board, 1, 1)
for row, col in [(1, 1), (3, 0)]:
    try:
        make_move(board, row, col, "O")
    except InvalidMoveError as error:
        print(error)
```

Output:

```text
square (1, 1) is already taken by X
square (3, 0) is off the board
```

## Chapter 11

**11.1**

```python
class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner
        self.balance = balance

    def __repr__(self) -> str:
        return f"BankAccount({self.owner!r}, {self.balance!r})"

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount

    def transfer(self, other: "BankAccount", amount: float) -> None:
        self.withdraw(amount)      # fails before any money moves if funds are short
        other.deposit(amount)


ada, grace = BankAccount("Ada", 100), BankAccount("Grace", 10)
ada.transfer(grace, 40)
print(ada, grace)
try:
    grace.transfer(ada, 500)
except ValueError as error:
    print(error, ada, grace)
```

Output:

```text
BankAccount('Ada', 60) BankAccount('Grace', 50)
insufficient funds BankAccount('Ada', 60) BankAccount('Grace', 50)
```

The order inside `transfer` matters: withdrawing first means a failed transfer leaves both balances untouched.

**11.2**

```python
from dataclasses import dataclass


@dataclass
class Rectangle:
    width: float
    height: float

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

    def is_square(self) -> bool:
        return self.width == self.height


assert Rectangle(3, 4).area() == 12
assert Rectangle(3, 4).perimeter() == 14
assert Rectangle(5, 5).is_square() and not Rectangle(3, 4).is_square()
```

**11.3**

```python
class Stack:
    def __init__(self):
        self._items = []

    def push(self, item) -> None:
        self._items.append(item)

    def pop(self):
        if not self._items:
            raise IndexError("pop from an empty stack")
        return self._items.pop()

    def peek(self):
        if not self._items:
            raise IndexError("peek at an empty stack")
        return self._items[-1]

    def is_empty(self) -> bool:
        return not self._items

    def __len__(self) -> int:
        return len(self._items)


stack = Stack()
stack.push(1)
stack.push(2)
assert len(stack) == 2 and stack.peek() == 2
assert stack.pop() == 2 and stack.pop() == 1
assert stack.is_empty()
```

The *Data Structures and Algorithms* book uses stacks for undo histories, bracket matching and depth-first search.

**11.4** Add this class after `Circle` in the Section 11.7 listing:

```python
# not run here: add to the shapes listing in Section 11.7, where it was tested
class Triangle(Shape):
    def __init__(self, base: float, height: float):
        super().__init__("triangle")
        self.base = base
        self.height = height

    def area(self) -> float:
        return self.base * self.height / 2
```

With it, `Triangle(6, 5).describe()` returns `"triangle with area 15.00"`, and the loop needs no changes. That is the payoff of polymorphism.

**11.5**

```python
from dataclasses import dataclass, field


@dataclass
class Book:
    title: str
    author: str
    available: bool = True


@dataclass
class Library:
    books: list[Book] = field(default_factory=list)

    def add(self, book: Book) -> None:
        self.books.append(book)

    def _find(self, title: str) -> Book:
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        raise KeyError(f"no book called {title!r}")

    def lend(self, title: str) -> None:
        book = self._find(title)
        if not book.available:
            raise ValueError(f"{book.title!r} is already on loan")
        book.available = False

    def give_back(self, title: str) -> None:
        self._find(title).available = True

    def available_titles(self) -> list[str]:
        return sorted(book.title for book in self.books if book.available)


library = Library()
library.add(Book("Dune", "Frank Herbert"))
library.add(Book("Emma", "Jane Austen"))
library.lend("dune")
print(library.available_titles())
library.give_back("Dune")
print(library.available_titles())
```

Output:

```text
['Emma']
['Dune', 'Emma']
```

The method is called `give_back` because `return` is a Python keyword and cannot be used as a name.

## Chapter 12

**12.1**

```python
import random
from collections import Counter

rng = random.Random(2026)
totals = Counter(rng.randint(1, 6) + rng.randint(1, 6) for _ in range(10_000))
for total in range(2, 13):
    print(f"{total:>2} {totals[total]:>5}")
```

Output:

```text
 2   274
 3   591
 4   841
 5  1214
 6  1354
 7  1642
 8  1354
 9  1090
10   801
11   533
12   306
```

Seven is most common because more combinations of two dice make 7 (1+6, 2+5, 3+4, 4+3, 5+2, 6+1) than any other total: 6 of the 36 equally likely combinations, about 16.7 percent. `random.Random(2026)` creates a separate random generator with its own seed, which keeps the example repeatable without affecting other code that uses `random`.

**12.2** Create `textcheck.py` containing `import string` (if needed), the two functions, and a `main` function that prints a few examples, ending with the main guard. Then, in another file in the same folder:

```python
# file: textcheck.py
"""Text checks from Chapter 8."""


def is_palindrome(text: str) -> bool:
    letters = [ch.lower() for ch in text if ch.isalnum()]
    return letters == letters[::-1]


def main() -> None:
    for example in ["Racecar", "Python"]:
        print(example, is_palindrome(example))


if __name__ == "__main__":
    main()
```

```python
from textcheck import is_palindrome

assert is_palindrome("Never odd or even")
```

The import prints nothing, because `main` runs only when `textcheck.py` is run directly. (`password_problems` goes in the same file in the same way.)

**12.3**

```python
from datetime import date


def days_until(month: int, day: int, today: date | None = None) -> int:
    """Return the days from today to the next occurrence of month/day."""
    today = today or date.today()
    target = date(today.year, month, day)
    if target < today:
        target = date(today.year + 1, month, day)
    return (target - today).days


assert days_until(12, 25, date(2026, 12, 21)) == 4
assert days_until(1, 1, date(2026, 12, 21)) == 11
assert days_until(12, 21, date(2026, 12, 21)) == 0
```

Accepting `today` as an optional argument makes the function testable (Section 13.6). One edge case remains for you: a birthday on 29 February has no date in most years, so `date(year, 2, 29)` raises `ValueError`.

**12.4**

```python
from collections import Counter
from pathlib import Path

extensions = Counter(path.suffix or "(none)" for path in Path(".").iterdir() if path.is_file())
for extension, count in extensions.most_common(5):
    print(extension, count)
```

The output depends on the folder you run it in.

**12.5** The commands are those of Section 12.6: `python -m venv .venv`, activate it, `python -m pip install pytest`, `python -m pip freeze > requirements.txt`. Deactivate, delete the `.venv` folder, create and activate a new environment, then `python -m pip install -r requirements.txt` and check with `python -m pip list`. Being able to rebuild an environment from a file is exactly why you never need to share or back up the `.venv` folder itself.

## Chapter 13

The four solutions share one folder. Each is a small module plus its test file.

**13.1**

```python
# file: palindrome.py
def is_palindrome(text: str) -> bool:
    letters = [ch.lower() for ch in text if ch.isalnum()]
    return letters == letters[::-1]
```

```python
# file: test_palindrome.py
import pytest

from palindrome import is_palindrome


@pytest.mark.parametrize("text", ["Racecar", "A man, a plan, a canal: Panama!", "x", "", "12321"])
def test_palindromes(text):
    assert is_palindrome(text)


@pytest.mark.parametrize("text", ["Python", "ab", "12 3"])
def test_not_palindromes(text):
    assert not is_palindrome(text)
```

**13.2**

```python
# file: bank.py
class InsufficientFundsError(Exception):
    pass


def withdraw(balance: float, amount: float) -> float:
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")
    if amount > balance:
        raise InsufficientFundsError(f"cannot withdraw {amount:.2f} from {balance:.2f}")
    return balance - amount
```

```python
# file: test_bank.py
import pytest

from bank import InsufficientFundsError, withdraw


def test_withdraw_reduces_balance():
    assert withdraw(100, 30) == 70


def test_withdraw_whole_balance():
    assert withdraw(100, 100) == 0


@pytest.mark.parametrize("amount", [0, -5])
def test_withdraw_rejects_non_positive_amounts(amount):
    with pytest.raises(ValueError, match="positive"):
        withdraw(100, amount)


def test_withdraw_rejects_overdraft():
    with pytest.raises(InsufficientFundsError):
        withdraw(100, 100.01)
```

**13.3**

```python
# file: grades.py
def grade(score: int) -> str:
    if not 0 <= score <= 100:
        raise ValueError(f"score must be from 0 to 100, got {score}")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"
```

```python
# file: test_grades.py
import pytest

from grades import grade


@pytest.mark.parametrize("score, letter", [
    (0, "F"), (59, "F"), (60, "D"), (69, "D"), (70, "C"),
    (79, "C"), (80, "B"), (89, "B"), (90, "A"), (100, "A"),
])
def test_grade_boundaries(score, letter):
    assert grade(score) == letter


@pytest.mark.parametrize("score", [-1, 101])
def test_grade_rejects_out_of_range(score):
    with pytest.raises(ValueError):
        grade(score)
```

**13.4** Written test first, one at a time: an empty text takes 1 minute; 200 words take 1 minute; 201 words take 2; a custom speed works. The code that passes them:

```python
# file: reading.py
import math


def reading_time(text: str, words_per_minute: int = 200) -> int:
    """Return whole minutes needed to read text, rounded up, at least 1."""
    return max(1, math.ceil(len(text.split()) / words_per_minute))
```

```python
# file: test_reading.py
from reading import reading_time


def test_empty_text_takes_one_minute():
    assert reading_time("") == 1


def test_exactly_one_minute():
    assert reading_time("word " * 200) == 1


def test_rounds_up():
    assert reading_time("word " * 201) == 2


def test_custom_speed():
    assert reading_time("word " * 300, words_per_minute=100) == 3
```

Run all four suites together:

```console
$ python -m pytest -q
```

Output (the timing will differ):

```text
.............................                                            [100%]
29 passed in 0.05s
```

**13.5** The pattern, using the bill splitter as an example: move the calculation into `split_bill(total, people, tip_percent)` returning a number (Section 6.3), test that function with pytest, and leave a `main()` that calls `input`, converts the strings, calls `split_bill` and prints the formatted result. `main` stays so thin that checking it by hand once is enough.

## Chapter 14

**14.1** Capital letters are not counted, so `"Education"` gives 4 instead of 5. Compare the lower-case letter:

```python
def count_vowels(word: str) -> int:
    count = 0
    for letter in word:
        if letter.lower() in "aeiou":
            count += 1
    return count

assert count_vowels("Education") == 5
assert count_vowels("EDUCATION") == 5
```

**14.2** It misses a match at position 0, because `range(1, len(items))` starts at 1. Use `enumerate`, which cannot get the start wrong:

```python
def positions(items: list, target) -> list[int]:
    return [i for i, item in enumerate(items) if item == target]

assert positions(["a", "b", "a"], "a") == [0, 2]
assert positions([], "a") == []
```

**14.3**

```python
import logging

log = logging.getLogger(__name__)


def ask_number(prompt: str, low: int, high: int) -> int:
    while True:
        text = input(prompt)
        try:
            number = int(text)
        except ValueError:
            log.info("rejected non-number %r", text)
            print(f"'{text}' is not a whole number. Try again.")
            continue
        if low <= number <= high:
            return number
        log.info("rejected out-of-range %d (allowed %d to %d)", number, low, high)
        print(f"Please enter a number from {low} to {high}.")
```

The INFO messages appear only if the program configures logging at INFO level or lower, for example with `logging.basicConfig(level=logging.INFO)` in `main`.

**14.4** Put `breakpoint()` as the first line inside `split_bill`, call `split_bill(84.00, 3, 15)`, and at the `(Pdb)` prompt type `p total, people, tip_percent` (shows `(84.0, 3, 15)`), then `n` to step a line, and `c` to continue to the end.

**14.5** One good checklist: (1) Find the smallest input that gives the wrong answer. (2) Work out the right answer by hand. (3) Print or inspect the intermediate values and find the first one that is wrong. (4) Check the usual suspects from Section 14.6 near that point. (5) Fix the cause. (6) Add a test with that input. (7) Run every test.

## Chapter 15

These solutions change the project files from Chapter 15. They were tested by applying them to those files and running the project’s tests.

**15.1** Give `words` a `min_length` parameter, and pass the option through from `main`:

```python
# not run here: replaces words() in wordfreq.py, where it was tested
def words(text: str, min_length: int = 1) -> list[str]:
    """Split text into lower-case words with surrounding punctuation removed,
    keeping only words with at least min_length letters."""
    cleaned = (word.strip(string.punctuation).lower() for word in text.split())
    return [word for word in cleaned if len(word) >= min_length]

# in main():
#     parser.add_argument("--min-length", type=int, default=1,
#                         help="ignore words shorter than this")
#     all_words = words(text, args.min_length)
```

Tests: `assert words("I am a big cat", min_length=3) == ["big", "cat"]` and `assert words("I am") == ["i", "am"]`. Because the default is 1 and empty words are always dropped, the existing tests still pass. Running `python wordfreq.py sample.txt -n 3 --min-length 6` reports “season” first, with 2 of the 10 words that are six letters or longer.

**15.2** The method, added to `TodoList`:

```python
# not run here: a method for the TodoList class in todo.py, where it was tested
    def delete(self, number: int) -> Task:
        """Remove task `number` (counting from 1) and return it."""
        if not 1 <= number <= len(self.tasks):
            raise IndexError(f"there is no task {number}")
        return self.tasks.pop(number - 1)
```

In the conversation loop add `elif action == "delete": print(f"Deleted: {todo.delete(int(rest)).title}")`. Tests: after adding a, b and c, `delete(2)` returns the task titled “b” and leaves `["1. [ ] a", "2. [ ] c"]`; `delete(0)`, `delete(4)` and `delete(-1)` raise `IndexError`.

**15.3** Tests first: a hint on “cat” returns “c”, shows `c _ _` and adds one miss; with `max_misses=1` a hint loses the game and a second hint raises `RuntimeError`; on “ab”, guessing “a” then taking a hint wins. Then the method:

```python
# not run here: a method for the WordGame class in wordgame.py, where it was tested
    def hint(self) -> str:
        """Reveal the first hidden letter, at the cost of one miss."""
        if self.is_over():
            raise RuntimeError("the game is already over")
        for ch in self.secret:
            if ch not in self.guessed:
                self.guessed.add(ch)
                self.misses.append("?")
                return ch
        raise RuntimeError("nothing left to reveal")
```

Recording the cost as a `"?"` in `misses` reuses the existing rules for losing, so `lost()` needs no change.

**15.4** There is no single answer. Check your design against Section 15.5: a written decomposition, a pure core with tests for typical, edge and error cases, validation at the boundary, and `input` and `print` only in `main`.
