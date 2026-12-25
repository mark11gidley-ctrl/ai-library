# Appendix D. Sources and further reading


## Checked for this edition

- [Blender 5.3 release notes: Animation and Rigging](https://developer.blender.org/docs/release_notes/5.3/animation_rigging/), checked December 2026: the rotation mode conversion operator (`anim.rotation_mode_convert`, in Object and Pose ▸ Animation, Ctrl R), Replace with Duplicate Action, and pose-mode Align to Transform Orientation.
- Every Blender listing was run with the `bpy` 5.3.1 module from the Python Package Index on Python 3.13; the plain Python and NumPy listings with Python 3.13 and NumPy 2.5. Engine code paths (Unity, Unreal, Godot) are described from their documentation and were not run.

## Papers and talks cited

- Milton Hildebrand’s papers on the symmetrical and asymmetrical gaits of vertebrates (1960s and 1970s), the origin of phase and duty-factor gait diagrams.
- R. McNeill Alexander, work on dynamic similarity and the Froude number in animal locomotion (1970s onward), and his book *Principles of Animal Locomotion* (2003).
- Ladislav Kavan, Steven Collins, Jiří Žára and Carol O’Sullivan, “Geometric Skinning with Approximate Dual Quaternion Blending” (ACM Transactions on Graphics, 2008).
- J. P. Lewis, Matt Cordner and Nickson Fong, “Pose Space Deformation: A Unified Approach to Shape Interpolation and Skeleton-Driven Deformation” (SIGGRAPH 2000).
- Pif Edwards, Chris Landreth, Eugene Fiume and Karan Singh, “JALI: An Animator-Centric Viseme Model for Expressive Lip Synchronization” (SIGGRAPH 2016).
- Andreas Aristidou and Joan Lasenby, “FABRIK: A Fast, Iterative Solver for the Inverse Kinematics Problem” (Graphical Models, 2011).
- David Bollo, “Inertialization: High-Performance Animation Transitions in Gears of War” (GDC 2018).
- Simon Clavet, “Motion Matching and The Road to Next-Gen Animation” (GDC 2016).
- Daniel Holden, Taku Komura and Jun Saito, “Phase-Functioned Neural Networks for Character Control” (SIGGRAPH 2017).
- He Zhang, Sebastian Starke, Taku Komura and Jun Saito, “Mode-Adaptive Neural Networks for Quadruped Motion Control” (SIGGRAPH 2018).
- Xue Bin Peng, Pieter Abbeel, Sergey Levine and Michiel van de Panne, “DeepMimic: Example-Guided Deep Reinforcement Learning of Physics-Based Character Skills” (SIGGRAPH 2018).
- Xue Bin Peng and colleagues, “AMP: Adversarial Motion Priors for Stylized Physics-Based Character Control” (SIGGRAPH 2021).
- Daniel Holden, Oussama Kanoun, Maksym Perepichka and Tiberiu Popa, “Learned Motion Matching” (SIGGRAPH 2020).
- Kfir Aberman and colleagues, “Skeleton-Aware Networks for Deep Motion Retargeting” (SIGGRAPH 2020).
- Guy Tevet and colleagues, “Human Motion Diffusion Model” (2022; ICLR 2023).
- t3ssel8r, “Giving Personality to Procedural Animations using Math” (video, 2022), the source of the f, ζ, r follower form in Chapter 7.

## Books

- Ed Hooks, *Acting for Animators*.
- Keith Johnstone, *Impro: Improvisation and the Theatre* (1979).
- Rudolf Laban, *The Mastery of Movement* (first published 1950 as *The Mastery of Movement on the Stage*).
- Eadweard Muybridge, *Animals in Motion* (1899) and *The Human Figure in Motion* (1901), both in the public domain.
- Richard Williams, *The Animator’s Survival Kit*.
- Jonathan Cooper, *Game Anim: Video Game Animation Explained* (second edition 2021).
- Paul Ekman, Wallace V. Friesen and Joseph C. Hager, *Facial Action Coding System* (2002 edition).

## Tools named

- Blender (blender.org): Spline IK, B-Bones, Corrective Smooth, Grease Pencil, Line Art, NLA, USD and Alembic I/O, Flamenco render manager.
- Rhubarb Lip Sync and the Montreal Forced Aligner (open source).
- Kitsu (open-source production tracking by CGWire), Autodesk Flow Production Tracking, ftrack, SyncSketch.
- Engine features: Unreal Engine’s IK Retargeter, Inertialization node, ML Deformer and Physics Control; Unity’s animation rigging and articulation bodies; Godot’s AnimationTree and skeleton modifiers.

## In this library

- *3D Animation: From First Keyframe to Demo Reel*, the first book in this pair.
- *Advanced Blender for Game Developers*: chapters 11 to 13 (production rigging, faces and correctives, animation pipelines), 14 (simulation), 17 (add-ons) and 19 (studio pipelines and USD).
- *Game AI* and *Game Programming Fundamentals*, for the systems that drive runtime animation.
- *Reinforcement Learning* and *Computer Vision and Multimodal AI* in the AI shelf, for the background to Chapter 12.
