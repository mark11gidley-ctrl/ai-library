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
| *The Lua Handbook* and *Building Roblox Games with Luau* | Scripting in other game tools; Roblox Studio's importer accepts meshes exported from Blender as FBX or OBJ |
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
7. Scenery and polish: a sculpted boulder baked to a 320-triangle game mesh, a trim-sheet crate, a painted decal, an LOD chain and a performance budget (chapters 17 to 19).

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
| Automation | 13 to 16 | The bpy API and mathutils, bmesh and procedural assets, add-ons and extensions, Geometry Nodes and headless pipelines |
| Going further | 17 to 19 | Sculpting and retopology; texture painting, decals and trim sheets; optimization and performance budgets |

Appendix A has full solutions to every exercise. Appendix B is a shortcut reference, Appendix C a glossary and Appendix D the references.

### Versions and how the code was tested

The book targets **Blender 5.3**, released on 10 November 2026, and was checked against 5.3.1. Blender 5.2 is the current long-term support (LTS) release, released on 14 July 2026 and supported until July 2028. Studios that need a fixed version for a whole project usually choose the LTS. Almost everything here works in 5.2 too, and the few differences are pointed out where they matter.

Every Python listing marked with an output block was run with the `bpy` module 5.3.1 from the Python Package Index, which is Blender itself packaged as a Python module, on Python 3.13. The outputs you see are pasted from those runs, with Blender's own log lines (timestamps, "Info: Saved" notices and exporter progress) trimmed and long folder paths shortened. Timings will differ on your machine. Three things could not be run in that headless test environment and are marked where they appear: EEVEE renders, which need a GPU, the `blender` command-line program itself (the same scripts were run through the module instead), and the JavaScript, GDScript and C# snippets, which belong to other programs.

Blender 5.0 broke parts of the Python API that most online tutorials still use. Actions no longer have `action.fcurves`, the compositor's `scene.node_tree` is gone, and the EEVEE engine is called `BLENDER_EEVEE` again. In 5.3 the inputs of a Geometry Nodes modifier moved too. When a listing in this book disagrees with an older tutorial, the book's version is the one that runs on 5.3.

### How to use this book

Read chapters 1 to 12 in order if you are new to Blender, doing each step by hand. Programmers who already know the interface can skim chapters 1 to 4 and read the code. Chapters 1 to 16 end with five exercises each and chapters 17 to 19 with three. Try them before you read the solutions in Appendix A. Every chapter also has a table of common mistakes and their fixes, and most have a step-by-step walkthrough of the same job done by hand in the interface.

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

### 1.8 The Properties editor, tab by tab

The Properties editor's vertical tabs change with the active object. Knowing which tab holds what saves a lot of hunting:

| Tab | Holds | You will use it for |
| --- | --- | --- |
| Tool | Settings of the active tool | Brush size in sculpting, snapping options of a tool |
| Render | Engine, samples, colour management, bake panel (Cycles) | Chapters 8 and 11 |
| Output | Resolution, frame range, file format | Renders and sprite sheets |
| View Layer | Passes and which collections render | Render passes for compositing |
| Scene | Units, active camera, gravity | Setting metres before modeling |
| World | Background colour or HDRI | Lighting in chapter 11 |
| Collection | Settings of the active collection | Exporters that work per collection |
| Object | Transform, relations, visibility, custom properties | Gameplay data for glTF extras |
| Modifiers | The modifier stack | Chapter 4 |
| Particles, Physics | Simulations | Rarely for game assets |
| Object Constraints | Track To, Copy Rotation, Child Of | Cameras, rigs |
| Object Data | Mesh, armature or camera data: vertex groups, UV maps, shape keys, color attributes | Chapters 5, 6, 9, 10 |
| Bone, Bone Constraints | The active bone (armatures only) | Chapter 9 |
| Material | Material slots and the active material's settings | Chapter 7 |
| Texture | Legacy textures used by modifiers and brushes | Displace modifier, brush textures |

### 1.9 Pie menus, Quick Favorites and the context menu

Some keys open **pie menus**: a ring of options around the mouse. Move toward an option and release, or click it. The useful ones:

| Key | Pie |
| --- | --- |
| Z | Shading: wireframe, solid, material preview, rendered |
| ~ (the key left of 1) | View: front, back, top, camera and the rest |
| . (period, main keyboard) | Pivot point |
| Shift+S | Snap |
| Tab with Ctrl | Mode switching for the active object |

**Right-click** in the viewport opens a context menu for the current mode: in Object Mode it holds Shade Smooth, Set Origin, Apply and Convert; in Edit Mode, the vertex, edge or face tools. **Q** opens **Quick Favorites**, a menu you fill yourself: right-click any menu item or button and choose **Add to Quick Favorites**. Put the five commands you use most there.

### 1.10 Viewport shading and overlays

The four shading modes in the header (or the Z pie) answer different questions:

1. **Wireframe**: see topology through the model.
2. **Solid**: fast, with options for random colours per object, which helps you see separate parts, and a **Cavity** option that shows edges.
3. **Material Preview**: EEVEE with a studio HDRI, for judging materials.
4. **Rendered**: the scene's own engine and lights.

The **Overlays** popover (two overlapping circles) toggles grid, statistics, face orientation, wireframe-on-shaded and, in Edit Mode, edge lengths and face areas, which are handy for checking sizes. Turn on **Statistics** now; you will want triangle counts on screen for the rest of the book.

### 1.11 Common beginner problems

| Problem | Cause | Fix |
| --- | --- | --- |
| Keys do nothing | The mouse is over a different editor; shortcuts go to the editor under the cursor | Move the mouse over the viewport |
| Cannot select anything | Selection disabled in the Outliner filter, or the object is in an excluded collection | Outliner filter popover: enable the selectable toggle |
| The view orbits around empty space | Orbit centre is not the object | Numpad . to frame the selection, or turn on Auto Depth |
| Objects disappear when zooming in | Clip Start is too large | Sidebar (N) > View > Clip Start: 0.01 m |
| Everything moves together | Several objects selected, or parented | Check the Outliner hierarchy and selection |
| A number field will not accept a value | It is driven or keyed (purple or yellow) | Remove the driver or keyframe from its right-click menu |

**Pro tip:** **Ctrl+Space** to maximise and **Shift+Space** for the tool menu keep a laptop screen usable, and **Home** in any editor frames its contents, not just in the viewport.

### Exercises

1. **Custom workspace.** Make a workspace for modeling game assets: a large 3D Viewport, an Outliner, a Properties editor and a second, small 3D Viewport locked to the camera view. Save it into your startup file with **File > Defaults > Save Startup File**. Explain what else that command saves.
2. **Find it with F3.** Without using any menu, use F3 to find the commands that (a) shade the selected object smooth, (b) apply its scale and (c) toggle wireframe in the viewport. Write down the shortcut F3 shows for each.
3. **Read the Info log.** In the Layout workspace add a UV sphere, scale it to 2 on Z, and give it a red material. Copy the lines the Info editor logged, paste them into the Text Editor, delete the sphere and run them. Which steps reproduce exactly, and which do not, and why?
4. **Statistics and overlays.** Turn on Statistics and Face Orientation. Add a monkey (Shift+A > Mesh > Monkey), note its triangle count, then add a Subdivision Surface modifier at level 2 and note the count again. How many times larger is it, and why is it not exactly four?
5. **Quick Favorites.** Add Shade Smooth, Apply > All Transforms, Set Origin > Origin to Geometry and Join to Quick Favorites. Use only Q for those commands while you do the Walker setup in chapter 2.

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

### 2.8 Snapping, pivot points and transform orientations

Precise placement needs three settings in the viewport header.

**Snapping** (the magnet icon, or hold **Ctrl** while transforming) snaps to the grid, to vertices, edges, faces or volume, depending on the **Snap To** menu. For placing one part on another, choose **Face Project** and turn on **Align Rotation to Target**: a bolt dragged across a curved surface then sits flush and upright on it.

**Pivot point** (the period pie) decides what objects rotate and scale around: the **Median Point** of the selection, each object's **Individual Origins**, the **3D Cursor**, the **Active Element** or the **Bounding Box Center**. Scaling a row of crates with Individual Origins grows each crate in place; with Median Point they also spread apart.

**Transform orientation** (the axes menu) decides what X, Y and Z mean while transforming: **Global** (the world), **Local** (the object's own axes), **Normal** (the face or vertex normal in Edit Mode), **View** or **Cursor**. Pressing an axis key twice switches to the orientation set here; pressing **G Z Z** in Normal orientation moves a face along its own normal.

The **3D cursor**, the red-and-white circle, is where new objects appear and a possible pivot. **Shift+right-click** places it; **Shift+S** snaps it to the selection, the grid or the world origin; **Shift+C** resets it to the origin and frames everything.

### 2.9 Naming and organising game assets

Engines show your Blender names to everyone on the team, and scripts look objects up by name, so pick a convention and keep to it. One that works:

| Item | Convention | Example |
| --- | --- | --- |
| Asset collection | The asset's name | `Walker` |
| Render mesh | Asset name, then LOD | `Walker_LOD0` |
| Armature | Asset name + `Rig` | `WalkerRig` |
| Bones | Lower case, `.L` and `.R` suffixes | `thigh.L` |
| Sockets (empties) | `socket_` + purpose | `socket_muzzle.L` |
| Collision | Engine suffix or prefix | `torso-col` (Godot), `UCX_Torso` (Unreal) |
| Materials | `M_` + asset + surface | `M_Walker_Paint` |
| Textures | Asset, surface, map | `Walker_BaseColor.png` |
| Actions | Verb or state, title case | `Walk`, `Idle`, `Fire` |

Rename quickly with **F2** over an object, or rename many at once with **Edit > Batch Rename** (Ctrl+F2), which can find and replace, add prefixes and change case for all selected objects or data.

### 2.10 Common mistakes with objects and data

| Mistake | What you see | Fix |
| --- | --- | --- |
| Editing a linked duplicate by accident | Several props change at once | Object Data tab: click the user count to make single-user |
| Scaling in Object Mode, then bevelling | Bevel uneven or tiny on one axis | Apply scale first |
| Parenting with Ctrl+P after moving the child | Child jumps when the parent is cleared | Use **Clear Parent and Keep Transform** (Alt+P) |
| Origin far from the geometry | Object rotates around a distant point in the engine | Set Origin > Origin to Geometry, or to the 3D cursor where you placed it |
| Hidden objects exported | Stray helpers appear in the engine | Export selection only, or exclude a `Work` collection |

**Pro tip:** objects and data can be renamed in the Outliner by double-clicking, and the **Blender File** display mode of the Outliner lists every data-block in the file by type, including orphans, which is the quickest way to find out what is really inside a `.blend`.

### Exercises

1. **A row of instances.** Make a 1 m crate and use Alt+D to place nine linked duplicates in a 3 by 3 grid with 1.5 m spacing. Change the original's mesh in Edit Mode and confirm all ten change. Then write a short script that builds the same grid with `bpy.data.objects.new`, all sharing one mesh.
2. **Origins for gameplay.** Model a simple door, 1 m wide and 2 m tall, as a box. Put its origin on the hinge edge at floor level and test by rotating it 90 degrees on Z. Then do the same for a lever whose origin must be at its base.
3. **Orphans.** Data-blocks with zero users are called orphans and are not saved. Write a script that creates an unused mesh and an unused material, lists every data-block with zero users across meshes, materials, images, actions, armatures and node groups, then purges them. Which built-in function does the purge for you?
4. **Snap a socket.** Add an Empty named `socket_muzzle.L` and snap it to the centre of the left gun barrel's front cap, using vertex snapping on the cap's vertices with the pivot at the median point. Parent it to the gun. What is its world location?
5. **Batch rename.** Select all of the Walker's parts and use Batch Rename to add the prefix `WLK_` to the object names but not the mesh names. Then undo it and explain when prefixes like this help in a large game project and when they get in the way.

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

### 3.7 Walkthrough: modeling the torso by hand

This walkthrough builds the torso exactly as the script does, so you can compare results. Every number is typed, not dragged.

1. **Shift+A > Mesh > Cube.** In the Adjust Last Operation panel set **Size** to 1 m.
2. **N** for the sidebar; in **Item > Dimensions** type 0.7, 0.6 and 0.5. Set **Location** to (0, 0, 1.32).
3. **Ctrl+A > Scale** so the dimensions move into the mesh and scale reads 1.
4. **Tab** into Edit Mode, **3** for face select, **Numpad 1** for the front view, and click the face facing you (it faces −Y).
5. **I**, type **0.08**, **Enter**: an inset leaves a frame 8 cm wide.
6. **G Y 0.04 Enter** pushes the window in by 4 cm. (Typing Y after G locks to the global Y axis; positive Y is *away* from the front view, so the face moves inward.)
7. **Tab** back. In the Outliner, double-click and rename the object to `Torso`.

Check the result: Overlays > Statistics should show 12 vertices and 10 faces for the torso, matching the script's output.

### 3.8 Hard-surface modeling: two schools

Hard-surface means machines, weapons, vehicles and buildings: flat panels and crisp edges. There are two ways to make the edges look right.

**Support loops** are extra edge loops placed close to a hard edge, so that a Subdivision Surface modifier keeps that edge tight instead of rounding it into a blob. This is the classic film and high-poly workflow. It gives perfect, smooth results for baking sources, but it multiplies the polygon count and makes the mesh harder to edit.

**Bevel plus weighted normals**, which this book uses for the game mesh, keeps the model low-poly: a narrow bevel of one to three segments on hard edges, then a Weighted Normal modifier to fix the shading. It is what most modern game studios use for mid-poly hard-surface props, because it needs no high-poly bake for the edge highlight at all.

Many teams combine them: a support-loop or bevelled high-poly mesh for baking a normal map, and a low-poly game mesh that receives it (chapter 8). Choose per asset: small background props get bevel plus weighted normals alone; hero assets that the camera sees close up often get both.

### 3.9 Proportional editing, spin and screw

**Proportional editing** (**O**, or the circle icon) makes a transform affect nearby vertices too, fading with distance. Scroll while transforming to change the radius. It is how you bend a cable, dent a panel or shape terrain without moving vertices one at a time. The falloff menu offers smooth, sharp, linear, constant and random curves.

**Spin** (in Edit Mode, the toolbar's Spin tool) sweeps the selected profile around the 3D cursor, like a lathe: draw half the outline of a barrel, a wheel hub or a bottle and spin it 360 degrees. **Screw** (a modifier, and a tool) spins and moves along the axis at the same time, for springs, threads and spiral stairs. Both produce clean quad rings that unwrap easily.

### 3.10 Pro tips for modeling

1. **Work in orthographic views for alignment** (Numpad 5) and switch back to perspective to judge the shape.
2. **Toggle X-ray (Alt+Z) before box selecting** if you want back faces too.
3. **Use Alt+M (Split) and P (Separate)** to break off a part you want to model separately, and Ctrl+J to join it back later.
4. **Merge by Distance after every boolean or mirror apply** (M > By Distance) to weld duplicated vertices.
5. **Check normals often** with Face Orientation. Red faces will render dark or vanish with back-face culling in the engine.
6. **Save iterations** (`walker_003.blend`): the `+` button beside the file name in the Save As dialog increments the number for you.

### Exercises

1. **Recessed vents.** On a 1 m cube, make three horizontal vent slots on one side using only inset, extrude and loop cut. Keep the final mesh under 60 faces. Describe the order of operations you used.
2. **A bmesh barrel.** Write a function `barrel(radius, height, segments, bands)` that builds a cylinder with `bands` raised hoops around it, using `bmesh.ops.create_cone`, `bmesh.ops.inset_region` and translation along face normals. Print the face count for 12 segments and 2 bands.
3. **Find by normal.** Extend `face_facing` into `faces_facing(bm, direction, tolerance)` that returns every face within `tolerance` of the direction. Use it to select the whole top of the Walker's foot after the toe bevel, and explain why the single-face version would miss some of it.
4. **Torso by hand.** Follow the walkthrough in 3.7, then compare your torso with the script's by checking the vertex positions in the sidebar. Where would a dragged, untyped move have left you off by a few millimetres, and why would that matter for snapping later parts to it?
5. **Spin a wheel hub.** In the front view, draw the half-profile of a wheel hub with about eight vertices (a rim, a dish and a centre boss) and spin it 360 degrees with 16 steps around the Y axis. Remove the doubled vertices along the seam. How many faces does the hub have?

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
    ob.data.shade_smooth()                   # smooth shading; normals fixed below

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

### 4.7 Booleans for hard-surface cut-outs

A **Boolean** modifier cuts one mesh with another (Difference), merges them (Union) or keeps their overlap (Intersect). Hatches, vents, sockets and recesses are much faster to make this way than by hand, as long as you clean up afterward. The workflow:

1. Model the cutter: a cylinder for a round hatch, a box for a slot.
2. Set the cutter's **Display As** to Wire and turn off its render visibility, so it does not show or export.
3. Add a Boolean modifier to the target, operation **Difference**, object the cutter.
4. Move and scale the cutter until the cut is right; it updates live.
5. Apply the modifier, delete or hide the cutter, and clean the result.

The script below cuts a 24-sided round hatch into a panel, compares the three solvers, applies the result and cleans it:

```python
# file: boolean_hatch.py
"""Chapter 4: cut a round hatch into a panel with a Boolean, then clean the result."""
import bmesh
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# A panel to cut into, with its scale applied, and a cylinder as the cutter.
bpy.ops.mesh.primitive_cube_add(size=1)
panel = bpy.context.active_object
panel.name = "Panel"
panel.scale = (0.7, 0.6, 0.1)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.06, location=(0, 0, 0.05))
cutter = bpy.context.active_object
cutter.name = "HatchCutter"
cutter.display_type = "WIRE"                 # how cutters are usually shown
cutter.hide_render = True

def faces(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    result = (len(me.polygons), sum(1 for p in me.polygons if len(p.vertices) > 4))
    ev.to_mesh_clear()
    return result

boolean = panel.modifiers.new("Hatch", "BOOLEAN")
boolean.operation = "DIFFERENCE"
boolean.object = cutter
for solver in ("FLOAT", "EXACT", "MANIFOLD"):
    boolean.solver = solver
    n, ngons = faces(panel)
    print(f"{solver:8s} solver: {n:3d} faces, {ngons} n-gons")

# Keep Exact, apply, then tidy: the cut leaves a big n-gon around the hole.
boolean.solver = "EXACT"
bpy.context.view_layer.objects.active = panel
bpy.ops.object.modifier_apply(modifier="Hatch")
bm = bmesh.new()
bm.from_mesh(panel.data)
ngons = [f for f in bm.faces if len(f.verts) > 4]
print("after apply:", len(bm.faces), "faces,", len(ngons), "n-gons, biggest has",
      max(len(f.verts) for f in ngons), "sides")
# Connect each n-gon's vertices into quads and triangles that follow the hole.
bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=0.7,
                         angle_shape_threshold=0.7)
bm.to_mesh(panel.data)
quads = sum(1 for f in bm.faces if len(f.verts) == 4)
tris = sum(1 for f in bm.faces if len(f.verts) == 3)
print(f"after cleanup: {len(bm.faces)} faces ({quads} quads, {tris} triangles), "
      f"{sum(1 for f in bm.faces if len(f.verts) > 4)} n-gons")
bm.free()
bpy.data.objects.remove(cutter)
```

Output:

```text
FLOAT    solver:  32 faces, 3 n-gons
EXACT    solver:  32 faces, 3 n-gons
MANIFOLD solver:  32 faces, 3 n-gons
after apply: 32 faces, 3 n-gons, biggest has 24 sides
after cleanup: 78 faces (30 quads, 48 triangles), 0 n-gons
```

All three solvers agree on a simple cut like this. They differ on hard cases: **Exact** handles overlapping and coplanar faces correctly and is the safe default; **Manifold**, added in Blender 4.5, is much faster and robust but needs closed, manifold inputs; **Float** is the old fast solver, renamed from Fast in Blender 5.0, which can fail on coplanar faces.

The important line is "biggest has 24 sides". Booleans leave large n-gons around the cut, which shade badly once the face is bevelled or deformed. The script triangulates them and then joins triangle pairs back into quads where the shape allows, leaving 78 faces with no n-gons. By hand, the same cleanup is **Face > Triangulate Faces** (Ctrl+T) followed by **Face > Tris to Quads** (Alt+J), or cutting the n-gon into quads with the Knife tool.

### 4.8 Bevel weights and harden normals

The Bevel modifier's **Limit Method** decides which edges get bevelled:

| Limit method | Bevels | Use |
| --- | --- | --- |
| None | Every edge | Simple shapes |
| Angle | Edges sharper than the angle | Most hard-surface models; the Walker uses it |
| Weight | Edges with a bevel weight | Full control: mark exactly which edges round |
| Vertex Group | Vertices in a group | Bevelling only one region |

To set **bevel weights** by hand, select edges in Edit Mode and use **Edge > Edge Bevel Weight**, or type a value in the sidebar's **Item > Edges Data > Bevel Weight** field. Since Blender 4.0, bevel weight is a mesh attribute named `bevel_weight_edge`, which you can also read and write from Python.

The Bevel modifier's own **Harden Normals** option does a similar job to the Weighted Normal modifier for the bevel faces it creates. Use one or the other: Harden Normals when only bevels need fixing, Weighted Normal when the whole mesh does.

### 4.9 Modifier stack recipes

| Asset | Stack, top to bottom |
| --- | --- |
| Symmetric hard-surface prop | Mirror (Merge, Clipping) > Bevel (Angle) > Weighted Normal |
| Panel with cut-outs | Boolean (one per cutter) > Bevel > Weighted Normal; apply booleans before export |
| Fence or railing | Array (Fit Curve) > Curve (deform along a path) |
| Armour plate | Solidify > Bevel > Weighted Normal |
| High-poly baking source | Mirror > Subdivision Surface (support loops in the base) |
| Skinned character | Mirror (applied before rigging) > Armature last |

### 4.10 Common modifier mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Bevel on unapplied scale | Bevel width differs per axis | Apply scale |
| Weighted Normal not last | Shading breaks after later modifiers | Move it to the bottom |
| Mirror without Merge | Visible seam down the middle | Turn on Merge and Clipping |
| Calling an object operator with the object active but not selected | Nothing happens | Select the object too, or use the data API |
| Applying a modifier on a linked duplicate | Error: modifiers cannot be applied to multi-user data | Make the data single-user first |

That fourth row is a real bug this book's scripts had. The first version of `walker_modifiers.py` called `bpy.ops.object.shade_smooth()` with each part active but not selected. Object operators act on the *selection*, so it silently did nothing, every face stayed flat-shaded, and the Weighted Normal modifier had no smooth shading to work with. Nothing looked wrong in the output. The vertex-count check in chapter 5 caught it: the GPU vertex count equalled the corner count, which only happens when no two faces share a normal. The fix was `ob.data.shade_smooth()`, which acts on that mesh directly.

### Exercises

1. **Order matters.** Make a cube with a Mirror modifier (X axis) and a Bevel modifier. Render or screenshot it with the bevel above the mirror, then below it, with the cube's origin on one face so the mirror seam is visible. Explain the difference.
2. **A chain from one link.** Model one chain link as a torus scaled flat. Use one Array modifier with an object offset (an Empty rotated 90 degrees on the chain's axis) to make a 20-link chain in which alternate links are rotated. Then do it from Python by adding the modifier with `ob.modifiers.new`.
3. **Measure the cost.** Change the Walker's bevel segments from 2 to 1 and to 3 in `walker_modifiers.py`. Record the total evaluated face count for each. At which setting would you ship it, and why?
4. **A vent with booleans.** Cut five rectangular vent slots into a panel with one Boolean modifier, using a cutter made of five boxes joined into one object. Apply it and clean up the n-gons. Compare the face count with the Array-based vents on the Walker's torso.
5. **Bevel weights in Python.** Write a script that gives the torso's four vertical corner edges a bevel weight of 1 and every other edge 0, by finding edges whose direction is nearly vertical, then switches the Bevel modifier's limit method to Weight. Use the `bevel_weight_edge` attribute.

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

### 5.6 Why the engine counts more vertices

Blender's vertex count is not what the GPU draws. A GPU vertex carries a position, a normal and a UV coordinate together, so wherever the same position needs two different normals (a hard edge) or two different UVs (a seam), the engine must store two vertices. The script counts this exactly for the Walker:

```python
# file: engine_vertex_count.py
"""Chapter 5: why the engine's vertex count is higher than Blender's."""
import bpy

def gpu_vertex_count(me, use_normals=True, use_uvs=True):
    """A GPU vertex is a unique combination of position, normal and UV per corner."""
    uv = me.uv_layers.active.data if (use_uvs and me.uv_layers.active) else None
    normals = me.corner_normals                   # per-corner normals after smoothing
    seen = set()
    for loop in me.loops:
        key = (loop.vertex_index,
               tuple(round(c, 4) for c in normals[loop.index].vector) if use_normals else None,
               tuple(round(c, 5) for c in uv[loop.index].uv) if uv else None)
        seen.add(key)
    return len(seen)

bpy.ops.wm.open_mainfile(filepath="walker_uv.blend")
me = bpy.data.objects["Walker"].data
print("Blender vertices (positions only):", len(me.vertices))
print("+ split where normals differ:     ", gpu_vertex_count(me, use_uvs=False))
print("+ split where UVs differ:         ", gpu_vertex_count(me, use_normals=False))
print("GPU vertices (both splits):       ", gpu_vertex_count(me))
print("Corners (the upper limit):        ", len(me.loops))
```

Output:

```text
Blender vertices (positions only): 996
+ split where normals differ:      1076
+ split where UVs differ:          1680
GPU vertices (both splits):        1680
Corners (the upper limit):         3784
```

The 996 Blender vertices become 1,680 on the GPU. Hard edges alone add 80 vertices; UV seams add 684. The corner count, 3,784, is the worst case, reached when nothing is shared. Two practical lessons follow:

1. **Put seams on hard edges.** A seam on a hard edge costs nothing extra, because that edge is split for its normals anyway. Smart UV Project does this naturally, which is why the combined count equals the UV-split count here.
2. **Watch for flat shading.** A mesh whose GPU count equals its corner count is fully flat-shaded or has split normals everywhere. That is how this check caught the shading bug described in chapter 4.

When a budget says "5,000 vertices", ask whether it means Blender vertices or engine vertices. Engines report the second.

### 5.7 Collision shapes

Physics engines want convex shapes with few faces, never the render mesh. Unreal, Godot and Unity all accept convex hulls, and convex shapes are far faster to test against than arbitrary meshes. The script wraps each of the Walker's parts in a convex hull and simplifies each to about 24 triangles:

```python
# file: collision_hulls.py
"""Chapter 5: simple convex collision shapes, named for engine import."""
import bmesh
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_game.blend")
walker = bpy.data.objects["Walker"]
groups = {g.index: g.name for g in walker.vertex_groups}

# Gather the vertex positions of each bone's part...
points = {}
for v in walker.data.vertices:
    points.setdefault(groups[v.groups[0].group], []).append(v.co.copy())

# ...and wrap each part in a convex hull: the cheapest shape physics engines accept.
total = 0
for part, cos in sorted(points.items()):
    bm = bmesh.new()
    verts = [bm.verts.new(co) for co in cos]
    hull = bmesh.ops.convex_hull(bm, input=verts)
    junk = {v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(junk), context="VERTS")      # points inside the hull
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{part}-col")
    bm.to_mesh(me)
    bm.free()
    col = bpy.data.objects.new(f"{part}-col", me)   # Godot: "-col" suffix = collision
    col.display_type = "WIRE"
    bpy.context.scene.collection.objects.link(col)
    raw = len(me.polygons)
    # The bevels make the raw hull detailed; physics wants about 20-30 triangles.
    dec = col.modifiers.new("Simplify", "DECIMATE")
    dec.ratio = min(1.0, 24 / raw)
    bpy.context.view_layer.objects.active = col
    bpy.ops.object.modifier_apply(modifier="Simplify")
    total += len(col.data.polygons)
    print(f"{col.name:13s} hull {raw:3d} -> {len(col.data.polygons):3d} triangles")
print(f"All hulls: {total} triangles, against {sum(len(p.vertices) - 2 for p in walker.data.polygons)} "
      "in the render mesh")
bpy.ops.wm.save_as_mainfile(filepath="walker_collision.blend")
```

Output:

```text
foot.L-col    hull 120 ->  24 triangles
foot.R-col    hull 120 ->  24 triangles
gun.L-col     hull 248 ->  24 triangles
gun.R-col     hull 248 ->  24 triangles
head-col      hull 140 ->  24 triangles
pelvis-col    hull 108 ->  24 triangles
shin.L-col    hull 132 ->  24 triangles
shin.R-col    hull 132 ->  24 triangles
thigh.L-col   hull 108 ->  24 triangles
thigh.R-col   hull 108 ->  24 triangles
torso-col     hull 108 ->  24 triangles
All hulls: 264 triangles, against 1920 in the render mesh
```

Eleven hulls of 24 triangles cost 264 triangles in total, a seventh of the render mesh, and each is convex, which physics needs. The raw hulls had 108 to 248 triangles because they followed every bevel; physics does not need bevels. Name them for your engine: the `-col` suffix makes Godot create a collision shape on glTF import, and Unreal's FBX importer looks for meshes named `UCX_` plus the render mesh's name. Unity usually builds colliders in the editor instead, with Mesh Collider set to Convex.

For a moving, animated character, engines normally use a single capsule for movement and parent simple shapes (boxes, capsules) to bones for hit detection. The per-part hulls here suit a ragdoll or a mech whose parts can be shot off.

### 5.8 A game-ready checklist with reasons

| Check | Why | How |
| --- | --- | --- |
| Scale 1, rotation 0 | Engines and skinning expect clean transforms | Ctrl+A > All Transforms |
| Origin placed for gameplay | The engine pivots and places the asset there | Set Origin |
| Units in metres, real size | Physics, lighting and level design are in metres | Measure against a 1.8 m reference |
| Triangles within budget | Frame rate | Overlays > Statistics |
| GPU vertices reasonable | Memory and vertex shader cost | The script in 5.6 |
| No n-gons on curved or deforming faces | Unpredictable triangulation | Select > Select All by Trait > Faces by Sides |
| Manifold, no loose geometry | Baking, physics, shadows | Select All by Trait > Non Manifold, Loose Geometry |
| Normals outward and consistent | Back-face culling, lighting | Face Orientation overlay; Shift+N |
| One material where possible | Draw calls | Material slots |
| Collision shapes named | Physics | Engine naming rules |

### Exercises

1. **Your own audit.** Add two checks to `audit()`: the number of faces with an area below 1 square millimetre (degenerate faces), and the number of materials. Run it on the Walker and on a fresh UV sphere.
2. **Triangulate the caps.** Write a script that opens `walker_game.blend`, triangulates only faces with more than four vertices using `bmesh.ops.triangulate` with the BEAUTY method, and prints the n-gon and triangle counts before and after. Why does the triangle count not change?
3. **Planar LOD.** Replace the Collapse decimation in the script with the Planar mode (`decimate_type = "DISSOLVE"`) at an angle limit of 5 degrees. Compare the triangle counts and describe where each method removes geometry.
4. **Count GPU vertices.** Run the 5.6 script on a UV sphere with 32 segments, first flat-shaded and then smooth-shaded, both after a Smart UV Project. Explain each number.
5. **Box colliders.** Replace the convex hulls with oriented bounding boxes: for each part, the eight corners of its bounding box (`ob.bound_box` after separating the part, or the min and max of its vertex coordinates). Compare the triangle count and describe a case where a box is a worse fit than a hull.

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

### 6.6 Walkthrough: seams by hand on the torso

Smart UV Project is fine for the Walker, but you should be able to place seams yourself, because hand-placed seams give fewer, larger islands, which means fewer visible texture breaks and better packing.

1. Select the torso alone and **Tab** into Edit Mode, **2** for edge select.
2. **Alt+click** an edge of the loop that runs around the back of the torso, where the player rarely looks. Mark it: **Ctrl+E > Mark Seam**.
3. Mark the four edges around the window recess so the recess becomes its own island; it may get a different texture treatment.
4. Mark one vertical edge at a back corner so the sides can unfold into one strip.
5. Select all (**A**) and **U > Unwrap** with method **Angle Based**.
6. In the UV Editor, press **L** over each island to select it and arrange them; **Ctrl+P** packs them automatically.

Turn on **UV Sync Selection** (the arrows icon in the UV Editor header) when you want selecting in the UV Editor and the viewport to be the same selection.

### 6.7 Checking UVs with a checker texture

A **checker texture** shows distortion and density at a glance: squares should look square, all the same size, across the whole model. Blender can generate one (**Image > New**, Generated Type **UV Grid** or **Color Grid**), and the script below makes one in code, puts it on the Walker, and computes how big each square should look:

```python
# file: uv_checker.py
"""Chapter 6: generate a UV checker texture and put it on the Walker."""
import numpy as np
import bpy

SIZE, CELLS = 1024, 16
bpy.ops.wm.open_mainfile(filepath="walker_uv.blend")
walker = bpy.data.objects["Walker"]
bpy.data.objects.remove(bpy.data.objects["Walker_LOD1"])     # only LOD0 here

# A checker of light and dark squares, tinted by quadrant so rotation shows too.
y, x = np.mgrid[0:SIZE, 0:SIZE]
check = ((x // (SIZE // CELLS)) + (y // (SIZE // CELLS))) % 2
tint = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
tint[(x < SIZE // 2) & (y < SIZE // 2)] = (0.9, 0.3, 0.3)     # bottom left: red
tint[(x >= SIZE // 2) & (y < SIZE // 2)] = (0.3, 0.8, 0.3)    # bottom right: green
tint[(x < SIZE // 2) & (y >= SIZE // 2)] = (0.3, 0.4, 0.9)    # top left: blue
tint[(x >= SIZE // 2) & (y >= SIZE // 2)] = (0.9, 0.8, 0.3)   # top right: yellow
rgb = tint * (0.45 + 0.55 * check[..., None])
pixels = np.concatenate([rgb, np.ones((SIZE, SIZE, 1), np.float32)], axis=2)
img = bpy.data.images.new("UV_Checker", SIZE, SIZE)
img.pixels.foreach_set(pixels.astype(np.float32).ravel())   # float32, not float64
img.filepath_raw = "textures/UV_Checker.png"
img.file_format = "PNG"
img.save()

mat = bpy.data.materials.new("Checker")
nodes, links = mat.node_tree.nodes, mat.node_tree.links
tex = nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"                    # crisp squares, no blur
links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
walker.data.materials.clear()
walker.data.materials.append(mat)
cell_cm = 100 * (SIZE / CELLS) / 352.1             # chapter 6 density: 352.1 px/m
print(f"UV_Checker.png {SIZE}x{SIZE}, {CELLS}x{CELLS} squares of {SIZE // CELLS} px")
print(f"At 352.1 px/m each square should look {cell_cm:.1f} cm wide everywhere on the Walker")
bpy.ops.wm.save_as_mainfile(filepath="walker_checker.blend")
```

Output:

```text
UV_Checker.png 1024x1024, 16x16 squares of 64 px
At 352.1 px/m each square should look 18.2 cm wide everywhere on the Walker
```

![The Walker with the generated checker texture. The squares are the same size on the torso, legs and guns because Average Islands Scale equalised the texel density. Each quarter of the texture has its own tint, so rotated or flipped islands are easy to spot.](images/blender/fig_uv_checker.png)

Read a checker render like this:

1. **Squares of different sizes** on different parts mean uneven texel density.
2. **Rectangles or diamonds** mean stretching.
3. **A sudden change of tint across a face** means an island boundary in a visible place.
4. **Mirror-image checker patterns** on the two legs here are expected: the legs were mirrored, so their islands are mirror images too.

The Image Texture node's **Interpolation** is set to Closest, which shows crisp squares instead of blurring them, so seams and stretching are easy to see.

### 6.8 More UV tools

| Tool | Where | Use |
| --- | --- | --- |
| Pin (P) and Live Unwrap | UV Editor; UV menu | Pin some UVs, then re-unwrap the rest around them |
| Straighten, Align (Shift+W) | UV menu | Line up a strip of UVs for tiling textures |
| Follow Active Quads | U menu | Unwrap a grid-like strip so it follows the active quad's shape; good for belts, pipes and trim |
| Rip (V) | UV Editor | Split UVs without marking a seam in 3D |
| Island margin and rotation | Pack Islands options | Tighter packing; rotation off for textures with a direction |
| UV Squares, UVPackmaster | Third-party add-ons | Faster or tighter packing for large projects |

### 6.9 Common UV mistakes

| Mistake | Symptom in the engine | Fix |
| --- | --- | --- |
| Overlapping islands not meant to overlap | Baked shadows appear in two places | Select > Select Overlap in the UV Editor; repack |
| Islands touching the edge of the square | Bleeding at a distance | Pack with a margin |
| Different texel density | Some parts blurry, some sharp | Average Islands Scale, or scale important parts up on purpose |
| Seams across a visible flat area | A line through the texture | Move seams to hard edges or hidden areas |
| Two UV maps, wrong one active | Textures scrambled | Object Data > UV Maps: check which is active for render (the camera icon) |

### Exercises

1. **Manual seams.** Make a cylinder with 16 sides, mark seams by hand, and unwrap it so that the side is one rectangular island and each cap is a circle. Check the stretch display. Then unwrap the same cylinder with Smart UV Project and compare the number of islands.
2. **Pick a texture size.** The Walker has 5.477 m² of surface and its UVs use 64.8% of the square. Write a function that returns the smallest power-of-two texture size giving at least a target density, and print the answer for 256, 512 and 1,024 px/m.
3. **Mirrored UVs.** Change the chapter 5 script so the UVs are unwrapped before the Mirror modifier is applied, with the modifier's **Mirror U** option off. What happens to the right side's islands, what does that do to the texel density, and what would go wrong if you then baked ambient occlusion?
4. **Checker inspection.** Apply the checker to a cylinder unwrapped with a single seam and Angle Based Unwrap, and to the same cylinder after Smart UV Project. Render both and list every difference you see on the checker.
5. **Follow Active Quads.** Model a 2 m long, 8-sided pipe with 20 segments along its length. Unwrap it with one seam and Follow Active Quads so it becomes one straight strip, and scale it so a tiling texture repeats every 0.5 m along the pipe.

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

### 7.7 Reference values for common materials

These approximate values give believable starting points. Colours are linear base colour as you would type them into the Principled BSDF; roughness and metallic are what you would bake or paint.

| Material | Base colour (linear RGB) | Metallic | Roughness |
| --- | --- | --- | --- |
| Charcoal, very dark rubber | 0.02 to 0.04 | 0 | 0.8 to 0.95 |
| Concrete | 0.2 to 0.35 | 0 | 0.8 to 0.95 |
| Painted metal, satin | Paint colour | 0 | 0.4 to 0.6 |
| Plastic, glossy | Plastic colour | 0 | 0.1 to 0.3 |
| Wood, unfinished | (0.25, 0.15, 0.08) | 0 | 0.6 to 0.8 |
| Snow, white paper | 0.8 to 0.9 | 0 | 0.7 to 0.9 |
| Steel, brushed | (0.56, 0.57, 0.58) | 1 | 0.3 to 0.5 |
| Aluminium | (0.91, 0.92, 0.92) | 1 | 0.2 to 0.4 |
| Copper | (0.95, 0.64, 0.54) | 1 | 0.2 to 0.4 |
| Gold | (1.0, 0.77, 0.34) | 1 | 0.1 to 0.3 |
| Rust | (0.25, 0.08, 0.03) | 0 | 0.85 to 0.95 |

For metals, the base colour *is* the reflection colour, which is why metals are bright. A dark grey metal reads as a dark, dirty metal, not as a dark non-metal. If you want a dark material that is not shiny, make it non-metallic with high roughness.

### 7.8 Transparency and glass in game engines

Transparent surfaces are expensive and fiddly in real time, so engines offer three modes, which glTF records as the material's alpha mode:

| Mode | How it works | Use | Cost |
| --- | --- | --- | --- |
| Opaque | Ignore alpha | Everything solid | Cheapest |
| Alpha clip (Mask) | Each pixel is fully visible or fully hidden at a threshold | Foliage cards, fences, chain-link, decals with hard edges | Cheap, sorts correctly |
| Alpha blend | Pixels mix with what is behind | Glass, smoke, holograms | Costly; sorting problems where transparent surfaces overlap |

In Blender, the glTF exporter decides the mode from how alpha reaches the Principled BSDF: a straight connection gives Blend, and a **Math > Round** or **Greater Than** node before the Alpha input gives Mask. The Walker's glass is opaque with a dark base colour, a low roughness and emission, which reads as glass at game distances at no transparency cost. Use real transparency only where the player must see through.

### 7.9 Reusing materials with node groups

When several materials share a setup, such as the paint-wear mask, put it in a **node group**: select the nodes and press **Ctrl+G**. The group appears as one node with the inputs and outputs you expose, and every material using it updates when you edit the group. **Tab** enters and leaves a group. Node groups can be appended from another file and marked as assets for the Asset Browser, so a studio can keep a library of standard surfaces.

### 7.10 Common material mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Data maps left as sRGB | Roughness and normals look wrong | Set Non-Color |
| Normal map plugged straight into Normal | Strange lighting | Put a Normal Map node between |
| Metallic in between 0 and 1 everywhere | Plasticky, unrealistic metal | Use 0 or 1, with greys only at transitions |
| Pure black or white base colour | Dead, unrealistic surface | Stay within about 0.02 to 0.9 |
| Procedural nodes expected in the engine | Material exports as a flat colour | Bake to textures (chapter 8) |
| Many materials on one asset | Many draw calls | Merge materials; use one texture set |

### Exercises

1. **Rust instead of paint.** Copy Walker_Paint and change it to rusty iron: a Voronoi or Noise mask for rust patches, rust colour around (0.25, 0.08, 0.03), rust roughness 0.9 and non-metallic, iron roughness 0.45 and metallic.
2. **Read a node tree.** Write a function that prints a material's node tree as a list of links in the form `Noise Texture.Fac -> Color Ramp.Fac`. Run it on Walker_Paint. How would you use it to compare two materials in a code review?
3. **Colour-space bug hunt.** Load any image into an Image Texture node twice, once as sRGB and once as Non-Color, and plug each into Roughness on two spheres. Render both and explain the difference you see. Then write a script that warns about every image plugged into Roughness, Metallic or a Normal Map node whose colour space is not Non-Color.
4. **Real-world values.** Make three spheres with materials for gold, rubber and concrete using the reference table. Render them under one area light and check that the gold reflects coloured highlights while the rubber does not.
5. **A wear node group.** Turn the Noise, Color Ramp and Map Range part of Walker_Paint into a node group named `Wear Mask` with inputs Scale and Amount and outputs Mask and Roughness. Use it in a second material for a different colour of mech.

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
Walker_BaseColor  mean RGB (0.55, 0.36, 0.16)   265.4 KB
Walker_Roughness  mean RGB (0.60, 0.60, 0.60)    41.3 KB
Walker_Metallic   mean RGB (0.01, 0.03, 0.03)    41.6 KB
Walker_AO         mean RGB (0.64, 0.64, 0.64)   189.0 KB
Walker_Normal     mean RGB (0.50, 0.50, 0.96)   181.4 KB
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

### 8.7 Walkthrough: baking a normal map by hand

The script's normal bake, done in the interface:

1. Duplicate the Walker (**Shift+D**, right-click to cancel the move), name it `Walker_High`, and add a **Subdivision Surface** modifier at level 2.
2. Select the low-poly Walker. In the Shader Editor add an **Image Texture** node, click **New**, name the image `Walker_Normal`, 512 × 512, untick Alpha, and set its colour space to **Non-Color**. Leave the node selected (active).
3. In the Outliner, click `Walker_High`, then **Ctrl+click** the Walker so the low poly is active and both are selected.
4. **Render Properties**: engine **Cycles**. Open the **Bake** panel: Bake Type **Normal**, Space **Tangent**, tick **Selected to Active**, **Extrusion** 0.02 m, Margin 8 px.
5. Click **Bake**. When it finishes, the image shows in the Image Editor; **Image > Save As**.
6. Hide or delete `Walker_High`.

![The baked tangent-space normal map of the Walker (shown at 384 px). Flat areas are the neutral light blue (0.5, 0.5, 1.0); the coloured fringes along island edges are where the subdivided high-poly copy rounds the corners.](images/blender/fig_normal_map.png)

### 8.8 Cages, extrusion and ray distance

When baking from high to low, Cycles shoots rays from the low-poly surface to find the high-poly surface. **Extrusion** first pushes the start points outward along the normals, so rays start outside the high poly and travel inward. Too little extrusion and rays start inside the high poly, giving holes or black texels; too much and rays hit the wrong part of the model, such as a leg picking up the detail of the other leg.

For difficult shapes, model a **cage**: a copy of the low poly, inflated so it encloses the high poly everywhere, chosen in the Bake panel's **Cage Object** field. **Max Ray Distance** limits how far rays travel, which stops them reaching across gaps. A common trick for multi-part models like the Walker is an **exploded bake**: move the parts apart before baking (or bake each part separately) so no ray can hit a neighbour, then move them back. Chapter 17 bakes a sculpted boulder and checks for missed texels.

### 8.9 A bake checklist

1. Low poly: final topology, triangulated or with predictable triangulation, UVs with margins, smooth shading or weighted normals.
2. High poly: same position, enclosing or matching the low poly's surface, no gaps the rays could miss.
3. Every material on the low poly has an active Image Texture node with the target image; data maps Non-Color.
4. Engine Cycles; sensible samples (1 for normals, 32 to 128 for AO); margin set.
5. After baking: save the images, look at them, apply them to the material and check in Material Preview.

### Exercises

1. **A packed ORM texture.** Many engines want ambient occlusion, roughness and metallic packed into one image's red, green and blue channels (an ORM map). Write NumPy code that reads `Walker_AO`, `Walker_Roughness` and `Walker_Metallic` and writes `Walker_ORM.png`. Which glTF texture would you plug it into, and which channels would glTF read?
2. **Bake lighting.** Bake a Combined pass of the Walker lit by the chapter 11 lights into a new image, then display it on an emission-only material. When is baked lighting worth doing for a game, and what does it cost?
3. **Resolution test.** Rerun the bake at 256, 512 and 1,024 pixels. Record the bake time and file sizes, and look at the base colour at each size in the viewport from 3 m away. Which would you ship for a web game, and why?
4. **Exploded bake.** Move the Walker's legs 1 m apart from the body in a copy of the file, bake ambient occlusion, and compare with the unexploded bake. Which parts of the AO change, and which version would you ship?
5. **Missed texels.** Write a NumPy check that reports the percentage of near-black texels inside UV islands of a normal map (use the AO bake to find which texels are inside islands). Run it on bakes with extrusion 0, 0.02 and 0.05 m.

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

### 9.6 Walkthrough: weight painting

Weight painting matters as soon as a mesh must bend smoothly: a character's elbow, a hose or a tail. The workflow:

1. Select the armature, then the mesh (so the mesh is active and the armature selected), and switch to **Weight Paint** mode (Ctrl+Tab cycles modes).
2. **Ctrl+click** a bone to make its vertex group active. The mesh shows that group's weights: red is 1, blue is 0.
3. Paint with the **Draw** brush. In the Tool settings set **Weight**, **Radius** (F) and **Strength** (Shift+F). **Ctrl** while painting subtracts.
4. Use the **Blur** brush to smooth transitions and the **Gradient** tool in the toolbar for long, even falloffs.
5. Pose the bone in Pose Mode while painting (with the armature selected you can rotate bones directly) and check the deformation as you go.
6. Finish with **Weights > Normalize All** and **Weights > Limit Total** (4) so the mesh meets engine limits.

Turn on **Auto Normalize** in the Options so painting one group adjusts the others to keep each vertex's sum at 1. Turn on **X Mirror** for symmetric characters so the `.L` and `.R` groups get painted together.

### 9.7 Bone collections, roll and naming for engines

Since Blender 4.0, bones are organised in **bone collections** instead of the old 32 layers. Use them to show and hide groups of bones while animating: `Deform`, `Controls`, `IK`. In the Armature properties, bone collections can be hidden, made unselectable or shown only in certain modes.

**Bone roll** is the rotation of a bone around its own length. It decides which way "rotate on X" bends a joint. Keep roll consistent, for example all leg bones rolled so their X axis points sideways, so that knees and elbows bend around the same local axis. **Armature > Bone Roll > Recalculate** (Shift+N in Edit Mode) sets roll from a chosen axis.

Engines with humanoid retargeting map your bones to their own skeleton. Unity's Humanoid avatar and Unreal's IK Retargeter can usually guess the mapping from common names such as `hips`, `spine`, `upper_arm.L`, `thigh.L`; Rigify's deform bones (prefixed `DEF-`) map with a little manual help. Keep names simple and consistent, and you save that work for every character.

### 9.8 Rigify in practice

For a humanoid, Rigify saves days:

1. Enable **Rigify** in Preferences > Add-ons (it is bundled).
2. **Shift+A > Armature > Human (Meta-Rig)**. Scale it to your character's size and, in Edit Mode, move the meta-rig's joints to match the character's shoulders, elbows, knees and so on.
3. In the Armature properties, Rigify panel, click **Generate Rig**. Rigify builds a full control rig with FK/IK switches, foot rolls and widgets, plus a separate set of `DEF-` deform bones.
4. Bind the mesh to the generated rig with automatic weights and fix the weights by painting.
5. For export, export only the deform bones. Many studios use a small add-on or script to create a clean game skeleton from the `DEF-` bones.

### 9.9 Common rigging mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Unapplied scale on the armature or mesh | Mesh explodes or shrinks when posed in the engine | Apply scale to both before binding |
| Wrong pole angle | Knee twists sideways at rest | Measure drift; adjust the pole angle |
| Straight IK chain | IK bends the wrong way or flips | Pre-bend the rest pose slightly |
| Control bones exported | Extra bones in the engine | Turn off Deform; export deform bones only |
| More than four influences | Engine drops weights, mesh jitters | Limit Total, Normalize All |
| Mesh not parented, only modifier | Mesh stays behind when the rig object moves | Parent the mesh to the armature too |

### Exercises

1. **Automatic weights on a soft mesh.** Make a cylinder 2 m tall with 20 loop cuts, add a three-bone chain inside it, and bind it with automatic weights. Bend the middle bone 60 degrees and inspect the deformation. Then bind the Walker the same way and describe why automatic weights are wrong for it.
2. **Find the pole angle by script.** Write a function that tries pole angles of −180° to 180° in steps of 15°, measures the rest-pose drift for each, and returns the best. Run it on a copy of the Walker rig with the knee_pole moved to the side, at (0.9, 0, 0.52).
3. **A head that aims.** Add a control bone `look_target` 2 m in front of the Walker at head height, and a **Damped Track** constraint on the `head` bone so the sensor always points at it. Move the target and check that the export in chapter 12 still contains only the eleven deforming bones.
4. **A soft hose.** Model a 1 m tube with 16 segments, rig it with four bones in a chain, bind it with automatic weights, and smooth the weights with the Blur brush so it bends evenly. Compare a bend of 90 degrees before and after smoothing.
5. **Bone collections in Python.** Write a script that creates bone collections `Deform` and `Controls` on the Walker rig and assigns each bone to one of them according to `use_deform`. Then hide `Controls` and confirm only the eleven deforming bones are visible.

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

### 10.8 Walkthrough: the Graph Editor

The Graph Editor is where animation goes from "moving" to "feeling right".

1. Select the rig, enter Pose Mode, select `foot_ik.L`, and open a **Graph Editor** (in the Animation workspace, change the Dope Sheet to it, or Ctrl+Tab in the Dope Sheet).
2. In the channel list on the left, click the `Z Location` channel only. **Home** frames its curve.
3. Select a key and press **V** for the handle type menu (Auto Clamped, Vector, Aligned, Free) or **T** for interpolation.
4. With **Shift+E** add a cyclic extrapolation, the same as the Cycles modifier the script adds.
5. Use the **View > Only Selected Keyframes Handles** option to reduce clutter, and **N** for the sidebar, which shows the exact frame and value of the active key and its F-curve modifiers.

The **Dope Sheet** is the right place for timing: **G** moves keys, **S** scales their timing around the current frame, and **Shift+D** duplicates them. The Graph Editor is the right place for spacing and easing.

![The walk cycle's four key poses, rendered from the side by the script in 10.9: contact, passing, contact and passing (frames 1, 7, 13 and 19). The near leg is the left one; the pelvis is lowest at the contacts.](images/blender/fig_walk_sheet.png)

### 10.9 A contact sheet from Python

A **contact sheet** puts key poses side by side so you can review timing and silhouettes at a glance, and share them with a team. This script renders the walk's four key frames from the side and tiles them into one image with NumPy:

```python
# file: contact_sheet.py
"""Chapter 10: render the walk's key poses and tile them into one contact sheet."""
import os
import numpy as np
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_render.blend")
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 320, 360
scene.render.resolution_percentage = 100
scene.cycles.samples = 16
cam = scene.camera
cam.location = (3.4, 0.0, 1.0)                   # side view: the stride reads best
os.makedirs("renders", exist_ok=True)

FRAMES = (1, 7, 13, 19)                          # contact, passing, contact, passing
tiles = []
for frame in FRAMES:
    scene.frame_set(frame)
    path = os.path.abspath(f"renders/walk_{frame:02d}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    tiles.append(px.reshape(img.size[1], img.size[0], 4))

sheet = np.concatenate(tiles, axis=1)            # side by side, left to right
h, w = sheet.shape[:2]
out = bpy.data.images.new("WalkSheet", w, h)
out.pixels.foreach_set(sheet.ravel())
out.filepath_raw = "renders/walk_contact_sheet.png"
out.file_format = "PNG"
out.save()
print(f"Contact sheet {w}x{h} from frames {FRAMES}")
```

Output:

```text
Contact sheet 1280x360 from frames (1, 7, 13, 19)
```

### 10.10 Animation principles for game characters

The classic principles of animation apply to games, with a twist: game animation must respond instantly to input and loop or blend cleanly.

| Principle | In the Walker's walk | In games generally |
| --- | --- | --- |
| Weight | The pelvis drops at each contact | Heavier characters drop further and recover slower |
| Timing | One second per cycle | Faster cycles read as lighter, smaller or more energetic |
| Overlap and follow-through | The guns could lag the torso by a frame or two | Antennas, cables and cloth add life cheaply |
| Anticipation | None in a loop | Keep it short in attacks so input still feels responsive |
| Arcs | Feet lift in an arc during the swing | Arcs read as natural; straight lines read as mechanical (which may suit a mech) |

Keep game clips short, start and end in poses that blend well with neighbours, and match the movement speed in code to the stride, as section 10.4 explains.

### 10.11 Common animation mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Loop's last key differs from the first | A pop every cycle | Add a closing key one cycle later equal to the first |
| Both first and last frame exported in a loop | A one-frame hitch | Set the action's frame range to end one frame before the closing key, as the Walker does (1 to 24 with the closing key at 25) |
| IK target out of reach | Foot lifts or slides | Lower the pelvis or shorten the stride |
| Keys on control bones only, export without sampling | Legs do not move in the engine | Export with sampling on, or bake the action |
| Different speed in game and animation | Foot skating | Match the game speed to stride ÷ stance time |

### Exercises

1. **A run from the walk.** Write a script that copies the Walk action as Run and squeezes its keys into a 16-frame cycle by scaling the frame of every key and handle around frame 1. Sample the left ankle at frames 1, 5, 9, 13 and 17 to check that the loop still closes. What else would make it read as a run rather than a fast walk?
2. **Root motion.** Change the walk so the `root` bone moves forward 0.8 m over the 24 frames and the planted feet stay still in world space. What must the game do differently with a root-motion clip compared with an in-place one?
3. **Gun recoil layer.** Make a 6-frame action `Fire` that kicks `gun.L` back 5 cm and returns, and add it on an NLA track above Walk with **Add** blending. Play both together. How would you play the same thing in an engine?
4. **Overlap on the guns.** Add a follow-through to the Walk: key `gun.L` and `gun.R` rotating 2 degrees on X, one frame after each pelvis drop. Render a new contact sheet and describe the difference.
5. **Graph Editor drill.** In the Graph Editor, change the swing foot's lift so it rises quickly and lowers slowly, using handles only. Then do the same in Python by setting `handle_left` and `handle_right` on the swing key of the `Z Location` F-curve.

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
Rendered 480x360, 64 samples, denoised, in 7.2 s -> renders/walker_frame07.png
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

### 11.7 Walkthrough: lighting with an HDRI

An HDRI (high dynamic range image) of a real place lights the scene from every direction and gives metals something to reflect. Free HDRIs are available from Poly Haven under the CC0 licence.

1. **World Properties > Surface**: click the yellow dot beside **Color** and choose **Environment Texture**.
2. Click **Open** and choose an `.hdr` or `.exr` file.
3. Set **Strength** to taste, usually 0.5 to 1.5.
4. To rotate the lighting, in the Shader Editor (switch its type from Object to **World**) add **Texture Coordinate > Generated** and a **Mapping** node in front of the Environment Texture, and change the Mapping's Z rotation.
5. To light with the HDRI but show a plain background, in **Render Properties > Film** tick **Transparent**, then composite a background later, or use a **Light Path > Is Camera Ray** mix in the world shader.

Combine an HDRI for ambient light and reflections with one area light as a key, and you have a quick, flattering setup for any asset.

### 11.8 Render passes and the compositor

Each render can produce **passes**: separate images of diffuse colour, shadows, ambient occlusion, normals, emission and more, chosen in **View Layer Properties > Passes**. The **compositor** combines and adjusts them with nodes after rendering, for glare on emissive parts, colour grading, a vignette or a transparent background for icons.

In Blender 5.0 the compositor's node tree moved: it is now a node group assigned to `scene.compositing_node_group`, not `scene.node_tree`, which was removed. Scripts that build compositor setups from older tutorials need updating. In the interface, open the **Compositing** workspace and click **New** to create the tree.

### 11.9 Sprite sheets

The eight-direction sprite exercise (solution in Appendix A) renders the Walker with an orthographic camera parented to a pivot that turns 45 degrees between renders. The frames tile into a sheet for a 2D game:

![Eight-direction sprites of the Walker at 128 px, rendered by the solution to exercise 11.2 and tiled with ImageMagick's montage command. An orthographic camera keeps the size identical in every direction.](images/blender/fig_sprites.png)

For animated sprites, render every frame of each action from each direction and tile them in a grid, rows for directions and columns for frames, which is the layout most 2D engines' sprite tools expect.

### 11.10 Common rendering mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| No camera set as active | "No camera found in scene" | Scene Properties > Camera, or Ctrl+Numpad 0 on a camera |
| Light far too weak or strong | Black or blown-out render | Area light watts scale with distance squared; try 100 to 1,000 W at 3 to 5 m |
| Noise in Cycles | Grain in shadows | More samples, or denoising |
| Colours differ from the engine | Washed out or too contrasty | Match view transforms (AgX, Standard, ACES) |
| Render writes nothing | Output path missing, or not rendered with write_still | Set `render.filepath`; F12 then Image > Save, or use the animation render |

### Exercises

1. **Turntable.** Parent the camera to the Empty `CamTarget`, keyframe the Empty's Z rotation from 0 to 360 degrees over 96 frames with linear interpolation, and render the animation at 25% resolution to a PNG sequence. Which property makes the render write a sequence instead of one still?
2. **Eight-direction sprites.** Write a script that renders the Walker at frame 1 from eight directions, 45 degrees apart, with an orthographic camera and a transparent background, saving `walker_dir0.png` to `walker_dir7.png`.
3. **Sample budget.** Render the same frame at 16, 64 and 256 samples, with and without denoising. Record the times and compare the noise. Which combination gives the best quality per second?
4. **HDRI turntable.** Light the Walker with an HDRI from Poly Haven and one key light, and render the turntable from exercise 11.1. Rotate the HDRI with a Mapping node so the brightest part of the sky is behind the key light.
5. **Icon renders.** Render a 256 × 256 icon of each of the five scrap plates from chapter 14 with an orthographic camera, a transparent background and the same light rig, all from one script.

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
walker.glb: glTF 2, 618 KB
  meshes 1, primitives 2, triangles 1920
  joints 11: pelvis, thigh.L, shin.L, foot.L, thigh.R, shin.R, foot.R, torso, gun.L, gun.R, head
  materials: ['Walker_Paint', 'Walker_Glass']
  images: ['Walker_Normal', 'Walker_BaseColor', 'Walker_Metallic-Walker_Roughness']
  animation 'Idle': 33 channels, 2.00 s
  animation 'Walk': 33 channels, 1.00 s
walker.fbx: 756 KB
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

### 12.7 Walkthrough: importing into each engine

**Godot 4.**

1. Copy `walker.glb` and nothing else into the project's folder; Godot embeds the textures.
2. Double-click it in the FileSystem dock to open the **Advanced Import Settings** dialog. In the Animation section, set Walk and Idle to **Loop Mode: Linear**.
3. For materials you want to edit in Godot, use **Actions > Extract Materials** to save them as resources.
4. Click **Reimport**. Instance the scene into a level, or right-click it and choose **New Inherited Scene** to add scripts and collision while keeping the import live.
5. Godot can also import `.blend` files directly when **Editor Settings > FileSystem > Import > Blender > Blender Path** points to a Blender install; it then runs Blender's glTF exporter in the background on every change.

**Unity 6.**

1. Drop `walker.fbx` into the Assets folder.
2. **Model** tab: Scale Factor 1 with **Convert Units** on; tick **Bake Axis Conversion** if the root shows a −90 degree X rotation.
3. **Rig** tab: Animation Type **Generic**, Root node `pelvis` if you use root motion.
4. **Animation** tab: select each clip, tick **Loop Time**, and **Apply**.
5. **Materials** tab: **Extract Textures** and **Extract Materials** to edit them, or remap to your own URP or HDRP materials.
6. For glTF instead of FBX, install the glTFast package from the Package Manager and drop the `.glb` in.

**Unreal Engine 5.**

1. Drag `walker.glb` (or the FBX) into the Content Browser. The Interchange import dialog opens.
2. Choose **Skeletal Mesh**, import animations, and leave the scale at 1; Unreal converts metres to its centimetres.
3. Unreal creates a Skeletal Mesh, a Skeleton, a Physics Asset (with generated collision bodies), materials, textures and Animation Sequences.
4. For collision on static meshes from FBX, export the `UCX_` meshes from chapter 5 with the render mesh.

**three.js.** Section 12.5 shows the loader. For production, compress meshes with Draco or meshoptimizer and textures with KTX2 (Basis Universal), and add `DRACOLoader`, `MeshoptDecoder` and `KTX2Loader` to the `GLTFLoader`. The command-line tool `gltf-transform` (an npm package) applies those compressions to an exported `.glb` and can also resize textures, which keeps your Blender export simple.

### 12.8 Checking an export by importing it back

The quickest sanity check needs no engine: import the `.glb` back into an empty Blender scene and compare it with the source.

```python
# file: roundtrip_check.py
"""Chapter 12: import the exported .glb back into an empty scene and compare."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
src_mesh = bpy.data.objects["Walker"].data
source = {"triangles": sum(len(p.vertices) - 2 for p in src_mesh.polygons),
          "deform bones": sum(1 for b in bpy.data.armatures["WalkerRig"].bones if b.use_deform),
          "actions": sorted(a.name for a in bpy.data.actions),
          "materials": len(src_mesh.materials)}

bpy.ops.wm.read_homefile(use_empty=True)          # a clean, empty scene
bpy.ops.import_scene.gltf(filepath="export/walker.glb")
# The importer also adds a small sphere used to draw bones; keep skinned meshes only.
mesh_obs = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature()]
print("imported objects:", sorted(o.name for o in bpy.data.objects))
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
imported = {"triangles": sum(len(p.vertices) - 2 for o in mesh_obs for p in o.data.polygons),
            "deform bones": len(rig.data.bones),
            "actions": sorted(a.name for a in bpy.data.actions),
            "materials": len({m for o in mesh_obs for m in o.data.materials})}
for key in source:
    ok = "same" if source[key] == imported[key] else "DIFFERENT"
    print(f"{key:13s} source {str(source[key]):18s} imported {str(imported[key]):18s} {ok}")
print("Imported rig orientation:", tuple(round(v, 3) for v in rig.rotation_euler),
      "| Walker height:", round(max(o.dimensions.z for o in mesh_obs), 3), "m")
```

Output:

```text
imported objects: ['Icosphere', 'Walker', 'WalkerRig']
triangles     source 1920               imported 1920               same
deform bones  source 11                 imported 11                 same
actions       source ['Idle', 'Walk']   imported ['Idle', 'Walk']   same
materials     source 2                  imported 2                  same
Imported rig orientation: (0.0, 0.0, 0.0) | Walker height: 1.71 m
```

Triangles, deforming bones, actions and materials all survived. The importer also created an object called `Icosphere`: Blender's glTF importer adds a small sphere that it uses as a custom shape to display the imported bones, which is why the script counts only meshes that have an armature. The Khronos **glTF Validator**, available as a web page and a command-line tool, checks a file against the specification and is worth running in a pipeline too.

### 12.9 Common export mistakes

| Mistake | Symptom in the engine | Fix |
| --- | --- | --- |
| Scale not applied | Character 100 times too big or small, or skinning breaks | Apply scale; FBX: Apply Scalings FBX All |
| Exported everything | Cameras, lights, helpers and high-poly copies in the engine | Limit to Selected, or export a collection |
| Animation not sampled | IK-driven legs do not move | Always Sample Animations on |
| Wrong forward axis | Character faces backward | glTF: model faces −Y in Blender. FBX: Forward −Z, Up Y |
| Textures missing | Pink or white materials | GLB embeds; FBX needs Path Mode Copy with Embed Textures |
| Loop pops | One-frame hitch | Check frame ranges (chapter 10) and the engine's loop settings |
| Every clip includes all bones' scale channels | Larger files | Optimise animation size (chapter 19) |

### Exercises

1. **Custom properties.** Add custom properties `hit_points` (120) and `faction` ("scrap") to the Walker object, export with Custom Properties on, and print them from the `.glb`'s JSON. Where in the file do they appear?
2. **Smaller files.** Export the Walker with `export_image_format="WEBP"` and compare file sizes with the PNG export. In which engines and browsers would you choose WebP, and when would you avoid it?
3. **A pre-commit check.** Turn `read_glb` into a function `check(path, max_tris, expected_animations)` that returns a list of problems: too many triangles, missing or extra animations, and any exported node whose name contains `_ik` or `pole`. Run it on the Walker with the right rules and with stricter ones.
4. **Round trip in FBX.** Import `walker.fbx` back into an empty scene and compare it with the source like the 12.8 script. What differs from the glTF round trip, and why?
5. **gltf-transform.** If you have Node.js, run `npx @gltf-transform/cli optimize walker.glb walker_opt.glb --compress meshopt --texture-compress webp` and compare the file sizes. Load both in three.js and confirm the animation still plays.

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
with_ops : 300 cubes in  2695.2 ms
with_data: 300 cubes in     4.7 ms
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

### 13.8 mathutils: vectors, matrices and rotations

`mathutils` is the maths library behind every transform in Blender. Game developers already know its ideas from engines; here they are in Blender's terms:

```python
# file: mathutils_tour.py
"""Chapter 13: mathutils, the vector and matrix maths behind every transform."""
import math
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

# 1. Vectors: arithmetic, length, dot and cross products.
a, b = Vector((1, 0, 0)), Vector((0, 1, 0))
print("a + b =", a + b, "| length", round((a + b).length, 4))
print("dot", a.dot(b), "| cross", a.cross(b), "| angle", round(math.degrees(a.angle(b)), 1), "deg")

# 2. Matrices: compose translation, rotation and scale; apply to a point.
m = (Matrix.Translation((2, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z")
     @ Matrix.Diagonal((2, 2, 2, 1)))
p = Vector((1, 0, 0))
print("M @ (1,0,0) =", tuple(round(c, 3) for c in m @ p))
print("decompose ->", [tuple(round(c, 3) for c in part) for part in m.decompose()])

# 3. Local and world space with a real object.
bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
rig = bpy.data.objects["WalkerRig"]
bpy.context.scene.frame_set(19)
ankle_local = rig.pose.bones["foot.L"].head                  # armature space
ankle_world = rig.matrix_world @ ankle_local                   # world space
back = rig.matrix_world.inverted() @ ankle_world               # and back again
print("ankle armature->world->armature round trip ok:", (back - ankle_local).length < 1e-6)

# 4. Rotations: Euler order matters; quaternions interpolate smoothly.
e = Euler((math.radians(90), 0, math.radians(90)), "XYZ")
e2 = Euler((math.radians(90), 0, math.radians(90)), "ZYX")
print("same angles, XYZ vs ZYX give the same rotation:",
      e.to_matrix() == e2.to_matrix())
q1, q2 = Quaternion((0, 0, 1), 0), Quaternion((0, 0, 1), math.radians(120))
half = q1.slerp(q2, 0.5)
print("halfway between 0 and 120 deg about Z:",
      round(math.degrees(half.to_euler().z), 1), "deg")

# 5. Ray casts: is there ground under a point? (BVH tree from the Walker mesh)
deps = bpy.context.evaluated_depsgraph_get()
walker = bpy.data.objects["Walker"].evaluated_get(deps)
tree = BVHTree.FromObject(walker, deps)
hit, normal, index, dist = tree.ray_cast(Vector((0, -2, 1.32)), Vector((0, 1, 0)))
print("ray from the front hits the Walker at y =", round(hit.y, 3),
      "| face normal", tuple(round(c, 2) for c in normal), "| distance", round(dist, 3))
```

Output:

```text
a + b = <Vector (1.0000, 1.0000, 0.0000)> | length 1.4142
dot 0.0 | cross <Vector (0.0000, 0.0000, 1.0000)> | angle 90.0 deg
M @ (1,0,0) = (2.0, 2.0, 0.0)
decompose -> [(2.0, 0.0, 0.0), (0.707, 0.0, 0.0, 0.707), (2.0, 2.0, 2.0)]
ankle armature->world->armature round trip ok: True
same angles, XYZ vs ZYX give the same rotation: False
halfway between 0 and 120 deg about Z: 60.0 deg
ray from the front hits the Walker at y = -0.26 | face normal (0.0, -1.0, 0.0) | distance 1.74
```

The lessons in those lines:

1. **`@` multiplies matrices and vectors.** Matrices apply right to left: in `T @ R @ S`, the point is scaled first, then rotated, then translated. `decompose()` splits a matrix back into translation, rotation (a quaternion) and scale.
2. **Spaces convert with matrices.** `matrix_world @ local` goes from an object's space to the world; `matrix_world.inverted() @ world` comes back. Pose bones are in armature space, so a bone's world position is the rig's `matrix_world` times the bone's head.
3. **Euler order matters.** The same three angles in XYZ and ZYX order give different rotations. Blender objects default to XYZ; engines often use other orders, which is one reason exporters work in quaternions.
4. **Quaternions interpolate smoothly.** `slerp` blends two rotations along the shortest arc, which is what animation blending in engines does.
5. **BVH trees answer spatial questions fast**: ray casts, nearest points and overlaps against a mesh. They are how you would write a script that drops objects onto terrain or checks that a cockpit camera can see out of the window.

### 13.9 Debugging scripts

1. **Read the full traceback.** In the Text Editor, errors appear in the system console and in the Info editor. The last line names the error; the lines above show where.
2. **Print generously while developing**, then remove the prints. `print(repr(x))` shows strings and paths unambiguously.
3. **Use the Python Console to experiment** with the exact objects your script touches: `C.object` and `D.objects` are shortcuts there for `bpy.context.object` and `bpy.data.objects`.
4. **Work in an external editor.** VS Code with the community *Blender Development* extension can start Blender, reload your add-on on save and attach a debugger. Fake `bpy` stub packages such as `fake-bpy-module` give autocompletion.
5. **Test headless.** Run scripts with the `bpy` module or `blender -b` in a test file, as this book does, so a crash or exception fails loudly instead of leaving a half-changed scene.

### Exercises

1. **Explore RNA.** Write a function `describe(struct)` that prints every property of a Blender type with its type, subtype and description, skipping read-only ones. Run it on `bpy.types.BevelModifier` and use the output to set a bevel's width, segments and limit method without looking at the interface.
2. **Operator or data?** Rewrite this operator-based snippet using only the data API, and time both versions over 200 iterations: `bpy.ops.object.select_all(action="DESELECT")`, then select an object and call `bpy.ops.object.location_clear()`.
3. **A save guard.** Write a `save_pre` handler that refuses to let you forget applied scale: before each save it prints a warning for every mesh object whose scale is not (1, 1, 1). Test it from a script by saving a file.
4. **Local to world.** Write a function that returns the world-space position of every socket Empty parented anywhere under the Walker's rig at a given frame, and print them at frames 1 and 13.
5. **Drop to the ground.** Using a BVH tree built from the terrain of chapter 14's heightmap script, place 50 crates at random X and Y positions so each sits exactly on the terrain surface, aligned to the surface normal.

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

### 14.6 Fast meshes with foreach_set

`from_pydata` is convenient, but for large generated meshes you can allocate the arrays and fill them directly with NumPy. This builds a 129 × 129 terrain from a height function both ways:

```python
# file: heightmap_terrain.py
"""Chapter 14: build a 129 x 129 terrain from a height function, two ways."""
import time
import numpy as np
import bpy

N, SIZE = 129, 40.0                                   # vertices per side, metres
xs = np.linspace(-SIZE / 2, SIZE / 2, N, dtype=np.float32)
X, Y = np.meshgrid(xs, xs)
Z = (2.0 * np.sin(X / 6) * np.cos(Y / 7) + 0.6 * np.sin(X / 1.7 + Y / 2.3)).astype(np.float32)
# Quads: each cell (i, j) uses four neighbouring vertex indices.
idx = np.arange(N * N).reshape(N, N)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1).reshape(-1, 4)

# Way 1: Python lists and from_pydata.
t = time.perf_counter()
verts = list(zip(X.ravel().tolist(), Y.ravel().tolist(), Z.ravel().tolist()))
me1 = bpy.data.meshes.new("Terrain_pydata")
me1.from_pydata(verts, [], quads.tolist())
t1 = time.perf_counter() - t

# Way 2: allocate, then fill every array with foreach_set.
t = time.perf_counter()
me2 = bpy.data.meshes.new("Terrain_foreach")
me2.vertices.add(N * N)
me2.loops.add(quads.size)
me2.polygons.add(len(quads))
me2.vertices.foreach_set("co", np.stack([X, Y, Z], axis=-1).ravel())
me2.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
me2.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
me2.update(calc_edges=True)
me2.validate()
t2 = time.perf_counter() - t

for me, secs in ((me1, t1), (me2, t2)):
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    print(f"{me.name:16s} {len(me.vertices)} verts, {len(me.polygons)} faces in {secs * 1000:6.1f} ms")
z = np.empty(N * N * 3, dtype=np.float32)
me2.vertices.foreach_get("co", z)
print("height range:", round(float(z[2::3].min()), 2), "to", round(float(z[2::3].max()), 2), "m")
```

Output:

```text
Terrain_pydata   16641 verts, 16384 faces in   39.7 ms
Terrain_foreach  16641 verts, 16384 faces in   16.2 ms
height range: -2.39 to 2.39 m
```

The `foreach_set` version is faster even at this size and the gap grows with the mesh, because it never builds Python tuples for each vertex. It needs care: you allocate vertices, loops and polygons, set each polygon's `loop_start` (its first corner), then call `update(calc_edges=True)` to build the edges and `validate()` to catch mistakes. In Blender 4.x and 5.x, polygon sizes are derived from the `loop_start` offsets, so you no longer set `loop_total`.

### 14.7 Building scenes from asset files

Section 14.4 showed `bpy.data.libraries.load` in brief. This script appends the Walker and its actions from `walker_anim.blend` into an empty scene without opening that file, then makes a squad of four that all share one mesh and one armature:

```python
# file: append_assets.py
"""Chapter 14: build a scene from another file's assets without opening it."""
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# Peek at what the library file holds, then append the rig and mesh.
with bpy.data.libraries.load("walker_anim.blend", link=False) as (src, dst):
    print("library objects:", sorted(src.objects))
    print("library actions:", sorted(src.actions))
    dst.objects = ["WalkerRig", "Walker"]
    dst.actions = list(src.actions)                     # bring the clips along

squad = bpy.data.collections.new("Squad")
bpy.context.scene.collection.children.link(squad)
for ob in dst.objects:
    squad.objects.link(ob)
# Three more Walkers that share the first one's mesh and armature data.
rig, body = bpy.data.objects["WalkerRig"], bpy.data.objects["Walker"]
for i in range(1, 4):
    r2 = rig.copy(); b2 = body.copy()                  # copies share data by default
    r2.location.x = i * 1.5
    b2.parent = r2
    b2.modifiers["Armature"].object = r2
    squad.objects.link(r2); squad.objects.link(b2)
print("objects:", len(bpy.data.objects), "| meshes:", len(bpy.data.meshes),
      "| armatures:", len(bpy.data.armatures), "| actions:", sorted(a.name for a in bpy.data.actions))
bpy.ops.wm.save_as_mainfile(filepath="walker_squad.blend")
```

Output:

```text
library objects: ['Walker', 'WalkerRig']
library actions: ['Idle', 'Walk']
objects: 8 | meshes: 1 | armatures: 1 | actions: ['Idle', 'Walk']
```

Eight objects, one mesh, one armature: the copies share data, so the squad costs almost nothing extra in the file or in memory. The same pattern builds levels from a library of props, and with `link=True` instead of appending, edits to the library file flow into every level that uses it.

### Exercises

1. **More variety.** Add an optional `damage` parameter from 0 to 1 to `make_plate` that randomly removes some bolts and pushes some top vertices down by up to 1 cm. Keep it deterministic.
2. **A wall of plates.** Write a script that places 30 plates from seeds 1 to 30 on a 6 by 5 grid, each a linked duplicate where seeds repeat, and reports how many unique meshes the scene holds.
3. **A kit manifest.** Generate eight plates with seeds 100 to 107 and write `kit_manifest.json` listing each plate's name, seed, triangle count and width and height in metres. Load `make_plate` from `scrap_kit.py` with `runpy` instead of copying it.
4. **Terrain normals.** After building the terrain with `foreach_set`, shade it smooth and compute the steepest slope in degrees from the face normals with `foreach_get("normal", ...)`. Colour faces steeper than 30 degrees with a second material.
5. **Linked library.** Change the append script to link instead of append (`link=True`) and save the squad file. Then change the Walker's colour in the library file and reopen the squad file. What updated, and what can you no longer edit in the squad file?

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
schema_version = "1.1.0"

id = "walker_tools"
version = "1.1.0"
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

The extension's core is four classes; version 1.1, described in 15.6 and already included in the listing, adds a batch-export operator, a menu entry and a shortcut. `WalkerExportSettings` stores a folder and a triangle budget on each scene. `check_object` returns a list of problems with a mesh: unapplied scale, no UVs, too many triangles, no material. The operator reports every problem and refuses to export if there are any; otherwise it selects each mesh's armature too and exports a `.glb`. The panel lives in the 3D Viewport's sidebar on a **Walker** tab and shows each selected mesh's status live, with a tick or a warning icon.

```python
# file: walker_tools/__init__.py
"""Walker Game Asset Tools: validate selected meshes, then export them as .glb."""
import os
import bpy
from bpy.props import BoolProperty, IntProperty, PointerProperty, StringProperty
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


class WALKER_OT_batch_export(Operator):
    """Export every mesh in a collection to its own .glb, after checking each one"""
    bl_idname = "walker.batch_export"
    bl_label = "Batch Export Collection"
    bl_options = {"REGISTER"}

    collection_name: StringProperty(name="Collection", default="")
    skip_failures: BoolProperty(name="Skip meshes that fail checks", default=True)

    @classmethod
    def poll(cls, context):
        return len(bpy.data.collections) > 0

    def invoke(self, context, event):
        # Default to the active collection, then let the user confirm in a dialog.
        if not self.collection_name:
            self.collection_name = context.collection.name
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop_search(self, "collection_name", bpy.data, "collections")
        self.layout.prop(self, "skip_failures")

    def execute(self, context):
        coll = bpy.data.collections.get(self.collection_name)
        if coll is None:
            self.report({"ERROR"}, f"No collection named {self.collection_name!r}")
            return {"CANCELLED"}
        settings = context.scene.walker_export
        prefs = context.preferences.addons[__package__].preferences
        folder = bpy.path.abspath(settings.export_dir or prefs.default_dir)
        os.makedirs(folder, exist_ok=True)
        exported, skipped = [], []
        for ob in [o for o in coll.all_objects if o.type == "MESH"]:
            problems = check_object(ob, settings.triangle_budget)
            if problems:
                skipped.append(ob.name)
                self.report({"WARNING"}, f"Skipped {ob.name}: {', '.join(problems)}")
                if not self.skip_failures:
                    return {"CANCELLED"}
                continue
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            path = os.path.join(folder, bpy.path.clean_name(ob.name) + ".glb")
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                      use_selection=True, export_apply=True)
            exported.append(ob.name)
        self.report({"INFO"}, f"Exported {len(exported)}, skipped {len(skipped)}")
        return {"FINISHED"}


def menu_export(self, context):
    """Adds the tool to File > Export."""
    self.layout.operator(WALKER_OT_export_game_asset.bl_idname, text="Walker Game Asset (.glb)")


addon_keymaps = []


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
        layout.operator(WALKER_OT_batch_export.bl_idname, icon="FILE_FOLDER")


classes = (WalkerToolsPreferences, WalkerExportSettings, WALKER_OT_export_game_asset,
           WALKER_OT_batch_export, WALKER_PT_export_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.walker_export = PointerProperty(type=WalkerExportSettings)
    bpy.types.TOPBAR_MT_file_export.append(menu_export)
    # Ctrl+Shift+E in the 3D Viewport runs the export. keyconfigs.addon is None
    # in some background sessions, so check before adding.
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
        kmi = km.keymap_items.new(WALKER_OT_export_game_asset.bl_idname, "E", "PRESS",
                                  ctrl=True, shift=True)
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    bpy.types.TOPBAR_MT_file_export.remove(menu_export)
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

# 5. Batch export: a collection holding the Walker and a 12-triangle crate
#    with no material, which the checks must skip.
kit = bpy.data.collections.new("Kit")
bpy.context.scene.collection.children.link(kit)
kit.objects.link(walker)
bpy.ops.mesh.primitive_cube_add(size=1, location=(3, 0, 0.5))
crate = bpy.context.active_object
crate.name = "Crate_NoMaterial"
bpy.context.scene.collection.objects.unlink(crate)
kit.objects.link(crate)
result = bpy.ops.walker.batch_export(collection_name="Kit")   # no dialog from scripts
print("Batch ->", result, "| files:", sorted(os.listdir("addon_export")))
print("File > Export entry and keymap registered:",
      any(km.name == "3D View" for km in bpy.context.window_manager.keyconfigs.addon.keymaps))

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
Warning: Skipped Crate_NoMaterial: no material
Info: Exported 1, skipped 1
Batch -> {'FINISHED'} | files: ['Walker.glb']
File > Export entry and keymap registered: True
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

### 15.6 Version 1.1: batch export, a menu entry and a shortcut

A useful tool grows. Version 1.1 of Walker Game Asset Tools, which the listing in 15.3 already includes, adds three things:

1. **`WALKER_OT_batch_export`**, an operator that exports every mesh in a collection to its own `.glb`, skipping meshes that fail the checks. It has two operator properties, a collection name and a skip option. Its `invoke()` fills in the active collection and opens a dialog with `invoke_props_dialog`, and its `draw()` lays out the dialog with `prop_search`, which gives the user a searchable list of collections. Called from Python, `invoke()` is skipped and `execute()` runs with the arguments you pass.
2. **A File > Export menu entry**, added by appending a draw function to `bpy.types.TOPBAR_MT_file_export` in `register()` and removed in `unregister()`.
3. **A keyboard shortcut**, Ctrl+Shift+E in the 3D Viewport, added through `window_manager.keyconfigs.addon`. The add-on keeps a list of the keymap items it adds and removes them on unregister. `keyconfigs.addon` can be missing in some background sessions, so the code checks before using it.

The manifest's version is now 1.1.0. The extended test confirms the batch export skips a crate with no material, exports the Walker, and that the menu entry and keymap register; the validator accepted the manifest and the build tool produced `walker_tools-1.1.0.zip`.

### 15.7 Bundling Python packages as wheels

An extension that needs a third-party package, such as `Pillow` for image processing, must bundle it. Download the wheel files for each platform you support into a `wheels/` folder inside the extension and list them in the manifest:

```toml
wheels = [
  "./wheels/pillow-11.0.0-cp313-cp313-manylinux_2_28_x86_64.whl",
  "./wheels/pillow-11.0.0-cp313-cp313-win_amd64.whl",
  "./wheels/pillow-11.0.0-cp313-cp313-macosx_11_0_arm64.whl",
]
```

Blender installs them into the extension's own site-packages when the extension is installed, isolated from other extensions. Wheels must match Blender's Python version (3.13 for Blender 5.3). The build command can produce one zip per platform with `--split-platforms`, so users download only what they need. This snippet was not run; the file names are examples, so take real ones from the package's download page.

### 15.8 Publishing on extensions.blender.org

The official platform reviews each extension before listing it. Expect to need: a valid manifest with an accurate tagline and permissions, a GPL-compatible licence (Blender add-ons that use `bpy` are GPL), no code that downloads and runs other code, and clean unregistration. After approval, new versions are uploaded as new zips and users get update notifications in Preferences. You can also host your own repository: `blender_ext.py server-generate` (the build tool used in 15.4) creates the JSON listing a remote repository needs.

### Exercises

1. **A menu entry.** Add the operator to the **File > Export** menu as "Walker Game Asset (.glb)" by appending a draw function to `bpy.types.TOPBAR_MT_file_export` in `register()` and removing it in `unregister()`.
2. **A dialog.** Give the operator an `invoke()` that opens a confirmation dialog listing the files it will write, using `context.window_manager.invoke_props_dialog(self)` and a `draw()` method.
3. **Unit-test the check.** Write tests for `check_object` that build small meshes in code: one with scale 2, one with no UVs, one with no material and one that passes. Run them through the `bpy` module and make each test assert the exact problem list.
4. **Presets.** Add a `UIList` of export presets to the add-on: each preset stores a folder and a triangle budget in a `CollectionProperty` on the scene, and the panel shows the list with add and remove buttons. Make the export operators use the active preset.
5. **A second module.** Move `check_object` into its own module, `checks.py`, inside the extension, import it with a relative import, and confirm the tests still pass. Why must the import be relative?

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
OK    walker_anim.blend -> glb_out/walker_anim.glb (2 objects, 624 KB)
OK    walker_uv.blend -> glb_out/walker_uv.glb (1 objects, 64 KB)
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

### 16.6 Walkthrough: the rivet node group by hand

1. Select the plate and open the **Geometry Nodes** workspace. Click **New** in the node editor; you get a Group Input and Group Output connected by a Geometry line.
2. **Shift+A > Point > Distribute Points on Faces.** Connect Group Input Geometry to its Mesh input. Set Density to 40.
3. **Shift+A > Instances > Instance on Points.** Connect the points to Points. Add **Mesh Primitives > Ico Sphere** (radius 0.012, subdivisions 1) into Instance.
4. **Shift+A > Instances > Realize Instances**, then **Geometry > Join Geometry**: plug the original Group Input geometry and the realised rivets into the Join's single, multi-input socket.
5. Connect Join to Group Output. Rivets appear everywhere, including the sides.
6. For the selection: add **Input > Normal**, **Utilities > Vector > Separate XYZ**, and **Utilities > Math > Compare** (Greater Than 0.9). Connect Normal to Separate XYZ, Z to Compare A, and Compare's Result to Distribute Points' **Selection**. Now only the top face gets rivets.
7. To expose Density on the modifier, drag from the Distribute node's Density socket to the empty socket on the Group Input. It appears as a field in the modifier panel.

### 16.7 A second node tool: hanging cables

Curves plus a profile are one of the most useful Geometry Nodes patterns for game environments: cables, pipes, ropes, rails and hoses. This script draws a sagging Bezier curve and sweeps a circle along it:

```python
# file: cable_geonodes.py
"""Chapter 16: a hanging cable made by Geometry Nodes from a curve and a profile."""
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# A three-point Bezier curve that sags between two anchor points.
curve_data = bpy.data.curves.new("CablePath", "CURVE")
curve_data.dimensions = "3D"
spline = curve_data.splines.new("BEZIER")
spline.bezier_points.add(2)
for point, co in zip(spline.bezier_points, ((-1.5, 0, 1.6), (0, 0, 0.9), (1.5, 0, 1.6))):
    point.co = co
    point.handle_left_type = point.handle_right_type = "AUTO"
cable = bpy.data.objects.new("Cable", curve_data)
bpy.context.scene.collection.objects.link(cable)

# Node group: resample the curve evenly, sweep a circle along it, add radius jitter.
group = bpy.data.node_groups.new("Cable", "GeometryNodeTree")
group.is_modifier = True
iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
thick = iface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
thick.default_value = 0.025
sides = iface.new_socket("Sides", in_out="INPUT", socket_type="NodeSocketInt")
sides.default_value, sides.min_value = 8, 3
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

N, L = group.nodes, group.links
g_in, g_out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
resample = N.new("GeometryNodeResampleCurve")
resample.inputs["Count"].default_value = 24
profile = N.new("GeometryNodeCurvePrimitiveCircle")
to_mesh = N.new("GeometryNodeCurveToMesh")
to_mesh.inputs["Fill Caps"].default_value = True
L.new(g_in.outputs["Geometry"], resample.inputs["Curve"])
L.new(g_in.outputs["Thickness"], profile.inputs["Radius"])
L.new(g_in.outputs["Sides"], profile.inputs["Resolution"])
L.new(resample.outputs["Curve"], to_mesh.inputs["Curve"])
L.new(profile.outputs["Curve"], to_mesh.inputs["Profile Curve"])
L.new(to_mesh.outputs["Mesh"], g_out.inputs["Geometry"])

mod = cable.modifiers.new("Cable", "NODES")
mod.node_group = group
inputs = mod.properties.inputs                     # Blender 5.3 modifier inputs

def evaluated():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = cable.evaluated_get(deps)
    me = ev.to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    low = min(v.co.z for v in me.vertices)
    ev.to_mesh_clear()
    return tris, low

for n_sides in (6, 8, 12):
    getattr(inputs, sides.identifier).value = n_sides
    cable.update_tag()
    tris, low = evaluated()
    print(f"{n_sides:2d} sides: {tris:4d} triangles, lowest point {low:.3f} m")

# Ship it: convert to a real mesh, which is what the exporter needs to see.
getattr(inputs, sides.identifier).value = 8
bpy.ops.object.select_all(action="DESELECT")
cable.select_set(True)
bpy.context.view_layer.objects.active = cable
bpy.ops.object.convert(target="MESH")
print("converted:", cable.type, len(cable.data.polygons), "faces")
```

Output:

```text
 6 sides:  284 triangles, lowest point 0.882 m
 8 sides:  380 triangles, lowest point 0.879 m
12 sides:  572 triangles, lowest point 0.879 m
converted: MESH 186 faces
```

![The two Geometry Nodes examples, rendered: a cable swept along a sagging Bezier curve, and the armour plate with rivets scattered only on its upward face.](images/blender/fig_geonodes.png)

The cable's cost is easy to control from the modifier: 8 sides give 380 triangles, 6 give 284. The **Resample Curve** node fixes the number of rings along the cable regardless of how the curve's points are spaced, which keeps the density even. Converting to a mesh at the end is what you do before export, because the glTF exporter needs real geometry; with the modifier kept live in the `.blend`, you can still reshape the curve and convert again.

### 16.8 Where to go next

You now have the whole pipeline: model, detail, prepare, unwrap, texture, bake, rig, animate, render, export and automate. The last three chapters go further: sculpting organic high-poly sources and retopologising them (chapter 17), hand-painted detail, decals and trim sheets (chapter 18), and measuring and cutting what assets cost at run time (chapter 19). Beyond this book:

1. **Rigify** for humanoid characters, and the engine's retargeting to share animations between them.
2. **Geometry Nodes** for whole procedural props and environments, such as fences, cables and rock scatter.
3. **Grease Pencil** for 2D animation and storyboards inside Blender.
4. Taking the Walker into the *Browser 3D Games with three.js* or *Godot and GDScript* books, and giving it a brain with *Game AI*.

### Exercises

1. **Expose more inputs.** Add a `Rivet Radius` float input to the node group and wire it to the Ico Sphere's Radius. Set it from Python through `modifier.properties.inputs` and print the evaluated bounding box height at two radii.
2. **Rivets only on the edges.** Change the selection so rivets appear only within 5 cm of the plate's top edges. Which field nodes do you need?
3. **Parallel batch.** Write a Python launcher that runs `batch_export.py` once per file in parallel, using `concurrent.futures` and `subprocess`, with at most four Blender processes at a time, and reports which files failed. Why is this more robust than one process for all files?
4. **Cable slack.** Add a `Slack` input to the cable group that lowers the curve's middle point using a **Set Position** node with an offset scaled by a falloff from the curve's ends (use **Spline Parameter** for the falloff). Set it from Python and print the lowest point for three values.
5. **Headless render farm.** Write a launcher that renders the walk cycle's 24 frames with four parallel `blender -b walker_render.blend -s START -e END -a` processes, each taking a quarter of the frames, and reports when all have finished.

## Chapter 17: Sculpting and retopology

Sculpting shapes a dense mesh like clay with brushes instead of moving vertices one at a time. It is how artists make organic shapes: rocks, creatures, faces, fabric folds and worn edges. A sculpt has hundreds of thousands or millions of polygons, far too many for a game, so the sculpt becomes the **high-poly source**: you build a light **game mesh** over it (retopology) and bake the sculpt's detail into normal maps. This chapter covers the brushes, the three ways Blender manages sculpt resolution, retopology, and a complete scripted boulder from sculpt to baked game mesh.

### 17.1 Sculpt Mode

Select a mesh and switch to **Sculpt Mode** (the mode menu, or the **Sculpting** workspace). The mouse or a pen tablet now paints changes onto the surface. The essential controls:

| Control | Shortcut | Notes |
| --- | --- | --- |
| Brush radius | F, then move the mouse | Or the header field |
| Brush strength | Shift+F | |
| Invert the brush | Hold Ctrl | Draw becomes carve, Inflate becomes deflate |
| Smooth | Hold Shift | Any brush becomes Smooth while held |
| Symmetry | X, Y, Z buttons in the header | Sculpt both sides at once |
| Mask | The Mask brush; Alt+M clears the mask | Protect areas from change |
| Face sets | Ctrl+W, then pick from the pie | Colour regions to hide, mask or isolate |
| Hide | H, Alt+H | Work on part of a dense mesh |

A pen tablet with pressure makes sculpting far easier: radius and strength can follow pressure (the pen icon beside each setting).

### 17.2 The brushes you need first

| Brush | What it does | Typical use |
| --- | --- | --- |
| Draw | Pushes the surface out along its normal | General building up |
| Clay Strips | Adds flat strips like layers of clay | Blocking forms, muscles, rock strata |
| Grab | Drags a whole region | Big shape changes |
| Smooth | Averages the surface | Removing lumps (also Shift with any brush) |
| Inflate | Swells along normals | Puffy shapes, rounding |
| Crease | Sharp valleys or ridges | Cracks, folds, wrinkles |
| Scrape and Flatten | Planes off bumps | Hard-surface planes on organic shapes, chipped stone |
| Pinch | Pulls vertices together | Sharpening an edge |
| Snake Hook | Pulls out long forms | Horns, tentacles, spikes |
| Mask | Paints a protective mask | Isolating areas |

Brushes are assets in Blender 4.3 and later: the brush menu shows the bundled **Essentials** library, and you can save your own brushes to an asset library and share them.

### 17.3 Resolution: Dyntopo, Multires and Remesh

A sculpt needs enough polygons where detail goes. Blender gives three ways to manage that:

| Method | How it works | Good for | Drawback |
| --- | --- | --- | --- |
| **Voxel remesh** (Ctrl+R in Sculpt Mode) | Rebuilds the whole mesh as even quads at a chosen voxel size | Blocking out freely, then refining | Loses UVs and detail smaller than the voxel |
| **Dynamic topology** (Dyntopo, Ctrl+D) | Adds and removes triangles under the brush as you sculpt | Free-form concept sculpting | Messy triangle topology; no UVs or multires |
| **Multiresolution** modifier | Subdivides a clean base mesh into levels; sculpt at any level | Detailing a mesh that already has good topology and UVs | You cannot change the base topology while detailing |

A common workflow combines them: block out with voxel remesh at a coarse size, refine forms at finer voxel sizes, then retopologise to a clean base, add a Multires modifier and sculpt the fine detail at the highest levels. The highest Multires level is the baking source; the base level, or a lower level, is the game mesh.

### 17.4 Retopology

**Retopology** means building a new, clean, low-poly mesh over the sculpt. Its goals are the game-mesh goals of chapter 5: the right triangle budget, polygons on the silhouette, clean loops where it deforms, and topology that unwraps well. The tools:

1. **Snapping to the surface.** Turn on snapping to **Face Project** with **Project Individual Elements**, then extrude and move vertices on a new mesh; every vertex lands on the sculpt's surface. The **Poly Build** tool in Edit Mode adds and connects faces with clicks.
2. **The Shrinkwrap modifier** pulls a mesh onto a target's surface. Model a rough cage, such as a low-subdivision sphere for a rock, add Shrinkwrap targeting the sculpt, and apply. Quick and robust for simple, closed shapes.
3. **QuadriFlow** (**Object Data > Remesh > QuadriFlow Remesh**) builds an all-quad mesh with a target face count automatically. It is excellent for organic props when it works, but it requires a manifold mesh with consistent normals, and it refuses some inputs with that error.
4. **Decimate** gives a quick triangle mesh at any ratio, good for distant LODs and background rocks.
5. Third-party retopology add-ons speed up manual work for characters.

### 17.5 Running project side quest: a scrap-field boulder

The Walker needs somewhere to walk. This script makes a boulder the way a sculptor would, then turns it into a game asset:

1. **Sculpt.** A dense icosphere is shaped by three layered displacements standing in for brushes: big lumps, Voronoi cracks pressed in, and fine grain. A real sculpt would use Clay Strips, Crease and a grain texture brush; the displacement makes the result reproducible.
2. **Voxel remesh** to even, watertight topology, as sculptors do between passes.
3. **Retopology** with a shrink-wrapped low-poly cage.
4. **UV unwrap and bake** the sculpt's detail into a normal map on the low poly, with a check for missed rays.

```python
# file: scrap_rock_sculpt.py
"""Chapter 17: a sculpt-style high-poly boulder, retopologised and baked to a game mesh."""
import os
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
scene = bpy.context.scene

def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def apply_all(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")

# 1. "Sculpt" by layered displacement: big lumps, then cracks, then grain.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.6)
high = bpy.context.active_object
high.name = "Boulder_High"
high.scale = (1.3, 1.0, 0.8)
bpy.ops.object.transform_apply(scale=True)
for name, kind, size, strength in (("Lumps", "CLOUDS", 0.6, 0.25),
                                   ("Cracks", "VORONOI", 0.25, -0.06),
                                   ("Grain", "CLOUDS", 0.05, 0.015)):
    tex = bpy.data.textures.new(name, kind)
    if kind == "CLOUDS":
        tex.noise_scale = size
    else:
        tex.noise_scale = size
        tex.distance_metric = "DISTANCE"
    disp = high.modifiers.new(name, "DISPLACE")
    disp.texture = tex
    disp.strength = strength
    disp.texture_coords = "OBJECT"
apply_all(high)

# 2. Voxel remesh: even, watertight topology, as sculptors do between passes.
high.data.remesh_voxel_size = 0.02
bpy.ops.object.voxel_remesh()
print(f"High poly after voxel remesh:   {tris(high):5d} triangles")

# 3. Retopology: a simple low-poly cage, shrink-wrapped onto the sculpt.
#    (QuadriFlow, Object > Remesh > QuadriFlow, is the automatic alternative,
#    but it refused this displaced sculpt as "not manifold"; see the text.)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.6)
low = bpy.context.active_object
low.name = "Boulder_Low"
low.scale = (1.3, 1.0, 0.8)
bpy.ops.object.transform_apply(scale=True)
wrap = low.modifiers.new("Fit", "SHRINKWRAP")
wrap.target = high
wrap.wrap_method = "NEAREST_SURFACEPOINT"
wrap.offset = 0.004                       # sit just outside the sculpt
apply_all(low)
low.data.shade_smooth()
print(f"Low poly (shrink-wrapped cage): {tris(low):5d} triangles")
# 4. UVs, then bake the sculpt's detail into a normal map on the low poly.
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
bpy.ops.object.mode_set(mode="OBJECT")
mat = bpy.data.materials.new("Boulder")
img = bpy.data.images.new("Boulder_Normal", 512, 512)
img.colorspace_settings.name = "Non-Color"
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = img
mat.node_tree.nodes.active = node
low.data.materials.append(mat)
scene.render.engine = "CYCLES"
scene.cycles.samples = 1
scene.render.bake.use_selected_to_active = True
scene.render.bake.cage_extrusion = 0.12     # must reach past the deepest cracks
scene.render.bake.margin = 8
bpy.ops.object.select_all(action="DESELECT")
high.select_set(True); low.select_set(True)
bpy.context.view_layer.objects.active = low
bpy.ops.object.bake(type="NORMAL")
os.makedirs("textures", exist_ok=True)
# Texels a ray missed stay black (0, 0, 0); a good bake has almost none.
import numpy as np
px = np.empty(512 * 512 * 4, dtype=np.float32)
img.pixels.foreach_get(px)
rgb = px.reshape(-1, 4)[:, :3]
print(f"Black (missed) texels: {np.mean(rgb.sum(axis=1) < 0.05):.2%}")
img.filepath_raw = "textures/Boulder_Normal.png"
img.file_format = "PNG"
img.save()

# Use the map, so the low poly looks like the sculpt.
nmap = mat.node_tree.nodes.new("ShaderNodeNormalMap")
mat.node_tree.links.new(node.outputs["Color"], nmap.inputs["Color"])
mat.node_tree.links.new(nmap.outputs["Normal"], mat.node_tree.nodes["Principled BSDF"].inputs["Normal"])
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.30, 0.28, 1)
print(f"The game mesh has {tris(high) / tris(low):.0f} times fewer triangles; the map keeps the detail")
bpy.ops.wm.save_as_mainfile(filepath="boulder.blend")
```

Output:

```text
High poly after voxel remesh:   38288 triangles
Low poly (shrink-wrapped cage):   320 triangles
Black (missed) texels: 0.00%
The game mesh has 120 times fewer triangles; the map keeps the detail
```

![Left: the 38,288-triangle sculpt. Right: the 320-triangle game mesh wearing the baked normal map. The silhouette is simpler, but the lumps and cracks read almost the same under light.](images/blender/fig_boulder.png)

Three points from this run:

1. **QuadriFlow refused the sculpt.** An earlier version used QuadriFlow for the retopology. It rejected the displaced, voxel-remeshed boulder with *"The mesh needs to be manifold and have face normals that point in a consistent direction"*, even after recalculating normals and although a check found no non-manifold edges and one connected piece. It works on many meshes, but it is fussy; the shrink-wrapped cage is the dependable fallback.
2. **Extrusion had to reach the cracks.** The cracks go deep below the low poly's surface. With a small cage extrusion, rays would start inside the sculpt and miss. At 0.12 m no texel was missed, which the script checks by counting black texels.
3. **The ratio.** The game mesh has 120 times fewer triangles. That is typical: sculpts are 100 to 1,000 times denser than the meshes that ship.

### 17.6 Common sculpting and retopology mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Sculpting on unapplied scale | Brushes stretch or behave unevenly | Apply scale before sculpting |
| Detail smaller than the polygons | Brush strokes look jagged | Remesh finer, or add Multires levels |
| Retopo mesh floating off the surface | Bake shows waviness | Snap to faces; Shrinkwrap with a small offset |
| Retopo too dense where it does not show | Wasted budget | Spend polygons on the silhouette only |
| Baking with a cage that misses deep areas | Black spots or holes in the normal map | More extrusion, a cage object, or max ray distance |

### Exercises

1. **Brush practice.** Voxel-remesh a cube at 0.02 m and sculpt a stone with Clay Strips, Scrape and Crease in ten minutes. Then voxel-remesh it at 0.01 m and add grain with the Draw brush and a noise texture. Note the triangle count at each stage.
2. **Multires workflow.** Take the 320-triangle boulder, add a Multiresolution modifier, subdivide three times, and sculpt extra cracks at the highest level. Bake a normal map from the highest level to the base level using **Bake from Multires** in the Bake panel (Cycles).
3. **LODs for scenery.** Decimate the high-poly boulder to 1,000, 320 and 80 triangles and bake each from the sculpt. At what screen size does each still look right, and which would you use for a field of a hundred rocks?

## Chapter 18: Texture painting, decals and trim sheets

Baking turns procedural materials and sculpts into textures. Painting adds the hand-made story on top: a number on the hull, oil running from a joint, rust where rain collects. This chapter covers Blender's Texture Paint mode, the coordinate journey from a point on the model to a pixel in the texture, decals, vertex colours and **trim sheets**, the technique game environment artists use to texture large areas with one small texture.

### 18.1 Texture Paint mode

Open the **Texture Paint** workspace. The left is an Image Editor in Paint mode; the right a viewport in Texture Paint mode. Paint on either.

1. The object needs UVs and a material with an Image Texture node holding the image to paint, selected as the active node. If it has none, the **Texture Slots** panel in the Tool settings offers **+ > Base Color** to create one.
2. Choose a brush (**Draw**, **Soften**, **Smear**, **Clone**, **Fill**, **Mask**) and set colour, radius (F) and strength (Shift+F).
3. **Stroke** settings control spacing and smoothing; **Falloff** shapes the brush edge.
4. Turn on **Symmetry** in X for symmetric models.
5. Use a **Texture** in the brush to paint patterns, and set its mapping to **Stencil** to place an image over the view and paint through it: the way to put a logo or number on a model.
6. Save the image when you finish (**Image > Save**, or Alt+S in the Image Editor). Unsaved paint is lost when Blender closes, and the asterisk on the Image menu warns you.

**Projection painting** happens automatically in the viewport: you paint on the screen and Blender projects the paint onto the surface through the UVs. **Occlude** and **Backface Culling** in the brush's options stop paint going through to hidden faces.

### 18.2 From a point on the model to a pixel

Painting tools, decal systems and bullet-hole effects in engines all solve the same problem: given a point on the surface, which pixel of the texture is it? The answer takes three steps:

1. Find the **closest point on the mesh** and the face it lies on.
2. Find its **barycentric coordinates** in that face's triangle: how much of each corner it is made of.
3. Blend the corners' **UV coordinates** with the same weights, then multiply by the texture size.

The script does exactly that, then paints a white roundel with a red centre at the point on the Walker's torso side:

```python
# file: paint_decal.py
"""Chapter 18: find where a 3D point lands in the texture, then paint a decal there."""
import numpy as np
import bpy
from mathutils import Vector
from mathutils.geometry import barycentric_transform

bpy.ops.wm.open_mainfile(filepath="walker_baked.blend")
walker = bpy.data.objects["Walker"]
me = walker.data
uv = me.uv_layers.active.data

def uv_at(point):
    """Closest surface point -> its triangle -> barycentric blend of the corner UVs."""
    ok, loc, normal, index = walker.closest_point_on_mesh(point)
    poly = me.polygons[index]
    loops = list(poly.loop_indices)
    for i in range(1, len(loops) - 1):               # fan-split the face into triangles
        tri = (loops[0], loops[i], loops[i + 1])
        cos = [me.vertices[me.loops[l].vertex_index].co for l in tri]
        uvs = [uv[l].uv.to_3d() for l in tri]
        w = barycentric_transform(loc, *cos, *uvs)    # same weights, in UV space
        if all(-1e-4 <= c <= 1 + 1e-4 for c in (w.x, w.y)) or i == len(loops) - 2:
            return Vector((w.x, w.y)), loc
    return None, loc

# A target on the torso's left side panel, behind and above the gun mount.
target = Vector((0.36, 0.2, 1.48))
uv_point, surface = uv_at(target)
img = bpy.data.images["Walker_BaseColor"]
w, h = img.size
px = np.empty(w * h * 4, dtype=np.float32)
img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
cx, cy = uv_point.x * w, uv_point.y * h
yy, xx = np.mgrid[0:h, 0:w]
dist = np.hypot(xx - cx, yy - cy)
ring = (dist > 5) & (dist < 9)                       # a white roundel, 18 px across
dot = dist <= 3
px[ring, :3] = (0.95, 0.95, 0.95)
px[dot, :3] = (0.75, 0.05, 0.05)
img.pixels.foreach_set(px.ravel())
img.filepath_raw = "textures/Walker_BaseColor_decal.png"
img.save()
print("surface point", tuple(round(c, 3) for c in surface),
      "-> UV", tuple(round(c, 4) for c in uv_point), "-> pixel", (int(cx), int(cy)),
      f"| painted {int(ring.sum() + dot.sum())} pixels")
```

Output:

```text
surface point (0.35, 0.2, 1.48) -> UV (0.5529, 0.0401) -> pixel (283, 20) | painted 204 pixels
```

![The roundel painted by the script, on the torso's left side behind the gun mount. The script found the pixel for a 3D point through the closest face, its barycentric weights and its corner UVs.](images/blender/fig_decal.png)

`mathutils.geometry.barycentric_transform` does the barycentric blending: given a point in one triangle, it returns the matching point in another, here the triangle's UVs as 3D points with zero Z. Faces with more than three corners are split into a fan of triangles first.

### 18.3 Decals

A **decal** is a separate piece of geometry or a projected image that adds detail on top of a surface, so the base texture can stay generic and reusable. Two kinds are common:

1. **Mesh decals**: small planes floating a millimetre above the surface, with an alpha-masked texture of a number, a warning label or a crack. Shrinkwrap them to the surface (offset 0.001 m) and use alpha clip in the material. They are cheap and work in every engine.
2. **Projected decals** in the engine itself (Unity URP and HDRP Decal Projectors, Unreal Decal Actors, Godot's Decal node) project a texture onto whatever is underneath at run time, including blood and bullet holes.

Decal sheets put many decals in one texture, so all of an asset's decals share one material and one draw call.

### 18.4 Trim sheets

A **trim sheet** is a texture divided into horizontal strips, each a seamless, tiling surface: a painted panel, a hazard stripe, a row of bolts, a rubber seal. Instead of unwrapping every asset onto its own texture, you place each face's UVs onto the strip that suits it, stretched along U as far as you like because the strips tile horizontally. One 512 or 1,024 px trim sheet can texture a whole level's crates, walls, doors and machines at high texel density, and they all share one material.

The script paints a four-strip trim sheet with NumPy, builds a crate whose sides map to the panel strip, whose lid rim maps to the hazard strip and whose lid maps to the rubber strip, and adds a vertex-colour tint:

```python
# file: trim_sheet_crate.py
"""Chapter 18: paint a trim sheet with NumPy, map a crate onto it, tint with vertex colour."""
import json
import os
import struct
import numpy as np
import bmesh
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
W = H = 512
os.makedirs("textures", exist_ok=True)

# 1. The trim sheet: horizontal strips, each a reusable surface (V ranges below).
STRIPS = {                      # name: (v_min, v_max)
    "plate":   (0.00, 0.50),    # big painted panel
    "hazard":  (0.50, 0.625),   # yellow and black stripes
    "bolts":   (0.625, 0.75),   # a row of bolt heads
    "rubber":  (0.75, 1.00),    # dark rubber seal
}
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
v, u = y / H, x / W
rgb = np.zeros((H, W, 3), np.float32)
rng = np.random.default_rng(7)
grain = rng.normal(0, 0.02, (H, W, 1)).astype(np.float32)
def band(name):
    lo, hi = STRIPS[name]
    return (v >= lo) & (v < hi)
rgb[band("plate")] = (0.20, 0.33, 0.25)                            # olive paint
edge = band("plate") & ((v % 0.5 < 0.012) | (v % 0.5 > 0.488))     # panel lines
rgb[edge] = (0.08, 0.10, 0.09)
stripes = ((u * 8 + v * 8) % 1.0) < 0.5
rgb[band("hazard") & stripes] = (0.85, 0.65, 0.05)
rgb[band("hazard") & ~stripes] = (0.05, 0.05, 0.05)
rgb[band("bolts")] = (0.30, 0.30, 0.32)
cx = (u * 16) % 1.0 - 0.5
cy = ((v - 0.625) / 0.125) - 0.5
rgb[band("bolts") & (cx ** 2 + cy ** 2 < 0.09)] = (0.65, 0.65, 0.68)
rgb[band("rubber")] = (0.06, 0.06, 0.06)
rgb = np.clip(rgb + grain, 0, 1)
img = bpy.data.images.new("TrimSheet", W, H)
img.pixels.foreach_set(np.concatenate([rgb, np.ones((H, W, 1), np.float32)], 2).ravel())
img.filepath_raw = "textures/TrimSheet.png"; img.file_format = "PNG"; img.save()

# 2. A crate whose faces take their UVs from strips: sides on the plate,
#    the top rim on the hazard strip. Same texture, any size of crate.
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(1.2, 0.8, 0.8), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, 0.4), verts=bm.verts)
top = [f for f in bm.faces if f.normal.z > 0.9]
bmesh.ops.inset_region(bm, faces=top, thickness=0.08)               # rim around the lid
uv_layer = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    n = f.normal
    if n.z > 0.9 and f not in top:                                   # rim faces
        strip, scale = "hazard", 1.0
    elif n.z > 0.9:                                                  # the lid itself
        strip, scale = "rubber", 1.0
    else:
        strip, scale = "plate", 1.0
    lo, hi = STRIPS[strip]
    # Planar projection along the face's dominant axis, U in metres.
    axis = max(range(3), key=lambda i: abs(n[i]))
    a, b = [i for i in range(3) if i != axis]
    for loop in f.loops:
        co = loop.vert.co
        s_coord = (co[a] + 1.0) / 2.0 * scale                        # wraps on U
        t_coord = (co[b] - min(l.vert.co[b] for l in f.loops)) / max(
            1e-6, max(l.vert.co[b] for l in f.loops) - min(l.vert.co[b] for l in f.loops))
        loop[uv_layer].uv = (s_coord, lo + (hi - lo) * t_coord)
me = bpy.data.meshes.new("Crate"); bm.to_mesh(me); bm.free()
crate = bpy.data.objects.new("Crate", me)
bpy.context.scene.collection.objects.link(crate)

# 3. A colour attribute ("vertex colours") tints the paint per vertex,
#    so one material gives many crate variants. Corner domain = per face corner.
col = me.color_attributes.new("Tint", "BYTE_COLOR", "CORNER")
for i, loop in enumerate(me.loops):
    z = me.vertices[loop.vertex_index].co.z
    col.data[i].color = (1.0, 1.0, 1.0, 1.0) if z > 0.2 else (0.7, 0.7, 0.7, 1.0)  # darker base
mat = bpy.data.materials.new("Trim")
nt = mat.node_tree
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
attr = nt.nodes.new("ShaderNodeVertexColor"); attr.layer_name = "Tint"
mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
mul.inputs["Factor"].default_value = 1.0
nt.links.new(tex.outputs["Color"], mul.inputs["A"])
nt.links.new(attr.outputs["Color"], mul.inputs["B"])
nt.links.new(mul.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
me.materials.append(mat)

# 4. Export and confirm the glTF carries both UVs and vertex colours.
bpy.ops.object.select_all(action="DESELECT"); crate.select_set(True)
os.makedirs("export", exist_ok=True)
bpy.ops.export_scene.gltf(filepath="export/crate.glb", export_format="GLB",
                          use_selection=True, export_vertex_color="ACTIVE")
with open("export/crate.glb", "rb") as f:
    f.read(12); n, _ = struct.unpack("<I4s", f.read(8)); gltf = json.loads(f.read(n))
attrs = sorted(gltf["meshes"][0]["primitives"][0]["attributes"])
print("TrimSheet.png", f"{W}x{H}", "strips:", ", ".join(STRIPS))
print("Crate:", len(me.polygons), "faces | glTF attributes:", attrs)
bpy.ops.wm.save_as_mainfile(filepath="crate.blend")
```

Output:

```text
TrimSheet.png 512x512 strips: plate, hazard, bolts, rubber
Crate: 10 faces | glTF attributes: ['COLOR_0', 'NORMAL', 'POSITION', 'TEXCOORD_0']
```

![The 512 px trim sheet the script painted: from the bottom, the olive panel strip (half the sheet), hazard stripes, bolt heads, and rubber.](images/blender/fig_trimsheet.png)

![The crate textured only from the trim sheet: panel strip on the sides, hazard stripes on the lid's rim, rubber on the lid, and a darker vertex-colour tint on the lower half.](images/blender/fig_crate.png)

How the UVs were made: each face is projected along its dominant axis, U comes from the face's horizontal position in metres (so the panel texture keeps the same scale on any size of crate) and V is squeezed into the strip's range. In the interface you would select faces, unwrap them with **Follow Active Quads** or **Project from View**, then scale and move their UVs vertically into the strip, often with the help of a trim-sheet add-on.

### 18.5 Vertex colours

A **colour attribute** (vertex colours) stores a colour per vertex or per face corner. It is free texture-wise and exports to glTF as the `COLOR_0` attribute, as the crate's export shows. Games use vertex colours for:

1. **Tinting** one material differently per asset or per region, as the crate does.
2. **Masks** that blend materials, such as moss on the tops of rocks, read in the engine's shader.
3. **Baked ambient occlusion** on low-end platforms, without a texture.
4. **Wind and animation data** for foliage shaders.

Paint them in **Vertex Paint** mode or set them from Python as the script does. Choose the **Face Corner** domain when neighbouring faces need different colours at the same vertex, and **Vertex** when colours should blend smoothly. The glTF exporter writes the active colour attribute when **Use Vertex Color** is set to Active in its Data options, as the script's `export_vertex_color="ACTIVE"` does.

### 18.6 Common painting mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Forgetting to save the image | Paint gone after reopening | Image > Save; Image > Save All Images |
| Painting on overlapping UVs | Paint appears in two places | Unique UVs for painted assets |
| Painting at low texel density | Blurry strokes | Paint on a larger image, then downscale |
| Stencil distorts on curved surfaces | Logos stretched | Paint from a view facing the surface |
| Vertex colour not exported | Engine shows no tint | Enable vertex colour export; check the engine's shader reads it |

### Exercises

1. **A painted number.** In Texture Paint mode, load an image of the number "07" as a stencil brush texture and paint it on the Walker's torso front. Save the base colour image and re-export the `.glb`.
2. **Bullet holes.** Extend the decal script into a function `paint_hit(point, radius_px)` that darkens a small disc and lightens a ring around it, and call it for ten random points on the torso surface found with ray casts from random directions.
3. **A trim-sheet door.** Model a 1 × 2 m door with a frame, using only the trim sheet: the panel strip for the door, the bolt strip for the hinge side and the rubber strip for the frame. Keep the panel's texture scale the same as on the crate.

## Chapter 19: Optimization and performance budgets

An asset can be correct and still be too expensive. Frame time is shared by everything on screen, and memory by everything loaded, so every asset has to fit a budget. This chapter measures the four costs a Blender asset carries into a game, geometry, draw calls, textures and animation, and shows how to cut each without visible loss.

### 19.1 What things cost

| Cost | Driven by | Measure in Blender | Typical fix |
| --- | --- | --- | --- |
| Vertex processing | GPU vertex count, bone influences | The 5.6 script; Statistics overlay | LODs, fewer seams and hard edges, fewer influences |
| Pixel processing | Screen coverage, shader complexity, overdraw | Not directly; engine profilers | Opaque over transparent; simpler materials |
| Draw calls | Objects × materials | Count material slots per object | Merge meshes and materials; atlases; instancing |
| Texture memory | Resolution, format, mipmaps | Image sizes; the 19.3 script | Smaller textures, GPU compression, sharing |
| Animation memory | Channels × keys | The 19.5 script | Optimise animation size, lower sampling |
| Download size (web) | All of the above in the file | File size | Draco or meshopt, KTX2 or WebP textures |

The engine's profiler is the final judge: Unity's Frame Debugger and Profiler, Unreal's `stat unit` and Insights, Godot's Monitors and Visual Profiler, and the browser's performance tools for three.js. Blender's job is to deliver assets that start within budget.

### 19.2 Levels of detail, properly

Chapter 5 made one LOD. A full chain, named the way engines expect:

```python
# file: lod_chain.py
"""Chapter 19: build an LOD chain, name it for engines, and measure each level."""
import os
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
walker = bpy.data.objects["Walker"]
rig = bpy.data.objects["WalkerRig"]
walker.name = "Walker_LOD0"                        # Unity groups _LOD0, _LOD1, ...

def tris(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    return n

levels = [walker]
for level, ratio in ((1, 0.5), (2, 0.25), (3, 0.1)):
    lod = walker.copy()
    lod.data = walker.data.copy()                  # keeps UVs, materials, vertex groups
    lod.name = f"Walker_LOD{level}"
    bpy.context.scene.collection.objects.link(lod)
    dec = lod.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = ratio
    dec.use_collapse_triangulate = True
    # Decimate must run before the Armature modifier, or it would decimate the pose.
    lod.modifiers.move(len(lod.modifiers) - 1, 0)
    bpy.context.view_layer.objects.active = lod
    bpy.ops.object.modifier_apply(modifier="Decimate")
    levels.append(lod)

# Screen-size thresholds: switch when the object fills less than this share of the screen.
SCREEN = {0: 0.40, 1: 0.18, 2: 0.08, 3: 0.02}
os.makedirs("export", exist_ok=True)
for ob in levels:
    lv = int(ob.name[-1])
    print(f"{ob.name}: {tris(ob):5d} triangles, {len(ob.data.vertices):4d} vertices, "
          f"use above {SCREEN[lv]:.0%} of screen height")

bpy.ops.object.select_all(action="DESELECT")
for ob in levels + [rig]:
    ob.select_set(True)
bpy.ops.export_scene.fbx(filepath="export/walker_lods.fbx", use_selection=True,
                         apply_scale_options="FBX_SCALE_ALL", add_leaf_bones=False,
                         use_armature_deform_only=True, bake_anim=False)
print(f"walker_lods.fbx: {os.path.getsize('export/walker_lods.fbx') // 1024} KB, "
      f"{len(levels)} meshes sharing one skeleton")
```

Output:

```text
Walker_LOD0:  1920 triangles,  996 vertices, use above 40% of screen height
Walker_LOD1:   960 triangles,  516 vertices, use above 18% of screen height
Walker_LOD2:   480 triangles,  276 vertices, use above 8% of screen height
Walker_LOD3:   192 triangles,  132 vertices, use above 2% of screen height
walker_lods.fbx: 204 KB, 4 meshes sharing one skeleton
```

![The LOD chain side by side: LOD0 at 1,920 triangles, then 960, 480 and 192. At the distances each is used, the differences are invisible; up close, LOD3 has lost its rounded edges and its sensor has become a block.](images/blender/fig_lods.png)

Points to notice:

1. **Decimate before the Armature modifier.** The script moves the Decimate modifier to the top of each LOD's stack before applying it, so it reduces the rest mesh, not a posed one.
2. **Copies keep UVs, materials and vertex groups**, so every LOD shares the same textures and skeleton. The FBX contains four meshes and one skeleton.
3. **Screen-size thresholds** are a starting point: switch from LOD0 to LOD1 when the character fills less than about 40% of the screen's height, and so on. Unity's LOD Group, Unreal's LOD settings and Godot's automatic LOD all use screen size this way.
4. **Godot and Unreal can generate LODs on import** from LOD0 alone, often well enough for props. Hand-made or hand-checked LODs remain worth it for hero characters.

### 19.3 Texture memory

Texture memory surprises people because the file size on disk says little about the cost on the GPU:

```python
# file: texture_budget.py
"""Chapter 19: what textures really cost in GPU memory."""

def texture_mb(size, bytes_per_pixel, mipmaps=True):
    base = size * size * bytes_per_pixel
    return base * (4 / 3 if mipmaps else 1) / (1024 * 1024)   # a mip chain adds a third

FORMATS = {            # bytes per pixel on the GPU
    "RGBA8 (uncompressed)": 4.0,
    "BC7 / ASTC 4x4": 1.0,          # 16 bytes per 4x4 block
    "BC1 / ETC2 RGB": 0.5,          # 8 bytes per 4x4 block, no alpha
}
print(f"{'size':>5s} " + " ".join(f"{name:>22s}" for name in FORMATS))
for size in (512, 1024, 2048, 4096):
    print(f"{size:5d} " + " ".join(f"{texture_mb(size, bpp):19.2f} MB" for bpp in FORMATS.values()))

# The Walker ships three 512 px maps (base colour, packed metal-rough, normal).
walker = 3 * texture_mb(512, 4.0)
print(f"\nWalker, 3 maps at 512 px, uncompressed: {walker:.2f} MB; "
      f"BC7: {3 * texture_mb(512, 1.0):.2f} MB")
print(f"A crowd of 40 Walkers shares those textures: still {walker:.2f} MB, "
      f"not {40 * walker:.0f} MB")
```

Output:

```text
 size   RGBA8 (uncompressed)         BC7 / ASTC 4x4         BC1 / ETC2 RGB
  512                1.33 MB                0.33 MB                0.17 MB
 1024                5.33 MB                1.33 MB                0.67 MB
 2048               21.33 MB                5.33 MB                2.67 MB
 4096               85.33 MB               21.33 MB               10.67 MB
Walker, 3 maps at 512 px, uncompressed: 4.00 MB; BC7: 1.00 MB
A crowd of 40 Walkers shares those textures: still 4.00 MB, not 160 MB
```

A 4,096 px texture uncompressed costs 85 MB of GPU memory with mipmaps, more than a whole mobile game's texture budget. GPU compression formats cut that by four to eight times: **BC7** (desktop and consoles) and **ASTC** (mobile) keep good quality at one byte per pixel; **BC1** and **ETC2** halve that again for maps without alpha. Engines compress on import, so in Blender you choose the resolution and the engine chooses the format; for the web, KTX2 with Basis Universal carries GPU-compressed textures in the file.

Sharing matters most: forty Walkers on screen use the same three textures, so the texture memory does not grow with the crowd, only the per-instance data does.

### 19.4 Draw calls: merging and atlases

Every object-and-material combination is usually one draw call, and draw calls cost CPU time in most engines. Static props that are always seen together can be merged:

```python
# file: atlas_merge.py
"""Chapter 19: merge five kit plates into one object and one material: fewer draw calls."""
import os
import runpy
import bpy

kit = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrap_kit.py"),
                     run_name="scrap_kit")
kit["reset"]()
plates = []
for i, seed in enumerate((1, 2, 3, 42, 99)):
    plate = kit["make_plate"](seed)
    plate.location.x = i * 1.2
    mat = bpy.data.materials.new(f"Plate_{seed}_Mat")          # one material each
    plate.data.materials.append(mat)
    plates.append(plate)

def draw_calls(objects):
    """Roughly one draw call per object per material slot that has faces."""
    return sum(len({p.material_index for p in ob.data.polygons}) for ob in objects)

print("before:", len(plates), "objects,", len(bpy.data.materials), "materials,",
      draw_calls(plates), "draw calls")

# Merge: one shared material (in a real kit, its texture is an atlas of all five).
shared = bpy.data.materials.new("Kit_Atlas")
for plate in plates:
    plate.data.materials.clear()
    plate.data.materials.append(shared)
bpy.ops.object.select_all(action="DESELECT")
for plate in plates:
    plate.select_set(True)
bpy.context.view_layer.objects.active = plates[0]
bpy.ops.object.join()
merged = bpy.context.active_object
merged.name = "Kit_Merged"
for mat in [m for m in bpy.data.materials if m.users == 0]:
    bpy.data.materials.remove(mat)
print("after: ", 1, "object, ", len(bpy.data.materials), "material, ",
      draw_calls([merged]), "draw call,", sum(len(p.vertices) - 2 for p in merged.data.polygons),
      "triangles")
```

Output:

```text
before: 5 objects, 5 materials, 5 draw calls
after:  1 object,  1 material,  1 draw call, 1100 triangles
```

Five plates with five materials were five draw calls; joined into one object with one material they are one. In a real kit, the shared material's texture is an **atlas**: the five plates' textures packed into one image, with each plate's UVs moved into its region. Bake each plate into its region of one image (chapter 8) or use the trim-sheet approach (chapter 18) from the start.

Merging has costs: a merged object is culled as a whole, so off-screen parts are still drawn, and it cannot be moved part by part. Merge things that are close together and static. For many copies of the same mesh, use **instancing** instead: linked duplicates in Blender export to glTF as one mesh referenced by many nodes, and the exporter's **GPU Instances** option writes the `EXT_mesh_gpu_instancing` extension for engines that support it.

### 19.5 Animation size

Sampled animation stores a key for every frame on every channel, including channels that never change, such as every bone's scale. The exporter can remove them:

```python
# file: anim_size.py
"""Chapter 19: how export settings change animation data size in a .glb."""
import json
import os
import struct
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
bpy.ops.object.select_all(action="DESELECT")
for name in ("Walker", "WalkerRig"):
    bpy.data.objects[name].select_set(True)

def animation_kb(path):
    """Bytes of the accessors that animation samplers read (times and values)."""
    with open(path, "rb") as f:
        f.read(12); n, _ = struct.unpack("<I4s", f.read(8)); g = json.loads(f.read(n))
    used = {a for anim in g["animations"] for s in anim["samplers"]
            for a in (s["input"], s["output"])}
    sizes = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}
    total = sum(g["accessors"][a]["count"] * sizes[g["accessors"][a]["type"]] * 4 for a in used)
    channels = sum(len(anim["channels"]) for anim in g["animations"])
    return total / 1024, channels

CASES = {
    "every frame, all channels": dict(export_frame_step=1, export_optimize_animation_size=False),
    "every frame, optimised":    dict(export_frame_step=1, export_optimize_animation_size=True),
    "every 2nd frame, optimised": dict(export_frame_step=2, export_optimize_animation_size=True),
}
os.makedirs("export", exist_ok=True)
for label, opts in CASES.items():
    path = "export/anim_test.glb"
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_force_sampling=True, export_def_bones=True,
                              export_image_format="NONE", **opts)
    kb, channels = animation_kb(path)
    print(f"{label:28s} {channels:3d} channels, animation data {kb:5.1f} KB, "
          f"file {os.path.getsize(path) / 1024:6.1f} KB")
```

Output:

```text
every frame, all channels     66 channels, animation data  24.8 KB, file  140.5 KB
every frame, optimised        66 channels, animation data   8.5 KB, file  124.1 KB
every 2nd frame, optimised    66 channels, animation data   4.7 KB, file  120.6 KB
```

The **Optimize Animation Size** option (`export_optimize_animation_size`) removes keys that repeat the same value, cutting the Walker's animation data from 24.8 KB to 8.5 KB with no visible change. Exporting every second frame (`export_frame_step=2`) roughly halves it again; the engine interpolates between keys, so for a mechanical walk the loss is invisible, but fast motion such as a punch can lose its snap. The total file barely changes here because the textures dominate the Walker's file size, but for a character with fifty clips the animation can be most of the download.

### 19.6 An optimization checklist

1. Triangles and GPU vertices inside budget at LOD0; an LOD chain for anything seen at a distance.
2. One material per asset where possible; static clusters merged; repeated props instanced.
3. Texture resolution matched to texel density and screen size; data maps packed (ORM); textures shared across variants; tints by vertex colour.
4. No transparency where opaque or alpha clip will do.
5. Bone influences limited to four (two on low-end mobile); deforming bones only.
6. Animation optimised and sampled at the lowest rate that still reads well.
7. Web: mesh and texture compression applied after export, and the result tested.

### Exercises

1. **Per-LOD textures.** Distant LODs do not need full-resolution textures. Make a copy of the Walker's textures at 128 px for LOD3 and assign them to a duplicated material. Estimate the memory saved for a crowd of 100 Walkers if 80 of them are at LOD3 at any time, and explain why engines' mipmaps already give you most of this saving.
2. **Atlas bake.** Give each of the five merged plates its own UV region (a 2 × 3 grid of cells in UV space) and bake a different procedural colour into each region of one 1,024 px atlas. Check in Material Preview that each plate shows its own colour.
3. **Budget report.** Combine the audit, GPU-vertex, texture-memory and animation-size scripts into one report function that prints a one-page budget summary for any `.blend` file, and run it on the Walker.

## Appendix A: Exercise solutions

Solutions that include an output block were run with the `bpy` module 5.3.1, from the project folder after the chapter scripts, like every listing in the book. Code without an output block was not run and is marked so.

### Chapter 1

**1.1 Custom workspace.** Duplicate the Layout workspace (double-click its tab to rename it, right-click for Duplicate), then split areas by dragging from corners and set each area's editor type. In the small viewport press Numpad 0 and, in its sidebar's View tab, tick **Lock Camera to View** only if you want navigation to move the camera; otherwise just leave it in camera view. **File > Defaults > Save Startup File** saves the whole current file as the startup file: every workspace and area, but also the scene contents, render settings and units. Clear the scene first if you do not want its objects to appear in every new file.

**1.2 Find it with F3.** Search "shade smooth" (Object > Shade Smooth, no default shortcut), "apply scale" (Ctrl+A shows the Apply menu with Scale in it) and "wireframe" (toggling wireframe shading, which the Z shading pie also offers). The exact shortcut F3 displays depends on your keymap, which is why the exercise asks you to read it from F3 rather than memorise a list.

**1.3 Read the Info log.** Operators that do not depend on the mouse replay exactly: adding the sphere and setting the scale with typed values. Steps that depend on interactive state may not: a scale done by dragging logs the final value, so it replays, but creating a material logs `bpy.ops.material.new()`, which acts on the *active* object at the time you run it; if the sphere is not active the material goes elsewhere. Setting the colour logs a direct property assignment through `bpy.data.materials["Material.001"]`, which fails if the new material gets a different name. This is why scripts should use the data API with explicit names rather than replayed operators.

**1.4 Statistics and overlays.** The monkey has 968 triangles (500 faces, mostly quads). At Subdivision level 2 each quad becomes 16 quads, so the count grows about sixteen times, not four: each level multiplies faces by four, and two levels multiply by sixteen. It is not exactly sixteen because the monkey's triangles subdivide into three quads at the first level, not four, so a mesh with triangles grows by a slightly different factor.

**1.5 Quick Favorites.** There is nothing to check beyond the habit. The point is that the four commands you will use dozens of times an hour sit behind one key wherever the mouse is, with no menus.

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

**2.4 Snap a socket.** With vertex snapping, the median of the cap's selected vertices is the cap centre. For the Walker as built, the left gun's barrel is 0.55 m long centred at y = −0.10, so its front cap centre is at (0.45, −0.375, 1.32). Parent the Empty to the gun with Ctrl+P > Object (Keep Transform) so it stays there.

**2.5 Batch rename.** In Batch Rename choose Data Type Objects, Type Set Name, Method Prefix, Text `WLK_`. Prefixes help when assets from many sources share one level and names collide, or when engine tools filter by prefix (`UCX_`, `SM_`, `SK_`). They get in the way when scripts or engine code look objects up by exact name, and when the asset's own collection or file already makes its ownership clear.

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

**3.4 Torso by hand.** Typed values put the vertices exactly at ±0.35, ±0.30 and 1.07 to 1.57 m. A dragged move snaps to whatever the mouse lands on and is usually a few millimetres off; that error carries into every part snapped to the torso, and bevels and symmetry then show small mismatches at the joins.

**3.5 Spin a wheel hub.** With 8 profile vertices there are 7 profile edges, so 16 steps give 7 × 16 = 112 faces once the doubled seam vertices are merged (Merge by Distance). If the profile ends on the axis, the end faces become triangles, which is fine for a hub.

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

**4.4 A vent with booleans.** One boolean with a five-part cutter gives five slots, but leaves an n-gon around each; after triangulating and Tris to Quads the panel ends up with roughly as many faces as the Array version, but with no separate objects. The Array version stays editable (count, spacing), which is why the Walker uses it.

**4.5 Bevel weights in Python.** The `bevel_weight_edge` attribute is an edge-domain float; set it per edge and switch the modifier to Weight. Only the four outer vertical corners are marked; the window recess's vertical edges are excluded by their Y position:

```python
# file: sol_bevel_weights.py
"""Solution 4.5: bevel only the torso's vertical corner edges, using bevel weights."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker.blend")          # the chapter 3 blockout
torso = bpy.data.objects["Torso"]
me = torso.data
attr = me.attributes.get("bevel_weight_edge") or me.attributes.new(
    "bevel_weight_edge", "FLOAT", "EDGE")
marked = 0
for edge in me.edges:
    a, b = (me.vertices[i].co for i in edge.vertices)
    direction = (b - a).normalized()
    vertical = abs(direction.z) > 0.99 and abs(a.y) > 0.29    # outer corners, not the window
    attr.data[edge.index].value = 1.0 if vertical else 0.0
    marked += vertical
bev = torso.modifiers.new("Bevel", "BEVEL")
bev.limit_method = "WEIGHT"
bev.width, bev.segments = 0.03, 3
deps = bpy.context.evaluated_depsgraph_get()
ev = torso.evaluated_get(deps); m = ev.to_mesh()
print(f"edges weighted: {marked} of {len(me.edges)} | faces before {len(me.polygons)}, "
      f"after bevel {len(m.polygons)}")
ev.to_mesh_clear()
```

Output:

```text
edges weighted: 4 of 20 | faces before 10, after bevel 34
```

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

**5.4 Count GPU vertices.** A flat-shaded sphere splits every vertex once per face around it, so its GPU count approaches its corner count. Smooth shading shares normals, so the GPU count drops to the Blender vertex count plus the vertices split by UV seams. Smart UV Project cuts a sphere into many islands, so seams add a large share. The lesson matches 5.6: smooth shading and few seams keep vertex counts close to Blender's.

**5.5 Box colliders.** A box per part has 12 triangles, half of the simplified hull's 24, and is the cheapest shape for physics. It fits the torso, pelvis and feet well. It fits the cylindrical guns and sensor poorly: a box around a cylinder adds empty corners where shots would hit air, and for a rolling or rotating part a box behaves wrongly. Use capsules or cylinders, or keep the hull, for round parts.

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

**6.4 Checker inspection.** With one seam and Angle Based Unwrap, the side's checker is even and the caps are discs with slightly stretched squares near their edges. Smart UV Project at 66 degrees cuts the side into four strips: the squares stay square, but tint changes appear at three extra places down the side where islands meet.

**6.5 Follow Active Quads.** Select one quad of the pipe, unwrap it with Unwrap first so it is square, make it active, select all, then U > Follow Active Quads. The pipe becomes one straight strip. A 2 m pipe should cover four repeats of the texture, so scale the strip along U until it spans 4 UV units; the image repeats because the texture's extension is set to Repeat.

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

**7.4 Real-world values.** Gold uses base colour (1.0, 0.77, 0.34), metallic 1, roughness 0.2, and its highlights take the gold colour. Rubber (0.03, metallic 0, roughness 0.9) shows a broad, faint, uncoloured highlight. Concrete (0.3, metallic 0, roughness 0.9) is lighter and matte. Under one light these three cover most of the range of real surfaces.

**7.5 A wear node group.** Select the Noise, Color Ramp, Map Range and Math nodes and press Ctrl+G. In the group's interface (the N sidebar inside the group, Group tab), add inputs Scale (driving the Noise's Scale) and Amount (driving the Color Ramp's first stop position through a Map Range) and outputs Mask and Roughness. The second material uses the same group with a different paint colour in its Mix node.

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
Walker_ORM.png 512x512 channel means R,G,B: [0.64 0.6  0.01]
```

The low blue mean reflects this version of the Walker's light wear: only small chips of bare metal show through the paint.

**8.2 Bake lighting.** Set up the chapter 11 lights, bake type **Combined** into a new image, then build a material with that image into an Emission shader (or use an unlit shader in the engine). Baked lighting is worth it for static objects on hardware that cannot afford real-time lights, such as mobile and web, and for soft global illumination that real-time lights cannot match. It costs texture memory, a unique non-overlapping UV layout, and the lighting can no longer change at run time.

**8.3 Resolution test.** Bake time grows with the pixel count, roughly four times per doubling of size, and PNG sizes grow similarly. From 3 m away on a typical screen, 512 and 1,024 look nearly identical for a 1.7 m character. For a web game, 512 or 1,024 is the sensible choice: smaller downloads and less GPU memory, with the difference visible only in close-ups.

**8.4 Exploded bake.** Exploding removes the dark contact shadows where the thighs enter the pelvis and the torso sits on the pelvis, and any light leaking between parts. For a mech whose parts really touch, the unexploded AO is more truthful at the joins; for parts that move apart in animation (a hatch that opens), the exploded bake avoids a baked-in shadow that would look wrong once they move. Many artists bake both and mix them.

**8.5 Missed texels.** Texels inside islands are those the AO bake wrote with a value above zero alpha or above the margin colour; compare the normal map against them. With extrusion 0 the Walker's high-poly copy pokes through the low poly at rounded corners and misses appear along edges; at 0.02 m almost none remain; at larger values, rays begin to hit neighbouring parts instead, which shows as wrong normals rather than black texels.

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

**9.4 A soft hose.** Automatic weights give each segment a broad falloff, and a 90 degree bend pinches on the inside of the bend. A few strokes of the Blur brush spread the transition over more loops, so the bend becomes an even arc. Adding loops near the joints helps more than any weight painting.

**9.5 Bone collections in Python.** Since Blender 4.0 an armature has `collections`; each bone collection has `assign(bone)` and `is_visible`:

```python
# file: sol_bone_collections.py
"""Solution 9.5: sort the Walker's bones into Deform and Controls bone collections."""
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_rig.blend")
arm = bpy.data.armatures["WalkerRig"]
deform = arm.collections.new("Deform")
controls = arm.collections.new("Controls")
for bone in arm.bones:
    (deform if bone.use_deform else controls).assign(bone)
controls.is_visible = False
visible = [b.name for b in arm.bones
           if any(c.is_visible for c in b.collections)]
print("Deform:", len(deform.bones), "| Controls:", len(controls.bones),
      "| visible now:", len(visible))
print("Controls:", sorted(b.name for b in controls.bones))
```

Output:

```text
Deform: 11 | Controls: 5 | visible now: 11
Controls: ['foot_ik.L', 'foot_ik.R', 'knee_pole.L', 'knee_pole.R', 'root']
```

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

**10.4 Overlap on the guns.** The contact sheet shows the guns dipping just after each heavy step instead of moving rigidly with the torso, which makes the mech read as heavier and the guns as mounted on something with give. Two degrees is enough; more looks loose.

**10.5 Graph Editor drill.** On the swing key (the peak of Z), drag the left handle toward the previous key and the right handle away, so the curve rises steeply and lowers gently. In Python, set the key's `handle_left_type` and `handle_right_type` to `"FREE"`, then move `handle_left` closer in time and `handle_right` further out, and call `fcurve.update()`.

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

**11.4 HDRI turntable.** The brightest area of an HDRI (usually the sun or a window) acts like a strong light; turning the Mapping node's Z rotation until it sits behind the key light makes the HDRI a rim and fill rather than a competing key.

**11.5 Icon renders.** Reuse the sprite solution's camera setup with `film_transparent = True`, an orthographic scale fitted to each plate's largest dimension, and a loop over the plates that hides all but one before each render.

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

**12.4 Round trip in FBX.** The FBX import adds leaf bones unless that option is off, may show the armature rotated by 90 degrees on X depending on the axis settings, and stores animation as takes. Triangles and materials usually match. glTF's round trip is cleaner because its coordinate convention is fixed by the standard.

**12.5 gltf-transform.** Meshopt and WebP typically shrink a textured character's file to well under half its size. The animation still plays in three.js as long as the `MeshoptDecoder` is registered with the loader (`loader.setMeshoptDecoder(MeshoptDecoder)`). These commands were not run for this book.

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

**13.4 Local to world.** For each Empty whose parent chain reaches the rig, set the frame, call `view_layer.update()`, and read `ob.matrix_world.translation`. For an Empty parented to a bone (parent type Bone), `matrix_world` already includes the bone's pose, so no extra maths is needed.

**13.5 Drop to the ground.** Build `BVHTree.FromObject(terrain, depsgraph)`, cast a ray straight down from (x, y, 100) for each crate, set the crate's location to the hit point, and align it with `normal.to_track_quat("Z", "Y")` converted to Euler. Half the crate's height along the normal keeps it sitting on, not in, the surface.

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

**14.4 Terrain normals.** Read face normals with `me.polygons.foreach_get("normal", arr)`; the slope is `degrees(arccos(nz))`. With this height function the steepest faces reach roughly 25 to 35 degrees, so a handful of faces get the second material. Assign it by setting `material_index` with `foreach_set`.

**14.5 Linked library.** With `link=True`, the squad file references the library's Walker. Changes to the library's mesh, material or actions appear when the squad file is reopened. The linked data is read-only in the squad file: you can move linked objects only through a library override (Object > Library Override), and you cannot edit the mesh at all there.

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

**15.4 Presets.** Define a `PropertyGroup` with `folder` and `budget`, add `presets: CollectionProperty(type=ExportPreset)` and `preset_index: IntProperty()` to the scene settings, write a `UIList` subclass whose `draw_item` shows the folder, and draw it with `layout.template_list("WALKER_UL_presets", "", settings, "presets", settings, "preset_index")`. Two small operators add and remove entries.

**15.5 A second module.** Create `checks.py` beside `__init__.py`, move the function, and write `from .checks import check_object`. The import must be relative because the extension is installed as `bl_ext.<repository>.walker_tools`; an absolute `import checks` would look for a top-level module that does not exist, or worse, find another add-on's module of the same name.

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

**16.4 Cable slack.** Spline Parameter's Factor runs from 0 to 1 along the curve; `4 × f × (1 − f)` is 0 at the ends and 1 in the middle. Multiply it by the Slack input and by (0, 0, −1) and plug that into a Set Position node's Offset, placed after Resample Curve. The lowest point drops by the slack amount.

**16.5 Headless render farm.** Split 1 to 24 into four ranges (1 to 6, 7 to 12, and so on) and start one `blender -b walker_render.blend -s START -e END -a` process per range with `subprocess.Popen`, then wait for all four. Each process writes its own frames, so the results combine with no extra step. Not run here.

### Chapter 17

**17.1 Brush practice.** At 0.02 m a stone of about 1 m diameter has roughly 30,000 to 40,000 triangles after voxel remesh; at 0.01 m, about four times as many. The grain pass is where the count matters most, and Multires on a retopologised mesh handles it more efficiently.

**17.2 Multires workflow.** Bake from Multires bakes from the modifier's highest level to its viewport level without a separate high-poly object, so no cage or extrusion is needed. Set the modifier's viewport level to 0 before baking.

**17.3 LODs for scenery.** The 1,000-triangle version holds up close; 320 from mid-distance; 80 only far away or for small rocks. For a field of a hundred rocks, use instances of three or four rock meshes, each with a two- or three-level LOD chain, so the whole field draws from a handful of meshes.

### Chapter 18

**18.1 A painted number.** In Texture Paint mode, open the brush's Texture panel, add a new image texture with the number, set Mapping to Stencil, position it with the right mouse button (move), Shift+right mouse (scale) and Ctrl+right mouse (rotate), then paint over it. Save the image, then export: the `.glb` embeds the updated image.

**18.2 Bullet holes.** Cast rays with `scene.ray_cast` from random points on a sphere around the torso toward its centre, keep hits on torso faces (check the face's vertex group), convert each hit to a pixel with the `uv_at` function, and darken a disc of radius `r` while lightening a ring from `r` to `1.6 r`.

**18.3 A trim-sheet door.** Map the door face to the panel strip with the same metres-to-U scale as the crate (U = position in metres ÷ 2), the hinge-side edge faces to the bolt strip, and the frame's faces to the rubber strip. The door then matches the crate's texture scale and needs no texture of its own.

### Chapter 19

**19.1 Per-LOD textures.** Three 512 px maps cost 4 MB uncompressed; at 128 px they cost 0.25 MB. But textures are shared, so a crowd of 100 needs one set of each, about 4.25 MB in total, not per Walker. Mipmapping already lets the GPU read only small mip levels for distant Walkers, so separate low-resolution textures mainly save memory when the full-resolution set would not otherwise be loaded at all, such as on a level where only distant Walkers appear.

**19.2 Atlas bake.** Offset each plate's UVs into its own cell (scale by 1/3 and 1/2, then translate), join, give the merged object one material with one 1,024 px image, and bake an Emit pass from a temporary material whose emission colour differs per plate (a Mix chosen by an attribute or by the material before joining).

**19.3 Budget report.** Call the four functions in turn and print one table: triangles, GPU vertices, materials and draw calls, texture memory by resolution and format, and animation data size. Running it on the Walker gives 1,920 triangles, 1,680 GPU vertices, two draw calls, 4 MB of uncompressed texture memory and about 8.5 KB of optimised animation data.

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
| Quick Favorites | Q |
| Rename active, batch rename | F2, Ctrl+F2 |
| Tool menu at the mouse | Shift+Space |
| Proportional editing | O |
| Triangulate, tris to quads (Edit Mode) | Ctrl+T, Alt+J |
| Brush radius, strength (sculpt and paint) | F, Shift+F |
| Voxel remesh, dynamic topology (Sculpt Mode) | Ctrl+R, Ctrl+D |
| Face sets pie, clear mask (Sculpt Mode) | Ctrl+W, Alt+M |
| Handle type, extrapolation (Graph Editor) | V, Shift+E |
| Save image (Image Editor) | Alt+S |

## Appendix C: Glossary

| Term | Meaning |
| --- | --- |
| Action | A reusable animation clip; since 4.4 it holds keys per slot in channelbags |
| Active object | The last object selected, which many tools act on or use as their target |
| Add-on | A Python package that adds tools to Blender; distributed as an extension since 4.2 |
| AgX | Blender's default view transform since 4.0, mapping bright light to screen colours like film |
| Ambient occlusion (AO) | How much of the surroundings a point can see; darkens creases and contacts |
| Armature | An object holding a skeleton of bones |
| Atlas | One texture holding the textures of several assets, so they can share a material |
| Baking | Rendering information from the scene into an image through the UVs |
| Barycentric coordinates | The weights that express a point in a triangle as a blend of its corners |
| Bevel weight | A per-edge value that the Bevel modifier can use to decide which edges to round |
| bmesh | Blender's Python library for editing mesh connectivity |
| Bone collection | A named group of bones, used to show, hide and organise them (since 4.0) |
| bpy | Blender's Python API, and the name of Blender packaged as a Python module |
| BVH tree | A spatial structure for fast ray casts and nearest-point queries against a mesh |
| Cage | An inflated copy of a low-poly mesh that encloses the high poly for baking |
| Channelbag | The set of F-curves an action holds for one slot |
| Collection | A group of objects, like a folder; an object can be in several |
| Colour attribute | Colours stored per vertex or face corner ("vertex colours"); `COLOR_0` in glTF |
| Colour space | How an image's numbers map to colour; data maps use Non-Color |
| Context | What the user is working on now: active object, selection, mode, area |
| Convex hull | The smallest convex shape enclosing a set of points; the usual collision shape |
| Data-block | Any top-level item in a Blender file: object, mesh, material, image, action |
| Decal | Extra detail laid over a surface, as floating geometry or a projected texture |
| Depsgraph | The dependency graph that evaluates modifiers, constraints and animation |
| Draw call | One instruction to the GPU to draw a mesh with one material |
| Dyntopo | Dynamic topology: sculpting that adds and removes triangles under the brush |
| Edit Mode | The mode for editing a mesh's vertices, edges and faces |
| Extension | A packaged add-on or theme described by a `blender_manifest.toml` |
| F-curve | One animated property as a curve of keyframes over time |
| FBX | An older proprietary 3D interchange format, widely used with Unity and Unreal |
| Field | In Geometry Nodes, a value evaluated per element, such as each face's normal |
| Forward kinematics (FK) | Animating a chain by rotating each bone |
| glTF 2.0 | The Khronos open standard for 3D scenes; `.glb` is its binary form |
| GPU vertex | A unique combination of position, normal and UV; what the engine stores and draws |
| Instance | A copy that references shared geometry instead of duplicating it |
| Inverse kinematics (IK) | Moving a target and letting the chain rotate to reach it |
| Level of detail (LOD) | A simpler mesh swapped in at a distance |
| Manifold | An edge shared by exactly two faces; a closed, hole-free surface |
| Modifier | A non-destructive operation in an object's stack, evaluated live |
| Multiresolution | A modifier that subdivides a mesh into levels for sculpting detail |
| N-gon | A face with more than four sides |
| NLA | Nonlinear Animation: arranging actions as strips on tracks |
| Normal map | A texture storing normal directions to fake small surface detail |
| Normal | The direction a face or vertex faces, used for lighting |
| Object | A data-block that places data in the scene with a transform |
| Operator | A command, `bpy.ops.*`, the same as a button or menu item |
| Origin | An object's pivot point |
| PBR | Physically based rendering: materials described by measurable properties |
| Pole target | The control that sets which way an IK chain bends |
| Principled BSDF | Blender's all-purpose PBR shader node |
| Rest pose | An armature's default pose, set in Edit Mode |
| Retopology | Building a clean, low-poly mesh over a dense sculpt |
| Rigid weighting | Each vertex fully assigned to one bone |
| RNA | Blender's self-describing data system behind properties and the API |
| Sculpting | Shaping a dense mesh with brushes |
| Seam | An edge marked as a cut for UV unwrapping |
| Shape key | Stored alternative vertex positions; a morph target in glTF |
| Slot | The part of an action that holds animation for one data-block |
| Texel density | Texture pixels per metre of surface |
| Texture compression | GPU formats such as BC7, ASTC and ETC2 that store textures in less memory |
| Topology | How the faces and edges of a mesh are arranged |
| Trim sheet | A texture of tiling horizontal strips shared by many assets |
| UV map | The 2D layout that maps a texture onto a mesh |
| Vertex group | A named set of vertices with weights, used for skinning and modifiers |
| Voxel remesh | Rebuilding a mesh as even quads from a voxel grid |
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

11. [Rigify manual](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/index.html), the bundled humanoid rig generator.
12. [Sculpt Mode in the Blender Manual](https://docs.blender.org/manual/en/latest/sculpt_paint/sculpting/index.html), brushes, Dyntopo, Multires and remeshing.

**Standards and engines**

13. [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), Khronos Group.
14. [three.js GLTFLoader documentation](https://threejs.org/docs/#examples/en/loaders/GLTFLoader).
15. [Godot: importing 3D scenes](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/index.html).
16. [Unity glTFast package](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@latest).
17. [Unreal Engine: importing glTF files](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-gltf-files-into-unreal-engine).
18. [Khronos glTF Validator](https://github.khronos.org/glTF-Validator/), checks a file against the specification.
19. [glTF Transform](https://gltf-transform.dev/), the command-line and JavaScript toolkit for compressing and optimising glTF files.
20. [Poly Haven](https://polyhaven.com/), free CC0 HDRIs, textures and models.

**Companion books in this library**

21. *Game Programming Fundamentals*, *Browser 3D Games with three.js*, *Unity and C#*, *Godot and GDScript*, *Game AI*, *The Lua Handbook* and *Building Roblox Games with Luau*, in the Coding section.
22. *Programming Fundamentals with Python*, for the Python used in chapters 13 to 16.
