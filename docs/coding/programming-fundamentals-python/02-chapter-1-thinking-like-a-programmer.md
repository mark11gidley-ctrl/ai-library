# Chapter 1: Thinking like a programmer


Programming is the skill of turning a vague goal into exact steps a computer can follow. The typing is the easy part. This chapter teaches the thinking: how to understand a problem, break it into pieces, describe a solution precisely, and check it before and after you write code.

## 1.1 What a program is

A **program** is a sequence of instructions that a computer carries out exactly as written. The computer does not guess what you meant, fill in missing steps or notice that an instruction is silly. That literalness is what makes computers reliable, and it is why programming feels hard at first: you must say everything.

Every program, from a calculator to a game engine, does three things:

1. **Input:** it gets data, from the keyboard, a file, a network, a sensor or another program.
2. **Processing:** it transforms that data by calculating, comparing, sorting, searching or combining.
3. **Output:** it produces a result, on the screen, in a file, as a sound, as a message to another program.

When you meet a new problem, name these three parts first. “Work out how much each person owes after dinner” becomes: input is the bill total, the tip percentage and the number of people; processing is adding the tip and dividing; output is the amount per person.

## 1.2 Algorithms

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

## 1.3 Decomposition

Large problems are solved by breaking them into smaller ones until each piece is easy. This is **decomposition**, and it is the most important habit in this book.

Say you want a program that reports the most common words in a novel. That sounds big. Break it down:

1. Read the text of the novel from a file.
2. Split the text into words.
3. Clean each word: lower case, strip punctuation.
4. Count how many times each word appears.
5. Sort the words by count.
6. Print the top ten.

Each step is small, and each will become a few lines of code or one function. You will build exactly this program in Chapter 15.

## 1.4 Pseudocode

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

## 1.5 Tracing by hand

Before you trust an algorithm, **trace** it: play the computer and follow each step with a pencil, writing down every value as it changes. Here is a trace of `largest([3, 9, 4])`:

| Step | item | item > best? | best |
| --- | --- | --- | --- |
| start | none | none | 3 |
| 1 | 9 | yes | 9 |
| 2 | 4 | no | 9 |
| end | none | none | 9 (returned) |

Tracing feels slow. It is far faster than debugging a program you do not understand. Professional programmers still trace tricky code on paper or in their head every day.

## 1.6 The problem-solving loop

The mathematician George Pólya described problem solving in four steps in *How to Solve It* (1945). They map directly onto programming:

1. **Understand the problem.** What are the inputs and outputs? What are the edge cases? Can you work an example by hand?
2. **Devise a plan.** Decompose it. Write pseudocode. Have you solved a similar problem before?
3. **Carry out the plan.** Write the code, one small piece at a time, running it after each piece.
4. **Look back.** Test it, including the edges. Is it correct? Is it clear? Could it be simpler?

The most common beginner mistake is to skip step 1 and start typing. If you cannot work an example by hand, you are not ready to write the code.

## 1.7 Worked example: splitting a bill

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

## 1.8 Reading code is a skill too

You will read far more code than you write: examples, library documentation, colleagues’ work and code from AI assistants. Read code the way you trace it, line by line, asking “what is the value of each name now?”. When you meet a line you do not understand, run a tiny experiment to find out. Python makes experiments cheap, as the next chapter shows.

## Common mistakes

- Starting to type before you can solve one example by hand.
- Testing only the “happy path” and forgetting empty, zero, negative and very large inputs.
- Writing the whole program before running any of it. Write a few lines, run them, then write a few more.
- Assuming the computer will understand what you meant rather than what you wrote.

## Summary

- A program takes input, processes it and produces output.
- An algorithm is a precise, finite, correct and general sequence of steps.
- Decompose big problems into small ones; write pseudocode; trace by hand.
- Follow Pólya’s loop: understand, plan, carry out, look back.

## Exercises

1.1 Write the input, processing and output for a program that converts a temperature from Celsius to Fahrenheit.

1.2 Write an algorithm in plain English that finds the **smallest** number in a list. Include the empty-list case.

1.3 Trace the `largest` function by hand for the list `[4, 4, 1, 8, 8]`. Make a table like the one in Section 1.5.

1.4 Decompose this problem into at least five steps: “Given a file of exam scores, one per line, print the average, the highest score and how many students passed (scored 50 or more).”

1.5 Write pseudocode for an algorithm that decides whether a year is a leap year. The rule: a year is a leap year if it is divisible by 4, except years divisible by 100, which are leap years only if they are also divisible by 400. Check your pseudocode against 1900, 2000, 2024 and 2026.
