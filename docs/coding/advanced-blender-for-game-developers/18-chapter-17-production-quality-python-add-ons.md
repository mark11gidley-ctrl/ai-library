# Chapter 17: Production-quality Python add-ons


Book one, chapter 15, built a one-file extension with an operator, a panel, preferences and a test. That is enough for a personal tool. A tool that a team depends on every day needs more: data that survives being saved in hundreds of files and upgraded across versions, a user interface that scales from two settings to twenty, operators that undo cleanly and fail politely, handlers that do not leak, and tests that run on every commit against the Blender versions the studio uses.

This chapter builds **Outpost Tools 2.1**, the Scrapyard Outpost team's add-on. It validates assets, keeps a list of export targets (Godot, Unity, Unreal, web) per scene, nudges kit pieces along the 0.5 m grid with a modal operator, draws each selected piece's grid footprint in the viewport, migrates data saved by version 1, and ships with a 16-test suite that runs headless. Chapter 18 grows its validation rules into a full framework; here the focus is the add-on's architecture.

## 17.1 From script to product

| Concern | Personal script | Team add-on |
| --- | --- | --- |
| Layout | One file | A package of small modules with one job each |
| Settings | Globals or constants | PropertyGroups stored in the file, preferences stored per user |
| Errors | A traceback in the console | Reports the user sees, logged details, no half-done changes |
| Undo | Whatever happens | Every data change is one undo step; read-only tools add none |
| Lifetime | Run once | Registered for hours; handlers, timers and draw callbacks must not leak |
| Data over time | Not a concern | Files saved by version 1 must open correctly in version 3 |
| Testing | Try it and see | Unit tests headless, on every supported Blender version |
| Distribution | Copy a file | A validated extension zip with honest permissions |

The rest of the chapter takes each row in turn. A rule worth stating up front: keep logic out of classes that Blender owns. Functions that check a mesh, compute a footprint or migrate data take plain arguments and return plain values. Operators and panels are thin wrappers around them. That one habit is what makes 16 tests possible without a window.

## 17.2 Package layout

```text
outpost_tools/
├── blender_manifest.toml   id, version, permissions, build excludes
├── __init__.py             register/unregister, handlers, timer, keymap
├── props.py                PropertyGroups and DATA_VERSION
├── versioning.py           data migrations, idempotent
├── checks.py               pure asset checks (no bpy.types classes)
├── operators.py            list editing, validate, export, modal nudge
├── ui.py                   UIList, panel and two sub-panels
├── overlay.py              footprint geometry and a gpu draw handler
├── prefs.py                AddonPreferences
├── log.py                  the add-on's logger
└── tests/
    └── test_outpost_tools.py   unittest suite, excluded from the package
```

Each module exposes a `CLASSES` tuple if it defines Blender classes. `__init__.py` concatenates them in dependency order. As book one explained, an extension is installed under a generated name such as `bl_ext.user_default.outpost_tools`, so modules import each other relatively (`from . import checks`) and use `__package__` wherever Blender needs the add-on's name.

## 17.3 Registration

```python
# file: outpost_tools/__init__.py
"""Outpost Tools: validation, export targets and grid helpers for Scrapyard Outpost."""
import bpy
from bpy.app.handlers import persistent

from . import operators, overlay, prefs, props, ui, versioning
from .log import log

# Registration order matters: property groups before the classes that point at
# them, operators before the panels and lists that show them.
_register, _unregister = bpy.utils.register_classes_factory(
    props.CLASSES + prefs.CLASSES + operators.CLASSES + ui.CLASSES)
_keymaps = []
_started = False


@persistent                      # without this, Blender drops the handler on file load
def _on_load(_dummy):
    versioning.migrate_all(bpy.data.scenes)


@persistent
def _on_save(_dummy):
    # Migrate before saving, so a file is never stamped with a version whose
    # layout it does not have.
    versioning.migrate_all(bpy.data.scenes)


def _deferred_start():
    """Runs once from a timer, after Blender has finished starting up."""
    global _started
    _started = True
    overlay.enable()            # does nothing in background mode
    return None                  # returning None unregisters the timer


def _add_keymap():
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is None:               # can be missing in some background sessions
        return
    km = kc.keymaps.new(name="3D View", space_type='VIEW_3D')
    kmi = km.keymap_items.new("outpost.grid_nudge", 'G', 'PRESS', ctrl=True, alt=True)
    _keymaps.append((km, kmi))


def register():
    _register()
    props.attach()
    bpy.app.handlers.load_post.append(_on_load)
    bpy.app.handlers.save_pre.append(_on_save)
    _add_keymap()
    if not bpy.app.timers.is_registered(_deferred_start):
        # persistent=True: a plain timer is dropped when a file loads, so a
        # file opened from the command line would cancel it before it fired.
        bpy.app.timers.register(_deferred_start, first_interval=0.1, persistent=True)
    log.info("registered")


def unregister():
    # Reverse order of register(); leave nothing behind.
    if bpy.app.timers.is_registered(_deferred_start):
        bpy.app.timers.unregister(_deferred_start)
    overlay.disable()
    for km, kmi in _keymaps:
        km.keymap_items.remove(kmi)
    _keymaps.clear()
    for lst, fn in ((bpy.app.handlers.load_post, _on_load),
                    (bpy.app.handlers.save_pre, _on_save)):
        if fn in lst:
            lst.remove(fn)
    props.detach()
    _unregister()
    log.info("unregistered")
```

`bpy.utils.register_classes_factory(classes)` returns a `register` and `unregister` pair that register the classes in order and unregister them in reverse. Order matters in two places. A PropertyGroup must be registered before any class or `PointerProperty` that refers to it, so `props.CLASSES` comes first and `props.attach()` runs after registration. Panels and lists can be registered in any order relative to operators, but keeping operators before the UI that shows them makes errors easier to read.

Everything `register()` adds, `unregister()` removes, in reverse order: the timer, the draw handler, keymap items, app handlers, the scene property, and finally the classes. The test runner later checks that disabling the add-on leaves no `OUTPOST_` class, no `Scene.outpost` property and no `load_post` handler behind. A leak here shows up as duplicate handlers firing twice after a user disables and re-enables the add-on, a bug that is very hard to diagnose from a bug report.

## 17.4 Data: PropertyGroups and collections

```python
# file: outpost_tools/props.py
"""Data the add-on stores in .blend files. Changing it needs a migration (versioning.py)."""
import bpy
from bpy.props import (BoolProperty, CollectionProperty, EnumProperty, IntProperty,
                       StringProperty)
from bpy.types import PropertyGroup

PROFILES = [
    ("GODOT", "Godot glTF", "Binary glTF, Y-up, +Z forward as Godot expects"),
    ("UNITY", "Unity FBX", "FBX with Unity-friendly axes and scale"),
    ("UNREAL", "Unreal FBX", "FBX with UCX_ collision meshes kept"),
    ("WEB", "Web GLB", "Compact GLB for three.js and web viewers"),
]

DATA_VERSION = 2          # bump when the stored layout changes; see versioning.py


class OUTPOST_PG_target(PropertyGroup):
    """One export destination: a profile and a folder."""
    name: StringProperty(name="Name", default="Target")
    enabled: BoolProperty(name="Enabled", default=True)
    profile: EnumProperty(name="Profile", items=PROFILES, default="GODOT")
    folder: StringProperty(name="Folder", subtype='DIR_PATH', default="//export/",
                          options={'PATH_SUPPORTS_BLEND_RELATIVE'})


class OUTPOST_PG_settings(PropertyGroup):
    targets: CollectionProperty(type=OUTPOST_PG_target)
    active_target: IntProperty(name="Active target", default=0)
    triangle_budget: IntProperty(name="Triangle budget", default=5000, min=12)
    grid_step: bpy.props.FloatProperty(name="Grid step", default=0.5, min=0.01,
                                       unit='LENGTH')
    data_version: IntProperty(name="Data version", default=0,
                              description="Layout version of this file's add-on data")
    legacy_folder: StringProperty(name="Legacy folder", default="",
                                  description="Version 1 stored one export folder here")


CLASSES = (OUTPOST_PG_target, OUTPOST_PG_settings)


def attach():
    bpy.types.Scene.outpost = bpy.props.PointerProperty(type=OUTPOST_PG_settings)


def detach():
    del bpy.types.Scene.outpost
```

Three design decisions are visible here.

1. **A collection of targets, not fixed fields.** `CollectionProperty(type=OUTPOST_PG_target)` lets a scene hold any number of export targets. The `active_target` integer is what a UIList needs to track the selected row.
2. **A data version.** `data_version` records which layout a file's data uses, and `DATA_VERSION` is the layout this code writes. Without it, version 2 of the add-on cannot tell a version 1 file from a new one. Section 17.10 uses it.
3. **Blend-relative paths are opt-in.** The first run of the tests printed *RuntimeWarning: OUTPOST_PG_target.folder: does not support blend relative "//" prefix* when a `//export/` path was stored. In Blender 5.x a path property must declare `options={'PATH_SUPPORTS_BLEND_RELATIVE'}` to accept the `//` prefix. The other path-related flag is `OUTPUT_PATH`. Those identifiers came from the error message for an invalid option, which lists every valid one: `READ_ONLY`, `HIDDEN`, `SKIP_SAVE`, `SKIP_PRESET`, `ANIMATABLE`, `LIBRARY_EDITABLE`, `PROPORTIONAL`, `TEXTEDIT_UPDATE`, `OUTPUT_PATH`, `PATH_SUPPORTS_BLEND_RELATIVE` and `SUPPORTS_TEMPLATES`.

Where data lives matters. Settings on `Scene` travel with the file and are shared by everyone who opens it: export targets and budgets belong there. Settings that belong to a person, such as whether to show the overlay, belong in `AddonPreferences`. Settings that belong to one run of one operator are operator properties.

## 17.5 Lists and panels

```python
# file: outpost_tools/ui.py
"""Sidebar panels with sub-panels, and the UIList that edits export targets."""
from bpy.types import Panel, UIList

from . import checks


class OUTPOST_UL_targets(UIList):
    """One row per export target: enabled toggle, editable name, profile."""

    def draw_item(self, context, layout, data, item, icon, active_data, active_prop, index):
        row = layout.row(align=True)
        row.prop(item, "enabled", text="")
        row.prop(item, "name", text="", emboss=False)
        row.label(text=item.profile.title())

    def filter_items(self, context, data, propname):
        # Default name filtering, plus disabled targets sorted to the bottom.
        items = getattr(data, propname)
        flags = [self.bitflag_filter_item] * len(items)
        if self.filter_name:
            flags = [self.bitflag_filter_item if self.filter_name.lower() in t.name.lower()
                     else 0 for t in items]
        order = sorted(range(len(items)), key=lambda i: (not items[i].enabled, i))
        return flags, [order.index(i) for i in range(len(items))]


class OutpostPanel:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Outpost"


class OUTPOST_PT_main(OutpostPanel, Panel):
    bl_label = "Outpost Tools"

    def draw(self, context):
        st = context.scene.outpost
        col = self.layout.column(align=True)
        col.prop(st, "triangle_budget")
        col.prop(st, "grid_step")


class OUTPOST_PT_validate(OutpostPanel, Panel):
    bl_label = "Validation"
    bl_parent_id = "OUTPOST_PT_main"          # a sub-panel, collapsible on its own

    def draw(self, context):
        layout = self.layout
        layout.operator("outpost.validate", icon='CHECKMARK')
        budget = context.scene.outpost.triangle_budget
        for ob in [o for o in context.selected_objects if o.type == 'MESH'][:8]:
            issues = checks.check_object(ob, budget)
            icon = 'ERROR' if any(s == 'ERROR' for s, _ in issues) else \
                'INFO' if issues else 'CHECKMARK'
            layout.label(text=f"{ob.name}: {len(issues)} issue(s)", icon=icon)


class OUTPOST_PT_export(OutpostPanel, Panel):
    bl_label = "Export Targets"
    bl_parent_id = "OUTPOST_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        st = context.scene.outpost
        row = self.layout.row()
        row.template_list("OUTPOST_UL_targets", "", st, "targets", st, "active_target", rows=3)
        col = row.column(align=True)
        col.operator("outpost.target_add", icon='ADD', text="")
        col.operator("outpost.target_remove", icon='REMOVE', text="")
        col.separator()
        col.operator("outpost.target_move", icon='TRIA_UP', text="").direction = 'UP'
        col.operator("outpost.target_move", icon='TRIA_DOWN', text="").direction = 'DOWN'
        if 0 <= st.active_target < len(st.targets):
            t = st.targets[st.active_target]
            box = self.layout.box()
            box.prop(t, "profile")
            box.prop(t, "folder")
        self.layout.operator("outpost.export", icon='EXPORT')


CLASSES = (OUTPOST_UL_targets, OUTPOST_PT_main, OUTPOST_PT_validate, OUTPOST_PT_export)
```

A `UIList` draws one row per item in a collection. `draw_item()` lays out the row; `filter_items()` returns two lists, one flag per item (`self.bitflag_filter_item` to show it, 0 to hide it) and a new order. Here enabled targets sort above disabled ones and the built-in name filter still works. `template_list()` in the panel connects the list class to the data: the collection (`st, "targets"`) and the active index (`st, "active_target"`).

Sub-panels use `bl_parent_id` with the parent's class name. Each sub-panel collapses independently, and `bl_options = {'DEFAULT_CLOSED'}` starts the Export Targets panel closed so the sidebar stays short. A mixin class (`OutpostPanel`) holds the space, region and category once, so all three panels land on the same **Outpost** tab.

The Validation sub-panel runs the checks live in `draw()`. That is fine for eight objects and a few cheap checks, which is why the code slices the selection to eight. Never run anything expensive in `draw()`: it runs on every redraw, many times a second while the mouse moves.

## 17.6 Operators: poll, invoke, execute, modal

```python
# file: outpost_tools/operators.py
"""Operators: list editing, validation, export and a modal grid nudge."""
import os
import bpy
from bpy.props import EnumProperty, IntProperty
from bpy.types import Operator

from . import checks
from .log import log


# ------------------------------------------------------------ target list ops
class OUTPOST_OT_target_add(Operator):
    """Add an export target"""
    bl_idname = "outpost.target_add"
    bl_label = "Add Export Target"
    bl_options = {'REGISTER', 'UNDO'}        # changes file data, so it must be undoable

    def execute(self, context):
        st = context.scene.outpost
        t = st.targets.add()
        t.name = f"Target {len(st.targets)}"
        st.active_target = len(st.targets) - 1
        return {'FINISHED'}


class OUTPOST_OT_target_remove(Operator):
    """Remove the active export target"""
    bl_idname = "outpost.target_remove"
    bl_label = "Remove Export Target"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        st = context.scene.outpost
        return 0 <= st.active_target < len(st.targets)

    def execute(self, context):
        st = context.scene.outpost
        st.targets.remove(st.active_target)
        st.active_target = min(st.active_target, len(st.targets) - 1)
        return {'FINISHED'}


class OUTPOST_OT_target_move(Operator):
    """Move the active export target up or down"""
    bl_idname = "outpost.target_move"
    bl_label = "Move Export Target"
    bl_options = {'REGISTER', 'UNDO'}
    direction: EnumProperty(items=[("UP", "Up", ""), ("DOWN", "Down", "")])

    @classmethod
    def poll(cls, context):
        return len(context.scene.outpost.targets) > 1

    def execute(self, context):
        st = context.scene.outpost
        new = st.active_target + (-1 if self.direction == "UP" else 1)
        if not 0 <= new < len(st.targets):
            return {'CANCELLED'}
        st.targets.move(st.active_target, new)
        st.active_target = new
        return {'FINISHED'}


# ------------------------------------------------------------------ validate
class OUTPOST_OT_validate(Operator):
    """Check the selected meshes against the Outpost rules"""
    bl_idname = "outpost.validate"
    bl_label = "Validate Selection"
    bl_options = {'REGISTER'}                # reads only: no undo step needed

    @classmethod
    def poll(cls, context):
        if not any(o.type == 'MESH' for o in context.selected_objects):
            cls.poll_message_set("Select at least one mesh")
            return False
        return True

    def execute(self, context):
        budget = context.scene.outpost.triangle_budget
        errors = warnings = 0
        for ob in (o for o in context.selected_objects if o.type == 'MESH'):
            for severity, msg in checks.check_object(ob, budget):
                self.report({severity}, f"{ob.name}: {msg}")
                errors += severity == 'ERROR'
                warnings += severity == 'WARNING'
        self.report({'INFO'}, f"Validation: {errors} errors, {warnings} warnings")
        log.info("validated selection: %d errors, %d warnings", errors, warnings)
        return {'FINISHED'} if not errors else {'CANCELLED'}


# -------------------------------------------------------------------- export
def _export(profile, path, context):
    if profile in {"GODOT", "WEB"}:
        bpy.ops.export_scene.gltf(filepath=path + ".glb", export_format='GLB',
                                  use_selection=True, export_apply=True)
        return path + ".glb"
    bpy.ops.export_scene.fbx(filepath=path + ".fbx", use_selection=True,
                             apply_scale_options='FBX_SCALE_ALL',
                             axis_forward='-Z', axis_up='Y', add_leaf_bones=False)
    return path + ".fbx"


class OUTPOST_OT_export(Operator):
    """Validate the selection, then export it to every enabled target"""
    bl_idname = "outpost.export"
    bl_label = "Export to Targets"
    bl_options = {'REGISTER'}

    @classmethod
    def poll(cls, context):
        st = context.scene.outpost
        if not any(t.enabled for t in st.targets):
            cls.poll_message_set("Add and enable an export target")
            return False
        return bool(context.selected_objects)

    def invoke(self, context, event):
        # From the UI: ask first, because export overwrites files on disk.
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        st = context.scene.outpost
        meshes = [o for o in context.selected_objects if o.type == 'MESH']
        bad = [(o.name, m) for o in meshes for sev, m in checks.check_object(
            o, st.triangle_budget) if sev == 'ERROR']
        for name, msg in bad:
            self.report({'ERROR'}, f"{name}: {msg}")
        if bad:
            return {'CANCELLED'}
        stem = bpy.path.clean_name(meshes[0].name if meshes else "asset")
        written = []
        for t in (t for t in st.targets if t.enabled):
            folder = bpy.path.abspath(t.folder)
            try:
                os.makedirs(folder, exist_ok=True)
                written.append(_export(t.profile, os.path.join(folder, stem), context))
            except (OSError, RuntimeError) as err:   # one bad target must not stop the rest
                self.report({'WARNING'}, f"{t.name}: {err}")
                log.exception("export to %s failed", t.name)
        self.report({'INFO'}, f"Wrote {len(written)} file(s)")
        return {'FINISHED'} if written else {'CANCELLED'}


# ------------------------------------------------------------ modal nudge
class NudgeState:
    """The modal operator's logic, kept free of bpy.types so tests can drive it."""
    KEYS = {"RIGHT_ARROW": (1, 0), "LEFT_ARROW": (-1, 0),
            "UP_ARROW": (0, 1), "DOWN_ARROW": (0, -1)}

    def __init__(self, objects, step):
        self.objects, self.step = list(objects), step
        self.start = {o.name: o.location.copy() for o in self.objects}
        self.moves = 0

    def handle(self, event_type, value):
        """Return 'RUNNING', 'FINISHED' or 'CANCELLED' like a modal() would."""
        if value != 'PRESS':
            return 'RUNNING'
        if event_type in self.KEYS:
            dx, dy = self.KEYS[event_type]
            for o in self.objects:
                o.location.x += dx * self.step
                o.location.y += dy * self.step
            self.moves += 1
            return 'RUNNING'
        if event_type in {'RET', 'NUMPAD_ENTER', 'LEFTMOUSE'}:
            return 'FINISHED'
        if event_type in {'ESC', 'RIGHTMOUSE'}:
            for o in self.objects:                  # put everything back
                o.location = self.start[o.name]
            return 'CANCELLED'
        return 'RUNNING'


class OUTPOST_OT_grid_nudge(Operator):
    """Move the selection in grid steps with the arrow keys; Enter confirms, Esc cancels"""
    bl_idname = "outpost.grid_nudge"
    bl_label = "Grid Nudge"
    bl_options = {'REGISTER', 'UNDO', 'BLOCKING'}

    @classmethod
    def poll(cls, context):
        return context.area is not None and context.area.type == 'VIEW_3D' \
            and bool(context.selected_objects)

    def invoke(self, context, event):
        self.state = NudgeState(context.selected_objects, context.scene.outpost.grid_step)
        context.window_manager.modal_handler_add(self)
        context.area.header_text_set("Grid Nudge: arrows move, Enter confirms, Esc cancels")
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        result = self.state.handle(event.type, event.value)
        if result == 'RUNNING':
            return {'RUNNING_MODAL'}
        context.area.header_text_set(None)
        return {result}


CLASSES = (OUTPOST_OT_target_add, OUTPOST_OT_target_remove, OUTPOST_OT_target_move,
           OUTPOST_OT_validate, OUTPOST_OT_export, OUTPOST_OT_grid_nudge)
```

**poll.** A class method that says whether the operator can run in the current context. When it returns False the button grays out, and `poll_message_set()` supplies the tooltip that says why: "Select at least one mesh" is far better than a silently gray button. Keep `poll()` cheap, for the same reason as `draw()`.

**invoke and execute.** Called from the UI, Blender runs `invoke()`, which may open a dialog; called from Python, `execute()` runs directly. The export operator uses `window_manager.invoke_confirm(self, event)` to ask before overwriting files, while scripts and tests call `bpy.ops.outpost.export('EXEC_DEFAULT')` and skip the question.

**modal.** A modal operator keeps running and receives events until it returns `FINISHED` or `CANCELLED`. The grid nudge registers itself with `modal_handler_add()`, shows instructions with `area.header_text_set()`, moves the selection one grid step per arrow key press, and puts everything back on **Esc** or right click. The logic lives in a plain `NudgeState` class, because a real modal operator cannot be driven without a window and an event queue; the tests feed `NudgeState` fake key presses instead.

**bl_options.** `'UNDO'` makes the operator push one undo step after it finishes. Operators that change file data (adding, removing and moving targets, nudging) have it; validation and export, which only read the scene, do not, because an undo step that changes nothing is clutter the user has to step through. A test enforces this rule. `'BLOCKING'` on the modal operator keeps other tools from grabbing the cursor while it runs.

**Reports and error handling.** `self.report({'ERROR'}, msg)` shows a message in the status bar and info log. In background mode an `ERROR` report also raises `RuntimeError` when the operator returns, which is how tests assert failures. The export operator follows a pattern worth copying: check everything first and refuse with every problem listed; then do the work, catching `OSError` and `RuntimeError` per target so one unwritable folder does not stop the other targets; then report a summary. Catch specific exceptions. A bare `except:` would also swallow `KeyboardInterrupt` and hide bugs.

## 17.7 Preferences and logging

```python
# file: outpost_tools/prefs.py
"""Add-on preferences: saved with the user's preferences, not in .blend files."""
import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import AddonPreferences

from .log import set_level


def _on_log_level(self, context):
    set_level(self.log_level)


class OUTPOST_AP_prefs(AddonPreferences):
    bl_idname = __package__                  # extensions: the package name, always

    default_folder: StringProperty(name="Default export folder", subtype='DIR_PATH',
                                   default="//export/",
                                   options={'PATH_SUPPORTS_BLEND_RELATIVE'})
    show_overlay: BoolProperty(name="Show grid footprint overlay", default=True)
    log_level: EnumProperty(name="Log level", default='WARNING', update=_on_log_level,
                            items=[(n, n.title(), "") for n in
                                   ("DEBUG", "INFO", "WARNING", "ERROR")])

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "default_folder")
        col.prop(self, "show_overlay")
        col.prop(self, "log_level")


CLASSES = (OUTPOST_AP_prefs,)
```
```python
# file: outpost_tools/log.py
"""One logger for the whole add-on, named after the package.

Blender's own log goes to the terminal; a module logger lets users raise or
lower the add-on's verbosity from its preferences without touching anything else.
"""
import logging

log = logging.getLogger(__package__ or "outpost_tools")
if not log.handlers:                      # survive reloads without doubling output
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("[outpost] %(levelname)s %(message)s"))
    log.addHandler(_h)
    log.propagate = False
log.setLevel(logging.WARNING)


def set_level(name):
    log.setLevel(getattr(logging, name, logging.WARNING))
```

The preferences class must use `bl_idname = __package__`. The log level preference has an `update` callback that sets the logger's level immediately; a test sets it to `DEBUG` and checks the logger.

Why a logger rather than `print()`? Reports are for the user and must be short. Logs are for you, reading a bug report: which file, which target, the full traceback (`log.exception()` records it). A logger named after the package can be made verbose for one user without touching anyone else's console, and `propagate = False` with a guard on `log.handlers` keeps it from printing every line twice after the add-on is reloaded.

## 17.8 Keymaps, timers and app handlers

**Keymaps.** Add-ons add keymap items to `window_manager.keyconfigs.addon`, keep the `(keymap, item)` pairs, and remove exactly those on unregister. Never edit the user's own keyconfig. Outpost Tools binds **Ctrl+Alt+G** in the 3D Viewport to the grid nudge. Book one noted that `keyconfigs.addon` can be missing in some background sessions; in the `bpy` module 5.3.1 it existed, but the check costs one line.

**App handlers.** Functions in `bpy.app.handlers.load_post`, `save_pre`, `depsgraph_update_post` and the others run on those events. A handler must be decorated with `@persistent` or Blender removes it when a new file is loaded, which in practice means the handler silently stops working the first time the user opens a file. Keep handlers fast, especially `depsgraph_update_post`, which runs on every change.

**Timers.** `bpy.app.timers.register(fn, first_interval=..., persistent=...)` calls `fn` later on the main thread; returning a number reschedules it and returning `None` stops it. Timers are the safe way to do work after start-up or to poll a background thread, because the Blender API must only be touched from the main thread. The tests found a trap: without `persistent=True` a timer is dropped when a file loads, so in the test suite, which loads a fresh file per test, the start-up timer vanished before it ran. A start-up timer that should survive a file given on the command line needs `persistent=True`. Note also that in background mode timers fire only while Blender's event loop runs, which the `bpy` module does not do between your calls, so never rely on a timer for work a headless pipeline needs.

## 17.9 Viewport overlays with the gpu module

```python
# file: outpost_tools/overlay.py
"""A viewport overlay: the grid footprint of each selected object.

The geometry is computed by a pure function (footprint_lines) that tests can call
headless. Only the drawing needs a GPU, so the draw handler is added only when
Blender has a window; in background mode it is skipped.
"""
import math
import bpy

_handle = None


def footprint_lines(ob, step):
    """World-space line segments outlining the grid cells the object covers on Z=0."""
    xs = [(ob.matrix_world @ v.co).x for v in ob.data.vertices]
    ys = [(ob.matrix_world @ v.co).y for v in ob.data.vertices]
    x0, x1 = math.floor(min(xs) / step) * step, math.ceil(max(xs) / step) * step
    y0, y1 = math.floor(min(ys) / step) * step, math.ceil(max(ys) / step) * step
    corners = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    lines = []
    for i in range(4):                     # LINES primitive: pairs of points
        lines += [corners[i], corners[(i + 1) % 4]]
    return lines, (round((x1 - x0) / step), round((y1 - y0) / step))


def _draw():
    import gpu
    from gpu_extras.batch import batch_for_shader
    ctx = bpy.context
    prefs = ctx.preferences.addons[__package__].preferences
    if not prefs.show_overlay or ctx.scene is None:
        return
    coords = []
    for ob in ctx.selected_objects:
        if ob.type == 'MESH' and len(ob.data.vertices):
            coords += footprint_lines(ob, ctx.scene.outpost.grid_step)[0]
    if not coords:
        return
    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    batch = batch_for_shader(shader, 'LINES', {"pos": coords})
    gpu.state.line_width_set(2.0)
    gpu.state.blend_set('ALPHA')
    shader.uniform_float("color", (1.0, 0.6, 0.1, 0.8))
    batch.draw(shader)
    gpu.state.blend_set('NONE')
    gpu.state.line_width_set(1.0)


def enable():
    global _handle
    if bpy.app.background or _handle is not None:
        return False
    _handle = bpy.types.SpaceView3D.draw_handler_add(_draw, (), 'WINDOW', 'POST_VIEW')
    return True


def disable():
    global _handle
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        _handle = None
```

In Blender 5.x the old `bgl` module is gone (importing it fails); viewport drawing uses the `gpu` module and `gpu_extras.batch.batch_for_shader()`. The draw callback is added with `SpaceView3D.draw_handler_add(fn, args, 'WINDOW', 'POST_VIEW')`, which draws in 3D world space after the scene (`POST_PIXEL` draws in 2D screen space, for text and HUDs). The callback builds a batch of `LINES` from the footprint corners with the built-in `UNIFORM_COLOR` shader, enables alpha blending, draws, and restores the state it changed.

The drawing could not be tested here. In the `bpy` module without a display, `gpu.shader.from_builtin()` raised *SystemError: GPU functions for drawing requires the gpu module to be initialized. See gpu.init*, and calling `gpu.init()` failed because the machine had no `libEGL.so.1` (the Vulkan backend could not start either), which ended the process. That is why `overlay.enable()` returns early when `bpy.app.background` is true, and why the geometry lives in `footprint_lines()`, which the tests check: a 1 m crate centered at (0.2, 0.1) covers 3 by 3 half-meter cells. Test the part you can test, and keep the untestable part small.

## 17.10 Versioning and data migrations

```python
# file: outpost_tools/versioning.py
"""Upgrade add-on data saved by older versions. Runs on file load and before saving.

Version 1 (add-on 1.x) had one export folder in `legacy_folder` and no targets.
Version 2 (add-on 2.x) has a list of targets. The migration is idempotent:
running it twice changes nothing, which matters because load_post and save_pre
can both run it on the same data.
"""
from .log import log
from .props import DATA_VERSION


def migrate_settings(st):
    """Bring one scene's settings to DATA_VERSION. Returns a list of steps done."""
    done = []
    if st.data_version < 1:                 # data from before versioning existed
        st.data_version = 1
        done.append("0->1: stamped")
    if st.data_version < 2:
        if st.legacy_folder and not len(st.targets):
            t = st.targets.add()
            t.name, t.profile, t.folder = "Godot", "GODOT", st.legacy_folder
            st.legacy_folder = ""
            done.append("1->2: legacy folder became a Godot target")
        st.data_version = 2
    if st.data_version > DATA_VERSION:
        log.warning("file was saved by a newer Outpost Tools (data %d > %d)",
                    st.data_version, DATA_VERSION)
    return done


def migrate_all(scenes):
    report = {}
    for sc in scenes:
        steps = migrate_settings(sc.outpost)
        if steps:
            report[sc.name] = steps
            log.info("migrated %s: %s", sc.name, steps)
    return report
```

Outpost Tools 1.x stored one export folder in a string property. Version 2 stores a list of targets. Every file saved by 1.x must open correctly in 2.x, and nobody should have to run a conversion script by hand.

The pattern:

1. Store a **data version** in the file, next to the add-on's data.
2. Write one migration step per version increase, each guarded by `if st.data_version < N`. A file at version 0 runs every step; a file at version 2 runs none.
3. Make every step **idempotent**: running it twice must not create a second target. The test calls the migration twice and checks that the second call does nothing.
4. Run migrations on `load_post` (opening old files) and `save_pre` (so a file is never stamped with a version whose layout it does not have). The first draft of `_on_save` simply stamped `DATA_VERSION`, which would have marked unmigrated data as migrated; writing the load test exposed it.
5. Warn, do not crash, when a file comes from a **newer** version of the add-on.

Never rename or delete a registered property in place; files saved earlier still hold its value. Add the new property, migrate the old value into it, and keep the old one (hidden, as `legacy_folder` is in spirit) until no supported file can contain it.

## 17.11 Testing headless

The tests live in the add-on's repository and run inside Blender, through the `bpy` module or `blender -b --python`. The runner installs the extension into the local `user_default` repository exactly as a user would, enables it, discovers the tests with `unittest`, then disables the add-on and looks for leftovers.

```python
# file: outpost_tools/tests/test_outpost_tools.py
"""Unit tests for Outpost Tools, run inside Blender (or the bpy module) headless.

The runner enables the extension first and passes its module name in OUTPOST_MODULE.
"""
import os
import sys
import tempfile
import unittest
import bpy
import bmesh

PKG = sys.modules[os.environ.get("OUTPOST_MODULE", "bl_ext.user_default.outpost_tools")]
checks, operators, overlay = PKG.checks, PKG.operators, PKG.overlay
versioning, props = PKG.versioning, PKG.props


def make_box(name, size=1.0, uv=True, material=True, loc=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if uv:
        me.uv_layers.new(name="UVMap")
    if material:
        me.materials.append(bpy.data.materials.new("M_" + name))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def select_only(*obs):
    # Select the objects themselves: a freshly linked object may not be in
    # view_layer.objects yet, so looping over the view layer can miss it.
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0] if obs else None


class FreshFile(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_homefile(use_empty=True)   # keeps add-ons, empties the scene
        self.st = bpy.context.scene.outpost
        self.tmp = tempfile.mkdtemp(prefix="outpost_")


class TestRegistration(FreshFile):
    def test_classes_and_properties(self):
        self.assertTrue(hasattr(bpy.types, "OUTPOST_OT_export"))
        self.assertTrue(hasattr(bpy.types, "OUTPOST_UL_targets"))
        self.assertEqual(self.st.triangle_budget, 5000)

    def test_operators_that_edit_data_are_undoable(self):
        for cls in operators.CLASSES:
            edits = cls.bl_idname.startswith("outpost.target") or "grid" in cls.bl_idname
            self.assertEqual('UNDO' in cls.bl_options, edits, cls.bl_idname)

    def test_keymap(self):
        kc = bpy.context.window_manager.keyconfigs.addon
        items = [k.idname for km in kc.keymaps for k in km.keymap_items]
        self.assertIn("outpost.grid_nudge", items)

    def test_handlers_and_timer(self):
        self.assertIn(PKG._on_load, bpy.app.handlers.load_post)
        # The start-up timer has either fired already or is still waiting.
        self.assertTrue(PKG._started or bpy.app.timers.is_registered(PKG._deferred_start))
        self.assertFalse(overlay.enable(), "no draw handler without a window")
        self.assertIsNone(overlay._handle)


class TestChecks(FreshFile):
    def test_clean_asset_passes(self):
        self.assertEqual(checks.check_object(make_box("SM_Crate"), 5000), [])

    def test_faults_are_found(self):
        ob = make_box("crate.001", uv=False, material=False)
        ob.scale = (2, 2, 2)
        found = {m for _, m in checks.check_object(ob, 10)}
        self.assertEqual(len(found), 5, found)


class TestOperators(FreshFile):
    def test_validate_reports_errors(self):
        select_only(make_box("SM_Bad", uv=False))
        with self.assertRaises(RuntimeError) as cm:   # headless: ERROR report raises
            bpy.ops.outpost.validate()
        self.assertIn("no UV map", str(cm.exception))

    def test_target_list(self):
        for _ in range(3):
            bpy.ops.outpost.target_add()
        self.assertEqual([t.name for t in self.st.targets], ["Target 1", "Target 2", "Target 3"])
        self.st.active_target = 0
        bpy.ops.outpost.target_move(direction='DOWN')
        bpy.ops.outpost.target_remove()
        self.assertEqual([t.name for t in self.st.targets], ["Target 2", "Target 3"])

    def test_export_poll_message(self):
        select_only(make_box("SM_Crate"))
        self.assertFalse(bpy.ops.outpost.export.poll())   # no targets yet

    def test_export_two_profiles(self):
        select_only(make_box("SM_Crate"))
        for name, prof in (("Godot", "GODOT"), ("Unity", "UNITY")):
            t = self.st.targets.add()
            t.name, t.profile, t.folder = name, prof, os.path.join(self.tmp, name)
        self.assertEqual(bpy.ops.outpost.export('EXEC_DEFAULT'), {'FINISHED'})
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "Godot", "SM_Crate.glb")))
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "Unity", "SM_Crate.fbx")))


class TestModalLogic(FreshFile):
    def test_nudge_and_cancel(self):
        ob = make_box("SM_Wall")
        s = operators.NudgeState([ob], 0.5)
        for key in ("RIGHT_ARROW", "RIGHT_ARROW", "UP_ARROW"):
            self.assertEqual(s.handle(key, 'PRESS'), 'RUNNING')
        self.assertEqual(tuple(ob.location), (1.0, 0.5, 0.0))
        self.assertEqual(s.handle('ESC', 'PRESS'), 'CANCELLED')
        self.assertEqual(tuple(ob.location), (0.0, 0.0, 0.0))

    def test_nudge_confirm_ignores_release(self):
        ob = make_box("SM_Wall")
        s = operators.NudgeState([ob], 0.5)
        s.handle("LEFT_ARROW", 'RELEASE')
        s.handle("LEFT_ARROW", 'PRESS')
        self.assertEqual(s.handle('RET', 'PRESS'), 'FINISHED')
        self.assertEqual(ob.location.x, -0.5)


class TestOverlayGeometry(FreshFile):
    def test_footprint(self):
        ob = make_box("SM_Crate", size=1.0, loc=(0.2, 0.1, 0.5))
        bpy.context.view_layer.update()
        lines, cells = overlay.footprint_lines(ob, 0.5)
        self.assertEqual(len(lines), 8)
        self.assertEqual(cells, (3, 3))             # -0.3..0.7 spans 3 half-metre cells


class TestVersioning(FreshFile):
    def test_migrate_is_idempotent(self):
        self.st.data_version, self.st.legacy_folder = 1, "//old_export/"
        self.assertEqual(len(versioning.migrate_settings(self.st)), 1)
        self.assertEqual(versioning.migrate_settings(self.st), [])
        self.assertEqual((self.st.data_version, self.st.targets[0].folder),
                         (2, "//old_export/"))

    def test_old_file_migrates_on_load(self):
        path = os.path.join(self.tmp, "old.blend")
        self.st.data_version, self.st.legacy_folder = 1, "//old_export/"
        bpy.app.handlers.save_pre.remove(PKG._on_save)   # save as version 1.x would have
        try:
            bpy.ops.wm.save_as_mainfile(filepath=path)
        finally:
            bpy.app.handlers.save_pre.append(PKG._on_save)
        bpy.ops.wm.open_mainfile(filepath=path)
        st = bpy.context.scene.outpost
        self.assertEqual((st.data_version, len(st.targets)), (2, 1))


class TestPreferences(FreshFile):
    def test_log_level_follows_preference(self):
        prefs = bpy.context.preferences.addons[PKG.__name__].preferences
        prefs.log_level = 'DEBUG'
        self.assertEqual(PKG.log.getEffectiveLevel(), 10)
        prefs.log_level = 'WARNING'
```

```python
# file: ch17_test_addon.py
"""Chapter 17: install Outpost Tools as an extension, run its unit tests headless,
check that unregister leaves nothing behind, then validate and build the package."""
import contextlib
import io
import os
import shutil
import subprocess
import unittest
import zipfile
import bpy
import addon_utils            # importable only after bpy
import adv_common as C

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outpost_tools")
MODULE = "bl_ext.user_default.outpost_tools"
C.reset()

# 1. Install into the local "user_default" repository and enable it, as a user would.
repo = bpy.utils.user_resource('EXTENSIONS', path="user_default", create=True)
dest = os.path.join(repo, "outpost_tools")
shutil.rmtree(dest, ignore_errors=True)
shutil.copytree(SRC, dest, ignore=shutil.ignore_patterns("__pycache__"))
bpy.ops.extensions.repo_refresh_all()
addon_utils.enable(MODULE, default_set=True)
print("Enabled:", MODULE, "| version", addon_utils.module_bl_info(sys.modules[MODULE]).get(
    "version", "from manifest"))

# 2. Run the test suite inside this Blender session.
os.environ["OUTPOST_MODULE"] = MODULE
suite = unittest.defaultTestLoader.discover(os.path.join(dest, "tests"), pattern="test_*.py")
stream, noise = io.StringIO(), io.StringIO()
with contextlib.redirect_stdout(noise):          # exporters and reports are chatty
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
for line in stream.getvalue().splitlines():
    if line.startswith("test_") or line.startswith(("FAIL", "ERROR", "Ran", "OK")):
        print(" ", line.replace(" ... ", ": ").split(" (")[0] + (
            ": " + line.rsplit(" ... ", 1)[1] if " ... " in line else ""))
for test, tb in result.failures + result.errors:
    print("  DETAIL", test.id().rsplit(".", 1)[1], tb.strip().splitlines()[-1])
print(f"Tests: {result.testsRun} run, {len(result.failures)} failures, "
      f"{len(result.errors)} errors")

# 3. Disable and look for leftovers: classes, scene property, handlers, keymaps.
pkg = sys.modules[MODULE]
on_load = pkg._on_load
addon_utils.disable(MODULE, default_set=True)
left = [n for n in dir(bpy.types) if n.startswith("OUTPOST_")]
print("After disable: classes", left, "| Scene.outpost:", hasattr(bpy.types.Scene, "outpost"),
      "| load_post handler:", on_load in bpy.app.handlers.load_post)

# 4. Validate and build with the extension tool that ships inside Blender.
tool = os.path.join(bpy.utils.system_resource('SCRIPTS'),
                    "addons_core", "bl_pkg", "cli", "blender_ext.py")
os.makedirs(C.work("dist"), exist_ok=True)
for args in (["validate", SRC], ["build", "--source-dir", SRC, "--output-dir", C.work("dist")]):
    p = subprocess.run([sys.executable, tool, *args], capture_output=True, text=True)
    for line in (p.stdout + p.stderr).strip().splitlines():
        line = line.replace(C.work(""), "work/").replace(os.path.dirname(SRC) + "/", "")
        print(f"  {args[0]}: {line}")
zips = sorted(os.listdir(C.work("dist")))
names = zipfile.ZipFile(C.work(os.path.join("dist", zips[-1]))).namelist()
print("Package:", zips[-1], f"| {len(names)} files | tests packaged: "
      f"{any('tests/' in n for n in names)}")
sys.exit(0 if result.wasSuccessful() else 1)
```
```text
Warning: extensions.blender.org: [Errno 2] No such file or directory: '/root/.config/blender/5.3/extensions/blender_org'
Enabled: bl_ext.user_default.outpost_tools | version (2, 1, 0)
  test_clean_asset_passes: ok
  test_faults_are_found: ok
  test_nudge_and_cancel: ok
  test_nudge_confirm_ignores_release: ok
  test_export_poll_message: ok
  test_export_two_profiles: ok
  test_target_list: ok
  test_validate_reports_errors: ok
  test_footprint: ok
  test_log_level_follows_preference: ok
  test_classes_and_properties: ok
  test_handlers_and_timer: ok
  test_keymap: ok
  test_operators_that_edit_data_are_undoable: ok
  test_migrate_is_idempotent: ok
  test_old_file_migrates_on_load: ok
  Ran 16 tests in 0.160s
  OK
Tests: 16 run, 0 failures, 0 errors
After disable: classes [] | Scene.outpost: False | load_post handler: False
  validate: Success parsing TOML in "outpost_tools"
  build: building: outpost_tools-2.1.0.zip
  build: complete
  build: created: "work/dist/outpost_tools-2.1.0.zip", 9698
Package: outpost_tools-2.1.0.zip | 10 files | tests packaged: False
```

Points from the test suite that apply to any add-on:

1. **A fresh file per test.** `setUp()` calls `wm.read_homefile(use_empty=True)`, which empties the scene but keeps add-ons enabled.
2. **Select objects directly.** A first version of `select_only()` looped over `view_layer.objects`, which did not yet contain an object linked a moment before, so nothing was selected and the operators' `poll()` failed. Calling `select_set(True)` on the objects themselves works.
3. **Assert on reports.** Headless, an `ERROR` report raises `RuntimeError` whose message contains the report text, so `assertRaises` checks both that the operator refused and why.
4. **Test file round trips.** The load test saves a file the way version 1.x would have (by removing the save handler for one save), reopens it, and checks that `load_post` migrated it.
5. **Keep tests out of the package.** The manifest's `[build]` table excludes `/tests/`; the output confirms the built zip has 10 files and no tests.

The first line of output, a warning about `extensions.blender.org`, is Blender noting that the online repository is unreachable from the test machine; it is harmless.

## 17.12 The manifest, permissions, wheels and the build

```toml
# file: outpost_tools/blender_manifest.toml
schema_version = "1.0.0"

id = "outpost_tools"
version = "2.1.0"
name = "Outpost Tools"
tagline = "Check, snap and export Scrapyard Outpost game assets"
maintainer = "Outpost Team <tools@example.com>"
type = "add-on"
website = "https://example.com/outpost-tools/"
tags = ["Game Engine", "Import-Export", "Pipeline"]

blender_version_min = "5.2.0"
license = ["SPDX:GPL-3.0-or-later"]
copyright = ["2026 Outpost Team"]

[permissions]
files = "Write exported game assets and reports to disk"

[build]
paths_exclude_pattern = [
  "__pycache__/",
  "/tests/",
  "*.zip",
]
```

The Blender 5.3 manual's manifest page lists the rules this file follows. Required: `schema_version` (use `1.0.0`), `id`, `version` (semantic versioning), `name`, `tagline` (up to 64 characters, no closing punctuation), `maintainer`, `type` (`add-on`, `theme` or, new in 5.3, `asset-library`), `blender_version_min` (at least 4.2.0) and `license` (SPDX identifiers). Optional: `website`, `copyright` ("Year Name"), `tags`, `blender_version_max`, `platforms` (`windows-x64`, `windows-arm64`, `macos-x64`, `macos-arm64`, `linux-x64`) and `wheels`. Every value present must be non-empty; omit optional fields rather than leaving them blank.

**Permissions** are `files`, `network`, `clipboard`, `camera` and `microphone`, each with a single short sentence (up to 64 characters, no full stop) that users see before installing. Outpost Tools writes exports, so it declares `files` and nothing else. An add-on that uses the network must also respect `bpy.app.online_access`, the user's global online switch.

**Wheels.** Third-party Python packages are bundled as wheel files listed in `wheels`, one per platform for compiled packages, matching Blender's Python 3.13. `build --split-platforms` produces one zip per platform. Book one, section 15.7, showed the format.

**Build and validate.** `blender --command extension validate` and `blender --command extension build` are the documented commands. The same tool ships inside the `bpy` module as `scripts/addons_core/bl_pkg/cli/blender_ext.py`, under `bpy.utils.system_resource('SCRIPTS')`, and the runner calls it with the module's Python: validation printed *Success parsing TOML* and the build wrote `outpost_tools-2.1.0.zip`, 9,698 bytes. `blender_version_min = "5.2.0"` reflects the CI matrix below: the studio supports the 5.2 LTS and the current release.

## 17.13 Continuous integration across Blender versions

The workflow below runs the add-on's tests against the 5.2 LTS and 5.3 `bpy` wheels. PyPI lists `bpy` 5.2.0 to 5.2.6 and 5.3.0 and 5.3.1, with 5.3.1 wheels for Windows (x64 and arm64), Linux x86-64 and macOS arm64, all for CPython 3.13. This workflow was not run for the book.

```yaml
name: outpost-tools
on: [push, pull_request]
jobs:
  test:
    strategy:
      fail-fast: false            # see every failing version, not just the first
      matrix:
        os: [ubuntu-latest, windows-latest]
        bpy: ["5.2.6", "5.3.1"]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install "bpy==${{ matrix.bpy }}"
      - run: python tools/test_addon.py          # the runner from section 17.11
  package:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install "bpy==5.3.1"
      - run: python tools/build_extension.py     # validate + build, upload the zip
      - uses: actions/upload-artifact@v7
        with:
          name: outpost_tools
          path: dist/*.zip
```

Pin exact `bpy` versions: an unpinned install changes under you when a new patch release appears. Treat a failure on the LTS as seriously as one on the current version; studios stay on the LTS for a year or more.

## 17.14 Walkthrough: Outpost Tools in the interface

1. **Edit > Preferences > Get Extensions**. Open the drop-down menu at the top right of the extension list, choose **Install from Disk** and pick `outpost_tools-2.1.0.zip`. The extension appears in the list, enabled, and its details include the declared files permission.
2. In the 3D Viewport press **N** to open the sidebar and click the **Outpost** tab. You see the main panel with **Triangle budget** and **Grid step**, and two sub-panels, **Validation** (open) and **Export Targets** (closed).
3. Select a mesh. The Validation sub-panel lists it with a check mark, an info icon (warnings only) or an error icon. Click **Validate Selection**: problems appear in the status bar; open **Window > Toggle System Console** on Windows, or the terminal on Linux and macOS, to see the log lines when the log level is Info or Debug.
4. Expand **Export Targets**. Click **+** three times. Rename a row by double-clicking its name. Untick the first target's checkbox: it sorts to the bottom of the list.
5. Press **Ctrl+Z**. The last added target disappears: adding targets is undoable. Validate again and press **Ctrl+Z**: nothing changes, because validation adds no undo step.
6. With no target enabled, hover over **Export to Targets**: the tooltip shows "Add and enable an export target". Enable one, click the button, and confirm the dialog.
7. Select a wall piece, hover over the viewport and press **Ctrl+Alt+G**. The header shows the nudge instructions; press the arrow keys to move the piece in 0.5 m steps, then **Esc** to put it back or **Enter** to keep it. With the overlay preference on, an orange outline shows the grid cells under the selection.
8. Open a file saved with Outpost Tools 1.x. Its single export folder appears as a target named Godot.

## 17.15 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Handler without `@persistent` | Works until the user opens a file, then silently stops | Decorate with `bpy.app.handlers.persistent` |
| Timer without `persistent=True` when it must survive a load | Start-up work never happens if a file loads first | `timers.register(fn, persistent=True)` |
| Unregister misses a handler or keymap item | Actions run twice after re-enabling | Mirror `register()` exactly; test for leftovers |
| `bl_idname = __name__` in preferences of an extension | Preferences not found | `bl_idname = __package__` |
| Heavy work in `draw()` or `poll()` | Laggy UI, high CPU when idle | Cache results; run expensive checks in operators |
| `'UNDO'` on read-only operators | Empty undo steps clutter Ctrl+Z | Add `'UNDO'` only when data changes |
| Renaming a stored property | Old files lose the value | Add a new property and migrate with a data version |
| `//` paths without the option | RuntimeWarning and absolute paths | `options={'PATH_SUPPORTS_BLEND_RELATIVE'}` |
| Drawing code in background mode | SystemError or a crash | Skip draw handlers when `bpy.app.background` |
| Tests shipped in the zip | Larger package, test code users can run | `[build] paths_exclude_pattern` with `/tests/` |

## 17.16 Pro tips

- Write the function first, the operator second. If you cannot call it from a test, it is too tangled with the UI.
- Give every operator a docstring: it is the tooltip. Give every disabled state a `poll_message_set()` reason.
- Log at `INFO` what a support person would ask for: file, object, target, counts. Log at `DEBUG` everything else.
- Make migrations boring: one numbered step, a guard, an idempotency test, never deleted.
- Version the add-on with semantic versioning: a data migration is at least a minor version; dropping support for a Blender version is a major one.
- Keep the `bpy` module in your editor's Python environment for autocompletion and run the tests from the editor as well as CI.

## Exercises

1. **Snap to grid.** Write an operator `outpost.snap_to_grid` that rounds the X and Y location of every selected object to the scene's grid step, is undoable, and has a `poll()` with a message. Register it on its own (not by editing the package) and test it headless with `unittest`: two objects at (0.37, 1.12) and (-0.26, 0.74) with a 0.5 m step must land on (0.5, 1.0) and (-0.5, 0.5).
2. **Migration to version 3.** Version 3 adds a `suffix` string to each target, which must default to `_godot`, `_unity`, `_unreal` or `_web` from the profile for targets created before version 3, but keep any suffix a user already typed. Write the migration step and three tests: a version 2 file gets suffixes, a second run changes nothing, and a custom suffix survives.
3. **Break the manifest.** Copy the manifest and introduce three errors one at a time: a tagline longer than 64 characters, a tagline ending with a full stop, and `version = "2.1"`. Run the bundled validator on each and record its messages. Which of these would a user see if they were not caught before release?
4. **The add-on by hand.** Build the zip, install it from disk in Blender, and follow the walkthrough. Then disable and re-enable the add-on three times, run Validate once, and check the system console: how many times does each log line appear? What would you expect if `log.py` did not check `log.handlers`?
5. **An API guard test.** Write a test that runs against the enabled extension and checks the add-on's public surface: every operator's `bl_idname` starts with `outpost.`, every operator has a docstring and a `bl_label`, every panel uses the `Outpost` category, and every class name follows `OUTPOST_<TYPE>_<name>`. Make it print what it checked.
