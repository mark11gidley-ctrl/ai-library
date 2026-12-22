# Chapter 3: Expressions and Control Flow


Lua's control structures are few and conventional: `if`, `while`, `repeat`, two kinds of `for`, `break` and `goto`. Its operators hold two surprises worth learning early: `and`/`or` return operands rather than booleans, and `~=` means "not equal".

## 3.1 Operators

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

## 3.2 `and`, `or` and `not`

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

## 3.3 `if`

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

## 3.4 `while` and `repeat`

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

## 3.5 Numeric `for`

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

## 3.6 Generic `for` and iterators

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

## 3.7 `break`, `goto` and `continue`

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

## 3.8 Integer and bitwise tricks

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

## 3.9 Project: Skirmish, a dice roll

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

## 3.10 Nil-safe access and guard chains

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

## 3.11 Loops in depth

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

## 3.12 Summary

- `~=` is "not equal". Comparisons never convert between strings and numbers.
- `and`/`or` return operands: `x or default` and `c and a or b` are standard idioms.
- Loops: `while`, `repeat ... until`, numeric `for`, and generic `for` with `ipairs` or `pairs`.
- Lua has no `continue` or `switch`; use `goto continue` and `elseif` chains or tables.

## Exercises

1. Print every number from 1 to 30, but print "Fizz" for multiples of 3, "Buzz" for multiples of 5 and "FizzBuzz" for both.
2. Write a loop that sums the integers from 1 to 1000 that are divisible by 3 or 7.
3. Show with a short program why `c and false or "fallback"` misbehaves, and fix it with `if`.
4. Use bit flags to store four abilities (fly, swim, climb, burrow) for a creature, then print which abilities it has.
5. Write a nested loop that finds the first pair (a, b) with 1 ≤ a < b ≤ 20 and a² + b² = 15², and leaves both loops with `goto`.
6. Write `collatz_steps(n)` that counts how many steps the rule "halve if even, otherwise triple and add one" takes to reach 1, and find which starting number below 30 takes the most steps.
7. Use the sieve of Eratosthenes to print all primes below 50.
