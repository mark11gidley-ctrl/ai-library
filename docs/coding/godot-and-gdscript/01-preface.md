# Preface


This book teaches you to make games with Godot 4.8 and its scripting language, GDScript. By the end you will have built two small but complete games, one in 2D and one in 3D, and exported them as files other people can download and play. Along the way you will learn how the engine thinks, so that you can carry on alone when the book runs out.

Godot is a free, open source game engine released under the MIT licence. You pay nothing to use it, owe no royalties on games you sell, and can read and change every line of its source. It runs on Windows, macOS and Linux, and exports to those three plus Android, iOS and the web. It is small (the editor download is a few dozen megabytes) and fast to start, which makes it pleasant to learn with.

## Where this book sits in the library

This is the fourth of five game development books in the Coding section. The others are:

- *Game Programming Fundamentals* teaches the ideas every engine is built on (the game loop, fixed timesteps, vectors, transforms, collision, state machines) with plain Python and pygame. Read it if you want to know what Godot is doing for you behind the scenes. This book explains those ideas only as far as Godot needs.
- *Browser 3D Games with three.js* builds 3D games in JavaScript for the web with a rendering library rather than a full engine.
- *Unity and C#* covers the other widely used general-purpose engine. Many ideas here (scenes, components, physics bodies) have close equivalents there.
- *Game AI* covers pathfinding, steering, behaviour trees and decision making in depth. This book uses only Godot’s built-in navigation and a simple state machine.

This book assumes you can already program a little: you know what a variable, an `if` statement, a loop and a function are. *Programming Fundamentals with Python* in the same section teaches exactly that, and GDScript will feel familiar to anyone who has read it, because the two languages look alike.

## Which version of Godot

Everything here targets **Godot 4.8**, released on 10 December 2026, the newest stable version as this book is written. Godot 4 changes slowly between minor versions, so almost everything also applies to 4.5, 4.6 and 4.7, and should apply to later 4.x releases. Where a feature is recent, the text says which version added it, so you know what to expect if you are on an older copy. Here are the recent changes that matter most to a learner:

| Version | Released | Changes used in this book |
| --- | --- | --- |
| 4.5 | 15 September 2025 | Variadic functions (`...args`) and abstract classes (`@abstract`) in GDScript; TileMapLayer merges tile collision shapes |
| 4.6 | 26 January 2026 | Jolt is the default 3D physics engine for new projects; a new default editor theme |
| 4.7 | 18 June 2026 | `Tween.tween_await()`; the Asset Store replaces the Asset Library; a built-in VirtualJoystick node |
| 4.8 | 10 December 2026 | No new GDScript syntax; the running game is embedded in the editor by default; a warning for strings used as comments |

Godot 3 is a different, older engine with a different API (for example, `KinematicBody2D` instead of `CharacterBody2D`, and `yield` instead of `await`). Tutorials written for Godot 3 will mislead you. When you search the web, check which version a page is for.

## How the book is organised

Read the chapters in order the first time; each one builds on the last.

| Part | Chapters | What you learn |
| --- | --- | --- |
| The engine and the language | 1 to 4 | The editor, nodes and scenes, and GDScript from first lines to typed, structured code |
| How games are wired | 5 and 6 | Signals, groups and autoloads; input and the game loop |
| 2D | 7 and 8 | Sprites, cameras, tile maps, physics bodies and animation |
| Supporting systems | 9 and 10 | User interface, audio, resources, data and saving |
| First complete game | 11 | A small 2D platformer, built step by step |
| 3D | 12 and 13 | Meshes, materials, light, cameras, 3D physics and a character controller |
| Polish | 14 | Shaders, performance and debugging |
| Second complete game | 15 | A small 3D arena game, built step by step |
| Shipping | 16 | Exporting and publishing |

Every chapter opens with what it teaches, explains with worked examples, lists common mistakes and ends with a summary and exercises. Appendix A is a GDScript quick reference, Appendix B has answers to every exercise, Appendix C is a glossary and Appendix D lists the references.

## How the code was checked

The code in this book was written for Godot 4.8 and checked in two ways on 21 December 2026, without running the engine:

1. **Against the official documentation.** Every class, method, property and signal a listing uses was looked up in the Godot 4.8 class reference, and the patterns follow the official manual.
2. **With a parser.** Every complete GDScript listing was parsed with `gdparse` from gdtoolkit 4.8.0, an independent open source GDScript parser, to catch syntax errors. Short fragments that only make sense inside a larger script are marked `# Fragment` on their first line, and were parsed inside a function.

The listings were **not run** inside Godot for this book. That means a listing can still contain a mistake no parser can see, such as a node path that does not match your scene. If something does not work, the Debugger panel’s error message will usually point straight at the problem, and Chapter 14 shows you how to read it. Shader listings (in Godot’s shading language) were checked against the shading language reference only.

The code uses Godot’s default project settings unless the text says otherwise. Where a listing depends on a scene layout, the text shows the node tree first.

## Conventions

- Node and class names are in code font: `CharacterBody2D`, `Label`.
- Editor menus are written with arrows: **Project > Project Settings > Input Map**.
- GDScript files end in `.gd`, scene files in `.tscn`, resource files in `.tres`.
- Godot’s own style guide is followed: `snake_case` for variables and functions, `PascalCase` for classes and nodes, `CONSTANT_CASE` for constants, and tabs for indentation.
- Distances in 2D are in pixels; in 3D they are in metres.

## A note on AI assistants

AI coding assistants are useful with Godot, but they often mix Godot 3 and Godot 4 code, because far more Godot 3 code exists online. If an assistant gives you `KinematicBody2D`, `yield`, `export var` or `onready var` without the `@`, it is writing Godot 3. Knowing the Godot 4 forms well, as this book teaches, is how you catch that.
