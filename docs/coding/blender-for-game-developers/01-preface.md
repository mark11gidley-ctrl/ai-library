# Preface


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

## Who it is for

1. **Game programmers** who need to make or fix their own assets and want to understand what artists hand them.
2. **Technical artists** who want to automate the boring parts of the pipeline with Python.
3. **Hobbyists and students** making their first 3D game, who need one book that goes from an empty scene to an animated character in an engine.
4. **Developers moving from other tools** such as Maya or 3ds Max who want Blender's way of doing familiar things.

You need no 3D experience. For chapters 13 to 16 you should be comfortable with Python functions, classes, lists and dictionaries. Every chapter before that also shows the Python behind what you do with the mouse, so you can learn the API gradually.

## What you will build: the Walker

The running project is the Walker, a small two-legged scrap mech about 1.7 m tall. It is simple enough to model in an afternoon and rich enough to exercise every stage of a real asset pipeline:

1. A blockout built from boxes and cylinders, then detailed with modifiers (chapters 3 and 4).
2. One game-ready mesh of 1,920 triangles with rigid bone weights (chapter 5).
3. UVs with even texel density, scuffed paint built from shader nodes, then baked to textures (chapters 6 to 8).
4. An armature with inverse kinematics on the legs, a looping walk cycle and an idle (chapters 9 and 10).
5. A lit render, a `.glb` for the web and Godot and an `.fbx` for Unity (chapters 11 and 12).
6. Scripts, a procedural armour-plate generator, a validation add-on and a command-line batch exporter (chapters 13 to 16).
7. Scenery and polish: a sculpted boulder baked to a 320-triangle game mesh, a trim-sheet crate, a painted decal, an LOD chain and a performance budget (chapters 17 to 19).

Each project step has a script that builds it from the previous step's `.blend` file, so you can follow along by hand, by script, or both. If you get lost, run the scripts up to the chapter you are on and continue from the saved file.

<figure markdown="span">
  ![The finished Walker, rendered in Cycles by the chapter 11 script at frame 7 of its walk cycle.](images/blender/fig_walker_render.png){ loading=lazy }
  <figcaption>The finished Walker, rendered in Cycles by the chapter 11 script at frame 7 of its walk cycle.</figcaption>
</figure>

## How the book is organised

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

## Versions and how the code was tested

The book targets **Blender 5.3**, released on 10 November 2026, and was checked against 5.3.1. Blender 5.2 is the current long-term support (LTS) release, released on 14 July 2026 and supported until July 2028. Studios that need a fixed version for a whole project usually choose the LTS. Almost everything here works in 5.2 too, and the few differences are pointed out where they matter.

Every Python listing marked with an output block was run with the `bpy` module 5.3.1 from the Python Package Index, which is Blender itself packaged as a Python module, on Python 3.13. The outputs you see are pasted from those runs, with Blender's own log lines (timestamps, "Info: Saved" notices and exporter progress) trimmed and long folder paths shortened. Timings will differ on your machine. Three things could not be run in that headless test environment and are marked where they appear: EEVEE renders, which need a GPU, the `blender` command-line program itself (the same scripts were run through the module instead), and the JavaScript, GDScript and C# snippets, which belong to other programs.

Blender 5.0 broke parts of the Python API that most online tutorials still use. Actions no longer have `action.fcurves`, the compositor's `scene.node_tree` is gone, and the EEVEE engine is called `BLENDER_EEVEE` again. In 5.3 the inputs of a Geometry Nodes modifier moved too. When a listing in this book disagrees with an older tutorial, the book's version is the one that runs on 5.3.

## How to use this book

Read chapters 1 to 12 in order if you are new to Blender, doing each step by hand. Programmers who already know the interface can skim chapters 1 to 4 and read the code. Chapters 1 to 16 end with five exercises each and chapters 17 to 19 with three. Try them before you read the solutions in Appendix A. Every chapter also has a table of common mistakes and their fixes, and most have a step-by-step walkthrough of the same job done by hand in the interface.

Keyboard shortcuts are written like **Ctrl+B**. "Numpad 1" means the 1 key on the number pad, which is different from the 1 above the letters. On a laptop without a number pad, turn on **Edit > Preferences > Input > Emulate Numpad**.
