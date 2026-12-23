# Chapter 3: Functions, Closures and Upvalues


A Lua function value is not code. It is a small object, a **closure**, that pairs shared, immutable code with the variables that code captured. Understanding the split between the two, and the clever trick Lua uses to let closures share variables that may still be living on the stack, explains closure costs, loop-capture bugs, how globals work, and why `load` can give a chunk any environment you like.

## 3.1 Prototypes and closures

When Lua compiles a chunk, it produces a tree of **function prototypes**, one per `function` in the source. A prototype holds everything that is the same for every instance of that function:

```c
/* Simplified from lobject.h */
typedef struct Proto {
  CommonHeader;
  lu_byte numparams;      /* number of fixed parameters */
  lu_byte flag;           /* vararg and other flags */
  lu_byte maxstacksize;   /* registers needed by this function */
  int sizecode, sizek, sizep, sizeupvalues;
  Instruction *code;      /* the bytecode */
  TValue *k;              /* constants used by the function */
  struct Proto **p;       /* prototypes of nested functions */
  Upvaldesc *upvalues;    /* where each upvalue comes from */
  /* ... plus debug information: line numbers, local names, source ... */
} Proto;
```

Executing a `function ... end` expression does not compile anything. It runs one instruction, `CLOSURE`, which allocates a **closure**: a pointer to the prototype plus one pointer per upvalue.

```c
typedef struct LClosure {
  ClosureHeader;          /* CommonHeader + number of upvalues + gclist */
  struct Proto *p;
  UpVal *upvals[1];       /* really 'nupvalues' entries */
} LClosure;
```

Every closure made from the same `function` expression shares its prototype, its bytecode and its constants. What differs is only the upvalue array. That is why a closure is cheap in memory (Chapter 1 measured 32 bytes with no upvalues) and why creating one still costs an allocation and later a collection.

The cost shows up when closures are created in hot loops:

```lua
-- Creating closures inside a hot loop allocates; hoisting them does not.
local N = 2000000
local function best(f)
  local b = math.huge
  for _ = 1, 5 do local t0 = os.clock(); f(); b = math.min(b, os.clock() - t0) end
  return b * 1000
end
local data = {}
for i = 1, 1000 do data[i] = i end

local function apply(f, x) return f(x) end

local inner = best(function()
  local s = 0
  for i = 1, N do
    s = s + apply(function(x) return x * 2 end, i)          -- new closure each time
  end
end)
local captured = best(function()
  local s, k = 0, 3
  for i = 1, N do
    s = s + apply(function(x) return x * k end, i)          -- new closure + upvalue each time
  end
end)
local hoisted = best(function()
  local s = 0
  local double = function(x) return x * 2 end               -- one closure
  for i = 1, N do s = s + apply(double, i) end
end)
local inline = best(function()
  local s = 0
  for i = 1, N do s = s + i * 2 end
end)
print(string.format("closure per iteration      %6.1f ms", inner))
print(string.format("closure + upvalue per iter %6.1f ms", captured))
print(string.format("one hoisted closure        %6.1f ms", hoisted))
print(string.format("no call at all             %6.1f ms", inline))
```

Output (Lua 5.5):

```text
closure per iteration       101.8 ms
closure + upvalue per iter  118.0 ms
one hoisted closure          67.9 ms
no call at all               15.8 ms
```

Output (Lua 5.4):

```text
closure per iteration       117.8 ms
closure + upvalue per iter  153.7 ms
one hoisted closure          73.5 ms
no call at all               17.9 ms
```

Calling through a function value costs something even when the function is reused (compare the hoisted closure with no call at all), and creating a fresh closure on every iteration roughly doubles that cost again, because each iteration allocates an object that the collector must later free. When a callback does not depend on the loop's variables, create it once outside the loop.

## 3.2 Upvalues: open and closed

An inner function can use the local variables of the functions around it. Those variables are its **upvalues**. The difficulty is that a local variable lives in a register on the Lua stack, and the stack frame disappears when its function returns, but a closure that captured the variable may live on.

Lua solves this with `UpVal` objects that change representation during their life:

```c
/* Simplified from lfunc.h / lobject.h */
typedef struct UpVal {
  CommonHeader;
  union {
    TValue *p;            /* points to the variable: on the stack, or to 'value' below */
  } v;
  union {
    struct {              /* while open: links in the list of open upvalues */
      struct UpVal *next;
      struct UpVal **previous;
    } open;
    TValue value;         /* once closed: the variable itself lives here */
  } u;
} UpVal;
```

1. **Open.** When a closure captures a variable that is still on the stack, the `UpVal` points at the stack slot. Reads and writes through the closure go to the same slot the enclosing function uses, so both see every change. Each thread keeps a list of its open upvalues, sorted by stack position, and a variable captured by several closures gets exactly one `UpVal`, found by searching that list.
2. **Closed.** When the variable goes out of scope (its block ends or its function returns), Lua copies the value into the `UpVal`'s own `value` field and repoints `v.p` at it. From then on the closures share the variable through the `UpVal`, and nobody else can reach it.

Closing happens at the instruction level: when a block that declared captured variables exits, the compiler emits a `CLOSE` instruction (or folds the work into `RETURN`). That is the only cost captured variables add to code that does not use them through closures.

Sharing is visible from Lua with `debug.upvalueid`, which returns a unique identity for the `UpVal` object behind a closure's upvalue:

```lua
-- Two closures created in the same scope share one upvalue.
local function counter()
  local n = 0
  local function inc() n = n + 1; return n end
  local function get() return n end
  return inc, get
end
local inc, get = counter()
inc(); inc()
print("get() sees", get())
print("same upvalue object:", debug.upvalueid(inc, 1) == debug.upvalueid(get, 1))

-- Each call of counter() makes a fresh variable, so a fresh upvalue.
local inc2 = counter()
print("different counters share?", debug.upvalueid(inc, 1) == debug.upvalueid(inc2, 1))
```

Output:

```text
get() sees	2
same upvalue object:	true
different counters share?	false
```

`inc` and `get` captured the same `n`, so they share one `UpVal`. A second call of `counter` creates a new `n` and therefore a new `UpVal`.

## 3.3 Loop variables and the capture trap

Because closures capture variables, not values, the question "which variable?" matters. Lua's numeric and generic `for` loops create a **fresh control variable for each iteration**, so closures created in different iterations see different variables. A variable declared outside the loop is one variable for the whole loop:

```lua
-- A for loop creates a fresh control variable on every iteration...
local fs = {}
for i = 1, 3 do fs[#fs + 1] = function() return i end end
print(fs[1](), fs[2](), fs[3]())

-- ...but a variable declared outside the loop is one variable, shared by all.
local gs, j = {}, 0
while j < 3 do
  j = j + 1
  gs[#gs + 1] = function() return j end
end
print(gs[1](), gs[2](), gs[3]())

-- The fix: a local inside the loop body is fresh each iteration.
local hs, k = {}, 0
while k < 3 do
  k = k + 1
  local mine = k
  hs[#hs + 1] = function() return mine end
end
print(hs[1](), hs[2](), hs[3]())
```

Output:

```text
1	2	3
3	3	3
1	2	3
```

The middle loop is the classic bug: three closures, one variable, three copies of its final value. The fix is the third loop: declare a local inside the body, which is fresh on each iteration because the block is entered anew each time.

### Read-only loop variables (5.5 only)

Lua 5.5 makes `for` control variables read-only. Assigning to one is a compile-time error, which rules out a class of bugs where code changed a loop counter and expected the loop to notice (it never did):

```lua
-- Lua 5.5: for-loop control variables are read-only.
for _, src in ipairs{ "for i = 1, 3 do i = i * 2 end",
                      "for k, v in pairs({}) do k = nil end" } do
  local f, err = load(src)
  print(f and "compiles" or err)
end
-- The usual fix: copy into a local you may change.
for i = 1, 3 do
  local step = i
  step = step * 2
  io.write(step, " ")
end
print()
```

Output (Lua 5.5):

```text
[string "for i = 1, 3 do i = i * 2 end"]:1: attempt to assign to const variable 'i'
[string "for k, v in pairs({}) do k = nil end"]:1: attempt to assign to const variable 'k'
2 4 6 
```

Output (Lua 5.4):

```text
compiles
compiles
2 4 6 
```

In 5.4 both chunks compile, and the assignment changes only the copy of the counter that the body sees. When porting code to 5.5, these errors are the most common thing you will fix; copy the variable into a local, as the last loop shows.

## 3.4 `_ENV`: globals are an upvalue

Lua has no global variables in its implementation. The compiler translates every free name `x` into `_ENV.x`, and every chunk is compiled as a vararg function with exactly one upvalue, named `_ENV`. When `load` creates the chunk's closure, it sets that upvalue to the global table unless you pass a different table as the fourth argument:

```lua
-- Globals are fields of _ENV, and _ENV is the first upvalue of every chunk.
local chunk = load("x = 10; return y")
local name, value = debug.getupvalue(chunk, 1)
print(name, value == _ENV)                 -- upvalue 1 is _ENV, the global table

local sandbox = { y = "from the sandbox" }
local chunk2 = load("x = 10; return y", "demo", "t", sandbox)
print(chunk2(), sandbox.x, rawget(_G, "x"))

-- debug.setupvalue can swap the environment of an existing function.
local chunk3 = load("return who")
debug.setupvalue(chunk3, 1, { who = "a second environment" })
print(chunk3())
```

Output:

```text
_ENV	true
from the sandbox	10	nil
a second environment
```

Three consequences follow, and Chapter 11 builds a sandbox on all of them:

1. **`load(src, name, mode, env)` controls what the chunk can see.** The chunk's globals are fields of `env`, and nothing else.
2. **The environment is fixed per closure, not per call.** Functions defined inside the chunk inherit `_ENV` as an upvalue of their own, so they keep the environment after the chunk returns.
3. **`debug.setupvalue(f, 1, t)` swaps the environment of a chunk after the fact**, and `local _ENV = t` inside code changes the environment for the rest of a block. Both are ordinary upvalue and local-variable operations; there is no special mechanism.

Global access is also why locals are faster than globals. Reading a global is `GETTABUP`: fetch the `_ENV` upvalue, then do a hash lookup with a constant string key. Reading a local is a register access, often no instruction at all. Chapter 4 shows both in bytecode.

## 3.5 Rewiring upvalues

The debug library can also make one closure's upvalue refer to another closure's `UpVal`, which is how tools such as hot-reloaders (Chapter 10) transplant state from an old function into a new one:

```lua
-- debug.upvaluejoin makes one closure's upvalue refer to another's.
local function make(v) return function() return v end end
local a, b = make("A"), make("B")
print(a(), b())
debug.upvaluejoin(b, 1, a, 1)   -- b's upvalue 1 now is a's upvalue 1
print(a(), b())
```

Output:

```text
A	B
A	A
```

After `upvaluejoin`, `b` reads `a`'s variable. Use this sparingly: it breaks the reasoning that a closure's upvalues come from its lexical scope, and it is part of the debug library, which sandboxes must not expose.

## 3.6 Varargs

A vararg function receives its extra arguments in a special area just below its stack frame, not in a table. Expressions that use `...` copy values from that area onto the stack. Three common ways to loop over them have very different costs:

```lua
-- Three ways to walk the arguments of a variadic function.
local function count_select(...)
  local s = 0
  for i = 1, select("#", ...) do s = s + (select(i, ...)) end   -- O(n^2) overall
  return s
end
local function count_pack(...)
  local t = table.pack(...)                                      -- one table
  local s = 0
  for i = 1, t.n do s = s + t[i] end
  return s
end
local function count_ipairs(...)
  local s = 0
  for _, v in ipairs({...}) do s = s + v end                     -- stops at a nil!
  return s
end
local args = {}
for i = 1, 200 do args[i] = i end
local function best(f)
  local b = math.huge
  for _ = 1, 5 do
    local t0 = os.clock()
    for _ = 1, 2000 do f(table.unpack(args)) end
    b = math.min(b, os.clock() - t0)
  end
  return b * 1000
end
print(string.format("select loop   %6.1f ms", best(count_select)))
print(string.format("table.pack    %6.1f ms", best(count_pack)))
print(string.format("{...} ipairs  %6.1f ms", best(count_ipairs)))
-- With a nil among the arguments, only the count from select or table.pack is right.
local seen = 0
for _ in ipairs({1, nil, 3}) do seen = seen + 1 end
print("table.pack n =", table.pack(1, nil, 3).n, "  ipairs saw", seen)
```

Output (Lua 5.5):

```text
select loop     31.3 ms
table.pack       5.0 ms
{...} ipairs     9.8 ms
table.pack n =	3	  ipairs saw	1
```

- `select(i, ...)` pushes all arguments from `i` onwards on every call, so a loop over *n* arguments copies O(*n*²) values. It is fine for three arguments and terrible for two hundred.
- `table.pack(...)` copies once into a table and records the count in `n`, which survives nils.
- `{...}` also copies once, but `#` and `ipairs` stop at the first nil, as the last line shows.

### Named vararg tables (5.5 only)

Lua 5.5 lets you name the extra arguments as a table: `function f(a, ...args)`. Inside the function `args` is a read-only local holding a table with the arguments at 1, 2, ... and their count in `n`, exactly like `table.pack(...)`:

```lua
-- Lua 5.5 named vararg tables: '...name' gives the extra arguments a name.
local function describe(label, ...args)
  local parts = {}
  for i = 1, args.n do parts[i] = tostring(args[i]) end
  return string.format("%s: %d args [%s]", label, args.n, table.concat(parts, ", "))
end
print(describe("three", 1, nil, 3))
print(describe("none"))
```

Output:

```text
three: 3 args [1, nil, 3]
none: 0 args []
```

The name costs nothing when you use it only in simple ways. The manual specifies that if the vararg table is named, is not captured by a nested function, and is used only as the base of `args[exp]` and `args.name` expressions, Lua creates no table at all and compiles those accesses into direct reads of the vararg area. Pass `args` to another function or capture it in a closure, and a real table is built.

## 3.7 Calls, returns and tail calls

Each Lua-to-Lua call pushes a `CallInfo` record and gives the callee a window of registers on the shared stack. The callee's arguments are already in place, because the caller computed them into the registers that become the callee's parameters, so a call copies nothing. Returning copies results down to where the caller wants them.

A call written as `return f(args)` is a **proper tail call**: the callee reuses the caller's `CallInfo` and stack frame. Tail calls do not grow the stack, so a tail-recursive loop can run forever, while ordinary recursion is limited by the stack size limit (`LUAI_MAXSTACK`, one million slots by default):

```lua
-- Proper tail calls do not grow the stack.
local function loop(n) if n == 0 then return "done" end return loop(n - 1) end
print(loop(10000000))

-- A non-tail call does, and eventually overflows.
local function deep(n) if n == 0 then return 0 end return 1 + deep(n - 1) end
local ok, err = pcall(deep, 10000000)
print(ok, (err:gsub("^.-:%d+: ", "")))
```

Output:

```text
done
false	stack overflow
```

Tail calls have one cost for debugging: the frames they replaced are gone, and a traceback shows `(...tail calls...)` where they were.

Calls into C (`print`, `string.format`, functions from C modules) go through a different path: Lua checks the C stack depth against `LUAI_MAXCCALLS` (200), sets up a frame and calls the C function, which talks to the stack through the C API. C calls cost more than Lua calls for very small functions, which is why `table.insert` lost to a plain assignment in Chapter 2.

## 3.8 Function identity and caching

Two closures with any detectable difference are always different. For closures created at different times with no detectable difference, the manual says they may or may not compare equal, depending on internal caching details, so code must not rely on either behaviour. Never use a freshly created closure as a table key and expect to find it again with another freshly created one, and never compare callbacks by creating them twice. Store the closure once and use that reference.

## 3.9 Common mistakes

- **Creating closures in hot loops.** Each one is an allocation. Hoist callbacks that do not depend on loop variables.
- **Capturing a variable declared outside a loop** and expecting each closure to see a different value. Declare a local inside the loop body.
- **Assigning to a `for` control variable.** It never affected the loop, and in 5.5 it does not compile.
- **Looping with `select(i, ...)`** over many arguments. Use `table.pack` or, in 5.5, a named vararg table.
- **Using `#{...}`** to count arguments that may include nil. Use `select("#", ...)` or `.n`.
- **Relying on `tostring(f)` or `==` to recognise "the same" callback** created in two places.

## 3.10 Summary

A function value is a closure: a shared prototype (bytecode, constants, nested prototypes) plus an array of pointers to `UpVal` objects. An upvalue is open while its variable is on the stack and closed, holding the value itself, after the variable goes out of scope; closures that capture the same variable share one `UpVal`. Loops create a fresh control variable per iteration, read-only in 5.5. Globals are fields of `_ENV`, every chunk's first upvalue, which is how `load` gives a chunk its environment. Varargs live outside the frame; 5.5 named vararg tables give them a name at no cost when used simply. Tail calls reuse their frame.

## Exercises

1. Write `share_count(fs)` that takes a list of closures and returns how many distinct `UpVal` objects they hold in total, using `debug.getinfo(f, "u").nups` and `debug.upvalueid`.
2. Write a function `memoize(f)` that returns a cached version of a one-argument function. Then show, with `debug.upvalueid`, which upvalues the cached version shares with `memoize`'s other locals.
3. Explain the output of this program, then predict what it prints in Lua 5.5:
   `local t = {} for i = 1, 2 do local function f() return i end t[i] = f end print(t[1](), t[2]())`
4. Write `with_env(f, env)` that returns a copy of a function `f` (loaded from source) whose global accesses go to `env`. Hint: you need the source, `load`, and its fourth argument; explain why you cannot do this for an arbitrary closure without the debug library.
5. Write a vararg function `sum(...)` three ways (`select`, `table.pack`, and a 5.5 named vararg table) and measure them with 10, 100 and 1000 arguments.
