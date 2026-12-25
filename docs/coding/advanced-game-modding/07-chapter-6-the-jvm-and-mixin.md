# Chapter 6: The JVM and Mixin


Minecraft: Java Edition is the largest code-modding ecosystem in the world, and everything in it rests on two JVM features: class loaders, which decide where classes come from, and bytecode transformation, which lets a loader change a class as it loads. This chapter builds a working plugin loader in plain Java so you can see class loading and service discovery run, then goes deep on Mixin: injection points, cancellation, the MixinExtras operations that keep mods compatible, accessors, and mappings.

## 6.1 Class loaders in one page

A JVM program does not load all its code at start-up. When code first uses a class, a **class loader** finds its bytecode, defines the class, and links it. Class loaders form a tree: each asks its parent first, so core classes always come from the JVM itself. A loader can also hold its own set of jars, which is how a game can load a plugin’s classes without mixing them into its own.

Two consequences matter to modders:

1. **Identity includes the loader.** The same class name loaded by two loaders is two different classes. A plugin and the game must share the API classes through a common parent loader, or a plugin object will not match the game’s interface.
2. **Loading is the moment of change.** A loader that can rewrite bytecode before defining a class can change any class it loads. Mixin works this way: Fabric and NeoForge run the game through a class loader that applies mixins as each game class loads.

## 6.2 A plugin loader in plain Java

This small game discovers plugins in jar files with `java.util.ServiceLoader`, gives each plugin its own class loader whose parent holds the API, checks API versions, namespaces every ID, and isolates a plugin that throws. It was compiled and run with Java 21.

The API is a separate jar that both the game and plugins compile against:

```java
package tinkerton.api;

/** Every plugin implements this. The game finds implementations with ServiceLoader. */
public interface GamePlugin {
    String id();
    String requiredApi();          // e.g. "2.1": same major, at least this minor
    void onLoad(GameApi api);
}
```

```java
package tinkerton.api;

import java.util.function.Consumer;

/** The only door plugins get into the game. */
public interface GameApi {
    String API_VERSION = "2.3";
    void registerItem(String id, String name, int value);
    void onCraft(Consumer<String> listener);
    void log(String message);
}
```

The game:

```java
package tinkerton.game;

import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;
import java.util.*;
import java.util.function.Consumer;
import tinkerton.api.GameApi;
import tinkerton.api.GamePlugin;

public final class Game implements GameApi {
    private final Map<String, String> items = new TreeMap<>();
    private final List<Consumer<String>> craftListeners = new ArrayList<>();
    private String currentPlugin = "game";

    public void registerItem(String id, String name, int value) {
        String key = currentPlugin + ":" + id;              // namespace every ID
        items.put(key, name + " (" + value + ")");
    }
    public void onCraft(Consumer<String> listener) { craftListeners.add(listener); }
    public void log(String message) { System.out.println("[" + currentPlugin + "] " + message); }

    static boolean compatible(String have, String need) {
        String[] h = have.split("\\."), n = need.split("\\.");
        return h[0].equals(n[0]) && Integer.parseInt(h[1]) >= Integer.parseInt(n[1]);
    }

    void loadPlugins(File dir) throws Exception {
        File[] jars = dir.listFiles((d, name) -> name.endsWith(".jar"));
        Arrays.sort(jars);                                   // same order on every machine
        for (File jar : jars) {
            // One class loader per plugin: its classes cannot clash with another plugin's.
            URLClassLoader loader = new URLClassLoader(new URL[]{jar.toURI().toURL()},
                                                       GameApi.class.getClassLoader());
            for (GamePlugin plugin : ServiceLoader.load(GamePlugin.class, loader)) {
                if (!compatible(API_VERSION, plugin.requiredApi())) {
                    System.out.println("SKIP " + plugin.id() + ": needs API "
                            + plugin.requiredApi() + ", game has " + API_VERSION);
                    continue;
                }
                currentPlugin = plugin.id();
                try {
                    plugin.onLoad(this);
                } catch (RuntimeException e) {               // isolate a broken plugin
                    System.out.println("DISABLED " + plugin.id() + ": " + e);
                } finally {
                    currentPlugin = "game";
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        Game game = new Game();
        game.registerItem("iron_plate", "Iron plate", 3);
        game.loadPlugins(new File(args[0]));
        System.out.println("Items: " + game.items);
        for (Consumer<String> l : game.craftListeners) l.accept("game:iron_plate");
    }
}
```

A plugin is a class plus one text file, `META-INF/services/tinkerton.api.GamePlugin`, containing the class’s full name `com.example.lanterns.LanternsPlugin`. That file is how `ServiceLoader` finds implementations without scanning:

```java
package com.example.lanterns;

import tinkerton.api.GameApi;
import tinkerton.api.GamePlugin;

public final class LanternsPlugin implements GamePlugin {
    public String id() { return "lanterns"; }
    public String requiredApi() { return "2.1"; }
    public void onLoad(GameApi api) {
        api.registerItem("lantern", "Lantern", 12);
        api.onCraft(item -> api.log("saw craft of " + item));
        api.log("loaded");
    }
}
```

With that plugin and a second one that asks for API 2.5, built as `plugins/lanterns.jar` and `plugins/zz_future.jar`:

```
Output
[lanterns] loaded
SKIP future: needs API 2.5, game has 2.3
Items: {game:iron_plate=Iron plate (3), lanterns:lantern=Lantern (12)}
[game] saw craft of game:iron_plate
```

The last line shows a subtle bug that real loaders also have to solve: the craft listener belongs to `lanterns`, but it runs later, after the loader has reset `currentPlugin`, so its log line is attributed to the game. Errors from that listener would be blamed on the wrong code. Exercise 2 fixes it.

The same structure, at far larger scale, is what Fabric and NeoForge provide: a manifest instead of a services file, dependency resolution, entry points, and a transforming class loader underneath.

## 6.3 Mixin injection points

A mixin is a class annotated with `@Mixin(Target.class)` whose methods are merged into the target class when it loads. Each injector annotation says where its code goes. The `at` value names an **injection point**:

| Injection point | Where your code runs |
| --- | --- |
| `@At("HEAD")` | At the start of the method |
| `@At("RETURN")` | Before every return statement |
| `@At("TAIL")` | Before the final return only |
| `@At(value = "INVOKE", target = "...")` | Just before a call to the named method |
| `@At(value = "FIELD", target = "...")` | At a read or write of the named field |
| `@At("CONSTANT")` | At a constant (used with `@ModifyConstant`) |

`shift = At.Shift.AFTER` moves the point to just after the call or field access, and `ordinal = 1` picks the second match when there are several.

Cancelling works through the callback object. A cancellable injection at the head of a method that returns a value:

```java
// not run: Fabric, Minecraft 26.1, Mojang names; listed in lanternmod.mixins.json
@Mixin(Player.class)
public abstract class PlayerFallDamageMixin {
    @Inject(method = "causeFallDamage", at = @At("HEAD"), cancellable = true)
    private void lanternmod$softLanding(double distance, float multiplier,
                                        DamageSource source,
                                        CallbackInfoReturnable<Boolean> cir) {
        if (LanternConfig.noFallDamageWhileGliding() && ((Player) (Object) this).isFallFlying()) {
            cir.setReturnValue(false);       // skip the rest of the method
        }
    }
}
```

Cancelling from `HEAD` is the Mixin equivalent of a Harmony prefix returning false, with the same cost: every other mod’s code later in that method stops running for that call. Cancel only under a narrow condition, as here.

## 6.4 Modify instead of replace: MixinExtras

Some Mixin annotations are exclusive: only one mod can apply them to a given spot. `@Overwrite` replaces a whole method, and `@Redirect` replaces one call; if two mods redirect the same call, one of them fails. MixinExtras, a library bundled with Fabric Loader since version 0.15 and with NeoForge, adds operations that **chain** instead, so many mods can change the same spot:

| Instead of | Use | Why |
| --- | --- | --- |
| `@Redirect` on a call | `@WrapOperation` | Each mod wraps the call and calls `original.call(...)`; wrappers stack |
| `@Overwrite` or a cancel to change a result | `@ModifyReturnValue` | Each mod adjusts the value in turn |
| `@Redirect` on a condition | `@ModifyExpressionValue` | Changes the value an expression produced, chainably |
| A cancellable `HEAD` inject that only sometimes skips | `@WrapMethod` | Wraps the whole method; call the original or not, and other wrappers still run |

```java
// not run: halve the cost of anvil repairs, compatibly with other mods
@Mixin(AnvilMenu.class)
public abstract class AnvilCostMixin {
    @ModifyReturnValue(method = "getCost", at = @At("RETURN"))
    private int lanternmod$cheaperRepairs(int original) {
        return Math.max(1, original / 2);
    }
}
```

```java
// not run: wrap a call so other mods' wrappers of the same call still run
@Mixin(FurnaceBlockEntity.class)
public abstract class FurnaceFuelMixin {
    @WrapOperation(method = "serverTick",
        at = @At(value = "INVOKE",
                 target = "Lnet/minecraft/world/level/block/entity/AbstractFurnaceBlockEntity;getBurnDuration(Lnet/minecraft/world/item/ItemStack;)I"))
    private static int lanternmod$longerBurn(AbstractFurnaceBlockEntity self, ItemStack fuel,
                                             Operation<Integer> original) {
        return original.call(self, fuel) * 3 / 2;    // 50% longer, on top of other mods
    }
}
```

The `target` strings are JVM descriptors: `L` plus a class path and `;` for an object type, `I` for int, parentheses around parameter types, then the return type. IDE plugins for Mixin (such as Minecraft Development for IntelliJ) generate and check them, and they catch most typos before the game does.

## 6.5 Accessors, invokers and access wideners

To read a private field or call a private method, declare an interface mixin instead of using reflection:

```java
// not run: typed access to private members
@Mixin(FishingHook.class)
public interface FishingHookAccessor {
    @Accessor("timeUntilLured")
    int lanternmod$getTimeUntilLured();

    @Accessor("timeUntilLured")
    void lanternmod$setTimeUntilLured(int value);

    @Invoker("catchingFish")
    void lanternmod$invokeCatchingFish(BlockPos pos);
}
// use: ((FishingHookAccessor) hook).lanternmod$setTimeUntilLured(20);
```

When you need to extend a class or refer to a type that is not public, Fabric uses **access wideners** and NeoForge uses **access transformers**: small files listing members to make accessible, applied when the class loads. Keep these lists short; each entry is a dependency on an internal detail.

## 6.6 Mappings and names

For most of Minecraft’s history, Java Edition shipped obfuscated, with classes and methods renamed to short meaningless names. Modders worked through **mappings** that translate those names into readable ones: Mojang’s official mappings, Fabric’s community-made Yarn names, and Fabric’s stable numbered Intermediary names used at runtime so mods survived renames between versions.

That changed in late 2025. Mojang began shipping Java Edition unobfuscated from the first snapshots after 1.21.11, which led to the 26.x releases. Fabric retired Intermediary, stopped developing Yarn for new versions, and now recommends Mojang’s official names for all new mods; its build tool, Loom, can migrate a Yarn-based project automatically. In practice:

- **For 26.x and later,** write against Mojang’s names. A name in your mixin is the name in the game.
- **For 1.21.11 and earlier,** you still need the mapping set your toolchain uses, and you must keep using it consistently within a project.
- **When you port across that boundary,** budget time for renames even where the code did not change.

The lesson carries over to any game with obfuscated or unstable names: never hard-code a name from a decompiler without knowing which naming scheme it comes from and whether it will survive the next version.

## 6.7 Mixin compatibility checklist

1. Prefix every injected member with your mod ID and a `$`, so two mods’ handlers never collide.
2. Prefer loader events and APIs (Fabric API, NeoForge events) over mixins; prefer MixinExtras chaining operations over `@Redirect` and `@Overwrite`.
3. Target the narrowest method and injection point; use `ordinal` and `shift` deliberately and comment why.
4. Mark mixins that only matter on one side (client or server) in the mixin configuration, so a dedicated server never tries to load client classes.
5. Set `"required": true` in your mixin configuration only for mixins your mod cannot work without, so a failed optional mixin produces a warning rather than a crash.
6. Test with the most popular mods that touch the same classes, and list known incompatibilities on your mod page.

## Exercises

1. Add a third plugin to the Java example whose `onLoad` throws an exception. Confirm the game disables it and keeps loading the others.
2. Fix the attribution bug in 6.2: make `onCraft` remember which plugin registered each listener, set `currentPlugin` while the listener runs, and catch its exceptions with the right plugin name.
3. Two mods each use `@Redirect` on the same call inside `serverTick`. Describe what happens when both are installed, then rewrite one of them with `@WrapOperation` and explain why the conflict disappears.
4. Translate the anvil example’s intent into a Harmony postfix on a hypothetical C# `AnvilMenu.GetCost()` method. Which Harmony feature corresponds to `@ModifyReturnValue`?
