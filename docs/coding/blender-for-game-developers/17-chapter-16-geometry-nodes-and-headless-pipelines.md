# Chapter 16: Geometry Nodes and headless pipelines


The last chapter brings together two ways of working at scale. **Geometry Nodes** build and modify geometry with a node graph, procedurally and non-destructively, like a modifier you design yourself. **Headless pipelines** run Blender with no window from the command line or the `bpy` module, so asset processing can be automated, tested and run on servers. Both are driven from Python.

## 16.1 Geometry Nodes in one page

A Geometry Nodes tree lives in a **Geometry Nodes modifier**. Geometry flows in from the left through the **Group Input**, passes through nodes, and leaves through the **Group Output** on the right. The **Geometry Nodes** workspace gives you the node editor beside the viewport and a spreadsheet of the evaluated data.

The node families you will use first:

| Family | Examples | Use |
| --- | --- | --- |
| Mesh primitives | Grid, Cube, Cylinder, Ico Sphere | Make geometry from nothing |
| Points and distribution | Distribute Points on Faces, Points | Scatter positions over surfaces |
| Instances | Instance on Points, Realize Instances | Put copies of geometry at points |
| Fields | Position, Normal, Index, Random Value | Per-element values that drive other nodes |
| Utilities | Math, Compare, Switch, Map Range | Logic and arithmetic on fields |
| Geometry | Join Geometry, Transform Geometry, Merge by Distance | Combine and clean up |

**Fields** are the key idea. A field is a value evaluated separately for each element, such as each face's normal. Plugging the Z component of the normal into a Compare node and its result into a node's **Selection** input means "only where the surface faces up", with no loop in sight.

**Instances** are cheap: a thousand rivets instanced from one mesh cost almost nothing until you **Realize** them into real geometry. Engines can receive instances too, because the glTF exporter can write instanced meshes, but most game workflows realise them and apply the modifier before export so the engine receives one ordinary mesh.

Inputs you add to the Group Input appear as fields on the modifier, so one node group becomes a reusable tool with sliders. Since Blender 4.0 node groups can also be used as **Node Tools** from the 3D Viewport's menus in Edit Mode, without a modifier at all.

## 16.2 Running project: rivets by node

The script builds a node group that scatters small spheres over the upward-facing faces of a plate, exposes the density as a modifier input, and evaluates the result at three densities:

```python
# file: rivets_geonodes.py
"""Chapter 16: build a Geometry Nodes group in Python that scatters rivets on a mesh."""
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
bpy.ops.mesh.primitive_cube_add(size=1)
plate = bpy.context.active_object
plate.name = "ArmourPlate"
plate.scale = (1.0, 0.6, 0.05)
bpy.ops.object.transform_apply(scale=True)

# 1. A node group with a Geometry input/output and an exposed Density input.
group = bpy.data.node_groups.new("Rivets", "GeometryNodeTree")
group.is_modifier = True
iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
density = iface.new_socket("Density", in_out="INPUT", socket_type="NodeSocketFloat")
density.default_value, density.min_value = 40.0, 0.0
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

# 2. Nodes: keep the plate, scatter points on its top, put a tiny sphere on each.
N = group.nodes
g_in, g_out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
normal = N.new("GeometryNodeInputNormal")
up = N.new("ShaderNodeSeparateXYZ")
facing_up = N.new("FunctionNodeCompare")
facing_up.data_type, facing_up.operation = "FLOAT", "GREATER_THAN"
facing_up.inputs["B"].default_value = 0.9
scatter = N.new("GeometryNodeDistributePointsOnFaces")
scatter.inputs["Seed"].default_value = 7
rivet = N.new("GeometryNodeMeshIcoSphere")
rivet.inputs["Radius"].default_value = 0.012
rivet.inputs["Subdivisions"].default_value = 1
instance = N.new("GeometryNodeInstanceOnPoints")
realize = N.new("GeometryNodeRealizeInstances")
join = N.new("GeometryNodeJoinGeometry")

L = group.links
L.new(g_in.outputs["Geometry"], scatter.inputs["Mesh"])
L.new(g_in.outputs["Density"], scatter.inputs["Density"])
L.new(normal.outputs["Normal"], up.inputs["Vector"])
L.new(up.outputs["Z"], facing_up.inputs["A"])
L.new(facing_up.outputs["Result"], scatter.inputs["Selection"])   # top face only
L.new(scatter.outputs["Points"], instance.inputs["Points"])
L.new(rivet.outputs["Mesh"], instance.inputs["Instance"])
L.new(instance.outputs["Instances"], realize.inputs["Geometry"])
L.new(g_in.outputs["Geometry"], join.inputs["Geometry"])
L.new(realize.outputs["Geometry"], join.inputs["Geometry"])        # multi-input
L.new(join.outputs["Geometry"], g_out.inputs["Geometry"])
for i, node in enumerate(N):
    node.location = (i * 200, 0)

# 3. Use it as a modifier; set the exposed input by its socket identifier.
mod = plate.modifiers.new("Rivets", "NODES")
mod.node_group = group

def evaluated_counts():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = plate.evaluated_get(deps)
    me = ev.to_mesh()
    counts = len(me.vertices), len(me.polygons)
    ev.to_mesh_clear()
    return counts

# Blender 5.3: inputs live on mod.properties.inputs, one struct per socket.
# (Older code wrote mod["Socket_1"] = value; that now raises TypeError.)
density_input = getattr(mod.properties.inputs, density.identifier)
for value in (0.0, 40.0, 120.0):
    density_input.value = value
    plate.update_tag()                  # tell the depsgraph the input changed
    v, f = evaluated_counts()
    print(f"Density {value:5.1f}: {v:5d} vertices, {f:5d} faces "
          f"(plate alone is 8 / 6) [input id {density.identifier!r}]")
```

Output:

```text
Density   0.0:     8 vertices,     6 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density  40.0:   296 vertices,   486 faces (plate alone is 8 / 6) [input id 'Socket_1']
Density 120.0:   872 vertices,  1446 faces (plate alone is 8 / 6) [input id 'Socket_1']
```

With density 0 the plate is unchanged: 8 vertices and 6 faces. At 40 per square metre the top face of 0.6 m² got 24 rivets of 12 vertices each, and at 120 it got 72. The number of points follows the density times the selected area, and the fixed seed means the same rivets appear every time.

Two API details:

1. **Interface sockets** are created with `group.interface.new_socket(name, in_out, socket_type)`. Each gets an `identifier` such as `Socket_1`, which stays the same if the user renames the socket, so scripts should use it.
2. **Setting a modifier input changed in Blender 5.3.** Earlier versions stored inputs as custom properties, so tutorials write `modifier["Socket_1"] = 40.0`. On 5.3 that raises *"TypeError: bpy_struct[key] = val: id properties not supported for this type"*. The inputs now live on `modifier.properties.inputs`, with one structure per socket whose `value` you set, as the script does.

## 16.3 Headless Blender

Running Blender without a window has two forms.

**The `blender` program in background mode.** `blender --background` (or `-b`) loads no interface. Arguments are processed in order:

```text
blender -b --factory-startup walker_anim.blend --python batch_export.py -- --output glb_out walker_uv.blend
```

1. `-b` runs in the background.
2. `--factory-startup` ignores the user's startup file and add-ons, so results do not depend on whose machine it runs on.
3. A `.blend` path opens that file.
4. `--python` (or `-P`) runs a script; `--python-expr` runs a line of code.
5. Everything after `--` is ignored by Blender and left in `sys.argv` for your script.
6. `-f 1` renders frame 1 and `-a` renders the animation, using the file's output settings.

**The `bpy` module.** `pip install bpy` in a Python 3.13 environment gives you Blender inside an ordinary Python program, with the same API. It suits tests, web services and notebooks. Its limits: one Blender version per Python version, no GPU drawing (so no EEVEE and no viewport screenshots), and in the PyPI build no Draco or meshoptimizer compression, as chapter 12 found.

## 16.4 A command-line batch exporter

The script parses its own arguments after `--` with `argparse`, exports each `.blend` file to a `.glb`, carries on past failures, and exits with a non-zero status if anything failed, which is what build servers check:

```python
# file: batch_export.py
"""Chapter 16: a command-line batch exporter.

Run with the full Blender program, for example:
    blender --background --factory-startup --python batch_export.py -- \
        --output glb_out walker_anim.blend walker_uv.blend
"""
import argparse
import os
import sys
import bpy

def parse_args():
    # Blender ignores everything after "--"; that part is ours.
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="batch_export.py")
    parser.add_argument("--output", required=True, help="folder for .glb files")
    parser.add_argument("blend_files", nargs="+", help=".blend files to export")
    return parser.parse_args(argv)

def export_one(blend_path, out_dir):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    keep = [ob for ob in bpy.data.objects if ob.type in {"MESH", "ARMATURE"}
            and not ob.name.endswith("_LOD1")]
    bpy.ops.object.select_all(action="DESELECT")
    for ob in keep:
        ob.select_set(True)
    name = os.path.splitext(os.path.basename(blend_path))[0]
    path = os.path.join(out_dir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    return path, len(keep)

def main():
    args = parse_args()
    os.makedirs(args.output, exist_ok=True)
    failures = 0
    for blend in args.blend_files:
        try:
            path, n = export_one(os.path.abspath(blend), args.output)
            print(f"OK    {blend} -> {path} ({n} objects, {os.path.getsize(path) // 1024} KB)")
        except Exception as exc:                    # keep going; report at the end
            failures += 1
            print(f"FAIL  {blend}: {exc}")
    print(f"{len(args.blend_files) - failures} exported, {failures} failed")
    sys.exit(1 if failures else 0)                  # CI sees a non-zero exit code

if __name__ == "__main__":
    main()
```

Run through the `bpy` module with the arguments `--output glb_out walker_anim.blend walker_uv.blend missing.blend`, it printed:

Output:

```text
OK    walker_anim.blend -> glb_out/walker_anim.glb (2 objects, 624 KB)
OK    walker_uv.blend -> glb_out/walker_uv.glb (1 objects, 64 KB)
Error: Cannot read file "missing.blend": No such file or directory
FAIL  missing.blend: Error: Cannot read file "missing.blend": No such file or directory
2 exported, 1 failed
```

The missing file failed cleanly, the other two exported, and the script exited with status 1, so a build server would mark the run as failed and show this log.

## 16.5 Blender in continuous integration

With the `bpy` module, asset checks can run on every commit. This GitHub Actions workflow installs `bpy` and runs the extension's tests and an export check. It was not run for this book; adapt the paths to your repository.

```yaml
name: asset-checks
on: [push, pull_request]
jobs:
  blender:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install bpy==5.3.1
      - run: python tools/test_walker_tools.py
      - run: python tools/batch_export.py -- --output build/glb assets/*.blend
      - run: python tools/check_glb.py build/glb/*.glb
```

What to check automatically in an asset repository:

1. Every `.blend` opens and exports without errors.
2. Triangle counts are inside budgets, read from the exported files.
3. Required animations exist with the right names and lengths.
4. No control bones, hidden helper objects or high-poly sources leak into exports.
5. Texture sizes are powers of two, and data maps are Non-Color.
6. Extensions validate and their tests pass.

## 16.6 Walkthrough: the rivet node group by hand

1. Select the plate and open the **Geometry Nodes** workspace. Click **New** in the node editor; you get a Group Input and Group Output connected by a Geometry line.
2. **Shift+A > Point > Distribute Points on Faces.** Connect Group Input Geometry to its Mesh input. Set Density to 40.
3. **Shift+A > Instances > Instance on Points.** Connect the points to Points. Add **Mesh Primitives > Ico Sphere** (radius 0.012, subdivisions 1) into Instance.
4. **Shift+A > Instances > Realize Instances**, then **Geometry > Join Geometry**: plug the original Group Input geometry and the realised rivets into the Join's single, multi-input socket.
5. Connect Join to Group Output. Rivets appear everywhere, including the sides.
6. For the selection: add **Input > Normal**, **Utilities > Vector > Separate XYZ**, and **Utilities > Math > Compare** (Greater Than 0.9). Connect Normal to Separate XYZ, Z to Compare A, and Compare's Result to Distribute Points' **Selection**. Now only the top face gets rivets.
7. To expose Density on the modifier, drag from the Distribute node's Density socket to the empty socket on the Group Input. It appears as a field in the modifier panel.

## 16.7 A second node tool: hanging cables

Curves plus a profile are one of the most useful Geometry Nodes patterns for game environments: cables, pipes, ropes, rails and hoses. This script draws a sagging Bezier curve and sweeps a circle along it:

```python
# file: cable_geonodes.py
"""Chapter 16: a hanging cable made by Geometry Nodes from a curve and a profile."""
import bpy

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)

# A three-point Bezier curve that sags between two anchor points.
curve_data = bpy.data.curves.new("CablePath", "CURVE")
curve_data.dimensions = "3D"
spline = curve_data.splines.new("BEZIER")
spline.bezier_points.add(2)
for point, co in zip(spline.bezier_points, ((-1.5, 0, 1.6), (0, 0, 0.9), (1.5, 0, 1.6))):
    point.co = co
    point.handle_left_type = point.handle_right_type = "AUTO"
cable = bpy.data.objects.new("Cable", curve_data)
bpy.context.scene.collection.objects.link(cable)

# Node group: resample the curve evenly, sweep a circle along it, add radius jitter.
group = bpy.data.node_groups.new("Cable", "GeometryNodeTree")
group.is_modifier = True
iface = group.interface
iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
thick = iface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
thick.default_value = 0.025
sides = iface.new_socket("Sides", in_out="INPUT", socket_type="NodeSocketInt")
sides.default_value, sides.min_value = 8, 3
iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

N, L = group.nodes, group.links
g_in, g_out = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
resample = N.new("GeometryNodeResampleCurve")
resample.inputs["Count"].default_value = 24
profile = N.new("GeometryNodeCurvePrimitiveCircle")
to_mesh = N.new("GeometryNodeCurveToMesh")
to_mesh.inputs["Fill Caps"].default_value = True
L.new(g_in.outputs["Geometry"], resample.inputs["Curve"])
L.new(g_in.outputs["Thickness"], profile.inputs["Radius"])
L.new(g_in.outputs["Sides"], profile.inputs["Resolution"])
L.new(resample.outputs["Curve"], to_mesh.inputs["Curve"])
L.new(profile.outputs["Curve"], to_mesh.inputs["Profile Curve"])
L.new(to_mesh.outputs["Mesh"], g_out.inputs["Geometry"])

mod = cable.modifiers.new("Cable", "NODES")
mod.node_group = group
inputs = mod.properties.inputs                     # Blender 5.3 modifier inputs

def evaluated():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = cable.evaluated_get(deps)
    me = ev.to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    low = min(v.co.z for v in me.vertices)
    ev.to_mesh_clear()
    return tris, low

for n_sides in (6, 8, 12):
    getattr(inputs, sides.identifier).value = n_sides
    cable.update_tag()
    tris, low = evaluated()
    print(f"{n_sides:2d} sides: {tris:4d} triangles, lowest point {low:.3f} m")

# Ship it: convert to a real mesh, which is what the exporter needs to see.
getattr(inputs, sides.identifier).value = 8
bpy.ops.object.select_all(action="DESELECT")
cable.select_set(True)
bpy.context.view_layer.objects.active = cable
bpy.ops.object.convert(target="MESH")
print("converted:", cable.type, len(cable.data.polygons), "faces")
```

Output:

```text
 6 sides:  284 triangles, lowest point 0.882 m
 8 sides:  380 triangles, lowest point 0.879 m
12 sides:  572 triangles, lowest point 0.879 m
converted: MESH 186 faces
```

<figure markdown="span">
  ![The two Geometry Nodes examples, rendered: a cable swept along a sagging Bezier curve, and the armour plate with rivets scattered only on its upward face.](images/blender/fig_geonodes.png){ loading=lazy }
  <figcaption>The two Geometry Nodes examples, rendered: a cable swept along a sagging Bezier curve, and the armour plate with rivets scattered only on its upward face.</figcaption>
</figure>

The cable's cost is easy to control from the modifier: 8 sides give 380 triangles, 6 give 284. The **Resample Curve** node fixes the number of rings along the cable regardless of how the curve's points are spaced, which keeps the density even. Converting to a mesh at the end is what you do before export, because the glTF exporter needs real geometry; with the modifier kept live in the `.blend`, you can still reshape the curve and convert again.

## 16.8 Where to go next

You now have the whole pipeline: model, detail, prepare, unwrap, texture, bake, rig, animate, render, export and automate. The last three chapters go further: sculpting organic high-poly sources and retopologising them (chapter 17), hand-painted detail, decals and trim sheets (chapter 18), and measuring and cutting what assets cost at run time (chapter 19). Beyond this book:

1. **Rigify** for humanoid characters, and the engine's retargeting to share animations between them.
2. **Geometry Nodes** for whole procedural props and environments, such as fences, cables and rock scatter.
3. **Grease Pencil** for 2D animation and storyboards inside Blender.
4. Taking the Walker into the *Browser 3D Games with three.js* or *Godot and GDScript* books, and giving it a brain with *Game AI*.

## Exercises

1. **Expose more inputs.** Add a `Rivet Radius` float input to the node group and wire it to the Ico Sphere's Radius. Set it from Python through `modifier.properties.inputs` and print the evaluated bounding box height at two radii.
2. **Rivets only on the edges.** Change the selection so rivets appear only within 5 cm of the plate's top edges. Which field nodes do you need?
3. **Parallel batch.** Write a Python launcher that runs `batch_export.py` once per file in parallel, using `concurrent.futures` and `subprocess`, with at most four Blender processes at a time, and reports which files failed. Why is this more robust than one process for all files?
4. **Cable slack.** Add a `Slack` input to the cable group that lowers the curve's middle point using a **Set Position** node with an offset scaled by a falloff from the curve's ends (use **Spline Parameter** for the falloff). Set it from Python and print the lowest point for three values.
5. **Headless render farm.** Write a launcher that renders the walk cycle's 24 frames with four parallel `blender -b walker_render.blend -s START -e END -a` processes, each taking a quarter of the frames, and reports when all have finished.
