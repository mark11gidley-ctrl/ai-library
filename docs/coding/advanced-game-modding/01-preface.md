# Preface


*Modding Games* took you from a first texture swap to a published, maintained mod. This book picks up where it stopped. It is about the work that separates a hobby mod from a mod that thousands of people and other modders depend on: reading and writing binary formats, building your own tools, patching code at runtime without breaking other mods, designing APIs that other modders build on, keeping multiplayer games in sync, migrating saves safely, profiling, automated testing, security, and running a project the size of a total conversion.

The book stays inside the same rules as the first one. Everything here is for single-player play, for officially supported multiplayer channels such as dedicated servers and mod sync, or for your own games and tools. It does not teach cheating in online games, bypassing anti-cheat or DRM, or redistributing a game’s files, and Chapter 1 explains where advanced techniques meet those lines.

## Who it is for

1. **Modders who have shipped something.** You have read *Modding Games* or have equivalent experience: you know manifests, load orders, data mods, scripting mods and the basics of Harmony or Mixin.
2. **Framework and tool authors.** You want to write the library, loader, unpacker or editor that other modders use.
3. **Game developers.** You want your game to be a good modding platform, and you want to see the problems your modders will hit before they hit them.

## What it assumes

You can program comfortably in at least one language and read Python, Lua, C# and Java at the level of the first book. You know Git. Part II is easier if you have read the *Unity and C#* book (for Harmony) and *Advanced Lua* (for sandboxing and Lua internals). Chapter 2 uses Python’s `struct` module, which it explains.

## How the examples were checked

Every Python example was run with Python 3.13 on Linux, and the output shown is what it printed. Lua examples were run in Lua 5.4 through the lupa library (version 2.9), against a small harness that stands in for a game’s API. Java examples that do not need a game (Chapter 6’s plugin loader) were compiled and run with Java 21.

Some code only runs inside a game or needs tools that were not available: C# for Harmony, BepInEx and tModLoader, Java mixins for Fabric, UE4SS Lua for Unreal games, Kaitai Struct specifications and GitHub Actions workflows. Those listings say **not run** in their first line. They follow each project’s documentation as of December 2026, but check them against the version you use, because modding APIs change often. Appendix F lists exactly what was and was not run.

## How the book is organised

- **Part I, Tools of the trade (Chapters 1 to 3):** the rules for advanced work, reading and writing binary formats, and building your own modding tools.
- **Part II, Code inside the game (Chapters 4 to 7):** how loaders get code into a game, Harmony in depth, the JVM and Mixin, and Unity and Unreal games without official tools.
- **Part III, Systems (Chapters 8 to 11):** designing APIs for other modders, Lua mod platforms in depth, multiplayer and determinism, and saves and data migration.
- **Part IV, Large projects (Chapters 12 to 16):** performance, testing and continuous integration, security, total conversions, and sustaining a large mod for years.
- **Appendices:** exercise solutions, a glossary, checklists, the Tinkerton 2 listings, resources, and what was run.

## The running example: Tinkerton 2

The first book used Tinkerton, a 250-line crafting game, to show what a mod loader does. This book grows it into Tinkerton 2: it gains an archive format (TPAK), a tool kit, a runtime patcher modelled on Harmony, an event bus and versioned service registry for mod APIs, a tick loop, deterministic lockstep multiplayer, versioned saves with migrations, and a hardened loader. Each piece is small enough to read in one sitting and runs anywhere Python runs, so every Tinkerton exercise can be checked for real. Appendix D lists where each piece lives.

## Conventions

- Code is in monospace. A block that starts with `Output` shows what the code printed.
- File paths use forward slashes.
- Each chapter ends with exercises. Solutions are in Appendix A. Try each one before you look.
- “The first book” means *Modding Games: A Practical Guide from First Texture Swap to Published Mod*. Section references like “first book, 8.5” point into it.

# Part I: Tools of the Trade
