# Chapter 2: Steering and movement


Steering turns a goal such as "reach the door" or "catch the player" into smooth, believable motion, one small acceleration at a time. This chapter builds the classic steering behaviours described by Craig Reynolds (Reynolds 1999): seek, flee, arrive, pursue, evade, wander, obstacle avoidance and separation. It then shows how to combine several behaviours into one movement. Every later chapter that moves a character uses this code.

## 2.1 Why not just move to the target?

The simplest way to move a character toward a point is to set its position a little closer each frame. It works, and for some games, such as grid-based tactics, it is exactly right. For characters that should move like physical things it looks wrong: they start and stop instantly, turn on the spot, and slide through each other.

Reynolds' insight was to give each character a velocity that changes gradually, and to express every behaviour as a **steering force**: the acceleration that would bend the current velocity toward a desired one. The character's motion then always has momentum, and behaviours can be added together because they all produce the same kind of output.

Reynolds split motion into three layers: **action selection** (choosing a goal), **steering** (choosing a direction and speed to pursue it) and **locomotion** (animating legs, wheels or wings to produce that motion). This chapter is about the middle layer. Locomotion belongs to the animation system, and action selection is the subject of Chapters 5 to 8.

## 2.2 A vector type

Steering is written in vectors. Each two-dimensional vector has an x and a y component and supports addition, subtraction, scaling, length and the dot product. If those are new, *Game Programming Fundamentals* covers them with diagrams. Save this listing as `vec.py`; the rest of the book imports it.

```python
# file: vec.py
"""A small immutable 2D vector for the examples in this book."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec2:
    x: float = 0.0
    y: float = 0.0

    def __add__(self, o): return Vec2(self.x + o.x, self.y + o.y)
    def __sub__(self, o): return Vec2(self.x - o.x, self.y - o.y)
    def __mul__(self, k): return Vec2(self.x * k, self.y * k)
    __rmul__ = __mul__
    def __truediv__(self, k): return Vec2(self.x / k, self.y / k)
    def __neg__(self): return Vec2(-self.x, -self.y)

    def dot(self, o): return self.x * o.x + self.y * o.y
    def length(self): return math.hypot(self.x, self.y)
    def dist(self, o): return (self - o).length()

    def normalized(self):
        n = self.length()
        return Vec2(self.x / n, self.y / n) if n > 1e-9 else Vec2(0.0, 0.0)

    def truncate(self, max_len):
        n = self.length()
        return self * (max_len / n) if n > max_len else self

    def perp(self):
        """The vector rotated 90 degrees anticlockwise."""
        return Vec2(-self.y, self.x)

    def rotated(self, angle):
        c, s = math.cos(angle), math.sin(angle)
        return Vec2(self.x * c - self.y * s, self.x * s + self.y * c)

    def __repr__(self): return f"({self.x:.2f}, {self.y:.2f})"
```

Three operations matter most here. `normalized()` returns a vector of length one in the same direction, which turns an offset into a pure direction. `truncate(n)` caps a vector's length, which is how speed and force limits are enforced. `perp()` rotates a vector a quarter turn, which gives "sideways" for any heading.

## 2.3 The agent and its update

A steering agent has a position, a velocity, a maximum speed and a maximum force. Each frame, a behaviour returns a steering acceleration, the agent caps it at its maximum force, adds it to the velocity, caps the velocity at the maximum speed, and moves. This is Euler integration, the simplest method there is; *Game Programming Fundamentals* explains why a fixed time step keeps it stable.

All the behaviours in this chapter work the same way. Each one works out a **desired velocity**, the velocity the agent would have if it could change instantly, and returns the acceleration needed to reach it over a short response time. That one helper, `steer_toward`, is the whole trick. Save this listing as `steering.py`.

```python
# file: steering.py
"""Reynolds-style steering behaviours. Each behaviour returns a steering
acceleration; Agent.update applies it with simple Euler integration."""
import random
from vec import Vec2


class Agent:
    def __init__(self, pos, vel=Vec2(), max_speed=4.0, max_force=10.0, radius=0.5):
        self.pos, self.vel = pos, vel
        self.max_speed, self.max_force, self.radius = max_speed, max_force, radius
        self.heading = vel.normalized() if vel.length() > 0 else Vec2(1, 0)

    def update(self, steering, dt):
        steering = steering.truncate(self.max_force)
        self.vel = (self.vel + steering * dt).truncate(self.max_speed)
        self.pos = self.pos + self.vel * dt
        if self.vel.length() > 1e-3:
            self.heading = self.vel.normalized()


RESPONSE = 0.25  # seconds over which a behaviour tries to reach its desired velocity


def steer_toward(agent, desired_vel):
    return (desired_vel - agent.vel) / RESPONSE


def seek(agent, target):
    return steer_toward(agent, (target - agent.pos).normalized() * agent.max_speed)


def flee(agent, threat, panic_distance=float("inf")):
    offset = agent.pos - threat
    if offset.length() > panic_distance:
        return Vec2()
    return steer_toward(agent, offset.normalized() * agent.max_speed)


def arrive(agent, target, slow_radius=3.0):
    offset = target - agent.pos
    dist = offset.length()
    if dist < 1e-6:
        return steer_toward(agent, Vec2())
    speed = agent.max_speed * min(1.0, dist / slow_radius)
    return steer_toward(agent, offset * (speed / dist))


def predict(agent, other, max_prediction=2.0):
    """Where `other` will be by the time `agent` could reach it."""
    dist = (other.pos - agent.pos).length()
    speed = agent.vel.length()
    t = max_prediction if speed <= dist / max_prediction else dist / speed
    return other.pos + other.vel * t


def pursue(agent, quarry, max_prediction=2.0):
    return seek(agent, predict(agent, quarry, max_prediction))


def evade(agent, threat, max_prediction=2.0, panic_distance=float("inf")):
    return flee(agent, predict(agent, threat, max_prediction), panic_distance)


class Wander:
    """Seek a point that drifts around a circle projected ahead of the agent."""
    def __init__(self, distance=2.0, radius=1.0, jitter=4.0, seed=0):
        self.distance, self.radius, self.jitter = distance, radius, jitter
        self.rng = random.Random(seed)
        self.local = Vec2(radius, 0.0)  # point on the circle, in the agent's frame

    def __call__(self, agent, dt):
        j = self.jitter * dt
        nudge = Vec2(self.rng.uniform(-j, j), self.rng.uniform(-j, j))
        self.local = (self.local + nudge).normalized() * self.radius
        h = agent.heading
        world = agent.pos + h * self.distance + h * self.local.x + h.perp() * self.local.y
        return seek(agent, world)


def avoid_obstacles(agent, obstacles, lookahead=3.0):
    """Steer sideways from the nearest circular obstacle in a corridor ahead.
    obstacles is a list of (centre, radius) pairs."""
    h = agent.heading
    reach = lookahead * max(agent.vel.length() / agent.max_speed, 0.3)
    nearest = None
    for centre, r in obstacles:
        rel = centre - agent.pos
        ahead, side = rel.dot(h), rel.dot(h.perp())
        if 0 < ahead < reach + r and abs(side) < r + agent.radius:
            if nearest is None or ahead < nearest[0]:
                nearest = (ahead, side, r)
    if nearest is None:
        return Vec2()
    ahead, side, r = nearest
    urgency = 1.0 + (reach - ahead) / reach
    away = -1.0 if side > 0 else 1.0                       # push to the other side
    lateral = h.perp() * (away * agent.max_force * urgency)
    braking = h * (-0.3 * agent.max_force * (reach - ahead) / reach)
    return lateral + braking


def separation(agent, neighbours, radius=1.5):
    force = Vec2()
    for other in neighbours:
        if other is agent:
            continue
        offset = agent.pos - other.pos
        d = offset.length()
        if 1e-6 < d < radius:
            force = force + offset.normalized() * (agent.max_force * (radius - d) / radius)
    return force


def weighted_sum(agent, weighted):
    """Blend [(weight, force), ...] and truncate to the agent's max force."""
    total = Vec2()
    for w, f in weighted:
        total = total + f * w
    return total.truncate(agent.max_force)


def prioritized(agent, forces):
    """Spend the force budget on forces in priority order (highest first)."""
    total, budget = Vec2(), agent.max_force
    for f in forces:
        n = f.length()
        if n < 1e-9:
            continue
        if n >= budget:
            return total + f * (budget / n)
        total, budget = total + f, budget - n
    return total
```

The two limits, `max_speed` and `max_force`, are the main tuning controls. A high maximum force with a low maximum speed gives a nimble character that turns sharply. A low maximum force gives a heavy one that drifts wide in turns, like a truck or a spaceship. Changing two numbers produces very different personalities, which is one reason designers like steering.

## 2.4 Seek, flee and arrive

**Seek** sets the desired velocity to full speed straight at the target. **Flee** is the opposite: full speed straight away from a threat, optionally only when the threat is inside a panic distance. Both are one line each in `steering.py`.

Seek has a flaw: it never slows down. When it reaches the target it overshoots, turns around, overshoots again, and orbits. **Arrive** fixes this by scaling the desired speed down inside a slowing radius, so the agent decelerates smoothly and stops on the target. This listing runs both for six seconds toward a point ten metres away.

```python
# arrive_vs_seek.py
from vec import Vec2
from steering import Agent, seek, arrive

target = Vec2(10, 0)
for name, behaviour in [("seek", seek), ("arrive", arrive)]:
    agent = Agent(Vec2(0, 0))
    print(f"{name:>6}:", end="")
    for step in range(1, 61):
        agent.update(behaviour(agent, target), dt=0.1)
        if step % 10 == 0:
            print(f"  t={step/10:.0f}s x={agent.pos.x:5.2f} v={agent.vel.length():4.2f}", end="")
    print()
```

Output:

```text
  seek:  t=1s x= 3.21 v=3.97  t=2s x= 7.20 v=4.00  t=3s x=10.60 v=1.00  t=4s x= 9.55 v=1.72  t=5s x= 9.71 v=0.69  t=6s x= 9.55 v=0.62
arrive:  t=1s x= 3.21 v=3.97  t=2s x= 7.20 v=4.00  t=3s x= 9.58 v=1.02  t=4s x= 9.96 v=0.11  t=5s x=10.00 v=0.01  t=6s x=10.00 v=0.00
```

Both behave identically while far from the target. After that, seek overshoots to 10.6 and is still oscillating with speed left over at six seconds, while arrive settles on 10.00 and stops. Use arrive for anything that should stop at its destination, and seek for things that should hit the target hard, such as a missile.

## 2.5 Pursue and evade

Seeking a moving target aims at where the target is, so the chaser always lags behind and ends up running along a curve. **Pursue** aims at where the target will be. It predicts the target's future position by extrapolating its current velocity over a look-ahead time, roughly the time the pursuer would need to cover the distance, capped so the prediction stays sensible. **Evade** does the same prediction and flees from the future position.

In this test a runner moves in a straight line while a faster hunter tries to catch it, once with seek and once with pursue.

```python
# pursue_vs_seek.py
from vec import Vec2
from steering import Agent, seek, pursue

def chase(behaviour):
    runner = Agent(Vec2(0, 8), vel=Vec2(3, 0), max_speed=3.0)
    hunter = Agent(Vec2(0, 0), max_speed=4.0)
    for step in range(1, 301):
        runner.update(Vec2(), dt=0.05)              # runs straight along y = 8
        hunter.update(behaviour(hunter, runner), dt=0.05)
        if hunter.pos.dist(runner.pos) < 0.5:
            return step * 0.05
    return None

print(f"seek   caught the runner after {chase(lambda h, r: seek(h, r.pos)):.2f} s")
print(f"pursue caught the runner after {chase(pursue):.2f} s")
```

Output:

```text
seek   caught the runner after 5.00 s
pursue caught the runner after 3.45 s
```

Pursue cuts the corner and catches the runner about thirty percent sooner. The prediction is crude, a straight-line guess, but it is cheap and good enough for most games. Against a target that changes direction often, shorten the maximum prediction so the pursuer does not commit to a guess that is already wrong.

## 2.6 Wander

Characters that idle or roam need motion that looks purposeful but random. Picking a random direction every frame produces a jittery shuffle, because each frame contradicts the last. Reynolds' **wander** behaviour keeps a target point on a circle projected ahead of the agent and nudges that point by a small random amount each frame. Because the point moves a little at a time, the heading changes smoothly: the agent drifts in long curves.

This listing compares wander with naive random seeking over thirty seconds.

```python
# wander_vs_random.py
import math, random
from vec import Vec2
from steering import Agent, Wander, seek

def average_turn(trail):
    turns = []
    for a, b, c in zip(trail, trail[1:], trail[2:]):
        u, v = (b - a).normalized(), (c - b).normalized()
        turns.append(math.degrees(math.acos(max(-1.0, min(1.0, u.dot(v))))))
    return sum(turns) / len(turns)

wanderer, wander = Agent(Vec2(), vel=Vec2(1, 0), max_speed=2.0), Wander(seed=7)
jittery, rng = Agent(Vec2(), vel=Vec2(1, 0), max_speed=2.0), random.Random(7)
trail_w, trail_j = [], []
for _ in range(300):
    wanderer.update(wander(wanderer, 0.1), 0.1)
    random_point = jittery.pos + Vec2(1, 0).rotated(rng.uniform(0, 2 * math.pi))
    jittery.update(seek(jittery, random_point), 0.1)
    trail_w.append(wanderer.pos)
    trail_j.append(jittery.pos)

print(f"wander:          average turn {average_turn(trail_w):5.1f} degrees per step, "
      f"ended {trail_w[-1].length():.1f} m from start")
print(f"random seeking:  average turn {average_turn(trail_j):5.1f} degrees per step, "
      f"ended {trail_j[-1].length():.1f} m from start")
```

Output:

```text
wander:          average turn   9.5 degrees per step, ended 5.2 m from start
random seeking:  average turn  50.3 degrees per step, ended 2.7 m from start
```

Wander turns about a fifth as sharply per step and covers ground, while random seeking jitters near its start. The three wander parameters shape the result: a larger `distance` makes turns gentler, a larger `radius` allows sharper turns, and a larger `jitter` makes the direction change more often.

## 2.7 Obstacle avoidance

Steering toward a goal ignores everything in the way. **Obstacle avoidance** looks ahead along the agent's heading for obstacles inside a corridor as wide as the agent, and if it finds one, pushes sideways away from it, harder the closer it is. The look-ahead distance grows with speed, so fast agents react earlier. `avoid_obstacles` in `steering.py` implements this for circular obstacles: it converts each obstacle's centre into the agent's local frame, with one coordinate along the heading and one to the side, which makes the corridor test two comparisons.

Avoidance alone has no goal, so it is always combined with another behaviour. Here an agent uses arrive to reach the right side of the map, with avoidance weighted three times as strongly. The map is drawn with y increasing upward; `#` is an obstacle and `.` is the agent's trail.

```python
# avoid_obstacles_demo.py
from vec import Vec2
from steering import Agent, arrive, avoid_obstacles, weighted_sum

obstacles = [(Vec2(8, 4.2), 1.8), (Vec2(15, 3.0), 1.5)]
start, goal = Vec2(1, 4), Vec2(22, 4)
agent = Agent(start)
trail = []
closest = float("inf")
for _ in range(200):
    force = weighted_sum(agent, [(3.0, avoid_obstacles(agent, obstacles)),
                                 (1.0, arrive(agent, goal))])
    agent.update(force, dt=0.1)
    trail.append(agent.pos)
    for c, r in obstacles:
        closest = min(closest, c.dist(agent.pos) - r)

W, H = 24, 9
grid = [[" "] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        if any(Vec2(x, y).dist(c) <= r for c, r in obstacles):
            grid[y][x] = "#"
for p in trail:
    x, y = round(p.x), round(p.y)
    if 0 <= x < W and 0 <= y < H and grid[y][x] == " ":
        grid[y][x] = "."
grid[round(start.y)][round(start.x)] = "S"
grid[round(goal.y)][round(goal.x)] = "G"
for row in reversed(grid):          # draw with y increasing upwards
    print("".join(row))
print(f"closest approach to an obstacle edge: {closest:.2f}")
print(f"final position {agent.pos}, distance to goal {agent.pos.dist(goal):.2f}")
```

Output:

```text
                        
                        
        #               
       ###              
 S...  ###    ###    .G 
    ...###    ###  ...  
      ........###...    
              ....      
                        
closest approach to an obstacle edge: 0.43
final position (22.00, 4.00), distance to goal 0.00
```

The agent swings around both obstacles, never touching either, and still stops exactly on its goal. Steering avoidance is for small, local obstacles: other characters, barrels, pillars. It is not a substitute for pathfinding. An agent steering toward a goal on the far side of a long wall will slide along the wall forever, because avoidance only ever looks a few metres ahead. Chapters 3 and 4 find routes through the level; steering then follows the route and handles the clutter along the way.

## 2.8 Separation and groups

When several agents seek the same point, they converge into a single spot and overlap. **Separation** pushes each agent away from neighbours that are too close, with a force that grows as the gap shrinks. It is one of the three rules of Reynolds' flocking model (Reynolds 1987), alongside alignment and cohesion, which Chapter 10 completes.

```python
# crowd_separation.py
import itertools, random
from vec import Vec2
from steering import Agent, arrive, separation, weighted_sum

def crowd(use_separation):
    rng = random.Random(1)
    agents = [Agent(Vec2(rng.uniform(0, 4), rng.uniform(0, 4))) for _ in range(8)]
    goal = Vec2(12, 2)
    for _ in range(150):
        forces = []
        for a in agents:
            parts = [(1.0, arrive(a, goal))]
            if use_separation:
                parts.append((2.0, separation(a, agents)))
            forces.append(weighted_sum(a, parts))
        for a, f in zip(agents, forces):       # update after computing all forces
            a.update(f, dt=0.1)
    gap = min(a.pos.dist(b.pos) for a, b in itertools.combinations(agents, 2))
    centre = sum((a.pos for a in agents), Vec2()) / len(agents)
    return gap, centre.dist(goal)

for flag in (False, True):
    gap, off = crowd(flag)
    print(f"separation={str(flag):5}  closest pair {gap:.2f} m apart, group centre {off:.2f} m from goal")
```

Output:

```text
separation=False  closest pair 0.00 m apart, group centre 0.00 m from goal
separation=True   closest pair 1.13 m apart, group centre 0.00 m from goal
```

Without separation, all eight agents end on the same point. With it, the closest pair stays more than a metre apart while the group as a whole still arrives. Notice that the listing computes every agent's force before moving any of them. If you move each agent as soon as its force is computed, later agents react to positions from the current frame and earlier ones to the previous frame, which introduces a subtle bias that depends on list order.

Checking every pair of agents costs time proportional to the square of the number of agents. Up to a few dozen agents this does not matter. For hundreds, store agents in a spatial grid or hash so that each agent only checks the cells around it; *Data Structures and Algorithms* covers spatial hashing.

## 2.9 Combining behaviours

Real characters run several behaviours at once: follow a path, avoid obstacles, keep away from teammates. There are two common ways to combine them, and `steering.py` contains both.

**Weighted blending** multiplies each force by a weight, adds them up and caps the total. It is simple and smooth, and it is what the examples above use. Its weakness is that forces can cancel. An agent between two obstacles may get equal pushes left and right and drive straight into the gap between them, or an agent may be pulled into a wall because the goal force outweighs avoidance.

**Prioritised arbitration** orders the behaviours by importance, such as avoid collisions, then separation, then follow the path, and spends the force budget in that order. Lower-priority behaviours get whatever budget is left. When collision is imminent, avoidance uses the whole budget and the goal waits. The `prioritized` function implements this. Many games use a hybrid: weighted blending within a priority level, and priority between levels.

Both methods have a deeper limitation: they combine behaviours reactively, one frame at a time, with no notion of the future. When many agents must move through each other without collisions, such as crowds crossing a plaza, velocity-based methods such as Reciprocal Velocity Obstacles and ORCA (van den Berg et al. 2008, 2011) work much better. They choose each agent's velocity so that no collision happens within a time horizon, assuming every other agent does its share. Chapter 10 returns to them.

## 2.10 Making movement look good

A few details separate movement that looks right from movement that merely works.

- **Turn rate limits.** Even with a force limit, an agent at low speed can spin instantly. Cap the change in heading per second, separately from the force, for characters with bodies.
- **Smooth the heading.** Average the heading over a few frames before you use it to orient the model, or small velocity changes will make the character twitch.
- **Separate facing from moving.** Characters often look at something other than where they walk, such as a guard strafing while aiming. Keep a facing direction distinct from the velocity.
- **Match animation to speed.** Locomotion systems blend walk and run cycles by speed. Clamp steering to speeds the animations support, or feet will slide.
- **Arrive at an orientation.** For characters that must stop facing a direction, such as a guard taking up a post, steer the facing toward the target heading as the agent arrives.

## 2.11 Common mistakes

- **Using seek where arrive is needed.** The character orbits its destination.
- **Forgetting to cap force and speed.** Behaviours that produce huge accelerations make agents teleport and break blending.
- **Expecting avoidance to replace pathfinding.** Local avoidance cannot escape concave obstacles or find a route around a building.
- **Updating agents in place.** Compute all steering, then apply it, or results depend on update order.
- **Tuning with a variable time step.** Steering behaves differently at 30 and 144 frames per second unless you integrate with a fixed step.

## 2.12 Summary

Steering represents every movement goal as an acceleration toward a desired velocity, capped by a maximum force, so that agents move with momentum and behaviours can be blended. Seek and flee head toward or away from a point, arrive decelerates to stop, pursue and evade predict a moving target's future position, wander produces smooth random roaming, obstacle avoidance looks ahead for collisions, and separation keeps groups apart. Behaviours combine by weighted blending or by priority. Steering handles local movement only; routes through a level come from pathfinding.

## 2.13 Exercises

1. Add a `face(agent, target)` function that returns a desired heading, and modify `Agent` with a `max_turn_rate` in radians per second so that the heading turns toward the velocity no faster than that rate. What happens to arrive when the turn rate is very low?
2. Implement **interpose**: steer to the midpoint between two moving agents, predicting where both will be. A bodyguard that interposes between the player and an enemy is a classic use.
3. Write **path following**: given a list of waypoints, seek the current waypoint and switch to the next one when within a radius, using arrive only on the last. Test it on a square path.
4. In the obstacle avoidance demo, change the avoidance weight from 3.0 to 0.5. What happens, and why? Then replace `weighted_sum` with `prioritized` using the same two forces and compare.
5. Implement **hide**: given a threat and a list of circular obstacles, compute for each obstacle the point just behind it as seen from the threat, and arrive at the nearest one.
6. The separation listing checks every pair. Implement a spatial hash with cells as wide as the separation radius, and use it to find neighbours. Confirm that the result is identical and measure the speed with 500 agents.
