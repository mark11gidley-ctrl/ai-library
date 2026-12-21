# Programming Fundamentals with Python

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches you to program. By the last chapter you will be able to take a small problem, design a solution, write it in Python, test it, find and fix its bugs, and ship it as a working program. It assumes no prior experience with code, only patience and a willingness to type things in and see what happens.

It is the first book in the Coding section of this library. The other four books build on it: *Data Structures and Algorithms* goes deeper into how to organise data and reason about speed, *Clean Code and Software Design* covers how to keep larger programs readable as they grow, *Git, the Command Line and Developer Tools* covers the tools professionals use every day, and *How Computers Work, with C* goes down to memory, the processor and the operating system. This book stays with the core skills those books take for granted.

### Who it is for

It is written for three kinds of reader:

1. **Complete beginners** who want a careful, honest path from zero to writing real programs.
2. **People who have copied code** from tutorials or AI assistants but cannot yet write, read or fix it on their own.
3. **Specialists in other fields** (science, finance, design, games, AI) who need programming as a working tool.

### Why Python

Python is a good first language for four reasons. Its syntax is short and close to plain English, so you spend your effort on ideas rather than punctuation. It runs on every major operating system for free. Its standard library covers files, dates, text, data formats and testing without extra installs. And it is used for real work in web services, data science, AI, automation, scientific computing and game tools, so nothing you learn here is a toy.

Almost everything in this book transfers to other languages. Variables, conditions, loops, functions, collections, errors, objects, modules, tests and debugging exist in JavaScript, C#, Java, Rust, Go and C in some form. Learn them well once and the next language is mostly new spelling.

### How the book is organised

The chapters build on each other, so read them in order the first time.

| Part | Chapters | What you learn |
| --- | --- | --- |
| Foundations | 1 to 3 | How programmers think, how to run Python, and how values, types and variables work |
| Control | 4 to 6 | Decisions, loops and functions: the three tools that give a program its shape |
| Data | 7 to 9 | Lists, tuples, dictionaries and sets, working with text, and reading and writing files |
| Robust programs | 10 to 12 | Errors and exceptions, classes and objects, and organising code into modules and packages |
| Professional habits | 13 to 14 | Automated testing and systematic debugging |
| Putting it together | 15 | Three complete projects, designed and built step by step |

Every chapter has the same parts: a short statement of what it teaches, explanations with worked examples, a list of common mistakes, a summary, and exercises. Solutions to every exercise are in Appendix A. A glossary is in Appendix B and the references are in Appendix C.

### How to use the code

Type the examples in yourself rather than copying them. Typing forces you to read each character, and the small mistakes you make while typing teach you to read error messages, which is half of programming.

Every code example was run before publication. On 2026-12-21 every code listing in this book was extracted from the finished text and checked automatically with Python 3.13.18 and pytest 9.1.1 on Linux, and all the checks passed. Where a listing is followed by a block marked **Output**, the printed output was compared character for character with what the program actually printed. Listings that are meant to fail, to show you an error, were checked to fail with the error the text names. Appendix D lists exactly what was run, including the few listings, such as installation commands, that were checked another way.

The code uses only the standard library, except for Chapter 13, which installs **pytest** (`python -m pip install pytest`). It works on Python 3.10 and later. Python 3.15, released on 9 October 2026, is the newest version as this book is written, and everything here runs on it unchanged.

### A note on AI coding assistants

In 2026 many people write code with the help of AI assistants. They are useful, and you will probably use them. They do not remove the need for this book. An assistant produces code quickly, but you still have to know what to ask for, read what it gives you, judge whether it is correct, test it and fix it when it is not. Those are exactly the skills taught here. A sensible rule while you learn: write each exercise yourself first, and only then compare your answer with an assistant’s or with Appendix A.

## Chapter 1: Thinking like a programmer

Programming is the skill of turning a vague goal into exact steps a computer can follow. The typing is the easy part. This chapter teaches the thinking: how to understand a problem, break it into pieces, describe a solution precisely, and check it before and after you write code.

### 1.1 What a program is

A **program** is a sequence of instructions that a computer carries out exactly as written. The computer does not guess what you meant, fill in missing steps or notice that an instruction is silly. That literalness is what makes computers reliable, and it is why programming feels hard at first: you must say everything.

Every program, from a calculator to a game engine, does three things:

1. **Input:** it gets data, from the keyboard, a file, a network, a sensor or another program.
2. **Processing:** it transforms that data by calculating, comparing, sorting, searching or combining.
3. **Output:** it produces a result, on the screen, in a file, as a sound, as a message to another program.

When you meet a new problem, name these three parts first. “Work out how much each person owes after dinner” becomes: input is the bill total, the tip percentage and the number of people; processing is adding the tip and dividing; output is the amount per person.

### 1.2 Algorithms

An **algorithm** is a precise, finite list of steps that solves a problem. A recipe is an algorithm for a cook. A program is an algorithm written in a language a computer can run.

A good algorithm has four properties:

- **Precise:** each step has exactly one meaning.
- **Finite:** it stops after a limited number of steps.
- **Correct:** it gives the right answer for every valid input, not just the ones you tried.
- **General:** it solves the whole class of problems, not one example. “Find the largest number in any list” is more useful than “find the largest of 3, 9 and 4”.

Here is an algorithm, in plain English, for finding the largest number in a list:

1. If the list is empty, there is no largest number; stop and say so.
2. Remember the first number as the largest so far.
3. For each remaining number, if it is bigger than the largest so far, remember it instead.
4. When there are no numbers left, the number you remember is the largest.

Notice step 1. Beginners forget the **edge cases**, the unusual inputs at the boundary of what is allowed: an empty list, a list of one item, negative numbers, two equal values. Most bugs live at the edges.

### 1.3 Decomposition

Large problems are solved by breaking them into smaller ones until each piece is easy. This is **decomposition**, and it is the most important habit in this book.

Say you want a program that reports the most common words in a novel. That sounds big. Break it down:

1. Read the text of the novel from a file.
2. Split the text into words.
3. Clean each word: lower case, strip punctuation.
4. Count how many times each word appears.
5. Sort the words by count.
6. Print the top ten.

Each step is small, and each will become a few lines of code or one function. You will build exactly this program in Chapter 15.

### 1.4 Pseudocode

**Pseudocode** is a halfway house between English and code. It uses the structure of a program (steps, conditions, repetition) without worrying about exact syntax. Writing pseudocode first lets you check the logic before the details distract you.

The largest-number algorithm in pseudocode:

```text
function largest(numbers):
    if numbers is empty:
        report "no numbers"
    best = first item of numbers
    for each item in the rest of numbers:
        if item > best:
            best = item
    return best
```

And the same thing in Python, which you will understand fully by Chapter 6:

```python
def largest(numbers):
    if not numbers:
        raise ValueError("largest() needs at least one number")
    best = numbers[0]
    for item in numbers[1:]:
        if item > best:
            best = item
    return best


print(largest([3, 9, 4]))
print(largest([-7, -2, -11]))
print(largest([5]))
```

Output:

```text
9
-2
5
```

The Python is barely longer than the pseudocode. That closeness is one reason Python is a good first language.

### 1.5 Tracing by hand

Before you trust an algorithm, **trace** it: play the computer and follow each step with a pencil, writing down every value as it changes. Here is a trace of `largest([3, 9, 4])`:

| Step | item | item > best? | best |
| --- | --- | --- | --- |
| start | none | none | 3 |
| 1 | 9 | yes | 9 |
| 2 | 4 | no | 9 |
| end | none | none | 9 (returned) |

Tracing feels slow. It is far faster than debugging a program you do not understand. Professional programmers still trace tricky code on paper or in their head every day.

### 1.6 The problem-solving loop

The mathematician George Pólya described problem solving in four steps in *How to Solve It* (1945). They map directly onto programming:

1. **Understand the problem.** What are the inputs and outputs? What are the edge cases? Can you work an example by hand?
2. **Devise a plan.** Decompose it. Write pseudocode. Have you solved a similar problem before?
3. **Carry out the plan.** Write the code, one small piece at a time, running it after each piece.
4. **Look back.** Test it, including the edges. Is it correct? Is it clear? Could it be simpler?

The most common beginner mistake is to skip step 1 and start typing. If you cannot work an example by hand, you are not ready to write the code.

### 1.7 Worked example: splitting a bill

Problem: three friends have dinner. The bill is 84.00 and they want to add a 15 percent tip and split the total evenly. How much does each person pay?

**Understand.** Inputs: bill (84.00), tip percent (15), people (3). Output: amount per person. Edge cases: zero people (impossible, refuse it), a tip of zero (allowed).

**Plan.** By hand: the tip is 84.00 × 0.15 = 12.60. The total is 96.60. Each pays 96.60 ÷ 3 = 32.20.

**Carry out.**

```python
bill = 84.00
tip_percent = 15
people = 3

tip = bill * tip_percent / 100
total = bill + tip
each = total / people

print("Tip:", round(tip, 2))
print("Total:", round(total, 2))
print("Each person pays:", round(each, 2))
```

Output:

```text
Tip: 12.6
Total: 96.6
Each person pays: 32.2
```

**Look back.** The answer matches the hand calculation. But the output shows 12.6 instead of 12.60, which looks odd for money, and nothing stops `people = 0`. You will fix both in later chapters: formatting in Chapter 8 and input checking in Chapter 10. Looking back is how you find the next improvement.

### 1.8 Reading code is a skill too

You will read far more code than you write: examples, library documentation, colleagues’ work and code from AI assistants. Read code the way you trace it, line by line, asking “what is the value of each name now?”. When you meet a line you do not understand, run a tiny experiment to find out. Python makes experiments cheap, as the next chapter shows.

### Common mistakes

- Starting to type before you can solve one example by hand.
- Testing only the “happy path” and forgetting empty, zero, negative and very large inputs.
- Writing the whole program before running any of it. Write a few lines, run them, then write a few more.
- Assuming the computer will understand what you meant rather than what you wrote.

### Summary

- A program takes input, processes it and produces output.
- An algorithm is a precise, finite, correct and general sequence of steps.
- Decompose big problems into small ones; write pseudocode; trace by hand.
- Follow Pólya’s loop: understand, plan, carry out, look back.

### Exercises

1.1 Write the input, processing and output for a program that converts a temperature from Celsius to Fahrenheit.

1.2 Write an algorithm in plain English that finds the **smallest** number in a list. Include the empty-list case.

1.3 Trace the `largest` function by hand for the list `[4, 4, 1, 8, 8]`. Make a table like the one in Section 1.5.

1.4 Decompose this problem into at least five steps: “Given a file of exam scores, one per line, print the average, the highest score and how many students passed (scored 50 or more).”

1.5 Write pseudocode for an algorithm that decides whether a year is a leap year. The rule: a year is a leap year if it is divisible by 4, except years divisible by 100, which are leap years only if they are also divisible by 400. Check your pseudocode against 1900, 2000, 2024 and 2026.

## Chapter 2: Setting up and your first programs

This chapter gets Python running on your computer and shows the two ways to use it: typing into the interactive interpreter, and writing programs in files. By the end you will have written programs that print text, do arithmetic and ask the user for input.

### 2.1 Installing Python

Get Python from the official site, [python.org/downloads](https://www.python.org/downloads/). Install the newest stable release; as this book was written that was Python 3.15.

- **Windows:** run the installer. On the first screen tick **Add python.exe to PATH**, then choose Install Now. Open a new terminal (search for “Terminal” or “Command Prompt”) and type `py --version`.
- **macOS:** run the installer package from python.org. Open the Terminal app and type `python3 --version`.
- **Linux:** Python 3 is usually installed already. Type `python3 --version`. Use your distribution’s package manager or python.org for a newer version.

If the command prints a version number such as `Python 3.15.3`, you are ready. In this book, commands are written as `python`. On macOS and Linux type `python3`, and on Windows type `py` if `python` does not work.

You also need a **code editor**, a program for editing plain text with help for programmers. Good free choices are Visual Studio Code with its Python extension, PyCharm Community Edition, and IDLE, the simple editor that comes with Python. Any of them is fine. Do not use a word processor such as Word: it adds invisible formatting that Python cannot read.

### 2.2 The interactive interpreter

Type `python` in a terminal with nothing after it and you get the **interactive interpreter**, also called the **REPL** (read, evaluate, print, loop). It shows a prompt, `>>>`, reads what you type, runs it, prints the result and waits for more.

```text
>>> 2 + 3
5
>>> 7 * 6
42
>>> "hello" + " " + "world"
'hello world'
>>> exit()
```

The REPL is your laboratory. Whenever you wonder “what does this do?”, try it there. Experiments cost seconds and teach you more than reading.

### 2.3 Your first program file

A program you want to keep goes in a file ending in `.py`. Create a file named `hello.py` containing one line:

```python
print("Hello, world!")
```

Output:

```text
Hello, world!
```

Run it from a terminal opened in the same folder:

```console
# not run: shown as an example of the command line
$ python hello.py
Hello, world!
```

`print` is a **function**: a named piece of code that does a job. You **call** a function by writing its name followed by parentheses. Whatever you put in the parentheses is an **argument**, the data the function works on. Here the argument is the **string** `"Hello, world!"`, a piece of text in quotation marks.

### 2.4 Statements, expressions and comments

A program is made of **statements**, instructions that do something. Python runs them one at a time, top to bottom.

An **expression** is a piece of code that produces a value, such as `2 + 3` or `"ab" * 3`. Expressions can appear inside statements.

A **comment** starts with `#` and runs to the end of the line. Python ignores comments. They are for people.

```python
# This program prints a few facts.
print("Seconds in a day:", 24 * 60 * 60)   # an expression inside a call
print("Seconds in a week:", 7 * 24 * 60 * 60)
print("A line of dashes:", "-" * 20)
```

Output:

```text
Seconds in a day: 86400
Seconds in a week: 604800
A line of dashes: --------------------
```

When you give `print` several arguments separated by commas, it prints them with one space between them.

Write comments that explain **why**, not **what**. `# add one` above `count = count + 1` tells the reader nothing. `# the list is numbered from 1 for users` tells them something the code cannot.

### 2.5 Arithmetic

Python is a capable calculator.

| Operator | Meaning | Example | Result |
| --- | --- | --- | --- |
| `+` | addition | `7 + 2` | `9` |
| `-` | subtraction | `7 - 2` | `5` |
| `*` | multiplication | `7 * 2` | `14` |
| `/` | division (always gives a decimal) | `7 / 2` | `3.5` |
| `//` | floor division (rounds down) | `7 // 2` | `3` |
| `%` | remainder (modulo) | `7 % 2` | `1` |
| `**` | power | `7 ** 2` | `49` |

Python follows the usual mathematical order: powers first, then multiplication and division, then addition and subtraction. Use parentheses whenever the order might surprise a reader.

```python
print(2 + 3 * 4)        # multiplication first
print((2 + 3) * 4)      # parentheses first
print(2 ** 10)
print(17 // 5, 17 % 5)  # 17 is 3 fives with 2 left over
print(-7 // 2)          # floor division rounds toward minus infinity
```

Output:

```text
14
20
1024
3 2
-4
```

The remainder operator `%` is more useful than it looks. `n % 2 == 0` tests whether `n` is even, and `minutes % 60` gives the minutes left over after whole hours.

### 2.6 Input from the user

The `input` function shows a prompt, waits for the user to type a line and press Enter, and returns what they typed as a string.

```python
name = input("What is your name? ")
print("Hello,", name)
print("Your name has", len(name), "letters.")
```

A sample run, where the user typed `Ada`:

```text
What is your name? Ada
Hello, Ada
Your name has 3 letters.
```

`input` always returns a **string**, even if the user types digits. To do arithmetic on what they typed, convert it with `int` (whole numbers) or `float` (decimals):

```python
celsius = float(input("Temperature in Celsius: "))
fahrenheit = celsius * 9 / 5 + 32
print(celsius, "C is", fahrenheit, "F")
```

A sample run:

```text
Temperature in Celsius: 21.5
21.5 C is 70.7 F
```

If the user types something that is not a number, `float` stops the program with an error. Chapter 10 shows how to handle that gracefully.

### 2.7 Reading an error message

You will see many error messages. They are not failures; they are the computer telling you exactly what went wrong. Here is a program with a mistake:

```python
print("Total:", 10 + "5")   # raises TypeError
```

Python stops and prints a **traceback**:

```text
Traceback (most recent call last):
  File "/home/ada/example.py", line 1, in <module>
    print("Total:", 10 + "5")   # raises TypeError
                    ~~~^~~~~
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

Read a traceback from the **bottom up**. The last line names the kind of error (`TypeError`) and explains it: you cannot add a whole number and a string. The lines above show where it happened: the file (with the folder on your own computer), the line number and the line itself, with markers under the exact operation. Here the fix is to make both sides numbers, `10 + 5`, or both strings, `"10" + "5"`, depending on what you meant.

Three errors you will meet in your first week:

- `SyntaxError`: the code is not valid Python, often a missing bracket, quote or colon. Python points near the problem; the real mistake is sometimes on the line before.
- `NameError`: you used a name Python does not know, usually a typo (`pritn`) or a variable used before it was created.
- `TypeError`: you used a value of the wrong type for an operation, as above.

### 2.8 Style from the start

Python has an official style guide, [PEP 8](https://peps.python.org/pep-0008/). You do not need to memorise it, but follow its main points from day one, because readable code is easier to fix:

- Indent with four spaces.
- Put spaces around operators: `total = price * quantity`, not `total=price*quantity`.
- Use lower-case names with underscores: `first_name`, not `FirstName` or `fn`.
- Keep lines under about 80 characters.

The *Clean Code and Software Design* book in this series goes much further. For now, aim for code a stranger could read aloud.

### Common mistakes

- Typing `python hello.py` inside the REPL instead of in the terminal. If you see `>>>`, type `exit()` first.
- Saving the file with a `.txt` extension, or with “smart quotes” from a word processor.
- Forgetting that `input` returns a string, then trying to add it to a number.
- Reading only the top line of a traceback. The useful message is at the bottom.

### Summary

- Install Python from python.org and use a real code editor.
- Use the REPL for experiments and `.py` files for programs.
- `print` shows values, `input` reads a line as a string, `int` and `float` convert strings to numbers.
- Read tracebacks from the bottom up.

### Exercises

2.1 Use the REPL to calculate how many minutes there are in a leap year.

2.2 Write a program that prints your name, then a line of 30 equals signs, then a short sentence about why you are learning to program.

2.3 Write a program that asks for a number of minutes and prints how many whole hours and leftover minutes that is. For 135 it should print `2 hours and 15 minutes`.

2.4 Predict the output of `print(10 / 4, 10 // 4, 10 % 4, -10 // 4)`, then check it in the REPL.

2.5 The following line has an error. Predict which kind before running it, then fix it: `print("I am " + 30 + " years old")`.

## Chapter 3: Values, types and variables

Every piece of data in a program is a **value**, and every value has a **type** that decides what you can do with it. Variables are the names you give values so you can use them later. This chapter covers Python’s basic types, how variables really work, and how to convert between types safely.

### 3.1 The basic types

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

### 3.2 Integers and floats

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

### 3.3 Variables are names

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

### 3.4 Shortcuts for assignment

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

### 3.5 Naming variables well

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

### 3.6 Converting between types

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

### 3.7 Booleans and truthiness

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

### 3.8 None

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

### 3.9 Putting values into text with f-strings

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

### 3.10 Dynamic typing and type hints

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

### Common mistakes

- Comparing floats with `==`. Use `math.isclose` or work in whole units.
- Using `=` (assignment) where you meant `==` (comparison). Python usually refuses this inside an `if`, with a `SyntaxError`.
- Forgetting to convert `input` results with `int` or `float`.
- Naming a variable `list`, `str`, `sum` or `max`, and then finding the built-in no longer works.
- Expecting `round(2.5)` to be 3.

### Summary

- Every value has a type; the type decides what operations mean.
- `int` is exact and unlimited; `float` is approximate. Use `decimal` or whole cents for money.
- A variable is a name attached to a value; `=` moves the name.
- `int`, `float`, `str` and `bool` convert between types.
- f-strings put values into text: `f"{value:.2f}"`.

### Exercises

3.1 Predict the type and value of each: `7 / 7`, `7 // 7`, `"7" * 2`, `7 > 7`, `bool("False")`. Check in the REPL.

3.2 Write a program that stores the length and width of a room in metres and prints its area and perimeter using f-strings, with one decimal place.

3.3 Without running it, work out what this prints, then check: `a = 3`, `b = a`, `a = a * 2`, `b += 1`, `print(a, b)`.

3.4 A shop sells pens at 0.35 each. Write a program that calculates the cost of 3 pens exactly, without float rounding errors, in two different ways.

3.5 Rename the variables in this program so a stranger could understand it: `a = 1.5`, `b = 40`, `c = a * b`, `print(c)`. It calculates weekly pay from an hourly rate and hours worked.

## Chapter 4: Decisions and boolean logic

Programs become useful when they behave differently in different situations. This chapter shows how a program makes decisions: comparing values, combining conditions with `and`, `or` and `not`, and choosing between paths with `if`, `elif`, `else` and `match`.

### 4.1 Comparisons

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

### 4.2 The if statement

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

### 4.3 else and elif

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

### 4.4 Combining conditions: and, or, not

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

### 4.5 Worked example: leap years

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

### 4.6 Nested and flat decisions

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

### 4.7 The conditional expression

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

### 4.8 The match statement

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

### Common mistakes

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

### Summary

- Comparisons give `True` or `False`; strings compare alphabetically with capitals first.
- `if`, `elif` and `else` choose one block; only the first true branch runs.
- Indentation defines blocks. Use four spaces.
- `and`, `or` and `not` combine conditions, and short-circuit.
- Prefer flat decision chains to deep nesting. Use `match` for structured choices.

### Exercises

4.1 Write a program that stores a number and prints whether it is positive, negative or zero.

4.2 A cinema charges 6 for children under 12, 8 for people aged 65 and over, and 11 for everyone else. Write the decision chain and test it with the ages 0, 11, 12, 64, 65 and 90.

4.3 Rewrite this without nesting: `if a: if b: print("both")`.

4.4 Predict the value of each expression, then check: `not True or True`, `not (True or True)`, `3 < 5 < 4`, `"" or "default"`, `0 and 1/0`.

4.5 Write a `match` statement that responds to the commands `"help"`, `"take <item>"` and `"drop <item>"`, with a fallback for anything else.

## Chapter 5: Loops and repetition

Computers are valuable because they repeat work tirelessly and exactly. A **loop** runs a block of code many times. This chapter covers Python’s two loops, `while` and `for`, the patterns programmers use them for, and how to control them with `break` and `continue`.

### 5.1 The while loop

A `while` loop repeats its block as long as a condition stays true. It checks the condition before every pass, including the first.

```python
n = 3
while n > 0:
    print(n)
    n -= 1
print("Lift off!")
```

Output:

```text
3
2
1
Lift off!
```

Each pass through the block is an **iteration**. Something inside the loop must eventually make the condition false. Here `n -= 1` does that. Forget it and you get an **infinite loop**, a program that never stops. If that happens, press Ctrl+C in the terminal to interrupt it.

Use `while` when you do not know in advance how many times to repeat: until the user guesses correctly, until a file runs out, until a value settles.

### 5.2 Worked example: a guessing game

The classic first game shows `while` at work. The loop runs forever (`while True`) and leaves with `break` when the guess is right.

```python
secret = 34
attempts = 0

while True:
    guess = int(input("Guess a number from 1 to 100: "))
    attempts += 1
    if guess < secret:
        print("Too low.")
    elif guess > secret:
        print("Too high.")
    else:
        print(f"Correct! You took {attempts} guesses.")
        break
```

A sample run:

```text
Guess a number from 1 to 100: 50
Too high.
Guess a number from 1 to 100: 25
Too low.
Guess a number from 1 to 100: 37
Too high.
Guess a number from 1 to 100: 31
Too low.
Guess a number from 1 to 100: 34
Correct! You took 5 guesses.
```

The player in this run used a smart strategy: always guess the middle of the range that is left. Each guess halves the possibilities, so any number from 1 to 100 takes at most 7 guesses. That strategy is called **binary search**, and the *Data Structures and Algorithms* book in this series studies it in depth. In Chapter 12 you will make the secret random.

### 5.3 The for loop

A `for` loop takes each item from a sequence in turn and runs the block once per item. It is Python’s most common loop.

```python
for fruit in ["apple", "banana", "cherry"]:
    print(f"I like {fruit}.")

for letter in "loop":
    print(letter.upper())
```

Output:

```text
I like apple.
I like banana.
I like cherry.
L
O
O
P
```

The name after `for` (`fruit`, `letter`) is the **loop variable**. Python assigns it the next item before each iteration. Choose a singular name for it and a plural name for the collection: `for invoice in invoices`.

### 5.4 Counting with range

To repeat something a set number of times, loop over `range`. It produces a sequence of integers on demand.

| Call | Numbers produced |
| --- | --- |
| `range(5)` | 0, 1, 2, 3, 4 |
| `range(2, 6)` | 2, 3, 4, 5 |
| `range(2, 10, 3)` | 2, 5, 8 |
| `range(5, 0, -1)` | 5, 4, 3, 2, 1 |

The stop value is **never included**. `range(5)` gives five numbers, starting at zero. That rule, start included and stop excluded, runs all through Python and makes lengths easy: `range(a, b)` always gives `b - a` numbers.

```python
print(list(range(5)))
print(list(range(2, 10, 3)))
print(list(range(5, 0, -1)))

for i in range(3):
    print("Hip hip hooray!")
```

Output:

```text
[0, 1, 2, 3, 4]
[2, 5, 8]
[5, 4, 3, 2, 1]
Hip hip hooray!
Hip hip hooray!
Hip hip hooray!
```

### 5.5 Loop patterns

Most loops you write follow one of a handful of patterns. Learn to recognise them and you will write loops faster and with fewer bugs.

**Accumulate:** start with an empty result and add to it each time. **Count:** start at zero and add one when an item qualifies. **Find the best:** remember the best so far, as in the `largest` function in Chapter 1.

```python
prices = [4.99, 12.50, 3.25, 8.26]

total = 0
over_five = 0
most_expensive = prices[0]

for price in prices:
    total += price                 # accumulate
    if price > 5:
        over_five += 1             # count
    if price > most_expensive:
        most_expensive = price     # find the best

print(f"Total: {total:.2f}")
print(f"Average: {total / len(prices):.2f}")
print(f"Items over 5: {over_five}")
print(f"Most expensive: {most_expensive:.2f}")
```

Output:

```text
Total: 29.00
Average: 7.25
Items over 5: 2
Most expensive: 12.50
```

Python has built-in functions for the commonest cases, and you should use them once you understand the loops behind them: `sum(prices)`, `max(prices)`, `min(prices)` and `len(prices)`.

### 5.6 enumerate and zip

When you need the position of each item as well as the item, use `enumerate`. When you need to walk two sequences side by side, use `zip`.

```python
names = ["Ada", "Grace", "Alan"]
scores = [91, 87, 78]

for position, name in enumerate(names, start=1):
    print(f"{position}. {name}")

for name, score in zip(names, scores):
    print(f"{name} scored {score}")
```

Output:

```text
1. Ada
2. Grace
3. Alan
Ada scored 91
Grace scored 87
Alan scored 78
```

Beginners often write `for i in range(len(names)):` and then `names[i]`. It works, but `enumerate` and `zip` say what you mean more clearly and avoid off-by-one mistakes.

### 5.7 break, continue and else

`break` leaves the loop immediately. `continue` skips the rest of this iteration and moves on to the next item.

```python
for n in [3, 8, -1, 5]:
    if n < 0:
        print("Negative number found, stopping.")
        break
    print(n)

for word in ["apple", "", "pear", "", "fig"]:
    if not word:
        continue          # skip empty strings
    print(word)
```

Output:

```text
3
8
Negative number found, stopping.
apple
pear
fig
```

A loop can have an `else` block, which runs only if the loop finished without hitting `break`. It is the natural way to write “search, and report if nothing was found”:

```python
n = 29
for divisor in range(2, n):
    if n % divisor == 0:
        print(f"{n} is not prime: it divides by {divisor}")
        break
else:
    print(f"{n} is prime")
```

Output:

```text
29 is prime
```

This prime test is correct but slow for big numbers: it tries every divisor up to `n`. You only need to try divisors up to the square root of `n`. Spotting that kind of saving is the heart of algorithm design.

### 5.8 Nested loops

A loop inside a loop runs the inner loop completely for every pass of the outer one. Grids, tables and pairs of items all need nested loops.

```python
for row in range(1, 5):
    line = ""
    for col in range(1, 5):
        line += f"{row * col:4}"    # each number in a 4-character column
    print(line)
```

Output:

```text
   1   2   3   4
   2   4   6   8
   3   6   9  12
   4   8  12  16
```

The inner body runs 4 × 4 = 16 times. Nested loops multiply: three loops of 1,000 each run the innermost line a billion times. When a program is unexpectedly slow, look for nested loops first.

### 5.9 Worked example: FizzBuzz

FizzBuzz is a famous small test of loops and conditions: print the numbers from 1 to 15, but print “Fizz” for multiples of 3, “Buzz” for multiples of 5, and “FizzBuzz” for multiples of both.

```python
for n in range(1, 16):
    if n % 15 == 0:
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
```

Output:

```text
1
2
Fizz
4
Buzz
Fizz
7
8
Fizz
Buzz
11
Fizz
13
14
FizzBuzz
```

The one trap is order. The test for 15 must come first, because 15 is also a multiple of 3 and would otherwise print “Fizz”. This is the narrow-before-broad rule from Section 4.3.

### Common mistakes

- **Off-by-one errors:** `range(1, 10)` stops at 9. To include 10, write `range(1, 11)`.
- **Infinite while loops:** the condition never becomes false because nothing in the body changes it.
- **Changing a list while looping over it:** removing items as you go skips items. Build a new list instead (Chapter 7).
- **Resetting an accumulator inside the loop:** `total = 0` must come before the loop, not inside it.
- **Wrong indentation:** a line meant to run once after the loop is indented into it, and runs every time.

### Summary

- `while` repeats while a condition holds; use it when the number of repeats is unknown.
- `for` visits each item of a sequence; `range` produces numbers, with the stop value excluded.
- Accumulate, count and find-the-best are the core loop patterns.
- `enumerate` gives positions, `zip` walks sequences together.
- `break` leaves a loop, `continue` skips to the next item, and a loop’s `else` runs when no `break` happened.

### Exercises

5.1 Print the even numbers from 2 to 20 inclusive, first with a `while` loop and then with `for` and `range`.

5.2 Write a program that adds up the numbers from 1 to 100 with a loop. Check your answer with the formula n(n + 1)/2.

5.3 Given `words = ["sky", "ocean", "tree", "mountain", "ant"]`, print the longest word without using `max`.

5.4 Print a right-angled triangle of stars five rows high: one star on the first row, two on the second, and so on.

5.5 Improve the prime test in Section 5.7 so it only tries divisors up to the square root of `n`. Use it to print every prime below 50.

## Chapter 6: Functions

A **function** is a named, reusable piece of code that takes inputs and produces a result. Functions are how you apply decomposition (Section 1.3) in code: each step of a solution becomes a function with a clear job. This chapter shows how to define functions, pass data in and out, document them, and design them well.

### 6.1 Defining and calling a function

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

### 6.2 Returning a value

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

### 6.3 Defaults, keywords and type hints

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

### 6.4 Scope: where names live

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

### 6.5 Designing a function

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

### 6.6 Functions are values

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

### 6.7 A function that calls itself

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

### 6.8 Flexible arguments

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

### Common mistakes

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

### Summary

- `def` creates a function; calling it runs the body with parameters bound to arguments.
- `return` sends a value back; no `return` means `None`.
- Use defaults, keyword arguments, type hints and docstrings to make functions clear.
- Variables inside a function are local; pass data in and return it out.
- Follow the design recipe: signature, purpose, examples, body, tests.
- Never use a mutable value such as `[]` as a default; use `None`.

### Exercises

6.1 Write `is_even(n)` that returns `True` or `False`. Test it with `assert` on 0, 7, −4.

6.2 Write `celsius_to_fahrenheit(c)` using the design recipe, with at least three examples turned into asserts.

6.3 Write `count_vowels(text)` that returns the number of vowels (a, e, i, o, u, either case) in a string.

6.4 Write `clamp(value, low, high)` that returns `low` if `value` is below it, `high` if above it, and `value` otherwise.

6.5 Write a recursive function `sum_digits(n)` that returns the sum of the digits of a non-negative integer, for example 9045 gives 18. Hint: `n % 10` is the last digit and `n // 10` removes it.

## Chapter 7: Collections

Real programs handle many values at once: a list of orders, a table of prices, the set of users online. Python’s four built-in **collections** (lists, tuples, dictionaries and sets) hold them. This chapter covers each one, when to choose it, and the aliasing behaviour that catches every beginner once.

### 7.1 Lists

A **list** is an ordered sequence of values in square brackets. Each item has a position, its **index**, counted from zero. Negative indexes count from the end.

```python
fruits = ["apple", "banana", "cherry", "date"]

print(fruits[0], fruits[-1])   # first and last
print(fruits[1:3])             # a slice: index 1 up to, not including, 3
print(fruits[:2])              # from the start
print(fruits[::2])             # every second item
print(len(fruits))
```

Output:

```text
apple date
['banana', 'cherry']
['apple', 'banana']
['apple', 'cherry']
4
```

A **slice** `[start:stop:step]` follows the same rule as `range`: start included, stop excluded. Asking for an index that does not exist, such as `fruits[10]`, raises an `IndexError`; a slice beyond the end just returns fewer items.

Lists are **mutable**: you can change them after creating them.

```python
shopping = ["milk", "eggs"]
shopping.append("bread")        # add to the end
shopping.insert(0, "coffee")    # add at a position
shopping.remove("eggs")         # remove the first matching value
last = shopping.pop()           # remove and return the last item
shopping[0] = "tea"             # replace an item

print(shopping)
print(last)
print("milk" in shopping, "eggs" in shopping)
```

Output:

```text
['tea', 'milk']
bread
True False
```

### 7.2 Sorting

`sorted(items)` returns a **new** sorted list and leaves the original alone. The method `items.sort()` sorts the list **in place** and returns `None`. Both accept `reverse=True` and a `key` function (Section 6.6).

```python
scores = [72, 95, 58, 88]

ranked = sorted(scores, reverse=True)
print(ranked)
print(scores)          # unchanged

scores.sort()
print(scores)          # now changed

result = scores.sort()
print(result)          # sort() returns None, a classic trap
```

Output:

```text
[95, 88, 72, 58]
[72, 95, 58, 88]
[58, 72, 88, 95]
None
```

### 7.3 Aliasing: two names, one list

Section 3.3 described variables as labels tied to values. With lists that picture really matters. Assigning a list to a second name does not copy it; both names now label the **same** list, and a change through either name shows through both.

```python
a = [1, 2, 3]
b = a              # b labels the same list as a
b.append(4)
print(a)

c = a.copy()       # c labels a new list with the same items
c.append(5)
print(a, c)
print(a is b, a is c)
```

Output:

```text
[1, 2, 3, 4]
[1, 2, 3, 4] [1, 2, 3, 4, 5]
True False
```

`is` asks “are these the same object?”; `==` asks “do they hold equal values?”. The same thing happens when you pass a list into a function: the function receives a label to your list, so if it changes the list, your list changes. Functions that change their arguments should say so in their docstring; many are clearer if they return a new list instead.

A famous version of this bug appears when building a grid:

```python
grid = [[0] * 3] * 3             # three labels to ONE inner list
grid[0][0] = 1
print(grid)

grid = [[0] * 3 for _ in range(3)]   # three separate inner lists
grid[0][0] = 1
print(grid)
```

Output:

```text
[[1, 0, 0], [1, 0, 0], [1, 0, 0]]
[[1, 0, 0], [0, 0, 0], [0, 0, 0]]
```

The second version uses a list comprehension, explained next.

### 7.4 List comprehensions

A **comprehension** builds a new list from an existing sequence in one readable line. It packs the accumulate pattern of Section 5.5 into `[expression for item in sequence if condition]`.

```python
numbers = [1, 2, 3, 4, 5, 6]

squares = [n * n for n in numbers]
evens = [n for n in numbers if n % 2 == 0]
names = ["  Ada ", "grace", " ALAN"]
clean = [name.strip().title() for name in names]

print(squares)
print(evens)
print(clean)
```

Output:

```text
[1, 4, 9, 16, 25, 36]
[2, 4, 6]
['Ada', 'Grace', 'Alan']
```

Read a comprehension from the `for` outward: “for each n in numbers, if n is even, keep n”. Use comprehensions for simple transformations and filters. When the logic needs more than one condition or a nested loop, a normal `for` loop is usually clearer.

### 7.5 Tuples

A **tuple** is like a list but **immutable**: once created, it cannot change. Tuples are written with parentheses, and you have already met them as multiple return values (Section 6.2).

```python
point = (3, 4)
x, y = point                     # unpacking
print(x, y)

rgb = (255, 128, 0)
print(f"Red is {rgb[0]}")
```

Output:

```text
3 4
Red is 255
```

Trying to change a tuple fails:

```python
point = (3, 4)
point[0] = 10   # raises TypeError
```

The message is `TypeError: 'tuple' object does not support item assignment`. Use a tuple for a fixed group of values whose positions mean something, such as coordinates, a date or an RGB colour. Use a list for a collection of similar items that may grow or shrink.

### 7.6 Dictionaries

A **dictionary** (`dict`) maps **keys** to **values**, like a real dictionary maps words to definitions. You look values up by key rather than by position, and lookups are fast no matter how large the dictionary grows.

```python
ages = {"Ada": 36, "Grace": 85}
ages["Alan"] = 41                     # add or replace

print(ages["Ada"])
print(ages.get("Linus"))              # missing key gives None
print(ages.get("Linus", "unknown"))   # or a default you choose
print(len(ages), "Grace" in ages)

for name, age in ages.items():
    print(f"{name} is {age}")

del ages["Grace"]
print(ages)
```

Output:

```text
36
None
unknown
3 True
Ada is 36
Grace is 85
Alan is 41
{'Ada': 36, 'Alan': 41}
```

Dictionaries remember the order in which keys were added. Keys must be immutable (strings, numbers and tuples are fine; lists are not), and each key appears only once. Looking up a missing key with square brackets raises a `KeyError`; use `get` when a key may be absent.

**The counting pattern.** Counting how often things occur is one of the commonest jobs in programming:

```python
text = "the cat and the hat and the bat"

counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1
print(counts)

from collections import Counter      # the standard library does it for you
print(Counter(text.split()).most_common(2))
```

Output:

```text
{'the': 3, 'cat': 1, 'and': 2, 'hat': 1, 'bat': 1}
[('the', 3), ('and', 2)]
```

### 7.7 Nested data

Collections can hold other collections. A list of dictionaries is the standard shape for a table of records, and it is exactly what you get when you read JSON or CSV files in Chapter 9.

```python
students = [
    {"name": "Ada", "score": 91, "clubs": ["chess", "robotics"]},
    {"name": "Grace", "score": 87, "clubs": ["debate"]},
    {"name": "Alan", "score": 78, "clubs": []},
]

best = max(students, key=lambda student: student["score"])
passed = [s["name"] for s in students if s["score"] >= 80]

print(best["name"])
print(passed)
print(students[0]["clubs"][1])
```

Output:

```text
Ada
['Ada', 'Grace']
robotics
```

Read `students[0]["clubs"][1]` left to right: the first student, their clubs, the second club.

### 7.8 Sets

A **set** is an unordered collection of unique values. Sets remove duplicates automatically, test membership very quickly, and support the operations of set mathematics.

```python
visitors = ["ana", "ben", "ana", "cara", "ben"]
unique = set(visitors)
print(len(unique), sorted(unique))

mine = {"python", "c", "rust"}
yours = {"python", "go"}
print(sorted(mine | yours))   # union: in either
print(sorted(mine & yours))   # intersection: in both
print(sorted(mine - yours))   # difference: in mine only

print(list(dict.fromkeys(visitors)))   # remove duplicates, keep order
```

Output:

```text
3 ['ana', 'ben', 'cara']
['c', 'go', 'python', 'rust']
['python']
['c', 'rust']
['ana', 'ben', 'cara']
```

Sets have no order, so printing one directly can show its items in any order, and that order may change between runs. The examples sort them before printing. An empty set is written `set()`, because `{}` is an empty dictionary.

### 7.9 Choosing a collection

| You need | Use | Why |
| --- | --- | --- |
| An ordered sequence that changes | list | indexing, slicing, append |
| A fixed group of related values | tuple | immutable, unpackable, usable as a dict key |
| Lookup by a name or ID | dict | fast access by key |
| Unique items or fast “is it in here?” | set | no duplicates, fast membership |

Speed is part of the choice. Checking `x in some_list` looks at items one by one, so it takes longer the bigger the list is. Checking `x in some_set` or `key in some_dict` takes about the same short time whatever the size. For a list of a million items, that is the difference between a noticeable delay and an instant answer. The *Data Structures and Algorithms* book explains why, using hash tables and big-O notation.

### Common mistakes

- Expecting `b = a` to copy a list. Use `a.copy()` or `list(a)`.
- Writing `items = items.sort()`, which sets `items` to `None`.
- Indexing past the end of a list, especially `items[len(items)]`. The last index is `len(items) - 1`, or simply `-1`.
- Using `dict[key]` for a key that may be missing. Use `get`.
- Writing `{}` for an empty set. Use `set()`.
- Removing items from a list while looping over it. Build a new list with a comprehension instead.

### Summary

- Lists are ordered and mutable; index from 0, slice with `[start:stop:step]`.
- `sorted()` returns a new list; `.sort()` changes the list and returns `None`.
- Assignment shares a list; `.copy()` makes a new one.
- Comprehensions build lists in one line: `[f(x) for x in xs if test(x)]`.
- Tuples are immutable groups; dicts map keys to values; sets hold unique items.

### Exercises

7.1 Given `temps = [12, 15, 9, 20, 18]`, print the highest, the lowest, the average, and a new list of the temperatures above the average.

7.2 Write `remove_duplicates(items)` that returns a new list with duplicates removed and the original order kept, without using `dict.fromkeys`.

7.3 Write a program that counts how many times each letter appears in `"mississippi"` using a dictionary, then prints the letters in alphabetical order with their counts.

7.4 Given a list of dictionaries of products, each with `"name"` and `"price"`, print the names of the products sorted from cheapest to most expensive.

7.5 Two friends list the films they have seen. Write code that prints the films both have seen, the films only the first has seen, and the total number of different films between them.

## Chapter 8: Working with text

Most data that people see is text: names, messages, addresses, reports, file contents. This chapter covers strings in depth: indexing, the most useful string methods, splitting and joining, formatting output precisely, and how Python handles the world's alphabets with Unicode.

### 8.1 Strings are sequences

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

### 8.2 Useful string methods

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

### 8.3 Splitting and joining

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

### 8.4 Quotes, escapes and multi-line strings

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

### 8.5 Formatting output precisely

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

### 8.6 Worked example: palindromes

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

### 8.7 Worked example: checking a password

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

### 8.8 Unicode and encodings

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

### Common mistakes

- Calling a method and ignoring the result: `name.strip()` alone does nothing useful; write `name = name.strip()`.
- Joining non-strings: `", ".join([1, 2])` raises `TypeError`. Convert with `str` first.
- Comparing user text without normalising case and whitespace.
- Forgetting that `find` returns `-1` when the text is absent; `-1` is a valid index, so test for it explicitly.
- Writing Windows paths with single backslashes in normal strings: `"C:\new"` contains a newline. Use a raw string or forward slashes.

### Summary

- Strings are immutable sequences; methods return new strings.
- `split` and `join` convert between text and lists.
- Escapes such as `\n` stand for special characters; raw strings switch escapes off.
- Format specifications control width, alignment, decimals, separators and percentages.
- Strings are Unicode; files and networks carry bytes; use UTF-8.

### Exercises

8.1 Write `initials(full_name)` that returns the initials of a name in capitals, so `"ada king lovelace"` gives `"AKL"`.

8.2 Write `word_count(text)` that returns the number of words in a string, treating any whitespace as a separator.

8.3 Print a multiplication table from 1 to 9 with every column right-aligned in a width of 4, using format specifications.

8.4 Write `censor(text, banned)` that replaces each word in the list `banned` with asterisks of the same length, ignoring case.

8.5 Write `caesar(text, shift)` that shifts each letter forward in the alphabet by `shift` places, wrapping from z to a and keeping case, and leaves other characters unchanged. Check that `caesar(caesar(t, 3), -3) == t`.

## Chapter 9: Files and data formats

Variables vanish when a program ends. Files keep data between runs and let programs share it. This chapter covers reading and writing text files safely, working with paths and folders, and the two data formats you will meet most: CSV for tables and JSON for structured data.

### 9.1 Reading a text file

The safe way to open a file is the `with` statement. It opens the file, gives you a **file object** to work with, and closes the file automatically when the block ends, even if an error happens inside it.

```python
from pathlib import Path

notes = Path("notes.txt")
notes.write_text("First line\nSecond line\nThird line\n", encoding="utf-8")

with open(notes, encoding="utf-8") as f:
    text = f.read()               # the whole file as one string
print(repr(text))

with open(notes, encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):   # one line at a time
        print(number, line.rstrip("\n"))
```

Output:

```text
'First line\nSecond line\nThird line\n'
1 First line
2 Second line
3 Third line
```

The first two lines of the program create a small file to read; `Path` is explained in Section 9.3. `repr` shows a string with its escapes visible, so you can see the `\n` at the end of each line. When you loop over a file object you get one line per iteration, newline included, which is why the loop strips it.

Reading line by line uses very little memory, so it works on files far larger than your computer's memory. `f.read()` loads everything at once, which is simpler for small files.

### 9.2 Writing and appending

The second argument to `open` is the **mode**.

| Mode | Meaning | If the file exists | If it does not |
| --- | --- | --- | --- |
| `"r"` (default) | read | read it | `FileNotFoundError` |
| `"w"` | write | **erase it** and start again | create it |
| `"a"` | append | add to the end | create it |
| `"x"` | exclusive create | `FileExistsError` | create it |

Mode `"w"` silently destroys whatever the file held. Use `"a"` to add to a log, and `"x"` when overwriting by accident would be a disaster.

```python
from pathlib import Path

log = Path("log.txt")
with open(log, "w", encoding="utf-8") as f:
    f.write("Started\n")
    f.write("Loaded 3 records\n")

with open(log, "a", encoding="utf-8") as f:
    print("Finished", file=f)      # print can write to a file too

print(log.read_text(encoding="utf-8"))
```

Output:

```text
Started
Loaded 3 records
Finished
```

`write` does not add a newline for you; `print(..., file=f)` does.

### 9.3 Paths and folders

A **path** says where a file lives. Python's `pathlib` module represents paths as objects that work the same on Windows, macOS and Linux. The `/` operator joins path parts, whatever the operating system's separator is.

```python
from pathlib import Path

folder = Path("reports") / "2026"
folder.mkdir(parents=True, exist_ok=True)   # create it, and its parents, if needed
report = folder / "summary.txt"
report.write_text("All good\n", encoding="utf-8")

print(report)
print(report.name, report.stem, report.suffix)
print(report.parent)
print(report.exists(), Path("missing.txt").exists())
print(sorted(p.name for p in Path(".").glob("*.txt")))
```

Output:

```text
reports/2026/summary.txt
summary.txt summary .txt
reports/2026
True False
['log.txt', 'notes.txt']
```

On Windows the paths print with backslashes instead of forward slashes. The last line lists the text files in the current folder: the two created earlier in this chapter.

**Relative paths**, like `"notes.txt"`, are looked up from the **current working directory**: the folder the terminal was in when you started the program, which is not always the folder the script is in. If your program cannot find a file that is plainly there, this is usually why. `Path(__file__).parent` gives the folder of the script itself, so `Path(__file__).parent / "data.csv"` finds a file next to the script wherever you run it from.

### 9.4 CSV files

A **CSV** (comma-separated values) file stores a table as text: one row per line, values separated by commas, usually with a header row. Spreadsheets open and save CSV files, so it is the common language between programs and people. Never split CSV lines on commas yourself: a value may itself contain a comma inside quotes. Use the standard `csv` module.

This is the exam-scores problem from Exercise 1.4, solved:

```python
import csv
from pathlib import Path

Path("scores.csv").write_text(
    "name,score\nAda,91\nGrace,87\nAlan,48\nLinus,73\nKatherine,55\n",
    encoding="utf-8",
)

with open("scores.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

print(rows[0])
scores = [int(row["score"]) for row in rows]
passed = [row["name"] for row in rows if int(row["score"]) >= 50]
print(f"Average: {sum(scores) / len(scores):.1f}")
print(f"Highest: {max(scores)}")
print(f"Passed: {len(passed)} of {len(rows)}: {', '.join(passed)}")
```

Output:

```text
{'name': 'Ada', 'score': '91'}
Average: 70.8
Highest: 91
Passed: 4 of 5: Ada, Grace, Linus, Katherine
```

`csv.DictReader` turns each row into a dictionary keyed by the header. Notice that `'91'` is a string: CSV files hold only text, so you convert numbers yourself. The `newline=""` argument is what the [csv module documentation](https://docs.python.org/3/library/csv.html) asks for, so the module can handle line endings itself.

Writing is the mirror image:

```python
import csv

results = [("Ada", 91, "pass"), ("Alan", 48, "fail")]
with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "score", "result"])
    writer.writerows(results)

with open("results.csv", encoding="utf-8") as f:
    print(f.read())
```

Output:

```text
name,score,result
Ada,91,pass
Alan,48,fail
```

### 9.5 JSON files

**JSON** (JavaScript Object Notation) stores nested data: objects (like dictionaries), arrays (like lists), strings, numbers, `true`, `false` and `null`. It is the standard format of web APIs and a common choice for settings and save files. The `json` module converts between JSON text and Python values.

```python
import json
from pathlib import Path

settings = {
    "player": "Ada",
    "volume": 0.8,
    "fullscreen": True,
    "high_scores": [1200, 950, 870],
    "last_level": None,
}

path = Path("settings.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(settings, f, indent=2)

print(path.read_text(encoding="utf-8"))

with open(path, encoding="utf-8") as f:
    loaded = json.load(f)
print(loaded == settings, loaded["high_scores"][0])
```

Output:

```text
{
  "player": "Ada",
  "volume": 0.8,
  "fullscreen": true,
  "high_scores": [
    1200,
    950,
    870
  ],
  "last_level": null
}
True 1200
```

Python's `True`, `False` and `None` become JSON's `true`, `false` and `null`, and come back unchanged. `json.dumps` and `json.loads` (with an s, for "string") do the same with strings instead of files, which is what you use with web APIs. JSON keys are always strings, and JSON has no tuples, sets or dates; convert those yourself.

### 9.6 When files go wrong

Files live outside your program, so things go wrong that your code cannot prevent: the file is missing, misspelt, locked or unreadable.

```python
open("no_such_file.txt", encoding="utf-8")   # raises FileNotFoundError
```

Python reports `FileNotFoundError: [Errno 2] No such file or directory: 'no_such_file.txt'`. Checking `path.exists()` first helps, but the file can still disappear between the check and the open. The robust answer is to try the operation and handle the failure, which is the subject of the next chapter.

One more danger: a program that crashes halfway through writing a file can leave it half-written. For important files, write to a temporary file in the same folder and then rename it over the original with `Path.replace`, so the old version survives until the new one is complete.

### Common mistakes

- Opening with `"w"` when you meant `"a"`, and erasing the file.
- Forgetting `encoding="utf-8"`, so files with accents or emoji break on some systems.
- Using `open` without `with`, and forgetting to close the file.
- Splitting CSV lines with `split(",")` instead of using the `csv` module.
- Forgetting that CSV values are strings: `"91" > "100"` is `True`, because strings compare character by character.
- Assuming relative paths start from the script's folder rather than the current working directory.

### Summary

- Open files with `with open(path, mode, encoding="utf-8") as f:`.
- Read with `f.read()` or by looping over lines; write with `f.write` or `print(..., file=f)`.
- Mode `"w"` erases, `"a"` appends, `"x"` refuses to overwrite.
- Use `pathlib.Path` for paths: `/` joins parts; `.exists()`, `.glob()`, `.mkdir()` and `.read_text()` cover everyday needs.
- Use the `csv` module for tables and the `json` module for nested data.

### Exercises

9.1 Write a program that counts the lines, words and characters in a text file, like the Unix `wc` command.

9.2 Write `save_list(path, items)` and `load_list(path)` that store a list of strings in a text file, one per line, and read it back. Check that loading what you saved gives the same list.

9.3 Given a CSV of expenses with columns `date`, `category` and `amount`, print the total spent in each category, largest first.

9.4 Write a program that keeps a JSON file of high scores. Each run, it adds a new score, keeps only the top five, and saves the file.

9.5 Write a program that lists every `.py` file in a folder and its subfolders (hint: `Path.rglob`), with each file's size in bytes from `path.stat().st_size`.

## Chapter 10: Errors and exceptions

Things go wrong in every real program: users type nonsense, files go missing, networks drop. A robust program expects this and responds sensibly instead of crashing or, worse, carrying on with wrong data. This chapter explains Python’s **exceptions**: how to read them, catch them, raise your own and design code that fails clearly.

### 10.1 Three kinds of error

1. **Syntax errors** stop the program before it starts, because the code is not valid Python. Python names the line; you fix the typing.
2. **Runtime errors**, called **exceptions**, happen while the program runs: dividing by zero, opening a missing file, converting `"abc"` to an int. They are the subject of this chapter.
3. **Logic errors** are the hardest. The program runs and finishes, but gives the wrong answer. Nothing tells you about them except testing (Chapter 13) and careful debugging (Chapter 14).

### 10.2 Reading a traceback across functions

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

### 10.3 Catching exceptions with try and except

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

### 10.4 Worked example: asking until the answer is valid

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

### 10.5 Several handlers, else and finally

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

### 10.6 The exception family tree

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

### 10.7 Raising your own exceptions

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

### 10.8 Ask permission or ask forgiveness?

There are two styles of defensive code. **Look before you leap** checks first: `if key in prices: price = prices[key]`. **Easier to ask forgiveness than permission** (EAFP) tries and handles failure: `try: price = prices[key]` with `except KeyError:`. Python programmers usually prefer EAFP when the failure is rare, and it is the only correct choice when the situation can change between the check and the action, as with files that another program might delete. For simple cases a method like `dict.get` beats both.

### 10.9 Exceptions, assertions and validation

Three tools, three jobs:

| Tool | Use it for | Example |
| --- | --- | --- |
| `raise` an exception | bad input from outside your code: users, files, callers | `raise ValueError("age cannot be negative")` |
| `try` / `except` | recovering from a failure you can do something about | ask the user again, use a default, skip a bad row |
| `assert` | checking your own assumptions while developing and testing | `assert total >= 0` |

Do not use `assert` to validate user input. Python can be run with assertions switched off (the `-O` option), and then those checks silently disappear.

### Common mistakes

- Catching everything with a bare `except:` and hiding real bugs.
- Wrapping huge blocks of code in one `try`, so you cannot tell which line failed.
- Catching an exception and doing nothing (`except: pass`). At least report it.
- Returning error codes such as `-1` instead of raising, so callers can forget to check.
- Writing vague messages like “Error!” instead of saying what went wrong and with which value.

### Summary

- Syntax errors stop a program before it runs; exceptions happen while it runs; logic errors give wrong answers silently.
- Read tracebacks bottom up, then trace back to where the bad data began.
- `try` / `except` handles failures; keep the `try` small and catch specific exceptions.
- `else` runs when nothing failed; `finally` always runs.
- `raise` exceptions for bad input, with clear messages; define your own exception classes when it helps callers.

### Exercises

10.1 Write `parse_price(text)` that converts strings like `"4.99"` or `"  12 "` to a float and raises `ValueError` with a clear message for anything else, including negative prices.

10.2 Write a program that reads a file of numbers, one per line, and prints their total, skipping and reporting any line that is not a number (with its line number).

10.3 Modify `ask_number` so the user gets at most three attempts, after which it raises a `ValueError`.

10.4 Write `get_item(items, index)` that returns `items[index]`, or `None` if the index is out of range, first with an `if` check and then with `try`/`except`. Which do you find clearer?

10.5 Define an exception class `InvalidMoveError` for a board game, and a function `make_move(board, row, col)` that raises it, with a helpful message, when the square is outside a 3 × 3 board or already taken.

## Chapter 11: Classes and objects

As programs grow, data and the functions that work on it belong together. A **class** bundles them into a new type of your own, and each value of that type is an **object**. This chapter shows how to define classes, give them behaviour, protect their data, and relate them through composition and inheritance. This style of programming is called **object-oriented programming** (OOP).

### 11.1 Why classes?

You have used objects all along. A string is an object of class `str`, and `"hi".upper()` calls one of its **methods**, a function attached to the object. A list is an object that holds data (its items) and has methods (`append`, `sort`) that work on that data.

Without classes, a bank account might be a dictionary plus a few separate functions, and nothing stops any part of the program from setting the balance to `"banana"`. A class keeps the data and the rules for changing it in one place.

### 11.2 Defining a class

```python
class BankAccount:
    """A simple bank account that keeps a running balance."""

    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount


ada = BankAccount("Ada", 100)
grace = BankAccount("Grace")
ada.deposit(50)
ada.withdraw(30)
grace.deposit(20)
print(ada.owner, ada.balance)
print(grace.owner, grace.balance)
print(type(ada))
```

Output:

```text
Ada 120
Grace 20.0
<class '__main__.BankAccount'>
```

Piece by piece:

- `class BankAccount:` creates a new type. Class names use `CapitalisedWords` by convention.
- `BankAccount("Ada", 100)` creates an object, an **instance** of the class. Python makes a new empty object and calls `__init__` to set it up.
- `__init__` is the **initialiser**. Its job is to give the new object its starting **attributes**, the data it carries: `self.owner` and `self.balance`.
- `self` is the object being worked on. Python passes it automatically: `ada.deposit(50)` becomes `BankAccount.deposit(ada, 50)`. Every method takes `self` as its first parameter.
- Each instance has its own attributes. Depositing into `ada` does not touch `grace`.

Printing the object itself gives something unhelpful, such as `<__main__.BankAccount object at 0x7f635e136e40>`, where the number is a memory address that changes every run. The next section fixes that.

### 11.3 Special methods

Methods whose names start and end with double underscores, nicknamed **dunder methods**, let your objects work with Python’s built-in operations. `__repr__` gives a developer-facing description, used by the REPL and inside lists. `__str__` gives the friendly version used by `print`. `__eq__` defines `==`, and `__add__` defines `+`.

```python
class Point:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Point({self.x}, {self.y})"

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __add__(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)

    def distance_to(self, other: "Point") -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


p = Point(3, 4)
q = Point(1, 2)
print(p)
print(repr(p))
print([p, q])
print(p + q)
print(p == Point(3, 4), p == q)
print(p.distance_to(Point(0, 0)))
```

Output:

```text
(3, 4)
Point(3, 4)
[Point(3, 4), Point(1, 2)]
(4, 6)
True False
5.0
```

Without `__eq__`, `==` would compare identity, and two points with the same coordinates would be “not equal”. Returning `NotImplemented` tells Python “I don’t know how to compare with that type”, which is better than guessing. Always write a `__repr__`: it makes debugging far easier. The full list of special methods is in the [Data model](https://docs.python.org/3/reference/datamodel.html) chapter of the language reference.

### 11.4 Protecting data with properties

Python has no truly private attributes. By convention, a name starting with one underscore, such as `self._celsius`, means “internal: do not touch from outside”. A **property** lets you keep an attribute’s simple syntax while running code when it is read or set, which is the place to enforce rules.

```python
class Temperature:
    def __init__(self, celsius: float):
        self.celsius = celsius           # goes through the setter below

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError(f"{value} is below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:       # computed, read-only
        return self._celsius * 9 / 5 + 32


t = Temperature(25)
print(t.celsius, t.fahrenheit)
t.celsius = 100
print(t.fahrenheit)
try:
    t.celsius = -300
except ValueError as error:
    print(error)
```

Output:

```text
25 77.0
212.0
-300 is below absolute zero
```

The `@property` line is a **decorator**: it wraps the method so that `t.fahrenheit` calls it without parentheses. The object can now never hold an impossible temperature, and `fahrenheit` is always consistent with `celsius` because it is computed, not stored. Keeping an object’s data valid at all times is called maintaining its **invariants**.

### 11.5 Dataclasses

Many classes exist mainly to hold data. Writing `__init__`, `__repr__` and `__eq__` for each is tedious, and the standard library’s `dataclasses` module writes them for you from a list of typed fields.

```python
from dataclasses import dataclass, field


@dataclass
class Item:
    name: str
    price: float
    quantity: int = 1

    def total(self) -> float:
        return self.price * self.quantity


@dataclass
class Order:
    customer: str
    items: list[Item] = field(default_factory=list)

    def add(self, item: Item) -> None:
        self.items.append(item)

    def total(self) -> float:
        return sum(item.total() for item in self.items)


order = Order("Ada")
order.add(Item("Notebook", 3.50, 2))
order.add(Item("Pen", 1.25))
print(order.items[0])
print(f"{order.customer} owes {order.total():.2f}")
print(Item("Pen", 1.25) == Item("Pen", 1.25))
```

Output:

```text
Item(name='Notebook', price=3.5, quantity=2)
Ada owes 8.25
True
```

`field(default_factory=list)` gives each order its own new list, avoiding the shared-default trap from the Common mistakes in Chapter 6. Reach for `@dataclass` whenever a class is mostly data; the [dataclasses documentation](https://docs.python.org/3/library/dataclasses.html) covers options such as `frozen=True` for immutable objects.

### 11.6 Composition

`Order` above contains `Item` objects. Building bigger objects out of smaller ones is **composition**, described as a “has-a” relationship: an order has items. Composition is the most common and most flexible way to structure object-oriented code. Each class stays small and focused, and you can change one without disturbing the others.

### 11.7 Inheritance and polymorphism

**Inheritance** creates a new class from an existing one, described as an “is-a” relationship: a square is a rectangle. The new **subclass** gets all the methods of its **superclass** and can add to them or replace them (**override** them). `super()` calls the superclass’s version of a method.

```python
import math


class Shape:
    def __init__(self, name: str):
        self.name = name

    def area(self) -> float:
        raise NotImplementedError("each shape must define area()")

    def describe(self) -> str:
        return f"{self.name} with area {self.area():.2f}"


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        super().__init__("rectangle")
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height


class Square(Rectangle):
    def __init__(self, side: float):
        super().__init__(side, side)
        self.name = "square"


class Circle(Shape):
    def __init__(self, radius: float):
        super().__init__("circle")
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2


shapes = [Rectangle(3, 4), Square(2), Circle(1)]
for shape in shapes:
    print(shape.describe())

print(isinstance(Square(2), Rectangle), isinstance(Square(2), Circle))
```

Output:

```text
rectangle with area 12.00
square with area 4.00
circle with area 3.14
True False
```

The loop calls `describe` on each shape without knowing which kind it is, and each one computes its own area. This is **polymorphism**: one interface, many implementations. Python takes it further with **duck typing**: any object with an `area` method would work in that loop, whether or not it inherits from `Shape` (“if it walks like a duck and quacks like a duck”).

Inheritance is powerful but easy to overuse. Deep hierarchies become hard to follow, and a change to a superclass can break subclasses far away. A good rule: prefer composition, and use inheritance only for a genuine “is-a” relationship where the subclass can be used anywhere the superclass is expected. The *Clean Code and Software Design* book in this series covers these design principles in depth.

### 11.8 Class attributes

Attributes set on `self` belong to one instance. Attributes assigned directly in the class body belong to the class and are shared by all instances. Use them for constants and shared counters, and never for mutable data that each object should own.

```python
class Counter:
    count = 0              # class attribute, shared by every instance

    def __init__(self, name: str):
        self.name = name   # instance attribute, one per object
        Counter.count += 1


a = Counter("a")
b = Counter("b")
print(Counter.count, a.count, b.name)
```

Output:

```text
2 2 b
```

### 11.9 When to write a class

Write a class when you have data and operations that belong together and rules that must always hold, or when you will create many similar objects. Do not write a class just because you can: a few functions and a dictionary are often simpler. A class with only `__init__` and one other method is usually better as a function; a class that is only data is a dataclass.

### Common mistakes

- Forgetting `self` as the first parameter of a method, or forgetting `self.` when reading an attribute inside a method.
- Calling the class without parentheses: `account = BankAccount` refers to the class itself and creates nothing.
- Using a mutable class attribute for per-object data, so every object shares one list.
- Building deep inheritance trees where composition would do.
- Forgetting `__repr__`, and then debugging with unreadable `<object at 0x...>` output.

### Summary

- A class defines a new type; `__init__` sets up each new instance’s attributes.
- Methods receive the instance as `self`.
- Dunder methods (`__repr__`, `__str__`, `__eq__`, `__add__`) connect your objects to Python’s operations.
- Properties enforce rules while keeping attribute syntax; dataclasses remove boilerplate.
- Prefer composition (“has-a”); use inheritance (“is-a”) sparingly; rely on polymorphism.

### Exercises

11.1 Add a `__repr__` to `BankAccount` and a `transfer(self, other, amount)` method that moves money between two accounts, refusing if funds are insufficient.

11.2 Write a `Rectangle` dataclass with `width` and `height`, and methods `area`, `perimeter` and `is_square`.

11.3 Write a `Stack` class with `push`, `pop`, `peek`, `is_empty` and `__len__`, storing items in a list. `pop` on an empty stack should raise `IndexError` with a clear message.

11.4 Add a `Triangle(base, height)` class to the shapes example. Check that the existing loop works with it unchanged.

11.5 Write a `Library` class that holds `Book` dataclasses (title, author, available) with methods to add a book, lend a book by title, return it, and list available titles.

## Chapter 12: Modules, packages and the standard library

No one writes large programs in a single file, and no one writes everything from scratch. **Modules** let you split your code into files and reuse it; the **standard library** gives you hundreds of ready-made modules; and **packages** from the wider community cover almost everything else. This chapter shows how to use all three, and how to keep each project’s dependencies tidy with virtual environments.

### 12.1 Importing modules

A **module** is a Python file whose functions, classes and variables other code can use. `import` loads it.

| Form | Use it as | When |
| --- | --- | --- |
| `import math` | `math.sqrt(2)` | the usual choice: the prefix shows where a name comes from |
| `from math import sqrt, pi` | `sqrt(2)` | a few names used often |
| `import statistics as stats` | `stats.mean(xs)` | a long module name |
| `from math import *` | `sqrt(2)` | avoid: you cannot tell where names came from |

Put imports at the top of the file, standard library first, then third-party packages, then your own modules, as [PEP 8](https://peps.python.org/pep-0008/#imports) recommends. Python runs a module’s code only the first time it is imported in a program; later imports reuse it.

### 12.2 A tour of the standard library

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

### 12.3 Writing your own module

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

### 12.4 Packages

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

### 12.5 Third-party packages and pip

The [Python Package Index](https://pypi.org/) (PyPI) hosts hundreds of thousands of packages written by the community: `requests` for the web, `numpy` and `pandas` for data, `pytest` for testing, `pygame` for games. You install them with **pip**, Python’s package installer. Always run it as `python -m pip`, which guarantees it installs into the Python you are actually using.

```console
# not run: installs from the internet
$ python -m pip install requests
$ python -m pip list
```

Installing a package runs code written by strangers on your computer, so treat it with care. Copy package names from the official project page rather than typing them from memory, because attackers publish look-alike names (“typosquatting”) hoping for a slip. Prefer well-known, actively maintained packages, and do not install a package just because a web page, an email or an AI assistant tells you to.

### 12.6 Virtual environments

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

### Common mistakes

- Naming a file after a standard module (`random.py`, `math.py`, `json.py`, `string.py`).
- Forgetting the main guard, so importing a module runs its whole program.
- Using `from module import *`, which hides where names come from and can overwrite your own names.
- Installing packages into the system Python instead of a virtual environment.
- Running `pip install` and `python` from different Python installations. `python -m pip` avoids this.
- Using `random` for anything security-related. Use `secrets`.

### Summary

- `import module` and `from module import name` bring in code from other files.
- The standard library covers maths, randomness, dates, data formats, files, text, databases and testing.
- Every `.py` file is a module; the `if __name__ == "__main__":` guard makes it both a script and a library.
- A package is a folder of modules with an `__init__.py`.
- Install third-party packages with `python -m pip`, inside a virtual environment, and record them in `requirements.txt`.

### Exercises

12.1 Use `random` to simulate rolling two six-sided dice 10,000 times, and print how often each total from 2 to 12 came up. Which total is most common, and why?

12.2 Move the `is_palindrome` and `password_problems` functions from Chapter 8 into a module `textcheck.py` with a main guard that demonstrates them. Import and use them from a second file.

12.3 Use `datetime` to write `days_until(month, day)` that returns how many days remain until the next occurrence of a date, such as a birthday, from today.

12.4 Use `collections.Counter` and `pathlib` to print the five most common file extensions in a folder.

12.5 Create a virtual environment, install `pytest` into it, write the `requirements.txt` file, then delete the environment and recreate it from the file.

## Chapter 13: Testing

You test every program you write, even if only by running it and looking at the output. **Automated tests** make that checking repeatable: a few seconds after any change, they tell you whether everything still works. This chapter shows how to write tests with pytest, the most widely used Python testing tool, what to test, and how testing changes the way you design code.

### 13.1 Why automate testing?

Checking by hand works for a ten-line script. It breaks down quickly as programs grow:

- **You forget cases.** By the third change you no longer re-check the empty list or the negative number.
- **Changes break distant code.** Fixing one function can quietly break another that depends on it. This is called a **regression**.
- **Fear slows you down.** Without tests, improving working code feels risky, so it never gets improved.

A test suite turns all of your past checks into a safety net that runs in seconds. It also documents how your code is meant to behave, in a form that cannot go out of date without someone noticing.

### 13.2 Installing and running pytest

You met `assert` in Section 6.5. pytest builds on it: you write plain functions full of `assert` statements, and pytest finds them, runs them and reports the results clearly. Install it into your project’s virtual environment (Section 12.6):

```console
# not run: installs from the internet
$ python -m pip install pytest
```

pytest’s rules for finding tests are simple: files named `test_*.py`, and functions inside them named `test_*`. The [pytest documentation](https://docs.pytest.org/) covers everything in this chapter in more depth.

### 13.3 A first test suite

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

### 13.4 Reading a failure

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

### 13.5 What to test

You cannot test every possible input, so choose inputs that are most likely to reveal bugs:

- **Typical cases:** ordinary input, to show the function works at all.
- **Edge cases:** empty strings and lists, zero, one item, the first and last positions, the largest allowed value.
- **Error cases:** invalid input should raise the right exception with a useful message.
- **Every branch:** each `if`, `elif` and `else` should be exercised by at least one test.
- **Every bug you fix:** write a test that reproduces the bug before fixing it, so it can never return unnoticed.

Keep each test small and focused on one behaviour, and give it a name that says what it checks, such as `test_word_count_empty_string`. When it fails, the name alone should tell you what broke. Many testers lay out each test in three steps, **arrange, act, assert**: set up the inputs, call the code, check the result.

A tool called coverage.py (`python -m pip install coverage`) reports which lines your tests never ran. High coverage does not prove code is correct, but low coverage shows exactly where you are flying blind.

### 13.6 Designing code that is easy to test

Code that mixes calculation with `input`, `print`, files, randomness or the current time is hard to test. The cure is to separate them: keep the logic in pure functions that take arguments and return values, and keep the input and output in a thin outer layer.

| Hard to test | Easy to test |
| --- | --- |
| A function that calls `input()`, computes and prints | `compute(values)` returns a result; `main()` does the input and printing |
| A function that reads a fixed file path | A function that takes the path, or the text, as an argument |
| A function that calls `random.randint` inside | A function that takes the random source or number as an argument |
| A function that uses today’s date | A function that takes the date as an argument |

This is not just a testing trick. Code shaped this way is also easier to read, reuse and change. Every project in Chapter 15 is built like this.

### 13.7 Test-driven development

**Test-driven development** (TDD) reverses the usual order. You write a failing test first, then the least code that makes it pass, then tidy the code while the tests stay green. Practitioners describe the cycle as red, green, refactor. Kent Beck’s *Test-Driven Development: By Example* (2002) is the classic introduction.

TDD forces you to decide what a function should do before you decide how, which is the design recipe of Section 6.5 again. You do not have to use it for everything, but try it on your next small function: many programmers find it produces simpler code with fewer bugs.

Python’s standard library includes its own testing framework, `unittest`, in which tests are methods of classes. You will meet it in older projects. pytest can run `unittest` tests too, so you can use pytest everywhere.

### Common mistakes

- Testing only the happy path. The bugs live in the edge cases.
- Tests that depend on each other or on the order they run in. Each test should set up what it needs.
- Comparing floats with `==` instead of `pytest.approx`.
- Naming a test file `textstats_test.py` or a test function `check_count`, so pytest never finds it. Use the `test_` prefix.
- Testing implementation details rather than behaviour, so every small refactor breaks dozens of tests.
- Treating a passing suite as proof of correctness. Tests can only show the presence of bugs they were written to catch.

### Summary

- Automated tests catch regressions in seconds and document intended behaviour.
- pytest runs functions named `test_*` in files named `test_*.py`; use plain `assert`.
- Use `pytest.approx` for floats, `pytest.raises` for exceptions, `parametrize` for many cases and `tmp_path` for files.
- Test typical, edge and error cases, every branch, and every bug you fix.
- Separate logic from input and output so the logic can be tested.

### Exercises

13.1 Write pytest tests for the `is_palindrome` function from Section 8.6, including at least two edge cases.

13.2 Write tests for the `withdraw` function from Section 10.7 that check both successful withdrawals and both kinds of error.

13.3 The function `def grade(score): ...` from Section 4.3 should return a letter for scores 0 to 100. Write it as a function, then write a parametrized test covering every boundary (59, 60, 69, 70, and so on).

13.4 Use TDD to write `reading_time(text, words_per_minute=200)`, which returns the minutes needed to read a text, rounded up to a whole minute, with a minimum of 1. Write each test before the code that makes it pass.

13.5 Take a program you wrote for an earlier exercise that uses `input` and `print`, separate its logic into a pure function, and write tests for that function.

## Chapter 14: Debugging

Every programmer writes bugs; the skill is finding them quickly. Debugging is not guessing and changing things until the problem goes away. It is a systematic search, much like a scientific experiment. This chapter teaches that method and the tools that support it: print statements, logging, the debugger, and a catalogue of common bugs.

### 14.1 The debugging method

Work through these steps in order, and resist the urge to skip to “change something and see”.

1. **Reproduce it.** Find the exact input and steps that make the bug happen every time. A bug you cannot reproduce, you cannot confirm you have fixed.
2. **Read the evidence.** Read the whole error message and traceback (Section 10.2). If there is no error, write down precisely what you expected and what happened instead.
3. **Form a hypothesis.** Make a specific guess about the cause: “the slice skips the last item”.
4. **Test the hypothesis.** Add a print, run a tiny experiment, or step through in a debugger to confirm or refute it. Change one thing at a time.
5. **Fix the cause, not the symptom.** If a function gets bad data, find where the bad data came from.
6. **Prevent its return.** Add a test that fails without your fix (Section 13.5), and run the whole suite.

When you are stuck, the bug is almost always in the part you are sure is correct. Question your assumptions one by one.

### 14.2 Worked example: a wrong average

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

### 14.3 Print debugging and logging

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

### 14.4 The debugger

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

### 14.5 More techniques

- **Rubber duck debugging.** Explain the code, line by line, out loud, to a colleague or to a rubber duck on your desk. Saying what each line does often reveals the line that does not do what you think. The name comes from *The Pragmatic Programmer* by Andrew Hunt and David Thomas.
- **Divide and conquer.** If you do not know where the bug is, cut the search space in half: check the data at the midpoint of the program. If it is already wrong there, the bug is in the first half; otherwise the second. Repeat. This is binary search again, applied to code. With version control you can do the same across history: `git bisect` finds the commit that introduced a bug (see the *Git, the Command Line and Developer Tools* book).
- **Make the failing case smaller.** Shrink the input that triggers the bug until removing anything more makes the bug vanish. A tiny failing example often points straight at the cause.
- **Check your assumptions explicitly.** Add `assert` statements for what must be true: `assert len(top) == 3`. Failing asserts locate bugs early.
- **Take a break.** A short walk solves an astonishing number of bugs.
- **Ask well.** When you ask a person or an AI assistant for help, give the smallest code that reproduces the problem, the full error message, what you expected and what you have tried. Then check the suggested fix by understanding it and testing it, not by trusting it.

### 14.6 A catalogue of common bugs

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

### Common mistakes

- Changing several things at once, so you cannot tell which change mattered.
- Fixing the symptom (special-casing one input) instead of the cause.
- Not reading the whole error message.
- Forgetting to remove debugging prints before sharing code.
- Fixing a bug without adding a test, so it comes back later.

### Summary

- Debug systematically: reproduce, read, hypothesise, test, fix the cause, prevent.
- Print intermediate values with `f"{name=}"`; use `logging` for lasting diagnostics.
- Use `breakpoint()` or your editor’s debugger to pause and inspect a running program.
- Divide and conquer, shrink the failing case, and explain the code aloud.
- Learn the common bug patterns; most bugs are ones you have seen before.

### Exercises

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

## Chapter 15: Three small projects

This chapter puts everything together in three complete programs: a command-line word frequency tool, a to-do list manager that saves its data, and a word-guessing game. Each follows the same path: state the requirements, decompose the problem, design pure functions or classes for the logic, keep input and output at the edges, write tests, and run it. Read the code closely, type it in, run it, then try the extensions at the end of each project.

### 15.1 Project 1: word frequency report

**Requirements.** Section 1.3 decomposed this problem: given a text file, report the most common words. The tool should run from the command line, let the user choose how many words to show, ignore case and punctuation, optionally skip very common words such as “the”, show each word’s share of the total, and fail with a clear message if the file is missing.

**Design.** Following the decomposition, each step becomes a function, and only `main` deals with the outside world:

| Function | Job | Pure? |
| --- | --- | --- |
| `words(text)` | split and clean the text into a list of words | yes |
| `top_words(word_list, n, skip)` | count and rank, ignoring the skip set | yes |
| `format_report(pairs, total)` | build the output table as a string | yes |
| `main(argv)` | read options and the file, print the report | no |

Command-line options are handled by the standard `argparse` module, which also generates a `--help` message automatically.

```python
# file: wordfreq.py
"""Report the most common words in a text file."""
import argparse
import string
from collections import Counter
from pathlib import Path

STOP_WORDS = {"the", "a", "an", "and", "of", "to", "in", "is", "it", "that", "was", "i"}


def words(text: str) -> list[str]:
    """Split text into lower-case words with surrounding punctuation removed."""
    cleaned = (word.strip(string.punctuation).lower() for word in text.split())
    return [word for word in cleaned if word]


def top_words(word_list: list[str], n: int = 10, skip: set[str] = frozenset()) -> list[tuple[str, int]]:
    """Return the n most common words and their counts, ignoring words in skip."""
    counts = Counter(word for word in word_list if word not in skip)
    return counts.most_common(n)


def format_report(pairs: list[tuple[str, int]], total: int) -> str:
    """Return a table of words, counts and percentages of the total."""
    lines = [f"{'Word':<12}{'Count':>6}{'Share':>8}"]
    for word, count in pairs:
        lines.append(f"{word:<12}{count:>6}{count / total:>8.1%}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="a UTF-8 text file")
    parser.add_argument("-n", type=int, default=10, help="how many words to show")
    parser.add_argument("--keep-stop-words", action="store_true",
                        help="count common words such as 'the' and 'and'")
    args = parser.parse_args(argv)

    try:
        text = args.path.read_text(encoding="utf-8")
    except FileNotFoundError:
        parser.exit(1, f"error: {args.path} not found\n")
    all_words = words(text)
    if not all_words:
        parser.exit(1, f"error: {args.path} contains no words\n")
    skip = set() if args.keep_stop_words else STOP_WORDS
    print(f"{len(all_words)} words, {len(set(all_words))} different")
    print(format_report(top_words(all_words, args.n, skip), len(all_words)))


if __name__ == "__main__":
    main()
```

**Tests.** The three pure functions are easy to test because they take values and return values:

```python
# file: test_wordfreq.py
from wordfreq import format_report, top_words, words


def test_words_strips_punctuation_and_case():
    assert words("The cat, the HAT!") == ["the", "cat", "the", "hat"]


def test_words_drops_pure_punctuation():
    assert words("wait -- what?") == ["wait", "what"]


def test_top_words_counts_and_orders():
    assert top_words(["b", "a", "b", "c", "b", "a"], n=2) == [("b", 3), ("a", 2)]


def test_top_words_skips_stop_words():
    assert top_words(["the", "the", "cat"], skip={"the"}) == [("cat", 1)]


def test_format_report_shows_share():
    report = format_report([("cat", 1)], total=4)
    assert report.splitlines()[1] == "cat              1   25.0%"
```

**Run it.** First create a sample file, the opening of Charles Dickens’s *A Tale of Two Cities* (1859), which is in the public domain:

```python
from pathlib import Path

Path("sample.txt").write_text(
    "It was the best of times, it was the worst of times, it was the age of\n"
    "wisdom, it was the age of foolishness, it was the epoch of belief, it was\n"
    "the epoch of incredulity, it was the season of Light, it was the season of\n"
    "Darkness, it was the spring of hope, it was the winter of despair.\n",
    encoding="utf-8",
)
```

```console
$ python wordfreq.py sample.txt -n 5
$ python wordfreq.py sample.txt -n 3 --keep-stop-words
```

Output:

```text
60 words, 20 different
Word         Count   Share
times            2    3.3%
age              2    3.3%
epoch            2    3.3%
season           2    3.3%
best             1    1.7%
60 words, 20 different
Word         Count   Share
it              10   16.7%
was             10   16.7%
the             10   16.7%
```

Try `python wordfreq.py --help` to see the help text `argparse` built from the option descriptions, and `python wordfreq.py missing.txt` to see the error message. Ties, such as the four words with a count of 2, appear in the order the words first occur, because `Counter.most_common` keeps that order for equal counts.

**Extensions.** Run it on a whole novel from Project Gutenberg. Add a `--min-length` option to skip short words. Add an option to write the report to a CSV file. Show a simple bar of `#` characters next to each count.

### 15.2 Project 2: a to-do list that remembers

**Requirements.** An interactive program to manage a list of tasks: add a task, mark one done by its number, clear finished tasks, and list them. The list must survive between runs, so it is saved to a JSON file after every change.

**Design.** A `Task` dataclass holds one task. A `TodoList` class owns the list and the rules (no blank titles, valid task numbers) and knows how to save and load itself. A separate script handles the conversation with the user. Users count from 1, Python from 0, so the class converts at its boundary: the user’s task 1 is `self.tasks[0]`.

```python
# file: todo.py
"""A small to-do list manager that saves tasks to a JSON file."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Task:
    title: str
    done: bool = False


class TodoList:
    def __init__(self, tasks: list[Task] | None = None):
        self.tasks = tasks if tasks is not None else []

    def add(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("a task needs a title")
        task = Task(title)
        self.tasks.append(task)
        return task

    def complete(self, number: int) -> Task:
        """Mark task `number` (counting from 1, as shown to users) as done."""
        if not 1 <= number <= len(self.tasks):
            raise IndexError(f"there is no task {number}")
        task = self.tasks[number - 1]
        task.done = True
        return task

    def remove_done(self) -> int:
        """Delete finished tasks and return how many were removed."""
        before = len(self.tasks)
        self.tasks = [task for task in self.tasks if not task.done]
        return before - len(self.tasks)

    def lines(self) -> list[str]:
        if not self.tasks:
            return ["Nothing to do."]
        return [f"{n}. [{'x' if task.done else ' '}] {task.title}"
                for n, task in enumerate(self.tasks, start=1)]

    def save(self, path: Path) -> None:
        data = [asdict(task) for task in self.tasks]
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "TodoList":
        if not path.exists():
            return cls()
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls([Task(**item) for item in data])
```

Two new pieces appear. `asdict` turns a dataclass into a dictionary that `json` can save, and `Task(**item)` does the reverse: `**` unpacks a dictionary into keyword arguments, so `Task(**{"title": "milk", "done": True})` means `Task(title="milk", done=True)`. `@classmethod` makes `load` a method of the class rather than of an instance, so you call `TodoList.load(path)` to build a new list. This is a common pattern for alternative constructors.

**Tests:**

```python
# file: test_todo.py
import pytest

from todo import TodoList


def test_add_and_list():
    todo = TodoList()
    todo.add("buy milk")
    assert todo.lines() == ["1. [ ] buy milk"]


def test_add_rejects_blank_title():
    with pytest.raises(ValueError):
        TodoList().add("   ")


def test_complete_marks_task_done():
    todo = TodoList()
    todo.add("a")
    todo.add("b")
    todo.complete(2)
    assert todo.lines() == ["1. [ ] a", "2. [x] b"]


@pytest.mark.parametrize("number", [0, 3, -1])
def test_complete_rejects_bad_numbers(number):
    todo = TodoList()
    todo.add("a")
    todo.add("b")
    with pytest.raises(IndexError):
        todo.complete(number)


def test_remove_done():
    todo = TodoList()
    for title in ["a", "b", "c"]:
        todo.add(title)
    todo.complete(1)
    todo.complete(3)
    assert todo.remove_done() == 2
    assert todo.lines() == ["1. [ ] b"]


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "tasks.json"
    todo = TodoList()
    todo.add("write report")
    todo.complete(1)
    todo.add("call Sam")
    todo.save(path)
    assert TodoList.load(path).lines() == todo.lines()


def test_load_missing_file_gives_empty_list(tmp_path):
    assert TodoList.load(tmp_path / "none.json").lines() == ["Nothing to do."]
```

The test for task numbers 0, 3 and −1 matters. Without the range check in `complete`, task −1 would silently mark the last task done, because negative indexes are valid in Python. The test pins down the rule.

**The program.** The conversation loop is short, because the class does the work. `str.partition` splits a command into the first word and the rest.

```python
from pathlib import Path

from todo import TodoList

PATH = Path("tasks.json")
HELP = "Commands: add <task>, done <number>, clear, list, quit"

todo = TodoList.load(PATH)
print(HELP)
while True:
    command = input("> ").strip()
    action, _, rest = command.partition(" ")
    try:
        if action == "add":
            print(f"Added: {todo.add(rest).title}")
        elif action == "done":
            print(f"Done: {todo.complete(int(rest)).title}")
        elif action == "clear":
            print(f"Removed {todo.remove_done()} finished tasks")
        elif action == "list":
            print("\n".join(todo.lines()))
        elif action == "quit":
            break
        else:
            print(HELP)
    except (ValueError, IndexError) as error:
        print(f"Sorry: {error}")
    todo.save(PATH)
print("Saved. Goodbye.")
```

A sample run:

```text
Commands: add <task>, done <number>, clear, list, quit
> add milk
Added: milk
> add bread
Added: bread
> list
1. [ ] milk
2. [ ] bread
> done 1
Done: milk
> list
1. [x] milk
2. [ ] bread
> quit
Saved. Goodbye.
```

Run the program again and the list is still there, loaded from `tasks.json`.

**Extensions.** Add due dates (store them as ISO strings such as `"2027-01-15"` and convert with `date.fromisoformat`) and list overdue tasks first. Add a `delete <number>` command. Write the save to a temporary file and rename it, as Section 9.6 suggests, so a crash mid-save cannot lose the list.

### 15.3 Project 3: a word-guessing game

**Requirements.** The computer picks a secret word. The player guesses one letter at a time and sees the word with unguessed letters hidden. The player wins by revealing every letter and loses after six wrong guesses. Invalid guesses (more than one character, digits, blanks) are rejected without penalty, and repeated guesses are not counted twice.

**Design.** All the rules live in a `WordGame` class with no `input` or `print`, so it can be tested completely. Randomness is passed in as a `random.Random` object, so tests can fix the seed. A `play` function runs a list of guesses and returns what the player would see, which makes the whole game testable, and `main` is the interactive version.

```python
# file: wordgame.py
"""Guess the word: find a hidden word one letter at a time."""
import random

WORDS = ["python", "variable", "function", "keyboard", "library", "debugger"]


class WordGame:
    def __init__(self, secret: str, max_misses: int = 6):
        if not secret.isalpha():
            raise ValueError("the secret must contain letters only")
        self.secret = secret.lower()
        self.max_misses = max_misses
        self.guessed: set[str] = set()
        self.misses: list[str] = []

    def masked(self) -> str:
        """Return the word with unguessed letters shown as underscores."""
        return " ".join(ch if ch in self.guessed else "_" for ch in self.secret)

    def guess(self, letter: str) -> str:
        """Record a guess and return 'hit', 'miss' or 'repeat'."""
        letter = letter.strip().lower()
        if len(letter) != 1 or not letter.isalpha():
            raise ValueError("guess a single letter")
        if self.is_over():
            raise RuntimeError("the game is already over")
        if letter in self.guessed or letter in self.misses:
            return "repeat"
        if letter in self.secret:
            self.guessed.add(letter)
            return "hit"
        self.misses.append(letter)
        return "miss"

    def won(self) -> bool:
        return all(ch in self.guessed for ch in self.secret)

    def lost(self) -> bool:
        return len(self.misses) >= self.max_misses

    def is_over(self) -> bool:
        return self.won() or self.lost()


def pick_word(words: list[str], rng: random.Random) -> str:
    return rng.choice(words)


def play(game: WordGame, guesses: list[str]) -> list[str]:
    """Play a sequence of guesses and return what the player would see."""
    lines = [game.masked()]
    for letter in guesses:
        result = game.guess(letter)
        lines.append(f"{letter}: {result:<6} {game.masked()}  misses: {''.join(game.misses)}")
        if game.is_over():
            break
    lines.append(f"You {'won' if game.won() else 'lost'}! The word was {game.secret}.")
    return lines


def main() -> None:
    game = WordGame(pick_word(WORDS, random.Random()))
    print(game.masked())
    while not game.is_over():
        try:
            result = game.guess(input("Letter: "))
        except ValueError as error:
            print(error)
            continue
        print(f"{result}: {game.masked()}  misses: {''.join(game.misses)}")
    print(f"You {'won' if game.won() else 'lost'}! The word was {game.secret}.")


if __name__ == "__main__":
    main()
```

**Tests:**

```python
# file: test_wordgame.py
import random

import pytest

from wordgame import WordGame, pick_word, play


def test_masked_hides_unguessed_letters():
    game = WordGame("level")
    game.guess("e")
    assert game.masked() == "_ e _ e _"


def test_guess_results():
    game = WordGame("cat")
    assert game.guess("a") == "hit"
    assert game.guess("z") == "miss"
    assert game.guess("A") == "repeat"


@pytest.mark.parametrize("bad", ["", "ab", "3", " "])
def test_guess_rejects_invalid_input(bad):
    with pytest.raises(ValueError):
        WordGame("cat").guess(bad)


def test_win_and_loss():
    winner = WordGame("ab")
    winner.guess("a")
    winner.guess("b")
    assert winner.won() and winner.is_over()

    loser = WordGame("ab", max_misses=2)
    loser.guess("x")
    loser.guess("y")
    assert loser.lost() and not loser.won()


def test_no_guesses_after_game_over():
    game = WordGame("a")
    game.guess("a")
    with pytest.raises(RuntimeError):
        game.guess("b")


def test_pick_word_is_repeatable_with_a_seed():
    words = ["one", "two", "three"]
    assert pick_word(words, random.Random(1)) == pick_word(words, random.Random(1))


def test_play_reports_a_win():
    assert play(WordGame("hi"), ["h", "i"])[-1] == "You won! The word was hi."
```

**Run it.** `play` shows a whole game without anyone typing:

```python
from wordgame import WordGame, play

for line in play(WordGame("python"), ["e", "o", "n", "t", "a", "p", "h", "y"]):
    print(line)
for line in play(WordGame("debugger", max_misses=3), ["e", "x", "q", "z"]):
    print(line)
```

Output:

```text
_ _ _ _ _ _
e: miss   _ _ _ _ _ _  misses: e
o: hit    _ _ _ _ o _  misses: e
n: hit    _ _ _ _ o n  misses: e
t: hit    _ _ t _ o n  misses: e
a: miss   _ _ t _ o n  misses: ea
p: hit    p _ t _ o n  misses: ea
h: hit    p _ t h o n  misses: ea
y: hit    p y t h o n  misses: ea
You won! The word was python.
_ _ _ _ _ _ _ _
e: hit    _ e _ _ _ _ e _  misses:
x: miss   _ e _ _ _ _ e _  misses: x
q: miss   _ e _ _ _ _ e _  misses: xq
z: miss   _ e _ _ _ _ e _  misses: xqz
You lost! The word was debugger.
```

To play for real, run `python wordgame.py` and type letters.

**Extensions.** Load the word list from a text file. Add difficulty levels that change the word length and the number of misses allowed. Keep a JSON file of wins and losses across games. Draw a simple picture with text that grows with each miss.

### 15.4 Running every test

With all three projects in one folder, a single command runs all 24 of their tests:

```console
$ python -m pytest -q
```

Output (the timing will differ):

```text
........................                                                 [100%]
24 passed in 0.05s
```

### 15.5 What the projects have in common

Look back at the three designs. They share a shape you can reuse for almost any program you write:

1. **Decompose first.** Each started from a list of steps or rules written in plain words.
2. **Pure core, thin shell.** The logic lives in functions and classes that take values and return values. `input`, `print`, files and randomness stay at the edges, in `main` or the conversation loop.
3. **Validate at the boundary.** Bad user input is caught where it enters, with clear messages, and the core can trust its data.
4. **Test the core.** Because the core is pure, every rule has a quick automated test, including the edge cases.
5. **Small, named pieces.** No function is long, and each name says what it does.

That shape scales. Larger programs add more layers and more modules, and the *Clean Code and Software Design* book shows how to organise them, but the habits are the ones in this chapter.

### Where to go next

You now have the fundamentals: you can design, write, test and debug complete small programs. Good next steps, in roughly this order:

1. **Build things you care about.** A script that renames your photos, a tracker for a hobby, a small game. Projects teach faster than exercises.
2. **Read other people’s code.** Browse the source of well-known projects and of the standard library (Python’s own modules are written in readable Python).
3. **Learn your tools.** Version control with Git, the command line and your editor’s debugger: the *Git, the Command Line and Developer Tools* book.
4. **Study data structures and algorithms**, to make programs fast and to reason about speed: the *Data Structures and Algorithms* book.
5. **Learn to design larger programs** that stay readable as they grow: the *Clean Code and Software Design* book.
6. **Look under the hood** at memory, processors and operating systems: the *How Computers Work, with C* book.

### Exercises

15.1 Extend the word frequency tool with a `--min-length` option, with tests for the new behaviour.

15.2 Add a `delete <number>` command to the to-do list, with tests for valid and invalid numbers.

15.3 Add a `hint()` method to `WordGame` that reveals one hidden letter at the cost of one miss. Write the tests first.

15.4 Design and build a fourth project of your own choosing: a quiz that reads questions from a JSON file, a budget tracker that reads a CSV of transactions, or a unit converter. Write down the requirements and the decomposition before writing any code, keep a pure core with tests, and keep `input` and `print` at the edges.

## Appendix A: Solutions to the exercises

These are model answers, not the only correct ones. If your solution is different, it may be just as good: check it against the same edge cases. Every code solution here was run, and most end with `assert` statements that check the answer, so a solution that runs silently has passed its own checks. Solutions that need keyboard input are written with a fixed value instead, with a comment showing where `input` would go.

### Chapter 1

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

### Chapter 2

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

### Chapter 3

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

### Chapter 4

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

### Chapter 5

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

### Chapter 6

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

### Chapter 7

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

### Chapter 8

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

### Chapter 9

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

### Chapter 10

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

### Chapter 11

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

### Chapter 12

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

### Chapter 13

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

### Chapter 14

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

### Chapter 15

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

## Appendix B: Glossary

The number after each entry is the section where the term is first explained.

| Term | Meaning |
| --- | --- |
| Accumulator | A variable that collects a result across loop iterations, such as a running total (5.5). |
| Algorithm | A precise, finite sequence of steps that solves a class of problems (1.2). |
| Aliasing | Two names referring to the same mutable object, so a change through one is visible through the other (7.3). |
| Argument | A value passed to a function when it is called (2.3, 6.1). |
| Assertion | An `assert` statement that stops the program if a condition is false; used to check your own assumptions (6.5). |
| Assignment | Attaching a name to a value with `=` (3.3). |
| Attribute | A value stored on an object, accessed with a dot: `account.balance` (11.2). |
| Base case | The case in which a recursive function returns without calling itself (6.7). |
| Block | A group of statements with the same indentation, belonging to an `if`, loop, function or class (4.2). |
| Boolean | A value that is `True` or `False` (3.7). |
| Breakpoint | A place where a debugger pauses a running program (14.4). |
| Bytes | Raw data as a sequence of numbers from 0 to 255; text is encoded into bytes for storage (8.8). |
| Class | A definition of a new type, bundling data and the methods that work on it (11.2). |
| Comment | Text after `#` that Python ignores, written for human readers (2.4). |
| Comprehension | A compact expression that builds a list, set or dictionary from a sequence (7.4). |
| Composition | Building objects from other objects: a “has-a” relationship (11.6). |
| Constant | A name, written in capitals by convention, whose value should not change (3.5). |
| CSV | Comma-separated values: a plain-text format for tables (9.4). |
| Dataclass | A class whose `__init__`, `__repr__` and `__eq__` are generated from typed fields by `@dataclass` (11.5). |
| Debugger | A tool that pauses a program and lets you inspect variables and step through lines (14.4). |
| Decomposition | Breaking a problem into smaller problems until each is easy (1.3). |
| Decorator | A line starting with `@` that wraps a function or class with extra behaviour, such as `@property` (11.4). |
| Dictionary | A collection that maps unique keys to values (7.6). |
| Docstring | A string just below a `def` or `class` line describing what it does (6.3). |
| Duck typing | Using any object that has the needed methods, regardless of its class (11.7). |
| Dunder method | A special method such as `__init__` or `__repr__` that hooks into Python’s built-in operations (11.3). |
| Edge case | An unusual input at the boundary of what is allowed, such as an empty list (1.2). |
| Encoding | A rule for turning text into bytes and back; UTF-8 is the standard (8.8). |
| Exception | An error raised while a program runs, which can be caught and handled (10.1). |
| Expression | Code that produces a value, such as `2 + 3` (2.4). |
| f-string | A string literal starting with `f` in which `{expressions}` are evaluated and inserted (3.9). |
| Fixture | A helper that pytest supplies to a test by parameter name, such as `tmp_path` (13.3). |
| Float | A number with a fractional part, stored approximately in binary (3.2). |
| Function | A named, reusable block of code that takes arguments and may return a value (6.1). |
| Immutable | Unable to be changed after creation, like strings and tuples (7.5, 8.1). |
| Index | The position of an item in a sequence, counting from 0 (7.1). |
| Inheritance | Creating a class from another, so it gets its methods: an “is-a” relationship (11.7). |
| Instance | One object created from a class (11.2). |
| Integer | A whole number; in Python, of unlimited size (3.2). |
| Iteration | One pass through the body of a loop (5.1). |
| JSON | JavaScript Object Notation: a text format for nested data (9.5). |
| Keyword argument | An argument passed by name, such as `people=3` (6.3). |
| List | An ordered, mutable sequence of values (7.1). |
| Logging | Recording messages about what a program does, at levels from DEBUG to CRITICAL (14.3). |
| Main guard | `if __name__ == "__main__":`, which runs code only when the file is run directly (12.3). |
| Method | A function that belongs to an object or class (11.1). |
| Module | A Python file whose contents other code can import (12.1). |
| Mutable | Able to be changed in place, like lists, dictionaries and sets (7.1). |
| None | The value meaning “no value” (3.8). |
| Package | A folder of modules, usually with an `__init__.py` (12.4). |
| Parameter | A variable in a function definition that receives an argument (6.1). |
| Path | The location of a file or folder; represented by `pathlib.Path` (9.3). |
| pip | Python’s package installer, run as `python -m pip` (12.5). |
| Polymorphism | Using one interface for objects of different types, each behaving in its own way (11.7). |
| Property | A method accessed like an attribute, used to compute values or enforce rules (11.4). |
| Pseudocode | An informal, code-like description of an algorithm (1.4). |
| Pure function | A function whose result depends only on its arguments and which changes nothing else (6.5). |
| Recursion | A function calling itself on a smaller version of the problem (6.7). |
| Regression | A bug that breaks something which used to work (13.1). |
| REPL | The interactive interpreter: read, evaluate, print, loop (2.2). |
| Return value | The value a function sends back to its caller with `return` (6.2). |
| Scope | The region of a program where a name is visible; local or global (6.4). |
| Set | An unordered collection of unique values (7.8). |
| Slice | Part of a sequence selected with `[start:stop:step]`, stop excluded (7.1). |
| Standard library | The modules that come with Python (12.2). |
| Statement | An instruction that does something, such as an assignment or an `if` (2.4). |
| String | A sequence of characters: text (2.3, 8.1). |
| Syntax error | Code that is not valid Python, reported before the program runs (2.7, 10.1). |
| Test-driven development | Writing a failing test before the code that makes it pass (13.7). |
| Traceback | Python’s report of an unhandled exception, listing the active function calls (2.7, 10.2). |
| Truthy, falsy | Whether a value counts as true or false in a condition (3.7). |
| Tuple | An ordered, immutable sequence (7.5). |
| Type | The kind of a value, which decides what operations it supports (3.1). |
| Type hint | An annotation such as `: int` documenting the intended type of a name (3.10). |
| Unicode | The standard that gives every character in every writing system a number (8.8). |
| Variable | A name that refers to a value (3.3). |
| Virtual environment | A private folder of installed packages for one project (12.6). |

## Appendix C: References

Every web page below was opened and checked on 2026-12-21. Book details were checked against publisher or library catalogue listings on the same day.

### Official Python documentation

1. Python Software Foundation. [The Python Tutorial](https://docs.python.org/3/tutorial/). The official introduction; read it alongside Chapters 2 to 12.
2. Python Software Foundation. [Floating-Point Arithmetic: Issues and Limitations](https://docs.python.org/3/tutorial/floatingpoint.html). Why `0.1 + 0.2 != 0.3` (Section 3.2).
3. Python Software Foundation. [More Control Flow Tools](https://docs.python.org/3/tutorial/controlflow.html), including `match` statements (Section 4.8).
4. Python Software Foundation. [The Python Standard Library](https://docs.python.org/3/library/index.html) (Chapter 12), including [String Methods](https://docs.python.org/3/library/stdtypes.html#string-methods) and the [Format Specification Mini-Language](https://docs.python.org/3/library/string.html#formatspec) (Chapter 8), [csv](https://docs.python.org/3/library/csv.html) (Chapter 9), [Built-in Exceptions](https://docs.python.org/3/library/exceptions.html) (Chapter 10), [dataclasses](https://docs.python.org/3/library/dataclasses.html) (Chapter 11) and [pdb](https://docs.python.org/3/library/pdb.html) (Chapter 14).
5. Python Software Foundation. [Data model](https://docs.python.org/3/reference/datamodel.html), in The Python Language Reference. Special methods (Section 11.3).
6. Python Software Foundation. [Logging HOWTO](https://docs.python.org/3/howto/logging.html) (Section 14.3).
7. van Kemenade, H. (ed.). [What’s New in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html). Release date (9 October 2026) and the UTF-8 default.
8. Python Packaging Authority. [Python Packaging User Guide](https://packaging.python.org/). Installing packages and virtual environments (Sections 12.5 and 12.6).
9. [The Python Package Index (PyPI)](https://pypi.org/).

### Python Enhancement Proposals

10. van Rossum, G., Warsaw, B. and Coghlan, A. [PEP 8: Style Guide for Python Code](https://peps.python.org/pep-0008/) (Section 2.8).
11. Goodger, D. and van Rossum, G. [PEP 257: Docstring Conventions](https://peps.python.org/pep-0257/) (Section 6.3).
12. van Rossum, G., Lehtosalo, J. and Langa, Ł. [PEP 484: Type Hints](https://peps.python.org/pep-0484/) (Section 3.10).
13. Moisset, D. F. [PEP 636: Structural Pattern Matching: Tutorial](https://peps.python.org/pep-0636/) (Section 4.8).
14. Inada, N. [PEP 686: Make UTF-8 mode default](https://peps.python.org/pep-0686/) (Section 8.8).

### Tools

15. pytest developers. [pytest documentation](https://docs.pytest.org/) (Chapter 13).
16. Batchelder, N. [Coverage.py documentation](https://coverage.readthedocs.io/) (Section 13.5).

### Books

17. Pólya, G. (1945). *How to Solve It: A New Aspect of Mathematical Method*. Princeton University Press. The four-step problem-solving method (Section 1.6).
18. Felleisen, M., Findler, R. B., Flatt, M. and Krishnamurthi, S. (2018). *How to Design Programs*, 2nd edition. MIT Press. Free online at [htdp.org](https://htdp.org/). The design recipe (Section 6.5).
19. Downey, A. B. (2024). *Think Python: How to Think Like a Computer Scientist*, 3rd edition. O’Reilly Media. Free online at [allendowney.github.io/ThinkPython](https://allendowney.github.io/ThinkPython/). A good second introduction.
20. Sweigart, A. (2025). *Automate the Boring Stuff with Python*, 3rd edition. No Starch Press. Practical projects for everyday tasks, a natural next step after this book.
21. Beck, K. (2002). *Test-Driven Development: By Example*. Addison-Wesley (Section 13.7).
22. Thomas, D. and Hunt, A. (2019). *The Pragmatic Programmer: Your Journey to Mastery*, 20th anniversary edition. Addison-Wesley. First edition 1999. Source of “rubber duck debugging” (Section 14.5).
23. Dickens, C. (1859). *A Tale of Two Cities*. Public domain; [Project Gutenberg eBook 98](https://www.gutenberg.org/ebooks/98). Sample text for Section 15.1.

### Standards and guidance

24. IEEE (2019). *IEEE Standard for Floating-Point Arithmetic* (IEEE 754-2019). The binary number format behind Python’s `float` (Section 3.2).
25. National Institute of Standards and Technology (2025). [*Digital Identity Guidelines: Authentication and Authenticator Management*](https://pages.nist.gov/800-63-4/sp800-63b.html), NIST SP 800-63B-4, July 2025. Password length and composition guidance (Section 8.7).

## Appendix D: How the code was checked

Every code listing in this book was extracted from the finished text and checked automatically on 2026-12-21, using Python 3.13.18 and pytest 9.1.1 on Linux. All checks passed.

| Kind of listing | How it was checked | Count |
| --- | --- | --- |
| Python programs | run as a script, each chapter in its own fresh folder, in book order | 152 |
| Module and test files (first line `# file: ...`) | saved to disk, then imported by later listings or run by pytest | 23 |
| Terminal commands | run in the same folder (`python wordfreq.py ...`, `python -m pytest -q`) | 7 |
| Printed output marked **Output** | compared character for character with what the program printed | 115 |
| Listings meant to fail (comment `# raises ...`) | checked to stop with exactly the named exception | 7 |

Some listings were deliberately not run by the automatic check:

- **Interactive or installing commands:** `pip install`, creating a virtual environment, and the `breakpoint()` example, which waits for a person at the debugger prompt (4 terminal listings, 1 Python listing).
- **Exercise code with bugs for you to find** in Exercises 14.1 and 14.2 (2 listings). Their fixed versions in Appendix A were run.
- **Fragments that extend earlier code** in the solutions to Exercises 11.4, 15.1, 15.2 and 15.3 (4 listings). Each was tested by adding it to the code it extends (the shapes listing of Section 11.7 and the Chapter 15 project files) and running that code and its tests.

Programs that read keyboard input were run with typed answers supplied automatically: the sample runs printed after them show what a person would see. Output that changes from run to run, such as memory addresses and test timings, is described in the text rather than compared.

The printed results should be the same on Python 3.10 to 3.15, although tracebacks are laid out slightly differently in older versions. Two things can differ on your computer: file paths print with backslashes on Windows, and pytest reports its own version and timings. The numbers produced by `random` with a fixed seed are the same on every platform for these versions of Python.
