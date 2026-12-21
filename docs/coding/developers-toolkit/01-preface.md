# Preface


This book teaches the tools a working developer uses every day around the code itself: the terminal and shell, Git and GitHub, editors, debuggers, profilers, package managers, build tools, containers and continuous integration. Programming languages change every few years. These tools change slowly, and the habits you build with them will serve you for a whole career.

## Who it is for

It is written for three readers. Beginners who can write a little code but freeze at a black terminal window. Self-taught developers who use Git through a few memorised commands and panic when something goes wrong. And experienced programmers who want a clean reference that fills the gaps. You need no prior command-line experience. You should be able to read a short Python script.

## Where it sits in the series

This is one of five companion books on general programming in this library. The book on programming fundamentals with Python teaches the language itself. The book on data structures and algorithms covers how to organise data and reason about speed. The book on clean code and software design covers how to structure programs that stay maintainable. The book on how computers work, using C, explains memory, compilation and the operating system from the bottom up. This book is the workshop that ties them together: where you type, how you save and share your work, and how you build, test and ship it. Where a topic belongs to another volume, the text points you there instead of repeating it.

## How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. The command line | 1 to 4 | Move around any system, handle files and processes, chain tools with pipes, and automate work with scripts |
| II. Version control | 5 to 8 | Track every change with Git, branch and merge safely, recover from mistakes, and collaborate through GitHub |
| III. The workbench | 9 to 12 | Set up an editor, find bugs with a debugger, measure speed with a profiler, manage dependencies and build projects |
| IV. Shipping | 13 to 15 | Package software in containers, test it automatically on every push, and publish it |

Read Parts I and II in order, because later chapters assume them. Parts III and IV can be read in any order. Chapter 15 is a capstone that builds one small project from an empty folder to a tested, containerised, automatically published release, using every tool in the book.

## Three operating systems

Most professional development happens on Linux and macOS, and most servers, containers and CI machines run Linux. The examples therefore use a POSIX shell (bash or zsh) by default. Windows readers have two good options. The first is the Windows Subsystem for Linux (WSL), which runs a real Linux distribution inside Windows and lets you follow every example exactly. The second is PowerShell, Windows' own modern shell. Each chapter in Part I shows the PowerShell equivalent of the important commands, and Appendix A has a side-by-side table.

## How the examples were tested

Every command and program in this book that can run on a single Linux machine was executed while the book was written, on 21 December 2026, in a sandbox running Ubuntu 24.04 with bash 5.2, Git 2.43, GNU Make 4.3, CMake 3.28, GCC 13.3, GDB 15.1, Valgrind 3.22, Python 3.13, uv 0.11, Node 22 with npm 10, Docker Engine 29.10 and the GitHub CLI 2.89. Outputs shown in the text are the real outputs from that run, trimmed only where marked with `...`. A few things could not be run there: macOS-only and Windows-only commands, graphical editors, and anything that needs a GitHub account or a remote server, such as pushing, opening a pull request or a live GitHub Actions run. Those examples are marked **not run** and follow the official documentation as of December 2026. Appendix E lists exactly what was run and what was not.

## Conventions

- `$ command` is something you type in a POSIX shell. Do not type the `$`.
- `PS> command` is something you type in PowerShell.
- Lines without a prompt are output.
- `# comment` explains a line and is ignored by the shell.
- Names in angle brackets, like `<branch>`, are placeholders you replace.

## A note on safety

A terminal does exactly what you tell it, immediately, without an undo button. A few commands in this book can delete files, rewrite shared history or expose secrets. Each one is flagged where it appears. Practise in a throwaway folder, keep your work in Git, and read a command before you press Enter, especially one copied from the internet.
