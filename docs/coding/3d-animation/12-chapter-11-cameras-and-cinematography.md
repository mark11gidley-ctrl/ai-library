# Chapter 11. Cameras and cinematography


The camera decides what the audience sees, so it is part of the performance, not an afterthought: the same animation can feel intimate, epic, tense or comic depending on where the camera sits and how it moves. This chapter covers shot sizes, lenses, composition, camera movement and continuity, with the Blender settings for each.

## Shot sizes

| Shot | Frames | Use |
| --- | --- | --- |
| Extreme wide (establishing) | The whole location; characters are small | Show where we are |
| Wide (long) | The full body with space around it | Action, body language, relationships in space |
| Medium | From the waist up | Conversation, gesture |
| Medium close-up | From the chest up | Dialogue with emotion |
| Close-up | The face | Emotion, reaction, important thoughts |
| Extreme close-up | Part of the face or an object | Emphasis, tension, detail |

Cutting from wide to close builds intensity; a close-up used everywhere loses its power. Choose the shot size that shows what matters in the moment: a character’s feet in a dance, their eyes in a decision.

## Lenses and field of view

Focal length controls how much of the scene the camera sees and how depth looks. Blender’s default camera uses a 36 mm wide sensor, like a full-frame photography camera, so focal lengths behave as photographers expect. The script below prints the horizontal field of view for common lenses. It was run with `bpy` 5.3.1.

```python
import bpy, math
from bpy_extras import anim_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 96

cam_data = bpy.data.cameras.new("ShotCam")
cam = bpy.data.objects.new("ShotCam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_fit = 'HORIZONTAL'
cam_data.sensor_width = 36.0          # full-frame sensor, the Blender default

print("lens   horizontal field of view")
for lens in (18, 24, 35, 50, 85, 135):
    cam_data.lens = lens
    print(f"{lens:>3} mm  {math.degrees(cam_data.angle):5.1f} deg")

# A gentle dolly-in: 35 mm lens, camera moves 2 m closer over 4 seconds
cam_data.lens = 35
for frame, y in [(1, -8.0), (96, -6.0)]:
    cam.location = (0, y, 1.6)
    cam.keyframe_insert("location", index=1, frame=frame)

# Handheld feel: low-amplitude noise on rotation, added on top of any keys
cam.rotation_euler = (math.radians(90), 0, 0)
for axis in (0, 2):
    cam.keyframe_insert("rotation_euler", index=axis, frame=1)
bag = anim_utils.action_get_channelbag_for_slot(cam.animation_data.action,
                                                cam.animation_data.action_slot)
for axis in (0, 2):
    fc = bag.fcurves.find("rotation_euler", index=axis)
    noise = fc.modifiers.new('NOISE')
    noise.scale = 12          # frames per wobble: larger is slower
    noise.strength = math.radians(0.8)
    noise.phase = axis * 10   # different seed per axis
rx = bag.fcurves.find("rotation_euler", index=0)
print("tilt wobble (deg from 90) at frames 1,13,25,37:",
      [round(math.degrees(rx.evaluate(f)) - 90, 2) for f in (1, 13, 25, 37)])
```

```text
lens   horizontal field of view
 18 mm   90.0 deg
 24 mm   73.7 deg
 35 mm   54.4 deg
 50 mm   39.6 deg
 85 mm   23.9 deg
135 mm   15.2 deg
tilt wobble (deg from 90) at frames 1,13,25,37: [-0.1, -0.04, -0.1, 0.13]
```

The field of view is 2 × atan(sensor width / (2 × focal length)). What each range does to the image:

| Lens range | Character | Typical use |
| --- | --- | --- |
| Wide (14 to 24 mm) | Exaggerates depth; near things look big, far things small; distorts faces up close | Establishing shots, action, comedy, cramped spaces |
| Normal (35 to 50 mm) | Close to how we perceive the world | Most coverage, natural scenes |
| Long (85 mm and above) | Compresses depth; background looks close and large; flatters faces | Close-ups, isolating a character, voyeuristic or tense moments |

Keep the lens fixed within a shot unless the zoom is the point; changing focal length during a shot (a zoom) reads differently from moving the camera (a dolly), because a zoom does not change perspective. The famous **dolly zoom** (or “Vertigo effect”) moves the camera in while zooming out, so the subject stays the same size while the background appears to stretch away.

**Depth of field** blurs what is out of focus and directs the eye. Enable it in the camera’s properties, set a focus object (a character’s head or an empty you animate) and an f-stop: lower f-stop numbers give shallower focus. A **rack focus**, animating the focus from one subject to another, moves the audience’s attention without a cut.

## Composition

- **Rule of thirds.** Place eyes and subjects near the intersections of a 3 × 3 grid. Blender shows composition guides in the camera’s Viewport Display panel (thirds, golden ratio, centre and more).
- **Look room and lead room.** Leave space in front of a character’s gaze or direction of travel. A character facing a frame edge feels trapped, which can be the point.
- **Headroom.** Keep a small gap above the head in medium shots; cutting into the top of the head in close-ups is normal and intimate.
- **Depth.** Layer foreground, midground and background, and use leading lines (roads, walls, light) to point at the subject.
- **Camera height.** A low camera looking up makes a character powerful; a high camera looking down makes them small or vulnerable. Eye level is neutral.
- **Silhouette in the frame.** Check that the action reads as a shape from this exact camera, as in chapter 4.

## Camera movement

| Move | What it is | Feel |
| --- | --- | --- |
| Pan / tilt | Rotate horizontally / vertically from a fixed position | Following action, revealing |
| Dolly / truck | Move forward and back / sideways | Approaching emotion, travelling with a character |
| Crane / pedestal | Move up and down | Reveals, grand openings and endings |
| Orbit (arc) | Circle around the subject | Drama, showing an object or hero |
| Handheld | Small irregular motion | Documentary realism, tension, chaos |
| Locked off | No movement | Stability, comedy, letting the performance play |

Rules for animating cameras well:

1. **Motivate every move.** The camera follows action, reveals information or expresses emotion. A move for no reason pulls the audience out.
2. **Ease in and out.** Real camera operators accelerate and decelerate smoothly; start and end moves with eases, and avoid sudden stops.
3. **Lead with the subject.** When following a character, let them start moving first; the camera catches up a few frames later, like a real operator reacting.
4. **Add imperfection carefully.** Pure computer moves look sterile. A Noise F-curve modifier on rotation, as in the script above, adds a handheld feel; keep it small, as the wobble of a tenth of a degree shows. Some animators record real phone motion or use camera-shake presets instead.
5. **Use a camera rig.** Parent the camera to empties for pan, tilt and dolly so each move is a separate, clean curve, or install the free Add Camera Rigs extension from the Blender Extensions platform, which builds dolly and crane rigs for you.

Blender’s **Follow Path** and **Track To** or **Damped Track** constraints let a camera travel along a curve while aiming at a target, which is convenient for orbits and flythroughs.

## Continuity and editing

When a scene has several shots, the cuts must make sense to the viewer:

- **The 180-degree rule.** Imagine a line through two characters talking. Keep every camera on one side of the line, so the characters stay on consistent sides of the screen. Crossing it confuses the audience unless you show the camera crossing.
- **Screen direction.** A character who exits right should enter the next shot from the left, so they keep travelling the same way.
- **Match on action.** Cut in the middle of a movement (a door opening, a sit-down), with the action continuing in the next shot; the motion hides the cut.
- **Shot-reverse-shot.** Conversations alternate over-the-shoulder shots on the same side of the line.

In Blender you can put several cameras in one scene and switch between them with **markers bound to cameras** (in the Timeline, Marker ▸ Bind Camera to Markers), which makes a quick edit inside one file. For longer pieces, render shots separately and edit them in the Video Sequencer or a dedicated editor.

## Exercises

1. **Field of view.** What horizontal field of view does a 28 mm lens give on a 36 mm sensor?
2. **Same action, three cameras.** Animate one short action (a character slamming a book on a table) and film it with a wide lens low down, a normal lens at eye level, and a long lens from far away. Describe how each feels.
3. **Conversation.** Block a two-character conversation of four shots that respects the 180-degree rule, using camera markers to cut between them.
