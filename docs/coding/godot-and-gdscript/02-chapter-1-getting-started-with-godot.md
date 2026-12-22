# Chapter 1: Getting started with Godot


This chapter gets Godot installed, creates your first project, tours the editor and ends with a running scene that has a script in it. Nothing here is hard, but the vocabulary (project, scene, node, inspector, `res://`) is used on every page that follows.

## 1.1 What a game engine gives you

A game needs the same machinery whatever it is about: a loop that runs many times a second, a way to draw images and 3D models, sound, input from keyboards and controllers, collision and physics, user interface widgets, a way to load files, and a way to package everything for each platform. A **game engine** provides all of that, plus an **editor** where you arrange the pieces visually.

Godot’s version of that machinery has four parts you will meet constantly:

1. **Nodes**, small objects that each do one job: draw a sprite, play a sound, detect a collision, show a label.
2. **Scenes**, trees of nodes saved to a file, which you can reuse like building blocks.
3. **Scripts**, written in GDScript, which give nodes behaviour.
4. **Resources**, data objects such as textures, sounds, materials and your own data types, which nodes use.

Chapter 2 covers nodes and scenes properly. For now it is enough to know that everything in a Godot game is a node, and nodes live in a tree.

## 1.2 Installing Godot

Download Godot from the official site, [godotengine.org/download](https://godotengine.org/download). You will see two builds for your operating system:

- **Godot Engine** (the standard build), which supports GDScript. Use this one with this book.
- **Godot Engine (.NET)**, which adds C# support and needs the .NET SDK installed. As of 4.8 it needs .NET 10. You do not need it here.

Godot needs no installer. On Windows and Linux you unzip the download and run the executable; on macOS you drag the app into Applications. Godot is also available through Steam and itch.io, and through package managers such as Scoop, Homebrew and Flathub, but the official download is the reference version.

The official minimum hardware is modest: almost any processor from the last decade, 4 GB of RAM, 200 MB of disk, and integrated graphics with full Vulkan 1.0 support (or OpenGL 3.3 for the Compatibility renderer). Integrated graphics on most laptops is enough for everything in this book.

## 1.3 The Project Manager and your first project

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

## 1.4 A tour of the editor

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

## 1.5 How a project is stored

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

## 1.6 Worked example: your first scene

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

## 1.7 Getting help

Three sources answer nearly every question:

1. **The built-in class reference** (F1). Every node, method and property, with descriptions and often examples.
2. **The official manual** at [docs.godotengine.org](https://docs.godotengine.org/en/stable/). Its *Getting Started* section includes two complete tutorial games, *Dodge the Creeps* (2D) and *Squash the Creeps* (3D), which make a good companion to this book.
3. **The community**: the official forum at forum.godotengine.org, and the community pages linked from godotengine.org. Search before you ask, and say which Godot version you use when you do.

When you ask for help, include the exact error from the Debugger panel, the script, and the scene tree. Most problems are visible in those three things.

## Common mistakes

- **Following a Godot 3 tutorial.** Godot 3 code uses different node names and syntax. Check the version of every tutorial.
- **Moving files outside Godot.** Moving or renaming files in your operating system can break references. Use the FileSystem dock.
- **Committing the `.godot/` folder.** It is a cache, it is large, and it causes merge conflicts.
- **Forgetting to save before running.** Godot saves open scenes when you run, but unsaved new scenes need a file name first.
- **Forgetting `delta`.** Movement that does not multiply by `delta` runs faster on faster computers.

## Summary

- Godot is a free, MIT-licensed engine whose games are built from nodes arranged in scenes, given behaviour by scripts and fed data by resources.
- A project is a folder with `project.godot`; inside the game it is `res://`.
- Choose the renderer by target: Compatibility for web and most 2D, Forward+ for desktop 3D, Mobile for phones and VR.
- F5 runs the project, F6 runs the current scene, F8 stops (Cmd+B, Cmd+R and Cmd+. on macOS).
- `_process(delta)` runs every frame; multiply speeds by `delta`.

## Exercises

1. Change the spinning logo so that it spins anticlockwise at half the speed, without editing the script.
2. Add a second `Sprite2D` with the same texture and script, placed at `(300, 324)`, and give it a different spin speed. What does this show about scripts and nodes?
3. Modify the script so that the logo also slowly grows, increasing its `scale` by 10 percent of its original size every second.
4. Find, in the built-in class reference, the `Sprite2D` property that mirrors the image horizontally. What is it called, and what type is it?
5. You are making a 2D puzzle game that you want to publish on the web and on old laptops. Which renderer should you choose, and why?
