# Chapter 2: Values, Types and Variables


Lua is dynamically typed: variables have no types, values do. There are exactly eight basic types. This chapter covers each of them, how variables and scope work, and the Lua 5.5 change to global variables that you should adopt from day one.

## 2.1 The eight types

| Type | Example values | Notes |
| --- | --- | --- |
| `nil` | `nil` | The absence of a useful value. |
| `boolean` | `true`, `false` | |
| `number` | `42`, `3.14`, `0xff`, `1e9` | Two subtypes: integer and float. |
| `string` | `"hi"`, `'hi'`, `[[long]]` | Immutable byte sequences. |
| `table` | `{}`, `{1, 2}`, `{x = 1}` | The only data structure. |
| `function` | `print`, `function() end` | First-class values. |
| `userdata` | file handles, C objects | Raw memory managed by C code. |
| `thread` | `coroutine.create(f)` | A coroutine (Chapter 11). |

The function `type` returns a type's name as a string:

```lua
print(type(nil), type(true), type(42), type("hi"))
print(type({}), type(print), type(io.stdout))
print(type(type))  -- a function, of course
```

Output:

```text
nil	boolean	number	string
table	function	userdata
function
```

`print` separates its arguments with a tab character.

## 2.2 nil and booleans: what counts as true

`nil` is the value of any variable you have not assigned, and of any table field that does not exist. Assigning `nil` to a table field removes the field.

In conditions, **only `false` and `nil` are false**. Everything else is true, including `0` and the empty string `""`. Programmers coming from C, Python or JavaScript trip on this often.

```lua
local function truthy(v) if v then return "true" else return "false" end end
print(truthy(0), truthy(""), truthy({}), truthy(false), truthy(nil))
```

Output:

```text
true	true	true	false	false
```

## 2.3 Numbers: integers and floats

Since Lua 5.3, numbers come in two subtypes. Integers are 64-bit signed values by default; floats are 64-bit IEEE 754 doubles. Lua converts between them automatically when needed, and `math.type` tells you which one you have.

```lua
print(math.type(3), math.type(3.0), math.type("3"))
print(3 == 3.0)        -- equal values, different subtypes
print(10 / 2)          -- / always gives a float
print(7 // 2, 7.0 // 2) -- floor division
print(7 % 3, -7 % 3)   -- modulo follows the sign of the divisor
print(2^10)            -- ^ always gives a float
print(math.maxinteger + 1 == math.mininteger) -- integers wrap around
```

Output:

```text
integer	float	nil
true
5.0
3	3.0
1	2
1024.0
true
```

Rules worth memorising:

- `/` and `^` always produce floats. Use `//` for integer division.
- `//` rounds towards minus infinity, and `%` is defined so that `a % b == a - (a // b) * b`. With a negative operand, the result takes the sign of the divisor.
- Integer arithmetic wraps around on overflow. Float arithmetic follows IEEE rules, including `inf` and `nan`.
- `math.tointeger(x)` converts a float with an exact integer value to an integer, and returns `nil` otherwise.

Literals can be written in decimal, hexadecimal (`0xff`), with exponents (`1e6`, a float) and as hexadecimal floats (`0x1p4` is 16.0). Underscores are not allowed in numeric literals.

## 2.4 Strings, briefly

Strings are immutable sequences of bytes. They can hold any bytes, including zeros, so they work for binary data too. Chapter 6 covers them in depth. For now:

```lua
local s = "Lua"
print(#s)               -- length in bytes
print(s .. " " .. 5.5)  -- numbers convert when concatenated
print("10" + 1)         -- strings convert in arithmetic
print(tostring(12) == "12", tonumber("0x10"), tonumber("abc"))
```

Output:

```text
3
Lua 5.5
11
true	16	nil
```

The automatic string-to-number conversion in arithmetic exists for historical reasons. Avoid relying on it: write `tonumber(s)` so the conversion is visible and you can handle failure.

## 2.5 Variables, assignment and scope

Lua has three kinds of variables: globals, locals and table fields. A local is created with `local` and lives until the end of the block that declares it. Blocks are the bodies of functions and control structures, the whole chunk, and explicit `do ... end` blocks.

```lua
local x = 1
do
  local x = 2      -- a new variable that shadows the outer x
  print("inner", x)
end
print("outer", x)
```

Output:

```text
inner	2
outer	1
```

Assignment can set several variables at once. All expressions on the right are evaluated before any assignment happens, which makes swapping trivial:

```lua
local a, b, c = 1, 2      -- c gets nil: missing values become nil
print(a, b, c)
a, b = b, a               -- swap
print(a, b)
local p, q = 1, 2, 3      -- the extra value is discarded
print(p, q)
```

Output:

```text
1	2	nil
2	1
1	2
```

## 2.6 Why locals beat globals

Prefer locals for three reasons:

1. **Correctness.** A misspelt global name silently reads `nil` or creates a new global. A local misspelling is caught by linters, and in Lua 5.5 by the compiler when you use global declarations (Section 2.8).
2. **Speed.** Locals live in VM registers. A global is a lookup in a table every time you use it.
3. **Clarity.** A local's scope is visible in the source; a global can be changed from anywhere.

A common idiom caches frequently used globals in locals at the top of a file: `local insert = table.insert`.

## 2.7 Constants and to-be-closed variables

Lua 5.4 added *attributes* for local variables. `<const>` makes a local read-only; assigning to it is a compile-time error. `<close>` makes a variable *to-be-closed*: when it goes out of scope, by normal exit, `break`, `return` or an error, Lua calls the `__close` metamethod of its value. Chapter 7 shows how to write one; here is the effect:

```lua
local LIMIT <const> = 100
print(LIMIT)

local function resource(name)
  return setmetatable({}, { __close = function() print("closed " .. name) end })
end

do
  local r <close> = resource("file A")
  print("using file A")
end
print("after the block")
```

Output:

```text
100
using file A
closed file A
after the block
```

To-be-closed variables give Lua deterministic cleanup, like `with` in Python or RAII in C++.

## 2.8 Global declarations (5.5 only)

Lua 5.5 adds the `global` keyword. Every chunk starts as if it said `global *`, meaning "any undeclared name is a global", which is the old behaviour. But as soon as any `global` declaration is in scope, that default is switched off, and **every** free name must be declared, either as a local or as a global. A typo then becomes a compile-time error instead of a silent bug.

```lua
-- 5.5 only
global print, load        -- the globals this chunk uses
global score = 0          -- declare and assign a global
local function add(n)
  score = score + n
end
add(5)
print(score)
print(load("global print; scroe = 1"))  -- the typo is a compile error
```

Output:

```text
5
nil	[string "global print; scroe = 1"]:1: variable 'scroe' not declared
```

You can also write `global<const> *` to make all undeclared globals read-only in a scope, which is a cheap guard against accidentally overwriting a library function. In 5.4 the word `global` is an ordinary name, so code that used it as a variable name must be renamed when moving to 5.5.

## 2.9 The global table, `_ENV` and `_G`

Globals are not magic. Every chunk is compiled with an upvalue named `_ENV`, a table, and every free name `x` is really `_ENV.x`. By default `_ENV` is the global table, which is also available as the global `_G`. This means you can change which table a piece of code sees as its globals, which is the basis of sandboxing (Chapter 16):

```lua
local env = { print = print, greeting = "hi from a custom environment" }
local chunk = load("print(greeting)", "demo", "t", env)
chunk()
print(_G.print == print)
```

Output:

```text
hi from a custom environment
true
```

## 2.10 Under the hood: values and references

Inside the interpreter every Lua value is a small fixed-size record holding a type tag and either the value itself or a pointer to it. This one fact explains a lot of Lua's behaviour:

| Kind | Stored as | Assignment and argument passing | Equality `==` |
| --- | --- | --- | --- |
| `nil`, booleans, numbers | the value itself | copies the value | compares values |
| strings | a pointer to an immutable, usually interned string | copies the pointer, but strings never change, so it behaves like a copy | compares contents (short strings by pointer) |
| tables, functions, userdata, threads | a pointer to a heap object | copies the pointer: both names see the same object | compares identity |

So a function can change a table you pass it, but it cannot change your number or string:

```lua
local function bump(n, t, s)
  n = n + 1             -- changes only the parameter
  t.count = t.count + 1 -- changes the shared table
  s = s .. "!"          -- builds a new string; the caller's is untouched
end
local n, t, s = 1, { count = 1 }, "hi"
bump(n, t, s)
print(n, t.count, s)
```

Output:

```text
1	2	hi
```

Short strings (up to 40 bytes in the reference implementation) are *interned*: Lua keeps one copy of each distinct short string, so comparing two of them or using one as a table key is as cheap as comparing pointers. Longer strings are hashed and compared by content only when needed. This is why using strings as identifiers, for example `entity.state == "attacking"`, is fast in Lua, where in some languages it would be slow.

## 2.11 Number pitfalls

Numbers cause more subtle bugs than any other type, because integers and floats look alike but behave differently at the edges.

```lua
print(math.floor(3.7), math.type(math.floor(3.7)))   -- floor returns an integer if it can
print(0.1 + 0.2 == 0.3, math.abs((0.1 + 0.2) - 0.3) < 1e-9)
print(1 // 0.0, -1 // 0.0, 0/0 ~= 0/0)                 -- float division by zero
print((pcall(function() return 1 // 0 end)))           -- integer division by zero is an error
print(math.maxinteger + 1.0 == math.maxinteger + 1.0)  -- float arithmetic does not wrap
print(tonumber("ff", 16), tonumber("777", 8), tonumber("z", 36))
print(tonumber("  42  "), tonumber("4 2"), tonumber("0x1p-2"))
print(string.format("%.0f", 2.5), string.format("%.0f", 3.5))   -- banker's rounding in C
```

Output:

```text
3	integer
false	true
inf	-inf	true
false
true
255	511	35
42	nil	0.25
2	4
```

Rules to take away:

- **Never compare floats for exact equality** after arithmetic. Compare with a tolerance, or keep values as integers (for example, store money in cents and game positions in whole tiles or fixed-point units).
- **Integer division and modulo by zero raise errors; float division gives `inf` or `nan`.** If a divisor can be zero, check it first. The error text differs between versions: Lua 5.4 says "attempt to perform 'n//0'" and Lua 5.5 says "attempt to divide by zero", which is why the listing prints only `false`.
- **NaN is the only value not equal to itself.** `x ~= x` is the standard test for NaN.
- **`string.format("%.0f")` uses the C library's rounding,** which rounds halves to even. For "round half up", use `math.floor(x + 0.5)`.
- **`tonumber` accepts a base from 2 to 36,** which makes parsing hex colours and binary flags easy, and returns `nil` for anything malformed rather than raising an error.

A common game example is turning a hex colour such as `"#ff8800"` into normalised components:

```lua
local function hex_colour(s)
  local r, g, b = s:match("^#(%x%x)(%x%x)(%x%x)$")
  if not r then return nil, "bad colour: " .. s end
  return tonumber(r, 16) / 255, tonumber(g, 16) / 255, tonumber(b, 16) / 255
end
local r, g, b = hex_colour("#ff8800")
print(("%.3f %.3f %.3f"):format(r, g, b))
print(hex_colour("orange"))
```

Output:

```text
1.000 0.533 0.000
nil	bad colour: orange
```

The listing formats the components with `%.3f` because Lua 5.4 and 5.5 print some floats with different numbers of digits (Section 12.3).

## 2.12 Summary

- Lua has eight types. Values carry types; variables do not.
- Only `false` and `nil` are false in conditions.
- Numbers are integers or floats; `/` and `^` give floats, `//` floors.
- Use `local` by default. Use `<const>` for constants and `<close>` for cleanup.
- In Lua 5.5, `global` declarations turn undeclared names into compile errors.
- Globals live in the table `_ENV`, normally the same as `_G`.

## Exercises

1. Predict, then check, the output of `print(1 == 1.0, math.type(2^2), 7 // -2, 7 % -2)`.
2. Write a function `kind(v)` that returns `"integer"`, `"float"` or `type(v)` for any value.
3. Explain why `if 0 then print("yes") end` prints `yes`, and rewrite it to test for zero.
4. Write a 5.5 chunk that declares only the globals it needs, and show that a misspelt `prnit` is rejected at compile time.
5. Use `load` with a custom environment to run the code `x = 1` and show that it does not create a global `x` in `_G`.
6. Write `safe_idiv(a, b)` that returns `a // b`, or `nil` and an error message when `b` is zero, for both integer and float arguments.
7. Write `is_nan(x)` and `is_integer_valued(x)`, which is true for `3` and `3.0` but false for `3.5`, `"3"` and NaN.
