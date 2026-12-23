# Chapter 8: The LuaJIT FFI


LuaJIT's **foreign function interface** lets Lua code declare C types and functions in plain C syntax and then use them directly: call C library functions, allocate C structs and arrays, and pass them to C, with no binding code at all. Under the JIT, FFI operations compile to the same machine code a C compiler would produce. The FFI is the main reason many projects choose LuaJIT, and the main reason its users must be careful: it removes every safety net between Lua and raw memory.

Everything in this chapter is LuaJIT-only. Section 8.9 discusses what to do on Lua 5.5.

## 8.1 Declaring and calling C functions

`ffi.cdef` parses C declarations. `ffi.C` is a namespace for the functions of the C library the process already has loaded. Calling a declared function converts Lua values to C types on the way in and C values back on the way out:

```lua
-- Declare C functions, then call them as if they were Lua functions.
local ffi = require("ffi")
ffi.cdef[[
  size_t strlen(const char *s);
  int snprintf(char *buf, size_t size, const char *fmt, ...);
  double sqrt(double x);
]]
print(ffi.C.strlen("hello, FFI"))                      -- a size_t comes back as cdata
local buf = ffi.new("char[64]")                        -- a zero-filled C array
-- Lua numbers pass to C varargs as doubles, so %d needs an explicit int:
local n = ffi.C.snprintf(buf, 64, "%s has %d bytes", "buf", ffi.new("int", ffi.sizeof(buf)))
print(n, ffi.string(buf))                              -- copy C chars into a Lua string
print(ffi.C.sqrt(2))
```

Output:

```text
10ULL
16	buf has 64 bytes
1.4142135623731
```

Three conversions in that listing deserve attention, because they cause most beginners' bugs:

1. **`strlen` returned `10ULL`.** C integer types wider than 32 bits come back as **cdata** objects (here a `size_t`, printed with the `ULL` suffix), not Lua numbers, so that no precision is lost. Use `tonumber(x)` when you want a Lua number.
2. **Variadic arguments follow C's default promotions.** A Lua number passed to the `...` of `snprintf` arrives as a `double`. The format `%d` expects an `int`, so the listing wraps the value in `ffi.new("int", ...)`. Without it, the output read `buf has 0 bytes`, silently wrong. When a C function is variadic, convert every argument to the exact type its format expects.
3. **`ffi.string(buf)`** copies bytes from C memory into a new Lua string, stopping at the first zero byte unless you pass a length.

## 8.2 Structs and arrays

`ffi.new(ctype, ...)` allocates C data inside the Lua heap, zero-filled unless you give initialisers. The `[?]` syntax declares a variable-length array whose length is the first argument. Indexing is **zero-based**, as in C, and field access uses the field names from the declaration:

```lua
-- C structs and arrays: compact, typed, and fast under the JIT.
local ffi = require("ffi")
ffi.cdef[[ typedef struct { double x, y, vx, vy; } particle; ]]
local N = 1000000
local function mb(before) collectgarbage(); return (collectgarbage("count") - before) / 1024 end

collectgarbage()
local base = collectgarbage("count")
local ps = ffi.new("particle[?]", N)       -- one block: N * 32 bytes, zero-filled
for i = 0, N - 1 do                        -- C arrays are 0-based
  ps[i].vx, ps[i].vy = 1.0, 0.5
end
local ffi_mb = mb(base)

base = collectgarbage("count")
local ts = {}                              -- the same data as Lua tables
for i = 1, N do ts[i] = { x = 0.0, y = 0.0, vx = 1.0, vy = 0.5 } end
local tables_mb = mb(base)

local function step_ffi(dt)
  for i = 0, N - 1 do
    local p = ps[i]
    p.x = p.x + p.vx * dt
    p.y = p.y + p.vy * dt
  end
end
local function step_tables(dt)
  for i = 1, N do
    local p = ts[i]
    p.x = p.x + p.vx * dt
    p.y = p.y + p.vy * dt
  end
end
local function time(f)
  local t0 = os.clock()
  for _ = 1, 20 do f(0.016) end
  return (os.clock() - t0) / 20 * 1000
end
print(string.format("tables: %6.2f ms per step, %5.1f MB", time(step_tables), tables_mb))
print(string.format("ffi:    %6.2f ms per step, %5.1f MB", time(step_ffi), ffi_mb))
print(ps[N - 1].x, ts[N].x)
```

Output:

```text
tables:  21.31 ms per step, 160.6 MB
ffi:      2.46 ms per step,  30.5 MB
0.32	0.32
```

The FFI array is about a fifth of the size of the equivalent Lua tables, because each particle is 32 bytes of raw doubles with no table header, no hash nodes and no type tags. Under the JIT, the update loop over it ran about eight times faster: every field access compiles to a single load or store at a fixed offset, with no type guard, since the FFI type already says every field is a double.

FFI memory from `ffi.new` is owned by the garbage collector (it counts in `collectgarbage("count")`, as the memory figure shows) and is freed when the cdata object becomes unreachable.

## 8.3 Metatypes: C structs with methods

`ffi.metatype(ctype, mt)` attaches a metatable to a C type, giving every instance methods and operators. The return value is a constructor for the type. This is how you write fast value types, such as vectors, colours and rectangles, in LuaJIT:

```lua
-- ffi.metatype: give a C struct methods and operators.
local ffi = require("ffi")
ffi.cdef[[ typedef struct { double x, y; } vec2; ]]

local vec2
local mt = {
  __add = function(a, b) return vec2(a.x + b.x, a.y + b.y) end,
  __mul = function(a, s) return vec2(a.x * s, a.y * s) end,
  __eq  = function(a, b) return a.x == b.x and a.y == b.y end,
  __tostring = function(v) return string.format("vec2(%g, %g)", v.x, v.y) end,
  __index = {
    length = function(v) return math.sqrt(v.x * v.x + v.y * v.y) end,
    normalized = function(v) local l = v:length(); return vec2(v.x / l, v.y / l) end,
  },
}
vec2 = ffi.metatype("vec2", mt)            -- the returned ctype is also a constructor

local a, b = vec2(3, 4), vec2(1, 1)
print(a + b, a * 2, a:length(), tostring(a:normalized()))
print(a == vec2(3, 4), ffi.istype(vec2, a), type(a))

-- Under the JIT, temporary vec2 values in a loop are usually sunk: never allocated.
local acc = vec2(0, 0)
for i = 1, 1e6 do acc = acc + vec2(1, 2) * 0.5 end
print(acc)
```

Output:

```text
vec2(4, 5)	vec2(6, 8)	5	vec2(0.6, 0.8)
true	true	cdata
vec2(500000, 1e+06)
```

Two points. First, a metatype is permanent: it cannot be changed after it is set, and its `__index` table should be complete when you call `metatype`. Second, the final loop creates two million temporary `vec2` values, yet under the JIT almost none of them are allocated: **allocation sinking** (Chapter 7) proves the temporaries never escape the loop and keeps their fields in registers. Writing `acc = acc + v * 0.5` with metatypes is idiomatic in LuaJIT and costs little more than the hand-expanded arithmetic.

## 8.4 Pointers and ownership

The FFI gives you C pointers, and with them C's ownership problems:

```lua
-- Who owns the memory? ffi.new memory is owned by the GC; malloc'd memory is not.
local ffi = require("ffi")
ffi.cdef[[ void *malloc(size_t n); void free(void *p); ]]

-- 1. Memory from ffi.new lives as long as the cdata object is referenced.
local arr = ffi.new("int[4]", 1, 2, 3, 4)
local p = arr + 1                          -- a pointer into arr: does NOT keep arr alive
print(p[0], p[2])                          -- fine while 'arr' is still referenced

-- 2. malloc'd memory: attach a finalizer with ffi.gc, or you leak it.
local freed = 0
local function cbuffer(n)
  local raw = ffi.cast("double *", ffi.C.malloc(n * ffi.sizeof("double")))
  return ffi.gc(raw, function(q) freed = freed + 1; ffi.C.free(q) end)
end
do
  for _ = 1, 3 do local b = cbuffer(1000); b[0] = 1 end
end
collectgarbage(); collectgarbage()
print("buffers freed by the collector:", freed)

-- 3. Releasing early: remove the finalizer, then free by hand.
local b = cbuffer(10)
ffi.C.free(ffi.gc(b, nil))
print("freed explicitly; finalizer cleared, so no double free")
```

Output:

```text
2	4
buffers freed by the collector:	3
freed explicitly; finalizer cleared, so no double free
```

The rules:

1. **A pointer does not keep its target alive.** `p = arr + 1` is a pointer into `arr`'s memory; if `arr` becomes unreachable and is collected, `p` dangles. Keep the owning cdata in a variable (or a table field) for as long as any pointer into it is in use. The classic bug is `local p = ffi.new("int[10]") + 0` or passing `ffi.new(...)` directly to a C function that stores the pointer: the temporary is collectable as soon as the expression finishes.
2. **Memory that C allocates is not collected.** Attach a finalizer with `ffi.gc(ptr, finalizer)`, which runs when the cdata is collected.
3. **To release early, detach the finalizer first** with `ffi.gc(ptr, nil)`, then free. Otherwise the finalizer frees it again later.
4. **C code that keeps a pointer must be told when Lua is done.** If a C library stores a pointer to FFI memory (a callback context, a buffer it will fill later), anchor the Lua object somewhere reachable, such as a table keyed by the C handle, until the library releases it.

## 8.5 Loading your own libraries

`ffi.load(name)` loads a shared library and returns a namespace for its functions. Here is a small geometry library in C:

```c
/* geom.c: a tiny C library to call through the FFI. */
#include <math.h>
#include <stddef.h>

typedef struct { double x, y; } point;

/* Total length of a polyline of n points. */
double polyline_length(const point *pts, size_t n) {
  double total = 0.0;
  for (size_t i = 1; i < n; i++) {
    double dx = pts[i].x - pts[i - 1].x, dy = pts[i].y - pts[i - 1].y;
    total += sqrt(dx * dx + dy * dy);
  }
  return total;
}

/* Fill 'out' with n points on a circle; returns how many were written. */
size_t circle(point *out, size_t n, double r) {
  for (size_t i = 0; i < n; i++) {
    double a = 2.0 * 3.141592653589793 * (double)i / (double)(n - 1);
    out[i].x = r * cos(a);
    out[i].y = r * sin(a);
  }
  return n;
}
```

```lua
-- Load our own shared library and call it with FFI arrays.
local ffi = require("ffi")
ffi.cdef[[
  typedef struct { double x, y; } point;
  double polyline_length(const point *pts, size_t n);
  size_t circle(point *out, size_t n, double r);
]]
local geom = ffi.load("./libgeom.so")       -- a library namespace, like ffi.C

local n = 100001
local pts = ffi.new("point[?]", n)
geom.circle(pts, n, 1.0)
print(string.format("circumference ~ %.6f (2*pi = %.6f)", geom.polyline_length(pts, n), 2 * math.pi))
```

```text
$ gcc -O2 -shared -fPIC -o libgeom.so geom.c -lm && luajit use_geom.lua
circumference ~ 6.283185 (2*pi = 6.283185)
```

There is no binding code: the `cdef` declarations are the binding, and they must match the C header exactly. A mismatch (a field in the wrong order, `int` where the library uses `long`) is not detected; it corrupts memory or returns garbage. For real libraries, copy declarations from the library's header, keep them in one module, and test them.

The C function ran over 100,001 points without crossing back into Lua, which is the efficient way to use C from the FFI: hand C a whole array, not one element at a time.

## 8.6 Callbacks

C functions that take function pointers (sort comparators, event handlers) can be given Lua functions by casting them to a function-pointer type:

```lua
-- Passing a Lua function to C as a callback: qsort with a Lua comparator.
local ffi = require("ffi")
ffi.cdef[[
  typedef int (*cmp_fn)(const void *, const void *);
  void qsort(void *base, size_t n, size_t size, cmp_fn cmp);
]]
local N = 10
local a = ffi.new("int[?]", N)
for i = 0, N - 1 do a[i] = (i * 7) % N end

local cb = ffi.cast("cmp_fn", function(pa, pb)
  local x = ffi.cast("const int *", pa)[0]
  local y = ffi.cast("const int *", pb)[0]
  return x < y and -1 or (x > y and 1 or 0)
end)
ffi.C.qsort(a, N, ffi.sizeof("int"), cb)
cb:free()                                  -- callbacks are a limited resource: free them

local out = {}
for i = 0, N - 1 do out[#out + 1] = a[i] end
print(table.concat(out, " "))
```

Output:

```text
0 1 2 3 4 5 6 7 8 9
```

Callbacks work, but they are the slow, fragile corner of the FFI:

- Each call from C into Lua through a callback is much slower than a Lua-to-C call, and a C function that calls back per element (such as `qsort`) is often slower than doing the work in Lua.
- The number of callback slots is limited, and each `ffi.cast` to a function pointer uses one until `cb:free()` releases it. Create callbacks once and reuse them; never cast inside a loop.
- A callback must not be called after it is freed, and must not raise an error that unwinds through C frames that are not prepared for it.

Where you can, restructure so that C returns data and Lua acts on it, instead of C calling Lua.

## 8.7 Integers, bit operations and other gotchas

LuaJIT's numbers are doubles, so the FFI is also how you get exact 64-bit integers:

```lua
-- Exact 64-bit integers in LuaJIT come from the FFI.
local ffi = require("ffi")
local big = 2^53
print(big + 1 == big)                       -- doubles cannot tell them apart
local x = 9007199254740992LL                -- an int64_t cdata literal
print(x + 1, x + 1 == x)
local u = 0xffffffffffffffffULL             -- uint64_t
print(u, u + 1)                             -- wraps around like C
print(tonumber(x), tostring(x))             -- convert back when you need a Lua number
print(bit.band(0xff00, 0x0ff0), bit.lshift(1, 40))  -- 'bit' works on 32-bit values
```

Output:

```text
true
9007199254740993LL	false
18446744073709551615ULL	0ULL
9.007199254741e+15	9007199254740992LL
3840	256
```

- Literals with an `LL` or `ULL` suffix are `int64_t` and `uint64_t` cdata. Arithmetic on them is exact 64-bit integer arithmetic with C wraparound.
- `tonumber` converts back to a Lua number, losing precision above 2^53. `tostring` keeps the exact value, with its suffix.
- The `bit` library operates on **32-bit** integers: `bit.lshift(1, 40)` is `256`, because the shift count is taken modulo 32. For 64-bit bit operations, pass 64-bit cdata (`bit.lshift(1LL, 40)`).
- Comparing cdata with `==` compares values for numbers, but pointers compare by address, and a cdata number never equals a table key holding the same Lua number. Do not use 64-bit cdata as table keys; convert with `tonumber` or `tostring` first.

## 8.8 FFI or C API?

| Question | FFI | Lua C API (Chapter 9) |
| --- | --- | --- |
| Works on | LuaJIT only | every Lua, including LuaJIT |
| Binding code | none: C declarations in Lua | a C function per binding, compiled per platform |
| Speed of calls into C | compiled inline by the JIT | a full C call through the API each time |
| Safety | none: any mistake can crash the process | the API checks types and stack usage |
| Data layout | real C structs, shareable with C | Lua tables or userdata |
| Suitable for untrusted code | never | yes, through a curated API |

Use the FFI on LuaJIT for performance-critical bindings and data, where you control all the code that uses it. Use the C API when the code must run on standard Lua, when the binding must enforce its own invariants (argument checking, lifetime tracking), or when untrusted scripts will call it.

## 8.9 On Lua 5.5

Standard Lua has no FFI, and its design (a portable C interpreter with no code generator) makes an equally fast one impossible. Third-party modules such as cffi-lua implement much of the LuaJIT FFI's API on standard Lua through libffi, which helps when porting code, but calls cost about as much as ordinary C API calls and there is no JIT to compile field accesses. On 5.5, write C modules with the C API for bindings, and use Lua tables or userdata (or parallel arrays, Chapter 2) for bulk data.

## 8.10 Security

The FFI can read and write any address in the process, call any function in any loaded library and load new libraries. **Code that can reach `require("ffi")` can do anything the host process can do.** In a sandbox (Chapter 11), remove `ffi` from `package.preload` and `package.loaded`, block `require` from finding it, and never pass cdata objects into untrusted code: a cdata pointer is a capability to write memory.

## 8.11 Common mistakes

- **Passing Lua numbers to C varargs** expecting integer formats. Convert explicitly.
- **Letting the owner of FFI memory be collected** while a pointer into it is still used.
- **Forgetting `ffi.gc` on malloc'd memory**, or freeing without detaching the finalizer.
- **Declarations that do not match the library's header.** No error, just corruption.
- **Creating callbacks in loops.** Slots run out; create once and reuse.
- **Using 64-bit cdata as table keys.** They are objects, not numbers.
- **Exposing the FFI to untrusted code.**

## 8.12 Summary

The LuaJIT FFI declares C types and functions with `ffi.cdef` and uses them directly from Lua: C library functions through `ffi.C`, other libraries through `ffi.load`, structs and arrays through `ffi.new`, methods and operators through `ffi.metatype`. Under the JIT, FFI data access compiles to plain loads and stores, which made a particle update eight times faster and five times smaller than tables. In exchange, you take on C's responsibilities: exact declarations, explicit conversions for varargs, pointer lifetimes, `ffi.gc` for C-allocated memory and care with callbacks. The FFI is LuaJIT-only and must never be reachable from untrusted code.

## Exercises

1. Declare `gettimeofday` (or `clock_gettime`) with the FFI and write `now()` returning wall-clock seconds as a Lua number with microsecond resolution.
2. Rewrite the Chapter 6 nearest-neighbour tick using an FFI array of `struct { double x, y; int hp, id; }`. Compare its speed under LuaJIT with the table version, and its memory.
3. Build a `ring_buffer(ctype, capacity)` factory that returns an object backed by an FFI array, with `push`, `pop` and `#` (via a metatype). Make it work for `double` and for a struct type.
4. Add a function `void scale(point *pts, size_t n, double k)` to `geom.c`, call it from Lua, and measure calling it once on 100,000 points against calling a one-point version 100,000 times.
5. Write a small module that wraps `malloc`/`free` buffers with `ffi.gc`, plus an explicit `release()` method that frees early and is safe to call twice.
