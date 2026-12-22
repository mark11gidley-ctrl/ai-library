# Unity and C# for Game Development

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches you to make games with the Unity engine and the C# language at the same time. You learn each piece of C# at the moment a game needs it, and you learn each part of Unity by writing the code that drives it. By the last chapter you will have built, profiled, packaged and published a small but complete game called **Ember Run**.

### Who it is for

It is for programmers who want to make games and for game makers who want to program properly. You should already be able to write a working program in some language: variables, functions, loops, conditionals and basic classes. If you are not there yet, read the programming fundamentals book in this Coding series first. You do not need to know C#; Chapters 2 and 3 teach the parts of it that game code uses, and later chapters add more as it becomes useful.

### What this book covers

Unity is large, and no one book covers all of it. This one covers the parts that every small game needs and that every larger project is built on:

- **Part I, Foundations (Chapters 1 to 3):** what Unity is in late 2026, how to install it and how its licences work; then C# for games, from types and classes to events, interfaces, coroutines and `async`.
- **Part II, How Unity thinks (Chapters 4 to 6):** the editor, GameObjects and components, the MonoBehaviour lifecycle, and how prefabs and scenes organise a game.
- **Part III, Making it play (Chapters 7 to 10):** input, physics, user interface, animation and audio.
- **Part IV, Making it last (Chapters 11 to 14):** data-driven design with ScriptableObjects, saving and loading, 2D and 3D workflows, and performance.
- **Part V, Shipping (Chapter 15):** finishing Ember Run, building it for desktop and the web, and publishing it.
- **Appendices:** solutions to every exercise, a glossary, references, and how the code in this book was checked.

### The running project

Most chapters add a piece to Ember Run. The player steers a small lantern-bearer around an arena at night, collecting embers before a timer runs out while drones try to knock them off the platform. It is small enough to finish and has every part a real game has: movement, physics, enemies, a heads-up display, menus, sound, saved settings and a high score. Chapter 13 also builds a short 2D platformer level, so you see both workflows.

### Where this book sits in the series

This is the third of five game development books in the Coding series. The others are:

- **Game programming fundamentals:** the game loop, vectors and transforms, collision maths, state machines and game architecture, independent of any engine. This book assumes those ideas and points there for the maths.
- **Browser 3D games with three.js:** making games for the web without an engine editor.
- **Godot and GDScript:** the leading open-source engine. Comparing its nodes and scenes with Unity's GameObjects and prefabs is a good way to understand both.
- **Game AI:** steering, pathfinding, behaviour trees and utility AI. This book's drones use simple chasing; that book shows how to make them smart.

From the general coding books, the clean code and software design book is the best companion. Unity projects become hard to change in the same ways other programs do, and Chapter 11 of this book applies several of its ideas.

### How to use the code

There are two kinds of code listing in this book, and each one says which it is on its first line.

- **Plain C# listings** start with `// Plain C# (C# 9). Compiled and run.` They use only the .NET base library, so you can paste them into any C# console project or into Unity. Each was compiled with the C# language version set to 9.0, the version Unity's compiler accepts, and executed with the .NET 8 SDK on 2026-12-21. A listing that ends with `// Expected output:` printed exactly those lines.
- **Unity listings** start with `// Unity 6.7 listing. Checked against the docs; not run.` They need the engine, which could not run where this book was written. Every Unity API they use was checked against the Unity 6.7 manual and scripting reference, and every listing was compiled for syntax. They were not executed inside Unity. If you find one that misbehaves, check the API page linked in the chapter, because Unity occasionally renames members between versions.

Appendix D gives the counts and explains the checks.

### Versions

This edition targets **Unity 6.7 LTS**, released in December 2026, with the **Universal Render Pipeline (URP)** and the **Input System** package. Unity's long-term support (LTS) releases get two years of fixes, so 6.7 is the version to learn on and ship with in 2027. A preview of Unity 7 appeared a few days after 6.7 shipped; Chapter 1 explains what that means for you, which for now is very little.

### A note on sources

Facts about Unity's versions, licences and APIs come from Unity's own documentation and announcements, linked where they are used and collected in Appendix C. Where advice is a matter of experience rather than documented fact, the text says so.

## Chapter 1: Unity in late 2026

Unity is a game engine and editor that lets one person or a large team build games for desktop, mobile, web, consoles and XR from one project. This chapter explains what that means, which version to install, what it costs, and how to make and run your first project.

### 1.1 What an engine gives you

A game is a loop. Many times a second it reads input, updates the state of the world, simulates physics, and draws a picture. The game programming fundamentals book builds that loop by hand. An engine gives it to you ready-made, together with the systems around it:

- a **renderer** that draws meshes, sprites, lights and effects on the GPU;
- **physics** engines for 3D (NVIDIA PhysX) and 2D (Box2D);
- **audio**, **animation**, **input**, **UI** and **networking** systems;
- an **asset pipeline** that imports models, textures and sounds and converts them for each platform;
- an **editor** where you assemble scenes visually and see your game running inside it;
- **build tools** that package the same project for many platforms.

You write C# scripts that plug into this machinery. Unity calls your code at defined moments, such as once when an object appears and once every frame, and you change the world through its APIs. Learning Unity is mostly learning which moments exist and which APIs to call in them.

### 1.2 Versions: Unity 6.7 LTS and Unity 7

Unity renamed its versions in 2024. After Unity 2023 came **Unity 6**, whose internal version numbers start with 6000 (for example 6000.0, 6000.3, 6000.7). Unity 6 had a series of updates through 2025 and 2026: some were supported short term, and some were LTS releases supported for two years.

**Unity 6.7 LTS** was announced on 4 December 2026 and is the last release of the Unity 6 family ([Unity, 2026a](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329); [The Inference, 2026](https://theinference.org/article/unity-trading-at-10-61-times-sales-ships-the-final-unity-6-release-with-two-years-of-support)). Its headline changes are in the URP renderer, faster code reloading in the editor, and experimental support for **CoreCLR**, the modern .NET runtime, alongside the long-standing Mono runtime.

**Unity 7** is in preview. Its main change is moving the engine's scripting runtime from Mono to CoreCLR. A preview is for trying things, not for shipping, so this book uses 6.7. Almost everything here carries over: GameObjects, components, prefabs, scenes and the C# you write stay the same. When you move to Unity 7 later, expect to update packages and some editor workflows, not to relearn the engine.

One more change matters to newcomers. Unity has had three render pipelines: the old **Built-in Render Pipeline**, the **Universal Render Pipeline (URP)** that runs everywhere, and the **High Definition Render Pipeline (HDRP)** for high-end PCs and consoles. The Built-in pipeline is now deprecated, though still supported through the 6.7 LTS lifecycle ([Unity, 2026b](https://docs.unity.com/en-us/engine/6000.7/manual/scripting/managing-update-order/execution-order)). Start new projects on URP. Older tutorials that use Built-in still teach useful scripting, but their rendering steps will not match.

### 1.3 What Unity costs

Unity's licensing changed several times between 2023 and 2025, and old articles still describe plans that no longer exist. The rules that apply in late 2026:

| Plan | Price | Who must use it |
| --- | --- | --- |
| Personal | Free | Individuals and small companies (Pro is required above the $200,000 USD line) |
| Pro | $2,310 USD a year per seat (or $210 a month) | Required for businesses with over $200,000 USD in funding or annual revenue |
| Enterprise | Custom pricing | Required for businesses with over $25 million USD in funding or annual revenue |

Prices and thresholds are from Unity's plans page as read on 21 December 2026 ([Unity, 2026c](https://unity.com/en/products)). Three further facts are worth knowing:

- **There is no per-install Runtime Fee.** Unity announced one in 2023 and cancelled it for games in September 2024 ([Unity, 2024](https://unity.com/en/blog/unity-is-canceling-the-runtime-fee)).
- **The "Made with Unity" splash screen is optional** on Personal for games built with Unity 6 and later (same source).
- **Publishing to consoles needs Pro or above**, plus the console maker's own developer programme. Desktop, mobile, web and most XR devices are included in Personal.

Students can get Unity through Unity's education programmes, which are listed from the plans page. Licences change; check the plans page before you sign anything.

### 1.4 Installing Unity

Unity is installed through the **Unity Hub**, a small launcher that manages editor versions, projects and your licence.

1. Download Unity Hub from [unity.com/download](https://unity.com/download) and sign in with a Unity account. Personal activates automatically.
2. In the Hub, open **Installs**, choose **Install Editor**, and pick the latest **Unity 6.7 LTS** release.
3. Add **modules** for the platforms you will build for. For this book, add the build support for your own desktop operating system and **Web**. Add Android or iOS only if you need them; each module is several gigabytes.
4. Make sure a code editor is selected. On Windows and macOS the installer offers Visual Studio. Many Unity developers use **JetBrains Rider** or **Visual Studio Code** with the Unity extension instead. All three give you code completion and let you attach a debugger to the editor.

Keep projects on a fast local drive, not a cloud-synced folder. Unity writes thousands of small files into a `Library` folder that cloud sync tools handle badly.

### 1.5 Your first project

In the Hub, choose **Projects > New project** and pick the **Universal 3D** template. Name it `EmberRun`. When the editor opens you will see a default scene with a camera, a light and a ground plane.

Every Unity project has the same top-level folders:

| Folder | What it holds | Put it in version control? |
| --- | --- | --- |
| `Assets/` | Everything you make or import: scenes, scripts, models, textures, sounds | Yes |
| `Packages/` | The manifest that lists the packages the project uses | Yes |
| `ProjectSettings/` | Project-wide settings: input, physics, quality, tags and layers | Yes |
| `Library/` | Unity's cache of imported assets; rebuilt automatically | No |
| `Temp/`, `Logs/`, `UserSettings/` | Temporary and per-user files | No |

The Git and developer tools book explains version control. For Unity, use Git with Git LFS for large binary assets, or Unity Version Control, and start from a standard Unity `.gitignore` such as the one in GitHub's [gitignore repository](https://github.com/github/gitignore/blob/main/Unity.gitignore). Also set **Edit > Project Settings > Editor > Asset Serialization** to **Force Text** (the default in new projects) so scenes and prefabs are text files that Git can diff and merge.

### 1.6 A first script

Right-click in the **Project** window and choose **Create > MonoBehaviour Script** (in some versions, **Create > Scripting > MonoBehaviour Script**). Name it `Spinner`. The file name and the class name must match. Open it and replace its contents:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class Spinner : MonoBehaviour
{
    [SerializeField] private float degreesPerSecond = 90f;

    private void Update()
    {
        transform.Rotate(0f, degreesPerSecond * Time.deltaTime, 0f);
    }
}
```

Back in the editor, create a cube with **GameObject > 3D Object > Cube**, select it, and drag the `Spinner` script onto it in the **Inspector**. Press **Play**. The cube turns at 90 degrees a second.

Three ideas in these few lines run through the whole book:

- **A script is a component.** `Spinner` derives from `MonoBehaviour`, which lets it be attached to a GameObject. The cube is a GameObject with several components; you just added one.
- **Unity calls you.** You never call `Update`. Unity finds it by name and calls it once per frame.
- **Frame rate independence.** Frames do not take a fixed time. `Time.deltaTime` is the time in seconds since the last frame, so multiplying a per-second speed by it gives the right amount of rotation for this frame whatever the frame rate.

`[SerializeField]` makes the private field appear in the Inspector, where you can change it without editing code. While the game is playing, try changing **Degrees Per Second** in the Inspector. The cube responds at once. When you stop Play mode, the value goes back to what it was before you pressed Play. That surprises everyone once; Chapter 4 explains why it happens and how to keep changes you like.

### 1.7 Where to get help

- The [Unity Manual](https://docs.unity.com/en-us/engine/6000.7/manual) explains systems and workflows.
- The [Scripting API reference](https://docs.unity.com/en-us/engine/6000.7/script-reference) documents every class and member. When a listing in this book uses an API you do not know, look it up there.
- [Unity Learn](https://learn.unity.com) has free guided courses, including "Unity Essentials" and the "Junior Programmer" pathway.
- [Unity Discussions](https://discussions.unity.com) is the official forum.

Make sure any page you read is for Unity 6. The version is in the URL (`6000.7`) and in the page header.

### 1.8 Exercises

1. Install Unity 6.7 LTS with Web build support and create the `EmberRun` project from the Universal 3D template.
2. Add `Spinner` to three cubes. Give each a different speed in the Inspector. Why can one script produce three different behaviours?
3. Change `Spinner` so the cube also bobs up and down by 0.5 units, once every two seconds. Use `Mathf.Sin` and `Time.time`.
4. Your friend's studio made $240,000 in revenue last year and raised no outside funding. Which Unity plan must they use, and what will it cost for two developers for a year at the prices above?
5. Put your project under Git. Which folders did you leave out, and why?
## Chapter 2: C# essentials for games

C# is a statically typed, object-oriented language from Microsoft, and it is the only language Unity supports for gameplay code. This chapter teaches the core of the language through small game-flavoured programs that run without Unity. If you already know C#, skim it for the notes on how Unity differs from ordinary .NET, marked **In Unity**.

### 2.1 How C# runs in Unity

C# source is compiled to an intermediate language (IL), which a runtime turns into machine code. Unity compiles your scripts with Microsoft's Roslyn compiler and accepts **C# 9.0** ([Unity, 2026d](https://docs.unity.com/en-us/engine/6000.7/manual/programming-environment/overview-of-dot-net-in-unity/csharp-compiler)). In the editor and on most desktop builds your code runs on Mono (or, experimentally in 6.7, CoreCLR). For mobile, web and consoles Unity's **IL2CPP** tool converts the IL to C++ ahead of time and compiles that.

Two consequences matter now:

- **Language features newer than C# 9 do not compile.** File-scoped namespaces, `record struct`, raw string literals and `required` members are all later versions. A few C# 9 features are also missing, most visibly `init` accessors. Online C# tutorials often use newer syntax; if Unity rejects something, check the version.
- **The library is .NET Standard 2.1**, a large subset of modern .NET. Everything in this chapter is in it.

The listings here are plain C#: compile them in any .NET project with `<LangVersion>9.0</LangVersion>`, or paste the classes into a Unity script and call them from `Start`.

### 2.2 Values, types and variables

Every value in C# has a type known at compile time. The ones game code uses most:

| Type | Holds | Example | Notes |
| --- | --- | --- | --- |
| `int` | 32-bit whole number | `int lives = 3;` | Scores, counts, indices |
| `float` | 32-bit floating point | `float speed = 5.5f;` | Unity uses `float` almost everywhere; note the `f` suffix |
| `double` | 64-bit floating point | `double t = 0.1;` | C#'s default for decimal literals; rare in Unity APIs |
| `bool` | `true` or `false` | `bool isGrounded;` | |
| `string` | Text | `string name = "Ash";` | Immutable; every change makes a new string |
| `char` | One UTF-16 character | `char key = 'E';` | |

Write `var` when the type is obvious from the right-hand side: `var enemies = new List<Enemy>();`. The variable is still statically typed; `var` only saves typing.

Floating-point numbers are approximations. `0.1f + 0.2f` is not exactly `0.3f`, so never compare floats with `==` when they come from arithmetic. Unity provides `Mathf.Approximately(a, b)` for this; in plain C# compare the difference against a small tolerance.

### 2.3 Value types and reference types

This is the distinction that trips up most newcomers to C#, and Unity puts it front and centre.

- **Value types** (`int`, `float`, `bool`, enums and every `struct`) hold their data directly. Assigning one copies it.
- **Reference types** (every `class`, `string`, arrays) hold a reference to an object elsewhere in memory. Assigning one copies the reference, so both variables point to the same object.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

struct PointValue { public float X, Y; }
class PointRef { public float X, Y; }

class Program
{
    static void Main()
    {
        var a = new PointValue { X = 1, Y = 2 };
        var b = a;          // copies the whole struct
        b.X = 99;
        Console.WriteLine($"struct: a.X={a.X}, b.X={b.X}");

        var c = new PointRef { X = 1, Y = 2 };
        var d = c;          // copies the reference only
        d.X = 99;
        Console.WriteLine($"class:  c.X={c.X}, d.X={d.X}");
    }
}
// Expected output:
// struct: a.X=1, b.X=99
// class:  c.X=99, d.X=99
```

**In Unity**, `Vector3`, `Quaternion`, `Color` and `Rect` are structs. That is why this line does not compile:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
// transform.position.x = 5f;   // error CS1612: cannot modify the return value
```

`transform.position` is a property that returns a copy of a `Vector3`. Changing the copy's `x` would do nothing, so the compiler refuses. Copy, change, and assign back:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
Vector3 p = transform.position;
p.x = 5f;
transform.position = p;
```

`GameObject`, `Transform`, every component and every asset are classes, so passing them around passes references to the same object.

### 2.4 Classes, fields, properties and methods

A class bundles data (fields) with behaviour (methods). **Properties** look like fields to the caller but run code, which lets a class protect its rules. Here is a health system of the kind almost every game has:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public enum DamageType { Physical, Fire, Cold }

public class Health
{
    private int current;

    public int Max { get; }
    public int Current => current;              // read-only from outside
    public bool IsDead => current <= 0;
    public float Fraction => (float)current / Max;

    public Health(int max)
    {
        if (max <= 0) throw new ArgumentOutOfRangeException(nameof(max));
        Max = max;
        current = max;
    }

    public void TakeDamage(int amount, DamageType type)
    {
        if (IsDead || amount <= 0) return;
        int scaled = type switch
        {
            DamageType.Fire => amount * 2,      // our hero is weak to fire
            DamageType.Cold => amount / 2,
            _ => amount,
        };
        current = Math.Max(0, current - scaled);
    }

    public void Heal(int amount)
    {
        if (IsDead || amount <= 0) return;
        current = Math.Min(Max, current + amount);
    }
}

class Program
{
    static void Main()
    {
        var hp = new Health(100);
        hp.TakeDamage(10, DamageType.Physical);
        hp.TakeDamage(15, DamageType.Fire);
        hp.TakeDamage(9, DamageType.Cold);
        Console.WriteLine($"{hp.Current}/{hp.Max} ({hp.Fraction * 100:0}%)");
        hp.Heal(500);
        Console.WriteLine($"after heal: {hp.Current}");
        hp.TakeDamage(1000, DamageType.Physical);
        hp.Heal(50);
        Console.WriteLine($"dead: {hp.IsDead}, current: {hp.Current}");
    }
}
// Expected output:
// 56/100 (56%)
// after heal: 100
// dead: True, current: 0
```

Points to notice:

- **Access modifiers.** `private` members are visible only inside the class; `public` ones are visible everywhere. Make fields private and expose what callers need through properties and methods. Then `current` can never go below zero or above `Max`, because no outside code can touch it.
- **Expression-bodied members.** `public bool IsDead => current <= 0;` is a property computed each time it is read.
- **Switch expressions** (`type switch { ... }`) choose a value by pattern. The `_` arm is the default.
- **`nameof(max)`** produces the string `"max"` and stays correct if you rename the parameter.
- **Integer division** truncates: `9 / 2` is `4`.

**In Unity**, a component's fields are usually private and marked `[SerializeField]` so designers can set them in the Inspector, while code accesses them through properties. Chapter 4 shows the pattern.

### 2.5 Enums, constants and static members

An **enum** names a fixed set of choices, such as `DamageType` above. Enums are value types backed by integers, and switching over them is clear and fast.

`const` declares a compile-time constant (`const int MaxLives = 5;`). `static readonly` declares a value computed once at run time. A **static** member belongs to the class rather than to any instance: `Math.Max` is a static method. Static state is convenient and dangerous in games, because it outlives scenes and is shared by everything. Chapter 6 returns to this.

### 2.6 Collections

Games are full of lists of things: enemies, inventory slots, waypoints. C# has three collections you will use constantly.

- **Arrays** (`int[] scores = new int[10];`) have a fixed length. Unity's Inspector shows them well.
- **`List<T>`** grows and shrinks. Use it when the count changes.
- **`Dictionary<TKey, TValue>`** maps keys to values with fast lookup.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public class Inventory
{
    private readonly Dictionary<string, int> counts = new Dictionary<string, int>();
    private readonly int maxStack;

    public Inventory(int maxStack) { this.maxStack = maxStack; }

    // Returns how many items did not fit.
    public int Add(string item, int amount)
    {
        counts.TryGetValue(item, out int have);
        int fits = Math.Min(amount, maxStack - have);
        counts[item] = have + fits;
        return amount - fits;
    }

    public bool Remove(string item, int amount)
    {
        if (!counts.TryGetValue(item, out int have) || have < amount) return false;
        if (have == amount) counts.Remove(item);
        else counts[item] = have - amount;
        return true;
    }

    public int Count(string item) => counts.TryGetValue(item, out int n) ? n : 0;

    public IEnumerable<string> Items()
    {
        var names = new List<string>(counts.Keys);
        names.Sort(StringComparer.Ordinal);
        return names;
    }
}

class Program
{
    static void Main()
    {
        var bag = new Inventory(maxStack: 10);
        Console.WriteLine($"left over: {bag.Add("ember", 7)}");
        Console.WriteLine($"left over: {bag.Add("ember", 7)}");
        bag.Add("key", 1);
        Console.WriteLine($"use key: {bag.Remove("key", 1)}, again: {bag.Remove("key", 1)}");
        foreach (string name in bag.Items())
            Console.WriteLine($"{name} x{bag.Count(name)}");
    }
}
// Expected output:
// left over: 0
// left over: 4
// use key: True, again: False
// ember x10
```

`TryGetValue` looks a key up and reports whether it was there in one step, which is both faster and safer than checking `ContainsKey` and then indexing. The named argument `maxStack: 10` makes the call readable.

**In Unity**, the Inspector can show arrays and `List<T>` of serializable types but not `Dictionary`. Chapter 11 shows how to edit lookup tables in the Inspector anyway.

A note on **LINQ** (`using System.Linq;`), which lets you write `enemies.Where(e => e.IsAlive).OrderBy(e => e.Distance).First()`. It is expressive and fine in code that runs occasionally, such as loading a level. In code that runs every frame it allocates memory that the garbage collector must later reclaim, which can cause stutters. Chapter 14 shows how to find and remove such allocations.

### 2.7 Generics

A **generic** type or method takes a type as a parameter. `List<T>` works for any `T`. You can write your own. Here is a weighted random table for loot drops, which works for strings, item objects or anything else:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public class WeightedTable<T>
{
    private readonly List<(T item, int weight)> entries = new List<(T, int)>();
    private int total;

    public void Add(T item, int weight)
    {
        if (weight <= 0) throw new ArgumentOutOfRangeException(nameof(weight));
        entries.Add((item, weight));
        total += weight;
    }

    // roll must be in [0, total).
    public T Pick(int roll)
    {
        foreach (var (item, weight) in entries)
        {
            if (roll < weight) return item;
            roll -= weight;
        }
        throw new ArgumentOutOfRangeException(nameof(roll));
    }

    public T Pick(Random rng) => Pick(rng.Next(total));
    public int Total => total;
}

class Program
{
    static void Main()
    {
        var loot = new WeightedTable<string>();
        loot.Add("ember", 70);
        loot.Add("shield", 25);
        loot.Add("star", 5);

        Console.WriteLine($"{loot.Pick(0)} {loot.Pick(69)} {loot.Pick(70)} {loot.Pick(99)}");

        var rng = new Random(12345);
        var tally = new Dictionary<string, int>();
        for (int i = 0; i < 10000; i++)
        {
            string drop = loot.Pick(rng);
            tally.TryGetValue(drop, out int n);
            tally[drop] = n + 1;
        }
        // Roughly 70 / 25 / 5 percent.
        Console.WriteLine(tally["ember"] > 6800 && tally["ember"] < 7200);
        Console.WriteLine(tally["star"] > 400 && tally["star"] < 600);
    }
}
// Expected output:
// ember ember shield star
// True
// True
```

The table stores **tuples**, written `(T item, int weight)`, which group values without declaring a class. `foreach (var (item, weight) in entries)` **deconstructs** each tuple into two variables. Separating the deterministic `Pick(int roll)` from the random `Pick(Random rng)` makes the logic easy to test, a habit the clean code book recommends and that pays off in games, where randomness makes bugs hard to reproduce.

**In Unity**, use `UnityEngine.Random.Range(0, total)` for gameplay randomness, or keep a `System.Random` with a fixed seed when you need repeatable sequences, such as procedural levels generated from a seed.

### 2.8 Null, and Unity's special null

A reference-type variable can be `null`, meaning it refers to nothing. Using it then throws a `NullReferenceException`, the most common error in Unity projects. C# has operators to help: `a?.B` gives `null` instead of throwing if `a` is null, and `a ?? b` gives `b` when `a` is null.

**In Unity there is a trap.** Every `UnityEngine.Object` (GameObjects, components, assets) is a C# wrapper around a native engine object. When you `Destroy` a GameObject, the native object goes away, but your C# reference still points to the wrapper. Unity overloads `==` so that `destroyedThing == null` returns `true`. The `?.` and `??` operators do not use that overload, so they treat a destroyed object as alive ([Unity, 2026e](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/object)).

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
if (target != null)           // correct: uses Unity's overloaded comparison
    target.TakeHit();

// target?.TakeHit();         // wrong for Unity objects: misses destroyed ones
```

The rule: **for anything derived from `UnityEngine.Object`, compare with `== null` or use it as a bool (`if (target)`), and do not use `?.`, `??` or `is null`.** For plain C# objects, use whichever you like.

### 2.9 Exceptions

When something goes wrong that the code cannot handle, C# **throws** an exception, which unwinds the call stack until a `try/catch` handles it. In Unity an unhandled exception in a script is logged to the Console, and that call stops, but the game keeps running. That is kind to players and dangerous for you, because a half-finished method can leave state broken. Watch the Console during play, and fix every exception rather than ignoring it.

Throw exceptions for programmer errors (a negative maximum health, as in `Health`). Do not use them for normal game events such as an enemy dying; use return values or events for those.

### 2.10 Namespaces and files

Wrap your code in a namespace (`namespace EmberRun { ... }`) once a project has more than a handful of scripts, so your `Health` class cannot collide with one from a package. Unity requires that a MonoBehaviour's class name match its file name. Plain classes can live anywhere, but one public type per file is the convention that keeps projects navigable.

### 2.11 Exercises

1. Predict the output, then check it: `int a = 7; int b = 2; float c = a / b; float d = (float)a / b; Console.WriteLine($"{c} {d}");`
2. Add a `Shield` property to `Health` that absorbs damage before health does. Fire damage should ignore the shield. Write three checks that prove it works.
3. Give `Inventory` a capacity of distinct item kinds (say, five slots). `Add` should refuse a new kind when every slot is used. What should it return?
4. Write a generic `RingBuffer<T>` with a fixed capacity, `Push(T)`, and an indexer where `buffer[0]` is the most recent item. Games use this for input buffers and replay ghosts.
5. A teammate writes `GetComponent<Rigidbody>()?.AddForce(Vector3.up);` on an object whose Rigidbody might have been destroyed. Explain the bug and fix it.
## Chapter 3: C# patterns for game code

Game code is mostly about things reacting to other things over time: a door opens when a switch is pressed, a health bar shrinks when the player is hit, a power-up wears off after ten seconds. This chapter covers the C# features that express those reactions cleanly: delegates and events, interfaces, iterators (the basis of Unity coroutines), `async` and `await`, and simple state machines.

### 3.1 Delegates and lambdas

A **delegate** is a value that refers to a method. You can store it, pass it and call it later. The base library defines general-purpose delegate types, so you rarely declare your own:

- `Action` takes no arguments and returns nothing; `Action<int>` takes an `int`; and so on up to sixteen parameters.
- `Func<float>` returns a `float`; `Func<int, bool>` takes an `int` and returns a `bool`.

A **lambda** writes a small method inline: `x => x * 2`, or `() => Console.WriteLine("hi")`. Lambdas can use variables from the surrounding method, which is called **capturing**. Captured variables are shared, not copied, so a lambda sees later changes to them. In a `for` loop, all lambdas created in the loop capture the same loop variable; copy it into a local inside the loop body if each lambda needs its own value. (`foreach` gives each iteration a fresh variable, so it does not have this problem.)

### 3.2 Events: let things announce what happened

An **event** is a delegate that other code can subscribe to but only the owning class can raise. It is the standard way to keep game systems loosely coupled. The health component should not know that a health bar, a sound effect and an achievement tracker all care when it changes; it should announce the change and let them listen.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class Health
{
    public event Action<int, int> Changed;   // (current, max)
    public event Action Died;

    public int Max { get; }
    public int Current { get; private set; }

    public Health(int max) { Max = max; Current = max; }

    public void TakeDamage(int amount)
    {
        if (Current == 0 || amount <= 0) return;
        Current = Math.Max(0, Current - amount);
        Changed?.Invoke(Current, Max);
        if (Current == 0) Died?.Invoke();
    }
}

public class HealthBar
{
    public void Show(int current, int max) =>
        Console.WriteLine($"[bar] {new string('#', current / 10)}{new string('.', (max - current) / 10)}");
}

class Program
{
    static void Main()
    {
        var hp = new Health(50);
        var bar = new HealthBar();
        int hitsTaken = 0;

        hp.Changed += bar.Show;                         // method group
        hp.Changed += (cur, max) => hitsTaken++;        // lambda
        hp.Died += () => Console.WriteLine("[audio] play death sound");

        hp.TakeDamage(20);
        hp.Changed -= bar.Show;                         // unsubscribe
        hp.TakeDamage(40);
        Console.WriteLine($"hits: {hitsTaken}");
    }
}
// Expected output:
// [bar] ###..
// [audio] play death sound
// hits: 2
```

`Changed?.Invoke(...)` raises the event only if someone is subscribed. (This is a plain C# delegate, not a Unity object, so `?.` is correct here.) The `event` keyword means outside code can only use `+=` and `-=`; it cannot raise the event or wipe out other subscribers.

**Always unsubscribe.** A subscription keeps the subscriber alive and keeps calling it. In Unity, if a health bar subscribes to the player's events and the bar's GameObject is destroyed without unsubscribing, the next event calls into a destroyed object. Subscribe in `OnEnable` and unsubscribe in `OnDisable`; Chapter 5 explains why those two methods are the right pair.

**In Unity**, there is also `UnityEvent` (namespace `UnityEngine.Events`). A `UnityEvent` field shows in the Inspector, where designers can wire it to methods on other objects without code. Buttons in Unity's UI use them. Use C# events for code-to-code connections, where they are faster and easier to trace, and `UnityEvent` when non-programmers need to hook things up.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.Events;

public class PressurePlate : MonoBehaviour
{
    [SerializeField] private UnityEvent onPressed;   // wire it up in the Inspector

    private void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
            onPressed.Invoke();
    }
}
```

### 3.3 Interfaces: depend on what a thing can do

An **interface** declares members without implementing them. Any class can promise to implement it. Code that works with the interface works with every class that implements it, without knowing which one it has.

In Ember Run, the player's dash can damage drones, crates and breakable lanterns. Rather than checking for each type, define what "damageable" means:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public interface IDamageable
{
    bool IsDestroyed { get; }
    void TakeHit(int damage);
}

public class Crate : IDamageable
{
    private int hitsLeft = 2;
    public bool IsDestroyed => hitsLeft <= 0;
    public void TakeHit(int damage) { hitsLeft--; Console.WriteLine($"crate cracks ({hitsLeft} left)"); }
}

public class Drone : IDamageable
{
    private int hp = 30;
    public bool IsDestroyed => hp <= 0;
    public void TakeHit(int damage) { hp -= damage; Console.WriteLine($"drone hp {hp}"); }
}

class Program
{
    static void Dash(IEnumerable<IDamageable> inPath, int damage)
    {
        foreach (var target in inPath)
            if (!target.IsDestroyed) target.TakeHit(damage);
    }

    static void Main()
    {
        var things = new List<IDamageable> { new Crate(), new Drone() };
        Dash(things, 20);
        Dash(things, 20);
        Dash(things, 20);
        Console.WriteLine(things.TrueForAll(t => t.IsDestroyed));
    }
}
// Expected output:
// crate cracks (1 left)
// drone hp 10
// crate cracks (0 left)
// drone hp -10
// True
```

**In Unity**, `GetComponent` and `TryGetComponent` accept interfaces, so a collision handler can find whatever damageable component an object has:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class DashHitbox : MonoBehaviour
{
    [SerializeField] private int damage = 20;

    private void OnTriggerEnter(Collider other)
    {
        if (other.TryGetComponent(out IDamageable target) && !target.IsDestroyed)
            target.TakeHit(damage);
    }
}
```

This works only for interfaces implemented by components (classes derived from `MonoBehaviour`). Unity cannot show interface-typed fields in the Inspector, so you cannot drag "any IDamageable" into a slot; reference a concrete component there instead.

### 3.4 Inheritance and composition

C# classes can inherit from one base class. Unity uses inheritance itself (`MonoBehaviour` derives from `Behaviour`, which derives from `Component`), and you can too: an `Enemy` base class with `Drone` and `Turret` subclasses that override a `virtual` or `abstract` method.

Use it sparingly. Deep hierarchies (Enemy, FlyingEnemy, ShootingFlyingEnemy...) break as soon as a design needs a combination the tree did not anticipate. Unity's whole architecture is built on the alternative, **composition**: a GameObject is a bag of small components, and behaviour comes from which components are on it. A flying shooting enemy is an object with a `Flyer` component and a `Shooter` component. Chapter 4 develops this. The clean code book's chapter on composition over inheritance gives the general argument.

### 3.5 Iterators, and how coroutines really work

A method that uses `yield return` is an **iterator**. Calling it does not run its body; it returns an object (an `IEnumerator`) that runs the body one step at a time. Each call to `MoveNext()` runs until the next `yield return`, pauses there, and remembers where it was.

Unity's **coroutines** are iterators that Unity steps once per frame. When a coroutine yields `null`, Unity resumes it next frame. When it yields a `WaitForSeconds`, Unity resumes it once that much game time has passed. Nothing runs on another thread; it is all the main thread, taking turns.

The best way to understand that is to build a tiny version. This scheduler steps iterators frame by frame, just as Unity does:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections;
using System.Collections.Generic;

public class WaitSeconds { public float Seconds; public WaitSeconds(float s) { Seconds = s; } }

public class MiniScheduler
{
    private class Running { public IEnumerator Routine; public float WakeAt; }
    private readonly List<Running> running = new List<Running>();
    public float Time { get; private set; }

    public void Start(IEnumerator routine) => running.Add(new Running { Routine = routine });

    public void Tick(float deltaTime)
    {
        Time += deltaTime;
        for (int i = running.Count - 1; i >= 0; i--)
        {
            var r = running[i];
            if (Time < r.WakeAt) continue;
            if (!r.Routine.MoveNext()) { running.RemoveAt(i); continue; }
            if (r.Routine.Current is WaitSeconds w) r.WakeAt = Time + w.Seconds;
        }
    }
}

class Program
{
    static MiniScheduler sched = new MiniScheduler();

    static IEnumerator PowerUp()
    {
        Console.WriteLine($"t={sched.Time:0.0} shield on");
        yield return new WaitSeconds(1.0f);
        Console.WriteLine($"t={sched.Time:0.0} shield flickering");
        for (int i = 0; i < 2; i++) yield return null;   // wait two frames
        Console.WriteLine($"t={sched.Time:0.0} shield off");
    }

    static void Main()
    {
        sched.Start(PowerUp());
        for (int frame = 0; frame < 8; frame++) sched.Tick(0.25f);
    }
}
// Expected output:
// t=0.3 shield on
// t=1.3 shield flickering
// t=1.8 shield off
```

The first step runs on the first tick (at 0.25 s, printed rounded to 0.3). The wait resumes it once at least a second has passed, at 1.25 s. Then two `null` yields cost two frames, so it ends at 1.75 s. Unity's real scheduler is more elaborate, but the mechanics are these.

Here is the same idea in Unity, a power-up that wears off:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections;
using UnityEngine;

public class ShieldPowerUp : MonoBehaviour
{
    [SerializeField] private GameObject shieldVisual;
    [SerializeField] private float duration = 5f;
    private Coroutine running;

    public void Activate()
    {
        if (running != null) StopCoroutine(running);   // restart the timer
        running = StartCoroutine(ShieldRoutine());
    }

    private IEnumerator ShieldRoutine()
    {
        shieldVisual.SetActive(true);
        yield return new WaitForSeconds(duration - 1f);
        for (int i = 0; i < 5; i++)                      // flicker for the last second
        {
            shieldVisual.SetActive(!shieldVisual.activeSelf);
            yield return new WaitForSeconds(0.2f);
        }
        shieldVisual.SetActive(false);
        running = null;
    }
}
```

Coroutines belong to the MonoBehaviour that started them. They stop when that object is disabled or destroyed. `WaitForSeconds` uses scaled game time, so it pauses when you set `Time.timeScale` to zero; use `WaitForSecondsRealtime` for things that must run while paused, such as a pause-menu animation.

### 3.6 async, await and Awaitable

C#'s `async` and `await` keywords offer another way to write code that waits. An `async` method runs until it reaches an `await` on something that is not finished, returns to its caller, and resumes later where it left off. The compiler builds the state machine for you, much as it does for iterators.

Unity provides its own awaitable type, `Awaitable`, designed for games ([Unity, 2026f](https://docs.unity.com/en-us/engine/6000.6/manual/scripting/programming-distribute-work-threads/async-await-support/async-awaitable-introduction)). Its static methods mirror coroutine waits: `Awaitable.NextFrameAsync()`, `Awaitable.WaitForSecondsAsync(seconds)`, `Awaitable.EndOfFrameAsync()` and `Awaitable.FixedUpdateAsync()`. `Awaitable.BackgroundThreadAsync()` and `Awaitable.MainThreadAsync()` move the rest of a method onto a worker thread and back. Awaitables are pooled, so they barely allocate, and for the same reason **you must never await the same `Awaitable` instance twice.**

The shield again, with `async`:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;

public class ShieldPowerUpAsync : MonoBehaviour
{
    [SerializeField] private GameObject shieldVisual;
    [SerializeField] private float duration = 5f;

    public async Awaitable ActivateAsync()
    {
        shieldVisual.SetActive(true);
        try
        {
            await Awaitable.WaitForSecondsAsync(duration, destroyCancellationToken);
            shieldVisual.SetActive(false);
        }
        catch (OperationCanceledException)
        {
            // The GameObject was destroyed while we waited. Nothing to clean up.
        }
    }
}
```

The important difference from coroutines: **an async method does not stop when its GameObject is destroyed.** It resumes and touches objects that no longer exist. Every MonoBehaviour has a `destroyCancellationToken` that is cancelled when it is destroyed; pass it to every wait so the method stops with an `OperationCanceledException`, which you catch.

Which to use? Coroutines are simpler and stop automatically with their object; use them for gameplay sequences on one object. `Awaitable` is better when you need a return value (`Awaitable<T>`), want to combine waits with other async APIs such as web requests or file IO, or want to do work on a background thread. Avoid `async void` except for Unity event methods such as `Start`, because exceptions from `async void` methods are hard to observe.

### 3.7 State machines

Many game objects are always in exactly one of a few states, and behave differently in each: a drone patrols, chases, or is stunned. Writing that as a tangle of booleans (`isChasing`, `isStunned`, `wasStunnedRecently`) leads to impossible combinations. An explicit **state machine** makes the states and transitions visible. The game programming fundamentals book covers state machines in depth, including the State pattern with one class per state. For a handful of states, an enum and a switch is enough:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public enum DroneState { Patrol, Chase, Stunned }

public class DroneBrain
{
    public DroneState State { get; private set; } = DroneState.Patrol;
    private float stunLeft;
    private const float SightRange = 6f;
    private const float LoseRange = 9f;

    public void Stun(float seconds) { State = DroneState.Stunned; stunLeft = seconds; }

    public void Tick(float dt, float distanceToPlayer)
    {
        switch (State)
        {
            case DroneState.Patrol:
                if (distanceToPlayer < SightRange) Enter(DroneState.Chase);
                break;
            case DroneState.Chase:
                if (distanceToPlayer > LoseRange) Enter(DroneState.Patrol);
                break;
            case DroneState.Stunned:
                stunLeft -= dt;
                if (stunLeft <= 0f) Enter(distanceToPlayer < SightRange ? DroneState.Chase : DroneState.Patrol);
                break;
        }
    }

    private void Enter(DroneState next)
    {
        Console.WriteLine($"{State} -> {next}");
        State = next;
    }
}

class Program
{
    static void Main()
    {
        var brain = new DroneBrain();
        float[] distances = { 10f, 7f, 5f, 8f, 10f, 4f };
        foreach (float d in distances) brain.Tick(0.5f, d);
        brain.Stun(1f);
        brain.Tick(0.5f, 3f);
        brain.Tick(0.5f, 3f);
    }
}
// Expected output:
// Patrol -> Chase
// Chase -> Patrol
// Patrol -> Chase
// Stunned -> Chase
```

Note the two different ranges: the drone notices the player at 6 units but only gives up at 9. That gap, called **hysteresis**, stops it flickering between states when the player hovers at the boundary. Keeping the brain in plain C#, separate from the MonoBehaviour that moves the drone, means you can test it like this without running the engine. The Game AI book takes these ideas much further.

### 3.8 Exercises

1. Write a `Timer` class with an `event Action Finished`, a `Start(float seconds)` method and a `Tick(float dt)` method. Fire the event exactly once.
2. In the events listing, what would happen if `HealthBar` were destroyed but never unsubscribed, in plain C#? What would happen in Unity if `HealthBar` were a MonoBehaviour?
3. Extend `MiniScheduler` so a routine can yield another `IEnumerator` and resume only when that inner routine finishes. (Unity supports `yield return StartCoroutine(...)` for the same purpose.)
4. Rewrite the coroutine `ShieldPowerUp` flicker loop with `Awaitable`, including correct cancellation.
5. Add a `Returning` state to `DroneBrain`: after losing the player, the drone flies back to its patrol route for two seconds before patrolling. Draw the state diagram first.
## Chapter 4: The editor, GameObjects and components

Everything in a Unity scene is a **GameObject**, and everything a GameObject does comes from its **components**. This chapter tours the editor, explains GameObjects, transforms and components, and shows how scripts find and talk to each other. By the end, Ember Run has an arena and a patrolling drone.

### 4.1 A tour of the editor

The default layout has six windows. You can drag them anywhere, and **Window > Layouts** restores the defaults.

| Window | What it shows | What you do there |
| --- | --- | --- |
| **Hierarchy** | Every GameObject in the open scenes, as a tree | Create, select, rename, parent and reorder objects |
| **Scene** | An editable 3D or 2D view of the scene | Move, rotate and scale objects; build levels |
| **Game** | The view through the game's camera | Play and test |
| **Inspector** | The components of the selected object or asset, with their settings | Change values; add and remove components |
| **Project** | Everything in the `Assets` folder | Organise, import and create assets |
| **Console** | Log messages, warnings and errors | Read `Debug.Log` output and fix errors |

Learn a few Scene view controls early: hold the right mouse button and use **W A S D** to fly; press **F** to frame the selected object; and use **W**, **E**, **R** and **T** to switch between the move, rotate, scale and rect tools. Hold **Ctrl** (Cmd on macOS) while dragging to snap.

**Play mode changes do not last.** While the game is playing, you can change anything in the Inspector, which is the fastest way to tune values. When you stop, every change made during Play mode is undone, because Unity restores the scene as it was. To keep a value you found, right-click the component header during Play mode, choose **Copy Component**, stop, then right-click again and choose **Paste Component Values**. Many people tint the editor during Play mode as a reminder: **Edit > Preferences > Colors > Playmode tint**.

### 4.2 GameObjects

A GameObject on its own does almost nothing. It has:

- a **name**, shown in the Hierarchy;
- an **active** flag. An inactive object and all its children are effectively switched off: not drawn, not simulated, and their scripts' `Update` methods are not called;
- a **tag**, one string label for quick identification, such as `Player`. Set tags in **Edit > Project Settings > Tags and Layers**;
- a **layer**, used by cameras to choose what to draw and by physics to choose what collides with what (Chapter 8);
- a **Transform** component, which every GameObject has and cannot remove;
- any number of other components.

Make an empty GameObject with **GameObject > Create Empty**. Empty objects are useful as folders in the Hierarchy and as pivot points.

### 4.3 Transforms and hierarchies

The **Transform** stores an object's position, rotation and scale, and its place in the hierarchy. If you drag one object onto another in the Hierarchy, it becomes a **child**, and its transform becomes relative to its parent: move the parent, and the child moves with it.

That gives every transform two sets of coordinates:

| Property | Meaning |
| --- | --- |
| `transform.position`, `rotation` | World space: relative to the scene origin |
| `transform.localPosition`, `localRotation`, `localScale` | Local space: relative to the parent |
| `transform.forward`, `right`, `up` | The object's own axes, as world-space unit vectors |

The Inspector shows local values. Rotations are stored as **quaternions** (`Quaternion`), which avoid the problems of storing three angles; the Inspector displays them as Euler angles for convenience. In code, build rotations with helpers such as `Quaternion.Euler(0, 90, 0)`, `Quaternion.LookRotation(direction)` and `Quaternion.RotateTowards(from, to, maxDegrees)` rather than editing quaternion components. The game programming fundamentals book explains vectors, matrices and quaternions properly; here you need only the habits:

- A **position** is a point; a **direction** is a vector you usually keep at length 1 (`.normalized`).
- `b - a` is the vector from `a` to `b`; its `.magnitude` is the distance.
- Multiply a direction by speed and by `Time.deltaTime` to move at a steady rate.

Unity's units are metres by convention, and the physics engine assumes it. A human-sized character should be about 1.8 units tall. Getting the scale wrong makes physics feel floaty or twitchy.

### 4.4 Components

Components give GameObjects their abilities. The cube you made in Chapter 1 has four:

- **Transform:** where it is.
- **Mesh Filter:** which mesh (shape) it has.
- **Mesh Renderer:** how to draw that mesh, with which materials.
- **Box Collider:** its shape for physics.

Add a **Rigidbody** and it falls under gravity. Add an **Audio Source** and it can play sounds. Add your own script and it does whatever you wrote. This is composition, introduced in Chapter 3: rather than a `Cube` class that knows how to be drawn, collide and fall, you combine small independent parts.

Design your own components the same way. Prefer several small scripts with one job each (`Mover`, `Health`, `ContactDamage`) over one `Player` script that does everything. Small components are easier to reuse, test and understand, and designers can combine them in new ways without asking a programmer.

### 4.5 Writing a component

A script component is a class that derives from `MonoBehaviour`. Here is the pattern this book uses for every component:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [DisallowMultipleComponent]
    public class DronePatrol : MonoBehaviour
    {
        [Header("Route")]
        [Tooltip("Points the drone visits in order, then loops.")]
        [SerializeField] private Transform[] waypoints;

        [Header("Movement")]
        [SerializeField, Min(0f)] private float speed = 3f;
        [SerializeField, Range(0f, 720f)] private float turnSpeed = 360f;
        [SerializeField, Min(0.01f)] private float arriveDistance = 0.1f;

        private int next;

        public float Speed => speed;

        private void Update()
        {
            if (waypoints == null || waypoints.Length == 0) return;

            Vector3 target = waypoints[next].position;
            Vector3 toTarget = target - transform.position;

            if (toTarget.magnitude <= arriveDistance)
            {
                next = (next + 1) % waypoints.Length;
                return;
            }

            transform.position = Vector3.MoveTowards(transform.position, target, speed * Time.deltaTime);
            Quaternion facing = Quaternion.LookRotation(toTarget.normalized, Vector3.up);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, facing, turnSpeed * Time.deltaTime);
        }

        private void OnDrawGizmosSelected()
        {
            if (waypoints == null) return;
            Gizmos.color = Color.cyan;
            for (int i = 0; i < waypoints.Length; i++)
            {
                if (waypoints[i] == null) continue;
                Gizmos.DrawWireSphere(waypoints[i].position, 0.25f);
                Transform following = waypoints[(i + 1) % waypoints.Length];
                if (following != null) Gizmos.DrawLine(waypoints[i].position, following.position);
            }
        }
    }
}
```

The pattern's parts:

- **Private serialized fields.** `[SerializeField] private` shows the field in the Inspector without letting other scripts change it. Public fields also appear in the Inspector, but they let any script modify them, which makes bugs hard to trace. Expose read access through properties, as `Speed` does.
- **Inspector attributes.** `[Header]` groups fields, `[Tooltip]` explains them on hover, and `[Min]` and `[Range]` stop designers entering nonsense. `[DisallowMultipleComponent]` prevents adding two by mistake.
- **Defensive checks.** A designer might leave the waypoints empty. Return early rather than throwing an exception every frame.
- **Gizmos.** `OnDrawGizmosSelected` draws editor-only shapes when the object is selected, so the route is visible while you build the level. `OnDrawGizmos` draws them always.

Serialized values are stored in the scene or prefab, not in the script. The default in the code (`speed = 3f`) is used only when the component is first added or reset. If you later change the default in code, objects already in scenes keep their stored value. This catches people out: if a value refuses to change, check the Inspector.

**Try it.** In the `EmberRun` scene, create a flat cylinder or cube as the arena floor, about 20 by 20 units. Make a small sphere called `Drone`, and four empty objects named `Waypoint A` to `D` at the corners of a square. Add `DronePatrol` to the drone, set the array size to 4 and drag the waypoints in. Press Play.

### 4.6 Finding other components

Components constantly need each other. In order of preference:

1. **Serialized references.** Give the script a `[SerializeField] private Health health;` field and drag the object in. The connection is visible in the Inspector, costs nothing at run time, and breaks loudly if the object is missing.
2. **`GetComponent<T>()` on the same object, cached in `Awake`.** For components that always sit together. Combine with `[RequireComponent(typeof(T))]`, which makes Unity add the dependency automatically.
3. **`GetComponentInChildren<T>()` / `GetComponentInParent<T>()`.** For prefab structures such as a model nested under a root.
4. **`TryGetComponent(out T c)`.** For things you meet at run time, such as whatever you just collided with. It returns `false` instead of `null` and avoids an editor-only allocation that `GetComponent` makes when nothing is found.
5. **Global searches** (`FindAnyObjectByType<T>()`, `FindObjectsByType<T>(FindObjectsSortMode.None)`, `GameObject.FindWithTag`). Slow, because they search the whole scene, and fragile, because they depend on names and tags. Use them rarely, never every frame. Older tutorials use `FindObjectOfType`, which Unity 6 has replaced with these methods.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class Knockback : MonoBehaviour
{
    [SerializeField] private float force = 8f;
    private Rigidbody body;

    private void Awake()
    {
        body = GetComponent<Rigidbody>();   // guaranteed by RequireComponent; cache it once
    }

    public void Push(Vector3 fromPoint)
    {
        Vector3 away = transform.position - fromPoint;
        away.y = 0f;
        body.AddForce(away.normalized * force, ForceMode.Impulse);
    }
}
```

Do not call `GetComponent` in `Update`. It is not slow in absolute terms, but a few hundred objects doing it every frame add up, and caching is no harder.

### 4.7 Creating and destroying objects

`Instantiate(original)` copies a GameObject or prefab, with all its components and children, and returns the copy. Overloads take a position, rotation and parent. `Destroy(obj)` removes a GameObject or component **at the end of the current frame**, not immediately, and `Destroy(obj, 2f)` does it after two seconds. Because destruction is deferred, code later in the same frame still sees the object; check flags such as `IsDestroyed` in your own components if that matters.

`SetActive(false)` hides and pauses an object without destroying it, and `SetActive(true)` brings it back. Reusing objects this way instead of destroying and re-creating them is called **pooling**; Chapter 14 shows why and how.

### 4.8 Logging and debugging

`Debug.Log("message")`, `Debug.LogWarning` and `Debug.LogError` write to the Console. Pass the object as a second argument, `Debug.Log("Hit!", this)`, and clicking the message highlights the object in the Hierarchy. `Debug.DrawRay(origin, direction, Color.red)` and `Debug.DrawLine` draw lines in the Scene view for one frame, which is invaluable for visualising aim and raycasts.

For real bugs, attach a debugger. In Visual Studio, Rider or VS Code with the Unity extension, choose "Attach to Unity", set a breakpoint, and press Play. Execution stops at the breakpoint with every variable inspectable. Learning this early saves weeks of `Debug.Log` archaeology over a project's life.

### 4.9 Exercises

1. Parent a small cube to the drone as an "eye" offset forward by 0.5 units. Rotate the drone in the Scene view and watch the eye's world and local positions in the Inspector. Which one changes?
2. Make `DronePatrol` optionally ping-pong (A, B, C, D, C, B, A...) instead of looping, controlled by a checkbox.
3. Write a component `Bobber` that moves its object up and down smoothly around its starting height. Store the start position in `Start`. Why must you store it rather than reading `transform.position` each frame?
4. List three ways `DronePatrol` could get a reference to the player's Transform, and say which you would use and why.
5. A teammate's script calls `FindAnyObjectByType<ScoreManager>()` in `Update` on 200 embers. What is wrong, and how would you fix it?
## Chapter 5: The MonoBehaviour lifecycle

Unity calls your component's methods at defined moments: when it is created, every frame, at fixed physics steps, and when it is switched off or destroyed. Knowing which moment to use for which job prevents a whole family of bugs, from null references at start-up to physics that behaves differently on fast and slow machines.

### 5.1 The event functions

These are the event functions most games use, in the order Unity calls them for a single object ([Unity, 2026b](https://docs.unity.com/en-us/engine/6000.7/manual/scripting/managing-update-order/execution-order)).

| Method | When Unity calls it | Use it to |
| --- | --- | --- |
| `Awake()` | Once, when the object is first loaded or instantiated, even if the component is disabled | Set up the object itself: cache components, create internal state |
| `OnEnable()` | Each time the component becomes enabled and active, including right after `Awake` | Subscribe to events |
| `Start()` | Once, before the first `Update`, only if the component is enabled | Set up anything that depends on other objects |
| `FixedUpdate()` | Zero or more times per frame, at a fixed rate (default 50 Hz) | Apply physics forces and velocities |
| `OnTriggerXxx`, `OnCollisionXxx` | After each physics step | React to contacts (Chapter 8) |
| `Update()` | Once per frame | Read input, run game logic, move non-physics objects |
| `LateUpdate()` | Once per frame, after every `Update` | Cameras and anything that must follow objects moved in `Update` |
| `OnDisable()` | When the component is disabled, its object deactivated, or before destruction | Unsubscribe from events |
| `OnDestroy()` | When the object is destroyed or its scene unloads | Release resources the object created |
| `OnApplicationPause(bool)` | When a mobile app goes to the background or returns | Save progress |
| `OnApplicationQuit()` | Before the application quits (not reliably on mobile or web) | Final cleanup |

Coroutines resume after `Update` and before `LateUpdate` when they yielded `null`, and after `FixedUpdate` when they yielded `WaitForFixedUpdate`.

You only write the methods you need. Unity finds them by name when the script loads and skips the ones you did not define. An empty `Update` still costs a call every frame, so delete the empty methods that the script template adds.

### 5.2 The rule that prevents start-up bugs

Unity guarantees that all `Awake` calls for objects in a loading scene happen before any `Start` call for those objects. It does **not** guarantee the order of `Awake` between different objects, or of `Start` between different objects, or of `Update` between different objects.

That gives a simple rule:

> **In `Awake`, touch only yourself. In `Start`, you may talk to others.**

Here is the classic bug. The HUD reads the player's health in `Awake`, but the player creates its `Health` in its own `Awake`. If the HUD's `Awake` happens to run first, it gets `null`. It might work for months and then break when someone renames an object and the order changes. Following the rule makes the order irrelevant.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class PlayerHealth : MonoBehaviour
{
    [SerializeField] private int maxHealth = 3;
    public Health Health { get; private set; }

    private void Awake()
    {
        Health = new Health(maxHealth);    // only touches itself
    }
}

public class HealthHud : MonoBehaviour
{
    [SerializeField] private PlayerHealth player;
    private Health health;

    private void Start()
    {
        health = player.Health;            // safe: every Awake has already run
        health.Changed += Show;
        Show(health.Current, health.Max);
    }

    private void OnDestroy()
    {
        if (health != null) health.Changed -= Show;
    }

    private void Show(int current, int max) => Debug.Log($"HP {current}/{max}");
}
```

(`Health` here is the plain C# class with a `Changed` event from Chapter 3.)

When you do need one script's methods to run before another's, use **Edit > Project Settings > Script Execution Order**, or put `[DefaultExecutionOrder(-100)]` on the class; lower numbers run earlier. Reach for this rarely. If many scripts need ordering, it usually means responsibilities are tangled.

### 5.3 OnEnable and OnDisable as a pair

`OnEnable` and `OnDisable` run every time a component is switched on and off, which makes them the right place for anything that should only happen while the component is active, especially event subscriptions:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class EmberCounterLabel : MonoBehaviour
{
    [SerializeField] private EmberTracker tracker;

    private void OnEnable()  => tracker.EmberCollected += Refresh;
    private void OnDisable() => tracker.EmberCollected -= Refresh;

    private void Refresh(int collected, int total) => Debug.Log($"{collected}/{total}");
}
```

Because `OnDisable` is also called before `OnDestroy`, this one pair covers disabling, deactivating and destroying. There is one subtlety: the first `OnEnable` runs immediately after the object's own `Awake`, before other objects' `Awake` calls may have run. Subscribing there to another object's event is safe only if that object creates the event's owner at field initialisation or earlier. C# events declared as fields, like `EmberCollected`, exist as soon as the object exists, so this pattern is safe; the `PlayerHealth` example above, which creates its `Health` in `Awake`, needs `Start` instead.

### 5.4 enabled, active and what they switch off

The checkbox next to a component's name sets `enabled`. The checkbox next to a GameObject's name sets whether it is active (`SetActive`). They differ:

- Disabling a **component** stops Unity calling its `Update`, `FixedUpdate`, `LateUpdate` and `OnEnable`/`Start`, but its other methods still work if something calls them, and collision callbacks still arrive on a disabled script.
- Deactivating a **GameObject** switches off everything on it and below it: rendering, physics, every component's event functions.

`activeSelf` tells you an object's own flag; `activeInHierarchy` tells you whether it is really active, taking its parents into account.

### 5.5 Time, frames and fixed steps

Frames take different amounts of time on different machines and at different moments. Unity's `Time` class tells you what is going on:

| Property | Meaning |
| --- | --- |
| `Time.deltaTime` | Seconds since the last frame, scaled by `timeScale`. Inside `FixedUpdate` it returns the fixed step instead |
| `Time.fixedDeltaTime` | The fixed physics step, 0.02 s by default |
| `Time.time` | Scaled seconds since the game started |
| `Time.timeScale` | Speed of game time: 1 is normal, 0 pauses, 0.5 is slow motion |
| `Time.unscaledDeltaTime` | Real seconds since the last frame, ignoring `timeScale` |
| `Time.frameCount` | Frames since start |

Physics needs a fixed step to be stable and repeatable, so Unity runs `FixedUpdate` and the physics simulation on an accumulator: each frame it adds the frame's duration to a bank, then runs as many fixed steps as the bank can pay for. On a fast machine some frames run no fixed step; on a slow one, a frame may run several. A cap, **Maximum Allowed Timestep** in **Project Settings > Time**, stops a very slow frame from triggering an ever-growing number of physics steps.

This plain C# simulation shows the scheme with three frame rates:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Text;

class FixedStepLoop
{
    private const double FixedDt = 0.02;     // Unity's default fixed step
    private const double MaxDt = 0.1;        // cap on time banked per frame
    private double accumulator;
    public int FixedSteps { get; private set; }

    public int Frame(double frameSeconds)
    {
        accumulator += Math.Min(frameSeconds, MaxDt);
        int stepsThisFrame = 0;
        while (accumulator >= FixedDt - 1e-9)
        {
            accumulator -= FixedDt;          // here Unity calls FixedUpdate, then simulates physics
            stepsThisFrame++;
        }
        FixedSteps += stepsThisFrame;
        return stepsThisFrame;               // then Unity calls Update and LateUpdate once
    }
}

class Program
{
    static void Run(string label, double frameSeconds, int frames)
    {
        var loop = new FixedStepLoop();
        var pattern = new StringBuilder();
        for (int i = 0; i < frames; i++) pattern.Append(loop.Frame(frameSeconds));
        Console.WriteLine($"{label}: steps per frame {pattern}, total {loop.FixedSteps}");
    }

    static void Main()
    {
        Run("144 fps", 1.0 / 144, 12);
        Run(" 60 fps", 1.0 / 60, 12);
        Run(" 20 fps", 1.0 / 20, 12);
    }
}
// Expected output:
// 144 fps: steps per frame 001001001001, total 4
//  60 fps: steps per frame 011111011111, total 10
//  20 fps: steps per frame 232323232323, total 30
```

Twelve frames at 144 fps cover about 0.083 s and run 4 physics steps; at 20 fps the same twelve frames cover 0.6 s and run 30. Game time advances correctly in both cases, but notice the uneven patterns. Two practical consequences follow:

- **Do physics in `FixedUpdate`, everything else in `Update`.** Forces applied in `Update` would be applied a different number of times per physics step depending on the frame rate.
- **Read discrete input in `Update`, not `FixedUpdate`.** A key press lasts one frame. At 144 fps, two out of three frames run no fixed step at all, so a press checked only in `FixedUpdate` can be missed. Record the press in `Update` and consume it in the next `FixedUpdate`. Chapter 8 shows this for jumping.

Because physics moves in 0.02 s steps while frames come at other times, a fast-moving Rigidbody can look jittery. Setting its **Interpolate** option to *Interpolate* makes Unity draw it smoothly between physics positions.

### 5.6 Pausing

Setting `Time.timeScale = 0f` pauses everything that uses scaled time: `Time.deltaTime` becomes zero, `FixedUpdate` stops being called, physics stops and `WaitForSeconds` waits forever. `Update` still runs, so menus keep working, and anything that should animate during the pause should use `Time.unscaledDeltaTime`. Animators and audio have their own settings for this; Chapter 10 covers them. Chapter 15 builds Ember Run's pause menu on this mechanism.

### 5.7 Static state and Enter Play Mode settings

Static fields belong to the class, not to any object, so they survive scene loads. In the editor they can also survive from one Play session to the next, depending on the **Enter Play Mode** options in **Project Settings > Editor**. Reloading the scripting domain on every Play resets statics but takes time in large projects; disabling it makes entering Play mode much faster but leaves static values from the last session in place. Unity 6.7's experimental CoreCLR support changes how code reloads work in the editor, which is part of the same effort to make iteration faster.

If you use statics, reset them explicitly so your game behaves the same either way:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public static class RunStats
{
    public static int EmbersCollectedThisSession;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics()
    {
        EmbersCollectedThisSession = 0;
    }
}
```

`RuntimeInitializeOnLoadMethod` with `SubsystemRegistration` runs very early on every entry to Play mode and at application start, which makes it the right hook for resetting static state.

### 5.8 Exercises

1. Write a component that logs every lifecycle method it receives with `Time.frameCount`. Attach it to an object, press Play, disable and re-enable the component, deactivate and reactivate the object, then stop. Explain the sequence you see.
2. In `FixedStepLoop`, what happens to the 20 fps pattern if the frame time is 0.25 s? How many fixed steps run, and how much game time is lost per frame because of the cap?
3. A camera follows the player. The player moves in `Update`; the camera also moves in `Update`. Sometimes the camera lags a frame behind and the player appears to jitter. Explain why, and fix it.
4. A designer disables a `DronePatrol` component on one drone to freeze it, but the drone still damages the player on contact through `OnCollisionEnter` in the same script. Explain, and suggest two fixes.
5. Why is `OnApplicationQuit` the wrong place to save a mobile game's progress? Where should the save happen instead?
## Chapter 6: Prefabs and scenes

A **prefab** is a reusable GameObject template stored as an asset. A **scene** is a level, menu or other self-contained part of the game. Together they are how Unity projects are organised: you build things once as prefabs, place them in scenes, and load scenes as the player moves through the game.

### 6.1 Making a prefab

Drag a GameObject from the Hierarchy into the Project window. Unity saves it, with all its components, children and settings, as a `.prefab` asset, and the object in the scene turns blue in the Hierarchy to show it is now an **instance** of that prefab.

Every instance stays linked to its prefab asset. Change the asset and every instance in every scene changes with it. That is the point: one drone prefab, fifty drones, one place to fix a bug.

For Ember Run, make three prefabs now:

- **Ember:** a small emissive sphere with a Sphere Collider set to *Is Trigger*, and later a script.
- **Drone:** the patrolling sphere from Chapter 4, with its `DronePatrol` component.
- **Player:** a capsule with the scripts you will add in Chapters 7 and 8.

Keep prefabs in a `Prefabs` folder, organised by feature as the project grows (`Prefabs/Enemies`, `Prefabs/Pickups`).

### 6.2 Editing prefabs and overrides

Double-click a prefab asset, or click the arrow next to an instance in the Hierarchy, to open **Prefab Mode**, an isolated editor for the prefab itself. Changes there apply to the asset and so to every instance.

You can also change an instance directly in the scene. That creates an **override**: this instance differs from the asset. Overridden values appear in bold in the Inspector with a blue line in the margin. The **Overrides** dropdown at the top of the Inspector lists them and lets you **Apply** an override to the asset (so every instance gets it) or **Revert** it. Overrides are how you make one drone in a level slightly faster without making a new prefab.

Use overrides for per-instance tuning, and the asset for anything that should be true of every instance. A scene full of heavily overridden instances is a sign that you need a variant.

### 6.3 Nested prefabs and variants

**Nested prefabs** are prefabs inside prefabs. The Player prefab might contain a Lantern prefab as a child; edit the Lantern prefab and every player, and anything else holding a lantern, updates.

A **prefab variant** is a prefab based on another, which inherits everything and overrides some of it. Right-click a prefab and choose **Create > Prefab Variant**. For Ember Run, make **Drone Fast** as a variant of Drone with double the speed and a red material. Fix a bug in Drone and Drone Fast gets the fix; change Drone Fast's colour and Drone is untouched. Variants are Unity's version of inheritance for assets, and the same warning applies as for classes in Chapter 3: one or two levels are useful, five levels are a maze.

### 6.4 Spawning prefabs from code

To spawn a prefab, give a script a serialized reference to it and call `Instantiate`. Type the field as the component you need, not as `GameObject`, and `Instantiate` returns that component on the new copy, saving a `GetComponent` call and making it impossible to drag in the wrong kind of prefab.

Placing embers needs a little algorithm: random points inside the arena that are not too close to each other or to the player's start. Keeping that logic in plain C# makes it testable:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;
using System.Numerics;

public static class SpawnPoints
{
    // Rejection sampling: try random points, keep those far enough from everything kept so far.
    public static List<Vector2> Scatter(Random rng, int count, float halfSize, float minSpacing,
                                        Vector2 keepClearOf, float clearRadius, int maxAttempts = 1000)
    {
        var points = new List<Vector2>();
        for (int attempt = 0; attempt < maxAttempts && points.Count < count; attempt++)
        {
            var p = new Vector2(
                (float)(rng.NextDouble() * 2 - 1) * halfSize,
                (float)(rng.NextDouble() * 2 - 1) * halfSize);

            if (Vector2.Distance(p, keepClearOf) < clearRadius) continue;

            bool tooClose = false;
            foreach (var q in points)
                if (Vector2.Distance(p, q) < minSpacing) { tooClose = true; break; }

            if (!tooClose) points.Add(p);
        }
        return points;
    }
}

class Program
{
    static void Main()
    {
        var pts = SpawnPoints.Scatter(new Random(7), count: 12, halfSize: 9f, minSpacing: 3f,
                                      keepClearOf: Vector2.Zero, clearRadius: 2.5f);

        float closest = float.MaxValue, nearestToStart = float.MaxValue;
        for (int i = 0; i < pts.Count; i++)
        {
            nearestToStart = Math.Min(nearestToStart, pts[i].Length());
            for (int j = i + 1; j < pts.Count; j++)
                closest = Math.Min(closest, Vector2.Distance(pts[i], pts[j]));
        }

        Console.WriteLine($"placed {pts.Count}");
        Console.WriteLine($"spacing ok: {closest >= 3f}");
        Console.WriteLine($"start clear: {nearestToStart >= 2.5f}");

        // Asking for more than fits ends gracefully instead of looping forever.
        var crowded = SpawnPoints.Scatter(new Random(7), count: 500, halfSize: 9f, minSpacing: 3f,
                                          keepClearOf: Vector2.Zero, clearRadius: 2.5f);
        Console.WriteLine($"crowded request placed fewer than 500: {crowded.Count < 500}");
    }
}
// Expected output:
// placed 12
// spacing ok: True
// start clear: True
// crowded request placed fewer than 500: True
```

The `maxAttempts` limit matters: without it, asking for more points than fit would loop forever and freeze the editor. The Unity component that uses it is short:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections.Generic;
using UnityEngine;

namespace EmberRun
{
    public class EmberSpawner : MonoBehaviour
    {
        [SerializeField] private Ember emberPrefab;
        [SerializeField, Min(1)] private int count = 12;
        [SerializeField] private float arenaHalfSize = 9f;
        [SerializeField] private float minSpacing = 3f;
        [SerializeField] private float clearRadius = 2.5f;
        [SerializeField] private int seed = 0;   // 0 means "different every run"

        private readonly List<Ember> spawned = new List<Ember>();

        public IReadOnlyList<Ember> Spawned => spawned;

        public void SpawnAll()
        {
            var rng = new System.Random(seed != 0 ? seed : System.Environment.TickCount);
            var points = SpawnPoints.Scatter(rng, count, arenaHalfSize, minSpacing,
                                             System.Numerics.Vector2.Zero, clearRadius);
            foreach (var p in points)
            {
                Vector3 position = transform.position + new Vector3(p.X, 0.5f, p.Y);
                Ember ember = Instantiate(emberPrefab, position, Quaternion.identity, transform);
                spawned.Add(ember);
            }
            if (points.Count < count)
                Debug.LogWarning($"Only placed {points.Count} of {count} embers; arena too crowded.", this);
        }
    }
}
```

`Instantiate(prefab, position, rotation, parent)` parents the new embers under the spawner, keeping the Hierarchy tidy and letting you clear them all by destroying one object. The game's 2D plane is the X–Z plane in 3D, so the point's `Y` becomes the world `z`.

### 6.5 Scenes

A scene is an asset (`.unity`) holding a hierarchy of GameObjects. Ember Run will have two:

- **MainMenu:** title, play button, settings and high score.
- **Game:** the arena, the player, the spawners and the HUD.

To load scenes by name in a build, add them to the scene list: open **File > Build Profiles** and add them under the scene list ([Unity, 2026g](https://docs.unity.com/en-us/engine/6000.7/manual/building-and-publishing/build-settings/build-profiles-reference)). The first scene in the list is the one the game starts in.

Load a scene with the `SceneManager` class:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.SceneManagement;

public class SceneLoader : MonoBehaviour
{
    [SerializeField] private string gameScene = "Game";
    [SerializeField] private GameObject loadingScreen;

    public void LoadGameImmediately()
    {
        SceneManager.LoadScene(gameScene);   // blocks until loaded: fine for small scenes
    }

    public async void LoadGameWithLoadingScreen()
    {
        loadingScreen.SetActive(true);
        AsyncOperation op = SceneManager.LoadSceneAsync(gameScene);
        await Awaitable.FromAsyncOperation(op, destroyCancellationToken);
        // The old scene, and this object with it, has now been unloaded.
    }
}
```

`LoadScene` unloads the current scene and loads the new one, destroying every object in the old scene. `LoadSceneAsync` loads in the background while the current scene keeps running, which lets you show a loading screen or animation. The `async void` here is acceptable because it is an entry point called by a UI button; Chapter 3 explains the cautions.

### 6.6 Additive scenes and persistent objects

`LoadSceneMode.Additive` loads a scene on top of the ones already open instead of replacing them. Larger games use additive scenes to split a level into parts that different people can edit at once, to stream areas in and out, or to keep the UI in its own scene.

Some objects need to survive scene changes: a music player that should not restart, or a settings service. Two common approaches:

1. **`DontDestroyOnLoad(gameObject)`** moves an object into a special scene that is never unloaded. Simple, but if the scene that creates it is loaded again, you get a second copy unless you guard against it.
2. **A bootstrap scene.** The first scene in the build holds the persistent objects and loads the menu additively. Persistent objects are created exactly once, by construction.

### 6.7 Singletons, and passing data between scenes

The quickest way to let any script reach a manager is a **singleton**: a class with a static `Instance` property pointing to its one object.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class MusicPlayer : MonoBehaviour
{
    public static MusicPlayer Instance { get; private set; }

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);           // a copy already exists: remove this one
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }
}
```

Singletons are popular because they are convenient, and controversial because they are global state: any script can depend on them invisibly, they make testing harder, and the order in which they are created becomes a source of bugs. A reasonable policy for small games is to allow a few singletons for true application-wide services (audio, settings, saving) and to pass everything else by serialized reference. Chapter 11 shows a third option, ScriptableObject assets, which many teams prefer for shared data such as "the player's current score".

To pass a value from one scene to the next, such as the difficulty chosen in the menu, use one of: a field on a persistent object, a static field (reset it as Chapter 5 describes), or a ScriptableObject asset referenced by both scenes.

### 6.8 Exercises

1. Make a prefab variant **Drone Fast** and override its speed and material. Then add a light to the base Drone prefab. Does Drone Fast get the light? Why?
2. Add a `respawnDelay` to `EmberSpawner` so a collected ember reappears at a new random point after a delay. Use a coroutine.
3. Make `SpawnPoints.Scatter` also keep points at least 1 unit from the arena edge. Change the code and check it with the test program.
4. The `MusicPlayer` singleton lives in the MainMenu scene. What happens when the player returns to the menu from the game? Walk through `Awake` for the second copy.
5. Design a bootstrap scene for Ember Run: list the objects it holds and the order in which scenes load.
## Chapter 7: The Input System

Players use keyboards, mice, gamepads, touchscreens and XR controllers, and they expect to rebind controls. Unity's **Input System** package handles all of these through one abstraction, the **action**: your code asks "how much is the player moving?", not "is the W key down?". This chapter sets up Ember Run's controls and covers reading input, gamepad support and rebinding.

### 7.1 Two input systems

Unity has two input systems, and tutorials use both.

- The **Input Manager** is the original system: `Input.GetKey(KeyCode.Space)`, `Input.GetAxis("Horizontal")`. It is simple but handles new devices and rebinding poorly.
- The **Input System** package (namespace `UnityEngine.InputSystem`) is the current system. In Unity 6.7 the package's version number matches the editor, 6.7.0 ([Unity, 2026h](https://docs.unity3d.com/Packages/com.unity.inputsystem@6.7/manual/quick-start-guide.html)).

New Unity 6 projects are set up for the Input System. **Edit > Project Settings > Player > Active Input Handling** chooses which system runs: *Input System Package (New)*, *Input Manager (Old)*, or *Both*. Use the new system for new work. If you paste an old tutorial's `Input.GetAxis` into a project set to the new system only, it throws an `InvalidOperationException` at run time.

### 7.2 Actions, bindings and maps

Three ideas carry the whole system:

- An **action** is something the player does: *Move*, *Look*, *Jump*, *Pause*. Actions have a type: **Value** actions report a continuous value such as a `Vector2` for a stick; **Button** actions report presses.
- A **binding** connects an action to a control: *Move* to the left stick, and also to W, A, S and D through a **composite** that turns four keys into a `Vector2`.
- An **action map** is a named group of actions that you enable together: a *Player* map for gameplay and a *UI* map for menus.

All of this lives in an **Input Actions asset**. Unity 6 projects use a **project-wide** actions asset, created from **Edit > Project Settings > Input System Package > Input Actions**, with the button **Create and assign a default project-wide Action Asset**. The default asset contains a *Player* map (Move, Look, Jump, Attack and others) and a *UI* map (Navigate, Submit, Cancel and others), already bound to keyboard, mouse, gamepad, touch and XR. It is enabled automatically when you enter Play mode.

For Ember Run, open the asset and add two Button actions to the *Player* map:

| Action | Keyboard binding | Gamepad binding |
| --- | --- | --- |
| **Dash** | Left Shift | Button East |
| **Pause** | Escape | Start |

Keep the existing *Move*. The Ember Run player moves on the ground and dashes; it does not jump.

Bindings can also carry **interactions**, which change when an action fires (*Hold* fires after a button is held for a time; *Tap* fires only for a short press), and **processors**, which transform values (*Normalize*, *Invert*, *Scale*, *Stick Deadzone*).

### 7.3 Reading actions in code

The most direct way to read an action is to find it in the project-wide asset and poll it:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EmberRun
{
    public class PlayerInputReader : MonoBehaviour
    {
        private InputAction move;
        private InputAction dash;
        private InputAction pause;

        public Vector2 Move { get; private set; }
        public event Action DashPressed;
        public event Action PausePressed;

        private void Awake()
        {
            move  = InputSystem.actions.FindAction("Player/Move",  throwIfNotFound: true);
            dash  = InputSystem.actions.FindAction("Player/Dash",  throwIfNotFound: true);
            pause = InputSystem.actions.FindAction("Player/Pause", throwIfNotFound: true);
        }

        private void Update()
        {
            Move = move.ReadValue<Vector2>();                 // (0,0) when nothing is pressed
            if (dash.WasPressedThisFrame())  DashPressed?.Invoke();
            if (pause.WasPressedThisFrame()) PausePressed?.Invoke();
        }
    }
}
```

Polling methods on `InputAction`:

| Method | Returns |
| --- | --- |
| `ReadValue<T>()` | The current value, such as a `Vector2` for *Move* or a `float` for a trigger |
| `IsPressed()` | Whether a button is held down now |
| `WasPressedThisFrame()` | Whether it went down during this frame |
| `WasReleasedThisFrame()` | Whether it came up during this frame |

`throwIfNotFound: true` turns a typo in an action name into an immediate, clear error rather than a `null` that surfaces later. Use the `"Map/Action"` form when two maps have actions with the same name.

This reader is a separate component on purpose. The movement code in Chapter 8 depends on `Move` and `DashPressed`, not on the Input System, so you could drive the player from a replay or an AI by swapping the reader. The events are plain C# events, so `?.Invoke` is correct here.

### 7.4 Callbacks instead of polling

Actions also raise events. `started` fires when a control begins to move, `performed` when the action triggers, and `canceled` when it stops.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

public class PauseListener : MonoBehaviour
{
    [SerializeField] private InputActionReference pauseAction;   // drag the action in from the asset

    private void OnEnable()  => pauseAction.action.performed += OnPause;
    private void OnDisable() => pauseAction.action.performed -= OnPause;

    private void OnPause(InputAction.CallbackContext context)
    {
        Debug.Log($"Pause pressed on {context.control.device.displayName}");
    }
}
```

An `InputActionReference` field lets you pick an action from the asset in the Inspector instead of typing its name. Callbacks suit actions that happen occasionally, like pausing; polling in `Update` suits continuous values like movement. Both are fine; pick one style per project and stick to it.

### 7.5 The PlayerInput component

The **Player Input** component is a no-code way to connect actions to scripts. Add it to the player, assign the actions asset, and choose a **Behavior**: *Send Messages* calls methods named after the actions, such as `OnMove(InputValue value)`, on the same GameObject; *Invoke Unity Events* exposes a UnityEvent per action in the Inspector. Player Input also manages control schemes and is the basis of local multiplayer, where a **Player Input Manager** creates a player each time a new gamepad presses a button.

For a single-player game, the code-first reader above is more explicit and easier to debug. Reach for Player Input when you need local multiplayer or automatic control-scheme switching.

### 7.6 Devices directly

For debug keys and quick prototypes you can read devices directly:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

public class DebugKeys : MonoBehaviour
{
    private void Update()
    {
        if (Keyboard.current != null && Keyboard.current.f1Key.wasPressedThisFrame)
            Debug.Log("Toggle debug overlay");

        if (Gamepad.current != null && Gamepad.current.leftShoulder.isPressed)
            Debug.Log("Left shoulder held");
    }
}
```

`Keyboard.current` and `Gamepad.current` are `null` when no such device is connected, so always check. Do not ship gameplay controls written this way: they cannot be rebound and ignore other devices.

### 7.7 Sticks, deadzones and feel

Analogue sticks never rest at exactly zero, and they report values in a circle, not a square. The Input System's *Stick Deadzone* processor handles both, but it helps to know what it does, because input feel is one of the most noticeable qualities of a game.

There are two ways to apply a deadzone. An **axial** deadzone zeroes each axis separately, which makes diagonal movement snap towards the axes. A **radial** deadzone looks at the stick's distance from centre and rescales it so movement starts smoothly just outside the deadzone:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Numerics;

public static class StickFilter
{
    public static Vector2 Axial(Vector2 v, float dead) =>
        new Vector2(Math.Abs(v.X) < dead ? 0 : v.X, Math.Abs(v.Y) < dead ? 0 : v.Y);

    public static Vector2 Radial(Vector2 v, float dead, float max = 0.95f)
    {
        float m = v.Length();
        if (m < dead) return Vector2.Zero;
        float scaled = Math.Clamp((m - dead) / (max - dead), 0f, 1f);
        return v / m * scaled;     // keep the direction, remap the length to 0..1
    }
}

class Program
{
    static string F(Vector2 v) => $"({v.X:0.00}, {v.Y:0.00})";

    static void Main()
    {
        var nearlyUp = new Vector2(0.15f, 0.70f);   // pushing up, a little to the right
        Console.WriteLine($"axial : {F(StickFilter.Axial(nearlyUp, 0.2f))}");
        Console.WriteLine($"radial: {F(StickFilter.Radial(nearlyUp, 0.2f))}");

        var resting = new Vector2(0.08f, -0.05f);   // a worn stick at rest
        Console.WriteLine($"rest  : {F(StickFilter.Radial(resting, 0.2f))}");

        var full = new Vector2(0.70f, 0.70f);       // full diagonal
        Console.WriteLine($"full  : {StickFilter.Radial(full, 0.2f).Length():0.00}");
    }
}
// Expected output:
// axial : (0.00, 0.70)
// radial: (0.14, 0.67)
// rest  : (0.00, 0.00)
// full  : 1.00
```

The axial filter throws away the sideways component entirely, so a player gently steering up and to the right goes straight up. The radial filter keeps the direction. Note also that a full diagonal on a real stick has a length of about 0.99, not 1.41, while W plus D on a keyboard composite gives `(1, 1)` unless the composite's mode is set to normalise it. Set the *Move* composite to **Digital Normalized** so keyboard players do not move faster diagonally.

`Math.Clamp` exists in modern .NET but not in .NET Standard 2.1. In Unity, use `Mathf.Clamp` or `Mathf.Clamp01`.

### 7.8 Rebinding and saving bindings

Players expect to change controls, and some need to for accessibility. The Input System supports interactive rebinding: you start an operation, the player presses a control, and the binding is overridden. Overrides are stored separately from the asset and can be saved as JSON.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

public class RebindDash : MonoBehaviour
{
    private const string PrefsKey = "input-bindings";

    private void Start()
    {
        string saved = PlayerPrefs.GetString(PrefsKey, string.Empty);
        if (!string.IsNullOrEmpty(saved))
            InputSystem.actions.LoadBindingOverridesFromJson(saved);
    }

    public void StartRebind()
    {
        InputAction dash = InputSystem.actions.FindAction("Player/Dash", throwIfNotFound: true);
        dash.Disable();                                   // actions must be disabled while rebinding
        dash.PerformInteractiveRebinding(0)               // binding index 0: the first binding
            .WithControlsExcluding("<Mouse>/position")
            .WithCancelingThrough("<Keyboard>/escape")
            .OnComplete(operation =>
            {
                operation.Dispose();
                dash.Enable();
                PlayerPrefs.SetString(PrefsKey, InputSystem.actions.SaveBindingOverridesAsJson());
                PlayerPrefs.Save();
            })
            .OnCancel(operation =>
            {
                operation.Dispose();
                dash.Enable();
            })
            .Start();
    }
}
```

The rebinding operation allocates native memory, so it must be disposed when it ends, whether completed or cancelled. Binding index 0 rebinds the first binding of the action; for an action with both keyboard and gamepad bindings, find the right index by control scheme or binding group. The Input System package includes a **Rebinding UI** sample, installable from the Package Manager, which handles these details and is a good starting point for a real settings screen.

### 7.9 Exercises

1. Add a *Look* readout to `PlayerInputReader` and log the mouse delta and the right stick. What units does each report?
2. Change the radial deadzone to also apply a response curve, raising the remapped length to the power 2 so small movements are finer. Print the result for stick lengths 0.3, 0.6 and 0.9.
3. Make the *Dash* action use a *Hold* interaction of 0.3 seconds as an alternative "charged dash". How do you tell a tap from a hold in code?
4. Switch from the *Player* map to the *UI* map when the pause menu opens, and back when it closes. Which API calls do this?
5. Why does `RebindDash` disable the action before rebinding? What might happen if it did not?
## Chapter 8: Physics and collisions

Unity's 3D physics runs on NVIDIA PhysX and its 2D physics on Box2D. Both simulate rigid bodies that fall, bounce, collide and push each other, and both tell your scripts when things touch. This chapter covers the 3D side; Chapter 13 shows what changes in 2D. By the end, Ember Run's player moves and dashes with physics, collects embers, and gets knocked about by drones.

### 8.1 Rigidbodies and colliders

Two components make an object physical:

- A **collider** gives it a shape for collisions. Use primitive colliders (Box, Sphere, Capsule) whenever you can: they are fast and robust. A **Mesh Collider** follows a mesh exactly and suits static level geometry; on a moving object it must be marked *Convex*.
- A **Rigidbody** makes it move under physics: gravity, forces, collisions. An object with a collider but no Rigidbody is **static**: walls and floors that never move.

A Rigidbody can be **dynamic** (moved by forces and collisions) or **kinematic** (`isKinematic = true`), which ignores forces and is moved only by your code, while still pushing dynamic bodies out of its way. Moving platforms and scripted enemies are often kinematic.

Important Rigidbody settings:

| Setting | What it does |
| --- | --- |
| **Mass** | Kilograms. Only relative masses matter for collisions |
| **Linear Damping**, **Angular Damping** | Slow motion over time, like air resistance. Called Drag and Angular Drag before Unity 6 |
| **Use Gravity** | Whether gravity applies |
| **Interpolate** | Smooths drawing between physics steps (Chapter 5). Turn it on for the player and anything the camera follows |
| **Collision Detection** | *Discrete* is cheapest. *Continuous* modes stop fast objects tunnelling through thin walls |
| **Constraints** | Freeze movement or rotation on chosen axes. Freeze X and Z rotation on a character so it never topples |

In Unity 6 the velocity property is `Rigidbody.linearVelocity`; older tutorials use `velocity` ([Unity, 2026i](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/rigidbody/linearvelocity)).

### 8.2 Moving physics objects correctly

Once an object has a dynamic Rigidbody, physics owns its position. Setting `transform.position` directly teleports it and fights the simulation. Instead, use one of:

| Approach | Use for |
| --- | --- |
| `AddForce(f, ForceMode.Force)` | Continuous pushes, such as thrusters, applied every `FixedUpdate` |
| `AddForce(f, ForceMode.Impulse)` | Instant kicks, such as explosions, jumps and knockback |
| `ForceMode.Acceleration`, `ForceMode.VelocityChange` | The same, ignoring mass |
| Setting `linearVelocity` | Responsive character control, where you want exact speeds |
| `MovePosition`, `MoveRotation` | Kinematic bodies, moved along a path you compute |

Do this in `FixedUpdate`. An `AddForce(..., ForceMode.Force)` in `Update` would be applied more times per physics step on a fast machine than on a slow one.

### 8.3 Dash with a buffer and a cooldown

Ember Run's dash has two rules that make it feel good. A **cooldown** stops it being spammed. An **input buffer** remembers a press for a short window, so a player who presses dash a fraction of a second before the cooldown ends still gets their dash instead of a dropped input. The rules are pure logic, so they live in a plain C# class:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class DashGate
{
    private readonly float bufferWindow;
    private readonly float cooldown;
    private float pressedAt = float.NegativeInfinity;
    private float readyAt;

    public DashGate(float bufferWindow, float cooldown)
    {
        this.bufferWindow = bufferWindow;
        this.cooldown = cooldown;
    }

    public void Press(float now) => pressedAt = now;

    // Call once per physics step. True means "dash now".
    public bool TryConsume(float now)
    {
        if (now - pressedAt > bufferWindow) return false;   // no recent press
        if (now < readyAt) return false;                    // still cooling down; keep the press buffered
        pressedAt = float.NegativeInfinity;
        readyAt = now + cooldown;
        return true;
    }
}

class Program
{
    static void Main()
    {
        var gate = new DashGate(bufferWindow: 0.12f, cooldown: 0.8f);
        void Step(float t) { if (gate.TryConsume(t)) Console.WriteLine($"dash at {t:0.00}"); }

        gate.Press(0.00f); Step(0.00f);          // dashes immediately
        gate.Press(0.30f); Step(0.30f);          // cooling down: dropped once the buffer expires
        Step(0.40f); Step(0.50f);
        gate.Press(0.72f);                       // pressed 0.08 s before the cooldown ends
        Step(0.74f); Step(0.78f); Step(0.80f);   // buffered press fires at 0.80
        gate.Press(1.70f); Step(1.70f);
    }
}
// Expected output:
// dash at 0.00
// dash at 0.80
// dash at 1.70
```

The motor component turns input into velocity. It accelerates towards the desired speed rather than snapping to it, which gives a slight weight to the movement, and moves relative to the camera so "up" on the stick always means "away from the camera":

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(Rigidbody))]
    public class PlayerMotor : MonoBehaviour
    {
        [SerializeField] private PlayerInputReader input;
        [SerializeField] private Transform cameraTransform;
        [SerializeField] private float maxSpeed = 6f;
        [SerializeField] private float acceleration = 40f;
        [SerializeField] private float dashSpeed = 16f;
        [SerializeField] private float dashDuration = 0.15f;
        [SerializeField] private float dashCooldown = 0.8f;
        [SerializeField] private float dashBuffer = 0.12f;

        private Rigidbody body;
        private DashGate dashGate;
        private Vector3 dashDirection;
        private float dashTimeLeft;

        public bool IsDashing => dashTimeLeft > 0f;

        private void Awake()
        {
            body = GetComponent<Rigidbody>();
            body.interpolation = RigidbodyInterpolation.Interpolate;
            body.constraints = RigidbodyConstraints.FreezeRotation;
            dashGate = new DashGate(dashBuffer, dashCooldown);
        }

        private void OnEnable()  => input.DashPressed += OnDashPressed;
        private void OnDisable() => input.DashPressed -= OnDashPressed;

        private void OnDashPressed() => dashGate.Press(Time.time);   // recorded in Update...

        private void FixedUpdate()                                     // ...consumed here
        {
            Vector3 wish = CameraRelative(input.Move);

            if (dashGate.TryConsume(Time.time))
            {
                dashDirection = wish.sqrMagnitude > 0.01f ? wish.normalized : transform.forward;
                dashTimeLeft = dashDuration;
            }

            Vector3 velocity = body.linearVelocity;
            Vector3 horizontal = new Vector3(velocity.x, 0f, velocity.z);

            if (IsDashing)
            {
                horizontal = dashDirection * dashSpeed;
                dashTimeLeft -= Time.fixedDeltaTime;
            }
            else
            {
                horizontal = Vector3.MoveTowards(horizontal, wish * maxSpeed,
                                                 acceleration * Time.fixedDeltaTime);
            }

            body.linearVelocity = new Vector3(horizontal.x, velocity.y, horizontal.z);   // keep gravity's y

            if (horizontal.sqrMagnitude > 0.01f)
                body.MoveRotation(Quaternion.LookRotation(horizontal, Vector3.up));
        }

        private Vector3 CameraRelative(Vector2 stick)
        {
            Vector3 forward = cameraTransform.forward;
            forward.y = 0f;
            forward.Normalize();
            Vector3 right = new Vector3(forward.z, 0f, -forward.x);
            return Vector3.ClampMagnitude(forward * stick.y + right * stick.x, 1f);
        }
    }
}
```

Inside `FixedUpdate`, `Time.time` returns the time of the current physics step, so the gate sees consistent times. Set the player's Rigidbody mass to 1 and give the arena floor a Box Collider.

### 8.4 Collisions and triggers

When colliders touch, physics can respond in two ways.

- **Collisions** are solid: objects bounce off and push each other. Unity calls `OnCollisionEnter`, `OnCollisionStay` and `OnCollisionExit` with a `Collision` argument describing the contact points, the relative velocity and the other object.
- **Triggers** are not solid. A collider with **Is Trigger** ticked lets things pass through and calls `OnTriggerEnter`, `OnTriggerStay` and `OnTriggerExit` with the other `Collider`. Use triggers for pickups, checkpoints, damage zones and detection areas.

For any of these messages to arrive, **at least one of the two objects must have a Rigidbody** (kinematic is fine). Two static colliders never report contacts, because physics assumes static things never meet. This is the most common reason a trigger "does nothing".

Embers are triggers:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(Collider))]
    public class Ember : MonoBehaviour
    {
        public event Action<Ember> Collected;
        private bool taken;

        private void Reset()
        {
            GetComponent<Collider>().isTrigger = true;   // Reset runs when the component is first added
        }

        private void OnTriggerEnter(Collider other)
        {
            if (taken || !other.CompareTag("Player")) return;
            taken = true;
            Collected?.Invoke(this);
            gameObject.SetActive(false);
        }

        public void Respawn(Vector3 position)
        {
            transform.position = position;
            taken = false;
            gameObject.SetActive(true);
        }
    }
}
```

The `taken` flag matters: a player with two colliders, or two physics steps in one frame, could otherwise collect the same ember twice before it disappears. `CompareTag` is the efficient way to test a tag; `other.tag == "Player"` allocates a string.

The drones use collisions. A drone hitting the player knocks them back; a dashing player hitting a drone stuns it instead:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    public class DroneContact : MonoBehaviour
    {
        [SerializeField] private float knockbackImpulse = 9f;
        [SerializeField] private float stunSeconds = 2f;
        [SerializeField] private DroneController drone;

        private void OnCollisionEnter(Collision collision)
        {
            Rigidbody other = collision.rigidbody;
            if (other == null || !other.TryGetComponent(out PlayerMotor player)) return;

            if (player.IsDashing)
            {
                drone.Stun(stunSeconds);
                return;
            }

            Vector3 away = other.position - transform.position;
            away.y = 0f;
            other.AddForce(away.normalized * knockbackImpulse + Vector3.up * 2f, ForceMode.Impulse);
        }
    }
}
```

`collision.rigidbody` is the other object's Rigidbody (or `null`), which is where the player's components live even if the collider that touched is on a child object. `DroneController` is the drone's MonoBehaviour that owns a `DroneBrain` from Chapter 3 and moves a kinematic Rigidbody with `MovePosition`; the chapter's exercises ask you to write it.

### 8.5 Layers and the collision matrix

Not everything should collide with everything. Drones should hit the player but not each other; embers should be detected only by the player. Put objects on **layers** (set in the top right of the Inspector, defined in **Tags and Layers**), then untick pairs in **Edit > Project Settings > Physics > Layer Collision Matrix**. Physics skips unticked pairs entirely, which is both correct and fast.

For Ember Run, create layers `Player`, `Drone`, `Pickup` and `Ground`, and untick *Drone–Drone*, *Pickup–Drone*, *Pickup–Ground* and *Pickup–Pickup*.

### 8.6 Asking the physics world questions

You can query the physics world without waiting for collisions:

| Query | Answers |
| --- | --- |
| `Physics.Raycast` | Does a ray hit anything, and where? |
| `Physics.SphereCast`, `CapsuleCast`, `BoxCast` | Would a moving shape hit anything? |
| `Physics.OverlapSphere`, `OverlapBox`, `OverlapCapsule` | What colliders are inside this shape now? |

All of them take a **layer mask** to limit what they consider, and a `QueryTriggerInteraction` to say whether triggers count. Here is a ground check and an ember magnet power-up that pulls nearby embers in:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    public class PlayerSenses : MonoBehaviour
    {
        [SerializeField] private LayerMask groundMask;
        [SerializeField] private LayerMask pickupMask;
        [SerializeField] private float magnetRadius = 4f;
        [SerializeField] private float magnetSpeed = 10f;
        [SerializeField] private bool magnetActive;

        private readonly Collider[] nearby = new Collider[16];   // reused: no allocation per query

        public bool IsGrounded { get; private set; }

        private void FixedUpdate()
        {
            Vector3 origin = transform.position + Vector3.up * 0.1f;
            IsGrounded = Physics.Raycast(origin, Vector3.down, out RaycastHit hit, 0.3f,
                                         groundMask, QueryTriggerInteraction.Ignore);
            Debug.DrawRay(origin, Vector3.down * 0.3f, IsGrounded ? Color.green : Color.red);

            if (!magnetActive) return;
            int count = Physics.OverlapSphereNonAlloc(transform.position, magnetRadius, nearby,
                                                      pickupMask, QueryTriggerInteraction.Collide);
            for (int i = 0; i < count; i++)
            {
                Transform ember = nearby[i].transform;
                ember.position = Vector3.MoveTowards(ember.position, transform.position,
                                                     magnetSpeed * Time.fixedDeltaTime);
            }
        }
    }
}
```

`OverlapSphereNonAlloc` fills an array you supply instead of returning a new one, so it produces no garbage ([Unity, 2026j](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/physics/overlapspherenonalloc)). If the array fills up, extra colliders are silently ignored, so size it for the worst case. Moving the embers' transforms directly is acceptable here because embers have no Rigidbody; they are static triggers being repositioned.

A `LayerMask` field shows as a multi-select dropdown in the Inspector. In code, a mask for one layer is `1 << LayerMask.NameToLayer("Ground")`, or `LayerMask.GetMask("Ground", "Drone")` for several.

### 8.7 Physics materials, character controllers and joints

A **Physics Material** asset (`PhysicsMaterial` in code; `PhysicMaterial` before Unity 6) sets friction and bounciness on a collider. Give the drones a bouncy material and the arena's walls a frictionless one so the player slides along them instead of sticking.

The **Character Controller** component is an alternative to a Rigidbody for characters. It moves with `controller.Move(delta)`, slides along walls and climbs steps and slopes, but does not respond to forces; you write gravity and pushes yourself. Choose it when you want precise, non-physical control of a walking character, as in many first- and third-person games. Choose a Rigidbody, as Ember Run does, when the character should be knocked about by the world.

**Joints** (Hinge, Spring, Fixed, Configurable) connect Rigidbodies: doors on hinges, chains, ragdolls. They are beyond this book's scope; the Unity Manual's joint pages are a good next step.

### 8.8 Common physics problems

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Trigger or collision message never arrives | Neither object has a Rigidbody; or layers do not collide; or method name or signature misspelled | Add a kinematic Rigidbody; check the matrix; check `OnTriggerEnter(Collider other)` exactly |
| Fast object passes through walls | Discrete detection skips over thin colliders | Continuous collision detection; thicker colliders |
| Character jitters on camera | No interpolation, or camera moved in `Update` | Turn on Interpolate; move the camera in `LateUpdate` |
| Object behaves differently at different frame rates | Forces applied in `Update` | Move them to `FixedUpdate` |
| Everything feels floaty or heavy | World scale wrong | Model at real-world scale; 1 unit = 1 metre |

### 8.9 Exercises

1. Write `DroneController`: a kinematic Rigidbody that chases the player with `MovePosition` while its `DroneBrain` (Chapter 3) is in the *Chase* state, follows waypoints in *Patrol*, and stays still in *Stunned*.
2. Add a `KillZone`: a large trigger below the arena that, when the player enters, resets them to the start point and zeroes their velocity. Why must you set `linearVelocity` as well as the position?
3. Change `DashGate` so the buffer window is measured from the end of the cooldown instead of from the press. Is the dash easier or harder to use? Test both with the same press times.
4. Use `Physics.SphereCast` to stop the dash short of walls instead of slamming into them.
5. Two embers overlap and the player touches both in the same step. How many `OnTriggerEnter` calls happen, on which objects? Does Ember's `taken` flag still matter?
## Chapter 9: User interface

Every game needs UI: a heads-up display (HUD) during play, menus around it, and often labels in the world itself. Unity has two UI systems, and this chapter teaches the one to use by default, UI Toolkit, and when to use the other, uGUI. By the end, Ember Run has a HUD, a main menu and a pause menu.

### 9.1 Two UI systems

| | UI Toolkit | uGUI (Unity UI) |
| --- | --- | --- |
| Model | Retained-mode tree of visual elements, styled like the web | GameObjects with `RectTransform`s on a `Canvas` |
| Authoring | UI Builder; UXML layout files; USS style sheets | Scene view; components in the Inspector |
| Layout | Flexbox | Anchors and pivots, plus layout groups |
| Best at | Menus, HUDs, settings screens, editor tools | World-space UI, UI that mixes with 3D, existing projects |
| Text | Built in | TextMeshPro (part of the uGUI package in Unity 6) |

Unity's own guidance for 6.7 is that UI Toolkit "covers most of what you need for game UI" ([Unity, 2026a](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)). Use UI Toolkit for screen-space HUDs and menus, and uGUI for health bars and labels that float in the 3D world, which is where uGUI's world-space canvases are mature and simple. Both can live in one project.

### 9.2 UI Toolkit in five pieces

1. **UXML** files describe the element tree: which labels, buttons and containers, nested how.
2. **USS** files style it with a CSS-like syntax: sizes, colours, fonts, layout.
3. **UI Builder** (**Window > UI Toolkit > UI Builder**) edits both visually. You will rarely type UXML by hand, but it helps to read it.
4. A **Panel Settings** asset says how the UI is drawn: its scale mode, sort order and theme. Set **Scale Mode** to *Scale With Screen Size* with a reference resolution such as 1920 × 1080, so the UI looks the same on every screen.
5. A **UI Document** component on a GameObject puts a UXML file on screen using a Panel Settings asset. Your scripts find elements through it.

Here is Ember Run's HUD layout, as UI Builder would save it:

```xml
<ui:UXML xmlns:ui="UnityEngine.UIElements">
    <Style src="Hud.uss" />
    <ui:VisualElement name="hud" class="hud">
        <ui:Label name="embers-label" text="0 / 12" class="hud-value" />
        <ui:Label name="timer-label" text="01:30.0" class="hud-value" />
        <ui:Label name="lives-label" text="Lives 3" class="hud-value" />
    </ui:VisualElement>
</ui:UXML>
```

And its style sheet:

```css
.hud {
    flex-direction: row;
    justify-content: space-between;
    padding: 24px 40px;
}

.hud-value {
    font-size: 40px;
    color: rgb(255, 214, 140);
    -unity-font-style: bold;
    -unity-text-outline-width: 1px;
    -unity-text-outline-color: rgb(40, 20, 0);
}

.hud-value.warning {
    color: rgb(255, 90, 60);
}
```

Elements are laid out with **flexbox**: a container arranges its children in a row or column (`flex-direction`), and properties such as `justify-content` and `flex-grow` distribute the space. If you have used CSS flexbox on the web, it works the same way. Properties that start with `-unity-` are Unity's own additions.

### 9.3 Driving the UI from code

Find elements by name with the `Q` (query) method, and keep the references. Do it in `OnEnable`, because a UI Document rebuilds its tree when it is enabled.

Keep the formatting logic in plain C# so you can test it. This helper formats the countdown and, just as importantly, only rebuilds a label's text when the displayed value actually changes. Building a new string every frame for a value that changes once a second creates needless garbage (Chapter 14):

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public static class TimeFormat
{
    // 75.38 seconds -> "01:15.3". Truncates so the clock never shows more time than is left.
    public static string Clock(float seconds)
    {
        if (seconds < 0f) seconds = 0f;
        int tenths = (int)(seconds * 10f);
        int minutes = tenths / 600;
        int secs = (tenths / 10) % 60;
        int tenth = tenths % 10;
        return $"{minutes:00}:{secs:00}.{tenth}";
    }
}

public class CachedText
{
    private int lastKey = int.MinValue;
    public string Text { get; private set; } = "";
    public int Rebuilds { get; private set; }

    // Rebuild the string only when the key (what is displayed) changes.
    public bool Update(int key, Func<string> build)
    {
        if (key == lastKey) return false;
        lastKey = key;
        Text = build();
        Rebuilds++;
        return true;
    }
}

class Program
{
    static void Main()
    {
        Console.WriteLine(TimeFormat.Clock(75.38f));
        Console.WriteLine(TimeFormat.Clock(9.99f));
        Console.WriteLine(TimeFormat.Clock(-2f));

        var label = new CachedText();
        float remaining = 3.0f;
        for (int frame = 0; frame < 180; frame++)          // three seconds at 60 fps
        {
            remaining -= 1f / 60f;
            float shown = remaining;
            label.Update((int)(shown * 10f), () => TimeFormat.Clock(shown));
        }
        Console.WriteLine($"final {label.Text}, rebuilt {label.Rebuilds} times in 180 frames");
    }
}
// Expected output:
// 01:15.3
// 00:09.9
// 00:00.0
// final 00:00.0, rebuilt 30 times in 180 frames
```

The view component that uses it:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.UIElements;

namespace EmberRun
{
    [RequireComponent(typeof(UIDocument))]
    public class HudView : MonoBehaviour
    {
        private Label embersLabel;
        private Label timerLabel;
        private Label livesLabel;
        private readonly CachedText timerText = new CachedText();

        private void OnEnable()
        {
            VisualElement root = GetComponent<UIDocument>().rootVisualElement;
            embersLabel = root.Q<Label>("embers-label");
            timerLabel  = root.Q<Label>("timer-label");
            livesLabel  = root.Q<Label>("lives-label");
        }

        public void ShowEmbers(int collected, int total) => embersLabel.text = $"{collected} / {total}";

        public void ShowLives(int lives) => livesLabel.text = $"Lives {lives}";

        public void ShowTime(float secondsLeft)
        {
            if (timerText.Update((int)(secondsLeft * 10f), () => TimeFormat.Clock(secondsLeft)))
                timerLabel.text = timerText.Text;
            timerLabel.EnableInClassList("warning", secondsLeft < 10f);
        }
    }
}
```

`EnableInClassList("warning", condition)` adds or removes a USS class, which switches the colour defined by `.hud-value.warning`. Changing classes rather than setting colours in code keeps the look in the style sheet, where an artist can change it.

The view only displays. It does not know about embers, timers or lives; a game controller (Chapter 15) calls its methods when those change. Keeping views passive like this makes UI easy to rebuild without touching game rules.

Unity 6 also supports **runtime data binding**, which connects element properties directly to fields on a data source object so labels update themselves. It removes boilerplate in large UIs. The manual's runtime binding pages cover it; the explicit approach above is easier to follow while learning.

### 9.4 Menus and buttons

A button raises `clicked`. The main menu needs three:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EmberRun
{
    [RequireComponent(typeof(UIDocument))]
    public class MainMenuView : MonoBehaviour
    {
        [SerializeField] private string gameScene = "Game";
        private Button playButton, settingsButton, quitButton;
        private VisualElement settingsPanel;

        private void OnEnable()
        {
            VisualElement root = GetComponent<UIDocument>().rootVisualElement;
            playButton     = root.Q<Button>("play-button");
            settingsButton = root.Q<Button>("settings-button");
            quitButton     = root.Q<Button>("quit-button");
            settingsPanel  = root.Q<VisualElement>("settings-panel");

            playButton.clicked     += OnPlay;
            settingsButton.clicked += OnSettings;
            quitButton.clicked     += OnQuit;

            settingsPanel.style.display = DisplayStyle.None;
            playButton.Focus();                 // so a gamepad can start navigating at once
        }

        private void OnDisable()
        {
            playButton.clicked     -= OnPlay;
            settingsButton.clicked -= OnSettings;
            quitButton.clicked     -= OnQuit;
        }

        private void OnPlay() => SceneManager.LoadScene(gameScene);

        private void OnSettings()
        {
            bool showing = settingsPanel.style.display == DisplayStyle.Flex;
            settingsPanel.style.display = showing ? DisplayStyle.None : DisplayStyle.Flex;
        }

        private void OnQuit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
```

Points to notice:

- **Show and hide with `style.display`.** `DisplayStyle.None` removes an element from layout; `DisplayStyle.Flex` brings it back. `visible = false` hides it but keeps its space.
- **Focus for gamepads.** UI Toolkit supports keyboard and gamepad navigation between focusable elements. Give something focus when a menu opens, or a controller player has nothing to navigate from.
- **Quitting.** `Application.Quit()` does nothing in the editor, and on the web it does not close the browser tab. The `#if UNITY_EDITOR` block stops Play mode instead. `UNITY_EDITOR` is one of Unity's **scripting symbols**, which let code differ between the editor and builds or between platforms (`UNITY_WEBGL`, `UNITY_ANDROID`).

### 9.5 uGUI for world-space UI

Drones show a ring when stunned. This sits in the world, so it is a uGUI **world-space canvas** on the drone prefab: add a child with a Canvas component, set **Render Mode** to *World Space*, scale it down (a canvas unit is a pixel, so a scale of 0.01 makes 100 pixels one metre), and add an **Image** set to *Filled* with a radial fill.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.UI;

namespace EmberRun
{
    public class StunRing : MonoBehaviour
    {
        [SerializeField] private Image fill;        // Image Type: Filled, Fill Method: Radial 360
        [SerializeField] private Canvas canvas;
        private Camera mainCamera;

        private void Awake() => mainCamera = Camera.main;

        public void Show(float fraction)
        {
            canvas.enabled = fraction > 0f;
            fill.fillAmount = fraction;
        }

        private void LateUpdate()
        {
            // Billboard: face the same way as the camera so the ring is always readable.
            transform.forward = mainCamera.transform.forward;
        }
    }
}
```

`Camera.main` finds the camera tagged *MainCamera*. It is cached internally in modern Unity, but caching it in `Awake` is still a good habit. Disabling the `Canvas` component, rather than the GameObject, is the cheapest way to hide a uGUI canvas, because it keeps the canvas's built geometry.

Screen-space uGUI works too: a Canvas set to *Screen Space - Overlay* with a **Canvas Scaler** set to *Scale With Screen Size*, child objects anchored to corners with `RectTransform` anchors, and an **Event System** with the **Input System UI Input Module** to receive clicks and navigation. You will meet it in older projects and many asset store packages.

### 9.6 UI that respects players

A few habits make UI usable by more people, and most cost nothing if you start with them:

- **Readable text.** Aim for HUD text at least 28 pixels high at 1080p and strong contrast against the game behind it. The outline in the HUD style sheet helps over bright backgrounds.
- **Do not rely on colour alone.** The timer turns red under ten seconds, and also has a value anyone can read. Pair colour changes with shape, text or icons.
- **Full controller and keyboard navigation.** Every menu should work without a mouse. Test it.
- **Scalable text.** A text-size setting is easy with UI Toolkit: change the root element's font size or swap a style sheet.
- **Pause where possible.** Let players pause anywhere except during cutscenes that are themselves skippable.

The Game Accessibility Guidelines ([gameaccessibilityguidelines.com](https://gameaccessibilityguidelines.com)) is a practical checklist written by developers and accessibility specialists.

### 9.7 Exercises

1. Build the HUD in UI Builder from the UXML and USS above, put it on a UI Document in the Game scene, and drive it with a test script that counts down from 90.
2. Add a "lives" display made of three lantern icons (`VisualElement`s with a background image) instead of text. Hide one per life lost.
3. Why does `HudView` query elements in `OnEnable` rather than `Awake`? What would go wrong if the UI Document were disabled and re-enabled?
4. Write the pause menu: a panel with *Resume*, *Restart* and *Main menu* buttons, shown when the *Pause* action fires. Set `Time.timeScale` to 0 while it is open. What else must you remember to restore when leaving the scene?
5. Add a text-size option (Normal, Large, Larger) to the settings panel that scales every label.
## Chapter 10: Animation and audio

Animation and sound are where a game starts to feel alive. A character that leans into a run, a drone that whines louder as it approaches, an ember that chimes when collected: none of these change the rules, and all of them change how the game feels. This chapter covers Unity's Animator, simple animation from code, and the audio system with its mixer.

### 10.1 Animation clips and the Animator

An **Animation Clip** asset stores how properties change over time: bone rotations for a character, or any animatable property of any component, such as a light's intensity or an object's scale. Clips come from two places: imported with a 3D model from tools such as Blender or Maya, or made in Unity's **Animation** window (**Window > Animation > Animation**) by recording keyframes.

An **Animator** component plays clips on an object. It is driven by an **Animator Controller** asset, which is a state machine of exactly the kind Chapter 3 described:

- **States** each play a clip (or a blend tree, below).
- **Transitions** move between states. Each has conditions and a blend duration.
- **Parameters** (Float, Int, Bool, Trigger) are the inputs your scripts set and transitions test.

Edit it in the **Animator** window. For Ember Run's player you need three states, *Idle*, *Run* and *Dash*, and two parameters, a Float `Speed` and a Trigger `Dash`.

Transitions have two settings that confuse everyone at first:

- **Has Exit Time.** If ticked, the transition waits until the current clip reaches a given point before it can happen. Turn it off for transitions that must respond to input immediately, such as Idle to Run. Leave it on for "play this, then go back", such as Dash back to Run.
- **Transition Duration.** How long the two clips blend. Short (0.05 to 0.15 s) feels responsive; long feels smooth but sluggish.

### 10.2 Blend trees

Switching between Idle and Run at a speed threshold looks abrupt. A **blend tree** blends several clips by a parameter instead: at speed 0 it plays Idle, at 3 a walk, at 6 a run, and in between it mixes the neighbours. Right-click in the Animator, choose **Create State > From New Blend Tree**, add the clips as motions, and set their thresholds. 2D blend trees blend by two parameters, such as forward and sideways speed, for strafing characters.

### 10.3 Driving the Animator from code

Set parameters by name, or better, by a hashed ID computed once:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    public class PlayerAnimation : MonoBehaviour
    {
        private static readonly int SpeedId = Animator.StringToHash("Speed");
        private static readonly int DashId  = Animator.StringToHash("Dash");

        [SerializeField] private Animator animator;
        [SerializeField] private Rigidbody body;
        [SerializeField] private PlayerInputReader input;
        [SerializeField] private float speedDamping = 0.1f;

        private void OnEnable()  => input.DashPressed += OnDash;
        private void OnDisable() => input.DashPressed -= OnDash;

        private void Update()
        {
            Vector3 v = body.linearVelocity;
            float groundSpeed = new Vector2(v.x, v.z).magnitude;
            animator.SetFloat(SpeedId, groundSpeed, speedDamping, Time.deltaTime);   // smoothed
        }

        private void OnDash() => animator.SetTrigger(DashId);
    }
}
```

Two details:

- `SetFloat(id, value, dampTime, deltaTime)` eases the parameter towards the target, which stops the blend tree flickering when speed changes sharply.
- Animation here only **follows** the game state. It reads the Rigidbody's velocity; it does not decide how fast the player moves. Keeping animation downstream of gameplay means the game plays the same whatever the animator does. The opposite approach, **root motion**, lets animation clips move the character, which looks more natural for realistic characters but ties movement to the art. Untick **Apply Root Motion** on the Animator unless you want that.

### 10.4 Animation events and state behaviours

An **animation event** calls a method on the object at a chosen frame of a clip: play a footstep sound when a foot lands, or enable a hitbox at the moment a sword swings. Add events in the Animation window's event row; the method must exist on a component on the same GameObject as the Animator.

A **StateMachineBehaviour** is a script attached to an Animator state that receives `OnStateEnter`, `OnStateUpdate` and `OnStateExit` calls. It is useful for effects tied to states, such as spawning a dash trail when the Dash state begins.

### 10.5 Animating from code

Not everything needs a clip. Small procedural motions, such as an ember bobbing, a pickup popping or a button pulsing, are often simpler in code, and they can respond to gameplay values:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections;
using UnityEngine;

namespace EmberRun
{
    public class EmberVisual : MonoBehaviour
    {
        [SerializeField] private float bobHeight = 0.15f;
        [SerializeField] private float bobSpeed = 2f;
        [SerializeField] private float spinSpeed = 90f;
        private Vector3 basePosition;
        private float phase;

        private void OnEnable()
        {
            basePosition = transform.localPosition;
            phase = Random.value * Mathf.PI * 2f;   // so embers do not bob in unison
        }

        private void Update()
        {
            float y = Mathf.Sin(Time.time * bobSpeed + phase) * bobHeight;
            transform.localPosition = basePosition + Vector3.up * y;
            transform.Rotate(0f, spinSpeed * Time.deltaTime, 0f, Space.World);
        }

        public IEnumerator Pop(float duration = 0.2f)
        {
            Vector3 start = transform.localScale;
            for (float t = 0f; t < duration; t += Time.deltaTime)
            {
                float k = t / duration;
                float s = 1f + Mathf.Sin(k * Mathf.PI) * 0.5f;   // swell then shrink back
                transform.localScale = start * s;
                yield return null;
            }
            transform.localScale = start;
        }
    }
}
```

For anything more elaborate, a tweening library saves time; DOTween and PrimeTween are widely used free options on the Asset Store. For cutscenes and choreographed sequences, Unity's **Timeline** package arranges animation, audio, camera cuts and custom events on tracks, like a video editor.

### 10.6 Audio basics

Unity's audio has three parts:

- An **Audio Clip** is a sound file asset (WAV, OGG, MP3, AIFF).
- An **Audio Source** component plays clips from a position in the world.
- One **Audio Listener**, usually on the main camera, hears them. A scene must have exactly one; Unity warns if there are two.

Each clip's import settings matter more than people expect:

| Setting | Short sound effects | Music and long ambience |
| --- | --- | --- |
| Load Type | Decompress On Load | Streaming |
| Compression Format | ADPCM or Vorbis | Vorbis |
| Force To Mono | Usually yes, for 3D sounds | No |

Decompress On Load uses more memory but plays instantly with no CPU cost; Streaming reads from disk as it plays, saving memory for long files.

An Audio Source's **Spatial Blend** slider runs from 2D (heard equally everywhere, for music and UI) to 3D (positioned in the world, louder when near the listener and panned left or right). 3D sources also have a **rolloff** curve and minimum and maximum distances that control how volume falls with distance.

### 10.7 Playing sounds without repetition fatigue

`audioSource.PlayOneShot(clip, volume)` plays a clip on a source without interrupting what it is already playing, which is what you want for effects. Hearing the identical sample twenty times in a row is tiring, so games vary it: pick from several recordings, never the same one twice in a row, and vary the pitch slightly. The selection logic is plain C#:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public class NoRepeatPicker
{
    private readonly Random rng;
    private int last = -1;
    public NoRepeatPicker(int seed) { rng = new Random(seed); }

    public int Next(int count)
    {
        if (count <= 1) return 0;
        int pick = rng.Next(count - 1);     // choose among the others...
        if (pick >= last && last >= 0) pick++;   // ...by skipping over the last index
        last = pick;
        return pick;
    }
}

public static class Volume
{
    public const float MinDb = -80f;

    // A slider from 0 to 1 feels even to the ear only on a logarithmic scale.
    public static float LinearToDecibels(float linear) =>
        linear <= 0.0001f ? MinDb : 20f * (float)Math.Log10(linear);
}

class Program
{
    static void Main()
    {
        var picker = new NoRepeatPicker(seed: 3);
        var picks = new List<int>();
        bool repeated = false;
        for (int i = 0; i < 1000; i++)
        {
            int p = picker.Next(4);
            if (picks.Count > 0 && picks[picks.Count - 1] == p) repeated = true;
            picks.Add(p);
        }
        Console.WriteLine($"any immediate repeat: {repeated}");
        Console.WriteLine($"all four used: {picks.Contains(0) && picks.Contains(1) && picks.Contains(2) && picks.Contains(3)}");

        foreach (float slider in new[] { 1f, 0.5f, 0.1f, 0f })
            Console.WriteLine($"slider {slider:0.0} -> {Volume.LinearToDecibels(slider):0.0} dB");
    }
}
// Expected output:
// any immediate repeat: False
// all four used: True
// slider 1.0 -> 0.0 dB
// slider 0.5 -> -6.0 dB
// slider 0.1 -> -20.0 dB
// slider 0.0 -> -80.0 dB
```

Picking from `count - 1` options and skipping over the last index gives every other clip an equal chance, with no retry loop. The Unity component that uses it:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(AudioSource))]
    public class SfxPlayer : MonoBehaviour
    {
        [SerializeField] private AudioClip[] clips;
        [SerializeField, Range(0f, 1f)] private float volume = 0.8f;
        [SerializeField, Range(0f, 0.3f)] private float pitchVariation = 0.08f;

        private AudioSource source;
        private NoRepeatPicker picker;

        private void Awake()
        {
            source = GetComponent<AudioSource>();
            picker = new NoRepeatPicker(GetInstanceID());
        }

        public void Play()
        {
            if (clips.Length == 0) return;
            source.pitch = 1f + Random.Range(-pitchVariation, pitchVariation);
            source.PlayOneShot(clips[picker.Next(clips.Length)], volume);
        }
    }
}
```

Note that changing `pitch` affects every sound currently playing on that source. For overlapping sounds at different pitches, use several sources or a small pool of them.

`AudioSource.PlayClipAtPoint(clip, position)` is a shortcut that creates a temporary source at a point and destroys it afterwards. It is handy for a sound at the place an ember was collected, after the ember itself has been disabled, but it allocates a new GameObject each time, so avoid it for very frequent sounds.

### 10.8 The Audio Mixer

An **Audio Mixer** asset (**Create > Audio Mixer**) routes sources through **groups**, like channels on a mixing desk. A typical setup is a Master group with Music, SFX and UI groups under it. Set each Audio Source's **Output** to the right group. Groups can carry effects such as low-pass filters and reverb, and **snapshots** store whole mixer states you can blend between, such as a muffled "paused" snapshot.

To control a group's volume from a settings slider, expose its Volume: select the group, right-click **Volume** in the Inspector and choose **Expose**, then rename the exposed parameter (for example `MusicVolume`) in the mixer window's **Exposed Parameters** list.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.Audio;

namespace EmberRun
{
    public class VolumeSettings : MonoBehaviour
    {
        [SerializeField] private AudioMixer mixer;

        public void SetMusic(float slider01) => mixer.SetFloat("MusicVolume", Volume.LinearToDecibels(slider01));
        public void SetSfx(float slider01)   => mixer.SetFloat("SfxVolume",   Volume.LinearToDecibels(slider01));
    }
}
```

Mixer volumes are in decibels, from -80 dB (silent) to +20 dB. Passing the slider value straight through would make most of the slider's travel inaudible and the rest jump; the conversion above makes the slider feel even. Exposed parameters cannot be set reliably in `Awake`, so apply saved volumes in `Start`.

### 10.9 Pausing animation and audio

When the game pauses with `Time.timeScale = 0`, Animators on normal update mode freeze. Set **Update Mode** to *Unscaled Time* on the Animators of pause-menu UI so they keep moving. For audio, `AudioListener.pause = true` pauses all sources, and a source with `ignoreListenerPause = true` keeps playing, which is how pause-menu sounds and music can continue.

### 10.10 Exercises

1. Build an Animator Controller for the player with Idle, Run and Dash. Use a 1D blend tree for Idle and Run. Which transitions should have exit time?
2. Add footstep sounds with an animation event on the run clip, played through `SfxPlayer`.
3. Prove that `NoRepeatPicker` is fair: count picks of each index over 100,000 calls with four clips. What proportions do you expect, and what do you get?
4. Make the drones' hum louder and higher-pitched as they speed up during a chase. Which Audio Source properties do you change, and where in the lifecycle?
5. Create a "Paused" mixer snapshot that applies a low-pass filter to the Music group, and blend to it over 0.3 seconds when the game pauses. Which method blends snapshots?
## Chapter 11: ScriptableObjects and data-driven design

So far, tuning values such as drone speed live on components in scenes and prefabs. That works until a designer wants three difficulty levels, ten drone types and a balance pass across all of them. This chapter moves game data into **ScriptableObject** assets, explains what Unity can and cannot serialize, and shows patterns for keeping data valid.

### 11.1 What a ScriptableObject is

A `ScriptableObject` is a class whose instances are **assets**, saved in the project like materials or prefabs, rather than components on GameObjects. You define the class in code, create as many asset instances as you like in the Project window, and edit them in the Inspector. Any number of scripts can reference the same asset.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [CreateAssetMenu(fileName = "DroneConfig", menuName = "Ember Run/Drone Config")]
    public class DroneConfig : ScriptableObject
    {
        [field: SerializeField, Min(0f)] public float PatrolSpeed { get; private set; } = 3f;
        [field: SerializeField, Min(0f)] public float ChaseSpeed { get; private set; } = 5f;
        [field: SerializeField, Min(0f)] public float SightRange { get; private set; } = 6f;
        [field: SerializeField, Min(0f)] public float LoseRange { get; private set; } = 9f;
        [field: SerializeField, Min(0f)] public float KnockbackImpulse { get; private set; } = 9f;
        [field: SerializeField] public Color Tint { get; private set; } = Color.white;

        private void OnValidate()
        {
            if (LoseRange < SightRange)
            {
                Debug.LogWarning($"{name}: Lose Range should be at least Sight Range; fixing.", this);
                LoseRange = SightRange;
            }
        }
    }
}
```

`[CreateAssetMenu]` adds an entry to the **Create** menu, so designers can make new drone types with a right-click: *Drone Normal*, *Drone Fast*, *Drone Heavy*. Each drone prefab gets a `[SerializeField] private DroneConfig config;` field and reads its numbers from there.

`[field: SerializeField]` applies the attribute to the hidden field behind an auto-property, so the value is serialized and editable while code sees a read-only property. `OnValidate` runs in the editor whenever a value changes in the Inspector, which makes it the place to enforce rules such as the hysteresis gap from Chapter 3.

### 11.2 Why data assets help

- **One place for each fact.** Ten drone prefabs that share *Drone Fast* all change when you edit it. With values on components you would edit ten prefabs and miss one.
- **Designers own the numbers.** Balancing happens in assets, without touching code or scenes, and merges in version control are smaller.
- **Memory.** Instances referencing one asset share its data instead of each storing a copy.
- **Swappable configurations.** Difficulty levels become three assets, and choosing difficulty means choosing which asset the game uses.

The design principle underneath is the one the clean code book calls separating policy from mechanism: code says *how* a drone chases; data says *how fast* and *from how far*.

### 11.3 A trap: play mode edits to assets stick

Changes made to a component during Play mode are undone when you stop (Chapter 4). **Changes made to a ScriptableObject asset during Play mode are not undone**, because the asset is not part of the scene. In the editor, if your code writes `config.ChaseSpeed = 20f` during play, the asset on disk now says 20.

In a build, assets are read-only snapshots: runtime changes last only until the game quits. So the same code behaves differently in the editor and in a build, which is the worst kind of bug. Two rules avoid it:

1. Treat config assets as **read-only at run time**. The private setters above enforce this.
2. When you need mutable per-run state based on an asset, copy it first: `DroneConfig runtimeCopy = Instantiate(config);` creates an in-memory clone you can change freely.

### 11.4 What Unity serializes

Serialization is how Unity saves your fields into scenes, prefabs and assets, and how the Inspector knows what to show. Its rules are narrower than C#'s:

| Serialized | Not serialized |
| --- | --- |
| Public fields, and private fields with `[SerializeField]` | Properties (unless `[field: SerializeField]` on an auto-property) |
| Primitive types, enums, strings | `static`, `const` and `readonly` fields |
| Unity types: `Vector3`, `Color`, `AnimationCurve`, `LayerMask`... | Dictionaries |
| References to `UnityEngine.Object`s: assets, components, GameObjects | Multidimensional and jagged arrays |
| Arrays and `List<T>` of serializable types | Nested lists (`List<List<int>>`) |
| Your own classes and structs marked `[System.Serializable]` | Interfaces and abstract types, unless the field uses `[SerializeReference]` |

Your own `[Serializable]` classes are stored **by value** inside the object that holds them. Two components cannot share one instance of a plain serializable class; if they need to share, make it a ScriptableObject asset, which is stored by reference. `[SerializeReference]` is the exception: it stores plain C# objects by reference and supports polymorphism (a `List<IAbility>` holding different ability classes), at the cost of a less friendly Inspector.

### 11.5 Lookups the Inspector can edit

The Inspector cannot show a `Dictionary`, but designers often need lookup tables, and games need fast lookups. The standard pattern is to serialize a list of entries and build a dictionary from it at load time, validating as you go. Difficulty over time is a good example: Ember Run adds drones as the clock runs down.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

[Serializable]
public struct WaveStep
{
    public float AfterSeconds;   // elapsed time at which this step begins
    public int DroneCount;
    public WaveStep(float after, int count) { AfterSeconds = after; DroneCount = count; }
}

public class WaveTable
{
    private readonly List<WaveStep> steps;

    public WaveTable(List<WaveStep> steps) { this.steps = steps; }

    public List<string> Validate()
    {
        var problems = new List<string>();
        if (steps.Count == 0) { problems.Add("table is empty"); return problems; }
        if (steps[0].AfterSeconds != 0f) problems.Add("first step must start at 0 s");
        for (int i = 1; i < steps.Count; i++)
        {
            if (steps[i].AfterSeconds <= steps[i - 1].AfterSeconds)
                problems.Add($"step {i} starts at {steps[i].AfterSeconds} s, not after step {i - 1}");
            if (steps[i].DroneCount < steps[i - 1].DroneCount)
                problems.Add($"step {i} has fewer drones than step {i - 1}");
        }
        return problems;
    }

    // Step function: the last step whose start time has passed.
    public int DronesAt(float elapsed)
    {
        int count = steps[0].DroneCount;
        foreach (var s in steps)
        {
            if (elapsed < s.AfterSeconds) break;
            count = s.DroneCount;
        }
        return count;
    }
}

class Program
{
    static void Main()
    {
        var good = new WaveTable(new List<WaveStep> {
            new WaveStep(0, 2), new WaveStep(30, 3), new WaveStep(60, 5) });
        Console.WriteLine($"problems: {good.Validate().Count}");
        foreach (float t in new[] { 0f, 29.9f, 30f, 75f })
            Console.WriteLine($"t={t}: {good.DronesAt(t)} drones");

        var bad = new WaveTable(new List<WaveStep> {
            new WaveStep(5, 2), new WaveStep(40, 4), new WaveStep(40, 3) });
        foreach (string p in bad.Validate()) Console.WriteLine($"- {p}");
    }
}
// Expected output:
// problems: 0
// t=0: 2 drones
// t=29.9: 2 drones
// t=30: 3 drones
// t=75: 5 drones
// - first step must start at 0 s
// - step 2 starts at 40 s, not after step 1
// - step 2 has fewer drones than step 1
```

The ScriptableObject wraps it, reporting problems in the editor through `OnValidate`:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections.Generic;
using UnityEngine;

namespace EmberRun
{
    [CreateAssetMenu(fileName = "Difficulty", menuName = "Ember Run/Difficulty")]
    public class DifficultyConfig : ScriptableObject
    {
        [SerializeField] private float roundSeconds = 90f;
        [SerializeField] private int emberCount = 12;
        [SerializeField] private DroneConfig droneType;
        [SerializeField] private List<WaveStep> waves = new List<WaveStep> { new WaveStep(0, 2) };

        private WaveTable table;

        public float RoundSeconds => roundSeconds;
        public int EmberCount => emberCount;
        public DroneConfig DroneType => droneType;
        public WaveTable Waves => table ??= new WaveTable(waves);   // plain C# object: ??= is fine

        private void OnValidate()
        {
            table = null;   // rebuild after edits
            foreach (string problem in new WaveTable(waves).Validate())
                Debug.LogWarning($"{name}: {problem}", this);
        }
    }
}
```

Make three assets, *Easy*, *Normal* and *Hard*. The menu stores the player's choice and the game scene reads it (Chapter 6 listed ways to pass it between scenes; a field on a persistent settings object is simplest).

Because `WaveStep` is a `[Serializable]` struct with public fields, Unity shows the list in the Inspector as rows with *After Seconds* and *Drone Count* columns.

### 11.6 ScriptableObjects as shared variables and events

Some teams push the idea further, using ScriptableObject assets for runtime state and messaging. The pattern became widely known from Ryan Hipple's talk at Unite Austin 2017 ([Hipple, 2017](https://legacymicrosites.schellgames.com/blog/game-architecture-with-scriptable-objects)) and is shown in Unity's own e-book on ScriptableObjects ([Unity, 2025](https://unity.com/resources/create-modular-game-architecture-scriptableobjects-unity-6)):

- A **variable asset**, such as an `IntVariable` called *Score*, holds a value that the game writes and the HUD reads. Neither knows about the other; both know the asset.
- An **event channel asset**, such as a `GameEvent` called *Ember Collected*, has `Raise()` and a C# event. Systems that care subscribe to the asset instead of to each other.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;

namespace EmberRun
{
    [CreateAssetMenu(fileName = "GameEvent", menuName = "Ember Run/Game Event")]
    public class GameEvent : ScriptableObject
    {
        public event Action Raised;
        public void Raise() => Raised?.Invoke();
    }
}
```

The benefits are real: scenes can be tested in isolation, and designers can wire systems together by dragging assets. The costs are also real: the flow of control becomes invisible in code ("who raises this?" means searching assets), and runtime values live in assets, which brings back the Play mode trap from Section 11.3 unless you reset them on start. A sensible middle ground is to use ScriptableObjects freely for **configuration**, and to use event channels only for a few genuinely global events, such as *Game Over*, where many unrelated systems need to hear.

### 11.7 Loading data that is not referenced

Unity includes in a build only the assets that something in the included scenes references, directly or indirectly. That keeps builds small, but it means you cannot load an asset by name at run time unless you plan for it.

- **Serialized references** are the default and best option.
- The **Resources** folder: assets in any folder named `Resources` are always included and can be loaded with `Resources.Load<T>("path")`. Simple, but everything in them ships whether used or not, and they slow start-up in large projects. Use sparingly.
- **Addressables** is Unity's package for loading assets by address, asynchronously, from the build or from a server. It suits large games and downloadable content.
- **TextAsset**: a `.json`, `.csv` or `.txt` file in the project imports as a `TextAsset`, whose `text` property you can parse. Designers who prefer spreadsheets can export balance tables as CSV and keep them under version control.

### 11.8 Exercises

1. Move every tuning value from `DronePatrol` and `DroneController` into `DroneConfig`, then create *Drone Normal* and *Drone Fast* assets. Update the Drone Fast prefab variant to use the new asset instead of overrides.
2. Write the `OnValidate` check that warns when `DifficultyConfig.EmberCount` is larger than the arena can fit, using `SpawnPoints.Scatter` from Chapter 6.
3. Demonstrate the Play mode trap: write code that changes a `DroneConfig` value during play, stop, and inspect the asset. Then fix it with `Instantiate`.
4. Add a `Linear` option to `WaveTable` that interpolates drone counts between steps (rounding down). Write checks for times halfway between steps.
5. Design, on paper, an `IntVariable` asset for the score. How would you make sure it is zero at the start of every round in the editor and in builds?
## Chapter 12: Saving and loading

Players expect a game to remember their settings and progress, and they do not forgive losing either. This chapter covers what to save, where Unity lets you put it, how to serialize it, and how to write files so that a crash or a full disk does not destroy a player's save. Ember Run saves volume and control settings, the chosen difficulty, and the best score and time for each difficulty.

### 12.1 Decide what to save

Saving is easiest when you decide early what state matters, and keep that state in plain data objects separate from GameObjects. You cannot save a GameObject directly; you save the facts needed to rebuild it.

Sort what you might save into kinds:

| Kind | Examples | Where |
| --- | --- | --- |
| Settings | Volume, bindings, text size, difficulty | `PlayerPrefs` or a small settings file |
| Progress | Unlocks, best scores, story flags | A save file |
| Session state | Positions of everything mid-level | A save file, only if the game supports saving mid-level |

Ember Run rounds last 90 seconds, so it saves settings and progress but not session state. Many good games make the same choice; saving mid-level multiplies the work, because every object that can change must be able to write and restore itself.

### 12.2 PlayerPrefs for small settings

`PlayerPrefs` stores ints, floats and strings by key. It is the quickest option and suits settings:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public static class SettingsPrefs
{
    private const string MusicKey = "music-volume";
    private const string DifficultyKey = "difficulty";

    public static float MusicVolume
    {
        get => PlayerPrefs.GetFloat(MusicKey, 0.8f);   // second argument: value if the key is missing
        set { PlayerPrefs.SetFloat(MusicKey, Mathf.Clamp01(value)); PlayerPrefs.Save(); }
    }

    public static int Difficulty
    {
        get => PlayerPrefs.GetInt(DifficultyKey, 1);
        set { PlayerPrefs.SetInt(DifficultyKey, value); PlayerPrefs.Save(); }
    }
}
```

Its limits: it stores only those three types, it lives in a platform-specific place (the registry on Windows, a preferences file on macOS, browser storage on the web), and it is not designed for large data. Unity writes it to disk when the application quits normally; calling `PlayerPrefs.Save()` after important changes protects against crashes. Use it for settings, and a real file for progress.

### 12.3 Serializing with JsonUtility

`JsonUtility` converts objects to and from JSON using the same rules as Unity's serializer (Chapter 11): public fields and `[SerializeField]` private fields of serializable types, on classes and structs marked `[Serializable]`.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using System.Collections.Generic;

namespace EmberRun
{
    [Serializable]
    public class DifficultyRecord
    {
        public string difficulty;      // "Easy", "Normal", "Hard"
        public int bestEmbers;
        public float bestTimeLeft;     // seconds left on the clock when the last ember was taken
    }

    [Serializable]
    public class SaveData
    {
        public const int CurrentVersion = 2;

        public int version = CurrentVersion;
        public List<DifficultyRecord> records = new List<DifficultyRecord>();
        public bool tutorialSeen;      // added in version 2
    }
}
```

`JsonUtility.ToJson(data, prettyPrint: true)` turns it into text such as:

```json
{
    "version": 2,
    "records": [
        { "difficulty": "Normal", "bestEmbers": 12, "bestTimeLeft": 21.5 }
    ],
    "tutorialSeen": true
}
```

`JsonUtility.FromJson<SaveData>(json)` reads it back. Its limits follow from Unity's serializer: no dictionaries (use a list of records, as above), no properties, no polymorphism, and the top level must be an object, not a bare array. For more flexible JSON, the **Newtonsoft Json** package (`com.unity.nuget.newtonsoft-json`, installable from the Package Manager by name) handles dictionaries and polymorphism, and is slower.

### 12.4 Where save files go

Write save files to `Application.persistentDataPath`, a per-user, per-game folder that survives updates: under the user's `AppData\LocalLow` on Windows, `~/Library/Application Support` on macOS, the app's private storage on mobile. Never write into the game's install folder, which may be read-only. On the **Web** platform, files written there are kept in the browser's storage, where the player may clear them along with cookies, so keep web saves small and treat them as fragile.

### 12.5 Write files so they survive crashes

The naive save, `File.WriteAllText(path, json)`, has a nasty failure mode. If the game crashes, the device loses power or the disk fills up halfway through the write, the file is left half-written and the player's progress is gone. Three habits prevent this:

1. **Write to a temporary file, then swap it in.** Replacing a file is close to atomic on desktop file systems, so the save on disk is always either the old version or the new one.
2. **Keep the previous version as a backup**, and fall back to it if the main file is damaged.
3. **Detect damage with a checksum** stored alongside the data.

This code is plain .NET file IO, so it runs inside Unity as written and is tested here without it:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.IO;
using System.Text;

public static class SafeFile
{
    // FNV-1a: a fast 32-bit hash. It detects accidental damage; it is not security.
    public static uint Checksum(string text)
    {
        uint hash = 2166136261;
        foreach (byte b in Encoding.UTF8.GetBytes(text)) { hash ^= b; hash *= 16777619; }
        return hash;
    }

    public static void Write(string path, string contents)
    {
        string temp = path + ".tmp";
        File.WriteAllText(temp, $"{Checksum(contents):x8}\n{contents}");
        if (File.Exists(path)) File.Replace(temp, path, path + ".bak");   // old file becomes the backup
        else File.Move(temp, path);
    }

    public static bool TryRead(string path, out string contents, out string source)
    {
        foreach (string candidate in new[] { path, path + ".bak" })
        {
            source = Path.GetFileName(candidate);
            if (!File.Exists(candidate)) continue;
            string raw = File.ReadAllText(candidate);
            int newline = raw.IndexOf('\n');
            if (newline != 8) continue;                                     // header missing or damaged
            string body = raw.Substring(newline + 1);
            if (raw.Substring(0, 8) == $"{Checksum(body):x8}") { contents = body; return true; }
        }
        contents = null; source = null;
        return false;
    }
}

class Program
{
    static void Main()
    {
        string dir = Path.Combine(Path.GetTempPath(), "emberrun-save-demo");
        if (Directory.Exists(dir)) Directory.Delete(dir, recursive: true);
        Directory.CreateDirectory(dir);
        string path = Path.Combine(dir, "save.json");

        SafeFile.Write(path, "{\"version\":2,\"best\":9}");
        SafeFile.Write(path, "{\"version\":2,\"best\":12}");
        SafeFile.TryRead(path, out string data, out string from);
        Console.WriteLine($"{from}: {data}");

        // Simulate a crash mid-write: the main file is truncated.
        string damaged = File.ReadAllText(path);
        File.WriteAllText(path, damaged.Substring(0, damaged.Length - 6));
        SafeFile.TryRead(path, out data, out from);
        Console.WriteLine($"{from}: {data}");

        // Both copies destroyed: the caller must start a fresh save.
        File.WriteAllText(path, "garbage");
        File.WriteAllText(path + ".bak", "garbage");
        Console.WriteLine($"readable: {SafeFile.TryRead(path, out data, out from)}");
    }
}
// Expected output:
// save.json: {"version":2,"best":12}
// save.json.bak: {"version":2,"best":9}
// readable: False
```

When the main file is damaged, the player loses only their most recent change, not everything. That is the difference between a shrug and a one-star review.

### 12.6 Versioning and migration

Your save format will change after release. Version 1 of Ember Run had no `tutorialSeen` flag; version 2 does. Every save file carries a `version` field, and the loader upgrades old saves step by step:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.IO;
using UnityEngine;

namespace EmberRun
{
    public class SaveService
    {
        private readonly string path = Path.Combine(Application.persistentDataPath, "save.json");

        public SaveData Load()
        {
            if (!SafeFile.TryRead(path, out string json, out string source))
                return new SaveData();                       // first run, or both copies lost

            var data = new SaveData();
            JsonUtility.FromJsonOverwrite(json, data);       // fields missing from old files keep defaults
            if (source.EndsWith(".bak"))
                Debug.LogWarning("Main save was damaged; restored the backup.");
            return Migrate(data);
        }

        public void Save(SaveData data)
        {
            data.version = SaveData.CurrentVersion;
            SafeFile.Write(path, JsonUtility.ToJson(data, prettyPrint: true));
        }

        private static SaveData Migrate(SaveData data)
        {
            if (data.version < 2)
            {
                // Players who already have records have obviously played; skip the tutorial for them.
                data.tutorialSeen = data.records.Count > 0;
                data.version = 2;
            }
            // if (data.version < 3) { ... } added when version 3 exists
            return data;
        }
    }
}
```

`FromJsonOverwrite` fills an existing object rather than creating a new one, so any field missing from an old file keeps the default from `new SaveData()`. Each migration step upgrades one version to the next, so a version 1 save loaded by version 5 of the game passes through every step in order. Keep old save files from each released version as test fixtures, and check that they all load.

### 12.7 When to save

- **After meaningful changes**, such as a round ending with a new best score, not every frame.
- **When the application may be killed.** On mobile, the operating system can stop a backgrounded game without warning, and `OnApplicationQuit` may never run. Save in `OnApplicationPause(true)`, which Unity calls when the app goes to the background. On desktop, `OnApplicationFocus(false)` is a good extra moment.
- **Off the main thread, for big saves.** Serializing and writing a large file can cause a visible hitch. `Awaitable.BackgroundThreadAsync()` (Chapter 3) can move the file write to a worker thread; take a snapshot of the data on the main thread first, because Unity APIs, including `JsonUtility` on objects that reference engine types, must not be used from other threads while the game keeps changing the data.

### 12.8 Cheating, cloud saves and privacy

Save files on a player's device can always be edited. A checksum stops accidental damage and casual tinkering, not a determined player, and for a single-player game that is fine: the player is cheating only themselves. Anything that affects other players, such as leaderboards or multiplayer economies, must be validated on a server you control.

Cloud saves let players continue on another device. Platform services such as Steam Cloud can sync files in `persistentDataPath` with configuration only; Unity's **Cloud Save** service stores data through an API. Either way, design for conflicts: two devices may both have newer saves than the cloud.

If you save anything that identifies a person, such as an email address or a player name tied to an account, privacy laws such as the EU's GDPR may apply. The simplest policy for a small game is not to collect personal data at all.

### 12.9 Exercises

1. Add `SettingsPrefs` properties for SFX volume and text size, and load them into the mixer and UI at start-up.
2. Write `RecordFor(string difficulty)` on `SaveData`, returning the record for a difficulty and creating it if missing. Why not use a dictionary in `SaveData` itself?
3. Extend the `SafeFile` test so it also checks what happens when the `.tmp` file is left behind by a crash between writing and replacing. Does the next save still work?
4. Version 3 of Ember Run renames `bestTimeLeft` to `bestClearSeconds` (time taken rather than time left, for a 90-second round). Write the migration step. What information do you need that the old save does not contain?
5. Save the game when the player alt-tabs away on desktop. Which method do you use, and how do you avoid saving twice when the game also quits?
## Chapter 13: 2D and 3D workflows

Unity makes 2D and 3D games with the same engine, editor and C#. What differs is the content pipeline: how art comes in, how it is drawn and lit, and which physics components you use. This chapter covers both, builds a short 2D platformer level to show the 2D side, and finishes Ember Run's 3D presentation with a proper camera, lighting and post-processing.

### 13.1 Choosing 2D or 3D

The Hub's **Universal 2D** and **Universal 3D** templates set up URP for each: the 2D template uses URP's 2D Renderer, with 2D lights and sprite-friendly defaults, and puts the Scene view into 2D mode. You can mix the two later, for example 3D models in a side-scrolling game (often called 2.5D), but the template sets sensible defaults, so pick the one closest to your game.

In 2D, everything happens in the X–Y plane, the camera is usually **orthographic** (no perspective), and the Z axis is mostly used for nothing. Draw order comes from **Sorting Layers** and **Order in Layer**, not from depth.

### 13.2 Sprites

A **sprite** is a 2D image used as a game object's graphic. Importing a PNG into a 2D project makes it a sprite automatically. The import settings that matter:

| Setting | Meaning | Typical value |
| --- | --- | --- |
| **Pixels Per Unit** | How many image pixels make one world unit | Match your art: 16 or 32 for pixel art; 100 is the default |
| **Filter Mode** | How the image is sampled when scaled | *Point (no filter)* for crisp pixel art; *Bilinear* otherwise |
| **Compression** | Texture compression | *None* for pixel art, which compression smears |
| **Sprite Mode** | *Single* image or *Multiple* sprites in one sheet | *Multiple* for sprite sheets, sliced in the **Sprite Editor** |

Choose Pixels Per Unit so that physics sizes are sensible: a character about 1 to 2 units tall. Pack sprites that appear together into a **Sprite Atlas** asset, which combines them into one texture so they can be drawn in fewer draw calls (Chapter 14).

A **Sprite Renderer** component draws a sprite. Its `flipX` property mirrors it, which is how most 2D characters face left and right.

### 13.3 Tilemaps

Levels made of a grid of tiles are built with the **Tilemap** system:

1. **GameObject > 2D Object > Tilemap > Rectangular** creates a **Grid** with a **Tilemap** child.
2. **Window > 2D > Tile Palette** opens the palette. Drag sprites into a new palette to make **Tile** assets.
3. Paint tiles into the Scene view with the brush tools.

For collision, add a **Tilemap Collider 2D** to the tilemap. On its own it creates one collider shape per tile, which is slow and lets characters catch on seams between tiles. Set its **Composite Operation** to *Merge* and add a **Composite Collider 2D** (which adds a static Rigidbody 2D) so neighbouring tiles merge into smooth outlines. Use separate tilemaps for layers that behave differently: solid ground, decoration with no collider, and hazards set as triggers.

### 13.4 2D physics

2D physics uses separate components from 3D, and the two never interact:

| 3D | 2D |
| --- | --- |
| `Rigidbody` | `Rigidbody2D` |
| `BoxCollider`, `SphereCollider`, `CapsuleCollider` | `BoxCollider2D`, `CircleCollider2D`, `CapsuleCollider2D` |
| `OnCollisionEnter(Collision)` | `OnCollisionEnter2D(Collision2D)` |
| `OnTriggerEnter(Collider)` | `OnTriggerEnter2D(Collider2D)` |
| `Physics.Raycast`, `Physics.OverlapSphere` | `Physics2D.Raycast`, `Physics2D.OverlapCircle` |

Forgetting the `2D` suffix on a callback is a classic silent bug: `OnTriggerEnter(Collider)` in a 2D game is never called. A `Rigidbody2D` has a **Body Type** of *Dynamic*, *Kinematic* or *Static*, and a **Gravity Scale**; its velocity is `linearVelocity`, as in 3D.

### 13.5 A platformer that feels fair

Platformer jumping has two famous forgiveness rules. **Coyote time** lets the player jump for a moment after running off a ledge, because they pressed jump when it looked as if they were still on it. A **jump buffer** remembers a press made just before landing. Together they make controls feel responsive rather than strict. **Variable jump height** cuts the jump short when the button is released early. The rules are plain logic:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class JumpRules
{
    public float CoyoteTime = 0.1f;
    public float BufferTime = 0.1f;
    private float lastGroundedAt = float.NegativeInfinity;
    private float lastPressedAt = float.NegativeInfinity;

    public void ReportGrounded(float now) => lastGroundedAt = now;
    public void ReportPressed(float now) => lastPressedAt = now;

    public bool ShouldJump(float now)
    {
        bool recentlyGrounded = now - lastGroundedAt <= CoyoteTime;
        bool recentlyPressed = now - lastPressedAt <= BufferTime;
        if (!recentlyGrounded || !recentlyPressed) return false;
        lastPressedAt = float.NegativeInfinity;     // consume the press
        lastGroundedAt = float.NegativeInfinity;    // and the ground, so one press is one jump
        return true;
    }
}

class Program
{
    static void Main()
    {
        const float dt = 1f / 60f;

        // 1. Pressed 4 frames (0.067 s) after running off a ledge: coyote time allows it.
        var a = new JumpRules();
        a.ReportGrounded(0f);
        a.ReportPressed(4 * dt);
        Console.WriteLine($"late press off a ledge: {a.ShouldJump(4 * dt)}");

        // 2. Pressed 10 frames (0.167 s) after leaving the ledge: too late.
        var b = new JumpRules();
        b.ReportGrounded(0f);
        b.ReportPressed(10 * dt);
        Console.WriteLine($"very late press: {b.ShouldJump(10 * dt)}");

        // 3. Pressed 3 frames before landing: the buffer jumps on the landing frame.
        var c = new JumpRules();
        c.ReportPressed(0f);
        bool jumped = false;
        for (int frame = 1; frame <= 3; frame++) jumped |= c.ShouldJump(frame * dt);   // airborne
        c.ReportGrounded(3 * dt);
        jumped = c.ShouldJump(3 * dt);
        Console.WriteLine($"early press before landing: {jumped}");

        // 4. One press never produces two jumps.
        Console.WriteLine($"second jump from same press: {c.ShouldJump(4 * dt)}");
    }
}
// Expected output:
// late press off a ledge: True
// very late press: False
// early press before landing: True
// second jump from same press: False
```

The controller feeds the rules from input and a ground check:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(Rigidbody2D))]
public class PlatformerController2D : MonoBehaviour
{
    [SerializeField] private float runSpeed = 7f;
    [SerializeField] private float jumpSpeed = 12f;
    [SerializeField, Range(0f, 1f)] private float jumpCutMultiplier = 0.5f;
    [SerializeField] private Vector2 groundCheckSize = new Vector2(0.8f, 0.1f);
    [SerializeField] private Vector2 groundCheckOffset = new Vector2(0f, -0.5f);
    [SerializeField] private LayerMask groundMask;
    [SerializeField] private SpriteRenderer sprite;

    private Rigidbody2D body;
    private InputAction move, jump;
    private readonly JumpRules rules = new JumpRules();
    private bool jumpReleased;

    private void Awake()
    {
        body = GetComponent<Rigidbody2D>();
        move = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        jump = InputSystem.actions.FindAction("Player/Jump", throwIfNotFound: true);
    }

    private void Update()
    {
        if (jump.WasPressedThisFrame()) rules.ReportPressed(Time.time);
        if (jump.WasReleasedThisFrame()) jumpReleased = true;
    }

    private void FixedUpdate()
    {
        Vector2 velocity = body.linearVelocity;
        float x = move.ReadValue<Vector2>().x;
        velocity.x = x * runSpeed;
        if (Mathf.Abs(x) > 0.01f) sprite.flipX = x < 0f;

        Vector2 checkCentre = body.position + groundCheckOffset;
        if (Physics2D.OverlapBox(checkCentre, groundCheckSize, 0f, groundMask) != null)
            rules.ReportGrounded(Time.time);

        if (rules.ShouldJump(Time.time))
            velocity.y = jumpSpeed;

        if (jumpReleased && velocity.y > 0f)
            velocity.y *= jumpCutMultiplier;                 // variable jump height
        jumpReleased = false;

        body.linearVelocity = velocity;
    }

    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.yellow;
        Gizmos.DrawWireCube((Vector2)transform.position + groundCheckOffset, groundCheckSize);
    }
}
```

The jump press is recorded in `Update` and consumed in `FixedUpdate`, the pattern from Chapter 5. Release is recorded the same way. Freeze the Rigidbody 2D's Z rotation so the character does not tip over, and give the ground tilemap its own `Ground` layer for the mask.

**Try it.** Create a Universal 2D project, paint a short level with a gap and a few platforms, and add a square sprite with this controller. Then tune: halve the coyote time, double it, and feel the difference. These numbers are where much of a platformer's feel lives. The game programming fundamentals book discusses "game feel" further.

### 13.6 3D content: models, materials and lighting

In 3D, art arrives as **models**, usually FBX files exported from Blender, Maya or similar. On import, Unity creates a prefab-like model asset with meshes, materials, and animations if present. Check **Scale Factor** so a human comes in about 1.8 units tall, and on the **Rig** tab choose *Humanoid* for characters whose animations should be shareable between models.

**Materials** say how surfaces look by combining a **shader** with textures and values. In URP the standard shader is **Universal Render Pipeline/Lit**, a physically based shader with base colour, metallic, smoothness, normal and emission maps. Ember Run's embers use an emissive material, which glows when post-processing bloom is on.

Lighting has two broad strategies:

- **Real-time lights** update every frame and can move, at a cost that grows with the number of lights and shadows.
- **Baked lighting** precomputes light into lightmaps and light probes in the editor. It looks richer, especially indirect light bouncing between surfaces, and costs almost nothing at run time, but only for objects that do not move. Mark static scenery **Static** (the checkbox at the top right of the Inspector) to include it in baking.

Most games combine them: baked light for the level, a few real-time lights for moving things. URP's **Adaptive Probe Volumes** light moving objects from baked data. Unity 6.7 adds **Surface Cache GI** to URP, its first step towards fully dynamic global illumination ([Unity, 2026a](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)).

**Post-processing** effects such as bloom, colour grading and vignette are added with a **Volume** component holding a **Volume Profile**. Ember Run uses a global volume with bloom, so embers glow against the night arena, and a cool colour grade.

For building levels quickly, the **ProBuilder** package models simple geometry inside the editor, which is ideal for blocking out ("greyboxing") a level before art exists. For outdoor worlds, the **Terrain** system sculpts and paints large landscapes.

### 13.7 Cameras with Cinemachine

Writing a good game camera takes surprising effort: smoothing, framing, avoiding walls, shaking on impact. The **Cinemachine** package does it with components. Cinemachine 3 uses the namespace `Unity.Cinemachine` and a **Cinemachine Camera** component, replacing version 2's "virtual cameras" ([Unity, 2024c](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineUpgradeFrom2.html)). The Main Camera gets a **Cinemachine Brain**, which takes its position from whichever Cinemachine Camera is active.

For Ember Run's high three-quarter view:

1. Install Cinemachine from the Package Manager.
2. **GameObject > Cinemachine > Cinemachine Camera**. This also adds a Brain to the Main Camera.
3. Set its **Tracking Target** to the player.
4. Add a **Cinemachine Follow** component for position, with an offset of about (0, 12, -9) and some damping, and a **Cinemachine Rotation Composer** to keep the player framed.
5. Add a **Cinemachine Impulse Listener** to the camera and an **Impulse Source** to the drone, and call `GenerateImpulse()` on the source when a drone knocks the player back, for a short shake.

The 2D platformer uses the same package: a Cinemachine Camera with a **Position Composer** follows the player with dead zones, and a **Cinemachine Confiner 2D** keeps the view inside the level's bounds.

`PlayerMotor` from Chapter 8 moves relative to `cameraTransform`; point it at the Main Camera, which Cinemachine now moves.

### 13.8 Navigation for 3D characters

When enemies need to walk around obstacles rather than fly straight at the player, use the **AI Navigation** package. Bake a **NavMesh Surface** over the level, put a **NavMesh Agent** on each enemy, and call `agent.SetDestination(target)`. The agent plans a path and steers along it, avoiding other agents. Ember Run's arena is open, so its drones fly directly; the Game AI book explains how pathfinding works and how to build smarter behaviour on top of it.

### 13.9 Exercises

1. Build the 2D level from Section 13.5 with a tilemap and a merged composite collider. Add a hazard tilemap as a trigger that resets the player.
2. Add a **double jump** to `JumpRules`: one extra jump in the air, restored on landing. Write checks for it in the style of the test program.
3. Import a free character model (for example from Unity's Starter Assets) into Ember Run, set it up as Humanoid, and replace the capsule, keeping the capsule collider.
4. Bake lighting for the Ember Run arena with the floor and walls marked Static. Compare frame times before and after in the Stats overlay of the Game view.
5. Add a camera shake with Cinemachine Impulse when the player is knocked back. Where in the code do you call `GenerateImpulse`?
## Chapter 14: Performance and profiling

A game that stutters feels broken, however good its design. Performance work in Unity follows one rule above all: **measure, then change one thing, then measure again**. This chapter explains the frame budget, the tools that show where time goes, and the fixes that matter most often in small and medium games.

### 14.1 The frame budget

To run at a steady frame rate, every frame must finish within a fixed time:

| Target | Budget per frame |
| --- | --- |
| 30 fps | 33.3 ms |
| 60 fps | 16.7 ms |
| 90 fps (common VR minimum) | 11.1 ms |
| 120 fps | 8.3 ms |

The budget covers everything: your scripts, physics, animation, UI, rendering on the CPU and work on the GPU. Smoothness matters more than the average: a game that alternates between 10 ms and 40 ms frames averages 25 ms yet feels far worse than one that holds a steady 33 ms. So look at the worst frames, the **spikes**, not only the average.

Leave headroom. Mobile devices slow down as they heat up ("thermal throttling"), so a phone game that just fits its budget in a short test will drop frames after ten minutes of play. Aim to use about 65 to 70 percent of the budget on mobile.

### 14.2 The profiling tools

| Tool | Opens from | Shows |
| --- | --- | --- |
| **Profiler** | **Window > Analysis > Profiler** | Where CPU time goes each frame, plus GPU, memory, rendering, physics and audio modules |
| **Frame Debugger** | **Window > Analysis > Frame Debugger** | Every draw call that built a frame, in order |
| **Memory Profiler** package | Package Manager | Detailed snapshots of what is using memory |
| **Project Auditor** | **Window > Analysis > Project Auditor** | Static checks for common performance and upgrade problems in code and settings |
| **Stats** overlay | Game view toolbar | A quick summary: frame time, batches, triangles |

In the Profiler's CPU module, select a slow frame and switch the lower pane to **Hierarchy** view, sorted by **Total ms**, to see which calls cost most. The **Timeline** view shows the same frame laid out over time across threads, which reveals waits between the main thread and the render thread. **Deep Profile** instruments every method call, which gives detail at the price of slowing everything down and distorting timings; use it only to narrow down a problem you have already found.

**Profile builds, not just the editor.** The editor itself takes time every frame and runs your code differently. For real numbers, make a **Development Build** with **Autoconnect Profiler** ticked in the Build Profile (Chapter 15), run it on the target device, and the Profiler connects to it. For mobile and web games this is the only measurement that counts.

### 14.3 Marking your own code

The Profiler shows Unity's own work and your event functions. To see inside your methods, add markers:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using Unity.Profiling;
using UnityEngine;

namespace EmberRun
{
    public class DroneSwarm : MonoBehaviour
    {
        private static readonly ProfilerMarker ThinkMarker = new ProfilerMarker("EmberRun.DroneSwarm.Think");

        [SerializeField] private DroneController[] drones;
        [SerializeField] private Transform player;

        private void FixedUpdate()   // drones move kinematic Rigidbodies, so they think on physics steps
        {
            using (ThinkMarker.Auto())
            {
                Vector3 target = player.position;
                for (int i = 0; i < drones.Length; i++)
                    drones[i].Think(target, Time.fixedDeltaTime);
            }
        }
    }
}
```

`ProfilerMarker` (namespace `Unity.Profiling`) costs almost nothing when the Profiler is not recording, and in release builds its calls are compiled away. This example also shows a common optimisation for large numbers of objects: one manager calls a plain method on each object, instead of every object having its own `Update` or `FixedUpdate`. Unity's per-object event calls carry overhead that becomes noticeable in the thousands; for a dozen drones it does not matter, which is why you measure before restructuring.

### 14.4 Garbage and the collector

C# frees memory automatically with a **garbage collector** (GC). When your code allocates objects on the managed heap, the GC eventually has to find and reclaim the ones no longer used. Unity's GC is **incremental** by default, spreading that work across frames, but heavy allocation every frame still means GC work every frame and occasional spikes. In games the goal is simple: **in code that runs every frame, allocate nothing**.

Common hidden allocations:

| Allocates every call | Allocation-free alternative |
| --- | --- |
| String concatenation and interpolation for display | Rebuild text only when the value changes (Chapter 9) |
| LINQ queries | Plain `for` loops |
| `new List<T>()` or arrays in `Update` | Create once and `Clear()` or reuse |
| Lambdas that capture variables | Cache the delegate in a field |
| `Physics.OverlapSphere`, `RaycastAll` | The `NonAlloc` versions with a reused array |
| `GetComponents<T>()` returning an array | The overload that fills a `List<T>` you pass |
| `foreach` over some non-generic collections; boxing a struct to `object` | `for` loops; generic collections |
| `Instantiate` and `Destroy` in bursts | Object pooling |

The Profiler's **GC Alloc** column shows bytes allocated per call. This plain C# program shows the effect of the first fix on the right, measuring allocations with a .NET API (`GC.GetAllocatedBytesForCurrentThread`, which is not in Unity's .NET Standard 2.1 profile; in Unity, read the Profiler instead):

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

class Program
{
    static string label = "";
    static int lastScore = -1;

    static void NaiveHud(int score) => label = $"Score: {score}";      // new string every frame

    static void CachedHud(int score)
    {
        if (score == lastScore) return;                                 // only when it changes
        lastScore = score;
        label = $"Score: {score}";
    }

    static long Measure(Action<int> hud)
    {
        hud(0);                                                          // warm up
        long before = GC.GetAllocatedBytesForCurrentThread();
        for (int frame = 0; frame < 6000; frame++)                       // 100 s at 60 fps
            hud(frame / 300);                                            // score changes every 5 s
        return GC.GetAllocatedBytesForCurrentThread() - before;
    }

    static void Main()
    {
        long naive = Measure(NaiveHud);
        long cached = Measure(CachedHud);
        Console.WriteLine($"naive allocates more than 100 KB: {naive > 100_000}");
        Console.WriteLine($"cached allocates under 5 KB: {cached < 5_000}");
        Console.WriteLine($"label: {label}");
    }
}
// Expected output:
// naive allocates more than 100 KB: True
// cached allocates under 5 KB: True
// label: Score: 19
```

The naive version builds 6,000 strings, about 180 kilobytes of garbage over 100 seconds; the cached one builds 20.

### 14.5 Object pooling

Instantiating and destroying objects is expensive: `Instantiate` copies a whole object tree and runs its `Awake` and `OnEnable`, and destroyed objects become garbage. Projectiles, hit effects, floating score text and enemies that spawn in waves are better **pooled**: deactivate an object instead of destroying it, and reactivate it the next time one is needed.

The idea in plain C#, with statistics to show what it saves:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public class SimplePool<T> where T : class
{
    private readonly Stack<T> inactive = new Stack<T>();
    private readonly Func<T> create;
    public int Created { get; private set; }
    public int ActiveCount { get; private set; }

    public SimplePool(Func<T> create) { this.create = create; }

    public T Get()
    {
        ActiveCount++;
        if (inactive.Count > 0) return inactive.Pop();
        Created++;
        return create();
    }

    public void Release(T item)
    {
        ActiveCount--;
        inactive.Push(item);
    }
}

class Spark { public float Life; }

class Program
{
    static void Main()
    {
        var pool = new SimplePool<Spark>(() => new Spark());
        var live = new List<Spark>();
        int spawned = 0;

        for (int frame = 0; frame < 600; frame++)
        {
            if (frame % 6 == 0)                       // a burst of 3 sparks ten times a second
                for (int i = 0; i < 3; i++) { var s = pool.Get(); s.Life = 0.4f; live.Add(s); spawned++; }

            for (int i = live.Count - 1; i >= 0; i--) // sparks fade out after 0.4 s
            {
                live[i].Life -= 1f / 60f;
                if (live[i].Life <= 0f) { pool.Release(live[i]); live.RemoveAt(i); }
            }
        }
        Console.WriteLine($"spawned {spawned}, created {pool.Created}, active now {pool.ActiveCount}");
    }
}
// Expected output:
// spawned 300, created 12, active now 9
```

Three hundred sparks were shown, but only twelve objects were ever created: the most that were alive at once. Unity ships a production version in `UnityEngine.Pool`:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.Pool;

namespace EmberRun
{
    public class SparkSpawner : MonoBehaviour
    {
        [SerializeField] private ParticleSystem sparkPrefab;
        private ObjectPool<ParticleSystem> pool;

        private void Awake()
        {
            pool = new ObjectPool<ParticleSystem>(
                createFunc: () => Instantiate(sparkPrefab, transform),
                actionOnGet: p => p.gameObject.SetActive(true),
                actionOnRelease: p => p.gameObject.SetActive(false),
                actionOnDestroy: p => Destroy(p.gameObject),
                collectionCheck: true,      // editor check against releasing the same object twice
                defaultCapacity: 16,
                maxSize: 64);
        }

        public void BurstAt(Vector3 position)
        {
            ParticleSystem sparks = pool.Get();
            sparks.transform.position = position;
            sparks.Play();
            ReleaseWhenDone(sparks);
        }

        private async void ReleaseWhenDone(ParticleSystem sparks)
        {
            try
            {
                await Awaitable.WaitForSecondsAsync(sparks.main.duration, destroyCancellationToken);
                pool.Release(sparks);
            }
            catch (System.OperationCanceledException) { }
        }
    }
}
```

The pool's lambdas are created once, in `Awake`, so they do not allocate per spawn. Pooled objects must be reset when reused: anything a previous use changed, such as health, velocity or a running coroutine, must be restored in `actionOnGet` or by the object's own `OnEnable`.

### 14.6 Rendering costs

On the rendering side, the usual suspects:

- **Draw calls and batches.** Each draw call costs CPU time to prepare. URP's **SRP Batcher**, on by default, makes draws that share a shader much cheaper. Share materials and shaders where you can, and use Sprite Atlases in 2D. Unity 6's **GPU Resident Drawer** can draw many copies of the same mesh with very little CPU work; it is a setting on the URP asset.
- **Overdraw.** Drawing the same pixel many times, typically with stacked transparent particles or full-screen UI, costs GPU time, especially on mobile. The Scene view's *Overdraw* draw mode shows it.
- **Shadows.** Real-time shadows redraw the scene from each shadow-casting light. Limit shadow-casting lights and shadow distance; bake shadows for static scenery.
- **Textures.** Use the smallest size that looks right, with compression appropriate to the platform, and enable mipmaps for 3D textures. Textures are usually most of a game's memory.
- **Geometry.** Use **LOD Groups** to swap distant models for simpler ones, and **occlusion culling** in enclosed levels so hidden objects are not drawn.

The Frame Debugger shows exactly what each frame draws and why batches break.

### 14.7 Frame rate settings

By default, Unity on desktop runs as fast as it can or synchronises with the display (**VSync**), depending on quality settings. On mobile it defaults to 30 fps to save battery. Set your target explicitly:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public static class FrameRateSetup
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void Apply()
    {
#if UNITY_ANDROID || UNITY_IOS
        Application.targetFrameRate = 60;   // ask for 60 on phones; the default is 30
#else
        QualitySettings.vSyncCount = 1;     // match the monitor's refresh rate
#endif
    }
}
```

When `vSyncCount` is above zero, `targetFrameRate` is ignored on most platforms; vertical sync wins. On the web, the browser controls frame timing.

### 14.8 When you need much more speed

Some games need thousands of active entities. Unity offers three technologies for that, usually adopted together:

- The **C# Job System** runs work on all CPU cores safely, with automatic checks against data races.
- The **Burst** compiler turns a subset of C# into highly optimised native code, often many times faster for maths-heavy loops.
- **Entities** (ECS, the Entity Component System) stores game objects as tightly packed data designed for jobs and Burst.

They demand a different, data-oriented style, and most small games never need them. Profile first; reach for them when the Profiler shows that ordinary scripts cannot fit the budget. The data structures and algorithms book's chapters on memory layout and complexity explain why data-oriented code is fast.

### 14.9 Exercises

1. Profile Ember Run in a Development Build. Record the three most expensive items on the main thread in a typical frame and in the worst frame.
2. Find and remove every per-frame allocation in your Ember Run scripts, using the Profiler's GC Alloc column. Which was the largest?
3. In `SimplePool`, what happens if code releases the same spark twice? Add a check that catches it, and explain why `ObjectPool`'s `collectionCheck` is editor-only by default.
4. Change the spark test so bursts are random (between 0 and 6 sparks). How does `Created` relate to the peak number alive?
5. Spawn 2,000 embers with individual `Update` methods for their bobbing, profile, then move the bobbing into one manager. Measure both. Was the change worth it at 2,000? At 50?
## Chapter 15: Building and publishing a complete small game

A game that only runs in your editor is a prototype. This chapter finishes Ember Run: it adds the round rules that tie the systems together, the pause and end screens, and the save hooks, then builds the game for desktop and the web and publishes it on itch.io. It ends with what changes when you aim for Steam or mobile stores.

### 15.1 The round rules

Every system so far, from movement and drones to the HUD and saving, needs someone to say when a round starts, when it ends, and how. That is the job of a small rules object. As with the drone brain and the dash gate, keeping it in plain C# lets you test the whole game's logic in milliseconds:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public enum RoundState { Ready, Playing, Paused, Won, Lost }

public class RoundRules
{
    public RoundState State { get; private set; } = RoundState.Ready;
    public float TimeLeft { get; private set; }
    public int Embers { get; private set; }
    public int EmbersNeeded { get; }
    public int Lives { get; private set; }

    public event Action<RoundState> StateChanged;

    public RoundRules(float seconds, int embersNeeded, int lives)
    {
        TimeLeft = seconds; EmbersNeeded = embersNeeded; Lives = lives;
    }

    public void Start() { if (State == RoundState.Ready) Set(RoundState.Playing); }

    public void TogglePause()
    {
        if (State == RoundState.Playing) Set(RoundState.Paused);
        else if (State == RoundState.Paused) Set(RoundState.Playing);
    }

    public void Tick(float dt)
    {
        if (State != RoundState.Playing) return;
        TimeLeft = Math.Max(0f, TimeLeft - dt);
        if (TimeLeft == 0f) Set(RoundState.Lost);
    }

    public void CollectEmber()
    {
        if (State != RoundState.Playing) return;
        Embers++;
        if (Embers >= EmbersNeeded) Set(RoundState.Won);
    }

    public void LoseLife()
    {
        if (State != RoundState.Playing) return;
        Lives--;
        if (Lives <= 0) Set(RoundState.Lost);
    }

    private void Set(RoundState next)
    {
        State = next;
        StateChanged?.Invoke(next);
    }
}

class Program
{
    static void Main()
    {
        var round = new RoundRules(seconds: 90f, embersNeeded: 3, lives: 2);
        round.StateChanged += s => Console.WriteLine($"-> {s} (time {round.TimeLeft:0.0}, embers {round.Embers}, lives {round.Lives})");

        round.CollectEmber();                 // ignored: not started
        round.Start();
        for (int i = 0; i < 600; i++) round.Tick(1f / 60f);   // 10 seconds
        round.CollectEmber();
        round.TogglePause();
        round.Tick(5f);                       // paused: the clock does not move
        round.CollectEmber();                 // paused: ignored
        round.TogglePause();
        round.LoseLife();
        round.CollectEmber();
        round.CollectEmber();                 // third ember wins
        round.LoseLife();                     // after the round ends: ignored

        var timeout = new RoundRules(seconds: 1f, embersNeeded: 3, lives: 2);
        timeout.Start();
        timeout.Tick(0.6f); timeout.Tick(0.6f);
        Console.WriteLine($"timeout: {timeout.State}, time left {timeout.TimeLeft}");
    }
}
// Expected output:
// -> Playing (time 90.0, embers 0, lives 2)
// -> Paused (time 80.0, embers 1, lives 2)
// -> Playing (time 80.0, embers 1, lives 2)
// -> Won (time 80.0, embers 3, lives 1)
// timeout: Lost, time left 0
```

Each method ignores calls in the wrong state, which makes the rules robust to the messy order in which game events really arrive: an ember collected on the same frame the timer ran out, a life lost after winning. Writing these cases down as a test catches the bugs that otherwise appear only in playtesting.

### 15.2 The game controller

The controller is the one component that knows about everything. It creates the rules from the chosen difficulty, connects events between systems, and translates rule states into Unity actions: time scale, input maps, screens and saving.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

namespace EmberRun
{
    public class GameController : MonoBehaviour
    {
        [SerializeField] private DifficultyConfig difficulty;
        [SerializeField] private EmberSpawner spawner;
        [SerializeField] private PlayerInputReader input;
        [SerializeField] private HudView hud;
        [SerializeField] private EndScreenView endScreen;
        [SerializeField] private PauseMenuView pauseMenu;
        [SerializeField, Min(1)] private int lives = 3;

        private RoundRules rules;
        private SaveService saves;
        private SaveData save;

        private void Awake()
        {
            saves = new SaveService();
            save = saves.Load();
            rules = new RoundRules(difficulty.RoundSeconds, difficulty.EmberCount, lives);
        }

        private void OnEnable()
        {
            rules.StateChanged += OnStateChanged;
            input.PausePressed += rules.TogglePause;
        }

        private void OnDisable()
        {
            rules.StateChanged -= OnStateChanged;
            input.PausePressed -= rules.TogglePause;
            Time.timeScale = 1f;                      // never leave the game paused behind us
        }

        private void Start()
        {
            spawner.SpawnAll();
            foreach (Ember ember in spawner.Spawned)
                ember.Collected += OnEmberCollected;
            hud.ShowEmbers(0, rules.EmbersNeeded);
            hud.ShowLives(rules.Lives);
            rules.Start();
        }

        private void Update()
        {
            rules.Tick(Time.deltaTime);
            hud.ShowTime(rules.TimeLeft);
        }

        public void OnPlayerFellOff()                 // called by the KillZone (Chapter 8 exercise)
        {
            rules.LoseLife();
            hud.ShowLives(rules.Lives);
        }

        private void OnEmberCollected(Ember ember)
        {
            rules.CollectEmber();
            hud.ShowEmbers(rules.Embers, rules.EmbersNeeded);
        }

        private void OnStateChanged(RoundState state)
        {
            bool paused = state == RoundState.Paused;
            Time.timeScale = paused ? 0f : 1f;
            pauseMenu.SetVisible(paused);

            if (state == RoundState.Won || state == RoundState.Lost)
            {
                Time.timeScale = 0f;
                InputSystem.actions.FindActionMap("Player").Disable();
                bool newBest = RecordResult(state == RoundState.Won);
                endScreen.Show(state == RoundState.Won, rules.Embers, rules.TimeLeft, newBest);
            }
        }

        private bool RecordResult(bool won)
        {
            DifficultyRecord record = save.RecordFor(difficulty.name);   // Chapter 12, exercise 2
            bool better = rules.Embers > record.bestEmbers ||
                          (won && rules.Embers == record.bestEmbers && rules.TimeLeft > record.bestTimeLeft);
            if (better)
            {
                record.bestEmbers = rules.Embers;
                record.bestTimeLeft = won ? rules.TimeLeft : 0f;
                saves.Save(save);
            }
            return better;
        }
    }
}
```

`EndScreenView` and `PauseMenuView` follow the `MainMenuView` pattern from Chapter 9; their *Restart* buttons reload the Game scene, and *Main menu* loads MainMenu. When the scene reloads, `OnDisable` restores `Time.timeScale` and the new scene's controller re-enables the *Player* map in its own start-up, which the exercises ask you to add. Forgetting to restore global state such as time scale and input maps when leaving a scene is one of the most common shipping bugs in Unity games.

### 15.3 Finishing: the last ten percent

Before building, play the whole game as a stranger would, from launch to quit, and fix what you find. A checklist for Ember Run, and most small games:

- [ ] The game starts in the main menu, and every menu works with mouse, keyboard and gamepad.
- [ ] Settings (volume, text size, difficulty, bindings) apply immediately and persist after quitting.
- [ ] Pausing stops everything that should stop; unpausing resumes it.
- [ ] Every way a round can end (win, timeout, last life) shows the end screen, and *Restart* produces a clean round.
- [ ] No errors or warnings appear in the Console during a full session.
- [ ] The game looks right at 16:9, 16:10, 21:9 and in a small window.
- [ ] Quitting from the menu works on every platform you ship.
- [ ] Credits list every asset you did not make, with its licence.

Then have three people who have never seen the game play it while you watch silently. Note where they hesitate; that is your to-do list.

### 15.4 Player settings

Open **Edit > Project Settings > Player** and set, at least:

| Setting | Why |
| --- | --- |
| **Company Name**, **Product Name** | Used for the window title and the save folder path under `persistentDataPath`. Changing them after release moves players' saves |
| **Version** | Shown to players and stored with saves; bump it for every release |
| **Default Icon** | The application icon |
| **Resolution and Presentation** | Fullscreen mode and default window size for desktop |
| **Splash Image** | Your own logo; on Personal with Unity 6 the Unity logo is optional (Chapter 1) |
| **Scripting Backend** | *Mono* builds faster; *IL2CPP* runs faster and is required on some platforms |

Set the company and product names before your first public build, precisely because they decide where saves live.

### 15.5 Build Profiles

Builds are configured in **File > Build Profiles** ([Unity, 2026g](https://docs.unity.com/en-us/engine/6000.7/manual/building-and-publishing/build-settings/build-profiles-reference)). The window lists platforms on the left. Each platform has settings, and you can create several **build profiles** per platform, for example *Windows Demo* and *Windows Release*, each with its own scene list and settings overrides.

1. Select **Windows** (or **macOS**, **Linux**) and make it the active platform. Switching platform re-imports assets for that platform, which can take a while in large projects.
2. Check the scene list: MainMenu first, then Game.
3. For a test build, tick **Development Build** and **Autoconnect Profiler** (Chapter 14). For a release, untick both.
4. Click **Build**, choose an empty folder, and wait.

A desktop build is a folder: the executable plus a `_Data` folder (and on Windows a `UnityPlayer.dll` and others). Ship the whole folder, usually as a zip. **Build and Run** builds and launches in one step.

### 15.6 Web builds

A Web build runs in browsers via WebAssembly, which makes it the easiest way to let people try your game: no download, no installer. Select **Web** in Build Profiles and note:

- **Compression.** Builds are compressed with Brotli (smallest) or Gzip. Servers must send the matching `Content-Encoding` header, or the browser fails to load the game. itch.io and most game portals handle this for you; on your own server, either configure the headers or tick **Decompression Fallback** in Player settings, which works anywhere at the cost of slower loading.
- **Size and memory.** Players download the whole build before playing. Keep it small: compress textures, strip unused packages, and check the build report (Chapter 14's habits pay off here).
- **Input and audio.** Browsers block audio until the player interacts with the page, and the Escape key leaves fullscreen rather than reaching your game. Bind *Pause* to another key as well, such as P, for web players.
- **Quitting.** There is nothing to quit to; hide the *Quit* button with `#if !UNITY_WEBGL` or check `Application.platform` at run time.
- **Saves** live in browser storage and are fragile (Chapter 12).

You cannot open a Web build by double-clicking its `index.html`; browsers block the files from loading. Use **Build and Run**, which serves it locally, or upload it.

### 15.7 Publishing on itch.io

[itch.io](https://itch.io) is an open marketplace where anyone can publish a game for free, set a price or "pay what you want", and keep most of the revenue. It is the usual first home for small and jam games.

1. Create an account, then **Upload new project**. Set the kind of project to *HTML* for a web build or *Downloadable* for desktop builds.
2. For the web version, zip the Web build folder so that `index.html` is at the top level of the zip, upload it, and tick **This file will be played in the browser**. Set the embed size to match your game's resolution.
3. For desktop versions, zip each build folder and upload them, tagging each with its platform.
4. Write the page: a short description, at least three screenshots, a GIF of play, the controls, and credits.
5. Save as a draft, check it from another browser where you are not logged in, then make it public.

For repeated uploads, itch.io's command-line tool **butler** uploads only what changed. Its basic form is `butler push directory user/game:channel`, where the channel name (such as `windows` or `html5`) tells itch.io the platform ([itch.io, n.d.](https://itch.io/docs/butler/pushing.html)):

```bash
butler push Builds/Windows yourname/ember-run:windows --userversion 1.0.1
butler push Builds/Web yourname/ember-run:html5 --userversion 1.0.1
```

### 15.8 Steam, consoles and mobile

**Steam.** Join the Steamworks partner programme and pay the Steam Direct fee of $100 USD per game, which is recouped once the game earns $1,000 USD in adjusted gross revenue ([Valve, n.d.](https://partner.steamgames.com/doc/gettingstarted/appfee)). Build with your usual desktop profiles; the Steamworks SDK, used through a community wrapper such as Steamworks.NET or Facepunch.Steamworks, adds achievements, cloud saves and overlays. Plan the store page weeks ahead, because wishlists before launch drive visibility.

**Consoles** need Unity Pro or above (Chapter 1), a developer agreement with the console maker, development kits and certification. Treat it as a project of its own after a PC release.

**Mobile.** Add the Android or iOS module, switch platform, and design for touch from the start, using the Input System's touch support or on-screen controls. Building for iOS requires a Mac with Xcode. Both stores require developer accounts, privacy information and age ratings, and review your app before release.

Whatever the store, respect asset licences. Asset Store items may be used in your games but not redistributed as assets; free assets from other sites carry their own licences, some requiring credit and some forbidding commercial use. Keep a list of every third-party asset and its licence as you go, not at the end.

### 15.9 After release

- **Version everything.** Bump the version for each upload, tag the commit in Git (the Git and developer tools book covers tags), and keep the build. When a player reports a bug in 1.0.1, you need to be able to reproduce 1.0.1.
- **Collect crashes.** Unity's diagnostics services, or the platform's own crash reporting, show you exceptions from players' machines. Exceptions logged in a build also appear in the player log file, whose location for each platform is listed in the Unity Manual's log files page.
- **Patch carefully.** Test that old saves load in the new version (Chapter 12).
- **Scope the next one.** Every finished game teaches more than three abandoned ones. Ember Run took fifteen chapters; your next small game should be similar in size, with one new idea.

### 15.10 Exercises

1. Write `EndScreenView` and `PauseMenuView` in the style of Chapter 9, and make the Game scene re-enable the *Player* action map when it starts.
2. Add a three-second "Ready" countdown before `rules.Start()`. Should the countdown use scaled or unscaled time, and why?
3. Extend the `RoundRules` test with a case where the last ember is collected on the same frame the timer reaches zero. Which should win, and how do you make the code do that deliberately rather than by accident?
4. Build Ember Run for your desktop and for the Web. Compare the sizes. Which three assets contribute most to each? (The editor log, opened from the Console menu, lists asset sizes after a build.)
5. Publish Ember Run on itch.io as a draft, test the web version in two browsers, and ask a friend to play it. Write down three changes you would make for version 1.1.
## Appendix A: Solutions to the exercises

Exercises that ask you to do something in the editor have notes on what to look for rather than a single answer. Where a solution is code that can run without Unity, it is a tested plain C# listing; several solutions share one listing to save space.

### Chapter 1

1. Use the Hub's **Installs** tab, choose the newest 6.7 LTS release, and tick **Web Build Support** in the modules list. Create the project from **Universal 3D**.
2. The script is a class; each cube has its own instance of it, a separate object with its own copy of every serialized field. The Inspector edits the instance, not the class.
3. Store the starting height, then offset it with a sine wave. A period of two seconds means the angle must advance by 2π every 2 seconds, so multiply `Time.time` by π. An amplitude of 0.25 gives a total movement of 0.5 units.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class SpinAndBob : MonoBehaviour
{
    [SerializeField] private float degreesPerSecond = 90f;
    private float startY;

    private void Start() => startY = transform.position.y;

    private void Update()
    {
        transform.Rotate(0f, degreesPerSecond * Time.deltaTime, 0f);
        Vector3 p = transform.position;
        p.y = startY + 0.25f * Mathf.Sin(Time.time * Mathf.PI);
        transform.position = p;
    }
}
```

4. Revenue of $240,000 is over the $200,000 line, so they need **Pro**: two seats at $2,310 a year cost $4,620 a year on annual billing, or $5,040 at $210 a month each (prices as read on 21 December 2026).
5. Leave out `Library/`, `Temp/`, `Logs/`, `UserSettings/`, `obj/` and build output folders. Unity regenerates them, they are large, and some are specific to one machine or user. Commit `Assets/`, `Packages/` and `ProjectSettings/`, including every `.meta` file, which stores the asset's identity.

### Chapter 2

1. `a / b` is integer division and gives 3 before it is converted to `float`, so `c` is 3; casting first gives 3.5. The program prints `3 3.5`.
2. and 4. See the listing below. The shield absorbs damage first; fire skips it.
3. Return the whole amount as "did not fit", which keeps the method's meaning consistent: the return value is always what the caller must deal with. Check the slot limit only when the item is new: `if (!counts.ContainsKey(item) && counts.Count >= maxKinds) return amount;`.
5. `?.` does not use Unity's overloaded null check, so if the Rigidbody has been destroyed, `?.` sees a non-null C# wrapper and calls `AddForce`, which throws `MissingReferenceException`. Use Unity's comparison: `var rb = GetComponent<Rigidbody>(); if (rb != null) rb.AddForce(Vector3.up);`, or `if (TryGetComponent(out Rigidbody rb))`.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class ShieldedHealth
{
    public int Current { get; private set; }
    public int Shield { get; private set; }
    public ShieldedHealth(int health, int shield) { Current = health; Shield = shield; }

    public void TakeDamage(int amount, bool fire)
    {
        if (!fire)
        {
            int absorbed = Math.Min(Shield, amount);
            Shield -= absorbed;
            amount -= absorbed;
        }
        Current = Math.Max(0, Current - amount);
    }
}

public class RingBuffer<T>
{
    private readonly T[] items;
    private int next;
    public int Count { get; private set; }
    public RingBuffer(int capacity) { items = new T[capacity]; }

    public void Push(T item)
    {
        items[next] = item;
        next = (next + 1) % items.Length;
        if (Count < items.Length) Count++;
    }

    // buffer[0] is the most recent item.
    public T this[int age]
    {
        get
        {
            if (age < 0 || age >= Count) throw new ArgumentOutOfRangeException(nameof(age));
            int index = (next - 1 - age + items.Length * 2) % items.Length;
            return items[index];
        }
    }
}

class Program
{
    static void Check(bool ok, string what) => Console.WriteLine($"{(ok ? "ok  " : "FAIL")} {what}");

    static void Main()
    {
        int a = 7; int b = 2; float c = a / b; float d = (float)a / b;
        Console.WriteLine($"{c} {d}");

        var h = new ShieldedHealth(100, 30);
        h.TakeDamage(20, fire: false);
        Check(h.Shield == 10 && h.Current == 100, "shield absorbs physical damage");
        h.TakeDamage(25, fire: false);
        Check(h.Shield == 0 && h.Current == 85, "overflow goes to health");
        var f = new ShieldedHealth(100, 30);
        f.TakeDamage(20, fire: true);
        Check(f.Shield == 30 && f.Current == 80, "fire ignores the shield");

        var ring = new RingBuffer<string>(3);
        foreach (string s in new[] { "a", "b", "c", "d" }) ring.Push(s);
        Check(ring.Count == 3 && ring[0] == "d" && ring[2] == "b", "ring keeps the newest three");
    }
}
// Expected output:
// 3 3.5
// ok   shield absorbs physical damage
// ok   overflow goes to health
// ok   fire ignores the shield
// ok   ring keeps the newest three
```

### Chapter 3

1. and 3. See the listing below. For exercise 3, each running routine keeps a **stack** of iterators. When the top iterator yields another `IEnumerator`, push it; when an iterator finishes, pop it and continue with the one below.
2. In plain C#, the event holds a reference to the `HealthBar`, so the garbage collector cannot reclaim it and `Show` keeps being called: a memory leak and wasted work, but no crash. In Unity, `Show` would still run on the destroyed MonoBehaviour. Plain fields would still work, hiding the bug, but the first access to a Unity member such as `transform` or `gameObject` would throw `MissingReferenceException`.
4. Use a `for` loop of `await Awaitable.WaitForSecondsAsync(0.2f, destroyCancellationToken)` calls inside the same `try`/`catch (OperationCanceledException)` as the main wait. To support restarting, keep a `CancellationTokenSource` field, cancel the previous one at the start of `ActivateAsync`, and link a new one to `destroyCancellationToken` with `CancellationTokenSource.CreateLinkedTokenSource`.
5. Add `Returning` with a timer. *Chase* goes to *Returning* (not *Patrol*) when the player is beyond the lose range. *Returning* counts down two seconds, then goes to *Patrol*; it goes back to *Chase* if the player comes within sight range. *Stunned* exits as before. Draw it as four boxes with labelled arrows; every arrow should be a condition you can test.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections;
using System.Collections.Generic;

public class Timer
{
    public event Action Finished;
    private float left;
    private bool running;

    public void Start(float seconds) { left = seconds; running = true; }

    public void Tick(float dt)
    {
        if (!running) return;
        left -= dt;
        if (left <= 0f) { running = false; Finished?.Invoke(); }
    }
}

public class NestingScheduler
{
    private readonly List<Stack<IEnumerator>> routines = new List<Stack<IEnumerator>>();

    public void Start(IEnumerator routine)
    {
        var stack = new Stack<IEnumerator>();
        stack.Push(routine);
        routines.Add(stack);
    }

    public void Tick()
    {
        for (int i = routines.Count - 1; i >= 0; i--)
        {
            var stack = routines[i];
            while (stack.Count > 0)
            {
                IEnumerator top = stack.Peek();
                if (!top.MoveNext()) { stack.Pop(); continue; }        // finished: resume the caller
                if (top.Current is IEnumerator inner) { stack.Push(inner); continue; }
                break;                                                 // yielded null: wait a frame
            }
            if (stack.Count == 0) routines.RemoveAt(i);
        }
    }
}

class Program
{
    static IEnumerator Inner()
    {
        Console.WriteLine("  inner step 1");
        yield return null;
        Console.WriteLine("  inner step 2");
    }

    static IEnumerator Outer()
    {
        Console.WriteLine("outer before");
        yield return Inner();
        Console.WriteLine("outer after");
    }

    static void Main()
    {
        var timer = new Timer();
        int fired = 0;
        timer.Finished += () => fired++;
        timer.Start(0.5f);
        for (int i = 0; i < 60; i++) timer.Tick(1f / 60f);
        Console.WriteLine($"timer fired {fired} time(s)");

        var s = new NestingScheduler();
        s.Start(Outer());
        for (int frame = 1; frame <= 3; frame++) { Console.WriteLine($"frame {frame}"); s.Tick(); }
    }
}
// Expected output:
// timer fired 1 time(s)
// frame 1
// outer before
//   inner step 1
// frame 2
//   inner step 2
// outer after
// frame 3
```

### Chapter 4

1. The eye's **local** position stays at (0, 0, 0.5) because it is relative to the drone. Its **world** position changes as the drone rotates. The Inspector shows local values; read `transform.position` in code, or use the Inspector's Debug mode, to see world values.
2. Add `[SerializeField] private bool pingPong;` and an `int direction = 1;`. On arrival: if looping, `next = (next + 1) % waypoints.Length;` if ping-ponging, reverse `direction` when `next + direction` would leave the array, then `next += direction`.
3. Read the start in `Start` and compute `startPosition + Vector3.up * offset` each frame. Adding an offset to the current position each frame accumulates: the object drifts, and the bob grows or wanders with frame rate.
4. (a) A serialized field set in the Inspector: explicit and free, best for drones placed in the scene. (b) A spawner passing the player to each drone through an `Init(Transform player)` method: best for spawned drones. (c) `GameObject.FindWithTag("Player")` in `Start`: works but depends on a tag and searches the scene. Prefer (a) for placed objects and (b) for spawned ones.
5. Two hundred scene-wide searches every frame waste time for an answer that never changes. Give each ember a reference when it is spawned, or better, have embers raise a `Collected` event (as in Chapter 8) that the score manager subscribes to, so embers do not need to know about the manager at all.

### Chapter 5

1. You should see `Awake`, `OnEnable` and `Start` once, then repeating `FixedUpdate` (sometimes zero, sometimes several per frame), `Update` and `LateUpdate`. Disabling the component calls `OnDisable`; re-enabling calls `OnEnable` but not `Start` again. Deactivating and reactivating the object does the same. Stopping Play mode calls `OnApplicationQuit`, then `OnDisable` and `OnDestroy`.
2. Each 0.25 s frame is capped at 0.1 s, so every frame runs exactly five fixed steps and game time advances 0.1 s per frame. The game loses 0.15 s per frame and runs at 40 percent of real speed: it goes into slow motion rather than trying to catch up.
3. The order of `Update` between objects is not guaranteed, so sometimes the camera updates before the player and frames the player's old position. Move the camera in `LateUpdate`, which runs after every `Update`, or let Cinemachine handle it.
4. Collision and trigger messages are delivered even to disabled scripts. Either check `if (!enabled) return;` at the top of `OnCollisionEnter`, or split contact damage into its own component so freezing movement and disabling damage are separate switches.
5. Mobile operating systems can kill a backgrounded app without calling `OnApplicationQuit`. Save after important events, such as finishing a round, and in `OnApplicationPause(true)`.

### Chapter 6

1. Yes. A variant inherits every property of its base that it has not overridden, including new components and children added to the base.
2. Subscribe to each ember's `Collected` event; in the handler, start a coroutine that waits `respawnDelay` seconds, picks a new point with `SpawnPoints.Scatter(rng, 1, ...)` while keeping clear of the player's current position, and calls `ember.Respawn(position)`.
3. Add an `edgeMargin` parameter and sample within `halfSize - edgeMargin`: `(float)(rng.NextDouble() * 2 - 1) * (halfSize - edgeMargin)`. Add a check to the test program that every point has `|x|` and `|y|` at most `halfSize - edgeMargin`.
4. Loading MainMenu creates a second `MusicPlayer`. In its `Awake`, `Instance` is already the first player, which is not `this`, so the copy destroys itself and returns before calling `DontDestroyOnLoad`. The original keeps playing without a break.
5. One design: scene 0, *Bootstrap*, holds the audio manager, the settings and save services, and a `SceneFlow` component. Its `Start` loads *MainMenu* additively. *Play* unloads *MainMenu* and loads *Game* additively; *Main menu* does the reverse. Persistent services are created once, by construction, and need no `DontDestroyOnLoad` guards.

### Chapter 7

1. Mouse delta is in pixels moved since the last frame, so it must **not** be multiplied by `Time.deltaTime`. The right stick reports a position from -1 to 1 on each axis, a rate, so multiply it by a turn speed and `Time.deltaTime`. Mixing them up makes mouse look depend on frame rate.
2. See the first part of the listing below.
3. With *Hold* as the action's interaction, `performed` fires once the button has been held for 0.3 s. To support both, add *Tap* and *Hold* interactions to the binding and check which one fired in the callback: `if (context.interaction is HoldInteraction) ChargedDash(); else Dash();` (`HoldInteraction` is in `UnityEngine.InputSystem.Interactions`).
4. `InputSystem.actions.FindActionMap("Player").Disable();` and `InputSystem.actions.FindActionMap("UI").Enable();` when the menu opens, and the reverse when it closes. With a `PlayerInput` component, `SwitchCurrentActionMap("UI")` does both.
5. The Input System does not allow rebinding an enabled action and reports an error. Disabling it also stops the key the player presses to choose the new binding from triggering the action in gameplay at the same moment.

### Chapter 8

1. A sketch of the controller:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(Rigidbody))]
    public class DroneController : MonoBehaviour
    {
        [SerializeField] private DroneConfig config;
        [SerializeField] private Transform[] waypoints;
        [SerializeField] private Transform player;
        private Rigidbody body;
        private DroneBrain brain;
        private int next;

        private void Awake()
        {
            body = GetComponent<Rigidbody>();
            body.isKinematic = true;
            body.interpolation = RigidbodyInterpolation.Interpolate;
            brain = new DroneBrain();
        }

        public void Init(Transform playerTarget, Transform[] route) { player = playerTarget; waypoints = route; }

        public void Stun(float seconds) => brain.Stun(seconds);

        private void FixedUpdate()
        {
            float distance = Vector3.Distance(body.position, player.position);
            brain.Tick(Time.fixedDeltaTime, distance);

            Vector3 goal = body.position;
            float speed = 0f;
            if (brain.State == DroneState.Chase) { goal = player.position; speed = config.ChaseSpeed; }
            else if (brain.State == DroneState.Patrol && waypoints.Length > 0)
            {
                goal = waypoints[next].position;
                speed = config.PatrolSpeed;
                if (Vector3.Distance(body.position, goal) < 0.2f) next = (next + 1) % waypoints.Length;
            }
            goal.y = body.position.y;
            body.MovePosition(Vector3.MoveTowards(body.position, goal, speed * Time.fixedDeltaTime));
        }
    }
}
```

   A fuller version passes the config's sight and lose ranges into the brain instead of using its constants. To use Chapter 14's `DroneSwarm`, move the body of `FixedUpdate` into a public `Think(Vector3 target, float dt)` method and have the swarm call it from `FixedUpdate`.
2. Setting only the position leaves the Rigidbody's downward velocity in place, so the player keeps falling from the respawn point, possibly through the floor. Set `body.position` (or call `body.MovePosition`) and `body.linearVelocity = Vector3.zero`.
3. Change the first check to `if (now - pressedAt > bufferWindow && now >= readyAt) return false;` paired with storing presses made during cooldown. In practice that accepts any press during the cooldown and fires the moment it ends. With the chapter's test times, the press at 0.30 now fires at 0.80. The dash becomes easier to trigger, but players may get dashes they no longer wanted; a short buffer measured from the press is the usual compromise.
4. Before dashing, `Physics.SphereCast(body.position, radius, dashDirection, out RaycastHit hit, dashSpeed * dashDuration, wallMask)`; if it hits, shorten `dashTimeLeft` to `hit.distance / dashSpeed`.
5. Each ember receives its own `OnTriggerEnter`, so there are two calls, one per ember, plus calls to any `OnTriggerEnter` on the player's own scripts. The `taken` flag still matters because the player might have two colliders, which would give each ember two calls in the same step.

### Chapter 9

1. Look for: labels spread across the top with flexbox, the timer turning red under ten seconds, and the label text not rebuilding every frame.
2. Give the lives container three child elements with a lantern background image; on each change, set `child.style.display = i < lives ? DisplayStyle.Flex : DisplayStyle.None` for each index `i`.
3. A UI Document rebuilds its visual tree when it is enabled. References taken in `Awake` would point at the old, discarded elements after a disable and re-enable, and every update would silently change elements nobody can see.
4. Show the panel and set `Time.timeScale = 0f` on pause; reverse on resume. When leaving the scene, through *Restart* or *Main menu*, restore `Time.timeScale = 1f`, re-enable the *Player* action map, and set `AudioListener.pause = false` if you paused audio.
5. Add classes such as `.text-large` to the root element and write rules like `.text-large .hud-value { font-size: 52px; }`. Switching sizes is then `root.EnableInClassList("text-large", true)`.

### Chapter 10

1. Use one *Locomotion* state holding the 1D blend tree (Idle to Run by `Speed`) and a *Dash* state. *Locomotion* to *Dash* (on the `Dash` trigger) should have no exit time; *Dash* back to *Locomotion* should have exit time, so the dash clip finishes.
2. Add an event on each frame where a foot lands, calling a method such as `Footstep()` on a component on the Animator's GameObject, which calls `SfxPlayer.Play()`.
3. Each of four clips should come up a quarter of the time. See the second part of the listing below.
4. Set the hum source's `pitch` and `volume` in `Update` from the drone's speed, for example `pitch = Mathf.Lerp(0.9f, 1.3f, speed / maxSpeed)`, and raise the volume in the *Chase* state.
5. Create a snapshot named *Paused* with a Lowpass effect on Music, keep a reference to it and to the normal snapshot, and call `pausedSnapshot.TransitionTo(0.3f)`. Set the mixer's **Update Mode** to *Unscaled Time* so the transition still runs while `timeScale` is zero.

### Chapter 11

1. Look for: drone scripts with no tuning numbers of their own, and Drone Fast's prefab overrides replaced by a reference to the *Drone Fast* asset.
2. Give `DifficultyConfig` (or the spawner) the arena size and spacing, and in `OnValidate` call `SpawnPoints.Scatter` with a few fixed seeds; warn if any seed places fewer than `EmberCount` embers.
3. After stopping, the asset keeps the changed value. With `config = Instantiate(config);` in `Awake`, changes affect only the in-memory copy, and the asset is untouched.
4. See the third part of the listing below.
5. Do not rely on the asset's own lifecycle: ScriptableObject `OnEnable` may not run again between Play sessions when domain reload is disabled. Have the code that starts a round set the score to zero explicitly, and mark the runtime value `[System.NonSerialized]` so it is never saved into the asset.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

class Program
{
    static float RadialCurved(float length, float dead = 0.2f, float max = 0.95f)
    {
        if (length < dead) return 0f;
        float scaled = Math.Clamp((length - dead) / (max - dead), 0f, 1f);
        return scaled * scaled;
    }

    class NoRepeatPicker
    {
        private readonly Random rng; private int last = -1;
        public NoRepeatPicker(int seed) { rng = new Random(seed); }
        public int Next(int count)
        {
            int pick = rng.Next(count - 1);
            if (pick >= last && last >= 0) pick++;
            last = pick;
            return pick;
        }
    }

    static int DronesLinear(List<(float at, int count)> steps, float t)
    {
        if (t <= steps[0].at) return steps[0].count;
        for (int i = 1; i < steps.Count; i++)
        {
            if (t < steps[i].at)
            {
                var (a, b) = (steps[i - 1], steps[i]);
                float k = (t - a.at) / (b.at - a.at);
                return (int)Math.Floor(a.count + (b.count - a.count) * k);
            }
        }
        return steps[steps.Count - 1].count;
    }

    static void Main()
    {
        foreach (float len in new[] { 0.3f, 0.6f, 0.9f })
            Console.WriteLine($"stick {len:0.0} -> {RadialCurved(len):0.00}");

        var picker = new NoRepeatPicker(11);
        var counts = new int[4];
        for (int i = 0; i < 100000; i++) counts[picker.Next(4)]++;
        bool fair = Array.TrueForAll(counts, c => Math.Abs(c - 25000) < 1000);
        Console.WriteLine($"each clip within 1 percentage point of 25%: {fair}");

        var waves = new List<(float, int)> { (0f, 2), (30f, 3), (60f, 5) };
        foreach (float t in new[] { 15f, 45f, 59f, 90f })
            Console.WriteLine($"t={t}: {DronesLinear(waves, t)}");
    }
}
// Expected output:
// stick 0.3 -> 0.02
// stick 0.6 -> 0.28
// stick 0.9 -> 0.87
// each clip within 1 percentage point of 25%: True
// t=15: 2
// t=45: 4
// t=59: 4
// t=90: 5
```

### Chapter 12

1. Look for: values loaded in `Start` (mixer parameters cannot be set reliably in `Awake`) and saved when changed.
2. A dictionary would be convenient, but `JsonUtility` cannot serialize one.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
// Add this method inside the SaveData class from Section 12.3.
public DifficultyRecord RecordFor(string difficulty)
{
    foreach (DifficultyRecord r in records)
        if (r.difficulty == difficulty) return r;
    var created = new DifficultyRecord { difficulty = difficulty };
    records.Add(created);
    return created;
}
```

3. A leftover `.tmp` file is harmless. The next `Write` overwrites it with `File.WriteAllText`, which creates or truncates the file, then replaces the main file as usual. `TryRead` never looks at `.tmp`. Add a test that creates a stray `save.json.tmp` with garbage before calling `Write`, and checks the result reads back correctly.
4. In `Migrate`, when `version < 3`: `bestClearSeconds = record.bestEmbers == needed ? roundSeconds - record.bestTimeLeft : -1` (with -1 meaning "never cleared"). The old save does not record how long the round was, so you need each difficulty's round length at the time of version 2, from the config assets or from constants recorded in the migration code. Old rounds' lengths must never change silently, or migrated times will be wrong.
5. Use `OnApplicationFocus(bool hasFocus)` and save when `hasFocus` is false. Keep a `dirty` flag set whenever the data changes and cleared after saving, and save only when it is set, so quitting right after alt-tabbing does not write the file twice.

### Chapter 13

1. Look for: one smooth collider outline around the ground instead of one box per tile, and the hazard tilemap's collider set as a trigger with its own layer.
2. See the first part of the listing below.
3. Replace the capsule's mesh, keep its Capsule Collider, and size the collider to the model. Set the model's Rig to *Humanoid* so it can use shared animations.
4. Baked lighting usually lowers rendering cost a great deal, because light and shadows from static objects become texture lookups. Compare the Stats overlay's frame time and batch counts before and after; on a simple arena the difference may be small on a desktop and larger on mobile.
5. In `DroneContact.OnCollisionEnter`, right after applying the knockback impulse, call `impulseSource.GenerateImpulse()` on a `CinemachineImpulseSource` on the drone.

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public class DoubleJumpRules
{
    public float CoyoteTime = 0.1f, BufferTime = 0.1f;
    public int AirJumps = 1;
    private float lastGroundedAt = float.NegativeInfinity, lastPressedAt = float.NegativeInfinity;
    private int airJumpsLeft;

    public void ReportGrounded(float now) { lastGroundedAt = now; airJumpsLeft = AirJumps; }
    public void ReportPressed(float now) => lastPressedAt = now;

    public bool ShouldJump(float now)
    {
        if (now - lastPressedAt > BufferTime) return false;
        bool grounded = now - lastGroundedAt <= CoyoteTime;
        if (!grounded && airJumpsLeft == 0) return false;
        if (!grounded) airJumpsLeft--;
        lastPressedAt = float.NegativeInfinity;
        lastGroundedAt = float.NegativeInfinity;
        return true;
    }
}

public enum RoundState { Playing, Won, Lost }

public class TinyRound
{
    public RoundState State = RoundState.Playing;
    public float TimeLeft; public int Embers, Needed;
    public void CollectEmber() { if (State != RoundState.Playing) return; if (++Embers >= Needed) State = RoundState.Won; }
    public void Tick(float dt) { if (State != RoundState.Playing) return; TimeLeft = Math.Max(0, TimeLeft - dt); if (TimeLeft == 0) State = RoundState.Lost; }
}

class Program
{
    static void Main()
    {
        var j = new DoubleJumpRules();
        j.ReportGrounded(0f);
        j.ReportPressed(0f);   Console.WriteLine($"ground jump: {j.ShouldJump(0f)}");
        j.ReportPressed(0.5f); Console.WriteLine($"air jump: {j.ShouldJump(0.5f)}");
        j.ReportPressed(0.7f); Console.WriteLine($"third jump: {j.ShouldJump(0.7f)}");
        j.ReportGrounded(1.0f);
        j.ReportPressed(1.6f); Console.WriteLine($"air jump after landing again: {j.ShouldJump(1.6f)}");

        // Chapter 15, exercise 3: physics callbacks run before Update, so the ember is collected
        // before the clock ticks in the same frame. Keeping that order makes the player win the tie.
        var r = new TinyRound { TimeLeft = 0.01f, Needed = 1 };
        r.CollectEmber();
        r.Tick(1f / 60f);
        Console.WriteLine($"last ember on the final frame: {r.State}");
    }
}
// Expected output:
// ground jump: True
// air jump: True
// third jump: False
// air jump after landing again: True
// last ember on the final frame: Won
```

### Chapter 14

1. Typical findings in a small game: rendering (camera render and shadows), physics, and your own scripts, often UI text updates. In the worst frames, look for GC collection, scene loading or shader compilation.
2. The usual winners are string building for UI, `Instantiate` during play, and LINQ or temporary lists in `Update`.
3. The same spark would sit in the inactive stack twice, so two later `Get` calls would return the same object, and two "different" effects would fight over one spark. Track released objects in a `HashSet<T>` and throw on a double release. `ObjectPool`'s `collectionCheck` searches the pool on every release, which costs time proportional to the pool's size, so it is meant for catching bugs during development.
4. `Created` always equals the largest number of sparks alive at once during the run, because a new object is created only when every existing one is in use.
5. Results vary by machine. At 2,000 objects, removing 2,000 per-object `Update` calls is usually measurable, often a fraction of a millisecond to a millisecond or more on mobile; at 50 the difference is lost in the noise. That is why the change is worth making only when the Profiler shows a need.

### Chapter 15

1. Look for: the *Player* map re-enabled in `GameController.Start` with `InputSystem.actions.FindActionMap("Player").Enable()`, and no menus left visible after restarting.
2. Use scaled time, so pausing during the countdown pauses it too. Make sure `Time.timeScale` is 1 when the scene starts; the controller's `OnDisable` restores it, but setting it explicitly at start-up is safer.
3. The listing under Chapter 13 shows the case. Unity runs physics callbacks, including `OnTriggerEnter`, before `Update` in each frame, so the ember is collected before the clock ticks and the player wins. Keep `rules.Tick` in `Update` and write the test so a future refactor that moves it cannot silently change the outcome.
4. Web builds are usually smaller after compression; the largest contributors are typically textures and audio. The editor log's build report lists assets by size.
5. Common first findings: the controls need explaining on screen, the first round is too hard, and players want a restart key. Each is a good change for version 1.1.
## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| **Action (Input System)** | A named thing the player does, such as *Move* or *Dash*, bound to one or more controls |
| **Action map** | A group of actions enabled and disabled together, such as *Player* or *UI* |
| **Animator Controller** | An asset holding the state machine that decides which animation clips an Animator plays |
| **Asset** | Any file in the project's `Assets` folder: scripts, scenes, prefabs, textures, sounds, ScriptableObjects |
| **Awaitable** | Unity's pooled type for `async` code, with frame- and thread-aware waits |
| **Baked lighting** | Lighting precomputed in the editor into lightmaps and probes; cheap at run time but only for static objects |
| **Blend tree** | An Animator state that mixes several clips by one or two parameters |
| **Build Profile** | A saved set of platform and build settings, edited in **File > Build Profiles** |
| **Cinemachine** | Unity's package for procedural cameras: following, framing, blending and shake |
| **Collider** | A component giving an object a shape for physics contacts and queries |
| **Component** | A unit of behaviour or data attached to a GameObject; scripts derived from `MonoBehaviour` are components |
| **Composite (binding)** | A binding that combines several controls into one value, such as WASD into a `Vector2` |
| **Coroutine** | An iterator method that Unity resumes frame by frame, used for sequences over time |
| **Coyote time** | A short grace period in which a player may still jump after leaving a ledge |
| **CoreCLR** | The modern .NET runtime; experimental in Unity 6.7 and the basis of Unity 7's scripting |
| **Deadzone** | The range of small stick movements treated as zero |
| **Delta time** | The time since the previous frame (`Time.deltaTime`), used to make movement frame-rate independent |
| **Development Build** | A build that includes the Profiler connection and debugging aids |
| **Draw call** | A request from the CPU to the GPU to draw something; too many cost CPU time |
| **Event (C#)** | A delegate others can subscribe to but only the owner can raise |
| **Event function** | A method Unity calls by name at a defined moment, such as `Awake`, `Update` or `OnTriggerEnter` |
| **Fixed timestep** | The constant interval (0.02 s by default) at which physics and `FixedUpdate` run |
| **GameObject** | The basic object in a scene: a container for components, with a Transform |
| **Garbage collector (GC)** | The runtime system that reclaims unused managed memory; allocations in per-frame code cause GC work |
| **Gizmo** | An editor-only drawing in the Scene view, made in `OnDrawGizmos` |
| **Hierarchy** | The window, and the tree, of GameObjects in open scenes |
| **Hysteresis** | Using different thresholds for entering and leaving a state, to stop flickering between states |
| **IL2CPP** | Unity's ahead-of-time compiler that turns C# into C++; required on some platforms |
| **Input buffer** | Remembering a press for a short time so it can take effect when it becomes possible |
| **Inspector** | The window showing and editing the components of the selected object or asset |
| **Interpolation (Rigidbody)** | Drawing a physics object smoothly between fixed-step positions |
| **Kinematic** | A Rigidbody moved only by code, not by forces, which still pushes dynamic bodies |
| **Layer** | A label used by cameras and physics to choose what is drawn and what collides |
| **Layer mask** | A set of layers, used to limit physics queries and rendering |
| **LTS** | Long-Term Support: a Unity release that gets fixes for two years |
| **MonoBehaviour** | The base class for script components |
| **NavMesh** | A baked representation of walkable areas used for pathfinding |
| **Object pooling** | Reusing deactivated objects instead of instantiating and destroying them |
| **Override (prefab)** | A change made to a prefab instance that differs from its asset |
| **Persistent data path** | `Application.persistentDataPath`, the per-user folder for save files |
| **Play mode** | Running the game inside the editor; most changes made during it are undone on stop |
| **Prefab** | A reusable GameObject template stored as an asset |
| **Prefab variant** | A prefab based on another, inheriting its properties and overriding some |
| **Profiler** | Unity's tool for measuring where time and memory go |
| **Quaternion** | The type Unity uses to store rotations |
| **Raycast** | A physics query asking what a ray hits |
| **Rigidbody** | A component that makes an object move under physics |
| **Scene** | An asset holding a hierarchy of GameObjects: a level, menu or other part of the game |
| **ScriptableObject** | A class whose instances are assets, used mainly for shared data and configuration |
| **Serialization** | Saving objects' fields to scenes, prefabs, assets or files, and loading them back |
| **SerializeField** | The attribute that makes a private field saved and editable in the Inspector |
| **Sorting layer** | The 2D mechanism that decides which sprites draw in front of others |
| **Sprite** | A 2D image used as a game object's graphic |
| **Tilemap** | A grid of tiles used to build 2D levels |
| **Time scale** | The speed of game time (`Time.timeScale`); 0 pauses |
| **Transform** | The component storing position, rotation, scale and parent; every GameObject has one |
| **Trigger** | A collider that detects overlaps without blocking movement |
| **UI Toolkit** | Unity's retained-mode UI system using UXML, USS and flexbox layout |
| **uGUI** | Unity's older GameObject-based UI system, still used for world-space UI |
| **URP** | Universal Render Pipeline, Unity's default render pipeline for all platforms |
| **USS / UXML** | UI Toolkit's style sheet and layout file formats |
| **Volume (post-processing)** | A component applying post-processing effects such as bloom and colour grading |

## Appendix C: References

Each page cited for a fact in this book was read between 20 and 21 December 2026. Unity's documentation moved to `docs.unity.com` during 2026; old `docs.unity3d.com` links redirect there.

### Unity announcements, licensing and versions

- Unity (2026a). *Unity 6.7 LTS is now available.* Unity Discussions, 4 December 2026. [discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)
- The Inference (2026). *Unity ships Unity 6.7 LTS with two years of support.* [theinference.org](https://theinference.org/article/unity-trading-at-10-61-times-sales-ships-the-final-unity-6-release-with-two-years-of-support)
- GameDev.net (2026). *Unity 6.7 LTS: the best Unity to date, and a bridge to Unity 7.* [gamedev.net/news/7631](https://gamedev.net/news/7631-unity-67-lts-the-best-unity-to-date-and-a-bridge-to-unity-7/)
- Unity (2026c). *Plans and pricing.* [unity.com/en/products](https://unity.com/en/products)
- Unity (2024). *A message to our community: Unity is canceling the Runtime Fee.* 12 September 2024. [unity.com/en/blog/unity-is-canceling-the-runtime-fee](https://unity.com/en/blog/unity-is-canceling-the-runtime-fee)

### Unity Manual and Scripting API (Unity 6.7 unless noted)

- Unity (2026b). *Event function execution order.* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/manual/scripting/managing-update-order/execution-order)
- Unity (2026d). *C# compiler and language version reference.* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/manual/programming-environment/overview-of-dot-net-in-unity/csharp-compiler)
- Unity (2026e). *Object (Scripting API).* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/object)
- Unity (2026f). *Introduction to asynchronous programming with Awaitable* (6000.6). [docs.unity.com](https://docs.unity.com/en-us/engine/6000.6/manual/scripting/programming-distribute-work-threads/async-await-support/async-awaitable-introduction)
- Unity (2026g). *Build Profiles window reference.* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/manual/building-and-publishing/build-settings/build-profiles-reference)
- Unity (2026h). *Input System 6.7: Quickstart guide.* [docs.unity3d.com/Packages/com.unity.inputsystem@6.7](https://docs.unity3d.com/Packages/com.unity.inputsystem@6.7/manual/quick-start-guide.html)
- Unity (2026i). *Rigidbody.linearVelocity.* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/rigidbody/linearvelocity)
- Unity (2026j). *Physics.OverlapSphereNonAlloc.* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/physics/overlapspherenonalloc)
- Unity (2026k). *Awaitable.FromAsyncOperation.* [docs.unity.com](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/awaitable/fromasyncoperation)
- Unity (2024c). *Upgrade a project from Cinemachine 2.x* (Cinemachine 3.1). [docs.unity3d.com/Packages/com.unity.cinemachine@3.1](https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineUpgradeFrom2.html)
- Unity (2026l). *Unity Manual*, home page for 6.7. [docs.unity.com/en-us/engine/6000.7/manual](https://docs.unity.com/en-us/engine/6000.7/manual)
- Unity (2026m). *Scripting API*, home page for 6.7. [docs.unity.com/en-us/engine/6000.7/script-reference](https://docs.unity.com/en-us/engine/6000.7/script-reference)

### Architecture and design

- Hipple, R. (2017). *Game Architecture with Scriptable Objects.* Schell Games, from a talk at Unite Austin 2017. [schellgames.com](https://legacymicrosites.schellgames.com/blog/game-architecture-with-scriptable-objects)
- Unity (2025). *Create modular game architecture with ScriptableObjects* (Unity 6 edition e-book). [unity.com/resources](https://unity.com/resources/create-modular-game-architecture-scriptableobjects-unity-6)
- Game Accessibility Guidelines. [gameaccessibilityguidelines.com](https://gameaccessibilityguidelines.com)

### Publishing

- itch.io (n.d.). *Pushing builds: the butler manual.* [itch.io/docs/butler/pushing.html](https://itch.io/docs/butler/pushing.html)
- Valve (n.d.). *Steam Direct Fee.* Steamworks documentation. [partner.steamgames.com/doc/gettingstarted/appfee](https://partner.steamgames.com/doc/gettingstarted/appfee)

### Tools

- GitHub (n.d.). *Unity.gitignore.* [github.com/github/gitignore](https://github.com/github/gitignore/blob/main/Unity.gitignore)
- Unity Learn. [learn.unity.com](https://learn.unity.com)

### Further reading

- Nystrom, R. (2014). *Game Programming Patterns.* Genever Benning. Free online at [gameprogrammingpatterns.com](https://gameprogrammingpatterns.com). The best short book on the patterns behind game code: game loop, update method, observer, state, object pool and more.
- Swink, S. (2008). *Game Feel: A Game Designer's Guide to Virtual Sensation.* CRC Press. Why input buffering, coyote time and acceleration curves matter.
- The other game development books in this series: game programming fundamentals; browser 3D games with three.js; Godot and GDScript; game AI.

## Appendix D: How the code was checked

Every C# listing in this book carries a first-line comment saying how it was checked.

- **Plain C# listings** (`// Plain C# (C# 9). Compiled and run.`) were each compiled as a console program with the .NET 8 SDK (8.0.134, from Ubuntu's package archive), with `LangVersion` set to 9.0 to match Unity's compiler, nullable reference types off and no implicit `using` directives, as in Unity. Each was run on 2026-12-21, and its output was compared line by line with the `// Expected output:` block. **All 24 plain C# listings passed.**
- **Unity listings** (`// Unity 6.7 listing. Checked against the docs; not run.`) cannot run without the Unity engine, which was not available where the book was written. Each was compiled for syntax with the same compiler settings (Unity's own types are unavailable outside Unity, so only syntax errors could be checked), and the Unity APIs used were checked against the Unity 6.7 manual and scripting reference cited in Appendix C. **All 45 Unity listings passed the syntax check.**
- The UXML, USS, JSON and shell examples were checked by reading against the relevant documentation.

Two cautions follow. First, a syntax check does not prove that a Unity listing behaves as described; it proves only that it is well-formed C#. Run the listings in Unity 6.7 as you work through the chapters, and treat any surprise as a reason to check the API page. Second, Unity occasionally renames members between versions (`velocity` became `linearVelocity` in Unity 6, for example). If you use a later version and a listing does not compile, the scripting reference for your version will show the new name.
