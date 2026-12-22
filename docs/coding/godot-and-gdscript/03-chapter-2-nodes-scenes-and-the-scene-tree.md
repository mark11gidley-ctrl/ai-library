# Chapter 2: Nodes, scenes and the scene tree


Godot’s central idea is that a game is a tree of small, single-purpose nodes, and that any branch of that tree can be saved as a scene and reused. This chapter explains nodes, how they form a tree, the order in which Godot calls their functions, how scripts find other nodes, and how to create and destroy nodes while the game runs.

## 2.1 Nodes

A **node** is an object with a name, a type, properties and, optionally, a script. Each node type does one job. A `Sprite2D` draws an image. A `Timer` counts down and announces when it reaches zero. An `AudioStreamPlayer` plays a sound. A `CollisionShape2D` gives a physics body its shape.

Node types form an inheritance hierarchy. Every node type extends `Node`, and three branches cover nearly everything you will use:

| Branch | Base type | Used for | Examples |
| --- | --- | --- | --- |
| 2D | `Node2D` | Anything positioned in a 2D world | `Sprite2D`, `CharacterBody2D`, `Camera2D`, `TileMapLayer` |
| 3D | `Node3D` | Anything positioned in a 3D world | `MeshInstance3D`, `CharacterBody3D`, `Camera3D`, `DirectionalLight3D` |
| UI | `Control` | User interface laid out in rectangles | `Label`, `Button`, `VBoxContainer`, `TextureRect` |
| None | `Node` | Logic with no position | `Timer`, `AudioStreamPlayer`, `AnimationPlayer`, `HTTPRequest` |

Inheritance means that a `CharacterBody2D` has everything a `Node2D` has (a `position`, `rotation`, `scale`), plus everything specific to physics bodies. The Inspector shows these inherited properties in sections, one per class in the chain, which is a quick way to see what a node can do.

## 2.2 The scene tree

While your game runs, every active node sits in one tree called the **scene tree**. Its root is a `Window` node that Godot creates. Your main scene is added as a child of the root, and everything else hangs beneath it.

The tree is not only organisation. Three behaviours follow from it:

1. **Transforms are inherited.** A child’s position, rotation and scale are relative to its parent. Move a `Player` node and its sprite, collision shape and camera move with it.
2. **Drawing order follows the tree.** In 2D, Godot draws nodes in tree order from top to bottom, so later siblings appear in front of earlier ones and children appear in front of their parent. The `z_index` property overrides this when you need it.
3. **Lifetimes are shared.** Removing or freeing a node removes or frees all its children too.

## 2.3 Scenes

A **scene** is a tree of nodes saved to a `.tscn` file. A scene can be the whole level, or it can be one small thing: a coin, a bullet, an enemy, a health bar. Any scene can be placed inside another scene as a single node. This is called **instancing**, and an instanced scene shows a clapperboard icon in the Scene dock.

Think of a scene as a blueprint and each instance as a copy built from it. Change the coin scene, and every coin in every level changes. Change one instance’s properties in the Inspector, and only that coin changes; Godot shows a revert arrow beside the overridden property.

Two editor features help when you work with instances:

- **Editable Children** (right-click an instance) shows the instance’s internal nodes so you can tweak them in this one copy. Use it sparingly; it couples the outer scene to the inner scene’s structure.
- **New Inherited Scene** (Scene menu) creates a scene that extends another one, the scene equivalent of class inheritance. A `goblin_archer.tscn` can inherit from `goblin.tscn` and add a bow.

A good scene is self-contained. It should work when you run it alone with F6, and it should not depend on the exact layout of whatever scene contains it. Section 2.8 and Chapter 5 show how to keep scenes independent.

## 2.4 The node lifecycle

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

## 2.5 Finding other nodes from a script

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

## 2.6 Creating and freeing nodes in code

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

## 2.7 Changing the whole scene

To go from the title screen to the first level, or from one level to the next, ask the tree to swap its current scene:

```gdscript
# Fragment
get_tree().change_scene_to_file("res://levels/level_2.tscn")
```

`change_scene_to_packed()` does the same with a `PackedScene` you already loaded, and `get_tree().reload_current_scene()` restarts the current one, which is the simplest way to implement “try again”. The old scene is freed, so anything you need to keep (the score, settings) must live somewhere else; Chapter 5 introduces autoloads for exactly that.

## 2.8 Worked example: a coin field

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

## Common mistakes

- **Using `$Child` outside `@onready` or `_ready()`.** At the time ordinary member variables are initialised, the node is not in the tree, so the path cannot resolve.
- **Absolute paths such as `/root/Main/Player`.** They break whenever the tree changes. Use unique names, exported node references (Chapter 4), groups or signals.
- **Instancing a scene and forgetting `add_child()`.** The node exists in memory but is not in the tree, so it never appears and its `_ready()` never runs. It also leaks memory unless freed.
- **Calling `free()` during physics or signal callbacks.** Use `queue_free()`.
- **Keeping a reference to a freed node.** Accessing it raises “Attempt to call function on a previously freed instance”. Check with `is_instance_valid()` or clear the variable when the node leaves.

## Summary

- Nodes are single-purpose objects; scenes are saved trees of nodes; instancing places a scene inside another as one node.
- Transforms, drawing order and lifetimes all follow the tree.
- `_enter_tree()` runs parents first; `_ready()` runs children first; `_process()` runs each frame; `_physics_process()` runs each physics tick.
- Reach nodes with `$Path`, `%UniqueName` or helpers, and cache them with `@onready`.
- Create nodes with `new()` or `PackedScene.instantiate()`, add them with `add_child()`, and remove them with `queue_free()`.
- Call down, signal up.

## Exercises

1. A scene has a root `Level`, with children `Player` and `HUD`, and `HUD` has a child `HealthBar`. Write the path a script on `Player` would use to reach `HealthBar`, and explain why the unique-name approach would be better.
2. Predict the full output of the lifecycle script in Section 2.4 if `ChildA` itself has a child named `Grandchild` with the same script.
3. Change the coin spawner so that coins are placed on a regular grid of 5 columns and 4 rows, 150 pixels apart, starting at `(150, 100)`, instead of randomly.
4. Add a `Timer` to the `CoinField` scene in code (not in the editor) that removes one random coin every second until none are left.
5. Why does `preload()` require a constant path while `load()` accepts any string expression?
