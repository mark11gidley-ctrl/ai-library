# Chapter 8: Working with text


Most data that people see is text: names, messages, addresses, reports, file contents. This chapter covers strings in depth: indexing, the most useful string methods, splitting and joining, formatting output precisely, and how Python handles the world's alphabets with Unicode.

## 8.1 Strings are sequences

A string is a sequence of characters, so it supports the same indexing and slicing as a list (Section 7.1). Unlike a list, it is **immutable**: string methods never change a string; they return a new one.

```python
s = "Hello, World"

print(s[0], s[-1], s[7:])
print(len(s))
print("World" in s, "world" in s)

shouted = s.upper()
print(shouted)
print(s)              # the original is unchanged
```

Output:

```text
H d World
12
True False
HELLO, WORLD
Hello, World
```

Trying to change one character, as in `s[0] = "J"`, raises a `TypeError`. Build a new string instead: `"J" + s[1:]`.

## 8.2 Useful string methods

Python strings have dozens of methods. These are the ones you will use every week.

| Method | What it returns | Example | Result |
| --- | --- | --- | --- |
| `upper()`, `lower()` | the string in one case | `"Hi".lower()` | `"hi"` |
| `title()` | each word capitalised | `"ada lovelace".title()` | `"Ada Lovelace"` |
| `strip()` | whitespace removed from both ends | `"  hi \n".strip()` | `"hi"` |
| `replace(old, new)` | every `old` replaced | `"a-b-c".replace("-", "+")` | `"a+b+c"` |
| `find(sub)` | index of first `sub`, or `-1` | `"banana".find("n")` | `2` |
| `count(sub)` | how many times `sub` appears | `"banana".count("a")` | `3` |
| `startswith(x)`, `endswith(x)` | a boolean | `"report.pdf".endswith(".pdf")` | `True` |
| `isdigit()`, `isalpha()`, `isalnum()` | whether every character is a digit, letter, or either | `"2026".isdigit()` | `True` |
| `split(sep)` | a list of pieces | `"a,b".split(",")` | `["a", "b"]` |
| `sep.join(items)` | items joined with `sep` between | `"-".join(["a", "b"])` | `"a-b"` |

The full list is in the official documentation under [String Methods](https://docs.python.org/3/library/stdtypes.html#string-methods). When you need to do something with text, check there before writing a loop.

## 8.3 Splitting and joining

`split` and `join` are a matched pair. `split` breaks a string into a list; `join` glues a list of strings back together. With no argument, `split` splits on any run of whitespace and ignores leading and trailing spaces.

```python
line = "  Ada Lovelace, mathematician , 1815 "
fields = [field.strip() for field in line.split(",")]
print(fields)

words = "the quick brown fox".split()
print(words)
print("-".join(words))
print(" ".join(word.capitalize() for word in words))
```

Output:

```text
['Ada Lovelace', 'mathematician', '1815']
['the', 'quick', 'brown', 'fox']
the-quick-brown-fox
The Quick Brown Fox
```

`join` is a method of the separator, not of the list, which reads oddly at first: `", ".join(names)`. It only joins strings; to join numbers, convert them first: `", ".join(str(n) for n in numbers)`.

Building a long string by adding pieces in a loop with `+=` works but is slow for very large texts, because each addition makes a new string. Collect the pieces in a list and `join` them once at the end.

## 8.4 Quotes, escapes and multi-line strings

Python accepts single or double quotes; pick one style and use the other when the text contains a quote. A backslash starts an **escape sequence** for characters that are hard to type: `\n` is a new line, `\t` a tab, `\"` a double quote, `\\` a backslash. Triple quotes make a string that spans several lines. A **raw string**, `r"..."`, treats backslashes as ordinary characters, which helps with Windows paths and regular expressions.

```python
print("She said \"hi\" and left.")
print('It\'s fine. It\'s "fine".')
print("Line one\nLine two")
print("C:\\Users\\ada", r"C:\Users\ada")

poem = """Roses are red,
Violets are blue."""
print(poem)
print(len(poem.splitlines()), "lines")
```

Output:

```text
She said "hi" and left.
It's fine. It's "fine".
Line one
Line two
C:\Users\ada C:\Users\ada
Roses are red,
Violets are blue.
2 lines
```

## 8.5 Formatting output precisely

Section 3.9 introduced f-strings. After the value inside the braces you can add a colon and a **format specification** that controls width, alignment and number style. The specification language is documented in [Format Specification Mini-Language](https://docs.python.org/3/library/string.html#formatspec).

| Specification | Meaning | Example | Result |
| --- | --- | --- | --- |
| `.2f` | 2 decimal places | `f"{3.14159:.2f}"` | `3.14` |
| `,.2f` | thousands separators too | `f"{1234567.891:,.2f}"` | `1,234,567.89` |
| `.1%` | percentage | `f"{0.4567:.1%}"` | `45.7%` |
| `05d` | pad with zeros to width 5 | `f"{42:05d}"` | `00042` |
| `<10`, `>10`, `^10` | left, right, centre in width 10 | `f"{'hi':>5}"` | `    hi ` |
| `b`, `x` | binary, hexadecimal | `f"{255:x}"` | `ff` |

Widths and alignment let you print neat tables. This receipt lines up text on the left and numbers on the right:

```python
items = [("Coffee", 2, 3.50), ("Bagel", 1, 2.25), ("Orange juice", 3, 4.00)]

print(f"{'Item':<14}{'Qty':>4}{'Amount':>9}")
print("-" * 27)
total = 0
for name, qty, price in items:
    line_total = qty * price
    total += line_total
    print(f"{name:<14}{qty:>4}{line_total:>9.2f}")
print("-" * 27)
print(f"{'Total':<18}{total:>9.2f}")
```

Output:

```text
Item           Qty   Amount
---------------------------
Coffee           2     7.00
Bagel            1     2.25
Orange juice     3    12.00
---------------------------
Total                 21.25
```

Numbers line up on the decimal point because every amount is printed right-aligned with exactly two decimals in the same width. Text is left-aligned, because that is how people read it.

## 8.6 Worked example: palindromes

A **palindrome** reads the same backwards as forwards, ignoring case, spaces and punctuation: "Racecar", "A man, a plan, a canal: Panama!". The plan: keep only letters and digits, lower-case them, and compare the result with its reverse. The slice `[::-1]` reverses any sequence.

```python
def is_palindrome(text: str) -> bool:
    """Return True if text reads the same both ways, ignoring case and punctuation."""
    letters = [ch.lower() for ch in text if ch.isalnum()]
    return letters == letters[::-1]

print(is_palindrome("Racecar"))
print(is_palindrome("A man, a plan, a canal: Panama!"))
print(is_palindrome("Python"))
print(is_palindrome(""))
```

Output:

```text
True
True
False
True
```

The last line is an edge case worth deciding on deliberately. An empty string reads the same both ways, so `True` is defensible, but a program that checks user input might want to reject empty text before it gets here.

## 8.7 Worked example: checking a password

Validation functions often return a list of problems rather than a single yes or no, so the user learns everything to fix at once. The built-in `any` returns `True` if at least one item in a sequence is true.

```python
COMMON_PASSWORDS = {"password", "letmein", "qwerty123", "123456789012"}

def password_problems(password: str) -> list[str]:
    """Return a list of reasons the password is weak; empty if it is acceptable."""
    problems = []
    if len(password) < 12:
        problems.append("use at least 12 characters")
    if not any(ch.isdigit() for ch in password):
        problems.append("include a digit")
    if not any(ch.isupper() for ch in password):
        problems.append("include a capital letter")
    if password.lower() in COMMON_PASSWORDS:
        problems.append("avoid common passwords")
    return problems

print(password_problems("hello"))
print(password_problems("CorrectHorse42Battery"))
```

Output:

```text
['use at least 12 characters', 'include a digit', 'include a capital letter']
[]
```

Length matters far more than character variety for real password strength; current guidance such as the US NIST *Digital Identity Guidelines* (SP 800-63B-4, July 2025) favours long passphrases and checks against lists of known-breached passwords over complexity rules. The example shows the programming pattern, not a complete security policy.

## 8.8 Unicode and encodings

Python 3 strings are **Unicode**: they can hold characters from every writing system, plus symbols and emoji. Each character has a number, its **code point**. `ord` gives the number and `chr` turns a number back into a character.

When text is saved to a file or sent over a network it must be turned into **bytes** by an **encoding**. UTF-8 is the standard encoding of the web and of modern systems. In UTF-8, plain English letters take one byte each, but other characters take two to four.

```python
word = "café"
print(len(word), word.upper())
print(word.encode("utf-8"))       # 5 bytes for 4 characters
print(ord("A"), chr(97))
print("École".casefold() == "école".casefold())
```

Output:

```text
4 CAFÉ
b'caf\xc3\xa9'
65 a
True
```

The `b'...'` is a **bytes** value, and `\xc3\xa9` are the two bytes UTF-8 uses for é. For comparing text from people, `casefold()` is a stronger form of `lower()` that handles more languages correctly.

The practical rule: when you read or write a file, say `encoding="utf-8"`. Chapter 9 does this every time. Python 3.15 made UTF-8 the default on every platform ([PEP 686](https://peps.python.org/pep-0686/)), but older versions on Windows used a different default, and stating the encoding keeps your programs correct everywhere.

## Common mistakes

- Calling a method and ignoring the result: `name.strip()` alone does nothing useful; write `name = name.strip()`.
- Joining non-strings: `", ".join([1, 2])` raises `TypeError`. Convert with `str` first.
- Comparing user text without normalising case and whitespace.
- Forgetting that `find` returns `-1` when the text is absent; `-1` is a valid index, so test for it explicitly.
- Writing Windows paths with single backslashes in normal strings: `"C:\new"` contains a newline. Use a raw string or forward slashes.

## Summary

- Strings are immutable sequences; methods return new strings.
- `split` and `join` convert between text and lists.
- Escapes such as `\n` stand for special characters; raw strings switch escapes off.
- Format specifications control width, alignment, decimals, separators and percentages.
- Strings are Unicode; files and networks carry bytes; use UTF-8.

## Exercises

8.1 Write `initials(full_name)` that returns the initials of a name in capitals, so `"ada king lovelace"` gives `"AKL"`.

8.2 Write `word_count(text)` that returns the number of words in a string, treating any whitespace as a separator.

8.3 Print a multiplication table from 1 to 9 with every column right-aligned in a width of 4, using format specifications.

8.4 Write `censor(text, banned)` that replaces each word in the list `banned` with asterisks of the same length, ignoring case.

8.5 Write `caesar(text, shift)` that shifts each letter forward in the alphabet by `shift` places, wrapping from z to a and keeping case, and leaves other characters unchanged. Check that `caesar(caesar(t, 3), -3) == t`.
