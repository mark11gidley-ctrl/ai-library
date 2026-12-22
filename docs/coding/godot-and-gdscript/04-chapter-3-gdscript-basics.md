# Chapter 3: GDScript basics


GDScript is Godot's own scripting language, designed to fit the engine tightly: nodes, signals, vectors and resources are part of the language rather than add-ons. Its syntax uses indentation like Python's, so blocks are marked by tabs, not braces. This chapter covers the core of the language: variables and types, operators, strings, decisions, loops, functions, arrays and dictionaries. Chapter 4 then covers typed code, classes and the features that keep a larger project tidy.

## 3.1 A place to experiment

You can test small pieces of GDScript without making a scene. Create a script file `res://scratch.gd`, open it in the Script screen and write:

```gdscript
@tool
extends EditorScript


func _run() -> void:
	print("Hello from the editor")
	print(2 + 3)
```

With the script open, choose **File > Run** in the Script screen (Ctrl+Shift+X). The output appears in the Output panel. `@tool` lets the script run inside the editor, and `EditorScript` is a class meant for exactly this kind of one-off script. Every example in this chapter that does not need a scene can be pasted into `_run()` and tried this way.

## 3.2 The shape of a script

A GDScript file is a class. Its usual layout, following the official style guide, is:

```gdscript
class_name Player   # optional: gives the class a global name (Chapter 4)
extends CharacterBody2D  # the node or class this script builds on

## A doc comment describing the class.

signal died  # signals (Chapter 5)

enum State { IDLE, RUN, JUMP }  # enums

const MAX_HEALTH: int = 5  # constants

@export var speed: float = 200.0  # exported variables

var health: int = MAX_HEALTH  # ordinary member variables

@onready var sprite: Sprite2D = $Sprite2D  # @onready variables


func _ready() -> void:  # built-in callbacks first
	pass


func take_damage(amount: int) -> void:  # then your own functions
	health -= amount
```

Comments start with `#` and run to the end of the line. Comments that start with `##` are documentation comments, which Godot shows in the Inspector and in the built-in help for your class. Two blank lines separate functions. `pass` is a statement that does nothing, used where the language needs a statement but you have none yet.

Indentation uses tabs (the editor inserts them for you). Mixing tabs and spaces in one file is an error.

## 3.3 Variables, constants and types

Declare a variable with `var` and a constant with `const`:

```gdscript
# Fragment
var lives = 3
var player_name = "Ada"
const GRAVITY = 980.0
```

A plain `var` can hold any type and can change type later. You can, and usually should, state the type, either explicitly with `: Type` or by letting Godot infer it from the value with `:=`:

```gdscript
# Fragment
var lives: int = 3        # explicit type
var speed := 250.0        # inferred as float
var player_name := "Ada"  # inferred as String
```

A typed variable can only ever hold that type, and the editor catches mistakes before you run the game. Chapter 4 explains the benefits in full; from here on, this book types nearly everything.

The built-in types you will use most are:

| Type | Holds | Example |
| --- | --- | --- |
| `bool` | `true` or `false` | `var on_floor := false` |
| `int` | Whole numbers, 64-bit | `var coins := 0` |
| `float` | Decimal numbers, 64-bit | `var speed := 300.0` |
| `String` | Text | `var title := "Level 1"` |
| `StringName` | Text compared quickly, used for names and actions | `&"jump"` |
| `NodePath` | A path to a node | `^"Player/Sprite2D"` |
| `Vector2`, `Vector2i` | A 2D vector of floats, or of ints | `Vector2(3.0, 4.0)` |
| `Vector3`, `Vector3i` | A 3D vector | `Vector3.UP` |
| `Color` | An RGBA colour | `Color(1, 0.5, 0)`, `Color.RED` |
| `Array`, `Dictionary` | Collections (Section 3.9) | `[1, 2, 3]`, `{"hp": 10}` |
| `Object` and its subclasses | Nodes, resources and other engine objects | `Node`, `Texture2D` |

`null` means "no value". Only variables of `Variant` (untyped), `Object` and object subclass types can hold `null`; an `int` or a `Vector2` cannot.

Note the decimal point: `300.0` is a `float` and `300` is an `int`. It matters for division, as the next section shows.

Vectors deserve a special mention because games use them everywhere. A `Vector2` has `x` and `y` components and supports arithmetic and many helper methods:

```gdscript
# Fragment
var a := Vector2(3.0, 4.0)
print(a.length())                 # 5.0
print(a.normalized())             # (0.6, 0.8)
print(a * 2.0)                    # (6.0, 8.0)
print(a.distance_to(Vector2.ZERO)) # 5.0
print(Vector2.RIGHT.angle())      # 0.0 (radians)
```

In Godot 2D, the y axis points **down**: `Vector2.DOWN` is `(0, 1)`. *Game Programming Fundamentals* covers the mathematics of vectors in depth.

## 3.4 Operators

| Operators | Meaning | Notes |
| --- | --- | --- |
| `+ - * /` | Arithmetic | `int / int` gives an `int`: `7 / 2` is `3` |
| `%` | Remainder of integer division | `7 % 3` is `1`; use `fmod()` for floats and `posmod()` for an always-positive result |
| `**` | Power | `2 ** 10` is `1024`; it groups left to right, so add parentheses when chaining |
| `== != < > <= >=` | Comparison | Compare floats with `is_equal_approx()` rather than `==` |
| `and or not` | Logic | `&&`, \` |
| `in`, `not in` | Membership | `"a" in ["a", "b"]` is `true` |
| `is` | Type test | `node is Sprite2D` |
| `= += -= *= /=` | Assignment |  |

Integer division is a classic bug. `var half := 7 / 2` stores `3`, and Godot shows an **Integer Division** warning. Write `7 / 2.0` or `float(7) / 2` when you want `3.5`.

GDScript also has an inline conditional expression:

```gdscript
# Fragment
var health := 0
var status := "dead" if health <= 0 else "alive"
```

## 3.5 Strings

Strings are written in double or single quotes. Join them with `+`, but convert numbers first with `str()`:

```gdscript
# Fragment
var coins := 12
print("Coins: " + str(coins))
```

For anything longer, use the `%` formatting operator with an array of values, or `format()` with placeholders:

```gdscript
# Fragment
var player := "Ada"
var time := 83.456
print("%s finished in %.1f seconds" % [player, time])  # Ada finished in 83.5 seconds
print("%03d" % 7)                                       # 007
print("{name} has {n} coins".format({"name": player, "n": 12}))
```

Useful string methods include `length()`, `to_upper()`, `to_lower()`, `split(",")`, `strip_edges()`, `begins_with()`, `contains()`, `replace()`, `to_int()` and `to_float()`. Multiline strings use triple quotes, `"""like this"""`. Do not use a triple-quoted string as a block comment: Godot 4.8 warns about it, because a string on its own line is a statement that does nothing. Use `#` lines instead.

## 3.6 Decisions: if and match

```gdscript
# Fragment
var score := 750
if score >= 1000:
	print("Gold")
elif score >= 500:
	print("Silver")
else:
	print("Bronze")
```

`match` compares one value against a list of patterns, top to bottom, and runs the first branch that fits. It is GDScript's version of a switch statement, and more powerful:

```gdscript
# Fragment
var command := ["move", 3, 4]
match command:
	["jump"]:
		print("Jump!")
	["move", var x, var y]:
		print("Move by ", x, ", ", y)
	["say", ..]:
		print("Something to say")
	_:
		print("Unknown command")
```

The patterns here show the main forms: a literal array, an array that **binds** its elements to new variables (`var x`), an open-ended array (`..` matches any remaining elements) and the wildcard `_`, which matches anything. Patterns can also be plain values (`1, 2, 3:` matches any of the three), dictionaries (`{"type": "coin", "value": var v}:`) and can carry a **guard** with `when`:

```gdscript
# Fragment
var damage := 35
match damage:
	0:
		print("Missed")
	var d when d >= 30:
		print("Critical hit for ", d)
	_:
		print("Hit")
```

Unlike some languages, `match` does not fall through from one branch to the next.

## 3.7 Loops: for and while

`for` loops over anything that can be iterated: a number (counting from 0), a `range()`, an array, a dictionary's keys or a string's characters.

```gdscript
# Fragment
for i in 3:
	print(i)                  # 0, 1, 2

for i in range(2, 10, 3):
	print(i)                  # 2, 5, 8

for fruit in ["apple", "pear"]:
	print(fruit)

var prices := {"sword": 100, "shield": 80}
for item in prices:
	print(item, " costs ", prices[item])
```

You can give the loop variable a type: `for i: int in 10:`.

`while` repeats as long as a condition is true:

```gdscript
# Fragment
var n := 1
while n < 100:
	n *= 2
print(n)  # 128
```

`break` leaves a loop early and `continue` skips to the next iteration. Never write a `while` loop that waits for something to happen in the game, such as a key press: the loop blocks the whole engine, so the frame never ends and the game freezes. Use `_process()`, signals or `await` (Chapter 5) instead.

## 3.8 Functions

Define a function with `func`. Parameters can have types and default values, and the return type follows `->`:

```gdscript
# Fragment: functions at the top level of a script
func damage_after_armour(damage: int, armour: int = 0) -> int:
	return max(damage - armour, 1)


func greet(player_name: String) -> void:
	print("Welcome, ", player_name)
```

Call it with `damage_after_armour(10, 3)` or `damage_after_armour(10)`. A function declared `-> void` returns nothing. Functions are members of the script's class, so they can read and change the class's variables.

Godot 4.5 added **variadic** functions, which accept any number of extra arguments, collected into an array by a parameter written with `...`:

```gdscript
# Fragment
func total(first: int, ...rest: Array) -> int:
	var sum := first
	for value in rest:
		sum += value
	return sum
```

`total(1)` returns 1 and `total(1, 2, 3)` returns 6.

Functions are also values. Writing a function's name without parentheses gives a `Callable`, an object you can store, pass around and call later with `call()`. Callables matter for signals (Chapter 5) and for the array methods in the next section. You can also create a function inline with `func`, called a **lambda**:

```gdscript
# Fragment
var double := func(x: int) -> int: return x * 2
print(double.call(21))  # 42
```

Godot provides many global helper functions. The ones games use most are `abs()`, `min()`, `max()`, `clamp()`, `lerp()`, `move_toward()`, `snapped()`, `wrapi()`, `sin()`, `cos()`, `deg_to_rad()`, `randi_range()`, `randf_range()` and `randf()`. Typed versions such as `absf()`, `clampf()` and `clampi()` return a definite type, which keeps typed code free of warnings.

## 3.9 Arrays and dictionaries

An **array** is an ordered list. Arrays can hold mixed types, or be typed with `Array[Type]`:

```gdscript
# Fragment
var scores: Array[int] = [40, 95, 72]
scores.append(88)
print(scores.size())     # 4
print(scores[0])         # 40
print(scores[-1])        # 88 (negative indices count from the end)
print(95 in scores)      # true
scores.sort()            # [40, 72, 88, 95]
scores.erase(72)         # removes the value 72
scores.remove_at(0)      # removes the element at index 0
print(scores)            # [88, 95]
```

Arrays have functional methods that take a `Callable`:

```gdscript
# Fragment
var numbers: Array[int] = [1, 2, 3, 4, 5, 6]
var evens := numbers.filter(func(n: int) -> bool: return n % 2 == 0)       # [2, 4, 6]
var squares := numbers.map(func(n: int) -> int: return n * n)              # [1, 4, 9, 16, 25, 36]
var sum: int = numbers.reduce(func(acc: int, n: int) -> int: return acc + n, 0)  # 21
print(numbers.pick_random())  # one random element
```

`filter()` and `map()` return plain, untyped arrays, so assign their results with `:=` or to an untyped variable as shown. `sort_custom()` sorts with your own comparison: `enemies.sort_custom(func(a, b): return a.health < b.health)`.

A **dictionary** maps keys to values. Since Godot 4.4 dictionaries can be typed too, as `Dictionary[KeyType, ValueType]`:

```gdscript
# Fragment
var stock: Dictionary[String, int] = {"potion": 3, "arrow": 20}
stock["bomb"] = 2                    # add or replace
print(stock["arrow"])                # 20
print(stock.get("rope", 0))          # 0: get() with a default avoids an error
print(stock.has("potion"))           # true
stock.erase("potion")
for item in stock:
	print(item, ": ", stock[item])
```

Reading a key that does not exist with `stock["rope"]` raises an error; use `get()` with a default, or check with `has()` or `in` first.

One important rule: **arrays, dictionaries and objects are passed by reference.** If you pass an array to a function and the function appends to it, the caller's array changes, because both names refer to the same array. Use `duplicate()` to make an independent copy. Numbers, strings, vectors and colours are passed by value, so a function cannot change the caller's copy.

## 3.10 Worked example: a loot table

Many games pick a random reward with weighted chances: common items often, rare items seldom. This `EditorScript` builds a weighted loot table, rolls it 1,000 times and counts the results, using most of this chapter.

```gdscript
@tool
extends EditorScript

# Each entry is an item name and its weight. Higher weight means more likely.
const LOOT: Dictionary[String, int] = {
	"coin": 60,
	"potion": 25,
	"shield": 10,
	"crown": 5,
}


func roll(table: Dictionary[String, int]) -> String:
	var total_weight := 0
	for item in table:
		total_weight += table[item]
	var pick := randi_range(1, total_weight)
	for item in table:
		pick -= table[item]
		if pick <= 0:
			return item
	return ""  # Only reached if the table is empty.


func _run() -> void:
	var counts: Dictionary[String, int] = {}
	for i in 1000:
		var item := roll(LOOT)
		counts[item] = counts.get(item, 0) + 1
	for item in counts:
		print("%-8s %4d  (%.1f%%)" % [item, counts[item], counts[item] / 10.0])
```

The output varies with each run, but looks like:

```text
coin      604  (60.4%)
potion    247  (24.7%)
shield     98  (9.8%)
crown      51  (5.1%)
```

The roll works by choosing a random number from 1 to the total weight (100 here) and walking down the table, subtracting each weight, until the number drops to zero or below. A coin covers numbers 1 to 60, a potion 61 to 85, and so on. Dictionaries keep their insertion order in Godot, so the walk is predictable. `%-8s` left-aligns the name in a column 8 characters wide, `%4d` right-aligns the count in 4 characters, and `%%` prints a literal percent sign. `counts[item] / 10.0` uses a float divisor to avoid integer division.

## Common mistakes

- **Integer division.** `3 / 4` is `0`. Use a float on one side.
- **Comparing floats with `==`.** `0.1 + 0.2 == 0.3` is `false` because of rounding. Use `is_equal_approx()`.
- **Joining a string and a number with `+`.** `"Score: " + 5` is an error. Use `str(5)` or `%` formatting.
- **Reading a missing dictionary key with `[]`.** Use `get(key, default)`.
- **Mutating a shared array by accident.** Arrays are references; `duplicate()` when you need a copy.
- **A `while` loop that waits for the game.** It freezes the engine. Let the engine call you each frame instead.
- **Mixing tabs and spaces.** Pasted code from the web often uses spaces. Use **Edit > Convert Indent to Tabs** in the Script screen.

## Summary

- GDScript files are classes laid out as: `class_name`, `extends`, signals, enums, constants, exported variables, variables, `@onready` variables, then functions.
- Declare with `var` and `const`; type with `: Type` or infer with `:=`.
- `int / int` is integer division; `**` is power; `in`, `is`, `and`, `or` and `not` are words.
- `if`/`elif`/`else`, `match` (with binding, `..`, `_` and `when` guards), `for`, `while`, `break` and `continue` control flow.
- Functions take typed parameters with defaults and can be variadic; functions are `Callable` values, and lambdas create them inline.
- Arrays and dictionaries can be typed, are passed by reference, and have rich methods such as `filter()`, `map()`, `reduce()` and `get()`.

## Exercises

1. Without running it, work out what each line prints: `print(17 / 5)`, `print(17 % 5)`, `print(17 / 5.0)`, `print(2 ** 3 ** 2)`, `print(-7 % 3)`.
2. Write a function `grade(score: int) -> String` that returns `"A"` for 90 and above, `"B"` for 75 to 89, `"C"` for 50 to 74 and `"F"` otherwise, first with `if`/`elif` and then with `match` and `when` guards.
3. Given `var names: Array[String] = ["slime", "bat", "skeleton", "rat"]`, use array methods (no loops) to produce an array of the names longer than three letters, in upper case.
4. Write a function `count_words(text: String) -> Dictionary[String, int]` that counts how often each word appears in a sentence, ignoring case. Test it on `"The cat saw the other cat"`.
5. Extend the loot table so that it never gives the same item twice in a row, by re-rolling when the result matches the previous one. What happens to the percentages, and why?
6. Explain why this function surprises its caller, and fix it so the caller's array is unchanged: `func add_bonus(items: Array) -> Array: items.append("bonus"); return items`.
