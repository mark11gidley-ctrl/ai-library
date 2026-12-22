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

## 3.10 Summary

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
