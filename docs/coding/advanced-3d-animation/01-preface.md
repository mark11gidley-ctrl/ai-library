# Preface


This book is the sequel to *3D Animation: From First Keyframe to Demo Reel*. That book taught the whole path from a first bouncing ball to a reel. This one takes each part of that path to the level a senior animator, a technical animator or an animation lead works at: the mathematics under the curves, creatures with four legs or six, scenes where two characters have to listen to each other, rigs that deform like flesh, physics you can direct, and the systems that play animation inside a game at sixty frames a second.

## Who it is for

1. **Readers of the first book** who have finished its exercises and want the next step.
2. **Working animators** who want the technical depth to talk to riggers, engineers and supervisors as equals.
3. **Technical animators and rigging artists** who want the performance side as much as the tools.
4. **Game developers** building animation systems: IK, blending, motion matching and physics-based characters.

## What this book assumes

You should be comfortable with everything in the first book: the twelve principles, the Graph Editor, timing and spacing, blocking and splining, a basic IK/FK rig, walk and run cycles, lip sync, cameras, motion capture cleanup and exporting to an engine. You should also be able to read short Python programs. When this book uses an idea from the first book, it names the chapter instead of teaching it again.

| You want | Where it is |
| --- | --- |
| The basics of keys, curves, rigs and cycles | *3D Animation*, chapters 1 to 9 |
| Building a production control rig, IK/FK snapping, stretchy limbs, the 52 face-capture shapes, correctives driven by bone angle | *Advanced Blender for Game Developers*, chapters 11 to 13 |
| The mathematics, mechanics, systems and leadership on top of all that | This book |

## How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| I. Craft | 1 to 3 | Rotation mathematics and curve analysis, creature locomotion, advanced acting |
| II. Rigs and deformation | 4 to 6 | Space switching, spline spines and twist, skinning mathematics, correctives, facial performance systems |
| III. Physics and interaction | 7 to 8 | Springs and dynamic chains you can direct, props, contact and fights |
| IV. Capture and real time | 9 to 12 | Retargeting mathematics, runtime IK, inertialisation, motion matching, animator tools, physics-based and machine-learning animation |
| V. Style, pipeline and leadership | 13 to 16 | Stylised animation, studio pipelines, previs and supervision, and choosing a specialism |

Each chapter ends with exercises, and Appendix A has worked solutions. Appendix B collects the mathematics in one place: quaternions, Bezier curves, springs, IK and skinning.

## Tools and versions

The main tool is **Blender 5.3**, as in the first book. The ideas carry straight over to Maya, Houdini, MotionBuilder and the game engines, and each chapter names the equivalent tools where they differ. Game-side material targets **Unity 6**, **Godot 4** and **Unreal Engine 5**, with the algorithms written out in plain Python so you can port them to any engine.

## How the code was tested

Every Python listing marked as run was run for this edition: the plain-Python and NumPy listings on Python 3.13 with NumPy 2.5, and the Blender listings with the `bpy` 5.3.1 module from the Python Package Index. The outputs printed under each listing come from those runs. Anything that needs Blender’s interface, a GPU or a game engine could not be run here and is marked where it appears.

To keep chapters readable, some listings are abridged to the lines that matter. Where lines are left out, a comment in the listing says what they do (scene setup, printing, or helper functions such as the quaternion code in Appendix B), and the printed output is still from the full program.

## A note on practice

None of the mathematics in this book replaces looking. The tools here measure arcs, spacing, foot slide and volume, and they catch mistakes you would otherwise miss at the end of a long day. But the final judge of every shot is a person watching it at full speed. Act the motion out, film yourself, study the reference, and use the numbers to check what your eyes already suspect.
