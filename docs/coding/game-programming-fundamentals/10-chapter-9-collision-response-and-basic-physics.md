# Chapter 9: Collision response and basic physics


Chapter 8 told you that two things overlap, in which direction and by how much. This chapter decides what happens next. It covers the basic physics of moving bodies, the two halves of a physical collision response (separating the objects and changing their velocities), and the very different, deliberately unrealistic movement code that most platformers and top-down games use for their characters.

## 9.1 Bodies, forces and integration

A physics **body** has, at minimum, a position, a velocity and a mass. Each step:

1. Add up the **forces** on it: gravity, thrust, drag, springs.
2. Turn force into **acceleration** with Newton's second law, a = F / m.
3. **Integrate**: change the velocity by the acceleration and the position by the velocity.

Section 2.3 showed that the order inside step 3 matters. **Semi-implicit Euler**, velocity first and then position with the new velocity, is stable for games, cheap, and what Box2D and most game engines use:

```text
velocity += acceleration * dt
position += velocity * dt
```

It is convenient to store **inverse mass** (1 / m) rather than mass. Multiplying by it is cheaper than dividing, and a static, immovable object simply has inverse mass 0: every formula below then leaves it untouched without special cases.

Two simple forces cover most needs:

- **Gravity** is constant acceleration, so it is applied directly to velocity regardless of mass: `vy += g * dt`.
- **Drag** or **damping** slows things down. Realistic air drag grows with the square of speed, but games usually use linear damping, multiplying velocity by a factor slightly under 1 each step. Like the lerp in Section 3.8, that factor depends on the step size; with a fixed timestep (Chapter 2) it does not matter, otherwise use `velocity *= exp(-damping * dt)`.

## 9.2 Step one of a response: separate the objects

When two bodies overlap, the first job is to move them apart along the contact normal by the penetration depth. If both can move, share the correction in proportion to their inverse masses, so a heavy crate barely moves and a light ball moves almost all the way:

```text
total = inv_mass_a + inv_mass_b
a.position += normal * depth * (inv_mass_a / total)
b.position -= normal * depth * (inv_mass_b / total)
```

(Here the normal points from b towards a, as in Chapter 8.) Correcting the full depth at once can make resting stacks jitter, so physics engines usually correct only a fraction, often around 20 to 80 per cent, per step, and allow a small **slop** (a millimetre or a pixel or so) of overlap without correcting. This technique is sometimes called **Baumgarte stabilisation**, after Joachim Baumgarte's 1972 method for keeping simulated mechanical systems on their constraints.

## 9.3 Step two: change the velocities with an impulse

Separating the objects is not enough: if they are still moving towards each other, they will overlap again next step. The second job is to change their velocities. Real collisions apply a huge force for a tiny time; games model that as an **impulse**, an instant change in momentum.

The quantity that matters is the **relative velocity along the normal**:

```text
v_rel = (velocity_a - velocity_b) · normal
```

If v_rel is positive, the bodies are already separating, so do nothing. Otherwise apply an impulse of size

```text
j = -(1 + e) * v_rel / (inv_mass_a + inv_mass_b)
velocity_a += normal * j * inv_mass_a
velocity_b -= normal * j * inv_mass_b
```

where **e** is the **coefficient of restitution**: 0 for a perfectly dead collision (clay), 1 for a perfectly bouncy one, and something like 0.5 to 0.8 for a rubber ball. This formula conserves momentum, and with e = 1 it also conserves kinetic energy.

```python
# file: impulse.py
def resolve(a, b, nx, ny, depth, restitution=1.0, correction=0.8):
    """a and b are dicts with x, y, vx, vy, inv_mass. Normal (nx, ny) points from b to a."""
    total = a["inv_mass"] + b["inv_mass"]
    if total == 0:
        return                                            # two immovable objects
    # 1. positional correction
    share = depth * correction / total
    a["x"] += nx * share * a["inv_mass"]
    a["y"] += ny * share * a["inv_mass"]
    b["x"] -= nx * share * b["inv_mass"]
    b["y"] -= ny * share * b["inv_mass"]
    # 2. impulse along the normal
    v_rel = (a["vx"] - b["vx"]) * nx + (a["vy"] - b["vy"]) * ny
    if v_rel > 0:
        return                                            # already separating
    j = -(1 + restitution) * v_rel / total
    a["vx"] += nx * j * a["inv_mass"]
    a["vy"] += ny * j * a["inv_mass"]
    b["vx"] -= nx * j * b["inv_mass"]
    b["vy"] -= ny * j * b["inv_mass"]


def body(x, vx, mass):
    return {"x": x, "y": 0.0, "vx": vx, "vy": 0.0, "inv_mass": 0.0 if mass is None else 1 / mass}


def momentum(*bodies):
    return sum(b["vx"] / b["inv_mass"] for b in bodies if b["inv_mass"])
```

```python
from impulse import body, momentum, resolve

cases = [
    ("equal masses, e=1", 1, 1, 1.0),
    ("equal masses, e=0", 1, 1, 0.0),
    ("light hits heavy, e=1", 1, 4, 1.0),
]
for label, ma, mb, e in cases:
    a = body(0.0, 5.0, ma)        # moving right
    b = body(1.9, 0.0, mb)        # at rest, slightly overlapping
    before = momentum(a, b)
    resolve(b, a, 1.0, 0.0, 0.1, restitution=e)   # normal from a to b: +x
    print(f"{label:22}: a.vx={a['vx']:+.2f} b.vx={b['vx']:+.2f} "
          f"momentum {before:.2f} -> {momentum(a, b):.2f}")

ball = body(0.0, -6.0, 1)
wall = body(-1.0, 0.0, None)                           # immovable: mass None
resolve(ball, wall, 1.0, 0.0, 0.05, restitution=0.5)
print(f"ball off a wall, e=0.5: vx={ball['vx']:+.2f}, wall vx={wall['vx']:+.2f}")
```

Output:

```text
equal masses, e=1     : a.vx=+0.00 b.vx=+5.00 momentum 5.00 -> 5.00
equal masses, e=0     : a.vx=+2.50 b.vx=+2.50 momentum 5.00 -> 5.00
light hits heavy, e=1 : a.vx=-3.00 b.vx=+2.00 momentum 5.00 -> 5.00
ball off a wall, e=0.5: vx=+3.00, wall vx=+0.00
```

The results match what you would see on a billiard table. Equal masses with e = 1 swap velocities: the moving ball stops dead and the other leaves at full speed. With e = 0 they move off together at half speed. A light ball bounces back off a heavy one. Momentum is the same before and after in every case, and the immovable wall takes no velocity at all, because its inverse mass is 0.

## 9.4 Friction

Restitution handles the part of the velocity along the normal. **Friction** handles the part along the surface, the **tangent**. A simple model, close to what physics engines use:

1. Find the tangent component of the relative velocity: subtract the normal part from it.
2. Apply an impulse against it, with size limited to μ times the normal impulse j, where μ (mu) is the **coefficient of friction**: 0 for ice, around 0.5 for rubber on wood, near 1 for very grippy surfaces.

This is **Coulomb friction**: friction can stop sliding but can never push harder than μ times how hard the surfaces are pressed together. Exercise 9.3 asks you to add it to `resolve`.

## 9.5 Many bodies at once

With many objects touching (a stack of crates, a pile of balls), resolving each contact once is not enough: pushing one pair apart pushes another pair together. Physics engines loop over all contacts several times per step, each pass refining the impulses, until they converge. Erin Catto, the author of Box2D, calls this approach **sequential impulses**, and his GDC presentations are the standard introduction. Engines add many refinements on top: warm starting from the previous step's impulses, **sleeping** bodies that have stopped moving so they cost nothing, joints and motors, and continuous collision for fast objects.

That is the point to stop writing your own physics. A small rigid-body engine for circles and boxes is a rewarding weekend project, and the *Real-Time Collision Detection* and Box2D references in Appendix C show how. For a real game, use a physics library and spend your time on the game: in Python, pymunk (a wrapper around the Chipmunk2D engine) works well with pygame; Box2D sits inside many 2D engines; and Unity's and Godot's built-in physics, Jolt and PhysX cover 3D.

## 9.6 Character movement is not physics

Here is a surprise for many new game programmers: the player character in most platformers and top-down games is **not** a physics body. Realistic physics feels terrible to control. A real person cannot change direction in mid-air, accelerates slowly and slides on slopes. Players expect instant response, precise jumps, and to stop exactly where they let go.

So character controllers are usually **kinematic**: the game sets the velocity directly from input and game rules, moves the character, and then resolves collisions against the level by simply stopping or sliding, with no impulses or bounces. Engines name the three kinds of body:

| Kind | Moved by | Examples | Unity / Godot |
| --- | --- | --- | --- |
| **Static** | nothing; never moves | floors, walls | collider without a Rigidbody / `StaticBody2D`, `StaticBody3D` |
| **Kinematic** | your code | player characters, moving platforms | kinematic Rigidbody or CharacterController / `CharacterBody2D` with `move_and_slide()` |
| **Dynamic** | the physics engine | crates, barrels, ragdolls, balls | Rigidbody / `RigidBody2D`, `RigidBody3D` |

## 9.7 Moving and colliding one axis at a time

The classic way to move a box-shaped character through a tile map is to move along one axis, resolve collisions on that axis, then do the same for the other axis. Moving on both at once and resolving afterwards gets corners wrong: you cannot tell whether a diagonal overlap with a block means you hit its side or its top. Splitting the axes makes the answer obvious.

```python
TILE = 16
LEVEL = [
    "..........",
    "..........",
    "......#...",
    "......#...",
    "##########",
]


def solid_tiles_near(x, y, w, h):
    for row in range(int(y // TILE), int((y + h) // TILE) + 1):
        for col in range(int(x // TILE), int((x + w) // TILE) + 1):
            if 0 <= row < len(LEVEL) and 0 <= col < len(LEVEL[0]) and LEVEL[row][col] == "#":
                yield (col * TILE, row * TILE, TILE, TILE)


def overlaps(x, y, w, h, t):
    tx, ty, tw, th = t
    return x < tx + tw and tx < x + w and y < ty + th and ty < y + h


class Player:
    W, H = 12, 14

    def __init__(self, x, y):
        self.x, self.y, self.vx, self.vy = x, y, 0.0, 0.0
        self.on_ground = False

    def move(self, dt):
        # Horizontal
        self.x += self.vx * dt
        for t in solid_tiles_near(self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                if self.vx > 0:
                    self.x = t[0] - self.W           # hit a wall on the right
                elif self.vx < 0:
                    self.x = t[0] + t[2]             # hit a wall on the left
                self.vx = 0.0
        # Vertical
        self.y += self.vy * dt
        self.on_ground = False
        for t in solid_tiles_near(self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                if self.vy > 0:
                    self.y = t[1] - self.H           # landed
                    self.on_ground = True
                elif self.vy < 0:
                    self.y = t[1] + t[3]             # bumped head
                self.vy = 0.0


GRAVITY, STEP = 900.0, 1 / 60
p = Player(20, 10)
for step in range(60):
    p.vx = 120.0                                     # holding right
    p.vy += GRAVITY * STEP
    p.move(STEP)
    if step % 10 == 9:
        print(f"step {step + 1:2}: x={p.x:6.2f} y={p.y:6.2f} on_ground={p.on_ground}")
```

Output:

```text
step 10: x= 40.00 y= 23.75 on_ground=False
step 20: x= 60.00 y= 50.00 on_ground=True
step 30: x= 80.00 y= 50.00 on_ground=True
step 40: x= 84.00 y= 50.00 on_ground=True
step 50: x= 84.00 y= 50.00 on_ground=True
step 60: x= 84.00 y= 50.00 on_ground=True
```

The player falls, lands on the floor (y = 64 − 14 = 50), walks right, and is stopped by the wall at x = 96, flush against it (96 − 12 = 84). Two details are worth noticing. Setting `on_ground` only when a downward move is stopped is the standard ground check, and it is what the coyote-time timer of Section 5.6 reads. And because gravity keeps pushing down every step, the player is resolved against the floor every step, which keeps `on_ground` reliable.

This simple version can still tunnel if the player moves more than a tile in one step. Clamp the maximum fall speed (most platformers do this for game-feel reasons anyway) or split large moves into tile-sized sub-steps.

## 9.8 Sliding along walls and slopes

For top-down games and 3D characters, the usual response to hitting a wall is to **slide**: keep the part of the velocity along the wall and remove the part into it. With the contact normal n:

```text
velocity = velocity - n * min(0, velocity · n)
```

The `min(0, ...)` means you only remove motion *into* the surface, never motion away from it. This one line is the heart of Godot's `move_and_slide()` and most character controllers. Engines repeat it a few times per step, because sliding along one wall can push you into another in a corner. Slopes are the same formula with a tilted normal, plus a rule about which slopes count as floor (Godot's `floor_max_angle`, Unity's `slopeLimit`).

## 9.9 A complete example: bouncing balls

This pygame program puts the pieces together: dynamic balls with gravity, wall bounces, ball-against-ball impulses and positional correction, all on a fixed timestep.

```python
# file: balls.py
import math
import random

import pygame

from impulse import resolve

W, H = 640, 360
STEP = 1 / 120
GRAVITY = 600.0
rng = random.Random(3)

balls = []
for _ in range(25):
    r = rng.uniform(8, 18)
    balls.append({"x": rng.uniform(r, W - r), "y": rng.uniform(r, H / 2), "r": r,
                  "vx": rng.uniform(-150, 150), "vy": 0.0, "inv_mass": 1 / (r * r)})


def physics_step():
    for b in balls:
        b["vy"] += GRAVITY * STEP
        b["x"] += b["vx"] * STEP
        b["y"] += b["vy"] * STEP
        if b["x"] < b["r"] or b["x"] > W - b["r"]:           # side walls
            b["x"] = min(max(b["x"], b["r"]), W - b["r"])
            b["vx"] *= -0.9
        if b["y"] > H - b["r"]:                              # floor
            b["y"] = H - b["r"]
            b["vy"] *= -0.7
    for i in range(len(balls)):                              # every pair: fine for 25 balls
        for j in range(i + 1, len(balls)):
            a, b = balls[i], balls[j]
            dx, dy = a["x"] - b["x"], a["y"] - b["y"]
            dist = math.hypot(dx, dy)
            if 0 < dist < a["r"] + b["r"]:
                resolve(a, b, dx / dist, dy / dist, a["r"] + b["r"] - dist, restitution=0.8)


pygame.init()
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
accumulator = 0.0
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    accumulator += min(clock.tick(60) / 1000, 0.25)
    while accumulator >= STEP:
        physics_step()
        accumulator -= STEP
    screen.fill((18, 20, 28))
    for b in balls:
        pygame.draw.circle(screen, (240, 170, 80), (int(b["x"]), int(b["y"])), int(b["r"]))
    pygame.display.flip()
pygame.quit()
```

Mass here is proportional to area (r²), so big balls shove small ones aside. Exercise 9.5 asks you to replace the every-pair loop with the spatial hash from Chapter 8 and see how many balls you can add.

## Common mistakes

- **Only separating, never changing velocity,** so objects sink into each other every step.
- **Only changing velocity, never separating,** so resting objects slowly sink into floors.
- **Applying the impulse when bodies are already separating,** which glues them together.
- **Storing mass instead of inverse mass,** and then dividing by zero for static objects.
- **Using realistic physics for the player character,** and getting floaty, unresponsive controls.
- **Resolving both axes at once** in tile collisions, so characters snag on the seams between floor tiles.
- **Writing your own physics engine for a game** that needed an off-the-shelf one.

## Summary

- Bodies integrate forces into velocity and velocity into position with semi-implicit Euler.
- A collision response separates the bodies along the normal and applies an impulse that respects restitution and friction.
- Inverse mass makes static objects fall out of the formulas naturally.
- Stacks and piles need iterative solvers; use a physics library for those.
- Player characters are usually kinematic: move per axis against tiles, or slide along contact normals.

## Exercises

9.1 Using `resolve`, collide a ball of mass 2 moving at +3 with a ball of mass 1 moving at −3, with e = 1. Check by hand that momentum and kinetic energy (½ m v²) are both conserved.

9.2 A ball falls from rest, 100 pixels above the floor, with gravity 900 and restitution 0.6. Simulate it with a fixed step of 1/120 s and print the height of the first three bounces. What is the ratio between successive bounce heights, and why is it about e²?

9.3 Add Coulomb friction to `resolve`: after the normal impulse, compute the tangent direction and apply a friction impulse limited to `mu * j`. Show a box sliding along a static floor coming to rest faster with μ = 0.8 than with μ = 0.1.

9.4 Extend the tile `Player` with jumping: if `on_ground` and the jump input is pressed, set `vy = -250`. Work out the jump height from v² / (2g), then show in the simulation that the player can jump onto a ledge one tile high but not onto one three tiles high.

9.5 Replace the every-pair loop in `balls.py` with a spatial hash (Section 8.8). Time 300 physics steps with 25, 100 and 400 balls for both versions using `time.perf_counter`, and print the results.
