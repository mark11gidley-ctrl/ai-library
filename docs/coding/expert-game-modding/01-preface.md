# Preface


*Modding Games* took you from a first texture swap to a published mod. *Advanced Game Modding* took you from one mod to a project that thousands of players and other modders rely on: binary formats, runtime patching, mod APIs, multiplayer, saves, testing and security. This third book is about the layer underneath all of that. It is about the platforms, engines and ecosystems that mods live in, and about the people who build them.

An expert modder is rarely just writing a mod. They write the loader that resolves a hundred mods’ dependencies and explains why two of them cannot coexist. They build the virtual file system that lets fifty mods overlay one game folder without touching it. They design the patch format that lets two mods edit the same item without one silently erasing the other. They run the infrastructure that ships updates to a million installs, finds the one mod behind a crash among two hundred, and ports everything when the game updates. Some of them go further, into engine reimplementations, or from a mod to a studio.

The rules have not changed. Everything in this book is for single-player play, for officially supported multiplayer channels, or for your own games and tools. It does not teach cheating in online games, bypassing anti-cheat or DRM, or redistributing a game’s files. Chapter 1 sets out where expert work meets the law and the licences you will deal with.

## Who it is for

1. **Platform builders.** You maintain, or want to write, a mod loader, mod manager, framework, launcher or mod repository.
2. **Leads of large projects.** You run a total conversion, a big overhaul or a popular modpack, with a team and many users.
3. **Game developers.** You want your game to be a first-class modding platform, and you want to know what mod platforms need from an engine.

## What it assumes

You have read *Advanced Game Modding* or have equivalent experience: you know manifests, load orders, Harmony-style patching, mod APIs, save migration and continuous integration. You read Python comfortably, and some Lua. Chapter 7 is easier if you have read *Advanced Lua*, and Chapter 2 if you have read *Game Programming Fundamentals*.

## How the examples were checked

Every Python example was run with Python 3.13 on Linux, and the output shown is what it printed, apart from temporary folder names and Git commit ids, which change on every run. Lua examples were run in Lua 5.4 through the lupa library (version 2.9). Chapter 8 uses the `cryptography` package (version 50) for Ed25519 signatures. Listings that could not be run here say **not run** in their first line. Appendix F lists exactly what was and was not run.

Where the book describes a standard, a law, a paper or a company programme, the page it relies on was opened and read in December 2026, and Appendix E lists those pages. Laws and platform terms change, and nothing here is legal advice.

## How the book is organised

- **Part I, Expert ground (Chapters 1 and 2):** the law and licences behind expert work, and how game engines are built, seen from the modder’s side.
- **Part II, The mod platform (Chapters 3 to 7):** dependency resolution that explains its failures, virtual file systems, structured patching of game data, hot reload, and resource budgets for script mods.
- **Part III, Ecosystem infrastructure (Chapters 8 to 11):** content-addressed distribution and delta updates, reproducible modpacks and finding culprit mods, crash triage at scale, and porting mods across game updates.
- **Part IV, Expert projects (Chapters 12 to 15):** source ports and engine reimplementations, leading a large mod team, turning modding into a career or a commercial game, and a capstone that joins the book’s pieces into one platform.
- **Appendices:** exercise solutions, a glossary, checklists, the Tinkerton 3 listings, resources, and what was run.

## The running example: Tinkerton 3

The first book used Tinkerton, a small crafting game, to show what a mod loader does. The second grew it into Tinkerton 2 with an archive format, a patcher, an event bus and lockstep multiplayer. This book builds Tinkerton 3, a mod platform: a type registry and entity-component world, a semantic-version resolver with conflict explanations, a layered virtual file system, a patch engine for JSON Patch, Merge Patch and keyed lists, hot reload with state handoff, budgeted Lua script mods, content-defined chunking with signed manifests, dependency-aware bisection and delta debugging, crash bucketing, and porting tools. Chapter 15 joins them. Each piece is a short Python module in a `tinkerton3` package, small enough to read in one sitting, and every exercise that uses it can be checked by running it. Appendix D lists the modules.

## Conventions

- Code is in monospace. A block that starts with `Output` shows what the code printed.
- File paths use forward slashes.
- Each chapter ends with exercises. Solutions are in Appendix A. Try each one before you look.
- “The first book” means *Modding Games* and “the second book” means *Advanced Game Modding*. A reference like “second book, 8.4” points to a section there.

# Part I: Expert Ground
