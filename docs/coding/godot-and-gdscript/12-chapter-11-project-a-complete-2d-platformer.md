# Chapter 11: Project: a complete 2D platformer


This chapter assembles the last ten chapters into a finished game: **Sky Hopper**, a short platformer with two levels. The player runs and jumps through each level, collects coins, avoids spikes, stomps patrolling slimes and reaches a flag. A HUD shows health, coins and time; finishing a level shows the results, saves the best time and unlocks the next level; the main menu remembers progress and settings. Chapter 16 exports it.

The chapter reuses code from earlier chapters rather than repeating it: the player from Chapter 8, the menu and audio autoload from Chapter 9, and the settings and save autoloads from Chapter 10. Where a script changes, the text shows the change.

## 11.1 Plan before you build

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

## 11.2 Project setup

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

## 11.3 Audio: one-shot sound effects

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

## 11.4 The player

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

## 11.5 Coins, spikes and the goal flag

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

## 11.6 The slime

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

## 11.7 The HUD and the results screen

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

## 11.8 The level script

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

## 11.9 Building the levels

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

## 11.10 Connecting the menu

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

## 11.11 Pausing during play

Add the pause layer from Section 6.6 to each level (or better, make it a scene and instance it), with a **Resume** and a **Main menu** button in place of the plain label, so players can leave mid-level. Remember to unpause before changing scene.

## 11.12 Playtesting and polish

Play the game from the main menu, start to finish, after every significant change. Then watch someone else play it without helping them; where they get stuck or confused is where the game needs work, not the player. A checklist for this stage:

- **Feel.** Is the jump height right for the gaps? Are coyote time and the jump buffer generous enough? Tune the player’s exported values.
- **Fairness.** Can every hazard be seen before it can hurt? Is there time to react to each slime?
- **Feedback.** Does every action have a sound or visual response: jump, land, collect, hurt, stomp, finish?
- **Flow.** Does death restart quickly? Can a player reach the menu from anywhere?
- **Edge cases.** What happens if the player touches the flag and a spike in the same frame? If they pause on the results screen? If the save file is deleted?
- **Debugging aids.** Turn on **Debug > Visible Collision Shapes** to see every shape while the game runs.

Add juice last, once the game works: dust particles on landing (connect to the player’s `landed` signal), screen shake on hurt, a coin counter that pops with a tween when it changes.

## Common mistakes

- **Collision layers set inconsistently** between scenes. Follow the table in Section 11.2 for every object.
- **Changing physics state inside `body_entered`**. Disable shapes and areas with `set_deferred()`.
- **Changing scene while paused** without unpausing. The next scene starts paused.
- **Recording the result before reading the previous best.** The comparison is then always against the new time.
- **A missing sound file.** `preload()` fails when the script loads, with an error naming the path. Add placeholder sounds early.
- **Feature creep.** Finish the two levels before adding a third enemy type.

## Summary

- A one-page plan with explicit scope limits keeps a project finishable.
- A consistent collision table, plus areas for all player and enemy contact, gives precise control over interactions.
- Small, self-contained scenes (coin, spikes, flag, slime, HUD, results) talk only through signals and public functions; one level script ties them together.
- Autoloads carry settings, audio and progress across scenes; `SaveManager` records results and unlocks levels.
- Pausing the tree, with the results screen set to process when paused, freezes gameplay cleanly.
- Playtest from the menu, watch others play, and add juice last.

## Exercises

1. Add a checkpoint: an `Area2D` that, when touched, stores its position in the level script; on death, the level respawns the player there instead of reloading the scene. What other state must be reset or kept?
2. Add a coin bonus: collecting every coin in a level shows “All coins!” on the results screen and stores the fact in `SaveManager`.
3. Fix the spikes so that a player still standing on them when invincibility ends is hurt again. (Hint: check `get_overlapping_bodies()` on a `Timer`, or connect to a signal the player emits when invincibility ends.)
4. Add a level select screen to the main menu, with one button per level, disabled for levels above `SaveManager.unlocked_level`, showing each level’s best time.
5. Give the slime a second type that hops instead of walking, using a `Timer` and an upward velocity, as an inherited scene of `slime.tscn`.
6. Write a list of five things that would most improve Sky Hopper, and estimate for each whether it would take an hour, a day or a week. Which would you do first, and why?
