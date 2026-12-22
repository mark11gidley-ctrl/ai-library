# Game AI: A Practical Guide to Intelligent Characters and Worlds

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches you to build the artificial intelligence that makes games feel alive: guards that patrol and investigate, enemies that flank and take cover, squads that move together, strategy opponents that expand and attack, dungeons that build themselves, and difficulty that bends to the player. By the last chapter you will be able to choose the right technique for a character, implement it, tune it and debug it.

Game AI is not the same discipline as academic AI. A game character does not need to be optimal. It needs to be fun to play against, readable to the player, cheap enough to run sixty times a second for dozens of characters at once, and easy for designers to tune. Most of the techniques in this book are decades old, simple, and still the backbone of commercial games in 2026, because they meet those needs better than anything newer. The book also covers the newer tools, reinforcement learning, machine-learned agents and language models, honestly: where they help, where they fail, and how studios actually use them.

It is the fifth book in the game development part of the Coding section of this library. The other four cover the ground this one builds on and are written to be read alongside it:

| Book | What it covers that this book assumes or skips |
| --- | --- |
| *Game Programming Fundamentals* | The game loop, fixed time steps, vectors, collision, entity structure and frame budgets |
| *Browser 3D Games with three.js* | Rendering and interaction in the browser, where you can port this book's examples to see them move in 3D |
| *Unity and C#* | Unity's NavMesh components, ML-Agents and the C# patterns for wiring AI into a Unity scene |
| *Godot and GDScript* | Godot's navigation servers, signals and nodes for building the same behaviours in Godot |

From the general programming books, *Data Structures and Algorithms* covers graphs, priority queues and Dijkstra's algorithm in depth, and *Clean Code and Software Design* covers the design patterns, such as State and Strategy, that game AI code leans on. From the AI part of the library, *Reinforcement Learning* and *AI Agents and Autonomous Systems* go far deeper into learning and language-model agents than Chapter 14 can, and *Large Language Models* explains how the models behind talking characters work.

### Who it is for

1. **Game programmers** who can already build a game loop and want enemies, allies and systems that behave well.
2. **Designers and technical designers** who want to understand what the programmers are building, so they can tune it and ask for the right things.
3. **AI and machine learning people** who want to know how games really use AI and why most shipped games still rely on hand-built techniques.
4. **Hobbyists and students** building their own games who want a single book that covers the whole field from movement to learning.

You should be comfortable with Python functions, classes, lists and dictionaries, and with two-dimensional vectors. *Programming Fundamentals with Python* covers the first; Chapter 2 of this book reviews the vector maths it needs.

### How the book is organised

| Part | Chapters | What you learn |
| --- | --- | --- |
| Foundations | 1 | What game AI is for, how it is structured, and how it fits in a frame |
| Movement | 2 to 4 | Steering behaviours, A* pathfinding, navigation meshes, flow fields and hierarchical paths |
| Decision-making | 5 to 8 | Finite state machines, behavior trees, utility AI, goal-oriented action planning and HTN planners |
| Awareness and groups | 9 to 10 | Perception, memory and blackboards; squads, formations, flocking and crowds |
| Systems | 11 to 13 | Strategy game AI and Monte Carlo tree search, procedural content generation, difficulty and player modeling |
| Learning | 14 | Reinforcement learning agents, imitation, machine-learned NPCs and language-model characters, with their limits |
| Craft | 15 | Testing, debugging, visualising and profiling game AI |

Every chapter has the same parts: what it teaches, explanations with worked examples, the mistakes people commonly make, a summary and exercises. Solutions to every exercise are in Appendix A, a glossary is in Appendix B, references to the original papers and talks are in Appendix C, and Appendix D records exactly how the code was tested.

### How to use the code

The examples are written in Python 3 using only the standard library, so you can run every one of them with nothing to install. Python is not what most shipped games use for their AI, which is usually C++, C# or a scripting language such as GDScript or Lua. It is used here because it is short and readable, so the ideas show through. Each technique ports directly to the engine of your choice, and the companion books show the engine-specific parts.

The examples draw their worlds as text grids in the terminal. That keeps them small, and text output can be checked automatically. Once a technique works in text, moving it into a real engine is a matter of replacing the print statements with drawing calls.

Every code listing was run before publication. On 2026-12-21 every Python listing in this book was extracted from the finished text and run with Python 3.13.18 on Linux. Each one ran without error, and where a listing is followed by a block marked **Output**, that block is the exact text the program printed. Listings that use randomness set a fixed seed so that you get the same output. Appendix D describes the procedure and lists every listing.

### A note on scope and honesty

Game AI is a craft as much as a science, and a lot of what studios know lives in conference talks rather than papers. Where this book describes how a specific shipped game worked, it cites the talk or paper where the developers said so, and Appendix C lists them. Where something is common practice rather than documented fact, the text says so. Claims about the state of machine learning and language models describe the field as of late 2026; that part of the field moves fast, so check the dates.

## Chapter 1: What game AI is, and what it is not

Game AI is the code that makes non-player things in a game appear to think: characters, opponents, companions, crowds, and the hidden systems that pace the experience. This chapter explains what that code is for, how it is usually structured, and the constraints that shape every technique in the rest of the book.

### 1.1 The goal is the player's experience

In academic AI, an agent is judged by how well it achieves its goal. A chess engine that wins more often is better. In games, the AI's goal is to create an experience for a human player, and winning is often the wrong goal.

Consider a guard in a stealth game. A guard that always knows where the player is, never misses a shot and never gives up would be easy to build: give it the player's position every frame and aim perfectly. It would also make the game unplayable. A good stealth guard is deliberately imperfect. It has a limited view cone, it hears footsteps only within a range, it gets suspicious before it gets certain, it says out loud what it is doing so the player can react, and it eventually gives up the search. Every one of those features is a design decision about the player's experience, not an attempt to be smart.

This leads to the first principle of the field:

> Game AI should be judged by what the player perceives, not by what the code computes.

A character that makes a clever decision the player cannot see has wasted the computation. A character that makes a simple decision and announces it ("Flanking left!") seems intelligent. Developers of the first *Halo* games and of *F.E.A.R.* both described this effect in their talks: players credited the AI with intelligence it did not have whenever its behaviour was visible and readable (Isla 2005; Orkin 2006).

### 1.2 What players want from AI

Across genres, players respond well to AI that is:

- **Readable.** The player can tell what a character is doing and why. Animation, barks (short spoken lines), and clear state changes all help.
- **Consistent.** The same situation produces similar behaviour, so the player can learn and plan. Randomness is fine within limits; arbitrary behaviour is not.
- **Fair.** The AI plays by rules the player believes in. An enemy that sees through walls feels like cheating even if it makes the game easier to build.
- **Challenging at the right level.** Hard enough to need skill, not so hard it feels hopeless. Chapter 13 covers how to adjust this.
- **Varied.** Different enemy types and personalities, so the game does not feel repetitive.
- **Responsive.** Characters react to what the player does, including things the designers did not plan for.

Notice that "optimal" is not on the list. Many of the hardest problems in game AI are about making characters worse in believable ways.

### 1.3 The three layers

Most game AI code can be divided into three layers, a structure popularised by Millington's textbook (Millington 2019) and used throughout this book.

1. **Movement** turns a decision into motion. Given "go to the door" or "chase the player", it computes velocities and steering. Chapters 2 to 4.
2. **Decision-making** chooses what to do. Given the character's knowledge, it picks a behaviour such as patrol, attack, flee or reload. Chapters 5 to 8.
3. **Strategy** coordinates many characters or plans over long time scales. Given the whole situation, it decides where squads go, what to build, which region to defend. Chapters 10 and 11.

Around these sit two supporting systems: **perception**, which decides what each character knows about the world (Chapter 9), and **world representation**, which describes the level in a form the AI can reason about, such as navigation meshes, cover points and influence maps.

The layers talk to each other through simple interfaces. A decision layer that says "move to cover point 17" does not care whether the movement layer uses A* on a grid or a navigation mesh. Keeping these interfaces small is one of the most useful habits in game AI programming, because it lets you replace one layer without rewriting the others.

### 1.4 The frame budget

A game runs a loop. Each pass through the loop, called a frame or a tick, reads input, updates the world, and draws it. At 60 frames per second each frame has about 16.7 milliseconds for everything, and AI usually gets a small share of that, often one to three milliseconds, shared among every character. *Game Programming Fundamentals* covers the loop itself; here is what it means for AI.

**AI does not have to run every frame.** Movement and steering usually update every frame because motion must be smooth. Decisions can update a few times a second; a guard that reconsiders its plan five times a second still seems responsive. Strategic layers can update once every few seconds. Spreading this work over time is called **time slicing**.

**Expensive work is spread across frames.** A pathfinding request for a distant goal can be computed over several frames while the character starts walking in roughly the right direction. Chapter 4 shows how.

**Characters far from the player can be simplified.** A technique called **level of detail (LOD) for AI** runs full logic for characters near the camera and cheaper logic for distant ones. An off-screen villager does not need to path around every chair.

Here is the shape of an AI update inside a fixed-step game loop. It is pseudocode, because the details belong to the engine.

```text
every frame (dt seconds):
    sense:    update what each agent can perceive         (cheap, staggered)
    think:    for agents whose decision timer expired:
                  choose a behaviour                       (a few times a second)
    act:      for every agent:
                  steering/movement toward current target  (every frame)
    strategy: if the strategy timer expired:
                  re-plan squads, economy, director        (every few seconds)
```

### 1.5 Agents, the sense-think-act loop and knowledge

The basic unit of game AI is the **agent**: something that perceives its surroundings, decides and acts. The cycle of sensing, thinking and acting is the oldest idea in the field and still the most useful way to organise agent code.

An important detail is what the agent is allowed to know. Code can read anything in the game's memory, including the player's exact position. Good agents do not. They act on a **knowledge model**, a record of what they have perceived and remember, which may be out of date or wrong. A guard who saw the player run behind a crate should search behind the crate, even if the player has since crawled away. Acting on stale knowledge is what makes stealth games work. Chapter 9 builds this properly.

### 1.6 Authoring: designers are your users

AI programmers rarely work alone. Designers decide how characters should behave, and they need to tune that behaviour without asking a programmer to change code. This shapes the choice of technique:

- **Finite state machines** are easy to draw and understand but become tangled as they grow.
- **Behavior trees** are editable in visual tools and reusable, which is why most major engines ship a behavior tree editor.
- **Utility systems** expose numbers and curves that designers can tune.
- **Planners** let designers add actions and goals without wiring every transition, but are harder to predict.
- **Machine-learned policies** are the hardest to author: you shape them indirectly through rewards and data.

There is no single best technique. Many shipped games combine several: a behavior tree for overall structure, utility scores for choosing targets, a planner for a few complex characters, and steering for movement.

### 1.7 A short history

Game AI grew alongside games. The ghosts in Namco's *Pac-Man* (1980) are a famous early example of distinct personalities from simple rules: each ghost chooses a different target tile relative to the player, so their combined behaviour seems coordinated. In the 1990s, real-time strategy games drove pathfinding research, and Craig Reynolds' steering behaviours (Reynolds 1987, 1999) gave characters natural movement. The 2000s brought behavior trees, popularised by Damian Isla's account of *Halo 2* (Isla 2005), and goal-oriented action planning, popularised by Jeff Orkin's work on *F.E.A.R.* (Orkin 2006). Utility AI was codified in the late 2000s and 2010s (Mark 2009; Dill and Mark 2010), and pacing systems such as *Left 4 Dead*'s AI Director (Booth 2009) showed AI shaping the whole experience rather than single characters.

Machine learning arrived in game AI research through game-playing milestones such as DeepMind's Atari agents (Mnih et al. 2015), AlphaGo (Silver et al. 2016), AlphaStar for *StarCraft II* (Vinyals et al. 2019), OpenAI Five for *Dota 2* (Berner et al. 2019) and Sony's GT Sophy for *Gran Turismo* (Wurman et al. 2022). Those projects showed that learning can reach superhuman play, at very large cost. Since 2023, large language models have been used to drive conversational characters and agent simulations (Park et al. 2023). Chapter 14 covers where these stand in shipped games.

### 1.8 Common mistakes

- **Building the smartest AI instead of the most fun.** Start from the experience you want and work back.
- **Letting agents read the truth.** Acting on information the agent could not have perceived feels like cheating.
- **Hiding the AI's reasoning.** If the player cannot see why a character acted, the cleverness is wasted.
- **Running everything every frame.** Decisions rarely need it; budget the work.
- **Tangling layers.** Decisions that compute their own paths, or movement code that makes decisions, become impossible to change.

### 1.9 Summary

Game AI exists to create an experience for the player. It should be readable, consistent, fair and appropriately challenging, not optimal. Most game AI divides into movement, decision-making and strategy, supported by perception and world representation. It runs inside a tight frame budget, so work is time-sliced and simplified for distant characters. Agents act on their own knowledge rather than the game's truth. The choice of technique depends as much on who authors and tunes the behaviour as on what the behaviour is.

### 1.10 Exercises

1. Pick a game you know well. Describe one AI character in terms of the three layers: how it moves, how it decides and whether any strategy layer coordinates it.
2. List three ways a stealth guard could be made deliberately imperfect, and say what each adds to the player's experience.
3. A game has 200 villagers and a 2 millisecond AI budget per frame at 60 frames per second. If a villager's decision costs 0.05 milliseconds and its movement update costs 0.004 milliseconds, can every villager decide every frame? Propose a schedule that fits.
4. Explain the difference between the game's state and an agent's knowledge model, with an example where they differ.
5. A designer says "I want the enemies to feel smarter." Write three questions you would ask before writing any code.
## Chapter 2: Steering and movement

Steering turns a goal such as "reach the door" or "catch the player" into smooth, believable motion, one small acceleration at a time. This chapter builds the classic steering behaviours described by Craig Reynolds (Reynolds 1999): seek, flee, arrive, pursue, evade, wander, obstacle avoidance and separation. It then shows how to combine several behaviours into one movement. Every later chapter that moves a character uses this code.

### 2.1 Why not just move to the target?

The simplest way to move a character toward a point is to set its position a little closer each frame. It works, and for some games, such as grid-based tactics, it is exactly right. For characters that should move like physical things it looks wrong: they start and stop instantly, turn on the spot, and slide through each other.

Reynolds' insight was to give each character a velocity that changes gradually, and to express every behaviour as a **steering force**: the acceleration that would bend the current velocity toward a desired one. The character's motion then always has momentum, and behaviours can be added together because they all produce the same kind of output.

Reynolds split motion into three layers: **action selection** (choosing a goal), **steering** (choosing a direction and speed to pursue it) and **locomotion** (animating legs, wheels or wings to produce that motion). This chapter is about the middle layer. Locomotion belongs to the animation system, and action selection is the subject of Chapters 5 to 8.

### 2.2 A vector type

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

### 2.3 The agent and its update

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

### 2.4 Seek, flee and arrive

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

### 2.5 Pursue and evade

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

### 2.6 Wander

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

### 2.7 Obstacle avoidance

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

### 2.8 Separation and groups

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

### 2.9 Combining behaviours

Real characters run several behaviours at once: follow a path, avoid obstacles, keep away from teammates. There are two common ways to combine them, and `steering.py` contains both.

**Weighted blending** multiplies each force by a weight, adds them up and caps the total. It is simple and smooth, and it is what the examples above use. Its weakness is that forces can cancel. An agent between two obstacles may get equal pushes left and right and drive straight into the gap between them, or an agent may be pulled into a wall because the goal force outweighs avoidance.

**Prioritised arbitration** orders the behaviours by importance, such as avoid collisions, then separation, then follow the path, and spends the force budget in that order. Lower-priority behaviours get whatever budget is left. When collision is imminent, avoidance uses the whole budget and the goal waits. The `prioritized` function implements this. Many games use a hybrid: weighted blending within a priority level, and priority between levels.

Both methods have a deeper limitation: they combine behaviours reactively, one frame at a time, with no notion of the future. When many agents must move through each other without collisions, such as crowds crossing a plaza, velocity-based methods such as Reciprocal Velocity Obstacles and ORCA (van den Berg et al. 2008, 2011) work much better. They choose each agent's velocity so that no collision happens within a time horizon, assuming every other agent does its share. Chapter 10 returns to them.

### 2.10 Making movement look good

A few details separate movement that looks right from movement that merely works.

- **Turn rate limits.** Even with a force limit, an agent at low speed can spin instantly. Cap the change in heading per second, separately from the force, for characters with bodies.
- **Smooth the heading.** Average the heading over a few frames before you use it to orient the model, or small velocity changes will make the character twitch.
- **Separate facing from moving.** Characters often look at something other than where they walk, such as a guard strafing while aiming. Keep a facing direction distinct from the velocity.
- **Match animation to speed.** Locomotion systems blend walk and run cycles by speed. Clamp steering to speeds the animations support, or feet will slide.
- **Arrive at an orientation.** For characters that must stop facing a direction, such as a guard taking up a post, steer the facing toward the target heading as the agent arrives.

### 2.11 Common mistakes

- **Using seek where arrive is needed.** The character orbits its destination.
- **Forgetting to cap force and speed.** Behaviours that produce huge accelerations make agents teleport and break blending.
- **Expecting avoidance to replace pathfinding.** Local avoidance cannot escape concave obstacles or find a route around a building.
- **Updating agents in place.** Compute all steering, then apply it, or results depend on update order.
- **Tuning with a variable time step.** Steering behaves differently at 30 and 144 frames per second unless you integrate with a fixed step.

### 2.12 Summary

Steering represents every movement goal as an acceleration toward a desired velocity, capped by a maximum force, so that agents move with momentum and behaviours can be blended. Seek and flee head toward or away from a point, arrive decelerates to stop, pursue and evade predict a moving target's future position, wander produces smooth random roaming, obstacle avoidance looks ahead for collisions, and separation keeps groups apart. Behaviours combine by weighted blending or by priority. Steering handles local movement only; routes through a level come from pathfinding.

### 2.13 Exercises

1. Add a `face(agent, target)` function that returns a desired heading, and modify `Agent` with a `max_turn_rate` in radians per second so that the heading turns toward the velocity no faster than that rate. What happens to arrive when the turn rate is very low?
2. Implement **interpose**: steer to the midpoint between two moving agents, predicting where both will be. A bodyguard that interposes between the player and an enemy is a classic use.
3. Write **path following**: given a list of waypoints, seek the current waypoint and switch to the next one when within a radius, using arrive only on the last. Test it on a square path.
4. In the obstacle avoidance demo, change the avoidance weight from 3.0 to 0.5. What happens, and why? Then replace `weighted_sum` with `prioritized` using the same two forces and compare.
5. Implement **hide**: given a threat and a list of circular obstacles, compute for each obstacle the point just behind it as seen from the threat, and arrive at the nearest one.
6. The separation listing checks every pair. Implement a spatial hash with cells as wide as the separation radius, and use it to find neighbours. Confirm that the result is identical and measure the speed with 500 agents.
## Chapter 3: Graphs, grids and A* pathfinding

Pathfinding finds a route from where a character is to where it wants to be, around walls and through doors, at the lowest cost. This chapter builds A*, the algorithm almost every game uses, on a grid map. It explains heuristics and why they matter, compares A* with Dijkstra's algorithm and greedy search on the same map, and finishes by turning a jagged grid path into a smooth one.

### 3.1 The level as a graph

Pathfinding algorithms do not work on levels; they work on **graphs**. A graph is a set of **nodes** (places) connected by **edges** (ways to move between places), each edge with a **cost** (how expensive the move is, usually distance, sometimes time or danger). Turning a level into a graph is a design decision, and the three common choices are:

- **Grids**: each cell is a node, and edges join neighbouring cells. Simple to build and to edit, natural for tile-based games and real-time strategy games, but wasteful in open areas and blocky to walk.
- **Waypoint graphs**: designers or tools place points around the level and connect those with a clear line between them. Compact, but characters can only stand on the network, and placing points by hand is slow.
- **Navigation meshes**: the walkable floor is divided into convex polygons, and edges join polygons that share a side. The standard in 3D games since the mid-2000s. Chapter 4 covers them.

The search algorithm is the same for all three, so this chapter uses grids, which are easiest to see. *Data Structures and Algorithms* covers graph representations and breadth-first search in depth; here we go straight to the algorithm games use.

The grid module reads a map from text. Walls are `#`, floor is `.`, and mud `~` costs three times as much to cross, which lets us test that the search really minimises cost rather than steps. Moves go in eight directions, and diagonal moves are forbidden when they would cut the corner of a wall, which stops characters clipping through the edges of buildings.

```python
# file: grid.py
"""Text-based grid maps: '#' wall, '.' floor, '~' mud (costs 3), 'S' start, 'G' goal;
any other letter is open floor that labels a place."""
import math

COSTS = {".": 1.0, "S": 1.0, "G": 1.0, "~": 3.0}
STEPS4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
STEPS8 = STEPS4 + [(1, 1), (1, -1), (-1, 1), (-1, -1)]


class Grid:
    def __init__(self, text, diagonal=True):
        self.rows = [list(line) for line in text.strip("\n").split("\n")]
        self.h, self.w = len(self.rows), len(self.rows[0])
        self.diagonal = diagonal
        self.start = self.find("S")
        self.goal = self.find("G")

    def find(self, ch):
        for y, row in enumerate(self.rows):
            if ch in row:
                return (row.index(ch), y)
        return None

    def passable(self, cell):
        x, y = cell
        return 0 <= x < self.w and 0 <= y < self.h and self.rows[y][x] != "#"

    def terrain(self, cell):
        return COSTS.get(self.rows[cell[1]][cell[0]], 1.0)   # letters mark open floor

    def neighbours(self, cell):
        x, y = cell
        for dx, dy in (STEPS8 if self.diagonal else STEPS4):
            nxt = (x + dx, y + dy)
            if not self.passable(nxt):
                continue
            # No cutting corners: a diagonal move needs both side cells open.
            if dx and dy and not (self.passable((x + dx, y)) and self.passable((x, y + dy))):
                continue
            yield nxt

    def cost(self, a, b):
        step = math.sqrt(2) if a[0] != b[0] and a[1] != b[1] else 1.0
        return step * (self.terrain(a) + self.terrain(b)) / 2

    def render(self, path=(), marks=None):
        rows = [r[:] for r in self.rows]
        for (x, y) in path:
            if rows[y][x] in ".~":
                rows[y][x] = "*"
        for (x, y), ch in (marks or {}).items():
            rows[y][x] = ch
        return "\n".join("".join(r) for r in rows)


def octile(a, b):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
```

The cost of a step is its length, one for straight moves and the square root of two for diagonals, multiplied by the average terrain cost of the two cells. The `render` method draws a path on the map with `*`.

### 3.2 From Dijkstra to A*

**Dijkstra's algorithm** (Dijkstra 1959) finds the cheapest path from a start node by exploring outward in order of distance. It keeps a priority queue of nodes ordered by the cost to reach them, called g. It repeatedly removes the cheapest node, marks it done, and updates the costs of its neighbours. Because it always expands the cheapest unfinished node, the first time it reaches the goal it has found the cheapest path. Its weakness is that it explores in every direction equally, including away from the goal.

**A\*** (Hart, Nilsson and Raphael 1968) adds a guess. For each node it estimates the remaining cost to the goal with a **heuristic** h, and orders the queue by f = g + h: the cost so far plus the estimated cost to go. Nodes in the direction of the goal look cheap and are explored first; nodes behind the start look expensive and are explored late or never. With a good heuristic, A\* explores a narrow band around the best path instead of a widening circle.

A\* is still guaranteed to find the cheapest path, provided the heuristic is **admissible**: it never overestimates the true remaining cost. If it is also **consistent**, meaning the estimate never drops by more than the cost of a step, A\* never needs to revisit a node it has closed. The straight-line distance is admissible because no path is shorter than a straight line.

Here is A\* written for any graph. It takes functions for neighbours, step cost and heuristic, so the same code searches grids, navigation meshes and waypoint graphs.

```python
# file: astar.py
"""A* search over any graph described by neighbours() and cost() functions."""
import heapq
import itertools


def astar(start, goal, neighbours, cost, heuristic, weight=1.0):
    """Return (path, path_cost, nodes_expanded). path is [] if goal unreachable."""
    tie = itertools.count()                       # breaks ties without comparing nodes
    open_heap = [(weight * heuristic(start, goal), next(tie), start)]
    g = {start: 0.0}
    came_from = {start: None}
    closed = set()
    while open_heap:
        _, _, node = heapq.heappop(open_heap)
        if node in closed:
            continue                              # a stale, more expensive duplicate
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = came_from[node]
            return path[::-1], g[goal], len(closed)
        closed.add(node)
        for nxt in neighbours(node):
            new_g = g[node] + cost(node, nxt)
            if new_g < g.get(nxt, float("inf")):
                g[nxt] = new_g
                came_from[nxt] = node
                f = new_g + weight * heuristic(nxt, goal)
                heapq.heappush(open_heap, (f, next(tie), nxt))
    return [], float("inf"), len(closed)


def zero(a, b):
    return 0.0
```

Three details make this implementation correct and fast.

1. **Stale entries are skipped, not removed.** When a cheaper route to a node is found, the code pushes a new entry rather than updating the old one, because Python's `heapq` cannot decrease a key in place. When the old, more expensive entry is popped later, the `closed` check discards it. This "lazy deletion" is the standard approach in practice.
2. **A counter breaks ties.** If two entries have the same f, the heap compares the next item in the tuple. Without the counter it would compare nodes, which may not be comparable at all.
3. **The path is rebuilt backwards.** Each node records the node it was reached from; following those links from the goal gives the path in reverse.

### 3.3 Choosing a heuristic

The heuristic must match how the agent moves.

- **Manhattan distance**, the sum of horizontal and vertical distance, is exact for four-direction movement with no obstacles and admissible for it. With diagonal moves it overestimates.
- **Octile distance** is exact for eight-direction movement with diagonals costing the square root of two: take as many diagonal steps as the smaller difference, then go straight. Use it for eight-direction grids.
- **Euclidean distance**, the straight line, is admissible for any movement but underestimates on grids, so A\* explores more than it needs to.

If terrain costs vary, the heuristic should assume the cheapest terrain everywhere, or it may overestimate. Our map's cheapest terrain costs one per unit, so octile distance stays admissible.

The closer an admissible heuristic is to the truth, the fewer nodes A\* expands. A heuristic of zero turns A\* into Dijkstra's algorithm. A heuristic that overestimates, multiplied by a **weight** greater than one, makes A\* greedier: it explores fewer nodes but may return a longer path. A huge weight ignores g almost entirely, which is **greedy best-first search**. This listing runs all four on the same map.

```python
# file: maps.py
"""Maps shared by the pathfinding examples."""

CAVERN = """
##########################
#S.......#...............#
#........#.......~~~~....#
#........#.......~~~~....#
#....#####.......~~~~....#
#....#...........~~~~....#
#....#...######..~~~~....#
#........#....#..........#
#........#....#.......G..#
##########################
"""
```

The comparison itself imports the map and runs each search in turn.

```python
# compare_searches.py
from grid import Grid, octile
from astar import astar, zero
from maps import CAVERN

grid = Grid(CAVERN)
searches = {
    "Dijkstra (h = 0)": dict(heuristic=zero),
    "A* (octile)": dict(heuristic=octile),
    "Weighted A* (w=2)": dict(heuristic=octile, weight=2.0),
    "Greedy best-first": dict(heuristic=lambda a, b: 1000 * octile(a, b)),
}
for name, kw in searches.items():
    path, cost, expanded = astar(grid.start, grid.goal, grid.neighbours, grid.cost, **kw)
    print(f"{name:<19} cost {cost:6.2f}   cells expanded {expanded:3}")
path, _, _ = astar(grid.start, grid.goal, grid.neighbours, grid.cost, octile)
print(grid.render(path))
```

Output:

```text
Dijkstra (h = 0)    cost  27.31   cells expanded 131
A* (octile)         cost  27.31   cells expanded  71
Weighted A* (w=2)   cost  28.14   cells expanded  41
Greedy best-first   cost  29.31   cells expanded  27
##########################
#S.......#...............#
#.*......#.......~~~~....#
#.*......#.......~~~~....#
#..*.#####.......~~~~....#
#..*.#..********.~~~~....#
#..*.#.*.######.*~~~~....#
#...***..#....#..*****...#
#........#....#.......G..#
##########################
```

The numbers show the trade-off clearly. Dijkstra and A\* find the same cheapest path, but A\* expands about half as many cells. Weighted A\* expands fewer again and returns a path about three percent more expensive. Greedy search expands the fewest but returns the most expensive path. In the drawn path, notice that A\* skirts the lower edge of the mud patch instead of crossing it. The route along the edge is exactly as long as a route through the mud, so any extra cost for mud makes the edge route strictly cheaper.

Weighted A\* is a genuinely useful tool in games. Its paths are guaranteed to cost no more than the weight times the optimum, and players rarely notice a path a few percent longer, while they always notice a frame-rate stutter. Many games search with a weight between 1.1 and 1.5.

### 3.4 What A* costs, and how games keep it cheap

A\* on a grid of N cells takes time roughly proportional to N log N in the worst case, when the goal is unreachable and every cell is explored. That worst case matters: a request for a path to a sealed room explores the entire map before giving up. Some standard defences:

- **Check reachability first.** Label each connected region of the map once, with a flood fill, and refuse requests whose start and goal are in different regions. This turns the worst case into a lookup.
- **Cap the search.** Stop after a fixed number of expansions and return the best partial path, toward the node with the lowest h. The agent walks toward the goal and asks again later.
- **Spread searches over frames.** Run a few hundred expansions per frame for each request. Chapter 4 shows how.
- **Use a coarser graph.** Hierarchical pathfinding, navigation meshes and waypoint graphs have far fewer nodes than a fine grid. Chapter 4 again.
- **Cache.** Many agents often want paths to the same few places, such as a base or an objective. A flow field (Chapter 4) computes one answer for all of them.

The benchmark collection at Moving AI Lab (Sturtevant 2012) provides thousands of maps from commercial games with known optimal path costs, which makes it the standard way to test a grid pathfinder for correctness and speed.

### 3.5 Smoothing the path

A grid path zigzags: it can only move in eight directions, so a diagonal route across an open room becomes a staircase. Characters that follow it cell by cell look robotic. The fix is to keep only the waypoints the character actually needs. From each kept waypoint, look ahead along the path for the farthest point that can be reached in a straight line without touching a wall, and jump straight there. This is called **string pulling**, because it is like pulling a string tight along the path.

```python
# file: smoothing.py
"""Line of sight on a grid and greedy path smoothing ("string pulling")."""


def line_of_sight(grid, a, b, samples_per_cell=4):
    """True if the straight segment between cell centres a and b crosses no wall
    and no mud. Samples the segment densely, which is simple and robust."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0)) * samples_per_cell
    for i in range(n + 1):
        t = i / n if n else 0.0
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        # Check every cell the agent's centre could touch at this sample.
        for cx in {int(x + 0.5 - 1e-9), int(x + 0.5 + 1e-9)}:
            for cy in {int(y + 0.5 - 1e-9), int(y + 0.5 + 1e-9)}:
                if not grid.passable((cx, cy)) or grid.terrain((cx, cy)) > 1.0:
                    return False
    return True


def smooth(grid, path):
    """Keep only the waypoints needed: from each kept point, jump to the
    farthest later point that is still directly visible."""
    if len(path) < 3:
        return list(path)
    out, i = [path[0]], 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not line_of_sight(grid, path[i], path[j]):
            j -= 1
        out.append(path[j])
        i = j
    return out
```

This listing smooths the A\* path from the previous section and marks the kept waypoints with their numbers.

```python
# smooth_path.py
import math
from grid import Grid, octile
from astar import astar
from smoothing import smooth
from maps import CAVERN

def length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))

grid = Grid(CAVERN)
path, cost, _ = astar(grid.start, grid.goal, grid.neighbours, grid.cost, octile)
waypoints = smooth(grid, path)
print(f"A* path:      {len(path)} cells, length {length(path):.2f}")
print(f"smoothed:     {len(waypoints)} waypoints, length {length(waypoints):.2f}")
print("waypoints:", waypoints)
marks = {p: str(i) for i, p in enumerate(waypoints)}
print(grid.render(marks=marks))
```

Output:

```text
A* path:      25 cells, length 27.31
smoothed:     8 waypoints, length 26.24
waypoints: [(1, 1), (4, 7), (6, 7), (9, 5), (15, 5), (16, 6), (17, 7), (22, 8)]
##########################
#0.......#...............#
#........#.......~~~~....#
#........#.......~~~~....#
#....#####.......~~~~....#
#....#...3.....4.~~~~....#
#....#...######.5~~~~....#
#...1.2..#....#..6.......#
#........#....#.......7..#
##########################
```

Twenty-five cells become eight waypoints, and the walked length drops by about a unit because the character now cuts across open space instead of zigzagging. The steering code from Chapter 2 can follow these waypoints directly.

The line-of-sight test checks every cell the character's centre could touch along the segment and refuses to cross mud, so the smoothed path keeps the same cost profile as the original. It is deliberately conservative: it treats a segment that grazes a wall corner as blocked. That keeps characters off corners, which is usually what you want, but it means this greedy method does not always find the shortest smooth path.

For better results there are **any-angle** algorithms such as Theta\* (Nash et al. 2007), which do the line-of-sight check during the search rather than afterward and produce paths close to the true shortest straight-line route. On navigation meshes, the funnel algorithm in Chapter 4 produces the exact shortest path through the corridor of polygons.

### 3.6 Variations you will meet

A\* has many relatives. You do not need to implement them all, but you should know what they are for.

- **Bidirectional search** runs one search forward from the start and one backward from the goal and stops when they meet. Useful when both ends are known and the graph is large.
- **Jump Point Search** (Harabor and Grastien 2011) speeds up A\* on uniform-cost grids by skipping over runs of open cells that cannot be part of a better path, often by an order of magnitude, with the same optimal result.
- **Iterative deepening A\*** (IDA\*) uses almost no memory by repeating depth-first searches with an increasing cost limit. Rarely used in games today but standard for puzzles such as sliding tiles.
- **D\* Lite** (Koenig and Likhachev 2002) repairs an existing path when the map changes instead of searching from scratch, which suits units exploring unknown or changing terrain.
- **Hierarchical A\*** (HPA\*, Botea et al. 2004) searches a coarse abstraction of the map first and refines only the parts it needs. Chapter 4.

### 3.7 Common mistakes

- **An inadmissible heuristic by accident.** Using Manhattan distance with diagonal moves, or forgetting that terrain can cost less than one, silently produces non-optimal paths.
- **Corner cutting.** Allowing diagonal moves between two walls lets characters walk through the corner of a building.
- **Searching for unreachable goals.** Without a reachability check, a path to a sealed area explores the whole map every time it is requested.
- **Comparing nodes in the heap.** Without a tie-breaker, equal priorities make Python compare nodes, which fails for nodes that cannot be ordered.
- **Following the raw grid path.** Characters stair-step across open rooms; smooth the path and let steering handle the motion.

### 3.8 Summary

Pathfinding searches a graph built from the level: a grid, a waypoint graph or a navigation mesh. Dijkstra's algorithm finds the cheapest path by expanding nodes in order of cost so far; A\* adds an admissible heuristic estimate of the cost remaining and finds the same path while expanding far fewer nodes. The heuristic must match the movement rules: Manhattan for four directions, octile for eight. Weighting the heuristic trades path quality for speed with a known bound. Games protect themselves from A\*'s worst case with reachability checks, search caps, time slicing and coarser graphs, and smooth grid paths by string pulling.

### 3.9 Exercises

1. Change the mud's cost in `COSTS` to 1.0, so that it costs the same as floor. Predict whether the path changes and whether its cost changes, then run the listing and check.
2. Run `compare_searches.py` with `Grid(CAVERN, diagonal=False)` and the Manhattan heuristic. How do the costs and expansions compare with the eight-direction version?
3. Write `connected_regions(grid)` that labels every passable cell with a region number using a flood fill, and a `reachable(a, b)` check that uses it. Add a sealed room to the map and confirm that requests into it return immediately.
4. Add a maximum expansion count to `astar`. When it runs out, return the path to the closed node with the smallest heuristic value. Test it with a limit of 20.
5. Prove that octile distance is admissible on an eight-direction grid where every terrain cost is at least one.
6. Modify `astar` to accept several goal cells and stop at whichever is cheapest to reach, using the minimum heuristic over all goals. A unit looking for the nearest health pack is the classic use.
## Chapter 4: Navigation meshes, flow fields and hierarchical pathfinding

A\* on a fine grid works, but it does not scale to large 3D levels, hundreds of units or long journeys. This chapter covers the three standard answers: navigation meshes, which describe walkable space with a few large polygons; flow fields, which answer one question for many units at once; and hierarchy and time slicing, which keep long searches from stalling a frame.

### 4.1 Navigation meshes

A **navigation mesh**, or navmesh, divides the walkable floor of a level into **convex polygons**. Convex matters: inside a convex polygon, any two points can be joined by a straight line that stays inside it, so a character can walk freely within a polygon without any further pathfinding. Polygons that share an edge are neighbours, and the shared edge is called a **portal**.

Navmeshes have three big advantages over grids.

1. **Fewer nodes.** An open courtyard that would be thousands of grid cells is one or two polygons, so A\* has far less to search.
2. **Exact shape.** Polygons follow walls at any angle, so paths hug real geometry instead of a staircase approximation.
3. **Freedom of position.** Characters can stand anywhere inside a polygon, not only on cell centres or waypoints, which makes movement and formation positions natural.

Nobody builds navmeshes by hand for large levels. Tools generate them from level geometry, taking into account the character's radius, height, maximum slope and step height. The most widely used is Mikko Mononen's open-source Recast and Detour library, which voxelises the level, finds walkable surfaces, and builds polygons. It is the basis of Unreal Engine's navigation system and of many in-house engines. Unity and Godot ship their own navmesh baking; the *Unity and C#* and *Godot and GDScript* books cover those components. Characters of different sizes usually get separate navmeshes, because a gap a goblin fits through may block a giant.

### 4.2 Searching a navmesh

Searching a navmesh is A\* again: the nodes are polygons, the edges are portals, and the cost between neighbours is the distance between polygon centres. The result is a **corridor**, the sequence of polygons the character will walk through. A corridor is not yet a path: the character still needs exact points to walk to. Walking from centre to centre would zigzag needlessly through wide polygons.

The **funnel algorithm** turns a corridor into the shortest path through it. Picture standing at the start, looking through the first portal. Its two ends define a funnel, a wedge of directions you can walk in a straight line. Step through the portals one by one, narrowing the wedge to each new portal's ends. When the next portal lies entirely to one side of the wedge, the straight line must bend: the wedge's corner on that side becomes a waypoint, and the process restarts from there. The result touches only the corners the path has to bend around. The version here follows Mononen's "simple stupid funnel algorithm" (Mononen 2010), which does it in a single loop.

```python
# file: navmesh.py
"""A tiny navigation mesh: convex polygons, A* over polygons, and the
funnel algorithm to pull the corridor into the shortest straight path."""
import math
from astar import astar


def cross(o, a, b):
    """Twice the signed area of triangle o-a-b: > 0 if b is left of o->a."""
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


class NavMesh:
    def __init__(self, polygons):
        self.polys = polygons                      # each: list of (x, y), anticlockwise
        self.centre = [(sum(p[0] for p in poly) / len(poly),
                        sum(p[1] for p in poly) / len(poly)) for poly in polygons]
        self.links = {i: {} for i in range(len(polygons))}   # i -> {j: (left, right)}
        edges = {}
        for i, poly in enumerate(polygons):
            for k in range(len(poly)):
                a, b = poly[k], poly[(k + 1) % len(poly)]
                key = frozenset((a, b))
                if key in edges:
                    j, (ja, jb) = edges[key]
                    # Leaving polygon i through edge a->b: b is on the left.
                    self.links[i][j] = (b, a)
                    self.links[j][i] = (jb, ja)
                else:
                    edges[key] = (i, (a, b))

    def locate(self, p):
        for i, poly in enumerate(self.polys):
            if all(cross(poly[k], poly[(k + 1) % len(poly)], p) >= 0 for k in range(len(poly))):
                return i
        return None

    def find_path(self, start, goal):
        s, g = self.locate(start), self.locate(goal)
        if s is None or g is None:
            return None, []
        corridor, _, _ = astar(
            s, g,
            neighbours=lambda i: self.links[i].keys(),
            cost=lambda i, j: math.dist(self.centre[i], self.centre[j]),
            heuristic=lambda i, j: math.dist(self.centre[i], self.centre[j]))
        portals = [self.links[a][b] for a, b in zip(corridor, corridor[1:])]
        return corridor, funnel(start, goal, portals)


def funnel(start, goal, portals):
    """Simple stupid funnel algorithm (after Mononen 2010)."""
    portals = [(start, start)] + portals + [(goal, goal)]
    path = [start]
    apex, left, right = start, portals[0][0], portals[0][1]
    apex_i = left_i = right_i = 0
    i = 1
    while i < len(portals):
        pl, pr = portals[i]
        # Try to narrow the funnel from the right side.
        if cross(apex, right, pr) >= 0:
            if apex == right or cross(apex, left, pr) < 0:
                right, right_i = pr, i
            else:                                  # right crossed over left
                path.append(left)
                apex, apex_i = left, left_i
                left = right = apex
                left_i = right_i = apex_i
                i = apex_i + 1
                continue
        # Try to narrow the funnel from the left side.
        if cross(apex, left, pl) <= 0:
            if apex == left or cross(apex, right, pl) > 0:
                left, left_i = pl, i
            else:                                  # left crossed over right
                path.append(right)
                apex, apex_i = right, right_i
                left = right = apex
                left_i = right_i = apex_i
                i = apex_i + 1
                continue
        i += 1
    if path[-1] != goal:
        path.append(goal)
    return path
```

The level in this test is a U shape built from five rectangles, so the path from the bottom of the left arm to the bottom of the right arm has to go up, across and down.

```python
# navmesh_demo.py
from navmesh import NavMesh

def rect(x0, y0, x1, y1):           # anticlockwise corners
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

# A U-shaped level: down the left, across the top, down the right.
mesh = NavMesh([
    rect(0, 0, 4, 7),     # 0 left column, lower part
    rect(0, 7, 4, 10),    # 1 top-left corner
    rect(4, 7, 12, 10),   # 2 top corridor
    rect(12, 7, 16, 10),  # 3 top-right corner
    rect(12, 0, 16, 7),   # 4 right column, lower part
])
corridor, path = mesh.find_path((2, 1), (14, 1))
print("polygon corridor:", corridor)
print("straight path:   ", path)
corridor, path = mesh.find_path((1, 9), (6, 8))
print("short trip:      ", corridor, path)
```

Output:

```text
polygon corridor: [0, 1, 2, 3, 4]
straight path:    [(2, 1), (4, 7), (12, 7), (14, 1)]
short trip:       [1, 2] [(1, 9), (6, 8)]
```

The corridor visits all five polygons, but the path needs only two corners: the inner corners of the U at (4, 7) and (12, 7). A trip inside open space produces a straight line with no waypoints at all. That is the shortest path through the corridor, exactly, with no smoothing step.

Two practical notes. First, real characters have width, so they should not walk precisely on a corner; either the navmesh is shrunk by the character radius when it is built, as Recast does, or the path is pushed away from corners afterward. Second, finding the start polygon is a search in itself. The `locate` method here tests every polygon, which is fine for five; real systems use a spatial index.

### 4.3 Off-mesh links and special movement

Not all movement happens on the floor. Characters jump gaps, climb ladders, vault low walls, use doors and take teleporters. Navmesh systems represent these as **off-mesh links**: extra edges between two points on the mesh, with their own cost and an animation or action to play. The search treats them like any other edge. When the character reaches a link, the movement layer hands control to the animation that performs it, then resumes steering on the other side.

Links can also be conditional: a door that is locked for some characters, a ladder only humans can climb. The simplest way to support this is to give each link a set of flags and pass the character's capabilities into the neighbour function, skipping links it cannot use.

### 4.4 Flow fields

When many units head for the same place, running A\* for each one repeats almost the same work again and again. A **flow field** flips the problem around. Run Dijkstra's algorithm once, outward from the goal, to compute every cell's cost to the goal; this is the **integration field**. Then give each cell an arrow pointing at its cheapest neighbour; this is the **flow field**. Any unit anywhere just reads the arrow under its feet and follows it. The technique was popularised for large real-time strategy crowds, notably in Elijah Emerson's account of the pathfinding in *Supreme Commander 2* (Emerson 2013).

```python
# file: flowfield.py
"""Flow fields: one Dijkstra pass from the goal gives every cell its cost to
the goal; each cell then points at its cheapest neighbour."""
import heapq

ARROWS = {(1, 0): ">", (-1, 0): "<", (0, 1): "v", (0, -1): "^",
          (1, 1): "\\", (-1, -1): "\\", (1, -1): "/", (-1, 1): "/"}


def integration_field(grid, goal):
    dist = {goal: 0.0}
    heap = [(0.0, goal)]
    while heap:
        d, cell = heapq.heappop(heap)
        if d > dist[cell]:
            continue
        for nxt in grid.neighbours(cell):       # moves are symmetric on our grids
            nd = d + grid.cost(cell, nxt)
            if nd < dist.get(nxt, float("inf")):
                dist[nxt] = nd
                heapq.heappush(heap, (nd, nxt))
    return dist


def flow_field(grid, dist):
    flow = {}
    for cell in dist:
        best = min(grid.neighbours(cell), key=lambda n: dist.get(n, float("inf")), default=None)
        if best is not None and dist[best] < dist[cell]:
            flow[cell] = (best[0] - cell[0], best[1] - cell[1])
    return flow


def render_flow(grid, flow, goal):
    marks = {cell: ARROWS[d] for cell, d in flow.items()}
    marks[goal] = "G"
    return grid.render(marks=marks)
```

This listing builds a field toward the goal on the Chapter 3 map, then sends fifty units at it. In the drawing, `>`, `<`, `^` and `v` are straight moves, and `\` and `/` are diagonals. The small sealed room in the middle keeps its dots because no arrow can reach it.

```python
# flow_field_demo.py
import random
from grid import Grid, octile
from astar import astar
from maps import CAVERN
from flowfield import integration_field, flow_field, render_flow

grid = Grid(CAVERN)
goal = grid.goal
dist = integration_field(grid, goal)
flow = flow_field(grid, dist)
print(render_flow(grid, flow, goal))

# Fifty units scattered over the map all head for the goal.
rng = random.Random(3)
floor = [c for c in dist if c != goal]
units = rng.sample(floor, 50)
astar_work = sum(astar(u, goal, grid.neighbours, grid.cost, octile)[2] for u in units)
print(f"one flow field explored {len(dist)} cells for all 50 units")
print(f"50 separate A* searches expanded {astar_work} cells in total")

steps = 0
while any(u != goal for u in units):
    units = [u if u == goal else (u[0] + flow[u][0], u[1] + flow[u][1]) for u in units]
    steps += 1
print(f"every unit reached the goal within {steps} steps")
```

Output:

```text
##########################
#\\\v////#\\\\\\>>>>\\v//#
#\\\v////#\\\\\\v//\\\v//#
#\\\v<<<<#\\\\\\v/\\\\v//#
#\\\v#####\\\\\\v/\\\\v//#
#\\\v#>>>>>>>>>\v\\\\\v//#
#\\\v#//^######\\\\\\\v//#
#>>>>>//^#....#\\\\\\\v//#
#///////^#....#>>>>>>>G<<#
##########################
one flow field explored 164 cells for all 50 units
50 separate A* searches expanded 1668 cells in total
every unit reached the goal within 25 steps
```

One field explores each reachable cell once, 164 cells, and serves all fifty units. Fifty separate A\* searches expand about ten times as many cells in total. The gap grows with the number of units, which is why flow fields are the standard for large crowds heading to shared destinations.

Flow fields have costs of their own. A field covers the whole map, so memory grows with map size and with the number of distinct goals, and a field must be recomputed when its goal moves. Large games divide the map into sectors, compute fields only for the sectors on a coarse route, and cache them. Units also still need steering: the field says which way to go, while separation and avoidance from Chapter 2 keep units from piling into each other.

### 4.5 Hierarchical pathfinding

People plan long journeys in layers: first which cities to drive through, then which roads, then which lanes. **Hierarchical pathfinding** does the same. HPA\* (Botea, Müller and Schaeffer 2004) divides a grid into square clusters, finds the entrances between neighbouring clusters, and precomputes the cost of crossing each cluster between its entrances. A long search runs on this small abstract graph of entrances, which finds the sequence of clusters, and then refines only the first part of the route into cells. The paper reports paths within about one percent of optimal, at a fraction of the search effort, on maps from commercial games.

The idea generalises: a strategy game might plan across regions, then across a navmesh, then steer locally. The important property is that the coarse plan can be refined lazily. A unit only needs the next few metres in detail; the rest can be refined as it walks, by which time the world may have changed anyway.

### 4.6 Spreading work across frames

Even a fast search is too slow if fifty units ask for paths in the same frame. A **path service** queues requests and gives each a small budget of node expansions per frame. A character whose path is not ready yet can start walking toward the goal in a straight line or play a short "thinking" animation. Players do not notice a path that arrives a few frames late; they always notice a frame that takes too long.

Python generators make this easy to write: `yield` pauses the search mid-loop and `next()` resumes it, keeping all its state.

```python
# file: sliced.py
"""A* that does a fixed amount of work per call, so a long search can be
spread over several frames. It is a generator: next() runs one slice."""
import heapq
import itertools


def astar_sliced(start, goal, neighbours, cost, heuristic, budget=20):
    tie = itertools.count()
    open_heap = [(heuristic(start, goal), next(tie), start)]
    g, came_from, closed = {start: 0.0}, {start: None}, set()
    work = 0
    while open_heap:
        _, _, node = heapq.heappop(open_heap)
        if node in closed:
            continue
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = came_from[node]
            return path[::-1]                   # becomes StopIteration.value
        closed.add(node)
        for nxt in neighbours(node):
            new_g = g[node] + cost(node, nxt)
            if new_g < g.get(nxt, float("inf")):
                g[nxt], came_from[nxt] = new_g, node
                heapq.heappush(open_heap, (new_g + heuristic(nxt, goal), next(tie), nxt))
        work += 1
        if work % budget == 0:
            yield len(closed)                   # pause: "come back next frame"
    return []


class PathService:
    """Runs many path requests, giving each a slice of work per frame."""
    def __init__(self):
        self.jobs = {}                          # name -> generator
        self.results = {}

    def request(self, name, search):
        self.jobs[name] = search

    def tick(self):
        for name, job in list(self.jobs.items()):
            try:
                next(job)
            except StopIteration as done:
                self.results[name] = done.value
                del self.jobs[name]
```

Here three soldiers request paths in the same frame, with a budget of ten expansions each per frame.

```python
# path_service_demo.py
from grid import Grid, octile
from maps import CAVERN
from sliced import astar_sliced, PathService

grid = Grid(CAVERN)
service = PathService()
for name, start in [("archer", (1, 1)), ("knight", (6, 7)), ("scout", (20, 1))]:
    service.request(name, astar_sliced(start, grid.goal, grid.neighbours,
                                       grid.cost, octile, budget=10))
frame = 0
while service.jobs:
    frame += 1
    service.tick()
    finished = ", ".join(f"{n} ({len(p)} cells)" for n, p in service.results.items())
    print(f"frame {frame}: still searching {sorted(service.jobs)}; done: {finished or '-'}")
```

Output:

```text
frame 1: still searching ['archer', 'knight', 'scout']; done: -
frame 2: still searching ['archer', 'knight']; done: scout (8 cells)
frame 3: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 4: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 5: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 6: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 7: still searching ['archer']; done: scout (8 cells), knight (17 cells)
frame 8: still searching []; done: scout (8 cells), knight (17 cells), archer (25 cells)
```

The scout's short search finishes on the second frame and the knight's on the third, while the archer's long one takes eight frames. No frame does more than thirty expansions of work, however many long requests are queued. A production service would also prioritise requests, such as units near the camera first, and cancel requests whose agents have died or changed their minds.

### 4.7 Changing worlds

Levels change during play: doors close, bridges collapse, players build walls. Each representation copes differently.

- **Grids** update a cell and invalidate any cached paths through it. Agents whose next waypoints became blocked re-plan. D\* Lite (Chapter 3) repairs paths incrementally.
- **Navmeshes** are rebuilt in tiles. Recast divides the mesh into tiles so that a change only rebuilds the tiles it touches. Moving obstacles such as vehicles are often handled by local avoidance instead of carving the mesh.
- **Flow fields** must be recomputed for affected sectors, which is another reason to divide them into sectors.

A simple, robust rule covers most games: validate the next few waypoints every so often, and re-plan when one becomes blocked or when the agent has drifted far from its path.

### 4.8 Common mistakes

- **Walking polygon centres.** A navmesh corridor followed centre to centre zigzags. Use the funnel algorithm.
- **Ignoring agent radius.** Paths that touch corners exactly make characters scrape walls. Shrink the mesh or offset the path.
- **One navmesh for every size of character.** Large characters get stuck in gaps built for small ones.
- **Recomputing flow fields every frame.** Recompute when the goal or the map changes, and cache by goal.
- **Synchronous path requests.** A burst of requests causes a frame spike. Queue and slice them.

### 4.9 Summary

Navigation meshes describe walkable space as convex polygons, which gives fewer search nodes, paths that follow real geometry and freedom of position. A\* over polygons finds a corridor, and the funnel algorithm pulls it into the exact shortest path. Off-mesh links handle jumps, ladders and doors. Flow fields compute one Dijkstra pass from a goal that every unit can follow, which beats per-unit A\* for crowds with shared destinations. Hierarchical pathfinding plans on a coarse abstraction and refines lazily. A path service spreads search work across frames so that no frame overruns its budget.

### 4.10 Exercises

1. Add a sixth rectangle to the navmesh demo that connects the bottoms of the two arms directly, and confirm that the path now runs straight across. Then make the new rectangle very narrow; does the path still use it?
2. Extend `NavMesh` with off-mesh links: `add_link(a_point, b_point, cost)`. Represent each link as an extra edge between the polygons containing its ends. Test a "jump" across a gap.
3. The flow field drawing uses arrows that point to the cheapest neighbour. Units following it move in only eight directions. Compute a smoother direction for each cell by taking the gradient of the integration field (the difference of costs left and right, up and down) and compare the paths.
4. Implement a two-level hierarchy on the Chapter 3 map: divide it into 6 by 5 clusters, find the entrance cells along each shared border, connect entrances inside each cluster with A\*, and search the entrance graph. Compare the path cost with plain A\*.
5. Give `PathService` priorities: each request carries a priority, and the service spends its total budget of 30 expansions per frame on the highest-priority job first. What can go wrong for low-priority requests, and how would you prevent it?
## Chapter 5: Finite state machines

A finite state machine says that a character is always in exactly one of a small number of states, such as patrolling, chasing or reloading, and lists the events that move it from one state to another. It is the oldest decision-making technique in games and still one of the most used. This chapter builds a state machine for a guard, shows a table-driven variant and a stack for interruptions, and explains when state machines stop scaling and what to use instead.

### 5.1 States and transitions

A **finite state machine** (FSM) has:

- a set of **states**, each with its own behaviour, such as "patrol: walk the route" or "attack: shoot at the target";
- **transitions** between states, each with a condition, such as "patrol to chase when the player is seen";
- a **current state**, exactly one at any time.

Each frame (or each decision tick), the machine runs the current state's behaviour and checks its outgoing transitions. If one fires, the machine leaves the current state and enters the new one.

State machines are popular because they match how designers describe behaviour ("the guard patrols until it sees you, then it chases"), they can be drawn as a diagram of boxes and arrows that anyone can read, and they are cheap: only the current state's transitions are checked. Their behaviour is also easy to debug, because "which state is it in?" has one answer.

### 5.2 A state machine in code

There are many ways to write an FSM. The simplest is a variable holding the state's name and a big `if` statement that switches on it. That works for three states and becomes unreadable at ten. A better structure, the State pattern from *Clean Code and Software Design*, gives each state its own object with three hooks:

- `enter` runs once when the state becomes active, for setup such as starting an animation or a timer;
- `update` runs every tick and returns the name of the next state, or nothing to stay;
- `exit` runs once when the state is left, for cleanup.

```python
# file: fsm.py
"""A small finite state machine: each state is an object with enter, update
and exit hooks; update returns the name of the next state (or None to stay)."""


class State:
    name = "state"
    def enter(self, agent): pass
    def update(self, agent, dt): return None
    def exit(self, agent): pass


class StateMachine:
    def __init__(self, agent, states, initial, log=None):
        self.agent = agent
        self.states = {s.name: s for s in states}
        self.current = self.states[initial]
        self.previous = None
        self.time_in_state = 0.0
        self.log = log if log is not None else print
        self.current.enter(agent)

    def change(self, name, reason=""):
        if name == self.current.name:
            return
        self.current.exit(self.agent)
        self.previous, self.current = self.current, self.states[name]
        self.time_in_state = 0.0
        self.log(f"{self.previous.name:>11} -> {name:<11} {reason}")
        self.current.enter(self.agent)

    def revert(self, reason=""):
        if self.previous is not None:
            self.change(self.previous.name, reason)

    def update(self, dt):
        self.time_in_state += dt
        nxt = self.current.update(self.agent, dt)
        if nxt:
            target, reason = nxt if isinstance(nxt, tuple) else (nxt, "")
            self.change(target, reason)
```

The machine also tracks how long it has been in the current state, which many transitions need ("give up after four seconds"), and remembers the previous state so that a character can go back to what it was doing.

### 5.3 Worked example: a guard

The guard has six states. It patrols, investigates noises, chases the player when it sees them, attacks when in range, reloads when out of ammunition, and searches when it loses sight of the player, giving up after a few seconds. To keep the example self-contained, perception is a scripted timeline instead of a real sensor; Chapter 9 builds real perception.

```python
# guard_fsm.py
from fsm import State, StateMachine

class Guard:
    def __init__(self):
        self.sees_player = False
        self.heard_noise = False
        self.player_distance = 99.0
        self.ammo = 3
        self.clock = 0.0
        self.fsm = None

class Patrol(State):
    name = "patrol"
    def update(self, g, dt):
        if g.sees_player: return "chase", "(spotted the player)"
        if g.heard_noise: return "investigate", "(heard a noise)"

class Investigate(State):
    name = "investigate"
    def update(self, g, dt):
        if g.sees_player: return "chase", "(spotted the player)"
        if g.fsm.time_in_state > 3.0: return "patrol", "(nothing there)"

class Chase(State):
    name = "chase"
    def update(self, g, dt):
        if not g.sees_player: return "search", "(lost sight)"
        if g.player_distance < 8 and g.ammo > 0: return "attack", "(in range)"

class Attack(State):
    name = "attack"
    def update(self, g, dt):
        g.ammo -= 1
        if g.ammo == 0: return "reload", "(out of ammo)"
        if not g.sees_player: return "search", "(lost sight)"
        if g.player_distance >= 8: return "chase", "(target moved away)"

class Reload(State):
    name = "reload"
    def enter(self, g): g.reload_left = 2.0
    def update(self, g, dt):
        g.reload_left -= dt
        if g.reload_left <= 0:
            g.ammo = 3
            return "chase", "(reloaded)"

class Search(State):
    name = "search"
    def update(self, g, dt):
        if g.sees_player: return "chase", "(found the player again)"
        if g.fsm.time_in_state > 4.0: return "patrol", "(gave up the search)"

# A scripted timeline of what the guard perceives, one entry per second.
timeline = {
    2: dict(heard_noise=True),
    3: dict(heard_noise=False),
    4: dict(sees_player=True, player_distance=15),
    6: dict(player_distance=6),
    9: dict(player_distance=6),
    13: dict(sees_player=False),
}
guard = Guard()
guard.fsm = StateMachine(guard, [Patrol(), Investigate(), Chase(), Attack(), Reload(), Search()],
                         "patrol", log=lambda msg: print(f"t={guard.clock:4.1f}s  {msg}"))
for second in range(0, 20):
    guard.clock = float(second)
    for key, value in timeline.get(second, {}).items():
        setattr(guard, key, value)
    guard.fsm.update(1.0)
```

Output:

```text
t= 2.0s       patrol -> investigate (heard a noise)
t= 4.0s  investigate -> chase       (spotted the player)
t= 6.0s        chase -> attack      (in range)
t= 9.0s       attack -> reload      (out of ammo)
t=11.0s       reload -> chase       (reloaded)
t=12.0s        chase -> attack      (in range)
t=13.0s       attack -> search      (lost sight)
t=18.0s       search -> patrol      (gave up the search)
```

The log reads like a story: the guard hears a noise, investigates, spots the player, closes in, fires three shots, reloads, attacks again, loses the player, searches and gives up. Each transition carries a reason, which is cheap to add and invaluable when a designer asks why the guard did something. Chapter 15 returns to logging.

Notice where the logic lives. Each state knows only its own exits. Adding a new state, such as fleeing when badly hurt, means writing one class and adding transitions into it from the states that should be able to reach it. That last part is the problem this chapter ends with.

### 5.4 Table-driven machines and interruptions

For simple characters driven by discrete events, such as a shopkeeper or a door, a table of transitions is even simpler than state classes: a dictionary maps (current state, event) to the next state. Designers can edit the table in a spreadsheet or a data file without touching code.

Characters also get interrupted. A shopkeeper in the middle of a trade who spots a thief should shout, and then resume trading, not restart from idle. A **pushdown automaton**, a state machine with a stack, handles this: an interruption pushes a new state on top, and when it ends, popping it reveals the state underneath, which resumes.

```python
# shopkeeper_table.py
# A table-driven state machine plus a stack for interruptions.

TRANSITIONS = {
    ("idle", "customer_arrives"): "greet",
    ("greet", "customer_asks"): "trade",
    ("trade", "deal_done"): "idle",
    ("trade", "customer_leaves"): "idle",
    ("greet", "customer_leaves"): "idle",
}
INTERRUPTS = {"thief_spotted": "shout", "hit": "flinch"}


class Shopkeeper:
    def __init__(self):
        self.stack = ["idle"]          # top of the stack is the active state

    @property
    def state(self):
        return self.stack[-1]

    def handle(self, event):
        if event in INTERRUPTS:                      # push: remember what we were doing
            self.stack.append(INTERRUPTS[event])
            return f"{event:<16} push {self.state:<6} stack={self.stack}"
        if event == "interrupt_over" and len(self.stack) > 1:
            done = self.stack.pop()                  # pop: resume the previous state
            return f"{event:<16} pop {done:<7} stack={self.stack}"
        nxt = TRANSITIONS.get((self.state, event))
        if nxt is None:
            return f"{event:<16} ignored in {self.state}"
        self.stack[-1] = nxt
        return f"{event:<16} now {self.state:<7} stack={self.stack}"


keeper = Shopkeeper()
for e in ["customer_arrives", "customer_asks", "thief_spotted", "hit",
          "interrupt_over", "interrupt_over", "deal_done", "deal_done"]:
    print(keeper.handle(e))
```

Output:

```text
customer_arrives now greet   stack=['greet']
customer_asks    now trade   stack=['trade']
thief_spotted    push shout  stack=['trade', 'shout']
hit              push flinch stack=['trade', 'shout', 'flinch']
interrupt_over   pop flinch  stack=['trade', 'shout']
interrupt_over   pop shout   stack=['trade']
deal_done        now idle    stack=['idle']
deal_done        ignored in idle
```

The stack also handles nested interruptions: the shopkeeper is hit while shouting, flinches, then returns to shouting, then to trading. Events that make no sense in the current state are ignored rather than causing errors, which is usually what you want with noisy game events.

### 5.5 Hierarchical state machines

As characters grow, state machines suffer from **transition explosion**. Suppose every combat state (chase, attack, reload, take cover) should switch to "flee" when health drops low, and to "dead" when health reaches zero. That is two extra arrows out of every combat state, and every new combat state needs them too. With a few such global conditions, the diagram becomes a web nobody can read.

A **hierarchical state machine** (HFSM), based on David Harel's statecharts (Harel 1987), groups states inside **superstates**. The guard might have two top-level states, "calm" and "combat", with patrol and investigate inside calm and chase, attack, reload and search inside combat. A transition from a superstate applies to all its children: one arrow "combat to flee when health is low" replaces four. When a superstate is entered, it starts in a default child state, or in the child it was in last time if it has a **history**.

HFSMs are straightforward to implement on top of the code above: a superstate is a state whose `update` first checks its own transitions and then runs an inner `StateMachine`. Many shipped games used HFSMs for their main characters through the 2000s, and they remain a good choice for characters with clear modes, such as vehicles, bosses with phases and animation controllers. Animation state machines in Unity and Unreal are hierarchical state machines for exactly this reason.

### 5.6 When state machines stop scaling

State machines have two weaknesses that grow with the size of the character.

1. **Transitions are where the complexity goes.** The number of possible arrows grows with the square of the number of states. Each state must know about every state it can lead to, so adding a state means editing others.
2. **Behaviour is not reusable.** A "take cover" state built for a soldier has transitions wired to the soldier's other states. Reusing it in a different character means rewiring it.

Both problems come from the same design: the decision of what to do next is spread across the states. The techniques in the next three chapters gather that decision in one place. Behavior trees (Chapter 6) arrange behaviours in a priority hierarchy, so a new behaviour is added in one place and reused freely. Utility systems (Chapter 7) score every option and pick the best, so there are no transitions at all. Planners (Chapter 8) work out the sequence of actions from goals.

None of that makes state machines obsolete. They remain the right tool when a character has a handful of clearly distinct modes, when the order of modes matters (a boss fight's phases, a door's open and close cycle), and for parts of a larger system, such as the actions at the leaves of a behavior tree, which often contain a small state machine each.

### 5.7 Common mistakes

- **Doing work in transitions.** Put setup in `enter` and cleanup in `exit`; transitions should only decide.
- **Forgetting exit.** A state that starts a looping sound or a timer must stop it on exit, or interruptions leave the sound playing forever.
- **Oscillation.** Two states whose conditions overlap flip back and forth each tick, such as chase and attack at exactly the attack range. Use different thresholds to enter and leave (hysteresis) or a minimum time in state.
- **Global transitions copied everywhere.** If many states need the same arrow, use a superstate.
- **No reasons in the log.** Without them, debugging "why did it do that?" means stepping through code.

### 5.8 Summary

A finite state machine keeps a character in one state at a time and changes state when a transition's condition holds. Implementing each state as an object with enter, update and exit hooks keeps states independent and makes setup and cleanup reliable. Transition tables suit simple event-driven characters, and a stack lets interruptions resume what they interrupted. Hierarchical state machines group states into superstates so that shared transitions are written once. State machines scale badly because transitions grow with the square of the states and states cannot be reused easily; behavior trees, utility systems and planners address that.

### 5.9 Exercises

1. Add a `Flee` state to the guard that is entered from chase, attack and reload when `health < 30`, and that returns to patrol after five seconds. Count how many places you had to edit.
2. Restructure the guard as a hierarchical machine with "calm" and "combat" superstates, so that the flee transition is written once. Write the superstate class.
3. The chase and attack states can oscillate if the player stands exactly 8 metres away. Add hysteresis: attack starts below 8 metres and stops above 10. Write a timeline that would oscillate without it and confirm it no longer does.
4. Extend the shopkeeper table so that "customer_leaves" during "shout" does nothing, and add a "closing" state reachable from idle at a "night" event, in which all customer events are ignored.
5. Write a function that takes a transition table and checks it for problems: states that cannot be reached from the initial state, and states with no way out.
## Chapter 6: Behavior trees

A behavior tree organises a character's behaviours into a hierarchy of priorities, and each tick it walks the tree from the top to find the most important thing the character can do right now. Behavior trees became the dominant decision-making structure in commercial games in the late 2000s, and every major engine ships an editor for them. This chapter explains how they work, builds a small library, runs a soldier with it, and covers the design questions that matter in practice.

### 6.1 Where behavior trees came from

Damian Isla's GDC 2005 talk on *Halo 2* described a "behavior DAG" in which behaviours were arranged by priority and each decided whether it was relevant (Isla 2005). Over the following years, developers including Alex Champandard turned the idea into the behavior tree as it is known today (Champandard and Dunstan 2013), and by the early 2010s it was standard. Robotics researchers later adopted behavior trees too, and Colledanchise and Ögren's book gives a formal treatment that is useful for game programmers as well (Colledanchise and Ögren 2018).

Behavior trees fix the two problems that sank large state machines. There are no transitions: priority comes from position in the tree, so adding a behaviour means inserting one subtree, without editing anything else. And subtrees are self-contained, so "take cover" can be reused in any character that needs it.

### 6.2 How a tree is ticked

A behavior tree is a tree of **nodes**. Each tick, the root is **ticked**, and it ticks its children according to its type. Every node returns one of three results:

- **Success**: the node did its job, or its condition is true.
- **Failure**: the node could not do its job, or its condition is false.
- **Running**: the node has started a job that takes more than one tick, such as walking somewhere, and needs to be ticked again.

The third result is what makes behavior trees work in games. An action such as "move to cover" returns Running for many ticks while the character walks, then Success when it arrives, or Failure if the path is blocked.

There are four kinds of node.

1. **Conditions** are leaves that test something and return Success or Failure: "can I see an enemy?", "is my health below 30?"
2. **Actions** are leaves that do something: "fire", "reload", "move to cover".
3. **Composites** have several children and decide which to tick. The two essential ones are the **selector** and the **sequence**.
4. **Decorators** have one child and modify its result or when it runs: invert it, repeat it, limit it with a cooldown or a timeout.

A **selector** (also called a fallback or priority node) ticks its children in order and stops at the first one that does not fail. It means "try these options in order of preference". A **sequence** ticks its children in order and stops at the first one that does not succeed. It means "do these steps in order, and give up if any step fails". A sequence that starts with conditions acts as a guarded behaviour: "if hurt, then run to safety".

Here is a library of these nodes. Its selector re-evaluates from the top every tick, so a higher-priority branch can interrupt a lower one that is running. When that happens, the interrupted node's `halt` method is called so it can clean up, for example stopping a reload animation. Its sequence remembers which child was running, so that a multi-step sequence does not restart from step one every tick, but it re-checks the conditions before that child, so a sequence whose guard stops being true is abandoned at once.

```python
# file: bt.py
"""A compact behavior tree library: composites, decorators and leaves."""
from enum import Enum


class Status(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    RUNNING = "running"


class Node:
    def __init__(self, name):
        self.name = name
    def tick(self, bb): raise NotImplementedError
    def halt(self, bb): pass            # called when a running node is abandoned


class Condition(Node):
    """Leaf that checks the blackboard. Never RUNNING."""
    def __init__(self, name, test):
        super().__init__(name)
        self.test = test
    def tick(self, bb):
        return Status.SUCCESS if self.test(bb) else Status.FAILURE


class Action(Node):
    """Leaf that does something. fn(bb) returns a Status."""
    def __init__(self, name, fn, on_halt=None):
        super().__init__(name)
        self.fn, self.on_halt = fn, on_halt
    def tick(self, bb):
        status = self.fn(bb)
        if status is Status.RUNNING:
            bb.setdefault("trace", []).append(self.name)
        return status
    def halt(self, bb):
        if self.on_halt:
            self.on_halt(bb)


class Composite(Node):
    def __init__(self, name, children):
        super().__init__(name)
        self.children = children
        self.running = None             # index of the child that returned RUNNING

    def _switch_running(self, bb, index, finished=None):
        """Record which child is running; halt the old one if it was abandoned
        (not if it is the child that has just finished by itself)."""
        if self.running is not None and self.running not in (index, finished):
            self.children[self.running].halt(bb)
        self.running = index

    def halt(self, bb):
        self._switch_running(bb, None)


class Selector(Composite):
    """Try children in priority order; succeed at the first that succeeds.
    Re-evaluated from the top every tick, so higher priorities can interrupt."""
    def tick(self, bb):
        for i, child in enumerate(self.children):
            status = child.tick(bb)
            if status is not Status.FAILURE:
                self._switch_running(bb, i if status is Status.RUNNING else None, finished=i)
                return status
        self._switch_running(bb, None)
        return Status.FAILURE


class Sequence(Composite):
    """Run children in order; fail at the first failure. Remembers which child
    was running, so earlier steps are not repeated (a 'sequence with memory')."""
    def __init__(self, name, children, reactive_conditions=True):
        super().__init__(name, children)
        self.reactive = reactive_conditions
        self.resume = 0

    def tick(self, bb):
        start = self.resume
        if self.reactive:               # re-check leading conditions every tick
            for child in self.children[:start]:
                if isinstance(child, Condition) and child.tick(bb) is Status.FAILURE:
                    self.halt(bb)
                    return Status.FAILURE
        for i in range(start, len(self.children)):
            status = self.children[i].tick(bb)
            if status is Status.RUNNING:
                self.resume = i
                self._switch_running(bb, i)
                return status
            if status is Status.FAILURE:
                self._switch_running(bb, None, finished=i)
                self.resume = 0
                return status
        self._switch_running(bb, None, finished=len(self.children) - 1)
        self.resume = 0
        return Status.SUCCESS

    def halt(self, bb):
        super().halt(bb)
        self.resume = 0


class Inverter(Node):
    def __init__(self, child):
        super().__init__("not " + child.name)
        self.child = child
    def tick(self, bb):
        s = self.child.tick(bb)
        return {Status.SUCCESS: Status.FAILURE, Status.FAILURE: Status.SUCCESS}.get(s, s)
    def halt(self, bb):
        self.child.halt(bb)


class Cooldown(Node):
    """Fails without ticking its child until `seconds` after the child last succeeded."""
    def __init__(self, child, seconds):
        super().__init__(f"cooldown({child.name})")
        self.child, self.seconds, self.ready_at = child, seconds, 0.0
    def tick(self, bb):
        if bb["time"] < self.ready_at:
            return Status.FAILURE
        s = self.child.tick(bb)
        if s is Status.SUCCESS:
            self.ready_at = bb["time"] + self.seconds
        return s
    def halt(self, bb):
        self.child.halt(bb)
```

### 6.3 Worked example: a soldier

The soldier's tree, written as an outline, has three priorities. The selector at the root tries them from top to bottom every tick.

```text
Selector root
├── Sequence "flee when hurt"
│   ├── Condition health < 30
│   └── Action run to safety            (takes 3 ticks)
├── Sequence "fight"
│   ├── Condition sees enemy
│   └── Selector "attack or reload"
│       ├── Sequence "shoot"
│       │   ├── Condition has ammo
│       │   └── Cooldown 2s → Action fire
│       ├── Sequence "reload when empty"
│       │   ├── Condition out of ammo
│       │   └── Action reload            (takes 2 ticks)
│       └── Action aim                   (while the gun cools down)
└── Action patrol leg                    (takes 4 ticks)
```

This listing builds that tree and ticks it once a second while a script changes the world: an enemy appears at t=2, and the soldier is badly hurt at t=9.

```python
# soldier_bt.py
from bt import Status, Selector, Sequence, Condition, Action, Cooldown

S, F, R = Status.SUCCESS, Status.FAILURE, Status.RUNNING

def timed(name, seconds, on_done=None):
    """An action that stays RUNNING for `seconds`, then succeeds."""
    key = name + "_left"
    def run(bb):
        bb[key] = bb.get(key, seconds) - 1
        if bb[key] <= 0:
            del bb[key]
            if on_done:
                on_done(bb)
            return S
        return R
    def stop(bb):
        bb.pop(key, None)
        bb["events"].append(f"{name} interrupted")
    return Action(name, run, on_halt=stop)

def shoot(bb):
    bb["ammo"] -= 1
    return S

tree = Selector("root", [
    Sequence("flee when hurt", [
        Condition("health < 30", lambda bb: bb["health"] < 30),
        timed("run to safety", 3),
    ]),
    Sequence("fight", [
        Condition("sees enemy", lambda bb: bb["sees_enemy"]),
        Selector("attack or reload", [
            Sequence("shoot", [
                Condition("has ammo", lambda bb: bb["ammo"] > 0),
                Cooldown(Action("fire", shoot), seconds=2),
            ]),
            Sequence("reload when empty", [
                Condition("out of ammo", lambda bb: bb["ammo"] == 0),
                timed("reload", 2, on_done=lambda bb: bb.update(ammo=2)),
            ]),
            Action("aim", lambda bb: R),      # gun on cooldown: keep aiming
        ]),
    ]),
    timed("patrol leg", 4),
])

bb = {"health": 100, "sees_enemy": False, "ammo": 2, "events": []}
script = {2: {"sees_enemy": True}, 9: {"health": 20}}
for t in range(13):
    bb["time"] = float(t)
    bb.update(script.get(t, {}))
    bb["trace"], bb["events"] = [], []
    status = tree.tick(bb)
    fired = " (fired)" if bb["ammo"] < bb.get("last_ammo", bb["ammo"]) else ""
    bb["last_ammo"] = bb["ammo"]
    note = "; ".join(bb["events"])
    running = ",".join(bb["trace"]) or "-"
    print(f"t={t:2}  {status.value:<8} running={running:<14} ammo={bb['ammo']}{fired} {note}")
```

Output:

```text
t= 0  running  running=patrol leg     ammo=2 
t= 1  running  running=patrol leg     ammo=2 
t= 2  success  running=-              ammo=1 (fired) patrol leg interrupted
t= 3  running  running=aim            ammo=1 
t= 4  success  running=-              ammo=0 (fired) 
t= 5  running  running=reload         ammo=0 
t= 6  success  running=-              ammo=2 
t= 7  success  running=-              ammo=1 (fired) 
t= 8  running  running=aim            ammo=1 
t= 9  running  running=run to safety  ammo=1 
t=10  running  running=run to safety  ammo=1 
t=11  success  running=-              ammo=1 
t=12  running  running=run to safety  ammo=1
```

Read the log against the tree. For the first two ticks nothing higher applies, so the soldier patrols. At t=2 the "fight" branch becomes possible; because the root re-evaluates from the top, fight takes over and the patrol is halted, which the log reports as interrupted. The soldier fires, aims while the cooldown runs, fires again, reloads when empty, and keeps fighting. At t=9 health drops below 30, the highest-priority branch wins, and the soldier abandons its aim to run for safety. Nothing in the fight subtree knows that fleeing exists; priority alone produced the interruption. That is the property that makes behavior trees scale.

### 6.4 The blackboard

Nodes need shared data: the current target, the chosen cover point, the time, the ammunition count. Passing it all through function arguments is clumsy, so behavior trees use a **blackboard**, a key-value store the whole tree can read and write. In the example the blackboard is a Python dictionary. One node writes "target" when it picks an enemy; later nodes read it.

Blackboards keep nodes decoupled, which is their purpose, but they also make data flow invisible. Two habits help. Name keys consistently and document which nodes write each one. And keep perception separate from decision: a sensing system writes facts such as "sees enemy" into the blackboard before the tick, and the tree only reads them. Unreal Engine's behavior trees formalise this with a typed blackboard asset that each tree declares, and with decorators that watch blackboard keys and abort branches when they change. Squads can also share a blackboard so that members coordinate; Chapter 10 uses one.

### 6.5 Reactivity and event-driven trees

There is a tension between reacting quickly and doing one thing at a time. A tree that re-evaluates everything every tick is maximally reactive but wastes time re-checking conditions that cannot have changed, and it can flip between branches when two conditions are close. A tree that resumes the running node and checks nothing else is cheap but blind to danger.

Three design patterns resolve this in practice.

1. **Guarded sequences** that re-check their own conditions each tick, as the library does, so a running branch stops when its reason disappears.
2. **Priority selectors** that re-check higher-priority branches each tick, as the root does, so important events interrupt.
3. **Event-driven trees**, used by Unreal Engine, which do not tick from the root every frame. They resume the running node, and only re-evaluate when an observed blackboard value changes, using decorators with abort rules ("abort lower priority" or "abort self"). This gives the reactivity of re-evaluation at a fraction of the cost.

### 6.6 Useful decorators and composites

A small vocabulary covers most needs.

- **Inverter**: swaps success and failure. "Not in cover."
- **Cooldown**: fails until a time has passed since the child last succeeded. Stops a grenade being thrown every second.
- **Timeout**: fails the child if it runs too long. A "move to" that has not arrived after ten seconds is probably stuck.
- **Repeat and retry**: run the child N times, or until it succeeds.
- **Random selector**: tries children in a random order, for variety in idle behaviour.
- **Parallel**: ticks all children every tick and succeeds or fails by a policy, such as "succeed when one succeeds". Useful for "move to cover while shooting", but use it sparingly; parallel branches that write the same blackboard keys or drive the same body cause conflicts.
- **Subtree reference**: a leaf that runs another tree asset. This is how large trees are kept manageable and how behaviours are reused across characters.

### 6.7 Designing good trees

Behavior trees make it easy to add behaviour, which also makes it easy to build an unmaintainable tree. A few guidelines from practice:

- **Order the root by urgency.** Survival first, then responses to threats, then goals, then idle behaviour at the bottom as the fallback that always succeeds or runs.
- **Keep leaves small and generic.** "Move to (blackboard key)" is better than "move to cover point near the left door".
- **Push decisions up, details down.** The upper levels decide what to do; the leaves know how. If a leaf contains a long chain of `if` statements, part of the tree is hiding inside it.
- **Do not make the tree do the work of a scorer.** Choosing which target or which cover point is best is a scoring problem; a utility consideration (Chapter 7) or a query system does it better than a tower of selectors. Many studios combine the two: the tree decides "take cover" and a scoring query picks the cover.
- **Make every branch visible at runtime.** A debugger that highlights the running path through the tree each frame is the single most useful tool for behavior tree work. Chapter 15 shows a text version.

### 6.8 Common mistakes

- **Forgetting Running.** Actions that take time but return Success immediately make characters start and abandon behaviour every tick.
- **Not cleaning up interrupted actions.** Without `halt`, an interrupted reload leaves a timer running or an animation playing.
- **No fallback at the bottom.** If every branch can fail, the tree returns Failure and the character freezes. End the root with an idle behaviour that cannot fail.
- **Flip-flopping between branches.** Two conditions near a threshold swap control every tick. Add hysteresis or a minimum commitment time.
- **Logic in the blackboard.** Writing computed decisions into the blackboard from many nodes recreates the hidden-transition problem of state machines.

### 6.9 Summary

A behavior tree arranges behaviours in a priority hierarchy. Every node returns success, failure or running. Selectors try children in priority order; sequences run children in order; decorators modify a single child; conditions and actions are the leaves. Re-evaluating higher-priority branches each tick lets urgent behaviour interrupt running behaviour, and halt hooks let interrupted actions clean up. A blackboard shares data between nodes. Behavior trees scale better than state machines because new behaviour is added in one place and subtrees can be reused, but they need discipline in structure and good runtime debugging.

### 6.10 Exercises

1. Add a "take cover when shot at" branch between "flee when hurt" and "fight", which runs a 2-tick action when `bb["under_fire"]` is true. Change the script so the soldier is shot at during t=5 to t=6 and predict the log before running it.
2. Implement a `Timeout(child, seconds)` decorator that halts its child and returns Failure if the child has been running longer than the limit.
3. Implement a `Parallel` composite with a policy of "succeed when all succeed, fail when one fails", and use it to run "aim" and "move to cover" together.
4. Write `print_tree(node)` that prints any tree from this library in the outline format used in Section 6.3.
5. The sequence in the library re-checks only its leading conditions. Construct a tree where a condition in the middle of a sequence becomes false while a later action is running, and show what happens. Is that the behaviour you want? Propose a fix.
6. Convert the guard state machine from Chapter 5 into a behavior tree. Which parts became simpler, and which became harder?
## Chapter 7: Utility AI

Utility AI scores every option a character has, using curves that turn facts about the world into numbers between zero and one, and picks the best. There are no transitions and no fixed priorities, so behaviour emerges from the balance of many small considerations. This chapter builds a utility reasoner, shows how response curves shape personality, and covers the practical problems of combining scores and keeping decisions stable.

### 7.1 Why score options?

State machines and behavior trees encode decisions as structure: this state leads to that one, this branch outranks that one. That works when priorities are clear. It works badly when the right choice depends on how much of several things are true at once. Should a wounded soldier with half a magazine, a medkit and an enemy at twenty metres heal, reload, shoot or take cover? A behavior tree must choose an order for those branches, and whichever order you pick is wrong in some situations.

**Utility theory**, borrowed from economics, says that a rational agent assigns each option a number expressing how desirable it is and chooses the highest. Applied to games, each action gets a score computed from the current situation, and the character does the highest-scoring action. Dave Mark's book *Behavioral Mathematics for Game AI* (Mark 2009) and the GDC talks by Kevin Dill and Dave Mark (Dill and Mark 2010) codified the approach. *The Sims* is the best-known commercial example of needs-driven, score-based choice, and Mark later generalised the method as the "Infinite Axis Utility System".

### 7.2 Considerations and response curves

An action's score is built from **considerations**. Each consideration reads one input, such as health, distance to the enemy or ammunition, normalises it to the range zero to one, and passes it through a **response curve** that expresses how much that input matters.

The curve is where design happens. Take health as the input for "heal":

- A **linear** inverse curve says that each lost point of health makes healing equally more urgent.
- A **power** curve with an exponent below one rises fast and then flattens: a little damage already makes healing attractive.
- A **logistic** (S-shaped) curve stays near zero, then rises steeply around a threshold, then flattens: "ignore scratches, but heal when below about a third".

Different curves on the same inputs produce characters with different personalities. A cautious medic uses a gentle curve that heals early; a berserker uses a steep curve that only heals when nearly dead. Designers can tune behaviour by adjusting curves in a graph editor, without changing code, which is the main reason studios like utility systems.

```python
# file: utility.py
"""Utility AI: response curves, considerations and action selection."""
import math
import random


def clamp01(x):
    return max(0.0, min(1.0, x))


# Response curves map a normalised input in [0, 1] to a score in [0, 1].
def linear(slope=1.0, shift=0.0):
    return lambda x: clamp01(slope * x + shift)

def power(exponent):
    return lambda x: clamp01(x) ** exponent

def logistic(midpoint=0.5, steepness=10.0):
    return lambda x: 1.0 / (1.0 + math.exp(-steepness * (x - midpoint)))

def inverse(curve):
    return lambda x: 1.0 - curve(x)


class Consideration:
    """One reason for or against an action: an input, normalised, through a curve."""
    def __init__(self, name, read, lo, hi, curve):
        self.name, self.read, self.lo, self.hi, self.curve = name, read, lo, hi, curve

    def score(self, ctx):
        x = (self.read(ctx) - self.lo) / (self.hi - self.lo)
        return clamp01(self.curve(clamp01(x)))


class UtilityAction:
    def __init__(self, name, considerations, weight=1.0):
        self.name, self.considerations, self.weight = name, considerations, weight

    def score(self, ctx):
        """Multiply consideration scores, with a correction so that actions with
        many considerations are not punished just for having more of them."""
        n = len(self.considerations)
        total = 1.0
        for c in self.considerations:
            s = c.score(ctx)
            if n > 1:                      # compensation (after Dave Mark's IAUS)
                s = s + (1.0 - s) * (1.0 - 1.0 / n) * s
            total *= s
            if total == 0.0:
                break                      # one veto is enough
        return total * self.weight


class Reasoner:
    def __init__(self, actions, inertia=0.0, seed=None):
        self.actions = actions
        self.inertia = inertia             # bonus for the action already running
        self.current = None
        self.rng = random.Random(seed)

    def scores(self, ctx):
        out = {}
        for a in self.actions:
            s = a.score(ctx)
            if a is self.current:
                s *= 1.0 + self.inertia
            out[a.name] = s
        return out

    def choose(self, ctx, top_band=None):
        """Pick the best action; with top_band, pick at random (weighted by score)
        among actions scoring within that fraction of the best."""
        scored = sorted(((a.score(ctx) * (1.0 + self.inertia if a is self.current else 1.0), a)
                         for a in self.actions), key=lambda p: -p[0])
        best = scored[0][0]
        if top_band is not None and best > 0:
            pool = [(s, a) for s, a in scored if s >= best * (1.0 - top_band)]
            pick = self.rng.uniform(0, sum(s for s, _ in pool))
            for s, a in pool:
                pick -= s
                if pick <= 0:
                    break
            self.current = a
        else:
            self.current = scored[0][1]
        return self.current
```

### 7.3 Combining considerations

An action with several considerations needs one score. There are three common ways to combine them.

1. **Multiplication**, used here, treats each consideration as a requirement: if any consideration scores zero, the action scores zero. A heal with no medkit is impossible, whatever the health. Multiplication makes vetoes natural.
2. **Weighted average** treats considerations as votes. Nothing vetoes, which makes impossible actions score above zero unless they are filtered out first.
3. **Minimum** scores an action by its worst consideration. Simple and vetoing, but it ignores everything except the bottleneck.

Multiplication has a side effect: every consideration below one lowers the product, so an action with five considerations tends to score lower than one with two, just because it has more factors. The `score` method applies the **compensation factor** Dave Mark describes for this: each consideration's score is raised toward one by an amount that grows with the number of considerations, so that adding a mildly relevant consideration does not sink the action. A per-action **weight** then expresses importance directly, such as making "take cover" 20 percent more valuable than its considerations alone suggest.

### 7.4 Worked example: a soldier's choices

This soldier has four actions, each with two or three considerations. The listing scores all four in four situations.

```python
# soldier_utility.py
from utility import (Consideration, UtilityAction, Reasoner,
                     linear, power, logistic, inverse)

health_low = Consideration("health is low", lambda c: c["health"], 0, 100, inverse(power(0.5)))
health_ok = Consideration("health is fine", lambda c: c["health"], 0, 100, logistic(0.3, 12))
has_medkit = Consideration("has medkit", lambda c: c["medkits"], 0, 1, linear())
ammo_low = Consideration("ammo is low", lambda c: c["ammo"], 0, 30, inverse(linear()))
has_ammo = Consideration("has ammo", lambda c: c["ammo"], 0, 5, linear())
enemy_close = Consideration("enemy is close", lambda c: c["enemy_dist"], 0, 40, inverse(power(2)))
enemy_far = Consideration("enemy is far", lambda c: c["enemy_dist"], 0, 40, linear())
exposed = Consideration("exposed", lambda c: c["cover"], 0, 1, inverse(linear()))

actions = [
    UtilityAction("heal", [health_low, has_medkit]),
    UtilityAction("reload", [ammo_low, enemy_far]),
    UtilityAction("attack", [has_ammo, health_ok, enemy_close]),
    UtilityAction("take cover", [exposed, enemy_close, health_low], weight=1.2),
]
brain = Reasoner(actions)

situations = {
    "fresh, enemy near, in the open": dict(health=100, medkits=1, ammo=30, enemy_dist=8, cover=0),
    "hurt, enemy far, in cover":      dict(health=25, medkits=1, ammo=20, enemy_dist=35, cover=1),
    "hurt, no medkit, enemy near":    dict(health=25, medkits=0, ammo=20, enemy_dist=6, cover=0),
    "low ammo, enemy far":            dict(health=90, medkits=0, ammo=3, enemy_dist=30, cover=1),
}
names = [a.name for a in actions]
print(f"{'situation':<31}" + "".join(f"{n:>11}" for n in names) + "   choice")
for label, ctx in situations.items():
    s = brain.scores(ctx)
    print(f"{label:<31}" + "".join(f"{s[n]:>11.2f}" for n in names) + f"   {brain.choose(ctx).name}")
```

Output:

```text
situation                             heal     reload     attack take cover   choice
fresh, enemy near, in the open        0.00       0.00       0.99       0.00   attack
hurt, enemy far, in cover             0.62       0.41       0.18       0.00   heal
hurt, no medkit, enemy near           0.00       0.10       0.50       0.79   take cover
low ammo, enemy far                   0.00       0.80       0.46       0.00   reload
```

Each row is a different decision, and none of it was written as a rule. A healthy soldier near an enemy in the open attacks. A hurt soldier in cover with the enemy far away heals, and reload comes second. A hurt soldier with no medkit near an enemy takes cover; attacking is still possible but scores lower. A healthy soldier with three rounds and a distant enemy reloads.

The first row shows a property of multiplication worth noticing: "take cover" scores zero for a soldier at full health, because its "health is low" consideration is zero and vetoes it. Whether that is right is a design question. If healthy soldiers should also seek cover when exposed, change the curve so that full health scores a little above zero, or move health out of that action. The scores make the question visible, which is half the value of the method.

### 7.5 Choosing among scores

Always picking the highest score gives consistent, predictable behaviour, which is good for readability and testing. It also makes characters identical: ten soldiers in the same situation do exactly the same thing. Two refinements are common.

- **Weighted random from the top band.** Take every action scoring within, say, 10 percent of the best, and choose among them at random in proportion to score. Characters vary but never do anything clearly worse than the best. `Reasoner.choose(ctx, top_band=0.1)` does this.
- **Buckets or tiers.** Group actions into priority buckets, such as emergency, combat and idle, and only score the highest bucket that has any valid action. This restores hard priorities where they are needed, such as never ignoring a grenade at your feet, without giving up scoring within a bucket.

### 7.6 Stability: inertia and commitment

Utility systems re-score every option on every decision tick. When two actions have similar scores, small changes in the inputs can flip the choice back and forth, and the character twitches between behaviours. The fix is **inertia**: give the action already running a bonus, so that a new action must be clearly better to take over. This listing shows two actions whose scores cross repeatedly as an enemy's distance wanders around the crossover point, with and without a 25 percent bonus.

```python
# inertia_demo.py
import math, random
from utility import Consideration, UtilityAction, Reasoner, linear, inverse

# Two options whose scores cross back and forth as the enemy drifts around 20 m.
close = Consideration("enemy close", lambda c: c["dist"], 0, 40, inverse(linear()))
far = Consideration("enemy far", lambda c: c["dist"], 0, 40, linear())
actions = [UtilityAction("melee", [close]), UtilityAction("shoot", [far])]

rng = random.Random(4)
distances = [20 + 3 * math.sin(t / 6) + rng.uniform(-1.5, 1.5) for t in range(60)]

for inertia in (0.0, 0.25):
    brain = Reasoner(actions, inertia=inertia)
    picks = [brain.choose({"dist": d}).name for d in distances]
    switches = sum(a != b for a, b in zip(picks, picks[1:]))
    line = "".join("M" if p == "melee" else "s" for p in picks)
    print(f"inertia {inertia:.2f}: {switches:2} switches  {line}")
```

Output:

```text
inertia 0.00:  8 switches  MMsssssssssssssssssMMMMMMMMMMMMMMMMMsMsssssssssssssssssMsMMM
inertia 0.25:  3 switches  MMMMMMsssssssssssssssssssMMMMMMMMMMMMMMMMMssssssssssssssssss
```

Without inertia the character switches eight times in sixty ticks, often for a single tick; with it, three switches, each a real change of situation. Other stability techniques include a minimum time before an action can be replaced, and letting actions declare themselves uninterruptible during critical moments, such as the middle of a melee swing.

### 7.7 Targets and positions: scoring more than actions

Utility thinking is most valuable for questions with many candidates. Which enemy to shoot? Score each target by distance, threat, health and line of sight. Which cover point to use? Score each candidate by protection from known enemies, distance from the character, distance from allies and whether it flanks the enemy. The structure is the same: considerations per candidate, a combined score, the best one wins.

Engines provide tools built on this idea. Unreal Engine's Environment Query System generates candidate points around a character, filters them by tests such as visibility and path length, scores the rest, and returns the best, so that a behavior tree action can ask "find me cover" and receive a point. Mixing structures in this way, a behavior tree for "what kind of thing to do" and utility scoring for "which one exactly", is one of the most common designs in modern games.

### 7.8 Strengths and weaknesses

Utility AI is good at:

- weighing many factors at once, producing nuanced, situation-appropriate choices;
- adding new actions without rewiring anything: each action is self-contained;
- expressing personality through curves and weights that designers can tune.

It is weaker at:

- **sequences**: scoring picks one action at a time; multi-step plans need a planner or a sequence inside the action;
- **predictability for designers**: "why did it heal instead of shoot?" needs tools that show every score, or tuning becomes guesswork;
- **tuning effort**: many curves interact, and a change to one can alter decisions far away. Scenario tests such as the table above are essential.

### 7.9 Common mistakes

- **Unnormalised inputs.** Feeding raw distances or health values into curves without mapping them to zero to one makes curves meaningless.
- **Forgetting vetoes with averages.** Averaged scores let impossible actions win.
- **No inertia.** Characters twitch between two similar options.
- **Tuning without a scenario table.** Write the situations down and check the choices after every change.
- **Scoring sequences.** If the right answer is "reload, then advance, then throw a grenade", that is a plan, not a score.

### 7.10 Summary

Utility AI gives each option a score built from considerations, each mapping one normalised input through a response curve, and chooses the best option. Curves express how much each factor matters and give characters personality. Multiplying considerations makes vetoes natural; a compensation factor stops actions with many considerations being penalised for it. Weighted random choice among the top scores adds variety, buckets restore hard priorities, and inertia keeps choices stable. Utility scoring is especially effective for choosing targets and positions, often inside a behavior tree.

### 7.11 Exercises

1. Make "take cover" possible at full health by changing its health consideration so that full health scores 0.3 instead of zero. Which rows of the table change?
2. Add an action "throw grenade" with considerations for grenade count, enemies clustered (an input from 0 to 5) and distance between 10 and 30 metres. Add a situation where it should win and confirm that it does.
3. Create two personalities, "cautious" and "reckless", by changing only curves and weights, and print the table for both.
4. Use `choose(ctx, top_band=0.15)` with a fixed seed to pick an action for ten identical soldiers in the "hurt, enemy far, in cover" situation. How many choose each action?
5. Write a cover-point scorer: given a soldier position, an enemy position and a list of candidate points each with a flag for whether it blocks the enemy's line of sight, score each by protection, distance from the soldier (closer is better, up to 15 metres) and distance from the enemy (not closer than 5 metres). Return the best.
6. Implement buckets: give each action a bucket number and change `Reasoner.choose` so that it only considers the highest bucket containing an action with a score above 0.05.
## Chapter 8: Goal-oriented action planning and HTN planners

A planner works out a sequence of actions that reaches a goal, instead of following behaviour that a designer wired up in advance. Give a soldier the goal "the target is dead" and a set of actions with preconditions and effects, and the planner discovers that it should draw its gun, pick up ammunition, reload, move to a sight line and shoot, or pick up a knife and charge if there is no ammunition anywhere. This chapter builds goal-oriented action planning (GOAP), the forward planner made famous by *F.E.A.R.*, and a hierarchical task network (HTN) planner, the approach many later games preferred.

### 8.1 From choosing actions to planning sequences

The decision techniques so far choose one behaviour at a time. A behavior tree can encode a fixed sequence, but every sequence must be written by hand, and when the world changes, the designer must have anticipated it. Planning flips the responsibility. Designers describe **what each action needs and what it does**; the planner searches for a sequence that turns the current world into one where the goal is true.

The idea is old. STRIPS, the planner built for the Shakey robot at Stanford Research Institute (Fikes and Nilsson 1971), described actions with preconditions and effects in exactly this way. Jeff Orkin adapted it for games as goal-oriented action planning (Orkin 2003) and used it for the soldiers in Monolith's *F.E.A.R.* (2005). His GDC 2006 talk, "Three States and a Plan", explained that the game's soldiers ran a state machine with only three states (go to, animate and use smart object) and that all the tactical variety, flanking, taking cover, suppressing fire, came from the planner choosing which actions to string together (Orkin 2006).

### 8.2 States, actions and search

GOAP needs three things.

1. A **world state**: a set of facts, each with a value, such as `has_gun: True`, `gun_loaded: False`, `target_visible: True`. It describes the world as the agent believes it to be, not the whole game.
2. **Actions**, each with **preconditions** (facts that must hold before it can run), **effects** (facts it changes) and a **cost**.
3. A **goal**: a set of facts that should be true, such as `target_dead: True`.

Planning is then a search problem: the nodes are world states, the edges are actions whose preconditions hold, edge costs are action costs, and the target is any state that satisfies the goal. That is exactly what A\* from Chapter 3 solves. The planner below reuses the `astar` function unchanged, with a virtual goal node that every satisfying state links to at zero cost. The heuristic counts the goal facts not yet true, which never overestimates when every action costs at least one and fixes at most one goal fact.

```python
# file: goap.py
"""Goal-oriented action planning: A* search through world states.
A world state is a frozenset of (fact, value) pairs."""
from astar import astar


class GoapAction:
    def __init__(self, name, pre, post, cost=1.0):
        self.name, self.pre, self.post, self.cost = name, pre, post, cost

    def applicable(self, state):
        facts = dict(state)
        return all(facts.get(k, False) == v for k, v in self.pre.items())

    def apply(self, state):
        facts = dict(state)
        facts.update(self.post)
        return frozenset(facts.items())


def satisfies(state, goal):
    facts = dict(state)
    return all(facts.get(k, False) == v for k, v in goal.items())


def plan(start_facts, goal, actions):
    """Return (list of action names, total cost), or (None, inf) if impossible."""
    start = frozenset(start_facts.items())
    GOAL = "goal"                                   # a virtual node for "goal reached"
    by_edge = {}

    def neighbours(state):
        if state == GOAL:
            return
        if satisfies(state, goal):
            yield GOAL
        for a in actions:
            if a.applicable(state):
                nxt = a.apply(state)
                old = by_edge.get((state, nxt))
                if old is None or a.cost < old.cost:    # keep the cheapest action
                    by_edge[(state, nxt)] = a
                yield nxt

    def cost(s, t):
        return 0.0 if t == GOAL else by_edge[(s, t)].cost

    def unmet(s, _):                                # admissible if every action costs >= 1
        if s == GOAL:                               # and fixes at most one goal fact
            return 0
        facts = dict(s)
        return sum(1 for k, v in goal.items() if facts.get(k, False) != v)

    path, total, _ = astar(start, GOAL, neighbours, cost, unmet)
    if not path:
        return None, float("inf")
    states = path[:-1]                              # drop the virtual goal node
    steps = [by_edge[(a, b)].name for a, b in zip(states, states[1:])]
    return steps, total
```

### 8.3 Worked example: a soldier that plans

This soldier knows eight actions. Two routes reach the goal: shooting, which needs a drawn and loaded gun and a visible target, and stabbing, which needs a knife and melee range. Charging into melee is expensive, so the planner prefers the gun when it can use one.

```python
# goap_soldier.py
from goap import GoapAction, plan

actions = [
    GoapAction("draw gun", {"has_gun": True}, {"gun_drawn": True}),
    GoapAction("reload", {"has_gun": True, "has_ammo": True}, {"gun_loaded": True}),
    GoapAction("pick up ammo", {"ammo_nearby": True}, {"has_ammo": True}, cost=2),
    GoapAction("shoot", {"gun_drawn": True, "gun_loaded": True, "target_visible": True},
               {"target_dead": True}),
    GoapAction("move to sight line", {}, {"target_visible": True}, cost=2),
    GoapAction("pick up knife", {"knife_nearby": True}, {"has_knife": True}),
    GoapAction("charge", {}, {"in_melee_range": True}, cost=4),
    GoapAction("stab", {"has_knife": True, "in_melee_range": True}, {"target_dead": True}),
]
goal = {"target_dead": True}
worlds = {
    "armed, ammo in pocket, target visible":
        dict(has_gun=True, has_ammo=True, target_visible=True),
    "armed, empty, ammo on the floor":
        dict(has_gun=True, ammo_nearby=True),
    "unarmed, knife nearby":
        dict(knife_nearby=True),
    "armed, no ammo anywhere, knife nearby":
        dict(has_gun=True, knife_nearby=True, target_visible=True),
    "nothing to fight with":
        dict(),
}
for label, facts in worlds.items():
    steps, cost = plan(facts, goal, actions)
    result = " -> ".join(steps) if steps else "no plan"
    print(f"{label}:\n    {result}   (cost {cost:g})")
```

Output:

```text
armed, ammo in pocket, target visible:
    draw gun -> reload -> shoot   (cost 3)
armed, empty, ammo on the floor:
    draw gun -> pick up ammo -> reload -> move to sight line -> shoot   (cost 7)
unarmed, knife nearby:
    pick up knife -> charge -> stab   (cost 6)
armed, no ammo anywhere, knife nearby:
    pick up knife -> charge -> stab   (cost 6)
nothing to fight with:
    no plan   (cost inf)
```

The same eight actions produce five different behaviours. With everything to hand, the soldier draws, reloads and shoots. With no ammunition in its pocket, it picks some up and moves to a sight line first. With no gun, or a gun and no ammunition anywhere, it fetches a knife and charges. With nothing at all, it reports that no plan exists, and a higher layer can pick a different goal, such as fleeing. No designer wrote any of those sequences.

This is the main attraction of planning. Adding a new action, say "pick up a dropped rifle", automatically extends every plan that could use it. In a behavior tree, someone would have to find and edit every branch where it might apply.

### 8.4 Making GOAP work in a real game

Orkin's papers and later practice add several details that the small planner leaves out.

- **Goals are chosen, then planned for.** A character has several goals, such as kill enemy, take cover, investigate a disturbance and patrol, each with a relevance score that depends on the situation. A utility scorer (Chapter 7) or a simple priority picks the most relevant goal, and the planner plans for it. If no plan exists, the next goal is tried.
- **Procedural preconditions.** Some preconditions are not facts but checks against the world: is there a path to the cover point? Is the target in range? These are evaluated by code during search. They are often expensive, so planners cache them or check them only for the actions near the front of the plan.
- **Context effects.** Some effects can only be known at run time, such as where exactly the agent will end up. Planners model these approximately.
- **Re-planning.** A plan is a guess about the future, and the world changes. The agent executes the first action, monitors whether the plan is still valid, and re-plans when a precondition breaks or a more relevant goal appears. *F.E.A.R.* soldiers re-planned constantly, which is part of why they seemed to react intelligently.
- **Keeping the search small.** The number of possible world states grows exponentially with the number of facts. Practical GOAP systems keep the fact set small, usually a few dozen symbols per agent, and keep plans short. Searching backward from the goal, as Orkin's planner did, also helps, because only actions that achieve some needed fact are considered.

### 8.5 Hierarchical task networks

GOAP gives designers little control over *how* a goal is reached. The planner may find valid but odd plans, such as reloading at a strange moment, and designers can only influence it indirectly by adjusting costs. Hierarchical task network planning takes a different approach that many studios found easier to control.

An **HTN** planner starts with a task to accomplish, not a goal state. Tasks are either **primitive**, actions the agent can perform directly with preconditions and effects, or **compound**, higher-level tasks that can be accomplished in one of several ways called **methods**. Each method has a condition and a list of subtasks. The planner **decomposes** the top task by trying its methods in order, recursively decomposing their subtasks, until only primitive tasks remain. If a method's subtasks cannot be completed, it **backtracks** and tries the next method.

The domain encodes expert knowledge about how things should be done, in the order designers prefer, while the planner still handles the combinatorics of checking which options work in the current state. The formal foundations go back to Erol, Hendler and Nau (1994) and the SHOP planner (Nau et al. 1999). Guerrilla Games used an HTN planner for the multiplayer bots of *Killzone 2* (Champandard, Verweij and Straatman 2009), and Troy Humphreys' Game AI Pro chapter walks through an HTN planner for an action game step by step (Humphreys 2013).

```python
# file: htn.py
"""A minimal total-order HTN planner. Primitive tasks change the state;
compound tasks have methods, tried in order, each with a condition and subtasks."""


class Primitive:
    def __init__(self, name, pre, effect):
        self.name, self.pre, self.effect = name, pre, effect


class Compound:
    def __init__(self, name, methods):
        self.name, self.methods = name, methods     # [(label, condition, [tasks])]


def decompose(tasks, state, depth=0, trace=None):
    """Return a list of primitive task names, or None if no decomposition works."""
    if not tasks:
        return []
    first, rest = tasks[0], tasks[1:]
    if isinstance(first, Primitive):
        if not first.pre(state):
            return None
        new_state = dict(state)
        first.effect(new_state)
        tail = decompose(rest, new_state, depth, trace)
        return None if tail is None else [first.name] + tail
    for label, condition, subtasks in first.methods:
        if condition(state):
            if trace is not None:
                trace.append("  " * depth + f"{first.name}: trying '{label}'")
            result = decompose(subtasks + rest, state, depth + 1, trace)
            if result is not None:
                return result
    return None
```

### 8.6 Worked example: an HTN for attacking

The domain below has one top-level compound task, "attack enemy", with four methods in order of preference: grenade a group, shoot from cover, shoot directly and fall back. "Ready weapon" is a compound task used inside two of them. The listing prints each plan and the trace of methods the planner tried.

```python
# htn_attack.py
from htn import Primitive, Compound, decompose

def set_(**kw):
    return lambda s: s.update(kw)

always = lambda s: True
draw = Primitive("draw gun", always, set_(drawn=True))
reload = Primitive("reload", lambda s: s["spare_mags"] > 0,
                   lambda s: s.update(loaded=True, spare_mags=s["spare_mags"] - 1))
shoot = Primitive("shoot", lambda s: s["drawn"] and s["loaded"], set_(target_down=True))
goto_cover = Primitive("move to cover", always, set_(in_cover=True))
throw = Primitive("throw grenade", lambda s: s["grenades"] > 0, set_(target_down=True))
call_help = Primitive("radio for help", always, set_(help_coming=True))
retreat = Primitive("retreat", always, set_(retreated=True))

ready_weapon = Compound("ready weapon", [
    ("already ready", lambda s: s["drawn"] and s["loaded"], []),
    ("draw and reload", always, [draw, reload]),
])
attack = Compound("attack enemy", [
    ("grenade a group", lambda s: s["enemies"] >= 3 and s["grenades"] > 0, [goto_cover, throw]),
    ("shoot from cover", lambda s: s["enemies"] >= 2, [goto_cover, ready_weapon, shoot]),
    ("shoot directly", always, [ready_weapon, shoot]),
    ("fall back", always, [call_help, retreat]),
])

for label, state in {
    "lone enemy, gun holstered":  dict(enemies=1, grenades=1, spare_mags=2, drawn=False, loaded=False),
    "three enemies, has grenade": dict(enemies=3, grenades=1, spare_mags=2, drawn=True, loaded=True),
    "two enemies, out of mags":   dict(enemies=2, grenades=0, spare_mags=0, drawn=True, loaded=False),
}.items():
    trace = []
    plan = decompose([attack], state, trace=trace)
    print(f"{label}: {' -> '.join(plan)}")
    print("\n".join(trace))
```

Output:

```text
lone enemy, gun holstered: draw gun -> reload -> shoot
attack enemy: trying 'shoot directly'
  ready weapon: trying 'draw and reload'
three enemies, has grenade: move to cover -> throw grenade
attack enemy: trying 'grenade a group'
two enemies, out of mags: radio for help -> retreat
attack enemy: trying 'shoot from cover'
  ready weapon: trying 'draw and reload'
attack enemy: trying 'shoot directly'
  ready weapon: trying 'draw and reload'
attack enemy: trying 'fall back'
```

The third case shows backtracking at work. With two enemies the planner first tries "shoot from cover", which needs the weapon readied. Readying needs a reload, which needs a spare magazine, and there is none. That method fails, so it tries "shoot directly", which fails for the same reason, and settles on "fall back": radio for help and retreat. The designer controls the order of preference completely; the planner only checks what is possible.

Compare this with GOAP. In GOAP, preference comes from costs, and the designer cannot easily say "always try a grenade first against groups". In HTN, the method order says it directly. The price is that HTN can only find plans the domain describes; it will never invent a novel combination the designer did not anticipate. For game characters, that is usually a feature.

### 8.7 Choosing between the decision techniques

With state machines, behavior trees, utility systems and planners all covered, a short comparison helps.

| Technique | Strength | Weakness | Good fit |
| --- | --- | --- | --- |
| Finite state machine | Simple, explicit, cheap | Transitions explode with size | Characters with few clear modes, bosses with phases |
| Behavior tree | Scalable priorities, reusable subtrees, good tools | Poor at weighing many factors | General-purpose character logic |
| Utility AI | Nuanced choices from many factors, personality via curves | Harder to predict, no sequences | Target and position choice, needs-driven characters |
| GOAP | Discovers sequences, easy to extend with new actions | Hard to control, search cost | Tactical characters with many interchangeable actions |
| HTN | Plans with designer-controlled structure | Only finds anticipated plans | Squads and characters with clear doctrine |

Most shipped games combine several of these, as Chapter 1 noted. A common pattern is utility scoring to choose a goal, a planner or behavior tree to pursue it, and small state machines inside the actions.

### 8.8 Common mistakes

- **Too many facts.** Every boolean added can double the state space. Keep the planning model abstract.
- **Planning every frame.** Plan when a goal changes or a plan breaks, not continuously.
- **No plan validation.** Executing a stale plan makes characters do absurd things, such as reloading next to a grenade.
- **Expecting the planner to be fun.** An optimal plan is not necessarily an entertaining one. Costs and methods are design tools; tune them for the experience.
- **Hiding plans.** Players only appreciate planning when they can see it. *F.E.A.R.*'s soldiers called out their intentions to each other, which made their plans visible.

### 8.9 Summary

Planners find sequences of actions that achieve goals, from action descriptions with preconditions, effects and costs. GOAP searches through world states with A\*, choosing the cheapest plan, so new actions automatically enter any plan that can use them; *F.E.A.R.* popularised it. HTN planners decompose tasks into subtasks using methods tried in a designer-specified order, with backtracking, which gives designers more control at the cost of only finding plans the domain anticipates. Both need a goal-selection layer above them, small state models, and plan monitoring with re-planning.

### 8.10 Exercises

1. Add a "pick up rifle" action to the GOAP soldier that requires `rifle_nearby` and gives `has_gun` and `has_ammo`. Construct a world where the planner uses it.
2. Add `knife_nearby=True` to the second world. Which plan does the soldier choose now, and why? What cost for "charge" would make it fetch the ammunition instead? What does this say about tuning GOAP with costs?
3. Write a backward-search GOAP planner: start from the goal facts and repeatedly choose an action whose effects satisfy an unmet fact, adding its preconditions as new needs. Compare the number of states explored with the forward planner on the second world.
4. Add a "suppress" method to the HTN domain, used when `allies_flanking` is true, consisting of "move to cover" and three "shoot" tasks. Where in the method order should it go?
5. Extend `decompose` to stop after examining 50 nodes and return the best partial plan found so far. Why might a game want this?
6. Write a goal selector for the GOAP soldier with three goals (kill target, take cover, heal) scored by utility considerations, and print which goal and plan it chooses in three situations.
## Chapter 9: Perception, sensing and memory

Perception decides what each character knows. A guard should react to what it could plausibly see and hear, not to the player's true position in the game's memory, and it should remember what it perceived after the player slips out of view. This chapter builds sight with a view cone and line of sight, hearing that travels around walls, and an awareness model with a suspicion meter and a last known position. These are the systems stealth games are built on, and every combat game needs a version of them.

### 9.1 Why characters should not read the truth

Chapter 1 introduced the difference between the game's state and an agent's knowledge. It matters most in perception. A character that reacts to the player's true position, even through walls, makes the game feel unfair, and the player cannot use the systems that make games interesting: hiding, distracting, flanking, ambushing. A character that reacts only to what it perceives, and remembers it imperfectly, gives the player something to play against.

There is also a performance reason. Perception is where a character's view of the world is filtered down to a few facts: "I can see an enemy at this position", "I heard a gunshot over there". The decision layer then works with those facts instead of querying the world freely, which keeps it simpler and cheaper.

### 9.2 Sight: cones, range and line of sight

Most games model sight with three tests, cheapest first so that most candidates are rejected early.

1. **Range**: is the target within the view distance?
2. **Cone**: is the angle between the character's facing and the direction to the target within half the field of view?
3. **Line of sight**: does a ray from the eyes to the target hit nothing that blocks vision?

The first two are a few multiplications. The third is a raycast against level geometry, which is expensive, so it comes last, and games often cast to two or three points on the target (head, chest, feet) to handle partial cover.

Real vision is not all-or-nothing, and good stealth games do not treat it that way. The function below returns a **visibility strength** between zero and one instead of a yes or no: strongest close up and in the centre of the cone, weaker at long range and in peripheral vision. Lighting, the target's posture (crouching, prone) and movement speed are common further factors; a crouching player in shadow at the edge of the cone may take many seconds to notice.

```python
# file: senses.py
"""Sight, hearing and memory for grid-based agents."""
import math
from collections import deque


def clear_line(grid, a, b):
    """True if no wall cell lies on the straight line between cell centres."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0)) * 3
    for i in range(1, n):
        t = i / n
        cell = (round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t))
        if not grid.passable(cell):
            return False
    return True


def can_see(grid, eye, facing, target, fov_degrees=90, view_range=10):
    """Return a visibility strength in [0, 1]: 0 if outside the cone, out of
    range or blocked; otherwise stronger when closer and nearer the centre."""
    dx, dy = target[0] - eye[0], target[1] - eye[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return 1.0
    if dist > view_range:
        return 0.0
    cos_angle = (dx * facing[0] + dy * facing[1]) / (dist * math.hypot(*facing))
    angle = math.degrees(math.acos(max(-1.0, min(1.0, cos_angle))))
    if angle > fov_degrees / 2 or not clear_line(grid, eye, target):
        return 0.0
    distance_factor = 1.0 - dist / view_range
    centre_factor = 1.0 - 0.5 * angle / (fov_degrees / 2)   # peripheral vision is weaker
    return distance_factor * centre_factor


def sound_reach(grid, source, loudness):
    """Spread a sound through open cells: each step along a path costs 1 of
    loudness. Returns {cell: remaining loudness}. Walls block; sound goes round."""
    reach = {source: float(loudness)}
    queue = deque([source])
    while queue:
        cell = queue.popleft()
        for nxt in grid.neighbours(cell):
            level = reach[cell] - grid.cost(cell, nxt)
            if level > 0 and level > reach.get(nxt, 0.0):
                reach[nxt] = level
                queue.append(nxt)
    return reach


class Awareness:
    """A suspicion meter plus memory of where the target was last perceived."""
    UNAWARE, SUSPICIOUS, ALERTED = "unaware", "suspicious", "alerted"

    def __init__(self, fill_rate=1.2, drain_rate=0.15):
        self.suspicion = 0.0                 # 0..1
        self.fill_rate, self.drain_rate = fill_rate, drain_rate
        self.last_known = None
        self.last_seen_time = None

    @property
    def level(self):
        if self.suspicion >= 1.0:
            return self.ALERTED
        return self.SUSPICIOUS if self.suspicion >= 0.3 else self.UNAWARE

    def update(self, strength, target_pos, now, dt):
        if strength > 0:
            self.suspicion = min(1.0, self.suspicion + self.fill_rate * strength * dt)
            self.last_known, self.last_seen_time = target_pos, now
        elif self.level != self.ALERTED or now - self.last_seen_time > 4.0:
            self.suspicion = max(0.0, self.suspicion - self.drain_rate * dt)

    def hear(self, loudness_heard, source, now):
        if loudness_heard > 0:
            self.suspicion = min(1.0, self.suspicion + 0.08 * loudness_heard)
            if self.last_known is None or self.level != self.ALERTED:
                self.last_known, self.last_seen_time = source, now
```

### 9.3 Awareness: suspicion, not a switch

If a guard sees the player for a single frame at the edge of its vision and instantly attacks, the player feels cheated. Stealth games therefore use an **awareness meter**, often shown to the player as a filling icon above the guard's head. Visibility fills the meter at a rate proportional to its strength; not seeing the player drains it slowly. Thresholds turn the number into states: unaware, suspicious (the guard looks around, says "Who's there?", maybe walks over), and alerted (full combat). This gives the player a window to react, which is what makes being spotted exciting rather than frustrating.

The `Awareness` class also keeps **memory**: the position where the target was last perceived and when. When the player breaks line of sight, an alerted guard does not lose track instantly; it keeps the **last known position** and searches there. Only after several seconds without new information does suspicion begin to drain.

In this scene, a guard stands in the left part of a room facing east. The player creeps along the bottom wall behind a block, steps into view, runs east and hides behind a pillar on the right.

```python
# stealth_scene.py
from grid import Grid
from senses import can_see, Awareness

LEVEL = """
####################
#..................#
#..G...........#...#
#..............#...#
#.......####...#...#
#..................#
####################
"""
grid = Grid(LEVEL)
guard_pos, facing = grid.find("G"), (1, 0)        # looking east
# The player sneaks along the bottom wall, steps into view, runs east and
# hides behind the pillar on the right, then waits there.
route = ([(x, 5) for x in range(12, 6, -1)] + [(7, 4), (7, 3)] +
         [(x, 3) for x in range(8, 17, 2)] + [(17, 3)] * 8)
awareness = Awareness()
for t, pos in enumerate(route):
    strength = can_see(grid, guard_pos, facing, pos)
    awareness.update(strength, pos, now=float(t), dt=1.0)
    print(f"t={t:2} player at {pos}  seen={strength:.2f}  "
          f"suspicion={awareness.suspicion:.2f}  {awareness.level:<10} last known {awareness.last_known}")
```

Output:

```text
t= 0 player at (12, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 1 player at (11, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 2 player at (10, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 3 player at (9, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 4 player at (8, 5)  seen=0.27  suspicion=0.33  suspicious last known (8, 5)
t= 5 player at (7, 5)  seen=0.30  suspicion=0.68  suspicious last known (7, 5)
t= 6 player at (7, 4)  seen=0.39  suspicion=1.00  alerted    last known (7, 4)
t= 7 player at (7, 3)  seen=0.50  suspicion=1.00  alerted    last known (7, 3)
t= 8 player at (8, 3)  seen=0.43  suspicion=1.00  alerted    last known (8, 3)
t= 9 player at (10, 3)  seen=0.27  suspicion=1.00  alerted    last known (10, 3)
t=10 player at (12, 3)  seen=0.09  suspicion=1.00  alerted    last known (12, 3)
t=11 player at (14, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=12 player at (16, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=13 player at (17, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=14 player at (17, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=15 player at (17, 3)  seen=0.00  suspicion=0.85  suspicious last known (12, 3)
t=16 player at (17, 3)  seen=0.00  suspicion=0.70  suspicious last known (12, 3)
t=17 player at (17, 3)  seen=0.00  suspicion=0.55  suspicious last known (12, 3)
t=18 player at (17, 3)  seen=0.00  suspicion=0.40  suspicious last known (12, 3)
t=19 player at (17, 3)  seen=0.00  suspicion=0.25  unaware    last known (12, 3)
t=20 player at (17, 3)  seen=0.00  suspicion=0.10  unaware    last known (12, 3)
```

The log shows every part of the model. While the block hides the player, nothing happens. Stepping into the edge of the cone at eight cells away, the player only makes the guard suspicious; a couple more seconds of exposure, closer and nearer the centre of view, bring it to alerted. When the player passes out of range and behind the pillar, the guard's knowledge freezes at (12, 3), the last place it saw the player, even though the player is at (17, 3). It stays alerted for four seconds, then suspicion drains back through suspicious to unaware. A behavior tree reading this awareness would chase, then search around (12, 3), then return to patrol, and the player who hid well is rewarded.

### 9.4 Hearing: sound travels around corners

Sound should not pass through walls the way a straight-line distance check suggests. A gunshot in the next room should be heard by a guard down the corridor, through the open door, before a guard on the other side of a thick wall that is closer as the crow flies. *Thief: The Dark Project* was an influential early example of propagating sound through the level's room structure so that guards heard what a person in their position would (Leonard 2003).

The `sound_reach` function spreads a sound through open cells from its source, losing loudness with each unit of path length, and stops where the loudness runs out. A guard hears the sound at whatever loudness reaches its cell. This listing places a noise in a room with two guards: guard A is closer in a straight line but on the far side of a wall, and guard B is farther away but has an open path.

```python
# hearing_demo.py
import math
from grid import Grid
from senses import sound_reach

LEVEL = """
###############
#.....#.......#
#...A.#..N....#
#.....#.......#
#.....#####.###
#.............#
#............B#
###############
"""
grid = Grid(LEVEL)
noise = grid.find("N")
for loudness in (7, 14):
    heard = sound_reach(grid, noise, loudness)
    print(f"a noise of loudness {loudness} at {noise}:")
    for name in "AB":
        pos = grid.find(name)
        straight = math.dist(pos, noise)
        level = heard.get(pos, 0.0)
        verdict = f"hears it at level {level:.1f}" if level > 0 else "hears nothing"
        print(f"  guard {name} at {pos}: {straight:.1f} cells away in a straight line, {verdict}")
```

Output:

```text
a noise of loudness 7 at (9, 2):
  guard A at (4, 2): 5.0 cells away in a straight line, hears nothing
  guard B at (13, 6): 5.7 cells away in a straight line, hears it at level 0.2
a noise of loudness 14 at (9, 2):
  guard A at (4, 2): 5.0 cells away in a straight line, hears it at level 0.2
  guard B at (13, 6): 5.7 cells away in a straight line, hears it at level 7.2
```

A quiet sound reaches only guard B, whose path is short. Guard A, five cells away through the wall, hears nothing, because the sound has to travel around through the gap and along the corridor, a path more than twice as long. A louder sound reaches both, but guard B hears it far more strongly. In a real game, the heard loudness would feed the awareness meter (the `hear` method does this) and the source would become the last known position to investigate.

Computing a full propagation for every footstep would be wasteful. Games precompute distances between rooms or navigation regions, give sounds a radius and a loudness category, and check only guards inside the radius. The idea stays the same: hearing follows paths, not straight lines.

### 9.5 Stimuli and sense managers

In a real game there are many kinds of things to perceive: the player, other enemies, bodies, broken windows, footsteps, gunshots, thrown bottles. Checking every agent against every possible stimulus every frame is too slow. Engines centralise this in a **sense manager** or perception system.

- **Stimuli** register themselves with the manager: "I am a gunshot at this position, loudness 30, lasting 0.5 seconds", or "I am a visible actor, the player, at this position".
- **Agents** register sensors with properties: sight range and angle, hearing threshold.
- The manager checks only plausible pairs, using spatial partitioning and cheap tests first, **staggers** expensive tests such as raycasts across frames (each agent's sight is checked a few times per second, not every frame), and delivers **perception events** to agents.

Unreal Engine's AI Perception component and Unity's community perception packages follow this pattern, and a sense manager of this kind is described in detail in Millington's textbook (Millington 2019). The important design property is that the decision layer receives events and facts, and never queries the world directly.

### 9.6 Memory and knowledge representation

Each agent keeps a small **working memory** of perceived things. A typical record holds:

- what it is (enemy, body, noise) and its identity, if known;
- where it was last perceived and when;
- how it was perceived (seen, heard, told by a teammate);
- a **confidence** that decays with time since the last perception.

Memory makes behaviour feel intelligent with little effort. A guard that remembers where the player was last seen can search there. One that remembers a body it found can stay on high alert for the rest of the level. One that loses confidence over time can eventually return to patrol, saying "Must have been the wind", which tells the player the danger has passed. Records should also be forgotten when they become irrelevant, or memory grows without limit.

**Blackboards** extend memory to groups. A squad blackboard lets one soldier who sees the player share the position with others, who then have it as "told by a teammate" with lower confidence. Shared knowledge needs a delay and a communication act, such as a shout or a radio call: soldiers who all react the instant one of them sees the player feel like a hive mind, while soldiers who shout "Contact, by the generator!" and then react feel like a team. Chapter 10 builds on this.

### 9.7 Tuning perception for fun

Perception values are some of the most heavily tuned numbers in action and stealth games. A few principles from practice:

- **Telegraph state changes.** Every awareness level should be visible or audible to the player: a sound, an animation, a bark, an icon.
- **Be generous at range and at the edges.** Detection that is slow at the edge of the cone and fast in the centre lets players learn the system.
- **Give the player information too.** Many stealth games show the guards' view cones or a noise indicator. That is not cheating; it makes the perception model learnable.
- **Differentiate difficulty with perception.** Higher difficulties usually widen cones, speed up detection and lengthen memory rather than making enemies hit harder. Chapter 13 discusses this.
- **Avoid perfect knowledge after combat starts.** Even alerted enemies should lose track of a player who breaks line of sight and moves. Updating the last known position only on actual perception does this automatically.

### 9.8 Common mistakes

- **Reacting to the truth.** Using the player's real position after line of sight is broken makes enemies psychic.
- **Instant detection.** A binary seen or not seen test with no meter gives the player no chance to react.
- **Straight-line hearing.** Sound through walls makes stealth impossible to reason about.
- **Raycasting everything every frame.** Stagger and order tests from cheap to expensive.
- **Hive minds.** Sharing knowledge instantly between all enemies feels unfair; share it through visible communication with a delay.

### 9.9 Summary

Perception filters the world into what each agent can plausibly know. Sight checks range, then the view cone, then line of sight, and good systems return a strength rather than a yes or no. An awareness meter accumulates evidence and moves the agent between unaware, suspicious and alerted, which gives the player time to react. Memory keeps the last known position and decays over time. Hearing should follow paths around walls, not straight lines. Sense managers centralise stimuli and stagger expensive checks, and the decision layer acts only on the agent's knowledge. Perception values are design tools, tuned for readability and fairness.

### 9.10 Exercises

1. Give `can_see` a `crouching` flag on the target that halves the visibility strength. Rerun the stealth scene with the player crouched throughout. Is the player still detected?
2. Add a second guard to the stealth scene at (16, 1) facing south. Does it see the player behind the pillar? Combine the two guards' awareness so that the first guard's last known position is updated when the second sees the player, but only one second later.
3. Make `Awareness` track several targets, each with its own suspicion and last known position, and decay confidence in a position exponentially, halving every three seconds.
4. In the hearing demo, find the smallest loudness at which guard A hears the noise. Then open a door in the wall at (6, 2) and find it again.
5. Write a `SenseManager` that accepts stimulus registrations with a type, position, radius and expiry time, and returns, for a given agent, the list of stimuli inside the agent's hearing or sight range. Use it to deliver a gunshot to two guards.
## Chapter 10: Squads, formations and crowds

Groups of characters should look like groups, not like individuals who happen to be near each other. A flock wheels together, a squad moves in formation and splits up to flank, a crowd streams through a plaza without collisions. This chapter builds Reynolds' flocking rules, slot-based formations that follow a leader, and a squad that assigns roles and cover points together. It closes with how large crowds are handled.

### 10.1 Two ways to coordinate

There are two broad approaches to group behaviour, and real games use both.

- **Emergent coordination**: each member follows simple local rules about its neighbours, and group behaviour arises from the interactions. Flocking is the classic example. It is cheap, scales to hundreds of agents and looks organic, but nobody is in charge, so it cannot carry out a plan.
- **Explicit coordination**: a group-level controller, a squad leader or a squad manager, makes decisions for the group and hands members roles and destinations. It can carry out tactics, such as suppress and flank, but costs more and must be designed carefully so members still behave sensibly as individuals.

A common architecture is layered: a squad manager decides what the squad does and gives each member an order, each member's own behavior tree or utility system carries out the order, and steering with separation keeps members from colliding.

### 10.2 Flocking

Craig Reynolds' "boids" model (Reynolds 1987) produces convincing flocks, schools and herds from three rules, each applied using only the neighbours within a small radius:

1. **Separation**: steer away from neighbours that are too close.
2. **Alignment**: steer toward the average heading of neighbours.
3. **Cohesion**: steer toward the average position of neighbours.

Each rule is a steering behaviour from Chapter 2, and the three are blended with weights.

```python
# file: boids.py
"""Reynolds' flocking: separation, alignment and cohesion."""
import random
from vec import Vec2
from steering import Agent, steer_toward, weighted_sum


def neighbours_of(boid, flock, radius):
    return [b for b in flock if b is not boid and b.pos.dist(boid.pos) < radius]


def flock_forces(boid, flock, radius=4.0, weights=(1.5, 1.0, 1.0)):
    w_sep, w_ali, w_coh = weights
    near = neighbours_of(boid, flock, radius)
    if not near:
        return Vec2()
    sep = Vec2()
    for b in near:
        offset = boid.pos - b.pos
        d = offset.length()
        if d < radius / 2:
            sep = sep + offset.normalized() * ((radius / 2 - d) / (radius / 2))
    sep = sep.normalized() * boid.max_speed
    avg_vel = sum((b.vel for b in near), Vec2()) / len(near)
    centre = sum((b.pos for b in near), Vec2()) / len(near)
    alignment = steer_toward(boid, avg_vel.normalized() * boid.max_speed)
    cohesion = steer_toward(boid, (centre - boid.pos).normalized() * boid.max_speed)
    separation = steer_toward(boid, sep) if sep.length() > 0 else Vec2()
    return weighted_sum(boid, [(w_sep, separation), (w_ali, alignment), (w_coh, cohesion)])


def make_flock(n, seed=0, size=12.0):
    rng = random.Random(seed)
    return [Agent(Vec2(rng.uniform(0, size), rng.uniform(0, size)),
                  vel=Vec2(rng.uniform(-1, 1), rng.uniform(-1, 1)),
                  max_speed=2.0, max_force=3.0) for _ in range(n)]


def order(flock):
    """1.0 when every boid heads the same way, near 0 when headings are random."""
    total = sum((b.vel.normalized() for b in flock), Vec2())
    return total.length() / len(flock)
```

The `order` function measures how aligned the flock is: the length of the average of all headings, which is 1.0 when every boid flies the same way and near zero when headings are random. This listing runs thirty boids with different combinations of rules.

```python
# flocking_demo.py
import itertools
from boids import make_flock, flock_forces, order

for label, weights in [("separation only", (1.5, 0.0, 0.0)),
                       ("separation + cohesion", (1.5, 0.0, 1.0)),
                       ("all three rules", (1.5, 1.0, 1.0))]:
    flock = make_flock(30, seed=2)
    history = []
    for step in range(200):
        forces = [flock_forces(b, flock, weights=weights) for b in flock]
        for b, f in zip(flock, forces):
            b.update(f, 0.1)
        if step % 50 == 49:
            history.append(order(flock))
    gap = min(a.pos.dist(b.pos) for a, b in itertools.combinations(flock, 2))
    trend = "  ".join(f"{o:.2f}" for o in history)
    print(f"{label:<22} order after 5,10,15,20 s: {trend}   closest pair {gap:.2f}")
```

Output:

```text
separation only        order after 5,10,15,20 s: 0.17  0.17  0.17  0.17   closest pair 2.30
separation + cohesion  order after 5,10,15,20 s: 0.24  0.61  0.36  0.42   closest pair 1.88
all three rules        order after 5,10,15,20 s: 0.87  0.90  0.96  0.89   closest pair 1.93
```

Separation alone spreads the boids apart, but they never organise: order stays low. Adding cohesion pulls them into clumps that still mill about. With alignment as well, the flock organises within five seconds and stays organised, while separation keeps every pair apart. No boid knows about the flock as a whole; the order is emergent.

Flocking is widely used for birds, fish, bats, swarms of small enemies and herds of animals in open-world games. It combines naturally with other behaviours: add a seek toward a goal for a migrating herd, or flee from a predator, and the flock carries out the motion as a group.

### 10.3 Formations

Soldiers, cavalry and escorts move in **formations**. The standard technique is **slot-based**: a formation is a list of slots defined relative to a leader, such as "two metres behind and two metres to the left". Each frame, the slots are transformed into world positions using the leader's position and heading, each member is assigned a slot, and each member steers to arrive at its slot. The leader can be a real character or an invisible anchor point that follows the path.

```python
# file: formation.py
"""Slot-based formations that follow a leader's position and heading."""
from vec import Vec2

# Slots in the leader's frame: x is forward, y is to the left.
WEDGE = [Vec2(-2, 2), Vec2(-2, -2), Vec2(-4, 4), Vec2(-4, -4)]
COLUMN = [Vec2(-2, 0), Vec2(-4, 0), Vec2(-6, 0), Vec2(-8, 0)]
LINE = [Vec2(0, 2), Vec2(0, -2), Vec2(0, 4), Vec2(0, -4)]


def slot_positions(leader_pos, leader_heading, slots):
    fwd = leader_heading.normalized()
    left = fwd.perp()
    return [leader_pos + fwd * s.x + left * s.y for s in slots]


def assign_slots(members, targets):
    """Greedy assignment: repeatedly give the closest remaining (member, slot) pair.
    Good enough for small squads; use the Hungarian algorithm for an optimum."""
    pairs = sorted(((m.pos.dist(t), i, j) for i, m in enumerate(members)
                    for j, t in enumerate(targets)))
    taken_m, taken_t, result = set(), set(), {}
    for _, i, j in pairs:
        if i not in taken_m and j not in taken_t:
            result[i] = j
            taken_m.add(i)
            taken_t.add(j)
    return result
```

In this listing a leader walks to a waypoint with four followers in a wedge, then switches to a column for the next leg. The map is drawn with y increasing upward; `L` is the leader.

```python
# formation_demo.py
from vec import Vec2
from steering import Agent, arrive
from formation import WEDGE, COLUMN, slot_positions, assign_slots

def draw(leader, members, w=34, h=13):
    grid = [["."] * w for _ in range(h)]
    for i, m in enumerate(members):
        x, y = round(m.pos.x), round(m.pos.y)
        if 0 <= x < w and 0 <= y < h:
            grid[y][x] = str(i + 1)
    grid[round(leader.pos.y)][round(leader.pos.x)] = "L"
    return "\n".join("".join(r) for r in reversed(grid))

leader = Agent(Vec2(4, 6), vel=Vec2(1, 0), max_speed=1.5)
members = [Agent(Vec2(1, 1 + 3 * i), max_speed=3.0) for i in range(4)]
plan = [(WEDGE, Vec2(16, 6)), (COLUMN, Vec2(28, 6))]
for shape, waypoint in plan:
    for _ in range(130):
        leader.update(arrive(leader, waypoint), 0.1)
        targets = slot_positions(leader.pos, leader.heading, shape)
        for i, j in assign_slots(members, targets).items():
            members[i].update(arrive(members[i], targets[j], slow_radius=2.0), 0.1)
    worst = max(min(m.pos.dist(t) for m in members) for t in targets)
    name = "wedge" if shape is WEDGE else "column"
    print(f"{name} around the leader at {leader.pos}, every slot filled within {worst:.2f} m:")
    print(draw(leader, members))
```

Output:

```text
wedge around the leader at (15.94, 6.00), every slot filled within 0.03 m:
..................................
..................................
............4.....................
..................................
..............3...................
..................................
................L.................
..................................
..............2...................
..................................
............1.....................
..................................
..................................
column around the leader at (27.93, 6.00), every slot filled within 0.03 m:
..................................
..................................
..................................
..................................
..................................
..................................
....................1.4.3.2.L.....
..................................
..................................
..................................
..................................
..................................
..................................
```

The followers hold the wedge and then reform into a column. Notice that the members reached different slots in the column than their numbers suggest: the assignment step re-matches members to slots each frame by distance, so whoever is closest to a slot takes it. That avoids members crossing through each other when the shape changes. The greedy assignment used here is adequate for small squads; for larger groups the Hungarian algorithm gives the minimum total distance.

Practical formation systems add several refinements:

- **Leader speed limits.** The leader must move slower than the followers' maximum speed, or followers can never catch up to their slots. The demo leader moves at half the followers' speed.
- **Slot validity.** A slot inside a wall is unreachable. Check slots against the navigation mesh and move or drop invalid ones; formations should squeeze through doorways, typically by switching to a column, and spread out again in open ground.
- **Scalable formations.** Define formations as patterns that work for any number of members, such as "rows of four behind the leader", so that losses and reinforcements do not break the shape.
- **Loose formations.** Real soldiers do not hold perfect geometry. Adding a little lag and noise, and letting members break formation to take cover, looks more natural.

### 10.4 Squad tactics

Tactical squads go beyond moving together. Typical squad behaviours include:

- **Bounding overwatch**: half the squad moves while the other half covers, then they swap.
- **Suppress and flank**: some members pin the enemy with fire while others move around to a side.
- **Covering fire for a teammate** who is reloading or advancing.
- **Spreading out** so a single grenade cannot hit everyone.

A **squad manager** implements these by choosing a tactic and then solving an assignment problem: which member takes which role, and which position. The positions come from the cover-point scoring of Chapter 7; the assignment maximises the total score across the squad, so that the squad's choice is better than each member choosing greedily. Here three soldiers with fixed roles choose among five cover points. The suppressor must be able to see the enemy and should not be too close; flankers want to attack from a different angle than the squad's starting position; everyone prefers shorter moves.

```python
# squad_cover.py
import itertools, math

enemy = (20, 10)
squad = {"Ada": (2, 9), "Ben": (3, 12), "Cy": (2, 6)}
# Candidate cover points: position and whether it can see the enemy.
cover = {"crate": ((10, 10), True), "wall": ((8, 14), True), "car": ((14, 3), True),
         "ruin": ((17, 17), True), "ditch": ((6, 7), False)}
roles = {"Ada": "suppress", "Ben": "flank", "Cy": "flank"}

def bearing(p):                      # direction from the enemy to a point, in degrees
    return math.degrees(math.atan2(p[1] - enemy[1], p[0] - enemy[0]))

def score(member, point_name):
    (pos, sees) = cover[point_name]
    travel = math.dist(squad[member], pos)
    s = -0.2 * travel                                    # shorter moves are better
    if roles[member] == "suppress":
        s += 3.0 if sees else -10.0                      # must see the enemy
        s += 1.0 if math.dist(pos, enemy) > 8 else 0.0   # and not be too close
    else:
        # flankers want to attack from a different angle than the squad's start
        angle = abs((bearing(pos) - bearing((2, 9)) + 180) % 360 - 180)
        s += 4.0 * min(angle, 90) / 90
    return s

best = max(itertools.permutations(cover, len(squad)),
           key=lambda pts: sum(score(m, p) for m, p in zip(squad, pts)))
for member, point in zip(squad, best):
    pos = cover[point][0]
    print(f"{member:<4} {roles[member]:<9} -> {point:<6} at {pos}, score {score(member, point):5.2f}")
```

Output:

```text
Ada  suppress  -> wall   at (8, 14), score  2.44
Ben  flank     -> ruin   at (17, 17), score  0.14
Cy   flank     -> car    at (14, 3), score -0.42
```

The suppressor takes the wall, which sees the enemy from a safe distance. The two flankers go to opposite sides, one to the ruin on one side and one to the car on the other, so the enemy is attacked from three directions at once. Because the squad is scored as a whole, the two flankers do not both pick the same good flanking spot. Trying every permutation is fine for a squad of three or four and five candidates; larger problems use the Hungarian algorithm or a greedy method with priority by role.

Two details make squads read well to the player. First, **communication**: members announce their roles ("Moving up!", "Covering!", "Flanking left!"), which shows the player the tactic as it happens. *F.E.A.R.*'s soldiers are the well-known example, and Orkin described how squad-level orders and barks made the soldiers seem far more coordinated than the underlying system was (Orkin 2006). Second, **fallbacks**: if a member cannot reach its position, the squad manager must notice and reassign, or the plan silently fails.

### 10.5 Crowds

Crowds raise two problems that small groups do not: scale and collisions. Hundreds of pedestrians crossing a square cannot each run A\*, and simple separation cannot prevent jams when people walk toward each other.

For navigation at scale, the tools from Chapter 4 apply: flow fields when many agents share destinations, and hierarchical paths with caching otherwise. Continuum crowds (Treuille, Cooper and Popović 2006) go further and treat the crowd as a fluid, computing a single dynamic potential field per group that accounts for density and so routes people around congestion.

For local collision avoidance, **velocity obstacle** methods are the standard. A velocity obstacle is the set of velocities that would cause a collision with a given neighbour within a time horizon. Reciprocal Velocity Obstacles (van den Berg, Lin and Manocha 2008) assume that each agent will do half the work of avoiding each collision, which removes the oscillations of naive avoidance, where two people step the same way repeatedly. ORCA (van den Berg et al. 2011) turns the problem into a small linear program per agent and is fast enough for thousands of agents. Open-source implementations such as RVO2 exist, and most engines' crowd systems use a related method; Recast and Detour include a crowd module built on these ideas.

For believability, crowds also need variety: different walking speeds, small groups of friends who walk together, people who stop to look in shop windows. These come from simple per-agent parameters and small behaviour trees rather than from the avoidance algorithm.

### 10.6 Common mistakes

- **Leaders faster than followers.** Followers never reach their slots and trail behind.
- **Fixed slot assignment.** Members cross through each other when the shape changes. Reassign by distance.
- **Greedy individual choices.** Members each pick the best cover point and pile into the same one. Assign as a squad.
- **Silent tactics.** Coordination the player cannot see or hear is wasted. Announce roles.
- **Separation for dense crowds.** Separation alone causes jams and jitter in head-on flows. Use velocity-obstacle avoidance.

### 10.7 Summary

Groups are coordinated either emergently, through local rules, or explicitly, through a group-level controller, and real games layer both. Flocking blends separation, alignment and cohesion to produce organised flocks from purely local information. Slot-based formations place slots relative to a leader and reassign members by distance, with leaders slower than followers and slots checked against the level. Squad managers choose tactics and assign roles and positions to maximise the squad's total score, and announce them so the player can see the coordination. Crowds use flow fields or continuum methods for navigation and velocity-obstacle methods such as RVO and ORCA for collision avoidance.

### 10.8 Exercises

1. Add a predator to the flocking demo: an agent that pursues the nearest boid, with each boid fleeing the predator when within six metres. Measure the order of the flock before and after the predator appears.
2. Change the flocking radius from 4 to 2 and then to 8. How does the flock's order and shape change?
3. Write a `LINE` to `COLUMN` transition for the formation demo when the leader passes through a doorway at x = 20, and back to a line after it. Represent the doorway as two wall points and check that no member crosses a wall.
4. Replace `assign_slots` with an optimal assignment by trying every permutation (fine for four members), and compare the total distance with the greedy method for ten random starting positions.
5. Extend the squad cover example with a "grenadier" role who wants to be within 15 metres of the enemy and must not share a position with the suppressor. Which positions does the squad choose now?
6. Implement a simple version of reciprocal avoidance for two agents walking head-on: each agent computes the time to closest approach and, if a collision is predicted within two seconds, steers half of the needed sideways offset to its own right. Compare it with separation alone.
## Chapter 11: Decision-making for strategy games

Strategy game AI controls an entire side: an economy, an army, a map and a long game against an opponent who is trying to win. It cannot be one behavior tree. This chapter describes how strategy AI is layered, builds an influence map for reading the battlefield, and implements Monte Carlo tree search, the search algorithm behind many modern game-playing programs, with a comparison against a perfect player.

### 11.1 Why strategy AI is hard

A real-time strategy (RTS) or 4X game (explore, expand, exploit, exterminate) is harder for AI than an action game in almost every way. The number of possible actions each moment is enormous, because every unit can do something. The consequences of a decision may take many minutes to show: a weak economy at minute five loses the game at minute twenty. Information is incomplete, because the fog of war hides the opponent. And the opponent adapts.

This is why strategy games are where game AI and academic AI meet most often. *StarCraft* became a research platform through competitions and the StarCraft II Learning Environment, culminating in DeepMind's AlphaStar, which reached Grandmaster level in 2019 (Vinyals et al. 2019), and OpenAI Five beat the reigning world champions at *Dota 2* the same year (Berner et al. 2019). Both used enormous amounts of computation and self-play reinforcement learning, which Chapter 14 discusses. Shipped commercial strategy AI uses far cheaper techniques, and usually also some help from the rules.

### 11.2 Layers of command

Commercial strategy AI is almost always hierarchical, mirroring a military chain of command.

1. **Strategic layer** (updated every few seconds to minutes): what is our overall plan? Expand, tech up, defend, attack? Which enemy is the biggest threat? Often a utility system weighing army strength, economy, threats and opportunities, sometimes with scripted "personalities" such as aggressive, builder or turtle.
2. **Operational layer**: which region to attack, where to place a new base, how many units to commit, when to retreat. Influence maps and simple planners live here.
3. **Tactical layer**: how a group of units fights a battle: focus fire, kiting, retreating damaged units, using abilities. Squad techniques from Chapter 10 and utility scoring of targets.
4. **Unit layer**: pathfinding and steering for individual units, usually with flow fields for large groups.

Alongside these sits an **economy manager** that keeps workers busy, balances resource collection and works through a **build order**, a planned sequence of buildings and units for the opening. Opening build orders are often scripted from expert play; later production is driven by what the strategic layer wants and what scouting has revealed.

Each layer passes goals down and reports results up. The interfaces are what matter. A strategic layer that says "take the eastern expansion with about twenty supply of units" can be paired with any operational layer that knows how to do that.

### 11.3 Influence maps

An **influence map** is a grid laid over the game world in which each cell holds a number describing who controls it. Each unit spreads influence around itself, strongest at its position and fading with distance, positive for our side and negative for the enemy's. Adding up all contributions gives a map of the balance of power. Influence maps were documented for games in the early 2000s (Tozour 2001) and remain a standard operational-layer tool.

Two derived quantities are especially useful:

- **Control** is our influence minus theirs. Positive cells are ours, negative cells are theirs, and cells near zero between them form the **frontline**.
- **Tension** is our influence plus theirs. High tension with low control means both sides are strong there: a contested area where battles happen.

```python
# file: influence.py
"""Influence maps: spread each side's strength over a grid, then read the
balance of power to find frontlines, safe ground and contested areas."""
import math


def influence(width, height, units, decay=0.7, max_range=6):
    """units: list of (x, y, strength); positive for us, negative for them.
    Each unit contributes strength * decay**distance within max_range."""
    field = [[0.0] * width for _ in range(height)]
    for ux, uy, strength in units:
        for y in range(max(0, uy - max_range), min(height, uy + max_range + 1)):
            for x in range(max(0, ux - max_range), min(width, ux + max_range + 1)):
                d = math.hypot(x - ux, y - uy)
                if d <= max_range:
                    field[y][x] += strength * decay ** d
    return field


def describe(value, tension, threshold=0.5):
    if tension > 1.2 and abs(value) < 0.5:
        return "x"          # both sides strong here: contested
    if value > threshold:
        return "+"          # ours
    if value < -threshold:
        return "-"          # theirs
    return "."              # nobody's
```

This listing places three of our units on the left and three enemy units on the right. In the drawing, `+` is our ground, `-` is theirs, `x` is contested and `.` is no one's. `A` and `E` mark the units.

```python
# influence_demo.py
from influence import influence, describe

W, H = 30, 10
ours = [(3, 2, 5.0), (4, 7, 5.0), (8, 5, 3.0)]
theirs = [(25, 3, 6.0), (24, 8, 4.0), (16, 4, 3.0)]
mine = influence(W, H, ours)
enemy = influence(W, H, [(x, y, s) for x, y, s in theirs])
rows = []
for y in range(H):
    row = ""
    for x in range(W):
        value = mine[y][x] - enemy[y][x]       # who controls this cell
        tension = mine[y][x] + enemy[y][x]     # how much is going on here
        row += describe(value, tension)
    rows.append(row)
for x, y, _ in ours:
    rows[y] = rows[y][:x] + "A" + rows[y][x + 1:]
for x, y, _ in theirs:
    rows[y] = rows[y][:x] + "E" + rows[y][x + 1:]
print("\n".join(rows))
# Where should we send a scout? The most neutral cell nearest the enemy.
target = min(((abs(mine[y][x] - enemy[y][x]) - 0.01 * x, (x, y))
              for y in range(H) for x in range(W) if mine[y][x] + enemy[y][x] > 0.3))[1]
print("best place to probe the front:", target)
```

Output:

```text
+++++++++....-----------------
+++++++++++..-----------------
+++A+++++++..x----------------
+++++++++++xx------------E----
+++++++++++xx---E-------------
++++++++A+++xx----------------
++++++++++++xx----------------
++++A++++++x..----------------
++++++++++++..----------E-----
++++++++++++....-..-----------
best place to probe the front: (12, 4)
```

The map shows at a glance what would take many lines of code to work out unit by unit: the frontline runs down the middle, it is contested where our forward unit faces their forward unit, and the enemy controls more ground. The listing also asks a typical operational question, where to send a scout, and answers it by choosing the most neutral active cell closest to the enemy.

The same structure answers many other questions. Where is it safe to build? The cells with the most positive control far from the frontline. Where is the enemy weak? Cells with low enemy influence near their buildings. Where should a retreating unit go? Downhill on enemy influence. Games keep several layers for different purposes, such as threat from ranged units, threat from air units, resource value and visibility, and combine them with weights for each question. Updating them a few times per second, not every frame, is usually enough.

### 11.4 Search in turn-based games

Turn-based strategy, board games, card games and puzzle games allow a different approach: look ahead. **Minimax** search explores the tree of possible moves, assuming each player picks the move best for them, and chooses the move that leads to the best outcome under that assumption. **Alpha-beta pruning** skips branches that cannot affect the result and roughly doubles the depth reachable in the same time. *Data Structures and Algorithms* covers game-tree search and pruning; this chapter uses minimax only as a perfect opponent for testing.

Minimax needs an **evaluation function** that scores positions at the depth limit, and writing a good one is hard for complex games. It also struggles when the number of moves per turn is large, because the tree grows too fast. Both problems led to a different kind of search.

### 11.5 Monte Carlo tree search

**Monte Carlo tree search** (MCTS) estimates the value of a move by playing many games to the end at random and counting how often it wins. It does not need an evaluation function, only the rules. It builds a search tree gradually, spending most of its effort on the most promising moves, by repeating four steps:

1. **Selection**: starting from the root, walk down the tree, at each node choosing the child with the best balance of high win rate (exploitation) and few visits (exploration).
2. **Expansion**: when you reach a node with untried moves, add one as a new child.
3. **Simulation**: from the new node, play random moves until the game ends. This random game is called a **playout** or **rollout**.
4. **Backpropagation**: walk back up to the root, updating each node's visit count and win count with the result.

The selection rule most implementations use is UCT, "upper confidence bounds applied to trees" (Kocsis and Szepesvári 2006). For each child it adds the child's win rate to an exploration bonus that grows with the parent's visits and shrinks with the child's own visits: win rate + c times the square root of (log of parent visits / child visits). The constant c, often around 1.4, sets the balance. After the time budget runs out, the move with the most visits is played. Browne et al. (2012) survey the many variants.

```python
# file: mcts.py
"""Monte Carlo tree search with the UCT selection rule.
A game state must provide: player (whose turn, 1 or 2), moves(), play(move)
returning a new state, and winner() returning 1, 2, 0 for a draw, or None."""
import math
import random


class Node:
    __slots__ = ("state", "parent", "move", "children", "untried", "visits", "wins")

    def __init__(self, state, parent=None, move=None):
        self.state, self.parent, self.move = state, parent, move
        self.children = []
        self.untried = list(state.moves())
        self.visits, self.wins = 0, 0.0      # wins from the view of the player who moved here


def uct_child(node, c):
    log_n = math.log(node.visits)
    return max(node.children,
               key=lambda ch: ch.wins / ch.visits + c * math.sqrt(log_n / ch.visits))


def mcts(root_state, iterations, rng, c=1.4):
    root = Node(root_state)
    for _ in range(iterations):
        node = root
        # 1. Selection: walk down fully expanded nodes by UCT.
        while not node.untried and node.children:
            node = uct_child(node, c)
        # 2. Expansion: add one untried move.
        if node.untried:
            move = node.untried.pop(rng.randrange(len(node.untried)))
            child = Node(node.state.play(move), node, move)
            node.children.append(child)
            node = child
        # 3. Simulation: play random moves to the end.
        state = node.state
        while state.winner() is None:
            state = state.play(rng.choice(list(state.moves())))
        result = state.winner()
        # 4. Backpropagation: credit each node from the mover's point of view.
        while node is not None:
            node.visits += 1
            if node.parent is not None:
                mover = node.parent.state.player
                node.wins += 1.0 if result == mover else 0.5 if result == 0 else 0.0
            node = node.parent
    return max(root.children, key=lambda ch: ch.visits).move
```

To test it, here is noughts and crosses with a perfect minimax player for comparison. The game is small enough for minimax to solve completely, so we know that perfect play from both sides always ends in a draw.

```python
# file: tictactoe.py
"""Noughts and crosses as an immutable state, plus a perfect minimax player."""
from functools import lru_cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


class TicTacToe:
    def __init__(self, board=(0,) * 9, player=1):
        self.board, self.player = board, player

    def moves(self):
        return [i for i, v in enumerate(self.board) if v == 0] if self.winner() is None else []

    def play(self, move):
        b = list(self.board)
        b[move] = self.player
        return TicTacToe(tuple(b), 3 - self.player)

    def winner(self):
        return _winner(self.board)


@lru_cache(maxsize=None)
def _winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return 0 if all(board) else None


@lru_cache(maxsize=None)
def minimax_value(board, player):
    """+1 if player 1 can force a win from here, -1 if player 2 can, 0 for a draw."""
    w = _winner(board)
    if w is not None:
        return {1: 1, 2: -1, 0: 0}[w]
    values = [minimax_value(TicTacToe(board, player).play(m).board, 3 - player)
              for m in TicTacToe(board, player).moves()]
    return max(values) if player == 1 else min(values)


def minimax_move(state):
    pick = max if state.player == 1 else min
    return pick(state.moves(), key=lambda m: minimax_value(state.play(m).board, 3 - state.player))
```

This listing plays MCTS with three different budgets against a random player, and then against the perfect player, which moves first.

```python
# mcts_vs_perfect.py
import random
from mcts import mcts
from tictactoe import TicTacToe, minimax_move

def match(first, second, games, rng):
    score = {"first wins": 0, "second wins": 0, "draws": 0}
    for _ in range(games):
        state, players = TicTacToe(), {1: first, 2: second}
        while state.winner() is None:
            state = state.play(players[state.player](state, rng))
        score[{1: "first wins", 2: "second wins", 0: "draws"}[state.winner()]] += 1
    return score

rng = random.Random(5)
random_player = lambda s, r: r.choice(s.moves())
perfect = lambda s, r: minimax_move(s)
for n in (10, 100, 2000):
    bot = lambda s, r, n=n: mcts(s, n, r)
    print(f"MCTS({n:>3}) vs random : {match(bot, random_player, 40, rng)}")
    print(f"perfect   vs MCTS({n:>3}): {match(perfect, bot, 20, rng)}")
```

Output:

```text
MCTS( 10) vs random : {'first wins': 36, 'second wins': 4, 'draws': 0}
perfect   vs MCTS( 10): {'first wins': 17, 'second wins': 0, 'draws': 3}
MCTS(100) vs random : {'first wins': 38, 'second wins': 0, 'draws': 2}
perfect   vs MCTS(100): {'first wins': 10, 'second wins': 0, 'draws': 10}
MCTS(2000) vs random : {'first wins': 38, 'second wins': 0, 'draws': 2}
perfect   vs MCTS(2000): {'first wins': 0, 'second wins': 0, 'draws': 20}
```

With only 10 playouts per move, MCTS already beats a random player almost every time, but the perfect player beats it in most games. With 100 playouts it draws half its games against perfect play. With 2,000 playouts it never loses: it has found perfect play from random simulations alone, with no knowledge of the game except its rules. That budget is a fraction of a second here; it took under three seconds to play all the games in the listing.

MCTS has properties that suit games well:

- **Anytime**: stop it whenever the frame budget runs out and it returns its best move so far, and more time gives better play. This makes difficulty easy to tune by budget.
- **No evaluation function** is needed, though adding domain knowledge to the playouts, such as preferring sensible moves over random ones, improves it greatly.
- **Large branching factors** are manageable because UCT concentrates on good moves.

It is used for card games, board games, turn-based strategy and tactical decisions. Hidden information needs extensions such as **determinization**, which samples possible versions of the hidden state and searches each, or information-set MCTS, which searches over what a player actually knows (Browne et al. 2012). DeepMind's AlphaGo combined MCTS with neural networks that replaced random playouts with learned evaluations and guided selection with a learned policy, and beat the world's best Go players (Silver et al. 2016).

### 11.6 Cheating, handicaps and fairness

Strategy AI has long been helped by the rules. Common forms are seeing through the fog of war, receiving bonus resources, or acting at superhuman speed. Some help is often necessary for the AI to compete at higher difficulties, and players broadly accept resource bonuses at hard levels if they are disclosed. They resent visible cheating, such as an AI that always attacks the base you left undefended though it cannot have scouted it, because it breaks the game's rules in a way they can see.

Two good practices follow. Make the AI honest about information wherever possible, by giving it a fog-of-war knowledge model and making it scout, as Chapter 9 recommends for perception generally. And where handicaps are used, make them explicit in the difficulty description. Limiting actions per minute and reaction times, as AlphaStar's designers did to make its play comparable with humans (Vinyals et al. 2019), is also a way to make AI play feel fair.

### 11.7 Common mistakes

- **One giant decision system.** Strategy needs layers with clear interfaces, each updating at its own rate.
- **Recomputing influence every frame.** A few times a second is enough.
- **Ignoring the economy.** Armies come from economies. An AI that fights well but builds badly loses.
- **Perfect information.** A strategy AI that never scouts but always knows feels like cheating.
- **Fixed build orders forever.** Scripted openings are fine; the AI must adapt once it learns what the opponent is doing.

### 11.8 Summary

Strategy AI controls a whole side and is organised in layers: strategic, operational, tactical and unit, plus an economy manager. Influence maps spread each side's strength over a grid; control locates frontlines and safe ground, and tension locates contested areas. Turn-based games can use search: minimax with alpha-beta for small games with good evaluations, and Monte Carlo tree search, which needs only the rules, scales to large branching factors, and gives better play with more time. MCTS reached perfect noughts and crosses in this chapter's experiment with 2,000 playouts per move. Handicaps help AI compete but should be honest and disclosed.

### 11.9 Exercises

1. Add a fourth enemy unit to the influence demo in the middle of our territory, representing a raid. How does the map change? Write a function that finds enemy-controlled cells surrounded mostly by our cells, which is how a defence manager would detect a raid.
2. Replace exponential decay with linear decay (strength times one minus distance over range). Compare the frontline.
3. Change the UCT constant c to 0.1 and to 5.0, and rerun the MCTS against the perfect player with 100 playouts. Explain the results.
4. Implement Connect Four (7 columns, 6 rows) with the same state interface and play MCTS with 200 playouts against MCTS with 2,000. How often does the stronger player win?
5. Write an alpha-beta minimax for noughts and crosses and count how many positions it evaluates for the opening move compared with plain minimax.
6. Design, on paper, the strategic layer for a small RTS with three unit types and two resources, as a utility system. List the actions, the considerations for each and the curves you would start with.
## Chapter 12: Procedural content generation

Procedural content generation (PCG) is the use of algorithms to create game content, such as terrain, levels, dungeons, items, quests and names, instead of making every piece by hand. It powers the endless worlds of *Minecraft* and *No Man's Sky*, the replayability of roguelikes such as *Spelunky* and *Hades*, and the loot of every action role-playing game. This chapter builds four core generators, noise terrain, cellular-automaton caves, BSP dungeons and wave function collapse, and covers the part that makes PCG work in practice: checking and controlling the output.

### 12.1 Why generate content?

Studios generate content for several reasons, and the reason shapes the method.

- **Replayability**: a roguelike's levels change every run, so players learn systems rather than memorise layouts.
- **Scale**: no team can hand-build a planet. Generation produces worlds bigger than could ever be authored.
- **Variety at low cost**: thousands of weapon variants from a few parts and rules.
- **Personalisation**: content generated for a particular player, such as a level matched to their skill (Chapter 13).
- **Small downloads**: a seed and an algorithm take less space than the content they produce, an idea used by demoscene programs and by early games such as *Elite* (1984), whose galaxies were generated from seeds.

The cost is control. Generated content can be boring, broken or ugly, and the more freedom the generator has, the harder it is to guarantee quality. Good PCG is mostly about constraints and checks. Shaker, Togelius and Nelson's textbook (Shaker et al. 2016) covers the field in depth and is free to read online.

### 12.2 Seeds and determinism

Every generator in this chapter takes a **seed**: the starting value of its random number generator. The same seed always produces the same content. That property is essential, not a convenience:

- players can share seeds for interesting worlds, as *Minecraft* players do;
- a bug report with a seed reproduces the exact level;
- a huge world can be generated on demand, a chunk at a time, by seeding each chunk from the world seed and the chunk's coordinates, without storing it;
- networked players generate identical content locally.

To keep generation deterministic, use your own random number generator object (as these listings do with `random.Random(seed)`) rather than a shared global one, and never let anything else, such as the clock or iteration order of an unordered collection, influence the output.

### 12.3 Noise terrain

Pure random values make static, not landscapes. Natural terrain is **smooth at large scales and rough at small ones**. **Value noise** produces this by placing random values on a coarse lattice and smoothly interpolating between them, giving gentle hills. Summing several **octaves**, each at twice the frequency and half the amplitude of the last (the "persistence"), adds smaller bumps on the hills, which is called fractal or fractional Brownian motion noise. Ken Perlin's gradient noise (Perlin 1985, improved in Perlin 2002) is the classic alternative; it interpolates random gradients rather than values and has fewer visible grid artefacts, and simplex noise and its open-source relatives are common in engines. The principle is the same.

```python
# file: pcg.py
"""Procedural generation building blocks: value noise, cellular-automaton caves,
BSP dungeons and a connectivity check."""
import math
import random
from collections import deque


# ---------- value noise ----------
def value_noise(width, height, scale, seed, octaves=4, persistence=0.5):
    """Smooth random terrain: random values on a coarse lattice, smoothly
    interpolated, summed over several octaves of increasing detail."""
    rng = random.Random(seed)
    lattice = {}

    def corner(ix, iy, octave):
        key = (ix, iy, octave)
        if key not in lattice:
            lattice[key] = rng.random()
        return lattice[key]

    def smooth(t):
        return t * t * (3 - 2 * t)               # smoothstep removes grid creases

    out = [[0.0] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            total, amp, freq, norm = 0.0, 1.0, 1.0 / scale, 0.0
            for o in range(octaves):
                fx, fy = x * freq, y * freq
                ix, iy = int(fx), int(fy)
                tx, ty = smooth(fx - ix), smooth(fy - iy)
                top = corner(ix, iy, o) * (1 - tx) + corner(ix + 1, iy, o) * tx
                bottom = corner(ix, iy + 1, o) * (1 - tx) + corner(ix + 1, iy + 1, o) * tx
                total += amp * (top * (1 - ty) + bottom * ty)
                norm += amp
                amp *= persistence
                freq *= 2
            out[y][x] = total / norm
    return out


# ---------- cellular automaton caves ----------
def cave(width, height, seed, fill=0.45, steps=5):
    rng = random.Random(seed)
    wall = [[x in (0, width - 1) or y in (0, height - 1) or rng.random() < fill
             for x in range(width)] for y in range(height)]
    for _ in range(steps):
        new = [row[:] for row in wall]
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                n = sum(wall[y + dy][x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                        if dx or dy)
                new[y][x] = n >= 5 or (wall[y][x] and n >= 4)
        wall = new
    return wall


def regions(wall):
    """Label connected open areas; returns a list of sets of cells, largest first."""
    h, w = len(wall), len(wall[0])
    seen, found = set(), []
    for y in range(h):
        for x in range(w):
            if wall[y][x] or (x, y) in seen:
                continue
            area, queue = set(), deque([(x, y)])
            seen.add((x, y))
            while queue:
                cx, cy = queue.popleft()
                area.add((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not wall[ny][nx] and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        queue.append((nx, ny))
            found.append(area)
    return sorted(found, key=len, reverse=True)


# ---------- BSP dungeon ----------
def bsp_dungeon(width, height, seed, min_size=7):
    rng = random.Random(seed)
    grid = [["#"] * width for _ in range(height)]
    rooms = []

    def split(x, y, w, h, depth):
        can_h, can_v = h >= 2 * min_size, w >= 2 * min_size
        if depth == 0 or not (can_h or can_v):
            rw, rh = rng.randint(4, w - 2), rng.randint(3, h - 2)
            rx, ry = x + rng.randint(1, w - rw - 1), y + rng.randint(1, h - rh - 1)
            for yy in range(ry, ry + rh):
                for xx in range(rx, rx + rw):
                    grid[yy][xx] = "."
            rooms.append((rx + rw // 2, ry + rh // 2))
            return rooms[-1]
        vertical = can_v and (not can_h or w > h or (w == h and rng.random() < 0.5))
        if vertical:
            cut = rng.randint(min_size, w - min_size)
            a = split(x, y, cut, h, depth - 1)
            b = split(x + cut, y, w - cut, h, depth - 1)
        else:
            cut = rng.randint(min_size, h - min_size)
            a = split(x, y, w, cut, depth - 1)
            b = split(x, y + cut, w, h - cut, depth - 1)
        corridor(a, b)                      # join the two halves
        return a if rng.random() < 0.5 else b

    def corridor(a, b):
        (x0, y0), (x1, y1) = a, b
        for xx in range(min(x0, x1), max(x0, x1) + 1):
            if grid[y0][xx] == "#":
                grid[y0][xx] = ","
        for yy in range(min(y0, y1), max(y0, y1) + 1):
            if grid[yy][x1] == "#":
                grid[yy][x1] = ","

    split(0, 0, width, height, depth=4)
    return grid, rooms
```

The `pcg.py` module contains all the generators for this chapter. This listing turns a noise height map into terrain by thresholds: water below 0.40, grass, hills and then mountains.

```python
# noise_terrain.py
from pcg import value_noise

height = value_noise(48, 14, scale=10, seed=11)
def tile(h):
    return "~" if h < 0.40 else "." if h < 0.55 else "^" if h < 0.68 else "A"
for row in height:
    print("".join(tile(h) for h in row))
counts = {}
for row in height:
    for h in row:
        counts[tile(h)] = counts.get(tile(h), 0) + 1
print("water ~ %(~)d, grass . %(.)d, hills ^ %(^)d, mountains A %(A)d" % counts)
```

Output:

```text
..^^...........^^^^AAAAAA^^^^^^^^^^...~~~~~~~~~~
...............^^^AAAAAAA^^^^^^^^^.^...~~~~~~~~~
......^........^^^AAAAAA^^^^^^.^^.......~~~~~~~~
.....^^........^^^AAAAAA^^^^^^..............~~~~
.................^^^^^^^^^^.............^..~~~~~
............~....^^^^^^^^^..............^^......
^^^^^^...........^^^^^^^^^............^^^^......
^A^^^^^...........^^^^^^^....~~~......^^^^......
AAAAA^^^..^......^^^^^^^.....~~~~~....^^^^...^^.
AAAAAAA^^.^^.....^^^^^^...~...~~~~~~....^..^^^^^
AAAAAA^^^^.......^^^A^^..~.....~~~~~......^^^^^^
AAAAAA^^^.^......^^AA^^....~~..~~~~~~....^^^^^^^
^AAAA^^^^^^^.....^^AAA^^...~~~..~~~~~.....^^^^^^
^^AA^^^^^^^^.....^^AAA^^....~~~~~~~...........^^
water ~ 81, grass . 319, hills ^ 207, mountains A 65
```

The result has coherent lakes, plains and mountain ranges rather than scattered tiles. The thresholds are the design controls: raise the water level for an archipelago, lower it for a continent. Real terrain generators add further passes: **domain warping** (offsetting the coordinates with more noise, for twisted, natural shapes), **erosion** simulation for realistic valleys, and separate noise fields for temperature and moisture that together choose biomes.

### 12.4 Cellular-automaton caves

Caves are irregular open spaces with smooth, organic walls. A simple and popular method uses a **cellular automaton**, a grid where each cell updates by a rule based on its neighbours. Start by filling each cell with wall at random, with about 45 percent probability. Then repeatedly apply a smoothing rule: a cell becomes wall if five or more of its eight neighbours are walls, or if it is already a wall and four neighbours are. After a few steps, noise has turned into caverns. The method is described in many roguelike development resources and is cheap and easy to tune with the fill probability and number of steps.

Its weakness is that it guarantees nothing about connectivity: some pockets of open space are cut off from others. So every cave generator needs a **connectivity check**, here a flood fill that finds each connected open region. The generator keeps the largest and fills the rest, or digs tunnels to join them.

```python
# cave_demo.py
from pcg import cave, regions

wall = cave(50, 16, seed=8)
areas = regions(wall)
print(f"{len(areas)} separate open areas; sizes {[len(a) for a in areas]}")
keep = areas[0]                     # keep the largest cave, fill in the rest
for area in areas[1:]:
    for x, y in area:
        wall[y][x] = True
for y, row in enumerate(wall):
    print("".join("#" if w else "." for w in row))
open_cells = sum(not w for row in wall for w in row)
print(f"after filling unreachable pockets: {open_cells} open cells, all connected")
```

Output:

```text
2 separate open areas; sizes [371, 21]
##################################################
##########...#####################################
#########......###########..######################
########........####...............###############
########.........##.......................##...###
#########........##.............................##
##########........##............................##
#############.....###..........................###
#############.....###.........................####
############.......#..........................####
#########.....................................####
########.......................................###
########.................##.....##.............###
#########.....###.......####..#########.......####
###################...############################
##################################################
after filling unreachable pockets: 371 open cells, all connected
```

This seed produced a large cavern and one sealed pocket of 21 cells. Without the check, a player could see a treasure in that pocket and never reach it, or the level's exit could be placed there. The rule of thumb is that every generator needs a validator.

### 12.5 BSP dungeons

Rooms joined by corridors are the classic dungeon layout of roguelikes. **Binary space partitioning** (BSP) produces it reliably. Split the map rectangle in two at a random position, split each half again, and continue to a chosen depth or until the pieces are too small to split. Place a room inside each final piece, and join the rooms of each pair of sibling pieces with a corridor while unwinding the recursion. Because every split is rejoined, every room is reachable by construction, and because the pieces do not overlap, neither do the rooms. In the drawing below, `.` is room floor and `,` is corridor.

```python
# bsp_dungeon.py
import math
from pcg import bsp_dungeon, regions

grid, rooms = bsp_dungeon(56, 20, seed=21)
for row in grid:
    print("".join(row))
wall = [[c == "#" for c in row] for row in grid]
print(f"{len(rooms)} rooms, {len(regions(wall))} connected region(s)")
```

Output:

```text
########################################################
###########....###.....##########......####....#########
#......####....###.....##########......####....#########
#......####....###.....##########......####....###.....#
#......####....###.....##########......####....###.....#
#......,,,,....###.....,,,,,,,,,,......,,,,....###.....#
#......####....###.....##########......####....,,,.....#
#......####....###.....##########......####....###.....#
####,#############.....##########......####....#########
####,###############,############......####....#########
####,###############,################,#####....#########
####,###############,################,#######,##########
##....##############,################,#######,##########
##....######....####,################,####......##.....#
##....,,,,,,....,,,,,,,,,,,,,,,,,,,.....,,......##.....#
##....######....####,##############.....##......##.....#
############....##.....############.....##......,,.....#
############....##.....###################......##.....#
############....##.....###################......########
########################################################
12 rooms, 1 connected region(s)
```

The connectivity check confirms one region, as the construction guarantees. Variants place rooms more loosely, add extra corridors to create loops (pure trees force backtracking, which players dislike), and assign room types afterwards: start, boss, treasure, shop.

### 12.6 Wave function collapse

**Wave function collapse** (WFC), introduced by Maxim Gumin in 2016 as an open-source project (Gumin 2016), generates tile maps that obey local adjacency rules. Each cell starts with every tile possible. The algorithm repeatedly picks the undecided cell with the fewest remaining options, the lowest "entropy", collapses it to one tile chosen at random by weight, and then **propagates**: neighbouring cells drop every tile that is no longer compatible, which may force their neighbours to drop tiles in turn. If some cell runs out of options, the attempt has hit a **contradiction** and restarts. Gumin's "overlapping" model learns the rules from an example image; the "simple tiled" model, used here, takes the rules directly.

```python
# file: wfc.py
"""A small wave function collapse solver for tile maps with adjacency rules."""
import random

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def collapse(width, height, tiles, weights, allowed, seed, max_restarts=20):
    """allowed[a] is the set of tiles that may sit next to tile a (in any direction).
    Returns a grid of tile names, or None if every attempt hit a contradiction."""
    for attempt in range(max_restarts):
        rng = random.Random(seed * 1000 + attempt)
        grid = [[set(tiles) for _ in range(width)] for _ in range(height)]
        ok = True
        while ok:
            # Observe: pick the undecided cell with the fewest options (lowest entropy).
            open_cells = [(len(grid[y][x]), rng.random(), x, y)
                          for y in range(height) for x in range(width) if len(grid[y][x]) > 1]
            if not open_cells:
                return [[next(iter(c)) for c in row] for row in grid]
            _, _, x, y = min(open_cells)
            options = sorted(grid[y][x])
            grid[y][x] = {rng.choices(options, [weights[t] for t in options])[0]}
            # Propagate: remove options that no longer have a compatible neighbour.
            stack = [(x, y)]
            while stack and ok:
                cx, cy = stack.pop()
                possible_next = set().union(*(allowed[t] for t in grid[cy][cx]))
                for dx, dy in DIRS:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        reduced = grid[ny][nx] & possible_next
                        if not reduced:
                            ok = False              # contradiction: restart
                            break
                        if reduced != grid[ny][nx]:
                            grid[ny][nx] = reduced
                            stack.append((nx, ny))
    return None
```

The rules below describe a landscape: water may touch only water and sand, sand touches grass, grass touches forest, and forest touches mountains. Weights set how common each tile is.

```python
# wfc_demo.py
from wfc import collapse, DIRS

tiles = ["~", "-", ".", "T", "^"]          # water, sand, grass, forest, mountain
weights = {"~": 2, "-": 1, ".": 8, "T": 5, "^": 2}
pairs = [("~", "~"), ("~", "-"), ("-", "-"), ("-", "."), (".", "."),
         (".", "T"), ("T", "T"), ("T", "^"), ("^", "^")]
allowed = {t: set() for t in tiles}
for a, b in pairs:
    allowed[a].add(b)
    allowed[b].add(a)

world = collapse(40, 12, tiles, weights, allowed, seed=3)
for row in world:
    print("".join(row))
bad = sum(1 for y, row in enumerate(world) for x, t in enumerate(row)
          for dx, dy in DIRS if 0 <= x + dx < 40 and 0 <= y + dy < 12
          and world[y + dy][x + dx] not in allowed[t])
print(f"adjacency rules broken: {bad}")
```

Output:

```text
TT.T.....T^^T^TT.T.TTT.T.T.T.T....T.T...
T.TTT..-.T^T^T..-.......T...T...TT.....T
.T^TTT...TT^T..-~-.T...TTTTT.TT....-.T..
TT^TT...TT.T..T.-....T..T^^^T^TT.....T..
T^T..TT..........T.T.TT..TTT^T...TTTT.T.
T^TTTTTT.....T.T....-.....TTT..TT^^^^T..
^TTT.TT^TTT.T....--..T..-.TT.T.TTT^TT^T.
T.T....TTT.T^TT.T...TT.T...T...T.TT^^^TT
TT^TT.-.T...TT...--...T.T.T^T.T.TTT^TT..
.TT..T....-.....-~~--.....TT.TT.T..T.T.T
T.T..T...T..-.--~~~~~-...T..T^^TT..T..TT
.T..TTT..T...-~~~~~~-.....T.TTT.T.TT..TT
adjacency rules broken: 0
```

Every adjacency rule holds across the whole map: water is always ringed by sand, and mountains always sit inside forest. That guarantee is WFC's strength; local constraints are satisfied everywhere. Its weakness is also visible: with only local rules, large-scale structure is weak, and the map looks busy. Production uses add larger tiles with directional edge types, global constraints (a fixed river, a path from the left edge to the right), and backtracking instead of full restarts. *Townscaper* and *Bad North* are well-known games whose developers have described using WFC-style constraint solving.

### 12.7 Grammars, rules and generate-and-test

Other approaches are worth knowing.

- **Grammars** rewrite symbols using rules, such as "dungeon → entrance, corridor, room, boss room". They give strong control over structure and are popular for missions and quests, in which the order of events matters. L-systems, a grammar family, generate plants and trees.
- **Agent-based diggers**, sometimes called drunkard's walks, move a random walker through solid rock, carving as it goes. Cheap and organic, good for natural caves and mine tunnels.
- **Hand-made chunks assembled by rules**: *Spelunky* builds levels from a grid of hand-designed room templates, chosen so that a solution path always runs from top to bottom, then varies details inside each room. Mixing authored pieces with generated arrangement is one of the most reliable ways to get quality.
- **Generate and test**: produce many candidates cheaply, evaluate each with a fitness function (connectivity, difficulty, pacing, area), and keep the best. Search-based PCG uses evolutionary algorithms to improve candidates against such measures (Togelius et al. 2011).
- **Machine learning**: models trained on existing levels, from Markov chains to neural networks, can generate new ones in a similar style. In 2026 these are used mostly as design assistants that propose variations for designers to curate, because guaranteeing playability remains the hard part; any learned generator still needs the validators above.

### 12.8 Controlling generated content

The difference between a tech demo and a shipped generator is control. Three habits matter most.

1. **Validate everything.** Check connectivity, that key items are reachable in order, that no path requires an impossible jump, and that difficulty is within range. Reject or repair failures automatically.
2. **Expose designer parameters.** Water level, room count, cave openness, enemy density: designers should tune output without touching code, and should be able to pin parts by hand, such as a fixed town in a generated world.
3. **Measure the output.** Generate thousands of samples and plot statistics such as path length, room count and dead-end ratio. Generators drift as code changes; statistics catch regressions that eyeballing one sample misses. Chapter 15 covers this kind of testing.

### 12.9 Common mistakes

- **No connectivity check.** Generated levels with unreachable areas, or exits in sealed pockets.
- **Global random state.** Anything that touches the shared random generator breaks seed reproducibility.
- **Uniform randomness.** Content that is random everywhere feels like noise. Players need landmarks, structure and contrast.
- **Generating what should be authored.** Key story beats, tutorials and boss arenas usually deserve hand design. Generate around them.
- **Judging by one sample.** A generator that looks good on one seed may be broken on one seed in a hundred. Test many.

### 12.10 Summary

Procedural generation creates content from algorithms, for replayability, scale, variety and personalisation, at the cost of control. Seeds make generation reproducible. Fractal value or gradient noise produces natural terrain; cellular automata produce caves; binary space partitioning produces connected room-and-corridor dungeons; wave function collapse satisfies local adjacency rules everywhere; grammars, diggers, template assembly and generate-and-test add more options. Every generator needs validators, such as connectivity checks, designer parameters and statistical testing across many seeds.

### 12.11 Exercises

1. Add a moisture noise map with a different seed, and choose tiles from both height and moisture: desert where low and dry, swamp where low and wet, forest where high and wet. Print the map.
2. Run the cave generator for seeds 0 to 99 and report the average number of separate regions and the average fraction of open cells that the largest region contains. How does the fill probability affect them?
3. Instead of filling small cave pockets, connect each to the largest region with a straight tunnel between their closest cells. Verify that one region remains.
4. Extend the BSP dungeon to mark the room farthest (by path length) from the first room as the boss room `B` and the first room as the start `S`.
5. Add directional rules to the WFC demo so that a road tile `=` can only continue left and right, and force a road from the left edge to the right edge by pre-collapsing a row of cells before the solver runs.
6. Write a generate-and-test loop that generates 200 BSP dungeons and keeps the one whose start-to-boss path length is closest to 60 cells.
## Chapter 13: Difficulty, adaptation and player modeling

The right difficulty is different for every player and changes as they improve. This chapter covers how games set and adapt challenge: fixed difficulty levels and what they should change, dynamic difficulty adjustment driven by an estimate of the player's skill, pacing directors that shape tension over time, and player modeling, which groups players by how they play. It ends with the ethics of adapting a game to its player without their knowledge.

### 13.1 Challenge, skill and flow

Psychologist Mihaly Csikszentmihalyi described **flow** as a state of deep, enjoyable absorption that occurs when a task's challenge matches the person's skill (Csikszentmihalyi 1990). Too much challenge produces anxiety; too little produces boredom. Game designers adopted the idea because it describes exactly what difficulty is for: keeping each player in the channel between frustration and boredom as their skill grows.

Two consequences follow. First, difficulty is not one number. A player can be skilled at aiming but poor at puzzles, or at resource management but not reflexes. Second, difficulty should rise over time even for the same player, because the player learns. Good level design does this by hand, introducing mechanics and then combining them. The techniques in this chapter adjust it automatically.

### 13.2 What a difficulty setting should change

The most common approach is still the most reliable: let players choose a difficulty level. What the level changes matters a great deal. The crude method, scaling enemy health and damage, makes harder levels longer and more punishing but not more interesting. Better levers change how the AI plays and how much the player can learn:

- **Perception**: view cone width, detection speed, memory length (Chapter 9).
- **Reaction and accuracy**: how long enemies wait before shooting, how quickly their aim settles, how often they deliberately miss the first shot to warn the player. Many shooters miss on purpose early in an engagement.
- **Tactics**: which behaviours are enabled. On easy, enemies attack one at a time and rarely flank; on hard, they coordinate (Chapter 10).
- **Search budget**: for MCTS or minimax opponents, fewer playouts or a shallower depth (Chapter 11).
- **Economy and handicaps**: in strategy games, resource bonuses at higher levels, disclosed to the player.
- **Assistance**: aim assist, more checkpoints, more resources found, more generous timing windows.

Accessibility options have joined difficulty as a design area in their own right: separate settings for combat challenge, puzzle hints, timing and visual or audio aids, so that a player can tune each to their needs. *The Last of Us Part II* (2020) is widely cited for its long list of such options.

### 13.3 Dynamic difficulty adjustment

**Dynamic difficulty adjustment** (DDA) changes difficulty during play, based on how the player is doing. Hunicke's work on the Hamlet system argued the case for it and its design problems early on (Hunicke 2005). Commercial examples include racing games' "rubber banding", in which opponents speed up when behind and slow down when ahead, and *Resident Evil 4* (2005), which adjusted enemy aggression and item drops behind the scenes according to performance.

A principled DDA system needs two parts: an **estimate of the player's skill** and a **policy** that chooses challenge from it. A neat way to estimate skill borrows from chess ratings. The Elo system (Elo 1978) gives each player and each opponent a rating and predicts the probability of a win from the difference. After each game, each rating moves by an amount proportional to the surprise: winning against the odds moves the rating a lot, winning as expected barely at all. Microsoft's TrueSkill extends the idea with an explicit measure of uncertainty (Herbrich, Minka and Graepel 2006).

In this simulation a player faces 300 encounters, improving steadily with practice. Under fixed difficulty, the encounters stay the same. Under adaptive difficulty, the game updates an Elo-style estimate of the player's skill after each encounter, and picks the difficulty that its estimate says gives a 70 percent chance of winning.

```python
# dda_simulation.py
import math, random

def win_prob(skill, difficulty, scale=200.0):
    """Elo-style logistic: equal skill and difficulty gives a 50 percent chance."""
    return 1.0 / (1.0 + 10 ** ((difficulty - skill) / (scale * 2)))

def play_session(adaptive, seed, encounters=300, target=0.7):
    rng = random.Random(seed)
    true_skill = 1000.0                    # the player gets better with practice
    estimate, difficulty = 1000.0, 1000.0
    wins_by_block = []
    wins = 0
    for i in range(encounters):
        if adaptive:
            # Choose the difficulty that gives the target win chance at our estimate.
            difficulty = estimate - 400 * math.log10(target / (1 - target))
        won = rng.random() < win_prob(true_skill, difficulty)
        wins += won
        # Update the estimate the way Elo does: move toward the surprise.
        expected = win_prob(estimate, difficulty)
        estimate += 40 * (won - expected)
        true_skill += 2.0                  # learning
        if i % 60 == 59:
            wins_by_block.append(wins / 60)
            wins = 0
    return wins_by_block, estimate, true_skill

for adaptive in (False, True):
    rates, est, skill = play_session(adaptive, seed=1)
    label = "adaptive difficulty" if adaptive else "fixed difficulty   "
    print(f"{label} win rate per 60 encounters: " + "  ".join(f"{r:.0%}" for r in rates)
          + f"   (skill estimate {est:.0f}, true {skill:.0f})")
```

Output:

```text
fixed difficulty    win rate per 60 encounters: 63%  68%  92%  90%  90%   (skill estimate 1350, true 1600)
adaptive difficulty win rate per 60 encounters: 72%  75%  78%  68%  78%   (skill estimate 1520, true 1600)
```

With fixed difficulty, the win rate climbs from 63 to about 90 percent as the player improves, and the late game becomes easy. With adaptive difficulty, the win rate stays close to the 70 percent target throughout, because the estimate follows the player's improvement. The estimate lags the true skill a little, since it only learns from outcomes, which is why a target somewhat above 50 percent is wise: players tolerate a game that is slightly too easy better than one that is slightly too hard.

The policy is a design decision. Seventy percent suits a power-fantasy action game; a competitive puzzle game might target 50 percent. The update rate trades responsiveness against stability: too fast, and one lucky win spikes the difficulty; too slow, and the game falls behind a quickly improving player.

### 13.4 Pacing directors

Difficulty is not only about winning and losing. The rhythm of tension and release matters just as much: a game that is always intense becomes exhausting, and one that is never intense is dull. *Left 4 Dead*'s **AI Director** made this explicit (Booth 2009). It estimated each survivor's "emotional intensity" from events such as taking damage and enemies dying nearby, built up enemy populations, let intensity peak, then deliberately held off attacks for a relax period before building again. It also decided where to place enemies and items based on the players' situation, so each playthrough differed.

Here is a director in that spirit. Intensity rises when the player takes damage or kills enemies nearby and decays over time. The director cycles through build-up (spawn often), peak (spawn little, the player is already busy) and relax (spawn nothing until intensity has fallen and a minimum calm time has passed).

```python
# file: director.py
"""A pacing director in the spirit of Left 4 Dead's: track how intense the
experience has been for the player, and cycle build-up, peak and relax."""


class Director:
    BUILD_UP, PEAK, RELAX = "build-up", "peak", "relax"

    def __init__(self, peak_threshold=0.8, relax_seconds=12):
        self.intensity = 0.0
        self.phase = self.BUILD_UP
        self.peak_threshold, self.relax_seconds = peak_threshold, relax_seconds
        self.relax_left = 0.0

    def on_player_event(self, damage=0.0, kills_nearby=0):
        self.intensity = min(1.0, self.intensity + damage / 100 + 0.04 * kills_nearby)

    def update(self, dt):
        self.intensity = max(0.0, self.intensity - 0.03 * dt)   # calm down over time
        if self.phase == self.BUILD_UP and self.intensity >= self.peak_threshold:
            self.phase = self.PEAK
        elif self.phase == self.PEAK and self.intensity < self.peak_threshold - 0.1:
            self.phase, self.relax_left = self.RELAX, self.relax_seconds
        elif self.phase == self.RELAX:
            self.relax_left -= dt
            if self.relax_left <= 0 and self.intensity < 0.3:
                self.phase = self.BUILD_UP

    def spawn_rate(self):
        """Enemies per second the spawner should aim for."""
        return {self.BUILD_UP: 1.0, self.PEAK: 0.3, self.RELAX: 0.0}[self.phase]
```

In this simulation the spawner follows the director's rate, and each enemy that reaches the player is either killed cleanly or deals some damage.

```python
# director_demo.py
import random
from director import Director

rng = random.Random(2)
d = Director()
skill = 0.6                       # chance the player kills an approaching enemy cleanly
pending = 0.0
for t in range(150):
    pending += d.spawn_rate()
    while pending >= 1.0:         # each spawned enemy reaches the player
        pending -= 1.0
        if rng.random() < skill:
            d.on_player_event(kills_nearby=1)
        else:
            d.on_player_event(damage=rng.uniform(5, 15))
    d.update(1.0)
    if t % 6 == 5:
        bar = "#" * round(d.intensity * 20)
        print(f"t={t + 1:3}s  {d.phase:<9} spawn {d.spawn_rate():.2f}/s  intensity {d.intensity:.2f} {bar}")
```

Output:

```text
t=  6s  build-up  spawn 1.00/s  intensity 0.36 #######
t= 12s  build-up  spawn 1.00/s  intensity 0.59 ############
t= 18s  build-up  spawn 1.00/s  intensity 0.65 #############
t= 24s  build-up  spawn 1.00/s  intensity 0.78 ################
t= 30s  peak      spawn 0.30/s  intensity 0.79 ################
t= 36s  peak      spawn 0.30/s  intensity 0.78 ################
t= 42s  peak      spawn 0.30/s  intensity 0.87 #################
t= 48s  peak      spawn 0.30/s  intensity 0.88 ##################
t= 54s  peak      spawn 0.30/s  intensity 0.86 #################
t= 60s  peak      spawn 0.30/s  intensity 0.72 ##############
t= 66s  relax     spawn 0.00/s  intensity 0.58 ############
t= 72s  relax     spawn 0.00/s  intensity 0.40 ########
t= 78s  build-up  spawn 1.00/s  intensity 0.36 #######
t= 84s  build-up  spawn 1.00/s  intensity 0.65 #############
t= 90s  peak      spawn 0.30/s  intensity 0.89 ##################
t= 96s  peak      spawn 0.30/s  intensity 0.75 ###############
t=102s  peak      spawn 0.30/s  intensity 0.72 ##############
t=108s  relax     spawn 0.00/s  intensity 0.54 ###########
t=114s  relax     spawn 0.00/s  intensity 0.36 #######
t=120s  build-up  spawn 1.00/s  intensity 0.30 ######
t=126s  build-up  spawn 1.00/s  intensity 0.60 ############
t=132s  build-up  spawn 1.00/s  intensity 0.77 ###############
t=138s  peak      spawn 0.30/s  intensity 0.78 ################
t=144s  relax     spawn 0.00/s  intensity 0.65 #############
t=150s  relax     spawn 0.00/s  intensity 0.47 #########
```

The output shows three waves in two and a half minutes. Each build-up raises intensity until it crosses the threshold, the director backs off to a trickle during the peak, then holds off entirely while the player recovers. Note that the director never decides whether the player wins; it shapes the experience around the player's own performance. Pacing systems of this kind now appear in many genres, from horror games to open-world encounter systems.

### 13.5 Player modeling

**Player modeling** builds a model of how a player plays, from telemetry: what they spend time on, how they fight, how often they die, whether they explore. Uses include adapting content ("this player loves exploring; place more secrets"), tuning ("a fifth of players die at this ledge; it is too hard"), and personalisation in live games. Richard Bartle's taxonomy of player types for online worlds (Bartle 1996) is a famous early qualitative model; data-driven player modeling is a research field of its own, covered in depth by Yannakakis and Togelius (2018). Drachen, Canossa and Yannakakis (2009) clustered telemetry from *Tomb Raider: Underworld* into a few play styles, an early example on a commercial game.

The basic method is **clustering**: describe each player by a handful of numbers and group similar players. This listing generates synthetic telemetry for 100 players of three hidden kinds, scales each feature so none dominates, and runs k-means clustering to recover the groups without being told them.

```python
# player_clusters.py
import random

FEATURES = ["combat share", "exploration share", "deaths per hour", "puzzle hints"]
rng = random.Random(9)

def player(kind):
    """Synthetic telemetry for three hidden kinds of player."""
    base = {"fighter":  (0.70, 0.15, 6.0, 1.0),
            "explorer": (0.20, 0.65, 2.0, 0.5),
            "struggler": (0.40, 0.30, 14.0, 6.0)}[kind]
    noise = (0.08, 0.08, 2.0, 1.0)
    return [max(0.0, b + rng.gauss(0, n)) for b, n in zip(base, noise)]

kinds = ["fighter"] * 40 + ["explorer"] * 40 + ["struggler"] * 20
data = [player(k) for k in kinds]

# Scale each feature to mean 0, spread 1, so no feature dominates the distances.
means = [sum(col) / len(col) for col in zip(*data)]
spreads = [(sum((v - m) ** 2 for v in col) / len(col)) ** 0.5 for col, m in zip(zip(*data), means)]
scaled = [[(v - m) / s for v, m, s in zip(row, means, spreads)] for row in data]

def kmeans(points, k, seed, iters=20):
    r = random.Random(seed)
    centres = r.sample(points, k)
    for _ in range(iters):
        groups = [[] for _ in range(k)]
        for p in points:
            nearest = min(range(k), key=lambda i: sum((a - b) ** 2 for a, b in zip(p, centres[i])))
            groups[nearest].append(p)
        centres = [[sum(c) / len(g) for c in zip(*g)] if g else centres[i]
                   for i, g in enumerate(groups)]
    labels = [min(range(k), key=lambda i: sum((a - b) ** 2 for a, b in zip(p, centres[i])))
              for p in points]
    return labels

labels = kmeans(scaled, 3, seed=1)
print("cluster  size  " + "  ".join(f"{f:>17}" for f in FEATURES) + "   true kinds")
for c in range(3):
    members = [i for i, l in enumerate(labels) if l == c]
    avg = [sum(data[i][j] for i in members) / len(members) for j in range(4)]
    truth = {k: sum(kinds[i] == k for i in members) for k in ("fighter", "explorer", "struggler")}
    truth = ", ".join(f"{n} {k}" for k, n in truth.items() if n)
    print(f"{c:>7}  {len(members):>4}  " + "  ".join(f"{v:>17.2f}" for v in avg) + f"   {truth}")
```

Output:

```text
cluster  size       combat share  exploration share    deaths per hour       puzzle hints   true kinds
      0    40               0.70               0.15               5.61               1.15   40 fighter
      1    40               0.18               0.64               2.35               0.86   40 explorer
      2    20               0.42               0.29              14.54               5.69   20 struggler
```

The clusters match the hidden kinds exactly: fighters who spend most time in combat, explorers who wander, and strugglers who die often and ask for hints. In real telemetry the groups overlap far more and the features need careful choice, but the pipeline is the same: choose features, scale them, cluster, inspect the clusters and give them meaning, then decide what the game should do for each. The strugglers are the group a designer would worry about first: high deaths and heavy hint use suggest that a difficulty or tutorial problem is about to make them quit.

### 13.6 Adaptation without betrayal

Adapting a game to a player raises questions of trust.

- **Should players know?** Hidden adaptation can feel like magic, but discovered adaptation can feel like a cheat or a condescension: "the game let me win." Many designers prefer transparent options, such as offering an easier setting after repeated deaths, which keeps the player in control.
- **Do not punish skill.** Rubber banding that makes a leading player's lead meaningless, or a director that floods skilled players with enemies, can make improvement feel pointless. Adapt the shape of the challenge rather than erasing the player's advantage.
- **Competitive fairness.** In multiplayer games, adaptation for one player is a handicap against another and must be explicit. Matchmaking, which pairs players of similar estimated skill, is the fair version.
- **Data and monetisation.** Player modeling uses personal data and is subject to privacy law in many places. Models that target spending, especially by people who are young or vulnerable, are widely criticised and regulated in several countries; the same tools that help a struggling player can be used to exploit one. *AI Safety and Governance* in this library discusses fairness and privacy more broadly.

### 13.7 Common mistakes

- **Health sponges.** Scaling health and damage makes hard modes longer, not better. Change behaviour and information instead.
- **Over-reactive adjustment.** Difficulty that swings after every encounter feels random. Smooth the estimate.
- **Adapting the wrong thing.** A player stuck on a puzzle does not need weaker enemies.
- **No relief.** Constant intensity exhausts players. Build relax phases into pacing.
- **Clustering raw features.** Without scaling, the feature with the biggest numbers decides the clusters.

### 13.8 Summary

Difficulty should keep players in the flow channel between frustration and boredom as their skill grows. Difficulty levels work best when they change perception, reaction, tactics and assistance rather than only health and damage. Dynamic difficulty adjustment estimates skill, for example with an Elo-style rating, and chooses challenge to hit a target success rate; in this chapter's simulation it held the win rate near 70 percent while fixed difficulty drifted to 90. Pacing directors cycle build-up, peak and relax around the player's measured intensity. Player modeling clusters telemetry into play styles to guide design and adaptation. Adaptation should respect player agency, never make skill pointless, be explicit in competition and treat player data responsibly.

### 13.9 Exercises

1. Change the adaptive target from 70 to 50 percent and the learning rate from 2.0 to 6.0 skill points per encounter. How well does the estimate keep up? Try update factors of 20 and 80.
2. Add a "tilt" effect to the simulated player: after three losses in a row, their effective skill drops by 100 until they win. How does the adaptive system respond, and is that what you want?
3. Modify the director so that a player whose health is below 25 percent forces a relax phase immediately, and add a health pack spawn at the start of each relax phase.
4. Rerun the clustering with k = 2 and k = 4. Which groups merge or split? Write a short note on how you would choose k for real telemetry.
5. Implement simple matchmaking: given 20 players with Elo ratings, pair them to minimise the total rating difference of pairs, and report the largest difference in any pair.
6. Write a short design note, in about 200 words, arguing for or against hidden dynamic difficulty in a single-player action game of your choice.
## Chapter 14: Machine learning in games

Machine learning lets game characters learn behaviour from experience or examples instead of having it written by hand. Research systems have learned to play Atari games, Go, *StarCraft II*, *Dota 2* and *Gran Turismo* at or beyond the level of the best humans. Yet most shipped game characters in 2026 still run on the hand-built techniques of the earlier chapters. This chapter explains why, builds a reinforcement learning agent and an imitation learner and shows their typical failure, and describes how to use language models for characters safely. The *Reinforcement Learning*, *AI Agents and Autonomous Systems* and *Large Language Models* books in this library go much deeper into each topic.

### 14.1 Where learning helps, and where it does not

Learning has three clear strengths in games. It can find behaviour that is hard to describe, such as driving a car on the limit of grip. It can discover strategies designers did not think of. And it can absorb the style of real players from data. Its weaknesses are just as clear, and they explain its limited use for game characters.

- **Authoring control.** Designers shape a learned policy only indirectly, through rewards, data and training setups. "Make this boss more aggressive in phase two" is a parameter change in a behavior tree and a retraining project for a neural network.
- **Predictability and debugging.** When a learned agent does something odd, there is no branch to inspect. Testing must be statistical.
- **Fun is not the objective.** An agent trained to win will exploit anything, including bugs, and an unbeatable opponent is not entertaining. Making learned agents fun requires extra objectives, constraints or handicaps.
- **Cost and iteration.** Training takes hours to weeks, and every change to the game's rules can invalidate a trained policy. During development, the rules change constantly.
- **Runtime budget.** Neural network inference for dozens of characters must fit in the AI's millisecond budget on every target platform, including consoles and phones.

For these reasons, learning appears in shipped games mostly where its strengths dominate: driving and racing opponents, animation, testing and balancing, player modeling and matchmaking (Chapter 13), and, increasingly, assisted content creation.

### 14.2 Reinforcement learning in one page

In **reinforcement learning** (RL), an agent interacts with an environment over many episodes. At each step it observes a **state**, chooses an **action**, and receives a **reward** and the next state. It learns a **policy**, a rule for choosing actions, that maximises total reward over time. *Reinforcement Learning* in this library covers the theory in full, and Sutton and Barto's textbook (Sutton and Barto 2018) is the standard reference.

The simplest practical algorithm is **tabular Q-learning**. It keeps a table Q(s, a) estimating the total future reward of taking action a in state s and acting well afterwards. After each step, it nudges the entry toward the reward received plus the discounted value of the best action in the next state. To learn, the agent must sometimes try actions it does not yet think are best; the **epsilon-greedy** rule picks a random action with probability epsilon, which starts high and decays as the agent learns.

Our test is a small arena. The agent starts in the top-left corner and must reach the exit in the bottom-right, avoiding two traps and walls, while a guard patrols back and forth along the middle row. Moves sometimes slip in a random direction. The state includes the guard's phase, so the agent can learn to time its crossing.

```python
# file: qlearn.py
"""Tabular Q-learning on a small grid arena: reach the exit, avoid the traps,
while a guard patrols back and forth across the middle row."""
import random

ARENA = ["S....",
         ".#.#.",
         ".....",
         ".#.T.",
         "T...E"]
MOVES = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


class Arena:
    def __init__(self, seed):
        self.rng = random.Random(seed)

    def reset(self):
        self.pos, self.t = (0, 0), 0
        return self.state()

    def guard(self):                       # patrols x = 0..4 on row 2
        cycle = self.t % 8
        return (cycle if cycle < 5 else 8 - cycle, 2)

    def state(self):
        return (self.pos, self.t % 8)      # where I am, and the guard's phase

    def step(self, action):
        dx, dy = MOVES[action]
        if self.rng.random() < 0.1:        # sometimes slip in a random direction
            dx, dy = self.rng.choice(list(MOVES.values()))
        x, y = self.pos[0] + dx, self.pos[1] + dy
        if 0 <= x < 5 and 0 <= y < 5 and ARENA[y][x] != "#":
            self.pos = (x, y)
        self.t += 1
        tile = ARENA[self.pos[1]][self.pos[0]]
        if self.pos == self.guard():
            return self.state(), -10.0, True, "caught"
        if tile == "T":
            return self.state(), -10.0, True, "trap"
        if tile == "E":
            return self.state(), 10.0, True, "escaped"
        if self.t >= 40:
            return self.state(), -1.0, True, "timeout"
        return self.state(), -0.1, False, None


def train(episodes, seed=0, alpha=0.2, gamma=0.95, eps_start=1.0, eps_end=0.05):
    rng = random.Random(seed)
    env = Arena(seed)
    q = {}
    outcomes = []
    for ep in range(episodes):
        eps = eps_start + (eps_end - eps_start) * min(1.0, ep / (0.7 * episodes))
        s, done = env.reset(), False
        while not done:
            if rng.random() < eps:
                a = rng.choice(list(MOVES))
            else:
                a = max(MOVES, key=lambda m: q.get((s, m), 0.0))
            s2, r, done, outcome = env.step(a)
            best_next = 0.0 if done else max(q.get((s2, m), 0.0) for m in MOVES)
            old = q.get((s, a), 0.0)
            q[(s, a)] = old + alpha * (r + gamma * best_next - old)
            s = s2
        outcomes.append(outcome)
    return q, outcomes


def evaluate(policy, episodes=500, seed=99):
    env = Arena(seed)
    counts = {"escaped": 0, "caught": 0, "trap": 0, "timeout": 0}
    for _ in range(episodes):
        s, done = env.reset(), False
        while not done:
            s, _, done, outcome = env.step(policy(s))
        counts[outcome] += 1
    return counts
```

This listing trains for 6,000 episodes, reports the escape rate in blocks of 1,500, and then compares the learned policy with random moves.

```python
# qlearning_demo.py
import random
from qlearn import train, evaluate, MOVES

q, outcomes = train(6000, seed=1)
for start in range(0, 6000, 1500):
    block = outcomes[start:start + 1500]
    print(f"training episodes {start:>4}-{start + 1499}: escaped {block.count('escaped') / len(block):.0%}")

rng = random.Random(3)
learned = lambda s: max(MOVES, key=lambda m: q.get((s, m), 0.0))
randomly = lambda s: rng.choice(list(MOVES))
print("random policy :", evaluate(randomly))
print("learned policy:", evaluate(learned))
print(f"table size: {len(q)} state-action values")
```

Output:

```text
training episodes    0-1499: escaped 10%
training episodes 1500-2999: escaped 50%
training episodes 3000-4499: escaped 84%
training episodes 4500-5999: escaped 92%
random policy : {'escaped': 9, 'caught': 252, 'trap': 133, 'timeout': 106}
learned policy: {'escaped': 468, 'caught': 7, 'trap': 25, 'timeout': 0}
table size: 567 state-action values
```

At first the agent escapes one episode in ten, about as often as a random walk. By the end of training it escapes over 90 percent of the time, and the final policy, evaluated without exploration on fresh episodes, escapes 468 times out of 500 against 9 for a random policy. Nobody told it to wait for the guard to pass; it learned that from reward alone. The residual failures come mostly from slips, which no policy can fully avoid.

This toy hides the difficulty of real problems. Our table has 567 entries; a real game's state, including positions, health, enemies and items, is far too large for a table. Deep RL replaces the table with a neural network, as DeepMind's DQN did for Atari games (Mnih et al. 2015), and adds many techniques for stability. Training complex behaviour then takes millions of episodes, which is why game RL relies on fast, headless simulation running in parallel. Unity's ML-Agents toolkit (Juliani et al. 2018) exists to make that possible for games built in Unity, and Gymnasium provides a standard interface for RL environments in Python.

### 14.3 Superhuman agents and what they cost

The landmark game-playing systems show both the power and the price of learning.

| System | Game | Year | Method | Scale of training |
| --- | --- | --- | --- | --- |
| DQN (Mnih et al. 2015) | 49 Atari games | 2015 | Deep Q-learning from pixels | About 50 million frames per game |
| AlphaGo (Silver et al. 2016) | Go | 2016 | Supervised learning, self-play RL, MCTS | Weeks on large GPU clusters |
| OpenAI Five (Berner et al. 2019) | *Dota 2* | 2019 | Self-play RL (PPO) | About 10 months, up to about 1,500 GPUs |
| AlphaStar (Vinyals et al. 2019) | *StarCraft II* | 2019 | Imitation then multi-agent self-play RL | 44 days per agent league on TPUs |
| GT Sophy (Wurman et al. 2022) | *Gran Turismo Sport* | 2022 | Deep RL with racing etiquette rewards | Many simulated cars in parallel |

GT Sophy is the most relevant to game developers, because Sony made it available to players in *Gran Turismo 7* from 2023 as an opponent to race against. Its developers had to reward sportsmanlike driving, not only speed, because an agent rewarded only for winning learned to push rivals off the track. That is the general lesson: in games, the reward is a design document.

### 14.4 Imitation learning and its trap

Instead of learning from reward, an agent can learn from **demonstrations**, such as recordings of human play. The simplest form, **behavioural cloning**, treats each recorded (situation, action) pair as a labelled example and trains a classifier to predict the action from the situation. Microsoft's *Forza* series used learned "Drivatars" built from players' own driving data, an early commercial example of learning a player's style.

Behavioural cloning has a well-known weakness: it only learns about situations in the demonstrations. When the agent meets a situation unlike any it has seen, it guesses, and small errors take it further from familiar ground, where its errors grow. This is called **distribution shift**, and it was formalised by Ross, Gordon and Bagnell, whose DAgger algorithm addresses it by collecting corrective demonstrations in the states the learner actually visits (Ross et al. 2011).

This listing demonstrates the problem. A hand-written policy stands in for a human expert. Demonstrations are recorded from ordinary play, in which the player is rarely badly hurt, and a nearest-neighbour classifier learns from them.

```python
# cloning_shift.py
import random

def expert(health, ammo, dist):
    """A hand-written policy standing in for a human demonstrator."""
    if health < 30:
        return "retreat" if dist < 15 else "heal"
    if ammo == 0:
        return "reload"
    return "attack" if dist < 25 else "advance"

def situation(rng, hurt_bias):
    health = rng.uniform(0, 100) if rng.random() < hurt_bias else rng.uniform(50, 100)
    return (health, rng.randint(0, 10), rng.uniform(0, 40))

def knn(train, query, k=5):
    def d(a, b):   # scale each feature by its range
        return ((a[0] - b[0]) / 100) ** 2 + ((a[1] - b[1]) / 10) ** 2 + ((a[2] - b[2]) / 40) ** 2
    nearest = sorted(train, key=lambda ex: d(ex[0], query))[:k]
    votes = {}
    for _, label in nearest:
        votes[label] = votes.get(label, 0) + 1
    return max(votes, key=votes.get)

rng = random.Random(6)
# Demonstrations come from ordinary play, where the player is rarely badly hurt.
demos = [(s, expert(*s)) for s in (situation(rng, hurt_bias=0.05) for _ in range(400))]
print("demonstrations with health below 30:", sum(1 for s, _ in demos if s[0] < 30), "of", len(demos))

for label, bias in [("situations like the demonstrations", 0.05),
                    ("a hard level where players are often hurt", 0.8)]:
    tests = [situation(rng, hurt_bias=bias) for _ in range(300)]
    agree = sum(knn(demos, s) == expert(*s) for s in tests) / len(tests)
    hurt = [s for s in tests if s[0] < 30]
    hurt_agree = sum(knn(demos, s) == expert(*s) for s in hurt) / max(1, len(hurt))
    print(f"{label}: matches the expert {agree:.0%} overall, {hurt_agree:.0%} when badly hurt")
```

Output:

```text
demonstrations with health below 30: 5 of 400
situations like the demonstrations: matches the expert 94% overall, 17% when badly hurt
a hard level where players are often hurt: matches the expert 72% overall, 14% when badly hurt
```

On situations like the demonstrations, the clone matches the expert 94 percent of the time, which looks excellent. But only five of the 400 demonstrations involved low health, and in those situations it matches the expert less than one time in five, so in the moments that matter most, it behaves wrongly. On a hard level where players are often hurt, overall agreement drops to 72 percent. Any learned behaviour must be tested on the situations it will meet in play, not only on data like its training set.

### 14.5 Language models for characters

Since 2023, large language models (LLMs) have made open-ended conversation with characters possible. A model given a character description, knowledge of the world and the conversation so far can produce replies in character. Research prototypes went further: Park et al.'s generative agents gave 25 characters memories, reflection and planning in a small town and showed believable social behaviour, such as spreading invitations to a party (Park et al. 2023). Platform vendors and middleware companies, such as Nvidia with its ACE tools announced in 2023, have built tools for voiced, model-driven characters, and a growing number of games use LLMs for parts of their dialogue or for player-directed characters.

LLMs are also unreliable in ways that matter for games. They can **invent facts** about the game world, promise items that do not exist, break character, be steered by players into saying things the studio does not want ("prompt injection" and jailbreaking), cost money or computation per line, and add latency to conversations. They cannot be tested exhaustively, because their output space is unbounded. *Large Language Models* in this library explains why these failures happen.

The engineering response is to treat the model as one untrusted component inside a system that the game controls:

1. **Ground it.** Give the model only the facts the character knows, and instruct it to use only those.
2. **Constrain the output.** Require a strict format, such as JSON with a line of speech and an action chosen from a fixed list, so the game can parse it.
3. **Validate against game state.** Check every action and item against what is actually possible. The model may only *propose*; the game decides.
4. **Retry or fall back.** On invalid output, ask once more with the problem stated, then use a hand-written fallback line.
5. **Moderate.** Filter both player input and model output with the platform's safety tools and the game's content rules, and log for review.

```python
# file: npc_dialogue.py
"""Wrapping a language model for an NPC: grounding, a strict output format,
validation against game state, and a safe fallback. The model itself is passed
in as a function, so any provider (or a test stub) can be used."""
import json

ALLOWED_ACTIONS = {"none", "give_item", "mark_map", "refuse", "end_conversation"}


def build_prompt(npc, world, player_line):
    facts = "\n".join(f"- {f}" for f in npc["facts"])
    stock = ", ".join(npc["inventory"]) or "nothing"
    return (
        f"You are {npc['name']}, {npc['role']}. Personality: {npc['personality']}.\n"
        f"Only state things found in these facts:\n{facts}\n"
        f"You can give only these items: {stock}. The player has {world['gold']} gold.\n"
        'Reply with JSON only: {"say": "<one or two sentences>", '
        '"action": "none|give_item|mark_map|refuse|end_conversation", "item": "<item or empty>"}\n'
        f"Player: {player_line}"
    )


def validate(raw, npc):
    """Return (reply, problems). Never trust model output without checking it."""
    problems = []
    try:
        reply = json.loads(raw)
    except json.JSONDecodeError:
        return None, ["not valid JSON"]
    if not isinstance(reply, dict) or not isinstance(reply.get("say"), str):
        return None, ["missing 'say' text"]
    if reply.get("action") not in ALLOWED_ACTIONS:
        problems.append(f"unknown action {reply.get('action')!r}")
    if reply.get("action") == "give_item" and reply.get("item") not in npc["inventory"]:
        problems.append(f"cannot give {reply.get('item')!r}: not in inventory")
    if len(reply["say"]) > 240:
        problems.append("line too long for a speech bubble")
    return reply, problems


def npc_turn(model, npc, world, player_line, retries=1):
    prompt = build_prompt(npc, world, player_line)
    for attempt in range(retries + 1):
        reply, problems = validate(model(prompt, attempt), npc)
        if reply is not None and not problems:
            return reply, "model"
        prompt += f"\nYour last reply was rejected ({'; '.join(problems)}). Try again."
    return {"say": npc["fallback"], "action": "none", "item": ""}, "fallback"
```

The model is passed in as a function, so the wrapper works with any provider. This test uses a stub that returns canned outputs, which is also how such systems should be unit-tested: the game logic must handle every kind of bad output deterministically.

```python
# npc_wrapper_test.py
from npc_dialogue import npc_turn

npc = {"name": "Maren", "role": "the blacksmith of Oakvale", "personality": "gruff but fair",
       "facts": ["Wolves have been seen near the north road.", "The mine closed last winter."],
       "inventory": ["iron sword", "map of the north road"],
       "fallback": "Hmph. Ask me something useful."}
world = {"gold": 12}

def stub_model(replies):
    """Stands in for a real language model: returns canned outputs in order."""
    def model(prompt, attempt):
        return replies.pop(0)
    return model

cases = {
    "a well-formed reply": [
        '{"say": "Wolves on the north road. Take this map and stay off it after dark.", '
        '"action": "give_item", "item": "map of the north road"}'],
    "an invented item, then a fix": [
        '{"say": "Here, a dragon-slaying axe!", "action": "give_item", "item": "dragon axe"}',
        '{"say": "I have a sword, nothing fancier.", "action": "none", "item": ""}'],
    "broken output twice": ["Sure! Here is my reply:", '{"action": "dance"}'],
}
for label, replies in cases.items():
    reply, source = npc_turn(stub_model(replies), npc, world, "Any work for an adventurer?")
    print(f"{label:<30} [{source}] {reply['say']}  (action: {reply['action']})")
```

Output:

```text
a well-formed reply            [model] Wolves on the north road. Take this map and stay off it after dark.  (action: give_item)
an invented item, then a fix   [model] I have a sword, nothing fancier.  (action: none)
broken output twice            [fallback] Hmph. Ask me something useful.  (action: none)
```

In the first case the model's reply is valid, and the game gives the map. In the second, the model invents a "dragon axe" that the blacksmith does not have; validation rejects it, the retry produces an honest reply, and no item changes hands. In the third, both attempts are unusable, and the player hears the fallback line. At no point could the model change the game state on its own authority.

Designing with LLM characters also changes the design question. Free conversation is only interesting if it can affect the game, but every effect must go through validated actions. A practical pattern is to let the model handle wording and reaction freely while keeping quests, rewards and story progression in authored systems that the model can only trigger through the action list.

### 14.6 Other uses of learning in game development

Some of the most productive uses of machine learning in games are not about characters at all.

- **Automated testing.** Agents trained or scripted to explore levels find stuck spots, unreachable areas and crashes far faster than human testers, and RL agents probe balance by searching for dominant strategies.
- **Animation.** Data-driven animation, from motion matching to learned motion models (Holden et al. 2020), produces fluid movement from motion capture, and is widely used for character locomotion.
- **Content assistance.** Generative models propose textures, variations, names and dialogue drafts for artists and writers to curate. Studios' policies on generated content and on the rights to training data vary and are evolving.
- **Telemetry analysis.** Player modeling, churn prediction and cheat detection (Chapter 13).
- **Upscaling and rendering.** Neural upscaling is now standard on many platforms, outside AI in this book's sense but part of the same toolbox.

### 14.7 Common mistakes

- **Training to win when you need fun.** Shape the reward and constrain the agent, or it will exploit everything.
- **Trusting average accuracy.** A learned policy can be excellent on average and wrong in the rare situations that matter.
- **Letting a model change game state.** Language model outputs are proposals; validate every action against the rules.
- **Training before the rules settle.** Learned behaviour is expensive to redo when mechanics change.
- **Forgetting the runtime budget.** A model that runs well on a development PC may not fit the frame budget on a console or phone.

### 14.8 Summary

Machine learning can produce behaviour that is hard to describe and strategies designers did not imagine, but it is hard to author, predict and debug, optimises its objective rather than fun, and is expensive to retrain. Q-learning learns action values from reward and learned to cross this chapter's arena past a patrolling guard in about 92 percent of episodes; deep RL scales the idea at great cost, as AlphaStar, OpenAI Five and GT Sophy showed. Behavioural cloning learns from demonstrations but fails on situations its data does not cover. Language models enable open conversation but must be grounded, constrained to a strict format, validated against game state and backed by fallbacks. Learning is used most in shipped games for racing opponents, animation, testing, player modeling and content assistance.

### 14.9 Exercises

1. Change the slip probability in the arena from 0.1 to 0.3 and retrain. How does the final success rate change, and does the agent's route change? (Hint: compare which squares the learned policy visits.)
2. Remove the guard's phase from the state (use only the position) and retrain. Why does performance fall?
3. Give the arena a coin worth +3 at (2, 0) that disappears when collected. What must you add to the state for Q-learning to handle it?
4. In the cloning listing, add 50 demonstrations drawn only from situations with health below 30, as DAgger would collect, and measure agreement when badly hurt again.
5. Extend `validate` to reject any line of speech that mentions a place not in a list of known place names, and add a test case for it.
6. Write a one-page design for an LLM-driven merchant in a fantasy game: what the model may do, what it may never do, the action list, the facts it receives, and how you would test it before release.
## Chapter 15: Testing and debugging game AI

AI bugs are unusual bugs. The code rarely crashes; instead a guard walks into a wall, a squad freezes, or an enemy is unbeatable on one map and harmless on another. Behaviour emerges from many systems interacting over time, often with randomness, so a problem seen once may not appear again for an hour. This chapter covers the practices that make AI testable and debuggable: determinism, unit and property tests, statistical tests over many runs, visual and textual debugging tools, logging and replays, and performance budgets.

### 15.1 Make it reproducible first

The most important property of AI code, for debugging, is that the same inputs produce the same behaviour. Without that, a bug report says "sometimes the guard gets stuck" and nobody can investigate it. With it, the report includes a seed and an input recording, and anyone can watch the bug happen.

- **Own your randomness.** Every system uses its own seeded random number generator, as every listing in this book does, and the seeds are recorded.
- **Fix the time step.** Simulation advances in fixed increments, independent of frame rate. *Game Programming Fundamentals* explains how.
- **Avoid hidden order dependence.** Iterating over unordered collections, or updating agents in place while others read their state, makes results depend on details that change between runs and machines. Chapter 2 showed computing all steering forces before applying any.
- **Record inputs.** If the simulation is deterministic, recording the player's inputs and the seed is enough to replay an entire session exactly. Many games use this both for debugging and for features such as replays and kill cams.

Determinism across different machines, compilers and platforms is harder, because floating-point results can differ, and games that need it, such as lockstep networked strategy games, take extra care. Determinism on one machine is achievable for almost any game and repays the effort many times over.

### 15.2 Unit tests and property tests

AI code contains plenty of ordinary logic that ordinary tests cover well: a selector picks the first success, an interrupted action is halted, a path never steps through a wall. **Unit tests** check these specific behaviours. **Property tests** check rules that must hold for every input, by generating many random inputs. For pathfinding, a powerful property is that A\* with an admissible heuristic must find paths exactly as cheap as Dijkstra's algorithm, on any map. That one test, run on 200 random maps, catches most heuristic and bookkeeping bugs. *Clean Code and Software Design* and *Git, the Command Line and Developer Tools* cover test frameworks such as pytest; this listing uses a tiny runner so it needs nothing installed.

```python
# ai_tests.py
# Unit tests and property tests for the pathfinding and behavior tree code.
import random
from grid import Grid, octile
from astar import astar, zero
from bt import Status, Selector, Sequence, Condition, Action

def test_astar_matches_dijkstra_on_random_maps():
    rng = random.Random(42)
    for trial in range(200):
        rows = ["".join("#" if rng.random() < 0.25 else "." for _ in range(12)) for _ in range(8)]
        grid = Grid("\n".join(rows))
        open_cells = [(x, y) for y in range(8) for x in range(12) if grid.passable((x, y))]
        a, b = rng.sample(open_cells, 2)
        p1, c1, _ = astar(a, b, grid.neighbours, grid.cost, octile)
        p2, c2, _ = astar(a, b, grid.neighbours, grid.cost, zero)
        assert (p1 == []) == (p2 == []), "reachability must agree"
        assert abs(c1 - c2) < 1e-9 or p1 == [], f"trial {trial}: {c1} != {c2}"
        for u, v in zip(p1, p1[1:]):          # every step must be a legal move
            assert v in set(grid.neighbours(u)), f"illegal step {u}->{v}"

def test_selector_falls_through_to_first_success():
    log = []
    tree = Selector("root", [
        Condition("no", lambda bb: False),
        Action("yes", lambda bb: log.append("yes") or Status.SUCCESS),
        Action("never", lambda bb: log.append("never") or Status.SUCCESS),
    ])
    assert tree.tick({}) is Status.SUCCESS
    assert log == ["yes"]

def test_interrupted_action_is_halted():
    halted = []
    bb = {"danger": False}
    tree = Selector("root", [
        Sequence("flee", [Condition("danger", lambda b: b["danger"]),
                          Action("run", lambda b: Status.RUNNING)]),
        Action("work", lambda b: Status.RUNNING, on_halt=lambda b: halted.append("work")),
    ])
    tree.tick(bb)
    bb["danger"] = True
    tree.tick(bb)
    assert halted == ["work"], halted

def test_unreachable_goal_returns_empty_path():
    grid = Grid("S.#.\n..#G\n..#.")
    path, cost, _ = astar(grid.start, grid.goal, grid.neighbours, grid.cost, octile)
    assert path == [] and cost == float("inf")

tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
failures = 0
for t in tests:
    try:
        t()
        print(f"PASS  {t.__name__}")
    except AssertionError as e:
        failures += 1
        print(f"FAIL  {t.__name__}: {e}")
print(f"{len(tests) - failures} of {len(tests)} tests passed")
```

Output:

```text
PASS  test_astar_matches_dijkstra_on_random_maps
PASS  test_interrupted_action_is_halted
PASS  test_selector_falls_through_to_first_success
PASS  test_unreachable_goal_returns_empty_path
4 of 4 tests passed
```

Notice what the tests check. The property test checks three things on every random map: both searches agree on whether a path exists, their costs agree, and every step of the A\* path is a legal move. The behavior tree tests pin down exactly the subtle behaviour Chapter 6 had to get right: falling through to the first success, and halting a running action when a higher priority takes over. Tests like these are cheap to write while the code is fresh and catch regressions for the rest of the project.

### 15.3 Scenario tests

A **scenario test** sets up a specific situation, runs the AI for a while and checks the outcome: "a guard who hears a noise behind a wall investigates within five seconds", "a squad under fire reaches cover within three seconds", "a soldier with no ammunition reloads before attacking". The utility table in Chapter 7 and the guard timeline in Chapter 5 are scenario tests in disguise. Scenario tests belong in the build: when a designer retunes a curve, the scenarios show whether the important behaviours survived. They are also the way to pin down a bug once found: write the scenario that reproduces it, fix it, and keep the scenario forever.

### 15.4 Statistical tests

Many AI properties are statistical. No single run proves that a difficulty setting gives a 70 percent win rate, that a generator produces connected levels, or that an enemy is beatable. These need **statistical tests**: run many seeds, compute summary numbers, and check them against agreed ranges. This listing runs the cave generator from Chapter 12 for 200 seeds and checks three numbers a level designer cares about.

```python
# generator_stats.py
# A statistical regression test: run the cave generator over many seeds and
# check that the numbers designers care about stay inside agreed ranges.
from pcg import cave, regions

stats = []
for seed in range(200):
    wall = cave(50, 16, seed=seed)
    areas = regions(wall)
    total_open = sum(len(a) for a in areas)
    stats.append((len(areas), len(areas[0]) / total_open, total_open / (50 * 16)))

def summary(values):
    values = sorted(values)
    return values[0], values[len(values) // 2], values[-1]

checks = {
    "separate regions":          (summary([s[0] for s in stats]), (1, 12)),
    "share in largest region":   (summary([s[1] for s in stats]), (0.60, 1.00)),
    "open fraction of map":      (summary([s[2] for s in stats]), (0.25, 0.65)),
}
for name, ((lo, mid, hi), (allowed_lo, allowed_hi)) in checks.items():
    ok = allowed_lo <= lo and hi <= allowed_hi
    print(f"{name:<24} min {lo:6.2f}  median {mid:6.2f}  max {hi:6.2f}   "
          f"allowed {allowed_lo}-{allowed_hi}  {'PASS' if ok else 'FAIL'}")
worst = min(range(200), key=lambda i: stats[i][1])
print(f"worst seed for connectivity: {worst} (largest region holds {stats[worst][1]:.0%} of the open space)")
```

Output:

```text
separate regions         min   1.00  median   2.00  max   7.00   allowed 1-12  PASS
share in largest region  min   0.33  median   0.82  max   1.00   allowed 0.6-1.0  FAIL
open fraction of map     min   0.24  median   0.44  max   0.59   allowed 0.25-0.65  FAIL
worst seed for connectivity: 174 (largest region holds 33% of the open space)
```

Two checks fail, and that is the test doing its job. One sample in Chapter 12 looked fine, but over 200 seeds the worst cave keeps only a third of its open space in the main region, and some caves are too closed. Either the post-processing must fix such seeds (by joining regions, as Exercise 12.3 suggests) or the generator should reject and regenerate them. The worst seed is reported so a developer can look at it directly. This kind of test catches problems that inspecting a few outputs by eye never will, and running it on every change catches regressions as a generator evolves.

The same approach tests learned and adaptive systems: train or run with several seeds, measure success rates with confidence intervals, and fail the build if they leave the expected range.

### 15.5 Seeing what the AI is thinking

The best AI debugging tool is a view of the AI's internal state, live, in the running game. Studios invest heavily in these, and engine tools such as Unreal Engine's Gameplay Debugger and Visual Logger exist for this reason. Useful views include:

- the current state, behavior tree path or chosen utility action, with the scores of the alternatives;
- the path and its waypoints, the navigation mesh, and the corridor being followed;
- perception: view cones, lines of sight that succeeded and failed, heard sounds, the last known position;
- steering forces as arrows, colour-coded by behaviour;
- influence maps as heat maps, and the cover points considered with their scores.

The text equivalent for behavior trees is shown below: it records what every node returned on the last tick and prints the tree with those results, so you can see exactly which branch is running and why the others failed.

```python
# file: bt_debug.py
"""Record what every node of a behavior tree returned on the last tick and
print the tree with those results: a text version of a tree debugger."""
from bt import Composite, Inverter, Cooldown, Status

MARK = {Status.SUCCESS: "ok", Status.FAILURE: "fail", Status.RUNNING: "RUN"}


def instrument(node, record):
    """Wrap node.tick so each call stores its result in record[node]."""
    original = node.tick
    def traced(bb, _orig=original, _node=node):
        result = _orig(bb)
        record[_node] = result
        return result
    node.tick = traced
    for child in children(node):
        instrument(child, record)


def children(node):
    if isinstance(node, Composite):
        return node.children
    if isinstance(node, (Inverter, Cooldown)):
        return [node.child]
    return []


def render(node, record, prefix="", last=True, top=True):
    status = record.get(node)
    tag = f"[{MARK[status]}]" if status else "[ - ]"
    branch = "" if top else ("└── " if last else "├── ")
    lines = [f"{prefix}{branch}{tag:<6} {type(node).__name__} {node.name}"]
    kids = children(node)
    for i, child in enumerate(kids):
        extension = "" if top else ("    " if last else "│   ")
        lines += render(child, record, prefix + extension, i == len(kids) - 1, False)
    return lines
```

Here it is applied to a small soldier tree for two ticks with different blackboards.

```python
# tree_debugger_demo.py
from bt import Status, Selector, Sequence, Condition, Action
from bt_debug import instrument, render

tree = Selector("root", [
    Sequence("flee when hurt", [Condition("health < 30", lambda bb: bb["health"] < 30),
                                Action("run to safety", lambda bb: Status.RUNNING)]),
    Sequence("fight", [Condition("sees enemy", lambda bb: bb["sees_enemy"]),
                       Action("shoot", lambda bb: Status.SUCCESS)]),
    Action("patrol", lambda bb: Status.RUNNING),
])
record = {}
instrument(tree, record)
for bb in ({"health": 80, "sees_enemy": False}, {"health": 20, "sees_enemy": True}):
    record.clear()
    print(f"tick with health={bb['health']}, sees_enemy={bb['sees_enemy']}:")
    tree.tick(bb)
    print("\n".join(render(tree, record)))
```

Output:

```text
tick with health=80, sees_enemy=False:
[RUN]  Selector root
├── [fail] Sequence flee when hurt
│   ├── [fail] Condition health < 30
│   └── [ - ]  Action run to safety
├── [fail] Sequence fight
│   ├── [fail] Condition sees enemy
│   └── [ - ]  Action shoot
└── [RUN]  Action patrol
tick with health=20, sees_enemy=True:
[RUN]  Selector root
├── [RUN]  Sequence flee when hurt
│   ├── [ok]   Condition health < 30
│   └── [RUN]  Action run to safety
├── [ - ]  Sequence fight
│   ├── [ - ]  Condition sees enemy
│   └── [ - ]  Action shoot
└── [ - ]  Action patrol
```

In the first tick, both higher-priority branches failed at their first condition, so the soldier patrols. In the second, the flee branch's condition succeeded, its action is running, and the lower branches were never evaluated at all, marked with a dash. A designer who asks "why didn't it shoot? it could see the enemy" gets an immediate answer: shooting was never considered, because fleeing had priority.

### 15.6 Logging, tracing and replays

Visual debugging shows the present; logs show the past. A **decision log** records, per agent, each decision with a reason, as the Chapter 5 state machine did ("chase -> search (lost sight)"). Good logs are structured, so they can be filtered by agent, system and time; tagged with the frame number and seed; and cheap enough to leave on in development builds.

Combined with deterministic replays, logs make it possible to answer questions after the fact. A tester reports "at 14:03 the squad stopped moving". The developer loads the recording, jumps to that frame, and inspects every agent's state and log. Many studios also record AI state into a timeline that can be scrubbed backwards, which turns "what happened?" into "watch it happen".

### 15.7 Performance and budgets

AI code must fit its share of the frame. Three practices keep it there.

1. **Measure per system and per agent.** Use the engine's profiler, or Python's `cProfile` while prototyping, to see where time goes: pathfinding, perception raycasts, utility scoring, planning. Measure in the worst realistic case, such as the largest battle, not the average.
2. **Count work, not only time.** Node expansions per path, raycasts per frame and considerations scored per decision are stable, machine-independent measures that can be checked automatically in tests, unlike wall-clock times. The listings in Chapters 3 and 4 report expansions for this reason.
3. **Set budgets and enforce them.** Give each system a budget per frame, such as pathfinding 0.5 milliseconds or perception 40 raycasts, and make the systems respect it with time slicing (Chapter 4) and staggering (Chapter 9). Log and alert when a budget is exceeded.

### 15.8 A debugging checklist

When an AI misbehaves, these questions, in this order, find most bugs quickly.

1. **Can I reproduce it?** Get the seed, the inputs and the build. If not, add logging and wait for it.
2. **What did the agent know?** Check perception and memory. Many "dumb AI" bugs are perception bugs: the agent never saw the player, or remembered the wrong place.
3. **What did it decide, and why?** Check the state, tree path or scores at the moment it went wrong.
4. **Could it do what it decided?** Check the path, the navmesh, the reachability of the target. Many "stuck" bugs are missing navmesh connections.
5. **Did movement carry it out?** Check steering forces and blending. An agent that decided correctly may still be pushed into a wall by a strong avoidance force.
6. **Is it a design issue, not a code issue?** Sometimes the AI did exactly what its rules say and the rules are wrong. That is a tuning conversation with a designer.

### 15.9 Common mistakes

- **Non-deterministic simulations.** Without reproducibility, rare bugs cannot be fixed.
- **Testing one seed.** Generators and learned systems must be tested statistically.
- **No in-game AI visualisation.** Debugging behaviour from code alone is slow guesswork.
- **Logs without reasons.** "Changed state" tells you nothing; "changed state because the target moved out of range" tells you where to look.
- **Profiling the average case.** AI cost spikes in the worst moments: the big fight, the crowded square. Measure those.

### 15.10 Summary

AI bugs are behaviour bugs that emerge over time, so reproducibility comes first: own seeded random generators, fixed time steps, no hidden order dependence and recorded inputs. Unit tests pin down specific logic, property tests check rules over many random inputs, scenario tests check important behaviours in set-up situations, and statistical tests check distributions over many seeds; in this chapter, a statistical test found cave seeds that a single sample hid. Live visualisation, tree debuggers, structured decision logs and deterministic replays show what the AI knew and decided. Performance is managed by measuring per system in the worst case, counting work, and enforcing per-frame budgets.

### 15.11 Exercises

1. Add a property test for the funnel algorithm: on random corridors built from rectangles, the path's length must never exceed the length of the path through portal midpoints, and every path segment must stay inside the corridor polygons.
2. Write a scenario test for the Chapter 9 awareness model: a player visible at strength 0.5 for two seconds must make the guard at least suspicious, and a player never visible must leave it unaware.
3. Fix the cave generator so that `generator_stats.py` passes: join or remove small regions, and reject seeds whose open fraction falls outside the range. Then rerun the test.
4. Extend `bt_debug.py` so that it also prints, for each tick, the blackboard keys that any node read. (Hint: wrap the blackboard in a dictionary subclass that records accessed keys.)
5. Use `cProfile` to profile `flow_field_demo.py` from Chapter 4 and identify the function that takes most time. Propose an optimisation and measure it.
6. Design a decision-log format for a squad of four soldiers: list the fields, write three example entries, and describe how you would filter it to answer "why did Ben stop advancing at 14:03?".
## Appendix A: Solutions to exercises

These solutions explain the reasoning and give the key code. Where an exercise asks you to run an experiment, the solution describes what you should see and why; your exact numbers may differ if you change seeds. Complete programs are given for a selection of exercises, and they were run like every other listing.

### Chapter 1

**1.** Example, the guards in a stealth game. Movement: navmesh paths between patrol points, steering with arrive at each point. Decision-making: a state machine or behavior tree with patrol, investigate, search and combat. Strategy: an alert system shared by all guards in an area, which raises everyone's alert level after a body is found. Many single-player games have only a light strategy layer of this kind.
**2.** A limited view cone, so the player can sneak behind; a suspicion meter, so being glimpsed gives time to react; and giving up the search after a while, so hiding is rewarded. Each turns a guard's weakness into a tool the player can use.
**3.** Deciding every frame costs 200 × 0.05 = 10 milliseconds, five times the budget, so no. Movement for all 200 costs 0.8 milliseconds per frame. That leaves 1.2 milliseconds, enough for 24 decisions per frame. If each villager decides every 10 frames (six times a second), that is 20 decisions per frame, which fits. Stagger them so that villager i decides on frames where frame number mod 10 equals i mod 10.
**4.** The game's state is the truth: the player is crouched behind crate 12. The guard's knowledge model says the player was last seen running toward the crates nine seconds ago. The guard should search near the crates, not walk straight to crate 12.
**5.** Smarter in what situation, against which player skill, and in what way should players notice it (flanking, using cover, communicating)? What should the player be able to do to beat them? Which current behaviour looks dumb, and can you show me a recording?

### Chapter 2

**1.** Add `max_turn_rate` and, in `update`, rotate the heading toward the velocity's direction by at most `max_turn_rate * dt` using the angle between them (from `atan2` of the cross and dot products). With a very low turn rate, arrive overshoots and circles the target, because the agent cannot point at the target quickly enough to brake along the right line; the fix is to slow down before turning, for example by scaling the desired speed by how well the heading matches the desired direction.
**2.** Predict both agents' future positions with the same look-ahead (the time to reach the current midpoint at full speed), take the midpoint of the predictions, and return `arrive(agent, midpoint)`.
**3.** A solution:

```python
# path_following_solution.py
# Solution 2.3: path following with arrive on the last waypoint.
from vec import Vec2
from steering import Agent, seek, arrive

def follow(agent, waypoints, state, switch_radius=0.8):
    i = state["index"]
    if i < len(waypoints) - 1 and agent.pos.dist(waypoints[i]) < switch_radius:
        state["index"] = i = i + 1
    return arrive(agent, waypoints[i]) if i == len(waypoints) - 1 else seek(agent, waypoints[i])

square = [Vec2(5, 0), Vec2(5, 5), Vec2(0, 5), Vec2(0, 0)]
agent, state = Agent(Vec2(0, 0)), {"index": 0}
visited = []
for step in range(150):
    agent.update(follow(agent, square, state), 0.1)
    if state["index"] not in visited:
        visited.append(state["index"])
print("waypoints reached in order:", visited)
x, y = (round(v, 2) + 0.0 for v in (agent.pos.x, agent.pos.y))   # + 0.0 turns -0.0 into 0.0
print(f"final position ({x:.2f}, {y:.2f}), distance from start {agent.pos.length():.2f}")
```

Output:

```text
waypoints reached in order: [0, 1, 2, 3]
final position (0.00, 0.00), distance from start 0.00
```

**4.** With weight 0.5, the goal force outweighs avoidance near the obstacles, and the agent clips the first obstacle (its closest approach becomes negative). With `prioritized([avoid, arrive])`, avoidance takes the whole force budget whenever it is active, and the agent clears the obstacles regardless of the goal's strength, at the cost of a slightly longer, more angular path.
**5.** For each obstacle with centre c and radius r, the hiding point is c + (c − threat).normalized() × (r + agent radius + a small margin). Choose the hiding point with the smallest distance from the agent and arrive at it.
**6.** Key cells by `(int(x // r), int(y // r))`. For each agent, check only the nine cells around its own. Results are identical because no neighbour within r can be outside those cells. With 500 agents, the pairwise version does about 125,000 distance checks per frame and the hashed version a few thousand, so expect a speed-up of one to two orders of magnitude, depending on density.

### Chapter 3

**1.** The cost stays at 27.31, but the drawn path now cuts across the corner of the mud. With mud as cheap as floor there are several equally short routes, and A\* returns whichever it reaches first. That is why the edge route was chosen before: it ties on length, and any extra cost for mud breaks the tie in its favour.
**2.** Without diagonals the path cost rises from 27.31 to 32.0. A\* with Manhattan distance expands 83 cells against Dijkstra's 132, so the heuristic still saves about a third of the work, less than octile distance saved in eight directions because the walls force more detours that Manhattan distance cannot foresee. Both find the same cost.
**3.** A solution:

```python
# regions_solution.py
# Solution 3.3: label connected regions once, then answer reachability instantly.
from collections import deque
from grid import Grid

def connected_regions(grid):
    label, next_id = {}, 0
    for y in range(grid.h):
        for x in range(grid.w):
            if grid.passable((x, y)) and (x, y) not in label:
                label[(x, y)] = next_id
                queue = deque([(x, y)])
                while queue:
                    cell = queue.popleft()
                    for n in grid.neighbours(cell):
                        if n not in label:
                            label[n] = next_id
                            queue.append(n)
                next_id += 1
    return label

grid = Grid("""
S....#....
.....#.##.
.....#.#G#
.....#.###
""")
regions = connected_regions(grid)
reachable = lambda a, b: regions.get(a) is not None and regions.get(a) == regions.get(b)
print("regions found:", len(set(regions.values())))
print("start can reach goal:", reachable(grid.start, grid.goal))
print("(6, 0) can reach (9, 0):", reachable((6, 0), (9, 0)))
```

Output:

```text
regions found: 3
start can reach goal: False
(6, 0) can reach (9, 0): True
```

**4.** Keep track of the closed node with the smallest heuristic value as you go. When `len(closed)` reaches the limit, rebuild the path from `came_from` to that node and return it with a flag saying it is partial.
**5.** Take any path from a to b. Let dx and dy be the absolute coordinate differences, with dx ≥ dy. Each straight step changes one coordinate by one and costs at least 1; each diagonal step changes both by one and costs at least √2. To cover dy in y and dx in x, a path needs at least dx steps, of which at most dy can be diagonals that help with both. The cheapest combination is dy diagonal steps and dx − dy straight steps, costing at least √2·dy + (dx − dy) = dx + (√2 − 1)·dy, which is the octile distance. So the heuristic never exceeds the true cost.
**6.** Use the heuristic `min(octile(n, g) for g in goals)` and stop when the popped node is in the goal set. The minimum of admissible heuristics is admissible, so the first goal popped is the cheapest to reach.

### Chapter 4

**1.** A rectangle `rect(4, 0, 12, 2)` joins the bottoms of the two arms, and the path becomes nearly straight across it. Note that the arms' lower rectangles must be split at y = 2 so that the new edges are shared exactly. If the connector is very narrow, the path still uses it, because the navmesh does not know the agent's width; that is why meshes are built for an agent radius.
**2.** Locate the polygons containing each end, add an entry in `self.links` from the start polygon to the end polygon with a special portal `(a_point, a_point)`, and store the link's cost and end point. During funnel processing, a link portal forces a waypoint at the link's start, after which the agent plays the jump and continues from the link's end.
**3.** The gradient direction at a cell is (cost(x−1, y) − cost(x+1, y), cost(x, y−1) − cost(x, y+1)), normalised. Following it gives smoother diagonal paths across open space, but needs care at walls, where a missing neighbour must be treated as very expensive.
**4.** With 6 × 5 clusters on a 26 × 10 map, the abstract graph has a few dozen entrance nodes. A\* on it, followed by refining each abstract edge, gives a path a little longer than optimal (typically a few percent), while expanding far fewer nodes on long queries. Short queries inside one cluster should skip the abstraction.
**5.** Sort jobs by priority and give each job, in order, as much of the 30-expansion budget as it needs. Low-priority requests can starve forever if high-priority requests keep arriving. Prevent it with aging: raise each waiting request's priority a little every frame.

### Chapter 5

**1.** Write a `Flee` state and add the health check to `Chase`, `Attack` and `Reload`, three edits plus the new class. Every future combat state needs the same check, which is the problem hierarchical machines solve.
**2.** A `Combat` superstate holds an inner `StateMachine` with chase, attack, reload and search. Its `update` first checks `health < 30` and returns "flee"; otherwise it updates the inner machine and returns "patrol" when the inner machine's search gives up. Flee is written once.
**3.** Store separate thresholds: `Chase` goes to attack when distance < 8; `Attack` goes back to chase only when distance > 10. A timeline that sets the distance to 8.0, 7.9, 8.1, 7.9 on successive seconds oscillates without hysteresis and stays in attack with it.
**4.** Add `("closing", event)` entries that map to "closing" for every customer event (or simply leave them out, since unknown events are ignored), and `("idle", "night"): "closing"` and `("closing", "morning"): "idle"`. Since "shout" is an interrupt state, "customer_leaves" during shout finds no entry and is ignored, as required.
**5.** A solution:

```python
# table_check_solution.py
# Solution 5.5: find unreachable states and dead ends in a transition table.
def check_table(transitions, initial):
    states = {s for s, _ in transitions} | set(transitions.values()) | {initial}
    reached, frontier = {initial}, [initial]
    while frontier:
        s = frontier.pop()
        for (src, _), dst in transitions.items():
            if src == s and dst not in reached:
                reached.add(dst)
                frontier.append(dst)
    has_exit = {s for s, _ in transitions}
    return sorted(states - reached), sorted(states - has_exit)

table = {("idle", "customer_arrives"): "greet", ("greet", "customer_asks"): "trade",
         ("trade", "deal_done"): "idle", ("closing", "morning"): "idle",
         ("trade", "fight"): "dead"}
unreachable, dead_ends = check_table(table, "idle")
print("unreachable:", unreachable)
print("no way out:", dead_ends)
```

Output:

```text
unreachable: ['closing']
no way out: ['dead']
```

### Chapter 6

**1.** Insert the branch second in the root. During t = 5 and 6 the soldier takes cover, and the fight resumes from t = 7. Any fight action that was running when the cover branch took over is halted and reported as interrupted in the log.
**2.** Store the start time when the child first returns Running; on later ticks, if `bb["time"] − start > seconds`, call `child.halt(bb)`, reset, and return Failure.
**3.** Tick every child each tick; if any returns Failure, halt the others and return Failure; if all return Success, return Success; otherwise return Running.
**4.** Recursive printing with a prefix, exactly as `render` in `bt_debug.py` (Chapter 15) does, without the status tags.
**5.** The library re-checks only `Condition` nodes that come before the running child. Put a condition inside a decorator, as in `Sequence([Inverter(Condition("target dead", ...)), Action("shoot", running)])`. If the target dies while the shooting action runs, the inverter is not a `Condition`, so it is not re-checked and the soldier keeps shooting at a corpse. Usually that is not what you want. One fix is to re-check every child before the running one that has never itself returned Running; another is event-driven aborts that watch the blackboard keys the guard depends on.
**6.** The tree becomes a root selector with "combat" (guarded by sees player), "search" (guarded by a recent last known position), "investigate" (guarded by a recent noise) and "patrol". Global interruptions became simpler; time-in-state logic, such as giving up after four seconds, moves into actions or blackboard timers and becomes slightly harder.

### Chapter 7

**1.** Replace the curve with one that never reaches zero, for example `lambda x: 0.3 + 0.7 * (1 - x) ** 0.5`. "Take cover" now scores above zero in the first row; whether it wins depends on the other scores. It may win in the first row, which shows how much a single curve change can alter behaviour.
**2.** Considerations: grenades (0 to 1, linear), clustered enemies (0 to 5, rising), and distance (an inverse-U: low below 10, high from 10 to 30, low above 30). A situation with three clustered enemies at 20 metres and a grenade should make it win.
**3.** Cautious: heal curve rising early, take-cover weight 1.5, attack requiring higher health. Reckless: heal only when nearly dead, attack weight 1.3, take cover weight 0.6. Print both tables and compare the choices row by row.
**4.** With a band of 15 percent, most soldiers choose heal and some choose reload if its score is within the band; with this chapter's numbers reload is too far behind, so all ten heal. Widen the band to see variety.
**5.** Score = protection (1 or 0.1) × closeness (1 − distance/15, clamped) × safety (0 if within 5 metres of the enemy, else 1). Return the maximum.
**6.** Group actions by bucket, iterate buckets from highest to lowest, and return the best action in the first bucket where any action scores above 0.05.

### Chapter 8

**1.** In a world where only `rifle_nearby` is true, the plan is pick up rifle → draw gun → reload → move to sight line → shoot, at cost 6. If a knife is also nearby, the knife route costs 6 as well, and the tie is broken arbitrarily; make one action cheaper to express a preference.
**2.** With a knife available, the knife route costs 2 plus the cost of charging, 6 in total, which beats the gun route's 7, so the soldier fetches the knife and charges. Charging would have to cost more than 5 for the soldier to fetch the ammunition instead. Costs encode preferences, but globally: a cost tuned to make one world's plan look right changes plans in every other world where the same actions compete.
**3.** Backward search starts from {target_dead}, and only considers actions whose effects supply a needed fact: shoot and stab. It explores far fewer states than forward search in worlds with many irrelevant actions.
**4.** Put "suppress" before "shoot from cover", with the condition `allies_flanking and enemies >= 2`. Order is preference, so place it where you want it tried.
**5.** Count nodes in a mutable counter passed down the recursion; when it passes the limit, return the longest primitive prefix found so far. Games use this to keep planning within the frame budget.
**6.** Score "kill target" by enemy visible × has a weapon; "take cover" by exposure × enemy close; "heal" by low health × has medkit. Choose the highest-scoring goal with a plan.

### Chapter 9

**1.** Halving visibility halves the fill rate, so the guard needs about twice as long in view. With this route, the player is still detected, but later and closer; change the route so the player is in view for fewer ticks to escape notice.
**2.** The second guard, looking south from above the pillar, sees the player hiding at (17, 3) if no wall blocks the line. Delay sharing with a queue of messages delivered one second later, each updating the first guard's `last_known`.
**3.** Keep a dictionary from target id to an `Awareness`, and compute confidence as 0.5 ** ((now − last_seen) / 3).
**4.** Search upward from loudness 7 for the smallest value at which guard A's cell appears in `sound_reach`. Guard A first hears it at loudness 14 (at level 0.17), because the corner rule forces the sound along a path about 13.8 long. With a door at (6, 2), the path becomes 5 and loudness 6 is enough.
**5.** Store stimuli in a list with an expiry; for each agent, return stimuli whose distance is within the agent's hearing range and, for visual stimuli, that pass `can_see`. Remove expired stimuli each update.

### Chapter 10

**1.** When the predator appears, nearby boids flee, the flock splits around the predator and order drops briefly, then recovers as alignment pulls the pieces back together, which looks like a real flock evading a hawk.
**2.** A radius of 2 gives small, loose groups and lower order, because boids see few neighbours. A radius of 8 gives one large, highly ordered flock that turns slowly.
**3.** Switch the slot list when the leader's x passes 18 and back after 22, and add the doorway as two small circular obstacles for `avoid_obstacles`.
**4.** For four members there are 24 permutations; pick the one with the smallest total distance. Greedy assignment is often optimal but sometimes a few metres worse in total.
**5.** The grenadier must take a position within 15 metres of the enemy that the suppressor is not using, and because the squad is scored as a whole, adding the role can move the flankers too. Run the permutation search with the new role to see the exact result.
**6.** With reciprocal steering, both agents step aside early and pass cleanly. With separation alone, they approach head-on and push each other sideways only at close range, often in the same direction first, which looks like the awkward shuffle of two people in a corridor.

### Chapter 11

**1.** A raid shows as an island of "-" or "x" inside our "+" region. Detect it by finding enemy-controlled cells with mostly friendly-controlled neighbours.
**2.** Linear decay ends abruptly at the range, so the frontline is sharper and neutral gaps appear between distant units; exponential decay gives smoother gradients.
**3.** With c = 0.1, MCTS exploits early estimates and often misses the right defensive move, losing more games. With c = 5.0, it explores too evenly and wastes playouts on bad moves. Values near 1.4 do best here.
**4.** Expect the 2,000-playout player to win most games, with the advantage of moving first also visible in the results.
**5.** A solution:

```python
# alpha_beta_solution.py
# Solution 11.5: alpha-beta evaluates far fewer positions than plain minimax.
from tictactoe import TicTacToe

def search(state, alpha, beta, use_pruning, counter):
    counter[0] += 1
    w = state.winner()
    if w is not None:
        return {1: 1, 2: -1, 0: 0}[w]
    best = -2 if state.player == 1 else 2
    for m in state.moves():
        v = search(state.play(m), alpha, beta, use_pruning, counter)
        if state.player == 1:
            best, alpha = max(best, v), max(alpha, v)
        else:
            best, beta = min(best, v), min(beta, v)
        if use_pruning and alpha >= beta:
            break
    return best

for pruning in (False, True):
    counter = [0]
    value = search(TicTacToe(), -2, 2, pruning, counter)
    print(f"{'alpha-beta' if pruning else 'minimax   '}: value {value}, positions evaluated {counter[0]:,}")
```

Output:

```text
minimax   : value 0, positions evaluated 549,946
alpha-beta: value 0, positions evaluated 18,297
```

Both searches agree that noughts and crosses is a draw, but alpha-beta reaches that answer after evaluating about 3 percent of the positions.

**6.** Actions: build workers, build army, expand, tech up, attack, defend. Considerations include worker saturation, army supply relative to the enemy's estimate, time since last expansion, threat near bases, and enemy army visible. Start with linear curves and tune with scenario tables.

### Chapter 12

**1.** Choose desert where height is low and moisture is below 0.4, swamp where height is low and moisture is above 0.6, and forest on high, wet ground.
**2.** Expect around two regions on average, rising with the fill probability; the largest region's share falls as fill rises. The Chapter 15 statistics give the distribution for fill 0.45.
**3.** For each small region, find its cell closest to the largest region, carve a straight or L-shaped corridor between them, and rerun `regions` to confirm a single region.
**4.** Run a breadth-first search over floor cells from the first room's centre, then mark the room centre with the largest distance.
**5.** Give tiles directional sockets and allow a road only next to road on the left and right. Pre-collapse one row to road before solving and propagate from those cells first.
**6.** Generate, measure the start-to-boss path length, and keep the dungeon whose length is closest to 60.

### Chapter 13

**1.** With a 50 percent target and faster learning, the estimate lags further and the win rate runs above target. An update factor of 20 lags more; 80 follows faster but swings more after streaks.
**2.** The adaptive system lowers difficulty after a losing streak, which helps a tilted player recover. Whether that is right is a design question: it can feel kind or patronising.
**3.** Check health in `update`; if below 25 percent, switch to relax immediately and emit a "spawn health pack" event when entering relax.
**4.** With k = 2, explorers usually stay separate and fighters merge with strugglers. With k = 4, one real group splits arbitrarily. Use interpretability and stability across seeds, along with measures such as the silhouette score, to choose k.
**5.** Sorting players by rating and pairing neighbours (1 with 2, 3 with 4, and so on) minimises the total difference; report the maximum gap among the pairs.
**6.** A good answer weighs keeping players in flow against agency and the feeling of earned success, and proposes transparency or opt-in.

### Chapter 14

**1.** At a slip probability of 0.3 the success rate drops, and the learned route keeps further from traps, preferring paths where a slip cannot land on a trap.
**2.** Without the guard's phase, the agent cannot tell when it is safe to cross the guard's row, so it learns an average policy that is caught more often.
**3.** The state must include whether the coin has been collected, which doubles the table.
**4.** Adding demonstrations in low-health situations sharply raises agreement there, which is the essence of DAgger: collect data where the learner actually goes.
**5.** Keep a set of known place names; if the reply mentions a capitalised place name not in the set, add a problem. A test case with "the Silver Citadel" should trigger the fallback.
**6.** A good design restricts the merchant to prices from a price table, items in stock and a fixed list of actions, gives the model only the merchant's facts, and tests with scripted adversarial player inputs.

### Chapter 15

**1.** Generate random chains of rectangles, compute the midpoint path length and the funnel path length, and assert that the funnel path is no longer and that each segment's midpoint lies in one of the corridor's polygons.
**2.** Feed the `Awareness` object strength 0.5 for two one-second updates and assert `level != "unaware"`; feed it zeros and assert it stays unaware.
**3.** After filling small regions or joining them, the share of the largest region becomes 1.0 for every seed; also regenerate any seed whose open fraction is out of range. Rerun until all checks pass.
**4.** Subclass `dict`, override `__getitem__` and `get` to record keys, and print the recorded set after each tick.
**5.** `cProfile` shows most time in `integration_field` and the grid's `neighbours`; caching each cell's neighbour list once would remove most of that cost.
**6.** Fields: frame, time, seed, agent, system, decision, reason, key inputs. Filter by agent "Ben" and times between 14:00 and 14:05, and read the decisions and reasons around 14:03.

## Appendix B: Glossary

**A\***: a best-first graph search that orders nodes by cost so far plus a heuristic estimate of cost remaining; optimal with an admissible heuristic.

**Admissible heuristic**: an estimate that never exceeds the true remaining cost.

**Agent**: an entity that perceives, decides and acts.

**Awareness meter**: a value that accumulates evidence of a target and drives states such as unaware, suspicious and alerted.

**Behavior tree**: a hierarchy of nodes (selectors, sequences, decorators, conditions and actions) ticked from the root, whose nodes return success, failure or running.

**Blackboard**: a shared key-value store used by a behavior tree or a group of agents.

**Behavioural cloning**: learning a policy by supervised learning on recorded demonstrations.

**BSP (binary space partitioning)**: recursively splitting space in two; used here to generate dungeons.

**Cellular automaton**: a grid whose cells update by rules based on their neighbours; used here to generate caves.

**Consideration**: in utility AI, one input mapped through a response curve to a score.

**Corridor**: the sequence of navmesh polygons from start to goal.

**Dijkstra's algorithm**: a search that expands nodes in order of cost from the start; A\* with a zero heuristic.

**Director**: a system that shapes pacing and difficulty for the player, such as *Left 4 Dead*'s AI Director.

**Distribution shift**: the mismatch between situations in training data and situations met in use.

**DDA (dynamic difficulty adjustment)**: changing challenge during play based on the player's performance.

**Epsilon-greedy**: an exploration rule that takes a random action with probability epsilon.

**Finite state machine**: a model with a set of states, one active at a time, and transitions between them.

**Flow field**: a grid in which each cell points toward the goal, computed once for many agents.

**Flocking**: group motion from separation, alignment and cohesion.

**Funnel algorithm**: computes the shortest path through a corridor of portals.

**GOAP (goal-oriented action planning)**: planning by searching through world states using actions with preconditions, effects and costs.

**HTN (hierarchical task network)**: planning by decomposing tasks with methods into primitive actions.

**Hysteresis**: using different thresholds to enter and leave a state, to prevent oscillation.

**Inertia**: in utility AI, a bonus for the current action that keeps decisions stable.

**Influence map**: a grid of values describing control of space by each side.

**Line of sight**: whether an unobstructed straight line exists between two points.

**MCTS (Monte Carlo tree search)**: a search that builds a tree guided by results of random playouts.

**Navmesh (navigation mesh)**: walkable space described as connected convex polygons.

**Octile distance**: the exact cost of eight-direction movement with diagonals costing √2 and no obstacles.

**Off-mesh link**: a navmesh connection for special movement such as jumps or ladders.

**PCG (procedural content generation)**: creating game content with algorithms.

**Perception**: the systems that decide what an agent can know.

**Portal**: the edge shared by two neighbouring navmesh polygons.

**Q-learning**: a reinforcement learning algorithm that learns action values from experience.

**Response curve**: a function mapping a normalised input to a score.

**Seed**: the starting value of a random number generator; the same seed reproduces the same results.

**Steering behaviour**: a rule that returns an acceleration toward a desired velocity.

**String pulling**: removing unnecessary waypoints from a path using line of sight.

**Time slicing**: spreading computation over several frames.

**UCT**: the upper confidence bound selection rule used in MCTS.

**Utility AI**: choosing actions by scoring each option from considerations.

**Velocity obstacle**: the set of velocities that would lead to a collision within a time horizon.

**WFC (wave function collapse)**: generating content by collapsing cells to tiles under adjacency constraints, with propagation.

## Appendix C: References and further reading

Textbooks and collections:

- Millington, I. (2019). *AI for Games*, 3rd edition. CRC Press. The standard textbook on game AI techniques.
- Rabin, S. (ed.) *Game AI Pro* (2013), *Game AI Pro 2* (2015), *Game AI Pro 3* (2017) and the *Game AI Pro 360* collections (2019). CRC Press. Many chapters are free at [gameaipro.com](https://www.gameaipro.com/).
- Yannakakis, G. N. and Togelius, J. (2018). *Artificial Intelligence and Games*. Springer. A second edition was published by Springer in 2025 ([Springer](https://link.springer.com/book/9783031833465)).
- Shaker, N., Togelius, J. and Nelson, M. J. (2016). *Procedural Content Generation in Games*. Springer. Free at [pcgbook.com](http://pcgbook.com/).
- Buckland, M. (2005). *Programming Game AI by Example*. Wordware.
- Mark, D. (2009). *Behavioral Mathematics for Game AI*. Course Technology.
- Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, 2nd edition. MIT Press.
- Colledanchise, M. and Ögren, P. (2018). *Behavior Trees in Robotics and AI: An Introduction*. CRC Press. Also [arXiv:1709.00084](https://arxiv.org/abs/1709.00084).

Papers, talks and articles cited in the text:

- Bartle, R. (1996). Hearts, clubs, diamonds, spades: Players who suit MUDs. *Journal of MUD Research* 1(1).
- Berner, C. et al. (2019). Dota 2 with large scale deep reinforcement learning. [arXiv:1912.06680](https://arxiv.org/abs/1912.06680).
- Booth, M. (2009). The AI systems of *Left 4 Dead*. Keynote, AIIDE 2009. [Slides](https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf).
- Botea, A., Müller, M. and Schaeffer, J. (2004). Near optimal hierarchical path-finding. *Journal of Game Development* 1(1). [PDF](https://webdocs.cs.ualberta.ca/~mmueller/ps/hpastar.pdf).
- Browne, C. et al. (2012). A survey of Monte Carlo tree search methods. *IEEE Transactions on Computational Intelligence and AI in Games* 4(1): 1–43.
- Champandard, A. J. and Dunstan, P. (2013). The behavior tree starter kit. In *Game AI Pro*, chapter 6. [PDF](https://www.gameaipro.com/GameAIPro/GameAIPro_Chapter06_The_Behavior_Tree_Starter_Kit.pdf).
- Champandard, A., Verweij, T. and Straatman, R. (2009). The AI for *Killzone 2*'s multiplayer bots. Paris Game AI Conference 2009.
- Csikszentmihalyi, M. (1990). *Flow: The Psychology of Optimal Experience*. Harper & Row.
- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik* 1: 269–271.
- Dill, K. and Mark, D. (2010). Improving AI decision modeling through utility theory. Game Developers Conference AI Summit.
- Drachen, A., Canossa, A. and Yannakakis, G. N. (2009). Player modeling using self-organization in *Tomb Raider: Underworld*. IEEE Symposium on Computational Intelligence and Games.
- Elo, A. E. (1978). *The Rating of Chessplayers, Past and Present*. Arco.
- Emerson, E. (2013). Crowd pathfinding and steering using flow field tiles. In *Game AI Pro*, chapter 23.
- Erol, K., Hendler, J. and Nau, D. S. (1994). HTN planning: Complexity and expressivity. Proceedings of AAAI-94.
- Fikes, R. E. and Nilsson, N. J. (1971). STRIPS: A new approach to the application of theorem proving to problem solving. *Artificial Intelligence* 2(3–4): 189–208.
- Gumin, M. (2016). WaveFunctionCollapse. [github.com/mxgmn/WaveFunctionCollapse](https://github.com/mxgmn/WaveFunctionCollapse).
- Harabor, D. and Grastien, A. (2011). Online graph pruning for pathfinding on grid maps. Proceedings of AAAI-11. [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/7994).
- Harel, D. (1987). Statecharts: A visual formalism for complex systems. *Science of Computer Programming* 8(3): 231–274.
- Hart, P. E., Nilsson, N. J. and Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics* 4(2): 100–107.
- Herbrich, R., Minka, T. and Graepel, T. (2006). TrueSkill: A Bayesian skill rating system. *Advances in Neural Information Processing Systems* 19.
- Holden, D., Kanoun, O., Perepichka, M. and Popa, T. (2020). Learned motion matching. *ACM Transactions on Graphics* 39(4).
- Humphreys, T. (2013). Exploring HTN planners through example. In *Game AI Pro*, chapter 12.
- Hunicke, R. (2005). The case for dynamic difficulty adjustment in games. Proceedings of the ACM SIGCHI International Conference on Advances in Computer Entertainment Technology.
- Isla, D. (2005). Handling complexity in the *Halo 2* AI. Game Developers Conference 2005.
- Juliani, A. et al. (2018). Unity: A general platform for intelligent agents. [arXiv:1809.02627](https://arxiv.org/abs/1809.02627).
- Kocsis, L. and Szepesvári, C. (2006). Bandit based Monte-Carlo planning. *Machine Learning: ECML 2006*, LNCS 4212.
- Koenig, S. and Likhachev, M. (2002). D\* Lite. Proceedings of AAAI-02.
- Leonard, T. (2003). Building an AI sensory system: Examining the design of *Thief: The Dark Project*. Game Developers Conference 2003.
- Mnih, V. et al. (2015). Human-level control through deep reinforcement learning. *Nature* 518: 529–533.
- Mononen, M. (2010). Simple stupid funnel algorithm. Digesting Duck blog. See also [Recast Navigation](https://github.com/recastnavigation/recastnavigation).
- Nash, A., Daniel, K., Koenig, S. and Felner, A. (2007). Theta\*: Any-angle path planning on grids. Proceedings of AAAI-07.
- Nau, D., Cao, Y., Lotem, A. and Muñoz-Avila, H. (1999). SHOP: Simple hierarchical ordered planner. Proceedings of IJCAI-99.
- Orkin, J. (2003). Applying goal-oriented action planning to games. In *AI Game Programming Wisdom 2*. Charles River Media.
- Orkin, J. (2006). Three states and a plan: The A.I. of *F.E.A.R.* Game Developers Conference 2006.
- Park, J. S. et al. (2023). Generative agents: Interactive simulacra of human behavior. Proceedings of UIST 2023. [arXiv:2304.03442](https://arxiv.org/abs/2304.03442).
- Perlin, K. (1985). An image synthesizer. *SIGGRAPH Computer Graphics* 19(3): 287–296.
- Perlin, K. (2002). Improving noise. *ACM Transactions on Graphics* 21(3): 681–682.
- Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model. *SIGGRAPH Computer Graphics* 21(4): 25–34.
- Reynolds, C. W. (1999). Steering behaviors for autonomous characters. Game Developers Conference 1999. [red3d.com/cwr/steer](https://www.red3d.com/cwr/steer/).
- Ross, S., Gordon, G. and Bagnell, J. A. (2011). A reduction of imitation learning and structured prediction to no-regret online learning. Proceedings of AISTATS 2011.
- Silver, D. et al. (2016). Mastering the game of Go with deep neural networks and tree search. *Nature* 529: 484–489.
- Sturtevant, N. R. (2012). Benchmarks for grid-based pathfinding. *IEEE Transactions on Computational Intelligence and AI in Games* 4(2): 144–148. Maps at [movingai.com](https://www.movingai.com/benchmarks/).
- Togelius, J., Yannakakis, G. N., Stanley, K. O. and Browne, C. (2011). Search-based procedural content generation: A taxonomy and survey. *IEEE Transactions on Computational Intelligence and AI in Games* 3(3): 172–186.
- Tozour, P. (2001). Influence mapping. In *Game Programming Gems 2*. Charles River Media.
- Treuille, A., Cooper, S. and Popović, Z. (2006). Continuum crowds. *ACM Transactions on Graphics* 25(3) (SIGGRAPH 2006).
- van den Berg, J., Lin, M. and Manocha, D. (2008). Reciprocal velocity obstacles for real-time multi-agent navigation. Proceedings of IEEE ICRA 2008.
- van den Berg, J., Guy, S. J., Lin, M. and Manocha, D. (2011). Reciprocal n-body collision avoidance. In *Robotics Research*, Springer Tracts in Advanced Robotics 70.
- Vinyals, O. et al. (2019). Grandmaster level in StarCraft II using multi-agent reinforcement learning. *Nature* 575: 350–354.
- Wurman, P. R. et al. (2022). Outracing champion Gran Turismo drivers with deep reinforcement learning. *Nature* 602: 223–228.
- Yu, D. (2016). *Spelunky*. Boss Fight Books.

In this library: *Programming Fundamentals with Python*, *Data Structures and Algorithms*, *Clean Code and Software Design*, *Git, the Command Line and Developer Tools*, and the other game development books (*Game Programming Fundamentals*, *Browser 3D Games with three.js*, *Unity and C#*, *Godot and GDScript*); and from the AI library, *Reinforcement Learning*, *AI Agents and Autonomous Systems*, *Large Language Models* and *AI Safety and Governance*.

## Appendix D: How the code was tested

Every Python listing in this book was extracted from the finished text and run on 2026-12-21 with Python 3.13.18 on Linux, using only the standard library.

The procedure was:

1. A script read the book's text and found every code block marked as Python, in order.
2. Listings whose first line is `# file: name.py` were saved under that name, so that later listings could import them, exactly as a reader following the book would. All other listings were saved as a temporary file. All files shared one working directory.
3. Each listing was run as a separate process with `PYTHONHASHSEED=0`. Every listing exited without error.
4. For every listing followed by an **Output** block, the printed output was captured and placed in the book unedited. A second pass ran everything again and compared the output with the text character for character; there were no differences.

The listings use fixed seeds wherever they use randomness, so your output should match. If you change Python versions, results that depend on floating-point formatting or on the order of random number generation could in principle differ slightly, but the conclusions drawn in the text will not.

Code blocks marked as plain text, such as the pseudocode in Chapter 1 and the behavior tree outline in Chapter 6, are illustrations, not programs, and were not run.

The listings, by chapter:

| Chapter | Listings |
| --- | --- |
| 2 | `vec.py`, `steering.py`, `arrive_vs_seek.py`, `pursue_vs_seek.py`, `wander_vs_random.py`, `avoid_obstacles_demo.py`, `crowd_separation.py` |
| 3 | `grid.py`, `astar.py`, `maps.py`, `compare_searches.py`, `smoothing.py`, `smooth_path.py` |
| 4 | `navmesh.py`, `navmesh_demo.py`, `flowfield.py`, `flow_field_demo.py`, `sliced.py`, `path_service_demo.py` |
| 5 | `fsm.py`, `guard_fsm.py`, `shopkeeper_table.py` |
| 6 | `bt.py`, `soldier_bt.py` |
| 7 | `utility.py`, `soldier_utility.py`, `inertia_demo.py` |
| 8 | `goap.py`, `goap_soldier.py`, `htn.py`, `htn_attack.py` |
| 9 | `senses.py`, `stealth_scene.py`, `hearing_demo.py` |
| 10 | `boids.py`, `flocking_demo.py`, `formation.py`, `formation_demo.py`, `squad_cover.py` |
| 11 | `influence.py`, `influence_demo.py`, `mcts.py`, `tictactoe.py`, `mcts_vs_perfect.py` |
| 12 | `pcg.py`, `noise_terrain.py`, `cave_demo.py`, `bsp_dungeon.py`, `wfc.py`, `wfc_demo.py` |
| 13 | `dda_simulation.py`, `director.py`, `director_demo.py`, `player_clusters.py` |
| 14 | `qlearn.py`, `qlearning_demo.py`, `cloning_shift.py`, `npc_dialogue.py`, `npc_wrapper_test.py` |
| 15 | `ai_tests.py`, `generator_stats.py`, `bt_debug.py`, `tree_debugger_demo.py` |
| Appendix A | `path_following_solution.py`, `regions_solution.py`, `table_check_solution.py`, `alpha_beta_solution.py` |
