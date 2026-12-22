# Chapter 10: Cameras


The camera decides what the player sees, and players feel it constantly even when they never think about it. A camera that lags too far behind makes a game feel sluggish; one that is locked rigidly to the player makes every small hop jerk the whole screen; one that shows too little ahead of a fast character makes the player crash into things they could not see. This chapter builds a 2D camera from the transforms of Chapter 4, adds the techniques that make cameras feel good, and then outlines how 3D cameras differ.

## 10.1 The camera is a transform

In a 2D game the camera is simply a position in the world (and optionally a zoom and a rotation). Drawing an object means converting its world position into screen pixels:

```text
screen = (world − camera_position) × zoom + screen_centre
```

That is the `world_to_screen` matrix of Section 4.6, written out. Going the other way, for mouse clicks, inverts it:

```text
world = (screen − screen_centre) / zoom + camera_position
```

This book keeps `camera_position` at the **centre** of the view, which makes following and zooming simple. Some libraries use the top-left corner instead; the difference is just the `screen_centre` term.

```python
# file: camera.py
import math


class Camera2D:
    def __init__(self, view_w, view_h, x=0.0, y=0.0, zoom=1.0):
        self.view_w, self.view_h = view_w, view_h
        self.x, self.y, self.zoom = x, y, zoom
        self.bounds = None                 # (left, top, right, bottom) of the level
        self.shake_x = self.shake_y = 0.0

    def world_to_screen(self, wx, wy):
        sx = (wx - self.x - self.shake_x) * self.zoom + self.view_w / 2
        sy = (wy - self.y - self.shake_y) * self.zoom + self.view_h / 2
        return sx, sy

    def screen_to_world(self, sx, sy):
        return ((sx - self.view_w / 2) / self.zoom + self.x,
                (sy - self.view_h / 2) / self.zoom + self.y)

    def visible_rect(self, margin=0.0):
        half_w = self.view_w / 2 / self.zoom + margin
        half_h = self.view_h / 2 / self.zoom + margin
        return (self.x - half_w, self.y - half_h, 2 * half_w, 2 * half_h)

    def clamp_to_bounds(self):
        if self.bounds is None:
            return
        left, top, right, bottom = self.bounds
        half_w = self.view_w / 2 / self.zoom
        half_h = self.view_h / 2 / self.zoom
        # if the level is smaller than the view, centre on it
        self.x = (left + right) / 2 if right - left < 2 * half_w else min(max(self.x, left + half_w), right - half_w)
        self.y = (top + bottom) / 2 if bottom - top < 2 * half_h else min(max(self.y, top + half_h), bottom - half_h)

    def follow(self, tx, ty, dt, dead_w=0.0, dead_h=0.0, rate=None):
        """Move towards a target, ignoring movement inside a dead zone."""
        goal_x, goal_y = self.x, self.y
        if tx < self.x - dead_w / 2:
            goal_x = tx + dead_w / 2
        elif tx > self.x + dead_w / 2:
            goal_x = tx - dead_w / 2
        if ty < self.y - dead_h / 2:
            goal_y = ty + dead_h / 2
        elif ty > self.y + dead_h / 2:
            goal_y = ty - dead_h / 2
        if rate is None:                    # snap
            self.x, self.y = goal_x, goal_y
        else:                               # frame-rate independent smoothing (Section 3.8)
            t = 1 - math.exp(-rate * dt)
            self.x += (goal_x - self.x) * t
            self.y += (goal_y - self.y) * t
        self.clamp_to_bounds()
```

## 10.2 Following the player

There are three common ways to follow, and most games blend them.

**Hard lock.** The camera is always exactly on the player. Simple and readable, but every small movement, including a jump or a recoil, moves the whole world on screen, which is tiring to watch.

**Dead zone (window).** The player can move freely inside a rectangle in the middle of the screen; the camera only moves when the player pushes against the rectangle's edge. Small hops and shuffles leave the camera still. Many platformers use a dead zone that is wide horizontally and narrow vertically, and some only move the camera vertically when the player lands on a new platform height (sometimes called platform snapping).

**Smoothing.** Instead of jumping to its goal, the camera moves a fraction of the way each frame, so it eases in and out. Use the exponential form from Section 3.8 so it feels the same at any frame rate.

```python
from camera import Camera2D

cam = Camera2D(320, 180, x=100, y=100)
dt = 1 / 60
player_x = 100.0
print("dead zone 80 px wide, smoothing rate 8 per second:")
for frame in range(1, 61):
    player_x += 200 * dt if frame <= 30 else 0.0     # run right for half a second, then stop
    cam.follow(player_x, 100, dt, dead_w=80, rate=8.0)
    if frame % 10 == 0:
        print(f"  frame {frame:2}: player {player_x:6.1f}  camera {cam.x:6.1f}  "
              f"player on screen at x={cam.world_to_screen(player_x, 100)[0]:5.1f}")
```

Output:

```text
dead zone 80 px wide, smoothing rate 8 per second:
  frame 10: player  133.3  camera  100.0  player on screen at x=193.3
  frame 20: player  166.7  camera  111.3  player on screen at x=215.3
  frame 30: player  200.0  camera  138.7  player on screen at x=221.3
  frame 40: player  200.0  camera  154.4  player on screen at x=205.6
  frame 50: player  200.0  camera  158.5  player on screen at x=201.5
  frame 60: player  200.0  camera  159.6  player on screen at x=200.4
```

At first the player moves inside the dead zone and the camera does not move at all. Once the player passes 40 pixels right of centre, the camera starts to follow, lagging a little because of smoothing. When the player stops, the camera eases to a halt with the player resting at the dead zone's right edge, 40 pixels right of the screen centre (x = 200 on a 320-pixel view).

## 10.3 Looking ahead

A player running right needs to see more of what is to the right. **Look-ahead** offsets the camera's target in the direction of movement: target = player position + velocity × some fraction of a second, or a fixed offset in the facing direction. Smooth the look-ahead itself, or turning round makes the camera lurch. The same idea in a twin-stick shooter shifts the camera towards the aiming direction or the mouse cursor.

Other refinements, from the same family: frame several important things at once (two players, or the player and a boss) by targeting their average position and zooming out to fit them; and let level designers place **camera zones** that change framing or lock the camera in specific rooms. Itay Keren's GDC talk "Scroll Back: The Theory and Practice of Cameras in Side-Scrollers" catalogues dozens of such techniques from shipped games.

## 10.4 Keeping inside the level

Players should not see past the edge of the world. After following, clamp the camera so its view rectangle stays within the level bounds. If the level is smaller than the view in some direction, centre the camera on it instead, as `clamp_to_bounds` does.

```python
from camera import Camera2D

cam = Camera2D(320, 180)
cam.bounds = (0, 0, 1000, 180)          # a long, one-screen-high level
for px in (20, 500, 990):
    cam.follow(px, 50, 1 / 60)          # snap (no dead zone, no smoothing)
    left, top, w, h = cam.visible_rect()
    print(f"player at {px:4}: camera centre ({cam.x:.0f}, {cam.y:.0f}), "
          f"view {left:.0f}..{left + w:.0f}")
```

Output:

```text
player at   20: camera centre (160, 90), view 0..320
player at  500: camera centre (500, 90), view 340..660
player at  990: camera centre (840, 90), view 680..1000
```

Near the left and right ends the camera stops moving and the player walks towards the screen edge, which is what players expect. The level is exactly one view high, so the camera's y stays fixed at its centre.

## 10.5 Zoom

Zoom scales world distances on screen. Zooming in by 2 shows half as much of the world in each direction. Two things go wrong easily. First, zoom about the right point: changing `zoom` with the camera position at the view's centre zooms about the centre; to zoom towards the mouse cursor (as strategy games do), record the world point under the cursor, change the zoom, then move the camera so that the same world point is under the cursor again. Second, pixel art scaled by non-integer amounts looks uneven, because some source pixels become two screen pixels wide and others three. For pixel art, render the game at its native low resolution to an off-screen surface and scale that surface up by a whole number.

## 10.6 Screen shake

A small, brief shake when something big happens (an explosion, a heavy landing, taking damage) is one of the cheapest ways to make a game feel powerful. Squirrel Eiserloh's GDC talk "Math for Game Programmers: Juicing Your Cameras With Math" popularised a clean approach:

1. Keep a **trauma** value between 0 and 1. Events add to it (a small hit +0.3, an explosion +0.6), capped at 1.
2. Trauma decays steadily over time.
3. The shake amount is trauma squared (or cubed), so small trauma barely shakes and large trauma shakes hard, and the falloff feels natural.
4. Offset the camera by the maximum offset × shake × a noise value between −1 and 1. Smooth noise (such as Perlin noise) looks better than pure random numbers, which jitter; a sum of sine waves is a cheap stand-in.

Apply the shake as a separate offset when drawing, never by moving the camera's real position, or the follow logic will fight it.

```python
import math

from camera import Camera2D


class Shake:
    def __init__(self, max_offset=12.0, decay=1.5):
        self.trauma, self.max_offset, self.decay, self.time = 0.0, max_offset, decay, 0.0

    def add(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def update(self, cam, dt):
        self.time += dt
        self.trauma = max(0.0, self.trauma - self.decay * dt)
        if self.trauma == 0:
            cam.shake_x = cam.shake_y = 0.0
            return
        amount = self.trauma ** 2
        noise_x = math.sin(self.time * 37.0) * 0.6 + math.sin(self.time * 71.0 + 1.3) * 0.4
        noise_y = math.sin(self.time * 43.0 + 2.1) * 0.6 + math.sin(self.time * 89.0 + 0.4) * 0.4
        cam.shake_x = self.max_offset * amount * noise_x
        cam.shake_y = self.max_offset * amount * noise_y


cam = Camera2D(320, 180)
shake = Shake()
shake.add(0.8)                                   # an explosion
for window in range(6):
    start = shake.trauma
    biggest = 0.0
    for _ in range(10):                          # 10 frames = 1/6 of a second
        shake.update(cam, 1 / 60)
        biggest = max(biggest, abs(cam.shake_x), abs(cam.shake_y))
    print(f"from t={window / 6:4.2f}s: trauma {start:.2f}, largest offset {biggest:5.2f} px")
```

Output:

```text
from t=0.00s: trauma 0.80, largest offset  5.89 px
from t=0.17s: trauma 0.55, largest offset  2.45 px
from t=0.33s: trauma 0.30, largest offset  0.62 px
from t=0.50s: trauma 0.05, largest offset  0.00 px
from t=0.67s: trauma 0.00, largest offset  0.00 px
from t=0.83s: trauma 0.00, largest offset  0.00 px
```

Because the shake uses trauma squared, it dies away faster than the trauma itself: over the first third of a second trauma falls from 0.80 to 0.30, while the largest offset falls from about 6 pixels to under 1. Give players a setting to reduce or turn off screen shake. It causes discomfort for some people, and accessibility guidelines recommend the option.

## 10.7 Parallax and layers

Distant scenery should scroll more slowly than the foreground. **Parallax scrolling** draws each background layer with the camera position multiplied by a factor: 0 for a sky that never moves, 0.2 for far mountains, 0.5 for nearer hills, 1.0 for the play area, and more than 1 for foreground objects that rush past. It is a single multiplication per layer and gives a strong sense of depth.

```python
# file: parallax.py
import pygame

from camera import Camera2D

W, H = 640, 360
pygame.init()
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
cam = Camera2D(W, H, x=W / 2, y=H / 2)
cam.bounds = (0, 0, 4000, H)

layers = [  # (parallax factor, colour, spacing, height)
    (0.2, (40, 50, 80), 300, 160),
    (0.5, (60, 80, 110), 180, 100),
    (1.0, (90, 130, 90), 120, 40),
]
player_x = W / 2
running = True
while running:
    dt = clock.tick(60) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    player_x = min(player_x + 240 * dt, 4000)
    cam.follow(player_x, H / 2, dt, dead_w=120, rate=6.0)

    screen.fill((15, 18, 30))
    for factor, colour, spacing, height in layers:
        offset = (cam.x - W / 2) * factor           # this layer's own scroll amount
        first = int(offset // spacing) - 1
        for i in range(first, first + W // spacing + 3):
            x = i * spacing - offset
            pygame.draw.rect(screen, colour, (x, H - height, spacing * 0.6, height))
    sx, sy = cam.world_to_screen(player_x, H - 60)
    pygame.draw.rect(screen, (240, 200, 80), (sx - 10, sy - 20, 20, 40))
    pygame.display.flip()
pygame.quit()
```

Each layer only draws the shapes that fall inside the screen, which is **culling**: there is no point drawing what the camera cannot see. `visible_rect` gives the world-space area to test objects against, usually with a small margin so large sprites near the edge are not cut off.

## 10.8 Cameras in 3D

A 3D camera is still a transform, its inverse is still the view matrix, and following, smoothing, look-ahead and shake all carry over. Three things are new.

**Projection.** A perspective camera makes distant things smaller by dividing by depth. For a point in camera space at depth z (distance in front of the camera), with a vertical **field of view** (FOV) θ and a screen h pixels high:

```text
focal = (h / 2) / tan(θ / 2)
screen_x = centre_x + focal × x / z
screen_y = centre_y − focal × y / z
```

(The minus sign converts camera space, where y points up, into screen space, where y points down.) The real pipeline uses a 4×4 **projection matrix** that also maps depth into a range for the depth buffer, between a **near plane** and a **far plane**; the *Building 3D Browser Games with three.js* book shows it in `THREE.PerspectiveCamera`. An **orthographic** camera skips the division, so size does not change with distance, which is how most 2D games, strategy maps and isometric games are drawn.

```python
import math


def project(x, y, z, fov_deg=60, screen_w=640, screen_h=360):
    focal = (screen_h / 2) / math.tan(math.radians(fov_deg) / 2)
    return screen_w / 2 + focal * x / z, screen_h / 2 - focal * y / z


for z in (5, 10, 20):
    left = project(-1, 1, z)
    right = project(1, 1, z)
    print(f"a 2 m wide sign at {z:2} m: from x={left[0]:6.1f} to x={right[0]:6.1f} "
          f"({right[0] - left[0]:5.1f} px wide), top edge at y={left[1]:.1f}")
```

Output:

```text
a 2 m wide sign at  5 m: from x= 257.6 to x= 382.4 (124.7 px wide), top edge at y=117.6
a 2 m wide sign at 10 m: from x= 288.8 to x= 351.2 ( 62.4 px wide), top edge at y=148.8
a 2 m wide sign at 20 m: from x= 304.4 to x= 335.6 ( 31.2 px wide), top edge at y=164.4
```

Doubling the distance halves the size on screen, exactly as the division predicts.

**Third-person cameras** orbit the player at a distance, controlled by yaw and pitch from the right stick or mouse. The essential extra step is **camera collision**: ray cast (Section 8.6) from the player to the desired camera position, and if a wall is in the way, move the camera in front of it. Without this, the camera ends up inside walls. Clamp pitch so the camera cannot flip over the top.

**First-person cameras** sit at the character's eye position. Mouse movement changes yaw and pitch directly (without `dt`, as Section 5.4 explained), and the pitch is clamped to about ±89° to avoid the gimbal lock problems of Section 4.9.

## Common mistakes

- **Moving the camera inside the fixed physics step only,** so it judders relative to an interpolated player. Update the camera once per rendered frame, after interpolation.
- **Following with a frame-dependent lerp,** so the camera feels different at different frame rates.
- **Rounding positions inconsistently,** which makes sprites jitter by a pixel relative to each other. Round the camera once, or render at native resolution and scale up.
- **Shaking the real camera position,** so the follow logic fights the shake.
- **No bounds clamping,** showing the empty void beyond the level.
- **No collision for 3D cameras,** putting the camera inside walls.

## Summary

- A 2D camera is a position, zoom and rotation; `world_to_screen` and its inverse convert between spaces.
- Dead zones stop small movements from shaking the view; exponential smoothing eases the camera.
- Look ahead in the direction of travel; clamp to the level bounds.
- Trauma-based shake, applied as a draw-time offset, adds impact; make it optional.
- Parallax layers scroll at different rates; cull what the camera cannot see.
- 3D cameras add perspective projection, orbit controls and collision.

## Exercises

10.1 Using `Camera2D`, a camera at (500, 300) with zoom 2 on a 640×360 screen: where does world point (520, 280) appear? Which world point is under a click at the top-left corner? Check that `screen_to_world(world_to_screen(p))` returns p.

10.2 Add look-ahead to the follow example: target `player_x + vx * 0.3`, and smooth the look-ahead separately with a rate of 4. Print the camera positions and compare how far ahead of the player the camera sits while running.

10.3 Write `zoom_at(cam, sx, sy, new_zoom)` that changes the zoom while keeping the world point under screen position (sx, sy) fixed. Test that the world point under the mouse is the same before and after.

10.4 Change `Shake` to use trauma cubed instead of squared. Print the offsets for the same explosion. How does the shake's feel change, especially at the end?

10.5 Using `project`, at what distance does a 1.8-metre-tall person appear exactly 100 pixels tall with a 60° vertical FOV on a 360-pixel-high screen? Solve it by algebra, then check by projecting.
