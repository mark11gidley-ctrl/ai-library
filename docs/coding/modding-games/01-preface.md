# Preface


Modding is the craft of changing a game you did not make. A mod can be a sharper texture, a new sword, a rebalanced economy, a quest line, a new planet or an entire new game built inside an old one. Counter-Strike, Dota and the whole battle royale genre started as mods. Today millions of players run mods every day, and many professional game developers got their first job on the strength of a mod.

This book teaches modding as a professional skill: how games store their data, how to change it safely, how to write code that runs inside someone else’s game, and how to ship, support and maintain a mod that thousands of people rely on. It also teaches the rules: what game makers allow, what they forbid, and why some lines (cheating in online games, bypassing anti-cheat, piracy) are never worth crossing.

## Who it is for

1. **Players who want to make their first mod.** You can follow Parts I and II with no programming background, and the book teaches the code you need in Part III.
2. **Programmers new to modding.** You know how to code but not how a mod loader finds your code, how patching works, or why your mod breaks every time the game updates.
3. **Game developers.** Making your own game moddable is a design decision. Chapters 4, 6 and 8 show what modders need from you, and the running example shows a complete mod loader you can study.

## What you need

A computer that runs the games you want to mod, a good text editor (Visual Studio Code is used in the examples), Git, and Python 3 for the book’s tools. Each game section lists the extra tools that game needs, such as an IDE for Java or C#, or an image editor for textures.

## How the examples were checked

Every Python example was run with Python 3 on Linux, and the output shown is what it printed. The Lua examples (the Factorio mod in Chapter 10 and the sandbox in Chapter 7) were run in Lua 5.4 through the lupa library, against a small test harness that stands in for the game’s API. Factorio itself embeds a modified Lua 5.2; nothing in these examples depends on the difference. JSON and XML examples were parsed by a script to confirm they are well formed.

Some code cannot run outside its game: C# for tModLoader, SMAPI and Harmony, Java for Fabric and NeoForge, Papyrus for Bethesda games. Those listings are marked **not run** in their first line. They follow each project’s current documentation, but always check them against the version of the game and loader you use, because modding APIs change often.

Facts about versions and tools were checked against official sources in December 2026. Where something moves fast (loader versions, pack format numbers, which games a site supports), the text tells you where to look for the current answer.

## How the book is organised

- **Part I, Foundations (Chapters 1 to 3):** what modding is, the legal and ethical ground rules, and a modding workbench.
- **Part II, How games are built for modding (Chapters 4 to 6):** game files and archives, replacing textures, models and audio, and data-driven mods in JSON, XML and Lua tables.
- **Part III, Code mods (Chapters 7 and 8):** scripting languages used in mods, and the loaders, frameworks and patching tools that inject your code.
- **Part IV, Field guide (Chapter 9):** how modding works in Minecraft, Bethesda games, Stardew Valley, Terraria, Factorio, RimWorld, Garry’s Mod and s&box, Paradox games, Cities: Skylines, and Unity or Unreal games without official tools.
- **Part V, Shipping (Chapters 10 to 14):** a complete mod built from idea to release, testing and compatibility, packaging and publishing, version control and maintenance, and building a community.
- **Appendices:** exercise solutions, a glossary, release checklists and a resource list.

## The running example: Tinkerton

Tinkerton is a tiny crafting game written for this book in about 250 lines of Python. It has no graphics. It exists so you can see, in code you can read in ten minutes, everything a real mod loader does: find mods, read their manifests, check versions and dependencies, sort a load order, merge data, apply patches and report conflicts. Chapters 4, 6, 8 and 11 use it, and many exercises ask you to mod it or extend its loader. Because it runs anywhere Python runs, every Tinkerton exercise can be checked for real.

## Related books in this library

This book assumes you can read basic code. *Programming Fundamentals with Python* covers that ground. For the languages modders meet most, see *The Lua Handbook* and *Advanced Lua* (its sandboxed mod loader pairs well with Chapter 7 here), *Unity and C#* (for BepInEx and Harmony mods) and *Roblox and Luau*. *Blender for Game Developers* covers the 3D models and textures behind Chapter 5. *Git, the Command Line and Developer Tools* goes deeper into the version control in Chapter 13.

## Conventions

- Code is in monospace. A block that follows a command and starts with `Output` shows what the command printed.
- File paths use forward slashes. On Windows, read `mods/copper_age/mod.json` as `mods\copper_age\mod.json`.
- “The game folder” means the folder where a game is installed. “The user folder” means where it keeps saves and settings, often under Documents or AppData on Windows.
- Each chapter ends with exercises. Solutions are in Appendix A. Try each one before you look.

# Part I: Foundations
