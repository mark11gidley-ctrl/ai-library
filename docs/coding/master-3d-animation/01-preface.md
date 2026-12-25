# Preface


The first three books in this series took you from a bouncing ball to the technology underneath a modern animation pipeline: runtime pose graphs, motion matching, compression, procedural locomotion, physics characters, crowds, facial solving, learned motion and USD. This book goes one layer deeper. It is about the mathematics that every rig, every deformer, every simulation and every motion editor in your tools is built on, and about turning that mathematics into tools of your own.

Most animators and technical directors use these methods every day without seeing them. The IK solver in a rig is a Jacobian method. Automatic weights are a heat equation. Delta Mush is two smoothing passes and a change of coordinates. A cloth solver is an optimisation that runs sixty times a second. An animation layer is a displacement map. Once you can see the method, you can predict where it will fail, set its controls deliberately instead of by trial, and build the variant your production needs when the stock tool does not fit. That is the step from expert user to master.

## Who it is for

1. **Readers of the first three books** who want to understand the algorithms inside the tools they already use well.
2. **Technical directors and character TDs** who build rigs and deformation systems and want to reason about them from first principles.
3. **Tools and pipeline programmers** who need the animator's view of why a method matters, not only its equations.
4. **Supervisors and leads** who judge proposals for automatic rigging, learned deformers, simulation-driven characters or motion-editing tools and want to ask the right questions.

## What this book assumes

Everything in *Advanced 3D Animation* and *Expert 3D Animation*, in particular rotation mathematics and quaternions, linear and dual-quaternion skinning with their artefacts (*Advanced*, Chapter 5), the spring follower and secondary motion (*Advanced*, Chapter 7), analytic two-bone IK (*Advanced*, Chapter 10), position-based dynamics and XPBD (*Expert*, Chapter 6), motion-matching search (*Expert*, Chapter 3) and training small networks in NumPy (*Expert*, Chapter 12). When this book builds on one of those, it names the chapter instead of teaching it again. You should be comfortable with Python, NumPy and basic linear algebra: matrices, least squares and the singular value decomposition (SVD). Appendix B collects every formula the book uses.

| You want | Where it is |
| --- | --- |
| Keys, curves, rigs, cycles, acting, export | *3D Animation*, Chapters 1 to 17 |
| Rotation mathematics, skinning artefacts, springs, runtime IK, physics and ML overviews, pipelines | *Advanced 3D Animation*, Chapters 1 to 16 |
| Runtimes, motion matching, procedural and physical motion, crowds, data, learning, USD, pipeline engineering | *Expert 3D Animation*, Chapters 1 to 16 |
| The algorithms inside rigs, deformers, simulations and motion editors, and how to build them | This book |

## How the book is organised

| Part | Chapters | What you build and learn |
| --- | --- | --- |
| I. Posing mathematics | 1 to 2 | Full-body inverse kinematics with Jacobians, damping, null spaces and strict priorities; rigs as dataflow graphs and what makes them slow |
| II. Deformation from first principles | 3 to 8 | Automatic skin weights from heat and biharmonic energy; recovering bones and weights from any mesh animation; Delta Mush; as-rigid-as-possible deformation; cage coordinates; learned deformers |
| III. Simulation for characters | 9 to 11 | Projective dynamics for flesh and jiggle; cloth on a moving body with long range attachments; hair and fur strands with follow-the-leader |
| IV. Motion editing and synthesis | 12 to 15 | Motion warping and frequency-band editing; time alignment with dynamic time warping; spacetime optimisation; motion graphs |
| V. From paper to production tool | 16 | Reading a paper, reproducing it, measuring it, and shipping it as a tested Blender extension |

Each chapter follows the same pattern: the problem as an animator meets it, the method, a working implementation you can run, a measurement that shows where the method succeeds and where it fails, and what this means in production. Each chapter ends with four exercises, and Appendix A has worked solutions.

## Tools and versions

The main tool is **Blender 5.3**, as in the earlier books, used through its Python module. The algorithms are written in **Python 3.13** with **NumPy 2.5** and **SciPy 1.18**, because sparse matrices, sparse factorisations and small optimisers are what most of these methods need. Where a method has a Blender equivalent (the IK constraint, automatic weights, the Smooth Corrective and Mesh Deform modifiers, cloth, NLA layers), the chapter builds the same scene in Blender and measures both, so you can see how close a from-scratch version comes to the production tool and why they differ.

## How the code was tested

Every listing in this book was run for this edition: the NumPy and SciPy listings on Python 3.13.18 with NumPy 2.5.5 and SciPy 1.18.1, and the Blender listings with the `bpy` 5.3.1 module from the Python Package Index on the same Python. The output printed under each listing comes from that run. Timings were measured on the machine that ran them and are there to compare methods with each other, not to predict your hardware.

Several listings import a small shared module, `mcommon.py`, which builds the test tube mesh, chains bones, applies linear blend skinning and builds the cotangent Laplacian. It is printed in full in Appendix C, together with the files of the Chapter 16 extension. Run the listings from the folder that holds `mcommon.py`. Two listings in Chapter 12 share data files through an `out` folder next to the scripts; create it before running them.

Things that need Blender's interface, a GPU, a game engine or a capture stage could not be run here and are marked where they appear. The book reports what the runs actually showed, including the places where a first attempt was wrong; those are often the most useful lessons.

## A note on judgement

Every method here is a trade between quality, speed and how much control it leaves the animator. A solver that is mathematically better but takes control away from the person posing the character is a worse tool. As you read, keep asking two questions: what will the audience see that they could not see before, and what will this cost the people who have to use it every day?

# Part I. Posing mathematics
