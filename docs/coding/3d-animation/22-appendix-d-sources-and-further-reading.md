# Appendix D. Sources and further reading


## Checked for this edition

The version-specific statements in this book were checked against these pages in December 2026:

- [Blender 5.3 release notes: Animation and Rigging](https://developer.blender.org/docs/release_notes/5.3/animation_rigging/): rotation mode conversion operator, Replace with Duplicate Action, pose-mode Align to Transform Orientation.
- [Blender 5.0 release notes: Animation and Rigging](https://developer.blender.org/docs/release_notes/5.0/animation_rigging/): built-in Copy Global Transform, shape key panel overhaul and Make Basis, custom shape options, Geometry Attribute constraint.
- [Godot forum: Blender import and the -loop suffix](https://forum.godotengine.org/t/blender-import-integration-not-respecting-nla-action-track-loop-suffix/113928), which confirms that Godot reads the `-loop` suffix as a loop hint.
- [The 11 Second Club](https://11secondclub.com/), whose monthly competitions were still running in 2026.

Every Blender script was run with the `bpy` 5.3.1 module from the Python Package Index on Python 3.13. Engine-side code for Unity, Godot and three.js was written against those engines’ documentation but not run.

## Books

- Frank Thomas and Ollie Johnston, *The Illusion of Life: Disney Animation* (1981). The source of the twelve principles.
- Richard Williams, *The Animator’s Survival Kit* (2001; expanded edition 2009). The standard practical reference for timing, walks and acting, written for 2D but used by 3D animators everywhere.
- Ed Hooks, *Acting for Animators* (several editions). Acting theory written for animators.
- Paul Ekman and Wallace V. Friesen, *Facial Action Coding System* (1978; revised 2002 with Joseph Hager). The foundation of FACS-based face rigs.
- Jonathan Cooper, *Game Anim: Video Game Animation Explained* (2019; second edition 2021). A practical guide to game animation by a AAA animation director.

## Documentation

- The Blender Manual (docs.blender.org): Animation & Rigging chapters, the Graph Editor, the NLA and the glTF and FBX exporters.
- The Blender Python API reference: `bpy.types.Action`, `ActionSlot`, `FCurve` and `bpy_extras.anim_utils`.
- Unity Manual: the Animation section (Mecanim, Avatars, Animator Controllers, root motion).
- Godot documentation: Importing 3D scenes, AnimationTree, Retargeting 3D skeletons.
- three.js documentation: Animation system, AnimationMixer, GLTFLoader.

## In this library

- *Blender for Game Developers*: chapters 9 and 10 (rigging and animation basics), 12 (export), 13 (Python).
- *Advanced Blender for Game Developers*: chapters 11 to 13 (production rigging and animation pipelines), 16 (portfolio rendering), 18 (validation and export).
- *Unity and C# for Game Development*, *Godot 4 and GDScript* and *Building 3D Browser Games with three.js*, for the engine side of chapters 14 and 15.
- *Game Programming Fundamentals* and *Game AI*, for state machines and the systems that drive animation in games.

## Practice resources

- The CMU Graphics Lab Motion Capture Database: a large free library of BVH motion capture for study.
- Rhubarb Lip Sync: an open-source command-line tool for automatic mouth shapes.
- Free character rigs: many are available for personal use from rig authors and studios; check each licence before using one in public or commercial work.
