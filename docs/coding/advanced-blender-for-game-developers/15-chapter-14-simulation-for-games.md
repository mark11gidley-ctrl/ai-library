# Chapter 14: Simulation for games


Blender has rigid bodies, cloth, soft bodies, a smoke and liquid solver, particles and hair. None of them runs in a game engine. What reaches the game is either the simulation's result, baked into keyframes, shape keys, bone animation, caches or textures, or a carefully prepared asset that the engine's own physics simulates at runtime. Choosing between those, and making the conversion cheap enough to ship, is the real work.

This chapter adds the Scrapyard Outpost's moving set pieces: a concrete wall panel that the Walker smashes through, a canvas banner flapping on a pole, exhaust smoke, and grass along the verge. The wall is fractured with a Voronoi script, simulated as rigid bodies and baked to one action with a slot per piece. The banner is simulated as cloth and converted three ways, with the cost and error of each measured. The smoke shows what Mantaflow caches cost, and the grass goes from hair particles to curves to game cards.

## 14.1 Engine simulation or baked simulation

| | Simulated in the engine | Baked in Blender |
| --- | --- | --- |
| Reacts to gameplay | Yes: hit position, direction, force | No: plays the same way every time |
| Visual quality | Limited by a frame budget of a few milliseconds | Limited only by bake time |
| Cost at runtime | CPU time every frame while active | Memory and bandwidth for the animation |
| Determinism | Varies with frame rate and platform unless the engine fixes its step | Identical on every machine; easy to network |
| Authoring | Tune in the engine with engine units and solvers | Tune in Blender, export, check in the engine |
| Typical use | Debris you can kick, ragdolls, vehicles, physics puzzles | Scripted set pieces, hero destruction, cinematic moments, cloth on static props |

Most games mix them. The Outpost's wall uses both: a pre-fractured asset whose pieces the engine simulates when the hit is unscripted, and a baked break for the scripted moment when the Walker first charges through. The banner is baked, because a looping flap on a static prop does not need to react to anything. The smoke becomes a flipbook (chapter 15), because shipping a volume simulation is rarely worth its memory.

## 14.2 Running project: fracturing the outpost wall

Blender used to bundle the **Cell Fracture** add-on. Its page on the extensions platform now says it "was part of Blender 4.1 bundled add-ons" and "is now offered as it is, with limited support"; it is not in Blender 5.3's bundled add-on list. You can install it from **Get Extensions**, but a fracture script of your own is short, deterministic, and runs in your pipeline without a dependency.

A **Voronoi fracture** splits a solid into cells, one per seed point: each cell is the region closer to its seed than to any other. For a convex solid such as a wall panel, a cell is easy to build: start from the whole panel and cut it with the plane halfway between this seed and every other seed, keeping the side nearer this seed. Each cut leaves a convex piece with one hole, which `bmesh.ops.holes_fill` closes.

```python
# file: ch14_fracture.py
"""Chapter 14: Voronoi fracture of an outpost wall panel with bmesh bisection."""
import random, time
import bpy, bmesh
from mathutils import Matrix, Vector
import adv_common as C

C.reset()
W, H, T = 2.0, 3.0, 0.25            # one kit wall: 2 m grid, 3 m tall, 25 cm thick
IMPACT = Vector((0.2, 0.0, 1.3))     # where the mech's shoulder hits

def wall_bmesh():
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(W, T, H), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, H / 2), verts=bm.verts)
    return bm

def seeds(n, rng):
    """Points inside the wall, denser near the impact: small chunks where it was hit."""
    pts = []
    while len(pts) < n:
        p = Vector((rng.uniform(-W / 2, W / 2), rng.uniform(-T / 2, T / 2), rng.uniform(0, H)))
        d = (p - IMPACT).length
        if rng.random() < 1.0 / (1.0 + 6.0 * d * d):      # falloff in acceptance
            pts.append(p)
    return pts

def cell(points, i):
    """The Voronoi cell of points[i] inside the wall: the box cut by the
    bisector plane against every other seed. Convex in, convex out, so each
    cut leaves a single hole that holes_fill can close."""
    bm = wall_bmesh()
    me = points[i]
    for j, other in enumerate(points):
        if j == i:
            continue
        no = (other - me).normalized()
        co = (me + other) / 2
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                     plane_co=co, plane_no=no, clear_outer=True)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            new = bmesh.ops.holes_fill(bm, edges=cut)["faces"]
            for f in new:
                f.material_index = 1            # interior material: the broken concrete
        if not bm.faces:
            break
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return bm

rng = random.Random(7)
pts = seeds(24, rng)
t = time.perf_counter()
outer = C.bsdf_color(bpy.data.materials.new("Wall_Outer"), (0.45, 0.42, 0.36), 0.8)
inner = C.bsdf_color(bpy.data.materials.new("Wall_Inner"), (0.62, 0.6, 0.55), 0.95)
coll = bpy.data.collections.new("Wall_Pieces")
bpy.context.scene.collection.children.link(coll)
vol = tris = 0
bad = []
for i in range(len(pts)):
    bm = cell(pts, i)
    if not bm.faces:
        bm.free(); continue
    v = bm.calc_volume()
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    ob = C.mesh_object(f"wall_piece_{i:02d}", bm, coll)
    ob.data.materials.append(outer)
    ob.data.materials.append(inner)
    # Origin at the piece's centre of mass, so rigid bodies spin naturally.
    centre = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
    ob.data.transform(Matrix.Translation(-centre))
    ob.location = centre
    ob["volume"] = v
    vol += v
    tris += sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if nonmanifold:
        bad.append(ob.name)
dt = time.perf_counter() - t
sizes = sorted(((ob.dimensions.length, ob.name) for ob in coll.objects))
print(f"{len(coll.objects)} pieces from {len(pts)} seeds in {dt * 1000:.0f} ms")
print(f"volume {vol:.4f} m3 vs wall {W * H * T:.4f} m3; {tris} triangles total; non-manifold pieces: {bad or 'none'}")
near = [ob for ob in coll.objects if (ob.location - IMPACT).length < 0.8]
far = [ob for ob in coll.objects if (ob.location - IMPACT).length >= 0.8]
avg = lambda obs: sum(o["volume"] for o in obs) / max(1, len(obs)) * 1000
print(f"pieces within 0.8 m of impact: {len(near)}, mean {avg(near):.0f} litres; "
      f"further out: {len(far)}, mean {avg(far):.0f} litres")
inner_faces = sum(1 for ob in coll.objects for p in ob.data.polygons if p.material_index == 1)
print(f"interior faces tagged for the broken-concrete material: {inner_faces}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch14_fracture.blend"))
```

```text
24 pieces from 24 seeds in 40 ms
volume 1.5000 m3 vs wall 1.5000 m3; 528 triangles total; non-manifold pieces: none
pieces within 0.8 m of impact: 16, mean 34 litres; further out: 8, mean 120 litres
interior faces tagged for the broken-concrete material: 146
```

The checks are the ones that matter for physics:

- **Volume is conserved exactly.** The 24 pieces add up to 1.5000 m3, the panel's volume, so no gaps and no overlaps. A fracture that loses or duplicates volume makes pieces pop apart or interpenetrate the moment simulation starts.
- **Every piece is closed (manifold).** Rigid body hulls, mass calculation and engine collision all assume closed shapes.
- **Pieces are smaller where it was hit.** Seeds are accepted with a probability that falls off with distance from the impact point, so the 16 pieces within 0.8 m of it average 34 litres while the 8 further out average 120. Real concrete breaks into fine fragments at the impact and large slabs further away, and the player reads the difference as force.
- **Interior faces have their own material.** The 146 new faces get material index 1, broken concrete with rougher, lighter color, so they can be textured differently from the painted outside. In production they get a triplanar or box-projected UV.
- **Origins sit at each piece's center**, so a piece spins about its middle rather than about the wall's origin.

Fracture cost is easy to budget. This panel went from 12 triangles to 528 across 24 pieces, about 22 triangles per piece. In an engine every piece is also a separate rigid body with its own transform, so keep piece counts in the tens per breakable, not hundreds. Add detail with a normal-mapped interior material rather than more seeds.

## 14.3 Rigid bodies and baking to keyframes

The simulation uses Blender's rigid body world (Bullet). The settings that matter here:

- **Collision shape: Convex Hull.** Voronoi cells are convex, so the hull is exact and much cheaper and more stable than **Mesh**. Engines use convex hulls for the same reason.
- **Mass from volume.** Each piece gets `volume x 2400 kg/m3`, about the density of concrete; 3,600 kg in total. Equal masses make small chips knock large slabs around unrealistically.
- **Start Deactivated.** Pieces sleep until something hits them, so the wall stands until the impact instead of settling and crumbling at frame 1.
- **A kinematic ram.** The Walker's shoulder is a passive body with **Animated** (`kinematic`) on, so its keyframed motion pushes the pieces. The manual warns that a passive object animated without that checkbox moves visually while "the physics engine will behave as if the Passive is still in its starting place".

The bake records the simulation as plain keyframes. **Object > Rigid Body > Bake to Keyframes** does this, but its implementation inserts keys through a keying operator that needs a 3D Viewport, and it fails when run in background mode. The script does the same steps by hand: run the simulation from its first frame, store every piece's world matrix per frame, remove the rigid bodies, and key the stored matrices.

```python
# file: ch14_rigid_bake.py
"""Chapter 14: simulate the wall breaking, bake it to keyframes, export it."""
import json, os, struct, time
import bpy, bmesh
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch14_fracture.blend"))
sc = bpy.context.scene
pieces = sorted(bpy.data.collections["Wall_Pieces"].objects, key=lambda o: o.name)
END = 72                                             # 3 seconds at 24 fps
sc.frame_start, sc.frame_end = 1, END

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=20)
ground = C.mesh_object("Ground", bm)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(0.7, 0.7, 0.9), verts=bm.verts)
ram = C.mesh_object("Ram", bm)                       # stands in for the Walker's shoulder

bpy.ops.rigidbody.world_add()
world = sc.rigidbody_world
world.substeps_per_frame, world.solver_iterations = 10, 10
world.point_cache.frame_start, world.point_cache.frame_end = 1, END

def add_body(ob, kind):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.rigidbody.object_add(type=kind)
    return ob.rigid_body

add_body(ground, 'PASSIVE')
rb = add_body(ram, 'PASSIVE')
rb.kinematic = True                                   # animated, pushes but is not pushed
ram.location = (0.2, -1.2, 1.3)
ram.keyframe_insert("location", frame=6)
ram.location = (0.2, 0.9, 1.3)
ram.keyframe_insert("location", frame=26)            # 2.1 m in 20 frames: 2.5 m/s, a mech jog
for p in pieces:
    rb = add_body(p, 'ACTIVE')
    rb.collision_shape = 'CONVEX_HULL'               # cells are convex, so this is exact
    rb.mass = p["volume"] * 2400                     # concrete, kg
    rb.friction, rb.restitution = 0.8, 0.05
    rb.use_margin, rb.collision_margin = True, 0.002
    rb.use_deactivation = rb.use_start_deactivated = True   # stand still until hit
print(f"{len(pieces)} active pieces, {sum(p.rigid_body.mass for p in pieces):.0f} kg in total")

# Bake to keyframes. Object > Rigid Body > Bake to Keyframes does exactly
# this, but it keys through an operator that needs a 3D Viewport, so it
# fails in background mode. The same steps by hand: run the simulation from
# its first frame, store world matrices, remove the bodies, key the matrices.
start = {p.name: p.matrix_world.translation.copy() for p in pieces}
t = time.perf_counter()
mats = []
for f in range(1, END + 1):
    sc.frame_set(f)                                  # the cache fills as frames advance
    mats.append({p.name: p.matrix_world.copy() for p in pieces})
sim = time.perf_counter() - t
bpy.ops.object.select_all(action='DESELECT')
for p in pieces:
    p.select_set(True)
bpy.context.view_layer.objects.active = pieces[0]
bpy.ops.rigidbody.objects_remove()
# One action for the whole event, one slot per piece: the exporter turns
# an action into one glTF animation, however many objects its slots drive.
act = bpy.data.actions.new("wall_break")
for p in pieces:
    p.animation_data_create()
    p.animation_data.action = act                    # slot is created at the first key
    p.rotation_mode = 'QUATERNION'
    prev = None
    for f, m in enumerate(mats, start=1):
        loc, rot, _ = m[p.name].decompose()
        if prev is not None and prev.dot(rot) < 0:   # keep quaternions on one hemisphere
            rot.negate()
        p.location, p.rotation_quaternion, prev = loc, rot, rot
        p.keyframe_insert("location", frame=f)
        p.keyframe_insert("rotation_quaternion", frame=f)
print(f"simulated {END} frames in {sim:.1f} s, keyed in {time.perf_counter() - t - sim:.1f} s; "
      f"rigid bodies left on pieces: {sum(1 for p in pieces if p.rigid_body)}")

sc.frame_set(END)
moved = [p for p in pieces if (p.matrix_world.translation - start[p.name]).length > 0.05]
fell = [p for p in pieces if p.matrix_world.translation.z < start[p.name].z - 0.5]
nkeys = sum(len(fc.keyframe_points) for L in act.layers for st in L.strips
            for cb in st.channelbags for fc in cb.fcurves)
print(f"after 3 s: {len(moved)} pieces moved, {len(fell)} fell more than 0.5 m, "
      f"{len(pieces) - len(moved)} still standing")
print(f"action '{act.name}': {len(act.slots)} slots, {nkeys} keys ({nkeys // len(pieces)} per piece)")
sc.frame_set(END - 1)
a = {p.name: p.matrix_world.translation.copy() for p in pieces}
sc.frame_set(END)
v = max((p.matrix_world.translation - a[p.name]).length * sc.render.fps for p in pieces)
print(f"fastest piece in the last frame: {v:.3f} m/s (settled if near zero)")

# Export: each piece is a node with its own translation and rotation channels.
for o in (ground, ram):
    o.hide_set(True)
bpy.ops.object.select_all(action='DESELECT')
for p in pieces:
    p.select_set(True)
def export(name, **kw):
    path = C.work(name)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, **kw)
    with open(path, "rb") as fh:
        fh.read(12)
        n, _ = struct.unpack("<II", fh.read(8))
        g = json.loads(fh.read(n))
    an = g.get("animations", [])
    k = sum(g["accessors"][s["input"]]["count"] for a in an for s in a["samplers"])
    print(f"{name:24s} {len(an)} animation(s), {sum(len(a['channels']) for a in an):3d} channels, "
          f"{k:5d} keyframes, {os.path.getsize(path) / 1024:4.0f} KB")

export("ch14_wall_static.glb", export_animations=False)     # for engine-side physics
export("ch14_wall_break.glb")
export("ch14_wall_break_step2.glb", export_frame_step=2)
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch14_wall_baked.blend"))
```

```text
24 active pieces, 3600 kg in total
simulated 72 frames in 0.1 s, keyed in 0.0 s; rigid bodies left on pieces: 0
after 3 s: 24 pieces moved, 20 fell more than 0.5 m, 0 still standing
action 'wall_break': 24 slots, 12096 keys (504 per piece)
fastest piece in the last frame: 0.131 m/s (settled if near zero)
ch14_wall_static.glb     0 animation(s),   0 channels,     0 keyframes,   57 KB
ch14_wall_break.glb      1 animation(s),  48 channels,  3456 keyframes,  115 KB
ch14_wall_break_step2.glb 1 animation(s),  48 channels,  1728 keyframes,   91 KB
```

The first version charged the ram at 5 m/s with a 12 m ground plane, and pieces left the ground at over 20 m/s and were still falling at frame 72. Two things fixed it: a 2.5 m/s charge (a jogging mech, not a missile) and a larger ground. At the end of the final run the fastest piece moves at 0.131 m/s, so the debris has come to rest. Check this number on every destruction bake: a piece still moving on the last frame either needs more frames or has escaped.

The bake writes all 24 pieces into **one action with 24 slots**, one per piece. This is chapter 13's slotted actions doing real work. Each piece's animation is still separate data, but the exporter merges animation by action, so the file holds one glTF animation called `wall_break` with 48 channels (translation and rotation per piece), which an engine plays and triggers as a single event. With one action per piece, the same export produced 24 separate animations that game code would have to start together.

<figure markdown="span">
  ![The outpost wall at frames 1, 20 and 72 of the baked break, and the banner at frames 1, 24 and 60 of its cloth simulation.](images/blender-advanced/fig_ch14_wall_banner.png){ loading=lazy }
  <figcaption>The outpost wall at frames 1, 20 and 72 of the baked break, and the banner at frames 1, 24 and 60 of its cloth simulation.</figcaption>
</figure>

The quaternion line in the bake (`prev.dot(rot) < 0`) matters too. A quaternion and its negative are the same rotation, and `decompose()` may return either. Keyed as-is, consecutive frames can flip sign, and interpolation between them takes the long way round, a piece doing a full spin between two frames. The built-in operator applies the same fix.

## 14.4 Shipping the destruction

| Option | What you export | Size here | Runtime |
| --- | --- | --- | --- |
| Pre-fractured asset, engine physics | 24 static pieces (plus the intact wall and convex collision in production) | 57 KB | Engine swaps the intact wall for pieces on impact and simulates them |
| Baked break | Pieces plus one 3-second animation | 115 KB | Plays a clip; no physics cost |
| Baked break, sampled every 2 frames | Same, half the keys | 91 KB | Same; fine for slow tumbles, loses sharp bounces |
| Alembic or vertex animation | Whole-mesh positions per frame | Large (see 14.6) | Cinematics, or chapter 15's vertex animation textures |

A common production pattern combines the first two: the baked break for the scripted moment, and the same pieces with engine physics for every other wall of the kit. A third pattern bakes the break and hands the pieces to engine physics at its last frame, so the rubble stays interactive afterwards.

Optimize Animation Size made no difference to the baked break (3,456 keys either way), because every piece moves for the whole clip. It only removes channels that never change. For destruction, savings come from the frame step, from ending the clip as soon as pieces settle, and from the engine's own animation compression.

## 14.5 Running project: a cloth banner

The banner is a 1 m by 1.6 m canvas, 459 vertices, pinned along its top edge to a pole and blown by a wind force field.

```python
# file: ch14_cloth.py
"""Chapter 14: a pinned cloth banner in the wind, cached, then turned into game data."""
import os, time
import bpy, bmesh
from mathutils import Matrix
import numpy as np
import adv_common as C

C.reset()
sc = bpy.context.scene
END = 72
sc.frame_start, sc.frame_end = 1, END
NX, NY, BW, BH = 16, 26, 1.0, 1.6                     # 1 x 1.6 m banner, ~6 cm cells

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=NX, y_segments=NY, size=0.5)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                 matrix=Matrix.Rotation(1.5708, 3, 'X'))
bmesh.ops.scale(bm, vec=(BW, 1, BH), verts=bm.verts)  # now in the XZ plane
bmesh.ops.translate(bm, vec=(0, 0, 3.0 - BH / 2), verts=bm.verts)   # top edge at 3 m
banner = C.mesh_object("Banner", bm)
co = np.array([v.co[:] for v in banner.data.vertices])
top = co[:, 2] > co[:, 2].max() - 1e-4
pin = banner.vertex_groups.new(name="pin")
pin.add([int(i) for i in np.flatnonzero(top)], 1.0, 'REPLACE')
print(f"banner: {len(co)} vertices, {len(banner.data.polygons)} quads, {top.sum()} pinned")

cloth = banner.modifiers.new("Cloth", 'CLOTH')
cs = cloth.settings
cs.vertex_group_mass = "pin"                          # Shape > Pin Group
cs.quality, cs.mass = 6, 0.005                        # Vertex Mass (kg): 459 x 0.005 = 2.3 kg
cs.air_damping, cs.bending_stiffness = 1.0, 0.5
cloth.point_cache.frame_start, cloth.point_cache.frame_end = 1, END

bpy.ops.object.effector_add(type='WIND', location=(0, -2, 2.2), rotation=(-1.5708, 0, 0))
wind = bpy.context.object                             # a force field blows along its local Z
wind.field.strength, wind.field.noise, wind.field.flow = 40.0, 2.0, 0.0
wind.field.seed = 7

t = time.perf_counter()
frames = []
for f in range(1, END + 1):
    sc.frame_set(f)
    ev = banner.evaluated_get(bpy.context.evaluated_depsgraph_get())
    frames.append(np.array([v.co[:] for v in ev.data.vertices]))
P = np.stack(frames)                                  # (frames, verts, 3)
print(f"simulated {END} frames in {time.perf_counter() - t:.1f} s; "
      f"free corner swings {np.ptp(P[:, np.argmin(co[:, 2] - co[:, 0]), 1]):.2f} m in Y; "
      f"pinned row moved {np.abs(P[:, top] - co[top]).max() * 1000:.1f} mm")
np.save(C.work("ch14_banner_frames.npy"), P)

# 1. Alembic: the whole evaluated mesh per frame, read by most engines and DCCs.
bpy.ops.object.select_all(action='DESELECT')
banner.select_set(True)
abc = C.work("ch14_banner.abc")
bpy.ops.wm.alembic_export(filepath=abc, start=1, end=END, selected=True, uvs=True)
print(f"Alembic: {os.path.getsize(abc) / 1024:.0f} KB for {END} frames")

# 2. Shape keys: one per sampled frame on a modifier-free copy, cross-faded
#    so exactly two neighbours are active at any time.
step = 6
keys = list(range(1, END + 1, step))
morph = C.mesh_object("Banner_Morph", banner.data.copy())
morph.shape_key_add(name="Basis")
kb = []
for f in keys:
    k = morph.shape_key_add(name=f"f{f:03d}", from_mix=False)
    k.data.foreach_set("co", P[f - 1].ravel())
    kb.append(k)
for i, k in enumerate(kb):
    for j, f in enumerate(keys):
        k.value = 1.0 if i == j else 0.0
        k.keyframe_insert("value", frame=f)
fcs = [fc for L in morph.data.shape_keys.animation_data.action.layers for st in L.strips
       for cb in st.channelbags for fc in cb.fcurves]
for fc in fcs:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
sc.frame_set(10)
mix = np.array([v.co[:] for v in morph.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
print(f"shape keys: {len(kb)} targets (every {step} frames); frame 10 is off the cloth by "
      f"{np.linalg.norm(mix - P[9], axis=1).max() * 1000:.0f} mm between samples")
bpy.ops.object.select_all(action='DESELECT')
morph.select_set(True)
glb = C.work("ch14_banner_morph.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True,
                          export_morph_normal=False)
print(f"glTF with {len(kb)} morph targets + weight animation: {os.path.getsize(glb) / 1024:.0f} KB")

# 3. Bones: a 3 x 4 grid of joints, bilinear weights (at most 4 per vertex),
#    each joint fitted to its weighted vertices by Kabsch (rigid least squares).
u = (co[:, 0] - co[:, 0].min()) / BW                  # 0..1 across
v = (co[:, 2].max() - co[:, 2]) / BH                  # 0 at the top, 1 at the bottom
GX, GY = 3, 4
wx = np.clip(1 - np.abs(u[:, None] * (GX - 1) - np.arange(GX)), 0, 1)
wy = np.clip(1 - np.abs(v[:, None] * (GY - 1) - np.arange(GY)), 0, 1)
Wt = (wy[:, :, None] * wx[:, None, :]).reshape(len(co), -1)   # (verts, 12), rows sum to 1

def fit(rest, pose, w):
    c0 = (w[:, None] * rest).sum(0) / w.sum()
    c1 = (w[:, None] * pose).sum(0) / w.sum()
    H = ((rest - c0) * w[:, None]).T @ (pose - c1)
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = c1 - R @ c0
    return M

err = []
for Pf in P:
    Ms = [fit(co, Pf, Wt[:, j]) for j in range(Wt.shape[1])]
    hom = np.c_[co, np.ones(len(co))]
    skinned = sum(Wt[:, j:j + 1] * (hom @ Ms[j].T)[:, :3] for j in range(len(Ms)))
    err.append(np.linalg.norm(skinned - Pf, axis=1))
err = np.array(err)
nb = GX * GY
print(f"bones: {nb} joints, max {int((Wt > 0).sum(1).max())} influences per vertex; "
      f"error mean {err.mean() * 1000:.1f} mm, 95th pct {np.percentile(err, 95) * 1000:.1f} mm, "
      f"max {err.max() * 1000:.1f} mm")
print(f"bone animation: {nb} joints x {END} frames x 28 B = {nb * END * 28 / 1024:.0f} KB "
      f"vs every vertex every frame: {len(co) * END * 12 / 1024:.0f} KB")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch14_cloth.blend"))
```

```text
banner: 459 vertices, 416 quads, 17 pinned
simulated 72 frames in 1.4 s; free corner swings 0.70 m in Y; pinned row moved 0.0 mm
Alembic: 1820 KB for 72 frames
shape keys: 12 targets (every 6 frames); frame 10 is off the cloth by 19 mm between samples
glTF with 12 morph targets + weight animation: 83 KB
bones: 12 joints, max 4 influences per vertex; error mean 9.9 mm, 95th pct 23.4 mm, max 48.4 mm
bone animation: 12 joints x 72 frames x 28 B = 24 KB vs every vertex every frame: 387 KB
```

The cloth settings, in **Physics Properties > Cloth**:

- **Shape > Pin Group** (`vertex_group_mass`) holds the 17 vertices of the top row in place. Pinned vertices follow the mesh (and its armature, if it has one), so a banner on a moving vehicle stays attached. The output confirms the pinned row moved 0.0 mm.
- **Vertex Mass** is per vertex, not per cloth. The first version used 0.12 kg, which sounds light, but 459 x 0.12 is a 55 kg rug that the wind could barely lift. 0.005 kg per vertex gives 2.3 kg of heavy canvas. Change the vertex count and you must change this value to keep the same total mass.
- **Quality** is solver steps per frame (6 here). Raise it when fast motion makes the cloth stretch or pass through colliders.
- The wind field has **Noise** for gusts and a fixed **Seed**. Without the seed, two runs of the same script gave corner swings of 0.70 and 0.77 m. Fix the seed so a bake is reproducible and a re-bake does not change a cinematic that was already approved.

The script samples the simulation by stepping frames, which fills Blender's memory cache. To keep a bake across sessions, use **Cache > Bake** in the cloth panel, which writes it to disk next to the saved .blend file (14.10).

## 14.6 Cloth to game data: three conversions

A cloth simulation is a position for every vertex on every frame. The script converts the banner three ways and measures each:

| Conversion | Data | Size here | Accuracy | Engine cost |
| --- | --- | --- | --- | --- |
| Alembic (`.abc`) | Every vertex, every frame | 1,820 KB for 72 frames | Exact | Streams vertex data; mostly for cinematics |
| Shape keys (morph targets) | 12 sampled frames, cross-faded | 83 KB glTF | 19 mm off at frame 10; 68 mm at the worst frame | Morph blending on the GPU |
| Bones | 12 joints, 4 influences | 24 KB of animation | 9.9 mm mean, 48 mm worst | Standard skinning, LODs and blending work |
| Raw positions, for scale | 459 x 72 x 12 bytes | 387 KB | Exact | Only as a texture (chapter 15) |

**Shape keys** are the simplest. Each sampled frame becomes a shape key, and the keys are cross-faded so exactly two neighbors are active at any time. Twelve keys for 72 frames means the motion between samples is a straight blend: 19 mm off at frame 10, and 68 mm at the worst frame of the clip (measured in the solution to exercise 3). More keys mean more accuracy and more memory (chapter 12's sparse accessors do not help here: every vertex moves).

**Bones** are what most games use for cloth on characters and props. Each joint gets a bilinear patch of the banner, so every vertex has at most four influences and the weights sum to one, as chapter 12 demands. For each frame, each joint's transform is fitted to its patch with the **Kabsch** method: the rigid rotation and translation that best map the rest positions onto the simulated ones, by least squares. The result follows the large folds with a mean error under 1 cm, and loses the small ripples, where the 48 mm worst case lives. That is usually the right trade: ripples can come back cheaply as a scrolling normal map. Building the actual armature from the fitted matrices is the bake of chapter 13, section 13.4.

**Alembic** keeps everything and costs the most, here 25 KB per frame for a small banner, because it stores positions plus normals and UVs per frame. Use it to move simulations between tools or into an engine's cinematic system, not for gameplay assets.

## 14.7 Soft bodies, briefly

Blender's **Soft Body** simulation (a modifier, like Cloth) treats the mesh's edges as springs and its vertices as masses. Its **Goal** settings pull vertices back toward their animated positions, weighted by a **Goal Vertex Group**, which makes it useful for secondary motion: a fuel bladder that wobbles, antennae that lag behind a moving mech, a jelly-like cable. Its edge settings (**Pull**, **Push**, **Bending**) control stiffness.

For games, treat soft bodies like cloth: bake the motion and convert it to bones or shape keys. Engines rarely offer a matching solver, and for secondary motion a few bones with a spring or jiggle component in the engine usually do the same job at runtime with far less authoring.

## 14.8 Smoke with Mantaflow

Mantaflow, Blender's smoke, fire and liquid solver, simulates on a voxel grid. **Object > Quick Effects > Quick Smoke** turns a selected mesh into a smoke flow and builds a domain around it. The domain's **Resolution Divisions** (`resolution_max`) sets the number of cells along the longest axis, and memory grows with its cube.

```python
# file: ch14_smoke.py
"""Chapter 14: set up Mantaflow smoke for the exhaust and estimate what a bake costs."""
import bpy, bmesh
import adv_common as C

C.reset()
sc = bpy.context.scene
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.15)
emitter = C.mesh_object("Exhaust", bm)              # the Walker's exhaust stack
emitter.location = (0, 0, 0.3)
bpy.ops.object.select_all(action='DESELECT')
emitter.select_set(True)
bpy.context.view_layer.objects.active = emitter
bpy.ops.object.quick_smoke()                         # adds a flow and a domain around it
domain = next(o for o in sc.objects if o.name != "Exhaust")
# Mantaflow in the bpy 5.3.1 Python module used for this book fails inside its
# own solver scripts and aborts the process, so the domain is kept from
# evaluating here and the bake is left to the Blender application.
for o in (domain, emitter):
    o.modifiers["Fluid"].show_viewport = o.modifiers["Fluid"].show_render = False
ds = domain.modifiers["Fluid"].domain_settings
fs = emitter.modifiers["Fluid"].flow_settings
print(f"quick_smoke: domain '{domain.name}' {tuple(round(d, 2) for d in domain.dimensions)} m, "
      f"flow {fs.flow_type} from {fs.flow_source}, domain {ds.domain_type}")
print(f"defaults: resolution_max {ds.resolution_max}, cache {ds.cache_type}, "
      f"data format {ds.cache_data_format}, noise {ds.use_noise}")

# Settings for a game-asset bake: small, short, no upres noise, then render
# the result to a flipbook (chapter 15) rather than shipping the volume.
ds.resolution_max = 32
ds.use_noise = False
ds.cache_type = 'ALL'
ds.cache_frame_start, ds.cache_frame_end = 1, 48
ds.cache_directory = C.work("ch14_smoke_cache")

# Rough cache size: the longest axis gets resolution_max cells, the others in
# proportion; a smoke frame stores several float grids (density, heat,
# velocity xyz, and more), before OpenVDB compression.
dims = sorted(domain.dimensions, reverse=True)
cells = [max(1, round(ds.resolution_max * d / dims[0])) for d in dims]
n = cells[0] * cells[1] * cells[2]
grids = 5
print(f"grid {cells[0]} x {cells[1]} x {cells[2]} = {n:,} cells; at {grids} float grids "
      f"about {n * grids * 4 / 1024:.0f} KB per frame uncompressed, "
      f"{n * grids * 4 * 48 / 1024 / 1024:.1f} MB for 48 frames")
for res in (64, 128):
    m = n * (res / ds.resolution_max) ** 3
    print(f"  at resolution {res}: {m * grids * 4 * 48 / 1024 / 1024:.0f} MB for 48 frames")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch14_smoke.blend"))
```

```text
quick_smoke: domain 'Smoke Domain' (2.29, 2.3, 4.3) m, flow SMOKE from MESH, domain GAS
defaults: resolution_max 32, cache REPLAY, data format OPENVDB, noise False
grid 32 x 17 x 17 = 9,248 cells; at 5 float grids about 181 KB per frame uncompressed, 8.5 MB for 48 frames
  at resolution 64: 68 MB for 48 frames
  at resolution 128: 542 MB for 48 frames
```

This is the one script in the chapter whose simulation was not run. Mantaflow in the bpy 5.3.1 Python module used for this book fails inside its own solver scripts (a `LevelsetGrid` error) and then aborts the whole process when Blender evaluates the domain, even with the cache type left at **Replay**. The script therefore disables the domain's evaluation and only sets up and measures; bake smoke in the Blender application.

The estimate shows why game smoke is almost never shipped as a volume. At resolution 32 the exhaust's 9,248-cell grid needs about 181 KB per frame for five float grids before compression: 8.5 MB for a two-second loop. Resolution 64 costs 68 MB and 128 costs 542 MB, because doubling the resolution multiplies cells by eight. OpenVDB compression (the default cache **Format**) shrinks sparse smoke a lot, but not by the factor of a hundred or more that separates this from a flipbook.

So the pipeline for game smoke is: simulate at whatever resolution looks good, render it from the game camera's typical angle into a sprite sheet, and ship the sheet. Chapter 15 does exactly that. The same applies to fire, dust and explosions.

## 14.9 Particles, hair curves and cards

Hair and grass in games are **cards**: flat strips of a few triangles with an alpha-tested or alpha-blended texture of many strands. Blender's hair tools produce strands, so the pipeline turns strands into cards.

```python
# file: ch14_cards.py
"""Chapter 14: hair particles to curves, curves to game cards with Geometry Nodes."""
import bpy, bmesh
import adv_common as C

C.reset()
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=8, y_segments=8, size=1.0)   # a 2 x 2 m verge
ground = C.mesh_object("Verge", bm)

# 1. Hair particles: the classic way to grow strands on a surface.
ps_mod = ground.modifiers.new("Grass", 'PARTICLE_SYSTEM')
pset = ps_mod.particle_system.settings
pset.type = 'HAIR'
pset.count, pset.hair_length, pset.hair_step = 300, 0.35, 4
pset.use_advanced_hair = True
pset.factor_random = 0.25                    # Velocity > Randomize: strands lean differently
ground.particle_systems[0].seed = 3
deps = bpy.context.evaluated_depsgraph_get()
psys = ground.evaluated_get(deps).particle_systems[0]
print(f"hair particles: {len(psys.particles)} strands, {pset.hair_step + 1} keys each")

# 2. Convert to a Curves object: the 5.x hair type that Geometry Nodes edits.
bpy.context.view_layer.objects.active = ground
ground.select_set(True)
bpy.ops.curves.convert_from_particle_system()
hair = bpy.context.object
print(f"converted: '{hair.name}' type {hair.type}, {len(hair.data.curves)} curves, "
      f"{len(hair.data.points)} points")

# 3. Cards: each strand becomes a flat ribbon 3 cm wide with 3 segments.
ng = bpy.data.node_groups.new("HairCards", 'GeometryNodeTree')
ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = ng.nodes
gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
res = N.new("GeometryNodeResampleCurve")
res.inputs["Count"].default_value = 4                          # 4 points = 3 segments
prof = N.new("GeometryNodeCurvePrimitiveLine")
prof.inputs["Start"].default_value = (-0.015, 0, 0)
prof.inputs["End"].default_value = (0.015, 0, 0)
c2m = N.new("GeometryNodeCurveToMesh")
L = ng.links
L.new(gin.outputs[0], res.inputs["Curve"])
L.new(res.outputs[0], c2m.inputs["Curve"])
L.new(prof.outputs[0], c2m.inputs["Profile Curve"])
L.new(c2m.outputs[0], gout.inputs[0])
mod = hair.modifiers.new("Cards", 'NODES')
mod.node_group = ng
deps = bpy.context.evaluated_depsgraph_get()
# A Curves object whose modifier outputs a mesh has no mesh data of its own;
# read the evaluated geometry set (new in 5.x) to get at the mesh component.
geo = hair.evaluated_get(deps).evaluated_geometry()
me = geo.mesh
me.calc_loop_triangles()
tris = len(me.loop_triangles)
print(f"cards: {len(me.vertices)} vertices, {len(me.polygons)} quads, {tris} triangles "
      f"({tris // len(hair.data.curves)} per strand); curves left in output: {geo.curves is not None}")

# Budget check: strands to cards is the trade every game makes.
for strands, per in ((300, 6), (20000, 6), (20000, 2)):
    print(f"  {strands:6d} cards x {per} tris = {strands * per:7d} triangles")
```

```text
hair particles: 300 strands, 5 keys each
converted: 'Grass' type CURVES, 300 curves, 1500 points
cards: 2400 vertices, 900 quads, 1800 triangles (6 per strand); curves left in output: False
     300 cards x 6 tris =    1800 triangles
   20000 cards x 6 tris =  120000 triangles
   20000 cards x 2 tris =   40000 triangles
```

The steps:

1. **Hair particles** grow 300 strands on the verge, each with five keys. The particle system is the older hair system and still the quickest way to scatter strands on a surface.
2. **Convert to Curves** (`bpy.ops.curves.convert_from_particle_system`) turns them into a **Curves** object, the hair type that Blender's sculpting brushes and Geometry Nodes work with: 300 curves, 1,500 points.
3. **Geometry Nodes** resamples each curve to four points and sweeps a 3 cm line along it with **Curve to Mesh**, so each strand becomes a ribbon of three quads, six triangles. Assign a strand texture and you have cards.

A practical detail: a Curves object whose modifier outputs a mesh has no mesh data of its own, so `to_mesh()` fails with "Object does not have geometry data". In 5.3 read `obj.evaluated_get(depsgraph).evaluated_geometry()`, which returns the evaluated geometry set with its mesh, curves and other components. To export the cards, apply the modifier or convert the object to a mesh.

The budget lines show the usual trade. A full grass field of 20,000 cards at six triangles is 120,000 triangles; at two triangles (a single quad each) it is 40,000. Close to the camera, bend matters and cards get segments; at distance, single quads or a terrain texture take over. Chapter 15 covers the overdraw cost of alpha cards, which is often a bigger limit than triangle count.

## 14.10 Caches and file sizes

| Data | Stored as | Where | Size seen in this chapter |
| --- | --- | --- | --- |
| Rigid body | Point cache | Memory, or disk when baked | Small; bake to keyframes for shipping |
| Cloth, soft body | Point cache (`.bphys` files) | `blendcache_<file>` next to the saved .blend when baked | About the size of all positions per frame |
| Smoke, liquid | OpenVDB and other cache files | The domain's **Cache Directory** | Megabytes to gigabytes |
| Alembic | One `.abc` file | Anywhere | 1.8 MB for the banner |
| Keyframes | Inside the .blend and the export | n/a | 115 KB glTF for the wall |

Three habits keep caches under control. Bake to disk only what you want to keep, and keep cache folders out of version control. Set cache frame ranges to the shot, not to the scene's default 250 frames. And convert to game data (keys, bones, shape keys, textures) as soon as a simulation is approved, then archive or delete the cache.

## 14.11 Walkthrough: pin and bake a cloth banner by hand

1. Add a plane, rotate it 90 degrees on X so it stands upright, scale it to 1 m by 1.6 m and apply the scale (**Ctrl+A > Scale**). In Edit Mode, right-click and **Subdivide** with 16 cuts, or more for finer folds.
2. Select the top row of vertices. In **Object Data Properties > Vertex Groups**, click **+**, rename the group `pin`, and click **Assign** with weight 1.0.
3. In **Physics Properties**, click **Cloth**. Under **Shape**, set **Pin Group** to `pin`. Set **Vertex Mass** so that mass times vertex count gives the weight you want (about 2 kg for heavy canvas).
4. **Add > Force Field > Wind**. Rotate it so its arrow points through the banner. In its **Physics Properties**, set **Strength** to about 40, **Noise** to 2, and a fixed **Seed**.
5. Press **Space** to play. The banner should hang from the top row and stream away from the wind. If it falls, the pin group is empty or misspelled.
6. Save the file, then in the cloth panel's **Cache** subpanel set the end frame to 72 and click **Bake**. Blender writes the cache next to the .blend file; the playback is now fixed until you click **Delete Bake**.
7. To ship it, either select the banner and use **File > Export > Alembic (.abc)**, or convert frames to shape keys: on a chosen frame, run **Apply Modifier as Shape Key** on the Cloth modifier (from the modifier's dropdown menu, or with **F3** search) with the modifier kept, then repeat on other frames.

## 14.12 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Expecting Cell Fracture in a fresh 5.3 install | No Cell Fracture under **Quick Effects** | Install the extension, or script your own Voronoi fracture |
| Fracture pieces that overlap or leave gaps | Pieces explode apart at frame 1 | Check total volume equals the original and every piece is manifold |
| Mesh collision shapes on fragments | Unstable, slow simulation; pieces pass through each other | Convex Hull for convex pieces; the manual also warns that mesh shapes have no thickness |
| Equal mass on every piece | Chips knock slabs about | Mass from volume and density |
| Passive animated object without **Animated** | Ram passes through the wall without effect | Enable **Animated** (kinematic) on keyframed passive bodies |
| Too-fast collider | Fragments fly off at 20 m/s | Realistic speeds, more substeps, larger ground |
| One action per baked piece | 24 glTF animations instead of one | Bake into one action with a slot per piece |
| Keying quaternions without a sign check | A piece spins a full turn between frames | Negate when the dot product with the previous key is negative |
| Vertex Mass set as if it were total mass | Cloth too heavy to move, or blows away | Multiply by vertex count; retune when density changes |
| Unseeded wind noise | Re-bakes differ from the approved one | Set the field's Seed |
| Shipping simulation caches | Gigabytes of VDB, huge Alembic files | Convert to keys, bones, shape keys or flipbooks |

## 14.13 Pro tips

- Fracture in a script with a fixed random seed, and store the seed and piece count as custom properties on the asset. Re-fracturing after a design change is then one command, and the result is the same on every machine.
- Bake destruction slightly longer than needed, then trim the action's frame range to the frame where the fastest piece drops below about 0.1 m/s.
- For cloth on characters, simulate on a proxy mesh with a few hundred vertices, fit bones to it as in 14.6, and drive the real garment with those bones.
- Keep a "settled" check, a "pinned" check and a "volume" check in your simulation scripts. They catch most bad bakes before anyone looks at a render.
- Simulate at final scale with applied transforms. Both the rigid body and cloth solvers depend on real sizes, masses and gravity, and the manual recommends applying scale on rigid bodies.

## Exercises

1. **Fracture along a crack.** Change `seeds()` so the seed density falls off with distance from a diagonal crack line across the wall instead of from a point. Report the mean volume of pieces whose centers lie within 0.4 m of the line and of the rest, and check that the volume is still conserved.
2. **Trim the break.** Write a function that finds the first frame after which no piece moves faster than 0.5 m/s, sets the `wall_break` action's manual frame range to end there, and reports how many keyframes the export saves.
3. **More shape keys or more bones.** Rerun the banner conversion with shape keys every 3 frames and with a 4 by 6 joint grid. Report the shape-key error at the worst frame, the bone mean and maximum errors, and the size of each, and compare them with the chapter's settings.
4. **Cards with UVs.** Extend the card node group so each card gets a UV map: U across the card from 0 to 1 and V from root to tip. Check the UV range on the evaluated mesh.
5. **A soft antenna.** In the UI, add a thin cylinder as an antenna on a moving object, give it a Soft Body with a goal vertex group that is 1.0 at the base and 0.0 at the tip, animate the parent object, and bake. Describe what changes when you raise **Goal > Settings > Stiffness**.
