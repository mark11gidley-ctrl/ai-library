# Chapter 6: Input and the game loop


A game reads the player’s input, updates the world and draws it, many times a second. Godot runs that loop for you and calls your code at the right moments. This chapter explains the loop’s two clocks, the input map that turns keys and buttons into named actions, the two ways of reading input (polling and events), and pausing. It ends with a responsive top-down character controller.

## 6.1 What happens in a frame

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

## 6.2 The input map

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

## 6.3 Polling input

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

## 6.4 Input events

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

## 6.5 Pausing and time scale

Set `get_tree().paused = true` and Godot stops calling `_process()`, `_physics_process()` and input callbacks on nodes, and stops physics. Whether a node is affected depends on its **Process Mode** (in the Inspector under **Process**, or the `process_mode` property):

| Process mode | Runs when the game is | Use for |
| --- | --- | --- |
| Inherit (default) | Same as its parent | Most nodes |
| Pausable | Not paused | Gameplay (the root behaves this way) |
| When Paused | Paused | A pause menu |
| Always | Paused or not | Music, a pause controller, debug overlays |
| Disabled | Never | Turning off a whole branch |

`Engine.time_scale` slows down or speeds up the whole game: 0.5 is half speed, which together with a short timer makes a cheap slow-motion effect for a dramatic moment.

## 6.6 Worked example: a responsive top-down controller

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

## Common mistakes

- **Adding x and y input yourself** without normalising, so diagonals are about 41 percent faster. Use `Input.get_vector()`.
- **Moving physics bodies in `_process()`.** Their collisions are computed in physics steps. Move them in `_physics_process()`.
- **Using `is_action_pressed()` for one-off actions.** It is true on every frame the button is held, so a jump or shot repeats for as long as the player holds it. Use `is_action_just_pressed()` or an input event.
- **Hard-coded keys.** Use input map actions, so controllers and rebinding work.
- **A pause menu that cannot unpause.** Its node must have process mode **When Paused** or **Always**.
- **`_input()` for gameplay.** It runs before the GUI, so clicks on buttons also trigger gameplay. Use `_unhandled_input()`.

## Summary

- Each frame Godot handles input, runs zero or more fixed physics steps (`_physics_process`, 60 per second by default) and one `_process`, then draws.
- Physics interpolation smooths physics motion on high refresh rate screens.
- Define actions in the input map and bind keys, buttons and sticks to them; prefer physical keys for movement.
- Poll continuous input with `Input.get_vector()`, `get_axis()` and `is_action_pressed()`; handle discrete input with `_unhandled_input()` and `event.is_action_pressed()`.
- `get_tree().paused` pauses the game; process modes decide which nodes keep running; `Engine.time_scale` changes game speed.

## Exercises

1. A game runs at 144 frames per second with the default physics settings. Roughly how many times per second are `_process()` and `_physics_process()` called, and what values does `delta` take in each?
2. Add a `sprint` action (Shift, or the left shoulder button) that raises `max_speed` to 520 while held.
3. Make the mover’s sprite face the mouse pointer at all times, using `get_global_mouse_position()` and `look_at()` on the sprite.
4. Change the pause layer so that pressing `ui_cancel` while paused quits the game with `get_tree().quit()`, but pressing it while not paused does nothing.
5. Add a slow-motion power: pressing `T` sets `Engine.time_scale` to 0.3 for 2 real seconds. Why must the timer ignore the time scale, and which `create_timer()` argument makes it do so?
