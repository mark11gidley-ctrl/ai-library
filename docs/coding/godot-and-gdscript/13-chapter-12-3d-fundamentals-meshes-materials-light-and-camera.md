# Chapter 12: 3D fundamentals: meshes, materials, light and cameras


Everything you have learned about nodes, scenes, scripts and signals carries straight into 3D; only the nodes change. This chapter covers 3D coordinates and transforms, the 3D editor, meshes and importing models, physically based materials, lights and shadows, the environment (sky, ambient light, fog, tonemapping) and cameras. The worked example is a lit diorama with an orbit camera that can pick objects with the mouse.

## 12.1 3D space and transforms

Godot’s 3D world uses metres. The **y axis points up**, x points right and z points towards the viewer, so the coordinate system is right-handed. Two conventions about “forward” are worth memorising:

- Cameras, lights and `look_at()` treat **negative z** as forward: `Vector3.FORWARD` is `(0, 0, -1)`.
- Imported character models conventionally face **positive z**, towards a default camera: `Vector3.MODEL_FRONT` is `(0, 0, 1)`.

Every 3D node extends `Node3D`, which has a `position`, a `rotation` (Euler angles in radians, applied in Y, X, Z order by default), a `scale`, and their global equivalents. Underneath, all three are stored as a `Transform3D`: an `origin` (the position) and a `Basis`, a 3 by 3 matrix whose three columns are the node’s local axes. The basis gives you directions relative to the node:

```gdscript
# Fragment: inside a Node3D script
var right := global_basis.x
var up := global_basis.y
var forward := -global_basis.z          # cameras and lights look along -z
look_at(target.global_position, Vector3.UP)
rotate_y(deg_to_rad(90.0))              # turn 90 degrees about the vertical axis
```

For smooth rotation between two orientations, use quaternions (`Quaternion` and its `slerp()`), which avoid the gimbal lock that Euler angles suffer from. *Game Programming Fundamentals* explains transforms, matrices and quaternions in depth.

## 12.2 The 3D editor

Switch to the **3D** screen. Navigation:

| Action | Mouse and keys |
| --- | --- |
| Orbit | Middle mouse drag |
| Pan | Shift + middle mouse drag |
| Zoom | Mouse wheel |
| Fly (freelook) | Hold right mouse button and use W, A, S, D, Q, E |
| Focus on selection | F |
| Select, move, rotate, scale tools | Q, W, E, R |

Hold Ctrl while dragging a gizmo to snap. The **Perspective** menu in the viewport’s corner switches to orthographic top, front and side views. The toolbar’s sun and globe buttons add a **preview sun and environment**, which light the editor viewport until you add your own lights and `WorldEnvironment`; they never appear in the running game.

## 12.3 Meshes and models

A `MeshInstance3D` draws a `Mesh` resource. For blocking out levels and prototypes, Godot provides primitive meshes: `BoxMesh`, `SphereMesh`, `CapsuleMesh`, `CylinderMesh`, `PlaneMesh`, `PrismMesh` and `TorusMesh`.

**CSG** (constructive solid geometry) nodes such as `CSGBox3D` and `CSGCylinder3D` can be combined, subtracted and intersected under a `CSGCombiner3D` to sketch rooms and corridors quickly, and their **Use Collision** option makes them solid. They are slower than ordinary meshes, so use them to prototype, then replace them with modelled art.

For real models, use **glTF 2.0** (`.glb` binary or `.gltf` text), the format Godot supports best. Export from Blender or any modern 3D tool, drop the file into the project, and it imports as a scene you can instance. Godot also imports **FBX** directly (since Godot 4.3) and Blender’s **`.blend`** files if you tell the editor where Blender is installed (**Editor Settings > FileSystem > Import > Blender**).

Double-click an imported model to open **Advanced Import Settings**, where you can generate collision shapes, extract materials, set up animations, and change the root node type. Name suffixes in your 3D tool control import too: a mesh named `wall-col` gets a static collision body automatically.

The Asset Store (built into the editor since Godot 4.7, replacing the Asset Library) and sites such as Kenney and Poly Haven offer free models, textures and environment maps.

## 12.4 Materials

A material decides how a surface responds to light. The everyday choice is `StandardMaterial3D`, a **physically based** material: you describe what the surface is made of, and the renderer works out how it looks under any light.

| Property | Meaning | Typical values |
| --- | --- | --- |
| `albedo_color`, `albedo_texture` | Base colour | The surface’s colour without lighting |
| `metallic` | 0 for non-metals, 1 for bare metal | Almost always exactly 0 or 1 |
| `roughness` | 0 is a mirror finish, 1 is completely matte | Plastic 0.4, rubber 0.9, polished metal 0.2 |
| `normal_enabled`, `normal_texture` | Fakes small surface detail with a normal map | From a texture set |
| `emission_enabled`, `emission`, `emission_energy_multiplier` | Light the surface emits itself (glows with the glow effect) | Screens, lava, neon |
| `transparency` | How alpha is handled: disabled, alpha blend, alpha scissor and others | Glass, foliage |

Assign a material in the Inspector under the mesh’s **Surface Material Override** (per surface) or `material_override` (whole mesh), or on the mesh resource itself. Texture sets from Poly Haven and similar sites come as albedo, normal and “ORM” (occlusion, roughness, metallic packed together) images; `ORMMaterial3D` takes the packed image directly.

As with all resources, materials are shared. Duplicate one before changing it on a single object at runtime.

## 12.5 Lights and shadows

| Node | Light from | Use for |
| --- | --- | --- |
| `DirectionalLight3D` | A direction, as if infinitely far away; position does not matter | The sun or moon |
| `OmniLight3D` | A point, in all directions, within a range | Lamps, torches, explosions |
| `SpotLight3D` | A point, in a cone | Flashlights, stage lights |
| `AreaLight3D` | A rectangle (Godot 4.7 and later) | Windows, light panels, soft studio light |

Each light has `light_color`, `light_energy` and `shadow_enabled`. Shadows are off by default because they cost performance; turn them on for the sun and for the few lights that matter most. A directional light’s shadow quality over distance is controlled by its **Directional Shadow > Mode** and **Max Distance**.

Real-time lights light surfaces directly. Light that bounces between surfaces, called **global illumination**, makes scenes look far more natural. Godot offers several ways to get it:

| Technique | Renderer | Characteristics |
| --- | --- | --- |
| `LightmapGI` | All | Bakes lighting into textures in the editor; best quality and fastest at runtime; static scenery only |
| `VoxelGI` | Forward+ | Real-time bounce light within a box; good for interiors |
| SDFGI (in `Environment`) | Forward+ | Real-time bounce light for large open worlds |
| `ReflectionProbe` | All | Captures surroundings for reflections in a box |

Screen-space effects in the `Environment` add detail cheaply: SSAO darkens creases, SSR adds reflections on shiny floors, and since Godot 4.8 new Forward+ projects also use multi-bounce ambient occlusion by default.

## 12.6 The environment

Add a `WorldEnvironment` node with a new `Environment` resource to control everything that is not a specific light:

- **Background and sky.** Set **Background > Mode** to **Sky** and give the sky a `ProceduralSkyMaterial` (a configurable gradient sky with a sun disc), a `PhysicalSkyMaterial`, or a `PanoramaSkyMaterial` with an HDR image.
- **Ambient light.** Light that comes from everywhere, by default taken from the sky, so shadows are never pitch black.
- **Tonemap.** Converts the renderer’s high-dynamic-range colours to what the screen can show. `Linear` (the default) clips bright values; `Filmic`, `ACES` and `AgX` roll them off more naturally. AgX handles very bright, saturated colours best.
- **Glow.** Makes bright and emissive areas bleed light. Since Godot 4.6, glow is blended before tonemapping.
- **Fog and volumetric fog.** Distance fog adds depth; volumetric fog (Forward+) creates visible light shafts.

The quickest way to a good-looking start is the toolbar’s preview sun and environment menu: click **Add Sun to Scene** and **Add Environment to Scene** to turn the previews into real nodes you can edit.

## 12.7 Cameras

A `Camera3D` shows the world from its position, looking down its negative z axis. Key properties are `fov` (vertical field of view, 75 degrees by default), `near` and `far` (the clipping distances, 0.05 and 4000 metres), `projection` (perspective, orthogonal or frustum) and `current`.

Common camera setups:

- **First person:** the camera is a child of the player’s head node, rotated by mouse motion.
- **Third person:** the camera hangs off a `SpringArm3D`, which shortens automatically when a wall comes between the player and the camera, so the view is never blocked.
- **Orbit or strategy:** the camera is a child of a pivot node that rotates and moves, as in the worked example.

To find what is under the mouse in 3D, turn the 2D mouse position into a ray with `project_ray_origin()` and `project_ray_normal()`, then cast it into the physics world. `unproject_position()` goes the other way, giving the screen position of a 3D point, which is how you place a 2D health bar over a 3D enemy.

## 12.8 Worked example: a diorama with an orbit camera

Create a new project with the **Forward+** renderer and build `res://diorama.tscn`:

```text
Diorama (Node3D)                         diorama.gd
├── WorldEnvironment                     ProceduralSkyMaterial sky, tonemap AgX, SSAO on, glow on
├── Sun (DirectionalLight3D)             rotation (-50, -30, 0) degrees, shadows on
├── Ground (StaticBody3D)
│   ├── MeshInstance3D                   PlaneMesh, size 20 x 20, grey matte material
│   └── CollisionShape3D                 BoxShape3D, size (20, 0.2, 20), position y -0.1
├── Crate (StaticBody3D)                 position (0, 0.5, 0)
│   ├── MeshInstance3D                   BoxMesh 1 x 1 x 1, brown, roughness 0.8
│   └── CollisionShape3D                 BoxShape3D 1 x 1 x 1
├── Ball (StaticBody3D)                  position (2.5, 0.75, 1)
│   ├── MeshInstance3D                   SphereMesh radius 0.75, metallic 1, roughness 0.2
│   └── CollisionShape3D                 SphereShape3D radius 0.75
├── Lamp (OmniLight3D)                   position (-2, 2, 2), warm orange, range 6, shadows on
└── CameraRig (Node3D)                   camera_rig.gd; target: Crate
    └── Camera3D
```

Add a few more shapes with different materials (a glowing emissive cylinder looks good with glow on). Each pickable object needs a physics body and a collision shape, because picking works through the physics engine.

`res://camera_rig.gd`:

```gdscript
extends Node3D
## An orbit camera rig: right-drag to orbit, wheel to zoom, left-click to pick.

signal object_picked(object: Node3D)

@export var target: Node3D
@export var distance: float = 8.0
@export var min_distance: float = 3.0
@export var max_distance: float = 20.0
@export var mouse_sensitivity: float = 0.005
@export_range(-89.0, 0.0) var min_pitch_degrees: float = -80.0
@export_range(-89.0, 0.0) var max_pitch_degrees: float = -10.0
@export var follow_sharpness: float = 8.0

var _yaw: float = 0.0
var _pitch: float = deg_to_rad(-30.0)
var _pick_requested: bool = false
var _pick_position: Vector2

@onready var camera: Camera3D = $Camera3D


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		_yaw -= event.relative.x * mouse_sensitivity
		_pitch -= event.relative.y * mouse_sensitivity
		_pitch = clampf(_pitch, deg_to_rad(min_pitch_degrees), deg_to_rad(max_pitch_degrees))
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				distance = maxf(distance - 1.0, min_distance)
			MOUSE_BUTTON_WHEEL_DOWN:
				distance = minf(distance + 1.0, max_distance)
			MOUSE_BUTTON_LEFT:
				# Ray casts belong in the physics step, so remember the click for now.
				_pick_requested = true
				_pick_position = event.position


func _process(delta: float) -> void:
	if target != null:
		var weight := 1.0 - exp(-follow_sharpness * delta)
		global_position = global_position.lerp(target.global_position, weight)
	rotation = Vector3(_pitch, _yaw, 0.0)
	camera.position = Vector3(0.0, 0.0, distance)


func _physics_process(_delta: float) -> void:
	if _pick_requested:
		_pick_requested = false
		_pick(_pick_position)


func _pick(screen_position: Vector2) -> void:
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * 1000.0
	var query := PhysicsRayQueryParameters3D.create(from, to)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		object_picked.emit(hit["collider"])
```

`res://diorama.gd` reacts to picks by giving the picked object a random colour:

```gdscript
extends Node3D

@onready var camera_rig: Node3D = $CameraRig


func _ready() -> void:
	camera_rig.object_picked.connect(_on_object_picked)


func _on_object_picked(object: Node3D) -> void:
	var mesh := object.get_node_or_null("MeshInstance3D") as MeshInstance3D
	if mesh == null:
		return
	var material := StandardMaterial3D.new()
	material.albedo_color = Color.from_hsv(randf(), 0.7, 0.9)
	mesh.material_override = material
	camera_rig.target = object
```

Run it. Right-drag to orbit, scroll to zoom, and click an object to recolour it and make the camera glide over to it.

How the rig works:

- The rig is a pivot. The camera sits `distance` metres along the pivot’s local positive z axis, and since a camera looks down its own negative z, it always looks back at the pivot.
- Setting the pivot’s `rotation` to `(pitch, yaw, 0)` with the default YXZ order turns it about the vertical axis first (yaw), then tilts it (pitch), which is exactly an orbit. Pitch is clamped so the camera cannot flip over the top or go under the floor.
- `lerp(target, 1.0 - exp(-k * delta))` moves a fraction of the remaining distance each frame. Writing the fraction with `exp()` makes the smoothing identical at any frame rate; a fixed fraction such as `0.1` would make the camera faster on faster computers.
- Clicks are handled in two stages: the input callback stores the request, and the next physics step casts the ray, because the physics space is only safe to query during the physics step.

## Common mistakes

- **Models facing backwards.** Characters face +z by convention while `look_at()` aims -z. Rotate the model 180 degrees inside its scene, or use `look_at(target, Vector3.UP, true)`, whose third argument makes the model’s front face the target.
- **Scaling physics bodies.** As in 2D, resize collision shapes rather than scaling bodies.
- **Everything too dark or washed out.** Add a `WorldEnvironment` with a sky and choose a tonemapper; the preview environment does not exist in the game.
- **Shadows on every light.** Each shadowed light costs performance. Shadow the sun and a few key lights.
- **Huge or tiny imports.** Check your 3D tool’s units; Godot expects 1 unit to be 1 metre.
- **Picking objects that have no collision shape.** The ray only hits physics bodies.
- **Using Forward+ features in a web export.** The web uses the Compatibility renderer, which lacks SDFGI, VoxelGI and volumetric fog.

## Summary

- 3D uses metres with y up; cameras and lights look along -z, while models face +z.
- `Node3D` transforms are an origin plus a basis whose columns are the local axes.
- `MeshInstance3D` draws meshes; prototype with primitives and CSG; import models as glTF (or FBX and `.blend`).
- `StandardMaterial3D` is physically based: albedo, metallic, roughness, normal maps, emission.
- Directional, omni, spot and area lights light the scene; shadows cost performance; lightmaps, VoxelGI and SDFGI add bounced light.
- `WorldEnvironment` sets sky, ambient light, tonemapping, glow and fog.
- `Camera3D` with pivots and `SpringArm3D` builds first-person, third-person and orbit cameras; `project_ray_origin()` and `project_ray_normal()` turn the mouse into a ray.

## Exercises

1. A node’s `global_basis.z` is `(0, 0, 1)`. Which way is it facing in world terms if it is a camera? If it is an imported character?
2. Add a day-night cycle to the diorama: rotate the sun around the x axis through a full circle every 60 seconds, and lower its energy to zero while it is below the horizon.
3. Replace the orbit rig’s mouse wheel zoom with a smooth zoom that tweens `distance` towards the target value over 0.2 seconds.
4. Show the name of the picked object in a `Label` that floats above it on screen, using `unproject_position()`.
5. Build a small room from CSG nodes (a box with a smaller box subtracted, and a doorway cut out), light it with one `OmniLight3D` and a `VoxelGI`, and compare it with and without the `VoxelGI`.
6. Why must every object in the diorama have a collision shape for picking to work, when the meshes are perfectly visible?
