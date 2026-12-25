# Appendix A: Exercise Solutions


Every code solution below was run, and its output is shown. The solutions live in a `solutions/` folder beside the `tinkerton3` package and import from it. Where an exercise asks for writing rather than code, the solution gives a model answer or the points a good answer covers.

## Chapter 1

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

## Chapter 2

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

## Chapter 3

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

## Chapter 4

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

## Chapter 5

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

## Chapter 6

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

## Chapter 7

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

## Chapter 8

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

## Chapter 9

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

## Chapter 10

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

## Chapter 11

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

## Chapter 12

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

## Chapter 13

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

## Chapter 14

These exercises are research and writing. For 14.1, check that every claim has a link to the publisher’s own page and a date. For 14.2, make sure the agreement covers what happens when someone leaves *with* work in progress, which is the most common source of disputes. For 14.3, a strong entry opens with the mod’s name, audience and the reader’s role in one sentence, then gives one hard problem solved and its result in numbers.

## Chapter 15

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
