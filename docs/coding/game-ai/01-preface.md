# Preface


This book teaches you to build the artificial intelligence that makes games feel alive: guards that patrol and investigate, enemies that flank and take cover, squads that move together, strategy opponents that expand and attack, dungeons that build themselves, and difficulty that bends to the player. By the last chapter you will be able to choose the right technique for a character, implement it, tune it and debug it.

Game AI is not the same discipline as academic AI. A game character does not need to be optimal. It needs to be fun to play against, readable to the player, cheap enough to run sixty times a second for dozens of characters at once, and easy for designers to tune. Most of the techniques in this book are decades old, simple, and still the backbone of commercial games in 2026, because they meet those needs better than anything newer. The book also covers the newer tools, reinforcement learning, machine-learned agents and language models, honestly: where they help, where they fail, and how studios actually use them.

It is the fifth book in the game development part of the Coding section of this library. The other four cover the ground this one builds on and are written to be read alongside it:

| Book | What it covers that this book assumes or skips |
| --- | --- |
| *Game Programming Fundamentals* | The game loop, fixed time steps, vectors, collision, entity structure and frame budgets |
| *Browser 3D Games with three.js* | Rendering and interaction in the browser, where you can port this book's examples to see them move in 3D |
| *Unity and C#* | Unity's NavMesh components, ML-Agents and the C# patterns for wiring AI into a Unity scene |
| *Godot and GDScript* | Godot's navigation servers, signals and nodes for building the same behaviours in Godot |

From the general programming books, *Data Structures and Algorithms* covers graphs, priority queues and Dijkstra's algorithm in depth, and *Clean Code and Software Design* covers the design patterns, such as State and Strategy, that game AI code leans on. From the AI part of the library, *Reinforcement Learning* and *AI Agents and Autonomous Systems* go far deeper into learning and language-model agents than Chapter 14 can, and *Large Language Models* explains how the models behind talking characters work.

## Who it is for

1. **Game programmers** who can already build a game loop and want enemies, allies and systems that behave well.
2. **Designers and technical designers** who want to understand what the programmers are building, so they can tune it and ask for the right things.
3. **AI and machine learning people** who want to know how games really use AI and why most shipped games still rely on hand-built techniques.
4. **Hobbyists and students** building their own games who want a single book that covers the whole field from movement to learning.

You should be comfortable with Python functions, classes, lists and dictionaries, and with two-dimensional vectors. *Programming Fundamentals with Python* covers the first; Chapter 2 of this book reviews the vector maths it needs.

## How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| Foundations | 1 | What game AI is for, how it is structured, and how it fits in a frame |
| Movement | 2 to 4 | Steering behaviours, A* pathfinding, navigation meshes, flow fields and hierarchical paths |
| Decision-making | 5 to 8 | Finite state machines, behavior trees, utility AI, goal-oriented action planning and HTN planners |
| Awareness and groups | 9 to 10 | Perception, memory and blackboards; squads, formations, flocking and crowds |
| Systems | 11 to 13 | Strategy game AI and Monte Carlo tree search, procedural content generation, difficulty and player modeling |
| Learning | 14 | Reinforcement learning agents, imitation, machine-learned NPCs and language-model characters, with their limits |
| Craft | 15 | Testing, debugging, visualising and profiling game AI |

Every chapter has the same parts: what it teaches, explanations with worked examples, the mistakes people commonly make, a summary and exercises. Solutions to every exercise are in Appendix A, a glossary is in Appendix B, references to the original papers and talks are in Appendix C, and Appendix D records exactly how the code was tested.

## How to use the code

The examples are written in Python 3 using only the standard library, so you can run every one of them with nothing to install. Python is not what most shipped games use for their AI, which is usually C++, C# or a scripting language such as GDScript or Lua. It is used here because it is short and readable, so the ideas show through. Each technique ports directly to the engine of your choice, and the companion books show the engine-specific parts.

The examples draw their worlds as text grids in the terminal. That keeps them small, and text output can be checked automatically. Once a technique works in text, moving it into a real engine is a matter of replacing the print statements with drawing calls.

Every code listing was run before publication. On 2026-12-21 every Python listing in this book was extracted from the finished text and run with Python 3.13.18 on Linux. Each one ran without error, and where a listing is followed by a block marked **Output**, that block is the exact text the program printed. Listings that use randomness set a fixed seed so that you get the same output. Appendix D describes the procedure and lists every listing.

## A note on scope and honesty

Game AI is a craft as much as a science, and a lot of what studios know lives in conference talks rather than papers. Where this book describes how a specific shipped game worked, it cites the talk or paper where the developers said so, and Appendix C lists them. Where something is common practice rather than documented fact, the text says so. Claims about the state of machine learning and language models describe the field as of late 2026; that part of the field moves fast, so check the dates.
