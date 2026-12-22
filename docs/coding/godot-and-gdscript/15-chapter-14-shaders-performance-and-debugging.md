# Chapter 14: Shaders, performance and debugging


This chapter covers three skills that separate a working prototype from a solid game. **Shaders** give you effects no ordinary property can: hit flashes, dissolves, waving grass. **Debugging** tools find out why something is wrong. **Profiling** finds out why something is slow, and the optimisation section lists the fixes that most often help. The chapter ends with a reusable hit-flash shader and a performance overlay.

## 14.1 What a shader is

A **shader** is a small program that runs on the graphics card, once for every vertex (a **vertex shader**) or every pixel (a **fragment shader**) of whatever is being drawn, thousands or millions of times per frame in parallel. Godot’s **shading language** looks like a simplified GLSL, and Godot fills in the boilerplate for you.

Each shader starts by declaring its type:

| `shader_type` | Used on | Typical effects |
| --- | --- | --- |
| `canvas_item` | 2D nodes and UI | Flashes, outlines, dissolves, palette swaps, screen effects |
| `spatial` | 3D meshes | Custom materials, water, dissolves, stylised lighting |
| `particles` | GPU particle systems | Custom particle motion |
| `sky` | Sky materials | Custom skies |
| `fog` | Fog volumes | Custom volumetric fog |

To use one, give a node a `ShaderMaterial` (in the `material` property for 2D, or a surface material for 3D), and give the material a new `Shader`. The shader editor opens at the bottom of the screen; since Godot 4.7 it previews the result as you type. Godot also has **visual shaders**, built by connecting nodes in a graph, which some artists prefer; they compile to the same thing.

Shader listings in this chapter are written in Godot’s shading language and were checked against its reference documentation; they are marked `glsl` for syntax highlighting only.

## 14.2 A 2D fragment shader: hit flash

A hit flash briefly turns a sprite white when it takes damage. Create `res://shaders/hit_flash.gdshader`:

```glsl
shader_type canvas_item;

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	// COLOR arrives holding the texture colour multiplied by the node's modulate.
	COLOR.rgb = mix(COLOR.rgb, flash_color.rgb, flash_amount);
}
```

Line by line:

- `uniform` declares a parameter that GDScript and the Inspector can set. `source_color` tells Godot the value is a colour (so the Inspector shows a colour picker and the colour is handled in the right colour space); `hint_range` gives a slider.
- `fragment()` runs for every pixel of the sprite. `COLOR` is that pixel’s colour, read and written in place.
- `mix(a, b, t)` blends from `a` to `b` by `t`. With `flash_amount` 0 the sprite is unchanged; with 1 it is pure white. Alpha is untouched, so the sprite’s shape is kept.

Drive it from GDScript with a tween on the material’s shader parameter:

```gdscript
extends Sprite2D
## Flashes white when hit. Needs a ShaderMaterial using hit_flash.gdshader.


func _ready() -> void:
	# Each sprite needs its own copy of the material, or every sprite flashes together.
	material = material.duplicate()


func flash() -> void:
	var tween := create_tween()
	tween.tween_property(material, "shader_parameter/flash_amount", 0.0, 0.25).from(1.0)
```

Shader parameters are reached as properties named `shader_parameter/<name>`, so tweens and `AnimationPlayer` tracks can animate them. `material.set_shader_parameter("flash_amount", 1.0)` sets one directly. `from(1.0)` starts the tween at 1 regardless of the current value. The `duplicate()` in `_ready()` is the resource-sharing lesson from Chapter 10 in action; ticking **Local to Scene** on the material does the same without code.

## 14.3 A vertex shader: swaying grass

Vertex shaders move geometry. This one sways a grass or plant sprite in the wind, moving its top and keeping its base still:

```glsl
shader_type canvas_item;

uniform float strength = 4.0;
uniform float speed = 2.0;

void vertex() {
	// UV.y is 0 at the top of the texture and 1 at the bottom.
	float sway = sin(TIME * speed + VERTEX.x * 0.05) * strength;
	VERTEX.x += sway * (1.0 - UV.y);
}
```

`VERTEX` is the vertex position in the node’s local space, `TIME` is seconds since the engine started, and multiplying by `1.0 - UV.y` applies full sway at the top edge and none at the bottom. Including `VERTEX.x` in the sine’s argument gives neighbouring plants slightly different timing.

## 14.4 A 3D shader: dissolve

A dissolve makes an object burn away, for enemy deaths or teleports. It needs a noise texture: in the shader parameter, create a `NoiseTexture2D` with a `FastNoiseLite` noise.

```glsl
shader_type spatial;

uniform vec4 base_color : source_color = vec4(0.8, 0.8, 0.8, 1.0);
uniform sampler2D noise_texture;
uniform float dissolve_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 edge_color : source_color = vec4(1.0, 0.5, 0.1, 1.0);
uniform float edge_width : hint_range(0.0, 0.2) = 0.05;

void fragment() {
	float noise = texture(noise_texture, UV).r;
	if (noise < dissolve_amount) {
		discard;
	}
	ALBEDO = base_color.rgb;
	float edge = 1.0 - smoothstep(0.0, edge_width, noise - dissolve_amount);
	EMISSION = edge_color.rgb * edge * 3.0;
}
```

`discard` throws a pixel away entirely, so pixels whose noise value is below `dissolve_amount` vanish; as the amount rises from 0 to 1, holes spread across the surface in the pattern of the noise. Pixels just above the threshold get a glowing emissive edge, which looks especially good with glow enabled in the environment. Tween `shader_parameter/dissolve_amount` from 0 to 1 over a second, then free the object.

## 14.5 Particles

Particle systems spray many small sprites or meshes for sparks, smoke, dust and magic. `GPUParticles2D` and `GPUParticles3D` simulate on the graphics card and take a `ParticleProcessMaterial` that controls direction, spread, velocity, gravity, scale and colour over the particle’s lifetime. The key node properties are `amount`, `lifetime`, `one_shot` (emit once, for bursts such as explosions), `explosiveness` (1 emits everything at once) and `emitting`. `CPUParticles2D` and `CPUParticles3D` do the same on the processor, for very old devices; any GPU particle node can be converted with the toolbar’s **Convert to CPUParticles** option.

A landing dust puff for the Chapter 8 player is a one-shot `GPUParticles2D` at the player’s feet, restarted from the `landed` signal: `$DustParticles.restart()`.

## 14.6 Debugging

When something goes wrong, the **Debugger** panel at the bottom of the editor is where you start.

**Read the error.** The **Errors** tab lists every error and warning with the script and line, and a stack trace showing which functions led there. The message usually names the problem exactly: “Invalid access to property or key ‘text’ on a base object of type ‘Nil’” means the variable you used was `null`, typically a node path that did not match.

**Print and log.** `print()` writes to the Output panel; `print_debug()` adds the script and line; `push_warning()` and `push_error()` appear in the Errors tab with a stack trace. `assert(condition, "message")` stops the game in debug builds if the condition is false, and does nothing in release builds, which makes it ideal for catching impossible states early.

**Breakpoints.** Click left of a line number in the script editor to set a breakpoint (a red dot), or write the `breakpoint` keyword in the code. When execution reaches it, the game pauses and the Debugger’s **Stack Trace** tab shows the call stack and every local and member variable, which you can inspect. Step through with **Step Into**, **Step Over**, **Continue** and, since Godot 4.6, **Step Out**.

**Inspect the running game.** While the game runs, the Scene dock shows a **Remote** tab with the live scene tree. Select any node to see and edit its current properties in the Inspector. With the embedded game view, you can also pause the game and click objects in it.

**Visual debugging.** The **Debug** menu toggles **Visible Collision Shapes**, **Visible Paths** and **Visible Navigation** for the next run. Most physics and navigation bugs become obvious once you can see the shapes.

**Release builds.** Errors in exported games print to the console and to a log file in `user://logs/`. Since Godot 4.5, turning on **Project Settings > Debug > Settings > GDScript > Always Track Call Stacks** keeps script backtraces even in release builds, so a player’s log can tell you where an error happened.

A systematic approach beats guessing: reproduce the bug reliably, form one hypothesis, test it with a print or a breakpoint, and only then change code. *Clean Code and Software Design* and *Git, the Command Line and Developer Tools* in this library cover debugging technique in general.

## 14.7 Profiling

Never optimise by guessing. Measure, find the biggest cost, fix it, measure again. Godot’s tools are in the Debugger panel:

- **Profiler:** press **Start**, play for a while, press **Stop**. It shows how much time each frame spent in each script function and engine system. Sort by **Self** time to find the functions that are expensive in themselves.
- **Visual Profiler:** a frame-by-frame breakdown of CPU and GPU time by rendering stage, for finding rendering bottlenecks.
- **Monitors:** live graphs of frames per second, frame time, physics time, object and node counts, memory, draw calls and more.
- **Network Profiler**, for multiplayer games.

The frame budget is the number to keep in mind: at 60 frames per second you have 16.7 milliseconds per frame for everything; at 120, 8.3. Godot 4.8 shows frame time panels in the 2D editor as well as the 3D one.

Your own measurements can join the monitors with `Performance.add_custom_monitor()`, and `Performance.get_monitor()` reads any monitor from code, as the worked example shows. Always profile an exported release build before concluding anything: debug builds and the editor add overhead.

## 14.8 Common optimisations

Once the profiler points at a cost, these are the fixes that most often apply:

| Cost | Fixes |
| --- | --- |
| Script time | Do work on events, not every frame; cache node references in `@onready` variables; type your code; disable processing (`set_process(false)`) on idle nodes; spread heavy work over frames or move it to a thread with `WorkerThreadPool` |
| Creating and freeing many objects | Reuse them from a pool (below) instead of instancing and freeing bullets every shot |
| Draw calls | Share materials and textures so Godot can batch 2D drawing; use `MultiMeshInstance3D` for thousands of identical meshes; let automatic mesh LOD simplify distant models |
| Lighting and shadows | Fewer shadowed lights; shorter shadow distances; bake static lighting with `LightmapGI` |
| Overdraw (many transparent layers) | Fewer overlapping transparent sprites and particles |
| Physics | Primitive shapes; fewer bodies; tight layers and masks; let bodies sleep |
| Off-screen work | `VisibleOnScreenEnabler2D` and `VisibleOnScreenEnabler3D` switch nodes off while not visible; occlusion culling hides objects behind walls in 3D |
| Texture memory | Compressed texture import (VRAM compression) for 3D; texture streaming (Godot 4.8) to load only the mip levels needed |

An object pool keeps a set of instances and recycles them:

```gdscript
class_name BulletPool
extends Node

@export var bullet_scene: PackedScene
@export var size: int = 64

var _free: Array[Node2D] = []


func _ready() -> void:
	for i in size:
		var bullet := bullet_scene.instantiate() as Node2D
		_deactivate(bullet)
		add_child(bullet)


func take() -> Node2D:
	if _free.is_empty():
		return null  # Pool exhausted; the caller skips this shot.
	var bullet: Node2D = _free.pop_back()
	bullet.visible = true
	bullet.process_mode = Node.PROCESS_MODE_INHERIT
	return bullet


func give_back(bullet: Node2D) -> void:
	_deactivate(bullet)


func _deactivate(bullet: Node2D) -> void:
	bullet.visible = false
	bullet.process_mode = Node.PROCESS_MODE_DISABLED
	_free.append(bullet)
```

A disabled node gets no process callbacks. A bullet calls `give_back()` on the pool instead of `queue_free()` when it hits something or leaves the screen. Pooling matters most for objects created many times per second; for a handful of enemies per level, instancing and freeing is fine. If bullets have physics bodies, also disable their collision shapes while pooled.

## 14.9 Worked example: a debug overlay

This overlay shows live performance numbers over any scene and can be toggled with a key. Add an input action `toggle_debug` bound to F3. Make a scene with a `CanvasLayer` root and a `Label` child positioned at the top left (give the label a dark outline in its theme overrides so it is readable on any background), save it as `res://debug/debug_overlay.tscn`, and register the scene (not just the script) as an autoload named `DebugOverlay` so it exists in every scene.

```gdscript
extends CanvasLayer

@onready var label: Label = $Label


func _ready() -> void:
	layer = 100
	visible = false
	Performance.add_custom_monitor(&"game/enemies", _count_enemies)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_debug"):
		visible = not visible


func _process(_delta: float) -> void:
	if not visible:
		return
	label.text = "FPS: %d\nProcess: %.2f ms\nPhysics: %.2f ms\nObjects: %d\nDraw calls: %d\nEnemies: %d" % [
		Engine.get_frames_per_second(),
		Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.OBJECT_COUNT),
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		_count_enemies(),
	]


func _count_enemies() -> int:
	return get_tree().get_node_count_in_group("enemies")
```

Press F3 in any scene to see the numbers; the custom `game/enemies` monitor also appears in the Debugger’s **Monitors** tab, graphed over time alongside the built-in ones. `TIME_PROCESS` and `TIME_PHYSICS_PROCESS` are in seconds, hence the multiplication by 1000. Layer 100 keeps the overlay above all game UI, and the early return means it costs almost nothing while hidden.

To use the hit flash from Section 14.2 in Sky Hopper, give the player’s sprite the shader material and call `flash()` from `take_damage()`; give slimes the dissolve-style squash or a flash before they are freed.

## Common mistakes

- **Shared shader materials.** Changing a parameter on one object changes all of them. Duplicate the material or use Local to Scene.
- **Writing `ALBEDO` in a `canvas_item` shader** or `COLOR` in a `spatial` shader. Each shader type has its own built-in variables; check the reference for the type you are writing.
- **Optimising without profiling.** Most guesses about what is slow are wrong. Measure first.
- **Profiling in the editor only.** Export a release build and measure there before deciding.
- **Leaving prints in hot code.** `print()` every frame is slow and floods the Output panel.
- **Ignoring warnings.** Many runtime bugs were announced earlier by a warning in the editor or the Errors tab.

## Summary

- Shaders run on the GPU per vertex or per pixel; Godot’s shading language uses `shader_type`, `uniform` parameters and functions such as `vertex()` and `fragment()`.
- `canvas_item` shaders write `COLOR` and `VERTEX`; `spatial` shaders write `ALBEDO`, `EMISSION` and friends; `discard` drops pixels.
- Animate shader parameters through `shader_parameter/<name>` with tweens or `AnimationPlayer`.
- GPU particles create sparks, smoke and dust; one-shot particles make bursts.
- Debug with the Errors tab, prints, `assert()`, breakpoints, the remote scene tree and visible collision shapes.
- Profile with the Profiler, Visual Profiler and Monitors; optimise only what measurement shows is expensive; pools, batching, culling and fewer shadows are common wins.

## Exercises

1. Write a `canvas_item` shader that draws a sprite in greyscale, with a `uniform float amount` that blends between full colour and full grey. (Hint: a common greyscale weight is `dot(COLOR.rgb, vec3(0.299, 0.587, 0.114))`.)
2. Add a `uniform float speed` to the grass shader so each instance can sway at its own rate, and explain why changing it on one plant changes them all unless you duplicate the material.
3. Use the dissolve shader on the chaser from Chapter 13: when it is defeated, tween `dissolve_amount` from 0 to 1 over 0.8 seconds, then free it.
4. Add a one-shot `GPUParticles2D` dust burst to Sky Hopper’s player, triggered by the `landed` signal.
5. Run Sky Hopper with the profiler and identify the three most expensive script functions. Is any of them worth optimising? Justify your answer with the frame budget.
6. A bug report says “the game sometimes crashes when a coin is collected at the same moment as the player dies”. Describe step by step how you would investigate it with Godot’s debugging tools.
