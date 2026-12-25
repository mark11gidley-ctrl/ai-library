# Chapter 5: Harmony in Depth


The first book introduced Harmony’s four patch types and five compatibility rules (first book, 8.5). That is enough for a small mod. Large mods, and mods that share methods with dozens of others, need to understand exactly how Harmony orders patches, what happens when a prefix skips the original, how to pass data between a prefix and a postfix, when a transpiler is justified, and how to debug patches in a player’s install. This chapter covers each, with C# listings (**not run**: no .NET runtime or game was available) and a runnable Python model of Harmony’s rules, `hooks.py`, so you can test your understanding.

Harmony comes in two flavours. **Harmony** (pardeike/Harmony) is the original, used directly by RimWorld and many other games. **HarmonyX** is a fork maintained by the BepInEx project and shipped with BepInEx. They share the API, but differ in a few rules that matter, which 5.3 covers.

## 5.1 A model you can run

`hooks.py` wraps a Python function with prefixes, postfixes and finalizers that belong to owners, sorted by priority, with a switch for the Harmony and HarmonyX rules on skipping:

```python
"""hooks.py: a runtime patcher for Python, modelled on Harmony.

Patches wrap a function on an object (a module or class). Each patch belongs
to an owner (a mod id) and may be a prefix, postfix or finalizer.

  prefix(args, state)          -> return False to skip the original
  postfix(args, result, state) -> may replace result.value
  finalizer(args, error, result) -> return an exception to raise, or None to swallow

skip_mode "harmony":  the first prefix returning False also skips later prefixes
skip_mode "harmonyx": every prefix runs; each can read state.run_original
"""
import functools

_REGISTRY = {}   # (id(target), name) -> PatchInfo


class Result:
    def __init__(self):
        self.value = None


class State:
    def __init__(self):
        self.run_original = True


class PatchInfo:
    def __init__(self, target, name):
        self.target, self.name = target, name
        self.original = getattr(target, name)
        self.prefixes, self.postfixes, self.finalizers = [], [], []
        self.skip_mode = "harmony"

    def ordered(self, patches):
        """Higher priority first; ties keep registration order (stable sort)."""
        return [p for p in sorted(patches, key=lambda p: -p["priority"])]

    def build(self, skip_mode):
        original, info = self.original, self

        @functools.wraps(original)
        def replacement(*args, **kwargs):
            call = {"args": list(args), "kwargs": kwargs}
            state, result, error = State(), Result(), None
            try:
                for p in info.ordered(info.prefixes):
                    if skip_mode == "harmony" and not state.run_original:
                        break
                    if p["fn"](call, state) is False:
                        state.run_original = False
                if state.run_original:
                    result.value = original(*call["args"], **call["kwargs"])
                for p in info.ordered(info.postfixes):
                    p["fn"](call, result, state)
            except Exception as e:           # noqa: BLE001 - finalizers decide
                error = e
            for p in info.ordered(info.finalizers):
                error = p["fn"](call, error, result)
            if error is not None:
                raise error
            return result.value

        replacement.__patch_info__ = self
        return replacement


def patch(target, name, owner, prefix=None, postfix=None, finalizer=None,
          priority=400, skip_mode="harmony"):
    key = (id(target), name)
    info = _REGISTRY.get(key) or PatchInfo(target, name)
    _REGISTRY[key] = info
    info.skip_mode = skip_mode
    for kind, fn in (("prefixes", prefix), ("postfixes", postfix),
                     ("finalizers", finalizer)):
        if fn:
            getattr(info, kind).append({"fn": fn, "owner": owner, "priority": priority})
    setattr(target, name, info.build(info.skip_mode))


def unpatch_all(owner):
    """Remove every patch an owner made; restore originals that have none left."""
    for key, info in list(_REGISTRY.items()):
        for kind in ("prefixes", "postfixes", "finalizers"):
            setattr(info, kind, [p for p in getattr(info, kind) if p["owner"] != owner])
        if not (info.prefixes or info.postfixes or info.finalizers):
            setattr(info.target, info.name, info.original)
            del _REGISTRY[key]
        else:
            setattr(info.target, info.name, info.build(info.skip_mode))


def report():
    """Who patches what: the list a support thread needs."""
    lines = []
    for info in _REGISTRY.values():
        owners = sorted({p["owner"] for k in ("prefixes", "postfixes", "finalizers")
                         for p in getattr(info, k)})
        lines.append(f"{info.target.__name__}.{info.name}: {', '.join(owners)}")
    return sorted(lines)
```

Like Harmony, the model keeps the original function, rebuilds one replacement whenever patches change, and records owners, so any mod’s patches can be removed and the original restored. Unlike Harmony, it wraps the function instead of rewriting machine code, which is enough to study the rules.

## 5.2 Order: priority, before and after

When several mods patch one method, Harmony sorts each kind of patch by **priority**, highest first, then by registration order. Named priorities are constants on the `Priority` class:

| Constant | Value |
| --- | --- |
| `Priority.First` | 800 |
| `Priority.VeryHigh` | 700 |
| `Priority.High` | 600 |
| `Priority.HigherThanNormal` | 500 |
| `Priority.Normal` (default) | 400 |
| `Priority.LowerThanNormal` | 300 |
| `Priority.Low` | 200 |
| `Priority.VeryLow` | 100 |
| `Priority.Last` | 0 |

Two attributes give finer control: `[HarmonyBefore("other.mod.id")]` and `[HarmonyAfter("other.mod.id")]` place your patch relative to a specific Harmony ID. Use them only for a known interaction you have tested, and say so in a comment; a web of before and after rules between many mods becomes impossible to reason about.

```csharp
// not run: a postfix that must see the value after another mod has changed it
[HarmonyPatch(typeof(Trader), nameof(Trader.GetPrice))]
internal static class FinalPriceDisplayPatch
{
    [HarmonyAfter("com.example.economyoverhaul")]
    [HarmonyPriority(Priority.Low)]
    private static void Postfix(ref int __result) => PriceLog.Record(__result);
}
```

## 5.3 Skipping the original: Harmony and HarmonyX differ

A prefix with a `bool` return type can return `false` to skip the original method. What happens to the other patches depends on the flavour:

|  | Harmony | HarmonyX (BepInEx) |
| --- | --- | --- |
| Original method | Skipped | Skipped |
| Prefixes after the one that returned false | Skipped, except prefixes with no side effects | Run by default |
| Postfixes and finalizers | Run | Run |
| How a prefix learns the original will be skipped | `ref bool __runOriginal` parameter | `ref bool __runOriginal` parameter |

The Harmony rule creates a trap for any mod that does something in a prefix and expects to undo or finish it in a postfix. The demo registers three mods on one method: mod B returns false at high priority (blocking experience in a tutorial), mod A doubles the argument, and mod C counts calls with a prefix and a postfix:

```python
"""Two mods patch the same game method. Run under both skip modes."""
import types
import hooks


def make_game():
    game = types.SimpleNamespace(__name__="Player", log=[])

    def gain_xp(amount):
        game.log.append(f"original gained {amount}")
        return amount
    game.gain_xp = gain_xp
    return game


for mode in ("harmony", "harmonyx"):
    game = make_game()

    # Mod A: double XP by changing the argument (does not skip)
    def double(call, state):
        call["args"][0] *= 2

    # Mod B: block XP while in a tutorial (skips the original)
    def tutorial_block(call, state):
        return False

    # Mod C: count every XP event, before and after; needs both halves to run
    counter = {"started": 0, "finished": 0}

    def count_start(call, state):
        counter["started"] += 1

    def count_end(call, result, state):
        counter["finished"] += 1
        if not state.run_original:
            result.value = 0               # report 0 gained when skipped

    hooks.patch(game, "gain_xp", "mod_b", prefix=tutorial_block, priority=600,
                skip_mode=mode)
    hooks.patch(game, "gain_xp", "mod_a", prefix=double, skip_mode=mode)
    hooks.patch(game, "gain_xp", "mod_c", prefix=count_start, postfix=count_end,
                priority=300, skip_mode=mode)
    value = game.gain_xp(10)
    print(f"[{mode}] returned {value}, log={game.log}, counter={counter}")
    print("   patches:", hooks.report())
    hooks.unpatch_all("mod_b")
    value = game.gain_xp(10)
    print(f"[{mode}] without mod_b: returned {value}, log={game.log}, counter={counter}")
    for owner in ("mod_a", "mod_c"):
        hooks.unpatch_all(owner)
    print("   patches left:", hooks.report())
```

```
Output
[harmony] returned 0, log=[], counter={'started': 0, 'finished': 1}
   patches: ['Player.gain_xp: mod_a, mod_b, mod_c']
[harmony] without mod_b: returned 20, log=['original gained 20'], counter={'started': 1, 'finished': 2}
   patches left: []
[harmonyx] returned 0, log=[], counter={'started': 1, 'finished': 1}
   patches: ['Player.gain_xp: mod_a, mod_b, mod_c']
[harmonyx] without mod_b: returned 20, log=['original gained 20'], counter={'started': 2, 'finished': 2}
   patches left: []
```

Under the Harmony rule, mod C’s postfix ran but its prefix did not, so its counters disagree. In a real mod the prefix might open a timer, take a lock or push a value on a stack that the postfix pops: half a pair is a bug. HarmonyX runs every prefix by default for exactly this reason. The defensive pattern works under both: never start something in a prefix that the postfix must finish unless you pass it through `__state` (5.5), and in the postfix check whether the prefix actually ran.

## 5.4 Injected parameters

Harmony fills a patch method’s parameters by name. The ones you will use most:

| Parameter | Meaning |
| --- | --- |
| Same name as an original parameter | That argument; add `ref` to change it (prefix) |
| `__instance` | The object the method was called on (not for static methods) |
| `__result` | The return value; `ref` lets a prefix set it when skipping, or a postfix change it |
| `__state` | A value of any type you choose, passed from your prefix to your postfix |
| `___fieldName` (three underscores) | A private field of the instance; `ref` to write it |
| `__args` | All arguments as `object[]` |
| `__originalMethod` | The `MethodBase` being patched |
| `__runOriginal` | Whether the original will run; `ref` lets a prefix change it |
| `__exception` | In a finalizer, the exception thrown, or null |

```csharp
// not run: read and write private state without reflection boilerplate
[HarmonyPatch(typeof(Turret), "Fire")]
internal static class TurretHeatPatch
{
    private static void Postfix(Turret __instance, ref float ___heat, bool __runOriginal)
    {
        if (!__runOriginal) return;          // another mod skipped Fire: nothing to cool
        ___heat = Math.Max(0f, ___heat - CoolingConfig.ExtraCooling.Value);
    }
}
```

## 5.5 Passing state from prefix to postfix

`__state` is the safe way to pair a prefix and a postfix. Each patch class gets its own state slot per call, so two mods never share it. A timing patch that logs slow calls:

```csharp
// not run: measure a method's duration with a paired prefix and postfix
[HarmonyPatch(typeof(PathFinder), nameof(PathFinder.FindPath))]
internal static class PathTimingPatch
{
    private static void Prefix(out long __state) => __state = Stopwatch.GetTimestamp();

    private static void Postfix(long __state)
    {
        double ms = (Stopwatch.GetTimestamp() - __state) * 1000.0 / Stopwatch.Frequency;
        if (ms > 5.0) Plugin.Log.LogWarning($"FindPath took {ms:F1} ms");
    }
}
```

If the prefix did not run (another prefix skipped it under the Harmony rule), the postfix receives the type’s default value, here 0, and would log a huge duration. Guard against it: `if (__state == 0) return;`.

## 5.6 Finalizers

A finalizer runs after the original and all postfixes, even if something threw. It receives the exception and returns the exception to throw, or null to swallow it. Use finalizers to contain known crashes in game code your mod triggers, never to hide your own bugs:

```csharp
// not run: stop a known vanilla crash from closing the game, and log it once
[HarmonyPatch(typeof(Inventory), nameof(Inventory.SortByValue))]
internal static class SortCrashGuard
{
    private static bool warned;

    private static Exception Finalizer(Exception __exception)
    {
        if (__exception is NullReferenceException && !warned)
        {
            warned = true;
            Plugin.Log.LogWarning("SortByValue failed on an empty slot; skipped sorting.");
            return null;                     // swallow this known case
        }
        return __exception;                  // everything else still surfaces
    }
}
```

## 5.7 Transpilers

A transpiler receives the original method’s IL instructions at patch time and returns a new list. It can change code in the middle of a method, which no prefix or postfix can reach. It is also the patch type most likely to break when the game updates, and the hardest for other mods to coexist with. Use it when the change cannot be made any other way, and write it to fail safely.

IL is a stack machine. `ldc.i4.s 100` pushes the constant 100; `call` calls a method, taking its arguments from the stack and pushing its result. Suppose a method uses a hard-coded stack size of 100 that you want players to configure:

```csharp
// not run: replace a hard-coded constant with a call to a config getter
[HarmonyPatch(typeof(ItemStack), nameof(ItemStack.CanMerge))]
internal static class StackSizeTranspiler
{
    private static IEnumerable<CodeInstruction> Transpiler(IEnumerable<CodeInstruction> instructions)
    {
        var matcher = new CodeMatcher(instructions)
            .MatchStartForward(new CodeMatch(ci => ci.LoadsConstant(100)));

        if (matcher.IsInvalid)
        {
            Plugin.Log.LogError("CanMerge: constant 100 not found; stack size patch skipped.");
            return instructions;             // leave the method untouched
        }

        matcher.SetInstruction(new CodeInstruction(OpCodes.Call,
            AccessTools.Method(typeof(StackConfig), nameof(StackConfig.GetMaxStack))));
        return matcher.InstructionEnumeration();
    }
}
```

Three habits make transpilers survivable:

1. **Match by meaning, not position.** `LoadsConstant(100)` matches whichever opcode the compiler chose (`ldc.i4.s` for small numbers, `ldc.i4` for larger ones); matching index 7 breaks on any change.
2. **Match exactly as much as you need to be sure**, such as the constant plus the field load next to it, and no more.
3. **If the match fails, return the original instructions unchanged and log why.** A transpiler that throws can take down every other patch on that method.

Before writing a transpiler, ask the other mods’ authors whether they patch the same method, and ask the developer whether the value could be made data-driven.

## 5.8 Private members and reverse patches

`AccessTools` finds members by name, including private ones, and builds fast accessors:

```csharp
// not run: fast typed access to a private field and a private method
private static readonly AccessTools.FieldRef<Colony, int> FoodStored =
    AccessTools.FieldRefAccess<Colony, int>("foodStored");

int food = FoodStored(colony);               // read
FoodStored(colony) = food + 10;              // write

MethodInfo recalc = AccessTools.Method(typeof(Colony), "RecalculateMorale");
```

A **reverse patch** copies an original method’s body into a stub of yours, so you can call the unmodified original (before any other mod’s patches) or a private method as if it were your own:

```csharp
// not run: call the original, unpatched implementation of a private method
[HarmonyPatch]
internal static class ColonyReverse
{
    [HarmonyReversePatch]
    [HarmonyPatch(typeof(Colony), "RecalculateMorale")]
    public static void RecalculateMorale(Colony instance) =>
        throw new NotImplementedException("replaced by Harmony at patch time");
}
```

Creating accessors once and storing them in static fields matters: looking members up by name on every call is slow.

## 5.9 Methods that resist patching

| Problem | Symptom | What to do |
| --- | --- | --- |
| Inlining | Your patch works when the method is called one way but not another | The runtime copied a small method’s body into its callers; patch the callers instead |
| Property | You cannot find the method to patch | A property `Health` compiles to `get_Health` and `set_Health`; use `MethodType.Getter` or `MethodType.Setter` in `[HarmonyPatch]` |
| Constructor | Same | Use `MethodType.Constructor` with the parameter types |
| Generic method | The patch applies to one instantiation, or none | Patch the specific closed generic method, and test each type you care about |
| IL2CPP game | A patch has no effect | The native code may call the function directly or inline it; patch a caller, or the callback that Il2CppInterop exposes |
| Async method or iterator | The code you want is not in the method you see | The compiler moved it into a generated state machine class; patch its `MoveNext` |

## 5.10 Debugging patches in a player’s install

Most support questions about Harmony mods reduce to “who else patches this method?” Answer it in code:

```csharp
// not run: log every method patched by any mod, with the owners of each patch
foreach (MethodBase method in Harmony.GetAllPatchedMethods())
{
    Patches info = Harmony.GetPatchInfo(method);
    Plugin.Log.LogInfo($"{method.DeclaringType?.FullName}.{method.Name}: " +
                       string.Join(", ", info.Owners));
}
```

The Python model’s `hooks.report()` is the same idea. Ship a configuration option or console command that writes this report, and ask players to attach it to bug reports. Harmony can also write a detailed log of the code it generates: set `Harmony.DEBUG = true` before patching with the original Harmony (it writes `harmony.log.txt` to the desktop), or turn up HarmonyX’s log level in BepInEx’s configuration.

## 5.11 Rules for large Harmony mods

The first book’s five rules still hold. Large mods add these:

1. **One Harmony ID per mod, and every patch in one place.** A `Patches` folder with one class per patched method makes your patch surface reviewable.
2. **Log your patch surface at start-up**, and refuse to patch when an expected method is missing (Chapter 4, 4.6).
3. **Pair prefixes and postfixes only through `__state`**, and check whether the prefix ran.
4. **Return early instead of skipping.** If you can achieve the change by adjusting arguments or the result, do that instead of returning false.
5. **Keep patches thin.** A patch should call into your own well-tested code, not contain your mod’s logic.
6. **Offer an API instead of asking others to patch you** (Chapter 8).

## Exercises

1. Extend `hooks.patch` with `before` and `after` lists of owner IDs, so a patch can be placed relative to another owner’s patch of the same kind regardless of priority. Test it with three owners.
2. Using `hooks.py`, write a finalizer that turns a `ZeroDivisionError` from a patched `average(values)` function into a return value of 0, while letting every other exception through.
3. Rewrite mod C from 5.3 so its counters stay consistent under both skip modes. Use the `state` argument as a stand-in for `__state`.
4. A player reports that your postfix on `Enemy.get_Speed` has no effect when enemies are spawned by a wave system, but works for enemies placed in the editor. Give two likely causes from 5.9 and how you would confirm each.
