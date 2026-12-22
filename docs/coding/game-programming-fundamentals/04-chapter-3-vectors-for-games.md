# Chapter 3: Vectors for games


Almost every question a game asks about space is a vector question. Where is the enemy relative to me? Which way is it facing? Can it see me? How fast is the ball going, and where does it go after it hits the wall? This chapter builds a small vector class from scratch, so you know exactly what each operation does, and then uses it to answer those questions. Later chapters reuse the class.

## 3.1 Points, vectors and scalars

A **scalar** is a plain number: a speed of 5, a mass of 2 kilograms, a time of 0.016 seconds.

A **vector** has a size and a direction. In 2D it is a pair of numbers (x, y); in 3D a triple (x, y, z). Games use vectors for two different kinds of thing:

- **Positions** (points): where something is, measured from an origin. "The player is at (120, 80)."
- **Displacements** and rates: how far and which way. "Move 3 right and 4 up", a velocity of (300, 0) pixels per second, a force, a direction to face.

The numbers look the same, but the meaning differs, and the difference matters in Chapter 4: you can rotate a direction without moving it, but moving a position changes it. Subtracting two positions gives a displacement; adding a displacement to a position gives a new position; adding two positions together means nothing.

> **Screen coordinates.** In pygame and most 2D libraries, x grows to the right and **y grows downwards**, with (0, 0) at the top-left corner. Mathematics textbooks draw y growing upwards. This book uses the screen convention for 2D, and Chapter 4 shows how to convert. Keep it in mind whenever an angle seems to turn the wrong way.

## 3.2 A vector class

Python's dataclasses make a clean, immutable vector. Operator methods let you write `a + b` and `v * 2` the way you would on paper.

```python
# file: vec2.py
"""A small immutable 2D vector for games."""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec2:
    x: float = 0.0
    y: float = 0.0

    # Arithmetic
    def __add__(self, other: Vec2) -> Vec2:
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vec2) -> Vec2:
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, k: float) -> Vec2:
        return Vec2(self.x * k, self.y * k)

    __rmul__ = __mul__

    def __truediv__(self, k: float) -> Vec2:
        return Vec2(self.x / k, self.y / k)

    def __neg__(self) -> Vec2:
        return Vec2(-self.x, -self.y)

    # Size and direction
    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def length_squared(self) -> float:
        return self.x * self.x + self.y * self.y

    def normalized(self) -> Vec2:
        n = self.length()
        return Vec2(0.0, 0.0) if n == 0 else self / n

    # Products
    def dot(self, other: Vec2) -> float:
        return self.x * other.x + self.y * other.y

    def cross(self, other: Vec2) -> float:
        """The 2D 'perp-dot' product: the z part of a 3D cross product."""
        return self.x * other.y - self.y * other.x

    # Handy helpers
    def perpendicular(self) -> Vec2:
        return Vec2(-self.y, self.x)

    def angle(self) -> float:
        """Angle in radians from the +x axis."""
        return math.atan2(self.y, self.x)

    def rotated(self, radians: float) -> Vec2:
        c, s = math.cos(radians), math.sin(radians)
        return Vec2(self.x * c - self.y * s, self.x * s + self.y * c)

    def lerp(self, other: Vec2, t: float) -> Vec2:
        return self + (other - self) * t

    def reflect(self, normal: Vec2) -> Vec2:
        """Bounce this vector off a surface with the given unit normal."""
        return self - normal * (2 * self.dot(normal))

    def __repr__(self) -> str:
        return f"Vec2({self.x:g}, {self.y:g})"


if __name__ == "__main__":
    a, b = Vec2(3, 4), Vec2(1, -2)
    print(a + b, a - b, a * 2, a.length())
```

Output:

```text
Vec2(4, 2) Vec2(2, 6) Vec2(6, 8) 5.0
```

The class is **immutable** (`frozen=True`): every operation returns a new vector and none changes the old one. That avoids a common bug where two objects share one position vector and moving one moves the other. Real engines often use mutable vectors for speed, and pygame provides a fast mutable one, `pygame.math.Vector2`, with nearly the same methods. Use it in real pygame projects; this book uses `Vec2` so you can see the arithmetic.

## 3.3 Adding, subtracting and scaling

Adding vectors joins them head to tail. Moving an object is position plus velocity times time:

```python
from vec2 import Vec2

position = Vec2(100, 200)
velocity = Vec2(300, -150)          # pixels per second: right and up (y grows downwards)
dt = 1 / 60

for _ in range(3):
    position = position + velocity * dt
    print(position)
```

Output:

```text
Vec2(105, 197.5)
Vec2(110, 195)
Vec2(115, 192.5)
```

Subtracting gives the displacement **from** one point **to** another: `target - me` points from me to the target. Get the order backwards and enemies run away from the player instead of towards them.

## 3.4 Length, distance and normalising

The **length** (or magnitude) of (x, y) is √(x² + y²), by Pythagoras. The distance between two points is the length of their difference.

Comparing distances does not need the square root. If you only want to know whether the enemy is within 200 pixels, compare `length_squared()` with 200² = 40000. The square root is cheap on modern hardware, but in a loop over thousands of objects the habit adds up, and it avoids floating-point noise in comparisons.

A **unit vector** has length 1 and represents a pure direction. **Normalising** divides a vector by its length. The usual pattern for "move towards a target at a fixed speed" is:

```python
from vec2 import Vec2

me = Vec2(0, 0)
target = Vec2(30, 40)
speed = 10.0

to_target = target - me
print("distance:", to_target.length())
direction = to_target.normalized()
print("direction:", direction, "length", direction.length())
step = direction * speed
print("one step:", step)
```

Output:

```text
distance: 50.0
direction: Vec2(0.6, 0.8) length 1.0
one step: Vec2(6, 8)
```

Two classic bugs live here. First, normalising a zero vector divides by zero; the class returns the zero vector instead, and you should decide what "no direction" means in your game. Second, diagonal movement: if right gives (1, 0) and down gives (0, 1), pressing both gives (1, 1), whose length is √2 ≈ 1.41. Unless you normalise the input direction, players move about 41% faster diagonally. Chapter 5 fixes this in the input code.

## 3.5 The dot product

The **dot product** of a and b is a.x·b.x + a.y·b.y. It has a geometric meaning that makes it the most useful single operation in game maths:

a · b = |a| |b| cos θ

where θ is the angle between them. For two unit vectors the dot product *is* the cosine of the angle between them. So:

- dot > 0: they point roughly the same way (angle under 90°).
- dot = 0: they are perpendicular.
- dot < 0: they point roughly opposite ways.

**Worked example: can the guard see the player?** A guard faces a direction and sees in a cone 90° wide (45° either side). The player is visible if they are within range and the angle between the guard's facing and the direction to the player is at most 45°, which is the same as cos θ ≥ cos 45°.

```python
import math

from vec2 import Vec2


def can_see(guard_pos, guard_facing, target_pos, view_range=200.0, half_angle_deg=45.0):
    to_target = target_pos - guard_pos
    if to_target.length_squared() > view_range ** 2:
        return False
    cos_limit = math.cos(math.radians(half_angle_deg))
    return guard_facing.normalized().dot(to_target.normalized()) >= cos_limit


guard = Vec2(0, 0)
facing = Vec2(1, 0)                       # looking right
for name, p in [("ahead", Vec2(100, 10)), ("edge", Vec2(100, 99)),
                ("behind", Vec2(-50, 0)), ("too far", Vec2(250, 0))]:
    print(f"{name:8} -> {can_see(guard, facing, p)}")
```

Output:

```text
ahead    -> True
edge     -> True
behind   -> False
too far  -> False
```

No angle is computed and no trigonometry runs per check: one dot product and one comparison against a constant. The *Game AI* book builds full perception systems on this test.

**Projection.** The dot product with a unit vector gives the length of the **projection** onto it: how far `v` goes in direction `u`. If `u` is the ground's direction, `v.dot(u)` is how fast the player moves along the slope. Projection is also the core of the separating axis test in Chapter 8.

## 3.6 The 2D cross product: left or right?

In 3D the cross product of two vectors is a third vector perpendicular to both. In 2D the useful part is a single number, a.x·b.y − a.y·b.x, sometimes called the **perp-dot** product. Its sign says which side one vector lies on relative to another:

- In maths axes (y up), positive means b is anticlockwise from a, to its left.
- In screen axes (y down), the picture flips: positive means b is clockwise from a on screen, to its right as you look at the monitor.

This is the turning question for any steering object. A homing missile computes `facing.cross(to_target)` and turns one way if it is positive and the other if it is negative. The size of the cross product is |a||b| sin θ, which is also twice the area of the triangle a and b span, a fact Chapter 8 uses to test whether a point is inside a triangle.

```python
from vec2 import Vec2

facing = Vec2(1, 0)                                   # pointing right on screen
for label, target in [("below", Vec2(5, 3)), ("above", Vec2(5, -3)), ("dead ahead", Vec2(5, 0))]:
    c = facing.cross(target)
    side = "clockwise on screen" if c > 0 else "anticlockwise on screen" if c < 0 else "in line"
    print(f"target {label:10}: cross = {c:+.0f}, turn {side}")
```

Output:

```text
target below     : cross = +3, turn clockwise on screen
target above     : cross = -3, turn anticlockwise on screen
target dead ahead: cross = +0, turn in line
```

## 3.7 Angles and rotation

To get the angle of a vector, use `math.atan2(y, x)`, never `math.atan(y / x)`. `atan2` handles all four quadrants and the case x = 0. It returns radians between −π and π. Python's `math.degrees` and `math.radians` convert.

To rotate a vector by an angle θ:

```text
x' = x cos θ − y sin θ
y' = x sin θ + y cos θ
```

Chapter 4 derives this as a matrix. In screen coordinates a positive angle rotates clockwise on screen, because y points down.

```python
import math

from vec2 import Vec2

v = Vec2(10, 0)
for degrees in (0, 90, 180, 270):
    r = v.rotated(math.radians(degrees))
    print(f"{degrees:3} deg -> ({r.x:6.2f}, {r.y:6.2f})")
print("angle of (0, 10):", math.degrees(Vec2(0, 10).angle()), "degrees")
```

Output:

```text
  0 deg -> ( 10.00,   0.00)
 90 deg -> (  0.00,  10.00)
180 deg -> (-10.00,   0.00)
270 deg -> ( -0.00, -10.00)
angle of (0, 10): 90.0 degrees
```

The tiny values like `-0.00` come from floating point: cos 90° is not exactly zero in binary. Never compare floating-point positions with `==`; compare with a tolerance (`math.isclose`, or a distance less than a small epsilon).

**Facing without angles.** Many games never store an angle at all. They store a facing vector and rotate it, or set it to the normalised velocity. An angle is only needed to draw a rotated sprite (Chapter 11) and for designer-friendly settings such as "turn speed in degrees per second".

## 3.8 Interpolation

**Linear interpolation**, or **lerp**, blends two values: `a + (b − a) * t`. At t = 0 it gives a, at t = 1 it gives b, and at t = 0.5 the midpoint. You met it in Chapter 2 for rendering between physics states. Games use it everywhere: health bars sliding to a new value, colours fading, cameras following (Chapter 10).

A common trick is `current = current.lerp(target, 0.1)` every frame, which moves 10% of the remaining distance each time and slows smoothly as it arrives. It is frame-rate dependent: at 120 FPS it closes twice as many gaps per second as at 60. The frame-rate independent form uses an exponential:

```text
t = 1 - exp(-rate * dt)
current = current.lerp(target, t)
```

With this form the same `rate` gives the same feel at any frame rate. Exercise 3.5 asks you to check it.

## 3.9 Reflection: bouncing

When a ball hits a wall, the part of its velocity going into the wall reverses and the part along the wall stays. If **n** is the wall's unit **normal** (a unit vector pointing out of the surface), the reflected velocity is

v' = v − 2 (v · n) n

That is exactly `reflect()` in the class. It works for walls at any angle, not just horizontal and vertical ones.

```python
import math

from vec2 import Vec2

ball = Vec2(4, 3)                                       # moving right and down
floor_normal = Vec2(0, -1)                              # floor surface faces up (screen coords)
print("off the floor:", ball.reflect(floor_normal))

slope_normal = Vec2(-1, -1).normalized()                # a 45-degree slope facing up-left
r = ball.reflect(slope_normal)
print(f"off the slope: ({r.x:.2f}, {r.y:.2f})")
print("speed kept:", math.isclose(r.length(), ball.length()))
```

Output:

```text
off the floor: Vec2(4, -3)
off the slope: (-3.00, -4.00)
speed kept: True
```

A perfectly elastic bounce keeps the speed. Real objects lose some; Chapter 9 splits the velocity into normal and tangent parts so each can be damped separately (restitution and friction).

## 3.10 Vectors in 3D

Everything above carries over to 3D with a z component: addition, scaling, length √(x² + y² + z²), normalising, dot product, lerp and reflection all work the same way. Two things change:

- **The cross product is a vector.** a × b = (a.y b.z − a.z b.y, a.z b.x − a.x b.z, a.x b.y − a.y b.x). It is perpendicular to both a and b, with length |a||b| sin θ. Its main use is finding a surface normal: for a triangle with corners p0, p1, p2, the normal is (p1 − p0) × (p2 − p0), normalised.
- **Handedness.** Whether that normal points towards you or away depends on whether the coordinate system is right-handed or left-handed, and engines disagree: Unity uses a left-handed system with y up, while Godot and three.js use right-handed systems with y up. When you move code or models between engines, check which way z points.

```python
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    def __sub__(self, o):
        return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)

    def dot(self, o):
        return self.x * o.x + self.y * o.y + self.z * o.z

    def cross(self, o):
        return Vec3(self.y * o.z - self.z * o.y,
                    self.z * o.x - self.x * o.z,
                    self.x * o.y - self.y * o.x)

    def normalized(self):
        n = math.sqrt(self.dot(self))
        return Vec3(self.x / n, self.y / n, self.z / n)


p0, p1, p2 = Vec3(0, 0, 0), Vec3(1, 0, 0), Vec3(0, 1, 0)   # a triangle in the xy plane
normal = (p1 - p0).cross(p2 - p0).normalized()
print("normal:", normal)
print("perpendicular to an edge:", normal.dot(p1 - p0) == 0)
```

Output:

```text
normal: Vec3(x=0.0, y=0.0, z=1.0)
perpendicular to an edge: True
```

The *Building 3D Browser Games with three.js* book uses three.js's `Vector3`, which has all of these operations built in.

## Common mistakes

- **Subtracting the wrong way round:** `me - target` points away from the target.
- **Normalising a zero vector,** which divides by zero or produces NaN ("not a number") values that then spread through every calculation they touch.
- **Faster diagonal movement** from adding unnormalised input directions.
- **Using `atan` instead of `atan2`,** which loses the quadrant.
- **Mixing degrees and radians.** Python's `math` functions take radians.
- **Forgetting that screen y points down,** so rotations and cross-product signs look reversed.
- **Comparing floats with `==`.**

## Summary

- Positions and directions are both vectors but behave differently under transforms.
- Length is √(x² + y²); compare squared lengths when you only need "nearer or farther".
- Normalise to get a direction; guard against zero length.
- The dot product measures alignment and projects; the 2D cross product tells left from right.
- Rotation, lerp and reflection are short formulas worth knowing by heart.
- In 3D the cross product gives surface normals; check the engine's handedness.

## Exercises

3.1 A player at (50, 50) throws a ball at a target at (350, 450). Using `Vec2`, find the distance, the unit direction and the velocity for a throw at 250 pixels per second. How long does the ball take to arrive?

3.2 Write `angle_between(a, b)` that returns the angle in degrees between two non-zero vectors, using the dot product. Check it on (1, 0) and (0, 1), and on (1, 0) and (−1, 0). Why should you clamp the cosine to the range −1 to 1 before calling `math.acos`?

3.3 Write `turn_towards(facing, to_target, max_turn)` that rotates `facing` towards `to_target` by at most `max_turn` radians, using the cross product to choose the direction. Show a missile facing (1, 0) turning towards a target at (0, 10) over five steps of 30°.

3.4 A ball moving at (200, −150) hits a wall whose surface runs from (0, 0) to (100, 100). Find the wall's unit normal (either one works for reflection) and the velocity after the bounce.

3.5 Simulate a value chasing a target of 100 from 0 using `lerp` with t = 0.1 per frame, for one second at 30 FPS and at 120 FPS, and print the final values. Then repeat with t = 1 − exp(−rate · dt) for a suitable rate. Which version gives the same result at both frame rates?
