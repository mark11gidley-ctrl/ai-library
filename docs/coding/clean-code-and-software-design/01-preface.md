# Preface


This book teaches you to write code that other people, and your future self, can read, test and change safely. It covers the craft at three scales: the line and the function, the module and the class, and the system. Each chapter shows working code before and after a change, explains why the change helps, and ends with exercises.

## Who it is for

It is for programmers who can already make things work and now want them to stay working as they grow. You should be comfortable writing Python functions, classes and modules. If you are not there yet, start with the programming fundamentals book in this Coding series and come back. Students, self-taught developers, researchers whose scripts have turned into software, and engineers joining a team with a large codebase will all find their problems here.

## What “clean” means in this book

Clean code is not a style or a set of rules to obey. It is code whose cost of change stays low. Every chapter returns to four habits that keep it low.

1. **Write for the reader.** Code is read many more times than it is written. Names, structure and comments exist to make the next reading fast and correct (Chapters 2 to 4 and 14).
2. **Make change safe before you make it.** Tests are what let you change code with confidence. Without them, every edit is a gamble (Chapters 6 to 8).
3. **Manage dependencies on purpose.** Most design advice, from SOLID to layered architecture, is advice about which code may know about which other code (Chapters 9 to 12).
4. **Improve in small steps.** Large rewrites usually fail. Small, reversible, reviewed changes add up (Chapters 8, 13 and 15).

The book treats rules of thumb as rules of thumb. When well-known authors disagree, for example on how short a function should be, the text says so and gives you the trade-off rather than a verdict.

## How the book is organised

- **Part I, Code that reads well (Chapters 1 to 5):** what good code is, naming, functions, modules and classes, and error handling.
- **Part II, Code you can change safely (Chapters 6 to 8):** unit testing, integration testing and test-driven development, and refactoring.
- **Part III, Design (Chapters 9 to 12):** design principles, design patterns, architecture and API design.
- **Part IV, Working with people and large codebases (Chapters 13 to 15):** code review, documentation, and legacy and large codebases.
- **Appendices:** review checklists, answers to selected exercises, a glossary, references and notes on how the code was checked.

Read Part I and Part II in order. After that, chapters stand alone, and you can jump to whatever your current project needs.

## How to use the code

The examples are in Python unless a point is clearer in another language. A few short examples use TypeScript, Java and Go to show how the same idea looks with a different type system. Every Python example uses only the standard library, pytest and Hypothesis, so it runs offline. Install the two libraries with `pip install pytest hypothesis`.

Every code block in this book was executed. Python blocks ran under Python 3.13.18 with pytest 9.1.1 and Hypothesis 6.177.1 on 2026-12-21. TypeScript blocks ran under Node.js 22.24 with type stripping, Java blocks under the JDK's single-file launcher and Go blocks under Go 1.27.5. Examples end in `assert` statements or are pytest test files, so “it ran” means its checks passed. A few blocks are deliberately incomplete, such as a fragment of a larger file. Each of those starts with the comment `# not run`. Appendix E lists the counts.

## Where this book sits in the series

This is the third of five general coding books. The others cover programming fundamentals with Python; data structures and algorithms; Git, the command line and developer tools; and how computers work, taught with C. This book assumes the fundamentals, and points to the others where they go deeper: to the algorithms book on performance, to the tools book on version control and continuous integration, and to the C book on memory and what happens under the interpreter.

## A note on sources

The ideas here come from decades of practice and a smaller body of research. Appendix D lists every book, paper and standard cited, with links. Where a claim rests on one author's experience rather than on evidence, the text says so.
