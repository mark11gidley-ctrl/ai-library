# Chapter 5. Procedural locomotion from first principles


Some characters cannot be captured and are too varied to key: a spider robot that has to walk over any rock in an open world, a creature with a different number of legs in every level, a mech whose legs the player builds. For these, games generate locomotion procedurally. The feet are planned and placed by code, and the body follows the feet. The second book showed gait diagrams (Chapter 2) and runtime foot placement for clips (Chapter 10). This chapter builds a complete procedural walker from nothing: gait timing, step planning, swing arcs, a body that rides on its feet, and an IK rig baked in Blender.

## The four parts of a procedural walker

1. **A gait clock** gives each leg a phase. Its **duty factor** says what fraction of the cycle the foot is on the ground, and **phase offsets** between legs give the gait (Chapter 2 of the second book).
2. **A step planner** decides where each foot will land when it lifts off. The usual target is where the foot’s rest position under the hip will be when the foot lands, plus half a stance of travel, so the foot lands ahead of the hip and finishes its stance behind it, exactly like a real step.
3. **A swing trajectory** moves the foot from lift-off to landing along an arc, with an eased start and end.
4. **A body solver** places the body from where the feet are, not the other way round: height from the planted feet, pitch and roll from the plane they define, and small extra motions (bob, sway, lean into turns) on top.

Most procedural locomotion bugs come from breaking that order: a body that follows a script while the feet try to keep up looks like a puppet dragged across the ground.

## A walking hexapod

The listing walks a six-legged robot along a curving path over bumpy ground for eight seconds. It uses an alternating tripod gait (three legs swing while the other three stand) with a duty factor of 0.5, a one-second cycle and a speed of 0.5 m/s, so each stride is 0.5 m.

```python
# c05_proc_gait.py (core of generate(); path, terrain and setup omitted)
for f in range(n):
    t = f / FPS
    for leg in REST:
        ph = (t / PERIOD + OFFSET[leg]) % 1.0
        if ph < DUTY:                              # stance: the foot does not move
            feet[leg][f] = swing_to[leg]; planted[leg][f] = True
            swinging[leg] = False
            continue
        u = (ph - DUTY) / (1 - DUTY)               # 0..1 through the swing
        if not swinging[leg]:
            # Lift-off: plan the landing. Aim at where the rest position will be when
            # the foot lands, plus half a stance of travel, so it lands ahead of the hip.
            t_land = t + (1 - u) * PERIOD * (1 - DUTY)
            _, _, vel = body_path(t_land)
            tgt = rest_world(leg, t_land) + vel * PERIOD * DUTY / 2
            swing_from[leg] = swing_to[leg].copy()
            swing_to[leg] = np.array([*tgt, ground(*tgt)])
            swinging[leg] = True
        a, b, s = swing_from[leg], swing_to[leg], smoothstep(u)
        pos = a + (b - a) * s
        pos[2] += LIFT * math.sin(math.pi * u)     # arc over the straight line
        feet[leg][f] = pos
# Body: height, pitch and roll from a plane through the planted feet.
```

Output (run):

```text
frames 241, landings 48, fewest feet planted at once 3
largest frame-to-frame slide of a planted foot: 0.0 mm
largest distance of a foot from its rest point: 0.276 m
first two seconds:
  t (s)   body z   pitch  roll   L1 z    L1 planted
  0.00   0.220   11.2   -0.7   0.056   True
  0.17   0.238   11.2   -0.7   0.056   True
  0.33   0.255   11.2   -0.7   0.056   True
  0.50   0.272    9.8   -0.1   0.056   False
  0.67   0.287    9.8   -0.0   0.153   False
  0.83   0.303    9.8    0.0   0.205   False
  1.00   0.318    8.9   -0.5   0.163   True
  1.17   0.332    8.9   -0.4   0.163   True
  1.33   0.345    8.9   -0.4   0.163   True
  1.50   0.359    5.4    1.4   0.163   False
  1.67   0.367    5.3    1.5   0.240   False
  1.83   0.375    5.3    1.5   0.254   False
  2.00   0.383    3.5    0.5   0.192   True
```

The statistics are the acceptance tests every procedural walker should print. A planted foot never moves (0.0 mm of slide), which is the whole point: the feet are fixed in the world and the body travels over them. At least three feet are always down, so the robot is statically stable throughout. No foot strays more than 0.276 m from its rest point under the hip; the largest values come from the very first steps, which start from feet placed at rest rather than ahead, and that maximum is what sets how long the legs must be. The table shows left front foot L1 standing for half a second, then swinging up 8 cm above the line between its old and new footholds and landing 0.1 m higher, because the ground rises ahead.

The body climbs smoothly as the ground rises, but its pitch and roll change in small jumps (11.2 to 9.8 degrees at 0.5 s, 8.9 to 5.4 at 1.5 s), because the plane is fitted to a different tripod after each swap. On a robot that reads as a mechanical shudder, which can be the right character; on a creature it should be smoothed with the second book’s f, ζ, r follower, which is the first exercise.

## Putting it on a rig

The generator produces only points: foot positions and a body transform. The Blender listing builds a six-legged armature with a thigh and a shin per leg, puts an IK constraint on each shin aimed at an empty, keys the body and the six empties for all 241 frames, then evaluates every frame and measures how far each foot bone ends from its target.

```python
# c05_blender_hexapod.py (abridged: armature building omitted)
for leg in REST:
    e = bpy.data.objects.new("foot_" + leg, None)
    scene.collection.objects.link(e)
    c = rig.pose.bones["shin_" + leg].constraints.new("IK")
    c.target, c.chain_count = e, 2

rig.rotation_mode = "XYZ"
for f in range(len(body)):
    _, h, _ = body_path(f / FPS)
    rig.location = body[f]
    rig.rotation_euler = (tilt[f, 1], -tilt[f, 0], h)          # roll, -pitch, heading
    rig.keyframe_insert("location", frame=f + 1)
    rig.keyframe_insert("rotation_euler", frame=f + 1)
    for leg, e in targets.items():
        e.location = feet[leg][f]
        e.keyframe_insert("location", frame=f + 1)
```

Output (run in `bpy` 5.3.1):

```text
keyed 241 frames on the body and six foot targets
leg lengths (thigh, shin): (0.205, 0.349) m
frames x legs where a target was out of reach: 0
largest foot-to-target error after IK: 0.01 mm at frame 18, leg L3
saved hexapod.blend
```

Every target was within reach of its leg on every frame and the IK solver put every foot within a hundredth of a millimetre of it. The saved file plays in Blender like a keyed animation, so an animator can now refine it: add anticipation before a swing, an overshoot at landing, a hesitation before a big step. This is the most productive way to use procedural motion in film and cinematics: generate the hard part (hundreds of correct footfalls on uneven ground) and keep the animator in charge of the performance. In a game, the same generator runs every frame instead of being baked, with the engine’s IK nodes (Unreal Engine’s Control Rig, Unity’s Animation Rigging two-bone IK constraint, Godot’s skeleton modifiers) doing the last step.

## Making it alive

A walker that only satisfies these constraints looks like a machine, which is right for a machine. For a creature, layer these on top:

| Layer | How | Effect |
| --- | --- | --- |
| Body bob and sway | Add a small vertical and sideways offset in phase with the steps | Weight transfer; the body visibly rides on each push |
| Lean | Tilt the body toward the acceleration and into turns | Momentum and intent |
| Step timing variation | Jitter each leg’s phase and stride slightly; never let two legs move identically | Organic irregularity |
| Swing shape per leg | Higher lifts on front legs, a forward flick at the end of the swing | Character; insects and crabs move very differently |
| Reactions | Shorten the stride and lower the body on steep or unstable ground; stop and probe before a gap | Intelligence |
| Head and antennae | Look ahead along the path, then at points of interest | The creature appears to think about where it is going |

## Step planning that copes with the world

The planner above assumes the ground is everywhere walkable. Real levels have gaps, walls and edges. Production planners add:

- **Foothold search.** Cast rays down around the ideal target and pick the nearest acceptable point (flat enough, not a moving object, not too far below), scoring candidates by distance from the ideal and by surface quality.
- **Reach and overstretch limits.** If no foothold is within reach, take a shorter step, hold the foot until the body is closer, or change gait.
- **Emergency steps.** If the body has moved so far that a planted foot is about to exceed its reach (the character was pushed, or the path turned sharply), let that foot step immediately, out of turn. This one rule fixes most of the broken poses that procedural walkers produce when gameplay moves them unexpectedly.
- **Gait switching.** Switch from a tripod to a wave gait (one leg at a time) on dangerous ground or at low speed, because it keeps five feet down instead of three.

David Rosen’s GDC 2014 Animation Bootcamp talk “An Indie Approach to Procedural Animation”, about the game *Overgrowth*, is a widely watched demonstration of how far a small number of hand-made key poses combined with procedural interpolation and physics can go; it complements the purely generated approach here.

## When procedural is the wrong choice

Procedural locomotion is excellent at being correct and poor at being specific. A captured or hand-keyed human walk carries personality that a generator cannot invent. The best results usually come from hybrids: authored cycles for the body’s rhythm and character, with procedural foot planting, terrain adaptation and step planning applied on top, which is exactly what the semi-procedural locomotion work cited in Chapter 2 did with captured human steps.

## Exercises

1. **Smooth the shudder.** Pass the body’s pitch and roll through the second book’s `SecondOrder` follower (f = 2 Hz, ζ = 1, r = 0) and report the largest frame-to-frame change in pitch before and after.
2. **Wave gait.** Change the phase offsets to a wave gait (L3, L2, L1, R3, R2, R1 at sixths of the cycle) with a duty factor of 5/6, and report the fewest feet planted at once and the largest distance of a foot from its rest point at the same speed. What has to change in the legs?
3. **Emergency step.** Add a sideways shove at t = 4 s (the path jumps 0.2 m to the left over two frames) and an emergency-step rule: any planted foot more than 0.3 m from its rest point lifts at once. Count how many emergency steps happen.
