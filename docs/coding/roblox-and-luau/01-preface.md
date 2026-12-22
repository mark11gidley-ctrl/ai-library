# Preface


This book teaches you to make games on Roblox with Luau, the programming language Roblox scripts are written in, and Roblox Studio, the free editor you build them in. By the end you will have built, saved, monetized and published a small multiplayer game, and you will know why each piece is written the way it is, so you can carry on alone when the book runs out.

Roblox is unlike the other engines in this library. You do not ship an executable. You publish an *experience* to Roblox's servers, Roblox hosts every match, handles accounts, chat, voice, payments and moderation, and players join from a phone, a console, a PC or a VR headset through one app. That removes a mountain of work and adds a few hard rules. The biggest is that every game is multiplayer and every client is untrusted. Much of this book is about living well with that rule.

## Who this book is for

This book is for people who can already program a little and want to make Roblox games properly, not just paste scripts from videos. You should know what a variable, a function, a loop and a table are. If you have read the Lua book in this section, you are ready. If you know another language well, Chapter 2 gives you enough Lua to follow along.

You do not need to know Roblox. Chapter 1 starts from installing Studio.

## Where this book sits in the library

- *The Lua book* in this section teaches the Lua language itself: values, tables, metatables, closures and coroutines. This book reviews those ideas only briefly and spends its pages on what is different about Luau and Roblox.
- *Game Programming Fundamentals* explains the ideas every engine is built on: the game loop, vectors, collision and state machines. Roblox hides most of the loop from you; that book shows what is underneath.
- *Unity and C#* and *Godot 4 and GDScript* cover general-purpose engines where you own the whole program. Reading one of them alongside this book makes Roblox's design choices easier to see.
- *Game AI* goes deep on pathfinding and decision making. This book uses Roblox's built-in `PathfindingService` only in passing.

## What you will build

The running project is **Shard Rush**, a round-based arena game. Glowing crystal shards appear around an arena. Players run to collect them, spend shards on upgrades (faster boots, a bigger pickup magnet), climb a leaderboard and keep their progress between sessions. A game pass doubles shard pickups and a developer product sells a bundle of shards. It is small enough to finish and has every hard part a real Roblox game has: client-server code, cheating attempts to defend against, saved data that must never be lost or duplicated, purchases that must be granted exactly once, and performance on cheap phones.

Each chapter adds a piece. Chapter 16 publishes it.

## How the code in this book was checked

Roblox code is hard to test outside Roblox, because most of it talks to the engine. The book is honest about which code was run where:

- **Pure modules were run and tested.** The modules that hold the game's rules (`Upgrades`, `RateLimiter`, `DataSchema`, `Signal`, `WeightedPick`, `Validate` and `Receipts`) use no Roblox APIs on purpose. They were run, with the 21 tests in Chapter 15, on the open-source Luau virtual machine (Luau 0.663, embedded through the `mlua` library). All 21 tests pass.
- **Every Luau code block was compiled.** Every code block in the book was passed through the same Luau compiler, which catches syntax errors. Engine code then stops at its first Roblox call, because `game`, `workspace` and `Instance` do not exist outside Roblox.
- **Engine code was not run in Studio.** The scripts that use Roblox services were written against the current documentation on create.roblox.com, checked API by API, but were not run inside Roblox Studio while this book was written. Each such listing is marked "Studio" in its heading comment. Type-checking with Roblox's analyzer was also not run; the type annotations were checked by reading. If a listing misbehaves in your copy of Studio, the documentation link in Appendix C for that API is the place to start.

## Which version of Roblox

Roblox updates Studio and the engine every week, so there are no version numbers to pin. This book was written against the documentation as it stood in December 2026. Some recent changes it relies on:

| Change | When | Where it matters |
| --- | --- | --- |
| Luau's new type solver became the default for non-strict scripts | November 2025 | Chapter 3 |
| `Script.RunContext` lets one script type run on client or server | 2022, now the recommended structure | Chapter 5 |
| `UnreliableRemoteEvent` for frequent, droppable messages | 2023 | Chapter 6 |
| The Input Action System (`InputContext`, `InputAction`, `InputBinding`) | 2025, used by the default player scripts | Chapter 9 |
| `MarketplaceService:BindReceiptHandler`, alongside the older `ProcessReceipt` | Recent; in the reference as of December 2026 | Chapter 13 |
| The server authority model (`Workspace.AuthorityMode`) | 2026 | Chapters 6 and 7 |

## How to read it

Read Chapters 1 to 7 in order: they are the foundation, and Chapter 7 (security) changes how you write everything after it. Chapters 8 to 14 can be read in any order once Shard Rush's skeleton exists. Chapters 15 and 16 are about running a real project.

Each chapter ends with exercises. Appendix A has a full solution to every one. Appendix B is a glossary of Roblox and Luau terms, and Appendix C lists the documentation pages and other sources used.

Code listings follow Roblox's own style: tabs for indentation, `PascalCase` for services and modules, `camelCase` for local variables and functions. Paths like `ServerScriptService/Services/ShopService` show where an object sits in Studio's Explorer.
