# Chapter 4: Typed and structured GDScript


GDScript is **gradually typed**: you can leave types out, or state them everywhere. This chapter makes the case for stating them, then covers the features that give a growing project its structure: classes and inheritance, `class_name`, static members, abstract classes, enums, properties with setters and getters, and exported variables.

## 4.1 Why type your code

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

## 4.2 Typing in practice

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

## 4.3 Classes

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

## 4.4 Enums

An enum gives names to a set of related integer values:

```gdscript
# Fragment
enum State { IDLE, RUN, JUMP, FALL }

var state: State = State.IDLE
```

The values count from 0 unless you assign them (`enum Rarity { COMMON = 1, RARE = 5 }`). A named enum is also a type, as `var state: State` shows, and it is a dictionary at runtime: `State.keys()` returns `["IDLE", "RUN", "JUMP", "FALL"]`, handy for printing. An enum declared in a class with a `class_name` can be used elsewhere as `Player.State.RUN`. Exporting a variable of an enum type shows a dropdown in the Inspector.

## 4.5 Properties: setters and getters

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

## 4.6 Exported variables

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

## 4.7 Annotations at a glance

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

## 4.8 Worked example: a typed weapon hierarchy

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

## 4.9 Style

Godot’s official GDScript style guide keeps code across the community consistent. Its main rules:

- `snake_case` for files, variables, functions and signals; `PascalCase` for `class_name`, nodes and enum names; `CONSTANT_CASE` for constants and enum members.
- Prefix private members with an underscore (`_velocity`, `_update_animation()`). GDScript does not enforce privacy; the underscore is a signal to readers.
- Name signals in the past tense (`died`, `health_changed`) and signal handlers `_on_<node>_<signal>` (`_on_timer_timeout`).
- Keep lines under about 100 characters and use two blank lines between functions.
- Follow the member order shown in Section 3.2.

## Common mistakes

- **`:=` with a `Variant` value.** Godot cannot infer a type from an untyped source. Write the type explicitly.
- **Assigning a plain `Array` to `Array[T]`.** Use `assign()` or build the typed array directly.
- **Expecting a parent script’s `_ready()` to run.** If the child script defines `_ready()`, call `super()` in it.
- **Requiring constructor arguments on a node script.** Scenes instantiate nodes with no arguments; give every `_init()` parameter a default, or avoid `_init()` on nodes.
- **A setter that touches child nodes.** It runs before `_ready()` when the scene loads. Check `is_node_ready()`.
- **Overusing `class_name`.** Every `class_name` is a global name. Give it to types you reuse, not to every script.

## Summary

- Type variables, parameters and return values; let the editor catch mistakes and mark safe lines; enable the **Untyped Declaration** warning to build the habit.
- `as` casts (giving `null` on failure) and `is` tests type.
- `class_name` gives a script a global type; `extends` inherits; `super()` calls the parent; `RefCounted` suits plain objects.
- `static func` and `static var` belong to the class; `@abstract` marks classes and methods that subclasses must complete.
- Enums name integer values and act as types; setters and getters attach code to variables.
- `@export` and its variants expose tuned values in the Inspector, including node references.

## Exercises

1. Rewrite `func heal(target, amount): target.health += amount; return target.health` with full static typing, assuming `target` is a `Player`.
2. Explain why `var data := JSON.parse_string(text)` reports an error while `var data: Variant = JSON.parse_string(text)` does not.
3. Add a `Staff` weapon to Section 4.8 that deals `FIRE` damage, 10 points at any distance up to 12 metres and nothing beyond, and add it to the arsenal.
4. Write a `Player` property `level` with a setter that also sets `max_health` to `10 + level * 2` and refills `health`, using the `HealthStat` pattern.
5. You have an exported variable `@export var color: Color` on a node whose setter changes `$Sprite2D.modulate`. The game crashes on load with “Invalid assignment of property ‘modulate’ on a base object of type ‘null instance’”. Explain why and fix it.
6. Which kind of class (node, `RefCounted` or `Resource`) would you use for: (a) a projectile flying across the screen; (b) a pathfinding helper that computes a route and returns it; (c) a description of an enemy type that designers tune in the Inspector?
