# Expert Game Modding: Platforms, Engines and Ecosystems

Dec 25, 2026 · @Mark Gidley

## Preface

*Modding Games* took you from a first texture swap to a published mod. *Advanced Game Modding* took you from one mod to a project that thousands of players and other modders rely on: binary formats, runtime patching, mod APIs, multiplayer, saves, testing and security. This third book is about the layer underneath all of that. It is about the platforms, engines and ecosystems that mods live in, and about the people who build them.

An expert modder is rarely just writing a mod. They write the loader that resolves a hundred mods’ dependencies and explains why two of them cannot coexist. They build the virtual file system that lets fifty mods overlay one game folder without touching it. They design the patch format that lets two mods edit the same item without one silently erasing the other. They run the infrastructure that ships updates to a million installs, finds the one mod behind a crash among two hundred, and ports everything when the game updates. Some of them go further, into engine reimplementations, or from a mod to a studio.

The rules have not changed. Everything in this book is for single-player play, for officially supported multiplayer channels, or for your own games and tools. It does not teach cheating in online games, bypassing anti-cheat or DRM, or redistributing a game’s files. Chapter 1 sets out where expert work meets the law and the licences you will deal with.

### Who it is for

1. **Platform builders.** You maintain, or want to write, a mod loader, mod manager, framework, launcher or mod repository.
2. **Leads of large projects.** You run a total conversion, a big overhaul or a popular modpack, with a team and many users.
3. **Game developers.** You want your game to be a first-class modding platform, and you want to know what mod platforms need from an engine.

### What it assumes

You have read *Advanced Game Modding* or have equivalent experience: you know manifests, load orders, Harmony-style patching, mod APIs, save migration and continuous integration. You read Python comfortably, and some Lua. Chapter 7 is easier if you have read *Advanced Lua*, and Chapter 2 if you have read *Game Programming Fundamentals*.

### How the examples were checked

Every Python example was run with Python 3.13 on Linux, and the output shown is what it printed, apart from temporary folder names and Git commit ids, which change on every run. Lua examples were run in Lua 5.4 through the lupa library (version 2.9). Chapter 8 uses the `cryptography` package (version 50) for Ed25519 signatures. Listings that could not be run here say **not run** in their first line. Appendix F lists exactly what was and was not run.

Where the book describes a standard, a law, a paper or a company programme, the page it relies on was opened and read in December 2026, and Appendix E lists those pages. Laws and platform terms change, and nothing here is legal advice.

### How the book is organised

- **Part I, Expert ground (Chapters 1 and 2):** the law and licences behind expert work, and how game engines are built, seen from the modder’s side.
- **Part II, The mod platform (Chapters 3 to 7):** dependency resolution that explains its failures, virtual file systems, structured patching of game data, hot reload, and resource budgets for script mods.
- **Part III, Ecosystem infrastructure (Chapters 8 to 11):** content-addressed distribution and delta updates, reproducible modpacks and finding culprit mods, crash triage at scale, and porting mods across game updates.
- **Part IV, Expert projects (Chapters 12 to 15):** source ports and engine reimplementations, leading a large mod team, turning modding into a career or a commercial game, and a capstone that joins the book’s pieces into one platform.
- **Appendices:** exercise solutions, a glossary, checklists, the Tinkerton 3 listings, resources, and what was run.

### The running example: Tinkerton 3

The first book used Tinkerton, a small crafting game, to show what a mod loader does. The second grew it into Tinkerton 2 with an archive format, a patcher, an event bus and lockstep multiplayer. This book builds Tinkerton 3, a mod platform: a type registry and entity-component world, a semantic-version resolver with conflict explanations, a layered virtual file system, a patch engine for JSON Patch, Merge Patch and keyed lists, hot reload with state handoff, budgeted Lua script mods, content-defined chunking with signed manifests, dependency-aware bisection and delta debugging, crash bucketing, and porting tools. Chapter 15 joins them. Each piece is a short Python module in a `tinkerton3` package, small enough to read in one sitting, and every exercise that uses it can be checked by running it. Appendix D lists the modules.

### Conventions

- Code is in monospace. A block that starts with `Output` shows what the code printed.
- File paths use forward slashes.
- Each chapter ends with exercises. Solutions are in Appendix A. Try each one before you look.
- “The first book” means *Modding Games* and “the second book” means *Advanced Game Modding*. A reference like “second book, 8.4” points to a section there.

# Part I: Expert Ground

## Chapter 1: The Law, Licences and Terms Behind Expert Work

Expert modding work touches more legal ground than writing a mod does. A mod uses a game. A platform analyses how the game works, is reused by hundreds of other people, accepts contributions from strangers, and may handle players’ data. This chapter maps that ground so you know which questions to ask and when to ask a lawyer. It is not legal advice, and laws differ between countries.

### 1.1 What changes at the expert level

Four things change when you move from a mod to a platform.

1. **You study the game more deeply.** A loader or framework needs to know how the game starts, loads files and calls code. That is closer to reverse engineering than editing a data file is.
2. **Other people build on your work.** Your licence decides what they may do with your code, and theirs decides what you may do with theirs.
3. **Strangers contribute.** Every pull request raises the question of whether the contributor had the right to give you that code.
4. **You hold data.** Crash reports, accounts and download logs belong to real people.

None of these is a reason to stop. Each is a reason to decide deliberately rather than by accident.

### 1.2 Reverse engineering for interoperability

Many jurisdictions allow some reverse engineering when the purpose is to make an independently created program work with another one. Two examples show the shape of these rules.

In the European Union, Article 6 of Directive 2009/24/EC on the legal protection of computer programs allows reproduction and translation of a program’s code without the rightholder’s permission when this is indispensable to obtain the information needed for interoperability of an independently created program. The person must be a licensee or otherwise entitled to use a copy, the information must not have been readily available already, and the acts must be confined to the parts of the program needed for interoperability. Article 6(2) then limits what you do with the result: the information may not be used for other purposes, may not be given to others unless that is necessary for interoperability, and may not be used to make a program substantially similar in its expression.

In the United States, 17 U.S.C. section 1201(f) allows a person who has lawfully obtained the right to use a copy of a program to get around a technical protection measure in order to identify and analyse the elements needed for interoperability of an independently created program, when those elements were not readily available. The information may be shared only to enable interoperability, and none of this may infringe copyright or break other laws.

Read what these rules do *not* say.

- They are about interoperability with an independently created program. A loader that lets mods talk to a game is a strong fit. A tool that unlocks paid content or defeats copy protection so people can play without buying is not.
- They do not override every contract. A game’s licence agreement or terms of service may restrict reverse engineering, and how far such terms can be enforced depends on where you live.
- They do not make online cheating legal or acceptable. Anti-cheat systems exist to protect other players, and this book never helps you get around them.

The practical rule for expert work: analyse only what your platform needs, keep a record of why you needed it, never ship the game’s own code or assets, and prefer official documentation, SDKs and data formats whenever they exist.

### 1.3 Choosing a licence for a platform

A mod is often published with no licence at all. A platform cannot be. Without a licence, nobody else may legally copy, change or redistribute your code, which defeats the point of a framework. The common choices fall into three families.

| Family | Examples | What others must do | Fits |
| --- | --- | --- | --- |
| Permissive | MIT, BSD, Apache-2.0 | Keep your copyright notice (Apache-2.0 also has patent and notice terms) | Libraries you want everyone to use, including closed mods |
| Weak copyleft | LGPL, MPL-2.0 | Share changes to your files; their own code can stay closed | Frameworks where you want fixes back but not to control dependants |
| Strong copyleft | GPL-3.0 | Release the whole combined work under the GPL when they distribute it | Tools and engines you want to keep open, such as reimplementations |

Two details matter for game modding in particular.

- **Your code runs inside a proprietary game.** A GPL loader that is injected into a closed-source game creates questions about what the “combined work” is. Many modding frameworks choose permissive or weak copyleft licences partly to avoid that argument. If you want strong copyleft for a framework that loads into a closed game, take advice first.
- **Code and art need different licences.** Software licences fit code badly when applied to textures and music. Creative Commons licences such as CC BY 4.0 fit art better. Put each in its own folder with its own licence file, and say so in the README.

Mark every source file with an SPDX identifier, a one-line comment like `SPDX-License-Identifier: MIT`. Tools can then check the licences of a whole modpack automatically, and Exercise 1.3 asks you to write one.

### 1.4 Accepting contributions safely

When someone sends a pull request, you need some assurance that they had the right to send it. There are two common mechanisms.

**A contributor licence agreement (CLA)** is a document each contributor signs, usually once, that grants the project rights to their contributions. CLAs are thorough but add friction, and some contributors refuse to sign them.

**The Developer Certificate of Origin (DCO)** is lighter. It is a short statement, copyright the Linux Foundation and its contributors, in which a contributor certifies one of three things: that they wrote the contribution and may submit it under the project’s licence, that it is based on earlier work under a suitable open-source licence they may submit with changes, or that it came to them from someone who certified one of those and they have not changed it. A fourth clause records that they understand the contribution and their sign-off are public and kept indefinitely.

Contributors agree to the DCO by adding a line like `Signed-off-by: Ana Ruiz <ana@example.org>` to each commit. Git adds it for you with `git commit --signoff` (or `-s`). Git’s own documentation is careful to say that the meaning of a sign-off depends on the project, so your CONTRIBUTING file must state that a sign-off means agreement to the DCO. Chapter 13 builds a checker that rejects unsigned commits.

### 1.5 Platform and brand terms

Every large game publishes rules for fan works and mods, and an expert should read them before building on the game. They differ a great deal. Minecraft’s usage guidelines are a useful example of what such rules contain. In December 2026 they said that a mod may be distributed only as the mod, not as a modded copy of the game; that a mod may not add play-to-earn features or tie in-game features to ownership outside the game, such as an NFT; and that material using the brand should carry a prominent disclaimer that it is not an official product and not approved by or associated with Mojang or Microsoft.

Other publishers allow paid mods through their own stores, as Chapter 14 describes. Still others say nothing at all, which does not mean anything is allowed. Make a short file for each game your platform supports, with links to its terms, what they allow, and the date you last read them.

### 1.6 Data you will hold

A platform collects data even if it does not mean to: crash reports contain user names in file paths, download logs contain IP addresses, and accounts contain email addresses. The second book (16.3) covered consent for crash reports. At platform scale add three habits.

1. **Collect less.** Strip home directory names from paths and hash machine identifiers before they leave the player’s computer. Chapter 10’s triage works on stack frames and needs neither.
2. **Keep it for a stated time.** Delete raw reports after the period your privacy notice gives, and keep only aggregated counts.
3. **Know your obligations.** Data protection laws apply to hobby projects too. If players in many countries use your platform, read the rules that apply to you or ask for advice.

### 1.7 A checklist before you start

- Is there an official SDK, modding API or documented format? Use it first.
- Is the analysis you plan needed for interoperability, and is it limited to what you need?
- Does the game’s licence agreement or modding policy restrict what you plan?
- Does your platform avoid shipping the game’s code and assets?
- Have you chosen a licence for code and a separate one for art?
- Does CONTRIBUTING say what a sign-off means?
- Do you know what personal data you collect and for how long?

### Exercises

1. A player asks you to add a feature to your loader that unlocks a game’s paid cosmetic items for free. Using section 1.2, write two or three sentences explaining why you will not, and suggest something you could build instead.
2. You maintain an MIT-licensed framework. A contributor offers a module copied from a GPL-3.0 project. What happens to your framework’s licence if you accept it, and what are your options?
3. Write a Python function `licence_report(root)` that walks a folder, reads the first five lines of every `.py`, `.lua` and `.cs` file, and returns a count of SPDX identifiers found, plus a list of files with none.

## Chapter 2: Engine Architecture for Modders

Every mod platform is shaped by the engine underneath it. Where you can hook code, what a mod can add and how mods collide all follow from how the engine stores objects, runs its loop and loads resources. This chapter looks at engines from the modder’s side and builds a small entity-component world with the extension points a moddable engine needs.

### 2.1 The main loop and where mods run

Almost every game is a loop. Each pass reads input, advances the simulation, and draws a frame. Many engines advance the simulation in fixed steps, often called ticks, while drawing as fast as the hardware allows. The difference matters to modders.

- Code that runs **per tick** sees a deterministic, fixed time step. Simulation mods belong here, and so do budgets (Chapter 7) and hot reload safe points (Chapter 6).
- Code that runs **per frame** runs a variable number of times per second. Visual effects and UI belong here. Gameplay logic here behaves differently on fast and slow machines.
- Code that runs **on events** (an item is crafted, a level loads) runs only when something happens. Most mod logic should be here, because it costs nothing when nothing happens.

When you study a game, the first question is which of these three hooks it offers mods, and where in the loop each one runs.

### 2.2 Three ways to model game objects

Engines model the things in a game world in one of three broad ways, and each one is extended by mods differently.

| Model | How objects are built | How a mod adds behaviour | Typical collision between mods |
| --- | --- | --- | --- |
| Inheritance | Classes like `Monster` extends `Creature` extends `Entity` | Subclass, or patch methods at runtime | Two mods patch the same method |
| Components on objects | A game object holds a list of components with data and code | Add a component to existing objects | Two mods add components that fight over the same data |
| Entity-component-system (ECS) | Entities are ids, components are plain data, systems are functions over components | Register new component types and new systems | Two systems run in the wrong order, or write the same component |

Older engines lean towards inheritance, which is why so much expert modding of them is runtime patching (second book, Chapters 5 to 7). Unity’s GameObjects follow the component model. Data-oriented engines and many newer games use ECS. ECS is the most mod-friendly of the three, because a mod adds new types and new systems instead of editing old ones.

### 2.3 Registries and reflection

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

### 2.4 Ordering and phases

The `order` number in `add_system` is the simplest scheduling scheme, and it is also fragile. Two mods that both pick order 50 run in whatever order they registered, which depends on load order. Engines that host many mods replace bare numbers with one of two better schemes.

- **Named phases.** The engine defines phases like `input`, `pre_physics`, `physics`, `post_physics` and `render_prep`, and each system declares its phase. Mods rarely need finer control than that.
- **Explicit constraints.** A system says “run after `base:movement`” or “before `farming:growth`”. The engine sorts systems topologically and reports cycles. This is the same idea as Harmony’s before and after (second book, 5.2), applied to whole systems.

Exercise 2.2 replaces `order` with constraints.

### 2.5 Resources and handles

Textures, meshes and sounds are expensive, so engines load each once and share it. A resource manager hands out **handles**, small ids or reference-counted pointers, instead of the data itself. Two consequences for modders follow.

- **Leaks come from holding handles.** A mod that keeps a handle in a global table keeps the resource in memory forever. When players report memory that grows with every level load, look for mods that cache handles.
- **Replacement happens at the path level.** Most engines resolve a resource path once, then use the handle. A mod that replaces a file after the game has loaded it changes nothing until the next load. This is why the virtual file system of Chapter 4 must be in place before the engine resolves its first path.

### 2.6 Embedded scripting

Many engines embed a scripting language: Lua is the most common choice, but games also embed Python, JavaScript, C# through Mono or .NET, or their own languages. The engine exposes a set of functions and objects to scripts, the **binding layer**, and that layer is the real modding API whatever the documentation says. Three properties of the binding layer decide how good a scripting platform is.

1. **What crosses the boundary.** Copies of data are safe but slow. References into engine objects are fast but can outlive the object, which crashes the game.
2. **Who owns the script state.** One shared state lets mods talk to each other cheaply and break each other easily. One state per mod, as Chapter 7 uses, isolates them.
3. **Whether scripts can be stopped.** A script that loops forever freezes the game unless the engine can interrupt it. Chapter 7 shows how.

### 2.7 Finding extension points in an engine you do not own

When a game has no official modding API, you look for the extension points it already has. In order of preference:

1. **Data files.** Anything the game reads from a file, it can read from a modded file. Many “hard to mod” games turn out to be data-driven underneath.
2. **Configuration and command lines.** Debug consoles, launch options and config files often expose more than menus do.
3. **Logs.** Log messages name systems and load stages, which tells you where in the loop things happen.
4. **Public symbols and metadata.** Managed games (.NET, Java) carry type and method names. Native games sometimes ship symbol files. Names tell you where to hook without reading machine code.
5. **Runtime patching.** Only when the above are not enough, and only within the limits of Chapter 1.

Keep a written map of what you find: which system runs where, which files it reads, which methods matter. That map is what lets your platform survive game updates (Chapter 11).

### 2.8 What a moddable engine should offer

If you are the game developer, these are the features that make the difference between a game people mod and a game people mod in spite of you.

- Namespaced registries for every kind of content, with owner tracking.
- A virtual file system with mod layers, so mods never edit the install.
- Systems scheduled by phase and constraint, not raw numbers.
- Event hooks for the things mods most often want: load, save, tick, spawn, death, craft.
- A scripting layer with per-mod state, budgets and error isolation.
- Reflection for content types, so tools and saves need no per-type code.
- Stable ids in saves, and a migration path when ids change (second book, Chapter 11).
- Error messages that name the mod responsible.

### Exercises

1. Add an `unregister_owner(owner)` method to `World` that removes every system and component store a mod registered, so the mod can be unloaded without restarting the game. What must also happen to the registry?
2. Replace the `order` number with constraints: `add_system(name, fn, owner, after=(), before=())`. Sort systems topologically, keep registration order among systems with no constraint between them, and raise an error that names the systems in a cycle.
3. Write `World.validate()` that checks every stored component is an instance of the class registered for its type id, and reports the entity, type id and owning mod of each mismatch.

# Part II: The Mod Platform

## Chapter 3: Dependency Resolution That Explains Itself

The first book (8.3) introduced version ranges in mod manifests. A mod manager with a dozen mods can check them one by one. A platform with hundreds of mods, each with several versions and each declaring dependencies and incompatibilities, needs a resolver: a program that finds one version of each mod such that every requirement holds, or proves that none exists and explains why. This chapter builds one and shows why the explanation matters as much as the answer.

### 3.1 The problem

Each mod version declares two kinds of rule.

- **Requires:** `farming 1.2.0` requires `corelib >=1.4.0` and `uikit >=2.0.0`.
- **Breaks:** `newmaps 1.0.0` breaks every version of `oldmaps`.

The player supplies a list of mods they want, possibly with ranges. The resolver must pick exactly one version of each mod it installs. In general this problem is NP-complete: version selection with arbitrary constraints can encode Boolean satisfiability. In practice mod dependency graphs are small and shallow, and a well-built backtracking search solves them in milliseconds. The hard part is not speed. It is telling a player, in words they understand, why their list cannot work.

### 3.2 Versions and ranges

Semantic Versioning 2.0.0 defines a version as MAJOR.MINOR.PATCH with an optional pre-release after a hyphen and optional build metadata after a plus sign. Its precedence rules say that a pre-release sorts below its release (`1.0.0-alpha` < `1.0.0`), that pre-release identifiers are compared one at a time with numeric identifiers compared as numbers and ranking below alphanumeric ones, that a longer set of identifiers ranks higher when all earlier ones are equal, and that build metadata is ignored for precedence.

The specification does not define ranges. The caret (`^`) and tilde (`~`) operators that mod manifests use come from package managers such as npm and Cargo, and different tools differ in the details. Tinkerton 3 uses the common meanings:

- `^1.2.0` means `>=1.2.0 <2.0.0`. Below 1.0.0, the caret is narrower: `^0.3.1` means `>=0.3.1 <0.4.0`, because pre-1.0 minor versions are allowed to break things.
- `~1.2.0` means `>=1.2.0 <1.3.0`.
- Bounds can be combined with spaces (AND), alternatives with `||` (OR), and `*` matches anything.
- A pre-release only matches a range that names a pre-release of the same version, so `^1.0.0` does not quietly install `1.1.0-rc.1`.

```python
"""Semantic versions and version constraints, enough for a mod loader."""
import re

_V = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")


class Version:
    def __init__(self, text):
        m = _V.match(text.strip())
        if not m:
            raise ValueError(f"not a semantic version: {text!r}")
        self.text = text.strip()
        self.core = tuple(int(g) for g in m.group(1, 2, 3))
        self.pre = tuple(m.group(4).split(".")) if m.group(4) else ()

    def _key(self):
        # A release sorts after its pre-releases: 1.0.0-rc.1 < 1.0.0.
        pre = tuple((0, int(p)) if p.isdigit() else (1, p) for p in self.pre)
        return (self.core, 0 if self.pre else 1, pre)

    def __lt__(self, o): return self._key() < o._key()
    def __le__(self, o): return self._key() <= o._key()
    def __eq__(self, o): return self._key() == o._key()
    def __hash__(self): return hash(self._key())
    def __repr__(self): return self.text


def _caret_upper(v):
    major, minor, patch = v.core
    if major > 0:
        return Version(f"{major + 1}.0.0")
    if minor > 0:
        return Version(f"0.{minor + 1}.0")
    return Version(f"0.0.{patch + 1}")


class Constraint:
    """'^1.2.0', '~1.2.0', '>=1.0.0 <2.0.0', '1.4.2', '*', joined by '||'."""
    def __init__(self, text):
        self.text = text.strip()
        self.alternatives = []           # list of [(op, Version)]
        for alt in self.text.split("||"):
            parts = []
            for tok in alt.split():
                if tok == "*":
                    continue
                if tok.startswith("^"):
                    v = Version(tok[1:])
                    parts += [(">=", v), ("<", _caret_upper(v))]
                elif tok.startswith("~"):
                    v = Version(tok[1:])
                    parts += [(">=", v), ("<", Version(f"{v.core[0]}.{v.core[1] + 1}.0"))]
                else:
                    m = re.match(r"^(>=|<=|>|<|=)?(.+)$", tok)
                    parts.append((m.group(1) or "=", Version(m.group(2))))
            self.alternatives.append(parts)

    def allows(self, v):
        for parts in self.alternatives:
            ok = True
            for op, bound in parts:
                if op == ">=" and not bound <= v: ok = False
                elif op == ">" and not bound < v: ok = False
                elif op == "<=" and not v <= bound: ok = False
                elif op == "<" and not v < bound: ok = False
                elif op == "=" and not v == bound: ok = False
            # Pre-releases match only if a bound in this range names one.
            if ok and v.pre and not any(b.pre and b.core == v.core for _, b in parts):
                ok = False
            if ok:
                return True
        return False

    def __repr__(self): return self.text
```

A quick check against the precedence chain and some ranges:

```python
from tinkerton3.semver import Version as V, Constraint as C
print(sorted(V(x) for x in ["1.0.0","1.0.0-rc.1","1.0.0-alpha","0.9.9","1.0.0-alpha.2","1.0.0-beta"]))
for c,v in [("^1.2.0","1.9.9"),("^1.2.0","2.0.0"),("^0.3.1","0.3.9"),("^0.3.1","0.4.0"),("~1.2.0","1.3.0"),(">=1.0.0 <2.0.0 || ^3.0.0","3.1.0"),("^1.0.0","1.1.0-rc.1"),(">=1.1.0-rc.1","1.1.0-rc.2")]:
    print(c, v, C(c).allows(V(v)))
```

```
Output
[0.9.9, 1.0.0-alpha, 1.0.0-alpha.2, 1.0.0-beta, 1.0.0-rc.1, 1.0.0]
^1.2.0 1.9.9 True
^1.2.0 2.0.0 False
^0.3.1 0.3.9 True
^0.3.1 0.4.0 False
~1.2.0 1.3.0 False
>=1.0.0 <2.0.0 || ^3.0.0 3.1.0 True
^1.0.0 1.1.0-rc.1 False
>=1.1.0-rc.1 1.1.0-rc.2 True
```

### 3.3 Backtracking with good choices

A resolver is a search. At each step it picks a mod that something requires but no version has been chosen for, tries its versions newest first, and recurses. If it runs out of versions, it goes back and changes an earlier choice. Two choices make this fast in practice.

1. **Most constrained first.** Decide the mod with the fewest remaining candidates. A mod with one possible version is not really a choice, and deciding it early exposes conflicts early.
2. **Check against what is already chosen.** Before trying a version, check that its own requirements and breaks agree with every version already chosen, not only that it satisfies the requirements on it.

The second point is easy to miss. The first draft of this chapter's resolver checked only the rules *on* a candidate, and it happily chose `uikit 3.0.0`, which needs `corelib ^2.0.0`, after it had already chosen `corelib 1.4.0`. The fix is the third check in `_candidates` below.

### 3.4 Learning from conflicts

Plain backtracking has a weakness. Suppose a player has twenty texture packs, each with several versions, plus two mods that can never share a library. The search chooses the texture packs, reaches the two mods, fails, and then dutifully tries every other version of every texture pack, failing identically each time, because the conflict had nothing to do with them.

**Conflict-directed backjumping** fixes this. When a step fails, it returns not just "failed" but the set of earlier decisions that caused the failure. Each decision then checks: was I part of the cause? If not, trying my other versions cannot help, so it passes the failure straight up. If it was, it tries its next version and, if all fail, passes up the union of causes minus itself.

PubGrub, the algorithm Natalie Weizenbaum designed for the Dart package manager pub and announced in April 2018, goes further. It represents every rule as an incompatibility, a set of terms that cannot all be true, and when it hits a conflict it derives a new incompatibility that records the root cause, a technique from SAT solvers called conflict-driven clause learning. Each derived incompatibility remembers the two it came from, which forms a proof, and PubGrub turns that proof into plain English. Backjumping is a smaller step on the same road, and it is enough for most mod platforms.

Here is the resolver, in `tinkerton3/resolve.py`.

```python
"""A backtracking dependency resolver that explains failures.

It uses conflict-directed backjumping: when a choice fails, the resolver
learns which earlier choices caused the failure and jumps straight back to
the most recent of them, instead of trying every alternative in between.
"""
from .semver import Version, Constraint


class Unsatisfiable(Exception):
    def __init__(self, reasons):
        self.reasons = reasons
        super().__init__("\n".join(reasons))


class Resolver:
    def __init__(self, index, backjump=True):
        self.backjump = backjump
        # index: {mod: {version: {"requires": {dep: rng}, "breaks": {dep: rng}}}}
        self.index = {m: {Version(v): meta for v, meta in vs.items()}
                      for m, vs in index.items()}
        self.attempts = 0

    def resolve(self, root_requires):
        reqs = [(dep, Constraint(rng), "your mod list") for dep, rng in root_requires.items()]
        solution, conflict = self._solve({}, reqs, [])
        if solution is None:
            raise Unsatisfiable(conflict[1])
        return {m: v for m, v in sorted(solution.items())}

    # --- internals -------------------------------------------------------
    def _rules_on(self, mod, chosen, reqs):
        """Every constraint touching `mod`: requirements and 'breaks' rules."""
        rules = [(c, src, "requires") for dep, c, src in reqs if dep == mod]
        for other, ver in chosen.items():
            for dep, rng in self.index[other][ver].get("breaks", {}).items():
                if dep == mod:
                    rules.append((Constraint(rng), f"{other} {ver}", "breaks"))
        return rules

    def _candidates(self, mod, chosen, reqs):
        rules = self._rules_on(mod, chosen, reqs)
        ok, blame = [], {}
        for v in sorted(self.index.get(mod, {}), reverse=True):    # newest first
            why = None
            for c, src, kind in rules:
                if (kind == "requires") != c.allows(v):
                    why = (src, kind, c)
                    break
            if why is None:
                # Would this version break something already chosen?
                for dep, rng in self.index[mod][v].get("breaks", {}).items():
                    if dep in chosen and Constraint(rng).allows(chosen[dep]):
                        why = (f"{dep} {chosen[dep]}", "is broken by", Constraint(rng))
                        break
            if why is None:
                # Do this version's own requirements fit what is already chosen?
                for dep, rng in self.index[mod][v].get("requires", {}).items():
                    if dep in chosen and not Constraint(rng).allows(chosen[dep]):
                        why = (f"{dep} {chosen[dep]}", "needs", Constraint(rng))
                        break
            if why is None:
                ok.append(v)
            else:
                blame[v] = why
        return ok, blame

    @staticmethod
    def _source_mod(src):
        return None if src == "your mod list" else src.split()[0]

    def _solve(self, chosen, reqs, path):
        open_mods = sorted({dep for dep, _, _ in reqs if dep not in chosen})
        if not open_mods:
            return dict(chosen), None
        # Decide the most constrained mod first (fewest candidates).
        options = {m: self._candidates(m, chosen, reqs) for m in open_mods}
        mod = min(open_mods, key=lambda m: (len(options[m][0]), m))
        cands, blame = options[mod]

        if mod not in self.index:
            srcs = {src for dep, _, src in reqs if dep == mod}
            causes = {self._source_mod(s) for s in srcs} - {None}
            return None, (causes, [f"{mod} is required by {', '.join(sorted(srcs))}, "
                                   "but no such mod exists in the index"])

        causes, reasons = set(), []
        for v, (src, kind, c) in blame.items():
            if self._source_mod(src):
                causes.add(self._source_mod(src))
        if not cands:
            lines = [f"no version of {mod} can be used:"]
            for v, (src, kind, c) in sorted(blame.items(), reverse=True):
                verb = {"requires": f"requires {mod} {c}",
                        "breaks": f"declares it breaks {mod} {c}",
                        "is broken by": f"is already chosen, and {mod} {v} breaks {src.split()[0]} {c}",
                        "needs": f"is already chosen, but {mod} {v} needs {src.split()[0]} {c}"}[kind]
                lines.append(f"  {mod} {v} is ruled out: {src} {verb}")
            return None, (causes, lines)

        for v in cands:
            self.attempts += 1
            meta = self.index[mod][v]
            new_reqs = reqs + [(d, Constraint(r), f"{mod} {v}")
                               for d, r in meta.get("requires", {}).items()]
            sol, conflict = self._solve({**chosen, mod: v}, new_reqs, path + [mod])
            if sol is not None:
                return sol, None
            c_causes, c_reasons = conflict
            if self.backjump and mod not in c_causes:
                return None, conflict            # backjump: this choice is irrelevant
            causes |= c_causes - {mod}
            reasons += [f"if {mod} is {v}:"] + ["  " + r for r in c_reasons]
        return None, (causes, reasons)


def lockfile(solution, index_hashes):
    """A lockfile pins exact versions and the hash of each archive."""
    return {"lock_version": 1,
            "mods": {m: {"version": str(v), "sha256": index_hashes[(m, str(v))]}
                     for m, v in solution.items()}}
```

Every rule carries its source, either a chosen mod version like `newmaps 1.0.0` or the player's own list. That is what lets a failure name causes, and what lets a decision tell whether it was one of them.

### 3.5 The resolver at work

```python
import sys, json, hashlib; sys.path.insert(0, "..")
from tinkerton3.resolve import Resolver, Unsatisfiable, lockfile

INDEX = {
    "corelib":   {"1.4.0": {}, "2.0.0": {}, "2.1.0": {}},
    "uikit":     {"3.0.0": {"requires": {"corelib": "^2.0.0"}},
                  "2.5.0": {"requires": {"corelib": "^1.2.0"}}},
    "farming":   {"1.2.0": {"requires": {"corelib": ">=1.4.0", "uikit": ">=2.0.0"}}},
    "oldmaps":   {"0.9.0": {"requires": {"corelib": "~1.4.0"}}},
    "newmaps":   {"1.0.0": {"requires": {"corelib": "^2.1.0"},
                            "breaks": {"oldmaps": "*"}}},
}

r = Resolver(INDEX)
sol = r.resolve({"farming": "^1.0.0"})
print("farming alone:", sol, f"({r.attempts} choices)")

r = Resolver(INDEX)
sol = r.resolve({"farming": "^1.0.0", "oldmaps": "*"})
print("farming + oldmaps:", sol, f"({r.attempts} choices)")

hashes = {(m, v): hashlib.sha256(f"{m}-{v}.zip".encode()).hexdigest()[:16]
          for m, vs in INDEX.items() for v in vs}
print(json.dumps(lockfile(sol, hashes), indent=2))

try:
    Resolver(INDEX).resolve({"newmaps": "*", "oldmaps": "*"})
except Unsatisfiable as e:
    print("newmaps + oldmaps cannot be installed together:")
    print(e)

try:
    Resolver(INDEX).resolve({"uikit": "^3.0.0", "oldmaps": "*"})
except Unsatisfiable as e:
    print("uikit 3 + oldmaps cannot be installed together:")
    print(e)
```

```
Output
farming alone: {'corelib': 2.1.0, 'farming': 1.2.0, 'uikit': 3.0.0} (3 choices)
farming + oldmaps: {'corelib': 1.4.0, 'farming': 1.2.0, 'oldmaps': 0.9.0, 'uikit': 2.5.0} (4 choices)
{
  "lock_version": 1,
  "mods": {
    "corelib": {
      "version": "1.4.0",
      "sha256": "d796d0505a72aae9"
    },
    "farming": {
      "version": "1.2.0",
      "sha256": "62823c79e922ec9f"
    },
    "oldmaps": {
      "version": "0.9.0",
      "sha256": "749b5e599a6745fa"
    },
    "uikit": {
      "version": "2.5.0",
      "sha256": "90ecc4f63765a79c"
    }
  }
}
newmaps + oldmaps cannot be installed together:
if newmaps is 1.0.0:
  no version of oldmaps can be used:
    oldmaps 0.9.0 is ruled out: newmaps 1.0.0 declares it breaks oldmaps *
uikit 3 + oldmaps cannot be installed together:
if oldmaps is 0.9.0:
  if corelib is 1.4.0:
    no version of uikit can be used:
      uikit 3.0.0 is ruled out: corelib 1.4.0 is already chosen, but uikit 3.0.0 needs corelib ^2.0.0
      uikit 2.5.0 is ruled out: your mod list requires uikit ^3.0.0
```

Read the second run carefully. On its own, farming gets the newest everything. Adding oldmaps, which pins `corelib ~1.4.0`, makes the resolver step uikit back to 2.5.0, the newest version that still works with corelib 1.4.0. A naive "newest of everything" installer would have installed uikit 3.0.0 and crashed at load time.

The last failure reads like an argument: oldmaps forces corelib 1.4.0, uikit 3.0.0 needs corelib 2, and the player asked for uikit 3. Every line names a mod and a version. A mod manager can turn this into a sentence for the player, and Exercise 3.1 asks you to.

### 3.6 How much backjumping saves

```python
import sys; sys.path.insert(0, "..")
from tinkerton3.resolve import Resolver, Unsatisfiable

# Three unrelated texture packs with four versions each...
index = {f"tex{i}": {f"1.{v}.0": {} for v in range(4)} for i in range(3)}
# ...and two mods with five versions each that can never share a library.
index["x"] = {f"1.{v}.0": {"requires": {"shared": "^1.0.0"}} for v in range(5)}
index["y"] = {f"1.{v}.0": {"requires": {"shared": "^2.0.0"}} for v in range(5)}
index["shared"] = {"1.0.0": {}, "2.0.0": {}}
want = {f"tex{i}": "*" for i in range(3)} | {"x": "*", "y": "*"}

for flag in (False, True):
    r = Resolver(index, backjump=flag)
    try:
        r.resolve(want)
    except Unsatisfiable:
        print(f"backjump={flag}: gave up after {r.attempts} choices")
```

```
Output
backjump=False: gave up after 724 choices
backjump=True: gave up after 13 choices
```

Without backjumping, the search retries every combination of texture pack versions, 64 of them, against the same doomed pair. With it, the failure passes straight through the texture packs, which were never among its causes. The 13 choices are the three texture packs plus each of x's five versions and the shared library version each one forces. Add a few more irrelevant mods with a few more versions and the plain search runs for minutes while the backjumping one still finishes at once.

### 3.7 Lockfiles

Resolution answers "what could I install?" A **lockfile** records "what did I install?": exact versions and a hash of each archive. A modpack ships its lockfile, so every player gets byte-identical mods, and the next resolution starts from it. The rules are the same as for any package manager.

- Install from the lockfile when it exists and still satisfies the mod list. Resolve again only when the list changes or the player asks to update.
- Check every archive's hash on download. A mismatch is an error, never a warning.
- When updating one mod, keep every other pinned version unless the update forces a change, and show the player what moved.

Chapter 9 builds reproducible modpacks on top of lockfiles.

### 3.8 Rules for manifest authors

A resolver is only as good as the ranges it is given. Teach your mod authors these rules, and lint for them.

- Require the lowest version you actually tested with, using a caret: `^2.1.0`, not `>=2.1.0`, because the next major version may break you.
- Never require an exact version unless you must. Exact pins make conflicts inevitable when two mods pin different patches.
- Use `breaks` sparingly and precisely. `breaks: {"oldmaps": "<0.9.2"}` is better than `*` when a later version fixed the problem.
- Do not depend on what you do not use. Every extra dependency is another way to fail to resolve.

### Exercises

1. Write `explain(reasons)` that turns the resolver's indented reasons into a short paragraph for a player, such as: "oldmaps 0.9.0 needs corelib 1.4.x. uikit 3.0.0 needs corelib 2.x. You asked for uikit 3, so these cannot be installed together. Try removing oldmaps or allowing uikit 2."
2. Add optional dependencies: `"optional": {"betterui": "^1.0.0"}` means "if betterui is installed, it must match this range, but do not install it just for me". Implement it in `_rules_on` and `_candidates`, and test it.
3. Add `prefer` to `resolve(root_requires, prefer=lockfile_versions)` so that, when several versions are possible, the resolver tries the locked version first. Show that updating one mod's range leaves the others at their locked versions when possible.

## Chapter 4: Virtual File Systems and Overlays

The oldest way to install a mod is to copy its files over the game’s files. It is also the worst: the original files are gone, two mods silently overwrite each other, uninstalling means reinstalling the game, and nobody can tell which mod a file came from. Expert mod managers and moddable engines instead build a **virtual file system** (VFS): the game sees one folder, but it is assembled on the fly from the untouched install and a stack of mod folders. This chapter builds one and explains the design choices behind it.

### 4.1 Layers, priority and the overwrite folder

A layered VFS has three kinds of layer, from lowest to highest priority.

1. **The base layer:** the game install, read-only.
2. **Mod layers:** one per mod, read-only, in load order. A higher layer’s file hides a lower layer’s file at the same path.
3. **The overwrite layer:** the only writable layer. Anything the game writes, such as logs, settings and generated caches, lands here instead of in the install or in a mod’s folder.

This is the same design as Linux’s overlay filesystem, which unions a read-only lower directory with a writable upper one. Its documentation describes the two mechanisms every overlay needs. A **whiteout** records in an upper layer that a name has been deleted, so the lower file stays on disk but disappears from view; overlayfs uses a special character device or a zero-size file with an extended attribute for this. **Copy-up** happens when a lower file is opened for writing: the file is first copied to the upper layer, then changed there.

On Windows, Mod Organizer 2 does the same job with usvfs, a library that, in its own description, uses API hooking to fool file access functions into opening files that are really somewhere else, with the links visible only to the processes it starts. That is why Mod Organizer can run a game with hundreds of mods while the game folder stays clean. Tinkerton 3’s VFS is simpler: the game calls the VFS directly, as a game designed for modding would.

### 4.2 Paths are harder than they look

Games and their mods disagree about paths in three ways, and a VFS must settle all three before the first lookup.

- **Separators.** Windows-made mods use backslashes. Normalise to forward slashes.
- **Case.** Windows and macOS file systems usually ignore case; Linux does not. A mod that ships `Textures/Grass.png` must replace the game’s `textures/grass.png` on every system. Normalise case with `casefold()`, which handles more than English, and refuse a single layer that contains two files differing only in case, because one of them is unreachable.
- **Escapes.** A path containing `..` can climb out of the game folder. A VFS must refuse it, for safety as well as correctness (second book, 14.2).

### 4.3 Tinkerton 3’s VFS

```python
"""A layered virtual file system: the base game at the bottom, mods above it,
and a writable overwrite layer on top. Nothing on disk is ever changed except
the overwrite layer."""
import os
import posixpath
import shutil

WHITEOUT = ".delete"          # a file "foo.txt.delete" hides "foo.txt" below


def normalize(path):
    """Game-style path: forward slashes, case-insensitive, no escaping the root."""
    p = path.replace("\\", "/")
    parts = []
    for part in p.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            raise ValueError(f"path escapes the game folder: {path!r}")
        parts.append(part)
    return "/".join(parts).casefold()


class Layer:
    def __init__(self, name, root, writable=False):
        self.name, self.root, self.writable = name, root, writable

    def scan(self):
        """{normalized path: real path} for every file, plus whiteouts."""
        files, whiteouts = {}, set()
        for dirpath, _, names in os.walk(self.root):
            for n in names:
                real = os.path.join(dirpath, n)
                rel = os.path.relpath(real, self.root).replace(os.sep, "/")
                if rel.endswith(WHITEOUT):
                    whiteouts.add(normalize(rel[: -len(WHITEOUT)]))
                else:
                    key = normalize(rel)
                    if key in files:
                        raise ValueError(f"{self.name}: two files differ only in case: {rel}")
                    files[key] = real
        return files, whiteouts


class VFS:
    def __init__(self, layers):
        self.layers = layers              # lowest priority first
        self.rebuild()

    def rebuild(self):
        self.table = {}                   # path -> (layer, real path)
        self.history = {}                 # path -> [layer names, low to high]
        for layer in self.layers:
            files, whiteouts = layer.scan()
            for key in whiteouts:
                self.table.pop(key, None)
                self.history.setdefault(key, []).append(f"{layer.name} (deleted)")
            for key, real in files.items():
                self.table[key] = (layer, real)
                self.history.setdefault(key, []).append(layer.name)

    def open(self, path, mode="r"):
        key = normalize(path)
        if any(c in mode for c in "wa+"):
            return self._open_for_write(key, mode)
        if key not in self.table:
            raise FileNotFoundError(path)
        return open(self.table[key][1], mode)

    def _open_for_write(self, key, mode):
        top = self.layers[-1]
        if not top.writable:
            raise PermissionError("no writable layer")
        dest = os.path.join(top.root, *key.split("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        # Copy-on-write: appending to a lower file copies it up first.
        if "a" in mode and key in self.table and self.table[key][0] is not top:
            shutil.copyfile(self.table[key][1], dest)
        f = open(dest, mode)
        self.table[key] = (top, dest)
        self.history.setdefault(key, []).append(top.name)
        return f

    def listdir(self, path=""):
        prefix = normalize(path)
        prefix = prefix + "/" if prefix else ""
        names = {k[len(prefix):].split("/")[0] for k in self.table if k.startswith(prefix)}
        return sorted(names)

    def provider(self, path):
        return self.table[normalize(path)][0].name

    def conflicts(self):
        """Files that more than one layer provides, with the winner last."""
        return {k: v for k, v in sorted(self.history.items()) if len(v) > 1}
```

Three design decisions are worth naming.

- **Build a table once, look up in constant time.** `rebuild` walks every layer and records the winner for every path. Lookups during play are dictionary reads. Rebuild only when the mod list changes.
- **Whiteouts are ordinary files.** Overlayfs needs special device files because it is part of the kernel. A mod platform can use a naming convention, here `name.delete`, that any mod author can create in a zip.
- **History, not just winners.** `history` keeps every layer that provided each path, which turns a support question (“why is my grass purple?”) into a one-line lookup.

### 4.4 The VFS at work

```python
import sys, os, tempfile; sys.path.insert(0, "..")
from tinkerton3.vfs import VFS, Layer, normalize

def make(root, files):
    for rel, text in files.items():
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)

tmp = tempfile.mkdtemp()
base, hd, ui, over = (os.path.join(tmp, n) for n in ("base", "hd_textures", "better_ui", "overwrite"))
make(base, {"Textures/Grass.png": "base grass", "Textures/Rock.png": "base rock",
            "ui/menu.xml": "<menu/>", "ui/intro_video.txt": "long intro"})
make(hd, {"textures/grass.PNG": "HD grass", "textures/rock.png": "HD rock"})
make(ui, {"UI/Menu.xml": "<menu style='compact'/>", "ui/intro_video.txt.delete": ""})
os.makedirs(over)

vfs = VFS([Layer("base", base), Layer("hd_textures", hd),
           Layer("better_ui", ui), Layer("overwrite", over, writable=True)])

print(vfs.open("textures\\GRASS.png").read(), "<- from", vfs.provider("Textures/Grass.png"))
print(vfs.open("ui/menu.xml").read(), "<- from", vfs.provider("ui/menu.xml"))
print("ui/ contains:", vfs.listdir("ui"))
with vfs.open("logs/session.txt", "w") as f:
    f.write("started\n")
print("log written to:", vfs.provider("logs/session.txt"))
print("base folder untouched:", sorted(os.listdir(base)))
for path, layers in vfs.conflicts().items():
    print(f"{path}: {' -> '.join(layers)}")
try:
    normalize("../../Windows/system.ini")
except ValueError as e:
    print("refused:", e)
```

```
Output
HD grass <- from hd_textures
<menu style='compact'/> <- from better_ui
ui/ contains: ['menu.xml']
log written to: overwrite
base folder untouched: ['Textures', 'ui']
textures/grass.png: base -> hd_textures
textures/rock.png: base -> hd_textures
ui/intro_video.txt: base -> better_ui (deleted)
ui/menu.xml: base -> better_ui
refused: path escapes the game folder: '../../Windows/system.ini'
```

The game asked for `textures\GRASS.png` with Windows separators and the wrong case and still got the HD mod’s `grass.PNG`. The UI mod deleted the intro video without touching the base folder, so disabling the mod brings it back. The log went to the overwrite layer. The conflict report is exactly what a mod manager shows in its “conflicts” tab.

### 4.5 Directories, archives and speed

A real VFS needs three more features, each a natural extension of the table.

- **Opaque directories.** Sometimes a mod wants to replace a whole folder, not overlay it, for example a total conversion’s `maps/`. Overlayfs marks such a directory opaque with an extended attribute. A mod platform can use a marker file such as `maps/.opaque`, and `rebuild` then drops every lower entry under that prefix.
- **Archive layers.** Most mods arrive as zip files. Mounting the zip directly, with a layer whose `scan` lists the archive’s entries and whose `open` reads from it, saves disk space and installation time. The second book’s TPAK reader (Chapter 2) is exactly such a layer.
- **Indexing cost.** Walking fifty mod folders with tens of thousands of files takes noticeable time. Cache each layer’s scan with the folder’s modification times, or with the archive’s hash, and rescan only layers that changed.

### 4.6 What a VFS cannot fix

A VFS resolves *file* conflicts. It cannot merge two mods that each changed half of the same file: one wins and the other’s changes vanish. That is the case for game data such as item tables, which Chapter 5 handles by patching structured data instead of replacing files. A good platform uses both: the VFS for assets that cannot be merged, like textures and sounds, and patches for data that can.

### Exercises

1. Implement opaque directories: a marker file `.opaque` in a directory hides every file below that directory in lower layers. Test it with a mod that replaces a whole `maps/` folder.
2. Write a `ZipLayer` class with the same `scan` interface that reads a zip archive with Python’s `zipfile` module, and make `VFS.open` read from it for that layer.
3. Write `explain(vfs, path)` that prints, for one path, every layer that provides it, which one wins, and whether any layer deletes it, in a form a player can paste into a support request.

## Chapter 5: Structured Patching of Game Data

When two mods each replace `items.json`, a VFS can only pick a winner, and the loser’s changes vanish. When two mods each *patch* `items.json`, describing only the values they change, both sets of changes can apply. The first book (Chapter 6) showed patch systems like RimWorld’s XML patch operations and Stardew Valley’s Content Patcher. This chapter builds the machinery underneath such systems from published standards, then adds what mod platforms need beyond them: keyed list merges, conflict detection between mods, and three-way merges for mod updates.

### 5.1 Three patch formats

Three formats cover almost every need, and two of them are IETF standards you can use instead of inventing your own.

- **JSON Pointer (RFC 6901)** names a location in a JSON document: `/items/bow/damage`. Inside a reference token, `~` is written `~0` and `/` is written `~1`. When decoding, `~1` must be turned into `/` first and `~0` into `~` second, so that `~01` becomes `~1` rather than `/`.
- **JSON Patch (RFC 6902)** is a list of operations, each with an `op` and a `path`: `add`, `remove`, `replace`, `move`, `copy` and `test`. An `add` at an array index inserts and shifts later elements; the index `-` appends. `move` may not move a value into its own child. If any operation fails, including a `test` whose value does not match, the whole patch is not applied.
- **JSON Merge Patch (RFC 7396)** is a partial document. Its members replace the target’s members, recursing into objects, and a `null` member deletes. Arrays are replaced whole, which is its main limit.

Merge Patch is easy for people to write by hand; JSON Patch is precise and can append to lists and guard its changes with `test`. A platform should accept both.

### 5.2 What mod platforms need beyond the standards

Game data has a shape the standards do not cover well: **lists of records with ids**, such as recipes, loot entries and quests. Neither standard handles them nicely. Merge Patch replaces the whole list, and JSON Patch addresses records by position, which breaks as soon as another mod inserts a record earlier in the list. Tinkerton 3 adds a third mode, the keyed list merge: records are matched by an id field, a record with `"$remove": true` deletes the record with that id, and any other record is merge-patched into the matching record or appended.

Platforms also need to know when two mods disagree. If two mods write the same path, the later one silently wins. A patch system that can list the paths each patch writes can report those clashes before the player ever sees a wrong value.

Finally, mods have settings files that players edit. When the mod updates and its default settings change, the player’s edits should survive and the new defaults should arrive. That is a three-way merge: compare the old defaults, the player’s version and the new defaults.

### 5.3 The patch engine

Here is `tinkerton3/patch.py`. It is the longest module in the book, because it implements two standards and three extensions, but each function is short.

```python
"""Structured patches for game data: JSON Pointer (RFC 6901), JSON Patch
(RFC 6902), JSON Merge Patch (RFC 7396), keyed list merges, conflict
detection between mods, and a three-way merge for mod updates."""
import copy


class PatchError(Exception):
    pass


# --- JSON Pointer -----------------------------------------------------------
def parse_pointer(ptr):
    if ptr == "":
        return []
    if not ptr.startswith("/"):
        raise PatchError(f"pointer must start with '/': {ptr!r}")
    # Decode ~1 first, then ~0, so '~01' becomes '~1' and not '/'.
    return [t.replace("~1", "/").replace("~0", "~") for t in ptr[1:].split("/")]


def escape_token(token):
    return token.replace("~", "~0").replace("/", "~1")


def _index(container, token, allow_end=False):
    if token == "-" and allow_end:
        return len(container)
    if not token.isdigit() or (token != "0" and token.startswith("0")):
        raise PatchError(f"bad array index {token!r}")
    i = int(token)
    limit = len(container) if allow_end else len(container) - 1
    if i > limit:
        raise PatchError(f"array index {i} out of range")
    return i


def resolve(doc, ptr):
    node = doc
    for tok in parse_pointer(ptr):
        if isinstance(node, list):
            node = node[_index(node, tok)]
        elif isinstance(node, dict):
            if tok not in node:
                raise PatchError(f"{ptr} does not exist")
            node = node[tok]
        else:
            raise PatchError(f"{ptr} goes through a scalar")
    return node


def _parent(doc, ptr):
    tokens = parse_pointer(ptr)
    if not tokens:
        raise PatchError("operation needs a parent")
    parent_ptr = "".join("/" + escape_token(t) for t in tokens[:-1])
    return resolve(doc, parent_ptr), tokens[-1]


# --- JSON Patch -------------------------------------------------------------
def _equal(a, b):
    # JSON equality: 1 and 1.0 are equal, but True and 1 are not.
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def _add(doc, path, value):
    if path == "":
        return value
    parent, tok = _parent(doc, path)
    if isinstance(parent, list):
        parent.insert(_index(parent, tok, allow_end=True), value)
    elif isinstance(parent, dict):
        parent[tok] = value
    else:
        raise PatchError(f"cannot add inside a scalar at {path}")
    return doc


def _remove(doc, path):
    parent, tok = _parent(doc, path)
    if isinstance(parent, list):
        return parent.pop(_index(parent, tok))
    if isinstance(parent, dict) and tok in parent:
        return parent.pop(tok)
    raise PatchError(f"{path} does not exist")


def apply_patch(doc, ops):
    """Apply every operation or none: work on a copy, return it."""
    doc = copy.deepcopy(doc)
    for n, op in enumerate(ops):
        kind, path = op.get("op"), op.get("path")
        if path is None:
            raise PatchError(f"operation {n} has no path")
        try:
            if kind == "add":
                doc = _add(doc, path, copy.deepcopy(op["value"]))
            elif kind == "remove":
                _remove(doc, path)
            elif kind == "replace":
                resolve(doc, path)
                if path == "":
                    doc = copy.deepcopy(op["value"])
                else:
                    _remove(doc, path)
                    doc = _add(doc, path, copy.deepcopy(op["value"]))
            elif kind in ("move", "copy"):
                src = op["from"]
                if kind == "move" and path.startswith(src + "/"):
                    raise PatchError("cannot move a value into its own child")
                value = copy.deepcopy(resolve(doc, src))
                if kind == "move":
                    _remove(doc, src)
                doc = _add(doc, path, value)
            elif kind == "test":
                if not _equal(resolve(doc, path), op["value"]):
                    raise PatchError(f"test failed at {path}")
            else:
                raise PatchError(f"unknown op {kind!r}")
        except KeyError as e:
            raise PatchError(f"operation {n} ({kind}) lacks member {e}") from None
    return doc


# --- JSON Merge Patch ---------------------------------------------------------
def merge_patch(target, patch):
    if not isinstance(patch, dict):
        return copy.deepcopy(patch)
    result = copy.deepcopy(target) if isinstance(target, dict) else {}
    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        else:
            result[key] = merge_patch(result.get(key), value)
    return result


# --- Keyed lists -------------------------------------------------------------
def merge_keyed(base, patch, key="id"):
    """Lists of records merged by a key field. A record {"id": x, "$remove":
    true} deletes x; any other record is merge-patched into the base record
    with the same id, or appended if new."""
    out = [copy.deepcopy(r) for r in base]
    where = {r[key]: i for i, r in enumerate(out)}
    for rec in patch:
        k = rec[key]
        if rec.get("$remove"):
            if k in where:
                out[where[k]] = None
            continue
        if k in where and out[where[k]] is not None:
            out[where[k]] = merge_patch(out[where[k]], rec)
        else:
            where[k] = len(out)
            out.append(copy.deepcopy(rec))
    return [r for r in out if r is not None]


# --- Conflicts between mods ------------------------------------------------------
def touched_paths(ops):
    """Paths a JSON Patch writes (tests and copy sources only read)."""
    out = set()
    for op in ops:
        if op["op"] in ("add", "remove", "replace", "copy"):
            out.add(op["path"])
        if op["op"] == "move":
            out |= {op["path"], op["from"]}
    return out


def _overlap(a, b):
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def find_conflicts(mod_patches):
    """[(mod_a, mod_b, path_a, path_b)] for every pair of mods that write the
    same place or a place inside the other's."""
    mods = list(mod_patches.items())
    found = []
    for i, (ma, pa) in enumerate(mods):
        for mb, pb in mods[i + 1:]:
            for x in sorted(touched_paths(pa)):
                for y in sorted(touched_paths(pb)):
                    if _overlap(x, y):
                        found.append((ma, mb, x, y))
    return found


# --- Three-way merge ------------------------------------------------------------
MISSING = object()


def three_way(base, ours, theirs, path=""):
    """Merge two edits of `base`. Returns (merged, conflicts). Where both sides
    changed the same scalar differently, ours wins and the path is reported."""
    if _same(ours, theirs):
        return ours, []
    if _same(base, ours):
        return theirs, []
    if _same(base, theirs):
        return ours, []
    if all(isinstance(x, dict) for x in (ours, theirs)) and isinstance(base, (dict, type(MISSING))):
        b = base if isinstance(base, dict) else {}
        merged, conflicts = {}, []
        for k in sorted(set(b) | set(ours) | set(theirs)):
            m, c = three_way(b.get(k, MISSING), ours.get(k, MISSING),
                             theirs.get(k, MISSING), f"{path}/{escape_token(k)}")
            conflicts += c
            if m is not MISSING:
                merged[k] = m
        return merged, conflicts
    return ours, [path or "/"]


def _same(a, b):
    if a is MISSING or b is MISSING:
        return a is b
    return _equal(a, b)
```

A few details carry the standards’ fine print.

- `apply_patch` deep-copies the document first and returns the copy, so a failure part-way through leaves the original untouched. That is RFC 6902’s all-or-nothing rule, and it matters for mods: a half-applied patch is worse than none.
- `_equal` implements JSON equality for `test`: the number 10 equals 10.0 but not the string “10”, and `true` is not 1, which Python’s `==` would say it is.
- `_index` rejects leading zeros such as `/items/01`, which RFC 6901 does not allow in array indexes.
- `three_way` uses a private `MISSING` marker rather than `None`, because `null` is a legitimate JSON value and “the key does not exist” is a different fact.

### 5.4 Checking against the standards

A patch engine that disagrees with the standards will disagree with every other tool your modders use. The test file `ch05/test_rfc.py` checks three things: every pointer in RFC 6901’s section 5 example, copied exactly from the RFC; sixteen JSON Patch cases built from the examples in RFC 6902’s Appendix A, twelve that must succeed and four that must fail (a failed `test`, an `add` under a missing parent, a `test` comparing the number 10 with the string “10”, and a `move` into a value’s own child); and the RFC 7396 section 3 example plus ten more merge cases of the kinds its Appendix A covers. Here is an excerpt and the result.

```python
ok = [
    ({"foo": ["all", "grass", "cows", "eat"]}, [{"op": "move", "from": "/foo/1", "path": "/foo/3"}],
     {"foo": ["all", "cows", "eat", "grass"]}),
    ({"/": 9, "~1": 10}, [{"op": "test", "path": "/~01", "value": 10}], {"/": 9, "~1": 10}),
    ({"foo": ["bar"]}, [{"op": "add", "path": "/foo/-", "value": ["abc", "def"]}], {"foo": ["bar", ["abc", "def"]]}),
    # ... nine more
]
for d, p, want in ok:
    assert apply_patch(d, p) == want, p
```

```
Output
RFC 6901: 12 pointers resolve correctly
JSON Patch: 12 succeed and 4 fail as expected
{'title': 'Hello!', 'author': {'givenName': 'John'}, 'tags': ['example'], 'content': 'This will be unchanged', 'phoneNumber': '+01-123-456-7890'}
Merge Patch: 10 more cases agree
```

The `move` case is worth studying. Moving element 1 of a four-element list to index 3 does not swap two elements. The move removes `grass` first, leaving three elements, then inserts it at index 3, the end. The pointer `/~01` names the key `~1`, not the key `/`, because of the decoding order.

### 5.5 Patching game data

Now three mods change the same item table in three styles, and the platform reports where they collide.

```python
import sys, json; sys.path.insert(0, "..")
from tinkerton3.patch import (apply_patch, merge_patch, merge_keyed,
                              find_conflicts, three_way, PatchError)

base = {"items": {"iron_sword": {"damage": 7, "price": 40, "tags": ["melee"]},
                  "bow": {"damage": 5, "price": 35, "tags": ["ranged"]}},
        "recipes": [{"id": "iron_sword", "inputs": {"iron": 3}},
                    {"id": "bow", "inputs": {"wood": 3, "string": 1}}]}

# Mod "balance": a merge patch, easy to write by hand.
balance = {"items": {"bow": {"damage": 6}, "iron_sword": {"price": 50}}}
# Mod "archery": JSON Patch, because it appends to a list and guards with test.
archery = [{"op": "test", "path": "/items/bow/tags/0", "value": "ranged"},
           {"op": "add", "path": "/items/bow/tags/-", "value": "archery"},
           {"op": "replace", "path": "/items/bow/damage", "value": 8}]
# Mod "cheap_recipes": records keyed by id.
recipes_patch = [{"id": "bow", "inputs": {"string": None, "fiber": 2}},
                 {"id": "arrow", "inputs": {"wood": 1, "flint": 1}},
                 {"id": "iron_sword", "$remove": True}]

data = merge_patch(base, balance)
data = apply_patch(data, archery)
data["recipes"] = merge_keyed(data["recipes"], recipes_patch)
for name, item in data["items"].items():
    print(name, item)
for r in data["recipes"]:
    print("recipe", r)

# Which mods fight over the same data? Express each as paths it writes.
as_ops = {"balance": [{"op": "replace", "path": "/items/bow/damage"},
                      {"op": "replace", "path": "/items/iron_sword/price"}],
          "archery": archery}
for a, b, x, y in find_conflicts(as_ops):
    print(f"conflict: {a} writes {x}, {b} writes {y}")

# A failed test leaves the data untouched.
try:
    apply_patch(base, [{"op": "test", "path": "/items/bow/damage", "value": 99},
                       {"op": "remove", "path": "/items/bow"}])
except PatchError as e:
    print("refused:", e, "| bow still there:", "bow" in base["items"])

# A player edited the mod's config; the mod's new version changed its defaults.
old_default = {"spawn_rate": 1.0, "difficulty": "normal", "ui": {"scale": 1.0}}
player      = {"spawn_rate": 0.5, "difficulty": "normal", "ui": {"scale": 1.25}}
new_default = {"spawn_rate": 1.0, "difficulty": "normal", "ui": {"scale": 1.1, "theme": "dark"},
               "night_spawns": True}
merged, conflicts = three_way(old_default, player, new_default)
print("upgraded config:", merged)
print("both changed:", conflicts)
```

```
Output
iron_sword {'damage': 7, 'price': 50, 'tags': ['melee']}
bow {'price': 35, 'tags': ['ranged', 'archery'], 'damage': 8}
recipe {'id': 'bow', 'inputs': {'wood': 3, 'fiber': 2}}
recipe {'id': 'arrow', 'inputs': {'wood': 1, 'flint': 1}}
conflict: balance writes /items/bow/damage, archery writes /items/bow/damage
refused: test failed at /items/bow/damage | bow still there: True
upgraded config: {'difficulty': 'normal', 'night_spawns': True, 'spawn_rate': 0.5, 'ui': {'scale': 1.25, 'theme': 'dark'}}
both changed: ['/ui/scale']
```

The bow’s damage shows the problem the conflict report exists for. Balance set it to 6, archery replaced it with 8, and without the report nobody would know that balance’s change had been overwritten. Note also that `replace` moved `damage` to the end of the bow’s object: RFC 6902 defines `replace` as a remove followed by an add, and JSON object order carries no meaning.

The recipe merge kept `wood`, deleted `string` with a `null`, added `fiber`, added a new arrow recipe, and removed the sword recipe, all by id. Had another mod inserted a recipe at the start of the list, none of these would have hit the wrong record, which is the point of keying by id.

The config upgrade kept the player’s spawn rate and UI scale, gained the new `theme` and `night_spawns` defaults, and reported `/ui/scale` because both sides changed it. Keeping the player’s value and telling them is almost always right for settings.

### 5.6 Rules for patch-based platforms

- **Prefer patches to files for data.** Ship a whole replacement file only for data that truly cannot be merged.
- **Guard assumptions with `test`.** A patch that assumes the bow is ranged should say so. When the game or another mod changes that, the patch fails loudly instead of corrupting data.
- **Apply in load order, and report every overlap.** The later mod wins, but the player and both authors should be able to see that it did.
- **Address records by id, never by index.** Positions shift; ids do not.
- **Keep patches declarative.** A patch that is data can be checked, diffed and ported (Chapter 11). A patch that is code can only be run.

### Exercises

1. Extend `find_conflicts` to accept merge patches as well as JSON Patches, by converting a merge patch into the list of leaf paths it writes. (Chapter 15’s platform needs this.)
2. RFC 6902 allows `test` on whole objects. Write a patch for the base data above that replaces the bow only if its entire record is exactly `{"damage": 5, "price": 35, "tags": ["ranged"]}`, and show it failing after the balance mod has run.
3. Write `diff_to_patch(old, new)` that produces a JSON Patch turning `old` into `new` for nested objects, using `add`, `remove` and `replace` only. Check that `apply_patch(old, diff_to_patch(old, new)) == new` for several pairs.

## Chapter 6: Hot Reload and Live Mod Development

A mod author’s working day is a loop: change code, restart the game, load a save, walk to the place where the code runs, look. On a large game the restart alone can take minutes. **Hot reload** replaces new code in a running game, keeping its state, and it can turn a two-minute loop into a two-second one. It is also one of the easiest features to build badly. This chapter builds a host that reloads script mods safely and explains the three rules that make it safe.

### 6.1 Why naive reloading breaks

The obvious approach in Python is `importlib.reload(module)`, and most languages have something like it. It re-runs the module’s code in the same module object. The trouble is everything else that still refers to the old code.

- **Old references survive.** Anything that saved a function, class or object from the old module, such as an event handler registered with the game, keeps pointing at the old version.
- **State is wiped or duplicated.** Re-running module code resets module-level variables, so a mod’s counters return to zero; or, if the code guards against that, old and new state live side by side.
- **A broken file breaks the game.** If the new code has a syntax error, the module may be left half-initialised.

Engines that support hot reload well, for example in their scripting layers, deal with all three explicitly. So does Tinkerton 3.

### 6.2 Three rules

1. **Reload only at a safe point.** Never swap code while it is running. In a game, the safe point is between ticks: no mod code is on the call stack, and the world is consistent.
2. **Load the new code beside the old.** Build a fresh module under a new name. The old one keeps running until the new one has loaded and accepted the state. If anything fails, discard the new one and carry on.
3. **Hand state over explicitly.** The old code exports its state as plain data; the new code imports it and says which version of the state layout it is reading. This is the save migration idea from the second book (Chapter 11) applied to a reload, and for the same reason: the shape of the data may have changed.

### 6.3 A reloading host

```python
"""Hot reload for script mods, with state handed from the old code to the new.

A mod module may define:
  STATE_VERSION = 2
  def export_state() -> dict
  def import_state(state: dict, from_version: int) -> None
The host only reloads between ticks (a safe point), and if the new code fails
to load or to import state, it keeps running the old code.
"""
import hashlib
import importlib.util
import sys


def _digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class ModHost:
    def __init__(self):
        self.mods = {}      # name -> {"path", "module", "digest", "generation"}
        self.log = []

    def _load_module(self, name, path, generation):
        # A fresh module name each time: the old module object stays intact
        # until the new one has proven it works.
        modname = f"mod_{name}_g{generation}"
        spec = importlib.util.spec_from_file_location(modname, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def load(self, name, path):
        module = self._load_module(name, path, 1)
        self.mods[name] = {"path": path, "module": module,
                           "digest": _digest(path), "generation": 1}
        self.log.append(f"loaded {name}")

    def call(self, name, fn, *args):
        return getattr(self.mods[name]["module"], fn)(*args)

    def poll(self):
        """Call between ticks. Reloads any mod whose file changed."""
        for name, m in self.mods.items():
            digest = _digest(m["path"])
            if digest == m["digest"]:
                continue
            m["digest"] = digest       # do not retry a broken file every tick
            old = m["module"]
            gen = m["generation"] + 1
            try:
                new = self._load_module(name, m["path"], gen)
                state = old.export_state() if hasattr(old, "export_state") else None
                if state is not None:
                    if not hasattr(new, "import_state"):
                        raise RuntimeError("new code cannot accept the old state")
                    new.import_state(state, getattr(old, "STATE_VERSION", 1))
            except Exception as e:
                self.log.append(f"reload of {name} failed, kept generation "
                                f"{m['generation']}: {type(e).__name__}: {e}")
                continue
            m["module"], m["generation"] = new, gen
            self.log.append(f"reloaded {name} as generation {gen}")
```

The host detects changes by content hash rather than modification time, because editors and version control tools often touch files without changing them, and some file systems record times coarsely. Calls go through `host.call(name, fn)`, which looks up the current module each time. That is the trick that defeats stale references: the game never holds a mod’s function directly, only its name.

### 6.4 A reload session

The mod below counts kills. Mid-session its author changes the state layout to add a running total, then saves a file with a typo.

```python
import sys, os, tempfile, textwrap; sys.path.insert(0, "..")
from tinkerton3.reload import ModHost

path = os.path.join(tempfile.mkdtemp(), "counter.py")
def write(src):
    with open(path, "w") as f:
        f.write(textwrap.dedent(src))

write("""
    STATE_VERSION = 1
    kills = {}
    def on_kill(monster):
        kills[monster] = kills.get(monster, 0) + 1
    def report():
        return dict(kills)
    def export_state():
        return {"kills": kills}
    def import_state(state, from_version):
        kills.update(state["kills"])
""")
host = ModHost()
host.load("counter", path)
for m in ["slime", "slime", "bat"]:
    host.call("counter", "on_kill", m)
print("gen 1:", host.call("counter", "report"))

# The author changes the state layout: version 2 also counts total kills.
write("""
    STATE_VERSION = 2
    kills, total = {}, 0
    def on_kill(monster):
        global total
        kills[monster] = kills.get(monster, 0) + 1
        total += 1
    def report():
        return {"by_monster": dict(kills), "total": total}
    def export_state():
        return {"kills": kills, "total": total}
    def import_state(state, from_version):
        global total
        kills.update(state["kills"])
        # Migrate: version 1 had no total, so rebuild it.
        total = state["total"] if from_version >= 2 else sum(kills.values())
""")
host.poll()
host.call("counter", "on_kill", "bat")
print("gen 2:", host.call("counter", "report"))

# A typo: the new code does not even compile. The old code keeps running.
write("def on_kill(monster)\n    pass\n")
host.poll()
host.call("counter", "on_kill", "slime")
print("still gen 2:", host.call("counter", "report"))
print(*host.log, sep="\n")
```

```
Output
gen 1: {'slime': 2, 'bat': 1}
gen 2: {'by_monster': {'slime': 2, 'bat': 2}, 'total': 4}
still gen 2: {'by_monster': {'slime': 3, 'bat': 2}, 'total': 5}
loaded counter
reloaded counter as generation 2
reload of counter failed, kept generation 2: SyntaxError: expected ':' (counter.py, line 1)
```

The counts survived a change of state layout, and the total was rebuilt from version 1’s data by the migration in `import_state`. The typo cost nothing: the log records it and generation 2 keeps running. The host also stored the broken file’s hash, so it does not retry the same broken file every tick, and it will reload as soon as the author saves a fixed version.

### 6.5 What hot reload cannot do

- **Undo side effects.** If generation 1 spawned a hundred monsters, generation 2 inherits them. Reload is for code, not for world state; offer a separate “reset” command for the latter.
- **Reload what the engine compiled.** Native code, shaders compiled at load, and data already turned into engine structures need their own reload paths. Data reload is often easier than code reload: re-read the files through the VFS and re-apply the patches of Chapter 5.
- **Protect state from the new code.** In this host, `export_state` returns the live dictionary, so a new `import_state` that changes it and then fails would leave the old generation’s state changed too. Exercise 6.1 fixes that.

### 6.6 Hot reload in a team

A reload host is a development tool. Turn it off in release builds, or at least behind a developer setting: players do not need it, and watching files costs time. For a team, combine it with the VFS so that each developer’s working copy is a mod layer above the release build, and a reload picks up their files without touching anyone else’s.

### Exercises

1. Make state handover safe: deep-copy the exported state before giving it to `import_state`, so a failed import cannot damage the old generation’s state. Write a test in which `import_state` changes the state and then raises an exception.
2. Add a `reload_requested` flag and a `poll_every(n)` option so that the host checks files only every n ticks, and measure how much time `poll` takes with 200 mod files.
3. Extend the host so that a mod may define `on_unload()` on the old generation, called after the new generation has accepted the state, to unregister event handlers it registered directly with the game.

## Chapter 7: Resource Budgets and Isolation for Script Mods

One badly written script mod can ruin a game for everyone who installs it: an endless loop freezes the game, a slow function drops the frame rate, a leak eats memory until the game crashes. The player rarely knows which mod did it. A platform that runs script mods should therefore treat each one as untrusted with respect to resources, even when its author is entirely honest. The second book (14.3) audited a Lua sandbox for *security*. This chapter is about *resources*: giving each mod a budget of instructions and memory, enforcing it, attributing costs, and disabling mods that keep breaking their budget while the game carries on.

### 7.1 Three resources and three tools

| Resource | Failure it causes | Tool to enforce a budget |
| --- | --- | --- |
| CPU per tick | Freezes and stutter | An instruction-count hook that interrupts a script |
| Memory | Crashes after long sessions | A per-state allocator with a cap |
| Long work | Spikes when a big job runs at once | Coroutines that spread the job over ticks |

Lua is a good host for all three, which is one reason so many games embed it. Its debug library can call a hook function every N virtual machine instructions; an embedding program can give each Lua state its own memory allocator; and coroutines let a script pause in the middle of a loop and resume next tick.

### 7.2 Counting instructions

In Lua 5.4, `debug.sethook([thread,] hook, mask [, count])` installs a hook. When `count` is positive, the hook is called every `count` instructions. The optional first argument picks the coroutine the hook applies to, because hooks belong to a thread, not to the whole state. Tinkerton 3 runs each mod’s tick in its own coroutine and installs a hook on it that subtracts from a budget and raises an error when the budget runs out.

One detail of the implementation matters. The hook function that `debug.sethook` installs is called from C with a plain `lua_call`, as Lua 5.4’s `ldblib.c` shows. A Lua hook therefore cannot yield, so it cannot pause a script politely; it can only raise an error, which ends that tick’s coroutine. Pausing must be cooperative: the mod calls `yield()` itself.

The hook fires every `STEP` instructions, so costs are measured in units of `STEP`. A mod that runs fewer than `STEP` instructions in a tick shows zero. That is fine for budgets, which care about mods that run millions of instructions, and you can lower `STEP` when profiling at the price of more hook calls.

### 7.3 Capping memory

The C API lets an embedder give each Lua state its own allocation function, and an allocator that refuses requests beyond a limit makes Lua raise a memory error inside the script instead of exhausting the computer. The lupa library exposes this as `LuaRuntime(max_memory=...)`. Giving each mod its own Lua state costs some memory, a few hundred kilobytes each, but it makes memory attribution exact: every byte in a state belongs to that mod.

### 7.4 The scheduler

```python
"""Per-mod resource budgets for Lua script mods (Lua 5.4 through lupa).

Each mod gets its own Lua state with a memory cap, and every tick its code
runs inside a coroutine with an instruction budget enforced by a count hook.
A mod may yield to continue next tick. Mods that keep breaking their budget
are disabled, and the game goes on.
"""
import time
from lupa import lua54

STEP = 1000           # the hook fires every STEP VM instructions

RUNNER = """
local STEP = ...
local left
local function hook()
  left = left - STEP
  if left <= 0 then error("instruction budget exceeded", 0) end
end
-- Resume (or start) a mod's tick coroutine with a fresh budget.
return function(co, fn, budget)
  if co == nil then co = coroutine.create(fn) end
  left = budget
  debug.sethook(co, hook, "", STEP)
  local ok, err = coroutine.resume(co)
  debug.sethook(co)
  local used = budget - left
  if not ok then return nil, tostring(err), used end
  if coroutine.status(co) == "suspended" then return co, "yielded", used end
  return nil, "done", used
end
"""

SAFE_GLOBALS = ["assert", "error", "ipairs", "next", "pairs", "pcall", "select",
                "tonumber", "tostring", "type", "math", "string", "table"]


class ScriptMod:
    def __init__(self, name, source, api, memory_limit=4_000_000):
        self.name = name
        self.lua = lua54.LuaRuntime(max_memory=memory_limit, register_eval=False,
                                    unpack_returned_tuples=True)
        g = self.lua.globals()
        self.run = self.lua.execute(RUNNER, STEP)
        # The mod's own environment: no io, os, load, debug or require.
        env = self.lua.table()
        for k in SAFE_GLOBALS:
            env[k] = g[k]
        env["yield"] = g.coroutine["yield"]
        env["api"] = self.lua.table_from(api)
        chunk = self.lua.eval("function(src, env) return load(src, '=mod', 't', env) end")
        result = chunk(source, env)
        if isinstance(result, tuple):          # load returned nil, message
            raise SyntaxError(f"{name}: {result[1]}")
        fn = result
        fn()
        self.env = env
        self.on_tick = env["on_tick"]
        self.pending = None           # a suspended coroutine from last tick
        self.strikes, self.disabled = 0, False
        self.used, self.ms = 0, 0.0


class Scheduler:
    def __init__(self, budget=50_000, max_strikes=3):
        self.budget, self.max_strikes = budget, max_strikes
        self.mods, self.events = [], []

    def add(self, mod):
        self.mods.append(mod)

    def tick(self, n):
        for m in self.mods:
            if m.disabled:
                continue
            t0 = time.perf_counter()
            try:
                co, status, used = m.run(m.pending, m.on_tick, self.budget)
            except lua54.LuaMemoryError:
                co, status, used = None, "not enough memory", self.budget
            m.ms += (time.perf_counter() - t0) * 1000
            m.used += used
            m.pending = co
            if status in ("done", "yielded"):
                continue
            m.strikes += 1
            self.events.append(f"tick {n}: {m.name}: {status} (strike {m.strikes})")
            if m.strikes >= self.max_strikes or "memory" in status:
                m.disabled = True
                self.events.append(f"tick {n}: {m.name} disabled")
```

Three design choices deserve a note.

- **The environment is built, not stripped.** The mod’s code runs with `load(src, name, "t", env)`, where `env` contains only the listed safe functions. Nothing that is not listed exists for the mod: no `io`, `os`, `load`, `require` or `debug`. The `"t"` mode refuses precompiled bytecode, for the reasons the second book gave (14.4).
- **Strikes, not instant death, for CPU.** A mod that exceeds its budget once may have hit a rare expensive case. Three strikes disables it. Memory is different: a state that ran out of memory may be left inconsistent, so one strike is enough.
- **The continuation is kept.** If a mod yields, the scheduler keeps its suspended coroutine and resumes it next tick with a fresh budget, so the mod’s loop carries on where it stopped.

### 7.5 Four mods under budget

```python
import sys; sys.path.insert(0, "..")
from tinkerton3.budget import ScriptMod, Scheduler

entities = list(range(20_000))
api = {"entity_count": len(entities)}

MODS = {
 "tidy": """
    local ticks = 0
    function on_tick() ticks = ticks + 1 end
 """,
 "spinner": """   -- a bug: an endless loop
    function on_tick() local i = 0 while true do i = i + 1 end end
 """,
 "hoarder": """  -- a leak: keeps every string it ever makes
    local keep = {}
    function on_tick()
      for i = 1, 5 do keep[#keep + 1] = string.rep("x", 100000 + #keep) end
    end
 """,
 "census": """   -- long work, split by yielding
    passes, sum = 0, 0
    function on_tick()
      sum = 0
      for i = 1, api.entity_count do
        sum = sum + i
        if i % 4000 == 0 then yield() end
      end
      passes = passes + 1
    end
 """,
}
sched = Scheduler(budget=50_000)
for name, src in MODS.items():
    sched.add(ScriptMod(name, src, api, memory_limit=2_000_000))
for n in range(1, 7):
    sched.tick(n)
print(*sched.events, sep="\n")
for m in sched.mods:
    state = "disabled" if m.disabled else "running"
    print(f"{m.name:8} {state:8} instructions={m.used:>7} strikes={m.strikes}")
census = sched.mods[3]
print("census passes finished:", census.env["passes"], "last sum:", census.env["sum"])
```

```
Output
tick 1: spinner: instruction budget exceeded (strike 1)
tick 2: spinner: instruction budget exceeded (strike 2)
tick 3: spinner: instruction budget exceeded (strike 3)
tick 3: spinner disabled
tick 4: hoarder: not enough memory (strike 1)
tick 4: hoarder disabled
tidy     running  instructions=      0 strikes=0
spinner  disabled instructions= 150000 strikes=3
hoarder  disabled instructions=      0 strikes=1
census   running  instructions= 120000 strikes=0
census passes finished: 1 last sum: 200010000
```

Without budgets, the spinner would have frozen the game on the first tick, and nothing else in this listing would ever have run. With them, it costs three ticks of 50,000 instructions each and is switched off. The hoarder keeps about half a megabyte more each tick and hits its 2 MB cap on the fourth. The census needs about 100,000 instructions for a full pass, more than one tick’s budget, so it yields every 4,000 entities and finishes its pass across six ticks with the correct sum, 20,000 times 20,001 divided by 2. Tidy’s cost shows as zero because it never reaches one hook interval of 1,000 instructions.

### 7.6 Attribution and reporting

Budgets are only half the value; the other half is telling players and authors what happened. A platform should show, per mod:

- instructions and wall-clock time per tick, averaged and at the worst tick;
- memory in use and at its peak;
- strikes, with the error and the tick they happened on;
- whether the mod is disabled, and a button to re-enable it.

The scheduler already collects `used`, `ms` and `strikes`, and Exercise 7.2 turns them into such a report. Authors who see their mod at the top of a cost table fix it; authors who receive vague “your mod lags” complaints usually cannot.

### 7.7 Choosing budgets

A budget should leave the game its frame time. If a tick has 16 milliseconds and the base game needs 10, all mods together get perhaps 4. Divide that among mods, not equally but with a floor for each and a shared pool, and measure what an instruction costs on a low-end machine to convert time into instructions. Let players raise limits for mods they trust, and never let a budget setting disable error isolation, which protects them even when budgets are generous.

### 7.8 Isolation in other runtimes

The same three tools exist outside Lua, and you should look for them in any runtime you embed. WebAssembly is a strong example for new platforms. In Wasmtime, enabling fuel with `Config::consume_fuel(true)` and giving a store a budget with `set_fuel` makes execution trap with an out-of-fuel error when the budget runs out, and a `StoreLimits` resource limiter caps how far each linear memory may grow. Because many languages compile to WebAssembly, a platform built this way can accept mods written in several languages with the same budgets. Whatever the runtime, if it cannot interrupt a script safely, fall back on error isolation and per-mod profiling, and say plainly that a runaway mod can still freeze the game.

### Exercises

1. The top-level code of a mod (`fn()` in `ScriptMod.__init__`) runs without a budget, so a mod could loop forever while loading. Run it through `self.run` with a load budget, and disable a mod that fails to load in budget.
2. Write `Scheduler.report()` that returns one line per mod with average instructions per tick, total milliseconds, strikes and state, sorted by cost.
3. Give the scheduler a shared pool: each mod gets a guaranteed 10,000 instructions per tick, and up to 200,000 more are shared first come, first served. Show that a busy mod can use the pool when others are idle, but not starve a quiet mod of its guaranteed share.

# Part III: Ecosystem Infrastructure

## Chapter 8: Content-Addressed Distribution and Delta Updates

A popular large mod is downloaded far more often than it is changed. A 2 GB overhaul that fixes one script and one texture should not make a million players download 2 GB again. Mod repositories and launchers that handle large mods well use three ideas together: **content addressing**, where every piece of data is named by its hash; **chunking**, where files are split so unchanged parts can be reused; and **signed manifests**, so a launcher can trust a list of hashes that came from a mirror it does not trust. This chapter builds all three and measures the difference.

### 8.1 Naming data by its hash

In a content-addressed store, a chunk of bytes is stored and fetched under its SHA-256 hash. Three useful properties follow at once.

- **Deduplication is automatic.** Two mods, or two versions of one mod, that contain the same chunk store it once.
- **Integrity is built in.** A launcher that receives a chunk recomputes its hash. If it does not match the name it asked for, the chunk is corrupt or tampered with, whichever mirror sent it.
- **Caching is safe forever.** A chunk's name can never refer to different bytes, so caches and mirrors never need to be invalidated.

A mod version is then described by a **manifest**: a list of the hashes of its chunks, in order. Updating means fetching the new manifest and downloading only the chunks you do not already have.

### 8.2 Why fixed-size chunks fail

The obvious way to chunk a file is every 4 KB. That works until someone inserts bytes. Insert 300 bytes near the start of an archive and every 4 KB boundary after the insertion shifts by 300 bytes, so every chunk after it has new contents and a new hash. Almost the whole file must be downloaded again.

The rsync algorithm, described by Andrew Tridgell and Paul Mackerras of the Australian National University, solved this for synchronising two copies of a file by finding parts of the source that already appear anywhere in the destination and sending only the parts that cannot be matched. Content-defined chunking takes a related idea and applies it to storage: choose chunk boundaries based on the *content*, so that a boundary moves with the bytes around it.

### 8.3 Content-defined chunking

A content-defined chunker slides a rolling hash over the data, one byte at a time, and cuts a chunk wherever the hash matches a pattern, for example where certain bits are all zero. If a pattern has a one-in-4,096 chance of matching, chunks average about 4 KB. An insertion changes the hash only near the inserted bytes, so the boundaries after it reappear in the same places relative to the content, and only the chunks around the edit change.

The Gear hash makes the rolling step very cheap: shift the hash left by one bit and add a random 64-bit number chosen by the incoming byte. Because each shift pushes old bits off the top, the hash depends only on roughly the last 64 bytes. FastCDC, by Wen Xia and colleagues at USENIX ATC 2016, builds on Gear-based chunking, adds a simpler and stronger cut-point test, skips checks below a minimum chunk size, and normalises chunk sizes. Its authors report about ten times the speed of the best open-source Rabin-based chunking with nearly the same deduplication.

Tinkerton 3's chunker uses Gear with a minimum and maximum size. It tests the hash's *top* bits, because after a shift-and-add the top bits depend on the most bytes of history.

```python
"""Content-defined chunking, chunk manifests, delta updates and signatures.

Chunk boundaries come from the content itself (a rolling 'gear' hash), so
inserting bytes near the start of a file moves only the chunks around the
edit, not every chunk after it, as fixed-size chunks would.
"""
import hashlib
import json
import random

_rng = random.Random(2026)                 # fixed table: everyone must agree on it
GEAR = [_rng.getrandbits(64) for _ in range(256)]
MASK64 = (1 << 64) - 1


def chunk_cdc(data, avg_bits=12, min_size=1024, max_size=16384):
    """Split bytes into chunks averaging about 2**avg_bits bytes."""
    mask = ((1 << avg_bits) - 1) << (64 - avg_bits)   # test the hash's top bits
    chunks, start, h = [], 0, 0
    for i, byte in enumerate(data):
        h = ((h << 1) + GEAR[byte]) & MASK64
        size = i - start + 1
        if size < min_size:
            continue
        if (h & mask) == 0 or size >= max_size:
            chunks.append(data[start:i + 1])
            start, h = i + 1, 0
    if start < len(data):
        chunks.append(data[start:])
    return chunks


def chunk_fixed(data, size=4096):
    return [data[i:i + size] for i in range(0, len(data), size)]


def manifest(name, version, chunks):
    return {"name": name, "version": version,
            "size": sum(len(c) for c in chunks),
            "chunks": [hashlib.sha256(c).hexdigest() for c in chunks]}


def plan_update(have_chunks, new_manifest, sizes):
    """Which chunks must be downloaded, given the chunk hashes already held."""
    need = [h for h in dict.fromkeys(new_manifest["chunks"]) if h not in have_chunks]
    return need, sum(sizes[h] for h in need)


def canonical(obj):
    """Bytes to sign: the same manifest always gives the same bytes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
```

The Gear table comes from a seeded random generator, so every launcher and every server computes identical boundaries. If two programs used different tables, they would chunk the same file differently and deduplication would fail silently. In a real system, publish the table, or its seed and generator, as part of the format.

### 8.4 Measuring the difference

The test below makes a 2 MB archive, then a second version with 300 bytes inserted near the start and a 5 KB block changed further on, and asks how much each chunking scheme must download. It then signs the manifest.

```python
import sys, random, hashlib; sys.path.insert(0, "..")
from tinkerton3.cdc import chunk_cdc, chunk_fixed, manifest, plan_update, canonical
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

rng = random.Random(7)
# Version 1 of a mod archive: 2 MB of mixed content.
v1 = bytes(rng.getrandbits(8) for _ in range(2_000_000))
# Version 2: 300 bytes inserted near the start, and a 5 KB block changed later.
v2 = v1[:10_000] + b"N" * 300 + v1[10_000:1_200_000] + b"Z" * 5_000 + v1[1_205_000:]

for label, chunker in (("fixed 4 KB", chunk_fixed), ("content-defined", chunk_cdc)):
    c1, c2 = chunker(v1), chunker(v2)
    have = {hashlib.sha256(c).hexdigest() for c in c1}
    sizes = {hashlib.sha256(c).hexdigest(): len(c) for c in c2}
    need, nbytes = plan_update(have, manifest("bigmod", "2.0.0", c2), sizes)
    print(f"{label:16} chunks={len(c2):4}  avg={len(v2)//len(c2):5} B  "
          f"download {len(need):3} chunks = {nbytes/1e3:7.1f} KB of {len(v2)/1e3:.0f} KB")

# The author signs the manifest; the launcher checks it before trusting hashes.
key = Ed25519PrivateKey.generate()
public = key.public_key()
m = manifest("bigmod", "2.0.0", chunk_cdc(v2))
sig = key.sign(canonical(m))
public.verify(sig, canonical(m))
print("signature ok, manifest lists", len(m["chunks"]), "chunks")
m["chunks"][3] = hashlib.sha256(b"malware").hexdigest()
try:
    public.verify(sig, canonical(m))
except InvalidSignature:
    print("tampered manifest rejected")
```

```
Output
fixed 4 KB       chunks= 489  avg= 4090 B  download 487 chunks =  1992.1 KB of 2000 KB
content-defined  chunks= 376  avg= 5319 B  download   3 chunks =    38.9 KB of 2000 KB
signature ok, manifest lists 376 chunks
tampered manifest rejected
```

The difference is not subtle. With fixed chunks, the 300-byte insertion shifted every later boundary, so 487 of 489 chunks changed and the update cost almost the whole file. With content-defined chunks, only the three chunks around the two edits changed, about 39 KB, or 2 percent of the file.

The average chunk is 5.3 KB rather than 4 KB because of the minimum size: no cut is allowed in the first 1,024 bytes of a chunk, and only after that does the one-in-4,096 test begin. FastCDC's normalised chunking narrows that spread, and Exercise 8.2 explores the trade-off.

### 8.5 Signed manifests

Hashes protect chunks, but only if the manifest that lists them is genuine. A mirror that can swap the manifest can swap everything. So the mod author signs the manifest, and the launcher checks the signature against the author's public key before trusting a single hash. The example uses Ed25519, specified in RFC 8032 by Simon Josefsson and Ilari Liusvaara in January 2017, whose public keys are 32 bytes and signatures 64 bytes, small enough to put in a mod's listing page.

Two details matter in practice.

- **Sign canonical bytes.** JSON can encode the same object in many ways. `canonical` sorts keys and removes spaces so that the signer and verifier hash identical bytes.
- **Pin the key on first install.** The launcher records the author's key the first time it installs a mod and refuses a later update signed by a different key unless the player confirms. That stops a hijacked account from pushing a malicious update silently. The second book (14.5) discussed key handling for authors; this is the launcher's side.

### 8.6 Designing a mod repository

Put together, a repository has a small number of parts.

| Part | Holds | Changes |
| --- | --- | --- |
| Chunk store | Chunks named by SHA-256 | Only grows; old chunks can be removed when no manifest uses them |
| Manifests | One per mod version: chunk list, size, signature | One new file per release |
| Index | Mod names, versions, dependencies, authors' keys | Updated on every release; served often |
| Mirrors | Copies of the chunk store | Can be untrusted, because chunks verify themselves |

The index is what the resolver of Chapter 3 reads. Keep it small and cacheable, and sign it too, or a hostile mirror could hide a security update by serving an old index.

### Exercises

1. Write `assemble(manifest, store)` that rebuilds a file from a manifest and a dictionary of chunks, verifying each chunk's hash and raising an error that names the first bad chunk.
2. Run the chunker with `min_size` of 256, 1,024 and 2,048 bytes on the same two versions. Record the number of chunks, the average size and the download size for each, and explain the trade-off.
3. Add key pinning: a `Launcher` class that stores the first public key it sees for each mod name, verifies later manifests against it, and raises an error when a manifest is signed with a different key.

## Chapter 9: Modpacks: Reproducible, Testable, Bisectable

A modpack is a curated set of mods with fixed versions and settings, shipped as one installable unit. Large packs contain hundreds of mods. When a pack works, it works because a curator tested that exact combination; when it breaks, someone has to find which of hundreds of mods, or which combination of them, is responsible. This chapter covers building packs that every player gets identically, testing them automatically, and finding culprits with as few game launches as possible.

### 9.1 Reproducible packs

A pack is reproducible when two players who install it get byte-identical mods and settings. That needs four things.

1. **A lockfile** with exact versions and archive hashes (3.7), not just ranges.
2. **Pinned settings.** Config files are part of the pack, versioned with it, and applied with the three-way merge of 5.5 so that player edits survive pack updates.
3. **Load order in the pack**, derived from dependencies where possible and written down where the curator chose it by hand.
4. **The game version** the pack was tested with, and a launcher that warns when the installed game differs.

With those in place, "it crashes for me" becomes a reproducible bug, because the curator can install exactly what the player has.

### 9.2 Testing a pack automatically

The cheapest useful test is a **smoke test**: launch the game with the pack, load a test world, run a few hundred ticks, save, quit, and check the log for errors. It catches most load-order mistakes, missing dependencies and crashes on start. Most games can be launched headless or with a dedicated server build that makes this practical in continuous integration (second book, Chapter 13).

When the smoke test fails, the question is which mod caused it. Bisection answers that with few launches, and launches are the expensive part.

### 9.3 Bisection with dependencies

Git's `git bisect` uses binary search to find the commit that introduced a bug, and `git bisect run` drives the search with a script whose exit code says good (0), bad (1 to 127 except 125) or untestable (125). Mod bisection applies the same idea to a set of mods: enable half, launch, keep the half that still fails, and repeat. A pack of 64 mods takes six launches instead of up to 64.

Mods have dependencies, which makes this subtler than it looks. You cannot enable a mod without its dependencies, so each test enables a half *plus its dependencies*. The dependencies can belong to the other half. A naive bisection then tests mods it believes it excluded and can blame the wrong half. The fix is to keep suspects in dependency order, libraries before the mods that use them, and always test a prefix of that order: everything a prefix needs is then inside the prefix or already ruled out.

When the failure needs two or more mods together, for example two mods that each edit the same recipe in incompatible ways, bisection cannot find it at all, because no half contains both. **Delta debugging** can. Andreas Zeller and Ralf Hildebrandt's ddmin algorithm, published in IEEE Transactions on Software Engineering in 2002, reduces a failing input to a subset that still fails and from which no single element can be removed. Their paper reduced a Mozilla browser crash after 95 user actions to the 3 actions that mattered, and 896 lines of HTML to the single line that caused a failure, in 139 automated test runs. A failing modpack is exactly such an input.

ddmin splits the input into n parts and tests each part, then each complement (everything except one part). If a part fails alone, it continues with that part. If a complement fails, it drops the part that was left out. If neither, it splits more finely. It stops when it cannot remove any single element.

```python
"""Finding the mods behind a failure: bisection that respects dependencies,
and delta debugging (ddmin) for failures that need several mods together."""


def closure(mods, deps):
    """Add every dependency of every mod in the set."""
    out, stack = set(), list(mods)
    while stack:
        m = stack.pop()
        if m not in out:
            out.add(m)
            stack += deps.get(m, [])
    return out


def topo_order(mods, deps):
    """Dependencies before the mods that need them; otherwise keep the order."""
    out, seen = [], set()
    def visit(m, stack=()):
        if m in seen:
            return
        if m in stack:
            raise ValueError(f"dependency cycle through {m}")
        for d in deps.get(m, []):
            visit(d, stack + (m,))
        seen.add(m)
        out.append(m)
    for m in mods:
        visit(m)
    return [m for m in out if m in set(mods)]


def bisect_mods(mods, deps, fails):
    """Binary search for one culprit, assuming one mod alone causes the failure.

    Suspects are kept in dependency order and each test enables a prefix of
    them. A prefix's dependencies all sit inside the prefix (or outside the
    suspects), so a test never drags in a suspect from the other side."""
    suspects = topo_order(mods, deps)
    tests = 0
    while len(suspects) > 1:
        prefix = suspects[: len(suspects) // 2]
        tests += 1
        if fails(closure(prefix, deps)):
            suspects = prefix
        else:
            suspects = suspects[len(prefix):]
    return suspects[0], tests


def ddmin(items, fails):
    """Zeller and Hildebrandt's minimizing delta debugging: return a subset that
    still fails, from which no single element can be removed."""
    items, n, tests = list(items), 2, 0
    while len(items) >= 2:
        size = len(items) // n
        chunks = [items[i:i + size] for i in range(0, len(items), size)]
        reduced = False
        for i, chunk in enumerate(chunks):                    # try each subset
            tests += 1
            if fails(chunk):
                items, n, reduced = chunk, 2, True
                break
        if not reduced:
            for i in range(len(chunks)):                      # try each complement
                comp = [x for j, c in enumerate(chunks) if j != i for x in c]
                tests += 1
                if fails(comp):
                    items, n, reduced = comp, max(n - 1, 2), True
                    break
        if not reduced:
            if n >= len(items):
                break
            n = min(len(items), n * 2)
    return items, tests
```

### 9.4 Finding culprits

The demonstration uses a 64-mod pack with a small dependency web and simulated crashes. In real use, `fails` launches the game with the given mods and returns whether the smoke test failed.

```python
import sys; sys.path.insert(0, "..")
from tinkerton3.bisect import bisect_mods, ddmin, closure

mods = [f"mod{i:02}" for i in range(64)]
deps = {"mod41": ["mod03"], "mod42": ["mod41"], "mod17": ["mod03"]}

# Case 1: mod42 alone crashes the game (it needs mod41, which needs mod03).
calls = []
def crashes(enabled):
    calls.append(len(enabled))
    return "mod42" in enabled
culprit, tests = bisect_mods(mods, deps, crashes)
print(f"bisect: {culprit} after {tests} launches (largest launch had {max(calls)} mods)")
print("launching it also needs:", sorted(closure([culprit], deps) - {culprit}))

# Case 1b: the culprit is mod60, a library that mod05 depends on. A naive
# bisection enables mod00-mod31, which pulls in mod60, and blames the wrong half.
deps2 = deps | {"mod05": ["mod60"]}
def naive(mods, deps, fails):
    s = list(mods)
    while len(s) > 1:
        half = s[: len(s) // 2]
        s = half if fails(closure(half, deps)) else s[len(s) // 2:]
    return s[0]
print("naive bisect blames:", naive(mods, deps2, lambda e: "mod60" in e))
culprit, tests = bisect_mods(mods, deps2, lambda e: "mod60" in e)
print(f"dependency-aware bisect: {culprit} after {tests} launches")

# Case 2: the crash needs two mods together: mod09 and mod50 each edit the
# same recipe. Plain bisection cannot find a pair; ddmin can.
def crashes_pair(enabled):
    enabled = closure(enabled, deps)
    return "mod09" in enabled and "mod50" in enabled
found, tests = ddmin(mods, crashes_pair)
print(f"ddmin: {found} after {tests} launches")

# Case 3: three mods are needed together; two of them depend on mod03.
def crashes_three(enabled):
    enabled = closure(enabled, deps)
    return {"mod17", "mod42", "mod60"} <= enabled
found, tests = ddmin(mods, crashes_three)
print(f"ddmin: {found} after {tests} launches -> with deps {sorted(closure(found, deps))}")
```

```
Output
bisect: mod42 after 6 launches (largest launch had 32 mods)
launching it also needs: ['mod03', 'mod41']
naive bisect blames: mod05
dependency-aware bisect: mod60 after 6 launches
ddmin: ['mod09', 'mod50'] after 80 launches
ddmin: ['mod17', 'mod42', 'mod60'] after 130 launches -> with deps ['mod03', 'mod17', 'mod41', 'mod42', 'mod60']
```

The naive bisection blamed mod05, an innocent mod whose only fault was depending on the real culprit. That is the kind of wrong answer that sends a pack curator to shout at the wrong author. The dependency-aware version found mod60 in the same six launches.

ddmin found the interacting pair in 80 launches and the triple in 130. That sounds expensive next to six, but it is finding something bisection cannot find at all, and the alternative, testing all 2,016 pairs of 64 mods, is far worse. In practice, run bisection first; if it ends on a mod that does not fail alone, switch to ddmin.

### 9.5 Making launches cheaper

Every launch in a culprit search costs real time, so reduce the cost of each.

- **Fail fast.** Stop the game as soon as the error appears in the log, rather than waiting for the full smoke test.
- **Treat "cannot test" separately.** If a subset cannot even load, for example because of a missing optional integration, that is neither good nor bad, which is why `git bisect run` reserves exit code 125 for it. Exercise 9.2 adds this to the bisector.
- **Cache results.** The same subset is sometimes tested twice in ddmin. Remember results by the frozen set of enabled mods.
- **Run in parallel.** ddmin's subset and complement tests within a round are independent and can run on several machines at once.

### Exercises

1. Wrap `fails` in a cache keyed by `frozenset(enabled)` and count how many of ddmin's 130 launches in Case 3 were repeats.
2. Add "cannot test" support to `bisect_mods`: `fails` may return `None` for a subset that cannot be tested. Skip such prefixes by trying a slightly smaller prefix, and stop with a list of remaining suspects if no progress is possible.
3. Write `pack_diff(old_lock, new_lock)` that compares two lockfiles and reports added, removed and changed mods. Then write `bisect_update(old_lock, new_lock, fails)` that finds which single changed mod breaks a pack after an update, testing only the changes.

## Chapter 10: Crash Triage at Scale

A platform with a million players and a crash reporter receives thousands of reports a day. Nobody can read them one by one, and most of them are the same few bugs. Triage turns that stream into a short, ranked list of problems, each with the mod most likely to be responsible and a sense of how bad it is. The second book (16.3) covered collecting crash reports with consent. This chapter is about what to do with them once you have them.

### 10.1 Signatures: grouping reports that are the same bug

Two crashes from the same bug rarely have identical reports. Memory addresses differ between machines, line numbers differ between builds, and the top of the stack is often the same generic crash handler for every crash. A **signature** is a short string computed from a report so that reports from the same bug share it and reports from different bugs do not. Services built for this do it carefully. Sentry, for example, groups events by the stack frames it associates with the application, ignoring frames unrelated to the application, and normalises file names; events with the same fingerprint become one issue.

For game mods, a good signature follows four rules.

1. **Drop addresses and line numbers.** Keep module and function names.
2. **Skip frames that appear in every crash.** The crash handler, assertion helpers, operating system exception routines and the scripting runtime’s error functions say nothing about the cause.
3. **Keep the top few meaningful frames.** Three is a good starting point: enough to separate different bugs, few enough that small differences deeper in the stack do not split one bug into many.
4. **Keep the game’s frames.** A crash in the game’s widget code called by a mod’s panel is a different bug from a crash in the game’s save code, even if the same mod is installed.

### 10.2 Blame: which mod is responsible

The signature groups reports; **blame** assigns them. A crash rarely happens inside the mod’s own code. More often a mod passes a bad value to the game, and the game crashes several frames later. The practical rule is: walk down the stack from the top, and blame the first frame that belongs to a mod. To do that you need a map from modules (DLLs, assemblies, Lua files) to the mods that ship them, which the platform has because it installed them.

Blame is a hypothesis, not a verdict. A mod that hooks the game’s main loop appears in almost every stack and will collect blame it does not deserve. Use blame to route a report to an author, and let the author confirm.

### 10.3 Rates, not counts

The most common mistake in crash triage is ranking by count. A mod installed by 20,000 players will produce more crash reports than one installed by 1,500 even if it is far more stable. Rank by **rate**: crashes per thousand installs of the blamed mod. The install count comes from the platform’s download or launch statistics.

### 10.4 The triage module

```python
"""Crash triage: turn thousands of crash reports into a short list of
problems, each blamed on the mod most likely responsible."""
import re
from collections import Counter, defaultdict

# Frames that appear in almost every crash and say nothing about the cause.
SKIP = [r"^game!CrashHandler", r"^game!Assert", r"^ntdll!", r"^kernel32!",
        r"^lua!luaG_errormsg", r"^lua!lua_error", r"^game!LuaBridge::call"]

FRAME = re.compile(r"^\s*(?:#\d+\s+)?(?P<module>[\w.]+)!(?P<func>[\w:<>~]+)"
                   r"(?:\+0x[0-9a-f]+)?(?:\s+\[(?P<file>[^\]:]+)(?::\d+)?\])?")


def parse(report):
    frames = []
    for line in report["stack"].splitlines():
        m = FRAME.match(line)
        if m:
            frames.append(f"{m['module']}!{m['func']}")
    return frames


def signature(frames, depth=3):
    """The first `depth` meaningful frames, without addresses or line numbers,
    so the same bug gives the same signature on every machine and build."""
    useful = [f for f in frames if not any(re.match(p, f) for p in SKIP)]
    return " | ".join(useful[:depth]) or "(empty stack)"


def blame(frames, module_owner):
    """The first frame that belongs to a mod. A crash in the game's own code
    with a mod frame below it is still probably the mod's doing."""
    for f in frames:
        owner = module_owner.get(f.split("!")[0])
        if owner:
            return owner
    return "game"


def triage(reports, module_owner, installs):
    buckets = defaultdict(list)
    for r in reports:
        frames = parse(r)
        buckets[signature(frames)].append((r, blame(frames, module_owner)))
    rows = []
    for sig, items in buckets.items():
        owners = Counter(o for _, o in items)
        owner, _ = owners.most_common(1)[0]
        versions = Counter(r["mods"].get(owner, "-") for r, _ in items)
        users = len({r["user"] for r, _ in items})
        # Rate: crashes per 1,000 installs of the blamed mod.
        rate = 1000 * len(items) / installs.get(owner, installs["game"])
        rows.append({"signature": sig, "count": len(items), "users": users,
                     "blame": owner, "versions": dict(versions), "rate": rate})
    return sorted(rows, key=lambda r: (-r["rate"], -r["count"]))
```

The frame parser accepts both native frames like `Shaders.dll!compile_variant+0x210` and script frames like `farming.lua!on_harvest [farming.lua:120]`, and throws away the offset and line number either way. Each bucket counts distinct users as well as reports, because one player whose game crashes on every launch can send fifty reports.

### 10.5 Triage in action

The test generates 520 reports from four bugs: a null reference in a UI mod’s panel, a Lua error in a farming mod, a shader compiler crash in a small shader pack, and an assertion in the game’s own save code. Each bug’s reports come from different builds with different line numbers.

```python
import sys, random; sys.path.insert(0, "..")
from tinkerton3.triage import triage

rng = random.Random(10)
# Which mod ships which module (DLL, assembly or Lua file).
module_owner = {"BetterUI.dll": "betterui", "farming.lua": "farming",
                "Shaders.dll": "shaderpack"}
installs = {"game": 50_000, "betterui": 20_000, "farming": 8_000, "shaderpack": 1_500}

STACKS = {
 "ui_null": ["game!CrashHandler::report+0x1a", "game!UI::Widget::draw+0x88",
             "BetterUI.dll!Panel::render+0x40 [Panel.cs:{line}]", "game!Frame::run+0x10"],
 "lua_nil": ["lua!lua_error+0x12", "lua!luaG_errormsg+0x30",
             "farming.lua!on_harvest [farming.lua:{line}]", "game!LuaBridge::call+0x2c",
             "game!Events::fire+0x55"],
 "gpu":     ["game!CrashHandler::report+0x1a", "ntdll!RtlRaise+0x3",
             "Shaders.dll!compile_variant+0x210", "game!Render::begin+0x90"],
 "vanilla": ["game!Assert::fail+0x8", "game!Save::write_chunk+0x2a0",
             "game!Save::write+0x14"],
}
WEIGHTS = {"ui_null": 300, "lua_nil": 120, "gpu": 60, "vanilla": 40}
reports = []
for kind, n in WEIGHTS.items():
    for _ in range(n):
        line = rng.choice([118, 120, 131])   # different builds, same bug
        stack = "\n".join(f"#{i} {f.format(line=line)}" for i, f in enumerate(STACKS[kind]))
        ver = {"ui_null": rng.choice(["2.3.0", "2.3.0", "2.2.1"]),
               "lua_nil": "1.0.4", "gpu": "0.9.0", "vanilla": "-"}[kind]
        owner = {"ui_null": "betterui", "lua_nil": "farming", "gpu": "shaderpack"}.get(kind)
        reports.append({"user": rng.randrange(400), "stack": stack,
                        "mods": {owner: ver} if owner else {}})

for row in triage(reports, module_owner, installs):
    print(f"{row['rate']:5.1f}/1k  {row['count']:3} crashes  {row['users']:3} users  "
          f"{row['blame']:10} {row['versions']}")
    print(f"      {row['signature']}")
```

```
Output
 40.0/1k   60 crashes   58 users  shaderpack {'0.9.0': 60}
      Shaders.dll!compile_variant | game!Render::begin
 15.0/1k  300 crashes  213 users  betterui   {'2.3.0': 198, '2.2.1': 102}
      game!UI::Widget::draw | BetterUI.dll!Panel::render | game!Frame::run
 15.0/1k  120 crashes  103 users  farming    {'1.0.4': 120}
      farming.lua!on_harvest | game!Events::fire
  0.8/1k   40 crashes   37 users  game       {'-': 40}
      game!Save::write_chunk | game!Save::write
```

The 520 reports became four rows, and the differing line numbers did not split any bug into several. The ranking shows why rates matter: the shader pack has the fewest crashes but the worst rate, 40 per thousand installs, so it is the most urgent fix, while the UI mod’s 300 crashes are a 15-per-thousand problem across a much larger audience. The UI crash happens inside the game’s widget code, but the first mod frame below it is BetterUI’s panel, so BetterUI is blamed, correctly. The skipped frames, the crash handler, `ntdll`, and Lua’s error functions, appear in no signature.

The version column hints at another question: does BetterUI 2.3.0 crash more than 2.2.1? It has more crashes, but without knowing how many players run each version that tells you nothing. Exercise 10.2 adds per-version installs.

### 10.6 Running triage as a service

A production triage pipeline adds a few things to this core.

- **Symbolication.** Native crash reports contain addresses. Turn them into function names with symbol files before computing signatures, or every build gets its own signatures.
- **Regression alerts.** Track each signature’s rate per day and per version, and alert when a new signature appears or an old one jumps after a release.
- **Author routing.** Send each bucket to its blamed mod’s issue tracker, with a few sample reports, after removing personal data as Chapter 1 described.
- **Feedback.** When an author says a bucket is not theirs, record that, and use it to improve blame, for example by adding a frame to the skip list.

### Exercises

1. Some mods hook the game’s main loop and appear in nearly every stack. Add a `never_blame` set to `blame` and show how it changes the result when a hook mod’s frame is added to the bottom of every stack.
2. Change `triage` to compute the rate per mod version using a dictionary of installs per version, and report whether BetterUI 2.3.0 crashes more often than 2.2.1 when 12,000 players run 2.3.0 and 8,000 run 2.2.1.
3. Write `regressions(today_rows, yesterday_rows, factor=2.0)` that lists signatures that are new today or whose rate at least doubled.

## Chapter 11: Porting Mods Across Game Updates

Every game update breaks some mods. A small mod’s author fixes it by hand. A platform with thousands of mods cannot wait for every author, and a large mod with thousands of data entries cannot be checked by hand. Expert platforms automate the parts of porting that can be automated: finding what changed in the game’s data, detecting renamed entries, remapping ids in mods, finding which API functions changed, and rewriting mod source code mechanically. The second book (3.5) showed triage after an update; this chapter does the repair.

### 11.1 What an update changes

Updates break mods in four ways.

1. **Removed or renamed content.** An item id changes from `iron_ore` to `ore_iron`, and every recipe that referenced the old id breaks.
2. **Changed values.** A stack size changes from 50 to 64, and a balance mod’s careful numbers no longer make sense.
3. **Changed APIs.** A function gains a parameter, loses one, or is renamed.
4. **Changed internals.** A method a runtime patch relied on changes shape. This is the hardest to automate, and the second book’s advice on targeting stable signatures and failing safely (4.6 and 7.6) applies.

The first three can be detected and largely repaired by tools.

### 11.2 Diffing data and detecting renames

A data diff between two game versions lists added, removed and changed records. A rename looks like a removal plus an addition, and a tool can pair them up: for each removed record, find the added record most similar to it, and accept the pair if the similarity is high enough. Similarity here is simply the share of fields whose values are equal. Greedy pairing, best pairs first, stops two removed records from claiming the same new one.

### 11.3 Diffing APIs and rewriting code

For code, the equivalent of a data diff is an **API surface diff**: list the public functions and their signatures in each version and compare. In a managed game you can read this from the assemblies; for a scripting API, from the binding layer or its documentation. In Python, `inspect.signature` does it for any function.

Once you know that `api.get_item` became `api.find_item`, a **codemod** can rewrite every call. A codemod parses source code into a tree, changes nodes that match a rule, and writes the code back. Python’s `ast` module is enough for a demonstration. Its `ast.unparse` discards comments and formatting, so production codemods use a concrete syntax tree library such as LibCST, which keeps comments, whitespace and parentheses.

### 11.4 The porting module

```python
"""Porting mods across game updates: data diffs, rename detection, ID
remapping, API surface diffs and source rewrites (codemods)."""
import ast
import inspect


def diff_records(old, new):
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = {k: {f: (old[k].get(f), new[k].get(f))
                   for f in sorted(set(old[k]) | set(new[k]))
                   if old[k].get(f) != new[k].get(f)}
               for k in sorted(set(old) & set(new)) if old[k] != new[k]}
    return added, removed, changed


def similarity(a, b):
    """Share of fields with equal values, over all fields either record has."""
    keys = set(a) | set(b)
    return sum(a.get(k) == b.get(k) for k in keys) / len(keys) if keys else 1.0


def detect_renames(old, new, threshold=0.6):
    """Pair each removed id with the most similar added id, best pairs first."""
    added, removed, _ = diff_records(old, new)
    pairs = sorted(((similarity(old[r], new[a]), r, a) for r in removed for a in added),
                   reverse=True)
    used_r, used_a, renames = set(), set(), {}
    for score, r, a in pairs:
        if score >= threshold and r not in used_r and a not in used_a:
            renames[r] = (a, round(score, 2))
            used_r.add(r); used_a.add(a)
    return renames


def remap_ids(obj, mapping):
    """Replace ids anywhere in a mod's data: values and dictionary keys."""
    if isinstance(obj, dict):
        return {mapping.get(k, k): remap_ids(v, mapping) for k, v in obj.items()}
    if isinstance(obj, list):
        return [remap_ids(v, mapping) for v in obj]
    if isinstance(obj, str):
        return mapping.get(obj, obj)
    return obj


def api_surface(module):
    """{name: signature string} for the public functions of a module."""
    out = {}
    for name, fn in inspect.getmembers(module, inspect.isfunction):
        if not name.startswith("_"):
            out[name] = str(inspect.signature(fn))
    return out


def diff_api(old, new):
    report = []
    for name in sorted(set(old) | set(new)):
        if name not in new:
            report.append(f"removed  {name}{old[name]}")
        elif name not in old:
            report.append(f"added    {name}{new[name]}")
        elif old[name] != new[name]:
            report.append(f"changed  {name}{old[name]} -> {name}{new[name]}")
    return report


class RenameCalls(ast.NodeTransformer):
    """Rewrite api.old(args) to api.new(args), and add or drop arguments."""
    def __init__(self, rules):
        self.rules, self.changes = rules, []

    def visit_Call(self, node):
        self.generic_visit(node)
        f = node.func
        if (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                and f.value.id == "api" and f.attr in self.rules):
            rule = self.rules[f.attr]
            self.changes.append(f"line {node.lineno}: api.{f.attr} -> {rule['to']}")
            node.func = ast.parse(rule["to"], mode="eval").body
            for kw, default in rule.get("add_kwargs", {}).items():
                if not any(k.arg == kw for k in node.keywords):
                    node.keywords.append(ast.keyword(arg=kw, value=ast.Constant(default)))
        return node


def codemod(source, rules):
    tree = ast.parse(source)
    t = RenameCalls(rules)
    tree = ast.fix_missing_locations(t.visit(tree))
    return ast.unparse(tree), t.changes
```

`remap_ids` replaces ids in dictionary keys as well as values, because mod data uses ids both ways: `{"iron_ore": 3}` as an ingredient list, `"out": "iron_pick"` as a value. It replaces only whole strings that are exactly an old id, never substrings, so `iron_ore_deposit` is left alone.

### 11.5 Porting a mod

The test uses two versions of a small item table and of a stub game API, `api_v1/gameapi.py` and `api_v2/gameapi.py`.

```python
# api_v1/gameapi.py
def get_item(item_id): ...
def spawn(entity, x, y): ...
def give_item(player, item_id, count=1): ...
def log(msg): ...

# api_v2/gameapi.py
def find_item(item_id, include_hidden=False): ...
def spawn(entity, x, y, layer="ground"): ...
def give_item(player, item_id, count=1): ...
def log(msg, level="info"): ...
def on_event(name, handler): ...
```

```python
import sys, importlib.util, json; sys.path.insert(0, "..")
from tinkerton3.port import (diff_records, detect_renames, remap_ids,
                             api_surface, diff_api, codemod)

old = {"iron_ore":   {"tier": 1, "stack": 50, "color": "grey", "smelts_to": "iron_bar"},
       "copper_ore": {"tier": 1, "stack": 50, "color": "orange", "smelts_to": "copper_bar"},
       "magic_dust": {"tier": 3, "stack": 99, "color": "purple"},
       "iron_bar":   {"tier": 1, "stack": 100}}
new = {"ore_iron":   {"tier": 1, "stack": 50, "color": "grey", "smelts_to": "iron_bar"},
       "ore_copper": {"tier": 1, "stack": 64, "color": "orange", "smelts_to": "copper_bar"},
       "iron_bar":   {"tier": 1, "stack": 100, "weight": 2},
       "mythril":    {"tier": 4, "stack": 99, "color": "silver"}}
added, removed, changed = diff_records(old, new)
print("added:", added, "| removed:", removed, "| changed:", changed)
renames = detect_renames(old, new)
print("renames:", renames)

mod_data = {"recipes": [{"out": "iron_pick", "in": {"iron_ore": 3, "stick": 2}}],
            "loot": {"copper_ore": 0.4, "magic_dust": 0.1}}
mapping = {r: a for r, (a, _) in renames.items()}
ported = remap_ids(mod_data, mapping)
print("ported:", json.dumps(ported))
gone = [r for r in removed if r not in renames]
print("still unresolved, needs a human:", gone)

def load(path):
    spec = importlib.util.spec_from_file_location("gameapi", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
print(*diff_api(api_surface(load("api_v1/gameapi.py")),
                api_surface(load("api_v2/gameapi.py"))), sep="\n")

src = '''def on_load():
    sword = api.get_item("iron_sword")
    api.spawn("slime", 4, 5)
    if sword:
        api.log("ready")
'''
rules = {"get_item": {"to": "api.find_item"},
         "spawn": {"to": "api.spawn", "add_kwargs": {"layer": "ground"}}}
new_src, changes = codemod(src, rules)
print(*changes, sep="\n")
print(new_src)
```

```
Output
added: ['mythril', 'ore_copper', 'ore_iron'] | removed: ['copper_ore', 'iron_ore', 'magic_dust'] | changed: {'iron_bar': {'weight': (None, 2)}}
renames: {'iron_ore': ('ore_iron', 1.0), 'copper_ore': ('ore_copper', 0.75)}
ported: {"recipes": [{"out": "iron_pick", "in": {"ore_iron": 3, "stick": 2}}], "loot": {"ore_copper": 0.4, "magic_dust": 0.1}}
still unresolved, needs a human: ['magic_dust']
added    find_item(item_id, include_hidden=False)
removed  get_item(item_id)
changed  log(msg) -> log(msg, level='info')
added    on_event(name, handler)
changed  spawn(entity, x, y) -> spawn(entity, x, y, layer='ground')
line 2: api.get_item -> api.find_item
line 3: api.spawn -> api.spawn
def on_load():
    sword = api.find_item('iron_sword')
    api.spawn('slime', 4, 5, layer='ground')
    if sword:
        api.log('ready')
```

The rename detector paired `iron_ore` with `ore_iron` exactly and `copper_ore` with `ore_copper` at 0.75, because the stack size also changed. It refused to pair `magic_dust` with `mythril`, which share only their stack size, and left it for a human, which is the right outcome: a tool that guesses wrongly here would silently turn magic dust into mythril in every loot table. The API diff shows `get_item` removed and `find_item` added, which a person, or a rule file shipped with the update, recognises as a rename. Adding defaulted parameters to `log` and `spawn` does not break existing calls, but the codemod passed `layer='ground'` explicitly for `spawn` so that a future change of default does not change the mod’s behaviour.

The codemod’s output also shows its limits. It changed the quotes from double to single, and it would have dropped any comments, because `ast.unparse` writes code from the tree and the tree has neither. For a real platform, write the same transformer with LibCST.

### 11.6 A porting pipeline

On update day, an expert platform runs a pipeline like this.

1. **Diff** the new game data and API against the previous version, and publish the report to mod authors.
2. **Detect renames** and have a person approve the mapping. Publish it as a file, so every tool and every mod uses the same mapping.
3. **Port data mods automatically** with the mapping, and flag every reference to a removed id that has no mapping.
4. **Port code** with codemods for the mechanical changes, and open pull requests on mods’ repositories rather than changing them silently.
5. **Run the smoke tests** of Chapter 9 on popular packs with the ported mods.
6. **Mark compatibility** in the index: which mod versions are known to work with which game versions, so the resolver of Chapter 3 can include the game itself as a dependency.

Game developers can make this far easier by publishing the mapping themselves, keeping old ids as aliases for a while, and versioning their modding API as the second book (8.4) described.

### Exercises

1. `similarity` treats every field equally. Write `weighted_similarity(a, b, weights)` that lets the platform say a matching `color` counts three times as much as a matching `stack`, and show how it changes the copper ore score.
2. Extend `RenameCalls` with a `drop_kwargs` rule that removes keyword arguments from calls, and a `move_to` rule that rewrites `api.get_item(x)` to `api.items.get(x)`.
3. Write `check_references(mod_data, valid_ids)` that walks a mod’s data and lists every string that looks like an id (lowercase with underscores) but is not in `valid_ids`, with the JSON Pointer of where it was found.

# Part IV: Expert Projects

## Chapter 12: Source Ports and Engine Reimplementations

Some modding projects outgrow the game’s engine entirely. A **source port** takes an engine whose source code has been released and carries it forward: new platforms, fixed bugs, modern graphics. An **engine reimplementation** writes a new engine from scratch that runs the original game’s data. Both keep old games alive long after their publishers stop supporting them, and both become modding platforms in their own right. They are also the expert projects with the most legal care to take, which is why this chapter starts there.

### 12.1 Three kinds of engine-level project

| Kind | Starting point | Example | What players supply |
| --- | --- | --- | --- |
| Source port | Engine source released under an open licence | ioquake3, built on id Tech 3’s source | The original game data, unless the project ships free replacement content |
| Reimplementation | Nothing but the game’s behaviour and data formats | OpenMW for Morrowind; OpenRA for early Westwood strategy games | The original game data |
| Decompilation project | The game’s compiled code, translated back to source | Various fan projects | The original game data |

id Tech 3, the engine of Quake III Arena, had its source released under the GNU General Public License on August 19, 2005, and the repository id Software published is under GPL-2.0. ioquake3 is a community project that builds on that release, fixing bugs, cleaning up the code and adding features through SDL and OpenAL, and games including OpenArena, Tremulous and Urban Terror use it as a base.

OpenMW is a free, open-source recreation of the engine of *The Elder Scrolls III: Morrowind*, written in C++ and licensed under the GPL version 3 or later. It ships none of Bethesda’s assets, so players need a copy of the original game; its first public release, 0.1.0, came out in June 2008. OpenRA, licensed under GPL-3.0, re-creates the engines of Command and Conquer: Red Alert, Tiberian Dawn and Dune 2000.

Decompilation projects carry the most risk. Translating a game’s compiled code back to source and publishing it is reproduction of the program’s code. The interoperability rules of Chapter 1 permit decompilation only within narrow limits, and the EU rule explicitly forbids using the information to make a program substantially similar in its expression. If you are considering one, take legal advice before you publish anything.

### 12.2 The legal shape of a reimplementation

Successful reimplementations follow the same pattern.

- **Ship code, never assets.** The engine is new work under an open licence. The game’s models, textures, sounds, text and levels stay the publisher’s, and the player supplies them from a copy they own.
- **Learn from behaviour and formats.** Study how the original behaves, document the file formats (the second book’s Chapter 2 is exactly this work), and write new code to match. Do not copy the original’s code.
- **Keep a clean record.** Record where each piece of knowledge came from: a format specification you wrote, a test you ran, public documentation. If anyone ever questions the project, that record is its defence.
- **Respect the name.** A project may need to say which game it runs, but it should not look official. Choose its own name and logo, and say plainly that it is not affiliated with the publisher.

### 12.3 Finding the player’s own copy

Because a reimplementation ships no data, its first job on launch is to find the player’s install and check that the files are what it expects. Identifying the release by file hashes lets the engine adapt to differences between versions and refuse files it does not understand, instead of crashing later in a confusing way.

```python
"""How an engine reimplementation finds the player's own copy of the game.

The project ships code only. It looks for the original data files where the
player installed them, identifies the release by hashes, and refuses to guess
when the files do not match any release it knows."""
import hashlib, os, sys, tempfile

# Published by the project: hashes of files from each supported release.
# (The values here belong to this example's made-up files.)
KNOWN_RELEASES = {
    "1.0 (disc)": {"data/main.pak": "a2d6c5bd", "data/sounds.pak": "1c7f2a90"},
    "1.2 (patched)": {"data/main.pak": "53b0e1f4", "data/sounds.pak": "1c7f2a90"},
}
CANDIDATE_DIRS = ["~/Games/OldGame", "~/.steam/steam/steamapps/common/OldGame"]


def short_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:8]


def identify(root):
    for release, files in KNOWN_RELEASES.items():
        try:
            if all(short_hash(os.path.join(root, p)) == h for p, h in files.items()):
                return release
        except FileNotFoundError:
            continue
    return None


def find_data(extra_dirs=()):
    for d in [*extra_dirs, *CANDIDATE_DIRS]:
        root = os.path.expanduser(d)
        if os.path.isdir(root):
            release = identify(root)
            if release:
                return root, release
            print(f"found a folder at {root}, but its files match no known release")
    return None, None


if __name__ == "__main__":
    # Build a stand-in install so the example runs anywhere.
    demo = tempfile.mkdtemp()
    os.makedirs(os.path.join(demo, "data"))
    contents = {"data/main.pak": b"", "data/sounds.pak": b""}
    for p, body in contents.items():
        open(os.path.join(demo, p), "wb").write(body)
    print("empty files:", find_data([demo]))
    # Write content whose hashes we then publish as release "1.0 (disc)".
    open(os.path.join(demo, "data/main.pak"), "wb").write(b"MAIN" * 1000)
    open(os.path.join(demo, "data/sounds.pak"), "wb").write(b"SND" * 1000)
    KNOWN_RELEASES["1.0 (disc)"] = {p: short_hash(os.path.join(demo, p)) for p in contents}
    root, release = find_data([demo])
    print("identified release:", release)
```

```
Output
found a folder at /tmp/tmp3d2bxi62, but its files match no known release
empty files: (None, None)
identified release: 1.0 (disc)
```

The empty stand-in files matched no release, so the program said so and returned nothing rather than starting with bad data. Once the files matched a published set of hashes, it identified the release. A real engine would then load release-specific behaviour, such as a bug the 1.2 patch fixed, from a table keyed by that name.

The hashes published here are truncated to eight hex digits to keep the example readable. A real project should publish full SHA-256 hashes, because the list is also a guard against modified or corrupted data.

### 12.4 Faithful first, then better

Players come to a reimplementation for the original game. The engine should therefore run the original faithfully before it improves anything, and keep improvements optional.

- **Bug compatibility.** Some original bugs are features that players and level designers rely on. Reproduce them by default and offer a switch to fix them.
- **Separate fidelity from features.** Keep a “classic” mode that matches the original as closely as possible, and put new features such as wider screens, higher frame rates and better pathfinding behind settings.
- **Test against the original.** Record the original’s behaviour in situations you can reproduce: a demo file played back, a scripted scene, a saved game loaded and run for a fixed number of ticks. Compare your engine’s results to those recordings automatically. This is the golden-output testing of the second book’s Chapter 13, with the original game as the oracle.

### 12.5 A reimplementation as a modding platform

Once the engine is yours, everything in Parts II and III becomes possible: proper mod loading, a VFS, budgets, a modern scripting API. Reimplementations often become better modding platforms than the originals were. They can also host entirely new games. OpenMW’s editor, OpenMW-CS, can be used without any third-party assets, and the ioquake3-based games named above are standalone games, not mods of Quake III.

Keep mods for the original working. Players arrive with existing mods, and a reimplementation that cannot load them loses its audience on the first day. Support the original mod formats first, and add new formats alongside them.

### Exercises

1. Change `identify` to report *which* file did not match when a folder is close to a known release, so the player can be told “sounds.pak is from a different version” rather than “no known release”.
2. Write `golden_test(run_engine, recordings)` where each recording is a dictionary with an input (such as a list of commands) and the original’s output, and report every mismatch with the first tick at which the outputs differ.
3. Draft, in a paragraph, the “About” text for a reimplementation of an imaginary game called *Hollow Keep*: what the project is, what players need, and how it makes clear that it is not affiliated with the game’s publisher.

## Chapter 13: Leading a Large Mod Team

The second book (15.3 and 16.4) covered organising volunteers and setting up governance. This chapter is about the daily practice of leading a large mod team: planning work, reviewing contributions, automating the boring parts, shipping on a rhythm, and keeping people, including yourself, around for years. Large mods fail far more often from team problems than from technical ones.

### 13.1 What a lead actually does

A lead of a large mod has four jobs, and only one of them is writing code.

1. **Decide what to build next.** Keep a short, public roadmap and say no to most ideas, kindly.
2. **Unblock people.** Most volunteer hours are lost to waiting: for a review, for a decision, for an asset someone promised.
3. **Protect quality.** Review, test and release; keep the project’s standards consistent as it grows.
4. **Keep the team healthy.** Notice when people are overloaded, burned out or in conflict, and act early.

If you are spending all your time on the first job’s opposite, writing features yourself, the other three are not being done.

### 13.2 Planning with milestones

Volunteers cannot commit to deadlines the way employees can, but a project still needs a rhythm. Milestones work better than dates.

- **Define a milestone by what players can do,** for example “you can complete the first region from start to finish”, not by a list of tasks.
- **Keep milestones small.** A milestone that takes a year teaches nobody anything. Aim for something releasable every two to three months.
- **Track work on a public board** with columns such as “ready”, “in progress”, “in review” and “done”. Every card has one owner and a clear definition of done.
- **Cut scope before you slip.** When a milestone is in danger, move features out of it rather than moving it. The second book’s vertical-slice advice (15.2) applies at every scale.

### 13.3 Reviews that scale

Every change to a large mod should be reviewed by someone other than its author. At scale, reviews need structure.

- **Ownership files.** GitHub reads a `CODEOWNERS` file that maps paths to the people who own them, and automatically requests their review on pull requests that change those paths; the last matching pattern takes precedence. Use it so that a change to the quest scripts automatically asks the quest lead.
- **A review checklist.** Does it build? Do the tests pass? Does it follow the style guide? Does it change save data, and if so, is there a migration? Is the licence of new assets recorded?
- **Review within a set time.** Promise contributors a first response within, say, three days. Fast reviews keep volunteers; slow ones lose them.
- **Review the change, not the person.** Write comments about the code and suggest alternatives. Praise good work specifically.

### 13.4 Automating the boring checks

Anything a machine can check, a machine should check, so that human reviewers spend their attention on design and correctness. Continuous integration (second book, Chapter 13) runs tests and builds. Add policy checks as well. If your project requires a Developer Certificate of Origin sign-off (1.4), check it automatically:

```python
"""Check that every commit in a range carries a Developer Certificate of
Origin sign-off from its author, as many open-source projects require."""
import re, subprocess, sys

SIGNOFF = re.compile(r"^Signed-off-by: (.+) <([^>]+)>$", re.M)


def commits(rev_range, repo="."):
    out = subprocess.run(["git", "-C", repo, "log", "--format=%H%x00%an%x00%ae%x00%B%x01", rev_range],
                         capture_output=True, text=True, check=True).stdout
    for rec in filter(str.strip, out.split("\x01")):
        sha, name, email, body = rec.strip("\n").split("\x00", 3)
        yield sha[:8], name, email, body


def check(rev_range, repo="."):
    problems = []
    for sha, name, email, body in commits(rev_range, repo):
        offs = SIGNOFF.findall(body)
        if not offs:
            problems.append(f"{sha} by {name}: no Signed-off-by line")
        elif email.lower() not in {e.lower() for _, e in offs}:
            problems.append(f"{sha} by {name}: signed off by someone else ({offs[0][1]})")
    return problems


if __name__ == "__main__":
    probs = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ".")
    print("\n".join(probs) or "all commits signed off")
    sys.exit(1 if probs else 0)
```

The script asks Git for each commit’s hash, author name, author email and message, separated by null bytes so that no message text can confuse the parser. It then checks that the author’s own email appears in a `Signed-off-by` line. Here it runs on a small test repository with three commits after a base commit: one signed off properly with `git commit -s`, one with no sign-off, and one whose sign-off names a different person.

```
Output (python3 check_signoff.py HEAD~3..HEAD on the test repository)
ea3e19a9 by Bo Chen: signed off by someone else (ana@example.org)
b03a1474 by Bo Chen: no Signed-off-by line
```

(The commit ids differ every time the test repository is created.) The exit status of 1 makes a CI job fail, so the pull request cannot be merged until the contributor adds their own sign-off. Note what the checker cannot know: whether a sign-off is truthful. It enforces the habit; the DCO’s meaning comes from the contributor’s certification.

Other checks worth automating: SPDX licence identifiers on new files (Exercise 1.3), file size limits for assets, spelling in player-visible text, save-format changes without a migration, and the JSON Patch conflict report of Chapter 5 for data changes.

### 13.5 Releasing on a rhythm

A **release train** leaves on a schedule, and whatever is ready gets on it. Large mods benefit from a two-track version of this.

- **Stable releases** every milestone, tested with the packs of Chapter 9 and the porting checks of Chapter 11.
- **Preview builds** more often, for players who opt in, so that bugs are found before a stable release.

A release checklist, kept in the repository and followed every time, prevents most release-day disasters: version numbers bumped, changelog written for players, migrations tested on the save library, signatures and manifests published (Chapter 8), and announcements scheduled.

### 13.6 People

- **Onboarding.** Write a CONTRIBUTING guide that gets a new contributor from clone to a running build in under an hour, and label beginner-friendly tasks. Pair each new contributor with someone who answers their questions in the first weeks.
- **Credit.** Keep a credits file that lists every contributor and what they did, and show it in game. Credit is the main payment most volunteers receive.
- **Burnout.** Watch for the warning signs: one person reviewing everything, people working late before every release, rising irritation in chat. Spread review duties, slow the schedule, and make it normal to take breaks.
- **Conflict.** Settle disagreements about design with the roadmap and with evidence, such as playtests and data. Settle disagreements about behaviour with the code of conduct, consistently and privately.
- **Succession.** Make sure at least two people can do every critical job: release, sign, deploy, moderate. The second book (16.6) covered handing on a project; plan for it while things are going well.

### Exercises

1. Extend `check_signoff.py` to accept a `--allow-bots` list of email addresses, such as an automated dependency updater’s, whose commits do not need a sign-off.
2. Write a `CODEOWNERS`-style router: given a list of `(pattern, owners)` rules with glob patterns and a list of changed file paths, return the set of owners who must review, with the last matching rule winning for each file, as GitHub’s format does.
3. Write a release checklist for a large mod as a Markdown task list with at least ten items, grouped into “before”, “release day” and “after”.

## Chapter 14: From Mod to Career and Commercial Game

Some of the most important games of the last thirty years started as mods, and many professional game developers started as modders. This chapter looks at how that happened in three well-documented cases, at the official programmes that now pay creators for mod-like work, at who owns what you make, and at how to turn modding experience into a job. Programmes and terms change, so every figure here is dated, and you should read the current terms before relying on any of them.

### 14.1 Three mods that became games

**Counter-Strike.** Minh Le and Jess Cliffe built Counter-Strike as a mod for Half-Life. It circulated in beta from June 1999 (a Valve press release gives fall 1999), Valve acquired the intellectual property and brought both creators in-house in 2000, and Counter-Strike 1.0 was officially released on November 9, 2000.

**Defense of the Ancients.** DotA was made with the World Editor of Warcraft III: Reign of Chaos and its expansion The Frozen Throne. The modder Eul created the first version in 2003, inspired by the StarCraft custom map Aeon of Strife. DotA-Allstars combined popular heroes into one map, and Steve “Guinsoo” Feak took over its development in March 2004, followed later by the pseudonymous designer IceFrog. Valve acquired the DotA intellectual property in 2009, hired IceFrog in October 2009 to lead a standalone sequel, and released Dota 2 in July 2013.

**DayZ.** Dean Hall, a former New Zealand Army soldier, designed DayZ as a multiplayer zombie survival mod for Arma 2 and its expansion Operation Arrowhead. In 2012 it was credited with more than 300,000 sales of Arma 2 within two months and put the three-year-old game at the top of Steam’s sales charts for over seven weeks. On August 7, 2012, Hall announced that DayZ would become a standalone game developed by Bohemia Interactive, Arma’s developer, with Hall as project leader.

Three lessons recur.

1. **The mod found a game nobody had made yet.** Each one invented or crystallised a kind of play: team-based tactical shooting, a three-lane hero battle, open-world survival among other players.
2. **The platform holder became the partner.** In every case the company that made the base game, or one close to it, took the mod commercial. A mod’s natural first buyer is the owner of its game.
3. **The community came first.** Each mod had a large, engaged player base before any deal. That base was the proof of demand that made the deal possible.

### 14.2 Programmes that pay creators

Since those early cases, several platforms have built formal ways to pay people who make content inside their games. They differ a great deal, and each has eligibility rules.

| Programme | What creators make | How they are paid | Key conditions (as read in December 2026) |
| --- | --- | --- | --- |
| Roblox Developer Exchange (DevEx) | Experiences and items on Roblox | Earned Robux exchanged for real money | At least 13 years old, at least 30,000 Earned Robux, a verified email address, accepted DevEx terms and a tax form; standard rate 0.0038 US dollars per Earned Robux |
| Fortnite Creator Economy 2.0 | Islands in Fortnite, including with Unreal Editor for Fortnite | Monthly engagement payouts from a pool of 40% of net revenue from the Item Shop and related purchases | Announced March 22, 2023; legal entities, or creators aged 18 or older with accounts at least 90 days old, enrolled in the Island Creator Program |
| Bethesda Creations, Verified Creators | Mods for Skyrim Special Edition and other Bethesda games | Verified creators can charge for their creations and receive royalties | Relaunched with a December 2023 update; creators apply to the Verified program and follow its content rules |

These programmes are real income for some creators, but they are not the same as owning a game. The platform sets the rules, the share, and the rate, and can change them. Roblox’s own page notes that rates may change and that eligibility is reviewed on each request. Treat any programme as one channel among several, and keep your own community channels, such as a website, a mailing list or a Discord server, that the platform does not control.

Other publishers forbid selling mods outright or allow only donations, and some, like Minecraft’s usage guidelines described in Chapter 1, set specific rules about how mods may be distributed and what they may sell. Always read the specific game’s rules.

### 14.3 Who owns what you make

Ownership of mod content is less obvious than it looks.

- **Your original work is yours,** subject to the licence agreements you accepted. Many games’ terms grant the publisher a licence to content made with their tools or for their game, and some go further. Read the clause before you invest years.
- **Anything derived from the game is not only yours.** A mod that uses the game’s characters, setting or assets depends on the publisher’s permission, whatever its quality.
- **Contributions belong to their contributors** unless they assigned them. This is another reason for the DCO or a CLA (Chapter 1): if a commercial opportunity comes, you need to know you can offer what the team made.
- **A team needs an agreement before money appears.** Decide early, in writing, how the team would share income and decisions if the project ever earns money. That conversation is much easier before there is money to argue over.

### 14.4 Going standalone

Turning a mod into its own game means replacing everything that came from the base game, which the second book (15.8) introduced. At the expert level, plan for these.

1. **Engine and licence.** Choose a commercial or open engine and budget for its licence terms, or license the original engine from its owner if that is offered.
2. **New intellectual property.** Replace every asset, name and story element that belongs to the original game. Players will notice anything you miss, and so will lawyers.
3. **The platform you built.** Everything in Parts II and III of this book transfers. A standalone game that ships with a resolver, a VFS, patching and budgets is a modding platform from day one, and modders are often its best marketing.
4. **The community.** Keep the mod available and supported during the transition. Players who feel abandoned do not follow you to a paid product.

### 14.5 Modding as a path into the industry

Many studios hire people with strong modding portfolios, because a shipped mod demonstrates things that coursework does not: finishing, working within someone else’s engine, supporting real users, and collaborating with strangers. Present your work the way a hiring lead reads it.

- **Lead with shipped work.** Name the mod, link it, give its audience size, and say exactly what you did on it.
- **Show the hard parts.** A resolver that explains its failures, a crash triage pipeline, a porting tool that saved a community weeks: these are senior engineering stories.
- **Write post-mortems.** A short honest write-up of what went well and what did not shows judgement better than any feature list.
- **Keep your code readable and public,** where licences allow, with tests and a README.
- **Respect the rules in public.** A portfolio full of cheats, DRM workarounds or ripped assets ends conversations with studios, which are exactly the companies whose rules those tools break.

### Exercises

1. Choose a game you know that has an active modding scene. Find its current rules for selling mods, accepting donations and using its assets, and summarise them in five bullet points with the date you read them and links to the pages.
2. Write a one-page team agreement for a four-person mod team covering credit, decision making, what happens to the project if someone leaves, and how income would be shared if the project ever earned money.
3. Write a portfolio entry, of at most 200 words, for an imaginary large mod you led, using the advice in 14.5.

## Chapter 15: Capstone: Tinkerton 3, a Moddable Game Platform

Each chapter of Parts II and III built one piece of a mod platform. This chapter joins them. Tinkerton 3’s `Platform` class reads an install folder, resolves the player’s mod list, mounts a virtual file system in load order, applies data patches and reports conflicts, runs script mods under budgets, and writes a session log through the VFS. It is about a hundred lines, because the pieces do the work.

### 15.1 The install layout

```
install/
  base/                      the game's own files (data/items.json, textures/...)
  mods/<name>-<version>/     mod.json, files/, patches/*.json, script.lua
  overwrite/                 the only folder the platform writes to
```

Each mod folder has a `mod.json` manifest with a name, a version, and optional `requires` and `breaks`. A mod may add files under `files/` (mounted as a VFS layer), data patches under `patches/` (a JSON array is a JSON Patch, a JSON object is a Merge Patch), and a `script.lua` (run under budget). Several versions of one mod can sit side by side; the resolver picks one.

### 15.2 The platform

```python
"""Tinkerton 3: the book's pieces joined into one mod platform.

install folder layout:
  base/                      the game's own files (data/items.json, ...)
  mods/<name>-<version>/     mod.json, files/, patches/*.json, script.lua
  overwrite/                 the only folder the platform writes to
"""
import json
import os

from .resolve import Resolver
from .semver import Version
from .vfs import VFS, Layer
from .patch import apply_patch, merge_patch, find_conflicts, escape_token
from .bisect import topo_order
from .budget import ScriptMod, Scheduler


def scan_mods(mods_dir):
    index, folders = {}, {}
    for entry in sorted(os.listdir(mods_dir)):
        with open(os.path.join(mods_dir, entry, "mod.json")) as f:
            meta = json.load(f)
        index.setdefault(meta["name"], {})[meta["version"]] = {
            "requires": meta.get("requires", {}), "breaks": meta.get("breaks", {})}
        folders[(meta["name"], meta["version"])] = os.path.join(mods_dir, entry)
    return index, folders


def merge_patch_paths(patch, prefix=""):
    """The leaf paths a merge patch writes, for conflict reports."""
    if not isinstance(patch, dict):
        return [prefix]
    out = []
    for k, v in patch.items():
        out += merge_patch_paths(v, f"{prefix}/{escape_token(k)}") if isinstance(v, dict) \
            else [f"{prefix}/{escape_token(k)}"]
    return out


class Platform:
    def __init__(self, install):
        self.install = install
        self.report = []

    def start(self, wanted, ticks=5, budget=50_000):
        index, folders = scan_mods(os.path.join(self.install, "mods"))
        solution = Resolver(index).resolve(wanted)            # may raise Unsatisfiable
        deps = {m: list(index[m][str(v)]["requires"]) for m, v in solution.items()}
        order = topo_order(sorted(solution), deps)
        self.report.append("load order: " + ", ".join(f"{m} {solution[m]}" for m in order))
        mod_dirs = [(m, folders[(m, str(solution[m]))]) for m in order]

        # Files: one overlay per mod, in load order.
        layers = [Layer("base", os.path.join(self.install, "base"))]
        layers += [Layer(m, os.path.join(d, "files")) for m, d in mod_dirs
                   if os.path.isdir(os.path.join(d, "files"))]
        layers.append(Layer("overwrite", os.path.join(self.install, "overwrite"), writable=True))
        self.vfs = VFS(layers)
        for path, who in self.vfs.conflicts().items():
            self.report.append(f"file {path}: {' -> '.join(who)}")

        # Data: patches applied in load order, with conflicts reported.
        with self.vfs.open("data/items.json") as f:
            data = json.load(f)
        writes = {}
        for m, d in mod_dirs:
            pdir = os.path.join(d, "patches")
            for name in sorted(os.listdir(pdir)) if os.path.isdir(pdir) else []:
                with open(os.path.join(pdir, name)) as f:
                    patch = json.load(f)
                if isinstance(patch, list):                   # JSON Patch
                    data = apply_patch(data, patch)
                    writes.setdefault(m, []).extend(patch)
                else:                                         # Merge Patch
                    data = merge_patch(data, patch)
                    writes.setdefault(m, []).extend(
                        {"op": "replace", "path": p} for p in merge_patch_paths(patch))
        for a, b, x, y in find_conflicts(writes):
            self.report.append(f"data {x}: {a} and {b} both write it; {b} wins (loads later)")
        self.data = data

        # Scripts: each in its own budgeted Lua state.
        sched = Scheduler(budget=budget)
        api = {"item_count": len(data["items"])}
        for m, d in mod_dirs:
            p = os.path.join(d, "script.lua")
            if os.path.exists(p):
                with open(p) as f:
                    sched.add(ScriptMod(m, f.read(), api))
        for n in range(1, ticks + 1):
            sched.tick(n)
        self.report += sched.events
        with self.vfs.open("logs/session.txt", "w") as f:
            f.write("\n".join(self.report) + "\n")
        return self
```

The order of steps matters, and each step uses the output of the one before.

1. **Resolve first.** Nothing else can start until the platform knows which version of each mod it is loading. An unsatisfiable list stops here with the explanation from Chapter 3.
2. **Order by dependencies.** `topo_order` from Chapter 9 puts libraries before the mods that use them, with alphabetical order as the tie-breaker so that load order is the same on every machine.
3. **Mount the VFS before reading anything.** The base data is read through the VFS, so a mod that replaced `items.json` outright would be respected, and the patches then apply on top.
4. **Patch in load order and report.** Merge patches are converted to the leaf paths they write (Exercise 5.1) so that conflicts between a merge patch and a JSON Patch are found too.
5. **Run scripts last,** with the patched data visible through the API.
6. **Write the log through the VFS,** so it lands in the overwrite folder like everything else the game writes.

### 15.3 Building a test install

The script below builds a small install with six mod folders: two versions of a library, a balance mod, an archery mod with a JSON Patch, a texture and a script, an HD texture pack, and a mod with a runaway script.

```python
"""Builds a small Tinkerton 3 install with five mods (one in two versions)."""
import json, os, sys

def put(root, rel, content):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(content if isinstance(content, str) else json.dumps(content))

def build(root):
    put(root, "base/data/items.json", {"items": {
        "iron_sword": {"damage": 7, "price": 40}, "bow": {"damage": 5, "price": 35}}})
    put(root, "base/textures/sword.png", "base sword")
    os.makedirs(os.path.join(root, "overwrite"), exist_ok=True)
    mods = {
      "corelib-1.0.0": ({"name": "corelib", "version": "1.0.0"}, {}),
      "corelib-2.0.0": ({"name": "corelib", "version": "2.0.0"}, {}),
      "balance-1.1.0": ({"name": "balance", "version": "1.1.0", "requires": {"corelib": "^2.0.0"}},
                        {"patches/10-prices.json": {"items": {"bow": {"price": 30}, "iron_sword": {"damage": 8}}}}),
      "archery-0.4.0": ({"name": "archery", "version": "0.4.0", "requires": {"corelib": ">=1.0.0"}},
                        {"patches/20-bow.json": [{"op": "test", "path": "/items/bow/damage", "value": 5},
                                                 {"op": "replace", "path": "/items/bow/price", "value": 45},
                                                 {"op": "add", "path": "/items/arrow", "value": {"damage": 1, "price": 1}}],
                         "files/textures/bow.png": "archery bow",
                         "script.lua": "n = 0\nfunction on_tick() n = n + api.item_count end\n"}),
      "hdpack-3.0.0": ({"name": "hdpack", "version": "3.0.0"},
                       {"files/Textures/Sword.PNG": "HD sword", "files/textures/bow.png": "HD bow"}),
      "laggy-0.1.0": ({"name": "laggy", "version": "0.1.0", "requires": {"corelib": "^2.0.0"}},
                      {"script.lua": "function on_tick() for i = 1, 1e9 do end end\n"}),
    }
    for folder, (meta, files) in mods.items():
        put(root, f"mods/{folder}/mod.json", meta)
        for rel, content in files.items():
            put(root, f"mods/{folder}/{rel}", content)

if __name__ == "__main__":
    build(sys.argv[1])
```

### 15.4 Starting the platform

```python
import sys, tempfile, json; sys.path.insert(0, "..")
from build_install import build
from tinkerton3.platform import Platform

root = tempfile.mkdtemp()
build(root)
p = Platform(root).start({"balance": "*", "archery": "*", "hdpack": "*", "laggy": "*"}, ticks=4)
print(*p.report, sep="\n")
print("items:", json.dumps(p.data["items"]))
print("bow texture:", p.vfs.open("textures/bow.png").read(), "| sword:", p.vfs.open("textures/sword.png").read())
```

```
Output
load order: corelib 2.0.0, archery 0.4.0, balance 1.1.0, hdpack 3.0.0, laggy 0.1.0
file textures/bow.png: archery -> hdpack
file textures/sword.png: base -> hdpack
data /items/bow/price: archery and balance both write it; balance wins (loads later)
tick 1: laggy: instruction budget exceeded (strike 1)
tick 2: laggy: instruction budget exceeded (strike 2)
tick 3: laggy: instruction budget exceeded (strike 3)
tick 3: laggy disabled
items: {"iron_sword": {"damage": 8, "price": 40}, "bow": {"damage": 5, "price": 30}, "arrow": {"damage": 1, "price": 1}}
bow texture: HD bow | sword: HD sword
```

Read the session from the top.

- The resolver chose corelib 2.0.0, because balance and laggy need `^2.0.0` and archery accepts anything from 1.0.0. Corelib loads first because everything else depends on it, and the rest load alphabetically.
- The HD pack’s `Textures/Sword.PNG` replaced the base sword despite its different case, and its bow texture beat archery’s, because hdpack loads later. Both appear in the conflict report.
- Archery’s JSON Patch tested that the bow’s damage was still 5, set its price to 45 and added arrows. Balance, loading later, set the bow’s price to 30 with a merge patch. The platform reported the clash on `/items/bow/price` and which mod won. Balance’s change to the sword’s damage did not clash with anything.
- Archery’s script ran quietly. Laggy’s runaway loop was cut off at its budget three times and disabled, and the game carried on.

Every one of those outcomes is something a player of an ordinary mod manager would discover only by playing: a texture that does not look as expected, a price that is not what the mod page promised, a game that freezes. The platform reports all of them before the first frame.

### 15.5 What a production platform adds

Tinkerton 3 is a teaching platform. A production one adds the parts this book described in prose:

- a signed index and content-addressed downloads (Chapter 8) instead of a local `mods/` folder;
- lockfiles and reproducible packs (3.7 and Chapter 9);
- hot reload for mod developers (Chapter 6);
- crash reporting with consent, signatures and blame (Chapter 10);
- porting tools and game-version compatibility in the index (Chapter 11);
- the security work of the second book: safe archive extraction, sandbox audits and release signing;
- and a user interface that shows players, in plain language, everything this chapter printed.

### Exercises

1. Add the game itself as a dependency: give the platform a `game_version`, let mods declare `"requires": {"game": "^1.4.0"}`, and make the resolver treat `game` as a mod with exactly one available version.
2. Make `Platform.start` write a lockfile (Chapter 3) to the overwrite folder, and add `Platform.start_locked(lockfile)` that loads exactly the locked versions, failing if a locked version is missing from `mods/`.
3. Add crash attribution: when a script mod raises an error (not a budget error), record a report with a Lua traceback, and at the end of the session run Chapter 10’s `triage` on the reports with each script’s file mapped to its mod.

# Appendices

## Appendix A: Exercise Solutions

Every code solution below was run, and its output is shown. The solutions live in a `solutions/` folder beside the `tinkerton3` package and import from it. Where an exercise asks for writing rather than code, the solution gives a model answer or the points a good answer covers.

### Chapter 1

**1.1** A good answer: “I won’t add this. Unlocking paid items without paying takes away the developer’s income for content they made, and it has nothing to do with making mods work with the game, which is the only purpose the loader’s analysis of the game is for. I’d be glad to help with a feature that lets mod authors add their own free cosmetic items instead.”

**1.2** Accepting it would require you to release the combined framework under GPL-3.0 whenever you distribute it, because the GPL’s terms apply to works that include GPL code. Your options: decline the contribution; ask the original authors whether they will license that module to you under MIT; write an independent module yourself without copying theirs; or decide deliberately to relicense the whole framework under the GPL, which needs the agreement of everyone who holds copyright in it.

**1.3**

```python
SPDX = re.compile(r"SPDX-License-Identifier:\s*([\w.+-]+(?:\s+(?:OR|AND|WITH)\s+[\w.+-]+)*)")

def licence_report(root):
    counts, missing = {}, []
    for dirpath, _, names in os.walk(root):
        for n in sorted(names):
            if not n.endswith((".py", ".lua", ".cs")):
                continue
            path = os.path.join(dirpath, n)
            with open(path, encoding="utf-8", errors="replace") as f:
                head = "".join(f.readline() for _ in range(5))
            m = SPDX.search(head)
            if m:
                counts[m.group(1)] = counts.get(m.group(1), 0) + 1
            else:
                missing.append(os.path.relpath(path, root))
    return counts, sorted(missing)
```

Tested on a folder with `a.py` and `b.lua` marked MIT, `c.cs` marked `Apache-2.0 OR MIT`, an unmarked `d.py` and a `readme.txt`:

```
Output
1.3: ({'MIT': 2, 'Apache-2.0 OR MIT': 1}, ['d.py'])
```

### Chapter 2

All three solutions extend `World` in one subclass.

```python
from tinkerton3.ecs import World, TypeRegistry

class World2(World):
    def __init__(self, registry):
        super().__init__(registry)
        self.constraints = {}            # name -> (after, before)
        self.reg_order = []

    def add_system(self, name, fn, owner, after=(), before=()):
        self.constraints[name] = (set(after), set(before))
        self.reg_order.append((name, owner, fn))
        self._sort()

    def _sort(self):
        names = [n for n, _, _ in self.reg_order]
        edges = {n: set() for n in names}             # n -> systems that must run after n
        for n, (after, before) in self.constraints.items():
            for a in after:
                if a in edges: edges[a].add(n)
            for b in before:
                if b in edges: edges[n].add(b)
        indeg = {n: 0 for n in names}
        for n in names:
            for m in edges[n]:
                indeg[m] += 1
        order, ready = [], [n for n in names if indeg[n] == 0]
        while ready:
            ready.sort(key=names.index)              # keep registration order
            n = ready.pop(0)
            order.append(n)
            for m in edges[n]:
                indeg[m] -= 1
                if indeg[m] == 0:
                    ready.append(m)
        if len(order) < len(names):
            raise ValueError("cycle between systems: " + ", ".join(sorted(n for n in names if indeg[n] > 0)))
        info = {n: (o, f) for n, o, f in self.reg_order}
        self.systems = [(i, n, info[n][0], info[n][1]) for i, n in enumerate(order)]

    def unregister_owner(self, owner):
        self.reg_order = [s for s in self.reg_order if s[1] != owner]
        self.constraints = {n: c for n, c in self.constraints.items()
                            if n in {s[0] for s in self.reg_order}}
        self._sort()
        for type_id in [t for t, (_, o) in self.registry.types.items() if o == owner]:
            self.components.pop(type_id, None)
            del self.registry.types[type_id]     # 2.1: the registry must forget the types too

    def validate(self):
        problems = []
        for type_id, store in self.components.items():
            cls, owner = self.registry.types[type_id]
            for e, comp in store.items():
                if not isinstance(comp, cls):
                    problems.append((e, type_id, owner, type(comp).__name__))
        return problems
```

The test registers `render` (after physics), `physics`, and `burn` (after physics, before render); then tries a `loop` system that runs after render and before physics; then stores a wrong type under `fire:Heat`; then unloads the fire mod.

```
Output
2.2 order: ['physics', 'burn', 'render']
2.2 cycle between systems: burn, loop, physics, render
2.3: [(1, 'fire:Heat', 'fire', 'Pos')]
2.1 after unloading fire: ['physics', 'render'] ['base:Pos'] ['base:Pos']
```

For 2.1, the registry must forget the mod’s types as well, or a later reload of the mod fails with “already registered”. Any saved entity that still holds the removed component also needs handling, which is a save migration (second book, 11.5). For 2.2, the cycle message lists every system that could not be scheduled, which includes systems blocked behind the cycle as well as those in it; finding the exact cycle is a short depth-first search if you want a sharper message.

### Chapter 3

**3.1**

```python
def explain(reasons, wanted):
    """Turn the resolver's reasons into sentences: what each choice forces,
    then the line that failed, then a suggestion."""
    forced, ruled = [], []
    for line in reasons:
        s = line.strip()
        m = re.match(r"if (\S+) is (\S+):", s)
        if m:
            forced.append(f"{m[1]} {m[2]}")
        elif "is ruled out:" in s:
            ruled.append(s.split("is ruled out: ", 1)[1])
    parts = []
    if forced:
        parts.append("The only versions that fit the rest of your list are " + " and ".join(forced) + ".")
    for r in ruled:
        r = r.replace("your mod list requires", "you asked for")
        parts.append(r[0].upper() + r[1:] + ".")
    mods = sorted({f.split()[0] for f in forced} & set(wanted))
    if mods:
        parts.append(f"Try removing {' or '.join(mods)}, or relaxing the versions you asked for.")
    return " ".join(parts)
```

```
Output
3.1: The only versions that fit the rest of your list are oldmaps 0.9.0 and corelib 1.4.0. Corelib 1.4.0 is already chosen, but uikit 3.0.0 needs corelib ^2.0.0. You asked for uikit ^3.0.0. Try removing oldmaps, or relaxing the versions you asked for.
```

The suggestion names only mods the player chose. An early version of this solution suggested removing corelib, which the player never asked for.

**3.2 and 3.3**

```python
class Resolver2(Resolver):
    def __init__(self, index, prefer=None, **kw):
        super().__init__(index, **kw)
        self.prefer = {m: Version(v) for m, v in (prefer or {}).items()}

    def _rules_on(self, mod, chosen, reqs):
        rules = super()._rules_on(mod, chosen, reqs)
        # 3.2: an optional dependency of a chosen mod constrains `mod` only
        # if `mod` ends up installed, so it is a rule on mod's candidates.
        for other, ver in chosen.items():
            for dep, rng in self.index[other][ver].get("optional", {}).items():
                if dep == mod:
                    rules.append((Constraint(rng), f"{other} {ver}", "requires"))
        return rules

    def _candidates(self, mod, chosen, reqs):
        ok, blame = super()._candidates(mod, chosen, reqs)
        # 3.2: a candidate must also satisfy optional ranges it declares on
        # mods that are already chosen.
        for v in list(ok):
            for dep, rng in self.index[mod][v].get("optional", {}).items():
                if dep in chosen and not Constraint(rng).allows(chosen[dep]):
                    ok.remove(v); blame[v] = (f"{dep} {chosen[dep]}", "needs", Constraint(rng))
                    break
        # 3.3: try the locked version first, then newest first.
        if mod in self.prefer and self.prefer[mod] in ok:
            ok.remove(self.prefer[mod]); ok.insert(0, self.prefer[mod])
        return ok, blame
```

With `farming 1.0.0` declaring `"optional": {"betterui": "^2.0.0"}` and betterui available as 1.5.0 and 2.3.0, and with a lock that pins corelib 2.0.0:

```
Output
3.2 farming alone: {'farming': 1.0.0}
3.2 farming + betterui: {'betterui': 2.3.0, 'farming': 1.0.0}
3.2 farming + betterui 1.x: farming 1.0.0 is ruled out: betterui 1.5.0 is already chosen, but farming 1.0.0 needs betterui ^2.0.0
3.3 without lock: {'corelib': 2.1.0, 'uikit': 3.0.0}
3.3 with lock:    {'corelib': 2.0.0, 'uikit': 3.0.0}
```

An optional dependency never adds the mod by itself, but once both are present the range applies in both directions, which is why both methods change.

### Chapter 4

The three solutions share a subclass of `Layer` whose `scan` also returns opaque folders, a `ZipLayer`, and a `VFS2`.

```python
class Layer2(Layer):
    def scan(self):
        files, whiteouts = super().scan()
        opaque = {k[: -len("/.opaque")] for k in files if k.endswith("/.opaque")}
        files = {k: v for k, v in files.items() if not k.endswith("/.opaque")}
        return files, whiteouts, opaque

class ZipLayer(Layer2):
    def __init__(self, name, zip_path):
        super().__init__(name, zip_path)
        self.zf = zipfile.ZipFile(zip_path)
    def scan(self):
        files, whiteouts, opaque = {}, set(), set()
        for info in self.zf.infolist():
            if info.is_dir():
                continue
            rel = info.filename
            if rel.endswith(WHITEOUT):
                whiteouts.add(normalize(rel[: -len(WHITEOUT)]))
            elif rel.endswith("/.opaque"):
                opaque.add(normalize(rel[: -len("/.opaque")]))
            else:
                files[normalize(rel)] = "zip:" + rel        # a marker, not a disk path
        return files, whiteouts, opaque

class VFS2(VFS):
    def rebuild(self):
        self.table, self.history = {}, {}
        for layer in self.layers:
            files, whiteouts, opaque = layer.scan()
            for prefix in opaque:                           # hide everything below
                for key in [k for k in self.table if k.startswith(prefix + "/")]:
                    del self.table[key]
                    self.history.setdefault(key, []).append(f"{layer.name} (opaque folder)")
            for key in whiteouts:
                self.table.pop(key, None)
                self.history.setdefault(key, []).append(f"{layer.name} (deleted)")
            for key, real in files.items():
                self.table[key] = (layer, real)
                self.history.setdefault(key, []).append(layer.name)

    def open(self, path, mode="r"):
        key = normalize(path)
        if key in self.table and isinstance(self.table[key][0], ZipLayer) and "r" in mode:
            layer, real = self.table[key]
            data = layer.zf.read(real[len("zip:"):])
            return io.BytesIO(data) if "b" in mode else io.StringIO(data.decode("utf-8"))
        return super().open(path, mode)

def explain(vfs, path):
    key = normalize(path)
    steps = vfs.history.get(key, [])
    if not steps:
        return f"{path}: no layer provides this file"
    winner = vfs.table[key][0].name if key in vfs.table else None
    lines = [f"{path}:"] + [f"  {i + 1}. {s}" for i, s in enumerate(steps)]
    lines.append(f"  The game sees the copy from {winner}." if winner else "  The game sees no file: the last layer removed it.")
    return "\n".join(lines)
```

The test has a base with two maps and a logo, a total conversion that marks `maps/` opaque and adds `moon.map`, and a zip containing `UI/Logo.png`.

```
Output
4.1 maps: ['moon.map']
4.2: zipped logo
4.3: maps/forest.map:
  1. base
  2. total_conversion (opaque folder)
  The game sees no file: the last layer removed it.
ui/logo.png:
  1. base
  2. logo_mod
  The game sees the copy from logo_mod.
```

A production `ZipLayer` should also refuse archive entries with `..` or absolute paths, as the second book’s safe extraction did (14.2); `normalize` already raises an error for `..`.

### Chapter 5

**5.1** This is `merge_patch_paths` in `tinkerton3/platform.py`, listed in Chapter 15: recurse into objects, and every non-object value, including `null`, is a leaf path the patch writes.

**5.2**

```python
guarded = [{"op": "test", "path": "/items/bow", "value": {"damage": 5, "price": 35, "tags": ["ranged"]}},
           {"op": "replace", "path": "/items/bow", "value": {"damage": 9, "price": 80, "tags": ["ranged", "epic"]}}]
```

```
Output
5.2 on base: {'damage': 9, 'price': 80, 'tags': ['ranged', 'epic']}
5.2 after balance: test failed at /items/bow
```

**5.3**

```python
def diff_to_patch(old, new, path=""):
    if isinstance(old, dict) and isinstance(new, dict):
        ops = []
        for k in sorted(old):
            if k not in new:
                ops.append({"op": "remove", "path": f"{path}/{escape_token(k)}"})
        for k in sorted(new):
            p = f"{path}/{escape_token(k)}"
            if k not in old:
                ops.append({"op": "add", "path": p, "value": new[k]})
            else:
                ops += diff_to_patch(old[k], new[k], p)
        return ops
    if old == new and type(old) is type(new):
        return []
    return [{"op": "replace", "path": path, "value": new}]
```

Four round trips were checked, including keys containing `/` and `~`, a lengthened list (replaced whole), and the number 1 changing to `true`, which Python’s `==` would call equal:

```
Output
5.3: [{'op': 'remove', 'path': '/b/d'}, {'op': 'replace', 'path': '/b/c', 'value': 4}, {'op': 'add', 'path': '/e', 'value': [1]}]
5.3: [{'op': 'remove', 'path': '/t~0'}, {'op': 'replace', 'path': '/x~1y', 'value': 2}] | all 4 round trips ok
```

### Chapter 6

All three are changes to `poll` in a subclass.

```python
class ModHost2(ModHost):
    def __init__(self, poll_every=1):
        super().__init__()
        self.poll_every, self.tick_no = poll_every, 0

    def tick_end(self):                        # 6.2: called once per tick
        self.tick_no += 1
        if self.tick_no % self.poll_every == 0:
            self.poll()

    def poll(self):
        for name, m in self.mods.items():
            digest = _digest(m["path"])
            if digest == m["digest"]:
                continue
            m["digest"] = digest
            old, gen = m["module"], m["generation"] + 1
            try:
                new = self._load_module(name, m["path"], gen)
                if hasattr(old, "export_state"):
                    state = copy.deepcopy(old.export_state())       # 6.1
                    new.import_state(state, getattr(old, "STATE_VERSION", 1))
            except Exception as e:
                self.log.append(f"reload of {name} failed: {type(e).__name__}: {e}")
                continue
            m["module"], m["generation"] = new, gen
            if hasattr(old, "on_unload"):                          # 6.3
                old.on_unload()
            self.log.append(f"reloaded {name} as generation {gen}")
```

The test’s new generation sets `kills` to -1 in the state it receives and then raises an error; then a correct version is written and the host polls every 10 ticks.

```
Output
6.1 old state after failed import: {'kills': 3} | reload of m failed: ValueError: bad migration
6.2 after 9 more ticks, generation 1
6.2 after the 10th, generation 2
6.3: ['unregistered gen 1']
6.2 one poll of 200 unchanged files: 1.0 ms
```

The timing depends on the machine and file system; on this machine hashing 200 small files took about a millisecond, but large script files or a slow disk can make per-tick polling noticeable, which is why `poll_every` exists.

### Chapter 7

```python
class ScriptMod2(B.ScriptMod):
    def __init__(self, name, source, api, memory_limit=4_000_000, load_budget=100_000):
        self.name = name
        self.lua = lua54.LuaRuntime(max_memory=memory_limit, register_eval=False,
                                    unpack_returned_tuples=True)
        g = self.lua.globals()
        self.run = self.lua.execute(B.RUNNER, B.STEP)
        env = self.lua.table()
        for k in B.SAFE_GLOBALS:
            env[k] = g[k]
        env["yield"] = g.coroutine["yield"]
        env["api"] = self.lua.table_from(api)
        loader = self.lua.eval("function(src, env) return load(src, '=mod', 't', env) end")
        result = loader(source, env)
        if isinstance(result, tuple):
            raise SyntaxError(f"{name}: {result[1]}")
        co, status, used = self.run(None, result, load_budget)      # 7.1
        if status != "done":
            raise RuntimeError(f"{name} failed to load: {status}")
        self.env, self.on_tick = env, env["on_tick"]
        self.pending, self.strikes, self.disabled = None, 0, False
        self.used, self.ms, self.ticks = 0, 0.0, 0

class Scheduler2(B.Scheduler):
    def __init__(self, guaranteed=10_000, pool=200_000, max_strikes=3):
        super().__init__(budget=guaranteed, max_strikes=max_strikes)
        self.guaranteed, self.pool = guaranteed, pool

    def tick(self, n):                                              # 7.3
        pool_left = self.pool
        for m in self.mods:
            if m.disabled:
                continue
            allowance = self.guaranteed + pool_left
            t0 = time.perf_counter()
            co, status, used = m.run(m.pending, m.on_tick, allowance)
            m.ms += (time.perf_counter() - t0) * 1000
            m.used += used; m.ticks = getattr(m, "ticks", 0) + 1
            m.last = used
            pool_left -= max(0, used - self.guaranteed)
            m.pending = co
            if status not in ("done", "yielded"):
                m.strikes += 1
                self.events.append(f"tick {n}: {m.name}: {status}")
                if m.strikes >= self.max_strikes:
                    m.disabled = True

    def report(self):                                               # 7.2
        rows = sorted(self.mods, key=lambda m: -m.used / max(m.ticks, 1))
        return [f"{m.name:8} avg {m.used // max(m.ticks, 1):>7} instr/tick  {m.ms:6.1f} ms  "
                f"strikes {m.strikes}  {'disabled' if m.disabled else 'running'}" for m in rows]
```

The test loads a mod whose top-level code loops forever, then runs a busy mod (about 150,000 instructions a tick) and a quiet one (about 4,000), and on the second tick adds a hog (about 400,000) at the front of the queue.

```
Output
7.1: slowload failed to load: instruction budget exceeded
7.3 tick 1: {'busy': 151000, 'quiet': 4000} []
7.3 tick 2: {'hog': 210000, 'busy': 10000, 'quiet': 4000} ['tick 2: hog: instruction budget exceeded', 'tick 2: busy: instruction budget exceeded']
7.2:
hog      avg  210000 instr/tick     0.9 ms  strikes 1  running
busy     avg   80500 instr/tick     0.7 ms  strikes 1  running
quiet    avg    4000 instr/tick     0.0 ms  strikes 0  running
```

On tick 1 the busy mod used the shared pool, as intended, and the quiet mod still had its guarantee. Tick 2 shows the weakness of first come, first served: the hog, first in line, drained the whole pool, so the busy mod got only its guaranteed 10,000 and failed, though the quiet mod was unaffected. Rotating the order each tick, or capping any one mod’s share of the pool, fixes that. Milliseconds depend on the machine.

### Chapter 8

```python
# 8.1
def assemble(m, store):
    out = bytearray()
    for i, h in enumerate(m["chunks"]):
        data = store.get(h)
        if data is None or hashlib.sha256(data).hexdigest() != h:
            raise ValueError(f"chunk {i} ({h[:12]}) is missing or corrupt")
        out += data
    if len(out) != m["size"]:
        raise ValueError("size mismatch")
    return bytes(out)

# 8.2
for mn in (256, 1024, 2048):
    c1, c2 = chunk_cdc(v1, min_size=mn), chunk_cdc(v2, min_size=mn)
    have = {hashlib.sha256(c).hexdigest() for c in c1}
    sizes = {hashlib.sha256(c).hexdigest(): len(c) for c in c2}
    need, nbytes = plan_update(have, manifest("b", "2", c2), sizes)
    print(f"8.2 min={mn:5}: chunks={len(c2):4} avg={len(v2)//len(c2):5} B download={nbytes/1e3:5.1f} KB")

# 8.3
class Launcher:
    def __init__(self):
        self.pinned = {}                 # mod name -> raw public key bytes
    def accept(self, m, sig, public_key):
        raw = public_key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        pinned = self.pinned.setdefault(m["name"], raw)
        if raw != pinned:
            raise PermissionError(f"{m['name']} is signed by a different key than the first install")
        public_key.verify(sig, canonical(m))     # raises InvalidSignature
        return True
```

The test reuses Chapter 8’s two versions, corrupts one chunk in a copy of the store, and signs an update first with the author’s key and then with another key.

```
Output
8.1 rebuilt identical: True
8.1: chunk 5 (fd2e82caa351) is missing or corrupt
8.2 min=  256: chunks= 442 avg= 4525 B download= 38.4 KB
8.2 min= 1024: chunks= 376 avg= 5319 B download= 38.9 KB
8.2 min= 2048: chunks= 313 avg= 6390 B download= 40.1 KB
8.3 first install: True
8.3 update, same key: True
8.3: bigmod is signed by a different key than the first install
```

For 8.2, a larger minimum size means fewer, bigger chunks: a smaller manifest and fewer requests, but slightly more data downloaded around each edit, and slightly less deduplication. A smaller minimum is the reverse, and also costs more boundary checks. Values around the target average divided by four are a common choice. Real launchers also need a way for the author to rotate keys deliberately, for example an update signed by both the old and the new key.

### Chapter 9

```python
# 9.1
def cached(fails):
    seen, stats = {}, {"calls": 0, "repeats": 0}
    def wrapper(enabled):
        stats["calls"] += 1
        key = frozenset(enabled)
        if key in seen:
            stats["repeats"] += 1
        else:
            seen[key] = fails(enabled)
        return seen[key]
    return wrapper, stats

# 9.2
def bisect_mods2(mods, deps, fails):
    """fails() returns True, False, or None for 'cannot test this subset'."""
    suspects, tests = topo_order(mods, deps), 0
    while len(suspects) > 1:
        k = len(suspects) // 2
        while k >= 1:
            prefix = suspects[:k]
            tests += 1
            result = fails(closure(prefix, deps))
            if result is not None:
                break
            k -= 1                                   # try a slightly smaller prefix
        else:
            return None, suspects, tests             # no progress possible
        suspects = prefix if result else suspects[k:]
    return suspects[0], [], tests

# 9.3
def pack_diff(old, new):
    o, n = old["mods"], new["mods"]
    return {"added": sorted(set(n) - set(o)), "removed": sorted(set(o) - set(n)),
            "changed": {m: (o[m]["version"], n[m]["version"])
                        for m in sorted(set(o) & set(n)) if o[m]["version"] != n[m]["version"]}}

def bisect_update(old, new, fails):
    """Start from the old pack and apply halves of the changes until one
    change alone is left. Assumes one change causes the break."""
    d = pack_diff(old, new)
    changes = [(m, "add") for m in d["added"]] + [(m, "remove") for m in d["removed"]] + \
              [(m, "change") for m in d["changed"]]
    def build(subset):
        pack = {m: v["version"] for m, v in old["mods"].items()}
        for m, kind in subset:
            if kind == "remove":
                pack.pop(m)
            else:
                pack[m] = new["mods"][m]["version"]
        return pack
    tests = 0
    while len(changes) > 1:
        half = changes[: len(changes) // 2]
        tests += 1
        changes = half if fails(build(half)) else changes[len(half):]
    return changes[0], tests
```

For 9.2, the test makes `mod19` untestable without `mod20` and puts the culprit at `mod17`, so one prefix ends between them. For 9.3, the update changes five mods, removes one and adds one, and `m7`’s new version is the culprit.

```
Output
9.1: 130 calls, 58 repeats, 72 real launches
9.2: ('mod17', [], 7) | untestable subsets skipped: 1
9.3 diff: {'added': ['extra'], 'removed': ['m4'], 'changed': {'m1': ('1.0.0', '1.1.0'), 'm3': ('1.0.0', '1.1.0'), 'm5': ('1.0.0', '1.1.0'), 'm7': ('1.0.0', '1.1.0'), 'm9': ('1.0.0', '1.1.0')}}
9.3 culprit: (('m7', 'change'), 3)
```

Caching saved 58 of ddmin’s 130 launches, almost half. `bisect_update` is far cheaper than bisecting the whole pack because only the seven changes are suspects. A real version must also respect dependencies between the changes, for example an added library that a changed mod needs, by applying the closure of each half as Chapter 9 does.

### Chapter 10

```python
# 10.1
def blame2(frames, module_owner, never_blame=frozenset()):
    for f in frames:
        owner = module_owner.get(f.split("!")[0])
        if owner and owner not in never_blame:
            return owner
    return "game"

# 10.2
def rate_by_version(reports, owner, installs_by_version):
    counts = {}
    for r in reports:
        v = r["mods"].get(owner)
        if v:
            counts[v] = counts.get(v, 0) + 1
    return {v: round(1000 * c / installs_by_version[v], 1) for v, c in sorted(counts.items())}

# 10.3
def regressions(today, yesterday, factor=2.0):
    before = {r["signature"]: r["rate"] for r in yesterday}
    out = []
    for r in today:
        old = before.get(r["signature"])
        if old is None:
            out.append(f"new: {r['signature']} ({r['rate']:.1f}/1k)")
        elif r["rate"] >= factor * old:
            out.append(f"up {r['rate'] / old:.1f}x: {r['signature']}")
    return out
```

```
Output
10.1 without never_blame: hooklib
10.1 with never_blame:    game
10.2: {'2.2.1': 12.8, '2.3.0': 16.5}
10.3: ['up 2.2x: A', 'new: C (0.5/1k)']
```

In 10.1 the stack is a crash in the game’s save code with a hook library’s frame lower down; with the hook library excluded, the crash is correctly left with the game. In 10.2, BetterUI 2.3.0 does crash more often per player than 2.2.1, 16.5 against 12.8 per thousand, but the gap is far smaller than the raw counts, 198 against 102, suggested.

### Chapter 11

```python
# 11.1
def weighted_similarity(a, b, weights):
    keys = set(a) | set(b)
    total = sum(weights.get(k, 1) for k in keys)
    return sum(weights.get(k, 1) for k in keys if a.get(k) == b.get(k)) / total

# 11.2
class RenameCalls2(RenameCalls):
    def visit_Call(self, node):
        f = node.func
        rule = None
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "api":
            rule = self.rules.get(f.attr)
        node = super().visit_Call(node)
        if rule:
            drop = set(rule.get("drop_kwargs", ()))
            node.keywords = [k for k in node.keywords if k.arg not in drop]
            if "move_to" in rule:                       # api.get_item -> api.items.get
                node.func = ast.parse(rule["move_to"], mode="eval").body
        return node

# 11.3
ID = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)+$")
def check_references(obj, valid, path=""):
    bad = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}/{escape_token(k)}"
            if ID.match(k) and k not in valid:
                bad.append((p + " (key)", k))
            bad += check_references(v, valid, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad += check_references(v, valid, f"{path}/{i}")
    elif isinstance(obj, str) and ID.match(obj) and obj not in valid:
        bad.append((path, obj))
    return bad
```

```
Output
11.1 plain: 0.75 weighted: 0.83
11.2: x = api.items.get('sword') | api.log('hi', level='warn')
11.3: [('/loot/magic_dust (key)', 'magic_dust')]
```

The id pattern in 11.3 requires at least one underscore, so single words such as `stick` are not treated as ids; a real platform should check against its registries instead of guessing from the shape of a string.

### Chapter 12

**12.1**

```python
def identify_verbose(root, known):
    best = None
    for release, files in known.items():
        wrong = []
        for p, h in files.items():
            full = os.path.join(root, p)
            if not os.path.exists(full):
                wrong.append(f"{p} is missing")
            elif short_hash(full) != h:
                wrong.append(f"{p} is from a different version")
        if not wrong:
            return release, []
        if best is None or len(wrong) < len(best[1]):
            best = (release, wrong)
    return None, [f"closest to {best[0]}: " + "; ".join(best[1])]
```

```
Output
12.1: (None, ['closest to 1.0: data/sounds.pak is from a different version'])
```

**12.2**

```python
def golden_test(run_engine, recordings):
    report = []
    for name, rec in recordings.items():
        got = run_engine(rec["input"])
        for tick, (a, b) in enumerate(zip(rec["output"], got)):
            if a != b:
                report.append(f"{name}: first difference at tick {tick}: original {a}, ours {b}")
                break
        else:
            if len(got) != len(rec["output"]):
                report.append(f"{name}: lengths differ ({len(rec['output'])} vs {len(got)})")
    return report
```

Tested with a toy engine in which `jump` moves 3 instead of the original’s 2:

```
Output
12.2: ['parkour: first difference at tick 1: original 3, ours 4']
```

**12.3** A good answer covers four points in plain words: that the project is a free, open-source engine that runs *Hollow Keep*; that players need their own copy of the original game, whose files it reads and never distributes; that it is an independent fan project, not made, approved or supported by the game’s publisher; and where to report bugs, which is the project and not the publisher.

### Chapter 13

**13.1** In `check`, skip a commit before testing its sign-off when its author email is in the allow list: `if email.lower() in allow_bots: continue`, with the list read from a `--allow-bots` argument split on commas.

**13.2**

```python
def owners_for(rules, changed):
    need = set()
    for path in changed:
        owners = None
        for pattern, who in rules:                     # last match wins
            if fnmatch.fnmatch(path, pattern):
                owners = who
        need |= set(owners or [])
    return sorted(need)

rules = [("*", ["@lead"]), ("quests/*", ["@quest-team"]), ("quests/main/*", ["@story-lead"]),
         ("*.png", ["@art"])]
```

```
Output
13.2: ['@art', '@lead', '@quest-team', '@story-lead']
```

Python’s `fnmatch` lets `*` match slashes, which GitHub’s own pattern syntax treats differently, so a real router should implement GitHub’s rules exactly or call a library that does.

**13.3** A good checklist includes, before: feature freeze announced, version numbers bumped, changelog written for players, migrations tested against the save library, smoke tests passed on the popular packs, translations updated; release day: build from a clean checkout, sign the manifest and publish it with its chunks, update the index, post the announcement; after: watch the crash triage dashboard for new signatures, answer the first wave of reports, and hold a short retrospective.

### Chapter 14

These exercises are research and writing. For 14.1, check that every claim has a link to the publisher’s own page and a date. For 14.2, make sure the agreement covers what happens when someone leaves *with* work in progress, which is the most common source of disputes. For 14.3, a strong entry opens with the mod’s name, audience and the reader’s role in one sentence, then gives one hard problem solved and its result in numbers.

### Chapter 15

```python
def folder_hash(folder):
    h = hashlib.sha256()
    for dirpath, _, names in sorted(os.walk(folder)):
        for n in sorted(names):
            p = os.path.join(dirpath, n)
            h.update(os.path.relpath(p, folder).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()[:16]

class Platform2(P.Platform):
    def __init__(self, install, game_version="1.4.2"):
        super().__init__(install)
        self.game_version = game_version

    def resolve(self, wanted):
        index, folders = P.scan_mods(os.path.join(self.install, "mods"))
        index["game"] = {self.game_version: {}}               # 15.1: the game is a mod with one version
        return Resolver(index).resolve(wanted), folders

    def write_lock(self, solution, folders):                  # 15.2
        lock = {"lock_version": 1, "game": self.game_version, "mods": {
            m: {"version": str(v), "sha256": folder_hash(folders[(m, str(v))])}
            for m, v in solution.items() if m != "game"}}
        with self.vfs_open_overwrite("modpack.lock") as f:
            json.dump(lock, f, indent=1)
        return lock

    def vfs_open_overwrite(self, name):
        p = os.path.join(self.install, "overwrite", name)
        return open(p, "w")

    def start_locked(self, lock):
        wanted = {m: "=" + e["version"] for m, e in lock["mods"].items()}
        solution, folders = self.resolve(wanted)
        for m, e in lock["mods"].items():
            if (m, e["version"]) not in folders:
                raise FileNotFoundError(f"{m} {e['version']} is locked but not installed")
            if folder_hash(folders[(m, e["version"])]) != e["sha256"]:
                raise ValueError(f"{m} {e['version']} differs from the locked copy")
        return solution
```

For 15.3, script errors from the scheduler’s events become crash reports, with each script’s file mapped to its mod:

```python
reports = []
for ev in sched.events:
    m = re.match(r"tick (\d+): (\w+): mod:(\d+): (.*) \(strike", ev)
    if m:
        tick, name, line, msg = m.groups()
        reports.append({"user": 1, "mods": {name: "1.0.0"},
                        "stack": f"#0 {name}.lua!on_tick [{name}.lua:{line}]\n#1 game!Scheduler::tick"})
owner = {f"{n}.lua": n for n in mods}
for row in triage(reports, owner, {"game": 1000, "buggy": 10, "steady": 10}):
    print("15.3:", row["blame"], row["count"], "crashes |", row["signature"])
```

The test adds an `oldui` mod that requires `game <1.4.0`, edits balance’s patch after locking, and runs a buggy script that indexes a nil value.

```
Output
15.1: {'archery': '0.4.0', 'balance': '1.1.0', 'corelib': '2.0.0'}
15.1: game 1.4.2 is ruled out: oldui 1.0.0 requires game <1.4.0
15.2 lock: {'archery': '0.4.0', 'balance': '1.1.0', 'corelib': '2.0.0'}
15.2 locked start: {'archery': '0.4.0', 'balance': '1.1.0', 'corelib': '2.0.0'}
15.2: balance 1.1.0 differs from the locked copy
15.3: buggy 3 crashes | buggy.lua!on_tick | game!Scheduler::tick
15.3 first error: tick 1: buggy: mod:3: attempt to index a nil value (local 't') (strike 1)
```

All Tinkerton 3 scripts are loaded under the chunk name `mod`, which is why the error says `mod:3`. Giving each script its own chunk name, such as `=buggy.lua`, would put the file name in Lua’s own tracebacks and remove the need to rebuild it from the event.

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| Backjumping | In a search, returning straight to the most recent decision that caused a failure, skipping decisions that did not |
| Blame | The mod a crash is attributed to, usually the first mod frame on the stack |
| Bisection | Finding a culprit by repeatedly testing half of the suspects |
| Chunk | A piece of a file stored and fetched under its hash |
| Codemod | A program that rewrites source code mechanically by transforming its syntax tree |
| Content-defined chunking | Choosing chunk boundaries from the content, so that edits move only nearby boundaries |
| Copy-up | Copying a lower-layer file to the writable layer before changing it |
| Delta debugging (ddmin) | Reducing a failing input to a subset from which no single element can be removed |
| DCO | Developer Certificate of Origin: a contributor’s statement that they may submit their work under the project’s licence |
| ECS | Entity-component-system: entities are ids, components are data, systems are functions over components |
| Hot reload | Replacing code in a running program while keeping its state |
| JSON Merge Patch | RFC 7396: a partial document whose members replace the target’s, with `null` deleting |
| JSON Patch | RFC 6902: a list of add, remove, replace, move, copy and test operations |
| JSON Pointer | RFC 6901: a string such as `/items/bow/damage` naming a location in a JSON document |
| Keyed list merge | Merging lists of records by an id field rather than by position |
| Lockfile | A record of the exact versions and hashes that were installed |
| Manifest | A signed list of a mod version’s chunk hashes and size |
| Opaque directory | A directory in an upper layer that hides everything below it in lower layers |
| Rate | Crashes per thousand installs, the fair way to compare mods of different popularity |
| Reimplementation | A new engine written to run an existing game’s data |
| Safe point | A moment when no mod code is running and the world is consistent, such as between ticks |
| Signature (crash) | A short string computed from a crash report so that reports of the same bug match |
| Source port | An engine carried forward from its released source code |
| SPDX identifier | A standard short name for a licence, written in a source file comment |
| Three-way merge | Merging two edits of a common base, keeping both where they do not conflict |
| Virtual file system (VFS) | One view of files assembled from a stack of read-only layers and a writable layer |
| Whiteout | A marker in an upper layer that hides a file in lower layers |

## Appendix C: Checklists

### Before building on a game

- [ ] Official SDK, API or documented formats checked first
- [ ] Analysis limited to what interoperability needs, and recorded
- [ ] The game’s licence and modding policy read, with the date
- [ ] No game code or assets shipped
- [ ] Code licence and art licence chosen separately

### A mod platform release

- [ ] Resolver explains every failure in words a player understands
- [ ] VFS conflict report visible to players
- [ ] Data patches checked for overlaps; conflicts reported with the winner
- [ ] Script budgets enforced and per-mod costs shown
- [ ] Manifests and index signed; keys pinned by the launcher
- [ ] Crash reporting asks consent and strips personal data

### A game update

- [ ] Data and API diffs published to mod authors
- [ ] Rename mapping reviewed by a person and published as a file
- [ ] Data mods ported automatically; unresolved references flagged
- [ ] Codemods run and pull requests opened, not silent changes
- [ ] Smoke tests run on popular packs
- [ ] Compatibility recorded in the index

### Leading a team

- [ ] Public roadmap with small, playable milestones
- [ ] CODEOWNERS and a review checklist in place
- [ ] Sign-off, licence and size checks automated in CI
- [ ] Release checklist kept in the repository
- [ ] Two people able to do every critical job

## Appendix D: Tinkerton 3 Listings

Every module of the `tinkerton3` package is listed in full in the chapter that introduces it, and every demonstration script is listed beside its output.

| Module | What it does | Listed in |
| --- | --- | --- |
| `tinkerton3/ecs.py` | Type registry with namespaces and owners; entity-component world with ordered systems | Chapter 2 (2.3) |
| `tinkerton3/semver.py` | Semantic versions and constraints with caret, tilde, ranges and alternatives | Chapter 3 (3.2) |
| `tinkerton3/resolve.py` | Backtracking resolver with backjumping, explanations and lockfiles | Chapter 3 (3.4) |
| `tinkerton3/vfs.py` | Layered virtual file system with whiteouts, copy-on-write and conflict history | Chapter 4 (4.3) |
| `tinkerton3/patch.py` | JSON Pointer, JSON Patch, Merge Patch, keyed list merge, conflict detection, three-way merge | Chapter 5 (5.3) |
| `tinkerton3/reload.py` | Hot reload host with safe points and state handover | Chapter 6 (6.3) |
| `tinkerton3/budget.py` | Budgeted Lua script mods: instruction hook, memory cap, coroutines, strikes | Chapter 7 (7.4) |
| `tinkerton3/cdc.py` | Gear-based content-defined chunking, manifests, update planning, canonical bytes for signing | Chapter 8 (8.3) |
| `tinkerton3/bisect.py` | Dependency closure, topological order, dependency-aware bisection, ddmin | Chapter 9 (9.3) |
| `tinkerton3/triage.py` | Crash report parsing, signatures, blame and rate-based ranking | Chapter 10 (10.4) |
| `tinkerton3/port.py` | Data diffs, rename detection, id remapping, API diffs, codemods | Chapter 11 (11.4) |
| `tinkerton3/platform.py` | The platform that joins them all | Chapter 15 (15.2) |

The package was tested with Python 3.13 and needs `lupa` for Chapter 7 and Chapter 15, and `cryptography` for Chapter 8. Create an empty `tinkerton3/__init__.py` beside the modules.

## Appendix E: Resources

These are the pages the book relies on, all opened and read in December 2026.

### Standards and specifications

- [Semantic Versioning 2.0.0](https://semver.org/)
- [RFC 6901: JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901.html)
- [RFC 6902: JSON Patch](https://www.rfc-editor.org/rfc/rfc6902.html)
- [RFC 7396: JSON Merge Patch](https://www.rfc-editor.org/rfc/rfc7396.html)
- [RFC 8032: Edwards-Curve Digital Signature Algorithm (EdDSA)](https://datatracker.ietf.org/doc/html/rfc8032)
- [Developer Certificate of Origin 1.1, as published by GitLab](https://docs.gitlab.com/legal/developer_certificate_of_origin/)

### Papers and algorithms

- Natalie Weizenbaum, [PubGrub: Next-Generation Version Solving](https://nex3.medium.com/pubgrub-next-generation-version-solving-2fb6470504f) (2018)
- Andrew Tridgell and Paul Mackerras, [The rsync algorithm](https://rsync.samba.org/tech_report/)
- Wen Xia et al., [FastCDC: A Fast and Efficient Content-Defined Chunking Approach for Data Deduplication](https://www.usenix.org/conference/atc16/technical-sessions/presentation/xia), USENIX ATC 2016
- Andreas Zeller and Ralf Hildebrandt, [Simplifying and Isolating Failure-Inducing Input](https://www.st.cs.uni-saarland.de/papers/tse2002/), IEEE Transactions on Software Engineering 28(2), 2002

### Tools and documentation

- [Linux overlay filesystem documentation](https://docs.kernel.org/6.11/filesystems/overlayfs.html)
- [usvfs, the virtual file system used by Mod Organizer 2](https://github.com/isanae/usvfs) (fork of the ModOrganizer2 project)
- [Lua 5.4 source: ldblib.c](https://lua.org/source/5.4/ldblib.c.html) and [Lua 5.4 Reference Manual](https://www.lua.org/manual/5.4/manual.html)
- [Wasmtime fuel example](https://docs.rs/crate/wasmtime-cli/44.0.0/source/examples/fuel.rs) and [Wasmtime resource limits source](https://docs.wasmtime.dev/api/src/wasmtime/runtime/limits.rs.html)
- [Git: git-bisect](https://git-scm.com/docs/git-bisect) and [Git: the --signoff option](https://code.googlesource.com/git/+/HEAD/Documentation/signoff-option.adoc)
- [GitHub Docs: About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [Sentry: Issue grouping](https://docs.sentry.io/concepts/data-management/event-grouping/)
- [LibCST](https://github.com/Instagram/LibCST)

### Law and platform terms

- [Directive 2009/24/EC, Article 6 (Decompilation)](https://www.legislation.gov.uk/eudr/2009/24/article/6)
- [17 U.S.C. section 1201](https://www.law.cornell.edu/uscode/text/17/1201)
- [Minecraft Usage Guidelines](https://minecraft.net/usage-guidelines)
- [Roblox Developer Exchange](https://create.roblox.com/docs/production/monetization/developer-exchange)
- [Fortnite: Introducing the Creator Economy 2.0](https://www.fortnite.com/news/introducing-the-creator-economy-2-0)
- [Game Developer: Bethesda relaunches paid mod store for Skyrim Special Edition](https://www.gamedeveloper.com/business/bethesda-relaunches-paid-mod-store-for-i-skyrim-special-edition-i-) (December 2023)

### Engine projects and history

- [id Tech 3 (Wikipedia)](https://en.wikipedia.org/wiki/Id_Tech_3) and [id Software’s Quake III Arena repository](https://github.com/id-Software/Quake-III-Arena)
- [OpenMW (Wikipedia)](https://en.wikipedia.org/wiki/OpenMW)
- [OpenRA on GitHub](https://github.com/OpenRA)
- [PC Gamer: Counter-Strike 1.0 was released 20 years ago today](https://pcgamer.com/counter-strike-10-was-released-20-years-ago-today)
- [Defense of the Ancients (Wikipedia)](https://en.wikipedia.org/wiki/DotA)
- [DayZ (mod) (Wikipedia)](<https://en.wikipedia.org/wiki/DayZ_(mod)>)

## Appendix F: What Was and Was Not Run

| Chapter | Run | Not run, and why |
| --- | --- | --- |
| 1 | Exercise 1.3 licence report | Legal discussion only |
| 2 | ECS world and registry; all three exercises | None |
| 3 | Semantic versions, resolver, backjumping comparison, lockfile; all three exercises | None |
| 4 | VFS with case folding, whiteouts and overwrite layer; all three exercises | None |
| 5 | Patch engine against RFC 6901’s example table and cases built from RFC 6902 and RFC 7396 examples; game data demo; exercises 5.2 and 5.3 | Exercise 5.1 points to `merge_patch_paths`, which runs in Chapter 15 |
| 6 | Hot reload session; all three exercises | None |
| 7 | Budget scheduler in Lua 5.4 through lupa 2.9; all three exercises | Wasmtime is described from its documentation, not run |
| 8 | Chunking comparison and Ed25519 signing with cryptography 50; all three exercises | None |
| 9 | Bisection, naive bisection, ddmin; all three exercises | Real game launches are simulated by functions |
| 10 | Triage on 520 generated reports; all three exercises | Symbolication of native crash dumps is described, not run |
| 11 | Data diff, rename detection, remapping, API diff, codemod; all three exercises | LibCST is described, not run |
| 12 | Release detection; exercises 12.1 and 12.2 | Exercise 12.3 is writing |
| 13 | Sign-off checker on a test Git repository; exercise 13.2 | Exercise 13.1 is described in words; 13.3 is writing |
| 14 | None | Research and writing only |
| 15 | Full platform session; all three exercises | None |

All Python was run with Python 3.13 on Linux. Output is shown exactly as printed, except that temporary folder names and Git commit ids differ on every run. Timings in milliseconds depend on the machine.
