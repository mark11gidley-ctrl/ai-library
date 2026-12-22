# Preface


Lua is a small, fast scripting language built to live inside other programs. It is the language behind game logic in LÖVE and Defold, the configuration language of Neovim, the scripting layer of countless commercial engines and tools, and the ancestor of Roblox's Luau. This book teaches you to write Lua well, and then to use it where it matters most: games, mods, tools and embedded scripting.

It belongs to the Coding section of this library. It assumes you can already program a little, in any language. *Programming Fundamentals with Python* covers that ground if you need it, and *How Computers Work, with C* is useful background for Chapter 14, where Lua meets C.

## Who it is for

1. **Game developers** who want to script with LÖVE or Defold, write Roblox experiences, or add a scripting layer to their own engine.
2. **Modders and tool users** who meet Lua in a game's mod folder, in Neovim, in a window manager or a network tool, and want to understand what they are editing.
3. **Programmers from other languages** who want a precise, fast path through what makes Lua different: tables, metatables, closures, coroutines and the C API.

## Which Lua

The current release is **Lua 5.5** (5.5.0 shipped in December 2025; 5.5.1 is the latest patch release). Lua 5.4 had its final release, 5.4.9, in August 2026. This book teaches Lua 5.5 and points out every place where it differs from 5.4, because a lot of software you will meet still embeds 5.4. Where an environment uses an older dialect, such as LuaJIT (Lua 5.1 plus extensions) in LÖVE, or Luau in Roblox, the chapter on that environment says what changes.

## How the examples were checked

Every Lua example that can run in a plain interpreter, in every chapter and in the exercise solutions, was run before publication, on two interpreters:

- **Lua 5.5**, the runtime bundled in the lupa 2.9 package;
- **Lua 5.4.6**, the standalone interpreter.

Where a listing shows output, that output is what the interpreter printed. Examples that use 5.5-only syntax are marked and were run on 5.5 only. The C examples in Chapter 14 were compiled with GCC against the Lua 5.4 headers and run. A few listings cannot run in a plain interpreter because they need LÖVE, Defold, Roblox Studio or Neovim. Each of those is marked "not run" in its first line, and the text says so.

## How to read it

Chapters 1 to 6 are the language core. Read them in order if Lua is new to you. Chapters 7 to 11 cover the features that give Lua its power: metatables, objects, modules, error handling and coroutines. Chapters 12 and 13 cover the standard library and performance. Chapters 14 to 16 take Lua into the world: the C API, game engines, and tools and mods. Chapters 17 and 18 are about building games: the data structures and algorithms games rely on (queues, heaps, A* pathfinding, spatial hashing, entity-component systems), then data-driven design with state machines, behaviour trees, tweens and small scripting languages.

Each chapter ends with exercises. Full solutions are in Appendix A. Try each exercise before you look; the struggle is where the learning happens.

## The running project: Skirmish

Through the book you build **Skirmish**, a small turn-based arena game. It starts as a few tables in Chapter 5 and grows a vector type, entity classes, modules, tests, coroutine-driven enemy scripts, save files, a C host, a LÖVE front end, a sandboxed mod loader, pathfinding around walls and finally data-driven units with behaviour-tree AI. Each chapter adds one piece, using that chapter's ideas, so by the end you have built the skeleton of a real moddable game.

## Conventions

- Code is in monospace. A line `Output:` followed by a box shows exactly what the code prints.
- `-->` in a comment shows the value an expression produces, as in `print(2^10) --> 1024.0`.
- "5.5 only" marks a feature that Lua 5.4 does not have.
