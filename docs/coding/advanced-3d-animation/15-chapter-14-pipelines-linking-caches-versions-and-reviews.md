# Chapter 14. Pipelines: linking, caches, versions and reviews


On a solo short you can keep everything in one file. On a team, animation moves between departments: layout hands shots to animation, animation hands caches to effects, lighting and rendering, and every change upstream has to reach everyone downstream without breaking their work. *Advanced Blender for Game Developers* (chapter 19) covers asset libraries, linking, USD and version control from the asset side. This chapter covers the same machinery from the animator’s chair: how shots are structured, what an animation department delivers, and the habits that keep work from being lost or overwritten.

## How a shot is organised

| Level | Example | What lives there |
| --- | --- | --- |
| Project | the film or game | Global settings, frame rate, colour management, naming rules |
| Sequence | sq010 | Shots that belong to one scene or location |
| Shot | sq010\_sh0040 | One camera cut, with its frame range and handles |
| Task | anim, layout, fx, lighting | One department’s work file and publishes for the shot |
| Asset | the hero character, the cup | Model, rig, materials; linked into many shots, never copied |

Two rules follow. **Assets are linked, not appended**: a shot file references the character’s published rig, so a rig fix reaches every shot. **Frame ranges have handles**: a shot that cuts from frame 1001 to 1096 is animated from about 993 to 1104, so editors can trim and motion blur and simulations have frames on either side. Starting shots at frame 1001 is a common convention because it leaves room for pre-roll without negative frame numbers.

## Linking rigs and animating on overrides

In Blender, a shot links the character collection from the published asset file and creates a **library override** of the rig, which makes the rig’s pose and animation editable in the shot while the mesh, the rig’s construction and the materials stay linked to the asset. When the rigger publishes a fix, the next time the shot opens the override picks it up and the animation stays. Maya’s equivalent is file referencing, with animation stored in the shot as edits on the reference.

What breaks overrides and references is renaming. If the rigger renames a control, every shot keyed on it loses that control’s animation. Studios therefore freeze control names once animation starts, and treat any rename as a migration with a script that moves keys from the old name to the new.

## What animation delivers: caches

Downstream departments do not want your rig. Lighting would have to evaluate it, effects would have to understand it, and a rig change after approval would silently change the approved shot. Animation therefore delivers **caches**: the evaluated result, baked per frame.

- **Alembic** stores baked geometry: every vertex position on every frame (or transforms for rigid objects). It is simple, universal, and large.
- **USD** (Universal Scene Description, open-sourced by Pixar in 2016) is a scene format and a system for layering edits from many departments. It can store baked points like Alembic, but it can also store skeletons, skinning and blend-shape animation compactly (the UsdSkel schema) and combine layers from layout, animation and effects without anyone overwriting anyone else’s work.

The listing exports a squashing, moving sphere (deformation from an animated shape key, plus a transform) to both formats, reads each back and compares it with the original scene.

```python
# caches.py
import bpy, os
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 1))
ball = bpy.context.active_object
ball.shape_key_add(name="Basis"); sq = ball.shape_key_add(name="squash")
for v in sq.data:
    v.co.z = 1 + (v.co.z - 1) * 0.6; v.co.x *= 1.25; v.co.y *= 1.25
for f, val in ((1, 0.0), (12, 1.0), (24, 0.0)):
    sq.value = val; sq.keyframe_insert("value", frame=f)
ball.location = (0, 0, 1); ball.keyframe_insert("location", frame=1)
ball.location = (2, 0, 1); ball.keyframe_insert("location", frame=24)

ref = scene_verts(ball, 12)                     # evaluated vertices in world space
bpy.ops.wm.alembic_export(filepath=abc, start=1, end=24, selected=False)
bpy.ops.wm.usd_export(filepath=usd, export_animation=True)
# ...import each file back, evaluate the imported mesh at frame 12, compare with ref
```

Output (run):

```text
ball.abc: 702 KB
ball.usdc: 28 KB
Alembic: 482 vertices, max difference at frame 12: 0.000 mm
USD: 482 vertices, max difference at frame 12: 0.000 mm
```

Both caches reproduce the scene exactly, but they did it differently, which the file sizes give away. The Alembic file baked all 482 vertex positions on all 24 frames. The USD exporter wrote the shape key as a blend shape with an animated weight, plus the transform; reading it back into Blender produced a mesh with the squash shape key, driven through an armature object the importer creates for UsdSkel data. The USD file is 25 times smaller and still editable, but it also needs the reading program to understand UsdSkel. Choose per destination: baked points for effects and renderers that want plain geometry, skeletal USD for engines and pipelines that will keep evaluating it.

Cache checklist before delivering a shot:

1. Bake with the handles (the full frame range plus margin).
2. Include only what downstream needs: the render mesh, not the rig’s control shapes or proxy meshes.
3. Keep names and hierarchy stable between versions so lighting’s material assignments survive.
4. Check the cache, not the rig: open it in a clean file, play it, and compare a few frames with the playblast.

## Versions and publishes

Two habits prevent almost all lost work. **Never overwrite: always save a new version.** And **separate work files from publishes**: a work file is yours and changes constantly; a publish is a frozen version that other departments may use, which nobody ever changes again.

```python
# versions.py (core)
PATTERN = re.compile(r"^(?P<shot>sq\d{3}_sh\d{4})_(?P<task>anim|layout|fx)_v(?P<ver>\d{3})\.blend$")

def next_version(folder, shot, task):
    vers = [int(m["ver"]) for p in folder.iterdir()
            if (m := PATTERN.match(p.name)) and m["shot"] == shot and m["task"] == task]
    return max(vers, default=0) + 1

def publish(work_file, publish_root, note):
    """Copy a work version to an immutable publish and record it in a manifest."""
    m = PATTERN.match(work_file.name)
    pub_dir = publish_root / m["shot"] / m["task"]; pub_dir.mkdir(parents=True, exist_ok=True)
    target = pub_dir / work_file.name
    if target.exists():
        raise FileExistsError(f"{target.name} is already published; publishes are never overwritten")
    data = work_file.read_bytes(); target.write_bytes(data)
    # ...append file name, version, a hash of the contents, the note and the time to manifest.json
```

Output (run, in a temporary folder):

```text
saved sq010_sh0040_anim_v001.blend
saved sq010_sh0040_anim_v002.blend
saved sq010_sh0040_anim_v003.blend
published sq010_sh0040/anim/sq010_sh0040_anim_v003.blend 8657511f7f0c blocking approved by director
refused: sq010_sh0040_anim_v003.blend is already published; publishes are never overwritten
next work version: 4
```

The manifest’s content hash lets anyone confirm later that the file lighting rendered is the file the director approved. In a real pipeline these functions are part of the production tracker’s tools rather than hand-written scripts, but the rules are the same everywhere.

For version control of the files themselves, film studios mostly rely on these versioned folders and a tracker; game studios usually put animation in the same version control as the game (Perforce Helix Core is common for large binary files; Git with Git LFS is common for smaller teams). Either way, binary scene files cannot be merged, so the tool must support **locking**: one animator checks a shot out, everyone else sees it is taken.

## Reviews and notes

Animation is reviewed in **dailies**: the supervisor and director watch the day’s playblasts together, and each shot gets notes. The tools around this vary (Autodesk Flow Production Tracking, formerly ShotGrid; ftrack; the open-source Kitsu, which Blender Studio uses with a Blender add-on; SyncSketch for drawn-over notes), but good practice does not:

- **Playblast with a slate**: shot name, version, frame number, date and the artist burned into the frame, so a note always refers to a specific version and frame.
- **Review at full speed with sound first**, then step through for specifics.
- **Notes as tasks**: each note is a checkbox on the shot, so nothing is lost between dailies.
- **Show the reference** alongside the shot when the note is about mechanics.

Chapter 15 covers giving notes as a lead.

## Rendering farms and frame budgets

Animation rarely renders its own frames, but animators should know the budget their shots imply. A 4-second shot at 24 fps is 96 frames; at 20 minutes per frame on one machine that is 32 hours, which is why studios render on farms. Blender’s open-source **Flamenco** manages renders across many machines; commercial farm managers do the same for other packages. For animation, the useful habit is to request test renders of a few frames (first, last, and the fastest motion for motion blur) before a full render.

## Exercises

1. **Handles.** A shot is cut from 1001 to 1072 with 8-frame handles. What range do you animate and cache, and how many frames is that?
2. **Format choice.** For each destination, choose Alembic or skeletal USD and give the reason: an effects artist adding dust to footsteps; a game engine importing a cinematic; a renderer that only reads geometry; a lighting team that may receive animation updates for a week.
3. **Rename migration.** A rigger renames the control `hand_ik.L` to `IK_hand.L` after 40 shots are animated. Outline a script that moves the animation in every shot file, and the checks it should run before saving.
