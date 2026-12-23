# Chapter 18: Pipeline automation: validation and export


Every studio learns the same lesson: assets break in the engine for boring reasons. A wall with a scale of 1.5 that nobody applied, a crate that kept the default material name, a sign texture saved at screenshot size, a collision hull that is not convex. Each takes minutes to fix in Blender and hours to track down from inside a game build. The cure is a pipeline that checks every asset the same way, every time, before it leaves Blender, and exports it the same way for every engine.

Book one, chapter 5, did a one-off audit of the Walker, and chapter 16 wrote a batch exporter and a CI job. This chapter turns those into a small production system: a validation framework of rule classes with severities and safe auto-fixes, a JSON report that CI and dashboards can read, four engine export profiles (Godot, Unity, Unreal with UCX collision, and web), an export manifest with hashes so unchanged assets are skipped, and one command-line entry point that a build server calls. The test material is a deliberately broken kit of Scrapyard Outpost assets, and every output in the chapter is real.

## 18.1 What to check, and how hard to be

A rule is only useful if people trust it. A validator that cries wolf about things that do not matter gets switched off within a week. Three levels work well:

| Severity | Meaning | Effect in CI | Examples |
| --- | --- | --- | --- |
| ERROR | The asset will be wrong or broken in the engine | Build fails | Unapplied scale, missing UVs, over budget, non-convex UCX, non-power-of-two texture |
| WARNING | Probably a mistake, sometimes intended | Build passes, report lists it; `--strict` fails | Texel density out of range, n-gons, holes in a render mesh, default material names |
| INFO | Worth knowing | Nothing | Triangle count, texture memory |

Every rule also declares whether it can **fix** the problem and how safe that fix is:

| Fix kind | When it runs | Examples |
| --- | --- | --- |
| SAFE | With `--fix` | Apply rotation and scale, triangulate n-gons, delete loose vertices and edges |
| OPT_IN | Only when the rule is named, by a person or a CI flag | A placeholder UV unwrap, resizing a texture to a power of two |
| none | Never | Renaming (breaks references in the engine), budgets, convexity, art problems |

The distinction matters. Applying scale or deleting a loose vertex cannot change how an asset looks. Resizing a 300 by 200 texture to 256 by 256 squashes it, and a box-projected unwrap is not a real unwrap; those should only run when someone has decided that is acceptable.

## 18.2 A broken kit to test against

A validator needs test material with known faults, so the first script builds one: eleven objects, eight of them wrong in exactly one way each.

```python
# file: ch18_assets.py
"""Chapter 18: a test kit of outpost assets, most of them broken on purpose.

Each fault is one a real kit meets: a hand-typed name, an unapplied scale, a
forgotten unwrap, an n-gon cap, a hole, stray vertices, an odd-sized texture.
Saves work/ch18_assets.blend.
"""
import bpy
import bmesh
import adv_common as C

C.reset()
kit = bpy.data.collections.new("Kit")
bpy.context.scene.collection.children.link(kit)


def material(name, tex=None):
    m = C.bsdf_color(bpy.data.materials.new(name), (0.4, 0.4, 0.42), 0.6, 0.3)
    if tex:
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = tex
        m.node_tree.links.new(node.outputs["Color"],
                              m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def box_uv(bm, scale=1.0):
    """A box projection in metres: 1 UV unit = 1/scale metres."""
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != ax]
        for l in f.loops:
            l[uv].uv = (l.vert.co[a] * scale, l.vert.co[b] * scale)


def make(name, builder, mat, uv_scale=0.5, x=0.0):
    bm = bmesh.new()
    builder(bm)
    if uv_scale:
        box_uv(bm, uv_scale)
    ob = C.mesh_object(name, bm, kit)
    if mat:
        ob.data.materials.append(mat)
    ob.location.x = x
    return ob


trim = bpy.data.images.new("T_Trim_D", 1024, 1024)          # a proper texture
odd = bpy.data.images.new("T_Sign_D", 300, 200)             # a screenshot-sized one
m_trim, m_sign = material("M_Trim", trim), material("M_Sign", odd)
m_default = material("Material.001", trim)                  # never renamed

cube = lambda s: (lambda bm: bmesh.ops.create_cube(bm, size=s))


def wall(bm):                                               # 2 m x 0.2 m x 3 m
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(2.0, 0.2, 3.0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 1.5), verts=bm.verts)


def pipe(bm):                                               # 24-sided caps are n-gons
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.15,
                          radius2=0.15, depth=2.0)


def tank(bm):                                               # a sphere with a hole
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.6)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[0], bm.faces[1]], context='FACES_ONLY')


def debris(bm):                                             # stray verts and an edge
    bmesh.ops.create_cube(bm, size=0.4)
    a, b = bm.verts.new((1, 1, 1)), bm.verts.new((1.2, 1, 1))
    bm.edges.new((a, b))
    bm.verts.new((-1, -1, -1))


def l_shape(bm):                                            # concave: an L of two boxes
    bmesh.ops.create_cube(bm, size=1.0)
    extra = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    bmesh.ops.scale(bm, vec=(1.0, 0.4, 0.4), verts=extra)
    bmesh.ops.translate(bm, vec=(0.9, 0.0, -0.3), verts=extra)


def dense(bm):
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=0.5)


make("SM_Wall_2m", wall, m_trim, 0.25)
make("wall_corner", wall, m_trim, 0.25, x=3)                 # bad name
make("SM_Crate", cube(1.0), m_default, 0.5, x=6).scale = (1.5, 1.5, 1.5)
make("SM_Pipe", pipe, m_trim, 0, x=9)                        # no UVs, n-gon caps
make("SM_Tank", tank, m_trim, 0.5, x=12)                     # non-manifold
make("SM_Debris", debris, m_trim, 0.5, x=15)                 # loose geometry
make("SM_Sign", cube(0.5), m_sign, 1.0, x=18)                # 300x200 texture
make("SM_Barrel", dense, m_trim, 0.5, x=21)                  # 9k triangles
make("SM_Panel", cube(1.0), m_trim, 4.0, x=24)               # texel density 4096 px/m
make("UCX_SM_Crate_00", cube(1.0), None, 0, x=6)             # good hull
make("UCX_SM_Tank_00", l_shape, None, 0, x=12)              # concave: an L shape

for ob in kit.objects:
    print(f"{ob.name:15s} {sum(len(p.vertices) - 2 for p in ob.data.polygons):5d} tris "
          f"uv={'yes' if ob.data.uv_layers else 'no '} "
          f"mat={ob.data.materials[0].name if ob.data.materials else '-'}")
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch18_assets.blend"))
print(f"Saved work/ch18_assets.blend: {len(kit.objects)} objects, {len(bpy.data.images)} images")
```
```text
SM_Wall_2m         12 tris uv=yes mat=M_Trim
wall_corner        12 tris uv=yes mat=M_Trim
SM_Crate           12 tris uv=yes mat=Material.001
SM_Pipe            92 tris uv=no  mat=M_Trim
SM_Tank           220 tris uv=yes mat=M_Trim
SM_Debris          12 tris uv=yes mat=M_Trim
SM_Sign            12 tris uv=yes mat=M_Sign
SM_Barrel        9024 tris uv=yes mat=M_Trim
SM_Panel           12 tris uv=yes mat=M_Trim
UCX_SM_Crate_00    12 tris uv=no  mat=-
UCX_SM_Tank_00     24 tris uv=no  mat=-
Saved work/ch18_assets.blend: 11 objects, 2 images
```

Building faulty assets from code, rather than keeping a "broken.blend" in the repository, has two advantages. The faults are documented in the script, and when a rule changes, the test material changes with it in the same commit.

## 18.3 The validation framework

```python
# file: ch18_rules.py
"""Chapter 18: a small asset validation framework. Imported by the chapter's scripts.

A rule is a class with an id, a severity, a check() that yields findings, and an
optional fix(). Fixes are SAFE (run with --fix) or OPT_IN (run only when named),
because some repairs change the art and need a human decision.
"""
import json
import math
import re
import bmesh
import bpy

INFO, WARNING, ERROR = "INFO", "WARNING", "ERROR"
SAFE, OPT_IN = "SAFE", "OPT_IN"
BUDGETS = {"SM": 3000, "SK": 15000, "UCX": 64, "COL": 256}   # triangles by prefix
NAME = re.compile(r"^(SM|SK|UCX|COL)_[A-Z][A-Za-z0-9]*(_[A-Za-z0-9]+)*$")


def _bm(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    return bm


class Rule:
    id, severity, fix_kind, applies_to = "", WARNING, None, ('MESH',)

    def check(self, ob):            # yield (message, details) tuples
        return ()

    def fix(self, ob):              # return True if fixed
        return False


class Naming(Rule):
    id, severity = "naming", ERROR

    def check(self, ob):
        if not NAME.match(ob.name):
            yield f"'{ob.name}' does not match PREFIX_PascalName", {}


class TransformsApplied(Rule):
    id, severity, fix_kind = "transforms_applied", ERROR, SAFE

    def check(self, ob):
        s, r = ob.scale, ob.rotation_euler
        if any(abs(v - 1) > 1e-4 for v in s) or any(abs(v) > 1e-4 for v in r):
            yield "rotation or scale not applied", {"scale": [round(v, 3) for v in s]}

    def fix(self, ob):
        if ob.data.users > 1:                       # would change the other users too
            return False
        ob.data.transform(ob.matrix_basis.to_3x3().to_4x4())
        ob.rotation_euler, ob.scale = (0, 0, 0), (1, 1, 1)
        return True


class TriangleBudget(Rule):
    id, severity = "triangle_budget", ERROR

    def check(self, ob):
        budget = BUDGETS.get(ob.name.split("_")[0])
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        if budget and tris > budget:
            yield f"{tris} triangles, budget {budget}", {"triangles": tris, "budget": budget}


class UVsPresent(Rule):
    id, severity, fix_kind = "uvs_present", ERROR, OPT_IN

    def check(self, ob):
        if not ob.name.startswith(("UCX_", "COL_")) and not ob.data.uv_layers:
            yield "no UV map", {}

    def fix(self, ob):                              # a placeholder unwrap, not final UVs
        bm = _bm(ob)
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:                          # simple box projection by normal
            ax = max(range(3), key=lambda i: abs(f.normal[i]))
            a, b = [i for i in range(3) if i != ax]
            for loop in f.loops:
                loop[uv].uv = (loop.vert.co[a], loop.vert.co[b])
        bm.to_mesh(ob.data)
        bm.free()
        return True


class TexelDensity(Rule):
    """Pixels per metre from UV area, surface area and the material's texture size."""
    id, severity, low, high = "texel_density", WARNING, 256, 1024

    def check(self, ob):
        me = ob.data
        if not me.uv_layers or ob.name.startswith(("UCX_", "COL_")):
            return
        bm = _bm(ob)
        uv = bm.loops.layers.uv.active
        uv_area = surf = 0.0
        for f in bm.faces:
            pts = [l[uv].uv for l in f.loops]
            uv_area += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y
                               for i in range(len(pts)))) / 2
            surf += f.calc_area()
        bm.free()
        size = texture_size(ob) or (1024, 1024)
        # Round before comparing: 255.99 px/m from float sums is 256, not a fault.
        density = round(math.sqrt(uv_area * size[0] * size[1] / surf)) if surf else 0
        if not self.low <= density <= self.high:
            yield (f"{density:.0f} px/m outside {self.low}-{self.high}",
                   {"px_per_m": round(density), "texture": list(size)})


class MaterialsNamed(Rule):
    id, severity = "materials_named", WARNING

    def check(self, ob):
        for m in ob.data.materials:
            if m is None:
                yield "empty material slot", {}
            elif not m.name.startswith("M_"):
                yield f"material '{m.name}' should be named M_Something", {}


class NGons(Rule):
    id, severity, fix_kind = "ngons", WARNING, SAFE

    def check(self, ob):
        n = sum(len(p.vertices) > 4 for p in ob.data.polygons)
        if n:
            yield f"{n} n-gon(s): the engine will triangulate them its own way", {"ngons": n}

    def fix(self, ob):
        bm = _bm(ob)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(ob.data)
        bm.free()
        return True


class Manifold(Rule):
    id, severity = "non_manifold", WARNING

    def check(self, ob):
        bm = _bm(ob)
        bad = sum(not e.is_manifold for e in bm.edges if e.link_faces)
        bm.free()
        if bad:
            yield f"{bad} non-manifold edge(s): holes or shared edges", {"edges": bad}


class LooseGeometry(Rule):
    id, severity, fix_kind = "loose_geometry", WARNING, SAFE

    def check(self, ob):
        bm = _bm(ob)
        v = sum(not x.link_edges for x in bm.verts)
        e = sum(not x.link_faces for x in bm.edges)
        bm.free()
        if v or e:
            yield f"{v} loose vertices, {e} loose edges", {"verts": v, "edges": e}

    def fix(self, ob):
        bm = _bm(ob)
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()
        return True


class ConvexCollision(Rule):
    """UCX_ hulls must be convex and carry the full render mesh name (Unreal's rule)."""
    id, severity = "ucx_collision", ERROR

    def check(self, ob):
        if not ob.name.startswith("UCX_"):
            return
        base = re.sub(r"_\d+$", "", ob.name[4:])      # UCX_SM_Crate_00 -> SM_Crate
        if base not in bpy.data.objects:
            yield f"no render mesh named {base} for this collision hull", {}
        bm = _bm(ob)
        hull = bmesh.ops.convex_hull(bm, input=bm.verts)
        inside = len(hull["geom_interior"])
        bm.free()
        if inside:
            yield f"not convex: {inside} vertices inside the hull", {"interior": inside}


class PowerOfTwoImages(Rule):
    id, severity, fix_kind, applies_to = "power_of_two", ERROR, OPT_IN, ('IMAGE',)

    def check(self, img):
        w, h = img.size
        if w and h and (w & (w - 1) or h & (h - 1)):
            yield f"{w}x{h} is not a power of two", {"size": [w, h]}

    def fix(self, img):
        p2 = lambda n: 1 << max(0, round(math.log2(n)))
        img.scale(p2(img.size[0]), p2(img.size[1]))
        return True


ALL_RULES = [Naming(), TransformsApplied(), TriangleBudget(), UVsPresent(), TexelDensity(),
             MaterialsNamed(), NGons(), Manifold(), LooseGeometry(), ConvexCollision(),
             PowerOfTwoImages()]


def used_images(objects):
    """Images referenced by the objects' materials: check what ships, not the whole file."""
    out = []
    for ob in objects:
        for m in (ob.data.materials if ob.type == 'MESH' else []):
            for n in (m.node_tree.nodes if m and m.node_tree else []):
                if n.type == 'TEX_IMAGE' and n.image and n.image not in out:
                    out.append(n.image)
    return out


def texture_size(ob):
    for m in ob.data.materials:
        if m and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and n.image.size[0]:
                    return tuple(n.image.size)
    return None


def validate(objects, images=(), rules=ALL_RULES, fix=False, opt_in=()):
    """Run every rule; optionally fix. Returns a JSON-ready report dictionary."""
    findings = []
    targets = [(o, 'MESH') for o in objects if o.type == 'MESH'] + [(i, 'IMAGE') for i in images]
    for rule in rules:
        for item, kind in targets:
            if kind not in rule.applies_to:
                continue
            for msg, details in list(rule.check(item)):
                f = {"item": item.name, "rule": rule.id, "severity": rule.severity,
                     "message": msg, "fix": rule.fix_kind, "fixed": False, **details}
                allowed = rule.fix_kind == SAFE or rule.id in opt_in
                if fix and rule.fix_kind and allowed:
                    f["fixed"] = bool(rule.fix(item))
                findings.append(f)
    open_ = [f for f in findings if not f["fixed"]]
    summary = {s: sum(f["severity"] == s for f in open_) for s in (ERROR, WARNING, INFO)}
    summary["fixed"] = sum(f["fixed"] for f in findings)
    return {"blender": bpy.app.version_string, "file": bpy.data.filepath or "<unsaved>",
            "rules": [r.id for r in rules], "summary": summary, "findings": findings,
            "passed": summary[ERROR] == 0}


def save_report(report, path):
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    return path
```

The design in brief:

1. **A rule is a class** with an `id`, a `severity`, a `fix_kind`, what it `applies_to` (meshes or images), a `check()` generator and an optional `fix()`. Adding a rule is adding a class to `ALL_RULES`; nothing else changes.
2. **`check()` yields findings** as a message plus a details dictionary. Details are data, not prose: `{"triangles": 9024, "budget": 3000}` can be charted, sorted and compared across builds; a sentence cannot.
3. **Analysis uses bmesh on the object's mesh data**, so the checks see exactly what is stored. If your assets carry modifiers, check the evaluated mesh instead (book one's audit did), or add a rule that requires modifiers to be applied before export.
4. **`validate()` runs every rule on every item**, applies allowed fixes when asked, and returns a JSON-ready report with a summary and a `passed` flag.

Some rules deserve a closer look.

**Transforms applied.** The fix multiplies the mesh by the object's rotation and scale and resets them, which is what **Object > Apply > Rotation & Scale** does. It refuses to run when the mesh data has more than one user, because transforming shared data would change every other object using it. A production version would also handle children, which would otherwise move.

**Texel density.** Density in pixels per meter is `sqrt(uv_area * texture_pixels / surface_area)`: the UV area is the fraction of the texture the mesh covers, so `uv_area * width * height` is the number of texels on the mesh, spread over its surface area in square meters. The first version compared the raw float and flagged the wall at "256 px/m outside 256-1024" because the sum came out as 255.99; rounding before comparing fixed it. Floating point edges like this are why a validator needs test material sitting right on its thresholds.

**Convex collision.** Unreal's FBX Static Mesh Pipeline documentation names custom collision `UCX_[RenderMeshName]_##` and requires each to be a completely closed convex shape. `RenderMeshName` must be the render mesh's full name, so the hull for `SM_Crate` is `UCX_SM_Crate_00`, not `UCX_Crate_00`: the importer pairs a hull with its render mesh only when the names are identical. The rule checks the name refers to a real mesh and runs `bmesh.ops.convex_hull()` on the vertices: any vertex the hull reports in `geom_interior` lies inside the hull, so the shape is concave. The L-shaped hull had 4.

**Power of two.** `w & (w - 1)` is zero only for powers of two, a classic bit trick. GPUs handle non-power-of-two textures today, but block compression formats and mipmapping behave best with them, and most studio texture budgets assume them.

## 18.4 Running it: report, safe fixes, opt-in fixes

```python
# file: ch18_validate.py
"""Chapter 18: validate the test kit, write a JSON report, apply safe fixes, re-check."""
import json
import bpy
import adv_common as C
import ch18_rules as R

bpy.ops.wm.open_mainfile(filepath=C.work("ch18_assets.blend"))
kit = list(bpy.data.collections["Kit"].objects)
images = R.used_images(kit)

# 1. Check only. The report is what CI stores and what a dashboard reads.
report = R.validate(kit, images)
R.save_report(report, C.work("ch18_report_before.json"))
print("Before:", report["summary"], "| passed:", report["passed"])
for f in report["findings"]:
    flag = f" [{f['fix']}]" if f["fix"] else ""
    print(f"  {f['severity']:7s} {f['item']:15s} {f['rule']:18s} {f['message']}{flag}")

# 2. The JSON for one finding, as a tool downstream sees it.
crate = next(f for f in report["findings"] if f["item"] == "SM_Crate"
             and f["rule"] == "transforms_applied")
print("JSON finding:", json.dumps(crate))

# 3. Safe fixes only, then a fresh check of the fixed scene.
fixed = R.validate(kit, images, fix=True)
after = R.validate(kit, images)
R.save_report(after, C.work("ch18_report_after.json"))
print("Fixed:", [(f["item"], f["rule"]) for f in fixed["findings"] if f["fixed"]])
print("After safe fixes:", after["summary"], "| passed:", after["passed"])
print("Crate scale now:", tuple(round(v, 3) for v in bpy.data.objects["SM_Crate"].scale),
      "| crate size:", tuple(round(v, 2) for v in bpy.data.objects["SM_Crate"].dimensions))

# 4. Opt-in fixes are named explicitly by a person (or a CI flag).
R.validate(kit, images, fix=True, opt_in={"uvs_present", "power_of_two"})
final = R.validate(kit, images)
print("After opt-in fixes:", final["summary"], "| T_Sign_D now",
      tuple(bpy.data.images["T_Sign_D"].size))
print("Still open:", sorted({(f["item"], f["rule"]) for f in final["findings"]
                             if f["severity"] == "ERROR"}))
bpy.ops.wm.save_as_mainfile(filepath=C.work("ch18_fixed.blend"))
```
```text
Before: {'ERROR': 6, 'WARNING': 6, 'INFO': 0, 'fixed': 0} | passed: False
  ERROR   wall_corner     naming             'wall_corner' does not match PREFIX_PascalName
  ERROR   SM_Crate        transforms_applied rotation or scale not applied [SAFE]
  ERROR   SM_Barrel       triangle_budget    9024 triangles, budget 3000
  ERROR   SM_Pipe         uvs_present        no UV map [OPT_IN]
  WARNING SM_Sign         texel_density      245 px/m outside 256-1024
  WARNING SM_Panel        texel_density      4096 px/m outside 256-1024
  WARNING SM_Crate        materials_named    material 'Material.001' should be named M_Something
  WARNING SM_Pipe         ngons              2 n-gon(s): the engine will triangulate them its own way [SAFE]
  WARNING SM_Tank         non_manifold       8 non-manifold edge(s): holes or shared edges
  WARNING SM_Debris       loose_geometry     1 loose vertices, 1 loose edges [SAFE]
  ERROR   UCX_SM_Tank_00  ucx_collision      not convex: 4 vertices inside the hull
  ERROR   T_Sign_D        power_of_two       300x200 is not a power of two [OPT_IN]
JSON finding: {"item": "SM_Crate", "rule": "transforms_applied", "severity": "ERROR", "message": "rotation or scale not applied", "fix": "SAFE", "fixed": false, "scale": [1.5, 1.5, 1.5]}
Fixed: [('SM_Crate', 'transforms_applied'), ('SM_Pipe', 'ngons'), ('SM_Debris', 'loose_geometry')]
After safe fixes: {'ERROR': 5, 'WARNING': 4, 'INFO': 0, 'fixed': 0} | passed: False
Crate scale now: (1.0, 1.0, 1.0) | crate size: (1.5, 1.5, 1.5)
After opt-in fixes: {'ERROR': 3, 'WARNING': 3, 'INFO': 0, 'fixed': 0} | T_Sign_D now (256, 256)
Still open: [('SM_Barrel', 'triangle_budget'), ('UCX_SM_Tank_00', 'ucx_collision'), ('wall_corner', 'naming')]
```

Read the output from top to bottom; it is the story a CI log tells.

1. **Before**: 6 errors and 6 warnings across 8 items. Each line names the item, the rule and the problem, and says when a fix exists.
2. **One finding as JSON**: this is what the report file contains, and what a dashboard or a pull request comment would read.
3. **Safe fixes** repaired three things: the crate's scale (its dimensions are still 1.5 m, now baked into the mesh), the pipe's two 24-sided caps, and the debris' stray vertex and edge.
4. **Opt-in fixes** gave the pipe placeholder UVs and resized the sign texture to 256 by 256.
5. **Still open**: three errors that need a person. The barrel is three times over budget (that is a modeling job, or an LOD decision), the tank's collision hull is concave (split it into convex parts, see Exercise 4 of book one's chapter 5), and `wall_corner` needs a proper name, which no script should guess.

## 18.5 Export profiles for four engines

Each engine wants something slightly different. The profiles live in one dictionary so a lead can review all export settings in one place:

| Profile | Format | Key settings | Collision hulls |
| --- | --- | --- | --- |
| godot | GLB | `export_yup`, `export_apply`, tangents | Renamed `<Name>_00-convcolonly`, so Godot's importer makes a convex collision shape and drops the mesh |
| unity | FBX | `FBX_SCALE_ALL`, forward `-Z`, up `Y`, smoothing by face, no leaf bones | Dropped; Unity colliders are set up in the editor |
| unreal | FBX | `FBX_SCALE_NONE`, smoothing by face (Unreal wants smoothing groups), no leaf bones | Kept as `UCX_<RenderMeshName>_##` in the same file |
| web | GLB | Draco requested, level 6 | Dropped |

The Godot names come from Godot's "Node type customization using name suffixes" page, which lists `-col`, `-convcol`, `-colonly` and `-convcolonly` for collisions; `-convcolonly` creates a convex shape and removes the visual mesh. The exporter renames hulls only for the duration of the export, inside a `try/finally`, so the scene is never left renamed if the export fails.

The FBX axis and scale settings shown are a common starting point, not a universal truth. Unity and Unreal both have import options that change how axes and scale are interpreted, so settle the pair (exporter settings plus importer settings) once with a 1 m test cube and a character, then freeze it in the profile. Section 20.7 has an engine checklist; none of the engine imports were run for this book.

## 18.6 The export manifest and incremental exports

```python
# file: ch18_pipeline.py
"""Chapter 18: export profiles, an export manifest and incremental exports by hash.

Imported by ch18_export.py and ch18_cli.py.
"""
import hashlib
import json
import os
import re
import struct
import bpy

PIPELINE_VERSION = "1.0"     # bump to force a full re-export after changing settings

# One entry per engine. 'collision' says what happens to UCX_ hulls.
PROFILES = {
    "godot": {"format": "GLB", "ext": ".glb", "collision": "godot_suffix",
              "gltf": {"export_yup": True, "export_apply": True, "export_tangents": True}},
    "unity": {"format": "FBX", "ext": ".fbx", "collision": "drop",
              "fbx": {"apply_scale_options": 'FBX_SCALE_ALL', "axis_forward": '-Z',
                      "axis_up": 'Y', "use_mesh_modifiers": True, "mesh_smooth_type": 'FACE',
                      "add_leaf_bones": False, "use_tspace": True}},
    "unreal": {"format": "FBX", "ext": ".fbx", "collision": "keep_ucx",
               "fbx": {"apply_scale_options": 'FBX_SCALE_NONE', "use_mesh_modifiers": True,
                       "mesh_smooth_type": 'FACE', "add_leaf_bones": False,
                       "use_tspace": True}},
    "web": {"format": "GLB", "ext": ".glb", "collision": "drop",
            "gltf": {"export_yup": True, "export_apply": True,
                     "export_draco_mesh_compression_enable": True,
                     "export_draco_mesh_compression_level": 6}},
}


def _floats(seq, attr, n):
    buf = [0.0] * (len(seq) * n)
    seq.foreach_get(attr, buf)
    return struct.pack(f"{len(buf)}f", *buf)


def source_hash(objs, profile):
    """Hash everything that changes the exported file, and nothing else."""
    h = hashlib.sha256()
    h.update(json.dumps([PIPELINE_VERSION, profile, PROFILES[profile],
                         bpy.app.version_string], sort_keys=True).encode())
    for ob in sorted(objs, key=lambda o: o.name):
        me = ob.data
        h.update(ob.name.encode())
        h.update(struct.pack("16f", *[v for row in ob.matrix_world for v in row]))
        h.update(_floats(me.vertices, "co", 3))
        h.update(_floats(me.polygons, "normal", 3))       # cheap proxy for topology
        for layer in me.uv_layers:
            h.update(_floats(layer.data, "uv", 2))
        for m in me.materials:
            h.update((m.name if m else "-").encode())
    return h.hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def glb_extensions(path):
    """extensionsUsed from a .glb's JSON chunk: proves what the exporter really did."""
    with open(path, "rb") as f:
        f.read(12)
        length, _ = struct.unpack("<II", f.read(8))
        return json.loads(f.read(length)).get("extensionsUsed", [])


def asset_groups(collection):
    """{asset name: [render mesh, collision hulls...]} from SM_ and UCX_ names."""
    groups = {}
    for ob in collection.objects:
        if ob.type == 'MESH' and ob.name.startswith("SM_"):
            groups.setdefault(ob.name, []).insert(0, ob)
    for ob in collection.objects:
        if ob.name.startswith("UCX_"):
            base = re.sub(r"_\d+$", "", ob.name[4:])    # UCX_SM_Crate_00 -> SM_Crate
            if base in groups:
                groups[base].append(ob)
    return groups


def _select(objs):
    for o in bpy.context.selected_objects:    # not view_layer.objects: it can be stale
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def export_asset(name, objs, profile, out_dir):
    p = PROFILES[profile]
    render, hulls = objs[0], objs[1:]
    renamed = []
    if p["collision"] == "drop":
        hulls = []
    elif p["collision"] == "godot_suffix":       # Godot: '-convcolonly' makes a convex shape
        for i, h in enumerate(hulls):
            renamed.append((h, h.name))
            h.name = f"{name[3:]}_{i:02d}-convcolonly"
    _select([render, *hulls])
    path = os.path.join(out_dir, profile, name + p["ext"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        if p["format"] == "GLB":
            bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                                      **p["gltf"])
        else:
            bpy.ops.export_scene.fbx(filepath=path, use_selection=True, **p["fbx"])
        exported_names = [h.name for h in hulls]  # as written to the file
    finally:
        for h, old in renamed:                    # never leave the scene renamed
            h.name = old
    return path, exported_names


def textures(ob):
    out = {}
    for m in ob.data.materials:
        for n in (m.node_tree.nodes if m and m.node_tree else []):
            if n.type == 'TEX_IMAGE' and n.image:
                out[n.image.name] = list(n.image.size)
    return out


def run(collection, out_dir, profiles, manifest_path, force=False):
    """Export every asset for every profile, skipping unchanged ones. Returns stats."""
    old = {}
    if os.path.isfile(manifest_path) and not force:
        old = json.load(open(manifest_path))["assets"]
    new, stats = {}, {"exported": 0, "skipped": 0}
    for name, objs in sorted(asset_groups(collection).items()):
        for prof in profiles:
            key = f"{name}:{prof}"
            src = source_hash(objs, prof)
            prev = old.get(key)
            if prev and prev["source_hash"] == src and os.path.isfile(prev["path"]):
                new[key] = prev
                stats["skipped"] += 1
                continue
            path, hulls = export_asset(name, objs, prof, out_dir)
            entry = {"path": path, "profile": prof, "source_hash": src,
                     "file_sha256": file_hash(path), "bytes": os.path.getsize(path),
                     "triangles": sum(len(p.vertices) - 2 for p in objs[0].data.polygons),
                     "collision": hulls, "textures": textures(objs[0])}
            if path.endswith(".glb"):
                entry["gltf_extensions"] = glb_extensions(path)
            new[key] = entry
            stats["exported"] += 1
    with open(manifest_path, "w") as f:
        json.dump({"pipeline": PIPELINE_VERSION, "blender": bpy.app.version_string,
                   "assets": new}, f, indent=2, sort_keys=True)
    return stats, new
```

The manifest is a JSON file next to the exports with one entry per asset and profile:

| Field | Why it is there |
| --- | --- |
| `source_hash` | SHA-256 of everything that changes the output: mesh data, UVs, transforms, material names, the profile's settings, the pipeline and Blender versions |
| `file_sha256`, `bytes` | Proves which file the engine received; size trends catch accidental bloat |
| `triangles`, `textures` | Budget data for reports, without opening the file |
| `collision` | The hull names as written, which differ per engine |
| `gltf_extensions` | What the glTF exporter actually wrote |

**Incremental export** compares the new source hash with the manifest's. If they match and the file exists, the asset is skipped. Hashing is far cheaper than exporting: the hash reads arrays with `foreach_get` (book one, chapter 14), which takes microseconds per mesh. Including the profile settings, `PIPELINE_VERSION` and the Blender version in the hash means changing an exporter setting or upgrading Blender automatically re-exports everything, which is exactly what you want.

```python
# file: ch18_export.py
"""Chapter 18: export the fixed kit to four engine profiles, twice, then after one edit."""
import contextlib
import io
import json
import os
import shutil
import bpy
import adv_common as C
import ch18_pipeline as P

bpy.ops.wm.open_mainfile(filepath=C.work("ch18_fixed.blend"))
kit = bpy.data.collections["Kit"]
for ob in list(kit.objects):           # leave out what validation still fails
    if ob.name in {"wall_corner", "SM_Barrel", "UCX_SM_Tank_00"}:
        bpy.data.objects.remove(ob)
OUT, MANIFEST = C.work("ch18_out"), C.work("ch18_out/manifest.json")
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
profiles = list(P.PROFILES)


def run(label):
    with contextlib.redirect_stdout(io.StringIO()):          # exporters print a lot
        stats, entries = P.run(kit, OUT, profiles, MANIFEST)
    print(f"{label}: {stats}")
    return entries


entries = run("Run 1 (clean folder)")
print("Assets:", sorted(P.asset_groups(kit)))
for key in ("SM_Crate:godot", "SM_Crate:unity", "SM_Crate:unreal", "SM_Crate:web"):
    e = entries[key]
    print(f"  {key:16s} {e['bytes']:6d} B  collision {e['collision']}  "
          f"extensions {e.get('gltf_extensions', '-')}")
run("Run 2 (nothing changed)")

# One artist edit: raise one vertex of the sign. Only its four exports go out again.
bpy.data.objects["SM_Sign"].data.vertices[0].co.z += 0.05
run("Run 3 (SM_Sign edited)")

m = json.load(open(MANIFEST))
crate = m["assets"]["SM_Crate:web"]
print("Manifest entry:", json.dumps({k: crate[k] for k in
      ("profile", "triangles", "textures", "bytes", "gltf_extensions")}))
print("Manifest:", len(m["assets"]), "entries,", os.path.getsize(MANIFEST), "bytes")
web = [e for e in m["assets"].values() if e["profile"] == "web"]
draco = sum("KHR_draco_mesh_compression" in e["gltf_extensions"] for e in web)
print(f"Web profile: {len(web)} files requested Draco, {draco} contain it")
```
```text
Run 1 (clean folder): {'exported': 28, 'skipped': 0}
Assets: ['SM_Crate', 'SM_Debris', 'SM_Panel', 'SM_Pipe', 'SM_Sign', 'SM_Tank', 'SM_Wall_2m']
  SM_Crate:godot    18096 B  collision ['Crate_00-convcolonly']  extensions []
  SM_Crate:unity    19644 B  collision []  extensions -
  SM_Crate:unreal   21820 B  collision ['UCX_SM_Crate_00']  extensions -
  SM_Crate:web      16544 B  collision []  extensions []
Run 2 (nothing changed): {'exported': 0, 'skipped': 28}
Run 3 (SM_Sign edited): {'exported': 4, 'skipped': 24}
Manifest entry: {"profile": "web", "triangles": 12, "textures": {"T_Trim_D": [1024, 1024]}, "bytes": 16544, "gltf_extensions": []}
Manifest: 28 entries, 13421 bytes
Web profile: 7 files requested Draco, 0 contain it
```

The first run exported 7 assets to 4 profiles, 28 files. The second run skipped all 28. After moving one vertex of the sign, only the sign's 4 files were exported again. On a real kit of a few hundred assets this turns a 10 minute export into a few seconds.

The collision column shows the profiles at work: the Godot file contains `Crate_00-convcolonly`, the Unreal file `UCX_SM_Crate_00`, and the Unity and web files no hull.

**The Draco check caught a silent failure.** The web profile asks the glTF exporter for Draco mesh compression. In the `bpy` module from PyPI, the exporter printed *Draco is not available because library could not be found* and *MeshOptimizer is not available*, then wrote an ordinary uncompressed file and returned `FINISHED`. Only reading `extensionsUsed` from the file showed that `KHR_draco_mesh_compression` was missing from all 7 web files. A pipeline must check what it produced, not what it asked for. The full Blender download includes the Draco library; with the `bpy` module, compress in a separate step with a dedicated glTF tool, and keep the manifest check so you know which files are compressed.

## 18.7 One command-line entry point

A build server should not need to know which Python functions to call. One script with subcommands, arguments after `--`, a JSON report and meaningful exit codes is enough:

```python
# file: ch18_cli.py
"""Chapter 18: one command-line entry point for validation and export.

Farm or CI usage (not run here, there is no blender binary):
    blender -b --factory-startup kit.blend --python-exit-code 3 -P ch18_cli.py -- \
        validate --collection Kit --report build/report.json --strict
    blender -b kit.blend -P ch18_cli.py -- export --collection Kit --out build/ --profiles godot web
Exit codes: 0 passed, 1 validation failed, 2 bad arguments, 3 crashed (from --python-exit-code).
"""
import argparse
import contextlib
import io
import os
import bpy
import ch18_pipeline as P
import ch18_rules as R


def parse(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser(prog="ch18_cli.py", exit_on_error=False)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check a collection, write a JSON report")
    v.add_argument("--collection", required=True)
    v.add_argument("--report", default="validation.json")
    v.add_argument("--fix", action="store_true", help="apply SAFE fixes and save the file")
    v.add_argument("--opt-in", nargs="*", default=[], help="rule ids whose fixes may run")
    v.add_argument("--strict", action="store_true", help="warnings fail too")
    e = sub.add_parser("export", help="validate, then export changed assets")
    e.add_argument("--collection", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--profiles", nargs="+", default=["godot"],
                   help="any of: " + ", ".join(sorted(P.PROFILES)))
    e.add_argument("--force", action="store_true", help="ignore the manifest, export all")
    return ap.parse_args(argv)


def main(argv):
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            a = parse(argv)
    except (argparse.ArgumentError, SystemExit) as exc:     # argparse exits on --help too
        msg = err.getvalue().strip().splitlines()
        print("usage error:", msg[-1] if msg else exc)
        return 2
    coll = bpy.data.collections.get(a.collection)
    if coll is None:
        print(f"usage error: no collection {a.collection!r}")
        return 2
    unknown = set(getattr(a, "profiles", [])) - set(P.PROFILES)
    if unknown:
        print(f"usage error: unknown profile(s) {sorted(unknown)}; "
              f"choose from {sorted(P.PROFILES)}")
        return 2
    objs = list(coll.objects)
    imgs = R.used_images(objs)
    if a.cmd == "validate":
        rep = R.validate(objs, imgs, fix=a.fix, opt_in=set(a.opt_in))
        if a.fix and rep["summary"]["fixed"]:
            bpy.ops.wm.save_mainfile()                     # keep the repairs
            rep = R.validate(objs, imgs)
        R.save_report(rep, a.report)
        s = rep["summary"]
        failed = s["ERROR"] or (a.strict and s["WARNING"])
        print(f"validate {a.collection}: {s['ERROR']} errors, {s['WARNING']} warnings "
              f"-> {'FAIL' if failed else 'PASS'} ({os.path.basename(a.report)})")
        return 1 if failed else 0
    rep = R.validate(objs, imgs)
    if not rep["passed"]:
        print(f"export refused: {rep['summary']['ERROR']} validation errors")
        return 1
    with contextlib.redirect_stdout(io.StringIO()):
        stats, _ = P.run(coll, a.out, a.profiles, os.path.join(a.out, "manifest.json"),
                         force=a.force)
    print(f"export {a.collection} {a.profiles}: {stats}")
    return 0


if __name__ == "__main__":
    import adv_common as C
    if "--" in sys.argv:                                   # real command line
        sys.exit(main(sys.argv))
    # With the bpy module, run the commands a CI job would run, from a clean output folder.
    import shutil
    shutil.rmtree(C.work("ch18_cli_out"), ignore_errors=True)
    bpy.ops.wm.open_mainfile(filepath=C.work("ch18_assets.blend"))
    rpt = C.work("ch18_cli_report.json")
    jobs = [["--", "validate", "--collection", "Kit", "--report", rpt],
            ["--", "export", "--collection", "Kit", "--out", C.work("ch18_cli_out")],
            ["--", "validate", "--collection", "Nope"],
            ["--", "export", "--collection", "Kit", "--profiles", "playstation", "--out", "x"],
            ["--", "export", "--collection", "Kit"]]
    for argv in jobs:
        print(f"$ ... {' '.join(argv[1:6])} -> exit {main(argv)}")
    # A clean collection: the three remaining problem assets moved out.
    clean = bpy.data.collections.new("KitClean")
    bpy.context.scene.collection.children.link(clean)
    for ob in bpy.data.collections["Kit"].objects:
        if ob.name not in {"wall_corner", "SM_Barrel", "UCX_SM_Tank_00", "SM_Pipe", "SM_Sign"}:
            clean.objects.link(ob)
    bpy.ops.wm.save_as_mainfile(filepath=C.work("ch18_cli.blend"))
    for argv in (["--", "validate", "--collection", "KitClean", "--report", rpt, "--fix"],
                 ["--", "export", "--collection", "KitClean", "--out", C.work("ch18_cli_out"),
                  "--profiles", "godot", "unreal"]):
        print(f"$ ... {' '.join(argv[1:4])} -> exit {main(argv)}")
```
```text
validate Kit: 6 errors, 6 warnings -> FAIL (ch18_cli_report.json)
$ ... validate --collection Kit --report work/ch18_cli_report.json -> exit 1
export refused: 6 validation errors
$ ... export --collection Kit --out work/ch18_cli_out -> exit 1
usage error: no collection 'Nope'
$ ... validate --collection Nope -> exit 2
usage error: unknown profile(s) ['playstation']; choose from ['godot', 'unity', 'unreal', 'web']
$ ... export --collection Kit --profiles playstation -> exit 2
usage error: ch18_cli.py export: error: the following arguments are required: --out
$ ... export --collection Kit -> exit 2
validate KitClean: 0 errors, 3 warnings -> PASS (ch18_cli_report.json)
$ ... validate --collection KitClean -> exit 0
export KitClean ['godot', 'unreal']: {'exported': 10, 'skipped': 0}
$ ... export --collection KitClean -> exit 0
```

Points to copy:

1. **Exit codes are the interface.** 0 passed, 1 validation failed, 2 bad arguments. With `--python-exit-code 3` on the `blender` command line, an uncaught exception becomes 3. CI distinguishes "the art is wrong" from "the job is misconfigured" from "the tool crashed".
2. **`export` validates first** and refuses on errors, so nobody can export around the checks.
3. **`--fix` saves the file** only when something was fixed, and re-validates the saved state for the report.
4. **Check only what ships.** The first version checked every image in the file and failed the clean collection on a texture it did not use. `used_images()` collects images from the collection's materials only.
5. **Argument errors are messages, not tracebacks.** `argparse` writes errors to stderr and raises `SystemExit`; the script captures the message so the log shows *the following arguments are required: --out* instead of a bare `2`.

## 18.8 Watching folders and wiring CI

**File watching.** Artists want feedback when they save, not when CI runs ten minutes later. Two practical designs:

1. **Inside Blender**: a `save_post` handler (with `@persistent`, chapter 17) runs the validator on the saved file's export collection and reports the summary in the status bar. Keep it under a second, or offer it as a preference.
2. **Outside Blender**: a small service polls an asset folder every few seconds, compares each `.blend` file's size, modification time and (when those change) SHA-256 with a state file, and starts `blender -b file.blend -P ch18_cli.py -- validate ...` for changed files. Polling is portable and good enough for hundreds of files; operating system file events are faster but differ per platform. Exercise 5 builds the change detector.

**CI wiring.** In the repository, the same entry point runs on every push. This workflow was not run for the book:

```yaml
name: asset-pipeline
on: [push, pull_request]
jobs:
  validate-export:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          lfs: true                      # .blend files live in Git LFS (chapter 19)
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install "bpy==5.3.1"
      - name: Validate every kit file
        run: |
          for f in assets/kit/*.blend; do
            python tools/run_blend.py "$f" validate --collection Kit \
              --report "reports/$(basename "$f" .blend).json" || exit 1
          done
      - name: Export changed assets
        run: python tools/run_blend.py assets/kit/outpost_kit.blend export \
               --collection Kit --out build/ --profiles godot unreal web
      - uses: actions/upload-artifact@v7
        if: always()                     # upload reports even when validation fails
        with:
          name: reports
          path: reports/
```

`tools/run_blend.py` is a thin wrapper that opens the file with the `bpy` module and calls `main()` with the remaining arguments, because the `bpy` module has no `blender file.blend -P script.py` command line. Cache `build/manifest.json` between CI runs (or commit it) to get incremental exports in CI too.

## 18.9 Walkthrough: fixing a failed report by hand

The three errors that need a person, fixed in the interface:

1. Open `ch18_fixed.blend`. In the Outliner, double-click `wall_corner` and rename it `SM_Wall_Corner_2m`. Names are part of the engine contract: rename before the asset is first imported, because renaming later breaks references in levels.
2. Select `SM_Barrel`. Add a **Decimate** modifier (**Properties > Modifiers > Add Modifier > Generate > Decimate**) with **Collapse** and a ratio of 0.3, and watch the face count in the status bar (enable **Scene Statistics** by right-clicking the status bar). 9,024 triangles at 0.3 is about 2,700, under the 3,000 budget. For a hero prop, retopologize instead (chapter 6); for a barrel, a lower segment count in the first place is better than decimation.
3. Select `UCX_SM_Tank_00` and press **Tab** for Edit Mode. Select the four vertices of the inner corner and look: they are where the L folds inward. Separate the small box into its own object with **P > Selection**, close both parts with **F** where faces are missing, and name them `UCX_SM_Tank_00` and `UCX_SM_Tank_01`. Two convex hulls replace one concave one.
4. To find n-gons on any mesh by hand: in Edit Mode, face select mode, use **Select > Select All by Trait > Faces by Sides**, set **Number of Vertices** to 4 and **Type** to **Greater Than**. Triangulate the selection with **Face > Triangulate Faces** (**Ctrl+T**).
5. To find holes: **Select > Select All by Trait > Non Manifold** in vertex or edge mode. To delete loose parts: **Mesh > Clean Up > Delete Loose**.
6. Run the validator again. The report should show 0 errors.

## 18.10 Common mistakes

| Mistake | Symptom | Fix |
| --- | --- | --- |
| Validator too strict | Artists ignore or disable it | Use WARNING for judgement calls; reserve ERROR for real breakage |
| Auto-fixing art | Squashed textures, ugly UVs shipped silently | SAFE fixes only by default; OPT_IN for anything that changes the look |
| Trusting the exporter's return value | Uncompressed web files labeled as compressed | Read the output back: extensions, sizes, counts |
| Hash misses an input | Changed asset not re-exported | Include mesh, UVs, transforms, materials, settings, tool and Blender versions |
| Hash includes noise | Everything re-exports every time | Hash data, not file timestamps or `.blend` bytes |
| Checking the whole file | Clean collections fail on unused data | Check what the export will contain |
| Renaming objects for one engine | Scene left with engine-specific names after a crash | Rename inside `try/finally` and restore |
| Float thresholds compared raw | Assets fail exactly at the limit | Round or use a tolerance |
| Shortened hull names (`UCX_Crate_00` for `SM_Crate`) | Unreal does not pair the hull with the mesh | Use the full render mesh name: `UCX_SM_Crate_00` |
| One exit code for everything | CI cannot tell broken art from a broken job | 0 pass, 1 invalid, 2 usage, 3 crash |

## 18.11 Pro tips

- Put the rule `id` in every finding and document each rule on a wiki page named after it; link the page from the report.
- Track the report summary over time. A rising warning count is an early sign of a team cutting corners under pressure.
- Keep budgets in one data file shared by the validator, the add-on panel (chapter 17) and the engine's import scripts.
- Make the validator runnable from inside Blender too (an Outpost Tools button), so artists see the same results CI will.
- Run the slow rules (texel density, convexity) only on changed assets, using the same hashes as the exporter.

## Exercises

1. **A new rule.** Write `OriginAtBase`: kit pieces must have their origin at the bottom center of their bounding box (within 1 cm), so they snap to the grid floor. Make its fix SAFE (move the mesh so the origin lands there without moving the object in the world). Test it on a wall whose origin is at its center.
2. **A project policy.** Load a JSON policy such as `{"texel_density": "ERROR", "ngons": "OFF", "budgets": {"SM": 5000}}` that changes severities, disables rules and overrides budgets per project. Run the broken kit with and without it and print both summaries.
3. **Release notes from manifests.** Write a function that compares two manifests and prints added, removed and changed assets, with the byte difference for each changed file. Use the manifests from runs 2 and 3 of section 18.6.
4. **CI for changed files only.** Write the GitHub Actions steps that validate only the `.blend` files changed in a pull request (hint: `git diff --name-only` against the base branch), post the report as an artifact, and fail on errors. Explain how you would handle a deleted file.
5. **A change detector.** Write `changed_files(folder, state_path)` that returns the `.blend` files that are new or changed since the last call, using size and modification time as a fast check and SHA-256 only when those differ, and saves its state as JSON. Demonstrate it with three files: first call, no change, one file rewritten with identical bytes (touch), one file with new content.
