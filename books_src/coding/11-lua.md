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

Chapters 1 to 6 are the language core. Read them in order if Lua is new to you. Chapters 7 to 11 cover the features that give Lua its power: metatables, objects, modules, error handling and coroutines. Chapters 12 and 13 cover the standard library and performance. Chapters 14 to 16 take Lua into the world: the C API, game engines, and tools and mods. Chapters 17 and 18 are about building games: the data structures and algorithms games rely on (queues, heaps, A* pathfinding, spatial hashing, entity-component systems), then data-driven design with state machines, behaviour trees, tweens and small scripting languages.

Each chapter ends with exercises. Full solutions are in Appendix A. Try each exercise before you look; the struggle is where the learning happens.

### The running project: Skirmish

Through the book you build **Skirmish**, a small turn-based arena game. It starts as a few tables in Chapter 5 and grows a vector type, entity classes, modules, tests, coroutine-driven enemy scripts, save files, a C host, a LÖVE front end, a sandboxed mod loader, pathfinding around walls and finally data-driven units with behaviour-tree AI. Each chapter adds one piece, using that chapter's ideas, so by the end you have built the skeleton of a real moddable game.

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

### 1.8 Lua for programmers coming from other languages

If you already know another language, most of Lua will feel familiar. The table below maps the things that differ, so you can spot them before they surprise you.

| Concept | Python / JavaScript | Lua |
| --- | --- | --- |
| Not equal | `!=` | `~=` |
| Logical operators | `and`/`&&`, `or`/`\|\|`, `not`/`!` | `and`, `or`, `not` |
| String concatenation | `+` | `..` |
| Comments | `#`, `//` | `--`, and `--[[ ... ]]` for blocks |
| Blocks | indentation, `{ }` | `then ... end`, `do ... end`, `function ... end` |
| Null | `None`, `null`/`undefined` | `nil` (only one) |
| False values | many (`0`, `""`, empty list) | only `false` and `nil` |
| Arrays | 0-based lists | tables, 1-based by convention |
| Dictionaries, objects | `dict`, objects | the same tables |
| Variable scope | function or block | global unless declared `local` |
| Integer division | `//`, `Math.floor(a/b)` | `//` |
| Exponent | `**` | `^` (always a float) |
| String length | `len(s)`, `s.length` | `#s` (bytes) |
| Method call | `obj.f(x)` | `obj:f(x)` passes `obj` as `self` |
| Exceptions | `try`/`except`, `try`/`catch` | `pcall(f)` and `error(v)` |
| Generators, async | `yield`, `async`/`await` | coroutines |
| Regular expressions | `re`, `RegExp` | Lua patterns (simpler, with `%` escapes) |

Here is one short program that touches most of those differences at once, so you can see them in context:

```lua
local scores = { ada = 92, bo = 78, cy = 85 }    -- a table used as a dictionary
local names = {}                                  -- a table used as an array
for name in pairs(scores) do names[#names + 1] = name end
table.sort(names)

for i, name in ipairs(names) do                   -- arrays start at 1
  local grade = scores[name] >= 90 and "A" or "B"
  if name ~= "bo" then
    print(i .. ". " .. name .. " " .. grade)       -- .. joins strings
  end
end
print(#names, 2 ^ 3, 7 // 2, 0 and "0 is true")
```

Output:

```text
1. ada A
3. cy B
3	8.0	3	0 is true
```

### 1.9 First-day mistakes and how to read the error

Most problems on your first day fall into a handful of patterns. Learning to read Lua's error messages quickly is the single biggest time saver.

| Mistake | What you see | Fix |
| --- | --- | --- |
| Using `!=` | `unexpected symbol near '!'` | Write `~=`. |
| Forgetting `then` or `do` | `'then' expected near ...` | Every `if` needs `then`, every loop body `do`. |
| Forgetting `end` | `'end' expected (to close 'function' at line N)` | The message names the line that opened the block. |
| Writing `else if` | an extra `end` is needed, or `'end' expected` | Use `elseif`, one word. |
| Concatenating `nil` | `attempt to concatenate a nil value (local 'name')` | The named variable is `nil`; check where it was set. |
| Calling a missing function | `attempt to call a nil value (global 'pritn')` | A typo, or a function defined after it is called. |
| Indexing `nil` | `attempt to index a nil value (field 'pos')` | A table field you expected does not exist. |
| Arithmetic on a string that is not a number | `attempt to perform arithmetic on a string value` | Convert with `tonumber` and check the result. |

Every runtime message has the same shape: `file:line: description (kind 'name')`. The file and line tell you where; the part in parentheses tells you which variable held the bad value, and whether it was a local, a global, a field, an upvalue or a method. The following program provokes three of these errors and shows the messages. `pcall`, explained fully in Chapter 10, catches each error so the program can carry on, and `gsub` removes the `file:line:` prefix so the output does not depend on the file name.

```lua
local function try(code)
  local f = assert(load(code))
  local ok, err = pcall(f)
  print((err:gsub("^.-:%d+: ", "")))
end
try("local name; return 'hi ' .. name")
try("return pritn('x')")
try("local player = {}; return player.pos.x")
```

Output:

```text
attempt to concatenate a nil value (local 'name')
attempt to call a nil value (global 'pritn')
attempt to index a nil value (field 'pos')
```

Syntax errors are reported before anything runs, and they point at the place where the parser gave up. That is sometimes later than the real mistake: a missing `end` is usually reported at the end of the file, and the message tells you which line opened the block that was never closed.

```lua
print(select(2, load("if x > 1 print(x) end")))
print(select(2, load("function f()\n  return 1\n")))
```

Output:

```text
[string "if x > 1 print(x) end"]:1: 'then' expected near 'print'
[string "function f()..."]:3: 'end' expected (to close 'function' at line 1) near <eof>
```

### 1.10 Summary

- Lua is a small, portable, fast extension language built around a few general mechanisms.
- Install it from a package manager, build it from source, or use the copy inside your engine.
- Use the REPL to experiment, and run scripts with `lua file.lua`.
- `--` starts a comment, `..` joins strings, and `local` makes a variable local.

### Exercises

1. Install Lua and print its version from inside Lua using the global `_VERSION`.
2. Write a script that prints the numbers 1 to 5, each on its own line, using a `for` loop.
3. Write a script `greet.lua` that greets the name given as its first argument, or "stranger" if none is given. (Hint: `arg[1] or "stranger"`.)
4. Find out what happens when you run a file that has a syntax error on its last line but a `print` on its first. Explain the result using Section 1.7.
5. Print a multiplication table for 1 to 5 as a neat grid, using `string.format("%4d", n)` for each cell.
6. Write `check_syntax(src)` that returns `true` if a string of Lua code compiles, or `false` and the error message if it does not, without running the code. (Hint: `load` compiles but does not run.)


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

### 2.10 Under the hood: values and references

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

### 2.11 Number pitfalls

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

### 2.12 Summary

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
6. Write `safe_idiv(a, b)` that returns `a // b`, or `nil` and an error message when `b` is zero, for both integer and float arguments.
7. Write `is_nan(x)` and `is_integer_valued(x)`, which is true for `3` and `3.0` but false for `3.5`, `"3"` and NaN.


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

### 3.10 Nil-safe access and guard chains

Game data is full of optional fields: an entity may or may not have a target, a target may or may not have a position. Because `and` returns its first false operand, a chain of `and` stops at the first missing link instead of raising an error:

```lua
local unit = { target = { name = "Grub" } }
local x = unit.target and unit.target.pos and unit.target.pos.x
print(x)                                  -- nil, no error

local function get(t, ...)                -- walk a path of keys safely
  for i = 1, select("#", ...) do
    if type(t) ~= "table" then return nil end
    t = t[select(i, ...)]
  end
  return t
end
local config = { video = { resolution = { w = 1280, h = 720 } } }
print(get(config, "video", "resolution", "w"), get(config, "audio", "volume"))
```

Output:

```text
nil
1280	nil
```

The guard pattern `if not x then return end` at the top of a function, sometimes called an *early return*, keeps the main logic unindented and is the idiomatic way to handle missing data in Lua.

### 3.11 Loops in depth

**The bounds of a numeric `for` are evaluated once.** Changing the variable that held the limit has no effect on a loop already running:

```lua
local n = 3
for i = 1, n do
  n = 10                       -- too late: the limit was already read
  io.write(i, " ")
end
print("| n is now", n)
```

Output:

```text
1 2 3 | n is now	10
```

**Float steps drift.** Decimal fractions such as `0.1` have no exact binary representation, so a float loop can run one time fewer than you expect. Here the loop from 0 to 0.3 in steps of 0.1 should run four times, but the third step lands just above 0.3. Loop over integers and compute the float instead:

```lua
local count = 0
for x = 0, 0.3, 0.1 do count = count + 1 end
print("float loop ran", count, "times")

local ok = 0
for i = 0, 3 do local x = i / 10; ok = ok + 1 end
print("integer loop ran", ok, "times")

local sum = 0
for _ = 1, 10 do sum = sum + 0.1 end
print(sum == 1.0, ("%.17g"):format(sum))
```

Output:

```text
float loop ran	3	times
integer loop ran	4	times
false	0.99999999999999989
```

**Removing elements while iterating forwards skips items.** Iterate backwards when you remove from an array in a loop:

```lua
local enemies = { "a", "dead", "dead", "b" }
for i = #enemies, 1, -1 do
  if enemies[i] == "dead" then table.remove(enemies, i) end
end
print(table.concat(enemies, ","))
```

Output:

```text
a,b
```

Which loop to use:

| Situation | Loop |
| --- | --- |
| Count a known number of times | numeric `for` with integer bounds |
| Walk an array in order | `for i, v in ipairs(t)` (or numeric `for` with `#t` when you need the index arithmetic) |
| Walk every key of a table | `for k, v in pairs(t)` |
| Repeat until a condition, test first | `while` |
| Repeat at least once, test after | `repeat ... until` |
| Walk a custom sequence | generic `for` with an iterator (Chapter 4) or a coroutine (Chapter 11) |
| Remove items from an array while walking it | numeric `for` from `#t` down to 1 |

### 3.12 Summary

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
6. Write `collatz_steps(n)` that counts how many steps the rule "halve if even, otherwise triple and add one" takes to reach 1, and find which starting number below 30 takes the most steps.
7. Use the sieve of Eratosthenes to print all primes below 50.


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

### 4.9 How closures really work

When Lua compiles a function that uses a local of an enclosing function, it records that variable as an *upvalue*. At run time each upvalue starts *open*: it points straight at the variable's slot on the stack of the enclosing function. When that function returns, Lua *closes* the upvalue by copying the value into the upvalue itself. Every closure that captured the same variable shares the same upvalue object, open or closed. That is why two functions created together can communicate through a shared local:

```lua
local function make_account()
  local balance = 0                     -- one variable, captured by two closures
  local function deposit(n) balance = balance + n end
  local function get() return balance end
  return deposit, get
end

local deposit, get = make_account()
deposit(50); deposit(25)
print(get())                            -- both closures see the same balance

local d2, g2 = make_account()           -- a second call creates a second variable
d2(1)
print(get(), g2())
```

Output:

```text
75
75	1
```

Three consequences are worth remembering:

- **Capture is by reference to the variable, not a copy of its value.** A closure sees later changes to the variable, and changes it makes are seen by everyone who shares it.
- **Each execution of a `local` declaration creates a new variable.** That is why closures created in different calls, or in different iterations of a loop, are independent.
- **Upvalues keep their values alive.** A closure stored somewhere long-lived (an event handler, a cache) keeps every table it captured from being garbage collected. If a game leaks memory, a forgotten callback holding a large table is a prime suspect.

You can inspect upvalues with the debug library, which is useful when debugging callbacks:

```lua
local count = 0
local function inc() count = count + 1 end
print(debug.getupvalue(inc, 1))          -- name and current value of upvalue 1
inc(); inc()
print(debug.getupvalue(inc, 1))
```

Output:

```text
count	0
count	2
```

### 4.10 Function patterns for games

**Partial application** fixes some arguments in advance and returns a function waiting for the rest. It is handy for callbacks that need extra context:

```lua
local function bind(f, ...)
  local fixed = table.pack(...)
  return function(...)
    local args = { table.unpack(fixed, 1, fixed.n) }
    local more = table.pack(...)
    for i = 1, more.n do args[fixed.n + i] = more[i] end
    return f(table.unpack(args, 1, fixed.n + more.n))
  end
end

local function deal_damage(source, amount, target)
  return ("%s deals %d to %s"):format(source, amount, target)
end
local fireball = bind(deal_damage, "Fireball", 12)
print(fireball("Grub"), fireball("Snag"))
```

Output:

```text
Fireball deals 12 to Grub	Fireball deals 12 to Snag
```

**Named arguments** use a single table parameter, which documents the call and makes optional settings easy. Validate the table at the top of the function:

```lua
local function spawn(opts)
  assert(type(opts.name) == "string", "spawn: name is required")
  local hp = opts.hp or 10
  local team = opts.team or "neutral"
  return ("%s (%s, %d hp)"):format(opts.name, team, hp)
end
print(spawn{ name = "Grub", team = "goblin" })
print(spawn{ name = "Crate", hp = 1 })
local ok, err = pcall(spawn, { hp = 5 })
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
Grub (goblin, 10 hp)
Crate (neutral, 1 hp)
false	spawn: name is required
```

**Forwarding varargs** must preserve `nil` arguments. `...` passed straight on does this, and so does `table.pack` with `table.unpack(t, 1, t.n)`. `{...}` with `table.unpack(t)` does not, because the length operator stops at the first hole:

```lua
local function count(...) return select("#", ...) end
local function wrong(...) local t = { ... }; return count(table.unpack(t)) end
local function right(...) local t = table.pack(...); return count(table.unpack(t, 1, t.n)) end
print(count(1, nil, 3, nil), right(1, nil, 3, nil), wrong(1, nil, 3, nil) == 4)
```

Output:

```text
4	4	false
```

`wrong` loses arguments, and how many it loses is not even defined: on the interpreters used for this book it reported 3 on Lua 5.4 and 1 on Lua 5.5 for the same call, because `#` may return any border of a table with holes.

### 4.11 Common mistakes with functions

| Mistake | Symptom | Fix |
| --- | --- | --- |
| `local f = function() ... f() ... end` | `attempt to call a nil value (global 'f')` inside recursion | `local function f() ... end` |
| Calling a function before the line that defines it | `attempt to call a nil value` | Define first, or forward-declare `local f` and assign later. |
| Expecting all results from a call in the middle of a list | values silently missing | Put the call last, or capture results in locals first. |
| `return (f())` when you wanted all results | only one value returned | Remove the parentheses. |
| Creating closures in a hot loop | garbage collection pauses | Create the function once outside the loop. |
| Long-lived callbacks capturing big tables | memory that never frees | Unregister callbacks; capture only what you need. |

### 4.12 Summary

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
6. Write `partial(f, a)` that fixes just the first argument, and use it to make `double = partial(mul, 2)`. Then explain why the general `bind` in Section 4.10 needs `table.pack` rather than `{...}`.
7. Write `cooldown(f, ticks)`, which returns a function that calls `f` at most once every `ticks` calls, returning `nil` when `f` is still cooling down. Test it with a fireball that has a three-turn cooldown.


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

### 5.10 Table performance and memory

A table has two parts: an *array part* for the keys 1 to n, stored as a plain vector, and a *hash part* for everything else. Knowing which part a key lands in explains most table performance advice.

| Operation | Typical cost | Notes |
| --- | --- | --- |
| `t[i]` for `i` in the array part | very cheap | a bounds check and an index |
| `t.name`, `t[k]` in the hash part | cheap | one hash and a probe; short strings are pre-hashed |
| `t[#t + 1] = v` | cheap on average | the array part doubles when full, so growth is amortised |
| `table.insert(t, 1, v)`, `table.remove(t, 1)` | proportional to `#t` | every element moves; use a queue (Section 5.7) instead |
| `#t` | logarithmic in the worst case | a binary search for a border |
| `pairs` over a table | proportional to the table's size, including empty slots | |

**Avoid holes in arrays.** Setting `t[i] = nil` in the middle of a sequence makes `#t` unreliable, and `ipairs` stops at the first `nil`. Remove with `table.remove`, or use a separate `n` field and a sentinel such as `false`.

**Reuse tables in hot code.** Creating a table costs an allocation now and garbage collection work later. In a game loop that runs sixty times a second, building a fresh `{x = ..., y = ...}` for every bullet every frame adds up. Keep a pool, or update fields in place:

```lua
local pool = {}
local function acquire() return table.remove(pool) or {} end
local function release(t)
  for k in pairs(t) do t[k] = nil end    -- clear every field before reuse
  pool[#pool + 1] = t
end

local b = acquire(); b.x, b.y = 10, 20
release(b)
local c = acquire()
print(c == b, next(c))                   -- the same table, now empty
```

Output:

```text
true	nil
```

**Move blocks with `table.move`.** It copies a range of elements in one call, which is clearer and faster than a loop, and it handles overlapping ranges correctly:

```lua
local a = { 1, 2, 3, 4, 5 }
table.move(a, 2, 5, 1)                  -- shift elements 2..5 down to 1..4
a[5] = nil
print(table.concat(a, " "))
local b = table.move({ 7, 8 }, 1, 2, 3, { 1, 2 })   -- append into another table
print(table.concat(b, " "))
```

Output:

```text
2 3 4 5
1 2 7 8
```

**Preallocate when you know the size.** Lua 5.5 adds `table.create(narray, nhash)`, which reserves space up front so that a table filled in a loop never has to grow. It is only an optimisation: the table behaves exactly like one built with `{}`.

```lua
-- 5.5 only
local grid = table.create(100)
for i = 1, 100 do grid[i] = 0 end
print(#grid)
```

Output:

```text
100
```

On Lua 5.4 a constructor with placeholders, such as `{0, 0, 0, 0}`, gives a similar effect for small fixed sizes.

### 5.11 Common table mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| `local b = a` to copy | both names share one table | write a copy function (Section 5.5) |
| `t[1.0]` and `t[1]` thought different | floats with integer values are normalised, so they are the same key | none needed, but `t["1"]` *is* different |
| Using `#t` on a dictionary | always 0 or meaningless | count with `pairs` |
| Modifying a table's keys during `pairs` | undefined order or an error | assigning `nil` to existing fields is allowed; adding new keys is not |
| Expecting `pairs` order | order changes between runs and versions | sort the keys first |
| Using `nil` as a value | the key disappears | store `false` or a sentinel table |
| `table.insert(t, pos, v)` with `pos > #t + 1` | an error, "position out of bounds" | append with `t[#t + 1] = v` |

The last row is easy to check:

```lua
local t = { 1, 2 }
local ok, err = pcall(table.insert, t, 5, "x")
print(ok, err:match("%(.-%)$"))
```

Output:

```text
false	(position out of bounds)
```

The listing prints only the part in parentheses because the function name in the message differs: Lua 5.4 says `'insert'` and Lua 5.5 says `'table.insert'`.

### 5.12 Summary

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
6. Write `deep_copy(t)` that copies nested tables, copies a table that appears twice only once, and copes with a table that contains itself.
7. Write `group_by(list, keyfn)` that returns a table mapping each key to an array of the items that produced it, keeping the original order, and use it to group Skirmish fighters by team.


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

### 6.10 Pattern cookbook for game data

Lua patterns are smaller than regular expressions, but a handful of idioms cover nearly everything a game needs to parse. Each line of this table is a pattern you can copy:

| Task | Pattern or call | Notes |
| --- | --- | --- |
| Trim spaces | `s:match("^%s*(.-)%s*$")` | `.-` is the shortest match, so trailing spaces go to `%s*` |
| Split on a separator | `s:gmatch("([^,]+)")` | skips empty fields; see the `split` below to keep them |
| Two numbers such as `"12,-4"` | `s:match("^(%-?%d+),(%-?%d+)$")` | `%-` escapes the minus sign |
| Key and value such as `"hp = 30"` | `s:match("^(%w+)%s*=%s*(.-)%s*$")` | |
| Whole word only | `s:find("%f[%w]cat%f[%W]")` | `%f` is the *frontier* pattern: a boundary between classes |
| Balanced brackets | `s:match("%b()")` | `%bxy` matches from `x` to its matching `y` |
| Starts with or ends with | `s:sub(1, #p) == p`, `p == "" or s:sub(-#p) == p` | faster and safer than a pattern for fixed text |

A `split` that keeps empty fields is worth having in every project, because CSV-like save data often contains them:

```lua
local function split(s, sep)
  local out, start = {}, 1
  while true do
    local i, j = s:find(sep, start, true)    -- plain find: sep is not a pattern
    if not i then out[#out + 1] = s:sub(start); return out end
    out[#out + 1] = s:sub(start, i - 1)
    start = j + 1
  end
end
local f = split("Grub,,12,goblin", ",")
print(#f, f[2] == "", f[3], f[4])

print(("the cat scattered"):find("%f[%w]cat%f[%W]"))   -- not inside "scattered"
print(("cast(fire(3), 2)"):match("%b()"))
```

Output:

```text
4	true	12	goblin
5	7
(fire(3), 2)
```

The fourth argument `true` to `find` turns off pattern matching. Use it whenever the separator is text from outside your program, because a `.` or `%` in it would otherwise be read as a pattern character.

### 6.11 String performance and pitfalls

**Strings are immutable, so `..` in a loop copies.** Building a string of n pieces with `s = s .. piece` copies the growing string every time, which costs time proportional to n squared. Collect the pieces in a table and join them once with `table.concat`, which costs time proportional to the total length:

```lua
local parts = {}
for i = 1, 5 do parts[#parts + 1] = ("[%d]"):format(i) end
print(table.concat(parts, " "))
```

Output:

```text
[1] [2] [3] [4] [5]
```

**Escape text before using it as a pattern.** The magic characters are `^$()%.[]*+-?`. Prefix each with `%`:

```lua
local function escape_pattern(s) return (s:gsub("[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0")) end
local price = "4.99"
print(("Code 4x99"):find(price))                  -- wrong: "." matches any character
print(("Code 4x99"):find(escape_pattern(price)))  -- right: no match
print(("Price 4.99"):find(escape_pattern(price)))
```

Output:

```text
6	9
nil
7	10
```

**Remember that `gsub` returns two values.** `print(s:gsub("a", "b"))` prints the new string and the number of replacements. Wrap the call in parentheses, `(s:gsub(...))`, when you want only the string, for example when passing it on as an argument.

**`#` counts bytes, not characters.** For text that may contain accents or emoji, use `utf8.len` (Section 6.8). For the same reason, `s:sub(1, 10)` can cut a UTF-8 character in half; `utf8.offset` finds safe cut points.

**Prefer `string.format` for numbers in text.** It controls the number of decimals, pads columns, and gives the same output on Lua 5.4 and 5.5, whose default float printing differs.

### 6.12 Summary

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
6. Write `starts_with(s, p)` and `ends_with(s, p)` without patterns, and show that `ends_with("file.lua", "")` is true.
7. Parse a small INI-style settings text with `[section]` headers and `key = value` lines into nested tables, ignoring blank lines and lines starting with `;`.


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

### 7.9 Metamethod reference

Every metamethod is an ordinary field of the metatable whose name starts with two underscores. Lua looks for it only when the normal operation fails or is not defined for the operand types.

| Field | Triggered by | Notes |
| --- | --- | --- |
| `__index` | reading an absent key | a table (looked up next) or a function `(t, k)` |
| `__newindex` | assigning to an absent key | a table (assignment goes there) or a function `(t, k, v)` |
| `__call` | `t(...)` | receives the table first, then the arguments |
| `__tostring` | `tostring(t)`, `print(t)` | must return a string |
| `__name` | error messages and `tostring` | a string naming the type |
| `__len` | `#t` | |
| `__eq` | `==`, `~=` | only called when both operands are tables or both userdata, and not raw-equal |
| `__lt`, `__le` | `<`, `>`, `<=`, `>=` | `a > b` is evaluated as `b < a` |
| `__add`, `__sub`, `__mul`, `__div`, `__mod`, `__pow`, `__unm`, `__idiv` | arithmetic | Lua tries the left operand first, then the right |
| `__band`, `__bor`, `__bxor`, `__shl`, `__shr`, `__bnot` | bitwise operators | |
| `__concat` | `..` | called when either operand is not a string or number |
| `__close` | a `<close>` variable going out of scope | receives the value and the error, if any |
| `__gc` | garbage collection of the table | must be in the metatable when `setmetatable` is called |
| `__mode` | weak references | `"k"`, `"v"` or `"kv"` |
| `__metatable` | `getmetatable`, `setmetatable` | protects the metatable from being read or replaced |
| `__pairs` | `pairs(t)` | returns an iterator triple |

The `raw` functions bypass metamethods, which is essential inside a metamethod that must touch the real table without calling itself again: `rawget(t, k)`, `rawset(t, k, v)`, `rawequal(a, b)` and `rawlen(t)`.

### 7.10 Proxies: read-only tables and change tracking

A *proxy* is an empty table whose metatable forwards every access to a hidden real table. Because the proxy itself stays empty, `__index` and `__newindex` fire on every read and write, which lets you validate, log or forbid them. A read-only view of game constants is the classic use:

```lua
local function readonly(t, name)
  return setmetatable({}, {
    __index = t,
    __newindex = function(_, k)
      error(("attempt to change read-only field '%s' of %s"):format(tostring(k), name), 2)
    end,
    __len = function() return #t end,
    __pairs = function() return next, t, nil end,
    __metatable = false,                  -- getmetatable returns false; setmetatable fails
  })
end

local RULES = readonly({ max_hp = 30, crit = 2, teams = 2 }, "RULES")
print(RULES.max_hp, rawget(RULES, "max_hp"))
local ok, err = pcall(function() RULES.max_hp = 999 end)
print(ok, (err:gsub("^.-:%d+: ", "")))
print(getmetatable(RULES), (pcall(setmetatable, RULES, {})))
local n = 0
for k, v in pairs(RULES) do n = n + 1 end
print("fields:", n)
```

Output:

```text
30	nil
false	attempt to change read-only field 'max_hp' of RULES
false	false
fields:	3
```

Two limits are worth knowing. The protection is shallow: a nested table reached through the proxy can still be changed unless it is wrapped too. And `rawset` on the proxy still works, so a read-only proxy guards against mistakes, not against deliberate tampering. For untrusted code, use a sandbox (Chapter 16).

### 7.11 Weak tables and memoisation

Normally a table keeps its keys and values alive. A metatable with `__mode = "k"` makes the keys *weak*: if nothing else refers to a key object, the garbage collector may remove the entry. `"v"` makes the values weak. Weak tables let you attach data to objects you do not own, or cache results, without causing memory leaks:

```lua
local cache = setmetatable({}, { __mode = "k" })   -- entity -> computed data
local function bounding_box(entity)
  local box = cache[entity]
  if not box then
    box = { entity.x - 1, entity.y - 1, entity.x + 1, entity.y + 1 }
    cache[entity] = box
  end
  return box
end

local e = { x = 5, y = 5 }
print(table.concat(bounding_box(e), " "), bounding_box(e) == bounding_box(e))
local count = 0
for _ in pairs(cache) do count = count + 1 end
print("before:", count)
e = nil                                   -- drop the only strong reference
collectgarbage(); collectgarbage()
count = 0
for _ in pairs(cache) do count = count + 1 end
print("after:", count)
```

Output:

```text
4 4 6 6	true
before:	1
after:	0
```

Weak tables only drop *collectable* values: tables, functions, threads and full userdata. Strings and numbers are values, not objects, so a cache keyed by strings never shrinks on its own; give it a size limit instead.

### 7.12 Debugging metatables

When metatable code misbehaves, the cause is usually one of a few things:

| Symptom | Likely cause |
| --- | --- |
| `stack overflow` inside `__index` or `__newindex` | the metamethod reads or writes the same table normally; use `rawget` and `rawset` |
| `__newindex` never fires | the key already exists in the table; `__newindex` only sees absent keys |
| `__eq` never called | one operand is not a table, or both are the same table |
| `__gc` never runs | the field was added after `setmetatable`; set it first |
| `__lt` works but `<=` fails on 5.4 | Lua 5.4 no longer derives `__le` from `__lt`; define both |
| methods missing on an object | `__index` points at the wrong table, or the metatable was replaced |

A quick way to see what a value really holds is to print its raw contents and its metatable side by side:

```lua
local function inspect(v)
  local mt = getmetatable(v)
  local keys = {}
  for k in next, v do keys[#keys + 1] = tostring(k) end  -- next ignores __pairs
  table.sort(keys)
  print("raw keys: " .. table.concat(keys, ","), "metatable: " .. (mt and "yes" or "no"))
end
local Base = { greet = function() return "hi" end }
local obj = setmetatable({ name = "Ada" }, { __index = Base })
inspect(obj)
print(obj.greet(), rawget(obj, "greet"))
```

Output:

```text
raw keys: name	metatable: yes
hi	nil
```

### 7.13 Summary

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
6. Make `readonly` deep: wrap nested tables in read-only proxies when they are read, and cache the wrappers in a weak table so each nested table gets one proxy.
7. Write `memoize(f)` for a one-argument function, using a table with weak values so results can be collected, and count how many times `f` really runs.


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

### 8.8 Choosing an object model

Lua gives you several ways to build objects, and real projects mix them. The right choice depends on how many objects you make, whether you need inheritance, and how much you care about privacy.

| Model | How it works | Strengths | Costs | Use for |
| --- | --- | --- | --- | --- |
| Plain tables and functions | data tables passed to free functions | simplest, fastest, easy to save and load | no dispatch; behaviour is separate from data | game data, save files, entity-component systems |
| Metatable classes (Sections 8.2 to 8.4) | methods in a shared table reached through `__index` | one copy of each method, cheap objects, inheritance | fields are public; `self` must be passed with `:` | most game objects |
| Closure objects (Section 8.5) | methods are closures over private locals | true privacy, no `self` | every object carries its own copies of every method | a few long-lived objects, such as services |
| Mixins and composition (Section 8.6) | copy or attach behaviour tables | avoids deep hierarchies | name clashes must be managed | cross-cutting features: events, serialisation |

A rule of thumb from game code: if you will create thousands of something per second, such as bullets or particles, use plain tables or metatable classes and reuse them. If there is one of something, such as the audio manager, a closure object's privacy costs nothing.

### 8.9 Properties: computed and validated fields

Because `__index` and `__newindex` can be functions, a class can make a field run code when it is read or written, which other languages call a *property*. The trick is to keep the real values somewhere the metamethods do not intercept, such as a private table:

```lua
local Unit = {}
local getters, setters = {}, {}

function getters.alive(self) return self._data.hp > 0 end
function setters.hp(self, v) self._data.hp = math.max(0, math.min(v, self._data.max_hp)) end

Unit.__index = function(self, k)
  local g = getters[k]
  if g then return g(self) end
  local v = rawget(self, "_data")[k]
  if v ~= nil then return v end
  return Unit[k]                             -- fall back to methods
end
Unit.__newindex = function(self, k, v)
  local s = setters[k]
  if s then s(self, v) else self._data[k] = v end
end

function Unit.new(name, max_hp)
  return setmetatable({ _data = { name = name, hp = max_hp, max_hp = max_hp } }, Unit)
end
function Unit:hurt(n) self.hp = self.hp - n end

local u = Unit.new("Grub", 10)
u:hurt(4); print(u.hp, u.alive)
u.hp = 50; print(u.hp)                      -- clamped to max_hp
u:hurt(99); print(u.hp, u.alive)
```

Output:

```text
6	true
10
0	false
```

Properties are convenient, but each access now runs a function, which is noticeably slower than a plain field. Use them for values that are read occasionally, such as UI state, and keep hot fields such as positions as plain fields.

### 8.10 Common mistakes with objects

| Mistake | What you see | Fix |
| --- | --- | --- |
| Calling a method with `.` instead of `:` | `attempt to index a nil value (local 'self')` or a wrong argument | use `obj:method()`, or pass the object explicitly |
| Defining a method with `.` but calling with `:` | every argument shifted by one | define with `function C:method()` |
| Default table in the class shared by all objects | changing one object's list changes them all | create tables in `init`, not in the class |
| Adding a metamethod to a parent after making a subclass | the subclass does not see it | the helper copies metamethods when the class is made; define them first |
| Forgetting to call the parent `init` | missing fields in subclass objects | call `Parent.init(self, ...)` at the top of the child `init` |
| Deep inheritance chains | slow lookups and fragile code | prefer composition beyond two or three levels |

The first and third mistakes are the most common, so here is what each looks like:

```lua
local Counter = { items = {} }               -- shared by every object: a bug
Counter.__index = Counter
function Counter.new() return setmetatable({ n = 0 }, Counter) end
function Counter:add(x) self.n = self.n + 1; self.items[#self.items + 1] = x end

local a, b = Counter.new(), Counter.new()
a:add("sword")
print(a.n, b.n, #b.items)                    -- b sees a's item through the shared table

local ok, err = pcall(Counter.add)           -- called with "." and no object
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
1	0	1
false	attempt to index a nil value (local 'self')
```

### 8.11 Summary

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
6. Write `is_a(obj, cls)` that works for objects made with plain metatables, not just the `class` helper, by following the chain of `__index` tables from the object's metatable.
7. Fix the shared-table bug in `Counter` from Section 8.10 and add a `__tostring` that prints the count and the items.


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

### 9.8 Organising a larger project

Once a game has more than a dozen modules, a consistent layout saves time. The layout below works for LÖVE games, for embedded scripting and for plain command-line tools:

| Path | Contents |
| --- | --- |
| `main.lua` | the entry point: sets `package.path`, requires the game, starts it |
| `game/init.lua` | the package's front door; `require("game")` loads it |
| `game/world.lua`, `game/ui.lua` | modules, required as `game.world`, `game.ui` |
| `lib/` | third-party modules you vendor (copy into the project) |
| `data/` | data files: levels, item tables, dialogue |
| `spec/` or `tests/` | test files, one per module |

Two rules make the layout work. First, the package path must contain `?/init.lua` so that `require("game")` finds `game/init.lua`; the default path of the reference interpreter already does, but embedded hosts often do not, so set it yourself. Second, modules require each other by their full dotted name, never by a relative path, so they work whatever the current directory is.

```lua
-- file: game/init.lua
local game = {}
game.world = require("game.world")
function game.start() return "starting " .. game.world.name() end
return game
```

```lua
-- file: game/world.lua
local world = {}
function world.name() return "Skirmish Valley" end
return world
```

```lua
package.path = "./?.lua;./?/init.lua;" .. package.path
local game = require("game")
print(game.start())
print(package.loaded["game.world"] == game.world)
```

Output:

```text
starting Skirmish Valley
true
```

`package.loaded` is the cache behind `require`: each module runs once, and every later `require` of the same name returns the same table. That makes a module a natural home for shared state such as settings, but also means a module that changes its own table at run time changes it for everyone.

### 9.9 Module pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Forgetting `local` inside a module | a "private" helper becomes a global and clashes with another module | declare everything `local`; use strict mode (below) to catch slips |
| Module returns nothing | `require` returns `true`, then `attempt to index a boolean value` | end the file with `return M` |
| Two names for one file | the file runs twice, as `"util"` and `"lib.util"`, with two separate states | always require a module by one name |
| Circular `require` | one module receives a partly built table, or `true` | move the shared part into a third module, or require lazily inside a function |
| Requiring at the top of a hot function | a table lookup in `package.loaded` on every call | require once at the top of the file and keep a local |
| Changing `package.path` after the first `require` | modules already loaded stay loaded from the old path | set the path first thing in `main.lua` |

**Strict mode** catches accidental globals at run time on Lua 5.4, where 5.5's `global` declarations are not available. It installs a metatable on `_G` that rejects reads and writes of undeclared names:

```lua
local declared = {}
local function global(name, value) declared[name] = true; rawset(_G, name, value) end
setmetatable(_G, {
  __newindex = function(_, k) error("assignment to undeclared global '" .. k .. "'", 2) end,
  __index = function(_, k)
    if not declared[k] then error("read of undeclared global '" .. k .. "'", 2) end
  end,
})

global("VERSION", "1.0")
print(VERSION)
print((pcall(function() helpr = 1 end)))
local ok, err = pcall(function() return pirnt end)
print(ok, (err:gsub("^.-:%d+: ", "")))
setmetatable(_G, nil)                      -- switch strict mode off again
```

Output:

```text
1.0
false
false	read of undeclared global 'pirnt'
```

Strict mode only sees globals when the code runs, so a misspelling in a branch that never executes goes unnoticed. Lua 5.5's `global` declarations (Section 2.8) catch the same mistakes when the file is compiled, which is better; use strict mode when you must support 5.4 or LuaJIT.

### 9.10 Summary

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
6. Package the strict-mode code from Section 9.9 as a module `strict` with `strict.on()`, `strict.off()` and `strict.declare(name, value)`, and make `strict.off()` restore any metatable `_G` had before.
7. Give a module a `VERSION` field such as `"2.1"` and write `require_version(name, major)` that requires the module and raises a clear error if its major version is different.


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

### 10.9 Error boundaries in a game loop

In a game, one broken enemy script should not crash the whole game. The usual design is an *error boundary*: each independent piece of work (an entity's update, a mod's callback, a UI widget) runs inside `xpcall`, and a failure is logged with a traceback, then that piece is disabled while the rest carry on.

```lua
local entities = {
  { name = "Grub",  update = function(self) self.x = (self.x or 0) + 1 end },
  { name = "Bugsy", update = function(self) return self.target.x end },   -- target is nil
  { name = "Snag",  update = function(self) self.x = (self.x or 0) + 2 end },
}

local function handler(err)
  local tb = debug.traceback(tostring(err), 2)
  return { message = tostring(err), lines = select(2, tb:gsub("\n", "\n")) }
end

for frame = 1, 3 do
  for _, e in ipairs(entities) do
    if not e.disabled then
      local ok, info = xpcall(e.update, handler, e)
      if not ok then
        e.disabled = true
        print(("frame %d: %s disabled: %s"):format(frame, e.name,
          (info.message:gsub("^.-:%d+: ", ""))), info.lines > 0)
      end
    end
  end
end
print(entities[1].x, entities[2].disabled, entities[3].x)
```

Output:

```text
frame 1: Bugsy disabled: attempt to index a nil value (field 'target')	true
3	true	6
```

Three details matter:

- **Use `xpcall` with a handler, not `pcall`, when you want a traceback.** The handler runs *before* the stack unwinds, so `debug.traceback` can still see where the error happened. After `pcall` returns, that information is gone.
- **Keep the handler simple and safe.** An error inside the message handler is itself an error; Lua reports it as an error in error handling. Convert the message with `tostring`, because error values need not be strings.
- **Decide what "disabled" means for your game.** Removing the entity, freezing it, or replacing its script with a safe default are all reasonable. What matters is that the decision is made in one place.

### 10.10 Measuring performance

Guessing where a program is slow is usually wrong. Measure first. `os.clock()` returns processor time in seconds and is good enough for timing a function that runs for at least a few milliseconds:

```lua
local function time(label, f, n)
  local start = os.clock()
  for _ = 1, n do f() end
  local per_call = (os.clock() - start) / n
  return label, per_call >= 0
end

local parts = {}
for i = 1, 200 do parts[i] = tostring(i) end
print(time("concat with ..", function()
  local s = ""
  for i = 1, #parts do s = s .. parts[i] end
end, 200))
print(time("table.concat", function() local s = table.concat(parts) end, 200))
```

Output:

```text
concat with ..	true
table.concat	true
```

The listing prints only whether the measurement worked, because real timings depend on the machine; when you run it, print `per_call` itself. On the machine used for this book, `table.concat` was several times faster for 200 pieces, and the gap grows with the number of pieces.

For finding *which* function is slow, a sampling hook is the simplest profiler. `debug.sethook` with a count calls your function every n virtual machine instructions; recording the function running at that moment shows where time goes:

```lua
local samples = {}
local function sampler()
  local info = debug.getinfo(2, "Sn")
  local key = (info.name or "?") .. ":" .. info.linedefined
  samples[key] = (samples[key] or 0) + 1
end

local function slow() local s = 0; for i = 1, 200000 do s = s + i % 7 end; return s end
local function fast() local s = 0; for i = 1, 20000 do s = s + i end; return s end

debug.sethook(sampler, "", 1000)
slow(); fast()
debug.sethook()

local slow_n, fast_n = 0, 0
for k, n in pairs(samples) do
  if k:match("^slow") then slow_n = slow_n + n elseif k:match("^fast") then fast_n = fast_n + n end
end
print("slow sampled more often:", slow_n > fast_n * 3)
```

Output:

```text
slow sampled more often:	true
```

Hooks slow the program down, so turn them off for release builds. LuaJIT ignores count hooks inside compiled code, so profile with its own `-jp` option instead.

### 10.11 Debugging checklist

When something is wrong and the cause is not obvious, work through these in order:

| Step | Question | Tool |
| --- | --- | --- |
| 1 | What exactly is the error message, and which line? | read the first line of the traceback |
| 2 | Which value was `nil` or the wrong type? | the `(local 'x')` or `(field 'y')` part of the message |
| 3 | Where did that value come from? | `print` or a logger just before the line; `debug.traceback()` |
| 4 | Can you reproduce it in a small script? | copy the failing function and its inputs into a test |
| 5 | Is it timing or order related? | log the order of calls; check coroutine status |
| 6 | Does it happen on another Lua version? | run under 5.4 and 5.5; differences point at `#` on holes or float printing |
| 7 | Is it fixed, and will it stay fixed? | add a test that failed before the fix |

### 10.12 Summary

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
6. Write `guard(name, f, max_failures)` that returns a wrapped function which catches errors, logs each with the name, and stops calling `f` after `max_failures` failures, returning `nil` from then on.
7. Turn the sampling profiler of Section 10.10 into `profile(f)`, which runs `f` and returns a list of function names sorted by sample count.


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

### 11.8 The life of a coroutine

A coroutine is always in one of four states, and `coroutine.status` reports which:

| State | Meaning | How it gets there | What you can do |
| --- | --- | --- | --- |
| `suspended` | created but not started, or paused at a `yield` | `coroutine.create`, or the body called `yield` | `resume` it, or `close` it |
| `running` | it is the coroutine executing now | `resume` was called on it | `yield` from inside it |
| `normal` | it resumed another coroutine and is waiting for it | its body called `resume` on a different coroutine | nothing until the inner one yields or ends |
| `dead` | its body returned or raised an error | `return` from the body, an error, or `close` | nothing; `resume` returns `false, "cannot resume dead coroutine"` |

The program below walks one coroutine through every state:

```lua
local outer
local inner = coroutine.create(function()
  print("inner sees outer as", coroutine.status(outer))
  coroutine.yield()
end)
outer = coroutine.create(function()
  print("outer is", coroutine.status(outer))
  coroutine.resume(inner)
  coroutine.yield()
end)

print(coroutine.status(outer))
coroutine.resume(outer)
print(coroutine.status(outer))
coroutine.resume(outer)
print(coroutine.status(outer), coroutine.resume(outer))
print(coroutine.isyieldable(), select(2, coroutine.running()))
```

Output:

```text
suspended
outer is	running
inner sees outer as	normal
suspended
dead	false	cannot resume dead coroutine
false	true
```

The last line shows two helpers: `coroutine.isyieldable()` is false in the main program, and `coroutine.running()` returns the running coroutine and `true` when that is the main thread.

**Closing a suspended coroutine.** A game often abandons a script halfway, for example when the enemy running it dies. `coroutine.close` (Lua 5.4 and later) kills a suspended coroutine and runs the `__close` handlers of any to-be-closed variables it holds, so resources are released:

```lua
local function resource(name)
  return setmetatable({}, { __close = function() print("released " .. name) end })
end
local script = coroutine.create(function()
  local lock <close> = resource("path lock")
  coroutine.yield("walking")
  print("never printed")
end)
print(coroutine.resume(script))
print(coroutine.close(script), coroutine.status(script))
```

Output:

```text
true	walking
released path lock
true	dead
```

### 11.9 Passing values in and out

`resume` and `yield` exchange values in both directions, which is what makes coroutines more than generators. The arguments of the first `resume` become the body's parameters; each later `resume`'s arguments become the return values of the `yield` that paused the coroutine; and `yield`'s arguments become `resume`'s extra return values:

| Call | Sends | Receives |
| --- | --- | --- |
| first `resume(co, a, b)` | `a, b` as the body's parameters | `true` plus the values of the first `yield` |
| `yield(x)` inside the body | `x` to the caller of `resume` | the arguments of the next `resume` |
| later `resume(co, c)` | `c` as the result of the pending `yield` | `true` plus the next yielded values, or the body's return values |

A small "conversation" shows the exchange:

```lua
local co = coroutine.create(function(name)
  local reply = coroutine.yield("Hello, " .. name .. ". Trade?")
  if reply == "yes" then
    local amount = coroutine.yield("How many potions?")
    return ("Sold %d potions for %d gold"):format(amount, amount * 5)
  end
  return "Maybe next time."
end)
print(select(2, coroutine.resume(co, "Ada")))
print(select(2, coroutine.resume(co, "yes")))
print(select(2, coroutine.resume(co, 3)))
```

Output:

```text
Hello, Ada. Trade?
How many potions?
Sold 3 potions for 15 gold
```

### 11.10 From callbacks to straight-line code

Many engines expose asynchronous operations through callbacks: "load this file, and call me when done", "wait 2 seconds, then call me". Chains of callbacks quickly become hard to read. A coroutine can turn them back into straight-line code: an `await` function starts the operation with a callback that resumes the coroutine, then yields until that happens.

```lua
-- A fake engine: a timer queue driven by the game loop.
local timers, now = {}, 0
local function after(seconds, callback) timers[#timers + 1] = { at = now + seconds, fn = callback } end
local function advance(dt)
  now = now + dt
  for i = #timers, 1, -1 do
    if timers[i].at <= now then local t = table.remove(timers, i); t.fn() end
  end
end

-- The bridge: turn "call me later" into "wait here".
local function wait(seconds)
  local co = coroutine.running()
  after(seconds, function() assert(coroutine.resume(co)) end)
  coroutine.yield()
end
local function run(f) assert(coroutine.resume(coroutine.create(f))) end

run(function()
  print(("%.1f door creaks"):format(now))
  wait(1.0)
  print(("%.1f goblin appears"):format(now))
  wait(0.5)
  print(("%.1f goblin attacks"):format(now))
end)
for _ = 1, 4 do advance(0.5) end
```

Output:

```text
0.0 door creaks
1.0 goblin appears
1.5 goblin attacks
```

The script reads like a story, yet nothing blocks: each `wait` returns control to the game loop, and the timer's callback picks the script up later. The same bridge works for network requests, file loading and animations.

### 11.11 Coroutine pitfalls

| Pitfall | What you see | Fix |
| --- | --- | --- |
| Ignoring `resume`'s first result | errors inside the coroutine vanish silently | check `ok`, or wrap with `assert(coroutine.resume(co))` |
| Yielding from inside a C function's callback, such as a `table.sort` comparator | `attempt to yield across a C-call boundary` | collect data first, sort outside the coroutine |
| Resuming a coroutine that is already running or normal | `cannot resume non-suspended coroutine` | track which script owns which coroutine |
| Creating a coroutine per entity per frame | garbage collection pressure | create once and resume each frame |
| Forgetting that `coroutine.wrap` re-raises errors | an error in the script crashes the caller | use `create` and `resume` when failures must be contained |
| Holding resources across a `yield` | resources stay locked while the script sleeps | release them before yielding, or use `<close>` and `coroutine.close` |

The C-call boundary is the least obvious, so here it is:

```lua
local co = coroutine.create(function()
  local t = { 3, 1, 2 }
  table.sort(t, function(a, b) coroutine.yield(); return a < b end)
end)
local ok, err = coroutine.resume(co)
print(ok, err)
```

Output:

```text
false	attempt to yield across a C-call boundary
```

Lua 5.4 and 5.5 allow yields from inside metamethods, `pcall` and iterators of the generic `for`, but not from inside functions such as `table.sort`, `string.gsub` with a function replacement, or `load`'s reader, which are implemented in C without support for yielding.

### 11.12 Summary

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
6. Extend the fake engine of Section 11.10 with a per-frame queue and write `wait_frames(n)`, which resumes the script after `advance` has been called `n` times. Use `wait` and `wait_frames` in one script.
7. Write `spawn_script(f)` that returns a handle with `step()` and `cancel()`. `cancel` must close the coroutine so that any `<close>` resources it holds are released. Demonstrate it with a script that holds a resource and is cancelled halfway.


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

### 12.9 Math recipes for games

The `math` library is small on purpose. Games need a handful of extra helpers again and again; here they are in one place, each written to behave the same on integers and floats:

```lua
local M = {}
function M.clamp(x, lo, hi) return math.max(lo, math.min(hi, x)) end
function M.lerp(a, b, t) return a + (b - a) * t end
function M.inverse_lerp(a, b, x) return (x - a) / (b - a) end
function M.sign(x) return x > 0 and 1 or x < 0 and -1 or 0 end
function M.round(x) return math.floor(x + 0.5) end
function M.dist(x1, y1, x2, y2) local dx, dy = x2 - x1, y2 - y1; return math.sqrt(dx * dx + dy * dy) end
function M.angle(x1, y1, x2, y2) return math.atan(y2 - y1, x2 - x1) end
function M.approach(x, target, step)          -- move toward target without overshooting
  if x < target then return math.min(x + step, target) else return math.max(x - step, target) end
end
function M.wrap(x, lo, hi) return lo + (x - lo) % (hi - lo) end

print(M.clamp(15, 0, 10), M.lerp(0, 100, 0.25), M.inverse_lerp(0, 200, 50))
print(M.sign(-3), M.round(2.5), M.round(-2.5), M.dist(0, 0, 3, 4))
print(("%.4f"):format(M.angle(0, 0, 0, 1)), ("%.4f"):format(math.pi / 2))
print(M.approach(9, 10, 3), M.approach(5, 0, 2), M.wrap(370, 0, 360), M.wrap(-10, 0, 360))
```

Output:

```text
10	25.0	0.25
-1	3	-2	5.0
1.5708	1.5708
10	3	10	350
```

Notes on the recipes:

- `math.atan(y, x)` with two arguments is the two-argument arctangent that other languages call `atan2`; it gives the correct angle in all four quadrants. Lua 5.3 removed the separate `math.atan2`.
- `M.round` rounds halves up, toward positive infinity, so `-2.5` becomes `-2`. If you need halves rounded away from zero, use `x >= 0 and math.floor(x + 0.5) or math.ceil(x - 0.5)`.
- `%` in Lua always takes the sign of the divisor, which is exactly what `wrap` needs: `-10 % 360` is `350`, not `-10` as in C.
- `math.floor` and `math.ceil` return integers when the result fits, which keeps tile coordinates as integers.

**Random numbers.** `math.random()` gives a float in [0, 1), `math.random(n)` an integer from 1 to n, and `math.random(m, n)` an integer from m to n. Lua 5.4 and later seed the generator randomly at startup; call `math.randomseed(x)` with a fixed number for a repeatable sequence while testing. The exact sequence for a given seed is not promised to be the same across Lua versions or builds, so a game that must replay identically everywhere, such as one with network lockstep or seed-based level generation, should carry its own generator (Exercise 12.3).

```lua
math.randomseed(1234)
local a = { math.random(6), math.random(6), math.random(6) }
math.randomseed(1234)
local b = { math.random(6), math.random(6), math.random(6) }
print(table.concat(a, ",") == table.concat(b, ","), math.random(5, 5))
```

Output:

```text
true	5
```

### 12.10 Dates and times

Three functions cover nearly every need:

| Function | Returns | Use for |
| --- | --- | --- |
| `os.time()` | seconds since the epoch, an integer | timestamps in save files, simple elapsed times in seconds |
| `os.time{year=..., month=..., day=..., hour=...}` | the timestamp for that local date and time | computing dates, comparing days |
| `os.date(fmt, t)` | a formatted string, or a table with `"*t"` | showing dates; `"!"` at the start of `fmt` gives UTC |
| `os.clock()` | processor time used by the program, in seconds | measuring code, not wall-clock time |

```lua
local t = os.time{ year = 2026, month = 12, day = 31, hour = 12 }
local next_day = t + 24 * 60 * 60
print(os.date("%Y-%m-%d", t), os.date("%Y-%m-%d", next_day))
local d = os.date("*t", next_day)
print(d.year, d.month, d.day, d.yday)
print(os.difftime(next_day, t) == 86400)
```

Output:

```text
2026-12-31	2027-01-01
2027	1	1	1
true
```

For a frame timer inside a game, use the engine's clock (for example `love.timer.getTime()`) rather than `os.time`, which only has one-second resolution, or `os.clock`, which measures processor time and stops while the program waits.

### 12.11 Standard library pitfalls

| Pitfall | What goes wrong | Fix |
| --- | --- | --- |
| `io.open` without checking the result | `attempt to index a nil value` on the next line | `local f, err = io.open(path)`; handle `nil, err` |
| Forgetting to close files | data not written, handle leaks | `local f <close> = assert(io.open(path, "w"))` |
| Text mode on Windows | `\r\n` line endings change binary data | open binary files with `"rb"` and `"wb"` |
| `os.exit()` inside an embedded host | the whole application quits | embedded code should return or raise an error instead |
| `os.execute`, `io.popen` in mods | security holes | remove them from any sandbox (Chapter 16) |
| `tostring` for saving floats | 5.4 writes 14 significant digits and can lose precision | save with `string.format("%.17g", x)`; 5.5's `tostring` already reads back exactly |
| `table.unpack` on huge arrays | `too many results to unpack` | process in chunks, or loop |

The float row deserves a demonstration, because it silently corrupts saved games on Lua 5.4:

```lua
local x = 0.1 + 0.2
print(tonumber(string.format("%.17g", x)) == x)
print(tonumber(string.format("%.14g", x)) == x)
```

Output:

```text
true
false
```

`%.14g` is what Lua 5.4's `tostring` uses, so a value written with `tostring` and read back with `tonumber` can come back slightly different. Seventeen significant digits are always enough to round-trip a double.

### 12.12 Summary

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
6. Write `smooth_damp(current, target, speed, dt)` that moves a value toward a target exponentially, using `target + (current - target) * math.exp(-speed * dt)`, and show that two steps of `dt = 0.5` give the same result as one step of `dt = 1.0`.
7. Write `days_between(y1, m1, d1, y2, m2, d2)` using `os.time` at noon on each day, and use it to count the days from 1 January to 1 March in 2027 and in 2028.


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

### 13.10 The garbage collector in a game loop

A game has a frame budget: at 60 frames per second each frame has about 16.7 milliseconds. A collector that does a lot of work in one frame causes a visible stutter. Three techniques keep collection smooth.

**Measure allocation per frame.** The amount of memory allocated each frame is the best single predictor of collector work. Measure it by stopping the collector briefly and comparing `collectgarbage("count")` before and after one frame's work:

```lua
local function allocated_kb(f)
  collectgarbage("collect")
  collectgarbage("stop")
  local before = collectgarbage("count")
  f()
  local used = collectgarbage("count") - before
  collectgarbage("restart")
  return used
end

local entities = {}
for i = 1, 1000 do entities[i] = { x = i, y = 0, vx = 1, vy = 2 } end

local function update_allocating()          -- builds a new position table per entity
  for _, e in ipairs(entities) do e.pos = { x = e.x + e.vx, y = e.y + e.vy } end
end
local function update_in_place()            -- reuses the entity's own fields
  for _, e in ipairs(entities) do e.x, e.y = e.x + e.vx, e.y + e.vy end
end

local a, b = allocated_kb(update_allocating), allocated_kb(update_in_place)
print(("allocating version: more than 10 KB per frame: %s"):format(tostring(a > 10)))
print(("in-place version: under 1 KB per frame: %s"):format(tostring(b < 1)))
```

Output:

```text
allocating version: more than 10 KB per frame: true
in-place version: under 1 KB per frame: true
```

On the interpreters used for this book, the allocating version used about 195 KB on the first frame for 1,000 entities (that frame also grows every entity table to hold the new `pos` field) and about 95 KB on each later frame, which at 60 frames per second is more than 5 MB of garbage every second. The in-place version used none.

**Step the collector in spare time.** If a frame finishes early, give the spare time to the collector with `collectgarbage("step", n)`, which does a step of roughly `n` kilobytes' worth of work and returns `true` when a cycle has just finished. Some engines keep the collector stopped during gameplay and step it explicitly each frame, so that collection happens only where they choose:

```lua
local frame_garbage = {}
collectgarbage("collect")
local base = collectgarbage("count")
collectgarbage("stop")
for frame = 1, 120 do
  for i = 1, 200 do frame_garbage[i] = { frame, i } end   -- simulate per-frame garbage
  collectgarbage("step", 64)                              -- budgeted collection work
end
collectgarbage("restart")
print("memory stayed bounded:", collectgarbage("count") - base < 2048)
```

Output:

```text
memory stayed bounded:	true
```

**Choose the mode deliberately.** Generational mode (`collectgarbage("generational")`) usually suits games, because most per-frame objects die young. Incremental mode (`collectgarbage("incremental")`) can be better when the program keeps large, long-lived structures that change slowly. Both calls return the previous mode, so you can switch and switch back. Measure frame times in both modes on your target hardware before deciding; the defaults differ between Lua versions and builds.

### 13.11 Optimisation cookbook

Once a profiler has shown where the time goes, these are the changes that most often help, roughly in order of how much they matter in game code:

| Technique | Why it helps | Typical place |
| --- | --- | --- |
| Avoid creating tables, closures and strings in hot loops | less allocation means less collection | update loops, collision checks |
| Cache globals and library functions in locals (`local floor = math.floor`) | a local is a register; a global is a table lookup | top of a module used in hot code |
| Hoist invariant work out of loops | do once what does not change per iteration | lengths, lookups, constants |
| Use arrays instead of dictionaries for dense data | array access is cheaper than hashing | grids, particles |
| Use numeric `for` over `ipairs` in the hottest loops | avoids a function call per element on the reference interpreter | inner loops over arrays |
| Use spatial structures instead of all-pairs checks | turns O(n²) into roughly O(n) | collision, nearest-enemy queries (Chapter 17) |
| Build strings with `table.concat` | linear rather than quadratic | logs, text output |
| Move truly hot code to C or LuaJIT FFI | native code is faster still | physics, pathfinding on huge maps |

A typical before and after, hoisting a global function and a length out of a loop, looks like this. Both versions compute the same result; the second does less work per iteration:

```lua
local data = {}
for i = 1, 1000 do data[i] = i * 0.5 end

local function slow_sum()
  local s = 0
  for i = 1, #data do s = s + math.floor(data[i]) end    -- global lookup of math every time
  return s
end

local floor = math.floor
local function fast_sum()
  local s, n = 0, #data
  for i = 1, n do s = s + floor(data[i]) end
  return s
end
print(slow_sum() == fast_sum(), fast_sum())
```

Output:

```text
true	250000
```

Do not apply every rule everywhere. Most code is not hot, and readable code is easier to make fast later than fast code is to make readable.

### 13.12 Summary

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
6. Write `frame_meter()` that returns an object with `begin()` and `finish()` methods. `finish` returns the kilobytes allocated since `begin`, and the object keeps the largest value seen. Use it to compare two versions of an update function over ten frames.
7. Rewrite `function neighbours(x, y) return { {x+1,y}, {x-1,y}, {x,y+1}, {x,y-1} } end` so that it fills a table passed in by the caller instead of allocating, and show with `frame_meter` that calling it 1,000 times now allocates almost nothing.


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

### 14.9 Stack discipline

Almost every C API bug is a stack bug: a value left behind, a value popped twice, or an index that pointed at the wrong slot after a push. The reference manual documents the stack effect of every function in brackets, for example `lua_setfield` is `[-1, +0, e]`: it pops one value, pushes nothing, and may raise an error. Reading those annotations is the quickest way to reason about a binding.

| Function | Stack effect | What it does |
| --- | --- | --- |
| `lua_pushinteger`, `lua_pushstring`, `lua_newtable` | `[-0, +1]` | push one value |
| `lua_getfield(L, i, k)` | `[-0, +1]` | push `t[k]` for the table at index `i` |
| `lua_setfield(L, i, k)` | `[-1, +0]` | `t[k] = top`, then pop the top |
| `lua_pop(L, n)` | `[-n, +0]` | discard `n` values |
| `lua_insert(L, i)` | `[-1, +1]` | move the top value down to index `i` |
| `lua_settop(L, i)` | `[-?, +?]` | set the stack height; `0` empties it |
| `lua_call(L, nargs, nres)` | `[-(nargs+1), +nres]` | call the function below the arguments |
| `luaL_tolstring(L, i, NULL)` | `[-0, +1]` | push a printable string for any value |

Negative indices count from the top (`-1` is the top), positive ones from the bottom. A negative index silently changes meaning after every push, so convert it with `lua_absindex` before pushing more values if you need it later.

A stack-dump helper and a `lua_pcall` with a message handler belong in every binding project. This program shows both:

```c
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static void dump_stack(lua_State *L, const char *label) {
  int top = lua_gettop(L);
  printf("%s (%d):", label, top);
  for (int i = 1; i <= top; i++) {
    printf(" [%d]%s", i, luaL_tolstring(L, i, NULL));  /* pushes a string */
    lua_pop(L, 1);                                       /* ...so pop it */
  }
  printf("\n");
}

static int traceback(lua_State *L) {           /* message handler for lua_pcall */
  luaL_traceback(L, L, lua_tostring(L, 1), 1);
  return 1;
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_pushinteger(L, 42);
  lua_pushstring(L, "hp");
  lua_newtable(L);
  dump_stack(L, "after pushes");
  lua_insert(L, 1);                    /* move the table to the bottom */
  dump_stack(L, "after insert");
  lua_setfield(L, 1, "name");          /* t.name = "hp"; pops the value */
  dump_stack(L, "after setfield");
  lua_settop(L, 0);

  int base = lua_gettop(L);
  lua_pushcfunction(L, traceback);
  luaL_loadstring(L, "local t = nil\nreturn t.x");
  int status = lua_pcall(L, 0, 1, base + 1);
  const char *msg = lua_tostring(L, -1);
  const char *nl = msg; while (*nl && *nl != '\n') nl++;
  printf("status %s, first line: %.*s\n", status == LUA_ERRRUN ? "LUA_ERRRUN" : "other",
         (int)(nl - msg), msg);
  printf("has traceback: %s\n", *nl ? "yes" : "no");
  lua_pop(L, 2);                       /* the message and the handler */
  printf("stack balanced: %s\n", lua_gettop(L) == base ? "yes" : "no");
  lua_close(L);
  return 0;
}
```

Output (the table's address differs from run to run):

```text
after pushes (3): [1]42 [2]hp [3]table: 0x564792842a00
after insert (3): [1]table: 0x564792842a00 [2]42 [3]hp
after setfield (2): [1]table: 0x564792842a00 [2]42
status LUA_ERRRUN, first line: [string "local t = nil..."]:2: attempt to index a nil value (local 't')
has traceback: yes
stack balanced: yes
```

`lua_pcall` returns a status code: `LUA_OK` (0) on success, `LUA_ERRRUN` for a runtime error, `LUA_ERRMEM` for out of memory, and `LUA_ERRERR` for an error inside the message handler. The handler runs before the stack unwinds, which is why it can add a traceback; without one, the C side only ever sees the message.

The mistakes that cause most crashes and leaks:

| Mistake | Effect | Fix |
| --- | --- | --- |
| Forgetting to pop a pushed value | the stack grows a little on every call until it overflows | check `lua_gettop` before and after in a debug build |
| Using a negative index after pushing | reads or writes the wrong slot | `lua_absindex`, or use positive indices |
| Keeping a `const char *` from `lua_tostring` after popping the string | dangling pointer once the string is collected | copy it, or keep the string on the stack |
| Calling Lua with `lua_call` from C code that holds resources | a Lua error `longjmp`s past your cleanup | use `lua_pcall`, or release resources first |
| Pushing many values in a loop | stack overflow beyond `LUA_MINSTACK` (20) | `luaL_checkstack(L, n, "message")` |
| Trusting argument types | crashes on bad input from scripts | `luaL_check*` and `luaL_opt*` for every argument |

### 14.10 A complete userdata type: Vec2 in C

Section 14.4 built a counter userdata. Real bindings usually need a little more: fields readable from Lua, methods, operators and a type check that rejects impostors. This module implements a Skirmish `Vec2` in C. The metatable is stored in the registry under a unique name, `luaL_checkudata` verifies that an argument really is a `Vec2`, and `__index` serves the fields `x` and `y` before falling back to a table of methods:

```c
#include <lua.h>
#include <lauxlib.h>
#include <math.h>

#define VEC2 "skirmish.Vec2"

typedef struct { double x, y; } Vec2;

static Vec2 *push_vec2(lua_State *L, double x, double y) {
  Vec2 *v = (Vec2 *)lua_newuserdatauv(L, sizeof(Vec2), 0);
  v->x = x; v->y = y;
  luaL_setmetatable(L, VEC2);          /* attach the shared metatable */
  return v;
}

static Vec2 *check_vec2(lua_State *L, int i) {
  return (Vec2 *)luaL_checkudata(L, i, VEC2);   /* raises a clear error otherwise */
}

static int vec2_new(lua_State *L) {
  push_vec2(L, luaL_optnumber(L, 1, 0), luaL_optnumber(L, 2, 0));
  return 1;
}

static int vec2_add(lua_State *L) {
  Vec2 *a = check_vec2(L, 1), *b = check_vec2(L, 2);
  push_vec2(L, a->x + b->x, a->y + b->y);
  return 1;
}

static int vec2_length(lua_State *L) {
  Vec2 *v = check_vec2(L, 1);
  lua_pushnumber(L, l_mathop(sqrt)(v->x * v->x + v->y * v->y));
  return 1;
}

static int vec2_index(lua_State *L) {      /* v.x, v.y, then methods */
  Vec2 *v = check_vec2(L, 1);
  const char *k = luaL_checkstring(L, 2);
  if (k[0] == 'x' && k[1] == '\0') { lua_pushnumber(L, v->x); return 1; }
  if (k[0] == 'y' && k[1] == '\0') { lua_pushnumber(L, v->y); return 1; }
  luaL_getmetatable(L, VEC2);
  lua_getfield(L, -1, "methods");
  lua_getfield(L, -1, k);              /* nil if there is no such method */
  return 1;
}

static int vec2_tostring(lua_State *L) {
  Vec2 *v = check_vec2(L, 1);
  lua_pushfstring(L, "Vec2(%f, %f)", v->x, v->y);
  return 1;
}

static const luaL_Reg meta[] = {
  { "__add", vec2_add }, { "__index", vec2_index }, { "__tostring", vec2_tostring },
  { NULL, NULL }
};
static const luaL_Reg methods[] = { { "length", vec2_length }, { NULL, NULL } };

int luaopen_vec2(lua_State *L) {
  luaL_newmetatable(L, VEC2);          /* registry[VEC2] = new table */
  luaL_setfuncs(L, meta, 0);
  luaL_newlib(L, methods);
  lua_setfield(L, -2, "methods");      /* metatable.methods = { length = ... } */
  lua_pop(L, 1);
  lua_pushcfunction(L, vec2_new);      /* the module itself is the constructor */
  return 1;
}
```

```lua
-- needs the compiled module: run with lua5.4 (not run under 5.5)
package.cpath = "./?.so;" .. package.cpath
local Vec2 = require("vec2")
local a, b = Vec2(3, 4), Vec2(1, 1)
local c = a + b
print(a.x, a.y, a:length())
print(tostring(c), c:length() > 6)
print(pcall(a.length, {}))
print(a.z, type(a.length))
```

Built with `gcc -O2 -Wall -shared -fPIC -I/usr/include/lua5.4 vec2.c -o vec2.so -lm` and run with `lua5.4`:

```text
3.0	4.0	5.0
Vec2(4.0, 5.0)	true
false	bad argument #1 to '?' (skirmish.Vec2 expected, got table)
nil	function
```

`luaL_checkudata` produced the third line's message: a plain table is not accepted as a `Vec2`, even though Lua code could give it `x` and `y` fields. The function name shows as `'?'` because the method was called through `pcall`, so Lua could not tell what name it was called by. `lua_pushfstring` supports only a few format codes, and its `%f` prints numbers the way Lua does, which is why the output shows `4.0` rather than C's `4.000000`.

Two design choices are worth copying. The module returns the constructor itself, so scripts write `Vec2(3, 4)`. And the methods live in a separate table inside the metatable, so adding a method never changes how `x` and `y` are found. A C `Vec2` is faster than a Lua table only when the work done per call is substantial; for tiny operations the cost of crossing between Lua and C dominates, which is why many games keep vectors in Lua and move whole algorithms, such as pathfinding over a large map, to C instead.

### 14.11 Summary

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
6. Add `__eq` and a scalar `__mul` to the C `Vec2` of Section 14.10, so that both `v * 3` and `3 * v` work.
7. Write a C function `range(n)` that returns the integers 1 to `n` as separate results, using `luaL_checkstack` so that it works for `n = 100`, and rejecting negative counts with `luaL_argcheck`.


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

### 15.7 The game loop: fixed timesteps and interpolation

LÖVE calls `love.update(dt)` once per frame with the time since the last frame. Using that `dt` directly for movement is fine for simple games, but it makes physics and combat depend on the frame rate: a slow frame produces one big step, which can let a fast bullet pass through a wall. Most action games therefore run their simulation at a *fixed* rate, say 60 steps per second, and let rendering run as fast as it can. An *accumulator* converts variable frame times into whole fixed steps:

```lua
local STEP = 1 / 60
local accumulator, steps_run = 0, 0
local state = { x = 0, prev_x = 0, vx = 120 }           -- pixels per second

local function simulate(dt)
  state.prev_x = state.x
  state.x = state.x + state.vx * dt
  steps_run = steps_run + 1
end

local function frame(dt)                                -- what love.update would do
  dt = math.min(dt, 0.25)                               -- avoid a "spiral of death"
  accumulator = accumulator + dt
  while accumulator >= STEP do
    simulate(STEP)
    accumulator = accumulator - STEP
  end
  local alpha = accumulator / STEP                      -- how far into the next step
  return state.prev_x + (state.x - state.prev_x) * alpha   -- position to draw
end

local frame_times = { 1/30, 1/144, 1/144, 1/60, 0.1, 1/60 }   -- an uneven frame rate
local total = 0
for _, dt in ipairs(frame_times) do frame(dt); total = total + dt end
print(("simulated %.4f s in %d fixed steps, %.4f s left over"):format(
  steps_run * STEP, steps_run, accumulator))
print(("x = %.1f, which is vx * simulated time: %s"):format(
  state.x, tostring(math.abs(state.x - 120 * steps_run * STEP) < 1e-9)))
```

Output:

```text
simulated 0.1667 s in 10 fixed steps, 0.0139 s left over
x = 20.0, which is vx * simulated time: true
```

The six frames add up to about 0.181 seconds, which is ten whole steps of 1/60 second with the remainder carried into the next frame. Three parts make this work. The `while` loop runs as many fixed steps as the elapsed time allows, so the simulation advances at exactly 60 steps per second of game time however uneven the frames are. Clamping `dt` stops a long pause (a window drag, a breakpoint) from forcing hundreds of catch-up steps. And `alpha` lets the renderer draw each object between its previous and current positions, so motion looks smooth even when a frame falls between two steps.

### 15.8 Scenes and state stacks

A game moves between screens: title, gameplay, pause, inventory, game over. A *state stack* handles this neatly. The top state receives updates, input and drawing; pushing a pause menu on top of gameplay suspends gameplay without destroying it, and popping the menu resumes exactly where play left off.

```lua
local Stack = { states = {} }
function Stack.push(s) Stack.states[#Stack.states + 1] = s; if s.enter then s:enter() end end
function Stack.pop()
  local s = table.remove(Stack.states)
  if s and s.leave then s:leave() end
  return s
end
function Stack.top() return Stack.states[#Stack.states] end
function Stack.update(dt) local s = Stack.top(); if s and s.update then s:update(dt) end end
function Stack.keypressed(k) local s = Stack.top(); if s and s.keypressed then s:keypressed(k) end end

local Pause = { name = "pause" }
function Pause:enter() print("paused") end
function Pause:leave() print("resumed") end
function Pause:keypressed(k) if k == "escape" then Stack.pop() end end

local Play = { name = "play", time = 0 }
function Play:update(dt) self.time = self.time + dt end
function Play:keypressed(k) if k == "escape" then Stack.push(Pause) end end

Stack.push(Play)
Stack.update(1.0)
Stack.keypressed("escape")          -- opens the pause menu
Stack.update(5.0)                   -- goes to the pause state, which ignores time
Stack.keypressed("escape")          -- closes it
Stack.update(1.0)
print(Stack.top().name, Play.time)
```

Output:

```text
paused
resumed
play	2.0
```

In LÖVE, forward `love.update`, `love.draw`, `love.keypressed` and the other callbacks to the stack. To draw gameplay dimmed behind a pause menu, let `Stack.draw` draw every state from the bottom up, or give each state a flag saying whether the state beneath it should still be drawn.

### 15.9 Performance and shipping checklist for LÖVE

| Area | Advice |
| --- | --- |
| Loading | create images, fonts, sounds and shaders once in `love.load`, never inside `love.update` or `love.draw` |
| Drawing many sprites | use a `SpriteBatch` or a texture atlas; each separate `love.graphics.draw` of a different image is a separate draw call |
| Text | cache `love.graphics.newText` objects for text that rarely changes |
| Garbage | avoid creating tables per frame in `love.update` (Section 13.10); reuse vectors and particle tables |
| Physics | `love.physics` (Box2D) expects metres, not pixels; set `love.physics.setMeter` and keep bodies a sensible size |
| Timing | use `love.timer.getTime()` for measurements, not `os.clock()` |
| Debugging | `love.errorhandler` can be replaced to show your own crash screen with the traceback |
| Packaging | zip the game folder's contents (with `main.lua` at the top level of the zip) and rename it to `.love`; fuse it with the LÖVE executable to make a standalone build |
| Saving | write only through `love.filesystem`, which uses a per-game save directory and works on every platform |

### 15.10 Summary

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
6. Add `Stack.draw()` to the state stack of Section 15.8. It draws the top state, and also the states beneath it for as long as each state above has `transparent = true`, drawing from the bottom up. Test it with gameplay, a transparent pause menu and an opaque inventory screen.
7. Use the fixed-timestep loop of Section 15.7 to simulate a falling ball with gravity, and show that two very different sequences of frame times that add up to the same number of fixed steps give exactly the same height.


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

### 16.6 Designing a mod API that lasts

The Skirmish loader works, but a mod API is a promise: once players have written mods against it, every change can break their work. Most of the cost of modding support comes after release, so a few design decisions up front pay for themselves.

| Decision | Good practice | Why |
| --- | --- | --- |
| Versioning | mods declare the API version they target, such as `api = 2`; the loader refuses or adapts mods for other versions | breaking changes become explicit instead of mysterious crashes |
| Surface area | expose a small, deliberate set of functions; never pass internal tables directly | anything you expose, someone will depend on |
| Data in, data out | give mods copies or read-only views of state, and accept plain tables back | a mod cannot corrupt the game's internal structures |
| Events over polling | let mods subscribe to events such as `on_turn` or `on_death` | the game controls when mod code runs and can time-limit each call |
| Capabilities | grant optional powers, such as file access or networking, per mod and visibly to the player | most mods need none, and a player should know which do |
| Failure isolation | run each callback in its own protected call with an instruction limit, and disable a mod after repeated errors | one bad mod must not take the game down (Section 10.9) |
| Load order and conflicts | load mods in a defined order and report when two mods register the same name | silent overrides are the hardest bugs to diagnose |

An event bus with per-handler error isolation is the heart of most mod APIs. Here is a compact one, with the version check and a conflict report:

```lua
local API_VERSION = 2
local handlers, registry, log = {}, {}, {}

local function make_api(mod_name)
  return {
    on = function(event, fn)
      handlers[event] = handlers[event] or {}
      table.insert(handlers[event], { mod = mod_name, fn = fn, errors = 0 })
    end,
    register = function(kind, name, def)
      local key = kind .. ":" .. name
      if registry[key] then
        log[#log + 1] = ("conflict: %s from %s replaces the one from %s"):format(key, mod_name, registry[key].mod)
      end
      registry[key] = { mod = mod_name, def = def }
    end,
  }
end

local function emit(event, ...)
  for _, h in ipairs(handlers[event] or {}) do
    if h.errors < 3 then
      local ok, err = pcall(h.fn, ...)
      if not ok then
        h.errors = h.errors + 1
        log[#log + 1] = ("%s: error in %s (%d): %s"):format(h.mod, event, h.errors,
          (tostring(err):gsub("^.-:%d+: ", "")))
      end
    end
  end
end

local function load_mod(name, mod)
  if mod.api ~= API_VERSION then
    log[#log + 1] = ("%s: needs API %s, game provides %d; not loaded"):format(name, tostring(mod.api), API_VERSION)
    return
  end
  mod.init(make_api(name))
end

load_mod("old_mod", { api = 1, init = function() end })
load_mod("hats", { api = 2, init = function(api)
  api.register("item", "hat", { armour = 1 })
  api.on("turn", function(n) if n == 2 then error("hat fell off") end end)
end })
load_mod("better_hats", { api = 2, init = function(api)
  api.register("item", "hat", { armour = 2 })
end })

for turn = 1, 3 do emit("turn", turn) end
for _, line in ipairs(log) do print(line) end
print("hat armour:", registry["item:hat"].def.armour)
```

Output:

```text
old_mod: needs API 1, game provides 2; not loaded
conflict: item:hat from better_hats replaces the one from hats
hats: error in turn (1): hat fell off
hat armour:	2
```

In a real game, `make_api` would build the sandboxed environment of Section 16.5 and `emit` would run handlers under its instruction limit, but the shape stays the same.

### 16.7 Validating configuration with a schema

Configuration files written in Lua are pleasant to edit, but a typo in a key or a string where a number belongs should produce a clear message, not a crash ten minutes into play. A small *schema*, itself a Lua table, describes what is allowed, and one function checks a configuration against it and fills in defaults:

```lua
local schema = {
  width      = { type = "number", default = 1280, min = 320 },
  height     = { type = "number", default = 720,  min = 240 },
  fullscreen = { type = "boolean", default = false },
  difficulty = { type = "string", default = "normal", one_of = { easy = true, normal = true, hard = true } },
}

local function validate(cfg, schema)
  local out, problems = {}, {}
  for key, value in pairs(cfg) do
    if not schema[key] then problems[#problems + 1] = ("unknown setting '%s'"):format(key) end
  end
  for key, rule in pairs(schema) do
    local v = cfg[key]
    if v == nil then
      v = rule.default
    elseif type(v) ~= rule.type then
      problems[#problems + 1] = ("'%s' should be a %s, got %s"):format(key, rule.type, type(v))
      v = rule.default
    elseif rule.min and v < rule.min then
      problems[#problems + 1] = ("'%s' must be at least %d"):format(key, rule.min)
      v = rule.min
    elseif rule.one_of and not rule.one_of[v] then
      problems[#problems + 1] = ("'%s' cannot be '%s'"):format(key, v)
      v = rule.default
    end
    out[key] = v
  end
  table.sort(problems)
  return out, problems
end

local cfg, problems = validate({ width = 200, fullscren = true, difficulty = "insane", height = "720" }, schema)
for _, p in ipairs(problems) do print(p) end
print(cfg.width, cfg.height, cfg.fullscreen, cfg.difficulty)
```

Output:

```text
'difficulty' cannot be 'insane'
'height' should be a number, got string
'width' must be at least 320
unknown setting 'fullscren'
320	720	false	normal
```

Reporting every problem at once, sorted, and still producing a usable configuration is friendlier than stopping at the first mistake. The unknown-key check catches the most common error of all, a misspelt setting name, which would otherwise be silently ignored.

### 16.8 Summary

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
6. Add an `off(event, fn)` function to the mod API of Section 16.6 that removes a handler, and make `emit` skip handlers from mods that have been disabled after three errors, reporting the disabling once.
7. Extend the schema validator of Section 16.7 with nested tables: a rule `{ type = "table", fields = { ... } }` validates a sub-table against its own schema, and problem messages name the full path, such as `'audio.volume'`.


## Chapter 17: Data Structures and Algorithms for Games

Lua has one data structure, the table, but games need many: queues of events, priority queues for pathfinding, grids for maps, spatial indexes for "who is near me?" and component stores for thousands of entities. This chapter builds each of them from tables, explains when to use it, and finishes by giving Skirmish fighters the ability to find their way around walls.

Every listing in this chapter is self-contained and was run on Lua 5.5 and Lua 5.4.

### 17.1 Choosing a structure

The right structure follows from the operations you do most often:

| You need to... | Use | Cost of the key operation |
| --- | --- | --- |
| Look things up by name or id | a dictionary table | constant on average |
| Keep items in order and add at the end | an array table | constant on average |
| Take items from the front and add at the back | a queue (Section 17.2) | constant |
| Keep the last n items, such as a combat log | a ring buffer (Section 17.2) | constant, fixed memory |
| Always take the smallest or most urgent item | a binary heap (Section 17.3) | logarithmic |
| Store a tile map | a flat array indexed by `(y - 1) * w + x` (Section 17.4) | constant |
| Find objects near a point | a spatial hash (Section 17.5) | roughly constant per query |
| Process thousands of entities by what they have | components (Section 17.6) | linear in the entities that match |

### 17.2 Queues and ring buffers

`table.remove(t, 1)` moves every remaining element, so using an array as a queue gets slower as it grows. A queue that keeps two indices, `first` and `last`, never moves anything:

```lua
local Queue = {}
Queue.__index = Queue
function Queue.new() return setmetatable({ first = 1, last = 0, items = {} }, Queue) end
function Queue:push(v) self.last = self.last + 1; self.items[self.last] = v end
function Queue:pop()
  if self.first > self.last then return nil end
  local v = self.items[self.first]
  self.items[self.first] = nil               -- let the value be collected
  self.first = self.first + 1
  return v
end
function Queue:size() return self.last - self.first + 1 end

local events = Queue.new()
events:push("spawn"); events:push("move"); events:push("attack")
print(events:pop(), events:pop(), events:size())
```

Output:

```text
spawn	move	1
```

A *ring buffer* keeps only the last n items in a fixed array, overwriting the oldest. It is ideal for a combat log, an input history for detecting combos, or frame times for an FPS graph, because its memory never grows:

```lua
local Ring = {}
Ring.__index = Ring
function Ring.new(capacity) return setmetatable({ cap = capacity, n = 0, head = 0, data = {} }, Ring) end
function Ring:push(v)
  self.head = self.head % self.cap + 1         -- 1, 2, ..., cap, 1, 2, ...
  self.data[self.head] = v
  if self.n < self.cap then self.n = self.n + 1 end
end
function Ring:items()                          -- oldest to newest
  local out = {}
  for i = 1, self.n do
    local idx = (self.head - self.n + i - 1) % self.cap + 1
    out[i] = self.data[idx]
  end
  return out
end

local inputs = Ring.new(4)
for _, key in ipairs({ "up", "up", "down", "down", "left", "right" }) do inputs:push(key) end
print(table.concat(inputs:items(), " "))
local recent = table.concat(inputs:items(), ",")
print("combo:", recent:find("down,left,right", 1, true) ~= nil)
```

Output:

```text
down down left right
combo:	true
```

### 17.3 Priority queues with a binary heap

Pathfinding, event scheduling and AI planning all need to take the "best" item next: the cheapest node, the earliest timer, the most urgent task. Sorting the whole list every time costs O(n log n) per operation. A *binary heap* stores items in an array arranged so that each parent is no larger than its children, which keeps the smallest item at index 1 and makes both insertion and removal O(log n).

For an item at index `i`, its children are at `2i` and `2i + 1`, and its parent at `i // 2`. Inserting appends the item and moves it up while it is smaller than its parent; removing takes the root, moves the last item to the root and moves it down while it is larger than a child:

```lua
-- file: heap.lua
local Heap = {}
Heap.__index = Heap

function Heap.new(less) return setmetatable({ n = 0, less = less or function(a, b) return a < b end }, Heap) end

function Heap:push(v)
  self.n = self.n + 1
  local i = self.n
  self[i] = v
  while i > 1 do                                 -- sift up
    local p = i // 2
    if not self.less(self[i], self[p]) then break end
    self[i], self[p] = self[p], self[i]
    i = p
  end
end

function Heap:pop()
  if self.n == 0 then return nil end
  local top = self[1]
  self[1] = self[self.n]
  self[self.n] = nil
  self.n = self.n - 1
  local i = 1
  while true do                                  -- sift down
    local l, r, smallest = 2 * i, 2 * i + 1, i
    if l <= self.n and self.less(self[l], self[smallest]) then smallest = l end
    if r <= self.n and self.less(self[r], self[smallest]) then smallest = r end
    if smallest == i then break end
    self[i], self[smallest] = self[smallest], self[i]
    i = smallest
  end
  return top
end

function Heap:peek() return self[1] end
function Heap:empty() return self.n == 0 end
return Heap
```

```lua
local Heap = require("heap")
local h = Heap.new()
for _, v in ipairs({ 7, 3, 9, 1, 5, 3 }) do h:push(v) end
local out = {}
while not h:empty() do out[#out + 1] = h:pop() end
print(table.concat(out, " "))

-- A timer queue: the earliest event comes out first, whatever order it was added in.
local timers = Heap.new(function(a, b) return a.at < b.at end)
timers:push({ at = 2.5, what = "reinforcements" })
timers:push({ at = 0.5, what = "torch flickers" })
timers:push({ at = 1.0, what = "door opens" })
while not timers:empty() do local t = timers:pop(); print(t.at, t.what) end
```

Output:

```text
1 3 3 5 7 9
0.5	torch flickers
1.0	door opens
2.5	reinforcements
```

The heap stores its items in its own array part (`self[1]`, `self[2]`, ...) and its fields in the hash part, so one table holds everything. A heap is not a sorted array: only the smallest item is guaranteed to be first. That is exactly enough for "take the best next", and it is why a heap is faster than keeping a sorted list.

### 17.4 Grids and A* pathfinding

A tile map is a grid, and the fastest way to store one in Lua is a flat array indexed by `(y - 1) * width + x`. Each cell is then a single integer key in the array part, which is faster and uses less memory than a table of row tables.

To move a fighter around walls, the game needs a path. *A\** (pronounced "A star") is the standard algorithm. It explores cells in order of `f = g + h`, where `g` is the cost of the cheapest known path from the start to the cell and `h` is an estimate of the remaining cost to the goal. With a heuristic that never overestimates, such as the Manhattan distance on a grid where moves go up, down, left and right, A* finds a shortest path while exploring far fewer cells than a blind search.

```lua
-- file: grid.lua
local Heap = require("heap")
local Grid = {}
Grid.__index = Grid

function Grid.from_strings(rows)
  local g = setmetatable({ w = #rows[1], h = #rows, cells = {} }, Grid)
  for y, row in ipairs(rows) do
    for x = 1, #row do g.cells[(y - 1) * g.w + x] = row:sub(x, x) end
  end
  return g
end
function Grid:index(x, y) return (y - 1) * self.w + x end
function Grid:get(x, y)
  if x < 1 or y < 1 or x > self.w or y > self.h then return "#" end   -- outside is wall
  return self.cells[self:index(x, y)]
end
function Grid:walkable(x, y) return self:get(x, y) ~= "#" end

local DIRS = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }

function Grid:find_path(sx, sy, gx, gy)
  local start, goal = self:index(sx, sy), self:index(gx, gy)
  local function h(i)
    local x, y = (i - 1) % self.w + 1, (i - 1) // self.w + 1
    return math.abs(x - gx) + math.abs(y - gy)
  end
  local open = Heap.new(function(a, b) return a.f < b.f end)
  local g, came_from, closed = { [start] = 0 }, {}, {}
  open:push({ i = start, f = h(start) })
  local explored = 0
  while not open:empty() do
    local cur = open:pop().i
    if cur == goal then
      local path = {}
      while cur do
        path[#path + 1] = { (cur - 1) % self.w + 1, (cur - 1) // self.w + 1 }
        cur = came_from[cur]
      end
      for a = 1, #path // 2 do path[a], path[#path - a + 1] = path[#path - a + 1], path[a] end
      return path, explored
    end
    if not closed[cur] then                    -- a cell can be in the heap twice; skip stale copies
      closed[cur] = true
      explored = explored + 1
      local cx, cy = (cur - 1) % self.w + 1, (cur - 1) // self.w + 1
      for _, d in ipairs(DIRS) do
        local nx, ny = cx + d[1], cy + d[2]
        if self:walkable(nx, ny) then
          local ni, cost = self:index(nx, ny), g[cur] + 1
          if not g[ni] or cost < g[ni] then
            g[ni], came_from[ni] = cost, cur
            open:push({ i = ni, f = cost + h(ni) })
          end
        end
      end
    end
  end
  return nil, explored
end
return Grid
```

```lua
local Grid = require("grid")
local map = Grid.from_strings({
  "..........",
  ".####.....",
  "....#.###.",
  "..#.#...#.",
  "..#.###.#.",
  "..#.....#.",
})
local path, explored = map:find_path(1, 6, 10, 6)
print("steps:", #path - 1, "cells explored:", explored)

local draw = {}
for y = 1, map.h do
  draw[y] = {}
  for x = 1, map.w do draw[y][x] = map:get(x, y) end
end
for _, p in ipairs(path) do draw[p[2]][p[1]] = "*" end
for y = 1, map.h do print(table.concat(draw[y])) end
print("into a wall:", map:find_path(1, 1, 3, 5) == nil, "open cell:", map:find_path(1, 1, 4, 6) ~= nil)
```

Output:

```text
steps:	19	cells explored:	41
*******...
*####.****
*...#.###*
*.#.#...#*
*.#.###.#*
*.#.....#*
into a wall:	true	open cell:	true
```

The wall at column 9 blocks the bottom row, so the shortest route climbs the left edge, crosses the top and comes down the right edge: 19 steps. A* explored 41 of the 60 cells to prove that; on a large open map the saving is far bigger, because the heuristic steers the search toward the goal. A goal inside a wall can never be reached, so `find_path` returns `nil` after exploring everything reachable.

Two details in `find_path` are worth noting. Instead of updating an item's priority inside the heap, which a simple heap cannot do, it pushes a new copy with the better cost and skips stale copies when they come out; this "lazy deletion" is simpler and usually just as fast. And the path is rebuilt backwards from the goal through `came_from`, then reversed in place.

### 17.5 Spatial hashing: who is near me?

`Arena:nearest_enemy` from Chapter 8 checks every fighter against every other fighter, which is O(n²) per round. With ten fighters that is nothing; with a thousand units it is a million distance checks per round. A *spatial hash* divides the world into square buckets and stores each object in the bucket for its position. A query then checks only the buckets around the point:

```lua
-- file: spatial.lua
local Spatial = {}
Spatial.__index = Spatial

function Spatial.new(cell_size) return setmetatable({ size = cell_size, buckets = {} }, Spatial) end
local function key(cx, cy) return cx * 65536 + cy end      -- one integer key per bucket

function Spatial:insert(obj)
  local cx, cy = obj.x // self.size, obj.y // self.size
  local k = key(cx, cy)
  local b = self.buckets[k]
  if not b then b = {}; self.buckets[k] = b end
  b[#b + 1] = obj
end

function Spatial:query(x, y, radius, out)
  out = out or {}
  local r2 = radius * radius
  for cx = (x - radius) // self.size, (x + radius) // self.size do
    for cy = (y - radius) // self.size, (y + radius) // self.size do
      local b = self.buckets[key(cx, cy)]
      if b then
        for _, o in ipairs(b) do
          local dx, dy = o.x - x, o.y - y
          if dx * dx + dy * dy <= r2 then out[#out + 1] = o end
        end
      end
    end
  end
  return out
end
return Spatial
```

```lua
local Spatial = require("spatial")
local world = Spatial.new(10)
local units = {}
for i = 1, 1000 do
  local u = { id = i, x = (i * 37) % 500, y = (i * 91) % 500 }
  units[i] = u
  world:insert(u)
end

local function brute(x, y, r)
  local n = 0
  for _, u in ipairs(units) do
    if (u.x - x) ^ 2 + (u.y - y) ^ 2 <= r * r then n = n + 1 end
  end
  return n
end

local found = world:query(250, 250, 30)
print(#found, brute(250, 250, 30), #found == brute(250, 250, 30))
```

Output:

```text
14	14	true
```

The spatial hash found the same 14 units as the brute-force scan, but it looked only at the units in the 49 buckets around the query point instead of all 1,000.

Choose the cell size close to the typical query radius. Much smaller cells make each query visit many empty buckets; much larger ones put too many objects in each bucket. For moving objects, rebuild the hash each frame (clearing and re-inserting is cheap) or move an object between buckets only when its bucket changes.

### 17.6 Entities and components

Class hierarchies (Chapter 8) struggle when game objects mix abilities freely: a burning, flying, poisoned crate that can be picked up does not fit neatly under `Fighter` or `Item`. The *entity-component-system* pattern (ECS) avoids the hierarchy. An *entity* is just an id. A *component* is plain data attached to an entity, such as a position or health. A *system* is a function that runs over every entity that has a particular set of components.

```lua
local World = { next_id = 0, components = {} }

function World.spawn(parts)
  World.next_id = World.next_id + 1
  local id = World.next_id
  for name, data in pairs(parts) do
    World.components[name] = World.components[name] or {}
    World.components[name][id] = data
  end
  return id
end

function World.each(names, fn)                 -- entities that have all the named components
  local first = World.components[names[1]] or {}
  local ids = {}
  for id in pairs(first) do ids[#ids + 1] = id end
  table.sort(ids)                              -- a stable order makes runs repeatable
  for _, id in ipairs(ids) do
    local args, ok = {}, true
    for i, n in ipairs(names) do
      local c = World.components[n] and World.components[n][id]
      if not c then ok = false; break end
      args[i] = c
    end
    if ok then fn(id, table.unpack(args, 1, #names)) end
  end
end

World.spawn({ pos = { x = 0, y = 0 }, vel = { x = 1, y = 0 }, name = { "arrow" } })
World.spawn({ pos = { x = 5, y = 5 }, health = { hp = 10 }, burning = { dps = 3 }, name = { "crate" } })
World.spawn({ pos = { x = 2, y = 2 }, vel = { x = 0, y = 1 }, health = { hp = 4 }, burning = { dps = 3 }, name = { "goblin" } })

local function movement() World.each({ "pos", "vel" }, function(_, p, v) p.x, p.y = p.x + v.x, p.y + v.y end) end
local function fire() World.each({ "health", "burning" }, function(_, h, b) h.hp = h.hp - b.dps end) end

for _ = 1, 2 do movement(); fire() end
World.each({ "name", "pos" }, function(id, n, p)
  local h = World.components.health[id]
  print(n[1], p.x, p.y, h and h.hp or "-")
end)
```

Output:

```text
arrow	2	0	-
crate	5	5	4
goblin	2	4	-2
```

The movement system never mentions crates and the fire system never mentions arrows; each runs on whatever has the components it needs. Adding a new behaviour means adding a component and a system, without touching existing code. The cost is indirection: data about one entity is spread across several tables. For a small game, plain classes are simpler; for hundreds of kinds of objects with mixed abilities, components scale better.

### 17.7 Project: Skirmish fighters find their way

The Skirmish arena so far was open ground, and fighters stepped straight toward their target. With `grid.lua` and `heap.lua`, the arena can have walls, and each fighter can follow a path. This version keeps the fighters as small tables so the listing stays self-contained; in the full project, the same logic goes into `Fighter:act`.

```lua
local Grid = require("grid")
local map = Grid.from_strings({
  ".......",
  ".#####.",
  ".......",
})
local fighters = {
  { name = "Ada",  team = "red",   x = 1, y = 3, hp = 10, atk = 3 },
  { name = "Grub", team = "green", x = 7, y = 1, hp = 8,  atk = 2 },
}
local function dist(a, b) return math.abs(a.x - b.x) + math.abs(a.y - b.y) end

local function act(f)
  local target
  for _, o in ipairs(fighters) do
    if o.team ~= f.team and o.hp > 0 and (not target or dist(f, o) < dist(f, target)) then target = o end
  end
  if not target then return end
  if dist(f, target) == 1 then
    target.hp = target.hp - f.atk
    return ("%s hits %s (%d hp left)"):format(f.name, target.name, target.hp)
  end
  local path = map:find_path(f.x, f.y, target.x, target.y)
  if path and #path > 2 then                   -- path[1] is where f stands; stop next to the target
    f.x, f.y = path[2][1], path[2][2]
    return ("%s moves to %d,%d"):format(f.name, f.x, f.y)
  end
end

for round = 1, 8 do
  for _, f in ipairs(fighters) do
    if f.hp > 0 then
      local line = act(f)
      if line then print(round, line) end
    end
  end
end
```

Output:

```text
1	Ada moves to 2,3
1	Grub moves to 7,2
2	Ada moves to 3,3
2	Grub moves to 7,3
3	Ada moves to 4,3
3	Grub moves to 6,3
4	Ada moves to 5,3
4	Grub hits Ada (8 hp left)
5	Ada hits Grub (5 hp left)
5	Grub hits Ada (6 hp left)
6	Ada hits Grub (2 hp left)
6	Grub hits Ada (4 hp left)
7	Ada hits Grub (-1 hp left)
```

Grub starts on the far side of the wall and walks around its end, while Ada walks along the open bottom row; they meet and fight. In the full game, the path would be cached and recomputed only when the target moves or every few turns, because pathfinding every turn for every unit is the most common performance problem in strategy games.

### 17.8 Summary

- Build every structure from tables, and choose it by the operation you perform most often.
- Queues with two indices and ring buffers with a wrapping head avoid moving elements.
- A binary heap gives the smallest item in O(log n), which is what pathfinding and timers need.
- Store grids as flat arrays; A* with a Manhattan heuristic finds shortest paths on 4-way grids.
- Spatial hashing turns "who is near me?" from a scan of everything into a look at a few buckets.
- Entity-component-system designs keep data in plain tables and behaviour in systems, which scales to many kinds of objects.

### Exercises

1. Add `Queue:peek()` and make `Queue` reset `first` and `last` to 1 and 0 when it becomes empty, so the indices do not grow forever.
2. Turn the heap into a *max*-heap by passing a different comparison, and use it to pick the three highest-scoring players from a list.
3. Change `find_path` to allow diagonal moves with cost 1.5 and use the octile distance `max(dx, dy) + 0.5 * min(dx, dy)` as the heuristic. Report the number of moves and the total cost for the route of Section 17.4.
4. Add `Spatial:remove(obj)` and `Spatial:move(obj, x, y)`, which moves an object between buckets only when its bucket changes.
5. Add a `poisoned` component and a system that removes it after three ticks, and show that removing a component makes the entity drop out of that system.

## Chapter 18: Data-Driven Design, State Machines and Little Languages

The fastest way to make a game better is to let designers change it without a programmer. That means moving content out of code and into data: unit stats, item lists, AI rules, dialogue. Lua is unusually good at this, because a Lua table constructor *is* a readable data format, and because Lua's syntax can be bent into small special-purpose languages. This chapter shows the main techniques and finishes by making Skirmish's units and AI data-driven.

Every listing in this chapter is self-contained and was run on Lua 5.5 and Lua 5.4.

### 18.1 Why data-driven?

| Hard-coded | Data-driven |
| --- | --- |
| a goblin's stats live inside `Goblin.new` | a goblin is a row in `units.lua` |
| changing a value means editing and testing code | changing a value means editing a table |
| only programmers can tune the game | designers and modders can |
| adding a unit means a new class | adding a unit means a new entry |
| errors appear as crashes | data can be validated with clear messages (Section 16.7) |

The cost is a little machinery to load, check and interpret the data, which this chapter builds.

### 18.2 Unit databases with templates

Most units share most of their values. Writing each in full invites inconsistency, so give entries a `base` that they inherit from, and resolve the inheritance once at load time:

```lua
local defs = {
  creature = { hp = 10, atk = 2, speed = 1, tags = { "living" } },
  goblin   = { base = "creature", hp = 8, atk = 3 },
  archer   = { base = "goblin", range = 3, atk = 2 },
  ogre     = { base = "creature", hp = 30, atk = 6, speed = 0.5 },
  golem    = { base = "statue", hp = 50 },              -- a mistake: no "statue"
}

local function resolve(defs)
  local done, visiting, problems = {}, {}, {}
  local function build(name)
    if done[name] then return done[name] end
    local def = defs[name]
    if not def then return nil, "unknown base '" .. name .. "'" end
    if visiting[name] then return nil, "inheritance cycle at '" .. name .. "'" end
    visiting[name] = true
    local out = {}
    if def.base then
      local parent, err = build(def.base)
      if not parent then visiting[name] = nil; return nil, err end
      for k, v in pairs(parent) do out[k] = v end
    end
    for k, v in pairs(def) do if k ~= "base" then out[k] = v end end
    out.id = name
    visiting[name] = nil
    done[name] = out
    return out
  end
  local names = {}
  for name in pairs(defs) do names[#names + 1] = name end
  table.sort(names)
  for _, name in ipairs(names) do
    local _, err = build(name)
    if err then problems[#problems + 1] = name .. ": " .. err end
  end
  return done, problems
end

local units, problems = resolve(defs)
for _, p in ipairs(problems) do print("problem:", p) end
local a = units.archer
print(a.id, a.hp, a.atk, a.range, a.speed, a.tags[1])
print(units.ogre.hp, units.goblin.range)
```

Output:

```text
problem:	golem: unknown base 'statue'
archer	8	2	3	1	living
30	nil
```

The archer inherits `hp = 8` from goblin and `speed` and `tags` from creature, and overrides `atk`. Two things deserve care. Resolution copies values, so nested tables such as `tags` are *shared* between units: if a game changes a unit's tags at run time, deep-copy them (Exercise 5.6) or treat definitions as read-only (Section 7.10). And `visiting` catches cycles such as a unit that is its own grandparent, which would otherwise recurse forever.

### 18.3 Table-driven state machines

Game AI is often a *finite state machine*: a guard is idle, becomes alert when it hears something, chases when it sees the player, attacks in range, and gives up after losing sight for a while. Written as nested `if` statements, this quickly becomes tangled. Written as data, each state lists its transitions as condition and target pairs, and one small function runs any machine:

```lua
local guard_fsm = {
  initial = "idle",
  states = {
    idle   = { { "heard_noise", "alert" }, { "sees_player", "chase" } },
    alert  = { { "sees_player", "chase" }, { "calm_for_3", "idle" } },
    chase  = { { "in_range", "attack" }, { "lost_player", "alert" } },
    attack = { { "out_of_range", "chase" } },
  },
}

local function step(fsm, state, facts)
  for _, t in ipairs(fsm.states[state]) do
    if facts[t[1]] then return t[2], t[1] end
  end
  return state
end

local timeline = {
  {},
  { heard_noise = true },
  { sees_player = true },
  { in_range = true },
  { out_of_range = true },
  { lost_player = true },
  { calm_for_3 = true },
}
local state = guard_fsm.initial
for tick, facts in ipairs(timeline) do
  local new, why = step(guard_fsm, state, facts)
  print(tick, state .. " -> " .. new, why or "")
  state = new
end
```

Output:

```text
1	idle -> idle	
2	idle -> alert	heard_noise
3	alert -> chase	sees_player
4	chase -> attack	in_range
5	attack -> chase	out_of_range
6	chase -> alert	lost_player
7	alert -> idle	calm_for_3
```

The machine is now data that can be drawn as a diagram, checked for unreachable states, and edited without touching `step`. Real games add `enter` and `exit` functions per state, for example to play an alert sound once on entering `alert`.

### 18.4 Behaviour trees

State machines get unwieldy when an agent has many behaviours with priorities. A *behaviour tree* composes small nodes instead. Each node is ticked and returns `"success"`, `"failure"` or `"running"`. Two composite nodes do most of the work:

| Node | Runs its children | Returns |
| --- | --- | --- |
| *sequence* | in order, until one does not succeed | success if all succeed; otherwise the first failure or running |
| *selector* | in order, until one does not fail | failure if all fail; otherwise the first success or running |
| *condition* | no children; tests something | success or failure |
| *action* | no children; does something | success, failure or running |

In Lua, each node is just a function that takes the agent and returns a status, and composites are closures over their children:

```lua
-- file: bt.lua
local bt = {}
function bt.sequence(...)
  local children = { ... }
  return function(agent)
    for _, child in ipairs(children) do
      local s = child(agent)
      if s ~= "success" then return s end
    end
    return "success"
  end
end
function bt.selector(...)
  local children = { ... }
  return function(agent)
    for _, child in ipairs(children) do
      local s = child(agent)
      if s ~= "failure" then return s end
    end
    return "failure"
  end
end
function bt.condition(test) return function(agent) return test(agent) and "success" or "failure" end end
function bt.action(fn) return fn end
return bt
```

```lua
local bt = require("bt")
local log = {}
local function say(agent, what) log[#log + 1] = agent.name .. ": " .. what end

local brain = bt.selector(
  bt.sequence(                                          -- flee when badly hurt
    bt.condition(function(a) return a.hp < 3 end),
    bt.action(function(a) say(a, "flees"); return "success" end)),
  bt.sequence(                                          -- attack an adjacent enemy
    bt.condition(function(a) return a.enemy_dist == 1 end),
    bt.action(function(a) say(a, "attacks"); return "success" end)),
  bt.action(function(a)                                 -- otherwise approach, which takes time
    a.enemy_dist = a.enemy_dist - 1
    say(a, "approaches")
    return a.enemy_dist > 1 and "running" or "success"
  end))

local grub = { name = "Grub", hp = 8, enemy_dist = 3 }
for tick = 1, 4 do
  if tick == 4 then grub.hp = 2 end
  local status = brain(grub)
  print(tick, status, log[#log])
end
```

Output:

```text
1	running	Grub: approaches
2	success	Grub: approaches
3	success	Grub: attacks
4	success	Grub: flees
```

Priorities come from order: fleeing is checked first, so it overrides attacking as soon as hp drops. Adding a behaviour, such as drinking a potion, means inserting one more sequence at the right place, without changing the others. Because the nodes are plain functions, a tree can also be built from data, for example `{ "selector", { "sequence", "is_hurt", "flee" }, ... }`, with a small function that maps names to node constructors.

### 18.5 Tweens and easing

Much of a game's feel comes from motion that eases in and out: a menu sliding, a health bar draining, damage numbers rising and fading. A *tween* moves a field from one value to another over a duration, shaped by an *easing function* that maps time from 0 to 1 onto progress from 0 to 1:

```lua
local ease = {
  linear   = function(t) return t end,
  in_quad  = function(t) return t * t end,
  out_quad = function(t) return t * (2 - t) end,
  in_out_cubic = function(t)
    if t < 0.5 then return 4 * t * t * t end
    local u = -2 * t + 2
    return 1 - u * u * u / 2
  end,
}

local tweens = {}
local function tween(obj, field, to, duration, easing)
  tweens[#tweens + 1] = { obj = obj, field = field, from = obj[field], to = to,
                          time = 0, duration = duration, ease = ease[easing or "linear"] }
end
local function update(dt)
  for i = #tweens, 1, -1 do
    local tw = tweens[i]
    tw.time = math.min(tw.time + dt, tw.duration)
    local p = tw.ease(tw.time / tw.duration)
    tw.obj[tw.field] = tw.from + (tw.to - tw.from) * p
    if tw.time >= tw.duration then table.remove(tweens, i) end
  end
end

local bar = { width = 100 }
local panel = { x = -200 }
tween(bar, "width", 40, 1.0, "out_quad")
tween(panel, "x", 0, 1.0, "in_out_cubic")
for step = 1, 4 do
  update(0.25)
  print(("t=%.2f width=%.1f panel=%.1f active=%d"):format(step * 0.25, bar.width, panel.x, #tweens))
end
```

Output:

```text
t=0.25 width=73.8 panel=-187.5 active=2
t=0.50 width=55.0 panel=-100.0 active=2
t=0.75 width=43.8 panel=-12.5 active=2
t=1.00 width=40.0 panel=0.0 active=0
```

`out_quad` starts fast and slows down, which suits a health bar draining after a hit; `in_out_cubic` starts and ends gently, which suits a panel sliding in. Because tweens are data (a table per tween), a designer can specify them in a file, and the same update function runs them all.

### 18.6 A little language for dialogue

Lua's syntax allows a call with a single string or table argument to drop its parentheses: `say "hello"` is `say("hello")`, and `choice { ... }` is `choice({ ... })`. With a custom environment for `load` (Section 2.9), a dialogue file can look like a script for writers rather than code, while still being ordinary Lua:

```lua
local script = [[
say "Welcome, traveller."
local answer = choice { "Buy a potion", "Ask about the cave", "Leave" }
if answer == 1 then
  say "That will be five gold."
  give "potion"
elseif answer == 2 then
  say "Nobody comes back from the cave."
  say "Well, almost nobody."
end
say "Safe travels."
]]

local function run_dialogue(source, choices)
  local inventory, lines = {}, {}
  local env = {
    say = function(text) coroutine.yield("line", text) end,
    choice = function(options) return coroutine.yield("choice", options) end,
    give = function(item) inventory[#inventory + 1] = item end,
  }
  local chunk = assert(load(source, "=dialogue", "t", env))
  local co = coroutine.create(chunk)
  local reply, next_choice = nil, 1
  while true do
    local ok, kind, value = coroutine.resume(co, reply)
    assert(ok, kind)
    if coroutine.status(co) == "dead" then break end
    reply = nil
    if kind == "line" then
      lines[#lines + 1] = value
    else                                   -- a choice: answer from the scripted list
      reply = choices[next_choice]; next_choice = next_choice + 1
      lines[#lines + 1] = ("> %s"):format(value[reply])
    end
  end
  return lines, inventory
end

local lines, items = run_dialogue(script, { 1 })
print(table.concat(lines, "\n"))
print("items:", table.concat(items, ","))
local _, none = run_dialogue(script, { 3 })
print("leaving gives", #none, "items")
```

Output:

```text
Welcome, traveller.
> Buy a potion
That will be five gold.
Safe travels.
items:	potion
leaving gives	0	items
```

This combines several of the book's ideas: the call syntax makes the script readable, the environment gives it exactly three functions and nothing else (so it cannot open files or touch the game's state), and the coroutine turns each `say` and `choice` into a pause that the game can show on screen and resume when the player clicks. Writers get a language that reads like a play; programmers get ordinary Lua they can test.

### 18.7 Project: data-driven Skirmish

The last step combines the chapter: unit definitions with templates come from data, and each unit's AI is a behaviour tree chosen by name in that data. The whole battle is now defined by tables a designer can edit:

```lua
local bt = require("bt")

local unit_defs = {
  soldier = { hp = 10, atk = 3, brain = "brave" },
  coward  = { base = "soldier", hp = 6, atk = 2, brain = "cautious" },
}
local army = {
  { name = "Ada",  def = "soldier", team = "red" },
  { name = "Grub", def = "coward",  team = "green" },
  { name = "Snag", def = "soldier", team = "green" },
}

local function make(def_name)
  local def, out = unit_defs[def_name], {}
  if def.base then for k, v in pairs(unit_defs[def.base]) do out[k] = v end end
  for k, v in pairs(def) do if k ~= "base" then out[k] = v end end
  return out
end

local units = {}
for _, entry in ipairs(army) do
  local u = make(entry.def)
  u.name, u.team, u.max_hp = entry.name, entry.team, u.hp
  units[#units + 1] = u
end

local function enemy_of(u)
  for _, o in ipairs(units) do if o.team ~= u.team and o.hp > 0 then return o end end
end
local attack = bt.action(function(u)
  local e = enemy_of(u)
  if not e then return "failure" end
  e.hp = e.hp - u.atk
  print(("%s hits %s for %d (%d left)"):format(u.name, e.name, u.atk, math.max(e.hp, 0)))
  return "success"
end)
local brains = {
  brave = attack,
  cautious = bt.selector(
    bt.sequence(bt.condition(function(u) return u.hp <= u.max_hp // 2 end),
                bt.action(function(u) print(u.name .. " hides"); return "success" end)),
    attack),
}

for round = 1, 4 do
  for _, u in ipairs(units) do
    if u.hp > 0 then brains[u.brain](u) end
  end
end
local alive = {}
for _, u in ipairs(units) do if u.hp > 0 then alive[#alive + 1] = u.name end end
print("standing:", table.concat(alive, ", "))
```

Output:

```text
Ada hits Grub for 3 (3 left)
Grub hides
Snag hits Ada for 3 (7 left)
Ada hits Grub for 3 (0 left)
Snag hits Ada for 3 (4 left)
Ada hits Snag for 3 (7 left)
Snag hits Ada for 3 (1 left)
Ada hits Snag for 3 (4 left)
Snag hits Ada for 3 (0 left)
standing:	Snag
```

Grub, the cautious unit, drops to half health after the first hit and its tree chooses to hide instead of attacking. In this short listing hiding is only a message, so Ada finishes Grub off; in the full game the hide action would move Grub out of reach, and another condition node could bring it back once healed. The point is where the decisions live: changing Snag to a coward, or giving every soldier 12 hp, is an edit to `unit_defs` or `army`, not to any function.

### 18.8 Summary

- Move content into data: tables are a readable format, and templates with `base` remove repetition.
- Resolve and validate data once at load time, reporting every problem clearly.
- State machines written as transition tables are easy to read, draw and change.
- Behaviour trees build priorities from small reusable nodes; in Lua each node is just a function.
- Tweens and easing functions are data plus one update loop.
- Lua's call syntax, custom environments and coroutines together make little languages, such as dialogue scripts, safe and pleasant to write.

### Exercises

1. Make `resolve` report a unit whose final definition lacks a required field from a list such as `{ "hp", "atk" }`.
2. Add `enter` and `exit` functions to the guard state machine and print a message whenever the guard enters `alert`.
3. Add a `bt.inverter(child)` node that turns success into failure and the reverse, and a `bt.repeat_n(n, child)` node that succeeds after its child has succeeded `n` times in total.
4. Add `ease.out_back`, which overshoots slightly before settling, using `1 + c3 * (t - 1)^3 + c1 * (t - 1)^2` with `c1 = 1.70158` and `c3 = c1 + 1`, and show that its value at `t = 0.8` is above 1.
5. Extend the dialogue language with `set(flag)` and `has(flag)` so that a second visit to the shopkeeper says something different, and run the script twice with the same flags table.

## Afterword

You have now seen Lua from both sides: as a language, small enough to learn completely, and as a tool, embedded in games, editors and servers. The ideas that make it powerful are few. Tables model all data. Functions are values, and closures carry state. Metatables let you redefine how values behave. Coroutines turn waiting into straight-line code. The C API lets a host program and Lua share work cleanly. Skirmish used every one of them, and grew from three tables into a tested, saved, embedded, drawn, moddable and data-driven game whose fighters find their way around walls.

The best next step is to build something. Write a small LÖVE game, script your editor, add a scripting layer to a program you already have, or open a game’s mod folder and read what is there. Lua rewards reading other people’s code, because there is so little language between you and the idea.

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

**1.5**

```lua
for row = 1, 5 do
  local cells = {}
  for col = 1, 5 do cells[col] = string.format("%4d", row * col) end
  print(table.concat(cells))
end
```

Output:

```text
   1   2   3   4   5
   2   4   6   8  10
   3   6   9  12  15
   4   8  12  16  20
   5  10  15  20  25
```

**1.6**

```lua
local function check_syntax(src)
  local f, err = load(src)
  if f then return true end
  return false, err
end
print(check_syntax("x = 1 + 2"))
print(check_syntax("x = = 2"))
```

Output:

```text
true
false	[string "x = = 2"]:1: unexpected symbol near '='
```

`load` only compiles the chunk; the function it returns is never called, so even code with side effects is safe to check this way.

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

**2.6, 2.7**

```lua
local function safe_idiv(a, b)
  if b == 0 then return nil, "division by zero" end
  return a // b
end
local function is_nan(x) return x ~= x end
local function is_integer_valued(x)
  return type(x) == "number" and x == x and math.tointeger(x) ~= nil
end
print(safe_idiv(7, 2), safe_idiv(7.0, 2), safe_idiv(7, 0))
print(is_nan(0/0), is_nan(1), is_integer_valued(3), is_integer_valued(3.0),
      is_integer_valued(3.5), is_integer_valued("3"))
```

Output:

```text
3	3.0	nil	division by zero
true	false	true	true	false	false
```

`b == 0` is true for both `0` and `0.0`, so one test covers integer and float divisors. `math.tointeger` returns `nil` for NaN and infinities as well as for fractions.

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

**3.6, 3.7**

```lua
local function collatz_steps(n)
  local steps = 0
  while n ~= 1 do
    if n % 2 == 0 then n = n // 2 else n = 3 * n + 1 end
    steps = steps + 1
  end
  return steps
end
local best, best_steps = 1, 0
for start = 1, 29 do
  local s = collatz_steps(start)
  if s > best_steps then best, best_steps = start, s end
end
print(best, best_steps)

local limit, is_composite, primes = 50, {}, {}
for i = 2, limit - 1 do
  if not is_composite[i] then
    primes[#primes + 1] = i
    for j = i * i, limit - 1, i do is_composite[j] = true end
  end
end
print(table.concat(primes, " "))
```

Output:

```text
27	111
2 3 5 7 11 13 17 19 23 29 31 37 41 43 47
```

Using `//` keeps `n` an integer; with `/` it would become a float and print as `1.0`.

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

**4.6, 4.7**

```lua
local function partial(f, a) return function(...) return f(a, ...) end end
local function mul(x, y) return x * y end
local double = partial(mul, 2)
print(double(21))

local function cooldown(f, ticks)
  local wait = 0
  return function(...)
    if wait > 0 then wait = wait - 1; return nil end
    wait = ticks - 1
    return f(...)
  end
end
local cast = cooldown(function(target) return "fireball hits " .. target end, 3)
for turn = 1, 7 do print(turn, cast("Grub")) end
```

Output:

```text
42
1	fireball hits Grub
2	nil
3	nil
4	fireball hits Grub
5	nil
6	nil
7	fireball hits Grub
```

`bind` must store arguments that may include `nil`. `{...}` loses track of how many arguments there were when one of them is `nil`, while `table.pack` records the count in the field `n`, so `table.unpack(t, 1, t.n)` gives back exactly what was passed.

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

**5.6, 5.7**

```lua
local function deep_copy(v, seen)
  if type(v) ~= "table" then return v end
  seen = seen or {}
  if seen[v] then return seen[v] end      -- already copied: reuse the copy
  local copy = {}
  seen[v] = copy                          -- record before recursing, for cycles
  for k, x in pairs(v) do copy[deep_copy(k, seen)] = deep_copy(x, seen) end
  return setmetatable(copy, getmetatable(v))
end

local shared = { 1, 2 }
local orig = { a = shared, b = shared }
orig.self = orig
local c = deep_copy(orig)
print(c.a == c.b, c.a ~= shared, c.self == c)

local function group_by(list, keyfn)
  local groups = {}
  for _, item in ipairs(list) do
    local k = keyfn(item)
    local g = groups[k]
    if not g then g = {}; groups[k] = g end
    g[#g + 1] = item
  end
  return groups
end
local fighters = {
  { name = "Ada", team = "red" }, { name = "Grub", team = "green" },
  { name = "Bo", team = "red" },
}
local by_team = group_by(fighters, function(f) return f.team end)
for _, team in ipairs({ "red", "green" }) do
  local names = {}
  for i, f in ipairs(by_team[team]) do names[i] = f.name end
  print(team, table.concat(names, ","))
end
```

Output:

```text
true	true	true
red	Ada,Bo
green	Grub
```

The `seen` table is what makes cycles and shared subtables work: it maps each original table to its copy, so the second time the copier meets a table it returns the copy it already made instead of recursing forever.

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

**6.6, 6.7**

```lua
local function starts_with(s, p) return s:sub(1, #p) == p end
local function ends_with(s, p) return p == "" or s:sub(-#p) == p end
print(starts_with("goblin", "gob"), ends_with("file.lua", ".lua"), ends_with("file.lua", ""))

local function parse_ini(text)
  local data, section = {}, nil
  for raw in text:gmatch("[^\n]+") do
    local line = raw:match("^%s*(.-)%s*$")
    if line == "" or line:sub(1, 1) == ";" then
      -- skip blank lines and comments
    elseif line:match("^%[.+%]$") then
      section = {}
      data[line:sub(2, -2)] = section
    else
      local k, v = line:match("^([%w_]+)%s*=%s*(.*)$")
      if k and section then section[k] = tonumber(v) or v end
    end
  end
  return data
end
local cfg = parse_ini([[
; game settings
[video]
width = 1280
fullscreen = no

[player]
name = Ada
]])
print(cfg.video.width, math.type(cfg.video.width), cfg.video.fullscreen, cfg.player.name)
```

Output:

```text
true	true	true
1280	integer	no	Ada
```

`s:sub(-0)` would be the whole string, which is why `ends_with` checks for the empty suffix first. The loop trims into a new local, `line`, rather than assigning to the loop variable `raw`, because Lua 5.5 makes loop variables read-only ("attempt to assign to const variable"). In the INI parser, `tonumber(v) or v` turns numeric values into numbers and leaves everything else as text.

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


**7.6, 7.7**

```lua
local wrappers = setmetatable({}, { __mode = "k" })   -- real table -> proxy
local function deep_readonly(t)
  if type(t) ~= "table" then return t end
  local p = wrappers[t]
  if p then return p end
  p = setmetatable({}, {
    __index = function(_, k) return deep_readonly(t[k]) end,
    __newindex = function(_, k) error("read-only field " .. tostring(k), 2) end,
    __len = function() return #t end,
  })
  wrappers[t] = p
  return p
end
local CFG = deep_readonly({ video = { w = 1280 } })
print(CFG.video.w, CFG.video == CFG.video)
print((pcall(function() CFG.video.w = 1 end)))

local function memoize(f)
  local results = setmetatable({}, { __mode = "v" })
  return function(x)
    local r = results[x]
    if r == nil then r = f(x); results[x] = r end
    return r
  end
end
local runs = 0
local make_sprite = memoize(function(name) runs = runs + 1; return { name = name } end)
local a, b = make_sprite("goblin"), make_sprite("goblin")
print(a == b, runs)
```

Output:

```text
1280	true
false
true	1
```

With weak values, a cached sprite is kept only while something else still uses it; once it is collected, the next call simply builds it again. Results that are not collectable, such as numbers, stay in the cache.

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

**8.6, 8.7**

```lua
local function is_a(obj, cls)
  local mt = getmetatable(obj)
  while type(mt) == "table" do
    if mt == cls then return true end
    local idx = rawget(mt, "__index")
    if idx == cls then return true end
    local up = getmetatable(type(idx) == "table" and idx or mt)
    mt = up and rawget(up, "__index")
  end
  return false
end
local Animal = {}; Animal.__index = Animal
local Dog = setmetatable({}, { __index = Animal }); Dog.__index = Dog
local rex = setmetatable({}, Dog)
print(is_a(rex, Dog), is_a(rex, Animal), is_a(rex, {}), is_a(42, Dog))

local Counter = {}
Counter.__index = Counter
Counter.__tostring = function(self)
  return ("Counter(%d: %s)"):format(self.n, table.concat(self.items, ", "))
end
function Counter.new() return setmetatable({ n = 0, items = {} }, Counter) end
function Counter:add(x) self.n = self.n + 1; self.items[#self.items + 1] = x end
local a, b = Counter.new(), Counter.new()
a:add("sword"); a:add("shield")
print(a, b)
```

Output:

```text
true	true	false	false
Counter(2: sword, shield)	Counter(0: )
```

`is_a` climbs one level at a time: from the object's metatable (`Dog`) to the table that `Dog`'s own metatable uses for `__index` (`Animal`), and so on until there is no further metatable.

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

**9.6, 9.7**

```lua
-- file: strict.lua
local strict = {}
local declared, previous = {}, nil
function strict.declare(name, value) declared[name] = true; rawset(_G, name, value) end
function strict.on()
  previous = getmetatable(_G)
  setmetatable(_G, {
    __newindex = function(_, k) error("assignment to undeclared global '" .. tostring(k) .. "'", 2) end,
    __index = function(_, k)
      if not declared[k] then error("read of undeclared global '" .. tostring(k) .. "'", 2) end
    end,
  })
end
function strict.off() setmetatable(_G, previous) end
return strict
```

```lua
-- file: lib/geometry.lua
return { VERSION = "2.1", area = function(w, h) return w * h end }
```

```lua
local strict = require("strict")
strict.on()
strict.declare("SCORE", 0)
SCORE = SCORE + 10
print(SCORE, (pcall(function() return missing end)))
strict.off()
print(missing)

local function require_version(name, major)
  local m = require(name)
  local v = tostring(m.VERSION or "0")
  local got = tonumber(v:match("^(%d+)"))
  if got ~= major then
    error(("module '%s' is version %s, but major version %d is required"):format(name, v, major), 2)
  end
  return m
end
print(require_version("lib.geometry", 2).area(3, 4))
local ok, err = pcall(require_version, "lib.geometry", 3)
print((err:gsub("^.-:%d+: ", "")))
```

Output:

```text
10	false
nil
12
module 'lib.geometry' is version 2.1, but major version 3 is required
```

`SCORE = SCORE + 10` works because `SCORE` was declared with `rawset`, so it is a real field of `_G` and the metamethods never fire for it.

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

**10.6, 10.7**

```lua
local function guard(name, f, max_failures)
  local failures = 0
  return function(...)
    if failures >= max_failures then return nil end
    local ok, result = pcall(f, ...)
    if ok then return result end
    failures = failures + 1
    print(("[%s] failure %d: %s"):format(name, failures, (tostring(result):gsub("^.-:%d+: ", ""))))
    return nil
  end
end
local flaky = guard("loot", function(n) if n % 2 == 0 then error("bad roll") end return n end, 2)
for n = 1, 6 do flaky(n) end

local function profile(f)
  local counts = {}
  debug.sethook(function()
    local info = debug.getinfo(2, "n")
    local name = info and info.name or "?"
    counts[name] = (counts[name] or 0) + 1
  end, "", 500)
  f()
  debug.sethook()
  local list = {}
  for name, n in pairs(counts) do list[#list + 1] = { name = name, n = n } end
  table.sort(list, function(a, b) return a.n > b.n end)
  return list
end
local function heavy() local s = 0; for i = 1, 300000 do s = s + i end; return s end
local function light() local s = 0; for i = 1, 3000 do s = s + i end; return s end
local result = profile(function() heavy(); light() end)
print("top:", result[1].name)
```

Output:

```text
[loot] failure 1: bad roll
[loot] failure 2: bad roll
top:	heavy
```

After the second failure the wrapper stops calling the function, so the roll for 6 produces no message.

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

**11.6, 11.7**

```lua
local timers, frame_waits, now, frame = {}, {}, 0, 0
local function advance(dt)
  now, frame = now + dt, frame + 1
  for i = #timers, 1, -1 do
    if timers[i].at <= now then local t = table.remove(timers, i); t.fn() end
  end
  for i = #frame_waits, 1, -1 do
    if frame_waits[i].at <= frame then local w = table.remove(frame_waits, i); w.fn() end
  end
end
local function resumer(co) return function() assert(coroutine.resume(co)) end end
local function wait(seconds)
  timers[#timers + 1] = { at = now + seconds, fn = resumer(coroutine.running()) }
  coroutine.yield()
end
local function wait_frames(n)
  frame_waits[#frame_waits + 1] = { at = frame + n, fn = resumer(coroutine.running()) }
  coroutine.yield()
end

assert(coroutine.resume(coroutine.create(function()
  wait_frames(2); print("after 2 frames, frame", frame)
  wait(1.0);      print(("after 1 second, t=%.2f"):format(now))
end)))
for _ = 1, 8 do advance(0.25) end

local function spawn_script(f)
  local co = coroutine.create(f)
  local handle = {}
  function handle.step(...) return coroutine.resume(co, ...) end
  function handle.cancel() return coroutine.close(co) end
  function handle.status() return coroutine.status(co) end
  return handle
end
local h = spawn_script(function()
  local torch <close> = setmetatable({}, { __close = function() print("torch put out") end })
  for i = 1, 10 do coroutine.yield(i) end
end)
print(select(2, h.step()), select(2, h.step()))
print(h.cancel(), h.status())
```

Output:

```text
after 2 frames, frame	2
after 1 second, t=1.50
1	2
torch put out
true	dead
```

The one-second wait starts at frame 2, when `now` is 0.5, so it ends at 1.5. `coroutine.close` returns `true` when the coroutine closed cleanly, or `false` and the error if a `__close` handler failed.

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

**12.6, 12.7**

```lua
local function smooth_damp(current, target, speed, dt)
  return target + (current - target) * math.exp(-speed * dt)
end
local two = smooth_damp(smooth_damp(0, 100, 3, 0.5), 100, 3, 0.5)
local one = smooth_damp(0, 100, 3, 1.0)
print(("%.6f %.6f"):format(two, one), math.abs(two - one) < 1e-9)

local function days_between(y1, m1, d1, y2, m2, d2)
  local a = os.time{ year = y1, month = m1, day = d1, hour = 12 }
  local b = os.time{ year = y2, month = m2, day = d2, hour = 12 }
  return math.floor(os.difftime(b, a) / 86400 + 0.5)
end
print(days_between(2027, 1, 1, 2027, 3, 1), days_between(2028, 1, 1, 2028, 3, 1))
```

Output:

```text
95.021293 95.021293	true
59	60
```

Exponential smoothing does not depend on the frame rate, unlike the common `x = x + (target - x) * 0.1` per frame, which moves faster on faster machines. Using noon and rounding protects `days_between` from daylight-saving changes, which make some days 23 or 25 hours long; 2028 is a leap year, hence 60.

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


**13.6, 13.7**

```lua
local function frame_meter()
  local m = { worst = 0 }
  local start
  function m.begin() collectgarbage("stop"); start = collectgarbage("count") end
  function m.finish()
    local used = collectgarbage("count") - start
    collectgarbage("restart")
    if used > m.worst then m.worst = used end
    return used
  end
  return m
end

local function neighbours(x, y) return { { x + 1, y }, { x - 1, y }, { x, y + 1 }, { x, y - 1 } } end

local function neighbours_into(out, x, y)      -- out holds four reusable pairs
  out[1][1], out[1][2] = x + 1, y
  out[2][1], out[2][2] = x - 1, y
  out[3][1], out[3][2] = x, y + 1
  out[4][1], out[4][2] = x, y - 1
  return out
end

local scratch = { {}, {}, {}, {} }
local old, new = frame_meter(), frame_meter()
for frame = 1, 10 do
  old.begin(); for i = 1, 1000 do neighbours(i, frame) end; old.finish()
  new.begin(); for i = 1, 1000 do neighbours_into(scratch, i, frame) end; new.finish()
end
print("old worst over 100 KB:", old.worst > 100, "new worst under 1 KB:", new.worst < 1)
print(table.concat(neighbours_into(scratch, 5, 5)[3], ","))
```

Output:

```text
old worst over 100 KB:	true	new worst under 1 KB:	true
5,6
```

The caller owns `scratch` and must use its contents before the next call overwrites them. That is the usual price of allocation-free APIs, so document it.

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

**14.6, 14.7** (compiled into a copy of `vec2.c` named `vec2b.c` and run with `lua5.4`)

```c
/* Exercise 14.6: __eq and scalar __mul for Vec2 (add to vec2.c) */
static int vec2_eq(lua_State *L) {
  Vec2 *a = check_vec2(L, 1), *b = check_vec2(L, 2);
  lua_pushboolean(L, a->x == b->x && a->y == b->y);
  return 1;
}
static int vec2_mul(lua_State *L) {          /* v * k or k * v */
  int vi = luaL_testudata(L, 1, VEC2) ? 1 : 2;
  Vec2 *v = check_vec2(L, vi);
  lua_Number k = luaL_checknumber(L, vi == 1 ? 2 : 1);
  push_vec2(L, v->x * k, v->y * k);
  return 1;
}
/* and in the meta array: { "__eq", vec2_eq }, { "__mul", vec2_mul }, */

/* Exercise 14.7: return n values, growing the stack safely */
static int range(lua_State *L) {
  lua_Integer n = luaL_checkinteger(L, 1);
  luaL_argcheck(L, n >= 0 && n <= 100000, 1, "count out of range");
  luaL_checkstack(L, (int)n, "too many results");
  for (lua_Integer i = 1; i <= n; i++) lua_pushinteger(L, i);
  return (int)n;
}
/* registered in luaopen_vec2 as a field of the methods table, for the test */
```

```lua
-- needs the compiled module: run with lua5.4 (not run under 5.5)
package.cpath = "./?.so;" .. package.cpath
local Vec2 = require("vec2b")
local a = Vec2(1, 2)
print(a == Vec2(1, 2), a == Vec2(2, 1), tostring(a * 3), tostring(2 * a))
print(select("#", a.range(100)), (select(100, a.range(100))))
print(pcall(a.range, -1))
```

Output:

```text
true	false	Vec2(3.0, 6.0)	Vec2(2.0, 4.0)
100	100
false	bad argument #1 to '?' (count out of range)
```

For `3 * v`, Lua calls `__mul` with the number first, so the function uses `luaL_testudata`, which returns `NULL` instead of raising an error, to find which argument is the vector. Without `luaL_checkstack`, pushing 100 values could overflow the 20 slots that a C function is guaranteed.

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

**15.6, 15.7**

```lua
local Stack = { states = {} }
function Stack.push(s) Stack.states[#Stack.states + 1] = s end
function Stack.draw()
  local first = #Stack.states
  while first > 1 and Stack.states[first].transparent do first = first - 1 end
  local drawn = {}
  for i = first, #Stack.states do drawn[#drawn + 1] = Stack.states[i].name end
  return table.concat(drawn, " -> ")
end
Stack.push({ name = "play" })
Stack.push({ name = "pause", transparent = true })
print(Stack.draw())
Stack.push({ name = "inventory" })
print(Stack.draw())

local STEP = 1 / 60
local function run(frame_times)
  local acc, y, vy, steps = 0, 100.0, 0.0, 0
  for _, dt in ipairs(frame_times) do
    acc = acc + math.min(dt, 0.25)
    while acc >= STEP do
      vy = vy - 9.8 * STEP
      y = y + vy * STEP
      acc, steps = acc - STEP, steps + 1
    end
  end
  return y, steps
end
local smooth = {}
for i = 1, 30 do smooth[i] = STEP end
smooth[31] = STEP / 2                                  -- half a step of slack
local jerky = { 10 * STEP, 5 * STEP, 15.5 * STEP }      -- the same 30.5 steps of time
local y1, n1 = run(smooth)
local y2, n2 = run(jerky)
print(n1, n2, ("%.6f"):format(y1), y1 == y2)
```

Output:

```text
play -> pause
inventory
30	30	98.734167	true
```

Thirty-one small frames and three large ones produce exactly the same thirty fixed steps, so the ball ends at exactly the same height, compared with `==` rather than a tolerance. That determinism is what makes replays and network lockstep possible. The half step of slack keeps rounding in the accumulated frame times from changing the number of steps.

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

**16.6, 16.7**

```lua
local handlers, log = {}, {}
local function on(mod, event, fn)
  handlers[event] = handlers[event] or {}
  table.insert(handlers[event], { mod = mod, fn = fn, errors = 0 })
end
local function off(event, fn)
  local list = handlers[event] or {}
  for i = #list, 1, -1 do if list[i].fn == fn then table.remove(list, i) end end
end
local function emit(event, ...)
  for _, h in ipairs(handlers[event] or {}) do
    if h.errors < 3 then
      local ok = pcall(h.fn, ...)
      if not ok then
        h.errors = h.errors + 1
        if h.errors == 3 then log[#log + 1] = h.mod .. " disabled after 3 errors" end
      end
    end
  end
end
local count = 0
local function counter() count = count + 1 end
on("stats", "turn", counter)
on("buggy", "turn", function() error("boom") end)
for _ = 1, 5 do emit("turn") end
off("turn", counter)
emit("turn")
print(count, #log, log[1])

local function validate(cfg, schema, prefix, problems)
  prefix, problems = prefix or "", problems or {}
  local out = {}
  for key in pairs(cfg) do
    if not schema[key] then problems[#problems + 1] = ("unknown setting '%s%s'"):format(prefix, key) end
  end
  for key, rule in pairs(schema) do
    local v, path = cfg[key], prefix .. key
    if rule.type == "table" then
      if v ~= nil and type(v) ~= "table" then
        problems[#problems + 1] = ("'%s' should be a table"):format(path)
        v = nil
      end
      out[key] = validate(v or {}, rule.fields, path .. ".", problems)
    elseif v == nil then
      out[key] = rule.default
    elseif type(v) ~= rule.type then
      problems[#problems + 1] = ("'%s' should be a %s, got %s"):format(path, rule.type, type(v))
      out[key] = rule.default
    else
      out[key] = v
    end
  end
  return out, problems
end
local schema = {
  audio = { type = "table", fields = {
    volume = { type = "number", default = 0.8 },
    muted  = { type = "boolean", default = false },
  } },
}
local cfg, problems = validate({ audio = { volume = "loud", mute = true } }, schema)
table.sort(problems)
for _, p in ipairs(problems) do print(p) end
print(cfg.audio.volume, cfg.audio.muted)
```

Output:

```text
5	1	buggy disabled after 3 errors
'audio.volume' should be a number, got string
unknown setting 'audio.mute'
0.8	false
```

The validator passes the same `problems` table down through every level, so one call collects the problems of the whole configuration.

### Chapter 17

**17.1**

```lua
local Queue = {}
Queue.__index = Queue
function Queue.new() return setmetatable({ first = 1, last = 0, items = {} }, Queue) end
function Queue:push(v) self.last = self.last + 1; self.items[self.last] = v end
function Queue:peek() return self.items[self.first] end
function Queue:pop()
  if self.first > self.last then return nil end
  local v = self.items[self.first]
  self.items[self.first] = nil
  self.first = self.first + 1
  if self.first > self.last then self.first, self.last = 1, 0 end   -- empty: reset
  return v
end
local q = Queue.new()
for round = 1, 3 do q:push(round); q:push(round * 10); q:pop(); q:pop() end
q:push("x")
print(q:peek(), q.first, q.last)
```

Output:

```text
x	1	1
```

**17.2**

```lua
local Heap = require("heap")
local scores = { ada = 92, bo = 78, cy = 85, dee = 99, eli = 61 }
local h = Heap.new(function(a, b) return a.score > b.score end)   -- "less" means "better"
for name, score in pairs(scores) do h:push({ name = name, score = score }) end
for i = 1, 3 do local p = h:pop(); print(i, p.name, p.score) end
```

Output:

```text
1	dee	99
2	ada	92
3	cy	85
```

**17.3** The changes are in the neighbour loop and the heuristic. Because costs are now fractional, `g` holds floats, and the path is shorter:

```lua
local Heap = require("heap")
local Grid = require("grid")
local DIRS8 = { { 1, 0, 1 }, { -1, 0, 1 }, { 0, 1, 1 }, { 0, -1, 1 },
                { 1, 1, 1.5 }, { 1, -1, 1.5 }, { -1, 1, 1.5 }, { -1, -1, 1.5 } }
function Grid:find_path8(sx, sy, gx, gy)
  local start, goal = self:index(sx, sy), self:index(gx, gy)
  local function h(i)
    local dx = math.abs((i - 1) % self.w + 1 - gx)
    local dy = math.abs((i - 1) // self.w + 1 - gy)
    return math.max(dx, dy) + 0.5 * math.min(dx, dy)
  end
  local open = Heap.new(function(a, b) return a.f < b.f end)
  local g, came_from, closed = { [start] = 0 }, {}, {}
  open:push({ i = start, f = h(start) })
  while not open:empty() do
    local cur = open:pop().i
    if cur == goal then
      local path = {}
      while cur do path[#path + 1] = cur; cur = came_from[cur] end
      return #path - 1, g[goal]
    end
    if not closed[cur] then
      closed[cur] = true
      local cx, cy = (cur - 1) % self.w + 1, (cur - 1) // self.w + 1
      for _, d in ipairs(DIRS8) do
        local nx, ny = cx + d[1], cy + d[2]
        if self:walkable(nx, ny) then
          local ni, cost = self:index(nx, ny), g[cur] + d[3]
          if not g[ni] or cost < g[ni] then
            g[ni], came_from[ni] = cost, cur
            open:push({ i = ni, f = cost + h(ni) })
          end
        end
      end
    end
  end
end
local map = Grid.from_strings({
  "..........", ".####.....", "....#.###.", "..#.#...#.", "..#.###.#.", "..#.....#.",
})
local moves, cost = map:find_path8(1, 6, 10, 6)
print(moves, cost)
```

Output:

```text
16	17.5
```

With diagonal moves the route needs 16 moves (cost 17.5) instead of 19. This simple version lets a diagonal step slip between two walls that touch at a corner; real games usually forbid that by also checking the two cells beside the diagonal.

**17.4**

```lua
local Spatial = require("spatial")
local function key(cx, cy) return cx * 65536 + cy end
function Spatial:remove(obj)
  local b = self.buckets[key(obj.x // self.size, obj.y // self.size)]
  if not b then return false end
  for i = #b, 1, -1 do if b[i] == obj then table.remove(b, i); return true end end
  return false
end
function Spatial:move(obj, x, y)
  local same = x // self.size == obj.x // self.size and y // self.size == obj.y // self.size
  if same then obj.x, obj.y = x, y; return false end
  self:remove(obj)
  obj.x, obj.y = x, y
  self:insert(obj)
  return true
end
local s = Spatial.new(10)
local u = { x = 1, y = 1 }
s:insert(u)
print(s:move(u, 5, 5), s:move(u, 15, 5), #s:query(15, 5, 1), #s:query(1, 1, 1))
```

Output:

```text
false	true	1	0
```

**17.5**

```lua
local comps = { name = {}, health = {}, poisoned = {} }
local function add(id, name, data) comps[name][id] = data end
add(1, "name", "goblin"); add(1, "health", { hp = 10 }); add(1, "poisoned", { ticks = 3, dps = 2 })
add(2, "name", "ogre");   add(2, "health", { hp = 20 })

local function poison_system()
  for id, p in pairs(comps.poisoned) do
    local h = comps.health[id]
    if h then h.hp = h.hp - p.dps end
    p.ticks = p.ticks - 1
    if p.ticks == 0 then comps.poisoned[id] = nil end    -- removing during pairs is allowed
  end
end
for tick = 1, 5 do
  poison_system()
  print(tick, comps.health[1].hp, comps.poisoned[1] ~= nil)
end
```

Output:

```text
1	8	true
2	6	true
3	4	false
4	4	false
5	4	false
```

Assigning `nil` to an existing field during a `pairs` traversal is allowed, so the system can remove the component as it goes. After the third tick the goblin no longer has the component, and the poison system no longer sees it.

### Chapter 18

**18.1** A check after resolution keeps `resolve` itself unchanged:

```lua
local function check_required(units, required)
  local problems = {}
  local names = {}
  for name in pairs(units) do names[#names + 1] = name end
  table.sort(names)
  for _, name in ipairs(names) do
    for _, field in ipairs(required) do
      if units[name][field] == nil then
        problems[#problems + 1] = ("%s: missing required field '%s'"):format(name, field)
      end
    end
  end
  return problems
end
local units = { goblin = { hp = 8, atk = 3 }, banner = { hp = 5 }, ghost = {} }
for _, p in ipairs(check_required(units, { "hp", "atk" })) do print(p) end
```

Output:

```text
banner: missing required field 'atk'
ghost: missing required field 'hp'
ghost: missing required field 'atk'
```

**18.2**

```lua
local fsm = {
  initial = "idle",
  states = {
    idle  = { transitions = { { "heard_noise", "alert" } } },
    alert = { transitions = { { "calm", "idle" } },
              enter = function() print("guard: Who's there?") end,
              exit  = function() print("guard: Must have been the wind.") end },
  },
}
local function step(fsm, state, facts)
  for _, t in ipairs(fsm.states[state].transitions) do
    if facts[t[1]] then
      local old, new = fsm.states[state], fsm.states[t[2]]
      if old.exit then old.exit() end
      if new.enter then new.enter() end
      return t[2]
    end
  end
  return state
end
local s = fsm.initial
for _, facts in ipairs({ { heard_noise = true }, {}, { calm = true } }) do s = step(fsm, s, facts) end
print(s)
```

Output:

```text
guard: Who's there?
guard: Must have been the wind.
idle
```

**18.3**

```lua
local bt = require("bt")
function bt.inverter(child)
  return function(agent)
    local s = child(agent)
    if s == "success" then return "failure" elseif s == "failure" then return "success" end
    return s
  end
end
function bt.repeat_n(n, child)
  local count = 0
  return function(agent)
    local s = child(agent)
    if s == "success" then count = count + 1 end
    if s == "failure" then return "failure" end
    return count >= n and "success" or "running"
  end
end
local not_hurt = bt.inverter(bt.condition(function(a) return a.hp < 5 end))
local swing3 = bt.repeat_n(3, bt.action(function(a) a.swings = a.swings + 1; return "success" end))
local a = { hp = 8, swings = 0 }
print(not_hurt(a), swing3(a), swing3(a), swing3(a), a.swings)
```

Output:

```text
success	running	running	success	3
```

**18.4**

```lua
local c1 = 1.70158
local c3 = c1 + 1
local function out_back(t) return 1 + c3 * (t - 1) ^ 3 + c1 * (t - 1) ^ 2 end
print(("%.4f %.4f %.4f"):format(out_back(0), out_back(0.8), out_back(1)), out_back(0.8) > 1)
```

Output:

```text
0.0000 1.0465 1.0000	true
```

**18.5**

```lua
local script = [[
if has "met_shopkeeper" then
  say "Back again? The potions have not got cheaper."
else
  say "Welcome, traveller. I have not seen you before."
  set "met_shopkeeper"
end
]]
local function run(source, flags)
  local lines = {}
  local env = {
    say = function(t) lines[#lines + 1] = t end,
    set = function(f) flags[f] = true end,
    has = function(f) return flags[f] == true end,
  }
  assert(load(source, "=dialogue", "t", env))()
  return lines
end
local flags = {}
print(run(script, flags)[1])
print(run(script, flags)[1])
```

Output:

```text
Welcome, traveller. I have not seen you before.
Back again? The potions have not got cheaper.
```

Keeping the flags in a table that the game owns, rather than in the script's environment, is what lets them survive between conversations and be written into a save file.

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| A* | A pathfinding algorithm that explores cells in order of known cost plus estimated remaining cost, and finds a shortest path when the estimate never overestimates (Chapter 17). |
| Accumulator | In a fixed-timestep loop, the stored leftover frame time that is spent in whole simulation steps (Chapter 15). |
| Array part | The section of a table that stores integer keys 1..n contiguously, for speed (Chapter 5). |
| Behaviour tree | AI built from small nodes (sequence, selector, condition, action) that each return success, failure or running (Chapter 18). |
| Binary heap | An array arranged so each parent is no larger than its children, giving the smallest item in O(log n); used as a priority queue (Chapter 17). |
| Border | An index n where `t[n]` is not nil and `t[n+1]` is nil; `#t` returns some border (Chapter 5). |
| Bytecode | The instructions of Lua's virtual machine, produced by the compiler and listed by `luac -l` (Chapter 13). |
| C API | The functions and macros through which C code embeds and extends Lua (Chapter 14). |
| Chunk | A unit of Lua code that is compiled and run as a whole: a file or a string passed to `load`. |
| Closure | A function together with the outer local variables (upvalues) it captures (Chapter 4). |
| Coroutine | A function that can suspend itself with `yield` and be resumed later, keeping its state (Chapter 11). |
| Dispatch table | A table that maps keys to functions, used instead of a `switch` statement (Chapter 5). |
| Easing function | A function mapping time from 0 to 1 onto progress from 0 to 1, used to shape tweens (Chapter 18). |
| Embedding | Running Lua inside a host program written in C or C++ (Chapter 14). |
| Entity-component-system (ECS) | A design where entities are ids, components are plain data attached to them, and systems process every entity with a given set of components (Chapter 17). |
| Environment | The table a chunk uses for its global names: `_ENV` in 5.2 and later, `setfenv` in 5.1 (Chapters 2 and 15). |
| Error boundary | A protected call around one independent piece of work, so that its failure is logged and contained (Chapter 10). |
| Finalizer | A `__gc` metamethod, run before the garbage collector frees an object (Chapter 13). |
| Finite state machine | A set of states with rules for moving between them, often written as a transition table (Chapter 18). |
| Fixed timestep | Running the simulation in steps of constant length, independent of the frame rate (Chapter 15). |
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
| Proper tail call | A call in the form `return f(args)` that reuses the caller's stack frame (Chapter 4). |
| Protected call | Calling a function with `pcall`, `xpcall` or `lua_pcall` so errors are caught, not propagated (Chapter 10). |
| Proxy | An empty table whose metamethods intercept every read and write to another table (Chapter 7). |
| Registry | A table only C code can reach, used to hold Lua values between C calls (Chapter 14). |
| Ring buffer | A fixed-size array that overwrites its oldest item, used for logs and input history (Chapter 17). |
| Sandbox | A restricted environment for running untrusted code safely (Chapter 16). |
| Schema | A table that describes the allowed keys, types and defaults of a configuration, used to validate it (Chapter 16). |
| Sequence | A table whose positive integer keys are exactly 1..n with no holes (Chapter 5). |
| Spatial hash | A table of buckets keyed by position, used to find nearby objects without checking every object (Chapter 17). |
| Stack (virtual) | The array of values through which C and Lua pass arguments and results (Chapter 14). |
| State stack | A stack of game states in which only the top one receives updates and input (Chapter 15). |
| Strict mode | A metatable on `_G` that raises an error on reads and writes of undeclared globals (Chapter 9). |
| To-be-closed variable | A local declared with `<close>`, whose value's `__close` metamethod runs when it leaves scope (Chapters 2 and 7). |
| Tween | An animation of a field from one value to another over a duration (Chapter 18). |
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

### Further reading for Chapters 15, 17 and 18

These are standard works on the game-programming techniques in the later chapters. They are cited from the author's knowledge and were not re-checked online for this edition:

- Glenn Fiedler, "Fix Your Timestep!", Gaffer On Games (2004): the classic explanation of the accumulator loop and interpolation in Section 15.7.
- Robert Nystrom, *Game Programming Patterns* (Genever Benning, 2014), also free to read online: the chapters "State", "Component", "Event Queue" and "Spatial Partition" cover Sections 17.2, 17.5, 17.6 and 18.3 in more depth.
- Peter E. Hart, Nils J. Nilsson and Bertram Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths", *IEEE Transactions on Systems Science and Cybernetics* 4(2), 1968: the original description of A*.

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


