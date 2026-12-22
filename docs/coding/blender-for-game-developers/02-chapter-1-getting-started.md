# Chapter 1: Getting started


Blender's interface looks dense, but it is built from one idea repeated: a window divided into areas, each showing an editor, each editor with its own header, regions and shortcuts. Learn that idea, three ways to move the view and the four transform keys, and you can find your way around everything else in this book.

## 1.1 Installing Blender

Download Blender from blender.org. You have three sensible choices:

1. **The current release (5.3)** for learning and new personal projects. This book is written for it.
2. **The LTS release (5.2)** for a team project that must not change version halfway through. LTS releases get bug fixes for two years.
3. **Steam or the Microsoft Store** if you want automatic updates. These are the same program.

Blender is portable: on Windows and Linux you can unzip it anywhere and run it, and several versions can sit side by side. Each version keeps its own preferences and add-ons in a folder named after the version, such as `5.3`, inside your user configuration folder. When you install a new version it offers to copy settings from the previous one.

For automation you can also install Blender as a Python module with `pip install bpy`. This gives you `import bpy` inside an ordinary Python 3.13 program, with no window. Chapter 16 uses it for pipelines and tests, and it is how every script in this book was tested. It is not a replacement for the full program while you learn, because there is no viewport to look at.

## 1.2 The first look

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

## 1.3 Moving around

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

## 1.4 Selecting and transforming

Left click selects. Shift+click adds to the selection or removes from it. **A** selects all, **Alt+A** deselects all, and **B** drags a box. The last object you clicked is the **active** object, drawn with a brighter outline. Many tools act on the active object only, and some, such as Join, use the active object as the target. Knowing which object is active will save you hours of confusion.

The four transform keys work on whatever is selected:

1. **G** to grab (move), **R** to rotate, **S** to scale.
2. Press **X**, **Y** or **Z** while transforming to lock to that axis. Press it twice to use the object's own local axis.
3. Type a number to enter an exact value: **G Z 0.5 Enter** moves up half a metre.
4. Hold **Ctrl** to snap to the grid, and **Shift** for fine control.
5. Right click or **Esc** cancels; left click or **Enter** confirms.

After most operations a small **Adjust Last Operation** panel appears at the bottom left of the viewport. You can change the operation's settings there after the fact, such as the number of segments of a bevel. It is one of Blender's best features and the reason you rarely need to undo and redo.

**F3** opens the menu search. Type any part of an operation's name and press Enter. If you forget a shortcut, F3 finds the command and shows the shortcut beside it. **Ctrl+Z** undoes and **Shift+Ctrl+Z** redoes.

## 1.5 Preferences worth changing

Open **Edit > Preferences**. These settings help game work:

| Setting | Where | Why |
| --- | --- | --- |
| Emulate Numpad | Input | For laptops without a number pad |
| Auto Depth and Zoom to Mouse Position | Navigation | Orbiting and zooming follow what is under the cursor |
| Undo Steps | System | Raise from 32 if you have memory to spare |
| Python Tooltips | Interface > Display | Hover tooltips show the Python name of every setting, which chapters 13 to 16 rely on |
| Developer Extras | Interface > Display | Adds Python-related menu items such as Copy Data Path |

Preferences save automatically unless you turn that off in the hamburger menu at the bottom left of the Preferences window.

## 1.6 Files, units and saving

A Blender file (`.blend`) holds everything: scenes, objects, meshes, materials, animation and, if you choose, packed images. **Ctrl+S** saves. Blender keeps the previous save as `name.blend1`, which has rescued many projects.

Set the scene's units before modeling anything for a game. In **Properties > Scene > Units**, keep the unit system **Metric** and the unit scale **1.0**. One Blender unit is then one metre. glTF defines its units as metres, and Godot, Unity and Unreal all convert correctly from metre-scale assets on import. Building at the wrong scale and fixing it at export time causes most of the "my character is 100 times too big" problems you will read about online.

## 1.7 Your first script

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

## 1.8 The Properties editor, tab by tab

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

## 1.9 Pie menus, Quick Favorites and the context menu

Some keys open **pie menus**: a ring of options around the mouse. Move toward an option and release, or click it. The useful ones:

| Key | Pie |
| --- | --- |
| Z | Shading: wireframe, solid, material preview, rendered |
| ~ (the key left of 1) | View: front, back, top, camera and the rest |
| . (period, main keyboard) | Pivot point |
| Shift+S | Snap |
| Tab with Ctrl | Mode switching for the active object |

**Right-click** in the viewport opens a context menu for the current mode: in Object Mode it holds Shade Smooth, Set Origin, Apply and Convert; in Edit Mode, the vertex, edge or face tools. **Q** opens **Quick Favorites**, a menu you fill yourself: right-click any menu item or button and choose **Add to Quick Favorites**. Put the five commands you use most there.

## 1.10 Viewport shading and overlays

The four shading modes in the header (or the Z pie) answer different questions:

1. **Wireframe**: see topology through the model.
2. **Solid**: fast, with options for random colours per object, which helps you see separate parts, and a **Cavity** option that shows edges.
3. **Material Preview**: EEVEE with a studio HDRI, for judging materials.
4. **Rendered**: the scene's own engine and lights.

The **Overlays** popover (two overlapping circles) toggles grid, statistics, face orientation, wireframe-on-shaded and, in Edit Mode, edge lengths and face areas, which are handy for checking sizes. Turn on **Statistics** now; you will want triangle counts on screen for the rest of the book.

## 1.11 Common beginner problems

| Problem | Cause | Fix |
| --- | --- | --- |
| Keys do nothing | The mouse is over a different editor; shortcuts go to the editor under the cursor | Move the mouse over the viewport |
| Cannot select anything | Selection disabled in the Outliner filter, or the object is in an excluded collection | Outliner filter popover: enable the selectable toggle |
| The view orbits around empty space | Orbit centre is not the object | Numpad . to frame the selection, or turn on Auto Depth |
| Objects disappear when zooming in | Clip Start is too large | Sidebar (N) > View > Clip Start: 0.01 m |
| Everything moves together | Several objects selected, or parented | Check the Outliner hierarchy and selection |
| A number field will not accept a value | It is driven or keyed (purple or yellow) | Remove the driver or keyframe from its right-click menu |

**Pro tip:** **Ctrl+Space** to maximise and **Shift+Space** for the tool menu keep a laptop screen usable, and **Home** in any editor frames its contents, not just in the viewport.

## Exercises

1. **Custom workspace.** Make a workspace for modeling game assets: a large 3D Viewport, an Outliner, a Properties editor and a second, small 3D Viewport locked to the camera view. Save it into your startup file with **File > Defaults > Save Startup File**. Explain what else that command saves.
2. **Find it with F3.** Without using any menu, use F3 to find the commands that (a) shade the selected object smooth, (b) apply its scale and (c) toggle wireframe in the viewport. Write down the shortcut F3 shows for each.
3. **Read the Info log.** In the Layout workspace add a UV sphere, scale it to 2 on Z, and give it a red material. Copy the lines the Info editor logged, paste them into the Text Editor, delete the sphere and run them. Which steps reproduce exactly, and which do not, and why?
4. **Statistics and overlays.** Turn on Statistics and Face Orientation. Add a monkey (Shift+A > Mesh > Monkey), note its triangle count, then add a Subdivision Surface modifier at level 2 and note the count again. How many times larger is it, and why is it not exactly four?
5. **Quick Favorites.** Add Shade Smooth, Apply > All Transforms, Set Origin > Origin to Geometry and Join to Quick Favorites. Use only Q for those commands while you do the Walker setup in chapter 2.
