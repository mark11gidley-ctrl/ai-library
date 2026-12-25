# Chapter 13: Testing and Continuous Integration


A large mod changes every week and runs on thousands of different setups. Manual testing alone cannot keep up. This chapter builds a testing strategy for mods, then shows two techniques that find bugs no hand-written test would: property-based testing and fuzzing. The fuzzer finds a real bug in the TPAK reader from Chapter 2. It ends with a continuous integration pipeline that runs everything on every change.

## 13.1 Layers of tests for a mod

| Layer | What it checks | Speed | Where it runs |
| --- | --- | --- | --- |
| Unit tests | Your logic, outside the game | Milliseconds | Anywhere |
| Property tests and fuzzing | Rules that must hold for all inputs | Seconds | Anywhere |
| Contract tests | Your public API behaves as documented (Chapter 8) | Seconds | Anywhere |
| Data validation | Every data file passes your validator (Chapter 3) | Seconds | Anywhere |
| Golden saves | Every old save still loads and migrates (Chapter 11) | Seconds to minutes | Anywhere, if save logic is separate from the game |
| Harness and headless tests | Scripts in a stand-in or a headless game | Minutes | CI, where licensing allows |
| Manual playtests | Feel, visuals, things no test describes | Hours | A person |

The higher layers are slower and catch fewer kinds of bug per minute. Push as much logic as possible into the lower layers by keeping game calls at the edges of your code: thin patches and handlers that call well-tested functions (Chapter 5, 5.11).

## 13.2 Property-based tests

An example-based test checks one input. A property-based test states a rule that must hold for every input, then checks it against thousands of generated ones. For a differ, the obvious property is that applying the diff to the old data must give the new data. Libraries such as Hypothesis for Python automate generation and shrink failing cases to the smallest example; this version uses a seeded random generator so it needs nothing beyond the standard library:

```python
"""test_props.py: property-based tests with a seeded random generator (unittest)."""
import copy
import random
import unittest
from modtool import diff


def apply_diff(old, changes):
    """Rebuild the new data from old data plus the output of diff()."""
    data = copy.deepcopy(old)
    for kind, path, _, new_value in changes:
        *parents, last = path.split(".")
        node = data
        for p in parents:
            node = node.setdefault(p, {})
        if kind == "removed":
            del node[last]
        else:
            node[last] = copy.deepcopy(new_value)
    return data


def random_tree(rng, depth=0):
    tree = {}
    for _ in range(rng.randint(0, 4)):
        key = rng.choice("abcdefg")
        if depth < 3 and rng.random() < 0.4:
            tree[key] = random_tree(rng, depth + 1)
        else:
            tree[key] = rng.choice([0, 1, 2.5, "x", "y", True, None])
    return tree


class DiffProperties(unittest.TestCase):
    def test_apply_diff_rebuilds_new(self):
        rng = random.Random(99)
        for case in range(2000):
            old, new = random_tree(rng), random_tree(rng)
            with self.subTest(case=case):
                self.assertEqual(apply_diff(old, list(diff(old, new))), new)

    def test_diff_of_equal_trees_is_empty(self):
        rng = random.Random(100)
        for _ in range(500):
            tree = random_tree(rng)
            self.assertEqual(list(diff(tree, copy.deepcopy(tree))), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

```
Output
test_apply_diff_rebuilds_new (__main__.DiffProperties.test_apply_diff_rebuilds_new) ... ok
test_diff_of_equal_trees_is_empty (__main__.DiffProperties.test_diff_of_equal_trees_is_empty) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.063s

OK
```

Both properties pass across 2,500 generated trees. They also hide a subtle gap worth knowing about: in Python, `1 == True`, so neither `diff` nor the test notices when a value changes from `1` to `True`. In a data file those are different, and a game may treat them differently. A property is only as strong as the equality it uses; Exercise 1 makes it stricter.

Good properties for mod code are easy to find once you look: a save written and read back is unchanged; a migration chain run twice changes nothing the second time; the load order puts every dependency before its dependant; a merge with an empty mod changes nothing.

## 13.3 Fuzzing

A fuzzer feeds a program malformed input to find crashes. For a parser of files written by strangers (Chapter 2, 2.6), the rule to test is simple: whatever the bytes, the reader either succeeds or raises its own clear error, never anything else. This fuzzer starts from a valid archive and applies random byte changes and deletions:

```python
"""fuzz_tpak.py: mutate a valid archive thousands of times; only PakError may escape."""
import collections
import os
import random
import tempfile
import tpak

rng = random.Random(2026)
path = os.path.join(tempfile.mkdtemp(), "seed.tpak")
tpak.write_pak(path, {"items.json": b'{"a": 1}' * 30, "lang/en.txt": b"a=b\n"})
seed = open(path, "rb").read()

crashes = collections.Counter()
examples = {}
for case in range(5000):
    data = bytearray(seed)
    for _ in range(rng.randint(1, 4)):                 # flip, set or drop bytes
        pos = rng.randrange(len(data))
        choice = rng.random()
        if choice < 0.6:
            data[pos] = rng.randrange(256)
        elif choice < 0.8:
            data[pos] ^= 1 << rng.randrange(8)
        else:
            del data[pos:pos + rng.randint(1, 8)]
    try:
        for entry in tpak.read_index(bytes(data)).values():
            tpak.read_entry(bytes(data), entry)
    except tpak.PakError:
        pass                                           # expected: a clear refusal
    except Exception as e:                             # noqa: BLE001 - this is the bug
        crashes[type(e).__name__] += 1
        examples.setdefault(type(e).__name__, (case, str(e)[:70]))
print("cases: 5000, unexpected exceptions:", dict(crashes) or "none")
for name, (case, msg) in examples.items():
    print(f"  first {name} at case {case}: {msg}")
```

Run against the Chapter 2 reader:

```
Output
cases: 5000, unexpected exceptions: {'UnicodeDecodeError': 1146}
  first UnicodeDecodeError at case 1: 'utf-8' codec can't decode byte 0xfb in position 22: invalid start byt
```

The reader checks every length and offset, but it decodes entry names as UTF-8 without catching invalid bytes. A corrupt archive therefore produced a Python traceback instead of a clear message, in almost a quarter of the cases. The fix is three lines in `read_index`:

```python
        try:
            name = safe_name(data[pos:pos + name_len].decode("utf-8"))
        except UnicodeDecodeError:
            raise PakError("entry name is not valid UTF-8")
```

```
Output
cases: 5000, unexpected exceptions: none
```

Keep the fuzzer in your test suite with a fixed seed, so it runs the same cases every time and catches regressions, and run it occasionally with new seeds or for longer to explore further. For native code, coverage-guided fuzzers such as libFuzzer and AFL++ go much further by steering mutations towards new code paths; the idea is the same.

## 13.4 Tests that need the game

Some behaviour can only be tested in the game. Options, from most to least automated:

1. **The game’s own test framework.** Minecraft has a built-in GameTest framework, exposed by Fabric and NeoForge, that runs test structures in a real world on a server and reports pass or fail.
2. **A headless or dedicated server.** Many games ship a dedicated server that runs without graphics. If the developer distributes it for download and the licence allows automated use, CI can start it with your mod and a test save, run scripted checks, and read the log.
3. **A harness that stands in for the game**, like this book’s Lua harness (Chapter 9). It cannot catch every engine behaviour, but it runs anywhere.
4. **A scripted manual test plan** for what remains (first book, 10.10), kept short and run before every release.

Never put a game’s files in a public repository or a CI cache to make tests easier. If a test needs the game, run it on a machine where the game is legitimately installed.

## 13.5 Continuous integration

Continuous integration (CI) runs your checks automatically on every push and pull request. A workflow for a Python-tooled mod with Lua scripts (**not run**: GitHub Actions workflows only run on GitHub):

```yaml
# not run: .github/workflows/test.yml
name: test
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        data-version: ["1.4", "1.5"]        # one job per supported game data set
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install lupa
      - name: Validate data against the game version's base data
        run: python3 tools/modtool.py validate build/merged-${{ matrix.data-version }}.json
      - name: Unit, property and contract tests
        run: python3 -m unittest discover -s tests -v
      - name: Fuzz the archive reader (fixed seed)
        run: python3 tests/fuzz_tpak.py
      - name: Load every golden save
        run: python3 tests/test_golden_saves.py
```

Three habits make CI useful rather than noisy:

1. **Keep it fast.** A pipeline under five minutes gets run and read; one that takes an hour gets ignored.
2. **Keep it deterministic.** Fixed seeds, sorted inputs, no network calls in tests. A test that fails one time in twenty teaches everyone to ignore failures.
3. **Make red mean stop.** Protect your main branch so pull requests cannot be merged while checks fail.

## 13.6 The release gate

Before every release, all of these should be green: data validation for every supported game version; unit, property, contract and fuzz tests; every golden save; the harness or headless tests; and the short manual plan. Put the list in your release script so it cannot be skipped.

## Exercises

1. Make the property test strict about types (so `1` and `True`, or `1` and `1.0`, count as different), confirm it now fails, and fix `diff` so the property holds again.
2. Write a fuzzer for `modtool.validate`: generate random JSON-like data (wrong types, missing sections, nested surprises) and check that `validate` always returns a list of strings and never raises.
3. Write a golden-output test for `triage.py` that runs it on the 1.2 and 1.3 data from Chapter 3 and compares the output with a stored expected file.
4. Your mod supports game versions 1.4 and 1.5, and two loaders. Design the CI matrix, and say which checks must run in every combination and which only once.
