# Chapter 8: Designing Mod APIs and Frameworks


The most successful mods are platforms: other mods build on them. A framework mod that hundreds of others depend on carries the same duty as a game engine: if you break it, you break everything on top. This chapter shows how to design the three main kinds of extension point (events, services and data registries), how to version them so dependants survive your updates, and how to deprecate safely. The running code is `modapi.py`, a small framework you can run and extend.

## 8.1 When a mod becomes a platform

You are designing an API the moment another mod uses your code. If you do not design it, other modders will patch your internals with Harmony or Mixin, and every refactor you make will break them. A deliberate API gives them something stable and gives you freedom inside.

There are four ways to let other mods extend yours:

| Extension point | How others use it | Good for | Examples |
| --- | --- | --- | --- |
| Data registry | Add entries to your tables (items, recipes, quests) | Content | RimWorld defs, Factorio prototypes, Content Patcher packs |
| Events | React to things your mod does, or change them | Behaviour hooks | Fabric API events, the NeoForge event bus |
| Services | Call functions you provide | Queries and actions | SMAPI mod-provided APIs, Factorio remote interfaces |
| Patching your code | Change your internals | Nothing; it is what happens when the others are missing |  |

## 8.2 Decide what is public

Everything other mods can reach is your API, whether you meant it or not. Draw the line explicitly:

1. **Put the public surface in one place**: one module, one namespace or one interface. Everything else is internal and named as such.
2. **Expose verbs and nouns, not machinery.** `price(item)` and a `price_query` event are an API. Your price cache is not.
3. **Namespace every ID** with your mod ID, and require other mods to namespace theirs.
4. **Return copies or read-only views** of your data, so other mods cannot change your state behind your back.
5. **Write the contract down**: what each function returns, what each event guarantees, and what may change between versions.

## 8.3 Events

An event bus lets other mods run code when something happens and, for some events, change the outcome. Design questions, with the answers `modapi.py` uses:

- **Order.** Handlers run by priority, highest first, then registration order. Publish what priorities mean (for example, “use negative priorities to see other mods’ final values”).
- **Cancellation.** An event may be cancellable. Handlers after a cancellation are skipped unless they ask to receive cancelled events, which logging and auditing mods need. NeoForge and Bukkit offer the same choice.
- **Errors.** One broken handler must not stop the others, and the log must name the mod responsible.
- **Mutability.** Say which fields of the event handlers may change. Here only `price` is meant to change.

```python
"""modapi.py: the pieces of a mod API that other mods build on.

EventBus        named events, priorities, cancellation, error isolation
ServiceRegistry versioned services: providers publish, consumers ask for a range
deprecated()    a decorator that warns once per caller mod, naming the replacement
"""
import functools
import warnings


def parse(v):
    return tuple(int(p) for p in v.split("."))


def compatible(have, want):
    """Same major version, and at least the wanted minor.patch (semver caret)."""
    h, w = parse(have), parse(want)
    return h[0] == w[0] and h >= w


class Event:
    def __init__(self, name, **data):
        self.name, self.data, self.cancelled = name, data, False

    def cancel(self):
        self.cancelled = True


class EventBus:
    def __init__(self, log=print):
        self.handlers, self.log = {}, log

    def on(self, name, handler, owner, priority=0, receive_cancelled=False):
        self.handlers.setdefault(name, []).append(
            (priority, len(self.handlers.get(name, [])), owner, handler, receive_cancelled))
        self.handlers[name].sort(key=lambda h: (-h[0], h[1]))

    def fire(self, name, **data):
        event = Event(name, **data)
        for priority, _, owner, handler, receive_cancelled in self.handlers.get(name, []):
            if event.cancelled and not receive_cancelled:
                continue
            try:
                handler(event)
            except Exception as e:  # noqa: BLE001 - one broken mod must not stop the rest
                self.log(f"ERROR in {owner} handling {name}: {e!r}")
        return event


class ServiceRegistry:
    def __init__(self):
        self.services = {}        # name -> list of (version, owner, impl)

    def provide(self, name, version, owner, impl):
        self.services.setdefault(name, []).append((version, owner, impl))

    def get(self, name, want):
        """Newest compatible provider, or a clear error that lists what exists."""
        offers = sorted(self.services.get(name, []), key=lambda s: parse(s[0]), reverse=True)
        for version, owner, impl in offers:
            if compatible(version, want):
                return impl
        found = ", ".join(f"{v} from {o}" for v, o, _ in offers) or "none"
        raise LookupError(f"service {name} ^{want} not available (found: {found})")


def deprecated(replacement, removal):
    """Warn once per call site, naming the replacement and the removal version."""
    def wrap(fn):
        seen = set()

        @functools.wraps(fn)
        def inner(*args, **kwargs):
            import inspect
            caller = inspect.stack()[1]
            key = (caller.filename, caller.lineno)
            if key not in seen:
                seen.add(key)
                warnings.warn(f"{fn.__qualname__} is deprecated and will be removed in "
                              f"{removal}; use {replacement} instead "
                              f"(called from {caller.filename.rsplit('/', 1)[-1]}:{caller.lineno})",
                              DeprecationWarning, stacklevel=2)
            return fn(*args, **kwargs)
        return inner
    return wrap
```

## 8.4 Services and semantic versioning

A service is an object your mod publishes for others to call. The consumer asks for a version range, not an exact version, so it keeps working through your compatible updates. That only works if your version numbers mean something. **Semantic versioning** gives them a meaning:

| Change | Version part | Example |
| --- | --- | --- |
| You removed or changed something dependants use | Major | 2.4.1 to 3.0.0 |
| You added something, and nothing old changed | Minor | 2.4.1 to 2.5.0 |
| You fixed a bug without changing the API | Patch | 2.4.1 to 2.4.2 |

A consumer that asks for `^2.1.0` accepts any 2.x at or above 2.1.0, because every such version promises to contain everything 2.1.0 had. It refuses 3.0.0, because a major version may have removed something it needs.

## 8.5 Deprecation

You cannot remove a function in a minor version, but you can announce its removal. A good deprecation warning tells the dependant author exactly three things: what is going away, when, and what to use instead. It should appear once per call site, not once per call, or it floods the log.

The demo puts all of this together. The framework mod `coinage` publishes economy version 2.4.1, with a `price_query` event and an old `get_price` name from 1.x kept as a deprecated alias. Three mods hook the event: one adds 50% inflation, one gives a 10% guild discount at low priority so it applies last, and one has a bug:

```python
"""Three mods use the economy framework's API; one of them is broken."""
import warnings
from modapi import EventBus, ServiceRegistry, deprecated

warnings.simplefilter("always")
warnings.showwarning = lambda msg, *a, **k: print("WARN", msg)
bus, services = EventBus(), ServiceRegistry()


class EconomyV2:                                     # the framework mod "coinage"
    def __init__(self):
        self.prices = {"iron_plate": 3}

    def price(self, item):
        event = bus.fire("price_query", item=item, price=self.prices[item])
        return event.data["price"]

    @deprecated(replacement="price(item)", removal="3.0.0")
    def get_price(self, item):                       # the old 1.x name, kept for now
        return self.price(item)


services.provide("economy", "2.4.1", "coinage", EconomyV2())

# mod "guild_discounts": 10% off, runs late so it sees other mods' changes
bus.on("price_query", lambda e: e.data.update(price=round(e.data["price"] * 0.9, 2)),
       owner="guild_discounts", priority=-10)
# mod "inflation": +50%, normal priority
bus.on("price_query", lambda e: e.data.update(price=e.data["price"] * 1.5),
       owner="inflation")
# mod "broken_tax": a bug raises an exception
bus.on("price_query", lambda e: e.data["price"] / 0, owner="broken_tax", priority=5)

economy = services.get("economy", "2.1.0")
print("price:", economy.price("iron_plate"))
for _ in range(3):                                   # one call site, called three times
    print("old API:", economy.get_price("iron_plate"))
try:
    services.get("economy", "3.0.0")
except LookupError as e:
    print("LookupError:", e)

# cancellation: a tutorial mod freezes prices; low-priority mods do not run
bus.on("price_query", lambda e: e.cancel(), owner="tutorial", priority=100)
bus.on("price_query", lambda e: print("  audit saw a cancelled query for", e.data["item"]),
       owner="audit_log", priority=-100, receive_cancelled=True)
print("frozen price:", economy.price("iron_plate"))
```

```
Output
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
price: 4.05
WARN EconomyV2.get_price is deprecated and will be removed in 3.0.0; use price(item) instead (called from demo.py:37)
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
old API: 4.05
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
old API: 4.05
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
old API: 4.05
LookupError: service economy ^3.0.0 not available (found: 2.4.1 from coinage)
  audit saw a cancelled query for iron_plate
frozen price: 3
```

Read the output against the design. The price is 3 × 1.5 = 4.5, then 10% off, 4.05, because priorities fixed the order regardless of which mod loaded first. The broken mod is named in every error and the others still run. The deprecation warning appears once for the call site even though it ran three times. A request for version 3 fails with a message that says what does exist. When the tutorial cancels the query, only the audit handler, which asked for cancelled events, still runs.

## 8.6 Prefer data to code

Wherever other mods only need to add content, let them do it with data. A registry that accepts entries like `{"id": "lanterns:brass_lantern", "price": 12}` is easier to validate (Chapter 3), merge, diff, translate and keep compatible than any code API. RimWorld’s defs, Factorio’s prototypes and Content Patcher’s packs show how far data can go. Keep code APIs for behaviour that data cannot describe.

## 8.7 How the big frameworks do it

| Framework | Events | Services | Notes worth copying |
| --- | --- | --- | --- |
| Fabric API | Typed `Event<T>` objects holding callback interfaces, registered with `register` | Plain Java classes in API modules | Small, separately versioned modules; events are fields, so they are discoverable in an IDE |
| NeoForge | An event bus with priorities and cancellable events | Capabilities and registries | Handlers can choose to receive cancelled events |
| SMAPI (Stardew Valley) | C# events on `helper.Events` | A mod returns an API object from `GetApi()`; others fetch it with `helper.ModRegistry.GetApi<T>("author.ModId")` | Consumers declare only the interface members they use, so unrelated additions never break them |
| Factorio | `script.on_event` for game events; mods can raise custom events | `remote.add_interface` and `remote.call` | Each mod runs in its own Lua state, so interfaces are the only door |

SMAPI’s approach to interfaces deserves special mention: because a consumer describes only the methods it calls, the provider can add methods freely without breaking anyone, which is exactly the minor-version promise.

## 8.8 Keeping the promise

1. **Publish an API document and an example mod** that uses every extension point. The example doubles as a test.
2. **Write contract tests**: a test suite that exercises the public API as a dependant would. If a change breaks a contract test, it is a major version.
3. **Keep a changelog section for the API** separate from gameplay changes.
4. **Deprecate for at least one minor version** before removing anything, and keep a migration note for each removal.
5. **Ask your dependants.** Before a major version, contact the authors of the most-used dependent mods and give them time.

## Exercises

1. Add a circuit breaker to `EventBus`: after a handler raises three exceptions, disable it, log one line saying so, and stop calling it.
2. Add `ServiceRegistry.get_optional(name, want)` that returns `None` instead of raising when nothing compatible exists, and use it to write a mod that works with or without the economy framework.
3. The economy framework wants to change `price(item)` to `price(item, buyer)`. Plan the change so no existing dependant breaks in 2.x, and state what happens in 3.0.
4. For each of these changes to the economy API, give the new version number starting from 2.4.1: (a) fix a rounding bug; (b) add a `sell_price` function; (c) rename the `price_query` event; (d) add an optional `quantity` field to the event.
