# Chapter 5: Structured Patching of Game Data


When two mods each replace `items.json`, a VFS can only pick a winner, and the loser’s changes vanish. When two mods each *patch* `items.json`, describing only the values they change, both sets of changes can apply. The first book (Chapter 6) showed patch systems like RimWorld’s XML patch operations and Stardew Valley’s Content Patcher. This chapter builds the machinery underneath such systems from published standards, then adds what mod platforms need beyond them: keyed list merges, conflict detection between mods, and three-way merges for mod updates.

## 5.1 Three patch formats

Three formats cover almost every need, and two of them are IETF standards you can use instead of inventing your own.

- **JSON Pointer (RFC 6901)** names a location in a JSON document: `/items/bow/damage`. Inside a reference token, `~` is written `~0` and `/` is written `~1`. When decoding, `~1` must be turned into `/` first and `~0` into `~` second, so that `~01` becomes `~1` rather than `/`.
- **JSON Patch (RFC 6902)** is a list of operations, each with an `op` and a `path`: `add`, `remove`, `replace`, `move`, `copy` and `test`. An `add` at an array index inserts and shifts later elements; the index `-` appends. `move` may not move a value into its own child. If any operation fails, including a `test` whose value does not match, the whole patch is not applied.
- **JSON Merge Patch (RFC 7396)** is a partial document. Its members replace the target’s members, recursing into objects, and a `null` member deletes. Arrays are replaced whole, which is its main limit.

Merge Patch is easy for people to write by hand; JSON Patch is precise and can append to lists and guard its changes with `test`. A platform should accept both.

## 5.2 What mod platforms need beyond the standards

Game data has a shape the standards do not cover well: **lists of records with ids**, such as recipes, loot entries and quests. Neither standard handles them nicely. Merge Patch replaces the whole list, and JSON Patch addresses records by position, which breaks as soon as another mod inserts a record earlier in the list. Tinkerton 3 adds a third mode, the keyed list merge: records are matched by an id field, a record with `"$remove": true` deletes the record with that id, and any other record is merge-patched into the matching record or appended.

Platforms also need to know when two mods disagree. If two mods write the same path, the later one silently wins. A patch system that can list the paths each patch writes can report those clashes before the player ever sees a wrong value.

Finally, mods have settings files that players edit. When the mod updates and its default settings change, the player’s edits should survive and the new defaults should arrive. That is a three-way merge: compare the old defaults, the player’s version and the new defaults.

## 5.3 The patch engine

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

## 5.4 Checking against the standards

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

## 5.5 Patching game data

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

## 5.6 Rules for patch-based platforms

- **Prefer patches to files for data.** Ship a whole replacement file only for data that truly cannot be merged.
- **Guard assumptions with `test`.** A patch that assumes the bow is ranged should say so. When the game or another mod changes that, the patch fails loudly instead of corrupting data.
- **Apply in load order, and report every overlap.** The later mod wins, but the player and both authors should be able to see that it did.
- **Address records by id, never by index.** Positions shift; ids do not.
- **Keep patches declarative.** A patch that is data can be checked, diffed and ported (Chapter 11). A patch that is code can only be run.

## Exercises

1. Extend `find_conflicts` to accept merge patches as well as JSON Patches, by converting a merge patch into the list of leaf paths it writes. (Chapter 15’s platform needs this.)
2. RFC 6902 allows `test` on whole objects. Write a patch for the base data above that replaces the bow only if its entire record is exactly `{"damage": 5, "price": 35, "tags": ["ranged"]}`, and show it failing after the balance mod has run.
3. Write `diff_to_patch(old, new)` that produces a JSON Patch turning `old` into `new` for nested objects, using `add`, `remove` and `replace` only. Check that `apply_patch(old, diff_to_patch(old, new)) == new` for several pairs.
