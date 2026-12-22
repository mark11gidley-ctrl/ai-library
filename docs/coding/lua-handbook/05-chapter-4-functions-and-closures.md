# Chapter 4: Functions and Closures


Functions in Lua are first-class values: you can store them in variables and tables, pass them as arguments and return them from other functions. Combined with lexical scoping, this gives *closures*, the single most useful idea in Lua after tables.

## 4.1 Defining and calling functions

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

## 4.2 Multiple results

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

## 4.3 Variadic functions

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

## 4.4 Functions as values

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

## 4.5 Closures and upvalues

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

## 4.6 Writing iterators with closures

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

## 4.7 Recursion and proper tail calls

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

## 4.8 Memoisation, a closure pattern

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

## 4.9 How closures really work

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

## 4.10 Function patterns for games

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

## 4.11 Common mistakes with functions

| Mistake | Symptom | Fix |
| --- | --- | --- |
| `local f = function() ... f() ... end` | `attempt to call a nil value (global 'f')` inside recursion | `local function f() ... end` |
| Calling a function before the line that defines it | `attempt to call a nil value` | Define first, or forward-declare `local f` and assign later. |
| Expecting all results from a call in the middle of a list | values silently missing | Put the call last, or capture results in locals first. |
| `return (f())` when you wanted all results | only one value returned | Remove the parentheses. |
| Creating closures in a hot loop | garbage collection pauses | Create the function once outside the loop. |
| Long-lived callbacks capturing big tables | memory that never frees | Unregister callbacks; capture only what you need. |

## 4.12 Summary

- Functions are values. Missing arguments are `nil`; extra ones are dropped.
- Only a call in the last position of a list keeps all its results.
- `...` accepts variable arguments; use `table.pack` or, in 5.5, `...name`.
- Closures capture variables, giving private state and easy iterators.
- `return f(x)` is a proper tail call and uses no extra stack.

## Exercises

1. Write `compose(f, g)` that returns a function computing `f(g(x))`.
2. Write `reduce(t, f, init)` and use it to compute the product of `{1, 2, 3, 4, 5}`.
3. Write an iterator `chars(s)` that yields each character of a string with its position.
4. Write `once(f)`, which returns a function that calls `f` the first time and returns the same result on every later call without calling `f` again.
5. Explain why `local f = function(n) return n == 0 and 1 or n * f(n-1) end` fails, and fix it two ways.
6. Write `partial(f, a)` that fixes just the first argument, and use it to make `double = partial(mul, 2)`. Then explain why the general `bind` in Section 4.10 needs `table.pack` rather than `{...}`.
7. Write `cooldown(f, ticks)`, which returns a function that calls `f` at most once every `ticks` calls, returning `nil` when `f` is still cooling down. Test it with a fireball that has a three-turn cooldown.
