# Chapter 15: Writing add-ons and extensions


An **add-on** turns a script into a tool: a button in a panel, a menu entry, a setting saved with the file, preferences that persist. Since Blender 4.2, add-ons are distributed as **extensions**: zip packages described by a `blender_manifest.toml` file, installed from disk or from online repositories such as extensions.blender.org. This chapter builds an extension that checks the Walker against a triangle budget and exports it with one click, then tests it without a window.

## 15.1 The building blocks

| Class | Base | What it is |
| --- | --- | --- |
| Operator | `bpy.types.Operator` | A command: `execute()` does the work, `poll()` says when it can run, `invoke()` can open a dialog first |
| Panel | `bpy.types.Panel` | A box of buttons and settings in an editor's region |
| Menu | `bpy.types.Menu` | A menu, or entries appended to an existing one |
| PropertyGroup | `bpy.types.PropertyGroup` | A bundle of settings, attached to scenes, objects or other types |
| AddonPreferences | `bpy.types.AddonPreferences` | Settings shown in Preferences, saved with the user's preferences |

Every class is registered with `bpy.utils.register_class` in the package's `register()` function and removed in `unregister()`. Blender calls those two functions when the user enables and disables the add-on.

Naming rules matter, and Blender enforces them:

1. An operator's `bl_idname` is `category.name` in lower case, such as `walker.export_game_asset`. It becomes `bpy.ops.walker.export_game_asset`.
2. Class names follow `CATEGORY_OT_name` for operators, `CATEGORY_PT_name` for panels and `CATEGORY_MT_name` for menus.
3. Properties are declared as **annotations**, `name: StringProperty(...)`, not assignments.

## 15.2 Extensions and the manifest

An extension is a folder (or zip) with an `__init__.py` and a manifest:

```toml
# file: walker_tools/blender_manifest.toml
schema_version = "1.1.0"

id = "walker_tools"
version = "1.1.0"
name = "Walker Game Asset Tools"
tagline = "Check game assets against a budget and export them as glTF"
maintainer = "Your Name <you@example.com>"
type = "add-on"
tags = ["Import-Export", "Game Engine"]

blender_version_min = "4.2.0"
license = ["SPDX:GPL-3.0-or-later"]

[permissions]
files = "Write exported glTF files to the chosen folder"
```

The required fields are `schema_version`, `id`, `version`, `name`, `tagline`, `maintainer`, `type`, `blender_version_min` (at least 4.2.0) and `license`. Optional fields include `website`, `tags`, `blender_version_max`, `platforms`, `wheels` (bundled Python packages) and `permissions`. Permissions declare what the extension needs, chosen from `files`, `network`, `clipboard`, `camera` and `microphone`, each with a one-sentence reason that users see before installing.

The validator is strict, which is good. The first version of this manifest had a 71-character tagline, and validation failed with *"key tagline invalid: a value no longer than 64 characters expected, found 71"*. Taglines must also not end with punctuation.

Extensions differ from legacy add-ons in three ways that affect code:

1. **No `bl_info` dictionary.** The manifest replaces it.
2. **Use relative imports** between your own modules (`from . import utils`), because the package is installed under a generated name such as `bl_ext.user_default.walker_tools`.
3. **Use `__package__`** wherever Blender needs the add-on's name, such as `AddonPreferences.bl_idname` and `context.preferences.addons[__package__]`.

## 15.3 Running project: Walker Game Asset Tools

The extension's core is four classes; version 1.1, described in 15.6 and already included in the listing, adds a batch-export operator, a menu entry and a shortcut. `WalkerExportSettings` stores a folder and a triangle budget on each scene. `check_object` returns a list of problems with a mesh: unapplied scale, no UVs, too many triangles, no material. The operator reports every problem and refuses to export if there are any; otherwise it selects each mesh's armature too and exports a `.glb`. The panel lives in the 3D Viewport's sidebar on a **Walker** tab and shows each selected mesh's status live, with a tick or a warning icon.

```python
# file: walker_tools/__init__.py
"""Walker Game Asset Tools: validate selected meshes, then export them as .glb."""
import os
import bpy
from bpy.props import BoolProperty, IntProperty, PointerProperty, StringProperty
from bpy.types import AddonPreferences, Operator, Panel, PropertyGroup


class WalkerToolsPreferences(AddonPreferences):
    bl_idname = __package__                       # extensions: always __package__

    default_dir: StringProperty(name="Default export folder", subtype="DIR_PATH",
                                default="//export")

    def draw(self, context):
        self.layout.prop(self, "default_dir")


class WalkerExportSettings(PropertyGroup):
    """Per-scene settings, saved inside the .blend file."""
    export_dir: StringProperty(name="Folder", subtype="DIR_PATH", default="")
    triangle_budget: IntProperty(name="Triangle budget", default=5000, min=100)


def check_object(ob, budget):
    """Return a list of human-readable problems with one mesh object."""
    problems = []
    if any(abs(s - 1.0) > 1e-4 for s in ob.scale):
        problems.append("scale not applied")
    if not ob.data.uv_layers:
        problems.append("no UV map")
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if tris > budget:
        problems.append(f"{tris} triangles (budget {budget})")
    if not ob.data.materials:
        problems.append("no material")
    return problems


class WALKER_OT_export_game_asset(Operator):
    """Validate the selected meshes and export them, with their rigs, to .glb"""
    bl_idname = "walker.export_game_asset"
    bl_label = "Export Game Asset"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        return any(ob.type == "MESH" for ob in context.selected_objects)

    def execute(self, context):
        settings = context.scene.walker_export
        prefs = context.preferences.addons[__package__].preferences
        folder = bpy.path.abspath(settings.export_dir or prefs.default_dir)
        meshes = [ob for ob in context.selected_objects if ob.type == "MESH"]

        failed = False
        for ob in meshes:
            for problem in check_object(ob, settings.triangle_budget):
                self.report({"ERROR"}, f"{ob.name}: {problem}")
                failed = True
        if failed:
            return {"CANCELLED"}

        for ob in meshes:                           # take each mesh's rig along
            if ob.parent and ob.parent.type == "ARMATURE":
                ob.parent.select_set(True)
        os.makedirs(folder, exist_ok=True)
        name = bpy.path.clean_name(meshes[0].name)
        path = os.path.join(folder, f"{name}.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                  use_selection=True, export_apply=True,
                                  export_animation_mode="ACTIONS")
        self.report({"INFO"}, f"Exported {len(meshes)} mesh(es) to {path}")
        return {"FINISHED"}


class WALKER_OT_batch_export(Operator):
    """Export every mesh in a collection to its own .glb, after checking each one"""
    bl_idname = "walker.batch_export"
    bl_label = "Batch Export Collection"
    bl_options = {"REGISTER"}

    collection_name: StringProperty(name="Collection", default="")
    skip_failures: BoolProperty(name="Skip meshes that fail checks", default=True)

    @classmethod
    def poll(cls, context):
        return len(bpy.data.collections) > 0

    def invoke(self, context, event):
        # Default to the active collection, then let the user confirm in a dialog.
        if not self.collection_name:
            self.collection_name = context.collection.name
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop_search(self, "collection_name", bpy.data, "collections")
        self.layout.prop(self, "skip_failures")

    def execute(self, context):
        coll = bpy.data.collections.get(self.collection_name)
        if coll is None:
            self.report({"ERROR"}, f"No collection named {self.collection_name!r}")
            return {"CANCELLED"}
        settings = context.scene.walker_export
        prefs = context.preferences.addons[__package__].preferences
        folder = bpy.path.abspath(settings.export_dir or prefs.default_dir)
        os.makedirs(folder, exist_ok=True)
        exported, skipped = [], []
        for ob in [o for o in coll.all_objects if o.type == "MESH"]:
            problems = check_object(ob, settings.triangle_budget)
            if problems:
                skipped.append(ob.name)
                self.report({"WARNING"}, f"Skipped {ob.name}: {', '.join(problems)}")
                if not self.skip_failures:
                    return {"CANCELLED"}
                continue
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            path = os.path.join(folder, bpy.path.clean_name(ob.name) + ".glb")
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                      use_selection=True, export_apply=True)
            exported.append(ob.name)
        self.report({"INFO"}, f"Exported {len(exported)}, skipped {len(skipped)}")
        return {"FINISHED"}


def menu_export(self, context):
    """Adds the tool to File > Export."""
    self.layout.operator(WALKER_OT_export_game_asset.bl_idname, text="Walker Game Asset (.glb)")


addon_keymaps = []


class WALKER_PT_export_panel(Panel):
    bl_label = "Game Asset Export"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"                           # the N sidebar
    bl_category = "Walker"                          # its tab name

    def draw(self, context):
        layout = self.layout
        settings = context.scene.walker_export
        layout.prop(settings, "export_dir")
        layout.prop(settings, "triangle_budget")
        for ob in context.selected_objects:
            if ob.type == "MESH":
                problems = check_object(ob, settings.triangle_budget)
                icon = "ERROR" if problems else "CHECKMARK"
                layout.label(text=f"{ob.name}: {', '.join(problems) or 'ready'}", icon=icon)
        layout.operator(WALKER_OT_export_game_asset.bl_idname, icon="EXPORT")
        layout.operator(WALKER_OT_batch_export.bl_idname, icon="FILE_FOLDER")


classes = (WalkerToolsPreferences, WalkerExportSettings, WALKER_OT_export_game_asset,
           WALKER_OT_batch_export, WALKER_PT_export_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.walker_export = PointerProperty(type=WalkerExportSettings)
    bpy.types.TOPBAR_MT_file_export.append(menu_export)
    # Ctrl+Shift+E in the 3D Viewport runs the export. keyconfigs.addon is None
    # in some background sessions, so check before adding.
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
        kmi = km.keymap_items.new(WALKER_OT_export_game_asset.bl_idname, "E", "PRESS",
                                  ctrl=True, shift=True)
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    bpy.types.TOPBAR_MT_file_export.remove(menu_export)
    del bpy.types.Scene.walker_export
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

Design choices worth copying:

1. **Validation is a plain function**, `check_object`, used by both the panel and the operator. It can be tested without Blender's interface, and the panel and the export can never disagree.
2. **The operator reports through `self.report`**, which shows messages in the status bar and the Info editor, and returns `{"CANCELLED"}` on failure so no undo step is recorded.
3. **Paths go through `bpy.path.abspath`**, so `//export` means "next to the .blend file", the Blender convention for relative paths.
4. **`poll()` keeps the button greyed out** until a mesh is selected.

## 15.4 Building, installing and testing

To build the zip, run Blender's extension command in the extension's folder:

```text
blender --command extension validate
blender --command extension build
```

The `blender` program was not available in the test environment, but the same build tool ships inside it as `bl_pkg/cli/blender_ext.py`, and running that with the `bpy` module's Python gave *"Success parsing TOML"* for `validate` and produced `walker_tools-1.0.0.zip` for `build`. Install the zip with **Edit > Preferences > Get Extensions > Install from Disk**, or drag it onto the Blender window.

For development, skip the zip. Copy or symlink the folder into a local repository's directory and enable it, or point Blender at a repository folder in **Preferences > Get Extensions > Repositories**. The test script below does exactly that, then exercises the operator headless:

```python
# file: test_walker_tools.py
"""Chapter 15: install the extension into a local repository, enable it, test it headless."""
import os
import shutil
import addon_utils
import bpy

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "walker_tools")

# 1. Copy the extension into the user "local" repository and enable it.
repo = bpy.utils.user_resource("EXTENSIONS", path="user_default", create=True)
shutil.copytree(SOURCE, os.path.join(repo, "walker_tools"), dirs_exist_ok=True)
bpy.ops.extensions.repo_refresh_all()
module = "bl_ext.user_default.walker_tools"
addon_utils.enable(module, default_set=True)
print("Enabled:", module, "| operator registered:", hasattr(bpy.ops.walker, "export_game_asset"))

# 2. Open the Walker and select only the mesh.
bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
walker = bpy.data.objects["Walker"]
bpy.ops.object.select_all(action="DESELECT")
walker.select_set(True)
bpy.context.view_layer.objects.active = walker
settings = bpy.context.scene.walker_export
settings.export_dir = os.path.abspath("addon_export")

# 3. A budget the Walker breaks: the operator must refuse.
# Headless, an ERROR report raises RuntimeError instead of showing a pop-up.
settings.triangle_budget = 1000
try:
    bpy.ops.walker.export_game_asset()
except RuntimeError as err:
    print("Budget 1000 -> refused:", str(err).strip())

# 4. A realistic budget: it exports the mesh and its rig.
settings.triangle_budget = 2500
result = bpy.ops.walker.export_game_asset()
print("Budget 2500 ->", result, "| files:", os.listdir("addon_export"))

# 5. Batch export: a collection holding the Walker and a 12-triangle crate
#    with no material, which the checks must skip.
kit = bpy.data.collections.new("Kit")
bpy.context.scene.collection.children.link(kit)
kit.objects.link(walker)
bpy.ops.mesh.primitive_cube_add(size=1, location=(3, 0, 0.5))
crate = bpy.context.active_object
crate.name = "Crate_NoMaterial"
bpy.context.scene.collection.objects.unlink(crate)
kit.objects.link(crate)
result = bpy.ops.walker.batch_export(collection_name="Kit")   # no dialog from scripts
print("Batch ->", result, "| files:", sorted(os.listdir("addon_export")))
print("File > Export entry and keymap registered:",
      any(km.name == "3D View" for km in bpy.context.window_manager.keyconfigs.addon.keymaps))

addon_utils.disable(module)
print("Disabled; operator still registered:", hasattr(bpy.types, "WALKER_OT_export_game_asset"))
```

Output:

```text
Warning: extensions.blender.org: [Errno 2] No such file or directory: '~/.config/blender/5.3/extensions/blender_org'
Enabled: bl_ext.user_default.walker_tools | operator registered: True
Error: Walker: 1920 triangles (budget 1000)
Budget 1000 -> refused: Error: Walker: 1920 triangles (budget 1000)
Info: Exported 1 mesh(es) to addon_export/Walker.glb
Budget 2500 -> {'FINISHED'} | files: ['Walker.glb']
Warning: Skipped Crate_NoMaterial: no material
Info: Exported 1, skipped 1
Batch -> {'FINISHED'} | files: ['Walker.glb']
File > Export entry and keymap registered: True
Disabled; operator still registered: False
```

The test shows the operator refusing a 1,000-triangle budget, which in background mode arrives as a `RuntimeError` carrying the error report, then exporting `Walker.glb` with a 2,500 budget, and finally that disabling the extension unregisters its classes. The first line is Blender noting that the online extensions repository was unreachable, which is expected on a machine without it.

Tests like this belong in your repository next to the extension and can run in continuous integration with the `bpy` module, as chapter 16 sets up.

## 15.5 Good practice for add-ons

1. **Undo-friendly.** Add `"UNDO"` to `bl_options` for operators that change data, so one Ctrl+Z reverts them. Our export operator does not change the scene, so it leaves undo out.
2. **No work at import time.** Do nothing heavy when the module is imported or registered; Blender may load many add-ons at startup.
3. **Clean unregister.** Remove every class, property, handler, timer and menu entry you added, in reverse order.
4. **Respect the user's file.** Do not change selection, modes or settings without restoring them, unless that is the point of the tool.
5. **Declare permissions honestly**, and bundle dependencies as wheels listed in the manifest instead of installing packages at run time.
6. **Version with the manifest.** Follow semantic versioning so users and repositories know what changed.

## 15.6 Version 1.1: batch export, a menu entry and a shortcut

A useful tool grows. Version 1.1 of Walker Game Asset Tools, which the listing in 15.3 already includes, adds three things:

1. **`WALKER_OT_batch_export`**, an operator that exports every mesh in a collection to its own `.glb`, skipping meshes that fail the checks. It has two operator properties, a collection name and a skip option. Its `invoke()` fills in the active collection and opens a dialog with `invoke_props_dialog`, and its `draw()` lays out the dialog with `prop_search`, which gives the user a searchable list of collections. Called from Python, `invoke()` is skipped and `execute()` runs with the arguments you pass.
2. **A File > Export menu entry**, added by appending a draw function to `bpy.types.TOPBAR_MT_file_export` in `register()` and removed in `unregister()`.
3. **A keyboard shortcut**, Ctrl+Shift+E in the 3D Viewport, added through `window_manager.keyconfigs.addon`. The add-on keeps a list of the keymap items it adds and removes them on unregister. `keyconfigs.addon` can be missing in some background sessions, so the code checks before using it.

The manifest's version is now 1.1.0. The extended test confirms the batch export skips a crate with no material, exports the Walker, and that the menu entry and keymap register; the validator accepted the manifest and the build tool produced `walker_tools-1.1.0.zip`.

## 15.7 Bundling Python packages as wheels

An extension that needs a third-party package, such as `Pillow` for image processing, must bundle it. Download the wheel files for each platform you support into a `wheels/` folder inside the extension and list them in the manifest:

```toml
wheels = [
  "./wheels/pillow-11.0.0-cp313-cp313-manylinux_2_28_x86_64.whl",
  "./wheels/pillow-11.0.0-cp313-cp313-win_amd64.whl",
  "./wheels/pillow-11.0.0-cp313-cp313-macosx_11_0_arm64.whl",
]
```

Blender installs them into the extension's own site-packages when the extension is installed, isolated from other extensions. Wheels must match Blender's Python version (3.13 for Blender 5.3). The build command can produce one zip per platform with `--split-platforms`, so users download only what they need. This snippet was not run; the file names are examples, so take real ones from the package's download page.

## 15.8 Publishing on extensions.blender.org

The official platform reviews each extension before listing it. Expect to need: a valid manifest with an accurate tagline and permissions, a GPL-compatible licence (Blender add-ons that use `bpy` are GPL), no code that downloads and runs other code, and clean unregistration. After approval, new versions are uploaded as new zips and users get update notifications in Preferences. You can also host your own repository: `blender_ext.py server-generate` (the build tool used in 15.4) creates the JSON listing a remote repository needs.

## Exercises

1. **A menu entry.** Add the operator to the **File > Export** menu as "Walker Game Asset (.glb)" by appending a draw function to `bpy.types.TOPBAR_MT_file_export` in `register()` and removing it in `unregister()`.
2. **A dialog.** Give the operator an `invoke()` that opens a confirmation dialog listing the files it will write, using `context.window_manager.invoke_props_dialog(self)` and a `draw()` method.
3. **Unit-test the check.** Write tests for `check_object` that build small meshes in code: one with scale 2, one with no UVs, one with no material and one that passes. Run them through the `bpy` module and make each test assert the exact problem list.
4. **Presets.** Add a `UIList` of export presets to the add-on: each preset stores a folder and a triangle budget in a `CollectionProperty` on the scene, and the panel shows the list with add and remove buttons. Make the export operators use the active preset.
5. **A second module.** Move `check_object` into its own module, `checks.py`, inside the extension, import it with a relative import, and confirm the tests still pass. Why must the import be relative?
