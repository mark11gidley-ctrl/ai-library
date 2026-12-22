# Chapter 15: Project: a small complete 3D game


This chapter builds **Orb Rush**, a short 3D arena game. The player runs around an arena collecting glowing orbs while chasers spawn at an increasing rate and hunt them down with pathfinding. Three hits end the run; the game shows the score and remembers the best one. It reuses the third-person player and the chaser from Chapter 13 and adds health, pickups, a spawner, a HUD, a game-over screen, a high score and some 3D polish.

## 15.1 The plan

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

## 15.2 Project setup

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

## 15.3 The player: health and invincibility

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

## 15.4 The chaser: contact damage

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

## 15.5 The orb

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

## 15.6 The HUD and game-over panel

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

## 15.7 The game script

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

## 15.8 Polish

Once the game works, these touches make a big difference to how it feels:

1. **Sound.** A pickup chime with slight random pitch, a hit sound, footsteps, and a low ambient loop. Use `AudioStreamPlayer3D` on chasers for a growl that gets louder as they approach; positional audio tells the player where danger is without looking.
2. **Camera shake on hit.** Offset the camera’s `h_offset` and `v_offset` briefly with a decaying random value, as in the 2D shake of Chapter 7.
3. **Dissolve chasers on game over** with the shader from Chapter 14.
4. **Particles.** A one-shot `GPUParticles3D` burst where an orb was collected.
5. **An arrow** on the HUD or a light beam above the current orb, so new players can find it.
6. **A start delay.** Show “3, 2, 1” (the coroutine exercise from Chapter 5) before the first chaser appears.

As with Sky Hopper, watch other people play and tune the numbers: player speed against chaser speed, spawn interval, invincibility time and arena layout decide whether the game feels frantic and fair or hopeless.

## 15.9 Comparing the two projects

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

## Common mistakes

- **Spawning before the navigation map is ready.** Random points and paths come back empty on the first frame; wait for `physics_frame`.
- **Spawning inside walls.** Use points from the navigation mesh, not random coordinates.
- **Relying on `body_entered` for continuous damage.** A player who stays in contact is never hurt again. Check overlaps each step and let invincibility limit the rate.
- **Moving an `Area3D` that should stay put.** Animate a child mesh instead.
- **Leaving the mouse captured on game over.** The player cannot click Restart.
- **Unbounded difficulty.** Always clamp spawn rates and speeds to a playable limit.

## Summary

- Orb Rush combines the Chapter 13 controller and chaser with health, contact damage, pickups, a spawner, a HUD and a saved high score.
- `NavigationServer3D.map_get_random_point()` finds valid spawn points on the navigation mesh.
- A one-shot timer restarted with a shrinking interval gives a simple, effective difficulty curve.
- Overlap checks plus invincibility frames give continuous but fair contact damage.
- Defer node creation from physics callbacks; wait a physics frame before using navigation.
- The same architecture serves 2D and 3D: self-contained scenes, signals upward, one script for the rules.

## Exercises

1. Add a dash on Shift: a burst of horizontal speed in the movement direction, usable once every 2 seconds, with the remaining cooldown shown on the HUD.
2. Make chasers speed up slightly each time the player collects an orb, up to a maximum of 1.5 times their starting speed. Where should the speed live so new chasers also get it?
3. Add a health pickup that appears every 30 seconds and restores 1 health, without exceeding `max_health`.
4. Replace the high score with a top-five table, stored in the config file as an array, and show it on the game-over panel.
5. Add an `AudioStreamPlayer3D` growl to the chaser scene and tune its `unit_size` and `max_distance` so it is audible from about 15 metres away.
6. Orb Rush reloads the scene to restart, while Sky Hopper pauses the tree for its results screen. Give one advantage of each approach.
