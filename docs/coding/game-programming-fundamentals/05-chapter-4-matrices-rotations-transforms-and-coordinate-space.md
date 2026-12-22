# Chapter 4: Matrices, rotations, transforms and coordinate spaces


A tank's turret sits on its hull, and the barrel sits on the turret. When the hull drives forward and turns, the turret goes with it; when the turret rotates, the barrel goes with it. Each part has its own position and rotation relative to its parent, and somewhere the game must work out where the tip of the barrel is on screen. This chapter teaches the tool that makes that easy, the **transform matrix**, and the idea of **coordinate spaces** that every engine is built around.

## 4.1 What a transform is

A **transform** describes how to place an object: where it is (**translation**), which way it faces (**rotation**) and how big it is (**scale**). Every engine stores these three for each object. Unity calls the component `Transform`; Godot's 2D nodes have `position`, `rotation` and `scale`, combined into a `Transform2D`; three.js objects have `position`, `rotation` (or `quaternion`) and `scale`.

Applying a transform to a point means: scale it, then rotate it, then move it. Done by hand for each vertex of a sprite, that is three separate steps. A matrix packs all three into one object you can apply, combine and invert.

## 4.2 Rotation and scale as a 2×2 matrix

A 2×2 matrix multiplies a vector like this:

```text
| a  b |   | x |   | a·x + b·y |
| c  d | × | y | = | c·x + d·y |
```

The rotation formula from Section 3.7 is exactly this shape, with a = cos θ, b = −sin θ, c = sin θ, d = cos θ. Scaling by sx and sy is the matrix with sx and sy on the diagonal and zeros elsewhere.

A good way to read any matrix: **its columns are where the axes go.** The first column is where the x axis (1, 0) ends up, and the second column is where the y axis (0, 1) ends up. For a 90° rotation, the first column is (0, 1) and the second is (−1, 0): x now points down the screen and y points left.

## 4.3 Translation and homogeneous coordinates

A 2×2 matrix cannot move a point, because multiplying (0, 0) by any matrix gives (0, 0). The standard trick is to add a third coordinate, always 1 for points, and use 3×3 matrices:

```text
| a  b  tx |   | x |   | a·x + b·y + tx |
| c  d  ty | × | y | = | c·x + d·y + ty |
| 0  0  1  |   | 1 |   |       1        |
```

These are **homogeneous coordinates**. The extra column holds the translation (tx, ty). A bonus falls out: write a *direction* with a third coordinate of 0 instead of 1, and the translation column is multiplied by 0 and ignored. That is the point-versus-direction distinction from Section 3.1 built into the arithmetic. Rotating a velocity should not move it, and with w = 0 it does not.

3D uses the same idea with 4×4 matrices and (x, y, z, 1).

## 4.4 A matrix class

```python
# file: mat3.py
"""3x3 matrices for 2D transforms (homogeneous coordinates)."""
from __future__ import annotations

import math


class Mat3:
    def __init__(self, rows):
        self.m = [list(map(float, r)) for r in rows]

    @staticmethod
    def identity() -> Mat3:
        return Mat3([[1, 0, 0], [0, 1, 0], [0, 0, 1]])

    @staticmethod
    def translation(tx, ty) -> Mat3:
        return Mat3([[1, 0, tx], [0, 1, ty], [0, 0, 1]])

    @staticmethod
    def rotation(radians) -> Mat3:
        c, s = math.cos(radians), math.sin(radians)
        return Mat3([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    @staticmethod
    def scale(sx, sy=None) -> Mat3:
        sy = sx if sy is None else sy
        return Mat3([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])

    @staticmethod
    def trs(tx, ty, radians, sx=1.0, sy=1.0) -> Mat3:
        """Translate * Rotate * Scale: scale first, then rotate, then move."""
        return Mat3.translation(tx, ty) @ Mat3.rotation(radians) @ Mat3.scale(sx, sy)

    def __matmul__(self, other: Mat3) -> Mat3:
        a, b = self.m, other.m
        return Mat3([[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
                     for i in range(3)])

    def apply(self, x, y, w=1.0):
        """Transform a point (w=1) or a direction (w=0)."""
        m = self.m
        return (m[0][0] * x + m[0][1] * y + m[0][2] * w,
                m[1][0] * x + m[1][1] * y + m[1][2] * w)

    def inverse(self) -> Mat3:
        """Inverse of an affine 2D transform."""
        (a, b, tx), (c, d, ty), _ = self.m
        det = a * d - b * c
        if abs(det) < 1e-12:
            raise ValueError("matrix cannot be inverted (scale of zero?)")
        ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
        return Mat3([[ia, ib, -(ia * tx + ib * ty)],
                     [ic, id_, -(ic * tx + id_ * ty)],
                     [0, 0, 1]])


def fmt(p):
    return "(" + ", ".join(f"{v:.1f}" for v in p).replace("-0.0", "0.0") + ")"
```

Python's `@` operator is matrix multiplication, so `A @ B` reads like the maths. The `fmt` helper prints points tidily and hides floating-point `-0.0`. Real code uses a library: pygame has `pygame.math.Vector2.rotate`, and for matrices most Python projects use NumPy. The class here is about seeing how it works.

## 4.5 Order matters

Matrix multiplication is not commutative: A @ B is usually different from B @ A. With column vectors, as here, the matrix nearest the point acts **first**. So `T @ R` means "rotate, then translate" and `R @ T` means "translate, then rotate about the origin".

```python
import math

from mat3 import Mat3, fmt

T = Mat3.translation(100, 0)
R = Mat3.rotation(math.radians(90))

point = (10, 0)
print("rotate then move:", fmt((T @ R).apply(*point)))
print("move then rotate:", fmt((R @ T).apply(*point)))
```

Output:

```text
rotate then move: (100.0, 10.0)
move then rotate: (0.0, 110.0)
```

In the first case the point spins around the object's own origin and then the object is placed at x = 100. In the second, the point is pushed out to x = 110 and then swung 90° around the *world* origin, landing far away. Nearly every "my object orbits the corner of the screen" bug is this. The usual object transform is **T · R · S**: scale, then rotate, then translate, which is `Mat3.trs`.

## 4.6 Coordinate spaces

A **coordinate space** is a choice of origin and axes. Games juggle several, and most transform bugs come from mixing them up:

| Space | Origin and axes | Example |
| --- | --- | --- |
| **Local** (object, model) space | the object's own pivot, its own forward direction | a sprite's corners: (−16, −16) to (16, 16) |
| **World** space | the level's fixed origin | the player is at (1840, 420) in the level |
| **View** (camera) space | the camera's position and rotation | the player is 40 px right of the camera centre |
| **Screen** space | top-left pixel of the window, y down | draw at pixel (360, 200) |

An object's transform, sometimes called its **model matrix** or **local-to-world matrix**, converts local space to world space. The camera's transform converts camera space to world space, so its **inverse**, the **view matrix**, converts world to camera space. A final step converts camera space to screen pixels. Chapter 10 builds a 2D camera this way.

Going backwards is just as common. When the player clicks, the mouse gives screen coordinates; to know what was clicked, convert to world space with the inverse matrices:

```python
import math

from mat3 import Mat3, fmt

# The camera is centred on world point (500, 300), zoomed in 2x, on a 640x360 screen.
world_to_screen = (Mat3.translation(320, 180)       # put the camera centre in mid-screen
                   @ Mat3.scale(2)                   # zoom
                   @ Mat3.translation(-500, -300))   # move the world so the camera is at 0, 0
screen_to_world = world_to_screen.inverse()

print("world (500, 300) is at screen", fmt(world_to_screen.apply(500, 300)))
print("world (520, 310) is at screen", fmt(world_to_screen.apply(520, 310)))
print("a click at screen (0, 0) is world", fmt(screen_to_world.apply(0, 0)))
```

Output:

```text
world (500, 300) is at screen (320.0, 180.0)
world (520, 310) is at screen (360.0, 200.0)
a click at screen (0, 0) is world (340.0, 210.0)
```

## 4.7 Hierarchies: parents and children

Back to the tank. Each part stores its **local transform**, relative to its parent. Its **world transform** is its parent's world transform multiplied by its own local one:

world(child) = world(parent) @ local(child)

This **scene graph** or **transform hierarchy** is what Unity, Godot and three.js all build when you drag one object under another.

```python
import math

from mat3 import Mat3, fmt


class Node:
    def __init__(self, name, x=0.0, y=0.0, angle_deg=0.0, parent=None):
        self.name, self.x, self.y, self.angle_deg = name, x, y, angle_deg
        self.parent = parent

    def local(self):
        return Mat3.trs(self.x, self.y, math.radians(self.angle_deg))

    def world(self):
        return self.local() if self.parent is None else self.parent.world() @ self.local()


hull = Node("hull", x=200, y=100)
turret = Node("turret", x=0, y=0, parent=hull)          # sits on the hull's centre
barrel = Node("barrel", x=30, y=0, parent=turret)       # sticks out 30 px in front

tip_local = (20, 0)                                     # the muzzle, 20 px along the barrel
print("start:          muzzle at", fmt(barrel.world().apply(*tip_local)))

turret.angle_deg = 90                                   # turn the turret
print("turret 90:      muzzle at", fmt(barrel.world().apply(*tip_local)))

hull.x += 50                                            # drive the hull right
hull.angle_deg = 180                                    # and turn it round
print("hull moved+180: muzzle at", fmt(barrel.world().apply(*tip_local)))
```

Output:

```text
start:          muzzle at (250.0, 100.0)
turret 90:      muzzle at (200.0, 150.0)
hull moved+180: muzzle at (250.0, 50.0)
```

With the turret at 90° and the hull at 180°, the barrel points 270° from the world's x axis, which in screen coordinates is straight up. Nobody wrote code for "barrel on turret on rotated hull": the multiplication handles it. Engines cache each world matrix and recompute it only when something above it in the tree changes, because walking up the tree for every query, as this example does, is wasteful in a big scene.

## 4.8 Turning y up into y down

If you prefer to do your world maths with y pointing up, as in physics textbooks and most 3D engines, add one final transform when drawing: flip y and shift by the screen height.

```text
screen_x = world_x
screen_y = screen_height − world_y
```

As a matrix that is `Mat3.translation(0, H) @ Mat3.scale(1, -1)`. A scale with one negative factor also mirrors rotations, so an angle that turns anticlockwise in the world turns anticlockwise on screen too, which is usually what you want. Pick one convention for the whole game and convert only at the edge, in rendering and mouse input.

## 4.9 Rotations in 3D

In 2D a rotation is a single angle. In 3D it is harder, and you will meet three representations.

**Euler angles** describe a rotation as three turns about the axes in a fixed order, often called yaw (turn left or right), pitch (look up or down) and roll (tilt). They are easy for people to read and type into an editor. Their famous flaw is **gimbal lock**: when the middle rotation reaches 90°, the first and third axes line up and one degree of freedom disappears, so some orientations cannot be reached smoothly. Interpolating between two sets of Euler angles also gives wobbly, indirect paths.

**Rotation matrices** (the top-left 3×3 of a 4×4 transform) have no gimbal lock and combine by multiplication, but they use nine numbers for three degrees of freedom, and after many multiplications rounding errors make them slightly non-rotational (they start to skew), so they must be cleaned up periodically.

**Quaternions** use four numbers (w, x, y, z). A rotation of angle θ about a unit axis (ax, ay, az) is

q = (cos(θ/2), ax·sin(θ/2), ay·sin(θ/2), az·sin(θ/2))

They combine by quaternion multiplication, have no gimbal lock, are cheap to renormalise, and interpolate smoothly with **slerp** (spherical linear interpolation). Ken Shoemake introduced them to computer animation in 1985, and today Unity, Godot, Unreal and three.js all store rotations as quaternions internally while showing Euler angles in their editors. You almost never need to write quaternion maths yourself, but you should know what the engine is doing and why setting Euler angles each frame can misbehave.

To show they are nothing magical, here is a rotation of a 3D point by a quaternion, using the formula p′ = q p q⁻¹ written out with vector operations.

```python
import math


def quat_from_axis_angle(axis, degrees):
    ax, ay, az = axis
    n = math.sqrt(ax * ax + ay * ay + az * az)
    half = math.radians(degrees) / 2
    s = math.sin(half) / n
    return (math.cos(half), ax * s, ay * s, az * s)


def rotate(q, v):
    """Rotate vector v by unit quaternion q: v' = v + 2w(u x v) + 2 u x (u x v)."""
    w, ux, uy, uz = q
    vx, vy, vz = v
    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx      # u x v
    ccx, ccy, ccz = uy * cz - uz * cy, uz * cx - ux * cz, ux * cy - uy * cx   # u x (u x v)
    return (vx + 2 * (w * cx + ccx), vy + 2 * (w * cy + ccy), vz + 2 * (w * cz + ccz))


def show(v):
    return "(" + ", ".join(f"{c:.2f}".replace("-0.00", "0.00") for c in v) + ")"


q = quat_from_axis_angle((0, 1, 0), 90)            # 90 degrees about the y (up) axis
print("q =", show(q))
print("x axis ->", show(rotate(q, (1, 0, 0))))
print("z axis ->", show(rotate(q, (0, 0, 1))))
```

Output:

```text
q = (0.71, 0.00, 0.71, 0.00)
x axis -> (0.00, 0.00, -1.00)
z axis -> (1.00, 0.00, 0.00)
```

A 90° turn about y sends x to −z and z to x, which is the right-handed convention used by three.js and Godot. The *Building 3D Browser Games with three.js* book works with `THREE.Quaternion` and `Object3D.lookAt`; the *Unity and C# for Game Development* book with `Quaternion.LookRotation` and `Quaternion.Slerp`.

## Common mistakes

- **Multiplying matrices in the wrong order,** so objects orbit the origin instead of spinning in place.
- **Translating directions.** Velocities, normals and facing vectors use w = 0.
- **Mixing coordinate spaces,** such as comparing a mouse position in screen space with an enemy position in world space.
- **Non-uniform scale on a parent.** Scaling a parent by (2, 1) and then rotating a child produces a skewed child. Engines allow it, but avoid it unless you mean it.
- **Accumulating rotations in a matrix forever** without renormalising, so objects slowly shear.
- **Setting Euler angles every frame in 3D** and hitting gimbal lock or odd interpolation. Rotate with quaternions or the engine's helpers.

## Summary

- A transform is translation, rotation and scale; a matrix packs them into one object.
- Homogeneous coordinates add w: 1 for points, 0 for directions.
- With column vectors the matrix nearest the point acts first; the usual order is T·R·S.
- Local, world, view and screen spaces are linked by matrices and their inverses.
- A child's world transform is its parent's world transform times its local transform.
- 3D rotations: Euler angles for people, matrices and quaternions for computation.

## Exercises

4.1 Without running code, write the 3×3 matrix for "scale by 2, then rotate 90°, then move by (10, 5)". Apply it by hand to the point (1, 0). Then check with `Mat3.trs`.

4.2 Show with `Mat3` that rotating by 30° and then by 60° gives the same result as rotating by 90°, and that for rotations alone the order does not matter. Then show that for a rotation and a non-uniform scale the order does matter.

4.3 Add a `Node` called `muzzle_flash` as a child of the barrel at (20, 0). Print its world position after the hull has moved and turned as in Section 4.7.

4.4 Using the camera matrix in Section 4.6, the camera zooms out to 0.5 and moves to centre on (800, 300). Where on screen does world point (800, 400) appear? Which world point is under a click at (320, 0)?

4.5 Using `quat_from_axis_angle` and `rotate`, rotate the vector (0, 0, −1), a typical 3D "forward", by 90° about the y axis and then by 90° about the x axis, applying the second rotation to the result of the first. Where does it end up?
