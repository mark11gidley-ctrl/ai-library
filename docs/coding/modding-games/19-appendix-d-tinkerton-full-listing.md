# Appendix D: Tinkerton Full Listing


The complete loader used throughout the book. Save it as `tinkerton.py` beside a `base` folder (Chapter 3 lists `base/items.json`) and a `mods` folder (sample mods appear in Chapters 4 and 6).

```python
"""Tinkerton: a tiny moddable crafting game used throughout the book.

It shows, in about 250 lines, what every mod loader does:
discover mods, read manifests, check versions and dependencies,
sort a load order, merge data, apply patches, and report conflicts.

Run:  python3 tinkerton.py            (loads base data and every mod in ./mods)
      python3 tinkerton.py --no-mods  (base game only)
"""
import json
import re
import sys
from pathlib import Path

GAME_VERSION = "1.2.0"
HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- versions
def parse_version(text):
    """'1.2.3' -> (1, 2, 3). Missing parts count as 0."""
    parts = [int(p) for p in text.strip().split(".")]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def satisfies(version, constraint):
    """True if version meets every comma-separated rule in constraint.

    Supports: *, 1.2.3, =1.2.3, >=, >, <=, <, ^1.2 (same major), ~1.2.3 (same minor).
    """
    v = parse_version(version)
    for rule in constraint.split(","):
        rule = rule.strip()
        if rule in ("", "*"):
            continue
        m = re.fullmatch(r"(>=|<=|>|<|=|\^|~)?\s*([\d.]+)", rule)
        if not m:
            raise ValueError(f"bad version rule: {rule!r}")
        op, target = m.group(1) or "=", parse_version(m.group(2))
        if op == "^":
            ok = v[0] == target[0] and v >= target
        elif op == "~":
            ok = v[:2] == target[:2] and v >= target
        else:
            ok = {"=": v == target, ">=": v >= target, ">": v > target,
                  "<=": v <= target, "<": v < target}[op]
        if not ok:
            return False
    return True


# ---------------------------------------------------------------- discovery
class ModError(Exception):
    pass


def load_manifest(folder):
    path = folder / "mod.json"
    if not path.exists():
        raise ModError(f"{folder.name}: no mod.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ModError(f"{folder.name}: mod.json is not valid JSON ({e})")
    for key in ("id", "name", "version"):
        if key not in data:
            raise ModError(f"{folder.name}: mod.json is missing '{key}'")
    if not re.fullmatch(r"[a-z0-9_]+", data["id"]):
        raise ModError(f"{folder.name}: id must be lowercase letters, digits, _")
    data.setdefault("game_version", "*")
    data.setdefault("dependencies", {})
    data.setdefault("load_after", [])
    data.setdefault("incompatible", [])
    data["folder"] = folder
    return data


def discover(mods_dir, report):
    mods = {}
    if not mods_dir.exists():
        return mods
    for folder in sorted(p for p in mods_dir.iterdir() if p.is_dir()):
        try:
            m = load_manifest(folder)
        except ModError as e:
            report.append(f"SKIP  {e}")
            continue
        if m["id"] in mods:
            report.append(f"SKIP  {folder.name}: duplicate id '{m['id']}'")
            continue
        mods[m["id"]] = m
    return mods


# ---------------------------------------------------------------- checks
def check(mods, report):
    """Drop mods whose game version, dependencies or incompatibilities fail.
    Repeats until stable, because dropping one mod can break another."""
    changed = True
    while changed:
        changed = False
        for mid in list(mods):
            m = mods[mid]
            problem = None
            if not satisfies(GAME_VERSION, m["game_version"]):
                problem = f"needs game {m['game_version']}, have {GAME_VERSION}"
            for dep, rule in m["dependencies"].items():
                if problem:
                    break
                if dep not in mods:
                    problem = f"missing dependency '{dep}'"
                elif not satisfies(mods[dep]["version"], rule):
                    problem = (f"needs {dep} {rule}, "
                               f"found {mods[dep]['version']}")
            for bad in m["incompatible"]:
                if not problem and bad in mods:
                    problem = f"incompatible with '{bad}'"
            if problem:
                report.append(f"SKIP  {mid}: {problem}")
                del mods[mid]
                changed = True


# ---------------------------------------------------------------- load order
def load_order(mods):
    """Topological sort: dependencies and load_after come first.
    Ties are broken alphabetically so the order is the same on every PC."""
    after = {mid: set() for mid in mods}
    for mid, m in mods.items():
        for dep in list(m["dependencies"]) + m["load_after"]:
            if dep in mods:  # load_after on an absent mod is simply ignored
                after[mid].add(dep)
    order, ready = [], sorted(mid for mid, deps in after.items() if not deps)
    while ready:
        mid = ready.pop(0)
        order.append(mid)
        for other, deps in after.items():
            if mid in deps:
                deps.discard(mid)
                if not deps and other not in order and other not in ready:
                    ready.append(other)
                    ready.sort()
    if len(order) != len(mods):
        stuck = sorted(set(mods) - set(order))
        raise ModError(f"load order cycle between: {', '.join(stuck)}")
    return order


# ---------------------------------------------------------------- merging
def merge(target, source, owner, provenance, path=""):
    """Deep-merge source into target. Dicts merge, everything else replaces.
    {"__delete__": true} removes a key. provenance maps path -> [owners]."""
    for key, value in source.items():
        here = f"{path}.{key}" if path else key
        if isinstance(value, dict) and value.get("__delete__") is True:
            target.pop(key, None)
            provenance.setdefault(here, []).append(owner + " (deleted)")
        elif isinstance(value, dict) and isinstance(target.get(key), dict):
            merge(target[key], value, owner, provenance, here)
        else:
            target[key] = value
            provenance.setdefault(here, []).append(owner)


def walk(data, path):
    *parents, last = path.split(".")
    node = data
    for p in parents:
        node = node[p]
    return node, last


def apply_patches(data, patches, owner, report):
    """Small, explicit edits that survive other mods better than overwrites."""
    for op in patches:
        try:
            node, key = walk(data, op["path"])
            if op["op"] == "set":
                node[key] = op["value"]
            elif op["op"] == "multiply":
                node[key] = round(node[key] * op["by"], 4)
            elif op["op"] == "add":
                node[key] = node[key] + op["value"]
            elif op["op"] == "append":
                node[key].append(op["value"])
            else:
                raise KeyError(f"unknown op {op['op']}")
        except (KeyError, TypeError) as e:
            report.append(f"WARN  {owner}: patch {op.get('path')} failed ({e})")


def load_game(use_mods=True):
    report, provenance = [], {}
    data = {}
    for f in sorted((HERE / "base").glob("*.json")):
        merge(data, json.loads(f.read_text(encoding="utf-8")), "base", provenance)
    order = []
    if use_mods:
        mods = discover(HERE / "mods", report)
        check(mods, report)
        order = load_order(mods)
        for mid in order:
            folder = mods[mid]["folder"]
            for f in sorted((folder / "data").glob("*.json")):
                merge(data, json.loads(f.read_text(encoding="utf-8")),
                      mid, provenance)
            patch_file = folder / "patches.json"
            if patch_file.exists():
                apply_patches(data, json.loads(patch_file.read_text("utf-8")),
                              mid, report)
    conflicts = {p: o for p, o in provenance.items()
                 if len([x for x in o if x != "base"]) > 1}
    return data, order, report, conflicts


# ---------------------------------------------------------------- game
def craft_report(data):
    lines = []
    for rid, r in sorted(data["recipes"].items()):
        ins = ", ".join(f"{n} {data['items'][i]['name']}"
                        for i, n in r["inputs"].items())
        out = data["items"][r["output"]]["name"]
        lines.append(f"  {out:<14} <- {ins}  ({r['time']}s)")
    return "\n".join(lines)


if __name__ == "__main__":
    data, order, report, conflicts = load_game("--no-mods" not in sys.argv)
    print(f"Tinkerton {GAME_VERSION}")
    print("Load order:", " > ".join(["base"] + order))
    for line in report:
        print(line)
    for path, owners in sorted(conflicts.items()):
        print(f"CONFLICT {path}: {' then '.join(owners)} (last one wins)")
    print("Recipes:")
    print(craft_report(data))
```

The sample mods used in Chapter 4, besides `copper_age` and `faster_smelting` shown in Chapter 6:

| Mod folder | `mod.json` | Data |
| --- | --- | --- |
| `electric_tools` | `{"id": "electric_tools", "name": "Electric Tools", "version": "0.4.2", "game_version": ">=1.2.0, <2.0.0", "dependencies": {"copper_age": ">=1.2"}}` | adds `circuit` from 3 wire and 1 iron plate, 2.0 s |
| `hard_mode` | `{"id": "hard_mode", "name": "Hard Mode", "version": "2.0.0", "load_after": ["copper_age", "faster_smelting"]}` | sets iron plate value to 4 and its recipe's ore input to 2 |
| `broken_mod` | `{"id": "broken_mod", "version": "1.0.0"}` | none (manifest is missing `name`) |
| `ancient_mod` | `{"id": "ancient_mod", "name": "Ancient Mod", "version": "0.1.0", "game_version": "<1.0"}` | none |
