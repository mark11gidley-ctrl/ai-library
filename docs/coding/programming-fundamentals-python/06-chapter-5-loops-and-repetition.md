# Chapter 5: Loops and repetition


Computers are valuable because they repeat work tirelessly and exactly. A **loop** runs a block of code many times. This chapter covers Python’s two loops, `while` and `for`, the patterns programmers use them for, and how to control them with `break` and `continue`.

## 5.1 The while loop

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

## 5.2 Worked example: a guessing game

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

## 5.3 The for loop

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

## 5.4 Counting with range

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

## 5.5 Loop patterns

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

## 5.6 enumerate and zip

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

## 5.7 break, continue and else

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

## 5.8 Nested loops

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

## 5.9 Worked example: FizzBuzz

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

## Common mistakes

- **Off-by-one errors:** `range(1, 10)` stops at 9. To include 10, write `range(1, 11)`.
- **Infinite while loops:** the condition never becomes false because nothing in the body changes it.
- **Changing a list while looping over it:** removing items as you go skips items. Build a new list instead (Chapter 7).
- **Resetting an accumulator inside the loop:** `total = 0` must come before the loop, not inside it.
- **Wrong indentation:** a line meant to run once after the loop is indented into it, and runs every time.

## Summary

- `while` repeats while a condition holds; use it when the number of repeats is unknown.
- `for` visits each item of a sequence; `range` produces numbers, with the stop value excluded.
- Accumulate, count and find-the-best are the core loop patterns.
- `enumerate` gives positions, `zip` walks sequences together.
- `break` leaves a loop, `continue` skips to the next item, and a loop’s `else` runs when no `break` happened.

## Exercises

5.1 Print the even numbers from 2 to 20 inclusive, first with a `while` loop and then with `for` and `range`.

5.2 Write a program that adds up the numbers from 1 to 100 with a loop. Check your answer with the formula n(n + 1)/2.

5.3 Given `words = ["sky", "ocean", "tree", "mountain", "ant"]`, print the longest word without using `max`.

5.4 Print a right-angled triangle of stars five rows high: one star on the first row, two on the second, and so on.

5.5 Improve the prime test in Section 5.7 so it only tries divisors up to the square root of `n`. Use it to print every prime below 50.
