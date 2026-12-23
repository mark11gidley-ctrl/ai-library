# Preface


This book picks up where *Blender for Game Developers* stopped. That book taught you to model, unwrap, texture, rig, animate and export one asset, the Walker mech, and to script the jobs around it. This one is about doing that work at production quality and at production scale: on a team, for a game that has budgets, deadlines and an engine at the other end.

The difference shows up everywhere. A hobby prop is modeled once; a production prop comes out of a generator with a seed, three levels of detail and a collision hull. A hobby character has automatic weights and one walk; a production character has joint loops placed for deformation, a control rig that animators enjoy, corrective shape keys, a face that a capture system can drive and a clip library with root motion. A hobby export is a menu click; a production export is a validated, hashed, repeatable job that runs on a build machine and fails loudly when someone breaks a rule.

## Who it is for

1. **Technical artists** who build the tools, generators, rigs and pipelines that other artists use.
2. **Game programmers** who own the asset pipeline and want to understand what happens before a file reaches the engine.
3. **Environment and character artists** who know Blender and want to work the way studios do.
4. **Readers of book one** who finished the Walker and want the next step.

You should be comfortable with everything in book one: the interface, modifiers, UVs, PBR materials, basic baking and rigging, actions, glTF and FBX export, and the `bpy` and `bmesh` APIs. Where this book builds on a topic book one introduced, it says so and goes deeper rather than repeating it.

## What you will build: Scrapyard Outpost

The running project is **Scrapyard Outpost**, a small playable level for a scrap-mech game. It is built across the book:

| Part | Chapters | What it adds to the outpost |
| --- | --- | --- |
| Foundations and procedural work | 1 to 4 | A pinned studio setup and master file; Geometry Nodes tools that tag scrap with wear; zones, lists and node tools; generators for scrap piles, pipe runs and outpost shells |
| Characters | 5 to 7 | The Scavenger, the Walker's 1.75 m pilot: deformation topology, a sculpted high poly and a retopologized low poly, and a full bake with cages, utility maps and channel packing |
| Surfaces and worlds | 8 to 10 | A layered scrap-metal material library; a modular outpost kit on a 2 m grid; a terrain tile with splatmaps, rule-based scatter, foliage cards and impostors |
| Rigging and animation | 11 to 13 | A control rig with IK/FK switching and foot roll; weights, face shapes and correctives; an animation library with slotted actions, root motion and baking |
| Simulation and effects | 14 to 15 | A fracturing wall, a cloth banner and baked caches; flipbooks and vertex animation textures for real-time effects |
| Presentation and tools | 16 to 17 | Portfolio renders (beauty, clay, wireframe, turntable); the *Outpost Tools* add-on with tests |
| Pipelines | 18 to 20 | A validation and multi-engine export pipeline; asset libraries, linking, USD and Git; a capstone that builds, validates, exports and renders the whole level |

<figure markdown="span">
  ![The capstone tile of Scrapyard Outpost, built, validated and exported by the chapter 20 scripts and rendered in Cycles.](images/blender-advanced/fig_ch20_hero.png){ loading=lazy }
  <figcaption>The capstone tile of Scrapyard Outpost, built, validated and exported by the chapter 20 scripts and rendered in Cycles.</figcaption>
</figure>

## How the code was tested

The book targets **Blender 5.3**, released on 10 November 2026, and every script was checked against 5.3.1. Blender 5.2 is the current long-term support release (14 July 2026, supported until July 2028), and chapter 1 explains how to choose between them for a project.

Every Python listing followed by an output block was run with the `bpy` module 5.3.1 from the Python Package Index (Blender packaged as a Python module) on Python 3.13, and the outputs are pasted from those runs. Blender's own log lines (timestamps, "Saved" notices, exporter progress) are trimmed and long paths shortened to `work/...`. Timings and render times will differ on your machine. In all, 182 scripts were run for the chapters and solutions, and the figures were rendered by those scripts in Cycles on the CPU.

Some things could not be run in that headless environment, and each is marked where it appears:

- **EEVEE renders**, which need a GPU. The book renders with Cycles.
- **The `blender` command-line program**, which was not installed; the same scripts were run through the module, and the command lines shown follow the manual.
- **Mantaflow smoke and fluid**, whose solver fails inside the `bpy` module. Chapter 14 shows the setup without its bake, and chapter 15 builds its smoke flipbook from a procedural volume instead.
- **Code for other programs**: Godot shaders, Unity and Unreal import steps, and CI workflow files.
- **Hand walkthroughs in the interface**, which were written against the 5.3 manual and the menu definitions in Blender's own UI code, but not clicked through.

## The helper module

Every chapter's scripts start the same way:

```python
import adv_common as C

C.reset()
```

`adv_common.py` is a small module of shared helpers: an empty scene with metric units, the Scavenger's base mesh and deform skeleton, triangle counting, and a quick studio render. Chapter 1 introduces it and Appendix D lists it in full. Every chapter's scripts build what they need from an empty scene, so you can start with any chapter. Within a chapter, run the scripts in the order they appear, because later ones sometimes open a file an earlier one saved.

## How to use this book

Chapters 1 to 4 come first if you want to build tools; chapters 5 to 7 and 11 to 13 form a character track; chapters 8 to 10 and 14 to 15 an environment and effects track; chapters 16 to 19 a pipeline track. Chapter 20 ties them together. Every chapter has numbered sections, at least one step-by-step walkthrough in the interface, a table of common mistakes, pro tips and five exercises. Full solutions are in Appendix A, with code that was run. Appendix B is a glossary, Appendix C the references, and Appendix D the helper module.

Keyboard shortcuts are written like **Ctrl+B**, and menu paths like **Object > Apply > Scale**. Units are meters, with 1 Blender unit = 1 m, which is what Godot, Unity and Unreal (after its import scale) expect.
