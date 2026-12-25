# Appendix B. Mathematics reference


The formulas used in this book, in one place, with the helper code the listings share.

## Quaternions

A unit quaternion q = (w, x, y, z) represents a rotation by angle θ about a unit axis a as w = cos(θ/2) and (x, y, z) = sin(θ/2) · a. q and −q are the same rotation. Rotations combine by multiplication (q₂ · q₁ applies q₁ first), the inverse of a unit quaternion is its conjugate (w, −x, −y, −z), and a vector v is rotated by q · (0, v) · q⁻¹.

```python
import numpy as np

def quat_from_axis_angle(axis, deg):
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
    h = np.radians(deg) / 2
    return np.array([np.cos(h), *(np.sin(h) * axis)])

def qmul(a, b):
    w1, x1, y1, z1 = a; w2, x2, y2, z2 = b
    return np.array([w1*w2 - x1*x2 - y1*y2 - z1*z2,
                     w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2,
                     w1*z2 + x1*y2 - y1*x2 + z1*w2])

def qconj(q):
    return q * np.array([1, -1, -1, -1])

def qrot(q, v):
    return qmul(qmul(q, np.array([0, *v])), qconj(q))[1:]

def slerp(a, b, t):
    """Shortest-path spherical interpolation between unit quaternions."""
    d = np.dot(a, b)
    if d < 0: b, d = -b, -d                 # take the short way round
    if d > 0.9995:                          # nearly equal: normalised lerp
        q = a + t * (b - a); return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)
```

**Swing-twist** (Chapter 4): with bone axis a, the twist is the normalised quaternion (w, (v · a) a), where v is q’s vector part, and swing = q · twist⁻¹.

## Euler angles

An XYZ Euler rotation is R = Rz · Ry · Rx (X applied first). Gimbal lock occurs when the middle angle reaches ±90 degrees. Each triple (x, y, z) has the equivalent twin (x + 180, 180 − y, z + 180), and any angle plus 360 degrees is equivalent, which is what the Euler filter exploits (Chapter 1).

## Cubic Bezier segments

A keyframe segment from key P₀ to key P₃ with handles P₁ and P₂ is the cubic Bezier curve:

$$
B(s) = (1-s)^3 P_0 + 3(1-s)^2 s\, P_1 + 3(1-s) s^2 P_2 + s^3 P_3, \quad 0 \le s \le 1
$$


Each point is (frame, value), so the software first solves for the s that gives the current frame, then reads the value. Handle length sets how long the curve keeps the handle’s slope.

## Springs and second-order followers

From Chapter 7, with input x, output y, frequency f, damping ζ and initial response r:

$$
y + k_1 \dot{y} + k_2 \ddot{y} = x + k_3 \dot{x}, \qquad k_1 = \frac{\zeta}{\pi f},\; k_2 = \frac{1}{(2\pi f)^2},\; k_3 = \frac{r\,\zeta}{2\pi f}
$$


For a step input with r = 0 and ζ < 1, the overshoot is exp(−πζ / √(1 − ζ²)) of the step: 25 percent at ζ = 0.4, about 5 percent at 0.7, and under 1 percent from about 0.83.

## Two-bone IK

From Chapter 10, with bone lengths l₁ and l₂ and root-to-target distance d (clamped to l₁ + l₂), the angle at the root between the target line and the first bone, and the interior angle at the middle joint, are:

$$
\alpha = \arccos\frac{l_1^2 + d^2 - l_2^2}{2 l_1 d}, \qquad \beta = \arccos\frac{l_1^2 + l_2^2 - d^2}{2 l_1 l_2}
$$


Soft IK replaces d near full reach R with dₛ + (R − dₛ)(1 − e^(−(d − dₛ)/(R − dₛ))), where dₛ is the distance at which softening starts.

## Skinning

Linear blend skinning: v′ = Σ wᵢ Mᵢ v. A 50/50 vertex at a joint twisted by θ keeps cos(θ/2) of its radius. Dual quaternion skinning blends dual quaternions q̂ᵢ = qᵢ + ε ½ tᵢ qᵢ (with all qᵢ in the same hemisphere), normalises by the real part’s length and applies the resulting rigid transform.

## Radial basis functions

For sample poses pⱼ with chosen outputs yⱼ and kernel φ (Chapter 5 uses a Gaussian, φ(r) = exp(−(εr)²)), solve A W = Y with Aⱼₖ = φ(‖pⱼ − pₖ‖); the output for any pose p is Σ Wⱼ φ(‖p − pⱼ‖). Normalise each pose axis first.

## Gait scaling

Froude number Fr = v² / (g h), with h the hip height. Alexander’s approximation for relative stride length is stride / h ≈ 2.3 Fr^0.3, and most walkers change gait near Fr = 0.5 (Chapter 2).

## Inertialisation

The offset x(t) decays from x₀ with velocity v₀ to zero at t₁ with zero velocity and acceleration, with a₀ = (−8v₀t₁ − 20x₀)/t₁² and the quintic coefficients given in Chapter 10’s listing.

## Space switching

To keep world matrix W when moving to a parent space whose world matrix is P, key the local matrix L = P⁻¹ · W. For a Blender Child Of constraint with target matrix T and the object’s own basis matrix B, the inverse matrix that keeps W is T⁻¹ · W · B⁻¹ (Chapters 4 and 8).
