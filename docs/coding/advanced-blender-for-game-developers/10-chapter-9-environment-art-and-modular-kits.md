# Chapter 9: Environment art and modular kits


A level is mostly walls, floors, stairs and the joins between them. Modeling each building as one unique mesh is slow to make, expensive to texture and impossible to change late: moving a door means rebuilding the building. Studios build environments from **modular kits** instead: a few dozen pieces that share a grid, a pivot convention, a naming scheme and one trim-sheet material. Designers assemble levels from them like construction toys, the engine draws hundreds of copies of the same few meshes, and a fix to one piece fixes it everywhere.

This chapter builds the Scrapyard Outpost kit. It starts with the decisions that are expensive to change later (the grid, the heights, the pivots and the names), builds seven pieces by script with trim-sheet UVs and collision, assembles a hut from them with collection instances, breaks up the repetition with vertex-color blends and decals, exports the kit to Godot, Unity and Unreal, and finishes with a validation script that keeps the kit honest. Book one built a single trim-sheet crate (chapter 18) and a bmesh armor kit (chapter 14); this chapter turns those techniques into a system.

## 9.1 Planning the grid

Everything in a kit hangs off two numbers: the **module**, the size of the largest repeating unit, and the **snap**, the smallest step a piece may be moved by. The outpost uses a 2 m module and a 0.5 m snap.

| Decision | Value | Why |
| --- | --- | --- |
| Module (wall length, floor tile) | 2.0 m | Divides into 0.5 m steps; matches Godot's default GridMap cell size of (2, 2, 2); at 256 px/m one module is exactly 512 px of trim sheet |
| Snap | 0.5 m | Fine enough for stairs, ramps and props; coarse enough that pieces cannot drift by centimeters |
| Storey height (wall height) | 3.0 m | Six snaps; a 0.2 m floor slab above leaves 2.8 m of clear ceiling |
| Wall thickness | 0.2 m | Thick enough to read as solid at a corner and to hold a door frame; thin enough not to eat floor space |
| Door opening | 1.5 x 2.5 m | The 1.75 m Scavenger plus a third-person camera, or the 1.7 m Walker mech |
| Window opening | 1.0 x 1.0 m, sill at 1.0 m | Sill below a standing character's eyes, above its waist: cover you can see over |
| Stair step | 0.1875 m rise, 0.25 m going | 16 steps climb one 3 m storey in exactly 4 m, two modules |
| Ramp | 1.0 m over 4.0 m (14.0 degrees) | Walkable by any controller; a plinth or loading dock is one snap step of 1 m |

Three habits make the table hold up in production.

**Derive heights from characters and cameras, not from architecture.** Real doors are about 2 m tall. Game doors are taller and wider because a third-person camera sits behind and above the character and must fit through the frame with it. The outpost's 2.5 m door leaves 0.75 m above the Scavenger's head, and the 1.5 m width leaves 0.4 m either side of a 0.7 m character capsule. Exercise 2 checks these clearances with a script.

**Make vertical dimensions multiples of the snap too.** Storey 3.0, door 2.5, sill 1.0, window top 2.0, ramp rise 1.0: every height is on the 0.5 m grid, so floors, openings and ramps line up across pieces. The one exception is the stair riser, which is a sixteenth of a storey; the stair as a whole still starts and ends on the grid.

**Keep gameplay metrics in one place.** Movement speed, jump height, step height and capsule size decide the kit's numbers. Write them in a design note next to the kit, and put the derived values (door width, step height) in the kit's build script as named constants, as `ch09_kit.py` does. When the character designer makes the Walker 20 cm wider, the script tells you which pieces must change.

## 9.2 Pivots and where a wall stands

A piece's **pivot** (its object origin) is the point the engine places on the grid. Get it wrong and every placement is off by half a wall. Unreal's FBX Static Mesh Pipeline documentation recommends creating meshes "at the origin, with the origin generally being located at one corner of the mesh to allow for proper alignment when snapping to the grid". The outpost follows that, with one decision first: where the wall's thickness goes.

| Convention | Wall position | Corners | Floors and rooms |
| --- | --- | --- | --- |
| Wall straddles the grid line (outpost) | 0.1 m either side of the line | A 0.25 m post at each intersection fills the notch | Room interiors are 0.2 m smaller than the grid; floors run under walls |
| Wall inside the cell | Outer face on the grid line | Walls meet cleanly at outside corners, overlap at inside corners | Interiors exactly on the grid; exterior walls need a mirrored variant |
| Wall outside the cell | Inner face on the grid line | The opposite problem | Clean interiors, awkward exteriors |

Straddling is the most common choice for kits that are seen from both sides, because one wall piece works on either side of a room and in both directions. Its cost is a notch at every corner, where two walls end 0.1 m short of each other's outer faces. The kit's `SM_Corner` post, 0.25 m square and centered on the grid intersection, closes it and hides the end faces of the walls.

The outpost's pivot rules, which the validator in 9.11 checks:

| Piece | Pivot | Local bounds (m) |
| --- | --- | --- |
| Walls | Start of the wall, on the grid line, at floor level | X 0 to 2, Y -0.1 to 0.1, Z 0 to 3 |
| Floor tile | Corner, at the top surface | X 0 to 2, Y 0 to 2, Z -0.2 to 0 |
| Corner post | Center of the grid intersection, at floor level | X and Y -0.125 to 0.125, Z 0 to 3 |
| Stairs and ramp | Bottom of the first step or the foot of the slope, at a corner | X 0 to 2, Y 0 to 4, Z 0 to 3 or 0 to 1 |

The floor's pivot sits on its top surface, not its bottom, so a floor placed at Z 0 is walked on at Z 0 and walls placed at Z 0 stand on it. A floor placed by its bottom would put every wall 0.2 m into the ground.

Other conventions are valid. Chapter 18's first exercise writes a rule for **bottom-center** pivots, which suit kits placed by tools that rotate pieces about their middle. Godot's GridMap is one: its `cell_center_x`, `cell_center_y` and `cell_center_z` properties all default to `true` ("grid items are centered on the X axis"), so a corner-pivot piece painted into a GridMap needs those turned off or an offset. Pick one convention per kit, write it down, and make the validator enforce it.

## 9.3 Naming conventions

Names are how scripts, validators and engine importers find things, so they are part of the kit's interface. The outpost extends the project-wide table from chapter 19 with kit-specific parts:

| Item | Pattern | Example |
| --- | --- | --- |
| Kit piece (render mesh) | `SM_` + family + variant + footprint | `SM_WallDoor_2m`, `SM_Stairs_2x4` |
| Piece collection (prefab of one piece) | `KIT_` + name without `SM_` | `KIT_WallDoor_2m` |
| Kit set | `KIT_` + kit name | `KIT_Outpost` |
| Unreal collision hull | `UCX_` + full render mesh name + `_##` | `UCX_SM_WallDoor_2m_02` |
| Godot collision hull (at export) | name + `_##` + suffix | `WallDoor_2m_02-convcolonly` |
| Prefab built from pieces | `PF_` + name + footprint | `PF_Hut_6x4` |
| Decal | `DEC_` + purpose | `DEC_EdgeGrime` |
| Material, texture | `M_`, `T_` + set + map | `M_OutpostTrim`, `T_OutpostTrim_N.png` |
| Level collection | `LVL_` + name | `LVL_Outpost` |

Two details matter. The footprint in the name (`_2m`, `_2x4`) lets a designer pick the right piece from a list without opening it. And the Unreal hull name must contain the render mesh's full name, `SM_` included: Unreal's documentation says `RenderMeshName` "must be identical to the name of the render mesh". Chapter 18 learned this the hard way and its validator checks it; this chapter's export keeps `UCX_SM_<Name>_##` in the Blender file and renames hulls only for the Godot export.

## 9.4 Running project: the outpost trim sheet

Every piece uses one 1,024 px trim sheet at 256 px/m. Book one's crate used four strips; a kit needs a plan for which faces go where, so the strips follow the wall's anatomy:

```python
# file: ch09_trim.py
"""Chapter 9: paint the outpost trim sheet (1024 px, 256 px/m) with NumPy.

Six horizontal strips, each tiling along U. Every pattern repeats every
512 px (2 m), so two kit pieces placed 2 m apart continue the texture without
a seam. Writes base color, a tangent-space normal map (OpenGL, Y+) derived
from a height field, and a JSON description of the strips that the kit
script uses for its UVs.
"""
import json
import os
import numpy as np
import bpy
import adv_common as C

C.reset()
SHEET, DENSITY, PERIOD = 1024, 256, 512          # px, px per metre, px
STRIPS = {                                       # name: (v0, v1) in px from the bottom
    "panel": (0, 512),    # 2.0 m: painted wall panels
    "kick": (512, 640),   # 0.5 m: scuffed kick plate at the foot of walls
    "cap": (640, 768),    # 0.5 m: corrugated band at the top of walls
    "floor": (768, 896),  # 0.5 m: diamond plate, one row of floor
    "edge": (896, 960),   # 0.25 m: bevelled steel for reveals, tops, treads
    "hazard": (960, 1024),  # 0.25 m: stripes for risers and ramp edges
}
rng = np.random.default_rng(9)
v, u = np.mgrid[0:SHEET, 0:SHEET].astype(np.float32)   # row 0 is the bottom (V = 0)
uu = u % PERIOD                                         # every pattern repeats per 2 m


def tiled_noise(size, smooth):
    """Periodic noise: low-pass filtered white noise, PERIOD wide, tiled twice."""
    f = np.fft.fftfreq(PERIOD)
    k = np.exp(-(f[:, None] ** 2 + f[None, :] ** 2) * smooth)
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((PERIOD, PERIOD))) * k))
    n = (n - n.mean()) / n.std()
    return np.tile(n, (SHEET // PERIOD, SHEET // PERIOD))[:size, :size]


grain, blotch = tiled_noise(SHEET, 2e4), tiled_noise(SHEET, 2e5)
rgb = np.zeros((SHEET, SHEET, 3), np.float32)
height = np.zeros((SHEET, SHEET), np.float32)
rough = np.full((SHEET, SHEET), 0.6, np.float32)


def strip(name):
    lo, hi = STRIPS[name]
    return (v >= lo) & (v < hi), v - lo                 # mask, px from strip bottom


m, sv = strip("panel")                                  # seams every 1 m, rivets every 12.5 cm
seam = (np.minimum(uu % 256, 256 - uu % 256) < 3) | (np.minimum(sv % 256, 256 - sv % 256) < 3)
rivet = ((uu % 32 - 16) ** 2 + (np.minimum(sv % 256, 256 - sv % 256) - 9) ** 2) < 9
rgb[m] = (0.27, 0.31, 0.26)
height[m] = 0.5 - 0.4 * seam[m] + 0.3 * rivet[m]
m, sv = strip("kick")
rgb[m] = (0.16, 0.16, 0.15)
height[m] = 0.45 + 0.25 * (sv[m] > 118)                 # a raised lip along the top
rough[m] = 0.45
m, sv = strip("cap")
rib = 0.5 + 0.5 * np.cos(sv * 2 * np.pi / 16)           # corrugation every 6.25 cm
rgb[m] = (0.36, 0.22, 0.13)
height[m] = 0.3 + 0.4 * rib[m]
m, sv = strip("floor")
d = (np.abs((uu % 32) - 16) + np.abs((sv % 32) - 16)) < 6   # diamond studs, 12.5 cm pitch
rgb[m] = (0.33, 0.33, 0.34)
height[m] = 0.4 + 0.3 * d[m]
rough[m] = 0.4
m, sv = strip("edge")
bevel = np.clip(np.minimum(sv, 63 - sv) / 6.0, 0, 1)    # rounded long edges
bolt = ((uu % 64 - 32) ** 2 + (sv - 32) ** 2) < 25
rgb[m] = (0.42, 0.42, 0.43)
height[m] = 0.3 + 0.3 * bevel[m] + 0.2 * bolt[m]
rough[m] = 0.35
m, sv = strip("hazard")
stripe = ((uu + sv) % 64) < 32                          # 45 degree stripes, 25 cm period
rgb[m & stripe] = (0.80, 0.58, 0.06)
rgb[m & ~stripe] = (0.04, 0.04, 0.04)
height[m] = 0.5

rgb *= (1.0 + 0.06 * grain + 0.10 * blotch)[..., None]   # paint variation, still periodic
rgb[seam & strip("panel")[0]] *= 0.35
rough = np.clip(rough + 0.08 * blotch, 0.05, 1.0)
height += 0.01 * grain

# Normal map from height: OpenGL convention (Y+), the one Blender and glTF use.
gy, gx = np.gradient(np.pad(height, 1, mode="wrap"))
gx, gy = gx[1:-1, 1:-1], gy[1:-1, 1:-1]
n = np.dstack([-gx * 6.0, -gy * 6.0, np.ones_like(gx)])
n /= np.linalg.norm(n, axis=2, keepdims=True)

os.makedirs(C.work("textures"), exist_ok=True)
for name, arr, cs in [("T_OutpostTrim_D", np.clip(rgb, 0, 1), "sRGB"),
                      ("T_OutpostTrim_N", n * 0.5 + 0.5, "Non-Color"),
                      ("T_OutpostTrim_R", np.dstack([rough] * 3), "Non-Color")]:
    img = bpy.data.images.new(name, SHEET, SHEET)
    img.colorspace_settings.name = cs
    img.pixels.foreach_set(np.dstack([arr, np.ones((SHEET, SHEET))]).astype(np.float32).ravel())
    img.filepath_raw = C.work(f"textures/{name}.png"); img.file_format = "PNG"; img.save()
    print(f"{name}.png  {SHEET}x{SHEET}  {cs:9s}  {os.path.getsize(img.filepath_raw) // 1024} KB")

json.dump({"sheet": SHEET, "density": DENSITY, "period_px": PERIOD, "strips": STRIPS},
          open(C.work("textures/T_OutpostTrim.json"), "w"), indent=1)
print(f"density {DENSITY} px/m, pattern period {PERIOD / DENSITY:.1f} m (must divide the 2 m module)")
for name, (lo, hi) in STRIPS.items():
    print(f"  {name:6s} V {lo / SHEET:.4f}-{hi / SHEET:.4f}  covers {(hi - lo) / DENSITY:.2f} m")
seam_err = np.abs(rgb[:, :PERIOD] - rgb[:, PERIOD:]).max()
print(f"left half vs right half max difference: {seam_err:.4f} (0 means seamless every 2 m)")
```

```text
T_OutpostTrim_D.png  1024x1024  sRGB       276 KB
T_OutpostTrim_N.png  1024x1024  Non-Color  62 KB
T_OutpostTrim_R.png  1024x1024  Non-Color  207 KB
density 256 px/m, pattern period 2.0 m (must divide the 2 m module)
  panel  V 0.0000-0.5000  covers 2.00 m
  kick   V 0.5000-0.6250  covers 0.50 m
  cap    V 0.6250-0.7500  covers 0.50 m
  floor  V 0.7500-0.8750  covers 0.50 m
  edge   V 0.8750-0.9375  covers 0.25 m
  hazard V 0.9375-1.0000  covers 0.25 m
left half vs right half max difference: 0.0000 (0 means seamless every 2 m)
```

| Strip | Height | Used for |
| --- | --- | --- |
| panel | 2.0 m (512 px) | The middle of every wall, post and stair side, 0.5 to 2.5 m up |
| kick | 0.5 m | The bottom 0.5 m of walls, where boots and forklifts scuff |
| cap | 0.5 m | The top 0.5 m, a corrugated band that hides where the next storey starts |
| floor | 0.5 m | Floor tops and undersides, ramps: each 0.5 m row maps onto the whole strip |
| edge | 0.25 m | Thin faces: wall tops and ends, door and window reveals, floor edges, stair treads |
| hazard | 0.25 m | Stair risers, so steps read at a glance |

**The period rule.** A trim strip tiles along U, so a wall of any length can use it. But two pieces placed side by side only continue the texture if the pattern repeats at the module or a fraction of it. The script generates its noise 512 px wide and tiles it, so every pattern repeats every 2 m, and checks it: the left and right halves of the sheet differ by 0.0000. Panel seams every 1 m and rivets every 12.5 cm divide the module too. Exercise 1 shows what happens with a piece that does not: a 1 m filler.

**Bands match geometry.** Because the kick and cap strips are 0.5 m tall and the snap is 0.5 m, the band boundaries fall on edges that the walls have anyway (or that the build script adds). A strip boundary in the middle of a face would need its own edge loop; the script cuts faces at Z 0.5 and 2.5 for exactly this.

## 9.5 Running project: the kit by script

`ch09_kit.py` builds seven pieces with bmesh, maps every face onto the trim sheet, adds collision hulls and puts each piece in its own collection.

```python
# file: ch09_kit.py
"""Chapter 9: the modular outpost kit, built by script on a 2 m / 0.5 m grid.

Seven pieces (wall, door wall, window wall, floor, corner post, stairs, ramp),
each with its pivot on a grid corner, trim-sheet UVs at 256 px/m, simple
collision hulls named for Unreal (UCX_SM_<Name>_##), and its own collection
whose Instance Offset is the pivot. Saves work/ch09_kit.blend and renders
the pieces laid out side by side.
"""
import json
import math
import bpy
import bmesh
from mathutils import Vector
import adv_common as C

MODULE, SNAP, WALL_H, WALL_T, POST = 2.0, 0.5, 3.0, 0.2, 0.25
DOOR = (0.25, 1.75, 0.0, 2.5)       # x0, x1, z0, z1: 1.5 m wide, 2.5 m tall
WINDOW = (0.5, 1.5, 1.0, 2.0)       # 1 m square, sill at 1 m
RISE, RUN, STEPS = 0.1875, 0.25, 16  # 16 steps climb one 3 m storey over 4 m
TRIM = json.load(open(C.work("textures/T_OutpostTrim.json")))
SHEET, DENS = TRIM["sheet"], TRIM["density"]
BANDS = [(0.0, 0.5, "kick"), (0.5, 2.5, "panel"), (2.5, 3.0, "cap")]
EPS = 1e-4
C.reset()


def uv(u_m, v_m, strip):
    """Metres along U, metres up from the strip's bottom edge -> UV."""
    return (u_m * DENS / SHEET, (TRIM["strips"][strip][0] + v_m * DENS) / SHEET)


def map_face(f, layer, reveal_x=False, thin_strip=None):
    """Pick a strip for one face from its orientation and size, then project."""
    n, co = f.normal, [l.vert.co for l in f.loops]
    xs, ys, zs = ([c[i] for c in co] for i in range(3))
    cz = sum(zs) / len(zs)
    if abs(n.z) < 0.5:                                    # vertical faces
        h = [c.x * (1 if n.y < 0 else -1) for c in co] if abs(n.y) >= abs(n.x) else \
            [c.y * (1 if n.x > 0 else -1) for c in co]
        if reveal_x and abs(n.x) > 0.9:                   # wall ends and jambs: U runs up
            out = [uv(c.z, c.y - min(ys), "edge") for c in co]
        elif thin_strip and max(zs) - min(zs) <= 0.25 + EPS:
            base = math.floor(cz / RISE + EPS) * RISE if thin_strip == "hazard" else min(zs)
            out = [uv(hh, c.z - base, thin_strip) for hh, c in zip(h, co)]
        else:
            lo, _, name = next(b for b in BANDS if b[0] - EPS <= cz <= b[1] + EPS)
            out = [uv(hh, c.z - lo, name) for hh, c in zip(h, co)]
    elif min(max(xs) - min(xs), max(ys) - min(ys)) <= 0.25 + EPS:   # tops, sills, treads
        along_x = max(xs) - min(xs) >= max(ys) - min(ys)
        out = [uv(c.x, c.y - min(ys), "edge") if along_x else uv(c.y, c.x - min(xs), "edge")
               for c in co]
    else:                                                 # floors: one 0.5 m row per strip
        row = math.floor(sum(ys) / len(ys) / SNAP) * SNAP
        out = [uv(c.x, c.y - row, "floor") for c in co]
    for l, t in zip(f.loops, out):
        l[layer].uv = t


def finish(name, bm, cuts=(), rows=False, **kw):
    """Cut faces on band and row lines, map UVs, make the object."""
    for z in cuts:
        g = [e for e in bm.verts[:] + bm.edges[:] + bm.faces[:]]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    if rows:
        for y in [k * SNAP for k in range(1, 8)]:
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, y, 0), plane_no=(0, 1, 0))
    # A cut that runs exactly along an existing edge leaves zero-area slivers.
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        map_face(f, layer, **kw)
    return C.mesh_object(name, bm)


def box_bm(x0, x1, y0, y1, z0, z1, bottom=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    if not bottom:                                      # sits on the floor: never seen
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context='FACES')
    return bm


def wall_bm(openings=()):
    """A 2 m wall on the grid line (thickness straddles y = 0) built from cells."""
    xs = sorted({0.0, MODULE, *[o[i] for o in openings for i in (0, 1)]})
    zs = sorted({0.0, 0.5, 2.5, WALL_H, *[o[i] for o in openings for i in (2, 3)]})
    solid = lambda i, k: 0 <= i < len(xs) - 1 and 0 <= k < len(zs) - 1 and not any(
        o[0] < (xs[i] + xs[i + 1]) / 2 < o[1] and o[2] < (zs[k] + zs[k + 1]) / 2 < o[3]
        for o in openings)
    bm, cache, t = bmesh.new(), {}, WALL_T / 2

    def vert(x, y, z):
        key = (round(x, 4), round(y, 4), round(z, 4))
        if key not in cache:
            cache[key] = bm.verts.new(key)
        return cache[key]

    def quad(pts, normal):
        f = bm.faces.new([vert(*p) for p in pts])
        f.normal_update()
        if f.normal.dot(Vector(normal)) < 0:
            f.normal_flip()
    for i in range(len(xs) - 1):
        for k in range(len(zs) - 1):
            if not solid(i, k):
                continue
            x0, x1, z0, z1 = xs[i], xs[i + 1], zs[k], zs[k + 1]
            quad([(x0, -t, z0), (x1, -t, z0), (x1, -t, z1), (x0, -t, z1)], (0, -1, 0))
            quad([(x0, t, z0), (x1, t, z0), (x1, t, z1), (x0, t, z1)], (0, 1, 0))
            for di, x, nx in ((-1, x0, -1), (1, x1, 1)):      # ends and jambs
                if not solid(i + di, k):
                    quad([(x, -t, z0), (x, t, z0), (x, t, z1), (x, -t, z1)], (nx, 0, 0))
            for dk, z, nz in ((-1, z0, -1), (1, z1, 1)):      # sills, lintels, top
                if not solid(i, k + dk) and not (dk == -1 and k == 0):
                    quad([(x0, -t, z), (x1, -t, z), (x1, t, z), (x0, t, z)], (0, 0, nz))
    return bm


def profile_bm(pts, width):
    """Extrude a YZ profile along +X (stairs, ramp)."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((0, y, z)) for y, z in pts])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(width, 0, 0),
                        verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9], context='FACES')
    return bm


stair_pts = [(0, 0)] + [p for i in range(STEPS) for p in ((i * RUN, (i + 1) * RISE),
                                                         ((i + 1) * RUN, (i + 1) * RISE))]
stair_pts += [(STEPS * RUN, 0)]
PIECES = {   # name: (builder, pivot rule, hull boxes or profile)
    "SM_Wall_2m": (lambda: finish("SM_Wall_2m", wall_bm(), reveal_x=True), "corner",
                   [(0, 2, -.1, .1, 0, 3)]),
    "SM_WallDoor_2m": (lambda: finish("SM_WallDoor_2m", wall_bm([DOOR]), reveal_x=True), "corner",
                       [(0, .25, -.1, .1, 0, 3), (1.75, 2, -.1, .1, 0, 3), (.25, 1.75, -.1, .1, 2.5, 3)]),
    "SM_WallWindow_2m": (lambda: finish("SM_WallWindow_2m", wall_bm([WINDOW]), reveal_x=True),
                         "corner", [(0, .5, -.1, .1, 0, 3), (1.5, 2, -.1, .1, 0, 3),
                                    (.5, 1.5, -.1, .1, 0, 1), (.5, 1.5, -.1, .1, 2, 3)]),
    "SM_Floor_2m": (lambda: finish("SM_Floor_2m", box_bm(0, 2, 0, 2, -WALL_T, 0), rows=True,
                                   thin_strip="edge"), "top", [(0, 2, 0, 2, -.2, 0)]),
    "SM_Corner": (lambda: finish("SM_Corner", box_bm(-POST / 2, POST / 2, -POST / 2, POST / 2, 0,
                                                     WALL_H, bottom=False), cuts=(0.5, 2.5)),
                  "center", [(-.125, .125, -.125, .125, 0, 3)]),
    "SM_Stairs_2x4": (lambda: finish("SM_Stairs_2x4", profile_bm(stair_pts, MODULE),
                                     cuts=(0.5, 2.5), thin_strip="hazard"), "corner",
                      [(0, 0), (4, 3), (4, 0)]),
    "SM_Ramp_2x4": (lambda: finish("SM_Ramp_2x4", profile_bm([(0, 0), (4, 1), (4, 0)], MODULE),
                                   cuts=(0.5,), rows=True), "corner", [(0, 0), (4, 1), (4, 0)]),
}
LAYOUT = {"SM_Wall_2m": (0, 0), "SM_WallDoor_2m": (3, 0), "SM_WallWindow_2m": (6, 0),
          "SM_Corner": (9.5, 0), "SM_Floor_2m": (0.5, -4), "SM_Stairs_2x4": (7.5, -7),
          "SM_Ramp_2x4": (4, -7)}

mat = bpy.data.materials.new("M_OutpostTrim")
mat.use_nodes = True
nt, bsdf = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
for suffix, sock in (("D", "Base Color"), ("R", "Roughness"), ("N", None)):
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(C.work(f"textures/T_OutpostTrim_{suffix}.png"))
    if sock == "Base Color":
        nt.links.new(tex.outputs["Color"], bsdf.inputs[sock])
        continue
    tex.image.colorspace_settings.name = "Non-Color"
    if sock:
        nt.links.new(tex.outputs["Color"], bsdf.inputs[sock])
    else:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
mat["trim_spec"] = json.dumps(TRIM)                     # the kit carries its own UV spec

kit = bpy.data.collections.new("KIT_Outpost")
bpy.context.scene.collection.children.link(kit)
print(f"{'piece':18s} {'tris':>5s} {'size (m)':>17s}  pivot   hulls")
for name, (build, pivot, hull) in PIECES.items():
    coll = bpy.data.collections.new("KIT_" + name[3:])
    kit.children.link(coll)
    ob = build()
    bpy.context.scene.collection.objects.unlink(ob)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    ob["kit_pivot"], ob["kit_grid"] = pivot, SNAP
    for p in ob.data.polygons:
        p.use_smooth = False
    hulls = [box_bm(*b) for b in hull] if len(hull[0]) == 6 else [profile_bm(hull, MODULE)]
    for i, hb in enumerate(hulls):
        if len(hull[0]) != 6:                           # profile hulls need their bottom back
            bmesh.ops.contextual_create(hb, geom=[e for e in hb.edges if e.is_boundary])
        h = C.mesh_object(f"UCX_{name}_{i:02d}", hb, coll)   # paired by name, not parented
        h.display_type, h.hide_render = 'WIRE', True
    loc = Vector((*LAYOUT[name], 0))
    for o in coll.objects:
        o.location = loc
    coll.instance_offset = loc                          # the prefab's pivot is the piece's pivot
    dims = [max(v.co[i] for v in ob.data.vertices) - min(v.co[i] for v in ob.data.vertices)
            for i in range(3)]
    print(f"{name:18s} {C.tri_count(ob):5d} {' x '.join(f'{d:.2f}' for d in dims):>17s}  "
          f"{pivot:7s} {len(hulls)}")

# Stairs are walked as a slope: their hull's angle is what the character controller sees.
print(f"stair pitch {math.degrees(math.atan2(RISE, RUN)):.1f} deg, "
      f"ramp {math.degrees(math.atan2(1.0, 4.0)):.1f} deg")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch09_kit.blend"))

C.studio(target=(5.0, -3.0, 0.8), distance=17, height=10, lens=35, angle_deg=12)
bpy.data.objects["Floor"].location.z = -0.21
sun = C.link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')))
sun.data.energy, sun.rotation_euler = 2.5, (math.radians(50), 0, math.radians(-30))
C.render(C.image("fig_ch09_kit.png"), samples=32)
```

```text
piece               tris          size (m)  pivot   hulls
SM_Wall_2m            26 2.00 x 0.20 x 3.00  corner  1
SM_WallDoor_2m        56 2.00 x 0.20 x 3.00  corner  3
SM_WallWindow_2m      90 2.00 x 0.20 x 3.00  corner  4
SM_Floor_2m           36 2.00 x 2.00 x 0.20  top     1
SM_Corner             26 0.25 x 0.25 x 3.00  center  1
SM_Stairs_2x4        146 2.00 x 4.00 x 3.00  corner  1
SM_Ramp_2x4           64 2.00 x 4.00 x 1.00  corner  1
stair pitch 36.9 deg, ramp 14.0 deg
```

<figure markdown="span">
  ![The seven outpost kit pieces from the build script, laid out on the grid: plain wall, door wall, window wall and corner post at the back; floor tile, ramp and stairs at the front. Every piece takes its texture from one 1,024 px trim sheet: kick plate, panels and corrugated cap on the walls, diamond plate rows on the floor and ramp, hazard stripes on the stair risers.](images/blender-advanced/fig_ch09_kit.png){ loading=lazy }
  <figcaption>The seven outpost kit pieces from the build script, laid out on the grid: plain wall, door wall, window wall and corner post at the back; floor tile, ramp and stairs at the front. Every piece takes its texture from one 1,024 px trim sheet: kick plate, panels and corrugated cap on the walls, diamond plate rows on the floor and ramp, hazard stripes on the stair risers.</figcaption>
</figure>

How it works, and what the run shows:

1. **Walls are built from cells.** `wall_bm()` splits the wall into a grid of cells at every X and Z where something changes (the opening's edges and the band lines at 0.5 and 2.5 m), skips the cells inside an opening, and creates a face wherever a solid cell meets an open cell or the outside. Shared vertices come from a cache, so the result is closed (apart from the deliberately deleted bottom) with no T-junctions. One function makes all three walls: the plain wall has 26 triangles, the door wall 56 and the window wall 90.
2. **UVs come from rules, not unwrapping.** `map_face()` reads each face's normal and size. Vertical faces take the band for their height (kick, panel or cap), with U along the surface in meters. On walls, faces that face along the wall (ends and jambs) go to the edge strip with U running up, and horizontal faces 0.25 m deep or less (tops, sills, lintels, treads) go to the edge strip with U along their length. Short vertical faces go to a strip chosen per piece: floor edges to the edge strip, stair risers to the hazard strip. Floors and the ramp take one 0.5 m row of floor strip per row of faces. The result is 256 px/m on every face of every piece, which the validator confirms.
3. **Faces that sit on the floor are deleted.** The bottoms of walls, posts, stairs and ramps are never seen. Deleting them saves 2 triangles per piece and, more usefully, stops them from fighting with the floor's top face where they touch.
4. **A cut along an existing edge leaves slivers.** The first run produced three zero-area faces on the ramp, because the Z 0.5 cut runs exactly along the row cut at Y 2.0 on the slope. The validator's density check divided by their area and crashed. `bmesh.ops.dissolve_degenerate()` after the cuts removed them; the ramp went from 72 to 64 triangles.
5. **The collection is the prefab.** Each piece and its hulls live in a `KIT_` collection whose **Instance Offset** equals the piece's position in the layout. An instance of the collection therefore puts the piece's pivot exactly where the instancing empty stands, wherever the piece sits in the kit file.

The numbers are small on purpose. Kit pieces repeat hundreds of times, so a door wall at 56 triangles instead of 500 saves tens of thousands across a level, and the detail comes from the trim sheet's normal map instead. The window wall's 90 triangles are the cost of the cell method on a hole with four sides; a hand-modeled version would merge the coplanar cells into fewer faces.

## 9.6 Collision for kit pieces

Collision is designed, not generated. Each piece's hulls are plain boxes that follow the gameplay shape, not the render shape:

| Piece | Hulls | Reason |
| --- | --- | --- |
| Wall | 1 box | The whole wall |
| Door wall | 3 boxes: two jambs and the lintel | The opening must stay open |
| Window wall | 4 boxes | Below, above and either side; the opening stays open for shooting through |
| Floor, post | 1 box each | |
| Stairs | 1 wedge from the first step to the top | Characters slide up a slope smoothly; steps make them jitter |
| Ramp | 1 wedge, the ramp itself | |

The stair hull is the interesting one. Its 36.9 degree slope is what the character controller sees, and it must be below the controller's walkable limit: Godot's `CharacterBody3D.floor_max_angle` defaults to 0.785 radians, 45 degrees. Each real step is 0.1875 m, nearly twice Godot's default `floor_snap_length` of 0.1 m, so a character walking down steps without the slope hull would leave the ground at every step. The render mesh shows steps; the physics sees a ramp.

Each engine pairs hulls with meshes differently:

| Engine | Convention | Notes |
| --- | --- | --- |
| Unreal | `UCX_[RenderMeshName]_##` in the same FBX; also `UBX_` (box), `UCP_` (capsule), `USP_` (sphere) | Convex shapes only. **Auto Generate Collision** "will not be used if custom collision is detected in the FBX file" |
| Godot | Name suffixes: `-col`, `-convcol`, `-colonly`, `-convcolonly` (also with `$` or `_`, case-insensitive) | `-colonly` removes the mesh and makes a StaticBody3D; `-convcolonly` makes a convex shape. Primitive shapes perform best |
| Unity | No naming convention in the importer | **Generate Colliders** attaches mesh colliders, "useful for quickly generating a collision mesh for environment geometry"; for boxes, add Box Colliders to a prefab |

The outpost stores Unreal names because they are the strictest (full mesh name, convex) and converts at export time, as chapter 18's export profiles do.

## 9.7 Collection instances as prefabs

A **collection instance** is an empty that draws a whole collection at its own transform: **Add > Collection Instance**, or `instance_type = 'COLLECTION'` in Python. It stores no geometry, so a level made of instances is small and every change to a piece shows everywhere at once. Instances can contain instances, which makes them Blender's version of the nested prefabs that engines use for the same job.

```python
# file: ch09_room.py
"""Chapter 9: assemble a 6 x 4 m hut from kit prefabs (collection instances).

Every piece is placed as an empty that instances the piece's collection, so
the hut stores no geometry of its own. The hut itself becomes a prefab
(PF_Hut_6x4) and is instanced twice. Prints what is stored versus what is
drawn, saves work/ch09_room.blend and renders the assembled corner.
"""
import math
import bpy
from mathutils import Vector
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch09_kit.blend"))
scene = bpy.context.scene
kit = bpy.data.collections["KIT_Outpost"]
scene.collection.children.unlink(kit)          # the kit stays in the file, off the stage
kit.use_fake_user = True

hut = bpy.data.collections.new("PF_Hut_6x4")


def place(piece, x, y, rz=0, z=0.0, coll=hut):
    e = bpy.data.objects.new(f"{piece}.{len(coll.objects):02d}", None)
    e.instance_type, e.instance_collection = 'COLLECTION', bpy.data.collections["KIT_" + piece]
    e.location, e.rotation_euler.z = (x, y, z), math.radians(rz)
    e.empty_display_size = 0.25
    coll.objects.link(e)
    return e


# The perimeter walked counterclockwise, so every wall's local -Y side faces out.
sides = [((0, 0), (1, 0), ["Wall_2m", "WallDoor_2m", "Wall_2m"]),
         ((6, 0), (0, 1), ["WallWindow_2m", "Wall_2m"]),
         ((6, 4), (-1, 0), ["WallWindow_2m", "Wall_2m", "WallWindow_2m"]),
         ((0, 4), (0, -1), ["Wall_2m", "WallWindow_2m"])]
posts = set()
for (sx, sy), (dx, dy), pieces in sides:
    rz = math.degrees(math.atan2(dy, dx))
    for i, piece in enumerate(pieces):
        x, y = sx + 2 * i * dx, sy + 2 * i * dy
        place(piece, x, y, rz)
        posts |= {(x, y), (x + 2 * dx, y + 2 * dy)}
for x, y in sorted(posts):
    place("Corner", x, y)
for ix in range(3):
    for iy in range(2):
        place("Floor_2m", 2 * ix, 2 * iy)

# The hut is now a prefab: its pivot (instance offset) is its own corner, (0, 0, 0).
level = bpy.data.collections.new("LVL_Outpost")
scene.collection.children.link(level)
for name, loc, rz in [("Hut_A", (0, 0, 0), 0), ("Hut_B", (12, 2, 0), 90)]:
    e = bpy.data.objects.new(name, None)
    e.instance_type, e.instance_collection = 'COLLECTION', hut
    e.location, e.rotation_euler.z = loc, math.radians(rz)
    level.objects.link(e)

deps = bpy.context.evaluated_depsgraph_get()
drawn, meshes = 0, set()
for inst in deps.object_instances:
    if inst.object.type == 'MESH' and not inst.object.name.startswith("UCX_"):
        me = inst.object.data
        me.calc_loop_triangles()
        drawn += len(me.loop_triangles)
        meshes.add(me.name)
count = {}
for ob in hut.objects:
    count[ob.instance_collection.name] = count.get(ob.instance_collection.name, 0) + 1
print("PF_Hut_6x4 contents:", ", ".join(f"{k[4:]} x{v}" for k, v in sorted(count.items())))
print(f"objects in the hut prefab: {len(hut.objects)} empties, 0 meshes")
print(f"unique meshes drawn: {len(meshes)}, triangles drawn: {drawn}")
outside = [ob.name for ob in hut.objects
           if any(abs(c / 0.5 - round(c / 0.5)) > 1e-6 for c in ob.location)]
print(f"pieces off the 0.5 m grid: {len(outside)}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch09_room.blend"))

C.studio(target=(1.6, 0.5, 1.3), distance=8.5, height=3.2, lens=32, angle_deg=40)
sun = C.link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')))
sun.data.energy, sun.rotation_euler = 3.0, (math.radians(55), 0, math.radians(-40))
C.render(C.image("fig_ch09_corner.png"), samples=32)
```

```text
PF_Hut_6x4 contents: Corner x10, Floor_2m x6, WallDoor_2m x1, WallWindow_2m x4, Wall_2m x5
objects in the hut prefab: 26 empties, 0 meshes
unique meshes drawn: 5, triangles drawn: 2044
pieces off the 0.5 m grid: 0
```

<figure markdown="span">
  ![Two copies of the PF_Hut_6x4 prefab, each 26 collection instances of five kit pieces. The kick, panel and cap bands continue unbroken across every wall piece, and the corner posts close the notches where walls meet.](images/blender-advanced/fig_ch09_corner.png){ loading=lazy }
  <figcaption>Two copies of the PF_Hut_6x4 prefab, each 26 collection instances of five kit pieces. The kick, panel and cap bands continue unbroken across every wall piece, and the corner posts close the notches where walls meet.</figcaption>
</figure>

Points from the run:

1. **The hut is 26 empties and no meshes.** Five unique meshes are drawn 52 times across two huts, 2,044 triangles in all. The `.blend` stores each mesh once; engines that receive the pieces as separate assets do the same.
2. **Walking the perimeter fixes orientation.** The script places walls counterclockwise around the room, so every wall's local -Y side faces outward. It matters less here, because both faces of an outpost wall are textured alike, but kits with distinct inside and outside faces depend on it.
3. **The instance offset is the prefab's pivot.** `KIT_Wall_2m`'s offset is its piece's position in the layout, so the wall's pivot lands on the empty. `PF_Hut_6x4` has offset (0, 0, 0), its own corner, so `Hut_B` at (12, 2) rotated 90 degrees lands exactly on the grid. To move a prefab's pivot in the UI, place the 3D cursor and use **Set Offset from Cursor** in the Object Properties **Collections** panel menu.
4. **Instances share the mesh, so they share its vertex colors.** That is a limit as well as a saving. Any per-placement variation has to come from the instance (a material parameter, an object attribute) or from a unique copy of the mesh, which 9.9 uses.

When a level is final, or a piece needs a one-off edit, **Object > Apply > Make Instances Real** turns an instance into ordinary objects. Do it sparingly: each real copy stops following the kit.

## 9.8 Walkthrough: snapping a room together by hand

Designers assemble kits by hand far more often than by script. This builds one corner of the hut in the UI. Open `work/ch09_kit.blend`.

1. **Hide the kit layout.** In the Outliner, exclude `KIT_Outpost` from the view layer (the checkbox beside it). The pieces disappear from the viewport but stay in the file.
2. **Turn on snapping.** Click the magnet icon in the 3D Viewport header (or press **Shift+Tab**). In the **Snapping** popover beside it, set **Snap Target** to **Vertex**. Vertex snapping is the reliable way to join kit pieces: it puts a point exactly on a corner, whatever the zoom level.
3. **Add a floor tile.** **Shift+A > Collection Instance > KIT_Floor_2m**. It appears at the 3D cursor. Press **Shift+C** first if the cursor is not at the world origin. Type **G X 0 Enter** if needed; the floor's top sits at Z 0.
4. **Add a second tile beside it.** Duplicate the instance with **Alt+D** (a linked duplicate; for an empty either works), then press **X** to constrain to X and **2**, **Enter**. The header shows `Dx: 2 m` while you move. Typed values are exact; use them whenever you know the number.
5. **Stand a wall on the edge.** Add **KIT_Wall_2m**. Switch **Snap Base** to **Active**, which snaps "using the origin" of the active object, here the instance empty and so the wall's pivot. Press **G** and hover over the first tile's corner at (0, 0, 0): the wall's pivot jumps onto that vertex and the wall runs along the tile's edge, straddling it. (**Closest** would snap a corner of the wall's outer face instead, which puts a straddling wall 0.1 m off its line.) If the snap does not catch, type the location: the pivot belongs at (0, 0, 0).
6. **Turn the side wall.** Add another **KIT_Wall_2m** at the origin and press **R Z 90 Enter**. It now runs along +Y from the same corner. Rotation snaps in the increments set under **Rotation Increment** in the Snapping popover; typed angles are exact.
7. **Close the corner.** Add **KIT_Corner** at the origin. The post covers the notch where the two walls end 0.1 m apart. Look at it from outside: without the post you can see into the wall's end face.
8. **Try increment snapping.** Set **Snap Target** to **Increment** and tick **Absolute Increment Snap**. Moving a piece now snaps it to the viewport grid rather than by steps from where it started. What one grid step is depends on the zoom level and the overlay's **Grid Scale**, so watch the header readout. For fixed 0.5 m nudges, chapter 17's Outpost Tools add-on has a modal operator bound to **Ctrl+Alt+G**.
9. **Check it.** Select all instances and look at their locations in the sidebar (**N**): every X and Y should be a multiple of 0.5, every Z 0, every rotation a multiple of 90 degrees about Z. Section 9.11 automates this.

You should end with two floor tiles, two walls meeting at a post and no visible gaps, made entirely of instances. In the Outliner, every object is an empty.

## 9.9 Breaking up repetition: blends, decals and edge grime

A level built from five meshes and one texture looks built from five meshes and one texture. Three cheap techniques hide it, all of which survive export:

```python
# file: ch09_blend.py
"""Chapter 9: break up kit repetition with a vertex-color blend, a mesh decal
and an edge-blend grime strip, then check what reaches glTF.

The wall gets its own mesh copy (vertex colors live on the mesh, so every
instance of a shared piece would show the same mask). Rust is blended in by
the vertex color's red channel, sharpened with a tiling noise texture.
"""
import json
import math
import os
import struct
import numpy as np
import bpy
import bmesh
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch09_kit.blend"))
scene = bpy.context.scene
scene.collection.children.unlink(bpy.data.collections["KIT_Outpost"])
rng = np.random.default_rng(4)


def rgba_image(name, arr):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.filepath_raw = C.work(f"textures/{name}.png"); img.file_format = 'PNG'; img.save()
    return img


# ---- a hero wall with its own mesh, and a floor tile in front of it
wall = bpy.data.objects["SM_Wall_2m"].copy(); wall.data = wall.data.copy()
wall.name = wall.data.name = "SM_Wall_2m_Hero"
floor = bpy.data.objects["SM_Floor_2m"].copy(); floor.name = "Floor_A"
for ob, loc in ((wall, (0, 0, 0)), (floor, (0, -2, 0))):
    ob.location = loc
    scene.collection.objects.link(ob)
blend = wall.data.color_attributes.new("Blend", 'BYTE_COLOR', 'POINT')
for v, c in zip(wall.data.vertices, blend.data):       # rust rises from the floor
    r = {0.0: 0.9, 0.5: 0.55}.get(round(v.co.z, 2), 0.0)
    c.color = (r, 0, 0, 1)
wall.data.color_attributes.active_color = blend

# ---- the blended material: trim sheet below, rust above where the mask wins
f = np.fft.fftfreq(256)
k = np.sqrt(f[:, None] ** 2 + f[None, :] ** 2); k[0, 0] = 1
n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((256, 256))) / k ** 1.2))
n = (n - n.min()) / np.ptp(n)
noise_img = rgba_image("T_BlendNoise", np.dstack([n, n, n, np.ones_like(n)]))
noise_img.colorspace_settings.name = "Non-Color"
mat = bpy.data.materials["M_OutpostTrim"].copy(); mat.name = "M_OutpostTrim_Blend"
nt = mat.node_tree; N = nt.nodes.new
bsdf = nt.nodes["Principled BSDF"]
base = bsdf.inputs["Base Color"].links[0].from_socket
rough = bsdf.inputs["Roughness"].links[0].from_socket
vc = N("ShaderNodeVertexColor"); vc.layer_name = "Blend"
sep = N("ShaderNodeSeparateColor")
pos = N("ShaderNodeNewGeometry")
mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.7, 0.7, 0.7)
tex = N("ShaderNodeTexImage"); tex.image = noise_img
tex.projection, tex.projection_blend = 'BOX', 0.2                  # world-aligned: kit pieces line up
# height blend: mask = clamp((red + noise - 1) * 6); the noise decides where rust breaks through
add = N("ShaderNodeMath"); add.operation = 'ADD'
mad = N("ShaderNodeMath"); mad.operation = 'MULTIPLY_ADD'; mad.use_clamp = True
mad.inputs[1].default_value, mad.inputs[2].default_value = 6.0, -6.0
sock = lambda socks, ident: next(s for s in socks if s.identifier == ident)
rust = N("ShaderNodeMix"); rust.data_type = 'RGBA'
sock(rust.inputs, "B_Color").default_value = (0.11, 0.04, 0.015, 1)
rmix = N("ShaderNodeMix"); rmix.data_type = 'FLOAT'; sock(rmix.inputs, "B_Float").default_value = 0.9
L = nt.links.new
L(pos.outputs["Position"], mp.inputs["Vector"]); L(mp.outputs["Vector"], tex.inputs["Vector"])
L(vc.outputs["Color"], sep.inputs["Color"])
L(sep.outputs["Red"], add.inputs[0]); L(tex.outputs["Color"], add.inputs[1])
L(add.outputs["Value"], mad.inputs[0])
for mix, a, kind in ((rust, base, "Color"), (rmix, rough, "Float")):
    L(mad.outputs["Value"], sock(mix.inputs, "Factor_Float")); L(a, sock(mix.inputs, "A_" + kind))
L(sock(rust.outputs, "Result_Color"), bsdf.inputs["Base Color"])
L(sock(rmix.outputs, "Result_Float"), bsdf.inputs["Roughness"])
wall.data.materials[0] = mat

# ---- decals: a hazard sign (alpha mask) and an edge-blend grime strip (alpha blend)
y, x = (np.mgrid[0:256, 0:256] + 0.5) / 128 - 1
r = np.hypot(x, y)
sign = np.zeros((256, 256, 4)); sign[..., :3] = (0.85, 0.62, 0.05)
sign[(r > 0.78) | ((np.abs(x) < 0.09) & (y > -0.15) & (y < 0.55)) | (np.hypot(x, y + 0.42) < 0.1)] = (0.03, 0.03, 0.03, 0)
sign[..., 3] = (r < 0.92).astype(float)
v, u = np.mgrid[0:64, 0:256] / np.array([63.0, 255.0])[:, None, None]
grime = np.zeros((64, 256, 4)); grime[..., :3] = (0.025, 0.02, 0.015)
grime[..., 3] = np.clip(v ** 0.9 * (0.9 + 0.6 * n[:64, :]), 0, 1)   # V = 1 at the wall, fades out


def decal(name, img, size, loc, rot, cutout):
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")                # create_grid fills it only if it exists
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True)
    bmesh.ops.scale(bm, vec=(size[0], size[1], 1), verts=bm.verts)
    ob = C.mesh_object(name, bm)
    ob.location, ob.rotation_euler = loc, rot
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.8
    m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if cutout:                                     # round alpha: exported as alphaMode MASK
        rnd = m.node_tree.nodes.new("ShaderNodeMath"); rnd.operation = 'ROUND'
        m.node_tree.links.new(t.outputs["Alpha"], rnd.inputs[0])
        m.node_tree.links.new(rnd.outputs["Value"], b.inputs["Alpha"])
    else:
        m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    ob.data.materials.append(m)
    ob.visible_shadow = False                      # a decal should not cast its own shadow
    return ob


# 2 mm off the surface: enough to beat depth precision at a few metres, too little to see.
sign = decal("DEC_Hazard", rgba_image("T_DecalHazard", sign), (0.6, 0.6),
             (1.0, -0.102, 1.55), (math.radians(90), 0, 0), True)
strip = decal("DEC_EdgeGrime", rgba_image("T_DecalGrime", grime), (2.0, 0.5),
              (1.0, -0.1 - 0.25, 0.002), (0, 0, 0), False)

bpy.ops.object.select_all(action='DESELECT')
for ob in (wall, floor, sign, strip):
    ob.select_set(True)
path = C.work("build/ch09_blend.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                          export_vertex_color='ACTIVE')
with open(path, "rb") as fh:
    fh.read(12); ln, _ = struct.unpack("<I4s", fh.read(8)); g = json.loads(fh.read(ln))
for m in g["materials"]:
    print(f"{m['name']:22s} alphaMode {m.get('alphaMode', 'OPAQUE')}")
for me in g["meshes"]:
    attrs = sorted(me["primitives"][0]["attributes"])
    print(f"{me['name']:22s} {', '.join(attrs)}")
red = [c.color[0] for c in blend.data]
print(f"Blend mask: {len(red)} vertices, {sum(r > 0.8 for r in red)} at 0.9, "
      f"{sum(0.4 < r < 0.7 for r in red)} at 0.55, rest 0")
print(f"decal tris: {C.tri_count(sign) + C.tri_count(strip)}; offset from surface 2 mm")

C.studio(target=(1.0, -0.5, 0.9), distance=3.8, height=1.2, lens=35, angle_deg=-28)
bpy.data.objects["Floor"].location.z = -0.21
C.render(C.image("fig_ch09_blend.png"), samples=48)
```

```text
M_DEC_EdgeGrime        alphaMode BLEND
M_DEC_Hazard           alphaMode MASK
M_OutpostTrim          alphaMode OPAQUE
M_OutpostTrim_Blend    alphaMode OPAQUE
DEC_EdgeGrime          NORMAL, POSITION, TEXCOORD_0
DEC_Hazard             NORMAL, POSITION, TEXCOORD_0
SM_Floor_2m            NORMAL, POSITION, TEXCOORD_0
SM_Wall_2m_Hero        COLOR_0, NORMAL, POSITION, TEXCOORD_0
Blend mask: 16 vertices, 4 at 0.9, 4 at 0.55, rest 0
decal tris: 4; offset from surface 2 mm
```

<figure markdown="span">
  ![A hero copy of the wall with rust blended in from a vertex color mask: solid at the kick plate, breaking up through the panels where a tiling noise texture wins over the mask. A hazard sign decal floats 2 mm off the wall, and a dark edge-grime decal on the floor grounds the wall where it meets the tiles.](images/blender-advanced/fig_ch09_blend.png){ loading=lazy }
  <figcaption>A hero copy of the wall with rust blended in from a vertex color mask: solid at the kick plate, breaking up through the panels where a tiling noise texture wins over the mask. A hazard sign decal floats 2 mm off the wall, and a dark edge-grime decal on the floor grounds the wall where it meets the tiles.</figcaption>
</figure>

**Vertex-color blends.** The wall's mesh gets a `Blend` color attribute whose red channel is 0.9 at the floor, 0.55 at the top of the kick plate and 0 above. The material mixes the trim sheet with rust by `clamp((red + noise - 1) x 6)`: the noise decides where rust breaks through and the vertex color decides how much noise is needed. This is a **height blend**, the same shape as chapter 8's masks, and it is why a mask on a 16-vertex wall can look detailed. The noise texture is box-projected in world space (chapter 8.4) so it lines up across neighboring pieces. The blend exports as `COLOR_0`, which every engine can read in a shader. The cost: the wall needed its own mesh copy, `SM_Wall_2m_Hero`, because vertex colors live on the mesh and every instance shares it. Use unique copies for a handful of hero placements; for wide variation, use a world-space mask in the engine shader instead.

**Mesh decals.** `DEC_Hazard` is a quad with an alpha-cut texture (rounded alpha, exported as `alphaMode: MASK`) 2 mm in front of the wall. Two millimeters is enough to avoid depth fighting at normal viewing distances and too little to see from the side. Decals cost two triangles and a material, need no unique UVs on the wall, and can be placed by designers per level. Collect them on one decal sheet so they share a material (book one, chapter 18.3). Turn off shadow casting on decals: the wall already casts the shadow.

**Edge blends.** Wherever two surfaces meet at a hard line (wall and floor, floor and terrain), the line gives the kit away. `DEC_EdgeGrime` is a 2 x 0.5 m strip lying 2 mm above the floor along the wall's base, with a dark color and an alpha that fades from 1 at the wall to 0 away from it. It exports as `alphaMode: BLEND`. The figure shows the effect: the wall looks set into a dirty floor rather than placed on a clean one. The same idea, a soft strip along an intersection, hides where buildings meet terrain. Engines also offer shader-based ways to blend one surface into another, which are worth learning in the engine you use.

Blended decals sort like any transparent surface, so keep them to one layer and avoid stacking two over each other. Masked decals have no sorting problem.

## 9.10 Exporting a kit to Godot, Unity and Unreal

A kit can leave Blender as one file per piece or one file for the whole kit:

| | One file per piece | One file for the kit |
| --- | --- | --- |
| Engine assets | One mesh asset per file, named after the file | One scene with many nodes; the engine splits it or not |
| Re-export after editing one piece | Only that piece's file changes | The whole file changes, every reference reimports |
| Version control | Small diffs, parallel work on different pieces | One big binary that two people cannot edit at once |
| Best for | Unity prefabs, Unreal static meshes, Godot scenes | Godot MeshLibrary source scenes, quick previews |

The outpost does both:

```python
# file: ch09_export.py
"""Chapter 9: export the kit three ways and read the files back.

1. Godot: one glTF per piece from collection exporters (File > Export All
   Collections), origin = the collection's Instance Offset, hulls renamed to
   <Name>_NN-convcolonly for the duration of the export.
2. Unreal: one FBX per piece, moved to the world origin, UCX_SM_<Name>_## kept.
3. One GLB holding the whole kit, the layout a Godot MeshLibrary scene starts from.
"""
import json
import os
import struct
import bpy
import adv_common as C

bpy.ops.wm.open_mainfile(filepath=C.work("ch09_kit.blend"))
OUT = C.work("build")
for sub in ("godot", "unreal", "kit"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
pieces = [c for c in bpy.data.collections["KIT_Outpost"].children]


def glb_json(path):
    if path.endswith(".gltf"):
        return json.load(open(path))
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<I4s", f.read(8))
        return json.loads(f.read(n))


def godot_names(on):
    """Swap UCX_SM_Wall_2m_00 <-> Wall_2m_00-convcolonly (Godot's import suffix)."""
    for ob in bpy.data.objects:
        if on and ob.name.startswith("UCX_SM_"):
            ob.name = ob.name[7:] + "-convcolonly"
        elif not on and ob.name.endswith("-convcolonly"):
            ob.name = "UCX_SM_" + ob.name[:-len("-convcolonly")]


# ---- 1. Godot: a glTF exporter on every piece collection
for coll in pieces:
    with bpy.context.temp_override(collection=coll):
        bpy.ops.collection.exporter_add(name="IO_FH_gltf2")
    p = coll.exporters[0].export_properties
    mesh = next(o for o in coll.objects if o.name.startswith("SM_"))
    p.filepath = os.path.join(OUT, "godot", mesh.name + ".gltf")
    p.export_format, p.collection_center_mode = 'GLTF_SEPARATE', 'INSTANCE_OFFSET'
    p.export_keep_originals = True          # point at the shared PNGs, do not copy them
godot_names(True)
try:
    bpy.ops.wm.collection_export_all()
finally:
    godot_names(False)

# ---- 2. Unreal: per-piece FBX at the world origin, hulls keep their UCX_ names
for coll in pieces:
    offset = coll.instance_offset.copy()
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll.objects:
        o.location -= offset
        o.select_set(True)
    mesh = next(o for o in coll.objects if o.name.startswith("SM_"))
    try:
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "unreal", mesh.name + ".fbx"),
                                 use_selection=True, apply_scale_options='FBX_SCALE_NONE',
                                 mesh_smooth_type='FACE', add_leaf_bones=False)
    finally:
        for o in coll.objects:
            o.location += offset

# ---- 3. The whole kit in one GLB, pieces where they stand in the layout
bpy.ops.object.select_all(action='DESELECT')
godot_names(True)
try:
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "kit", "outpost_kit.glb"),
                              export_format='GLB', use_active_collection=False)
finally:
    godot_names(False)

# ---- read back
print(f"{'piece':18s} {'glTF nodes':28s} {'mesh min (Y-up)':>22s} {'KB':>5s} | FBX KB  UCX refs")
for coll in pieces:
    mesh = next(o for o in coll.objects if o.name.startswith("SM_"))
    path = os.path.join(OUT, "godot", mesh.name + ".gltf")
    size = os.path.getsize(path) + os.path.getsize(path[:-5] + ".bin")
    g = glb_json(path)
    names = [nd["name"] for nd in g["nodes"]]
    moved = [nd["name"] for nd in g["nodes"] if any(abs(t) > 1e-6 for t in nd.get("translation", [0]))]
    node = next(nd for nd in g["nodes"] if nd["name"] == mesh.name)
    acc = g["accessors"][g["meshes"][node["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
    fbx = os.path.join(OUT, "unreal", mesh.name + ".fbx")
    ucx = open(fbx, "rb").read().count(b"UCX_" + mesh.name.encode())
    short = f"{len(names)} ({sum(n.endswith('-convcolonly') for n in names)} hulls)" + \
            (f" moved: {moved}" if moved else "")
    print(f"{mesh.name:18s} {short:28s} {str([round(c, 3) for c in acc['min']]):>22s} "
          f"{size / 1024:5.1f} | {os.path.getsize(fbx) // 1024:6d}  {ucx}")
g = glb_json(os.path.join(OUT, "kit", "outpost_kit.glb"))
print(f"outpost_kit.glb: {len(g['nodes'])} nodes, {len(g['meshes'])} meshes, "
      f"{len(g.get('images', []))} images, "
      f"{os.path.getsize(os.path.join(OUT, 'kit', 'outpost_kit.glb')) // 1024} KB")
print("images referenced by SM_Wall_2m.gltf:",
      [i["uri"] for i in glb_json(os.path.join(OUT, "godot", "SM_Wall_2m.gltf"))["images"]])
print("names restored:", all(not o.name.endswith("-convcolonly") for o in bpy.data.objects))
```

```text
piece              glTF nodes                          mesh min (Y-up)    KB | FBX KB  UCX refs
SM_Wall_2m         2 (1 hulls)                            [0, 0, -0.1]   5.1 |     22  2
SM_WallDoor_2m     4 (3 hulls)                            [0, 0, -0.1]   9.2 |     26  6
SM_WallWindow_2m   5 (4 hulls)                            [0, 0, -0.1]  11.4 |     29  8
SM_Floor_2m        2 (1 hulls)                           [0, -0.2, -2]   5.6 |     22  2
SM_Corner          2 (1 hulls)                     [-0.125, 0, -0.125]   5.3 |     22  2
SM_Stairs_2x4      2 (1 hulls)                              [0, 0, -4]  11.3 |     23  2
SM_Ramp_2x4        2 (1 hulls)                              [0, 0, -4]   6.6 |     23  2
outpost_kit.glb: 19 nodes, 19 meshes, 3 images, 590 KB
images referenced by SM_Wall_2m.gltf: ['../../textures/T_OutpostTrim_N.png', '../../textures/T_OutpostTrim_D.png', '../../textures/T_OutpostTrim_R.png']
names restored: True
```

1. **Collection exporters make per-piece files repeatable.** Each `KIT_` collection carries its own glTF exporter (**Collection Properties > Exporters**), and **File > Export All Collections** writes them all. The manual describes the panel as streamlining "the process of re-exporting the same asset(s) repeatedly". Its **Collection Center** option set to **Instance Offset** makes the collection's pivot the file's origin: every node in every file has zero translation, and the mesh bounds start at 0 (the wall's minimum is `[0, 0, -0.1]` in glTF's Y-up axes, its thickness straddling the line).
2. **Share textures between pieces.** A first version wrote GLB files, and each one embedded the three trim-sheet images: about 552 KB per piece for a few kilobytes of geometry, seven copies of the same textures. Writing `.gltf` plus `.bin` with **Keep Original** (`export_keep_originals`) makes every piece point at the same PNGs, and each piece drops to 5 to 11 KB. The combined kit GLB holds the images once (590 KB).
3. **Godot names are applied only during export.** The hulls are renamed to `Wall_2m_00-convcolonly` and back inside `try/finally`, so the `.blend` keeps its Unreal names and a failed export cannot leave it renamed.
4. **Unreal gets FBX at the origin.** Unreal's importer uses the file's transforms (its **Transform Vertex to Absolute** option), so each piece is moved to the world origin for the export and back afterwards. The FBX keeps `UCX_SM_<Name>_##`; each hull name appears twice in the file because the object and its mesh share the name, hence 2 references per hull in the last column.
5. **Unity takes the FBX files** (chapter 18's Unity profile uses FBX). Its **Scale Factor** documentation notes that "Unity's physics system expects 1 m in the game world to be 1 unit in the imported file", which a meter-based kit already satisfies; colliders are added to the prefab or generated with **Generate Colliders**.

In the engine, mirror the Blender structure: one engine asset per piece, groups of pieces saved as reusable assets for huts, and the same grid snap in the editor as in Blender (0.5 m, which is 50 units in Unreal, whose unit is the centimeter). For Godot's GridMap, the kit file becomes a MeshLibrary: its source scene is a root node with one MeshInstance3D child per piece, each with at most one StaticBody3D for collision, exported with **Scene > Export As... > MeshLibrary**.

## 9.11 Validating a kit

A kit degrades quietly: someone nudges a vertex, applies a scale, places a piece by eye. The validator checks both the pieces and their placement in a level, and runs on every save or in CI (chapter 18):

```python
# file: ch09_validate.py
"""Chapter 9: validate the outpost kit and a level built from it.

Piece rules: bounds on the 0.5 m grid, pivot on a bounding face, UVs inside
one trim strip per face, texel density 256 px/m, convex UCX hulls, triangle
budget. Placement rules: instances on the grid, turned only in 90 degree
steps about Z, unscaled. Six faults are planted to show each rule firing.
"""
import json
import math
import bpy
import bmesh
from mathutils import Vector
import adv_common as C

GRID, THIN, TOL, BUDGET = 0.5, 0.25, 1e-3, 200
bpy.ops.wm.open_mainfile(filepath=C.work("ch09_kit.blend"))
TRIM = json.loads(bpy.data.materials["M_OutpostTrim"]["trim_spec"])
SHEET, DENS = TRIM["sheet"], TRIM["density"]


def on_grid(x, step=GRID):
    return abs(x / step - round(x / step)) * step < TOL


def check_bounds_and_pivot(ob):
    co = [v.co for v in ob.data.vertices]
    for i, axis in enumerate("XYZ"):
        lo, hi = min(c[i] for c in co), max(c[i] for c in co)
        if hi - lo <= THIN + TOL:      # a thin axis: one face or the middle on the grid
            if not (on_grid(lo) or on_grid(hi) or on_grid((lo + hi) / 2)):
                yield f"thin {axis} extent {lo:.3f}..{hi:.3f} has nothing on the grid"
            if min(abs(lo), abs(hi), abs(lo + hi) / 2) > TOL:
                yield f"pivot not on a {axis} face or the middle of the thin axis"
        else:
            if not (on_grid(lo) and on_grid(hi)):
                yield f"{axis} bounds {lo:.3f}..{hi:.3f} not on the {GRID} m grid"
            if min(abs(lo), abs(hi)) > TOL:
                yield f"pivot not on a bounding face in {axis} ({lo:.3f}..{hi:.3f})"


def check_uvs(ob):
    me, bad, dens = ob.data, 0, []
    uvl = me.uv_layers.active.data
    bands = [(lo / SHEET, hi / SHEET) for lo, hi in TRIM["strips"].values()]
    for p in me.polygons:
        vs = [uvl[i].uv.y for i in p.loop_indices]
        if not any(lo - TOL <= min(vs) and max(vs) <= hi + TOL for lo, hi in bands):
            bad += 1
        uv = [uvl[i].uv for i in p.loop_indices]
        a_uv = abs(sum(uv[k].x * uv[k - 1].y - uv[k - 1].x * uv[k].y for k in range(len(uv)))) / 2
        dens.append(math.sqrt(a_uv * SHEET * SHEET / p.area))
    if bad:
        yield f"{bad} faces straddle trim strips"
    off = [d for d in dens if abs(d - DENS) > 0.05 * DENS]
    if off:
        yield f"{len(off)} faces off {DENS} px/m (range {min(off):.0f}-{max(off):.0f})"


def check_hulls(ob):
    hulls = [h for h in bpy.data.objects if h.name.startswith(f"UCX_{ob.name}_")]
    if not hulls:
        yield "no UCX_ collision hull"
    for h in hulls:
        bm = bmesh.new(); bm.from_mesh(h.data)
        inside = bmesh.ops.convex_hull(bm, input=bm.verts[:])["geom_interior"]
        if inside or any(e.is_boundary for e in bm.edges):
            yield f"{h.name} is not a closed convex shape"
        bm.free()


def check_budget(ob):
    n = C.tri_count(ob)
    if n > BUDGET:
        yield f"{n} triangles over the {BUDGET} budget"


def check_placement(ob):
    if not all(on_grid(c) for c in ob.location[:2]) or not on_grid(ob.location.z, 0.5):
        yield f"location {tuple(round(c, 3) for c in ob.location)} off grid"
    rx, ry, rz = (math.degrees(a) for a in ob.rotation_euler)
    if abs(rx) > 0.01 or abs(ry) > 0.01 or not on_grid(rz, 90.0):
        yield f"rotation {rz:.1f} deg is not a multiple of 90 about Z"
    if any(abs(s - 1) > TOL for s in ob.scale):
        yield f"scale {tuple(round(s, 3) for s in ob.scale)} is not 1"


# ---- plant faults: two broken pieces and a small level with three bad placements
src = bpy.data.objects["SM_Wall_2m"]
for name in ("SM_Wall_Long", "SM_Wall_Centered"):
    bad = src.copy(); bad.data = src.data.copy(); bad.name = name
    bpy.data.collections["KIT_Wall_2m"].objects.link(bad)
bpy.data.objects["SM_Wall_Long"].data.vertices[0].co.x -= 0.03          # 2.03 m long
for v in bpy.data.objects["SM_Wall_Centered"].data.vertices:            # pivot in the middle
    v.co.x -= 1.0
level = bpy.data.collections.new("LVL_Test"); bpy.context.scene.collection.children.link(level)
for name, piece, loc, rz, sc in [("ok_wall", "Wall_2m", (0, 0, 0), 0, 1),
                                 ("ok_door", "WallDoor_2m", (2, 0, 0), 0, 1),
                                 ("ok_side", "Wall_2m", (0, 0, 0), 90, 1),
                                 ("nudged", "Wall_2m", (4.13, 0, 0), 0, 1),
                                 ("twisted", "WallWindow_2m", (6, 0, 0), 45, 1),
                                 ("stretched", "Floor_2m", (0, 0, 0), 0, 1.1)]:
    e = bpy.data.objects.new(name, None)
    e.instance_type, e.instance_collection = 'COLLECTION', bpy.data.collections["KIT_" + piece]
    e.location, e.rotation_euler.z, e.scale = loc, math.radians(rz), (sc, sc, sc)
    level.objects.link(e)

PIECE_RULES = [("bounds+pivot", check_bounds_and_pivot), ("uv", check_uvs),
               ("hulls", check_hulls), ("budget", check_budget)]
report = {}
print(f"{'piece':18s} " + " ".join(f"{r:>12s}" for r, _ in PIECE_RULES))
for ob in sorted(bpy.data.collections["KIT_Outpost"].all_objects, key=lambda o: o.name):
    if ob.type != 'MESH' or ob.name.startswith("UCX_"):
        continue
    found = {r: list(fn(ob)) for r, fn in PIECE_RULES}
    report[ob.name] = [m for ms in found.values() for m in ms]
    print(f"{ob.name:18s} " + " ".join(f"{'FAIL' if found[r] else 'ok':>12s}" for r, _ in PIECE_RULES))
for ob in level.objects:
    report[ob.name] = list(check_placement(ob))
    print(f"{ob.name:18s} {'FAIL' if report[ob.name] else 'ok':>12s}  (placement)")
print("findings:")
for name, msgs in report.items():
    for m in msgs:
        print(f"  {name}: {m}")
fails = sum(bool(m) for m in report.values())
print(f"{len(report)} items checked, {fails} failing, expected 5")
```

```text
piece              bounds+pivot           uv        hulls       budget
SM_Corner                    ok           ok           ok           ok
SM_Floor_2m                  ok           ok           ok           ok
SM_Ramp_2x4                  ok           ok           ok           ok
SM_Stairs_2x4                ok           ok           ok           ok
SM_WallDoor_2m               ok           ok           ok           ok
SM_WallWindow_2m             ok           ok           ok           ok
SM_Wall_2m                   ok           ok           ok           ok
SM_Wall_Centered           FAIL           ok         FAIL           ok
SM_Wall_Long               FAIL           ok         FAIL           ok
ok_wall                      ok  (placement)
ok_door                      ok  (placement)
ok_side                      ok  (placement)
nudged                     FAIL  (placement)
twisted                    FAIL  (placement)
stretched                  FAIL  (placement)
findings:
  SM_Wall_Centered: pivot not on a bounding face in X (-1.000..1.000)
  SM_Wall_Centered: no UCX_ collision hull
  SM_Wall_Long: X bounds -0.030..2.000 not on the 0.5 m grid
  SM_Wall_Long: pivot not on a bounding face in X (-0.030..2.000)
  SM_Wall_Long: no UCX_ collision hull
  nudged: location (4.13, 0.0, 0.0) off grid
  twisted: rotation 45.0 deg is not a multiple of 90 about Z
  stretched: scale (1.1, 1.1, 1.1) is not 1
15 items checked, 5 failing, expected 5
```

The rules, and the faults planted to test them:

| Rule | Checks | Caught |
| --- | --- | --- |
| Bounds and pivot | On each axis, both bounds on the 0.5 m grid; a thin axis (0.25 m or less) needs only one face or its middle on the grid. The origin lies on a bounding face, or the middle of a thin axis | `SM_Wall_Long` (one vertex moved 3 cm), `SM_Wall_Centered` (pivot in the middle) |
| UVs | Every face's V range inside one trim strip; density within 5% of 256 px/m | Nothing: every piece passes, which confirms 9.5's mapping |
| Hulls | At least one `UCX_<full name>_##`, each closed and convex | The two copies have none |
| Budget | 200 triangles per piece | Nothing |
| Placement | Location on the grid, rotation a multiple of 90 degrees about Z only, scale 1 | `nudged` (4.13 m), `twisted` (45 degrees), `stretched` (scale 1.1) |

The thin-axis rule is what makes one validator work for walls, floors and posts at once. Walls straddle their line (Y -0.1 to 0.1: the middle is on the grid), floors hang below their top (Z -0.2 to 0: one face is on the grid), and posts are centered (both X and Y thin). A rule written only for walls would reject the floor.

The UV rule turns the trim-sheet plan into something a machine can check. It reads the strip layout from the material's `trim_spec` property, which the kit script stored, so the sheet and its validation cannot drift apart.

## 9.12 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Choosing the grid after modeling | Pieces almost line up; gaps of a few centimeters everywhere | Fix module, snap and heights first, in a design note and the build script |
| Pivot in the middle of a wall | Every placement off by 1 m; rotations swing pieces off the grid | Pivot on a corner on the grid line (or one documented convention), checked by the validator |
| Trim pattern that does not repeat at the module | Seams in the paint where pieces meet | Generate or paint patterns with a period that divides the module |
| Floor pivot at its bottom | Walls sink 0.2 m into the floor | Pivot at the walking surface |
| Coplanar overlapping faces (a slab on a wall top, a wall bottom on a floor) | Flickering stripes where they overlap | Delete hidden faces; offset decals 2 mm; never stack two kit faces in one plane |
| Stairs with stepped collision | Characters jitter going up, leave the ground coming down | A slope hull under the walkable angle |
| Hull named `UCX_Wall_00` for `SM_Wall` | Unreal ignores the hull | Full render mesh name: `UCX_SM_Wall_00` |
| Textures embedded in every per-piece GLB | Seven copies of the same 545 KB | Separate `.gltf` with shared images, or one texture asset in the engine |
| Vertex colors painted on a shared kit mesh | Every instance shows the same rust | Unique copy for hero pieces, or world-space masks in the shader |
| Scaling a piece to fit a gap | Texel density and trim bands stretch; validator fails | Add a filler piece (exercise 1) or change the layout |

## 9.13 Pro tips

- Build a "kit test level" that uses every piece in every orientation and both sides of every wall, and look at it after each kit change. Seams and mirrored textures show up immediately.
- Keep pieces in one `.blend` per family (walls, floors, stairs) and link them into levels, as chapter 19 recommends. Then the kit file is the only place a piece can change.
- Give designers a few filler and transition pieces early (1 m walls, inside corners, half-height walls). Most kit gaps are found in the first week of level building.
- Make the cap band hide the join to the next storey and the kick band hide the join to the floor. Joins at the top and bottom of a wall are where kits look fake.
- Name pieces by footprint, not by use: `SM_Wall_2m`, not `SM_HutWall`. The same piece will end up in places you did not plan for.
- Run the validator from the add-on's panel (chapter 17) so artists fix problems before export, not after a failed build.

## Exercises

1. **A filler wall.** Make `SM_Wall_1m` from `SM_Wall_2m` by moving its far end in by 1 m and shifting the UVs of the moved corners so the density stays 256 px/m. Place it between two 2 m walls and measure the color step in the trim sheet at both joints. Explain the result and propose two fixes.
2. **Clearance check.** Write a script that sweeps a box the size of the Scavenger (0.6 m wide, 1.75 m tall) and of the Walker (estimate 1.2 m wide, 1.7 m tall), with a 5 cm margin, through the door and window openings using `mathutils.bvhtree`. Report which pass, the spare width, and the headroom under a 2.8 m ceiling.
3. **A doorway prefab by hand.** In the UI, make a collection `PF_Doorway` holding a door wall instance and two corner posts. Set its instance offset with **Set Offset from Cursor** so the prefab's pivot is the door wall's start. Instance it three times, one rotated 90 degrees and one rotated 180 degrees, and snap all three into one wall run with a plain wall. Describe what goes wrong if the offset is left at the collection's default.
4. **GPU instancing.** Export the hut as glTF twice, with and without **GPU Instances** (`export_gpu_instances`), after turning its collection instances into linked duplicates under one parent. Compare the node and mesh counts, the extensions used, and the file sizes. Which engines you use read `EXT_mesh_gpu_instancing`?
5. **Into the engine.** Import the kit into one engine you use (the per-piece `.gltf` files for Godot or Unity, the FBX files for Unreal). Confirm the pivots, the collision and the texel density, and build one corner of the hut with the engine's grid snapping set to the kit's snap. Write down every setting you had to change.
