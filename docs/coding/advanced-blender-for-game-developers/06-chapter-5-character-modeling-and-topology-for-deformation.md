# Chapter 5: Character modeling and topology for deformation


A prop only has to look right in one pose. A character has to look right in every pose an animator gives it, at a triangle count the platform can afford, through a skinning method that averages bone matrices and loses volume whenever a joint bends. Topology is the part of that problem the modeler controls: where the edge loops run, how many cross each joint, where the poles sit, and how the triangle budget is split between the head, the hands and everything else.

This chapter takes apart the Scavenger's base mesh, the 1,404-triangle stand-in that `C.make_scavenger_base()` builds with the Skin modifier, and improves it the way a technical artist would: by script, with numbers. It audits the mesh for symmetry, manifold errors and poles, adds edge loops at the elbows and knees with bmesh, and bends the joints with the real deform rig to measure how much volume and silhouette each version loses. Then it covers what the scripts cannot: budgets by platform and role, hands, clothes and gear, and a walkthrough that box-models a game head by hand. Chapter 6 builds on this with the sculpt and the production retopology; the joint rules it summarizes are the ones this chapter measures.

## 5.1 What deformation asks of topology

Book one's section 3.3 gave the rules for a static game mesh: mostly quads, no n-gons on curves, polygons spent on the silhouette. A deforming mesh adds rules, because the Armature modifier (and every engine's skinning shader) moves each vertex by a weighted average of bone transforms. That method is called **linear blend skinning**. Averaging two rotated positions puts the result inside the arc rather than on it, so every bend shrinks the joint a little. Topology cannot remove that loss. It can make the loss smaller and keep the silhouette smooth while it happens.

The rules, in order of importance:

1. **Loops run across the limb, perpendicular to the bone.** A bend then compresses whole rings rather than shearing faces diagonally.
2. **At least three loops cross every hinge**: one on the pivot and one on each side, close to it. The outer loops hold volume, the middle one folds.
3. **Density follows motion.** Spend loops at joints and on curved silhouettes. A straight forearm or shin needs few.
4. **Poles stay off joints.** A vertex with three or five edges pinches when it bends. Put poles where the surface barely moves.
5. **Ball joints get more loops and a diagonal flow.** Shoulders and hips rotate on three axes, so their loops fan out toward the chest, back and groin instead of forming simple rings.

Joints differ in how far they bend and how many axes they use, so they need different loop counts. These are starting points for a third-person character, not laws:

| Joint | Motion | Loops across, hero (15 to 30 k) | Loops across, crowd (2 to 6 k) | Notes |
| --- | --- | --- | --- | --- |
| Elbow, knee | Hinge, about 140 degrees | 3 to 5, tightly spaced | 3 | Spacing about 0.3 to 0.4 times the limb radius (5.6) |
| Shoulder | Ball, three axes | 4 to 6 plus diagonal flow | 3 | The hardest joint; corrective shapes in chapter 12 |
| Hip | Ball, three axes | 4 to 5, one following the groin crease | 3 | Watch the buttock and groin when the thigh lifts |
| Wrist, ankle | Hinge plus twist | 2 to 3 | 1 to 2 | Forearm twist needs loops spread along the forearm |
| Neck | Three axes | 3 | 2 | The head is often rigid; the neck carries the bend |
| Waist and spine | Bend and twist | One loop every 4 to 6 cm | Every 8 to 12 cm | Even spacing matters more than count |
| Fingers | Hinge | 3 per knuckle | 1 per knuckle, or a mitten | See 5.7 |

## 5.2 Triangle budgets by platform and role

Chapter 6 lists the Scavenger's budgets by role, and book one's chapter 5 gave the platform ranges. The budget is only half of the decision. The other half is where the triangles go. The split below is a common starting point: the head gets more than its share because the camera and the player's attention go there, and the hands get a fixed cost that does not shrink well.

| Region | Console or PC hero, 20 k | Mobile hero or console crowd, 6 k | Mobile crowd, 1.5 k |
| --- | --- | --- | --- |
| Head and face | 25 to 30% (5 to 6 k, face shapes) | 20 to 25% | 15 to 20% |
| Hands (both) | 12 to 16% | 10 to 12% (four fingers or five) | 8 to 15% (mittens) |
| Torso and neck | 18 to 22% | 20% | 25% |
| Arms | 10 to 12% | 12% | 15% |
| Legs and feet | 15 to 18% | 18% | 25% |
| Gear and clothing detail | 10 to 15% | 10% | 0 to 5% (painted on) |

Three other limits matter as much as triangles, and chapter 6 and chapter 12 return to them: the vertex count after export (seams and hard edges split vertices, book one section 5.6), the bone count (40 to 70 deform bones for a hero, 20 to 30 for a crowd character), and influences per vertex (four in almost every runtime). A crowd character is usually limited by how many draw at once, so its LODs matter more than its LOD0. A hero is limited by close-ups, so its face and hands matter more than its total.

The Scavenger's base mesh, at 1,404 triangles, sits at the bottom of the crowd range. That is deliberate: it keeps every script in the book fast. Everything in this chapter scales to a 20 k mesh unchanged.

## 5.3 Poles: what they are and where they belong

A **pole** is a vertex on a quad mesh that does not have four edges. A 3-edge pole (an N-pole) appears where a loop turns a corner; a 5-edge pole (an E-pole) appears where a loop ends or two flows meet; 6 or more edges is a star, usually left behind by a branch or a careless merge. You cannot avoid poles on a closed character: a closed all-quad surface shaped like a sphere needs at least eight 3-edge poles, as a subdivided cube shows. What you control is where they sit.

| Pole | Typical cause | Where it is fine | Where it hurts |
| --- | --- | --- | --- |
| 3 edges | A loop turns a corner, a cap closes a tube | Fingertips, top of the skull, toe tips | Elbow and knee pivots, the outer corner of the mouth |
| 5 edges | Two loop flows merge, density changes | Chest, back, cheek, below the shoulder blade | On a hinge, inside the eye or mouth loops |
| 6 or more | Branches, merged vertices, booleans | Nowhere on a deforming area; acceptable on a flat cap | Anywhere that bends or shows a highlight |

Poles cause two problems in a game mesh. They pinch when the area deforms, because the faces around them shear unevenly. And they show as a dent in smooth shading, because the vertex normal averages an unusual set of faces. The second problem is visible even on a static character under a moving light. Find them with **Select > Select All by Trait > Poles by Count** in Edit Mode: Pole Count 4 with Type Not Equal To selects every pole, Type Greater Than selects only the 5 and 6-edge ones.

## 5.4 How the Skin-modifier base is made

The Skin modifier turns a graph of vertices and edges into a quad surface, using a radius per vertex. It is the quickest way to an all-quad base mesh with the right proportions, which is why `adv_common` uses it, and it is a good way to start a real character's base before sculpting. The script below rebuilds the Scavenger step by step and measures each stage.

```python
# file: ch05_skin_base.py
"""Chapter 5: how adv_common builds the Scavenger's base mesh, one step at a time.

A skeleton of vertices and edges, a radius per vertex, the Skin modifier, then
Subdivision Surface. Each stage is measured as a game artist would: triangles,
face types, poles and the edge loops that cross the elbow.
"""
import bpy
import adv_common as C
import ch05_topology as T


def evaluated_copy(ob, name):
    """A real mesh from the evaluated stack, so the audit sees what the modifiers made."""
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name = name
    return me


def report(label, me):
    a = T.audit(me)
    k, gaps = T.loops_across(me, "elbow.L", span=0.06)
    print(f"{label:22s} {a['verts']:5d} {a['faces']:5d} {a['tris']:5d}  {str(a['sides']):18s} "
          f"{str(a['poles']):32s} {k} loops, gaps {gaps}")


C.reset()
pts, edges = C.full_skeleton()
names = list(pts)
skel = bpy.data.meshes.new("Skeleton")
skel.from_pydata([pts[n][0] for n in names],
                 [(names.index(a), names.index(b)) for a, b in edges], [])
ob = C.link(bpy.data.objects.new("Scavenger_Build", skel))
print(f"skeleton: {len(skel.vertices)} vertices, {len(skel.edges)} edges, 0 faces")

skin = ob.modifiers.new("Skin", 'SKIN')        # adds the skin_vertices layer to the mesh
radii = skel.skin_vertices[0].data
for i, n in enumerate(names):
    r = pts[n][1]
    radii[i].radius = (r, r * 0.85)              # X wider than Y: a body is not round
radii[names.index("hips")].use_root = True       # the skin grows outward from here
for n in ("chest", "shoulder.L", "elbow.L", "wrist.L", "knee.L"):
    r = radii[names.index(n)].radius
    print(f"  radius at {n:10s} {r[0] * 100:4.1f} x {r[1] * 100:4.1f} cm")
print(f"skin options: branch_smoothing={skin.branch_smoothing}, "
      f"use_x_symmetry={skin.use_x_symmetry}, use_smooth_shade={skin.use_smooth_shade}")

print(f"{'stage':22s} {'verts':>5s} {'faces':>5s} {'tris':>5s}  {'face sides':18s} "
      f"{'poles (edges: count)':32s} loops within 6 cm of the elbow")
report("Skin", evaluated_copy(ob, "stage_skin"))
sub = ob.modifiers.new("Subdivision", 'SUBSURF')
for level in (1, 2):
    sub.levels = level
    report(f"Skin + Subdivision {level}", evaluated_copy(ob, f"stage_sub{level}"))

sub.levels = 1
before = evaluated_copy(ob, "stage_before")
skin.branch_smoothing = 1.0                      # smoother junctions, same topology
after = evaluated_copy(ob, "stage_smooth")
report("branch smoothing 1.0", after)
moved = max((a.co - b.co).length for a, b in zip(before.vertices, after.vertices))
print(f"  branch smoothing moved vertices by up to {moved * 1000:.0f} mm")
skin.branch_smoothing = 0.0

# adv_common does exactly this, then applies the stack and shades smooth.
ref = C.make_scavenger_base("Scavenger_Ref")
report("make_scavenger_base()", ref.data)
a = T.audit(ref.data)
print(f"poles by nearest joint: {a['pole_sites']}")
print(f"height {ref.dimensions.z:.3f} m, arm span {ref.dimensions.x:.3f} m, "
      f"depth {ref.dimensions.y:.3f} m")
```
```text
skeleton: 22 vertices, 21 edges, 0 faces
  radius at chest      18.0 x 15.3 cm
  radius at shoulder.L  7.0 x  6.0 cm
  radius at elbow.L     5.0 x  4.3 cm
  radius at wrist.L     4.0 x  3.4 cm
  radius at knee.L      6.0 x  5.1 cm
skin options: branch_smoothing=0.0, use_x_symmetry=True, use_smooth_shade=False
stage                  verts faces  tris  face sides         poles (edges: count)             loops within 6 cm of the elbow
Skin                     174   179   344  {3: 14, 4: 165}    {3: 20, 5: 4, 6: 8, 7: 2}        1 loops, gaps []
Skin + Subdivision 1     704   702  1404  {4: 702}           {3: 34, 5: 4, 6: 8, 7: 2}        3 loops, gaps [4.0, 4.1]
Skin + Subdivision 2    2810  2808  5616  {4: 2808}          {3: 34, 5: 4, 6: 8, 7: 2}        6 loops, gaps [2.0, 2.0, 2.0, 2.1, 2.1]
branch smoothing 1.0     704   702  1404  {4: 702}           {3: 34, 5: 4, 6: 8, 7: 2}        3 loops, gaps [4.0, 4.1]
  branch smoothing moved vertices by up to 50 mm
make_scavenger_base()    704   702  1404  {4: 702}           {3: 34, 5: 4, 6: 8, 7: 2}        3 loops, gaps [4.0, 4.1]
poles by nearest joint: {'spine': 6, 'shoulder.L': 6, 'shoulder.R': 6, 'head_top': 4, 'hand_tip.L': 4, 'hand_tip.R': 4, 'hip.L': 4, 'hip.R': 4, 'toe.L': 4, 'toe.R': 4, 'hips': 2}
height 1.744 m, arm span 1.591 m, depth 0.236 m
```

What each stage teaches:

- **The skeleton is the design.** Twenty-two vertices and 21 edges define the whole character: the joint positions from `adv_common.SKELETON` and their mirrors. Each vertex has an X and a Y radius; the script makes Y 85 percent of X, so limbs and torso are slightly flattened front to back, as bodies are. The **root** vertex (the hips) is where the modifier starts its walk through the graph to orient each limb.
- **The raw skin is coarse and has triangles.** At 344 triangles the limbs are four-sided boxes, and the output contains 14 triangles; the manual notes that some triangles appear around intersections. There is only one loop near the elbow: the ring on the elbow vertex itself, because the modifier puts rings only at skeleton vertices.
- **One Subdivision level makes it all quads and gives three loops per joint**, 4 cm apart on the arm. Two levels give loops every 2 cm and 5,616 triangles: far more than a crowd character needs, and the density is still even, not concentrated at the joints.
- **The poles do not change with subdivision.** The 4 five-edge, 8 six-edge and 2 seven-edge poles come from the branch points: the chest, where neck and arms leave the torso, and the hips, where the legs leave it. Most of the 3-edge poles close the caps of the hands, feet and head (four per cap); the rest sit with the star poles at the junctions. None sits on an elbow or knee, which is what the rules ask for, but the shoulder and hip poles are exactly where ball joints bend. A hand-built base would move them onto the chest, back and buttocks.
- **Branch smoothing relaxes positions, not topology.** At 1.0 it moved vertices by up to 50 mm near the junctions and left every count the same. Use it to soften the shoulders and groin of a blockout, but expect the surface to shrink there.

Two Skin modifier tools are worth knowing even though the script does not use them. **Create Armature** in the modifier panel builds a bone per edge and adds vertex groups and an Armature modifier below the Skin modifier, which is a fast way to test a blockout's deformation. **Mark Loose** on a branch vertex lets the output stretch between its neighbors instead of adding tight extra loops along each branch; it changes the topology around the junction, so check the poles afterward.

## 5.5 Improving the base by script: checks and joint loops

The module `ch05_topology.py` holds the tools the rest of the chapter imports: `joint_frame()` for a hinge's pivot and limb axis, `add_joint_loops()`, and `audit()`. Running it demonstrates all three.

```python
# file: ch05_topology.py
"""Chapter 5: topology checks and joint loops for the Scavenger (module; run it for a demo).

Functions here are imported by ch05_deform_test.py and ch05_figure.py:
  joint_frame()     pivot and limb axis of a hinge joint, from adv_common's skeleton
  add_joint_loops() bisect extra edge loops either side of each hinge pivot
  audit()           symmetry, manifold, face-type and pole checks as one dict
"""
from collections import Counter
import bpy
import bmesh
import numpy as np
from mathutils import kdtree
import adv_common as C

PTS, _ = C.full_skeleton()
# Hinge joints: (upper joint, pivot, lower joint). Elbows and knees bend on one axis.
HINGES = {s: (f"{a}.{s[-1]}", f"{b}.{s[-1]}", f"{c}.{s[-1]}")
          for s, (a, b, c) in {"elbow.L": ("shoulder", "elbow", "wrist"),
                               "elbow.R": ("shoulder", "elbow", "wrist"),
                               "knee.L": ("hip", "knee", "ankle"),
                               "knee.R": ("hip", "knee", "ankle")}.items()}


def joint_frame(joint):
    """Pivot point and the limb axis there (mean of the two bone directions)."""
    a, b, c = (PTS[n][0] for n in HINGES[joint])
    axis = ((b - a).normalized() + (c - b).normalized()).normalized()
    return b.copy(), axis


def add_joint_loops(mesh, joints=tuple(HINGES), offsets=(-0.02, 0.02), reach=0.14):
    """Cut one loop per offset across each joint, perpendicular to the limb.

    bisect_plane only touches the faces passed in, so the plane through the left
    elbow cannot slice the torso or the other arm. On a tube whose loops already
    run across the limb, the cut crosses the long edges and every quad splits
    into two quads.
    """
    bm = bmesh.new()
    bm.from_mesh(mesh)
    added = 0
    for j in joints:
        pivot, axis = joint_frame(j)
        for off in offsets:
            faces = [f for f in bm.faces if (f.calc_center_median() - pivot).length < reach]
            geom = faces + list({e for f in faces for e in f.edges}) + \
                list({v for f in faces for v in f.verts})
            res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=pivot + axis * off,
                                         plane_no=axis)
            added += sum(isinstance(g, bmesh.types.BMVert) for g in res["geom_cut"])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return added


def nearest_joint(co):
    return min(PTS, key=lambda n: (PTS[n][0] - co).length)


def audit(mesh, mirror_tol=1e-4, pole_radius=0.06):
    """Checks a deforming character mesh must pass before rigging."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    out = {"verts": len(bm.verts), "faces": len(bm.faces),
           "tris": sum(len(f.verts) - 2 for f in bm.faces),
           "sides": dict(sorted(Counter(len(f.verts) for f in bm.faces).items())),
           "non_manifold_edges": sum(not e.is_manifold for e in bm.edges),
           "boundary_edges": sum(e.is_boundary for e in bm.edges),
           "flipped_edges": sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
           "loose_verts": sum(not v.link_edges for v in bm.verts)}
    # Symmetry: every vertex needs a partner at its X-mirrored position.
    kd = kdtree.KDTree(len(bm.verts))
    for v in bm.verts:
        kd.insert(v.co, v.index)
    kd.balance()
    errs = [kd.find((-v.co.x, v.co.y, v.co.z))[2] for v in bm.verts]
    out["mirror_max_mm"] = round(max(errs) * 1000, 3)
    out["mirror_misses"] = sum(e > mirror_tol for e in errs)
    # Poles: vertices that do not have exactly four edges (manifold ones only).
    poles = [v for v in bm.verts if len(v.link_edges) != 4 and v.is_manifold]
    out["poles"] = dict(sorted(Counter(len(v.link_edges) for v in poles).items()))
    out["pole_sites"] = dict(Counter(nearest_joint(v.co) for v in poles).most_common())
    hinge_pts = [PTS[HINGES[j][1]][0] for j in HINGES]
    out["poles_on_hinges"] = sum(1 for v in poles
                                 if min((v.co - p).length for p in hinge_pts) < pole_radius)
    bm.free()
    return out


def loops_across(mesh, joint, span=0.045, reach=0.12, gap=0.006):
    """Edge loops crossing the limb within +-span of the pivot.

    Vertices near the limb are sorted by their distance along the limb axis;
    a jump of more than `gap` starts a new loop (a ring is not perfectly flat,
    so its own vertices spread a few millimetres). Returns the count and the
    spacing between neighboring loops in centimetres."""
    pivot, axis = joint_frame(joint)
    co = np.array([v.co[:] for v in mesh.vertices])
    rel = co - np.array(pivot[:])
    t = rel @ np.array(axis[:])
    rad = np.linalg.norm(rel - np.outer(t, np.array(axis[:])), axis=1)
    ts = np.sort(t[(np.abs(t) < span + 0.02) & (rad < reach)])
    rings = [[ts[0]]] if len(ts) else []
    for x in ts[1:]:
        if x - rings[-1][-1] > gap:
            rings.append([])
        rings[-1].append(x)
    mid = [float(np.mean(r)) for r in rings if abs(np.mean(r)) < span]
    return len(mid), [round((b - a) * 100, 1) for a, b in zip(mid, mid[1:])]


if __name__ == "__main__":
    C.reset()
    base = C.make_scavenger_base()
    better = C.make_scavenger_base("Scavenger_Loops")
    n = add_joint_loops(better.data)
    print(f"bisect added {n} vertices: 8 cuts (2 per hinge), {n // 8} per cut")
    for ob in (base, better):
        a = audit(ob.data)
        print(f"{ob.name}: {a['verts']} verts, {a['tris']} tris, face sides {a['sides']}")
        print(f"  manifold: {a['non_manifold_edges']} non-manifold, {a['boundary_edges']} boundary, "
              f"{a['flipped_edges']} flipped, {a['loose_verts']} loose")
        print(f"  mirror: max error {a['mirror_max_mm']} mm, {a['mirror_misses']} misses")
        print(f"  poles {a['poles']} near {a['pole_sites']}; on elbows/knees: {a['poles_on_hinges']}")
        for j in ("elbow.L", "knee.L"):
            k, gaps = loops_across(ob.data, j)
            print(f"  {j}: {k} loops within 4.5 cm of the pivot, gaps {gaps} cm")
    # A broken copy: the audit must catch a nudged vertex and a deleted face.
    broken = better.copy()
    broken.data = better.data.copy()
    C.link(broken)
    bm = bmesh.new()
    bm.from_mesh(broken.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.verts[100].co.x += 0.003
    bmesh.ops.delete(bm, geom=[bm.faces[0]], context='FACES_ONLY')
    bm.to_mesh(broken.data)
    bm.free()
    a = audit(broken.data)
    print(f"broken copy: {a['boundary_edges']} boundary edges, mirror max {a['mirror_max_mm']} mm, "
          f"{a['mirror_misses']} misses")
    bpy.data.objects.remove(broken)
    bpy.ops.wm.save_as_mainfile(filepath=C.work("ch05_topology.blend"))
```
```text
bisect added 64 vertices: 8 cuts (2 per hinge), 8 per cut
Scavenger: 704 verts, 1404 tris, face sides {4: 702}
  manifold: 0 non-manifold, 0 boundary, 0 flipped, 0 loose
  mirror: max error 0.0 mm, 0 misses
  poles {3: 34, 5: 4, 6: 8, 7: 2} near {'spine': 6, 'shoulder.L': 6, 'shoulder.R': 6, 'head_top': 4, 'hand_tip.L': 4, 'hand_tip.R': 4, 'hip.L': 4, 'hip.R': 4, 'toe.L': 4, 'toe.R': 4, 'hips': 2}; on elbows/knees: 0
  elbow.L: 3 loops within 4.5 cm of the pivot, gaps [4.0, 4.1] cm
  knee.L: 1 loops within 4.5 cm of the pivot, gaps [] cm
Scavenger_Loops: 768 verts, 1532 tris, face sides {4: 766}
  manifold: 0 non-manifold, 0 boundary, 0 flipped, 0 loose
  mirror: max error 0.0 mm, 0 misses
  poles {3: 34, 5: 4, 6: 8, 7: 2} near {'spine': 6, 'shoulder.L': 6, 'shoulder.R': 6, 'head_top': 4, 'hand_tip.L': 4, 'hand_tip.R': 4, 'hip.L': 4, 'hip.R': 4, 'toe.L': 4, 'toe.R': 4, 'hips': 2}; on elbows/knees: 0
  elbow.L: 5 loops within 4.5 cm of the pivot, gaps [1.8, 2.2, 1.8, 2.3] cm
  knee.L: 3 loops within 4.5 cm of the pivot, gaps [1.7, 2.3] cm
broken copy: 4 boundary edges, mirror max 3.0 mm, 2 misses
```

**The audit** runs the checks a character must pass before anyone rigs it:

- **Manifold.** No edge with more than two faces, no boundary edges (holes), no edges whose two faces have opposite normals (`is_contiguous` false), no loose vertices. The Armature modifier does not care, but normal baking, voxel-based tools, outlines and engine collision do.
- **Symmetry.** For every vertex, a KD-tree finds the nearest vertex to its mirror position. The maximum error and the number of vertices without a partner within 0.1 mm are the numbers to watch. Symmetric topology is what makes mirrored weights (chapter 12) and mirrored animation work.
- **Face types and poles.** All quads, and a count of poles by edge number, with the joint each is nearest to and how many sit within 6 cm of an elbow or knee.

The broken copy proves the checks work: deleting one face leaves 4 boundary edges, and a vertex nudged 3 mm along X leaves two vertices without a mirror partner (the nudged one and its twin).

**The joint loops** come from `bmesh.ops.bisect_plane()`. For each hinge, the plane passes through a point 2 cm along the limb axis on either side of the pivot, with the axis as its normal. Two details make it safe:

- The operator only cuts the geometry passed in `geom`. Passing only the faces within 14 cm of the pivot means the plane through the left elbow cannot slice the torso or the other arm, even though the plane itself is infinite.
- On a tube whose loops already run across the limb, the plane crosses the long edges of each ring of quads, so every quad splits into two quads. The output confirms it: 766 faces, all with four sides. Each cut adds a ring of 8 vertices, 64 in total for 8 cuts, and 128 triangles.

The audit after the cuts is identical to the one before except where it should differ: the elbow now has 5 loops within 4.5 cm of its pivot, about 2 cm apart, and the knee has 3 instead of 1. Symmetry survived because the cuts were made with mirrored joint frames on both sides.

<figure markdown="span">
  ![The Scavenger base mesh with joint loops added at the elbows and knees: 1,532 triangles, all quads, in clay with a wireframe overlay. The tighter loops at the knees and elbows stand out against the even 4 to 5 cm spacing elsewhere, and the large torso faces show where the Skin modifier's junction poles sit.](images/blender-advanced/fig_ch05_base.png){ loading=lazy }
  <figcaption>The Scavenger base mesh with joint loops added at the elbows and knees: 1,532 triangles, all quads, in clay with a wireframe overlay. The tighter loops at the knees and elbows stand out against the even 4 to 5 cm spacing elsewhere, and the large torso faces show where the Skin modifier's junction poles sit.</figcaption>
</figure>

The UI equivalent is **Ctrl+R** (Loop Cut and Slide) on a ring that crosses the joint, then sliding the new loop toward the pivot. The script's advantage is that it places the loop at an exact distance along the bone's axis, the same on both sides, and can be run again on a new base mesh in a second.

## 5.6 The deformation test

Loops are only worth their triangles if they deform better. `ch05_deform_test.py` binds both meshes to the Scavenger's 17-bone deform rig with automatic weights, bends the left elbow and knee to 90 and 130 degrees by rotating the forearm and shin about their pivots, and measures three things:

- **Volume lost**: the closed mesh's volume at rest minus its volume posed, from the signed volume of its triangles. The script also divides the loss by the rest cross-section at the pivot, which gives "centimeters of limb": how much length of forearm or thigh has vanished into the joint.
- **Outer kink**: the sharpest turn between consecutive vertices along the outside of the joint. This is the silhouette the player sees on a bent elbow or knee.
- **p90 stretch**: the 90th percentile of edge length change near the joint, as a proxy for texture stretch.

```python
# file: ch05_deform_test.py
"""Chapter 5: bend the elbow and knee with the rig and measure the damage (module + demo).

Two meshes, the Skin-modifier base and the same mesh with two extra loops at each
hinge, are bound with automatic weights and posed. For each bend we measure:
  volume lost   closed-mesh volume before minus after, in cm3 and in centimetres
                of limb (loss divided by the rest cross-section at the pivot)
  outer kink    the sharpest turn along the row of vertices on the outside of
                the joint: the silhouette the player sees
  p90 stretch   90th percentile of |length change| of edges within 12 cm
"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
import adv_common as C
import ch05_topology as T

# bone, pivot joint, world rotation axis that flexes it, outward side of the joint
BENDS = [("forearm.L", "elbow.L", Vector((0, 0, -1)), (0, 1, 0)),    # forearm swings forward
         ("shin.L", "knee.L", Vector((1, 0, 0)), (0, -1, 0))]        # heel swings back


def pose(rig, bone=None, joint=None, axis=None, deg=0.0):
    """Rest pose, then rotate one bone about its pivot by deg (armature space)."""
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    if bone:
        h = T.PTS[joint][0]
        rot = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ \
            Matrix.Translation(-h)
        pb = rig.pose.bones[bone]
        pb.matrix = rot @ pb.bone.matrix_local
    bpy.context.view_layer.update()


def evaluated(ob):
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    e.to_mesh_clear()
    return co.reshape(-1, 3), tri.reshape(-1, 3)


def volume(co, tri):
    a, b, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    return np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0


def section_area(co, tri, pivot, n, reach=0.16):
    """Area of the rest mesh cut by the plane through pivot with normal n.

    Each crossing triangle gives one segment, oriented with the surface normal so
    the fan of triangles from the pivot sums to the enclosed area."""
    d = (co - pivot) @ n
    area = 0.0
    for t in tri:
        p, s = co[t], d[t]
        if s.min() >= 0 or s.max() <= 0 or np.linalg.norm(p - pivot, axis=1).min() > reach:
            continue
        seg = [p[i] + s[i] / (s[i] - s[(i + 1) % 3]) * (p[(i + 1) % 3] - p[i])
               for i in range(3) if (s[i] > 0) != (s[(i + 1) % 3] > 0)]
        a, b = seg
        if np.dot(b - a, np.cross(n, np.cross(p[1] - p[0], p[2] - p[0]))) < 0:
            a, b = b, a
        area += 0.5 * np.dot(np.cross(a - pivot, b - pivot), n)
    return area


def outer_kink(rest, posed, pivot, axis, outer, span=0.1):
    rel = rest - pivot
    t = rel @ axis
    rad = rel - np.outer(t, axis)
    cos = (rad @ outer) / np.linalg.norm(rad, axis=1)
    row = [i for i in np.argsort(t) if abs(t[i]) < span and cos[i] > 0.92]
    p = posed[row]
    turns = [math.degrees(math.acos(np.clip(np.dot(b - a, c - b) / np.linalg.norm(b - a) /
                                            np.linalg.norm(c - b), -1, 1)))
             for a, b, c in zip(p, p[1:], p[2:])]
    return max(turns)


def test(ob, rig, angles=(90, 130)):
    edges = np.array([e.vertices[:] for e in ob.data.edges])
    pose(rig)
    rest, tri = evaluated(ob)
    v0 = volume(rest, tri)
    rows = []
    for bone, joint, axis, outer in BENDS:
        pivot, limb = (np.array(x[:]) for x in T.joint_frame(joint))
        area = section_area(rest, tri, pivot, limb)
        near = np.linalg.norm(rest[edges[:, 0]] - pivot, axis=1) < 0.12
        l0 = np.linalg.norm(rest[edges[near, 0]] - rest[edges[near, 1]], axis=1)
        for deg in angles:
            pose(rig, bone, joint, axis, deg)
            posed, _ = evaluated(ob)
            lost = v0 - volume(posed, tri)
            l1 = np.linalg.norm(posed[edges[near, 0]] - posed[edges[near, 1]], axis=1)
            rows.append((joint.split(".")[0], deg, lost * 1e6, lost / area * 100,
                         outer_kink(rest, posed, pivot, limb, np.array(outer)),
                         np.percentile(np.abs(l1 / l0 - 1), 90) * 100, area * 1e4))
    pose(rig)
    return rows


if __name__ == "__main__":
    C.reset()
    results = {}
    for label, loops in (("base", False), ("joint loops", True)):
        ob = C.make_scavenger_base("Scavenger_" + label.replace(" ", "_"))
        if loops:
            T.add_joint_loops(ob.data)
        rig = C.make_scavenger_armature(ob, name="Rig_" + label.replace(" ", "_"))
        results[label] = test(ob, rig)
        print(f"{label}: {C.tri_count(ob)} tris; rest section elbow "
              f"{results[label][0][6]:.1f} cm2, knee {results[label][2][6]:.1f} cm2")
        ob.hide_set(True)
        rig.hide_set(True)

    print(f"{'joint':6s} {'bend':>4s} | {'lost cm3':>16s} | {'cm of limb':>12s} | "
          f"{'outer kink deg':>14s} | {'p90 stretch %':>13s}")
    for a, b in zip(results["base"], results["joint loops"]):
        print(f"{a[0]:6s} {a[1]:4d} | {a[2]:6.0f} -> {b[2]:6.0f} | {a[3]:4.1f} -> {b[3]:4.1f} | "
              f"{a[4]:5.1f} -> {b[4]:5.1f} | {a[5]:4.0f} -> {b[5]:4.0f}")
    saved = [1 - b[2] / a[2] for a, b in zip(results["base"], results["joint loops"])]
    print(f"joint loops cut volume loss by {min(saved):.0%} to {max(saved):.0%} for 128 more triangles")
```
```text
base: 1404 tris; rest section elbow 52.9 cm2, knee 77.1 cm2
joint loops: 1532 tris; rest section elbow 52.9 cm2, knee 77.1 cm2
joint  bend |         lost cm3 |   cm of limb | outer kink deg | p90 stretch %
elbow    90 |    151 ->    114 |  2.9 ->  2.2 |  49.4 ->  30.1 |   26 ->   32
elbow   130 |    225 ->    171 |  4.3 ->  3.2 |  65.2 ->  37.9 |   26 ->   36
knee     90 |    238 ->    188 |  3.1 ->  2.4 |  50.3 ->  25.9 |   27 ->   38
knee    130 |    376 ->    289 |  4.9 ->  3.8 |  66.7 ->  33.8 |   29 ->   41
joint loops cut volume loss by 21% to 24% for 128 more triangles
```

Two extra loops per hinge, 128 triangles in all, cut the volume loss by 21 to 24 percent and roughly halved the outer kink: at 130 degrees the elbow goes from a 65-degree corner to a 38-degree one, and the knee from 67 to 34. The figure shows the difference from above. The base mesh folds over one vertex and comes to a point; the joint-loops mesh turns the same corner over three.

<figure markdown="span">
  ![The Scavenger's left elbow bent 130 degrees by the deform rig, seen from above. Left: the Skin-modifier base, loops 4 cm apart, with a pointed outer elbow. Right: the same mesh with two extra loops 2 cm either side of the pivot, which rounds the corner and keeps more of the joint's volume.](images/blender-advanced/fig_ch05_elbow.png){ loading=lazy }
  <figcaption>The Scavenger's left elbow bent 130 degrees by the deform rig, seen from above. Left: the Skin-modifier base, loops 4 cm apart, with a pointed outer elbow. Right: the same mesh with two extra loops 2 cm either side of the pivot, which rounds the corner and keeps more of the joint's volume.</figcaption>
</figure>

The stretch column goes the other way, from 26 to 36 percent at the elbow. Most of the bend now happens across the short edges beside the pivot, so each of them stretches by a larger fraction. It is a real cost: a texture detail on the outer elbow will smear more. It is also the cheapest of the three to hide, with a detail-free texture region at the joint, and it is invisible next to a pointed silhouette.

What topology cannot fix is the loss that remains. Even with good loops, the 130-degree knee loses 289 cm³, almost 4 cm of thigh. The production fixes are corrective shape keys driven by the joint angle (chapter 12) and helper bones that push the outer joint out. Good loops make those fixes small; bad loops make them impossible, because a corrective shape needs vertices in the right place to move.

## 5.7 Hands at game budgets

Hands are the most expensive part of a game character per square centimeter: five narrow tubes, each with three hinges, and a thumb that rotates on two axes. Every finger joint needs at least one loop, and every finger needs enough sides to read as round. The script builds four hand designs with the Skin modifier, one skeleton vertex per knuckle, and counts them.

```python
# file: ch05_hands.py
"""Chapter 5: what a hand costs. Four hand designs built with the Skin modifier.

Each finger is a chain of skeleton vertices, one per knuckle, so every knuckle
gets an edge loop. The palm is a short spine from the wrist to the knuckle line.
Counts are for one hand, at Skin level and after one Subdivision level.
"""
import bpy
from mathutils import Vector
import adv_common as C

# Finger: (y offset at the knuckle line in m, radius, segment lengths in m).
# X runs from the wrist to the fingertips, -Y is the thumb side.
THUMB = (-0.035, 0.011, (0.035, 0.03, 0.025))
DESIGNS = {
    "mitten (fingers fused)": [(0.0, 0.022, (0.045, 0.04))],
    "mitten + thumb": [(0.0, 0.022, (0.045, 0.04)), THUMB],
    "3 fingers + thumb": [(-0.016, 0.010, (0.04, 0.025, 0.02)), (0.0, 0.010, (0.044, 0.028, 0.02)),
                          (0.018, 0.011, (0.04, 0.025, 0.02)), THUMB],
    "5 fingers": [(-0.018, 0.0085, (0.04, 0.025, 0.02)), (-0.006, 0.0085, (0.044, 0.028, 0.02)),
                  (0.006, 0.008, (0.042, 0.026, 0.02)), (0.018, 0.007, (0.034, 0.02, 0.018)),
                  THUMB],
}


def make_hand(name, fingers):
    verts, radii, edges = [Vector((0, 0, 0)), Vector((0.08, 0, 0))], [0.03, 0.035], [(0, 1)]
    for y, r, segs in fingers:
        thumb = y < -0.03
        start = Vector((0.025, -0.02, 0)) if thumb else Vector((0.09, y, 0))
        d = Vector((0.6, -0.8, 0)).normalized() if thumb else Vector((1, 0, 0))
        prev = 0 if thumb else 1                       # the thumb grows from the wrist end
        verts.append(start)
        radii.append(r * 1.3)
        edges.append((prev, len(verts) - 1))
        p = start
        for i, s in enumerate(segs):
            p = p + d * s
            verts.append(p.copy())
            radii.append(r * (0.9 - 0.1 * i))            # fingers taper toward the tip
            edges.append((len(verts) - 2, len(verts) - 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    ob = C.link(bpy.data.objects.new(name, me))
    ob.modifiers.new("Skin", 'SKIN')
    for sv, r in zip(me.skin_vertices[0].data, radii):
        sv.radius = (r, r * 0.6)                          # hands are flat
    me.skin_vertices[0].data[0].use_root = True
    return ob


def counts(ob):
    deps = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(deps).to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    n_gons = sum(len(p.vertices) > 4 for p in me.polygons)
    ob.evaluated_get(deps).to_mesh_clear()
    return tris, n_gons


C.reset()
print(f"{'design':24s} {'segments':>8s} {'Skin':>5s} {'Sub1':>5s}  "
      f"{'pair at Skin vs 1.5k / 5k body':>30s}  {'pair at Sub1 vs 20k':>19s}")
for label, fingers in DESIGNS.items():
    ob = make_hand(label, fingers)
    t0, ng = counts(ob)
    sub = ob.modifiers.new("Subdivision", 'SUBSURF')
    sub.levels = 1
    t1, _ = counts(ob)
    segs = sum(len(f[2]) for f in fingers)             # one loop per finger joint
    low = f"{2 * t0:4d} tris = {2 * t0 / 1500:4.0%} / {2 * t0 / 5000:3.0%}"
    print(f"{label:24s} {segs:8d} {t0:5d} {t1:5d}  {low:>30s}  {2 * t1:6d} = {2 * t1 / 20000:4.0%}"
          + (f"  ({ng} n-gons at Skin level)" if ng else ""))
```
```text
design                   segments  Skin  Sub1  pair at Skin vs 1.5k / 5k body  pair at Sub1 vs 20k
mitten (fingers fused)          2    60   240           120 tris =   8% /  2%     480 =   2%
mitten + thumb                  5   132   528           264 tris =  18% /  5%    1056 =   5%
3 fingers + thumb              12   280  1120           560 tris =  37% / 11%    2240 =  11%  (1 n-gons at Skin level)
5 fingers                      15   388  1552           776 tris =  52% / 16%    3104 =  16%
```

The numbers decide the design for each budget:

- **A 1.5 k mobile crowd character** cannot afford fingers. Two mitten-and-thumb hands at Skin level are 264 triangles, 18 percent of the body. Five-fingered hands would take more than half.
- **A 5 to 6 k character** can have fingers at the low density: 560 triangles for three fingers and a thumb (11 percent), or 776 for five (16 percent). Stylized games often choose four digits, partly for this reason; it also saves finger bones.
- **A 20 k hero** can afford five subdivided fingers: 3,104 triangles is 16 percent. Even there, a hand-built hand does better than a subdivided Skin hand: three loops at each knuckle where it bends, and fewer sides on the finger backs where nothing does.

The "3 fingers + thumb" hand also shows a Skin modifier weakness: one n-gon at the palm, where four fingers branch from one vertex. A hand-built hand avoids that by giving each finger its own knuckle vertex on a palm with a real knuckle row, and by placing the 5-edge poles that the fingers create on the back of the hand, where little bends.

Two hand-specific rules matter in a rig. Keep the fingers slightly curled and spread in the rest pose (5 to 15 degrees at each knuckle), so automatic weights and the bind pose sit in the middle of the fingers' range rather than at one end of it. And give the thumb's base loops a diagonal flow toward the wrist, because the thumb rotates across the palm, not along it.

## 5.8 Clothes and gear: separate meshes or one

A character in clothes is either one skinned mesh with the clothes modeled in, or a body plus separate meshes that share its skeleton. The choice affects triangles, draw calls, clipping and customization.

| Approach | Draw calls | Triangles | Clipping risk | Customization | Use it for |
| --- | --- | --- | --- | --- | --- |
| One mesh, clothes modeled in, hidden body removed | 1 | Lowest: nothing hidden is kept | None | None without a new mesh | Crowd and enemy characters, a fixed hero outfit |
| Body plus skinned outfit pieces | 1 per piece and material | Body parts under clothes are wasted unless masked | High where cloth is tight | Swap pieces at runtime | Games with outfit choice; heroes with layers |
| Body with masked regions plus outfit pieces | 1 per piece | Hidden body faces deleted per outfit, or hidden with a mask | Low | Swap pieces; each piece knows what it hides | The standard for customization |
| Rigid gear parented to one bone | 1 per piece, often batched | Only the gear | None on rigid parts | Swap freely | Helmets, pouches, weapons, armor plates |

Three practical rules follow:

- **Delete what nobody sees.** Body faces under a jacket cost triangles, skinning time and overdraw, and they poke through when the jacket and body deform differently. If the outfit is fixed, delete them. If outfits swap, store which body regions each piece hides (a vertex group per region, or per-region body meshes) and hide them when the piece is worn.
- **Weight clothes from the body.** A skinned outfit piece should take its weights from the body by transfer, not by automatic weights, so the two deform alike (chapter 12's Data Transfer workflow). Then make the cloth one or two centimeters thicker at the joints than its rest-pose offset suggests, because linear blend skinning shrinks both, but not equally.
- **Rigid is cheaper than skinned.** A helmet or a holstered tool parented to one bone costs nothing to skin and never clips by deformation. The Scavenger's harness pouches, knee plates and helmet are rigid pieces for that reason; its jacket is part of the body mesh.

## 5.9 Walkthrough: box-modeling a game head at 1 to 2 k triangles

A game head built from a box is a classic exercise because it forces every topology decision in a small space: loops around the eyes and mouth, poles placed in the cheeks, a neck that must match the body. Work with a Mirror modifier so you only build half.

1. **Start with a sphere-like box.** **Shift+A > Mesh > Cube**. In Edit Mode select all and use **right-click > Subdivide** with Number of Cuts 3 (an odd number of cuts would leave no vertices on the center line), then **Mesh > Transform > To Sphere** (**Shift+Alt+S**) and type 1. You have a round cage of 96 quads with eight 3-edge poles at the old cube corners. In Object Mode, scale it until the sidebar (**N**) shows a height of about 0.22 m, and apply the scale (**Ctrl+A > Scale**).
2. **Mirror it.** Select the vertices with negative X and delete them (**X > Vertices**). Add a **Mirror** modifier with **Clipping** on, so center vertices cannot cross the middle. Turn on **Overlays > Statistics**: 48 faces on this half.
3. **Block the shape.** Use **Proportional Editing** (**O**) with a large radius to pull the jaw forward and down, flatten the face plane, push the back of the skull out and narrow the temples. Check the side view (**Numpad 3**): a game head reads by its profile first.
4. **Add the face density.** Add two or three loops with **Ctrl+R** across the face, vertically and horizontally. Keep them roughly even; you want about 8 faces from brow to chin on the front.
5. **Make the eye loops.** Select the two or four faces where the eye sits and **Inset** (**I**) twice. You now have two concentric rings around the eye: the eyelids and the socket rim. Extrude the inner faces inward (**E**, then move along the normal) to form the socket, or delete them if the eye is a separate mesh.
6. **Make the mouth loops.** Select the faces along the mouth line and inset twice in the same way. Cut the lip line with the **Knife** (**K**) or an edge loop through the middle of the inner ring, so the lips can part for a mouth-open shape. Keep the mouth corners free of poles: if one appears there, move it outward into the cheek.
7. **Place the poles in the mask.** Where the eye rings and mouth rings meet the rest of the head, 5-edge poles appear. Slide them (**G G**) into the cheek, between the eye's outer ring and the mouth's outer ring. That area moves little when the face animates, and it is where artists expect them.
8. **Pull the nose and ears.** Extrude the faces between the eyes and above the mouth forward for the nose (**E**) and shape them. For ears, inset a face on the side of the head, extrude it out and flatten it; at this budget an ear is 10 to 20 quads and a normal map does the rest.
9. **Match the neck.** Select the bottom faces and extrude down to a neck ring. Give it the same vertex count as the body's neck ring (8 on the Scavenger base, 12 to 16 on a hero), so the two can be joined and merged without a seam.
10. **Check it.** **Select > Select All by Trait > Faces by Sides** with Number 4 and Type Greater Than should select nothing. **Poles by Count** with Type Greater Than should find only the cheek poles and none in the eye or mouth rings. Aim for 300 to 500 quads on the half you model, which is 1.2 to 2 k triangles once mirrored. Apply the Mirror modifier, run **Mesh > Snap to Symmetry** if any center vertices drifted, and run the chapter's `audit()` on it from the Python console.

You should end with a head whose loops ring the eyes and mouth, whose profile reads from the side, and whose neck joins the body with matching vertex counts. Chapter 12 builds the face shapes on a head like this.

## 5.10 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Even loop spacing on limbs | Elbows and knees fold to a point; volume collapses | Two loops close to each hinge pivot, fewer on straight sections (exercise 1 keeps the budget) |
| Loops at the wrong distance from the pivot | Too close: heavy stretch; too far: no benefit | About 0.3 to 0.4 times the limb radius (exercise 4) |
| Diagonal loops across a hinge | Faces shear and twist when the joint bends | Loops perpendicular to the bone; re-cut with a bone-aligned plane |
| A pole on the elbow, knee or mouth corner | Pinching and a shading dent in motion | Move poles to the chest, back or cheek with edge slides |
| Branch poles left at the shoulders from a Skin base | Shoulder collapses when the arm lifts | Rebuild the shoulder with diagonal flow before the sculpt |
| Asymmetric topology | Mirrored weights and shapes fail on one side | Model with a Mirror modifier; audit symmetry; **Mesh > Symmetrize** |
| Hidden body faces kept under clothes | Poke-through, wasted triangles and skinning | Delete them, or mask them per outfit |
| Fingers modeled straight and closed | Fingers deform badly when curled; weights bleed between fingers | Slightly curled and spread rest pose; a gap between fingers |
| Budget spent evenly across the body | A low-detail face with a high-detail back | Split the budget by region and camera (5.2) |
| Judging deformation in the rest pose | Problems found after UVs and bakes | Bend every joint to its limit before UVs; keep the test script |

## 5.11 Pro tips

- Keep a deformation test file with the rig and a pose library of extremes (arms up, deep squat, fists, head turned) and run it on every topology change.
- Measure, do not eyeball. The volume and kink numbers in 5.6 take one second to compute and settle arguments.
- When the budget is fixed, move loops instead of adding them. Exercise 1 shows the same gain at the same triangle count.
- Base the loop count of each limb ring on the silhouette distance: 8 sides for a crowd forearm, 10 to 12 for a hero, more on the thigh than the shin.
- Build the head and hands as separate meshes during modeling and join them at the end. They are the parts most often rebuilt.
- Give every character the same neck and wrist ring counts, so heads and hands can be swapped between bodies.
- Rest pose matters: arms at 45 to 60 degrees below horizontal (an A-pose) put the shoulder loops in the middle of their range. A T-pose, as the Scavenger uses for simplicity, stretches the shoulder more when the arms come down.

## Exercises

1. **Same budget, better joints.** After `add_joint_loops()`, remove one loop from the middle of each upper arm, forearm, thigh and shin with `bmesh.ops.dissolve_edges(..., use_verts=True)`, so the mesh returns to 1,404 triangles. Run the deformation test on the base, the joint-loops mesh and the redistributed mesh, and report whether the redistributed one keeps the gains.
2. **Smoother weights.** On the joint-loops mesh, smooth the weights of the two bones at each hinge within 8 cm of the pivot (Laplacian smoothing, then renormalize), and run the deformation test again. Report which of the three numbers improve and which get worse, and explain why in terms of linear blend skinning.
3. **Pole hunt.** On `C.make_scavenger_base()` in the UI, use **Select > Select All by Trait > Poles by Count** to find the 7-edge poles. Where are they, what created them, and what would you do about them before sculpting? Report how many poles of each kind the tool finds and compare with the script's count.
4. **Where should the loops go?** Sweep the joint-loop offset from 1.0 to 3.5 cm in 0.5 cm steps and record volume lost, outer kink and p90 stretch at 130 degrees for the elbow and the knee. Which offset is best for each joint, and how does it relate to the limb radius at the joint (5 cm at the elbow, 6 cm at the knee)?
5. **A head at budget.** Follow the walkthrough in 5.9 to build a game head between 1,200 and 2,000 triangles. Report the triangle count, the number of poles and where each one sits, and confirm there are no n-gons and that the neck ring has the same vertex count as the Scavenger's (8).
