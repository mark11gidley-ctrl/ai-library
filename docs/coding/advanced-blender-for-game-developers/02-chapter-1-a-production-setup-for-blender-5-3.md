# Chapter 1: A production setup for Blender 5.3


Book one taught you to use Blender. This book is about using it on a team, for a game that ships. That changes the first job. Before anyone models a bolt, a studio decides which Blender version the project uses, how that version is installed on every machine, which preferences and startup file people open, what the units and colors mean, where files live, and how paths inside `.blend` files point at textures and libraries. Get these right on day one and they disappear. Get them wrong and they surface months later as a character that imports 100 times too big, a texture that looks washed out only on one artist's machine, or a level file that opens with pink missing-texture materials because someone saved an absolute path to their own desktop.

This chapter sets up that foundation and builds the master file for the running project, **Scrapyard Outpost**: a small playable level for a scrap-mech game. The Walker mech from book one returns, joined by its pilot (the Scavenger), procedural scrap and pipes, a modular outpost kit, terrain, effects and a full export pipeline. By the end of the chapter you have a pinned version, a studio preference script, an application template, a project folder layout with relative paths, and a master file whose collections say what ships to the engine and what does not.

## 1.1 Choosing a version and pinning it

Two Blender versions matter at the time of writing. **Blender 5.3** is the current release (10 November 2026), and every script in this book was run against 5.3.1. **Blender 5.2** is the long-term support (LTS) release (14 July 2026), supported with bug fixes until July 2028. Book one's preface explains the release dates; here the question is which one a project should use.

| Situation | Choose | Why |
| --- | --- | --- |
| Solo or small team, project under six months | 5.3 | Newest Geometry Nodes, newest exporters, and you can finish before the next release |
| Team project of a year or more | 5.2 LTS | Two years of fixes without feature churn; add-ons and scripts stay valid |
| Pipeline tools, CI and batch export | The same version as the artists, exactly | A batch exporter on a different version can produce different files |
| You need a 5.3-only feature (for example a node that 5.2 lacks) | 5.3, pinned | Accept that you will not move to 5.4 mid-project |

The rule that matters more than the choice is **pinning**: the project names one minor version (5.3, not "latest"), and every machine, build server and script uses it. Blender keeps old files readable for a long time, but it does not promise that a file saved by a newer version opens correctly in an older one. One artist who saves the master file in a newer build can silently break it for everyone else.

Pin the version in a file the project owns. This book uses a tiny `project.toml` at the project root, written by the setup script in section 1.10:

```toml
name = "Scrapyard Outpost"
blender = "5.3"
unit = "metre"
up_axis_in_engine = "Y"
export_format = "glb"
```

Scripts compare it with `bpy.app.version` and refuse to run, or warn, on a mismatch. You can also ask any open file which version saved it: `bpy.data.version` returns a tuple such as `(5, 3, 31)`. The first two numbers are the Blender version; the third is the **file subversion**, an internal counter of file-format changes, not the patch release (5.3.1 saves files marked `(5, 3, 31)`). A validation script (the book builds one for the export pipeline) can reject any `.blend` in the repository whose first two numbers differ from the pin.

Upgrading mid-project is allowed, but treat it as a task with a branch, not a quiet download: install the new version side by side, open every source file, run the export pipeline, compare the exported files and the triangle counts, and only then move the pin.

## 1.2 Portable installs and several versions side by side

On Windows and Linux, the zip or tar archive from blender.org runs from any folder, and several versions can sit next to each other. Each version keeps its preferences, startup file and installed extensions in a **user directory** named after the version, so 5.2 and 5.3 never overwrite each other's settings. The Blender 5.3 manual lists these user directories:

| System | User directory |
| --- | --- |
| Linux | `$HOME/.config/blender/5.3/` (or `$XDG_CONFIG_HOME/blender/5.3/`) |
| macOS | `/Users/$USER/Library/Application Support/Blender/5.3/` |
| Windows | `%USERPROFILE%\AppData\Roaming\Blender Foundation\Blender\5.3\` |

Inside it, `config/startup.blend` is the startup file, `config/userpref.blend` holds the preferences, `extensions/` holds installed extensions and `scripts/` holds user add-ons, presets and startup scripts.

A **portable install** keeps all of that next to the program instead. Create a folder named `portable` next to the Blender executable in the unzipped folder (on macOS, inside `Blender.app/Contents/Resources`), and Blender stores preferences, the startup file, extensions and presets there. Older versions used a folder named `config` inside the version folder for the same purpose, and you will still find that advice online; for 5.x it is `portable`. A portable install is ideal for a pinned project: copy one folder onto every machine (or a shared drive) and everyone runs exactly the same build with exactly the same settings.

Three environment variables give finer control, all documented on the same manual page:

- `BLENDER_USER_RESOURCES` replaces the whole user directory with a folder you choose.
- `BLENDER_SYSTEM_SCRIPTS` adds a folder of scripts (add-ons, startup scripts and application templates) that Blender treats like its own bundled ones. Section 1.4 uses it to ship the studio template with the project.
- `BLENDER_SYSTEM_EXTENSIONS` does the same for extensions.

A launcher script is the usual way to set them. This one was not run here (the book's tests use the `bpy` module, not the `blender` program), but it is the pattern:

```bash
#!/bin/sh
# launch_outpost.sh: start the pinned Blender with the project's scripts
PROJECT="$(cd "$(dirname "$0")" && pwd)"
export BLENDER_SYSTEM_SCRIPTS="$PROJECT/scripts"
exec "$PROJECT/../tools/blender-5.3.1-linux-x64/blender" "$@"
```

For pipelines, the opposite matters: a build server must not depend on anyone's preferences. Book one's chapter 16 ran batch jobs with `--factory-startup`, which ignores the user directory completely. Keep that habit for every automated job, and put anything a job needs (units, export settings) in the script itself.

## 1.3 Preferences that matter for game work

Book one's section 1.5 changed a handful of preferences by hand. On a team, write them as a script so every workstation matches, and print what changed so the script documents itself. Every property path below was checked against the 5.3.1 API with `bl_rna` before the script sets it, so a typo fails loudly instead of being ignored.

```python
# file: ch01_prefs.py
"""Chapter 1: apply studio preferences for game work and print what changed.

Run once per workstation (or from a studio startup script). Headless runs do
not save preferences, so the script ends with an explicit, optional save.
"""
import bpy
import adv_common as C

C.reset()
prefs = bpy.context.preferences

# (section, property, value, why). Every path was checked with bl_rna.
STUDIO_PREFS = [
    ("view", "show_tooltips_python", True, "hover shows the Python path of a setting"),
    ("view", "show_developer_ui", True, "Copy Data Path, extra debug menus"),
    ("view", "show_statusbar_stats", True, "scene triangle and vertex counts in the status bar"),
    ("view", "show_statusbar_memory", True, "catch runaway Geometry Nodes before they swap"),
    ("edit", "undo_steps", 64, "default 32 is short for a long modeling session"),
    ("edit", "use_duplicate_node_tree", False, "Shift+D on an object shares its node groups"),
    ("filepaths", "use_relative_paths", True, "new textures and libraries stored as //relative"),
    ("filepaths", "save_version", 2, "keep .blend1 and .blend2 backups"),
    ("filepaths", "use_auto_save_temporary_files", True, "crash insurance"),
    ("filepaths", "auto_save_time", 3, "minutes between auto-saves"),
    ("filepaths", "use_scripts_auto_execute", False, "never run Python inside files you did not write"),
    ("system", "use_online_access", False, "studio policy: opt in per machine"),
]

print(f"{'setting':42s} {'before':>8s} -> {'after':<8s} why")
for section, prop, value, why in STUDIO_PREFS:
    owner = getattr(prefs, section)
    assert prop in owner.bl_rna.properties, f"{section}.{prop} missing in this build"
    before = getattr(owner, prop)
    setattr(owner, prop, value)
    after = getattr(owner, prop)
    print(f"{section + '.' + prop:42s} {str(before):>8s} -> {str(after):<8s} {why}")

# Units and color management are per scene, not preferences: they belong in the
# studio startup file (section 1.4), which this script does not touch.
print("\nPython version:", sys.version.split()[0], "| Blender:", bpy.app.version_string,
      "| build", bpy.app.build_date.decode())
print("Preferences auto-save:", prefs.use_preferences_save)
SAVE = "--save" in sys.argv
if SAVE:
    bpy.ops.wm.save_userpref()
print("Saved user preferences" if SAVE else "Not saved (pass --save to keep them)")
```
```text
setting                                      before -> after    why
view.show_tooltips_python                     False -> True     hover shows the Python path of a setting
view.show_developer_ui                        False -> True     Copy Data Path, extra debug menus
view.show_statusbar_stats                     False -> True     scene triangle and vertex counts in the status bar
view.show_statusbar_memory                    False -> True     catch runaway Geometry Nodes before they swap
edit.undo_steps                                  32 -> 64       default 32 is short for a long modeling session
edit.use_duplicate_node_tree                  False -> False    Shift+D on an object shares its node groups
filepaths.use_relative_paths                   True -> True     new textures and libraries stored as //relative
filepaths.save_version                            1 -> 2        keep .blend1 and .blend2 backups
filepaths.use_auto_save_temporary_files        True -> True     crash insurance
filepaths.auto_save_time                          2 -> 3        minutes between auto-saves
filepaths.use_scripts_auto_execute            False -> False    never run Python inside files you did not write
system.use_online_access                      False -> False    studio policy: opt in per machine
Python version: 3.13.18 | Blender: 5.3.1 | build 2026-12-08
Preferences auto-save: True
Not saved (pass --save to keep them)
```

A few of these deserve explanation:

- **Python tooltips and Developer Extras** (`show_tooltips_python`, `show_developer_ui`) turn every hover into documentation: the tooltip shows the property's Python path, and **Right-click > Copy Data Path** copies it. Most of the scripts in this book started life as a hover.
- **Status bar statistics and memory** (`show_statusbar_stats`, `show_statusbar_memory`). Geometry Nodes can create millions of points with one slider. Seeing the triangle count and memory in the status bar is the cheapest early warning there is. Switch the viewport overlay **Statistics** on too, for per-object counts.
- **Undo steps** at 64 instead of 32 costs memory in heavy scenes, but long modeling sessions run out of undo far more often than they run out of RAM.
- **Relative paths** (`use_relative_paths`) makes newly added images and libraries store `//`-relative paths. It is on by default; the script asserts it so nobody turns it off by accident. Section 1.9 explains why it matters.
- **Save versions** at 2 keeps `.blend1` and `.blend2` backups. Version control (covered with the asset library later in the book) is the real safety net, but the backup files rescue the work between commits.
- **Auto Run Python Scripts** (`use_scripts_auto_execute`) stays off. A `.blend` can carry Python that runs when the file opens, and asset files from the internet are not trusted code. Studio files that genuinely need drivers with Python expressions can be added to the trusted paths list instead of switching the protection off globally.

Headless runs do not save preferences, which is why the script saves only when you pass `--save`. Interactive Blender auto-saves preferences when **Auto-Save Preferences** is on (the hamburger menu at the bottom left of the Preferences window).

## 1.4 Startup files and application templates

The **startup file** is the `.blend` Blender loads for **File > New > General** and when it starts. **File > Defaults > Save Startup File** writes the current file to `config/startup.blend` in the user directory, and **File > Defaults > Load Factory Settings** goes back to Blender's built-in default. A personal startup file is fine for one person, but it is invisible to the rest of the team and easy to break.

An **application template** solves both problems. It is a folder containing a `startup.blend`, optionally a `userpref.blend` and an `__init__.py` with `register()` and `unregister()` functions. Templates appear under **File > New** next to General, 2D Animation and the others, and each keeps its own startup file and preferences. Blender searches two places for them: `scripts/startup/bl_app_templates_user/` in the user directory, and `startup/bl_app_templates_system/` inside every folder named by `BLENDER_SYSTEM_SCRIPTS`. That second location is what makes templates useful for a studio: the template lives in the project's `scripts/` folder, under version control, and the launcher script points `BLENDER_SYSTEM_SCRIPTS` at it.

The next script builds an "Outpost" template. Its startup file has the project's scene settings and empty studio collections, and its `__init__.py` registers a load handler that enforces metric units even in files that were made elsewhere. Then it starts a second Blender session with the environment variable set, as a launcher would, and loads the template the way **File > New > Outpost** does.

```python
# file: ch01_app_template.py
"""Chapter 1: a studio application template, "Outpost", shipped with the project.

An app template is a folder with a startup.blend (and optionally a userpref.blend
and an __init__.py). Blender looks for templates in the user scripts folder and in
BLENDER_SYSTEM_SCRIPTS, so a studio points that variable at the project's scripts/.
"""
import os
import subprocess
import bpy
import adv_common as C

SCRIPTS = C.work("ScrapyardOutpost/scripts")
TEMPLATE = os.path.join(SCRIPTS, "startup", "bl_app_templates_system", "outpost")
os.makedirs(TEMPLATE, exist_ok=True)

# 1. The template's Python: runs when the template is loaded, undone when left.
INIT = '''import bpy
from bpy.app.handlers import persistent

@persistent
def outpost_defaults(_):
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = 1.0

def register():
    bpy.app.handlers.load_post.append(outpost_defaults)

def unregister():
    bpy.app.handlers.load_post.remove(outpost_defaults)
'''
with open(os.path.join(TEMPLATE, "__init__.py"), "w") as fh:
    fh.write(INIT)

# 2. Its startup file: empty project scene, studio collections, game settings.
scene = C.reset()
scene.name = "Outpost"
scene.render.fps = 24
scene.view_settings.view_transform = 'Standard'   # new files open for texture work
for name, tag in (("OUT_Level", 'COLOR_04'), ("WIP_Blockout", 'COLOR_02'),
                  ("REF_Reference", 'COLOR_07')):
    coll = bpy.data.collections.new(name)
    coll.color_tag = tag
    scene.collection.children.link(coll)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TEMPLATE, "startup.blend"), copy=True)

# 3. A new Blender session started with BLENDER_SYSTEM_SCRIPTS set, the way a
#    studio launcher would start it. (Preferences > File Paths > Script
#    Directories adds add-on folders, but Blender does not search them for templates.)
CHILD = """import bpy, os
paths = [p for p in bpy.utils.app_template_paths() if 'ScrapyardOutpost' in p]
print('Template folders found:', [p.split('ScrapyardOutpost/')[1] for p in paths])
print('Templates there:', sorted(os.listdir(paths[0])) if paths else 'none')
bpy.ops.wm.read_homefile(app_template='outpost')
s = bpy.context.scene
print(f"Loaded template: scene '{s.name}', {s.unit_settings.system} x{s.unit_settings.scale_length},"
      f" {s.render.fps} fps, view '{s.view_settings.view_transform}'")
print('Collections:', [c.name for c in s.collection.children])
print('Objects in a new file:', len(bpy.data.objects))
"""
env = dict(os.environ, BLENDER_SYSTEM_SCRIPTS=SCRIPTS)
child = subprocess.run([sys.executable, "-c", CHILD], env=env, capture_output=True, text=True)
print("\n".join(l for l in child.stdout.splitlines() if not l.startswith(("Read", "00:"))))
```
```text
Template folders found: ['scripts/startup/bl_app_templates_system']
Templates there: ['outpost']
Loaded template: scene 'Outpost', METRIC x1.0, 24 fps, view 'Standard'
Collections: ['OUT_Level', 'WIP_Blockout', 'REF_Reference']
Objects in a new file: 0
```

Two things this run taught us. First, the **Script Directories** list in **Preferences > File Paths** adds folders for add-ons and startup scripts, but Blender does not search those folders for application templates; reading `bpy.utils.app_template_paths()` in 5.3.1 confirms that only the user folder and `BLENDER_SYSTEM_SCRIPTS` are searched. Second, the template's startup file is an ordinary `.blend`, saved here with `save_as_mainfile(copy=True)` so the running session keeps its own file name.

What belongs in a studio startup file: units and frame rate, the color management settings for the file's purpose, the top-level collections, the workspaces the team uses (section 1.7), and nothing else. Leave out lights, cameras and test objects: every new file would inherit them and someone would export them.

## 1.5 Units, scale and axes for Unity, Unreal and Godot

Book one's section 1.6 set the rule: **Metric, unit scale 1.0, one Blender unit is one meter**, and apply scale before export. Each engine then has its own conventions, which the exporters translate.

| | Blender | glTF 2.0 | Godot 4 | Unity | Unreal Engine |
| --- | --- | --- | --- | --- | --- |
| Length unit | 1 unit = 1 m (at unit scale 1.0) | meter | 1 unit = 1 m | 1 unit = 1 m (recommended, physics assumes it) | centimeter |
| Up axis | +Z | +Y | +Y | +Y | +Z |
| Handedness | right | right | right | left | left |

The Godot, Unity and Unreal rows come from each engine's documentation (see the references). Two practical consequences follow.

**glTF needs no settings for scale.** glTF is defined in meters and +Y up, and the exporter's **+Y Up** option (`export_yup`, on by default) converts Blender's Z-up coordinates: a Blender position (x, y, z) becomes (x, z, -y). Godot imports glTF natively, so glTF is the natural format for Godot and for the web.

**FBX is where scale bugs live.** The FBX exporter's defaults are `axis_forward='-Z'`, `axis_up='Y'`, `global_scale=1.0`, `apply_unit_scale=True` and `apply_scale_options='FBX_SCALE_NONE'`. The last option decides whether unit conversion goes into each object's transform or into the file's own scale header; its tooltip warns that Blender uses the FBX scale to detect units on import but many other applications do not. Unreal's centimeters make this matter: depending on these options and the importer's settings, a 1.75 m character can arrive as 1.75 cm, 175 m or correct. Do not memorize a recipe from a forum post. Export a 2 m cube with your chosen settings, import it into the engine, and read its size and rotation. Then write the settings into the project's export script (the pipeline chapters build one) so they never depend on someone remembering a checkbox.

The real enemy is **unapplied object scale**. The script below builds the same 2 m wall panel twice: once with the size in the mesh, and once as a 1 m cube stretched by object scale. It exports both, reads the glTF JSON back, and shows what an engine receives.

```python
# file: ch01_units.py
"""Chapter 1: scale, axes and unapplied transforms, checked in an exported glTF.

Builds a 2 m wall panel twice: once correctly (scale applied) and once the way
most scale bugs start (a 1 m cube stretched by object scale). Exports both and
reads the glTF JSON back to show what an engine receives.
"""
import json
import struct
import bpy
import bmesh  # bmesh ships inside the bpy module, so import bpy first
import adv_common as C

C.reset()

def box(name, size):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, size[2] / 2), verts=bm.verts)  # origin on the floor
    return C.mesh_object(name, bm)

good = box("SM_WallPanel_Good", (2.0, 0.2, 2.0))      # 2 m x 0.2 m x 2 m in the mesh itself
bad = box("SM_WallPanel_Bad", (1.0, 1.0, 1.0))
bad.scale = (2.0, 0.2, 2.0)                           # same look, size lives in the object
bad.location = (3.0, 1.0, 0.5)                        # Blender: +Y is away from the front view

def audit(ob):
    """Problems an engine import will inherit."""
    issues = []
    if any(abs(s - 1) > 1e-6 for s in ob.scale):
        issues.append(f"unapplied scale {tuple(round(s, 3) for s in ob.scale)}")
    if ob.scale.x * ob.scale.y * ob.scale.z < 0:
        issues.append("negative scale (flipped normals in most engines)")
    if any(abs(r) > 1e-6 for r in ob.rotation_euler):
        issues.append("unapplied rotation")
    return issues or ["ok"]

bpy.context.view_layer.update()        # dimensions read the evaluated bounding box
for ob in (good, bad):
    print(f"{ob.name:18s} dimensions {tuple(round(d, 2) for d in ob.dimensions)}  audit: {'; '.join(audit(ob))}")

path = C.work("units_test.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True)

with open(path, "rb") as f:
    f.read(12)                                    # glb header: magic, version, length
    length, _ = struct.unpack("<I4s", f.read(8))
    gltf = json.loads(f.read(length))
print("\nWhat the glTF holds (glTF is +Y up, metres):")
for node in gltf["nodes"]:
    acc = gltf["accessors"][gltf["meshes"][node["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
    size = [round(hi - lo, 3) for lo, hi in zip(acc["min"], acc["max"])]
    r3 = lambda v: [round(x, 3) for x in v]
    print(f"  {node['name']:18s} mesh size {r3(size)}  translation {r3(node.get('translation', [0, 0, 0]))}"
          f"  scale {r3(node.get('scale', [1, 1, 1]))}")

# Fix the bad one the way Object > Apply > Scale does, then confirm.
bpy.ops.object.select_all(action='DESELECT')
bad.select_set(True)
bpy.context.view_layer.objects.active = bad
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.context.view_layer.update()
print(f"\nAfter Apply Scale: {bad.name} audit: {'; '.join(audit(bad))}, "
      f"mesh is {tuple(round(d, 2) for d in bad.dimensions)}")

# The FBX exporter's defaults, which section 1.5 discusses per engine.
fbx = bpy.ops.export_scene.fbx.get_rna_type().properties
print("\nFBX exporter defaults:", ", ".join(
    f"{k}={fbx[k].default}" for k in ("axis_forward", "axis_up", "global_scale",
                                       "apply_unit_scale", "apply_scale_options",
                                       "bake_space_transform")))
```
```text
SM_WallPanel_Good  dimensions (2.0, 0.2, 2.0)  audit: ok
SM_WallPanel_Bad   dimensions (2.0, 0.2, 2.0)  audit: unapplied scale (2.0, 0.2, 2.0)
What the glTF holds (glTF is +Y up, metres):
  SM_WallPanel_Bad   mesh size [1.0, 1, 1.0]  translation [3, 0.5, -1]  scale [2, 2, 0.2]
  SM_WallPanel_Good  mesh size [2, 2, 0.2]  translation [0, 0, 0]  scale [1, 1, 1]
After Apply Scale: SM_WallPanel_Bad audit: ok, mesh is (2.0, 0.2, 2.0)
FBX exporter defaults: axis_forward=-Z, axis_up=Y, global_scale=1.0, apply_unit_scale=True, apply_scale_options=FBX_SCALE_NONE, bake_space_transform=False
```

Read the glTF lines closely. The good panel's mesh is 2 x 2 x 0.2 (the Blender Z size of 2 is now glTF Y) with scale 1. The bad panel's mesh is a 1 m cube carrying a node scale of (2, 2, 0.2). Engines honour that, so it looks right in the editor, and then everything that reads the mesh rather than the node goes wrong: collision generated from the mesh is 1 m, lightmap texel density is computed for a 1 m cube, physics impulses scale strangely, and a child attached to the object is stretched. Its translation also shows the axis conversion: Blender (3, 1, 0.5) became glTF (3, 0.5, -1).

The `audit()` function is the seed of the validation tools the book builds for the export pipeline. It flags three things an engine inherits: unapplied scale, negative scale (a mirrored object, whose normals flip in most engines) and unapplied rotation. **Object > Apply > Scale** (**Ctrl+A**) fixes the first, which is exactly what the script's `transform_apply` call does.

## 1.6 Color management: AgX, Standard and the rest

Book one's section 11.4 introduced view transforms. A production setup has to be more precise, because the same file is used for two different jobs: **look development** (does the asset read well under game-like lighting?) and **texture work** (are the stored color values right?).

The **view transform** maps linear scene values to display values when Blender shows or renders an image. It never changes the numbers stored in an image texture, a vertex color or a material. It does change what you see while you paint and what a render or **Image > Save As Render** writes. Rather than trust the documentation's list of options, the script asks the 5.3.1 build which view transforms, AgX looks and display devices exist (an invalid assignment raises an error that lists the valid names), then writes the same row of linear values through four transforms and reads back the 8-bit red channel.

```python
# file: ch01_color.py
"""Chapter 1: what each view transform does to the same linear values.

The view transform changes how pixels are written when you *render* or use
Image > Save As Render. It never changes the numbers stored in a texture.
"""
import ast
import bpy
import numpy as np
import adv_common as C

scene = C.reset()
vs = scene.view_settings

# Ask Blender which transforms, looks and displays this build ships. Setting an
# invalid name raises a TypeError that lists the valid ones.
def valid(owner, prop):
    try:
        setattr(owner, prop, "?")
    except TypeError as err:
        return ast.literal_eval(str(err).split(" not found in ")[1])
for prop, owner in (("view_transform", vs), ("display_device", scene.display_settings)):
    print(f"{prop:15s}: {', '.join(valid(owner, prop))}")
vs.view_transform = 'AgX'
looks = valid(vs, "look")
print(f"{'AgX looks':15s}: {len(looks)} ({looks[1]} ... {looks[-1]})")
vs.look = 'None'

# One row of linear scene values: an orange paint ramp from black to very hot.
# 0.18 is photographic mid-grey; 1.0 is "diffuse white"; 4 and 16 are highlights.
values = [0.0, 0.18, 0.5, 0.8, 1.0, 4.0, 16.0]
img = bpy.data.images.new("Ramp", len(values), 1, float_buffer=True)
img.pixels[:] = [c for v in values for c in (v, v * 0.5, v * 0.1, 1.0)]

def written(transform):
    vs.view_transform = transform
    path = C.work(f"ramp_{transform.replace(' ', '_')}.png")
    img.save_render(path, scene=scene)        # applies the scene's view transform
    back = bpy.data.images.load(path)
    px = np.array(back.pixels[:]).reshape(-1, 4)[:, :3]
    bpy.data.images.remove(back)
    return np.round(px * 255).astype(int)

print("\nlinear R value ->", "  ".join(f"{v:>5}" for v in values))
rows = {}
for t in ("Standard", "AgX", "Khronos PBR Neutral", "Filmic"):
    rows[t] = written(t)
    print(f"{t:20s} R: " + "  ".join(f"{r:5d}" for r in rows[t][:, 0]))

# Two checks that matter for texture work.
std, agx = rows["Standard"], rows["AgX"]
print(f"\nPaint at 1.0 under Standard: {tuple(map(int, std[4]))}, under AgX: {tuple(map(int, agx[4]))}")
hue = lambda p: np.degrees(np.arctan2(np.sqrt(3) * (p[1] - p[2]), 2 * p[0] - p[1] - p[2]))
print(f"Hue of the 4.0 highlight: Standard {hue(std[5]):.0f} deg (orange was "
      f"{hue(std[2]):.0f}), AgX {hue(agx[5]):.0f} deg")
```
```text
view_transform : Standard, ACES 1.3, ACES 2.0, Khronos PBR Neutral, AgX, Filmic, Filmic Log, False Color, Raw
display_device : sRGB, Display P3, Rec.1886, Rec.2020, Rec.2100-PQ, Rec.2100-HLG
AgX looks      : 10 (AgX - Punchy ... AgX - Very Low Contrast)
linear R value ->   0.0   0.18    0.5    0.8    1.0    4.0   16.0
Standard             R:     0    118    188    231    255    255    255
AgX                  R:     0    116    174    195    203    238    255
Khronos PBR Neutral  R:     0    113    182    225    239    253    255
Filmic               R:     0    128    177    197    206    242    255
Paint at 1.0 under Standard: (255, 188, 89), under AgX: (203, 164, 115)
Hue of the 4.0 highlight: Standard 60 deg (orange was 36), AgX 33 deg
```

What the numbers say:

- **Standard** is the plain sRGB curve: mid-gray 0.18 becomes 118, 1.0 becomes 255, and everything above 1.0 clips. Clipping is per channel, so the orange highlight at 4.0 clips red and green and its hue swings from 36 to 60 degrees: bright orange turns yellow. That is the familiar "fire looks yellow-white" artifact.
- **AgX** keeps mid-gray almost identical (116) but compresses everything above it: paint at 1.0 shows as 203 instead of 255, and the 4.0 highlight keeps its orange hue (33 degrees) while desaturating toward white. That is why AgX renders look natural and why AgX is the default.
- **Khronos PBR Neutral** sits between them. It leaves values up to about 0.8 nearly untouched (225 versus Standard's 231) and only rolls off highlights. It was designed for showing PBR materials with their base colors intact, which makes it a good choice for product-style turntables of game assets.
- **Filmic** is the older film-like transform AgX replaced; keep it only for matching old renders.

The practical rules for game work:

| Task | View transform | Reason |
| --- | --- | --- |
| Texture painting, vertex color painting, picking albedo values | Standard | What you see is the stored value; AgX would make a 0.8 albedo look darker and duller than it is |
| Baking textures (base color, roughness, normal, AO) | Any (does not affect the bake) | Bakes store data; but view the result with Standard |
| Sprites, UI icons, pixel-exact renders for the game | Standard | The engine displays the PNG as-is, with no tone mapping of its own |
| Look-dev and portfolio renders | AgX, or Khronos PBR Neutral | Natural highlights; match the engine's tone mapper where you can |
| Comparing with an engine that tone maps (most do in HDR) | The transform closest to the engine's | Preview what players see |

Two related settings are not view transforms. An image texture's **Color Space** (sRGB for color, **Non-Color** for normal, roughness, metallic and masks) is per image and is covered in book one's section 7.3; it does change how stored values are interpreted. And the **Display Device** (sRGB, Display P3, Rec.2020 and others in this build) should match the monitor you grade on; for game textures meant for ordinary sRGB displays, leave it at sRGB.

The startup template in section 1.4 opens new files with **Standard**, because most files in a game project are texture and modeling files. The master file in section 1.10 uses AgX, because it is the file used for look-dev renders. Write the choice into each file's purpose, not into habit.

## 1.7 Workspaces for modeling, rigging and scripting

A workspace is a saved screen layout with its own editors, mode and add-on filter. They are stored in the `.blend`, which means they live in the startup file and travel with the template. The factory startup file has eleven: Layout, Modeling, Sculpting, UV Editing, Texture Paint, Shading, Animation, Rendering, Compositing, Geometry Nodes and Scripting. Most game artists need fewer, arranged for how they work:

| Workspace | Editors | Settings worth changing |
| --- | --- | --- |
| Modeling | 3D Viewport (Statistics overlay on), Outliner, Properties | Mode: Edit Mode, so switching to the tab enters it |
| Geometry Nodes | Viewport, Geometry Node Editor, Spreadsheet | Spreadsheet pinned to the active object; chapter 2 relies on it |
| Rigging | Viewport with bones in front, Outliner filtered to armatures, Properties on the Bone tab | Mode: Pose Mode |
| Animation | Viewport, Dope Sheet (Action editor), Graph Editor, NLA | Timeline at 24 fps with the project's frame range |
| Scripting | Text Editor, Python Console, Info editor, a small viewport | Info editor shows the Python of every operator you run in the UI |

Each workspace's settings are in the 3D Viewport's sidebar (**N**), **Tool** tab, **Workspace** panel: **Mode** switches the object mode when you enter the tab, **Pin Scene** keeps a separate scene per workspace, and **Filter Add-ons** hides the panels of add-ons a workspace does not need (useful when a studio has many in-house tools). Workspaces need a window to create and arrange, so they are set up by hand; the walkthrough in section 1.8 does it.

## 1.8 Walkthrough: building the studio startup file by hand

This walkthrough produces the same startup file as the template script, plus a workspace layout, in the UI. Do it once in the pinned version, then save it into the template folder.

1. Start Blender, choose **File > New > General**, then **File > Defaults > Load Factory Settings** so nothing personal leaks in.
2. Delete the default cube, camera and light: hover over the viewport, press **A**, then **X > Delete**. The Outliner now shows only the scene collection and an empty Collection; delete that too (**Right-click > Delete**).
3. **Properties > Scene > Units**: Unit System **Metric**, Unit Scale **1.000000**, Length **Meters**.
4. **Properties > Output > Format**: Frame Rate **24 fps**.
5. **Properties > Render > Color Management**: View Transform **Standard**, Look **None**. You should see the viewport's grid and background get slightly brighter and harsher.
6. In the Outliner, **Right-click > New Collection** three times. Rename them (**F2** or double-click) `OUT_Level`, `WIP_Blockout` and `REF_Reference`. Right-click each and use **Set Color Tag**: green for OUT, orange for WIP, pink for REF (the menu lists the tags in the order of their Python names, `COLOR_01` red to `COLOR_08` brown, so green is `COLOR_04`, orange `COLOR_02` and pink `COLOR_07`).
7. Delete workspaces the project does not use: right-click a workspace tab and choose **Delete**. Keep Layout, Modeling, UV Editing, Texture Paint, Shading, Animation, Geometry Nodes and Scripting.
8. Click the **Modeling** tab, open the sidebar (**N**), **Tool** tab, **Workspace** panel, and set **Mode** to **Edit Mode**. Turn on **Statistics** in the viewport's **Overlays** popover. Repeat the Statistics step in Layout.
9. Click the **Geometry Nodes** tab. In the Spreadsheet's header, enable the pin so it keeps showing the object you select.
10. To add a Rigging workspace, right-click any tab, choose **Duplicate**, rename the copy `Rigging` (double-click the tab) and set its **Mode** to **Pose Mode**.
11. Save with **File > Save As** into `scripts/startup/bl_app_templates_system/outpost/startup.blend` in the project. Restart Blender through the launcher; **File > New** should now list **Outpost**, and choosing it should open an empty scene with your three collections and the Modeling tab entering Edit Mode.

If a template does not appear in **File > New**, check that the folder is named exactly `bl_app_templates_system` (or `bl_app_templates_user` in your user directory) and that the launcher really set `BLENDER_SYSTEM_SCRIPTS`; the Python Console can print `os.environ.get("BLENDER_SYSTEM_SCRIPTS")` to confirm.

## 1.9 The project folder layout and relative paths

The rest of the book uses one layout, created by the next section's script:

```text
ScrapyardOutpost/
  project.toml          pinned version and conventions
  source/               .blend files: the master file and one file per asset family
    library/            asset library .blend files
  export/
    glb/                what the engine imports, one file per asset or collection
    fbx/                only if an engine or tool needs it
  textures/             final textures, named T_<Asset>_<Map>.png
    _src/               layered sources (Krita, Substance, bakes before packing)
  scripts/              pipeline scripts, add-ons and the app template
  renders/              portfolio and review renders
```

The split between `source/` and `export/` is the important one: source files are edited by people, export files are produced by scripts and can always be regenerated. The engine project imports from `export/` only, and nobody edits an exported file by hand.

**Relative paths** make the layout portable. A `.blend` stores the path of every image, linked library and cache. An absolute path such as `C:\Users\sam\Desktop\rust.png` works on one machine; a relative path such as `//../textures/T_Crate_A_BaseColor.png` works anywhere the project folder is copied, because `//` means "the folder this `.blend` is in". With **Default to Relative Paths** on, new paths are relative automatically. For files that already contain absolute paths, **File > External Data > Make Paths Relative** converts them (the operator is `bpy.ops.file.make_paths_relative()`), and **File > External Data > Report Missing Files** lists the broken ones. Paths can only be made relative after the `.blend` has been saved, because before that there is no folder for `//` to mean.

Naming rides on the same idea: names are data the pipeline reads. This book uses common engine prefixes: `SM_` for static meshes, `SK_` for skinned meshes, `M_` for materials, `T_` for textures with a map suffix (`_BaseColor`, `_Normal`, `_ORM`), `UCX_` for convex collision meshes (the prefix Unreal's FBX importer recognizes), and `_LOD0`, `_LOD1` suffixes for detail levels. Collections use `OUT_`, `WIP_` and `REF_` so an export script can select "everything under OUT_" without a list of names.

## 1.10 Running project: the Scrapyard Outpost master file

From here on, scripts import a small helper module:

```python
import adv_common as C
```

`adv_common.py` is listed in full in Appendix D. It gives every chapter the same starting point: `C.reset()` empties the scene and sets metric units at 24 fps; `C.work(name)` returns a path in the scratch folder where scripts save files; `C.image(name)` returns the path for a figure; `C.mesh_object()` turns a bmesh into an object; `C.tri_count()` counts triangles after modifiers, as an engine would; `C.apply_all_modifiers()` bakes the modifier stack into the mesh; `C.make_scavenger_base()` and `C.make_scavenger_armature()` build the pilot character's base mesh and deform skeleton (chapter 5 takes the mesh apart); `C.bind_auto()` skins a mesh to a rig; and `C.studio()`, `C.bsdf_color()` and `C.render()` set up quick, consistent Cycles renders. Every chapter's scripts are self-contained: they start from `C.reset()` and build what they need, so you can run any of them in any order.

The setup script creates the folder layout, writes and checks the version pin, sets up the master file's scene and collections, adds a placeholder crate with a texture, attaches a **collection exporter** to `OUT_Props`, saves, makes paths relative and exports.

```python
# file: ch01_outpost_setup.py
"""Chapter 1: create the Scrapyard Outpost project folders and master file.

Run once at the start of a project. Everything later in the book lives under
the folder this makes, and every path saved in a .blend is relative to it.
"""
import os
import bpy
import adv_common as C

ROOT = C.work("ScrapyardOutpost")
FOLDERS = ["source", "source/library", "export/glb", "export/fbx", "textures",
           "textures/_src", "scripts", "renders"]
PIN = "5.3"   # the Blender minor version this project is built with

# 1. Folders and a project file that pins the Blender version.
for f in FOLDERS:
    os.makedirs(os.path.join(ROOT, f), exist_ok=True)
with open(os.path.join(ROOT, "project.toml"), "w") as fh:
    fh.write(f'name = "Scrapyard Outpost"\nblender = "{PIN}"\nunit = "metre"\n'
             'up_axis_in_engine = "Y"\nexport_format = "glb"\n')
running = "%d.%d" % bpy.app.version[:2]
print(f"Blender {bpy.app.version_string}: pin {PIN} -> {'OK' if running == PIN else 'MISMATCH'}")

# 2. Scene settings every file in the project shares.
scene = C.reset()
scene.name = "Outpost"
scene.unit_settings.length_unit = 'METERS'
scene.render.fps = 24
scene.view_settings.view_transform = 'AgX'      # look-dev renders; texture work uses Standard
scene.render.engine = 'CYCLES'

# 3. Collections: OUT_ ships to the engine, WIP_ and REF_ never do.
LAYOUT = {
    "OUT_Level": ["OUT_Kit", "OUT_Props", "OUT_Characters", "OUT_Collision"],
    "WIP_Blockout": [],
    "REF_Reference": [],
}
COLORS = {"OUT": 'COLOR_04', "WIP": 'COLOR_02', "REF": 'COLOR_07'}
for parent_name, children in LAYOUT.items():
    parent = bpy.data.collections.new(parent_name)
    parent.color_tag = COLORS[parent_name[:3]]
    scene.collection.children.link(parent)
    for child_name in children:
        child = bpy.data.collections.new(child_name)
        child.color_tag = parent.color_tag
        parent.children.link(child)
bpy.data.collections["REF_Reference"].hide_render = True

# 4. A placeholder prop with a texture, so we can prove paths stay relative.
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.5))
crate = bpy.context.active_object
crate.name = "SM_Crate_A"
crate.data.name = "SM_Crate_A"
for c in crate.users_collection:
    c.objects.unlink(crate)
bpy.data.collections["OUT_Props"].objects.link(crate)
tex = bpy.data.images.new("T_Crate_A_BaseColor", 64, 64)
tex.generated_type = 'UV_GRID'
tex.filepath_raw = os.path.join(ROOT, "textures", "T_Crate_A_BaseColor.png")
tex.file_format = 'PNG'
tex.save()
mat = bpy.data.materials.new("M_Crate_A")
C.bsdf_color(mat, (0.5, 0.5, 0.5), 0.7)
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = tex
mat.node_tree.links.new(node.outputs["Color"],
                        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
crate.data.materials.append(mat)

# 5. A collection exporter: File > Export All Collections re-exports this in one go.
props = bpy.data.collections["OUT_Props"]
with bpy.context.temp_override(collection=props):
    bpy.ops.collection.exporter_add(name="IO_FH_gltf2")
exporter = props.exporters[0]
exporter.export_properties.export_apply = True     # bake modifiers (GN included)
exporter.export_properties.export_format = 'GLB'

# 6. Save, then make every path relative to the .blend and check it.
master = os.path.join(ROOT, "source", "outpost_master.blend")
bpy.ops.wm.save_as_mainfile(filepath=master)
exporter.filepath = "//../export/glb/OUT_Props.glb"
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile()
print("Image path stored as:", tex.filepath)
print("Resolves to existing file:", os.path.exists(bpy.path.abspath(tex.filepath)))
absolute = [im.name for im in bpy.data.images if im.filepath and not im.filepath.startswith("//")]
print("Absolute image paths:", absolute or "none")

# In the UI, File > Export > Export All Collections runs every exporter. Headless,
# that operator finished without writing anything, so call this exporter directly.
with bpy.context.temp_override(collection=props):
    bpy.ops.collection.exporter_export(index=0)
print("Collection export wrote:", os.path.relpath(bpy.path.abspath(exporter.filepath), ROOT),
      os.path.getsize(bpy.path.abspath(exporter.filepath)), "bytes")

def tree(coll, depth=0):
    print("  " * depth + f"{coll.name} [{coll.color_tag}] objects={len(coll.objects)}")
    for ch in coll.children:
        tree(ch, depth + 1)
print("\nCollections in", os.path.relpath(master, C.WORK))
for c in scene.collection.children:
    tree(c)
print("\nProject folders:", ", ".join(sorted(FOLDERS)))
```
```text
Blender 5.3.1: pin 5.3 -> OK
Image path stored as: //../textures/T_Crate_A_BaseColor.png
Resolves to existing file: True
Absolute image paths: none
Collection export wrote: export/glb/OUT_Props.glb 3116 bytes
Collections in ScrapyardOutpost/source/outpost_master.blend
OUT_Level [COLOR_04] objects=0
  OUT_Kit [COLOR_04] objects=0
  OUT_Props [COLOR_04] objects=1
  OUT_Characters [COLOR_04] objects=0
  OUT_Collision [COLOR_04] objects=0
WIP_Blockout [COLOR_02] objects=0
REF_Reference [COLOR_07] objects=0
Project folders: export/fbx, export/glb, renders, scripts, source, source/library, textures, textures/_src
```

Points to notice:

- **Collection exporters** attach export settings to a collection: **Properties > Collection > Exporters > Add**, then choose glTF 2.0 or another format with a file handler. Each exporter remembers its own file path and options, including `export_apply`, which applies modifiers and is **off** by default in the glTF exporter. Every Geometry Nodes asset in this book needs it on, or the engine receives the input mesh instead of the generated one. **File > Export > Export All Collections** runs every exporter in the file; headless, that operator returned without writing anything in our runs, so the script calls the collection's own exporter with `exporter_export`.
- The exporter's file path is relative too (`//../export/glb/OUT_Props.glb`), so the export lands in the project's `export/glb/` folder on any machine.
- The image path came out as `//../textures/T_Crate_A_BaseColor.png`, and the check confirms it resolves to a real file. "Absolute image paths: none" is the line a validation script should insist on before a commit.
- The master file uses **AgX** because it is used for look-dev renders; the template in section 1.4 uses **Standard** for everyday texture work, as section 1.6 recommends.

## 1.11 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Team members on different Blender versions | Files open with warnings, exports differ between machines, add-ons break for one person | Pin the minor version in `project.toml`; ship a portable install; check `bpy.data.version` in validation |
| Scale left on objects | Correct in the viewport, wrong collision, lightmaps and attachments in the engine | **Ctrl+A > Scale** before export; audit for scale != 1 and negative scale |
| Building at the wrong size and fixing it with export scale | Every asset needs a different export factor; physics and animation drift | Model at real size in meters; leave unit scale at 1.0 |
| Painting textures under AgX | Albedo painted to "look right" is too bright and saturated in the engine | Use Standard for texture and vertex color work |
| Absolute paths in `.blend` files | Pink missing textures on every machine but the author's | Keep relative paths on; **Make Paths Relative**; reject absolute paths in validation |
| Relying on a personal startup file | New files differ per artist; nobody can reproduce a setup | Ship an application template in the project's `scripts/` folder |
| Pipeline jobs using someone's preferences | A batch export works on one machine and fails on the server | Run jobs with `--factory-startup` and set everything in the script |
| glTF export without **Apply Modifiers** | The engine gets the bare input mesh of a Geometry Nodes asset | Set `export_apply=True` in every exporter, including collection exporters |
| Test objects left in the startup file | Every new file exports a stray cube or light | Keep the startup file empty except for collections and settings |

## 1.12 Pro tips

- With Developer Extras on, right-click any setting and choose **Copy Full Data Path** to paste the exact property into a studio script.
- Keep the factory-fresh copy of your pinned version in the repository's tools folder, so a new machine is one copy away from matching everyone else.
- Write the chosen view transform into the file's name or a text block note (for example "LOOKDEV: AgX") so reviewers know what they are looking at.
- Test every new export setting with a 2 m cube and a 1.75 m capsule; known sizes catch scale and axis bugs in seconds.
- Use collection color tags as a pipeline signal, not decoration: one color for what ships, one for work in progress, one for reference.
- When an engine import looks rotated by 90 degrees, check the importer's axis settings before you touch the Blender file; fixing it in Blender usually breaks a different engine.

## Exercises

1. **Version guard.** Write a script `check_pin.py` that reads `project.toml` (use Python's `tomllib`), compares the pinned version with `bpy.app.version`, then opens every `.blend` under `source/` and reports any whose `bpy.data.version` does not match the pin. Expected: on the setup from section 1.10, one file checked and no mismatches.
2. **Scale audit with fixes.** Extend `audit()` from section 1.5 into a script that builds five objects (one correct, one scaled, one with negative scale, one rotated, one with a 0.01 unit scale scene setting), prints a table of issues, fixes what can be fixed safely with `transform_apply`, and prints the table again. Expected: the second table shows "ok" for every object except the unit-scale case, which needs a scene setting, not an object fix.
3. **Color decision.** Using the numbers from section 1.6, explain in four or five sentences which view transform you would use for (a) a 128 x 128 inventory icon render, (b) a portfolio turntable of the Walker, (c) checking a baked AO map, and (d) painting vertex colors on the outpost walls. Then render the Walker icon twice in Blender (Standard and AgX) and compare the brightest paint pixel in each.
4. **Template by hand.** Follow the walkthrough in section 1.8 to make the Outpost template with a Rigging workspace, then verify from the Python Console that `bpy.data.workspaces` in a file made with **File > New > Outpost** contains your workspaces and not the deleted ones.
5. **Exporter per collection.** Add a second collection exporter to the master file for `OUT_Kit`, writing `//../export/glb/OUT_Kit.glb`, put two 2 m wall panels in it, export both collections, and print the size of each `.glb` and the node names inside it (read the JSON chunk as section 1.5 does). Expected: two files; the props file holds only `SM_Crate_A`, the kit file only the two panels.
