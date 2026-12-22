# Chapter 3: Mesh modeling fundamentals


A mesh is a list of vertices, the edges between them and the faces that fill them in. Modeling for games means shaping those three things with a small set of tools, mostly extrude, inset, loop cut and bevel, while keeping the count low and the shape readable from the distance the player will see it. This chapter teaches those tools by hand and then shows the same operations in Python with `bmesh`, by building the Walker's blockout.

## 3.1 Edit Mode

Select a mesh object and press **Tab** to enter **Edit Mode**. You are now editing the mesh data instead of the object. Press **1**, **2** or **3** (the keys above the letters) to switch between vertex, edge and face selection. The transform keys G, R and S now move the selected elements.

Useful selection tools in Edit Mode:

| Tool | Shortcut | What it selects |
| --- | --- | --- |
| Edge loop | Alt+click an edge | A ring of edges around the shape, through quads |
| Edge ring | Ctrl+Alt+click | The parallel edges across a loop |
| Linked | L over an element, or Ctrl+L | Every element connected to the selection |
| Grow and shrink | Ctrl+Numpad + and − | One step outward or inward |
| Shortest path | Ctrl+click | The path between the last selected and the clicked element |
| X-ray | Alt+Z | Lets box selection reach hidden back faces |

## 3.2 The core tools

Most hard-surface game modeling uses seven tools:

1. **Extrude (E)** pulls new geometry out of the selection. Extruding a face makes a box sticking out of the surface; extruding an edge makes a new face; extruding a vertex makes a new edge.
2. **Inset (I)** makes a smaller copy of the selected faces inside them, joined by a border of new faces. Inset then extrude inward is how you make a recessed panel, a window or a vent.
3. **Loop cut (Ctrl+R)** adds an edge loop around the mesh. Scroll to add several. Use loops to add detail only where the shape bends.
4. **Bevel (Ctrl+B)** rounds or chamfers edges. Scroll for more segments. Even a tiny bevel catches light on a hard edge and makes it look solid instead of paper-thin.
5. **Knife (K)** cuts new edges across faces by clicking points.
6. **Merge (M)** collapses selected vertices to one point; **Merge by Distance** cleans up duplicates left by other operations.
7. **Fill (F)** makes a face or edge from the selected vertices or edges, and **Grid Fill** fills a hole with a tidy grid of quads.

**P** separates the selection into a new object, and **Ctrl+J** in Object Mode joins objects into one.

## 3.3 Topology: what a good game mesh looks like

**Topology** is how the faces flow across a surface. Engines draw triangles, and Blender exports every face as triangles in the end, so why care about quads? Because quads make edge loops, loops make loop cuts and loop selection work, and clean loops deform well when a character bends. The working rules for game meshes:

1. **Mostly quads while modeling.** They keep the mesh editable. Triangles are fine where nothing bends and no loop needs to pass.
2. **Avoid n-gons where the shape is curved or deforms.** A face with more than four sides is fine on a flat cap but can triangulate badly on a curve. Chapter 5 checks for them.
3. **Spend polygons on the silhouette.** The outline of an object against the background is what the player sees. Flat surfaces need few faces; curves that show in profile need more.
4. **Let textures carry small detail.** Bolts, scratches and panel lines belong in the normal map and base colour (chapter 8), not in the geometry.
5. **Keep scale real.** A door handle 1.1 m above the floor reads right in a game because the player's camera is set up in metres too.

## 3.4 Blocking out

Start every asset with a **blockout**: simple boxes and cylinders at the right size and position, without detail. A blockout lets you judge proportions, test the asset in the engine, and fix big mistakes while they are cheap. Use reference images: drop an image onto the viewport, or add one with **Shift+A > Image > Reference**.

For the Walker the blockout parts are:

| Part | Shape | Size (m) | Centre (m) |
| --- | --- | --- | --- |
| Torso | Box with recessed window | 0.70 × 0.60 × 0.50 | (0, 0, 1.32) |
| Pelvis | Box | 0.50 × 0.35 × 0.20 | (0, 0, 0.95) |
| Head (sensor) | Cylinder along Y | radius 0.09, length 0.14 | (0, −0.25, 1.62) |
| Thigh | Box | 0.16 × 0.18 × 0.46 | (±0.30, 0, 0.745) |
| Shin | Box tapered at the ankle | 0.14 × 0.16 × 0.42 | (±0.30, 0, 0.33) |
| Foot | Box with bevelled toe | 0.22 × 0.36 × 0.08 | (±0.30, −0.04, 0.04) |
| Gun | Cylinder plus mount | radius 0.06, length 0.55 | (±0.45, −0.10, 1.32) |

To build it by hand:

1. Add a cube with **Shift+A > Mesh > Cube**. In the Adjust Last Operation panel set its size to 1, then type the dimensions into the sidebar's Dimensions fields (N). Apply the scale with **Ctrl+A > Scale**.
2. For the torso window, Tab into Edit Mode, select the front face (the one facing −Y), press **I** and type 0.08, then **G Y 0.04** to push it in.
3. For the ankle taper, select the shin's bottom face, inset it by 0.025 and move it down 0.04.
4. For the toe, select the foot's top front edge and bevel it with **Ctrl+B**, width 0.04, two segments.
5. Model only the left leg and left gun (positive X). Chapter 4's Mirror modifier makes the right side.
6. Add an Empty at the world origin named `Mirror_Origin`. The mirror uses it as its centre.

Name every object as you go: `Torso`, `Pelvis`, `Head`, `Thigh.L`, `Shin.L`, `Foot.L`, `Gun.L`. The `.L` suffix is Blender's convention for the left side. Mirror tools and the rigging chapter use it to find the matching `.R` side automatically.

## 3.5 The same blockout in Python with bmesh

`bmesh` is Blender's mesh-editing library. It exposes the same operations as Edit Mode, such as `inset_region`, `bevel` and `extrude_face_region`, as functions you call on a mesh held in memory. A `bmesh` has rich connectivity (each vertex knows its edges and faces), which the plain `Mesh` data does not, so it is the right tool for scripted modeling. You load a mesh into it, change it, write it back with `to_mesh` and free it.

The script below builds the whole Walker blockout and saves `walker.blend`. It is the first link in the project's chain of scripts.

```python
# file: walker_blockout.py
"""Chapter 3: build the Walker blockout with bmesh, the scripted twin of Edit Mode."""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector

for ob in list(bpy.data.objects):          # start from an empty scene
    bpy.data.objects.remove(ob)

def new_part(name, bm, location):
    """Turn a bmesh into a mesh object whose origin sits at `location`."""
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    ob.location = location
    bpy.context.scene.collection.objects.link(ob)
    return ob

def box(size):
    """A box of the given (x, y, z) size, centred on the origin."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return bm

def cylinder_y(radius, depth, segments=12):
    """A capped cylinder lying along the Y axis (pointing forward/back)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                          radius1=radius, radius2=radius, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=Matrix.Rotation(math.radians(90), 3, "X"))
    return bm

def face_facing(bm, direction):
    """The face whose normal points most along `direction`."""
    d = Vector(direction)
    return max(bm.faces, key=lambda f: f.normal.dot(d))

# --- Torso: a box with an inset, recessed cockpit window on the front (-Y).
bm = box((0.70, 0.60, 0.50))
front = face_facing(bm, (0, -1, 0))
inset = bmesh.ops.inset_region(bm, faces=[front], thickness=0.08, depth=0.0)
bmesh.ops.translate(bm, vec=(0, 0.04, 0), verts=front.verts)   # push window in
torso = new_part("Torso", bm, (0, 0, 1.32))

# --- Pelvis and the sensor "head".
pelvis = new_part("Pelvis", box((0.50, 0.35, 0.20)), (0, 0, 0.95))
head = new_part("Head", cylinder_y(0.09, 0.14), (0, -0.25, 1.62))

# --- Left leg only; the Mirror modifier makes the right one in chapter 4.
thigh = new_part("Thigh.L", box((0.16, 0.18, 0.46)), (0.30, 0, 0.745))
bm = box((0.14, 0.16, 0.42))
bottom = face_facing(bm, (0, 0, -1))
bmesh.ops.inset_region(bm, faces=[bottom], thickness=0.025)    # taper the ankle
bmesh.ops.translate(bm, vec=(0, 0, -0.04), verts=bottom.verts)
shin = new_part("Shin.L", bm, (0.30, 0, 0.33))
bm = box((0.22, 0.36, 0.08))
toe_edges = [e for e in bm.edges
             if all(v.co.y < -0.17 and v.co.z > 0.0 for v in e.verts)]
bmesh.ops.bevel(bm, geom=toe_edges, offset=0.04, segments=2, affect="EDGES")
foot = new_part("Foot.L", bm, (0.30, -0.04, 0.04))

# --- Left arm cannon: barrel plus a mounting block.
bm = cylinder_y(0.06, 0.55)
mount = bmesh.ops.create_cube(bm, size=1.0)["verts"]          # same bmesh
bmesh.ops.scale(bm, vec=(0.14, 0.18, 0.16), verts=mount)
bmesh.ops.translate(bm, vec=(0, 0.12, 0), verts=mount)        # behind barrel
gun = new_part("Gun.L", bm, (0.45, -0.10, 1.32))

bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
bpy.context.active_object.name = "Mirror_Origin"

total_v = total_f = 0
for ob in sorted(bpy.data.objects, key=lambda o: o.name):
    if ob.type == "MESH":
        v, f = len(ob.data.vertices), len(ob.data.polygons)
        total_v += v; total_f += f
        print(f"{ob.name:8s} {v:4d} verts {f:4d} faces  at {tuple(round(c, 3) for c in ob.location)}")
print(f"Total: {total_v} verts, {total_f} faces (left side only)")
bpy.ops.wm.save_as_mainfile(filepath="walker.blend")   # in the current folder
print("Saved walker.blend")
```

Output:

```text
Foot.L     12 verts    8 faces  at (0.3, -0.04, 0.04)
Gun.L      32 verts   20 faces  at (0.45, -0.1, 1.32)
Head       24 verts   14 faces  at (0.0, -0.25, 1.62)
Pelvis      8 verts    6 faces  at (0.0, 0.0, 0.95)
Shin.L     12 verts   10 faces  at (0.3, 0.0, 0.33)
Thigh.L     8 verts    6 faces  at (0.3, 0.0, 0.745)
Torso      12 verts   10 faces  at (0.0, 0.0, 1.32)
Total: 108 verts, 74 faces (left side only)
Saved walker.blend
```

The script follows a pattern you will reuse: small helpers that each make one kind of shape (`box`, `cylinder_y`), a helper that finds a face by the direction it faces, and one function that turns a finished bmesh into a named object. Finding faces by their normal, as `face_facing` does, is more robust than using face indices, which change whenever the topology does.

<figure markdown="span">
  ![The Walker blockout after chapter 4's modifiers, rendered in plain clay. The left-side parts have been mirrored and every hard edge has a small bevel.](images/blender/fig_blockout.png){ loading=lazy }
  <figcaption>The Walker blockout after chapter 4's modifiers, rendered in plain clay. The left-side parts have been mirrored and every hard edge has a small bevel.</figcaption>
</figure>

## 3.6 Common modeling mistakes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Dark patches or a face that looks inside out | Flipped normals | Select all, **Shift+N** to recalculate outside; turn on **Face Orientation** in the Overlays menu to see blue (out) and red (in) |
| Shading streaks across a flat face | A long thin triangle or an n-gon on a curve | Add a supporting edge, or triangulate by hand |
| Tool does nothing or scales oddly | Unapplied object scale | Ctrl+A > Scale |
| Faces flicker in the viewport | Two faces in the same place (z-fighting) | Delete the duplicate; Merge by Distance |
| Holes when the mesh is exported | Non-manifold edges or missing faces | **Select > Select All by Trait > Non Manifold** |

## 3.7 Walkthrough: modeling the torso by hand

This walkthrough builds the torso exactly as the script does, so you can compare results. Every number is typed, not dragged.

1. **Shift+A > Mesh > Cube.** In the Adjust Last Operation panel set **Size** to 1 m.
2. **N** for the sidebar; in **Item > Dimensions** type 0.7, 0.6 and 0.5. Set **Location** to (0, 0, 1.32).
3. **Ctrl+A > Scale** so the dimensions move into the mesh and scale reads 1.
4. **Tab** into Edit Mode, **3** for face select, **Numpad 1** for the front view, and click the face facing you (it faces −Y).
5. **I**, type **0.08**, **Enter**: an inset leaves a frame 8 cm wide.
6. **G Y 0.04 Enter** pushes the window in by 4 cm. (Typing Y after G locks to the global Y axis; positive Y is *away* from the front view, so the face moves inward.)
7. **Tab** back. In the Outliner, double-click and rename the object to `Torso`.

Check the result: Overlays > Statistics should show 12 vertices and 10 faces for the torso, matching the script's output.

## 3.8 Hard-surface modeling: two schools

Hard-surface means machines, weapons, vehicles and buildings: flat panels and crisp edges. There are two ways to make the edges look right.

**Support loops** are extra edge loops placed close to a hard edge, so that a Subdivision Surface modifier keeps that edge tight instead of rounding it into a blob. This is the classic film and high-poly workflow. It gives perfect, smooth results for baking sources, but it multiplies the polygon count and makes the mesh harder to edit.

**Bevel plus weighted normals**, which this book uses for the game mesh, keeps the model low-poly: a narrow bevel of one to three segments on hard edges, then a Weighted Normal modifier to fix the shading. It is what most modern game studios use for mid-poly hard-surface props, because it needs no high-poly bake for the edge highlight at all.

Many teams combine them: a support-loop or bevelled high-poly mesh for baking a normal map, and a low-poly game mesh that receives it (chapter 8). Choose per asset: small background props get bevel plus weighted normals alone; hero assets that the camera sees close up often get both.

## 3.9 Proportional editing, spin and screw

**Proportional editing** (**O**, or the circle icon) makes a transform affect nearby vertices too, fading with distance. Scroll while transforming to change the radius. It is how you bend a cable, dent a panel or shape terrain without moving vertices one at a time. The falloff menu offers smooth, sharp, linear, constant and random curves.

**Spin** (in Edit Mode, the toolbar's Spin tool) sweeps the selected profile around the 3D cursor, like a lathe: draw half the outline of a barrel, a wheel hub or a bottle and spin it 360 degrees. **Screw** (a modifier, and a tool) spins and moves along the axis at the same time, for springs, threads and spiral stairs. Both produce clean quad rings that unwrap easily.

## 3.10 Pro tips for modeling

1. **Work in orthographic views for alignment** (Numpad 5) and switch back to perspective to judge the shape.
2. **Toggle X-ray (Alt+Z) before box selecting** if you want back faces too.
3. **Use Alt+M (Split) and P (Separate)** to break off a part you want to model separately, and Ctrl+J to join it back later.
4. **Merge by Distance after every boolean or mirror apply** (M > By Distance) to weld duplicated vertices.
5. **Check normals often** with Face Orientation. Red faces will render dark or vanish with back-face culling in the engine.
6. **Save iterations** (`walker_003.blend`): the `+` button beside the file name in the Save As dialog increments the number for you.

## Exercises

1. **Recessed vents.** On a 1 m cube, make three horizontal vent slots on one side using only inset, extrude and loop cut. Keep the final mesh under 60 faces. Describe the order of operations you used.
2. **A bmesh barrel.** Write a function `barrel(radius, height, segments, bands)` that builds a cylinder with `bands` raised hoops around it, using `bmesh.ops.create_cone`, `bmesh.ops.inset_region` and translation along face normals. Print the face count for 12 segments and 2 bands.
3. **Find by normal.** Extend `face_facing` into `faces_facing(bm, direction, tolerance)` that returns every face within `tolerance` of the direction. Use it to select the whole top of the Walker's foot after the toe bevel, and explain why the single-face version would miss some of it.
4. **Torso by hand.** Follow the walkthrough in 3.7, then compare your torso with the script's by checking the vertex positions in the sidebar. Where would a dragged, untyped move have left you off by a few millimetres, and why would that matter for snapping later parts to it?
5. **Spin a wheel hub.** In the front view, draw the half-profile of a wheel hub with about eight vertices (a rim, a dish and a centre boss) and spin it 360 degrees with 16 steps around the Y axis. Remove the doubled vertices along the seam. How many faces does the hub have?
