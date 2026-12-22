# Chapter 13: 3D physics and character control


3D physics in Godot mirrors 2D almost node for node, so this chapter moves quickly through the familiar parts and spends its time on what is new: Jolt, collision shapes for 3D models, camera-relative movement, first- and third-person controllers, navigation meshes and 3D animation. The worked example is a third-person character with a collision-aware camera, chased by an enemy that finds its way around obstacles.

## 13.1 Bodies and shapes in 3D

The body types match Chapter 8: `StaticBody3D`, `AnimatableBody3D`, `CharacterBody3D`, `RigidBody3D` and `Area3D`, plus `VehicleBody3D` for simple wheeled vehicles. Layers and masks work identically; name them in **Project Settings > Layer Names > 3D Physics**.

Shapes come from `CollisionShape3D` children:

| Shape | Use for | Notes |
| --- | --- | --- |
| `BoxShape3D`, `SphereShape3D`, `CapsuleShape3D`, `CylinderShape3D` | Almost everything | Primitive shapes are the fastest and most reliable |
| `ConvexPolygonShape3D` | Moving objects with irregular outlines | A convex hull: no dents or holes |
| `ConcavePolygonShape3D` | Static level geometry made from a mesh | Exact triangle mesh; **static bodies only**, and slower |
| `HeightMapShape3D` | Terrain | A grid of heights |
| `WorldBoundaryShape3D` | An infinite floor plane | Handy for prototypes |

To give a mesh collision quickly, select its `MeshInstance3D` and use the **Mesh** menu in the 3D toolbar: **Create Collision Shape** offers trimesh (concave), single convex or simplified convex options and adds the body and shape for you. For imported models, generate collision in Advanced Import Settings or with the `-col` and `-colonly` name suffixes. Build characters and props from primitive shapes even if their meshes are detailed; nobody notices that a barrel’s collision is a cylinder.

## 13.2 Jolt

Godot 4.4 built the **Jolt** physics engine, previously an add-on, into Godot, and since Godot 4.6 new 3D projects use it by default. Jolt is a fast, stable engine used in commercial games, and it handles stacks of rigid bodies and fast objects better than Godot’s original 3D engine. The setting is **Project Settings > Physics > 3D > Physics Engine**; projects created before 4.6 keep Godot Physics until you change it.

For almost all code there is no difference: you use the same nodes and methods. Jolt does not support some soft-limit properties of 3D joints, and Godot warns if you set them. 2D physics is unaffected; Jolt is 3D only.

## 13.3 Camera-relative movement

In a 2D platformer, right is always right. In a 3D game with a movable camera, “forward” must mean the direction the camera faces, flattened onto the ground. The standard technique transforms the 2D input vector by the camera’s basis:

```gdscript
# Fragment: inside a CharacterBody3D's _physics_process()
var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
var direction := camera_pivot.global_basis * Vector3(input_dir.x, 0.0, input_dir.y)
direction.y = 0.0
direction = direction.normalized() * input_dir.length()
```

`move_forward` gives a negative y on the input vector, which becomes negative z, which the camera’s basis turns into the camera’s forward direction. Zeroing y and renormalising keeps the character on the ground even when the camera looks down; multiplying by the input’s length keeps analogue stick sensitivity.

To turn the character’s model towards its movement, compute a target angle and rotate towards it with `lerp_angle()`, which takes the short way round:

```gdscript
# Fragment
var target_yaw := atan2(direction.x, direction.z)  # for a model facing +z
model.rotation.y = lerp_angle(model.rotation.y, target_yaw, 1.0 - exp(-turn_speed * delta))
```

Rotate the visual model, not the body, so the camera (also a child of the body) does not spin with it.

## 13.4 First-person and third-person cameras

**First person.** Capture the mouse, turn the whole body left and right with horizontal mouse motion, and tilt a head node (holding the camera) up and down with vertical motion:

```gdscript
extends CharacterBody3D

@export var mouse_sensitivity: float = 0.003

@onready var head: Node3D = $Head


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		rotate_y(-event.relative.x * mouse_sensitivity)
		head.rotate_x(-event.relative.y * mouse_sensitivity)
		head.rotation.x = clampf(head.rotation.x, deg_to_rad(-89.0), deg_to_rad(89.0))
```

Here the body itself turns, so movement can use the body’s own basis instead of the camera’s.

**Third person.** Put a `SpringArm3D` between a pivot and the camera. The spring arm casts a shape from its origin along its +z axis to `spring_length` and moves its children to the first hit, so walls never come between the camera and the player. Give the spring arm a collision mask that includes walls but not the player, or it will collide with the player’s own capsule.

## 13.5 Rigid bodies, ray casts and shape casts

`RigidBody3D` works like its 2D counterpart: `apply_central_impulse()`, `apply_force()`, `apply_torque_impulse()`, `mass`, `physics_material_override` for friction and bounce, and Contact Monitor for collision signals. For ragdolls, Godot animates skeleton bones with physics through `PhysicalBoneSimulator3D` and `PhysicalBone3D` nodes.

The 3D query tools also mirror 2D: the `RayCast3D` node, `PhysicsRayQueryParameters3D` with `get_world_3d().direct_space_state.intersect_ray()`, and `ShapeCast3D`, which sweeps a whole shape instead of a thin ray, which is better for checking whether a character fits through a gap or for a thick laser.

## 13.6 Navigation

Enemies that chase the player need to find a way around walls. Godot’s navigation system does this in two parts:

1. A **`NavigationRegion3D`** holds a **`NavigationMesh`** describing where agents can walk. Add one as the parent of your level geometry, give it a new navigation mesh, set the agent radius and height in the mesh’s properties, and click **Bake NavigationMesh**. A blue overlay shows the walkable area. Call `bake_navigation_mesh()` at runtime if the level changes.
2. A **`NavigationAgent3D`** child on each enemy plans paths across that mesh. Set its `target_position`, then each physics step ask it for `get_next_path_position()` and move towards that point until `is_navigation_finished()`.

Set `debug_enabled` on the agent to draw its path while the game runs. Agents can also avoid each other (`avoidance_enabled`, with the `velocity_computed` signal), which keeps crowds from piling into one another. Path planning costs time, so update `target_position` a few times a second rather than every frame. The 2D equivalents are `NavigationRegion2D` and `NavigationAgent2D`.

Navigation answers “how do I get there”. Deciding what to do (chase, flee, patrol, search) is game AI, which the *Game AI* book in this library covers in depth, including behaviour trees, steering and utility systems.

## 13.7 3D animation

Animated characters usually arrive in a glTF file with their animations. When imported, they become animations in an `AnimationPlayer` inside the model’s scene. Open Advanced Import Settings to set which animations loop.

Playing them directly works for simple cases: `$Model/AnimationPlayer.play("run")`, with a cross-fade time as the second argument: `play("run", 0.2)`. For a character that walks, runs, jumps and falls, an **`AnimationTree`** with an **`AnimationNodeStateMachine`** or a **`BlendSpace1D`** (blending idle, walk and run by speed) gives smoother results:

```gdscript
# Fragment: driving a BlendSpace1D parameter named "locomotion" from speed
var horizontal_speed := Vector2(velocity.x, velocity.z).length()
$AnimationTree.set("parameters/locomotion/blend_position", horizontal_speed / move_speed)
```

The parameter path matches the names you give nodes in the AnimationTree editor.

## 13.8 Worked example: a third-person character and a chaser

Create a new Forward+ project, add the input actions `move_left`, `move_right`, `move_forward`, `move_back` (WASD, arrows, left stick) and `jump` (Space, bottom face button), and name 3D physics layers 1 `world`, 2 `player`, 3 `enemies`.

**The arena.** Build `res://arena.tscn`:

```text
Arena (Node3D)
├── WorldEnvironment and DirectionalLight3D (shadows on)
├── NavigationRegion3D                   new NavigationMesh; agent radius 0.5
│   ├── Floor (StaticBody3D)             30 x 30 box mesh and shape, layer 1
│   └── Walls (Node3D)                   several StaticBody3D boxes on layer 1
├── Player                               player.tscn instance, position (0, 0, 8)
└── Chaser                               chaser.tscn instance, position (0, 0, -10); target: Player
```

Put the floor and walls under the navigation region, then select the region and click **Bake NavigationMesh**.

**The player.** Build `res://player.tscn`:

```text
Player (CharacterBody3D)               player.gd; layer 2, mask 1
├── CollisionShape3D                   CapsuleShape3D radius 0.4, height 1.8, position y 0.9
├── Model (Node3D)
│   ├── Body (MeshInstance3D)          CapsuleMesh radius 0.4, height 1.8, position y 0.9
│   └── Nose (MeshInstance3D)          small BoxMesh at (0, 1.4, 0.4), to show which way it faces
└── CameraPivot (Node3D)               position y 1.5
    └── SpringArm3D                    spring length 5, collision mask 1, rotation x -20 degrees
        └── Camera3D
```

`res://player.gd`:

```gdscript
class_name Player3D
extends CharacterBody3D

@export var move_speed: float = 6.0
@export var acceleration: float = 30.0
@export var jump_velocity: float = 5.5
@export var turn_speed: float = 12.0
@export var mouse_sensitivity: float = 0.003

@onready var camera_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var model: Node3D = $Model


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		camera_pivot.rotate_y(-event.relative.x * mouse_sensitivity)
		spring_arm.rotate_x(-event.relative.y * mouse_sensitivity)
		spring_arm.rotation.x = clampf(spring_arm.rotation.x, deg_to_rad(-70.0), deg_to_rad(20.0))
	elif event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = jump_velocity

	# Turn the 2D input into a world direction relative to where the camera faces.
	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := camera_pivot.global_basis * Vector3(input_dir.x, 0.0, input_dir.y)
	direction.y = 0.0
	direction = direction.normalized() * input_dir.length()

	var horizontal := Vector3(velocity.x, 0.0, velocity.z)
	horizontal = horizontal.move_toward(direction * move_speed, acceleration * delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	move_and_slide()

	if direction.length() > 0.1:
		# The model faces +z, so this angle turns it towards the movement direction.
		var target_yaw := atan2(direction.x, direction.z)
		model.rotation.y = lerp_angle(model.rotation.y, target_yaw, 1.0 - exp(-turn_speed * delta))
```

The mouse is captured for camera control; Escape (`ui_cancel`) releases it and a click recaptures it, which players expect. Horizontal velocity is accelerated towards the target while vertical velocity is left to gravity and jumping, so the two never interfere.

**The chaser.** Build `res://chaser.tscn`: a `CharacterBody3D` on layer 3 with mask 1, a capsule `CollisionShape3D`, a red capsule mesh, and a `NavigationAgent3D` child with `path_desired_distance` 0.5 and `target_desired_distance` 1.2.

```gdscript
class_name Chaser
extends CharacterBody3D

@export var speed: float = 3.5
@export var repath_interval: float = 0.25
@export var target: Node3D

var _repath_timer: float = 0.0
var _ready_to_move: bool = false

@onready var agent: NavigationAgent3D = $NavigationAgent3D


func _ready() -> void:
	# The navigation map is synchronised on the first physics frame; wait for it.
	await get_tree().physics_frame
	_ready_to_move = true


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	if not _ready_to_move or target == null:
		move_and_slide()
		return

	_repath_timer -= delta
	if _repath_timer <= 0.0:
		_repath_timer = repath_interval
		agent.target_position = target.global_position

	if agent.is_navigation_finished():
		velocity.x = 0.0
		velocity.z = 0.0
	else:
		var next_point := agent.get_next_path_position()
		var direction := global_position.direction_to(next_point)
		direction.y = 0.0
		direction = direction.normalized()
		velocity.x = direction.x * speed
		velocity.z = direction.z * speed
		if direction.length() > 0.1:
			rotation.y = atan2(direction.x, direction.z)
	move_and_slide()
```

Run the arena. The camera follows the player and slides in when it would hit a wall; the chaser walks around walls towards the player and stops just short of them.

Points to notice:

- The chaser waits one physics frame before asking for paths, because the navigation map is only ready after its first synchronisation; asking earlier gives an empty path.
- Paths are recomputed four times a second, not every frame. The player rarely moves far in a quarter of a second, and planning is the expensive part.
- `target_desired_distance` decides how close counts as arrived, so the chaser stops at arm’s length instead of pushing into the player.
- Because the player and the chaser are on different layers and neither has the other’s layer in its mask, they pass through each other. Chapter 15 adds an `Area3D` so contact hurts the player.

## Common mistakes

- **Concave (trimesh) shapes on moving bodies.** They only work on static bodies; use convex or primitive shapes for anything that moves.
- **Forgetting to bake the navigation mesh** after changing the level, or putting geometry outside the navigation region. Agents then walk through walls or stand still.
- **Asking the navigation agent for a path in `_ready()`.** Wait a physics frame.
- **Moving relative to the world instead of the camera.** Transform input by the camera pivot’s basis.
- **Rotating the body instead of the model in third person.** The camera turns with it.
- **A spring arm that collides with the player.** Leave the player’s layer out of its mask.
- **Expecting Jolt in an old project.** Projects created before Godot 4.6 still use Godot Physics until you switch.

## Summary

- 3D bodies, areas, layers and queries mirror 2D; prefer primitive shapes, convex hulls for moving irregular objects, and trimesh shapes only for static geometry.
- New 3D projects use Jolt since Godot 4.6.
- Camera-relative movement transforms input by the camera’s basis, flattened to the ground; rotate the model with `lerp_angle()`.
- First-person cameras turn the body and tilt a head; third-person cameras use a pivot and a `SpringArm3D`.
- `NavigationRegion3D` bakes walkable areas; `NavigationAgent3D` plans paths across them.
- Imported animations play through `AnimationPlayer`; `AnimationTree` blends them by speed or state.

## Exercises

1. Turn the third-person player into a first-person one: remove the spring arm, put the camera at eye height in a head node, and make the body turn with the mouse.
2. Add sprinting (hold Shift) that raises `move_speed` to 10 and widens the camera’s `fov` from 75 to 85 with a tween while sprinting.
3. Add a `RigidBody3D` ball that the player can kick: when the player’s slide collisions include the ball, apply an impulse in the player’s movement direction.
4. Give the chaser line of sight: it only starts chasing once a ray from its head to the player’s head hits nothing but the player, and gives up 5 seconds after losing sight.
5. Add three more chasers and enable avoidance on their agents so they spread out around the player instead of stacking. Which signal and method do you need to use, and why?
6. Explain why the player’s model, not the `CharacterBody3D`, is rotated to face the movement direction in this chapter, and what would go wrong otherwise.
