# Chapter 13: Python in Blender: bpy fundamentals


Every chapter so far has shown the Python behind the clicks. This chapter steps back and explains the API properly: what the `bpy` module contains, how data, context and operators differ, how Blender describes its own properties, and the habits that make scripts fast and reliable. Chapters 14 to 16 build on it.

## 13.1 Where Python runs

| Place | How | Good for |
| --- | --- | --- |
| Python Console | Scripting workspace | Exploring the API interactively; Tab completes names |
| Text Editor | Alt+P runs the open text | Writing and running scripts inside a file |
| Command line | `blender -b file.blend -P script.py` | Batch jobs, pipelines, servers |
| Add-ons and extensions | Installed packages with `register()` | Tools other people use, chapter 15 |
| The `bpy` module | `pip install bpy`, then `import bpy` | Tests, services and pipelines without the Blender program |

Blender ships its own Python, 3.13 in Blender 5.3, with NumPy included. Install other packages for an extension as wheels bundled with it (chapter 15) rather than into Blender's folder by hand.

Two interface helpers save hours. With **Python Tooltips** on (chapter 1), hovering over any setting shows its Python path, such as `bpy.data.objects["Walker"].location`. And right-clicking a setting offers **Copy Data Path** and **Copy Full Data Path**.

## 13.2 The five doors

| Module | Holds | Example |
| --- | --- | --- |
| `bpy.data` | Every data-block in the file | `bpy.data.objects["Walker"]` |
| `bpy.context` | What the user is working on now | `bpy.context.active_object`, `bpy.context.selected_objects`, `bpy.context.mode` |
| `bpy.ops` | Operators: the commands behind buttons and menus | `bpy.ops.object.shade_smooth()` |
| `bpy.types` | The classes of everything, for subclassing and adding properties | `bpy.types.Operator`, `bpy.types.Object` |
| `bpy.props` | Property definitions for your own settings | `bpy.props.FloatProperty(name="Size")` |

Alongside them: `bpy.app` (version, handlers, background flag), `bpy.utils` (registration, paths), `bpy.path` (Blender-style relative paths such as `//textures`), and the companion modules `mathutils` (vectors, matrices, quaternions), `bmesh` (mesh editing) and `gpu` (drawing in the viewport).

## 13.3 Data versus operators

You can do most things two ways: change data directly, or call an operator. They are not equivalent:

| | Data API | Operators |
| --- | --- | --- |
| Example | `ob.location.z = 1.0` | `bpy.ops.transform.translate(value=(0, 0, 1))` |
| Acts on | Exactly the object you name | The current selection and context |
| Speed | Fast | Slow: each call may update the scene, undo stack and interface |
| Needs context | No | Yes; fails if `poll()` is false |
| Use when | Almost always in scripts | No data equivalent exists, such as UV unwrapping, baking, exporting, Edit Mode tools |

Every operator has a class method `poll()` that reports whether it can run in the current context; this is what greys out menu items. `poll()` is a quick check, not a guarantee. The script below shows that `object.join` polls True with nothing selected, because it only checks for an active mesh, and then the operator itself prints a warning and returns `{'CANCELLED'}` when called. Always check what an operator returns.

When an operator needs a particular context, for example an area of a certain type, override it with `bpy.context.temp_override`:

```python
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        with bpy.context.temp_override(area=area):
            bpy.ops.view3d.view_selected()
        break
```

## 13.4 RNA: Blender describes itself

Blender's data system is called **RNA**. Every class and property carries a description of itself in `bl_rna`: its type, subtype, unit, range, default and tooltip. That is how the interface draws a slider with the right range and unit for any property, and how you can explore the API from Python itself.

## 13.5 A tour in code

```python
# file: bpy_tour.py
"""Chapter 13: the five doors into Blender's Python API."""
import time
import numpy as np
import bpy

# 1. bpy.data: every data-block in the file, by type, by name.
bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
print("Collections in bpy.data with content:",
      {k: len(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials",
       "images", "actions", "armatures") if len(getattr(bpy.data, k))})

# 2. bpy.context: what the user (or script) is working on right now.
walker = bpy.data.objects["Walker"]
bpy.context.view_layer.objects.active = walker
print("Active object:", bpy.context.active_object.name, "| mode:", bpy.context.mode)

# 3. bpy.types and RNA: every property describes itself.
prop = bpy.types.Object.bl_rna.properties["location"]
print(f"Object.location: type={prop.type}, subtype={prop.subtype}, "
      f"length={prop.array_length}, unit={prop.unit}")
print("Description:", prop.description)

# 4. bpy.ops: operators act like the UI, check poll(), and need context.
print("Can enter Edit Mode now?", bpy.ops.object.mode_set.poll())
bpy.ops.object.select_all(action="DESELECT")
print("Can join with nothing selected?", bpy.ops.object.join.poll())
print("join() returns:", bpy.ops.object.join())     # poll passed, but it cancels

# 5. Speed: the data API is far faster than calling operators in a loop.
def with_ops(n):
    for i in range(n):
        bpy.ops.mesh.primitive_cube_add(size=0.1, location=(i * 0.2, 5, 0))

def with_data(n):
    mesh = bpy.data.meshes.new("SmallCube")
    v = [(x, y, z) for x in (-.05, .05) for y in (-.05, .05) for z in (-.05, .05)]
    mesh.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                             (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    coll = bpy.context.scene.collection
    for i in range(n):
        ob = bpy.data.objects.new(f"C{i}", mesh)   # all share one mesh
        ob.location = (i * 0.2, 6, 0)
        coll.objects.link(ob)

for fn in (with_ops, with_data):
    t = time.perf_counter(); fn(300); dt = time.perf_counter() - t
    print(f"{fn.__name__:9s}: 300 cubes in {dt * 1000:7.1f} ms")

# 6. Bulk data with foreach_get + NumPy: no Python loop over vertices.
me = walker.data
co = np.empty(len(me.vertices) * 3, dtype=np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
print("Walker bounds min", co.min(axis=0).round(3), "max", co.max(axis=0).round(3))

# 7. Your own typed properties on Blender types, saved in the .blend.
bpy.types.Object.asset_role = bpy.props.EnumProperty(
    name="Asset role",
    items=[("NONE", "None", ""), ("HERO", "Hero", "Player-facing asset"),
           ("PROP", "Prop", "Background prop")],
    default="NONE")
walker.asset_role = "HERO"
print("Walker asset_role:", walker.asset_role,
      "| other objects:", bpy.data.objects["WalkerRig"].asset_role)
```

Output:

```text
Collections in bpy.data with content: {'objects': 2, 'meshes': 1, 'materials': 2, 'images': 4, 'actions': 2, 'armatures': 1}
Active object: Walker | mode: OBJECT
Object.location: type=FLOAT, subtype=TRANSLATION, length=3, unit=LENGTH
Description: Location of the object
Can enter Edit Mode now? True
Can join with nothing selected? True
Warning: Active object is not a selected mesh
join() returns: {'CANCELLED'}
with_ops : 300 cubes in  1784.6 ms
with_data: 300 cubes in     3.4 ms
Walker bounds min [-0.52  -0.375  0.   ] max [0.52 0.32 1.71]
Walker asset_role: HERO | other objects: NONE
```

Take three lessons from those numbers. First, `bpy.data` is the honest inventory: two objects, one mesh, two materials, four images, two actions, one armature. Second, the data API made 300 objects in a few milliseconds, while calling the cube operator 300 times took over two seconds, several hundred times slower, because each operator call updates the scene and selection as if a user had clicked. Third, `foreach_get` reads every vertex coordinate into a NumPy array in one call, which is the right way to process large meshes and images.

The last part registers a typed property on every object with `bpy.props`. It appears in the Python API at once, is saved in the `.blend` file, and could be drawn in a panel with `layout.prop(ob, "asset_role")`. Properties defined this way are the basis of add-on settings in chapter 15.

## 13.6 Habits for reliable scripts

1. **Look up by name, keep names stable.** `bpy.data.objects["Walker"]` survives a reorder; an index does not.
2. **Never keep references across undo, file loads or mode switches.** Blender may reallocate data. Store names and look the data up again.
3. **Edit Mode is separate.** Mesh data is copied into Edit Mode and written back on leaving it. A script reading `mesh.vertices` while the object is in Edit Mode sees stale data. Switch to Object Mode first, or use `bmesh.from_edit_mesh`.
4. **Evaluated versus original.** `ob.data` is what you modeled; `ob.evaluated_get(depsgraph)` is what you see after modifiers, constraints and animation (chapter 4).
5. **Update when you need fresh matrices.** After changing transforms, call `bpy.context.view_layer.update()` before reading `matrix_world`.
6. **Units and colour.** Lengths are metres, angles radians (`math.radians`), colours linear floats from 0 to 1, usually with alpha.
7. **Background mode is different.** With `blender -b` there is no window, so operators that need a viewport fail, and an operator reporting an error raises `RuntimeError` instead of showing a pop-up. Chapter 15's tests rely on that.

## 13.7 Handlers and timers

**Handlers** are functions Blender calls on events: `bpy.app.handlers.frame_change_post` after each frame change, `load_post` after a file loads, `save_pre` before saving, `depsgraph_update_post` after the scene changes. **Timers** (`bpy.app.timers.register`) call a function after a delay and repeatedly, without blocking the interface. Use them sparingly: a slow handler slows every frame.

```python
import bpy

@bpy.app.handlers.persistent            # survive loading another file
def report_frame(scene, depsgraph):
    print("frame", scene.frame_current)

bpy.app.handlers.frame_change_post.append(report_frame)
```

## Exercises

1. **Explore RNA.** Write a function `describe(struct)` that prints every property of a Blender type with its type, subtype and description, skipping read-only ones. Run it on `bpy.types.BevelModifier` and use the output to set a bevel's width, segments and limit method without looking at the interface.
2. **Operator or data?** Rewrite this operator-based snippet using only the data API, and time both versions over 200 iterations: `bpy.ops.object.select_all(action="DESELECT")`, then select an object and call `bpy.ops.object.location_clear()`.
3. **A save guard.** Write a `save_pre` handler that refuses to let you forget applied scale: before each save it prints a warning for every mesh object whose scale is not (1, 1, 1). Test it from a script by saving a file.
