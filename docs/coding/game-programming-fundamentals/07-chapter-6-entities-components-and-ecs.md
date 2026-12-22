# Chapter 6: Entities, components and ECS


A game is full of things: the player, enemies, bullets, coins, doors, particles, the camera. How you represent those things in code decides how easy the game is to extend. This chapter starts with the obvious approach, inheritance, shows where it breaks, and then builds the two structures most modern games use instead: **component-based game objects** and the **entity component system** (ECS).

## 6.1 Why inheritance breaks down

The first design most programmers reach for is a class hierarchy:

```text
GameObject
├── Character
│   ├── Player
│   └── Enemy
│       ├── WalkingEnemy
│       └── FlyingEnemy
└── Pickup
    ├── Coin
    └── HealthPack
```

It works until the designer asks for a flying enemy that also shoots, a coin that runs away from the player, or a crate that can be damaged like an enemy but never moves. Each new idea cuts across the tree. You end up with `FlyingShootingEnemy`, copy-pasted code, or behaviour pushed up into `GameObject` until every object carries the code for everything. This is sometimes called the **deep hierarchy** or **blob** problem.

The fix, given by the 1994 *Design Patterns* book as "Favor object composition over class inheritance" and applied to games in Nystrom's Component pattern, is to build objects from parts. A flying, shooting enemy is an object with a `Flies` part, a `Shoots` part and a `Health` part. A runaway coin is a `Pickup` part plus a `FleesFromPlayer` part. New combinations need no new classes.

## 6.2 Game objects with components

The first composition style keeps a `GameObject` class, but gives it a list of **components**, each with its own data and its own `update` method. This is how Unity's classic `GameObject` and `MonoBehaviour` work, and close to how Godot's scene tree works (where child nodes play the role of components).

```python
class Component:
    def update(self, obj, dt):
        pass


class Velocity(Component):
    def __init__(self, vx, vy):
        self.vx, self.vy = vx, vy

    def update(self, obj, dt):
        obj.x += self.vx * dt
        obj.y += self.vy * dt


class Lifetime(Component):
    def __init__(self, seconds):
        self.left = seconds

    def update(self, obj, dt):
        self.left -= dt
        if self.left <= 0:
            obj.alive = False


class GameObject:
    def __init__(self, name, x=0.0, y=0.0, *components):
        self.name, self.x, self.y, self.alive = name, x, y, True
        self.components = list(components)

    def get(self, kind):
        return next((c for c in self.components if isinstance(c, kind)), None)

    def update(self, dt):
        for c in self.components:
            c.update(self, dt)


objects = [
    GameObject("bullet", 0, 0, Velocity(600, 0), Lifetime(0.05)),
    GameObject("crate", 100, 100),                              # no components: never moves
    GameObject("cloud", 0, 20, Velocity(30, 0)),
]
for step in range(4):
    for o in objects:
        o.update(1 / 60)
    objects = [o for o in objects if o.alive]
    print(f"step {step}: " + ", ".join(f"{o.name}@{o.x:.0f}" for o in objects))
```

Output:

```text
step 0: bullet@10, crate@100, cloud@0
step 1: bullet@20, crate@100, cloud@1
step 2: bullet@30, crate@100, cloud@2
step 3: crate@100, cloud@2
```

This is a big improvement and is enough for many games, including the one in Chapter 15. Its weaknesses show at scale: each component's `update` is called object by object, so the computer jumps around memory; components that need each other (`Velocity` needs the object's position) reach into one another; and the order in which things happen is spread across many small `update` methods.

## 6.3 The entity component system

ECS takes composition one step further and separates data from behaviour completely:

- An **entity** is just an identifier, usually an integer. It has no data and no methods.
- A **component** is plain data attached to an entity: `Position(x, y)`, `Velocity(vx, vy)`, `Health(points)`. No methods.
- A **system** is a function that runs every frame over all entities that have a particular set of components. The movement system processes every entity with both `Position` and `Velocity`; the render system every entity with `Position` and `Sprite`.

The world stores components grouped by type, so a system can loop over tightly packed data of one kind. Here is a small, complete ECS. It is written for clarity, not speed; Section 6.6 explains what fast implementations do differently.

```python
# file: ecs.py
"""A tiny entity component system."""
from dataclasses import dataclass
from itertools import count


class World:
    def __init__(self):
        self._ids = count(1)
        self.stores = {}           # component type -> {entity: component}
        self.systems = []          # functions called as system(world, dt)
        self._dead = set()

    # Entities
    def create(self, *components):
        e = next(self._ids)
        for c in components:
            self.add(e, c)
        return e

    def destroy(self, e):
        """Mark for removal at the end of the frame (safe during iteration)."""
        self._dead.add(e)

    def _flush(self):
        for e in self._dead:
            for store in self.stores.values():
                store.pop(e, None)
        self._dead.clear()

    # Components
    def add(self, e, component):
        self.stores.setdefault(type(component), {})[e] = component

    def remove(self, e, kind):
        self.stores.get(kind, {}).pop(e, None)

    def get(self, e, kind):
        return self.stores.get(kind, {}).get(e)

    def has(self, e, kind):
        return e in self.stores.get(kind, {})

    def query(self, *kinds):
        """Yield (entity, comp1, comp2, ...) for entities with all the given kinds."""
        stores = [self.stores.get(k, {}) for k in kinds]
        smallest = min(stores, key=len)
        for e in sorted(smallest):
            if all(e in s for s in stores):
                yield (e, *(s[e] for s in stores))

    # Systems
    def update(self, dt):
        for system in self.systems:
            system(self, dt)
        self._flush()


@dataclass
class Position:
    x: float
    y: float


@dataclass
class Velocity:
    x: float
    y: float


@dataclass
class Health:
    points: int


@dataclass
class Lifetime:
    seconds: float


@dataclass
class Name:
    text: str
```

Systems are ordinary functions. Writing them is where ECS pays off: each one is short, does one job, and states exactly which data it needs.

```python
from ecs import Health, Lifetime, Name, Position, Velocity, World


def movement_system(world, dt):
    for e, pos, vel in world.query(Position, Velocity):
        pos.x += vel.x * dt
        pos.y += vel.y * dt


def lifetime_system(world, dt):
    for e, life in world.query(Lifetime):
        life.seconds -= dt
        if life.seconds <= 0:
            world.destroy(e)


def death_system(world, dt):
    for e, hp in world.query(Health):
        if hp.points <= 0:
            world.destroy(e)


world = World()
world.systems = [movement_system, lifetime_system, death_system]

player = world.create(Name("player"), Position(0, 0), Velocity(100, 0), Health(3))
bullet = world.create(Name("bullet"), Position(0, 0), Velocity(500, 0), Lifetime(0.03))
crate = world.create(Name("crate"), Position(50, 0), Health(1))


def report(step):
    names = [f"{n.text}@{p.x:.1f}" for _, n, p in world.query(Name, Position)]
    print(f"after step {step}: {', '.join(names) or 'nothing left'}")


for step in range(3):
    world.update(1 / 60)
    report(step)

world.get(crate, Health).points -= 1                    # something hit the crate
world.add(player, Lifetime(1 / 60))                     # make the player expire in one step
world.update(1 / 60)
report(3)
```

Output:

```text
after step 0: player@1.7, bullet@8.3, crate@50.0
after step 1: player@3.3, crate@50.0
after step 2: player@5.0, crate@50.0
after step 3: nothing left
```

Three details matter in every ECS, and in every game object system too:

1. **Deferred destruction.** The lifetime system destroys the bullet while the world is iterating. Removing entities from a dictionary you are looping over corrupts the loop, so `destroy` only marks them, and the world removes them after all systems have run. The same rule applies to spawning: queue new objects and add them at a safe point.
2. **Behaviour by data.** Adding a `Lifetime` component to the player made the player expire, without touching player code. Removing `Velocity` from an entity freezes it. Designers can build new kinds of object by combining components, often in data files (Chapter 13).
3. **System order is explicit.** The list `world.systems` is the whole frame's logic, in order. "Move, then check lifetimes, then remove the dead" is readable in one place.

## 6.4 How systems talk to each other

Systems should not call each other directly, or the decoupling is lost. Three patterns cover most needs:

- **Shared components as flags.** The collision system adds a `Hit(damage=2)` component to an entity; the damage system queries `Health` and `Hit`, subtracts the damage and removes the `Hit`. Components that exist only for a frame are sometimes called **tags** or **event components**.
- **An event queue.** Systems push messages such as `("coin_collected", entity)` onto a list; the score, sound and particle systems read them later in the frame. This is the **Observer** and **Event Queue** pattern from *Game Programming Patterns*.
- **Resources.** World-wide singletons such as the input map, the camera, or the current score live outside any entity, and systems read them directly.

## 6.5 Object pools

Shooters can create and destroy hundreds of bullets per second. In Python, creating objects is cheap enough for this, but in engines with a garbage collector (C#, JavaScript) or with costly setup (loading a sprite, creating a physics body), repeated creation causes stutters. The classic fix is an **object pool**: create a fixed number of objects up front, mark them inactive, and reuse them.

```python
class Pool:
    def __init__(self, factory, size):
        self.items = [factory() for _ in range(size)]
        self.free = list(range(size))

    def acquire(self):
        if not self.free:
            return None                  # pool exhausted: caller decides what to do
        return self.items[self.free.pop()]

    def release(self, item):
        self.free.append(self.items.index(item))


class Bullet:
    def __init__(self):
        self.x = self.y = 0.0


pool = Pool(Bullet, 3)
shots = [pool.acquire() for _ in range(4)]
print("fourth shot:", shots[3])
pool.release(shots[0])
again = pool.acquire()
print("reused the first bullet:", again is shots[0])
```

Output:

```text
fourth shot: None
reused the first bullet: True
```

When the pool is empty you must choose: refuse the request (no more bullets on screen), recycle the oldest active object, or grow the pool. All three are used in shipped games; the choice is a design decision, not a technical one.

## 6.6 Data-oriented design and fast ECS

The example ECS stores components in dictionaries of Python objects. Production ECS libraries, such as Unity's Entities package, Bevy's ECS in Rust, and the C and C++ libraries flecs and EnTT, store each component type in tightly packed arrays, often grouped by **archetype** (the exact set of component types an entity has), so that a system walks memory in a straight line. Modern processors are much faster at reading memory in order than at chasing pointers, because each cache line they fetch from main memory then holds the next several components too. This style of programming, organising code around how data flows through the processor, is called **data-oriented design**. *How Computers Work: A Practical Guide Through C*, in the General programming group, explains caches and why this matters.

Two honest caveats. First, in Python none of this layout magic is available; the value of ECS in Python is clarity and flexibility, not speed. Second, ECS is not the only good architecture. Godot deliberately uses a tree of nodes instead, and its developers have written about why; Unity supports both styles. For a small game, plain component-based game objects are often the simplest thing that works. Choose ECS when you have many objects of many mixed kinds and want designers to compose them freely.

## Common mistakes

- **Deep inheritance trees** that force every new idea into a new subclass.
- **Destroying or creating entities while iterating** over them. Defer both.
- **Systems calling systems,** which recreates the coupling ECS was meant to remove.
- **Components with behaviour** in a pure ECS, or with references to other entities' components rather than to entity IDs (the referenced entity may be destroyed; store its ID and check it still exists).
- **Choosing ECS for performance in a language that cannot benefit,** then fighting the extra indirection.

## Summary

- Prefer composition over inheritance for game objects.
- Component-based game objects attach behaviour parts to a shared object.
- ECS separates identity (entities), data (components) and behaviour (systems).
- Defer destruction and spawning to a safe point in the frame.
- Systems communicate through components, event queues and shared resources.
- Pools reuse objects to avoid creation costs; fast ECS libraries pack data for the cache.

## Exercises

6.1 Using the component-based game objects in Section 6.2, write a `Bounce` component that reverses `Velocity.vx` when the object's x goes below 0 or above 200. Run a ball for a few seconds of simulated time and print its positions.

6.2 Add a `Hit` component and a `damage_system` to the ECS example. A `Hit(damage)` added to any entity with `Health` should reduce its points and then be removed. Show the crate being destroyed by a hit.

6.3 Write a `spawn_system` that, every 0.5 seconds of game time, creates a new entity with `Position`, `Velocity` and `Lifetime(1.0)`. Run two seconds of simulated time and print how many entities exist after each half second. Spawn through a queue so that no entity is created while a query is running.

6.4 The `Pool.release` method uses `self.items.index(item)`, which searches the list. Change the pool so that release takes constant time. (Hint: store each item's index on the item, or keep a dictionary.)

6.5 Write a test with an entity that has `Position` but no `Velocity`. Does the movement system see it? Then write a `frozen_report` system that lists entities with `Position` but without `Velocity`, by adding an `exclude` option to `query`.
