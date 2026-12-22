# Appendix C: Glossary


**Anchor.** The point of a `Control`’s parent rectangle, from 0 to 1 on each axis, that each edge of the control is measured from. Anchor presets such as **Full Rect** set all four at once.

**AnimatableBody.** A physics body (`AnimatableBody2D`, `AnimatableBody3D`) moved by code or animation rather than by physics, which still pushes and carries characters correctly. Used for moving platforms.

**Atlas.** One texture holding many images, such as the tiles of a tile set or the frames of an animation.

**Autoload.** A scene or script that Godot adds to the root of the tree when the game starts and keeps across scene changes, reachable everywhere by its name. Godot’s version of a singleton.

**Await.** The GDScript keyword that pauses a function until a signal is emitted or another coroutine finishes, then resumes it.

**Basis.** The rotation and scale part of a 3D transform: three vectors giving the directions of the local x, y and z axes.

**Bus.** A channel in the audio mixer through which sounds pass, with its own volume and effects. Every project has a **Master** bus.

**Callable.** A value that refers to a function, so it can be stored, passed and called later, as in `button.pressed.connect(_on_pressed)`.

**CanvasItem.** The base class of everything drawn in 2D: `Node2D` and `Control` both inherit from it.

**CanvasLayer.** A node that draws its children on a separate 2D layer, unaffected by the main camera. Used for HUDs and menus.

**CharacterBody.** A physics body (`CharacterBody2D`, `CharacterBody3D`) moved by your code through `move_and_slide()`, which handles sliding along walls and floors.

**Collision layer and mask.** The layers an object is on, and the layers it detects. Two objects interact when one’s mask includes the other’s layer.

**Compatibility renderer.** Godot’s OpenGL-based renderer, needed for web exports and very old hardware.

**Container.** A `Control` that positions and sizes its children automatically, such as `VBoxContainer` or `MarginContainer`.

**Coroutine.** A function that uses `await`, so it can pause and resume across frames.

**Coyote time.** A short grace period after leaving a ledge during which a jump still works.

**CSG.** Constructive solid geometry: nodes that combine simple 3D shapes by union, subtraction and intersection, useful for prototyping levels.

**Delta.** The time in seconds since the previous call of `_process()` or `_physics_process()`. Multiplying speeds by it makes movement independent of frame rate.

**Deferred call.** A call queued to run at the end of the current frame, with `call_deferred()` or `set_deferred()`, used when changing something immediately is unsafe, such as physics state inside a physics callback.

**Editor script.** A script extending `EditorScript` that runs once in the editor with **File > Run**, handy for experiments and tools.

**Export (variable).** A script variable marked `@export`, shown and editable in the Inspector and saved with the scene.

**Export (project).** Building a playable game for a platform from the project, using export templates and an export preset.

**Export template.** A prebuilt copy of the Godot engine without the editor, for one platform, into which your project is packed when you export.

**Feature tag.** A label describing the platform or build (`windows`, `web`, `mobile`, `debug`, or your own such as `demo`), tested with `OS.has_feature()` and usable to override project settings.

**Forward+.** Godot’s most capable renderer, for desktop 3D, with clustered lighting and advanced effects such as SDFGI and VoxelGI. It needs Vulkan, Direct3D 12 or Metal.

**Fragment shader.** The part of a shader that runs for every pixel drawn, deciding its colour.

**GDExtension.** Godot’s system for adding native code, written in C++, Rust or other languages, as libraries the engine loads without recompiling it.

**GDScript.** Godot’s built-in scripting language, designed for the engine, with optional static typing.

**glTF.** An open 3D file format (`.gltf`, `.glb`) and Godot’s preferred format for importing models, materials and animations.

**Group.** A named tag that any number of nodes can belong to, used to find or call them together.

**Inherited scene.** A scene based on another scene, which keeps its structure and can override properties and add nodes.

**Input action.** A named input, such as `jump`, mapped to one or more keys, buttons or axes in the input map, so code never refers to physical keys.

**Instance (scene).** A copy of a scene placed in another scene or created with `instantiate()`.

**Jolt.** The physics engine Godot uses by default for new 3D projects since 4.6.

**Jump buffering.** Remembering a jump press for a short time before landing so that it still triggers on landing.

**Material.** A resource that describes how a surface is drawn: colour, roughness, metallic, textures, or a custom shader.

**Navigation mesh.** A simplified mesh of the walkable surfaces in a level, baked from its geometry and used to find paths.

**Node.** The basic building block of a Godot game. Every object in a scene is a node of some type, arranged in a tree.

**NodePath.** A path through the scene tree from one node to another, such as `"../HUD/ScoreLabel"`.

**Object picking.** Detecting which physics object is under the mouse, using ray casts or the built-in picking of areas and bodies.

**PackedScene.** The resource type of a saved scene, which can be instantiated many times.

**Physics process.** The fixed-rate update, `_physics_process()`, 60 times a second by default, where movement and physics code belongs.

**Process mode.** A node’s setting that decides whether it runs when the game is paused.

**Profiler.** The debugger tab that measures how long each function and engine system takes per frame.

**RefCounted.** The base class for objects freed automatically when no variable refers to them any more. `Resource` inherits from it.

**Resource.** A data object that can be saved as a file (`.tres` or `.res`) and shared: textures, sounds, materials, scenes and your own custom data types.

**RigidBody.** A physics body (`RigidBody2D`, `RigidBody3D`) moved by the physics engine through forces, impulses and gravity.

**Scene.** A saved tree of nodes that can be run on its own or instanced inside other scenes.

**Scene tree.** The tree of all nodes currently in the running game, managed by `SceneTree`.

**Shader.** A small program that runs on the graphics card to position vertices and colour pixels.

**Signal.** A message a node emits when something happens, which any number of functions can connect to.

**SpringArm3D.** A node that keeps its children at a set distance along a ray, pulling them in when something is in the way; used to stop third-person cameras going through walls.

**Static typing.** Declaring the types of variables, parameters and return values, so the editor can catch mistakes early and GDScript can run faster.

**StyleBox.** A resource that draws the background of a `Control`, such as a flat colour with borders and rounded corners.

**Theme.** A resource holding the styles, fonts, colours and sizes used by controls, applied to a branch of the tree or the whole project.

**TileMapLayer.** The node that draws one layer of a grid of tiles from a `TileSet`, with optional collision, navigation and custom data per tile.

**TileSet.** The resource describing the tiles a `TileMapLayer` can use: their textures, shapes and properties.

**Transform.** The position, rotation and scale of a node, relative to its parent (`transform`) or to the world (`global_transform`).

**Tween.** An object that animates a property from its current value to a target over time, created with `create_tween()`.

**Uniform.** A shader variable set from outside the shader, such as from the Inspector or GDScript.

**`user://`.** The writable folder for a game’s saves and settings, in an operating-system-specific location.

**`res://`.** The project folder. Read-only in exported games.

**Vertex shader.** The part of a shader that runs for every vertex, deciding where it is drawn.

**Viewport.** A surface the engine renders into. The game window is the root viewport; `SubViewport` nodes render to textures.

**VoxelGI.** A global illumination node that bakes a voxel representation of nearby geometry so light bounces off surfaces in real time, in the Forward+ renderer.
