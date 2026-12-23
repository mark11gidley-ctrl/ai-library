# Chapter 3: Advanced Geometry Nodes: zones, lists and node tools


Chapter 2 treated a Geometry Nodes tree as a function: geometry in, fields evaluated, geometry out, once. Real tools need more than that. A stack of crates needs each crate to know where the previous one ended. Falling debris needs each frame to start from the last one. A collision generator needs to run the same nodes once per scrap piece, not once for the whole pile. And a good tool should be usable by someone who never opens the node editor: a menu instead of an integer, an arrow to drag in the viewport, a warning when a value breaks the budget, and a command in the Edit Mode menus that works on the faces they selected.

Blender 5.3 covers all of that with **zones** (repeat, simulation, for-each and closure), **switches** with real menus, **gizmo** and **warning** nodes, three newer data types (**lists**, **bundles** and **closures**) and **node tools** that package a group as an operator. This chapter builds one running-project piece with each, and measures what it does. The scripts use the helper kit from chapter 2 (`ch02_gnkit.py`, imported as `G`).

## 3.1 Zones in one table

A zone is a pair of nodes (an input node on the left, an output node on the right) with a shaded region between them. The nodes inside the region run under rules the zone defines. Two rules hold for every zone, as the manual's repeat and simulation pages state: nodes inside may read links from outside the zone, and those values are the same in every iteration; nothing inside may link out, so results leave only through the zone's output node.

| Zone | Runs its nodes | State carried | Typical game use | Python input / output node |
| --- | --- | --- | --- | --- |
| Repeat | N times, in order, in one evaluation | From iteration to iteration | Stacking, growth, iterative relaxation | `GeometryNodeRepeatInput` / `GeometryNodeRepeatOutput` |
| Simulation | Once per frame as the timeline advances | From frame to frame, cached | Debris settling, growth over time, then bake | `GeometryNodeSimulationInput` / `GeometryNodeSimulationOutput` |
| For Each Geometry Element | Once per element of a domain | None between elements | Per-piece hulls, per-face buildings, per-curve trees | `GeometryNodeForeachGeometryElementInput` / `...Output` |
| Closure | When an Evaluate Closure node calls it | None (it is a function) | Letting the caller plug logic into a group | `NodeClosureInput` / `NodeClosureOutput` |

From Python every zone is made the same way: add both nodes, then `zone_in.pair_with_output(zone_out)`. The items that flow through a zone live on the output node, in a collection whose name depends on the zone: `repeat_items` for repeat zones, `state_items` for simulations, `main_items` and `generation_items` (plus `input_items`) for for-each zones, and `input_items` and `output_items` for closures. Each collection has a `new(socket_type, name)` method, and the sockets it creates have identifiers such as `Item_0`, which is how the scripts below link to them.

## 3.2 Repeat zones: a crate stack that knows its own height

A repeat zone runs its contents **Iterations** times inside a single evaluation. Its **Iteration** output gives the current index from 0. Each pass receives what the previous pass wrote to the output node, so a repeat zone is the right tool whenever step *n* depends on the result of step *n* − 1. If every step is independent (scatter 20 crates at random spots), you do not need a zone at all: Instance on Points does it in one go and much faster.

A stack of scrap crates is the dependent kind. Each new crate must sit on top of the stack so far, and the stack's height is only known after the previous crates are placed. Inside the zone the script reads the current top with **Bounding Box** (its Max Z is 0 on the first, empty pass), makes a crate of random size, moves it up by the current top plus half its own height, adds a little jitter and yaw, and joins it to the state.

```python
# file: ch03_repeat_stack.py
"""Chapter 3: a repeat zone that stacks scrap crates, each on top of the last.

Each iteration needs the result of the previous one (the stack's current top),
which is exactly what a repeat zone is for. A Warning node flags over-budget
stacks; its message reaches Python through modifier.node_warnings.
"""
import hashlib
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

BUDGET = 12          # crates per stack before the tool warns


def build_stack():
    t = G.new_tree("ScrapStack", inputs=[("Geometry", "GEOMETRY"), ("Count", "INT", 6, 1, 64),
                                         ("Seed", "INT", 0, 0, 10000)])
    IN, OUT = t.nodes["IN"], t.nodes["OUT"]
    rin = t.nodes.new("GeometryNodeRepeatInput")
    rout = t.nodes.new("GeometryNodeRepeatOutput")
    rin.pair_with_output(rout)                 # one zone; Item_0 is its Geometry state
    G.link(t, IN, "Count", rin, "Iterations")

    # Where is the top of the stack so far? (Empty geometry gives a max of 0.)
    bbox = G.node(t, "GeometryNodeBoundBox")
    G.link(t, rin, "Item_0", bbox, "Geometry")
    top = G.node(t, "ShaderNodeSeparateXYZ")
    G.link(t, bbox, "Max", top, "Vector")

    def rand(lo, hi, offset, kind='FLOAT'):
        r = G.node(t, "FunctionNodeRandomValue", data_type=kind)
        G.sock(r, "Min", kind='VECTOR' if kind != 'FLOAT' else 'VALUE').default_value = lo
        G.sock(r, "Max", kind='VECTOR' if kind != 'FLOAT' else 'VALUE').default_value = hi
        G.link(t, rin, "Iteration", r, "ID")          # one draw per iteration
        seed = G.node(t, "ShaderNodeMath", operation='ADD')
        G.link(t, IN, "Seed", seed, "Value")
        G.sock(seed, "Value_001").default_value = offset
        G.link(t, seed, "Value", r, "Seed")
        return G.sock(r, "Value", out=True, kind='VECTOR' if kind != 'FLOAT' else 'VALUE')

    size = rand((0.45, 0.45, 0.3), (0.8, 0.8, 0.55), 1, 'FLOAT_VECTOR')
    cube = G.node(t, "GeometryNodeMeshCube")
    t.links.new(size, G.sock(cube, "Size"))
    # Lift by half its own height so it sits on the current top.
    half = G.node(t, "ShaderNodeSeparateXYZ")
    t.links.new(size, half.inputs["Vector"])
    z = G.node(t, "ShaderNodeMath", operation='MULTIPLY_ADD')
    G.link(t, half, "Z", z, "Value")
    G.sock(z, "Value_001").default_value = 0.5
    G.link(t, top, "Z", z, "Value_002")
    jitter = G.node(t, "ShaderNodeSeparateXYZ")
    t.links.new(rand((-0.08, -0.08, 0), (0.08, 0.08, 0), 2, 'FLOAT_VECTOR'), jitter.inputs["Vector"])
    where = G.node(t, "ShaderNodeCombineXYZ")
    G.link(t, jitter, "X", where, "X")
    G.link(t, jitter, "Y", where, "Y")
    G.link(t, z, "Value", where, "Z")
    turn = G.node(t, "ShaderNodeCombineXYZ")
    t.links.new(rand(-0.6, 0.6, 3), turn.inputs["Z"])         # yaw in radians
    move = G.node(t, "GeometryNodeTransform")
    G.link(t, cube, "Mesh", move, "Geometry")
    G.link(t, where, "Vector", move, "Translation")
    G.link(t, turn, "Vector", move, "Rotation")              # vector -> rotation (Euler)
    join = G.node(t, "GeometryNodeJoinGeometry")
    G.link(t, rin, "Item_0", join, "Geometry")
    G.link(t, move, "Geometry", join, "Geometry")
    G.link(t, join, "Geometry", rout, "Item_0")

    # Budget warning: shown on the node and the modifier, readable from Python.
    over = G.node(t, "FunctionNodeCompare", data_type='INT', operation='GREATER_THAN')
    G.link(t, IN, "Count", over, "A", b_kind='INT')
    G.sock(over, "B", kind='INT').default_value = BUDGET
    warn = G.node(t, "GeometryNodeWarning", warning_type='WARNING')
    G.sock(warn, "Message").default_value = f"More than {BUDGET} crates: over the prop budget"
    G.link(t, over, "Result", warn, "Show")      # Warning nodes run even unconnected
    G.link(t, rout, "Item_0", OUT, "Geometry")
    G.arrange(t)
    return t


def fingerprint(me):
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    return hashlib.sha1(np.round(co, 5).tobytes()).hexdigest()[:10], co.reshape(-1, 3)[:, 2].max()


C.reset()
holder = C.mesh_object("SM_ScrapStack", bpy.data.meshes.new("empty"))
mod = G.add_modifier(holder, build_stack())
print(f"{'count':>5s} {'seed':>4s} {'crates':>6s} {'height m':>8s} {'hash':>10s}  warnings")
for count, seed in ((1, 0), (6, 0), (6, 0), (6, 7), (20, 0)):
    G.set_input(mod, "Count", count)
    G.set_input(mod, "Seed", seed)
    me = G.evaluated_mesh(holder)
    digest, height = fingerprint(me)
    crates = len(me.polygons) // 6
    G.clear(holder)
    # Warnings are logged on the original modifier; timing on the evaluated copy.
    warns = "; ".join(f"{w.type}: {w.message}" for w in mod.node_warnings) or "-"
    print(f"{count:5d} {seed:4d} {crates:6d} {height:8.2f} {digest:>10s}  {warns}")
G.set_input(mod, "Count", 6)
G.set_input(mod, "Seed", 0)
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch03_stack.blend"))    # for the figure script
```
```text
count seed crates height m       hash  warnings
    1    0      1     0.46 07cf482dcc  -
    6    0      6     2.69 24ff9ed919  -
    6    0      6     2.69 24ff9ed919  -
    6    7      6     2.64 145672b5b8  -
   20    0     20     8.59 918ddeb1e6  WARNING: More than 12 crates: over the prop budget
```

Three habits in this script matter for production:

- **Randomness keyed by the iteration.** Each Random Value node takes the Iteration output as its **ID** and the group's Seed plus a fixed offset as its **Seed**. The same Count and Seed always give the same stack: the two `6 / 0` rows have the same hash. Changing the seed changes every crate; changing the count adds or removes crates at the top without reshuffling the ones below, because crate *i* only depends on *i* and the seed.
- **Bounded cost.** A repeat zone with geometry state copies and joins the growing geometry every pass, so its cost grows faster than linearly with the iteration count. Twenty crates is trivial; two thousand passes over a dense mesh is not. Keep iteration counts small and expose them with sensible maximums (the interface item has `max_value = 64` here).
- **Debug one pass.** The zone's **Inspection Index** (Sidebar > Node > Properties) chooses which iteration the Viewer node and socket inspection show, so you can look at pass 7 instead of only the final result.

## 3.3 Warning nodes: budgets the tool enforces itself

The last row of the output shows the **Warning** node at work. It has a **Show** Boolean and a **Message** string, and a **Warning Type** of Error, Warning or Info. The manual describes its behavior: the message appears in the **Warnings** panel of the Geometry Nodes modifier, and by default it propagates up through parent node groups (each node's warning propagation setting controls that). The node does not need to be connected to the output to run, which is why the stack tree leaves its Show output dangling.

From Python the same messages are on the modifier: `mod.node_warnings` is a collection with `type` and `message` for each. That turns a warning into something a validation script can fail on (the book's export pipeline in chapter 18 does exactly that). Good warnings for game tools state a number and a consequence: "More than 12 crates: over the prop budget" is actionable; "Too many" is not. Use **Info** for helpful notes (for example "Seed 0 is the hero variant"), **Warning** for budget overruns that still produce valid geometry, and **Error** only when the output is unusable.

## 3.4 Simulation zones: debris that falls and settles

A simulation zone carries its state from one frame to the next. Whatever is connected to the **Simulation Input** node is evaluated once, at the start of the simulation; on later frames the input node instead provides the state the output node stored on the previous frame. **Delta Time** gives the seconds between frames (1/24 s here), so a velocity times Delta Time is a distance that does not change if the frame rate does. The manual adds three details that bite in practice: the simulation only advances while the frame changes, it is cached as it plays, and anonymous attributes are not carried through the state unless you store them explicitly.

For the outpost, the job is not a real-time effect. It is a level-dressing tool: drop 60 chunks of scrap from a few meters, let them land, and keep the settled result as a static mesh. The solver is the simplest one that works: semi-implicit Euler integration on points (update the velocity with gravity, then the position with the new velocity), a ground plane at the chunk radius, and on contact a bounce on Z and friction on X and Y. Velocity lives in a named point attribute `vel`, so it survives in the state.

```python
# file: ch03_debris_sim.py
"""Chapter 3: a simulation zone that drops scrap debris, settles it, and bakes it.

Game use: simulate once in Blender so debris lands naturally, bake, then ship
the settled frame as an ordinary static mesh.
"""
import time
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

scene = C.reset()
scene.frame_start, scene.frame_end = 1, 72          # three seconds at 24 fps

t = G.new_tree("DebrisSim", inputs=[("Geometry", "GEOMETRY"), ("Gravity", "FLOAT", -9.81),
                                    ("Bounce", "FLOAT", 0.35, 0.0, 1.0)])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
N = lambda idname, **kw: G.node(t, idname, **kw)

# Start state (frame 1 only): 60 points in a 3 x 3 m box, 2 to 5 m up.
pts = N("GeometryNodePoints", Count=60)
start = N("FunctionNodeRandomValue", data_type='FLOAT_VECTOR', Seed=4)
G.sock(start, "Min", kind='VECTOR').default_value = (-1.5, -1.5, 2.0)
G.sock(start, "Max", kind='VECTOR').default_value = (1.5, 1.5, 5.0)
t.links.new(G.sock(start, "Value", out=True, kind='VECTOR'), G.sock(pts, "Position"))

sim_in = t.nodes.new("GeometryNodeSimulationInput")
sim_out = t.nodes.new("GeometryNodeSimulationOutput")
sim_in.pair_with_output(sim_out)                     # state item Item_0: Geometry
G.link(t, pts, "Points", sim_in, "Item_0")

def vec_attr(name):
    return G.sock(N("GeometryNodeInputNamedAttribute", data_type='FLOAT_VECTOR', Name=name),
                  "Attribute", out=True, kind='VECTOR')

# 1. v += g * dt
g = N("ShaderNodeCombineXYZ")
G.link(t, IN, "Gravity", g, "Z")
g_dt = N("ShaderNodeVectorMath", operation='SCALE')
G.link(t, g, "Vector", g_dt, "Vector")
G.link(t, sim_in, "Delta Time", g_dt, "Scale")
v_new = N("ShaderNodeVectorMath", operation='ADD')
t.links.new(vec_attr("vel"), v_new.inputs[0])
G.link(t, g_dt, "Vector", v_new, "Vector_001")
store_v = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT_VECTOR', domain='POINT', Name="vel")
G.link(t, sim_in, "Item_0", store_v, "Geometry")
G.link(t, v_new, "Vector", store_v, "Value", b_kind='VECTOR')
# 2. p += v * dt
step = N("ShaderNodeVectorMath", operation='SCALE')
t.links.new(vec_attr("vel"), step.inputs[0])
G.link(t, sim_in, "Delta Time", step, "Scale")
move = N("GeometryNodeSetPosition")
G.link(t, store_v, "Geometry", move, "Geometry")
G.link(t, step, "Vector", move, "Offset")
# 3. Ground at z = 0.1 (the chunk radius): clamp position, reflect and damp velocity.
pos = N("ShaderNodeSeparateXYZ")
G.link(t, N("GeometryNodeInputPosition"), "Position", pos, "Vector")
below = N("FunctionNodeCompare", data_type='FLOAT', operation='LESS_THAN')
G.link(t, pos, "Z", below, "A", b_kind='VALUE')
G.sock(below, "B", kind='VALUE').default_value = 0.1
on_ground = N("ShaderNodeCombineXYZ")
G.link(t, pos, "X", on_ground, "X")
G.link(t, pos, "Y", on_ground, "Y")
G.sock(on_ground, "Z").default_value = 0.1
clamp = N("GeometryNodeSetPosition")
G.link(t, move, "Geometry", clamp, "Geometry")
G.link(t, below, "Result", clamp, "Selection")
G.link(t, on_ground, "Vector", clamp, "Position")
damp = N("ShaderNodeCombineXYZ")           # friction on x/y, bounce on z
G.sock(damp, "X").default_value = G.sock(damp, "Y").default_value = 0.6
neg = N("ShaderNodeMath", operation='MULTIPLY')
G.link(t, IN, "Bounce", neg, "Value")
G.sock(neg, "Value_001").default_value = -1.0
G.link(t, neg, "Value", damp, "Z")
v_hit = N("ShaderNodeVectorMath", operation='MULTIPLY')
t.links.new(vec_attr("vel"), v_hit.inputs[0])
G.link(t, damp, "Vector", v_hit, "Vector_001")
store_hit = N("GeometryNodeStoreNamedAttribute", data_type='FLOAT_VECTOR', domain='POINT', Name="vel")
G.link(t, clamp, "Geometry", store_hit, "Geometry")
G.link(t, below, "Result", store_hit, "Selection")
G.link(t, v_hit, "Vector", store_hit, "Value", b_kind='VECTOR')
G.link(t, store_hit, "Geometry", sim_out, "Item_0")

# After the zone: a chunk of scrap on every point, with a stable random yaw.
chunk = N("GeometryNodeMeshCube", Size=(0.3, 0.2, 0.2))
yaw = N("FunctionNodeRandomValue", data_type='FLOAT_VECTOR', Seed=9)
G.sock(yaw, "Max", kind='VECTOR').default_value = (0.3, 0.3, 6.28)
inst = N("GeometryNodeInstanceOnPoints")
G.link(t, sim_out, "Item_0", inst, "Points")
G.link(t, chunk, "Mesh", inst, "Instance")
t.links.new(G.sock(yaw, "Value", out=True, kind='VECTOR'), G.sock(inst, "Rotation"))
real = N("GeometryNodeRealizeInstances")
G.link(t, inst, "Instances", real, "Geometry")
G.link(t, real, "Geometry", OUT, "Geometry")
G.arrange(t)

ob = C.mesh_object("SM_DebrisSettled", bpy.data.meshes.new("empty"))
mod = G.add_modifier(ob, t)

def heights():
    me = G.evaluated_mesh(ob)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    G.clear(ob)
    return co.reshape(-1, 8, 3)[:, :, 2].mean(axis=1)      # 8 verts per chunk

# Simulations advance one frame at a time: step through in order.
t0 = time.perf_counter()
for f in range(1, 73):
    scene.frame_set(f)
    if f in (1, 12, 24, 48, 72):
        h = heights()
        print(f"frame {f:2d}: mean height {h.mean():5.2f} m, highest {h.max():5.2f} m, "
              f"resting {np.sum(h < 0.12):2d}/60")
print(f"stepped 72 frames in {time.perf_counter() - t0:.2f} s")

# Bake the zone (Simulation Output > Bake in the UI), then prove the bake is used.
with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
    bpy.ops.object.simulation_nodes_cache_bake(selected=True)
b = mod.bakes[0]
print(f"baked node '{b.node.name}': target {mod.bake_target}, frames "
      f"{scene.frame_start}-{scene.frame_end}")
G.set_input(mod, "Gravity", 0.0)            # would freeze the debris if re-simulated
scene.frame_set(72)
print(f"after bake, gravity set to 0: frame 72 mean height {heights().mean():.2f} m (baked)")
with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
    bpy.ops.object.simulation_nodes_cache_delete(selected=True)
for f in range(1, 73):
    scene.frame_set(f)
print(f"bake deleted, re-simulated with gravity 0: {heights().mean():.2f} m (floating)")
G.set_input(mod, "Gravity", -9.81)
for f in range(1, 73):
    scene.frame_set(f)

# Ship the settled frame: apply the modifier at frame 72, export a static mesh.
C.apply_all_modifiers(ob)
path = C.work("debris_settled.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB')
print(f"static mesh: {len(ob.data.vertices)} verts, {C.tri_count(ob)} tris -> work/debris_settled.glb")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch03_debris.blend"))   # for the figure script
```
```text
frame  1: mean height  3.72 m, highest  4.94 m, resting  0/60
frame 12: mean height  2.60 m, highest  3.82 m, resting  0/60
frame 24: mean height  0.11 m, highest  0.24 m, resting 56/60
frame 48: mean height  0.10 m, highest  0.10 m, resting 60/60
frame 72: mean height  0.10 m, highest  0.10 m, resting 60/60
stepped 72 frames in 0.02 s
baked node 'Simulation Output': target PACKED, frames 1-72
after bake, gravity set to 0: frame 72 mean height 0.10 m (baked)
bake deleted, re-simulated with gravity 0: 3.72 m (floating)
static mesh: 480 verts, 720 tris -> work/debris_settled.glb
```

The first five rows are the simulation: everything starts between 2 and 5 m up, falls under gravity, and by frame 24 (one second) 56 of 60 chunks are resting; by frame 48 all are. Stepping 72 frames takes a few hundredths of a second because the zone only moves 60 points; the chunks are instanced on the points after the zone, so the expensive geometry never enters the simulation state. That pattern (simulate light proxies, dress them afterwards) scales to thousands of pieces.

Two limitations are deliberate and worth stating. The chunks do not collide with each other, only with the ground, so a few interpenetrate where their points land close together; for scattered debris seen from a mech's cockpit this is invisible, and checking it needs an Index of Nearest or a grid-based neighbor search inside the zone. And the ground is a plane: to settle debris on terrain, sample the terrain's height with **Raycast** or **Sample Nearest Surface** inside the zone instead of comparing with a constant.

Simulation zones only work in the **Modifier** context. The manual's node tools page lists the simulation zone (and the Viewer node) among the nodes that tools do not support.

## 3.5 Baking a simulation for export

An unbaked simulation is a cache that lives in memory and is rebuilt whenever an input changes. For a game asset you want the opposite: a fixed result that does not depend on anyone scrubbing the timeline. **Baking** writes the simulation state for every frame in the range and from then on Blender reads the bake instead of simulating.

In the UI, baking lives in the **Simulation Nodes** panel of the **Physics** properties; the manual notes that it bakes all simulations in all modifiers of the selected objects. The script uses the same operator, `bpy.ops.object.simulation_nodes_cache_bake(selected=True)`, and then proves the bake is used: it sets Gravity to 0 (which would leave everything floating if Blender re-simulated) and frame 72 still reads 0.10 m. Deleting the bake with `simulation_nodes_cache_delete` and stepping again gives the floating 3.72 m, so the earlier value really came from the bake.

Each modifier lists its bakes in `mod.bakes`, one per bakeable node, and `mod.bake_target` chooses where the data goes: `PACKED` (inside the `.blend`, the default here) or `DISK` (files in `mod.bake_directory`). Packed bakes travel with the file, which suits small level-dressing jobs; disk bakes keep large simulations out of the `.blend` and out of version control, which chapter 18's repository rules require for anything over a few megabytes.

For export, bake, go to the settled frame and apply the modifier. The script applies at frame 72 and exports a 480-vertex, 720-triangle static mesh. Nothing in the `.glb` knows there was ever a simulation. If you need the same settled result as separate pieces (for physics props in the engine), skip the Realize Instances node, apply, and separate by loose parts; chapter 4 discusses the realize-or-instance decision for export.

Blender also has a **Bake** node (`GeometryNodeBake`) that freezes the result of any part of a tree, not only a simulation. It is worth knowing when a tree has an expensive, rarely changing branch, but this chapter does not use it.

## 3.6 For Each Geometry Element: one collision hull per piece

The for-each zone runs its contents once for each element of a domain (points, edges, faces, curves, instances or layers). Its input node gives the element's **Index** and, for every domain except face corners, an **Element** output: the input geometry cut down to just that element. Whatever is connected to the output node's **Generated** items is joined across all iterations; **Main** items instead become attributes on the main output geometry, one value per element.

The motivating job is collision. A scrap pile made of concave pieces (rings, L-brackets, bent plates) needs one convex hull per piece, because a physics engine can only use convex shapes and one hull around a whole pile is a useless blob. Convex Hull applied to the realized pile gives exactly that blob. Put the same node inside a for-each zone over the **Instance** domain and each piece gets its own hull.

```python
# file: ch03_foreach_hulls.py
"""Chapter 3: per-piece collision hulls with a For Each Geometry Element zone.

A pile of concave scrap pieces (rings, brackets, bent plates) needs one convex
hull per piece. Convex Hull on the whole pile gives one useless blob; running
it inside a For Each zone over the Instance domain gives one hull per piece.
"""
import bpy
import bmesh
import adv_common as C
import ch02_gnkit as G

C.reset()
t = G.new_tree("ScrapHulls", inputs=[("Geometry", "GEOMETRY"), ("Show", "INT", 2, 0, 2)])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
N = lambda idname, **kw: G.node(t, idname, **kw)

# Three concave pieces.
ring = N("GeometryNodeCurveToMesh")
G.link(t, N("GeometryNodeCurvePrimitiveCircle", Radius=0.25, Resolution=16), "Curve", ring, "Curve")
G.link(t, N("GeometryNodeCurvePrimitiveCircle", Radius=0.04, Resolution=6), "Curve", ring, "Profile Curve")
arm_a = N("GeometryNodeMeshCube", Size=(0.5, 0.15, 0.05))
arm_b = N("GeometryNodeTransform")
G.link(t, N("GeometryNodeMeshCube", Size=(0.05, 0.15, 0.4)), "Mesh", arm_b, "Geometry")
G.sock(arm_b, "Translation").default_value = (-0.225, 0, 0.175)
bracket = N("GeometryNodeJoinGeometry")
G.link(t, arm_a, "Mesh", bracket, "Geometry")
G.link(t, arm_b, "Geometry", bracket, "Geometry")
plate = N("GeometryNodeMeshGrid", Size_X=0.6, Size_Y=0.4, Vertices_X=8, Vertices_Y=4)
bend_x = N("ShaderNodeSeparateXYZ")
G.link(t, N("GeometryNodeInputPosition"), "Position", bend_x, "Vector")
sq = N("ShaderNodeMath", operation='MULTIPLY')
G.link(t, bend_x, "X", sq, "Value")
G.link(t, bend_x, "X", sq, "Value_001")
lift = N("ShaderNodeCombineXYZ")
G.link(t, sq, "Value", lift, "Z")
bent = N("GeometryNodeSetPosition")
G.link(t, plate, "Mesh", bent, "Geometry")
G.link(t, lift, "Vector", bent, "Offset")

# Pieces -> instance list; scatter 24 of them with random piece, yaw and spacing.
kinds = N("GeometryNodeGeometryToInstance")
for src, key in ((ring, "Mesh"), (bracket, "Geometry"), (bent, "Geometry")):
    G.link(t, src, key, kinds, "Geometry")
spots = N("GeometryNodeDistributePointsOnFaces", distribute_method='POISSON', Seed=3)
G.link(t, N("GeometryNodeMeshGrid", Size_X=4.0, Size_Y=4.0), "Mesh", spots, "Mesh")
G.sock(spots, "Distance Min").default_value = 0.7
G.sock(spots, "Density Max").default_value = 3.0
pick = N("FunctionNodeRandomValue", data_type='INT', Seed=5)
G.sock(pick, "Max", kind='INT').default_value = 2
yaw = N("FunctionNodeRandomValue", data_type='FLOAT_VECTOR', Seed=6)
G.sock(yaw, "Max", kind='VECTOR').default_value = (0, 0, 6.28)
inst = N("GeometryNodeInstanceOnPoints")
G.link(t, spots, "Points", inst, "Points")
G.link(t, kinds, "Instances", inst, "Instance")
G.sock(inst, "Pick Instance").default_value = True
t.links.new(G.sock(pick, "Value", out=True, kind='INT'), G.sock(inst, "Instance Index"))
t.links.new(G.sock(yaw, "Value", out=True, kind='VECTOR'), G.sock(inst, "Rotation"))

# One hull per piece: For Each over the Instance domain.
fe_in = t.nodes.new("GeometryNodeForeachGeometryElementInput")
fe_out = t.nodes.new("GeometryNodeForeachGeometryElementOutput")
fe_in.pair_with_output(fe_out)
fe_out.domain = 'INSTANCE'
G.link(t, inst, "Instances", fe_in, "Geometry")
hull = N("GeometryNodeConvexHull")
G.link(t, fe_in, "Element", hull, "Geometry")         # Element: just this instance
G.link(t, hull, "Convex Hull", fe_out, "Generation_0")
per_piece = N("GeometryNodeRealizeInstances")
G.link(t, fe_out, "Generation_0", per_piece, "Geometry")
# The naive version for comparison: one hull around everything.
flat = N("GeometryNodeRealizeInstances")
G.link(t, inst, "Instances", flat, "Geometry")
blob = N("GeometryNodeConvexHull")
G.link(t, flat, "Geometry", blob, "Geometry")
# Index Switch: 0 = the pile itself, 1 = one blob hull, 2 = a hull per piece.
choose = N("GeometryNodeIndexSwitch", data_type='GEOMETRY')
choose.index_switch_items.new()                       # a third input, Item_2
G.link(t, IN, "Show", choose, "Index")
G.link(t, flat, "Geometry", choose, "Item_0")
G.link(t, blob, "Convex Hull", choose, "Item_1")
G.link(t, per_piece, "Geometry", choose, "Item_2")
G.link(t, choose, "Output", OUT, "Geometry")
G.arrange(t)

pile = C.mesh_object("UCX_ScrapPile", bpy.data.meshes.new("empty"))
mod = G.add_modifier(pile, t)

def islands(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, count, sizes = set(), 0, []
    for v in bm.verts:
        if v in seen:
            continue
        count, stack, faces = count + 1, [v], set()
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            faces.update(x.link_faces)
            stack.extend(e.other_vert(x) for e in x.link_edges)
        sizes.append(sum(len(f.verts) - 2 for f in faces))
    bm.free()
    return count, sizes

labels = ("The pile as rendered", "Convex Hull on the whole pile", "For Each: a hull per piece")
for show, label in enumerate(labels):
    G.set_input(mod, "Show", show)
    me = G.evaluated_mesh(pile)
    n, tris = islands(me)
    G.clear(pile)
    print(f"{label:30s}: {n:2d} island(s), {sum(tris):5d} tris, per island {min(tris)}-{max(tris)}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch03_hulls.blend"))    # for the figure script
```
```text
The pile as rendered          : 20 island(s),  1800 tris, per island 12-192
Convex Hull on the whole pile :  1 island(s),   134 tris, per island 134-134
For Each: a hull per piece    : 16 island(s),   928 tris, per island 20-92
```

Read the island counts carefully. The pile has 20 mesh islands but only 16 pieces: each L-bracket is two boxes that touch without sharing vertices, so it counts as two islands. The for-each version produces exactly 16 hulls, one per instance, which is what a physics engine wants: each piece gets a convex shape of its own. How the hulls reach the engine (one object per hull, or one object with several convex islands) depends on the engine's import rules; book one's section 5.5 covered the naming conventions, and chapter 4 exports hulls from a generator. The single blob hull has only 134 triangles, cheaper than any per-piece version, but it fills the whole space between pieces with an invisible wall, so the player's mech would hover on air over the gaps. The per-piece hulls cost 928 triangles in total, 20 to 92 each; chapter 4 shows how to cap that with a decimation step and a per-hull triangle budget.

The manual is blunt about performance: the zone is meant for generating large or complex geometry per element, and for many tiny elements it will likely always be slower than working on the whole geometry at once. Splitting a mesh into thousands of single-face Elements is expensive, and the **Element** output is only computed when something uses it. If a job can be written as fields over the whole geometry, write it that way. Use the zone when the operation genuinely needs a separate geometry per element, as Convex Hull does.

One detail about **Element** on the Instance domain: it is a geometry that holds one instance, not a mesh. Convex Hull accepts that, which is why the script above works, but nodes that read the mesh component directly (Bounding Box, Domain Size and most mesh read nodes) see no points until you add a **Realize Instances** inside the zone. Exercise 3 runs into exactly this.

<figure markdown="span">
  ![Three zones in the Scrapyard Outpost. Left: a repeat zone stacks six crates, each placed on the top of the stack so far. Middle: a simulation zone dropped 60 scrap chunks, which were baked and applied at the settled frame. Right: a for-each zone wraps each piece of a concave scrap pile (steel) in its own convex collision hull (blue).](images/blender-advanced/fig_ch03_zones.png){ loading=lazy }
  <figcaption>Three zones in the Scrapyard Outpost. Left: a repeat zone stacks six crates, each placed on the top of the stack so far. Middle: a simulation zone dropped 60 scrap chunks, which were baked and applied at the settled frame. Right: a for-each zone wraps each piece of a concave scrap pile (steel) in its own convex collision hull (blue).</figcaption>
</figure>

## 3.7 Switches: Index Switch and Menu Switch

The hull script ends with an **Index Switch**: an integer chooses which of its inputs passes through. It is the right choice when the index comes from data (a random value, an iteration) and items are added from Python with `index_switch_items.new()`. As an artist-facing control, an integer is poor: nobody remembers that 2 means "hulls per piece".

The **Menu Switch** solves that. It has a **Menu** input and one input per named entry, plus one Boolean output per entry that is true for the selected one. Connect its Menu socket to the Group Input and the modifier panel shows a dropdown with the entry names. The manual adds two behaviors that make it the better control: like every switch it evaluates only the active input, and it also hides any group input that only feeds inactive entries, even through other switch nodes, so the modifier panel shows only settings that matter for the chosen mode.

The ScrapDent tool in section 3.10 uses a Menu Switch with entries Dent, Bulge and Crumple. Two scripting details came out of building it:

- `menu.enum_items.new(name)` adds an entry; the input socket's **name** is the entry name, but its **identifier** keeps counting (`Item_2`, `Item_3` and so on after `enum_items.clear()`), so look entry sockets up by name.
- A menu input on a modifier is set with the entry name as a string. The kit's `G.set_input(mod, "Mode", "Crumple")` works unchanged.

One trap from the manual: connecting two different Menu Switch nodes to the same menu socket is a conflict, even if their entries match. Wrap the switch in a node group and reuse the group, and the conflict goes away.

## 3.8 Lists, bundles and closures

Blender 5.x added socket types that are not geometry and not fields. In 5.3.1 they are real and scriptable, and the script below runs all three. Their purpose is structure, not new geometry operations.

| Type | What it holds | Nodes confirmed in 5.3.1 (Python name) |
| --- | --- | --- |
| List | An ordered sequence of values of one type, including geometries | Combine List (`GeometryNodeCombineList`), Field to List, Get List Item, List Length, Sort List, Filter List, Closure to List |
| Bundle | Named values of mixed types through one socket, like a struct | Combine Bundle (`NodeCombineBundle`), Separate Bundle, Get Bundle Item, Store Bundle Item, Join Bundle, plus Get and Set Geometry Bundle |
| Closure | A piece of node graph passed into a group and called there | Closure zone (`NodeClosureInput`/`NodeClosureOutput`), Evaluate Closure (`NodeEvaluateClosure`) |

The test case is **ScrapRow**, a group that lines up scrap pieces. It has three inputs besides Geometry. **Kit** is a list of geometries (a crate, a barrel and a rock), made by a Combine List node set to Geometry; the interface socket's `structure_type` is set to `'LIST'`. **Settings** is a bundle with Count, Spacing and Piece, unpacked inside the group with Separate Bundle items of the same names. **Profile** is a closure that takes X (meters along the row) and returns a height; the caller builds two closures, flat and hill, and switches between them.

```python
# file: ch03_lists_bundles.py
"""Chapter 3: lists, bundles and closures, the 5.x data types, on a scrap row.

ScrapRow places a row of scrap pieces. It takes three non-geometry inputs:
a list of kit pieces (Combine List of geometries), a bundle of settings
(Count, Spacing, Piece) through one socket, and a closure that decides the
height profile of the row. The caller swaps closures without touching ScrapRow.
"""
import bpy
import numpy as np
import adv_common as C
import ch02_gnkit as G

C.reset()

# ---- ScrapRow: the reusable group.
row = G.new_tree("ScrapRow", modifier=False, inputs=[("Geometry", "GEOMETRY")])
for nm, st in (("Kit", "NodeSocketGeometry"), ("Settings", "NodeSocketBundle"),
               ("Profile", "NodeSocketClosure")):
    item = row.interface.new_socket(nm, in_out="INPUT", socket_type=st)
row.interface.items_tree["Kit"].structure_type = 'LIST'      # a list of geometries
I, O = row.nodes["IN"], row.nodes["OUT"]
R = lambda idname, **kw: G.node(row, idname, **kw)

sep = R("NodeSeparateBundle")               # unpack by name: Count, Spacing, Piece
for kind, nm in (('INT', "Count"), ('FLOAT', "Spacing"), ('INT', "Piece")):
    sep.bundle_items.new(kind, nm)
row.links.new(G.sock(I, "Settings", out=True), sep.inputs["Bundle"])
pick = R("GeometryNodeListGetItem", socket_type='GEOMETRY')
row.links.new(G.sock(I, "Kit", out=True), pick.inputs["List"])
G.link(row, sep, "Piece", pick, "Index")
count_kit = R("GeometryNodeListLength", data_type='GEOMETRY')
row.links.new(G.sock(I, "Kit", out=True), count_kit.inputs["List"])

line = R("GeometryNodeMeshLine")
G.link(row, sep, "Count", line, "Count")
step = R("ShaderNodeCombineXYZ")
G.link(row, sep, "Spacing", step, "X")
G.link(row, step, "Vector", line, "Offset")
pts = R("GeometryNodeMeshToPoints")
G.link(row, line, "Mesh", pts, "Mesh")
# The closure maps x (metres along the row) to a height; Evaluate Closure runs it
# per point because its input is a field.
ev = R("NodeEvaluateClosure")
ev.input_items.new('FLOAT', "X")
ev.output_items.new('FLOAT', "Height")
row.links.new(G.sock(I, "Profile", out=True), ev.inputs["Closure"])
px = R("ShaderNodeSeparateXYZ")
G.link(row, R("GeometryNodeInputPosition"), "Position", px, "Vector")
G.link(row, px, "X", ev, "X")
up = R("ShaderNodeCombineXYZ")
G.link(row, ev, "Height", up, "Z")
lift = R("GeometryNodeSetPosition")
G.link(row, pts, "Points", lift, "Geometry")
G.link(row, up, "Vector", lift, "Offset")
inst = R("GeometryNodeInstanceOnPoints")
G.link(row, lift, "Geometry", inst, "Points")
G.link(row, pick, "Value", inst, "Instance")
real = R("GeometryNodeRealizeInstances")
G.link(row, inst, "Instances", real, "Geometry")
store = R("GeometryNodeStoreNamedAttribute", data_type='INT', domain='POINT', Name="kit_size")
G.link(row, real, "Geometry", store, "Geometry")
G.link(row, count_kit, "Length", store, "Value", b_kind='INT')
G.link(row, store, "Geometry", O, "Geometry")
G.arrange(row)

# ---- The caller: builds the kit list, the bundle and one of two closures.
t = G.new_tree("RowCaller", inputs=[("Geometry", "GEOMETRY"), ("Piece", "INT", 0),
                                    ("Hill", "BOOL", False)])
IN, OUT = t.nodes["IN"], t.nodes["OUT"]
T = lambda idname, **kw: G.node(t, idname, **kw)
kit = T("GeometryNodeCombineList", data_type='GEOMETRY')
kit.combine_list_items.new()
kit.combine_list_items.new()
G.link(t, T("GeometryNodeMeshCube", Size=(0.5, 0.5, 0.5)), "Mesh", kit, "Item_0")      # crate
G.link(t, T("GeometryNodeMeshCylinder", Vertices=12, Radius=0.25, Depth=0.8), "Mesh", kit, "Item_1")  # barrel
G.link(t, T("GeometryNodeMeshIcoSphere", Radius=0.3, Subdivisions=1), "Mesh", kit, "Item_2")  # rock
cb = T("NodeCombineBundle")
for kind, nm in (('INT', "Count"), ('FLOAT', "Spacing"), ('INT', "Piece")):
    cb.bundle_items.new(kind, nm)
cb.inputs["Count"].default_value = 6
cb.inputs["Spacing"].default_value = 0.8
G.link(t, IN, "Piece", cb, "Piece")

def closure(build):
    """A Closure zone X -> Height; build(t, x_socket) returns the height socket."""
    ci, co = T("NodeClosureInput"), T("NodeClosureOutput")
    ci.pair_with_output(co)
    co.input_items.new('FLOAT', "X")
    co.output_items.new('FLOAT', "Height")
    t.links.new(build(G.sock(ci, "X", out=True)), G.sock(co, "Height"))
    return co

def flat(x):                                      # everything on the ground
    m = T("ShaderNodeMath", operation='MULTIPLY')
    t.links.new(x, m.inputs[0])
    m.inputs[1].default_value = 0.0
    return m.outputs[0]

def hill(x):                                      # a mound: 0.6 * sin(pi * x / 4)
    s = T("ShaderNodeMath", operation='MULTIPLY')
    t.links.new(x, s.inputs[0])
    s.inputs[1].default_value = 3.14159 / 4.0
    sn = T("ShaderNodeMath", operation='SINE')
    G.link(t, s, "Value", sn, "Value")
    a = T("ShaderNodeMath", operation='MULTIPLY')
    G.link(t, sn, "Value", a, "Value")
    G.sock(a, "Value_001").default_value = 0.6
    return a.outputs[0]

choose = T("GeometryNodeSwitch", input_type='CLOSURE')
G.link(t, IN, "Hill", choose, "Switch")
G.link(t, closure(flat), "Closure", choose, "False")
G.link(t, closure(hill), "Closure", choose, "True")
g = T("GeometryNodeGroup")
g.node_tree = row
t.links.new(kit.outputs["List"], g.inputs["Kit"])
t.links.new(cb.outputs["Bundle"], g.inputs["Settings"])
t.links.new(choose.outputs["Output"], g.inputs["Profile"])
G.link(t, g, "Geometry", OUT, "Geometry")
G.arrange(t)

ob = C.mesh_object("SM_ScrapRow", bpy.data.meshes.new("empty"))
mod = G.add_modifier(ob, t)
print(f"{'piece':>5s} {'profile':>7s} {'verts':>5s} {'kit':>3s}  per-piece base height (m)")
for piece, use_hill in ((0, False), (1, False), (2, False), (1, True)):
    G.set_input(mod, "Piece", piece)
    G.set_input(mod, "Hill", use_hill)
    me = G.evaluated_mesh(ob)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(6, -1, 3)                         # six pieces, equal vertex counts
    kit_size = G.attr_array(me, "kit_size")[0]
    G.clear(ob)
    base = co[:, :, 2].min(axis=1) - co[0, :, 2].min()
    print(f"{piece:5d} {'hill' if use_hill else 'flat':>7s} {co.size // 3:5d} {kit_size:3d}  "
          + " ".join(f"{b:4.2f}" for b in base))
print("warnings:", [w.message for w in mod.node_warnings] or "none")
```
```text
piece profile verts kit  per-piece base height (m)
    0    flat    48   3  0.00 0.00 0.00 0.00 0.00 0.00
    1    flat   144   3  0.00 0.00 0.00 0.00 0.00 0.00
    2    flat    72   3  0.00 0.00 0.00 0.00 0.00 0.00
    1    hill   144   3  0.00 0.35 0.57 0.57 0.35 0.00
warnings: none
```

What the run confirms:

- **Lists of geometry work as a kit.** Get List Item with index 0, 1 or 2 returns the crate (8 vertices per piece, 48 for six), the barrel (24 per piece) or the rock (12 per piece). List Length reports 3, stored as the `kit_size` attribute so Python can read it. A Combine List starts with one item; `combine_list_items.new()` adds the rest.
- **Bundles match by name.** The Separate Bundle inside ScrapRow has items named Count, Spacing and Piece, and it receives the Combine Bundle's values by those names. Adding a fourth setting later means one more item on each side, not a new socket threaded through every group in between. The manual describes **Sync Sockets** for keeping the two sides in step when the names differ.
- **Closures evaluate as fields.** Evaluate Closure's X input is connected to a Position-derived field, and the hill closure (0.6 sin(πx/4)) produced 0, 0.35, 0.57, 0.57, 0.35, 0 at x = 0, 0.8, ..., 4.0 m, exactly the expected values. ScrapRow never knew which profile it was running.

Where they fit in a game pipeline: bundles tidy interfaces of big generators (one Settings socket instead of fifteen), closures let a shared generator accept per-level rules (the manual's example is custom tree placement inside a terrain generator), and lists make a kit of pieces a single value you can pass around and index. None of them reach an exporter: by the time a modifier's result is exported, everything has been turned into geometry and attributes.

What this chapter does not cover, because it was not verified here: the Field to List, Filter List and Sort List nodes were only tried in a scratch test (Field to List with Count 8 and Sort List did produce a sorted list), **typed bundles** and Get Nested Bundle Paths were not run, and Closure to List was not run. Treat their exact behavior as something to check in the manual for your version before you build a tool on it.

## 3.9 Gizmos: controls in the viewport

A **gizmo** lets an artist change a node group input by dragging in the 3D viewport. 5.3.1 has three gizmo nodes: **Linear Gizmo** (`GeometryNodeGizmoLinear`: Value, Position, Direction, with arrow, cross or box draw styles), **Dial Gizmo** (`GeometryNodeGizmoDial`: Value, Position, Up, Screen Space, Radius) and **Transform Gizmo** (`GeometryNodeGizmoTransform`: a Matrix value with per-axis translation, rotation and scale toggles).

The manual's gizmo page explains the one idea that makes them work: the dependency runs both ways. The gizmo node's Value input is linked, directly or through math nodes, to the input it controls. Dragging the gizmo changes that input; changing the input moves the gizmo, but only if the gizmo's Position also depends on the value. Gizmos propagate backward through many math nodes and to group inputs, and a gizmo that reaches the group input of a modifier's tree is shown whenever that modifier is active. The node's **Transform** output should be joined into the geometry the gizmo controls, so Blender knows to move the gizmo with that geometry.

ScrapDent adds a Linear Gizmo whose Value is the Depth input, drawn as an arrow pointing down, and joins its Transform output into the result. Headless Blender has no viewport, so the script can only confirm that the tree evaluates with the gizmo in place and that it adds no geometry (the dent counts are the same with and without it); dragging it is something to try in the UI (exercise 4).

## 3.10 Node tools: a group as an Edit Mode command

A modifier runs on every evaluation and keeps the original mesh. A **node tool** runs once, when the artist invokes it, and writes its result into the mesh, like any operator. That makes tools the right shape for edits that should be permanent (dent these faces, align these vertices, add bolts here) and modifiers the right shape for anything you want to keep adjusting.

The manual's rules for tools:

- A group is a tool when its **Tool** usage is on (`tree.is_tool` in Python). It may be a modifier as well (`is_modifier`).
- It declares the modes and object types it supports: `is_mode_object`, `is_mode_edit`, `is_mode_sculpt`, `is_mode_paint` and `is_type_mesh`, `is_type_curve`, `is_type_pointcloud`, `is_type_grease_pencil`. In the UI these are popovers in the Geometry Node Editor's header when the editor's sub-type is **Tool**.
- Group inputs become settings in the **Adjust Last Operation** panel after the tool runs.
- Some nodes only work in tools: **Selection**, **Set Selection**, **Active Element**, **3D Cursor**, **Mouse Position**, **Viewport Transform**, **Face Set** and **Set Face Set**. Simulation zones and the Viewer node only work in modifiers.
- Running a tool on a mesh removes its shape keys. Do not run node tools on characters with blend shapes (chapter 12) unless you mean to rebuild them.

The script's design is the pattern to copy. All the logic lives in **ScrapDent_Core**, a group with neither flag set and a plain Boolean **Selection** input. Two thin wrappers use it: **ScrapDent_Test**, a modifier that passes "x > 0" as the selection so the logic can be tested headlessly, and **Scrap Dent**, the tool, which passes the **Selection** tool node (`GeometryNodeToolSelection`) so it acts on what the artist selected in Edit Mode. The standalone `bpy` module used for this book does not register the operator that runs node tools, so testing through a modifier wrapper is not just convenient here, it is the only way to run the logic in CI.

```python
# file: ch03_dent_tool.py
"""Chapter 3: one node group, three faces: a modifier test, a node tool, an asset.

ScrapDent pushes faces of a scrap panel in (Dent), out (Bulge) or both ways
(Crumple). The logic lives in a context-free core group so it can be tested
headless as a modifier; a thin wrapper turns it into a Node Tool that reads the
Edit Mode selection, and the wrapper is marked as an asset in a catalog.
"""
import os
import uuid
import bpy
import bmesh
import numpy as np
import adv_common as C
import ch02_gnkit as G

C.reset()

# ---- 1. The core group: no modifier or tool flags, a Selection field input.
core = G.new_tree("ScrapDent_Core", modifier=False, inputs=[
    ("Geometry", "GEOMETRY"), ("Selection", "BOOL", True),
    ("Depth", "FLOAT", 0.05, 0.0, 0.5), ("Seed", "INT", 0, 0, 10000)])
mode_item = core.interface.new_socket("Mode", in_out="INPUT", socket_type="NodeSocketMenu")
IN, OUT = core.nodes["IN"], core.nodes["OUT"]
N = lambda idname, **kw: G.node(core, idname, **kw)

# Menu Switch: one float per entry; the menu socket is exposed through Group Input.
menu = N("GeometryNodeMenuSwitch", data_type='FLOAT')
menu.enum_items.clear()
for name in ("Dent", "Bulge", "Crumple"):
    menu.enum_items.new(name)
core.links.new(G.sock(IN, "Mode", out=True), G.sock(menu, "Menu"))
noise = N("ShaderNodeTexNoise", Scale=6.0, Detail=2.0)
signed = N("ShaderNodeMapRange", From_Min=0.3, From_Max=0.7, To_Min=-1.0, To_Max=1.0)
G.link(core, noise, "Fac", signed, "Value", b_kind='VALUE')
# Entry sockets are named after the entries; their identifiers (Item_2...) keep
# counting after clear(), so look them up by name.
G.sock(menu, "Dent", kind='VALUE').default_value = -1.0       # inward
G.sock(menu, "Bulge", kind='VALUE').default_value = 1.0       # outward
G.link(core, signed, "Result", menu, "Crumple")               # both ways
# Seed shifts the noise by moving its sample position.
pos = N("GeometryNodeInputPosition")
shift = N("ShaderNodeVectorMath", operation='ADD')
G.link(core, pos, "Position", shift, "Vector")
sc = N("ShaderNodeCombineXYZ")
G.link(core, IN, "Seed", sc, "X")
G.link(core, IN, "Seed", sc, "Y")
G.link(core, sc, "Vector", shift, "Vector_001")
G.link(core, shift, "Vector", noise, "Vector")
# Falloff: full strength in the middle of the selection's noise blobs.
amount = N("ShaderNodeMath", operation='MULTIPLY')
G.link(core, menu, "Output", amount, "Value")
G.link(core, IN, "Depth", amount, "Value_001")
nfac = N("ShaderNodeMath", operation='MULTIPLY')
G.link(core, amount, "Value", nfac, "Value")
G.link(core, noise, "Fac", nfac, "Value_001")
off = N("ShaderNodeVectorMath", operation='SCALE')
G.link(core, N("GeometryNodeInputNormal"), "Normal", off, "Vector")
G.link(core, nfac, "Value", off, "Scale")
setp = N("GeometryNodeSetPosition")
G.link(core, IN, "Geometry", setp, "Geometry")
G.link(core, IN, "Selection", setp, "Selection")
G.link(core, off, "Vector", setp, "Offset")

# Gizmo: drag an arrow in the viewport to change Depth. The arrow sits at the
# panel's centre, pointing along -Z, and its Transform output joins the result.
giz = N("GeometryNodeGizmoLinear", draw_style='ARROW', color_id='PRIMARY')
G.link(core, IN, "Depth", giz, "Value")
G.sock(giz, "Direction").default_value = (0, 0, -1)
join = N("GeometryNodeJoinGeometry")
G.link(core, setp, "Geometry", join, "Geometry")
G.link(core, giz, "Transform", join, "Geometry")
# Warning: deep dents break the silhouette at game distances.
deep = N("FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
G.link(core, IN, "Depth", deep, "A", b_kind='VALUE')
G.sock(deep, "B", kind='VALUE').default_value = 0.2
warn = N("GeometryNodeWarning", warning_type='WARNING')
G.sock(warn, "Message").default_value = "Depth over 0.2 m: the dent will read as a hole at LOD1"
G.link(core, deep, "Result", warn, "Show")
G.link(core, join, "Geometry", OUT, "Geometry")
G.arrange(core)

# ---- 2. A modifier wrapper for testing: Selection = right half of the panel.
test = G.new_tree("ScrapDent_Test", inputs=[("Geometry", "GEOMETRY"),
                                            ("Depth", "FLOAT", 0.05), ("Seed", "INT", 0)])
test.interface.new_socket("Mode", in_out="INPUT", socket_type="NodeSocketMenu")
TI, TO = test.nodes["IN"], test.nodes["OUT"]
g = test.nodes.new("GeometryNodeGroup")
g.node_tree = core
half = G.node(test, "ShaderNodeSeparateXYZ")
G.link(test, G.node(test, "GeometryNodeInputPosition"), "Position", half, "Vector")
right = G.node(test, "FunctionNodeCompare", data_type='FLOAT', operation='GREATER_THAN')
G.link(test, half, "X", right, "A", b_kind='VALUE')
test.links.new(right.outputs["Result"], g.inputs["Selection"])
for name in ("Geometry", "Depth", "Seed", "Mode"):
    test.links.new(G.sock(TI, name, out=True), g.inputs[name])
G.link(test, g, "Geometry", TO, "Geometry")
G.arrange(test)

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=24, y_segments=24, size=0.5)   # a 1 m panel
panel = C.mesh_object("SM_ScrapPanel", bm)
mod = G.add_modifier(panel, test)
rest = np.array([v.co.z for v in panel.data.vertices])
print("menu items:", [e.name for e in menu.enum_items])
for mode in ("Dent", "Bulge", "Crumple"):
    G.set_input(mod, "Mode", mode)
    for depth in (0.05, 0.3):
        G.set_input(mod, "Depth", depth)
        me = G.evaluated_mesh(panel)
        dz = np.array([v.co.z for v in me.vertices]) - rest
        G.clear(panel)
        moved = np.abs(dz) > 1e-6
        warns = "; ".join(w.message for w in mod.node_warnings) or "-"
        print(f"{mode:8s} depth {depth:.2f}: moved {moved.sum():3d}/{len(dz)} verts, "
              f"z {dz.min():+.3f}..{dz.max():+.3f} m | {warns}")

# ---- 3. The Node Tool: same core, selection from Edit Mode.
tool = G.new_tree("Scrap Dent", modifier=False, inputs=[
    ("Geometry", "GEOMETRY"), ("Depth", "FLOAT", 0.05, 0.0, 0.5), ("Seed", "INT", 0)])
tool.interface.new_socket("Mode", in_out="INPUT", socket_type="NodeSocketMenu")
tool.is_tool = True
tool.is_mode_edit, tool.is_mode_object, tool.is_mode_sculpt = True, False, False
tool.is_type_mesh, tool.is_type_curve, tool.is_type_pointcloud = True, False, False
tool.description = "Dent, bulge or crumple the selected faces of a scrap panel"
XI, XO = tool.nodes["IN"], tool.nodes["OUT"]
tg = tool.nodes.new("GeometryNodeGroup")
tg.node_tree = core
sel = tool.nodes.new("GeometryNodeToolSelection")      # Edit Mode selection, tool-only
tool.links.new(sel.outputs["Boolean"], tg.inputs["Selection"])
for name in ("Geometry", "Depth", "Seed", "Mode"):
    tool.links.new(G.sock(XI, name, out=True), tg.inputs[name])
G.link(tool, tg, "Geometry", XO, "Geometry")
G.arrange(tool)
print(f"tool flags: is_tool={tool.is_tool} is_modifier={tool.is_modifier} "
      f"edit={tool.is_mode_edit} object={tool.is_mode_object} mesh={tool.is_type_mesh}")

# ---- 4. Package as an asset bundle: catalog file + marked group + saved file.
lib = C.work("OutpostAssets")
os.makedirs(lib, exist_ok=True)
cat_id = str(uuid.uuid5(uuid.NAMESPACE_URL, "scrapyard-outpost/Mesh"))   # stable across runs
with open(os.path.join(lib, "blender_assets.cats.txt"), "w") as f:
    f.write("# Blender asset catalog definition file\nVERSION 1\n\n"
            f"{cat_id}:Mesh:Mesh\n")
tool.asset_mark()
tool.asset_data.catalog_id = cat_id
tool.asset_data.description = tool.description
tool.asset_data.author = "Outpost tech art"
tool.asset_data.tags.new("scrap")
core.use_fake_user = True                  # not an asset, but must survive the save
path = os.path.join(lib, "scrap_tools.blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
print(f"saved {os.path.basename(path)}: {os.path.getsize(path) // 1024} KiB")

# From a fresh file, as another artist would: which data-blocks are assets?
C.reset()
with bpy.data.libraries.load(path, assets_only=True) as (src, _):
    print("assets in bundle:", src.node_groups)
with bpy.data.libraries.load(path) as (src, _):
    print("all node groups :", sorted(src.node_groups))
with bpy.data.libraries.load(path, link=True, assets_only=True) as (src, dst):
    dst.node_groups = src.node_groups
ng = bpy.data.node_groups["Scrap Dent"]
print(f"linked '{ng.name}': tool={ng.is_tool}, catalog ok={ng.asset_data.catalog_id == cat_id}, "
      f"tags={[t.name for t in ng.asset_data.tags]}, pulls in {sorted(n.name for n in bpy.data.node_groups)}")
```
```text
menu items: ['Dent', 'Bulge', 'Crumple']
Dent     depth 0.05: moved 300/625 verts, z -0.036..+0.000 m | -
Dent     depth 0.30: moved 300/625 verts, z -0.217..+0.000 m | Depth over 0.2 m: the dent will read as a hole at LOD1
Bulge    depth 0.05: moved 300/625 verts, z +0.000..+0.036 m | -
Bulge    depth 0.30: moved 300/625 verts, z +0.000..+0.217 m | Depth over 0.2 m: the dent will read as a hole at LOD1
Crumple  depth 0.05: moved 259/625 verts, z -0.014..+0.036 m | -
Crumple  depth 0.30: moved 259/625 verts, z -0.085..+0.217 m | Depth over 0.2 m: the dent will read as a hole at LOD1
tool flags: is_tool=True is_modifier=False edit=True object=False mesh=True
saved scrap_tools.blend: 103 KiB
assets in bundle: ['Scrap Dent']
all node groups : ['Scrap Dent', 'ScrapDent_Core', 'ScrapDent_Test']
linked 'Scrap Dent': tool=True, catalog ok=True, tags=['scrap'], pulls in ['Scrap Dent', 'ScrapDent_Core']
```

The test rows show each mode doing what its name says: Dent only moves vertices down (to -0.036 m at a Depth of 0.05, scaled by the noise), Bulge only up, Crumple both ways. Only the right half (300 of 625 vertices) moves, because that is the selection the test wrapper passed; Crumple moves fewer because the remapped noise is zero in a band of mid values. At Depth 0.3 the warning fires.

## 3.11 Packaging node groups as assets

A tool stays local to its `.blend` until it is an **asset**. The manual's sequence is: mark the group as an asset (right-click its name in the node editor header, **Mark as Asset**), which puts it in the Asset Browser's **Unassigned** catalog; move it into a catalog named after a menu so it appears at the end of that menu; then save the file into a folder that is registered as an asset library in **Preferences > File Paths > Asset Libraries**, and the tool is available in every file.

The script does the same from Python:

1. Writes `blender_assets.cats.txt` in the library folder with one catalog, `Mesh`, whose UUID is generated from a fixed name (`uuid5`) so it is the same on every run and every machine. Random UUIDs would give every rebuild a new catalog.
2. Calls `tool.asset_mark()` and fills `asset_data`: `catalog_id`, `description`, `author` and a `scrap` tag.
3. Sets `use_fake_user` on the core group. It is not an asset itself, but the tool depends on it, and a data-block with no users is not saved.
4. Saves `scrap_tools.blend` (103 KiB) into the library folder.
5. From a fresh, empty file, loads the library: with `assets_only=True` only `Scrap Dent` is listed, although the file holds three groups. Linking it pulls in its dependency, `ScrapDent_Core`, automatically, and the catalog ID and tag survive.

The same mechanics apply to modifier groups. Mark ScrapStack, the debris simulation and the hull generator as assets in an `Outpost/Generators` catalog, and level designers can drag them from the Asset Browser onto an object instead of appending from a file path. Chapter 18 builds the full asset library and its versioning rules; for now, two decisions matter. Ship one asset bundle per domain (tools, generators, materials) rather than one per asset, so dependencies stay together. And decide link versus append per asset: a linked generator updates for everyone when the library file changes, which is what you want for tools and what you may not want for a level that has already shipped.

## 3.12 Walkthrough: turning a group into a node tool by hand

1. Open a new file, select the default cube, and switch to the **Geometry Nodes** workspace.
2. In the Geometry Node Editor's header, change the **Node Tree Sub-Type** dropdown from Modifier to **Tool**, then click **New**. The manual notes that a group created in the Tool sub-type gets its Tool usage enabled automatically.
3. In the header, use the popovers for supported modes and object types to allow Edit Mode and Mesh only.
4. Build the minimal dent: **Shift+A > Geometry > Read > Selection** (the tool-only Selection node), **Shift+A > Geometry > Write > Set Position**, a **Geometry > Read > Normal** node into a **Utilities > Vector > Vector Math** node set to Scale, and the scaled vector into Set Position's Offset. Connect Selection's Boolean output to Set Position's Selection.
5. Open the sidebar (**N**), **Group** tab, and add a Float input called Depth with default -0.05. Connect it to the Scale input of the Vector Math node.
6. In the 3D viewport, **Tab** into Edit Mode, press **3** for face select, and select a few faces of the cube.
7. The tool is not an asset yet, so the manual says it appears in the viewport's **Non-Assets** menu. Run it there: the selected faces move inward by 5 cm, and the **Adjust Last Operation** panel (bottom left) shows Depth. Change it and the result updates.
8. In the node editor, right-click the group name in the header and choose **Mark as Asset**. Open an **Asset Browser** area: the group is in **Unassigned**. Create a catalog with the name of the viewport menu you want it in and drag the asset into it.
9. Press **Ctrl+Z** to undo the dent and note that the cube is a normal mesh again: unlike a modifier, a tool leaves no trace once applied except the changed geometry.

## 3.13 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Using a repeat zone for independent steps | Slow trees that get slower with every iteration | Use Instance on Points or fields; keep repeat zones for steps that depend on the previous one |
| Random values without the Iteration as ID | Every iteration draws the same random value | Feed Iteration (or Index) into the Random Value ID and keep a group-level Seed |
| Scrubbing a simulation backward or jumping frames | Results differ from a straight playback, or the simulation resets | Step forward from the start frame, then bake |
| Storing helper values as anonymous attributes in a simulation | Values vanish after the first frame | Store them as named attributes or add them as state items |
| Exporting an unbaked simulation | A different result each time someone touches the timeline | Bake, go to the final frame, apply, then export |
| For-each over thousands of tiny elements | A tree that takes seconds per update | Rewrite as fields over the whole geometry; use the zone for large per-element generation |
| Two Menu Switch nodes on one group input | A menu conflict error | Wrap the switch in a node group and reuse the group |
| Looking up menu entry sockets by identifier | KeyError or the wrong entry after editing the menu | Look them up by the entry name |
| Putting tool-only nodes (Selection, 3D Cursor) in a modifier | The node has no effect or warns | Keep logic in a core group with plain inputs; wrap it once for tools, once for modifiers |
| Reading mesh data from a for-each Element on the Instance domain | Zero sizes, zero counts, empty results | Realize Instances on the Element first |
| Marking a tool as an asset but not its dependencies' users | The saved file loses the core group | Give helper groups a fake user or mark them too |

## 3.14 Pro tips

- Write every zone with a small budget first: 3 iterations, 6 frames, 10 elements. Raise the numbers after the logic is right.
- Inside a simulation, move light proxies (points with attributes) and build heavy geometry after the zone.
- Put a Warning node on every exposed input that has a budget. It costs nothing and turns tribal knowledge into a message on the modifier.
- Prefer Menu Switch over Index Switch for anything an artist sets; prefer Index Switch when the index is computed.
- Keep tool and modifier wrappers thin. All the logic in one core group means one place to test and one place to fix.
- Generate catalog UUIDs deterministically from a name, so rebuilding a library never creates duplicate catalogs.
- Read `mod.node_warnings` in your export scripts and refuse to export when any Error is present.

## Exercises

1. **A chain.** Change the repeat stack into a chain of 12 links: each iteration adds a torus-like ring (a Curve Circle swept with a small circle profile, outer radius 0.06 m, wire radius 0.012 m) offset by a fixed pitch along X and rotated 90 degrees about X on every other link. Print the link count, the triangle count and the chain's length along X. Expected: 12 links and a length of 11 times the pitch plus one outer diameter.
2. **An age attribute.** Add a second state item to the debris simulation, a Float called Age, that starts at 0 and grows by Delta Time each frame, and store it on the points as `age`. Print the age at frames 1, 24 and 72 and explain why it is not 3.0 at frame 72. Then show that a value captured with Capture Attribute before the zone does not survive into frame 2 unless you add it to the state.
3. **Hull sizes as main outputs.** In the hull generator, add a Float **Main** item to the for-each zone that receives each hull's bounding-box volume, so the main output (the instances) carries one value per piece. Store it as a `hull_volume` instance attribute and print the range of values for each piece type. Expected: the ring's value hardly changes from copy to copy, because a ring's axis-aligned box is the same at any yaw, while the bracket's and the plate's vary by up to about 50 percent with their yaw. That is a reason to measure hulls in the piece's own space, not the world's.
4. **Gizmo in the viewport.** In the UI, add ScrapDent_Test to a subdivided plane, select the Linear Gizmo node, and drag the arrow. Then connect the gizmo's Position to a Combine XYZ whose Z is the negative Depth so the arrow follows the dent. Describe what changes when the Position depends on the value, and confirm the double link the manual describes.
5. **A generator library.** Write a script that rebuilds the ScrapStack group, marks it as an asset in a new catalog `Outpost/Generators` (add the line to the existing catalog file, keeping the `Mesh` one), saves `generators.blend` next to `scrap_tools.blend`, and registers the folder as an asset library in the session's preferences without saving them. From a fresh file, list the assets in both bundles. Then, in the UI, open an Asset Browser on that library and check that ScrapStack sits under Outpost > Generators and can be dragged onto an empty mesh object.
