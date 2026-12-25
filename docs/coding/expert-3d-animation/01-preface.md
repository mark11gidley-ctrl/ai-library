# Preface


The first book in this series taught the craft of animation from a bouncing ball to a demo reel. The second took each part of that craft to a senior level: rotation mathematics, creatures, acting, deformation, directable dynamics, runtime IK, inertialisation, a first motion-matching search, physics-based characters and studio pipelines. This book is about the systems that sit underneath all of that, and about the people who design and build them.

An expert in animation today is rarely only a performer of motion. The senior animators, technical animators, animation programmers and animation directors who shape a game or a film also decide how a character’s motion is evaluated, compressed, synchronised, simulated, captured, cleaned, learned from and delivered. This book teaches those decisions by building working versions of each system, measuring them, and explaining the trade-offs a production team weighs when it chooses one.

## Who it is for

1. **Readers of the first two books** who want the step from senior animator to animation technology lead.
2. **Technical animators** who want to understand the engine side as well as the rig side.
3. **Animation and gameplay programmers** who want the animator’s view of the systems they build.
4. **Animation directors and supervisors** who need to judge proposals for motion matching, procedural systems, machine-learned motion, crowds, USD pipelines or virtual production, and ask the right questions about them.

## What this book assumes

Everything in *Advanced 3D Animation*: quaternions and the Euler filter, gait diagrams, space switching, linear and dual-quaternion skinning, pose-space correctives, FACS rigs, the f, ζ, r spring follower, analytic two-bone IK, additive layers, inertialisation, the basic motion-matching search, PD-controlled ragdolls and caches. When this book builds on one of those, it names the chapter instead of teaching it again. You should also be comfortable reading Python and NumPy.

| You want | Where it is |
| --- | --- |
| Keys, curves, rigs, cycles, acting, export | *3D Animation*, chapters 1 to 17 |
| Rotation mathematics, deformation, springs, runtime IK, inertialisation, a first motion-matching search, physics and ML overviews, pipelines and supervision | *Advanced 3D Animation*, chapters 1 to 16 |
| The engines, procedural systems, data, learning and production technology underneath | This book |

## How the book is organised

| Part | Chapters | What you build and learn |
| --- | --- | --- |
| I. The animation runtime | 1 to 4 | How an engine evaluates a pose graph, synchronised blending and 2D blend spaces, a production motion-matching system, and animation compression measured where errors show |
| II. Procedural and physical motion | 5 to 8 | Procedural locomotion from scratch, position-based dynamics for secondary motion, stable physics characters and balance, and full-body avatars from a headset and two controllers |
| III. Scale and faces | 9 to 10 | Crowds and vertex animation textures, and solving facial capture into rig controls |
| IV. Data and learning | 11 to 12 | Motion data engineering and automatic quality checks, and training small motion models yourself |
| V. Production technology and leadership | 13 to 16 | USD for animation, pipeline engineering and rig regression tests, real-time cinematics and timecode, and leading animation technology |

Each chapter ends with exercises, and Appendix A has worked solutions. Appendix B collects the new mathematics in one place: spring prediction, bounding-box search, quaternion quantisation, XPBD, stable PD control, FABRIK, bounded least squares and drop-frame timecode.

## Tools and versions

The main tool is **Blender 5.3**, as in the earlier books, with **Python 3.13** and **NumPy 2.5** for the algorithms and **OpenUSD 26.11** (the `usd-core` package) for Chapter 13. Game-side material targets **Unreal Engine 5**, **Unity 6** and **Godot 4**, and every runtime algorithm is written out in plain Python so you can port it to any engine.

## How the code was tested

Every listing marked as run was run for this edition: the plain-Python and NumPy listings on Python 3.13 with NumPy 2.5.3, the Blender listings with the `bpy` 5.3.1 module from the Python Package Index, and the USD listings with `usd-core` 26.11. The outputs printed under each listing come from those runs. Timings were measured on the machine that ran them and are there to compare methods with each other, not to predict your hardware. Anything that needs Blender’s interface, a GPU, a game engine, a headset or a capture stage could not be run here and is marked where it appears.

Some listings are abridged to the lines that matter. Where lines are left out, a comment says what they do, and the printed output still comes from the full program.

## A note on judgement

Every system in this book exists to put better motion on screen with less effort. Each one is easy to over-build. Before you build any of them, ask what the audience will see that they cannot see now, and what it will cost the animators who have to work with it. The best animation technology is the kind animators stop noticing because it simply does what they meant.
