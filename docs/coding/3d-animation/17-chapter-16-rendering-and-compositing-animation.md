# Chapter 16. Rendering and compositing animation


Rendering turns a scene into finished frames, and for animation the main concerns are different from a single still: consistency from frame to frame, render time multiplied by thousands of frames, motion blur, and a pipeline that survives crashes. This chapter covers the settings that matter for animation, playblasts, render passes and compositing. For lighting and portfolio-quality stills, see *Advanced Blender for Game Developers*, chapter 16.

## Playblasts first

A **playblast** is a fast preview rendered from the viewport, used for reviews and for judging timing. In Blender: View ▸ Viewport Render Animation, from the shot camera, with overlays turned off. Make playblasts constantly; render final frames only when the animation is approved. A playblast at full frame rate tells you more about timing than any number of beautiful stills.

## Render engines

| Engine | How it works | Speed | Use for animation |
| --- | --- | --- | --- |
| EEVEE | Real-time rasterisation with screen-space and ray-traced effects | Seconds per frame or faster on a GPU | Stylised work, previz, motion graphics, most personal projects, game-like looks |
| Cycles | Path tracing | Seconds to minutes per frame | Photoreal lighting, final film-quality frames |
| Workbench | Viewport shading | Near instant | Playblasts, clay renders, technical previews |

Render time adds up quickly: a 1-minute shot at 24 fps is 1,440 frames, so 2 minutes per frame is 48 hours. Estimate before committing, and plan for re-renders.

## Settings that matter for animation

The script below sets up a small scene with a falling ball and renders three frames with Cycles on the CPU, using settings suited to animation. It was run with `bpy` 5.3.1.

```python
import bpy, os, time, tempfile
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 25

# Scene: a ball that falls onto a floor, a camera and a sun
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=48, ring_count=24)
ball = bpy.context.active_object
bpy.ops.object.shade_smooth()
for f, z in [(1, 4.0), (13, 0.5), (25, 4.0)]:
    ball.location.z = z
    ball.keyframe_insert("location", index=2, frame=f)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
scene.collection.objects.link(cam)
cam.location = (0, -9, 2.2); cam.rotation_euler = (1.45, 0, 0)
scene.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
scene.collection.objects.link(sun); sun.rotation_euler = (0.8, 0.2, 0.5)
sun.data.energy = 3.0

# Render settings for an animation
r = scene.render
r.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5                  # a 180-degree shutter, the film standard
r.image_settings.file_format = 'PNG'         # an image sequence survives crashes
out_dir = tempfile.mkdtemp()

for frame in (1, 10, 13):
    scene.frame_set(frame)
    r.filepath = os.path.join(out_dir, f"ball_{frame:04d}")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {frame:>2}: rendered in {time.time() - t0:4.1f} s -> {os.path.basename(r.filepath)}.png")
print("files:", sorted(os.listdir(out_dir)))
```

```text
frame  1: rendered in  3.0 s -> ball_0001.png
frame 10: rendered in  2.9 s -> ball_0010.png
frame 13: rendered in  2.8 s -> ball_0013.png
files: ['ball_0001.png', 'ball_0010.png', 'ball_0013.png']
```

Render times are from a cloud CPU and will differ on your machine. In a real job you render the whole range with Render ▸ Render Animation (Ctrl F12) or from the command line, and Blender numbers the frames for you. EEVEE renders were not tested here because they need a GPU.

The settings, and why they matter:

- **Image sequences, not video.** Render to PNG, TIFF or OpenEXR frames. If a render crashes at frame 900, you lose one frame, not the whole file, and you can re-render just the frames that changed. Encode video at the end. Blender’s Output panel has **Overwrite** and **Placeholders** options so several computers can share a sequence.
- **Motion blur.** Real cameras blur moving things during the exposure. The **shutter** setting is the fraction of the frame interval the shutter stays open; 0.5 equals the film-standard **180-degree shutter**. Without blur, fast motion strobes; with too much it smears. Check fast actions frame by frame, since motion blur can reveal problems such as a hand that teleports between two frames.
- **Consistent noise.** Denoising per frame can flicker in animation. Use enough samples, and in Cycles keep the seed fixed or use animated seed deliberately, then check playback, not single frames.
- **Frame rate and range** must match the edit. Render with handles if the editor may want extra frames.
- **Colour management.** Blender’s default view transform (AgX since Blender 4.0) handles bright lights gracefully; keep it consistent across all shots in a project.

## Render passes and compositing

**Render passes** split the image into components (diffuse light, glossy reflections, shadows, emission, depth, normals, object and material IDs) saved as layers, usually in a multilayer OpenEXR file. **Compositing** recombines them, so you can adjust one element without re-rendering.

| Compositing task | Passes or nodes used |
| --- | --- |
| Brighten a character without re-rendering | Light passes per view layer, or a Cryptomatte mask with a colour correction |
| Add depth of field or fog afterwards | Z (depth) pass with Defocus or Mix nodes |
| Glow on emissive parts | Emission pass with a Glare node |
| Separate characters and background | View layers or Cryptomatte, combined with Alpha Over |
| Final look | Colour balance, vignette, film grain, lens distortion |

Blender’s **compositor** works with nodes (and, since Blender 4.x, can preview in the viewport). For larger productions, frames are often composited in dedicated software such as Nuke, DaVinci Resolve’s Fusion or After Effects.

## Output and delivery

| Deliverable | Typical format |
| --- | --- |
| Intermediate frames | OpenEXR (high dynamic range, passes) or 16-bit PNG/TIFF |
| Review copies | H.264 MP4 at the project frame rate |
| Editing masters | ProRes or DNxHR |
| Web and reels | H.264 or H.265 MP4 at high bitrate, 1080p or higher |

Blender’s Video Sequencer can assemble an image sequence, add sound and encode a video; dedicated editors are more comfortable for long edits.

## Exercises

1. **Budget.** A 90-second short at 24 fps renders at 4 minutes per frame on one computer. How long will it take, and how many computers do you need to render it in one weekend (48 hours)?
2. **Shutter test.** Render the same fast frame with shutter 0.25, 0.5 and 1.0, and describe the difference.
3. **Passes.** Render a character shot with diffuse, glossy and emission passes to a multilayer EXR and rebalance the glossy pass in the compositor.
