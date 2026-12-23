# Chapter 19: Studio pipelines: asset libraries, linking, USD and version control


One artist can keep a whole game in their head. Five cannot. The moment a second person edits the Scavenger while a third builds a level with it, three questions decide whether the team ships or drowns: where does each asset live, how does a level use an asset without copying it, and how does everyone get the latest version without overwriting each other. This chapter answers them with the tools Blender 5.3 has for the job: asset libraries and catalogs, linking and library overrides, relative paths and external data tools, USD and Alembic for exchange with other software, and Git with Git LFS for history.

Book one, chapter 14, appended the Walker into a squad file with `bpy.data.libraries.load()` and ended with an exercise about linking. Here the Scrapyard Outpost gets a real asset library on disk, a level that links the Scavenger and overrides it, a test of what survives when the character artist changes the library underneath, a USD and an Alembic round trip with measured results, and a version-controlled repository. Every number in the chapter comes from scripts that were run.

## 19.1 Where things go wrong in a team

Most pipeline pain comes from a handful of causes, and each has a tool:

| Problem | What it looks like | Tool in this chapter |
| --- | --- | --- |
| Copies drift apart | Five versions of the same crate, each slightly different | Asset libraries and linking (19.2 to 19.5) |
| A level needs a small change to a shared asset | Someone edits the library for one level and breaks the others | Library overrides (19.6, 19.7) |
| Files only work on one machine | Pink textures, missing libraries after a move | Relative paths and external data tools (19.8) |
| Files grow without anyone noticing | A 40 MB level that holds 2 MB of level | Compression, orphans, fake users (19.9) |
| Other software needs the data | A lighting tool, a DCC, an engine without `.blend` support | USD (19.10), Alembic (19.11) |
| Two people edit the same binary file | One person's day of work is lost in a merge | Git LFS with file locking (19.12) |

The rule behind all of them: **one source of truth per asset, referenced everywhere else.** A level should never contain a copy of the Scavenger; it should contain a reference to the one in the library, plus a small, explicit list of what this level changes.

## 19.2 Asset libraries on disk

An asset library is a folder of `.blend` files registered in the preferences (**Edit > Preferences > Asset Libraries**). Blender scans every `.blend` file in it, at any depth, and lists the data-blocks marked as assets in the Asset Browser. Blender keeps an index of each library in its local cache directory, so the first scan of a large library is slow and later ones are fast. The manual also describes online libraries, identified by a URL and downloaded on demand; they cannot be linked, only appended or packed, so a studio's working library is a local or network folder.

The folder layout is yours. Blender does not care where a file sits, because **catalogs**, not folders, organize what artists see. A layout that scales:

```text
OutpostLibrary/
├── blender_assets.cats.txt     catalog definitions, one file per library
├── kit/
│   ├── kit_walls.blend         one file per kit family
│   └── kit_floors.blend
├── props/
│   └── props_scrap.blend
├── characters/
│   └── scavenger.blend         one file per character
└── materials/
    └── materials_outpost.blend
```

Two habits keep a library healthy. **One owner per file**: a file is edited by one person at a time (section 19.12 enforces it with locks), so put things that different people work on in different files. **Small files**: a level links only what it uses, but Blender still has to open each library file to read from it, so a 300 MB "everything" file makes every level slow to open.

Libraries can be registered from Python, which is how a studio rolls out the same setup to every machine. The first line ran in a probe for this chapter; the snippet as a whole was not run, because the `bpy` module has no user preferences to save:

```python
bpy.ops.preferences.asset_library_add(directory="/studio/OutpostLibrary")
lib = bpy.context.preferences.filepaths.asset_libraries[-1]
lib.name, lib.import_method = "Outpost", 'LINK'
bpy.ops.wm.save_userpref()
```

The probe for this chapter confirmed `asset_library_add` and the `UserAssetLibrary` properties `name`, `enabled`, `import_method` and `use_relative_path`. The `import_method` enum is the per-library default for what a drag from the Asset Browser does:

| Import method | What it does (Blender's own description, shortened) | Use it for |
| --- | --- | --- |
| `LINK` | Linked data-block | Kit pieces, characters, anything shared by many levels |
| `APPEND` | A copy with no link to the original | One-off starting points you will change |
| `APPEND_REUSE` | A copy, but nested heavy data (meshes, textures) is shared between repeated imports | Props placed many times that you may tweak |
| `PACK` | Linked, and packed into the current file so it stays unchanged if the library changes or disappears | Freezing an asset for a shipped milestone or an outsourcing package |

## 19.3 Catalogs and blender_assets.cats.txt

A catalog is a path such as `Outpost/Kit/Walls`. Each asset is assigned to exactly one catalog, and selecting a catalog shows its assets and those of its children. Catalogs are stored in one text file, `blender_assets.cats.txt`, at the root of the library. The format, checked against the copy that ships inside Blender 5.3 (`datafiles/assets/blender_assets.cats.txt`) and the manual:

```text
# This is an Asset Catalog Definition file for Blender.
#
# Empty lines and lines starting with `#` will be ignored.
# The first non-ignored line should be the version indicator.
# Other lines are of the format "UUID:catalog/path/for/assets:simple catalog name"

VERSION 1

0d5f2c1e-...:Outpost/Kit/Walls:Outpost-Kit-Walls
```

Three fields, colon separated: a UUID, the path, and a "simple name". The important design point is that **the UUID is the catalog's identity**. An asset stores only the UUID (and the simple name, as a human-readable fallback). Renaming or moving a catalog changes one line in the text file and every asset follows; no `.blend` file is touched. The flip side: if a script regenerates the file with new random UUIDs, every asset in the library loses its catalog at once.

The manual's rules for valid paths: `/` is the only separator, no empty components (`a//b`), no `:` or `\`, UTF-8. When Blender saves catalogs it also writes a backup, `blender_assets.cats.txt~`.

The chapter's library script writes the catalog file itself, with UUIDs from `uuid.uuid5()`. A version 5 UUID is a hash of a namespace and a name, so the same catalog path gives the same UUID on every run and every machine, which makes the file safe to regenerate from a list in version control.

```python
# file: ch19_library.py
"""Chapter 19: build the Outpost asset library on disk.

Two asset files and a catalog file:
    OutpostLibrary/blender_assets.cats.txt
    OutpostLibrary/kit/kit_walls.blend          SM_Wall_2m (object asset)
    OutpostLibrary/characters/scavenger.blend   CH_Scavenger (collection asset: mesh, rig, action)
Previews are rendered with Cycles and written into each asset's preview, because
asset_generate_preview() needs a GPU context that a headless build does not have.
"""
import math
import os
import shutil
import uuid
import bpy
import bmesh
import numpy as np
import adv_common as C

LIB = C.work("OutpostLibrary")
# uuid5 gives the same UUID for the same path on every run. Catalog identity is the
# UUID, so regenerating random ones would orphan every asset already assigned.
NS = uuid.UUID("6f1b8f8e-0c55-4f6e-9a4e-5d2b1c0a7e11")
CATALOGS = ["Outpost", "Outpost/Kit", "Outpost/Kit/Walls", "Outpost/Props",
            "Outpost/Characters"]
CAT_ID = {p: str(uuid.uuid5(NS, p)) for p in CATALOGS}


def write_catalogs(path):
    lines = ["# This is an Asset Catalog Definition file for Blender.", "#",
             "# Empty lines and lines starting with `#` will be ignored.",
             "# The first non-ignored line should be the version indicator.",
             '# Other lines are of the format "UUID:catalog/path/for/assets:simple catalog name"',
             "", "VERSION 1", ""]
    lines += [f"{CAT_ID[p]}:{p}:{p.replace('/', '-')}" for p in CATALOGS]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def read_catalogs(path):
    cats = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith(("#", "VERSION")):
            cid, cpath, simple = line.split(":", 2)
            cats[cid] = cpath
    return cats


def set_metadata(idb, catalog, description, tags):
    idb.asset_mark()
    a = idb.asset_data
    a.catalog_id = CAT_ID[catalog]
    a.description = description
    a.author = "Scrapyard Outpost art team"
    a.license = "CC-BY-4.0"
    a.copyright = "(c) 2026 Scrapyard Outpost"
    for t in tags:
        a.tags.new(t)


def preview_from_render(idb, target, distance, height, name):
    """Render a 256 px thumbnail with Cycles and store it as the asset preview."""
    before = set(bpy.data.objects)
    cam = C.studio(target=target, distance=distance, height=height, lens=60)
    png = C.render(C.work(f"ch19_prev_{name}.png"), res=(256, 256), samples=16)
    img = bpy.data.images.load(png)
    pv = idb.preview_ensure()
    pv.image_size = img.size
    pv.image_pixels_float = list(img.pixels)          # RGBA floats, bottom row first
    bpy.data.images.remove(img)
    for ob in set(bpy.data.objects) - before:         # remove camera, lights, floor
        bpy.data.objects.remove(ob)
    bpy.data.worlds.remove(bpy.context.scene.world)   # the asset file ships no world
    bpy.data.orphans_purge(do_recursive=True)
    return png


def save_clean(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


shutil.rmtree(LIB, ignore_errors=True)
os.makedirs(LIB)
write_catalogs(os.path.join(LIB, "blender_assets.cats.txt"))

# --- Asset 1: a kit wall, one object asset in its own file.
C.reset()
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(2.0, 0.2, 3.0), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, 1.5), verts=bm.verts)      # origin at the base
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.02, segments=2, affect='EDGES')
wall = C.mesh_object("SM_Wall_2m", bm)
wall.data.materials.append(C.bsdf_color(bpy.data.materials.new("M_Trim"),
                                        (0.45, 0.33, 0.22), 0.55, 0.6))
set_metadata(wall, "Outpost/Kit/Walls", "Straight wall, 2 m x 3 m, origin at base center",
             ["kit", "wall", "2m-grid"])
preview_from_render(wall, (0, 0, 1.5), 6.5, 1.0, "wall")
save_clean(os.path.join(LIB, "kit", "kit_walls.blend"))

# --- Asset 2: the Scavenger as a collection asset: mesh, rig and an idle action.
C.reset()
coll = bpy.data.collections.new("CH_Scavenger")
bpy.context.scene.collection.children.link(coll)
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
for ob in (body, rig):
    bpy.context.scene.collection.objects.unlink(ob)
    coll.objects.link(ob)
body.data.materials.append(C.bsdf_color(bpy.data.materials.new("M_Scavenger_Suit"),
                                        (0.20, 0.35, 0.30), 0.6))
act = bpy.data.actions.new("Scavenger_Idle")
rig.animation_data_create().action = act
chest = rig.pose.bones["chest"]
chest.rotation_mode = 'XYZ'
for f, ang in ((1, 0.0), (24, 4.0), (48, 0.0)):                # a slow breath
    chest.rotation_euler.x = math.radians(ang)
    chest.keyframe_insert("rotation_euler", index=0, frame=f)
chest.rotation_euler.x = 0.0
set_metadata(coll, "Outpost/Characters", "Scavenger pilot, 1.75 m, 17-bone deform rig",
             ["character", "pilot", "rigged"])
bpy.context.scene.frame_set(1)
preview_from_render(coll, (0, 0, 0.95), 4.2, 0.5, "scavenger")
save_clean(os.path.join(LIB, "characters", "scavenger.blend"))

# --- Read everything back as a pipeline tool would.
cats = read_catalogs(os.path.join(LIB, "blender_assets.cats.txt"))
print(f"Catalog file: {len(cats)} catalogs:", ", ".join(sorted(cats.values())))
for root, _, files in os.walk(LIB):
    for fn in sorted(files):
        if not fn.endswith(".blend"):
            continue
        path = os.path.join(root, fn)
        with bpy.data.libraries.load(path, assets_only=True) as (src, _):
            listed = {k: list(getattr(src, k)) for k in ("objects", "collections")
                      if getattr(src, k)}
        bpy.ops.wm.open_mainfile(filepath=path)
        for idb in list(bpy.data.objects) + list(bpy.data.collections):
            if idb.asset_data:
                a = idb.asset_data
                print(f"{os.path.relpath(path, LIB)}: {idb.name} -> {cats[a.catalog_id]} "
                      f"| tags {[t.name for t in a.tags]} | preview "
                      f"{tuple(idb.preview.image_size)} | {os.path.getsize(path) // 1024} KB")
        print("   assets_only listing:", listed, "| other data:",
              {k: len(getattr(bpy.data, k)) for k in ("meshes", "materials", "armatures",
                                                       "actions", "worlds", "lights")})

# A figure: the two previews side by side, as the Asset Browser would show them.
tiles = []
for n in ("wall", "scavenger"):
    im = bpy.data.images.load(C.work(f"ch19_prev_{n}.png"))
    tiles.append(np.array(im.pixels[:]).reshape(256, 256, 4))
gap = np.full((256, 16, 4), (0.12, 0.12, 0.13, 1.0))
sheet = np.concatenate([tiles[0], gap, tiles[1]], axis=1)
fig = bpy.data.images.new("fig", sheet.shape[1], sheet.shape[0])
fig.pixels = sheet.ravel()
fig.filepath_raw, fig.file_format = C.image("fig_ch19_library.png"), 'PNG'
fig.save()
print("Figure:", os.path.basename(fig.filepath_raw), fig.size[:])
```
```text
Catalog file: 5 catalogs: Outpost, Outpost/Characters, Outpost/Kit, Outpost/Kit/Walls, Outpost/Props
kit/kit_walls.blend: SM_Wall_2m -> Outpost/Kit/Walls | tags ['kit', 'wall', '2m-grid'] | preview (256, 256) | 152 KB
   assets_only listing: {'objects': ['SM_Wall_2m']} | other data: {'meshes': 1, 'materials': 1, 'armatures': 0, 'actions': 0, 'worlds': 0, 'lights': 0}
characters/scavenger.blend: CH_Scavenger -> Outpost/Characters | tags ['character', 'pilot', 'rigged'] | preview (256, 256) | 184 KB
   assets_only listing: {'collections': ['CH_Scavenger']} | other data: {'meshes': 1, 'materials': 1, 'armatures': 1, 'actions': 1, 'worlds': 0, 'lights': 0}
Figure: fig_ch19_library.png (528, 256)
```

<figure markdown="span">
  ![The two asset previews written by the library script: the 2 m kit wall and the Scavenger, each rendered with Cycles at 256 by 256 pixels and stored inside its asset.](images/blender-advanced/fig_ch19_library.png){ loading=lazy }
  <figcaption>The two asset previews written by the library script: the 2 m kit wall and the Scavenger, each rendered with Cycles at 256 by 256 pixels and stored inside its asset.</figcaption>
</figure>

## 19.4 Marking assets, metadata and previews by script

`ID.asset_mark()` turns any data-block into an asset; `ID.asset_clear()` reverses it. The metadata lives on `ID.asset_data`, and the probe of bpy 5.3.1 lists its fields: `catalog_id`, `catalog_simple_name` (read-only), `description`, `author`, `copyright`, `license`, `tags`, plus `preferred_import_method` and `use_preferred_import_method`, which let one asset override the library's import method (a material that should always be appended, for example).

Points from writing the script:

1. **What to mark.** The wall is an object asset. The Scavenger is a **collection asset**: a character is several objects (mesh, rig, later props and sockets), and a collection keeps them together. The manual's override documentation recommends exactly this: every collection the character needs as a child of one root collection.
2. **`catalog_simple_name` stays empty** when you set `catalog_id` from Python, because it is read-only and filled in by the interface. It is only a recovery aid, so nothing breaks, but do not rely on it in scripts.
3. **Previews headless.** `ID.asset_generate_preview()` crashed the `bpy` module on this machine: it needs a GPU context (*Unable to initialize a Vulkan 1.1 instance*, then *Couldn't open libEGL.so.1*). The script instead renders a 256 by 256 thumbnail with Cycles and writes it into `ID.preview_ensure()`, whose `image_size` and `image_pixels_float` are writable. The preview survived saving and reloading, as the output shows. On an artist's machine with a GPU, **Object > Asset > Mark as Asset** generates a preview automatically.
4. **Ship nothing extra.** The preview render adds a camera, three lights, a floor and a world. The script removes them and purges orphans before saving, and the output proves the asset files contain only what they should.
5. **List assets without opening the file.** `bpy.data.libraries.load(path, assets_only=True)` lists only data-blocks marked as assets. A library report or a validation job (chapter 18) can scan hundreds of files this way in seconds.

## 19.5 Linking, appending and packing

Book one, chapter 14 introduced `libraries.load()`. The choice between the three ways to use an asset is a production decision, so it is worth being precise:

| | Link | Append | Pack (linked and packed) |
| --- | --- | --- | --- |
| Data in the level file | A reference (library path and name) | A full copy | A full copy, still marked as coming from the library |
| Library changes arrive | On every open | Never | Never, until you unpack |
| Editable in the level | Only through overrides | Fully | Only through overrides |
| Level file size | Smallest | Grows with each asset | Grows with each asset |
| Library missing | Pink placeholders, "missing" data | No effect | No effect |
| Typical use | Kit, characters, shared materials | Starting points, one-offs | Milestone snapshots, outsourcing |

In Python the switches are `link=True`, `link=False`, and `link=True, pack=True` on `bpy.data.libraries.load()`. The 5.3 docstring adds `relative=True` to store the library path relative to the current file, `assets_only`, and `create_liboverrides`. Use `relative=True` always, and save the level once before linking, because a path can only be relative to a file that has a location.

## 19.6 Library overrides for characters

A linked character cannot be posed or moved: linked data is read-only. A **library override** is a local data-block that points at its linked reference and stores only the properties you changed. Everything else keeps coming from the library. The legacy proxy system was removed in Blender 3.2; overrides are the only way now.

```python
# file: ch19_link.py
"""Chapter 19: link the Scavenger into a new level file and override it.

Needs ch19_library.py first. Saves work/ch19_level.blend next to the library so the
library path can be stored relative (//OutpostLibrary/...).
"""
import math
from collections import Counter
import bpy
from mathutils import Quaternion
import adv_common as C

LIB_FILE = C.work("OutpostLibrary/characters/scavenger.blend")
LEVEL = C.work("ch19_level.blend")

C.reset()
# Save first: a relative library path needs a saved file to be relative to.
bpy.ops.wm.save_as_mainfile(filepath=LEVEL)

with bpy.data.libraries.load(LIB_FILE, link=True, relative=True) as (src, dst):
    dst.collections = ["CH_Scavenger"]
linked = dst.collections[0]
lib = linked.library
print(f"Library: {lib.filepath} | linked collection: {linked.name} "
      f"(editable: {linked.is_editable})")

# Make the override hierarchy. The linked collection must be used in the scene first:
# called on an unused linked collection, override_hierarchy_create() returns None.
scene, vl = bpy.context.scene, bpy.context.view_layer
scene.collection.children.link(linked)
over = linked.override_hierarchy_create(scene, vl, do_fully_editable=False)
scene.collection.children.unlink(linked)                 # keep only the override
rig = next(o for o in over.all_objects if o.type == 'ARMATURE')
body = next(o for o in over.all_objects if o.type == 'MESH')

# By default most overrides are "system" overrides: present, but not user-editable.
# Data that needs no override (the mesh, the armature data) stays plain linked data.
for idb in (over, rig, body, body.data, rig.data, body.data.materials[0]):
    ol = idb.override_library
    state = (f"override, system={ol.is_system_override}" if ol else
             f"linked from {idb.library.name}" if idb.library else "local")
    print(f"  {type(idb).__name__:10s} {idb.name:18s} {state}")
rig.override_library.is_system_override = False         # make the rig user-editable

# Level-specific edits: place the character and pose one bone.
rig.location = (3.0, -1.5, 0.0)
rig.rotation_euler.z = math.radians(30)
# Keep the library's rotation mode (quaternion). Overriding rotation_mode as well loses
# the pose on reload: the mode is re-applied after the rotation and converts it to zero.
hand = rig.pose.bones["forearm.L"]
hand.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-45))
rig.override_library.operations_update()                # record what differs
paths = sorted(p.rna_path for p in rig.override_library.properties)
print("Overridden properties on the rig:", paths)

kinds = Counter(type(i).__name__ for coll in ("objects", "meshes", "armatures",
                "materials", "actions", "collections") for i in getattr(bpy.data, coll)
                if i.library or i.override_library)
print("Linked or overridden data in the level:",
      {k: v for k, v in sorted(kinds.items())})
print("Linked IDs:", sorted(f"{type(i).__name__}:{i.name}" for c in
      ("objects", "meshes", "armatures", "materials", "actions", "collections")
      for i in getattr(bpy.data, c) if i.library))
bpy.ops.wm.save_mainfile()
print(f"Saved work/ch19_level.blend; libraries: {[l.filepath for l in bpy.data.libraries]}")
bpy.ops.wm.open_mainfile(filepath=LEVEL)               # prove the edits survive a reload
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o.override_library)
q = rig.pose.bones["forearm.L"].rotation_quaternion
print(f"Reloaded: rig at {tuple(round(v, 2) for v in rig.location)}, forearm.L bent "
      f"{math.degrees(q.angle):.0f} deg")
```
```text
Library: //OutpostLibrary/characters/scavenger.blend | linked collection: CH_Scavenger (editable: False)
  Collection CH_Scavenger       override, system=True
  Object     Scavenger_Rig      override, system=True
  Object     Scavenger          override, system=True
  Mesh       Scavenger          linked from scavenger.blend
  Armature   Scavenger_Rig      linked from scavenger.blend
  Material   M_Scavenger_Suit   linked from scavenger.blend
Overridden properties on the rig: ['location', 'pose.bones["forearm.L"].rotation_quaternion', 'rotation_euler']
Linked or overridden data in the level: {'Action': 1, 'Armature': 1, 'Collection': 2, 'Material': 1, 'Mesh': 1, 'Object': 4}
Linked IDs: ['Action:Scavenger_Idle', 'Armature:Scavenger_Rig', 'Collection:CH_Scavenger', 'Material:M_Scavenger_Suit', 'Mesh:Scavenger', 'Object:Scavenger', 'Object:Scavenger_Rig']
Saved work/ch19_level.blend; libraries: ['//OutpostLibrary/characters/scavenger.blend']
Reloaded: rig at (3.0, -1.5, 0.0), forearm.L bent 45 deg
```

What the output shows:

1. **The library path is relative**: `//OutpostLibrary/characters/scavenger.blend`. Copy the level and the library folder together to another machine and it still works.
2. **`override_hierarchy_create()` returned `None`** on the first try, when the linked collection was not used by the scene. Linking the collection into the scene first, then creating the override, then unlinking the original, works. In the interface the same thing happens when you link a collection (Blender creates an instance empty) and then use **Object > Library Override > Make**.
3. **Only what needs overriding is overridden.** The collection and both objects became overrides; the mesh, the armature data and the material stayed plain linked data. That is the efficient outcome: a level that places 20 Scavengers stores 20 small object overrides and one linked mesh.
4. **System overrides.** All three overrides were created as *system overrides*: present for structural reasons but not editable, which protects data you did not mean to change. The script makes the rig editable with `is_system_override = False`, which is what **Make Editable** does in the interface.
5. **Only the differences are stored.** After `operations_update()`, the rig's override properties are exactly the three things the level changed: location, rotation and the forearm's rotation. Reloading the saved level confirms all three came back.

One trap cost a debugging session while writing this script. The first version set the forearm's `rotation_mode` to `'XYZ'` and posed it with Euler angles. The override recorded both properties, the value was correct before saving, and after reloading the forearm was straight again. Quaternion rotation, the library's own mode, survived. The likely cause is the order in which overrides are re-applied: setting `rotation_mode` converts the bone's current rotation into the new mode, which wipes the Euler value applied just before it. Whatever the mechanism, the rule is simple: **never change a bone's rotation mode in an override**; pose in the mode the rig was published with.

## 19.7 What survives a library update

The real test of a linking pipeline is the day the character artist changes the library while forty levels use it. The update script copies the library and level, changes the library the way an artist would, and reopens the level:

```python
# file: ch19_update.py
"""Chapter 19: what survives when the library changes under a level's overrides.

Needs ch19_library.py and ch19_link.py. Works on a copy (work/ch19_update/) so the
original library and level stay as they were.
"""
import math
import os
import shutil
import bpy
import bmesh
import adv_common as C

ROOT = C.work("ch19_update")
shutil.rmtree(ROOT, ignore_errors=True)
shutil.copytree(C.work("OutpostLibrary"), os.path.join(ROOT, "OutpostLibrary"))
shutil.copy(C.work("ch19_level.blend"), os.path.join(ROOT, "level.blend"))
LIB = os.path.join(ROOT, "OutpostLibrary/characters/scavenger.blend")


def head_top_z(me):
    return round(max(v.co.z for v in me.vertices), 3)


# 1. The character artist updates the library file.
bpy.ops.wm.open_mainfile(filepath=LIB)
rig, body = bpy.data.objects["Scavenger_Rig"], bpy.data.objects["Scavenger"]
print("Library before:", "head top z", head_top_z(body.data), "| bones", len(rig.data.bones))
for v in body.data.vertices:                         # a taller head: +3 cm above the neck
    if v.co.z > 1.5:
        v.co.z += 0.03
mat = body.data.materials[0]
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.6, 0.3, 0.1, 1)
rig.location = (0.0, 0.0, 0.05)                      # also overridden in the level
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
eb["forearm.L"].name = "lower_arm.L"                 # renamed: the level posed this bone
w = eb.new("weapon.R")                               # added: a new socket bone
w.head, w.tail, w.parent = (-0.80, 0, 1.37), (-0.80, -0.15, 1.37), eb["hand.R"]
bpy.ops.object.mode_set(mode='OBJECT')
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=0.3)
bmesh.ops.translate(bm, vec=(0, 0, 1.68), verts=bm.verts)
helmet = C.mesh_object("Scavenger_Helmet", bm, bpy.data.collections["CH_Scavenger"])
helmet.parent, helmet.parent_type, helmet.parent_bone = rig, 'BONE', "head"
helmet.location = (0, -0.07, 0)                      # relative to the head bone's tail
bpy.ops.wm.save_mainfile()
print("Library after: ", "head top z", head_top_z(body.data), "| bones", len(rig.data.bones),
      "| objects", sorted(o.name for o in bpy.data.collections["CH_Scavenger"].objects))

# 2. The level designer opens the level. Overrides are resynced on load when needed.
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "level.blend"))
over = next(c for c in bpy.data.collections if c.override_library)
rig = next(o for o in over.all_objects if o.type == 'ARMATURE' and o.override_library)
body = next(o for o in over.all_objects if o.name.startswith("Scavenger") and
            o.type == 'MESH' and not o.name.startswith("Scavenger_Helmet"))
rows = [
    ("Mesh edit (taller head)", f"head top z {head_top_z(body.data)}"),
    ("Material color", "base color " + str(tuple(round(c, 2) for c in body.data.materials[0]
        .node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]))),
    ("Rig location (overridden)", f"location {tuple(round(v, 2) for v in rig.location)}"),
    ("Rig rotation (overridden)", f"rot z {math.degrees(rig.rotation_euler.z):.0f} deg"),
    ("New bone weapon.R", f"present: {'weapon.R' in rig.pose.bones}"),
    ("Renamed bone lower_arm.L", "bend "
        f"{math.degrees(rig.pose.bones['lower_arm.L'].rotation_quaternion.angle):.0f} deg"),
    ("New object in collection", "helmet in level: "
        f"{any(o.name.startswith('Scavenger_Helmet') for o in over.all_objects)}"),
]
for what, result in rows:
    print(f"  {what:28s} {result}")
stale = [p.rna_path for p in rig.override_library.properties if "forearm" in p.rna_path]
print("Override paths still naming forearm.L:", stale)
print("Library needs resync flag:", [l.needs_liboverride_resync for l in bpy.data.libraries])
```
```text
Library before: head top z 1.749 | bones 17
Library after:  head top z 1.779 | bones 18 | objects ['Scavenger', 'Scavenger_Helmet', 'Scavenger_Rig']
  Mesh edit (taller head)      head top z 1.779
  Material color               base color (0.6, 0.3, 0.1)
  Rig location (overridden)    location (3.0, -1.5, 0.0)
  Rig rotation (overridden)    rot z 30 deg
  New bone weapon.R            present: True
  Renamed bone lower_arm.L     bend 0 deg
  New object in collection     helmet in level: True
Override paths still naming forearm.L: []
Library needs resync flag: [False]
```

| Change in the library | Result in the level | Why |
| --- | --- | --- |
| Mesh edited (head 3 cm taller) | Arrives | The mesh is linked, not overridden |
| Material color changed | Arrives | The material is linked |
| Rig location changed | **Level's value kept** (3, -1.5, 0) | The level overrides that property |
| New bone `weapon.R` | Arrives | The armature data is linked |
| New object (helmet) in the collection | Arrives as a new override | Blender resyncs the hierarchy on load |
| Bone `forearm.L` renamed `lower_arm.L` | **Level's pose lost, silently** | The override stored a path with the old name |

The last row is the one that hurts. The override property `pose.bones["forearm.L"].rotation_euler` no longer matched anything, and Blender dropped it without a warning in the console. On a real project that is an animator's pose in a cutscene quietly reset. The manual warns that a resync can delete edited overrides when the library changed them.

Rules that follow, for any team that links characters:

1. **Bone names are an API.** Once a rig is published to the library, never rename or delete a bone. Add new ones, and retire old ones by leaving them in place with a comment in the rig's documentation.
2. **Override as little as possible.** Every overridden property is a promise that the library will keep the path the same.
3. **Put the root collection first.** Every object the character needs should be in its root collection or a child of it, so resync can find new parts (the helmet above).
4. **Animation goes in local actions.** The manual notes that an overridden linked action allows only very limited editing, so animators create a new local action for the level.
5. **Test library changes** by opening a few levels that use the asset before publishing, ideally automatically, with a script like the one above that compares overridden values before and after.

## 19.8 Paths and external data

Textures, caches, sounds and libraries are external files referenced by path. A path starting with `//` is relative to the `.blend` file; anything else is absolute and breaks as soon as the project moves.

```python
# file: ch19_paths.py
"""Chapter 19: external file paths, moving a project, packing, orphans and file size."""
import os
import shutil
import time
import bpy
import bmesh
import adv_common as C

ROOT = C.work("ch19_paths")
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(os.path.join(ROOT, "proj/textures"))
BLEND = os.path.join(ROOT, "proj/props.blend")
kb = lambda p: f"{os.path.getsize(p) / 1024:,.0f} KB"


def missing():
    return sorted(p for ps in bpy.data.file_path_map(key_types={'IMAGE'}).values()
                  for p in ps if not os.path.exists(bpy.path.abspath(p)))


C.reset()
# A 1024 px texture written to disk, then used by a material: an external file.
img = bpy.data.images.new("T_Crate_D", 1024, 1024)
img.generated_type = 'COLOR_GRID'
img.filepath_raw = os.path.join(ROOT, "proj/textures/T_Crate_D.png")
img.file_format = 'PNG'
img.save()
img.source = 'FILE'
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
crate = C.mesh_object("SM_Crate", bm)
mat = C.bsdf_color(bpy.data.materials.new("M_Crate"), (1, 1, 1))
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = img
mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs[0])
crate.data.materials.append(mat)
# relative_remap=False keeps the absolute path, as many scripts and older tools leave it.
bpy.ops.wm.save_as_mainfile(filepath=BLEND, relative_remap=False)
print("Stored path:", img.filepath.replace(C.WORK, "work"))

# 1. Absolute paths break when the project moves to another machine or folder.
moved = os.path.join(ROOT, "moved")
shutil.copytree(os.path.join(ROOT, "proj"), moved)
shutil.rmtree(os.path.join(ROOT, "proj"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(moved, "props.blend"))
print("Moved with absolute path, missing:", [p.replace(C.WORK, "work") for p in missing()])

# 2. Repair with file_path_foreach: rewrite any path that points into the old folder.
old_root = os.path.join(ROOT, "proj")
def remap(idb, path, meta):
    if path.startswith(old_root):
        return "//" + os.path.relpath(path, old_root)  # blend-relative from now on
bpy.data.file_path_foreach(remap)
bpy.data.images["T_Crate_D"].reload()
print("After remap:", bpy.data.images["T_Crate_D"].filepath, "| missing:", missing())
bpy.ops.wm.save_mainfile()
print("Saved with relative path:", kb(bpy.data.filepath))

# 3. Packing puts the PNG inside the .blend: self-contained, but every save carries it.
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(moved, "props_packed.blend"))
print("Packed:", kb(bpy.data.filepath), "| image packed:",
      bpy.data.images["T_Crate_D"].packed_file is not None)
bpy.ops.file.unpack_all(method='USE_LOCAL')            # back to files next to the .blend

# 4. File size: what is written, what is not, and compression.
def scan(name):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=256, v_segments=128, radius=1.0)
    me = bpy.data.meshes.new(name)                     # 32,514 vertices
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials.new("M_" + name))
    return me


scan("OLD_Scan")                                       # an orphan: zero users
scan("KEEP_Scan").use_fake_user = True                 # kept "just in case"


def save_copy(label, compress=True):
    p = os.path.join(moved, f"size_{label}.blend")
    t = time.perf_counter()
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=compress, copy=True)
    return p, os.path.getsize(p), time.perf_counter() - t


rows = [("uncompressed", *save_copy("uncompressed", False)[1:]),
        ("compressed", *save_copy("compressed")[1:])]
p_comp = os.path.join(moved, "size_compressed.blend")
with bpy.data.libraries.load(p_comp) as (src, _):      # what was actually written?
    print("Written meshes:", sorted(src.meshes), "| materials:", sorted(src.materials))
bpy.data.meshes["KEEP_Scan"].use_fake_user = False
removed = bpy.data.orphans_purge(do_recursive=True)
rows.append(("fake user cleared", *save_copy("purged")[1:]))
print(f"Purged {removed} IDs; meshes left: {sorted(m.name for m in bpy.data.meshes)}")
for label, size, sec in rows:
    print(f"  {label:18s} {size / 1024:8,.0f} KB  save {sec * 1000:4.0f} ms")
```
```text
Stored path: work/ch19_paths/proj/textures/T_Crate_D.png
Moved with absolute path, missing: ['work/ch19_paths/proj/textures/T_Crate_D.png']
After remap: //textures/T_Crate_D.png | missing: []
Saved with relative path: 86 KB
Packed: 290 KB | image packed: True
Written meshes: ['KEEP_Scan', 'SM_Crate'] | materials: ['M_Crate', 'M_KEEP_Scan', 'M_OLD_Scan']
Purged 4 IDs; meshes left: ['SM_Crate']
  uncompressed          2,600 KB  save    4 ms
  compressed              891 KB  save   13 ms
  fake user cleared        86 KB  save    6 ms
```

The script saves with `relative_remap=False` to reproduce what many scripts and older tools leave behind, an absolute path, then moves the project folder: the texture goes missing. It repairs the file with `bpy.data.file_path_foreach()`, which visits every file path in the file and replaces it with whatever the callback returns. One function fixes images, caches, sounds and libraries alike, and the same pattern renames a texture folder across a whole library in one batch job. `bpy.data.file_path_map()` is its read-only partner: it maps each data-block to the set of paths it uses, which is how the script lists missing files.

The interface equivalents are under **File > External Data**: **Make Paths Relative**, **Make Paths Absolute**, **Report Missing Files**, **Find Missing Files...** (searches a folder for files with matching names), **Pack Resources**, **Unpack Resources**, **Pack Linked Libraries** and **Automatically Pack Resources**. Packing puts the PNG inside the `.blend` file (86 KB to 290 KB in the run above): convenient for sending one self-contained file, wrong for a team, because every save of the level now rewrites the texture and every Git commit stores it again.

For moving whole projects with all their dependencies, the manual points to the Blender Asset Tracer (BAT), a tool that reads and changes `.blend` files outside Blender, for example to rewrite paths when packing a project. It was not run for this book.

## 19.9 File size control

The last part of the paths script measures what makes `.blend` files big:

| Saved state | Size | What changed |
| --- | --- | --- |
| Crate level with one 32,514-vertex mesh kept by a fake user, uncompressed | 2,600 KB | |
| Same, compressed | 891 KB | 2.9 times smaller, save 13 ms instead of 4 ms |
| Fake user cleared, orphans purged, compressed | 86 KB | 10 times smaller again |

Three lessons from the run:

1. **Compression is nearly free.** With `compress=True` (the save operator's compress option, or **Compress File** under **Edit > Preferences > Save & Load > Blend Files**) Blender writes a Zstandard stream: the compressed files here start with the Zstandard magic bytes `28 B5 2F FD` instead of `BLENDER`. Here it cost 9 ms per save and divided the size by three. Turn it on for every team file.
2. **Fake users are the real bloat.** `KEEP_Scan` was not used by anything, but its fake user made Blender save it every time. Old blockouts, high-poly scans and test materials kept "just in case" live in files for years. The Outliner's **Blender File** view and **File > Clean Up > Manage Unused Data** show them.
3. **Orphans are mostly not saved, but their dependents are.** `OLD_Scan`, with zero users, was not written. Its material `M_OLD_Scan`, however, still had one user (the orphan mesh), so it *was* written, and on the next load it becomes an orphan itself. That is why **Purge Unused Data** has a recursive option and why `orphans_purge(do_recursive=True)` removed four data-blocks in one call.

The asset files of section 19.3 show the floor under every file. The wall's file is 152 KB: an empty compressed Blender 5.3 file is already 83 KB (workspaces, screens and other interface data), the 256 by 256 preview adds 64 KB, and the wall itself a few KB. That fixed cost is one more reason to keep kit families together in a few files rather than one file per small prop. Previews are worth their cost, but 256 pixels is enough; do not paste 2K renders into previews.

## 19.10 USD in Blender 5.3

USD (Universal Scene Description) is the interchange format of film and of many tools around production: layout, lighting and other content applications that read and write it. For games, glTF and FBX remain the formats engines import directly (chapter 18), so USD matters when Blender is one tool among several.

The exporter's options, from probing `bpy.ops.wm.usd_export` in 5.3.1, grouped:

| Group | Options (defaults) |
| --- | --- |
| Scope | `selected_objects_only` (off), `collection`, `export_animation` (off), `evaluation_mode` (RENDER) |
| Object types | meshes, lights, cameras, curves, points, volumes (all on), `export_hair` (off) |
| Geometry | `export_uvmaps`, `rename_uvmaps` (on: UVMap becomes `st`), `export_normals`, `export_mesh_colors`, `triangulate_meshes` (off), `export_subdivision` (BEST_MATCH) |
| Rigging | `export_armatures`, `only_deform_bones` (off), `export_shapekeys` (on) |
| Materials | `export_materials`, `generate_preview_surface` (on), `generate_materialx_network` (off), `export_textures_mode` (NEW, KEEP, PRESERVE) |
| Instancing | `use_instancing` (off) |
| Space | `convert_orientation` (off), forward and up axes, `convert_scene_units` (METERS), `meters_per_unit`, `xform_op_mode` (TRS, TOS, MAT), `root_prim_path` (`/root`) |

```python
# file: ch19_usd.py
"""Chapter 19: a USD round trip. Export a small outpost scene, import it back, compare."""
import os
import re
from collections import Counter
import bpy
import bmesh
import adv_common as C


def build():
    C.reset()
    trim = C.bsdf_color(bpy.data.materials.new("M_Trim"), (0.45, 0.33, 0.22), 0.55, 0.6)
    rust = C.bsdf_color(bpy.data.materials.new("M_Rust"), (0.35, 0.12, 0.05), 0.8, 0.2)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(2.0, 0.2, 3.0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 1.5), verts=bm.verts)
    wall = C.mesh_object("SM_Wall_2m", bm)
    wall.data.materials.append(trim)
    bpy.ops.object.select_all(action='DESELECT')
    wall.select_set(True)
    bpy.context.view_layer.objects.active = wall
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project()                          # UVs to see if they survive
    bpy.ops.object.mode_set(mode='OBJECT')
    # Three crates sharing one mesh: instancing candidates.
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.8)
    bmesh.ops.translate(bm, vec=(0, 0, 0.4), verts=bm.verts)
    crate = C.mesh_object("SM_Crate", bm)
    crate.data.materials.append(rust)
    crate.location = (3, 0, 0)
    for i in (1, 2):
        dup = C.link(crate.copy())                    # .copy() shares the mesh data
        dup.name = f"SM_Crate.{i:03d}"
        dup.location = (3, 1.0 * i, 0)
    # A pipe stack kept in its own collection and placed twice as collection instances.
    kit = bpy.data.collections.new("KIT_PipeStack")
    for i in range(3):
        pipe = C.mesh_object(f"SM_Pipe_{i}", bmesh.new(), kit)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.15, radius2=0.15,
                              depth=2.0)
        bm.to_mesh(pipe.data)
        bm.free()
        pipe.rotation_euler.y, pipe.location = 1.5708, (0, 0, 0.15 + 0.3 * i)
        pipe.data.materials.append(rust)
    for i in range(2):
        inst = C.link(bpy.data.objects.new(f"PipeStack.{i:03d}", None))
        inst.instance_type, inst.instance_collection = 'COLLECTION', kit
        inst.location = (6, 2.5 * i, 0)
    # The Scavenger: skinned to a rig, with one shape key.
    body = C.make_scavenger_base()
    rig = C.make_scavenger_armature(body)
    rig.location = body.location = (-3, 0, 0)
    body.data.materials.append(C.bsdf_color(bpy.data.materials.new("M_Suit"),
                                            (0.2, 0.35, 0.3), 0.6))
    body.shape_key_add(name="Basis")
    sk = body.shape_key_add(name="Chest_Puff")
    for i, v in enumerate(body.data.vertices):
        if 1.2 < v.co.z < 1.4 and v.co.y < 0:
            sk.data[i].co.y -= 0.03
    return wall, crate, body, rig


def summary():
    s = Counter(o.type for o in bpy.data.objects)
    out = {"objects": dict(sorted(s.items())), "meshes": len(bpy.data.meshes),
           "materials": sorted(m.name for m in bpy.data.materials)}
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    out["bones"] = [len(a.data.bones) for a in arms]
    keyed = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
    out["shape_keys"] = {o.name: [k.name for k in o.data.shape_keys.key_blocks] for o in keyed}
    skinned = [o.name for o in bpy.data.objects
               if any(m.type == 'ARMATURE' and m.object for m in o.modifiers)]
    out["skinned"] = skinned
    return out


build()
before = summary()
OUT = C.work("ch19_usd")
os.makedirs(OUT, exist_ok=True)
paths = {}
for ext in (".usda", ".usdc"):
    for inst in (False, True):
        p = os.path.join(OUT, f"outpost{'_inst' if inst else ''}{ext}")
        bpy.ops.wm.usd_export(filepath=p, export_materials=True, export_armatures=True,
                              export_shapekeys=True, use_instancing=inst,
                              export_textures_mode='KEEP')
        paths[(ext, inst)] = p
for (ext, inst), p in paths.items():
    print(f"Wrote {os.path.basename(p):18s} {os.path.getsize(p) / 1024:6.1f} KB")

text = open(paths[(".usda", True)]).read()
for label, pat in [("Xform prims", r"def Xform "), ("Mesh prims", r"def Mesh "),
                   ("Skeleton prims", r"def Skeleton "), ("BlendShape prims", r"def BlendShape "),
                   ("Material prims", r"def Material "), ("UsdPreviewSurface", r"UsdPreviewSurface"),
                   ("instanceable", r"instanceable = true"), ("references", r"prepend references")]:
    print(f"  usda (instancing on): {label:18s} {len(re.findall(pat, text))}")
print("  up axis:", re.search(r'upAxis = "(\w)"', text).group(1),
      "| metersPerUnit:", re.search(r"metersPerUnit = ([\d.]+)", text).group(1))

print("Before export:", before)
for inst, mode in ((False, 'MAKE_UNIQUE'), (True, 'MAKE_UNIQUE'), (True, 'REFERENCE_EXISTING')):
    C.reset()
    bpy.ops.wm.usd_import(filepath=paths[(".usdc", inst)], mtl_name_collision_mode=mode)
    after = summary()
    crates = [o for o in bpy.data.objects if "Crate" in o.name and o.type == 'MESH']
    pipes = [o for o in bpy.data.objects if "Pipe" in o.name and o.type == 'MESH']
    print(f"Round trip, instancing {'on' if inst else 'off'}, materials {mode}:")
    print("  same:", [k for k in before if before[k] == after[k]])
    for k in before:
        if before[k] != after[k]:
            print(f"  {k:10s} after {after[k]}")
    print("  empties:", sorted(o.name for o in bpy.data.objects if o.type == 'EMPTY'))
    print(f"  crates: {len(crates)} objects, {len({o.data.name for o in crates})} meshes | "
          f"pipes: {len(pipes)} objects, {len({o.data.name for o in pipes})} meshes, "
          f"{sum(o.instance_type == 'COLLECTION' for o in bpy.data.objects)} collection instances")
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("Bone names after import:", [b.name for b in arm.data.bones][5:9],
      "| vertex groups:", [g.name for g in bpy.data.objects["Scavenger"].vertex_groups][5:7])
wall = next(o for o in bpy.data.objects if "Wall" in o.name and o.type == 'MESH')
b = wall.active_material.node_tree.nodes.get("Principled BSDF")
print(f"Wall after import: uv layers {[u.name for u in wall.data.uv_layers]}, base color "
      f"{tuple(round(c, 2) for c in b.inputs['Base Color'].default_value[:3])}, "
      f"metallic {b.inputs['Metallic'].default_value:.2f}, height {wall.dimensions.z:.2f} m")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch19_usd_import.blend"))
```
```text
USD export of 'work/ch19_usd/outpost.usda' took 30.43 ms
USD export of 'work/ch19_usd/outpost_inst.usda' took 12.90 ms
USD export of 'work/ch19_usd/outpost.usdc' took 9.17 ms
USD export of 'work/ch19_usd/outpost_inst.usdc' took 11.96 ms
Wrote outpost.usda        145.8 KB
Wrote outpost_inst.usda   141.1 KB
Wrote outpost.usdc         55.2 KB
Wrote outpost_inst.usdc    55.7 KB
  usda (instancing on): Xform prims        17
  usda (instancing on): Mesh prims         8
  usda (instancing on): Skeleton prims     1
  usda (instancing on): BlendShape prims   1
  usda (instancing on): Material prims     6
  usda (instancing on): UsdPreviewSurface  3
  usda (instancing on): instanceable       6
  usda (instancing on): references         9
  up axis: Z | metersPerUnit: 1
Before export: {'objects': {'ARMATURE': 1, 'EMPTY': 2, 'MESH': 8}, 'meshes': 6, 'materials': ['M_Rust', 'M_Suit', 'M_Trim'], 'bones': [17], 'shape_keys': {'Scavenger': ['Basis', 'Chest_Puff']}, 'skinned': ['Scavenger']}
USD import of 'work/ch19_usd/outpost.usdc' took 5.94 ms
Round trip, instancing off, materials MAKE_UNIQUE:
  same: ['materials', 'bones', 'shape_keys', 'skinned']
  objects    after {'ARMATURE': 1, 'EMPTY': 4, 'MESH': 11}
  meshes     after 11
  empties: ['PipeStack_000', 'PipeStack_001', 'Scavenger_Rig', '_materials']
  crates: 3 objects, 3 meshes | pipes: 6 objects, 6 meshes, 0 collection instances
USD import of 'work/ch19_usd/outpost_inst.usdc' took 6.33 ms
Round trip, instancing on, materials MAKE_UNIQUE:
  same: ['bones', 'shape_keys', 'skinned']
  objects    after {'ARMATURE': 1, 'EMPTY': 13, 'MESH': 8}
  meshes     after 8
  materials  after ['M_Rust', 'M_Rust.001', 'M_Rust.002', 'M_Rust.003', 'M_Suit', 'M_Trim']
  empties: ['PipeStack_000', 'PipeStack_001', 'SM_Pipe_0_0', 'SM_Pipe_0_0.001', 'SM_Pipe_1_1', 'SM_Pipe_1_1.001', 'SM_Pipe_2_2', 'SM_Pipe_2_2.001', 'Scavenger_Rig', '_materials', '_materials.001', '_materials.002', '_materials.003']
  crates: 3 objects, 3 meshes | pipes: 3 objects, 3 meshes, 6 collection instances
USD import of 'work/ch19_usd/outpost_inst.usdc' took 5.98 ms
Round trip, instancing on, materials REFERENCE_EXISTING:
  same: ['materials', 'bones', 'shape_keys', 'skinned']
  objects    after {'ARMATURE': 1, 'EMPTY': 13, 'MESH': 8}
  meshes     after 8
  empties: ['PipeStack_000', 'PipeStack_001', 'SM_Pipe_0_0', 'SM_Pipe_0_0.001', 'SM_Pipe_1_1', 'SM_Pipe_1_1.001', 'SM_Pipe_2_2', 'SM_Pipe_2_2.001', 'Scavenger_Rig', '_materials', '_materials.001', '_materials.002', '_materials.003']
  crates: 3 objects, 3 meshes | pipes: 3 objects, 3 meshes, 6 collection instances
Bone names after import: ['upper_arm_L', 'forearm_L', 'hand_L', 'upper_arm_R'] | vertex groups: ['thigh_R', 'chest']
Wall after import: uv layers ['st'], base color (0.45, 0.33, 0.22), metallic 0.60, height 3.00 m
```

What survived the round trip:

| Data | Result | Notes |
| --- | --- | --- |
| Meshes, transforms, dimensions | Yes | The 3 m wall came back 3.00 m tall; the stage is Z up, 1 meter per unit |
| UVs | Yes, renamed | `UVMap` came back as `st` because `rename_uvmaps` is on; turn it off if scripts look for `UVMap` |
| Materials | Yes, as UsdPreviewSurface | Base color 0.45, 0.33, 0.22 and metallic 0.6 survived; complex node trees are approximated |
| Armature and skinning | Yes, renamed | 17 bones, Armature modifier rebuilt; but `.` is not allowed in USD names, so `upper_arm.L` came back as `upper_arm_L` (vertex groups too), which breaks Blender's mirror tools and any script using `.L`/`.R` |
| Shape keys | Yes | `Basis` and `Chest_Puff` came back as shape keys |
| Linked duplicates | **No sharing** | Three crates sharing one mesh came back as three meshes, with or without `use_instancing` |
| Collection instances, instancing off | Realized | Two pipe stacks became six separate pipe meshes |
| Collection instances, instancing on | Yes | Written as `instanceable` prims with references; imported as 6 collection instances of 3 shared meshes |
| Material names with instancing | Duplicated by default | `M_Rust.001` to `.003` from the prototypes; `mtl_name_collision_mode='REFERENCE_EXISTING'` fixed it |
| Hierarchy | Extra empties | A `_materials` scope prim and Xform parents come back as empties |

Bone naming is the trap to remember: a rig that goes through USD and comes back no longer follows Blender's `.L`/`.R` convention, so do not round-trip rigs you will keep animating in Blender. Two habits for USD work: export `.usda` (text) while setting up a pipeline, because you can read it and diff it, as the script does with regular expressions, then switch to `.usdc` (binary, 55 KB here instead of 146 KB) for production. And keep instancing in collection instances or Geometry Nodes instances; linked duplicates are an editing convenience that USD does not see.

The manual is frank that both importer and exporter take a simple approach: no layers, variants or references on export, and composition is not handled on import. Treat Blender's USD as a scene snapshot, not a full USD authoring tool.

## 19.11 Alembic for caches

Alembic stores baked results: vertex positions and transforms over time, with no rigs and no procedural logic. In a game pipeline it carries things that are expensive or impossible to rebuild elsewhere: a cloth or destruction simulation going to a VFX artist, a cinematic's character performance going to a lighting tool, or a cache going into a vertex animation texture baker (chapter 15).

```python
# file: ch19_alembic.py
"""Chapter 19: bake deformation to an Alembic cache and read it back."""
import math
import os
import bpy
import bmesh
import numpy as np
import adv_common as C


def world_verts(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    m = np.array(ev.matrix_world)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    return co @ m[:3, :3].T + m[:3, 3]


C.reset()
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 24
# A banner flapping with a Wave modifier: procedural motion an engine cannot run.
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=20, y_segments=30, size=0.5)
banner = C.mesh_object("FX_Banner", bm)
banner.rotation_euler.x, banner.location = math.radians(90), (2, 0, 2)
wave = banner.modifiers.new("Wave", 'WAVE')
wave.height, wave.width, wave.speed = 0.08, 0.4, 0.05
# The Scavenger with a keyed arm swing: the rig is baked away into vertex positions.
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
arm = rig.pose.bones["upper_arm.L"]
arm.rotation_mode = 'XYZ'
for f, a in ((1, 0), (12, -60), (24, 0)):
    arm.rotation_euler.z = math.radians(a)
    arm.keyframe_insert("rotation_euler", index=2, frame=f)

ABC = C.work("ch19_cache.abc")
bpy.ops.object.select_all(action='DESELECT')
banner.select_set(True)
body.select_set(True)
bpy.ops.wm.alembic_export(filepath=ABC, start=1, end=24, selected=True,
                          evaluation_mode='RENDER', export_custom_properties=False)
print(f"Alembic: 24 frames, 2 objects, {os.path.getsize(ABC) / 1024:.0f} KB")
scene.frame_set(1)
first = {"FX_Banner": world_verts(banner), "Scavenger": world_verts(body)}
scene.frame_set(12)
ref = {"FX_Banner": world_verts(banner), "Scavenger": world_verts(body)}
for n in ref:                                      # prove there is motion to preserve
    print(f"  {n:12s} moves up to {np.abs(ref[n] - first[n]).max() * 100:.1f} cm by frame 12")

C.reset()
scene = bpy.context.scene
bpy.ops.wm.alembic_import(filepath=ABC, set_frame_range=True)
print("Frame range after import:", scene.frame_start, "-", scene.frame_end)
for ob in sorted(bpy.data.objects, key=lambda o: o.name):
    mods = [m.type for m in ob.modifiers]
    print(f"  {ob.name:13s} {ob.type:6s} modifiers {mods} | vertex groups "
          f"{len(ob.vertex_groups)}")
print("Armatures after import:", sum(o.type == 'ARMATURE' for o in bpy.data.objects))
scene.frame_set(12)
for name, co in ref.items():
    ob = next(o for o in bpy.data.objects if o.name.startswith(name))
    err = np.abs(world_verts(ob) - co).max()
    print(f"  {name:12s} frame 12 from cache: {len(co)} vertices, max error {err * 1000:.4f} mm")
print("Cache file:", bpy.data.cache_files[0].filepath.replace(C.WORK, "work"),
      "| sequence:", bpy.data.cache_files[0].is_sequence)
```
```text
Alembic export of 'work/ch19_cache.abc' took 8.38 ms
Alembic: 24 frames, 2 objects, 1146 KB
  FX_Banner    moves up to 2.4 cm by frame 12
  Scavenger    moves up to 53.0 cm by frame 12
Alembic import work/ch19_cache.abc took 1.35 ms
Alembic import took 1.52 ms
Frame range after import: 1 - 24
  FX_Banner     MESH   modifiers ['MESH_SEQUENCE_CACHE'] | vertex groups 0
  Scavenger     MESH   modifiers ['MESH_SEQUENCE_CACHE'] | vertex groups 0
  Scavenger_Rig EMPTY  modifiers [] | vertex groups 0
Armatures after import: 0
  FX_Banner    frame 12 from cache: 651 vertices, max error 0.0001 mm
  Scavenger    frame 12 from cache: 704 vertices, max error 0.0000 mm
Cache file: work/ch19_cache.abc | sequence: False
```

The run proves the trade. The banner's Wave modifier and the Scavenger's armature are gone after import; each mesh has a **Mesh Sequence Cache** modifier instead, and at frame 12 the cached vertices match the original to within 0.0001 mm. The Scavenger's rig came back as an empty, because Alembic stores no armatures (the manual: a parent that is not exported is replaced by an empty). The file is 1,146 KB for 24 frames of two small meshes: Alembic stores positions per frame, so size grows with vertices times frames. Use it for what must be baked, and keep rigs and procedural setups in `.blend` files.

Alembic has no frames, only time in seconds. Blender converts using the scene's frame rate on import and export, so set the frame rate before importing a cache made at a different rate.

## 19.12 Version control: Git with Git LFS

Every serious project needs history: who changed what, when, and the ability to go back. Git is the default for code, and teams use it for art too, with Git LFS (Large File Storage) for the binary files. LFS replaces each large file in Git with a small text pointer and keeps the content in a separate store; a clone downloads only the versions it checks out.

Two files at the root of the repository do the setup. `.gitattributes` decides what goes to LFS; `.gitignore` keeps Blender's backup files out:

```gitattributes
# Binary art goes to LFS; .blend files are also lockable (one editor at a time).
*.blend   filter=lfs diff=lfs merge=lfs -text lockable
*.png     filter=lfs diff=lfs merge=lfs -text
*.exr     filter=lfs diff=lfs merge=lfs -text
*.abc     filter=lfs diff=lfs merge=lfs -text
*.usdc    filter=lfs diff=lfs merge=lfs -text
*.glb     filter=lfs diff=lfs merge=lfs -text
*.fbx     filter=lfs diff=lfs merge=lfs -text
# Text formats stay in Git, where diffs and merges work.
*.py      text eol=lf
*.usda    text eol=lf
*.json    text eol=lf
blender_assets.cats.txt text eol=lf
```

```gitignore
# Blender's backups (save versions) and temporary saves never belong in the repository.
*.blend[0-9]
*.blend[0-9][0-9]
*.blend@
# Build output is reproducible from the sources.
build/
__pycache__/
```

The script builds four throwaway local repositories (plain Git and LFS, compressed and uncompressed `.blend` files), commits five versions of a level with a small terrain edit in each, and measures what is stored. Nothing is pushed anywhere.

```python
# file: ch19_git.py
"""Chapter 19: .blend files in Git, plain and with Git LFS, in throwaway local repositories.

Nothing is pushed anywhere: the point is what Git stores and what a clone would carry.
"""
import os
import shutil
import subprocess
import bpy
import bmesh
import adv_common as C

ROOT = C.work("ch19_git")
shutil.rmtree(ROOT, ignore_errors=True)
GITATTRIBUTES = """\
# Binary art goes to LFS; .blend files are also lockable (one editor at a time).
*.blend   filter=lfs diff=lfs merge=lfs -text lockable
*.png     filter=lfs diff=lfs merge=lfs -text
*.exr     filter=lfs diff=lfs merge=lfs -text
*.abc     filter=lfs diff=lfs merge=lfs -text
*.usdc    filter=lfs diff=lfs merge=lfs -text
*.glb     filter=lfs diff=lfs merge=lfs -text
*.fbx     filter=lfs diff=lfs merge=lfs -text
# Text formats stay in Git, where diffs and merges work.
*.py      text eol=lf
*.usda    text eol=lf
*.json    text eol=lf
blender_assets.cats.txt text eol=lf
"""
GITIGNORE = """\
# Blender's backups (save versions) and temporary saves never belong in the repository.
*.blend[0-9]
*.blend[0-9][0-9]
*.blend@
# Build output is reproducible from the sources.
build/
__pycache__/
"""


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                          text=True).stdout.strip()


def new_repo(name, lfs):
    repo = os.path.join(ROOT, name)
    os.makedirs(repo)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "artist@example.invalid")
    git(repo, "config", "user.name", "Outpost artist")
    with open(os.path.join(repo, ".gitignore"), "w") as f:
        f.write(GITIGNORE)
    if lfs:
        git(repo, "lfs", "install", "--local")        # hooks for this repository only
        with open(os.path.join(repo, ".gitattributes"), "w") as f:
            f.write(GITATTRIBUTES)
    return repo


def dir_kb(path):
    return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(path)
               for f in fs) / 1024


def build_level():
    C.reset()
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=150, y_segments=150, size=20)   # 22k vertex terrain
    C.mesh_object("Terrain", bm)


repos = {(lfs, comp): new_repo(f"{'lfs' if lfs else 'plain'}_{'z' if comp else 'raw'}", lfs)
         for lfs in (False, True) for comp in (False, True)}
build_level()
terrain = bpy.data.objects["Terrain"].data
for version in range(1, 6):                    # five saves, each a small edit
    for i in range(version * 40, version * 40 + 40):
        terrain.vertices[i].co.z += 0.25
    for (lfs, comp), repo in repos.items():
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(repo, "level.blend"),
                                    compress=comp, copy=True)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", f"level v{version}")
size = os.path.getsize(os.path.join(repos[(False, False)], "level.blend")) / 1024
size_z = os.path.getsize(os.path.join(repos[(False, True)], "level.blend")) / 1024
print(f"level.blend: {size:,.0f} KB uncompressed, {size_z:,.0f} KB compressed; 5 commits each")

for (lfs, comp), repo in repos.items():
    git(repo, "gc", "-q", "--aggressive")         # pack and delta-compress history
    objects = dir_kb(os.path.join(repo, ".git", "objects"))
    lfs_store = dir_kb(os.path.join(repo, ".git", "lfs")) if lfs else 0.0
    print(f"{'LFS  ' if lfs else 'plain'} {'compressed  ' if comp else 'uncompressed'}: "
          f"git objects {objects:7,.0f} KB | LFS store {lfs_store:7,.0f} KB")

repo = repos[(True, True)]
print("check-attr:", git(repo, "check-attr", "filter", "lockable", "--", "level.blend")
      .replace("\n", " | "))
print("Tracked:", git(repo, "ls-files").split(), "| on disk:", sorted(os.listdir(repo)))
print("LFS files:", git(repo, "lfs", "ls-files"))
print("What Git stores for level.blend (a pointer):")
for line in git(repo, "cat-file", "-p", "HEAD:level.blend").splitlines():
    print("   ", line[:60] + ("..." if len(line) > 60 else ""))
```
```text
level.blend: 1,896 KB uncompressed, 512 KB compressed; 5 commits each
plain uncompressed: git objects     550 KB | LFS store       0 KB
plain compressed  : git objects     558 KB | LFS store       0 KB
LFS   uncompressed: git objects       5 KB | LFS store   9,480 KB
LFS   compressed  : git objects       5 KB | LFS store   2,555 KB
check-attr: level.blend: filter: lfs | level.blend: lockable: set
Tracked: ['.gitattributes', '.gitignore', 'level.blend'] | on disk: ['.git', '.gitattributes', '.gitignore', 'level.blend', 'level.blend1']
LFS files: a8f74fef79 * level.blend
What Git stores for level.blend (a pointer):
    version https://git-lfs.github.com/spec/v1
    oid sha256:a8f74fef79df19c6f3486e1a4b9c5c8a158d3a00724cca773...
    size 524089
```

Reading the numbers honestly:

1. **Plain Git packed this history well**: five versions of a 1.9 MB file in 550 KB, because `git gc` stores deltas and the edits were small. Even compressed `.blend` files delta-compressed well (558 KB). Do not assume binary files are hopeless in Git.
2. **LFS stored every version whole**: 9.5 MB uncompressed, 2.6 MB compressed. LFS does not delta-compress; its gains are elsewhere. A clone downloads only the current version of each file instead of the full history, hosting services limit plain Git (GitHub warns above 50 MiB per file, blocks files above 100 MiB, and recommends repositories under 1 GB), and LFS supports locking. With LFS, **compress your `.blend` files**: it cut the store by 3.7 times.
3. **What Git stores is a pointer**: three lines with the spec version, the SHA-256 of the content and its size. `git check-attr` confirms the attributes apply.
4. **The first version of this script committed `level.blend1` on every save.** Blender writes a backup on each save (**Save Versions** in the preferences), the `*.blend` pattern does not match `.blend1`, and the backups went into plain Git: the LFS repository's Git objects grew to 549 KB of unwanted history. The `.gitignore` above fixed it (5 KB). Every Blender repository needs those lines on day one.

**Locking.** Two people cannot merge two versions of a `.blend` file. The `lockable` attribute makes Git LFS check such files out read-only, and `git lfs lock level.blend` registers the lock on the server so others see who holds it; `git lfs unlock` releases it. The LFS wiki notes that servers differ in locking support and that pushes are not stopped when the server cannot verify locks, so check what your host supports. Locking was not run here, because it needs a server.

## 19.13 Naming, folders and versioning

Book one, chapter 2 set naming conventions for a single asset. A team needs them for the whole project, because scripts, validators (chapter 18) and engine import rules all depend on them.

| Item | Convention | Example |
| --- | --- | --- |
| Library file | Area, family, lower case | `kit_walls.blend`, `characters/scavenger.blend` |
| Asset (object) | Prefix and PascalCase | `SM_Wall_2m`, `SK_Scavenger` |
| Asset (collection) | `CH_` for characters, `KIT_` for kit sets | `CH_Scavenger`, `KIT_PipeStack` |
| Catalog | Project, area, family | `Outpost/Kit/Walls` |
| Level file | `lvl_` and name | `lvl_scrapyard_outpost.blend` |
| Texture | `T_`, asset, map | `T_Wall_D.png`, `T_Wall_N.png` |
| Cache | Shot or effect, version | `fx_banner_v003.abc` |
| Export | Engine folder, asset name | `build/godot/SM_Wall_2m.glb` |

**Versioning.** With Git, the file name does not carry the version: `scavenger.blend` is always the current one, and history lives in commits and tags. Without Git, the common fallback is `scavenger_v012.blend` with the newest number linked from levels, which is fragile because every level must be relinked on each version. Two rules apply either way:

1. **Separate work-in-progress from published.** Artists work in their own files; a publish step (a script, after validation) copies or commits to the library. Levels link only published files.
2. **Version what consumers see.** Tag library releases (`library-2026.12.1`) so a level can be pinned to a known library state while the next one is tested.

Blender's own **Save Versions** setting (`.blend1`, `.blend2` and so on) is a local safety net, not version control. Keep it, and ignore its files in Git.

## 19.14 Review workflows

Assets move from "made" to "in the game" through review. A lightweight process that works for small teams:

1. **The artist runs the validator** (chapter 18) and the add-on's checks (chapter 17) before asking for review.
2. **A review package** is generated by script: a turntable and a clay render (chapter 16), the validation report, the triangle and texture budget, and the asset's metadata. Reviewers look at the package, not the `.blend` file.
3. **Review happens in a pull request** (or the equivalent in Perforce or Plastic): the `.blend` change, the package as attachments, comments from the lead.
4. **Approval publishes.** Merging runs the export pipeline (chapter 18) and updates the library. Add an asset tag such as `approved` or a custom property with the reviewer and date, so the Asset Browser and reports can filter on it.
5. **Feedback goes into the asset's history**, not a chat thread: the pull request is the record of why the wall is 3 m and not 3.5 m.

## 19.15 Walkthrough: register the library and override the Scavenger by hand

1. Run `ch19_library.py` (or copy the `OutpostLibrary` folder from the book's files). Open **Edit > Preferences > Asset Libraries**, add the `OutpostLibrary` folder, name it `Outpost`, and set **Default Import Method** to **Link**. Close the preferences.
2. Change any editor to the **Asset Browser**. Choose **Outpost** in the library menu at the top left. The catalog tree on the left shows `Outpost` with `Characters`, `Kit` (with `Walls`) and `Props`. Click `Walls`: the wall preview appears.
3. Start a new file and save it next to the library folder as `lvl_test.blend`, so linked paths can be relative.
4. In the Asset Browser, select `Characters` and drag `CH_Scavenger` into the viewport. You get an empty that instances the linked collection. In the Outliner the collection shows a chain-link icon.
5. With the empty selected, choose **Object > Library Override > Make**. The empty is replaced by an override of the collection; because it contains an armature, the rig is made editable. The Outliner icons change to the override icon.
6. Select the rig, enter Pose Mode (**Ctrl+Tab**) and rotate `forearm.L` with **R**, leaving its rotation mode as it is (section 19.6 explains why). Notice that you cannot enter Edit Mode on the mesh: overrides do not allow Edit Mode.
7. Switch the Outliner's display mode to **Library Overrides** to see the list of overridden properties: the pose bone's rotation is there.
8. Right-click any overridden property, for example the rig's **Location** in the Object properties, to find **Add Override(s)** and **Remove Override(s)**. Remove one and watch the value snap back to the library's.
9. Open **File > External Data > Report Missing Files**: nothing should be missing. Then **File > Clean Up > Purge Unused Data...** to see what would be removed.

## 19.16 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Regenerating the catalog file with new UUIDs | Every asset shows under "Unassigned" | Keep UUIDs stable: edit lines, or derive them with `uuid5` from the path |
| Appending shared kit pieces | Levels drift from the library; fixes do not propagate | Link by default; append only one-offs |
| Renaming a published bone | Overridden poses in levels reset silently | Treat bone names as an API; add, never rename |
| Character objects outside the root collection | Overrides miss parts; resync is unreliable | One root collection, everything else its children |
| Packing textures in team files | Huge commits on every save | Keep textures external with `//` paths; pack only for hand-off |
| Fake users on old data | Files grow for years | Review the Blender File view; clear fake users; purge recursively |
| Committing `.blend1` backups | Repository bloat, LFS bypassed | `.gitignore` `*.blend[0-9]` and `*.blend[0-9][0-9]` |
| Expecting USD to keep linked duplicates shared | Mesh count multiplies after a round trip | Use collection or Geometry Nodes instances with `use_instancing` |
| Two artists editing one `.blend` | One person's work lost | `lockable` attribute and `git lfs lock` |
| Changing a bone's rotation mode in an override | Pose correct until the level is reopened, then reset | Pose in the rig's published rotation mode |

## 19.17 Pro tips

- Keep a `library_manifest.json` generated nightly by a script that lists every asset, its catalog path, file, tags and preview: a searchable catalog outside Blender for producers and engine programmers.
- Put the library's registration (name, path, import method) in an application template or a studio add-on, so every workstation is identical.
- Make the root collection of a character asset the only thing marked as an asset. Marking the mesh and the rig separately invites people to link half a character.
- For outsourcing, send a packed copy (`PACK` import method or **Pack Linked Libraries**) and receive back only the files they own.
- Read `.usda` exports in a text editor when a USD import looks wrong; the problem is usually visible in the first hundred lines.
- Run the "what survives" script of section 19.7 in CI whenever a character file changes, against a test level with typical overrides.

## Exercises

1. **Catalog linter.** Write a function that reads `blender_assets.cats.txt` and reports duplicate UUIDs, duplicate paths, invalid paths (empty components, `:` or `\`), and a missing `VERSION 1` line; then scans the library's `.blend` files and reports assets whose `catalog_id` is not in the file. Test it on the chapter's library after adding one bad line and one asset with an unknown catalog.
2. **Library report.** Write a script that walks the library and writes `library_manifest.json`: for each asset its name, type, file (relative to the library), catalog path, tags, author, preview size, and a list of missing metadata fields (no description, no author, no tags, no preview). Print a one-line summary per asset.
3. **Override survival by hand.** Following section 19.15, link and override the Scavenger, pose `forearm.L`, save the level. Then open the library file, rename `forearm.L` to `lower_arm.L` and save. Reopen the level. What happened to the pose, and what does the Outliner's Library Overrides view show? Rename the bone back and reopen once more: does the pose return?
4. **USD with animation.** Extend the USD round trip: give the Scavenger's rig a 24-frame action, export with `export_animation=True`, import into an empty scene, and report what came back (actions, keyframe counts or caches, the frame range). Is the result usable for further animation in Blender?
5. **A pre-commit guard.** Write a Python function for a Git pre-commit hook that refuses a commit if any staged file is a Blender backup (`.blend1` and so on), or if any staged binary file over a size limit is not handled by LFS (check `git check-attr filter`). Demonstrate it in a throwaway repository with one good and two bad commits.
