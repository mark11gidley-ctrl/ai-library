# Appendix B: Answers to the exercises


Most exercises have more than one good answer. These are sample solutions; if yours behaves the same way, it is right. Code is written for Godot 4.8 and was checked against the 4.8 documentation and parsed with gdtoolkit, but not run.

## Chapter 1

1. Select the `Sprite2D` and set the exported **Spin Speed** to `-0.75` in the Inspector (half of 1.5, negative for anticlockwise). Inspector values override the script’s default for that node only.
2. Duplicate the sprite (Ctrl+D), set its **Position** to `(300, 324)` and give it another **Spin Speed**. Each node runs its own copy of the script with its own variables: a script is a blueprint, and the node is the instance.
3. Add one line to `_process()`: `scale += Vector2.ONE * 0.1 * delta`. Each second adds 0.1 of the original scale of 1, so the growth is steady rather than compounding.
4. `flip_h`, a `bool`. Setting it to `true` mirrors the texture horizontally without changing the node’s scale. (`flip_v` mirrors vertically.)
5. **Compatibility.** It uses OpenGL 3.3, OpenGL ES 3.0 or WebGL 2, so it runs in browsers and on older or low-power hardware. Forward+ and Mobile need Vulkan, Direct3D 12 or Metal and cannot export to the web.

## Chapter 2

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

## Chapter 3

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

## Chapter 4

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

## Chapter 5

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

## Chapter 6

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

## Chapter 7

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

## Chapter 8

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

## Chapter 9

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

## Chapter 10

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

## Chapter 11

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

## Chapter 12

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

## Chapter 13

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

## Chapter 14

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

## Chapter 15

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

## Chapter 16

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
