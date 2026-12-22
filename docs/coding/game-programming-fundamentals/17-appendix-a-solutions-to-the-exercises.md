# Appendix A: Solutions to the exercises


Try each exercise before reading its solution. There is usually more than one good answer; these are one clear way to do each. Listings that build on a chapter's module files (`vec2.py`, `mat3.py`, `input_map.py`, `ecs.py`, `fsm.py`, `collide.py`, `impulse.py`, `camera.py`, `synth.py`, `assets.py`, `saves.py`, `frame_stats.py` and `salvage.py`) import them, so keep those files in the same folder. Every solution listing was run, except the few marked as changes to a longer program, which Appendix D lists.

## Chapter 1

**1.1** The speed doubles on frames 3 and 6 (to 2, then 4) and halves on frame 7 (to 2), so the ball's steps grow and then shrink.

```python
script = {3: "faster", 6: "faster", 7: "slower", 9: "quit"}
position, speed, frame, running = 0.0, 1.0, 0, True
while running:
    command = script.get(frame)
    if command == "faster":
        speed *= 2
    elif command == "slower":
        speed /= 2
    elif command == "quit":
        running = False
    position += speed
    print(f"frame {frame:2}: " + "." * int(position) + "o")
    frame += 1
```

Output:

```text
frame  0: .o
frame  1: ..o
frame  2: ...o
frame  3: .....o
frame  4: .......o
frame  5: .........o
frame  6: .............o
frame  7: ...............o
frame  8: .................o
frame  9: ...................o
```

**1.2** Keep a direction and reverse it at either edge.

```python
import pygame

WIDTH, HEIGHT, SIZE = 640, 360, 40
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
x, direction, running = 0.0, 1, True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    x += 3 * direction
    if x <= 0 or x >= WIDTH - SIZE:
        x = min(max(x, 0), WIDTH - SIZE)
        direction = -direction
    screen.fill((20, 24, 32))
    pygame.draw.rect(screen, (240, 180, 60), (int(x), 160, SIZE, SIZE))
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
```

**1.3** The second square needs its own state (a `y` variable), but nothing new in input processing. In the update step it moves: `y = (y + 2) % HEIGHT`. In the render step it is drawn after the screen is cleared and before `flip()`. Every new object follows the same pattern: state, update, draw.

**1.4** Without clearing, each frame draws the square on top of the previous frames, so it leaves a solid streak across the window. The window surface keeps whatever was last drawn on it; nothing erases old pixels unless you draw over them.

**1.5** Add a `paused` flag, toggle it on the space bar's `KEYDOWN` event, and skip the update while paused. Input and rendering keep running, so the window still responds.

```python
import pygame

from game_skeleton import Game


class PausableGame(Game):
    def __init__(self):
        super().__init__()
        self.paused = False

    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.paused = not self.paused

    def update(self):
        if not self.paused:
            super().update()


game = PausableGame()
game.update()
game.paused = True
before = game.x
game.update()
print("moves when running, frozen when paused:", before > 0 and game.x == before)
pygame.quit()
```

Output:

```text
moves when running, frozen when paused: True
```

## Chapter 2

**2.1** Distance is speed times time: 12 × 0.025 = 0.3 metres. Ten frames of 1/60 s are 1/6 s, so 12 × 10/60 = 2 metres.

**2.2** Semi-implicit Euler under-estimates the peak, where explicit Euler over-estimates it, and its error at each frame rate is a little smaller.

```python
def jump_peak_semi(dt, v0=500.0, g=1500.0):
    y, v, peak = 0.0, v0, 0.0
    while True:
        v -= g * dt              # velocity first...
        y += v * dt              # ...then move with the new velocity
        peak = max(peak, y)
        if y <= 0:
            return peak


for fps in (20, 30, 60, 144):
    print(f"{fps:3} FPS: {jump_peak_semi(1 / fps):.1f} px (exact 83.3)")
```

Output:

```text
 20 FPS: 71.2 px (exact 83.3)
 30 FPS: 75.0 px (exact 83.3)
 60 FPS: 79.2 px (exact 83.3)
144 FPS: 81.6 px (exact 83.3)
```

**2.3** A larger step gives a less accurate peak and a smaller step a more accurate one, but for any one step size the peak is the same at every render rate, because the physics always runs the same sequence of fixed steps whatever the rendering does.

```python
def fixed_peak(step, v0=500.0, g=1500.0):
    y, v, peak = 0.0, v0, 0.0
    while v > 0 or y > 0:
        v -= g * step
        y = max(0.0, y + v * step)
        peak = max(peak, y)
    return peak


for step in (1 / 30, 1 / 60, 1 / 120):
    print(f"step 1/{round(1 / step)}: peak {fixed_peak(step):.1f} px")
```

Output:

```text
step 1/30: peak 75.0 px
step 1/60: peak 79.2 px
step 1/120: peak 81.2 px
```

**2.4** Scale the time added to the accumulator, never `STEP`:

```python
# not run: a change to the loop in fixed_step.py (Section 2.7), where it was tested
keys = pygame.key.get_pressed()
time_scale = 0.25 if keys[pygame.K_s] else 1.0
accumulator += frame_time * time_scale
```

The physics still takes exactly the same steps, just fewer per real second, so the bounce height is unchanged.

**2.5** Keep the leftover time between frames, exactly as the game loop does.

```python
def steps_this_frame(frame_times, step):
    accumulator, result = 0.0, []
    for t in frame_times:
        accumulator += t
        n = 0
        while accumulator >= step:
            accumulator -= step
            n += 1
        result.append(n)
    return result


print(steps_this_frame([0.016, 0.017, 0.05, 0.004], 1 / 60))
```

Output:

```text
[0, 1, 3, 1]
```

The first frame is slightly shorter than a step, so it runs none; the long third frame runs three.

## Chapter 3

**3.1**

```python
from vec2 import Vec2

start, target = Vec2(50, 50), Vec2(350, 450)
offset = target - start
direction = offset.normalized()
print("distance", offset.length(), "direction", direction, "velocity", direction * 250)
print("time to arrive", offset.length() / 250, "s")
```

Output:

```text
distance 500.0 direction Vec2(0.6, 0.8) velocity Vec2(150, 200)
time to arrive 2.0 s
```

**3.2** Rounding can make the computed cosine slightly larger than 1 (for example 1.0000000000000002 for parallel vectors), and `math.acos` raises `ValueError` outside −1 to 1, so clamp first.

```python
import math

from vec2 import Vec2


def angle_between(a, b):
    c = a.dot(b) / (a.length() * b.length())
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


print(angle_between(Vec2(1, 0), Vec2(0, 1)), angle_between(Vec2(1, 0), Vec2(-1, 0)))
```

Output:

```text
90.0 180.0
```

**3.3** In screen coordinates a positive cross product means the target is clockwise, which is a positive rotation.

```python
import math

from vec2 import Vec2


def turn_towards(facing, to_target, max_turn):
    angle = math.atan2(facing.cross(to_target), facing.dot(to_target))  # signed angle
    return facing.rotated(max(-max_turn, min(max_turn, angle)))


facing, to_target = Vec2(1, 0), Vec2(0, 10)
for step in range(5):
    facing = turn_towards(facing, to_target, math.radians(30))
    print(f"step {step + 1}: facing angle {math.degrees(facing.angle()):5.1f} degrees")
```

Output:

```text
step 1: facing angle  30.0 degrees
step 2: facing angle  60.0 degrees
step 3: facing angle  90.0 degrees
step 4: facing angle  90.0 degrees
step 5: facing angle  90.0 degrees
```

The missile reaches 90° (pointing at the target) after three steps and then stays there.

**3.4** The wall runs along (1, 1), so a normal is (−1, 1)/√2.

```python
from vec2 import Vec2

normal = Vec2(-1, 1).normalized()
v = Vec2(200, -150).reflect(normal)
print(f"normal ({normal.x:.3f}, {normal.y:.3f}), new velocity ({v.x:.1f}, {v.y:.1f})")
```

Output:

```text
normal (-0.707, 0.707), new velocity (-150.0, 200.0)
```

**3.5** The fixed `t = 0.1` per frame gets much closer to the target at 120 FPS; the exponential form gives the same answer at both rates (here with a rate of 6.32 per second, which matches t = 0.1 per frame at 60 FPS).

```python
import math

for fps in (30, 120):
    a = b = 0.0
    dt = 1 / fps
    for _ in range(fps):
        a += (100 - a) * 0.1
        b += (100 - b) * (1 - math.exp(-6.32 * dt))
    print(f"{fps:3} FPS: fixed t {a:6.2f}, exponential {b:6.2f}")
```

Output:

```text
 30 FPS: fixed t  95.76, exponential  99.82
120 FPS: fixed t 100.00, exponential  99.82
```

## Chapter 4

**4.1** Rotating the scale matrix diag(2, 2) by 90° gives the columns (0, 2) and (−2, 0), so the matrix is

```text
| 0  -2  10 |
| 2   0   5 |
| 0   0   1 |
```

and (1, 0) goes to (0·1 − 2·0 + 10, 2·1 + 0·0 + 5) = (10, 7).

```python
import math

from mat3 import Mat3, fmt

print(fmt(Mat3.trs(10, 5, math.radians(90), 2, 2).apply(1, 0)))
```

Output:

```text
(10.0, 7.0)
```

**4.2**

```python
import math

from mat3 import Mat3, fmt

R30, R60, R90 = (Mat3.rotation(math.radians(d)) for d in (30, 60, 90))
print("30 then 60:", fmt((R60 @ R30).apply(1, 0)), " 90:", fmt(R90.apply(1, 0)))
print("60 then 30:", fmt((R30 @ R60).apply(1, 0)))
S = Mat3.scale(2, 1)
print("scale then rotate:", fmt((R90 @ S).apply(1, 0)), " rotate then scale:", fmt((S @ R90).apply(1, 0)))
```

Output:

```text
30 then 60: (0.0, 1.0)  90: (0.0, 1.0)
60 then 30: (0.0, 1.0)
scale then rotate: (0.0, 2.0)  rotate then scale: (0.0, 1.0)
```

**4.3**

```python
import math

from mat3 import Mat3, fmt


class Node:
    def __init__(self, x=0.0, y=0.0, angle=0.0, parent=None):
        self.x, self.y, self.angle, self.parent = x, y, angle, parent

    def world(self):
        local = Mat3.trs(self.x, self.y, math.radians(self.angle))
        return local if self.parent is None else self.parent.world() @ local


hull = Node(250, 100, 180)
turret = Node(0, 0, 90, parent=hull)
barrel = Node(30, 0, parent=turret)
flash = Node(20, 0, parent=barrel)
print("muzzle flash at", fmt(flash.world().apply(0, 0)))
```

Output:

```text
muzzle flash at (250.0, 50.0)
```

It matches the muzzle position from Section 4.7, as it should: the flash sits exactly where the muzzle point was.

**4.4**

```python
from mat3 import Mat3, fmt

w2s = Mat3.translation(320, 180) @ Mat3.scale(0.5) @ Mat3.translation(-800, -300)
print("world (800, 400) on screen:", fmt(w2s.apply(800, 400)))
print("click (320, 0) in world:", fmt(w2s.inverse().apply(320, 0)))
```

Output:

```text
world (800, 400) on screen: (320.0, 230.0)
click (320, 0) in world: (800.0, -60.0)
```

**4.5**

```python
import math


def quat(axis, deg):
    h = math.radians(deg) / 2
    return (math.cos(h), *(a * math.sin(h) for a in axis))


def rotate(q, v):
    w, ux, uy, uz = q
    vx, vy, vz = v
    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    dx, dy, dz = uy * cz - uz * cy, uz * cx - ux * cz, ux * cy - uy * cx
    return (vx + 2 * (w * cx + dx), vy + 2 * (w * cy + dy), vz + 2 * (w * cz + dz))


v = rotate(quat((0, 1, 0), 90), (0, 0, -1))
print("after y:", tuple(round(c, 3) + 0.0 for c in v))
v = rotate(quat((1, 0, 0), 90), v)
print("after x:", tuple(round(c, 3) + 0.0 for c in v))
```

Output:

```text
after y: (-1.0, 0.0, 0.0)
after x: (-1.0, 0.0, 0.0)
```

Turning 90° about y swings "forward" (0, 0, −1) round to (−1, 0, 0); the second turn is about the x axis, which that vector lies along, so it does not move.

## Chapter 5

**5.1** `InputMap` already handles this: the second key of an action that is already held does not report a new press.

```python
import pygame

from input_map import DEFAULT_BINDINGS, InputMap

inp = InputMap(dict(DEFAULT_BINDINGS, interact=[pygame.K_e, pygame.K_RETURN]))
presses = 0
for key in (pygame.K_e, pygame.K_RETURN):
    inp.begin_frame()
    inp.handle(pygame.event.Event(pygame.KEYDOWN, key=key))
    presses += "interact" in inp.pressed
print("interact pressed", presses, "time(s)")
```

Output:

```text
interact pressed 1 time(s)
```

**5.2**

```python
def move_x(held, order):
    """held: set of 'left'/'right'; order: keys in the order they were pressed."""
    for key in reversed(order):
        if key in held:
            return 1.0 if key == "right" else -1.0
    return 0.0


print(move_x({"left", "right"}, ["left", "right"]), move_x({"left", "right"}, ["right", "left"]),
      move_x({"left"}, ["right", "left"]))
```

Output:

```text
1.0 -1.0 -1.0
```

**5.3** The reading's length is √(0.15² + 0.15²) ≈ 0.212, which is outside a radial dead zone of 0.2, so it produces a small movement. An axial dead zone of 0.2 ignores each axis separately; both are 0.15, so it produces nothing. The two disagree exactly on diagonals, which is why axial dead zones feel sticky there.

**5.4** After k steps in the air the coyote timer holds 0.08 − k/60, which is positive while k < 4.8, so k can be at most 4. The player is last on the ground on step 2, so the latest press that works is on step 6, which is the one in the example. A press on step 7 fails:

```python
STEP, BUFFER, COYOTE = 1 / 60, 0.10, 0.08


def jumps(events):
    buf = coyote = 0.0
    for step, (ground, pressed) in enumerate(events):
        coyote = COYOTE if ground else max(0.0, coyote - STEP)
        buf = BUFFER if pressed else max(0.0, buf - STEP)
        if buf > 0 and coyote > 0:
            return step
    return None


for press_step in (6, 7):
    seq = [(True, False)] * 3 + [(False, False)] * (press_step - 3) + [(False, True)]
    print(f"press on step {press_step}: jump on step {jumps(seq)}")
```

Output:

```text
press on step 6: jump on step 6
press on step 7: jump on step None
```

**5.5**

```python
import math

import pygame

from input_map import InputMap

ARROWS = {"left": [pygame.K_LEFT], "right": [pygame.K_RIGHT], "up": [pygame.K_UP], "down": [pygame.K_DOWN]}
WASD = {"left": [pygame.K_a], "right": [pygame.K_d], "up": [pygame.K_w], "down": [pygame.K_s]}

pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
inp = InputMap({**ARROWS, "swap": [pygame.K_TAB]})
scheme, x, y, running = "arrows", 320.0, 180.0, True
while running:
    dt = clock.tick(60) / 1000
    inp.begin_frame()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        inp.handle(event)
    if "swap" in inp.pressed:
        scheme = "wasd" if scheme == "arrows" else "arrows"
        for action, keys in (WASD if scheme == "wasd" else ARROWS).items():
            inp.rebind(action, keys)
    dx, dy = inp.axis("left", "right"), inp.axis("up", "down")
    length = math.hypot(dx, dy)
    if length > 1:
        dx, dy = dx / length, dy / length
    x, y = x + dx * 200 * dt, y + dy * 200 * dt
    screen.fill((20, 24, 32))
    pygame.draw.circle(screen, (90, 200, 255), (int(x), int(y)), 14)
    pygame.display.flip()
pygame.quit()
```

## Chapter 6

**6.1**

```python
class Velocity:
    def __init__(self, vx):
        self.vx = vx

    def update(self, obj, dt):
        obj.x += self.vx * dt


class Bounce:
    def update(self, obj, dt):
        v = obj.get(Velocity)
        if obj.x < 0 or obj.x > 200:
            obj.x = min(max(obj.x, 0), 200)
            v.vx = -v.vx


class GameObject:
    def __init__(self, x, *components):
        self.x, self.components = x, list(components)

    def get(self, kind):
        return next(c for c in self.components if isinstance(c, kind))

    def update(self, dt):
        for c in self.components:
            c.update(self, dt)


ball = GameObject(0.0, Velocity(150.0), Bounce())
for half_second in range(1, 7):
    for _ in range(30):
        ball.update(1 / 60)
    print(f"t={half_second / 2:.1f}s x={ball.x:6.1f} vx={ball.get(Velocity).vx:+.0f}")
```

Output:

```text
t=0.5s x=  75.0 vx=+150
t=1.0s x= 150.0 vx=+150
t=1.5s x= 177.5 vx=-150
t=2.0s x= 102.5 vx=-150
t=2.5s x=  27.5 vx=-150
t=3.0s x=  45.0 vx=+150
```

**6.2**

```python
from dataclasses import dataclass

from ecs import Health, Name, World


@dataclass
class Hit:
    damage: int


def damage_system(world, dt):
    for e, hp, hit in list(world.query(Health, Hit)):
        hp.points -= hit.damage
        world.remove(e, Hit)


def death_system(world, dt):
    for e, hp in world.query(Health):
        if hp.points <= 0:
            world.destroy(e)


world = World()
world.systems = [damage_system, death_system]
crate = world.create(Name("crate"), Health(2))
world.add(crate, Hit(1))
world.update(1 / 60)
print("after one hit:", world.get(crate, Health))
world.add(crate, Hit(1))
world.update(1 / 60)
print("after two hits, crate exists:", world.has(crate, Name))
```

Output:

```text
after one hit: Health(points=1)
after two hits, crate exists: False
```

Note `list(...)` around the query: the system removes components from the store it is iterating, so it takes a snapshot first.

**6.3**

```python
from ecs import Lifetime, Position, Velocity, World


class Spawner:
    def __init__(self):
        self.timer, self.queue = 0.0, []

    def system(self, world, dt):
        self.timer += dt
        while self.timer >= 0.5:
            self.timer -= 0.5
            self.queue.append((Position(0, 0), Velocity(10, 0), Lifetime(1.0)))

    def flush(self, world):                          # called after all systems have run
        for components in self.queue:
            world.create(*components)
        self.queue.clear()


def lifetime_system(world, dt):
    for e, life in world.query(Lifetime):
        life.seconds -= dt
        if life.seconds <= 1e-9:
            world.destroy(e)


world, spawner = World(), Spawner()
world.systems = [spawner.system, lifetime_system]
for step in range(1, 121):
    world.update(1 / 60)
    spawner.flush(world)
    if step % 30 == 0:
        print(f"t={step / 60:.1f}s: {len(world.stores.get(Position, {}))} entities")
```

Output:

```text
t=0.5s: 0 entities
t=1.0s: 1 entities
t=1.5s: 2 entities
t=2.0s: 2 entities
```

After the first second the count holds steady at two: one new entity every half second, each living one second. (The tiny tolerance `1e-9` absorbs floating-point rounding in the repeated subtraction of 1/60.)

**6.4**

```python
class Pool:
    def __init__(self, factory, size):
        self.items = []
        for i in range(size):
            item = factory()
            item.pool_index = i
            self.items.append(item)
        self.free = list(range(size))

    def acquire(self):
        return self.items[self.free.pop()] if self.free else None

    def release(self, item):
        self.free.append(item.pool_index)          # constant time: no search


class Bullet:
    pass


pool = Pool(Bullet, 2)
a = pool.acquire()
pool.release(a)
print("reused:", pool.acquire() is a)
```

Output:

```text
reused: True
```

**6.5** The movement system does not see an entity without `Velocity`, because its query requires both components.

```python
from ecs import Name, Position, Velocity, World


def query_excluding(world, kinds, exclude):
    for row in world.query(*kinds):
        if not any(world.has(row[0], k) for k in exclude):
            yield row


world = World()
world.create(Name("tree"), Position(5, 5))
world.create(Name("bird"), Position(0, 0), Velocity(3, 0))
moving = [world.get(e, Name).text for e, _, _ in world.query(Position, Velocity)]
frozen = [n.text for _, n, _ in query_excluding(world, (Name, Position), exclude=(Velocity,))]
print("movement system sees:", moving, "| frozen:", frozen)
```

Output:

```text
movement system sees: ['bird'] | frozen: ['tree']
```

## Chapter 7

**7.1**

```python
from enum import Enum, auto


class S(Enum):
    STANDING = auto()
    RUNNING = auto()
    DUCKING = auto()
    JUMPING = auto()


def next_state(state, event):
    match state, event:
        case S.STANDING, "move":
            return S.RUNNING
        case S.RUNNING, "stop":
            return S.STANDING
        case (S.STANDING | S.RUNNING), "jump":
            return S.JUMPING
        case (S.STANDING | S.RUNNING), "down":
            return S.DUCKING
        case S.DUCKING, "up":
            return S.STANDING
        case S.JUMPING, "land":
            return S.STANDING
        case _:
            return state


state = S.STANDING
for event in ["move", "jump", "land", "move", "down", "up", "move", "stop"]:
    state = next_state(state, event)
    print(f"{event:5} -> {state.name}")
```

Output:

```text
move  -> RUNNING
jump  -> JUMPING
land  -> STANDING
move  -> RUNNING
down  -> DUCKING
up    -> STANDING
move  -> RUNNING
stop  -> STANDING
```

The `|` in `case (S.STANDING | S.RUNNING), "jump"` matches either state, so shared transitions are written once.

**7.2**

```python
from fsm import State, StateMachine


class Locked(State):
    name = "locked"

    def update(self, door, dt):
        if door.player_has_key:
            print("  click")
            return Closed()


class Closed(State):
    name = "closed"

    def update(self, door, dt):
        if door.player_near:
            return Opening()


class Opening(State):
    name = "opening"

    def update(self, door, dt):
        door.openness = min(1.0, door.openness + dt / 0.5)
        if door.openness >= 1.0:
            return Open()


class Open(State):
    name = "open"


class Door:
    def __init__(self):
        self.openness, self.player_near, self.player_has_key = 0.0, True, False
        self.fsm = StateMachine(self, Locked())


door = Door()
for t in range(6):
    door.player_has_key = t >= 2                       # the key is found partway through
    door.fsm.update(0.25)
    print(f"t={t * 0.25:.2f}s {door.fsm.current.name:8} openness={door.openness:.2f}")
```

Output:

```text
t=0.00s locked   openness=0.00
t=0.25s locked   openness=0.00
  click
t=0.50s closed   openness=0.00
t=0.75s opening  openness=0.00
t=1.00s opening  openness=0.50
t=1.25s open     openness=1.00
```

**7.3**

```python
class TransitionTable:
    def __init__(self, rows):
        self.table = {}
        for src, event, dst in rows:
            if (src, event) in self.table:
                raise ValueError(f"duplicate transition: {src} on {event}")
            self.table[src, event] = dst

    def next_state(self, state, event):
        return self.table.get((state, event), state)


fsm = TransitionTable([
    ("standing", "jump", "jumping"), ("standing", "down", "ducking"),
    ("ducking", "up", "standing"), ("ducking", "jump", "sliding"),
    ("jumping", "apex", "falling"), ("falling", "land", "standing"),
    ("sliding", "slide_done", "ducking"),
])
state = "standing"
for e in ["down", "jump", "slide_done", "up", "jump", "apex", "land"]:
    state = fsm.next_state(state, e)
print("final state:", state)
try:
    TransitionTable([("a", "go", "b"), ("a", "go", "c")])
except ValueError as error:
    print("rejected:", error)
```

Output:

```text
final state: standing
rejected: duplicate transition: a on go
```

**7.4** With the game, the pause menu and an options screen open, `describe()` prints `playing(score=20) > paused > options`: the whole stack, bottom first. Add an `Options` scene whose `handle` pops on its "back" event, and have `Paused.handle` push it on an "options" event.

```python
stack = ["playing(score=20)"]
for action, scene in [("push", "paused"), ("push", "options")]:
    stack.append(scene)
print(" > ".join(stack))
stack.pop()                       # 'back' from options
print(" > ".join(stack))
```

Output:

```text
playing(score=20) > paused > options
playing(score=20) > paused
```

**7.5** Each phase checks only the threshold for the next phase, so a big hit moves one phase per update; the machine then moves again on the next update. Because transitions only go forward, each phase is entered exactly once.

```python
from fsm import State, StateMachine


class Phase(State):
    def enter(self, boss):
        print(f"  enter {self.name} at {boss.health}%")


class Phase1(Phase):
    name = "phase 1"

    def update(self, boss, dt):
        if boss.health < 66:
            return Phase2()


class Phase2(Phase):
    name = "phase 2"

    def update(self, boss, dt):
        if boss.health < 33:
            return Phase3()


class Phase3(Phase):
    name = "phase 3"


class Boss:
    def __init__(self):
        self.health = 100
        self.fsm = StateMachine(self, Phase1())


boss = Boss()
for damage in (30, 50, 0, 10):          # 100 -> 70 -> 20 -> 20 -> 10
    boss.health -= damage
    boss.fsm.update(0.1)
print("final:", boss.fsm.current.name)
```

Output:

```text
  enter phase 1 at 100%
  enter phase 2 at 20%
  enter phase 3 at 20%
final: phase 3
```

## Chapter 8

**8.1**

```python
def point_in_aabb(px, py, box):
    x, y, w, h = box
    return x <= px < x + w and y <= py < y + h


def point_in_circle(px, py, circle):
    cx, cy, r = circle
    return (px - cx) ** 2 + (py - cy) ** 2 <= r * r


buttons = {"play": (200, 80, 120, 30), "options": (200, 120, 120, 30), "quit": (200, 160, 120, 30)}
print("clicked:", [name for name, box in buttons.items() if point_in_aabb(210, 95, box)])
print("inside a round button:", point_in_circle(210, 95, (215, 100, 10)))
```

Output:

```text
clicked: ['play']
inside a round button: True
```

**8.2** If the point is on the same side of all three edges, the three cross products have the same sign. A point exactly on an edge gives a zero; this version counts it as inside.

```python
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def point_in_triangle(p, a, b, c):
    d1, d2, d3 = cross(a, b, p), cross(b, c, p), cross(c, a, p)
    has_neg = d1 < 0 or d2 < 0 or d3 < 0
    has_pos = d1 > 0 or d2 > 0 or d3 > 0
    return not (has_neg and has_pos)


tri = ((0, 0), (10, 0), (0, 10))
print(point_in_triangle((2, 2), *tri), point_in_triangle((8, 8), *tri), point_in_triangle((5, 0), *tri))
```

Output:

```text
True False True
```

**8.3** With an unnormalised direction equal to the whole step, t is the fraction of the step at which the ray hits: t = 100/300 ≈ 0.333, between 0 and 1, so the bullet hits the wall this step, at (0, 50) + 0.333 × (300, 0) = (100, 50).

```python
from collide import ray_aabb

t = ray_aabb(0, 50, 300, 0, (100, 0, 20, 80))
print(f"t = {t:.3f}, hit during this step: {0 <= t <= 1}, hit point ({0 + 300 * t:.0f}, 50)")
print("a wall at x = 400 is not reached this step:", ray_aabb(0, 50, 300, 0, (400, 0, 20, 80)))
```

Output:

```text
t = 0.333, hit during this step: True, hit point (100, 50)
a wall at x = 400 is not reached this step: 1.3333333333333333
```

For the far wall `ray_aabb` returns t ≈ 1.33, larger than 1, so the wall is beyond this step's movement.

**8.4** The grid trades two costs. Tiny cells test the fewest pairs, because only circles that nearly touch share a cell, but each circle is written into about nine cells on average here, so building the grid and checking for duplicates becomes the main cost. Huge cells are cheap to fill but put many unrelated circles together, so the pair count climbs towards brute force (500 circles make 124,750 pairs). Cells about the size of a typical object keep both costs small.

```python
import random
from collections import defaultdict
from itertools import combinations

rng = random.Random(42)
circles = [(rng.uniform(0, 1600), rng.uniform(0, 900), rng.uniform(5, 15)) for _ in range(500)]
for cell in (10, 40, 200):
    grid = defaultdict(list)
    for i, (x, y, r) in enumerate(circles):
        for gx in range(int((x - r) // cell), int((x + r) // cell) + 1):
            for gy in range(int((y - r) // cell), int((y + r) // cell) + 1):
                grid[gx, gy].append(i)
    pairs = {tuple(sorted(p)) for m in grid.values() for p in combinations(m, 2)}
    entries = sum(len(m) for m in grid.values())
    print(f"cell {cell:3}: {entries:5} grid entries, {len(pairs):5} pairs tested")
```

Output:

```text
cell  10:  4672 grid entries,   217 pairs tested
cell  40:  1174 grid entries,   579 pairs tested
cell 200:   610 grid entries,  4628 pairs tested
```

**8.5**

```python
PLAYER, ENEMY, BULLET, PICKUP = 1, 2, 4, 8


def should_test(a, b):
    return bool(a["mask"] & b["layer"]) and bool(b["mask"] & a["layer"])


player = {"layer": PLAYER, "mask": ENEMY | PICKUP}
enemy = {"layer": ENEMY, "mask": PLAYER | BULLET}
bullet = {"layer": BULLET, "mask": ENEMY}
coin = {"layer": PICKUP, "mask": PLAYER}
for name, other in [("enemy", enemy), ("player", player), ("coin", coin)]:
    print(f"bullet vs {name:6}: {should_test(bullet, other)}")
```

Output:

```text
bullet vs enemy : True
bullet vs player: False
bullet vs coin  : False
```

## Chapter 9

**9.1** Put the heavier ball on the left, so the normal from b to a points left, (−1, 0). The relative speed along the normal is (3 − (−3)) × (−1) = −6, the total inverse mass is ½ + 1 = 1.5, and the impulse is j = (1 + 1) × 6 / 1.5 = 8. Ball a changes velocity by −8 × ½ = −4 (to −1), and ball b by +8 × 1 (to +5). Momentum: 2 × 3 + 1 × (−3) = 3 before and 2 × (−1) + 1 × 5 = 3 after. Kinetic energy: ½·2·9 + ½·1·9 = 13.5 before and ½·2·1 + ½·1·25 = 13.5 after.

```python
from impulse import body, momentum, resolve

a, b = body(0.0, 3.0, 2), body(1.9, -3.0, 1)       # overlapping by 0.1 (both radius 1)
ke = lambda *bs: sum(0.5 / x["inv_mass"] * x["vx"] ** 2 for x in bs)
print(f"before: momentum {momentum(a, b):.1f}, kinetic energy {ke(a, b):.1f}")
resolve(a, b, -1.0, 0.0, 0.1, restitution=1.0)
print(f"after:  a.vx {a['vx']:.1f}, b.vx {b['vx']:.1f}, momentum {momentum(a, b):.1f}, "
      f"kinetic energy {ke(a, b):.1f}")
```

Output:

```text
before: momentum 3.0, kinetic energy 13.5
after:  a.vx -1.0, b.vx 5.0, momentum 3.0, kinetic energy 13.5
```

**9.2** The height after each bounce is v² / (2g), where v is the speed leaving the floor. Each bounce multiplies that speed by e, so it multiplies the height by e² = 0.36. The simulated ratios are close to 0.36 rather than exact, because a fixed step lands a little below the floor before the bounce is detected.

```python
G, E, STEP = 900.0, 0.6, 1 / 120
y, vy = 100.0, 0.0                       # height above the floor, upward speed
peaks, rising = [], False
for _ in range(int(5 / STEP)):
    vy -= G * STEP                       # semi-implicit Euler (Section 2.6)
    y += vy * STEP
    if y < 0:
        y, vy, rising = 0.0, -vy * E, True
    elif rising and vy <= 0:             # the top of a bounce
        peaks.append(y)
        rising = False
    if len(peaks) == 3:
        break
print("bounce heights:", [round(h, 1) for h in peaks])
print("ratios:", [round(peaks[i + 1] / peaks[i], 3) for i in range(2)], " e squared:", E * E)
```

Output:

```text
bounce heights: [35.4, 12.2, 4.0]
ratios: [0.344, 0.328]  e squared: 0.36
```

**9.3** The friction impulse acts along the surface, against the sliding. It tries to stop the tangential motion completely, but it may not be larger than μ times the normal impulse, which is the "Coulomb" limit. Because the normal impulse each step equals the weight times the step, the box slows by about μg per second, so it should stop after v / (μg) seconds: 0.28 s for μ = 0.8 and 2.2 s for μ = 0.1.

```python
import math


def resolve_with_friction(a, b, nx, ny, depth, restitution=0.0, mu=0.5, correction=0.8):
    total = a["inv_mass"] + b["inv_mass"]
    if total == 0:
        return
    share = depth * correction / total
    for body, sign in ((a, 1), (b, -1)):
        body["x"] += sign * nx * share * body["inv_mass"]
        body["y"] += sign * ny * share * body["inv_mass"]
    rvx, rvy = a["vx"] - b["vx"], a["vy"] - b["vy"]
    v_rel = rvx * nx + rvy * ny
    if v_rel > 0:
        return
    j = -(1 + restitution) * v_rel / total
    # tangent: the part of the relative velocity that is not along the normal
    tx, ty = rvx - v_rel * nx, rvy - v_rel * ny
    length = math.hypot(tx, ty)
    jt = 0.0
    if length > 1e-9:
        tx, ty = tx / length, ty / length
        jt = -(rvx * tx + rvy * ty) / total       # the impulse that would stop the sliding
        jt = max(-mu * j, min(mu * j, jt))        # Coulomb limit
    for body, sign in ((a, 1), (b, -1)):
        body["vx"] += sign * (nx * j + tx * jt) * body["inv_mass"]
        body["vy"] += sign * (ny * j + ty * jt) * body["inv_mass"]


G, STEP, FLOOR = 900.0, 1 / 120, 100.0
for mu in (0.8, 0.1):
    box = {"x": 0.0, "y": FLOOR, "vx": 200.0, "vy": 0.0, "inv_mass": 1.0}
    floor = {"x": 0.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "inv_mass": 0.0}
    t = 0.0
    while box["vx"] > 0.01 and t < 5:
        box["vy"] += G * STEP                      # y grows downwards here
        box["x"] += box["vx"] * STEP
        box["y"] += box["vy"] * STEP
        if box["y"] > FLOOR:                       # resting on the floor: normal points up
            resolve_with_friction(box, floor, 0.0, -1.0, box["y"] - FLOOR, mu=mu)
        t += STEP
    print(f"mu {mu}: stopped after {t:.2f} s, slid {box['x']:.0f} px")
```

Output:

```text
mu 0.8: stopped after 0.28 s, slid 29 px
mu 0.1: stopped after 2.22 s, slid 223 px
```

The simulated times match v / (μg), and the distances are close to v² / (2μg), which predicts 28 px and 222 px.

**9.4** The jump height is v² / (2g) = 250² / 1800 ≈ 34.7 pixels. A one-tile ledge is 16 pixels high, so the feet clear it easily. A three-tile ledge is 48 pixels high, which is more than the jump can reach, so the player keeps jumping against the wall. The code repeats the `Player` class from Section 9.7 with a level that can be rebuilt for each ledge height.

```python
TILE, GRAVITY, STEP = 16, 900.0, 1 / 60


def make_level(ledge_tiles):
    rows = []
    for row in range(6):
        if row == 5:
            rows.append("#" * 20)                                  # the floor
        elif row >= 5 - ledge_tiles:
            rows.append("." * 8 + "#" * 12)                        # the ledge, from column 8
        else:
            rows.append("." * 20)
    return rows


def solid_tiles_near(level, x, y, w, h):
    for row in range(int(y // TILE), int((y + h) // TILE) + 1):
        for col in range(int(x // TILE), int((x + w) // TILE) + 1):
            if 0 <= row < len(level) and 0 <= col < len(level[0]) and level[row][col] == "#":
                yield (col * TILE, row * TILE, TILE, TILE)


def overlaps(x, y, w, h, t):
    tx, ty, tw, th = t
    return x < tx + tw and tx < x + w and y < ty + th and ty < y + h


class Player:
    W, H = 12, 14

    def __init__(self, level, x, y):
        self.level, self.x, self.y, self.vx, self.vy = level, x, y, 0.0, 0.0
        self.on_ground = False

    def move(self, dt):
        self.x += self.vx * dt
        for t in solid_tiles_near(self.level, self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                self.x = t[0] - self.W if self.vx > 0 else t[0] + t[2]
                self.vx = 0.0
        self.y += self.vy * dt
        self.on_ground = False
        for t in solid_tiles_near(self.level, self.x, self.y, self.W, self.H):
            if overlaps(self.x, self.y, self.W, self.H, t):
                if self.vy > 0:
                    self.y, self.on_ground = t[1] - self.H, True
                elif self.vy < 0:
                    self.y = t[1] + t[3]
                self.vy = 0.0


print(f"jump height: {250 ** 2 / (2 * GRAVITY):.1f} px")
for ledge in (1, 3):
    level = make_level(ledge)
    p = Player(level, 20, 5 * TILE - Player.H)
    for _ in range(120):                                       # two seconds
        p.vx = 120.0
        near_wall = 0 <= 8 * TILE - (p.x + p.W) < 30
        if p.on_ground and near_wall:
            p.vy = -250.0                                      # jump
        p.vy += GRAVITY * STEP
        p.move(STEP)
    top = (5 - ledge) * TILE
    standing_on_ledge = p.on_ground and p.y + p.H == top
    print(f"{ledge}-tile ledge (top at y={top}): player at x={p.x:5.1f}, standing on the ledge: {standing_on_ledge}")
```

Output:

```text
jump height: 34.7 px
1-tile ledge (top at y=64): player at x=260.0, standing on the ledge: True
3-tile ledge (top at y=32): player at x=116.0, standing on the ledge: False
```

**9.5** The spatial hash version puts each ball into the cells its box covers and tests only pairs that share a cell, skipping repeats with a set. Both versions must find the same contacts, which the code checks. To keep the run short it times 60 steps of the collision pass rather than 300; the ratios between the versions do not depend on the number of steps.

```python
import math
import random
import time
from collections import defaultdict
from itertools import combinations


def make_balls(n, seed=3):
    rng = random.Random(seed)
    return [(rng.uniform(0, 640), rng.uniform(0, 360), rng.uniform(4, 9)) for _ in range(n)]


def touching(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]) < a[2] + b[2]


def contacts_every_pair(balls):
    return {(i, j) for i, j in combinations(range(len(balls)), 2) if touching(balls[i], balls[j])}


def contacts_hashed(balls, cell=20):
    grid = defaultdict(list)
    for i, (x, y, r) in enumerate(balls):
        for gx in range(int((x - r) // cell), int((x + r) // cell) + 1):
            for gy in range(int((y - r) // cell), int((y + r) // cell) + 1):
                grid[gx, gy].append(i)
    found = set()
    for members in grid.values():
        for i, j in combinations(members, 2):
            if (i, j) not in found and touching(balls[i], balls[j]):
                found.add((i, j))
    return found


results = {}
for n in (25, 100, 400):
    balls = make_balls(n)
    same = contacts_every_pair(balls) == contacts_hashed(balls)
    for name, fn in (("pairs", contacts_every_pair), ("hash", contacts_hashed)):
        start = time.perf_counter()
        for _ in range(60):
            fn(balls)
        results[n, name] = time.perf_counter() - start
    print(f"{n:3} balls: same contacts found: {same}")
print("hash faster at 400 balls:", results[400, "hash"] < results[400, "pairs"])
print("pairs grows more than 100x from 25 to 400 balls:",
      results[400, "pairs"] / results[25, "pairs"] > 100)
```

Output:

```text
 25 balls: same contacts found: True
100 balls: same contacts found: True
400 balls: same contacts found: True
hash faster at 400 balls: True
pairs grows more than 100x from 25 to 400 balls: True
```

On the machine used for this book, 60 steps took about 3 ms with every pair and 2 ms with the hash at 25 balls, 61 ms and 8 ms at 100 balls, and 790 ms and 32 ms at 400 balls. Every-pair time grows with the square of the number of balls (16 times the balls, about 240 times the time), while the hash grows roughly in proportion. At 25 balls the difference hardly matters; at 400 the hash is about 25 times faster.

## Chapter 10

**10.1** World to screen is (wx − x) × zoom + half the view: (520 − 500) × 2 + 320 = 360 and (280 − 300) × 2 + 180 = 140. Under the top-left corner is (0 − 320) / 2 + 500 = 340 and (0 − 180) / 2 + 300 = 210.

```python
from camera import Camera2D

cam = Camera2D(640, 360, x=500, y=300, zoom=2)
print("world (520, 280) appears at", cam.world_to_screen(520, 280))
print("a click at (0, 0) is world point", cam.screen_to_world(0, 0))
for p in [(520, 280), (0, 0), (1234.5, -77.25)]:
    back = cam.screen_to_world(*cam.world_to_screen(*p))
    print(p, "->", back, "round trip ok:", all(abs(u - v) < 1e-9 for u, v in zip(p, back)))
```

Output:

```text
world (520, 280) appears at (360.0, 140.0)
a click at (0, 0) is world point (340.0, 210.0)
(520, 280) -> (520.0, 280.0) round trip ok: True
(0, 0) -> (0.0, 0.0) round trip ok: True
(1234.5, -77.25) -> (1234.5, -77.25) round trip ok: True
```

**10.2** While the player runs at 200 pixels per second, the look-ahead target is 60 pixels in front. Smoothing the look-ahead separately stops the camera from lurching forward the moment the player starts or stops, so the lead builds up and fades out over about half a second.

```python
import math

from camera import Camera2D

cam = Camera2D(320, 180, x=100, y=100)
dt, player_x, look = 1 / 60, 100.0, 0.0
for frame in range(1, 61):
    vx = 200.0 if frame <= 30 else 0.0
    player_x += vx * dt
    look += (vx * 0.3 - look) * (1 - math.exp(-4 * dt))        # smoothed look-ahead
    cam.follow(player_x + look, 100, dt, rate=8.0)
    if frame % 10 == 0:
        print(f"frame {frame:2}: player {player_x:6.1f}  camera {cam.x:6.1f}  "
              f"camera ahead by {cam.x - player_x:5.1f}")
```

Output:

```text
frame 10: player  133.3  camera  131.3  camera ahead by  -2.0
frame 20: player  166.7  camera  178.2  camera ahead by  11.5
frame 30: player  200.0  camera  222.4  camera ahead by  22.4
frame 40: player  200.0  camera  231.0  camera ahead by  31.0
frame 50: player  200.0  camera  221.0  camera ahead by  21.0
frame 60: player  200.0  camera  212.2  camera ahead by  12.2
```

Compared with the dead-zone example in Section 10.2, where the player ran towards the edge of the screen, here the camera moves ahead of the player, so the player sees more of what is coming.

**10.3** Find the world point under the screen position, change the zoom, find the world point now under that position, and move the camera by the difference.

```python
from camera import Camera2D


def zoom_at(cam, sx, sy, new_zoom):
    before = cam.screen_to_world(sx, sy)
    cam.zoom = new_zoom
    after = cam.screen_to_world(sx, sy)
    cam.x += before[0] - after[0]
    cam.y += before[1] - after[1]


cam = Camera2D(640, 360, x=400, y=200, zoom=1)
mouse = (500, 90)
before = cam.screen_to_world(*mouse)
zoom_at(cam, *mouse, 2.5)
after = cam.screen_to_world(*mouse)
print("under the mouse before:", before, " after:", tuple(round(v, 9) for v in after))
print("camera moved to", (round(cam.x, 2), round(cam.y, 2)), "zoom", cam.zoom)
```

Output:

```text
under the mouse before: (580.0, 110.0)  after: (580.0, 110.0)
camera moved to (508.0, 146.0) zoom 2.5
```

**10.4** With trauma cubed, small amounts of trauma give much smaller offsets, so the shake is just as violent at the start but dies away sooner and more sharply. It reads as a harder, shorter hit. Squared gives a longer, softer tail.

```python
import math

from camera import Camera2D


class Shake:
    def __init__(self, power, max_offset=12.0, decay=1.5):
        self.power, self.trauma, self.max_offset, self.decay, self.time = power, 0.0, max_offset, decay, 0.0

    def update(self, cam, dt):
        self.time += dt
        self.trauma = max(0.0, self.trauma - self.decay * dt)
        amount = self.trauma ** self.power
        cam.shake_x = self.max_offset * amount * (math.sin(self.time * 37.0) * 0.6 + math.sin(self.time * 71.0 + 1.3) * 0.4)
        cam.shake_y = self.max_offset * amount * (math.sin(self.time * 43.0 + 2.1) * 0.6 + math.sin(self.time * 89.0 + 0.4) * 0.4)


print("largest offset in each sixth of a second (px):")
for power in (2, 3):
    cam, shake = Camera2D(320, 180), Shake(power)
    shake.trauma = 0.8
    row = []
    for window in range(6):
        biggest = 0.0
        for _ in range(10):
            shake.update(cam, 1 / 60)
            biggest = max(biggest, abs(cam.shake_x), abs(cam.shake_y))
        row.append(f"{biggest:5.2f}")
    print(f"trauma ** {power}:", " ".join(row))
```

Output:

```text
largest offset in each sixth of a second (px):
trauma ** 2:  5.89  2.45  0.62  0.00  0.00  0.00
trauma ** 3:  4.27  1.22  0.16  0.00  0.00  0.00
```

**10.5** The focal length is (360 / 2) / tan(30°) ≈ 311.77 pixels. An object of height h at distance z is focal × h / z pixels tall, so 311.77 × 1.8 / z = 100 gives z = 311.77 × 1.8 / 100 ≈ 5.61 metres.

```python
import math


def project(x, y, z, fov_deg=60, screen_w=640, screen_h=360):
    focal = (screen_h / 2) / math.tan(math.radians(fov_deg) / 2)
    return screen_w / 2 + focal * x / z, screen_h / 2 - focal * y / z


focal = 180 / math.tan(math.radians(30))
z = focal * 1.8 / 100
feet, head = project(0, 0, z), project(0, 1.8, z)
print(f"focal length {focal:.2f} px, distance {z:.2f} m, height on screen {feet[1] - head[1]:.1f} px")
```

Output:

```text
focal length 311.77 px, distance 5.61 m, height on screen 100.0 px
```

## Chapter 11

**11.1**

```python
def over_black(rgb, alpha):
    return tuple(round(c * alpha / 255 + 0 * (1 - alpha / 255)) for c in rgb)


print("blue at alpha 128 over black:", over_black((0, 0, 255), 128))
print("orange at alpha 64 over black:", over_black((255, 160, 0), 64))
```

Output:

```text
blue at alpha 128 over black: (0, 0, 128)
orange at alpha 64 over black: (64, 40, 0)
```

The first result matches the pixel (0, 0, 128) that pygame produced at (60, 40) in Section 11.1.

**11.2** Add up the durations until the running total passes the time within the loop.

```python
def frame_index_timed(time_s, durations, loop=True):
    total = sum(durations)
    t = time_s % total if loop else min(time_s, total - 1e-9)
    for i, d in enumerate(durations):
        if t < d:
            return i
        t -= d
    return len(durations) - 1


walk = [0.1, 0.1, 0.3, 0.1]
print([frame_index_timed(round(k * 0.05, 2), walk) for k in range(21)])
```

Output:

```text
[0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 0, 0, 0, 1, 2, 2, 2, 2, 2]
```

The third frame (index 2) is held for six samples, 0.3 seconds, in each 0.6-second cycle. The `round` keeps sums like 0.05 × 3 from landing just below a frame boundary.

**11.3** Sort the sprites by their y position (their feet) before drawing, so lower sprites are drawn last and appear in front.

```python
import pygame

from sprites import AnimatedSprite, make_sheet

pygame.init()
sheet = make_sheet()
a, b = AnimatedSprite(sheet, 4, fps=10), AnimatedSprite(sheet, 4, fps=10)
a.name, b.name = "guard", "follower"
a.x, a.y = 160, 100
screen = pygame.Surface((320, 180))
for step in range(5):
    b.x, b.y = 150 + step * 5, 80 + step * 10          # the follower walks down past the guard
    order = sorted([a, b], key=lambda s: s.y)
    for s in order:
        s.draw(screen)
    print(f"follower y={b.y:3}: drawn first -> last: {[s.name for s in order]}")
```

Output:

```text
follower y= 80: drawn first -> last: ['follower', 'guard']
follower y= 90: drawn first -> last: ['follower', 'guard']
follower y=100: drawn first -> last: ['guard', 'follower']
follower y=110: drawn first -> last: ['guard', 'follower']
follower y=120: drawn first -> last: ['guard', 'follower']
```

When the two have the same y, `sorted` keeps their original order, which avoids flicker as long as the list order stays the same between frames.

**11.4** The pool is a fixed list of particle objects with an `alive` flag. Emitting takes the first dead particle; when all 300 are alive, new particles are simply not emitted.

```python
import random


class Particle:
    __slots__ = ("alive", "x", "y", "vx", "vy", "age", "size")

    def __init__(self):
        self.alive = False


class ParticlePool:
    def __init__(self, size=300, lifetime=1.0, gravity=400.0, seed=1):
        self.items = [Particle() for _ in range(size)]
        self.lifetime, self.gravity, self.rng = lifetime, gravity, random.Random(seed)

    def emit(self, x, y, count):
        for p in self.items:
            if count == 0:
                return
            if not p.alive:
                p.alive, p.x, p.y, p.age = True, x, y, 0.0
                p.vx, p.vy = self.rng.uniform(-80, 80), self.rng.uniform(-200, -50)
                p.size = 4.0
                count -= 1

    def update(self, dt):
        for p in self.items:
            if p.alive:
                p.age += dt
                if p.age >= self.lifetime:
                    p.alive = False                          # back to the pool
                    continue
                p.vy += self.gravity * dt
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.size = 4.0 * (1 - p.age / self.lifetime)   # shrink over the lifetime

    def live(self):
        return sum(p.alive for p in self.items)


pool = ParticlePool()
counts = []
for frame in range(1, 121):
    pool.emit(160, 90, 5)
    pool.update(1 / 60)
    counts.append(pool.live())
print("first ten frames:", counts[:10])
print("after two seconds:", counts[-1], "live (the pool holds 300)")
```

Output:

```text
first ten frames: [5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
after two seconds: 295 live (the pool holds 300)
```

Five particles a frame for a one-second lifetime means about 300 alive at once, so this emitter almost exactly fills the pool; a faster emitter would need a bigger pool or would drop particles.

**11.5** The off-screen version keeps every pixel the same size: each low-resolution pixel becomes a sharp 3×3 block, so pixel art stays crisp and consistent. Drawing at full size with bigger shapes gives smooth diagonals and circles at the high resolution, which mixes fine and coarse pixels and no longer looks like pixel art. The off-screen surface is better for pixel art; drawing at full resolution is better for smooth vector-style games. The check below confirms the scaled image is made of 3×3 blocks.

```python
import pygame

pygame.init()
small = pygame.Surface((320, 180))
small.fill((20, 22, 30))
pygame.draw.circle(small, (240, 170, 80), (160, 90), 20)
pygame.draw.line(small, (120, 200, 255), (10, 170), (310, 10))
big = pygame.transform.scale(small, (960, 540))       # nearest-neighbour: blocky, sharp

sharp = all(len({tuple(big.get_at((3 * x + dx, 3 * y + dy))) for dx in range(3) for dy in range(3)}) == 1
            for x in range(0, 320, 7) for y in range(0, 180, 7))
print("scaled size:", big.get_size(), "| every sampled pixel is a 3x3 block:", sharp)
```

Output:

```text
scaled size: (960, 540) | every sampled pixel is a 3x3 block: True
```

`pygame.transform.scale` copies pixels without blending them, which is what pixel art needs; `pygame.transform.smoothscale` would blur the blocks.

## Chapter 12

**12.1** Bytes = seconds × samples per second × bytes per sample × channels.

```python
mono = 60 * 48_000 * 2 * 1
stereo = 60 * 44_100 * 2 * 2
print(f"16-bit mono, 48 kHz:     {mono:,} bytes ({mono / 2**20:.1f} MiB)")
print(f"16-bit stereo, 44.1 kHz: {stereo:,} bytes ({stereo / 2**20:.1f} MiB)")
```

Output:

```text
16-bit mono, 48 kHz:     5,760,000 bytes (5.5 MiB)
16-bit stereo, 44.1 kHz: 10,584,000 bytes (10.1 MiB)
```

**12.2** Joining two arrays plays one note after the other. For a sweep, you cannot just put a changing frequency into sin(2π f t): the phase must be added up sample by sample, or the pitch jumps around. The code keeps a running phase.

```python
import array
import math

import pygame

from synth import RATE, tone


def sweep(f0, f1, seconds, volume=0.5, fade=0.01):
    n, fade_n = int(RATE * seconds), int(RATE * fade)
    samples, phase = array.array("h"), 0.0
    for i in range(n):
        freq = f0 + (f1 - f0) * i / n                      # falls steadily from f0 to f1
        phase += 2 * math.pi * freq / RATE
        envelope = min(1.0, i / fade_n, (n - i) / fade_n)
        samples.append(int(volume * envelope * 32767 * math.sin(phase)))
    return samples


pygame.mixer.pre_init(RATE, -16, 1)
pygame.init()
coin = tone(988, 0.08) + tone(1319, 0.2)
hurt = sweep(600, 150, 0.25)
for name, samples in (("coin", coin), ("hurt", hurt)):
    sound = pygame.mixer.Sound(buffer=samples)
    print(f"{name}: {len(samples)} samples, {sound.get_length():.3f} s, playing: {sound.play() is not None}")
```

Output:

```text
coin: 12348 samples, 0.280 s, playing: True
hurt: 11025 samples, 0.250 s, playing: True
```

**12.3** Pick from the variants that are not the last one. With only one variant there is no choice, so return it.

```python
import random

rng = random.Random(5)


def pick_variant(variants, last):
    choices = [v for v in variants if v != last] or variants
    return rng.choice(choices)


picks, last = [], None
for _ in range(20):
    last = pick_variant(["step1", "step2", "step3"], last)
    picks.append(last[-1])
print("picks:", " ".join(picks))
print("never the same twice in a row:", all(a != b for a, b in zip(picks, picks[1:])))
```

Output:

```text
picks: 3 2 3 1 3 1 2 1 2 3 2 1 3 1 2 1 2 3 2 1
never the same twice in a row: True
```

**12.4** Sound pressure falls with distance as 1/r, which is 6 dB quieter for each doubling, so the inverse curve sounds more natural: loud close up with a long, quiet tail. It never reaches zero by itself, though, so it needs the cut at `max_dist`, which makes the sound vanish suddenly from 0.125 to 0. The linear curve is easier to control: it reaches zero exactly at `max_dist`, and a designer can predict its value at any distance.

```python
def linear(d, min_dist=100.0, max_dist=800.0):
    if d >= max_dist:
        return 0.0
    return 1.0 if d <= min_dist else 1.0 - (d - min_dist) / (max_dist - min_dist)


def inverse(d, min_dist=100.0, max_dist=800.0):
    if d >= max_dist:
        return 0.0
    return 1.0 if d <= min_dist else min_dist / d


for d in (100, 200, 400, 799, 800):
    print(f"{d:3} px: linear {linear(d):.3f}  inverse {inverse(d):.3f}")
```

Output:

```text
100 px: linear 1.000  inverse 1.000
200 px: linear 0.857  inverse 0.500
400 px: linear 0.571  inverse 0.250
799 px: linear 0.001  inverse 0.125
800 px: linear 0.000  inverse 0.000
```

**12.5** While a voice plays, the target is the base volume times the gain for −12 dB (about 0.25); otherwise it is the base volume. Fading in decibels rather than in raw gain makes the change sound even.

```python
def db_to_gain(db):
    return 10 ** (db / 20)


def music_volume(base, voice_playing, t_since_change, fade=0.3, duck_db=-12):
    progress = min(1.0, t_since_change / fade)
    start_db, end_db = (0.0, duck_db) if voice_playing else (duck_db, 0.0)
    return base * db_to_gain(start_db + (end_db - start_db) * progress)


for t in (0.0, 0.1, 0.2, 0.3, 1.0):
    print(f"{t:.1f} s after the voice starts: {music_volume(0.8, True, t):.3f}")
for t in (0.0, 0.15, 0.3):
    print(f"{t:.2f} s after it ends:        {music_volume(0.8, False, t):.3f}")
```

Output:

```text
0.0 s after the voice starts: 0.800
0.1 s after the voice starts: 0.505
0.2 s after the voice starts: 0.318
0.3 s after the voice starts: 0.201
1.0 s after the voice starts: 0.201
0.00 s after it ends:        0.201
0.15 s after it ends:        0.401
0.30 s after it ends:        0.800
```

A real game also needs to know when a change happened. Store the time when the voice line starts or stops, and pass the difference as `t_since_change`. If a new line starts during the fade back up, start the new fade from the current volume rather than from full volume.

## Chapter 13

**13.1** A silent placeholder is a short buffer of zeros: the game keeps running, and the warning names the missing file.

```python
import array
import math
import wave
from pathlib import Path

import pygame

from assets import Assets


class SoundAssets(Assets):
    def __init__(self, root):
        super().__init__(root)
        self._sounds = {}

    def sound(self, name):
        if name not in self._sounds:
            path = self.root / "sounds" / name
            try:
                self._sounds[name] = pygame.mixer.Sound(str(path))
                self.disk_loads += 1
            except (FileNotFoundError, pygame.error):
                print(f"warning: missing sound {path.name}, using silence")
                self._sounds[name] = pygame.mixer.Sound(buffer=bytes(4410 * 2))   # 0.1 s of silence
        return self._sounds[name]


pygame.mixer.pre_init(44100, -16, 1)
pygame.init()
Path("assets/sounds").mkdir(parents=True, exist_ok=True)
with wave.open("assets/sounds/beep.wav", "wb") as f:          # make a file to load
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(44100)
    f.writeframes(array.array("h", (int(8000 * math.sin(i / 10)) for i in range(4410))).tobytes())

assets = SoundAssets("assets")
a, b = assets.sound("beep.wav"), assets.sound("beep.wav")
print("same object:", a is b, "| disk loads:", assets.disk_loads, "| length:", round(a.get_length(), 2), "s")
missing = assets.sound("explosion.wav")
print("placeholder length:", round(missing.get_length(), 2), "s")
```

Output:

```text
same object: True | disk loads: 1 | length: 0.1 s
warning: missing sound explosion.wav, using silence
placeholder length: 0.1 s
```

**13.2** Check the drops after the other fields, against the names in the items file. The function returns errors in the same form as `load_enemy_types`, so it can add to the same list.

```python
import json

ITEMS_JSON = '{"coin": {"value": 1}, "gem": {"value": 10}, "potion": {"heal": 5}}'
ENEMIES_JSON = """
{
  "slime": {"health": 3, "drops": ["coin"]},
  "bat":   {"health": 1},
  "golem": {"health": 20, "drops": ["gem", "hammer", "potion"]},
  "imp":   {"health": 2, "drops": "coin"}
}
"""


def check_drops(enemies, items, source="enemies.json"):
    errors = []
    for name, spec in enemies.items():
        drops = spec.get("drops", [])                      # optional: no drops is fine
        if not isinstance(drops, list):
            errors.append(f"{source}: '{name}'.drops must be a list")
            continue
        for item in drops:
            if item not in items:
                errors.append(f"{source}: '{name}' drops unknown item {item!r}")
    return errors


for problem in check_drops(json.loads(ENEMIES_JSON), json.loads(ITEMS_JSON)):
    print("ERROR", problem)
```

Output:

```text
ERROR enemies.json: 'golem' drops unknown item 'hammer'
ERROR enemies.json: 'imp'.drops must be a list
```

**13.3** Version 4 reuses the existing steps for versions 1 to 3, then adds its own. A level name like `"forest"` has no stage number, so it becomes stage 1; a name like `"caves-3"` keeps its number.

```python
import saves


def migrate_v4(payload):
    if payload["version"] < 3:
        payload = saves.migrate(payload)                      # v1 -> v2 -> v3
    if payload["version"] == 3:                               # v4: settings_hash, world + stage
        payload["settings_hash"] = ""
        world, _, stage = payload.pop("level").partition("-")
        payload["world"], payload["stage"] = world, int(stage or 1)
        payload["version"] = 4
    return payload


old = {"version": 1, "level": "forest", "hp": 7, "score": 300}
print(migrate_v4(dict(old)))
print(migrate_v4({"version": 3, "level": "caves-3", "health": 5, "coins": 12, "score": 900}))
```

Output:

```text
{'version': 4, 'score': 300, 'coins': 0, 'health': 7, 'settings_hash': '', 'world': 'forest', 'stage': 1}
{'version': 4, 'health': 5, 'coins': 12, 'score': 900, 'settings_hash': '', 'world': 'caves', 'stage': 3}
```

In a real game `CURRENT_VERSION` would become 4 and these steps would join the loop in `migrate`, so every older save goes through the same chain.

**13.4** The crash happens while the temporary file is half written, before either `os.replace` call, so the real save file is never touched.

```python
import json
from pathlib import Path

import saves


def save_game_crashing(path, state):
    path = Path(path)
    payload = dict(state, version=saves.CURRENT_VERSION)
    text = json.dumps({"checksum": saves._checksum(payload), "data": payload}, indent=2)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text[: len(text) // 2])                     # half written ...
        raise RuntimeError("power cut!")                     # ... and the game dies here


Path("crash_demo").mkdir(exist_ok=True)
slot = Path("crash_demo/slot.json")
saves.save_game(slot, {"level": "forest", "health": 9, "coins": 4})
try:
    save_game_crashing(slot, {"level": "volcano", "health": 1, "coins": 99})
except RuntimeError as error:
    print("crash while saving:", error)
data, source = saves.load_game(slot)
print("loaded from", source, "->", data["level"], "health", data["health"])
print("half-written temp file left behind:", slot.with_name("slot.json.tmp").exists())
```

Output:

```text
crash while saving: power cut!
loaded from slot.json -> forest health 9
half-written temp file left behind: True
```

A tidy game deletes any leftover `.tmp` file the next time it saves.

**13.5** Start from the defaults, then copy across only known keys with the right type. Unknown keys from a newer version are ignored, and keys missing from an older file keep their defaults. Key bindings are stored as key names, which are readable in the file and do not depend on pygame's internal numbers.

```python
import json
from pathlib import Path

import pygame

from input_map import DEFAULT_BINDINGS, InputMap


class Settings:
    def __init__(self):
        self.volumes = {"master": 1.0, "music": 0.7, "effects": 0.8}
        self.bindings = {a: list(keys) for a, keys in DEFAULT_BINDINGS.items()}

    def save(self, path):
        names = {a: [pygame.key.name(k) for k in keys] for a, keys in self.bindings.items()}
        Path(path).write_text(json.dumps({"volumes": self.volumes, "bindings": names}, indent=2))

    def load(self, path):
        try:
            data = json.loads(Path(path).read_text())
        except (OSError, ValueError):
            return self                                         # no file yet: defaults
        for name, value in data.get("volumes", {}).items():
            if name in self.volumes and isinstance(value, (int, float)):
                self.volumes[name] = min(1.0, max(0.0, float(value)))
        for action, names in data.get("bindings", {}).items():
            if action in self.bindings and isinstance(names, list):
                try:
                    self.bindings[action] = [pygame.key.key_code(n) for n in names]
                except ValueError:
                    pass                                         # an unknown key name: keep the default
        return self


pygame.init()
older = {"volumes": {"master": 0.5}, "bindings": {"jump": ["w"]}}
newer = {"volumes": {"music": 0.2, "voice": 0.9}, "bindings": {"dash": ["left shift"]}, "theme": "dark"}
for label, data in (("older file", older), ("newer file", newer)):
    Path("settings.json").write_text(json.dumps(data))
    s = Settings().load("settings.json")
    print(f"{label}: volumes {s.volumes}, jump keys {[pygame.key.name(k) for k in s.bindings['jump']]}")
s.save("settings.json")
controls = InputMap(Settings().load("settings.json").bindings)
print("round trip keeps the bindings:", controls.bindings == s.bindings)
```

Output:

```text
older file: volumes {'master': 0.5, 'music': 0.7, 'effects': 0.8}, jump keys ['w']
newer file: volumes {'master': 1.0, 'music': 0.2, 'effects': 0.8}, jump keys ['space']
round trip keeps the bindings: True
```

## Chapter 14

**14.1** The total is 0.4 + 4.1 + 5.0 + 9.2 + 0.6 = 19.3 ms, which is over the 16.67 ms budget, so the game drops below 60 FPS. Rendering is the largest section, so look there first. A 1 ms margin means a total of at most 15.67 ms, so rendering must shrink by 3.63 ms, from 9.2 ms to about 5.6 ms (about 40 % less), or the savings must come from several sections together.

```python
sections = {"input": 0.4, "ai": 4.1, "physics": 5.0, "render": 9.2, "audio": 0.6}
budget = 1000 / 60
total = sum(sections.values())
cut = total - (budget - 1.0)
print(f"total {total:.1f} ms, budget {budget:.2f} ms, over by {total - budget:.2f} ms")
print(f"largest: {max(sections, key=sections.get)}; cut {cut:.2f} ms -> render {sections['render'] - cut:.2f} ms")
```

Output:

```text
total 19.3 ms, budget 16.67 ms, over by 2.63 ms
largest: render; cut 3.63 ms -> render 5.57 ms
```

**14.2**

```python
import random

from frame_stats import percentile


def report(name, frame_ms, budget=16.7, hitch=33.0):
    avg = sum(frame_ms) / len(frame_ms)
    over = sum(1 for t in frame_ms if t > budget)
    hitches = sum(1 for t in frame_ms if t > hitch)
    print(f"{name:7}: average {avg:5.1f} ms, 99th percentile {percentile(frame_ms, 99):5.1f} ms, "
          f"max {max(frame_ms):5.1f} ms, {over} over budget, {hitches} over {hitch:.0f} ms")


rng = random.Random(7)
steady = [rng.uniform(15.5, 16.5) for _ in range(600)]
spiky = [rng.uniform(12.0, 15.0) for _ in range(600)]
for i in range(0, 600, 60):
    spiky[i] = 80.0
report("steady", steady)
report("spiky", spiky)
```

Output:

```text
steady : average  16.0 ms, 99th percentile  16.5 ms, max  16.5 ms, 0 over budget, 0 over 33 ms
spiky  : average  14.6 ms, 99th percentile  80.0 ms, max  80.0 ms, 10 over budget, 10 over 33 ms
```

The maximum and the count of frames over 33 ms pick out the hitches at once: every one of the ten spikes would show up as a visible stutter, even though the spiky series has the lower average.

**14.3** The integration touches each ball once, so its cost grows in proportion to the number of balls: eight times the balls, about eight times the time. The every-pair collision pass compares each ball with every other, so its cost grows with the square: eight times the balls, about 64 times the time. Timings change from run to run, so the code prints the comparison rather than the times.

```python
import math
import random
import time
from collections import defaultdict
from contextlib import contextmanager

from impulse import resolve


class SectionTimer:
    def __init__(self):
        self.totals = defaultdict(float)

    @contextmanager
    def section(self, name):
        start = time.perf_counter()
        try:
            yield
        finally:
            self.totals[name] += time.perf_counter() - start


def run(n, steps=60, W=640, H=360, step=1 / 120):
    rng = random.Random(3)
    balls = [{"x": rng.uniform(10, W - 10), "y": rng.uniform(10, H - 10), "r": 6.0,
              "vx": rng.uniform(-150, 150), "vy": 0.0, "inv_mass": 1 / 36} for _ in range(n)]
    timer = SectionTimer()
    for _ in range(steps):
        with timer.section("integration"):
            for b in balls:
                b["vy"] += 600 * step
                b["x"] = min(max(b["x"] + b["vx"] * step, b["r"]), W - b["r"])
                b["y"] = min(max(b["y"] + b["vy"] * step, b["r"]), H - b["r"])
        with timer.section("collision"):
            for i in range(n):
                for j in range(i + 1, n):
                    a, c = balls[i], balls[j]
                    dx, dy = a["x"] - c["x"], a["y"] - c["y"]
                    dist = math.hypot(dx, dy)
                    if 0 < dist < a["r"] + c["r"]:
                        resolve(a, c, dx / dist, dy / dist, a["r"] + c["r"] - dist, restitution=0.8)
    return timer.totals


small, large = run(25), run(200)
grow_int = large["integration"] / small["integration"]
grow_col = large["collision"] / small["collision"]
print("collision grows faster than integration:", grow_col > 3 * grow_int)
print("collision takes most of the time at 200 balls:", large["collision"] > 0.8 * sum(large.values()))
```

Output:

```text
collision grows faster than integration: True
collision takes most of the time at 200 balls: True
```

On the machine used for this book, going from 25 to 200 balls made the integration about 7 times slower and the collision pass about 60 times slower, close to the 8 and 64 that the reasoning predicts.

**14.4** Put the enemies into a grid of 64-pixel cells once per frame. For each player, search the rings of cells around it, one ring further each time. Once an enemy has been found, keep going only until the ring is farther away than the best distance so far, because a closer enemy could still sit just over a cell edge.

```python
import cProfile
import io
import math
import pstats
from collections import defaultdict


def distance_sq(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def nearest_enemy_slow(player, enemies):
    return min(enemies, key=lambda e: distance_sq(player, e))


def build_grid(enemies, cell=64):
    grid = defaultdict(list)
    for e in enemies:
        grid[int(e[0] // cell), int(e[1] // cell)].append(e)
    return grid


def nearest_enemy_grid(player, grid, cell=64, max_ring=20):
    cx, cy = int(player[0] // cell), int(player[1] // cell)
    best, best_d = None, math.inf
    for ring in range(max_ring + 1):
        if best is not None and (ring - 1) * cell > math.sqrt(best_d):
            break                                        # nothing in this ring can be closer
        for gx in range(cx - ring, cx + ring + 1):
            for gy in range(cy - ring, cy + ring + 1):
                if max(abs(gx - cx), abs(gy - cy)) != ring:
                    continue                             # only the cells on this ring
                for e in grid.get((gx, gy), ()):
                    d = distance_sq(player, e)
                    if d < best_d:
                        best, best_d = e, d
    return best


players = [(i * 3.0, i * 2.0) for i in range(50)]
enemies = [(i * 7.0 % 640, i * 11.0 % 360) for i in range(400)]


def slow_frames():
    for _ in range(10):
        [nearest_enemy_slow(p, enemies) for p in players]


def grid_frames():
    for _ in range(10):
        grid = build_grid(enemies)
        [nearest_enemy_grid(p, grid) for p in players]


for label, fn in (("every enemy", slow_frames), ("grid", grid_frames)):
    profiler = cProfile.Profile()
    profiler.runcall(fn)
    stats = pstats.Stats(profiler, stream=io.StringIO())
    calls = sum(s[0] for f, s in stats.stats.items() if f[2] == "distance_sq")
    print(f"{label:11}: distance_sq called {calls:6} times")
grid = build_grid(enemies)
print("same nearest enemy for every player:",
      all(distance_sq(p, nearest_enemy_slow(p, enemies)) == distance_sq(p, nearest_enemy_grid(p, grid)) for p in players))
```

Output:

```text
every enemy: distance_sq called 200000 times
grid       : distance_sq called  25320 times
same nearest enemy for every player: True
```

The check compares distances rather than enemies, because two enemies at exactly the same distance are both correct answers.

**14.5** In the NumPy version each property is one array, the update is a few whole-array operations, and dead particles are removed with a boolean mask. The comparison times 20 frames at each size and prints whether NumPy wins, because the times themselves change from run to run.

```python
import random
import time

import numpy as np


def list_frame(ps, dt, gravity=400.0, lifetime=1.0):
    alive = []
    for p in ps:
        p[5] += dt
        if p[5] < lifetime:
            p[3] += gravity * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            alive.append(p)
    return alive


def numpy_frame(pos, vel, age, dt, gravity=400.0, lifetime=1.0):
    age += dt
    keep = age < lifetime                                 # boolean mask
    pos, vel, age = pos[keep], vel[keep], age[keep]
    vel[:, 1] += gravity * dt
    pos += vel * dt
    return pos, vel, age


faster, same_count = {}, {}
for n in (300, 3000, 30000):
    rng = random.Random(1)
    ps = [[0.0, 0.0, rng.uniform(-80, 80), rng.uniform(-200, -50), 0, rng.uniform(0, 1)] for _ in range(n)]
    pos = np.array([[p[0], p[1]] for p in ps])
    vel = np.array([[p[2], p[3]] for p in ps])
    age = np.array([p[5] for p in ps])
    start = time.perf_counter()
    for _ in range(20):
        ps = list_frame(ps, 1 / 60)
    t_list = time.perf_counter() - start
    start = time.perf_counter()
    for _ in range(20):
        pos, vel, age = numpy_frame(pos, vel, age, 1 / 60)
    t_numpy = time.perf_counter() - start
    faster[n], same_count[n] = t_numpy / t_list, len(ps) == len(age)
    print(f"{n:5} particles: same survivors {same_count[n]}")
print("NumPy faster at 3000 and 30000:", faster[3000] < 1 and faster[30000] < 1)
```

Output:

```text
  300 particles: same survivors True
 3000 particles: same survivors True
30000 particles: same survivors True
NumPy faster at 3000 and 30000: True
```

On the machine used for this book, NumPy was about four to five times faster at 3000 and 30,000 particles. At 300 it was sometimes slightly faster and sometimes slower than the list version, because every NumPy call has a fixed cost that a small array cannot repay. The gain here is smaller than the hundredfold speed-up in Section 14.4, because each frame makes new arrays when the mask removes dead particles; keeping fixed-size arrays with an `alive` mask, and reusing them, would close more of the gap.

## Chapter 15

**15.1** Load the file, check it against the keys and types of the built-in `SETTINGS`, and fall back to the built-in values with a message if anything is wrong. The title screen then creates the world with the chosen settings. The code makes the two files, loads them, and plays the same seed with each.

```python
import json
import math
from pathlib import Path

from salvage import SETTINGS, STEP, World


def load_settings(path):
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        print(f"{path}: {error}; using built-in settings")
        return dict(SETTINGS)
    errors = [f"missing {k}" for k in SETTINGS if k not in data]
    errors += [f"unknown {k}" for k in data if k not in SETTINGS]
    errors += [f"{k} has the wrong type" for k in SETTINGS
               if k in data and type(data[k]) is not type(SETTINGS[k])]
    if errors:
        print(f"{path}: {'; '.join(errors)}; using built-in settings")
        return dict(SETTINGS)
    return data


easy = dict(SETTINGS, rock_speed=[35.0, 80.0], min_spawn=1.8, lives=5)
hard = dict(SETTINGS, rock_speed=[80.0, 150.0], min_spawn=0.8, lives=2)
Path("easy.json").write_text(json.dumps(easy, indent=2))
Path("hard.json").write_text(json.dumps(hard, indent=2))
Path("broken.json").write_text(json.dumps(dict(easy, lives="five")))


def play(world, seconds=90):
    for _ in range(int(seconds / STEP)):
        dx, dy = world.crystal.x - world.player.x, world.crystal.y - world.player.y
        d = math.hypot(dx, dy) or 1.0
        world.update(dx / d, dy / d)
        if world.game_over:
            break
    return world


for name in ("easy.json", "hard.json"):
    w = play(World(seed=4, settings=load_settings(name)))
    print(f"{name:9}: score {w.score:4}, lives left {w.lives}, survived {w.time:5.1f} s")
load_settings("broken.json")
```

Output:

```text
easy.json: score  850, lives left 0, survived  29.2 s
hard.json: score  470, lives left 0, survived  16.3 s
broken.json: lives has the wrong type; using built-in settings
```

On the title screen, the key handler stores the choice and passes it on:

```python
# not run: a change to TitleScene in salvage.py; the loading code above was run
def handle(self, event, game):
    if event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2):
        settings = load_settings("easy.json" if event.key == pygame.K_1 else "hard.json")
        game.switch(PlayScene(seed=None, settings=settings))
```

`PlayScene.__init__` then takes a `settings` argument and passes it to `World`.

**15.2** The change belongs at the top of `PlayScene.update`, before any frame time is added to the accumulator. If the frame time kept piling up during the pause, the world would run several steps at once afterwards to catch up, which undoes the effect. Drawing is untouched, because the game loop calls `draw` whether or not the world was updated.

```python
import salvage


class HitPauseScene(salvage.PlayScene):
    def __init__(self, seed=None):
        super().__init__(seed)
        self.hit_pause = 0.0

    def update(self, frame_time, game, move=None):
        if self.hit_pause > 0:
            self.hit_pause -= frame_time
            return                                         # the world is frozen; drawing goes on
        super().update(frame_time, game, move)
        if any(e in ("hit", "game_over") for e in self.world.events):
            self.hit_pause = 0.08


salvage.HIGHSCORE_FILE = salvage.Path("test_highscore.json")
game = salvage.Game()
scene = HitPauseScene(seed=4)
game.switch(scene)
w = scene.world
w.rocks.append(salvage.Body(w.player.x, w.player.y, 20))   # a rock right on the drone
times = []
for frame in range(10):
    scene.update(1 / 60, game, move=(0.0, 0.0))
    scene.draw(game.screen, game)
    times.append(round(w.time * 60))
print("world steps after each frame:", times, "| lives:", w.lives)
salvage.pygame.quit()
```

Output:

```text
world steps after each frame: [1, 1, 1, 1, 1, 1, 2, 3, 4, 5] | lives: 2
```

The world advances one step in the first frame, where the hit happens, then stands still for five frames (80 ms) while drawing continues, and then carries on.

**15.3** The world reports what happened through `world.events`, and the scene turns events into effects, just as it already does for sound. One detail matters: by the time the scene sees a `"pickup"` event, the world has already moved the crystal to a new place, so the burst must start at the drone, which is where the crystal was collected.

```python
import random

from salvage import Body, World


class Bursts:
    def __init__(self, seed=0):
        self.particles, self.rng = [], random.Random(seed)

    def burst(self, x, y, colour, count):
        for _ in range(count):
            self.particles.append({"x": x, "y": y, "vx": self.rng.uniform(-120, 120),
                                   "vy": self.rng.uniform(-120, 120), "age": 0.0, "colour": colour})

    def update(self, dt, lifetime=0.6):
        for p in self.particles:
            p["age"] += dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
        self.particles = [p for p in self.particles if p["age"] < lifetime]


def effects_for(world, bursts):
    for e in world.events:
        if e == "pickup":
            bursts.burst(world.player.x, world.player.y, (120, 230, 255), 16)    # crystal colour
        elif e in ("hit", "game_over"):
            bursts.burst(world.player.x, world.player.y, (150, 150, 150), 24)    # grey debris


world, bursts = World(seed=4), Bursts()
world.crystal = Body(world.player.x, world.player.y, 7)        # force a pickup on the first step
world.update(0, 0)
effects_for(world, bursts)
print("events:", world.events, "| particles:", len(bursts.particles),
      "| colour:", bursts.particles[0]["colour"])
world.rocks.append(Body(world.player.x, world.player.y, 20))   # force a hit
world.update(0, 0)
effects_for(world, bursts)
print("events:", world.events, "| particles:", len(bursts.particles))
for _ in range(40):
    bursts.update(1 / 60)
print("after 40 frames:", len(bursts.particles), "particles left")
```

Output:

```text
events: ['pickup'] | particles: 16 | colour: (120, 230, 255)
events: ['hit'] | particles: 40
after 40 frames: 0 particles left
```

In `PlayScene.update`, call `effects_for` inside the fixed-step loop, next to the sound, and call `bursts.update(frame_time)` once per frame; `draw` then draws each particle as a small circle that fades with its age.

**15.4** Each test drives the world with random input for a minute of game time per seed and checks a rule after every step. The input includes values longer than 1, to check that `World` normalises them.

```python
import random

from salvage import H, STEP, W, World


def random_run(seed, seconds=60):
    rng = random.Random(seed)
    world = World(seed=seed)
    for _ in range(int(seconds / STEP)):
        move = (rng.uniform(-3, 3), rng.uniform(-3, 3))
        score_before = world.score
        world.update(*move)
        yield world, score_before


def test_lives_never_negative(seed):
    return all(w.lives >= 0 for w, _ in random_run(seed))


def test_score_only_changes_on_pickup(seed):
    return all((w.score != before) == ("pickup" in w.events) for w, before in random_run(seed))


def test_drone_stays_in_arena(seed):
    return all(w.player.r <= w.player.x <= W - w.player.r and w.player.r <= w.player.y <= H - w.player.r
               for w, _ in random_run(seed))


seeds = range(1, 6)
for test in (test_lives_never_negative, test_score_only_changes_on_pickup, test_drone_stays_in_arena):
    print(f"{test.__name__:34}: {all(test(s) for s in seeds)} for seeds 1-5")
```

Output:

```text
test_lives_never_negative         : True for seeds 1-5
test_score_only_changes_on_pickup : True for seeds 1-5
test_drone_stays_in_arena         : True for seeds 1-5
```

With pytest, each function would become `def test_...(seed)` with `@pytest.mark.parametrize("seed", range(1, 6))` and an `assert`, and pytest would report which seed failed.

**15.5** This exercise is mostly moving code into files, so there is nothing new to run here; the order matters more than the code.

1. Create `game/world.py` with `W`, `H`, `STEP`, `SETTINGS`, `Body` and `World`, and nothing else. Its imports are only `math` and `random`.
2. Move `load_highscore` and `save_highscore` into `game/storage.py`, `Audio` into `game/audio.py`, the scene classes into `game/scenes.py`, and the drawing helpers into `game/render.py`. Each imports what it uses from `game.world`.
3. Make `main.py` create `Game()` and call `run()`.
4. Move the tests from Section 15.4 into `tests/test_world.py`. Add one more test that imports `game.world` in a fresh interpreter and checks that `"pygame" not in sys.modules`, so a stray import cannot creep back in.
5. Run the game and the tests after each move, not only at the end.

To package it, install PyInstaller (`python -m pip install pyinstaller`) and build from the project folder:

```text
pyinstaller --onefile --windowed --name OrbitalSalvage main.py
```

The program appears in the `dist` folder. `--onefile` packs everything into one file and `--windowed` stops a console window from opening on Windows and makes an `.app` bundle on macOS. If the game loads files such as `settings.json`, add them with `--add-data` and find them at run time through `sys._MEIPASS` when the game is packaged. PyInstaller builds only for the system it runs on, so build the Windows version on Windows and the macOS version on a Mac. Test the result on a computer without Python, as the exercise asks: that is the test that catches a missing data file or library.
