# Blender for Game Developers

*Modeling, materials, animation, export and Python scripting for game-ready 3D assets*

Dec 22, 2026 · @Mark Gidley

## Preface

This book teaches you to make 3D assets for games with Blender, and then to automate that work with Python. By the end you will have modeled, unwrapped, textured, rigged and animated a small walking mech, exported it to a game engine and the web, and written the scripts and the add-on that rebuild and check it with one command.

Blender is free, open source and runs on Windows, macOS and Linux. It covers the whole asset pipeline in one program: modeling, sculpting, UV mapping, painting, texture baking, rigging, animation, rendering, compositing and video editing. For a game developer two things set it apart. It exports clean glTF 2.0, the open format that three.js, Godot, Unreal and Unity (through a package) all read. And almost everything in it is reachable from Python, so any job you do twice by hand can become a script, and any script can become a button.

It belongs to the game development part of the Coding section of this library and is written to be read alongside the other books there:

| Book | How it connects to this one |
| --- | --- |
| *Game Programming Fundamentals* | Coordinate systems, transforms, frame budgets and why triangle counts matter |
| *Browser 3D Games with three.js* | Loading the `.glb` files this book exports and playing their animations in a browser |
| *Unity and C#* | Importing FBX or glTF assets, Mecanim animation clips and prefabs |
| *Godot and GDScript* | Godot's native glTF import, AnimationPlayer and scene inheritance |
| *Game AI* | Bringing characters like the Walker to life once they are in the engine |
| *Programming Fundamentals with Python* | The Python you need for chapters 13 to 16 |

### Who it is for

1. **Game programmers** who need to make or fix their own assets and want to understand what artists hand them.
2. **Technical artists** who want to automate the boring parts of the pipeline with Python.
3. **Hobbyists and students** making their first 3D game, who need one book that goes from an empty scene to an animated character in an engine.
4. **Developers moving from other tools** such as Maya or 3ds Max who want Blender's way of doing familiar things.

You need no 3D experience. For chapters 13 to 16 you should be comfortable with Python functions, classes, lists and dictionaries. Every chapter before that also shows the Python behind what you do with the mouse, so you can learn the API gradually.

### What you will build: the Walker

The running project is the Walker, a small two-legged scrap mech about 1.7 m tall. It is simple enough to model in an afternoon and rich enough to exercise every stage of a real asset pipeline:

1. A blockout built from boxes and cylinders, then detailed with modifiers (chapters 3 and 4).
2. One game-ready mesh of 1,920 triangles with rigid bone weights (chapter 5).
3. UVs with even texel density, scuffed paint built from shader nodes, then baked to textures (chapters 6 to 8).
4. An armature with inverse kinematics on the legs, a looping walk cycle and an idle (chapters 9 and 10).
5. A lit render, a `.glb` for the web and Godot and an `.fbx` for Unity (chapters 11 and 12).
6. Scripts, a procedural armour-plate generator, a validation add-on and a command-line batch exporter (chapters 13 to 16).

Each project step has a script that builds it from the previous step's `.blend` file, so you can follow along by hand, by script, or both. If you get lost, run the scripts up to the chapter you are on and continue from the saved file.

![The finished Walker, rendered in Cycles by the chapter 11 script at frame 7 of its walk cycle.](images/blender/fig_walker_render.png)

### How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| Foundations | 1 to 2 | The interface, navigation, and how a scene is built from objects and data-blocks |
| Modeling | 3 to 5 | Edit Mode tools, modifiers, and the rules that make a mesh game-ready |
| Surfacing | 6 to 8 | UV unwrapping, PBR materials with shader nodes, and baking them to textures |
| Motion | 9 to 10 | Armatures, weights, IK, keyframes, the Graph Editor, actions and the NLA |
| Output | 11 to 12 | Lighting and rendering, and exporting to engines and the web |
| Automation | 13 to 16 | The bpy API, bmesh and procedural assets, add-ons and extensions, Geometry Nodes and headless pipelines |

Appendix A has full solutions to every exercise. Appendix B is a shortcut reference, Appendix C a glossary and Appendix D the references.

### Versions and how the code was tested

The book targets **Blender 5.3**, released on 10 November 2026, and was checked against 5.3.1. Blender 5.2 is the current long-term support (LTS) release, released on 14 July 2026 and supported until July 2028. Studios that need a fixed version for a whole project usually choose the LTS. Almost everything here works in 5.2 too, and the few differences are pointed out where they matter.

Every Python listing marked with an output block was run with the `bpy` module 5.3.1 from the Python Package Index, which is Blender itself packaged as a Python module, on Python 3.13. The outputs you see are pasted from those runs, with Blender's own log lines (timestamps, "Info: Saved" notices and exporter progress) trimmed and long folder paths shortened. Timings will differ on your machine. Three things could not be run in that headless test environment and are marked where they appear: EEVEE renders, which need a GPU, the `blender` command-line program itself (the same scripts were run through the module instead), and the JavaScript, GDScript and C# snippets, which belong to other programs.

Blender 5.0 broke parts of the Python API that most online tutorials still use. Actions no longer have `action.fcurves`, the compositor's `scene.node_tree` is gone, and the EEVEE engine is called `BLENDER_EEVEE` again. In 5.3 the inputs of a Geometry Nodes modifier moved too. When a listing in this book disagrees with an older tutorial, the book's version is the one that runs on 5.3.

### How to use this book

Read chapters 1 to 12 in order if you are new to Blender, doing each step by hand. Programmers who already know the interface can skim chapters 1 to 4 and read the code. Each chapter ends with three exercises. Try them before you read the solutions in Appendix A.

Keyboard shortcuts are written like **Ctrl+B**. "Numpad 1" means the 1 key on the number pad, which is different from the 1 above the letters. On a laptop without a number pad, turn on **Edit > Preferences > Input > Emulate Numpad**.

## Chapter 1: Getting started

Blender's interface looks dense, but it is built from one idea repeated: a window divided into areas, each showing an editor, each editor with its own header, regions and shortcuts. Learn that idea, three ways to move the view and the four transform keys, and you can find your way around everything else in this book.

### 1.1 Installing Blender

Download Blender from blender.org. You have three sensible choices:

1. **The current release (5.3)** for learning and new personal projects. This book is written for it.
2. **The LTS release (5.2)** for a team project that must not change version halfway through. LTS releases get bug fixes for two years.
3. **Steam or the Microsoft Store** if you want automatic updates. These are the same program.

Blender is portable: on Windows and Linux you can unzip it anywhere and run it, and several versions can sit side by side. Each version keeps its own preferences and add-ons in a folder named after the version, such as `5.3`, inside your user configuration folder. When you install a new version it offers to copy settings from the previous one.

For automation you can also install Blender as a Python module with `pip install bpy`. This gives you `import bpy` inside an ordinary Python 3.13 program, with no window. Chapter 16 uses it for pipelines and tests, and it is how every script in this book was tested. It is not a replacement for the full program while you learn, because there is no viewport to look at.

### 1.2 The first look

When Blender starts you see a splash screen. Click outside it and you are in the **Layout** workspace with a cube, a camera and a light. The screen is split into areas:

| Area | Editor | What it is for |
| --- | --- | --- |
| Centre | 3D Viewport | Looking at and editing the scene |
| Top right | Outliner | The tree of everything in the scene |
| Bottom right | Properties | Settings for the active object, its data, materials, modifiers, render and more |
| Bottom | Timeline | Playing animation and setting keyframes |

Along the top are **workspaces**: tabs such as Layout, Modeling, UV Editing, Texture Paint, Shading, Animation and Scripting. A workspace is just a saved arrangement of areas. Switching to Shading does not change your scene, only which editors you see.

Every area has an editor-type menu at its top-left corner. Any area can become any editor. You can split an area by dragging from its corner, and join two by dragging a corner over a neighbour. **Ctrl+Space** maximises the area under the mouse and restores it again.

Inside the 3D Viewport there are two side regions. **T** toggles the toolbar on the left. **N** toggles the sidebar on the right, which shows exact numbers for the active object's location, rotation, scale and dimensions, and holds tabs that add-ons add. Chapter 15 puts its own tab there.

### 1.3 Moving around

You will move the view thousands of times an hour, so learn the mouse and number pad together:

| Action | Mouse | Keyboard |
| --- | --- | --- |
| Orbit | Middle mouse drag | Numpad 2, 4, 6, 8 |
| Pan | Shift + middle mouse drag | Ctrl + Numpad 2, 4, 6, 8 |
| Zoom | Scroll wheel, or Ctrl + middle mouse drag | Numpad + and − |
| Front, right, top views | | Numpad 1, 3, 7 (Ctrl for back, left, bottom) |
| Camera view | | Numpad 0 |
| Toggle perspective and orthographic | | Numpad 5 |
| Frame the selection | | Numpad . (period) |
| Frame everything | | Home |

The navigation gizmo at the top right of the viewport does the same with the mouse: drag it to orbit, click an axis ball to snap to that view. A trackpad works too; set it up under **Edit > Preferences > Navigation**.

Blender's world is **Z up**: Z points to the sky, Y points away from you in front view, X points right. The front of a character faces −Y, so that Numpad 1 shows its face. Remember this when you export, because most game engines are Y up, and chapter 12 is about converting between the two.

### 1.4 Selecting and transforming

Left click selects. Shift+click adds to the selection or removes from it. **A** selects all, **Alt+A** deselects all, and **B** drags a box. The last object you clicked is the **active** object, drawn with a brighter outline. Many tools act on the active object only, and some, such as Join, use the active object as the target. Knowing which object is active will save you hours of confusion.

The four transform keys work on whatever is selected:

1. **G** to grab (move), **R** to rotate, **S** to scale.
2. Press **X**, **Y** or **Z** while transforming to lock to that axis. Press it twice to use the object's own local axis.
3. Type a number to enter an exact value: **G Z 0.5 Enter** moves up half a metre.
4. Hold **Ctrl** to snap to the grid, and **Shift** for fine control.
5. Right click or **Esc** cancels; left click or **Enter** confirms.

After most operations a small **Adjust Last Operation** panel appears at the bottom left of the viewport. You can change the operation's settings there after the fact, such as the number of segments of a bevel. It is one of Blender's best features and the reason you rarely need to undo and redo.

**F3** opens the menu search. Type any part of an operation's name and press Enter. If you forget a shortcut, F3 finds the command and shows the shortcut beside it. **Ctrl+Z** undoes and **Shift+Ctrl+Z** redoes.

### 1.5 Preferences worth changing

Open **Edit > Preferences**. These settings help game work:

| Setting | Where | Why |
| --- | --- | --- |
| Emulate Numpad | Input | For laptops without a number pad |
| Auto Depth and Zoom to Mouse Position | Navigation | Orbiting and zooming follow what is under the cursor |
| Undo Steps | System | Raise from 32 if you have memory to spare |
| Python Tooltips | Interface > Display | Hover tooltips show the Python name of every setting, which chapters 13 to 16 rely on |
| Developer Extras | Interface > Display | Adds Python-related menu items such as Copy Data Path |

Preferences save automatically unless you turn that off in the hamburger menu at the bottom left of the Preferences window.

### 1.6 Files, units and saving

A Blender file (`.blend`) holds everything: scenes, objects, meshes, materials, animation and, if you choose, packed images. **Ctrl+S** saves. Blender keeps the previous save as `name.blend1`, which has rescued many projects.

Set the scene's units before modeling anything for a game. In **Properties > Scene > Units**, keep the unit system **Metric** and the unit scale **1.0**. One Blender unit is then one metre. glTF defines its units as metres, and Godot, Unity and Unreal all convert correctly from metre-scale assets on import. Building at the wrong scale and fixing it at export time causes most of the "my character is 100 times too big" problems you will read about online.

### 1.7 Your first script

Switch to the **Scripting** workspace. It has a Python Console, a Text Editor and an Info editor that logs the Python behind your clicks. Move the cube with G and look at the Info editor: you will see a line like `bpy.ops.transform.translate(value=(...))`. Everything you do by hand has a Python equivalent.

Click **New** in the Text Editor, type the script below and press **Alt+P** (or the Run button). The output appears in the system console. On Windows open it with **Window > Toggle System Console**; on macOS and Linux start Blender from a terminal to see it.

```python
# file: hello_bpy.py
import sys
import bpy

print("Blender version:", bpy.app.version_string)
print("Python version: ", sys.version.split()[0])
print("Running headless:", bpy.app.background)
print("Objects in scene:", len(bpy.context.scene.objects))
print("Data-blocks loaded:", len(bpy.data.objects), "objects,",
      len(bpy.data.meshes), "meshes,", len(bpy.data.scenes), "scene")
```

Run headless, with no window, from a folder containing the script, you would type `blender --background --factory-startup --python hello_bpy.py`. Run through the `bpy` module, which starts with an empty scene, it printed:

Output:

```text
Blender version: 5.3.1
Python version:  3.13.18
Running headless: True
Objects in scene: 0
Data-blocks loaded: 0 objects, 0 meshes, 1 scene
```

`bpy.app` describes the running Blender. `bpy.context` describes what you are working on right now. `bpy.data` holds every data-block in the file. The next chapter explains what those are, because they are the key to both the interface and the API.

### Exercises

1. **Custom workspace.** Make a workspace for modeling game assets: a large 3D Viewport, an Outliner, a Properties editor and a second, small 3D Viewport locked to the camera view. Save it into your startup file with **File > Defaults > Save Startup File**. Explain what else that command saves.
2. **Find it with F3.** Without using any menu, use F3 to find the commands that (a) shade the selected object smooth, (b) apply its scale and (c) toggle wireframe in the viewport. Write down the shortcut F3 shows for each.
3. **Read the Info log.** In the Layout workspace add a UV sphere, scale it to 2 on Z, and give it a red material. Copy the lines the Info editor logged, paste them into the Text Editor, delete the sphere and run them. Which steps reproduce exactly, and which do not, and why?

## Chapter 2: Scenes, objects and data-blocks

Every thing in a Blender file is a **data-block**: an object, a mesh, a material, an image, an action, a camera, a world. Data-blocks link to each other by reference. An **object** is a data-block that places something in the scene, with a location, rotation and scale; the thing itself, such as a mesh, lives in a separate data-block that several objects can share. Once you understand this split, linked duplicates, instancing, the Outliner, "apply scale" and the Python API all make sense.

### 2.1 Objects and their data

Select the default cube and look at the Properties editor. The orange square tab is the **Object** tab: name, transform, parent, visibility. The green triangle tab is the **Object Data** tab, here the mesh: vertex groups, UV maps, shape keys, attributes. The cube object is named "Cube" and its mesh is also named "Cube", but they are two data-blocks and you can rename them separately.

Object types include:

| Object type | Data-block it uses | Game use |
| --- | --- | --- |
| Mesh | Mesh | Everything you can see |
| Armature | Armature | Skeletons for skinned characters |
| Empty | none | Pivots, sockets, markers, parents |
| Camera, Light | Camera, Light | Renders, cut scenes, baking light |
| Curve | Curve | Paths, cables, bevelled pipes |

An Empty has no data at all. Game developers use empties as attachment points: a muzzle position on a gun, a socket for a hat, a spawn marker. They export to glTF as plain nodes your engine can find by name.

### 2.2 Shared data: duplicates and instances

**Shift+D** duplicates an object and its mesh: two independent objects. **Alt+D** makes a **linked duplicate**: a new object that uses the same mesh. Edit one and the other changes too. The Object Data tab shows a number beside the mesh name when more than one user shares it; click the number to make that object's copy single-user.

Linked duplicates are how you should place repeated props, such as a crate used fifty times in a level. The file stores one mesh, and a glTF export writes one mesh that all fifty nodes reference, which the engine can draw with instancing.

### 2.3 Collections and the Outliner

**Collections** group objects, like folders, except that one object can be in several collections. Every scene has a root collection, the **Scene Collection**, and you create others with **M** (move to collection) or in the Outliner. Each collection has checkboxes to exclude it from the view layer, hide it in the viewport and disable it in renders. Use collections to separate what ships from what does not: a `Game` collection for exported assets, a `Work` collection for high-poly sources and reference images.

In the Outliner, filter by type and search by name when a scene grows. Click the small icons to toggle visibility and selectability per object. Right-click gives you delete, rename and select-hierarchy commands.

### 2.4 Transforms, parents and origins

Every object has a **location**, **rotation** and **scale**, stored relative to its parent, and an **origin**, the orange dot that is the pivot for those transforms. Together they make the object's **matrix**. The mesh's vertices are stored relative to the origin, in the object's own local space.

**Ctrl+P** parents the selected objects to the active one. Children then move, rotate and scale with the parent. A parent's scale also scales its children, which is why a lid placed half a metre above a crate that is scaled 2 on Z ends up a metre above it.

The origin matters for games: the engine rotates and places the object around it. Put a door's origin on its hinge, a character's between its feet on the floor, a weapon's on its grip. Use **Object > Set Origin** to move it to the 3D cursor, the geometry's centre or the bounds' centre. **Shift+S** snaps the 3D cursor to the selection or the world origin first.

### 2.5 Applying transforms

The most common game-asset bug is an unapplied scale. Scaling an object in Object Mode leaves its mesh unchanged and records the scale on the object. The object looks right, but tools that work on the mesh, such as Bevel, Solidify, UV unwrapping and physics, see the unscaled size, and some exporters and engines handle non-uniform scale badly with skinning.

**Ctrl+A > Scale** (or **All Transforms**) bakes the object's scale into the mesh vertices and resets scale to 1. Do it before you add modifiers, before you rig, and before you export. The one case where you must not is a linked duplicate whose mesh is shared, because applying would change every other user; Blender warns you and asks to make the data single-user first.

### 2.6 The same ideas in Python

This script builds a mesh from raw vertex and face lists, uses it for two objects, parents an empty, and applies a scale by hand. Read the comments, then compare each step with what you did with the mouse.

```python
# file: scene_data.py
import bpy
from mathutils import Vector

def reset_scene():
    """Remove every object, mesh and collection we might have made before."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)

reset_scene()
scene = bpy.context.scene

# 1. One mesh data-block: a unit cube built from raw vertex and face lists.
verts = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
mesh = bpy.data.meshes.new("CrateMesh")
mesh.from_pydata(verts, [], faces)

# 2. Two objects sharing that mesh (a "linked duplicate", Alt+D in the UI).
props = bpy.data.collections.new("Props")
scene.collection.children.link(props)
crate_a = bpy.data.objects.new("Crate_A", mesh)
crate_b = bpy.data.objects.new("Crate_B", mesh)
for ob in (crate_a, crate_b):
    props.objects.link(ob)
crate_b.location = (2.0, 0.0, 0.0)
crate_b.scale = (1.0, 1.0, 2.0)
print("Mesh users:", mesh.users, "| objects using it:",
      sorted(o.name for o in bpy.data.objects if o.data == mesh))

# 3. Parenting: a lid that follows Crate_B.
lid = bpy.data.objects.new("Lid", None)          # an Empty has no data
props.objects.link(lid)
lid.parent = crate_b
lid.location = (0.0, 0.0, 0.5)                    # in the parent's space
bpy.context.view_layer.update()                   # refresh matrix_world
print("Lid local Z:", lid.location.z, "| world Z:", round(lid.matrix_world.translation.z, 3))

# 4. Object scale versus mesh size: dimensions include the object scale.
print("Crate_B dimensions:", tuple(round(d, 3) for d in crate_b.dimensions))
print("Crate_B scale:     ", tuple(crate_b.scale))

# 5. "Apply scale" by hand: bake the scale into a *copy* of the mesh.
crate_b.data = mesh.copy()                        # give B its own mesh first
crate_b.data.transform(crate_b.matrix_basis.to_3x3().to_4x4())
crate_b.scale = (1.0, 1.0, 1.0)
print("After apply -> scale:", tuple(crate_b.scale),
      "dimensions:", tuple(round(d, 3) for d in crate_b.dimensions))
print("Shared mesh users now:", mesh.users)

# 6. Every property has a data path you can resolve from its ID.
vert = crate_b.data.vertices[7]
path = vert.path_from_id("co")
print("Data path:", repr(path), "->", tuple(crate_b.data.path_resolve(path)))
```

Output:

```text
Mesh users: 2 | objects using it: ['Crate_A', 'Crate_B']
Lid local Z: 0.5 | world Z: 1.0
Crate_B dimensions: (1.0, 1.0, 2.0)
Crate_B scale:      (1.0, 1.0, 2.0)
After apply -> scale: (1.0, 1.0, 1.0) dimensions: (1.0, 1.0, 2.0)
Shared mesh users now: 1
Data path: 'vertices[7].co' -> (0.5, 0.5, 1.0)
```

Notice four things in that output:

1. `mesh.users` is 2 because two objects reference one mesh.
2. The lid's world Z is 1.0 although its local Z is 0.5, because its parent's Z scale is 2.
3. Applying the scale left the dimensions at 2 m but reset scale to 1, and Crate_B now has its own mesh, so the shared mesh has one user left.
4. Every property has a **data path**, a string such as `vertices[7].co`, relative to the data-block that owns it. Drivers, animation and the API all address properties this way. Chapter 13 returns to it.

When you write scripts, prefer `bpy.data` and object properties, as here, over calling operators such as `bpy.ops.object.transform_apply`. Operators work on the current selection and context, exactly like the user's clicks, which makes them fragile in scripts. Chapter 13 explains when each is the right choice.

### 2.7 Running project: set up the Walker file

Start the Walker project with a clean file:

1. **File > New > General**, then delete the default cube, light and camera (select all with A, then X).
2. In **Scene > Units** check Metric and unit scale 1.0.
3. Create two collections, `Walker` and `Reference`. Put a 1.8 m tall box in `Reference` as a size guide for a person, and disable it in renders.
4. Save as `walker.blend` in a new project folder. The scripts in this book read and write their files in the current folder, so keep everything for the project there.

### Exercises

1. **A row of instances.** Make a 1 m crate and use Alt+D to place nine linked duplicates in a 3 by 3 grid with 1.5 m spacing. Change the original's mesh in Edit Mode and confirm all ten change. Then write a short script that builds the same grid with `bpy.data.objects.new`, all sharing one mesh.
2. **Origins for gameplay.** Model a simple door, 1 m wide and 2 m tall, as a box. Put its origin on the hinge edge at floor level and test by rotating it 90 degrees on Z. Then do the same for a lever whose origin must be at its base.
3. **Orphans.** Data-blocks with zero users are called orphans and are not saved. Write a script that creates an unused mesh and an unused material, lists every data-block with zero users across meshes, materials, images, actions, armatures and node groups, then purges them. Which built-in function does the purge for you?

## Chapter 3: Mesh modeling fundamentals

A mesh is a list of vertices, the edges between them and the faces that fill them in. Modeling for games means shaping those three things with a small set of tools, mostly extrude, inset, loop cut and bevel, while keeping the count low and the shape readable from the distance the player will see it. This chapter teaches those tools by hand and then shows the same operations in Python with `bmesh`, by building the Walker's blockout.

### 3.1 Edit Mode

Select a mesh object and press **Tab** to enter **Edit Mode**. You are now editing the mesh data instead of the object. Press **1**, **2** or **3** (the keys above the letters) to switch between vertex, edge and face selection. The transform keys G, R and S now move the selected elements.

Useful selection tools in Edit Mode:

| Tool | Shortcut | What it selects |
| --- | --- | --- |
| Edge loop | Alt+click an edge | A ring of edges around the shape, through quads |
| Edge ring | Ctrl+Alt+click | The parallel edges across a loop |
| Linked | L over an element, or Ctrl+L | Every element connected to the selection |
| Grow and shrink | Ctrl+Numpad + and − | One step outward or inward |
| Shortest path | Ctrl+click | The path between the last selected and the clicked element |
| X-ray | Alt+Z | Lets box selection reach hidden back faces |

### 3.2 The core tools

Most hard-surface game modeling uses seven tools:

1. **Extrude (E)** pulls new geometry out of the selection. Extruding a face makes a box sticking out of the surface; extruding an edge makes a new face; extruding a vertex makes a new edge.
2. **Inset (I)** makes a smaller copy of the selected faces inside them, joined by a border of new faces. Inset then extrude inward is how you make a recessed panel, a window or a vent.
3. **Loop cut (Ctrl+R)** adds an edge loop around the mesh. Scroll to add several. Use loops to add detail only where the shape bends.
4. **Bevel (Ctrl+B)** rounds or chamfers edges. Scroll for more segments. Even a tiny bevel catches light on a hard edge and makes it look solid instead of paper-thin.
5. **Knife (K)** cuts new edges across faces by clicking points.
6. **Merge (M)** collapses selected vertices to one point; **Merge by Distance** cleans up duplicates left by other operations.
7. **Fill (F)** makes a face or edge from the selected vertices or edges, and **Grid Fill** fills a hole with a tidy grid of quads.

**P** separates the selection into a new object, and **Ctrl+J** in Object Mode joins objects into one.

### 3.3 Topology: what a good game mesh looks like

**Topology** is how the faces flow across a surface. Engines draw triangles, and Blender exports every face as triangles in the end, so why care about quads? Because quads make edge loops, loops make loop cuts and loop selection work, and clean loops deform well when a character bends. The working rules for game meshes:

1. **Mostly quads while modeling.** They keep the mesh editable. Triangles are fine where nothing bends and no loop needs to pass.
2. **Avoid n-gons where the shape is curved or deforms.** A face with more than four sides is fine on a flat cap but can triangulate badly on a curve. Chapter 5 checks for them.
3. **Spend polygons on the silhouette.** The outline of an object against the background is what the player sees. Flat surfaces need few faces; curves that show in profile need more.
4. **Let textures carry small detail.** Bolts, scratches and panel lines belong in the normal map and base colour (chapter 8), not in the geometry.
5. **Keep scale real.** A door handle 1.1 m above the floor reads right in a game because the player's camera is set up in metres too.

### 3.4 Blocking out

Start every asset with a **blockout**: simple boxes and cylinders at the right size and position, without detail. A blockout lets you judge proportions, test the asset in the engine, and fix big mistakes while they are cheap. Use reference images: drop an image onto the viewport, or add one with **Shift+A > Image > Reference**.

For the Walker the blockout parts are:

| Part | Shape | Size (m) | Centre (m) |
| --- | --- | --- | --- |
| Torso | Box with recessed window | 0.70 × 0.60 × 0.50 | (0, 0, 1.32) |
| Pelvis | Box | 0.50 × 0.35 × 0.20 | (0, 0, 0.95) |
| Head (sensor) | Cylinder along Y | radius 0.09, length 0.14 | (0, −0.25, 1.62) |
| Thigh | Box | 0.16 × 0.18 × 0.46 | (±0.30, 0, 0.745) |
| Shin | Box tapered at the ankle | 0.14 × 0.16 × 0.42 | (±0.30, 0, 0.33) |
| Foot | Box with bevelled toe | 0.22 × 0.36 × 0.08 | (±0.30, −0.04, 0.04) |
| Gun | Cylinder plus mount | radius 0.06, length 0.55 | (±0.45, −0.10, 1.32) |

To build it by hand:

1. Add a cube with **Shift+A > Mesh > Cube**. In the Adjust Last Operation panel set its size to 1, then type the dimensions into the sidebar's Dimensions fields (N). Apply the scale with **Ctrl+A > Scale**.
2. For the torso window, Tab into Edit Mode, select the front face (the one facing −Y), press **I** and type 0.08, then **G Y 0.04** to push it in.
3. For the ankle taper, select the shin's bottom face, inset it by 0.025 and move it down 0.04.
4. For the toe, select the foot's top front edge and bevel it with **Ctrl+B**, width 0.04, two segments.
5. Model only the left leg and left gun (positive X). Chapter 4's Mirror modifier makes the right side.
6. Add an Empty at the world origin named `Mirror_Origin`. The mirror uses it as its centre.

Name every object as you go: `Torso`, `Pelvis`, `Head`, `Thigh.L`, `Shin.L`, `Foot.L`, `Gun.L`. The `.L` suffix is Blender's convention for the left side. Mirror tools and the rigging chapter use it to find the matching `.R` side automatically.

### 3.5 The same blockout in Python with bmesh

`bmesh` is Blender's mesh-editing library. It exposes the same operations as Edit Mode, such as `inset_region`, `bevel` and `extrude_face_region`, as functions you call on a mesh held in memory. A `bmesh` has rich connectivity (each vertex knows its edges and faces), which the plain `Mesh` data does not, so it is the right tool for scripted modeling. You load a mesh into it, change it, write it back with `to_mesh` and free it.

The script below builds the whole Walker blockout and saves `walker.blend`. It is the first link in the project's chain of scripts.

```python
# file: walker_blockout.py
"""Chapter 3: build the Walker blockout with bmesh, the scripted twin of Edit Mode."""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector

for ob in list(bpy.data.objects):          # start from an empty scene
    bpy.data.objects.remove(ob)

def new_part(name, bm, location):
    """Turn a bmesh into a mesh object whose origin sits at `location`."""
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    ob.location = location
    bpy.context.scene.collection.objects.link(ob)
    return ob

def box(size):
    """A box of the given (x, y, z) size, centred on the origin."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return bm

def cylinder_y(radius, depth, segments=12):
    """A capped cylinder lying along the Y axis (pointing forward/back)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                          radius1=radius, radius2=radius, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    return bm

def face_facing(bm, direction):
    """The face whose normal points most along `direction`."""
    d = Vector(direction)
    return max(bm.faces, key=lambda f: f.normal.dot(d))

# --- Torso: a box with an inset, recessed cockpit window on the front (-Y).
bm = box((0.70, 0.60, 0.50))
front = face_facing(bm, (0, -1, 0))
inset = bmesh.ops.inset_region(bm, faces=[front], thickness=0.08, depth=0.0)
bmesh.ops.translate(bm, vec=(0, 0.04, 0), verts=front.verts)   # push window in
torso = new_part("Torso", bm, (0, 0, 1.32))

# --- Pelvis and the sensor "head".
pelvis = new_part("Pelvis", box((0.50, 0.35, 0.20)), (0, 0, 0.95))
head = new_part("Head", cylinder_y(0.09, 0.14), (0, -0.25, 1.62))

# --- Left leg only; the Mirror modifier makes the right one in chapter 4.
thigh = new_part("Thigh.L", box((0.16, 0.18, 0.46)), (0.30, 0, 0.745))
bm = box((0.14, 0.16, 0.42))
bottom = face_facing(bm, (0, 0, -1))
bmesh.ops.inset_region(bm, faces=[bottom], thickness=0.025)    # taper the ankle
bmesh.ops.translate(bm, vec=(0, 0, -0.04), verts=bottom.verts)
shin = new_part("Shin.L", bm, (0.30, 0, 0.33))
bm = box((0.22, 0.36, 0.08))
toe_edges = [e for e in bm.edges
             if all(v.co.y < -0.17 and v.co.z > 0.0 for v in e.verts)]
bmesh.ops.bevel(bm, geom=toe_edges, offset=0.04, segments=2, affect="EDGES")
foot = new_part("Foot.L", bm, (0.30, -0.04, 0.04))

# --- Left arm cannon: barrel plus a mounting block.
bm = cylinder_y(0.06, 0.55)
mount = bmesh.ops.create_cube(bm, size=1.0)["verts"]          # same bmesh
bmesh.ops.scale(bm, vec=(0.14, 0.18, 0.16), verts=mount)
bmesh.ops.translate(bm, vec=(0, 0.12, 0), verts=mount)        # behind barrel
gun = new_part("Gun.L", bm, (0.45, -0.10, 1.32))

bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
bpy.context.active_object.name = "Mirror_Origin"

total_v = total_f = 0
for ob in sorted(bpy.data.objects, key=lambda o: o.name):
    if ob.type == "MESH":
        v, f = len(ob.data.vertices), len(ob.data.polygons)
        total_v += v; total_f += f
        print(f"{ob.name:8s} {v:4d} verts {f:4d} faces  at {tuple(round(c, 3) for c in ob.location)}")
print(f"Total: {total_v} verts, {total_f} faces (left side only)")
bpy.ops.wm.save_as_mainfile(filepath="walker.blend")   # in the current folder
print("Saved walker.blend")
```

Output:

```text
Foot.L     12 verts    8 faces  at (0.3, -0.04, 0.04)
Gun.L      32 verts   20 faces  at (0.45, -0.1, 1.32)
Head       24 verts   14 faces  at (0.0, -0.25, 1.62)
Pelvis      8 verts    6 faces  at (0.0, 0.0, 0.95)
Shin.L     12 verts   10 faces  at (0.3, 0.0, 0.33)
Thigh.L     8 verts    6 faces  at (0.3, 0.0, 0.745)
Torso      12 verts   10 faces  at (0.0, 0.0, 1.32)
Total: 108 verts, 74 faces (left side only)
Saved walker.blend
```

The script follows a pattern you will reuse: small helpers that each make one kind of shape (`box`, `cylinder_y`), a helper that finds a face by the direction it faces, and one function that turns a finished bmesh into a named object. Finding faces by their normal, as `face_facing` does, is more robust than using face indices, which change whenever the topology does.

![The Walker blockout after chapter 4's modifiers, rendered in plain clay. The left-side parts have been mirrored and every hard edge has a small bevel.](images/blender/fig_blockout.png)

### 3.6 Common modeling mistakes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Dark patches or a face that looks inside out | Flipped normals | Select all, **Shift+N** to recalculate outside; turn on **Face Orientation** in the Overlays menu to see blue (out) and red (in) |
| Shading streaks across a flat face | A long thin triangle or an n-gon on a curve | Add a supporting edge, or triangulate by hand |
| Tool does nothing or scales oddly | Unapplied object scale | Ctrl+A > Scale |
| Faces flicker in the viewport | Two faces in the same place (z-fighting) | Delete the duplicate; Merge by Distance |
| Holes when the mesh is exported | Non-manifold edges or missing faces | **Select > Select All by Trait > Non Manifold** |

### Exercises

1. **Recessed vents.** On a 1 m cube, make three horizontal vent slots on one side using only inset, extrude and loop cut. Keep the final mesh under 60 faces. Describe the order of operations you used.
2. **A bmesh barrel.** Write a function `barrel(radius, height, segments, bands)` that builds a cylinder with `bands` raised hoops around it, using `bmesh.ops.create_cone`, `bmesh.ops.inset_region` and translation along face normals. Print the face count for 12 segments and 2 bands.
3. **Find by normal.** Extend `face_facing` into `faces_facing(bm, direction, tolerance)` that returns every face within `tolerance` of the direction. Use it to select the whole top of the Walker's foot after the toe bevel, and explain why the single-face version would miss some of it.

## Chapter 4: Modifiers and non-destructive modeling

A **modifier** changes how a mesh looks without changing the mesh itself. Mirror, bevel, array and subdivision are calculated on the fly, in a stack, every time the object is drawn. You can reorder them, tweak them or switch them off at any time, and apply them only when you export. For game assets this means you can keep a simple, editable base mesh and still ship a detailed one.

### 4.1 The modifier stack

Modifiers live in the **Properties > Modifiers** tab, the blue wrench. **Add Modifier** offers four groups: Edit, Generate, Deform and Physics. Modifiers run from top to bottom, each taking the previous one's result. Order matters: bevelling before mirroring bevels both halves the same way, but mirroring before bevelling also bevels the seam down the middle.

Each modifier header has toggles for showing it in the viewport, in renders and in Edit Mode, and a menu with **Apply** (Ctrl+A over the header), **Duplicate** and **Copy to Selected**.

### 4.2 The modifiers game artists use most

| Modifier | What it does | Game use |
| --- | --- | --- |
| Mirror | Mirrors the mesh across an axis | Symmetric characters, vehicles and props; model half |
| Bevel | Rounds edges by angle, weight or vertex group | Edge highlights on hard-surface models |
| Weighted Normal | Points normals toward the largest faces | Flat faces look flat with smooth bevels; essential for low-poly hard surface |
| Array | Repeats the mesh with an offset | Fences, stairs, chains, vent slats, track links |
| Solidify | Gives a surface thickness | Armour plates, cloth, leaves |
| Subdivision Surface | Smooths by subdividing | High-poly sources for baking, never the shipped mesh |
| Boolean | Cuts or joins with another object | Hard-surface cut-outs; clean the result after applying |
| Decimate | Reduces the face count | Quick level-of-detail meshes |
| Triangulate | Converts to triangles | Lock the triangulation before export so it matches the bake |
| Armature | Deforms by bones | Skinned characters, chapter 9 |

The Boolean modifier's solvers are called **Exact**, **Manifold** and **Float**. Float was named Fast before Blender 5.0. Use Exact or Manifold for reliability and Float only when you need speed on simple shapes.

### 4.3 Mirror with vertex groups

The Mirror modifier mirrors across an axis of the object's origin, or of another object you choose as **Mirror Object**. Turning on **Clipping** stops vertices crossing the centre while you edit, and **Merge** welds vertices that land on the centre line. For a character it also mirrors **vertex group names**: a vertex in a group called `thigh.L` ends up, on the mirrored side, in a group called `thigh.R`, as long as that group exists on the object. Chapter 5 uses this to get both legs weighted for free.

### 4.4 Shading: smooth, flat and weighted normals

Every face has a **normal**, the direction it faces, and lighting is calculated from normals. **Shade Flat** gives each face one normal, so you see facets. **Shade Smooth** blends normals across shared vertices, so curves look curved, but a box shaded smooth looks like a blob. Hard-surface game models need both at once: flat panels and smooth, rounded edges.

The classic recipe is:

1. Shade the object smooth.
2. Add a **Bevel** modifier, limited by angle, so only real corners are rounded.
3. Add a **Weighted Normal** modifier last, with **Keep Sharp** on.

The bevel gives the corners real geometry to catch light. The Weighted Normal modifier then points each vertex's normal toward the biggest neighbouring face, so the big flat faces shade perfectly flat while the narrow bevel faces carry the smooth transition. The result looks like a high-poly model at a fraction of the cost, and the custom normals it creates export to glTF and FBX.

Since Blender 4.1, meshes have no "Auto Smooth" checkbox. Use **Shade Auto Smooth** from the Object menu, which adds a Smooth by Angle modifier, or the bevel and weighted normal stack above.

### 4.5 Running project: detail the Walker

By hand, for each of the Walker's parts:

1. **Object > Shade Smooth.**
2. Add **Bevel**: width 0.012 m, 2 segments, limit method Angle.
3. For the `.L` parts only, add **Mirror**: axis X, Mirror Object `Mirror_Origin`, Vertex Groups on.
4. Add **Weighted Normal** with Keep Sharp.
5. Add one vent slat (a cube of 0.03 × 0.02 × 0.18 m) on the back of the torso, give it an **Array** of 5 with a relative offset of 4 on X, and parent it to the torso.

The script does the same, then prints each object's face count as stored and as the modifiers evaluate it:

```python
# file: walker_modifiers.py
"""Chapter 4: non-destructive detail with modifiers."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker.blend")
mirror_origin = bpy.data.objects["Mirror_Origin"]

def poly_count(ob, evaluated):
    """Faces in the mesh as stored, or as the depsgraph evaluates it."""
    if not evaluated:
        return len(ob.data.polygons)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ob_eval = ob.evaluated_get(depsgraph)
    mesh = ob_eval.to_mesh()
    n = len(mesh.polygons)
    ob_eval.to_mesh_clear()
    return n

for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.shade_smooth()            # smooth shading; normals fixed below

    # 1. Bevel: soften hard edges so they catch light (limited by angle).
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.012
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.harden_normals = False

    # 2. Mirror the left-side parts across the world X axis.
    if ob.name.endswith(".L"):
        mir = ob.modifiers.new("Mirror", "MIRROR")
        mir.use_axis = (True, False, False)
        mir.mirror_object = mirror_origin
        mir.use_mirror_vertex_groups = True   # "thigh.L" group -> "thigh.R"

    # 3. Weighted Normal last: flat faces look flat, bevels stay smooth.
    wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True

# 4. An Array modifier turns one vent slat into a row of five.
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.24, 0.31, 1.40))
slat = bpy.context.active_object
slat.name = "Vents"
slat.scale = (0.03, 0.02, 0.18)
bpy.ops.object.transform_apply(scale=True)
arr = slat.modifiers.new("Array", "ARRAY")
arr.count = 5
arr.relative_offset_displace = (4.0, 0.0, 0.0)   # 4 slat-widths apart
slat.parent = bpy.data.objects["Torso"]
slat.matrix_parent_inverse = slat.parent.matrix_world.inverted()

print(f"{'object':14s} {'stored':>6s} {'evaluated':>9s}  modifier stack")
for ob in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
    stack = " > ".join(m.name for m in ob.modifiers)
    print(f"{ob.name:14s} {poly_count(ob, False):6d} {poly_count(ob, True):9d}  {stack}")

bpy.ops.wm.save_as_mainfile(filepath="walker_mod.blend")
```

Output:

```text
object         stored evaluated  modifier stack
Foot.L              8       160  Bevel > Mirror > WeightedNormal
Gun.L              20       296  Bevel > Mirror > WeightedNormal
Head               14        62  Bevel > WeightedNormal
Pelvis              6        54  Bevel > WeightedNormal
Shin.L             10       132  Bevel > Mirror > WeightedNormal
Thigh.L             6       108  Bevel > Mirror > WeightedNormal
Torso              10        90  Bevel > WeightedNormal
Vents               6        30  Array
```

The function `poly_count` shows an important API idea. `ob.data` is the mesh as stored. To see the mesh after modifiers you ask the **dependency graph** (depsgraph) for the evaluated version of the object with `evaluated_get`, then make a temporary mesh from it with `to_mesh`. Always free it with `to_mesh_clear`. Exporters do exactly this when you tick **Apply Modifiers**.

The stored meshes have 80 faces in total; the evaluated ones have 932. The bevel multiplies faces on every edge it rounds, and the mirror doubles the leg and gun parts. Chapter 5 checks whether that is too many for our budget.

### 4.6 When to apply modifiers

Keep modifiers live as long as you can. Apply them:

1. **At export**, through the exporter's Apply Modifiers option, so the `.blend` stays editable.
2. **Before joining** parts into one object, because Join keeps only the active object's modifiers.
3. **Before rigging** when the modifier must come before the Armature modifier in the stack and you want the weights to see the final vertices, as in chapter 5.
4. **Never** for Subdivision Surface on the game mesh. Use it on a separate high-poly copy for baking.

### Exercises

1. **Order matters.** Make a cube with a Mirror modifier (X axis) and a Bevel modifier. Render or screenshot it with the bevel above the mirror, then below it, with the cube's origin on one face so the mirror seam is visible. Explain the difference.
2. **A chain from one link.** Model one chain link as a torus scaled flat. Use one Array modifier with an object offset (an Empty rotated 90 degrees on the chain's axis) to make a 20-link chain in which alternate links are rotated. Then do it from Python by adding the modifier with `ob.modifiers.new`.
3. **Measure the cost.** Change the Walker's bevel segments from 2 to 1 and to 3 in `walker_modifiers.py`. Record the total evaluated face count for each. At which setting would you ship it, and why?

## Chapter 5: Game-ready meshes

A mesh is game-ready when an engine can draw it fast, light it correctly and animate it without surprises. That comes down to a short list of checkable facts: a triangle count inside the budget, transforms applied, no holes or stray vertices, sensible normals, one object per skinned character, and lower-detail versions for distance. This chapter turns the Walker's detailed parts into one mesh that passes those checks, and writes the checks as a script you can run on any asset.

### 5.1 Budgets

A **triangle budget** is the number of triangles an asset may use. Budgets come from the platform and how many copies will be on screen. These are typical starting points in 2026, not rules:

| Asset | Mobile and web | Console and PC |
| --- | --- | --- |
| Small prop (crate, barrel) | 100 to 500 | 500 to 2,000 |
| Background character or enemy | 1,000 to 5,000 | 5,000 to 30,000 |
| Hero character | 5,000 to 15,000 | 30,000 to 100,000 or more |
| Vehicle | 2,000 to 10,000 | 20,000 to 100,000 |

Count triangles, not faces. A quad is two triangles and an n-gon with *n* sides is *n* − 2. Turn on **Overlays > Statistics** in the viewport to see the counts for the scene and the selection.

Triangles are only one cost. Each material on a mesh usually costs one **draw call**, a separate instruction to the GPU, so a character with one material is cheaper than the same triangles split across six. Texture memory, bone count and the number of vertices after splitting for UV seams and hard edges also count. The rest of this chapter keeps all of those low.

### 5.2 One object, rigid weights

The Walker is a mech made of rigid parts. A shin does not bend; it rotates at the knee. For that kind of model the simplest skinning is **rigid weighting**: every vertex of a part belongs entirely to one bone. It is cheap, it never smears, and it is exactly how many games skin robots, vehicles and armour.

We want one object in the end, because one skinned mesh with one armature is one draw call per material and one thing for the engine to manage. The steps:

1. In each part, make a **vertex group** named after the bone that will move it, holding all its vertices at weight 1.0. For `.L` parts also make an empty `.R` group so the Mirror modifier fills it.
2. Apply all modifiers (**Object > Convert > Mesh** does every object's whole stack at once).
3. Select all the parts, with the pelvis active, and **Ctrl+J** to join them.
4. Put the origin at the world origin, between the feet on the floor, and apply all transforms.

Vertex groups survive joining, so the single mesh still knows which vertices belong to which part. Chapter 9 adds bones with the same names and the armature deforms the mesh with no weight painting at all.

### 5.3 The audit

Before exporting anything, check it. These are the checks worth automating:

| Check | Why it matters |
| --- | --- |
| Triangle count | Against the budget |
| N-gons | They triangulate unpredictably in engines and on curves |
| Non-manifold edges | Holes or internal faces; break baking, physics and some engines' shadow volumes |
| Loose vertices | Invisible junk that still costs memory |
| Scale applied | Unapplied scale breaks skinning and physics in many engines |
| Dimensions | Catches a model built in centimetres by mistake |
| One group per vertex | For rigid skinning, every vertex must move with exactly one bone |

The script below does the joining and the audit, then makes a second, decimated level of detail:

```python
# file: walker_game_ready.py
"""Chapter 5: turn the modifier-rich parts into one game-ready mesh and audit it."""
import bmesh
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_mod.blend")

# 1. Rigid skinning prep: every vertex of a part belongs 100% to one bone name.
BONE_FOR_PART = {"Pelvis": "pelvis", "Torso": "torso", "Vents": "torso", "Head": "head",
                 "Thigh.L": "thigh.L", "Shin.L": "shin.L", "Foot.L": "foot.L", "Gun.L": "gun.L"}
for part, bone in BONE_FOR_PART.items():
    ob = bpy.data.objects[part]
    group = ob.vertex_groups.new(name=bone)
    group.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    if bone.endswith(".L"):                      # the Mirror modifier needs the
        ob.vertex_groups.new(name=bone[:-2] + ".R")  # .R group to exist to fill it

# 2. Apply every modifier, then join all parts into one object.
parts = [bpy.data.objects[name] for name in BONE_FOR_PART]
bpy.ops.object.select_all(action="DESELECT")
for ob in parts:
    ob.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Pelvis"]
bpy.ops.object.convert(target="MESH")            # bakes the modifier stacks
bpy.ops.object.join()
walker = bpy.context.active_object
walker.name = walker.data.name = "Walker"

# 3. Origin between the feet at floor level; transforms applied (scale 1).
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.data.objects.remove(bpy.data.objects["Mirror_Origin"])

def audit(ob):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    report = {
        "vertices": len(me.vertices),
        "triangles": sum(len(p.vertices) - 2 for p in me.polygons),
        "ngons (>4 sides)": sum(1 for p in me.polygons if len(p.vertices) > 4),
        "non-manifold edges": sum(1 for e in bm.edges if not e.is_manifold),
        "loose vertices": sum(1 for v in bm.verts if not v.link_edges),
        "scale applied": tuple(ob.scale) == (1.0, 1.0, 1.0),
        "height (m)": round(ob.dimensions.z, 3),
    }
    bm.free()
    return report

for key, value in audit(walker).items():
    print(f"{key:20s} {value}")

# 4. Each vertex must sit in exactly one bone group (rigid weights).
counts = {g.name: 0 for g in walker.vertex_groups}
unweighted = 0
for v in walker.data.vertices:
    if len(v.groups) != 1:
        unweighted += 1
    for g in v.groups:
        counts[walker.vertex_groups[g.group].name] += 1
print("bone groups:", ", ".join(f"{k}={n}" for k, n in sorted(counts.items())))
print("vertices not in exactly one group:", unweighted)

# 5. LOD1: a decimated copy at roughly half the triangles.
lod1 = walker.copy(); lod1.data = walker.data.copy(); lod1.name = "Walker_LOD1"
bpy.context.scene.collection.objects.link(lod1)
dec = lod1.modifiers.new("Decimate", "DECIMATE")
dec.ratio = 0.5
bpy.ops.object.select_all(action="DESELECT")
lod1.select_set(True); bpy.context.view_layer.objects.active = lod1
bpy.ops.object.modifier_apply(modifier="Decimate")
lod1.location.x = 1.5                            # stand it beside LOD0
print("LOD1 triangles:", audit(lod1)["triangles"])

bpy.ops.wm.save_as_mainfile(filepath="walker_game.blend")
```

Output:

```text
vertices             996
triangles            1920
ngons (>4 sides)     10
non-manifold edges   0
loose vertices       0
scale applied        True
height (m)           1.71
bone groups: foot.L=84, foot.R=84, gun.L=160, gun.R=160, head=72, pelvis=56, shin.L=68, shin.R=68, thigh.L=56, thigh.R=56, torso=132
vertices not in exactly one group: 0
LOD1 triangles: 960
```

The Walker passes: 1,920 triangles, which is a fine budget for a game enemy on any platform, no holes, no loose vertices, scale 1, 1.71 m tall, and every vertex in exactly one bone group. The mirror filled the `.R` groups with the same counts as the `.L` ones. The 10 n-gons are the flat 12-sided caps of the cylinders. Flat caps triangulate safely, so we leave them; exercise 2 shows how to triangulate them yourself if your engine or baking workflow needs the triangulation fixed in advance.

The audit uses `bmesh` for the manifold check because `bmesh` knows how many faces meet at each edge. An edge is **manifold** when exactly two faces share it. One face means a hole's border; three or more means faces sticking through each other.

### 5.4 Levels of detail

A **level of detail** (LOD) is a simpler version of the mesh that the engine swaps in when the object is far away. A common chain is LOD0 at full detail, LOD1 at about 50%, LOD2 at 25%, and sometimes a flat card (an **impostor**) for the far distance.

The **Decimate** modifier is the fast way to make LODs. Its **Collapse** mode merges edges until the ratio is reached; **Un-Subdivide** reverses subdivision on grid-like meshes; **Planar** dissolves faces that are nearly flat, which is ideal for hard-surface objects because it removes detail where it shows least. Decimated meshes need checking: watch the silhouette, and keep the UVs and vertex groups intact by decimating after unwrapping and weighting.

Name LODs so the engine can find them. Unity's FBX importer groups children named `_LOD0`, `_LOD1` into an LOD Group, and Godot can generate LODs on import itself. If your engine generates LODs, you may not need to make them in Blender at all.

### 5.5 Collision meshes

Physics engines want simple convex shapes, not the render mesh. Model collision shapes as separate, very low-poly objects: boxes for the torso and feet, capsules for the legs. Engines recognise naming conventions: Unreal looks for meshes prefixed `UCX_` when importing FBX, and Godot turns objects whose names end in `-col` or `-convcolonly` into collision shapes on glTF import. Check your engine's documentation for its exact suffixes before you rely on them.

### Exercises

1. **Your own audit.** Add two checks to `audit()`: the number of faces with an area below 1 square millimetre (degenerate faces), and the number of materials. Run it on the Walker and on a fresh UV sphere.
2. **Triangulate the caps.** Write a script that opens `walker_game.blend`, triangulates only faces with more than four vertices using `bmesh.ops.triangulate` with the BEAUTY method, and prints the n-gon and triangle counts before and after. Why does the triangle count not change?
3. **Planar LOD.** Replace the Collapse decimation in the script with the Planar mode (`decimate_type = "DISSOLVE"`) at an angle limit of 5 degrees. Compare the triangle counts and describe where each method removes geometry.

## Chapter 6: UV unwrapping and texel density

A texture is a flat image; a model is a 3D surface. **UV mapping** is the flat layout that says which part of the image goes on which face, named after the U and V axes of the image. Good UVs have few seams in visible places, little stretching, efficient use of the texture's space and an even **texel density**, meaning every part of the model gets roughly the same number of pixels per metre. This chapter unwraps the Walker and measures exactly that.

### 6.1 Seams and unwrapping

Imagine cutting a cardboard box along some of its edges so it unfolds flat. The cuts are **seams**. In Blender:

1. Tab into Edit Mode, edge select (2).
2. Select the edges to cut and press **Ctrl+E > Mark Seam**. Seams show in red.
3. Select all and press **U > Unwrap**. Each region bounded by seams becomes an **island** in the UV Editor.

The **UV Editing** workspace shows the 3D Viewport and the UV Editor side by side. In the UV Editor, G, R and S move, rotate and scale UVs, and **L** selects a whole island.

Where to put seams:

1. **Where the player will not look**: under arms, inside legs, on the back, along hard edges.
2. **Along hard edges** of hard-surface models, because the shading already changes there, so a texture discontinuity is hidden.
3. **Enough to avoid stretching**: a cylinder needs one seam along its length plus seams around both caps.

### 6.2 Other unwrap methods

| Method | Shortcut | Good for |
| --- | --- | --- |
| Unwrap (Angle Based or Conformal) | U > Unwrap | Organic shapes with hand-placed seams |
| Smart UV Project | U > Smart UV Project | Hard-surface models; cuts by angle automatically |
| Cube, Cylinder, Sphere Projection | U | Simple primitives |
| Project from View | U | Decals and flat panels seen from one side |
| Lightmap Pack | U | Unique, non-overlapping UVs for baked lighting |

**Smart UV Project** splits the mesh wherever the angle between faces exceeds a limit, then lays the islands out. For a hard-surface mech it gives clean results in one click, and its seams naturally fall on hard edges.

### 6.3 Stretching, scale and packing

Turn on **Overlays > Display Stretch** in the UV Editor. Blue means little distortion; red and yellow mean the texture will look smeared there. Fix stretching with more seams, or by relaxing the island (**UV > Minimize Stretch**).

Then make the islands the same scale with **UV > Average Islands Scale**, so a bolt on the foot gets as many pixels as a bolt on the torso, and pack them into the square with **UV > Pack Islands**. Packing has a **margin**: the gap between islands. Textures are filtered and mipmapped, so islands that touch bleed into each other at a distance. A margin of about 1% of the texture, plus the bake margin of chapter 8, prevents that.

Two packing tricks save space:

1. **Overlapping mirrored UVs**: if the left and right halves of a model can share texture, stack their islands on top of each other. Each half gets twice the pixels. The cost is that both halves show the same scratches, and baking needs care because two faces write to the same pixels.
2. **Scaling up what the player sees**: the face of a character or the cockpit of a mech can take more than its fair share, and the soles of the feet less.

### 6.4 Texel density

**Texel density** is texture pixels per metre of surface. It is what makes an asset look consistent next to its neighbours: a crate at 512 px/m beside a wall at 128 px/m looks sharp against blurry. Teams pick a target per platform and camera distance, such as 256 px/m for a top-down mobile game or 1,024 px/m for a first-person PC game.

For a set of faces, the density is:

```latex
\text{density} = \sqrt{\frac{\text{UV area}}{\text{surface area}}} \times \text{texture size}
```

UV area is a fraction of the unit square, surface area is in square metres, and texture size is in pixels. The square root is there because density is a length ratio and areas are squared lengths.

### 6.5 Running project: unwrap the Walker

By hand: select the Walker, Tab into Edit Mode, select all, **U > Smart UV Project** with an angle limit of 66 degrees, then **Average Islands Scale** and **Pack Islands** with a margin of 0.01. The script does the same and then measures the result per bone group:

```python
# file: walker_uv.py
"""Chapter 6: unwrap the Walker and measure texel density."""
import math
import bpy

TEXTURE_SIZE = 1024                      # the texture we plan to bake into

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]
bpy.ops.object.select_all(action="DESELECT")
walker.select_set(True)
bpy.context.view_layer.objects.active = walker

# 1. Unwrap: Smart UV Project, equalise island scale, then pack.
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0)
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(margin=0.01, rotate=True)
bpy.ops.object.mode_set(mode="OBJECT")

# 2. Texel density = texture pixels per metre of surface.
def polygon_uv_area(poly, uv_layer):
    """Shoelace formula over the polygon's UV corners."""
    pts = [uv_layer.data[i].uv for i in poly.loop_indices]
    return abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y
                   for i in range(len(pts)))) / 2

me = walker.data
uv = me.uv_layers.active
group_names = {g.index: g.name for g in walker.vertex_groups}
per_part = {}                                     # part -> [3D area, UV area]
for poly in me.polygons:
    first_vertex = me.vertices[poly.vertices[0]]
    part = group_names[first_vertex.groups[0].group]
    acc = per_part.setdefault(part, [0.0, 0.0])
    acc[0] += poly.area
    acc[1] += polygon_uv_area(poly, uv)

def density(area3d, area_uv):
    return math.sqrt(area_uv / area3d) * TEXTURE_SIZE

total3d = sum(a for a, _ in per_part.values())
total_uv = sum(u for _, u in per_part.values())
for part, (a3, auv) in sorted(per_part.items()):
    print(f"{part:8s} {a3:6.3f} m2  {density(a3, auv):6.1f} px/m")
print(f"Surface {total3d:.3f} m2, UV space used {total_uv:.1%}, "
      f"average {density(total3d, total_uv):.1f} px/m at {TEXTURE_SIZE} px")
bpy.ops.wm.save_as_mainfile(filepath="walker_uv.blend")
```

Output:

```text
foot.L    0.231 m2   352.1 px/m
foot.R    0.231 m2   352.1 px/m
gun.L     0.362 m2   352.1 px/m
gun.R     0.362 m2   352.1 px/m
head      0.120 m2   352.1 px/m
pelvis    0.666 m2   352.1 px/m
shin.L    0.295 m2   352.1 px/m
shin.R    0.295 m2   352.1 px/m
thigh.L   0.352 m2   352.1 px/m
thigh.R   0.352 m2   352.1 px/m
torso     2.210 m2   352.1 px/m
Surface 5.477 m2, UV space used 64.8%, average 352.1 px/m at 1024 px
```

Every part has the same density, 352 px/m at 1,024 pixels, because Average Islands Scale equalised them. The islands fill about 65% of the square; the rest is margin and the gaps that packing irregular shapes always leaves. Exercise 2 asks what texture size a higher target density would need.

Three API details from the script are worth knowing:

1. UV coordinates are stored per **loop**, meaning per corner of each face, not per vertex. A vertex on a seam has several UV positions, one for each face around it. That is also why an engine's vertex count is higher than Blender's: each seam splits vertices.
2. `poly.loop_indices` gives the indices of a face's corners into `uv_layer.data`.
3. UV operators such as `smart_project` need Edit Mode and work on the selected faces, so the script switches mode with `mode_set` and selects all first.

### Exercises

1. **Manual seams.** Make a cylinder with 16 sides, mark seams by hand, and unwrap it so that the side is one rectangular island and each cap is a circle. Check the stretch display. Then unwrap the same cylinder with Smart UV Project and compare the number of islands.
2. **Pick a texture size.** The Walker has 5.477 m² of surface and its UVs use 64.8% of the square. Write a function that returns the smallest power-of-two texture size giving at least a target density, and print the answer for 256, 512 and 1,024 px/m.
3. **Mirrored UVs.** Change the chapter 5 script so the UVs are unwrapped before the Mirror modifier is applied, with the modifier's **Mirror U** option off. What happens to the right side's islands, what does that do to the texel density, and what would go wrong if you then baked ambient occlusion?

## Chapter 7: Materials and shader nodes

A **material** describes how a surface reacts to light. Blender builds materials from **shader nodes** wired together in the Shader Editor, and for game assets almost every material is one **Principled BSDF** node fed by textures. The Principled BSDF follows the same physically based rendering (PBR) model as glTF, Unity, Unreal and Godot, so a material that looks right in Blender looks close to right in the engine, as long as you stay inside what the engine understands.

### 7.1 PBR in one table

Physically based materials describe a surface with a few measurable quantities:

| Input | Range | Meaning | Typical values |
| --- | --- | --- | --- |
| Base Color | colour | The colour of diffuse reflection, or of the reflection itself for metals | Painted metal orange; steel mid-grey |
| Metallic | 0 or 1 | Metal or not. Values in between are only for transitions such as worn paint | Paint 0, bare steel 1 |
| Roughness | 0 to 1 | How blurred reflections are | Polished 0.1, worn paint 0.6, rubber 0.9 |
| Normal | vector | Fake small bumps from a normal map | From a baked map, chapter 8 |
| Emission | colour and strength | Light the surface gives off | Screens, lamps, glowing eyes |
| Alpha | 0 to 1 | Transparency | Glass, decals, foliage cards |

Two rules keep materials believable. Base colours of real non-metal surfaces are never pure black or pure white; stay roughly between 0.02 and 0.9. And metallic is a yes-or-no choice per pixel: a surface is metal or it is not, and grey metallic values belong only to the boundary between, such as a scratch through paint.

### 7.2 The Shader Editor

Open the **Shading** workspace. The lower half is the Shader Editor showing the active material's node tree. A new material starts with two nodes: Principled BSDF connected to **Material Output**. **Shift+A** adds nodes; drag from a socket to another to connect them. Socket colours tell you what flows: yellow for colours, grey for single numbers, blue-purple for vectors, green for shaders.

The node types you will use most:

| Node | Category | Use |
| --- | --- | --- |
| Image Texture | Texture | Read a texture; set colour space to Non-Color for data maps |
| Texture Coordinate | Input | UV, Object or Generated coordinates for procedural textures |
| Noise, Voronoi, Wave | Texture | Procedural patterns for wear, dirt, variation |
| Color Ramp | Converter | Remap a value to colours, or to a sharp mask |
| Mix (Color mode) | Utilities | Blend two colours by a factor |
| Map Range, Math | Converter | Remap and combine numbers |
| Normal Map | Vector | Turn a normal-map image into a normal for the BSDF |

The **Node Wrangler** add-on, bundled with Blender, adds shortcuts that save time: **Ctrl+T** on a BSDF adds texture coordinate, mapping and image nodes; **Ctrl+Shift+T** loads a whole set of PBR textures and wires them by their file names.

### 7.3 Colour spaces

Every image has a colour space. Images that hold colours, base colour and emission, are stored in **sRGB**. Images that hold data, roughness, metallic, ambient occlusion and normal maps, must be set to **Non-Color**, or Blender will apply a gamma curve to numbers that are not colours, and roughness 0.5 will behave like about 0.21. This is the most common texturing mistake, in Blender and in engines alike.

### 7.4 Procedural versus image textures

**Procedural textures** such as Noise are calculated from coordinates at render time. They have infinite resolution and no UVs, and you can change them with a slider, which makes them ideal for designing a look. But game engines and glTF do not run Blender's node trees. The glTF exporter understands Image Texture nodes plugged into the Principled BSDF, plus a few helper nodes, and nothing else.

The workflow most artists use, and this book's project follows, is:

1. Design the material procedurally in Blender (this chapter).
2. **Bake** it to image textures through the UVs (chapter 8).
3. Rewire the material to the baked images, which is what exports.

Dedicated texturing programs such as Substance 3D Painter, or free alternatives such as ArmorPaint, do the same job with painting and smart materials. Blender's Texture Paint workspace can paint directly on the model too.

### 7.5 Running project: scuffed paint and a glowing window

The Walker gets two materials. **Walker_Paint** is orange paint worn through to bare steel in patches: a Noise texture, sharpened by a Color Ramp into a mask, chooses between paint and steel for the colour, turns metallic on where the steel shows, and makes the steel smoother than the paint. **Walker_Glass** is a dark, smooth, slightly glowing glass for the cockpit window and the sensor lens.

```python
# file: walker_materials.py
"""Chapter 7: build PBR materials with shader nodes and assign them by face."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_uv.blend")
walker = bpy.data.objects["Walker"]

def principled_material(name, base_color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    bsdf = mat.node_tree.nodes["Principled BSDF"]       # created with the material
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat, bsdf

# 1. Scuffed paint: noise decides where orange paint has worn to bare metal.
paint, bsdf = principled_material("Walker_Paint", (0.80, 0.30, 0.05), 0.0, 0.5)
nodes, links = paint.node_tree.nodes, paint.node_tree.links
coords = nodes.new("ShaderNodeTexCoord")
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 10.0
noise.inputs["Detail"].default_value = 8.0
wear = nodes.new("ShaderNodeValToRGB")                  # the Color Ramp node
wear.color_ramp.elements[0].position = 0.30             # below: bare metal
wear.color_ramp.elements[1].position = 0.36             # above: paint
color_mix = nodes.new("ShaderNodeMix")
color_mix.data_type = "RGBA"
color_mix.inputs["A"].default_value = (0.35, 0.35, 0.37, 1.0)    # steel
color_mix.inputs["B"].default_value = (0.80, 0.30, 0.05, 1.0)    # paint
metal = nodes.new("ShaderNodeMath"); metal.operation = "SUBTRACT"
metal.inputs[0].default_value = 1.0                     # metallic = 1 - mask
links.new(coords.outputs["Object"], noise.inputs["Vector"])
links.new(noise.outputs["Fac"], wear.inputs["Fac"])
links.new(wear.outputs["Color"], color_mix.inputs["Factor"])
links.new(color_mix.outputs["Result"], bsdf.inputs["Base Color"])
links.new(wear.outputs["Color"], metal.inputs[1])
links.new(metal.outputs["Value"], bsdf.inputs["Metallic"])
rough = nodes.new("ShaderNodeMapRange")                 # metal 0.3, paint 0.65
rough.inputs["To Min"].default_value = 0.30
rough.inputs["To Max"].default_value = 0.65
links.new(wear.outputs["Color"], rough.inputs["Value"])
links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
for i, n in enumerate((coords, noise, wear, color_mix, metal, rough)):
    n.location = (-900 + i * 180, 300 - (i % 2) * 220)   # tidy layout

# 2. Glowing glass for the cockpit window and the sensor lens.
glass, gbsdf = principled_material("Walker_Glass", (0.02, 0.05, 0.08), 0.0, 0.05)
gbsdf.inputs["Emission Color"].default_value = (0.1, 0.8, 1.0, 1.0)
gbsdf.inputs["Emission Strength"].default_value = 0.6

walker.data.materials.clear()
walker.data.materials.append(paint)                     # slot 0
walker.data.materials.append(glass)                     # slot 1

# 3. Assign glass to front-facing faces of the window recess and the lens.
groups = {g.index: g.name for g in walker.vertex_groups}
for poly in walker.data.polygons:
    part = groups[walker.data.vertices[poly.vertices[0]].groups[0].group]
    facing_front = poly.normal.y < -0.99
    window = part == "torso" and -0.27 < poly.center.y < -0.25 and abs(poly.center.x) < 0.25
    lens = part == "head" and poly.center.y < -0.31
    poly.material_index = 1 if facing_front and (window or lens) else 0

for slot_index, slot in enumerate(walker.material_slots):
    n = sum(1 for p in walker.data.polygons if p.material_index == slot_index)
    print(f"slot {slot_index}: {slot.material.name:13s} {n:4d} faces")
print("Paint nodes:", ", ".join(sorted(n.bl_idname for n in nodes)))
bpy.ops.wm.save_as_mainfile(filepath="walker_mat.blend")
```

Output:

```text
slot 0: Walker_Paint   930 faces
slot 1: Walker_Glass     2 faces
Paint nodes: ShaderNodeBsdfPrincipled, ShaderNodeMapRange, ShaderNodeMath, ShaderNodeMix, ShaderNodeOutputMaterial, ShaderNodeTexCoord, ShaderNodeTexNoise, ShaderNodeValToRGB
```

Points to notice in the script:

1. A material created with `bpy.data.materials.new` already has a node tree with a Principled BSDF and a Material Output, so the script looks the BSDF up by name. Before Blender 5.0 you had to set `material.use_nodes = True` first; that property now always reads True and setting it does nothing.
2. Inputs are found by name, such as `bsdf.inputs["Base Color"]`, which survives Blender versions better than numeric indices.
3. The Color Ramp's two stops are close together (0.30 and 0.36), which makes a sharp-edged mask: paint is either there or chipped away, not faded.
4. Faces are assigned to material slots by `polygon.material_index`. The script finds the window and lens faces by their normal and position, which is the same idea as `face_facing` in chapter 3. In the interface you would select those faces in Edit Mode, choose the slot and click **Assign**.

Two materials means two draw calls in most engines. For a hero asset that is fine. For a crowd of fifty mechs you would put the glass on the same material and drive the glow with an emission texture, so each mech costs one draw call.

### 7.6 Materials and glTF

The glTF exporter reads these parts of a material:

| Blender | glTF |
| --- | --- |
| Base Color input, constant or Image Texture | `baseColorFactor`, `baseColorTexture` |
| Metallic and Roughness, constants or Image Textures | `metallicFactor`, `roughnessFactor`, one packed `metallicRoughnessTexture` |
| Normal Map node with an Image Texture | `normalTexture`, with the node's strength as its scale |
| Emission colour and strength | `emissiveFactor`, `emissiveTexture`, and the `KHR_materials_emissive_strength` extension above 1.0 |
| Alpha | alpha mode Blend or Mask |
| Ambient occlusion via the **glTF Material Output** node group | `occlusionTexture` |

Anything else, including Noise, Color Ramp and Math nodes, is ignored or exported as a constant. That is why the next chapter bakes.

### Exercises

1. **Rust instead of paint.** Copy Walker_Paint and change it to rusty iron: a Voronoi or Noise mask for rust patches, rust colour around (0.25, 0.08, 0.03), rust roughness 0.9 and non-metallic, iron roughness 0.45 and metallic.
2. **Read a node tree.** Write a function that prints a material's node tree as a list of links in the form `Noise Texture.Fac -> Color Ramp.Fac`. Run it on Walker_Paint. How would you use it to compare two materials in a code review?
3. **Colour-space bug hunt.** Load any image into an Image Texture node twice, once as sRGB and once as Non-Color, and plug each into Roughness on two spheres. Render both and explain the difference you see. Then write a script that warns about every image plugged into Roughness, Metallic or a Normal Map node whose colour space is not Non-Color.

## Chapter 8: Texture baking

**Baking** renders information from the scene into an image through the model's UVs. You bake to turn procedural materials into textures, to capture ambient occlusion, and to transfer the fine detail of a high-poly model onto a low-poly game mesh as a normal map. Blender bakes with the Cycles render engine, from the **Render Properties > Bake** panel or from Python.

### 8.1 How baking works

For each pixel of the target image, Cycles finds where that pixel lands on the model through the UVs, evaluates the chosen information there, and writes it into the pixel. Three things must be set up first:

1. Render engine **Cycles**.
2. The mesh has a UV map with no overlapping islands, unless you mean them to overlap.
3. Every material on the mesh contains an **Image Texture node with the target image, and that node is active** (clicked last, outlined in white). The node does not need to be connected to anything. Cycles writes into the active image node of each material, which is the part beginners miss most often.

Baked images live in memory until you save them. **Image > Save As** in the Image Editor, or `image.save()` in Python. An unsaved bake is lost when you close Blender.

### 8.2 Bake types

| Type | What is written | Colour space | Use |
| --- | --- | --- | --- |
| Diffuse (Color only) | The base colour, no lighting | sRGB | Base colour texture from procedural nodes |
| Roughness | The roughness input | Non-Color | Roughness texture |
| Emit | The emission output | either | Any value you route into an Emission shader, such as metallic |
| Normal | Surface normal, tangent space | Non-Color | Normal maps, usually from a high-poly source |
| AO | Ambient occlusion | Non-Color | Contact shadows in creases |
| Combined | Full lit render | sRGB | Baked lighting for unlit or mobile games |

There is no Metallic bake type. The standard trick, which the project uses, is to plug whatever feeds Metallic into an Emission shader connected to the output, bake **Emit**, and put the material back.

### 8.3 High to low: normal maps

A **normal map** stores, in each pixel's red, green and blue, a direction that bends the low-poly surface's normal. The engine lights the flat low-poly face as if it had the bumps and bevels of the high-poly model. To bake one:

1. Make a **high-poly** version: subdivided, sculpted or with extra bevels, in the same place as the low-poly mesh.
2. Select the high-poly object, then Shift+click the low-poly to make it active.
3. In the Bake panel turn on **Selected to Active** and set **Extrusion** (or use a **Cage** object), which pushes the ray start points outward so they enclose the high-poly surface.
4. Bake type Normal, space Tangent.

Blender writes normal maps in the **OpenGL** convention, with green meaning up (+Y). glTF, Godot, Unity and three.js use the same convention. Unreal and some other tools use **DirectX** (−Y), and need the green channel inverted, which their importers can usually do for you.

The baked low-poly mesh should have the same triangulation in the engine as it had when baked, or the normals shift slightly along the triangle edges. Either triangulate before baking, or trust that your engine and Blender split quads the same way, which is usually but not always true.

### 8.4 Margins, padding and resolution

Set **Margin** to a few pixels. Cycles then smears the edge pixels of each island outward into the empty space around it, so that when the engine shrinks the texture for distance (mipmapping) the background colour does not bleed into the edges of the model. 8 pixels at 512 and 16 at 2,048 are sensible values.

Bake at the resolution you ship, or at double and downscale, which gives a cleaner result. Use powers of two: 512, 1,024, 2,048. GPUs compress and mipmap them most efficiently.

### 8.5 Running project: bake the Walker

The script bakes five maps at 512 × 512: base colour, roughness, metallic (through Emit), ambient occlusion, and a tangent-space normal map from a subdivided copy of the Walker. It then multiplies the AO into the base colour with NumPy, saves all five as PNG files, and rewires Walker_Paint to use them.

```python
# file: walker_bake.py
"""Chapter 8: bake the procedural paint, AO and a high-to-low normal map to images."""
import os
import numpy as np
import bpy

SIZE = 512
bpy.ops.wm.open_mainfile(filepath="walker_mat.blend")
scene = bpy.context.scene
scene.render.engine = "CYCLES"                  # baking is a Cycles feature
scene.cycles.device = "CPU"
scene.cycles.samples = 32
walker = bpy.data.objects["Walker"]
bpy.data.objects.remove(bpy.data.objects["Walker_LOD1"])
os.makedirs("textures", exist_ok=True)

def new_image(name, non_color):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    return img

def set_bake_target(img):
    """Cycles bakes into the *active* Image Texture node of every material."""
    for mat in walker.data.materials:
        nodes = mat.node_tree.nodes
        node = nodes.get("BakeTarget") or nodes.new("ShaderNodeTexImage")
        node.name = "BakeTarget"
        node.image = img
        nodes.active = node

def select_only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]

def save(img):
    img.filepath_raw = f"textures/{img.name}.png"
    img.file_format = "PNG"
    img.save()

def mean(img):
    px = np.empty(SIZE * SIZE * 4, dtype=np.float32)
    img.pixels.foreach_get(px)                  # fast bulk read
    return px.reshape(-1, 4)[:, :3].mean(axis=0)

select_only(walker)
bake = scene.render.bake
bake.margin = 8                                 # pixels of padding past each island

# 1. Base colour: the Diffuse pass with only its Color contribution.
base = new_image("Walker_BaseColor", non_color=False)
set_bake_target(base)
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"})

# 2. Roughness has its own bake type.
rough = new_image("Walker_Roughness", non_color=True)
set_bake_target(rough)
bpy.ops.object.bake(type="ROUGHNESS")

# 3. Metallic has none: wire it to Emission for a moment and bake EMIT.
metal = new_image("Walker_Metallic", non_color=True)
set_bake_target(metal)
paint = bpy.data.materials["Walker_Paint"]
bsdf = paint.node_tree.nodes["Principled BSDF"]
out = paint.node_tree.nodes["Material Output"]
emit = paint.node_tree.nodes.new("ShaderNodeEmission")
paint.node_tree.links.new(bsdf.inputs["Metallic"].links[0].from_socket, emit.inputs["Color"])
paint.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
bpy.ops.object.bake(type="EMIT")
paint.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
paint.node_tree.nodes.remove(emit)

# 4. Ambient occlusion, multiplied into the base colour with NumPy.
ao = new_image("Walker_AO", non_color=True)
set_bake_target(ao)
bpy.ops.object.bake(type="AO")
px_base = np.empty(SIZE * SIZE * 4, dtype=np.float32); base.pixels.foreach_get(px_base)
px_ao = np.empty_like(px_base); ao.pixels.foreach_get(px_ao)
px_base[0::4] *= px_ao[0::4]; px_base[1::4] *= px_ao[0::4]; px_base[2::4] *= px_ao[0::4]
base.pixels.foreach_set(px_base)

# 5. Normal map: a smoother high-poly copy projected onto the low-poly mesh.
high = walker.copy(); high.data = walker.data.copy(); high.name = "Walker_High"
scene.collection.objects.link(high)
sub = high.modifiers.new("Subdivision", "SUBSURF"); sub.levels = 2
normal = new_image("Walker_Normal", non_color=True)
set_bake_target(normal)
select_only(high, walker)                       # selected -> active (walker last)
bake.use_selected_to_active = True
bake.cage_extrusion = 0.02
bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
bake.use_selected_to_active = False
bpy.data.objects.remove(high)

for img in (base, rough, metal, ao, normal):
    save(img)
    r, g, b = mean(img)
    size_kb = os.path.getsize(img.filepath_raw) / 1024
    print(f"{img.name:17s} mean RGB ({r:.2f}, {g:.2f}, {b:.2f})  {size_kb:6.1f} KB")

# 6. Rewire the paint material to the baked images (glTF exports these).
nt = paint.node_tree
for node in list(nt.nodes):
    if node.bl_idname not in {"ShaderNodeBsdfPrincipled", "ShaderNodeOutputMaterial"}:
        nt.nodes.remove(node)
def tex(img, x, y):
    node = nt.nodes.new("ShaderNodeTexImage"); node.image = img
    node.location = (x, y); return node
nt.links.new(tex(base, -500, 300).outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(tex(metal, -500, 0).outputs["Color"], bsdf.inputs["Metallic"])
nt.links.new(tex(rough, -500, -300).outputs["Color"], bsdf.inputs["Roughness"])
nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.location = (-200, -600)
nt.links.new(tex(normal, -500, -600).outputs["Color"], nmap.inputs["Color"])
nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
glass_nodes = bpy.data.materials["Walker_Glass"].node_tree.nodes
glass_nodes.remove(glass_nodes["BakeTarget"])
print("Paint inputs now textured:",
      sorted(s.name for s in bsdf.inputs if s.is_linked))
bpy.ops.wm.save_as_mainfile(filepath="walker_baked.blend")
```

Output:

```text
Walker_BaseColor  mean RGB (0.54, 0.35, 0.16)   246.1 KB
Walker_Roughness  mean RGB (0.59, 0.59, 0.59)    37.5 KB
Walker_Metallic   mean RGB (0.01, 0.02, 0.03)    38.1 KB
Walker_AO         mean RGB (0.63, 0.63, 0.63)   173.9 KB
Walker_Normal     mean RGB (0.50, 0.50, 0.95)   118.8 KB
Paint inputs now textured: ['Base Color', 'Metallic', 'Normal', 'Roughness']
```

![The baked base colour texture of the Walker (shown at 384 px). Each island is a face group from Smart UV Project; the dark areas are ambient occlusion where parts meet, multiplied in by the script.](images/blender/fig_basecolor.png)

What to take from the script:

1. **`set_bake_target`** adds one Image Texture node named `BakeTarget` to every material and makes it active, which satisfies the rule in 8.1 for both materials at once.
2. **`pass_filter={"COLOR"}`** keeps only the colour contribution of the Diffuse pass, so no lighting is baked into the base colour.
3. **The Emit trick** wires whatever feeds Metallic into an Emission node, bakes, and restores the BSDF link.
4. **NumPy and `foreach_get`** read all 262,144 pixels of an image in one call. A Python loop over `image.pixels` would take hundreds of times longer. Pixels are stored as a flat list of floats in RGBA order, so `px[0::4]` is every red value.
5. **Selected to active** with a cage extrusion of 2 cm bakes the subdivided copy's rounded normals onto the game mesh. The mean of the normal map, (0.50, 0.50, 0.95), is the expected light blue of a tangent-space normal map: mostly straight out, with small deviations at the edges.
6. **The material is rewired** to the baked images, with metallic and roughness as Non-Color. The glTF exporter will pack metallic and roughness into one texture on export, as chapter 12 shows.

Multiplying AO into the base colour is a common mobile and web shortcut, because it costs no extra texture. For PC and console games, keep AO separate and export it through the glTF Material Output node or the engine's own AO slot, so that the engine's real-time lighting can combine it properly.

### 8.6 Troubleshooting bakes

| Problem | Cause | Fix |
| --- | --- | --- |
| "No active image found in material" | A material lacks an active Image Texture node | Add one to every material on the object |
| Black or empty bake | UVs missing, or object hidden from render | Check the UV map; enable the object for renders |
| Seams visible in the engine | Margin too small | Raise the bake margin; add UV island margin |
| Streaks or holes in a normal bake | Extrusion too small or too large | Adjust extrusion, or model a cage |
| Baked colours look washed out | Base colour image set to Non-Color, or data map set to sRGB | Fix the colour spaces |

### Exercises

1. **A packed ORM texture.** Many engines want ambient occlusion, roughness and metallic packed into one image's red, green and blue channels (an ORM map). Write NumPy code that reads `Walker_AO`, `Walker_Roughness` and `Walker_Metallic` and writes `Walker_ORM.png`. Which glTF texture would you plug it into, and which channels would glTF read?
2. **Bake lighting.** Bake a Combined pass of the Walker lit by the chapter 11 lights into a new image, then display it on an emission-only material. When is baked lighting worth doing for a game, and what does it cost?
3. **Resolution test.** Rerun the bake at 256, 512 and 1,024 pixels. Record the bake time and file sizes, and look at the base colour at each size in the viewport from 3 m away. Which would you ship for a web game, and why?

## Chapter 9: Rigging

A **rig** is the set of controls that moves a model. For games it is an **armature**, a skeleton of bones, with the mesh bound to it so each vertex follows one or more bones. The engine receives the bones and the weights and plays animation on them. This chapter builds the Walker's rig: eleven deforming bones that the game will see, plus control bones with inverse kinematics that only the animator uses.

### 9.1 Armatures and bones

Add an armature with **Shift+A > Armature**. Tab into its Edit Mode and you edit bones: each has a **head** (the pivot), a **tail** (which sets its length and its Y axis) and a **roll** (rotation around that axis). **E** extrudes a new bone from a selected tail, **Shift+A** adds a free bone, and **Ctrl+P** parents selected bones to the active one, either **Connected** (the child's head snaps to the parent's tail) or **Keep Offset**.

Armatures have three modes:

| Mode | Tab key | What you change |
| --- | --- | --- |
| Object Mode | | The whole armature object |
| Edit Mode | Tab | The **rest pose**: bone positions, parents, roll |
| Pose Mode | Ctrl+Tab | The **pose**: bone rotations and locations for animation |

Bones are named like objects, and the same `.L` and `.R` suffixes mark sides. **Armature > Symmetrize** in Edit Mode copies `.L` bones to `.R` across X. In the Bone properties, **Deform** decides whether the bone moves vertices. Turn it off for control bones.

### 9.2 Binding the mesh: weights

The mesh follows the armature through an **Armature modifier**, which reads **vertex groups** whose names match bone names. A vertex in group `shin.L` with weight 1.0 moves fully with the shin bone. A vertex in two groups with weights 0.5 each moves halfway between them, which is how soft, organic deformation works.

There are three ways to make the weights:

1. **Automatic weights.** Select the mesh, Shift+select the armature, **Ctrl+P > With Automatic Weights**. Blender calculates smooth weights by bone proximity. Good first pass for organic characters, usually needing cleanup.
2. **Weight painting.** In **Weight Paint** mode you paint weights with a brush: red is 1.0, blue is 0. Select a bone with Ctrl+click to paint its group.
3. **Rigid weights by script or by assignment.** Each part is fully in one group. Perfect for robots, vehicles and anything with hard joints.

The Walker already has rigid weights from chapter 5, so its binding is just the Armature modifier and a parent.

Game engines limit how many bones may influence one vertex, commonly four, and some mobile setups two. Use **Weights > Limit Total** in Weight Paint mode to enforce it, and **Normalize All** so each vertex's weights add up to 1.

### 9.3 Forward and inverse kinematics

With **forward kinematics** (FK) you rotate each bone in the chain yourself: thigh, then shin, then foot. It gives full control and is natural for arcs such as arm swings.

With **inverse kinematics** (IK) you move a target, such as a foot control, and Blender rotates the chain to reach it. IK is natural for anything that must stay planted: feet on the ground, hands on a wheel. An IK constraint on the shin with a **chain length** of 2 rotates the shin and thigh. A **pole target** decides which way the knee points.

The standard leg setup, which the Walker uses:

1. Deforming bones `thigh`, `shin`, `foot`, connected in a chain.
2. A control bone `foot_ik`, parented to the root, not deforming, at the ankle and aligned with the foot.
3. A control bone `knee_pole` in front of the knee, parented to the root, not deforming.
4. An **IK** constraint on the shin, target `foot_ik`, pole `knee_pole`, chain length 2.
5. A **Copy Rotation** constraint on the foot, target `foot_ik`, so the foot stays flat when the leg moves.

The **pole angle** rotates the chain around the line from hip to ankle. If the knee twists sideways when you add the pole, the pole angle is wrong: try −90°, 90°, 0° and 180° until the rest pose does not move. The script below measures this as "rest-pose drift" so you can see when it is right.

### 9.4 Rigs and game engines

Engines import only bones and weights. Constraints, IK, drivers and custom shapes stay in Blender. That is fine, because the exporter **bakes** the result: it samples every bone's final pose at every frame and writes plain rotations and positions. So you can animate with all of Blender's tools and still ship a simple skeleton. Two consequences:

1. Keep the **deforming skeleton** clean and named the way the engine and any shared animations expect.
2. Mark control bones non-deforming and export **deform bones only**, so the game never sees `foot_ik` or `knee_pole`.

For humanoid characters, the bundled **Rigify** add-on generates a complete rig with FK/IK switching from a meta-rig, plus a separate deform skeleton. Unity's Humanoid avatar, Unreal's retargeting and Godot's skeleton profile can map a Rigify-style skeleton to their own. For a simple mech, a hand-built rig like the Walker's is clearer and lighter.

### 9.5 Running project: rig the Walker

The bones, in armature space (metres):

| Bone | Head | Tail | Parent | Deforms |
| --- | --- | --- | --- | --- |
| root | (0, 0, 0) | (0, 0.4, 0) | | no |
| pelvis | (0, 0, 0.95) | (0, 0, 1.07) | root | yes |
| torso | (0, 0, 1.07) | (0, 0, 1.55) | pelvis, connected | yes |
| head | (0, −0.25, 1.55) | (0, −0.25, 1.70) | torso | yes |
| gun.L | (0.45, 0.05, 1.32) | (0.45, −0.35, 1.32) | torso | yes |
| thigh.L | (0.30, 0, 0.95) | (0.30, −0.02, 0.52) | pelvis | yes |
| shin.L | (0.30, −0.02, 0.52) | (0.30, 0, 0.10) | thigh.L, connected | yes |
| foot.L | (0.30, 0, 0.10) | (0.30, −0.20, 0.04) | shin.L, connected | yes |
| foot_ik.L | (0.30, 0, 0.10) | (0.30, −0.20, 0.04) | root | no |
| knee_pole.L | (0.30, −0.60, 0.52) | (0.30, −0.70, 0.52) | root | no |

The right side mirrors X. The knee sits 2 cm in front of the line from hip to ankle. That small bend tells the IK solver which way the knee should fold, so it never snaps backwards.

```python
# file: walker_rig.py
"""Chapter 9: build an armature with IK legs and bind the Walker with rigid weights."""
import math
import bpy
from mathutils import Matrix, Vector

bpy.ops.wm.open_mainfile(filepath="walker_baked.blend")
walker = bpy.data.objects["Walker"]

arm_data = bpy.data.armatures.new("WalkerRig")
rig = bpy.data.objects.new("WalkerRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
rig.show_in_front = True
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")             # bones are created in Edit Mode

def bone(name, head, tail, parent=None, deform=True, connect=False):
    eb = arm_data.edit_bones.new(name)
    eb.head, eb.tail = Vector(head), Vector(tail)
    eb.parent = arm_data.edit_bones[parent] if parent else None
    eb.use_connect = connect
    eb.use_deform = deform
    return eb

bone("root", (0, 0, 0), (0, 0.4, 0), deform=False)
bone("pelvis", (0, 0, 0.95), (0, 0, 1.07), "root")
bone("torso", (0, 0, 1.07), (0, 0, 1.55), "pelvis", connect=True)
bone("head", (0, -0.25, 1.55), (0, -0.25, 1.70), "torso")
for side, x in (("L", 0.30), ("R", -0.30)):
    gx = 0.45 if side == "L" else -0.45
    bone(f"gun.{side}", (gx, 0.05, 1.32), (gx, -0.35, 1.32), "torso")
    bone(f"thigh.{side}", (x, 0, 0.95), (x, -0.02, 0.52), "pelvis")
    bone(f"shin.{side}", (x, -0.02, 0.52), (x, 0, 0.10), f"thigh.{side}", connect=True)
    bone(f"foot.{side}", (x, 0, 0.10), (x, -0.20, 0.04), f"shin.{side}", connect=True)
    # Controls the animator moves; they never deform the mesh.
    bone(f"foot_ik.{side}", (x, 0, 0.10), (x, -0.20, 0.04), "root", deform=False)
    bone(f"knee_pole.{side}", (x, -0.60, 0.52), (x, -0.70, 0.52), "root", deform=False)
bpy.ops.object.mode_set(mode="POSE")

for side in ("L", "R"):
    ik = rig.pose.bones[f"shin.{side}"].constraints.new("IK")
    ik.target, ik.subtarget = rig, f"foot_ik.{side}"
    ik.pole_target, ik.pole_subtarget = rig, f"knee_pole.{side}"
    ik.pole_angle = math.radians(-90)
    ik.chain_count = 2                             # shin + thigh
    rot = rig.pose.bones[f"foot.{side}"].constraints.new("COPY_ROTATION")
    rot.target, rot.subtarget = rig, f"foot_ik.{side}"   # foot stays level
bpy.ops.object.mode_set(mode="OBJECT")

# Bind: parent the mesh and add an Armature modifier that uses vertex groups.
walker.parent = rig
mod = walker.modifiers.new("Armature", "ARMATURE")
mod.object = rig
mod.use_vertex_groups = True

deform = {b.name for b in arm_data.bones if b.use_deform}
groups = {g.name for g in walker.vertex_groups}
print("Deforming bones:", len(deform), "| vertex groups:", len(groups),
      "| groups without a bone:", sorted(groups - deform) or "none")

def drift(rig):
    """Largest angle (degrees) between each bone's rest and posed direction."""
    bpy.context.view_layer.update()
    worst = 0.0
    for pb in rig.pose.bones:
        rest = pb.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))
        posed = pb.matrix.to_3x3() @ Vector((0, 1, 0))
        worst = max(worst, math.degrees(rest.angle(posed)))
    return worst
print(f"Rest-pose drift with IK on: {drift(rig):.2f} degrees")

# Test the leg: lift the left foot control 20 cm and move it 15 cm forward.
ctrl = rig.pose.bones["foot_ik.L"]
# pb.location is in the bone's own axes; pb.matrix is in armature space,
# so set the matrix to move the control in plain world-style terms.
ctrl.matrix = Matrix.Translation((0, -0.15, 0.20)) @ ctrl.matrix
bpy.context.view_layer.update()
knee = rig.matrix_world @ rig.pose.bones["shin.L"].head
foot = rig.matrix_world @ rig.pose.bones["foot.L"].head
print(f"Left knee now at y={knee.y:+.3f} z={knee.z:.3f} (bends forward: {knee.y < -0.02})")
print(f"Left ankle now at y={foot.y:+.3f} z={foot.z:.3f}")
ctrl.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath="walker_rig.blend")
```

Output:

```text
Deforming bones: 11 | vertex groups: 11 | groups without a bone: none
Rest-pose drift with IK on: 0.00 degrees
Left knee now at y=-0.334 z=0.678 (bends forward: True)
Left ankle now at y=-0.150 z=0.300
```

The test at the end moves the left foot control 15 cm forward and 20 cm up. The ankle follows exactly, to (−0.150, 0.300), and the knee comes forward and up to y = −0.334, which is a correct, forward-bending knee. Drift 0.00 degrees means the IK and Copy Rotation constraints leave the rest pose untouched.

An early version of this rig had `foot_ik` lying flat while the foot bone pointed slightly down toward the toe. The Copy Rotation constraint then rotated the foot by the difference, and the drift check reported 16.7 degrees. Aligning the control with the bone it drives fixed it. Measuring the rest pose like this catches rig mistakes before they reach the animation.

Two API details:

1. **Bones are created in Edit Mode** as `edit_bones`. Pose-mode data (`pose.bones`) and constraints exist only after leaving Edit Mode. Edit bones are invalid outside Edit Mode, so never keep references to them.
2. **`pose_bone.location` is in the bone's own axes**, relative to its rest position, not in world axes. The foot control points forward and down, so moving it "up" means a mix of its local Y and Z. The script sets `pose_bone.matrix`, which is in armature space, to move it in plain terms. Chapter 10 converts offsets to bone space for keyframing instead.

### Exercises

1. **Automatic weights on a soft mesh.** Make a cylinder 2 m tall with 20 loop cuts, add a three-bone chain inside it, and bind it with automatic weights. Bend the middle bone 60 degrees and inspect the deformation. Then bind the Walker the same way and describe why automatic weights are wrong for it.
2. **Find the pole angle by script.** Write a function that tries pole angles of −180° to 180° in steps of 15°, measures the rest-pose drift for each, and returns the best. Run it on a copy of the Walker rig with the knee_pole moved to the side, at (0.9, 0, 0.52).
3. **A head that aims.** Add a control bone `look_target` 2 m in front of the Walker at head height, and a **Damped Track** constraint on the `head` bone so the sensor always points at it. Move the target and check that the export in chapter 12 still contains only the eleven deforming bones.

## Chapter 10: Animation

Animation in Blender is values changing over time, stored as **keyframes** on **F-curves**, grouped in **actions**. A game needs short, looping clips with clean names, such as Walk, Run and Idle, that the engine can blend and switch between. This chapter keys the Walker's walk cycle and idle, using the Blender 5 animation system with **slotted actions**, and shows the parts of the API that changed in Blender 5.0.

### 10.1 Keyframes

Hover over any property and press **I** to insert a keyframe at the current frame; a keyed property turns yellow, and green when animated but not keyed on this frame. In the 3D Viewport, **I** keys the selected objects' or bones' transforms. Move to another frame, change the value, key again, and Blender interpolates between.

The editors:

| Editor | Use |
| --- | --- |
| Timeline | Play (Space), scrub, set the frame range |
| Dope Sheet | Keyframe timing: move, copy, scale keys in time |
| Graph Editor | The shape of each F-curve: easing, overshoot, cycles |
| NLA Editor | Arrange whole actions as strips, layer and blend them |

### 10.2 F-curves and interpolation

An **F-curve** is one animated value, such as the Z location of the pelvis, as a curve over time. Each keyframe has handles that shape the curve. **T** in the Graph Editor sets interpolation for the selected keys:

| Interpolation | Shape | Use |
| --- | --- | --- |
| Bezier (default) | Smooth ease in and out | Most motion |
| Linear | Straight line, constant speed | Feet sliding on the ground, conveyor belts, spinning |
| Constant | Jumps at each key | Blinking lights, stepped animation |

The default handle type, **Auto Clamped**, never overshoots at a key that is a peak or a valley. It can still dip between two equal keys if the next key pulls the handle, which the project meets below.

F-curves can have **modifiers**. The **Cycles** modifier repeats the curve forever, which is how you make looping clips without keying every loop. A clean loop needs the last key to equal the first, one cycle length later.

### 10.3 Actions and slots in Blender 5

An **action** is a reusable clip of animation, such as Walk. Since Blender 4.4 actions are **slotted**: one action can hold animation for several data-blocks, each in its own **slot**, and the keys live in a **channelbag** for each slot. Since Blender 5.0, the old shortcut `action.fcurves` is gone. To reach an action's F-curves in Python:

```python
from bpy_extras import anim_utils
channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
for fcurve in channelbag.fcurves:
    print(fcurve.data_path, fcurve.array_index)
```

When you assign an action to an object (`ob.animation_data.action = action`), Blender picks or creates a suitable slot, and `ob.animation_data.action_slot` tells you which. Most tutorials and add-ons written before 2025 use `action.fcurves` and fail on Blender 5.x with an `AttributeError`.

Give each game clip **Fake User** (the shield icon beside its name) so it is saved even when not assigned, and set its **Manual Frame Range**, which exporters use as the clip length.

### 10.4 The walk cycle

A walk cycle has four key poses per step. For one leg:

1. **Contact**: heel strikes, foot in front, body at its lowest.
2. **Down and passing**: the foot is under the body, carrying the weight, while the other leg swings past.
3. **Toe off**: the foot is behind, about to lift.
4. **Swing**: the foot is in the air, moving forward to the next contact.

The other leg does the same half a cycle later. For an **in-place** cycle, which is what most games want, the body stays at the origin and the planted foot slides backward at constant speed; the game moves the character forward at the matching speed. The stride length divided by the time the foot is planted gives that speed. If the game's speed does not match, the feet appear to skate.

The pelvis bobs down at each contact and up at each passing pose. Because the Walker's legs are fully straight at rest, the pelvis must stay lower than rest throughout, or the IK chain cannot reach the feet and lifts them off the floor. That is true of any IK leg: a straight leg has nowhere to go.

### 10.5 Running project: Walk and Idle

The Walk action loops in 24 frames, one second at 24 fps, with a 40 cm stride. The Idle loops in 48 frames with a slow bob and a little sway of the guns.

```python
# file: walker_animate.py
"""Chapter 10: key a looping walk cycle and an idle, the Blender 5 way (slotted actions)."""
import math
import bpy
from bpy_extras import anim_utils
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath="walker_rig.blend")
scene = bpy.context.scene
scene.render.fps = 24
rig = bpy.data.objects["WalkerRig"]
pose = rig.pose.bones
rig.animation_data_create()

def set_offset(pb, offset):
    """Place a root-parented control `offset` metres from rest, in armature axes."""
    rest_rot = pb.bone.matrix_local.to_3x3()
    pb.location = rest_rot.inverted() @ Vector(offset)

def key(pb, frame, offset=None, rot_z=None):
    if offset is not None:
        set_offset(pb, offset)
        pb.keyframe_insert("location", frame=frame)
    if rot_z is not None:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, math.radians(rot_z))
        pb.keyframe_insert("rotation_euler", frame=frame)

def new_action(name):
    action = bpy.data.actions.new(name)
    action.use_fake_user = True                # keep it even when unassigned
    rig.animation_data.action = action          # Blender also assigns a slot
    return action

def finish(action, cycle_end):
    """Cyclic F-curves; linear foot slides so the stance foot never skates."""
    slot = rig.animation_data.action_slot
    channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
    for fc in channelbag.fcurves:
        fc.modifiers.new("CYCLES")
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    action.frame_range = (1, cycle_end)
    action.use_frame_range = True               # exporters read this range
    return channelbag

# Walk: one stride every 12 frames, a full cycle in 24 (one second).
STRIDE = 0.40                                  # metres the stance foot slides
walk = new_action("Walk")
for side, phase in (("L", 0), ("R", 12)):
    foot = pose[f"foot_ik.{side}"]
    f = lambda frame: 1 + (frame + phase) % 24
    key(foot, f(0), (0, -STRIDE / 2, 0.0))      # heel strike, foot in front
    key(foot, f(12), (0, STRIDE / 2, 0.0))      # toe off, foot behind
    key(foot, f(18), (0, 0.0, 0.12))            # swing: lifted, passing
    first = (0, STRIDE / 2 if phase else -STRIDE / 2, 0.0)
    key(foot, 25, first)                        # frame 25 = frame 1: clean loop
# The legs are straight at rest, so the pelvis must drop to let the knees bend.
for frame, z, tilt in ((1, -0.08, 4), (7, -0.04, 0), (13, -0.08, -4), (19, -0.04, 0), (25, -0.08, 4)):
    key(pose["pelvis"], frame, (0, 0, z), rot_z=tilt)
bag = finish(walk, 24)
HEEL_STRIKE = {"L": {1, 25}, "R": {13}}          # stance runs heel strike -> toe off
for fc in bag.fcurves:
    for side, frames in HEEL_STRIKE.items():
        if fc.data_path == f'pose.bones["foot_ik.{side}"].location':
            for kp in fc.keyframe_points:
                if int(kp.co.x) in frames:
                    kp.interpolation = "LINEAR"     # flat, constant-speed stance

# Idle: slow breathing bob and a little gun sway, two seconds long.
for pb in pose:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    pb.rotation_euler = (0, 0, 0)
idle = new_action("Idle")
for frame, z in ((1, 0.0), (25, -0.015), (49, 0.0)):
    key(pose["pelvis"], frame, (0, 0, z))
for frame, angle in ((1, 0), (25, 3), (49, 0)):
    key(pose["gun.L"], frame, rot_z=angle)
    key(pose["gun.R"], frame, rot_z=-angle)
finish(idle, 48)

# Inspect: every action, its slot, and its F-curves (action.fcurves is gone in 5.x).
for action in (walk, idle):
    for slot in action.slots:
        cb = anim_utils.action_get_channelbag_for_slot(action, slot)
        keys = sum(len(fc.keyframe_points) for fc in cb.fcurves)
        print(f"{action.name}: slot '{slot.identifier}', {len(cb.fcurves)} F-curves, "
              f"{keys} keys, frames {tuple(int(f) for f in action.frame_range)}")

# Play the walk and sample the left ankle at the key poses.
rig.animation_data.action = walk
for frame in (1, 7, 13, 19, 25):
    scene.frame_set(frame)
    ankle = rig.matrix_world @ pose["foot.L"].head
    print(f"frame {frame:2d}: left ankle y={ankle.y:+.3f} z={ankle.z:.3f}  "
          f"pelvis z={(rig.matrix_world @ pose['pelvis'].head).z:.3f}")

# Stash Idle on an NLA track so both actions travel with the file and exporters.
track = rig.animation_data.nla_tracks.new()
track.name = "Idle"
track.strips.new("Idle", 1, idle)
track.mute = True
scene.frame_start, scene.frame_end = 1, 24
bpy.ops.wm.save_as_mainfile(filepath="walker_anim.blend")
```

Output:

```text
Walk: slot 'OBWalkerRig', 12 F-curves, 54 keys, frames (1, 24)
Idle: slot 'OBWalkerRig', 9 F-curves, 27 keys, frames (1, 48)
frame  1: left ankle y=-0.200 z=0.100  pelvis z=0.870
frame  7: left ankle y=+0.000 z=0.100  pelvis z=0.910
frame 13: left ankle y=+0.200 z=0.100  pelvis z=0.870
frame 19: left ankle y=+0.000 z=0.220  pelvis z=0.910
frame 25: left ankle y=-0.200 z=0.100  pelvis z=0.870
```

Reading the samples: at frame 1 the left ankle is 20 cm in front (y = −0.200), at frame 13 it is 20 cm behind, in between it passes the middle at floor height, and at frame 19 it is lifted to 22 cm in the swing. Frame 25 matches frame 1 exactly, so the loop is seamless. The pelvis alternates between 0.870 and 0.910 m.

Three problems came up while writing this script, and each is a classic:

1. **Overextended legs.** A first version bobbed the pelvis 2 cm *above* rest at the passing pose. The leg could not reach, and the planted foot rose 2 cm off the floor at frame 7. Keeping the pelvis below rest fixed it.
2. **A loop that was not a loop.** The Cycles modifier repeats from the first key to the last key. Without a key at frame 25 equal to frame 1, the left foot's cycle was 18 frames long and the right foot's 12, so the feet drifted apart. Adding the closing key made both cycles 24 frames.
3. **A foot that sank.** With Bezier keys, the planted foot's height dipped 2 cm below the floor between contact and toe off, because the swing key after it bent the handle. Setting the key at heel strike to **Linear** makes the whole planted phase flat and constant-speed.

### 10.6 The NLA Editor

The **Nonlinear Animation** editor arranges actions as **strips** on **tracks**, like clips in a video editor. You can blend a layer of gun recoil over the walk, or sequence a cut scene. For export, the NLA is also where you **stash** actions: pushing an action down to a track keeps it attached to the object. The glTF exporter's default mode exports every action that is active or stashed on the object as its own animation, named after the action.

The script stashes Idle on a muted NLA track and leaves Walk active. Chapter 12 shows both arriving in the `.glb`.

### 10.7 Shape keys

**Shape keys** store alternative vertex positions for a mesh, such as a blink or a dented panel, and blend between them with a value from 0 to 1. They export to glTF as **morph targets** and to FBX as blend shapes. Game uses include facial expressions, corrective shapes for elbows and damage states. Add them in **Object Data > Shape Keys**: the first is the **Basis**, and each new key is edited in Edit Mode while it is selected. Animate the key's value like any other property. Keep their number low; every morph target costs memory and GPU time in the engine.

### Exercises

1. **A run from the walk.** Write a script that copies the Walk action as Run and squeezes its keys into a 16-frame cycle by scaling the frame of every key and handle around frame 1. Sample the left ankle at frames 1, 5, 9, 13 and 17 to check that the loop still closes. What else would make it read as a run rather than a fast walk?
2. **Root motion.** Change the walk so the `root` bone moves forward 0.8 m over the 24 frames and the planted feet stay still in world space. What must the game do differently with a root-motion clip compared with an in-place one?
3. **Gun recoil layer.** Make a 6-frame action `Fire` that kicks `gun.L` back 5 cm and returns, and add it on an NLA track above Walk with **Add** blending. Play both together. How would you play the same thing in an engine?

## Chapter 11: Lighting, cameras and rendering

Game assets are judged in the engine, but you still render in Blender: for portfolio shots, store pages, concept presentations, icons and sprite sheets, and to check materials under controlled light. Blender has two render engines. **EEVEE** rasterises on the GPU like a game engine and renders in seconds. **Cycles** traces light paths physically and is slower but more accurate, and it is also the engine that bakes. This chapter lights and renders the Walker from a script.

### 11.1 EEVEE and Cycles

| | EEVEE | Cycles |
| --- | --- | --- |
| Method | Real-time rasterisation, with ray-traced reflections and shadows options | Path tracing |
| Speed | Seconds per frame | Seconds to minutes per frame |
| Hardware | Needs a GPU | CPU or GPU (CUDA, OptiX, HIP, Metal, oneAPI) |
| Baking | No | Yes |
| Best for | Previews, stylised work, turntables, game-like looks | Final stills, accurate glass and light, baking |
| Python identifier | `BLENDER_EEVEE` | `CYCLES` |

Before Blender 5.0 the rebuilt EEVEE of 4.2 was called `BLENDER_EEVEE_NEXT` in Python; in 5.x it is `BLENDER_EEVEE` again. Scripts written for 4.2 to 4.5 that set the old name fail on 5.x.

Cycles on the CPU needs no graphics drivers at all, which is why the scripts in this book render and bake with it: they run on any machine, including a headless server. EEVEE needs a GPU and a graphics context even in background mode. In the environment used to test this book, which has no GPU, an EEVEE render crashed Blender, so the EEVEE settings below were not run.

### 11.2 Lights

| Light | Behaves like | Notes |
| --- | --- | --- |
| Point | A bulb | Light falls off with distance |
| Sun | The sun | Parallel rays, strength in irradiance (W/m²), distance does not matter |
| Spot | A spotlight | Cone angle and blend |
| Area | A softbox or window | Size controls shadow softness; the best general-purpose light |

**Three-point lighting** is the classic setup for presenting an object: a strong **key** light to one side and above, a weaker **fill** from the other side to lift the shadows, and a **rim** light behind to separate the silhouette from the background. Large area lights give soft, flattering shadows; small ones give crisp ones.

The **World** provides light from all directions. A plain dark colour keeps attention on the model; an HDRI environment image gives realistic reflections and is the quickest way to make metal look like metal.

### 11.3 Cameras

The camera's **focal length** works like a real lens. 50 mm is neutral; 85 mm and longer flatten the perspective, which flatters products and characters; 24 mm and wider exaggerate depth for drama. Set the camera **orthographic** for icons, isometric sprites and technical views.

To keep a camera pointed at the subject, give it a **Track To** constraint aimed at an Empty. You then move the camera freely, or animate it around the subject for a turntable, and it always frames the target. **Numpad 0** looks through the active camera, and **Ctrl+Alt+Numpad 0** moves the camera to the current view.

### 11.4 Colour management

Blender renders in a linear colour space and then maps the result to the screen with a **view transform**. Since Blender 4.0 the default is **AgX**, which handles bright highlights gracefully by desaturating them toward white, as film does. **Standard** applies no tone mapping. For game work, match what the engine does: if your engine uses ACES or AgX-like tone mapping, preview with AgX; for sprites and UI icons that must keep exact colours, use Standard.

### 11.5 Running project: render the Walker

```python
# file: walker_render.py
"""Chapter 11: light, frame and render the Walker with Cycles from a script."""
import math
import os
import time
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
scene = bpy.context.scene

def add_light(name, kind, energy, location, size=1.0, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, kind)
    data.energy, data.color = energy, color
    if kind == "AREA":
        data.size = size
    ob = bpy.data.objects.new(name, data)
    ob.location = location
    scene.collection.objects.link(ob)
    return ob

# 1. A floor, a target to aim at, and a camera that tracks it.
bpy.ops.mesh.primitive_plane_add(size=20)
floor_mat = bpy.data.materials.new("Floor")
floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
bpy.context.active_object.data.materials.append(floor_mat)

target = bpy.data.objects.new("CamTarget", None)
target.location = (0, 0, 0.85)
scene.collection.objects.link(target)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
cam.data.lens = 50                                 # mm; longer lens = flatter look
cam.location = (2.6, -3.4, 1.6)
track = cam.constraints.new("TRACK_TO")
track.target = target                              # always points at the Walker
scene.collection.objects.link(cam)
scene.camera = cam

# 2. Three-point lighting: key, fill and a cool rim light from behind.
for light in (add_light("Key", "AREA", 180, (3, -2, 3.5), size=2),
              add_light("Fill", "AREA", 40, (-3, -2.5, 2), size=3),
              add_light("Rim", "AREA", 200, (-1, 3, 2.5), size=1, color=(0.6, 0.8, 1.0))):
    aim = light.constraints.new("TRACK_TO")
    aim.target = target
scene.world = bpy.data.worlds.new("World")
scene.world.color = (0.02, 0.02, 0.025)

# 3. Render settings: Cycles on the CPU, denoised, a modest sample count.
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.render.resolution_percentage = 50            # preview at half size
scene.view_settings.view_transform = "AgX"         # Blender's default since 4.0
scene.frame_set(7)                                 # a mid-stride pose
os.makedirs("renders", exist_ok=True)
scene.render.filepath = os.path.abspath("renders/walker_frame07.png")

start = time.time()
bpy.ops.render.render(write_still=True)
w = scene.render.resolution_x * scene.render.resolution_percentage // 100
h = scene.render.resolution_y * scene.render.resolution_percentage // 100
print(f"Rendered {w}x{h}, {scene.cycles.samples} samples, denoised, "
      f"in {time.time() - start:.1f} s -> renders/walker_frame07.png")
bpy.ops.wm.save_as_mainfile(filepath="walker_render.blend")
```

Output:

```text
Rendered 480x360, 64 samples, denoised, in 4.4 s -> renders/walker_frame07.png
```

The render at the start of this book is that image. The key settings are deliberate:

1. **64 samples with denoising** is enough for a clean still with area lights. Without the denoiser you would need several hundred samples for the same smoothness.
2. **50% resolution percentage** renders a quick preview. Set it to 100% for the final frame without changing the aspect ratio.
3. **`scene.frame_set(7)`** poses the rig at frame 7 of the walk before rendering, because rendering uses the evaluated scene at the current frame.
4. **Track To constraints** aim the camera and all three lights at one Empty, so you can move any of them and they keep pointing at the Walker.

For EEVEE you would set `scene.render.engine = "BLENDER_EEVEE"` and use `scene.eevee` settings such as `taa_render_samples` and `use_raytracing`. Because EEVEE was not runnable in the test environment, check those property names against your Blender version with Python Tooltips before relying on them.

### 11.6 Rendering for games

Blender renders are useful game assets in their own right:

1. **Icons and thumbnails**: an orthographic camera, transparent background (**Render Properties > Film > Transparent**), and a consistent light rig saved in a template file.
2. **Sprite sheets** for 2D games: render a character's animation from four or eight directions, frame by frame, and pack the frames. A script that rotates the camera around an Empty and renders each frame makes this a one-click job.
3. **Turntables** for store pages and portfolios: animate the Empty's Z rotation 360 degrees and render to a video with **Output Properties > File Format > FFmpeg Video**.
4. **Look-development**: check materials under neutral HDRI light, close to what the engine will do.

### Exercises

1. **Turntable.** Parent the camera to the Empty `CamTarget`, keyframe the Empty's Z rotation from 0 to 360 degrees over 96 frames with linear interpolation, and render the animation at 25% resolution to a PNG sequence. Which property makes the render write a sequence instead of one still?
2. **Eight-direction sprites.** Write a script that renders the Walker at frame 1 from eight directions, 45 degrees apart, with an orthographic camera and a transparent background, saving `walker_dir0.png` to `walker_dir7.png`.
3. **Sample budget.** Render the same frame at 16, 64 and 256 samples, with and without denoising. Record the times and compare the noise. Which combination gives the best quality per second?

## Chapter 12: Exporting to game engines and the web

Everything so far ends here: getting the Walker out of Blender and into a game. The best format for that is **glTF 2.0**, an open standard from the Khronos Group designed to be the "JPEG of 3D": compact, fast to load and read directly by web and game engines. **FBX** is the older, proprietary format that Unity and Unreal pipelines still use widely. Blender exports both, and this chapter exports the Walker to both and checks the result.

### 12.1 glTF in brief

A glTF asset is a JSON description of a scene, nodes, meshes, materials, skins and animations, plus binary buffers of vertex data and images. It comes in two packagings:

| Form | Files | Use |
| --- | --- | --- |
| `.glb` (binary) | One file with everything inside | Shipping to engines and the web; the usual choice |
| `.gltf` + `.bin` + textures | Separate files | When you want to edit the JSON or share textures between assets |

glTF uses **Y up**, **metres**, **right-handed** coordinates and PBR metallic-roughness materials, the same model as Blender's Principled BSDF. The exporter converts Blender's Z up to Y up for you; with that option on, a model whose front faces Blender's −Y faces glTF's +Z, which is the direction three.js and Godot treat as the model's front.

| Engine or library | How it reads glTF |
| --- | --- |
| three.js | `GLTFLoader` |
| Godot 4 | Native import of `.glb` and `.gltf`; can also import `.blend` files directly by calling a local Blender in the background |
| Unreal Engine 5 | Built-in glTF importer through the Interchange framework |
| Unity | The glTFast package (`com.unity.cloud.gltfast`); FBX remains Unity's default |
| Babylon.js, PlayCanvas | Native loaders |

### 12.2 Exporter settings that matter

In **File > Export > glTF 2.0** the settings that matter most for games, and their Python names:

| Setting | Python | What to choose |
| --- | --- | --- |
| Format | `export_format` | `GLB` for one file |
| Limit to Selected | `use_selection` | On, with the mesh and its armature selected |
| +Y Up | `export_yup` | On |
| Apply Modifiers | `export_apply` | On (the Armature modifier is never applied) |
| Animation mode | `export_animation_mode` | `ACTIONS`: one glTF animation per action |
| Always Sample Animations | `export_force_sampling` | On, so IK and constraints are baked into keys |
| Export Deformation Bones Only | `export_def_bones` | On, so control bones stay out |
| Images | `export_image_format` | `AUTO` keeps PNG or JPEG as they are; `WEBP` makes smaller files |
| Compression | `export_draco_mesh_compression_enable` | Draco compression, for large web assets |
| Custom Properties | `export_extras` | On to pass game data through `extras` |

Custom properties are a simple way to send gameplay data with an asset. Add a property such as `hit_points = 120` to an object in **Object Properties > Custom Properties**, export with Custom Properties on, and it appears in that node's `extras` in the glTF, where your engine's import script can read it.

### 12.3 Running project: export the Walker

```python
# file: walker_export.py
"""Chapter 12: export the Walker as glTF binary (.glb) and FBX, then inspect the .glb."""
import json
import os
import struct
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
os.makedirs("export", exist_ok=True)

# Select only what ships: the rig and the mesh skinned to it.
bpy.ops.object.select_all(action="DESELECT")
for name in ("WalkerRig", "Walker"):
    bpy.data.objects[name].select_set(True)

# 1. glTF 2.0 binary: one file holding mesh, skin, materials, textures, clips.
bpy.ops.export_scene.gltf(
    filepath="export/walker.glb",
    export_format="GLB",
    use_selection=True,
    export_yup=True,                     # glTF is Y-up; Blender is Z-up
    export_apply=True,                   # apply modifiers (except Armature)
    export_animations=True,
    export_animation_mode="ACTIONS",     # one glTF animation per action
    export_force_sampling=True,          # bake IK and constraints into keys
    export_def_bones=True,               # deforming bones only, no IK controls
    export_image_format="AUTO",
)

# 2. FBX for engines that prefer it (Unity, Unreal).
bpy.ops.export_scene.fbx(
    filepath="export/walker.fbx",
    use_selection=True,
    apply_scale_options="FBX_SCALE_ALL", # 1 Blender metre = 1 engine unit
    object_types={"ARMATURE", "MESH"},
    use_armature_deform_only=True,
    add_leaf_bones=False,                # no extra "_end" bones
    bake_anim=True,
    bake_anim_use_all_actions=True,
    path_mode="COPY", embed_textures=True,
)

def read_glb(path):
    """A .glb is a 12-byte header, a JSON chunk, then a binary chunk."""
    with open(path, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        doc = json.loads(f.read(chunk_len))
    assert magic == b"glTF" and chunk_type == b"JSON"
    return version, length, doc

version, length, gltf = read_glb("export/walker.glb")
mesh = gltf["meshes"][0]
tris = sum(gltf["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
print(f"walker.glb: glTF {version}, {length / 1024:.0f} KB")
print(f"  meshes {len(gltf['meshes'])}, primitives {len(mesh['primitives'])}, triangles {tris}")
print(f"  joints {len(gltf['skins'][0]['joints'])}:",
      ", ".join(gltf["nodes"][j]["name"] for j in gltf["skins"][0]["joints"]))
print("  materials:", [m["name"] for m in gltf["materials"]])
print("  images:", [i.get("name") for i in gltf.get("images", [])])
for anim in gltf["animations"]:
    times = gltf["accessors"][anim["samplers"][0]["input"]]
    print(f"  animation {anim['name']!r}: {len(anim['channels'])} channels, "
          f"{times['max'][0]:.2f} s")
print(f"walker.fbx: {os.path.getsize('export/walker.fbx') / 1024:.0f} KB")
```

Output:

```text
walker.glb: glTF 2, 639 KB
  meshes 1, primitives 2, triangles 1920
  joints 11: pelvis, thigh.L, shin.L, foot.L, thigh.R, shin.R, foot.R, torso, gun.L, gun.R, head
  materials: ['Walker_Paint', 'Walker_Glass']
  images: ['Walker_Normal', 'Walker_BaseColor', 'Walker_Metallic-Walker_Roughness']
  animation 'Idle': 33 channels, 2.00 s
  animation 'Walk': 33 channels, 1.00 s
walker.fbx: 661 KB
```

The output confirms everything the engine needs:

1. **1,920 triangles in two primitives**: one per material, paint and glass.
2. **Eleven joints** and no control bones: `root`, `foot_ik` and `knee_pole` stayed out because they do not deform.
3. **Both animations**, Walk at 1.00 s and Idle at 2.00 s, each with 33 channels: a translation, rotation and scale channel for each of the eleven joints. Sampling turned the IK-driven leg motion into plain joint rotations.
4. **Three images**: the exporter combined the separate metallic and roughness textures into one image named `Walker_Metallic-Walker_Roughness`, with roughness in green and metallic in blue as glTF requires.

The exporter also printed warnings: that one texture is used by more than one image node, which is harmless here, and that it baked the animation because some channels mix interpolation types, which is exactly what we want. In the test environment it also reported that the Draco and meshoptimizer compression libraries were missing, because the `bpy` module from PyPI does not include them. The full Blender download does include Draco.

The function `read_glb` shows how simple the binary format is: a 12-byte header (`glTF`, version, total length), then a chunk holding the JSON, then a chunk of binary data. Reading the JSON alone is enough for checks like these, which makes a good automated test for an asset pipeline.

### 12.4 FBX for Unity and Unreal

FBX export has more settings and more ways to go wrong. The ones that matter:

| Setting | Python | Why |
| --- | --- | --- |
| Apply Scalings: FBX All | `apply_scale_options="FBX_SCALE_ALL"` | Gives a unit scale of 1 so Unity does not show a scale of 100 |
| Forward −Z, Up Y | `axis_forward`, `axis_up` | Defaults; match most engines |
| Armature: Only Deform Bones | `use_armature_deform_only=True` | Leaves control bones out |
| Add Leaf Bones | `add_leaf_bones=False` | Stops an extra `_end` bone being added to every chain |
| Bake Animation, All Actions | `bake_anim`, `bake_anim_use_all_actions` | One take per action |
| Path Mode Copy, Embed Textures | `path_mode="COPY"`, `embed_textures=True` | Puts the textures inside the FBX |

Unity converts FBX's axes on import, and its **Bake Axis Conversion** import option can remove the −90 degree X rotation that Blender exports sometimes show on the root object. For Unreal, export at unit scale 1 and import with the default settings; Unreal converts metres to its centimetres.

### 12.5 In the engine

**three.js.** Load the `.glb`, add it to the scene and play a clip by name. This snippet is for three.js r160 or later and was not run in the book's test environment; the *Browser 3D Games with three.js* book covers loading and animation in depth.

```javascript
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const loader = new GLTFLoader();
const clock = new THREE.Clock();
let mixer;

loader.load("walker.glb", (gltf) => {
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  const walk = THREE.AnimationClip.findByName(gltf.animations, "Walk");
  mixer.clipAction(walk).play();
});

function animate() {
  requestAnimationFrame(animate);
  if (mixer) mixer.update(clock.getDelta());
  renderer.render(scene, camera);
}
animate();
```

**Godot 4.** Copy `walker.glb` into the project folder. Godot imports it as a scene with a `Skeleton3D`, a `MeshInstance3D` and an `AnimationPlayer` holding Walk and Idle. In the import dock set the Walk and Idle animations to loop. Then play one from GDScript (not run here):

```gdscript
@onready var anim: AnimationPlayer = $Walker/AnimationPlayer

func _ready() -> void:
    anim.play("Walk")
```

**Unity.** Drop `walker.fbx` into the Assets folder. In the Rig tab choose **Generic** (the Walker is not a humanoid), and in the Animation tab tick **Loop Time** on each clip. Add an Animator Controller with Walk and Idle states. The *Unity and C#* book covers Animator Controllers and blend trees.

### 12.6 An export checklist

Before you send an asset to the engine:

1. Scale applied; one Blender unit is one metre; the origin is where the engine expects it.
2. Triangle count inside budget; no n-gons on curved surfaces; no loose geometry.
3. One mesh per skinned character; one material where possible.
4. UVs with margins; textures saved, in powers of two, with the right colour spaces.
5. Deforming bones only, named consistently; no more than four influences per vertex.
6. Every action has a clear name, a manual frame range and Fake User; loops close.
7. Export, then check the file: re-import into Blender, or read it with a script like `read_glb`, or open it in the engine.

### Exercises

1. **Custom properties.** Add custom properties `hit_points` (120) and `faction` ("scrap") to the Walker object, export with Custom Properties on, and print them from the `.glb`'s JSON. Where in the file do they appear?
2. **Smaller files.** Export the Walker with `export_image_format="WEBP"` and compare file sizes with the PNG export. In which engines and browsers would you choose WebP, and when would you avoid it?
3. **A pre-commit check.** Turn `read_glb` into a function `check(path, max_tris, expected_animations)` that returns a list of problems: too many triangles, missing or extra animations, and any exported node whose name contains `_ik` or `pole`. Run it on the Walker with the right rules and with stricter ones.

## Chapter 13: Python in Blender: bpy fundamentals

Every chapter so far has shown the Python behind the clicks. This chapter steps back and explains the API properly: what the `bpy` module contains, how data, context and operators differ, how Blender describes its own properties, and the habits that make scripts fast and reliable. Chapters 14 to 16 build on it.

### 13.1 Where Python runs

| Place | How | Good for |
| --- | --- | --- |
| Python Console | Scripting workspace | Exploring the API interactively; Tab completes names |
| Text Editor | Alt+P runs the open text | Writing and running scripts inside a file |
| Command line | `blender -b file.blend -P script.py` | Batch jobs, pipelines, servers |
| Add-ons and extensions | Installed packages with `register()` | Tools other people use, chapter 15 |
| The `bpy` module | `pip install bpy`, then `import bpy` | Tests, services and pipelines without the Blender program |

Blender ships its own Python, 3.13 in Blender 5.3, with NumPy included. Install other packages for an extension as wheels bundled with it (chapter 15) rather than into Blender's folder by hand.

Two interface helpers save hours. With **Python Tooltips** on (chapter 1), hovering over any setting shows its Python path, such as `bpy.data.objects["Walker"].location`. And right-clicking a setting offers **Copy Data Path** and **Copy Full Data Path**.

### 13.2 The five doors

| Module | Holds | Example |
| --- | --- | --- |
| `bpy.data` | Every data-block in the file | `bpy.data.objects["Walker"]` |
| `bpy.context` | What the user is working on now | `bpy.context.active_object`, `bpy.context.selected_objects`, `bpy.context.mode` |
| `bpy.ops` | Operators: the commands behind buttons and menus | `bpy.ops.object.shade_smooth()` |
| `bpy.types` | The classes of everything, for subclassing and adding properties | `bpy.types.Operator`, `bpy.types.Object` |
| `bpy.props` | Property definitions for your own settings | `bpy.props.FloatProperty(name="Size")` |

Alongside them: `bpy.app` (version, handlers, background flag), `bpy.utils` (registration, paths), `bpy.path` (Blender-style relative paths such as `//textures`), and the companion modules `mathutils` (vectors, matrices, quaternions), `bmesh` (mesh editing) and `gpu` (drawing in the viewport).

### 13.3 Data versus operators

You can do most things two ways: change data directly, or call an operator. They are not equivalent:

| | Data API | Operators |
| --- | --- | --- |
| Example | `ob.location.z = 1.0` | `bpy.ops.transform.translate(value=(0, 0, 1))` |
| Acts on | Exactly the object you name | The current selection and context |
| Speed | Fast | Slow: each call may update the scene, undo stack and interface |
| Needs context | No | Yes; fails if `poll()` is false |
| Use when | Almost always in scripts | No data equivalent exists, such as UV unwrapping, baking, exporting, Edit Mode tools |

Every operator has a class method `poll()` that reports whether it can run in the current context; this is what greys out menu items. `poll()` is a quick check, not a guarantee. The script below shows that `object.join` polls True with nothing selected, because it only checks for an active mesh, and then the operator itself prints a warning and returns `{'CANCELLED'}` when called. Always check what an operator returns.

When an operator needs a particular context, for example an area of a certain type, override it with `bpy.context.temp_override`:

```python
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        with bpy.context.temp_override(area=area):
            bpy.ops.view3d.view_selected()
        break
```

### 13.4 RNA: Blender describes itself

Blender's data system is called **RNA**. Every class and property carries a description of itself in `bl_rna`: its type, subtype, unit, range, default and tooltip. That is how the interface draws a slider with the right range and unit for any property, and how you can explore the API from Python itself.

### 13.5 A tour in code

```python
# file: bpy_tour.py
"""Chapter 13: the five doors into Blender's Python API."""
import time
import numpy as np
import bpy

# 1. bpy.data: every data-block in the file, by type, by name.
bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
print("Collections in bpy.data with content:",
      {k: len(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials",
       "images", "actions", "armatures") if len(getattr(bpy.data, k))})

# 2. bpy.context: what the user (or script) is working on right now.
walker = bpy.data.objects["Walker"]
bpy.context.view_layer.objects.active = walker
print("Active object:", bpy.context.active_object.name, "| mode:", bpy.context.mode)

# 3. bpy.types and RNA: every property describes itself.
prop = bpy.types.Object.bl_rna.properties["location"]
print(f"Object.location: type={prop.type}, subtype={prop.subtype}, "
      f"length={prop.array_length}, unit={prop.unit}")
print("Description:", prop.description)

# 4. bpy.ops: operators act like the UI, check poll(), and need context.
print("Can enter Edit Mode now?", bpy.ops.object.mode_set.poll())
bpy.ops.object.select_all(action="DESELECT")
print("Can join with nothing selected?", bpy.ops.object.join.poll())
print("join() returns:", bpy.ops.object.join())     # poll passed, but it cancels

# 5. Speed: the data API is far faster than calling operators in a loop.
def with_ops(n):
    for i in range(n):
        bpy.ops.mesh.primitive_cube_add(size=0.1, location=(i * 0.2, 5, 0))

def with_data(n):
    mesh = bpy.data.meshes.new("SmallCube")
    v = [(x, y, z) for x in (-.05, .05) for y in (-.05, .05) for z in (-.05, .05)]
    mesh.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                             (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    coll = bpy.context.scene.collection
    for i in range(n):
        ob = bpy.data.objects.new(f"C{i}", mesh)   # all share one mesh
        ob.location = (i * 0.2, 6, 0)
        coll.objects.link(ob)

for fn in (with_ops, with_data):
    t = time.perf_counter(); fn(300); dt = time.perf_counter() - t
    print(f"{fn.__name__:9s}: 300 cubes in {dt * 1000:7.1f} ms")

# 6. Bulk data with foreach_get + NumPy: no Python loop over vertices.
me = walker.data
co = np.empty(len(me.vertices) * 3, dtype=np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
print("Walker bounds min", co.min(axis=0).round(3), "max", co.max(axis=0).round(3))

# 7. Your own typed properties on Blender types, saved in the .blend.
bpy.types.Object.asset_role = bpy.props.EnumProperty(
    name="Asset role",
    items=[("NONE", "None", ""), ("HERO", "Hero", "Player-facing asset"),
           ("PROP", "Prop", "Background prop")],
    default="NONE")
walker.asset_role = "HERO"
print("Walker asset_role:", walker.asset_role,
      "| other objects:", bpy.data.objects["WalkerRig"].asset_role)
```

Output:

```text
Collections in bpy.data with content: {'objects': 2, 'meshes': 1, 'materials': 2, 'images': 4, 'actions': 2, 'armatures': 1}
Active object: Walker | mode: OBJECT
Object.location: type=FLOAT, subtype=TRANSLATION, length=3, unit=LENGTH
Description: Location of the object
Can enter Edit Mode now? True
Can join with nothing selected? True
Warning: Active object is not a selected mesh
join() returns: {'CANCELLED'}
with_ops : 300 cubes in  1784.6 ms
with_data: 300 cubes in     3.4 ms
Walker bounds min [-0.52  -0.375  0.   ] max [0.52 0.32 1.71]
Walker asset_role: HERO | other objects: NONE
```

Take three lessons from those numbers. First, `bpy.data` is the honest inventory: two objects, one mesh, two materials, four images, two actions, one armature. Second, the data API made 300 objects in a few milliseconds, while calling the cube operator 300 times took over two seconds, several hundred times slower, because each operator call updates the scene and selection as if a user had clicked. Third, `foreach_get` reads every vertex coordinate into a NumPy array in one call, which is the right way to process large meshes and images.

The last part registers a typed property on every object with `bpy.props`. It appears in the Python API at once, is saved in the `.blend` file, and could be drawn in a panel with `layout.prop(ob, "asset_role")`. Properties defined this way are the basis of add-on settings in chapter 15.

### 13.6 Habits for reliable scripts

1. **Look up by name, keep names stable.** `bpy.data.objects["Walker"]` survives a reorder; an index does not.
2. **Never keep references across undo, file loads or mode switches.** Blender may reallocate data. Store names and look the data up again.
3. **Edit Mode is separate.** Mesh data is copied into Edit Mode and written back on leaving it. A script reading `mesh.vertices` while the object is in Edit Mode sees stale data. Switch to Object Mode first, or use `bmesh.from_edit_mesh`.
4. **Evaluated versus original.** `ob.data` is what you modeled; `ob.evaluated_get(depsgraph)` is what you see after modifiers, constraints and animation (chapter 4).
5. **Update when you need fresh matrices.** After changing transforms, call `bpy.context.view_layer.update()` before reading `matrix_world`.
6. **Units and colour.** Lengths are metres, angles radians (`math.radians`), colours linear floats from 0 to 1, usually with alpha.
7. **Background mode is different.** With `blender -b` there is no window, so operators that need a viewport fail, and an operator reporting an error raises `RuntimeError` instead of showing a pop-up. Chapter 15's tests rely on that.

### 13.7 Handlers and timers

**Handlers** are functions Blender calls on events: `bpy.app.handlers.frame_change_post` after each frame change, `load_post` after a file loads, `save_pre` before saving, `depsgraph_update_post` after the scene changes. **Timers** (`bpy.app.timers.register`) call a function after a delay and repeatedly, without blocking the interface. Use them sparingly: a slow handler slows every frame.

```python
import bpy

@bpy.app.handlers.persistent            # survive loading another file
def report_frame(scene, depsgraph):
    print("frame", scene.frame_current)

bpy.app.handlers.frame_change_post.append(report_frame)
```

### Exercises

1. **Explore RNA.** Write a function `describe(struct)` that prints every property of a Blender type with its type, subtype and description, skipping read-only ones. Run it on `bpy.types.BevelModifier` and use the output to set a bevel's width, segments and limit method without looking at the interface.
2. **Operator or data?** Rewrite this operator-based snippet using only the data API, and time both versions over 200 iterations: `bpy.ops.object.select_all(action="DESELECT")`, then select an object and call `bpy.ops.object.location_clear()`.
3. **A save guard.** Write a `save_pre` handler that refuses to let you forget applied scale: before each save it prints a warning for every mesh object whose scale is not (1, 1, 1). Test it from a script by saving a file.

## Chapter 14: Scripting geometry and batch jobs

Scripts pay off most when they make many things, or do the same thing to many files. This chapter builds a seeded generator of armour plates with `bmesh`, the kind of procedural kit-bashing tool that fills a game's world with variety, and exports each variant to its own `.glb`. It then covers the patterns for batch-processing folders of assets.

### 14.1 bmesh in depth

Chapter 3 used `bmesh` to build boxes. Here are the parts you need for real generators:

| Need | bmesh |
| --- | --- |
| Start empty, or from a mesh | `bm = bmesh.new()`, `bm.from_mesh(mesh)` |
| In Edit Mode | `bmesh.from_edit_mesh(mesh)`, then `bmesh.update_edit_mesh(mesh)` |
| Primitives | `bmesh.ops.create_grid`, `create_cube`, `create_cone`, `create_circle`, `create_uvsphere` |
| Edit operations | `extrude_face_region`, `inset_individual`, `inset_region`, `bevel`, `subdivide_edges`, `bridge_loops` |
| Transform | `bmesh.ops.translate`, `rotate`, `scale`, or set `v.co` directly |
| Clean up | `remove_doubles`, `recalc_face_normals`, `triangulate`, `dissolve_limit` |
| Connectivity | `v.link_edges`, `v.link_faces`, `e.link_faces`, `f.verts`, `e.is_manifold`, `v.is_boundary` |
| Finish | `bm.to_mesh(mesh)`, then `bm.free()` |

Operators in `bmesh.ops` return dictionaries of the geometry they made, such as `result["faces"]` or `result["geom"]`, a mixed list of vertices, edges and faces. Filter it by type with `isinstance(g, bmesh.types.BMFace)`. Read each operator's return keys in the API documentation, because they differ.

One pitfall cost this chapter's script a rewrite. `extrude_face_region` replaces the faces you give it unless you pass `use_keep_orig=True`. The first version extruded a grid downward and then insetted the original top faces, which no longer existed, so no panels appeared. Keeping the originals as the bottom and extruding the copies upward fixed it.

### 14.2 Seeds and determinism

A procedural generator must be **deterministic**: the same seed always gives the same result. Then a level can store just the seed and rebuild the asset, a bug report can name the seed that broke, and your version control does not fill with near-identical meshes. In Python, give each generator its own `random.Random(seed)` instead of using the global `random` functions, which any other code can disturb.

### 14.3 Running project: a scrap armour kit

The generator makes a slab from a grid, raises random panels with insets, adds hexagonal bolts on the rim, triangulates any n-gons and returns an object. The main block exports five plates to `kit/` and checks determinism.

```python
# file: scrap_kit.py
"""Chapter 14: a seeded procedural generator for armour plates, batch-exported to .glb."""
import os
import random
import bmesh
import bpy
from mathutils import Vector

def reset():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)

def make_plate(seed, width=1.0, height=0.6, thickness=0.04):
    """A bolted armour plate with random raised panels. Same seed, same plate."""
    rng = random.Random(seed)
    bm = bmesh.new()
    # Base slab: a grid extruded upward; keep_orig keeps the grid as the bottom.
    cols, rows = rng.randint(3, 5), rng.randint(2, 3)
    bmesh.ops.create_grid(bm, x_segments=cols, y_segments=rows, size=0.5)
    bmesh.ops.scale(bm, vec=(width, height, 1), verts=bm.verts)
    ext = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces), use_keep_orig=True)
    top = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMFace)]
    up = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, thickness), verts=up)
    # Raised panels: inset some top cells and lift them.
    for face in top:
        if rng.random() < 0.55:
            bmesh.ops.inset_individual(bm, faces=[face], thickness=rng.uniform(0.02, 0.05))
            bmesh.ops.translate(bm, vec=(0, 0, rng.uniform(0.01, 0.03)), verts=face.verts)
    # Bolts: tiny hexagonal cylinders near random points on the top rim.
    rim = [v.co.copy() for v in up
           if abs(abs(v.co.x) - width / 2) < 1e-6 or abs(abs(v.co.y) - height / 2) < 1e-6]
    for co in rng.sample(rim, k=min(6, len(rim))):
        bolt = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.015,
                                     radius2=0.015, depth=0.02)
        target = Vector((co.x * 0.9, co.y * 0.85, thickness + 0.01))
        bmesh.ops.translate(bm, vec=target, verts=bolt["verts"])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    mesh = bpy.data.meshes.new(f"Plate_{seed:03d}")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob

if __name__ == "__main__":
    reset()
    os.makedirs("kit", exist_ok=True)
    for seed in (1, 2, 3, 42, 99):
        plate = make_plate(seed)
        bpy.ops.object.select_all(action="DESELECT")
        plate.select_set(True)
        path = f"kit/{plate.name}.glb"
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                  use_selection=True, export_materials="NONE")
        tris = sum(len(p.vertices) - 2 for p in plate.data.polygons)
        print(f"{plate.name}: {len(plate.data.vertices):4d} verts, {tris:4d} tris, "
              f"{os.path.getsize(path) / 1024:5.1f} KB")

    # Determinism check: the same seed must give the same geometry.
    a, b = make_plate(42), make_plate(42)
    same = [v.co[:] for v in a.data.vertices] == [v.co[:] for v in b.data.vertices]
    print("Seed 42 twice gives identical plates:", same)
```

Output:

```text
Plate_001:  112 verts,  196 tris,  10.0 KB
Plate_002:  108 verts,  188 tris,   9.6 KB
Plate_003:  116 verts,  204 tris,  10.4 KB
Plate_042:  136 verts,  244 tris,  12.0 KB
Plate_099:  148 verts,  268 tris,  13.2 KB
Seed 42 twice gives identical plates: True
```

Each plate is a few hundred triangles and about 10 KB as a `.glb`. The grid size, the panels and the bolt positions all vary with the seed, and seed 42 built twice produced identical vertex lists, so the generator is deterministic.

The `if __name__ == "__main__":` guard means another script can load `make_plate` without running the export, which exercise 3 uses. Blender runs a script from the Text Editor or with `-P` with `__name__` set to `"__main__"`, so the guard does not get in the way.

### 14.4 Batch processing patterns

Three patterns cover most pipeline jobs:

1. **One Blender process per file.** A small shell or Python loop runs `blender -b file.blend -P job.py` for each file. Each run starts clean, a crash in one file does not stop the others, and the jobs parallelise across CPU cores. This is the most robust choice.
2. **One process, many files.** A script opens each file in turn with `bpy.ops.wm.open_mainfile` and processes it. Faster to start, but state can leak between files and one crash ends the run. Chapter 16's batch exporter uses this, with error handling per file.
3. **Libraries without opening files.** `bpy.data.libraries.load` reads data-blocks such as objects, materials or node groups out of another `.blend` file into the current one, without opening it. Use it to build a scene from a library of assets.

```python
with bpy.data.libraries.load("kit_library.blend", link=False) as (src, dst):
    dst.objects = [name for name in src.objects if name.startswith("Plate_")]
for ob in dst.objects:
    bpy.context.scene.collection.objects.link(ob)
```

`link=False` appends copies; `link=True` links them, so the library file stays the single source of truth and updates flow through.

### 14.5 Making it fast

| Slow | Fast |
| --- | --- |
| Operators in a loop | Data API and `bmesh.ops` |
| `for v in mesh.vertices: v.co = ...` on large meshes | `foreach_get` and `foreach_set` with NumPy arrays |
| Building a mesh face by face | `mesh.from_pydata(verts, edges, faces)` once |
| Linking thousands of single-user meshes | Sharing one mesh between objects, or Geometry Nodes instances |
| Updating the view layer after every change | One `view_layer.update()` at the end |

### Exercises

1. **More variety.** Add an optional `damage` parameter from 0 to 1 to `make_plate` that randomly removes some bolts and pushes some top vertices down by up to 1 cm. Keep it deterministic.
2. **A wall of plates.** Write a script that places 30 plates from seeds 1 to 30 on a 6 by 5 grid, each a linked duplicate where seeds repeat, and reports how many unique meshes the scene holds.
3. **A kit manifest.** Generate eight plates with seeds 100 to 107 and write `kit_manifest.json` listing each plate's name, seed, triangle count and width and height in metres. Load `make_plate` from `scrap_kit.py` with `runpy` instead of copying it.

## Chapter 15: Writing add-ons and extensions

An **add-on** turns a script into a tool: a button in a panel, a menu entry, a setting saved with the file, preferences that persist. Since Blender 4.2, add-ons are distributed as **extensions**: zip packages described by a `blender_manifest.toml` file, installed from disk or from online repositories such as extensions.blender.org. This chapter builds an extension that checks the Walker against a triangle budget and exports it with one click, then tests it without a window.

### 15.1 The building blocks

| Class | Base | What it is |
| --- | --- | --- |
| Operator | `bpy.types.Operator` | A command: `execute()` does the work, `poll()` says when it can run, `invoke()` can open a dialog first |
| Panel | `bpy.types.Panel` | A box of buttons and settings in an editor's region |
| Menu | `bpy.types.Menu` | A menu, or entries appended to an existing one |
| PropertyGroup | `bpy.types.PropertyGroup` | A bundle of settings, attached to scenes, objects or other types |
| AddonPreferences | `bpy.types.AddonPreferences` | Settings shown in Preferences, saved with the user's preferences |

Every class is registered with `bpy.utils.register_class` in the package's `register()` function and removed in `unregister()`. Blender calls those two functions when the user enables and disables the add-on.

Naming rules matter, and Blender enforces them:

1. An operator's `bl_idname` is `category.name` in lower case, such as `walker.export_game_asset`. It becomes `bpy.ops.walker.export_game_asset`.
2. Class names follow `CATEGORY_OT_name` for operators, `CATEGORY_PT_name` for panels and `CATEGORY_MT_name` for menus.
3. Properties are declared as **annotations**, `name: StringProperty(...)`, not assignments.

### 15.2 Extensions and the manifest

An extension is a folder (or zip) with an `__init__.py` and a manifest:

```toml
# file: walker_tools/blender_manifest.toml
schema_version = "1.0.0"

id = "walker_tools"
version = "1.0.0"
name = "Walker Game Asset Tools"
tagline = "Check game assets against a budget and export them as glTF"
maintainer = "Your Name <you@example.com>"
type = "add-on"
tags = ["Import-Export", "Game Engine"]

blender_version_min = "4.2.0"
license = ["SPDX:GPL-3.0-or-later"]

[permissions]
files = "Write exported glTF files to the chosen folder"
```

The required fields are `schema_version`, `id`, `version`, `name`, `tagline`, `maintainer`, `type`, `blender_version_min` (at least 4.2.0) and `license`. Optional fields include `website`, `tags`, `blender_version_max`, `platforms`, `wheels` (bundled Python packages) and `permissions`. Permissions declare what the extension needs, chosen from `files`, `network`, `clipboard`, `camera` and `microphone`, each with a one-sentence reason that users see before installing.

The validator is strict, which is good. The first version of this manifest had a 71-character tagline, and validation failed with *"key tagline invalid: a value no longer than 64 characters expected, found 71"*. Taglines must also not end with punctuation.

Extensions differ from legacy add-ons in three ways that affect code:

1. **No `bl_info` dictionary.** The manifest replaces it.
2. **Use relative imports** between your own modules (`from . import utils`), because the package is installed under a generated name such as `bl_ext.user_default.walker_tools`.
3. **Use `__package__`** wherever Blender needs the add-on's name, such as `AddonPreferences.bl_idname` and `context.preferences.addons[__package__]`.

### 15.3 Running project: Walker Game Asset Tools

The extension has four classes. `WalkerExportSettings` stores a folder and a triangle budget on each scene. `check_object` returns a list of problems with a mesh: unapplied scale, no UVs, too many triangles, no material. The operator reports every problem and refuses to export if there are any; otherwise it selects each mesh's armature too and exports a `.glb`. The panel lives in the 3D Viewport's sidebar on a **Walker** tab and shows each selected mesh's status live, with a tick or a warning icon.

```python
# file: walker_tools/__init__.py
"""Walker Game Asset Tools: validate selected meshes, then export them as .glb."""
import os
import bpy
from bpy.props import IntProperty, PointerProperty, StringProperty
from bpy.types import AddonPreferences, Operator, Panel, PropertyGroup


class WalkerToolsPreferences(AddonPreferences):
    bl_idname = __package__                       # extensions: always __package__

    default_dir: StringProperty(name="Default export folder", subtype="DIR_PATH",
                                default="//export")

    def draw(self, context):
        self.layout.prop(self, "default_dir")


class WalkerExportSettings(PropertyGroup):
    """Per-scene settings, saved inside the .blend file."""
    export_dir: StringProperty(name="Folder", subtype="DIR_PATH", default="")
    triangle_budget: IntProperty(name="Triangle budget", default=5000, min=100)


def check_object(ob, budget):
    """Return a list of human-readable problems with one mesh object."""
    problems = []
    if any(abs(s - 1.0) > 1e-4 for s in ob.scale):
        problems.append("scale not applied")
    if not ob.data.uv_layers:
        problems.append("no UV map")
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if tris > budget:
        problems.append(f"{tris} triangles (budget {budget})")
    if not ob.data.materials:
        problems.append("no material")
    return problems


class WALKER_OT_export_game_asset(Operator):
    """Validate the selected meshes and export them, with their rigs, to .glb"""
    bl_idname = "walker.export_game_asset"
    bl_label = "Export Game Asset"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        return any(ob.type == "MESH" for ob in context.selected_objects)

    def execute(self, context):
        settings = context.scene.walker_export
        prefs = context.preferences.addons[__package__].preferences
        folder = bpy.path.abspath(settings.export_dir or prefs.default_dir)
        meshes = [ob for ob in context.selected_objects if ob.type == "MESH"]

        failed = False
        for ob in meshes:
            for problem in check_object(ob, settings.triangle_budget):
                self.report({"ERROR"}, f"{ob.name}: {problem}")
                failed = True
        if failed:
            return {"CANCELLED"}

        for ob in meshes:                           # take each mesh's rig along
            if ob.parent and ob.parent.type == "ARMATURE":
                ob.parent.select_set(True)
        os.makedirs(folder, exist_ok=True)
        name = bpy.path.clean_name(meshes[0].name)
        path = os.path.join(folder, f"{name}.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                  use_selection=True, export_apply=True,
                                  export_animation_mode="ACTIONS")
        self.report({"INFO"}, f"Exported {len(meshes)} mesh(es) to {path}")
        return {"FINISHED"}


class WALKER_PT_export_panel(Panel):
    bl_label = "Game Asset Export"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"                           # the N sidebar
    bl_category = "Walker"                          # its tab name

    def draw(self, context):
        layout = self.layout
        settings = context.scene.walker_export
        layout.prop(settings, "export_dir")
        layout.prop(settings, "triangle_budget")
        for ob in context.selected_objects:
            if ob.type == "MESH":
                problems = check_object(ob, settings.triangle_budget)
                icon = "ERROR" if problems else "CHECKMARK"
                layout.label(text=f"{ob.name}: {', '.join(problems) or 'ready'}", icon=icon)
        layout.operator(WALKER_OT_export_game_asset.bl_idname, icon="EXPORT")


classes = (WalkerToolsPreferences, WalkerExportSettings,
           WALKER_OT_export_game_asset, WALKER_PT_export_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.walker_export = PointerProperty(type=WalkerExportSettings)


def unregister():
    del bpy.types.Scene.walker_export
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

Design choices worth copying:

1. **Validation is a plain function**, `check_object`, used by both the panel and the operator. It can be tested without Blender's interface, and the panel and the export can never disagree.
2. **The operator reports through `self.report`**, which shows messages in the status bar and the Info editor, and returns `{"CANCELLED"}` on failure so no undo step is recorded.
3. **Paths go through `bpy.path.abspath`**, so `//export` means "next to the .blend file", the Blender convention for relative paths.
4. **`poll()` keeps the button greyed out** until a mesh is selected.

### 15.4 Building, installing and testing

To build the zip, run Blender's extension command in the extension's folder:

```text
blender --command extension validate
blender --command extension build
```

The `blender` program was not available in the test environment, but the same build tool ships inside it as `bl_pkg/cli/blender_ext.py`, and running that with the `bpy` module's Python gave *"Success parsing TOML"* for `validate` and produced `walker_tools-1.0.0.zip` for `build`. Install the zip with **Edit > Preferences > Get Extensions > Install from Disk**, or drag it onto the Blender window.

For development, skip the zip. Copy or symlink the folder into a local repository's directory and enable it, or point Blender at a repository folder in **Preferences > Get Extensions > Repositories**. The test script below does exactly that, then exercises the operator headless:

```python
# file: test_walker_tools.py
"""Chapter 15: install the extension into a local repository, enable it, test it headless."""
import os
import shutil
import addon_utils
import bpy

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "walker_tools")

# 1. Copy the extension into the user "local" repository and enable it.
repo = bpy.utils.user_resource("EXTENSIONS", path="user_default", create=True)
shutil.copytree(SOURCE, os.path.join(repo, "walker_tools"), dirs_exist_ok=True)
bpy.ops.extensions.repo_refresh_all()
module = "bl_ext.user_default.walker_tools"
addon_utils.enable(module, default_set=True)
print("Enabled:", module, "| operator registered:", hasattr(bpy.ops.walker, "export_game_asset"))

# 2. Open the Walker and select only the mesh.
bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
walker = bpy.data.objects["Walker"]
bpy.ops.object.select_all(action="DESELECT")
walker.select_set(True)
bpy.context.view_layer.objects.active = walker
settings = bpy.context.scene.walker_export
settings.export_dir = os.path.abspath("addon_export")

# 3. A budget the Walker breaks: the operator must refuse.
# Headless, an ERROR report raises RuntimeError instead of showing a pop-up.
settings.triangle_budget = 1000
try:
    bpy.ops.walker.export_game_asset()
except RuntimeError as err:
    print("Budget 1000 -> refused:", str(err).strip())

# 4. A realistic budget: it exports the mesh and its rig.
settings.triangle_budget = 2500
result = bpy.ops.walker.export_game_asset()
print("Budget 2500 ->", result, "| files:", os.listdir("addon_export"))

addon_utils.disable(module)
print("Disabled; operator still registered:", hasattr(bpy.types, "WALKER_OT_export_game_asset"))
```

Output:

```text
Warning: extensions.blender.org: [Errno 2] No such file or directory: '~/.config/blender/5.3/extensions/blender_org'
Enabled: bl_ext.user_default.walker_tools | operator registered: True
Error: Walker: 1920 triangles (budget 1000)
Budget 1000 -> refused: Error: Walker: 1920 triangles (budget 1000)
Info: Exported 1 mesh(es) to addon_export/Walker.glb
Budget 2500 -> {'FINISHED'} | files: ['Walker.glb']
Disabled; operator still registered: False
```

The test shows the operator refusing a 1,000-triangle budget, which in background mode arrives as a `RuntimeError` carrying the error report, then exporting `Walker.glb` with a 2,500 budget, and finally that disabling the extension unregisters its classes. The first line is Blender noting that the online extensions repository was unreachable, which is expected on a machine without it.

Tests like this belong in your repository next to the extension and can run in continuous integration with the `bpy` module, as chapter 16 sets up.

### 15.5 Good practice for add-ons

1. **Undo-friendly.** Add `"UNDO"` to `bl_options` for operators that change data, so one Ctrl+Z reverts them. Our export operator does not change the scene, so it leaves undo out.
2. **No work at import time.** Do nothing heavy when the module is imported or registered; Blender may load many add-ons at startup.
3. **Clean unregister.** Remove every class, property, handler, timer and menu entry you added, in reverse order.
4. **Respect the user's file.** Do not change selection, modes or settings without restoring them, unless that is the point of the tool.
5. **Declare permissions honestly**, and bundle dependencies as wheels listed in the manifest instead of installing packages at run time.
6. **Version with the manifest.** Follow semantic versioning so users and repositories know what changed.

### Exercises

1. **A menu entry.** Add the operator to the **File > Export** menu as "Walker Game Asset (.glb)" by appending a draw function to `bpy.types.TOPBAR_MT_file_export` in `register()` and removing it in `unregister()`.
2. **A dialog.** Give the operator an `invoke()` that opens a confirmation dialog listing the files it will write, using `context.window_manager.invoke_props_dialog(self)` and a `draw()` method.
3. **Unit-test the check.** Write tests for `check_object` that build small meshes in code: one with scale 2, one with no UVs, one with no material and one that passes. Run them through the `bpy` module and make each test assert the exact problem list.

## Chapter 16: Geometry Nodes and headless pipelines

The last chapter brings together two ways of working at scale. **Geometry Nodes** build and modify geometry with a node graph, procedurally and non-destructively, like a modifier you design yourself. **Headless pipelines** run Blender with no window from the command line or the `bpy` module, so asset processing can be automated, tested and run on servers. Both are driven from Python.

### 16.1 Geometry Nodes in one page

A Geometry Nodes tree lives in a **Geometry Nodes modifier**. Geometry flows in from the left through the **Group Input**, passes through nodes, and leaves through the **Group Output** on the right. The **Geometry Nodes** workspace gives you the node editor beside the viewport and a spreadsheet of the evaluated data.

The node families you will use first:

| Family | Examples | Use |
| --- | --- | --- |
| Mesh primitives | Grid, Cube, Cylinder, Ico Sphere | Make geometry from nothing |
| Points and distribution | Distribute Points on Faces, Points | Scatter positions over surfaces |
| Instances | Instance on Points, Realize Instances | Put copies of geometry at points |
| Fields | Position, Normal, Index, Random Value | Per-element values that drive other nodes |
| Utilities | Math, Compare, Switch, Map Range | Logic and arithmetic on fields |
| Geometry | Join Geometry, Transform Geometry, Merge by Distance | Combine and clean up |

**Fields** are the key idea. A field is a value evaluated separately for each element, such as each face's normal. Plugging the Z component of the normal into a Compare node and its result into a node's **Selection** input means "only where the surface faces up", with no loop in sight.

**Instances** are cheap: a thousand rivets instanced from one mesh cost almost nothing until you **Realize** them into real geometry. Engines can receive instances too, because the glTF exporter can write instanced meshes, but most game workflows realise them and apply the modifier before export so the engine receives one ordinary mesh.

Inputs you add to the Group Input appear as fields on the modifier, so one node group becomes a reusable tool with sliders. Since Blender 4.0 node groups can also be used as **Node Tools** from the 3D Viewport's menus in Edit Mode, without a modifier at all.

### 16.2 Running project: rivets by node

The script builds a node group that scatters small spheres over the upward-facing faces of a plate, exposes the density as a modifier input, and evaluates the result at three densities:

```python
# file: rivets_geonodes.py
"""Chapter 16: build a Geometry Nodes group in Python that scatters rivets on a mesh."""
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
bpy.ops.mesh.primitive_cube_add(size=1)
plate = bpy.context.active_object
plate.name = "ArmourPlate"
plate.scale = (1.0, 0.6, 0.05)
bpy.ops.object.transform_apply(scale=True)

# 1. A node group with a Geometry input/output and an exposed Density input.
group = bpy.data.node_groups.new("Rivets", "GeometryNodeTree")
group.is_modifier = True
iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
density = iface.new_socket("Density", in_out="INPUT", socket_type="NodeSocketFloat")
density.default_value, density.min_value = 40.0, 0.0
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# 2. Nodes: keep the plate, scatter points on its top, put a tiny sphere on each.
N = group.nodes
g_in, g_out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
normal = N.new("GeometryNodeInputNormal")
up = N.new("ShaderNodeSeparateXYZ")
facing_up = N.new("FunctionNodeCompare")
facing_up.data_type, facing_up.operation = "FLOAT", "GREATER_THAN"
facing_up.inputs["B"].default_value = 0.9
scatter = N.new("GeometryNodeDistributePointsOnFaces")
scatter.inputs["Seed"].default_value = 7
rivet = N.new("GeometryNodeMeshIcoSphere")
rivet.inputs["Radius"].default_value = 0.012
rivet.inputs["Subdivisions"].default_value = 1
instance = N.new("GeometryNodeInstanceOnPoints")
realize = N.new("GeometryNodeRealizeInstances")
join = N.new("GeometryNodeJoinGeometry")

L = group.links
L.new(g_in.outputs["Geometry"], scatter.inputs["Mesh"])
L.new(g_in.outputs["Density"], scatter.inputs["Density"])
L.new(normal.outputs["Normal"], up.inputs["Vector"])
L.new(up.outputs["Z"], facing_up.inputs["A"])
L.new(facing_up.outputs["Result"], scatter.inputs["Selection"])   # top face only
L.new(scatter.outputs["Points"], instance.inputs["Points"])
L.new(rivet.outputs["Mesh"], instance.inputs["Instance"])
L.new(instance.outputs["Instances"], realize.inputs["Geometry"])
L.new(g_in.outputs["Geometry"], join.inputs["Geometry"])
L.new(realize.outputs["Geometry"], join.inputs["Geometry"])        # multi-input
L.new(join.outputs["Geometry"], g_out.inputs["Geometry"])
for i, node in enumerate(N):
    node.location = (i * 200, 0)

# 3. Use it as a modifier; set the exposed input by its socket identifier.
mod = plate.modifiers.new("Rivets", "NODES")
mod.node_group = group

def evaluated_counts():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = plate.evaluated_get(deps)
    me = ev.to_mesh()
    counts = len(me.vertices), len(me.polygons)
    ev.to_mesh_clear()
    return counts

# Blender 5.3: inputs live on mod.properties.inputs, one struct per socket.
# (Older code wrote mod["Socket_1"] = value; that now raises TypeError.)
density_input = getattr(mod.properties.inputs, density.identifier)
for value in (0.0, 40.0, 120.0):
    density_input.value = value
    plate.update_tag()                  # tell the depsgraph the input changed
    v, f = evaluated_counts()
    print(f"Density {value:5.1f}: {v:5d} vertices, {f:5d} faces "
          f"(plate alone is 8 / 6) [input id {density.identifier!r}]")
```

Output:

```text
Density   0.0:     8 vertices,     6 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density  40.0:   296 vertices,   486 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density 120.0:   872 vertices,  1446 faces (plate alone is 8 / 6) [input id 'Socket_1']
```

With density 0 the plate is unchanged: 8 vertices and 6 faces. At 40 per square metre the top face of 0.6 m² got 24 rivets of 12 vertices each, and at 120 it got 72. The number of points follows the density times the selected area, and the fixed seed means the same rivets appear every time.

Two API details:

1. **Interface sockets** are created with `group.interface.new_socket(name, in_out, socket_type)`. Each gets an `identifier` such as `Socket_1`, which stays the same if the user renames the socket, so scripts should use it.
2. **Setting a modifier input changed in Blender 5.3.** Earlier versions stored inputs as custom properties, so tutorials write `modifier["Socket_1"] = 40.0`. On 5.3 that raises *"TypeError: bpy_struct[key] = val: id properties not supported for this type"*. The inputs now live on `modifier.properties.inputs`, with one structure per socket whose `value` you set, as the script does.

### 16.3 Headless Blender

Running Blender without a window has two forms.

**The `blender` program in background mode.** `blender --background` (or `-b`) loads no interface. Arguments are processed in order:

```text
blender -b --factory-startup walker_anim.blend --python batch_export.py -- --output glb_out walker_uv.blend
```

1. `-b` runs in the background.
2. `--factory-startup` ignores the user's startup file and add-ons, so results do not depend on whose machine it runs on.
3. A `.blend` path opens that file.
4. `--python` (or `-P`) runs a script; `--python-expr` runs a line of code.
5. Everything after `--` is ignored by Blender and left in `sys.argv` for your script.
6. `-f 1` renders frame 1 and `-a` renders the animation, using the file's output settings.

**The `bpy` module.** `pip install bpy` in a Python 3.13 environment gives you Blender inside an ordinary Python program, with the same API. It suits tests, web services and notebooks. Its limits: one Blender version per Python version, no GPU drawing (so no EEVEE and no viewport screenshots), and in the PyPI build no Draco or meshoptimizer compression, as chapter 12 found.

### 16.4 A command-line batch exporter

The script parses its own arguments after `--` with `argparse`, exports each `.blend` file to a `.glb`, carries on past failures, and exits with a non-zero status if anything failed, which is what build servers check:

```python
# file: batch_export.py
"""Chapter 16: a command-line batch exporter.

Run with the full Blender program, for example:
    blender --background --factory-startup --python batch_export.py -- \
        --output glb_out walker_anim.blend walker_uv.blend
"""
import argparse
import os
import sys
import bpy

def parse_args():
    # Blender ignores everything after "--"; that part is ours.
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="batch_export.py")
    parser.add_argument("--output", required=True, help="folder for .glb files")
    parser.add_argument("blend_files", nargs="+", help=".blend files to export")
    return parser.parse_args(argv)

def export_one(blend_path, out_dir):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    keep = [ob for ob in bpy.data.objects if ob.type in {"MESH", "ARMATURE"}
            and not ob.name.endswith("_LOD1")]
    bpy.ops.object.select_all(action="DESELECT")
    for ob in keep:
        ob.select_set(True)
    name = os.path.splitext(os.path.basename(blend_path))[0]
    path = os.path.join(out_dir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    return path, len(keep)

def main():
    args = parse_args()
    os.makedirs(args.output, exist_ok=True)
    failures = 0
    for blend in args.blend_files:
        try:
            path, n = export_one(os.path.abspath(blend), args.output)
            print(f"OK    {blend} -> {path} ({n} objects, {os.path.getsize(path) // 1024} KB)")
        except Exception as exc:                    # keep going; report at the end
            failures += 1
            print(f"FAIL  {blend}: {exc}")
    print(f"{len(args.blend_files) - failures} exported, {failures} failed")
    sys.exit(1 if failures else 0)                  # CI sees a non-zero exit code

if __name__ == "__main__":
    main()
```

Run through the `bpy` module with the arguments `--output glb_out walker_anim.blend walker_uv.blend missing.blend`, it printed:

Output:

```text
OK    walker_anim.blend -> glb_out/walker_anim.glb (2 objects, 645 KB)
OK    walker_uv.blend -> glb_out/walker_uv.glb (1 objects, 130 KB)
Error: Cannot read file "missing.blend": No such file or directory
FAIL  missing.blend: Error: Cannot read file "missing.blend": No such file or directory
2 exported, 1 failed
```

The missing file failed cleanly, the other two exported, and the script exited with status 1, so a build server would mark the run as failed and show this log.

### 16.5 Blender in continuous integration

With the `bpy` module, asset checks can run on every commit. This GitHub Actions workflow installs `bpy` and runs the extension's tests and an export check. It was not run for this book; adapt the paths to your repository.

```yaml
name: asset-checks
on: [push, pull_request]
jobs:
  blender:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install bpy==5.3.1
      - run: python tools/test_walker_tools.py
      - run: python tools/batch_export.py -- --output build/glb assets/*.blend
      - run: python tools/check_glb.py build/glb/*.glb
```

What to check automatically in an asset repository:

1. Every `.blend` opens and exports without errors.
2. Triangle counts are inside budgets, read from the exported files.
3. Required animations exist with the right names and lengths.
4. No control bones, hidden helper objects or high-poly sources leak into exports.
5. Texture sizes are powers of two, and data maps are Non-Color.
6. Extensions validate and their tests pass.

### 16.6 Where to go next

You now have the whole pipeline: model, detail, prepare, unwrap, texture, bake, rig, animate, render, export and automate. Good next steps:

1. **Sculpting** for organic high-poly sources, with retopology tools to build game meshes over them.
2. **Rigify** for humanoid characters, and the engine's retargeting to share animations between them.
3. **Geometry Nodes** for whole procedural props and environments, such as fences, cables and rock scatter.
4. **Grease Pencil** for 2D animation and storyboards inside Blender.
5. Taking the Walker into the *Browser 3D Games with three.js* or *Godot and GDScript* books, and giving it a brain with *Game AI*.

### Exercises

1. **Expose more inputs.** Add a `Rivet Radius` float input to the node group and wire it to the Ico Sphere's Radius. Set it from Python through `modifier.properties.inputs` and print the evaluated bounding box height at two radii.
2. **Rivets only on the edges.** Change the selection so rivets appear only within 5 cm of the plate's top edges. Which field nodes do you need?
3. **Parallel batch.** Write a Python launcher that runs `batch_export.py` once per file in parallel, using `concurrent.futures` and `subprocess`, with at most four Blender processes at a time, and reports which files failed. Why is this more robust than one process for all files?

## Appendix A: Exercise solutions

Solutions that include an output block were run with the `bpy` module 5.3.1, from the project folder after the chapter scripts, like every listing in the book. Code without an output block was not run and is marked so.

### Chapter 1

**1.1 Custom workspace.** Duplicate the Layout workspace (double-click its tab to rename it, right-click for Duplicate), then split areas by dragging from corners and set each area's editor type. In the small viewport press Numpad 0 and, in its sidebar's View tab, tick **Lock Camera to View** only if you want navigation to move the camera; otherwise just leave it in camera view. **File > Defaults > Save Startup File** saves the whole current file as the startup file: every workspace and area, but also the scene contents, render settings and units. Clear the scene first if you do not want its objects to appear in every new file.

**1.2 Find it with F3.** Search "shade smooth" (Object > Shade Smooth, no default shortcut), "apply scale" (Ctrl+A shows the Apply menu with Scale in it) and "wireframe" (toggling wireframe shading, which the Z shading pie also offers). The exact shortcut F3 displays depends on your keymap, which is why the exercise asks you to read it from F3 rather than memorise a list.

**1.3 Read the Info log.** Operators that do not depend on the mouse replay exactly: adding the sphere and setting the scale with typed values. Steps that depend on interactive state may not: a scale done by dragging logs the final value, so it replays, but creating a material logs `bpy.ops.material.new()`, which acts on the *active* object at the time you run it; if the sphere is not active the material goes elsewhere. Setting the colour logs a direct property assignment through `bpy.data.materials["Material.001"]`, which fails if the new material gets a different name. This is why scripts should use the data API with explicit names rather than replayed operators.

### Chapter 2

**2.1 A row of instances.** By hand: Alt+D, then type the offset (G X 1.5), and repeat. In code, every object references one mesh, so the file holds one mesh with nine users:

```python
# file: sol_grid.py
"""Solution 2.1: a 3 x 3 grid of crates that all share one mesh."""
import bpy

mesh = bpy.data.meshes.new("Crate")
v = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (0, 1)]
mesh.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                         (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
for i in range(3):
    for j in range(3):
        ob = bpy.data.objects.new(f"Crate_{i}{j}", mesh)
        ob.location = (i * 1.5, j * 1.5, 0)
        bpy.context.scene.collection.objects.link(ob)
print("objects:", len(bpy.data.objects), "| meshes:", len(bpy.data.meshes),
      "| users of the mesh:", mesh.users)
```

Output:

```text
objects: 9 | meshes: 1 | users of the mesh: 9
```

**2.2 Origins for gameplay.** Model the door, then in Edit Mode select the bottom edge on the hinge side, **Shift+S > Cursor to Selected**, return to Object Mode and **Object > Set Origin > Origin to 3D Cursor**. Rotating on Z now swings it on the hinge. For the lever, put the cursor at the centre of its base face the same way. Apply rotation and scale afterward so the engine receives clean transforms.

**2.3 Orphans.** `bpy.data.orphans_purge(do_recursive=True)` removes unused data-blocks, repeatedly, until none are left (recursive because deleting one orphan can orphan the things it used):

```python
# file: sol_orphans.py
"""Solution 2.3: find data-blocks nobody uses, then purge them."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
bpy.data.meshes.new("Forgotten")                         # an orphan on purpose
bpy.data.materials.new("Unused")

def orphans():
    found = []
    for attr in ("meshes", "materials", "images", "actions", "armatures", "node_groups"):
        for block in getattr(bpy.data, attr):
            if block.users == 0:
                found.append(f"{attr}:{block.name}")
    return found

print("Orphans before:", orphans())
removed = bpy.data.orphans_purge(do_recursive=True)
print("Purged", removed, "data-blocks; orphans after:", orphans())
```

Output:

```text
Orphans before: ['meshes:Forgotten', 'materials:Unused']
Purged 2 data-blocks; orphans after: []
```

### Chapter 3

**3.1 Recessed vents.** Add two vertical loop cuts (Ctrl+R, scroll to 2) and three horizontal cuts across one face so that three thin bands are isolated, select those three face bands, inset them individually (**I** twice toggles individual mode) by about 1 cm, then extrude them inward 3 cm (**E**, then move along the normal). The result stays well under 60 faces. Working order matters: cut first, then inset, then extrude, so each slot gets a clean rim.

**3.2 A bmesh barrel.** Split the side into equal rows with `subdivide_edges`, then push alternate rows outward with `inset_region` and a positive depth, which moves faces along their normals:

```python
# file: sol_barrel.py
"""Solution 3.2: a barrel with raised hoops, built with bmesh."""
import bmesh
import bpy

def barrel(radius=0.3, height=0.9, segments=12, bands=2):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                          radius1=radius, radius2=radius, depth=height)
    # Split the side into 2 * bands + 1 equal rows of quads.
    rows = 2 * bands + 1
    vertical = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
    bmesh.ops.subdivide_edges(bm, edges=vertical, cuts=rows - 1)
    # The odd rows (1, 3, ...) become hoops: pushed outward along their normals.
    row_height = height / rows
    def row_of(face):
        centre_z = sum(v.co.z for v in face.verts) / len(face.verts)
        return int((centre_z + height / 2) // row_height)
    side = [f for f in bm.faces if abs(f.normal.z) < 0.5]
    hoops = [f for f in side if row_of(f) % 2 == 1]
    bmesh.ops.inset_region(bm, faces=hoops, thickness=0.0, depth=0.015)
    mesh = bpy.data.meshes.new("Barrel")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new("Barrel", mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob

ob = barrel(segments=12, bands=2)
print("faces:", len(ob.data.polygons), "| height:", round(ob.dimensions.z, 3),
      "| widest radius:", round(ob.dimensions.x / 2, 3))
```

Output:

```text
faces: 110 | height: 0.9 | widest radius: 0.315
```

**3.3 Find by normal.** After the toe bevel, the top of the foot is the original flat top face plus the bevel's first segment, which tilts slightly forward. `face_facing` returns only the one face with the best match. A tolerance version returns all faces whose normal is within an angle of the direction (not run):

```python
import math
from mathutils import Vector

def faces_facing(bm, direction, tolerance_degrees=30):
    d = Vector(direction).normalized()
    limit = math.cos(math.radians(tolerance_degrees))
    return [f for f in bm.faces if f.normal.dot(d) >= limit]
```

With a tolerance around 30 degrees it picks up the flat top and the gently sloped first bevel segment, but not the steeper second segment.

### Chapter 4

**4.1 Order matters.** With the bevel above the mirror, only the original half is bevelled and then mirrored, so the centre seam stays a sharp, unbevelled join. With the bevel below the mirror, the mirrored whole is bevelled, including the edges along the seam if they form an angle, and any overlapping faces at the seam can create bevel artefacts unless Merge is on. Most hard-surface stacks put Mirror first, with Merge, then Bevel, then Weighted Normal.

**4.2 A chain from one link.** Add an Empty at the link's origin, rotate it 90 degrees around the chain's axis and move it one link-pitch along that axis. In the Array modifier turn off Relative Offset, turn on Object Offset and pick the Empty. Each copy applies the Empty's transform again, so links alternate in rotation. In Python (not run):

```python
arr = link.modifiers.new("Chain", "ARRAY")
arr.count = 20
arr.use_relative_offset = False
arr.use_object_offset = True
arr.offset_object = bpy.data.objects["ChainStep"]
```

**4.3 Measure the cost.** Bevel segments multiply the faces along every bevelled edge, so the total roughly scales with the segment count. One segment gives a plain chamfer that already catches light on a low-poly asset; two give a visibly round highlight; three cost noticeably more for little difference at game distances. Ship one or two segments, and let the baked normal map (chapter 8) supply the smoothness.

### Chapter 5

**5.1 Your own audit.** Both checks are simple sums over `mesh.polygons`. The Walker has no material yet at this stage of the project, because materials arrive in chapter 7, which is exactly the kind of thing a pipeline check should notice:

```python
# file: sol_audit_extra.py
"""Solution 5.1: two extra audit checks, run on the Walker and on a UV sphere."""
import bpy

def extra_checks(ob):
    me = ob.data
    return {"degenerate faces (< 1 mm2)": sum(1 for p in me.polygons if p.area < 1e-6),
            "materials": len(me.materials)}

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
print("Walker:", extra_checks(bpy.data.objects["Walker"]))
bpy.ops.mesh.primitive_uv_sphere_add()
print("UV sphere:", extra_checks(bpy.context.active_object))
```

Output:

```text
Walker: {'degenerate faces (< 1 mm2)': 0, 'materials': 0}
UV sphere: {'degenerate faces (< 1 mm2)': 0, 'materials': 0}
```

**5.2 Triangulate the caps.** The triangle count does not change because an n-gon with *n* sides already counts as *n* − 2 triangles; triangulating only fixes *how* it is split, which matters for baking consistency and for curved surfaces:

```python
# file: sol_triangulate.py
"""Solution 5.2: triangulate only the n-gons (the cylinder caps) and re-check."""
import bmesh
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]
bm = bmesh.new()
bm.from_mesh(walker.data)
ngons = [f for f in bm.faces if len(f.verts) > 4]
print("n-gons before:", len(ngons))
# BEAUTY fills the cap with well-shaped triangles instead of a thin fan.
bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
bm.to_mesh(walker.data)
bm.free()
me = walker.data
print("n-gons after:", sum(1 for p in me.polygons if len(p.vertices) > 4),
      "| triangles:", sum(len(p.vertices) - 2 for p in me.polygons))
```

Output:

```text
n-gons before: 10
n-gons after: 0 | triangles: 1920
```

**5.3 Planar LOD.** Collapse halves the triangles anywhere, including on the silhouette. Planar only dissolves edges between nearly coplanar faces, and the Walker is already efficient, with bevels breaking every flat area into separate faces, so it removes almost nothing:

```python
# file: sol_planar_lod.py
"""Solution 5.3: Collapse versus Planar decimation for the Walker's LOD1."""
import math
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]

def lod(kind, **settings):
    ob = walker.copy(); ob.data = walker.data.copy()
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = kind
    for key, value in settings.items():
        setattr(mod, key, value)
    deps = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(deps).to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    ob.evaluated_get(deps).to_mesh_clear()
    return tris

print("LOD0 triangles:", sum(len(p.vertices) - 2 for p in walker.data.polygons))
print("Collapse 0.5:  ", lod("COLLAPSE", ratio=0.5))
print("Planar 5 deg:  ", lod("DISSOLVE", angle_limit=math.radians(5)))
```

Output:

```text
LOD0 triangles: 1920
Collapse 0.5:   960
Planar 5 deg:   1912
```

Planar decimation shines on meshes with dense, flat areas such as boolean results or scanned walls. On an already optimised low-poly model, reducing the bevel segments or removing the bevels for the LOD is the better route.

### Chapter 6

**6.1 Manual seams.** One seam along the side and a seam loop around each cap gives three islands: a long rectangle and two discs. Smart UV Project works differently: it groups faces whose normals lie within the angle limit of a shared projection direction, regardless of how gently neighbouring faces meet. On a 16-sided cylinder, tested with the `bpy` module, an angle limit of 66 degrees produced 6 islands (the two caps and four strips of the side) and a limit of 15 degrees produced 18 (the caps and every side face separately). Hand-placed seams give fewer, larger islands, which means fewer visible texture breaks; Smart UV Project gives more islands but needs no thought, which suits hard-surface parts with flat panels.

**6.2 Pick a texture size.** Invert the density formula: size = density × √(surface ÷ UV used), then round up to a power of two:

```python
# file: sol_texture_size.py
"""Solution 6.2: the smallest power-of-two texture that reaches a target density."""
import math

def texture_size_for(target_px_per_m, surface_m2, uv_used):
    """Density = sqrt(uv_used / surface) * size  ->  size = density * sqrt(surface / uv_used)."""
    needed = target_px_per_m * math.sqrt(surface_m2 / uv_used)
    return needed, 2 ** math.ceil(math.log2(needed))

# The Walker: 5.477 m2 of surface, 64.8% of UV space used (chapter 6 output).
for target in (256, 512, 1024):
    needed, size = texture_size_for(target, 5.477, 0.648)
    print(f"{target:5d} px/m needs {needed:6.0f} px -> use a {size} x {size} texture")
```

Output:

```text
  256 px/m needs    744 px -> use a 1024 x 1024 texture
  512 px/m needs   1489 px -> use a 2048 x 2048 texture
 1024 px/m needs   2977 px -> use a 4096 x 4096 texture
```

**6.3 Mirrored UVs.** With Mirror U off, the mirrored half's UVs land exactly on top of the original half's. The texture covers half as much surface, so each half gets double the texel density, or you can halve the texture size for the same density. The drawback for baking is that both halves write to the same pixels: an AO bake would mix the left leg's occlusion with the right leg's, giving wrong shadows on both. The usual workaround is to move one half's islands one full UV tile over (an offset of 1.0 in U) while baking, then move them back.

### Chapter 7

**7.1 Rust instead of paint.** Duplicate the material, replace the Noise with a Voronoi texture (Distance to Edge or F1) or keep the Noise at a smaller scale, and change the Mix colours to rust (0.25, 0.08, 0.03) and iron (0.45, 0.45, 0.47). Wire the mask to Metallic directly (iron is metal, rust is not) and to a Map Range that outputs 0.9 for rust and 0.45 for iron. Add a second, larger-scale noise multiplied into the mask to break up the regular pattern.

**7.2 Read a node tree.** A sorted list of links makes two materials easy to compare with a text diff, and makes a material's structure reviewable in version control:

```python
# file: sol_link_printer.py
"""Solution 7.2: print a material's node tree as a sorted list of links."""
import bpy

def links_of(material):
    return sorted(f"{l.from_node.name}.{l.from_socket.name} -> {l.to_node.name}.{l.to_socket.name}"
                  for l in material.node_tree.links)

bpy.ops.wm.open_mainfile(filepath="walker_mat.blend")
for line in links_of(bpy.data.materials["Walker_Paint"]):
    print(line)
```

Output:

```text
Color Ramp.Color -> Map Range.Value
Color Ramp.Color -> Math.Value
Color Ramp.Color -> Mix.Factor
Map Range.Result -> Principled BSDF.Roughness
Math.Value -> Principled BSDF.Metallic
Mix.Result -> Principled BSDF.Base Color
Noise Texture.Factor -> Color Ramp.Factor
Principled BSDF.BSDF -> Material Output.Surface
Texture Coordinate.Object -> Noise Texture.Vector
```

**7.3 Colour-space bug hunt.** The sRGB version looks much glossier, because the 0.5 grey becomes about 0.21 after the sRGB-to-linear conversion. The check follows links from Image Texture nodes to data inputs and Normal Map nodes:

```python
# file: sol_colorspace_check.py
"""Solution 7.3: warn about data maps that are not set to Non-Color."""
import bpy

DATA_INPUTS = {"Roughness", "Metallic", "Alpha", "Specular IOR Level"}

def colour_space_problems():
    problems = []
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for link in mat.node_tree.links:
            node, target = link.from_node, link.to_node
            if node.bl_idname != "ShaderNodeTexImage" or not node.image:
                continue
            is_data = (target.bl_idname == "ShaderNodeNormalMap"
                       or link.to_socket.name in DATA_INPUTS)
            if is_data and node.image.colorspace_settings.name != "Non-Color":
                problems.append(f"{mat.name}: {node.image.name} -> {target.name}.{link.to_socket.name} "
                                f"is {node.image.colorspace_settings.name}")
    return problems

bpy.ops.wm.open_mainfile(filepath="walker_baked.blend")
print("Baked Walker:", colour_space_problems() or "no problems")
bpy.data.images["Walker_Roughness"].colorspace_settings.name = "sRGB"   # break it
print("After breaking it:", colour_space_problems())
```

Output:

```text
Baked Walker: no problems
After breaking it: ['Walker_Paint: Walker_Roughness -> Principled BSDF.Roughness is sRGB']
```

### Chapter 8

**8.1 A packed ORM texture.** Read each map's red channel into one array and write it out. In glTF, plug the ORM image into the Principled BSDF through a Separate Color node (G to Roughness, B to Metallic) and into the glTF Material Output's Occlusion input; glTF reads occlusion from red, roughness from green and metallic from blue, so one image serves all three:

```python
# file: sol_orm.py
"""Solution 8.1: pack AO, roughness and metallic into one ORM texture with NumPy."""
import numpy as np
import bpy

maps = {}
for name in ("Walker_AO", "Walker_Roughness", "Walker_Metallic"):
    img = bpy.data.images.load(f"textures/{name}.png")
    img.colorspace_settings.name = "Non-Color"
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    maps[name] = px.reshape(-1, 4)
w, h = img.size
orm = np.ones((w * h, 4), dtype=np.float32)
orm[:, 0] = maps["Walker_AO"][:, 0]            # R = occlusion
orm[:, 1] = maps["Walker_Roughness"][:, 0]     # G = roughness
orm[:, 2] = maps["Walker_Metallic"][:, 0]      # B = metallic
out = bpy.data.images.new("Walker_ORM", w, h, alpha=False)
out.colorspace_settings.name = "Non-Color"
out.pixels.foreach_set(orm.ravel())
out.filepath_raw = "textures/Walker_ORM.png"
out.file_format = "PNG"
out.save()
print("Walker_ORM.png", f"{w}x{h}", "channel means R,G,B:", orm[:, :3].mean(axis=0).round(2))
```

Output:

```text
Walker_ORM.png 512x512 channel means R,G,B: [0.63 0.59 0.01]
```

The low blue mean reflects this version of the Walker's light wear: only small chips of bare metal show through the paint.

**8.2 Bake lighting.** Set up the chapter 11 lights, bake type **Combined** into a new image, then build a material with that image into an Emission shader (or use an unlit shader in the engine). Baked lighting is worth it for static objects on hardware that cannot afford real-time lights, such as mobile and web, and for soft global illumination that real-time lights cannot match. It costs texture memory, a unique non-overlapping UV layout, and the lighting can no longer change at run time.

**8.3 Resolution test.** Bake time grows with the pixel count, roughly four times per doubling of size, and PNG sizes grow similarly. From 3 m away on a typical screen, 512 and 1,024 look nearly identical for a 1.7 m character. For a web game, 512 or 1,024 is the sensible choice: smaller downloads and less GPU memory, with the difference visible only in close-ups.

### Chapter 9

**9.1 Automatic weights on a soft mesh.** The cylinder bends smoothly at the middle joint because vertices near it get shared weights. On the Walker, automatic weights spread each bone's influence across neighbouring parts by distance: the torso would sag with the guns, the thigh would pull the pelvis and the feet would bend. A mech's parts are rigid, so every vertex must follow exactly one bone, which the rigid vertex groups from chapter 5 guarantee.

**9.2 Find the pole angle by script.** With the pole moved to the side, the drift changes with the angle and a search finds the value that leaves the rest pose unchanged:

```python
# file: sol_pole_search.py
"""Solution 9.2: search for the pole angle that leaves the rest pose untouched."""
import math
import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath="walker_rig.blend")
rig = bpy.data.objects["WalkerRig"]
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
pole = rig.data.edit_bones["knee_pole.L"]                 # move the pole sideways
pole.head, pole.tail = Vector((0.9, 0, 0.52)), Vector((1.0, 0, 0.52))
bpy.ops.object.mode_set(mode="OBJECT")

def drift(names):
    bpy.context.view_layer.update()
    worst = 0.0
    for name in names:
        pb = rig.pose.bones[name]
        rest = pb.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))
        posed = pb.matrix.to_3x3() @ Vector((0, 1, 0))
        worst = max(worst, math.degrees(rest.angle(posed)))
    return worst

ik = rig.pose.bones["shin.L"].constraints["IK"]
results = []
for deg in range(-180, 181, 15):
    ik.pole_angle = math.radians(deg)
    results.append((drift(["thigh.L", "shin.L"]), deg))
best_drift, best = min(results)
print(f"Best pole angle {best} deg, drift {best_drift:.2f} deg")
print("Worst tried:", f"{max(results)[1]} deg, drift {max(results)[0]:.1f} deg")
```

Output:

```text
Best pole angle 0 deg, drift 0.00 deg
Worst tried: 180 deg, drift 5.5 deg
```

**9.3 A head that aims.** Add `look_target` as a non-deforming bone parented to `root`, and on the head pose bone add **Damped Track**, target the armature, subtarget `look_target`, track axis Y (the bone's length axis). Because `look_target` does not deform and the exporter uses deform bones only, the export still lists the same eleven joints; the head's rotation toward the target is baked into its keys.

### Chapter 10

**10.1 A run from the walk.** Scale every key and handle's frame around frame 1 by 16/24. The samples show the loop still closes, now in 16 frames:

```python
# file: sol_run_cycle.py
"""Solution 10.2: derive a faster 'Run' action from 'Walk' by retiming its keys."""
import bpy
from bpy_extras import anim_utils

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
rig = bpy.data.objects["WalkerRig"]
walk = bpy.data.actions["Walk"]
run = walk.copy()
run.name = "Run"
SPEED = 24 / 16                                    # a 16-frame cycle instead of 24

slot = run.slots[0]
for fc in anim_utils.action_get_channelbag_for_slot(run, slot).fcurves:
    for kp in fc.keyframe_points:
        for point in (kp.co, kp.handle_left, kp.handle_right):
            point.x = 1 + (point.x - 1) / SPEED     # squeeze time around frame 1
    fc.update()
run.frame_range = (1, 16)
rig.animation_data.action = run                    # assigning picks the slot again

for action in (walk, run):
    print(f"{action.name}: frames {tuple(round(f) for f in action.frame_range)}, "
          f"cycle {(action.frame_range[1] - action.frame_range[0] + 1) / 24:.2f} s")
scene = bpy.context.scene
for frame in (1, 5, 9, 13, 17):
    scene.frame_set(frame)
    ankle = rig.matrix_world @ rig.pose.bones["foot.L"].head
    print(f"Run frame {frame:2d}: left ankle y={ankle.y:+.3f} z={ankle.z:.3f}")
```

Output:

```text
Walk: frames (1, 24), cycle 1.00 s
Run: frames (1, 16), cycle 0.67 s
Run frame  1: left ankle y=-0.200 z=0.100
Run frame  5: left ankle y=+0.000 z=0.100
Run frame  9: left ankle y=+0.200 z=0.100
Run frame 13: left ankle y=+0.000 z=0.220
Run frame 17: left ankle y=-0.200 z=0.100
```

To read as a run rather than a fast walk, add a **flight phase** where both feet are off the ground, a deeper pelvis drop at contact, a forward lean of the torso, and a longer stride, with the game's movement speed raised to match.

**10.2 Root motion.** Key the `root` bone moving 0.8 m forward over the cycle, and key the planted foot controls so they stay fixed in world space, which means they move backward relative to the root by the same amount. In the engine, an in-place clip needs the game code to move the character at the matching speed; a root-motion clip lets the engine extract the root's motion and apply it to the character, which keeps feet planted at any frame rate but gives gameplay code less direct control.

**10.3 Gun recoil layer.** Create `Fire` with keys at frames 1, 2 and 6 on `gun.L`'s location (0, then 5 cm back, then 0). In the NLA, push Walk down, add a track above it, add a strip with Fire and set its blending to **Add**. In engines, play Fire on an additive animation layer: an additive layer in an Animator Controller in Unity, an `AnimationNodeAdd2` in a Godot AnimationTree, or an additive clip with `AnimationUtils.makeClipAdditive` in three.js.

### Chapter 11

**11.1 Turntable.** Parent the camera to `CamTarget` (with the camera's Track To removed or kept, either works), key the Empty's Z rotation at frame 1 (0°) and frame 97 (360°), set both keys to Linear and the scene end to 96 so the loop does not repeat a frame. Render with **Render > Render Animation** (Ctrl+F12). Writing a sequence instead of one still comes from rendering the animation, with the output path containing the frame number placeholder (`#`) and a still-image file format such as PNG.

**11.2 Eight-direction sprites.** Parent an orthographic camera to a pivot Empty and rotate the pivot 45 degrees between renders:

```python
# file: sol_sprites.py
"""Solution 11.2: render the Walker from eight directions for a 2D game."""
import math
import os
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_render.blend")
scene = bpy.context.scene
for name in ("Plane",):                              # no floor in sprites
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name])
cam = scene.camera
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.2
pivot = bpy.data.objects.new("SpritePivot", None)
pivot.location = (0, 0, 0.85)
scene.collection.objects.link(pivot)
cam.constraints.clear()
cam.parent = pivot
cam.location = (0, -6, 0.6)                          # relative to the pivot
cam.rotation_euler = (math.radians(84), 0, 0)
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 128
scene.render.resolution_percentage = 100
scene.cycles.samples = 16
scene.frame_set(1)
os.makedirs("sprites", exist_ok=True)
for i in range(8):
    pivot.rotation_euler.z = math.radians(45 * i)
    scene.render.filepath = os.path.abspath(f"sprites/walker_dir{i}.png")
    bpy.ops.render.render(write_still=True)
print(sorted(os.listdir("sprites")))
```

Output:

```text
['walker_dir0.png', 'walker_dir1.png', 'walker_dir2.png', 'walker_dir3.png', 'walker_dir4.png', 'walker_dir5.png', 'walker_dir6.png', 'walker_dir7.png']
```

**11.3 Sample budget.** Time grows almost linearly with samples. Without denoising, 16 samples are visibly grainy and even 256 show some noise in soft shadows; with denoising, 64 samples are clean for a still like the Walker's, and 256 add little. Denoised 32 to 64 samples usually give the best quality per second for presentation stills; turntables need a few more samples so the denoiser does not flicker between frames.

### Chapter 12

**12.1 Custom properties.** Custom properties appear in the `extras` object of the node that carries the object, here the `Walker` mesh node:

```python
# file: sol_custom_props.py
"""Solution 12.1: custom properties travel to glTF as node extras."""
import json
import struct
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
walker = bpy.data.objects["Walker"]
walker["hit_points"] = 120
walker["faction"] = "scrap"
bpy.ops.object.select_all(action="DESELECT")
for name in ("Walker", "WalkerRig"):
    bpy.data.objects[name].select_set(True)
bpy.ops.export_scene.gltf(filepath="export/walker_props.glb", export_format="GLB",
                          use_selection=True, export_extras=True)
with open("export/walker_props.glb", "rb") as f:
    f.read(12)
    n, _ = struct.unpack("<I4s", f.read(8))
    gltf = json.loads(f.read(n))
for node in gltf["nodes"]:
    if "extras" in node:
        print(node["name"], "extras:", node["extras"])
```

Output:

```text
Walker extras: {'hit_points': 120, 'faction': 'scrap'}
```

**12.2 Smaller files.** WebP textures are usually several times smaller than PNG for the same visual quality. Choose them for the web: three.js and all current browsers support the `EXT_texture_webp` extension the exporter writes. Avoid them where the target engine lacks support for that extension, and for textures that need exact values, such as normal maps exported with lossy WebP, unless you have checked the quality.

**12.3 A pre-commit check.** The function returns a list of problems, empty when the file passes:

```python
# file: sol_glb_check.py
"""Solution 12.3: a pre-commit check that a .glb is fit to ship."""
import json
import struct
import sys

def load(path):
    with open(path, "rb") as f:
        _, _, _ = struct.unpack("<4sII", f.read(12))
        n, _ = struct.unpack("<I4s", f.read(8))
        return json.loads(f.read(n))

def check(path, max_tris=2500, expected=("Idle", "Walk")):
    g = load(path)
    problems = []
    tris = sum(g["accessors"][p["indices"]]["count"] // 3
               for m in g["meshes"] for p in m["primitives"])
    if tris > max_tris:
        problems.append(f"{tris} triangles > {max_tris}")
    names = sorted(a["name"] for a in g.get("animations", []))
    if names != sorted(expected):
        problems.append(f"animations {names}, expected {sorted(expected)}")
    leaked = [n["name"] for n in g["nodes"] if "_ik" in n.get("name", "") or "pole" in n.get("name", "")]
    if leaked:
        problems.append(f"control bones exported: {leaked}")
    return tris, problems

tris, problems = check("export/walker.glb")
print(f"walker.glb: {tris} triangles;", "OK" if not problems else problems)
tris, problems = check("export/walker.glb", max_tris=1500, expected=("Idle", "Run", "Walk"))
print(f"stricter rules: {tris} triangles;", problems)
```

Output:

```text
walker.glb: 1920 triangles; OK
stricter rules: 1920 triangles; ['1920 triangles > 1500', "animations ['Idle', 'Walk'], expected ['Idle', 'Run', 'Walk']"]
```

### Chapter 13

**13.1 Explore RNA.** Loop over `bl_rna.properties`, skipping read-only ones. The listing prints the lines for the properties chapter 4 used and a count of the rest:

```python
# file: sol_describe.py
"""Solution 13.1: list a type's writable properties from its RNA description."""
import bpy

def describe(struct):
    lines = []
    for prop in struct.bl_rna.properties:
        if prop.is_readonly or prop.identifier == "rna_type":
            continue
        lines.append(f"{prop.identifier:20s} {prop.type:8s} {prop.subtype:9s} {prop.description[:40]}")
    return lines

lines = describe(bpy.types.BevelModifier)
wanted = ("width", "segments", "limit_method", "angle_limit", "harden_normals", "affect")
for line in lines:
    if line.split()[0] in wanted:
        print(line)
print(f"... {len(lines)} writable properties in total")
```

Output:

```text
width                FLOAT    DISTANCE  Bevel amount
segments             INT      NONE      Number of segments for round edges/verts
affect               ENUM     NONE      Affect edges or vertices
limit_method         ENUM     NONE
angle_limit          FLOAT    ANGLE     Angle above which to bevel edges
harden_normals       BOOLEAN  NONE      Match normals of new faces to adjacent f
... 33 writable properties in total
```

The full list gives every name you need, such as `width`, `segments` and `limit_method`, without opening the interface.

**13.2 Operator or data?** The data version is one assignment per object, `ob.location = (0, 0, 0)`, with `ob.select_set(False)` if selection matters at all. Over 200 iterations it is hundreds of times faster than deselecting and clearing through operators, for the same reason as the cube test in 13.5: every operator call does interface and scene bookkeeping (not run).

**13.3 A save guard.** Register a persistent handler (not run):

```python
import bpy

@bpy.app.handlers.persistent
def warn_unapplied_scale(*_):
    for ob in bpy.data.objects:
        if ob.type == "MESH" and tuple(ob.scale) != (1.0, 1.0, 1.0):
            print(f"Warning: {ob.name} has unapplied scale {tuple(ob.scale)}")

bpy.app.handlers.save_pre.append(warn_unapplied_scale)
```

Handlers print to the system console; to show a message in the interface, an add-on can set a flag the handler reads and draw it in a panel, or report from an operator.

### Chapter 14

**14.1 More variety.** Draw the damage decisions from the same `rng` after the base shape is built, so the base stays identical for a given seed and only damaged versions differ: skip each bolt with probability `damage * 0.5`, and translate a random sample of top vertices down by `rng.uniform(0, 0.01) * damage`. Because every random number comes from the one seeded generator in a fixed order, the result is still deterministic.

**14.2 A wall of plates.** Build a dictionary from seed to mesh; the first time a seed appears make the plate, afterwards create a new object that references the cached mesh. With seeds 1 to 30 all different, the scene holds 30 unique meshes; with `seed = 1 + i % 7`, it holds 7, which is the point of linked duplicates for repeated props.

**14.3 A kit manifest.** `runpy.run_path` with a `run_name` other than `"__main__"` loads the module's functions without running its export block:

```python
# file: sol_kit_manifest.py
"""Solution 14.3: generate a numbered kit and write a JSON manifest for the game."""
import json
import os
import runpy
import bpy

# Reuse make_plate() from the chapter's script without running its main part.
kit = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrap_kit.py"),
                     run_name="scrap_kit")
make_plate = kit["make_plate"]

entries = []
for seed in range(100, 108):
    plate = make_plate(seed, width=0.8 + (seed % 3) * 0.2)
    xs = [v.co.x for v in plate.data.vertices]
    ys = [v.co.y for v in plate.data.vertices]
    entries.append({"name": plate.name, "seed": seed,
                    "triangles": sum(len(p.vertices) - 2 for p in plate.data.polygons),
                    "size_m": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3)]})
with open("kit_manifest.json", "w") as f:
    json.dump({"generator": "scrap_kit 1.0", "plates": entries}, f, indent=2)
print(len(entries), "plates; first two entries:")
for entry in entries[:2]:
    print(json.dumps(entry))
```

Output:

```text
8 plates; first two entries:
{"name": "Plate_100", "seed": 100, "triangles": 228, "size_m": [1.0, 0.6]}
{"name": "Plate_101", "seed": 101, "triangles": 244, "size_m": [1.2, 0.6]}
```

### Chapter 15

**15.1 A menu entry.** Define `def menu_func(self, context): self.layout.operator(WALKER_OT_export_game_asset.bl_idname, text="Walker Game Asset (.glb)")`, then `bpy.types.TOPBAR_MT_file_export.append(menu_func)` in `register()` and `bpy.types.TOPBAR_MT_file_export.remove(menu_func)` in `unregister()`, before unregistering the classes.

**15.2 A dialog.** Add `def invoke(self, context, event): return context.window_manager.invoke_props_dialog(self)` and a `draw(self, context)` that adds one `self.layout.label(text=...)` per output file. When the user clicks OK, Blender calls `execute()`. In background mode `invoke` is skipped when you call the operator from Python, so tests still work.

**15.3 Unit-test the check.** Load the add-on's module from its file without registering it, then build small meshes in each test:

```python
# file: sol_check_tests.py
"""Solution 15.3: unit tests for check_object, run through the bpy module."""
import importlib.util
import os
import unittest
import bpy

spec = importlib.util.spec_from_file_location(
    "walker_tools", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "walker_tools", "__init__.py"))
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)              # import without registering anything

def make_box(scale=1.0, uvs=True, material=True):
    bpy.ops.mesh.primitive_cube_add()       # 12 triangles, has a UV map
    ob = bpy.context.active_object
    ob.scale = (scale, scale, scale)
    if not uvs:
        ob.data.uv_layers.remove(ob.data.uv_layers[0])
    if material:
        ob.data.materials.append(bpy.data.materials.new("M"))
    return ob

class CheckObjectTests(unittest.TestCase):
    def test_clean_box_passes(self):
        self.assertEqual(tools.check_object(make_box(), 100), [])
    def test_scale(self):
        self.assertEqual(tools.check_object(make_box(scale=2), 100), ["scale not applied"])
    def test_no_uvs(self):
        self.assertEqual(tools.check_object(make_box(uvs=False), 100), ["no UV map"])
    def test_no_material(self):
        self.assertEqual(tools.check_object(make_box(material=False), 100), ["no material"])
    def test_budget(self):
        self.assertEqual(tools.check_object(make_box(), 10), ["12 triangles (budget 10)"])

result = unittest.TextTestRunner(verbosity=0, stream=open(os.devnull, "w")).run(
    unittest.defaultTestLoader.loadTestsFromTestCase(CheckObjectTests))
print(f"Ran {result.testsRun} tests: {len(result.failures)} failures, {len(result.errors)} errors")
```

Output:

```text
Ran 5 tests: 0 failures, 0 errors
```

### Chapter 16

**16.1 Expose more inputs.** Add a second interface socket, link it to the Ico Sphere's Radius and set both inputs through `modifier.properties.inputs`. The script reruns the chapter's script first, which prints its own three lines, then measures the height:

```python
# file: sol_radius_input.py
"""Solution 16.1: expose the rivet radius as a second modifier input."""
import os
import runpy
import bpy

ns = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "rivets_geonodes.py"), run_name="rivets")
group, mod, plate = ns["group"], ns["mod"], ns["plate"]
radius = group.interface.new_socket("Rivet Radius", in_out="INPUT", socket_type="NodeSocketFloat")
radius.default_value = 0.012
g_in = next(n for n in group.nodes if n.bl_idname == "NodeGroupInput")
sphere = next(n for n in group.nodes if n.bl_idname == "GeometryNodeMeshIcoSphere")
group.links.new(g_in.outputs["Rivet Radius"], sphere.inputs["Radius"])
getattr(mod.properties.inputs, ns["density"].identifier).value = 40.0
radius_input = getattr(mod.properties.inputs, radius.identifier)
for r in (0.012, 0.03):
    radius_input.value = r
    plate.update_tag()
    deps = bpy.context.evaluated_depsgraph_get()
    zs = [v.co.z for v in plate.evaluated_get(deps).to_mesh().vertices]
    plate.evaluated_get(deps).to_mesh_clear()
    print(f"radius {r:.3f}: evaluated height {max(zs) - min(zs):.3f} m (plate is 0.050)")
```

Output:

```text
Density   0.0:     8 vertices,     6 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density  40.0:   296 vertices,   486 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density 120.0:   872 vertices,  1446 faces (plate alone is 8 / 6) [input id 'Socket_1']
radius 0.012: evaluated height 0.062 m (plate is 0.050)
radius 0.030: evaluated height 0.080 m (plate is 0.050)
```

The plate is 5 cm thick and the rivets sit centred on its top face, so the evaluated height is the plate plus one rivet radius: 0.062 m at 12 mm and 0.080 m at 30 mm.

**16.2 Rivets only on the edges.** Combine two fields with a Boolean Math AND: the existing "normal Z greater than 0.9" test, and a test that the point is near an edge. One way is to compare the absolute X and Y of the **Position** against the plate's half-width and half-depth minus 5 cm, with Math (Absolute) and Compare nodes, and OR the two results. Distributing points first, then deleting points that fail the test with **Delete Geometry**, gives the same result and is easier to tune.

**16.3 Parallel batch.** Use `concurrent.futures.ThreadPoolExecutor(max_workers=4)` to call `subprocess.run(["blender", "-b", "--factory-startup", "--python", "batch_export.py", "--", "--output", out, path])` for each file and collect the return codes (not run). Separate processes are more robust because each file starts from a clean Blender, a crash or memory leak affects only that file, and the four processes use four CPU cores instead of one.

## Appendix B: Shortcut reference

These are Blender's default keymap shortcuts in 5.3. F3 finds any command and shows its current shortcut.

| Action | Shortcut |
| --- | --- |
| Menu search | F3 |
| Undo, redo | Ctrl+Z, Shift+Ctrl+Z |
| Toolbar, sidebar | T, N |
| Maximise area | Ctrl+Space |
| Orbit, pan, zoom | Middle mouse, Shift+middle mouse, scroll |
| Front, right, top view | Numpad 1, 3, 7 |
| Camera view; camera to view | Numpad 0; Ctrl+Alt+Numpad 0 |
| Perspective or orthographic | Numpad 5 |
| Frame selected, frame all | Numpad . (period), Home |
| Select all, deselect all, box select | A, Alt+A, B |
| Grab, rotate, scale | G, R, S (then X, Y, Z to constrain) |
| Add object | Shift+A |
| Delete | X or Delete |
| Duplicate, linked duplicate | Shift+D, Alt+D |
| Join, parent, clear parent | Ctrl+J, Ctrl+P, Alt+P |
| Apply transforms menu | Ctrl+A |
| Snap menu (3D cursor) | Shift+S |
| Move to collection | M |
| Hide, unhide | H, Alt+H |
| Shading pie | Z |
| X-ray | Alt+Z |
| Toggle Edit Mode | Tab |
| Vertex, edge, face select | 1, 2, 3 (in Edit Mode) |
| Extrude, inset | E, I |
| Loop cut, bevel | Ctrl+R, Ctrl+B |
| Knife, merge, fill | K, M, F |
| Separate | P |
| Select loop, select linked | Alt+click, L or Ctrl+L |
| Recalculate normals outside | Shift+N |
| Mark seam | Ctrl+E > Mark Seam |
| UV unwrap menu | U |
| Pose Mode toggle (armature) | Ctrl+Tab |
| Insert keyframe | I |
| Play animation | Space |
| Interpolation menu (Graph Editor) | T |
| Render image, render animation | F12, Ctrl+F12 |
| Run script (Text Editor) | Alt+P |
| Save | Ctrl+S |

## Appendix C: Glossary

| Term | Meaning |
| --- | --- |
| Action | A reusable animation clip; since 4.4 it holds keys per slot in channelbags |
| Active object | The last object selected, which many tools act on or use as their target |
| Add-on | A Python package that adds tools to Blender; distributed as an extension since 4.2 |
| AgX | Blender's default view transform since 4.0, mapping bright light to screen colours like film |
| Ambient occlusion (AO) | How much of the surroundings a point can see; darkens creases and contacts |
| Armature | An object holding a skeleton of bones |
| Baking | Rendering information from the scene into an image through the UVs |
| bmesh | Blender's Python library for editing mesh connectivity |
| bpy | Blender's Python API, and the name of Blender packaged as a Python module |
| Channelbag | The set of F-curves an action holds for one slot |
| Collection | A group of objects, like a folder; an object can be in several |
| Colour space | How an image's numbers map to colour; data maps use Non-Color |
| Context | What the user is working on now: active object, selection, mode, area |
| Data-block | Any top-level item in a Blender file: object, mesh, material, image, action |
| Depsgraph | The dependency graph that evaluates modifiers, constraints and animation |
| Draw call | One instruction to the GPU to draw a mesh with one material |
| Edit Mode | The mode for editing a mesh's vertices, edges and faces |
| Extension | A packaged add-on or theme described by a `blender_manifest.toml` |
| F-curve | One animated property as a curve of keyframes over time |
| FBX | An older proprietary 3D interchange format, widely used with Unity and Unreal |
| Field | In Geometry Nodes, a value evaluated per element, such as each face's normal |
| Forward kinematics (FK) | Animating a chain by rotating each bone |
| glTF 2.0 | The Khronos open standard for 3D scenes; `.glb` is its binary form |
| Instance | A copy that references shared geometry instead of duplicating it |
| Inverse kinematics (IK) | Moving a target and letting the chain rotate to reach it |
| Level of detail (LOD) | A simpler mesh swapped in at a distance |
| Manifold | An edge shared by exactly two faces; a closed, hole-free surface |
| Modifier | A non-destructive operation in an object's stack, evaluated live |
| N-gon | A face with more than four sides |
| NLA | Nonlinear Animation: arranging actions as strips on tracks |
| Normal | The direction a face or vertex faces, used for lighting |
| Normal map | A texture storing normal directions to fake small surface detail |
| Object | A data-block that places data in the scene with a transform |
| Operator | A command, `bpy.ops.*`, the same as a button or menu item |
| Origin | An object's pivot point |
| PBR | Physically based rendering: materials described by measurable properties |
| Pole target | The control that sets which way an IK chain bends |
| Principled BSDF | Blender's all-purpose PBR shader node |
| RNA | Blender's self-describing data system behind properties and the API |
| Rest pose | An armature's default pose, set in Edit Mode |
| Rigid weighting | Each vertex fully assigned to one bone |
| Seam | An edge marked as a cut for UV unwrapping |
| Shape key | Stored alternative vertex positions; a morph target in glTF |
| Slot | The part of an action that holds animation for one data-block |
| Texel density | Texture pixels per metre of surface |
| Topology | How the faces and edges of a mesh are arranged |
| UV map | The 2D layout that maps a texture onto a mesh |
| Vertex group | A named set of vertices with weights, used for skinning and modifiers |
| Weighted Normal | A modifier that points normals toward large faces for clean hard-surface shading |

## Appendix D: References

Pages marked as checked were opened while writing this book, in December 2026; version facts were also confirmed against the installed `bpy` 5.3.1 itself.

**Blender releases and documentation**

1. [Blender Manual](https://docs.blender.org/manual/en/latest/), the reference for every tool and setting.
2. [Blender Python API reference](https://docs.blender.org/api/current/), for `bpy`, `bmesh`, `mathutils` and `gpu`.
3. [Blender 5.3 release notes](https://developer.blender.org/docs/release_notes/5.3/), released 10 November 2026; checked, including its Python API changes.
4. [Blender 5.2 LTS](https://www.blender.org/releases/5-2/), released 14 July 2026 with support until July 2028; checked.
5. [Blender 5.0 Python API release notes](https://developer.blender.org/docs/release_notes/5.0/python_api/), the breaking changes to actions, the compositor, EEVEE and properties; checked.
6. [Phoronix: Blender 5.3 released](https://www.phoronix.com/news/Blender-5.3-Released), confirming the release date and headline features; checked.
7. [Extensions: getting started](https://docs.blender.org/manual/en/latest/advanced/extensions/getting_started.html), the manifest fields and build commands; checked.
8. [glTF 2.0 importer and exporter](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html), material mapping, animation modes, extras and Draco; checked.
9. [bpy on PyPI](https://pypi.org/project/bpy/), Blender as a Python module, version 5.3.1 for Python 3.13; checked.
10. [extensions.blender.org](https://extensions.blender.org/), the official online extensions platform.

**Standards and engines**

11. [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), Khronos Group.
12. [three.js GLTFLoader documentation](https://threejs.org/docs/#examples/en/loaders/GLTFLoader).
13. [Godot: importing 3D scenes](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/index.html).
14. [Unity glTFast package](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@latest).
15. [Unreal Engine: importing glTF files](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-gltf-files-into-unreal-engine).

**Companion books in this library**

16. *Game Programming Fundamentals*, *Browser 3D Games with three.js*, *Unity and C#*, *Godot and GDScript* and *Game AI*, in the Coding section's game development part.
17. *Programming Fundamentals with Python*, for the Python used in chapters 13 to 16.
