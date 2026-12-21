# Preface


This book teaches the data structures and algorithms that working programmers use every week, and the reasoning that lets you pick the right one. Every structure is built from scratch in Python, analysed for its cost, and compared with what Python already gives you, so you learn both how it works and when to reach for the library version.

## Who this book is for

You should be able to write small Python programs: functions, loops, lists, dictionaries and classes. If you are not there yet, start with the companion book on programming fundamentals with Python, then come back. No mathematics beyond school algebra is assumed; the few ideas you need, such as logarithms and simple sums, are explained where they first appear.

The book suits three kinds of reader:

- **Self-taught programmers** who can build things but want the foundations that a computer science degree covers.
- **Students** taking a first algorithms course who want a second explanation with runnable code.
- **Job seekers** preparing for technical interviews. Chapter 15 is written for you, and every chapter’s exercises include interview-style problems.

## How the book is organised

The chapters build on each other, so read them in order the first time.

1. **Foundations (Chapters 1 and 6):** how to measure an algorithm’s cost, and how to think recursively.
2. **Linear structures (Chapters 2 to 5):** arrays and strings, linked lists, stacks and queues, and hash tables.
3. **Hierarchies (Chapters 7 and 8):** trees, binary search trees, heaps, tries and balanced trees.
4. **Core algorithms (Chapters 9 and 10):** sorting, searching, and divide and conquer.
5. **Graphs (Chapters 11 and 12):** how to represent networks and find paths, orderings and spanning trees.
6. **Design techniques (Chapters 13 and 14):** greedy algorithms and dynamic programming.
7. **Putting it to work (Chapter 15):** a method for solving unfamiliar problems, and how to perform in a coding interview.

Each chapter follows the same pattern: the idea and when to use it, an implementation, a cost analysis, worked examples, what Python provides, common mistakes, and graded exercises. Full solutions are in Appendix A. Appendix B is a one-page cheat sheet of costs, Appendix C is a glossary, and Appendix D lists the textbooks, papers and documentation the book draws on.

Exercises carry a difficulty level.

- **Level 1:** a direct application of the chapter. A few minutes.
- **Level 2:** needs a small idea of your own. Typical interview difficulty.
- **Level 3:** a real design or proof problem. Expect to spend time on it.

Try every exercise before reading its solution. The struggle is where the learning happens.

## Conventions

Code is Python 3, tested with Python 3.13. It uses type hints where they help a reader and leaves them out where they would only add noise. Examples end with `assert` lines that state what the code returns, so each example documents and checks itself. When an idea reads more clearly without Python’s details, it appears as pseudocode in a plain text block.

Costs are written in Big-O notation, explained in Chapter 1. Unless a section says otherwise, n is the number of items, logarithms are base 2, and “time” means the number of basic steps, not seconds.

## How the code was checked

Every Python block in this book was extracted from the manuscript and run, in order, with Python 3.13.18 before publication. Each chapter’s blocks share one namespace, just as they would if you typed them into one file, and every block passed. Appendix E describes the test harness and lists how many blocks each chapter contains. Pseudocode blocks are not runnable and were checked by hand.

## The Coding series

This book is one of five general programming books in the same library. The others cover programming fundamentals with Python, clean code and software design, Git and the command line and developer tools, and how computers work through the C language. Where a topic belongs to one of them, such as memory layout or testing practice, this book gives a short pointer instead of repeating it.
