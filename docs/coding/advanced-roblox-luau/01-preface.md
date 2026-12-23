# Preface


This book takes you from someone who can ship a Roblox game to someone who can build and run a large one with a team. It is the sequel to *Building Roblox Games with Luau*, the first Roblox book in this library. That book taught Studio, Luau, remotes, saving data, monetization and publishing through one small game, Shard Rush. This book assumes all of that and goes where small games never need to go: strict types across a big codebase, files on disk with continuous integration, entity component systems, client prediction, data that must survive server crashes and trades between players, matchmaking across servers, multi-core code, and the analytics and live operations that keep a game alive after launch.

The difference between the two books is the difference between a game that works and a game that keeps working when 40,000 people play it at once, when an exploiter is probing every remote, and when five programmers are changing it every day. Almost nothing in this book is visible to players. All of it decides whether they stay.

## Who this book is for

You should be comfortable with everything in *Building Roblox Games with Luau*:

- The client-server model, `RemoteEvent` and `RemoteFunction`, and the rule that every client is untrusted.
- ModuleScripts, the service and controller pattern, and `RunContext`.
- Luau types at the level of annotations, unions, generics and `typeof`.
- DataStores with `UpdateAsync`, session locking in outline, and versioned schemas.
- Teleports, `MessagingService` and `MemoryStoreService` in outline.
- Developer products granted exactly once.

If one of those is shaky, read that chapter of the first book before the matching chapter here. Each chapter of this book names the chapter of the first book it builds on, so you always know what is assumed.

You do not need a computer science degree. Where an idea comes from outside Roblox (an entity component system, a two-phase commit, a z-test), the chapter explains it from the ground up before using it.

## Where this book sits in the library

- *Building Roblox Games with Luau* comes first. This book never repeats its explanations. It refers back to them by chapter.
- *Game AI* goes deep on pathfinding, behaviour trees and utility AI. Chapter 12 of this book runs that kind of AI on many cores with Parallel Luau.
- *Data Structures and Algorithms* explains the sparse sets, ring buffers, heaps and hash maps that Chapters 5, 7 and 10 rely on.
- *Clean Code and Software Design* covers dependency direction and module boundaries in general terms. Chapter 2 applies them to Roblox.
- *Git, the Command Line and Developer Tools* covers Git itself. Chapter 3 shows how a Roblox team uses it.
- *Game Programming Fundamentals* explains fixed time steps and interpolation. Chapter 8 builds client prediction on them.

## What you will build

The running project is **Rift Raiders**, a team extraction game. Squads of up to four players queue together, are matched with other squads, and drop into a rift: a procedurally generated zone full of hostile drones and loot crates. They fight, grab what they can carry, and race to an extraction beacon before the rift collapses. Whatever they extract goes into a persistent inventory. Items can be traded between players, sold to a shop, or crafted into gear. Seasonal events change the rules for a weekend.

Rift Raiders is designed so that every hard problem in this book has a real job to do:

| Problem | Where Rift Raiders meets it | Chapter |
| --- | --- | --- |
| Hundreds of drones and projectiles every frame | An entity component system | 5 |
| Fast movement that feels instant and still cannot be cheated | Client prediction with server authority | 7, 8 |
| Items that must never duplicate or vanish | Session locking, unique item ids and an idempotent trade ledger | 9 |
| Squads and matchmaking across thousands of servers | MemoryStore queues and sorted maps, MessagingService | 10 |
| A new zone generated in under a second | Procedural generation split across Actors | 12, 14 |
| An inventory screen with thousands of items | A declarative UI framework and virtualized lists | 13 |
| Weekend events without a new release | Experience configs and feature flags | 15 |
| Knowing whether a change made the game better | Funnels, economy events and A/B tests | 16 |

Chapter 17 brings the pieces together: a map of every system, the boot graph of every service, an end-to-end test that plays a whole rift, and the release process.

## How the code in this book was checked

Roblox code is hard to test outside Roblox, because most of it talks to the engine. This book is explicit about what was run, where:

- **Pure modules were run and tested.** Every module whose heading comment says "Runs in any Luau" uses no Roblox APIs. Those modules hold the logic that matters most: validators, the entity component system, the snapshot encoder, the prediction and reconciliation simulation, the session-locked profile store (against a fake DataStore with real `UpdateAsync` semantics), the trade ledger, the matchmaker (against a fake memory store), the procedural generators, the feature flag evaluator, the economy simulator and the statistics for A/B tests. They were run on the open-source Luau virtual machine, Luau 0.663, embedded through the `mlua` library, with the test suite built in Chapter 4. Every test in the book passes. Appendix C lists the exact count.
- **Every Luau code block was compiled.** All Luau listings in the book, including the engine code, were passed through the same Luau compiler, which catches syntax errors.
- **Engine code was not run in Studio.** Listings that use Roblox services are marked "Studio" in their heading comment. They were written against the documentation on create.roblox.com as it stood in December 2026, checked API by API, but were not run inside Roblox Studio while this book was written. Where a listing depends on a recent or unusual API, the text says so and Appendix C links the page.
- **Types were checked by reading.** Roblox's type analyzer was not run on these listings. The type annotations follow the documented rules of the new type solver, but a few may need a cast in your copy of Studio. Chapter 1 shows how to read and fix such errors.
- **Benchmark numbers are real but local.** Chapters 5 and 11 report timings measured on the open-source Luau virtual machine on a Linux server, interpreted (without native code generation) and with Luau's safe environment on, as in Roblox, so built-in functions take their optimised paths. Roblox clients run on phones, consoles and PCs with different speeds. Treat the numbers as ratios between approaches, not as promises about frame times.

## Which version of Roblox

Roblox updates the engine every week. This book was written against the documentation as it stood in December 2026. Changes it relies on:

| Change | When | Where it matters |
| --- | --- | --- |
| The new type solver is the default; user-defined type functions | 2025 | Chapter 1 |
| Require by string (`./`, `../`, `@self`, `@game`) | 2025, `@game` January 2026 | Chapters 2, 3 |
| Server authority, `RunService:BindToSimulation` and client prediction with rollback | Full release 2026 | Chapters 7, 8 |
| `UnreliableRemoteEvent` (payloads over 1,000 bytes are dropped) | 2023 | Chapters 6, 8 |
| The `buffer` type, including `readbits`, `writebits` and vector reads | 2024 to 2025 | Chapter 6 |
| `MemoryStoreHashMap` | 2024 | Chapter 10 |
| Experience configs and `ConfigService` | 2025 | Chapter 15 |
| `AnalyticsService` `Log*` methods and custom fields | 2024 to 2026 | Chapter 16 |
| Rojo 7.7 with `rojo syncback` | 2026 | Chapter 3 |
| Open Cloud place publishing and Luau execution | 2024 onward | Chapters 3, 4 |

## How the book is organised

| Part | Chapters | What it covers |
| --- | --- | --- |
| Engineering a large codebase | 1 to 4 | Strict types, architecture, the toolchain and CI, testing |
| Simulation and networking | 5 to 8 | Entity component systems, replication and bandwidth, server authority, prediction |
| Data and scale | 9 to 12 | Data that never duplicates, cross-server systems, performance, Parallel Luau |
| Content and players | 13 and 14 | Declarative UI, procedural generation |
| Running the business | 15 and 16 | Live operations, analytics, economy and monetization |
| Putting it together | 17 | The complete Rift Raiders |

## How to read it

Read Chapters 1 to 4 first, in order. They set up the types, structure and tests every later chapter uses. After that, the parts can be read in any order, with two exceptions: read Chapter 7 before Chapter 8, and Chapter 9 before Chapter 10.

Every chapter has step-by-step walkthroughs, a "Common mistakes" table drawn from bugs that real Roblox games ship with, and five exercises. Appendix A has a full, worked solution to every exercise. Appendix B is a glossary. Appendix C lists every documentation page and source used, and how each example was checked.

Code listings follow Roblox's own style: tabs for indentation, `PascalCase` for services, modules and types, `camelCase` for locals and functions. Paths like `ServerScriptService/Services/TradeService` show where an object sits in Studio's Explorer, and paths like `src/server/Services/TradeService.luau` show where the same file sits on disk once you use Rojo (Chapter 3).
