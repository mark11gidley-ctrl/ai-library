# The Lua Handbook: Scripting, Games and Embedding

Dec 22, 2026 · @Mark Gidley

## Preface

Lua is a small, fast scripting language built to live inside other programs. It is the language behind game logic in LÖVE and Defold, the configuration language of Neovim, the scripting layer of countless commercial engines and tools, and the ancestor of Roblox's Luau. This book teaches you to write Lua well, and then to use it where it matters most: games, mods, tools and embedded scripting.

It belongs to the Coding section of this library. It assumes you can already program a little, in any language. *Programming Fundamentals with Python* covers that ground if you need it, and *How Computers Work, with C* is useful background for Chapter 14, where Lua meets C.

### Who it is for

1. **Game developers** who want to script with LÖVE or Defold, write Roblox experiences, or add a scripting layer to their own engine.
2. **Modders and tool users** who meet Lua in a game's mod folder, in Neovim, in a window manager or a network tool, and want to understand what they are editing.
3. **Programmers from other languages** who want a precise, fast path through what makes Lua different: tables, metatables, closures, coroutines and the C API.

### Which Lua

The current release is **Lua 5.5** (5.5.0 shipped in December 2025; 5.5.1 is the latest patch release). Lua 5.4 had its final release, 5.4.9, in August 2026. This book teaches Lua 5.5 and points out every place where it differs from 5.4, because a lot of software you will meet still embeds 5.4. Where an environment uses an older dialect, such as LuaJIT (Lua 5.1 plus extensions) in LÖVE, or Luau in Roblox, the chapter on that environment says what changes.

### How the examples were checked

Every Lua example that can run in a plain interpreter, in every chapter and in the exercise solutions, was run before publication, on two interpreters:

- **Lua 5.5**, the runtime bundled in the lupa 2.9 package;
- **Lua 5.4.6**, the standalone interpreter.

Where a listing shows output, that output is what the interpreter printed. Examples that use 5.5-only syntax are marked and were run on 5.5 only. The C examples in Chapter 14 were compiled with GCC against the Lua 5.4 headers and run. A few listings cannot run in a plain interpreter because they need LÖVE, Defold, Roblox Studio or Neovim. Each of those is marked "not run" in its first line, and the text says so.

### How to read it

Chapters 1 to 6 are the language core. Read them in order if Lua is new to you. Chapters 7 to 11 cover the features that give Lua its power: metatables, objects, modules, error handling and coroutines. Chapters 12 and 13 cover the standard library and performance. Chapters 14 to 16 take Lua into the world: the C API, game engines, and tools and mods.

Each chapter ends with exercises. Full solutions are in Appendix A. Try each exercise before you look; the struggle is where the learning happens.

### The running project: Skirmish

Through the book you build **Skirmish**, a small turn-based arena game. It starts as a few tables in Chapter 5 and grows a vector type, entity classes, modules, tests, coroutine-driven enemy scripts, save files, a C host, a LÖVE front end and finally a sandboxed mod loader. Each chapter adds one piece, using that chapter's ideas, so by the end you have built the skeleton of a real moddable game.

### Conventions

- Code is in monospace. A line `Output:` followed by a box shows exactly what the code prints.
- `-->` in a comment shows the value an expression produces, as in `print(2^10) --> 1024.0`.
- "5.5 only" marks a feature that Lua 5.4 does not have.


## Chapter 1: Getting Started

Lua is easy to install, starts in milliseconds and fits in a few hundred kilobytes. By the end of this chapter you will have a working interpreter, know how to use its interactive prompt, and have written and run your first script.

### 1.1 What Lua is, and why it looks the way it does

Lua was created in 1993 at PUC-Rio, the Pontifical Catholic University of Rio de Janeiro, by Roberto Ierusalimschy, Luiz Henrique de Figueiredo and Waldemar Celes. Its name is Portuguese for "moon". It was designed from the start as an *extension language*: a language you embed in a larger program written in C or C++, so users can configure and script it without recompiling. Four design goals follow from that, and they explain most of what you will see in this book:

| Goal | What it means for you |
| --- | --- |
| Small | The whole interpreter is about 30,000 lines of ANSI C. It embeds anywhere: games, routers, cameras, editors. |
| Portable | It builds with any standard C compiler, with no platform-specific code in the core. |
| Fast | Lua is among the fastest dynamic language interpreters, and LuaJIT is faster still. |
| Simple, with powerful mechanisms | Instead of many features, Lua gives a few general ones (tables, metatables, closures, coroutines) from which you build what you need. |

The last point matters most. Lua has no built-in classes, but you can build classes in ten lines (Chapter 8). It has one data structure, the table, which serves as array, dictionary, object, module and namespace (Chapter 5). Learning Lua is mostly learning to combine a handful of mechanisms well.

### 1.2 Installing Lua

You have three options, in rough order of convenience:

1. **A package manager.** On Debian or Ubuntu, `sudo apt install lua5.4` installs Lua 5.4 as the command `lua5.4`. On macOS with Homebrew, `brew install lua` installs the newest release. On Windows, use a package such as the one in Scoop or MSYS2, or a prebuilt binary from the LuaBinaries project.
2. **Build from source.** The official source is on [lua.org/download.html](https://www.lua.org/download.html). On Linux or macOS, unpack the archive and run `make` then `make install`. The build takes seconds because Lua is small.
3. **Use an engine that bundles Lua.** LÖVE, Defold, Neovim and Roblox Studio each carry their own Lua. You do not need a separate install to script them, but you do need to know which dialect they use (Chapters 15 and 16).

Check your install:

```text
$ lua -v
Lua 5.5.1  Copyright (C) 1994-2026 Lua.org, PUC-Rio
```

Your version line may differ. Package managers often lag the newest release, so do not be surprised to see 5.4. Everything in Chapters 1 to 13 works on 5.4 except the few features marked "5.5 only".

### 1.3 The interactive prompt

Run `lua` with no arguments and you get a REPL, a read-eval-print loop:

```text
$ lua
Lua 5.5.1  Copyright (C) 1994-2026 Lua.org, PUC-Rio
> 1 + 2
3
> "hello" .. " world"
hello world
> x = 10
> x * 2
20
```

Type an expression and the REPL prints its value. Type a statement, such as an assignment, and it runs it silently. Exit with `os.exit()` or Ctrl-D (Ctrl-Z then Enter on Windows). The REPL is the fastest way to check how something behaves, and you should keep one open while you read.

### 1.4 Your first script

Save this as `hello.lua`:

```lua
-- hello.lua: the traditional first program
print("Hello, Lua!")

local name = "Mark"
print("Welcome, " .. name .. ".")
```

Output:

```text
Hello, Lua!
Welcome, Mark.
```

Run it with `lua hello.lua`. Three things are worth noticing already:

- `--` starts a comment that runs to the end of the line. A long comment is written `--[[ ... ]]` and can span many lines.
- `..` is the string concatenation operator. Lua does not use `+` for strings.
- `local` declares a variable visible only in the current block. Without `local`, a variable is global. You will use `local` almost everywhere, for reasons Chapter 2 explains.

There are no semicolons needed and no `main` function. A Lua file is a *chunk*: a sequence of statements run from top to bottom.

### 1.5 Command-line options and script arguments

The standalone interpreter takes a few options you will use often:

| Command | Effect |
| --- | --- |
| `lua script.lua a b` | Run the script with arguments `a` and `b`. |
| `lua -e "print(42)"` | Run a string of code. |
| `lua -i script.lua` | Run the script, then enter the REPL with its globals in place. |
| `lua -l mod` | Load the module `mod` before running (Chapter 9). |
| `lua -` | Read the program from standard input. |

Arguments arrive in a global table called `arg`. `arg[0]` is the script name and `arg[1]`, `arg[2]` and so on are the arguments. The script also receives them as `...`, the vararg expression (Chapter 4). The following script prints them; it is not run here because it needs command-line arguments.

```lua
-- not run: needs command-line arguments
-- args.lua: run as  lua args.lua red green
print("script:", arg[0])
for i = 1, #arg do
  print(i, arg[i])
end
```

On Linux and macOS you can make a script directly executable with a "shebang" line, `#!/usr/bin/env lua`, as its first line, and `chmod +x`. Lua skips a first line that starts with `#`.

### 1.6 Editors and tools

Any text editor works. Three tools make Lua much more pleasant:

- **lua-language-server** (LuaLS) gives completion, go-to-definition, type checking through annotations and diagnostics in VS Code, Neovim and most other editors. It understands LÖVE and other libraries through add-ons.
- **StyLua** formats code consistently, like gofmt or Black.
- **Luacheck** or **Selene** finds unused variables, accidental globals and other mistakes before you run the code.

LuaLS annotations are comments, so they cost nothing at run time and work in every Lua version:

```lua
---@param name string
---@return string
local function greet(name)
  return "Hello, " .. name
end
print(greet("annotations"))
```

Output:

```text
Hello, annotations
```

### 1.7 How Lua runs your code

When you run a script, Lua does two things. First it *compiles* the source into bytecode for a register-based virtual machine. Then it *executes* that bytecode. Compiling is so fast that you rarely notice it. The `luac` tool compiles ahead of time and can list the bytecode with `luac -l`, which is a good way to see what the machine really does, as you will in Chapter 13.

Because the compiler runs first, a syntax error anywhere in a file stops the whole file before any of it runs. A runtime error, such as calling a `nil` value, stops at the line where it happens.

### 1.8 Summary

- Lua is a small, portable, fast extension language built around a few general mechanisms.
- Install it from a package manager, build it from source, or use the copy inside your engine.
- Use the REPL to experiment, and run scripts with `lua file.lua`.
- `--` starts a comment, `..` joins strings, and `local` makes a variable local.

### Exercises

1. Install Lua and print its version from inside Lua using the global `_VERSION`.
2. Write a script that prints the numbers 1 to 5, each on its own line, using a `for` loop.
3. Write a script `greet.lua` that greets the name given as its first argument, or "stranger" if none is given. (Hint: `arg[1] or "stranger"`.)
4. Find out what happens when you run a file that has a syntax error on its last line but a `print` on its first. Explain the result using Section 1.7.


## Chapter 2: Values, Types and Variables

Lua is dynamically typed: variables have no types, values do. There are exactly eight basic types. This chapter covers each of them, how variables and scope work, and the Lua 5.5 change to global variables that you should adopt from day one.

### 2.1 The eight types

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

### 2.2 nil and booleans: what counts as true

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

### 2.3 Numbers: integers and floats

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

### 2.4 Strings, briefly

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

### 2.5 Variables, assignment and scope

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

### 2.6 Why locals beat globals

Prefer locals for three reasons:

1. **Correctness.** A misspelt global name silently reads `nil` or creates a new global. A local misspelling is caught by linters, and in Lua 5.5 by the compiler when you use global declarations (Section 2.8).
2. **Speed.** Locals live in VM registers. A global is a lookup in a table every time you use it.
3. **Clarity.** A local's scope is visible in the source; a global can be changed from anywhere.

A common idiom caches frequently used globals in locals at the top of a file: `local insert = table.insert`.

### 2.7 Constants and to-be-closed variables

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

### 2.8 Global declarations (5.5 only)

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

### 2.9 The global table, `_ENV` and `_G`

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

### 2.10 Summary

- Lua has eight types. Values carry types; variables do not.
- Only `false` and `nil` are false in conditions.
- Numbers are integers or floats; `/` and `^` give floats, `//` floors.
- Use `local` by default. Use `<const>` for constants and `<close>` for cleanup.
- In Lua 5.5, `global` declarations turn undeclared names into compile errors.
- Globals live in the table `_ENV`, normally the same as `_G`.

### Exercises

1. Predict, then check, the output of `print(1 == 1.0, math.type(2^2), 7 // -2, 7 % -2)`.
2. Write a function `kind(v)` that returns `"integer"`, `"float"` or `type(v)` for any value.
3. Explain why `if 0 then print("yes") end` prints `yes`, and rewrite it to test for zero.
4. Write a 5.5 chunk that declares only the globals it needs, and show that a misspelt `prnit` is rejected at compile time.
5. Use `load` with a custom environment to run the code `x = 1` and show that it does not create a global `x` in `_G`.


## Chapter 3: Expressions and Control Flow

Lua's control structures are few and conventional: `if`, `while`, `repeat`, two kinds of `for`, `break` and `goto`. Its operators hold two surprises worth learning early: `and`/`or` return operands rather than booleans, and `~=` means "not equal".

### 3.1 Operators

| Kind | Operators |
| --- | --- |
| Arithmetic | `+  -  *  /  //  %  ^`  and unary `-` |
| Bitwise (integers) | `&  \|  ~  <<  >>` and unary `~` (not) |
| Comparison | `==  ~=  <  <=  >  >=` |
| Logical | `and  or  not` |
| Concatenation | `..` |
| Length | `#` |

Precedence, from lowest to highest: `or`; `and`; comparisons; `|`; `~`; `&`; shifts; `..`; `+ -`; `* / // %`; unary operators (`not # - ~`); `^`. Two operators are right-associative: `..` and `^`. So `2^3^2` is `2^9 = 512.0`, and `-2^2` is `-(2^2) = -4.0`. When in doubt, use parentheses.

Comparisons never convert between strings and numbers: `1 == "1"` is false, and `1 < "2"` is an error. Strings compare by byte value, so `"Z" < "a"` is true.

### 3.2 `and`, `or` and `not`

`and` and `or` short-circuit, and they return one of their operands:

- `a and b` returns `a` if `a` is false or `nil`, otherwise `b`.
- `a or b` returns `a` if `a` is true (not `false` or `nil`), otherwise `b`.

This gives two idioms you will see everywhere:

```lua
local function greet(name)
  name = name or "stranger"          -- default value
  return "hello, " .. name
end
print(greet(), greet("Ada"))

local n = 7
local parity = (n % 2 == 0) and "even" or "odd"   -- ternary idiom
print(parity)
print(not nil, not 0)
```

Output:

```text
hello, stranger	hello, Ada
odd
true	false
```

The ternary idiom `c and x or y` has one trap: if `x` is `false` or `nil`, you get `y` even when `c` is true. Use an `if` statement when `x` can be false.

### 3.3 `if`

```lua
local function classify(temp)
  if temp < 0 then
    return "freezing"
  elseif temp < 15 then
    return "cold"
  elseif temp < 25 then
    return "mild"
  else
    return "hot"
  end
end
print(classify(-3), classify(10), classify(20), classify(31))
```

Output:

```text
freezing	cold	mild	hot
```

Note `elseif`, written as one word. Lua has no `switch` statement; a chain of `elseif`, or a table of functions keyed by case (Chapter 5), does the job.

### 3.4 `while` and `repeat`

`while` tests before each iteration. `repeat ... until` tests after, so its body always runs at least once, and its condition can see locals declared inside the body:

```lua
local i = 1
while i <= 3 do
  io.write(i, " ")
  i = i + 1
end
print()

local tries = 0
repeat
  tries = tries + 1
  local done = tries * tries > 10   -- local visible in the until condition
until done
print("tries:", tries)
```

Output:

```text
1 2 3 
tries:	4
```

### 3.5 Numeric `for`

`for v = start, stop, step do ... end` counts from `start` to `stop` inclusive. The step defaults to 1 and may be negative. The three expressions are evaluated once, before the loop starts. The loop variable is local to the loop, and in Lua 5.5 it is read-only: assigning to it is a compile error. (In 5.4 assigning to it was allowed but did not change the iteration.)

```lua
for i = 1, 5 do io.write(i, " ") end
print()
for i = 10, 1, -3 do io.write(i, " ") end
print()
for x = 0, 1, 0.25 do io.write(tostring(x), " ") end
print()
```

Output:

```text
1 2 3 4 5 
10 7 4 1 
0.0 0.25 0.5 0.75 1.0 
```

If both `start` and `step` are integers, the loop is an integer loop; otherwise all three values are converted to floats, which is why the last loop printed `0.0`. The listing passes the float through `tostring` because Lua 5.4's `io.write` prints a float such as `0.0` as `0`, while 5.5 and `tostring` keep the `.0`.

### 3.6 Generic `for` and iterators

The generic `for` walks any sequence of values produced by an *iterator*. The standard library provides two for tables:

- `ipairs(t)` yields `1, t[1]`, `2, t[2]`, and so on, stopping at the first `nil`.
- `pairs(t)` yields every key-value pair in the table, in no particular order.

```lua
local colours = { "red", "green", "blue" }
for i, c in ipairs(colours) do
  print(i, c)
end

local stock = { apples = 3 }
for name, count in pairs(stock) do
  print(name, count)
end
```

Output:

```text
1	red
2	green
3	blue
apples	3
```

Never depend on the order of `pairs`. If you need an order, collect the keys into an array and sort it (Chapter 5). Chapter 4 shows how to write your own iterators.

### 3.7 `break`, `goto` and `continue`

`break` leaves the innermost loop. Lua has no `continue` statement; the idiom is a `goto` to a label at the end of the loop body:

```lua
for i = 1, 6 do
  if i % 2 == 0 then goto continue end
  io.write(i, " ")
  ::continue::
end
print()

for i = 1, 100 do
  if i * i > 50 then
    print("first square over 50 is", i * i)
    break
  end
end
```

Output:

```text
1 3 5 
first square over 50 is	64
```

`goto` jumps to a visible label (`::name::`) in an enclosing block. It cannot jump into a block or into the scope of a local. Use it sparingly: for `continue`, and occasionally to break out of nested loops.

### 3.8 Integer and bitwise tricks

Bitwise operators work on integers. A float with an exact integer value is converted; anything else is an error.

```lua
local FLAG_VISIBLE, FLAG_SOLID, FLAG_ENEMY = 1, 2, 4
local flags = FLAG_VISIBLE | FLAG_ENEMY
print(flags, flags & FLAG_SOLID ~= 0, flags & FLAG_ENEMY ~= 0)
print(1 << 10, 0xff >> 4, 5 ~ 3, ~0)
```

Output:

```text
5	false	true
1024	15	6	-1
```

Bit flags like these are a compact way to store several booleans on a game entity. Notice that binary `~` is exclusive-or, while `~=` is inequality.

### 3.9 Project: Skirmish, a dice roll

Before Skirmish has entities, it needs dice. This short script uses only this chapter's ideas. A fixed seed makes the output repeatable; the numbers your interpreter shows may differ, because Lua does not promise the same random sequence across versions, so this listing does not show output.

```lua
math.randomseed(42)
local function roll(sides) return math.random(1, sides) end

local hits, rolls = 0, 0
repeat
  rolls = rolls + 1
  local r = roll(20)
  if r >= 11 then hits = hits + 1 end
until rolls == 10
print(("%d hits out of %d rolls"):format(hits, rolls))
```

### 3.10 Summary

- `~=` is "not equal". Comparisons never convert between strings and numbers.
- `and`/`or` return operands: `x or default` and `c and a or b` are standard idioms.
- Loops: `while`, `repeat ... until`, numeric `for`, and generic `for` with `ipairs` or `pairs`.
- Lua has no `continue` or `switch`; use `goto continue` and `elseif` chains or tables.

### Exercises

1. Print every number from 1 to 30, but print "Fizz" for multiples of 3, "Buzz" for multiples of 5 and "FizzBuzz" for both.
2. Write a loop that sums the integers from 1 to 1000 that are divisible by 3 or 7.
3. Show with a short program why `c and false or "fallback"` misbehaves, and fix it with `if`.
4. Use bit flags to store four abilities (fly, swim, climb, burrow) for a creature, then print which abilities it has.
5. Write a nested loop that finds the first pair (a, b) with 1 ≤ a < b ≤ 20 and a² + b² = 15², and leaves both loops with `goto`.


## Chapter 4: Functions and Closures

Functions in Lua are first-class values: you can store them in variables and tables, pass them as arguments and return them from other functions. Combined with lexical scoping, this gives *closures*, the single most useful idea in Lua after tables.

### 4.1 Defining and calling functions

```lua
-- not run: the last line raises an error on purpose
local function area(w, h)
  return w * h
end

local perimeter = function(w, h)   -- the same thing, as an expression
  return 2 * (w + h)
end

print(area(3, 4), perimeter(3, 4))
print(area(3))   -- a missing argument is nil, so this would fail...
```

The last line raises an error, because `h` is `nil` and `3 * nil` is not allowed, which is why the listing is marked as not run. Lua never checks argument counts: missing arguments become `nil`, and extra arguments are discarded. A function that should accept optional arguments gives them defaults with `or`:

```lua
local function area(w, h)
  h = h or w        -- a square if only one side is given
  return w * h
end
print(area(3, 4), area(3))
```

Output:

```text
12	9
```

`local function f` is shorthand for `local f; f = function ... end`. The difference from `local f = function` matters for recursion: in the first form the function can refer to itself by name.

Two call shortcuts exist for a single argument that is a string literal or a table constructor: `print "hi"` and `f{ x = 1 }`. The second is the basis of "named arguments" in Lua APIs.

### 4.2 Multiple results

A function can return several values. How many of them you receive depends on where the call appears:

```lua
local function minmax(t)
  local lo, hi = math.huge, -math.huge
  for _, v in ipairs(t) do
    if v < lo then lo = v end
    if v > hi then hi = v end
  end
  return lo, hi
end

local a, b = minmax({ 4, 9, 1, 7 })
print(a, b)
print(minmax({ 5, 2 }))           -- all results passed on
print(minmax({ 5, 2 }), "end")     -- not last in the list: truncated to one
print((minmax({ 5, 2 })))          -- parentheses force exactly one
local t = { minmax({ 3, 8 }) }      -- all results go into the table
print(#t)
```

Output:

```text
1	9
2	5
2	end
2
2
```

The rule: a call that is the **last** expression in a list (of arguments, of a table constructor, of a `return`, or of the right side of an assignment) keeps all its results. Anywhere else it is cut to one. Wrapping a call in parentheses always cuts it to one.

### 4.3 Variadic functions

`...` in a parameter list accepts any number of extra arguments. Inside the function, `...` is an expression that yields them. `select("#", ...)` counts them, including `nil`s, and `table.pack(...)` collects them in a table with a field `n`:

```lua
local function sum(...)
  local total = 0
  for _, v in ipairs({ ... }) do total = total + v end
  return total
end
print(sum(), sum(1, 2, 3))

local function describe(...)
  local args = table.pack(...)
  return ("%d args, the second is %s"):format(args.n, tostring(args[2]))
end
print(describe("a", nil, "c"))
print(select(2, "a", "b", "c"))   -- everything from the 2nd argument on
```

Output:

```text
0	6
3 args, the second is nil
b	c
```

Use `table.pack` or `select("#", ...)` rather than `#{...}` whenever `nil` can appear among the arguments, because `#` is unreliable on tables with holes (Chapter 5).

Lua 5.5 lets you name the vararg table directly in the parameter list, `function f(...args)`. The name refers to a read-only table that holds the extra arguments, with its count in `args.n`, so `table.pack` is no longer needed:

```lua
-- 5.5 only
local function count(...args)
  return args.n, args[1]
end
print(count("x", "y", nil))
```

Output:

```text
3	x
```

### 4.4 Functions as values

Because functions are values, you can pass them to other functions. A function that takes or returns functions is a *higher-order function*:

```lua
local function map(t, f)
  local out = {}
  for i, v in ipairs(t) do out[i] = f(v) end
  return out
end

local function filter(t, pred)
  local out = {}
  for _, v in ipairs(t) do
    if pred(v) then out[#out + 1] = v end
  end
  return out
end

local squares = map({ 1, 2, 3, 4 }, function(x) return x * x end)
local evens = filter(squares, function(x) return x % 2 == 0 end)
print(table.concat(squares, ","), table.concat(evens, ","))

local words = { "pear", "Fig", "apple" }
table.sort(words, function(a, b) return a:lower() < b:lower() end)
print(table.concat(words, " "))
```

Output:

```text
1,4,9,16	4,16
apple Fig pear
```

### 4.5 Closures and upvalues

A function defined inside another function can use the outer function's locals. Those captured variables are called *upvalues*, and the function together with its upvalues is a *closure*. The captured variables live as long as the closure does, even after the outer function returns:

```lua
local function counter()
  local n = 0
  return function()
    n = n + 1
    return n
  end
end

local c1, c2 = counter(), counter()
print(c1(), c1(), c1())
print(c2())          -- c2 has its own n
```

Output:

```text
1	2	3
1
```

Each call to `counter` creates a fresh `n`, so each closure has private state. This is how Lua does encapsulation without classes. Closures capture *variables*, not values: two closures created in the same scope share the same variable. Each iteration of a `for` loop creates a new loop variable, so closures made in a loop each get their own copy:

```lua
local fns = {}
for i = 1, 3 do
  fns[i] = function() return i end
end
print(fns[1](), fns[2](), fns[3]())
```

Output:

```text
1	2	3
```

### 4.6 Writing iterators with closures

A generic `for` calls an iterator function repeatedly until it returns `nil`. A closure makes an easy iterator because it can remember where it is:

```lua
local function range(n, step)
  step = step or 1
  local i = 0
  return function()
    i = i + step
    if i <= n then return i end
  end
end

for v in range(10, 3) do io.write(v, " ") end
print()
```

Output:

```text
3 6 9 
```

The full protocol is `for vars in f, s, init do`: Lua calls `f(s, control)` on each step, where `control` is the previous first value. Stateless iterators such as `ipairs` use this to avoid allocating a closure. Since 5.4, a fourth value can be a to-be-closed object, closed when the loop ends early.

### 4.7 Recursion and proper tail calls

A call of the form `return f(args)` is a *tail call*. Lua implements proper tail calls: the caller's stack frame is reused, so tail recursion runs in constant stack space and never overflows:

```lua
local function count_down(n)
  if n == 0 then return "done" end
  return count_down(n - 1)       -- a tail call: no stack growth
end
print(count_down(1000000))
```

Output:

```text
done
```

`return 1 + f(x)` and `return (f(x))` are not tail calls, because work remains after `f` returns. Tail calls make state machines natural: each state is a function that tail-calls the next.

### 4.8 Memoisation, a closure pattern

```lua
local function memoize(f)
  local cache = {}
  return function(n)
    local v = cache[n]
    if v == nil then
      v = f(n)
      cache[n] = v
    end
    return v
  end
end

local fib
fib = memoize(function(n)
  if n < 2 then return n end
  return fib(n - 1) + fib(n - 2)
end)
print(fib(80))
```

Output:

```text
23416728348467685
```

Without the cache this would take longer than the age of the universe; with it, 80 calls.

### 4.9 Summary

- Functions are values. Missing arguments are `nil`; extra ones are dropped.
- Only a call in the last position of a list keeps all its results.
- `...` accepts variable arguments; use `table.pack` or, in 5.5, `...name`.
- Closures capture variables, giving private state and easy iterators.
- `return f(x)` is a proper tail call and uses no extra stack.

### Exercises

1. Write `compose(f, g)` that returns a function computing `f(g(x))`.
2. Write `reduce(t, f, init)` and use it to compute the product of `{1, 2, 3, 4, 5}`.
3. Write an iterator `chars(s)` that yields each character of a string with its position.
4. Write `once(f)`, which returns a function that calls `f` the first time and returns the same result on every later call without calling `f` again.
5. Explain why `local f = function(n) return n == 0 and 1 or n * f(n-1) end` fails, and fix it two ways.


## Chapter 5: Tables, the One Data Structure

Lua has exactly one data structure, and it is enough. A table is an associative array: a collection of key-value pairs where keys can be any value except `nil` and NaN. With it you build arrays, dictionaries, sets, records, objects, modules, queues and graphs. Understanding tables well is understanding Lua.

### 5.1 Creating and using tables

```lua
local t = {}                 -- an empty table
t["name"] = "Pip"
t.hp = 12                    -- t.hp is sugar for t["hp"]
t[1] = "first"
t[true] = "a boolean key works too"
print(t.name, t["hp"], t[1], t[true])
print(t.missing)             -- absent keys read as nil
t.hp = nil                   -- assigning nil removes the key
print(t.hp)
```

Output:

```text
Pip	12	first	a boolean key works too
nil
nil
```

The constructor syntax fills a table at once. Positional items get consecutive integer keys starting at **1**; `name = value` sets a string key; `[expr] = value` sets any key:

```lua
local enemy = {
  "goblin", "sword",            -- [1] and [2]
  hp = 7, speed = 3,
  ["max-hp"] = 7,               -- keys that are not valid names need brackets
  [10] = "tenth",
}
print(enemy[1], enemy[2], enemy.hp, enemy["max-hp"], enemy[10])
```

Output:

```text
goblin	sword	7	7	tenth
```

Tables are **reference** values. Assigning a table to another variable does not copy it; both names refer to the same table. Two separately constructed tables are never equal with `==`, even if their contents match.

```lua
local a = { 1, 2 }
local b = a
b[1] = 99
print(a[1], a == b, { 1 } == { 1 })
```

Output:

```text
99	true	false
```

### 5.2 Tables as arrays

An array in Lua is a table with keys `1, 2, ..., n`. Indexing starts at 1 by convention, and the standard library assumes it. The length operator `#` returns the number of elements of such a *sequence*:

```lua
local inv = { "rope", "lamp", "bread" }
print(#inv, inv[#inv])           -- length and last element
inv[#inv + 1] = "key"            -- append
table.insert(inv, "map")         -- append, the library way
table.insert(inv, 1, "coin")     -- insert at position 1, shifting the rest
print(table.concat(inv, ", "))
print(table.remove(inv), table.remove(inv, 1))   -- remove last, remove first
print(table.concat(inv, ", "))
```

Output:

```text
3	bread
coin, rope, lamp, bread, key, map
map	coin
rope, lamp, bread, key
```

**Holes break `#`.** If a table has `nil` values in the middle, `#` may return the position of *any* border (an index `n` where `t[n]` is non-nil and `t[n+1]` is nil). Never put `nil` in an array you intend to measure. If you need "empty slots", use a sentinel value such as `false`, or keep an explicit count in a field `n`.

### 5.3 Tables as dictionaries and sets

```lua
local prices = { sword = 30, shield = 25, potion = 5 }
prices.bow = 40

local names = {}
for item in pairs(prices) do names[#names + 1] = item end
table.sort(names)                          -- pairs has no order, so sort
for _, item in ipairs(names) do
  print(item, prices[item])
end

local seen = {}                            -- a set: keys with value true
for _, w in ipairs({ "a", "b", "a", "c", "b" }) do seen[w] = true end
local count = 0
for _ in pairs(seen) do count = count + 1 end
print("distinct:", count, seen.a, seen.z)
```

Output:

```text
bow	40
potion	5
shield	25
sword	30
distinct:	3	true	nil
```

`#` does not count dictionary entries; count them with a loop over `pairs`. Modifying existing fields or clearing them (assigning `nil`) during a `pairs` traversal is allowed, but adding *new* keys during traversal is not.

### 5.4 Nested tables and records

Tables can contain tables, which gives you records, matrices and trees:

```lua
local level = {
  name = "Cellar",
  size = { w = 8, h = 4 },
  tiles = {
    { "#", "#", "#" },
    { "#", ".", "#" },
  },
}
print(level.size.w * level.size.h, level.tiles[2][2])

-- a 2D grid built with loops
local grid = {}
for y = 1, 3 do
  grid[y] = {}
  for x = 1, 4 do grid[y][x] = (x + y) % 2 == 0 and "#" or "." end
end
for y = 1, 3 do print(table.concat(grid[y])) end
```

Output:

```text
32	.
#.#.
.#.#
#.#.
```

### 5.5 Copying and comparing

Because tables are references, copying means building a new table. A *shallow* copy copies the top-level keys; a *deep* copy recurses into nested tables:

```lua
local function shallow_copy(t)
  local c = {}
  for k, v in pairs(t) do c[k] = v end
  return c
end

local function deep_copy(t, seen)
  if type(t) ~= "table" then return t end
  seen = seen or {}
  if seen[t] then return seen[t] end      -- handles cycles
  local c = {}
  seen[t] = c
  for k, v in pairs(t) do c[deep_copy(k, seen)] = deep_copy(v, seen) end
  return c
end

local orig = { stats = { str = 5 } }
local s, d = shallow_copy(orig), deep_copy(orig)
orig.stats.str = 9
print(s.stats.str, d.stats.str)
```

Output:

```text
9	5
```

`table.move(src, from, to, dest, target)` copies a range of array elements efficiently, and `table.unpack(t, i, j)` returns elements as multiple values.

### 5.6 Sorting

`table.sort(t, comp)` sorts an array in place. The comparison function must be a strict "less than": it must return false for equal elements, or the sort may raise "invalid order function". It is not stable, so equal elements may change their relative order:

```lua
local heroes = {
  { name = "Ash", lvl = 3 },
  { name = "Bea", lvl = 5 },
  { name = "Cy",  lvl = 3 },
}
table.sort(heroes, function(a, b)
  if a.lvl ~= b.lvl then return a.lvl > b.lvl end   -- highest level first
  return a.name < b.name                            -- tie-break makes it deterministic
end)
for _, h in ipairs(heroes) do io.write(h.name, ":", h.lvl, " ") end
print()
```

Output:

```text
Bea:5 Ash:3 Cy:3 
```

### 5.7 Common structures

**Stack:** `t[#t+1] = v` to push, `table.remove(t)` to pop.

**Queue:** `table.remove(t, 1)` is O(n), so for a real queue use two indices:

```lua
local Queue = {}
function Queue.new() return { first = 1, last = 0 } end
function Queue.push(q, v) q.last = q.last + 1; q[q.last] = v end
function Queue.pop(q)
  if q.first > q.last then return nil end
  local v = q[q.first]
  q[q.first] = nil                 -- let the value be collected
  q.first = q.first + 1
  return v
end

local q = Queue.new()
Queue.push(q, "a"); Queue.push(q, "b"); Queue.push(q, "c")
print(Queue.pop(q), Queue.pop(q), Queue.pop(q), Queue.pop(q))
```

Output:

```text
a	b	c	nil
```

**Dispatch table:** a table of functions replaces a `switch` statement:

```lua
local commands = {
  attack = function(who) return who .. " attacks!" end,
  defend = function(who) return who .. " raises a shield." end,
}
local function run(cmd, who)
  local f = commands[cmd]
  if not f then return "unknown command: " .. cmd end
  return f(who)
end
print(run("attack", "Pip"))
print(run("dance", "Pip"))
```

Output:

```text
Pip attacks!
unknown command: dance
```

### 5.8 How tables work inside

Each table has two parts: an *array part* for integer keys 1..n stored contiguously, and a *hash part* for everything else. Lua moves keys between them as the table grows, so a table filled with `t[i] = v` for consecutive `i` is as compact and fast as an array in C. Lua 5.5 made the array part more compact still. Two practical consequences:

- Filling arrays in order, from 1 upwards, is the fast path.
- Creating many small tables has a cost (allocation and garbage collection). Chapter 13 shows when that matters.

### 5.9 Project: Skirmish begins

Skirmish starts as data. Each fighter is a record; the arena is an array of fighters. A turn picks the first living opponent and applies damage.

```lua
local fighters = {
  { name = "Pip",   hp = 20, atk = 5, team = "hero" },
  { name = "Grub",  hp = 12, atk = 4, team = "goblin" },
  { name = "Snag",  hp = 10, atk = 3, team = "goblin" },
}

local function first_enemy(of)
  for _, f in ipairs(fighters) do
    if f.team ~= of.team and f.hp > 0 then return f end
  end
end

local function turn(attacker)
  local target = first_enemy(attacker)
  if not target then return false end
  target.hp = math.max(0, target.hp - attacker.atk)
  print(("%s hits %s for %d (%d left)"):format(
    attacker.name, target.name, attacker.atk, target.hp))
  return true
end

for round = 1, 3 do
  for _, f in ipairs(fighters) do
    if f.hp > 0 then turn(f) end
  end
end
```

Output:

```text
Pip hits Grub for 5 (7 left)
Grub hits Pip for 4 (16 left)
Snag hits Pip for 3 (13 left)
Pip hits Grub for 5 (2 left)
Grub hits Pip for 4 (9 left)
Snag hits Pip for 3 (6 left)
Pip hits Grub for 5 (0 left)
Snag hits Pip for 3 (3 left)
```

It works, but every fighter is a loose bag of fields and the logic lives in free functions. Chapters 7 and 8 turn these records into proper objects.

### 5.10 Summary

- A table maps any non-nil key to a value. `t.k` is sugar for `t["k"]`.
- Arrays start at 1. `#` is reliable only for sequences without holes.
- `pairs` iterates everything in no order; `ipairs` iterates 1..n in order.
- Tables are references: copying needs a loop, and `==` compares identity.
- Use dispatch tables instead of `switch`, and two-index queues instead of `table.remove(t, 1)`.

### Exercises

1. Write `count_words(s)` that returns a table mapping each word in a sentence to how often it appears. (Use `s:gmatch("%a+")`, explained in Chapter 6.)
2. Write `invert(t)` that swaps keys and values.
3. Write `keys_sorted(t)` that returns the keys of a dictionary as a sorted array, and use it to print a price list in alphabetical order.
4. Write a `Set` with functions `union(a, b)`, `intersection(a, b)` and `tolist(s)`.
5. Extend the Skirmish loop so it stops as soon as one team has no living fighters, and prints the winning team.


## Chapter 6: Strings and Patterns

Strings in Lua are immutable sequences of bytes with a rich library attached. Lua does not use regular expressions; it has its own *patterns*, which are smaller, faster to implement and cover most everyday text processing. This chapter covers literals, the string library, formatting, patterns and UTF-8.

### 6.1 String literals

```lua
local a = "double quotes"
local b = 'single quotes'
local c = "escapes: tab[\t] newline[\\n] quote[\"] byte[\65] hex[\x42] unicode[\u{48}]"
local d = [[
long strings span lines
and ignore \escapes]]
local e = [==[a long string can contain ]] if you add equals signs]==]
print(a, b)
print(c)
print(d)
print(e)
```

Output:

```text
double quotes	single quotes
escapes: tab[	] newline[\n] quote["] byte[A] hex[B] unicode[H]
long strings span lines
and ignore \escapes
a long string can contain ]] if you add equals signs
```

A newline right after the opening `[[` is skipped. Long brackets are also how you write long comments: `--[[ ... ]]` or `--[==[ ... ]==]`.

### 6.2 The string library and method syntax

Every string has the `string` table as its metatable's `__index`, so string functions can be called as methods: `s:upper()` means `string.upper(s)`.

```lua
local s = "Hello, Lua"
print(#s, s:len(), s:upper(), s:lower())
print(s:sub(1, 5), s:sub(-3), s:sub(8))   -- negative indices count from the end
print(s:rep(2, " | "))
print(s:reverse())
print(s:byte(1), string.char(72, 105))
print(("x"):rep(3))   -- a literal needs parentheses to take a method
```

Output:

```text
10	10	HELLO, LUA	hello, lua
Hello	Lua	Lua
Hello, Lua | Hello, Lua
auL ,olleH
72	Hi
xxx
```

Indices are 1-based and inclusive, like arrays. `s:sub(i, j)` never fails: out-of-range indices are clamped.

### 6.3 Building strings efficiently

Because strings are immutable, `s = s .. piece` in a loop copies the whole string every time, which is O(n²). Collect pieces in a table and join them once with `table.concat`:

```lua
local parts = {}
for i = 1, 5 do
  parts[#parts + 1] = "item" .. i
end
print(table.concat(parts, ", "))
```

Output:

```text
item1, item2, item3, item4, item5
```

For a handful of pieces, `..` is fine. For hundreds or thousands, use a table.

### 6.4 Formatting

`string.format` follows C's `printf`, with a few additions. `%q` writes a value as a Lua literal that can be read back, which is useful for saving data:

```lua
print(string.format("%5d|%-5d|%05d", 42, 42, 42))
print(string.format("%.2f %e %g", math.pi, 12345.678, 0.0001))
print(string.format("%x %X %o", 255, 255, 8))
print(string.format("%s has %d hp", "Pip", 20))
print(string.format("%10s|%-10s|", "right", "left"))
print(string.format("%q", 'line one\nsays "hi"'))
print(("%d%%"):format(75))
```

Output:

```text
   42|42   |00042
3.14 1.234568e+04 0.0001
ff FF 10
Pip has 20 hp
     right|left      |
"line one\
says \"hi\""
75%
```

`%s` calls `tostring` on its argument, so it works with any value, including tables that have a `__tostring` metamethod (Chapter 7). `%d` requires a number with an exact integer value.

### 6.5 Patterns

Patterns are used by `string.find`, `string.match`, `string.gmatch` and `string.gsub`. The building blocks:

| Pattern item | Matches |
| --- | --- |
| `.` | any character |
| `%a %d %l %u %s %w %p %c %x` | letter, digit, lower, upper, space, alphanumeric, punctuation, control, hex digit |
| `%A %D %S ...` | the complement of each class |
| `[abc]`, `[a-z]`, `[^0-9]` | a set, a range, a complement set |
| `%x` for punctuation x | the literal character, e.g. `%.` or `%%` |
| `*  +  -  ?` | 0 or more (longest), 1 or more, 0 or more (shortest), optional |
| `^` and `$` | anchor at start and end |
| `( )` | a capture |
| `%1` | the text of capture 1 again |
| `%b()` | a balanced pair, e.g. matched parentheses |
| `%f[set]` | a frontier: the boundary where the set starts |

`%` is the escape character, not backslash. The magic characters that need escaping are `^$()%.[]*+-?`.

### 6.6 find, match, gmatch and gsub

```lua
local line = "hp=20; mp=7; name=Pip"
print(line:find("mp"))                    -- start and end positions
print(line:find(".", 1, true))            -- plain find: no pattern magic
print(line:match("hp=(%d+)"))             -- the capture
print(line:match("(%a+)=(%a+)$"))         -- two captures, anchored at the end
for key, value in line:gmatch("(%a+)=(%w+)") do
  io.write(key, "->", value, " ")
end
print()
print(("one two  three"):gsub("%s+", "_"))  -- the result and the count
print(("hello world"):gsub("(%w+)", "<%1>"))
print(("x = $x, y = $y"):gsub("%$(%a)", { x = 10, y = 20 }))   -- table replacement
print(("3 apples, 5 pears"):gsub("%d+", function(n) return n * 2 end))
```

Output:

```text
8	9
nil
20
name	Pip
hp->20 mp->7 name->Pip 
one_two_three	2
<hello> <world>	2
x = 10, y = 20	2
6 apples, 10 pears	2
```

`find` with the fourth argument `true` does a plain search. The second line returns `nil` because the line contains no full stop. `gsub` returns two values, the new string and the number of replacements, which matters if you pass its result straight into another function; wrap the call in parentheses to keep only the string.

Shortest and longest repetition differ in an important way:

```lua
local html = "<b>bold</b> and <i>italic</i>"
print(html:match("<(.*)>"))    -- greedy: as much as possible
print(html:match("<(.-)>"))    -- lazy: as little as possible
print(("f(a(b)c) g"):match("%b()"))
print(("THE (quick) fox"):gsub("%f[%a]%a+", function(w) return w:lower() end))
```

Output:

```text
b>bold</b> and <i>italic</i
b
(a(b)c)
the (quick) fox	3
```

### 6.7 Practical recipes

```lua
local function trim(s) return (s:gsub("^%s+", ""):gsub("%s+$", "")) end
local function split(s, sep)
  local out = {}
  for piece in (s .. sep):gmatch("(.-)" .. sep:gsub("%p", "%%%0")) do
    out[#out + 1] = piece
  end
  return out
end
local function starts_with(s, prefix) return s:sub(1, #prefix) == prefix end

print("[" .. trim("   padded   ") .. "]")
print(table.concat(split("a,b,,c", ","), "|"))
print(starts_with("lua_version", "lua_"))
```

Output:

```text
[padded]
a|b||c
true
```

`split` escapes punctuation in the separator with `gsub("%p", "%%%0")`, so separators such as `.` are treated literally. Keeping empty fields between consecutive separators matches what most CSV-like formats expect.

### 6.8 UTF-8

Lua strings are bytes, so `#` counts bytes, not characters. The `utf8` library handles UTF-8 encoded text:

```lua
local s = "naïve café"
print(#s, utf8.len(s))
for _, code in utf8.codes("été") do io.write(code, " ") end
print()
print(utf8.char(72, 228, 8364))
print(s:sub(1, utf8.offset(s, 4) - 1))     -- first three characters
```

Output:

```text
12	10
233 116 233 
Hä€
naï
```

`utf8.offset(s, n)` gives the byte position where the n-th character starts, which is what you need to slice by characters. Patterns work on bytes, so `.` matches one byte; `utf8.charpattern` matches one UTF-8 character.

### 6.9 Project: Skirmish combat log

Skirmish needs a readable combat log and a way to parse commands typed by a player. Both are string jobs:

```lua
local function parse_command(input)
  local verb, target = input:lower():match("^%s*(%a+)%s*(%a*)%s*$")
  if not verb then return nil, "could not parse: " .. input end
  return { verb = verb, target = target ~= "" and target or nil }
end

local log = {}
local function logf(fmt, ...) log[#log + 1] = fmt:format(...) end

for _, line in ipairs({ "Attack grub", "  DEFEND ", "cast fire!" }) do
  local cmd, err = parse_command(line)
  if cmd then
    logf("%-7s -> %s", cmd.verb, cmd.target or "(self)")
  else
    logf("error: %s", err)
  end
end
print(table.concat(log, "\n"))
```

Output:

```text
attack  -> grub
defend  -> (self)
error: could not parse: cast fire!
```

The `nil, message` return is the Lua convention for errors that callers are expected to handle. Chapter 10 compares it with raising errors.

### 6.10 Summary

- Strings are immutable bytes. Use `s:method()` syntax for the string library.
- Build large strings with a table and `table.concat`, not repeated `..`.
- `string.format` is `printf`; `%q` writes a value Lua can read back.
- Lua patterns use `%` for escapes and classes, `-` for lazy repetition, `%b` for balanced pairs.
- Use the `utf8` library when characters, not bytes, matter.

### Exercises

1. Write `capitalize(s)` that upper-cases the first letter of every word.
2. Write `is_identifier(s)` that returns true if `s` is a valid Lua name (a letter or underscore, then letters, digits or underscores).
3. Parse `"key1=val1;key2=val2"` into a table with `gmatch`.
4. Write `wrap(s, width)` that breaks text into lines no longer than `width` characters, breaking only at spaces.
5. Write `template(s, vars)` that replaces `${name}` in `s` with `vars.name`, leaving unknown names untouched.


## Chapter 7: Metatables and Metamethods

A metatable is an ordinary table that changes how another value behaves. Through it you can give tables arithmetic, comparison, custom printing, default values, read-only protection, and calling syntax. Metatables are the mechanism behind objects, inheritance, proxies and much of what makes Lua flexible.

### 7.1 setmetatable and getmetatable

Every table can have a metatable. `setmetatable(t, mt)` sets it and returns `t`; `getmetatable(t)` reads it. The fields of the metatable whose names start with two underscores are *metamethods*: functions (or tables) that Lua consults when an operation on `t` would otherwise fail or needs a decision.

```lua
local t = setmetatable({}, {
  __tostring = function(self) return "<a custom table>" end,
})
print(tostring(t))
print(getmetatable(t).__tostring ~= nil)
print(getmetatable("a string").__index == string)   -- strings share one metatable
```

Output:

```text
<a custom table>
true
true
```

From Lua code you can only set the metatables of tables. Other types (strings, userdata) get theirs from C code or the debug library.

### 7.2 Arithmetic and comparison metamethods

| Metamethod | Triggered by |
| --- | --- |
| `__add __sub __mul __div __mod __pow __unm __idiv` | `+ - * / % ^`, unary `-`, `//` |
| `__band __bor __bxor __shl __shr __bnot` | bitwise operators |
| `__concat` | `..` |
| `__len` | `#` |
| `__eq __lt __le` | `==`, `<`, `<=` (and `>`, `>=` by swapping operands) |
| `__call` | calling the table like a function |
| `__tostring`, `__name` | `tostring` and error messages |
| `__index`, `__newindex` | reading or writing absent keys |
| `__close` | a to-be-closed variable leaving scope |
| `__gc`, `__mode` | garbage collection (Chapter 13) |

For a binary operator, Lua checks the first operand for the metamethod, then the second. `__eq` is only called when both operands are tables (or both userdata) and are not already the same object.

Here is a small vector type for 2D positions, the kind every game needs:

```lua
local Vec2 = {}
Vec2.__index = Vec2

local function new(x, y) return setmetatable({ x = x, y = y }, Vec2) end

Vec2.__add = function(a, b) return new(a.x + b.x, a.y + b.y) end
Vec2.__sub = function(a, b) return new(a.x - b.x, a.y - b.y) end
Vec2.__mul = function(a, b)            -- vector * number or number * vector
  if type(a) == "number" then a, b = b, a end
  return new(a.x * b, a.y * b)
end
Vec2.__unm = function(a) return new(-a.x, -a.y) end
Vec2.__eq = function(a, b) return a.x == b.x and a.y == b.y end
Vec2.__tostring = function(a) return ("(%g, %g)"):format(a.x, a.y) end
Vec2.__len = function(a) return math.sqrt(a.x * a.x + a.y * a.y) end

local p = new(1, 2) + new(3, 4)
print(p, 2 * p, -p, p == new(4, 6), #new(3, 4))
```

Output:

```text
(4, 6)	(8, 12)	(-4, -6)	true	5.0
```

### 7.3 `__index`: inheritance of fields

When you read a key that is **absent** from a table, Lua checks the metatable's `__index`:

- If `__index` is a table, Lua looks the key up there (and, if that table also has a metatable, further up the chain).
- If `__index` is a function, Lua calls it with the table and the key, and uses its result.

```lua
local defaults = { colour = "grey", speed = 1 }
local unit = setmetatable({ speed = 4 }, { __index = defaults })
print(unit.speed, unit.colour, rawget(unit, "colour"))

local squares = setmetatable({}, {
  __index = function(t, n)
    local v = n * n
    rawset(t, n, v)        -- cache it, so __index runs only once per key
    return v
  end,
})
print(squares[12], rawget(squares, 12))
```

Output:

```text
4	grey	nil
144	144
```

`rawget` and `rawset` bypass metamethods. They are how a metamethod reaches the real table without triggering itself.

`__index` pointing at a table is the entire basis of method lookup in Lua objects: an object's methods live in its class table, which is the object's `__index` (Chapter 8). It is also why `Vec2.__index = Vec2` appeared above: it lets vectors find methods defined on `Vec2`.

### 7.4 `__newindex`: controlling writes

`__newindex` is called when you assign to an **absent** key. Like `__index`, it can be a function or a table (writes then go to that table instead):

```lua
local function readonly(t)
  return setmetatable({}, {
    __index = t,
    __newindex = function(_, k) error("attempt to modify read-only field " .. tostring(k), 2) end,
    __len = function() return #t end,
  })
end

local DIRS = readonly({ "north", "east", "south", "west" })
print(DIRS[2], #DIRS)
local ok, err = pcall(function() DIRS[5] = "up" end)
print(ok, (err:gsub("^.-:%d+: ", "")))   -- strip the "file:line: " prefix
```

Output:

```text
east	4
false	attempt to modify read-only field 5
```

The level argument `2` to `error` makes the message point at the line that did the assignment, not at the metamethod. The listing strips the "file:line:" prefix from the message because it depends on how the code was loaded.

A *proxy* table like this one stays empty, so every access goes through the metamethods. Proxies let you track or validate every read and write, which is how many game engines expose engine objects to Lua.

### 7.5 `__call`

A table with `__call` can be called like a function. The table is passed as the first argument:

```lua
local Dice = setmetatable({ sides = 6 }, {
  __call = function(self, n)
    return ("rolling %dd%d"):format(n or 1, self.sides)
  end,
})
print(Dice(3), Dice())
```

Output:

```text
rolling 3d6	rolling 1d6
```

Callable tables make good "functors": functions that carry configuration, and constructors such as `Vec2(1, 2)`.

### 7.6 `__close`: deterministic cleanup

A to-be-closed variable calls its value's `__close` metamethod when it goes out of scope, receiving the value and, if the scope ended by an error, the error object:

```lua
local function timer(label)
  return setmetatable({}, {
    __close = function(_, err)
      print(label .. (err and " failed: " .. tostring(err) or " finished"))
    end,
  })
end

local function work(fail)
  local t <close> = timer("job")
  if fail then error("boom", 0) end
  return "result"
end

print(work(false))
print(pcall(work, true))
```

Output:

```text
job finished
result
job failed: boom
false	boom
```

Use `<close>` for anything that must be released: files, locks, database handles, profiling scopes, and in games, temporary state such as a pushed graphics transform.

### 7.7 Pitfalls

- **Metamethods are looked up in the metatable, not the table.** Putting `__add` directly in the object does nothing.
- **`__index` and `__newindex` fire only for absent keys.** Once a key exists in the table, reads and writes go straight to it.
- **`__eq` needs both operands to be tables.** `vec == 5` is simply false.
- **`__lt` results are converted to booleans,** and `__le` is not derived from `__lt` in 5.4 and 5.5: define both if you need both.
- **`#` uses `__len` for tables only if defined;** otherwise it is the border rule from Chapter 5.

### 7.8 Project: Skirmish gets a vector module

Skirmish fighters now have positions on a grid. Moving towards a target and measuring range use `Vec2` with a few methods added:

```lua
local Vec2 = {}
Vec2.__index = Vec2
setmetatable(Vec2, { __call = function(_, x, y) return setmetatable({ x = x, y = y }, Vec2) end })

function Vec2.__add(a, b) return Vec2(a.x + b.x, a.y + b.y) end
function Vec2.__sub(a, b) return Vec2(a.x - b.x, a.y - b.y) end
function Vec2.__eq(a, b) return a.x == b.x and a.y == b.y end
function Vec2.__tostring(a) return ("(%d,%d)"):format(a.x, a.y) end

-- grid distance where diagonal steps cost 1 (Chebyshev distance)
function Vec2:dist(o) return math.max(math.abs(self.x - o.x), math.abs(self.y - o.y)) end

local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards(o)
  local d = o - self
  return self + Vec2(sign(d.x), sign(d.y))
end

local pip, grub = Vec2(1, 1), Vec2(5, 3)
while pip:dist(grub) > 1 do
  pip = pip:step_towards(grub)
  print("Pip moves to " .. tostring(pip) .. ", range " .. pip:dist(grub))
end
```

Output:

```text
Pip moves to (2,2), range 3
Pip moves to (3,3), range 2
Pip moves to (4,3), range 1
```

The method syntax `pip:dist(grub)` is explained fully in the next chapter. For now, read `a:f(b)` as `a.f(a, b)`, and notice that `pip` finds `dist` through `__index`.

### 7.9 Summary

- A metatable holds metamethods that define how a value behaves under operators and access.
- Arithmetic, comparison, `__tostring`, `__len` and `__call` make tables behave like built-in values.
- `__index` supplies absent keys, from a table (inheritance) or a function (computed values).
- `__newindex` intercepts writes to absent keys; proxies use both to observe all access.
- `__close` gives deterministic cleanup with `<close>` variables.

### Exercises

1. Add `__div`, `__lt` (by length) and a `normalized` method to `Vec2`.
2. Write `default_table(d)` that returns a table where every absent key reads as `d`.
3. Write `tracked(t)` that returns a proxy which prints every read and write of `t`.
4. Write a `Fraction` type with `__add`, `__mul`, `__eq`, `__lt` and `__tostring`, always kept in lowest terms.
5. Write a `<close>`-based helper `with_indent()` that increases a global indentation level for the rest of the block and restores it afterwards, even on error.


## Chapter 8: Object-Oriented Programming

Lua has no `class` keyword, yet object-oriented Lua is everywhere. Objects are tables, methods are functions stored in tables, and classes and inheritance are built from the `__index` metamethod you met in Chapter 7. This chapter builds that machinery step by step, then looks at alternatives: closures, mixins and composition.

### 8.1 Methods and the colon

A method is a function that takes the object it acts on as its first parameter, by convention named `self`. The colon is syntactic sugar for passing and receiving it:

- **Calling** `obj:method(a)` means `obj.method(obj, a)`.
- **Defining** `function T:method(a)` means `function T.method(self, a)`.

```lua
local account = { balance = 100 }

function account:deposit(n)        -- same as account.deposit(self, n)
  self.balance = self.balance + n
end

account:deposit(50)                -- same as account.deposit(account, 50)
account.deposit(account, 25)       -- the long form works too
print(account.balance)
```

Output:

```text
175
```

The commonest beginner error in Lua is mixing the two: calling `obj.method(a)` when the method expects `self`. The error message is usually "attempt to index a nil value (local 'self')", or `self` silently becomes the first argument.

### 8.2 Classes with metatables

A class is a table that holds the shared methods, and that serves as the `__index` of its instances. A constructor creates a table and sets its metatable:

```lua
local Account = {}
Account.__index = Account

function Account.new(owner, balance)
  local self = setmetatable({}, Account)
  self.owner = owner
  self.balance = balance or 0
  return self
end

function Account:deposit(n) self.balance = self.balance + n end
function Account:withdraw(n)
  if n > self.balance then return nil, "insufficient funds" end
  self.balance = self.balance - n
  return self.balance
end
function Account:__tostring() return ("%s: %d"):format(self.owner, self.balance) end

local a = Account.new("Ada", 50)
local b = Account.new("Bo")
a:deposit(25)
print(a:withdraw(100))
print(a, b)
print(getmetatable(a) == Account, a.deposit == b.deposit)
```

Output:

```text
nil	insufficient funds
Ada: 75	Bo: 0
true	true
```

Every instance holds only its own data (`owner`, `balance`). The methods live once, in `Account`, and are found through `__index`. Because the class is also the metatable, metamethods like `__tostring` can be defined on it directly.

### 8.3 Inheritance

To inherit, make the subclass's own metatable point its `__index` at the parent class. Then a method lookup that misses the subclass continues to the parent:

```lua
local Account = {}
Account.__index = Account
function Account.new(owner, balance)
  return setmetatable({ owner = owner, balance = balance or 0 }, Account)
end
function Account:withdraw(n)
  if n > self.balance then return nil, "insufficient funds" end
  self.balance = self.balance - n
  return self.balance
end
function Account:describe() return self.owner .. " has " .. self.balance end

local Credit = setmetatable({}, { __index = Account })   -- Credit inherits Account
Credit.__index = Credit

function Credit.new(owner, balance, limit)
  local self = Account.new(owner, balance)   -- build the base part
  self.limit = limit
  return setmetatable(self, Credit)          -- then re-tag it as a Credit
end

function Credit:withdraw(n)                  -- override
  if n > self.balance + self.limit then return nil, "over limit" end
  self.balance = self.balance - n
  return self.balance
end

local c = Credit.new("Cy", 10, 100)
print(c:withdraw(50))        -- Credit's version
print(c:describe())          -- inherited from Account
print(c:withdraw(500))
```

Output:

```text
-40
Cy has -40
nil	over limit
```

The lookup chain is: `c` itself, then `Credit` (through `c`'s metatable), then `Account` (through `Credit`'s metatable). To call the parent's version of an overridden method, call it explicitly: `Account.withdraw(self, n)`.

### 8.4 A reusable class helper

Writing the boilerplate by hand gets old quickly. A dozen lines give you a helper that supports constructors, inheritance, `super` calls and metamethods:

```lua
-- file: class.lua
local function class(parent)
  local c = {}
  c.__index = c
  if parent then
    setmetatable(c, { __index = parent })
    c.super = parent
  end
  -- inherit metamethods, which are looked up raw in the metatable
  if parent then
    for _, k in ipairs({ "__tostring", "__eq", "__lt", "__le", "__add", "__len", "__call" }) do
      if parent[k] and not rawget(c, k) then c[k] = parent[k] end
    end
  end
  c.new = function(...)
    local obj = setmetatable({}, c)
    if obj.init then obj:init(...) end
    return obj
  end
  c.is = function(obj, cls)
    local m = getmetatable(obj)
    while m do
      if m == cls then return true end
      m = m.super
    end
    return false
  end
  return c
end
return class
```

```lua
local class = require("class")

local Animal = class()
function Animal:init(name) self.name = name end
function Animal:speak() return self.name .. " makes a sound" end
function Animal:__tostring() return "Animal(" .. self.name .. ")" end

local Dog = class(Animal)
function Dog:init(name, trick)
  Dog.super.init(self, name)          -- call the parent constructor
  self.trick = trick
end
function Dog:speak() return self.name .. " barks and does " .. self.trick end

local d = Dog.new("Rex", "a roll")
print(d:speak())
print(tostring(d), d:is(Dog), d:is(Animal), Animal.new("Cat"):is(Dog))
```

Output:

```text
Rex barks and does a roll
Animal(Rex)	true	true	false
```

Libraries such as middleclass and classic provide polished versions of this idea, and many engines ship their own. Knowing how the twenty lines work lets you read and debug all of them.

### 8.5 Privacy with closures

Table-based objects have no private fields: anyone can read `obj.balance`. When privacy matters, build the object from closures instead. The state lives in upvalues that nothing else can reach:

```lua
local function make_account(initial)
  local balance = initial            -- private
  local self = {}
  function self.deposit(n) balance = balance + n end
  function self.balance() return balance end
  return self
end

local acc = make_account(10)
acc.deposit(5)
print(acc.balance(), acc.balance_value)
```

Output:

```text
15	nil
```

Closure objects are called with a dot, not a colon, because they do not need `self`. The cost is memory: each object carries its own copy of every method closure, where metatable objects share one. Use closures for a few long-lived objects with sensitive state, and metatables for many small objects such as entities and vectors.

### 8.6 Composition and mixins

Deep inheritance trees are as fragile in Lua as anywhere. Two lighter tools are often better:

- **Mixins** copy a set of functions into a class, giving it a capability without a parent.
- **Composition** gives an object components it delegates to, as in an entity-component design.

```lua
local Serializable = {
  serialize = function(self)
    local keys = {}
    for k in pairs(self) do keys[#keys + 1] = k end
    table.sort(keys)
    local parts = {}
    for _, k in ipairs(keys) do parts[#parts + 1] = k .. "=" .. tostring(self[k]) end
    return "{" .. table.concat(parts, ",") .. "}"
  end,
}

local function include(class, mixin)
  for k, v in pairs(mixin) do class[k] = v end
  return class
end

local Point = {}
Point.__index = Point
include(Point, Serializable)
local p = setmetatable({ x = 3, y = 4 }, Point)
print(p:serialize())
```

Output:

```text
{x=3,y=4}
```

### 8.7 Project: Skirmish entities as classes

Skirmish's loose records become a `Fighter` class with a `Goblin` subclass that has its own attack behaviour. The fight loop now asks each fighter to act instead of doing the work itself.

```lua
local Fighter = {}
Fighter.__index = Fighter

function Fighter.new(name, team, hp, atk)
  return setmetatable({ name = name, team = team, hp = hp, max_hp = hp, atk = atk }, Fighter)
end
function Fighter:alive() return self.hp > 0 end
function Fighter:take(dmg)
  self.hp = math.max(0, self.hp - dmg)
  return self.hp
end
function Fighter:damage_against(_) return self.atk end
function Fighter:act(arena)
  local target = arena:first_enemy(self)
  if not target then return end
  local dmg = self:damage_against(target)
  target:take(dmg)
  arena:log("%s hits %s for %d (%d left)", self.name, target.name, dmg, target.hp)
end
function Fighter:__tostring() return ("%s[%d/%d]"):format(self.name, self.hp, self.max_hp) end

local Goblin = setmetatable({}, { __index = Fighter })
Goblin.__index = Goblin
Goblin.__tostring = Fighter.__tostring
function Goblin.new(name, hp, atk)
  return setmetatable(Fighter.new(name, "goblin", hp, atk), Goblin)
end
function Goblin:damage_against(target)        -- goblins hit wounded targets harder
  local bonus = target.hp < target.max_hp // 2 and 2 or 0
  return self.atk + bonus
end

local Arena = {}
Arena.__index = Arena
function Arena.new(fighters) return setmetatable({ fighters = fighters, lines = {} }, Arena) end
function Arena:log(fmt, ...) self.lines[#self.lines + 1] = fmt:format(...) end
function Arena:first_enemy(of)
  for _, f in ipairs(self.fighters) do
    if f.team ~= of.team and f:alive() then return f end
  end
end
function Arena:winner()
  local teams = {}
  for _, f in ipairs(self.fighters) do if f:alive() then teams[f.team] = true end end
  local only, n = nil, 0
  for t in pairs(teams) do only, n = t, n + 1 end
  return n == 1 and only or nil
end
function Arena:run(max_rounds)
  for round = 1, max_rounds do
    for _, f in ipairs(self.fighters) do
      if f:alive() then f:act(self) end
    end
    local w = self:winner()
    if w then return w, round end
  end
end

local arena = Arena.new({
  Fighter.new("Pip", "hero", 20, 5),
  Goblin.new("Grub", 12, 4),
  Goblin.new("Snag", 10, 3),
})
local winner, rounds = arena:run(10)
print(table.concat(arena.lines, "\n"))
print(("%s win after %d rounds"):format(winner, rounds))
print(tostring(arena.fighters[1]))
```

Output:

```text
Pip hits Grub for 5 (7 left)
Grub hits Pip for 4 (16 left)
Snag hits Pip for 3 (13 left)
Pip hits Grub for 5 (2 left)
Grub hits Pip for 4 (9 left)
Snag hits Pip for 5 (4 left)
Pip hits Grub for 5 (0 left)
Snag hits Pip for 5 (0 left)
goblin win after 3 rounds
Pip[0/20]
```

The goblins' bonus against a wounded target decided the fight. Behaviour now lives with the data it belongs to, and adding a new kind of fighter means writing one subclass.

### 8.8 Summary

- `obj:m(x)` passes `obj` as `self`; `function T:m(x)` receives it.
- A class is a table of methods that is also its instances' metatable, with `__index` pointing at itself.
- Inheritance chains `__index` from the subclass to the parent; call parent methods explicitly.
- Closure-based objects give true privacy at a memory cost.
- Prefer mixins and composition to deep hierarchies.

### Exercises

1. Add a `Healer` subclass to Skirmish that heals the most wounded ally instead of attacking when any ally is below half health.
2. Write a `Stack` class with `push`, `pop`, `peek`, `__len` and `__tostring`.
3. Extend the `class` helper so `class.new` raises a clear error if a required field listed in `c.required` is missing after `init`.
4. Rewrite `Account` as a closure-based object and compare its memory use with the metatable version using `collectgarbage("count")` for 10,000 instances.
5. Implement an `Observable` mixin with `on(event, fn)` and `emit(event, ...)`, and include it in `Fighter` so the arena can listen for deaths.


## Chapter 9: Modules, Packages and LuaRocks

A program of any size needs to be split into files. Lua's module system is deliberately simple: a module is a file that returns a value, usually a table of functions, and `require` loads it once and caches the result. This chapter covers how `require` finds files, how to write good modules, and how to use LuaRocks, Lua's package manager.

### 9.1 A module is a file that returns a table

```lua
-- file: mathx.lua
local M = {}

local function clamp(x, lo, hi)          -- private: not in M
  if x < lo then return lo elseif x > hi then return hi end
  return x
end

function M.lerp(a, b, t) return a + (b - a) * clamp(t, 0, 1) end
function M.round(x) return math.floor(x + 0.5) end
M.clamp = clamp                          -- export it after all

return M
```

```lua
local mathx = require("mathx")
print(mathx.lerp(0, 10, 0.25), mathx.lerp(0, 10, 2), mathx.round(2.5))
print(require("mathx") == mathx)         -- require caches: same table
```

Output:

```text
2.5	10	3
true
```

The pattern is always the same: create a local table, put the public functions in it, keep helpers `local`, and `return` the table at the end. Do not create globals in a module. The caller chooses the local name: `local mx = require("mathx")`.

### 9.2 How require works

`require(name)` does four things:

1. If `package.loaded[name]` is set, return it. This cache is why a module runs only once.
2. Otherwise, try each searcher in `package.searchers`. The standard ones look for a preloaded function in `package.preload[name]`, then a Lua file along `package.path`, then a C library along `package.cpath`.
3. Run the loader it found, passing the module name.
4. Store the result in `package.loaded[name]` (or `true` if the module returned nothing) and return it. Since 5.4, `require` also returns a second value, the loader data, usually the file path.

`package.path` is a string of templates separated by semicolons, where `?` is replaced by the module name with dots turned into directory separators:

```lua
print(package.config:sub(1, 1))     -- the directory separator on this system
print(package.searchpath("mathx", "./?.lua;./?/init.lua"))
```

Output:

```text
/
./mathx.lua
```

So `require("game.ui.button")` looks for `game/ui/button.lua` and `game/ui/button/init.lua` along the path. A directory with an `init.lua` file acts as a package.

You can add your own search locations at startup, before the first `require`:

```lua
-- not run: shows path setup for a project with a src folder
package.path = "./src/?.lua;./src/?/init.lua;" .. package.path
```

### 9.3 package.preload and custom searchers

`package.preload` lets you register a module from code. Engines use it to expose built-in libraries, and it is handy in tests:

```lua
package.preload["greeting"] = function(name)
  return { hello = function(who) return "hello from " .. name .. ", " .. who end }
end
local g = require("greeting")
print(g.hello("reader"))
```

Output:

```text
hello from greeting, reader
```

You can also insert a function into `package.searchers` to load modules from a zip archive, a game's asset pack or a network source. A searcher receives the module name and returns a loader function or an explanatory string.

### 9.4 Reloading during development

Because `require` caches, editing a file does not affect a running program. For hot reloading during development, clear the cache entry and require again:

```lua
local function reload(name)
  package.loaded[name] = nil
  return require(name)
end
local m1 = require("mathx")
local m2 = reload("mathx")
print(m1 == m2, m2.round(1.4))
```

Output:

```text
false	1
```

Reloading replaces the module table, but objects created earlier still point at the old functions. Robust hot reload keeps the old table and copies the new functions into it, so existing references see the changes.

### 9.5 Module design guidelines

- **Return a table, never set globals.** Callers decide names.
- **Keep state explicit.** A module's top-level locals are shared by everyone who requires it. That is right for configuration and caches, and wrong for per-object state, which belongs in objects.
- **Fail early and clearly.** Validate arguments at the public boundary with `assert` or `error` (Chapter 10).
- **Avoid circular requires.** If `a` requires `b` and `b` requires `a`, one of them sees a half-built module. Move the shared part into a third module, or require lazily inside a function.
- **Document the interface.** LuaLS annotations (`---@param`, `---@return`, `---@class`) give editors and readers the types.

### 9.6 LuaRocks

[LuaRocks](https://luarocks.org) is the package manager for Lua. A package is a *rock*, described by a *rockspec* file. Common commands:

| Command | Effect |
| --- | --- |
| `luarocks install luasocket` | Install a rock system-wide. |
| `luarocks install --local busted` | Install for the current user only. |
| `luarocks --lua-version 5.4 install inspect` | Install for a specific Lua version. |
| `luarocks list` | Show installed rocks. |
| `luarocks path` | Print the `package.path` and `cpath` settings to use. |
| `luarocks init` | Set up a project-local rocks tree. |

Popular rocks include **luasocket** (networking), **luafilesystem** (directories and file attributes), **lpeg** (parsing expression grammars), **dkjson** and **lua-cjson** (JSON), **penlight** (a large utility library), **busted** (testing), **inspect** (pretty-printing tables) and **luacheck** (linting).

Game engines usually do not use LuaRocks: you copy pure-Lua libraries into the project folder instead. Check that a library is pure Lua and supports your engine's Lua version before you copy it.

### 9.7 Project: Skirmish split into modules

Skirmish grows three modules and a main script. The listings below are the files; the last block runs them. The `Fighter` class from Chapter 8 now has a position, and the arena moves fighters towards their targets before they attack.

```lua
-- file: skirmish/vec2.lua
local Vec2 = {}
Vec2.__index = Vec2
setmetatable(Vec2, { __call = function(_, x, y) return setmetatable({ x = x, y = y }, Vec2) end })
function Vec2.__add(a, b) return Vec2(a.x + b.x, a.y + b.y) end
function Vec2.__sub(a, b) return Vec2(a.x - b.x, a.y - b.y) end
function Vec2.__eq(a, b) return a.x == b.x and a.y == b.y end
function Vec2.__tostring(a) return ("(%d,%d)"):format(a.x, a.y) end
function Vec2:dist(o) return math.max(math.abs(self.x - o.x), math.abs(self.y - o.y)) end
local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards(o) local d = o - self; return self + Vec2(sign(d.x), sign(d.y)) end
return Vec2
```

```lua
-- file: skirmish/fighter.lua
local Fighter = {}
Fighter.__index = Fighter

function Fighter.new(t)
  local f = setmetatable({}, Fighter)
  f.name, f.team, f.pos = t.name, t.team, t.pos
  f.hp, f.max_hp, f.atk, f.range = t.hp, t.hp, t.atk, t.range or 1
  return f
end
function Fighter:alive() return self.hp > 0 end
function Fighter:take(dmg) self.hp = math.max(0, self.hp - dmg) end
function Fighter:act(arena)
  local target = arena:nearest_enemy(self)
  if not target then return end
  if self.pos:dist(target.pos) > self.range then
    self.pos = self.pos:step_towards(target.pos)
    arena:log("%s moves to %s", self.name, tostring(self.pos))
  else
    target:take(self.atk)
    arena:log("%s hits %s for %d (%d left)", self.name, target.name, self.atk, target.hp)
  end
end
return Fighter
```

```lua
-- file: skirmish/arena.lua
local Arena = {}
Arena.__index = Arena

function Arena.new() return setmetatable({ fighters = {}, lines = {} }, Arena) end
function Arena:add(f) self.fighters[#self.fighters + 1] = f; return f end
function Arena:log(fmt, ...) self.lines[#self.lines + 1] = fmt:format(...) end
function Arena:nearest_enemy(of)
  local best, best_d
  for _, f in ipairs(self.fighters) do
    if f.team ~= of.team and f:alive() then
      local d = of.pos:dist(f.pos)
      if not best_d or d < best_d then best, best_d = f, d end
    end
  end
  return best
end
function Arena:winner()
  local alive = {}
  for _, f in ipairs(self.fighters) do if f:alive() then alive[f.team] = true end end
  local team, n = nil, 0
  for t in pairs(alive) do team, n = t, n + 1 end
  return n == 1 and team or nil
end
function Arena:run(max_rounds)
  for round = 1, max_rounds do
    for _, f in ipairs(self.fighters) do if f:alive() then f:act(self) end end
    local w = self:winner()
    if w then return w, round end
  end
  return nil, max_rounds
end
return Arena
```

```lua
-- file: skirmish/init.lua
return {
  Vec2 = require("skirmish.vec2"),
  Fighter = require("skirmish.fighter"),
  Arena = require("skirmish.arena"),
}
```

```lua
local sk = require("skirmish")         -- loads skirmish/init.lua
local V = sk.Vec2

local arena = sk.Arena.new()
arena:add(sk.Fighter.new{ name = "Pip", team = "hero", pos = V(1, 1), hp = 20, atk = 5 })
arena:add(sk.Fighter.new{ name = "Wren", team = "hero", pos = V(1, 3), hp = 12, atk = 3, range = 3 })
arena:add(sk.Fighter.new{ name = "Grub", team = "goblin", pos = V(4, 2), hp = 12, atk = 4 })

local winner, rounds = arena:run(10)
print(table.concat(arena.lines, "\n"))
print(winner, rounds)
```

Output:

```text
Pip moves to (2,2)
Wren hits Grub for 3 (9 left)
Grub moves to (3,2)
Pip hits Grub for 5 (4 left)
Wren hits Grub for 3 (1 left)
Grub hits Pip for 4 (16 left)
Pip hits Grub for 5 (0 left)
hero	3
```

`init.lua` makes the folder a package, so `require("skirmish")` gives one table with everything, while individual modules can still be required on their own. Wren, an archer with range 3, gets a first shot while Pip closes in.

### 9.8 Summary

- A module is a file that returns a table; `require` loads it once and caches it in `package.loaded`.
- `package.path` templates map dotted module names to files; `init.lua` makes a folder a package.
- `package.preload` and custom searchers let hosts and tests supply modules from anywhere.
- Never set globals from a module; avoid circular requires.
- LuaRocks installs libraries for standalone Lua; engines usually vendor pure-Lua libraries instead.

### Exercises

1. Write a module `stats` with `mean`, `median` and `stddev` for arrays of numbers, keeping a helper private.
2. Write a searcher that loads modules from a table of source strings, `sources["name"] = "return {...}"`, and install it in `package.searchers`.
3. Write a hot-reload function that keeps the old module table and copies the new functions into it, and show that an existing reference sees the new code.
4. Create two modules that require each other, observe the problem, then fix it with a lazy `require` inside a function.
5. Add a `skirmish/log.lua` module that collects log lines and can print them with round numbers, and use it from `Arena`.


## Chapter 10: Errors, Debugging and Testing

Things go wrong: files are missing, input is malformed, code has bugs. Lua gives you two ways to report failure, raising errors and returning `nil` plus a message, and tools to catch errors, inspect the call stack and test your code. This chapter shows when to use which, and how to build a simple but serious test setup.

### 10.1 Raising errors

`error(value, level)` raises an error. The value is usually a string, but it can be any value, including a table carrying structured information. For a string, the optional `level` controls the position information added to the message: `1` (the default) points at the function that called `error`, `2` at its caller, and `0` adds no position.

`assert(v, message)` raises an error with `message` if `v` is false or `nil`, and otherwise returns all its arguments, which makes it handy for wrapping calls that follow the `nil, err` convention:

```lua
local function check_hp(hp)
  if type(hp) ~= "number" then
    error("hp must be a number, got " .. type(hp), 2)
  end
  return hp
end

print(pcall(check_hp, 10))
local ok, msg = pcall(check_hp, "ten")
print(ok, (msg:gsub("^.-:%d+: ", "")))
print(pcall(assert, false, "assertion message"))
print(select("#", assert(1, 2, 3)))
```

Output:

```text
true	10
false	hp must be a number, got string
false	assertion message
3
```

### 10.2 Catching errors: pcall and xpcall

`pcall(f, ...)` calls `f` in *protected mode*. If `f` succeeds, `pcall` returns `true` followed by `f`'s results. If `f` raises an error, `pcall` returns `false` and the error value. `xpcall(f, handler, ...)` does the same but calls `handler` with the error *before* the stack unwinds, which is the moment to capture a traceback:

```lua
local function inner() local t = nil; return t.field end
local function outer() return inner() end

local ok, err = pcall(outer)
print(ok, (err:gsub("^.-:%d+: ", "")))

local ok2, trace = xpcall(outer, function(e)
  return debug.traceback("caught: " .. tostring(e):gsub("^.-:%d+: ", ""), 1)
end)
print(ok2, trace:match("^[^\n]*"))     -- first line of the traceback
print(trace:find("stack traceback:", 1, true) ~= nil)
```

Output:

```text
false	attempt to index a nil value (local 't')
false	caught: attempt to index a nil value (local 't')
true
```

Lua's error messages name the variable involved, as in "(local 't')", "(field 'pos')" or "(global 'pritn')", which makes most errors quick to locate.

### 10.3 Error objects

Errors do not have to be strings. Raising a table lets the catcher inspect the error without parsing text:

```lua
local function load_level(name)
  if name ~= "cellar" then
    error({ code = "ENOENT", level = name }, 0)
  end
  return { name = name }
end

local ok, e = pcall(load_level, "attic")
if not ok and type(e) == "table" and e.code == "ENOENT" then
  print("missing level: " .. e.level)
end
```

Output:

```text
missing level: attic
```

Give error tables a `__tostring` metamethod so they still print sensibly when nobody catches them.

### 10.4 Which style to use

| Situation | Style |
| --- | --- |
| A programming mistake: wrong argument type, impossible state | `error` / `assert` |
| An expected failure the caller should handle: file not found, parse failure | return `nil, message` |
| A deep failure that must abort a whole operation | `error`, caught by `pcall` at the operation boundary |

The standard library follows this split. `io.open` returns `nil, message` for a missing file, while `string.rep({}, 2)`, called with a table where a string belongs, raises an error. A useful rule: code that *uses* a library should not need `pcall` for normal operation.

```lua
local f, err = io.open("/no/such/file.txt")
print(f, err ~= nil)
```

Output:

```text
nil	true
```

### 10.5 The debug library

The `debug` library gives access to the interpreter's internals. It is meant for debuggers and tools, not for normal program logic, and many sandboxes remove it. The parts you will use most:

- `debug.traceback(msg, level)` returns a stack trace as a string.
- `debug.getinfo(f or level, what)` returns information about a function: source file, line numbers, name, number of parameters.
- `debug.getlocal(level, n)` and `debug.getupvalue(f, n)` read local variables and upvalues by index.
- `debug.sethook(f, mask, count)` calls `f` on every call, return, line or N instructions. It is the basis of profilers, coverage tools and instruction limits (Chapter 16).

```lua
local function where()
  local info = debug.getinfo(2, "Sl")   -- the caller: source and current line
  return info.short_src ~= nil, info.currentline > 0
end
print(where())

local function adder(a, b) return a + b end
local info = debug.getinfo(adder, "u")
print(info.nparams, info.isvararg)

local count = 0
debug.sethook(function() count = count + 1 end, "", 1000)   -- every 1000 instructions
for i = 1, 100000 do end
debug.sethook()                                            -- remove the hook
print(count > 0)
```

Output:

```text
true	true
2	false
true
```

### 10.6 Debugging techniques

- **Print debugging with structure.** Write a small `dump` function that prints tables recursively with sorted keys. It finds more bugs than any debugger.
- **Assert your assumptions.** `assert(target.hp >= 0, "negative hp")` turns a mysterious later failure into an immediate, labelled one.
- **Catch globals.** In Lua 5.5, global declarations make undeclared names a compile error. In 5.4, a strict-mode metatable on `_G` does the same at run time:

```lua
local function strict()
  setmetatable(_G, {
    __newindex = function(_, k) error("assignment to undeclared global '" .. tostring(k) .. "'", 2) end,
    __index = function(_, k) error("read of undeclared global '" .. tostring(k) .. "'", 2) end,
  })
end
strict()
local ok, err = pcall(function() return undefined_name end)
print((err:gsub("^.-:%d+: ", "")))
setmetatable(_G, nil)   -- remove strict mode again for the rest of the program
```

Output:

```text
read of undeclared global 'undefined_name'
```

- **Use a real debugger when needed.** The Local Lua Debugger extension for VS Code, and the debuggers in ZeroBrane Studio and IntelliJ's EmmyLua plugin, give breakpoints and stepping for standalone Lua and for LÖVE.

### 10.7 Testing

Tests are just code that calls your code and checks the results. A minimal framework fits in twenty lines, and building one is the best way to understand what bigger ones do:

```lua
-- file: tiny_test.lua
local T = { passed = 0, failed = 0, failures = {} }

function T.eq(actual, expected, label)
  if actual ~= expected then
    error(("%s: expected %s, got %s"):format(label or "eq", tostring(expected), tostring(actual)), 2)
  end
end

function T.raises(f, pattern)
  local ok, err = pcall(f)
  if ok then error("expected an error", 2) end
  if pattern and not tostring(err):find(pattern) then
    error("error '" .. tostring(err) .. "' does not match '" .. pattern .. "'", 2)
  end
end

function T.run(name, f)
  local ok, err = pcall(f)
  if ok then T.passed = T.passed + 1
  else
    T.failed = T.failed + 1
    T.failures[#T.failures + 1] = name .. ": " .. tostring(err):gsub("^.-:%d+: ", "")
  end
end

function T.report()
  for _, f in ipairs(T.failures) do print("FAIL " .. f) end
  print(("%d passed, %d failed"):format(T.passed, T.failed))
  return T.failed == 0
end

return T
```

For real projects, **busted** is the standard Lua test framework. It uses `describe`/`it` blocks, has rich assertions, spies and mocks, and runs from the command line. **luaunit** is a lighter single-file alternative. Both work with standalone Lua; for LÖVE games, run game logic tests outside the engine by keeping logic free of LÖVE calls.

### 10.8 Project: tests for Skirmish

The Skirmish modules from Chapter 9 get a test file. Because the game logic does not touch the screen or the keyboard, it is easy to test:

```lua
-- file: skirmish/vec2.lua
local Vec2 = {}
Vec2.__index = Vec2
setmetatable(Vec2, { __call = function(_, x, y) return setmetatable({ x = x, y = y }, Vec2) end })
function Vec2.__add(a, b) return Vec2(a.x + b.x, a.y + b.y) end
function Vec2.__sub(a, b) return Vec2(a.x - b.x, a.y - b.y) end
function Vec2.__eq(a, b) return a.x == b.x and a.y == b.y end
function Vec2:dist(o) return math.max(math.abs(self.x - o.x), math.abs(self.y - o.y)) end
local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards(o) local d = o - self; return self + Vec2(sign(d.x), sign(d.y)) end
return Vec2
```

```lua
local T = require("tiny_test")
local V = require("skirmish.vec2")

T.run("vectors add", function()
  T.eq(V(1, 2) + V(3, 4), V(4, 6))
end)
T.run("chebyshev distance", function()
  T.eq(V(0, 0):dist(V(3, -5)), 5)
end)
T.run("step towards reaches the target", function()
  local p, target, steps = V(0, 0), V(3, 1), 0
  while p ~= target do p = p:step_towards(target); steps = steps + 1 end
  T.eq(steps, 3, "steps")
end)
T.run("deliberately failing test", function()
  T.eq(V(1, 1):dist(V(2, 2)), 2, "diagonal distance")
end)
T.run("bad input raises", function()
  T.raises(function() return V(1, 1) + 5 end, "index")
end)
T.report()
```

Output:

```text
FAIL deliberately failing test: diagonal distance: expected 2, got 1
4 passed, 1 failed
```

The deliberately failing test shows what a failure report looks like: the label, the expected value and the actual value. Delete it, and keep the rest running every time you change Skirmish.

### 10.9 Summary

- Raise errors with `error` and `assert`; catch them with `pcall` and `xpcall`.
- Use `nil, message` for expected failures, errors for programming mistakes.
- Error values can be tables; give them `__tostring`.
- `xpcall` with `debug.traceback` captures where an error happened.
- Keep game logic free of engine calls so you can test it with a tiny framework or busted.

### Exercises

1. Write `safe_divide(a, b)` that returns `nil, "division by zero"` for `b == 0`, and a wrapper that turns that into an error with `assert`.
2. Write `try(f, catch, finally)` built on `pcall`, where `finally` always runs.
3. Write a `dump(t)` function that prints nested tables with sorted keys and indentation, and handles cycles.
4. Use `debug.sethook` with a count to abort any function that runs more than one million instructions, and test it on an infinite loop.
5. Add tests for `Arena:nearest_enemy` and `Arena:winner` to the Skirmish test file.


## Chapter 11: Coroutines

A coroutine is a function that can pause itself and be resumed later, keeping all its local state. Coroutines give Lua cooperative multitasking without threads, locks or callbacks. In games they are the natural way to write behaviour that unfolds over many frames: a cutscene, an enemy patrol, a dialogue, a timed spawn wave. This chapter explains the four core operations, then builds generators, pipelines, a scheduler and Skirmish's scripted enemies.

### 11.1 Creating, resuming and yielding

- `coroutine.create(f)` makes a coroutine from a function, in the *suspended* state.
- `coroutine.resume(co, ...)` starts or continues it. Arguments go in; the values it yields come out.
- `coroutine.yield(...)` inside the coroutine pauses it, handing values back to `resume`.
- `coroutine.status(co)` reports `"suspended"`, `"running"`, `"normal"` or `"dead"`.

```lua
local co = coroutine.create(function(a, b)
  print("start", a, b)
  local c = coroutine.yield(a + b)     -- pause, sending a+b out
  print("got", c)
  local d, e = coroutine.yield(c * 2)
  print("got", d, e)
  return "finished"
end)

print(coroutine.resume(co, 1, 2))      -- starts: arguments become a and b
print(coroutine.status(co))
print(coroutine.resume(co, 10))        -- 10 becomes the result of the first yield
print(coroutine.resume(co, "x", "y"))
print(coroutine.status(co), coroutine.resume(co))
```

Output:

```text
start	1	2
true	3
suspended
got	10
true	20
got	x	y
true	finished
dead	false	cannot resume dead coroutine
```

Data flows both ways: values passed to `resume` become the results of the `yield` that paused the coroutine, and values passed to `yield` become the results of `resume`. A coroutine that raises an error dies, and `resume` returns `false` with the error, just like `pcall`.

### 11.2 coroutine.wrap

`coroutine.wrap(f)` returns a plain function that resumes the coroutine each time it is called. It returns the yielded values directly, without the leading `true`, and raises errors instead of returning them. It is the convenient form for generators:

```lua
local function fib_gen(limit)
  return coroutine.wrap(function()
    local a, b = 0, 1
    while a <= limit do
      coroutine.yield(a)
      a, b = b, a + b
    end
  end)
end

for n in fib_gen(100) do io.write(n, " ") end
print()
```

Output:

```text
0 1 1 2 3 5 8 13 21 34 55 89 
```

Compare this with the closure-based iterator in Chapter 4: the coroutine version keeps its state in ordinary local variables and loops, so complex traversals (trees, graphs, permutations) stay simple.

```lua
local function walk(node)
  if not node then return end
  walk(node.left)
  coroutine.yield(node.value)
  walk(node.right)
end

local tree = { value = 5,
  left = { value = 3, left = { value = 1 } },
  right = { value = 8, left = { value = 7 } } }

for v in coroutine.wrap(function() walk(tree) end) do io.write(v, " ") end
print()
```

Output:

```text
1 3 5 7 8 
```

A yield can happen anywhere in the call stack of the coroutine, here inside recursive calls to `walk`. This is what makes Lua's coroutines *full* coroutines, more powerful than the generators of many other languages.

### 11.3 Producers, consumers and pipelines

Coroutines turn a push-style producer and a pull-style consumer into a chain of small filters:

```lua
local function producer(items)
  return coroutine.wrap(function()
    for _, v in ipairs(items) do coroutine.yield(v) end
  end)
end

local function filter(source, pred)
  return coroutine.wrap(function()
    for v in source do if pred(v) then coroutine.yield(v) end end
  end)
end

local function map(source, f)
  return coroutine.wrap(function()
    for v in source do coroutine.yield(f(v)) end
  end)
end

local pipeline = map(filter(producer({ 1, 2, 3, 4, 5, 6 }),
  function(x) return x % 2 == 0 end),
  function(x) return x * 10 end)
for v in pipeline do io.write(v, " ") end
print()
```

Output:

```text
20 40 60 
```

Each stage processes one value at a time, so pipelines work on streams too large to hold in memory, such as lines of a huge log file.

### 11.4 Coroutines as game scripts

The killer use in games is writing behaviour as straight-line code that waits. Without coroutines, a guard that walks, waits two seconds, then turns needs a state machine with a timer and a state variable. With coroutines, it is a loop:

```lua
local function wait(seconds)
  local t = 0
  while t < seconds do
    local dt = coroutine.yield()       -- the game loop passes the frame time in
    t = t + dt
  end
end

local guard = coroutine.wrap(function()
  for lap = 1, 2 do
    print("walk to the gate")
    wait(1.0)
    print("look around")
    wait(0.5)
  end
  print("go home")
end)

-- a fake game loop: 12 frames of 0.25 s
guard()                                -- start the script
for frame = 1, 12 do
  guard(0.25)
end
```

Output:

```text
walk to the gate
look around
walk to the gate
look around
go home
```

The script reads like a description of the behaviour, and the game loop does not need to know anything about it except "resume every frame".

### 11.5 A small scheduler

A scheduler keeps a list of coroutines and resumes each one every tick, removing those that finish. Add sleeping and you have a cooperative multitasking system:

```lua
local Scheduler = { tasks = {}, now = 0 }

function Scheduler.spawn(name, f)
  table.insert(Scheduler.tasks, { name = name, co = coroutine.create(f), wake = 0 })
end

function Scheduler.sleep(t)
  coroutine.yield(t)
end

function Scheduler.tick(dt)
  Scheduler.now = Scheduler.now + dt
  for i = #Scheduler.tasks, 1, -1 do          -- backwards, so removal is safe
    local task = Scheduler.tasks[i]
    if Scheduler.now >= task.wake then
      local ok, delay = coroutine.resume(task.co)
      if not ok then
        print("task " .. task.name .. " failed: " .. tostring(delay))
        table.remove(Scheduler.tasks, i)
      elseif coroutine.status(task.co) == "dead" then
        table.remove(Scheduler.tasks, i)
      else
        task.wake = Scheduler.now + (delay or 0)
      end
    end
  end
end

Scheduler.spawn("spawner", function()
  for wave = 1, 3 do
    print(("t=%.1f wave %d"):format(Scheduler.now, wave))
    Scheduler.sleep(1.0)
  end
end)
Scheduler.spawn("clock", function()
  for i = 1, 2 do
    print(("t=%.1f tick"):format(Scheduler.now))
    Scheduler.sleep(1.5)
  end
end)

for _ = 1, 8 do Scheduler.tick(0.5) end
print("tasks left:", #Scheduler.tasks)
```

Output:

```text
t=0.5 tick
t=0.5 wave 1
t=1.5 wave 2
t=2.0 tick
t=2.5 wave 3
tasks left:	0
```

Because tasks are resumed from the end of the list, the clock (spawned second) runs before the spawner in each tick. Real schedulers often add priorities, signals ("wait until the door opens") and cancellation, but the core stays this small.

### 11.6 Rules and limits

- **Coroutines are cooperative.** A coroutine runs until it yields. An infinite loop without a yield freezes everything; there is no pre-emption.
- **They are not OS threads.** They do not run in parallel and cannot use multiple CPU cores. For real parallelism, run separate Lua states in separate threads from C.
- **Yield across C boundaries is limited.** You can yield through `pcall`, metamethods and iterators in Lua 5.4 and 5.5, but a C function can only be yielded across if it was written with continuation support (Chapter 14).
- **`coroutine.close(co)`** (5.4 and later) closes a suspended or dead coroutine and runs any pending to-be-closed variables in it, returning `true` or `false` plus an error.
- **`coroutine.running()`** returns the running coroutine and whether it is the main one; `coroutine.isyieldable()` tells you whether `yield` is allowed here.

### 11.7 Project: Skirmish enemy scripts

Skirmish enemies get behaviour scripts. Each fighter may carry a script, a coroutine that yields an *intent* each turn: `"advance"`, `"attack"` or `"wait"`. The arena resumes the script and carries out the intent. Scripts read like plans:

```lua
local function make_script(f)
  local co = coroutine.create(f)
  return function(self, world)
    if coroutine.status(co) == "dead" then return "wait" end
    local ok, intent = coroutine.resume(co, self, world)
    if not ok then error(intent, 0) end
    return intent or "wait"
  end
end

-- a cautious goblin: waits for allies, then charges, retreating when hurt
local cautious = make_script(function(self, world)
  while world.round < 2 do
    self, world = coroutine.yield("wait")
  end
  while true do
    if self.hp <= 3 then
      self, world = coroutine.yield("retreat")
    elseif world.range > 1 then
      self, world = coroutine.yield("advance")
    else
      self, world = coroutine.yield("attack")
    end
  end
end)

local grub = { name = "Grub", hp = 12 }
local world = { round = 1, range = 3 }
local log = {}
for round = 1, 6 do
  world.round = round
  local intent = cautious(grub, world)
  log[#log + 1] = ("round %d: %s"):format(round, intent)
  if intent == "advance" then world.range = world.range - 1 end
  if round == 5 then grub.hp = 2 end              -- Grub gets hurt
end
print(table.concat(log, "\n"))
```

Output:

```text
round 1: wait
round 2: advance
round 3: advance
round 4: attack
round 5: attack
round 6: retreat
```

Every turn, the arena passes in the fresh state of the fighter and the world, and the script's `yield` receives it. Modders can write new behaviours like this one without touching the arena code, which is exactly how Chapter 16's mod loader will use them.

### 11.8 Summary

- `create`, `resume`, `yield` and `status` are the core; `wrap` gives a generator-style function.
- Values flow both ways: into the coroutine through `resume`, out through `yield`.
- Lua's coroutines are full coroutines: you can yield from any depth of nested calls.
- Use coroutines for generators, pipelines, schedulers and game scripts that wait.
- They are cooperative and single-threaded: a script must yield to let others run.

### Exercises

1. Write a generator `permutations(t)` that yields every permutation of an array.
2. Write `take(n, gen)` and `zip(gen1, gen2)` for coroutine generators.
3. Extend the scheduler with `Scheduler.wait_for(predicate)`, which suspends a task until a function returns true.
4. Write a dialogue script for a shopkeeper as a coroutine that yields lines and receives the player's choice, and drive it with a fixed list of choices.
5. Write a Skirmish script for an archer that keeps its distance: it retreats when the range is 1, attacks at range 2 or 3, and advances otherwise.


## Chapter 12: The Standard Library

Lua's standard library is small on purpose. It covers what an embedded language needs everywhere, and leaves the rest to the host program or to libraries. This chapter tours the parts not yet covered in depth: `table`, `math`, `io`, `os`, `load` and friends, and the packing functions in `string`. It ends by giving Skirmish save files.

### 12.1 What is in the box

| Library | Main contents |
| --- | --- |
| basic | `print`, `type`, `pairs`, `ipairs`, `select`, `tostring`, `tonumber`, `error`, `pcall`, `assert`, `load`, `dofile`, `setmetatable`, `rawget`, `next`, `collectgarbage` |
| `string` | searching, patterns, formatting, `pack`/`unpack` (Chapter 6 and below) |
| `table` | `insert`, `remove`, `concat`, `sort`, `unpack`, `pack`, `move` |
| `math` | functions and constants, random numbers, integer helpers |
| `utf8` | UTF-8 encoding and decoding (Chapter 6) |
| `io` | files and standard streams |
| `os` | time, dates, environment, files, exit |
| `coroutine` | Chapter 11 |
| `package` | `require` and its searchers (Chapter 9) |
| `debug` | introspection and hooks (Chapter 10) |

A host can open any subset of these. Game engines and sandboxes commonly leave out `io`, `os` and `debug`, so check what your environment provides.

### 12.2 table

```lua
local t = { 5, 3, 8 }
table.insert(t, 2, 4)                -- insert at position 2
print(table.concat(t, " "))
print(table.unpack({ "a", "b", "c" }, 2))
local packed = table.pack(1, nil, 3)
print(packed.n, packed[3])
local dest = table.move({ 1, 2, 3 }, 1, 3, 2, { 0 })   -- copy into another table at index 2
print(table.concat(dest, ","))
print(table.concat({ 1, 2, 3 }, ", ", 2, 3))
```

Output:

```text
5 4 3 8
b	c
3	3
0,1,2,3
2, 3
```

`table.concat` only joins strings and numbers; anything else raises an error. Convert other values with `tostring` first.

### 12.3 math

```lua
print(math.floor(3.7), math.ceil(3.2), math.abs(-4), math.max(3, 9, 2))
print(math.fmod(7, 3), math.fmod(-7, 3), -7 % 3)   -- fmod truncates, % floors
print(math.sqrt(16), math.exp(0), math.log(8, 2), math.log(100, 10))
print(("%.6f"):format(math.pi), math.huge, -math.huge)
print(math.tointeger(5.0), math.tointeger(5.5), math.ult(1, -1))
print(string.format("%.4f", math.sin(math.pi / 6)))
```

Output:

```text
3	4	4	9
1	-1	2
4.0	1.0	3.0	2.0
3.141593	inf	-inf
5	nil	true
0.5000
```

`math.ult(a, b)` compares integers as unsigned, which is handy for hash and bit tricks.

The listing formats `math.pi` explicitly because the two versions print floats differently. Lua 5.5 converts a float to a string so that it reads back as exactly the same number: it uses 14 significant digits when that is enough and up to 17 when it is not, so `print(math.pi)` shows `3.1415926535897931` and `print(1/3)` shows `0.33333333333333331`. Lua 5.4 always used 14 digits and prints `3.1415926535898`. Simple values such as `0.1` or `2.5` print the same in both. When output format matters, use `string.format`.

**Random numbers.** `math.random()` returns a float in [0, 1); `math.random(m)` an integer in [1, m]; `math.random(m, n)` an integer in [m, n]. Since 5.4 the generator is xoshiro256**, and it is seeded randomly at startup. `math.randomseed(x)` fixes the seed so a run can be repeated, which is essential for replays and tests:

```lua
math.randomseed(2025)
local a = { math.random(100), math.random(100), math.random(100) }
math.randomseed(2025)
local b = { math.random(100), math.random(100), math.random(100) }
print(a[1] == b[1] and a[2] == b[2] and a[3] == b[3])
```

Output:

```text
true
```

The sequence for a given seed may differ between Lua versions and builds, so do not ship data that depends on exact random values. For games that need identical results everywhere (lockstep multiplayer, shareable seeds), write your own small generator in Lua.

### 12.4 io

The `io` library uses file handles. `io.open(name, mode)` returns a handle or `nil, message`. Modes are `"r"`, `"w"`, `"a"`, with `"+"` for update and `"b"` for binary on systems that distinguish it.

```lua
local path = os.tmpname()
do
  local f <close> = assert(io.open(path, "w"))   -- closed automatically at block end
  f:write("first line\n", "second line\n", 42, "\n")
end

for line in io.lines(path) do io.write("[", line, "] ") end
print()

local f <close> = assert(io.open(path, "r"))
print(f:read("l"))          -- one line, without the newline
print(f:read("l"))
print(f:read("n"))          -- a number
print(f:read("a") == "\n")  -- the rest of the file
os.remove(path)
```

Output:

```text
[first line] [second line] [42] 
first line
second line
42
true
```

Read formats: `"l"` a line, `"L"` a line with its newline, `"n"` a number, `"a"` everything, or a number of bytes. `io.read` and `io.write` use standard input and output; `io.stderr:write(...)` writes errors. `f:seek(whence, offset)` moves within a file and returns the position, so `f:seek("end")` gives the file size.

### 12.5 os

```lua
print(type(os.time()), type(os.clock()))
local t = os.time({ year = 2026, month = 12, day = 22, hour = 12 })
print(os.date("!%Y-%m-%d", t) ~= nil)
local d = os.date("*t", os.time({ year = 2026, month = 3, day = 1, hour = 12 }))
print(d.year, d.month, d.day, d.yday)
print(os.difftime(t + 3600, t))
print(os.getenv("NO_SUCH_VARIABLE_HOPEFULLY"))
```

Output:

```text
number	number
true
2026	3	1	60
3600.0
nil
```

- `os.time()` returns the current time as a number of seconds; with a table it converts a date to that number.
- `os.date(format, t)` formats a time with `strftime` codes, or returns a table for `"*t"` (`"!*t"` for UTC).
- `os.clock()` returns CPU time used by the program, the right tool for timing code (Chapter 13).
- `os.getenv`, `os.remove`, `os.rename`, `os.tmpname`, `os.execute` and `os.exit` do what their names say.

### 12.6 load, loadfile and dofile

`load(chunk, name, mode, env)` compiles a string (or a function that returns pieces) into a function without running it. It returns `nil, message` on a syntax error. `mode` restricts the input to `"t"` text, `"b"` precompiled binary, or `"bt"` both; **always pass `"t"` for untrusted input**, because malformed bytecode can crash the interpreter. `env` sets the chunk's `_ENV`:

```lua
local f = load("return 2 + 3")
print(f())
print(load("return +"))                 -- a syntax error: nil and a message

local env = { x = 5 }
local g = load("y = x * 2; return y", "calc", "t", env)
print(g(), env.y, y)                    -- y went into env, not into _G
```

Output:

```text
5
nil	[string "return +"]:1: unexpected symbol near '+'
10	10	nil
```

`loadfile(path, mode, env)` does the same for a file, and `dofile(path)` loads and runs a file at once. These are the basis of configuration files and mods.

### 12.7 Binary data: string.pack and string.unpack

`string.pack(fmt, ...)` packs values into a binary string according to a format, and `string.unpack` reverses it. They read and write binary file formats and network protocols:

```lua
local data = string.pack("<i4 i2 z", 1000, -2, "hi")   -- little-endian int32, int16, zero-terminated string
print(#data)
local a, b, s, next_pos = string.unpack("<i4 i2 z", data)
print(a, b, s, next_pos)
print(string.packsize("<i4 i2 d"))
```

Output:

```text
9
1000	-2	hi	10
14
```

Common format codes: `b`/`B` signed and unsigned byte, `h`/`H` short, `i4`/`I4` 4-byte integer, `j` a Lua integer, `f` float, `d` double, `s4` a string preceded by a 4-byte length, `z` a zero-terminated string, `<` little-endian, `>` big-endian.

### 12.8 Project: saving and loading Skirmish

Skirmish needs save files. The simplest robust format is Lua itself: a serializer writes a table as a Lua table constructor with `%q`, and the loader reads it back with `load` in an empty environment, so a save file cannot call any functions.

```lua
local function serialize(v, indent)
  indent = indent or ""
  local t = type(v)
  if t == "number" or t == "boolean" or t == "nil" then
    return tostring(v)
  elseif t == "string" then
    return ("%q"):format(v)
  elseif t == "table" then
    local keys = {}
    for k in pairs(v) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b)
      if type(a) == type(b) then return a < b end
      return type(a) == "number"                -- numbers before strings
    end)
    local inner, lines = indent .. "  ", {}
    for _, k in ipairs(keys) do
      local key = type(k) == "string" and k:match("^[%a_][%w_]*$") and k
        or "[" .. serialize(k) .. "]"
      lines[#lines + 1] = inner .. key .. " = " .. serialize(v[k], inner) .. ","
    end
    return "{\n" .. table.concat(lines, "\n") .. "\n" .. indent .. "}"
  else
    error("cannot serialize a " .. t)
  end
end

local function save_string(state) return "return " .. serialize(state) end

local function load_string(src)
  local chunk, err = load(src, "savefile", "t", {})   -- text only, empty environment
  if not chunk then return nil, err end
  local ok, result = pcall(chunk)
  if not ok then return nil, result end
  return result
end

local state = {
  round = 3,
  fighters = {
    { name = "Pip", hp = 16, pos = { x = 2, y = 2 } },
    { name = "Grub \"the Grim\"", hp = 4, pos = { x = 3, y = 2 } },
  },
}
local text = save_string(state)
print(text)
local back = assert(load_string(text))
print(back.round, back.fighters[2].name, back.fighters[1].pos.x)
print(load_string("return os.exit()"))     -- a malicious save: os is not available
```

Output:

```text
return {
  fighters = {
    [1] = {
      hp = 16,
      name = "Pip",
      pos = {
        x = 2,
        y = 2,
      },
    },
    [2] = {
      hp = 4,
      name = "Grub \"the Grim\"",
      pos = {
        x = 3,
        y = 2,
      },
    },
  },
  round = 3,
}
3	Grub "the Grim"	2
nil	[string "savefile"]:1: attempt to index a nil value (global 'os')
```

Sorting the keys makes saves deterministic, so they diff cleanly in version control. The serializer does not handle cycles or shared references; for those, keep a table of already-written tables and emit references, or switch to a format such as JSON with a library.

### 12.9 Summary

- The standard library is small; hosts may remove `io`, `os` and `debug`.
- `table`, `math`, `io` and `os` cover arrays, numbers, files and time.
- Seed `math.random` for repeatable runs, but do not rely on identical sequences across versions.
- `load` with mode `"t"` and a custom environment safely evaluates text such as configs and saves.
- `string.pack` and `string.unpack` handle binary formats.

### Exercises

1. Write `read_file(path)` and `write_file(path, s)` using `<close>` handles and the `nil, message` convention.
2. Write a function that counts lines, words and bytes in a file, like the Unix `wc` command.
3. Implement a small deterministic random number generator (for example xorshift32) in pure Lua and show that it gives the same sequence on 5.4 and 5.5.
4. Extend the Skirmish serializer to support shared references and cycles.
5. Write a binary save format for Skirmish fighters with `string.pack`, and compare its size with the text format.


## Chapter 13: Performance and Garbage Collection

Lua is fast for an interpreted language, and most Lua code is fast enough without any tuning. When it is not, the cause is nearly always one of a handful of patterns: work in a hot loop that could be hoisted out, too many temporary tables or strings, or a garbage collector working harder than it needs to. This chapter shows how to measure, what to change, and how Lua's memory management works.

### 13.1 Measure first

Never optimise without measuring. `os.clock()` returns processor time and is precise enough for micro-benchmarks:

```lua
local function bench(label, f, n)
  n = n or 1
  local start = os.clock()
  for _ = 1, n do f() end
  local elapsed = os.clock() - start
  return label, elapsed
end

local _, t1 = bench("concat in a loop", function()
  local s = ""
  for i = 1, 20000 do s = s .. "x" end
end)
local _, t2 = bench("table.concat", function()
  local parts = {}
  for i = 1, 20000 do parts[i] = "x" end
  local s = table.concat(parts)
end)
print(t2 < t1)
```

Output:

```text
true
```

The listing prints only the comparison because timings vary between machines and runs. On the machine used for this book, the table version was more than ten times faster. Run each benchmark several times, compare like with like, and remember that a micro-benchmark only tells you about the code it measures.

For whole programs, use a profiler. A simple sampling profiler can be built from `debug.sethook` with a count hook (Section 13.6); for LÖVE there are libraries such as jprof and AppleCake, and LuaJIT has a built-in profiler (`-jp`).

### 13.2 Locals, upvalues and globals

Local variables live in VM registers; globals live in a table. Each global access is a table lookup, and a field like `math.sin` is two lookups. In a hot loop, cache them:

```lua
local function slow(n)
  local s = 0
  for i = 1, n do s = s + math.sin(i) end
  return s
end

local function fast(n)
  local sin = math.sin            -- one lookup instead of n
  local s = 0
  for i = 1, n do s = s + sin(i) end
  return s
end
print(slow(1000) == fast(1000))
```

Output:

```text
true
```

The gain is real but modest, typically 10 to 30 percent in a tight loop. Do this in hot paths, not everywhere.

### 13.3 Seeing the bytecode

`luac -l` lists the virtual machine instructions a chunk compiles to. This listing is from `luac5.4 -l -p` on a three-line file; 5.5 produces very similar code:

```lua
-- not run: the source of the listing below
local a, b = 1, 2
local c = a + b * 2
print(c)
```

```text
main <b.lua:0,0> (11 instructions)
0+ params, 5 slots, 1 upvalue, 3 locals, 2 constants, 0 functions
	1	[1]	VARARGPREP	0
	2	[1]	LOADI    	0 1
	3	[1]	LOADI    	1 2
	4	[2]	MULK     	2 1 0	; 2
	5	[2]	MMBINK   	1 0 8 0	; __mul 2
	6	[2]	ADD      	2 0 2
	7	[2]	MMBIN    	0 2 6	; __add
	8	[3]	GETTABUP 	3 0 1	; _ENV "print"
	9	[3]	MOVE     	4 2
	10	[3]	CALL     	3 2 1	; 1 in 0 out
	11	[3]	RETURN   	3 1 1	; 0 out
```

Notice that the locals `a`, `b` and `c` are registers 0, 1 and 2, arithmetic works directly on registers, and the global `print` needs a `GETTABUP` lookup in `_ENV`. The `MMBIN` instructions are only executed if the arithmetic needs a metamethod.

### 13.4 Tables and allocation

Every `{}` allocates memory that the garbage collector must later reclaim. Most performance problems in Lua games come from creating many short-lived tables every frame, such as a new vector for every intermediate result.

- **Reuse tables** instead of creating new ones in hot loops. Clear an array by setting its elements to `nil`, or keep a count and overwrite.
- **Fill arrays in order** from index 1, so elements stay in the array part.
- **Use constructors with known contents**, `{x, y, z}`, which allocate the right size at once, instead of empty tables grown by assignment. In Lua 5.5, `table.create(nseq, nrec)` preallocates an empty table with room for `nseq` array elements and `nrec` other fields, which avoids repeated resizing when you know the final size.
- **Avoid closures in hot loops.** A `function` expression inside a loop creates a new closure on every iteration.
- **Prefer numeric fields for very hot data.** Some engines store positions in parallel arrays (`xs[i]`, `ys[i]`) instead of one table per entity, which removes almost all allocation.

An object pool reuses tables for objects that are created and destroyed often, such as bullets and particles:

```lua
local Pool = {}
Pool.__index = Pool

function Pool.new(make) return setmetatable({ free = {}, make = make, created = 0 }, Pool) end
function Pool:get()
  local obj = table.remove(self.free)
  if not obj then
    obj = self.make()
    self.created = self.created + 1
  end
  return obj
end
function Pool:put(obj) self.free[#self.free + 1] = obj end

local bullets = Pool.new(function() return { x = 0, y = 0, alive = false } end)
for frame = 1, 100 do
  local b = bullets:get()        -- fire one bullet per frame
  b.x, b.y, b.alive = 0, 0, true
  bullets:put(b)                 -- it hits something at once and returns
end
print("tables created:", bullets.created)
```

Output:

```text
tables created:	1
```

### 13.5 Strings

Strings are interned: equal short strings share one copy, so comparing strings is a pointer comparison and using them as table keys is fast. Creating new strings is not free, though:

- Build long strings with a table and `table.concat` (Chapter 6).
- Avoid `string.format` and `..` in per-frame code when the result does not change; cache it.
- `tostring(number)` allocates a string. In a game HUD, update text only when the number changes.

### 13.6 A sampling profiler in a dozen lines

`debug.sethook` with a count hook calls a function every N VM instructions. Recording `debug.getinfo(2, "Sl")` at each call gives a statistical profile of where time goes:

```lua
local samples = {}
local function hook()
  local info = debug.getinfo(2, "Sl")
  if info then
    local key = info.short_src .. ":" .. (info.currentline or 0)
    samples[key] = (samples[key] or 0) + 1
  end
end

local function busy()
  local s = 0
  for i = 1, 200000 do s = s + i % 7 end   -- the hot line
  return s
end

debug.sethook(hook, "", 100)
busy()
debug.sethook()

local best, best_n = nil, 0
for k, n in pairs(samples) do if n > best_n then best, best_n = k, n end end
print(best ~= nil, best_n > 10)
```

Output:

```text
true	true
```

Printing `best` would show the file name and the line number of the loop. The profiler slows the program while it runs, but the proportions it reports are what you need to find a hot spot.

### 13.7 How the garbage collector works

Lua frees memory automatically with a mark-and-sweep collector: it marks every object reachable from the roots (the registry, the main thread's stack, globals), then frees the rest. You never free memory yourself, but you control when objects become unreachable, and you can tune the collector.

Lua has two modes:

- **Incremental** mode interleaves small steps of collection with your program, so there are no long pauses. Its `pause` parameter controls how long it waits before starting a new cycle, and `stepmul` how much work each step does.
- **Generational** mode, available since 5.4, collects young objects often and old objects rarely, based on the observation that most objects die young. It suits programs that allocate many short-lived objects, such as games.

Lua 5.5 makes the major collections of generational mode incremental too, so even full collections no longer cause one long pause. It also replaces the old `"setpause"` and `"setstepmul"` options with a single `"param"` option.

`collectgarbage` controls it:

```lua
print(math.type(collectgarbage("count")))   -- memory in use, in kilobytes (a float)
local before = collectgarbage("count")
do
  local junk = {}
  for i = 1, 100000 do junk[i] = { i } end
end
collectgarbage("collect")                   -- a full collection now
print(collectgarbage("count") < before + 100)
collectgarbage("step")                      -- do one incremental step
print(collectgarbage("isrunning"))
```

Output:

```text
float
true
true
```

| Call | Effect |
| --- | --- |
| `collectgarbage("collect")` | Full collection now. |
| `collectgarbage("count")` | Kilobytes in use. |
| `collectgarbage("step", n)` | Perform a step; returns true if a cycle finished. |
| `collectgarbage("stop")` / `("restart")` | Pause and resume automatic collection. |
| `collectgarbage("incremental")` / `("generational")` | Switch mode; returns the previous mode. |
| `collectgarbage("param", name, value)` | 5.5: read or set `"pause"`, `"stepmul"`, `"stepsize"` and generational parameters. |
| `collectgarbage("setpause", v)` / `("setstepmul", v)` | 5.4 only: the older way to tune incremental mode. |

A common game technique is to stop automatic collection and call `collectgarbage("step")` with a small budget once per frame, or to run a full collection on loading screens where a pause does not matter.

### 13.8 Weak tables and finalizers

A **weak table** holds references that do not keep objects alive. Set the metatable field `__mode` to `"k"` (weak keys), `"v"` (weak values) or `"kv"`:

```lua
local cache = setmetatable({}, { __mode = "v" })   -- values may be collected
cache.big = { data = string.rep("x", 1000) }
collectgarbage("collect")
print(cache.big)                                   -- nothing else referred to it

local props = setmetatable({}, { __mode = "k" })    -- extra data attached to objects
local obj = {}
props[obj] = "selected"
print(props[obj])
obj = nil
collectgarbage("collect")
local n = 0
for _ in pairs(props) do n = n + 1 end
print(n)
```

Output:

```text
nil
selected
0
```

Weak-valued tables make memoisation caches that do not leak; weak-keyed tables attach data to objects you do not own without keeping them alive. Strings and numbers are values, not objects, so they are never removed from weak tables.

A **finalizer** is a `__gc` metamethod, called before an object is freed. It must be present in the metatable when `setmetatable` is called:

```lua
local log = {}
do
  local res = setmetatable({ name = "texture" }, {
    __gc = function(self) log[#log + 1] = "freed " .. self.name end,
  })
end
collectgarbage("collect")
print(log[1])
```

Output:

```text
freed texture
```

Finalizers run at an unpredictable time, so never rely on them for anything that must happen promptly, such as closing a file or saving data. Use `<close>` for that, and keep `__gc` as a safety net, mainly for userdata that wraps C resources.

### 13.9 LuaJIT

LuaJIT is a separate, very fast implementation of Lua 5.1 with a tracing just-in-time compiler. It is the Lua inside LÖVE and OpenResty, and in tight numeric code it can run many times faster than standard Lua. Points to know:

- Its language is Lua 5.1 plus a few extensions: no integer subtype, no `//` or bitwise operators (use the `bit` library), no `<const>`/`<close>`, and `setfenv` instead of `_ENV`.
- Its **FFI** library calls C functions and uses C structs directly from Lua, without writing a C binding, and C arrays of structs avoid table overhead entirely.
- Code the JIT cannot compile ("NYI" operations such as some string functions or `pairs` in older versions) falls back to the interpreter, which is still fast.

Write portable Lua where you can, and check which dialect your engine uses before using features from this book's later versions.

### 13.10 Summary

- Measure with `os.clock` and a profiler before changing anything.
- Cache globals and fields in locals in hot loops; avoid closures and table creation there.
- Reuse tables, use pools for frequently created objects, and build strings with `table.concat`.
- The collector is incremental or generational; 5.5 makes major generational collections incremental and adds `collectgarbage("param", ...)`.
- Weak tables give caches that do not leak; finalizers are a safety net, not a cleanup mechanism.

### Exercises

1. Benchmark `t[#t + 1] = v` against `table.insert(t, v)` for one million inserts, five runs each.
2. Write a `Vec2` pool and a version of `step_towards` that writes into an existing vector instead of creating a new one.
3. Extend the sampling profiler to report the top five lines with their percentage of samples.
4. Use a weak-valued cache to memoise an expensive function, and show with `collectgarbage("count")` that the cache does not grow without limit.
5. Measure the memory used by one million `{x, y}` tables versus two arrays of one million numbers each.


## Chapter 14: The C API: Embedding and Extending

Lua was built to be embedded. A C or C++ program creates a Lua state, runs scripts in it, calls Lua functions and exposes its own functions and data to scripts. The same API lets you write Lua modules in C for speed or to reach system libraries. This chapter covers the parts of the C API you need in practice: the stack, calling in both directions, registering functions, userdata with metatables, the registry, and how a game engine typically wires it all together.

All C examples in this chapter were compiled with GCC against the Lua 5.4 headers (`gcc -I/usr/include/lua5.4 file.c -llua5.4`) and run; the output shown is what they printed. The code also builds against Lua 5.5, whose API is largely the same. The 5.5 additions most relevant here are `luaL_openselectedlibs`, for opening only some standard libraries, and `luaL_makeseed`.

### 14.1 The virtual stack

Every exchange between C and Lua goes through a *virtual stack* belonging to the Lua state. C pushes values onto it, Lua functions find their arguments on it, and results come back on it. Positions are addressed by index: `1` is the bottom, `-1` the top, `-2` just below the top.

| Operation | Functions |
| --- | --- |
| Push a value | `lua_pushnil`, `lua_pushboolean`, `lua_pushinteger`, `lua_pushnumber`, `lua_pushstring`, `lua_pushcfunction`, `lua_newtable` |
| Read a value | `lua_toboolean`, `lua_tointeger`, `lua_tonumber`, `lua_tostring`, `lua_touserdata` |
| Check an argument | `luaL_checkinteger`, `luaL_checknumber`, `luaL_checkstring`, `luaL_optinteger`, `luaL_checkudata` |
| Types | `lua_type`, `lua_isnumber`, `lua_isstring`, `lua_istable` |
| Stack management | `lua_gettop`, `lua_settop`, `lua_pop`, `lua_pushvalue`, `lua_rotate`, `lua_insert`, `lua_remove` |
| Tables | `lua_getfield`, `lua_setfield`, `lua_geti`, `lua_seti`, `lua_rawget`, `lua_createtable` |
| Globals | `lua_getglobal`, `lua_setglobal` |

The golden rule: **keep the stack balanced.** Every function that pushes should leave the stack as the caller expects, so pop what you no longer need. Most C API bugs are stack imbalances, and `lua_gettop` is the tool for finding them.

### 14.2 Embedding: running Lua from C

The smallest useful host creates a state, opens the standard libraries, runs a script, reads a global and calls a Lua function:

```c
/* host.c: embed Lua, run a script, read a global and call a Lua function */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

int main(void) {
    lua_State *L = luaL_newstate();          /* a new, empty interpreter */
    luaL_openlibs(L);                        /* load the standard libraries */

    const char *script =
        "difficulty = 'hard'\n"
        "function damage(base, armour)\n"
        "  return math.max(1, base - armour), 'hit'\n"
        "end\n";
    if (luaL_dostring(L, script) != LUA_OK) {
        fprintf(stderr, "error: %s\n", lua_tostring(L, -1));
        lua_close(L);
        return 1;
    }

    lua_getglobal(L, "difficulty");          /* push the global's value */
    printf("difficulty = %s\n", lua_tostring(L, -1));
    lua_pop(L, 1);                           /* keep the stack balanced */

    lua_getglobal(L, "damage");              /* push the function */
    lua_pushinteger(L, 10);                  /* first argument */
    lua_pushinteger(L, 4);                   /* second argument */
    if (lua_pcall(L, 2, 2, 0) != LUA_OK) {   /* 2 args, 2 results, no handler */
        fprintf(stderr, "error: %s\n", lua_tostring(L, -1));
    } else {
        long long dmg = lua_tointeger(L, -2);
        const char *kind = lua_tostring(L, -1);
        printf("damage = %lld (%s)\n", dmg, kind);
        lua_pop(L, 2);
    }
    printf("stack size at end: %d\n", lua_gettop(L));
    lua_close(L);
    return 0;
}
```

Output:

```text
difficulty = hard
damage = 6 (hit)
stack size at end: 0
```

`lua_pcall(L, nargs, nresults, msgh)` is the protected call: it never lets an error escape into C, and returns a status code with the error message on the stack. Always use it for calls into script code, because an unprotected error in Lua `longjmp`s past your C frames.

### 14.3 Extending: calling C from Lua

A C function that Lua can call has the type `int f(lua_State *L)`. It reads its arguments from the stack (index 1 is the first argument), pushes its results, and returns how many results it pushed. The `luaL_check*` functions validate arguments and raise a properly worded Lua error if they are wrong:

```c
/* cfunc.c: expose a C function to Lua scripts */
#include <stdio.h>
#include <math.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

/* distance(x1, y1, x2, y2) -> number */
static int l_distance(lua_State *L) {
    double x1 = luaL_checknumber(L, 1), y1 = luaL_checknumber(L, 2);
    double x2 = luaL_checknumber(L, 3), y2 = luaL_checknumber(L, 4);
    lua_pushnumber(L, hypot(x2 - x1, y2 - y1));
    return 1;                                /* number of results */
}

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);
    lua_register(L, "distance", l_distance); /* set the global 'distance' */
    (void)luaL_dostring(L, "print(distance(0, 0, 3, 4))");
    if (luaL_dostring(L, "print(distance(0, 0, 'three', 4))") != LUA_OK) {
        printf("caught: %s\n", lua_tostring(L, -1));
        lua_pop(L, 1);
    }
    lua_close(L);
    return 0;
}
```

Output:

```text
5.0
caught: [string "print(distance(0, 0, 'three', 4))"]:1: bad argument #3 to 'distance' (number expected, got string)
```

The error message, including the argument number and the function name, is generated by `luaL_checknumber`. Scripts get the same quality of errors from your C functions as from the standard library.

### 14.4 Writing a C module

A C module is a shared library with an entry point named `luaopen_<name>`. When Lua code calls `require("counter")` and the searcher finds `counter.so` (or `counter.dll`) along `package.cpath`, it calls `luaopen_counter`, which returns the module table. This module also defines a *userdata* type: a block of memory managed by Lua, with a metatable giving it methods:

```c
/* counter.c: a C module with a userdata type, loaded with require("counter") */
#include <lua.h>
#include <lauxlib.h>

typedef struct { lua_Integer value, step; } Counter;
#define COUNTER_MT "Skirmish.Counter"

static Counter *check_counter(lua_State *L) {
    return (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
}

static int counter_new(lua_State *L) {                /* counter.new(step) */
    lua_Integer step = luaL_optinteger(L, 1, 1);
    Counter *c = (Counter *)lua_newuserdatauv(L, sizeof(Counter), 0);
    c->value = 0;
    c->step = step;
    luaL_setmetatable(L, COUNTER_MT);
    return 1;
}

static int counter_tick(lua_State *L) {               /* c:tick() */
    Counter *c = check_counter(L);
    c->value += c->step;
    lua_pushinteger(L, c->value);
    return 1;
}

static int counter_tostring(lua_State *L) {
    Counter *c = check_counter(L);
    lua_pushfstring(L, "Counter(%d, step %d)", (int)c->value, (int)c->step);
    return 1;
}

static const luaL_Reg methods[] = {
    { "tick", counter_tick },
    { "__tostring", counter_tostring },
    { NULL, NULL }
};

static const luaL_Reg functions[] = {
    { "new", counter_new },
    { NULL, NULL }
};

int luaopen_counter(lua_State *L) {
    luaL_newmetatable(L, COUNTER_MT);        /* the type's metatable */
    luaL_setfuncs(L, methods, 0);
    lua_pushvalue(L, -1);
    lua_setfield(L, -2, "__index");          /* methods found through __index */
    lua_pop(L, 1);
    luaL_newlib(L, functions);               /* the module table */
    return 1;
}
```

Build it as a shared library and use it from Lua:

```text
gcc -O2 -shared -fPIC -I/usr/include/lua5.4 counter.c -o counter.so
```

```lua
-- not run by the Lua checker: needs counter.so; it was run with lua5.4
package.cpath = "./?.so;" .. package.cpath
local counter = require("counter")
local c = counter.new(5)
c:tick(); c:tick()
print(c:tick(), tostring(c))
print(pcall(c.tick, {}))      -- a wrong self is rejected by luaL_checkudata
```

Output:

```text
15	Counter(15, step 5)
false	bad argument #1 to '?' (Skirmish.Counter expected, got table)
```

Key points:

- `lua_newuserdatauv` allocates memory that Lua's garbage collector owns. Never keep a C pointer to it after the userdata becomes unreachable.
- `luaL_newmetatable` creates a metatable registered under a unique name; `luaL_checkudata` checks that an argument really is a userdata with that metatable. This type check is what stops a script from passing a table where a `Counter` is expected and crashing your program.
- Giving the metatable an `__index` that points to itself makes the C functions available as methods, exactly like a Lua class (Chapter 8).
- Add a `__gc` metamethod if the userdata owns external resources (a file, a texture), and a `__close` metamethod so scripts can release it deterministically.

### 14.5 The registry and references

C code often needs to hold on to Lua values between calls, for example a callback a script registered, or the table returned by a rules script. C variables cannot hold Lua values directly, because the garbage collector would not know about them. Instead, store them in the **registry**, a table only C code can reach, at pseudo-index `LUA_REGISTRYINDEX`:

- `int ref = luaL_ref(L, LUA_REGISTRYINDEX)` pops the top value, stores it and returns an integer key.
- `lua_rawgeti(L, LUA_REGISTRYINDEX, ref)` pushes the value back.
- `luaL_unref(L, LUA_REGISTRYINDEX, ref)` releases it.

Upvalues of C closures (`lua_pushcclosure`) are the other way for C functions to keep private Lua state.

### 14.6 Errors, coroutines and threads

- Inside a C function called from Lua, raise errors with `luaL_error(L, fmt, ...)` or `lua_error(L)`. They unwind through C with `longjmp` (or a C++ exception if Lua is compiled as C++), so do not leave resources unreleased on the C stack: allocate through userdata, or use `lua_toclose` to mark a stack slot to be closed on error.
- A C function cannot simply call `lua_yield` from inside a nested `lua_call`. To allow scripts to yield through your C code, use `lua_callk` / `lua_pcallk` / `lua_yieldk` with a continuation function.
- A `lua_State` is not thread-safe. Use one state per OS thread, or protect a shared state with a lock. Separate states share nothing, which is ideal for running independent scripts in parallel.
- For untrusted scripts, set an instruction limit with `lua_sethook` and a memory limit with a custom allocator passed to `lua_newstate` (Chapter 16).

### 14.7 Binding generators and C++

Writing bindings by hand is educational but slow for large APIs. In C++, **sol2** (sol3) is the most widely used binding library: it binds classes, functions and containers with a few lines of template code. **LuaBridge3** is a lighter alternative. In LuaJIT, the **FFI** removes the need for most bindings: you declare C functions and structs in a string and call them directly. Whatever tool you use, the concepts of this chapter (stack, userdata, metatables, registry, protected calls) are what it generates for you.

### 14.8 Project: a C core for Skirmish

Many engines split work this way: the C or C++ core owns the data and the main loop, while gameplay rules live in Lua so designers can change them without recompiling. This host keeps the units in C structs, converts them to Lua tables, and asks a rules script to resolve each attack. The script also gets a small `host` table to talk back to the engine.

```lua
-- not run on its own: rules.lua is loaded by the C host below
-- rules.lua: game rules that designers can change without recompiling
local rules = {}

function rules.resolve_attack(attacker, defender)
  local dmg = math.max(1, attacker.atk - defender.armour)
  if attacker.class == "rogue" and defender.hp < 10 then dmg = dmg * 2 end
  return { damage = dmg, text = attacker.name .. " hits " .. defender.name }
end

host.log("rules loaded, version " .. host.version)
return rules
```

```c
/* skirmish_host.c: a C game core that delegates combat rules to Lua */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

typedef struct { const char *name, *class; int hp, atk, armour; } Unit;

static int host_log(lua_State *L) {                 /* host.log(msg) */
    printf("[lua] %s\n", luaL_checkstring(L, 1));
    return 0;
}

static void push_unit(lua_State *L, const Unit *u) { /* C struct -> Lua table */
    lua_createtable(L, 0, 5);
    lua_pushstring(L, u->name);  lua_setfield(L, -2, "name");
    lua_pushstring(L, u->class); lua_setfield(L, -2, "class");
    lua_pushinteger(L, u->hp);   lua_setfield(L, -2, "hp");
    lua_pushinteger(L, u->atk);  lua_setfield(L, -2, "atk");
    lua_pushinteger(L, u->armour); lua_setfield(L, -2, "armour");
}

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);

    /* expose a 'host' table to scripts */
    lua_createtable(L, 0, 2);
    lua_pushcfunction(L, host_log);  lua_setfield(L, -2, "log");
    lua_pushstring(L, "1.0");        lua_setfield(L, -2, "version");
    lua_setglobal(L, "host");

    /* load rules.lua and keep the returned table in the registry */
    if (luaL_dofile(L, "rules.lua") != LUA_OK) {
        fprintf(stderr, "rules failed: %s\n", lua_tostring(L, -1));
        return 1;
    }
    int rules_ref = luaL_ref(L, LUA_REGISTRYINDEX);  /* pops the table */

    Unit units[] = { { "Pip", "fighter", 20, 6, 1 }, { "Nix", "rogue", 8, 5, 0 },
                     { "Grub", "goblin", 9, 4, 2 } };
    int pairs[][2] = { { 0, 2 }, { 1, 2 }, { 2, 0 } };

    for (int i = 0; i < 3; i++) {
        Unit *a = &units[pairs[i][0]], *d = &units[pairs[i][1]];
        lua_rawgeti(L, LUA_REGISTRYINDEX, rules_ref);  /* push rules */
        lua_getfield(L, -1, "resolve_attack");         /* push rules.resolve_attack */
        push_unit(L, a);
        push_unit(L, d);
        if (lua_pcall(L, 2, 1, 0) != LUA_OK) {
            fprintf(stderr, "rule error: %s\n", lua_tostring(L, -1));
            lua_pop(L, 2);
            continue;
        }
        lua_getfield(L, -1, "damage");
        lua_getfield(L, -2, "text");
        int dmg = (int)lua_tointeger(L, -2);
        d->hp -= dmg;
        printf("%s for %d, %s has %d hp\n", lua_tostring(L, -1), dmg, d->name, d->hp);
        lua_pop(L, 4);                                 /* damage, text, result, rules */
    }
    luaL_unref(L, LUA_REGISTRYINDEX, rules_ref);
    printf("stack size at end: %d\n", lua_gettop(L));
    lua_close(L);
    return 0;
}
```

Output:

```text
[lua] rules loaded, version 1.0
Pip hits Grub for 4, Grub has 5 hp
Nix hits Grub for 6, Grub has -1 hp
Grub hits Pip for 3, Pip has 17 hp
stack size at end: 0
```

The rogue's double damage against a weakened target came from the Lua rule, not the C code. A designer can change `rules.lua` and rerun the game with no compiler involved. (The core does not yet stop a unit at 0 hp from attacking; that is Exercise 5.)

### 14.9 Summary

- C and Lua exchange values through a virtual stack; keep it balanced.
- Embed with `luaL_newstate`, `luaL_openlibs` and `lua_pcall`; extend with `int f(lua_State *L)` functions.
- C modules export `luaopen_<name>`; userdata with a named metatable gives safe, typed C objects.
- Hold Lua values from C through the registry with `luaL_ref`.
- Use protected calls, continuations for yielding, one state per thread, and hooks and allocators to limit untrusted code.

### Exercises

1. Extend `host.c` so it reads a file name from the command line, runs it, and prints a traceback using `luaL_traceback` when the script fails.
2. Add a `reset` method and a `__eq` metamethod to the `Counter` userdata.
3. Write a C function `sum(t)` that takes a Lua array and returns the sum of its numbers, raising an error for non-numbers.
4. Make the Skirmish host call an optional Lua function `on_death(unit)` stored in the registry when a unit's hp reaches 0.
5. Fix the Skirmish host so units at 0 hp or less no longer attack, and let `rules.lua` decide the turn order by returning a list of unit names.


## Chapter 15: Lua in Games: LÖVE, Defold and Roblox

Lua's largest audience is game developers. This chapter looks at three environments you are likely to meet: **LÖVE**, a free 2D framework where your whole game is Lua; **Defold**, a free engine with an editor that scripts game objects in Lua; and **Roblox**, whose language Luau grew out of Lua 5.1. For each, it covers the programming model, the dialect differences from the Lua 5.5 taught in this book, and a working example. It ends by putting Skirmish on screen with LÖVE.

The examples in this chapter need their engines, so they are marked "not run" for the book's Lua checker. The Skirmish LÖVE front end in Section 15.6 was smoke-tested under LuaJIT 2.1 and Lua 5.4 with a stub of the LÖVE API that calls `love.load`, `love.update` and `love.draw`; it was not run inside LÖVE itself.

### 15.1 Which Lua is inside?

| Environment | Language | Notes |
| --- | --- | --- |
| LÖVE 11.5 | LuaJIT 2.1 (Lua 5.1 plus extensions) | Has `goto`, the `bit` library and the FFI; no integers, `//`, `<const>` or `<close>`. |
| Defold | LuaJIT on most platforms, Lua 5.1 semantics | Write code that runs on plain 5.1, because some platforms use the standard interpreter. |
| Roblox | Luau (derived from Lua 5.1) | Adds gradual types, `continue`, `+=`, string interpolation; no `goto`; sandboxed. |
| Neovim, many tools | LuaJIT | See Chapter 16. |
| Custom engines | Usually Lua 5.4 or 5.5, or LuaJIT | Whatever the developers embedded. |

The practical consequence: the core of this book (tables, functions, closures, metatables, coroutines, modules) works everywhere. The newer features work only on 5.4 and 5.5: integer division, bitwise operators, `<const>`, `<close>`, `global` declarations and named varargs. Keep game logic to the common subset when it must run in several places.

Lua 5.1 and LuaJIT also differ in one structural way. They have no `_ENV`; instead each function has an *environment* set with `setfenv(f, env)` and read with `getfenv(f)`. Sandboxing code that uses `load(src, name, "t", env)` in 5.4 uses `setfenv(loadstring(src), env)` in 5.1.

### 15.2 LÖVE: the callback model

A LÖVE game is a folder with a `main.lua` file. LÖVE calls functions you define in the global `love` table:

| Callback | When it runs |
| --- | --- |
| `love.load()` | once, at start-up |
| `love.update(dt)` | every frame, with the seconds since the last frame |
| `love.draw()` | every frame, after `update`; all drawing happens here |
| `love.keypressed(key)`, `love.mousepressed(x, y, button)` | on input events |
| `love.conf(t)` | in `conf.lua`, before the window opens, to set window size and modules |

A minimal game that moves a square with the arrow keys:

```lua
-- not run: needs LÖVE
local player = { x = 100, y = 100, speed = 200 }

function love.update(dt)
  if love.keyboard.isDown("right") then player.x = player.x + player.speed * dt end
  if love.keyboard.isDown("left")  then player.x = player.x - player.speed * dt end
  if love.keyboard.isDown("down")  then player.y = player.y + player.speed * dt end
  if love.keyboard.isDown("up")    then player.y = player.y - player.speed * dt end
end

function love.draw()
  love.graphics.rectangle("fill", player.x, player.y, 32, 32)
end
```

Run it with `love .` in the folder. Multiplying movement by `dt` makes speed independent of frame rate. LÖVE's modules cover graphics, audio, input, physics (Box2D through `love.physics`), file system access sandboxed to the game folder and a save directory, threads with message channels, and more.

### 15.3 LÖVE patterns worth knowing

- **Separate logic from drawing.** Keep game state and rules in plain Lua modules with no `love.*` calls, as Skirmish does. They can then be tested with standalone Lua (Chapter 10).
- **Fixed time step for simulations.** Accumulate `dt` and advance the simulation in fixed steps, so physics and turn timing do not depend on frame rate. Section 15.6 does this.
- **Game states.** Represent menus, play and pause as tables with their own `update`, `draw` and `keypressed`, and forward the callbacks to the current state.
- **Coroutines for sequences.** Cutscenes, tutorials and timed events read naturally as coroutines resumed from `love.update` (Chapter 11).
- **Libraries.** Common pure-Lua libraries include *bump.lua* (collision), *anim8* (sprite animation), *hump* and *knife* (utilities), and *STI* (Tiled maps). Copy them into your project.
- **Distribution.** A `.love` file is just a zip of the game folder. LÖVE's wiki documents how to fuse it with the engine into a standalone executable for each platform.

At the time of writing, 11.5 (December 2023) is the current stable LÖVE release, and version 12.0 is in development. Check the LÖVE wiki for API changes before upgrading a project.

### 15.4 Defold: scripts on game objects

Defold is a free, source-available 3D-capable engine popular for 2D and mobile games. You build scenes from *game objects* in its editor, and attach `.script` files written in Lua. A script defines lifecycle functions that receive `self`, a table holding that instance's state:

```lua
-- not run: needs Defold (player.script)
go.property("speed", 200)                  -- editable in the editor

function init(self)
  msg.post(".", "acquire_input_focus")     -- ask for input events
  self.dir = vmath.vector3()
end

function update(self, dt)
  local pos = go.get_position()
  go.set_position(pos + self.dir * self.speed * dt)
  self.dir = vmath.vector3()
end

function on_input(self, action_id, action)
  if action_id == hash("right") then self.dir.x = 1
  elseif action_id == hash("left") then self.dir.x = -1 end
end

function on_message(self, message_id, message, sender)
  if message_id == hash("hit") then
    print("hit for " .. message.damage)
  end
end
```

Points that differ from plain Lua:

- Game objects communicate by **message passing** (`msg.post(receiver, message_id, table)`), which arrives in `on_message`. There are no direct references between scripts' internals.
- Identifiers are **hashes** (`hash("right")`) for speed, compared by value.
- Vector maths uses the built-in `vmath` library (`vector3`, `quat`, `matrix4`).
- Shared code lives in ordinary `.lua` modules loaded with `require`, which is where you put engine-independent logic.

### 15.5 Roblox and Luau

Roblox experiences are scripted in **Luau**, a language derived from Lua 5.1 that Roblox has extended with gradual typing and other features, and open-sourced. Most of this book applies directly. The main differences:

| Feature | Luau |
| --- | --- |
| Types | Optional annotations, `local hp: number = 10`, checked by the type checker in `--!strict` mode |
| Compound assignment | `x += 1`, `s ..= "!"` |
| `continue` | A real `continue` statement in loops |
| String interpolation | `` `{name} has {hp} hp` `` with backticks |
| If-expressions | `local label = if hp > 0 then "alive" else "down"` |
| Generalised iteration | `for k, v in t do` without `pairs` |
| Floor division | `//` is supported |
| Missing from Lua 5.4/5.5 | `goto`, integer subtype, `<const>`, `<close>`, `_ENV`, `global` |
| Libraries | `io`, `os` (mostly), `debug` and `load` of bytecode are unavailable or restricted; Roblox adds `task`, `buffer`, `vector` and the engine API |

A server script that damages players who touch a part:

```lua
-- not run: Luau, needs Roblox Studio (a Script inside a Part)
--!strict
local part = script.Parent :: BasePart
local DAMAGE = 10
local cooldown: { [Player]: boolean } = {}

part.Touched:Connect(function(hit: BasePart)
  local character = hit.Parent
  local humanoid = character and character:FindFirstChildOfClass("Humanoid")
  local player = character and game.Players:GetPlayerFromCharacter(character)
  if not humanoid or not player or cooldown[player] then return end
  cooldown[player] = true
  humanoid:TakeDamage(DAMAGE)
  print(`{player.Name} took {DAMAGE} damage`)
  task.wait(1)                          -- yield this handler for one second
  cooldown[player] = nil
end)
```

The Roblox programming model is event-driven: you connect functions to *signals* such as `Touched`, `PlayerAdded` or `Heartbeat`. Code runs either on the server (`Script`) or on each player's device (`LocalScript`), and the two talk through `RemoteEvent` and `RemoteFunction` objects. Never trust the client: validate everything that arrives from a `RemoteEvent` on the server, because exploiters can send anything.

### 15.6 Project: Skirmish on screen with LÖVE

Because the Skirmish modules from Chapter 9 contain no engine calls and use only Lua 5.1-compatible features, they run unchanged under LÖVE's LuaJIT. Put the `skirmish` folder next to this `main.lua` and `conf.lua`:

```lua
-- not run: needs LÖVE (smoke-tested with a stub, see the chapter introduction)
-- main.lua: a LÖVE front end for Skirmish (LÖVE 11.x, LuaJIT)
local sk = require("skirmish")
local V = sk.Vec2

local TILE = 48
local arena, winner, timer
local STEP = 0.6                     -- seconds between rounds

local function new_game()
  arena = sk.Arena.new()
  arena:add(sk.Fighter.new{ name = "Pip", team = "hero", pos = V(1, 1), hp = 20, atk = 5 })
  arena:add(sk.Fighter.new{ name = "Wren", team = "hero", pos = V(1, 3), hp = 12, atk = 3, range = 3 })
  arena:add(sk.Fighter.new{ name = "Grub", team = "goblin", pos = V(6, 2), hp = 12, atk = 4 })
  arena:add(sk.Fighter.new{ name = "Snag", team = "goblin", pos = V(6, 4), hp = 10, atk = 3 })
  winner, timer = nil, 0
end

function love.load()
  love.window.setTitle("Skirmish")
  love.graphics.setFont(love.graphics.newFont(14))
  new_game()
end

function love.update(dt)
  if winner then return end
  timer = timer + dt
  if timer >= STEP then                 -- advance the simulation in fixed steps
    timer = timer - STEP
    for _, f in ipairs(arena.fighters) do
      if f:alive() then f:act(arena) end
    end
    winner = arena:winner()
  end
end

function love.draw()
  for _, f in ipairs(arena.fighters) do
    local x, y = f.pos.x * TILE, f.pos.y * TILE
    if f:alive() then
      if f.team == "hero" then love.graphics.setColor(0.3, 0.6, 1) else love.graphics.setColor(0.4, 0.8, 0.3) end
    else
      love.graphics.setColor(0.4, 0.4, 0.4)
    end
    love.graphics.rectangle("fill", x, y, TILE - 4, TILE - 4, 6, 6)
    love.graphics.setColor(1, 1, 1)
    love.graphics.print(("%s %d"):format(f.name, f.hp), x, y + TILE - 2)
  end
  local first = math.max(1, #arena.lines - 5)          -- last six log lines
  for i = first, #arena.lines do
    love.graphics.print(arena.lines[i], 10, 300 + (i - first) * 18)
  end
  if winner then love.graphics.print(winner .. " win! Press R to restart", 10, 270) end
end

function love.keypressed(key)
  if key == "r" then new_game() end
  if key == "escape" then love.event.quit() end
end
```

```lua
-- not run: needs LÖVE
function love.conf(t)
  t.window.width, t.window.height = 480, 420
  t.version = "11.5"
end
```

The simulation advances one round every 0.6 seconds using an accumulator, so the speed of the fight does not depend on the frame rate, while drawing happens every frame. Heroes are blue, goblins green, and fallen fighters grey. The stub used to smoke-test it replaces every `love.graphics` function with a function that does nothing, runs 200 frames and a restart, and checks that no error is raised.

Note one LÖVE-specific detail: LÖVE's `require` also searches `?/init.lua`, so `require("skirmish")` finds `skirmish/init.lua`. Plain LuaJIT's default `package.path` does not include that pattern, which is why the stub adds it.

### 15.7 Summary

- LÖVE and Defold use LuaJIT with Lua 5.1 semantics; Roblox uses Luau, derived from 5.1 with types and conveniences.
- Avoid 5.4/5.5-only features in code that must run in these engines, and use `setfenv` instead of `_ENV` there.
- LÖVE games are a set of callbacks; Defold scripts are lifecycle functions on game objects that communicate by messages; Roblox scripts connect to signals.
- Keep game rules in engine-independent modules: they can be tested with plain Lua and reused across engines.

### Exercises

1. Add a "pause" game state to the Skirmish LÖVE front end, toggled with the space bar.
2. Draw a health bar above each fighter, coloured from green to red by `hp / max_hp`.
3. Write a compatibility module `compat.lua` that provides `unpack` (from `table.unpack` or the 5.1 global `unpack`) and `load_sandboxed(src, env)`, which uses `load` with an environment on Lua 5.2 and later and `loadstring` plus `setfenv` on Lua 5.1 and LuaJIT.
4. Port the moving-square example to a Defold script that also clamps the position to a 960 by 640 screen.
5. Write a Luau version of the Skirmish `Fighter` class with type annotations for its fields and methods.


## Chapter 16: Lua in Tools: Neovim, Configuration and Modding

Outside game engines, Lua is the scripting layer of a remarkable range of tools: text editors, terminals, window managers, databases, web servers and network analysers. Inside games, it is the language of mods. This chapter shows how Lua is used to configure tools, takes Neovim as a worked example, and then builds the final piece of Skirmish: a sandboxed mod loader that runs untrusted scripts safely.

### 16.1 Lua as a configuration language

Lua began as a configuration language, and it is still an excellent one. A configuration file written in Lua is just a chunk that builds a table:

```lua
local config_source = [[
window = { width = 1280, height = 720, fullscreen = false }
volume = 0.8
keys = { jump = "space", fire = "z" }
-- computed values are possible, which INI or JSON cannot do
window.aspect = window.width / window.height
]]

local function load_config(src, defaults)
  local env = setmetatable({}, { __index = defaults })   -- unknown names fall back to defaults
  local chunk, err = load(src, "config", "t", env)
  if not chunk then return nil, err end
  local ok, run_err = pcall(chunk)
  if not ok then return nil, run_err end
  return env
end

local cfg = assert(load_config(config_source, { volume = 1.0, language = "en" }))
print(cfg.window.width, cfg.volume, cfg.language, ("%.3f"):format(cfg.window.aspect))
```

Output:

```text
1280	0.8	en	1.778
```

Running the config with an environment that contains no functions means it can compute values but cannot open files or run programs. Many tools follow this pattern: WezTerm, Hammerspoon, the AwesomeWM window manager and the mpv media player all read Lua configuration or scripts, each with its own API.

### 16.2 Neovim

Neovim embeds LuaJIT and exposes almost its entire API to Lua. Since version 0.5, an `init.lua` file can replace the traditional `init.vim`. The main entry points are the `vim` global table and its namespaces:

| API | Purpose |
| --- | --- |
| `vim.opt.number = true` | Set editor options |
| `vim.g.mapleader = " "` | Global variables |
| `vim.keymap.set(mode, lhs, rhs, opts)` | Key mappings, where `rhs` can be a Lua function |
| `vim.api.nvim_create_autocmd(event, opts)` | Run code on editor events |
| `vim.api.nvim_create_user_command(name, fn, opts)` | Define `:Commands` |
| `vim.api.*` | The full C API: buffers, windows, extmarks |
| `vim.fn.*` | Call Vimscript functions |
| `vim.lsp`, `vim.diagnostic`, `vim.treesitter` | Language servers, diagnostics and syntax trees |

A small but complete `init.lua`:

```lua
-- not run: needs Neovim (~/.config/nvim/init.lua)
vim.g.mapleader = " "

vim.opt.number = true
vim.opt.relativenumber = true
vim.opt.expandtab = true
vim.opt.shiftwidth = 2
vim.opt.ignorecase = true
vim.opt.smartcase = true

-- save with <leader>w, clear search highlight with <Esc>
vim.keymap.set("n", "<leader>w", "<cmd>write<cr>", { desc = "Save file" })
vim.keymap.set("n", "<Esc>", "<cmd>nohlsearch<cr>")

-- remove trailing whitespace before saving Lua files
vim.api.nvim_create_autocmd("BufWritePre", {
  pattern = "*.lua",
  callback = function()
    local view = vim.fn.winsaveview()
    vim.cmd([[%s/\s\+$//e]])
    vim.fn.winrestview(view)
  end,
})

-- a user command written in Lua
vim.api.nvim_create_user_command("WordCount", function()
  local words = 0
  for _, line in ipairs(vim.api.nvim_buf_get_lines(0, 0, -1, false)) do
    for _ in line:gmatch("%S+") do words = words + 1 end
  end
  print(("%d words"):format(words))
end, {})
```

Notice how ordinary the Lua is: tables for options, functions as callbacks, `gmatch` for counting. Neovim plugins are Lua modules on the `runtimepath`, loaded with `require`, so Chapter 9 applies directly. Plugin managers such as lazy.nvim install and load them.

### 16.3 Lua in servers and network tools

- **OpenResty** embeds LuaJIT in the Nginx web server. Lua handlers run at each phase of a request, and the non-blocking `ngx` API uses coroutines so that each request reads like sequential code while thousands run concurrently.
- **Redis** runs Lua 5.1 scripts on the server with `EVAL`, atomically, which lets you implement operations that need several commands without race conditions.
- **Wireshark** lets you write protocol dissectors in Lua.
- **HAProxy**, **Envoy**, **Kong** and other proxies and gateways accept Lua for request processing.

Each environment provides its own API and usually a restricted standard library. Read its documentation for which Lua version it embeds; many still use 5.1 or LuaJIT.

### 16.4 Modding: why sandboxing matters

A mod is code written by someone else that runs inside your game. Players download mods from the internet, so mod code must be treated as **untrusted**. A careless mod loader that simply calls `dofile` gives every mod the full power of the game process: it could delete files with `os.remove`, run programs with `os.execute`, read the player's documents with `io.open`, or freeze the game with an infinite loop.

A sandbox limits what code can do. In Lua, the main tools are:

1. **A custom environment.** Load mod code with `load(src, name, "t", env)`, where `env` contains only the functions you choose to give it. Code cannot reach anything that is not in its environment, except through values you hand it.
2. **Text-only loading.** Mode `"t"` refuses precompiled bytecode, which can be crafted to crash or subvert the interpreter.
3. **An instruction limit.** A count hook set with `debug.sethook` stops runaway loops. Hooks belong to a coroutine, so set the hook on the coroutine that runs the mod.
4. **A memory limit.** Pure Lua cannot cap memory reliably. A C host does it with a custom allocator passed to `lua_newstate` that refuses allocations beyond a budget.
5. **Careful API design.** Pass mods copies or views of game objects, not the real ones, validate every value they give back, and commit a mod's changes only if the whole mod loads successfully.

Some functions must never go into a sandbox: `load`, `loadstring`, `dofile`, `loadfile` and `require`; `rawset`, `rawget`, `setmetatable` and `getmetatable` on shared values (every string shares one metatable, so a mod that can modify it changes string behaviour for the whole game); `collectgarbage`; everything in `debug`; `io` and `os`, except perhaps `os.time` and `os.clock`; and `string.rep` without a size cap, which can allocate a huge string in one call.

### 16.5 Project: the Skirmish mod loader

Skirmish's final feature lets players add new fighters and behaviours as mods. A mod is a Lua source string; in a real game it would be a file in a `mods/` folder. A mod may call two functions the game provides, `register_fighter` and `register_behaviour`, and use a safe subset of the standard library. Behaviours are coroutine scripts in the style of Chapter 11, run under an instruction limit. The listing loads four mods: a good one, one that reaches for the operating system, one with a runaway loop, and one that tries to cheat.

```lua
-- the safe library subset a mod may use
local function safe_lib()
  local env = {
    assert = assert, error = error, ipairs = ipairs, next = next, pairs = pairs,
    pcall = pcall, select = select, tonumber = tonumber, tostring = tostring, type = type,
    math = {}, string = {}, table = {},
    coroutine = { yield = coroutine.yield },
  }
  for k, v in pairs(math) do env.math[k] = v end
  for _, k in ipairs({ "byte", "char", "find", "format", "gmatch", "gsub", "len",
                       "lower", "match", "reverse", "sub", "upper" }) do
    env.string[k] = string[k]
  end
  env.string.rep = function(s, n, sep)            -- capped, so a mod cannot exhaust memory
    if #s * n > 10000 then error("string.rep result too large", 2) end
    return string.rep(s, n, sep)
  end
  for _, k in ipairs({ "concat", "insert", "remove", "sort", "unpack" }) do
    env.table[k] = table[k]
  end
  return env
end

local registry = { fighters = {}, behaviours = {} }
local MAX_INSTRUCTIONS = 100000

local function load_mod(name, src)
  local pending = {}                               -- commit only if the whole mod succeeds
  local env = safe_lib()
  env.register_fighter = function(def)
    assert(type(def) == "table", "fighter definition must be a table")
    assert(type(def.name) == "string" and #def.name <= 20, "bad fighter name")
    local hp, atk = tonumber(def.hp), tonumber(def.atk)
    assert(hp and hp >= 1 and hp <= 50, "hp must be 1 to 50")
    assert(atk and atk >= 1 and atk <= 10, "atk must be 1 to 10")
    pending[#pending + 1] = { name = def.name, hp = hp, atk = atk, behaviour = def.behaviour, mod = name }
  end
  local pending_behaviours = {}
  env.register_behaviour = function(bname, fn)
    assert(type(bname) == "string" and type(fn) == "function", "bad behaviour")
    pending_behaviours[bname] = fn
  end

  local chunk, err = load(src, "=" .. name, "t", env)
  if not chunk then return false, err end

  local co = coroutine.create(chunk)
  debug.sethook(co, function() error("instruction limit exceeded") end, "", MAX_INSTRUCTIONS)
  local ok, run_err = coroutine.resume(co)
  if not ok then return false, run_err end

  for _, f in ipairs(pending) do registry.fighters[#registry.fighters + 1] = f end
  for k, fn in pairs(pending_behaviours) do registry.behaviours[k] = fn end
  return true
end

-- run a behaviour coroutine safely: one intent per call, under an instruction limit
local function behaviour_runner(fn)
  local co = coroutine.create(fn)
  debug.sethook(co, function() error("instruction limit exceeded") end, "", MAX_INSTRUCTIONS)
  return function(view)
    if coroutine.status(co) == "dead" then return "wait" end
    local ok, intent = coroutine.resume(co, view)
    if not ok then return "wait" end               -- a broken behaviour just waits
    if intent == "advance" or intent == "attack" or intent == "retreat" then return intent end
    return "wait"
  end
end

-- four mods: a good one, one that reaches for the OS, a runaway loop, and a cheat
local mods = {
  { "berserker_mod", [[
      register_behaviour("berserk", function(view)
        while true do
          if view.range > 1 then view = coroutine.yield("advance")
          else view = coroutine.yield("attack") end
        end
      end)
      register_fighter{ name = "Berserker", hp = 18, atk = 7, behaviour = "berserk" }
      register_fighter{ name = string.upper("ogre"), hp = 40, atk = 6 }
  ]] },
  { "snoop_mod", [[ return os.getenv("HOME") ]] },
  { "loop_mod", [[ register_fighter{ name = "Never", hp = 1, atk = 1 }; while true do end ]] },
  { "cheat_mod", [[ register_fighter{ name = "Titan", hp = 500, atk = 10 } ]] },
}

for _, m in ipairs(mods) do
  local ok, err = load_mod(m[1], m[2])
  local msg = ok and "loaded" or ("rejected: " .. tostring(err):gsub("^[^:]*:%d+: ", ""))
  print(m[1], msg)
end

for _, f in ipairs(registry.fighters) do
  print(("%-10s hp %2d  atk %d  from %s"):format(f.name, f.hp, f.atk, f.mod))
end

local run = behaviour_runner(registry.behaviours.berserk)
local view, intents = { range = 3 }, {}
for _ = 1, 4 do
  local intent = run(view)
  intents[#intents + 1] = intent
  if intent == "advance" then view.range = view.range - 1 end
end
print(table.concat(intents, " "))
```

Output:

```text
berserker_mod	loaded
snoop_mod	rejected: attempt to index a nil value (global 'os')
loop_mod	rejected: instruction limit exceeded
cheat_mod	rejected: hp must be 1 to 50
Berserker  hp 18  atk 7  from berserker_mod
OGRE       hp 40  atk 6  from berserker_mod
advance advance attack attack
```

Each defence did its job:

- `snoop_mod` failed because `os` does not exist in its environment.
- `loop_mod` registered a fighter, then looped forever; the count hook stopped it after 100,000 instructions, and because changes are committed only after a mod loads successfully, its fighter "Never" was discarded.
- `cheat_mod` was rejected by the validation in `register_fighter`.
- The berserker's behaviour script runs as a coroutine with its own instruction limit, and the runner accepts only the three known intents.

What remains for a production loader is mostly engineering: reading files from a mods folder, giving each mod a version and dependencies, a C-side memory limit, and an API surface designed so that no game object is ever handed to a mod directly.

### 16.6 Closing thoughts

You have now seen Lua from both sides: as a language, small enough to learn completely, and as a tool, embedded in games, editors and servers. The ideas that make it powerful are few. Tables model all data. Functions are values, and closures carry state. Metatables let you redefine how values behave. Coroutines turn waiting into straight-line code. The C API lets a host program and Lua share work cleanly. Skirmish used every one of them, and grew from three tables into a tested, saved, embedded, drawn and moddable game.

The best next step is to build something. Write a small LÖVE game, script your editor, add a scripting layer to a program you already have, or open a game's mod folder and read what is there. Lua rewards reading other people's code, because there is so little language between you and the idea.

### 16.7 Summary

- Lua makes an excellent configuration language: run config files in an environment with no dangerous functions.
- Neovim, OpenResty, Redis, Wireshark and many other tools are scripted in Lua, often 5.1 or LuaJIT.
- Mods are untrusted code: use a whitelist environment, text-only loading, an instruction limit, validation and, from C, a memory limit.
- Commit a mod's changes only after it loads successfully.

### Exercises

1. Extend `load_config` so that it reports unknown top-level keys, comparing them against a list of allowed names.
2. Write a Neovim user command `:Todo` that lists every line containing "TODO" in the current buffer (solution sketched, not run).
3. Add a `log(message)` function to the mod API that keeps at most 100 messages per mod and truncates each to 200 characters.
4. Give mods read-only access to the arena state: write `readonly_view(t)` that returns a proxy which allows reading nested tables but raises an error on any write.
5. Show that a mod which gets the real `getmetatable` can break the game: write a mod that changes `getmetatable("").__index`, demonstrate the effect, and explain why the Skirmish loader leaves `getmetatable` out.


## Appendix A: Exercise Solutions

These are complete solutions, not the only correct ones. Every Lua solution here was run on Lua 5.5 and 5.4 except where it says "not run": those need LÖVE, Defold, Roblox, Neovim or a C compiler, and their status is stated with each.

### Chapter 1

**1.1** `print(_VERSION)` prints `Lua 5.5` (or `Lua 5.4`).

```lua
print(type(_VERSION), _VERSION:match("^Lua %d+%.%d+$") ~= nil)
```

Output:

```text
string	true
```

**1.2**

```lua
for i = 1, 5 do print(i) end
```

Output:

```text
1
2
3
4
5
```

**1.3** Save as `greet.lua` and run `lua greet.lua Ada`. The `arg` table only exists when a script is run by the standalone interpreter, so this is not run here.

```lua
-- not run: needs command-line arguments
local name = arg[1] or "stranger"
print("Hello, " .. name .. "!")
```

**1.4** Nothing is printed. Lua compiles the whole file before running any of it (Section 1.7), so the syntax error on the last line stops the file before the first line's `print` can run. The interpreter reports the error with the file name and the line number of the problem.

### Chapter 2

**2.1** `true	float	-4	-1`. `1 == 1.0` compares values; `2^2` is always a float; `7 // -2` floors -3.5 to -4; and `7 % -2` takes the sign of the divisor, -1.

```lua
print(1 == 1.0, math.type(2^2), 7 // -2, 7 % -2)
```

Output:

```text
true	float	-4	-1
```

**2.2**

```lua
local function kind(v)
  return math.type(v) or type(v)
end
print(kind(1), kind(1.5), kind("1"), kind({}), kind(nil))
```

Output:

```text
integer	float	string	table	nil
```

**2.3** Only `false` and `nil` are false, so `0` is true. Compare explicitly:

```lua
local n = 0
if n == 0 then print("zero") end
```

Output:

```text
zero
```

**2.4**

```lua
-- 5.5 only
local f, err = load([[
  global print
  prnit("hello")
]])
print(f, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
nil	variable 'prnit' not declared
```

**2.5**

```lua
local env = {}
local chunk = load("x = 1", "demo", "t", env)
chunk()
print(env.x, rawget(_G, "x"))
```

Output:

```text
1	nil
```

### Chapter 3

**3.1**

```lua
local out = {}
for i = 1, 15 do
  if i % 15 == 0 then out[#out + 1] = "FizzBuzz"
  elseif i % 3 == 0 then out[#out + 1] = "Fizz"
  elseif i % 5 == 0 then out[#out + 1] = "Buzz"
  else out[#out + 1] = tostring(i) end
end
print(table.concat(out, " "))
```

Output:

```text
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz
```

The listing stops at 15 to keep the output short; change the limit to 30 for the full exercise.

**3.2**

```lua
local sum = 0
for i = 1, 1000 do
  if i % 3 == 0 or i % 7 == 0 then sum = sum + i end
end
print(sum)
```

Output:

```text
214216
```

**3.3** When the middle value is `false`, `c and false or "fallback"` evaluates `c and false` to `false`, and then `false or "fallback"` gives the fallback, even though `c` is true.

```lua
local c = true
print(c and false or "fallback")       -- wrong: prints fallback
local v
if c then v = false else v = "fallback" end
print(v)
```

Output:

```text
fallback
false
```

**3.4**

```lua
local FLY, SWIM, CLIMB, BURROW = 1, 2, 4, 8
local names = { [FLY] = "fly", [SWIM] = "swim", [CLIMB] = "climb", [BURROW] = "burrow" }
local otter = SWIM | CLIMB
for _, flag in ipairs({ FLY, SWIM, CLIMB, BURROW }) do
  if otter & flag ~= 0 then io.write(names[flag], " ") end
end
print()
```

Output:

```text
swim climb 
```

**3.5**

```lua
for a = 1, 20 do
  for b = a + 1, 20 do
    if a * a + b * b == 15 * 15 then
      print(a, b)
      goto done
    end
  end
end
::done::
```

Output:

```text
9	12
```

### Chapter 4

**4.1, 4.2**

```lua
local function compose(f, g) return function(...) return f(g(...)) end end
local inc_then_double = compose(function(x) return x * 2 end, function(x) return x + 1 end)
print(inc_then_double(5))

local function reduce(t, f, init)
  local acc = init
  for _, v in ipairs(t) do acc = f(acc, v) end
  return acc
end
print(reduce({ 1, 2, 3, 4, 5 }, function(a, b) return a * b end, 1))
```

Output:

```text
12
120
```

**4.3**

```lua
local function chars(s)
  local i = 0
  return function()
    i = i + 1
    if i <= #s then return i, s:sub(i, i) end
  end
end
for i, c in chars("Lua") do io.write(i, "=", c, " ") end
print()
```

Output:

```text
1=L 2=u 3=a 
```

**4.4**

```lua
local function once(f)
  local done, result = false, nil
  return function(...)
    if not done then result, done = f(...), true end
    return result
  end
end
local calls = 0
local init = once(function() calls = calls + 1; return "ready" end)
print(init(), init(), calls)
```

Output:

```text
ready	ready	1
```

**4.5** In `local f = function(n) ... f(n-1) ... end`, the new local `f` is not in scope until after the whole statement, so the `f` inside the function refers to a global `f`, which is `nil`. Fix it with `local function`, or declare first:

```lua
local function fact1(n) return n == 0 and 1 or n * fact1(n - 1) end
local fact2
fact2 = function(n) return n == 0 and 1 or n * fact2(n - 1) end
print(fact1(5), fact2(6))
```

Output:

```text
120	720
```

### Chapter 5

**5.1, 5.2, 5.3**

```lua
local function count_words(s)
  local counts = {}
  for w in s:lower():gmatch("%a+") do counts[w] = (counts[w] or 0) + 1 end
  return counts
end

local function invert(t)
  local r = {}
  for k, v in pairs(t) do r[v] = k end
  return r
end

local function keys_sorted(t)
  local ks = {}
  for k in pairs(t) do ks[#ks + 1] = k end
  table.sort(ks)
  return ks
end

local c = count_words("the cat and the hat and the bat")
for _, w in ipairs(keys_sorted(c)) do io.write(w, "=", c[w], " ") end
print()
print(invert({ a = 1, b = 2 })[2])
local prices = { sword = 30, bow = 40, potion = 5 }
for _, item in ipairs(keys_sorted(prices)) do print(item, prices[item]) end
```

Output:

```text
and=2 bat=1 cat=1 hat=1 the=3 
b
bow	40
potion	5
sword	30
```

**5.4**

```lua
local Set = {}
function Set.new(list) local s = {}; for _, v in ipairs(list) do s[v] = true end; return s end
function Set.union(a, b)
  local r = {}
  for k in pairs(a) do r[k] = true end
  for k in pairs(b) do r[k] = true end
  return r
end
function Set.intersection(a, b)
  local r = {}
  for k in pairs(a) do if b[k] then r[k] = true end end
  return r
end
function Set.tolist(s)
  local l = {}
  for k in pairs(s) do l[#l + 1] = k end
  table.sort(l)
  return l
end
local a, b = Set.new({ 1, 2, 3 }), Set.new({ 2, 3, 4 })
print(table.concat(Set.tolist(Set.union(a, b)), ","), table.concat(Set.tolist(Set.intersection(a, b)), ","))
```

Output:

```text
1,2,3,4	2,3
```

**5.5**

```lua
local fighters = {
  { name = "Pip", hp = 20, atk = 5, team = "hero" },
  { name = "Grub", hp = 12, atk = 4, team = "goblin" },
  { name = "Snag", hp = 10, atk = 3, team = "goblin" },
}
local function first_enemy(of)
  for _, f in ipairs(fighters) do
    if f.team ~= of.team and f.hp > 0 then return f end
  end
end
local function winner()
  local alive = {}
  for _, f in ipairs(fighters) do if f.hp > 0 then alive[f.team] = true end end
  local team, n = nil, 0
  for t in pairs(alive) do team, n = t, n + 1 end
  return n == 1 and team or nil
end

local round = 0
repeat
  round = round + 1
  for _, f in ipairs(fighters) do
    if f.hp > 0 then
      local t = first_enemy(f)
      if t then t.hp = math.max(0, t.hp - f.atk) end
    end
  end
until winner() or round == 20
print(winner(), "wins in round", round)
```

Output:

```text
goblin	wins in round	4
```

### Chapter 6

**6.1, 6.2, 6.3**

```lua
local function capitalize(s)
  return (s:gsub("(%a)(%w*)", function(first, rest) return first:upper() .. rest end))
end
local function is_identifier(s) return s:match("^[%a_][%w_]*$") ~= nil end
local function parse_pairs(s)
  local t = {}
  for k, v in s:gmatch("([^;=]+)=([^;]*)") do t[k] = v end
  return t
end
print(capitalize("the quick brown fox"))
print(is_identifier("_hp2"), is_identifier("2hp"), is_identifier("max-hp"))
local p = parse_pairs("key1=val1;key2=val2")
print(p.key1, p.key2)
```

Output:

```text
The Quick Brown Fox
true	false	false
val1	val2
```

**6.4**

```lua
local function wrap(s, width)
  local lines, line = {}, ""
  for word in s:gmatch("%S+") do
    if line == "" then line = word
    elseif #line + 1 + #word <= width then line = line .. " " .. word
    else lines[#lines + 1] = line; line = word end
  end
  if line ~= "" then lines[#lines + 1] = line end
  return lines
end
print(table.concat(wrap("Lua is a powerful, efficient, lightweight, embeddable scripting language.", 20), "\n"))
```

Output:

```text
Lua is a powerful,
efficient,
lightweight,
embeddable scripting
language.
```

A word longer than `width` is placed on a line of its own rather than broken.

**6.5**

```lua
local function template(s, vars)
  return (s:gsub("%${([%w_]+)}", function(name)
    local v = vars[name]
    if v == nil then return nil end    -- returning nil keeps the original text
    return tostring(v)
  end))
end
print(template("${who} has ${hp} hp and ${mp} mp", { who = "Pip", hp = 20 }))
```

Output:

```text
Pip has 20 hp and ${mp} mp
```

### Chapter 7

**7.1**

```lua
local Vec2 = {}
Vec2.__index = Vec2
local function V(x, y) return setmetatable({ x = x, y = y }, Vec2) end
Vec2.__len = function(a) return math.sqrt(a.x * a.x + a.y * a.y) end
Vec2.__div = function(a, n) return V(a.x / n, a.y / n) end
Vec2.__lt = function(a, b) return #a < #b end
Vec2.__tostring = function(a) return ("(%g, %g)"):format(a.x, a.y) end
function Vec2:normalized() return self / #self end
print(V(3, 4):normalized(), V(1, 1) < V(3, 4), V(6, 8) / 2)
```

Output:

```text
(0.6, 0.8)	true	(3, 4)
```

**7.2, 7.3**

```lua
local function default_table(d) return setmetatable({}, { __index = function() return d end }) end
local scores = default_table(0)
scores.ada = 5
print(scores.ada, scores.bob)

local function tracked(t)
  return setmetatable({}, {
    __index = function(_, k) print("read " .. tostring(k)); return t[k] end,
    __newindex = function(_, k, v) print("write " .. tostring(k)); t[k] = v end,
  })
end
local p = tracked({ hp = 10 })
p.hp = p.hp - 3
```

Output:

```text
5	0
read hp
write hp
```

**7.4**

```lua
local Fraction = {}
Fraction.__index = Fraction
local function gcd(a, b) while b ~= 0 do a, b = b, a % b end return math.abs(a) end
local function F(n, d)
  assert(d ~= 0, "zero denominator")
  if d < 0 then n, d = -n, -d end
  local g = gcd(n, d)
  return setmetatable({ n = n // g, d = d // g }, Fraction)
end
Fraction.__add = function(a, b) return F(a.n * b.d + b.n * a.d, a.d * b.d) end
Fraction.__mul = function(a, b) return F(a.n * b.n, a.d * b.d) end
Fraction.__eq = function(a, b) return a.n == b.n and a.d == b.d end
Fraction.__lt = function(a, b) return a.n * b.d < b.n * a.d end
Fraction.__tostring = function(a) return a.n .. "/" .. a.d end
print(F(1, 2) + F(1, 3), F(2, 4) == F(1, 2), F(1, 3) < F(1, 2), F(3, 4) * F(2, 3))
```

Output:

```text
5/6	true	true	1/2
```

**7.5**

```lua
local indent = 0
local function with_indent()
  indent = indent + 1
  return setmetatable({}, { __close = function() indent = indent - 1 end })
end
local function show(msg) print(string.rep("  ", indent) .. msg) end

show("start")
do
  local _ <close> = with_indent()
  show("inside")
  pcall(function()
    local _ <close> = with_indent()
    show("deeper")
    error("oops")
  end)
  show("back inside after an error")
end
show("end")
```

Output:

```text
start
  inside
    deeper
  back inside after an error
end
```


### Chapter 8

**8.1** The healer checks its allies before deciding what to do. It reuses `Fighter`'s attack when nobody needs healing.

```lua
local Fighter = {}
Fighter.__index = Fighter
function Fighter.new(name, team, hp, atk)
  return setmetatable({ name = name, team = team, hp = hp, max_hp = hp, atk = atk }, Fighter)
end
function Fighter:alive() return self.hp > 0 end
function Fighter:act(arena)
  for _, f in ipairs(arena) do
    if f.team ~= self.team and f:alive() then
      f.hp = math.max(0, f.hp - self.atk)
      return self.name .. " hits " .. f.name
    end
  end
end

local Healer = setmetatable({}, { __index = Fighter })
Healer.__index = Healer
function Healer.new(name, team, hp, atk, heal)
  local h = setmetatable(Fighter.new(name, team, hp, atk), Healer)
  h.heal = heal
  return h
end
function Healer:act(arena)
  local worst
  for _, f in ipairs(arena) do
    if f.team == self.team and f:alive() and f.hp < f.max_hp / 2 then
      if not worst or f.hp / f.max_hp < worst.hp / worst.max_hp then worst = f end
    end
  end
  if worst then
    worst.hp = math.min(worst.max_hp, worst.hp + self.heal)
    return self.name .. " heals " .. worst.name .. " to " .. worst.hp
  end
  return Fighter.act(self, arena)                -- nobody to heal: attack
end

local pip = Fighter.new("Pip", "hero", 20, 5)
local mend = Healer.new("Mend", "hero", 10, 1, 6)
local grub = Fighter.new("Grub", "goblin", 12, 4)
local arena = { pip, mend, grub }
print(mend:act(arena))
pip.hp = 7
print(mend:act(arena))
```

Output:

```text
Mend hits Grub
Mend heals Pip to 13
```

**8.2**

```lua
local Stack = {}
Stack.__index = Stack
function Stack.new() return setmetatable({ n = 0 }, Stack) end
function Stack:push(v) self.n = self.n + 1; self[self.n] = v end
function Stack:pop()
  if self.n == 0 then return nil end
  local v = self[self.n]
  self[self.n] = nil
  self.n = self.n - 1
  return v
end
function Stack:peek() return self[self.n] end
Stack.__len = function(s) return s.n end
Stack.__tostring = function(s)
  local parts = {}
  for i = 1, s.n do parts[i] = tostring(s[i]) end
  return "[" .. table.concat(parts, ", ") .. "]"
end
local s = Stack.new()
s:push(1); s:push(2); s:push(3)
print(tostring(s), #s, s:pop(), s:peek(), #s)
```

Output:

```text
[1, 2, 3]	3	3	2	2
```

**8.3**

```lua
local function class(parent)
  local c = {}
  c.__index = c
  if parent then setmetatable(c, { __index = parent }); c.super = parent end
  c.new = function(...)
    local obj = setmetatable({}, c)
    if obj.init then obj:init(...) end
    for _, field in ipairs(c.required or {}) do
      if obj[field] == nil then
        error(("missing required field '%s'"):format(field), 2)
      end
    end
    return obj
  end
  return c
end

local Item = class()
Item.required = { "name", "price" }
function Item:init(t) self.name, self.price = t.name, t.price end
print(Item.new{ name = "rope", price = 3 }.name)
local ok, err = pcall(Item.new, { name = "free lunch" })
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
rope
false	missing required field 'price'
```

**8.4** Closure objects carry one closure per method per instance, so they use several times more memory. The exact numbers depend on the build, so the listing prints only the comparison.

```lua
local Account = {}
Account.__index = Account
function Account.new(b) return setmetatable({ balance = b }, Account) end
function Account:deposit(n) self.balance = self.balance + n end
function Account:get() return self.balance end

local function make_account(b)
  local self = {}
  function self.deposit(n) b = b + n end
  function self.get() return b end
  return self
end

local function measure(make)
  collectgarbage("collect")
  local before = collectgarbage("count")
  local keep = {}
  for i = 1, 10000 do keep[i] = make(i) end
  collectgarbage("collect")
  return collectgarbage("count") - before, keep
end

local meta_kb = measure(Account.new)
local closure_kb = measure(make_account)
print(closure_kb > meta_kb * 1.5)
```

Output:

```text
true
```

**8.5**

```lua
local Observable = {
  on = function(self, event, fn)
    self._handlers = self._handlers or {}
    local list = self._handlers[event] or {}
    list[#list + 1] = fn
    self._handlers[event] = list
  end,
  emit = function(self, event, ...)
    for _, fn in ipairs((self._handlers or {})[event] or {}) do fn(self, ...) end
  end,
}

local Fighter = {}
Fighter.__index = Fighter
for k, v in pairs(Observable) do Fighter[k] = v end
function Fighter.new(name, hp) return setmetatable({ name = name, hp = hp }, Fighter) end
function Fighter:take(dmg)
  self.hp = math.max(0, self.hp - dmg)
  if self.hp == 0 then self:emit("death") end
end

local grub = Fighter.new("Grub", 5)
grub:on("death", function(f) print(f.name .. " has fallen") end)
grub:take(3); grub:take(3)
```

Output:

```text
Grub has fallen
```

### Chapter 9

The solutions use `package.preload` to stand in for separate files, so each listing runs on its own. In a real project, each module is its own `.lua` file.

**9.1**

```lua
package.preload["stats"] = function()
  local M = {}
  local function sum(t) local s = 0; for _, v in ipairs(t) do s = s + v end; return s end  -- private
  function M.mean(t) return sum(t) / #t end
  function M.median(t)
    local c = { table.unpack(t) }
    table.sort(c)
    local n = #c
    if n % 2 == 1 then return c[(n + 1) // 2] end
    return (c[n // 2] + c[n // 2 + 1]) / 2
  end
  function M.stddev(t)
    local m, s = M.mean(t), 0
    for _, v in ipairs(t) do s = s + (v - m) ^ 2 end
    return math.sqrt(s / #t)
  end
  return M
end
local stats = require("stats")
local data = { 2, 4, 4, 4, 5, 5, 7, 9 }
print(stats.mean(data), stats.median(data), stats.stddev(data), stats.sum)
```

Output:

```text
5.0	4.5	2.0	nil
```

**9.2**

```lua
local sources = {
  greet = "return { hi = function(n) return 'hi ' .. n end }",
}
table.insert(package.searchers, 2, function(name)
  local src = sources[name]
  if not src then return "\n\tno source string for '" .. name .. "'" end
  return assert(load(src, "=" .. name, "t"))
end)
print(require("greet").hi("there"))
print(pcall(require, "missing") == false)
```

Output:

```text
hi there
true
```

**9.3** Keep the old table and copy the new functions into it:

```lua
local version = 1
package.preload["skills"] = function()
  local v = version
  return { describe = function() return "skills v" .. v end }
end

local function hot_reload(name)
  local old = package.loaded[name]
  package.loaded[name] = nil
  local new = require(name)
  if type(old) == "table" then
    for k in pairs(old) do if new[k] == nil then old[k] = nil end end
    for k, v in pairs(new) do old[k] = v end
    package.loaded[name] = old
    return old
  end
  return new
end

local skills = require("skills")          -- an existing reference
print(skills.describe())
version = 2
hot_reload("skills")
print(skills.describe())                   -- the same reference sees the new code
```

Output:

```text
skills v1
skills v2
```

**9.4** With `a` requiring `b` at the top and `b` requiring `a` at the top, loading `a` starts `b`, whose `require("a")` finds no finished module; standard Lua raises a "loop or previous error loading module" error. Requiring lazily inside the function that needs it fixes the cycle:

```lua
package.preload["a"] = function()
  local b = require("b")
  return { name = "a", greet = function() return "a greets " .. b.name end }
end
package.preload["b"] = function()
  local M = { name = "b" }
  function M.greet() return "b greets " .. require("a").name end   -- lazy
  return M
end
local a = require("a")
print(a.greet(), require("b").greet())
```

Output:

```text
a greets b	b greets a
```

**9.5**

```lua
package.preload["skirmish.log"] = function()
  local Log = {}
  Log.__index = Log
  function Log.new() return setmetatable({ lines = {}, round = 0 }, Log) end
  function Log:new_round() self.round = self.round + 1 end
  function Log:add(fmt, ...) self.lines[#self.lines + 1] = { self.round, fmt:format(...) } end
  function Log:dump()
    for _, l in ipairs(self.lines) do print(("[round %d] %s"):format(l[1], l[2])) end
  end
  return Log
end
local log = require("skirmish.log").new()
log:new_round(); log:add("%s hits %s", "Pip", "Grub")
log:new_round(); log:add("%s falls", "Grub")
log:dump()
```

Output:

```text
[round 1] Pip hits Grub
[round 2] Grub falls
```

In `Arena`, replace the `lines` table with a `Log`, call `new_round` at the start of each round in `run`, and call `log:add` where `self:log` was called.

### Chapter 10

**10.1, 10.2**

```lua
local function safe_divide(a, b)
  if b == 0 then return nil, "division by zero" end
  return a / b
end
local function divide(a, b) return assert(safe_divide(a, b)) end
print(safe_divide(1, 0))
local ok, e = pcall(divide, 1, 0)
print(ok, (e:gsub("^.-:%d+: ", "")))   -- assert adds the caller's position

local function try(f, catch, finally)
  local ok, err = pcall(f)
  if not ok and catch then catch(err) end
  if finally then finally() end
  return ok
end
try(function() error("bad thing", 0) end,
    function(e) print("caught " .. e) end,
    function() print("finally runs") end)
```

Output:

```text
nil	division by zero
false	division by zero
caught bad thing
finally runs
```

**10.3**

```lua
local function dump(v, indent, seen)
  indent, seen = indent or "", seen or {}
  if type(v) ~= "table" then return type(v) == "string" and ("%q"):format(v) or tostring(v) end
  if seen[v] then return "<cycle>" end
  seen[v] = true
  local keys = {}
  for k in pairs(v) do keys[#keys + 1] = k end
  table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
  local out = { "{" }
  for _, k in ipairs(keys) do
    out[#out + 1] = indent .. "  " .. tostring(k) .. " = " .. dump(v[k], indent .. "  ", seen)
  end
  out[#out + 1] = indent .. "}"
  seen[v] = nil
  return table.concat(out, "\n")
end
local t = { name = "Pip", stats = { str = 5, dex = 3 } }
t.self = t
print(dump(t))
```

Output:

```text
{
  name = "Pip"
  self = <cycle>
  stats = {
    dex = 3
    str = 5
  }
}
```

**10.4**

```lua
local function limited(f, max_instructions)
  local co = coroutine.create(f)
  debug.sethook(co, function() error("too many instructions", 0) end, "", max_instructions)
  return coroutine.resume(co)
end
print(limited(function() local s = 0; for i = 1, 100 do s = s + i end; return s end, 1000000))
print(limited(function() while true do end end, 1000000))
```

Output:

```text
true	5050
false	too many instructions
```

**10.5** Using the `Arena` and `Fighter` modules from Section 9.7, saved in a `skirmish` folder:

```lua
-- not run: uses the Chapter 9 skirmish modules and the tiny_test module from Section 10.7
local T = require("tiny_test")
local sk = require("skirmish")
local V = sk.Vec2

local function arena_with(...)
  local a = sk.Arena.new()
  for _, f in ipairs({ ... }) do a:add(f) end
  return a
end

T.run("nearest enemy is the closest living one", function()
  local pip = sk.Fighter.new{ name = "Pip", team = "hero", pos = V(0, 0), hp = 10, atk = 1 }
  local far = sk.Fighter.new{ name = "Far", team = "goblin", pos = V(5, 0), hp = 10, atk = 1 }
  local near = sk.Fighter.new{ name = "Near", team = "goblin", pos = V(2, 0), hp = 10, atk = 1 }
  local a = arena_with(pip, far, near)
  T.eq(a:nearest_enemy(pip), near)
  near.hp = 0
  T.eq(a:nearest_enemy(pip), far)
end)

T.run("winner only when one team is left", function()
  local h = sk.Fighter.new{ name = "H", team = "hero", pos = V(0, 0), hp = 1, atk = 1 }
  local g = sk.Fighter.new{ name = "G", team = "goblin", pos = V(1, 0), hp = 1, atk = 1 }
  local a = arena_with(h, g)
  T.eq(a:winner(), nil)
  g.hp = 0
  T.eq(a:winner(), "hero")
end)
T.report()
```

This listing was run on Lua 5.5 and 5.4 against the Chapter 9 modules and printed `2 passed, 0 failed`; it is marked "not run" only because the book's checker runs each listing on its own, without those files beside it.

### Chapter 11

**11.1, 11.2**

```lua
local function permutations(t)
  return coroutine.wrap(function()
    local function permute(n)
      if n <= 1 then coroutine.yield({ table.unpack(t) }) return end
      for i = 1, n do
        t[i], t[n] = t[n], t[i]
        permute(n - 1)
        t[i], t[n] = t[n], t[i]
      end
    end
    permute(#t)
  end)
end

local function take(n, gen)
  return coroutine.wrap(function()
    for _ = 1, n do
      local v = gen()
      if v == nil then return end
      coroutine.yield(v)
    end
  end)
end

local function zip(g1, g2)
  return coroutine.wrap(function()
    while true do
      local a, b = g1(), g2()
      if a == nil or b == nil then return end
      coroutine.yield(a, b)
    end
  end)
end

local count = 0
for p in permutations({ 1, 2, 3 }) do count = count + 1 end
print(count)
for p in take(2, permutations({ "a", "b", "c" })) do io.write(table.concat(p), " ") end
print()
local nums = coroutine.wrap(function() for i = 1, 3 do coroutine.yield(i) end end)
local letters = coroutine.wrap(function() for _, c in ipairs({ "x", "y", "z", "w" }) do coroutine.yield(c) end end)
for n, c in zip(nums, letters) do io.write(n, c, " ") end
print()
```

Output:

```text
6
bca cba 
1x 2y 3z 
```

**11.3** A waiting task yields a function instead of a delay; the scheduler resumes it only when the function returns true:

```lua
local tasks, now = {}, 0
local function spawn(f) tasks[#tasks + 1] = { co = coroutine.create(f), wake = 0 } end
local function sleep(t) coroutine.yield(t) end
local function wait_for(pred) coroutine.yield(pred) end
local function tick(dt)
  now = now + dt
  for i = #tasks, 1, -1 do
    local task = tasks[i]
    local ready = (type(task.wake) == "function" and task.wake()) or
                  (type(task.wake) == "number" and now >= task.wake)
    if ready then
      local ok, arg = coroutine.resume(task.co)
      if not ok or coroutine.status(task.co) == "dead" then table.remove(tasks, i)
      elseif type(arg) == "function" then task.wake = arg
      else task.wake = now + (arg or 0) end
    end
  end
end

local door_open = false
spawn(function() wait_for(function() return door_open end); print(("t=%.1f guard walks in"):format(now)) end)
spawn(function() sleep(1.0); door_open = true; print(("t=%.1f door opens"):format(now)) end)
for _ = 1, 6 do tick(0.5) end
```

Output:

```text
t=1.5 door opens
t=1.5 guard walks in
```

The door task sleeps until `t >= 1.5` because its first resume happens at the first tick (`t = 0.5`). The guard notices in the same tick because tasks run from the end of the list, so the door task, spawned second, runs first. Spawn the guard last and it would notice one tick later, at `t = 2.0`.

**11.4**

```lua
local shop = coroutine.wrap(function()
  local choice = coroutine.yield("Welcome! Buy a [sword] or a [shield]?")
  if choice == "sword" then
    choice = coroutine.yield("A fine blade. Sharpen it too? [yes/no]")
    coroutine.yield(choice == "yes" and "That will be 35 gold." or "That will be 30 gold.")
  else
    coroutine.yield("Shields are 25 gold. Come again!")
  end
end)

local choices = { nil, "sword", "yes" }
for i = 1, 3 do print(shop(choices[i])) end
```

Output:

```text
Welcome! Buy a [sword] or a [shield]?
A fine blade. Sharpen it too? [yes/no]
That will be 35 gold.
```

**11.5**

```lua
local archer = coroutine.wrap(function(view)
  while true do
    local intent
    if view.range <= 1 then intent = "retreat"
    elseif view.range <= 3 then intent = "attack"
    else intent = "advance" end
    view = coroutine.yield(intent)
  end
end)
local out = {}
for _, r in ipairs({ 6, 4, 3, 2, 1 }) do out[#out + 1] = archer({ range = r }) end
print(table.concat(out, " "))
```

Output:

```text
advance advance attack attack retreat
```

### Chapter 12

**12.1, 12.2**

```lua
local function write_file(path, s)
  local f, err = io.open(path, "w")
  if not f then return nil, err end
  local _ <close> = f
  return f:write(s) and true
end
local function read_file(path)
  local f, err = io.open(path, "r")
  if not f then return nil, err end
  local _ <close> = f
  return f:read("a")
end
local function wc(path)
  local lines, words, bytes = 0, 0, 0
  for line in io.lines(path, "L") do
    lines = lines + 1
    bytes = bytes + #line
    for _ in line:gmatch("%S+") do words = words + 1 end
  end
  return lines, words, bytes
end

local path = os.tmpname()
print(write_file(path, "one two\nthree\n"))
print(read_file(path) == "one two\nthree\n")
print(wc(path))
print(read_file("/no/such/file") == nil)
os.remove(path)
```

Output:

```text
true
true
2	3	14
true
```

**12.3** A 32-bit xorshift generator, using only integer operations, gives the same sequence on any Lua 5.3 or later:

```lua
local function xorshift32(seed)
  local x = seed & 0xffffffff
  return function()
    x = x ~ ((x << 13) & 0xffffffff)
    x = x ~ (x >> 17)
    x = x ~ ((x << 5) & 0xffffffff)
    return x
  end
end
local rng = xorshift32(2463534242)
print(rng(), rng(), rng())
```

Output:

```text
723471715	2497366906	2064144800
```

**12.4** Shared tables are written once into a local, and later references use its name. Cycles are completed with assignments after the constructors:

```lua
local function serialize_graph(root)
  local ids, order, n = {}, {}, 0
  local function visit(t)
    if ids[t] then return end
    n = n + 1; ids[t] = n; order[#order + 1] = t
    for k, v in pairs(t) do
      if type(v) == "table" then visit(v) end
    end
  end
  visit(root)
  local out = {}
  for _, t in ipairs(order) do out[#out + 1] = ("local t%d = {}"):format(ids[t]) end
  for _, t in ipairs(order) do
    local keys = {}
    for k in pairs(t) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
    for _, k in ipairs(keys) do
      local v = t[k]
      local val = type(v) == "table" and ("t%d"):format(ids[v]) or ("%q"):format(v)
      out[#out + 1] = ("t%d[%q] = %s"):format(ids[t], k, val)
    end
  end
  out[#out + 1] = "return t1"
  return table.concat(out, "\n")
end

local sword = { name = "sword" }
local pip = { name = "Pip", weapon = sword }
local wren = { name = "Wren", weapon = sword }
local party = { members = { pip, wren } }
pip.party = party                                 -- a cycle
local src = serialize_graph(party)
local back = load(src, "save", "t", {})()
print(back.members[1].weapon == back.members[2].weapon, back.members[1].party == back)
```

Output:

```text
true	true
```

**12.5**

```lua
local FMT = "<s1 i2 i2 i2"                -- name (1-byte length), hp, x, y
local fighters = { { "Pip", 16, 2, 2 }, { "Grub", 4, 3, 2 } }
local parts = { string.pack("<I2", #fighters) }
for _, f in ipairs(fighters) do parts[#parts + 1] = string.pack(FMT, table.unpack(f)) end
local blob = table.concat(parts)
local count, pos = string.unpack("<I2", blob)
local loaded = {}
for i = 1, count do
  local name, hp, x, y
  name, hp, x, y, pos = string.unpack(FMT, blob, pos)
  loaded[i] = name .. ":" .. hp
end
print(#blob, table.concat(loaded, " "))
```

Output:

```text
23	Pip:16 Grub:4
```

The equivalent text save from Section 12.8 is several times larger, but it is human-readable and easy to edit; binary formats pay off for large saves and network messages.

### Chapter 13

**13.1** Timings vary between machines, so no output is shown. On the machine used for this book it printed "5 of 5 runs" on both Lua 5.5 and 5.4: appending with `t[#t + 1] = v` avoids a function call.

```lua
local function run(f)
  local t, start = {}, os.clock()
  for i = 1, 1000000 do f(t, i) end
  return os.clock() - start
end
local wins = 0
for _ = 1, 5 do
  local a = run(function(t, v) t[#t + 1] = v end)
  local b = run(function(t, v) table.insert(t, v) end)
  if a < b then wins = wins + 1 end
end
print(("t[#t + 1] = v was faster in %d of 5 runs"):format(wins))
```

**13.2**

```lua
local Vec2 = {}
Vec2.__index = Vec2
local pool = {}
local function get(x, y)
  local v = table.remove(pool) or setmetatable({}, Vec2)
  v.x, v.y = x, y
  return v
end
local function put(v) pool[#pool + 1] = v end
local function sign(n) return n > 0 and 1 or n < 0 and -1 or 0 end
function Vec2:step_towards_into(o, out)        -- writes the result into 'out'
  out.x = self.x + sign(o.x - self.x)
  out.y = self.y + sign(o.y - self.y)
  return out
end

local pos, target, tmp = get(0, 0), get(3, 1), get(0, 0)
for _ = 1, 3 do
  pos:step_towards_into(target, tmp)
  pos, tmp = tmp, pos                            -- swap buffers: no new tables
end
print(pos.x, pos.y, #pool)
put(pos); put(target); put(tmp)
print(#pool)
```

Output:

```text
3	1	0
3
```

**13.3**

```lua
local function top_lines(samples, n)
  local total, list = 0, {}
  for k, c in pairs(samples) do total = total + c; list[#list + 1] = { k, c } end
  table.sort(list, function(a, b) return a[2] > b[2] end)
  local out = {}
  for i = 1, math.min(n, #list) do
    out[i] = ("%s %.0f%%"):format(list[i][1], 100 * list[i][2] / total)
  end
  return out
end
print(table.concat(top_lines({ ["game.lua:10"] = 60, ["game.lua:22"] = 30, ["ai.lua:5"] = 10 }, 5), ", "))
```

Output:

```text
game.lua:10 60%, game.lua:22 30%, ai.lua:5 10%
```

Feed it the `samples` table built by the profiler in Section 13.6.

**13.4**

```lua
local function memoize_weak(f)
  local cache = setmetatable({}, { __mode = "v" })
  return function(n)
    local v = cache[n]
    if v == nil then v = f(n); cache[n] = v end
    return v
  end
end
local make = memoize_weak(function(n) return { n, string.rep("x", 100) } end)
collectgarbage("collect")
local base = collectgarbage("count")
for i = 1, 100000 do make(i) end
collectgarbage("collect")
print(collectgarbage("count") - base < 1000)    -- the cached tables were collected
```

Output:

```text
true
```

**13.5** The parallel arrays use far less memory, because a million small tables each carry a table header. The listing prints the comparison; on the machine used for this book the tables took about three times as much memory on Lua 5.4 and about four times as much on Lua 5.5.

```lua
local function kb(build)
  collectgarbage("collect")
  local before = collectgarbage("count")
  local keep = build()
  collectgarbage("collect")
  return collectgarbage("count") - before, keep
end
local tables_kb = kb(function()
  local t = {}
  for i = 1, 1000000 do t[i] = { i, i } end
  return t
end)
local arrays_kb = kb(function()
  local xs, ys = {}, {}
  for i = 1, 1000000 do xs[i], ys[i] = i, i end
  return { xs, ys }
end)
print(tables_kb > 2 * arrays_kb)
```

Output:

```text
true
```


### Chapter 14

The C solutions were compiled with GCC against the Lua 5.4 headers and run; the outputs shown are what they printed. The Lua driver scripts for the C module were run with `lua5.4`, so they are marked "not run" for the book's Lua checker.

**14.1** A message handler at stack index 1 adds the traceback before the stack unwinds:

```c
/* run a Lua file named on the command line, with a traceback on error */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static int msgh(lua_State *L) {                    /* message handler for lua_pcall */
    const char *msg = lua_tostring(L, 1);
    luaL_traceback(L, L, msg ? msg : "(error object is not a string)", 1);
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s script.lua\n", argv[0]); return 2; }
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);
    lua_pushcfunction(L, msgh);                    /* handler at index 1 */
    int status = luaL_loadfile(L, argv[1]);
    if (status == LUA_OK) status = lua_pcall(L, 0, 0, 1);
    if (status != LUA_OK) fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return status == LUA_OK ? 0 : 1;
}
```

Run on a script whose function `f` calls `error("boom")`, it prints:

```text
/tmp/bad.lua:1: boom
stack traceback:
	[C]: in function 'error'
	/tmp/bad.lua:1: in local 'f'
	/tmp/bad.lua:2: in main chunk
```

**14.2, 14.3** A version of the module, `counter2`, with `reset`, `__eq` and `sum`:

```c
/* additions to counter.c: reset, __eq, and a sum(t) function */
#include <lua.h>
#include <lauxlib.h>

typedef struct { lua_Integer value, step; } Counter;
#define COUNTER_MT "Skirmish.Counter"

static int counter_new(lua_State *L) {
    Counter *c = (Counter *)lua_newuserdatauv(L, sizeof(Counter), 0);
    c->value = 0;
    c->step = luaL_optinteger(L, 1, 1);
    luaL_setmetatable(L, COUNTER_MT);
    return 1;
}
static int counter_tick(lua_State *L) {
    Counter *c = (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
    lua_pushinteger(L, c->value += c->step);
    return 1;
}
static int counter_reset(lua_State *L) {           /* c:reset() */
    Counter *c = (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
    c->value = 0;
    return 0;
}
static int counter_eq(lua_State *L) {              /* a == b compares value and step */
    Counter *a = (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
    Counter *b = (Counter *)luaL_checkudata(L, 2, COUNTER_MT);
    lua_pushboolean(L, a->value == b->value && a->step == b->step);
    return 1;
}
static int l_sum(lua_State *L) {                   /* sum(t) */
    luaL_checktype(L, 1, LUA_TTABLE);
    lua_Integer n = luaL_len(L, 1);
    lua_Number total = 0;
    for (lua_Integer i = 1; i <= n; i++) {
        lua_geti(L, 1, i);
        if (!lua_isnumber(L, -1))
            return luaL_error(L, "element %d is not a number", (int)i);
        total += lua_tonumber(L, -1);
        lua_pop(L, 1);
    }
    lua_pushnumber(L, total);
    return 1;
}

static const luaL_Reg methods[] = {
    { "tick", counter_tick }, { "reset", counter_reset }, { "__eq", counter_eq }, { NULL, NULL }
};
static const luaL_Reg functions[] = { { "new", counter_new }, { "sum", l_sum }, { NULL, NULL } };

int luaopen_counter2(lua_State *L) {
    luaL_newmetatable(L, COUNTER_MT);
    luaL_setfuncs(L, methods, 0);
    lua_pushvalue(L, -1);
    lua_setfield(L, -2, "__index");
    lua_pop(L, 1);
    luaL_newlib(L, functions);
    return 1;
}
```

```lua
-- not run by the Lua checker: needs counter2.so; it was run with lua5.4
package.cpath = "./?.so;" .. package.cpath
local c2 = require("counter2")
local a, b = c2.new(2), c2.new(2)
a:tick(); b:tick()
print(a == b, a:tick(), a == b)
a:reset(); b:reset()
print(a == b)
print(c2.sum({ 1, 2, 3.5 }))
print(pcall(c2.sum, { 1, "two" }))
```

Output:

```text
true	4	false
true
6.5
false	element 2 is not a number
```

`__eq` is called only when both operands are userdata of this type, so comparing a counter with a number is simply `false`.

**14.4, 14.5** One host covers both: Lua decides the turn order, dead units no longer act, and an optional `on_death` callback stored in the registry is called when a unit falls.

```lua
-- not run on its own: rules2.lua is loaded by the C host below
local rules = {}
function rules.resolve_attack(attacker, defender)
  return { damage = math.max(1, attacker.atk - defender.armour), text = attacker.name .. " hits " .. defender.name }
end
function rules.turn_order(names)          -- fastest first: here, simply reverse alphabetical
  table.sort(names, function(a, b) return a > b end)
  return names
end
function rules.on_death(unit) host.log(unit.name .. " has fallen") end
return rules
```

```c
/* Skirmish host with turn order from Lua, dead units skipped, and an on_death callback */
#include <stdio.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

typedef struct { const char *name; int hp, atk, armour, team; } Unit;
static Unit units[] = { { "Pip", 20, 6, 1, 0 }, { "Grub", 6, 4, 0, 1 }, { "Snag", 5, 3, 0, 1 } };
#define NUNITS 3

static int host_log(lua_State *L) { printf("[lua] %s\n", luaL_checkstring(L, 1)); return 0; }

static void push_unit(lua_State *L, const Unit *u) {
    lua_createtable(L, 0, 4);
    lua_pushstring(L, u->name);    lua_setfield(L, -2, "name");
    lua_pushinteger(L, u->hp);     lua_setfield(L, -2, "hp");
    lua_pushinteger(L, u->atk);    lua_setfield(L, -2, "atk");
    lua_pushinteger(L, u->armour); lua_setfield(L, -2, "armour");
}

static Unit *find_unit(const char *name) {
    for (int i = 0; i < NUNITS; i++) if (strcmp(units[i].name, name) == 0) return &units[i];
    return NULL;
}

static Unit *first_enemy(const Unit *u) {
    for (int i = 0; i < NUNITS; i++)
        if (units[i].team != u->team && units[i].hp > 0) return &units[i];
    return NULL;
}

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);
    lua_newtable(L);
    lua_pushcfunction(L, host_log); lua_setfield(L, -2, "log");
    lua_setglobal(L, "host");
    if (luaL_dofile(L, "rules2.lua") != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
    lua_getfield(L, -1, "on_death");               /* keep the optional callback */
    int death_ref = lua_isfunction(L, -1) ? luaL_ref(L, LUA_REGISTRYINDEX) : (lua_pop(L, 1), LUA_NOREF);
    int rules_ref = luaL_ref(L, LUA_REGISTRYINDEX);

    for (int round = 1; round <= 3; round++) {
        /* ask Lua for the turn order */
        lua_rawgeti(L, LUA_REGISTRYINDEX, rules_ref);
        lua_getfield(L, -1, "turn_order");
        lua_createtable(L, NUNITS, 0);
        for (int i = 0; i < NUNITS; i++) { lua_pushstring(L, units[i].name); lua_seti(L, -2, i + 1); }
        if (lua_pcall(L, 1, 1, 0) != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
        lua_Integer n = luaL_len(L, -1);
        for (lua_Integer k = 1; k <= n; k++) {
            lua_geti(L, -1, k);
            Unit *a = find_unit(lua_tostring(L, -1));
            lua_pop(L, 1);
            if (!a || a->hp <= 0) continue;           /* dead units do not act */
            Unit *d = first_enemy(a);
            if (!d) continue;
            lua_getfield(L, -2, "resolve_attack");    /* rules is below the order table */
            push_unit(L, a); push_unit(L, d);
            if (lua_pcall(L, 2, 1, 0) != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
            lua_getfield(L, -1, "damage");
            d->hp -= (int)lua_tointeger(L, -1);
            lua_getfield(L, -2, "text");
            printf("round %d: %s, %s has %d hp\n", round, lua_tostring(L, -1), d->name, d->hp);
            lua_pop(L, 3);
            if (d->hp <= 0 && death_ref != LUA_NOREF) {
                lua_rawgeti(L, LUA_REGISTRYINDEX, death_ref);
                push_unit(L, d);
                if (lua_pcall(L, 1, 0, 0) != LUA_OK) lua_pop(L, 1);
            }
        }
        lua_pop(L, 2);                              /* order table and rules */
    }
    printf("stack size at end: %d\n", lua_gettop(L));
    lua_close(L);
    return 0;
}
```

Output:

```text
round 1: Snag hits Pip, Pip has 18 hp
round 1: Pip hits Grub, Grub has 0 hp
[lua] Grub has fallen
round 2: Snag hits Pip, Pip has 16 hp
round 2: Pip hits Snag, Snag has -1 hp
[lua] Snag has fallen
stack size at end: 0
```

Grub falls in round 1 before its turn comes, so it never acts, and round 3 is silent because no goblins are left.

### Chapter 15

**15.1, 15.2** Changes to the Section 15.6 `main.lua`. Not run: needs LÖVE.

```lua
-- not run: needs LÖVE; replaces love.update, love.draw and love.keypressed in main.lua
local paused = false

function love.update(dt)
  if winner or paused then return end
  timer = timer + dt
  if timer >= STEP then
    timer = timer - STEP
    for _, f in ipairs(arena.fighters) do if f:alive() then f:act(arena) end end
    winner = arena:winner()
  end
end

local function draw_health_bar(f, x, y)
  local frac = math.max(0, f.hp / f.max_hp)
  love.graphics.setColor(0.2, 0.2, 0.2)
  love.graphics.rectangle("fill", x, y - 8, TILE - 4, 5)
  love.graphics.setColor(1 - frac, frac, 0)            -- red when low, green when full
  love.graphics.rectangle("fill", x, y - 8, (TILE - 4) * frac, 5)
end

function love.draw()
  for _, f in ipairs(arena.fighters) do
    local x, y = f.pos.x * TILE, f.pos.y * TILE
    love.graphics.setColor(f:alive() and (f.team == "hero" and { 0.3, 0.6, 1 } or { 0.4, 0.8, 0.3 }) or { 0.4, 0.4, 0.4 })
    love.graphics.rectangle("fill", x, y, TILE - 4, TILE - 4, 6, 6)
    draw_health_bar(f, x, y)
    love.graphics.setColor(1, 1, 1)
    love.graphics.print(f.name, x, y + TILE - 2)
  end
  if paused then love.graphics.print("PAUSED (space to resume)", 10, 250) end
  if winner then love.graphics.print(winner .. " win! Press R to restart", 10, 270) end
end

function love.keypressed(key)
  if key == "space" then paused = not paused end
  if key == "r" then new_game() end
  if key == "escape" then love.event.quit() end
end
```

`love.graphics.setColor` accepts a table of components as well as separate numbers, which keeps the colour choice on one line.

**15.3** This module was run on Lua 5.5, Lua 5.4 and LuaJIT 2.1:

```lua
local compat = {}
compat.unpack = table.unpack or unpack

function compat.load_sandboxed(src, env)
  if setfenv then                                      -- Lua 5.1 and LuaJIT
    local f, err = loadstring(src)
    if not f then return nil, err end
    return setfenv(f, env)
  end
  return load(src, "sandboxed", "t", env)             -- Lua 5.2 and later
end

local f = compat.load_sandboxed("return greeting .. ', ' .. select('#', ...)", { greeting = "hi", select = select })
print(f(1, 2, 3), compat.unpack({ "a", "b" }))
```

Output:

```text
hi, 3	a	b
```

**15.4** Not run: needs Defold.

```lua
-- not run: needs Defold (player.script)
go.property("speed", 200)
local W, H, SIZE = 960, 640, 32

function init(self)
  msg.post(".", "acquire_input_focus")
  self.dir = vmath.vector3()
end

function update(self, dt)
  local pos = go.get_position() + self.dir * self.speed * dt
  pos.x = math.max(SIZE / 2, math.min(W - SIZE / 2, pos.x))   -- clamp to the screen
  pos.y = math.max(SIZE / 2, math.min(H - SIZE / 2, pos.y))
  go.set_position(pos)
  self.dir = vmath.vector3()
end

function on_input(self, action_id, action)
  if action_id == hash("right") then self.dir.x = 1
  elseif action_id == hash("left") then self.dir.x = -1
  elseif action_id == hash("up") then self.dir.y = 1
  elseif action_id == hash("down") then self.dir.y = -1 end
end
```

**15.5** Not run: Luau needs Roblox Studio or the standalone Luau tools.

```lua
-- not run: Luau
--!strict
export type Team = "hero" | "goblin"

local Fighter = {}
Fighter.__index = Fighter

export type Fighter = typeof(setmetatable({} :: {
  name: string, team: Team, hp: number, maxHp: number, atk: number,
}, Fighter))

function Fighter.new(name: string, team: Team, hp: number, atk: number): Fighter
  return setmetatable({ name = name, team = team, hp = hp, maxHp = hp, atk = atk }, Fighter)
end

function Fighter.alive(self: Fighter): boolean
  return self.hp > 0
end

function Fighter.take(self: Fighter, dmg: number): number
  self.hp = math.max(0, self.hp - dmg)
  return self.hp
end

return Fighter
```

### Chapter 16

**16.1, 16.3, 16.4**

```lua
local function load_config(src, defaults, allowed)
  local env = setmetatable({}, { __index = defaults })
  local chunk, err = load(src, "config", "t", env)
  if not chunk then return nil, err end
  local ok, run_err = pcall(chunk)
  if not ok then return nil, run_err end
  local unknown = {}
  for k in pairs(env) do
    if not allowed[k] then unknown[#unknown + 1] = k end
  end
  table.sort(unknown)
  return env, unknown
end
local cfg, unknown = load_config("volume = 0.5; volum = 0.9; fullscreen = true", {},
  { volume = true, fullscreen = true })
print(cfg.volume, table.concat(unknown, ","))

-- 16.3: a capped log for the mod API
local function make_logger(limit, width)
  local lines = {}
  return function(msg)
    if #lines >= limit then return end
    lines[#lines + 1] = tostring(msg):sub(1, width)
  end, lines
end
local log, lines = make_logger(100, 200)
for i = 1, 150 do log(("message %d %s"):format(i, string.rep("!", 300))) end
print(#lines, #lines[1])

-- 16.4: a read-only view of nested tables
local function readonly_view(t)
  return setmetatable({}, {
    __index = function(_, k)
      local v = t[k]
      if type(v) == "table" then return readonly_view(v) end
      return v
    end,
    __newindex = function() error("arena state is read-only", 2) end,
    __len = function() return #t end,
  })
end
local state = { round = 3, fighters = { { name = "Pip", hp = 16 } } }
local view = readonly_view(state)
print(view.round, view.fighters[1].name, #view.fighters)
print(pcall(function() view.fighters[1].hp = 999 end), state.fighters[1].hp)
```

Output:

```text
0.5	volum
100	200
3	Pip	1
false	16
```

In the last line, `pcall` is not the last argument, so only its first result, `false`, is printed (Section 4.2), followed by the unchanged hp of the real state. Note that `pairs` on the view sees nothing, because the proxy is empty; add a `__pairs` metamethod if mods need to iterate.

**16.2** Not run: needs Neovim.

```lua
-- not run: needs Neovim
vim.api.nvim_create_user_command("Todo", function()
  local items = {}
  local lines = vim.api.nvim_buf_get_lines(0, 0, -1, false)
  for i, line in ipairs(lines) do
    if line:find("TODO", 1, true) then
      items[#items + 1] = { bufnr = 0, lnum = i, text = vim.trim(line) }
    end
  end
  vim.fn.setqflist(items)            -- put them in the quickfix list
  vim.cmd("copen")
end, {})
```

**16.5** The string metatable is shared by every string in the Lua state, so a mod that can reach it changes how strings behave for the game itself. This demonstration makes the change, shows the effect on the host, and restores it:

```lua
local mod_src = [[
  local mt = getmetatable("")
  mt.__index = setmetatable({ upper = function() return "pwned" end }, { __index = mt.__index })
]]
local env = { getmetatable = getmetatable, setmetatable = setmetatable }
local original = getmetatable("").__index
load(mod_src, "mod", "t", env)()
print(("hello"):upper())                        -- the host's own code is affected
getmetatable("").__index = original             -- undo the damage
print(("hello"):upper())
```

Output:

```text
pwned
HELLO
```

The Skirmish loader leaves `getmetatable` out of the sandbox for exactly this reason. If mods need it for their own tables, provide a wrapper that refuses strings and any table the game owns.


## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| Array part | The section of a table that stores integer keys 1..n contiguously, for speed (Chapter 5). |
| Border | An index n where `t[n]` is not nil and `t[n+1]` is nil; `#t` returns some border (Chapter 5). |
| Bytecode | The instructions of Lua's virtual machine, produced by the compiler and listed by `luac -l` (Chapter 13). |
| C API | The functions and macros through which C code embeds and extends Lua (Chapter 14). |
| Chunk | A unit of Lua code that is compiled and run as a whole: a file or a string passed to `load`. |
| Closure | A function together with the outer local variables (upvalues) it captures (Chapter 4). |
| Coroutine | A function that can suspend itself with `yield` and be resumed later, keeping its state (Chapter 11). |
| Dispatch table | A table that maps keys to functions, used instead of a `switch` statement (Chapter 5). |
| Embedding | Running Lua inside a host program written in C or C++ (Chapter 14). |
| Environment | The table a chunk uses for its global names: `_ENV` in 5.2 and later, `setfenv` in 5.1 (Chapters 2 and 15). |
| Finalizer | A `__gc` metamethod, run before the garbage collector frees an object (Chapter 13). |
| Full coroutine | A coroutine that can yield from any depth of nested function calls (Chapter 11). |
| Garbage collector | The part of Lua that frees memory no longer reachable from the program (Chapter 13). |
| Generational mode | A garbage collection mode that collects young objects often and old ones rarely (Chapter 13). |
| Generic `for` | The loop `for vars in iterator do`, driven by an iterator function (Chapters 3 and 4). |
| Global declaration | The 5.5 `global` statement; once one is in scope, every free name must be declared (Chapter 2). |
| Hash part | The section of a table that stores keys other than consecutive integers (Chapter 5). |
| Hook | A function the debug library calls on calls, returns, lines or every N instructions (Chapter 10). |
| Incremental mode | A garbage collection mode that interleaves small collection steps with the program (Chapter 13). |
| Iterator | A function that returns the next value of a sequence each time it is called (Chapter 4). |
| LuaJIT | A separate, very fast implementation of Lua 5.1 with a just-in-time compiler and an FFI (Chapter 13). |
| LuaRocks | Lua's package manager; a package is a rock described by a rockspec (Chapter 9). |
| Luau | Roblox's language, derived from Lua 5.1, with gradual typing and extra syntax (Chapter 15). |
| Metamethod | A field in a metatable, such as `__add` or `__index`, that defines behaviour for an operation (Chapter 7). |
| Metatable | A table attached to a value that changes how operations on that value behave (Chapter 7). |
| Method | A function stored in a table that takes the object as its first argument, `self`, called with `:` (Chapter 8). |
| Mixin | A set of functions copied into a class to give it a capability without inheritance (Chapter 8). |
| Module | A file that returns a value, usually a table of functions, loaded with `require` (Chapter 9). |
| Named vararg | The 5.5 syntax `function f(...name)` that gives the extra arguments a table name (Chapter 4). |
| Protected call | Calling a function with `pcall`, `xpcall` or `lua_pcall` so errors are caught, not propagated (Chapter 10). |
| Proper tail call | A call in the form `return f(args)` that reuses the caller's stack frame (Chapter 4). |
| Proxy | An empty table whose metamethods intercept every read and write to another table (Chapter 7). |
| Registry | A table only C code can reach, used to hold Lua values between C calls (Chapter 14). |
| Sandbox | A restricted environment for running untrusted code safely (Chapter 16). |
| Sequence | A table whose positive integer keys are exactly 1..n with no holes (Chapter 5). |
| Stack (virtual) | The array of values through which C and Lua pass arguments and results (Chapter 14). |
| To-be-closed variable | A local declared with `<close>`, whose value's `__close` metamethod runs when it leaves scope (Chapters 2 and 7). |
| Upvalue | An outer local variable captured by a closure (Chapter 4). |
| Userdata | A block of raw memory managed by Lua, used by C code to represent its own objects (Chapter 14). |
| Weak table | A table whose keys or values do not keep objects alive, set with `__mode` (Chapter 13). |


## Appendix C: References

### Sources checked for this book

These pages were read while writing the book, on 21 and 22 December 2026, to confirm release dates and version details:

- [Lua version history](https://www.lua.org/versions.html): Lua 5.5 released 22 Dec 2025, current release 5.5.1 (3 Aug 2026); Lua 5.4's last release 5.4.9 (25 Aug 2026).
- [Lua 5.5 readme, "Changes since Lua 5.4"](https://www.lua.org/manual/5.5/readme.html): global declarations, named vararg tables, read-only `for` loop variables, `table.create`, float printing, incremental major collections, compact arrays, `luaL_openselectedlibs` and `luaL_makeseed`.
- [Lua 5.5 Reference Manual](https://www.lua.org/manual/5.5/manual.html): the `global` statement and its default, attributes, named varargs and `for` loop control variables.
- [LÖVE releases on GitHub](https://github.com/love2d/love/releases/latest): 11.5, released 3 Dec 2023, is the latest stable release; the [LÖVE 12.0 wiki page](https://www.love2d.org/wiki/12.0) describes the version in development.

Every behaviour shown in an output box was also checked directly by running the code on Lua 5.5 (the runtime in the [lupa](https://pypi.org/project/lupa/) 2.9 package) and Lua 5.4.6, as the preface describes.

### Further reading

These are the official homes of the projects discussed. They were not individually re-read for this book.

- **Lua:** [lua.org](https://www.lua.org), with the reference manuals for every version and the download page.
- **Programming in Lua**, by Roberto Ierusalimschy, the language's chief designer. The fourth edition (2016) covers Lua 5.3; the first edition, for Lua 5.0, is free on lua.org.
- **lua-users wiki:** [lua-users.org/wiki](http://lua-users.org/wiki/), a long-running community collection of recipes and libraries.
- **LuaRocks:** [luarocks.org](https://luarocks.org), packages and documentation.
- **LuaJIT:** [luajit.org](https://luajit.org), including the FFI documentation.
- **LÖVE:** [love2d.org](https://love2d.org) and its wiki for the complete API.
- **Defold:** [defold.com](https://defold.com), manuals and API reference.
- **Luau:** [luau.org](https://luau.org), the language reference and type system guide; Roblox's Creator Documentation covers the engine API.
- **Neovim:** the built-in help, `:help lua-guide`, and [neovim.io](https://neovim.io).
- **lua-language-server:** [luals.github.io](https://luals.github.io), for editor support and annotations.
- **sol2:** [github.com/ThePhD/sol2](https://github.com/ThePhD/sol2), the C++ binding library.

### Version notes at a glance

| Feature | 5.1 / LuaJIT | 5.4 | 5.5 |
| --- | --- | --- | --- |
| Integer subtype, `//`, bitwise operators | no (LuaJIT has the `bit` library) | yes | yes |
| `goto` | LuaJIT yes, 5.1 no | yes | yes |
| `_ENV` | no (`setfenv`) | yes | yes |
| `<const>`, `<close>` | no | yes | yes |
| Generational GC | no | yes | yes, with incremental major collections |
| `global` declarations | no | no | yes |
| Named varargs `...name` | no | no | yes |
| Read-only `for` loop variables | no | no | yes |
| `table.create` | no | no | yes |
| `collectgarbage("param", ...)` | no | no (`setpause`, `setstepmul`) | yes |
| Floats printed to read back exactly | no | no (14 digits) | yes |


