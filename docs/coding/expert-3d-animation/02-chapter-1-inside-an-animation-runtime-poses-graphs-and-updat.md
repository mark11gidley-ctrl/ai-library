# Chapter 1. Inside an animation runtime: poses, graphs and update order


Every game engine that plays character animation contains the same few parts, whatever names they go by: a way to store a pose, a graph of nodes that produce and combine poses, a schedule that decides which characters update when, and a final pass that turns local bone transforms into the matrices the skinning shader needs. Animators meet these parts as Unreal Engine’s Animation Blueprints, Unity’s Animator Controller and Playables, or Godot’s AnimationTree. This chapter opens them up, builds a small one, and shows the three ideas that decide its cost: pruning, update order and level of detail.

## What a pose is

A **pose** is one transform per bone. Runtimes almost always store it in **local space**, relative to the bone’s parent, because blending happens there: blending two local rotations of an elbow gives a sensible elbow, while blending two world-space elbow orientations drags in whatever the shoulders were doing. A local transform is usually a rotation quaternion, a translation and a scale, stored in separate arrays (structure of arrays) so the blending code can run over all bones at once with vector instructions.

Three other spaces matter:

| Space | Relative to | Used for |
| --- | --- | --- |
| Local (parent) space | The bone’s parent | Sampling clips, blending, additive layers |
| Component (model, mesh) space | The character’s root | IK, look-at, foot placement, physics hand-off, mesh-space additives |
| World space | The scene | Collision queries, attachments to other objects, camera work |

Converting local to component space means walking the hierarchy from the root down and multiplying each bone’s local transform by its parent’s component transform. Engines store bones in **parent-first order** (every parent before its children), so this is one linear pass over an array with no recursion, and nodes that need component space (IK, for example) convert, work and convert back.

## The pose graph

A **pose graph** (also called an animation graph or blend tree) is a tree of nodes, each of which outputs a pose. Leaves sample clips. Interior nodes blend, layer, add, mask or modify. The root’s output is the final local pose. Most engines also wrap this tree in **state machines**, whose states each contain a sub-graph and whose transitions blend between them.

The listing builds a 13-bone character’s graph out of four kinds of node: a clip, a two-way blend driven by a parameter, a layered blend that applies a second pose only to a bone mask (the upper body), and the hierarchy pass. Each clip counts how many times it is sampled, because sampling compressed clip data is usually the most expensive step in the whole graph.

```python
# c01_pose_graph.py (abridged: clip functions and the timing loop are omitted)
class Blend:                                      # weight parameter read from ctx
    def __init__(self, a, b, param): self.a, self.b, self.param = a, b, param
    def eval(self, t, ctx):
        w = ctx[self.param]
        if w <= 0.0: return self.a.eval(t, ctx)     # prune: never evaluate a dead branch
        if w >= 1.0: return self.b.eval(t, ctx)
        return (1 - w) * self.a.eval(t, ctx) + w * self.b.eval(t, ctx)

class LayeredBlend:                               # layer b over a on masked bones only
    def __init__(self, a, b, mask, param): self.a, self.b, self.mask, self.param = a, b, mask, param
    def eval(self, t, ctx):
        base = self.a.eval(t, ctx)
        w = ctx[self.param]
        if w <= 0.0: return base
        layer = self.b.eval(t, ctx)
        m = np.array([w if i in self.mask else 0.0 for i in range(N)])
        return base * (1 - m) + layer * m

def model_space(local):
    """Accumulate local angles down the hierarchy (parents before children)."""
    out = np.zeros(N)
    for i, p in enumerate(PARENT):               # bones are stored in parent-first order
        out[i] = local[i] + (out[p] if p >= 0 else 0.0)
    return out

graph = LayeredBlend(Blend(idle, Blend(walk, run, "run"), "moving"), wave, UPPER, "wave")
```

To keep the listing short, each bone has one rotation angle instead of a quaternion, so “accumulating” is addition; a real runtime multiplies transforms at the same place. The output shows how many clip samples one frame costs for four sets of parameters, then what update-rate level of detail does to the cost per character.

Output (run):

```text
ctx (moving, run, wave)        samples per frame
  0.0, 0.0, 0.0                       1
  1.0, 0.0, 0.0                       1
  1.0, 0.5, 0.0                       2
  0.5, 0.5, 1.0                       4

LOD  distance  evaluate every  graph evals/s  cost per char (us)
  0   < 10 m    1 frame(s)         60.0           16.2
  1   10-30 m   2 frame(s)         30.0            8.1
  2   30-60 m   4 frame(s)         15.0            4.0
  3   > 60 m    8 frame(s)          7.5            2.0
```

## Pruning: the first optimisation

The first table is the most important result in this chapter. Standing idle costs one clip sample, because the blend nodes see weights of exactly 0 or 1 and evaluate only one branch. Walking blended halfway into a run costs two. Moving halfway between idle and the locomotion blend while waving costs four. A graph with fifty clips in it may sample only two or three on a typical frame, and that is only true if every blend node prunes.

This has a direct consequence for animators and technical animators who build graphs: **weights that hover near zero are expensive**. A blend weight of 0.001, left over from a smoothing filter that never quite reaches zero, keeps a whole branch alive at full cost and contributes nothing visible. Good graphs snap weights to 0 and 1 below a small threshold, and good profiling tools show which branches were evaluated on each frame. Unreal Engine’s Animation Insights and Unity’s Profiler with the animation modules both show this; Godot’s AnimationTree debugger shows the active state and the blend amounts.

## Update and evaluate

Production runtimes split each character’s frame into two phases:

1. **Update**, on the game thread: read gameplay state (speed, aim direction, whether the character is crouching), advance clip times, decide state-machine transitions, fire events and notifies, and compute the blend weights. This phase touches game objects, so it is hard to run in parallel.
2. **Evaluate**, which can run on worker threads: sample the clips, blend the poses, run IK and other pose modifiers, compute component-space transforms and skinning matrices. This phase only reads the decisions update made, so many characters can evaluate at once.

The split explains several rules that seem arbitrary until you know it. Graph logic that reads gameplay objects belongs in update, not in pose nodes. Notifies (footstep sounds, hand-off events) are fired during update from clip time, so they arrive before the pose that shows them is evaluated. And **thread-safe** graph functions, which Unreal Engine asks for explicitly, are ones that can run in the evaluate phase because they do not touch the game world.

## Update order and dependencies

Characters do not move alone. A rider is attached to a horse; a weapon is held by a hand; a camera follows a head; a second character’s hand is placed on the first character’s shoulder. Each attachment is a dependency: the child cannot be evaluated until the parent’s pose for this frame exists. Engines handle this with **tick groups** or explicit prerequisites. Get the order wrong and the attached object lags one frame behind, which shows as a rider who wobbles on the saddle or a sword that trails the hand at speed, a bug that is invisible in slow motion and obvious at full speed.

The rule of thumb: physics and movement first, then the characters others depend on, then the characters and objects that depend on them, then cameras, then anything that reads final bone positions (effects, sound emitters, decals).

## Level of detail for animation

The second table shows **update-rate level of detail** (URO in Unreal Engine terms; Unity and Godot have equivalent settings). A character far from the camera evaluates its graph every second, fourth or eighth frame and interpolates in between. The cost per character falls in proportion. Other animation LOD tools stack on top:

| Technique | What it saves | What to watch |
| --- | --- | --- |
| Update rate (evaluate every n frames) | Graph evaluation | Fast actions look stepped; keep it off for anything the player is fighting |
| Bone LOD (drop fingers, face, twist bones) | Sampling, blending, skinning | Hands that suddenly stop gripping when the LOD changes |
| Skip IK and physics at distance | Pose modifiers, often the most expensive nodes | Feet sinking into slopes far away, which is usually acceptable |
| Simplified graph (a separate cheap graph for crowds) | Everything | Pops when switching; switch only off screen or across a distance band |
| Pre-baked animation on the GPU | All CPU animation work | Covered in Chapter 9 |

The budgets these trade against are tight. A game running at 60 frames per second has about 16.7 ms per frame for everything; animation for all characters might get one or two milliseconds of that across several threads. That is why a single character’s full graph is measured in microseconds.

## Determinism

Multiplayer games and replay systems often need animation to be **deterministic**: the same inputs give the same pose on every machine. Floating-point differences between processors, unordered parallel reductions and random variations seeded differently all break it. Where gameplay depends on animation (a hitbox on a sword swing, a root-motion attack that moves the character), teams either make that part deterministic or make gameplay depend on simpler data, such as the clip’s root curve and named events, rather than on the evaluated pose.

## Exercises

1. **Hidden cost.** Change the context to moving = 1, run = 0.001, wave = 0.002 and count the samples. Propose a rule for snapping weights and show the count it gives.
2. **A fourth layer.** Add an additive “breathing” clip on the chest and head only. Where in the graph does it go, and does it change the pruning behaviour?
3. **Order.** A character carries a lantern whose light flickers with the hand’s motion, and a camera frames the character’s face. List the update order for the character, the lantern, the light and the camera, and explain what the player sees if the camera updates before the character.
