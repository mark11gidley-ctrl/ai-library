# Chapter 11: Rendering basics


Rendering turns the state of your world into pixels, many times per second. In 2D that mostly means copying images onto the screen in the right order; in 3D it means feeding triangles to the graphics card. This chapter covers the 2D essentials with pygame (surfaces, sprites, animation, draw order, tile maps, text and off-screen rendering), and then explains how the modern GPU pipeline works, so that the engine books that follow make sense.

## 11.1 Pixels, colours and surfaces

A screen is a grid of pixels, and each pixel's colour is usually stored as three numbers from 0 to 255 for red, green and blue (**RGB**). A fourth number, **alpha**, stores opacity: 255 is solid, 0 is invisible, and values in between blend with what is behind.

In pygame, any rectangular image is a **Surface**: the window, a loaded sprite, an off-screen buffer. The basic drawing operation is the **blit** (block transfer): copy one surface onto another at a position, blending by alpha if the source has it. Drawing functions in `pygame.draw` (lines, rectangles, circles, polygons) and text from `pygame.font` also write onto surfaces.

Because a Surface does not have to be the window, you can render a scene into memory and inspect the result, which is a handy way to test drawing code:

```python
import pygame

pygame.init()
canvas = pygame.Surface((100, 60))                     # an off-screen surface, no window needed
canvas.fill((0, 0, 0))
pygame.draw.rect(canvas, (255, 0, 0), (10, 10, 30, 20))

glow = pygame.Surface((40, 40), pygame.SRCALPHA)       # a surface with per-pixel alpha
glow.fill((0, 0, 255, 128))                            # blue at half opacity
canvas.blit(glow, (30, 15))

for point in [(5, 5), (15, 15), (35, 20), (60, 40)]:
    print(point, tuple(canvas.get_at(point)))
```

Output:

```text
(5, 5) (0, 0, 0, 255)
(15, 15) (255, 0, 0, 255)
(35, 20) (127, 0, 128, 255)
(60, 40) (0, 0, 128, 255)
```

The pixel at (35, 20) was red and then had half-transparent blue blended over it, giving a purple mix of the two. The pixel at (60, 40) shows blue blended over black.

## 11.2 Loading images and the convert rule

Load images with `pygame.image.load("ship.png")`. Then, always, call `.convert()` (for images without transparency) or `.convert_alpha()` (for images with it) once, after the window is created. These convert the image to the same pixel format as the screen, and blitting a converted image is many times faster than blitting an unconverted one, because pygame no longer has to translate every pixel on every frame. Forgetting this is the most common cause of slow pygame games.

Load each image once, at start-up or level load, and keep it. Never load inside the game loop. Chapter 13 builds an asset cache that does this for you.

## 11.3 Sprites and sprite sheets

A **sprite** is a 2D image drawn at a position in the world. Rather than storing each animation frame as its own file, games pack frames into one image, a **sprite sheet** or **texture atlas**, and draw sub-rectangles of it. One image means one load, less memory overhead and, on the GPU, fewer texture changes (Section 11.9).

To animate, choose which frame to draw from the elapsed **game time**, never from the frame count, so animation speed does not depend on frame rate:

```python
def frame_index(time_s, fps, frame_count, loop=True):
    n = int(time_s * fps)
    return n % frame_count if loop else min(n, frame_count - 1)


walk = [frame_index(t / 10, fps=8, frame_count=4) for t in range(0, 11)]
death = [frame_index(t / 10, fps=8, frame_count=4, loop=False) for t in range(0, 11)]
print("walk  (8 fps, looping):", walk)
print("death (8 fps, once)   :", death)
```

Output:

```text
walk  (8 fps, looping): [0, 0, 1, 2, 3, 0, 0, 1, 2, 3, 0]
death (8 fps, once)   : [0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3]
```

A walk cycle loops; a death animation plays once and holds its last frame. Real animation systems add per-frame durations, events on specific frames ("play footstep sound on frame 2"), and the state machines of Chapter 7 to choose which animation plays.

Here is a complete animated sprite. To keep the example self-contained, the sprite sheet is drawn in code rather than loaded from a file.

```python
# file: sprites.py
import math

import pygame

FRAME = 32


def make_sheet(frames=4):
    """Draw a strip of frames: a ball that squashes and stretches."""
    sheet = pygame.Surface((FRAME * frames, FRAME), pygame.SRCALPHA)
    for i in range(frames):
        squash = 1 + 0.25 * math.sin(i / frames * 2 * math.pi)
        w, h = int(24 * squash), int(24 / squash)
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (i * FRAME + FRAME // 2, FRAME // 2)
        pygame.draw.ellipse(sheet, (250, 190, 60), rect)
    return sheet


class AnimatedSprite:
    def __init__(self, sheet, frames, fps):
        self.frames = [sheet.subsurface((i * FRAME, 0, FRAME, FRAME)) for i in range(frames)]
        self.fps, self.time = fps, 0.0
        self.x, self.y, self.angle = 0.0, 0.0, 0.0

    def update(self, dt):
        self.time += dt

    def draw(self, target):
        image = self.frames[int(self.time * self.fps) % len(self.frames)]
        if self.angle:
            image = pygame.transform.rotate(image, self.angle)   # rotates anticlockwise
        rect = image.get_rect(center=(round(self.x), round(self.y)))
        target.blit(image, rect)


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((640, 360))
    sheet = make_sheet().convert_alpha()
    sprite = AnimatedSprite(sheet, 4, fps=10)
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        sprite.update(dt)
        sprite.x = 320 + 200 * math.cos(sprite.time)
        sprite.y = 180 + 100 * math.sin(sprite.time)
        sprite.angle = (sprite.time * 90) % 360
        screen.fill((20, 22, 30))
        sprite.draw(screen)
        pygame.display.flip()
    pygame.quit()
```

Two details deserve attention. `subsurface` creates views into the sheet without copying pixels. And rotation changes an image's size (a rotated square needs a bigger bounding box), so the code positions the rotated image by its **centre**, not its top-left corner; positioning by the corner makes rotating sprites wobble. For best quality, always rotate from the original image, never rotate an already rotated image again, because each rotation blurs and grows it.

## 11.4 Draw order

2D rendering normally uses the **painter's algorithm**: draw from back to front, so nearer things cover farther ones. The background goes first, then the level, then characters, then effects, then the user interface (UI) on top. Most games give every sprite a **layer** number and sort by it.

In top-down and isometric games, objects on the same layer also need sorting: a character standing lower on the screen is nearer the viewer and should be drawn over one standing higher. The standard rule is **y-sorting**: sort by the y coordinate of each object's feet.

```python
objects = [
    {"name": "tree", "layer": 1, "foot_y": 200},
    {"name": "player", "layer": 1, "foot_y": 230},
    {"name": "rock", "layer": 1, "foot_y": 180},
    {"name": "grass", "layer": 0, "foot_y": 999},
    {"name": "health bar", "layer": 9, "foot_y": 0},
]
order = sorted(objects, key=lambda o: (o["layer"], o["foot_y"]))
print(" -> ".join(o["name"] for o in order))
```

Output:

```text
grass -> rock -> tree -> player -> health bar
```

Grass is drawn first because it is on a lower layer, even though its y is largest. Within layer 1, the rock (highest on screen) is drawn first and the player (lowest) last, so the player appears in front of the tree. The health bar's layer puts it on top of everything. In 3D the GPU's depth buffer (Section 11.9) solves ordering per pixel instead, except for transparent objects, which still have to be sorted back to front.

## 11.5 Tile maps

Most 2D levels are built from **tiles**: small square images, often 16 or 32 pixels, arranged in a grid. A level is then just a 2D array of tile numbers, which is compact, easy to edit and fast to collide with (Section 9.7). Editors such as Tiled produce these grids.

Never draw the whole map. Work out which rows and columns the camera can see and draw only those:

```python
TILE = 32
MAP_W, MAP_H = 500, 100                       # a level 500 x 100 tiles (16000 x 3200 px)


def visible_tiles(cam_left, cam_top, view_w, view_h):
    first_col = max(0, int(cam_left // TILE))
    first_row = max(0, int(cam_top // TILE))
    last_col = min(MAP_W - 1, int((cam_left + view_w) // TILE))
    last_row = min(MAP_H - 1, int((cam_top + view_h) // TILE))
    return first_col, last_col, first_row, last_row


c0, c1, r0, r1 = visible_tiles(5000, 1200, 640, 360)
count = (c1 - c0 + 1) * (r1 - r0 + 1)
print(f"columns {c0}..{c1}, rows {r0}..{r1}: {count} tiles drawn of {MAP_W * MAP_H}")
```

Output:

```text
columns 156..176, rows 37..48: 252 tiles drawn of 50000
```

Drawing about 250 tiles instead of 50,000 is the difference between a smooth game and a slideshow. For large static backgrounds, many games go further and pre-render whole chunks of the map into larger cached surfaces, drawing a few big blits instead of hundreds of small ones.

## 11.6 Text and the user interface

Rendering text is surprisingly expensive: a font has to lay out and rasterise every character. In pygame, `font.render(text, True, colour)` returns a new surface each call. Render text once and keep the surface, re-rendering only when the text changes (when the score changes, not every frame). Use `True` for anti-aliased, smooth edges, except in pixel-art games with pixel fonts.

Keep the UI in **screen space**, drawn after the world and unaffected by the camera, while world-anchored labels (a name over a character's head) are converted with `world_to_screen` each frame. Design the UI to cope with different window sizes: anchor elements to corners and edges rather than placing them at fixed pixel positions.

## 11.7 Rendering to an off-screen surface

Rendering the whole game to an off-screen surface and then drawing that surface to the window gives you several effects cheaply:

- **Pixel-perfect scaling:** render at a low native resolution such as 320×180, then scale up by a whole number with `pygame.transform.scale` (nearest-neighbour, so pixels stay crisp). Scaled up 4 times, 320×180 fills a 1280×720 window.
- **Screen transitions:** fade by blitting a black surface with increasing alpha over the frame, or slide the old frame off screen.
- **Effects:** tint the whole frame red when the player is hurt, or blur it behind a pause menu.

pygame also offers `pygame.SCALED` as a flag to `set_mode`, which does the integer scaling and window resizing for you.

## 11.8 Particles

Sparks, smoke, dust, blood and magic are usually **particle systems**: many tiny, short-lived sprites, each with a position, velocity, lifetime, and a colour or size that changes over its life. They are the clearest case for the object pools and tight data loops of Chapter 6, and the cheapest way to make actions feel satisfying. Exercise 11.4 asks you to build one.

## 11.9 How the GPU draws

pygame draws mostly with the processor (CPU), which is simple but slow for many objects or large screens. Every modern engine draws with the **graphics processing unit** (GPU), a processor built to do the same small calculation on millions of pixels at once. The *AI Hardware and Efficient On-Device AI* book in the AI section explains why that design is fast. Understanding the GPU's pipeline in outline explains most rendering advice you will read:

1. **Vertices.** Everything is made of triangles, defined by **vertices** (corners) with positions, texture coordinates, colours and normals. A 2D sprite is two triangles forming a rectangle.
2. **Vertex shader.** A small program runs on every vertex, transforming it by the model, view and projection matrices of Chapters 4 and 10 into screen position.
3. **Rasterisation.** Fixed hardware works out which pixels each triangle covers.
4. **Fragment (pixel) shader.** A small program runs for each covered pixel, sampling **textures** (images) and computing lighting to decide its colour.
5. **Depth test and blending.** A **depth buffer** (z-buffer) stores how far away each pixel's current colour is, and a new pixel is kept only if it is nearer, so opaque 3D objects can be drawn in any order. Transparent pixels blend with what is behind, which is why transparent objects must still be sorted.

The CPU's job is to send work to the GPU, and each separate request, a **draw call**, has an overhead. Drawing ten thousand sprites as ten thousand draw calls is slow; drawing them as one batch that shares a texture atlas is fast. That is why engines **batch** sprites, why atlases matter, and why "reduce draw calls" is the first rendering optimisation in every engine's documentation. The APIs that talk to the GPU are OpenGL, Vulkan, Direct3D 12 and Metal on native platforms, and WebGL and WebGPU in browsers; three.js wraps WebGL and WebGPU, and the *Building 3D Browser Games with three.js* book takes up the story from here, with meshes, materials, lights and shaders.

## Common mistakes

- **Forgetting `convert()` or `convert_alpha()`,** making every blit slow.
- **Loading images inside the game loop.**
- **Animating by frame count** instead of game time.
- **Rotating from an already rotated image,** which blurs and grows it, or positioning rotated images by their corner.
- **Drawing the entire tile map** instead of the visible part.
- **Re-rendering unchanged text every frame.**
- **Non-integer scaling of pixel art.**
- **Thousands of separate draw calls** in a GPU engine instead of batching.

## Summary

- Surfaces are images; blitting copies them with alpha blending; convert every loaded image once.
- Sprite sheets hold animation frames; choose frames from game time.
- Draw back to front by layer, and y-sort objects in top-down views.
- Draw only the tiles and objects the camera can see.
- Cache rendered text; render to an off-screen surface for scaling and screen effects.
- GPUs draw triangles through vertex and fragment shaders with a depth buffer; fewer, larger draw calls are faster.

## Exercises

11.1 Write a function that takes an RGB colour and an alpha value and returns the colour you get by blending it over black, using `result = source × alpha / 255 + destination × (1 − alpha / 255)`. Check your function against the pixel at (60, 40) in Section 11.1.

11.2 Extend `frame_index` to take a list of per-frame durations, such as `[0.1, 0.1, 0.3, 0.1]` for a walk cycle that pauses on its third frame. Print the frame shown at every 0.05 seconds for one second.

11.3 Add a second `AnimatedSprite` to `sprites.py` that follows the first, and make it draw behind or in front of the first by y-sorting. Check visually (or by printing the draw order) that the order swaps when they cross.

11.4 Write a particle system: on each frame, emit 5 particles at a point with random velocities, apply gravity, shrink each particle over a 1-second lifetime, and remove dead ones. Keep the particles in a pool of 300. Print the number of live particles after each of the first ten frames.

11.5 Render a 320×180 scene to an off-screen surface and display it scaled 3× in a 960×540 window using `pygame.transform.scale`. Draw the same scene directly at 960×540 using shapes three times larger, and compare how the two look. Which is better for pixel art, and why?
