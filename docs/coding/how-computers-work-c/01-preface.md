# Preface


Every program you write, in any language, ends up as bits in memory, instructions on a processor, and requests to an operating system. This book shows you that machinery directly, using C, the language that sits closest to it while still being readable.

## Who this book is for

This book is for programmers who can already write small programs in some language and want to know what happens underneath. If you have worked through the companion book *Programming Fundamentals with Python*, you are ready. No prior C is assumed: Chapters 2 to 4 teach the language as we go.

It is also for AI practitioners who keep meeting systems ideas in the other books of this library. Caches, memory bandwidth, threads and system calls decide how fast a model trains or serves, and they are much easier to reason about once you have touched them yourself.

## What you will learn

The chapters follow a path from the smallest unit of data up to programs that talk across a network.

| Part | Chapters | Question it answers |
| --- | --- | --- |
| Data | 1 | How are numbers and text stored as bits? |
| The C language | 2 to 4 | How do I write, build and reason about C programs? |
| Memory | 5 to 6 | Where does data live, and how do programs break it? |
| The processor | 7 to 8 | What does the CPU actually execute, and why does memory speed matter so much? |
| Building programs | 9 | How does source code become a running process? |
| The operating system | 10 to 12 | How do processes, files and threads work? |
| The outside world | 13 | How do programs talk over a network? |
| Speed | 14 | How do I measure and improve performance? |

## How to use this book

Read the chapters in order the first time; each one leans on the ones before. Type the examples in rather than copying them, change them, and break them on purpose. Each chapter ends with exercises graded from straightforward to open-ended, and Appendix B gives hints for selected ones.

You need a Unix-like system with a C compiler. Linux is the reference platform. macOS works for nearly everything except a few Linux-specific tools in Chapters 6, 9 and 10. On Windows, use the Windows Subsystem for Linux (WSL). Install GCC or Clang, Make, GDB and Valgrind through your package manager, for example `sudo apt install build-essential gdb valgrind strace` on Debian or Ubuntu.

## How the examples were tested

Every C program in this book was compiled and run before publication, on x86-64 Linux (Ubuntu 24.04) with GCC 13.3 and, where noted, Clang 18.1. Unless a listing says otherwise, programs were built with:

```bash
gcc -std=c17 -Wall -Wextra -O2 -o prog prog.c
```

The output shown under each listing is the real output of that run, pasted in by script rather than retyped. Where output depends on the machine, such as memory addresses or timings, the text says so; your numbers will differ but the pattern should hold. Appendix C lists every program and how it was checked.

## Companion books

This book is one of five general programming books in this library. To keep overlap small it points to the others rather than repeating them:

- *Programming Fundamentals with Python* covers variables, control flow, functions and problem solving from scratch.
- *Data Structures and Algorithms* covers lists, trees, hash tables, graphs and complexity analysis in depth. Here we only build the data structures needed to explain memory.
- *Clean Code and Software Design* covers naming, testing, modules and design. We follow its advice in our listings but do not teach it.
- *Git, the Command Line and Developer Tools* covers the shell, Git, editors and debuggers. Chapter 6 uses a debugger and sanitizers; that book covers the wider toolset.

For the hardware that runs modern AI, see *AI Hardware and On-Device AI* in the AI section of this library, which builds on Chapters 7, 8 and 14.
