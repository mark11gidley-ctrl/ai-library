# Appendix D. Sources and further reading


## Checked for this edition

Each source below was opened and checked in December 2026 for the facts the book uses from it.

- Daniel Holden, [“Spring-It-On: The Game Developer’s Spring-Roll-Call”](https://www.theorangeduck.com/page/spring-roll-call) (March 2021): the half-life parameterisation and the exact critically damped spring used for trajectory prediction in Chapter 3.
- Daniel Holden, [“Code vs Data Driven Displacement”](https://www.theorangeduck.com/page/code-vs-data-driven-displacement) (September 2021): simulation-led versus animation-led movement and the ways to reconcile them; it links the open-source [Motion-Matching example code](https://github.com/orangeduck/Motion-Matching).
- Rune Skovbo Johansen, [*Automated Semi-Procedural Animation for Character Locomotion*](https://runevision.com/thesis/) (master’s thesis, Aarhus University, 2009): section 6.3, gradient band interpolation, and 6.3.1, gradient bands in polar space.
- Unity Manual, [2D blending](https://docs.unity3d.com/Manual/BlendTree-2DBlending.html): the Simple Directional, Freeform Directional and Freeform Cartesian blend types.
- Unreal Engine API, [FBlendSpaceTriangle](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FBlendSpaceTriangle): blend spaces store triangles built from their sample points.
- Unreal Engine documentation, [Pose Warping](https://dev.epicgames.com/documentation/unreal-engine/pose-warping-in-unreal-engine): the Stride Warping and Orientation Warping nodes.
- Unreal Engine documentation, [Motion Matching](https://dev.epicgames.com/documentation/unreal-engine/motion-matching-in-unreal-engine): the Pose Search plugin, databases, schemas and the Motion Matching node; and Epic Games, [Game Animation Sample Project announcement](https://www.unrealengine.com/blog/game-animation-sample) (June 2024).
- Nicholas Frechette, [“The Animation Compression Library in Unreal Engine 5.3”](https://nfrechette.github.io/2023/09/17/acl_in_ue) (2023): ACL as the default codec in UE 5.3; [“Animation Compression: Measuring Accuracy”](https://nfrechette.github.io/2016/11/01/anim_compression_accuracy) (2016): virtual vertices in object space; [“Animation Compression: Advanced Quantization”](https://nfrechette.github.io/2017/03/12/anim_compression_advanced_quantization) (2017): per-track bit rates; [“Pitfalls of linear sample reduction: Part 4”](https://nfrechette.github.io/2019/07/31/pitfalls_linear_reduction_part4) (2019): why ACL keeps every sample.
- Position-based dynamics: bibliography of the [PositionBasedDynamics library](https://positionbaseddynamics.readthedocs.io/en/stable/bibliography.html), for the citations of Müller and colleagues (2007) and Macklin, Müller and Chentanez (2016); [“Small Steps in Physics Simulation”](https://diglib.eg.org/handle/10.1145/3309486-3340247) (Symposium on Computer Animation 2019); Matthias Müller’s [Ten Minute Physics](https://matthias-research.github.io/pages/tenMinutePhysics/index.html) tutorials.
- Jie Tan, Karen Liu and Greg Turk, [“Stable Proportional-Derivative Controllers”](https://faculty.cc.gatech.edu/~turk/my_papers/stable_pd.pdf) (IEEE Computer Graphics and Applications, 2011): evaluating PD control at the next time step, stable when k_d ≥ kₚΔt.
- Jerry Pratt, John Carff, Sergey Drakunov and Ambarish Goswami, [“Capture Point: A Step toward Humanoid Push Recovery”](https://cs.utexas.edu/~shivaram/readings/b2hd-PrattCDG2006.html) (IEEE-RAS Humanoids 2006, pages 200 to 207).
- KangKang Yin, Kevin Loken and Michiel van de Panne, [“SIMBICON: Simple Biped Locomotion Control”](https://www.cs.ubc.ca/~van/papers/2007-siggraph-simbicon.pdf) (ACM Transactions on Graphics, SIGGRAPH 2007): the swing-hip feedback law θ_d = θ_d0 + c_d·d + c_v·v.
- Jiaxi Jiang and colleagues, [“AvatarPoser: Articulated Full-Body Pose Tracking from Sparse Motion Sensing”](https://arxiv.org/abs/2207.13784) (ECCV 2022).
- Alexander Winkler, Jungdam Won and Yuting Ye, [“QuestSim: Human Motion Tracking from Sparse Sensors with Simulated Avatars”](https://arxiv.org/abs/2209.09391) (2022).
- Meta, [“Create More Natural Movements Using Inside-Out Body Tracking and Generative Legs”](https://developers.meta.com/horizon/blog/inside-out-body-tracking-and-generative-legs/) (2023).
- Sebastian Starke, Ian Mason and Taku Komura, [“DeepPhase: Periodic Autoencoders for Learning Motion Phase Manifolds”](https://i.cs.hku.hk/~taku/deepphase.pdf) (SIGGRAPH 2022).
- David Rosen, [“Animation Bootcamp: An Indie Approach to Procedural Animation”](https://gdcvault.com/play/1020049/Animation-Bootcamp-An-Indie-Approach) (GDC 2014).
- Epic Games, [MetaHuman Animator capture device requirements](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-animator-capture-device-requirements): iPhone, Android, stereo head-mounted cameras and webcams.
- Linux Foundation, [announcement of the Alliance for OpenUSD](https://www.linuxfoundation.org/press/announcing-alliance-for-open-usd-aousd) (August 2023): founded by Pixar, Adobe, Apple, Autodesk and NVIDIA.
- Pyblish, [“How it works”](https://github.com/pyblish/pyblish/wiki/End-User-How-it-works): selection, validation, extraction and conform.
- StarWars.com, [“The Mandalorian: StageCraft” feature](https://starwars.com/news/the-mandalorian-stagecraft-feature), on ILM’s LED volume.
- Every Blender listing was run with the `bpy` 5.3.1 module from the Python Package Index on Python 3.13; the plain-Python and NumPy listings with Python 3.13 and NumPy 2.5.3; the USD listings with `usd-core` 26.11. Engine code paths (Unreal Engine, Unity, Godot), headsets and capture stages are described from their documentation and were not run.

## Papers and talks cited from the second book

The following appear in *Advanced 3D Animation*’s Appendix D and are referred to here: Aristidou and Lasenby’s FABRIK (2011); Bollo’s inertialisation talk (GDC 2018); Clavet’s motion-matching talk (GDC 2016); Holden, Komura and Saito’s phase-functioned neural networks (SIGGRAPH 2017); and Holden, Kanoun, Perepichka and Popa’s learned motion matching (SIGGRAPH 2020).

## Further reading (books, not checked online for this edition)

- Jonathan Cooper, *Game Anim: Video Game Animation Explained* (second edition 2021).
- Jason Gregory, *Game Engine Architecture*, for the runtime side of animation systems (the animation chapters cover poses, blending and pipelines).
- Ian Millington, *Game Physics Engine Development*, for the physics background to Chapters 6 and 7.

## Tools named

- Blender (blender.org): the `bpy` module, BVH import, USD export, OpenEXR output, armatures and IK constraints.
- OpenUSD and the `usd-core` Python package; `usdview`, `usdcat`, `usdtree` and `usdchecker`.
- Unreal Engine: Animation Blueprints, Animation Insights, Pose Search and Motion Matching, Stride and Orientation Warping, ACL, Control Rig, Sequencer, Take Recorder, Live Link, the Mass framework, MetaHuman Animator.
- Unity: Animator Controller and blend trees, Playables, Timeline, Recorder, Animation Rigging, articulation bodies.
- Godot: AnimationTree and skeleton modifiers.
- Houdini crowds and its game tools for vertex animation textures; Golaem for film crowds.
- Pyblish, Kitsu, Flow Production Tracking and ftrack for pipelines.

## In this library

- *3D Animation: From First Keyframe to Demo Reel* and *Advanced 3D Animation*, the first two books in this series.
- *Advanced Blender for Game Developers*: add-ons (Chapter 17) and studio pipelines and USD (Chapter 19).
- *Game AI* and *Game Programming Fundamentals*, for crowds, steering and engine loops.
- *Reinforcement Learning*, *Computer Vision and Multimodal AI* and *Data for AI*, for the background to Chapters 10 to 12.
