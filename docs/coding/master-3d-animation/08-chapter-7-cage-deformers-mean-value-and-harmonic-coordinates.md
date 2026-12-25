# Chapter 7. Cage deformers: mean value and harmonic coordinates


A **cage** is a coarse closed mesh around a detailed one. Move the cage's few vertices and the detailed mesh inside follows smoothly. Riggers use cages for broad, soft deformations that bones do badly: the squash and stretch of a cartoon body, the bulge of a belly, the fleshy shape of a cheek, a layer between a simple skeleton rig and a dense character so that the dense mesh never needs weights at all. Blender offers the **Mesh Deform** modifier, whose manual links Joshi, Meyer, DeRose, Green and Sanocki's *Harmonic Coordinates for Character Articulation* (Pixar, SIGGRAPH 2007) as its original paper, and the **Surface Deform** modifier for binding to a surface rather than a closed volume.

Everything about a cage deformer comes down to one choice: the **coordinates** that express each interior point as a weighted combination of cage vertices,

$$
x = \sum_k w_k(x)\, c_k , \qquad \sum_k w_k(x) = 1
$$


computed once at bind time. When the cage vertices move to c′ₖ, the point moves to Σ wₖ c′ₖ. Good coordinates need three properties: **linear precision** (Σ wₖcₖ = x exactly, so an unmoved cage leaves the mesh alone), **smoothness**, and, for characters above all, **interior locality**: moving one part of the cage should move only the parts of the mesh that are near it *through the inside of the cage*, not parts that happen to be close in a straight line across empty space.

## Mean value coordinates

Floater's **mean value coordinates** (MVC, *Computer Aided Geometric Design*, 2003) have a closed form. For a point x inside a polygon with vertices cₖ, let αₖ be the angle at x between cₖ and cₖ₊₁ and rₖ = |cₖ − x|:

$$
w_k \propto \frac{\tan(\alpha_{k-1}/2) + \tan(\alpha_k/2)}{r_k}
$$


normalised to sum to one. Ju, Schaefer and Warren extended them to closed triangle meshes in 3D (SIGGRAPH 2005). MVC are cheap, need no solve, and have linear precision. Their weakness, which Ju and colleagues state plainly, is that for points that cannot see the whole cage (outside the cage's "kernel", which happens in any concave shape) the coordinates can be negative. A negative weight means the point moves away from a cage vertex that is pulled toward it, and in a concave cage it means influence leaks straight across gaps.

## Harmonic coordinates

Joshi and colleagues define each coordinate as the solution of Laplace's equation inside the cage, Δwₖ = 0, with wₖ on the cage boundary equal to the "hat" function of vertex k (1 at the vertex, falling linearly to 0 at its neighbours). The maximum principle guarantees that a harmonic function's extreme values are on the boundary, so harmonic coordinates are never negative, and because heat-like diffusion has to travel through the interior, influence does not cross gaps. There is no closed form: you solve Laplace's equation, usually on a voxel grid filling the cage, once per cage vertex, and store the weights. That bind is slow and memory-hungry, which is what Blender's manual warns about.

## Measuring both inside a concave cage

The listing builds a C-shaped cage with two arms 0.3 m apart joined on the left, computes MVC for every interior grid point, and computes harmonic coordinates by solving Laplace's equation on a 2.5 cm grid. It then pulls the outer corner of the top arm up by 0.5 m and measures how far points in the bottom arm move.

```python
"""c07_cages.py: mean value and harmonic coordinates inside a C-shaped cage."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

# A "C": two arms 0.3 apart joined on the left, cage listed counter-clockwise.
cage = np.array([[0, 0], [3, 0], [3, 1], [1, 1], [1, 1.3], [3, 1.3], [3, 2.3], [0, 2.3]], float)
m = len(cage)


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def contains(points, poly):
    """Even-odd ray casting: True for points strictly inside the polygon."""
    x, y = points[:, 0], points[:, 1]; res = np.zeros(len(points), bool)
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        hit = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-300) + x1)
        res ^= hit
    return res


def mvc(x):
    """Floater's mean value coordinates of point x (2D)."""
    d = cage - x; r = np.linalg.norm(d, axis=1)
    ang = np.array([np.arctan2(cross2(d[i], d[(i + 1) % m]), d[i] @ d[(i + 1) % m]) for i in range(m)])
    t = np.tan(ang / 2)
    w = (np.roll(t, 1) + t) / r
    return w / w.sum()


# Harmonic coordinates: solve Laplace's equation on a grid inside the cage, once
# per cage vertex, with that vertex's hat function on the boundary.
h = 0.025
gx, gy = np.meshgrid(np.arange(-0.0375, 3.05, h), np.arange(-0.0375, 2.35, h))  # no node on the cage
pts = np.c_[gx.ravel(), gy.ravel()]
inside = contains(pts, cage)
ny, nx = gx.shape
idx = -np.ones(nx * ny, int); idx[inside] = np.arange(inside.sum())


def boundary_value(p, k):
    """Hat function of cage vertex k at boundary point p (nearest point on the cage)."""
    best, val = 1e9, 0.0
    for i in range(m):
        a, b = cage[i], cage[(i + 1) % m]
        t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        dist = np.linalg.norm(p - (a + t * (b - a)))
        if dist < best:
            best = dist
            val = (1 - t) * (i == k) + t * ((i + 1) % m == k)
    return val


rows, cols, vals = [], [], []
rhs = np.zeros((inside.sum(), m))
for g in np.where(inside)[0]:
    r = idx[g]; rows.append(r); cols.append(r); vals.append(4.0)
    for nb in (g - 1, g + 1, g - nx, g + nx):
        if inside[nb]:
            rows.append(r); cols.append(idx[nb]); vals.append(-1.0)
        else:
            rhs[r] += [boundary_value(pts[nb], k) for k in range(m)]
A = sp.csc_matrix((vals, (rows, cols)), shape=(inside.sum(),) * 2)
H = spla.splu(A).solve(rhs)                                  # one column per cage vertex
P_in = pts[inside]
Mv = np.stack([mvc(p) for p in P_in])

for name, Wc in (("mean value", Mv), ("harmonic", H)):
    recon = Wc @ cage
    print(f"{name:10s}: min weight {Wc.min():+.3f}, sum-to-one error {abs(Wc.sum(1) - 1).max():.1e}, "
          f"reproduces points to {np.abs(recon - P_in).max():.3f}")

# Pull the top arm's outer corner (vertex 5) up by 0.5 and watch the bottom arm.
lower = P_in[:, 1] < 0.95
far = lower & (P_in[:, 0] > 2.0)
for name, Wc in (("mean value", Mv), ("harmonic", H)):
    move = 0.5 * np.abs(Wc[:, 5])
    print(f"{name:10s}: bottom arm moves up to {1000 * move[lower].max():5.1f} mm "
          f"(right half of bottom arm: up to {1000 * move[far].max():5.1f} mm)")
```
```text
mean value: min weight -0.267, sum-to-one error 4.4e-16, reproduces points to 0.000
harmonic  : min weight +0.000, sum-to-one error 1.6e-14, reproduces points to 0.012
mean value: bottom arm moves up to  83.9 mm (right half of bottom arm: up to  83.9 mm)
harmonic  : bottom arm moves up to   2.4 mm (right half of bottom arm: up to   0.0 mm)
```

Both sets of coordinates sum to one. MVC reproduce points exactly; harmonic coordinates reproduce them to 1.2 cm, the error of the 2.5 cm grid, which is why production implementations use fine grids or adaptive ones. The decisive numbers are the next ones. MVC go as low as −0.267, and pulling the top arm moves the bottom arm by up to 8.4 cm, all of it in the bottom arm's far right half, which is close to the moved corner across the gap but far from it through the cage. Harmonic coordinates are never negative and move the bottom arm by at most 2.4 mm, and its far right half not at all. On a character, the C is an arm resting against a body, two legs, or the lips of a mouth. With MVC, pulling the upper lip moves the lower lip; with harmonic coordinates it does not. That is the result the Pixar paper was written to achieve.

## The same cage in Blender

The listing extrudes the same C into a 3D cage, puts a dense sheet in the middle of each arm, binds it with Mesh Deform and repeats the test.

```python
"""c07_blender_meshdeform.py: the same C-shaped cage, extruded, driving a mesh
through Blender's Mesh Deform modifier (harmonic coordinates)."""
import numpy as np
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
C2 = [(0, 0), (3, 0), (3, 1), (1, 1), (1, 1.3), (3, 1.3), (3, 2.3), (0, 2.3)]
m = len(C2)
verts = [(x, y, -0.5) for x, y in C2] + [(x, y, 0.5) for x, y in C2]
faces = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))]
faces += [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
cm = bpy.data.meshes.new("Cage"); cm.from_pydata(verts, [], faces)
cage = bpy.data.objects.new("Cage", cm); bpy.context.collection.objects.link(cage)

# The deformed mesh: a dense sheet in the middle of each arm (z = 0).
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=10, size=1)
low = bpy.context.active_object; low.scale = (1.9, 0.8, 1); low.location = (1.95, 0.5, 0)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=10, size=1)
up = bpy.context.active_object; up.scale = (1.9, 0.8, 1); up.location = (1.95, 1.8, 0)
for o in (low, up):
    o.select_set(True)
bpy.context.view_layer.objects.active = low
bpy.ops.object.transform_apply(location=True, scale=True)
bpy.ops.object.join()
body = bpy.context.active_object
md = body.modifiers.new("MeshDeform", 'MESH_DEFORM')
md.object = cage; md.precision = 6
with bpy.context.temp_override(object=body, active_object=body):
    bpy.ops.object.meshdeform_bind(modifier="MeshDeform")
print(f"bound: {md.is_bound}")

rest = np.array([v.co for v in body.data.vertices])
for i in (5, m + 5):                      # both copies of the top arm's outer corner
    cm.vertices[i].co.y += 0.5
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = body.evaluated_get(dg); em = ev.to_mesh()
X = np.array([v.co for v in em.vertices]); ev.to_mesh_clear()
move = np.linalg.norm(X - rest, axis=1)
lower = rest[:, 1] < 0.95
print(f"top arm moves up to {1000 * move[~lower].max():.1f} mm; "
      f"bottom arm up to {1000 * move[lower].max():.1f} mm "
      f"(right half of bottom arm: {1000 * move[lower & (rest[:, 0] > 2.0)].max():.1f} mm)")
```
```text
bound: True
top arm moves up to 425.7 mm; bottom arm up to 20.9 mm (right half of bottom arm: 20.9 mm)
```

Blender's bind succeeds headless (through a context override, because `meshdeform_bind` is an operator that expects an active object). The top arm moves by up to 43 cm, and the bottom arm by up to 21 mm: far less than MVC's leak, but more than the 2D solve. Raising Precision from 4 to 7 did not change the leak in the runs for this chapter (22.3, 21.0 and 20.9 mm at 4, 5 and 6, with 7 taking minutes), so it is not a grid-resolution effect, and the cause could not be traced from the outside within this chapter. Treat it as a measured property of the tool: harmonic binding in Blender keeps influence mostly where it belongs, and you should still test the regions that matter (lips, fingers, inner thighs) after binding.

## Using cages in a rig

- **Cage between skeleton and mesh.** Skin the cage, not the mesh, to the skeleton; the mesh follows the cage. Weights live on a few hundred cage vertices instead of fifty thousand mesh vertices, and the dense mesh can be remodelled and rebound without repainting.
- **Inner cages for detail.** Blender's manual notes that extra faces inside the main cage, loose or as smaller cages, add local control, for example small cages around the eyes.
- **Normals out.** The manual also says the cage's normals must point outward, because they decide inside from outside. A flipped cage binds wrongly without an error.
- **Bind at rest, animate the cage.** Binding is slow; never rebind per shot.

## In production

- Use MVC for quick, convex, low-stakes deformations and anywhere you need a closed form (in a shader, for example).
- Use harmonic coordinates for character cages with concavities.
- Bounded biharmonic weights (Chapter 3) can also bind to cages, and are smoother than harmonic coordinates at cage vertices.

## Exercises

1. **Linear precision.** Show that if the coordinates satisfy Σwₖcₖ = x and Σwₖ = 1 for every x, then translating every cage vertex by the same vector translates every interior point by that vector, and rotating the whole cage rotates every point rigidly.
2. **Convex cages.** Why are MVC non-negative everywhere inside a convex polygon? Use the formula.
3. **Grid cost.** A harmonic bind uses a 128³ voxel grid and a cage of 400 vertices. How many unknowns does each Laplace solve have, at most, and how many solves are there? Why does the bind take minutes while deforming afterwards takes microseconds per vertex?
4. **Inner cage.** Describe how you would add an inner cage around a character's mouth so that the lips can be shaped independently of the surrounding cheek cage, and what the coordinates of a lip vertex then depend on.
