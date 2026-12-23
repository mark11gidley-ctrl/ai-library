# Chapter 11: Production rigging I: control rigs


Book one rigged the Walker with eleven deform bones, two IK legs and a pole per knee. That is a working rig, but it is not a production rig. A production rig is a small machine with three layers: the bones the engine sees, the bones that do the math, and the bones the animator touches. Each layer has one job, and the boundaries between them are what keep the exported skeleton clean while animators get IK legs, foot roll, IK/FK switching, a look-at target and props that can change hands.

This chapter builds that machine for the Scavenger, the Walker's 1.75 m pilot, entirely by script on top of `make_scavenger_armature()`. It measures every part: rest-pose drift, foot-roll heights, the jump when you switch IK to FK, the scale a stretchy arm puts on a deform bone, and the cost of a driver. It ends with a validator that refuses to let a broken rig reach the exporter, and a look at what Rigify generates and how its layers map onto the same design.

## 11.1 Three layers, one armature

A game character's armature holds three kinds of bones. Studios name them differently, but the split is universal.

| Layer | Prefix here | Deform | Who uses it | Exported |
| --- | --- | --- | --- | --- |
| Deform | none (`hips`, `thigh.L`) | on | the engine, through skin weights | yes |
| Mechanism | `MCH-` | off | constraints: IK chains, pivots, helpers | no |
| Control | `c_`, `*_ik`, poles, `root`, `torso` | off | the animator | no |

The engine only wants deform bones because a skinned mesh only needs the transforms of bones that carry weights. Every extra joint costs something at runtime: a matrix per bone per frame on the CPU, a slot in the skinning palette on the GPU, and channels in every animation clip. More importantly, controls are not shaped like the skeleton. An IK foot control is parented to the root, not to the shin. If it reached the engine it would sit in the hierarchy as a sibling of the hips, and every retargeting system and animation blend would have to know to ignore it.

So the rule is: **deform bones only follow, never lead.** Each deform bone gets one constraint, Copy Transforms, from the bone in the layer above that drives it. When the exporter bakes animation it samples the deform bones' final matrices, so all the cleverness above them is flattened into plain rotations and translations. The 17 bones and their parent chain from `adv_common.DEFORM_BONES` are the contract with the engine, and nothing in this chapter changes a single name or parent in that list.

## 11.2 Running project: the Scavenger control rig

The script builds 42 new bones on top of the 17 deform bones:

- **root** at the floor, the parent of everything that must move with the character as a whole (the IK feet, the IK hands, the look target).
- **torso**, the center of gravity (COG) control: a horizontal bone behind the hips that carries the whole upper body, so one move lifts the hips and spine together while the feet stay planted.
- **c_hips, c_spine, c_chest, c_neck, c_head**: FK copies of the spine that the deform spine copies.
- Per leg: an `MCH-thigh_ik`/`MCH-shin_ik` chain, a `foot_ik` control on the floor, three foot-roll pivots (`MCH-heel`, `MCH-toe_tip`, `MCH-ball`), `MCH-foot_ik` under them, and a `knee_pole`.
- Per arm: an FK chain (`c_upper_arm_fk`, `c_forearm_fk`, `c_hand_fk`), an IK mechanism chain (`MCH-upper_arm_ik`, `MCH-forearm_ik`), a `hand_ik` control, an `arm_pole`, and a `props_arm` bone that holds the switch properties.
- **look**, a target for the head, **MCH-hose** for a breathing hose, and **prop.R**, a slot for a held object.

Every new bone is created with `use_deform = False`. The script reads the deform bones' rest heads, tails and rolls first (`J` below), so each copy starts exactly on top of the bone it will drive. That is what makes the rest pose hold: if a control and its deform bone share a rest matrix, Copy Transforms at rest is an identity.

```python
# file: ch11_control_rig.py
"""Chapter 11: a production control rig for the Scavenger.

Three layers on one armature:
  deform (the 17 engine bones from make_scavenger_armature, untouched names),
  mechanism (MCH-*: IK chains and foot-roll pivots, hidden),
  control (c_*, *_ik, poles, root, torso: what the animator touches).
Deform bones only copy transforms from the layers above, so the exported
skeleton stays exactly the 17-bone hierarchy the engine expects.
"""
import math
import bpy
from mathutils import Vector, Matrix
import adv_common as C

C.reset()
body = C.make_scavenger_base()
rig = C.make_scavenger_armature(body)
arm = rig.data

# ---------------------------------------------------------------- widgets
wgt_coll = bpy.data.collections.new("WGT")
C.bpy.context.scene.collection.children.link(wgt_coll)
wgt_coll.hide_render = True
bpy.context.view_layer.layer_collection.children["WGT"].exclude = True

def widget(name, verts, edges):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    return C.link(bpy.data.objects.new(name, me), wgt_coll)

def circle_pts(r=1.0, n=24, y=0.0):
    return [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))
            for i in range(n)]

def ring_edges(n, start=0):
    return [(start + i, start + (i + 1) % n) for i in range(n)]

W_CIRCLE = widget("WGT-circle", circle_pts(0.5, 24, 0.5), ring_edges(24))
W_COG = widget("WGT-cog", [(math.cos(a), math.sin(a), 0) for a in
                           [2 * math.pi * i / 32 for i in range(32)]], ring_edges(32))
W_ROOT = widget("WGT-root", [(math.cos(a) * 1.0, math.sin(a) * 1.0, 0) for a in
                             [2 * math.pi * i / 32 for i in range(32)]] + [(0, 1.25, 0), (-0.15, 1.0, 0), (0.15, 1.0, 0)],
                ring_edges(32) + [(32, 33), (32, 34)])
box = [(x, y, z) for x in (-0.5, 0.5) for y in (0, 1) for z in (-0.5, 0.5)]
W_BOX = widget("WGT-box", box, [(0, 1), (1, 3), (3, 2), (2, 0), (4, 5), (5, 7), (7, 6), (6, 4),
                                (0, 4), (1, 5), (2, 6), (3, 7)])
W_DIAMOND = widget("WGT-diamond", [(0.3, 0, 0), (-0.3, 0, 0), (0, 0.3, 0), (0, -0.3, 0), (0, 0, 0.3), (0, 0, -0.3)],
                   [(0, 2), (2, 1), (1, 3), (3, 0), (0, 4), (4, 1), (1, 5), (5, 0), (2, 4), (4, 3), (3, 5), (5, 2)])

# ---------------------------------------------------------------- bones
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
J = {b.name: (b.head.copy(), b.tail.copy(), b.roll) for b in eb}   # deform rest data

def new(name, head, tail, parent=None, roll=0.0, connect=False):
    b = eb.new(name)
    b.head, b.tail, b.roll = Vector(head), Vector(tail), roll
    b.parent = eb[parent] if parent else None
    b.use_connect = connect
    b.use_deform = False          # only the original 17 bones deform
    return b

def copy_of(src, name, parent=None, connect=False):
    h, t, r = J[src]
    return new(name, h, t, parent, r, connect)

new("root", (0, 0, 0), (0, 0.5, 0))
new("torso", (0, 0.10, 0.95), (0, 0.35, 0.95), "root")           # COG: horizontal, behind
copy_of("hips", "c_hips", "torso")
copy_of("spine", "c_spine", "torso")
copy_of("chest", "c_chest", "c_spine", connect=True)
copy_of("neck", "c_neck", "c_chest", connect=True)
copy_of("head", "c_head", "c_neck", connect=True)
new("look", (0, -1.5, 1.62), (0, -1.6, 1.62), "root")             # Damped Track target

for s, x in (("L", 1), ("R", -1)):
    # Legs: an IK mechanism chain plus foot-roll pivots under the foot control.
    copy_of(f"thigh.{s}", f"MCH-thigh_ik.{s}", "c_hips")
    copy_of(f"shin.{s}", f"MCH-shin_ik.{s}", f"MCH-thigh_ik.{s}", connect=True)
    ank, toe = J[f"foot.{s}"][0], J[f"foot.{s}"][1]
    fx = ank.x
    new(f"foot_ik.{s}", (fx, ank.y, 0.0), (fx, ank.y - 0.22, 0.0), "root")
    new(f"MCH-heel.{s}", (fx, 0.07, 0.0), (fx, 0.02, 0.0), f"foot_ik.{s}")
    new(f"MCH-toe_tip.{s}", (fx, -0.19, 0.0), (fx, -0.24, 0.0), f"MCH-heel.{s}")
    new(f"MCH-ball.{s}", toe, toe + Vector((0, -0.05, 0)), f"MCH-toe_tip.{s}")
    copy_of(f"foot.{s}", f"MCH-foot_ik.{s}", f"MCH-ball.{s}")
    knee = J[f"shin.{s}"][0]
    new(f"knee_pole.{s}", (fx, -0.6, knee.z), (fx, -0.7, knee.z), f"foot_ik.{s}")
    # Arms: FK controls, an IK mechanism chain, an IK hand control and a pole.
    copy_of(f"upper_arm.{s}", f"c_upper_arm_fk.{s}", "c_chest")
    copy_of(f"forearm.{s}", f"c_forearm_fk.{s}", f"c_upper_arm_fk.{s}", connect=True)
    copy_of(f"hand.{s}", f"c_hand_fk.{s}", f"c_forearm_fk.{s}", connect=True)
    copy_of(f"upper_arm.{s}", f"MCH-upper_arm_ik.{s}", "c_chest")
    copy_of(f"forearm.{s}", f"MCH-forearm_ik.{s}", f"MCH-upper_arm_ik.{s}", connect=True)
    copy_of(f"hand.{s}", f"hand_ik.{s}", "root")
    elbow = J[f"forearm.{s}"][0]
    new(f"arm_pole.{s}", elbow + Vector((0, 0.5, 0)), elbow + Vector((0, 0.6, 0)), "root")
    sh = J[f"upper_arm.{s}"][0]
    new(f"props_arm.{s}", sh + Vector((0, 0.15, 0.15)), sh + Vector((0, 0.15, 0.22)), "c_chest")
hh, ht, _ = J["head"]
new("MCH-hose", (0, 0.16, 1.30), hh.lerp(ht, 0.3), "c_chest")   # tail on the helmet
new("prop.R", J["hand.R"][1], J["hand.R"][1] + Vector((0, -0.25, 0)), "root")  # held object
bpy.ops.object.mode_set(mode='POSE')
pb = rig.pose.bones

# ---------------------------------------------------------------- constraints
def con(bone, kind, target=None, **kw):
    c = pb[bone].constraints.new(kind)
    if target:
        c.target, c.subtarget = rig, target
    for k, v in kw.items():
        setattr(c, k, v)
    return c

def drive(owner, path, expr, vars_, index=-1):
    fc = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)
    d = fc.driver
    d.type = 'SCRIPTED'
    for name, dpath in vars_.items():
        v = d.variables.new()
        v.name, v.type = name, 'SINGLE_PROP'
        v.targets[0].id, v.targets[0].data_path = rig, dpath
    d.expression = expr
    return d

for name in ("hips", "spine", "chest", "neck", "head"):
    con(name, 'COPY_TRANSFORMS', f"c_{name}")
con("c_head", 'DAMPED_TRACK', "look", influence=0.0)        # animator raises it to aim
con("c_head", 'LIMIT_ROTATION', None, owner_space='LOCAL', use_limit_x=True, use_limit_y=True,
    use_limit_z=True, min_x=-math.radians(60), max_x=math.radians(60), min_y=-math.radians(70),
    max_y=math.radians(70), min_z=-math.radians(40), max_z=math.radians(40), use_transform_limit=True)

drivers = []
for s in ("L", "R"):
    ik = con(f"MCH-shin_ik.{s}", 'IK', f"MCH-foot_ik.{s}", chain_count=2,
             pole_target=rig, pole_subtarget=f"knee_pole.{s}")
    for d in ("thigh", "shin"):
        con(f"{d}.{s}", 'COPY_TRANSFORMS', f"MCH-{d}_ik.{s}")
    con(f"foot.{s}", 'COPY_TRANSFORMS', f"MCH-foot_ik.{s}")
    # Foot roll: one number on the foot control drives three pivots.
    f = pb[f"foot_ik.{s}"]
    f["roll"] = 0.0
    f.id_properties_ui("roll").update(min=-60.0, max=120.0, soft_min=-40, soft_max=90,
                                      description="Heel (-) to ball to toe (+) roll, degrees")
    path = f'pose.bones["foot_ik.{s}"]["roll"]'
    for piv, expr in (("heel", "-radians(min(r, 0))"),
                      ("ball", "-radians(clamp(r, 0, 35))"),
                      ("toe_tip", "-radians(max(r - 35, 0))")):
        p = pb[f"MCH-{piv}.{s}"]
        p.rotation_mode = 'XYZ'
        drivers.append(drive(p, "rotation_euler", expr, {"r": path}, 0))
    # Arms: deform = FK, then blended toward IK by the ik_fk property.
    ika = con(f"MCH-forearm_ik.{s}", 'IK', f"hand_ik.{s}", chain_count=2,
              pole_target=rig, pole_subtarget=f"arm_pole.{s}")
    props = pb[f"props_arm.{s}"]
    props["ik_fk"] = 1.0
    props.id_properties_ui("ik_fk").update(min=0.0, max=1.0, description="0 = FK, 1 = IK")
    props["stretch"] = 0.0          # off by default: engines prefer bones without scale
    props.id_properties_ui("stretch").update(min=0.0, max=1.0, description="IK arm stretch")
    for d in ("upper_arm", "forearm"):
        drivers.append(drive(pb[f"MCH-{d}_ik.{s}"], "ik_stretch", "0.1 * v",
                             {"v": f'pose.bones["props_arm.{s}"]["stretch"]'}))
    for d, fk, ikb in (("upper_arm", f"c_upper_arm_fk.{s}", f"MCH-upper_arm_ik.{s}"),
                       ("forearm", f"c_forearm_fk.{s}", f"MCH-forearm_ik.{s}"),
                       ("hand", f"c_hand_fk.{s}", f"hand_ik.{s}")):
        con(f"{d}.{s}", 'COPY_TRANSFORMS', fk, name="FK")
        c = con(f"{d}.{s}", 'COPY_TRANSFORMS', ikb, name="IK")
        drivers.append(drive(c, "influence", "v", {"v": f'pose.bones["props_arm.{s}"]["ik_fk"]'}))

# A breathing hose from the backpack to the helmet: Stretch To keeps it attached.
con("MCH-hose", 'STRETCH_TO', "c_head", head_tail=0.3, volume='NO_VOLUME')

# A held prop: Child Of the right hand, or of the root when dropped.
bpy.context.view_layer.update()
for tgt, infl in (("hand.R", 1.0), ("root", 0.0)):
    c = con("prop.R", 'CHILD_OF', tgt, name=f"ChildOf_{tgt}", influence=infl)
    c.inverse_matrix = pb[tgt].matrix.inverted()   # bind: no jump at the current pose

# ---------------------------------------------------------------- pole angles
def refresh():
    """Custom-property edits do not tag the depsgraph; drivers need a nudge."""
    rig.update_tag()
    bpy.context.view_layer.update()

def drift(names=None):
    """Largest angle (deg) between rest and posed direction of the given bones."""
    refresh()
    worst = 0.0
    for p in (pb[n] for n in names) if names else pb:
        rest = p.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))
        now = p.matrix.to_3x3() @ Vector((0, 1, 0))
        worst = max(worst, math.degrees(rest.angle(now)))
    return worst

def best_pole(c, names):
    """Coarse 5-degree sweep, then a 0.1-degree refinement around the winner."""
    def cost(a):
        c.pole_angle = math.radians(a)
        return drift(names)
    a = min(range(-180, 180, 5), key=cost)
    a = min((a + i / 10 for i in range(-50, 51)), key=cost)
    c.pole_angle = math.radians(a)
    return a

for upper, lower in (("MCH-thigh_ik", "MCH-shin_ik"), ("MCH-upper_arm_ik", "MCH-forearm_ik")):
    for s in ("L", "R"):
        names = [f"{upper}.{s}", f"{lower}.{s}"]
        a = best_pole(pb[names[1]].constraints["IK"], names)
        print(f"pole angle {lower}.{s}: {a:+6.1f} deg, chain drift {drift(names):.3f} deg")
print(f"rest-pose drift, all {len(pb)} bones, every constraint on: {drift():.3f} deg")


# ---------------------------------------------------------------- shapes, collections
SHAPES = {"root": (W_ROOT, 1.2), "torso": (W_COG, 1.4), "look": (W_DIAMOND, 1.0), "prop.R": (W_BOX, 0.3),
          "c_hips": (W_CIRCLE, 2.6), "c_spine": (W_CIRCLE, 2.4), "c_chest": (W_CIRCLE, 2.2),
          "c_neck": (W_CIRCLE, 2.5), "c_head": (W_CIRCLE, 2.0)}
for p in pb:
    n = p.name
    if n.startswith("c_"):
        SHAPES.setdefault(n, (W_CIRCLE, 1.0))
    elif n.startswith(("foot_ik", "hand_ik")):
        SHAPES[n] = (W_BOX, 0.6)
    elif n.startswith(("knee_pole", "arm_pole", "props_arm")):
        SHAPES[n] = (W_DIAMOND, 1.0)
for n, (w, sc) in SHAPES.items():
    pb[n].custom_shape = w
    pb[n].custom_shape_scale_xyz = (sc, sc, sc)

cols = {k: arm.collections.new(k) for k in ("Controls", "Controls FK", "Controls IK", "MCH", "DEF")}
for b in arm.bones:
    n = b.name
    if b.use_deform:
        key = "DEF"
    elif n.startswith("MCH-"):
        key = "MCH"
    elif "_fk." in n:
        key = "Controls FK"
    elif n.startswith(("foot_ik", "hand_ik", "knee_pole", "arm_pole")):
        key = "Controls IK"
    else:
        key = "Controls"
    cols[key].assign(b)
cols["MCH"].is_visible = False
cols["DEF"].is_visible = False
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- tests
def wpos(name, tail=False):
    p = pb[name]
    return rig.matrix_world @ (p.tail if tail else p.head)

print(f"bones: {len(arm.bones)} total, {sum(b.use_deform for b in arm.bones)} deform, "
      f"{sum(b.name.startswith('MCH-') for b in arm.bones)} mechanism, "
      f"{sum(1 for b in arm.bones if not b.use_deform and not b.name.startswith('MCH-'))} control")
print("collections:", ", ".join(f"{c.name}={len(c.bones)}" for c in arm.collections))
print("drivers simple (fast path):", sum(d.is_simple_expression for d in drivers), "of", len(drivers))

for r in (0, -20, 20, 35, 70):
    pb["foot_ik.L"]["roll"] = float(r)
    refresh()
    print(f"roll {r:+4d}: ankle z={wpos('foot.L').z:.3f}  toe z={wpos('foot.L', True).z:.3f}")
pb["foot_ik.L"]["roll"] = 0.0

# Move the IK hand 15 cm in and forward, 10 cm up; then blend toward FK.
pb["hand_ik.L"].matrix = Matrix.Translation((-0.15, -0.15, 0.10)) @ pb["hand_ik.L"].matrix
for v in (1.0, 0.5, 0.0):
    pb["props_arm.L"]["ik_fk"] = v
    refresh()
    w = wpos("hand.L")
    print(f"ik_fk={v:.1f}: deform wrist at ({w.x:+.3f}, {w.y:+.3f}, {w.z:.3f})")
pb["props_arm.L"]["ik_fk"] = 1.0
pb["hand_ik.L"].location = (0, 0, 0)
refresh()

# Pull the IK hand 12 cm past full reach, with and without stretch.
pb["hand_ik.L"].matrix = Matrix.Translation((0.12, 0, 0)) @ pb["hand_ik.L"].matrix
for st in (0.0, 1.0):
    pb["props_arm.L"]["stretch"] = st
    refresh()
    gap = (wpos("hand_ik.L") - wpos("forearm.L", True)).length * 1000
    sc = pb["forearm.L"].matrix.to_scale()
    print(f"stretch={st:.0f}: wrist misses target by {gap:5.1f} mm, deform forearm scale "
          f"({sc.x:.3f}, {sc.y:.3f}, {sc.z:.3f})")
pb["props_arm.L"]["stretch"] = 0.0
pb["hand_ik.L"].location = (0, 0, 0)
refresh()

hose_rest = pb["MCH-hose"].length
pb["c_head"].rotation_mode = 'XYZ'
pb["c_head"].rotation_euler = (math.radians(30), 0, math.radians(50))
refresh()
L = (wpos("MCH-hose", True) - wpos("MCH-hose")).length
anchor = wpos("c_head").lerp(wpos("c_head", True), 0.3)
off = (wpos("MCH-hose", True) - anchor).length * 1000
print(f"hose: {hose_rest:.3f} m at rest, {L:.3f} m with the head turned, tail {off:.1f} mm from its anchor")
pb["c_head"].rotation_euler = (0, 0, 0)
refresh()
print(f"prop.R offset from hand tip after binding: {(wpos('prop.R') - wpos('hand.R', True)).length * 1000:.1f} mm")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch11_control_rig.blend"))
print("saved work/ch11_control_rig.blend")
```

```text
pole angle MCH-shin_ik.L:  -88.2 deg, chain drift 0.000 deg
pole angle MCH-shin_ik.R:  -92.1 deg, chain drift 0.000 deg
pole angle MCH-forearm_ik.L: +175.3 deg, chain drift 0.000 deg
pole angle MCH-forearm_ik.R:   +4.4 deg, chain drift 0.000 deg
rest-pose drift, all 59 bones, every constraint on: 0.000 deg
bones: 59 total, 17 deform, 17 mechanism, 25 control
collections: Controls=11, Controls FK=6, Controls IK=8, MCH=17, DEF=17
drivers simple (fast path): 16 of 16
roll   +0: ankle z=0.080  toe z=0.030
roll  -20: ankle z=0.092  toe z=0.097
roll  +20: ankle z=0.128  toe z=0.030
roll  +35: ankle z=0.157  toe z=0.030
roll  +70: ankle z=0.217  toe z=0.059
ik_fk=1.0: deform wrist at (+0.530, -0.150, 1.480)
ik_fk=0.5: deform wrist at (+0.635, -0.096, 1.433)
ik_fk=0.0: deform wrist at (+0.680, -0.000, 1.380)
stretch=0: wrist misses target by 118.0 mm, deform forearm scale (1.000, 1.000, 1.000)
stretch=1: wrist misses target by   0.1 mm, deform forearm scale (1.254, 1.254, 1.254)
hose: 0.400 m at rest, 0.398 m with the head turned, tail 0.0 mm from its anchor
prop.R offset from hand tip after binding: 0.0 mm
saved work/ch11_control_rig.blend
```

Read the output from the top. The pole search found an angle for each chain that leaves it exactly where it was at rest (chain drift 0.000 degrees), and with all 32 constraints and 16 drivers switched on, no bone of the 59 moves at rest. That number is the single most useful test of a rig: if it is not zero, some constraint is fighting the rest pose and every animation will carry the error.

Notice the arm pole angles: +175.3 degrees on the left, +4.4 on the right, almost exactly 180 degrees apart, while the legs got -88.2 and -92.1. The pole angle is the angle between the chain's X axis and the direction to the pole, so it depends on the bone's **roll**. The roll that `make_scavenger_armature()` gets by default leaves each upper arm's X axis lying in the arm's bending plane, pointing forward on the left arm and backward on the right (a proper mirror image). The pole sits behind both elbows, so one side needs about 180 degrees and the other about 0. The thighs' X axes point sideways, across the bending plane, which is why the legs land near -90. Rigify avoids the confusion by aligning roll so the bend axis is always a bone axis, which lets its `compute_pole_angle` return only plus or minus 90 degrees. Exercise 4 does the same for the Scavenger's arms and gets +89.7 and +90.0. Fix roll before you build controls on top of the deform bones, because every copy must share its deform bone's roll.

## 11.3 IK legs and foot roll

A walk needs the foot to rotate around three different points during one step: the heel at contact, the ball of the foot as the weight rolls forward, and the toe tip at push-off. A single foot bone cannot do this, because a bone rotates around its head. The classic solution is a **reverse foot**: a chain of pivots under the IK control, parented backwards.

```text
foot_ik.L (control, on the floor, child of root)
  MCH-heel.L        pivot at the back of the heel
    MCH-toe_tip.L   pivot at the tip of the toe
      MCH-ball.L    pivot at the ball (the foot bone's tail)
        MCH-foot_ik.L   the IK target, a copy of foot.L
```

Rotating `MCH-ball` lifts everything below it in the hierarchy (the IK target, so the ankle) around the ball, which is a heel-up roll. Rotating `MCH-toe_tip` lifts the ball and the ankle around the toe tip. Rotating `MCH-heel` lifts the toe around the heel. The animator never touches the pivots. One custom property, `roll`, on the foot control drives all three:

| Roll value | Heel pivot | Ball pivot | Toe-tip pivot | Result |
| --- | --- | --- | --- | --- |
| below 0 | rotates by roll | 0 | 0 | toes lift, rocking on the heel |
| 0 to 35 | 0 | rotates by roll | 0 | heel lifts, foot bends at the ball |
| above 35 | 0 | 35 (held) | roll minus 35 | whole foot rises onto the toe tip |

The output confirms the shape. At -20 the toe rises from 30 mm to 97 mm. From 0 to 35 the ankle climbs from 80 mm to 157 mm while the toe stays at exactly 30 mm on the floor, which is the ball roll. At 70 the toe itself lifts to 59 mm. The 35 degree break point is a design choice: real feet bend about 30 to 40 degrees at the ball before the toe leaves the ground. Expose it as a second property if your animators want it.

The IK constraint lives on `MCH-shin_ik` with a chain count of 2, its target is `MCH-foot_ik` and its pole is `knee_pole`. Because the knee sits 2 cm in front of the hip-ankle line at rest (book one, chapter 9), the solver always knows which way to fold.

## 11.4 IK/FK switching for arms

Legs are almost always IK in game animation because feet plant. Arms change: a punch, a wave or a reload reads best in FK, where each joint follows its own arc, but grabbing a ladder rung or the Walker's control stick needs IK so the hand stays put while the body moves. The rig gives each arm both and blends between them.

Each deform arm bone carries two Copy Transforms constraints, one named `FK` that copies the FK control and one named `IK` that copies the IK mechanism. Constraints evaluate top to bottom, so the `IK` constraint's influence decides the result: 0 gives pure FK, 1 gives pure IK, and anything between is a blend of the two matrices. A driver sets that influence from `props_arm.L["ik_fk"]`. The output shows the wrist moving from the IK position (0.530, -0.150, 1.480) through a halfway blend to the FK rest position (0.680, 0.000, 1.380).

Blending matrices is not the same as blending angles. Halfway between an IK and an FK pose, the forearm can shorten visibly, because the two chains' elbows are in different places and Copy Transforms interpolates each bone's matrix independently. That is why animators switch with a quick 2 to 3 frame blend or an instant snap, never a slow crossfade.

## 11.5 IK/FK snapping: the math

Switching the property alone makes the arm jump, because the FK controls still hold whatever pose they had. The fix is to copy the pose across before switching. For IK to FK, each FK control must take the armature-space matrix of its IK counterpart. Blender's pose bone `matrix` property does this when you assign it, but it helps to know what it solves.

A pose bone's armature-space matrix is built from its parent's pose, the rest offset between parent and child, and its own animated `matrix_basis`:

```text
pose = parent_pose @ (parent_rest^-1 @ rest) @ basis
basis = (parent_pose @ parent_rest^-1 @ rest)^-1 @ target
```

Two details matter. First, solve the chain from the top down and update between bones, because each child's answer depends on its parent's new pose. Second, FK to IK needs the pole too: place the pole on the line from the elbow away from the shoulder-wrist axis, then correct for the pole angle.

```python
# file: ch11_ikfk_snap.py
"""Chapter 11: IK/FK snapping on the Scavenger's left arm.

Switching the ik_fk property alone makes the arm jump, because the FK
controls still hold their old pose. Snapping copies the pose across first.
"""
import math
import bpy
from mathutils import Matrix, Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch11_control_rig.blend"))
rig = bpy.data.objects["Scavenger_Rig"]
pb = rig.pose.bones
S = "L"
FK = [f"c_upper_arm_fk.{S}", f"c_forearm_fk.{S}", f"c_hand_fk.{S}"]
IK = [f"MCH-upper_arm_ik.{S}", f"MCH-forearm_ik.{S}", f"hand_ik.{S}"]
DEF = [f"upper_arm.{S}", f"forearm.{S}", f"hand.{S}"]
props = pb[f"props_arm.{S}"]

def refresh():
    rig.update_tag()
    bpy.context.view_layer.update()

def deform_pose():
    """World positions of elbow, wrist and fingertip of the deform chain."""
    return [rig.matrix_world @ p for p in
            (pb[DEF[1]].head, pb[DEF[2]].head, pb[DEF[2]].tail)]

def jump(a, b):
    return max((x - y).length for x, y in zip(a, b)) * 1000

def basis_for(p, target):
    """matrix_basis that puts pose bone p at armature-space matrix `target`.

    pose = parent_pose @ (parent_rest^-1 @ rest) @ basis, so solve for basis.
    """
    rest = p.bone.matrix_local
    if p.parent:
        offset = p.parent.matrix @ p.parent.bone.matrix_local.inverted() @ rest
    else:
        offset = rest
    return offset.inverted() @ target

# An IK pose: hand forward, up and rotated, as an animator might leave it.
props["ik_fk"] = 1.0
h = pb[IK[2]]
h.rotation_mode = 'XYZ'
h.matrix = (Matrix.Translation((-0.12, -0.25, 0.18)) @ h.matrix
            @ Matrix.Rotation(math.radians(35), 4, 'X'))
refresh()
ik_pose = deform_pose()

props["ik_fk"] = 0.0
refresh()
print(f"IK -> FK without snapping: the arm jumps {jump(ik_pose, deform_pose()):.1f} mm")

# FK <- IK: walk down the chain so each child sees its parent's new pose.
props["ik_fk"] = 1.0
refresh()
for fk, ik in zip(FK, IK):
    target = pb[ik].matrix.copy()
    manual = basis_for(pb[fk], target)
    pb[fk].rotation_mode = 'QUATERNION'
    pb[fk].matrix = target                    # Blender solves the same equation
    err = max(abs(a - b) for ra, rb in zip(manual, pb[fk].matrix_basis) for a, b in zip(ra, rb))
    refresh()
    print(f"  snapped {fk:18s} basis matches the hand-solved one to {err:.1e}")
props["ik_fk"] = 0.0
refresh()
print(f"IK -> FK after snapping:   the arm jumps {jump(ik_pose, deform_pose()):.3f} mm")

# IK <- FK: pose FK by hand, then move the IK hand and the pole to match.
for fk, ang in zip(FK, (-40, 55, 20)):
    pb[fk].rotation_quaternion = (1, 0, 0, 0)
    pb[fk].rotation_quaternion.rotate(Matrix.Rotation(math.radians(ang), 3, 'X'))
refresh()
fk_pose = deform_pose()
pb[IK[2]].matrix = pb[FK[2]].matrix.copy()
sh, el, wr = (pb[FK[0]].head, pb[FK[1]].head, pb[FK[2]].head)
axis = (wr - sh).normalized()
proj = sh + axis * (el - sh).dot(axis)           # elbow projected on shoulder-wrist line
bend = (el - proj)
print(f"elbow sits {bend.length * 1000:.0f} mm off the shoulder-wrist line")
pole = pb[f"arm_pole.{S}"]
rot3 = pole.bone.matrix_local.to_3x3().normalized().to_4x4()

def place_pole(offset_deg):
    d = Matrix.Rotation(math.radians(offset_deg), 3, axis) @ bend.normalized()
    pole.matrix = Matrix.Translation(el + d * 0.5) @ rot3
    refresh()

props["ik_fk"] = 1.0
place_pole(0.0)
print(f"FK -> IK, pole placed on the bend line:  the arm jumps {jump(fk_pose, deform_pose()):.3f} mm")
# The solver's bend plane is offset from the pole by (pole_angle - 180 deg) for
# this chain, so swing the pole by the same amount around the shoulder-wrist axis.
c = pb[IK[1]].constraints["IK"]
off = math.degrees(c.pole_angle) - 180.0
best = min((off, -off), key=lambda a: (place_pole(a), jump(fk_pose, deform_pose()))[1])
place_pole(best)
print(f"pole_angle {math.degrees(c.pole_angle):.1f} deg -> swing pole {best:+.1f} deg: "
      f"the arm jumps {jump(fk_pose, deform_pose()):.3f} mm")
# The rest-pose pole was not exactly in the rest bend plane either; a short
# 0.1-degree search removes what is left.
fine = min((best + i / 10 for i in range(-30, 31)),
           key=lambda a: (place_pole(a), jump(fk_pose, deform_pose()))[1])
place_pole(fine)
print(f"refined swing {fine:+.1f} deg: the arm jumps {jump(fk_pose, deform_pose()):.3f} mm")
```

```text
IK -> FK without snapping: the arm jumps 375.3 mm
  snapped c_upper_arm_fk.L   basis matches the hand-solved one to 1.5e-07
  snapped c_forearm_fk.L     basis matches the hand-solved one to 1.8e-07
  snapped c_hand_fk.L        basis matches the hand-solved one to 6.5e-06
IK -> FK after snapping:   the arm jumps 0.000 mm
elbow sits 112 mm off the shoulder-wrist line
FK -> IK, pole placed on the bend line:  the arm jumps 6.263 mm
pole_angle 175.3 deg -> swing pole -4.7 deg: the arm jumps 1.232 mm
refined swing -3.9 deg: the arm jumps 0.046 mm
```

Without snapping, flipping the switch moved the wrist and fingertip by up to 375 mm, which on screen is the hand teleporting. After snapping, the jump is 0.000 mm, and the hand-solved `basis` agrees with what Blender computed to within 1e-5. The reverse direction shows why the pole needs care. Putting the pole straight out from the elbow left a 6.3 mm jump, because this chain's pole angle is 175.3 degrees, not 180, so the solver bends the chain 4.7 degrees away from the pole's plane. Swinging the pole by that offset cut the error to 1.2 mm, and a short 0.1 degree search finished the job at 0.05 mm. Rigify's own snapping code in `rig_ui_template.py` uses the same idea: its `match_pole_target` places the pole, measures the rotation difference, tries compensating in both directions and keeps the better one. Measure, do not guess.

In production, wrap these two functions in operators with buttons on a sidebar panel (book one, chapter 15 covers the add-on side) and key both the property and the snapped controls on the same frame.

## 11.6 Stretchy limbs, and why engines dislike them

An IK chain that cannot reach its target stops short. Many film rigs let it stretch instead, so cartoony reaches and squash-and-stretch are possible. The rig has the option: a `stretch` property drives each IK bone's `ik_stretch` (Blender's per-bone stretch factor, 0 to 1; Rigify's limbs use 0.1), and the IK constraint's own `use_stretch` is on by default.

The output tells the story. With the hand pulled 12 cm past full reach and stretch off, the wrist misses the target by 118 mm. With stretch on, it reaches to within 0.1 mm, but the deform forearm now carries a scale of 1.254 on all three axes: IK stretch scales the bone uniformly, so the forearm also got 25% fatter.

Engines handle bone scale with varying grace. Scale channels triple the data of a clip if they are exported at all. Non-uniform scale on a parent shears its children, which some runtimes do not support and which breaks normals. Many retargeting and compression systems assume rigid bones. The safe game rule is: **no scale on deform bones**, or at most uniform scale on leaf bones that you have agreed with the engine team. If an animation needs stretch, put it on an extra, explicitly agreed bone, or fake it with translation on a child, never on a chain parent. The validator in 11.10 checks for scale at rest; check animated scale in your export audit the same way.

## 11.7 Constraints in depth

The rig uses six constraint types. Each solves one recurring problem.

| Constraint | Used here for | Key settings | Pitfall |
| --- | --- | --- | --- |
| Copy Transforms | deform follows control or MCH | World space to World space (default) | Order matters: the last one at influence 1 wins |
| Inverse Kinematics | leg and arm chains | chain count 2, pole target, pole angle | Pole angle depends on bone roll; measure it |
| Damped Track | head aims at `look` | track axis Y, influence animated | Computes the shortest rotation, so it never twists; good for aims |
| Limit Rotation | head range | Local space, per-axis min and max, **Affect Transform** on | Without Affect Transform the gizmo still rotates past the limit |
| Stretch To | hose from backpack to helmet | head/tail 0.3 on the target, volume off | Changes bone length, so keep it off deform bones |
| Child Of | prop held in the right hand | one per parent, inverse set at bind time | Switching parents without a new inverse makes the prop jump |

A few notes from building this rig:

- **Damped Track versus Track To.** Track To needs an up axis and can flip when the target crosses it. Damped Track rotates by the smallest angle that aims the bone, so it is stable for eyes, heads, turrets and antennae. The head's Damped Track starts at influence 0, so the head is FK by default and the animator raises the influence to aim.
- **Limit Rotation after Damped Track.** Because constraints stack, the limit clamps the aimed result: the head cannot be dragged into an impossible 180 degree turn by a target behind it.
- **Stretch To** keeps the hose's tail on its anchor (0.0 mm in the output) and changes its length from 0.400 m to 0.398 m as the head turns. It is ideal for pistons, cables, hoses and eyelid helpers, all of which should be mechanism bones that drive deform bones with Copy Location or Damped Track rather than stretched deform bones.
- **Child Of** for props. A weapon in a hand is the classic case. The script gives `prop.R` two Child Of constraints, one to `hand.R` at influence 1 and one to `root` at influence 0, and sets each one's `inverse_matrix` to the inverse of the target's current matrix so binding causes no jump (0.0 mm). To drop the prop on frame 40, key the hand influence 1 to 0 and the root influence 0 to 1 across one frame and set the root constraint's inverse at that frame. In the engine, the prop is usually not a bone at all but an object attached to a socket; this bone exists so the animator can see and key the hand-off, and the engine reads the timing from a marker (chapter 13).

## 11.8 Drivers: expressions, namespace and cost

A driver sets a property from other properties. The rig has 16: three per foot for the roll pivots, three per arm for the IK/FK influences, and two per arm for stretch. Each one is a **scripted expression** that names its variables (`r`, `v`) and reads a custom property through a Single Property variable.

Blender's manual is explicit about performance: it "can evaluate a useful subset of Python driver expressions directly, which significantly improves performance". These **simple expressions** may use only arithmetic, comparisons, `frame`, `pi`, and a fixed list of functions (`min`, `max`, `radians`, `degrees`, `sin`, `cos`, `sqrt`, `clamp`, `lerp`, `smoothstep` and a few more). The manual also notes that "simple expressions are evaluated even when Python script execution is disabled". The driver's `is_simple_expression` property tells you which path it takes; all 16 here are simple.

Anything else, a function call outside that list or a custom function registered in `bpy.app.driver_namespace`, runs through the Python interpreter. The cost is easy to measure:

```python
# file: ch11_drivers.py
"""Chapter 11: what a driver costs. Simple expressions vs Python ones."""
import math
import time
import bpy
import adv_common as C


def wobble(v, frame):                     # a custom function for the namespace
    return 0.1 * math.sin(frame * 0.1 + v)

def build(expr, n=400):
    C.reset()                              # this also resets the driver namespace,
    bpy.app.driver_namespace["wobble"] = wobble   # so register functions after it
    ctrl = C.link(bpy.data.objects.new("ctrl", None))
    ctrl["phase"] = 0.0
    drivers = []
    for i in range(n):
        ob = C.link(bpy.data.objects.new(f"e{i}", None))
        d = ob.driver_add("location", 2).driver
        d.type = 'SCRIPTED'
        v = d.variables.new()
        v.name = "v"
        v.targets[0].id = ctrl
        v.targets[0].data_path = '["phase"]'
        d.expression = expr
        drivers.append(d)
    return drivers

for label, expr in (("simple", "0.1 * sin(frame * 0.1 + v)"),
                    ("python namespace", "wobble(v, frame)"),
                    ("python builtin", "0.1 * sin(frame * 0.1 + v) + len('x') - 1")):
    ds = build(expr)
    s = bpy.context.scene
    s.frame_set(1)
    t = time.perf_counter()
    for f in range(1, 101):
        s.frame_set(f)
    ms = (time.perf_counter() - t) * 1000 / 100
    z = bpy.data.objects["e7"].location.z
    print(f"{label:17s} simple={ds[0].is_simple_expression!s:5s}  400 drivers: "
          f"{ms:6.2f} ms/frame  (e7 z={z:+.4f})")
```

```text
simple            simple=True   400 drivers:   1.86 ms/frame  (e7 z=-0.0544)
python namespace  simple=False  400 drivers:   8.30 ms/frame  (e7 z=-0.0544)
python builtin    simple=False  400 drivers:   8.33 ms/frame  (e7 z=-0.0544)
```

400 simple drivers cost under 2 ms per frame on this machine; the same 400 as Python expressions cost four to eight times that, and the difference grows with core count because simple expressions are evaluated in parallel while Python holds a global lock. Timings vary from run to run, so read the ratio, not the exact numbers. Two rules follow. Keep rig drivers simple, and if you need logic, express it with `min`, `max`, `clamp` and conditional expressions (`a if c else b` is allowed). And note the comment in the script: `read_factory_settings()` resets the driver namespace, so a function registered before loading a file is gone after it. Production rigs that rely on namespace functions register them from an add-on's `register()` and a load handler, and they still break for anyone who opens the file without that add-on.

One more trap the first draft of this chapter's script fell into: setting a custom property from Python (`pb["roll"] = 20.0`) does not tag the dependency graph, so the drivers that read it do not re-evaluate until something else changes. The script's `refresh()` calls `rig.update_tag()` and then `view_layer.update()`. In the UI, editing the property tags the graph for you.

## 11.9 Custom shapes and bone collections

Animators select controls in the viewport, so controls need readable shapes and the rest of the armature needs to get out of the way. The script makes five widget meshes in an excluded `WGT` collection (a circle around the bone, a large ring for the COG, a root ring with an arrow, a box and a diamond) and assigns them with `custom_shape` and `custom_shape_scale_xyz`. Shapes are drawn in the bone's space and, by default, scaled by bone length, so one circle widget serves a 10 cm neck and a 25 cm spine. Make widgets with edges only; faces in a widget hide the mesh behind them.

<figure markdown="span">
  ![The Scavenger control rig, posed: COG ring and spine circles (yellow), FK arm circles (blue), IK feet, hands and poles (red), root ring at the floor. Rendered by drawing each bone's custom shape as a tube.](images/blender-advanced/fig_ch11_control_rig.png){ loading=lazy }
  <figcaption>The Scavenger control rig, posed: COG ring and spine circles (yellow), FK arm circles (blue), IK feet, hands and poles (red), root ring at the floor. Rendered by drawing each bone's custom shape as a tube.</figcaption>
</figure>

Bone collections (book one, chapter 9) organize the 59 bones into five groups: `Controls` (11), `Controls FK` (6), `Controls IK` (8), `MCH` (17) and `DEF` (17). The script hides `MCH` and `DEF`. Every bone belongs to exactly one collection, which makes visibility predictable and lets a validator check it. Color the collections the way the figure does: yellow for the body, blue for FK and red for IK is a common convention, and it lets an animator see at a glance which arm is in which mode.

## 11.10 Rig validation before export

A rig breaks quietly. Someone ticks Deform on a control to test something, renames a bone, scales the armature in Object Mode, or mistypes a driver variable. Each of these exports without an error and breaks in the engine a week later. A validator turns the contract from 11.1 into code and runs before every export, in the export add-on and in CI (book one, chapter 16).

```python
# file: ch11_validate.py
"""Chapter 11: a rig validator that runs before every export (and in CI)."""
import json
import math
import struct
import bpy
from mathutils import Vector
import adv_common as C

# The contract with the engine: these bones, these parents, nothing else.
EXPECTED = {}
for b, h, t, p in C.DEFORM_BONES:
    EXPECTED[b] = p
    if b.endswith(".L"):
        EXPECTED[b[:-2] + ".R"] = p[:-2] + ".R" if p and p.endswith(".L") else p

def glb_json(path):
    with open(path, "rb") as f:
        f.read(12)
        length, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(length))

def validate(rig, mesh):
    bpy.context.view_layer.update()
    arm, pb = rig.data, rig.pose.bones
    res = []
    def check(name, ok, detail=""):
        res.append((name, ok, detail))
    deform = {b.name for b in arm.bones if b.use_deform}
    check("deform set == engine list", deform == set(EXPECTED),
          f"extra {sorted(deform - set(EXPECTED))} missing {sorted(set(EXPECTED) - deform)}")
    bad = []
    for b in arm.bones:
        if b.name in EXPECTED:
            p = b.parent
            while p and not p.use_deform:
                p = p.parent
            if (p.name if p else None) != EXPECTED[b.name]:
                bad.append(b.name)
    check("deform hierarchy", not bad, ", ".join(bad))
    groups = {g.name for g in mesh.vertex_groups}
    check("vertex groups are deform bones", groups <= deform, str(sorted(groups - deform)))
    drift = max(math.degrees((p.bone.matrix_local.to_3x3() @ Vector((0, 1, 0))).angle(
        p.matrix.to_3x3() @ Vector((0, 1, 0)))) for p in pb)
    check("rest pose holds (< 0.01 deg)", drift < 0.01, f"{drift:.3f} deg")
    sc = max(abs(s - 1) for n in deform for s in pb[n].matrix.to_scale())
    check("no scale on deform bones at rest", sc < 1e-4, f"{sc:.2e}")
    ob_ok = all(abs(s - 1) < 1e-6 for s in rig.scale) and rig.rotation_euler.to_quaternion().angle < 1e-6
    check("armature object transforms applied", ob_ok, f"scale {tuple(round(s, 3) for s in rig.scale)}")
    fcs = rig.animation_data.drivers if rig.animation_data else []
    invalid = [fc.data_path for fc in fcs if not fc.driver.is_valid or not fc.is_valid]
    slow = [fc.data_path for fc in fcs if not fc.driver.is_simple_expression]
    check("drivers valid", not invalid, "; ".join(invalid))
    check("drivers on the fast path", not slow, "; ".join(slow))
    ctrls = [p for p in pb if not p.bone.use_deform and not p.name.startswith("MCH-")]
    check("every control has a shape", all(p.custom_shape for p in ctrls),
          ", ".join(p.name for p in ctrls if not p.custom_shape))
    multi = [b.name for b in arm.bones if len(b.collections) != 1]
    check("each bone in one collection", not multi, ", ".join(multi))
    # The real test: what does the exporter write?
    for o in bpy.context.view_layer.objects:
        o.select_set(o in (rig, mesh))
    path = C.work("ch11_validate.glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_def_bones=True,
                              export_animations=False)
    g = glb_json(path)
    joints = {g["nodes"][j]["name"] for j in g["skins"][0]["joints"]}
    check("glTF skin joints == engine list", joints == set(EXPECTED), f"{len(joints)} joints")
    return res

def report(title, res):
    print(title)
    for name, ok, detail in res:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}" + ("" if ok or not detail else f"  ({detail})"))
    print(f"  {sum(ok for _, ok, _ in res)}/{len(res)} checks passed")

bpy.ops.wm.open_mainfile(filepath=C.work("ch11_control_rig.blend"))
rig, mesh = bpy.data.objects["Scavenger_Rig"], bpy.data.objects["Scavenger"]
report("Clean rig:", validate(rig, mesh))

# Three classic accidents: a control left deforming, a typo in a driver,
# and an armature scaled in Object Mode.
rig.data.bones["c_spine"].use_deform = True
rig.animation_data.drivers[0].driver.expression = "-radians(min(roll, 0))"
rig.scale = (1.02, 1.02, 1.02)
report("After three accidents:", validate(rig, mesh))
```

```text
Clean rig:
  PASS  deform set == engine list
  PASS  deform hierarchy
  PASS  vertex groups are deform bones
  PASS  rest pose holds (< 0.01 deg)
  PASS  no scale on deform bones at rest
  PASS  armature object transforms applied
  PASS  drivers valid
  PASS  drivers on the fast path
  PASS  every control has a shape
  PASS  each bone in one collection
  PASS  glTF skin joints == engine list
  11/11 checks passed
After three accidents:
  FAIL  deform set == engine list  (extra ['c_spine'] missing [])
  PASS  deform hierarchy
  PASS  vertex groups are deform bones
  PASS  rest pose holds (< 0.01 deg)
  PASS  no scale on deform bones at rest
  FAIL  armature object transforms applied  (scale (1.02, 1.02, 1.02))
  FAIL  drivers valid  (pose.bones["MCH-heel.L"].rotation_euler)
  FAIL  drivers on the fast path  (pose.bones["MCH-heel.L"].rotation_euler)
  PASS  every control has a shape
  PASS  each bone in one collection
  FAIL  glTF skin joints == engine list  (18 joints)
  6/11 checks passed
```

The last check is the most valuable: it exports a real `.glb` with **Deform Bones Only** (`export_def_bones=True`), reads the skin's joint list back from the file and compares it with the contract. With one control accidentally deforming, the file gained an 18th joint. The other failures point straight at the cause: the scaled armature object and the driver whose variable was renamed from `r` to `roll` (an invalid driver also falls off the fast path, which is why two checks fail for one typo).

The glTF exporter also printed a warning during this run that more than four joints influence some vertices and that only the four strongest are kept. That is a weighting problem, not a rig problem, and it is where chapter 12 starts.

## 11.11 Rigify: when to use it and how it maps

Rigify is bundled with Blender 5.3 and generates a complete control rig from a meta-rig. It runs headless, which lets you script and test it:

```python
# file: ch11_rigify.py
"""Chapter 11: generate a Rigify human rig headless and look at its layers."""
import collections
import time
import bpy
import addon_utils          # importable once bpy is loaded
import adv_common as C

C.reset()
addon_utils.enable("rigify", default_set=True, persistent=False)
print("rigify enabled:", addon_utils.check("rigify")[1])

# The basic human has no face rig: closer to what most games ship.
bpy.ops.object.armature_basic_human_metarig_add()
meta = bpy.context.object
print(f"meta-rig '{meta.name}': {len(meta.data.bones)} bones")
t = time.perf_counter()
bpy.ops.pose.rigify_generate()
print(f"generated in {time.perf_counter() - t:.1f} s")
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o != meta)

def layer(name):
    head = name.split("-")[0]
    return head if head in ("DEF", "ORG", "MCH") else "control"

count = collections.Counter(layer(b.name) for b in rig.data.bones)
print(f"generated '{rig.name}': {len(rig.data.bones)} bones:",
      ", ".join(f"{k} {v}" for k, v in sorted(count.items())))
deform = [b for b in rig.data.bones if b.use_deform]
print(f"bones with Deform on: {len(deform)}, all DEF-: {all(b.name.startswith('DEF-') for b in deform)}")

# Engines want a deform skeleton whose parents are deform bones too.
orphans = [b for b in deform if b.parent and not b.parent.use_deform]
print(f"DEF bones whose parent is not a deform bone: {len(orphans)}")
for b in orphans[:5]:
    print(f"  {b.name:18s} parent {b.parent.name}")
cons = collections.Counter(c.type for b in deform for c in rig.pose.bones[b.name].constraints)
print("constraints on DEF bones:", dict(cons))
print("bone collections:", ", ".join(c.name for c in rig.data.collections_all))
```

```text
rigify enabled: True
meta-rig 'metarig': 29 bones
generated in 0.1 s
generated 'rig': 222 bones: DEF 35, MCH 78, ORG 29, control 80
bones with Deform on: 35, all DEF-: True
DEF bones whose parent is not a deform bone: 11
  DEF-spine          parent root
  DEF-pelvis.L       parent ORG-pelvis.L
  DEF-pelvis.R       parent ORG-pelvis.R
  DEF-thigh.L        parent ORG-spine
  DEF-thigh.R        parent ORG-spine
constraints on DEF bones: {'COPY_TRANSFORMS': 29, 'STRETCH_TO': 22}
bone collections: Torso, Torso (Tweak), Arm.L (IK), Arm.L (FK), Arm.L (Tweak), Arm.R (IK), Arm.R (FK), Arm.R (Tweak), Leg.L (IK), Leg.L (FK), Leg.L (Tweak), Leg.R (IK), Leg.R (FK), Leg.R (Tweak), Root, ORG, MCH, DEF
```

The basic human meta-rig (29 bones, no face) generated a 222-bone rig in a tenth of a second. Its four layers map directly onto this chapter's design:

| Rigify | Role | This chapter |
| --- | --- | --- |
| `DEF-` (35) | deform, the only bones with Deform on | the 17 unprefixed deform bones |
| `ORG-` (29) | the original meta-rig bones, kept as a stable reference | (the rest data `J` the script reads) |
| `MCH-` (78) | IK chains, switches, parent spaces, helpers | `MCH-` |
| unprefixed (80) | controls with widgets and bone collections | `c_`, `*_ik`, poles, `root`, `torso` |

Two numbers in the output matter for games. First, 35 deform bones for a basic human, because Rigify splits limbs into two segments each (`DEF-thigh.L` and `DEF-thigh.L.001`) for smooth bending; many game skeletons want one bone per limb segment. Second, 11 of the 35 DEF bones have a parent that is not a deform bone (`DEF-thigh.L` is parented to `ORG-spine`). Exporting deform bones only then forces the exporter to re-parent them to their nearest deform ancestor, and the 22 Stretch To constraints on DEF bones mean scale can appear in animation. This is why studios that use Rigify for games usually run a "game rig" script that builds a clean, renamed deform hierarchy driven by Copy Transforms from the DEF bones, which is exactly the structure this chapter built by hand.

Use Rigify when you have a humanoid or quadruped and want feature-rich controls now. Build your own when the character is not anatomically standard (a mech, a vehicle, a creature with a turret), when the engine skeleton is fixed by an existing animation library, or when you need the rig to be small enough that every bone is understood.

## 11.12 Walkthrough: a foot roll by hand

The script builds the foot roll in a few lines. Doing it once by hand shows what each line means.

1. Select the armature, press **Tab** for Edit Mode. Add a bone with **Shift+A**, name it `MCH-heel.L` in **Bone Properties**, and move its head to the back of the heel at floor height, its tail 5 cm forward.
2. Add `MCH-toe_tip.L` at the toe tip and `MCH-ball.L` at the ball. In **Bone Properties > Relations > Parent**, parent ball to toe tip and toe tip to heel, with **Connected** off. Parent `MCH-heel.L` to `foot_ik.L`.
3. Duplicate the deform foot bone with **Shift+D**, right-click to cancel the move, rename it `MCH-foot_ik.L` and parent it to `MCH-ball.L`. Untick **Deform** on all four new bones.
4. **Ctrl+Tab** to Pose Mode. Select `MCH-shin_ik.L`, open **Bone Constraint Properties**, add **Inverse Kinematics**, set Target to the armature, Bone to `MCH-foot_ik.L`, Chain Length to 2, and the pole.
5. Select `foot_ik.L`. In **Bone Properties > Custom Properties**, click **New**, name it `roll`, and set its range to -60 to 120.
6. Hover over `roll`, right-click, choose **Copy as New Driver**. Select `MCH-ball.L`, hover over its X rotation, right-click and choose **Paste Driver**. Open the driver with **Ctrl+D** (or the right-click menu's **Edit Driver**) and set the expression to `-radians(clamp(var, 0, 35))`.
7. Repeat for the heel (`-radians(min(var, 0))`) and the toe tip (`-radians(max(var - 35, 0))`).
8. Drag `roll` from -20 to 70. You should see the toes lift, then the heel, then the whole foot rise onto the toe. If a pivot rotates the wrong way, flip the sign in its expression, as this chapter's first draft had to for the heel.

## 11.13 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Control bones left with Deform on | Extra joints in the engine, vertex groups for controls | Create every non-deform bone with `use_deform = False`; validate the exported joint list |
| Controls not copied from deform rest data | Rest pose moves when constraints are enabled | Copy head, tail and roll from the deform bone; measure rest drift |
| Roll left at its default | Pole angles that differ by 180 degrees between sides; bends around odd axes | Align roll so the bend axis is a bone axis, on deform bones and every copy, then **Armature > Symmetrize** |
| Switching IK/FK without snapping | Hand teleports when the property changes | Snap FK to IK (and IK plus pole to FK) before keying the switch |
| Stretch left on for game clips | Deform bones carry scale; fat forearms; scale channels in clips | Keep stretch off by default; validate scale on deform bones |
| Child Of without Set Inverse | Prop jumps to a new place when parented | Set the inverse at bind time and at each switch frame |
| Python functions in drivers | Slow playback; drivers break without the add-on | Use simple expressions; check `is_simple_expression` |
| Setting custom properties from Python without tagging | Drivers seem not to work in scripts and tests | Call `update_tag()` on the object, then update the view layer |
| Rigify DEF bones exported as-is | Bones re-parented on export, segmented limbs, scale from Stretch To | Build a clean game skeleton driven by the DEF bones |

## 11.14 Pro tips

- Make "rest drift is zero" the first test you run after any rig change. It catches more bugs than any other single check.
- Keep the deform skeleton in its own function or file. Control rigs change every week; the engine skeleton should change once a project.
- Put switch properties on a dedicated bone (`props_arm`) rather than on a control. Animators can key them without selecting the hand, and the properties survive a control being rebuilt.
- Name widgets `WGT-` and keep them in an excluded collection so they never render or export.
- Prefer one constraint per deform bone. Two Copy Transforms blended by a driver is the most complex thing a deform bone should carry.
- Version your rig script in Git next to the character (the Git workflow chapter later in this book covers it). Regenerating a rig from code is faster and safer than repairing one by hand.

## Exercises

1. **Stop the elbow hyperextending.** Add a **Limit Rotation** constraint to `c_forearm_fk.L` in Local space so it can bend between 0 and 150 degrees around the axis it bends on and not at all around the others. Check by rotating the control past both ends.
2. **Snap the other arm.** Write a function `snap_fk_to_ik(rig, side)` and its reverse, generalising `ch11_ikfk_snap.py`, and show that both work on the right arm with a jump under 0.1 mm.
3. **A stricter validator.** Add a check to the validator: every constraint on a deform bone must be Copy Transforms. Show that it fails when you add a Stretch To to `forearm.L`.
4. **Matching pole angles.** Align the roll of every upper arm and forearm bone (deform, FK control and IK mechanism copies) so its Z axis points backwards (+Y), rerun the pole search, and report the new left and right angles and the rest drift. Explain the result.
5. **Drop the prop.** Key the Child Of influences on `prop.R` so the prop leaves the hand at frame 20 and stays where it was dropped while the hand moves on. Measure the prop's jump at the switch frame; it should be under 1 mm.
