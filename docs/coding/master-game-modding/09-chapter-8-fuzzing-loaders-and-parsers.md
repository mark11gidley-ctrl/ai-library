# Chapter 8: Fuzzing Loaders and Parsers


Every mod platform parses files written by strangers: manifests, archives, configs, save files. A parser that crashes on a malformed file crashes the launcher for every player who installs that mod, and a parser that mishandles a crafted one can be a security hole. **Fuzzing** throws huge numbers of generated inputs at a parser and watches for failures. It finds the bugs that nobody thought to write a test for, which are exactly the ones that reach players.

## 8.1 A short history

Barton Miller, Lars Fredriksen and Bryan So started the field in 1989 by feeding random characters to about ninety UNIX utilities on seven versions of UNIX. They reported that they could crash 25 to 33% of the utility programs on every version they tested, and published the study in *Communications of the ACM* in 1990. Random input alone was enough.

Modern fuzzers add **coverage guidance**. AFL, written by Michał Zalewski, and AFL++, a community fork that took over after Google's AFL stopped getting new features in 2017, and libFuzzer, which describes itself as "an in-process, coverage-guided, evolutionary fuzzing engine", all keep a **corpus** of inputs and watch which parts of the program each input reaches. An input that reaches new code joins the corpus and becomes a parent for more mutations. Over time the corpus climbs deeper into the parser, past checks a random input would almost never pass. (libFuzzer's documentation now notes that its original authors have moved on to a successor called Centipede, and that libFuzzer receives bug fixes only; the ideas are the same.)

## 8.2 The target

Tinkerton 3 mods ship a small text manifest:

```
id = m001
version = 1.2.0
requires = m000 >=1.0, m003
weight = 3
[load]
after = m002
```

`tinklab/manifest.py` parses it. It is supposed to fail only by raising `ManifestError`, with a clear message. Any other exception is a bug. Four bugs were left in on purpose, each a mistake real parsers make: assuming a version has three parts, assuming every list item has a word in it, dividing by a number that can be zero, and checking an invariant with `assert` instead of reporting it.

```python
"""The Tinkerton 3 text manifest parser, with four bugs left in on purpose.
A correct parser may only fail by raising ManifestError."""


class ManifestError(Exception):
    pass


def parse_version(text):
    parts = text.strip().split(".")
    if not all(p.isdigit() for p in parts):
        raise ManifestError(f"bad version {text!r}")
    return int(parts[0]), int(parts[1]), int(parts[2])        # bug 1: "1.2"


def parse_requires(text):
    out = []
    for item in text.split(","):
        words = item.split()
        name = words[0]                                         # bug 2: "a,,b"
        rng = words[1] if len(words) > 1 else "*"
        out.append((name, rng))
    return out


def parse(data):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ManifestError("not UTF-8") from e
    section, fields, after = "main", {}, []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("["):
            if not line.endswith("]"):
                raise ManifestError("unclosed section")
            section = line[1:-1]
            continue
        if "=" not in line:
            raise ManifestError(f"expected key = value: {line!r}")
        key, value = (s.strip() for s in line.split("=", 1))
        if section == "load" and key == "after":
            after += [v.strip() for v in value.split(",")]
        elif key == "version":
            fields["version"] = parse_version(value)
        elif key == "requires":
            fields["requires"] = parse_requires(value)
        elif key == "weight":
            if not value.lstrip("-").isdigit():
                raise ManifestError("weight must be a number")
            fields["priority"] = 100 // int(value)              # bug 3: weight 0
        else:
            fields[key] = value
    assert len(set(after)) == len(after), "duplicate load-after entry"  # bug 4
    fields["after"] = after
    if "id" not in fields:
        raise ManifestError("missing id")
    return fields
```

The line numbers in the fuzzer's reports below refer to this listing.

## 8.3 A fuzzer in a page

The fuzzer below has the four parts every coverage-guided fuzzer has.

1. **Coverage.** `sys.settrace` records which lines of the target's file run for each input. Native fuzzers use compiler instrumentation instead, which is far faster, but the idea is identical.
2. **Mutation.** Flip bits, insert and delete bytes, splice in pieces of other corpus inputs, and insert **dictionary tokens**: strings the format uses, such as `=`, `[load]` and `version`. Dictionaries matter for text formats, where a random byte almost never forms a keyword.
3. **Selection.** Keep a mutated input if it reached a line no earlier input reached.
4. **Triage.** Group crashes by **signature**, the exception type and the line that raised it, so a thousand crashing inputs that hit the same bug count once.

Then a **minimiser** shrinks each crashing input while it still crashes the same way, in the spirit of the delta debugging the third book used for whole mod lists (Chapter 9) and libFuzzer's `-minimize_crash` option.

```python
"""A small coverage-guided fuzzer, in the spirit of libFuzzer and AFL, for
Python parsers. It keeps any input that reaches new lines of the target."""
import random
import sys
import time


def run_with_coverage(target, data, filename):
    lines = set()

    def tracer(frame, event, arg):
        if frame.f_code.co_filename == filename:
            if event == "line":
                lines.add(frame.f_lineno)
            return tracer
        return None

    sys.settrace(tracer)
    try:
        target(data)
        error = None
    except Exception as e:                       # noqa: BLE001 - we want them all
        error = e
    finally:
        sys.settrace(None)
    return lines, error


def signature(error):
    """Bugs are told apart by exception type and the line that raised it."""
    tb = error.__traceback__
    while tb.tb_next:
        tb = tb.tb_next
    return f"{type(error).__name__} at line {tb.tb_lineno}"


class Fuzzer:
    def __init__(self, target, filename, allowed, seeds, tokens=(), seed=0, guided=True):
        self.target, self.filename, self.allowed = target, filename, allowed
        self.rng = random.Random(seed)
        self.tokens = [t.encode() for t in tokens]
        self.guided = guided
        self.corpus = list(seeds)
        self.coverage = set()
        self.crashes = {}                        # signature -> (input, execution number)
        self.execs = 0
        for s in seeds:
            self._execute(s)

    def mutate(self, data):
        data = bytearray(data)
        for _ in range(self.rng.randint(1, 4)):
            op = self.rng.randrange(6)
            pos = self.rng.randint(0, len(data))
            if op == 0 and data:                         # flip a bit
                i = self.rng.randrange(len(data)); data[i] ^= 1 << self.rng.randrange(8)
            elif op == 1:                                # insert a random byte
                data[pos:pos] = bytes([self.rng.randrange(256)])
            elif op == 2 and data:                       # delete a short run
                del data[pos:pos + self.rng.randint(1, 8)]
            elif op == 3 and self.tokens:                # insert a dictionary token
                data[pos:pos] = self.rng.choice(self.tokens)
            elif op == 4 and len(self.corpus) > 1:       # splice in part of another input
                other = self.rng.choice(self.corpus)
                a = self.rng.randint(0, len(other))
                data[pos:pos] = other[a:a + self.rng.randint(1, 16)]
            elif op == 5 and data:                       # duplicate a chunk
                a = self.rng.randrange(len(data))
                data[pos:pos] = data[a:a + self.rng.randint(1, 12)]
        return bytes(data)

    def _execute(self, data):
        self.execs += 1
        lines, error = run_with_coverage(self.target, data, self.filename)
        if error is not None and not isinstance(error, self.allowed):
            sig = signature(error)
            if sig not in self.crashes:
                self.crashes[sig] = (data, self.execs)
        new = not lines <= self.coverage
        self.coverage |= lines
        return new

    def run(self, executions):
        for _ in range(executions):
            parent = self.rng.choice(self.corpus)
            child = self.mutate(parent)
            if self._execute(child) and self.guided:
                self.corpus.append(child)
        return self


def minimize(target, data, allowed, sig):
    """Shrink a crashing input while it still crashes the same way: try
    deleting chunks, halving the chunk size when nothing more can go."""
    def same(d):
        try:
            target(d)
        except allowed:
            return False
        except Exception as e:                   # noqa: BLE001
            return signature(e) == sig
        return False

    chunk = max(1, len(data) // 2)
    while chunk >= 1:
        i, changed = 0, False
        while i < len(data):
            candidate = data[:i] + data[i + chunk:]
            if candidate != data and same(candidate):
                data, changed = candidate, True
            else:
                i += chunk
        if not changed:
            chunk //= 2
    return data
```

## 8.4 Blind against guided

To see what coverage guidance buys, start both fuzzers from the thinnest possible seed, a manifest with only an id, and give each five runs of 50,000 executions with different random seeds. The blind fuzzer mutates the seed but never keeps anything; the guided one keeps inputs that reach new lines.

```python
from tinklab import manifest, fuzz

SEEDS = [b"id = m001\n"]                       # a deliberately thin starting point
TOKENS = ["=", ",", "\n", "[load]", "after", "version", "requires", "weight", ".", "0", " "]
RUNS, EXECS = 5, 50000

found = {}
for guided in (False, True):
    kind = "coverage-guided" if guided else "blind mutation"
    print(f"{kind}, {EXECS} executions per run:")
    for seed in range(RUNS):
        f = fuzz.Fuzzer(manifest.parse, manifest.__file__, manifest.ManifestError,
                        SEEDS, TOKENS, seed=seed, guided=guided).run(EXECS)
        firsts = ", ".join(f"{n}" for _, n in sorted(f.crashes.values(), key=lambda v: v[1]))
        print(f"  run {seed}: {len(f.crashes)} bugs, {len(f.coverage)} lines,"
              f" corpus {len(f.corpus):3}, first hits at: {firsts or '-'}")
        if guided:
            for sig, (data, n) in f.crashes.items():
                found.setdefault(sig, data)

print("\nminimised crashing inputs from the guided runs:")
for sig, data in sorted(found.items()):
    small = fuzz.minimize(manifest.parse, data, manifest.ManifestError, sig)
    print(f"  {sig}: {len(data)} -> {len(small)} bytes: {small!r}")
```

It prints:

```
Output
blind mutation, 50000 executions per run:
  run 0: 0 bugs, 41 lines, corpus   1, first hits at: -
  run 1: 0 bugs, 41 lines, corpus   1, first hits at: -
  run 2: 1 bugs, 43 lines, corpus   1, first hits at: 8968
  run 3: 0 bugs, 33 lines, corpus   1, first hits at: -
  run 4: 0 bugs, 41 lines, corpus   1, first hits at: -
coverage-guided, 50000 executions per run:
  run 0: 3 bugs, 43 lines, corpus  12, first hits at: 2651, 6400, 17858
  run 1: 3 bugs, 43 lines, corpus  11, first hits at: 10454, 31298, 35815
  run 2: 2 bugs, 43 lines, corpus  12, first hits at: 4066, 5510
  run 3: 4 bugs, 44 lines, corpus  14, first hits at: 136, 9683, 14764, 37722
  run 4: 3 bugs, 43 lines, corpus  12, first hits at: 6708, 45229, 45890

minimised crashing inputs from the guided runs:
  AssertionError at line 56: 61 -> 14 bytes: b'[load]\nafter=,'
  IndexError at line 13: 18 -> 9 bytes: b'version=0'
  IndexError at line 20: 22 -> 9 bytes: b'requires='
  ZeroDivisionError at line 53: 38 -> 8 bytes: b'weight=0'
```

The blind fuzzer found one bug in five runs. The guided fuzzer found two to four bugs in every run, and in run 3 all four. Its corpus grew to 11 to 14 inputs, each a stepping stone: one that reached the `version` branch, one that reached `[load]`, and so on, so later mutations started deeper in the parser.

The minimised inputs are the bug reports a developer wants: `weight=0` divides by zero, `version=0` assumes three parts, `requires=` assumes a word, and `[load]` then `after=,` gives two empty entries that trip the duplicate check. Each is under 15 bytes, and each points straight at the line to fix. Notice too that a fuzzer finds what tests miss partly because it does not share the author's assumptions: no human writing tests for "duplicate load-after entries" would think to try two empty ones.

## 8.5 Fuzzing a real loader

For a real platform, fuzz every parser that reads files from mods:

- **Pick a target function** that takes bytes and either returns or raises an expected error. libFuzzer's equivalent is the `LLVMFuzzerTestOneInput(const uint8_t *Data, size_t Size)` function. For Python, Google's Atheris, announced in December 2020, is a coverage-guided fuzzing engine that also fuzzes native extensions through libFuzzer.
- **Seed with real files.** A few hundred real manifests and archives from the ecosystem give the fuzzer the format's shape for free. Minimise the seed corpus first (libFuzzer's `-merge=1` keeps only inputs that add coverage).
- **Write a dictionary** of the format's keywords and magic numbers.
- **Run it in continuous integration** for a few minutes on every change, and for hours overnight. Keep the corpus between runs so progress accumulates.
- **Turn every crash into a regression test**, using the minimised input, before fixing it.

Fuzz archive readers with extra care. The second book's Chapter 14 covered path traversal and decompression bombs; a fuzzer with a time and memory limit per input finds both kinds, as hangs and out-of-memory failures rather than exceptions.

## Exercises

1. Fix the four bugs so that every bad input raises `ManifestError`, then run the guided fuzzer for 200,000 executions and show it finds nothing.
2. Add a fifth bug of your own that only triggers when both a `[load]` section and a `requires` line with a version range are present. How many executions does the guided fuzzer need to find it, over five seeds?
3. The fuzzer's signature is the exception type and line. Give an example where two different bugs share a signature, and one where one bug produces two signatures, and propose a better signature.
