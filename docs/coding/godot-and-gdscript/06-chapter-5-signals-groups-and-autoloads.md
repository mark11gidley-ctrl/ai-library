# Chapter 5: Signals, groups and autoloads


Chapter 2 ended with a rule: call down, signal up. This chapter supplies the tools for the second half. **Signals** let a node announce that something happened without knowing who is listening. **`await`** lets a function pause until a signal fires. **Groups** let you address many nodes at once by a tag. **Autoloads** give you nodes that live for the whole game, for state that must survive scene changes. Together they let you build scenes that do not depend on each other’s internals.

## 5.1 Signals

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

## 5.2 Custom signals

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

## 5.3 Waiting with await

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

## 5.4 Groups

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

## 5.5 Autoloads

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

## 5.6 Worked example: collecting coins with a score display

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

## Common mistakes

- **Connecting a signal twice**, once in the editor and once in code. The handler runs twice. Godot reports an error if you connect the exact same callable twice in code; editor plus code can slip through when the method names differ.
- **Calling the handler instead of passing it.** `timer.timeout.connect(_on_timeout())` calls the function and passes its result. Leave off the parentheses.
- **Mismatched parameters.** A handler must accept the signal’s arguments (plus any bound ones). `body_entered` passes the body, so its handler needs a parameter.
- **`await` in `_process()`.** Each frame starts another paused copy.
- **Putting everything in autoloads.** Global state makes bugs hard to trace. Keep autoloads small.
- **Counting a group right after `queue_free()`.** The node stays in the tree, and its groups, until the end of the frame. Remove it from the group first if the count matters immediately.

## Summary

- Signals announce events; connect handlers in the editor or with `signal.connect(callable)`, and emit your own with `signal_name.emit(args)`.
- `bind()` adds extra arguments; `CONNECT_ONE_SHOT` and `CONNECT_DEFERRED` change when and how often handlers run.
- `await` pauses a function until a signal fires; `get_tree().create_timer(t).timeout` is a one-line delay.
- Groups tag nodes so the tree can find or call all of them at once.
- Autoloads live for the whole game; use them sparingly, for state that must survive scene changes, and as an event bus.
- Call down, signal up.

## Exercises

1. Add a `Timer` node to the coin scene that makes each coin disappear on its own after 5 seconds if it has not been collected. Should the coin emit `collected` in that case? Why or why not?
2. Using `bind()`, make coins worth different amounts depending on their position: coins in the top half of the screen are worth 2, the bottom half 1. Do it in `Main`, without changing the coin script.
3. Write a `countdown()` coroutine for `Main` that prints 3, 2, 1, “Go!” one second apart, and make `_ready()` wait for it to finish before spawning the first wave.
4. Add a `Health` node (Section 5.2) to a scene with a `ProgressBar`, and connect `health_changed` so the bar always shows the current health. Give the scene a button that deals 1 damage per press.
5. Explain the difference between calling `get_tree().call_group("enemies", "stun")` and emitting a signal `Events.stun_all` that each enemy connects to. When would you prefer each?
