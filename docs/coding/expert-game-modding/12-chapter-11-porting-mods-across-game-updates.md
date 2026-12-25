# Chapter 11: Porting Mods Across Game Updates


Every game update breaks some mods. A small mod’s author fixes it by hand. A platform with thousands of mods cannot wait for every author, and a large mod with thousands of data entries cannot be checked by hand. Expert platforms automate the parts of porting that can be automated: finding what changed in the game’s data, detecting renamed entries, remapping ids in mods, finding which API functions changed, and rewriting mod source code mechanically. The second book (3.5) showed triage after an update; this chapter does the repair.

## 11.1 What an update changes

Updates break mods in four ways.

1. **Removed or renamed content.** An item id changes from `iron_ore` to `ore_iron`, and every recipe that referenced the old id breaks.
2. **Changed values.** A stack size changes from 50 to 64, and a balance mod’s careful numbers no longer make sense.
3. **Changed APIs.** A function gains a parameter, loses one, or is renamed.
4. **Changed internals.** A method a runtime patch relied on changes shape. This is the hardest to automate, and the second book’s advice on targeting stable signatures and failing safely (4.6 and 7.6) applies.

The first three can be detected and largely repaired by tools.

## 11.2 Diffing data and detecting renames

A data diff between two game versions lists added, removed and changed records. A rename looks like a removal plus an addition, and a tool can pair them up: for each removed record, find the added record most similar to it, and accept the pair if the similarity is high enough. Similarity here is simply the share of fields whose values are equal. Greedy pairing, best pairs first, stops two removed records from claiming the same new one.

## 11.3 Diffing APIs and rewriting code

For code, the equivalent of a data diff is an **API surface diff**: list the public functions and their signatures in each version and compare. In a managed game you can read this from the assemblies; for a scripting API, from the binding layer or its documentation. In Python, `inspect.signature` does it for any function.

Once you know that `api.get_item` became `api.find_item`, a **codemod** can rewrite every call. A codemod parses source code into a tree, changes nodes that match a rule, and writes the code back. Python’s `ast` module is enough for a demonstration. Its `ast.unparse` discards comments and formatting, so production codemods use a concrete syntax tree library such as LibCST, which keeps comments, whitespace and parentheses.

## 11.4 The porting module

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

## 11.5 Porting a mod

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

## 11.6 A porting pipeline

On update day, an expert platform runs a pipeline like this.

1. **Diff** the new game data and API against the previous version, and publish the report to mod authors.
2. **Detect renames** and have a person approve the mapping. Publish it as a file, so every tool and every mod uses the same mapping.
3. **Port data mods automatically** with the mapping, and flag every reference to a removed id that has no mapping.
4. **Port code** with codemods for the mechanical changes, and open pull requests on mods’ repositories rather than changing them silently.
5. **Run the smoke tests** of Chapter 9 on popular packs with the ported mods.
6. **Mark compatibility** in the index: which mod versions are known to work with which game versions, so the resolver of Chapter 3 can include the game itself as a dependency.

Game developers can make this far easier by publishing the mapping themselves, keeping old ids as aliases for a while, and versioning their modding API as the second book (8.4) described.

## Exercises

1. `similarity` treats every field equally. Write `weighted_similarity(a, b, weights)` that lets the platform say a matching `color` counts three times as much as a matching `stack`, and show how it changes the copper ore score.
2. Extend `RenameCalls` with a `drop_kwargs` rule that removes keyword arguments from calls, and a `move_to` rule that rewrites `api.get_item(x)` to `api.items.get(x)`.
3. Write `check_references(mod_data, valid_ids)` that walks a mod’s data and lists every string that looks like an id (lowercase with underscores) but is not in `valid_ids`, with the JSON Pointer of where it was found.

# Part IV: Expert Projects
