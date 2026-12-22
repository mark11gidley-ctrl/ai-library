# Godot 4 and GDScript: Building 2D and 3D Games

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches you to make games with Godot 4.8 and its scripting language, GDScript. By the end you will have built two small but complete games, one in 2D and one in 3D, and exported them as files other people can download and play. Along the way you will learn how the engine thinks, so that you can carry on alone when the book runs out.

Godot is a free, open source game engine released under the MIT licence. You pay nothing to use it, owe no royalties on games you sell, and can read and change every line of its source. It runs on Windows, macOS and Linux, and exports to those three plus Android, iOS and the web. It is small (the editor download is a few dozen megabytes) and fast to start, which makes it pleasant to learn with.

### Where this book sits in the library

This is the fourth of five game development books in the Coding section. The others are:

- *Game Programming Fundamentals* teaches the ideas every engine is built on (the game loop, fixed timesteps, vectors, transforms, collision, state machines) with plain Python and pygame. Read it if you want to know what Godot is doing for you behind the scenes. This book explains those ideas only as far as Godot needs.
- *Browser 3D Games with three.js* builds 3D games in JavaScript for the web with a rendering library rather than a full engine.
- *Unity and C#* covers the other widely used general-purpose engine. Many ideas here (scenes, components, physics bodies) have close equivalents there.
- *Game AI* covers pathfinding, steering, behaviour trees and decision making in depth. This book uses only Godot’s built-in navigation and a simple state machine.

This book assumes you can already program a little: you know what a variable, an `if` statement, a loop and a function are. *Programming Fundamentals with Python* in the same section teaches exactly that, and GDScript will feel familiar to anyone who has read it, because the two languages look alike.

### Which version of Godot

Everything here targets **Godot 4.8**, released on 10 December 2026, the newest stable version as this book is written. Godot 4 changes slowly between minor versions, so almost everything also applies to 4.5, 4.6 and 4.7, and should apply to later 4.x releases. Where a feature is recent, the text says which version added it, so you know what to expect if you are on an older copy. Here are the recent changes that matter most to a learner:

| Version | Released | Changes used in this book |
| --- | --- | --- |
| 4.5 | 15 September 2025 | Variadic functions (`...args`) and abstract classes (`@abstract`) in GDScript; TileMapLayer merges tile collision shapes |
| 4.6 | 26 January 2026 | Jolt is the default 3D physics engine for new projects; a new default editor theme |
| 4.7 | 18 June 2026 | `Tween.tween_await()`; the Asset Store replaces the Asset Library; a built-in VirtualJoystick node |
| 4.8 | 10 December 2026 | No new GDScript syntax; the running game is embedded in the editor by default; a warning for strings used as comments |

Godot 3 is a different, older engine with a different API (for example, `KinematicBody2D` instead of `CharacterBody2D`, and `yield` instead of `await`). Tutorials written for Godot 3 will mislead you. When you search the web, check which version a page is for.

### How the book is organised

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

### How the code was checked

The code in this book was written for Godot 4.8 and checked in two ways on 21 December 2026, without running the engine:

1. **Against the official documentation.** Every class, method, property and signal a listing uses was looked up in the Godot 4.8 class reference, and the patterns follow the official manual.
2. **With a parser.** Every complete GDScript listing was parsed with `gdparse` from gdtoolkit 4.8.0, an independent open source GDScript parser, to catch syntax errors. Short fragments that only make sense inside a larger script are marked `# Fragment` on their first line, and were parsed inside a function.

The listings were **not run** inside Godot for this book. That means a listing can still contain a mistake no parser can see, such as a node path that does not match your scene. If something does not work, the Debugger panel’s error message will usually point straight at the problem, and Chapter 14 shows you how to read it. Shader listings (in Godot’s shading language) were checked against the shading language reference only.

The code uses Godot’s default project settings unless the text says otherwise. Where a listing depends on a scene layout, the text shows the node tree first.

### Conventions

- Node and class names are in code font: `CharacterBody2D`, `Label`.
- Editor menus are written with arrows: **Project > Project Settings > Input Map**.
- GDScript files end in `.gd`, scene files in `.tscn`, resource files in `.tres`.
- Godot’s own style guide is followed: `snake_case` for variables and functions, `PascalCase` for classes and nodes, `CONSTANT_CASE` for constants, and tabs for indentation.
- Distances in 2D are in pixels; in 3D they are in metres.

### A note on AI assistants

AI coding assistants are useful with Godot, but they often mix Godot 3 and Godot 4 code, because far more Godot 3 code exists online. If an assistant gives you `KinematicBody2D`, `yield`, `export var` or `onready var` without the `@`, it is writing Godot 3. Knowing the Godot 4 forms well, as this book teaches, is how you catch that.

## Chapter 1: Getting started with Godot

This chapter gets Godot installed, creates your first project, tours the editor and ends with a running scene that has a script in it. Nothing here is hard, but the vocabulary (project, scene, node, inspector, `res://`) is used on every page that follows.

### 1.1 What a game engine gives you

A game needs the same machinery whatever it is about: a loop that runs many times a second, a way to draw images and 3D models, sound, input from keyboards and controllers, collision and physics, user interface widgets, a way to load files, and a way to package everything for each platform. A **game engine** provides all of that, plus an **editor** where you arrange the pieces visually.

Godot’s version of that machinery has four parts you will meet constantly:

1. **Nodes**, small objects that each do one job: draw a sprite, play a sound, detect a collision, show a label.
2. **Scenes**, trees of nodes saved to a file, which you can reuse like building blocks.
3. **Scripts**, written in GDScript, which give nodes behaviour.
4. **Resources**, data objects such as textures, sounds, materials and your own data types, which nodes use.

Chapter 2 covers nodes and scenes properly. For now it is enough to know that everything in a Godot game is a node, and nodes live in a tree.

### 1.2 Installing Godot

Download Godot from the official site, [godotengine.org/download](https://godotengine.org/download). You will see two builds for your operating system:

- **Godot Engine** (the standard build), which supports GDScript. Use this one with this book.
- **Godot Engine (.NET)**, which adds C# support and needs the .NET SDK installed. As of 4.8 it needs .NET 10. You do not need it here.

Godot needs no installer. On Windows and Linux you unzip the download and run the executable; on macOS you drag the app into Applications. Godot is also available through Steam and itch.io, and through package managers such as Scoop, Homebrew and Flathub, but the official download is the reference version.

The official minimum hardware is modest: almost any processor from the last decade, 4 GB of RAM, 200 MB of disk, and integrated graphics with full Vulkan 1.0 support (or OpenGL 3.3 for the Compatibility renderer). Integrated graphics on most laptops is enough for everything in this book.

### 1.3 The Project Manager and your first project

When Godot starts it opens the **Project Manager**, which lists your projects. Click **Create**, then fill in:

- **Project Name:** `hello_godot`.
- **Project Path:** an empty folder. Godot can create one for you.
- **Renderer:** one of three choices, described below.
- **Version Control Metadata:** choose **Git** if you use Git. Godot then writes a `.gitignore` and `.gitattributes` for you.

The renderer decides which graphics features you get and which devices your game runs on well.

| Renderer | Graphics backend | Best for | Trade-off |
| --- | --- | --- | --- |
| Forward+ | Vulkan, Direct3D 12, Metal | Desktop games, especially 3D | Most features; needs a modern GPU; not available for the web |
| Mobile | Vulkan, Direct3D 12, Metal | Phones, tablets, standalone VR, simple desktop 3D | Fewer advanced lighting features; faster on weak GPUs |
| Compatibility | OpenGL 3.3, OpenGL ES 3.0, WebGL 2 | The web, old hardware, most 2D games | Fewest 3D features; widest device support |

For a 2D game you intend to put on the web, choose **Compatibility**. For a desktop 3D game, choose **Forward+**. You can change it later in **Project > Project Settings > Rendering > Renderer**, so the choice is not permanent. This book uses Compatibility for the 2D project in Chapter 11 and Forward+ for the 3D project in Chapter 15.

Click **Create & Edit** and the editor opens.

### 1.4 A tour of the editor

The editor has a central **viewport** surrounded by **docks**. The default layout is:

- **Top bar.** The menus (**Scene**, **Project**, **Debug**, **Editor**, **Help**), the buttons that switch the central area between the **2D**, **3D** and **Script** screens and the **Asset Store**, and at the right the buttons that run your game.
- **Scene dock** (top left). The tree of nodes in the scene you are editing. You add, rename, reorder and delete nodes here.
- **FileSystem dock** (bottom left). Every file in your project.
- **Inspector dock** (right). The properties of the selected node or resource. Changing a value here changes it in the scene.
- **Node dock** (beside the Inspector). The selected node’s **Signals** and **Groups**, covered in Chapter 5.
- **Bottom panel.** **Output** (printed messages), **Debugger** (errors and the profiler), **Audio** (sound buses), **Animation**, **Shader Editor** and others that appear when you need them.

The docks can be dragged, rearranged and floated in separate windows. In Godot 4.8 the 2D, 3D and Script screens can also be pulled out into their own windows like docks, which helps on a second monitor. **Editor > Editor Layout** saves and restores layouts.

The run buttons matter from the first minute:

| Button | Shortcut (Windows and Linux) | Shortcut (macOS) | What it does |
| --- | --- | --- | --- |
| Run Project | F5 | Cmd+B | Runs the project from its main scene |
| Run Current Scene | F6 | Cmd+R | Runs only the scene you are editing |
| Stop | F8 | Cmd+. | Stops the running game |

In new Godot 4.8 projects the running game appears embedded in the editor’s **Game** screen, so you can pause it, inspect it and even move 2D objects while it runs. You can switch to a separate window in the Game screen’s options.

Press **F1** (or use the search box in the Script screen) to open Godot’s built-in class reference. It is the same reference as the online documentation, matched to your exact version, and it works offline. Get into the habit of opening it whenever you meet an unfamiliar node or method.

### 1.5 How a project is stored

A Godot project is a folder with a file named `project.godot` at its root. Inside the game, that folder is called **`res://`** (short for resources). A file at `my_game/player/player.tscn` on your disk is `res://player/player.tscn` in Godot.

The main kinds of file are:

| Extension | What it is |
| --- | --- |
| `project.godot` | Project settings, as readable text |
| `.tscn` | A scene (text format) |
| `.gd` | A GDScript file |
| `.tres` | A resource saved as text, such as a material or theme |
| `.import` | Godot’s notes on how it imported an asset such as a PNG |
| `.uid` | A small file holding a script’s or shader’s unique ID, so references survive moving it |

Godot also creates a hidden `.godot/` folder holding imported, cached versions of your assets. Never edit it by hand and never commit it to version control; Godot rebuilds it when needed. Do commit the `.import` and `.uid` files.

Keep the project organised by feature rather than by file type once it grows. A folder per thing (`player/`, `enemies/slime/`, `ui/`, `levels/`) holding its scene, script and art is easier to work with than one giant `scripts/` folder. Move files with the FileSystem dock, not your operating system’s file manager, so Godot can update references.

### 1.6 Worked example: your first scene

You will build a scene with a spinning Godot logo and a label, then add a script.

1. In the Scene dock, click **2D Scene**. Godot creates a root node of type `Node2D`. Double-click it and rename it `Main`.
2. With `Main` selected, click the **+** button (or press Ctrl+A) to add a child node. Search for `Sprite2D` and create it.
3. Drag `icon.svg` from the FileSystem dock onto the **Texture** property of the `Sprite2D` in the Inspector. The Godot logo appears at the origin, the top-left corner of the screen.
4. In the Inspector, open **Transform** and set **Position** to `(576, 324)`. New projects use a 1152 by 648 window, so this is its centre.
5. Add a `Label` as another child of `Main`. Set its **Text** to `Hello, Godot!` and its **Position** to `(500, 420)`.
6. Press Ctrl+S and save the scene as `res://main.tscn`.
7. Press **F5**. Godot asks which scene is the main scene. Choose **Select Current**. The game window opens and shows your logo and label.

The scene tree now looks like this:

```text
Main (Node2D)
├── Sprite2D
└── Label
```

Now add behaviour. Right-click `Sprite2D` and choose **Attach Script**. Accept the suggested path `res://sprite_2d.gd`, pick the **Empty** template if offered, and click **Create**. The Script screen opens. Replace the contents with:

```gdscript
extends Sprite2D

## How fast the logo spins, in radians per second.
@export var spin_speed: float = 1.5


func _process(delta: float) -> void:
	rotation += spin_speed * delta
```

Run the project again. The logo spins.

Here is what each line does:

- `extends Sprite2D` says this script adds behaviour to a `Sprite2D`. The script can use everything a `Sprite2D` has, including its `rotation` property.
- The `##` line is a **documentation comment**. Godot shows it as a tooltip in the Inspector.
- `@export var spin_speed: float = 1.5` declares a variable and, because of `@export`, shows it in the Inspector, where you can change it without editing code. Select the sprite and try it.
- `func _process(delta: float) -> void:` defines a function Godot calls once every frame. `delta` is the number of seconds since the previous frame, about 0.0167 at 60 frames per second.
- `rotation += spin_speed * delta` turns the sprite. Multiplying by `delta` makes the speed the same on a fast computer and a slow one: 1.5 radians each second, however many frames that second contains. Chapter 6 explains this in detail.

### 1.7 Getting help

Three sources answer nearly every question:

1. **The built-in class reference** (F1). Every node, method and property, with descriptions and often examples.
2. **The official manual** at [docs.godotengine.org](https://docs.godotengine.org/en/stable/). Its *Getting Started* section includes two complete tutorial games, *Dodge the Creeps* (2D) and *Squash the Creeps* (3D), which make a good companion to this book.
3. **The community**: the official forum at forum.godotengine.org, and the community pages linked from godotengine.org. Search before you ask, and say which Godot version you use when you do.

When you ask for help, include the exact error from the Debugger panel, the script, and the scene tree. Most problems are visible in those three things.

### Common mistakes

- **Following a Godot 3 tutorial.** Godot 3 code uses different node names and syntax. Check the version of every tutorial.
- **Moving files outside Godot.** Moving or renaming files in your operating system can break references. Use the FileSystem dock.
- **Committing the `.godot/` folder.** It is a cache, it is large, and it causes merge conflicts.
- **Forgetting to save before running.** Godot saves open scenes when you run, but unsaved new scenes need a file name first.
- **Forgetting `delta`.** Movement that does not multiply by `delta` runs faster on faster computers.

### Summary

- Godot is a free, MIT-licensed engine whose games are built from nodes arranged in scenes, given behaviour by scripts and fed data by resources.
- A project is a folder with `project.godot`; inside the game it is `res://`.
- Choose the renderer by target: Compatibility for web and most 2D, Forward+ for desktop 3D, Mobile for phones and VR.
- F5 runs the project, F6 runs the current scene, F8 stops (Cmd+B, Cmd+R and Cmd+. on macOS).
- `_process(delta)` runs every frame; multiply speeds by `delta`.

### Exercises

1. Change the spinning logo so that it spins anticlockwise at half the speed, without editing the script.
2. Add a second `Sprite2D` with the same texture and script, placed at `(300, 324)`, and give it a different spin speed. What does this show about scripts and nodes?
3. Modify the script so that the logo also slowly grows, increasing its `scale` by 10 percent of its original size every second.
4. Find, in the built-in class reference, the `Sprite2D` property that mirrors the image horizontally. What is it called, and what type is it?
5. You are making a 2D puzzle game that you want to publish on the web and on old laptops. Which renderer should you choose, and why?

## Chapter 2: Nodes, scenes and the scene tree

Godot’s central idea is that a game is a tree of small, single-purpose nodes, and that any branch of that tree can be saved as a scene and reused. This chapter explains nodes, how they form a tree, the order in which Godot calls their functions, how scripts find other nodes, and how to create and destroy nodes while the game runs.

### 2.1 Nodes

A **node** is an object with a name, a type, properties and, optionally, a script. Each node type does one job. A `Sprite2D` draws an image. A `Timer` counts down and announces when it reaches zero. An `AudioStreamPlayer` plays a sound. A `CollisionShape2D` gives a physics body its shape.

Node types form an inheritance hierarchy. Every node type extends `Node`, and three branches cover nearly everything you will use:

| Branch | Base type | Used for | Examples |
| --- | --- | --- | --- |
| 2D | `Node2D` | Anything positioned in a 2D world | `Sprite2D`, `CharacterBody2D`, `Camera2D`, `TileMapLayer` |
| 3D | `Node3D` | Anything positioned in a 3D world | `MeshInstance3D`, `CharacterBody3D`, `Camera3D`, `DirectionalLight3D` |
| UI | `Control` | User interface laid out in rectangles | `Label`, `Button`, `VBoxContainer`, `TextureRect` |
| None | `Node` | Logic with no position | `Timer`, `AudioStreamPlayer`, `AnimationPlayer`, `HTTPRequest` |

Inheritance means that a `CharacterBody2D` has everything a `Node2D` has (a `position`, `rotation`, `scale`), plus everything specific to physics bodies. The Inspector shows these inherited properties in sections, one per class in the chain, which is a quick way to see what a node can do.

### 2.2 The scene tree

While your game runs, every active node sits in one tree called the **scene tree**. Its root is a `Window` node that Godot creates. Your main scene is added as a child of the root, and everything else hangs beneath it.

The tree is not only organisation. Three behaviours follow from it:

1. **Transforms are inherited.** A child’s position, rotation and scale are relative to its parent. Move a `Player` node and its sprite, collision shape and camera move with it.
2. **Drawing order follows the tree.** In 2D, Godot draws nodes in tree order from top to bottom, so later siblings appear in front of earlier ones and children appear in front of their parent. The `z_index` property overrides this when you need it.
3. **Lifetimes are shared.** Removing or freeing a node removes or frees all its children too.

### 2.3 Scenes

A **scene** is a tree of nodes saved to a `.tscn` file. A scene can be the whole level, or it can be one small thing: a coin, a bullet, an enemy, a health bar. Any scene can be placed inside another scene as a single node. This is called **instancing**, and an instanced scene shows a clapperboard icon in the Scene dock.

Think of a scene as a blueprint and each instance as a copy built from it. Change the coin scene, and every coin in every level changes. Change one instance’s properties in the Inspector, and only that coin changes; Godot shows a revert arrow beside the overridden property.

Two editor features help when you work with instances:

- **Editable Children** (right-click an instance) shows the instance’s internal nodes so you can tweak them in this one copy. Use it sparingly; it couples the outer scene to the inner scene’s structure.
- **New Inherited Scene** (Scene menu) creates a scene that extends another one, the scene equivalent of class inheritance. A `goblin_archer.tscn` can inherit from `goblin.tscn` and add a bow.

A good scene is self-contained. It should work when you run it alone with F6, and it should not depend on the exact layout of whatever scene contains it. Section 2.8 and Chapter 5 show how to keep scenes independent.

### 2.4 The node lifecycle

Godot calls certain functions on a node at certain moments. You define the ones you need in a script; their names start with an underscore.

| Function | When Godot calls it | Typical use |
| --- | --- | --- |
| `_init()` | When the object is created in memory, before it is in the tree | Setting default values that do not need other nodes |
| `_enter_tree()` | Each time the node is added to the tree | Rarely needed; registering with a parent |
| `_ready()` | Once, the first time the node and all its children are in the tree | Finding other nodes, connecting signals, initial setup |
| `_process(delta)` | Every rendered frame | Visual updates, timers, non-physics logic |
| `_physics_process(delta)` | Every physics tick, 60 times a second by default | Movement and anything that touches physics |
| `_input(event)` and `_unhandled_input(event)` | When an input event arrives | Responding to key presses and clicks (Chapter 6) |
| `_exit_tree()` | When the node is removed from the tree | Cleaning up |

The order matters when nodes depend on each other. `_enter_tree()` runs from the top of the tree down: parents before children. `_ready()` runs from the bottom up: a node’s children are all ready before the node itself. That is why a parent can safely reach into its children in `_ready()`.

The following script, attached to three nodes named `Parent`, `ChildA` and `ChildB` (with the children under the parent), prints the order:

```gdscript
extends Node


func _enter_tree() -> void:
	print("enter_tree: ", name)


func _ready() -> void:
	print("ready: ", name)
```

The Output panel shows:

```text
enter_tree: Parent
enter_tree: ChildA
enter_tree: ChildB
ready: ChildA
ready: ChildB
ready: Parent
```

### 2.5 Finding other nodes from a script

A script often needs another node: the player’s sprite, the score label, the level’s spawn point. Godot gives you several ways to reach it.

**By path, with `get_node()` or `$`.** A **node path** is like a file path through the tree, relative to the node the script is on. `$Sprite2D` is shorthand for `get_node("Sprite2D")`. Use quotes when the name has spaces: `$"Health Bar"`. Use `..` to go up: `$"../Enemy"` is a sibling.

**By unique name, with `%`.** Right-click a node in the Scene dock and choose **Access as Unique Name**. A `%` appears beside it, and any script in the same scene can reach it with `%ScoreLabel`, however deeply it is nested. This survives reorganising the tree, which makes it the most robust option inside a scene.

**Through the tree’s helpers.** `get_parent()`, `get_children()`, `find_child("Name")` and, from Chapter 5, groups.

Cache the nodes you use often in variables. The `@onready` annotation delays a variable’s initialisation until just before `_ready()` runs, when the children exist:

```gdscript
extends Node2D

@onready var sprite: Sprite2D = $Sprite2D
@onready var score_label: Label = %ScoreLabel


func _ready() -> void:
	score_label.text = "Score: 0"
	sprite.modulate = Color.GOLD
```

Without `@onready`, the variable would be set when the script object is created, before it enters the tree, and `$Sprite2D` would fail.

Prefer reaching **down** the tree (to your own children) over reaching **up** or **across** it. A coin that does `get_node("/root/Main/UI/Score")` breaks the moment you rename `UI` or test the coin alone. Section 2.8 states the rule.

### 2.6 Creating and freeing nodes in code

To create a node while the game runs, construct it with `new()`, configure it and add it to the tree with `add_child()`:

```gdscript
# Fragment: inside any node's script
var timer := Timer.new()
timer.wait_time = 2.0
timer.one_shot = true
add_child(timer)
timer.start()
```

To create a copy of a whole scene, load it as a `PackedScene` and call `instantiate()`:

```gdscript
# Fragment: inside any node's script
var coin_scene: PackedScene = load("res://coin/coin.tscn")
var coin := coin_scene.instantiate() as Node2D
coin.position = Vector2(200, 100)
add_child(coin)
```

`load()` reads the file when that line runs. `preload()` reads it when the script itself is loaded, which avoids a pause during play; it needs a constant path. Use `preload()` for scenes you know you will need, usually as a constant at the top of the script.

To destroy a node, call `queue_free()`. Godot frees it at the end of the current frame, after everything that might still be using it has finished. There is also `free()`, which destroys the node immediately, but calling it on a node that is busy (inside a physics callback, for example) causes errors. Use `queue_free()` unless you have a specific reason not to.

A freed node is gone, and any variable still pointing to it now holds an invalid reference. Use `is_instance_valid(node)` to check when you cannot be sure.

### 2.7 Changing the whole scene

To go from the title screen to the first level, or from one level to the next, ask the tree to swap its current scene:

```gdscript
# Fragment
get_tree().change_scene_to_file("res://levels/level_2.tscn")
```

`change_scene_to_packed()` does the same with a `PackedScene` you already loaded, and `get_tree().reload_current_scene()` restarts the current one, which is the simplest way to implement “try again”. The old scene is freed, so anything you need to keep (the score, settings) must live somewhere else; Chapter 5 introduces autoloads for exactly that.

### 2.8 Worked example: a coin field

This example builds a reusable coin scene and a spawner that scatters copies of it.

**The coin scene.** Create a new scene with a `Node2D` root named `Coin`, add a `Sprite2D` child using `icon.svg` with **Scale** `(0.3, 0.3)`, and save it as `res://coin/coin.tscn`. Attach this script to the root:

```gdscript
extends Node2D

@export var bob_height: float = 6.0
@export var bob_speed: float = 3.0

var _time: float = 0.0
var _start_y: float = 0.0


func _ready() -> void:
	_start_y = position.y
	# Start each coin at a different point in its bob so they do not move in lockstep.
	_time = randf() * TAU


func _process(delta: float) -> void:
	_time += delta * bob_speed
	position.y = _start_y + sin(_time) * bob_height
```

Run the coin scene alone with F6 (move it away from the corner first): it bobs. It does not depend on anything outside itself.

**The spawner.** Create a scene with a `Node2D` root named `CoinField`, save it as `res://coin/coin_field.tscn` and attach:

```gdscript
extends Node2D

const COIN_SCENE: PackedScene = preload("res://coin/coin.tscn")

@export var coin_count: int = 20
@export var area_size: Vector2 = Vector2(1000, 500)


func _ready() -> void:
	for i in coin_count:
		var coin := COIN_SCENE.instantiate() as Node2D
		coin.position = Vector2(
			randf_range(50.0, area_size.x),
			randf_range(50.0, area_size.y)
		)
		add_child(coin)
```

Run it: twenty coins appear in random places, each bobbing on its own rhythm. Each coin sets `_start_y` in its own `_ready()`, which runs when it is added with `add_child()`, after the spawner has set its position. That ordering is why the bob is centred on the random spot.

The design follows the rule Godot programmers summarise as **“call down, signal up”**. A parent may reach into its children and call their functions, because it created them and knows they exist. A child should not reach up into its parent; instead it announces events with a signal, and whoever cares listens. The coin knows nothing about the field. Chapter 5 adds the signal half.

### Common mistakes

- **Using `$Child` outside `@onready` or `_ready()`.** At the time ordinary member variables are initialised, the node is not in the tree, so the path cannot resolve.
- **Absolute paths such as `/root/Main/Player`.** They break whenever the tree changes. Use unique names, exported node references (Chapter 4), groups or signals.
- **Instancing a scene and forgetting `add_child()`.** The node exists in memory but is not in the tree, so it never appears and its `_ready()` never runs. It also leaks memory unless freed.
- **Calling `free()` during physics or signal callbacks.** Use `queue_free()`.
- **Keeping a reference to a freed node.** Accessing it raises “Attempt to call function on a previously freed instance”. Check with `is_instance_valid()` or clear the variable when the node leaves.

### Summary

- Nodes are single-purpose objects; scenes are saved trees of nodes; instancing places a scene inside another as one node.
- Transforms, drawing order and lifetimes all follow the tree.
- `_enter_tree()` runs parents first; `_ready()` runs children first; `_process()` runs each frame; `_physics_process()` runs each physics tick.
- Reach nodes with `$Path`, `%UniqueName` or helpers, and cache them with `@onready`.
- Create nodes with `new()` or `PackedScene.instantiate()`, add them with `add_child()`, and remove them with `queue_free()`.
- Call down, signal up.

### Exercises

1. A scene has a root `Level`, with children `Player` and `HUD`, and `HUD` has a child `HealthBar`. Write the path a script on `Player` would use to reach `HealthBar`, and explain why the unique-name approach would be better.
2. Predict the full output of the lifecycle script in Section 2.4 if `ChildA` itself has a child named `Grandchild` with the same script.
3. Change the coin spawner so that coins are placed on a regular grid of 5 columns and 4 rows, 150 pixels apart, starting at `(150, 100)`, instead of randomly.
4. Add a `Timer` to the `CoinField` scene in code (not in the editor) that removes one random coin every second until none are left.
5. Why does `preload()` require a constant path while `load()` accepts any string expression?

## Chapter 3: GDScript basics

GDScript is Godot's own scripting language, designed to fit the engine tightly: nodes, signals, vectors and resources are part of the language rather than add-ons. Its syntax uses indentation like Python's, so blocks are marked by tabs, not braces. This chapter covers the core of the language: variables and types, operators, strings, decisions, loops, functions, arrays and dictionaries. Chapter 4 then covers typed code, classes and the features that keep a larger project tidy.

### 3.1 A place to experiment

You can test small pieces of GDScript without making a scene. Create a script file `res://scratch.gd`, open it in the Script screen and write:

```gdscript
@tool
extends EditorScript


func _run() -> void:
	print("Hello from the editor")
	print(2 + 3)
```

With the script open, choose **File > Run** in the Script screen (Ctrl+Shift+X). The output appears in the Output panel. `@tool` lets the script run inside the editor, and `EditorScript` is a class meant for exactly this kind of one-off script. Every example in this chapter that does not need a scene can be pasted into `_run()` and tried this way.

### 3.2 The shape of a script

A GDScript file is a class. Its usual layout, following the official style guide, is:

```gdscript
class_name Player   # optional: gives the class a global name (Chapter 4)
extends CharacterBody2D  # the node or class this script builds on

## A doc comment describing the class.

signal died  # signals (Chapter 5)

enum State { IDLE, RUN, JUMP }  # enums

const MAX_HEALTH: int = 5  # constants

@export var speed: float = 200.0  # exported variables

var health: int = MAX_HEALTH  # ordinary member variables

@onready var sprite: Sprite2D = $Sprite2D  # @onready variables


func _ready() -> void:  # built-in callbacks first
	pass


func take_damage(amount: int) -> void:  # then your own functions
	health -= amount
```

Comments start with `#` and run to the end of the line. Comments that start with `##` are documentation comments, which Godot shows in the Inspector and in the built-in help for your class. Two blank lines separate functions. `pass` is a statement that does nothing, used where the language needs a statement but you have none yet.

Indentation uses tabs (the editor inserts them for you). Mixing tabs and spaces in one file is an error.

### 3.3 Variables, constants and types

Declare a variable with `var` and a constant with `const`:

```gdscript
# Fragment
var lives = 3
var player_name = "Ada"
const GRAVITY = 980.0
```

A plain `var` can hold any type and can change type later. You can, and usually should, state the type, either explicitly with `: Type` or by letting Godot infer it from the value with `:=`:

```gdscript
# Fragment
var lives: int = 3        # explicit type
var speed := 250.0        # inferred as float
var player_name := "Ada"  # inferred as String
```

A typed variable can only ever hold that type, and the editor catches mistakes before you run the game. Chapter 4 explains the benefits in full; from here on, this book types nearly everything.

The built-in types you will use most are:

| Type | Holds | Example |
| --- | --- | --- |
| `bool` | `true` or `false` | `var on_floor := false` |
| `int` | Whole numbers, 64-bit | `var coins := 0` |
| `float` | Decimal numbers, 64-bit | `var speed := 300.0` |
| `String` | Text | `var title := "Level 1"` |
| `StringName` | Text compared quickly, used for names and actions | `&"jump"` |
| `NodePath` | A path to a node | `^"Player/Sprite2D"` |
| `Vector2`, `Vector2i` | A 2D vector of floats, or of ints | `Vector2(3.0, 4.0)` |
| `Vector3`, `Vector3i` | A 3D vector | `Vector3.UP` |
| `Color` | An RGBA colour | `Color(1, 0.5, 0)`, `Color.RED` |
| `Array`, `Dictionary` | Collections (Section 3.9) | `[1, 2, 3]`, `{"hp": 10}` |
| `Object` and its subclasses | Nodes, resources and other engine objects | `Node`, `Texture2D` |

`null` means "no value". Only variables of `Variant` (untyped), `Object` and object subclass types can hold `null`; an `int` or a `Vector2` cannot.

Note the decimal point: `300.0` is a `float` and `300` is an `int`. It matters for division, as the next section shows.

Vectors deserve a special mention because games use them everywhere. A `Vector2` has `x` and `y` components and supports arithmetic and many helper methods:

```gdscript
# Fragment
var a := Vector2(3.0, 4.0)
print(a.length())                 # 5.0
print(a.normalized())             # (0.6, 0.8)
print(a * 2.0)                    # (6.0, 8.0)
print(a.distance_to(Vector2.ZERO)) # 5.0
print(Vector2.RIGHT.angle())      # 0.0 (radians)
```

In Godot 2D, the y axis points **down**: `Vector2.DOWN` is `(0, 1)`. *Game Programming Fundamentals* covers the mathematics of vectors in depth.

### 3.4 Operators

| Operators | Meaning | Notes |
| --- | --- | --- |
| `+ - * /` | Arithmetic | `int / int` gives an `int`: `7 / 2` is `3` |
| `%` | Remainder of integer division | `7 % 3` is `1`; use `fmod()` for floats and `posmod()` for an always-positive result |
| `**` | Power | `2 ** 10` is `1024`; it groups left to right, so add parentheses when chaining |
| `== != < > <= >=` | Comparison | Compare floats with `is_equal_approx()` rather than `==` |
| `and or not` | Logic | `&&`, \` |
| `in`, `not in` | Membership | `"a" in ["a", "b"]` is `true` |
| `is` | Type test | `node is Sprite2D` |
| `= += -= *= /=` | Assignment |  |

Integer division is a classic bug. `var half := 7 / 2` stores `3`, and Godot shows an **Integer Division** warning. Write `7 / 2.0` or `float(7) / 2` when you want `3.5`.

GDScript also has an inline conditional expression:

```gdscript
# Fragment
var health := 0
var status := "dead" if health <= 0 else "alive"
```

### 3.5 Strings

Strings are written in double or single quotes. Join them with `+`, but convert numbers first with `str()`:

```gdscript
# Fragment
var coins := 12
print("Coins: " + str(coins))
```

For anything longer, use the `%` formatting operator with an array of values, or `format()` with placeholders:

```gdscript
# Fragment
var player := "Ada"
var time := 83.456
print("%s finished in %.1f seconds" % [player, time])  # Ada finished in 83.5 seconds
print("%03d" % 7)                                       # 007
print("{name} has {n} coins".format({"name": player, "n": 12}))
```

Useful string methods include `length()`, `to_upper()`, `to_lower()`, `split(",")`, `strip_edges()`, `begins_with()`, `contains()`, `replace()`, `to_int()` and `to_float()`. Multiline strings use triple quotes, `"""like this"""`. Do not use a triple-quoted string as a block comment: Godot 4.8 warns about it, because a string on its own line is a statement that does nothing. Use `#` lines instead.

### 3.6 Decisions: if and match

```gdscript
# Fragment
var score := 750
if score >= 1000:
	print("Gold")
elif score >= 500:
	print("Silver")
else:
	print("Bronze")
```

`match` compares one value against a list of patterns, top to bottom, and runs the first branch that fits. It is GDScript's version of a switch statement, and more powerful:

```gdscript
# Fragment
var command := ["move", 3, 4]
match command:
	["jump"]:
		print("Jump!")
	["move", var x, var y]:
		print("Move by ", x, ", ", y)
	["say", ..]:
		print("Something to say")
	_:
		print("Unknown command")
```

The patterns here show the main forms: a literal array, an array that **binds** its elements to new variables (`var x`), an open-ended array (`..` matches any remaining elements) and the wildcard `_`, which matches anything. Patterns can also be plain values (`1, 2, 3:` matches any of the three), dictionaries (`{"type": "coin", "value": var v}:`) and can carry a **guard** with `when`:

```gdscript
# Fragment
var damage := 35
match damage:
	0:
		print("Missed")
	var d when d >= 30:
		print("Critical hit for ", d)
	_:
		print("Hit")
```

Unlike some languages, `match` does not fall through from one branch to the next.

### 3.7 Loops: for and while

`for` loops over anything that can be iterated: a number (counting from 0), a `range()`, an array, a dictionary's keys or a string's characters.

```gdscript
# Fragment
for i in 3:
	print(i)                  # 0, 1, 2

for i in range(2, 10, 3):
	print(i)                  # 2, 5, 8

for fruit in ["apple", "pear"]:
	print(fruit)

var prices := {"sword": 100, "shield": 80}
for item in prices:
	print(item, " costs ", prices[item])
```

You can give the loop variable a type: `for i: int in 10:`.

`while` repeats as long as a condition is true:

```gdscript
# Fragment
var n := 1
while n < 100:
	n *= 2
print(n)  # 128
```

`break` leaves a loop early and `continue` skips to the next iteration. Never write a `while` loop that waits for something to happen in the game, such as a key press: the loop blocks the whole engine, so the frame never ends and the game freezes. Use `_process()`, signals or `await` (Chapter 5) instead.

### 3.8 Functions

Define a function with `func`. Parameters can have types and default values, and the return type follows `->`:

```gdscript
# Fragment: functions at the top level of a script
func damage_after_armour(damage: int, armour: int = 0) -> int:
	return max(damage - armour, 1)


func greet(player_name: String) -> void:
	print("Welcome, ", player_name)
```

Call it with `damage_after_armour(10, 3)` or `damage_after_armour(10)`. A function declared `-> void` returns nothing. Functions are members of the script's class, so they can read and change the class's variables.

Godot 4.5 added **variadic** functions, which accept any number of extra arguments, collected into an array by a parameter written with `...`:

```gdscript
# Fragment
func total(first: int, ...rest: Array) -> int:
	var sum := first
	for value in rest:
		sum += value
	return sum
```

`total(1)` returns 1 and `total(1, 2, 3)` returns 6.

Functions are also values. Writing a function's name without parentheses gives a `Callable`, an object you can store, pass around and call later with `call()`. Callables matter for signals (Chapter 5) and for the array methods in the next section. You can also create a function inline with `func`, called a **lambda**:

```gdscript
# Fragment
var double := func(x: int) -> int: return x * 2
print(double.call(21))  # 42
```

Godot provides many global helper functions. The ones games use most are `abs()`, `min()`, `max()`, `clamp()`, `lerp()`, `move_toward()`, `snapped()`, `wrapi()`, `sin()`, `cos()`, `deg_to_rad()`, `randi_range()`, `randf_range()` and `randf()`. Typed versions such as `absf()`, `clampf()` and `clampi()` return a definite type, which keeps typed code free of warnings.

### 3.9 Arrays and dictionaries

An **array** is an ordered list. Arrays can hold mixed types, or be typed with `Array[Type]`:

```gdscript
# Fragment
var scores: Array[int] = [40, 95, 72]
scores.append(88)
print(scores.size())     # 4
print(scores[0])         # 40
print(scores[-1])        # 88 (negative indices count from the end)
print(95 in scores)      # true
scores.sort()            # [40, 72, 88, 95]
scores.erase(72)         # removes the value 72
scores.remove_at(0)      # removes the element at index 0
print(scores)            # [88, 95]
```

Arrays have functional methods that take a `Callable`:

```gdscript
# Fragment
var numbers: Array[int] = [1, 2, 3, 4, 5, 6]
var evens := numbers.filter(func(n: int) -> bool: return n % 2 == 0)       # [2, 4, 6]
var squares := numbers.map(func(n: int) -> int: return n * n)              # [1, 4, 9, 16, 25, 36]
var sum: int = numbers.reduce(func(acc: int, n: int) -> int: return acc + n, 0)  # 21
print(numbers.pick_random())  # one random element
```

`filter()` and `map()` return plain, untyped arrays, so assign their results with `:=` or to an untyped variable as shown. `sort_custom()` sorts with your own comparison: `enemies.sort_custom(func(a, b): return a.health < b.health)`.

A **dictionary** maps keys to values. Since Godot 4.4 dictionaries can be typed too, as `Dictionary[KeyType, ValueType]`:

```gdscript
# Fragment
var stock: Dictionary[String, int] = {"potion": 3, "arrow": 20}
stock["bomb"] = 2                    # add or replace
print(stock["arrow"])                # 20
print(stock.get("rope", 0))          # 0: get() with a default avoids an error
print(stock.has("potion"))           # true
stock.erase("potion")
for item in stock:
	print(item, ": ", stock[item])
```

Reading a key that does not exist with `stock["rope"]` raises an error; use `get()` with a default, or check with `has()` or `in` first.

One important rule: **arrays, dictionaries and objects are passed by reference.** If you pass an array to a function and the function appends to it, the caller's array changes, because both names refer to the same array. Use `duplicate()` to make an independent copy. Numbers, strings, vectors and colours are passed by value, so a function cannot change the caller's copy.

### 3.10 Worked example: a loot table

Many games pick a random reward with weighted chances: common items often, rare items seldom. This `EditorScript` builds a weighted loot table, rolls it 1,000 times and counts the results, using most of this chapter.

```gdscript
@tool
extends EditorScript

# Each entry is an item name and its weight. Higher weight means more likely.
const LOOT: Dictionary[String, int] = {
	"coin": 60,
	"potion": 25,
	"shield": 10,
	"crown": 5,
}


func roll(table: Dictionary[String, int]) -> String:
	var total_weight := 0
	for item in table:
		total_weight += table[item]
	var pick := randi_range(1, total_weight)
	for item in table:
		pick -= table[item]
		if pick <= 0:
			return item
	return ""  # Only reached if the table is empty.


func _run() -> void:
	var counts: Dictionary[String, int] = {}
	for i in 1000:
		var item := roll(LOOT)
		counts[item] = counts.get(item, 0) + 1
	for item in counts:
		print("%-8s %4d  (%.1f%%)" % [item, counts[item], counts[item] / 10.0])
```

The output varies with each run, but looks like:

```text
coin      604  (60.4%)
potion    247  (24.7%)
shield     98  (9.8%)
crown      51  (5.1%)
```

The roll works by choosing a random number from 1 to the total weight (100 here) and walking down the table, subtracting each weight, until the number drops to zero or below. A coin covers numbers 1 to 60, a potion 61 to 85, and so on. Dictionaries keep their insertion order in Godot, so the walk is predictable. `%-8s` left-aligns the name in a column 8 characters wide, `%4d` right-aligns the count in 4 characters, and `%%` prints a literal percent sign. `counts[item] / 10.0` uses a float divisor to avoid integer division.

### Common mistakes

- **Integer division.** `3 / 4` is `0`. Use a float on one side.
- **Comparing floats with `==`.** `0.1 + 0.2 == 0.3` is `false` because of rounding. Use `is_equal_approx()`.
- **Joining a string and a number with `+`.** `"Score: " + 5` is an error. Use `str(5)` or `%` formatting.
- **Reading a missing dictionary key with `[]`.** Use `get(key, default)`.
- **Mutating a shared array by accident.** Arrays are references; `duplicate()` when you need a copy.
- **A `while` loop that waits for the game.** It freezes the engine. Let the engine call you each frame instead.
- **Mixing tabs and spaces.** Pasted code from the web often uses spaces. Use **Edit > Convert Indent to Tabs** in the Script screen.

### Summary

- GDScript files are classes laid out as: `class_name`, `extends`, signals, enums, constants, exported variables, variables, `@onready` variables, then functions.
- Declare with `var` and `const`; type with `: Type` or infer with `:=`.
- `int / int` is integer division; `**` is power; `in`, `is`, `and`, `or` and `not` are words.
- `if`/`elif`/`else`, `match` (with binding, `..`, `_` and `when` guards), `for`, `while`, `break` and `continue` control flow.
- Functions take typed parameters with defaults and can be variadic; functions are `Callable` values, and lambdas create them inline.
- Arrays and dictionaries can be typed, are passed by reference, and have rich methods such as `filter()`, `map()`, `reduce()` and `get()`.

### Exercises

1. Without running it, work out what each line prints: `print(17 / 5)`, `print(17 % 5)`, `print(17 / 5.0)`, `print(2 ** 3 ** 2)`, `print(-7 % 3)`.
2. Write a function `grade(score: int) -> String` that returns `"A"` for 90 and above, `"B"` for 75 to 89, `"C"` for 50 to 74 and `"F"` otherwise, first with `if`/`elif` and then with `match` and `when` guards.
3. Given `var names: Array[String] = ["slime", "bat", "skeleton", "rat"]`, use array methods (no loops) to produce an array of the names longer than three letters, in upper case.
4. Write a function `count_words(text: String) -> Dictionary[String, int]` that counts how often each word appears in a sentence, ignoring case. Test it on `"The cat saw the other cat"`.
5. Extend the loot table so that it never gives the same item twice in a row, by re-rolling when the result matches the previous one. What happens to the percentages, and why?
6. Explain why this function surprises its caller, and fix it so the caller's array is unchanged: `func add_bonus(items: Array) -> Array: items.append("bonus"); return items`.

## Chapter 4: Typed and structured GDScript

GDScript is **gradually typed**: you can leave types out, or state them everywhere. This chapter makes the case for stating them, then covers the features that give a growing project its structure: classes and inheritance, `class_name`, static members, abstract classes, enums, properties with setters and getters, and exported variables.

### 4.1 Why type your code

Compare two versions of the same function:

```gdscript
# Fragment
func heal(target, amount):
	target.helth += amount


func heal_typed(target: Player, amount: int) -> void:
	target.helth += amount
```

The first is accepted by the editor and fails only when the game runs and reaches that line, perhaps an hour into a play session. The second is underlined in red as you type it, because Godot knows `Player` has no property called `helth`. Static typing gives you four things:

1. **Earlier errors.** Mistyped names, wrong argument types and missing return values are caught in the editor.
2. **Better autocompletion.** When Godot knows a variable is a `CharacterBody2D`, it can list its methods.
3. **Speed.** Typed code lets Godot use faster, specialised instructions. The gain is real in tight loops.
4. **Readable intent.** A signature such as `func spawn(scene: PackedScene, at: Vector2) -> Node2D` documents itself.

The script editor shows the result line by line. In the line-number gutter, lines Godot can fully check are marked as **safe** (green numbers by default) and lines it cannot are left grey. A grey line is not wrong; it is a line Godot is taking on trust.

To make typing a habit, turn on the warning for untyped code: open **Project > Project Settings**, switch on **Advanced Settings**, go to **Debug > GDScript** and set **Untyped Declaration** to **Warn** (or **Error** if you want it enforced). Some teams also enable **Inferred Declaration** to require explicit types instead of `:=`.

### 4.2 Typing in practice

You have already seen most of the syntax:

```gdscript
# Fragment: members and functions of a script
var speed: float = 200.0
var direction := Vector2.RIGHT                    # inferred Vector2
var enemies: Array[Enemy] = []
var scores: Dictionary[String, int] = {}


func find_nearest(from: Vector2, candidates: Array[Node2D]) -> Node2D:
	var best: Node2D = null
	var best_distance := INF
	for candidate in candidates:
		var d := from.distance_to(candidate.global_position)
		if d < best_distance:
			best = candidate
			best_distance = d
	return best
```

Three details trip people up.

**Inference needs a known type.** `var x := some_dictionary["key"]` fails with “Cannot infer the type”, because a dictionary lookup on an untyped dictionary returns `Variant`. State the type instead: `var x: int = some_dictionary["key"]`.

**Casting with `as`.** `as` converts an object to a more specific type, and gives `null` if the object is not of that type. Combine it with a check:

```gdscript
# Fragment
func _on_body_entered(body: Node2D) -> void:
	var player := body as Player
	if player == null:
		return
	player.collect_coin()
```

The `is` operator tests without converting: `if body is Player:`. Inside that `if`, Godot does not narrow the type automatically, so cast if you need `Player` members with full checking.

**Typed arrays are strict.** You cannot assign an untyped `Array` to a variable of type `Array[int]`, even if every element is an integer. Methods that return plain arrays, such as `filter()`, need a typed copy if you want one: `var evens: Array[int] = []; evens.assign(numbers.filter(is_even))`.

### 4.3 Classes

Every script file is a class. A script that `extends Node2D` defines an unnamed class that inherits from `Node2D`. To give it a global name, add `class_name`:

```gdscript
class_name Enemy
extends CharacterBody2D

var health: int = 3


func take_damage(amount: int) -> void:
	health -= amount
	if health <= 0:
		queue_free()
```

Now `Enemy` is a type everywhere in the project. You can write `var target: Enemy`, test `if body is Enemy`, create it with `Enemy.new()`, and it appears in the **Create New Node** dialog. Give `class_name` to scripts you want to refer to by type; leave it off one-off scripts such as a level’s controller.

**Inheritance.** A script can extend another script, by class name or by path:

```gdscript
class_name FlyingEnemy
extends Enemy

@export var hover_height: float = 40.0


func take_damage(amount: int) -> void:
	# Flying enemies take double damage, then run the normal logic.
	super(amount * 2)
```

`super(...)` inside a function calls the parent class’s version of the same function. Use `super.other_function()` to call a different parent function. Engine callbacks such as `_ready()` and `_process()` are called on every class in the chain automatically only for the engine’s own classes; if both a parent script and a child script define `_ready()`, only the child’s runs unless the child calls `super()`.

**Constructors.** `_init()` runs when an object is created. It can take arguments when you create objects with `new()`, but nodes that Godot instantiates from scenes are created with no arguments, so a node’s `_init()` must have defaults for every parameter. For node setup, prefer exported variables and `_ready()`.

**Objects that are not nodes.** Not everything should be a node. For plain data and logic, extend `RefCounted`: such objects are freed automatically when nothing refers to them any more. Extend `Resource` (Chapter 10) when the data should be saved and edited in the Inspector. Extending `Object` directly means you must free the object yourself.

**Inner classes.** A script can define small helper classes inside itself with `class`:

```gdscript
# Fragment: inside a script
class Hit:
	var amount: int
	var critical: bool

	func _init(p_amount: int, p_critical: bool) -> void:
		amount = p_amount
		critical = p_critical
```

Create one with `Hit.new(5, true)`. From other scripts, if the outer script has `class_name Combat`, the inner class is `Combat.Hit`.

**Static members.** `static func` belongs to the class, not to an instance, and can be called as `ClassName.function()`. Since Godot 4.1, `static var` holds a value shared by every instance. Static functions cannot use instance variables or `self`.

```gdscript
class_name MathUtil
extends RefCounted

static var calls: int = 0


static func percent(part: float, whole: float) -> float:
	calls += 1
	return 0.0 if is_zero_approx(whole) else part / whole * 100.0
```

**Abstract classes.** Godot 4.5 added the `@abstract` annotation. An abstract class cannot be instantiated, only extended, and an abstract method has no body and must be implemented by every concrete subclass. Section 4.8 uses both.

### 4.4 Enums

An enum gives names to a set of related integer values:

```gdscript
# Fragment
enum State { IDLE, RUN, JUMP, FALL }

var state: State = State.IDLE
```

The values count from 0 unless you assign them (`enum Rarity { COMMON = 1, RARE = 5 }`). A named enum is also a type, as `var state: State` shows, and it is a dictionary at runtime: `State.keys()` returns `["IDLE", "RUN", "JUMP", "FALL"]`, handy for printing. An enum declared in a class with a `class_name` can be used elsewhere as `Player.State.RUN`. Exporting a variable of an enum type shows a dropdown in the Inspector.

### 4.5 Properties: setters and getters

Sometimes assigning a variable should do something: clamp the value, update a health bar, announce a change. GDScript lets you attach code to a variable:

```gdscript
class_name HealthStat
extends RefCounted

var max_health: int = 10

var health: int = 10:
	set(value):
		health = clampi(value, 0, max_health)
	get:
		return health

var is_dead: bool:
	get:
		return health == 0
```

Now `stat.health -= 50` stores 0, never a negative number, and `stat.is_dead` is computed on demand. Inside its own setter, assigning to `health` sets the stored value directly without calling the setter again, so there is no infinite loop. Everywhere else, including other functions of the same class, assignment goes through the setter.

One trap: setters on a node’s exported variables run when the scene loads, before `_ready()`, so a setter that touches child nodes will find them missing. Guard such code with `if is_node_ready():`, or apply the value again in `_ready()`.

### 4.6 Exported variables

`@export` makes a variable editable in the Inspector and saves its value in the scene. It is how designers (including you, later) tune a game without editing code. The type decides the editor widget, and further annotations refine it:

```gdscript
# Fragment: exported members
@export var speed: float = 300.0
@export var player_name: String = "Ada"
@export var tint: Color = Color.WHITE
@export var bullet_scene: PackedScene
@export var target: Node2D                       # pick a node in the scene
@export_range(0, 100, 1) var volume: int = 80     # a slider from 0 to 100
@export_range(0.0, 2.0, 0.05, "or_greater") var gravity_scale: float = 1.0
@export_enum("Easy", "Normal", "Hard") var difficulty: int = 1
@export_file("*.json") var level_data: String
@export_multiline var description: String

@export_group("Jump")
@export var jump_height: float = 96.0
@export var coyote_time: float = 0.1
```

`@export_group` gathers the following exports under a collapsible heading. Exporting a **node** type (`@export var target: Node2D`) is often better than a hard-coded path: you assign the node by dragging it in the Inspector, and the reference survives renames. `@export_tool_button` (Godot 4.4 and later) adds a clickable button to the Inspector for `@tool` scripts, useful for editor helpers such as “regenerate level”.

### 4.7 Annotations at a glance

Annotations start with `@` and modify the line or declaration that follows. The ones you will meet in this book:

| Annotation | Effect |
| --- | --- |
| `@export` and the `@export_*` family | Show and save a variable in the Inspector |
| `@onready` | Initialise a variable just before `_ready()` |
| `@tool` | Run the script in the editor as well as the game |
| `@icon("res://path.svg")` | Give a `class_name` its own icon in the editor |
| `@abstract` | Mark a class or method as abstract (4.5 and later) |
| `@warning_ignore("warning_name")` | Silence one warning on the next line |
| `@static_unload` | Allow a script’s static variables to be freed when unused |
| `@rpc` | Mark a function callable over the network in multiplayer games |

### 4.8 Worked example: a typed weapon hierarchy

This example models weapons with an abstract base class and two concrete subclasses, then uses them through a typed array. None of these classes are nodes, so they extend `RefCounted`.

`res://weapons/weapon.gd`:

```gdscript
@abstract
class_name Weapon
extends RefCounted
## Base class for every weapon. Subclasses must implement get_damage().

enum DamageType { SLASH, PIERCE, FIRE }

var weapon_name: String
var damage_type: DamageType


func _init(p_name: String, p_type: DamageType) -> void:
	weapon_name = p_name
	damage_type = p_type


@abstract func get_damage(distance: float) -> int


func describe() -> String:
	return "%s (%s)" % [weapon_name, DamageType.keys()[damage_type]]
```

`res://weapons/sword.gd`:

```gdscript
class_name Sword
extends Weapon

var base_damage: int


func _init(p_name: String, p_damage: int) -> void:
	super(p_name, DamageType.SLASH)
	base_damage = p_damage


func get_damage(distance: float) -> int:
	# A sword only reaches 1.5 metres.
	return base_damage if distance <= 1.5 else 0
```

`res://weapons/bow.gd`:

```gdscript
class_name Bow
extends Weapon

var base_damage: int
var max_range: float


func _init(p_name: String, p_damage: int, p_range: float) -> void:
	super(p_name, DamageType.PIERCE)
	base_damage = p_damage
	max_range = p_range


func get_damage(distance: float) -> int:
	# Damage falls off linearly to zero at max_range.
	if distance >= max_range:
		return 0
	return roundi(base_damage * (1.0 - distance / max_range))
```

And an `EditorScript` to try them:

```gdscript
@tool
extends EditorScript


func _run() -> void:
	var arsenal: Array[Weapon] = [
		Sword.new("Short sword", 8),
		Bow.new("Longbow", 6, 30.0),
	]
	for distance: float in [1.0, 10.0, 25.0]:
		for weapon in arsenal:
			print("%5.1f m  %-25s %d" % [distance, weapon.describe(), weapon.get_damage(distance)])
```

Expected output:

```text
  1.0 m  Short sword (SLASH)       8
  1.0 m  Longbow (PIERCE)          6
 10.0 m  Short sword (SLASH)       0
 10.0 m  Longbow (PIERCE)          4
 25.0 m  Short sword (SLASH)       0
 25.0 m  Longbow (PIERCE)          1
```

(The bow at 1 metre gives 6 × (1 − 1/30) = 5.8, which rounds to 6; at 10 metres 4.0; at 25 metres 1.0.) The loop never asks which kind of weapon it holds: it calls `get_damage()` and each class answers in its own way. That is **polymorphism**, and the abstract base class guarantees every weapon can answer. Writing `Weapon.new("Stick", Weapon.DamageType.SLASH)` is an error, because `Weapon` is abstract, and a subclass that forgets `get_damage()` is reported as an error too.

In a real game you might make weapons `Resource` subclasses instead, so designers could create and tune them in the Inspector. Chapter 10 shows how.

### 4.9 Style

Godot’s official GDScript style guide keeps code across the community consistent. Its main rules:

- `snake_case` for files, variables, functions and signals; `PascalCase` for `class_name`, nodes and enum names; `CONSTANT_CASE` for constants and enum members.
- Prefix private members with an underscore (`_velocity`, `_update_animation()`). GDScript does not enforce privacy; the underscore is a signal to readers.
- Name signals in the past tense (`died`, `health_changed`) and signal handlers `_on_<node>_<signal>` (`_on_timer_timeout`).
- Keep lines under about 100 characters and use two blank lines between functions.
- Follow the member order shown in Section 3.2.

### Common mistakes

- **`:=` with a `Variant` value.** Godot cannot infer a type from an untyped source. Write the type explicitly.
- **Assigning a plain `Array` to `Array[T]`.** Use `assign()` or build the typed array directly.
- **Expecting a parent script’s `_ready()` to run.** If the child script defines `_ready()`, call `super()` in it.
- **Requiring constructor arguments on a node script.** Scenes instantiate nodes with no arguments; give every `_init()` parameter a default, or avoid `_init()` on nodes.
- **A setter that touches child nodes.** It runs before `_ready()` when the scene loads. Check `is_node_ready()`.
- **Overusing `class_name`.** Every `class_name` is a global name. Give it to types you reuse, not to every script.

### Summary

- Type variables, parameters and return values; let the editor catch mistakes and mark safe lines; enable the **Untyped Declaration** warning to build the habit.
- `as` casts (giving `null` on failure) and `is` tests type.
- `class_name` gives a script a global type; `extends` inherits; `super()` calls the parent; `RefCounted` suits plain objects.
- `static func` and `static var` belong to the class; `@abstract` marks classes and methods that subclasses must complete.
- Enums name integer values and act as types; setters and getters attach code to variables.
- `@export` and its variants expose tuned values in the Inspector, including node references.

### Exercises

1. Rewrite `func heal(target, amount): target.health += amount; return target.health` with full static typing, assuming `target` is a `Player`.
2. Explain why `var data := JSON.parse_string(text)` reports an error while `var data: Variant = JSON.parse_string(text)` does not.
3. Add a `Staff` weapon to Section 4.8 that deals `FIRE` damage, 10 points at any distance up to 12 metres and nothing beyond, and add it to the arsenal.
4. Write a `Player` property `level` with a setter that also sets `max_health` to `10 + level * 2` and refills `health`, using the `HealthStat` pattern.
5. You have an exported variable `@export var color: Color` on a node whose setter changes `$Sprite2D.modulate`. The game crashes on load with “Invalid assignment of property ‘modulate’ on a base object of type ‘null instance’”. Explain why and fix it.
6. Which kind of class (node, `RefCounted` or `Resource`) would you use for: (a) a projectile flying across the screen; (b) a pathfinding helper that computes a route and returns it; (c) a description of an enemy type that designers tune in the Inspector?

## Chapter 5: Signals, groups and autoloads

Chapter 2 ended with a rule: call down, signal up. This chapter supplies the tools for the second half. **Signals** let a node announce that something happened without knowing who is listening. **`await`** lets a function pause until a signal fires. **Groups** let you address many nodes at once by a tag. **Autoloads** give you nodes that live for the whole game, for state that must survive scene changes. Together they let you build scenes that do not depend on each other’s internals.

### 5.1 Signals

A **signal** is a message a node emits when something happens: a button was pressed, a timer ran out, a body entered an area, the player died. Other nodes **connect** functions to the signal, and Godot calls those functions each time the signal is emitted. The emitter does not know or care who is connected. This is the observer pattern, built into the engine.

Many nodes come with signals. A few you will use constantly:

| Node | Signal | Emitted when |
| --- | --- | --- |
| `BaseButton` (and `Button`) | `pressed()` | The button is clicked |
| `Timer` | `timeout()` | The timer reaches zero |
| `Area2D` and `Area3D` | `body_entered(body)` | A physics body enters the area |
| `AnimationPlayer` | `animation_finished(anim_name)` | An animation ends |
| `Node` | `tree_exiting()` | The node is about to leave the tree |
| `VisibleOnScreenNotifier2D` | `screen_exited()` | The node leaves the visible screen |

**Connecting in the editor.** Select the node, open the **Node** dock beside the Inspector, choose the **Signals** tab and double-click a signal. Pick the node whose script should receive it and click **Connect**. Godot adds a function such as `_on_button_pressed()` to that script, and a green connection icon appears beside it in the script editor’s gutter. Editor connections are saved in the scene file.

**Connecting in code.** A signal is a property of the node, and has a `connect()` method that takes a `Callable`:

```gdscript
extends Node2D

@onready var start_button: Button = $StartButton
@onready var timer: Timer = $Timer


func _ready() -> void:
	start_button.pressed.connect(_on_start_button_pressed)
	timer.timeout.connect(_on_timer_timeout)


func _on_start_button_pressed() -> void:
	timer.start(3.0)


func _on_timer_timeout() -> void:
	print("Three seconds passed")
```

Connect in code when the nodes are created at runtime, or when you want every connection visible in the script. Connect in the editor for fixed nodes in a scene if you prefer seeing them in the Node dock. Either is fine; mixing both for the same signal connects it twice.

`disconnect()` removes a connection and `is_connected()` tests for one. When a node is freed, Godot removes its connections automatically.

**Options when connecting.** Pass flags as the second argument. `CONNECT_ONE_SHOT` disconnects after the first emission; `CONNECT_DEFERRED` calls the function at the end of the frame instead of immediately, which avoids changing physics state in the middle of a physics callback:

```gdscript
# Fragment
timer.timeout.connect(_on_timer_timeout, CONNECT_ONE_SHOT)
```

**Passing extra arguments.** `bind()` attaches fixed values to a callable, appended after the signal’s own arguments. This is the standard way to tell several identical buttons apart:

```gdscript
# Fragment
func _ready() -> void:
	for i in 3:
		var button := Button.new()
		button.text = "Level %d" % (i + 1)
		button.pressed.connect(_on_level_button_pressed.bind(i + 1))
		$VBoxContainer.add_child(button)


func _on_level_button_pressed(level: int) -> void:
	print("Load level ", level)
```

A lambda works as a handler too, for short reactions: `button.pressed.connect(func(): print("clicked"))`.

### 5.2 Custom signals

Declare your own signals near the top of a script, with typed parameters if they carry data, and emit them with `emit()`:

```gdscript
class_name Health
extends Node

signal health_changed(new_health: int, max_health: int)
signal died

@export var max_health: int = 5

var health: int


func _ready() -> void:
	health = max_health


func take_damage(amount: int) -> void:
	if health <= 0:
		return
	health = maxi(health - amount, 0)
	health_changed.emit(health, max_health)
	if health == 0:
		died.emit()
```

This little node is a reusable **component**. Add it as a child of the player, an enemy or a breakable crate; give each a different `max_health`. The health bar connects to `health_changed`; the player’s script connects to `died` to play a death animation; the crate connects `died` to spawn loot. The `Health` node knows nothing about any of them.

Name signals in the past tense, for something that has happened (`died`, `door_opened`, `item_collected`), not as a command.

### 5.3 Waiting with await

`await` pauses the current function until a signal is emitted, then resumes it on the line after, without blocking the rest of the game. The most common use is a delay:

```gdscript
# Fragment
func flash_and_vanish() -> void:
	modulate = Color.RED
	await get_tree().create_timer(0.2).timeout
	modulate = Color.WHITE
	await get_tree().create_timer(0.2).timeout
	queue_free()
```

`get_tree().create_timer(seconds)` creates a one-off `SceneTreeTimer` with a `timeout` signal, without adding a node. You can await any signal, such as an animation finishing:

```gdscript
# Fragment
$AnimationPlayer.play("open")
await $AnimationPlayer.animation_finished
$DoorCollision.disabled = true
```

A function that contains `await` becomes a **coroutine**. Calling it starts it, and the caller carries on immediately when the coroutine first pauses, unless the caller awaits it too: `await flash_and_vanish()` waits for the whole sequence. If the coroutine returns a value, `var result = await some_coroutine()` gets it.

Two cautions. First, if the node is freed while one of its functions is paused in an `await`, that function simply never resumes, which is usually what you want but can leave work half done. Second, `await` inside `_process()` or `_physics_process()` does not stop the engine calling them again next frame, so you get many overlapping paused copies. Start sequences from events, not from per-frame callbacks.

Godot 4.7 added `Tween.tween_await()`, which pauses a tween sequence until a signal fires; Chapter 8 introduces tweens.

### 5.4 Groups

A **group** is a named tag that any node can carry. Add a node to a group in the editor (**Node** dock, **Groups** tab) or in code:

```gdscript
# Fragment
func _ready() -> void:
	add_to_group("enemies")
```

The scene tree can then find or address every node in the group, wherever they are:

```gdscript
# Fragment: a smart bomb that damages every enemy on screen
func detonate() -> void:
	for enemy in get_tree().get_nodes_in_group("enemies"):
		if enemy.has_method("take_damage"):
			enemy.take_damage(10)

	# Or ask the tree to call a method on all of them at once:
	get_tree().call_group("enemies", "take_damage", 10)
```

Other useful calls are `is_in_group("enemies")`, `remove_from_group()`, `get_tree().get_first_node_in_group("player")` and `get_tree().get_node_count_in_group("coins")`. Since Godot 4.3 you can also register groups as global, with a description, under **Project Settings > Globals > Groups**, so they appear in a shared list in the Groups dock, which keeps names consistent across a team.

Groups are good for identifying kinds of thing (`enemies`, `player`, `pickups`, `persist` for objects to save) and for broadcasting to them. A collision handler that asks `if body.is_in_group("player")` is simpler than checking script types, though `is Player` is stricter when you have a `class_name`.

### 5.5 Autoloads

When you change scenes, the old scene and all its nodes are freed. Some things must outlive that: the score, the player’s settings, the music, the list of unlocked levels. An **autoload** is a scene or script that Godot adds to the tree as a child of the root when the game starts, before your main scene, and never frees.

Create one by writing a script, for example `res://autoload/game_state.gd`:

```gdscript
extends Node

signal score_changed(new_score: int)

var score: int = 0:
	set(value):
		score = value
		score_changed.emit(score)

var high_score: int = 0


func reset() -> void:
	if score > high_score:
		high_score = score
	score = 0
```

Then open **Project > Project Settings > Globals > Autoload**, choose the script, give it the name `GameState` and click **Add**. From now on any script can write `GameState.score += 10` or `GameState.score_changed.connect(...)`. Autoloads appear in the remote scene tree under `root` when the game runs.

A useful variation is an **event bus**: an autoload that holds nothing but signals, which unrelated parts of the game emit and listen to.

```gdscript
# res://autoload/events.gd, registered as the autoload "Events"
extends Node

@warning_ignore("unused_signal")
signal player_died
@warning_ignore("unused_signal")
signal level_completed(level: int)
@warning_ignore("unused_signal")
signal achievement_unlocked(id: StringName)
```

The player emits `Events.player_died.emit()`; the music, the HUD and the analytics code each connect to it, without any of them knowing about the others. The `@warning_ignore` lines silence the warning Godot gives for signals that are never emitted inside the script that declares them, which is the whole point of a bus.

Autoloads are global state, with the usual dangers: any code can change them, so bugs can come from anywhere. Keep them few (a handful in a typical game) and focused, and keep gameplay objects such as the player out of them.

### 5.6 Worked example: collecting coins with a score display

This example builds a scene where coins appear, the player collects them by touching them with the mouse pointer, and a label shows the score. It uses a custom signal, a group, an autoload and `await`.

**Step 1: the autoload.** Create `res://autoload/game_state.gd` exactly as in Section 5.5 and register it as `GameState`.

**Step 2: the coin.** Create a scene with an `Area2D` root named `Coin`, a `CollisionShape2D` child with a new `CircleShape2D` of radius 24, and a `Sprite2D` child using `icon.svg` at scale `(0.4, 0.4)`. Save it as `res://coin/coin.tscn` and attach:

```gdscript
class_name Coin
extends Area2D

signal collected(value: int)

@export var value: int = 1


func _ready() -> void:
	add_to_group("coins")
	mouse_entered.connect(_on_mouse_entered)


func _on_mouse_entered() -> void:
	# Leave the group at once so counts made this frame do not include this coin.
	remove_from_group("coins")
	collected.emit(value)
	queue_free()
```

`Area2D` reports the mouse because its **Input > Pickable** property is on by default and the project setting **Physics > Common > Enable Object Picking** is on for the main window.

**Step 3: the HUD.** Create a scene with a `CanvasLayer` root named `HUD` and a `Label` child named `ScoreLabel`, positioned at `(20, 20)`. A `CanvasLayer` draws its children on top of the game, unaffected by any camera. Save it as `res://ui/hud.tscn` and attach:

```gdscript
extends CanvasLayer

@onready var score_label: Label = $ScoreLabel


func _ready() -> void:
	GameState.score_changed.connect(_on_score_changed)
	_on_score_changed(GameState.score)


func _on_score_changed(new_score: int) -> void:
	score_label.text = "Score: %d" % new_score
```

The HUD listens to the autoload and knows nothing about coins.

**Step 4: the main scene.** Create a `Node2D` root named `Main`, instance `hud.tscn` under it, save as `res://main.tscn`, make it the main scene and attach:

```gdscript
extends Node2D

const COIN_SCENE: PackedScene = preload("res://coin/coin.tscn")
const WAVE_SIZE: int = 8


func _ready() -> void:
	GameState.reset()
	spawn_wave()


func spawn_wave() -> void:
	var screen := get_viewport_rect().size
	for i in WAVE_SIZE:
		var coin := COIN_SCENE.instantiate() as Coin
		coin.position = Vector2(randf_range(60.0, screen.x - 60.0), randf_range(80.0, screen.y - 60.0))
		coin.collected.connect(_on_coin_collected)
		add_child(coin)


func _on_coin_collected(value: int) -> void:
	GameState.score += value
	if get_tree().get_node_count_in_group("coins") == 0:
		await get_tree().create_timer(1.0).timeout
		spawn_wave()
```

Run it and sweep the mouse over the coins. The score climbs, and a second after the last coin of a wave disappears, a new wave appears.

Trace the flow of one collection: the coin detects the mouse and emits `collected` (signal up); `Main`, which created the coin and connected to it, adds to `GameState.score` (call down into the autoload); the score’s setter emits `score_changed`; the HUD, which connected to it, updates its label. No node reaches into another’s children, and you could replace the HUD, or test the coin alone, without touching the rest.

### Common mistakes

- **Connecting a signal twice**, once in the editor and once in code. The handler runs twice. Godot reports an error if you connect the exact same callable twice in code; editor plus code can slip through when the method names differ.
- **Calling the handler instead of passing it.** `timer.timeout.connect(_on_timeout())` calls the function and passes its result. Leave off the parentheses.
- **Mismatched parameters.** A handler must accept the signal’s arguments (plus any bound ones). `body_entered` passes the body, so its handler needs a parameter.
- **`await` in `_process()`.** Each frame starts another paused copy.
- **Putting everything in autoloads.** Global state makes bugs hard to trace. Keep autoloads small.
- **Counting a group right after `queue_free()`.** The node stays in the tree, and its groups, until the end of the frame. Remove it from the group first if the count matters immediately.

### Summary

- Signals announce events; connect handlers in the editor or with `signal.connect(callable)`, and emit your own with `signal_name.emit(args)`.
- `bind()` adds extra arguments; `CONNECT_ONE_SHOT` and `CONNECT_DEFERRED` change when and how often handlers run.
- `await` pauses a function until a signal fires; `get_tree().create_timer(t).timeout` is a one-line delay.
- Groups tag nodes so the tree can find or call all of them at once.
- Autoloads live for the whole game; use them sparingly, for state that must survive scene changes, and as an event bus.
- Call down, signal up.

### Exercises

1. Add a `Timer` node to the coin scene that makes each coin disappear on its own after 5 seconds if it has not been collected. Should the coin emit `collected` in that case? Why or why not?
2. Using `bind()`, make coins worth different amounts depending on their position: coins in the top half of the screen are worth 2, the bottom half 1. Do it in `Main`, without changing the coin script.
3. Write a `countdown()` coroutine for `Main` that prints 3, 2, 1, “Go!” one second apart, and make `_ready()` wait for it to finish before spawning the first wave.
4. Add a `Health` node (Section 5.2) to a scene with a `ProgressBar`, and connect `health_changed` so the bar always shows the current health. Give the scene a button that deals 1 damage per press.
5. Explain the difference between calling `get_tree().call_group("enemies", "stun")` and emitting a signal `Events.stun_all` that each enemy connects to. When would you prefer each?

## Chapter 6: Input and the game loop

A game reads the player’s input, updates the world and draws it, many times a second. Godot runs that loop for you and calls your code at the right moments. This chapter explains the loop’s two clocks, the input map that turns keys and buttons into named actions, the two ways of reading input (polling and events), and pausing. It ends with a responsive top-down character controller.

### 6.1 What happens in a frame

Each time round the main loop, Godot does roughly this:

1. Collects input from the operating system and delivers input events to nodes (Section 6.4).
2. Runs zero or more **physics steps**. Each step calls `_physics_process(delta)` on every node that defines it, then advances the physics simulation.
3. Calls `_process(delta)` on every node that defines it.
4. Draws the frame.

The two callbacks run on different clocks:

|  | `_process(delta)` | `_physics_process(delta)` |
| --- | --- | --- |
| How often | Once per rendered frame | A fixed number of times per second, 60 by default |
| `delta` | Varies with frame rate (about 0.0167 at 60 fps, 0.0069 at 144 fps) | Constant: 1/60 of a second by default |
| Use for | Visuals, UI, animation, timers, anything not physical | Movement of physics bodies, collision checks, anything that must be consistent |

Physics runs at a fixed rate so that the simulation behaves the same on every machine. If the game renders at 144 frames per second, most frames run no physics step; if it renders at 30, each frame runs two. The rate is set in **Project Settings > Physics > Common > Physics Ticks per Second**, and Godot runs at most 8 physics steps per frame (**Max Physics Steps per Frame**) so that a slow machine is not dragged into a spiral of ever more catching up. *Game Programming Fundamentals* explains fixed timesteps in depth.

A side effect of the fixed rate is that physics objects can look slightly jerky on high refresh rate monitors, because they only move 60 times a second. **Physics interpolation** fixes this by drawing objects at positions blended between the last two physics steps. Turn it on with **Project Settings > Physics > Common > Physics Interpolation** (available for 2D since Godot 4.3 and 3D since 4.4). With it on, move physics bodies only in `_physics_process()`.

The rule of thumb: if it collides or must be deterministic, do it in `_physics_process()`; if it only looks, do it in `_process()`. Both callbacks receive `delta`, and both should multiply rates by it.

### 6.2 The input map

Hard-coding keys (`if Input.is_key_pressed(KEY_A)`) ties your game to one keyboard layout and leaves out controllers. Instead, define **actions** with meaningful names and bind any number of inputs to each.

Open **Project > Project Settings > Input Map**. Type a name such as `move_left` in the **Add New Action** box and press **Add**. Click the **+** beside the action, then press the key or controller button you want; Godot listens and records it. For this chapter, create:

| Action | Keyboard | Controller |
| --- | --- | --- |
| `move_left` | A, Left arrow | Left stick left, D-pad left |
| `move_right` | D, Right arrow | Left stick right, D-pad right |
| `move_up` | W, Up arrow | Left stick up, D-pad up |
| `move_down` | S, Down arrow | Left stick down, D-pad down |
| `dash` | Space | Bottom face button (A on Xbox, Cross on PlayStation) |
| `pause` | Escape | Start |

Godot also ships built-in `ui_*` actions (`ui_accept`, `ui_cancel`, `ui_left` and so on) that its UI controls use for keyboard and controller navigation. Use them for menus, and define your own actions for gameplay. Each action has a **deadzone**, 0.2 by default, below which analogue stick movement is ignored.

When you bind a key, Godot records either its **physical** position or its **keycode**. Physical keys keep WASD in the same place on French AZERTY and German QWERTZ keyboards, which is what you want for movement. The listening dialog lets you choose.

Actions can also be added from code with `InputMap.add_action()` and `InputMap.action_add_event()`, which is how settings menus implement key rebinding.

### 6.3 Polling input

**Polling** means asking, at a moment of your choosing, what state the input is in. The `Input` singleton answers:

| Call | Returns |
| --- | --- |
| `Input.is_action_pressed("jump")` | `true` every frame the action is held |
| `Input.is_action_just_pressed("jump")` | `true` only in the frame it was pressed |
| `Input.is_action_just_released("jump")` | `true` only in the frame it was released |
| `Input.get_action_strength("accelerate")` | 0.0 to 1.0, useful for analogue triggers |
| `Input.get_axis("move_left", "move_right")` | -1.0 to 1.0, combining two opposite actions |
| `Input.get_vector("move_left", "move_right", "move_up", "move_down")` | A `Vector2` no longer than 1.0, combining four actions |

`get_vector()` is the right tool for eight-way or analogue movement. It combines the four actions, applies a circular deadzone and limits the result’s length to 1, so diagonal movement is not faster than straight movement, a classic bug when you add `x` and `y` inputs yourself.

Polling suits continuous input, such as movement, read every frame in `_process()` or `_physics_process()`.

### 6.4 Input events

The other way to read input is to let Godot tell you about each change as it happens. Every key press, release, mouse click, mouse movement, touch and controller button arrives as an `InputEvent` object, and Godot offers it to nodes through these callbacks, in this order:

1. `_input(event)` on every node that defines it.
2. The GUI: `Control` nodes under the pointer or with keyboard focus get a chance to use it.
3. `_shortcut_input(event)`, for key, shortcut and controller button events.
4. `_unhandled_key_input(event)`, for key events.
5. `_unhandled_input(event)`, for anything still unhandled.

Any handler can stop the event going further by calling `get_viewport().set_input_as_handled()`. For gameplay, prefer `_unhandled_input()`: if the player clicks a button in your pause menu, the GUI consumes the click and your gun does not fire.

Inside a handler, test the event against an action, or check its class for raw details:

```gdscript
extends Node2D


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("dash"):
		print("Dash pressed")
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			print("Left click at ", event.position)
	elif event is InputEventMouseMotion:
		pass  # event.relative is how far the mouse moved
```

Events suit discrete actions (pressing pause, clicking, typing) because you get exactly one event per press, even if the frame rate drops. Polling only sees the state at the moment you ask; events report every change, in order.

**Mouse position.** In 2D, `get_global_mouse_position()` gives the pointer’s position in world coordinates, accounting for the camera; `get_viewport().get_mouse_position()` gives screen coordinates. **Capturing the mouse** for first-person controls uses `Input.mouse_mode = Input.MOUSE_MODE_CAPTURED`, after which `InputEventMouseMotion.relative` reports movement.

**Touch.** Touchscreens send `InputEventScreenTouch` and `InputEventScreenDrag`. By default Godot also turns a single touch into mouse events, so a mouse-driven game often works on a phone unchanged. Godot 4.7 added a built-in `VirtualJoystick` node for on-screen controls.

### 6.5 Pausing and time scale

Set `get_tree().paused = true` and Godot stops calling `_process()`, `_physics_process()` and input callbacks on nodes, and stops physics. Whether a node is affected depends on its **Process Mode** (in the Inspector under **Process**, or the `process_mode` property):

| Process mode | Runs when the game is | Use for |
| --- | --- | --- |
| Inherit (default) | Same as its parent | Most nodes |
| Pausable | Not paused | Gameplay (the root behaves this way) |
| When Paused | Paused | A pause menu |
| Always | Paused or not | Music, a pause controller, debug overlays |
| Disabled | Never | Turning off a whole branch |

`Engine.time_scale` slows down or speeds up the whole game: 0.5 is half speed, which together with a short timer makes a cheap slow-motion effect for a dramatic moment.

### 6.6 Worked example: a responsive top-down controller

This example makes a character that accelerates and decelerates smoothly, dashes with a cooldown, stays on screen, and can be paused. Create the input actions from Section 6.2 first.

Build this scene and save it as `res://topdown/main.tscn`:

```text
Main (Node2D)
├── Mover (Node2D)            mover.gd, position (576, 324)
│   └── Sprite2D              icon.svg, scale (0.5, 0.5)
└── PauseLayer (CanvasLayer)  pause_layer.gd
    └── PausedLabel (Label)   text "PAUSED", centred
```

`res://topdown/mover.gd`:

```gdscript
extends Node2D

@export var max_speed: float = 320.0
@export var acceleration: float = 2000.0
@export var friction: float = 1600.0
@export var dash_speed: float = 900.0
@export var dash_cooldown: float = 0.6

var velocity: Vector2 = Vector2.ZERO
var _can_dash: bool = true


func _process(delta: float) -> void:
	var input_dir := Input.get_vector("move_left", "move_right", "move_up", "move_down")

	if input_dir != Vector2.ZERO:
		velocity = velocity.move_toward(input_dir * max_speed, acceleration * delta)
	else:
		velocity = velocity.move_toward(Vector2.ZERO, friction * delta)

	if Input.is_action_just_pressed("dash") and _can_dash and input_dir != Vector2.ZERO:
		_dash(input_dir)

	position += velocity * delta
	position = position.clamp(Vector2.ZERO, get_viewport_rect().size)


func _dash(direction: Vector2) -> void:
	_can_dash = false
	velocity = direction.normalized() * dash_speed
	# false: the cooldown timer stops while the game is paused.
	await get_tree().create_timer(dash_cooldown, false).timeout
	_can_dash = true
```

`res://topdown/pause_layer.gd`:

```gdscript
extends CanvasLayer

@onready var paused_label: Label = $PausedLabel


func _ready() -> void:
	# This node must keep receiving input while the rest of the game is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
	paused_label.visible = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		get_tree().paused = not get_tree().paused
		paused_label.visible = get_tree().paused
		get_viewport().set_input_as_handled()
```

How it works:

- `velocity.move_toward(target, step)` moves the velocity vector towards a target by at most `step`. With input, the target is full speed in the input direction; without input, it is zero. Different `acceleration` and `friction` values give the character a sense of weight: try `acceleration = 600` for an icy feel, or `100000` for instant response.
- The dash sets the velocity far above `max_speed`. The next frames pull it back down at the acceleration rate, so the dash naturally eases out over about a quarter of a second without extra code.
- The cooldown uses `await` on a timer created with `process_always` set to `false`, so pausing the game also pauses the cooldown. With the default (`true`), a player could pause to wait out a cooldown.
- `Vector2.clamp()` keeps the position within the screen.
- The pause layer sets its own process mode to **Always**, so it still hears the pause key while the mover is frozen. It uses `_unhandled_input()` and an event, not polling, because a paused node’s `_process()` would not run.

The mover changes `position` directly in `_process()`, which is fine for a character that never collides. Chapter 8 replaces it with a `CharacterBody2D` moved in `_physics_process()`, so it can bump into walls.

### Common mistakes

- **Adding x and y input yourself** without normalising, so diagonals are about 41 percent faster. Use `Input.get_vector()`.
- **Moving physics bodies in `_process()`.** Their collisions are computed in physics steps. Move them in `_physics_process()`.
- **Using `is_action_pressed()` for one-off actions.** It is true on every frame the button is held, so a jump or shot repeats for as long as the player holds it. Use `is_action_just_pressed()` or an input event.
- **Hard-coded keys.** Use input map actions, so controllers and rebinding work.
- **A pause menu that cannot unpause.** Its node must have process mode **When Paused** or **Always**.
- **`_input()` for gameplay.** It runs before the GUI, so clicks on buttons also trigger gameplay. Use `_unhandled_input()`.

### Summary

- Each frame Godot handles input, runs zero or more fixed physics steps (`_physics_process`, 60 per second by default) and one `_process`, then draws.
- Physics interpolation smooths physics motion on high refresh rate screens.
- Define actions in the input map and bind keys, buttons and sticks to them; prefer physical keys for movement.
- Poll continuous input with `Input.get_vector()`, `get_axis()` and `is_action_pressed()`; handle discrete input with `_unhandled_input()` and `event.is_action_pressed()`.
- `get_tree().paused` pauses the game; process modes decide which nodes keep running; `Engine.time_scale` changes game speed.

### Exercises

1. A game runs at 144 frames per second with the default physics settings. Roughly how many times per second are `_process()` and `_physics_process()` called, and what values does `delta` take in each?
2. Add a `sprint` action (Shift, or the left shoulder button) that raises `max_speed` to 520 while held.
3. Make the mover’s sprite face the mouse pointer at all times, using `get_global_mouse_position()` and `look_at()` on the sprite.
4. Change the pause layer so that pressing `ui_cancel` while paused quits the game with `get_tree().quit()`, but pressing it while not paused does nothing.
5. Add a slow-motion power: pressing `T` sets `Engine.time_scale` to 0.3 for 2 real seconds. Why must the timer ignore the time scale, and which `create_timer()` argument makes it do so?

## Chapter 7: 2D graphics: sprites, cameras and tile maps

This chapter covers how a 2D game looks: importing images, drawing them with `Sprite2D`, the coordinate system, making the game fit any window, following the action with `Camera2D`, building levels from tiles with `TileSet` and `TileMapLayer`, and parallax backgrounds. It ends with a generated, scrolling tile world you can dig through with the mouse.

### 7.1 Importing images

Copy PNG, WebP, JPEG or SVG files into your project folder (or drag them onto the FileSystem dock) and Godot imports them automatically, creating a `.import` file beside each. Select an image and open the **Import** dock (next to the Scene dock) to change how it is imported, then click **Reimport**.

The setting that matters most for 2D is **texture filtering**, which decides how an image looks when scaled:

- **Linear** (the default) blends neighbouring pixels. Good for smooth, high-resolution art.
- **Nearest** keeps hard pixel edges. Essential for pixel art, which otherwise looks blurred.

Filtering is a property of the node that draws the image, not of the image file. Set it for the whole project in **Project Settings > Rendering > Textures > Canvas Textures > Default Texture Filter**, or per node with the `texture_filter` property, which children inherit.

If you need art to practise with, Kenney (kenney.nl) publishes large free asset packs under the CC0 licence, which allows any use without credit.

### 7.2 Sprite2D

`Sprite2D` draws one texture. Its main properties:

| Property | Effect |
| --- | --- |
| `texture` | The image to draw |
| `centered`, `offset` | Whether the image is centred on the node’s position, and an extra offset; set the offset so a character’s feet sit on its origin |
| `flip_h`, `flip_v` | Mirror the image, for example to face left |
| `hframes`, `vframes`, `frame` | Treat the texture as a grid of frames (a sprite sheet) and show one |
| `region_enabled`, `region_rect` | Draw only a rectangle of the texture |
| `modulate`, `self_modulate` | Tint the sprite (and its children, for `modulate`); setting alpha below 1 fades it |

Two inherited properties control what is drawn in front. `z_index` overrides tree order: higher values draw on top, whatever their place in the tree. `y_sort_enabled` on a parent node draws its children in order of their y position, so a character standing lower on the screen appears in front of one standing higher, the standard trick for top-down games.

### 7.3 Coordinates and transforms

In 2D, the origin is the top-left of the world, x grows to the right and **y grows downwards**. Units are pixels. Angles are in radians, measured clockwise because y points down; `rotation_degrees` is available when degrees are easier.

Every `Node2D` has a local transform (`position`, `rotation`, `scale`, `skew`) relative to its parent, and a global transform relative to the world. Use the global versions when comparing nodes that have different parents:

```gdscript
# Fragment
var distance := global_position.distance_to(enemy.global_position)
var direction := global_position.direction_to(enemy.global_position)
look_at(enemy.global_position)  # rotate this node to face the enemy
var point_in_my_space := to_local(enemy.global_position)
```

### 7.4 Fitting the window

The **viewport size** in **Project Settings > Display > Window > Size** (1152 by 648 by default) is the size of the game world the camera shows. When the player resizes the window or plays full screen on a different monitor, the **stretch** settings decide what happens:

| Setting | Values | Effect |
| --- | --- | --- |
| Stretch Mode | `disabled` (default), `canvas_items`, `viewport` | `disabled` shows more or less of the world as the window changes; `canvas_items` scales everything smoothly; `viewport` renders at the base size and scales the result, keeping pixels crisp |
| Stretch Aspect | `keep` (default), `expand`, `keep_width`, `keep_height`, `ignore` | `keep` adds black bars to preserve the aspect ratio; `expand` shows extra world instead |
| Stretch Scale Mode | `fractional` (default), `integer` | `integer` only scales by whole numbers, avoiding uneven pixels in pixel art |

For most 2D games choose **canvas\_items** and **expand**. For pixel art, use a small viewport (for example 384 by 216), **viewport** mode, **integer** scale mode and **Nearest** filtering.

### 7.5 Camera2D

Without a camera, the screen shows the world from the origin. Add a `Camera2D` as a child of the player and it follows the player, because it inherits its parent’s position. The first enabled camera in the tree becomes current; call `make_current()` to switch cameras. Useful properties:

| Property | Effect |
| --- | --- |
| `zoom` | `Vector2(2, 2)` shows the world twice as large; `Vector2(0.5, 0.5)` zooms out |
| `position_smoothing_enabled`, `position_smoothing_speed` | The camera eases after its target instead of locking to it |
| `limit_left`, `limit_top`, `limit_right`, `limit_bottom` | World coordinates the view will not pass, so the camera stops at the level’s edges |
| `drag_horizontal_enabled`, `drag_vertical_enabled` and the margins | A dead zone in which the target can move without the camera following |
| `offset` | Shifts the view without moving the camera node; ideal for screen shake |

A simple screen shake adds a random offset that fades out:

```gdscript
extends Camera2D

var _shake_strength: float = 0.0


func shake(strength: float) -> void:
	_shake_strength = maxf(_shake_strength, strength)


func _process(delta: float) -> void:
	if _shake_strength > 0.0:
		offset = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * _shake_strength
		_shake_strength = move_toward(_shake_strength, 0.0, 30.0 * delta)
	else:
		offset = Vector2.ZERO
```

### 7.6 Tile maps: TileSet and TileMapLayer

Most 2D levels are built from a grid of small, reusable images called **tiles**. Godot splits this into two parts:

- A **`TileSet`** resource describes the tiles: which images they come from, their size, and extra data such as collision shapes, terrain rules and your own custom data.
- A **`TileMapLayer`** node paints a grid using one `TileSet`. Use several layers for background, ground, decoration and so on.

`TileMapLayer` replaced the older multi-layer `TileMap` node in Godot 4.3. `TileMap` still works but is deprecated; use `TileMapLayer` in new projects, and convert old maps with the extract option in the old node’s TileMap panel, which splits each layer into its own `TileMapLayer`.

**Creating a tile set.** Add a `TileMapLayer` to your scene. In the Inspector, set **Tile Set** to **New TileSet** and set its **Tile Size** (16 by 16 by default). The **TileSet** panel opens at the bottom of the editor. Drag your tile sheet image into its left column; Godot offers to create tiles automatically for every non-transparent region, which is usually right. The image becomes an **atlas source** with an ID (0 for the first) and each tile has **atlas coordinates**: its column and row in the sheet.

**Painting.** Switch the bottom panel to **TileMap**, pick a tile, and paint in the 2D viewport. The toolbar offers paint, line, rectangle, bucket fill, picker and eraser tools. Right-click erases.

**Collision.** In the TileSet’s Inspector properties, add a **Physics Layer**. Then, in the TileSet panel’s **Paint** mode, choose that physics layer and click tiles to give them a full-square collision shape, or switch to **Select** mode to draw custom polygons. Bodies will now collide with those tiles (Chapter 8). Since Godot 4.5, `TileMapLayer` merges neighbouring tiles’ collision shapes into larger ones, which keeps physics fast and stops characters snagging on the seams between tiles.

**Terrains.** Rather than choosing each corner and edge tile by hand, define a **terrain set** in the TileSet, mark which part of each tile belongs to which terrain (a process called peering), and paint with the terrain tool. Godot picks the right tile to make grass meet dirt cleanly. Terrains take some setup; the official manual’s *Using TileSets* page walks through it.

**Custom data.** Add a **Custom Data Layer** to the TileSet, for example `damage` of type `int`, and give lava tiles the value 5. Code can then read it:

```gdscript
# Fragment: checking the tile under a world position
var cell := ground.local_to_map(ground.to_local(player.global_position))
var data := ground.get_cell_tile_data(cell)
if data != null and data.get_custom_data("damage") > 0:
	player.take_damage(data.get_custom_data("damage"))
```

**Tiles from code.** `set_cell(coords, source_id, atlas_coords)` places a tile, `erase_cell(coords)` removes one, `get_cell_source_id(coords)` returns -1 for an empty cell, and `local_to_map()` and `map_to_local()` convert between pixels and grid coordinates. The worked example uses them.

### 7.7 Parallax backgrounds

In a side-scroller, distant hills should move more slowly than the foreground. The `Parallax2D` node (Godot 4.3 and later) does this. Put background sprites under a `Parallax2D` and set its `scroll_scale`: `Vector2(0.2, 1)` makes it scroll horizontally at a fifth of the camera’s speed. Set `repeat_size` to the image’s width to tile it endlessly, and `autoscroll` to make clouds drift on their own.

### 7.8 Drawing with code

For simple shapes, debug overlays or effects, any `CanvasItem` can draw directly by overriding `_draw()`:

```gdscript
extends Node2D

@export var radius: float = 40.0
@export var color: Color = Color.ORANGE


func _draw() -> void:
	draw_circle(Vector2.ZERO, radius, color)
	draw_line(Vector2.ZERO, Vector2(radius, 0), Color.BLACK, 2.0)
	draw_rect(Rect2(-radius, radius + 8, radius * 2, 6), Color.GREEN)
```

Godot caches what `_draw()` draws. If the drawing should change, call `queue_redraw()` and Godot calls `_draw()` again before the next frame.

### 7.9 Worked example: a generated tile world

This example generates an 80 by 50 tile cave, lets the top-down mover from Chapter 6 explore it with a following camera, and lets you dig through rock by clicking.

**Art.** You need a tile sheet with two 16 by 16 tiles side by side: a floor tile on the left and a rock tile on the right, saved as `res://art/tiles.png` (32 by 16 pixels). Draw two coloured squares in any paint program if you have nothing else. Set **Default Texture Filter** to **Nearest** if your tiles are pixel art.

**Scene.** Build `res://world/world.tscn`:

```text
World (Node2D)                world.gd
├── Ground (TileMapLayer)     new TileSet, tile size 16x16, atlas source 0 = tiles.png
└── Mover (Node2D)            mover.gd from Chapter 6, position (640, 400)
    ├── Sprite2D              icon.svg, scale (0.15, 0.15)
    └── Camera2D              Position Smoothing enabled, zoom (2, 2)
```

In `mover.gd`, delete the line that clamps the position to the screen, since the world is now larger than the screen.

`res://world/world.gd`:

```gdscript
extends Node2D

const SOURCE_ID: int = 0
const FLOOR_TILE := Vector2i(0, 0)
const ROCK_TILE := Vector2i(1, 0)

@export var map_size: Vector2i = Vector2i(80, 50)
@export_range(0.0, 1.0, 0.01) var rock_chance: float = 0.12

@onready var ground: TileMapLayer = $Ground
@onready var camera: Camera2D = $Mover/Camera2D


func _ready() -> void:
	generate()
	fit_camera_to_map()


func generate() -> void:
	ground.clear()
	for x in map_size.x:
		for y in map_size.y:
			var cell := Vector2i(x, y)
			var tile := ROCK_TILE if _is_border(cell) or randf() < rock_chance else FLOOR_TILE
			ground.set_cell(cell, SOURCE_ID, tile)


func fit_camera_to_map() -> void:
	var used := ground.get_used_rect()
	var tile_size := ground.tile_set.tile_size
	camera.limit_left = used.position.x * tile_size.x
	camera.limit_top = used.position.y * tile_size.y
	camera.limit_right = used.end.x * tile_size.x
	camera.limit_bottom = used.end.y * tile_size.y


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var cell := ground.local_to_map(ground.get_local_mouse_position())
		if ground.get_cell_atlas_coords(cell) == ROCK_TILE and not _is_border(cell):
			ground.set_cell(cell, SOURCE_ID, FLOOR_TILE)


func _is_border(cell: Vector2i) -> bool:
	return cell.x == 0 or cell.y == 0 or cell.x == map_size.x - 1 or cell.y == map_size.y - 1
```

Run it. The camera follows the mover, eases behind it, and stops at the edges of the map instead of showing empty space. Clicking a rock tile turns it into floor; the border cannot be dug.

Points to notice:

- `get_local_mouse_position()` gives the mouse position in the tile map’s own coordinates, already accounting for the camera’s position and zoom, so `local_to_map()` turns it straight into a cell.
- The camera limits are in pixels, so the grid rectangle from `get_used_rect()` is multiplied by the tile size. `Rect2i.end` is the corner just past the last cell.
- The mover still walks through rock, because it is a plain `Node2D` and the tiles have no collision yet. Chapter 8 gives the tile set a physics layer and replaces the mover with a `CharacterBody2D` so walls are solid.

### Common mistakes

- **Blurry pixel art.** Set the texture filter to **Nearest**, project-wide or on the nodes.
- **Assuming y points up.** In Godot 2D it points down; `Vector2.UP` is `(0, -1)`.
- **Mixing local and global positions.** Compare `global_position` values when nodes have different parents.
- **Using the deprecated `TileMap` node** from older tutorials. Use one `TileMapLayer` per layer.
- **Camera limits in tiles instead of pixels.** Multiply by the tile size.
- **Forgetting `queue_redraw()`** after changing what `_draw()` should show.

### Summary

- Godot imports images automatically; filtering (Linear or Nearest) is set on the drawing node or project-wide.
- `Sprite2D` draws textures, with flipping, sprite-sheet frames, regions and tinting; `z_index` and Y-sort control drawing order.
- 2D uses pixels with y pointing down; local transforms are relative to the parent, global ones to the world.
- Stretch mode and aspect decide how the game fits different windows; pixel art wants viewport mode with integer scaling.
- `Camera2D` follows its parent, with smoothing, limits, drag margins, zoom and an offset for shake.
- A `TileSet` describes tiles and their collision, terrain and custom data; `TileMapLayer` paints them, by hand or with `set_cell()`.
- `Parallax2D` scrolls backgrounds at a fraction of camera speed; `_draw()` draws shapes from code.

### Exercises

1. You are making a pixel-art game with 16-pixel tiles that should show about 24 by 13.5 tiles on screen. What viewport size and stretch settings would you choose?
2. Change the world generator so that, instead of scattered single rocks, it carves the cave with a **random walk**: start with all rock, then move a digger from the centre in random directions for 3,000 steps, turning each cell it visits into floor.
3. Add right-click to the world to place rock on a floor cell, but refuse if the cell is under the mover.
4. Add a `Parallax2D` background behind the tile map that scrolls at 30 percent of the camera’s speed and repeats horizontally.
5. Make the camera shake from Section 7.5 trigger each time the player digs a rock, with a strength of 4 pixels.
6. A level designer complains that collision feels “bumpy” when a character slides along a floor made of many square tiles in an old Godot 4.2 project. What changed in Godot 4.5 that addresses this?

## Chapter 8: 2D physics, collisions and animation

This chapter makes things solid and makes them move with life. It covers Godot’s physics body types, collision shapes, layers and masks, the `CharacterBody2D` controller every platformer starts from, rigid bodies, areas and ray casts, then the three animation tools: `AnimatedSprite2D`, `AnimationPlayer` and tweens. It ends with a polished platformer character.

### 8.1 Physics bodies and shapes

Godot’s 2D physics engine simulates objects called **bodies**. Each kind suits a different job:

| Node | Moved by | Use for |
| --- | --- | --- |
| `StaticBody2D` | Nothing (it does not move) | Walls, floors, platforms |
| `AnimatableBody2D` | Your code or an animation, and it pushes bodies it hits | Moving platforms, doors |
| `CharacterBody2D` | Your code, through `move_and_slide()` | Players and enemies that need precise, game-like control |
| `RigidBody2D` | The physics engine (forces, gravity, collisions) | Crates, balls, debris, ragdolls |
| `Area2D` | Your code; it detects overlaps but does not collide | Pickups, triggers, damage zones, water |

A body has no shape of its own. Give it one by adding a `CollisionShape2D` child with a shape resource (`RectangleShape2D`, `CircleShape2D`, `CapsuleShape2D` and others), or a `CollisionPolygon2D` for an arbitrary outline. The editor draws the shape in blue so you can size it with handles. Capsules make good character shapes: their rounded bottom slides over small bumps instead of catching on them.

Never scale a collision shape node; change the shape’s size properties instead. Non-uniform scaling of physics shapes produces unreliable collisions.

### 8.2 Collision layers and masks

By default everything collides with everything. Games need more control: enemy bullets should hit the player but not other enemies; pickups should notice the player but not walls. Godot gives every physics object 32 **layers** and a matching **mask**:

- **Collision layer:** which layers this object **is on**.
- **Collision mask:** which layers this object **looks for**.

Object A detects object B if A’s mask includes one of B’s layers. Name the layers in **Project Settings > Layer Names > 2D Physics** so the Inspector shows names instead of numbers. A typical setup:

| Layer | Name | Who is on it | Who has it in their mask |
| --- | --- | --- | --- |
| 1 | world | Tiles, walls, platforms | Player, enemies, crates |
| 2 | player | The player | Enemies, pickups, hazards |
| 3 | enemies | Enemies | Player, player attacks |
| 4 | pickups | Coins, power-ups | Nothing (they are areas that look for the player) |

So a coin `Area2D` is on layer 4 with mask 2: it detects the player and nothing else. In code, layers are bit flags: `set_collision_mask_value(3, true)` turns on mask layer 3.

### 8.3 CharacterBody2D

`CharacterBody2D` is the body for anything you control directly. You set its `velocity` property (in pixels per second) and call `move_and_slide()` in `_physics_process()`. The body moves by `velocity` times the physics step, stops at walls, slides along them, and updates `velocity` to what actually happened. Afterwards you can ask what it touched:

| Method | Returns |
| --- | --- |
| `is_on_floor()`, `is_on_wall()`, `is_on_ceiling()` | Whether the last move touched a floor, wall or ceiling |
| `get_floor_normal()`, `get_wall_normal()` | The surface direction |
| `get_slide_collision_count()`, `get_slide_collision(i)` | Details of each collision in the last move, as `KinematicCollision2D` objects |
| `get_gravity()` | The gravity acting on the body: the project default plus any gravity areas (Godot 4.3 and later) |

What counts as floor depends on `up_direction` (default `Vector2.UP`) and `floor_max_angle` (45 degrees). For a top-down game, set **Motion Mode** to **Floating**, which drops the idea of floors entirely.

The smallest complete platformer controller is:

```gdscript
extends CharacterBody2D

const SPEED: float = 220.0
const JUMP_VELOCITY: float = -420.0


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = JUMP_VELOCITY
	velocity.x = Input.get_axis("move_left", "move_right") * SPEED
	move_and_slide()
```

The default 2D gravity is 980 pixels per second squared, set in **Project Settings > Physics > 2D > Default Gravity**. With a jump velocity of 420, the jump height is v² / 2g = 420² / 1960, which is 90 pixels. Section 8.8 turns this into a controller that feels good.

A `CharacterBody2D` does not push rigid bodies by itself. To push crates, apply an impulse to each rigid body the last move touched, as the worked example does.

### 8.4 RigidBody2D

A `RigidBody2D` is moved by the physics engine. You influence it with forces and impulses rather than setting its position:

```gdscript
# Fragment: inside a script on a RigidBody2D
apply_central_impulse(Vector2(0, -400))      # an instant kick, like a jump or an explosion
apply_central_force(Vector2(200, 0))         # a push applied for this physics step
apply_torque_impulse(50.0)                   # a spin
```

Important properties are `mass`, `gravity_scale`, `linear_damp` (air resistance), `physics_material_override` (friction and bounce), `lock_rotation`, and `freeze` (temporarily turn it into a static or kinematic body). Setting `position` directly on a rigid body fights the simulation and gives glitches; if you must teleport one, do it in `_integrate_forces(state)` by changing `state.transform`.

Rigid bodies only report collisions through their `body_entered` signal if **Contact Monitor** is on and **Max Contacts Reported** is above zero.

Godot 4 ships its own 2D physics engine. For 3D, new projects since Godot 4.6 use Jolt, covered in Chapter 13.

### 8.5 Area2D

An `Area2D` detects overlaps without blocking anything. Its signals do most of the work: `body_entered(body)` and `body_exited(body)` for physics bodies (including tiles), and `area_entered(area)` and `area_exited(area)` for other areas. `get_overlapping_bodies()` lists what is inside right now.

Areas can also change physics inside them. Set **Gravity Space Override** to **Replace** and **Gravity** to a lower value for a low-gravity zone, or point gravity sideways for a wind tunnel; bodies that use `get_gravity()` respond automatically.

A spike hazard is a few lines:

```gdscript
extends Area2D

@export var damage: int = 1


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body.has_method("take_damage"):
		body.take_damage(damage)
```

### 8.6 Ray casts

A ray cast asks what lies along a line. Use it for line of sight, ledge detection, laser beams and hitscan weapons.

The easy way is a `RayCast2D` node: set its **Target Position**, and each physics step it updates `is_colliding()`, `get_collider()`, `get_collision_point()` and `get_collision_normal()`. Two rays pointing down just ahead of an enemy’s feet tell it when it is about to walk off a ledge.

For a one-off query, ask the physics space directly:

```gdscript
# Fragment: can this node see the target?
func can_see(target: Node2D) -> bool:
	var space := get_world_2d().direct_space_state
	var query := PhysicsRayQueryParameters2D.create(global_position, target.global_position)
	query.exclude = [get_rid()]
	var hit := space.intersect_ray(query)
	return hit.is_empty() or hit["collider"] == target
```

`intersect_ray()` returns a dictionary describing the first hit, or an empty dictionary if nothing was hit. Space queries are only safe during `_physics_process()`. Godot 4.8 added non-allocating versions of the space queries (`intersect_ray_into()` and its siblings) that fill a reusable typed result object instead of creating a dictionary, which is faster when you cast many rays per frame.

### 8.7 Animation

Godot has three animation tools, each with its own strength.

**AnimatedSprite2D** plays frame-by-frame animations. Its `sprite_frames` property holds a `SpriteFrames` resource: open it in the **SpriteFrames** panel, create animations named `idle`, `run` and so on, and add frames from individual images or from a sprite sheet with **Add frames from sprite sheet**. Set each animation’s speed in frames per second and whether it loops. In code, `play("run")` starts an animation (calling it again while it is already playing does nothing, so it is safe to call every frame), and the `animation_finished` signal fires when a non-looping animation ends.

**AnimationPlayer** animates almost anything over time with **keyframes**: any property of any node (position, colour, a shader parameter, a collision shape’s `disabled` flag), plus **method call tracks** that call functions at set times and **audio tracks**. Add an `AnimationPlayer`, create an animation in the **Animation** panel, select a node, and click the key icon beside any property in the Inspector to add a keyframe at the current time. A **RESET** animation stores default values the editor returns to. In code, `$AnimationPlayer.play("door_open")`, then await or connect `animation_finished`. Animations live in `AnimationLibrary` resources and can be shared between scenes.

For complex characters, an **AnimationTree** node blends `AnimationPlayer` animations with state machines and blend spaces, for example blending walk and run by speed. It is powerful but more setup than a small game needs.

**Tweens** animate a property from its current value to a target value in code, with no editor setup. They are ideal for UI juice, pickups, hit flashes and anything whose target is only known at runtime:

```gdscript
# Fragment
var tween := create_tween()
tween.tween_property($Sprite2D, "scale", Vector2(1.3, 1.3), 0.1)
tween.tween_property($Sprite2D, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
tween.tween_callback(queue_free)
```

Steps run one after another by default. `tween.set_parallel()` makes following steps run together, `tween_interval(seconds)` waits, `tween_callback(callable)` calls a function, `set_loops()` repeats, and `kill()` stops the tween. **Transitions** (`TRANS_SINE`, `TRANS_BACK`, `TRANS_ELASTIC` and others) shape the curve, and **eases** (`EASE_IN`, `EASE_OUT`, `EASE_IN_OUT`) decide which end it applies to. A tween made with `create_tween()` on a node belongs to that node and stops if the node is freed. Godot 4.7 added `tween_await(signal)`, which holds the sequence until a signal fires, handy for cutscenes.

Choose between them like this: drawn frame animation is `AnimatedSprite2D`; authored motion of many properties, with precise timing, is `AnimationPlayer`; one-off motion computed in code is a tween.

### 8.8 Worked example: a platformer character with game feel

This example builds the player character used in Chapter 11’s game. On top of basic movement it adds four techniques that players feel even when they cannot name them:

1. **Acceleration** instead of instant speed, with less control in the air.
2. **Coyote time:** a jump still works for a tenth of a second after running off a ledge.
3. **Jump buffering:** pressing jump slightly before landing still jumps on landing.
4. **Variable jump height:** releasing the button early cuts the jump short.

It also squashes the sprite on landing with a tween and pushes rigid bodies.

Add a `jump` action (Space, W, Up, controller bottom face button) beside `move_left` and `move_right`. Build `res://player/player.tscn`:

```text
Player (CharacterBody2D)              player.gd; collision layer 2, mask 1
├── AnimatedSprite2D                  SpriteFrames with idle, run, jump, fall
└── CollisionShape2D                  CapsuleShape2D, radius 10, height 30
```

If you have no character art yet, give every animation a single frame of `icon.svg` scaled down; the code works the same.

`res://player/player.gd`:

```gdscript
class_name Player
extends CharacterBody2D

signal landed

@export var run_speed: float = 220.0
@export var acceleration: float = 1800.0
@export var air_acceleration: float = 900.0
@export var jump_velocity: float = -420.0
## Fraction of upward speed kept when the jump button is released early.
@export var jump_cut_multiplier: float = 0.45
@export var coyote_time: float = 0.1
@export var jump_buffer_time: float = 0.12
@export var push_force: float = 60.0

var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _was_on_floor: bool = true

@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D


func _physics_process(delta: float) -> void:
	_update_timers(delta)
	_apply_gravity(delta)
	_handle_jump()
	_handle_run(delta)
	move_and_slide()
	_push_rigid_bodies()
	_check_landing()
	_update_animation()


func _update_timers(delta: float) -> void:
	if is_on_floor():
		_coyote_timer = coyote_time
	else:
		_coyote_timer = maxf(_coyote_timer - delta, 0.0)
	if Input.is_action_just_pressed("jump"):
		_jump_buffer_timer = jump_buffer_time
	else:
		_jump_buffer_timer = maxf(_jump_buffer_timer - delta, 0.0)


func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta


func _handle_jump() -> void:
	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
		velocity.y = jump_velocity
		_jump_buffer_timer = 0.0
		_coyote_timer = 0.0
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= jump_cut_multiplier


func _handle_run(delta: float) -> void:
	var direction := Input.get_axis("move_left", "move_right")
	var accel := acceleration if is_on_floor() else air_acceleration
	velocity.x = move_toward(velocity.x, direction * run_speed, accel * delta)


func _push_rigid_bodies() -> void:
	for i in get_slide_collision_count():
		var collision := get_slide_collision(i)
		var body := collision.get_collider() as RigidBody2D
		if body != null:
			body.apply_central_impulse(-collision.get_normal() * push_force)


func _check_landing() -> void:
	var on_floor := is_on_floor()
	if on_floor and not _was_on_floor:
		landed.emit()
		_squash()
	_was_on_floor = on_floor


func _squash() -> void:
	var tween := create_tween()
	tween.tween_property(sprite, "scale", Vector2(1.25, 0.8), 0.06)
	tween.tween_property(sprite, "scale", Vector2.ONE, 0.18) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _update_animation() -> void:
	if not is_zero_approx(velocity.x):
		sprite.flip_h = velocity.x < 0.0
	if not is_on_floor():
		sprite.play("jump" if velocity.y < 0.0 else "fall")
	elif absf(velocity.x) > 10.0:
		sprite.play("run")
	else:
		sprite.play("idle")
```

**A test level.** Make `res://levels/test_level.tscn` with a `Node2D` root, a `TileMapLayer` whose tile set has a physics layer (Chapter 7) on collision layer 1, painted with a floor, some platforms and a pit, an instance of the player, a `Camera2D` under the player, and two or three `RigidBody2D` crates (each with a `Sprite2D` and a square `CollisionShape2D`, on layer 1). Run it.

How the techniques work:

- **Coyote time.** `_coyote_timer` is refilled every frame on the floor and counts down in the air. The jump checks the timer, not `is_on_floor()`, so for 0.1 seconds after leaving a ledge the player can still jump.
- **Jump buffering.** Pressing jump starts `_jump_buffer_timer`. If the player lands before it runs out, the jump condition becomes true on landing. Both timers are cleared on jumping so one press cannot cause two jumps.
- **Variable height.** Releasing jump while still rising multiplies the upward speed by 0.45, ending the climb early. Short taps give short hops; held presses give the full 90 pixels.
- **Air control.** Horizontal speed changes at half the rate in the air, so jumps have commitment but can still be steered.
- **The squash.** On the first frame back on the floor, a two-step tween squashes the sprite wide and short, then springs it back with `TRANS_BACK`, which overshoots slightly. The `landed` signal lets other nodes add dust particles or a sound without touching this script. The backslash at the end of a line continues a long statement on the next line.

Tune by changing the exported values in the Inspector while the game runs: with **Debug > Synchronize Scene Changes** on (the default), edits you make to the scene in the editor are copied into the running game.

### Common mistakes

- **Moving a `CharacterBody2D` by setting `position`.** It skips collision. Set `velocity` and call `move_and_slide()`.
- **Multiplying `velocity` by `delta` before `move_and_slide()`.** `move_and_slide()` already applies the time step; `velocity` is in units per second.
- **Scaling collision shape nodes.** Resize the shape resource instead.
- **Layer and mask confusion.** The mask is what you detect. If an area never fires, check that its mask includes the other object’s layer and that `monitoring` is on.
- **Expecting `RigidBody2D.body_entered` to fire** without enabling Contact Monitor and Max Contacts Reported.
- **Running space queries outside `_physics_process()`.** The physics state may be locked or stale.
- **Calling `play()` with a misspelled animation name.** Godot prints an error and nothing animates; check the names in the SpriteFrames panel.

### Summary

- Bodies: static for scenery, animatable for moving platforms, character for controlled actors, rigid for simulated objects, and areas for detection.
- Shapes come from `CollisionShape2D` or `CollisionPolygon2D` children; never scale them.
- Layers say what an object is; masks say what it looks for.
- `CharacterBody2D`: set `velocity`, call `move_and_slide()`, then query `is_on_floor()` and slide collisions; `get_gravity()` gives the gravity to apply.
- Rigid bodies take forces and impulses; areas emit enter and exit signals; ray casts answer what lies along a line.
- `AnimatedSprite2D` plays frames, `AnimationPlayer` keyframes anything, tweens animate values from code.
- Coyote time, jump buffering, variable jump height and squash make a controller feel good.

### Exercises

1. What jump velocity gives a jump height of exactly 128 pixels with the default 2D gravity? Show the calculation.
2. Set up layers so that the player’s sword (an `Area2D`) hits enemies and breakable crates but not the player or walls. List each object’s layer and mask.
3. Add a double jump to the worked example: one extra jump in the air, restored on landing.
4. Make a moving platform with `AnimatableBody2D` and an `AnimationPlayer` that moves it 200 pixels right and back, looping. Check that the player rides on it.
5. Write a `Coin` area that, when the player touches it, disables its collision shape, tweens upward by 30 pixels while fading out over 0.3 seconds, and then frees itself. Why should the collision shape be disabled first, and why with `set_deferred()`?
6. Use a `RayCast2D` to give a patrolling enemy ledge detection: it turns round when there is no floor just ahead of it.

## Chapter 9: User interface and audio

Godot’s editor is itself built from Godot’s UI nodes, which tells you how capable they are. This chapter covers `Control` nodes, layout with anchors and containers, the common widgets, themes, keyboard and controller navigation, and putting a HUD over the game. The second half covers sound: importing audio, the three player nodes, randomised effects, and audio buses for mixing and volume settings. The worked example is a main menu with working volume sliders.

### 9.1 Control nodes and layout

Every UI element extends `Control`. A control occupies a rectangle, and its position and size come from **anchors** and **offsets**:

- **Anchors** attach each edge of the control to a fraction of its parent’s rectangle: 0 is the parent’s left or top edge, 1 its right or bottom edge.
- **Offsets** are pixel distances from those anchor points.

A control anchored at `(1, 0)` on both left and right edges, with negative offsets, stays pinned to the top-right corner however the window resizes. You rarely set anchors by hand: select a control and use the **Anchor Preset** menu in the 2D toolbar (shown as a small layout icon) to pick **Top Left**, **Center**, **Full Rect** and so on. In code, `set_anchors_preset(Control.PRESET_FULL_RECT)` does the same.

Three other properties decide how controls behave:

| Property | Effect |
| --- | --- |
| `custom_minimum_size` | The smallest size the control may take |
| `size_flags_horizontal`, `size_flags_vertical` | Inside a container, whether the control **fills** its cell and whether it **expands** to take spare space |
| `mouse_filter` | **Stop** (the default for most controls) consumes mouse events; **Pass** handles them and lets parents see them too; **Ignore** lets them through |

The mouse filter catches many beginners: a full-screen transparent `Control` used as a HUD root, left on **Stop**, swallows every click meant for the game. Set HUD containers that should not be clickable to **Ignore**.

### 9.2 Containers

Positioning every control by hand is tedious and breaks at other resolutions. **Containers** are controls that lay out their children automatically:

| Container | Arranges children |
| --- | --- |
| `VBoxContainer`, `HBoxContainer` | In a column or a row |
| `GridContainer` | In a grid with a set number of `columns` |
| `MarginContainer` | With padding around them (set in theme overrides) |
| `CenterContainer` | Centred at their minimum size |
| `PanelContainer` | On a background panel |
| `ScrollContainer` | In a scrollable area |
| `FlowContainer` | Wrapping onto new lines like text |
| `AspectRatioContainer`, `SplitContainer`, `TabContainer` | Keeping a ratio, side by side with a draggable divider, as tabs |

Inside a container, a child’s own position and anchors are ignored; only its minimum size and size flags matter. Nest containers to build any layout: a menu is usually a `CenterContainer` holding a `VBoxContainer` of buttons. The gap between children is a theme constant called `separation`, which you can override per container under **Theme Overrides > Constants** in the Inspector.

### 9.3 Common controls

| Control | Purpose | Key members |
| --- | --- | --- |
| `Label` | Plain text | `text`, `horizontal_alignment`, `autowrap_mode` |
| `RichTextLabel` | Formatted text with BBCode such as `[b]bold[/b]` and `[color=red]` | `bbcode_enabled`, `text`, `visible_ratio` for typewriter effects |
| `Button` | Clickable button with text and an optional icon | `pressed` signal, `disabled`, `toggle_mode` |
| `TextureButton` | Button drawn with images | `texture_normal`, `texture_pressed`, `texture_hover` |
| `CheckBox`, `CheckButton` | On and off toggles | `button_pressed`, `toggled(on)` signal |
| `HSlider`, `VSlider`, `SpinBox` | Choosing a number | `min_value`, `max_value`, `step`, `value`, `value_changed` signal |
| `ProgressBar`, `TextureProgressBar` | Health bars, loading bars | `value`, `max_value` |
| `LineEdit`, `TextEdit` | Single-line and multi-line text input | `text`, `text_submitted` signal |
| `OptionButton` | Drop-down list | `add_item()`, `item_selected(index)` signal |
| `TextureRect`, `NinePatchRect`, `Panel` | Images and backgrounds; a nine-patch stretches without distorting corners | `texture`, `stretch_mode` |

Godot 4.8 added automatic font sizing to `Label` and `RichTextLabel`, shrinking text between a minimum and maximum size to fit its box, which is useful for localised text of varying length.

### 9.4 Themes and fonts

A **theme** is a resource holding every visual setting for controls: fonts, colours, constants and **StyleBoxes** (backgrounds and borders). Assign a theme to a control’s `theme` property and it applies to that control and all its children; set it in **Project Settings > GUI > Theme > Custom** to apply it to the whole game.

To make one, create a **New Theme** resource and open it in the **Theme** editor at the bottom of the screen. Add the types you want to style (`Button`, `Label`, `PanelContainer`), then set their items. A `StyleBoxFlat` gives a rectangle with background colour, border and rounded corners, enough for a clean modern look without any images. **Theme type variations** let you define a style such as `TitleLabel`, based on `Label`, and pick it per control in the Inspector’s **Theme Type Variation** field.

For small changes to one control, use the Inspector’s **Theme Overrides** section instead of a full theme.

**Fonts.** Drop a TTF, OTF or WOFF font file into the project and use it as the theme’s default font or in an override. Godot renders fonts as multichannel signed distance fields if you enable that import option, which keeps text sharp at any scale. A `FontVariation` resource adds bold, spacing or OpenType features to an existing font.

**Sounds.** Since Godot 4.8 a theme can also hold sounds that play on UI events, such as a button press or a tab switch, so you can give a whole interface click sounds without code.

### 9.5 Focus and controller navigation

A game played with a keyboard or controller needs UI that can be navigated without a mouse. Controls with a **focus mode** of **All** can take keyboard focus; the focused control shows a highlight and responds to `ui_accept`. Arrow keys and the D-pad move focus between controls using the built-in `ui_up`, `ui_down`, `ui_left` and `ui_right` actions, and Godot picks the nearest control in each direction. When its guess is wrong, set the **Focus > Neighbor** properties by hand.

Nothing has focus until you give it some, so every menu should call `grab_focus()` on its first button when it opens.

### 9.6 A HUD over the game

Game UI usually lives under a `CanvasLayer`. A canvas layer draws on its own layer, unaffected by `Camera2D`, so the HUD stays still while the world scrolls. Higher `layer` values draw on top: the HUD might be layer 1 and a pause menu layer 2. For 3D games, the same `CanvasLayer` approach draws UI over the 3D view.

With the stretch mode set to `canvas_items` (Chapter 7), UI scales with the window. Design the UI at your base resolution and anchor elements to the corners and edges they belong to.

### 9.7 Translating your game

If you might translate the game, prepare early. Write UI text in your main language; Godot’s controls translate their `text` automatically when a translation is loaded, and `tr("KEY")` translates strings in code. Translations come from CSV files or gettext PO files added in **Project Settings > Localization**. Use the pseudolocalisation preview (in the editor since Godot 4.8) to spot text that will overflow when translated.

### 9.8 Importing audio

Godot imports three audio formats:

| Format | Best for | Notes |
| --- | --- | --- |
| WAV | Short sound effects | Uncompressed or lightly compressed; fastest to play; loop points set in the Import dock |
| Ogg Vorbis | Music and long ambience | Compressed; set **Loop** in the Import dock for music |
| MP3 | Music, when that is what you have | Compressed; loops supported |

Keep effects short and trimmed so they start the instant they are triggered. Sound effects can be found under free licences at sites such as freesound.org (check each file’s licence) and in Kenney’s audio packs.

### 9.9 Playing sounds

Three nodes play an `AudioStream` resource:

| Node | Sound is | Use for |
| --- | --- | --- |
| `AudioStreamPlayer` | Not positional: the same in both ears | Music, UI clicks, announcer voices |
| `AudioStreamPlayer2D` | Panned and attenuated by distance from the 2D camera’s centre | Explosions, footsteps and enemies in a 2D world |
| `AudioStreamPlayer3D` | Positioned in 3D relative to the listener (the current camera) | All world sounds in 3D games |

They share the important properties: `stream`, `volume_db` (decibels; 0 is unchanged, -6 is roughly half the perceived volume), `pitch_scale`, `autoplay`, `bus` and `max_polyphony` (how many copies of the sound may overlap; the default of 1 cuts off the previous play). Call `play()` to start, `stop()` to stop, and connect `finished` to react when a sound ends.

The same sound repeated identically sounds mechanical. Two cheap fixes: vary `pitch_scale` slightly at random before each play, or use an **AudioStreamRandomizer** resource as the stream, which picks among several variations and randomises pitch and volume within ranges you set.

A common mistake is putting the sound on a node that is about to be freed: an enemy’s death sound stops the instant the enemy is freed. Play it from a node that survives (the level, or an audio autoload), or hide the enemy and free it when the sound’s `finished` signal fires.

### 9.10 Audio buses

Every player sends its sound to a **bus**. Open the **Audio** panel at the bottom of the editor: there is one bus, **Master**, which goes to the speakers. Add buses (for example **Music** and **SFX**) that feed into Master, and set each player’s `bus` property. Now you can set each group’s volume separately, which is what a game’s settings menu needs, and add effects per bus: reverb for a cave, a low-pass filter to muffle everything while paused, a compressor on Master to stop loud moments clipping. The layout saves to `res://default_bus_layout.tres`.

In code, buses are addressed by index:

```gdscript
# Fragment
var music_bus := AudioServer.get_bus_index("Music")
AudioServer.set_bus_volume_db(music_bus, -10.0)
AudioServer.set_bus_volume_linear(music_bus, 0.5)   # 0.0 to 1.0, easier for sliders
AudioServer.set_bus_mute(music_bus, true)
```

Volume sliders should work in linear terms (0 to 1) and convert to decibels, because hearing is logarithmic: `set_bus_volume_linear()` does that conversion for you, as do the global functions `linear_to_db()` and `db_to_linear()`.

### 9.11 Worked example: a main menu with volume settings

This example builds a main menu with Start, Options and Quit buttons, an options panel with music and effects volume sliders, controller navigation, menu music and click sounds that play from an audio autoload.

**Assets and buses.** Add a short click sound as `res://audio/click.wav` and a looping music track as `res://audio/menu_music.ogg` (set **Loop** on in its Import dock). In the Audio panel, add two buses named `Music` and `SFX`.

**The audio autoload.** Save this as `res://autoload/audio.gd` and register it as the autoload `Audio`:

```gdscript
extends Node

const CLICK_SOUND: AudioStream = preload("res://audio/click.wav")

var _music_player: AudioStreamPlayer
var _ui_player: AudioStreamPlayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_music_player = AudioStreamPlayer.new()
	_music_player.bus = &"Music"
	add_child(_music_player)
	_ui_player = AudioStreamPlayer.new()
	_ui_player.bus = &"SFX"
	_ui_player.max_polyphony = 4
	_ui_player.stream = CLICK_SOUND
	add_child(_ui_player)


func play_music(stream: AudioStream) -> void:
	if _music_player.stream == stream and _music_player.playing:
		return
	_music_player.stream = stream
	_music_player.play()


func play_click() -> void:
	_ui_player.pitch_scale = randf_range(0.95, 1.05)
	_ui_player.play()
```

Because the players live in an autoload, music keeps playing across scene changes, and `play_music()` does nothing if the requested track is already playing, so returning to the menu does not restart it. The process mode keeps the audio running while the game is paused.

**The menu scene.** Build `res://ui/main_menu.tscn`. Nodes marked with `%` use **Access as Unique Name** (Chapter 2):

```text
MainMenu (Control)                  Full Rect; main_menu.gd
└── CenterContainer                 Full Rect
    └── VBoxContainer
        ├── TitleLabel (Label)      "Sky Hopper", large font
        ├── %MainButtons (VBoxContainer)
        │   ├── %StartButton (Button)    "Start"
        │   ├── %OptionsButton (Button)  "Options"
        │   └── %QuitButton (Button)     "Quit"
        └── %OptionsPanel (PanelContainer)
            └── VBoxContainer
                ├── Label               "Music"
                ├── %MusicSlider (HSlider)   min 0, max 1, step 0.05
                ├── Label               "Effects"
                ├── %SfxSlider (HSlider)     min 0, max 1, step 0.05
                └── %BackButton (Button)     "Back"
```

Give the sliders a **Custom Minimum Size** of `(300, 0)` so they are wide enough to use. Attach `res://ui/main_menu.gd`:

```gdscript
extends Control

const GAME_SCENE_PATH: String = "res://levels/test_level.tscn"
const MENU_MUSIC: AudioStream = preload("res://audio/menu_music.ogg")

@onready var main_buttons: VBoxContainer = %MainButtons
@onready var options_panel: PanelContainer = %OptionsPanel
@onready var start_button: Button = %StartButton
@onready var music_slider: HSlider = %MusicSlider
@onready var sfx_slider: HSlider = %SfxSlider


func _ready() -> void:
	options_panel.hide()
	start_button.pressed.connect(_on_start_pressed)
	%OptionsButton.pressed.connect(_on_options_pressed)
	%QuitButton.pressed.connect(_on_quit_pressed)
	%BackButton.pressed.connect(_on_back_pressed)

	music_slider.value = _get_bus_volume("Music")
	sfx_slider.value = _get_bus_volume("SFX")
	music_slider.value_changed.connect(_on_volume_changed.bind("Music"))
	sfx_slider.value_changed.connect(_on_volume_changed.bind("SFX"))

	Audio.play_music(MENU_MUSIC)
	start_button.grab_focus()


func _on_start_pressed() -> void:
	Audio.play_click()
	get_tree().change_scene_to_file(GAME_SCENE_PATH)


func _on_options_pressed() -> void:
	Audio.play_click()
	main_buttons.hide()
	options_panel.show()
	music_slider.grab_focus()


func _on_back_pressed() -> void:
	Audio.play_click()
	options_panel.hide()
	main_buttons.show()
	start_button.grab_focus()


func _on_quit_pressed() -> void:
	get_tree().quit()


func _on_volume_changed(value: float, bus_name: String) -> void:
	var index := AudioServer.get_bus_index(bus_name)
	AudioServer.set_bus_volume_linear(index, value)
	AudioServer.set_bus_mute(index, is_zero_approx(value))
	if bus_name == "SFX":
		Audio.play_click()


func _get_bus_volume(bus_name: String) -> float:
	return AudioServer.get_bus_volume_linear(AudioServer.get_bus_index(bus_name))
```

Make `main_menu.tscn` the project’s main scene and run it. Navigate with the mouse, or with the arrow keys and Enter, or with a controller; adjust the sliders and hear the difference.

Notes on the design:

- One handler serves both sliders: `bind("Music")` and `bind("SFX")` append the bus name after the slider’s own `value` argument, matching the handler’s two parameters.
- The sliders are initialised from the buses’ current volume before their signals are connected, so setting them does not trigger the handler.
- Dragging the effects slider plays the click at the new volume, so players hear what they are choosing.
- Muting the bus at zero avoids the tiny residual sound that a very low decibel value can leave.
- The volumes are lost when the game closes. Chapter 10 saves them to a settings file.

### Common mistakes

- **A full-screen control with mouse filter Stop** blocking game input. Use **Ignore** for decorative containers.
- **Setting position or size on a container’s child.** The container overrides it; use size flags and minimum size.
- **No initial focus.** Keyboard and controller players cannot use a menu until something has focus. Call `grab_focus()`.
- **UI under a `Camera2D` instead of a `CanvasLayer`.** It scrolls away with the world.
- **Sounds cut off when the node is freed.** Play them from a node that outlives the event.
- **`max_polyphony` left at 1** for rapid effects such as gunfire, so each shot cuts off the last.
- **Sliders mapped straight to decibels.** Use linear volume and let Godot convert.

### Summary

- Controls are positioned by anchors and offsets, or laid out by containers using minimum sizes and size flags.
- Mouse filters decide which controls consume clicks; set decorative full-screen controls to **Ignore**.
- Themes style every control from one resource, with StyleBoxes, fonts, type variations and, since 4.8, sounds.
- Give menus initial focus so keyboard and controller navigation work through the `ui_*` actions.
- Put HUDs and menus on `CanvasLayer` nodes.
- WAV for effects, Ogg Vorbis for music; `AudioStreamPlayer`, `AudioStreamPlayer2D` and `AudioStreamPlayer3D` play them; vary pitch or use `AudioStreamRandomizer` to avoid repetition.
- Route sounds through buses for separate volumes and effects; control them with `AudioServer` in linear terms.

### Exercises

1. Build a HUD with a heart icon and a `ProgressBar` health bar in the top-left corner and a score label in the top-right corner, using anchors and containers so both stay in their corners at any window size.
2. Add a fullscreen `CheckBox` to the options panel that toggles `get_window().mode` between `Window.MODE_WINDOWED` and `Window.MODE_FULLSCREEN`.
3. Make a `RichTextLabel` dialogue box that reveals its text one character at a time by tweening `visible_ratio` from 0 to 1 over a time proportional to the text’s length.
4. Add an `AudioStreamRandomizer` with three footstep sounds to the platformer character from Chapter 8 and play it every 0.3 seconds while the character runs on the floor.
5. Add a low-pass filter effect to the Music bus and enable it only while the game is paused, using `AudioServer.set_bus_effect_enabled()`.
6. Create a theme with a `StyleBoxFlat` for buttons (dark background, 2-pixel light border, 6-pixel rounded corners) and different background colours for the hover and pressed states, and apply it project-wide.

## Chapter 10: Resources, data and saving

Nodes do things; **resources** hold data. This chapter explains how resources work and how to define your own, which is Godot’s best tool for game data such as items, enemy stats and level settings. It then covers where files may be written, the main save formats and their trade-offs, and finishes with a settings file and a versioned save system that the 2D game in Chapter 11 uses.

### 10.1 What a resource is

A **resource** is a data object: a texture, a sound, a font, a material, a scene (`PackedScene`), a theme, a collision shape. Resources extend `RefCounted`, so they free themselves when nothing uses them. They can be stored inside a scene file (a **built-in** resource) or in their own file: `.tres` for a readable text format, `.res` for a compact binary one.

Two properties of resources matter every day:

1. **Godot loads each resource file once.** Every `load("res://player/sword.tres")` returns the same object from a cache.
2. **Resources are shared, not copied.** If ten enemies use the same `ShaderMaterial` and one changes a shader parameter, all ten change.

Sharing is efficient but surprises people. When each instance needs its own copy, either tick **Local to Scene** in the resource’s Inspector (each scene instance then gets a copy when it loads), or call `duplicate()` in code:

```gdscript
# Fragment: give this enemy its own material before changing it
func _ready() -> void:
	$Sprite2D.material = $Sprite2D.material.duplicate()
	$Sprite2D.material.set_shader_parameter("flash_amount", 0.0)
```

### 10.2 Custom resources

You can define your own resource types with a script that extends `Resource`. Exported variables become editable fields:

```gdscript
class_name ItemData
extends Resource

enum Kind { CONSUMABLE, WEAPON, KEY }

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var icon: Texture2D
@export var kind: Kind = Kind.CONSUMABLE
@export_range(0, 9999) var price: int = 10
@export_range(1, 999) var max_stack: int = 99


func is_stackable() -> bool:
	return max_stack > 1
```

Now right-click in the FileSystem dock, choose **Create New > Resource**, pick `ItemData`, and save it as `res://items/potion.tres`. The Inspector shows your fields; fill them in. Make as many items as you like, each a small file that a designer can edit without touching code.

Nodes use them through exported variables:

```gdscript
class_name Pickup
extends Area2D

@export var item: ItemData
@export var quantity: int = 1


func _ready() -> void:
	$Sprite2D.texture = item.icon
```

Drop a `Pickup` into a level and drag `potion.tres` onto its **Item** field. Resources can contain other resources and typed arrays of them, so a `LootTable` resource can export `Array[ItemData]`, and an `EnemyData` resource can hold health, speed and a `LootTable`.

This pattern, often called **data-driven design**, separates what a thing is (the resource) from what it does (the node). It suits anything you will have many variants of: weapons, enemies, spells, dialogue lines, level definitions. It also suits the weapon hierarchy from Chapter 4, which would be easier to tune as resources than as hard-coded classes.

If your data is a big table that someone maintains in a spreadsheet, keep it as CSV or JSON instead and load it at startup; custom resources shine for data edited one item at a time in the editor.

### 10.3 Loading resources

`preload()` loads when the script loads and needs a constant path. `load()` loads when called and accepts any path. For large resources such as a whole level, both block the game until loading finishes, which can freeze the screen. `ResourceLoader` can load in the background instead, which is how loading screens work:

```gdscript
extends Control

@export_file("*.tscn") var scene_path: String

@onready var progress_bar: ProgressBar = $ProgressBar


func _ready() -> void:
	ResourceLoader.load_threaded_request(scene_path)


func _process(_delta: float) -> void:
	var progress: Array = []
	var status := ResourceLoader.load_threaded_get_status(scene_path, progress)
	if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		progress_bar.value = progress[0] * 100.0
	elif status == ResourceLoader.THREAD_LOAD_LOADED:
		var scene := ResourceLoader.load_threaded_get(scene_path) as PackedScene
		get_tree().change_scene_to_packed(scene)
	else:
		push_error("Could not load " + scene_path)
		set_process(false)
```

A parameter you deliberately do not use is named with a leading underscore, `_delta` here, which tells Godot not to warn about it.

### 10.4 Where files can be written

Two path prefixes matter:

- **`res://`** is the project folder. In an exported game it is packed inside the game’s files and is **read-only**. Never try to save there.
- **`user://`** is a writable folder for this game on the player’s machine. Save files, settings and logs go here.

By default `user://` is at `%APPDATA%\Godot\app_userdata\[project name]` on Windows, `~/Library/Application Support/Godot/app_userdata/[project name]` on macOS, and `~/.local/share/godot/app_userdata/[project name]` on Linux. Turn on **Project Settings > Application > Config > Use Custom User Dir** to drop the `Godot/app_userdata` part, which looks more professional in a shipped game. **Project > Open User Data Folder** opens it in your file manager, and `OS.get_user_data_dir()` returns the path.

### 10.5 Choosing a save format

Godot offers several ways to write data. They differ in readability, in whether they keep Godot types such as `Vector2`, and in safety:

| Format | API | Keeps Godot types | Readable | Safe to load from untrusted files | Best for |
| --- | --- | --- | --- | --- | --- |
| ConfigFile | `ConfigFile` | Yes | Yes (INI-like) | Use with care: its text format can describe objects | Settings |
| JSON | `JSON.stringify()`, `JSON.parse_string()` | No: numbers become floats, vectors need converting | Yes | Yes | Save games, data shared with other tools |
| Binary variant | `FileAccess.store_var()`, `get_var()` | Yes | No | Yes with the default `allow_objects = false` | Compact saves |
| Resource | `ResourceSaver.save()`, `load()` | Yes, including your custom resources | `.tres` is | **No** | Editor data, not player saves |

Three warnings sit behind that table.

**JSON loses types.** JSON has only one number type, so integers come back as floats (convert with `int()`), and a `Vector2` is written as a string unless you convert it. `JSON.from_native()` and `JSON.to_native()` convert Godot values to and from a JSON-friendly form that keeps their types, if you need that.

**Saving a custom resource is tempting but risky for player data.** `ResourceSaver.save(my_save_resource, "user://save.tres")` is one line, and loading it back gives you typed data. But a `.tres` or `.res` file can include or reference scripts, which run when the file is loaded. Players share save files, and a tampered one could then run code on someone’s machine. Use resources for data you ship with the game, and JSON or `store_var()` for files players can swap. ConfigFile is ideal for a player's own settings, which nobody else hands them.

**Never enable object deserialisation for untrusted data.** `get_var(true)` and `JSON.to_native(data, true)` can recreate objects with code in them. Leave those arguments at their defaults.

Godot can encrypt files with `FileAccess.open_encrypted_with_pass()`. Encryption slows down casual editing, but the key ships inside the game, so do not rely on it to stop a determined player.

### 10.6 Worked example, part 1: a settings file

Chapter 9’s volume sliders forget their values when the game closes. This autoload saves and restores settings with `ConfigFile`. Save it as `res://autoload/settings.gd` and register it as the autoload `Settings`, placed above `Audio` in the autoload list so it loads first:

```gdscript
extends Node

const PATH: String = "user://settings.cfg"

var music_volume: float = 0.8
var sfx_volume: float = 0.8
var fullscreen: bool = false


func _ready() -> void:
	load_settings()
	apply()


func load_settings() -> void:
	var config := ConfigFile.new()
	if config.load(PATH) != OK:
		return  # No file yet (first run): keep the defaults.
	music_volume = config.get_value("audio", "music_volume", music_volume)
	sfx_volume = config.get_value("audio", "sfx_volume", sfx_volume)
	fullscreen = config.get_value("video", "fullscreen", fullscreen)


func save_settings() -> void:
	var config := ConfigFile.new()
	config.set_value("audio", "music_volume", music_volume)
	config.set_value("audio", "sfx_volume", sfx_volume)
	config.set_value("video", "fullscreen", fullscreen)
	var error := config.save(PATH)
	if error != OK:
		push_error("Could not save settings: " + error_string(error))


func apply() -> void:
	_set_bus_volume("Music", music_volume)
	_set_bus_volume("SFX", sfx_volume)
	get_window().mode = Window.MODE_FULLSCREEN if fullscreen else Window.MODE_WINDOWED


func _set_bus_volume(bus_name: String, value: float) -> void:
	var index := AudioServer.get_bus_index(bus_name)
	AudioServer.set_bus_volume_linear(index, value)
	AudioServer.set_bus_mute(index, is_zero_approx(value))
```

The file it writes is plain text:

```text
[audio]

music_volume=0.8
sfx_volume=0.55

[video]

fullscreen=false
```

To connect it to the menu from Chapter 9, change the menu’s volume handler to update `Settings` and save:

```gdscript
# Fragment: replaces _on_volume_changed() in main_menu.gd
func _on_volume_changed(value: float, bus_name: String) -> void:
	if bus_name == "Music":
		Settings.music_volume = value
	else:
		Settings.sfx_volume = value
		Audio.play_click()
	Settings.apply()
	Settings.save_settings()
```

Every call to `get_value()` passes the current value as its default, so a settings file from an older version of the game, missing a newer key, still loads cleanly.

### 10.7 Worked example, part 2: a versioned save game

A save game should store the **state** of the game, not its scenes: which levels are unlocked, best times, collected totals, the player’s inventory. The game rebuilds scenes from that state. This keeps saves small, readable and independent of how you restructure scenes later.

Save this as `res://autoload/save_manager.gd` and register it as `SaveManager`:

```gdscript
extends Node

const SAVE_PATH: String = "user://save.json"
const SAVE_VERSION: int = 1

var unlocked_level: int = 1
var total_coins: int = 0
var best_times: Dictionary[String, float] = {}


func _ready() -> void:
	load_game()


func record_level_complete(level_number: int, level_id: String, time_seconds: float, coins: int) -> void:
	unlocked_level = maxi(unlocked_level, level_number + 1)
	total_coins += coins
	if not best_times.has(level_id) or time_seconds < best_times[level_id]:
		best_times[level_id] = time_seconds
	save_game()


func save_game() -> void:
	var data := {
		"version": SAVE_VERSION,
		"unlocked_level": unlocked_level,
		"total_coins": total_coins,
		"best_times": best_times,
	}
	# Write to a temporary file first, so a crash mid-write cannot destroy the old save.
	var temp_path := SAVE_PATH + ".tmp"
	var file := FileAccess.open(temp_path, FileAccess.WRITE)
	if file == null:
		push_error("Could not save: " + error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	DirAccess.rename_absolute(temp_path, SAVE_PATH)


func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(parsed) != TYPE_DICTIONARY:
		push_warning("Save file is damaged; starting a new game.")
		return
	var data: Dictionary = parsed
	var version := int(data.get("version", 0))
	if version > SAVE_VERSION:
		push_warning("Save file is from a newer version of the game; ignoring it.")
		return
	unlocked_level = int(data.get("unlocked_level", 1))
	total_coins = int(data.get("total_coins", 0))
	best_times.clear()
	var times: Dictionary = data.get("best_times", {})
	for level_id in times:
		best_times[str(level_id)] = float(times[level_id])


func delete_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(SAVE_PATH)
	unlocked_level = 1
	total_coins = 0
	best_times.clear()
```

A save file looks like this:

```json
{
	"best_times": {
		"level_1": 41.3
	},
	"total_coins": 17,
	"unlocked_level": 2,
	"version": 1
}
```

`stringify()` sorts keys alphabetically by default, and the `"\t"` argument indents the output for readability. JSON has only one number type, so when the file is read back every number, `17` included, arrives as a float, which is why `load_game()` converts with `int()` and `float()`.

The design choices are deliberate:

- **A version number.** When a later update changes the save layout (say, `best_times` gains a coin count per level), `load_game()` can read `version`, convert old data, and carry on, instead of crashing or wiping players’ progress.
- **Defaults everywhere.** `data.get(key, default)` means a missing field never crashes the load.
- **Validation.** A file that does not parse to a dictionary, whether truncated, hand-edited or corrupted, is reported and ignored rather than trusted.
- **Atomic writes.** Writing to a temporary file and renaming it over the old one means that a crash or power cut during the write leaves the previous save intact. `rename_absolute()` replaces an existing destination file.
- **No objects.** JSON cannot carry code, so a shared or tampered save file can at worst contain wrong numbers.

Call `SaveManager.record_level_complete(1, "level_1", 41.3, 12)` when a level ends, and read `SaveManager.unlocked_level` in a level select menu. Chapter 11 does both.

### Common mistakes

- **Saving to `res://`.** It works in the editor and fails in exported games. Use `user://`.
- **Changing a shared resource** and affecting every user of it. Use **Local to Scene** or `duplicate()`.
- **Loading player-supplied `.tres` or `.res` files.** They can run scripts. Use JSON, ConfigFile or `store_var()` for player data.
- **Expecting integers back from JSON.** Convert with `int()`.
- **No version field.** The first update that changes your save layout will break existing saves.
- **Assuming a file opened.** `FileAccess.open()` returns `null` on failure; check it and report `FileAccess.get_open_error()`.
- **Loading a big level with `load()` in the middle of play.** Use threaded loading behind a loading screen.

### Summary

- Resources are cached, shared, reference-counted data objects stored in scenes or in `.tres` and `.res` files.
- Custom resources (`extends Resource` with exports) make data-driven design easy: one file per item, enemy or level, edited in the Inspector.
- `ResourceLoader.load_threaded_request()` loads in the background for loading screens.
- `res://` is read-only once exported; write to `user://`.
- ConfigFile suits settings; JSON or `store_var()` suit save games; resources suit shipped data but are unsafe for player files.
- Good save systems store state, carry a version, validate input, use defaults, and write atomically.

### Exercises

1. Create an `EnemyData` resource with `display_name`, `max_health`, `speed`, `damage` and a `sprite` texture, make two enemy files from it, and write an enemy script that reads all its values from an exported `EnemyData`.
2. Two enemies share a `ShaderMaterial`. When one is hit it flashes white, and so does the other. Give two different fixes.
3. Extend `Settings` with a `fullscreen` checkbox in the options menu that updates and saves the setting.
4. Version 2 of your game stores `best_times` as a dictionary of `{"time": float, "coins": int}` per level. Write the part of `load_game()` that converts a version 1 file to the new layout.
5. Rewrite `save_game()` and `load_game()` to use `store_var()` and `get_var()` instead of JSON. What do you gain and lose?
6. Explain to a teammate, in two or three sentences, why loading `user://save.tres` written by `ResourceSaver` is a security risk while loading `user://save.json` is not.

## Chapter 11: Project: a complete 2D platformer

This chapter assembles the last ten chapters into a finished game: **Sky Hopper**, a short platformer with two levels. The player runs and jumps through each level, collects coins, avoids spikes, stomps patrolling slimes and reaches a flag. A HUD shows health, coins and time; finishing a level shows the results, saves the best time and unlocks the next level; the main menu remembers progress and settings. Chapter 16 exports it.

The chapter reuses code from earlier chapters rather than repeating it: the player from Chapter 8, the menu and audio autoload from Chapter 9, and the settings and save autoloads from Chapter 10. Where a script changes, the text shows the change.

### 11.1 Plan before you build

Even a small game benefits from a one-page plan. Sky Hopper’s:

| Element | Decision |
| --- | --- |
| Core loop | Run, jump, collect, avoid, reach the flag, beat your time |
| Player | Chapter 8 controller, plus 3 health points, knockback, a second of invincibility after a hit, and a bounce when stomping |
| Hazards | Spikes (1 damage); slimes that patrol, turn at walls and ledges, hurt on contact and die when stomped; falling off the level |
| Collectibles | Coins, counted per level |
| Flow | Main menu, level 1, results, level 2, results, menu; death restarts the level |
| Persistence | Unlocked level, best times and total coins (`SaveManager`); volumes (`Settings`) |
| Scope limits | Two levels, one enemy type, no checkpoints, no lives |

The scope limits matter as much as the features. Finishing a small game teaches more than abandoning a large one.

### 11.2 Project setup

Start a new project named `sky_hopper` with the **Compatibility** renderer, so it can be exported for the web. Then configure:

1. **Display > Window:** viewport 640 by 360, stretch mode `canvas_items`, aspect `expand`. A small base resolution suits 16-pixel tiles; the game scales to any window.
2. **Rendering > Textures > Canvas Textures > Default Texture Filter:** `Nearest`, if your art is pixel art.
3. **Input Map:** `move_left`, `move_right`, `jump` (Chapter 8) and `pause` (Chapter 6).
4. **Layer Names > 2D Physics:** 1 `world`, 2 `player`, 3 `enemies`, 4 `triggers`.
5. **Audio panel:** buses `Music` and `SFX`.
6. **Autoloads,** in this order: `Settings` (Chapter 10), `Audio` (Chapter 9), `SaveManager` (Chapter 10).

Use this folder layout:

```text
res://
├── art/          tiles.png, player and enemy sprites, coin, spikes, flag
├── audio/        click.wav, coin.wav, stomp.wav, hurt.wav, menu_music.ogg, level_music.ogg
├── autoload/     settings.gd, audio.gd, save_manager.gd
├── player/       player.tscn, player.gd
├── enemies/      slime.tscn, slime.gd
├── objects/      coin.tscn, coin.gd, spikes.tscn, spikes.gd, goal_flag.tscn, goal_flag.gd
├── levels/       level.gd, level_1.tscn, level_2.tscn
└── ui/           main_menu.tscn, main_menu.gd, hud.tscn, hud.gd, level_complete.tscn, level_complete.gd
```

For art and sound, Kenney’s free *Pixel Platformer* graphics and audio packs (CC0) contain everything Sky Hopper needs. Simple coloured shapes work too; the code does not care.

The collision plan, which every scene below follows:

| Object | Node type | Layer | Mask |
| --- | --- | --- | --- |
| Level tiles | `TileMapLayer` physics layer | 1 world | none |
| Player | `CharacterBody2D` | 2 player | 1 world |
| Slime body | `CharacterBody2D` | 3 enemies | 1 world |
| Slime hurt and stomp areas, coins, spikes, flag | `Area2D` | 4 triggers | 2 player |

The player’s mask includes only the world, so the player passes through slimes physically; all player and enemy contact goes through areas, which gives precise control over who hurts whom.

### 11.3 Audio: one-shot sound effects

Add this function to `audio.gd` from Chapter 9. It creates a temporary player for each effect, so effects can overlap and survive the node that triggered them:

```gdscript
# Fragment: add to audio.gd from Chapter 9
func play_sfx(stream: AudioStream, pitch_variation: float = 0.05) -> void:
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.bus = &"SFX"
	player.pitch_scale = 1.0 + randf_range(-pitch_variation, pitch_variation)
	add_child(player)
	player.play()
	player.finished.connect(player.queue_free)
```

Each player frees itself when its sound finishes. For a game with hundreds of sounds per second you would keep a pool of players instead; for Sky Hopper this is plenty.

### 11.4 The player

Start from `player.tscn` and `player.gd` from Section 8.8, with collision layer 2 and mask 1. Add health, damage, invincibility, the stomp bounce and death. Insert these members and functions into `player.gd` (the signals and variables go with the others at the top):

```gdscript
# Fragment: additions to player.gd from Chapter 8
signal health_changed(current: int, maximum: int)
signal died

const HURT_SOUND: AudioStream = preload("res://audio/hurt.wav")

@export var max_health: int = 3
@export var invincibility_time: float = 1.0
@export var bounce_velocity: float = -320.0

var health: int
var _invincible: bool = false


func _ready() -> void:
	health = max_health


func take_damage(amount: int, from_position: Vector2) -> void:
	if _invincible or health == 0:
		return
	health = maxi(health - amount, 0)
	health_changed.emit(health, max_health)
	Audio.play_sfx(HURT_SOUND)
	if health == 0:
		_die()
		return
	velocity = Vector2(signf(global_position.x - from_position.x) * 200.0, -250.0)
	_start_invincibility()


func bounce() -> void:
	velocity.y = bounce_velocity


func _start_invincibility() -> void:
	_invincible = true
	var tween := create_tween().set_loops(5)
	tween.tween_property(sprite, "modulate:a", 0.2, invincibility_time / 10.0)
	tween.tween_property(sprite, "modulate:a", 1.0, invincibility_time / 10.0)
	await get_tree().create_timer(invincibility_time, false).timeout
	_invincible = false


func _die() -> void:
	set_physics_process(false)
	died.emit()
	var tween := create_tween().set_parallel()
	tween.tween_property(sprite, "rotation", PI, 0.4)
	tween.tween_property(sprite, "modulate:a", 0.0, 0.4)
```

What each part does:

- **Damage** knocks the player away from the source of damage (the sign of the horizontal difference gives the direction) and up, then starts invincibility.
- **Invincibility** blinks the sprite five times by looping a two-step tween on `modulate:a`, the alpha channel of `modulate`. A property path with a colon tweens one component of a property. The timer is created with `process_always` false, so pausing the game pauses it too.
- **Death** stops the physics process, so the player no longer moves or reads input, announces `died`, and spins and fades the sprite. The level decides what death means.
- `health == 0` doubles as the dead check, so a dead player cannot take more damage.

**Falling off the level.** Add a wide `Area2D` named `KillZone` along the bottom of each level, below the lowest platform, on layer 4 with mask 2. It must not go through `take_damage()`, because a player who falls while invincible would ignore the damage and fall for ever, so it restarts the level directly:

```gdscript
extends Area2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		# Deferred: changing scene inside a physics callback is unsafe.
		get_tree().reload_current_scene.call_deferred()
```

### 11.5 Coins, spikes and the goal flag

All three are `Area2D` scenes on layer 4 with mask 2, so they only notice the player.

**Coin** (`res://objects/coin.tscn`): an `Area2D` root named `Coin` with a `Sprite2D` (or `AnimatedSprite2D` for a spinning coin) and a `CollisionShape2D` with a small circle. Script:

```gdscript
class_name Coin
extends Area2D

signal collected

const PICKUP_SOUND: AudioStream = preload("res://audio/coin.wav")


func _ready() -> void:
	add_to_group("coins")
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if not body is Player:
		return
	$CollisionShape2D.set_deferred("disabled", true)
	collected.emit()
	Audio.play_sfx(PICKUP_SOUND)
	var tween := create_tween().set_parallel()
	tween.tween_property(self, "position:y", position.y - 30.0, 0.3)
	tween.tween_property(self, "modulate:a", 0.0, 0.3)
	tween.chain().tween_callback(queue_free)
```

The collision shape is disabled at once so the coin cannot be collected twice while it animates. It is disabled with `set_deferred()` because physics state must not change inside a physics callback such as `body_entered`. The tween runs the rise and the fade in parallel; `chain()` then returns to sequential mode so `queue_free` runs after both.

**Spikes** (`res://objects/spikes.tscn`): an `Area2D` with a spike sprite and a rectangle shape covering the points:

```gdscript
extends Area2D

@export var damage: int = 1


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		body.take_damage(damage, global_position)
```

Notice that a player standing on spikes after their invincibility ends is not hurt again, because `body_entered` fires only on entry. Exercise 3 fixes that.

**Goal flag** (`res://objects/goal_flag.tscn`): an `Area2D` with a flag sprite and a tall rectangle shape:

```gdscript
class_name GoalFlag
extends Area2D

signal reached


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		set_deferred("monitoring", false)
		reached.emit()
```

### 11.6 The slime

The slime walks back and forth, turning at walls and at the edges of platforms. Touching it from the side hurts the player; landing on it from above defeats it.

Build `res://enemies/slime.tscn`:

```text
Slime (CharacterBody2D)        slime.gd; layer 3, mask 1
├── Sprite2D
├── CollisionShape2D           rectangle 14 x 10, at the slime's feet
├── LedgeRay (RayCast2D)       position (-8, 0), target position (0, 12), mask 1
├── HurtArea (Area2D)          layer 4, mask 2
│   └── CollisionShape2D       rectangle 16 x 10, covering the body
└── StompArea (Area2D)         layer 4, mask 2
    └── CollisionShape2D       rectangle 16 x 4, just above the head
```

The ledge ray starts in front of the slime (it faces left at first) and points down. When the ray stops touching floor, the slime is at an edge.

```gdscript
class_name Slime
extends CharacterBody2D

const STOMP_SOUND: AudioStream = preload("res://audio/stomp.wav")

@export var speed: float = 60.0

var _direction: float = -1.0
var _dead: bool = false

@onready var sprite: Sprite2D = $Sprite2D
@onready var ledge_ray: RayCast2D = $LedgeRay
@onready var hurt_area: Area2D = $HurtArea
@onready var stomp_area: Area2D = $StompArea


func _ready() -> void:
	hurt_area.body_entered.connect(_on_hurt_area_body_entered)
	stomp_area.body_entered.connect(_on_stomp_area_body_entered)


func _physics_process(delta: float) -> void:
	if _dead:
		return
	if not is_on_floor():
		velocity += get_gravity() * delta
	velocity.x = _direction * speed
	move_and_slide()
	if is_on_wall() or (is_on_floor() and not ledge_ray.is_colliding()):
		_turn_around()


func _turn_around() -> void:
	_direction = -_direction
	sprite.flip_h = _direction > 0.0
	ledge_ray.position.x = absf(ledge_ray.position.x) * _direction


func _on_stomp_area_body_entered(body: Node2D) -> void:
	if _dead or not body is Player:
		return
	var player := body as Player
	if player.velocity.y > 0.0:
		player.bounce()
		_die()


func _on_hurt_area_body_entered(body: Node2D) -> void:
	if _dead or not body is Player:
		return
	(body as Player).take_damage(1, global_position)


func _die() -> void:
	_dead = true
	collision_layer = 0
	hurt_area.set_deferred("monitoring", false)
	stomp_area.set_deferred("monitoring", false)
	Audio.play_sfx(STOMP_SOUND)
	var tween := create_tween()
	tween.tween_property(sprite, "scale", Vector2(1.4, 0.3), 0.1)
	tween.tween_interval(0.3)
	tween.tween_callback(queue_free)
```

The stomp works because the stomp area sits above the hurt area. A player falling onto the slime enters the stomp area first, with downward velocity, so the slime dies and switches off both areas before the player reaches the hurt area. A player walking into the slime from the side enters only the hurt area. Checking `velocity.y > 0.0` stops a player jumping up through the slime from below from counting as a stomp.

### 11.7 The HUD and the results screen

**HUD** (`res://ui/hud.tscn`): a `CanvasLayer` root named `HUD` holding an `HBoxContainer` anchored across the top with a margin, containing three labels marked as unique names: `%HealthLabel`, `%CoinsLabel` and `%TimeLabel` (give the middle one **Expand** in its horizontal size flags, so the time sits at the right).

```gdscript
class_name HUD
extends CanvasLayer

@onready var health_label: Label = %HealthLabel
@onready var coins_label: Label = %CoinsLabel
@onready var time_label: Label = %TimeLabel


func set_health(current: int, maximum: int) -> void:
	health_label.text = "Health: %d / %d" % [current, maximum]


func set_coins(collected: int, total: int) -> void:
	coins_label.text = "Coins: %d / %d" % [collected, total]


func set_time(seconds: float) -> void:
	time_label.text = format_time(seconds)


static func format_time(seconds: float) -> String:
	return "%d:%05.2f" % [floori(seconds / 60.0), fmod(seconds, 60.0)]
```

`format_time(83.456)` gives `1:23.46`: whole minutes, then seconds padded to five characters with two decimals. It is static, so the results screen can call `HUD.format_time()` without a HUD instance.

**Results screen** (`res://ui/level_complete.tscn`): a `CanvasLayer` root named `LevelComplete`, with `layer` set to 2 so it draws above the HUD, holding a centred `PanelContainer` with a `VBoxContainer` of a title label (“Level complete!”), `%TimeLabel`, `%BestLabel`, `%CoinsLabel`, `%NextButton` (“Next level”) and `%MenuButton` (“Main menu”).

```gdscript
class_name LevelComplete
extends CanvasLayer

signal next_pressed
signal menu_pressed

@onready var time_label: Label = %TimeLabel
@onready var best_label: Label = %BestLabel
@onready var coins_label: Label = %CoinsLabel
@onready var next_button: Button = %NextButton
@onready var menu_button: Button = %MenuButton


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_WHEN_PAUSED
	hide()
	next_button.pressed.connect(next_pressed.emit)
	menu_button.pressed.connect(menu_pressed.emit)


func show_results(time: float, previous_best: float, coins: int, coins_total: int, has_next: bool) -> void:
	time_label.text = "Time: " + HUD.format_time(time)
	if time < previous_best:
		best_label.text = "New best time!"
	else:
		best_label.text = "Best: " + HUD.format_time(previous_best)
	coins_label.text = "Coins: %d / %d" % [coins, coins_total]
	next_button.visible = has_next
	show()
	if has_next:
		next_button.grab_focus()
	else:
		menu_button.grab_focus()
```

The screen only processes while the game is paused, which is exactly when it is shown. Connecting a button’s `pressed` signal directly to `next_pressed.emit` forwards the event in one line: a signal’s `emit` method is a callable like any other.

### 11.8 The level script

Every level scene uses the same script, configured through exports. It counts coins, runs the timer, updates the HUD, handles death and completion, and talks to `SaveManager`.

```gdscript
class_name Level
extends Node2D

const MENU_SCENE: String = "res://ui/main_menu.tscn"
const LEVEL_MUSIC: AudioStream = preload("res://audio/level_music.ogg")

@export var level_number: int = 1
@export var level_id: String = "level_1"
@export_file("*.tscn") var next_level: String

var coins_collected: int = 0
var coins_total: int = 0
var elapsed: float = 0.0

@onready var player: Player = $Player
@onready var hud: HUD = $HUD
@onready var goal: GoalFlag = $GoalFlag
@onready var complete_screen: LevelComplete = $LevelComplete


func _ready() -> void:
	for node in get_tree().get_nodes_in_group("coins"):
		var coin := node as Coin
		coin.collected.connect(_on_coin_collected)
		coins_total += 1
	player.health_changed.connect(hud.set_health)
	player.died.connect(_on_player_died)
	goal.reached.connect(_on_goal_reached)
	complete_screen.next_pressed.connect(_on_next_pressed)
	complete_screen.menu_pressed.connect(_on_menu_pressed)
	hud.set_health(player.health, player.max_health)
	hud.set_coins(0, coins_total)
	Audio.play_music(LEVEL_MUSIC)


func _process(delta: float) -> void:
	elapsed += delta
	hud.set_time(elapsed)


func _on_coin_collected() -> void:
	coins_collected += 1
	hud.set_coins(coins_collected, coins_total)


func _on_player_died() -> void:
	await get_tree().create_timer(1.5).timeout
	get_tree().reload_current_scene()


func _on_goal_reached() -> void:
	var previous_best: float = SaveManager.best_times.get(level_id, INF)
	SaveManager.record_level_complete(level_number, level_id, elapsed, coins_collected)
	get_tree().paused = true
	complete_screen.show_results(elapsed, previous_best, coins_collected, coins_total, not next_level.is_empty())


func _on_next_pressed() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(next_level)


func _on_menu_pressed() -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(MENU_SCENE)
```

The level is the only script that knows about everything else, and it knows only through signals and public functions: the player, coins, flag and screens never refer to the level. That is “call down, signal up” at the scale of a whole game.

Two details: the previous best time is read **before** recording the new result, or the results screen could never say “New best time!”; and the tree is unpaused before changing scene, because the paused state belongs to the tree and would carry over into the next scene.

### 11.9 Building the levels

Create `res://levels/level_1.tscn` with this structure:

```text
Level1 (Node2D)                  level.gd: level_number 1, level_id "level_1", next_level level_2.tscn
├── Background (Parallax2D)      optional sky and hills
├── Ground (TileMapLayer)        tile set with a physics layer on layer 1
├── Coins (Node2D)               coin instances
├── Hazards (Node2D)             spikes instances and the KillZone
├── Enemies (Node2D)             slime instances
├── GoalFlag                     goal_flag.tscn instance
├── Player                       player.tscn instance
│   └── Camera2D                 position smoothing on; limits set to the level's edges
├── HUD                          hud.tscn instance
└── LevelComplete                level_complete.tscn instance
```

The grouping nodes (`Coins`, `Hazards`, `Enemies`) are plain `Node2D`s that keep the Scene dock tidy; the level script finds coins through their group, so their parent does not matter.

Then design. A good first level teaches one idea at a time:

1. A flat start where the player can only run, then a small gap that needs a jump.
2. Coins that lead the eye along the intended path and reward a slightly harder route.
3. The first spikes in a place where touching them is survivable and obvious.
4. The first slime on flat ground, approached from the side, so the player can learn to jump on it safely.
5. A final section that combines two of these, then the flag.

Aim for a level that takes 30 to 60 seconds once known. Make level 2 by duplicating level 1 (**Scene > Save Scene As**), clearing the tiles, and building something harder: moving platforms (Chapter 8’s exercise), slimes on narrow platforms, longer jumps. Set its `level_number` to 2, `level_id` to `"level_2"` and leave `next_level` empty, which hides the Next button on its results screen.

Limit each level’s camera (Chapter 7) so it never shows beyond the edges.

### 11.10 Connecting the menu

In `main_menu.gd` from Chapter 9, start at the furthest unlocked level:

```gdscript
# Fragment: replaces GAME_SCENE_PATH and _on_start_pressed() in main_menu.gd
const LEVEL_COUNT: int = 2


func _on_start_pressed() -> void:
	Audio.play_click()
	var level := mini(SaveManager.unlocked_level, LEVEL_COUNT)
	get_tree().change_scene_to_file("res://levels/level_%d.tscn" % level)
```

Also apply the Chapter 10 change so the volume sliders save. Make `main_menu.tscn` the main scene.

### 11.11 Pausing during play

Add the pause layer from Section 6.6 to each level (or better, make it a scene and instance it), with a **Resume** and a **Main menu** button in place of the plain label, so players can leave mid-level. Remember to unpause before changing scene.

### 11.12 Playtesting and polish

Play the game from the main menu, start to finish, after every significant change. Then watch someone else play it without helping them; where they get stuck or confused is where the game needs work, not the player. A checklist for this stage:

- **Feel.** Is the jump height right for the gaps? Are coyote time and the jump buffer generous enough? Tune the player’s exported values.
- **Fairness.** Can every hazard be seen before it can hurt? Is there time to react to each slime?
- **Feedback.** Does every action have a sound or visual response: jump, land, collect, hurt, stomp, finish?
- **Flow.** Does death restart quickly? Can a player reach the menu from anywhere?
- **Edge cases.** What happens if the player touches the flag and a spike in the same frame? If they pause on the results screen? If the save file is deleted?
- **Debugging aids.** Turn on **Debug > Visible Collision Shapes** to see every shape while the game runs.

Add juice last, once the game works: dust particles on landing (connect to the player’s `landed` signal), screen shake on hurt, a coin counter that pops with a tween when it changes.

### Common mistakes

- **Collision layers set inconsistently** between scenes. Follow the table in Section 11.2 for every object.
- **Changing physics state inside `body_entered`**. Disable shapes and areas with `set_deferred()`.
- **Changing scene while paused** without unpausing. The next scene starts paused.
- **Recording the result before reading the previous best.** The comparison is then always against the new time.
- **A missing sound file.** `preload()` fails when the script loads, with an error naming the path. Add placeholder sounds early.
- **Feature creep.** Finish the two levels before adding a third enemy type.

### Summary

- A one-page plan with explicit scope limits keeps a project finishable.
- A consistent collision table, plus areas for all player and enemy contact, gives precise control over interactions.
- Small, self-contained scenes (coin, spikes, flag, slime, HUD, results) talk only through signals and public functions; one level script ties them together.
- Autoloads carry settings, audio and progress across scenes; `SaveManager` records results and unlocks levels.
- Pausing the tree, with the results screen set to process when paused, freezes gameplay cleanly.
- Playtest from the menu, watch others play, and add juice last.

### Exercises

1. Add a checkpoint: an `Area2D` that, when touched, stores its position in the level script; on death, the level respawns the player there instead of reloading the scene. What other state must be reset or kept?
2. Add a coin bonus: collecting every coin in a level shows “All coins!” on the results screen and stores the fact in `SaveManager`.
3. Fix the spikes so that a player still standing on them when invincibility ends is hurt again. (Hint: check `get_overlapping_bodies()` on a `Timer`, or connect to a signal the player emits when invincibility ends.)
4. Add a level select screen to the main menu, with one button per level, disabled for levels above `SaveManager.unlocked_level`, showing each level’s best time.
5. Give the slime a second type that hops instead of walking, using a `Timer` and an upward velocity, as an inherited scene of `slime.tscn`.
6. Write a list of five things that would most improve Sky Hopper, and estimate for each whether it would take an hour, a day or a week. Which would you do first, and why?

## Chapter 12: 3D fundamentals: meshes, materials, light and cameras

Everything you have learned about nodes, scenes, scripts and signals carries straight into 3D; only the nodes change. This chapter covers 3D coordinates and transforms, the 3D editor, meshes and importing models, physically based materials, lights and shadows, the environment (sky, ambient light, fog, tonemapping) and cameras. The worked example is a lit diorama with an orbit camera that can pick objects with the mouse.

### 12.1 3D space and transforms

Godot’s 3D world uses metres. The **y axis points up**, x points right and z points towards the viewer, so the coordinate system is right-handed. Two conventions about “forward” are worth memorising:

- Cameras, lights and `look_at()` treat **negative z** as forward: `Vector3.FORWARD` is `(0, 0, -1)`.
- Imported character models conventionally face **positive z**, towards a default camera: `Vector3.MODEL_FRONT` is `(0, 0, 1)`.

Every 3D node extends `Node3D`, which has a `position`, a `rotation` (Euler angles in radians, applied in Y, X, Z order by default), a `scale`, and their global equivalents. Underneath, all three are stored as a `Transform3D`: an `origin` (the position) and a `Basis`, a 3 by 3 matrix whose three columns are the node’s local axes. The basis gives you directions relative to the node:

```gdscript
# Fragment: inside a Node3D script
var right := global_basis.x
var up := global_basis.y
var forward := -global_basis.z          # cameras and lights look along -z
look_at(target.global_position, Vector3.UP)
rotate_y(deg_to_rad(90.0))              # turn 90 degrees about the vertical axis
```

For smooth rotation between two orientations, use quaternions (`Quaternion` and its `slerp()`), which avoid the gimbal lock that Euler angles suffer from. *Game Programming Fundamentals* explains transforms, matrices and quaternions in depth.

### 12.2 The 3D editor

Switch to the **3D** screen. Navigation:

| Action | Mouse and keys |
| --- | --- |
| Orbit | Middle mouse drag |
| Pan | Shift + middle mouse drag |
| Zoom | Mouse wheel |
| Fly (freelook) | Hold right mouse button and use W, A, S, D, Q, E |
| Focus on selection | F |
| Select, move, rotate, scale tools | Q, W, E, R |

Hold Ctrl while dragging a gizmo to snap. The **Perspective** menu in the viewport’s corner switches to orthographic top, front and side views. The toolbar’s sun and globe buttons add a **preview sun and environment**, which light the editor viewport until you add your own lights and `WorldEnvironment`; they never appear in the running game.

### 12.3 Meshes and models

A `MeshInstance3D` draws a `Mesh` resource. For blocking out levels and prototypes, Godot provides primitive meshes: `BoxMesh`, `SphereMesh`, `CapsuleMesh`, `CylinderMesh`, `PlaneMesh`, `PrismMesh` and `TorusMesh`.

**CSG** (constructive solid geometry) nodes such as `CSGBox3D` and `CSGCylinder3D` can be combined, subtracted and intersected under a `CSGCombiner3D` to sketch rooms and corridors quickly, and their **Use Collision** option makes them solid. They are slower than ordinary meshes, so use them to prototype, then replace them with modelled art.

For real models, use **glTF 2.0** (`.glb` binary or `.gltf` text), the format Godot supports best. Export from Blender or any modern 3D tool, drop the file into the project, and it imports as a scene you can instance. Godot also imports **FBX** directly (since Godot 4.3) and Blender’s **`.blend`** files if you tell the editor where Blender is installed (**Editor Settings > FileSystem > Import > Blender**).

Double-click an imported model to open **Advanced Import Settings**, where you can generate collision shapes, extract materials, set up animations, and change the root node type. Name suffixes in your 3D tool control import too: a mesh named `wall-col` gets a static collision body automatically.

The Asset Store (built into the editor since Godot 4.7, replacing the Asset Library) and sites such as Kenney and Poly Haven offer free models, textures and environment maps.

### 12.4 Materials

A material decides how a surface responds to light. The everyday choice is `StandardMaterial3D`, a **physically based** material: you describe what the surface is made of, and the renderer works out how it looks under any light.

| Property | Meaning | Typical values |
| --- | --- | --- |
| `albedo_color`, `albedo_texture` | Base colour | The surface’s colour without lighting |
| `metallic` | 0 for non-metals, 1 for bare metal | Almost always exactly 0 or 1 |
| `roughness` | 0 is a mirror finish, 1 is completely matte | Plastic 0.4, rubber 0.9, polished metal 0.2 |
| `normal_enabled`, `normal_texture` | Fakes small surface detail with a normal map | From a texture set |
| `emission_enabled`, `emission`, `emission_energy_multiplier` | Light the surface emits itself (glows with the glow effect) | Screens, lava, neon |
| `transparency` | How alpha is handled: disabled, alpha blend, alpha scissor and others | Glass, foliage |

Assign a material in the Inspector under the mesh’s **Surface Material Override** (per surface) or `material_override` (whole mesh), or on the mesh resource itself. Texture sets from Poly Haven and similar sites come as albedo, normal and “ORM” (occlusion, roughness, metallic packed together) images; `ORMMaterial3D` takes the packed image directly.

As with all resources, materials are shared. Duplicate one before changing it on a single object at runtime.

### 12.5 Lights and shadows

| Node | Light from | Use for |
| --- | --- | --- |
| `DirectionalLight3D` | A direction, as if infinitely far away; position does not matter | The sun or moon |
| `OmniLight3D` | A point, in all directions, within a range | Lamps, torches, explosions |
| `SpotLight3D` | A point, in a cone | Flashlights, stage lights |
| `AreaLight3D` | A rectangle (Godot 4.7 and later) | Windows, light panels, soft studio light |

Each light has `light_color`, `light_energy` and `shadow_enabled`. Shadows are off by default because they cost performance; turn them on for the sun and for the few lights that matter most. A directional light’s shadow quality over distance is controlled by its **Directional Shadow > Mode** and **Max Distance**.

Real-time lights light surfaces directly. Light that bounces between surfaces, called **global illumination**, makes scenes look far more natural. Godot offers several ways to get it:

| Technique | Renderer | Characteristics |
| --- | --- | --- |
| `LightmapGI` | All | Bakes lighting into textures in the editor; best quality and fastest at runtime; static scenery only |
| `VoxelGI` | Forward+ | Real-time bounce light within a box; good for interiors |
| SDFGI (in `Environment`) | Forward+ | Real-time bounce light for large open worlds |
| `ReflectionProbe` | All | Captures surroundings for reflections in a box |

Screen-space effects in the `Environment` add detail cheaply: SSAO darkens creases, SSR adds reflections on shiny floors, and since Godot 4.8 new Forward+ projects also use multi-bounce ambient occlusion by default.

### 12.6 The environment

Add a `WorldEnvironment` node with a new `Environment` resource to control everything that is not a specific light:

- **Background and sky.** Set **Background > Mode** to **Sky** and give the sky a `ProceduralSkyMaterial` (a configurable gradient sky with a sun disc), a `PhysicalSkyMaterial`, or a `PanoramaSkyMaterial` with an HDR image.
- **Ambient light.** Light that comes from everywhere, by default taken from the sky, so shadows are never pitch black.
- **Tonemap.** Converts the renderer’s high-dynamic-range colours to what the screen can show. `Linear` (the default) clips bright values; `Filmic`, `ACES` and `AgX` roll them off more naturally. AgX handles very bright, saturated colours best.
- **Glow.** Makes bright and emissive areas bleed light. Since Godot 4.6, glow is blended before tonemapping.
- **Fog and volumetric fog.** Distance fog adds depth; volumetric fog (Forward+) creates visible light shafts.

The quickest way to a good-looking start is the toolbar’s preview sun and environment menu: click **Add Sun to Scene** and **Add Environment to Scene** to turn the previews into real nodes you can edit.

### 12.7 Cameras

A `Camera3D` shows the world from its position, looking down its negative z axis. Key properties are `fov` (vertical field of view, 75 degrees by default), `near` and `far` (the clipping distances, 0.05 and 4000 metres), `projection` (perspective, orthogonal or frustum) and `current`.

Common camera setups:

- **First person:** the camera is a child of the player’s head node, rotated by mouse motion.
- **Third person:** the camera hangs off a `SpringArm3D`, which shortens automatically when a wall comes between the player and the camera, so the view is never blocked.
- **Orbit or strategy:** the camera is a child of a pivot node that rotates and moves, as in the worked example.

To find what is under the mouse in 3D, turn the 2D mouse position into a ray with `project_ray_origin()` and `project_ray_normal()`, then cast it into the physics world. `unproject_position()` goes the other way, giving the screen position of a 3D point, which is how you place a 2D health bar over a 3D enemy.

### 12.8 Worked example: a diorama with an orbit camera

Create a new project with the **Forward+** renderer and build `res://diorama.tscn`:

```text
Diorama (Node3D)                         diorama.gd
├── WorldEnvironment                     ProceduralSkyMaterial sky, tonemap AgX, SSAO on, glow on
├── Sun (DirectionalLight3D)             rotation (-50, -30, 0) degrees, shadows on
├── Ground (StaticBody3D)
│   ├── MeshInstance3D                   PlaneMesh, size 20 x 20, grey matte material
│   └── CollisionShape3D                 BoxShape3D, size (20, 0.2, 20), position y -0.1
├── Crate (StaticBody3D)                 position (0, 0.5, 0)
│   ├── MeshInstance3D                   BoxMesh 1 x 1 x 1, brown, roughness 0.8
│   └── CollisionShape3D                 BoxShape3D 1 x 1 x 1
├── Ball (StaticBody3D)                  position (2.5, 0.75, 1)
│   ├── MeshInstance3D                   SphereMesh radius 0.75, metallic 1, roughness 0.2
│   └── CollisionShape3D                 SphereShape3D radius 0.75
├── Lamp (OmniLight3D)                   position (-2, 2, 2), warm orange, range 6, shadows on
└── CameraRig (Node3D)                   camera_rig.gd; target: Crate
    └── Camera3D
```

Add a few more shapes with different materials (a glowing emissive cylinder looks good with glow on). Each pickable object needs a physics body and a collision shape, because picking works through the physics engine.

`res://camera_rig.gd`:

```gdscript
extends Node3D
## An orbit camera rig: right-drag to orbit, wheel to zoom, left-click to pick.

signal object_picked(object: Node3D)

@export var target: Node3D
@export var distance: float = 8.0
@export var min_distance: float = 3.0
@export var max_distance: float = 20.0
@export var mouse_sensitivity: float = 0.005
@export_range(-89.0, 0.0) var min_pitch_degrees: float = -80.0
@export_range(-89.0, 0.0) var max_pitch_degrees: float = -10.0
@export var follow_sharpness: float = 8.0

var _yaw: float = 0.0
var _pitch: float = deg_to_rad(-30.0)
var _pick_requested: bool = false
var _pick_position: Vector2

@onready var camera: Camera3D = $Camera3D


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		_yaw -= event.relative.x * mouse_sensitivity
		_pitch -= event.relative.y * mouse_sensitivity
		_pitch = clampf(_pitch, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees))
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				distance = maxf(distance - 1.0, min_distance)
			MOUSE_BUTTON_WHEEL_DOWN:
				distance = minf(distance + 1.0, max_distance)
			MOUSE_BUTTON_LEFT:
				# Ray casts belong in the physics step, so remember the click for now.
				_pick_requested = true
				_pick_position = event.position


func _process(delta: float) -> void:
	if target != null:
		var weight := 1.0 - exp(-follow_sharpness * delta)
		global_position = global_position.lerp(target.global_position, weight)
	rotation = Vector3(_pitch, _yaw, 0.0)
	camera.position = Vector3(0.0, 0.0, distance)


func _physics_process(_delta: float) -> void:
	if _pick_requested:
		_pick_requested = false
		_pick(_pick_position)


func _pick(screen_position: Vector2) -> void:
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * 1000.0
	var query := PhysicsRayQueryParameters3D.create(from, to)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		object_picked.emit(hit["collider"])
```

`res://diorama.gd` reacts to picks by giving the picked object a random colour:

```gdscript
extends Node3D

@onready var camera_rig: Node3D = $CameraRig


func _ready() -> void:
	camera_rig.object_picked.connect(_on_object_picked)


func _on_object_picked(object: Node3D) -> void:
	var mesh := object.get_node_or_null("MeshInstance3D") as MeshInstance3D
	if mesh == null:
		return
	var material := StandardMaterial3D.new()
	material.albedo_color = Color.from_hsv(randf(), 0.7, 0.9)
	mesh.material_override = material
	camera_rig.target = object
```

Run it. Right-drag to orbit, scroll to zoom, and click an object to recolour it and make the camera glide over to it.

How the rig works:

- The rig is a pivot. The camera sits `distance` metres along the pivot’s local positive z axis, and since a camera looks down its own negative z, it always looks back at the pivot.
- Setting the pivot’s `rotation` to `(pitch, yaw, 0)` with the default YXZ order turns it about the vertical axis first (yaw), then tilts it (pitch), which is exactly an orbit. Pitch is clamped so the camera cannot flip over the top or go under the floor.
- `lerp(target, 1.0 - exp(-k * delta))` moves a fraction of the remaining distance each frame. Writing the fraction with `exp()` makes the smoothing identical at any frame rate; a fixed fraction such as `0.1` would make the camera faster on faster computers.
- Clicks are handled in two stages: the input callback stores the request, and the next physics step casts the ray, because the physics space is only safe to query during the physics step.

### Common mistakes

- **Models facing backwards.** Characters face +z by convention while `look_at()` aims -z. Rotate the model 180 degrees inside its scene, or use `look_at(target, Vector3.UP, true)`, whose third argument makes the model’s front face the target.
- **Scaling physics bodies.** As in 2D, resize collision shapes rather than scaling bodies.
- **Everything too dark or washed out.** Add a `WorldEnvironment` with a sky and choose a tonemapper; the preview environment does not exist in the game.
- **Shadows on every light.** Each shadowed light costs performance. Shadow the sun and a few key lights.
- **Huge or tiny imports.** Check your 3D tool’s units; Godot expects 1 unit to be 1 metre.
- **Picking objects that have no collision shape.** The ray only hits physics bodies.
- **Using Forward+ features in a web export.** The web uses the Compatibility renderer, which lacks SDFGI, VoxelGI and volumetric fog.

### Summary

- 3D uses metres with y up; cameras and lights look along -z, while models face +z.
- `Node3D` transforms are an origin plus a basis whose columns are the local axes.
- `MeshInstance3D` draws meshes; prototype with primitives and CSG; import models as glTF (or FBX and `.blend`).
- `StandardMaterial3D` is physically based: albedo, metallic, roughness, normal maps, emission.
- Directional, omni, spot and area lights light the scene; shadows cost performance; lightmaps, VoxelGI and SDFGI add bounced light.
- `WorldEnvironment` sets sky, ambient light, tonemapping, glow and fog.
- `Camera3D` with pivots and `SpringArm3D` builds first-person, third-person and orbit cameras; `project_ray_origin()` and `project_ray_normal()` turn the mouse into a ray.

### Exercises

1. A node’s `global_basis.z` is `(0, 0, 1)`. Which way is it facing in world terms if it is a camera? If it is an imported character?
2. Add a day-night cycle to the diorama: rotate the sun around the x axis through a full circle every 60 seconds, and lower its energy to zero while it is below the horizon.
3. Replace the orbit rig’s mouse wheel zoom with a smooth zoom that tweens `distance` towards the target value over 0.2 seconds.
4. Show the name of the picked object in a `Label` that floats above it on screen, using `unproject_position()`.
5. Build a small room from CSG nodes (a box with a smaller box subtracted, and a doorway cut out), light it with one `OmniLight3D` and a `VoxelGI`, and compare it with and without the `VoxelGI`.
6. Why must every object in the diorama have a collision shape for picking to work, when the meshes are perfectly visible?

## Chapter 13: 3D physics and character control

3D physics in Godot mirrors 2D almost node for node, so this chapter moves quickly through the familiar parts and spends its time on what is new: Jolt, collision shapes for 3D models, camera-relative movement, first- and third-person controllers, navigation meshes and 3D animation. The worked example is a third-person character with a collision-aware camera, chased by an enemy that finds its way around obstacles.

### 13.1 Bodies and shapes in 3D

The body types match Chapter 8: `StaticBody3D`, `AnimatableBody3D`, `CharacterBody3D`, `RigidBody3D` and `Area3D`, plus `VehicleBody3D` for simple wheeled vehicles. Layers and masks work identically; name them in **Project Settings > Layer Names > 3D Physics**.

Shapes come from `CollisionShape3D` children:

| Shape | Use for | Notes |
| --- | --- | --- |
| `BoxShape3D`, `SphereShape3D`, `CapsuleShape3D`, `CylinderShape3D` | Almost everything | Primitive shapes are the fastest and most reliable |
| `ConvexPolygonShape3D` | Moving objects with irregular outlines | A convex hull: no dents or holes |
| `ConcavePolygonShape3D` | Static level geometry made from a mesh | Exact triangle mesh; **static bodies only**, and slower |
| `HeightMapShape3D` | Terrain | A grid of heights |
| `WorldBoundaryShape3D` | An infinite floor plane | Handy for prototypes |

To give a mesh collision quickly, select its `MeshInstance3D` and use the **Mesh** menu in the 3D toolbar: **Create Collision Shape** offers trimesh (concave), single convex or simplified convex options and adds the body and shape for you. For imported models, generate collision in Advanced Import Settings or with the `-col` and `-colonly` name suffixes. Build characters and props from primitive shapes even if their meshes are detailed; nobody notices that a barrel’s collision is a cylinder.

### 13.2 Jolt

Godot 4.4 built the **Jolt** physics engine, previously an add-on, into Godot, and since Godot 4.6 new 3D projects use it by default. Jolt is a fast, stable engine used in commercial games, and it handles stacks of rigid bodies and fast objects better than Godot’s original 3D engine. The setting is **Project Settings > Physics > 3D > Physics Engine**; projects created before 4.6 keep Godot Physics until you change it.

For almost all code there is no difference: you use the same nodes and methods. Jolt does not support some soft-limit properties of 3D joints, and Godot warns if you set them. 2D physics is unaffected; Jolt is 3D only.

### 13.3 Camera-relative movement

In a 2D platformer, right is always right. In a 3D game with a movable camera, “forward” must mean the direction the camera faces, flattened onto the ground. The standard technique transforms the 2D input vector by the camera’s basis:

```gdscript
# Fragment: inside a CharacterBody3D's _physics_process()
var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
var direction := camera_pivot.global_basis * Vector3(input_dir.x, 0.0, input_dir.y)
direction.y = 0.0
direction = direction.normalized() * input_dir.length()
```

`move_forward` gives a negative y on the input vector, which becomes negative z, which the camera’s basis turns into the camera’s forward direction. Zeroing y and renormalising keeps the character on the ground even when the camera looks down; multiplying by the input’s length keeps analogue stick sensitivity.

To turn the character’s model towards its movement, compute a target angle and rotate towards it with `lerp_angle()`, which takes the short way round:

```gdscript
# Fragment
var target_yaw := atan2(direction.x, direction.z)  # for a model facing +z
model.rotation.y = lerp_angle(model.rotation.y, target_yaw, 1.0 - exp(-turn_speed * delta))
```

Rotate the visual model, not the body, so the camera (also a child of the body) does not spin with it.

### 13.4 First-person and third-person cameras

**First person.** Capture the mouse, turn the whole body left and right with horizontal mouse motion, and tilt a head node (holding the camera) up and down with vertical motion:

```gdscript
extends CharacterBody3D

@export var mouse_sensitivity: float = 0.003

@onready var head: Node3D = $Head


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		rotate_y(-event.relative.x * mouse_sensitivity)
		head.rotate_x(-event.relative.y * mouse_sensitivity)
		head.rotation.x = clampf(head.rotation.x, deg_to_rad(-89.0), deg_to_rad(89.0))
```

Here the body itself turns, so movement can use the body’s own basis instead of the camera’s.

**Third person.** Put a `SpringArm3D` between a pivot and the camera. The spring arm casts a shape from its origin along its +z axis to `spring_length` and moves its children to the first hit, so walls never come between the camera and the player. Give the spring arm a collision mask that includes walls but not the player, or it will collide with the player’s own capsule.

### 13.5 Rigid bodies, ray casts and shape casts

`RigidBody3D` works like its 2D counterpart: `apply_central_impulse()`, `apply_force()`, `apply_torque_impulse()`, `mass`, `physics_material_override` for friction and bounce, and Contact Monitor for collision signals. For ragdolls, Godot animates skeleton bones with physics through `PhysicalBoneSimulator3D` and `PhysicalBone3D` nodes.

The 3D query tools also mirror 2D: the `RayCast3D` node, `PhysicsRayQueryParameters3D` with `get_world_3d().direct_space_state.intersect_ray()`, and `ShapeCast3D`, which sweeps a whole shape instead of a thin ray, which is better for checking whether a character fits through a gap or for a thick laser.

### 13.6 Navigation

Enemies that chase the player need to find a way around walls. Godot’s navigation system does this in two parts:

1. A **`NavigationRegion3D`** holds a **`NavigationMesh`** describing where agents can walk. Add one as the parent of your level geometry, give it a new navigation mesh, set the agent radius and height in the mesh’s properties, and click **Bake NavigationMesh**. A blue overlay shows the walkable area. Call `bake_navigation_mesh()` at runtime if the level changes.
2. A **`NavigationAgent3D`** child on each enemy plans paths across that mesh. Set its `target_position`, then each physics step ask it for `get_next_path_position()` and move towards that point until `is_navigation_finished()`.

Set `debug_enabled` on the agent to draw its path while the game runs. Agents can also avoid each other (`avoidance_enabled`, with the `velocity_computed` signal), which keeps crowds from piling into one another. Path planning costs time, so update `target_position` a few times a second rather than every frame. The 2D equivalents are `NavigationRegion2D` and `NavigationAgent2D`.

Navigation answers “how do I get there”. Deciding what to do (chase, flee, patrol, search) is game AI, which the *Game AI* book in this library covers in depth, including behaviour trees, steering and utility systems.

### 13.7 3D animation

Animated characters usually arrive in a glTF file with their animations. When imported, they become animations in an `AnimationPlayer` inside the model’s scene. Open Advanced Import Settings to set which animations loop.

Playing them directly works for simple cases: `$Model/AnimationPlayer.play("run")`, with a cross-fade time as the second argument: `play("run", 0.2)`. For a character that walks, runs, jumps and falls, an **`AnimationTree`** with an **`AnimationNodeStateMachine`** or a **`BlendSpace1D`** (blending idle, walk and run by speed) gives smoother results:

```gdscript
# Fragment: driving a BlendSpace1D parameter named "locomotion" from speed
var horizontal_speed := Vector2(velocity.x, velocity.z).length()
$AnimationTree.set("parameters/locomotion/blend_position", horizontal_speed / move_speed)
```

The parameter path matches the names you give nodes in the AnimationTree editor.

### 13.8 Worked example: a third-person character and a chaser

Create a new Forward+ project, add the input actions `move_left`, `move_right`, `move_forward`, `move_back` (WASD, arrows, left stick) and `jump` (Space, bottom face button), and name 3D physics layers 1 `world`, 2 `player`, 3 `enemies`.

**The arena.** Build `res://arena.tscn`:

```text
Arena (Node3D)
├── WorldEnvironment and DirectionalLight3D (shadows on)
├── NavigationRegion3D                   new NavigationMesh; agent radius 0.5
│   ├── Floor (StaticBody3D)             30 x 30 box mesh and shape, layer 1
│   └── Walls (Node3D)                   several StaticBody3D boxes on layer 1
├── Player                               player.tscn instance, position (0, 0, 8)
└── Chaser                               chaser.tscn instance, position (0, 0, -10); target: Player
```

Put the floor and walls under the navigation region, then select the region and click **Bake NavigationMesh**.

**The player.** Build `res://player.tscn`:

```text
Player (CharacterBody3D)               player.gd; layer 2, mask 1
├── CollisionShape3D                   CapsuleShape3D radius 0.4, height 1.8, position y 0.9
├── Model (Node3D)
│   ├── Body (MeshInstance3D)          CapsuleMesh radius 0.4, height 1.8, position y 0.9
│   └── Nose (MeshInstance3D)          small BoxMesh at (0, 1.4, 0.4), to show which way it faces
└── CameraPivot (Node3D)               position y 1.5
    └── SpringArm3D                    spring length 5, collision mask 1, rotation x -20 degrees
        └── Camera3D
```

`res://player.gd`:

```gdscript
class_name Player3D
extends CharacterBody3D

@export var move_speed: float = 6.0
@export var acceleration: float = 30.0
@export var jump_velocity: float = 5.5
@export var turn_speed: float = 12.0
@export var mouse_sensitivity: float = 0.003

@onready var camera_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var model: Node3D = $Model


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		camera_pivot.rotate_y(-event.relative.x * mouse_sensitivity)
		spring_arm.rotate_x(-event.relative.y * mouse_sensitivity)
		spring_arm.rotation.x = clampf(spring_arm.rotation.x, deg_to_rad(-70.0), deg_to_rad(20.0))
	elif event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = jump_velocity

	# Turn the 2D input into a world direction relative to where the camera faces.
	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := camera_pivot.global_basis * Vector3(input_dir.x, 0.0, input_dir.y)
	direction.y = 0.0
	direction = direction.normalized() * input_dir.length()

	var horizontal := Vector3(velocity.x, 0.0, velocity.z)
	horizontal = horizontal.move_toward(direction * move_speed, acceleration * delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	move_and_slide()

	if direction.length() > 0.1:
		# The model faces +z, so this angle turns it towards the movement direction.
		var target_yaw := atan2(direction.x, direction.z)
		model.rotation.y = lerp_angle(model.rotation.y, target_yaw, 1.0 - exp(-turn_speed * delta))
```

The mouse is captured for camera control; Escape (`ui_cancel`) releases it and a click recaptures it, which players expect. Horizontal velocity is accelerated towards the target while vertical velocity is left to gravity and jumping, so the two never interfere.

**The chaser.** Build `res://chaser.tscn`: a `CharacterBody3D` on layer 3 with mask 1, a capsule `CollisionShape3D`, a red capsule mesh, and a `NavigationAgent3D` child with `path_desired_distance` 0.5 and `target_desired_distance` 1.2.

```gdscript
class_name Chaser
extends CharacterBody3D

@export var speed: float = 3.5
@export var repath_interval: float = 0.25
@export var target: Node3D

var _repath_timer: float = 0.0
var _ready_to_move: bool = false

@onready var agent: NavigationAgent3D = $NavigationAgent3D


func _ready() -> void:
	# The navigation map is synchronised on the first physics frame; wait for it.
	await get_tree().physics_frame
	_ready_to_move = true


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	if not _ready_to_move or target == null:
		move_and_slide()
		return

	_repath_timer -= delta
	if _repath_timer <= 0.0:
		_repath_timer = repath_interval
		agent.target_position = target.global_position

	if agent.is_navigation_finished():
		velocity.x = 0.0
		velocity.z = 0.0
	else:
		var next_point := agent.get_next_path_position()
		var direction := global_position.direction_to(next_point)
		direction.y = 0.0
		direction = direction.normalized()
		velocity.x = direction.x * speed
		velocity.z = direction.z * speed
		if direction.length() > 0.1:
			rotation.y = atan2(direction.x, direction.z)
	move_and_slide()
```

Run the arena. The camera follows the player and slides in when it would hit a wall; the chaser walks around walls towards the player and stops just short of them.

Points to notice:

- The chaser waits one physics frame before asking for paths, because the navigation map is only ready after its first synchronisation; asking earlier gives an empty path.
- Paths are recomputed four times a second, not every frame. The player rarely moves far in a quarter of a second, and planning is the expensive part.
- `target_desired_distance` decides how close counts as arrived, so the chaser stops at arm’s length instead of pushing into the player.
- Because the player and the chaser are on different layers and neither has the other’s layer in its mask, they pass through each other. Chapter 15 adds an `Area3D` so contact hurts the player.

### Common mistakes

- **Concave (trimesh) shapes on moving bodies.** They only work on static bodies; use convex or primitive shapes for anything that moves.
- **Forgetting to bake the navigation mesh** after changing the level, or putting geometry outside the navigation region. Agents then walk through walls or stand still.
- **Asking the navigation agent for a path in `_ready()`.** Wait a physics frame.
- **Moving relative to the world instead of the camera.** Transform input by the camera pivot’s basis.
- **Rotating the body instead of the model in third person.** The camera turns with it.
- **A spring arm that collides with the player.** Leave the player’s layer out of its mask.
- **Expecting Jolt in an old project.** Projects created before Godot 4.6 still use Godot Physics until you switch.

### Summary

- 3D bodies, areas, layers and queries mirror 2D; prefer primitive shapes, convex hulls for moving irregular objects, and trimesh shapes only for static geometry.
- New 3D projects use Jolt since Godot 4.6.
- Camera-relative movement transforms input by the camera’s basis, flattened to the ground; rotate the model with `lerp_angle()`.
- First-person cameras turn the body and tilt a head; third-person cameras use a pivot and a `SpringArm3D`.
- `NavigationRegion3D` bakes walkable areas; `NavigationAgent3D` plans paths across them.
- Imported animations play through `AnimationPlayer`; `AnimationTree` blends them by speed or state.

### Exercises

1. Turn the third-person player into a first-person one: remove the spring arm, put the camera at eye height in a head node, and make the body turn with the mouse.
2. Add sprinting (hold Shift) that raises `move_speed` to 10 and widens the camera’s `fov` from 75 to 85 with a tween while sprinting.
3. Add a `RigidBody3D` ball that the player can kick: when the player’s slide collisions include the ball, apply an impulse in the player’s movement direction.
4. Give the chaser line of sight: it only starts chasing once a ray from its head to the player’s head hits nothing but the player, and gives up 5 seconds after losing sight.
5. Add three more chasers and enable avoidance on their agents so they spread out around the player instead of stacking. Which signal and method do you need to use, and why?
6. Explain why the player’s model, not the `CharacterBody3D`, is rotated to face the movement direction in this chapter, and what would go wrong otherwise.

## Chapter 14: Shaders, performance and debugging

This chapter covers three skills that separate a working prototype from a solid game. **Shaders** give you effects no ordinary property can: hit flashes, dissolves, waving grass. **Debugging** tools find out why something is wrong. **Profiling** finds out why something is slow, and the optimisation section lists the fixes that most often help. The chapter ends with a reusable hit-flash shader and a performance overlay.

### 14.1 What a shader is

A **shader** is a small program that runs on the graphics card, once for every vertex (a **vertex shader**) or every pixel (a **fragment shader**) of whatever is being drawn, thousands or millions of times per frame in parallel. Godot’s **shading language** looks like a simplified GLSL, and Godot fills in the boilerplate for you.

Each shader starts by declaring its type:

| `shader_type` | Used on | Typical effects |
| --- | --- | --- |
| `canvas_item` | 2D nodes and UI | Flashes, outlines, dissolves, palette swaps, screen effects |
| `spatial` | 3D meshes | Custom materials, water, dissolves, stylised lighting |
| `particles` | GPU particle systems | Custom particle motion |
| `sky` | Sky materials | Custom skies |
| `fog` | Fog volumes | Custom volumetric fog |

To use one, give a node a `ShaderMaterial` (in the `material` property for 2D, or a surface material for 3D), and give the material a new `Shader`. The shader editor opens at the bottom of the screen; since Godot 4.7 it previews the result as you type. Godot also has **visual shaders**, built by connecting nodes in a graph, which some artists prefer; they compile to the same thing.

Shader listings in this chapter are written in Godot’s shading language and were checked against its reference documentation; they are marked `glsl` for syntax highlighting only.

### 14.2 A 2D fragment shader: hit flash

A hit flash briefly turns a sprite white when it takes damage. Create `res://shaders/hit_flash.gdshader`:

```glsl
shader_type canvas_item;

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	// COLOR arrives holding the texture colour multiplied by the node's modulate.
	COLOR.rgb = mix(COLOR.rgb, flash_color.rgb, flash_amount);
}
```

Line by line:

- `uniform` declares a parameter that GDScript and the Inspector can set. `source_color` tells Godot the value is a colour (so the Inspector shows a colour picker and the colour is handled in the right colour space); `hint_range` gives a slider.
- `fragment()` runs for every pixel of the sprite. `COLOR` is that pixel’s colour, read and written in place.
- `mix(a, b, t)` blends from `a` to `b` by `t`. With `flash_amount` 0 the sprite is unchanged; with 1 it is pure white. Alpha is untouched, so the sprite’s shape is kept.

Drive it from GDScript with a tween on the material’s shader parameter:

```gdscript
extends Sprite2D
## Flashes white when hit. Needs a ShaderMaterial using hit_flash.gdshader.


func _ready() -> void:
	# Each sprite needs its own copy of the material, or every sprite flashes together.
	material = material.duplicate()


func flash() -> void:
	var tween := create_tween()
	tween.tween_property(material, "shader_parameter/flash_amount", 0.0, 0.25).from(1.0)
```

Shader parameters are reached as properties named `shader_parameter/<name>`, so tweens and `AnimationPlayer` tracks can animate them. `material.set_shader_parameter("flash_amount", 1.0)` sets one directly. `from(1.0)` starts the tween at 1 regardless of the current value. The `duplicate()` in `_ready()` is the resource-sharing lesson from Chapter 10 in action; ticking **Local to Scene** on the material does the same without code.

### 14.3 A vertex shader: swaying grass

Vertex shaders move geometry. This one sways a grass or plant sprite in the wind, moving its top and keeping its base still:

```glsl
shader_type canvas_item;

uniform float strength = 4.0;
uniform float speed = 2.0;

void vertex() {
	// UV.y is 0 at the top of the texture and 1 at the bottom.
	float sway = sin(TIME * speed + VERTEX.x * 0.05) * strength;
	VERTEX.x += sway * (1.0 - UV.y);
}
```

`VERTEX` is the vertex position in the node’s local space, `TIME` is seconds since the engine started, and multiplying by `1.0 - UV.y` applies full sway at the top edge and none at the bottom. Including `VERTEX.x` in the sine’s argument gives neighbouring plants slightly different timing.

### 14.4 A 3D shader: dissolve

A dissolve makes an object burn away, for enemy deaths or teleports. It needs a noise texture: in the shader parameter, create a `NoiseTexture2D` with a `FastNoiseLite` noise.

```glsl
shader_type spatial;

uniform vec4 base_color : source_color = vec4(0.8, 0.8, 0.8, 1.0);
uniform sampler2D noise_texture;
uniform float dissolve_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 edge_color : source_color = vec4(1.0, 0.5, 0.1, 1.0);
uniform float edge_width : hint_range(0.0, 0.2) = 0.05;

void fragment() {
	float noise = texture(noise_texture, UV).r;
	if (noise < dissolve_amount) {
		discard;
	}
	ALBEDO = base_color.rgb;
	float edge = 1.0 - smoothstep(0.0, edge_width, noise - dissolve_amount);
	EMISSION = edge_color.rgb * edge * 3.0;
}
```

`discard` throws a pixel away entirely, so pixels whose noise value is below `dissolve_amount` vanish; as the amount rises from 0 to 1, holes spread across the surface in the pattern of the noise. Pixels just above the threshold get a glowing emissive edge, which looks especially good with glow enabled in the environment. Tween `shader_parameter/dissolve_amount` from 0 to 1 over a second, then free the object.

### 14.5 Particles

Particle systems spray many small sprites or meshes for sparks, smoke, dust and magic. `GPUParticles2D` and `GPUParticles3D` simulate on the graphics card and take a `ParticleProcessMaterial` that controls direction, spread, velocity, gravity, scale and colour over the particle’s lifetime. The key node properties are `amount`, `lifetime`, `one_shot` (emit once, for bursts such as explosions), `explosiveness` (1 emits everything at once) and `emitting`. `CPUParticles2D` and `CPUParticles3D` do the same on the processor, for very old devices; any GPU particle node can be converted with the toolbar’s **Convert to CPUParticles** option.

A landing dust puff for the Chapter 8 player is a one-shot `GPUParticles2D` at the player’s feet, restarted from the `landed` signal: `$DustParticles.restart()`.

### 14.6 Debugging

When something goes wrong, the **Debugger** panel at the bottom of the editor is where you start.

**Read the error.** The **Errors** tab lists every error and warning with the script and line, and a stack trace showing which functions led there. The message usually names the problem exactly: “Invalid access to property or key ‘text’ on a base object of type ‘Nil’” means the variable you used was `null`, typically a node path that did not match.

**Print and log.** `print()` writes to the Output panel; `print_debug()` adds the script and line; `push_warning()` and `push_error()` appear in the Errors tab with a stack trace. `assert(condition, "message")` stops the game in debug builds if the condition is false, and does nothing in release builds, which makes it ideal for catching impossible states early.

**Breakpoints.** Click left of a line number in the script editor to set a breakpoint (a red dot), or write the `breakpoint` keyword in the code. When execution reaches it, the game pauses and the Debugger’s **Stack Trace** tab shows the call stack and every local and member variable, which you can inspect. Step through with **Step Into**, **Step Over**, **Continue** and, since Godot 4.6, **Step Out**.

**Inspect the running game.** While the game runs, the Scene dock shows a **Remote** tab with the live scene tree. Select any node to see and edit its current properties in the Inspector. With the embedded game view, you can also pause the game and click objects in it.

**Visual debugging.** The **Debug** menu toggles **Visible Collision Shapes**, **Visible Paths** and **Visible Navigation** for the next run. Most physics and navigation bugs become obvious once you can see the shapes.

**Release builds.** Errors in exported games print to the console and to a log file in `user://logs/`. Since Godot 4.5, turning on **Project Settings > Debug > Settings > GDScript > Always Track Call Stacks** keeps script backtraces even in release builds, so a player’s log can tell you where an error happened.

A systematic approach beats guessing: reproduce the bug reliably, form one hypothesis, test it with a print or a breakpoint, and only then change code. *Clean Code and Software Design* and *Git, the Command Line and Developer Tools* in this library cover debugging technique in general.

### 14.7 Profiling

Never optimise by guessing. Measure, find the biggest cost, fix it, measure again. Godot’s tools are in the Debugger panel:

- **Profiler:** press **Start**, play for a while, press **Stop**. It shows how much time each frame spent in each script function and engine system. Sort by **Self** time to find the functions that are expensive in themselves.
- **Visual Profiler:** a frame-by-frame breakdown of CPU and GPU time by rendering stage, for finding rendering bottlenecks.
- **Monitors:** live graphs of frames per second, frame time, physics time, object and node counts, memory, draw calls and more.
- **Network Profiler**, for multiplayer games.

The frame budget is the number to keep in mind: at 60 frames per second you have 16.7 milliseconds per frame for everything; at 120, 8.3. Godot 4.8 shows frame time panels in the 2D editor as well as the 3D one.

Your own measurements can join the monitors with `Performance.add_custom_monitor()`, and `Performance.get_monitor()` reads any monitor from code, as the worked example shows. Always profile an exported release build before concluding anything: debug builds and the editor add overhead.

### 14.8 Common optimisations

Once the profiler points at a cost, these are the fixes that most often apply:

| Cost | Fixes |
| --- | --- |
| Script time | Do work on events, not every frame; cache node references in `@onready` variables; type your code; disable processing (`set_process(false)`) on idle nodes; spread heavy work over frames or move it to a thread with `WorkerThreadPool` |
| Creating and freeing many objects | Reuse them from a pool (below) instead of instancing and freeing bullets every shot |
| Draw calls | Share materials and textures so Godot can batch 2D drawing; use `MultiMeshInstance3D` for thousands of identical meshes; let automatic mesh LOD simplify distant models |
| Lighting and shadows | Fewer shadowed lights; shorter shadow distances; bake static lighting with `LightmapGI` |
| Overdraw (many transparent layers) | Fewer overlapping transparent sprites and particles |
| Physics | Primitive shapes; fewer bodies; tight layers and masks; let bodies sleep |
| Off-screen work | `VisibleOnScreenEnabler2D` and `VisibleOnScreenEnabler3D` switch nodes off while not visible; occlusion culling hides objects behind walls in 3D |
| Texture memory | Compressed texture import (VRAM compression) for 3D; texture streaming (Godot 4.8) to load only the mip levels needed |

An object pool keeps a set of instances and recycles them:

```gdscript
class_name BulletPool
extends Node

@export var bullet_scene: PackedScene
@export var size: int = 64

var _free: Array[Node2D] = []


func _ready() -> void:
	for i in size:
		var bullet := bullet_scene.instantiate() as Node2D
		_deactivate(bullet)
		add_child(bullet)


func take() -> Node2D:
	if _free.is_empty():
		return null  # Pool exhausted; the caller skips this shot.
	var bullet: Node2D = _free.pop_back()
	bullet.visible = true
	bullet.process_mode = Node.PROCESS_MODE_INHERIT
	return bullet


func give_back(bullet: Node2D) -> void:
	_deactivate(bullet)


func _deactivate(bullet: Node2D) -> void:
	bullet.visible = false
	bullet.process_mode = Node.PROCESS_MODE_DISABLED
	_free.append(bullet)
```

A disabled node gets no process callbacks. A bullet calls `give_back()` on the pool instead of `queue_free()` when it hits something or leaves the screen. Pooling matters most for objects created many times per second; for a handful of enemies per level, instancing and freeing is fine. If bullets have physics bodies, also disable their collision shapes while pooled.

### 14.9 Worked example: a debug overlay

This overlay shows live performance numbers over any scene and can be toggled with a key. Add an input action `toggle_debug` bound to F3. Make a scene with a `CanvasLayer` root and a `Label` child positioned at the top left (give the label a dark outline in its theme overrides so it is readable on any background), save it as `res://debug/debug_overlay.tscn`, and register the scene (not just the script) as an autoload named `DebugOverlay` so it exists in every scene.

```gdscript
extends CanvasLayer

@onready var label: Label = $Label


func _ready() -> void:
	layer = 100
	visible = false
	Performance.add_custom_monitor(&"game/enemies", _count_enemies)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_debug"):
		visible = not visible


func _process(_delta: float) -> void:
	if not visible:
		return
	label.text = "FPS: %d\nProcess: %.2f ms\nPhysics: %.2f ms\nObjects: %d\nDraw calls: %d\nEnemies: %d" % [
		Engine.get_frames_per_second(),
		Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.OBJECT_COUNT),
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		_count_enemies(),
	]


func _count_enemies() -> int:
	return get_tree().get_node_count_in_group("enemies")
```

Press F3 in any scene to see the numbers; the custom `game/enemies` monitor also appears in the Debugger’s **Monitors** tab, graphed over time alongside the built-in ones. `TIME_PROCESS` and `TIME_PHYSICS_PROCESS` are in seconds, hence the multiplication by 1000. Layer 100 keeps the overlay above all game UI, and the early return means it costs almost nothing while hidden.

To use the hit flash from Section 14.2 in Sky Hopper, give the player’s sprite the shader material and call `flash()` from `take_damage()`; give slimes the dissolve-style squash or a flash before they are freed.

### Common mistakes

- **Shared shader materials.** Changing a parameter on one object changes all of them. Duplicate the material or use Local to Scene.
- **Writing `ALBEDO` in a `canvas_item` shader** or `COLOR` in a `spatial` shader. Each shader type has its own built-in variables; check the reference for the type you are writing.
- **Optimising without profiling.** Most guesses about what is slow are wrong. Measure first.
- **Profiling in the editor only.** Export a release build and measure there before deciding.
- **Leaving prints in hot code.** `print()` every frame is slow and floods the Output panel.
- **Ignoring warnings.** Many runtime bugs were announced earlier by a warning in the editor or the Errors tab.

### Summary

- Shaders run on the GPU per vertex or per pixel; Godot’s shading language uses `shader_type`, `uniform` parameters and functions such as `vertex()` and `fragment()`.
- `canvas_item` shaders write `COLOR` and `VERTEX`; `spatial` shaders write `ALBEDO`, `EMISSION` and friends; `discard` drops pixels.
- Animate shader parameters through `shader_parameter/<name>` with tweens or `AnimationPlayer`.
- GPU particles create sparks, smoke and dust; one-shot particles make bursts.
- Debug with the Errors tab, prints, `assert()`, breakpoints, the remote scene tree and visible collision shapes.
- Profile with the Profiler, Visual Profiler and Monitors; optimise only what measurement shows is expensive; pools, batching, culling and fewer shadows are common wins.

### Exercises

1. Write a `canvas_item` shader that draws a sprite in greyscale, with a `uniform float amount` that blends between full colour and full grey. (Hint: a common greyscale weight is `dot(COLOR.rgb, vec3(0.299, 0.587, 0.114))`.)
2. Add a `uniform float speed` to the grass shader so each instance can sway at its own rate, and explain why changing it on one plant changes them all unless you duplicate the material.
3. Use the dissolve shader on the chaser from Chapter 13: when it is defeated, tween `dissolve_amount` from 0 to 1 over 0.8 seconds, then free it.
4. Add a one-shot `GPUParticles2D` dust burst to Sky Hopper’s player, triggered by the `landed` signal.
5. Run Sky Hopper with the profiler and identify the three most expensive script functions. Is any of them worth optimising? Justify your answer with the frame budget.
6. A bug report says “the game sometimes crashes when a coin is collected at the same moment as the player dies”. Describe step by step how you would investigate it with Godot’s debugging tools.

## Chapter 15: Project: a small complete 3D game

This chapter builds **Orb Rush**, a short 3D arena game. The player runs around an arena collecting glowing orbs while chasers spawn at an increasing rate and hunt them down with pathfinding. Three hits end the run; the game shows the score and remembers the best one. It reuses the third-person player and the chaser from Chapter 13 and adds health, pickups, a spawner, a HUD, a game-over screen, a high score and some 3D polish.

### 15.1 The plan

| Element | Decision |
| --- | --- |
| Core loop | Grab the orb, a new one appears elsewhere; survive as chasers multiply |
| Player | Chapter 13 controller, plus 3 health, knockback and 1.5 seconds of invincibility after a hit |
| Enemies | Chapter 13 chasers that hurt on contact; one spawns every 8 seconds at first, down to every 2.5 seconds |
| Spawning | Orbs and chasers appear at random walkable points at least 10 metres from the player |
| Flow | Play until health reaches 0, then a game-over panel with Restart |
| Persistence | High score in `user://orb_rush.cfg` |
| Scope limits | One arena, one enemy type, no menus beyond the game-over panel |

The difficulty curve comes from one line: the spawn interval shrinks as time passes, so every run ends, and players improve by learning to route between orbs and chasers.

### 15.2 Project setup

Use the project from Section 13.8 (Forward+ renderer, input actions, physics layers 1 `world`, 2 `player`, 3 `enemies`). The finished scene tree is:

```text
OrbRush (Node3D)                      orb_rush.gd
├── WorldEnvironment                  procedural sky, AgX tonemap, glow on, SSAO on
├── Sun (DirectionalLight3D)          shadows on
├── NavigationRegion3D                baked navigation mesh
│   ├── Floor (StaticBody3D)          40 x 40 metres
│   └── Walls (Node3D)                outer walls plus pillars and low walls to route around
├── Player                            player.tscn instance
├── Chasers (Node3D)                  spawned chasers go here
├── SpawnTimer (Timer)                one shot
└── HUD                               hud.tscn instance
```

Design the arena for decisions: a few pillars and low walls give the player paths to break line of sight and make chasers take long ways round. Leave open spaces too, or the player gets trapped.

Bake the navigation mesh after placing the walls. Give the walls bright, simple materials, and the floor a subtle grid texture, so the player can judge distances.

### 15.3 The player: health and invincibility

Open `player.gd` from Section 13.8. Replace its `_ready()` and add these members and functions:

```gdscript
# Fragment: additions to player.gd from Chapter 13
signal health_changed(current: int, maximum: int)
signal died

@export var max_health: int = 3
@export var invincibility_time: float = 1.5

var health: int
var _invincible: bool = false


func _ready() -> void:
	health = max_health
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func take_damage(amount: int, from_position: Vector3) -> void:
	if _invincible or health == 0:
		return
	health = maxi(health - amount, 0)
	health_changed.emit(health, max_health)
	if health == 0:
		set_physics_process(false)
		set_process_unhandled_input(false)
		died.emit()
		return
	var push := global_position - from_position
	push.y = 0.0
	velocity += push.normalized() * 8.0 + Vector3.UP * 4.0
	_start_invincibility()


func _start_invincibility() -> void:
	_invincible = true
	var tween := create_tween().set_loops(12)
	tween.tween_callback(func() -> void: model.visible = not model.visible) \
		.set_delay(invincibility_time / 12.0)
	await get_tree().create_timer(invincibility_time, false).timeout
	model.visible = true
	_invincible = false
```

This follows the same pattern as Sky Hopper’s player, adapted to 3D. The knockback pushes the player horizontally away from the chaser and slightly up. The blink toggles the model’s visibility twelve times, each after an eighth of a second (1.5 / 12), and since twelve toggles is an even number the model ends visible; the final `model.visible = true` is a safety net. Death switches off both movement and camera input, so the game-over screen can take the mouse.

### 15.4 The chaser: contact damage

Open `chaser.tscn` and add an `Area3D` child named `HitArea` with **monitorable** off, layer none and mask 2 (player), and a `CollisionShape3D` slightly larger than the chaser’s body capsule. Add to `chaser.gd`:

```gdscript
# Fragment: additions to chaser.gd from Chapter 13
@onready var hit_area: Area3D = $HitArea


func _hurt_touching_player() -> void:
	for body in hit_area.get_overlapping_bodies():
		if body is Player3D:
			body.take_damage(1, global_position)
```

Call `_hurt_touching_player()` as the last line of the chaser’s `_physics_process()`, after `move_and_slide()`.

Checking overlaps every physics step, rather than relying on the one-off `body_entered` signal, means a player who stays in contact is hurt again as soon as their invincibility ends, which is the behaviour Sky Hopper’s spikes lacked. The player’s invincibility does the rate limiting.

### 15.5 The orb

Build `res://orb.tscn`:

```text
Orb (Area3D)                       orb.gd; layer none, mask 2
├── CollisionShape3D               SphereShape3D radius 0.6
├── MeshInstance3D                 SphereMesh radius 0.35; emissive material (cyan, energy 3)
└── OmniLight3D                    cyan, range 3, no shadows
```

The emissive material plus glow in the environment makes the orb visible from across the arena; the small light tints nearby surfaces so it reads as a light source.

```gdscript
class_name Orb
extends Area3D

signal collected

@export var spin_speed: float = 2.0
@export var bob_height: float = 0.25
@export var bob_speed: float = 3.0

var _time: float = 0.0
var _base_y: float = 0.0

@onready var mesh: MeshInstance3D = $MeshInstance3D


func _ready() -> void:
	_base_y = mesh.position.y
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	_time += delta
	mesh.rotate_y(spin_speed * delta)
	mesh.position.y = _base_y + sin(_time * bob_speed) * bob_height


func _on_body_entered(body: Node3D) -> void:
	if not body is Player3D:
		return
	set_deferred("monitoring", false)
	collected.emit()
	var tween := create_tween()
	tween.tween_property(mesh, "scale", Vector3.ZERO, 0.15)
	tween.tween_callback(queue_free)
```

Only the mesh bobs and spins, not the area, so the pickup zone stays put.

### 15.6 The HUD and game-over panel

Build `res://hud.tscn`: a `CanvasLayer` root with an `HBoxContainer` across the top holding `%HealthLabel`, `%ScoreLabel` (horizontal size flag **Expand**, centred text) and `%TimeLabel`, plus a centred `%GameOverPanel` (`PanelContainer`) holding a `VBoxContainer` with `%GameOverLabel` and `%RestartButton` (“Play again”).

```gdscript
class_name OrbHUD
extends CanvasLayer

signal restart_pressed

@onready var score_label: Label = %ScoreLabel
@onready var health_label: Label = %HealthLabel
@onready var time_label: Label = %TimeLabel
@onready var game_over_panel: PanelContainer = %GameOverPanel
@onready var game_over_label: Label = %GameOverLabel
@onready var restart_button: Button = %RestartButton


func _ready() -> void:
	game_over_panel.hide()
	restart_button.pressed.connect(restart_pressed.emit)


func set_score(score: int, best: int) -> void:
	score_label.text = "Orbs: %d    Best: %d" % [score, best]


func set_health(current: int, maximum: int) -> void:
	health_label.text = "Health: %d / %d" % [current, maximum]


func set_time(seconds: float) -> void:
	time_label.text = "%.1f s" % seconds


func show_game_over(score: int, best: int, seconds: float) -> void:
	var message := "Caught after %.1f seconds\nOrbs: %d\n" % [seconds, score]
	if score >= best and score > 0:
		message += "New best!"
	else:
		message += "Best: %d" % best
	game_over_label.text = message
	game_over_panel.show()
	restart_button.grab_focus()
```

Set the HUD’s top container to mouse filter **Ignore**, so it never blocks clicks meant to recapture the mouse.

### 15.7 The game script

Attach `res://orb_rush.gd` to the root. It spawns orbs and chasers, keeps score and time, and handles game over:

```gdscript
extends Node3D

const CHASER_SCENE: PackedScene = preload("res://chaser.tscn")
const ORB_SCENE: PackedScene = preload("res://orb.tscn")
const SAVE_PATH: String = "user://orb_rush.cfg"

@export var first_spawn_delay: float = 3.0
@export var spawn_interval: float = 8.0
@export var min_spawn_interval: float = 2.5
@export var min_spawn_distance: float = 10.0

var score: int = 0
var high_score: int = 0
var elapsed: float = 0.0
var _game_over: bool = false

@onready var player: Player3D = $Player
@onready var chasers: Node3D = $Chasers
@onready var spawn_timer: Timer = $SpawnTimer
@onready var hud: OrbHUD = $HUD


func _ready() -> void:
	high_score = _load_high_score()
	player.health_changed.connect(hud.set_health)
	player.died.connect(_on_player_died)
	hud.restart_pressed.connect(_on_restart_pressed)
	hud.set_health(player.health, player.max_health)
	hud.set_score(score, high_score)
	spawn_timer.timeout.connect(_spawn_chaser)
	# Random points need the navigation map, which is ready after the first physics frame.
	await get_tree().physics_frame
	_spawn_orb()
	spawn_timer.start(first_spawn_delay)


func _process(delta: float) -> void:
	if not _game_over:
		elapsed += delta
		hud.set_time(elapsed)


func _random_point_away_from_player() -> Vector3:
	var map := get_world_3d().navigation_map
	var point := NavigationServer3D.map_get_random_point(map, 1, true)
	for attempt in 10:
		if point.distance_to(player.global_position) >= min_spawn_distance:
			break
		point = NavigationServer3D.map_get_random_point(map, 1, true)
	return point


func _spawn_orb() -> void:
	var orb := ORB_SCENE.instantiate() as Orb
	orb.collected.connect(_on_orb_collected)
	add_child(orb)
	orb.global_position = _random_point_away_from_player() + Vector3.UP


func _spawn_chaser() -> void:
	var chaser := CHASER_SCENE.instantiate() as Chaser
	chaser.target = player
	chasers.add_child(chaser)
	chaser.global_position = _random_point_away_from_player()
	# Chasers arrive faster the longer the player survives.
	spawn_timer.start(maxf(spawn_interval - elapsed / 20.0, min_spawn_interval))


func _on_orb_collected() -> void:
	score += 1
	hud.set_score(score, maxi(score, high_score))
	# Adding an Area3D inside a physics callback is unsafe, so defer it.
	_spawn_orb.call_deferred()


func _on_player_died() -> void:
	_game_over = true
	spawn_timer.stop()
	for chaser in chasers.get_children():
		chaser.set_physics_process(false)
	if score > high_score:
		high_score = score
		_save_high_score()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	hud.show_game_over(score, high_score, elapsed)


func _on_restart_pressed() -> void:
	get_tree().reload_current_scene()


func _load_high_score() -> int:
	var config := ConfigFile.new()
	if config.load(SAVE_PATH) != OK:
		return 0
	return int(config.get_value("scores", "high_score", 0))


func _save_high_score() -> void:
	var config := ConfigFile.new()
	config.set_value("scores", "high_score", high_score)
	config.save(SAVE_PATH)
```

Key points:

- **Random walkable points.** `NavigationServer3D.map_get_random_point()` returns a random point on the baked navigation mesh, so orbs and chasers never appear inside walls or outside the arena. The `true` argument spreads points uniformly by area. The loop tries up to ten times to find one at least 10 metres from the player, so a chaser never spawns on top of them; if every try is too close, the last point is used anyway rather than looping for ever.
- **Waiting for the map.** The navigation map is synchronised on the first physics frame, the same reason the chaser waits in Chapter 13, so `_ready()` awaits it before placing the first orb.
- **Difficulty.** The spawn timer is one-shot and restarted after each spawn with a shorter interval: 8 seconds at the start, losing a second every 20 seconds survived, down to 2.5.
- **Deferred spawning.** The orb’s `collected` signal fires inside a physics callback, so the next orb is spawned with `call_deferred()`.
- **Game over** stops spawning, freezes the chasers, saves a new high score and frees the mouse for the Restart button. Restarting reloads the scene; the high score survives because it is read from the file.

### 15.8 Polish

Once the game works, these touches make a big difference to how it feels:

1. **Sound.** A pickup chime with slight random pitch, a hit sound, footsteps, and a low ambient loop. Use `AudioStreamPlayer3D` on chasers for a growl that gets louder as they approach; positional audio tells the player where danger is without looking.
2. **Camera shake on hit.** Offset the camera’s `h_offset` and `v_offset` briefly with a decaying random value, as in the 2D shake of Chapter 7.
3. **Dissolve chasers on game over** with the shader from Chapter 14.
4. **Particles.** A one-shot `GPUParticles3D` burst where an orb was collected.
5. **An arrow** on the HUD or a light beam above the current orb, so new players can find it.
6. **A start delay.** Show “3, 2, 1” (the coroutine exercise from Chapter 5) before the first chaser appears.

As with Sky Hopper, watch other people play and tune the numbers: player speed against chaser speed, spawn interval, invincibility time and arena layout decide whether the game feels frantic and fair or hopeless.

### 15.9 Comparing the two projects

Sky Hopper and Orb Rush share most of their architecture, which is the point: the same ideas scale from 2D to 3D.

| Concern | Sky Hopper (2D) | Orb Rush (3D) |
| --- | --- | --- |
| Player | `CharacterBody2D`, platformer feel | `CharacterBody3D`, camera-relative movement |
| Contact | `Area2D` signals | `Area3D` overlap checks |
| Enemies | Patrol with a ledge ray | Chase with `NavigationAgent3D` |
| Orchestration | One `Level` script per level | One game script |
| UI | `CanvasLayer` HUD and results screen | `CanvasLayer` HUD and game-over panel |
| Persistence | `SaveManager` autoload with JSON | `ConfigFile` high score |
| Flow control | Pause the tree, change scene | Disable processing, reload scene |

Both keep each scene self-contained, communicate upward with signals, and keep one script responsible for the rules of the game.

### Common mistakes

- **Spawning before the navigation map is ready.** Random points and paths come back empty on the first frame; wait for `physics_frame`.
- **Spawning inside walls.** Use points from the navigation mesh, not random coordinates.
- **Relying on `body_entered` for continuous damage.** A player who stays in contact is never hurt again. Check overlaps each step and let invincibility limit the rate.
- **Moving an `Area3D` that should stay put.** Animate a child mesh instead.
- **Leaving the mouse captured on game over.** The player cannot click Restart.
- **Unbounded difficulty.** Always clamp spawn rates and speeds to a playable limit.

### Summary

- Orb Rush combines the Chapter 13 controller and chaser with health, contact damage, pickups, a spawner, a HUD and a saved high score.
- `NavigationServer3D.map_get_random_point()` finds valid spawn points on the navigation mesh.
- A one-shot timer restarted with a shrinking interval gives a simple, effective difficulty curve.
- Overlap checks plus invincibility frames give continuous but fair contact damage.
- Defer node creation from physics callbacks; wait a physics frame before using navigation.
- The same architecture serves 2D and 3D: self-contained scenes, signals upward, one script for the rules.

### Exercises

1. Add a dash on Shift: a burst of horizontal speed in the movement direction, usable once every 2 seconds, with the remaining cooldown shown on the HUD.
2. Make chasers speed up slightly each time the player collects an orb, up to a maximum of 1.5 times their starting speed. Where should the speed live so new chasers also get it?
3. Add a health pickup that appears every 30 seconds and restores 1 health, without exceeding `max_health`.
4. Replace the high score with a top-five table, stored in the config file as an array, and show it on the game-over panel.
5. Add an `AudioStreamPlayer3D` growl to the chaser scene and tune its `unit_size` and `max_distance` so it is audible from about 15 metres away.
6. Orb Rush reloads the scene to restart, while Sky Hopper pauses the tree for its results screen. Give one advantage of each approach.

## Chapter 16: Exporting and publishing

A game is finished when someone else can play it. This chapter turns a Godot project into files for Windows, macOS, Linux, the web and mobile, then covers what to check before release, how to publish on itch.io and the outline of a Steam release, and how to meet Godot’s licence terms. The worked example exports Sky Hopper for the desktop and the web and publishes it on itch.io.

### 16.1 How exporting works

An exported Godot game has two parts:

1. An **export template**: a prebuilt copy of the engine without the editor, compiled for one platform.
2. A **PCK** (pack) file holding your project’s scenes, scripts and imported assets. By default it is embedded in or placed beside the executable.

Templates are a separate download from the editor. Open **Editor > Manage Export Templates** and click **Download and Install**, or since Godot 4.7, tick only the platforms and architectures you need and install those. Templates must match your exact editor version; after upgrading Godot, install the new templates too.

Then open **Project > Export** and click **Add** to create an **export preset** per platform. Presets are saved in `export_presets.cfg` in the project folder. Each preset has:

- **Options** specific to the platform: icon, version numbers, architecture, signing, and so on. Godot 4.8 added a filter box to find options quickly.
- **Resources**: which files to include. **Export all resources in the project** is the default; you can exclude folders such as raw art sources with filters.
- **Features**: custom feature tags your code can test (Section 16.3).
- **Encryption**, which needs custom-compiled templates and is rarely worth it.

Click **Export Project**, choose a folder outside the project (for example a sibling `builds` folder), and untick **Export With Debug** for a release build. Debug builds print more information and allow remote debugging; release builds are smaller and faster and are what players should get.

Exports can also run from the command line, which suits automated builds:

```bash
godot --headless --path /path/to/sky_hopper --export-release "Windows Desktop" ../builds/windows/sky_hopper.exe
```

The preset name must match one in `export_presets.cfg`. `--export-debug` makes a debug build and `--export-pack` exports only the PCK.

### 16.2 Platforms

| Platform | What you need | Notes |
| --- | --- | --- |
| Windows | Templates | Exports an `.exe`; unsigned executables trigger SmartScreen warnings until a code signing certificate is used |
| Linux | Templates | Exports an executable for x86\_64 or ARM |
| macOS | Templates; for distribution, an Apple Developer account | Exports a `.app` in a `.zip` or `.dmg`; without signing and notarisation, macOS warns users and may block the app; Godot 4.8 can export a single architecture |
| Web | Templates; the **Compatibility** renderer | Exports HTML, JavaScript and WebAssembly; needs a web server, not a file opened from disk |
| Android | OpenJDK 17 and the Android SDK; a keystore for release | Godot 4.8’s Android SDK Manager automates most SDK setup; can export APK or AAB, and an AAR library since 4.8 |
| iOS and visionOS | A Mac with Xcode and an Apple Developer account | Exports an Xcode project you build and submit from Xcode |

Two settings matter for every platform: the **application icon** (Project Settings > Application > Config > Icon, plus platform-specific icon options in the preset) and the **version** (Project Settings > Application > Config > Version, which presets can copy into platform version fields).

On the web, three details deserve attention:

- **Threads.** Since Godot 4.3, web exports default to a single-threaded build that runs without special server configuration and works well on Apple devices. Enabling **Thread Support** can improve performance but requires the server to send cross-origin isolation headers.
- **Audio and input** only start after the player first clicks or presses a key on the page, a browser rule. A title screen with a “click to start” prompt hides this naturally.
- **Size.** The engine’s WebAssembly file is several megabytes before your content; keep textures and audio compressed.

With the **shader baker** (Godot 4.5 and later) enabled in export options, shaders are compiled for the target platform at export time, which shortens loading and removes stutter the first time an effect appears, especially on Apple and Direct3D 12 devices.

### 16.3 Feature tags: behaving differently per platform

Code can ask what kind of build it is running in with `OS.has_feature()`. Built-in tags include the platform (`windows`, `macos`, `linux`, `android`, `ios`, `web`), the kind of device (`pc`, `mobile`), and the build type (`debug`, `release`, `editor`, `template`). Presets can add custom tags such as `demo` or `steam`.

```gdscript
# Fragment: in a main menu's _ready()
# Quitting makes no sense in a browser tab, so hide the button there.
%QuitButton.visible = not OS.has_feature("web")

if OS.has_feature("mobile"):
	$TouchControls.show()

if OS.has_feature("debug"):
	$DebugOverlay.show()
```

Project settings can also be overridden per feature tag: in Project Settings, click the gear beside a setting and choose **Add Override For**, for example a lower shadow quality for `mobile`.

### 16.4 Before you release

Work through this checklist on an **exported release build**, on the platforms you are shipping to, ideally on a machine other than your own:

- **First run.** Delete `user://` (Project > Open User Data Folder in the editor; the exported game’s folder is the same unless you set a custom user directory) and start the game. Does it work with no settings or save file?
- **Paths.** Nothing writes to `res://`; every file loaded by a path string built at runtime is actually included in the export.
- **Resolution and aspect.** Try a small window, full screen, 4:3, 16:9 and ultrawide.
- **Input.** Keyboard, mouse and controller all work, including in menus; no keys are needed that some keyboards lack.
- **Performance** on the weakest hardware you support (Chapter 14), with a release build.
- **Audio** levels are balanced and the volume settings work and persist.
- **Quitting** saves what should be saved.
- **Credits and licences** are present (Section 16.7).
- **Errors.** No errors or warnings in the console or the log in `user://logs/`.

A few friends playing the exported build for ten minutes will find problems you have stopped being able to see.

### 16.5 Publishing on itch.io

itch.io is the easiest place to publish a small game: free to use, with a revenue share you choose (including 0 percent), and it runs web games directly in the browser.

1. Create an account, then **Upload new project**. Give it a title, a short description, cover image (630 by 500 pixels is the recommended size) and screenshots.
2. Choose **Kind of project**: **Downloadable** for desktop builds, **HTML** for a web game.
3. For a web build, zip the exported web folder so that `index.html` is at the top level of the zip, upload it, and tick **This file will be played in the browser**. Set the embed size to match your game’s resolution, and enable the fullscreen button. Only tick **SharedArrayBuffer support** if you exported with Thread Support.
4. For desktop builds, upload a zip per platform and tag each with its operating system.
5. Set pricing (free, paid, or “name your own price”), visibility (draft, restricted, public) and save. Test the page while it is still a draft.

For regular updates, itch.io’s command-line tool **butler** uploads only what changed, and versions each build:

```bash
butler push builds/web yourname/sky-hopper:html5 --userversion 1.0.0
butler push builds/windows yourname/sky-hopper:windows --userversion 1.0.0
butler push builds/linux yourname/sky-hopper:linux --userversion 1.0.0
```

The part after the colon is a **channel**; channel names containing `windows`, `linux`, `mac` or `osx`, and `android` are tagged with that platform automatically.

### 16.6 Steam, consoles and mobile stores

**Steam.** Join Steamworks as a developer, pay the Steam Direct fee (US $100 per game, recoupable from your revenue once the game earns at least $1,000), fill in the store page, and upload builds with Valve’s SteamPipe tools. Valve requires the store page to be reviewed before release and recommends announcing a “coming soon” page well before launch to collect wishlists. Steam features such as achievements and cloud saves need the Steamworks SDK; the community-maintained **GodotSteam** project provides Godot bindings for it.

**Mobile stores.** Google Play needs a developer account (a one-off registration fee), an Android App Bundle (AAB) signed with your upload key, a privacy policy and store listing. Apple’s App Store needs a paid annual Apple Developer Program membership, a Mac with Xcode, and Apple’s review. Check each store’s current fees and requirements before you start, as they change.

**Consoles.** Console platforms require approval as a developer from the console maker, confidential SDKs, and, for Godot, a porting partner or your own port, because console export templates cannot be distributed publicly. Several companies specialise in porting Godot games to consoles.

### 16.7 Licences and credits

Godot’s MIT licence asks one thing of you: include its licence text somewhere in your game, typically in a credits screen. Godot also includes third-party libraries with their own notices. The simplest compliant approach is to show the text Godot provides:

```gdscript
extends Control

@onready var credits_label: RichTextLabel = %CreditsLabel


func _ready() -> void:
	var version: String = ProjectSettings.get_setting("application/config/version", "dev")
	var text := "[b]Sky Hopper[/b] version %s\n\n" % version
	text += "Design and programming: your name\n"
	text += "Art and sound: Kenney (kenney.nl), CC0\n\n"
	text += "This game uses Godot Engine, available under the following license:\n\n"
	text += Engine.get_license_text()
	credits_label.text = text
```

The official manual’s *Complying with licenses* page lists the third-party notices and how to include them in full. Credit your assets too: even free assets often require attribution, and CC0 assets, which do not, are still good manners to credit.

Your own game can use any licence you like, open or proprietary. Godot takes no royalties and needs no splash screen.

### 16.8 Worked example: shipping Sky Hopper

1. **Prepare.** Set Project Settings > Application > Config > **Name** to `Sky Hopper`, **Version** to `1.0.0`, and an **Icon** (a 256 by 256 PNG works for most platforms). Turn on **Use Custom User Dir** so saves live in a folder named after the game. Add the credits screen from Section 16.7 to the main menu, and hide the Quit button on the web (Section 16.3).
2. **Install templates** for Godot 4.8 through **Editor > Manage Export Templates**.
3. **Create presets** in **Project > Export**: Windows Desktop, Linux, macOS and Web. Set the Windows icon, the macOS bundle identifier (for example `com.yourname.skyhopper`), and leave the Web preset’s Thread Support off.
4. **Export** each preset to its own folder under `builds/`, with **Export With Debug** unticked.
5. **Test the web build locally.** Browsers will not run it from a file, so serve the folder. In the editor, the Web preset’s **Run in Browser** button (the remote debug icon in the top-right of the editor once a Web preset exists) starts a local server and opens the game. Python’s built-in server also works for a single-threaded build: run `python -m http.server 8000` in the `builds/web` folder and open `http://localhost:8000`.
6. **Run the checklist** from Section 16.4 on each build.
7. **Publish on itch.io** as a draft (Section 16.5): the web build as playable in the browser at 640 by 360 with fullscreen enabled, plus the desktop zips as downloads. Play it on the itch.io page, on another computer if possible, then make it public.
8. **Announce it** with a short gameplay GIF or video, and ask for feedback. Then fix what players find and push an update with butler.

Congratulations: you have made and shipped a game.

### 16.9 Where to go next

You now know enough Godot to build small games alone and to learn the rest from the documentation. Directions worth exploring:

- **Multiplayer.** Godot’s high-level multiplayer API (`MultiplayerSpawner`, `MultiplayerSynchronizer` and `@rpc` functions) covers networked games.
- **C# and GDExtension.** Write performance-critical code in C# (with the .NET build) or in C++, Rust and other languages through GDExtension.
- **Editor tools.** `@tool` scripts and editor plugins can automate level building and content pipelines.
- **Game AI.** The *Game AI* book in this library goes far beyond navigation: steering, behaviour trees, utility AI and more.
- **Other engines.** *Unity and C#* and *Browser 3D Games with three.js* show how the same ideas look elsewhere, which deepens your understanding of all of them.
- **Game jams.** Events such as the Global Game Jam, Ludum Dare and the many jams on itch.io give you a deadline, a theme and an audience. Nothing improves game development skill faster than finishing many small games.

### Common mistakes

- **Templates for the wrong version.** Template and editor versions must match exactly.
- **Testing only in the editor.** Exported builds differ: `res://` is read-only, performance differs, and missing files show up only there.
- **Opening a web export from disk.** It needs a web server.
- **Using Forward+ for a web game.** The web needs the Compatibility renderer.
- **Shipping a debug build.** It is larger and slower. Untick Export With Debug.
- **Forgetting the licence text.** Include Godot’s licence and your assets’ credits.
- **Uploading an itch.io web zip with an extra folder level.** `index.html` must be at the top of the zip.

### Summary

- Exporting combines a platform’s export template with your project’s PCK; install templates matching your editor version, then create a preset per platform in **Project > Export**.
- Desktop exports are straightforward; macOS distribution needs signing and notarisation; the web needs the Compatibility renderer and a server; Android needs OpenJDK 17, the SDK and a keystore; iOS needs a Mac and Xcode.
- `OS.has_feature()` and per-feature setting overrides adapt one project to each platform.
- Test exported release builds against a checklist before releasing.
- itch.io is the easiest storefront, with butler for updates; Steam costs $100 per game and has a review process; mobile stores and consoles have their own accounts and requirements.
- Include Godot’s licence text, for example with `Engine.get_license_text()`, and credit your assets.

### Exercises

1. Export Sky Hopper for your own operating system as both a debug and a release build. Compare their file sizes and explain the difference.
2. Add a custom feature tag `demo` to a second preset, and make the demo build stop after level 1 with a “Thanks for playing the demo” screen.
3. Use a project setting override so that the `mobile` feature uses a 0.75 render scale in Orb Rush (**Rendering > Scaling 3D > Scale**).
4. Write a shell script or batch file that exports all four desktop and web presets from the command line into a dated folder.
5. Create an itch.io draft page for Orb Rush. Which kind of project should it be, and why can it not be played in the browser without changes?
6. List everything that must appear in Sky Hopper’s credits screen to comply with the licences of Godot and of the assets suggested in Chapter 11.

## Appendix A: GDScript and Godot quick reference

A compact reminder of the syntax and APIs used most in this book, for Godot 4.8.

### A.1 Script layout

```gdscript
@tool                         # optional: run in the editor
class_name MyThing            # optional: global type name
extends Node2D
## Brief description of the class.

signal changed(value: int)
enum Mode { A, B }
const LIMIT: int = 10
@export var speed: float = 100.0
var count: int = 0
@onready var sprite: Sprite2D = $Sprite2D


func _ready() -> void:
	pass


func _process(delta: float) -> void:
	pass
```

### A.2 Syntax

| Feature | Syntax |
| --- | --- |
| Variable, typed, inferred | `var a`, `var a: int = 1`, `var a := 1` |
| Constant | `const NAME: Type = value` |
| Function | `func name(a: int, b := 2) -> int:` |
| Variadic function (4.5) | `func f(first, ...rest: Array) -> void:` |
| Lambda | `var f := func(x: int) -> int: return x * 2`, called with `f.call(3)` |
| Conditional expression | `value_if_true if condition else value_if_false` |
| Match | `match x:` with patterns `1, 2:`, `[var a, ..]:`, `{"k": var v}:`, `var n when n > 3:`, `_:` |
| Loops | `for i in 10:`, `for i in range(a, b, step):`, `for item in array:`, `for key in dict:`, `while cond:` |
| Typed collections | `Array[int]`, `Dictionary[String, int]` (4.4) |
| Cast and test | `node as Sprite2D` (null if not), `node is Sprite2D` |
| Inner class | `class Name:` |
| Static members | `static func f() -> void:`, `static var x: int` |
| Abstract (4.5) | `@abstract class_name Base`, `@abstract func f() -> void` |
| Setter and getter | `var hp: int = 3:` then indented `set(value):` and `get:` blocks |
| String formatting | `"%s has %d (%.1f%%)" % [name, n, pct]`, `"{a}".format({"a": 1})` |
| Node paths | `$Child`, `$"Path/With Spaces"`, `%UniqueName`, `get_node("../Sibling")` |
| StringName and NodePath literals | `&"name"`, `^"Path/To/Node"` |
| Await | `await signal_name`, `await get_tree().create_timer(1.0).timeout` |
| Line continuation | End a line with `\` |

### A.3 Annotations

`@export`, `@export_range(min, max, step)`, `@export_enum("A", "B")`, `@export_file("*.ext")`, `@export_dir`, `@export_multiline`, `@export_color_no_alpha`, `@export_flags("A", "B")`, `@export_group("Name")`, `@export_subgroup("Name")`, `@export_category("Name")`, `@export_node_path`, `@export_storage`, `@export_tool_button("Label")`, `@onready`, `@tool`, `@icon("path")`, `@abstract`, `@static_unload`, `@warning_ignore("name")`, `@rpc`.

### A.4 Lifecycle callbacks

| Callback | Called |
| --- | --- |
| `_init()` | On creation |
| `_enter_tree()` | On entering the tree (parents first) |
| `_ready()` | Once, after all children are ready (children first) |
| `_process(delta)` | Every frame |
| `_physics_process(delta)` | Every physics tick (60 per second by default) |
| `_input(event)`, `_shortcut_input(event)`, `_unhandled_key_input(event)`, `_unhandled_input(event)` | For input events, in that order around the GUI |
| `_draw()` | When a `CanvasItem` is redrawn (`queue_redraw()`) |
| `_exit_tree()` | On leaving the tree |
| `_notification(what)` | For engine notifications |

### A.5 Nodes and the tree

| Task | Code |
| --- | --- |
| Add a node | `add_child(node)` |
| Instance a scene | `var n := SCENE.instantiate() as Node2D` then `add_child(n)` |
| Free a node | `queue_free()` |
| Check a reference | `is_instance_valid(node)` |
| Change scene | `get_tree().change_scene_to_file("res://x.tscn")`, `change_scene_to_packed(scene)`, `reload_current_scene()` |
| Groups | `add_to_group("g")`, `is_in_group("g")`, `get_tree().get_nodes_in_group("g")`, `get_tree().call_group("g", "method")` |
| Pause | `get_tree().paused = true`; `process_mode = Node.PROCESS_MODE_ALWAYS` |
| Quit | `get_tree().quit()` |
| Deferred call | `method.call_deferred()`, `set_deferred("property", value)` |

### A.6 Signals

| Task | Code |
| --- | --- |
| Declare | `signal died` or `signal hit(amount: int)` |
| Emit | `died.emit()`, `hit.emit(3)` |
| Connect | `button.pressed.connect(_on_pressed)` |
| Connect with extra arguments | `button.pressed.connect(_on_pressed.bind(2))` |
| Connect once or deferred | `sig.connect(f, CONNECT_ONE_SHOT)`, `sig.connect(f, CONNECT_DEFERRED)` |
| Disconnect, test | `sig.disconnect(f)`, `sig.is_connected(f)` |

### A.7 Input

| Task | Code |
| --- | --- |
| Held | `Input.is_action_pressed("jump")` |
| Pressed or released this frame | `Input.is_action_just_pressed("jump")`, `Input.is_action_just_released("jump")` |
| One axis | `Input.get_axis("move_left", "move_right")` |
| Movement vector | `Input.get_vector("left", "right", "up", "down")` |
| In an event handler | `event.is_action_pressed("pause")`, `event is InputEventMouseButton` |
| Mouse | `get_global_mouse_position()` (2D), `Input.mouse_mode = Input.MOUSE_MODE_CAPTURED` |
| Consume an event | `get_viewport().set_input_as_handled()` |

### A.8 Movement and physics

| Task | Code |
| --- | --- |
| Character movement | set `velocity`, call `move_and_slide()` in `_physics_process()` |
| Gravity | `velocity += get_gravity() * delta` |
| Floor and walls | `is_on_floor()`, `is_on_wall()`, `is_on_ceiling()` |
| Collisions from the last move | `get_slide_collision_count()`, `get_slide_collision(i)` |
| Rigid body push | `apply_central_impulse(v)`, `apply_force(v)`, `apply_torque_impulse(t)` |
| Area signals | `body_entered(body)`, `body_exited(body)`, `area_entered(area)` |
| Ray cast | `get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(a, b))` (3D: `get_world_3d()` and `PhysicsRayQueryParameters3D`) |
| Layers | `set_collision_layer_value(n, true)`, `set_collision_mask_value(n, true)` |

### A.9 Useful vector and math functions

`length()`, `normalized()`, `distance_to()`, `direction_to()`, `angle()`, `angle_to_point()`, `dot()`, `cross()`, `lerp()`, `move_toward()`, `rotated()`, `clamp()`, `limit_length()`; globals `clamp()`, `clampf()`, `clampi()`, `lerp()`, `lerp_angle()`, `move_toward()`, `snapped()`, `wrapi()`, `wrapf()`, `deg_to_rad()`, `rad_to_deg()`, `sin()`, `cos()`, `atan2()`, `abs()`, `absf()`, `signf()`, `floori()`, `roundi()`, `randf()`, `randf_range()`, `randi_range()`, `is_equal_approx()`, `is_zero_approx()`, `linear_to_db()`, `db_to_linear()`.

Frame-rate independent smoothing: `value = value.lerp(target, 1.0 - exp(-sharpness * delta))`.

### A.10 Tweens

```gdscript
# Fragment
var tween := create_tween()
tween.tween_property(node, "position", Vector2(100, 0), 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
tween.tween_interval(0.2)
tween.tween_callback(node.queue_free)
```

`set_parallel()`, `parallel()`, `chain()`, `set_loops(n)`, `kill()`, `tween_method()`, `tween_await(signal)` (4.7); property paths such as `"modulate:a"` and `"shader_parameter/name"`.

### A.11 Files and data

| Task | Code |
| --- | --- |
| Write text | `var f := FileAccess.open("user://x.txt", FileAccess.WRITE)` then `f.store_string(s)` |
| Read text | `FileAccess.get_file_as_string("user://x.txt")` |
| File exists | `FileAccess.file_exists(path)` |
| JSON | `JSON.stringify(data, "\t")`, `JSON.parse_string(text)` (numbers come back as floats) |
| ConfigFile | `set_value(section, key, value)`, `get_value(section, key, default)`, `save(path)`, `load(path)` |
| Binary variants | `store_var(value)`, `get_var()` |
| Background loading | `ResourceLoader.load_threaded_request(path)`, `load_threaded_get_status(path, progress)`, `load_threaded_get(path)` |
| Rename and delete | `DirAccess.rename_absolute(a, b)`, `DirAccess.remove_absolute(path)` |

### A.12 Audio and buses

`AudioStreamPlayer`, `AudioStreamPlayer2D`, `AudioStreamPlayer3D` with `stream`, `volume_db`, `pitch_scale`, `bus`, `max_polyphony`, `play()`, `stop()`, `finished`. Buses: `AudioServer.get_bus_index("Music")`, `set_bus_volume_linear(i, v)`, `set_bus_volume_db(i, db)`, `set_bus_mute(i, on)`, `set_bus_effect_enabled(i, effect, on)`.

### A.13 Editor shortcuts (Windows and Linux; on macOS use Cmd for Ctrl)

| Shortcut | Action |
| --- | --- |
| F5, F6, F8 | Run project, run current scene, stop (macOS: Cmd+B, Cmd+R, Cmd+.) |
| Ctrl+A | Add child node (Scene dock) |
| Ctrl+S | Save scene |
| Ctrl+Shift+X | Run the open `EditorScript` |
| F1 | Search the built-in help |
| Q, W, E, R | Select, move, rotate, scale |
| F | Focus selection in the viewport |
| Ctrl+D | Duplicate selected nodes |

## Appendix B: Answers to the exercises

Most exercises have more than one good answer. These are sample solutions; if yours behaves the same way, it is right. Code is written for Godot 4.8 and was checked against the 4.8 documentation and parsed with gdtoolkit, but not run.

### Chapter 1

1. Select the `Sprite2D` and set the exported **Spin Speed** to `-0.75` in the Inspector (half of 1.5, negative for anticlockwise). Inspector values override the script’s default for that node only.
2. Duplicate the sprite (Ctrl+D), set its **Position** to `(300, 324)` and give it another **Spin Speed**. Each node runs its own copy of the script with its own variables: a script is a blueprint, and the node is the instance.
3. Add one line to `_process()`: `scale += Vector2.ONE * 0.1 * delta`. Each second adds 0.1 of the original scale of 1, so the growth is steady rather than compounding.
4. `flip_h`, a `bool`. Setting it to `true` mirrors the texture horizontally without changing the node’s scale. (`flip_v` mirrors vertically.)
5. **Compatibility.** It uses OpenGL 3.3, OpenGL ES 3.0 or WebGL 2, so it runs in browsers and on older or low-power hardware. Forward+ and Mobile need Vulkan, Direct3D 12 or Metal and cannot export to the web.

### Chapter 2

1. By path from `Player`: `$"../HUD/HealthBar"` (up to `Level`, then down). Better: mark `HealthBar` as a unique name and, from the level script, use `%HealthBar`. The path breaks if anyone renames or moves `HUD`; the unique name survives reorganisation. Better still, the player emits a `health_changed` signal and the level connects it to the bar, so the player knows nothing about the HUD.
2. `_enter_tree()` runs top-down and `_ready()` bottom-up, so:

```text
enter_tree: Parent
enter_tree: ChildA
enter_tree: Grandchild
enter_tree: ChildB
ready: Grandchild
ready: ChildA
ready: ChildB
ready: Parent
```

3. Replace the loop in `coin_field.gd`:

```gdscript
# Fragment: replaces _ready() in coin_field.gd
func _ready() -> void:
	for row in 4:
		for column in 5:
			var coin := COIN_SCENE.instantiate() as Node2D
			coin.position = Vector2(150, 100) + Vector2(column, row) * 150.0
			add_child(coin)
```

4. Add to `coin_field.gd`, keeping the original `_ready()` code and calling `_start_removal_timer()` at its end:

```gdscript
# Fragment: additions to coin_field.gd
var _removal_timer: Timer


func _start_removal_timer() -> void:
	_removal_timer = Timer.new()
	_removal_timer.wait_time = 1.0
	_removal_timer.timeout.connect(_remove_random_coin)
	add_child(_removal_timer)
	_removal_timer.start()


func _remove_random_coin() -> void:
	var coins: Array[Node] = []
	for child in get_children():
		if child != _removal_timer:
			coins.append(child)
	if coins.is_empty():
		_removal_timer.stop()
		return
	coins.pick_random().queue_free()
```

The timer is a child too, so it is excluded from the list of coins.

5. `preload()` runs when the script is compiled, before any code runs, so its argument must be known at that moment: a constant string. `load()` runs when its line executes, so its argument can be computed, for example `load("res://levels/level_%d.tscn" % number)`.

### Chapter 3

1. `3` (both operands are integers, so the division is integer division); `2`; `3.4`; `64` (GDScript’s `**` is evaluated left to right, so this is `(2 ** 3) ** 2`, not `2 ** 9`); `-1` (`%` keeps the sign of the left operand; use `posmod(-7, 3)` for `2`).
2. Both versions:

```gdscript
func grade(score: int) -> String:
	if score >= 90:
		return "A"
	elif score >= 75:
		return "B"
	elif score >= 50:
		return "C"
	return "F"


func grade_match(score: int) -> String:
	match score:
		var s when s >= 90:
			return "A"
		var s when s >= 75:
			return "B"
		var s when s >= 50:
			return "C"
		_:
			return "F"
```

3. `names.filter(func(n: String) -> bool: return n.length() > 3).map(func(n: String) -> String: return n.to_upper())` gives `["SLIME", "SKELETON"]`. Note that `map()` returns an untyped `Array`.
4. A solution:

```gdscript
func count_words(text: String) -> Dictionary[String, int]:
	var counts: Dictionary[String, int] = {}
	for word in text.to_lower().split(" ", false):
		counts[word] = counts.get(word, 0) + 1
	return counts
```

`count_words("The cat saw the other cat")` returns `{"the": 2, "cat": 2, "saw": 1, "other": 1}`. The `false` argument to `split()` drops empty strings caused by double spaces.

5. Keep the previous result in a variable and roll again while the new one matches:

```gdscript
# Fragment: additions to the loot table script
var _last_item: String = ""


func roll_no_repeat(table: Dictionary[String, int]) -> String:
	var item := roll(table)
	while item == _last_item and table.size() > 1:
		item = roll(table)
	_last_item = item
	return item
```

The percentages flatten. A coin can no longer follow a coin, so over a long run coins fall from 60 percent to about 42 percent, while potions rise to about 33, shields to 16 and crowns to 8 percent. Any rule that depends on the previous result changes the distribution; if exact odds matter, document the rule or tune the weights to compensate.

6. Arrays (and dictionaries) are passed by reference, so `append()` changes the caller’s array too. Copy first:

```gdscript
func add_bonus(items: Array) -> Array:
	var result := items.duplicate()
	result.append("bonus")
	return result
```

### Chapter 4

1. Typed version:

```gdscript
func heal(target: Player, amount: int) -> int:
	target.health += amount
	return target.health
```

2. `JSON.parse_string()` returns `Variant`, because the result can be a dictionary, array, number, string, boolean or null. `:=` must infer a concrete type, and there is none to infer, so the parser reports an error. Declaring `Variant` explicitly says you know the type is open; you then check it with `typeof()` before use.
3. `res://weapons/staff.gd`, then add `Staff.new("Fire staff", 10)` to the arsenal:

```gdscript
class_name Staff
extends Weapon

const MAX_RANGE: float = 12.0

var base_damage: int


func _init(p_name: String, p_damage: int) -> void:
	super(p_name, DamageType.FIRE)
	base_damage = p_damage


func get_damage(distance: float) -> int:
	return base_damage if distance <= MAX_RANGE else 0
```

With the three test distances it prints 10, 10 and 0.

4. One way, keeping the health logic in a `HealthStat`:

```gdscript
# Fragment: members of player.gd
var stats := HealthStat.new()

var level: int = 1:
	set(value):
		level = maxi(value, 1)
		stats.max_health = 10 + level * 2
		stats.health = stats.max_health
```

Set `max_health` before `health`, or the refill would be clamped to the old maximum.

5. Setters of exported variables run while the scene is being loaded, before the node is in the tree and before `@onready` variables are set, so `$Sprite2D` is `null`. Guard the setter and apply the value again in `_ready()`:

```gdscript
extends Node2D

@export var color: Color = Color.WHITE:
	set(value):
		color = value
		if is_node_ready():
			$Sprite2D.modulate = color


func _ready() -> void:
	$Sprite2D.modulate = color
```

6. (a) A node, because it needs a position, drawing and collisions in the scene tree. (b) `RefCounted`: a helper with no presence in the world that is freed automatically when no longer used. (c) `Resource`: saved as a file, edited in the Inspector and shared by every enemy of that type.

### Chapter 5

1. Add a one-shot `Timer` named `Lifetime` with **Wait Time** 5 and **Autostart** on, and connect its `timeout` to `queue_free` in the coin’s `_ready()`, after removing the coin from the `coins` group. The coin should **not** emit `collected`: the signal means the player collected it, and emitting it would award points for a coin the player missed. If other code needs to know, add a separate `expired` signal. (Check `Main` too: when the last coin expires instead of being collected, `_on_coin_collected()` never runs, so connect `tree_exited` or an `expired` signal to the wave check as well.)
2. `bind()` adds its arguments after the signal’s own, so the handler receives the coin’s value first and the bound worth second:

```gdscript
# Fragment: in Main.spawn_wave(), replacing the connect line
var worth := 2 if coin.position.y < screen.y / 2.0 else 1
coin.collected.connect(_on_coin_collected_worth.bind(worth))
```

```gdscript
# Fragment: in main.gd
func _on_coin_collected_worth(_value: int, worth: int) -> void:
	_on_coin_collected(worth)
```

3. A coroutine and an awaiting `_ready()`:

```gdscript
# Fragment: in main.gd
func _ready() -> void:
	GameState.reset()
	await countdown()
	spawn_wave()


func countdown() -> void:
	for n in [3, 2, 1]:
		print(n)
		await get_tree().create_timer(1.0).timeout
	print("Go!")
```

4. Scene: a `Node` root with children `Health`, `ProgressBar` and `Button`. Script on the root:

```gdscript
extends Node

@onready var health: Health = $Health
@onready var bar: ProgressBar = $ProgressBar
@onready var button: Button = $Button


func _ready() -> void:
	health.health_changed.connect(_on_health_changed)
	button.pressed.connect(health.take_damage.bind(1))
	_on_health_changed(health.health, health.max_health)


func _on_health_changed(new_health: int, max_health: int) -> void:
	bar.max_value = max_health
	bar.value = new_health
```

The root’s `_ready()` runs after `Health`’s, so `health.health` is already filled in when the bar is first set.

5. `call_group()` calls a method by name on every node in the group right now; the caller must know the group and the method name, and a node without the method is skipped silently. An event bus signal is declared once with typed parameters; each enemy decides whether to listen and which of its own functions to run, and the emitter knows nothing about who is listening. Use `call_group()` for quick, one-off commands to a known set of nodes (freeze every enemy during a cutscene). Use the event bus for game-wide events that many unrelated systems react to differently (enemies stun, the HUD flashes, audio plays a sound).

### Chapter 6

1. `_process()` is called about 144 times a second with `delta` around 1 / 144, about 0.0069 seconds, varying slightly frame to frame. `_physics_process()` is called 60 times a second (the default **Physics Ticks per Second**) with `delta` fixed at 1 / 60, about 0.0167 seconds. At 144 frames per second some frames have no physics tick and others have one.
2. Add the `sprint` action in the input map (Shift and the left shoulder button, `JOY_BUTTON_LEFT_SHOULDER`), then use a local speed in `mover.gd`:

```gdscript
# Fragment: in mover.gd _process(), replacing the acceleration branch
var speed := 520.0 if Input.is_action_pressed("sprint") else max_speed
if input_dir != Vector2.ZERO:
	velocity = velocity.move_toward(input_dir * speed, acceleration * delta)
```

Using a local value rather than overwriting `max_speed` means the normal speed comes back on its own when Shift is released.

3. In `mover.gd`, add `@onready var sprite: Sprite2D = $Sprite2D` and, in `_process()`, `sprite.look_at(get_global_mouse_position())`. Godot’s `icon.svg` has no “front”, so draw an arrow or use a sprite whose art points right (`+x`), which is the direction `look_at()` turns towards.
4. In `pause_layer.gd`’s `_unhandled_input()`:

```gdscript
# Fragment: add to pause_layer.gd _unhandled_input()
if event.is_action_pressed("ui_cancel") and get_tree().paused:
	get_tree().quit()
```

The pause layer has process mode **Always**, so it receives the event while paused; when not paused the condition is false and nothing happens.

5. Add a `slow_motion` action on T and handle it in an always-processing node:

```gdscript
# Fragment: in a node with process_mode Always
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("slow_motion"):
		_slow_motion()


func _slow_motion() -> void:
	Engine.time_scale = 0.3
	await get_tree().create_timer(2.0, true, false, true).timeout
	Engine.time_scale = 1.0
```

A normal timer is scaled too, so at 0.3 it would last 2 / 0.3, about 6.7 real seconds. The fourth argument of `create_timer()`, `ignore_time_scale`, makes it count real time.

### Chapter 7

1. 24 × 16 = 384 and 13.5 × 16 = 216, so a viewport of **384 × 216**, with stretch mode **viewport**, aspect **keep** (or **expand**), scale mode **integer**, and the default texture filter set to **Nearest**. On a 1920 × 1080 monitor that scales by exactly 5.
2. Replace `generate()`:

```gdscript
# Fragment: replaces generate() in world.gd
func generate() -> void:
	ground.clear()
	for x in map_size.x:
		for y in map_size.y:
			ground.set_cell(Vector2i(x, y), SOURCE_ID, ROCK_TILE)
	var directions: Array[Vector2i] = [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]
	var digger := map_size / 2
	for step in 3000:
		ground.set_cell(digger, SOURCE_ID, FLOOR_TILE)
		var next: Vector2i = digger + directions.pick_random()
		if not _is_border(next) and next.x > 0 and next.y > 0 and next.x < map_size.x and next.y < map_size.y:
			digger = next
```

The digger never steps onto the border, so the map stays enclosed. Start the mover at the centre of the map, which is always floor.

3. Add a branch to `_unhandled_input()` in `world.gd`:

```gdscript
# Fragment: add inside world.gd _unhandled_input()
if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
	var cell := ground.local_to_map(ground.get_local_mouse_position())
	var mover_cell := ground.local_to_map(ground.to_local($Mover.global_position))
	if cell != mover_cell and ground.get_cell_atlas_coords(cell) == FLOOR_TILE:
		ground.set_cell(cell, SOURCE_ID, ROCK_TILE)
```

4. Add a `Parallax2D` as the first child of `World` (so it draws behind), with a `Sprite2D` child holding the background texture. Set **Scroll Scale** to `(0.3, 0.3)` (or `(0.3, 1)` to keep it fixed vertically) and **Repeat Size** to `(texture width, 0)` so it tiles horizontally. Set **Repeat Times** to 2 or more if the window is wider than the texture.
5. Attach the shake script from Section 7.5 to the mover’s `Camera2D`. In the left-click branch of `world.gd`, after turning rock into floor, call `camera.shake(4.0)`; `camera` is already an `@onready` variable.
6. Godot 4.5 merges the collision shapes of neighbouring tiles in a `TileMapLayer` into larger chunks (the **Physics Quadrant Size** setting controls the chunk size). A body sliding along a flat floor no longer catches on the internal edges between square tile shapes. A 4.2 project upgraded to 4.5 or later should convert any old `TileMap` nodes to `TileMapLayer` to benefit.

### Chapter 8

1. Rising against gravity g to height h needs v = √(2gh) = √(2 × 980 × 128) = √250,880 ≈ 500.9 pixels per second. Because up is negative in 2D, `jump_velocity = -500.9`.
2. One layer scheme: 1 World (walls, floor), 2 Player, 3 Enemies, 5 Breakables, 6 PlayerAttacks. Walls: layer 1, mask none. Player: layer 2, mask 1. Enemies: layer 3, mask 1. Crates: layer 5, mask 1. Sword `Area2D`: layer 6, mask 3 and 5. Enemies and crates do not need to detect the sword; the sword detects them. Leaving 2 and 1 out of the sword’s mask means it ignores the player and walls.
3. Additions to `player.gd`:

```gdscript
# Fragment: additions to player.gd
@export var air_jumps: int = 1

var _air_jumps_left: int = 0


func _handle_jump() -> void:
	if is_on_floor():
		_air_jumps_left = air_jumps
	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
		velocity.y = jump_velocity
		_jump_buffer_timer = 0.0
		_coyote_timer = 0.0
	elif Input.is_action_just_pressed("jump") and _air_jumps_left > 0:
		velocity.y = jump_velocity
		_air_jumps_left -= 1
		_jump_buffer_timer = 0.0
	if Input.is_action_just_released("jump") and velocity.y < 0.0:
		velocity.y *= jump_cut_multiplier
```

The coyote branch is tried first, so a jump just after leaving a ledge still counts as the ground jump.

4. Build `MovingPlatform` (`AnimatableBody2D`, layer 1) with a `Sprite2D` and a `CollisionShape2D`, plus an `AnimationPlayer`. Make an animation `move` with a track on `position:x`: key 0 at 0 s, 200 at 2 s, 0 at 4 s, looping on, set to **Autoplay on Load**. Leave **Sync to Physics** on, and set the `AnimationPlayer`’s **Callback Mode Process** to **Physics** so the body moves in the physics step. Because the platform moves through `AnimatableBody2D`, `move_and_slide()` carries the player along on top of it.
5. Disabling the shape first stops the coin from triggering again during its 0.3-second animation, which would add the coin twice. It must be deferred because `body_entered` runs inside the physics step, where changing collision state is not allowed; `set_deferred()` applies the change after the step. The code is the coin in Section 11.5.
6. Add a `RayCast2D` named `LedgeRay` in front of the enemy’s feet pointing down 12 pixels; turn round when it stops colliding while on the floor, and move the ray to the new front:

```gdscript
# Fragment: in a patrolling enemy's _physics_process(), after move_and_slide()
if is_on_wall() or (is_on_floor() and not ledge_ray.is_colliding()):
	_direction = -_direction
	ledge_ray.position.x = absf(ledge_ray.position.x) * _direction
```

The slime in Section 11.6 uses exactly this.

### Chapter 9

1. Under a `CanvasLayer`, add a `MarginContainer` with the **Full Rect** anchor preset and margins of 16. Inside it, an `HBoxContainer`. Put an `HBoxContainer` with a `TextureRect` (heart) and a `ProgressBar` (custom minimum size 160 × 20, vertical size flag **Shrink Center**) on the left; then a `Control` spacer with horizontal size flag **Expand**; then the score `Label`. Set the outer `HBoxContainer`’s vertical size flag to **Shrink Begin** so it stays at the top. The containers keep both groups in their corners at any window size.
2. Connect the checkbox’s `toggled` signal:

```gdscript
# Fragment: in the options panel script
func _on_fullscreen_toggled(on: bool) -> void:
	get_window().mode = Window.MODE_FULLSCREEN if on else Window.MODE_WINDOWED
```

3. A function on the dialogue box:

```gdscript
# Fragment: on a script with dialogue: RichTextLabel
@export var seconds_per_character: float = 0.03


func show_line(text: String) -> void:
	dialogue.text = text
	dialogue.visible_ratio = 0.0
	var duration := text.length() * seconds_per_character
	create_tween().tween_property(dialogue, "visible_ratio", 1.0, duration)
```

For text with BBCode tags, use `dialogue.get_total_character_count()` instead of `text.length()`, because tags are not visible characters.

4. Create an `AudioStreamRandomizer` resource, add three footstep streams, set **Random Pitch** to about 1.1, and assign it to an `AudioStreamPlayer2D` named `Footsteps` under the player. Then:

```gdscript
# Fragment: additions to player.gd
const STEP_INTERVAL: float = 0.3

var _step_timer: float = 0.0

@onready var footsteps: AudioStreamPlayer2D = $Footsteps


func _update_footsteps(delta: float) -> void:
	if is_on_floor() and absf(velocity.x) > 10.0:
		_step_timer -= delta
		if _step_timer <= 0.0:
			footsteps.play()
			_step_timer = STEP_INTERVAL
	else:
		_step_timer = 0.0
```

Call `_update_footsteps(delta)` from `_physics_process()`. Resetting the timer to 0 when stopped makes the first step sound as soon as the player starts running.

5. Add an `AudioEffectLowPassFilter` (cutoff around 800 Hz) to the Music bus as effect 0 and untick its **Enabled** box. In the pause layer, after changing `paused`:

```gdscript
# Fragment: in pause_layer.gd, after toggling get_tree().paused
var music_bus := AudioServer.get_bus_index("Music")
AudioServer.set_bus_effect_enabled(music_bus, 0, get_tree().paused)
```

The music keeps playing if its player’s process mode is **Always**, muffled as though heard from another room.

6. Create a `Theme` resource. In its editor, add the `Button` type, and under styles set `normal` to a new `StyleBoxFlat` with a dark **Bg Color**, **Border Width** 2 on each side, a light **Border Color** and **Corner Radius** 6 on each corner. Duplicate it (right-click, **Make Unique**) for `hover` and `pressed`, changing only the background colour. Save the theme as `res://ui/theme.tres` and set **Project Settings > GUI > Theme > Custom** to it, so every control in the project uses it.

### Chapter 10

1. The resource and an enemy that reads it:

```gdscript
class_name EnemyData
extends Resource

@export var display_name: String = "Enemy"
@export var max_health: int = 3
@export var speed: float = 60.0
@export var damage: int = 1
@export var sprite: Texture2D
```

```gdscript
extends CharacterBody2D

@export var data: EnemyData

var health: int


func _ready() -> void:
	health = data.max_health
	$Sprite2D.texture = data.sprite
	name = data.display_name
```

Create `slime.tres` and `bat.tres` with **New Resource > EnemyData**, fill them in, and drag one into each enemy’s **Data** slot. Use `data.speed` and `data.damage` where the old script had constants.

2. (a) Tick **Resource > Local to Scene** on the material, so each instance of the scene gets its own copy when it loads. (b) In `_ready()`, give the node its own copy: `material = material.duplicate()`. A third option is an `instance uniform` in the shader, set per node with `set_instance_shader_parameter()`, which avoids duplicating the material at all and is the faster choice.
3. `Settings` already has a `fullscreen` field that it loads, saves and applies. Add a `CheckBox` to the options menu and in `main_menu.gd`:

```gdscript
# Fragment: in main_menu.gd
func _ready() -> void:
	fullscreen_check.button_pressed = Settings.fullscreen
	fullscreen_check.toggled.connect(_on_fullscreen_toggled)


func _on_fullscreen_toggled(on: bool) -> void:
	Settings.fullscreen = on
	Settings.apply()
	Settings.save_settings()
```

Keep the rest of the menu’s existing `_ready()`; set `button_pressed` before connecting so the initial value does not trigger a save.

4. Change `best_times` to `Dictionary[String, Dictionary]`, raise `SAVE_VERSION` to 2, and convert when reading:

```gdscript
# Fragment: replaces the best_times loop in load_game()
best_times.clear()
var times: Dictionary = data.get("best_times", {})
for level_id in times:
	var entry: Variant = times[level_id]
	if version < 2:
		# Version 1 stored only a time; coins were not recorded.
		best_times[str(level_id)] = {"time": float(entry), "coins": 0}
	else:
		var record: Dictionary = entry
		best_times[str(level_id)] = {
			"time": float(record.get("time", INF)),
			"coins": int(record.get("coins", 0)),
		}
```

The next `save_game()` writes version 2, so the conversion happens only once per player.

5. Replace the JSON lines with binary variants:

```gdscript
# Fragment: the core of save_game() and load_game() with store_var()
func _write(file: FileAccess, data: Dictionary) -> void:
	file.store_var(data)


func _read(path: String) -> Variant:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return null
	return file.get_var()  # allow_objects is false by default
```

Gained: types survive exactly (integers stay integers, `Vector2` and `Color` values can be stored directly), and files are smaller and faster. Lost: the file is no longer human-readable or easy to edit and debug, and it is tied to Godot’s format. Leave `get_var()`’s `allow_objects` at its default of `false`.

6. “A `.tres` file can hold any resource, including an embedded script, and loading it with `ResourceLoader` creates those objects, so a save file someone shared online could run their code on your computer. A JSON file is only text that becomes numbers, strings, arrays and dictionaries; the worst a tampered one can do is give you strange values, which our loader validates.”

### Chapter 11

1. A `Checkpoint` `Area2D` (layer 4, mask 2) that emits `activated(position: Vector2)` once. In `Level`, store `var respawn_point: Vector2 = player.global_position` in `_ready()`, connect each checkpoint in the `checkpoints` group to set it, and replace the reload in `_on_player_died()` with a respawn: move the player to `respawn_point`, reset `velocity`, health and the sprite’s `rotation` and `modulate`, and call `set_physics_process(true)`. The `KillZone` must call the level’s respawn instead of reloading. Decide what else resets: collected coins normally stay collected (they are freed), the timer keeps running, defeated slimes stay defeated. If you want enemies back, reloading is simpler than resetting them one by one.
2. In `Level._on_goal_reached()`, compute `var all_coins := coins_collected == coins_total` and pass it to `show_results()`, which shows “All coins!” when true. In `SaveManager`, add `var all_coins_levels: Array[String] = []`, append `level_id` (if not already present) in `record_level_complete()` when the flag is true, and save and load it as another field. Saves without the field load with the default empty array, so no version change is strictly needed, though raising the version documents the change.
3. Use the player’s own invincibility end as the trigger. Add `signal invincibility_ended` to the player and emit it after `_invincible = false`. In `spikes.gd`:

```gdscript
extends Area2D

@export var damage: int = 1


func _ready() -> void:
	body_entered.connect(_hurt)


func _hurt(body: Node2D) -> void:
	var player := body as Player
	if player == null:
		return
	player.take_damage(damage, global_position)
	if not player.invincibility_ended.is_connected(_on_invincibility_ended):
		player.invincibility_ended.connect(_on_invincibility_ended.bind(player))


func _on_invincibility_ended(player: Player) -> void:
	if overlaps_body(player):
		_hurt(player)
```

4. A `LevelSelect` panel with a `VBoxContainer`. Build buttons from a constant list of level paths:

```gdscript
extends PanelContainer

const LEVELS: Array[String] = [
	"res://levels/level_1.tscn",
	"res://levels/level_2.tscn",
	"res://levels/level_3.tscn",
]

@onready var list: VBoxContainer = $VBoxContainer


func _ready() -> void:
	for i in LEVELS.size():
		var number := i + 1
		var button := Button.new()
		var level_id := "level_%d" % number
		var best := "best %s" % HUD.format_time(SaveManager.best_times[level_id]) if SaveManager.best_times.has(level_id) else "no time yet"
		button.text = "Level %d   (%s)" % [number, best]
		button.disabled = number > SaveManager.unlocked_level
		button.pressed.connect(get_tree().change_scene_to_file.bind(LEVELS[i]))
		list.add_child(button)
```

5. **Scene > New Inherited Scene** from `slime.tscn`, save as `hopping_slime.tscn`, and replace its script with one that extends `Slime`. Add a `Timer` child named `HopTimer` (1.2 s, autostart):

```gdscript
extends Slime

@export var hop_velocity: float = -260.0


func _ready() -> void:
	super()
	$HopTimer.timeout.connect(_on_hop_timer_timeout)


func _on_hop_timer_timeout() -> void:
	if is_on_floor() and not _dead:
		velocity.y = hop_velocity
```

The inherited `_physics_process()` keeps moving it sideways and turning at walls and ledges, and gravity brings it down.

6. A sample answer: (1) sound and music variety, a day; (2) a proper tile set and character art, a week; (3) two more levels with a new mechanic such as moving platforms, a day; (4) controller support checked through every menu, an hour; (5) a settings screen with key remapping, a day. Do (4) first: it is the cheapest and removes a barrier that stops some players from playing at all. Then levels, because content is what players finish the game for.

### Chapter 12

1. The camera looks along its local `-z`. With `basis.z = (0, 0, 1)` it looks along `(0, 0, -1)`, towards world negative z (Godot’s forward). An imported character that follows the glTF convention faces its local `+z`, so the same basis means it faces world positive z, towards a camera at the default position. That is why the third-person controller in Chapter 13 computes the model’s angle with `atan2(direction.x, direction.z)`.
2. Add to `diorama.gd`:

```gdscript
# Fragment: additions to diorama.gd
const DAY_LENGTH: float = 60.0

@onready var sun: DirectionalLight3D = $Sun


func _process(delta: float) -> void:
	sun.rotate_x(TAU / DAY_LENGTH * delta)
	# The light points along the sun's -z; it is above the horizon when that points down.
	var height := -sun.global_basis.z.y
	sun.light_energy = clampf(height * 4.0, 0.0, 1.0)
```

`-global_basis.z` is the direction the light travels; its `y` component is negative when the light shines downward, meaning the sun is above the horizon. The `clampf()` fades the light over the last part of the sunset instead of switching it off. Turning the `ProceduralSkyMaterial` darker at night, or tweening the environment’s ambient energy, finishes the effect.

3. Keep a target and tween the real distance towards it:

```gdscript
# Fragment: in camera_rig.gd, replacing the wheel branches
var _target_distance: float = 8.0
var _zoom_tween: Tween


func _zoom_to(value: float) -> void:
	_target_distance = clampf(value, min_distance, max_distance)
	if _zoom_tween:
		_zoom_tween.kill()
	_zoom_tween = create_tween()
	_zoom_tween.tween_property(self, "distance", _target_distance, 0.2).set_ease(Tween.EASE_OUT)
```

The wheel branches call `_zoom_to(_target_distance - 1.0)` and `_zoom_to(_target_distance + 1.0)`. Killing the previous tween stops two tweens fighting when the wheel turns quickly.

4. Add a `Label` named `PickLabel` under a `CanvasLayer` in the diorama, and remember the picked object:

```gdscript
# Fragment: additions to diorama.gd
var _picked: Node3D

@onready var pick_label: Label = $CanvasLayer/PickLabel
@onready var camera: Camera3D = $CameraRig/Camera3D


func _on_object_picked(object: Node3D) -> void:
	_picked = object
	pick_label.text = object.name


func _process(_delta: float) -> void:
	if _picked == null or camera.is_position_behind(_picked.global_position):
		pick_label.hide()
		return
	pick_label.show()
	var screen := camera.unproject_position(_picked.global_position + Vector3.UP * 1.2)
	pick_label.position = screen - pick_label.size / 2.0
```

The label is placed in `_process()` because the camera rig also moves in `_process()`, so the two stay in step. (If you also did exercise 2, put both bodies in one `_process()`.) Hiding the label when the point is behind the camera matters, because `unproject_position()` still returns a screen position for points behind it.

5. A `CSGCombiner3D` with **Use Collision** on, holding a `CSGBox3D` of 8 × 4 × 8 with **Flip Faces** on (so you see the inside), and a second `CSGBox3D` with **Operation: Subtraction** of 1.2 × 2.2 × 1 placed in one wall for the doorway. Add an `OmniLight3D` inside and a `VoxelGI` whose extents cover the room, then select the `VoxelGI` and click **Bake**. CSG nodes are geometry instances whose **GI Mode** defaults to **Static**, so they are included in the bake. Without GI the walls not facing the light are black apart from ambient light; with it, light bounces off the floor and walls and fills the room with soft, coloured light. VoxelGI needs the Forward+ renderer.
6. Picking casts a ray into the physics world, which contains only collision shapes. Meshes are drawn by the rendering server, which the ray never sees, so a mesh with no `CollisionShape3D` under a physics body is invisible to the pick.

### Chapter 13

1. Restructure the player:

```text
Player (CharacterBody3D)
├── CollisionShape3D
├── Model (Node3D)              hide it, or keep it for the shadow
└── Head (Node3D)               position y 1.6
    └── Camera3D
```

```gdscript
# Fragment: replaces the mouse code and movement direction in player.gd
@onready var head: Node3D = $Head


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * mouse_sensitivity)
		head.rotate_x(-event.relative.y * mouse_sensitivity)
		head.rotation.x = clampf(head.rotation.x, deg_to_rad(-85.0), deg_to_rad(85.0))
```

In `_physics_process()`, compute the direction from the body: `var direction := global_basis * Vector3(input_dir.x, 0.0, input_dir.y)` and delete the code that rotates the model. In first person, turning the body is right, because the camera should turn with it.

2. Additions:

```gdscript
# Fragment: additions to player.gd
var _fov_tween: Tween
var _sprinting: bool = false

@onready var camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D


func _update_sprint() -> void:
	var sprinting := Input.is_action_pressed("sprint")
	if sprinting == _sprinting:
		return
	_sprinting = sprinting
	move_speed = 10.0 if sprinting else 6.0
	if _fov_tween:
		_fov_tween.kill()
	_fov_tween = create_tween()
	_fov_tween.tween_property(camera, "fov", 85.0 if sprinting else 75.0, 0.25)
```

Call it at the top of `_physics_process()`. The tween starts only when the state changes, not every frame.

3. After `move_and_slide()`:

```gdscript
# Fragment: in player.gd _physics_process(), after move_and_slide()
for i in get_slide_collision_count():
	var collision := get_slide_collision(i)
	var ball := collision.get_collider() as RigidBody3D
	if ball != null and direction.length() > 0.1:
		ball.apply_central_impulse(direction.normalized() * 4.0 + Vector3.UP * 1.5)
```

Give the ball a mass of about 0.5 and a `PhysicsMaterial` with some bounce. A small upward part makes the kick lift the ball rather than just push it.

4. Add to `chaser.gd`, and only update `agent.target_position` while `_chasing` is true:

```gdscript
# Fragment: additions to chaser.gd
const EYE_HEIGHT: float = 1.5
const GIVE_UP_TIME: float = 5.0

var _chasing: bool = false
var _time_since_seen: float = 0.0


func _can_see_target() -> bool:
	var space := get_world_3d().direct_space_state
	var from := global_position + Vector3.UP * EYE_HEIGHT
	var to := target.global_position + Vector3.UP * EYE_HEIGHT
	var query := PhysicsRayQueryParameters3D.create(from, to)
	query.exclude = [get_rid()]
	var hit := space.intersect_ray(query)
	return not hit.is_empty() and hit.collider == target


func _update_sight(delta: float) -> void:
	if _can_see_target():
		_chasing = true
		_time_since_seen = 0.0
	elif _chasing:
		_time_since_seen += delta
		if _time_since_seen >= GIVE_UP_TIME:
			_chasing = false
```

The ray’s default mask is all layers, so it hits the player on layer 2 and walls on layer 1. Call `_update_sight(delta)` in `_physics_process()`.

5. Tick **Avoidance Enabled** on each `NavigationAgent3D` and set its radius. Instead of setting `velocity` directly, pass the wanted velocity to `agent.velocity` (the property that `set_velocity()` sets) and connect the agent’s `velocity_computed(safe_velocity)` signal; in the handler, copy the safe velocity’s x and z into `velocity` and call `move_and_slide()`. Avoidance runs on the navigation server, which compares all agents and returns adjusted velocities that steer them apart; it can only do that if it receives the wanted velocity first and hands back the safe one.
6. The `CameraPivot` is a child of the body. Rotating the body would rotate the camera with it, and because movement is computed relative to the camera, every turn would change the direction “forward” means: holding a diagonal would make the player spin in circles. Rotating only the model turns the visible character while leaving the camera, and the controls, where the player put them.

### Chapter 14

1. A greyscale shader:

```glsl
shader_type canvas_item;

uniform float amount : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec4 color = texture(TEXTURE, UV) * COLOR;
	float grey = dot(color.rgb, vec3(0.299, 0.587, 0.114));
	COLOR = vec4(mix(color.rgb, vec3(grey), amount), color.a);
}
```

(Reading `COLOR` directly also works in `canvas_item` shaders, where it already holds the texture colour times the modulate; sampling `TEXTURE` makes the step explicit.)

2. The shader already has `uniform float speed`. Change it to `instance uniform float speed = 2.0;` (per-instance uniforms work in both `canvas_item` and `spatial` shaders), and each plant can set its own value with `set_instance_shader_parameter("speed", randf_range(1.5, 3.0))`. With an ordinary `uniform`, the value belongs to the `ShaderMaterial` resource, and every plant using that material shares it: changing it once changes all of them. To use ordinary uniforms per plant, give each plant its own material with **Local to Scene** or `material.duplicate()`.
3. In `chaser.gd`, give the mesh a `ShaderMaterial` using the dissolve shader (as its **Material Override**), then:

```gdscript
# Fragment: additions to chaser.gd
@onready var mesh: MeshInstance3D = $MeshInstance3D


func defeat() -> void:
	set_physics_process(false)
	$CollisionShape3D.set_deferred("disabled", true)
	var material := mesh.material_override.duplicate() as ShaderMaterial
	mesh.material_override = material
	var tween := create_tween()
	tween.tween_property(material, "shader_parameter/dissolve_amount", 1.0, 0.8)
	tween.tween_callback(queue_free)
```

Duplicating the material stops every chaser dissolving at once.

4. Add a `GPUParticles2D` named `Dust` at the player’s feet with **One Shot** on, **Emitting** off, **Explosiveness** 0.9, about 12 particles, a lifetime of 0.4 seconds and a `ParticleProcessMaterial` with a sideways spread, slight upward velocity and gravity. In `player.gd`’s `_ready()`: `landed.connect($Dust.restart)`. `restart()` starts a one-shot emitter again from the beginning.
5. Open **Debugger > Profiler**, click **Start**, play a level, stop, and sort by self time. A typical result is that `Player._physics_process`, `Level._process` and `HUD.set_time` are at the top, each well under a tenth of a millisecond. At 60 frames per second the frame budget is about 16.7 ms, so none is worth optimising: even removing all three would save under 1 percent of the budget. Optimise only what the profiler shows taking a real share of the frame.
6. (1) Reproduce it: add a temporary test that kills the player in the coin’s `body_entered`, or place a coin over spikes, until it happens reliably. (2) Run it from the editor, where the debugger shows the GDScript call stack; if it only happens in an exported build, turn on **Project Settings > Debug > Settings > GDScript > Always Track Call Stacks** so the log includes a backtrace. (3) Read the error in the **Debugger > Errors** tab and the stack trace in **Stack Frames**; click through to the line. (4) Set a breakpoint on that line or on `_on_coin_collected()` and `_on_player_died()`, inspect the variables, and step through. (5) Form a hypothesis (for example, `reload_current_scene()` frees the level while a coin’s tween callback or signal still refers to it), fix it, typically with deferred calls or `is_instance_valid()` checks, and (6) confirm the reproduction no longer crashes.

### Chapter 15

1. Additions to `player.gd`, plus a `dash` action on Shift and a `%DashLabel` in the HUD:

```gdscript
# Fragment: additions to player.gd
signal dash_cooldown_changed(remaining: float)

@export var dash_speed: float = 18.0
@export var dash_cooldown: float = 2.0

var _dash_remaining: float = 0.0


func _update_dash(delta: float, direction: Vector3) -> void:
	if _dash_remaining > 0.0:
		_dash_remaining = maxf(_dash_remaining - delta, 0.0)
		dash_cooldown_changed.emit(_dash_remaining)
	if Input.is_action_just_pressed("dash") and _dash_remaining == 0.0:
		var dash_direction := direction if direction.length() > 0.1 else model.global_basis.z
		dash_direction.y = 0.0
		var burst := dash_direction.normalized() * dash_speed
		velocity.x = burst.x
		velocity.z = burst.z
		_dash_remaining = dash_cooldown
```

Call `_update_dash(delta, direction)` after the acceleration lines in `_physics_process()`; the acceleration pulls the speed back down over the next frames. Connect `dash_cooldown_changed` in the game script to a HUD function that shows “Dash ready” at 0 and the seconds left otherwise.

2. The multiplier must live in the game script, because chasers come and go and a new chaser knows nothing about the score:

```gdscript
# Fragment: additions to orb_rush.gd
const CHASER_BASE_SPEED: float = 3.5

var chaser_speed_multiplier: float = 1.0


func _apply_chaser_speed(chaser: Chaser) -> void:
	chaser.speed = CHASER_BASE_SPEED * chaser_speed_multiplier
```

In `_on_orb_collected()`, add `chaser_speed_multiplier = minf(chaser_speed_multiplier + 0.05, 1.5)` and apply it to every child of `chasers`; in `_spawn_chaser()`, call `_apply_chaser_speed(chaser)` before adding it.

3. A `heart.tscn` `Area3D` (mask 2) like the orb, emitting `collected`. In the game script, a second `Timer` with a wait time of 30 seconds spawns one at `_random_point_away_from_player()` if none exists. On collection call a new player function:

```gdscript
# Fragment: additions to player.gd
func heal(amount: int) -> void:
	if health == 0:
		return
	health = mini(health + amount, max_health)
	health_changed.emit(health, max_health)
```

4. Replace the single high score with an array:

```gdscript
# Fragment: replaces the high score functions in orb_rush.gd
var top_scores: Array[int] = []


func _record_score(new_score: int) -> void:
	top_scores.append(new_score)
	top_scores.sort()
	top_scores.reverse()
	top_scores.resize(mini(top_scores.size(), 5))
	var config := ConfigFile.new()
	config.set_value("scores", "top", top_scores)
	config.save(SAVE_PATH)


func _load_top_scores() -> void:
	var config := ConfigFile.new()
	if config.load(SAVE_PATH) != OK:
		return
	top_scores.clear()
	for value in config.get_value("scores", "top", []):
		top_scores.append(int(value))
```

Show the list on the game-over panel by joining the entries into the label’s text. `high_score` becomes `top_scores[0]` when the list is not empty.

5. Add an `AudioStreamPlayer3D` named `Growl` to `chaser.tscn` with a looping growl stream and **Autoplay** on. Set **Max Distance** to 15 so it is silent beyond 15 metres, and raise **Unit Size** (to around 3 or 4) so it stays audible near that limit instead of fading to almost nothing long before it. Keep the default inverse-distance attenuation, and add slight pitch variation per chaser in `_ready()` so several growls do not sound identical.
6. **Reloading** (Orb Rush) guarantees a clean start: every node, timer and variable is rebuilt from the scene file, so no state from the last run can leak into the next. **Pausing** (Sky Hopper) keeps the finished level visible behind the results screen and preserves state you may want, such as the time and coins, without saving and reloading it.

### Chapter 16

1. **Project > Export**, choose your platform preset, and export twice, once with **Export With Debug** ticked. The debug build is larger (often by tens of megabytes on desktop) because it uses the debug export template, which includes debugging and profiling support, extra error checks and remote-debugger code, and is less optimised; the release template removes these. Ship only release builds.
2. In the second preset’s **Features** tab, add `demo` to **Custom**. In `Level._on_goal_reached()`, after recording the result, check the tag:

```gdscript
# Fragment: in level.gd _on_goal_reached(), after record_level_complete()
if OS.has_feature("demo") and level_number == 1:
	get_tree().change_scene_to_file("res://ui/demo_end.tscn")
	return
```

Put it before the line that pauses the tree, so the next scene does not start paused. `demo_end.tscn` thanks the player and links to the store page.

3. In **Project Settings** (with **Advanced Settings** on), select **Rendering > Scaling 3D > Scale**, choose `mobile` in the feature override drop-down at the top of the panel and click **Add**. A new `scale.mobile` entry appears; set it to `0.75`. On desktop the base value applies; on any export with the `mobile` feature the override wins.
4. A Linux or macOS shell script (a Windows batch file follows the same pattern):

```bash
#!/bin/sh
set -e
GODOT=godot
OUT="build/$(date +%Y-%m-%d)"
mkdir -p "$OUT/windows" "$OUT/linux" "$OUT/macos" "$OUT/web"
"$GODOT" --headless --export-release "Windows Desktop" "$OUT/windows/SkyHopper.exe"
"$GODOT" --headless --export-release "Linux" "$OUT/linux/SkyHopper.x86_64"
"$GODOT" --headless --export-release "macOS" "$OUT/macos/SkyHopper.zip"
"$GODOT" --headless --export-release "Web" "$OUT/web/index.html"
```

Run it from the project folder. The preset names must match those in `export_presets.cfg`.

5. A **Downloadable** project, with Windows, macOS and Linux builds uploaded (by hand or with butler) and marked with their platforms. Orb Rush uses the Forward+ renderer, which needs Vulkan, Direct3D 12 or Metal; browsers offer WebGL 2, which only the Compatibility renderer supports. To make an HTML version you would switch the project, or a web-specific override, to Compatibility and check how the lighting, glow and SSAO change.
6. Godot’s MIT licence text and copyright notice (from `Engine.get_license_text()` or the Godot website), plus the notices for the third-party libraries included in the engine (`Engine.get_copyright_info()` and `Engine.get_license_info()` list them). For assets: Kenney’s assets are CC0 and need no credit, though crediting is a courtesy; any freesound or other CC BY sounds need the author’s name, the work’s title, a link and the licence. Poly Haven assets are CC0. Add your own name, any fonts with their licences (often the SIL Open Font License, whose notice must be included), and the music’s composer and licence.

## Appendix C: Glossary

**Anchor.** The point of a `Control`’s parent rectangle, from 0 to 1 on each axis, that each edge of the control is measured from. Anchor presets such as **Full Rect** set all four at once.

**AnimatableBody.** A physics body (`AnimatableBody2D`, `AnimatableBody3D`) moved by code or animation rather than by physics, which still pushes and carries characters correctly. Used for moving platforms.

**Atlas.** One texture holding many images, such as the tiles of a tile set or the frames of an animation.

**Autoload.** A scene or script that Godot adds to the root of the tree when the game starts and keeps across scene changes, reachable everywhere by its name. Godot’s version of a singleton.

**Await.** The GDScript keyword that pauses a function until a signal is emitted or another coroutine finishes, then resumes it.

**Basis.** The rotation and scale part of a 3D transform: three vectors giving the directions of the local x, y and z axes.

**Bus.** A channel in the audio mixer through which sounds pass, with its own volume and effects. Every project has a **Master** bus.

**Callable.** A value that refers to a function, so it can be stored, passed and called later, as in `button.pressed.connect(_on_pressed)`.

**CanvasItem.** The base class of everything drawn in 2D: `Node2D` and `Control` both inherit from it.

**CanvasLayer.** A node that draws its children on a separate 2D layer, unaffected by the main camera. Used for HUDs and menus.

**CharacterBody.** A physics body (`CharacterBody2D`, `CharacterBody3D`) moved by your code through `move_and_slide()`, which handles sliding along walls and floors.

**Collision layer and mask.** The layers an object is on, and the layers it detects. Two objects interact when one’s mask includes the other’s layer.

**Compatibility renderer.** Godot’s OpenGL-based renderer, needed for web exports and very old hardware.

**Container.** A `Control` that positions and sizes its children automatically, such as `VBoxContainer` or `MarginContainer`.

**Coroutine.** A function that uses `await`, so it can pause and resume across frames.

**Coyote time.** A short grace period after leaving a ledge during which a jump still works.

**CSG.** Constructive solid geometry: nodes that combine simple 3D shapes by union, subtraction and intersection, useful for prototyping levels.

**Delta.** The time in seconds since the previous call of `_process()` or `_physics_process()`. Multiplying speeds by it makes movement independent of frame rate.

**Deferred call.** A call queued to run at the end of the current frame, with `call_deferred()` or `set_deferred()`, used when changing something immediately is unsafe, such as physics state inside a physics callback.

**Editor script.** A script extending `EditorScript` that runs once in the editor with **File > Run**, handy for experiments and tools.

**Export (variable).** A script variable marked `@export`, shown and editable in the Inspector and saved with the scene.

**Export (project).** Building a playable game for a platform from the project, using export templates and an export preset.

**Export template.** A prebuilt copy of the Godot engine without the editor, for one platform, into which your project is packed when you export.

**Feature tag.** A label describing the platform or build (`windows`, `web`, `mobile`, `debug`, or your own such as `demo`), tested with `OS.has_feature()` and usable to override project settings.

**Forward+.** Godot’s most capable renderer, for desktop 3D, with clustered lighting and advanced effects such as SDFGI and VoxelGI. It needs Vulkan, Direct3D 12 or Metal.

**Fragment shader.** The part of a shader that runs for every pixel drawn, deciding its colour.

**GDExtension.** Godot’s system for adding native code, written in C++, Rust or other languages, as libraries the engine loads without recompiling it.

**GDScript.** Godot’s built-in scripting language, designed for the engine, with optional static typing.

**glTF.** An open 3D file format (`.gltf`, `.glb`) and Godot’s preferred format for importing models, materials and animations.

**Group.** A named tag that any number of nodes can belong to, used to find or call them together.

**Inherited scene.** A scene based on another scene, which keeps its structure and can override properties and add nodes.

**Input action.** A named input, such as `jump`, mapped to one or more keys, buttons or axes in the input map, so code never refers to physical keys.

**Instance (scene).** A copy of a scene placed in another scene or created with `instantiate()`.

**Jolt.** The physics engine Godot uses by default for new 3D projects since 4.6.

**Jump buffering.** Remembering a jump press for a short time before landing so that it still triggers on landing.

**Material.** A resource that describes how a surface is drawn: colour, roughness, metallic, textures, or a custom shader.

**Navigation mesh.** A simplified mesh of the walkable surfaces in a level, baked from its geometry and used to find paths.

**Node.** The basic building block of a Godot game. Every object in a scene is a node of some type, arranged in a tree.

**NodePath.** A path through the scene tree from one node to another, such as `"../HUD/ScoreLabel"`.

**Object picking.** Detecting which physics object is under the mouse, using ray casts or the built-in picking of areas and bodies.

**PackedScene.** The resource type of a saved scene, which can be instantiated many times.

**Physics process.** The fixed-rate update, `_physics_process()`, 60 times a second by default, where movement and physics code belongs.

**Process mode.** A node’s setting that decides whether it runs when the game is paused.

**Profiler.** The debugger tab that measures how long each function and engine system takes per frame.

**RefCounted.** The base class for objects freed automatically when no variable refers to them any more. `Resource` inherits from it.

**Resource.** A data object that can be saved as a file (`.tres` or `.res`) and shared: textures, sounds, materials, scenes and your own custom data types.

**RigidBody.** A physics body (`RigidBody2D`, `RigidBody3D`) moved by the physics engine through forces, impulses and gravity.

**Scene.** A saved tree of nodes that can be run on its own or instanced inside other scenes.

**Scene tree.** The tree of all nodes currently in the running game, managed by `SceneTree`.

**Shader.** A small program that runs on the graphics card to position vertices and colour pixels.

**Signal.** A message a node emits when something happens, which any number of functions can connect to.

**SpringArm3D.** A node that keeps its children at a set distance along a ray, pulling them in when something is in the way; used to stop third-person cameras going through walls.

**Static typing.** Declaring the types of variables, parameters and return values, so the editor can catch mistakes early and GDScript can run faster.

**StyleBox.** A resource that draws the background of a `Control`, such as a flat colour with borders and rounded corners.

**Theme.** A resource holding the styles, fonts, colours and sizes used by controls, applied to a branch of the tree or the whole project.

**TileMapLayer.** The node that draws one layer of a grid of tiles from a `TileSet`, with optional collision, navigation and custom data per tile.

**TileSet.** The resource describing the tiles a `TileMapLayer` can use: their textures, shapes and properties.

**Transform.** The position, rotation and scale of a node, relative to its parent (`transform`) or to the world (`global_transform`).

**Tween.** An object that animates a property from its current value to a target over time, created with `create_tween()`.

**Uniform.** A shader variable set from outside the shader, such as from the Inspector or GDScript.

**`user://`.** The writable folder for a game’s saves and settings, in an operating-system-specific location.

**`res://`.** The project folder. Read-only in exported games.

**Vertex shader.** The part of a shader that runs for every vertex, deciding where it is drawn.

**Viewport.** A surface the engine renders into. The game window is the root viewport; `SubViewport` nodes render to textures.

**VoxelGI.** A global illumination node that bakes a voxel representation of nearby geometry so light bounces off surfaces in real time, in the Forward+ renderer.

## Appendix D: References and further reading

The facts in this book were checked against the sources below in December 2026, for Godot 4.8. The documentation links point to the **stable** branch, which follows the newest stable release; if you are on an older version, switch the version selector at the bottom left of any documentation page.

### D.1 Godot releases

- Godot Engine, *Godot 4.8* release page (December 2026): https://godotengine.org/releases/4.8/
- Godot Engine, *Godot 4.7* release page (June 2026): https://godotengine.org/releases/4.7/
- Godot Engine, *Godot 4.6* release page (January 2026): https://godotengine.org/releases/4.6/
- Godot Engine, *Godot 4.5* release page (September 2025): https://godotengine.org/releases/4.5/
- Godot Engine, release announcements: https://godotengine.org/news/
- Godot Engine, downloads: https://godotengine.org/download

### D.2 Official documentation used in this book

Getting started and scripting:

- *Your first 2D game*: https://docs.godotengine.org/en/stable/getting_started/first_2d_game/index.html
- *Your first 3D game*: https://docs.godotengine.org/en/stable/getting_started/first_3d_game/index.html
- *GDScript reference*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html
- *Static typing in GDScript*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/static_typing.html
- *GDScript exported properties*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_exports.html
- *GDScript style guide*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html
- *Using signals*: https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html
- *Singletons (Autoload)*: https://docs.godotengine.org/en/stable/tutorials/scripting/singletons_autoload.html
- *Idle and physics processing*: https://docs.godotengine.org/en/stable/tutorials/scripting/idle_and_physics_processing.html
- *Using InputEvent*: https://docs.godotengine.org/en/stable/tutorials/inputs/inputevent.html
- *Resources*: https://docs.godotengine.org/en/stable/tutorials/scripting/resources.html

2D, 3D and physics:

- *Using TileMaps*: https://docs.godotengine.org/en/stable/tutorials/2d/using_tilemaps.html
- *Using CharacterBody2D/3D*: https://docs.godotengine.org/en/stable/tutorials/physics/using_character_body_2d.html
- *Ray-casting*: https://docs.godotengine.org/en/stable/tutorials/physics/ray-casting.html
- *Using Jolt Physics*: https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html
- *Standard Material 3D and ORM Material 3D*: https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html
- *Using Voxel global illumination*: https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_voxel_gi.html
- *3D navigation overview*: https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_introduction_3d.html

Interface, audio and data:

- *Using Containers*: https://docs.godotengine.org/en/stable/tutorials/ui/gui_containers.html
- *Audio buses*: https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html
- *Saving games*: https://docs.godotengine.org/en/stable/tutorials/io/saving_games.html
- *File paths in Godot projects*: https://docs.godotengine.org/en/stable/tutorials/io/data_paths.html

Shaders, performance and debugging:

- *Your first 2D shader*: https://docs.godotengine.org/en/stable/tutorials/shaders/your_first_shader/your_first_2d_shader.html
- *Shading language*: https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shading_language.html
- *General optimization tips*: https://docs.godotengine.org/en/stable/tutorials/performance/general_optimization.html
- *Overview of debugging tools*: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/overview_of_debugging_tools.html
- *The Profiler*: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html

Exporting and licences:

- *Exporting projects*: https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html
- *Exporting for the Web*: https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html
- *Exporting for Android*: https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html
- *Feature tags*: https://docs.godotengine.org/en/stable/tutorials/export/feature_tags.html
- *Command line tutorial*: https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html
- *Complying with licenses*: https://docs.godotengine.org/en/stable/about/complying_with_licenses.html
- *System requirements*: https://docs.godotengine.org/en/stable/about/system_requirements.html

The built-in class reference (press F1 in the editor) is the same text as the online class pages, matched to your installed version.

### D.3 Publishing

- Valve, *Steam Direct Fee* (Steamworks documentation): https://partner.steamgames.com/doc/gettingstarted/appfee
- itch.io, *Pushing builds with butler*: https://itch.io/docs/butler/pushing.html
- GodotSteam, a community extension giving Godot access to the Steamworks API: https://godotsteam.com/

### D.4 Free assets

Check each asset’s own licence page before use; licences can differ between packs on the same site.

- Kenney (CC0 game art and audio): https://kenney.nl/assets
- Poly Haven (CC0 models, textures and HDRIs): https://polyhaven.com/
- Freesound (sound effects under various Creative Commons licences): https://freesound.org/

### D.5 Tools

- godot-gdscript-toolkit (`gdtoolkit`), the parser, linter and formatter used to check this book’s GDScript listings: https://github.com/Scony/godot-gdscript-toolkit
- Godot documentation source, used to check API names and signatures against the 4.8 class reference: https://github.com/godotengine/godot-docs

### D.6 Elsewhere in this library

- The game programming fundamentals book (Python and pygame) covers game loops, vectors, collision and state machines without an engine, and is the best background for Chapters 6 and 8.
- The browser 3D book (three.js) covers the 3D maths and rendering ideas of Chapters 12 to 14 from a web developer’s angle.
- The Unity and C# book is the natural comparison if you want to see how another engine handles scenes, components and physics.
- The game AI book goes much further than the chaser in Chapters 13 and 15: steering, behaviour trees, utility AI, planning and learning agents.
- The Python fundamentals and data structures and algorithms books are useful if you are new to programming or want to understand the grids, queues and graphs behind path-finding.
