# Chapter 7. Physics characters: stable control, balance and recovery


The second book (Chapter 12) built an active ragdoll arm: a PD motor at the shoulder following keyed animation, with inverse dynamics added so soft gains could still track the keys. Two problems stop that approach from scaling to a whole body in a game. The first is numerical: stiff gains at a game’s time step make an explicit PD controller explode. The second is physical: a body that follows a standing animation with soft motors falls over, because nothing in a joint-by-joint controller knows about balance. This chapter fixes both, then shows how production systems blend physics and animation.

## Why stiff motors explode

A PD motor computes torque from the error now and applies it over the coming time step. If the gains are high and the step is long, the correction overshoots the target by more than the original error, the next correction overshoots by more again, and the joint spins away. The limit is roughly that the step must be shorter than about two divided by the joint’s natural frequency √(kₚ / I). A game stepping physics at 60 Hz hits that limit at quite modest gains for light parts such as hands and fingers.

**Stable PD**, by Jie Tan, Karen Liu and Greg Turk (2011), evaluates the PD terms at the *end* of the step instead of the start, using the position and velocity the joint will have after it. That turns the controller into a small implicit equation, which for one joint can be solved in closed form. The paper’s own formulation predicts the next position from the current velocity and is stable whenever k_d ≥ kₚΔt; the listing uses the fully implicit form, which evaluates position and velocity together at the end of the step and needs no such condition.

```python
# c07_spd.py (one step)
kd = 2 * math.sqrt(kp * I)            # critical damping for these gains
...
if stable:
    # Evaluate the PD terms at the END of the step (position and velocity after
    # it), the idea of Tan, Liu and Turk's stable PD, and solve for the new
    # velocity in closed form: (I + dt*kd + dt^2*kp) v' = I v + dt*(kp*(qt - q) + tg)
    qd = (I * qd + DT * (kp * (qt - q) + tg)) / (I + DT * kd + DT * DT * kp)
else:
    qdd = (kp * (target(t) - q) - kd * qd + tg) / I
    qd += DT * qdd
q += DT * qd                      # semi-implicit Euler position update
```

The arm is the second book’s 3 kg, 0.6 m rod following the same keyed swing from hanging to horizontal and back, but now at 60 steps per second instead of 240, with critically damped gains.

Output (run; largest tracking error over the swing):

```text
   kp      kd     explicit PD error    stable PD error
    50     8.5        40.67 deg           40.56 deg 
   300    20.8        19.13 deg           19.18 deg 
  1000    37.9      4428.69 deg           10.74 deg 
  3000    65.7       unstable             6.23 deg 
 10000   120.0       unstable             3.41 deg 
100000   379.5       unstable             1.07 deg 
```

At low gains both controllers behave the same: soft and laggy. At kₚ = 1,000 the explicit controller has already lost control and spun thousands of degrees, and above that it diverges. The stable controller stays well behaved at any gain and tracks better and better as the gains rise, down to about 1 degree. This is why physics engines commonly solve joint drives implicitly, inside the constraint solver, rather than applying them as explicit forces, and why the gains an animator sees in an engine are rarely the raw numbers in a textbook.

Stable control removes the explosion but not the trade-off from the second book: high gains still make a character react to impacts like a statue. The usual answer remains the one shown there: soft gains plus a feed-forward torque from the animation (inverse dynamics or the engine’s equivalent), with gains raised only on the joints that must hold a pose firmly.

## Balance: the capture point

Standing is not a joint-level problem. A standing human is an inverted pendulum: the centre of mass sits about 0.9 m above the feet, and the only way to keep it there is to move the **centre of pressure** (the point under the feet where the ground pushes back) by shifting weight between heel and toe. The centre of pressure can only be inside the **support polygon**, the area of the feet on the ground.

Robotics research gave animation a compact tool for this, the **capture point** (Jerry Pratt and colleagues, 2006): for a linear inverted pendulum with centre-of-mass position x, velocity v and height z, the point ξ = x + v / ω, where ω = √(g / z). If the capture point is inside the support polygon, the body can come to rest by shifting weight alone. If it is outside, it cannot: the character must step, and stepping onto the capture point stops it.

The listing pushes a simulated standing character forward with increasing force (as an instant change in velocity) and lets an ankle controller try to recover by moving the centre of pressure within a foot that reaches 5 cm behind and 15 cm in front of the ankle.

```python
# c07_balance.py (core)
def push_test(dv, seconds=3.0):
    x, v = CENTRE, dv                   # standing over mid-foot, then shoved forward
    for _ in range(int(seconds / DT)):
        xi = x + v / W
        p = min(TOE, max(HEEL, xi + K * (xi - CENTRE)))   # ideal COP, clamped to the foot
        v += DT * W * W * (x - p); x += DT * v
        if abs(x - CENTRE) > 0.5: return False, None       # leaned too far: a fall
    return True, x
```

Output (run):

```text
pendulum frequency 3.30 rad/s; ankle alone can absorb up to 0.33 m/s (capture point reaches the toe)
 push (m/s)  capture point (m)   ankle only     step that centres it (m)
   0.15          0.095           recovers       none
   0.30          0.141           recovers       none
   0.32          0.147           recovers       none
   0.34          0.153           falls          0.10
   0.50          0.201           falls          0.15
   0.80          0.292           falls          0.24
```

The simulation agrees with the formula to within the size of a push: every push up to 0.32 m/s is recovered by weight shift alone, and every push from 0.34 m/s up falls, exactly where the capture point crosses the toe at 0.15 m. Beyond that, the table says how big a step is needed to stop: 10 cm for a light shove, 24 cm for a hard one. That single number is what a recovery system needs to choose between a **stagger** (a small step), a **lunge** (a big step), a **stumble** (several steps, each re-planned with the new capture point) and a **fall** (no step is long enough, so play the fall and hand over to the ragdoll).

For animators this gives a principled answer to a question usually settled by feel: how hard must a hit be before the character steps? It also explains why wide stances look stable and why characters bracing for a hit shift their weight toward it: both move the support polygon to contain more possible capture points.

## Walking controllers

Walking under physics needs more than balance in place. **SIMBICON** (KangKang Yin, Kevin Loken and Michiel van de Panne, 2007) showed that a simple controller can produce robust physics-based walking: a pose-tracking state machine for each phase of the step, plus a feedback rule that sets the swing hip’s target angle from the centre of mass’s horizontal distance from the stance ankle and its velocity (θ_d = θ_d0 + c_d·d + c_v·v), which moves the landing foot further ahead when the body leans or moves faster. That rule is the capture point idea in another form: step further when moving faster or leaning more. Later work, and the reinforcement-learning methods the second book described, replaced hand-tuned rules with learned policies, but the same principle sits underneath them.

## Blending physics and animation in production

Games rarely run characters under full physics. The production pattern is a **blend weight per body region**, animated over time:

| Situation | Physics weight | Motors |
| --- | --- | --- |
| Normal locomotion and acting | 0 (pure animation) | Off |
| Light hit reaction | 0.2 to 0.5 on the hit limb and spine for a fraction of a second | Strong, following the animation |
| Stagger | 0.5 to 0.8 on the upper body; procedural or authored steps below | Medium, with the capture point choosing the steps |
| Knockdown and fall | Rising to 1 over a few frames | Weakening, so the body goes limp naturally |
| Getting up | Blending back to 0 | Off; play a get-up clip chosen to match the ragdoll’s final pose (face up or face down) |

Two details make or break it. **Matching the get-up**: measure which way the ragdoll ended up (pelvis facing up or down, which side) and choose and align the get-up clip to that pose, then blend back to animation over a few frames. And **energy**: a character switched to physics at a moment of large velocity keeps that velocity, which is right; one switched with velocities that were never physically consistent (a teleporting root, a hand moving impossibly fast between two keys) flings itself. Clean root motion and physically plausible keys matter.

Unreal Engine’s physical animation component and Physics Control, Unity’s articulation bodies with drives, and middleware such as NaturalMotion’s Euphoria have implemented these patterns in different ways; the principles carry across.

## Exercises

1. **Critical step.** For the arm in `c07_spd.py`, find the largest kₚ for which explicit PD stays stable at 60 Hz, and compare it with the estimate from the step-size limit Δt < 2 / √(kₚ / I).
2. **A child and a giant.** Rerun `c07_balance.py` for a centre of mass at 0.55 m (a child) and 1.6 m (a large creature) with the foot scaled in proportion to height. Who can absorb a bigger push without stepping, and why does that match what you see in reference?
3. **Bracing.** A character expecting a push from the front leans back so its centre of mass sits 2 cm behind mid-foot before the push. How much more push can it absorb without stepping?
