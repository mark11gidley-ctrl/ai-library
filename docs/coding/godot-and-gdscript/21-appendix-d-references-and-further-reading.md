# Appendix D: References and further reading


The facts in this book were checked against the sources below in December 2026, for Godot 4.8. The documentation links point to the **stable** branch, which follows the newest stable release; if you are on an older version, switch the version selector at the bottom left of any documentation page.

## D.1 Godot releases

- Godot Engine, *Godot 4.8* release page (December 2026): https://godotengine.org/releases/4.8/
- Godot Engine, *Godot 4.7* release page (June 2026): https://godotengine.org/releases/4.7/
- Godot Engine, *Godot 4.6* release page (January 2026): https://godotengine.org/releases/4.6/
- Godot Engine, *Godot 4.5* release page (September 2025): https://godotengine.org/releases/4.5/
- Godot Engine, release announcements: https://godotengine.org/news/
- Godot Engine, downloads: https://godotengine.org/download

## D.2 Official documentation used in this book

Getting started and scripting:

- *Your first 2D game*: https://docs.godotengine.org/en/stable/getting_started/first_2d_game/index.html
- *Your first 3D game*: https://docs.godotengine.org/en/stable/getting_started/first_3d_game/index.html
- *GDScript reference*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html
- *Static typing in GDScript*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/static_typing.html
- *GDScript exported properties*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_exports.html
- *GDScript style guide*: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html
- *Using signals*: https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html
- *Singletons (Autoload)*: https://docs.godotengine.org/en/stable/tutorials/scripting/singletons_autoload.html
- *Idle and physics processing*: https://docs.godotengine.org/en/stable/tutorials/scripting/idle_and_physics_processing.html
- *Using InputEvent*: https://docs.godotengine.org/en/stable/tutorials/inputs/inputevent.html
- *Resources*: https://docs.godotengine.org/en/stable/tutorials/scripting/resources.html

2D, 3D and physics:

- *Using TileMaps*: https://docs.godotengine.org/en/stable/tutorials/2d/using_tilemaps.html
- *Using CharacterBody2D/3D*: https://docs.godotengine.org/en/stable/tutorials/physics/using_character_body_2d.html
- *Ray-casting*: https://docs.godotengine.org/en/stable/tutorials/physics/ray-casting.html
- *Using Jolt Physics*: https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html
- *Standard Material 3D and ORM Material 3D*: https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html
- *Using Voxel global illumination*: https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_voxel_gi.html
- *3D navigation overview*: https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_introduction_3d.html

Interface, audio and data:

- *Using Containers*: https://docs.godotengine.org/en/stable/tutorials/ui/gui_containers.html
- *Audio buses*: https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html
- *Saving games*: https://docs.godotengine.org/en/stable/tutorials/io/saving_games.html
- *File paths in Godot projects*: https://docs.godotengine.org/en/stable/tutorials/io/data_paths.html

Shaders, performance and debugging:

- *Your first 2D shader*: https://docs.godotengine.org/en/stable/tutorials/shaders/your_first_shader/your_first_2d_shader.html
- *Shading language*: https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shading_language.html
- *General optimization tips*: https://docs.godotengine.org/en/stable/tutorials/performance/general_optimization.html
- *Overview of debugging tools*: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/overview_of_debugging_tools.html
- *The Profiler*: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html

Exporting and licences:

- *Exporting projects*: https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html
- *Exporting for the Web*: https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html
- *Exporting for Android*: https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html
- *Feature tags*: https://docs.godotengine.org/en/stable/tutorials/export/feature_tags.html
- *Command line tutorial*: https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html
- *Complying with licenses*: https://docs.godotengine.org/en/stable/about/complying_with_licenses.html
- *System requirements*: https://docs.godotengine.org/en/stable/about/system_requirements.html

The built-in class reference (press F1 in the editor) is the same text as the online class pages, matched to your installed version.

## D.3 Publishing

- Valve, *Steam Direct Fee* (Steamworks documentation): https://partner.steamgames.com/doc/gettingstarted/appfee
- itch.io, *Pushing builds with butler*: https://itch.io/docs/butler/pushing.html
- GodotSteam, a community extension giving Godot access to the Steamworks API: https://godotsteam.com/

## D.4 Free assets

Check each asset’s own licence page before use; licences can differ between packs on the same site.

- Kenney (CC0 game art and audio): https://kenney.nl/assets
- Poly Haven (CC0 models, textures and HDRIs): https://polyhaven.com/
- Freesound (sound effects under various Creative Commons licences): https://freesound.org/

## D.5 Tools

- godot-gdscript-toolkit (`gdtoolkit`), the parser, linter and formatter used to check this book’s GDScript listings: https://github.com/Scony/godot-gdscript-toolkit
- Godot documentation source, used to check API names and signatures against the 4.8 class reference: https://github.com/godotengine/godot-docs

## D.6 Elsewhere in this library

- The game programming fundamentals book (Python and pygame) covers game loops, vectors, collision and state machines without an engine, and is the best background for Chapters 6 and 8.
- The browser 3D book (three.js) covers the 3D maths and rendering ideas of Chapters 12 to 14 from a web developer’s angle.
- The Unity and C# book is the natural comparison if you want to see how another engine handles scenes, components and physics.
- The game AI book goes much further than the chaser in Chapters 13 and 15: steering, behaviour trees, utility AI, planning and learning agents.
- The Python fundamentals and data structures and algorithms books are useful if you are new to programming or want to understand the grids, queues and graphs behind path-finding.
