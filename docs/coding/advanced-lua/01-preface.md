# Preface


*The Lua Handbook* taught you to write Lua well and to put it to work in games, tools and mods. This book is its sequel. It opens the machine: how Lua represents values, how tables and closures are laid out, what the virtual machine executes, how the garbage collector decides what to free, and how all of that shapes the speed and safety of the programs you write. Then it uses that knowledge to do the hard things well: profile and tune real code, use LuaJIT and its FFI, embed Lua in a C host that survives errors and hostile scripts, build sandboxes and domain-specific languages, and organise a large Lua codebase.

## What this book assumes

You have read *The Lua Handbook*, or you know the same ground: tables, metatables, closures, coroutines, modules, error handling, the standard library and a first taste of the C API. You can read C. *How Computers Work: A Practical Guide Through C* in this library covers the C this book uses.

Where the Handbook introduced a topic, this book starts where it stopped. The Handbook's Chapter 13 showed how to read a `luac -l` listing and measure memory; Chapter 4 here teaches the instruction set and what the compiler does with your code. The Handbook's Chapter 14 built a C module and a userdata type; Chapters 9 and 10 here cover error handling across the C boundary, coroutines and yields in C, memory limits, hot reloading and a host architecture that holds up in production. The Handbook's Chapter 16 built a mod loader with a restricted environment; Chapter 11 here takes sandboxing to the level a public mod platform needs, including instruction and memory budgets and a threat model.

## Which Lua

The current release is **Lua 5.5**. Version 5.5.0 shipped on 22 December 2025 and 5.5.1, the latest patch release, on 3 August 2026. Lua 5.4 reached its last release, 5.4.9, on 25 August 2026, and much software you will meet still embeds it. LuaJIT 2.1 remains the fastest Lua implementation and implements Lua 5.1 plus extensions. This book teaches Lua 5.5, marks every difference from 5.4, and gives LuaJIT two chapters of its own. Chapter 17 is a field guide to the differences between all of these.

Internals change between versions. When this book describes how something works inside, it describes Lua 5.5 (from the 5.5.1 source) unless it says otherwise, and it points out where 5.4 does it differently.

## How the examples were checked

Every Lua listing that can run in a plain interpreter, in every chapter and in the exercise solutions, was run while the book was written, and every `Output:` box shows what the interpreter printed. The interpreters were:

- **Lua 5.5**, the runtime bundled in the lupa 2.9 package;
- **Lua 5.4.6**, the standalone interpreter, and `luac` 5.4.6 for bytecode listings;
- **LuaJIT 2.1** (build 2.1.1703358377) for Chapters 7 and 8 and wherever a listing says so;
- **Lua 5.1.5** for the portability examples in Chapter 17.

Most listings ran on both 5.5 and 5.4. Where the two printed different output, the box is labelled with the version it shows, and the text explains the difference. Timings and memory figures came from one ordinary cloud machine (x86-64, Linux); yours will differ, but the ratios between them are what matter.

The C listings were compiled with GCC 13.3 against the Lua 5.4.6 and LuaJIT 2.1 headers and run. The Lua 5.5 C API is the same for everything those listings use, except for the few calls Chapter 9 names, and the text shows the 5.5 form of each. A small number of listings cannot run in a plain interpreter, for example because they need LuaRocks to reach the network or a game engine; each one says "not run" in its first line.

## How to read it

The book has four parts.

1. **Inside Lua (Chapters 1 to 5):** values, tables, closures, the virtual machine and the garbage collector.
2. **Speed (Chapters 6 to 8):** profiling and performance engineering, then LuaJIT's tracing compiler and its FFI.
3. **Lua and its host (Chapters 9 to 11):** the C API in depth, a real embedding architecture, and sandboxing.
4. **Building with Lua (Chapters 12 to 18):** metaprogramming, DSLs, coroutine concurrency, error and resource management, large codebases, portability, and a capstone.

Part 1 is the foundation for everything after it. Parts 2, 3 and 4 can be read in any order once you have it.

Each chapter ends with exercises. Appendix A has full, tested solutions. Try each exercise before reading its solution.

## The running project: Lantern

Through the book you build pieces of **Lantern**, a small game-scripting runtime: a C host that loads Lua scripts for game entities, runs them in sandboxes with time and memory budgets, schedules their coroutines, reloads them while the game runs, and exposes an event language to designers. The profiler comes from Chapter 6, the C binding layer from Chapter 9, the host core from Chapter 10, the sandbox from Chapter 11, the event DSL from Chapter 13, the scheduler from Chapter 14, and the test suite from Chapter 16. Chapter 18 assembles them and adds what is missing.

## Conventions

- Code is in monospace. A line `Output:` followed by a box shows exactly what the code printed.
- `-->` in a comment shows the value an expression produces.
- "5.5 only" marks a feature that Lua 5.4 lacks. "5.4" alone marks behaviour that changed in 5.5.
- Memory addresses in output are replaced with `0x...` where they would differ on every run.
