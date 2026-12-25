# Chapter 14. Pipeline engineering: headless tools, validation and rig regression tests


Every studio eventually learns the same lesson: the most expensive animation bugs are not in the animation. They are in a rig that changed under hundreds of finished shots, an export setting that differs on one machine, a scale left unapplied on a mesh, or a cache written at the wrong frame rate. They are found late, by someone looking at a render, and fixed by hand in every affected shot. Pipeline engineering is the discipline of finding them early and automatically. This chapter shows the three tools that do most of that work: running the animation software without its interface, validating assets against rules before they are published, and regression-testing rigs so a change to deformation is caught before it reaches a shot.

## Running Blender headless

Everything in this book’s Blender listings ran without Blender’s interface, through the `bpy` module, which packages Blender as an ordinary Python module. The other common way is the Blender executable in background mode:

```text
blender --background --factory-startup --python validate_rig.py -- path/to/rig.blend
```

`--background` runs without a window, `--factory-startup` ignores the user’s preferences and add-ons so results do not depend on whose machine runs it, and everything after `--` is passed to the script in `sys.argv`. The same pattern exists for Maya (`mayapy` and standalone mode), Houdini (`hython`) and the game engines’ command-line modes. Once a tool runs headless it can run on a build farm, in continuous integration (CI) on every commit, or on a schedule overnight.

## Validation before publishing

A **validator** checks an asset against the studio’s rules at the moment someone publishes it, and refuses or warns if it breaks them. Typical rig and animation rules:

| Rule | Why |
| --- | --- |
| Naming conventions (DEF-, CTRL-, MCH- prefixes; left and right suffixes) | Tools find bones by name; mirroring depends on consistent suffixes |
| Only deform bones deform | A control bone with deform switched on adds an unweighted influence and changes exports |
| No unapplied scale or rotation on meshes and armatures | Deformation, physics and exports all go subtly wrong |
| Weights normalised, no unweighted vertices, influences per vertex within the engine’s limit | Engines often allow only four or eight influences per vertex |
| Keys only on controls, never on deform or mechanism bones | Animation on the wrong bones is lost when the rig updates |
| Frame range, frame rate and units match the shot | The most common cause of caches that do not line up |
| No missing linked files, textures or references | Shots that render on one machine and not another |

Open-source frameworks such as **Pyblish** organise this pattern into stages (in Pyblish’s terms, selection, validation, extraction and conform, the last of which integrates the result into the pipeline), and many studios build their own on the same lines. Whatever the framework, the rules should be code, versioned with the pipeline, with a clear message for each failure that says what to fix.

## Regression-testing a rig

Validation checks rules; it cannot tell you whether the rig still deforms the way the approved version did. A **rig regression test** can. It poses the rig in a fixed set of test poses, records every deformed vertex position for the approved version as a baseline, and compares each new version against it. Any vertex that moves more than a tolerance in any pose is a change someone has to approve.

The listing builds a two-bone arm rig with a control bone and a skinned mesh, records a baseline for four poses (rest, elbow at 90 degrees, reaching up and fully folded), then tests three new versions: one with no change, one where a rigger repaints the elbow weights slightly, and one where a 2% scale was accidentally left on the mesh.

```python
# c14_rig_regression.py (abridged: rig building omitted)
POSES = {"rest": (0, 0), "elbow_90": (0, 90), "reach_up": (150, 20), "fold": (40, 140)}

def deformed(rig, skin):
    out = {}
    for name, (sh, el) in POSES.items():
        for bone, ang in (("DEF-upper", sh), ("DEF-lower", el)):
            pb = rig.pose.bones[bone]; pb.rotation_mode = "XYZ"
            pb.rotation_euler = (math.radians(ang), 0, 0)
        bpy.context.view_layer.update()
        ev = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = ev.to_mesh(); out[name] = np.array([skin.matrix_world @ v.co for v in m.vertices]); ev.to_mesh_clear()
    return out

def validate(rig, skin):
    issues = []
    for b in rig.data.bones:
        if not (b.name.startswith("DEF-") or b.name.startswith("CTRL-")):
            issues.append(f"bone {b.name}: name has no DEF- or CTRL- prefix")
        if b.name.startswith("CTRL-") and b.use_deform:
            issues.append(f"bone {b.name}: control bone set to deform")
    if any(abs(s - 1) > 1e-6 for s in skin.scale):
        issues.append(f"mesh {skin.name}: unapplied scale {tuple(round(s, 3) for s in skin.scale)}")
    ...                                              # weight normalisation check
    return issues

baseline = deformed(*build_rig())                    # version 1, approved
```

Output (run in `bpy` 5.3.1):

```text
v2 (no change): largest change 0.00 mm (pose rest)
    validation: no issues
v3 (elbow repaint): largest change 12.67 mm (pose fold)
    mesh arm_skin: vertex weights not normalised (first at vertex 61, sum 1.15)
v4 (scale left on): largest change 5.70 mm (pose reach_up)
    mesh arm_skin: unapplied scale (1.0, 1.0, 1.02)
```

The unchanged version passes both tests with zero deformation difference, which is the first thing to confirm: a regression test that reports noise on an unchanged asset is useless, and Blender’s deformation is deterministic enough to compare exactly here. The repainted elbow passes nothing quietly: the deformation test shows vertices moving up to 12.7 mm in the folded pose (and much less in the others, because the change only matters when the elbow bends a lot), and the validator adds that the repaint left weights unnormalised. The scale mistake is the most dangerous kind of change, because it is invisible in the rest pose: the validator catches the unapplied scale directly, and the deformation test shows its effect only when the arm reaches up (5.7 mm).

In production, the comparison is the start of a conversation, not the end. A change of 12 mm in the fold pose might be exactly the improvement the rigger intended, in which case a supervisor approves it and the baseline is updated; or it might break 300 shots where the character’s hand rests on a table. Good regression tools make that judgement easy: they render before-and-after images of the worst poses, list which shots use the poses that changed most, and store each approved baseline with the rig version it belongs to.

## Choosing test poses

Test poses should cover where deformation is hardest and where shots depend on it:

1. **Range of motion extremes** for every joint: full flexion, extension and twist.
2. **Combination poses** that trigger correctives: arm raised and twisted, elbow bent with forearm turned.
3. **Production poses** taken from real approved shots, especially contact poses (hands on hips, sitting, holding props).
4. **Face poses** for facial rigs: each FACS shape alone at full weight, plus the common combinations.

## What else to automate

| Check | When it runs |
| --- | --- |
| Rig validation and regression | Every rig publish, in CI |
| Animation export round trip (Chapter 13) | Every exporter or tool update, and nightly on a sample of shots |
| Motion data QA (Chapter 11) | Every capture ingest |
| Compression error on contacts (Chapter 4) | Every engine build that changes animation import or codec settings |
| Shot consistency (frame range, frame rate, units, cache versions) | Every shot publish |
| Performance budgets (rig evaluation time, bone counts, vertex influences) | Every rig and character publish |

Rig evaluation speed deserves its own test. The second book (Chapter 4) listed what makes rigs slow; an automated timing test (evaluate a fixed animation, report frames per second, compare against the previous version) catches a rigger’s new constraint that halves interactive playback before animators feel it.

## Exercises

1. **Tolerance.** What tolerance would you set for the rig regression test, and should it be the same for every pose and every part of the mesh? Propose a rule for a character whose face is seen in close-up and whose feet rarely are.
2. **A fourth rule.** Add a validator rule that reports any vertex influenced by more than two bones in this rig (an engine limit), and test it by adding a third deform bone.
3. **Which shots?** Sketch how you would find every shot affected by the elbow repaint, given that each shot’s animation is stored as baked bone rotations. What would you measure?
