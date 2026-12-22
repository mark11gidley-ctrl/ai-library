# Chapter 2: C# essentials for games


C# is a statically typed, object-oriented language from Microsoft, and it is the only language Unity supports for gameplay code. This chapter teaches the core of the language through small game-flavoured programs that run without Unity. If you already know C#, skim it for the notes on how Unity differs from ordinary .NET, marked **In Unity**.

## 2.1 How C# runs in Unity

C# source is compiled to an intermediate language (IL), which a runtime turns into machine code. Unity compiles your scripts with Microsoft's Roslyn compiler and accepts **C# 9.0** ([Unity, 2026d](https://docs.unity.com/en-us/engine/6000.7/manual/programming-environment/overview-of-dot-net-in-unity/csharp-compiler)). In the editor and on most desktop builds your code runs on Mono (or, experimentally in 6.7, CoreCLR). For mobile, web and consoles Unity's **IL2CPP** tool converts the IL to C++ ahead of time and compiles that.

Two consequences matter now:

- **Language features newer than C# 9 do not compile.** File-scoped namespaces, `record struct`, raw string literals and `required` members are all later versions. A few C# 9 features are also missing, most visibly `init` accessors. Online C# tutorials often use newer syntax; if Unity rejects something, check the version.
- **The library is .NET Standard 2.1**, a large subset of modern .NET. Everything in this chapter is in it.

The listings here are plain C#: compile them in any .NET project with `<LangVersion>9.0</LangVersion>`, or paste the classes into a Unity script and call them from `Start`.

## 2.2 Values, types and variables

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

## 2.3 Value types and reference types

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

## 2.4 Classes, fields, properties and methods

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

## 2.5 Enums, constants and static members

An **enum** names a fixed set of choices, such as `DamageType` above. Enums are value types backed by integers, and switching over them is clear and fast.

`const` declares a compile-time constant (`const int MaxLives = 5;`). `static readonly` declares a value computed once at run time. A **static** member belongs to the class rather than to any instance: `Math.Max` is a static method. Static state is convenient and dangerous in games, because it outlives scenes and is shared by everything. Chapter 6 returns to this.

## 2.6 Collections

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

## 2.7 Generics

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

## 2.8 Null, and Unity's special null

A reference-type variable can be `null`, meaning it refers to nothing. Using it then throws a `NullReferenceException`, the most common error in Unity projects. C# has operators to help: `a?.B` gives `null` instead of throwing if `a` is null, and `a ?? b` gives `b` when `a` is null.

**In Unity there is a trap.** Every `UnityEngine.Object` (GameObjects, components, assets) is a C# wrapper around a native engine object. When you `Destroy` a GameObject, the native object goes away, but your C# reference still points to the wrapper. Unity overloads `==` so that `destroyedThing == null` returns `true`. The `?.` and `??` operators do not use that overload, so they treat a destroyed object as alive ([Unity, 2026e](https://docs.unity.com/en-us/engine/6000.7/script-reference/unityengine/object)).

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
if (target != null)           // correct: uses Unity's overloaded comparison
    target.TakeHit();

// target?.TakeHit();         // wrong for Unity objects: misses destroyed ones
```

The rule: **for anything derived from `UnityEngine.Object`, compare with `== null` or use it as a bool (`if (target)`), and do not use `?.`, `??` or `is null`.** For plain C# objects, use whichever you like.

## 2.9 Exceptions

When something goes wrong that the code cannot handle, C# **throws** an exception, which unwinds the call stack until a `try/catch` handles it. In Unity an unhandled exception in a script is logged to the Console, and that call stops, but the game keeps running. That is kind to players and dangerous for you, because a half-finished method can leave state broken. Watch the Console during play, and fix every exception rather than ignoring it.

Throw exceptions for programmer errors (a negative maximum health, as in `Health`). Do not use them for normal game events such as an enemy dying; use return values or events for those.

## 2.10 Namespaces and files

Wrap your code in a namespace (`namespace EmberRun { ... }`) once a project has more than a handful of scripts, so your `Health` class cannot collide with one from a package. Unity requires that a MonoBehaviour's class name match its file name. Plain classes can live anywhere, but one public type per file is the convention that keeps projects navigable.

## 2.11 Exercises

1. Predict the output, then check it: `int a = 7; int b = 2; float c = a / b; float d = (float)a / b; Console.WriteLine($"{c} {d}");`
2. Add a `Shield` property to `Health` that absorbs damage before health does. Fire damage should ignore the shield. Write three checks that prove it works.
3. Give `Inventory` a capacity of distinct item kinds (say, five slots). `Add` should refuse a new kind when every slot is used. What should it return?
4. Write a generic `RingBuffer<T>` with a fixed capacity, `Push(T)`, and an indexer where `buffer[0]` is the most recent item. Games use this for input buffers and replay ghosts.
5. A teammate writes `GetComponent<Rigidbody>()?.AddForce(Vector3.up);` on an object whose Rigidbody might have been destroyed. Explain the bug and fix it.
