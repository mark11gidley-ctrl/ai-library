# Chapter 11: Lighting, cameras and rendering


Game assets are judged in the engine, but you still render in Blender: for portfolio shots, store pages, concept presentations, icons and sprite sheets, and to check materials under controlled light. Blender has two render engines. **EEVEE** rasterises on the GPU like a game engine and renders in seconds. **Cycles** traces light paths physically and is slower but more accurate, and it is also the engine that bakes. This chapter lights and renders the Walker from a script.

## 11.1 EEVEE and Cycles

| | EEVEE | Cycles |
| --- | --- | --- |
| Method | Real-time rasterisation, with ray-traced reflections and shadows options | Path tracing |
| Speed | Seconds per frame | Seconds to minutes per frame |
| Hardware | Needs a GPU | CPU or GPU (CUDA, OptiX, HIP, Metal, oneAPI) |
| Baking | No | Yes |
| Best for | Previews, stylised work, turntables, game-like looks | Final stills, accurate glass and light, baking |
| Python identifier | `BLENDER_EEVEE` | `CYCLES` |

Before Blender 5.0 the rebuilt EEVEE of 4.2 was called `BLENDER_EEVEE_NEXT` in Python; in 5.x it is `BLENDER_EEVEE` again. Scripts written for 4.2 to 4.5 that set the old name fail on 5.x.

Cycles on the CPU needs no graphics drivers at all, which is why the scripts in this book render and bake with it: they run on any machine, including a headless server. EEVEE needs a GPU and a graphics context even in background mode. In the environment used to test this book, which has no GPU, an EEVEE render crashed Blender, so the EEVEE settings below were not run.

## 11.2 Lights

| Light | Behaves like | Notes |
| --- | --- | --- |
| Point | A bulb | Light falls off with distance |
| Sun | The sun | Parallel rays, strength in irradiance (W/m²), distance does not matter |
| Spot | A spotlight | Cone angle and blend |
| Area | A softbox or window | Size controls shadow softness; the best general-purpose light |

**Three-point lighting** is the classic setup for presenting an object: a strong **key** light to one side and above, a weaker **fill** from the other side to lift the shadows, and a **rim** light behind to separate the silhouette from the background. Large area lights give soft, flattering shadows; small ones give crisp ones.

The **World** provides light from all directions. A plain dark colour keeps attention on the model; an HDRI environment image gives realistic reflections and is the quickest way to make metal look like metal.

## 11.3 Cameras

The camera's **focal length** works like a real lens. 50 mm is neutral; 85 mm and longer flatten the perspective, which flatters products and characters; 24 mm and wider exaggerate depth for drama. Set the camera **orthographic** for icons, isometric sprites and technical views.

To keep a camera pointed at the subject, give it a **Track To** constraint aimed at an Empty. You then move the camera freely, or animate it around the subject for a turntable, and it always frames the target. **Numpad 0** looks through the active camera, and **Ctrl+Alt+Numpad 0** moves the camera to the current view.

## 11.4 Colour management

Blender renders in a linear colour space and then maps the result to the screen with a **view transform**. Since Blender 4.0 the default is **AgX**, which handles bright highlights gracefully by desaturating them toward white, as film does. **Standard** applies no tone mapping. For game work, match what the engine does: if your engine uses ACES or AgX-like tone mapping, preview with AgX; for sprites and UI icons that must keep exact colours, use Standard.

## 11.5 Running project: render the Walker

```python
# file: walker_render.py
"""Chapter 11: light, frame and render the Walker with Cycles from a script."""
import math
import os
import time
import bpy

bpy.ops.wm.open_mainfile(filepath="walker_anim.blend")
scene = bpy.context.scene

def add_light(name, kind, energy, location, size=1.0, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, kind)
    data.energy, data.color = energy, color
    if kind == "AREA":
        data.size = size
    ob = bpy.data.objects.new(name, data)
    ob.location = location
    scene.collection.objects.link(ob)
    return ob

# 1. A floor, a target to aim at, and a camera that tracks it.
bpy.ops.mesh.primitive_plane_add(size=20)
floor_mat = bpy.data.materials.new("Floor")
floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
bpy.context.active_object.data.materials.append(floor_mat)

target = bpy.data.objects.new("CamTarget", None)
target.location = (0, 0, 0.85)
scene.collection.objects.link(target)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
cam.data.lens = 50                                 # mm; longer lens = flatter look
cam.location = (2.6, -3.4, 1.6)
track = cam.constraints.new("TRACK_TO")
track.target = target                              # always points at the Walker
scene.collection.objects.link(cam)
scene.camera = cam

# 2. Three-point lighting: key, fill and a cool rim light from behind.
for light in (add_light("Key", "AREA", 180, (3, -2, 3.5), size=2),
              add_light("Fill", "AREA", 40, (-3, -2.5, 2), size=3),
              add_light("Rim", "AREA", 200, (-1, 3, 2.5), size=1, color=(0.6, 0.8, 1.0))):
    aim = light.constraints.new("TRACK_TO")
    aim.target = target
scene.world = bpy.data.worlds.new("World")
scene.world.color = (0.02, 0.02, 0.025)

# 3. Render settings: Cycles on the CPU, denoised, a modest sample count.
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 960, 720
scene.render.resolution_percentage = 50            # preview at half size
scene.view_settings.view_transform = "AgX"         # Blender's default since 4.0
scene.frame_set(7)                                 # a mid-stride pose
os.makedirs("renders", exist_ok=True)
scene.render.filepath = os.path.abspath("renders/walker_frame07.png")

start = time.time()
bpy.ops.render.render(write_still=True)
w = scene.render.resolution_x * scene.render.resolution_percentage // 100
h = scene.render.resolution_y * scene.render.resolution_percentage // 100
print(f"Rendered {w}x{h}, {scene.cycles.samples} samples, denoised, "
      f"in {time.time() - start:.1f} s -> renders/walker_frame07.png")
bpy.ops.wm.save_as_mainfile(filepath="walker_render.blend")
```

Output:

```text
Rendered 480x360, 64 samples, denoised, in 4.4 s -> renders/walker_frame07.png
```

The render at the start of this book is that image. The key settings are deliberate:

1. **64 samples with denoising** is enough for a clean still with area lights. Without the denoiser you would need several hundred samples for the same smoothness.
2. **50% resolution percentage** renders a quick preview. Set it to 100% for the final frame without changing the aspect ratio.
3. **`scene.frame_set(7)`** poses the rig at frame 7 of the walk before rendering, because rendering uses the evaluated scene at the current frame.
4. **Track To constraints** aim the camera and all three lights at one Empty, so you can move any of them and they keep pointing at the Walker.

For EEVEE you would set `scene.render.engine = "BLENDER_EEVEE"` and use `scene.eevee` settings such as `taa_render_samples` and `use_raytracing`. Because EEVEE was not runnable in the test environment, check those property names against your Blender version with Python Tooltips before relying on them.

## 11.6 Rendering for games

Blender renders are useful game assets in their own right:

1. **Icons and thumbnails**: an orthographic camera, transparent background (**Render Properties > Film > Transparent**), and a consistent light rig saved in a template file.
2. **Sprite sheets** for 2D games: render a character's animation from four or eight directions, frame by frame, and pack the frames. A script that rotates the camera around an Empty and renders each frame makes this a one-click job.
3. **Turntables** for store pages and portfolios: animate the Empty's Z rotation 360 degrees and render to a video with **Output Properties > File Format > FFmpeg Video**.
4. **Look-development**: check materials under neutral HDRI light, close to what the engine will do.

## Exercises

1. **Turntable.** Parent the camera to the Empty `CamTarget`, keyframe the Empty's Z rotation from 0 to 360 degrees over 96 frames with linear interpolation, and render the animation at 25% resolution to a PNG sequence. Which property makes the render write a sequence instead of one still?
2. **Eight-direction sprites.** Write a script that renders the Walker at frame 1 from eight directions, 45 degrees apart, with an orthographic camera and a transparent background, saving `walker_dir0.png` to `walker_dir7.png`.
3. **Sample budget.** Render the same frame at 16, 64 and 256 samples, with and without denoising. Record the times and compare the noise. Which combination gives the best quality per second?
