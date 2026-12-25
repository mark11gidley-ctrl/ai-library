# Chapter 11. Building animator tools in Blender Python


Every studio animation team has a technical animator, or an animator who codes, whose small tools save hours a week: a pose mirror that works on their rig, a retime that keeps keys on whole frames, a one-click space switch. The first book used Python to generate animation. This chapter is about writing tools for other animators, which is a different job: tools must be fast, undoable, predictable on every rig and safe for keys that took days to make. *Advanced Blender for Game Developers* (chapter 17) covers packaging a production add-on in depth; here the focus is the animation logic and the rules that make animators trust a tool.

## What animators need from a tool

1. **Undo.** Every operation must be a single undo step. In Blender, that means an Operator with `bl_options = {'REGISTER', 'UNDO'}`.
2. **Selection-driven.** Act on the selected bones and the selected keys, not on everything. Animators select first and then act.
3. **Never destroy.** A tool that removes keys, bakes or overwrites should work on a copy of the action or warn first. Blender 5.3’s Replace with Duplicate Action is a quick safety net before experiments.
4. **Whole frames.** Keys that land on fractional frames cause flicker on renders and surprises in engines. Snap everything a tool moves.
5. **Hotkeys and menus**, not only panels. A tool used fifty times a day needs a key.
6. **Predictable on any rig.** Use the rig’s naming convention (Blender’s `.L`/`.R` suffixes and `bpy.utils.flip_name`) rather than hard-coded bone names.

## Tool 1: mirror a pose

Blender has Copy Pose and Paste Pose Flipped, and they cover most cases. Writing your own is worth it when the rig has controls Blender’s flip does not understand (custom properties, IK/FK switches, space enums), or to mirror only some controls, or across time (mirroring a walk’s left step onto the right step half a cycle later).

For a rig built symmetrically, as Blender’s Symmetrize creates it, mirroring a bone’s local values across the X axis is: location (−x, y, z), quaternion (w, x, −y, −z) and Euler (x, −y, −z).

```python
# anim_tools.py (part 1)
import bpy

def mirror_pose(ob, names):
    """Copy each bone's pose to its opposite-side bone, mirrored across X."""
    for name in names:
        src = ob.pose.bones[name]
        dst = ob.pose.bones.get(bpy.utils.flip_name(name))
        if dst is None or dst == src:
            continue
        loc = src.location; dst.location = (-loc.x, loc.y, loc.z)
        if src.rotation_mode == "QUATERNION":
            q = src.rotation_quaternion
            dst.rotation_mode = "QUATERNION"
            dst.rotation_quaternion = (q.w, q.x, -q.y, -q.z)
        else:
            e = src.rotation_euler
            dst.rotation_mode = src.rotation_mode
            dst.rotation_euler = (e.x, -e.y, -e.z)
        dst.scale = src.scale.copy()
```

The test builds an arm with a 0.3 rad bone roll on the left side, symmetrises it, poses the left arm with an arbitrary rotation, mirrors it, and compares the two fingertips in world space.

Output (run):

```text
forearm.L tip: (+0.6641, -0.2295, 1.4868)
forearm.R tip: (-0.6641, -0.2295, 1.4868)
mirror error: 0.000 mm
```

The right tip is the exact mirror of the left. That test is the important part: the formula is only correct if the rig is truly symmetrical, with the right side’s bone rolls mirrored from the left. On a rig built by hand where someone set rolls separately, the same code produces subtly wrong poses. A tool that ships to a team should run this check on load and warn if the rig fails it.

## Tool 2: retime a range

Retiming is the most common polish note (“the middle of this action is slow”). Scaling keys in the Dope Sheet works, but leaves keys on fractional frames and does not move the rest of the shot. This version scales a range around a pivot, snaps to whole frames and slides every later key by the change in length.

```python
# anim_tools.py (part 2)
def retime(ob, start, end, pivot, factor):
    from bpy_extras import anim_utils
    ad = ob.animation_data
    bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    shift = round((end - pivot) * factor) - (end - pivot)
    for fc in bag.fcurves:
        for k in fc.keyframe_points:
            f = k.co.x
            if start <= f <= end:
                new = pivot + round((f - pivot) * factor)
            elif f > end:
                new = f + shift
            else:
                continue
            d = new - f
            k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
        fc.update()

# A 24-frame action keyed on 1, 7, 13, 19 and 24; speed up frames 7-19 by a quarter.
retime(ob, 7, 19, pivot=7, factor=0.75)
```

Output (run):

```text
keys after retime: [1, 7, 11, 16, 21]
```

The 12-frame section from 7 to 19 became 9 frames (7 to 16), and the last key moved from 24 to 21 so the ending keeps its timing. Note the key that was on 13: 6 × 0.75 = 4.5 frames, and Python’s `round` rounds halves to the nearest even number, so it lands on 11, not 12. For a tool, decide the rule on purpose (round halves up, or toward the pivot) and document it, because an animator who retimes twice will notice. Two more things a production version handles: the key handles (moving them with the key, as here, keeps their length but not their timing; for big factors, scale the handles too) and the scene’s frame range and markers, which should move with the keys.

In Blender 4.4 and later, animation lives in **slotted actions**: one action can hold channels for several objects in slots, and the F-curves for one object sit in a **channelbag** for its slot. `bpy_extras.anim_utils.action_get_channelbag_for_slot` is the supported way to reach them; older scripts that use `action.fcurves` directly need updating.

## From function to operator

Wrap each function in an Operator so it gets undo, a menu entry and a hotkey:

```python
class ANIM_OT_retime_range(bpy.types.Operator):
    """Scale the timing of keys in the preview range around its start"""
    bl_idname = "anim.retime_range"
    bl_label = "Retime Range"
    bl_options = {'REGISTER', 'UNDO'}

    factor: bpy.props.FloatProperty(name="Factor", default=0.8, min=0.1, max=4.0)

    @classmethod
    def poll(cls, context):
        ob = context.active_object
        return ob and ob.animation_data and ob.animation_data.action

    def execute(self, context):
        s = context.scene
        start, end = (s.frame_preview_start, s.frame_preview_end) if s.use_preview_range \
            else (s.frame_start, s.frame_end)
        retime(context.active_object, start, end, start, self.factor)
        return {'FINISHED'}
```

The `factor` property appears in the Adjust Last Operation panel, so animators can scrub the value and watch the result before committing, which is the single biggest usability win for any animation tool. (The operator was registered and called with the bpy module and no window, using the preview range 7 to 19: it returned FINISHED and moved the keys to the same frames as above. The Adjust Last Operation panel itself needs the interface and was not tested. The `retime` function it calls is the one shown earlier.)

## More tools worth building

- **World-space bake**: copy a control’s world transform to a temporary locator on every frame, so it can be moved to another space and baked back. The basis of space switching over a range, not just one frame.
- **Breakdown slider**: Blender has Pose ▸ In-Betweens ▸ Breakdowner built in; studios often add a version that favours the next or previous key by a set percentage on a hotkey, the way tools such as Maya’s Tween Machine do.
- **Smart key reduction**: the first book’s curve simplification with an error tolerance measured at the end of the chain (Chapter 10).
- **Contact checker**: Chapter 9’s detector run on the feet and hands of the animator’s own work, flagging slides before review.
- **Arc and spacing report**: Chapter 1’s checker as an operator that draws flags in the timeline as markers.

## Testing tools without the interface

Every listing in this chapter was tested by running the `bpy` module from the command line with no window, building a rig in code, running the tool and checking the result numerically. Do the same for your tools: a test that builds a symmetrical rig and checks the mirror error, a test that retimes and checks key positions. Run them before every release of the tool to the team. Tests catch the rig change that silently broke the mirror, which is otherwise found by an animator at 6 pm the day before a deadline.

## Exercises

1. **Opposite-frame mirror.** Extend `mirror_pose` so it can copy the left arm’s pose from frame f to the right arm at frame f + n (half a walk cycle later). Test it on a 24-frame cycle with n = 12.
2. **Rounding rule.** Change `retime` to round halves away from the pivot. Where does the key on 13 land now?
3. **Symmetry check.** Write a function that tests whether a rig is symmetrical enough for `mirror_pose`: for each `.L` bone, compare its rest head, tail and roll with its `.R` partner and report any that differ by more than 0.1 mm or 0.01 radians.
