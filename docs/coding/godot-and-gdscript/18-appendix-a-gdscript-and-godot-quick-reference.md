# Appendix A: GDScript and Godot quick reference


A compact reminder of the syntax and APIs used most in this book, for Godot 4.8.

## A.1 Script layout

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

## A.2 Syntax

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

## A.3 Annotations

`@export`, `@export_range(min, max, step)`, `@export_enum("A", "B")`, `@export_file("*.ext")`, `@export_dir`, `@export_multiline`, `@export_color_no_alpha`, `@export_flags("A", "B")`, `@export_group("Name")`, `@export_subgroup("Name")`, `@export_category("Name")`, `@export_node_path`, `@export_storage`, `@export_tool_button("Label")`, `@onready`, `@tool`, `@icon("path")`, `@abstract`, `@static_unload`, `@warning_ignore("name")`, `@rpc`.

## A.4 Lifecycle callbacks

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

## A.5 Nodes and the tree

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

## A.6 Signals

| Task | Code |
| --- | --- |
| Declare | `signal died` or `signal hit(amount: int)` |
| Emit | `died.emit()`, `hit.emit(3)` |
| Connect | `button.pressed.connect(_on_pressed)` |
| Connect with extra arguments | `button.pressed.connect(_on_pressed.bind(2))` |
| Connect once or deferred | `sig.connect(f, CONNECT_ONE_SHOT)`, `sig.connect(f, CONNECT_DEFERRED)` |
| Disconnect, test | `sig.disconnect(f)`, `sig.is_connected(f)` |

## A.7 Input

| Task | Code |
| --- | --- |
| Held | `Input.is_action_pressed("jump")` |
| Pressed or released this frame | `Input.is_action_just_pressed("jump")`, `Input.is_action_just_released("jump")` |
| One axis | `Input.get_axis("move_left", "move_right")` |
| Movement vector | `Input.get_vector("left", "right", "up", "down")` |
| In an event handler | `event.is_action_pressed("pause")`, `event is InputEventMouseButton` |
| Mouse | `get_global_mouse_position()` (2D), `Input.mouse_mode = Input.MOUSE_MODE_CAPTURED` |
| Consume an event | `get_viewport().set_input_as_handled()` |

## A.8 Movement and physics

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

## A.9 Useful vector and math functions

`length()`, `normalized()`, `distance_to()`, `direction_to()`, `angle()`, `angle_to_point()`, `dot()`, `cross()`, `lerp()`, `move_toward()`, `rotated()`, `clamp()`, `limit_length()`; globals `clamp()`, `clampf()`, `clampi()`, `lerp()`, `lerp_angle()`, `move_toward()`, `snapped()`, `wrapi()`, `wrapf()`, `deg_to_rad()`, `rad_to_deg()`, `sin()`, `cos()`, `atan2()`, `abs()`, `absf()`, `signf()`, `floori()`, `roundi()`, `randf()`, `randf_range()`, `randi_range()`, `is_equal_approx()`, `is_zero_approx()`, `linear_to_db()`, `db_to_linear()`.

Frame-rate independent smoothing: `value = value.lerp(target, 1.0 - exp(-sharpness * delta))`.

## A.10 Tweens

```gdscript
# Fragment
var tween := create_tween()
tween.tween_property(node, "position", Vector2(100, 0), 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
tween.tween_interval(0.2)
tween.tween_callback(node.queue_free)
```

`set_parallel()`, `parallel()`, `chain()`, `set_loops(n)`, `kill()`, `tween_method()`, `tween_await(signal)` (4.7); property paths such as `"modulate:a"` and `"shader_parameter/name"`.

## A.11 Files and data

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

## A.12 Audio and buses

`AudioStreamPlayer`, `AudioStreamPlayer2D`, `AudioStreamPlayer3D` with `stream`, `volume_db`, `pitch_scale`, `bus`, `max_polyphony`, `play()`, `stop()`, `finished`. Buses: `AudioServer.get_bus_index("Music")`, `set_bus_volume_linear(i, v)`, `set_bus_volume_db(i, db)`, `set_bus_mute(i, on)`, `set_bus_effect_enabled(i, effect, on)`.

## A.13 Editor shortcuts (Windows and Linux; on macOS use Cmd for Ctrl)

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
