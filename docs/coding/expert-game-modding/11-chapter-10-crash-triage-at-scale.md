# Chapter 10: Crash Triage at Scale


A platform with a million players and a crash reporter receives thousands of reports a day. Nobody can read them one by one, and most of them are the same few bugs. Triage turns that stream into a short, ranked list of problems, each with the mod most likely to be responsible and a sense of how bad it is. The second book (16.3) covered collecting crash reports with consent. This chapter is about what to do with them once you have them.

## 10.1 Signatures: grouping reports that are the same bug

Two crashes from the same bug rarely have identical reports. Memory addresses differ between machines, line numbers differ between builds, and the top of the stack is often the same generic crash handler for every crash. A **signature** is a short string computed from a report so that reports from the same bug share it and reports from different bugs do not. Services built for this do it carefully. Sentry, for example, groups events by the stack frames it associates with the application, ignoring frames unrelated to the application, and normalises file names; events with the same fingerprint become one issue.

For game mods, a good signature follows four rules.

1. **Drop addresses and line numbers.** Keep module and function names.
2. **Skip frames that appear in every crash.** The crash handler, assertion helpers, operating system exception routines and the scripting runtime’s error functions say nothing about the cause.
3. **Keep the top few meaningful frames.** Three is a good starting point: enough to separate different bugs, few enough that small differences deeper in the stack do not split one bug into many.
4. **Keep the game’s frames.** A crash in the game’s widget code called by a mod’s panel is a different bug from a crash in the game’s save code, even if the same mod is installed.

## 10.2 Blame: which mod is responsible

The signature groups reports; **blame** assigns them. A crash rarely happens inside the mod’s own code. More often a mod passes a bad value to the game, and the game crashes several frames later. The practical rule is: walk down the stack from the top, and blame the first frame that belongs to a mod. To do that you need a map from modules (DLLs, assemblies, Lua files) to the mods that ship them, which the platform has because it installed them.

Blame is a hypothesis, not a verdict. A mod that hooks the game’s main loop appears in almost every stack and will collect blame it does not deserve. Use blame to route a report to an author, and let the author confirm.

## 10.3 Rates, not counts

The most common mistake in crash triage is ranking by count. A mod installed by 20,000 players will produce more crash reports than one installed by 1,500 even if it is far more stable. Rank by **rate**: crashes per thousand installs of the blamed mod. The install count comes from the platform’s download or launch statistics.

## 10.4 The triage module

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

## 10.5 Triage in action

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

## 10.6 Running triage as a service

A production triage pipeline adds a few things to this core.

- **Symbolication.** Native crash reports contain addresses. Turn them into function names with symbol files before computing signatures, or every build gets its own signatures.
- **Regression alerts.** Track each signature’s rate per day and per version, and alert when a new signature appears or an old one jumps after a release.
- **Author routing.** Send each bucket to its blamed mod’s issue tracker, with a few sample reports, after removing personal data as Chapter 1 described.
- **Feedback.** When an author says a bucket is not theirs, record that, and use it to improve blame, for example by adding a frame to the skip list.

## Exercises

1. Some mods hook the game’s main loop and appear in nearly every stack. Add a `never_blame` set to `blame` and show how it changes the result when a hook mod’s frame is added to the bottom of every stack.
2. Change `triage` to compute the rate per mod version using a dictionary of installs per version, and report whether BetterUI 2.3.0 crashes more often than 2.2.1 when 12,000 players run 2.3.0 and 8,000 run 2.2.1.
3. Write `regressions(today_rows, yesterday_rows, factor=2.0)` that lists signatures that are new today or whose rate at least doubled.
