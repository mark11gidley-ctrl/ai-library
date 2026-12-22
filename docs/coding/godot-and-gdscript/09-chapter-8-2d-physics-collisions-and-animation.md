# Chapter 8: 2D physics, collisions and animation


This chapter makes things solid and makes them move with life. It covers Godot’s physics body types, collision shapes, layers and masks, the `CharacterBody2D` controller every platformer starts from, rigid bodies, areas and ray casts, then the three animation tools: `AnimatedSprite2D`, `AnimationPlayer` and tweens. It ends with a polished platformer character.

## 8.1 Physics bodies and shapes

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

## 8.2 Collision layers and masks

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

## 8.3 CharacterBody2D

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

## 8.4 RigidBody2D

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

## 8.5 Area2D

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

## 8.6 Ray casts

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

## 8.7 Animation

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

## 8.8 Worked example: a platformer character with game feel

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

## Common mistakes

- **Moving a `CharacterBody2D` by setting `position`.** It skips collision. Set `velocity` and call `move_and_slide()`.
- **Multiplying `velocity` by `delta` before `move_and_slide()`.** `move_and_slide()` already applies the time step; `velocity` is in units per second.
- **Scaling collision shape nodes.** Resize the shape resource instead.
- **Layer and mask confusion.** The mask is what you detect. If an area never fires, check that its mask includes the other object’s layer and that `monitoring` is on.
- **Expecting `RigidBody2D.body_entered` to fire** without enabling Contact Monitor and Max Contacts Reported.
- **Running space queries outside `_physics_process()`.** The physics state may be locked or stale.
- **Calling `play()` with a misspelled animation name.** Godot prints an error and nothing animates; check the names in the SpriteFrames panel.

## Summary

- Bodies: static for scenery, animatable for moving platforms, character for controlled actors, rigid for simulated objects, and areas for detection.
- Shapes come from `CollisionShape2D` or `CollisionPolygon2D` children; never scale them.
- Layers say what an object is; masks say what it looks for.
- `CharacterBody2D`: set `velocity`, call `move_and_slide()`, then query `is_on_floor()` and slide collisions; `get_gravity()` gives the gravity to apply.
- Rigid bodies take forces and impulses; areas emit enter and exit signals; ray casts answer what lies along a line.
- `AnimatedSprite2D` plays frames, `AnimationPlayer` keyframes anything, tweens animate values from code.
- Coyote time, jump buffering, variable jump height and squash make a controller feel good.

## Exercises

1. What jump velocity gives a jump height of exactly 128 pixels with the default 2D gravity? Show the calculation.
2. Set up layers so that the player’s sword (an `Area2D`) hits enemies and breakable crates but not the player or walls. List each object’s layer and mask.
3. Add a double jump to the worked example: one extra jump in the air, restored on landing.
4. Make a moving platform with `AnimatableBody2D` and an `AnimationPlayer` that moves it 200 pixels right and back, looping. Check that the player rides on it.
5. Write a `Coin` area that, when the player touches it, disables its collision shape, tweens upward by 30 pixels while fading out over 0.3 seconds, and then frees itself. Why should the collision shape be disabled first, and why with `set_deferred()`?
6. Use a `RayCast2D` to give a patrolling enemy ledge detection: it turns round when there is no floor just ahead of it.
