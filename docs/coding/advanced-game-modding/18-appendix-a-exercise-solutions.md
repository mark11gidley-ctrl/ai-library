# Appendix A: Exercise Solutions


Solutions with code were run as shown, with the outputs printed. Where an exercise asks for writing or judgement, the answer gives the points a good response covers. The full solution scripts are listed in Appendix D.

## Chapter 1

1. Answers vary by game. A good answer names the licence or policy you read, says whether code mods are allowed, whether the game uses anti-cheat (and in which modes), and maps each technique you plan to use to a row of the 1.3 table.
2. A good report is private, short and actionable: “Hello, I found that saves can carry Lua scripts that run without a sandbox when the save is loaded, so a shared save could run code on another player’s computer. I have only tested this on my own machine and have not shared details publicly. I can send reproduction steps privately. Could you tell me a secure contact, and when you expect a fix? I will keep this private until then.”
3. A good `ENVIRONMENT.md` lists the exact game version and build, loader and framework versions, tool versions (editor, Python, Lua), where test installs live, how to install the mod into a clean install, where logs are written, and where the test saves are.

## Chapter 2

1. Resolve each destination and check it stays inside the output folder; this holds even if `safe_name` were bypassed:

```python
def extract(pak_path, out_dir):
    out = Path(out_dir).resolve()
    data = open(pak_path, "rb").read()
    for name, entry in tpak.read_index(data).items():
        target = (out / name).resolve()
        if not target.is_relative_to(out):
            raise tpak.PakError(f"{name}: outside {out}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(tpak.read_entry(data, entry))
    return sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
```

2. A WAV file is a `RIFF` header (tag, size, `WAVE`) followed by chunks of tag, length and data, each padded to an even length:

```python
riff, size, form = struct.unpack_from("<4sI4s", data, 0)
pos = 12
while pos + 8 <= len(data):
    tag, length = struct.unpack_from("<4sI", data, pos)
    print(f"    chunk {tag!r} length {length}")
    if tag == b"fmt ":
        fmt, ch, rate, byte_rate, align, bits = struct.unpack_from("<HHIIHH", data, pos + 8)
        print(f"    channels={ch} sample_rate={rate} bits={bits}")
    pos += 8 + length + (length & 1)           # chunks are padded to even length
```

```
Output
ex2 b'RIFF' 436 b'WAVE'
    chunk b'fmt ' length 16
    channels=2 sample_rate=44100 bits=16
    chunk b'data' length 400
```

3. The writer pads with zero bytes before each entry so `f.tell()` is a multiple of 16 (`pad = (-f.tell()) % 16`) and writes version 2 in the header. The reader accepts both versions; for version 2 it also checks that every offset is aligned. Run on three entries, the data offsets were 32, 64 and 80, the round trip was exact, and a version 1 archive still read correctly.
4. Without the check, an entry could claim data that overlaps the index or runs past the end of the file. A hostile archive could make two entries share bytes, make the reader return part of the index as file content, or (in a reader that trusted sizes when allocating) request enormous reads. Each entry’s data must lie between the header and the index.

## Chapter 3

1. Add a check that a recipe’s output is not among its inputs: `if r.get("output") in r.get("inputs", {}): errors.append(...)`. On a recipe that turns one `a` into one `a`, it reports `recipes.a: consumes its own output 'a'`.
2. After computing the diff, pair each removed key with an added key in the same section whose value is equal, and report it as a rename:

```
Output
ex2: changed items.gear.name
ex2: added items.steel
ex2: renamed recipes.gear -> recipes.iron_gear
ex2: added recipes.steel
```

3. Build a list of dictionaries and print it with `json.dumps(..., sort_keys=True)`: `[{"kind": "changed", "new": "Iron gear", "old": "Gear", "path": "items.gear.name"}, ...]`.
4. None should be fixed silently. A tool could *suggest* likely fixes (for example, the closest existing item ID for a typo), but the number written as “two”, the negative time, the deleted item still used by a recipe and the undefined copper plate are all decisions about what the author meant. Auto-fixing them would hide bugs and produce data nobody wrote.

## Chapter 4

1. Replace `TARGET` with a list `TARGETS`, and in the loader register the mod under each: `for t in mod.TARGETS: waiting.setdefault(t, []).append(mod)`. The mod’s `on_module_loaded` checks `module.__name__` to know which one arrived.
2. In this loader, the patch does reach the shop. When `shop` runs `from game.combat import damage`, Python first loads `game.combat`, and the hook patches it the moment it finishes, before `shop` copies the name, so the shop prints 11. The copy problem appears when a mod patches later. A variant that patches only once `game.main` has loaded shows it:

```
Output
--- patching after game.main loads, without the fix
shop: price of a sword hit is 8
late_swords: shop now computes 8
game: sword hits goblin for 11
--- with the fix
shop: price of a sword hit is 8
late_swords: shop now computes 11
game: sword hits goblin for 11
```

The fix, without changing the game, is for the mod to also replace the copy: `game.shop.damage = damage`. The shop’s import-time print still shows 8, because that code ran before any mod could act, which is the general lesson: patch at load time when you can.

3. Give the game a version and each mod a `SUPPORTS` tuple such as `(">=1.4", "<1.5")`; skip mods whose rules the version does not satisfy. With game 1.4.2, a mod requiring `>=2.0` was skipped with `loader: future_mod supports game >=2.0; found 1.4.2; skipped`.
4. A Mono build has a `<Game>_Data/Managed` folder containing `Assembly-CSharp.dll` and other .NET assemblies. An IL2CPP build has `GameAssembly.dll` beside the executable and `il2cpp_data/Metadata/global-metadata.dat` under the data folder, and no game assemblies in `Managed`.

## Chapter 5

1. Sort by priority, then repeatedly pick the first patch that no remaining patch must precede (honouring `before` and `after`), and report a cycle if none can be picked. With owner x at priority 800, y at 400 marked `before x`, and z at 0 marked `before y`, the order became `['z', 'y', 'x', 'original']`, where priority alone would have given x, y, z.
2. With finalizers that receive the result (as in the updated `hooks.py`):

```python
def zero_on_empty(call, error, result):
    if isinstance(error, ZeroDivisionError):
        result.value = 0                          # like setting __result in Harmony
        return None                               # swallow this one case
    return error                                  # everything else still raises
```

`average([2, 4])` returned 3.0, `average([])` returned 0, and `average(None)` still raised `TypeError`.

3. Record in the shared state that the prefix ran (`state.c_started = True`), and have the postfix finish only what was started. Under the Harmony rule the counters were 0 and 0; under HarmonyX, 1 and 1. Both are consistent.
4. Likely causes: the `Speed` getter is small enough to be inlined into the wave system’s spawning code, so calls there never reach your patch; or the wave system reads a backing field directly rather than calling the getter. Confirm the first by patching the wave system’s caller instead and seeing whether it works; confirm the second by reading the decompiled spawning method (without publishing it) to see which member it uses.

## Chapter 6

1. and 2. A plugin whose `onLoad` throws is caught and disabled, and loading continues. To fix attribution, store each listener with the plugin that registered it, set `currentPlugin` while it runs, and catch its exceptions:

```java
private record Listener(String owner, Consumer<String> fn) {}
private final List<Listener> craftListeners = new ArrayList<>();

public void onCraft(Consumer<String> listener) {
    craftListeners.add(new Listener(currentPlugin, listener));   // remember the owner
}

void fireCraft(String item) {
    for (Listener l : craftListeners) {
        String previous = currentPlugin;
        currentPlugin = l.owner();
        try {
            l.fn().accept(item);
        } catch (RuntimeException e) {
            System.out.println("ERROR in " + l.owner() + " craft listener: " + e);
        } finally {
            currentPlugin = previous;
        }
    }
}
```

```
Output
DISABLED broken: java.lang.IllegalStateException: config file missing
[lanterns] loaded
SKIP future: needs API 2.5, game has 2.3
Items: {game:iron_plate=Iron plate (3), lanterns:lantern=Lantern (12)}
ERROR in broken craft listener: java.lang.IllegalStateException: listener bug
[lanterns] saw craft of game:iron_plate
```

The output exposes one more design flaw worth fixing in a real loader: the broken plugin registered a listener before it threw, and that listener still runs. A loader should roll back everything a plugin registered when it disables it.

3. Mixin applies one redirect and fails the other (with an error or a warning, depending on configuration), so one mod’s change silently disappears or the game refuses to start. With `@WrapOperation`, each mod wraps the call and calls `original.call(...)`, so the wrappers form a chain and both changes apply.
4. A Harmony postfix with `ref int __result` that sets `__result = Math.Max(1, __result / 2)`. Changing `__result` in a postfix is Harmony’s equivalent of `@ModifyReturnValue`, and like it, several mods’ postfixes compose.

## Chapter 7

1. A good checklist: read the licence and any modding statement; check for anti-cheat in every mode; look for an existing community and loader; find the engine version; decide content-only or logic; plan single-player only; set up a clean test install and logs.
2. The main camera can be destroyed and replaced when the player enters a vehicle, a cutscene starts, or a sub-level loads. Fetch `Camera.main` when photo mode opens (and check it is alive each frame while open) instead of caching it at scene load.
3. A function that calls `FindFirstOf(className)`, returns it if `IsValid()`, otherwise records the class name in a `warned` table and prints one warning the first time, returning nil.
4. Check, in order: whether the asset paths you replace still exist (assets reorganised); whether the game moved to a new engine version, so your paks need re-cooking; whether the game changed its pak or IoStore layout or priority, so your files no longer win.

## Chapter 8

1. Count errors per handler and disable it at the limit:

```
Output
DISABLED broken_tax's tick handler after 3 errors (last: ZeroDivisionError('division by zero'))
ex1 disabled: ['broken_tax']
```

2. `get_optional` wraps `get` and returns `None` on `LookupError`. A shop that falls back to its own price when no economy exists printed 7 with the framework installed and 10 without it.
3. In 2.x, add `price(item, buyer=None)` (a new optional parameter is a minor change), document that callers should pass a buyer, and include the buyer in the event when present. Mark calls without a buyer as deprecated in a later 2.x. In 3.0, make `buyer` required and remove the deprecated path.
4. (a) 2.4.2; (b) 2.5.0; (c) 3.0.0, because dependants listening to the old name stop working; (d) 2.5.0, because handlers that ignore the new field are unaffected.

## Chapter 9

1. Keep the authoritative count in `storage` and rename the local to `since_load`, documented as display-only. Only `storage.crafted` may be used for game decisions, because it is identical on every machine; `since_load` legitimately differs between a host and a player who joined later.
2. Add `version = function() return "1.1.0" end` to the interface, and in `inspect` compare major versions for equality and minor versions as at least 1. If the check fails, `status` returns a message instead of calling `report`.
3. Register the `on_nth_tick` handler from a function that checks `#storage.queue > 0`; call it from `on_init` and from `on_load` (which writes nothing), and unregister with `script.on_nth_tick(10, nil)` when the queue empties. The harness needed one fix to support unregistering during a tick (iterating over a copy of the handler table), which the Chapter 9 listing includes:

```
Output
tick 25: inspected=6 queue=10 tally=0 | handlers: [10]
tick 125: inspected=10 queue=0 tally=2 | handlers: []
after another load, handlers: []
```

4. Sorting makes the serialised bytes a function of the table’s contents only. Without it, two machines could write different bytes for the same state. If saves or checksums are compared between machines (as lockstep games do when a player joins, or in desync detection), identical states would look different, causing false desync reports or rejected joins.

## Chapter 10

1. Iterate a fixed tuple `ORDER = ("ana", "ben", "cy")` instead of a set. Over ten pairs of hash seeds: `fixed desynced pairs: 0/10`.
2. A gift chosen with `game.rng` stayed in sync in 10 of 10 pairs; a gift chosen with an unseeded `random.Random()` desynced in 10 of 10, because each process seeds it from the operating system.
3. A recursive comparison that walks sorted keys and returns the first path whose values differ reported `ana.ore: 4 vs 5` for a pair of peers that disagreed at tick 10.
4. The client sends only intent: “buy item X, quantity N”, with nothing about price or result. The server checks that the player is near the shop or allowed to use it remotely, the item exists and is for sale, N is in range, the player can afford the server’s price, has room for the item, and is not sending requests faster than a human could. It then applies the purchase atomically and sends the new state back.

## Chapter 11

1. A step from 4 to 5 caps each stack at 100 and moves the rest to `overflow`, with a notice. A save holding 250 copper ore became `{"inventory": {"copper_ore": 100}, "notices": ["150 copper_ore moved to overflow"], "overflow": {"copper_ore": 150}}`.
2. Write to `world.json.tmp`, flush and `fsync`, move the old file to `.bak`, then `os.replace` the temporary file into place. A simulated crash after the first step left `version one` in place, with the temporary file beside it; a normal save then produced `version two` with `version one` in the backup. Between the two renames there is a brief moment with no main file, so a loader that finds only the `.bak` should load it.
3. A test that loads each golden save to the current data version and checks the version and that no unknown item IDs remain:

```
Output
ex3 v1_basic  version=5 unknown=[] notices=1 PASS
ex3 v1_empty  version=5 unknown=[] notices=0 PASS
ex3 v3_big    version=5 unknown=[] notices=2 PASS
```

4. Players who already loaded their saves past version 2 ran the old step; anyone loading an older save after the edit runs the new one. The same mod version would then produce different data from the same starting point, and the bug’s effects in already-migrated saves would never be repaired. Fix it with a new migration step that corrects the data the buggy step produced.

## Chapter 12

1. `add_pole` appends to the list and to its grid cell; `remove_pole` removes from both and deletes empty cells. After 200 random additions and removals, `tick_slow() == tick_fast()` was `True`.
2. With a 5 ms job among 0.2 ms jobs, the frame containing it took about 5 ms: a time budget is only checked between jobs, so one job longer than the budget overruns it. Split such a job into resumable steps (process part of the work, keep a cursor, return), so each step fits the budget.
3. `FindObjectsOfType` searches every object in the scene, allocating a new array, every frame. Keep a set of enemies instead: add in the enemy’s `Awake` or spawn event and remove in `OnDestroy` or the despawn event (with a Harmony postfix if the game has no events), and iterate that set.
4. Measure, in order: frame times over a few minutes to see the pattern of the stutter; a profile of a stuttering frame to see which code runs; how many entities your mod tracks in that save compared with a new game; memory over time (a growing cache causes periodic garbage collection); and whether the stutter lines up with a periodic task in your mod.

## Chapter 13

1. Compare with a strict function that also compares types. The original `diff` then failed in 13 of 2,000 cases; adding `type(old[key]) is not type(new[key]) or` to the change test fixed it, with 0 failures.
2. The fuzzer found crashes immediately: 1,064 of 3,000 random inputs made `validate` raise, the first an `AttributeError` from calling `.items()` on a list. Checking shapes before contents (top level, sections and entries must be objects; inputs an object; output text) reduced crashes to 0.
3. Run `triage.py` as a subprocess on the stored inputs and compare its output with the expected text; the comparison was `True`. Update the expected file deliberately when the output should change.
4. Run data validation and golden saves in every game-version job, because both depend on the game data; run loader-specific tests in each loader-and-version combination (four jobs); run pure unit tests, property tests and the fuzzer once, because they do not depend on either.

## Chapter 14

1. Before extracting, normalise each name with `casefold()` and refuse duplicates: `README.TXT: same path as Readme.txt on case-insensitive systems`.
2. In the audit’s sandbox all three are absent. `setmetatable` is usually allowed for mods’ own tables (it is needed for object-oriented code), but `getmetatable` on strings must not expose the real library, and `__gc` metamethods should be considered. `coroutine` is generally safe and useful, as long as instruction limits apply inside coroutines. `collectgarbage` should be removed or limited, because a mod can use it to stall the game or observe memory.
3. JSON keeps numbers, strings, booleans, arrays and objects. It cannot hold functions, which `storage` should never contain anyway, and it turns number keys into strings (`{1: "a", 3: "c"}` came back as `{'1': 'a', '3': 'c'}`), so sparse arrays need converting. That is a small loss for removing code execution from save loading.
4. A good plan announces on every channel you control (mod page, repository, community server) that the old key must no longer be trusted, from which date or version; publishes the new public key in those same places, signed with the old key if it is still available; re-signs the current release; and tells players how to verify a download and what to do if they installed anything signed after the loss.

## Chapter 15

1. Compute one hash over every item file’s name and contents (plus a step version) and rebuild `build/index.json` only when it changes:

```
Output
built 2, skipped 0: ['build/items/item1.json', 'build/items/item2.json']
index: rebuilt ['item1', 'item2']
built 0, skipped 2: []
index: up to date
built 1, skipped 2: ['build/items/item3.json']
index: rebuilt ['item1', 'item2', 'item3']
```

2. A good plan describes one area and one quest line finished to release quality, exit criteria an outsider can check (“a new player completes it in under an hour without help; no placeholder assets; saves load across a restart; English and one other language”), and a cut list whose first entries are core to the slice.
3. Key points: contributions are released under a named licence (code under an open source licence, art under a stated Creative Commons or custom licence); every contributor is credited in the credits file and on the mod page; work stays in the project if a contributor leaves; any commercial use requires a new written agreement with every affected contributor.
4. Committed outputs bloat the repository with every rebuild and go stale or conflict when someone forgets to rebuild. Instead, have CI build each change and publish the result as a downloadable artifact or a testing-channel release.

## Chapter 16

These exercises have no single answer. Good answers are specific: real version numbers and durations in the support policy; a consent prompt that names each field sent and where it goes, with a clear “no” option; a governance document that names maintainers per area, a decision rule, a conduct contact and an access review; and a discontinuation notice that states the last supported game version, what still works, where the final download is, and any successor or alternative.
