# Chapter 2: Setting up and your first programs


This chapter gets Python running on your computer and shows the two ways to use it: typing into the interactive interpreter, and writing programs in files. By the end you will have written programs that print text, do arithmetic and ask the user for input.

## 2.1 Installing Python

Get Python from the official site, [python.org/downloads](https://www.python.org/downloads/). Install the newest stable release; as this book was written that was Python 3.15.

- **Windows:** run the installer. On the first screen tick **Add python.exe to PATH**, then choose Install Now. Open a new terminal (search for “Terminal” or “Command Prompt”) and type `py --version`.
- **macOS:** run the installer package from python.org. Open the Terminal app and type `python3 --version`.
- **Linux:** Python 3 is usually installed already. Type `python3 --version`. Use your distribution’s package manager or python.org for a newer version.

If the command prints a version number such as `Python 3.15.3`, you are ready. In this book, commands are written as `python`. On macOS and Linux type `python3`, and on Windows type `py` if `python` does not work.

You also need a **code editor**, a program for editing plain text with help for programmers. Good free choices are Visual Studio Code with its Python extension, PyCharm Community Edition, and IDLE, the simple editor that comes with Python. Any of them is fine. Do not use a word processor such as Word: it adds invisible formatting that Python cannot read.

## 2.2 The interactive interpreter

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

## 2.3 Your first program file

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

## 2.4 Statements, expressions and comments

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

## 2.5 Arithmetic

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

## 2.6 Input from the user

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

## 2.7 Reading an error message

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

## 2.8 Style from the start

Python has an official style guide, [PEP 8](https://peps.python.org/pep-0008/). You do not need to memorise it, but follow its main points from day one, because readable code is easier to fix:

- Indent with four spaces.
- Put spaces around operators: `total = price * quantity`, not `total=price*quantity`.
- Use lower-case names with underscores: `first_name`, not `FirstName` or `fn`.
- Keep lines under about 80 characters.

The *Clean Code and Software Design* book in this series goes much further. For now, aim for code a stranger could read aloud.

## Common mistakes

- Typing `python hello.py` inside the REPL instead of in the terminal. If you see `>>>`, type `exit()` first.
- Saving the file with a `.txt` extension, or with “smart quotes” from a word processor.
- Forgetting that `input` returns a string, then trying to add it to a number.
- Reading only the top line of a traceback. The useful message is at the bottom.

## Summary

- Install Python from python.org and use a real code editor.
- Use the REPL for experiments and `.py` files for programs.
- `print` shows values, `input` reads a line as a string, `int` and `float` convert strings to numbers.
- Read tracebacks from the bottom up.

## Exercises

2.1 Use the REPL to calculate how many minutes there are in a leap year.

2.2 Write a program that prints your name, then a line of 30 equals signs, then a short sentence about why you are learning to program.

2.3 Write a program that asks for a number of minutes and prints how many whole hours and leftover minutes that is. For 135 it should print `2 hours and 15 minutes`.

2.4 Predict the output of `print(10 / 4, 10 // 4, 10 % 4, -10 // 4)`, then check it in the REPL.

2.5 The following line has an error. Predict which kind before running it, then fix it: `print("I am " + 30 + " years old")`.
