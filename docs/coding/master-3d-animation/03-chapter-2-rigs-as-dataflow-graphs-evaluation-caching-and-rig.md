# Chapter 2. Rigs as dataflow graphs: evaluation, caching and rig performance


An animator judges a rig first by whether it poses well and second, and almost as much, by whether it plays back in real time. A rig that runs at 8 frames per second with the character's face on cannot be animated well, because timing is judged by watching. Rig speed is a design property, not an accident, and it follows from one fact: every rig in every package is a **dataflow graph**. Controls feed constraints, constraints feed bones, bones feed deformers, deformers feed the mesh. Blender calls it the dependency graph (depsgraph); Maya calls it the dependency graph and can evaluate it in parallel; Houdini makes it the user interface.

This chapter builds a small graph evaluator to show the three ideas that decide a rig's cost: **dirty propagation**, which decides how much is recomputed when one control moves; the **critical path**, which decides how much parallel hardware can help; and the cost of individual nodes, measured on Blender's drivers.

## Dirty propagation and pull evaluation

Each node caches its last output. When an animator changes a control, the graph marks that node and everything downstream of it **dirty**. When the viewport needs the mesh, it **pulls**: a node recomputes only if it is dirty, after pulling its own inputs. Nothing upstream of the change and nothing off its path is touched.

```python
"""c02_graph.py: a rig as a dataflow graph with dirty propagation and levels."""
import random
from collections import defaultdict


class Graph:
    def __init__(self):
        self.inputs = defaultdict(list)    # node -> nodes it reads
        self.outputs = defaultdict(list)   # node -> nodes that read it
        self.cache, self.dirty, self.evals = {}, set(), 0

    def add(self, node, *ins):
        self.inputs[node] = list(ins)
        for i in ins:
            self.outputs[i].append(node)
        self.dirty.add(node)

    def touch(self, node):
        """An animator changed `node`: mark it and everything downstream dirty."""
        stack = [node]
        while stack:
            n = stack.pop()
            if n not in self.dirty:
                self.dirty.add(n); stack.extend(self.outputs[n])
        self.dirty.add(node)

    def pull(self, node):
        if node in self.dirty or node not in self.cache:
            vals = [self.pull(i) for i in self.inputs[node]]
            self.cache[node] = hash((node, *vals)) & 0xFFFF
            self.dirty.discard(node); self.evals += 1
        return self.cache[node]

    def levels(self):
        depth = {}
        def d(n):
            if n not in depth:
                depth[n] = 1 + max((d(i) for i in self.inputs[n]), default=-1)
            return depth[n]
        for n in list(self.inputs):
            d(n)
        return depth


# A body rig: root -> spine chain -> neck/head and two arms, two legs, a face.
g = Graph()
g.add("root")
prev = "root"
for i in range(4):
    g.add(f"spine{i}", prev); prev = f"spine{i}"
g.add("neck", "spine3"); g.add("head", "neck")
for side in "LR":
    g.add(f"clav{side}", "spine3"); g.add(f"arm_ctl{side}")
    g.add(f"armIK{side}", f"clav{side}", f"arm_ctl{side}")
    for f in range(5):
        g.add(f"finger{f}{side}", f"armIK{side}")
    g.add(f"leg_ctl{side}")
    g.add(f"legIK{side}", "root", f"leg_ctl{side}")
for k in range(60):                                  # 60 face controls feed shapes
    g.add(f"face{k}", "head")
deformers = ["skin_body", "skin_face", "corrective"]
g.add("skin_body", *[n for n in list(g.inputs) if not n.startswith("face")])
g.add("skin_face", *[f"face{k}" for k in range(60)])
g.add("corrective", "armIKL", "armIKR", "spine3")
g.add("mesh", *deformers)

g.pull("mesh"); full = g.evals
print(f"nodes: {len(g.inputs)}, full evaluation: {full} node evaluations")
for ctl in ("arm_ctlL", "face7", "root"):
    g.evals = 0; g.touch(ctl); g.pull("mesh")
    print(f"drag {ctl:9s}: {g.evals:3d} evaluations ({100 * g.evals / full:4.1f}% of full)")

depth = g.levels()
width = defaultdict(int)
for n, dlev in depth.items():
    width[dlev] += 1
crit = max(depth.values()) + 1
print(f"critical path: {crit} levels; widest level: {max(width.values())} nodes")
for threads in (1, 4, 8):
    steps = sum(-(-w // threads) for w in width.values())
    print(f"{threads} threads: {steps} steps, ideal speed-up {full / steps:.2f}x")
```
```text
nodes: 91, full evaluation: 91 node evaluations
drag arm_ctlL :  10 evaluations (11.0% of full)
drag face7    :   3 evaluations ( 3.3% of full)
drag root     :  87 evaluations (95.6% of full)
critical path: 10 levels; widest level: 71 nodes
1 threads: 91 steps, ideal speed-up 1.00x
4 threads: 28 steps, ideal speed-up 3.25x
8 threads: 18 steps, ideal speed-up 5.06x
```

The toy body rig has 91 nodes. Dragging the left arm control recomputes 10 of them, 11% of the rig: the arm's IK, five fingers, the corrective node, the body skin and the mesh. Dragging a face control recomputes three. Dragging the root recomputes almost everything, because everything hangs from the root. Three practical rules follow.

1. **Keep the face off the body's path.** In the toy rig the 60 face controls depend only on the head, and the face skin is a separate deformer, so posing the face never re-skins the body. Rigs that route face controls through a body-wide deformer, or that put a whole-body corrective after a face blend, throw this away.
2. **Avoid wide fan-in nodes.** The body skin reads 28 inputs, so almost any change dirties it. That is unavoidable for skinning, but a custom node that reads "all controls" for convenience makes every edit a full evaluation.
3. **Animators feel the edit path, not the playback path.** During playback every animated control changes every frame, so caching helps little; during posing, caching is everything. Profile both.

## The critical path and parallel evaluation

Nodes whose inputs are all ready can run at the same time. The graph's **levels** (depth from the roots) give an upper bound on what parallel hardware can do: no evaluation can finish in fewer steps than the longest chain of dependencies, the **critical path**. The toy rig's critical path is 10 levels and its widest level 71 nodes, so four threads could give at most 3.25× and eight threads 5.06×. A rig built as one long chain (a spine of 20 constraint-driven bones, each depending on the last) has a critical path as long as the chain and gains nothing from more cores, however many the machine has. When a rig feels slow on a fast machine, look for long serial chains first: a spline-IK spine followed by a twist chain followed by a stretch chain is three serial chains in a row.

## What a driver costs

Drivers are the glue of rigs: a jaw control that opens a shape key, a forearm twist bone that follows the wrist. Blender's manual describes a **Simple Expressions** subset of Python that Blender evaluates directly, without the Python interpreter: arithmetic, comparisons, the ternary operator, `min`, `max`, trigonometric and exponential functions, `lerp`, `clamp`, `smoothstep` and the `frame` global. Anything else runs through Python, and Blender shows a "Slow Python expression" warning. The listing measures the difference on 200 drivers that compute the same thing.

```python
"""c02_blender_drivers.py: what a driver costs per frame in Blender.

200 empties each get a Z-location driver reading one control. The same
maths is written three ways: a simple expression Blender evaluates without
Python, the same expression forced through Python by a function call, and
a Copy Location constraint plus nothing to compute.
"""
import time
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ctl = bpy.data.objects.new("Ctl", None)
scene.collection.objects.link(ctl)
ctl.animation_data_create()
act = bpy.data.actions.new("CtlAction")
ctl.animation_data.action = act
ctl.location = (0, 0, 0); ctl.keyframe_insert("location", index=2, frame=1)
ctl.location = (0, 0, 2); ctl.keyframe_insert("location", index=2, frame=100)
bpy.app.driver_namespace["lerp_scale"] = lambda v, k: v * k


def build(kind, n=200):
    objs = []
    for i in range(n):
        o = bpy.data.objects.new(f"{kind}{i}", None)
        scene.collection.objects.link(o)
        if kind == "constraint":
            c = o.constraints.new('COPY_LOCATION'); c.target = ctl
        else:
            fc = o.driver_add("location", 2)
            d = fc.driver
            d.type = 'SCRIPTED'
            v = d.variables.new(); v.name = "z"
            v.targets[0].id = ctl; v.targets[0].data_path = "location.z"
            d.expression = "z * 0.5 + 0.1" if kind == "simple" else "lerp_scale(z, 0.5) + 0.1"
        objs.append(o)
    return objs


def time_frames(frames=100):
    t0 = time.perf_counter()
    for f in range(1, frames + 1):
        scene.frame_set(f)
    return (time.perf_counter() - t0) / frames * 1000


base = time_frames()
print(f"empty scene: {base:.3f} ms per frame")
for kind in ("simple", "python", "constraint"):
    objs = build(kind)
    ms = time_frames()
    o = objs[0]
    simple = getattr(o.animation_data.drivers[0].driver, "is_simple_expression", None) if kind != "constraint" else None
    print(f"{kind:10s}: {ms:.3f} ms per frame, last value z={o.matrix_world.translation.z:.3f}"
          + (f", simple expression: {simple}" if simple is not None else ""))
    for o in objs:
        bpy.data.objects.remove(o)
```
```text
empty scene: 0.014 ms per frame
simple    : 0.770 ms per frame, last value z=1.100, simple expression: True
python    : 11.183 ms per frame, last value z=1.100, simple expression: False
constraint: 0.530 ms per frame, last value z=2.000
```

All three versions produce the same value. The simple expression costs 0.77 ms per frame for 200 drivers. The same maths routed through a one-line Python function costs 11.2 ms, about 14.5 times as much; that alone would drop a 30 frames per second rig to below 25. A Copy Location constraint doing comparable work costs 0.53 ms. The `is_simple_expression` property on the driver tells you which path Blender chose, so a rig validation script can list every slow driver in a file. The manual also notes that simple expressions run even when Python script execution is disabled, which matters when you open rigs from someone you do not know.

## Measuring a real rig

The same headless pattern measures any production rig:

1. Open the file with the `bpy` module or `blender --background`.
2. Time `scene.frame_set()` over the shot's frame range, several times, discarding the first pass (it fills caches).
3. Turn off one deformer or one group of constraints at a time and time again. The difference is that part's cost.
4. Keep the numbers in the rig's test suite (*Expert*, Chapter 14) so a change that makes the rig 20% slower fails review.

Interactive profilers, such as Maya's Profiler, show the same information node by node. The headless measurement is still the one to trust for regression tests, because it runs on every change.

## In production

- Prefer constraints and simple-expression drivers. Keep Python drivers for the few places that need them.
- Split deformers so independent regions (face, hands, body) are separate nodes with separate inputs.
- Shorten serial chains; where a chain is long by nature (a spline spine), make sure nothing else waits on it unnecessarily.
- Cache heavy deformers that do not need to be interactive (cloth, muscles) and let animators work on a proxy (*Advanced*, Chapter 14).
- Measure before optimising. A rig's cost is usually concentrated in two or three nodes.

## Exercises

1. **Dirty sets.** In the toy rig, which nodes are recomputed when `arm_ctlL` and `face7` are both changed before one pull? Is the count the sum of the two separate counts? Why or why not?
2. **Critical path of a chain.** A rig has a 12-bone spine where each bone's constraint reads the bone before it, plus 40 independent face nodes hanging from the last spine bone. What is the best possible speed-up on 8 threads, using the level argument in this chapter?
3. **Simple or not.** Which of these driver expressions are in Blender's simple subset: `clamp(var * 2, 0, 1)`, `var ** 2`, `sin(frame / 10) * 0.2`, `max(a, b) if c > 0 else 0`, `math.sin(var)`?
4. **A budget.** A character must evaluate in 8 ms for 120 frames per second playback of a two-character scene on one machine. Using the driver timings above, how many Python drivers could the rig afford if nothing else cost anything? What does that tell you?

# Part II. Deformation from first principles
