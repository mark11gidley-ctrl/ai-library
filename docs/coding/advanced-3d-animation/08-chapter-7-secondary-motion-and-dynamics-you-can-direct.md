# Chapter 7. Secondary motion and dynamics you can direct


Overlapping action is the principle that separates good animation from stiff animation, and it is also the most tedious to key: every ear, tail, strap, belly and antenna needs the same drag, overshoot and settle. The first book baked a simple spring in Blender. This chapter gives you the mathematics to make secondary motion predictable, directable and independent of frame rate, and the rules for when to simulate, when to key and how to blend the two.

## Keyframe, procedural or simulation?

| Approach | Best for | Weakness |
| --- | --- | --- |
| Hand keys | Hero moments, anything the audience watches; cartoony overlap that breaks physics on purpose | Slow; hard to keep consistent across many shots |
| Procedural followers (springs on bones) | Ears, tails, antennas, straps, belly and chest jiggle, props hanging from belts | Can look generic; needs tuning per character |
| Full simulation (cloth, hair, rigid bodies, soft bodies) | Clothing, long hair, capes, debris, anything with many collisions | Slow to compute; hard to art-direct; unpredictable shot to shot |

The usual production mix: procedural followers for small appendages on every shot, simulation for clothing and hair through a dedicated team or pass, and hand keys or hand corrections on top wherever the shot’s story needs them.

## A follower you can direct

A spring follower is a second-order system: it chases an input (the parent’s motion) with some delay, overshoot and settle. The problem with the usual stiffness-and-damping form is that the numbers mean nothing to an animator. A clearer form, shared widely by game developers after a 2022 video tutorial by the developer t3ssel8r, uses three parameters that map onto animation language:

- **f**, the natural frequency in hertz: how quickly it responds and wobbles.
- **ζ (zeta)**, the damping: below 1 it overshoots and rings, at 1 it arrives without overshoot (critical damping), above 1 it is sluggish.
- **r**, the initial response: 0 eases in, 1 responds immediately, above 1 overshoots at the start (snappy), below 0 moves the wrong way first, which is anticipation for free.

The system is y + k₁y′ + k₂y″ = x + k₃x′, with k₁ = ζ/(πf), k₂ = 1/(2πf)² and k₃ = rζ/(2πf). The update below uses semi-implicit Euler integration with a clamp on k₂ that keeps it stable at low frame rates.

```python
# second_order.py
import math

class SecondOrder:
    def __init__(self, f, zeta, r, x0=0.0):
        self.k1 = zeta / (math.pi * f)
        self.k2 = 1 / (2 * math.pi * f) ** 2
        self.k3 = r * zeta / (2 * math.pi * f)
        self.xp = x0; self.y = x0; self.yd = 0.0
    def update(self, T, x):
        xd = (x - self.xp) / T
        self.xp = x
        k2 = max(self.k2, T*T/2 + T*self.k1/2, T*self.k1)   # keeps large steps stable
        self.y += T * self.yd
        self.yd += T * (x + self.k3*xd - self.y - self.k1*self.yd) / k2
        return self.y

def run(f, zeta, r, fps, seconds=1.0):
    s = SecondOrder(f, zeta, r)
    out = {}
    for i in range(1, int(seconds * fps) + 1):
        t = i / fps
        out[round(t, 4)] = s.update(1 / fps, 1.0)    # the input jumps from 0 to 1
    return out
```

Output (run):

```text
Same settings at three frame rates (f=2 Hz, zeta=0.4, r=0):
  time   24 fps   30 fps   60 fps
  0.167    0.941    0.942    0.951
  0.333    1.136    1.151    1.176
  0.500    0.955    0.953    0.950
  0.667    1.001    0.997    0.988
  0.833    1.005    1.007    1.012
  1.000    0.998    0.998    0.998

Personality from three numbers (24 fps):
  setting                      peak   settles(+-2%) by
  stiff antenna   f4 z0.3 r0    1.40   0.33 s
  floppy ear      f1.5 z0.2 r0  1.52   1.75 s
  heavy pendant   f1 z0.7 r0    1.02   0.75 s
  snappy UI/prop  f3 z1.0 r2    1.39   0.29 s
  anticipating    f2 z0.6 r-1   1.03   0.42 s  dips to -0.04 first
```

Two results matter. First, the same settings give nearly the same motion at 24, 30 and 60 fps (within a few percent; the difference at 0.333 s is mostly where each frame rate happens to sample the peak). That is what lets you tune a follower in a 24 fps film shot and reuse it in a 60 fps game, and it is why followers should always be written in seconds, never in frames. Second, the parameters read like notes: a floppy ear rings for almost two seconds with a 52 percent overshoot; a heavy pendant barely overshoots; a snappy prop overshoots at the start because r = 2; and r = −1 gives a small anticipation dip before the move.

## Chains: overlap that travels

Overlap along a tail or a strap is a wave travelling from root to tip. A simple, directable way to build it is a **cascade**: each bone’s follower takes the bone before it as its input. Each link adds delay, so the tip lags the root and the wave travels outward. Lower the frequency toward the tip to make it looser, and raise damping at the root to keep the base solid.

For long, floppy chains that should fall and swing under gravity (a ponytail, a rope), use a **Verlet chain** instead: store each point’s current and previous position, move each point by its own velocity plus gravity, then repeatedly push neighbouring points back to their rest distance. Verlet chains collide easily (push points out of spheres placed on the body) and are the basis of many game hair and rope systems.

## Rotation, not just position

A follower on a bone usually drives rotation, not position. Two safe ways:

1. Run the follower on a **point** (the tip position the bone should aim at), then aim the bone at the smoothed point with a Damped Track. Positions blend safely.
2. Run the follower on the bone’s **angles** only for small motions, where Euler channels behave. For large ones, use a quaternion version that works on the rotation’s angular velocity.

The first is easier and is what most procedural tail and ear setups do.

## Directing a simulation

Cloth and hair simulations obey physics, not the director. The tools for making them obey both:

- **Pre-roll.** Start the simulation 30 to 50 frames before the shot, from the character’s rest pose, blending into the first pose of the shot. A sim started on frame 1 in a dynamic pose explodes.
- **Pins and goals.** Pin vertex groups (cloth stuck to the body at the waistband) and give the rest a goal strength that pulls them toward the skinned shape, so a skirt can be mostly simulated but never far from the model sheet.
- **Guide animation.** Animate a simple version (a few bones in the cape) by hand, then let the simulation follow it with soft goals. The animator controls the big shapes, the sim adds detail.
- **Collision proxies.** Collide against simplified bodies, not the render mesh: faster and more stable.
- **Wind and forces as animated controls**, keyed like any other channel, so gusts happen on the beats the director asked for.
- **Cache everything.** Bake to a point cache or Alembic (Chapter 14) and treat the cache as the shot’s data. Then animators can fix individual frames with corrective sculpts or by blending back to the skinned mesh where the sim misbehaves.

Newer curves-based hair in Blender is simulated with Geometry Nodes simulation zones rather than the old particle hair system, and game engines offer their own spring-bone, jiggle and cloth components. The art-direction tools are the same everywhere: pins, goals, guide animation and caches.

## Blending simulation with keys

The last step on a hero shot is often a blend: the simulated result most of the time, a hand-keyed version where the story needs control. Build the rig so a **sim blend** attribute mixes the two per control or per region. A cape can follow the sim during the run and switch to keys for the dramatic swirl when the character turns to camera, with the blend eased over six to ten frames so the switch cannot be seen.

## Exercises

1. **Critical.** With f = 2 Hz, find by trying values in `run` the smallest ζ whose peak stays under 1.01. How close is it to the theoretical critical damping of 1, and why might it differ?
2. **Cascade.** Build a three-link cascade of followers (f = 3, 2 and 1.5 Hz, ζ = 0.4) where each link’s input is the previous link’s output, and print the time of each link’s peak after a step input. How much delay does each link add?
3. **Cape plan.** A character runs, stops and turns to camera in an eight-second shot. Write the simulation plan: pre-roll, pins, guide animation, collision proxies, wind and where you would blend to keys.
