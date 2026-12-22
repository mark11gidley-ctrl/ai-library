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

## Exercises

1. **Custom workspace.** Make a workspace for modeling game assets: a large 3D Viewport, an Outliner, a Properties editor and a second, small 3D Viewport locked to the camera view. Save it into your startup file with **File > Defaults > Save Startup File**. Explain what else that command saves.
2. **Find it with F3.** Without using any menu, use F3 to find the commands that (a) shade the selected object smooth, (b) apply its scale and (c) toggle wireframe in the viewport. Write down the shortcut F3 shows for each.
3. **Read the Info log.** In the Layout workspace add a UV sphere, scale it to 2 on Z, and give it a red material. Copy the lines the Info editor logged, paste them into the Text Editor, delete the sphere and run them. Which steps reproduce exactly, and which do not, and why?
