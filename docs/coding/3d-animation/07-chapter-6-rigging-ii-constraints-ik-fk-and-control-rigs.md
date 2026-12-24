# Chapter 6. Rigging II: constraints, IK/FK and control rigs


The deform skeleton from chapter 5 is not what animators touch; they pose a **control rig**, a layer of custom-shaped controls and constraints that drives the deform bones and makes common tasks fast. A good control rig lets an animator plant a foot, swing an arm in an arc, or roll a heel onto the toes with one control instead of five. This chapter explains the parts, so you can choose and judge rigs even if you never build one.

## Constraints

A **constraint** makes a bone or object follow a rule instead of (or on top of) its own keys. The ones animators meet most often:

| Constraint | What it does | Typical use |
| --- | --- | --- |
| Copy Location, Rotation, Scale, Transforms | Matches another bone or object | Driving deform bones from controls |
| Child Of | Parents something to a target that can be switched on and off over time | A character picking up and putting down a prop |
| Damped Track, Locked Track, Track To | Points an axis at a target | Eyes looking at a target, mechanical pistons |
| Inverse Kinematics (IK) | Solves a chain so its end reaches a target | Legs, arms, tails |
| Spline IK | Fits a chain along a curve | Spines, tails, tentacles, ropes |
| Stretch To | Stretches a bone to reach a target | Squash and stretch, pistons |
| Limit Location, Rotation, Scale, Distance | Keeps values inside a range | Stopping knees bending backwards |
| Armature | Blends a bone between several parents by weight | Multi-parent space switching |

Constraints have an **influence** slider (0 to 1) that can be keyed, so a constraint can fade in and out over time.

## Forward and inverse kinematics

**Forward kinematics (FK)** means rotating each bone of a chain yourself, from the root outward: shoulder, then elbow, then wrist. The hand ends up wherever the rotations put it. FK makes natural arcs easily, because rotating a joint always moves its children on an arc.

**Inverse kinematics (IK)** means placing a target for the end of the chain (the hand or foot), and letting a solver work out the joint angles. The end stays exactly where you put it, even when the body moves.

| Situation | Use | Why |
| --- | --- | --- |
| Feet on the ground during walks, runs, jumps | IK | Planted feet must not slide when the hips move |
| Hands on a table, wall, weapon or another character | IK | The contact must stay fixed |
| Free-swinging arms in a walk, gestures, throws | FK | Natural arcs and follow-through |
| Tails, hair, chains | FK, or Spline IK | Overlapping, wave-like motion |

Most character rigs give arms and legs both systems, with an **IK/FK switch** (a slider or property) that chooses which one drives the deform bones, and **snapping** tools that match one to the other so you can switch mid-shot without a pop.

## Pole targets

A two-bone IK chain (thigh and shin) has a free axis: the knee can point in any direction around the hip-to-ankle line. A **pole target** is a control that the knee or elbow points towards. The script below builds a two-bone leg with an IK target and a pole, then moves them. It was run with `bpy` 5.3.1.

```python
import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)

arm = bpy.data.armatures.new("LegRig")
rig = bpy.data.objects.new("LegRig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
thigh = arm.edit_bones.new("thigh.L");  thigh.head = (0, 0, 1.0);  thigh.tail = (0, -0.02, 0.5)
shin = arm.edit_bones.new("shin.L");    shin.head = thigh.tail;    shin.tail = (0, 0, 0.05)
shin.parent = thigh; shin.use_connect = True
# Controls are not parented to the leg, so they stay where the animator puts them
ik = arm.edit_bones.new("foot_ik.L");   ik.head = (0, 0, 0.05);    ik.tail = (0, 0.2, 0.05)
ik.use_deform = False
pole = arm.edit_bones.new("knee_pole.L"); pole.head = (0, -0.6, 0.5); pole.tail = (0, -0.7, 0.5)
pole.use_deform = False
bpy.ops.object.mode_set(mode='POSE')

c = rig.pose.bones["shin.L"].constraints.new('IK')
c.target, c.subtarget = rig, "foot_ik.L"
c.pole_target, c.pole_subtarget = rig, "knee_pole.L"
c.pole_angle = math.radians(-90)
c.chain_count = 2

def report(label):
    bpy.context.view_layer.update()
    pb = rig.pose.bones
    hip, knee, ankle = pb["thigh.L"].head, pb["shin.L"].head, pb["shin.L"].tail
    a, b = (hip - knee).normalized(), (ankle - knee).normalized()
    bend = 180 - math.degrees(a.angle(b))
    print(f"{label:<22} knee at {tuple(round(v, 2) for v in knee)}  knee bend {bend:5.1f} deg")

report("rest")

def move_control(name, offset):
    """Move a control by a world-space offset (the rig sits at the origin)."""
    pb = rig.pose.bones[name]
    m = pb.bone.matrix_local.copy()
    m.translation += Vector(offset)
    pb.matrix = m

move_control("foot_ik.L", (0, 0, 0.35))         # lift the foot 35 cm
report("foot lifted 35 cm")
move_control("foot_ik.L", (0, -0.3, 0.35))      # and forward 30 cm (Blender front is -Y)
report("lifted and forward")
move_control("foot_ik.L", (0, 0, 0))
move_control("knee_pole.L", (0.4, 0, 0))        # swing the knee target outward
move_control("foot_ik.L", (0, 0, 0.35))
report("lifted, pole out")
```

```text
rest                   knee at (0.0, -0.02, 0.5)  knee bend   4.8 deg
foot lifted 35 cm      knee at (0.0, -0.37, 0.66)  knee bend 101.9 deg
lifted and forward     knee at (0.0, -0.47, 0.82)  knee bend  90.4 deg
lifted, pole out       knee at (0.2, -0.31, 0.66)  knee bend 101.9 deg
```

Three things to notice. First, the rest pose has a small **pre-bend** (the knee sits 2 cm forward, giving 4.8 degrees). A perfectly straight chain gives the solver no hint which way to bend, and it may flip; every IK limb is modelled and rigged with a slight bend. Second, moving the foot target alone bends the knee by the amount the geometry requires: you place the foot, the solver does the trigonometry. Third, moving the pole swings the knee outward (X = 0.2) without changing how much it bends. The **pole angle** (-90 degrees here) corrects for the bones’ roll so the knee points exactly at the pole; if your knee points sideways after adding a pole, this is the value to change.

## The anatomy of a control rig

A production rig usually has three bone layers:

1. **Deform bones** (DEF) that the mesh is weighted to, hidden from the animator.
2. **Mechanism bones** (MCH) that do the internal work: IK chains, twist solvers, switches.
3. **Control bones** (CTRL) with custom shapes (circles, boxes, arrows) that the animator selects and keys.

Standard controls you should expect on a biped:

- **Root** (also called world or master): moves and scales everything.
- **Torso or COG** (centre of gravity): moves the hips and upper body together.
- **Hips** and **chest** controls that can rotate independently.
- **IK foot** with a **foot roll** setup: one control or attribute that rolls the foot from heel to ball to toe tip, the motion of every step.
- **IK hand** and FK arm chain, with IK/FK switch and snapping.
- **Space switching** on the head and arms, so the head can follow the chest or keep its world orientation, and an IK hand can be parented to the world, the hips or a prop.
- **Finger** controls, often with a curl attribute.

Blender’s armature has **bone collections** (since Blender 4.0) to organise layers and show only the controls, and bone **custom shapes** for the control icons. Blender 5.0 added custom-shape options that let a control’s gizmo sit on one bone while it pivots around another, which riggers use for controls that look natural but rotate correctly.

## Rigify and auto-riggers

Building a full control rig by hand takes days. **Rigify**, an add-on shipped with Blender, generates a complete control rig from a simple **metarig**: you add a human (or animal) metarig, fit its bones to your character, and click Generate. The result has IK/FK arms and legs with snapping, foot roll, space switching, a spine with FK and IK-like controls, fingers, and a face rig. Rigify is a good default for personal projects and many productions use customised versions of it.

Other common routes: Maya’s HumanIK and Advanced Skeleton; Mixamo’s web auto-rigger for quick humanoids (deform skeleton only, with no control rig); and AccuRIG. For games, check that the generated deform skeleton matches what the engine expects (chapter 15).

## What animators should ask of a rig

| Question | Why it matters |
| --- | --- |
| Can I select every control easily, and are they clearly coloured left, right and centre? | Speed, and avoiding keying the wrong side |
| Do controls have zero rotation and location in their rest pose? | So resetting a control (Alt G, Alt R) returns to the default |
| Is there a seamless IK/FK switch with snapping? | So you can change mid-shot without a pop |
| Does the foot roll work without the knee popping? | Walks expose every foot problem |
| Is there space switching for head, hands and props? | Avoids counter-animating |
| Does it deform well at the extremes? | Animators push poses further than riggers expect |
| Does it play back in real time? | You cannot judge timing at 8 fps |

## Exercises

1. **Flip it.** In the script, set the thigh’s tail to `(0, 0, 0.5)` so the leg is perfectly straight, rerun, and describe what the solver does.
2. **IK or FK?** For each action, choose IK or FK for each limb: a push-up; a pitcher throwing a ball; a character climbing a ladder; a dance where the arms swing freely while the feet stamp in place.
3. **Rigify.** Generate a Rigify human rig on a simple character. Find the IK/FK switch, the foot roll and the head’s space switch, and write down where each lives.
