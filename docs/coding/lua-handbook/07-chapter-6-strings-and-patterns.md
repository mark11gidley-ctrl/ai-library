# Chapter 6: Strings and Patterns


Strings in Lua are immutable sequences of bytes with a rich library attached. Lua does not use regular expressions; it has its own *patterns*, which are smaller, faster to implement and cover most everyday text processing. This chapter covers literals, the string library, formatting, patterns and UTF-8.

## 6.1 String literals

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

## 6.2 The string library and method syntax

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

## 6.3 Building strings efficiently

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

## 6.4 Formatting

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

## 6.5 Patterns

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

## 6.6 find, match, gmatch and gsub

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

## 6.7 Practical recipes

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

## 6.8 UTF-8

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

## 6.9 Project: Skirmish combat log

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

## 6.10 Pattern cookbook for game data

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

## 6.11 String performance and pitfalls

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

## 6.12 Summary

- Strings are immutable bytes. Use `s:method()` syntax for the string library.
- Build large strings with a table and `table.concat`, not repeated `..`.
- `string.format` is `printf`; `%q` writes a value Lua can read back.
- Lua patterns use `%` for escapes and classes, `-` for lazy repetition, `%b` for balanced pairs.
- Use the `utf8` library when characters, not bytes, matter.

## Exercises

1. Write `capitalize(s)` that upper-cases the first letter of every word.
2. Write `is_identifier(s)` that returns true if `s` is a valid Lua name (a letter or underscore, then letters, digits or underscores).
3. Parse `"key1=val1;key2=val2"` into a table with `gmatch`.
4. Write `wrap(s, width)` that breaks text into lines no longer than `width` characters, breaking only at spaces.
5. Write `template(s, vars)` that replaces `${name}` in `s` with `vars.name`, leaving unknown names untouched.
6. Write `starts_with(s, p)` and `ends_with(s, p)` without patterns, and show that `ends_with("file.lua", "")` is true.
7. Parse a small INI-style settings text with `[section]` headers and `key = value` lines into nested tables, ignoring blank lines and lines starting with `;`.
