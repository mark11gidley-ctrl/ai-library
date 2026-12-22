# Chapter 1: Getting Started


Lua is easy to install, starts in milliseconds and fits in a few hundred kilobytes. By the end of this chapter you will have a working interpreter, know how to use its interactive prompt, and have written and run your first script.

## 1.1 What Lua is, and why it looks the way it does

Lua was created in 1993 at PUC-Rio, the Pontifical Catholic University of Rio de Janeiro, by Roberto Ierusalimschy, Luiz Henrique de Figueiredo and Waldemar Celes. Its name is Portuguese for "moon". It was designed from the start as an *extension language*: a language you embed in a larger program written in C or C++, so users can configure and script it without recompiling. Four design goals follow from that, and they explain most of what you will see in this book:

| Goal | What it means for you |
| --- | --- |
| Small | The whole interpreter is about 30,000 lines of ANSI C. It embeds anywhere: games, routers, cameras, editors. |
| Portable | It builds with any standard C compiler, with no platform-specific code in the core. |
| Fast | Lua is among the fastest dynamic language interpreters, and LuaJIT is faster still. |
| Simple, with powerful mechanisms | Instead of many features, Lua gives a few general ones (tables, metatables, closures, coroutines) from which you build what you need. |

The last point matters most. Lua has no built-in classes, but you can build classes in ten lines (Chapter 8). It has one data structure, the table, which serves as array, dictionary, object, module and namespace (Chapter 5). Learning Lua is mostly learning to combine a handful of mechanisms well.

## 1.2 Installing Lua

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

## 1.3 The interactive prompt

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

## 1.4 Your first script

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

## 1.5 Command-line options and script arguments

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

## 1.6 Editors and tools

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

## 1.7 How Lua runs your code

When you run a script, Lua does two things. First it *compiles* the source into bytecode for a register-based virtual machine. Then it *executes* that bytecode. Compiling is so fast that you rarely notice it. The `luac` tool compiles ahead of time and can list the bytecode with `luac -l`, which is a good way to see what the machine really does, as you will in Chapter 13.

Because the compiler runs first, a syntax error anywhere in a file stops the whole file before any of it runs. A runtime error, such as calling a `nil` value, stops at the line where it happens.

## 1.8 Lua for programmers coming from other languages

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

## 1.9 First-day mistakes and how to read the error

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

## 1.10 Summary

- Lua is a small, portable, fast extension language built around a few general mechanisms.
- Install it from a package manager, build it from source, or use the copy inside your engine.
- Use the REPL to experiment, and run scripts with `lua file.lua`.
- `--` starts a comment, `..` joins strings, and `local` makes a variable local.

## Exercises

1. Install Lua and print its version from inside Lua using the global `_VERSION`.
2. Write a script that prints the numbers 1 to 5, each on its own line, using a `for` loop.
3. Write a script `greet.lua` that greets the name given as its first argument, or "stranger" if none is given. (Hint: `arg[1] or "stranger"`.)
4. Find out what happens when you run a file that has a syntax error on its last line but a `print` on its first. Explain the result using Section 1.7.
5. Print a multiplication table for 1 to 5 as a neat grid, using `string.format("%4d", n)` for each cell.
6. Write `check_syntax(src)` that returns `true` if a string of Lua code compiles, or `false` and the error message if it does not, without running the code. (Hint: `load` compiles but does not run.)
