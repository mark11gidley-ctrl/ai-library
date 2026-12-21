# Preface


This book teaches you to program. By the last chapter you will be able to take a small problem, design a solution, write it in Python, test it, find and fix its bugs, and ship it as a working program. It assumes no prior experience with code, only patience and a willingness to type things in and see what happens.

It is the first book in the Coding section of this library. The other four books build on it: *Data Structures and Algorithms* goes deeper into how to organise data and reason about speed, *Clean Code and Software Design* covers how to keep larger programs readable as they grow, *Git, the Command Line and Developer Tools* covers the tools professionals use every day, and *How Computers Work, with C* goes down to memory, the processor and the operating system. This book stays with the core skills those books take for granted.

## Who it is for

It is written for three kinds of reader:

1. **Complete beginners** who want a careful, honest path from zero to writing real programs.
2. **People who have copied code** from tutorials or AI assistants but cannot yet write, read or fix it on their own.
3. **Specialists in other fields** (science, finance, design, games, AI) who need programming as a working tool.

## Why Python

Python is a good first language for four reasons. Its syntax is short and close to plain English, so you spend your effort on ideas rather than punctuation. It runs on every major operating system for free. Its standard library covers files, dates, text, data formats and testing without extra installs. And it is used for real work in web services, data science, AI, automation, scientific computing and game tools, so nothing you learn here is a toy.

Almost everything in this book transfers to other languages. Variables, conditions, loops, functions, collections, errors, objects, modules, tests and debugging exist in JavaScript, C#, Java, Rust, Go and C in some form. Learn them well once and the next language is mostly new spelling.

## How the book is organised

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

## How to use the code

Type the examples in yourself rather than copying them. Typing forces you to read each character, and the small mistakes you make while typing teach you to read error messages, which is half of programming.

Every code example was run before publication. On 2026-12-21 every code listing in this book was extracted from the finished text and checked automatically with Python 3.13.18 and pytest 9.1.1 on Linux, and all the checks passed. Where a listing is followed by a block marked **Output**, the printed output was compared character for character with what the program actually printed. Listings that are meant to fail, to show you an error, were checked to fail with the error the text names. Appendix D lists exactly what was run, including the few listings, such as installation commands, that were checked another way.

The code uses only the standard library, except for Chapter 13, which installs **pytest** (`python -m pip install pytest`). It works on Python 3.10 and later. Python 3.15, released on 9 October 2026, is the newest version as this book is written, and everything here runs on it unchanged.

## A note on AI coding assistants

In 2026 many people write code with the help of AI assistants. They are useful, and you will probably use them. They do not remove the need for this book. An assistant produces code quickly, but you still have to know what to ask for, read what it gives you, judge whether it is correct, test it and fix it when it is not. Those are exactly the skills taught here. A sensible rule while you learn: write each exercise yourself first, and only then compare your answer with an assistant’s or with Appendix A.
