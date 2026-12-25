# Chapter 2: Engine Architecture for Modders


Every mod platform is shaped by the engine underneath it. Where you can hook code, what a mod can add and how mods collide all follow from how the engine stores objects, runs its loop and loads resources. This chapter looks at engines from the modder’s side and builds a small entity-component world with the extension points a moddable engine needs.

## 2.1 The main loop and where mods run

Almost every game is a loop. Each pass reads input, advances the simulation, and draws a frame. Many engines advance the simulation in fixed steps, often called ticks, while drawing as fast as the hardware allows. The difference matters to modders.

- Code that runs **per tick** sees a deterministic, fixed time step. Simulation mods belong here, and so do budgets (Chapter 7) and hot reload safe points (Chapter 6).
- Code that runs **per frame** runs a variable number of times per second. Visual effects and UI belong here. Gameplay logic here behaves differently on fast and slow machines.
- Code that runs **on events** (an item is crafted, a level loads) runs only when something happens. Most mod logic should be here, because it costs nothing when nothing happens.

When you study a game, the first question is which of these three hooks it offers mods, and where in the loop each one runs.

## 2.2 Three ways to model game objects

Engines model the things in a game world in one of three broad ways, and each one is extended by mods differently.

| Model | How objects are built | How a mod adds behaviour | Typical collision between mods |
| --- | --- | --- | --- |
| Inheritance | Classes like `Monster` extends `Creature` extends `Entity` | Subclass, or patch methods at runtime | Two mods patch the same method |
| Components on objects | A game object holds a list of components with data and code | Add a component to existing objects | Two mods add components that fight over the same data |
| Entity-component-system (ECS) | Entities are ids, components are plain data, systems are functions over components | Register new component types and new systems | Two systems run in the wrong order, or write the same component |

Older engines lean towards inheritance, which is why so much expert modding of them is runtime patching (second book, Chapters 5 to 7). Unity’s GameObjects follow the component model. Data-oriented engines and many newer games use ECS. ECS is the most mod-friendly of the three, because a mod adds new types and new systems instead of editing old ones.

## 2.3 Registries and reflection

A moddable engine needs to know, at runtime, every type of thing that exists: item types, component types, recipes, sounds. It keeps them in registries, keyed by id. Two rules make registries work with many mods.

1. **Every id has a namespace.** `base:Position` and `slowmod:Friction` cannot collide even if two mods both call something `Friction`.
2. **A registry records who registered what.** When something goes wrong, the error can name the mod.

Reflection, the ability to list a type’s fields at runtime, lets tools generate editors, save files and documentation without the type’s author writing any of that. Here is Tinkerton 3’s registry and world, in `tinkerton3/ecs.py`.

```python
"""A small entity-component-system world with the hook points mods need."""
from dataclasses import dataclass, field, fields


class TypeRegistry:
    """Reflection: every component type is registered under a namespaced id."""
    def __init__(self):
        self.types = {}

    def register(self, type_id, cls, owner):
        if ":" not in type_id:
            raise ValueError(f"{type_id!r} needs a namespace, like 'mymod:Heat'")
        if type_id in self.types:
            prev = self.types[type_id][1]
            raise ValueError(f"{type_id} already registered by {prev}")
        self.types[type_id] = (cls, owner)
        cls.type_id = type_id
        return cls

    def describe(self, type_id):
        cls, owner = self.types[type_id]
        return {"id": type_id, "owner": owner,
                "fields": {f.name: f.type for f in fields(cls)}}


class World:
    def __init__(self, registry):
        self.registry = registry
        self.next_id = 1
        self.components = {}          # type_id -> {entity: component}
        self.systems = []             # (order, name, owner, fn)
        self.tick_count = 0

    def spawn(self, *comps):
        e = self.next_id
        self.next_id += 1
        for c in comps:
            self.components.setdefault(c.type_id, {})[e] = c
        return e

    def query(self, *type_ids):
        """Yield (entity, comp1, comp2, ...) for entities that have every type."""
        if not type_ids:
            return
        stores = [self.components.get(t, {}) for t in type_ids]
        smallest = min(stores, key=len)
        for e in sorted(smallest):
            if all(e in s for s in stores):
                yield (e, *(s[e] for s in stores))

    def add_system(self, name, fn, owner, order=0):
        self.systems.append((order, name, owner, fn))
        # Stable sort: equal orders keep registration order.
        self.systems.sort(key=lambda s: s[0])

    def tick(self):
        self.tick_count += 1
        for order, name, owner, fn in self.systems:
            fn(self)


# --- the base game ---------------------------------------------------------
registry = TypeRegistry()


@dataclass
class Position:
    x: float = 0.0


@dataclass
class Velocity:
    dx: float = 0.0


registry.register("base:Position", Position, "base")
registry.register("base:Velocity", Velocity, "base")


def movement(world):
    for e, pos, vel in world.query("base:Position", "base:Velocity"):
        pos.x += vel.dx
```

The query iterates over the smallest component store and checks the others, which is the basic idea behind every ECS query, even though real engines store components in packed arrays for speed. Now a mod adds friction without editing any base code.

```python
import sys; sys.path.insert(0, "..")
from dataclasses import dataclass
from tinkerton3.ecs import World, registry, Position, Velocity, movement

world = World(registry)
world.add_system("movement", movement, owner="base", order=100)

# A mod adds a component type and a system. It never edits base code.
@dataclass
class Friction:
    factor: float = 0.5

registry.register("slowmod:Friction", Friction, owner="slowmod")

def friction(world):
    for e, vel, fr in world.query("base:Velocity", "slowmod:Friction"):
        vel.dx *= fr.factor

# order=50 runs before movement (100), so friction applies this tick.
world.add_system("friction", friction, owner="slowmod", order=50)

a = world.spawn(Position(0), Velocity(8))
b = world.spawn(Position(0), Velocity(8), Friction(0.5))
for _ in range(3):
    world.tick()
for e, pos in world.query("base:Position"):
    print(f"entity {e}: x = {pos.x}")

print([ (o, n, ow) for o, n, ow, _ in world.systems])
print(registry.describe("slowmod:Friction"))
try:
    registry.register("Friction", Friction, owner="other")
except ValueError as err:
    print("refused:", err)
try:
    registry.register("slowmod:Friction", Friction, owner="copycat")
except ValueError as err:
    print("refused:", err)
```

```
Output
entity 1: x = 24
entity 2: x = 7.0
[(50, 'friction', 'slowmod'), (100, 'movement', 'base')]
{'id': 'slowmod:Friction', 'owner': 'slowmod', 'fields': {'factor': <class 'float'>}}
refused: 'Friction' needs a namespace, like 'mymod:Heat'
refused: slowmod:Friction already registered by slowmod
```

Entity 2’s velocity halves before each move, so it travels 4 + 2 + 1 = 7. The registry refused an id with no namespace and a second registration of the same id, and both error messages name a mod. `describe` shows reflection at work: a save system or editor can list Friction’s fields without knowing Friction exists.

## 2.4 Ordering and phases

The `order` number in `add_system` is the simplest scheduling scheme, and it is also fragile. Two mods that both pick order 50 run in whatever order they registered, which depends on load order. Engines that host many mods replace bare numbers with one of two better schemes.

- **Named phases.** The engine defines phases like `input`, `pre_physics`, `physics`, `post_physics` and `render_prep`, and each system declares its phase. Mods rarely need finer control than that.
- **Explicit constraints.** A system says “run after `base:movement`” or “before `farming:growth`”. The engine sorts systems topologically and reports cycles. This is the same idea as Harmony’s before and after (second book, 5.2), applied to whole systems.

Exercise 2.2 replaces `order` with constraints.

## 2.5 Resources and handles

Textures, meshes and sounds are expensive, so engines load each once and share it. A resource manager hands out **handles**, small ids or reference-counted pointers, instead of the data itself. Two consequences for modders follow.

- **Leaks come from holding handles.** A mod that keeps a handle in a global table keeps the resource in memory forever. When players report memory that grows with every level load, look for mods that cache handles.
- **Replacement happens at the path level.** Most engines resolve a resource path once, then use the handle. A mod that replaces a file after the game has loaded it changes nothing until the next load. This is why the virtual file system of Chapter 4 must be in place before the engine resolves its first path.

## 2.6 Embedded scripting

Many engines embed a scripting language: Lua is the most common choice, but games also embed Python, JavaScript, C# through Mono or .NET, or their own languages. The engine exposes a set of functions and objects to scripts, the **binding layer**, and that layer is the real modding API whatever the documentation says. Three properties of the binding layer decide how good a scripting platform is.

1. **What crosses the boundary.** Copies of data are safe but slow. References into engine objects are fast but can outlive the object, which crashes the game.
2. **Who owns the script state.** One shared state lets mods talk to each other cheaply and break each other easily. One state per mod, as Chapter 7 uses, isolates them.
3. **Whether scripts can be stopped.** A script that loops forever freezes the game unless the engine can interrupt it. Chapter 7 shows how.

## 2.7 Finding extension points in an engine you do not own

When a game has no official modding API, you look for the extension points it already has. In order of preference:

1. **Data files.** Anything the game reads from a file, it can read from a modded file. Many “hard to mod” games turn out to be data-driven underneath.
2. **Configuration and command lines.** Debug consoles, launch options and config files often expose more than menus do.
3. **Logs.** Log messages name systems and load stages, which tells you where in the loop things happen.
4. **Public symbols and metadata.** Managed games (.NET, Java) carry type and method names. Native games sometimes ship symbol files. Names tell you where to hook without reading machine code.
5. **Runtime patching.** Only when the above are not enough, and only within the limits of Chapter 1.

Keep a written map of what you find: which system runs where, which files it reads, which methods matter. That map is what lets your platform survive game updates (Chapter 11).

## 2.8 What a moddable engine should offer

If you are the game developer, these are the features that make the difference between a game people mod and a game people mod in spite of you.

- Namespaced registries for every kind of content, with owner tracking.
- A virtual file system with mod layers, so mods never edit the install.
- Systems scheduled by phase and constraint, not raw numbers.
- Event hooks for the things mods most often want: load, save, tick, spawn, death, craft.
- A scripting layer with per-mod state, budgets and error isolation.
- Reflection for content types, so tools and saves need no per-type code.
- Stable ids in saves, and a migration path when ids change (second book, Chapter 11).
- Error messages that name the mod responsible.

## Exercises

1. Add an `unregister_owner(owner)` method to `World` that removes every system and component store a mod registered, so the mod can be unloaded without restarting the game. What must also happen to the registry?
2. Replace the `order` number with constraints: `add_system(name, fn, owner, after=(), before=())`. Sort systems topologically, keep registration order among systems with no constraint between them, and raise an error that names the systems in a cycle.
3. Write `World.validate()` that checks every stored component is an instance of the class registered for its type id, and reports the entity, type id and owning mod of each mismatch.

# Part II: The Mod Platform
