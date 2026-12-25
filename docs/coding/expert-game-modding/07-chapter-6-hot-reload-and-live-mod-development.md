# Chapter 6: Hot Reload and Live Mod Development


A mod author’s working day is a loop: change code, restart the game, load a save, walk to the place where the code runs, look. On a large game the restart alone can take minutes. **Hot reload** replaces new code in a running game, keeping its state, and it can turn a two-minute loop into a two-second one. It is also one of the easiest features to build badly. This chapter builds a host that reloads script mods safely and explains the three rules that make it safe.

## 6.1 Why naive reloading breaks

The obvious approach in Python is `importlib.reload(module)`, and most languages have something like it. It re-runs the module’s code in the same module object. The trouble is everything else that still refers to the old code.

- **Old references survive.** Anything that saved a function, class or object from the old module, such as an event handler registered with the game, keeps pointing at the old version.
- **State is wiped or duplicated.** Re-running module code resets module-level variables, so a mod’s counters return to zero; or, if the code guards against that, old and new state live side by side.
- **A broken file breaks the game.** If the new code has a syntax error, the module may be left half-initialised.

Engines that support hot reload well, for example in their scripting layers, deal with all three explicitly. So does Tinkerton 3.

## 6.2 Three rules

1. **Reload only at a safe point.** Never swap code while it is running. In a game, the safe point is between ticks: no mod code is on the call stack, and the world is consistent.
2. **Load the new code beside the old.** Build a fresh module under a new name. The old one keeps running until the new one has loaded and accepted the state. If anything fails, discard the new one and carry on.
3. **Hand state over explicitly.** The old code exports its state as plain data; the new code imports it and says which version of the state layout it is reading. This is the save migration idea from the second book (Chapter 11) applied to a reload, and for the same reason: the shape of the data may have changed.

## 6.3 A reloading host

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

## 6.4 A reload session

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

## 6.5 What hot reload cannot do

- **Undo side effects.** If generation 1 spawned a hundred monsters, generation 2 inherits them. Reload is for code, not for world state; offer a separate “reset” command for the latter.
- **Reload what the engine compiled.** Native code, shaders compiled at load, and data already turned into engine structures need their own reload paths. Data reload is often easier than code reload: re-read the files through the VFS and re-apply the patches of Chapter 5.
- **Protect state from the new code.** In this host, `export_state` returns the live dictionary, so a new `import_state` that changes it and then fails would leave the old generation’s state changed too. Exercise 6.1 fixes that.

## 6.6 Hot reload in a team

A reload host is a development tool. Turn it off in release builds, or at least behind a developer setting: players do not need it, and watching files costs time. For a team, combine it with the VFS so that each developer’s working copy is a mod layer above the release build, and a reload picks up their files without touching anyone else’s.

## Exercises

1. Make state handover safe: deep-copy the exported state before giving it to `import_state`, so a failed import cannot damage the old generation’s state. Write a test in which `import_state` changes the state and then raises an exception.
2. Add a `reload_requested` flag and a `poll_every(n)` option so that the host checks files only every n ticks, and measure how much time `poll` takes with 200 mod files.
3. Extend the host so that a mod may define `on_unload()` on the old generation, called after the new generation has accepted the state, to unregister event handlers it registered directly with the game.
