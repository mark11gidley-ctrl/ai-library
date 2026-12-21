# Appendix B: Glossary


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
