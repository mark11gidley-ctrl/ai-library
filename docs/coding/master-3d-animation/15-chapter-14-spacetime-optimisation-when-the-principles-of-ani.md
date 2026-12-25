# Chapter 14. Spacetime optimisation: when the principles of animation fall out of physics


Animators learn anticipation, squash and stretch, and follow-through as principles of the craft. In 1988 Witkin and Kass showed that, for physical motion, they are also consequences of physics plus economy. Their paper *Spacetime Constraints* treated an animation as an optimisation over every frame at once: say where a character must be at certain times, require that the motion obey Newton's laws with forces the character's muscles can make, and ask for the motion that spends the least effort. Their animated Luxo lamp jumped, and in their words "such basic attributes as anticipation, squash-and-stretch, follow-through, and timing emerge on their own" from the requirement that the constraints be met in a physically valid way.

This chapter rebuilds the idea on the smallest problem that shows it: the vertical jump of a character's centre of mass.

## The problem

The unknowns are the centre-of-mass heights z₀ … z₅₉ on 60 frames at 30 frames per second. Finite differences turn heights into accelerations, and Newton's law turns accelerations into the ground force the legs must supply, f = m(a + g). Measure f in body weights, so f = 1 means standing still. The constraints describe the shot, not the motion:

1. Start and end standing still at 1.00 m (two frames at each end fix both position and velocity).
2. Feet on the ground on frames 0–24 and 45–59, in the air on frames 25–44.
3. In the air, no force at all: the motion is pure gravity.
4. On the ground, the legs can push but never pull: f ≥ 0.
5. On the ground, the centre of mass stays between 0.60 m (a deep crouch) and 1.05 m (legs straight).

The objective is the sum of squared ground forces over the ground frames. Witkin and Kass used a squared-force objective for their introductory particle example; for Luxo they minimised muscle power, which needs a model of the lamp's joints. Squared force says the same thing in the simplest form: pushing hard is expensive.

Nothing in the constraints says "crouch first" or "bend the knees on landing".

```python
"""c14_spacetime.py: spacetime optimisation of a vertical jump. The solver
chooses every frame of the centre of mass so the motion obeys gravity, the
feet can only push, and the legs spend as little effort as possible."""
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import CubicSpline

g, dt, N = 9.81, 1 / 30, 60
stand, leg_max, crouch_min = 1.00, 1.05, 0.60
ground = np.r_[np.arange(0, 25), np.arange(45, N)]      # frames with feet down
flight = np.arange(25, 45)


def force(z):
    """Ground force each interior frame implies: f = m (a + g)."""
    a = (z[2:] - 2 * z[1:-1] + z[:-2]) / dt ** 2
    return (a + g) / g                                   # in body weights; index k is frame k + 1


ig = ground[(ground > 0) & (ground < N - 1)] - 1
ifl = flight - 1
cons = [{"type": "eq", "fun": lambda z: force(z)[ifl]},                 # ballistic in flight
        {"type": "ineq", "fun": lambda z: force(z)[ig]},                # feet push, never pull
        {"type": "eq", "fun": lambda z: z[[0, 1, N - 2, N - 1]] - stand}]  # start and end at rest
bounds = [(crouch_min, leg_max) if k in ground else (crouch_min, 3.0) for k in range(N)]
z0 = np.full(N, stand); z0[flight] = stand + 0.3 * np.sin(np.linspace(0, np.pi, len(flight)))
res = minimize(lambda z: np.sum(force(z)[ig] ** 2), z0, method="SLSQP",
               bounds=bounds, constraints=cons, options={"maxiter": 500, "ftol": 1e-12})
# SLSQP stops on a line-search message here, so confirm the optimum with a second solver.
import warnings; warnings.filterwarnings("ignore")
check = minimize(lambda z: np.sum(force(z)[ig] ** 2), res.x, method="trust-constr",
                 bounds=bounds, constraints=cons, options={"maxiter": 3000})
print(f"effort {res.fun:.4f}; second solver (trust-constr) {check.fun:.4f}, "
      f"largest height difference {1e6 * np.abs(check.x - res.x).max():.1f} micrometres")
z = res.x; f = force(z)
pre = z[:25]; post = z[45:]
print(f"solver: {res.message} ({res.nit} iterations)")
print(f"anticipation: lowest point before take-off {pre.min():.3f} m on frame {pre.argmin()} "
      f"(a {100 * (stand - pre.min()):.1f} cm crouch)")
print(f"take-off on frame 25 at {z[25]:.3f} m, apex {z.max():.3f} m on frame {z.argmax()}")
print(f"follow-through: lowest point after landing {post.min():.3f} m on frame {45 + post.argmin()}")
print(f"peak ground force {f[ig].max():.2f} x body weight; "
      f"flight acceleration error {g * np.abs(f[ifl]).max():.1e} m/s^2")

# The keyframer's version: a smooth spline through hand-placed poses.
keys_f = [0, 18, 25, 35, 45, 52, 59]
keys_z = [stand, stand, leg_max, z.max(), leg_max, stand, stand]
zs = CubicSpline(keys_f, keys_z, bc_type="clamped")(np.arange(N))
fs = force(zs)
print(f"keyframed spline: lowest point before take-off {zs[:25].min():.3f} m; "
      f"flight acceleration off gravity by up to {g * np.abs(fs[ifl]).max():.1f} m/s^2; "
      f"ground force from {fs[ig].min():.2f} to {fs[ig].max():.2f} x body weight")
print("frames 0-59, centre of mass height (cm), optimised:")
print("  " + " ".join(f"{100 * v:.0f}" for v in z[::3]))
```
```text
effort 115.9533; second solver (trust-constr) 115.9533, largest height difference 0.8 micrometres
solver: Positive directional derivative for linesearch (130 iterations)
anticipation: lowest point before take-off 0.687 m on frame 16 (a 31.3 cm crouch)
take-off on frame 25 at 1.159 m, apex 1.649 m on frame 34
follow-through: lowest point after landing 0.846 m on frame 50
peak ground force 3.44 x body weight; flight acceleration error 3.2e-13 m/s^2
keyframed spline: lowest point before take-off 0.977 m; flight acceleration off gravity by up to 24.6 m/s^2; ground force from 0.75 to 2.53 x body weight
frames 0-59, centre of mass height (cm), optimised:
  100 98 91 82 74 69 71 82 105 134 154 164 164 154 134 105 87 85 92 99
```

SLSQP stops with a line-search message, which can mean it is stuck rather than finished, so the listing starts SciPy's trust-region solver from its answer: both reach the same effort, 115.9533, and the heights agree to 0.8 micrometres. The optimum is real.

Read the height row from left to right. The character starts at 100 cm, sinks to 69 cm by frame 16, a 31 cm crouch, then drives up and leaves the ground on frame 25, rises to 165 cm, falls, lands and sinks to 85 cm on frame 50 before rising back to 100 cm. The crouch is **anticipation**: pushing over a longer distance lets the legs reach the same take-off speed with lower peak force, which the squared-force cost rewards. The sink after landing is **follow-through** (absorption): stopping the fall over a longer distance needs less force than stopping it at once. The peak ground force is 3.4 times body weight, concentrated in the drive out of the crouch. The flight is exact gravity, to 3 × 10⁻¹³ m/s².

Compare the keyframer's version: a smooth spline through standing, take-off, apex, landing and standing keys. It looks reasonable as a curve, and it needs no pulling from the ground (the ground force stays between 0.75 and 2.53 body weights), but its flight phase departs from gravity by up to 24.6 m/s², two and a half times gravity itself. On screen that reads as a character that floats up and is yanked down, the familiar "floaty jump" of animation that ignores the ballistic arc. Its crouch is only 2 cm deep, so it has almost no anticipation. Every animation principle the spline is missing is one the optimiser produced without being asked.

## What spacetime optimisation is good for today

Full-body spacetime optimisation never became an everyday animation tool: it is slow for complex characters, and animators want control over every pose, not only over constraints. Its ideas are everywhere, though.

- **Physics checks.** The force calculation in the listing, applied to any keyed or captured root curve, flags floaty arcs and impossible pushes. *Advanced 3D Animation* (Chapter 12) computed inverse dynamics the same way.
- **Trajectory optimisation** of the same form plans jumps, vaults and climbs for physics-based game characters, and generates reference motions for training controllers (*Expert*, Chapter 7).
- **Constraint-based editing.** Motion warping (Chapter 12) is the kinematic special case: meet the constraints, change the motion as little as possible.
- **Hybrid authoring.** Let the animator key the poses and timing that carry the performance, and let an optimiser solve the root's ballistic phases and the contact forces in between.

## In production

- Optimise the centre of mass or the root first, then fit the body to it with IK. Full-body optimisation is rarely worth the cost.
- Fix the contact schedule (which frames have which feet down) from the animator's blocking; optimising over contact timing as well is far harder.
- Use effort objectives that match the look you want: squared force gives smooth, efficient motion; adding a term for jerk or for staying near the animator's keys keeps more of the performance.

## Exercises

1. **Flight time and height.** With 20 frames of flight at 30 frames per second under 9.81 m/s², compute the take-off speed and the rise above the take-off height. Check against the listing's take-off and apex heights.
2. **Why crouch?** For a fixed take-off speed, show that pushing with constant force over a distance s needs force proportional to 1/s (plus body weight). Relate that to the squared-force objective.
3. **The floaty spline.** The spline's flight acceleration differs from gravity by up to 24.6 m/s². Which keys would you add or change so that the spline's flight becomes a parabola, without an optimiser?
4. **A landing on a box.** Change the constraints so that the character lands on a box 30 cm high and ends standing on it. Which lines of the listing change, and what do you expect to happen to the crouch?
