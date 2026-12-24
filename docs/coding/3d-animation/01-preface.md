# Preface


Animation is the craft of making an audience believe that something has weight, intent and a mind of its own. This book teaches that craft in 3D, from the first keyframe you set to the reel you send a studio. It covers the art (the principles, timing, body mechanics and acting) and the technology (rigs, curves, motion capture, scripting and game engines) side by side, because a working animator needs both every day.

## Who it is for

1. **Beginners** who know their way around a 3D program and want to make things move well, not just move.
2. **Game developers** who need characters, props and cameras that feel alive inside an engine.
3. **Artists who model and rig** and want to understand what animators need from their work.
4. **Readers of the library’s Blender books**, *Blender for Game Developers* and *Advanced Blender for Game Developers*, who want to go deeper on performance and motion.

## How it fits with the Blender books

The two Blender books in this library teach the tool: modeling, materials, rigging setups, actions, export pipelines and production scripting. This book teaches the discipline that sits on top of the tool. Where a Blender book already covers a technical step in depth, this book summarises it and points you there, and spends its pages on what those books leave out: why a pose reads, why a walk feels heavy, how to plan a shot and how to judge your own work.

| If you want to learn | Read |
| --- | --- |
| The Blender interface, modeling, UVs, materials | *Blender for Game Developers* |
| Building a production control rig, correctives, slotted action libraries, export validation | *Advanced Blender for Game Developers*, chapters 11 to 13 and 18 |
| How to make motion convincing, and the full path from idea to finished shot | This book |

## Tools and versions

The main tool is **Blender 5.3**, the current release as of December 2026, with notes for Blender 5.2, the long-term support release. Blender is free, runs on every desktop platform and has a complete animation toolset, so anyone can follow every exercise. The ideas are not Blender-specific. Keys, curves, rigs, constraints and layers work the same way in Autodesk Maya, 3ds Max, Cinema 4D and Houdini, and the studios that hire animators mostly use Maya. Each chapter notes where the terms differ, and Appendix B is a translation table between the programs.

The game chapters target **Unity 6**, **Godot 4** and **three.js**, the three engines covered elsewhere in the library.

## How the code was tested

The scripted chapters (13 to 15, and smaller listings elsewhere) were run with the `bpy` module, Blender packaged as a Python module, on Python 3.13, and the outputs shown are from those runs. A few things could not be run in that environment and are marked where they appear: anything that needs Blender’s interface or a GPU, and code for Unity, Godot and three.js. The figures were made from the same scripts: Figure 2.1 is a Cycles render from Blender and Figure 8.1 plots the walk cycle’s curves.

## How to use this book

Read Part I in order: every later chapter assumes its vocabulary. After that, the parts stand alone. Each chapter ends with exercises, and Appendix A has worked solutions. Do the exercises with a timer and a mirror nearby. Animation is learned with your hands and your eyes, and the single most useful habit you can build is acting out a motion yourself before you key it.

| Part | Chapters | What you learn |
| --- | --- | --- |
| I. Foundations | 1 to 4 | The principles, keys and curves, timing and spacing, and the studio workflow |
| II. Rigging | 5 to 7 | Skeletons, skinning, IK/FK, control rigs, shape keys and faces |
| III. Performance | 8 to 10 | Walks, runs, weight, jumps, acting and lip sync |
| IV. Camera and capture | 11 to 12 | Cinematography and motion capture cleanup |
| V. Technical animation | 13 to 15 | Python-driven animation, game animation systems and engine export |
| VI. Finishing | 16 to 17 | Rendering, compositing and building a reel |
