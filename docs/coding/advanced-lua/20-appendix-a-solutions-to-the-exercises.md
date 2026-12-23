# Appendix A: Solutions to the Exercises


Every solution that is code was run for this book on Lua 5.5 and 5.4 (and on LuaJIT or 5.1 where the exercise concerns them); outputs are shown as produced, and timings will differ on your machine. Where an exercise asks for a design rather than a program, or the program would need a C host beyond the chapter's own, the solution is given as an outline and labelled **Not run**.

## Chapter 1

```lua
-- Solutions to Chapter 1's exercises.
-- 1.1  variant(v)
local function variant(v)
  local t = type(v)
  if t == "number" then return math.type(v) end
  if t == "function" then
    return debug.getinfo(v, "S").what == "C" and "C function" or "Lua function"
  end
  if t == "string" then return #v <= 40 and "short string" or "long string" end
  return t
end
for _, v in ipairs({ 1, 1.0, print, variant, {}, "x", ("y"):rep(41), true,
                     coroutine.create(print) }) do
  io.write(variant(v), "  ")
end
print()

-- 1.2  how many entries?
local t = {}; t[1] = 1; t[1.0] = 2; t["1"] = 3; t[2^0] = 4
local n = 0; for _ in pairs(t) do n = n + 1 end
print("entries:", n, "t[1] =", t[1], "t['1'] =", t["1"])

-- 1.3  record or array for a 2D point?
local function cost(make, count)
  count = count or 10000
  local keep = {}
  collectgarbage(); collectgarbage("stop")
  local before = collectgarbage("count")
  for i = 1, count do keep[i] = make(i) end
  local after = collectgarbage("count")
  collectgarbage("restart")
  return (after - before) * 1024 / count
end
local base = cost(function() return true end)
print(("record {x=,y=}: %.0f bytes, array {a,b}: %.0f bytes"):format(
  cost(function() return { x = 1.5, y = 2.5 } end) - base,
  cost(function() return { 1.5, 2.5 } end) - base))

-- 1.4  creating short and long strings
local function time_strings(len)
  local pad = ("x"):rep(len - 8)
  local t0 = os.clock()
  for i = 1, 1e6 do local s = pad .. string.format("%08d", i) end
  return os.clock() - t0
end
local s8, s50 = time_strings(8), time_strings(50)
print(("8-byte strings: %.2f s, 50-byte strings: %.2f s, ratio %.1f"):format(s8, s50, s50 / s8))

-- 1.5  identity of short and long strings
local short_lit, long_lit = "hello", ("hello"):rep(10)
print("short same object:", ("%p"):format(short_lit) == ("%p"):format(string.format("%s", "hello")))
print("long same object: ", ("%p"):format(long_lit) == ("%p"):format(string.format("%s", ("hello"):rep(10))))
```

Output (Lua 5.5):

```text
integer  float  C function  Lua function  table  short string  long string  boolean  thread  
entries:	2	t[1] =	4	t['1'] =	3
record {x=,y=}: 96 bytes, array {a,b}: 70 bytes
8-byte strings: 0.14 s, 50-byte strings: 0.20 s, ratio 1.4
short same object:	true
long same object: 	false
```

Output (Lua 5.4):

```text
integer  float  C function  Lua function  table  short string  long string  boolean  thread  
entries:	2	t[1] =	4	t['1'] =	3
record {x=,y=}: 104 bytes, array {a,b}: 88 bytes
8-byte strings: 0.14 s, 50-byte strings: 0.16 s, ratio 1.2
short same object:	true
long same object: 	false
```

1. `variant` combines `type`, `math.type` (integer or float), `debug.getinfo(f, "S").what` (C or Lua function) and the 40-byte rule for short strings.
2. Two entries. `t[1] = 1` creates key 1; `t[1.0] = 2` uses the *same* key, because a float with an integral value is normalised to the integer key; `t["1"] = 3` adds a string key; `t[2^0] = 4` again writes key 1 (`2^0` is the float `1.0`). So `t[1]` is 4 and `t["1"]` is 3.
3. The array `{1.5, 2.5}` is smaller than the record on both versions (70 against 96 bytes on 5.5, 88 against 104 on 5.4), because it needs no hash nodes and no key strings. For a million points, parallel arrays of x and y beat both (Section 2.6); if each point must be a table, the array form saves about a quarter of the memory, at the price of `p[1]` instead of `p.x`.
4. Building 50-byte strings costs a little more than 8-byte ones here. Short strings (40 bytes or fewer) are hashed and looked up in the string table on creation, so equal ones become one object; long strings skip interning but copy and allocate more bytes. Most of the time in this loop is `string.format`, which is why the difference is small; the lesson is that interning is cheap, not free, and that long strings compared for equality cost a length check and a memory comparison.
5. `%p` prints the address of the string object: the two short strings are one object (interned), while the long ones are two.

## Chapter 2

```lua
-- Solutions to Chapter 2's exercises.
-- 2.1  the hash part growing one field at a time. Record into a preallocated
-- array first and format afterwards, so the measurement allocates nothing.
local names, counts = {}, {}
for i = 1, 40 do names[i] = "field" .. i; counts[i] = 0.0 end
collectgarbage(); collectgarbage("stop")
local t = {}
local start = collectgarbage("count")
for i = 1, 40 do t[names[i]] = i; counts[i] = collectgarbage("count") end
collectgarbage("restart")
local jumps, last = {}, start
for i = 1, 40 do
  if counts[i] ~= last then jumps[#jumps + 1] = ("%d:+%d"):format(i, (counts[i] - last) * 1024) end
  last = counts[i]
end
print("jumps (field count:+bytes): " .. table.concat(jumps, " "))

-- 2.2  layout(t): integer keys that would sit in the array part
local function layout(tbl)
  local count = {}                                    -- count[b]: keys in (2^(b-1), 2^b]
  for k in pairs(tbl) do
    if math.type(k) == "integer" and k > 0 then
      local b = 0
      while (1 << b) < k do b = b + 1 end
      count[b] = (count[b] or 0) + 1
    end
  end
  local size, total, best = 1, 0, 0
  for b = 0, 62 do
    total = total + (count[b] or 0)
    if total > size // 2 then best = size end         -- more than half full
    if size >= (1 << 30) then break end
    size = size * 2
  end
  local inarray = 0
  for k in pairs(tbl) do
    if math.type(k) == "integer" and k >= 1 and k <= best then inarray = inarray + 1 end
  end
  return best, inarray
end
local powers = {}; for b = 0, 10 do powers[1 << b] = true end
local hundred = {}; for i = 1, 100 do hundred[i] = true end; hundred[1000] = true
print(("layout {1,2,3}:       size %d, keys in array %d"):format(layout({ 1, 2, 3 })))
print(("layout powers of 2:   size %d, keys in array %d"):format(layout(powers)))
print(("layout 1..100 + 1000: size %d, keys in array %d"):format(layout(hundred)))

-- 2.4  compact(t, n) in place, O(n)
local function compact(a, n)
  local j = 0
  for i = 1, n do
    if a[i] ~= nil then j = j + 1; a[j] = a[i] end
  end
  for i = j + 1, n do a[i] = nil end
  return j
end
local arr = { 1, nil, 3, nil, nil, 6, 7 }
local m = compact(arr, 7)
print("compact:", m, table.concat(arr, ",", 1, m))

-- 2.5  copying keys while iterating: collect first, then insert
local src = { a = 1, b = 2, c = 3 }
local add = {}
for k, v in pairs(src) do add[k .. "_copy"] = v end   -- never add keys to src here
for k, v in pairs(add) do src[k] = v end
local keys = {}; for k in pairs(src) do keys[#keys + 1] = k end; table.sort(keys)
print("after copy:", table.concat(keys, " "))
```

Output (Lua 5.5):

```text
jumps (field count:+bytes): 1:+24 2:+24 3:+48 5:+104 9:+192 17:+384 33:+768
layout {1,2,3}:       size 4, keys in array 3
layout powers of 2:   size 4, keys in array 3
layout 1..100 + 1000: size 128, keys in array 100
compact:	4	1,3,6,7
after copy:	a a_copy b b_copy c c_copy
```

Output (Lua 5.4):

```text
jumps (field count:+bytes): 1:+24 2:+24 3:+48 5:+96 9:+192 17:+384 33:+768
layout {1,2,3}:       size 4, keys in array 3
layout powers of 2:   size 4, keys in array 3
layout 1..100 + 1000: size 128, keys in array 100
compact:	4	1,3,6,7
after copy:	a a_copy b b_copy c c_copy
```

1. Memory jumps when the 1st, 2nd, 3rd, 5th, 9th, 17th and 33rd fields are added: the hash part doubles each time it is full (1, 2, 4, 8, 16, 32 nodes), and each jump is the new node array (24 bytes per node, so 192 bytes at 8 nodes and 768 at 32). Recording into a preallocated array and formatting afterwards keeps the measurement from measuring itself.
2. `layout` counts the integer keys in each power-of-two slice and picks the largest size that is more than half full. `{1, 2, 3}` fits an array of 4; of the powers of two, only 1, 2 and 4 make it into the array (size 4), and the rest go to the hash; keys 1 to 100 fill an array of 128, and key 1000 goes to the hash.
3. Parallel arrays (solution below) use far less memory than one table per particle and update almost twice as fast, because each update touches five dense arrays instead of chasing 200,000 tables. Lua 5.5's compact arrays make the gap larger still (11.3 MB against 20 MB on 5.4).

```lua
-- Solution 2.3: particles as records versus parallel arrays.
local N = 200000
local function mem(f) collectgarbage(); collectgarbage()
  local before = collectgarbage("count"); local keep = f()
  collectgarbage(); collectgarbage()
  return (collectgarbage("count") - before) / 1024, keep end

-- Records: one table per particle; dead particles swapped out.
local Rec = {}
function Rec.new() return { n = 0 } end
function Rec.add(ps, x, y, vx, vy, life)
  ps.n = ps.n + 1; ps[ps.n] = { x = x, y = y, vx = vx, vy = vy, life = life } end
function Rec.update(ps, dt)
  local i = 1
  while i <= ps.n do
    local p = ps[i]
    p.x, p.y, p.life = p.x + p.vx * dt, p.y + p.vy * dt, p.life - dt
    if p.life <= 0 then ps[i] = ps[ps.n]; ps[ps.n] = nil; ps.n = ps.n - 1
    else i = i + 1 end
  end
end

-- Parallel arrays: one array per field.
local Par = {}
function Par.new() return { n = 0, x = {}, y = {}, vx = {}, vy = {}, life = {} } end
function Par.add(ps, x, y, vx, vy, life)
  local n = ps.n + 1; ps.n = n
  ps.x[n], ps.y[n], ps.vx[n], ps.vy[n], ps.life[n] = x, y, vx, vy, life end
function Par.update(ps, dt)
  local x, y, vx, vy, life = ps.x, ps.y, ps.vx, ps.vy, ps.life
  local i, n = 1, ps.n
  while i <= n do
    x[i], y[i], life[i] = x[i] + vx[i] * dt, y[i] + vy[i] * dt, life[i] - dt
    if life[i] <= 0 then                           -- swap the last particle in
      x[i], y[i], vx[i], vy[i], life[i] = x[n], y[n], vx[n], vy[n], life[n]
      x[n], y[n], vx[n], vy[n], life[n] = nil, nil, nil, nil, nil
      n = n - 1
    else i = i + 1 end
  end
  ps.n = n
end

for _, impl in ipairs({ { "records", Rec }, { "parallel arrays", Par } }) do
  local M = impl[2]
  local mb, ps = mem(function()
    local ps = M.new()
    for i = 1, N do M.add(ps, i, i, 1.5, -0.5, (i % 100) / 500 + 0.001) end
    return ps end)
  local t0 = os.clock()
  for _ = 1, 10 do M.update(ps, 0.016) end
  print(("%-16s %6.1f MB  10 updates %.3f s  alive %d"):format(impl[1], mb, os.clock() - t0, ps.n))
end
```

Output (Lua 5.5):

```text
records            49.6 MB  10 updates 0.093 s  alive 40000
parallel arrays    11.3 MB  10 updates 0.054 s  alive 40000
```

Output (Lua 5.4):

```text
records            51.3 MB  10 updates 0.095 s  alive 40000
parallel arrays    20.0 MB  10 updates 0.053 s  alive 40000
```

4. `compact` moves each non-nil element down to the next free slot and clears the tail, in one pass.
5. Assigning `nil` to an existing field during traversal is explicitly allowed by `next`; adding a new key may trigger a rehash, after which `next` can skip or repeat keys (the manual calls the behaviour undefined). The correct version collects the new pairs in a separate table and inserts them after the loop.

## Chapter 3

```lua
-- Solutions to Chapter 3's exercises (5.4 and 5.5; 3.5 needs 5.5 for one variant).
-- 3.1  share_count(fs): distinct UpVal objects across closures
local function share_count(fs)
  local seen, n = {}, 0
  for _, f in ipairs(fs) do
    for i = 1, debug.getinfo(f, "u").nups do
      local id = debug.upvalueid(f, i)
      if not seen[id] then seen[id] = true; n = n + 1 end
    end
  end
  return n
end
local function counter()
  local count = 0
  return function() count = count + 1 end, function() return count end
end
local inc, get = counter()
local inc2 = counter()
print("3.1 distinct upvalues:", share_count({ inc, get }), share_count({ inc, get, inc2 }))

-- 3.2  memoize, and which upvalues the cached version holds
local function memoize(f)
  local cache = {}
  local hits = 0
  local function cached(x)
    local r = cache[x]
    if r == nil then r = f(x); cache[x] = r else hits = hits + 1 end
    return r
  end
  local function stats() return hits end
  return cached, stats
end
local sq, stats = memoize(function(x) return x * x end)
sq(3); sq(3)
local names = {}
for i = 1, debug.getinfo(sq, "u").nups do
  local name = debug.getupvalue(sq, i)
  local shared = false
  for j = 1, debug.getinfo(stats, "u").nups do
    if debug.upvalueid(sq, i) == debug.upvalueid(stats, j) then shared = true end
  end
  names[#names + 1] = name .. (shared and " (shared with stats)" or "")
end
print("3.2 cached's upvalues:", table.concat(names, ", "), "hits:", stats())

-- 3.3  each iteration has a fresh i, so the closures differ
local t = {} for i = 1, 2 do local function f() return i end t[i] = f end
print("3.3", t[1](), t[2]())

-- 3.4  with_env: needs the source, because a closure's _ENV is fixed when
-- it is created; only debug.setupvalue/upvaluejoin could change it afterwards.
local function with_env(src, env) return assert(load(src, "=with_env", "t", env)) end
local f = with_env("return greeting .. ', ' .. name", { greeting = "hello", name = "Ada" })
print("3.4", f())

-- 3.5  sum(...) three ways
local function sum_select(...)
  local s = 0
  for i = 1, select("#", ...) do s = s + select(i, ...) end
  return s
end
local function sum_pack(...)
  local t, s = table.pack(...), 0
  for i = 1, t.n do s = s + t[i] end
  return s
end
local sum_named = load([[return function(...args)
  local s = 0
  for i = 1, args.n do s = s + args[i] end
  return s
end]])                                           -- nil on 5.4: named varargs are 5.5 only
sum_named = sum_named and sum_named()
for _, n in ipairs({ 10, 100, 1000 }) do
  local args = {}; for i = 1, n do args[i] = i end
  local row = { ("n=%4d"):format(n) }
  for _, c in ipairs({ { "select", sum_select }, { "pack", sum_pack }, { "named", sum_named } }) do
    if c[2] then
      local reps = 2e5 // n
      local t0 = os.clock()
      for _ = 1, reps do c[2](table.unpack(args, 1, n)) end
      row[#row + 1] = ("%s %6.0f ns"):format(c[1], (os.clock() - t0) / reps * 1e9)
    end
  end
  print("3.5 " .. table.concat(row, "  "))
end
```

Output (Lua 5.5):

```text
3.1 distinct upvalues:	1	2
3.2 cached's upvalues:	cache, f, hits (shared with stats)	hits:	1
3.3	1	2
3.4	hello, Ada
3.5 n=  10  select    381 ns  pack    318 ns  named    161 ns
3.5 n= 100  select   5916 ns  pack   1453 ns  named    796 ns
3.5 n=1000  select 359555 ns  pack  12560 ns  named   7180 ns
```

Output (Lua 5.4):

```text
3.1 distinct upvalues:	1	2
3.2 cached's upvalues:	cache, f, hits (shared with stats)	hits:	1
3.3	1	2
3.4	hello, Ada
3.5 n=  10  select    368 ns  pack    332 ns
3.5 n= 100  select   6335 ns  pack   1794 ns
3.5 n=1000  select 358175 ns  pack  16040 ns
```

1. `inc` and `get` share one `UpVal` (`count`); a second counter adds another, so three closures hold two distinct upvalues.
2. `cached` holds `cache`, `f` and `hits`; only `hits` is shared with `stats`, because only those two functions refer to it.
3. It prints `1 2` on every version from 5.2: each iteration of a numeric `for` creates a fresh local `i`, so each closure captures its own. Lua 5.5 prints the same; what changes in 5.5 is that `i` is read-only inside the loop.
4. A closure's `_ENV` upvalue is fixed when the closure is created, so the only general way to give the *code* a new environment is to compile it again with `load(source, name, "t", env)`. Without the source, you would need `debug.setupvalue` or `debug.upvaluejoin` to replace the closure's `_ENV`, which changes that closure (and any closure sharing the upvalue) rather than making a copy.
5. `select(i, ...)` inside a loop is quadratic: each call copies the remaining arguments, so it is fine for 10 arguments and dreadful for 1,000. `table.pack` is linear, and Lua 5.5's named vararg table is the fastest because it avoids building a separate table when the function only indexes it.

## Chapter 4

1. The original expression evaluates `t.a.b` twice, so it has six `GETFIELD` instructions; caching `t.a.b` in a local leaves four:

```text
$ cd sol/s04 && for f in orig better; do echo "$f.lua: $(luac -l -p $f.lua | grep -c GETFIELD) GETFIELD"; done
orig.lua: 6 GETFIELD
better.lua: 4 GETFIELD
```

2. The numeric `for` spends one instruction per iteration on loop control (`FORLOOP`); the `while` loop spends three (`LE`, `ADDI`, and the `JMP` back; the `MMBINI` after `ADDI` runs only if the addition needs a metamethod):

```text
$ cd sol/s04 && luac -l -p forloop.lua | grep FOR && echo --- && luac -l -p whileloop.lua | grep -E "LE|ADDI|MMBINI|JMP"
	6	[2]	FORPREP  	1 0	; exit to 8
	7	[2]	FORLOOP  	1 1	; to 7
---
	4	[3]	LE       	1 0 0
	5	[3]	JMP      	3	; to 9
	6	[3]	ADDI     	1 1 1
	7	[3]	MMBINI   	1 1 6 0	; __add
	8	[3]	JMP      	-5	; to 4
```

3. The chain costs one comparison per case tested, so it wins when the match is first and loses when it is tenth; the table costs one lookup and one call whatever the case:

```lua
-- Solutions 4.3 and 4.5.
-- 4.3  if-chain versus handler table, matching the first or the tenth case
local function chain(x)
  if x == "a" then return 1 elseif x == "b" then return 2 elseif x == "c" then return 3
  elseif x == "d" then return 4 elseif x == "e" then return 5 elseif x == "f" then return 6
  elseif x == "g" then return 7 elseif x == "h" then return 8 elseif x == "i" then return 9
  elseif x == "j" then return 10 end
end
local handlers = {}
for i, k in ipairs({ "a", "b", "c", "d", "e", "f", "g", "h", "i", "j" }) do
  handlers[k] = function() return i end
end
local function lookup(x) local h = handlers[x]; return h and h() end
local function bench(f, x)
  local best = math.huge
  for _ = 1, 5 do
    local t0 = os.clock()
    for _ = 1, 2e6 do f(x) end
    best = math.min(best, os.clock() - t0)
  end
  return best / 2e6 * 1e9
end
for _, x in ipairs({ "a", "j" }) do
  print(("4.3 match %q: chain %5.1f ns, table %5.1f ns"):format(x, bench(chain, x), bench(lookup, x)))
end

-- 4.5  roundtrip through bytecode
local function roundtrip(f) return load(string.dump(f), "=copy", "b") end
local function pure(a, b) return a * b end
print("4.5 pure copy:", roundtrip(pure)(6, 7))
local secret = 42
local function uses_upvalue() return secret end
local v = roundtrip(uses_upvalue)()
print("4.5 upvalue copy returns:", type(v), "is _G:", v == _G)
```

Output (Lua 5.5):

```text
4.3 match "a": chain  13.3 ns, table  26.7 ns
4.3 match "j": chain  59.8 ns, table  26.6 ns
4.5 pure copy:	42
4.5 upvalue copy returns:	table	is _G:	true
```

Output (Lua 5.4):

```text
4.3 match "a": chain  17.2 ns, table  34.9 ns
4.3 match "j": chain  59.0 ns, table  34.6 ns
4.5 pure copy:	42
4.5 upvalue copy returns:	table	is _G:	true
```

The table wins once a typical value is more than three or four comparisons down the chain; with ten roughly equally likely cases, use the table.

4. The listing shows `LOADFALSE`, `TEST`, `JMP` and then the whole `print` call: `<const>` makes `DEBUG` a compile-time constant, but the compiler does not remove the dead branch (Section 4.6). To remove debug code before shipping, run a build step over the source, for instance one that deletes lines between `--[[DEBUG` and `--DEBUG]]` markers, or one that compiles with `load` after replacing `if DEBUG then` blocks, and check the result with `luac -p`.

```text
$ cd sol/s04 && luac -l -p debugconst.lua | grep -E "LOADFALSE|TEST|JMP|GETTABUP|CALL"
	2	[2]	LOADFALSE	0
	3	[2]	TEST     	0 0
	4	[2]	JMP      	3	; to 8
	5	[2]	GETTABUP 	0 0 0	; _ENV "print"
	7	[2]	CALL     	0 2 1	; 1 in 0 out
```

5. `string.dump` and `load` copy a function with no upvalues exactly. With upvalues the copy is not a closure over the same variables: `load` sets the copy's **first** upvalue to the global environment (it assumes the first upvalue is `_ENV`) and the others to `nil`. In the run above, `uses_upvalue`'s copy returns the global table instead of 42.

## Chapter 5

```lua
-- Solutions to Chapter 5's exercises (5.1 runs on 5.4 and 5.5).
-- 5.1  gc_config(mode, params) for 5.4 and 5.5
local function gc_config(mode, params)
  params = params or {}
  if pcall(collectgarbage, "param", "pause") then            -- 5.5: switch, then set
    collectgarbage(mode)
    for name, v in pairs(params) do collectgarbage("param", name, v) end
  elseif mode == "incremental" then                         -- 5.4: extra arguments; 0 = keep
    collectgarbage("incremental", params.pause or 0, params.stepmul or 0, params.stepsize or 0)
  else
    collectgarbage("generational", params.minormul or 0, params.majormul or 0)
  end
end
gc_config("incremental", { pause = 150, stepmul = 300 })
print("5.1 configured; mode now:", collectgarbage("incremental"))

-- 5.3  a weak-valued texture cache
local loads = 0
local cache = setmetatable({}, { __mode = "v" })
local function texture(name)
  local t = cache[name]
  if not t then loads = loads + 1; t = { name = name }; cache[name] = t end
  return t
end
local sprite = { tex = texture("hero.png") }                 -- kept alive by a sprite
texture("bat.png")                                          -- dropped at once
collectgarbage(); collectgarbage()
texture("hero.png"); texture("bat.png")
print("5.3 loads:", loads, "(hero once, bat twice)", sprite.tex.name)

-- 5.4  release exactly once, by __close or by __gc
local function resource(name)
  local released = false
  local r = { name = name }
  local function release()
    if released then return end
    released = true
    print("5.4 released " .. name)
  end
  return setmetatable(r, { __close = release, __gc = release })
end
do local a <close> = resource("closed by scope") end         -- __close runs; __gc later does nothing
resource("collected")                                        -- only __gc will run
collectgarbage(); collectgarbage()
```

Output (Lua 5.5 and Lua 5.4, identical):

```text
5.1 configured; mode now:	incremental
5.3 loads:	3	(hero once, bat twice)	hero.png
5.4 released closed by scope
5.4 released collected
```

1. On 5.5, `gc_config` switches mode and applies each parameter with `collectgarbage("param", name, value)`; on 5.4 it passes them as the extra arguments of `"incremental"` or `"generational"`, with 0 for "keep".
2. Lower pauses trade time for memory. On 5.4, a pause of 100 starts a new cycle as soon as one ends, so the collector never stops working; the run took 10 seconds instead of a fraction of one. A pause between 150 and 200 is the usual balance:

```lua
-- Solution 5.2: the pause trade-off on Section 5.4's workload (incremental mode).
local function set_pause(p)
  collectgarbage("incremental")
  if pcall(collectgarbage, "param", "pause") then collectgarbage("param", "pause", p)
  else collectgarbage("incremental", p, 0, 0) end
end
local world = {}
for i = 1, 200000 do world[i] = { id = i, x = i, y = -i, tags = { "a", "b" } } end
for _, pause in ipairs({ 100, 150, 200, 300 }) do
  set_pause(pause)
  collectgarbage()
  local peak, t0 = 0, os.clock()
  for frame = 1, 300 do
    for i = 1, 3000 do
      local v = { x = i, y = frame }
      local w = { x = v.x * 2, y = v.y * 2 }
    end
    local kb = collectgarbage("count")
    if kb > peak then peak = kb end
  end
  print(("pause %3d: %5.0f ms, peak %5.1f MB"):format(pause, (os.clock() - t0) * 1000, peak / 1024))
end
```

Output (Lua 5.5):

```text
pause 100:   530 ms, peak  55.8 MB
pause 150:   327 ms, peak  75.2 MB
pause 200:   255 ms, peak  96.6 MB
pause 300:   173 ms, peak 139.8 MB
```

Output (Lua 5.4):

```text
pause 100: 10263 ms, peak  50.3 MB
pause 150:   386 ms, peak  74.1 MB
pause 200:   267 ms, peak 100.0 MB
pause 300:   194 ms, peak 149.8 MB
```

3. The hero texture, referenced by a live sprite, is loaded once; the bat texture is collected after the sprite-less request and loaded again, so three loads in total.
4. A local flag shared by `__close` and `__gc` makes `release` idempotent: the first path that runs releases, and the other does nothing.
5. `find_path` walks the heap like the census, carrying a textual path, and stops at the first object of the requested kind:

```lua
-- Solution 5.5: a census that also finds one path from the root to an
-- instance of a kind, naming fields, array indices and upvalues on the way.
local function find_path(root, kind)
  local seen = {}
  local function kind_of(v)
    local mt = getmetatable(v)
    return (type(mt) == "table" and mt.__name) or type(v)
  end
  local function key_text(k)
    if type(k) == "string" and k:match("^[%a_][%w_]*$") then return "." .. k end
    return "[" .. tostring(k) .. "]"
  end
  local function visit(v, path)
    local tv = type(v)
    if (tv ~= "table" and tv ~= "function") or seen[v] then return nil end
    seen[v] = true
    if kind_of(v) == kind then return path end
    if tv == "table" then
      for k, x in next, v do
        local p = visit(x, path .. key_text(k))
        if p then return p end
      end
    else
      for i = 1, math.huge do
        local name, up = debug.getupvalue(v, i)
        if not name then break end
        local p = visit(up, path .. " (upvalue " .. name .. ")")
        if p then return p end
      end
    end
  end
  return visit(root, "root")
end

local Bullet = { __name = "Bullet" }
local bus = { listeners = {} }
for i = 1, 40 do
  local b = setmetatable({ x = i }, Bullet)
  bus.listeners[i] = function(dt) b.x = b.x + dt end
end
print("5.5 " .. find_path({ bus = bus }, "Bullet"))
```

Output:

```text
5.5 root.bus.listeners[1] (upvalue b)
```

## Chapter 6

```lua
-- Solutions 6.1 to 6.4 (run from this directory; uses Chapter 6's modules).
package.path = "../ch06/?.lua;" .. package.path
local bench = require("bench")
local app = require("app")

-- 6.1  compare, but first check that every candidate agrees with the first
local function compare_checked(cases, opts)
  local want = table.pack(cases[1][2](1))
  for i = 2, #cases do
    local got = table.pack(cases[i][2](1))
    for k = 1, math.max(want.n, got.n) do
      if got[k] ~= want[k] then
        error(("%q returned %s, expected %s"):format(cases[i][1], tostring(got[k]), tostring(want[k])), 2)
      end
    end
  end
  return bench.compare(cases, opts)
end
local data = {}; for i = 1, 1000 do data[i] = i end
local function sum_loop(n) local s; for _ = 1, n do s = 0; for i = 1, #data do s = s + data[i] end end; return s end
local function sum_wrong(n) local s; for _ = 1, n do s = 0; for i = 2, #data do s = s + data[i] end end; return s end
print("6.1", pcall(compare_checked, { { "loop", sum_loop }, { "off by one", sum_wrong } }))

-- 6.2  sampling profiler with caller -> callee pairs
local pairs_count, total = {}, 0
local function name_at(level)
  local info = debug.getinfo(level, "Sn")
  return info and ((info.name or "?") .. ":" .. info.linedefined) or "?"
end
debug.sethook(function()
  local key = name_at(4) .. " -> " .. name_at(3)   -- 3: interrupted function, 4: its caller
  pairs_count[key] = (pairs_count[key] or 0) + 1
  total = total + 1
end, "", 1000)
local es = app.make(600)
for _ = 1, 5 do app.tick(es) end
debug.sethook()
local rows = {}
for k, v in pairs(pairs_count) do rows[#rows + 1] = { k, v } end
table.sort(rows, function(a, b) return a[2] > b[2] end)
for i = 1, 3 do print(("6.2 %5.1f%%  %s"):format(rows[i][2] / total * 100, rows[i][1])) end

-- 6.3  inclusive time per function, from call and return hooks
local function inclusive(f)
  local stack, depth, incl = {}, 0, {}
  debug.sethook(function(event)
    if event == "call" or event == "tail call" then
      local info = debug.getinfo(2, "Sn")
      depth = depth + 1
      stack[depth] = { (info.name or "?") .. ":" .. info.linedefined, os.clock() }
    elseif depth > 0 then
      local top = stack[depth]; depth = depth - 1
      incl[top[1]] = (incl[top[1]] or 0) + (os.clock() - top[2])
    end
  end, "cr")
  f()
  debug.sethook()
  return incl
end
local t0 = os.clock(); app.tick(es); local plain = os.clock() - t0
t0 = os.clock()
local incl = inclusive(function() app.tick(es) end)
local instrumented = os.clock() - t0
local list = {}
for k, v in pairs(incl) do list[#list + 1] = { k, v } end
table.sort(list, function(a, b) return a[2] > b[2] end)
for i = 1, 3 do print(("6.3 %-14s inclusive %.3f s"):format(list[i][1], list[i][2])) end
print(("6.3 overhead: tick %.3f s plain, %.3f s instrumented (x%.0f)"):format(plain, instrumented, instrumented / plain))
local profiler = require("profiler")
t0 = os.clock(); profiler.start(1000); app.tick(es); profiler.stop()
print(("6.3 sampling profiler on the same tick: %.3f s (x%.1f)"):format(os.clock() - t0, (os.clock() - t0) / plain))

-- 6.4  memprof on the string-building candidates of Section 6.2
local memprof = require("memprof")
local words = {}; for i = 1, 3000 do words[i] = "word" .. i end
local function quadratic() local s = ""; for i = 1, #words do s = s .. words[i] .. " " end; return s end
local function concat() local p = {}; for i = 1, #words do p[i] = words[i] end; return table.concat(p, " ") end
local function format_rep() return string.format(string.rep("%s ", #words), table.unpack(words)) end
print("6.4 bytes allocated, by function:")
memprof.run(function() quadratic(); concat(); format_rep() end)
```

Output:

```text
6.1	false	"off by one" returned 500499, expected 500500
6.2  59.8%  nearest:14 -> distance:4
6.2  40.0%  tick:30 -> nearest:14
6.2   0.1%  ?:0 -> tick:30
6.3 f:62           inclusive 1.040 s
6.3 tick:30        inclusive 1.040 s
6.3 nearest:14     inclusive 1.037 s
6.3 overhead: tick 0.023 s plain, 1.040 s instrumented (x45)
6.3 sampling profiler on the same tick: 0.048 s (x2.1)
6.4 bytes allocated, by function:
  36885.6 KB  quadratic (s06.lua:76)
     92.6 KB  unpack ([C]:-1)
     64.1 KB  concat (s06.lua:77)
     25.5 KB  concat ([C]:-1)
```

1. `compare_checked` runs each candidate once with `n = 1` and compares every result with the first candidate's before benchmarking; the off-by-one version is caught.
2. Recording level 4 (the caller) beside level 3 (the interrupted function; levels are one deeper inside the hook's helper) shows that 60% of samples are `nearest` calling `distance` and 40% are inside `nearest` itself, called from `tick`.
3. Inclusive time puts `tick` and `nearest` at the top, as expected, but call and return hooks on every call made the tick about 45 times slower, against about twice as slow for the sampling profiler. Instrumenting profilers answer different questions (exact call counts, inclusive time) at a much higher cost; sample first.
4. The quadratic concatenation allocates about 36 MB to build a 26 KB string; the `table.concat` version allocates about 90 KB. The allocation ranking matches the time ranking from Section 6.2, which is typical: allocation is usually what makes slow string code slow.
5. Updating the grid incrementally refiles only the entities that changed cell (about 2% per tick here) and was faster at both sizes; the times include moving the entities, which both versions pay:

```lua
-- Solution 6.5: maintaining the spatial grid incrementally as entities move.
local CELL = 50
local function key(x, y) return (x // CELL) * 4096 + (y // CELL) end

local function make(n)
  local es = {}
  for i = 1, n do es[i] = { x = (i * 7919) % 1000, y = (i * 104729) % 1000 } end
  return es
end
local function move(es, t)                           -- small steps, wrapping at the edge
  for i = 1, #es do
    local e = es[i]
    e.x = (e.x + ((i + t) % 3) - 1) % 1000
    e.y = (e.y + ((i * 7 + t) % 3) - 1) % 1000
  end
end

local function rebuild(es)                           -- what tick_v2 did every tick
  local grid = {}
  for i = 1, #es do
    local e = es[i]; local k = key(e.x, e.y)
    local b = grid[k]; if not b then b = {}; grid[k] = b end
    b[#b + 1] = e
  end
  return grid
end

local function make_incremental(es)
  local grid, cell = {}, {}                          -- cell[e]: the key e is filed under
  for i = 1, #es do
    local e = es[i]; local k = key(e.x, e.y)
    grid[k] = grid[k] or {}; grid[k][e] = true; cell[e] = k
  end
  return function()                                  -- refile only entities that changed cell
    local moved = 0
    for i = 1, #es do
      local e = es[i]; local k = key(e.x, e.y)
      if k ~= cell[e] then
        grid[cell[e]][e] = nil
        grid[k] = grid[k] or {}; grid[k][e] = true; cell[e] = k
        moved = moved + 1
      end
    end
    return moved
  end
end

for _, n in ipairs({ 600, 6000 }) do
  local es = make(n)
  local t0 = os.clock()
  for t = 1, 200 do move(es, t); rebuild(es) end
  local t_rebuild = os.clock() - t0
  es = make(n)
  local update = make_incremental(es)
  local moved = 0
  t0 = os.clock()
  for t = 1, 200 do move(es, t); moved = moved + update() end
  local t_incr = os.clock() - t0
  print(("n=%4d  rebuild %.3f s  incremental %.3f s  (%.1f%% of entities changed cell per tick)")
    :format(n, t_rebuild, t_incr, moved / (200 * n) * 100))
end
```

Output (Lua 5.5):

```text
n= 600  rebuild 0.022 s  incremental 0.009 s  (2.2% of entities changed cell per tick)
n=6000  rebuild 0.136 s  incremental 0.095 s  (2.2% of entities changed cell per tick)
```

Output (Lua 5.4):

```text
n= 600  rebuild 0.021 s  incremental 0.010 s  (2.2% of entities changed cell per tick)
n=6000  rebuild 0.140 s  incremental 0.100 s  (2.2% of entities changed cell per tick)
```

## Chapter 7

1. LuaJIT cannot parse `//`, so the copy of `tuning.lua` used here replaces `a // b` with `math.floor(a / b)` in four places (three in `tuning.lua`, one in `bench.lua`). With `-jv`, every hot loop compiles: the inner `j` loop of v1 (line 12), the grid-building loop (29), the ring loop (43) and the bucket loop (50) of v2, and both loops of `app.lua`. Nothing aborts, because the code uses only numbers, tables and calls to Lua functions and `math.sqrt`, all of which the JIT handles. The speed-up comes from comparing the JIT on and off:

```sh
# Run the three tick versions with the JIT on and off.
echo "== LuaJIT, JIT off";  luajit -joff tuning.lua
echo "== LuaJIT, JIT on";   luajit tuning.lua
```

```text
$ sh compare.sh
== LuaJIT, JIT off
all three versions agree
original tick                median   31.199 ms  best   30.940 ms  x1.00
v1: no call, no sqrt         median    8.426 ms  best    8.240 ms  x0.27
v2: spatial grid             median  530.789 us  best  529.547 us  x0.02
== LuaJIT, JIT on
all three versions agree
original tick                median    5.718 ms  best    5.616 ms  x1.00
v1: no call, no sqrt         median    2.453 ms  best    2.424 ms  x0.43
v2: spatial grid             median  225.762 us  best  222.070 us  x0.04
```

The original tick gains most from the JIT. Its cost was the call to `distance` and the call to `math.sqrt` in the inner loop; the JIT inlines both, so it does by itself what v1 did by hand, and the gap between the original and v1 shrinks from almost 4 to 1 in the interpreter to about 2 to 1 under the JIT. The grid version gains least in proportion, because it does far less work per tick and more of that work is in bookkeeping (building the buckets) that runs once per tick rather than in a tight loop. The general lesson: under LuaJIT, the algorithmic change still matters, but hand-inlining matters much less.

2. Each class gets its own `update` function. Note the use of `load` to give each class a separate prototype: once many closures have been made from one function prototype, LuaJIT's trace guards check the prototype rather than the closure, so they would all look like one function and hide the effect being measured. Both orders allocate their objects in the order they are visited, so memory layout does not distort the comparison:

```lua
-- Exercise 7.2: method calls on objects of 1, 2, 10 and 50 classes, shuffled and grouped.
local N, PASSES = 20000, 200

local function make_classes(k)
  local classes = {}
  for c = 1, k do
    local C = {}
    C.__index = C
    C.id = c
    -- load gives each class its own function prototype, as separate source code would.
    -- (Closures of one prototype would let LuaJIT treat them as one function.)
    C.update = load("return function(self) self.x = self.x + " .. c .. " end")()
    classes[c] = C
  end
  return classes
end

-- The same multiset of classes in two orders. Both arrays are allocated in the order
-- they are visited, so the comparison is not distorted by memory layout.
local function make_objects(classes, seed)
  math.randomseed(seed)
  local picks = {}
  for i = 1, N do picks[i] = math.random(#classes) end
  local shuffled = {}
  for i = 1, N do shuffled[i] = setmetatable({ x = 0 }, classes[picks[i]]) end
  table.sort(picks)
  local grouped = {}
  for i = 1, N do grouped[i] = setmetatable({ x = 0 }, classes[picks[i]]) end
  return shuffled, grouped
end

local function time_calls(objs)
  for i = 1, #objs do objs[i]:update() end              -- warm up (lets the JIT trace)
  local t0 = os.clock()
  for _ = 1, PASSES do
    for i = 1, #objs do objs[i]:update() end
  end
  return (os.clock() - t0) / (PASSES * #objs) * 1e9      -- ns per call
end

print(string.format("%-8s %13s %13s", "classes", "shuffled ns", "grouped ns"))
for _, k in ipairs({ 1, 2, 10, 50 }) do
  local shuffled, grouped = make_objects(make_classes(k), 42)
  print(string.format("%-8d %13.2f %13.2f", k, time_calls(shuffled), time_calls(grouped)))
end
```

Output (LuaJIT 2.1):

```text
classes    shuffled ns    grouped ns
1                 8.46          7.96
2                23.59          8.62
10               78.10          9.29
50              178.70        141.60
```

For comparison, the same program on Lua 5.4:

```text
$ lua5.4 s07_poly.lua
classes    shuffled ns    grouped ns
1                48.04         48.25
2                49.46         48.23
10               48.49         50.18
50               64.30         56.72
```

Under LuaJIT, one class costs a few nanoseconds per call. Each extra class adds a side trace for the method call, and with the classes in random order the processor also mispredicts which trace comes next, so with 10 shuffled classes LuaJIT is already slower than the Lua 5.4 interpreter, and with 50 it is about three times slower. Grouping objects by class removes the misprediction and restores the speed for a handful of classes; with 50 classes the grouped loop is still slow, most likely because a call to a late class passes a long chain of failed guards before reaching its own side trace. The interpreter barely cares: its cost per call rises only a little at 50 classes. In practice, keep the number of types that flow through one hot call site small, and process objects of the same type together (one loop per type, or an array sorted by type).

3. The Handbook's Skirmish code compiles cleanly, so the example here is the most common real cause of an abort: a closure created inside a hot loop, which LuaJIT 2.1 cannot compile (`NYI: bytecode 51` is `FNEW`). Moving the function out of the loop and passing the value as an argument fixes it:

```lua
-- Exercise 7.3: a loop that creates a closure per iteration aborts its trace (NYI: FNEW).
local N = 2000000

local function before()
  local s = 0
  for i = 1, N do
    local f = function() return i end        -- new closure every iteration
    s = s + f()
  end
  return s
end

local function get(i) return i end            -- created once, outside the loop
local function after()
  local s = 0
  for i = 1, N do s = s + get(i) end
  return s
end

for _, case in ipairs({ { "closure in loop", before }, { "hoisted function", after } }) do
  local t0 = os.clock()
  local r = case[2]()
  print(string.format("%-18s %14.0f %8.1f ms", case[1], r, (os.clock() - t0) * 1000))
end
```

Output (LuaJIT 2.1):

```text
closure in loop     2000001000000    124.1 ms
hoisted function    2000001000000      1.3 ms
```

```text
$ luajit -jv s07_closure.lua 2>&1 | grep TRACE | sort | uniq -c
      1 [TRACE   1 s07_closure.lua:7 return]
      1 [TRACE   2 s07_closure.lua:16 loop]
     11 [TRACE --- s07_closure.lua:6 -- NYI: bytecode 51 at s07_closure.lua:7]
```

The first loop never compiles (the same abort repeats until LuaJIT gives up on that loop and leaves it to the interpreter); the second compiles into one trace and runs about a hundred times faster. A callback passed to a library inside a loop, `table.sort(t, function(a, b) ... end)` inside a frame update, or an `ipairs` over a table built with a closure per element are the forms this usually takes in real code.

4. A loop that reads `o.x` and `o.y` from an array of tables, with an optional argument that gives one object a metatable:

```lua
-- Exercise 7.4: read obj.x and obj.y from an array of objects. Run with: luajit -jdump=i s07_shape.lua [mt|miss]
local objs = {}
for i = 1, 1000 do objs[i] = { x = i, y = 2 * i } end
if arg[1] == "mt" then
  setmetatable(objs[500], { __index = function() return 0 end })   -- one object gets a metatable
elseif arg[1] == "miss" then
  objs[500] = setmetatable({ x = 500 }, { __index = { y = 1000 } })  -- y comes from __index
end
local function sum(list)
  local s = 0
  for i = 1, #list do
    local o = list[i]
    s = s + o.x + o.y
  end
  return s
end
local total = 0
for _ = 1, 100 do total = total + sum(objs) end
print(total)
```

```text
$ luajit -jdump=i s07_shape.lua 2>&1 | sed -n '/TRACE 2 IR/,/LOOP/p'
---- TRACE 2 IR
0001 >  int SLOAD  #5    CRI
0002 >  int LE     0001  +2147483646
0003    int SLOAD  #4    CI
0004 >  tab SLOAD  #2    T
0005    int FLOAD  0004  tab.asize
0006 >  p32 ABC    0005  0001
0007    p64 FLOAD  0004  tab.array
0008    p64 AREF   0007  0003
0009 >  tab ALOAD  0008
0010    int FLOAD  0009  tab.hmask
0011 >  int EQ     0010  +1  
0012    p64 FLOAD  0009  tab.node
0013 >  p64 HREFK  0012  "x"  @0
0014 >  num HLOAD  0013
0015 >  num SLOAD  #3    T
0016    num ADD    0015  0014
0017 >  p64 HREFK  0012  "y"  @1
0018 >  num HLOAD  0017
0019  + num ADD    0018  0016
0020  + int ADD    0003  +1  
0021 >  int LE     0020  0001
0022 ------ LOOP ------------
```

The shape guards are instructions 0010 to 0017. `FLOAD tab.hmask` and `EQ +1` check that the object's hash part has exactly two slots, and each `HREFK ... "x" @0` checks that the key in slot 0 is `"x"` (and slot 1 holds `"y"`). If both hold, `HLOAD` reads the value straight from the slot, without hashing. Every object was built by the same constructor, so every object passes.

Giving object 500 a metatable changes nothing in this trace:

```text
$ luajit -jdump=i s07_shape.lua mt 2>&1 | sed -n '/TRACE 2 IR/,/TRACE 2 stop/p' | grep -c HREFK; luajit -jdump=i s07_shape.lua mt 2>&1 | grep -c "^---- TRACE [0-9]* start"
4
3
```

The trace still has its four `HREFK` guards, and the run produces the same three traces as without the metatable (the building loop, the sum, and a short side trace for the outer loop). A metatable is consulted only when a key is missing; `x` and `y` are found in their slots, so the trace never needs to look at it. The picture changes when the object really depends on its metatable, for example when `y` comes from `__index`:

```text
$ luajit -jdump=i s07_shape.lua miss 2>&1 | sed -n '/TRACE 3 start/,/TRACE 3 stop/p' | grep -E "TRACE|meta|HREFK"
---- TRACE 3 start 2/2 s07_shape.lua:12
---- TRACE 3 IR
0013 >  p64 HREFK  0012  "x"  @1
0018    tab FLOAD  0009  tab.meta
0023 >  p64 HREFK  0022  "__index" @1
0028 >  p64 HREFK  0027  "y"  @1
---- TRACE 3 stop -> 2
```

Now the `"y"` guard fails for object 500, and after a few failures LuaJIT compiles a side trace (trace 3) from that exit that loads the metatable, checks that its `__index` is the expected table and reads `y` from there. The main trace is unchanged; the odd object costs a side exit and a jump into the side trace each time round.

5. The kernel with the threshold taken from the command line, run five times in one process:

```lua
-- Exercise 7.5: run the Mandelbrot kernel with the hot-loop threshold given as argument.
local level = tonumber(arg[1])
jit.opt.start("hotloop=" .. level)
local N, ITER = 400, 100
local function mandel()
  local inside = 0
  for py = 0, N - 1 do
    local ci = py * 2.0 / N - 1.0
    for px = 0, N - 1 do
      local cr = px * 3.0 / N - 2.0
      local zr, zi, k = 0.0, 0.0, 0
      while k < ITER and zr * zr + zi * zi < 4.0 do
        zr, zi = zr * zr - zi * zi + cr, 2.0 * zr * zi + ci
        k = k + 1
      end
      if k == ITER then inside = inside + 1 end
    end
  end
  return inside
end
local best = math.huge
for _ = 1, 5 do                                   -- each run in a fresh process would be fairer;
  local t0 = os.clock()                           -- here the first run carries the warm-up
  local r = mandel()
  local ms = (os.clock() - t0) * 1000
  if _ == 1 then io.write(string.format("hotloop=%-4d first run %7.2f ms", level, ms)) end
  best = math.min(best, ms)
end
print(string.format("   best of 5 %7.2f ms", best))
```

```text
$ for l in 1 56 500 5000; do luajit s07_hotloop.lua $l; done
hotloop=1    first run   15.92 ms   best of 5   15.61 ms
hotloop=56   first run   15.25 ms   best of 5   13.65 ms
hotloop=500  first run   15.33 ms   best of 5   14.46 ms
hotloop=5000 first run   15.71 ms   best of 5   15.54 ms
```

The differences are within the run-to-run noise of a millisecond or so, for the first run as for the best. The inner `while` loop runs tens of millions of iterations; whether it is compiled after 1, 56 or 5,000 of them changes the warm-up by microseconds, a tiny fraction of the total. What the threshold does change is how much gets compiled: `hotloop=1` compiles everything that runs even once, including code paths that are not yet typical, and produces several times as many traces for no gain:

```text
$ for l in 1 56 500 5000; do echo "hotloop=$l: $(luajit -jv s07_hotloop.lua $l 2>&1 | grep -c '^\[TRACE') traces"; done
hotloop=1: 24 traces
hotloop=56: 7 traces
hotloop=500: 6 traces
hotloop=5000: 5 traces
```

The threshold matters for programs with many lukewarm loops (a lower value compiles them sooner) or for short-lived scripts (where compiling at all may not pay); for a long-running numeric kernel, the default is fine.

## Chapter 8

1. `clock_gettime` with a reused `timespec`, so `now()` allocates nothing:

```lua
-- Exercise 8.1: wall-clock time with microsecond resolution through the FFI.
local ffi = require("ffi")
ffi.cdef[[
  typedef long time_t;
  typedef struct { time_t tv_sec; long tv_nsec; } timespec;
  int clock_gettime(int clk_id, timespec *tp);
]]
local CLOCK_REALTIME, CLOCK_MONOTONIC = 0, 1      -- Linux values; check <time.h> elsewhere
local ts = ffi.new("timespec")                    -- reused: no allocation per call

local function now(clock)
  assert(ffi.C.clock_gettime(clock or CLOCK_REALTIME, ts) == 0, "clock_gettime failed")
  return tonumber(ts.tv_sec) + tonumber(ts.tv_nsec) * 1e-9
end

local wall = now()
print(string.format("seconds since 1970: %.6f (os.time says %d)", wall, os.time()))
local t0 = now(CLOCK_MONOTONIC)
local x = 0
for i = 1, 1e6 do x = x + i end
print(string.format("1e6 additions took %.1f microseconds (monotonic clock)", (now(CLOCK_MONOTONIC) - t0) * 1e6))
-- A double has 53 significant bits. Today's time, about 1.8e9 s, lies between 2^30 and
-- 2^31, so neighbouring doubles there are 2^(30-52) = 2^-22 s apart: about 0.24 us.
local e = math.floor(math.log(wall) / math.log(2))
print(string.format("spacing of doubles near now(): %.3g s", 2 ^ (e - 52)))
```

Output (LuaJIT 2.1):

```text
seconds since 1970: 1797983302.276237 (os.time says 1797983302)
1e6 additions took 862.4 microseconds (monotonic clock)
spacing of doubles near now(): 2.38e-07 s
```

`CLOCK_REALTIME` is wall-clock time; `CLOCK_MONOTONIC` never jumps when the system clock is set, which makes it the right clock for measuring intervals. The constants 0 and 1 are Linux's; macOS and the BSDs use other values, so a portable module should take them from a small C helper or a per-platform table. The last line answers whether a Lua number can carry microseconds: near today's time, consecutive doubles are about 0.24 microseconds apart, so it can, with a little to spare.

2. The same tick over an FFI array of structs. `best` becomes an index rather than a reference, because comparing two cdata references to the same struct element is comparing pointers, which works, but an index is clearer and cheaper:

```lua
-- Exercise 8.2: the Chapter 6 nearest-neighbour tick over a table array and an FFI array.
local ffi = require("ffi")
ffi.cdef[[ typedef struct { double x, y; int hp, id; } ent; ]]
local N, TICKS = 600, 20

local function make_tables()
  local es = {}
  for i = 1, N do es[i] = { id = i, x = (i * 7919) % 1000, y = (i * 104729) % 1000, hp = 100 } end
  return es
end
local function make_ffi()
  local es = ffi.new("ent[?]", N)                -- 0-based, one block of N * 24 bytes
  for i = 0, N - 1 do
    local e, k = es[i], i + 1
    e.id, e.x, e.y, e.hp = k, (k * 7919) % 1000, (k * 104729) % 1000, 100
  end
  return es
end

local function tick_tables(es)
  for i = 1, N do
    local e = es[i]
    local ex, ey, best, bd = e.x, e.y, nil, math.huge
    for j = 1, N do
      local o = es[j]
      if o ~= e then
        local dx, dy = o.x - ex, o.y - ey
        local d = dx * dx + dy * dy
        if d < bd then best, bd = o, d end
      end
    end
    best.hp = best.hp - 1
  end
end
local function tick_ffi(es)
  for i = 0, N - 1 do
    local e = es[i]
    local ex, ey, best, bd = e.x, e.y, -1, math.huge
    for j = 0, N - 1 do
      if j ~= i then                             -- compare indexes, not cdata references
        local o = es[j]
        local dx, dy = o.x - ex, o.y - ey
        local d = dx * dx + dy * dy
        if d < bd then best, bd = j, d end
      end
    end
    es[best].hp = es[best].hp - 1
  end
end

local function measure(make, tick)
  collectgarbage(); collectgarbage()
  local before = collectgarbage("count")
  local es = make()
  collectgarbage(); collectgarbage()
  local kb = collectgarbage("count") - before
  tick(es)                                       -- warm-up
  local t0 = os.clock()
  for _ = 1, TICKS do tick(es) end
  return (os.clock() - t0) / TICKS * 1000, kb, es
end

local tms, tkb, tes = measure(make_tables, tick_tables)
local fms, fkb, fes = measure(make_ffi, tick_ffi)
for i = 1, N do assert(tes[i].hp == fes[i - 1].hp, "versions disagree") end
print(string.format("%-12s %8.2f ms per tick %9.1f KB", "tables", tms, tkb))
print(string.format("%-12s %8.2f ms per tick %9.1f KB", "FFI structs", fms, fkb))
```

Output (LuaJIT 2.1):

```text
tables           2.05 ms per tick     104.2 KB
FFI structs      0.79 ms per tick      15.1 KB
```

The struct version is more than twice as fast and uses about a seventh of the memory: each entity is 24 bytes in one contiguous block (two doubles and two ints), against a table with a hash part of four entries, a header and a slot in the array part. The speed comes from the memory layout, not from the arithmetic, which is identical: the inner loop walks memory in order instead of following a pointer to each table.

3. The ring is a C struct with a variable-length array, so its header and storage are one allocation, and `#` works through the metatype's `__len` (LuaJIT ignores `__len` on plain tables unless built with Lua 5.2 compatibility):

```lua
-- Exercise 8.3: a ring buffer backed by an FFI array, for any C type.
local ffi = require("ffi")

-- LuaJIT ignores __len on plain tables (unless built with LUAJIT_ENABLE_LUA52COMPAT),
-- so the ring itself is a cdata struct with a metatype, where __len always works.
local cache = {}                                 -- one metatype per element type

local function ring_type(ctype)
  if cache[ctype] then return cache[ctype] end
  local T = ffi.typeof(ctype)
  -- A struct with a variable-length array: the header and the storage in one block.
  local RT = ffi.typeof("struct { int head, count, cap; $ items[?]; }", T)
  local methods = {}
  function methods.push(r, v)
    if r.count == r.cap then return false end    -- full: caller decides what to do
    r.items[(r.head + r.count) % r.cap] = v
    r.count = r.count + 1
    return true
  end
  function methods.pop(r)
    if r.count == 0 then return nil end
    local v = r.items[r.head]
    r.head = (r.head + 1) % r.cap
    r.count = r.count - 1
    return v
  end
  ffi.metatype(RT, {
    __index = methods,
    __len = function(r) return r.count end,      -- # works on cdata with a metatype
  })
  cache[ctype] = RT
  return RT
end

local function ring_buffer(ctype, capacity)
  local r = ring_type(ctype)(capacity)            -- VLA size first, fields zero-filled
  r.cap = capacity
  return r
end

local d = ring_buffer("double", 3)
print(d:push(1.5), d:push(2.5), d:push(3.5), d:push(4.5), #d)
print(d:pop(), d:pop(), #d)
d:push(9); d:push(10)
print(d:pop(), d:pop(), d:pop(), d:pop(), #d)

ffi.cdef[[ typedef struct { int id; float x, y; } event; ]]
local q = ring_buffer("event", 2)
q:push({ 1, 0.5, 0.25 }); q:push({ id = 2, x = 3, y = 4 })
local e = q:pop()
print(e.id, e.x, e.y, #q)
-- Careful: for a struct, pop returns a reference into the buffer, not a copy.
-- Copy it (ffi.new("event", e)) if you will push again before you are done with it.
local copy = ffi.new("event", q:pop())
q:push({ 3, 0, 0 })
print(copy.id, #q)
```

Output (LuaJIT 2.1):

```text
true	true	true	false	3
1.5	2.5	1
3.5	9	10	nil	0
1	0.5	0.25	1
2	1
```

`push` returns `false` when the ring is full rather than overwriting; a ring for log lines might prefer to overwrite the oldest entry, which is a small change: when the ring is full, advance `head` by one and write without increasing `count`. The comment on `pop` for structs is the important part: indexing a struct array gives a reference into the array, so a popped event is overwritten by the next push unless it is copied.

4. Two C functions, one for a whole array and one for one point:

```c
/* geom2.c: Exercise 8.4 adds a batch and a one-point scale function. */
#include <stddef.h>

typedef struct { double x, y; } point;

void scale(point *pts, size_t n, double k) {
  for (size_t i = 0; i < n; i++) { pts[i].x *= k; pts[i].y *= k; }
}

void scale1(point *p, double k) { p->x *= k; p->y *= k; }
```

```lua
-- Exercise 8.4: one C call over 100,000 points against 100,000 one-point calls.
local ffi = require("ffi")
ffi.cdef[[
  typedef struct { double x, y; } point;
  void scale(point *pts, size_t n, double k);
  void scale1(point *p, double k);
]]
local g = ffi.load("./libgeom2.so")
local N, REPS = 100000, 50
local pts = ffi.new("point[?]", N)
for i = 0, N - 1 do pts[i].x, pts[i].y = i, -i end

local function batch() g.scale(pts, N, 1.0000001) end
local function per_point() for i = 0, N - 1 do g.scale1(pts + i, 1.0000001) end end
local function in_lua()                          -- for comparison: no C call at all
  for i = 0, N - 1 do local p = pts[i]; p.x = p.x * 1.0000001; p.y = p.y * 1.0000001 end
end

for _, c in ipairs({ { "one call, n points", batch }, { "n calls, 1 point", per_point },
                     { "plain Lua loop", in_lua } }) do
  c[2]()
  local t0 = os.clock()
  for _ = 1, REPS do c[2]() end
  print(string.format("%-20s %8.3f ms per 100k points", c[1], (os.clock() - t0) / REPS * 1000))
end
```

```text
$ gcc -O2 -shared -fPIC -o libgeom2.so geom2.c && luajit use_scale.lua
one call, n points      0.071 ms per 100k points
n calls, 1 point        0.272 ms per 100k points
plain Lua loop          0.114 ms per 100k points
```

One call over all the points is nearly four times faster than one call per point, and faster than the same loop written in Lua. Each FFI call is cheap (the JIT compiles it into a direct call), but it still costs a call and stops the JIT from optimizing across it, while the batch version runs one tight loop compiled by the C compiler. The plain Lua loop, compiled by the JIT, sits in between, which is a useful reminder: before moving a loop into C for speed, measure the Lua version under the JIT.

5. A buffer object with a finalizer on its pointer and an explicit `release`:

```lua
-- Exercise 8.5: malloc'd buffers freed by the GC, or early with release().
local ffi = require("ffi")
ffi.cdef[[ void *malloc(size_t n); void free(void *p); ]]

local M = {}
M.live = 0                                        -- how many buffers are allocated now

local Buffer = {}
Buffer.__index = Buffer

local function free_raw(p)
  ffi.C.free(p)
  M.live = M.live - 1
end

function M.new(n)
  local raw = ffi.C.malloc(n)
  if raw == nil then error("out of memory allocating " .. n .. " bytes", 2) end
  M.live = M.live + 1
  -- The cdata pointer carries the finalizer; the Lua table carries the methods.
  return setmetatable({ ptr = ffi.gc(ffi.cast("uint8_t *", raw), free_raw), size = n }, Buffer)
end

function Buffer:release()
  if self.ptr == nil then return false end        -- second call: nothing to do
  free_raw(ffi.gc(self.ptr, nil))                 -- clear the finalizer, then free now
  self.ptr, self.size = nil, 0
  return true
end

function Buffer:bytes()
  assert(self.ptr, "buffer used after release")
  return self.ptr
end

-- Test.
local a, b = M.new(1024), M.new(4096)
a:bytes()[0] = 42
print("live:", M.live)
print("release:", a:release(), "again:", a:release(), "live:", M.live)
print("use after release:", pcall(a.bytes, a))
b = nil
collectgarbage(); collectgarbage()
print("after GC, live:", M.live)
return M
```

Output (LuaJIT 2.1):

```text
live:	2
release:	true	again:	false	live:	1
use after release:	false	cbuf.lua:32: buffer used after release
after GC, live:	0
```

`release` removes the finalizer with `ffi.gc(ptr, nil)` before freeing, so the collector cannot free the same block again, and sets `ptr` to `nil`, so a second `release` returns `false` and any later use fails with a clear error instead of touching freed memory. The finalizer sits on the cdata pointer rather than on the Lua table because LuaJIT, like Lua 5.1, does not run `__gc` on plain tables.

## Chapter 9

1. A userdata owns both the open file and the growing array, so an error raised anywhere (an unreadable item, a failed `realloc`, even a memory error inside `lua_createtable`) leaves them reachable from the stack, and the userdata's `__gc` releases them:

```c
/* readnum.c: Exercise 9.1. read_numbers(path) -> table, leak-free on errors. */
#include <stdio.h>
#include <stdlib.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static int live = 0;                      /* open files + allocated arrays */

/* Everything that must be released lives in one userdata. Its __gc runs
   whether read_numbers returns normally or an error unwinds through it. */
typedef struct { FILE *f; double *data; size_t n, cap; } Reader;

static void reader_release(Reader *r) {
  if (r->f)    { fclose(r->f); r->f = NULL; live--; }
  if (r->data) { free(r->data); r->data = NULL; live--; }
}

static int reader_gc(lua_State *L) {
  reader_release(luaL_checkudata(L, 1, "demo.Reader"));
  return 0;
}

static int read_numbers(lua_State *L) {
  const char *path = luaL_checkstring(L, 1);
  Reader *r = lua_newuserdatauv(L, sizeof(Reader), 0);
  r->f = NULL; r->data = NULL; r->n = r->cap = 0;   /* safe for __gc before anything else */
  luaL_setmetatable(L, "demo.Reader");

  r->f = fopen(path, "r");
  if (!r->f) return luaL_error(L, "cannot open %s", path);
  live++;

  for (;;) {
    double v;
    int got = fscanf(r->f, "%lf", &v);
    if (got == EOF) break;
    if (got != 1)                                    /* not a number: raise; __gc cleans up */
      return luaL_error(L, "%s: item %d is not a number", path, (int)r->n + 1);
    if (r->n == r->cap) {
      size_t cap = r->cap ? r->cap * 2 : 8;
      double *p = realloc(r->data, cap * sizeof(double));
      if (!p) return luaL_error(L, "out of memory");  /* old block still owned by r */
      if (!r->data) live++;                           /* count the array once */
      r->data = p; r->cap = cap;
    }
    r->data[r->n++] = v;
  }

  lua_createtable(L, (int)r->n, 0);
  for (size_t i = 0; i < r->n; i++) {
    lua_pushnumber(L, r->data[i]);
    lua_rawseti(L, -2, (lua_Integer)i + 1);
  }
  reader_release(r);                     /* release now; __gc later finds nothing to do */
  return 1;
}

int main(void) {
  FILE *g = fopen("good.txt", "w"); fputs("1 2.5 -3\n4e2\n", g); fclose(g);
  FILE *b = fopen("bad.txt", "w");  fputs("1 2 three 4\n", b); fclose(b);

  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  luaL_newmetatable(L, "demo.Reader");
  lua_pushcfunction(L, reader_gc); lua_setfield(L, -2, "__gc");
  lua_pop(L, 1);
  lua_register(L, "read_numbers", read_numbers);

  if (luaL_dostring(L,
      "print(table.concat(read_numbers('good.txt'), ' '))\n"
      "print(pcall(read_numbers, 'bad.txt'))\n"
      "print(pcall(read_numbers, 'missing.txt'))\n"
      "for i = 1, 1000 do pcall(read_numbers, 'bad.txt') end") != LUA_OK)
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
  printf("after 1000 failures, before a collection: %d live\n", live);
  lua_gc(L, LUA_GCCOLLECT, 0);
  printf("after a full collection: %d live\n", live);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o readnum readnum.c -I/usr/include/lua5.4 -llua5.4 && ./readnum
1.0 2.5 -3.0 400.0
false	bad.txt: item 3 is not a number
false	cannot open missing.txt
after 1000 failures, before a collection: 240 live
after a full collection: 0 live
```

Before the collection, the boxes of failed calls are garbage that has not been collected yet, so the counter is not zero; after a full collection, every file and array has been released. On success, the function releases at once rather than waiting for the collector, which matters for files: a program that reads many files in a loop would otherwise run out of file descriptors long before the collector felt any memory pressure.

2. `__eq` and `__lt` added to the binding of Section 9.4:

```c
static int entity_eq(lua_State *L) {
  lua_pushboolean(L, check(L, 1)->id == check(L, 2)->id);
  return 1;
}

static int entity_lt(lua_State *L) {
  lua_pushboolean(L, check(L, 1)->id < check(L, 2)->id);
  return 1;
}
/* in luaopen_entity: */
  lua_pushcfunction(L, entity_eq);       lua_setfield(L, -2, "__eq");
  lua_pushcfunction(L, entity_lt);       lua_setfield(L, -2, "__lt");
```

```lua
-- Exercise 9.2: comparing entities.
local Entity = require("entity")
local a, b = Entity(0, 0), Entity(5, 5)
local a_again = a
print("a == a_again:", a == a_again)              -- same userdata: __eq not even called
print("a == b:", a == b, "a < b:", a < b, "b <= a:", b <= a)
-- table.sort needs only <, so __lt is enough to sort. (b <= a above worked only because
-- this Lua 5.4 build has LUA_COMPAT_5_3, which computes it as not (a < b). Lua 5.5, and
-- 5.4 built without that option, raise an error instead: define __le too if scripts use <=.)
local list = { b, a }
table.sort(list)
print("sorted ids:", list[1].id, list[2].id)
-- Against a table:
local t = { id = a.id }
print("a == t:", a == t)                          -- different types: false, no __eq call
print("a < t:", pcall(function() return a < t end))
```

```text
$ gcc -O2 -Wall -o host host.c entity.c -I/usr/include/lua5.4 -llua5.4 && ./host compare.lua
a == a_again:	true
a == b:	false	a < b:	true	b <= a:	false
sorted ids:	1	2
a == t:	false
a < t:	false	compare.lua:16: bad argument #2 to 'lt' (lantern.Entity expected, got table)
  [C] entity 2 released
  [C] entity 1 released
```

Comparing an entity with a table for equality gives `false` without calling `__eq` at all: Lua calls `__eq` only when both operands are tables or both are full userdata. Ordering is different. For `<`, Lua looks for `__lt` in the first operand and then the second, finds the entity's, and calls it with the table as the second argument; `check` then raises a clear argument error. That is the behaviour you want. A `__lt` that returned `false` for foreign types would make `table.sort` see an inconsistent order and could raise "invalid order function for sorting" far away from the real mistake.

3. `after` now returns an integer handle that is never reused, and `cancel` releases the reference if the timer is still pending:

```c
/* timers.c: Exercise 9.3. The refs.c timer service with handles and cancel(). */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_TIMERS 16
typedef struct { int ref; lua_Integer handle; double due; } Timer;
typedef struct { Timer timers[MAX_TIMERS]; int count; lua_Integer next; double now; } Service;

static Service *service(lua_State *L) { return lua_touserdata(L, lua_upvalueindex(1)); }

static int after(lua_State *L) {                 /* handle = after(seconds, f) */
  Service *s = service(L);
  double delay = luaL_checknumber(L, 1);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  luaL_argcheck(L, s->count < MAX_TIMERS, 1, "too many timers");
  lua_settop(L, 2);
  int ref = luaL_ref(L, LUA_REGISTRYINDEX);
  lua_Integer h = ++s->next;                     /* never reused, unlike a ref or a slot */
  s->timers[s->count++] = (Timer){ ref, h, s->now + delay };
  lua_pushinteger(L, h);
  return 1;
}

static int cancel(lua_State *L) {                /* ok = cancel(handle) */
  Service *s = service(L);
  lua_Integer h = luaL_checkinteger(L, 1);
  for (int i = 0; i < s->count; i++) {
    if (s->timers[i].handle == h) {
      luaL_unref(L, LUA_REGISTRYINDEX, s->timers[i].ref);
      s->timers[i] = s->timers[--s->count];
      lua_pushboolean(L, 1);
      return 1;
    }
  }
  lua_pushboolean(L, 0);                         /* fired, cancelled or never existed */
  return 1;
}

static void advance(lua_State *L, Service *s, double dt) {
  s->now += dt;
  for (int i = 0; i < s->count; ) {
    if (s->timers[i].due <= s->now + 1e-9) {
      int ref = s->timers[i].ref;
      s->timers[i] = s->timers[--s->count];     /* removed before the call, so a callback */
      lua_rawgeti(L, LUA_REGISTRYINDEX, ref);   /* that cancels itself finds nothing */
      luaL_unref(L, LUA_REGISTRYINDEX, ref);
      lua_pushnumber(L, s->now);
      if (lua_pcall(L, 1, 0, 0) != LUA_OK) {
        fprintf(stderr, "timer error: %s\n", lua_tostring(L, -1));
        lua_pop(L, 1);
      }
      i = 0;                                     /* a callback may have changed the list */
    } else i++;
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  Service *s = lua_newuserdatauv(L, sizeof(Service), 0);
  s->count = 0; s->next = 0; s->now = 0;
  lua_pushvalue(L, -1); lua_pushcclosure(L, after, 1);  lua_setglobal(L, "after");
  lua_pushvalue(L, -1); lua_pushcclosure(L, cancel, 1); lua_setglobal(L, "cancel");
  lua_setfield(L, LUA_REGISTRYINDEX, "timer.service");
  if (luaL_dostring(L,
      "local a = after(0.2, function(t) print('a fired', t) end)\n"
      "local b = after(0.3, function(t) print('b fired (should not happen)') end)\n"
      "print('cancel b:', cancel(b), 'again:', cancel(b))\n"
      "local self_h\n"
      "self_h = after(0.1, function(t) print('c fired, cancels itself:', cancel(self_h)) end)\n"
      "after(0.4, function() print('cancel a after it fired:', cancel(a)) end)\n"
      "print('cancel unknown handle:', cancel(999))") != LUA_OK)
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
  for (int frame = 0; frame < 5; frame++) advance(L, s, 0.1);
  printf("timers left: %d\n", s->count);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o timers timers.c -I/usr/include/lua5.4 -llua5.4 && ./timers
cancel b:	true	again:	false
cancel unknown handle:	false
c fired, cancels itself:	false
a fired	0.2
cancel a after it fired:	false
timers left: 0
```

An integer handle is safer than a light userdata pointing into the timer array (slots move when timers are removed) and safer than returning the registry reference itself (references are reused after `luaL_unref`, so a stale handle could cancel someone else's timer). Because the timer is removed before its callback runs, cancelling a timer that has fired, including from inside its own callback, finds nothing and returns `false`. The loop in `advance` restarts after each callback, since a callback may add or cancel timers and so reorder the array.

4. `wait` yields with a continuation, so that when the host resumes the thread, `wait` can return a value computed at that moment, the time actually slept. Everything the continuation needs (here, the start time) must be on the thread's stack, since the C frame of `l_wait` is gone after the yield:

```c
/* yieldk.c: Exercise 9.4. wait(seconds) yields with lua_yieldk; when the host
   resumes the thread, the continuation returns the time actually slept. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static double now = 0.0;                    /* the host's clock, advanced by the loop */

typedef struct { lua_State *co; int ref; double wake; const char *name; int done; } Task;

static int wait_k(lua_State *L, int status, lua_KContext ctx) {
  (void)status;
  double start = *(double *)lua_touserdata(L, (int)ctx);  /* saved on the thread's stack */
  lua_pushnumber(L, now - start);                         /* result of wait() */
  return 1;
}

static int l_wait(lua_State *L) {
  double secs = luaL_checknumber(L, 1);
  luaL_argcheck(L, secs >= 0, 1, "negative wait");
  /* The C frame is gone after the yield, so any state the continuation needs must
     live on the Lua stack (or in ctx). We keep the start time in a small userdata. */
  double *start = lua_newuserdatauv(L, sizeof(double), 0);
  *start = now;
  int slot = lua_gettop(L);
  lua_pushnumber(L, now + secs);                          /* tell the host when to wake us */
  return lua_yieldk(L, 1, (lua_KContext)slot, wait_k);
}

static const char *scripts[3][2] = {
  { "fast",   "for i = 1, 3 do print(('  t=%.1f fast  %d'):format(clock(), i)); wait(0.2) end" },
  { "slow",   "for i = 1, 2 do print(('  t=%.1f slow  %d'):format(clock(), i))\n"
              "  local slept = wait(0.5); print(('  slow slept %.1f'):format(slept)) end" },
  { "once",   "print(('  t=%.1f once  waits 0.3'):format(clock())); wait(0.3); print('  once done')" },
};

static int l_clock(lua_State *L) { lua_pushnumber(L, now); return 1; }

static void resume(lua_State *L, Task *t) {
  int nres;
  int st = lua_resume(t->co, L, 0, &nres);
  if (st == LUA_YIELD) {
    t->wake = lua_tonumber(t->co, -1);
    lua_pop(t->co, nres);
  } else {
    if (st != LUA_OK) fprintf(stderr, "%s: %s\n", t->name, lua_tostring(t->co, -1));
    t->done = 1;
    luaL_unref(L, LUA_REGISTRYINDEX, t->ref);  /* let the thread be collected */
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "wait", l_wait);
  lua_register(L, "clock", l_clock);
  Task tasks[3];
  for (int i = 0; i < 3; i++) {
    tasks[i].co = lua_newthread(L);
    tasks[i].ref = luaL_ref(L, LUA_REGISTRYINDEX);       /* keep the thread alive */
    tasks[i].name = scripts[i][0];
    tasks[i].done = 0;
    tasks[i].wake = 0.0;
    if (luaL_loadstring(tasks[i].co, scripts[i][1]) != LUA_OK) {
      fprintf(stderr, "%s\n", lua_tostring(tasks[i].co, -1));
      return 1;
    }
  }
  for (int frame = 0; frame <= 12; frame++, now = frame * 0.1) {
    for (int i = 0; i < 3; i++)
      if (!tasks[i].done && tasks[i].wake <= now + 1e-9) resume(L, &tasks[i]);
  }
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o yieldk yieldk.c -I/usr/include/lua5.4 -llua5.4 && ./yieldk
  t=0.0 fast  1
  t=0.0 slow  1
  t=0.0 once  waits 0.3
  t=0.2 fast  2
  once done
  t=0.4 fast  3
  slow slept 0.5
  t=0.5 slow  2
  slow slept 0.5
```

A plain `lua_yield` would be enough if `wait` returned nothing; Chapter 14's `cwait.c` does exactly that. The continuation earns its place when the C function has work left to do after the resume: return a result, check a cancellation flag, or loop and yield again.

5. The version macros of Section 9.8, plus a warning function that keeps its state (on or off, in the middle of a multi-part message, the script's name) in the `ud` pointer:

```c
/* host2.c: Exercise 9.5. One host for Lua 5.4 and 5.5, with a warning function
   that prefixes each warning with the script's name. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#if LUA_VERSION_NUM >= 505
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud), luaL_makeseed(NULL))
#  define lantern_closethread(co, from)  lua_closethread((co), (from))
#elif LUA_VERSION_NUM == 504
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud))
#  if LUA_VERSION_RELEASE_NUM >= 50406
#    define lantern_closethread(co, from)  lua_closethread((co), (from))
#  else
#    define lantern_closethread(co, from)  lua_resetthread(co)
#  endif
#else
#  error "this host needs Lua 5.4 or 5.5"
#endif

static void *alloc(void *ud, void *p, size_t osize, size_t nsize) {
  (void)ud; (void)osize;
  if (nsize == 0) { free(p); return NULL; }
  return realloc(p, nsize);
}

/* Warning state: the script name, whether warnings are on, and whether we are in
   the middle of a multi-part message (lua_warning with tocont = 1). */
typedef struct { const char *script; int on; int midline; } WarnState;

static void warnf(void *ud, const char *msg, int tocont) {
  WarnState *w = ud;
  if (!w->midline && msg[0] == '@') {          /* control message: "@on" / "@off" */
    if (strcmp(msg, "@on") == 0) w->on = 1;
    else if (strcmp(msg, "@off") == 0) w->on = 0;
    return;
  }
  if (!w->on) { w->midline = tocont; return; }
  if (!w->midline) fprintf(stdout, "[%s] warning: ", w->script);
  fputs(msg, stdout);
  if (!tocont) fputc('\n', stdout);
  w->midline = tocont;
}

int main(int argc, char **argv) {
  const char *script = argc > 1 ? argv[1] : "script.lua";
  lua_State *L = lantern_newstate(alloc, NULL);
  if (!L) return 1;
  luaL_openlibs(L);
  WarnState w = { script, 1, 0 };              /* on from the start, in both versions */
  lua_setwarnf(L, warnf, &w);
  printf("%s host\n", LUA_RELEASE);
  if (luaL_dofile(L, script) != LUA_OK) {
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return 1;
  }
  lua_close(L);
  return 0;
}
```

```lua
warn("first ", "warning, in ", "three parts")
warn("@off")
warn("this one is hidden")
warn("@on")
setmetatable({}, { __gc = function() error("finalizer failed") end })
collectgarbage()                  -- the failed finalizer is reported as a warning
print("script finished")
```

```text
$ gcc -O2 -Wall -o host2 host2.c -I/usr/include/lua5.4 -llua5.4 && ./host2 warns.lua
Lua 5.4.6 host
[warns.lua] warning: first warning, in three parts
[warns.lua] warning: error in __gc (warns.lua:5: finalizer failed)
script finished
```

Against the Lua 5.5.1 headers (here in `lua-5.5.1/src`), the same file compiles without warnings, and the preprocessor picks the three-argument `lua_newstate`:

```text
$ gcc -Wall -fsyntax-only -Ilua-5.5.1/src host2.c && echo "host2.c: no errors, no warnings" && gcc -E -P -Ilua-5.5.1/src host2.c | tr -s ' \n' ' ' | grep -o 'L = lua_newstate([^;]*'
host2.c: no errors, no warnings
L = lua_newstate((alloc), (((void *)0)), luaL_makeseed(((void *)0)))
```

**Not run on 5.5:** no Lua 5.5 library was available to link against here, so the 5.5 build was checked by compiling only. The warning function has to handle three details: control messages (`@on`, `@off`) arrive as single, complete messages; a warning made of several pieces (`warn("a", "b")`) arrives as several calls with `tocont` set on all but the last, so the prefix must be printed only at the start; and the function is shared by every warning in the state, including the "error in __gc" reports that Lua itself emits.

## Chapter 10

Exercises 1, 3, 4 and 5 change only the boot module, so one new version, `boot2.lua`, answers them together, and a small driver plays the part of the C host. Exercise 2 needs the C side as well.

```lua
-- boot2.lua: Lantern's boot module with the Chapter 10 exercises added:
-- migrate on reload (10.1), owner tracking for per-script budgets (10.2),
-- an event API (10.3), and dependency-ordered reloads (10.4).
local lantern = {}
local scripts = {}      -- name -> { module, failures, disabled, gen }
local entities = {}     -- list of { id = n, script = name, state = table }
local handlers = {}     -- event -> list of { script = name, gen = n, f = function }
local deps = {}         -- name -> set of script names it uses
local next_id, next_gen = 1, 1

lantern.verbose = true
local function log(fmt, ...)
  if lantern.verbose then io.write("  [lantern] ", string.format(fmt, ...), "\n") end
end

-- 10.2: tell the host whose code is running, if the host offers the hook.
local set_owner = rawget(_G, "lantern_set_owner") or function() end
local function as(name, f, ...)
  set_owner(name)
  local r = table.pack(xpcall(f, function(m) return debug.traceback(tostring(m), 2) end, ...))
  set_owner(nil)
  return table.unpack(r, 1, r.n)
end

local api = { math = math, string = string, table = table, pairs = pairs,
              ipairs = ipairs, tostring = tostring, type = type, error = error }
function api.say(...) io.write("  [script] ", table.concat({ ... }, " "), "\n") end

local load_module                                 -- defined below; use() needs it

-- Each script gets its own environment, so `on` and `use` know who is calling.
local function make_env(name, gen)
  local env = {}
  function env.on(event, f)                       -- 10.3
    local list = handlers[event] or {}
    handlers[event] = list
    list[#list + 1] = { script = name, gen = gen, f = f }
  end
  function env.use(lib)                           -- 10.4: a shared library script
    deps[name] = deps[name] or {}
    deps[name][lib] = true
    local s = scripts[lib]
    if not s then
      local mod, err = load_module(lib)
      if not mod then error("cannot use " .. lib .. ": " .. err, 2) end
      s = mod
    end
    return s.module
  end
  return setmetatable(env, { __index = api })
end

local function drop_handlers(name, keep)          -- remove a script's handlers, except gen keep
  for _, list in pairs(handlers) do
    for i = #list, 1, -1 do
      if list[i].script == name and list[i].gen ~= keep then table.remove(list, i) end
    end
  end
end

-- Load (or reload) a script. Returns the record; on failure, removes whatever the
-- half-loaded chunk registered and returns nil, err.
function load_module(name)
  local gen = next_gen; next_gen = next_gen + 1
  local path = "scripts/" .. name .. ".lua"
  local chunk, err = loadfile(path, "t", make_env(name, gen))
  local ok, mod = false, err
  if chunk then ok, mod = as(name, chunk) end
  if ok and type(mod) ~= "table" then ok, mod = false, path .. ": a script must return a table" end
  if not ok then                                  -- forget what the broken chunk registered
    for _, list in pairs(handlers) do
      for i = #list, 1, -1 do if list[i].gen == gen then table.remove(list, i) end end
    end
    return nil, mod
  end
  local s = scripts[name] or { failures = 0 }
  s.module, s.gen = mod, gen
  scripts[name] = s
  return s
end

function lantern.spawn(name)
  local s = scripts[name]
  if not s then
    local err
    s, err = load_module(name)
    if not s then log("cannot load %s: %s", name, err); return nil end
  end
  local e = { id = next_id, script = name, state = {} }
  next_id = next_id + 1
  if s.module.init then as(name, s.module.init, e.state) end
  entities[#entities + 1] = e
  return e.id
end

local function copy(t) local c = {}; for k, v in pairs(t) do c[k] = v end; return c end

-- 10.1: reload with migration. States are migrated on copies and committed only if
-- every migration succeeds, so a failing migrate leaves the old code and states alone.
function lantern.reload(name)
  local s = scripts[name]
  if not s then return end
  local old_mod, old_gen = s.module, s.gen
  local new, err = load_module(name)
  if not new then log("reload of %s rejected, old version kept: %s", name, err); return end
  local mod = new.module
  if mod.version ~= old_mod.version and mod.migrate then
    local migrated = {}
    for _, e in ipairs(entities) do
      if e.script == name then
        local st = copy(e.state)
        local ok, merr = as(name, mod.migrate, st, old_mod.version)
        if not ok then
          s.module, s.gen = old_mod, old_gen          -- roll back
          drop_handlers(name, old_gen)
          log("migration of %s failed, old version kept: %s", name, merr:match("^[^\n]*"))
          return
        end
        migrated[e] = st
      end
    end
    for e, st in pairs(migrated) do e.state = st end
    log("migrated %s from version %s to %s", name, tostring(old_mod.version), tostring(mod.version))
  end
  drop_handlers(name, new.gen)                    -- 10.3: old version's handlers go
  s.failures, s.disabled = 0, false
  log("reloaded %s", name)
end

-- 10.4: reload a list of changed files in dependency order. Every script that uses a
-- changed one is reloaded too, after it, because it holds the old module table.
function lantern.reload_changed(changed)
  local need = {}
  local function mark(n)
    if need[n] then return end
    need[n] = true
    for user, used in pairs(deps) do if used[n] then mark(user) end end
  end
  for _, n in ipairs(changed) do mark(n) end
  local order, state = {}, {}
  local function visit(n)                         -- depth-first: dependencies first
    if state[n] == "done" then return end
    if state[n] == "visiting" then error("dependency cycle through " .. n) end
    state[n] = "visiting"
    for d in pairs(deps[n] or {}) do if need[d] then visit(d) end end
    state[n] = "done"
    order[#order + 1] = n
  end
  local names = {}
  for n in pairs(need) do names[#names + 1] = n end
  table.sort(names)                               -- deterministic order among equals
  for _, n in ipairs(names) do visit(n) end
  for _, n in ipairs(order) do lantern.reload(n) end
  return order
end

local function quarantine(name, why)
  scripts[name].disabled = true
  for i = #entities, 1, -1 do
    if entities[i].script == name then table.remove(entities, i) end
  end
  drop_handlers(name, nil)                        -- 10.3: and its handlers
  log("script %s disabled: %s", name, why)
end

local function failed(name, id, err)
  local s = scripts[name]
  s.failures = s.failures + 1
  local first = tostring(err):match("^[^\n]*")
  if first == "not enough memory" or s.failures >= 3 then quarantine(name, first); return true end
  log("error in %s (%s), failure %d of 3: %s", name, id, s.failures, first)
end

function lantern.update(dt)
  local quarantined = false
  for i = 1, #entities do
    local e = entities[i]
    local s = e and scripts[e.script]
    if s and not s.disabled and s.module.update then
      local ok, err = as(e.script, s.module.update, e.state, dt)
      if not ok and failed(e.script, "entity " .. e.id, err) then quarantined = true end
    end
  end
  if quarantined then collectgarbage() end
end

-- 10.3: the host calls emit; handlers run protected and count as their script's failures.
function lantern.emit(event, payload)
  local list = handlers[event]
  if not list then return 0 end
  local snapshot = { table.unpack(list) }          -- handlers may (un)register while we run
  for _, h in ipairs(snapshot) do
    if not scripts[h.script].disabled then
      local ok, err = as(h.script, h.f, payload)
      if not ok then failed(h.script, "on " .. event, err) end
    end
  end
  return #snapshot
end

function lantern.handler_count()
  local n = 0
  for _, list in pairs(handlers) do n = n + #list end
  return n
end

function lantern.report()
  local parts = {}
  for _, e in ipairs(entities) do
    local extra = {}
    for k, v in pairs(e.state) do
      if type(v) ~= "table" then extra[#extra + 1] = k .. "=" .. tostring(v) end
    end
    table.sort(extra)
    parts[#parts + 1] = string.format("%s#%d(%s)", e.script, e.id, table.concat(extra, ","))
  end
  return table.concat(parts, " ")
end

return lantern
```

The design decisions behind it:

1. **Migration (10.1).** `reload` loads the new version first, and only then, if `version` changed and the module exports `migrate`, migrates each entity's state. It migrates *copies* and swaps them in only when every migration succeeded, so a migration that fails halfway leaves the old code and every old state exactly as they were. Without the copies, a failure on the third entity would leave two entities in the new format running old code.
2. **Events (10.3).** Each script gets its own environment table, which holds its own `on` (and `use`), so a handler is recorded with the name of the script that registered it and the *generation* (load number) of the code that did. A successful reload drops the handlers of older generations; a rejected reload drops the handlers that the broken chunk registered before it failed; quarantine drops all of a script's handlers. `emit` runs handlers under the same protection and failure counting as `update`, and walks a snapshot of the list, because a handler may register or remove handlers while it runs.
3. **Dependency order (10.4).** A script that calls `use("util")` keeps the module table it received, so reloading `util` alone would leave it calling the old functions. `reload_changed` therefore reloads every script that depends, directly or not, on a changed one, in dependency order (a depth-first topological sort, which also detects cycles).

The driver writes the scripts, then calls the boot module as the host would:

```lua
-- run10.lua: drives boot2.lua the way the C host would, for Exercises 10.1, 10.3-10.5.
local function write(name, text)
  local f = assert(io.open("scripts/" .. name .. ".lua", "w")); f:write(text); f:close()
end
os.execute("mkdir -p scripts")
local lantern = dofile("boot2.lua")

print("-- 10.1 migrate")
write("walker", [[
local M = { version = 1 }
function M.init(s) s.pos = 0 end
function M.update(s) s.pos = s.pos + 1 end
return M]])
lantern.spawn("walker"); lantern.spawn("walker")
lantern.update(1); lantern.update(1)
print(lantern.report())
write("walker", [[
local M = { version = 2 }
function M.migrate(s, old) s.x, s.pos = s.pos * 10, nil end   -- pos renamed x, new units
function M.update(s) s.x = s.x + 10 end
return M]])
lantern.reload("walker"); lantern.update(1)
print(lantern.report())
write("walker", [[
local M = { version = 3 }
function M.migrate(s) error("bad migration") end
function M.update(s) s.x = -1 end
return M]])
lantern.reload("walker"); lantern.update(1)
print(lantern.report())

print("-- 10.3 events")
write("door", [[
local M = {}
on("button", function(p) say("door opens for", p.who) end)
function M.update() end
return M]])
write("flaky", [[
local M = {}
on("button", function() error("handler bug") end)
function M.update() end
return M]])
lantern.spawn("door"); lantern.spawn("flaky")
print("handlers:", lantern.handler_count())
for i = 1, 3 do lantern.emit("button", { who = "player" .. i }) end
print("handlers after flaky was quarantined:", lantern.handler_count())
write("door", [[
local M = {}
on("button", function(p) say("door v2 opens for", p.who) end)
function M.update() end
return M]])
lantern.reload("door")
print("handlers after reloading door:", lantern.handler_count())
lantern.emit("button", { who = "player4" })
write("door", "on('button', function() end) return 42")   -- broken: registers, then fails
lantern.reload("door")
print("handlers after a rejected reload:", lantern.handler_count())

print("-- 10.4 dependency order")
write("util", "return { version = 1, step = function() return 1 end }")
write("ai", [[
local util = use("util")
local M = {}
function M.init(s) s.v = 0 end
function M.update(s) s.v = s.v + util.step() end
return M]])
write("boss", [[
local ai = use("ai")
local M = {}
function M.update() end
return M]])
lantern.spawn("ai"); lantern.spawn("boss")
lantern.update(1)
write("util", "return { version = 2, step = function() return 100 end }")
print("reload order:", table.concat(lantern.reload_changed({ "util" }), " -> "))
lantern.update(1)
print(lantern.report():match("ai#%d+%b()"))

print("-- 10.5 reload 1000 times")
write("door", [[
local M = {}
local big = string.rep("door data ", 1000)       -- 10 KB per loaded version
on("button", function(p) return #big end)
function M.update() end
return M]])
lantern.reload("door")
lantern.verbose = false
collectgarbage(); collectgarbage()
local before = collectgarbage("count")
for _ = 1, 1000 do lantern.reload("door") end
collectgarbage(); collectgarbage()
print(string.format("heap change after 1000 reloads: %.1f KB, handlers: %d",
  collectgarbage("count") - before, lantern.handler_count()))
```

Output (Lua 5.5):

```text
-- 10.1 migrate
walker#1(pos=2) walker#2(pos=2)
  [lantern] migrated walker from version 1 to 2
  [lantern] reloaded walker
walker#1(x=30) walker#2(x=30)
  [lantern] migration of walker failed, old version kept: scripts/walker.lua:2: bad migration
walker#1(x=40) walker#2(x=40)
-- 10.3 events
handlers:	2
  [script] door opens for player1
  [lantern] error in flaky (on button), failure 1 of 3: scripts/flaky.lua:2: handler bug
  [script] door opens for player2
  [lantern] error in flaky (on button), failure 2 of 3: scripts/flaky.lua:2: handler bug
  [script] door opens for player3
  [lantern] script flaky disabled: scripts/flaky.lua:2: handler bug
handlers after flaky was quarantined:	1
  [lantern] reloaded door
handlers after reloading door:	1
  [script] door v2 opens for player4
  [lantern] reload of door rejected, old version kept: scripts/door.lua: a script must return a table
handlers after a rejected reload:	1
-- 10.4 dependency order
  [lantern] reloaded util
  [lantern] reloaded ai
  [lantern] reloaded boss
reload order:	util -> ai -> boss
ai#5(v=101)
-- 10.5 reload 1000 times
  [lantern] reloaded door
heap change after 1000 reloads: -0.2 KB, handlers: 1
```

The migration renamed `pos` to `x` and changed its units in both entities; the third version's migration failed, and both entities kept their migrated state and the version 2 code (their `x` went on growing by 10). The flaky handler was quarantined after three failures and its registration went with it; reloading `door` replaced its handler rather than adding a second one, and the rejected reload left the count at 1. Changing `util` reloaded `ai` and `boss` after it, and `ai` now uses the new `step`.

**10.5.** The last block of the driver is the test: 1,000 reloads of a script that registers a handler and holds a 10 KB string, followed by a full collection. The heap is back where it started, within a fraction of a kilobyte, and there is still exactly one handler. Had the old handlers survived, each would have kept its version's string alive through its closure, about 10 MB after 1,000 reloads; that is the leak this test is designed to catch, and it belongs in the test suite of any host with hot reload.

**10.2.** A per-script budget needs to know, for every block, which script allocated it, because blocks are freed later by the collector while some other script, or the host, is running. The allocator below puts a small header in front of each block recording its size and owner; `lantern_set_owner`, called by `boot2.lua` around every script call (the `as` helper), selects the owner for new blocks:

```c
/* owners.c: Exercise 10.2. Per-script memory budgets. Every block carries a
   small header naming the script that allocated it, so a block freed later,
   by the collector, while another script runs, is still charged correctly. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_OWNERS 16
typedef struct { char name[32]; size_t used, peak, limit; } Owner;
typedef struct { Owner owners[MAX_OWNERS]; int count, current; } Budget;

/* The header keeps blocks aligned like malloc's own result. */
typedef union { struct { size_t size; int owner; } h; max_align_t align; } Header;

static void *owner_alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Budget *b = ud;
  (void)osize;                                   /* the header knows the real size */
  Header *old = ptr ? (Header *)ptr - 1 : NULL;
  int who = old ? old->h.owner : b->current;     /* a block stays charged to its creator */
  Owner *o = &b->owners[who];
  size_t before = old ? old->h.size : 0;
  if (nsize == 0) { o->used -= before; free(old); return NULL; }
  if (nsize > before && o->limit && o->used + (nsize - before) > o->limit)
    return NULL;                                 /* this script is over its own budget */
  Header *n = realloc(old, sizeof(Header) + nsize);
  if (!n) return NULL;
  n->h.size = nsize; n->h.owner = who;
  o->used = o->used - before + nsize;
  if (o->used > o->peak) o->peak = o->used;
  return n + 1;
}

static int find_owner(Budget *b, const char *name) {
  for (int i = 0; i < b->count; i++) if (strcmp(b->owners[i].name, name) == 0) return i;
  if (b->count == MAX_OWNERS) return 0;          /* table full: charge the host */
  Owner *o = &b->owners[b->count];
  snprintf(o->name, sizeof o->name, "%s", name);
  o->used = o->peak = 0;
  o->limit = 512 * 1024;                         /* 512 KB per script */
  return b->count++;
}

/* lantern_set_owner(name) before a script call, lantern_set_owner(nil) after. */
static int set_owner(lua_State *L) {
  Budget *b = lua_touserdata(L, lua_upvalueindex(1));
  b->current = lua_isnoneornil(L, 1) ? 0 : find_owner(b, luaL_checkstring(L, 1));
  return 0;
}

static void write_file(const char *path, const char *text) {
  FILE *f = fopen(path, "w");
  if (f) { fputs(text, f); fclose(f); }
}

int main(void) {
  static Budget budget;                          /* owner 0 is the host and boot module */
  snprintf(budget.owners[0].name, sizeof budget.owners[0].name, "(host)");
  budget.count = 1;
  lua_State *L = lua_newstate(owner_alloc, &budget);
  luaL_openlibs(L);
  lua_pushlightuserdata(L, &budget);
  lua_pushcclosure(L, set_owner, 1);
  lua_setglobal(L, "lantern_set_owner");

  write_file("scripts/mover.lua",
    "local M = {}\nfunction M.init(s) s.x = 0 end\n"
    "function M.update(s) s.x = s.x + 1 end\nreturn M\n");
  write_file("scripts/cache.lua",                /* grows to about 200 KB, then stops */
    "local M = {}\nfunction M.init(s) s.t = {} end\n"
    "function M.update(s) if #s.t < 4 then s.t[#s.t + 1] = string.rep('c', 50000) end end\n"
    "return M\n");
  write_file("scripts/hog.lua",                  /* grows without limit */
    "local M = {}\nfunction M.init(s) s.junk = {} end\n"
    "function M.update(s) s.junk[#s.junk + 1] = string.rep('x', 100000) end\nreturn M\n");

  if (luaL_dofile(L, "boot2.lua") != LUA_OK) { fprintf(stderr, "%s\n", lua_tostring(L, -1)); return 1; }
  int boot = luaL_ref(L, LUA_REGISTRYINDEX);
  const char *names[] = { "mover", "cache", "hog" };
  for (int i = 0; i < 3; i++) {
    lua_rawgeti(L, LUA_REGISTRYINDEX, boot);
    lua_getfield(L, -1, "spawn"); lua_pushstring(L, names[i]); lua_call(L, 1, 0);
    lua_pop(L, 1);
  }
  for (int frame = 1; frame <= 8; frame++) {
    lua_rawgeti(L, LUA_REGISTRYINDEX, boot);
    lua_getfield(L, -1, "update"); lua_pushnumber(L, 1.0 / 60);
    if (lua_pcall(L, 1, 0, 0) != LUA_OK) { printf("update: %s\n", lua_tostring(L, -1)); lua_pop(L, 1); }
    lua_pop(L, 1);
  }
  lua_gc(L, LUA_GCCOLLECT, 0);
  printf("%-8s %10s %10s %10s\n", "owner", "now KB", "peak KB", "limit KB");
  for (int i = 0; i < budget.count; i++) {
    Owner *o = &budget.owners[i];
    printf("%-8s %10zu %10zu %10s\n", o->name, o->used / 1024, o->peak / 1024,
           o->limit ? "512" : "none");
  }
  lua_close(L);
  size_t left = 0;
  for (int i = 0; i < budget.count; i++) left += budget.owners[i].used;
  printf("after lua_close: %zu bytes still charged\n", left);
  return 0;
}
```

```text
$ mkdir -p scripts && gcc -O2 -Wall -o owners owners.c -I/usr/include/lua5.4 -llua5.4 && ./owners
  [lantern] script hog disabled: not enough memory
owner        now KB    peak KB   limit KB
(host)           43         55       none
mover             0          0        512
cache           196        245        512
hog               0        489        512
after lua_close: 0 bytes still charged
```

`hog` hit its own 512 KB limit and was quarantined, while `cache`, which also allocated a few hundred kilobytes, ran untouched; with Chapter 10's single shared budget, `hog` could just as well have made `cache`'s next allocation fail. Two limitations are worth knowing. Short strings are interned, so a string that two scripts both create is charged to whichever created it first. And a block keeps its first owner when it grows, so a table created by the boot module (such as an entity's state table) is charged to the host even when a script fills it; this is why `mover` shows nothing. The header costs 32 bytes per block on a typical 64-bit system (the size of `max_align_t`, which keeps the blocks correctly aligned), which for a state with many small objects is a large share of memory, so a production host would enable this accounting in development builds or only for untrusted scripts.

## Chapter 11

1. and 2. Both changes go into a copy of the sandbox, `sandbox2.lua`. The output budget is one more sticky stop:

```lua
  local max_output = opts.max_output or 64 * 1024            -- 11.1: bytes a run may print
  local out = opts.print or print
  -- ...
  -- Exercise 11.1: count what a script prints; passing the limit is a sticky stop
  -- like any other budget, so pcall cannot swallow it.
  local function s_print(...)
    local parts = pack(...)
    for i = 1, parts.n do parts[i] = tostring(parts[i]) end
    local line = table.concat(parts, "\t", 1, parts.n)
    box.printed = box.printed + #line + 1
    if box.printed > max_output then exceeded = "output"; error(EXCEEDED, 0) end
    out(line)
  end

  -- ... and in the hardened environment:
    for name, f in pairs(safe) do env.string[name] = f end   -- 11.2
    env.print = s_print                                    -- 11.1
```

For the pattern functions, the limits the exercise asks for (subjects of at most 10,000 bytes, at most three `-` or `*` quantifiers) are not enough on their own: `c_atomic.lua`'s pattern `'.-.-.-b'` has exactly three quantifiers on a 300-byte subject, passes both rules, and still blocks for seconds, as Section 11.6 measured. The cost of a pattern grows like a power of the subject length, one power per quantifier, so the solution adds a third rule that bounds that estimate. The wrappers are installed both in the environment's `string` table and in the guarded string metatable, because `("a"):find(p)` goes through the metatable:

```lua
-- Exercise 11.2: pattern functions run in C, where no hook can stop them, so refuse
-- calls whose worst case is too slow. Each quantifier (*, +, -) can add a level of
-- backtracking, and an unanchored pattern is tried at every start position, so the
-- worst case grows like n^(k+1) for k quantifiers on n bytes (n^k when anchored).
local MAX_SUBJECT, MAX_QUANT, MAX_COST = 10000, 3, 1e8
local function quantifiers(p)
  local k, i, n = 0, 1, #p
  while i <= n do
    local c = p:sub(i, i)
    if c == "%" then i = i + 2                          -- escaped character: not special
    elseif c == "[" then                                -- skip a set: '-' there is a range
      i = i + 1
      if p:sub(i, i) == "^" then i = i + 1 end
      if p:sub(i, i) == "]" then i = i + 1 end
      while i <= n and p:sub(i, i) ~= "]" do
        if p:sub(i, i) == "%" then i = i + 1 end
        i = i + 1
      end
      i = i + 1
    else
      if (c == "*" or c == "+" or c == "-") and i > 1 then k = k + 1 end
      i = i + 1
    end
  end
  return k
end
local function check_pattern(fname, s, p, plain)
  s, p = tostring(s), tostring(p)
  if #s > MAX_SUBJECT then error(fname .. ": subject longer than " .. MAX_SUBJECT .. " bytes", 3) end
  if plain then return end
  local k = quantifiers(p)
  if k > MAX_QUANT then error(fname .. ": pattern has more than " .. MAX_QUANT .. " quantifiers", 3) end
  local cost = (#s) ^ (p:sub(1, 1) == "^" and k or k + 1)   -- (#s)^k: # binds looser than ^
  if cost > MAX_COST then error(fname .. ": pattern too costly for a subject this long", 3) end
end
local real = { find = string.find, match = string.match, gmatch = string.gmatch, gsub = string.gsub }
local safe = {
  find = function(s, p, init, plain) check_pattern("find", s, p, plain); return real.find(s, p, init, plain) end,
  match = function(s, p, init) check_pattern("match", s, p); return real.match(s, p, init) end,
  gmatch = function(s, p, init) check_pattern("gmatch", s, p); return real.gmatch(s, p, init) end,
  gsub = function(s, p, r, n) check_pattern("gsub", s, p); return real.gsub(s, p, r, n) end,
}

-- in lock_strings, after the guarded copy is made:
for name, f in pairs(safe) do guarded[name] = f end       -- 11.2: method calls too
```

```lua
-- Exercises 11.1 and 11.2 against the hardened sandbox.
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox2")
local lines = 0
local box = sandbox.new({ max_output = 200, print = function() lines = lines + 1 end })

print("11.1", box.run("for i = 1, 1e6 do print('spam', i) end"))
print("     lines that reached the host:", lines)
lines = 0
print("11.1", box.run([[
  for i = 1, 100 do pcall(print, ('x'):rep(50)) end   -- catching the stop does not help
  return 'not reached' ]]))
print("     lines that reached the host:", lines)

local function try(code, name)
  local t0 = os.clock()
  local ok, err = box.run(code, name)
  print(("11.2 %-10s %-5s %-62s %.2f s"):format(name, tostring(ok), tostring(err), os.clock() - t0))
end
try("return string.find(string.rep('a', 300), '.-.-.-b')", "c_atomic")
try("return ('a'):rep(300):find('.-.-.-b')", "method")
try("return string.match(('a'):rep(20000), 'a')", "long")
try("return ('k=v'):match('^(%w+)=(%w*)$')", "ordinary")
try("return (('  padded  '):gsub('^%s*(.-)%s*$', '%1'))", "trim")
try("return ('[a-z]-x'):find('[a-z-]+')", "set")
```

Output:

```text
11.1	false	output budget exceeded
     lines that reached the host:	26
11.1	false	output budget exceeded
     lines that reached the host:	3
11.2 c_atomic   false find: pattern too costly for a subject this long               0.00 s
11.2 method     false find: pattern too costly for a subject this long               0.00 s
11.2 long       false match: subject longer than 10000 bytes                         0.00 s
11.2 ordinary   true  k                                                              0.00 s
11.2 trim       true  padded                                                         0.00 s
11.2 set        true  2                                                              0.00 s
```

The second output test shows the budget is sticky: the script wraps each `print` in `pcall`, and the run still stops at the limit. With the cost rule, `c_atomic` is refused at once, through either calling style, while ordinary patterns (a key=value match, a trim, a set containing `-`) run normally. The counting function skips escaped characters and the contents of sets, where `-` means a range rather than a quantifier. The limit of 10^8 estimated steps is a policy choice: it allows a single-quantifier pattern over the full 10,000 bytes but refuses `'^%s*(.-)%s*$'` (a trim) on strings longer than about 450 bytes. A host that needs heavy text processing should offer its own functions written in C with explicit limits, or LPeg, whose matching can be bounded, rather than raise these limits.

3. The first script walks everything it can reach (fields, keys, metatables, and the string metatable) and vandalizes every table and replaces every function; the second, in another sandbox, looks for any trace:

```lua
-- Exercise 11.3: can a script in one sandbox change anything another sandbox sees?
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox2")
local a = sandbox.new({ instructions = 1e7 })
local b = sandbox.new({ instructions = 1e7 })

-- Script A walks every table it can reach (fields, keys, metatables, string metatable)
-- and vandalizes each one: a marker field, and every function replaced by a fake.
local vandal = [[
  local pairs, ipairs, rawget, rawset, getmetatable, type =   -- keep the real ones:
        pairs, ipairs, rawget, rawset, getmetatable, type     -- the walk replaces them
  local seen, tables, funcs = {}, 0, 0
  local function fake() return "pwned" end
  local function walk(t)
    if type(t) ~= "table" or seen[t] then return end
    seen[t] = true
    tables = tables + 1
    local mt = getmetatable(t)
    if type(mt) == "table" then walk(mt) end
    local keys = {}
    for k in pairs(t) do keys[#keys + 1] = k end
    for _, k in ipairs(keys) do
      local v = rawget(t, k)
      walk(k); walk(v)
      if type(v) == "function" then rawset(t, k, fake); funcs = funcs + 1 end
    end
    rawset(t, "__pwned", true)
  end
  walk(_G)
  walk(getmetatable(""))           -- false once strings are locked: nothing to walk
  return tables, funcs
]]

-- Script B looks for any trace of A in everything it can reach, and uses a few functions.
local inspector = [[
  local seen, marked = {}, 0
  local function walk(t)
    if type(t) ~= "table" or seen[t] then return end
    seen[t] = true
    if rawget(t, "__pwned") then marked = marked + 1 end
    local mt = getmetatable(t)
    if type(mt) == "table" then walk(mt) end
    for k, v in pairs(t) do walk(k); walk(v) end
  end
  walk(_G)
  return marked, string.upper("ok"), ("ok"):rep(2), math.max(1, 2), tostring(print):sub(1, 9)
]]

print("A vandalized (tables, functions):", select(2, a.run(vandal, "A")))
print("A's own world afterwards:", select(2, a.run("return string.upper('x')", "A2")))
print("B finds marked tables, then:", select(2, b.run(inspector, "B")))
print("host: ('abc'):upper() =", ("abc"):upper(), " string.upper =", string.upper("abc"))
```

Output (Lua 5.5):

```text
A vandalized (tables, functions):	7	82
A's own world afterwards:	pwned
B finds marked tables, then:	0	OK	okok	2	function:
host: ('abc'):upper() =	ABC	 string.upper =	ABC
```

The vandal reached seven tables (its environment and the library copies in it) and replaced every function in them, which broke its own sandbox for later runs, but the other sandbox found no marked table and its functions work, and so does the host. Isolation holds because `sandbox.new` gives every box its own copies of the library tables, the string metatable is locked (`getmetatable("")` returns `false`), and functions cannot be modified, only replaced in tables. The output also shows that a box's environment persists from one `run` to the next: if scripts from different authors share a box, the first can booby-trap the second, so give each script, or each author, its own box. (The function count differs between versions because their string and table libraries differ.)

4. A host that sets the hook in C, on a thread it creates for each script, and loads only the base, coroutine and string libraries:

```c
/* cbudget.c: Exercise 11.4. The instruction budget set from C with lua_sethook,
   in a state that never loads the debug library. */
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define STEP 1000
static long used, limit = 1000000;
static int exceeded;

static void hook(lua_State *L, lua_Debug *ar) {
  (void)ar;
  used += STEP;
  if (used > limit) exceeded = 1;
  if (exceeded) luaL_error(L, "instruction budget exceeded");  /* sticky: every check */
}

static int s_pcall(lua_State *L) {             /* pcall that cannot swallow the stop */
  luaL_checkany(L, 1);
  int st = lua_pcall(L, lua_gettop(L) - 1, LUA_MULTRET, 0);
  if (st != LUA_OK && exceeded) return lua_error(L);
  lua_pushboolean(L, st == LUA_OK);
  lua_insert(L, 1);
  return lua_gettop(L);
}

static void run(lua_State *L, const char *name, const char *code) {
  lua_State *co = lua_newthread(L);            /* one thread per script */
  lua_sethook(co, hook, LUA_MASKCOUNT, STEP);
  used = 0; exceeded = 0;
  clock_t t0 = clock();
  int nres, st = luaL_loadbufferx(co, code, strlen(code), name, "t");
  if (st == LUA_OK) st = lua_resume(co, L, 0, &nres);
  lua_gc(L, LUA_GCCOLLECT, 0);                 /* finalizers, if any, run here */
  printf("%-12s %-36s %5.1fM instr %5.2f s\n", name,
         st == LUA_OK ? "finished" : lua_tostring(co, -1),
         used / 1e6, (double)(clock() - t0) / CLOCKS_PER_SEC);
  lua_pop(L, 1);                               /* drop the thread */
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_requiref(L, LUA_GNAME, luaopen_base, 1);          /* no debug library */
  luaL_requiref(L, LUA_COLIBNAME, luaopen_coroutine, 1);
  luaL_requiref(L, LUA_STRLIBNAME, luaopen_string, 1);
  lua_settop(L, 0);
  lua_register(L, "pcall", s_pcall);
  run(L, "loop",        "while true do end");
  run(L, "catch_retry", "for i = 1, 300 do pcall(function() for j = 1, 1e5 do end end) end");
  run(L, "coroutine",   "coroutine.wrap(function() for j = 1, 3e7 do end end)()");
  run(L, "finalizer",   "setmetatable({}, { __gc = function() for j = 1, 3e7 do end end })");
  run(L, "c_function",  "return string.find(string.rep('a', 300), '.-.-.-b')");
  printf("debug library present: %s\n", lua_getglobal(L, "debug") == LUA_TNIL ? "no" : "yes");
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o cbudget cbudget.c -I/usr/include/lua5.4 -llua5.4 && ./cbudget
loop         instruction budget exceeded            1.0M instr  0.00 s
catch_retry  instruction budget exceeded            1.0M instr  0.01 s
coroutine    [string "coroutine"]:1: instruction budget exceeded   1.0M instr  0.01 s
finalizer    finished                               0.0M instr  0.09 s
c_function   finished                               0.0M instr  2.80 s
debug library present: no
```

Of the ten attacks, this changes two things. The `coroutine` attack is now stopped without the wrapped `coroutine.create`: `lua_newthread` copies the creating thread's hook into the new thread, so every coroutine a script makes inherits the C hook. The `debug` library hook did not inherit in practice, because it keeps its Lua hook functions in a table keyed by thread, and a new thread has no entry. And the `debug` library is gone, which removes its considerable attack surface even though the hardened sandbox never exposed it. Everything else stays as it was: catching the error still needs the sticky stop (`s_pcall` here), finalizers still run outside any budget (here in the host's own thread, during the collection, and Lua disables hooks while finalizers run in any case), and the C function `string.find` still runs to the end, as the last two rows show.

5. All three are safe in Chapter 11's sandbox only because every value a script can reach is either its own or immutable. `getmetatable` returns `false` for strings, because the string metatable is locked, and every table the sandbox provides is a fresh copy without a metatable. `rawset` and `rawget` bypass `__newindex` and `__index`, but no table the host shares relies on those metamethods. Add one shared value that has a reachable metatable, or one shared proxy, and that changes:

```lua
-- Exercise 11.5: getmetatable, rawget and rawset are safe only while nothing with a
-- reachable metatable is shared. Two host values that break that rule:
package.path = "./?.lua;" .. package.path
local sandbox = require("sandbox2")

-- A vector class whose instances the host hands to every sandbox.
local Vec = {}
Vec.__index = Vec
Vec.__add = function(a, b) return setmetatable({ x = a.x + b.x }, Vec) end
local origin = setmetatable({ x = 0 }, Vec)

-- A read-only view of the game's settings, shared by all sandboxes.
local settings = { difficulty = "normal" }
local view = setmetatable({}, { __index = settings,
  __newindex = function() error("settings are read-only", 2) end })

local api = { origin = origin, settings = view }
local a = sandbox.new({ api = api })
local b = sandbox.new({ api = api })

print("A:", a.run([[
  getmetatable(origin).__add = function() return "pwned" end   -- reach the class
  rawset(settings, "difficulty", "trivial")                   -- step past __newindex
  return "done" ]]))
print("B sees:", b.run("return origin + origin, settings.difficulty"))

-- The fixes: hide the metatable, and keep proxies out of rawset's reach by making
-- the proxy a userdata (in C) or by giving scripts a rawset that refuses host tables.
Vec.__add = function(a, b) return setmetatable({ x = a.x + b.x }, Vec) end
rawset(view, "difficulty", nil)
Vec.__metatable = "locked"
local host_tables = setmetatable({ [view] = true }, { __mode = "k" })
local function s_rawset(t, k, v)
  if host_tables[t] then error("cannot rawset a host table", 2) end
  return rawset(t, k, v)
end
local c = sandbox.new({ api = { origin = origin, settings = view, rawset = s_rawset } })
print("A again:", c.run("return getmetatable(origin), pcall(rawset, settings, 'difficulty', 'trivial')"))
print("B sees:", b.run("return (origin + origin).x, settings.difficulty"))
```

Output:

```text
A:	true	done
B sees:	true	pwned	trivial
A again:	true	locked	false	cannot rawset a host table
B sees:	true	0	normal
```

The first script changed the vector class for every sandbox by reaching it through `getmetatable(origin)`, and "changed" a read-only setting by writing into the proxy table itself with `rawset`, which shadows the real value for everyone who reads through that proxy. The fixes are a `__metatable` field on every metatable the host exposes, and either a `rawset` that refuses host tables or proxies that are userdata (which `rawset` cannot touch). `rawget` is the least dangerous of the three, but it too sees past `__index`, so a proxy that hides fields by filtering in `__index` must not keep them in the proxy table itself.

## Chapter 12

1. `__call` lives on a metatable shared by all classes, and each class remembers which members were copied down and with which values. `finalize` refreshes a member only if it still holds the value that was copied, so an override defined in the class itself, before or after creation, is never replaced:

```lua
-- Exercise 12.1: the copy-down class library with Class(...) construction and finalize().
local inherited = setmetatable({}, { __mode = "k" })  -- class -> { key = value copied down }

local class_mt = { __call = function(c, ...) return c.new(...) end }

local function class(parent, ...)
  local c, copied = {}, {}
  if parent then
    for k, v in pairs(parent) do c[k] = v; copied[k] = v end
  end
  for _, mixin in ipairs({ ... }) do
    for k, v in pairs(mixin) do c[k] = v; copied[k] = nil end   -- mixins count as own
  end
  c.__index = c
  c.super = parent
  copied.__index, copied.super, copied.new = nil, nil, nil
  function c.new(...)
    local o = setmetatable({}, c)
    if o.init then o:init(...) end
    return o
  end
  inherited[c] = copied
  return setmetatable(c, class_mt)                     -- Dog("Rex") calls Dog.new("Rex")
end

-- Copy down again what ancestors gained or changed since c was created. A member still
-- holding the value that was copied down is inherited and is refreshed; one that c has
-- since redefined (or that c defined itself) is an override and is left alone.
local function finalize(c)
  local parent = c.super
  if not parent then return c end
  finalize(parent)                                     -- the parent first, recursively
  local copied = inherited[c]
  for k, v in pairs(parent) do
    if k ~= "__index" and k ~= "super" and k ~= "new"
       and (c[k] == nil or (copied[k] ~= nil and c[k] == copied[k])) then
      c[k] = v
      copied[k] = v
    end
  end
  return c
end

-- Test.
local Animal = class()
function Animal:init(name) self.name = name end
function Animal:speak() return self.name .. " makes a sound" end
local Dog = class(Animal)
function Dog:speak() return self.name .. " barks" end
local Puppy = class(Dog)

local rex = Dog("Rex")
print(rex:speak(), getmetatable(rex) == Dog)

-- Added to an ancestor after the subclasses were created: invisible until finalize.
function Animal:describe() return "I am " .. self.name end
function Dog:fetch() return self.name .. " fetches" end
local bit = Puppy("Bit")
print(bit.describe, bit.fetch)
finalize(Puppy)
print(bit:describe(), bit:fetch(), bit:speak())
-- Changing a method in the parent replaces an inherited copy, not an override:
function Animal:speak() return self.name .. " is silent" end
function Dog:speak() return self.name .. " woofs" end
finalize(Puppy)
print(Puppy("Pip"):speak(), Animal("Cat"):speak())
return { class = class, finalize = finalize }
```

Output:

```text
Rex barks	true
nil	nil
I am Bit	Bit fetches	Bit barks
Pip woofs	Cat is silent
```

Before `finalize`, a `Puppy` cannot see `describe` and `fetch`, which were added to its ancestors after it was created (`nil nil`). After it, both are there, and `speak` still comes from `Dog`, the nearest class that overrides it. The second `finalize` picks up the changed `Dog:speak`. The book's library has no bookkeeping table of its own in the class, which is why the record of copied members is kept in a weak table outside it: a field in the class would also appear as a member of every instance.

2. The `__index` function wraps a nested table in a proxy of its own on first access, caches it so that the same nested table always gets the same proxy, and gives it a callback that marks the parent's field as dirty:

```lua
-- Exercise 12.2: an observing proxy that follows nested tables.
local function observe(target, on_change)
  local dirty = {}
  local children = setmetatable({}, { __mode = "k" })  -- nested table -> its proxy
  local proxy = setmetatable({}, {
    __index = function(_, k)
      local v = target[k]
      if type(v) ~= "table" then return v end
      local child = children[v]
      if not child then                                 -- wrap on first access
        child = observe(v, function() dirty[k] = true; if on_change then on_change(k) end end)
        children[v] = child
      end
      return child
    end,
    __newindex = function(_, k, v)
      if target[k] ~= v then
        target[k] = v
        dirty[k] = true
        if on_change then on_change(k) end              -- tell the parent, if any
      end
    end,
    __len = function() return #target end,
    __pairs = function() return next, target, nil end,
  })
  local function take_dirty() local d = dirty; dirty = {}; return d end
  return proxy, take_dirty
end

local function keys(set)
  local ks = {}
  for k in pairs(set) do ks[#ks + 1] = tostring(k) end
  table.sort(ks)
  return "[" .. table.concat(ks, ",") .. "]"
end

local player, take = observe({ name = "Ada", hp = 10, items = {}, pos = { x = 0, y = 0 } })
player.items[1] = "sword"                   -- nested change: marks "items"
player.pos.x = 5                            -- marks "pos"
print("dirty:", keys(take()))
local pos = player.pos
pos.y = 2                                   -- a saved reference still reports
print("dirty:", keys(take()))
print("same proxy each time:", player.pos == player.pos, "x =", player.pos.x)
table.insert(player.items, "shield")        -- 5.3+: honours __len and __newindex
print("dirty:", keys(take()), "items:", #player.items)
```

Output:

```text
dirty:	[items,pos]
dirty:	[pos]
same proxy each time:	true	x =	5
dirty:	[items]	items:	2
```

A reference to the nested proxy that the program keeps (`pos` above) still reports changes, because the callback is attached to the proxy, not looked up through the parent. Two limits remain: a change made through the *raw* nested table, obtained before the proxy existed, is still invisible; and a nested table shared by two parents gets one proxy, attached to the parent that reached it first.

3. A view that wraps nested tables in views of their own, with an error naming the full path of the field:

```lua
-- Exercise 12.3: a deep read-only view.
local views = setmetatable({}, { __mode = "k" })       -- target -> its view

local function readonly(t, path)
  path = path or "value"
  if views[t] then return views[t] end
  local view = setmetatable({}, {
    __index = function(_, k)
      local v = t[k]
      if type(v) == "table" then return readonly(v, path .. "." .. tostring(k)) end
      return v
    end,
    __newindex = function(_, k)
      error(("attempt to set field '%s' of read-only %s"):format(tostring(k), path), 2)
    end,
    __len = function() return #t end,
    __pairs = function()                                 -- nested tables come back as views
      return function(_, k)
        local nk, nv = next(t, k)
        if type(nv) == "table" then nv = readonly(nv, path .. "." .. tostring(nk)) end
        return nk, nv
      end, t, nil
    end,
    __metatable = "read-only",
  })
  views[t] = view
  return view
end

local config = readonly({ title = "Lantern", size = { w = 800, h = 600 }, levels = { "a", "b", "c" } }, "config")
print(config.title, config.size.w, #config.levels)
for i, v in ipairs(config.levels) do io.write(i, "=", v, " ") end print()
local n = 0
for k, v in pairs(config) do n = n + 1 end
print("pairs:", n, "fields")
print(pcall(function() config.title = "x" end))
print(pcall(function() config.size.w = 1 end))
print(pcall(function() table.insert(config.levels, "d") end))
-- rawset goes around __newindex: it writes into the empty view table itself.
rawset(config, "title", "changed")
print("after rawset:", config.title, "and the real data is untouched")
```

Output:

```text
Lantern	800	3
1=a 2=b 3=c 
pairs:	3	fields
false	readonly.lua:36: attempt to set field 'title' of read-only config
false	readonly.lua:37: attempt to set field 'w' of read-only config.size
false	attempt to set field '4' of read-only config.levels
after rawset:	changed	and the real data is untouched
```

`#`, `ipairs` (which honours `__index` since 5.3) and `pairs` (through `__pairs`) all work, and nested tables come back as views from every route. `rawset` gets through: it writes into the empty view table, which shadows the real field for anyone reading through the view, while the real data stays unchanged. Outside a sandbox that is acceptable, because a read-only view is a guard against mistakes, not against an attacker: code that calls `rawset` on a configuration object has chosen to break the rule, and could equally have changed the data through any other reference it holds. Inside a sandbox the view should be a userdata, or `rawset` should be withheld, as Exercise 11.5 showed.

4. The decoder is generated from the same schema, as straight-line code that calls a few runtime helpers; the string helper undoes the escapes that `%q` produces (`\"`, `\\`, a backslash before a newline, and `\ddd` for other control characters):

```lua
-- Exercise 12.4: generate a decoder for the encoder of Section 12.4, and test the round trip.
local schema = { { "id", "number" }, { "name", "string" }, { "x", "number" }, { "y", "number" } }

-- The encoder generator from codegen.lua, unchanged.
local function compile(schema)
  local src = { "local type, error, format, tostring = ...\nreturn function(rec)\n" }
  local parts = {}
  for i, field in ipairs(schema) do
    local f, ty = field[1], field[2]
    src[#src + 1] = ("  local v%d = rec[%q]\n"):format(i, f)
    src[#src + 1] = ("  if type(v%d) ~= %q then error(format('field %%s: expected %%s, got %%s', %q, %q, type(v%d)), 2) end\n")
      :format(i, ty, f, ty, i)
    parts[#parts + 1] = ("%q .. %s"):format(f .. "=",
      ty == "string" and ("format('%%q', v%d)"):format(i) or ("tostring(v%d)"):format(i))
  end
  src[#src + 1] = "  return " .. table.concat(parts, " .. ',' .. ") .. "\nend\n"
  return assert(load(table.concat(src), "=encoder", "t", {}))(type, error, string.format, tostring)
end

-- Runtime helpers the generated decoder calls. Each takes the text and a position
-- and returns the value and the position after it, or raises an error naming the field.
local helpers = {}
function helpers.expect(s, i, lit, field)
  if s:sub(i, i + #lit - 1) ~= lit then
    error(("field %s: expected %q at position %d"):format(field, lit, i), 0)
  end
  return i + #lit
end
function helpers.number(s, i, field)
  local text = s:match("^[^,]*", i)
  local v = tonumber(text)
  if not v then error(("field %s: bad number %q"):format(field, text), 0) end
  return v, i + #text
end
-- Read a string written by %q: "...", with \" \\ \<newline> and \ddd escapes.
function helpers.quoted(s, i, field)
  if s:sub(i, i) ~= '"' then error(("field %s: expected a quoted string"):format(field), 0) end
  local out, j = {}, i + 1
  while true do
    local c = s:sub(j, j)
    if c == "" then error(("field %s: unterminated string"):format(field), 0) end
    if c == '"' then return table.concat(out), j + 1 end
    if c == "\\" then
      local d = s:match("^%d%d?%d?", j + 1)
      if d then out[#out + 1] = string.char(tonumber(d)); j = j + 1 + #d
      else out[#out + 1] = s:sub(j + 1, j + 1); j = j + 2 end   -- \" \\ and \<newline>
    else
      out[#out + 1] = c; j = j + 1
    end
  end
end

local function compile_decoder(schema)
  local src = { "local h = ...\nreturn function(s)\n  local i, rec = 1, {}\n" }
  for n, field in ipairs(schema) do
    local f, ty = field[1], field[2]
    local lit = (n > 1 and "," or "") .. f .. "="
    src[#src + 1] = ("  i = h.expect(s, i, %q, %q)\n"):format(lit, f)
    src[#src + 1] = ("  rec[%q], i = h.%s(s, i, %q)\n"):format(f, ty == "string" and "quoted" or "number", f)
  end
  src[#src + 1] = "  if i <= #s then error('trailing text at position ' .. i, 0) end\n  return rec\nend\n"
  local code = table.concat(src)
  return assert(load(code, "=decoder", "t", {}))(helpers), code
end

local encode = compile(schema)
local decode, code = compile_decoder(schema)
print(code)
local rec = { id = 7, name = 'Ada "the, great"=1\\65\nline two\r\0', x = 1.5, y = -2 }
local text = encode(rec)
print(text)
local back = decode(text)
for _, f in ipairs(schema) do
  assert(back[f[1]] == rec[f[1]], "round trip failed for " .. f[1])
end
print("round trip ok:", back.name == rec.name, #back.name .. " bytes")
print(pcall(decode, 'id=7,name="unterminated'))
print(pcall(decode, 'id=seven,name="x",x=1,y=2'))
```

Output:

```text
local h = ...
return function(s)
  local i, rec = 1, {}
  i = h.expect(s, i, "id=", "id")
  rec["id"], i = h.number(s, i, "id")
  i = h.expect(s, i, ",name=", "name")
  rec["name"], i = h.quoted(s, i, "name")
  i = h.expect(s, i, ",x=", "x")
  rec["x"], i = h.number(s, i, "x")
  i = h.expect(s, i, ",y=", "y")
  rec["y"], i = h.number(s, i, "y")
  if i <= #s then error('trailing text at position ' .. i, 0) end
  return rec
end

id=7,name="Ada \"the, great\"=1\\65\
line two\13\0",x=1.5,y=-2
round trip ok:	true	32 bytes
false	field name: unterminated string
false	field id: bad number "seven"
```

The test name contains quotes, a comma, an equals sign, a backslash followed by digits (which must not be mistaken for a `\ddd` escape), a newline, a carriage return and a zero byte, and comes back intact. One caution applies to the numbers rather than the strings: the encoder writes numbers with `tostring`, which in Lua 5.4 uses 14 significant digits, so a float such as `0.1 + 0.2` does not survive the round trip on 5.4. Lua 5.5's `tostring` chooses the shortest form that reads back exactly, so it does. An encoder meant for floats should write them with `string.format("%.17g", v)` (or `%a`) on every version.

5. The same loop calling a cheap function and a costly one, directly and memoized, with 100 distinct arguments so that almost every memoized call is a cache hit:

```lua
-- Exercise 12.5: what memoize costs when the function is cheap, and when it pays.
local function memoize(f)
  local cache = {}
  return function(x)
    local r = cache[x]
    if r == nil then r = f(x); cache[x] = r end
    return r
  end
end

local function time(f, n)
  local t0 = os.clock()
  local s = 0
  for i = 1, n do s = s + f(i % 100) end      -- 100 distinct arguments: hits after warm-up
  return (os.clock() - t0) / n * 1e9, s
end

local function cheap(x) return x + 1 end
local function costly(x)                       -- about 200 multiply-adds
  local acc = 0
  for k = 1, 200 do acc = (acc * 31 + x + k) % 1000003 end
  return acc
end

local N = 2000000
print(string.format("%-8s %12s %12s", "function", "direct ns", "memoized ns"))
for _, c in ipairs({ { "cheap", cheap }, { "costly", costly } }) do
  local d = time(c[2], c[1] == "cheap" and N or N / 20)
  local m = time(memoize(c[2]), c[1] == "cheap" and N or N / 20)
  print(string.format("%-8s %12.1f %12.1f", c[1], d, m))
end
```

Output (Lua 5.5):

```text
function    direct ns  memoized ns
cheap            18.1         22.3
costly         2371.8         22.7
```

Output (Lua 5.4):

```text
function    direct ns  memoized ns
cheap            21.8         22.8
costly         2651.9         25.3
```

Output (LuaJIT 2.1):

```text
function    direct ns  memoized ns
cheap             3.1          3.0
costly         2245.4          6.5
```

Memoizing `x + 1` gains nothing: the call itself dominates, and the memoized version adds a table lookup to it. Memoizing a function that does a few hundred operations makes each repeated call about a hundred times cheaper in the interpreter, and several hundred times cheaper under LuaJIT. A workable rule: memoize a pure function when one call costs well over the cost of a call plus a table lookup (tens of nanoseconds in the interpreter, a few under LuaJIT), and its arguments repeat. Then check the memory side: the cache grows with the number of distinct arguments, and the weak-keyed cache of Section 12.5 is no help when the keys are numbers or strings, which are never collected from a weak table. For those, bound the cache (clear it every frame, or keep a fixed number of recent entries).

## Chapter 13

1. The first pass is the level file itself: `place` now only records the placement, together with the file and line it came from, and checks nothing. When the chunk has run, every `entity` has been seen, so the second pass checks the placements and reports with the recorded line:

```lua
-- level_dsl2.lua: Exercise 13.1. A two-pass loader: the file runs first (pass 1,
-- collecting definitions and placements), then placements are checked (pass 2).
local schema = { hp = "number", speed = "number", ai = "string" }
local M = {}

function M.load_level(path)
  local data = { entities = {}, placements = {} }
  local problems = {}
  local function where(level)                  -- "file:line" in the level file
    local info = debug.getinfo(level, "Sl")
    return ("%s:%d"):format(info.short_src, info.currentline)
  end
  local function problem(at, msg) problems[#problems + 1] = at .. ": " .. msg end

  local env = {}
  function env.level(name)
    return function(props) data.name, data.props = name, props end
  end
  function env.entity(name)
    return function(props)
      for k, v in pairs(props) do
        local want = schema[k]
        if not want then problem(where(3), ("entity %q: unknown field %q"):format(name, k))
        elseif type(v) ~= want then
          problem(where(3), ("entity %q: %s must be a %s, not %s"):format(name, k, want, type(v)))
        end
      end
      data.entities[name] = props
    end
  end
  function env.place(name)
    return function(props)                     -- pass 1: record, with the line, check later
      data.placements[#data.placements + 1] =
        { name = name, x = props.at[1], y = props.at[2], count = props.count or 1, at = where(3) }
    end
  end

  local chunk, err = loadfile(path, "t", env)
  if not chunk then return nil, { err } end
  local ok, runerr = pcall(chunk)
  if not ok then return nil, { runerr } end
  for _, p in ipairs(data.placements) do       -- pass 2: every name is known by now
    if not data.entities[p.name] then problem(p.at, ("place: no entity called %q"):format(p.name)) end
  end
  if #problems > 0 then return nil, problems end
  return data
end

return M
```

```lua
-- level2.lua: placements before the entities they name.
level "Cave of Echoes" { size = { 40, 25 } }

place "bat" { at = { 3, 4 } }
place "troll" { at = { 9, 2 }, count = 2 }
place "ghost" { at = { 1, 1 } }   -- never defined

entity "bat" { hp = 4, speed = 6, ai = "erratic" }
entity "troll" { hp = 30, speed = 1 }
```

```lua
-- Exercise 13.1: placements may come before the entities they name.
package.path = "./?.lua;" .. package.path
local data, problems = require("level_dsl2").load_level("level2.lua")
print(data and "loaded" or #problems .. " problem(s):")
for _, p in ipairs(problems or {}) do print("  " .. p) end
```

Output:

```text
1 problem(s):
  level2.lua:6: place: no entity called "ghost"
```

The `bat` and `troll` placements, which come before their entities, are accepted; the undefined `ghost` is still reported, at line 6, where it was placed. The line has to be captured during the first pass, because by the second the level file's frames are gone and `debug.getinfo` can no longer see them.

2. `spawn` records where it was written, in the same way, and `check` compares every `spawn` command against the entities of a level loaded with Exercise 1's loader (here `level3.lua`, which defines `bat` and `troll`):

```lua
-- rules2.lua: Exercise 13.2. The rule DSL with check(), which reports every spawn of
-- an entity that the level does not define, at the line of the rule file.
local rules = {}
local function command(kind)
  return function(arg) return { kind, arg } end
end
local times_mt = { __mul = function(cmd, n) cmd.times = n; return cmd end }
local dsl = { say = command("say"), sound = command("sound") }
function dsl.spawn(name)                       -- remember where the spawn was written
  local info = debug.getinfo(2, "Sl")
  return setmetatable({ "spawn", name, at = info.short_src .. ":" .. info.currentline }, times_mt)
end
function dsl.when(event)
  return function(where)
    return function(commands)
      rules[#rules + 1] = { event = event, where = where, commands = commands }
    end
  end
end

local function check(level)
  local problems = {}
  for _, r in ipairs(rules) do
    for _, c in ipairs(r.commands) do
      if c[1] == "spawn" and not level.entities[c[2]] then
        problems[#problems + 1] = ("%s: spawn of %q, which level %q does not define"):format(
          c.at, c[2], level.name)
      end
    end
  end
  return problems
end

local source = [[
when "enter" "cave" {
  sound "drip",
  spawn "bat" * 3,
  spawn "dragon",
}
when "leave" "cave" {
  say "Fresh air at last.",
  spawn "troll",
  spawn "ghost" * 2,
}
]]
assert(load(source, "=cave.rules", "t", dsl))()

package.path = "./?.lua;" .. package.path
local level = assert(require("level_dsl2").load_level("level3.lua"))
for _, p in ipairs(check(level)) do print(p) end
```

Output:

```text
cave.rules:4: spawn of "dragon", which level "Cave of Echoes" does not define
cave.rules:9: spawn of "ghost", which level "Cave of Echoes" does not define
```

`check` is possible only because the rule words build data rather than act: the rules can be inspected without running them, which is the main argument of Section 13.3 for that design.

3. `between` builds an `and` of two comparisons, so the compiler needs nothing new for it. `matches` builds a node whose pattern the compiler checks; the generated code also guards against fields that are not strings, which make the query false rather than raising an error in the middle of a scan:

```lua
-- query2.lua: Exercise 13.3. The query language with between and matches, and a
-- compiler that rejects a non-string pattern with an error naming the query.
local Node = {}
Node.__index = Node
local function node(t) return setmetatable(t, Node) end
local function lit(v) return getmetatable(v) == Node and v or node { op = "lit", v } end

function Node:below(v) return node { op = "<", self, lit(v) } end
function Node:is(v) return node { op = "==", self, lit(v) } end
function Node:between(a, b)                    -- inclusive at both ends
  return node { op = "and", node { op = ">=", self, lit(a) }, node { op = "<=", self, lit(b) } }
end
function Node:matches(pattern) return node { op = "match", self, lit(pattern) } end
Node.__band = function(a, b) return node { op = "and", a, b } end
Node.__bor  = function(a, b) return node { op = "or", a, b } end
Node.__bnot = function(a) return node { op = "not", a } end

local F = setmetatable({}, { __index = function(_, k) return node { op = "field", k } end })

local function emit(n, name)
  if n.op == "field" then return ("e[%q]"):format(n[1])
  elseif n.op == "lit" then return type(n[1]) == "string" and ("%q"):format(n[1]) or tostring(n[1])
  elseif n.op == "not" then return "(not " .. emit(n[1], name) .. ")"
  elseif n.op == "match" then
    local p = n[2]
    if p.op ~= "lit" or type(p[1]) ~= "string" then
      error(("query %q: matches needs a string pattern, got %s"):format(
        name, p.op == "lit" and type(p[1]) or "an expression"), 0)
    end
    -- A field that is not a string makes the query false, not an error.
    return ("(type(%s) == 'string' and find(%s, %q) ~= nil)"):format(
      emit(n[1], name), emit(n[1], name), p[1])
  else return "(" .. emit(n[1], name) .. " " .. n.op .. " " .. emit(n[2], name) .. ")" end
end

local function compile(tree, name)
  local src = "local type, find = ...\nreturn function(e) return " .. emit(tree, name) .. " end"
  return assert(load(src, "=query " .. name, "t", {}))(type, string.find), src
end

local mobs = {
  { name = "Grok the Orc", hp = 12 }, { name = "bat", hp = 2 },
  { name = "Old Orc", hp = 40 }, { name = 17, hp = 15 },
}
local q, src = compile(F.hp:between(10, 20) & F.name:matches("[Oo]rc"), "mid-level orcs")
print(src)
for _, m in ipairs(mobs) do
  if q(m) then print("match:", m.name, m.hp) end
end
print(pcall(compile, F.name:matches(42), "bad pattern"))
print(pcall(compile, F.name:matches(F.other), "pattern from a field"))
```

Output:

```text
local type, find = ...
return function(e) return (((e["hp"] >= 10) and (e["hp"] <= 20)) and (type(e["name"]) == 'string' and find(e["name"], "[Oo]rc") ~= nil)) end
match:	Grok the Orc	12
false	query "bad pattern": matches needs a string pattern, got number
false	query "pattern from a field": matches needs a string pattern, got an expression
```

The pattern is checked when the query is compiled, not when it is built, so a pattern computed from another field (`F.name:matches(F.other)`) is caught too, with the query's name in the message. Passing `string.find` into the compiled chunk as an upvalue keeps the chunk's environment empty, as in Section 12.4.

4. and 5. The parser accepts an optional `[if name]` at the end of a choice and rejects anything that is not a plain identifier. The runner takes its input and output as functions, so the test can feed it a fixed list of answers and check the transcript:

```lua
-- dialogue2.lua: Exercises 13.4 and 13.5. Choices may carry [if flag]; a runner walks
-- the nodes, and a test drives it with a fixed list of answers.
local function parse(text, name)
  local nodes, current, errors = {}, nil, {}
  local n = 0
  for raw in (text .. "\n"):gmatch("(.-)\r?\n") do
    n = n + 1
    local function fail(msg) errors[#errors + 1] = ("%s:%d: %s"):format(name, n, msg) end
    local line = raw:match("^%s*(.-)%s*$")
    if line == "" or line:find("^#") then
    elseif line:find("^@") then
      local id = line:match("^@([%a_][%w_]*)$")
      if not id then fail("bad node name: " .. line)
      elseif nodes[id] then fail("node @" .. id .. " defined twice")
      else current = { id = id, lines = {}, choices = {}, line = n }; nodes[id] = current end
    elseif not current then fail("text before the first @node")
    elseif line:find("^>") then
      -- 13.4: an optional condition in brackets at the end of the line.
      local body, cond = line:match("^(.-)%s*%[if%s+(.-)%s*%]$")
      if not body then body = line end
      local text_, target = body:match("^>%s*(.-)%s*%->%s*([%a_][%w_]*)$")
      if not text_ then fail("a choice must look like: > text -> node [if flag]")
      elseif cond and not cond:match("^[%a_][%w_]*$") then
        fail("a condition must be a plain name, not: " .. cond)
      else
        current.choices[#current.choices + 1] = { text = text_, target = target, cond = cond, line = n }
      end
    else
      local who, said = line:match("^([^:]+):%s*(.+)$")
      if not who then fail("a line must look like: Speaker: text")
      else current.lines[#current.lines + 1] = { who = who, text = said } end
    end
  end
  for _, node in pairs(nodes) do
    for _, c in ipairs(node.choices) do
      if not nodes[c.target] then
        errors[#errors + 1] = ("%s:%d: choice leads to unknown node @%s"):format(name, c.line, c.target)
      end
    end
  end
  table.sort(errors, function(a, b) return tonumber(a:match(":(%d+):")) < tonumber(b:match(":(%d+):")) end)
  return nodes, errors
end

-- 13.5: the runner. Input and output are functions, so a test can replace them.
local function run(nodes, start, flags, read, write)
  local node = nodes[start]
  while node do
    for _, l in ipairs(node.lines) do write(l.who .. ": " .. l.text) end
    local open = {}
    for _, c in ipairs(node.choices) do
      if not c.cond or flags[c.cond] then open[#open + 1] = c end
    end
    if #open == 0 then return node.id end              -- a node without choices ends it
    for i, c in ipairs(open) do write(("  %d. %s"):format(i, c.text)) end
    local pick
    repeat
      local answer = read()
      if answer == nil then return nil, "input ended" end
      pick = open[tonumber(answer)]
      if not pick then write("  (choose 1 to " .. #open .. ")") end
    until pick
    write("> " .. pick.text)
    node = nodes[pick.target]
  end
end

local source = [[
@gate
Guard: Halt! Who goes there?
> A friend. -> friend
> I have the key. -> friend [if has_key]
> None of your business. -> fight
@friend
Guard: Then pass, friend.
@fight
Guard: Then draw your sword!
> Run away. -> gate
]]
local nodes, errors = parse(source, "guard.dlg")
assert(#errors == 0, errors[1])

-- A bad condition is reported with its line:
local _, errs = parse("@a\nX: hi\n> go -> a [if has key]\n> go -> a [if not(x)]", "bad.dlg")
for _, e in ipairs(errs) do print(e) end

-- The test: a fixed list of answers, the transcript collected and checked.
local function script(answers)
  local i = 0
  return function() i = i + 1; return answers[i] end
end
local transcript = {}
local ending = run(nodes, "gate", { has_key = false }, script({ "3", "2", "1", "1" }),
                   function(s) transcript[#transcript + 1] = s end)
print(table.concat(transcript, "\n"))
assert(ending == "friend", "expected to end at @friend")
assert(transcript[3] == "  2. None of your business.", "the key choice must be hidden")
print("test passed; ended at @" .. ending)
```

Output:

```text
bad.dlg:3: a condition must be a plain name, not: has key
bad.dlg:4: a condition must be a plain name, not: not(x)
Guard: Halt! Who goes there?
  1. A friend.
  2. None of your business.
  (choose 1 to 2)
> None of your business.
Guard: Then draw your sword!
  1. Run away.
> Run away.
Guard: Halt! Who goes there?
  1. A friend.
  2. None of your business.
> A friend.
Guard: Then pass, friend.
test passed; ended at @friend
```

With `has_key` false, the key choice is not offered, so the numbers the player sees are 1 and 2; the test's first answer, 3, is out of range and is asked again. In the real game, `read` is `io.read` and `write` is `print`; nothing else changes. Keeping the condition a plain name, looked up in a table of flags, is deliberate: it keeps the format declarative and lets a tool list every flag a dialogue depends on, which arbitrary Lua expressions would not.

## Chapter 14

1. and 2. Both changes rest on one idea: every wait gets a fresh *token*, recorded in the task's record and in the heap entry or signal registration that will resume it. Resuming checks that the token is still current and then clears it, so a task is resumed at most once per wait, and entries made stale by a cancellation or by the other half of a `wait_any` are skipped instead of searched for and removed:

```lua
-- sched2.lua: Chapter 14's scheduler with cancel (14.1) and wait_any (14.2).
-- Every wait gets a fresh token; a heap entry or a signal registration resumes its task
-- only if the token is still current, so a task is never resumed twice for one wait,
-- and stale entries left in the heap or in signal lists are simply skipped.
local sched = {}
local now = 0
local EPS = 1e-9
local sleeping = {}        -- min-heap of { wake = t, co = co, token = n }
local waiting = {}         -- signal name -> list of { co = co, token = n }
local task = setmetatable({}, { __mode = "k" })    -- co -> { name, token, cancelled }
local next_token = 0
local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = i // 2
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

local function run(co, ...)
  local ok, err = coroutine.resume(co, ...)
  if not ok then
    on_error(task[co] and task[co].name or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
    coroutine.close(co)
  end
end

-- Resume co for the wait identified by token, if that wait is still pending.
local function wake(co, token, ...)
  local t = task[co]
  if not t or t.cancelled or t.token ~= token or coroutine.status(co) ~= "suspended" then
    return false
  end
  t.token = nil                                   -- this wait is used up
  run(co, ...)
  return true
end

local function new_token(co)
  next_token = next_token + 1
  task[co].token = next_token
  return next_token
end

function sched.spawn(name, f, ...)
  local co = coroutine.create(f)
  task[co] = { name = name }
  run(co, ...)
  return co
end

function sched.wait(seconds)
  local co = coroutine.running()
  push(sleeping, { wake = now + seconds, co = co, token = new_token(co) })
  return coroutine.yield()
end

function sched.wait_signal(name)
  local co = coroutine.running()
  local list = waiting[name] or {}
  waiting[name] = list
  list[#list + 1] = { co = co, token = new_token(co) }
  return coroutine.yield()
end

-- 14.2: whichever comes first. Returns "timeout", or the signal's values.
function sched.wait_any(seconds, name)
  local co = coroutine.running()
  local token = new_token(co)                     -- one token shared by both entries
  push(sleeping, { wake = now + seconds, co = co, token = token, timeout = true })
  local list = waiting[name] or {}
  waiting[name] = list
  list[#list + 1] = { co = co, token = token }
  return coroutine.yield()
end

function sched.signal(name, ...)
  local list = waiting[name]
  if not list then return 0 end
  waiting[name] = nil
  local n = 0
  for _, w in ipairs(list) do
    if wake(w.co, w.token, ...) then n = n + 1 end
  end
  return n
end

-- 14.1: cancel a task wherever it waits; its <close> variables run.
function sched.cancel(co)
  local t = task[co]
  if not t or t.cancelled then return false end
  if coroutine.status(co) == "running" then error("a task cannot cancel itself; return instead", 2) end
  t.cancelled, t.token = true, nil                -- heap entries are skipped from now on
  for name, list in pairs(waiting) do             -- signal lists are cleaned at once
    for i = #list, 1, -1 do if list[i].co == co then table.remove(list, i) end end
    if #list == 0 then waiting[name] = nil end
  end
  local ok, err = coroutine.close(co)
  if not ok then on_error(t.name, "error while closing: " .. tostring(err)) end
  return true
end

function sched.update(dt)
  now = now + dt
  local due = {}
  while sleeping[1] and sleeping[1].wake <= now + EPS do
    local item = pop(sleeping)
    due[#due + 1] = item
  end
  for _, item in ipairs(due) do
    if item.timeout then wake(item.co, item.token, "timeout") else wake(item.co, item.token) end
  end
end

function sched.time() return now end
function sched.count_sleeping() return #sleeping end
function sched.set_error_handler(f) on_error = f end
return sched
```

```lua
-- Exercises 14.1 and 14.2.
package.path = "./?.lua;" .. package.path
local sched = require("sched2")

local function resource(name)
  return setmetatable({}, { __close = function() print(("  [%.1f] closed %s"):format(sched.time(), name)) end })
end

print("-- 14.1 cancel")
local sleeper = sched.spawn("sleeper", function()
  local snd <close> = resource("sleeper's sound")
  sched.wait(5)
  print("  never: sleeper woke")
end)
local listener = sched.spawn("listener", function()
  local lock <close> = resource("listener's lock")
  sched.wait_signal("door")
  print("  never: listener heard the door")
end)
sched.update(1)
print("cancel sleeper:", sched.cancel(sleeper), "again:", sched.cancel(sleeper))
print("cancel listener:", sched.cancel(listener))
print("door signal resumed", sched.signal("door"), "task(s)")
for _ = 1, 6 do sched.update(1) end
print("heap entries left:", sched.count_sleeping())

print("-- 14.2 wait_any")
local function guard(name, timeout)
  sched.spawn(name, function()
    local r = table.pack(sched.wait_any(timeout, "alarm"))
    print(("  [%.1f] %s: %s"):format(sched.time(), name, table.concat(r, " ", 1, r.n)))
    sched.wait(10)                    -- would a stale timeout or signal wake it early?
    print(("  [%.1f] %s: slept its full 10 s"):format(sched.time(), name))
  end)
end
guard("patient", 3)
guard("impatient", 1)
for _ = 1, 2 do sched.update(1) end
print(("[%.1f] alarm resumed %d task(s)"):format(sched.time(), sched.signal("alarm", "intruder", 2)))
print(("[%.1f] alarm again resumed %d task(s)"):format(sched.time(), sched.signal("alarm", "again")))
for _ = 1, 12 do sched.update(1) end
```

Output:

```text
-- 14.1 cancel
  [1.0] closed sleeper's sound
cancel sleeper:	true	again:	false
  [1.0] closed listener's lock
cancel listener:	true
door signal resumed	0	task(s)
heap entries left:	0
-- 14.2 wait_any
  [8.0] impatient: timeout
  [9.0] patient: intruder 2
[9.0] alarm resumed 1 task(s)
[9.0] alarm again resumed 0 task(s)
  [18.0] impatient: slept its full 10 s
  [19.0] patient: slept its full 10 s
```

Cancelling runs each task's `<close>` variable at once, removes the listener from the signal list (so the signal resumes nobody), and leaves the sleeper's heap entry to be skipped when it comes due. A task cannot cancel itself, because `coroutine.close` refuses a running coroutine; it should simply return. In the `wait_any` test, the impatient guard timed out and the patient one received the alarm; neither was woken a second time, by the second alarm or by its stale timeout, as their full 10-second sleeps show. One caution about the interface the exercise asks for: a signal whose first value is the string `"timeout"` cannot be told apart from a timeout. An interface that returns a tag first (`"signal", ...` or `"timeout"`) avoids that.

3. Ten thousand tasks with random waits of up to ten seconds, run at 60 frames per second:

```lua
-- Exercise 14.3: 10,000 tasks with random waits wake no earlier than their wake
-- time, and in wake-time order.
package.path = "./?.lua;" .. package.path
local sched = require("sched2")
math.randomseed(14)
local N, DT = 10000, 1 / 60
local log = {}                                    -- { due = t, woke = t } in resume order
for i = 1, N do
  local delay = math.random() * 10                -- up to 10 seconds
  sched.spawn("t" .. i, function()
    local due = sched.time() + delay
    sched.wait(delay)
    log[#log + 1] = { due = due, woke = sched.time() }
  end)
end
local frames = 0
while #log < N and frames < 1000 do sched.update(DT); frames = frames + 1 end

local early, disorder, late = 0, 0, 0
for i, e in ipairs(log) do
  if e.woke < e.due - 1e-9 then early = early + 1 end
  if e.woke > e.due + DT + 1e-9 then late = late + 1 end      -- at most one frame late
  if i > 1 and e.due < log[i - 1].due then disorder = disorder + 1 end
end
print(("%d of %d tasks woke in %d frames"):format(#log, N, frames))
print(("woke early: %d, woke more than one frame late: %d, out of order: %d"):format(early, late, disorder))
assert(#log == N and early == 0 and late == 0 and disorder == 0)
print("test passed")
```

Output:

```text
10000 of 10000 tasks woke in 600 frames
woke early: 0, woke more than one frame late: 0, out of order: 0
test passed
```

The test checks three things for every task: it did not wake before its wake time, it woke at most one frame after it (a frame is the scheduler's resolution), and the tasks woke in order of their wake times. Tasks due in the same frame come out of the heap in order of wake time, so the order holds within a frame too.

4. `wait` now accepts a string. The host records what each thread waits for, and `signal`, which scripts can call too, resumes every thread waiting for that name, passing it the signal's extra values as the results of `wait`:

```c
/* cwait2.c: Exercise 14.4. wait(frames) or wait("signal"); signal(name, ...)
   resumes every thread waiting for that name and passes it the extra values. */
#include <stdio.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_TASKS 8
typedef struct { lua_State *co; int ref, wake; char signal[32]; const char *name; } Task;
static Task tasks[MAX_TASKS];
static int ntasks, frame;

static int l_wait(lua_State *L) {
  if (lua_type(L, 1) == LUA_TSTRING) luaL_argcheck(L, lua_rawlen(L, 1) < 32, 1, "signal name too long");
  else luaL_checkinteger(L, 1);
  lua_settop(L, 1);
  return lua_yield(L, 1);                       /* the host reads what we wait for */
}

static void step(lua_State *L, Task *t, int nargs) {
  int nres;
  int st = lua_resume(t->co, L, nargs, &nres);
  if (st == LUA_YIELD) {
    t->signal[0] = '\0';
    if (lua_type(t->co, -1) == LUA_TSTRING)     /* wait("name") */
      snprintf(t->signal, sizeof t->signal, "%s", lua_tostring(t->co, -1));
    else                                        /* wait(n) */
      t->wake = frame + (int)lua_tointeger(t->co, -1);
    lua_pop(t->co, nres);
  } else {
    if (st != LUA_OK) printf("  %s failed: %s\n", t->name, lua_tostring(t->co, -1));
    else printf("  %s finished\n", t->name);
    luaL_unref(L, LUA_REGISTRYINDEX, t->ref);
    t->co = NULL;
  }
}

static int l_signal(lua_State *L) {             /* n = signal(name, ...) */
  const char *name = luaL_checkstring(L, 1);
  int nargs = lua_gettop(L) - 1, woken = 0;
  /* Collect the waiters first: a resumed task may wait for the same name again,
     and must then wait for the next signal, not this one. */
  Task *list[MAX_TASKS]; int n = 0;
  for (int i = 0; i < ntasks; i++)
    if (tasks[i].co && strcmp(tasks[i].signal, name) == 0) list[n++] = &tasks[i];
  for (int i = 0; i < n; i++) {
    Task *t = list[i];
    t->signal[0] = '\0';
    for (int a = 2; a <= nargs + 1; a++) lua_pushvalue(L, a);
    lua_xmove(L, t->co, nargs);                 /* the values become wait()'s results */
    step(L, t, nargs);
    woken++;
  }
  lua_pushinteger(L, woken);
  return 1;
}

static void spawn(lua_State *L, const char *name, const char *code) {
  Task *t = &tasks[ntasks++];
  t->co = lua_newthread(L);
  t->ref = luaL_ref(L, LUA_REGISTRYINDEX);
  t->name = name; t->wake = 0; t->signal[0] = '\0';
  if (luaL_loadstring(t->co, code) != LUA_OK) { printf("%s\n", lua_tostring(t->co, -1)); return; }
  step(L, t, 0);
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "wait", l_wait);
  lua_register(L, "signal", l_signal);
  spawn(L, "door",
    "local who = wait('opened'); print('  door: opened by ' .. who)");
  spawn(L, "guard",
    "for i = 1, 2 do local who = wait('opened'); print('  guard: heard the door, ' .. who) end");
  spawn(L, "player",
    "wait(2); print('  player: opening'); print('  player: woke ' .. signal('opened', 'the player'))\n"
    "wait(1); print('  player: woke ' .. signal('opened', 'the wind'))");
  for (frame = 1; frame <= 4; frame++) {
    printf("frame %d\n", frame);
    for (int i = 0; i < ntasks; i++)
      if (tasks[i].co && !tasks[i].signal[0] && tasks[i].wake <= frame) step(L, &tasks[i], 0);
  }
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o cwait2 cwait2.c -I/usr/include/lua5.4 -llua5.4 && ./cwait2
frame 1
frame 2
  player: opening
  door: opened by the player
  door finished
  guard: heard the door, the player
  player: woke 2
frame 3
  guard: heard the door, the wind
  guard finished
  player: woke 1
  player finished
frame 4
```

`signal` collects the waiting threads before resuming any of them: the guard waits for `"opened"` again as soon as it is resumed, and must wait for the next signal, not be resumed a second time by this one. Here the player's coroutine calls `signal`, which resumes the door and the guard from inside it; `lua_resume` allows that (the `from` argument is the player's thread), but a real host would more often queue signals and deliver them from its own loop, so that a signal never runs other scripts in the middle of the one that raised it.

5. A settle function that only the first caller gets through, used by both the callback and a timer:

```lua
-- async2.lua: Exercise 14.5. await with a timeout; a callback that fires after the
-- timeout is ignored.
local loop = { now = 0, timers = {} }
function loop.after(delay, f) loop.timers[#loop.timers + 1] = { at = loop.now + delay, f = f } end
function loop.run()
  while #loop.timers > 0 do
    table.sort(loop.timers, function(a, b) return a.at < b.at end)
    local t = table.remove(loop.timers, 1)
    loop.now = t.at
    t.f()
  end
end

-- A callback API whose speed we control: the reply comes after `delay` seconds.
local function fetch(url, delay, cb)
  loop.after(delay, function() cb(nil, "<" .. url .. ">") end)
end

local function await_timeout(seconds, fn, ...)
  local co = assert(coroutine.running(), "await must be called inside a task")
  local settled, suspended, results = false, false, nil
  local function settle(...)                      -- the first of callback or timer wins
    if settled then return end                    -- the loser is ignored
    settled = true
    results = table.pack(...)
    if suspended then assert(coroutine.resume(co)) end
  end
  loop.after(seconds, function() settle("timeout") end)
  -- f(..., cb) would cut ... down to one value; append the callback explicitly.
  local args = table.pack(...)
  args[args.n + 1] = function(...) settle(...) end
  fn(table.unpack(args, 1, args.n + 1))
  if not settled then suspended = true; coroutine.yield() end
  local err = results[1]
  if err then error(err, 2) end
  return table.unpack(results, 2, results.n)
end

local function task(name, f)
  assert(coroutine.resume(coroutine.create(function()
    local ok, err = pcall(f)
    if not ok then print(("[%4.1f] %s failed: %s"):format(loop.now, name, err)) end
  end)))
end

task("fast", function()
  local body = await_timeout(2, fetch, "a", 0.5)
  print(("[%4.1f] fast got %s"):format(loop.now, body))
end)
task("slow", function()
  local body = await_timeout(1, fetch, "b", 3)  -- the reply at 3.0 must change nothing
  print("never printed", body)
end)
task("instant", function()                      -- a callback that fires before fn returns
  local body = await_timeout(1, function(cb) cb(nil, "cached") end)
  print(("[%4.1f] instant got %s"):format(loop.now, body))
end)
loop.run()
print(("[%4.1f] loop finished"):format(loop.now))  -- a second resume would have failed the assert
```

Output:

```text
[ 0.0] instant got cached
[ 0.5] fast got <a>
[ 1.0] slow failed: async2.lua:51: timeout
[ 3.0] loop finished
```

The slow request's callback fires at 3.0, after its task has already failed with `"timeout"`, and is ignored; a second resume of a finished coroutine would have made the `assert` in `settle` fail. The `instant` case covers a callback that fires before `fn` even returns, which a cache produces; the `suspended` flag makes sure the task is resumed only if it really yielded. Writing this solution also exposed a trap in Section 14.7's `await`: in a call such as `fn(..., cb)`, Lua cuts `...` down to exactly one value, because only a vararg expression in the last position expands. So `await(fetch, url, timeout)` would lose `timeout`, and an `await` with no arguments would pass `nil` before the callback. The version here builds the argument list explicitly, and the same change belongs in `await`.

## Chapter 15

1. A `show` function protects every conversion with `pcall`, quotes and truncates strings, and is used for locals, upvalues and an error object that is not a string. The handler also skips C frames, so that an error raised with `error(...)` reports the Lua function that called `error`, not `error` itself:

```lua
-- Exercise 15.1: a report with locals and upvalues, truncated strings, and no way for
-- a broken __tostring to break the report itself.
local MAX = 40

local function show(v)
  local ok, s = pcall(tostring, v)                     -- __tostring may raise
  if not ok then return ("<%s whose __tostring failed: %s>"):format(type(v), tostring(s)) end
  if type(v) == "string" then s = ("%q"):format(v) end
  if #s > MAX then s = s:sub(1, MAX) .. ("... (%d bytes)"):format(#s) end
  return s
end

local function report(err)
  local msg = type(err) == "string" and err or show(err)   -- the message itself is not cut
  local lines = { "error: " .. msg }
  local level = 2                                      -- the failing function, skipping
  while debug.getinfo(level, "S").what == "C" do       -- C functions such as error()
    level = level + 1
  end
  local info = debug.getinfo(level, "Slf")
  lines[#lines + 1] = ("  at %s:%d"):format(info.short_src, info.currentline)
  for i = 1, math.huge do
    local name, value = debug.getlocal(level, i)
    if not name then break end
    if name:sub(1, 1) ~= "(" then lines[#lines + 1] = ("  local %s = %s"):format(name, show(value)) end
  end
  for i = 1, math.huge do                              -- upvalues of the same function
    local name, value = debug.getupvalue(info.func, i)
    if not name then break end
    lines[#lines + 1] = ("  upvalue %s = %s"):format(name, show(value))
  end
  return table.concat(lines, "\n")
end

local evil = setmetatable({}, { __tostring = function() error("no string for you") end })
local log_prefix = ("[combat] "):rep(10)               -- a long string
local multiplier = 1.5

local function damage(target, amount)
  local scaled = amount * multiplier
  local tag = log_prefix .. target.name
  return target.hp - scaled                            -- target.hp is nil
end

print(select(2, xpcall(damage, report, { name = "crate" }, 10)))
print(select(2, xpcall(function() error(evil) end, report)))
```

Output:

```text
error: report2.lua:42: attempt to perform arithmetic on a nil value (field 'hp')
  at report2.lua:42
  local target = table: 0x55fe406e0f80
  local amount = 10
  local scaled = 15.0
  local tag = "[combat] [combat] [combat] [combat] [co... (97 bytes)
  upvalue multiplier = 1.5
  upvalue log_prefix = "[combat] [combat] [combat] [combat] [co... (92 bytes)
error: <table whose __tostring failed: report2.lua:35: no string for you>
  at report2.lua:46
  upvalue _ENV = table: 0x55fe406dac50
  upvalue evil = <table whose __tostring failed: report2.lua:35: no string for you>
```

The first report shows the two upvalues the failing function uses (`multiplier` and `log_prefix`), with the long string cut at 40 characters and its full length given. In the second, the error object's own `__tostring` raises an error, and the report says so instead of failing; without the `pcall`, the message handler would itself have raised an error, and Lua would have replaced the whole report with a bare "error in error handling". (Table addresses differ from run to run.)

2. Two versions of `with_lock`, each tried with two failures: inside `f`, the release of a second resource raises an error; and `f` is suspended in a task that is then cancelled:

```lua
-- Exercise 15.2: with_lock written with pcall and with <close>, under two failures.
local function new_lock(name)
  local lock = { name = name, held = false }
  function lock.acquire() assert(not lock.held, name .. " already held"); lock.held = true end
  function lock.release() lock.held = false end
  return lock
end

local function with_lock_pcall(lock, f, ...)
  lock.acquire()
  local r = table.pack(pcall(f, ...))
  lock.release()
  if not r[1] then error(r[2], 0) end
  return table.unpack(r, 2, r.n)
end

local function with_lock_close(lock, f, ...)
  lock.acquire()
  local _ <close> = setmetatable({}, { __close = function() lock.release() end })
  return f(...)
end

local function failing_resource()                     -- its release fails
  return setmetatable({}, { __close = function() error("file system went away", 0) end })
end

for _, impl in ipairs({ { "pcall", with_lock_pcall }, { "<close>", with_lock_close } }) do
  local name, with_lock = impl[1], impl[2]
  -- Failure 1: inside f, the release of a second resource raises an error.
  local lock = new_lock("save lock")
  local ok, err = pcall(with_lock, lock, function()
    local file <close> = failing_resource()
    return "saved"
  end)
  print(("%-8s release fails inside f: ok=%s err=%q, lock held afterwards: %s"):format(
    name, tostring(ok), tostring(err), tostring(lock.held)))
  -- Failure 2: f is suspended inside a task, and the task is cancelled.
  lock = new_lock("save lock")
  local co = coroutine.create(function()
    with_lock(lock, function() coroutine.yield("waiting for the disk") end)
  end)
  coroutine.resume(co)
  coroutine.close(co)
  print(("%-8s task cancelled inside f:  lock held afterwards: %s"):format(name, tostring(lock.held)))
end
```

Output:

```text
pcall    release fails inside f: ok=false err="file system went away", lock held afterwards: false
pcall    task cancelled inside f:  lock held afterwards: true
<close>  release fails inside f: ok=false err="file system went away", lock held afterwards: false
<close>  task cancelled inside f:  lock held afterwards: false
```

Both versions release the lock when the release of the second resource fails: that failure is an ordinary error propagating out of `f`, and both handle errors. They differ when the task is cancelled. `coroutine.close` discards the suspended frames without raising an error in them, so the `pcall` version never reaches its `lock.release()`, while the `<close>` variable's handler runs as part of closing the coroutine. That is the general reason to prefer `<close>` for cleanup in code that may run inside a scheduler's tasks.

3. The snapshot records, for every table reachable from the root (once each, so shared tables and cycles are fine), a shallow copy of its contents. Rollback clears each original table and refills it from its copy, so tables keep their identity:

```lua
-- Exercise 15.3: a transaction that snapshots nested tables and restores them in place,
-- so references to a nested table held elsewhere see the rollback too.
local function snapshot(root)
  local saved = {}                                     -- table -> shallow copy of its contents
  local function walk(t)
    if saved[t] then return end                        -- shared or cyclic: once is enough
    local copy = {}
    saved[t] = copy
    for k, v in pairs(t) do
      copy[k] = v
      if type(v) == "table" then walk(v) end
      if type(k) == "table" then walk(k) end
    end
  end
  walk(root)
  return saved
end

local function restore(saved)
  for t, copy in pairs(saved) do
    for k in pairs(t) do t[k] = nil end                -- clear, then refill: identity is kept
    for k, v in pairs(copy) do t[k] = v end
  end
end

local function transaction(t)
  local saved = snapshot(t)
  return setmetatable({}, { __close = function(_, err)
    if err then restore(saved); print("  rolled back: " .. tostring(err):gsub("^.-:%d+: ", "")) end
  end })
end

local player = { gold = 100, bag = { potions = 2, scrolls = { "fire" } } }
player.bag.owner = player                              -- a cycle, for good measure
local scrolls = player.bag.scrolls                     -- a reference held elsewhere

local function trade()
  local _ <close> = transaction(player)
  player.gold = player.gold - 30
  player.bag.potions = player.bag.potions + 1
  table.insert(player.bag.scrolls, "ice")
  player.bag.gem = { value = 50 }                      -- a new nested table
  error("the merchant changed their mind")
end

print(pcall(trade))
print(("gold %d, potions %d, scrolls %s, gem %s"):format(player.gold, player.bag.potions,
  table.concat(scrolls, ","), tostring(player.bag.gem)))
print("same scrolls table:", scrolls == player.bag.scrolls, "cycle intact:", player.bag.owner == player)
```

Output:

```text
  rolled back: the merchant changed their mind
false	deeptx.lua:43: the merchant changed their mind
gold 100, potions 2, scrolls fire, gem nil
same scrolls table:	true	cycle intact:	true
```

Restoring in place matters: another part of the program held a reference to the `scrolls` table, and it sees the rollback (`fire` only) because it is still the same table. A rollback that replaced nested tables with copies would have left that reference pointing at the changed version. The nested table created during the transaction (`gem`) disappears because its parent's contents are restored. The cost is proportional to everything reachable from the root, so for large state a real game would log changes instead of snapshotting.

4. Error objects get a `code`, and `retry` decides by the code alone, never by parsing the message:

```lua
-- Exercise 15.4: error objects with a code, and a handler that retries "busy" errors.
local Err = {}
Err.__index = Err
Err.__tostring = function(e)
  local s, cause = ("%s [%s]"):format(e.msg, e.code), e.cause
  while cause do
    if getmetatable(cause) == Err then
      s = s .. "\n  caused by: " .. cause.msg .. " [" .. cause.code .. "]"; cause = cause.cause
    else s = s .. "\n  caused by: " .. tostring(cause); cause = nil end
  end
  return s
end
local function new_err(code, msg, cause) return setmetatable({ code = code, msg = msg, cause = cause }, Err) end
local function code_of(e) return getmetatable(e) == Err and e.code or nil end

-- retry(f, ...): up to 3 attempts while f raises errors whose code is "busy".
local function retry(f, ...)
  local last
  for attempt = 1, 3 do
    local r = table.pack(pcall(f, ...))
    if r[1] then return table.unpack(r, 2, r.n) end
    last = r[2]
    if code_of(last) ~= "busy" then error(last, 0) end -- anything else: give up at once
    print(("  attempt %d: busy, retrying"):format(attempt))
  end
  error(new_err("gave_up", "still busy after 3 attempts", last), 0)
end

-- A save operation that is busy a given number of times, then succeeds.
local function make_save(busy_times)
  local calls = 0
  return function(slot)
    calls = calls + 1
    if calls <= busy_times then error(new_err("busy", "disk busy"), 0) end
    if slot == "corrupt" then error(new_err("corrupt", "save file is damaged"), 0) end
    return "saved to " .. slot
  end
end

print("busy twice:"); print("  ->", pcall(retry, make_save(2), "slot1"))
print("busy five times:")
local ok, e = pcall(retry, make_save(5), "slot1"); print("  ->", ok, tostring(e))
print("corrupt:")
ok, e = pcall(retry, make_save(0), "corrupt"); print("  ->", ok, tostring(e))
print("a plain Lua error:")
ok, e = pcall(retry, function() local t = nil; return t.x end); print("  ->", ok, tostring(e))
```

Output:

```text
busy twice:
  attempt 1: busy, retrying
  attempt 2: busy, retrying
  ->	true	saved to slot1
busy five times:
  attempt 1: busy, retrying
  attempt 2: busy, retrying
  attempt 3: busy, retrying
  ->	false	still busy after 3 attempts [gave_up]
  caused by: disk busy [busy]
corrupt:
  ->	false	save file is damaged [corrupt]
a plain Lua error:
  ->	false	retry.lua:46: attempt to index a nil value (local 't')
```

A busy disk that recovers on the third attempt succeeds; one that stays busy produces a `gave_up` error whose cause is the last `busy` error, so the chain explains what happened; a `corrupt` error and a plain Lua error (a string, with no code) are passed through at once, unchanged. Retrying only what is known to be transient is the important design choice: retrying a corrupt save or a programming error three times only delays the report.

5. The module looks `warn` up at call time rather than keeping a local copy, which is what lets the test replace it; under LuaJIT, which has no `warn`, it writes to standard error instead:

```lua
-- Exercise 15.5: warn once per deprecated name, tested by replacing warn.
local M = {}
local warned = {}

local function emit(...)                               -- look warn up at call time, so a test
  local w = rawget(_G, "warn")                         -- can replace it; LuaJIT has none
  if w then w(...) else io.stderr:write(table.concat({ ... }), "\n") end
end

function M.deprecate(name, f, instead)
  return function(...)
    if not warned[name] then
      warned[name] = true
      emit("deprecated: ", name, instead and (", use " .. instead .. " instead") or "")
    end
    return f(...)
  end
end
function M.reset() warned = {} end                      -- for tests

-- The test.
local captured = {}
local real_warn = warn
warn = function(...) captured[#captured + 1] = table.concat({ ... }) end

local api = {}
api.spawn = function(kind) return "spawned " .. kind end
api.create = M.deprecate("create", api.spawn, "spawn")
api.make = M.deprecate("make", api.spawn, "spawn")
for _ = 1, 5 do api.create("bat") end
api.make("orc"); api.make("orc")
print(api.create("troll"))

warn = real_warn
print(#captured .. " warning(s):")
for _, w in ipairs(captured) do print("  " .. w) end
assert(#captured == 2, "each name must warn exactly once")
print("test passed")
```

Output:

```text
spawned troll
2 warning(s):
  deprecated: create, use spawn instead
  deprecated: make, use spawn instead
test passed
```

Six calls to `create` and two to `make` produced exactly two warnings, one per name. The test puts the real `warn` back as soon as the calls are done. In a busted suite, install the replacement in `before_each` and restore it in `after_each` (or with `finally`), so that a test that fails halfway cannot leave the replacement installed for the tests after it.

## Chapter 16

1. and 2. `sched.new()` builds every piece of state (the clock, the heap, the signal lists, the task records and the error handler) inside the function, so each call returns a scheduler that shares nothing with any other. The module itself holds only the two heap functions, which have no state:

```lua
-- lantern/sched.lua: Exercise 16.1. The scheduler of Exercises 14.1 and 14.2, made a
-- constructor: sched.new() returns an independent scheduler with its own clock and tasks.
local M = {}
local EPS = 1e-9

local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = i // 2
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

function M.new()
  local sched = {}
  local now = 0
  local sleeping = {}        -- min-heap of { wake = t, co = co, token = n }
  local waiting = {}         -- signal name -> list of { co = co, token = n }
  local task = setmetatable({}, { __mode = "k" })    -- co -> { name, token, cancelled }
  local next_token = 0
  local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

  local function run(co, ...)
    local ok, err = coroutine.resume(co, ...)
    if not ok then
      on_error(task[co] and task[co].name or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
      coroutine.close(co)
    end
  end

  -- Resume co for the wait identified by token, if that wait is still pending.
  local function wake(co, token, ...)
    local t = task[co]
    if not t or t.cancelled or t.token ~= token or coroutine.status(co) ~= "suspended" then
      return false
    end
    t.token = nil                                   -- this wait is used up
    run(co, ...)
    return true
  end

  local function new_token(co)
    next_token = next_token + 1
    task[co].token = next_token
    return next_token
  end

  function sched.spawn(name, f, ...)
    local co = coroutine.create(f)
    task[co] = { name = name }
    run(co, ...)
    return co
  end

  function sched.wait(seconds)
    local co = coroutine.running()
    push(sleeping, { wake = now + seconds, co = co, token = new_token(co) })
    return coroutine.yield()
  end

  function sched.wait_signal(name)
    local co = coroutine.running()
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = new_token(co) }
    return coroutine.yield()
  end

  -- 14.2: whichever comes first. Returns "timeout", or the signal's values.
  function sched.wait_any(seconds, name)
    local co = coroutine.running()
    local token = new_token(co)                     -- one token shared by both entries
    push(sleeping, { wake = now + seconds, co = co, token = token, timeout = true })
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = token }
    return coroutine.yield()
  end

  function sched.signal(name, ...)
    local list = waiting[name]
    if not list then return 0 end
    waiting[name] = nil
    local n = 0
    for _, w in ipairs(list) do
      if wake(w.co, w.token, ...) then n = n + 1 end
    end
    return n
  end

  -- 14.1: cancel a task wherever it waits; its <close> variables run.
  function sched.cancel(co)
    local t = task[co]
    if not t or t.cancelled then return false end
    if coroutine.status(co) == "running" then error("a task cannot cancel itself; return instead", 2) end
    t.cancelled, t.token = true, nil                -- heap entries are skipped from now on
    for name, list in pairs(waiting) do             -- signal lists are cleaned at once
      for i = #list, 1, -1 do if list[i].co == co then table.remove(list, i) end end
      if #list == 0 then waiting[name] = nil end
    end
    local ok, err = coroutine.close(co)
    if not ok then on_error(t.name, "error while closing: " .. tostring(err)) end
    return true
  end

  function sched.update(dt)
    now = now + dt
    local due = {}
    while sleeping[1] and sleeping[1].wake <= now + EPS do
      local item = pop(sleeping)
      due[#due + 1] = item
    end
    for _, item in ipairs(due) do
      if item.timeout then wake(item.co, item.token, "timeout") else wake(item.co, item.token) end
    end
  end

  function sched.time() return now end
  function sched.count_sleeping() return #sleeping end
  function sched.set_error_handler(f) on_error = f end

  return sched
end

return M
```

The tests now make a fresh scheduler in `before_each`, instead of clearing `package.loaded` and requiring the module again, and one test checks that two schedulers really are independent. The two tests for Exercise 2 are at the end:

```lua
-- spec/sched_spec.lua: tests for lantern.sched (Exercises 16.1 and 16.2).
local Sched = require("lantern.sched")

describe("lantern.sched", function()
  local sched
  before_each(function() sched = Sched.new() end)   -- a fresh scheduler, no module reload

  it("wakes a task after its wait", function()
    local woke_at
    sched.spawn("t", function() sched.wait(1); woke_at = sched.time() end)
    for _ = 1, 9 do sched.update(0.1) end
    assert.is_nil(woke_at)
    sched.update(0.1)
    assert.near(1.0, woke_at, 1e-9)
  end)

  it("wakes tasks in order of their wake time", function()
    local order = {}
    for _, d in ipairs({ 3, 1, 2, 5, 4 }) do
      sched.spawn("t" .. d, function() sched.wait(d); order[#order + 1] = d end)
    end
    for _ = 1, 6 do sched.update(1) end
    assert.same({ 1, 2, 3, 4, 5 }, order)
  end)

  it("passes signal arguments to every waiter", function()
    local got = {}
    for i = 1, 2 do
      sched.spawn("w" .. i, function() got[i] = { sched.wait_signal("go") } end)
    end
    assert.equal(2, sched.signal("go", "now", 42))
    assert.same({ { "now", 42 }, { "now", 42 } }, got)
  end)

  it("keeps two schedulers independent", function()
    local other = Sched.new()
    local a, b = false, false
    sched.spawn("a", function() sched.wait(1); a = true end)
    other.spawn("b", function() other.wait(1); b = true end)
    sched.update(1)
    assert.is_true(a)
    assert.is_false(b)
  end)

  it("skips a task cancelled while asleep, and closes it", function()      -- 16.2
    local woke, closed = false, false
    local co = sched.spawn("sleeper", function()
      local _ <close> = setmetatable({}, { __close = function() closed = true end })
      sched.wait(1)
      woke = true
    end)
    assert.is_true(sched.cancel(co))
    assert.is_true(closed)
    for _ = 1, 3 do sched.update(1) end
    assert.is_false(woke)
    assert.equal(0, sched.count_sleeping())
  end)

  it("does not resume a waiter twice when it raises the signal itself", function()  -- 16.2
    local runs = 0
    sched.spawn("echo", function()
      while true do
        sched.wait_signal("go")
        runs = runs + 1
        sched.signal("go")           -- raised from inside its own handler
      end
    end)
    assert.equal(1, sched.signal("go"))
    assert.equal(1, runs)
    assert.equal(1, sched.signal("go"))   -- and it is still listening for the next one
    assert.equal(2, runs)
  end)

  it("reports a task's error to the handler and carries on", function()
    local msgs = {}
    sched.set_error_handler(function(name, msg) msgs[#msgs + 1] = name .. ": " .. msg end)
    sched.spawn("bad", function() sched.wait(1); error("boom") end)
    sched.update(1)
    assert.equal(1, #msgs)
    assert.matches("bad: .*boom", msgs[1])
  end)
end)
```

The second Exercise 2 test catches a real bug class. When `echo` raises `"go"` from inside its own handler, the signal list has already been taken and cleared, and `echo` has not yet called `wait_signal` again, so the inner `signal` finds nobody and returns 0. A version that walked the live list instead of taking it would meet `echo` again: when `echo` loops back to `wait_signal`, it appends a fresh registration to that same list, the outer loop reaches it, and `echo` is resumed again for the same signal, and again, forever.

3. The metatable records the file and line of the first assignment to each global, and allows the assignment when the assigning function is any file's main chunk (`what == "main"`), or C code such as `require` setting a module global:

```lua
-- strict2.lua: Exercise 16.3. Globals may be declared in the main chunk of any file;
-- strict.declared() reports which file declared each one first.
local declared = {}                       -- name -> "file:line" of the first declaration
local strict = {}

setmetatable(_G, {
  __newindex = function(t, k, v)
    if not declared[k] then
      local info = debug.getinfo(2, "Sl")
      if info.what ~= "main" and info.what ~= "C" then
        error(("assignment to undeclared global '%s'"):format(k), 2)
      end
      declared[k] = info.what == "C" and "(C)" or ("%s:%d"):format(info.short_src, info.currentline)
    end
    rawset(t, k, v)
  end,
  __index = function(_, k)
    if not declared[k] then error(("undeclared global '%s'"):format(k), 2) end
  end,
})

function strict.declared()
  local names = {}
  for k, where in pairs(declared) do names[#names + 1] = ("%-8s %s"):format(k, where) end
  table.sort(names)
  return names
end
return strict
```

Two small mods use it. `settings.lua` declares `VOLUME` and `DIFFICULTY` in its main chunk; `combat.lua` declares `SEED`, then misspells `DIFFICULTY` and assigns an undeclared `HITS` inside functions:

```lua
-- mods/combat.lua: declares one global, then misuses two inside functions.
SEED = 42
local M = {}
function M.damage(amount) return amount * (DIFICULTY == "hard" and 2 or 1) end  -- typo
function M.reset() HITS = 0 end                                   -- not declared anywhere
function M.louder() VOLUME = VOLUME + 0.1 end                     -- declared elsewhere: fine
return M
```

```lua
-- Exercise 16.3: globals declared in any file's main chunk.
package.path = "./?.lua;" .. package.path
local strict = require("strict2")
dofile("mods/settings.lua")
local combat = dofile("mods/combat.lua")
print(pcall(combat.damage, 10))
print(pcall(combat.reset))
combat.louder()
print("VOLUME", VOLUME)
for _, line in ipairs(strict.declared()) do print(line) end
```

Output:

```text
false	mods/combat.lua:4: undeclared global 'DIFICULTY'
false	mods/combat.lua:5: assignment to undeclared global 'HITS'
VOLUME	0.9
DIFFICULTY mods/settings.lua:3
SEED     mods/combat.lua:2
VOLUME   mods/settings.lua:2
```

Both mistakes are caught, with the line that made them, and `combat.louder` may update `VOLUME` because `settings.lua` declared it. The original `strict.lua` already accepted assignments from any main chunk, since `debug.getinfo` reports `"main"` for every file's top level; what this version adds is the record of where each global came from, which is what a reader of a mod-heavy codebase needs when a global's value surprises them.

4. The configuration language has two sections with typed fields, plus `bind "key" "action"`. `load` takes the file system as an optional argument, defaulting to `io.open`, and collects every problem with the line of the configuration file it came from instead of stopping at the first:

```lua
-- lantern/config.lua: Exercise 16.4. Load a configuration file written in a small DSL.
-- The file system is a parameter, so tests can pass a fake one.
local M = {}

local schema = {
  window = { width = "number", height = "number", fullscreen = "boolean" },
  audio  = { volume = "number", music = "boolean" },
}

local function default_read_file(path)
  local f, err = io.open(path, "r")
  if not f then return nil, err end
  local text = f:read("a")
  f:close()
  return text
end

-- load(path [, read_file]) -> config table, or nil and a list of problems.
function M.load(path, read_file)
  read_file = read_file or default_read_file
  local text, err = read_file(path)
  if not text then return nil, { err } end
  local config = { window = {}, audio = {}, bindings = {} }
  local problems = {}
  local function problem(msg)
    local info = debug.getinfo(3, "Sl")          -- the line in the configuration file
    problems[#problems + 1] = ("%s:%d: %s"):format(info.short_src, info.currentline, msg)
  end
  local env = {}
  for section, fields in pairs(schema) do       -- window { ... }, audio { ... }
    env[section] = function(t)
      if type(t) ~= "table" then problem(section .. " needs a table"); return end
      for k, v in pairs(t) do
        if not fields[k] then problem(("%s: unknown setting %q"):format(section, k))
        elseif type(v) ~= fields[k] then
          problem(("%s.%s must be a %s, not %s"):format(section, k, fields[k], type(v)))
        else config[section][k] = v end
      end
    end
  end
  function env.bind(key)                        -- bind "space" "jump"
    return function(action) config.bindings[key] = action end
  end
  local chunk, lerr = load(text, "@" .. path, "t", env)
  if not chunk then return nil, { lerr } end
  local ok, rerr = pcall(chunk)
  if not ok then return nil, { rerr } end
  if #problems > 0 then return nil, problems end
  return config
end

return M
```

```lua
-- spec/config_spec.lua: tests for lantern.config, with a fake file system.
local config = require("lantern.config")

local function fake_fs(files)
  return function(path)
    if files[path] then return files[path] end
    return nil, path .. ": No such file or directory"
  end
end

describe("lantern.config", function()
  it("loads a valid file", function()
    local fs = fake_fs({ ["game.cfg"] = [[
window { width = 1280, height = 720 }
audio { volume = 0.5 }
bind "space" "jump"
]] })
    local c = assert(config.load("game.cfg", fs))
    assert.same({ width = 1280, height = 720 }, c.window)
    assert.equal(0.5, c.audio.volume)
    assert.equal("jump", c.bindings.space)
  end)

  it("reports every problem with its line", function()
    local fs = fake_fs({ ["bad.cfg"] = "window { width = 'wide' }\naudio { loud = true }\n" })
    local c, problems = config.load("bad.cfg", fs)
    assert.is_nil(c)
    assert.same({
      "bad.cfg:1: window.width must be a number, not string",
      'bad.cfg:2: audio: unknown setting "loud"',
    }, problems)
  end)

  it("reports a missing file", function()
    local c, problems = config.load("none.cfg", fake_fs({}))
    assert.is_nil(c)
    assert.matches("No such file", problems[1])
  end)

  it("gives the file nothing but the DSL", function()
    local fs = fake_fs({ ["evil.cfg"] = "os.exit(1)" })
    local c, problems = config.load("evil.cfg", fs)
    assert.is_nil(c)
    assert.matches("attempt to index a nil value", problems[1])
  end)
end)
```

```text
$ cd proj && busted --lua=lua5.4 && luacheck -q --no-color lantern spec
++++++++++++++
14 successes / 0 failures / 0 errors / 0 pending : 0.007791 seconds
Total: 0 warnings / 0 errors in 7 files
```

The fake file system is a table of contents turned into a function with the same contract as the real one: text, or `nil` and an error message. Because the configuration file runs with only the DSL in its environment, the last test can show that `os.exit` is simply not there. The rockspec gains one line, `["lantern.config"] = "lantern/config.lua"`.

5. The entity binding from Chapter 9 needs nothing but its own source file, so the `builtin` build type can compile it with no makefile:

```lua
-- entity-0.1-1.rockspec: Exercise 16.5. The Chapter 9 entity binding as a rock.
rockspec_format = "3.0"
package = "entity"
version = "0.1-1"
source = { url = "git+https://example.com/entity.git", tag = "v0.1" }
description = {
  summary = "Lantern's Entity userdata type, as a C module.",
  license = "MIT",
}
dependencies = { "lua >= 5.4, < 5.6" }
build = {
  type = "builtin",                    -- no makefile: LuaRocks calls the C compiler itself
  modules = {
    entity = { sources = { "entity.c" } },   -- builds entity.so, which exports luaopen_entity
  },
}
```

```lua
-- try.lua: use the installed rock from the project tree.
package.cpath = "./rocks/lib/lua/5.4/?.so;" .. package.cpath
local Entity = require("entity")
local e = Entity(1, 2):move(3, 4)
print(e, package.searchpath("entity", package.cpath))
```

```text
$ cd rock && luarocks --lua-version=5.4 --tree=./rocks make > build.log 2>&1 && lua5.4 try.lua
Entity#1(4.0, 6.0)	./rocks/lib/lua/5.4/entity.so
  [C] entity 1 released
```

The second line of output is the binding's own `__gc` message from Chapter 9, printed when the state closes. `luarocks make` reads the rockspec in the current directory, compiles `entity.c` with the flags it found for Lua 5.4's headers, and installs `entity.so` under `rocks/lib/lua/5.4/`; `--tree` keeps it inside the project instead of the system tree. `try.lua` adds that directory to `package.cpath`; in a real project the same line comes from `luarocks path`, or from the host setting the path when it creates the state. The `source.url` is a placeholder: `make` builds from the local files and never fetches it, but `luarocks pack` and a published rock would.

## Chapter 17

1. The five probes, each written so that it runs everywhere and reports instead of failing:

```lua
-- features2.lua: Exercise 17.1. Five more rows for Chapter 17's feature table.
local function yes(b) return b and "yes" or "no" end
local rows = {
  { "math.ult",              yes(math.ult ~= nil) },
  { "utf8.char",             utf8 and utf8.char(72, 233, 8364) == "H\195\169\226\130\172" and "yes" or "no" },
  { "__close on files",      (function()
      local f = io.tmpfile()
      local mt = getmetatable(f)
      local has = type(mt) == "table" and mt.__close ~= nil
      f:close()
      return yes(has) end)() },
  { "%q round-trips 1/3",    (function()
      local ok, s = pcall(string.format, "%q", 1 / 3)
      if not ok then return "error" end
      local f = (loadstring or load)("return " .. s)
      return yes(f and f() == 1 / 3) end)() },
  { "# honours __len",       yes(#setmetatable({}, { __len = function() return 42 end }) == 42) },
}
for _, r in ipairs(rows) do print(r[2]) end
```

```text
$ sh compare2.sh
                       5.1      LuaJIT   5.4      5.5     
math.ult               no       no       yes      yes     
utf8.char              no       no       yes      yes     
__close on files       no       no       yes      yes     
%q round-trips 1/3     no       no       yes      yes     
# honours __len        no       no       yes      yes     
```

- **`math.ult`** (unsigned comparison) arrived with integers in 5.3; there is nothing to compare unsigned on 5.1 or LuaJIT, whose numbers are doubles (LuaJIT's 64-bit integers are FFI `cdata`, not Lua numbers).
- **`utf8.char`** arrived with the `utf8` library in 5.3. LuaJIT does not have the library, though LuaJIT strings hold UTF-8 bytes perfectly well.
- **`__close` on files** belongs to to-be-closed variables (5.4); with it, `local f <close> = io.open(...)` closes the file on any exit.
- **`%q` with floats.** From 5.4, `%q` writes a float in hexadecimal (`0x1.5555555555555p-2`), which reads back exactly. 5.1 and LuaJIT turn the number into a string with 14 significant digits and quote that, so `1/3` comes back as a string, and a shorter number than it was.
- **`#` and `__len`.** Only 5.2 and later consult `__len` for tables; 5.1 and LuaJIT ignore it and return the raw border, here 0.

2. `idiv` compiles the real `//` operator at run time where it exists, so this file still parses on 5.1 and LuaJIT; elsewhere it uses `math.floor(a / b)`, which is the same floor division on doubles. `tointeger` follows `math.tointeger` where it exists and imitates it elsewhere:

```lua
-- compat_num.lua: Exercise 17.2. idiv and tointeger that behave alike on every version.
local M = {}

-- Floor division. On 5.3+ the operator itself (compiled at run time, so that 5.1 and
-- LuaJIT can still parse this file); elsewhere math.floor of the quotient.
local native = (loadstring or load)("return function(a, b) return a // b end")
M.idiv = native and native() or function(a, b) return math.floor(a / b) end

-- tointeger: the integer value of x if x is a number with an exact integer value,
-- else nil. math.tointeger exists from 5.3; before that, numbers are doubles.
local mt_toint = math.tointeger
function M.tointeger(x)
  if type(x) ~= "number" then return nil end              -- strings too: as in 5.4.3+
  if mt_toint then return mt_toint(x) end
  if x ~= x or x == math.huge or x == -math.huge then return nil end
  if x ~= math.floor(x) then return nil end
  if x > 2^53 or x < -2^53 then return nil end              -- beyond 2^53 doubles skip integers
  if x == 0 then return 0 end                               -- -0.0 becomes 0, as in 5.3+
  return x
end
return M
```

```lua
-- Exercise 17.2: test idiv and tointeger with negative and large values.
package.path = "./?.lua;" .. package.path
local c = require("compat_num")
local show = function(v) return v == nil and "nil" or (string.format("%.17g", v):gsub("%.0+$", "")) end
local cases = { { 7, 2 }, { -7, 2 }, { 7, -2 }, { -7, -2 }, { 7.5, 2 }, { -0.5, 1 },
                { 2^53, 3 }, { -2^53 - 2, 4 } }
local out = {}
for _, p in ipairs(cases) do out[#out + 1] = show(c.idiv(p[1], p[2])) end
print("idiv:      " .. table.concat(out, " "))
out = {}
for _, x in ipairs({ 3, -3, 3.0, 3.5, -0.0, 2^31, 2^53, 2^63, 1/0, "7" }) do
  out[#out + 1] = show(c.tointeger(x))
end
print("tointeger: " .. table.concat(out, " "))
```

Output:

```text
idiv:      3 -4 -4 3 3 -1 3002399751580330 -2251799813685249
tointeger: 3 -3 3 nil 0 2147483648 9007199254740992 nil nil nil
```

All four implementations print the same two lines, which is the test. The values chosen are the ones that differ between naive implementations: `-7 // 2` is `-4` (floor, not truncation toward zero as in C); `7.5 // 2` is `3` (a float in 5.4, printed without its `.0` here); `2^53` divides exactly; and `tointeger(2^53)` is an integer but `2^63` is not, because a double that large is beyond what an integer can hold on 5.4 and beyond the 2^53 range where every integer is representable on 5.1. Two decisions are worth stating. `tointeger("7")` is `nil` everywhere: 5.4.3 and later reject strings, and earlier 5.4 releases converted them, so the portable rule is "numbers only". And `-0.0` becomes `0`, as `math.tointeger` does.

3. Three changes make the scheduler portable. `i // 2` becomes `math.floor(i / 2)`; `coroutine.close` is looked up once with `rawget` and called only if it exists; and `<close>` variables, which 5.1 and LuaJIT cannot parse, are replaced by `sched.defer(f)`, which registers a cleanup function that runs when the task finishes, fails or is cancelled, newest first, each under `pcall`:

```lua
-- lantern/sched.lua: Exercise 17.3. The scheduler of Exercise 16.1, ported to run on
-- LuaJIT and Lua 5.1 as well: no //, and cleanup through sched.defer instead of <close>.
local M = {}
local EPS = 1e-9
local co_close = rawget(coroutine, "close")   -- 5.4+ only: a feature test, not a version test

local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = math.floor(i / 2)
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end

local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

function M.new()
  local sched = {}
  local now = 0
  local sleeping = {}        -- min-heap of { wake = t, co = co, token = n }
  local waiting = {}         -- signal name -> list of { co = co, token = n }
  local task = setmetatable({}, { __mode = "k" })    -- co -> { name, token, cancelled, cleanups }
  local next_token = 0
  local on_error = function(name, msg) print("task " .. name .. " failed: " .. msg) end

  -- Run a task's cleanup functions, newest first, each protected.
  local function cleanup(co)
    local t = task[co]
    local list = t and t.cleanups
    if not list then return end
    t.cleanups = nil
    for i = #list, 1, -1 do
      local ok, err = pcall(list[i])
      if not ok then on_error(t.name, "error in cleanup: " .. tostring(err)) end
    end
  end

  local function run(co, ...)
    local ok, err = coroutine.resume(co, ...)
    if not ok then
      on_error(task[co] and task[co].name or "?", debug.traceback(co, tostring(err)):match("^[^\n]*"))
    end
    if coroutine.status(co) == "dead" then cleanup(co) end   -- finished or failed
  end

  -- Resume co for the wait identified by token, if that wait is still pending.
  local function wake(co, token, ...)
    local t = task[co]
    if not t or t.cancelled or t.token ~= token or coroutine.status(co) ~= "suspended" then
      return false
    end
    t.token = nil                                   -- this wait is used up
    run(co, ...)
    return true
  end

  local function new_token(co)
    next_token = next_token + 1
    task[co].token = next_token
    return next_token
  end

  function sched.spawn(name, f, ...)
    local co = coroutine.create(f)
    task[co] = { name = name }
    run(co, ...)
    return co
  end

  function sched.wait(seconds)
    local co = coroutine.running()
    push(sleeping, { wake = now + seconds, co = co, token = new_token(co) })
    return coroutine.yield()
  end

  function sched.wait_signal(name)
    local co = coroutine.running()
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = new_token(co) }
    return coroutine.yield()
  end

  -- 14.2: whichever comes first. Returns "timeout", or the signal's values.
  function sched.wait_any(seconds, name)
    local co = coroutine.running()
    local token = new_token(co)                     -- one token shared by both entries
    push(sleeping, { wake = now + seconds, co = co, token = token, timeout = true })
    local list = waiting[name] or {}
    waiting[name] = list
    list[#list + 1] = { co = co, token = token }
    return coroutine.yield()
  end

  function sched.signal(name, ...)
    local list = waiting[name]
    if not list then return 0 end
    waiting[name] = nil
    local n = 0
    for _, w in ipairs(list) do
      if wake(w.co, w.token, ...) then n = n + 1 end
    end
    return n
  end

  -- defer(f): call f when the current task ends, fails or is cancelled (the portable
  -- stand-in for a <close> variable).
  function sched.defer(f)
    local t = task[coroutine.running()]
    assert(t, "defer must be called inside a task")
    t.cleanups = t.cleanups or {}
    t.cleanups[#t.cleanups + 1] = f
  end

  function sched.cancel(co)
    local t = task[co]
    if not t or t.cancelled then return false end
    if coroutine.status(co) == "running" then error("a task cannot cancel itself; return instead", 2) end
    t.cancelled, t.token = true, nil
    for name, list in pairs(waiting) do
      for i = #list, 1, -1 do if list[i].co == co then table.remove(list, i) end end
      if #list == 0 then waiting[name] = nil end
    end
    cleanup(co)
    if co_close then co_close(co) end                     -- 5.4+: also free its stack now
    return true
  end

  function sched.update(dt)
    now = now + dt
    local due = {}
    while sleeping[1] and sleeping[1].wake <= now + EPS do
      local item = pop(sleeping)
      due[#due + 1] = item
    end
    for _, item in ipairs(due) do
      if item.timeout then wake(item.co, item.token, "timeout") else wake(item.co, item.token) end
    end
  end

  function sched.time() return now end
  function sched.count_sleeping() return #sleeping end
  function sched.set_error_handler(f) on_error = f end

  return sched
end

return M
```

The tests change the same way: the `<close>` variable in the cancellation test becomes a `sched.defer`, and one new test checks that cleanups also run when a task finishes normally or fails. Busted runs on LuaJIT and on 5.4 from the same LuaRocks tree; on 5.5, which has no LuaRocks tree here, a 40-line runner that provides `describe`, `it`, `before_each` and the handful of assertions the spec uses runs the same file:

```text
$ cd port && busted --lua=luajit && busted --lua=lua5.4 && lua5.5 mini_busted.lua spec/sched_spec.lua && luacheck -q --no-color --std luajit lantern
++++++++
8 successes / 0 failures / 0 errors / 0 pending : 0.002541 seconds
++++++++
8 successes / 0 failures / 0 errors / 0 pending : 0.004429 seconds
ok 1 - lantern.sched wakes a task after its wait
ok 2 - lantern.sched wakes tasks in order of their wake time
ok 3 - lantern.sched passes signal arguments to every waiter
ok 4 - lantern.sched keeps two schedulers independent
ok 5 - lantern.sched skips a task cancelled while asleep, and closes it
ok 6 - lantern.sched does not resume a waiter twice when it raises the signal itself
ok 7 - lantern.sched runs deferred cleanups when a task finishes or fails
ok 8 - lantern.sched reports a task's error to the handler and carries on
1..8
Total: 0 warnings / 0 errors in 1 file
```

`defer` is less convenient than `<close>`, because a task must call it explicitly, but it has one advantage: it works for cleanups registered in a loop or conditionally, which a `<close>` variable, tied to one block, does not. Once the scheduler runs on 5.4 and 5.5 only, the deferred functions can go back to being `<close>` variables without changing the tests' expectations.

4. Assignments to loop variables are compile errors in 5.5, so the scanner lets Lua 5.5's own compiler find them, with `load`. Uses of `global` as a name still compile in a stock 5.5.1 build, because `LUA_COMPAT_GLOBAL` keeps `global` a contextual keyword, so a small lexer finds those: it blanks out comments and strings (keeping newlines, so line numbers survive) and then looks for `global` that does not start a declaration:

```lua
-- scan55.lua: Exercise 17.4. Report Lua 5.5 porting hazards in source files.
-- Run it with Lua 5.5: compiling each file finds assignments to loop variables (and
-- reports the first per file); a small lexer finds uses of `global` as a name, which
-- stock 5.5 still accepts (LUA_COMPAT_GLOBAL) but a strict build rejects.

-- Blank out comments and string literals, keeping newlines so line numbers survive.
local function strip(src)
  local out, i, n = {}, 1, #src
  local function blank(s) return (s:gsub("[^\n]", " ")) end
  while i <= n do
    local c = src:sub(i, i)
    local long = src:match("^%-%-%[(=*)%[", i) or (c == "[" and src:match("^%[(=*)%[", i))
    if src:sub(i, i + 1) == "--" then
      local eq = src:match("^%-%-%[(=*)%[", i)
      local stop
      if eq then stop = select(2, src:find("]" .. eq .. "]", i, true)) or n
      else stop = (src:find("\n", i, true) or n + 1) - 1 end
      out[#out + 1] = blank(src:sub(i, stop)); i = stop + 1
    elseif long then
      local stop = select(2, src:find("]" .. long .. "]", i, true)) or n
      out[#out + 1] = blank(src:sub(i, stop)); i = stop + 1
    elseif c == '"' or c == "'" then
      local j = i + 1
      while j <= n and src:sub(j, j) ~= c do
        if src:sub(j, j) == "\\" then j = j + 1 end
        j = j + 1
      end
      out[#out + 1] = blank(src:sub(i, j)); i = j + 1
    else
      out[#out + 1] = c; i = i + 1
    end
  end
  return table.concat(out)
end

local function scan(path)
  local f = assert(io.open(path, "r"))
  local src = f:read("a")
  f:close()
  local found = {}
  local chunk, err = load(src, "@" .. path, "t")
  if not chunk then
    local line, msg = err:match(":(%d+): (.*)")
    if msg and msg:find("attempt to assign to const variable") then
      found[#found + 1] = { tonumber(line), "assignment to a loop variable (" .. msg .. ")" }
    else
      found[#found + 1] = { tonumber(line) or 0, "does not compile: " .. (msg or err) }
    end
  end
  local code, lineno = strip(src), 1
  for line in (code .. "\n"):gmatch("(.-)\n") do
    for pos, after in line:gmatch("()%f[%w_]global%f[^%w_]%s*(.?)") do
      -- `global x`, `global<const> ...`, `global function`, `global *` are 5.5 declarations;
      -- anything else (an assignment, a field, a parameter) uses `global` as a name.
      local before = line:sub(1, pos - 1)
      local declaration = before:match("^%s*$") and after:match("[%a_<*]")
      if not declaration then found[#found + 1] = { lineno, "'global' used as a name" } end
    end
    lineno = lineno + 1
  end
  table.sort(found, function(a, b) return a[1] < b[1] end)
  for _, h in ipairs(found) do print(("%s:%d: %s"):format(path, h[1], h[2])) end
  return #found
end

local total = 0
for _, path in ipairs(arg) do total = total + scan(path) end
print(("%d hazard(s) in %d file(s)"):format(total, #arg))
```

Three sample files: one with both hazards and the word `global` in a string and a comment, one with nothing to change, and one with an ordinary syntax error:

```lua
-- old/inventory.lua: written for Lua 5.4.
local global = { items = {} }          -- a variable called "global"
local function trim_all(list)
  for i = 1, #list do
    local s = list[i]
    for j = 1, 3 do
      j = j + 1                        -- assigns to the loop variable
    end
    list[i] = s:match("^%s*(.-)%s*$")
  end
end
local note = "the word global in a string is fine" -- global in a comment is fine too
return { global = global, trim_all = trim_all }
```

```text
$ lua5.5 scan55.lua old/inventory.lua old/ok.lua old/broken.lua
old/inventory.lua:2: 'global' used as a name
old/inventory.lua:7: assignment to a loop variable (attempt to assign to const variable 'j')
old/inventory.lua:13: 'global' used as a name
old/inventory.lua:13: 'global' used as a name
old/broken.lua:2: does not compile: unexpected symbol near '='
5 hazard(s) in 3 file(s)
```

Three limits of this approach are worth knowing. The compiler stops at the first error, so a file with two loop-variable assignments reports only the first; fix it and run again. A syntax error unrelated to 5.5 hides any loop-variable assignment after it, which is why it is reported rather than skipped. And the lexer is deliberately simple: it does not understand `[==[` strings that contain their own closing bracket of a different level, which real code almost never does. The scanner must run on 5.5 itself, since 5.4's compiler accepts assignments to loop variables.

5. The workload is Chapter 5's: 200,000 long-lived entity tables, then 300 frames that each create 3,000 short-lived vectors. Standalone Lua 5.4 starts in generational mode, which ignores the pause, so the script switches 5.4 and 5.5 to incremental mode first, to compare like with like; LuaJIT is incremental anyway:

```lua
-- gc_pause.lua: Exercise 17.5. Chapter 5's workload in incremental mode, with the
-- default pause and with compat.gc_param("pause", 150).
package.path = "./?.lua;" .. package.path
local compat = require("compat")
local pause = tonumber(arg and arg[1])

if _VERSION ~= "Lua 5.1" then           -- 5.4 and 5.5 (LuaJIT reports "Lua 5.1")
  collectgarbage("incremental")       -- standalone 5.4 starts in generational mode
end
local before = compat.gc_param("pause")             -- nil where it cannot be read (5.4)
if pause then compat.gc_param("pause", pause) end

local world = {}
for i = 1, 200000 do world[i] = { id = i, x = i, y = -i, tags = { "a", "b" } } end
collectgarbage(); collectgarbage()
local live = collectgarbage("count")
local peak, t0 = 0, os.clock()
for frame = 1, 300 do
  for i = 1, 3000 do
    local v = { x = i, y = frame }
    local w = { x = v.x * 2, y = v.y * 2 }
  end
  local kb = collectgarbage("count")
  if kb > peak then peak = kb end
end
print(("%-11s pause %-8s live %5.1f MB  peak %5.1f MB (%.2fx live)  %4.0f ms"):format(
  jit and (jit.status() and "LuaJIT" or "LuaJIT -joff") or _VERSION, pause and tostring(pause) or ("default" .. (before and "=" .. before or "")),
  live / 1024, peak / 1024, peak / live, (os.clock() - t0) * 1000))
```

```text
$ sh gc_compare.sh
LuaJIT      pause default=200 live  49.3 MB  peak  49.4 MB (1.00x live)     0 ms
LuaJIT      pause 150      live  49.3 MB  peak  49.4 MB (1.00x live)     0 ms
LuaJIT -joff pause default=200 live  49.3 MB  peak 121.2 MB (2.46x live)   181 ms
LuaJIT -joff pause 150      live  49.3 MB  peak  96.9 MB (1.96x live)   216 ms
Lua 5.4     pause default  live  49.8 MB  peak 100.0 MB (2.01x live)   423 ms
Lua 5.4     pause 150      live  49.8 MB  peak  74.1 MB (1.49x live)   430 ms
Lua 5.5     pause default=250 live  43.1 MB  peak 118.4 MB (2.75x live)   262 ms
Lua 5.5     pause 150      live  43.1 MB  peak  75.2 MB (1.74x live)   330 ms
```

The pause decides when a new cycle starts: when the heap reaches that percentage of the memory that survived the last collection. With incremental collection, peak memory tracks it: 5.4 runs at about twice the live data with its default pause of 200, and about one and a half times with 150. 5.5's default pause is 250, so its default peak is higher still, and 150 brings it down by more. In exchange, a lower pause starts cycles sooner, so the collector does more work; the timings show a small cost, though they vary from run to run.

LuaJIT needs two rows. With the JIT on, peak memory equals live memory, because the compiler's allocation sinking sees that the temporary vectors never escape the loop and never allocates them at all: there is nothing for the pause to act on. The timing agrees, since the whole loop of 900,000 iterations takes about a millisecond. With `-joff`, the interpreter allocates every vector, and the pause behaves as on 5.4, starting from LuaJIT's default of 200. Its peak at the same pause is higher than 5.4's, because LuaJIT's collector and table layout differ from 5.4's, so equal settings do not give equal peaks. The lesson for tuning is that the same setting means different things on different implementations, so measure on the one you ship.

## Chapter 18

All five solutions are applied to one file, `lantern/runtime2.lua`, so that they can be tested together; each change is marked with its exercise number:

```lua
-- lantern/runtime2.lua: the Chapter 18 runtime with the exercises applied:
-- a heap of sleeping tasks (18.1), locked strings and a size-checked string.rep (18.2),
-- an owner hook for per-script memory budgets (18.3), save and load (18.4), and the
-- portability changes that let it run on LuaJIT as well as 5.4 and 5.5 (18.5).
local R = {}
R.__index = R

local STEP = 1000
local EPS = 1e-9
local STOP = setmetatable({}, { __tostring = function() return "budget exceeded" end })
-- 18.5: what differs between LuaJIT and 5.4/5.5 comes from Chapter 17's compat module;
-- the two names it lacks are looked up with rawget, so luacheck passes with --std luajit
-- and with --std lua54.
local compat = require("compat")
local pack, unpack, load = compat.pack, compat.unpack, compat.load
local co_close = rawget(coroutine, "close")         -- 5.4+; LuaJIT's dead coroutines just go
local jit = rawget(_G, "jit")

local function copy(t) local c = {}; for k, v in pairs(t) do c[k] = v end; return c end

-- 18.2: the string metatable is shared by every script, so lock it once, with a guarded
-- copy of the library behind it (Section 11.4).
local MAX_STRING = 1024 * 1024
local real_rep = string.rep
local function s_rep(s, n, sep)
  local size = #s * n + (sep and #sep * (n - 1) or 0)
  if size > MAX_STRING then error("string.rep result too large", 2) end
  return real_rep(s, n, sep)
end
local function lock_strings()
  local mt = debug.getmetatable("")                  -- getmetatable sees false once locked
  if mt.__metatable ~= nil then return end           -- already locked by an earlier runtime
  local guarded = copy(string)
  guarded.rep, guarded.dump = s_rep, nil
  mt.__index = guarded
  mt.__metatable = false
end

-- 18.1: a binary min-heap of { wake, co, token }.
local function push(heap, item)
  heap[#heap + 1] = item
  local i = #heap
  while i > 1 do
    local p = math.floor(i / 2)                      -- not //: LuaJIT cannot parse it
    if heap[p].wake <= item.wake then break end
    heap[i], heap[p] = heap[p], item
    i = p
  end
end
local function pop(heap)
  local top, last = heap[1], heap[#heap]
  heap[#heap] = nil
  local n = #heap
  if n > 0 then
    local i = 1
    while true do
      local l, r, m = 2 * i, 2 * i + 1, i
      if l <= n and heap[l].wake < (m == i and last or heap[m]).wake then m = l end
      if r <= n and heap[r].wake < (m == i and last or heap[m]).wake then m = r end
      if m == i then break end
      heap[i] = heap[m]; i = m
    end
    heap[i] = last
  end
  return top
end

function R.new(opts)
  opts = opts or {}
  lock_strings()
  local self = setmetatable({
    budget = opts.budget or 200000,
    read_file = opts.read_file,
    write_file = opts.write_file,                    -- 18.4
    set_owner = opts.set_owner or function() end,    -- 18.3: the host's allocator hook
    log = opts.log or print,
    now = 0, frame = 0, next_token = 0,
    scripts = {},       -- name -> { module, used, disabled, entities = {} }
    tasks = {},         -- coroutine -> { script, entity, token }
    heap = {},          -- 18.1: sleeping tasks
    signals = {},       -- signal name -> list of { co, token }
    profile = nil,
    rules = {},
    encoders = {},      -- 18.4: field signature -> generated encoder
  }, R)
  self.hook = self:_meter()
  return self
end

-- 18.5: one hook for all tasks, which finds the running task's script itself. Under
-- LuaJIT a hook is global rather than per coroutine, so a hook per script (as in the
-- chapter) would charge every script to whichever one was started last.
function R:_meter()
  return function()
    local t = self.tasks[coroutine.running()]
    if not t then return end                         -- host code (LuaJIT's hook is global)
    local s = self.scripts[t.script]
    s.used = s.used + STEP
    local p = self.profile
    if p then
      local info = debug.getinfo(2, "Sl")
      if info then
        local key = info.short_src .. ":" .. info.currentline
        p.samples[key] = (p.samples[key] or 0) + 1
        p.total = p.total + 1
      end
    end
    if s.used > self.budget then error(STOP, 0) end
  end
end

function R:_token(co)
  self.next_token = self.next_token + 1
  self.tasks[co].token = self.next_token
  return self.next_token
end

function R:_env(script)
  local rt = self
  local env = {
    assert = assert, error = error, ipairs = ipairs, pairs = pairs, next = next,
    select = select, tonumber = tonumber, tostring = tostring, type = type,
    math = copy(math), string = copy(string), table = copy(table),
  }
  env.string.rep, env.string.dump = s_rep, nil       -- 18.2
  env.pcall = function(f, ...)
    local r = pack(pcall(f, ...))
    if not r[1] and r[2] == STOP then error(STOP, 0) end
    return unpack(r, 1, r.n)
  end
  function env.say(...) rt.log(("[%s] %s"):format(script, table.concat({ ... }, " "))) end
  function env.wait(seconds)
    local co = coroutine.running()
    push(rt.heap, { wake = rt.now + seconds, co = co, token = rt:_token(co) })
    return coroutine.yield()
  end
  function env.wait_signal(name)
    local co = coroutine.running()
    local list = rt.signals[name] or {}
    rt.signals[name] = list
    list[#list + 1] = { co = co, token = rt:_token(co) }
    return coroutine.yield()
  end
  function env.signal(name, ...) rt:signal(name, ...) end
  return env
end

function R:_compile(name)
  local src = assert(self.read_file("scripts/" .. name .. ".lua"))
  local chunk, err = load(src, "@scripts/" .. name .. ".lua", self:_env(name))
  if not chunk then return nil, err end
  if jit then jit.off(chunk, true) end               -- 18.5: compiled code skips count hooks
  self.set_owner(name)
  local ok, mod = pcall(chunk)
  self.set_owner(nil)
  if not ok then return nil, tostring(mod) end
  if type(mod) ~= "table" or type(mod.start) ~= "function" then
    return nil, name .. ": a script must return a table with a start function"
  end
  return mod
end

function R:_start_task(name, entity)
  local co = coroutine.create(self.scripts[name].module.start)
  debug.sethook(co, self.hook, "", STEP)
  self.tasks[co] = { script = name, entity = entity }
  self:_resume(co, entity)
end

function R:_resume(co, ...)
  local t = self.tasks[co]
  t.token = nil                                      -- the wait that resumed it is used up
  self.set_owner(t.script)                           -- 18.3: charge this script's allocations
  local ok, err = coroutine.resume(co, ...)
  self.set_owner(nil)
  if not ok then
    if err == STOP then self:quarantine(t.script, "instruction budget exceeded")
    elseif err == "not enough memory" then self:quarantine(t.script, "memory budget exceeded")
    else
      local msg = type(err) == "string" and err or ("a " .. type(err) .. " was raised")
      self.log(("error in %s: %s"):format(t.script, msg))
      self:_end_task(co)
    end
  elseif coroutine.status(co) == "dead" then
    self:_end_task(co)
  end
end

function R:_end_task(co)
  self.tasks[co] = nil                               -- its heap and signal entries go stale
  if co_close then co_close(co) end
end

function R:spawn(name, entity)
  local s = self.scripts[name]
  if not s then
    local mod, err = self:_compile(name)
    if not mod then self.log("cannot load " .. name .. ": " .. err); return end
    s = { module = mod, used = 0, entities = {} }
    self.scripts[name] = s
  end
  entity = entity or {}
  s.entities[#s.entities + 1] = entity
  self:_start_task(name, entity)
  return entity
end

function R:_stop_tasks(name)
  for co, t in pairs(self.tasks) do
    if t.script == name then self:_end_task(co) end
  end
end

function R:reload(name)
  local s = self.scripts[name]
  local mod, err = self:_compile(name)
  if not mod then return self.log("reload of " .. name .. " rejected: " .. err) end
  self:_stop_tasks(name)
  s.module, s.disabled, s.used = mod, false, 0
  for _, e in ipairs(s.entities) do self:_start_task(name, e) end
  self.log("reloaded " .. name)
end

function R:quarantine(name, why)
  self.scripts[name].disabled = true
  self:_stop_tasks(name)
  self.log(("script %s disabled: %s"):format(name, why))
end

function R:signal(name, ...)
  local list = self.signals[name]
  self.signals[name] = nil
  for _, w in ipairs(list or {}) do
    local t = self.tasks[w.co]
    if t and t.token == w.token then self:_resume(w.co, ...) end
  end
end

function R:load_rules(src)
  local rules = self.rules
  local function command(kind) return function(arg) return { kind, arg } end end
  local dsl = { say = command("say"), signal = command("signal"), spawn = command("spawn") }
  function dsl.when(event) return function(place) return function(cmds)
    rules[#rules + 1] = { event = event, place = place, commands = cmds }
  end end end
  assert(load(src, "=rules", dsl))()
end

function R:fire(event, place)
  for _, r in ipairs(self.rules) do
    if r.event == event and r.place == place then
      for _, c in ipairs(r.commands) do
        if c[1] == "say" then self.log("[rules] " .. c[2])
        elseif c[1] == "signal" then self:signal(c[2])
        elseif c[1] == "spawn" then self:spawn(c[2]) end
      end
    end
  end
end

-- 18.1: pop only the tasks that are due, instead of scanning every task.
function R:update(dt)
  self.now, self.frame = self.now + dt, self.frame + 1
  for _, s in pairs(self.scripts) do s.used = 0 end
  local due = {}
  while self.heap[1] and self.heap[1].wake <= self.now + EPS do due[#due + 1] = pop(self.heap) end
  for _, item in ipairs(due) do
    local t = self.tasks[item.co]
    if t and t.token == item.token and not self.scripts[t.script].disabled then
      self:_resume(item.co)
    end
  end
  local p = self.profile
  if p then
    p.frames_left = p.frames_left - 1
    if p.frames_left == 0 then self.profile = nil; self:_report(p) end
  end
end

function R:_report(p)
  local rows = {}
  for k, n in pairs(p.samples) do rows[#rows + 1] = { k, n } end
  table.sort(rows, function(a, b) return a[2] > b[2] or (a[2] == b[2] and a[1] < b[1]) end)
  self.log(("profile: %d samples"):format(p.total))
  for i = 1, math.min(3, #rows) do
    self.log(("  %3.0f%%  %s"):format(rows[i][2] / p.total * 100, rows[i][1]))
  end
end

-- 18.4: an encoder generated for each set of field names (Section 12.4): straight-line
-- code that writes one entity as E{...}. Numbers use %.17g so floats round-trip exactly;
-- booleans are written by hand, because LuaJIT's %q quotes them as strings.
local function value(v)
  local tv = type(v)
  if tv == "number" then
    if v ~= v or v == math.huge or v == -math.huge then error("cannot save " .. tostring(v)) end
    return ("%.17g"):format(v)
  elseif tv == "boolean" then return tostring(v)
  else return ("%q"):format(v) end
end

local function encoder_for(keys)
  local src = { "local format, value = ...\nreturn function(script, e)\n  return format('E{script=%q', script)" }
  for _, k in ipairs(keys) do
    src[#src + 1] = ("\n    .. %q .. value(e[%q])"):format(", [" .. ("%q"):format(k) .. "]=", k)
  end
  src[#src + 1] = "\n    .. '}'\nend\n"
  return assert(load(table.concat(src), "=encoder", {}))(string.format, value)
end

function R:save()
  local out = {}
  local names = {}
  for name in pairs(self.scripts) do names[#names + 1] = name end
  table.sort(names)
  for _, name in ipairs(names) do
    for _, e in ipairs(self.scripts[name].entities) do
      local keys = {}
      for k, v in pairs(e) do
        local tv = type(v)
        if type(k) == "string" and (tv == "number" or tv == "string" or tv == "boolean") then
          keys[#keys + 1] = k
        end
      end
      table.sort(keys)
      local sig = table.concat(keys, "\0")
      local enc = self.encoders[sig]
      if not enc then enc = encoder_for(keys); self.encoders[sig] = enc end
      out[#out + 1] = enc(name, e)
    end
  end
  return table.concat(out, "\n") .. "\n"
end

function R:load_state(text)
  local records = {}
  local chunk, err = load(text, "=save", { E = function(t) records[#records + 1] = t end })
  if not chunk then return nil, err end
  local ok, rerr = pcall(chunk)
  if not ok then return nil, rerr end
  for name, s in pairs(self.scripts) do self:_stop_tasks(name); s.entities = {} end
  for _, rec in ipairs(records) do
    local name = rec.script
    rec.script = nil
    if self.scripts[name] then self.scripts[name].disabled = false; self:spawn(name, rec)
    else self.log("load: no script called " .. tostring(name)) end
  end
  return #records
end

function R:command(line)
  local cmd, arg = line:match("^(%S+)%s*(.*)$")
  if cmd == "profile" then
    self.profile = { frames_left = tonumber(arg) or 60, samples = {}, total = 0 }
    self.log("profiling the next " .. self.profile.frames_left .. " frames")
  elseif cmd == "reload" then self:reload(arg)
  elseif cmd == "save" then
    local path = arg ~= "" and arg or "save.dat"
    self.write_file(path, self:save())
    self.log("saved to " .. path)
  elseif cmd == "load" then
    local path = arg ~= "" and arg or "save.dat"
    local n, err = self:load_state(assert(self.read_file(path)))
    self.log(n and ("loaded %d entities from %s"):format(n, path) or ("load failed: " .. err))
  elseif cmd == "stats" then
    local names = {}
    for n, s in pairs(self.scripts) do
      names[#names + 1] = ("%s(%d%s)"):format(n, #s.entities, s.disabled and ", disabled" or "")
    end
    table.sort(names)
    local n = 0
    for _ in pairs(self.tasks) do n = n + 1 end
    self.log(("frame %d: %d tasks; scripts: %s"):format(self.frame, n, table.concat(names, " ")))
  else self.log("unknown command: " .. line) end
end

return R
```

1. Sleeping tasks go into the binary heap from Chapter 14, keyed by wake time, with the token scheme from Exercise 14.1: each wait records a fresh token in the task, and an entry whose token no longer matches (because the task was reloaded, quarantined or woken by something else) is skipped when it comes out of the heap. `update` pops only the tasks that are due, instead of scanning all of them:

```lua
-- bench_heap.lua: Exercise 18.1. Frame time with 10,000 sleeping tasks, scanning every
-- task each frame (lantern.runtime) against a heap of wake times (lantern.runtime2).
package.path = "./?.lua;" .. package.path
local files = { ["scripts/sleeper.lua"] = [[
return { start = function(self)
  while true do wait(self.nap) end                 -- naps of 5 to 50 seconds
end }]] }

local function run(module_name)
  local R = require(module_name)
  local rt = R.new({ read_file = function(p) return files[p] end, log = function() end })
  for i = 1, 10000 do rt:spawn("sleeper", { nap = 5 + (i * 7919) % 46 }) end
  local frames, t0 = 600, os.clock()               -- 60 seconds at 0.1 s a frame
  for _ = 1, frames do rt:update(0.1) end
  return (os.clock() - t0) / frames * 1000
end

local function best(name)                         -- the fastest of three runs
  return math.min(run(name), run(name), run(name))
end
local old, new = best("lantern.runtime"), best("lantern.runtime2")
print(("10000 tasks: scan %.3f ms/frame, heap %.3f ms/frame (%.0fx faster)"):format(old, new, old / new))
```

```text
$ lua5.4 bench_heap.lua
10000 tasks: scan 1.447 ms/frame, heap 0.162 ms/frame (9x faster)
```

With 10,000 tasks, the scan visits every task every frame; the heap visits only the few dozen due ones, plus a logarithmic cost for each, so the frame time falls several times over. What remains is mostly the cost of resuming the due tasks, which both versions pay.

2. `lock_strings` replaces the shared string metatable's `__index` with a guarded copy of the string library and sets `__metatable`, so that `getmetatable("")` returns `false` and scripts cannot reach the metatable to undo it. The script environment's own `string` table gets the same `rep`. Two details matter. The metatable is shared by every string in the state, so the lock is done once, and later runtimes must check whether it is already locked with `debug.getmetatable`, because `getmetatable` now returns `false`. And because the metatable is shared, host code that calls `("x"):rep(n)` as a method is limited too; host code that needs a big string calls `string.rep` from the real library, which is unchanged. The new test:

```lua
-- spec/runtime_spec.lua: Chapter 18's tests, plus tests for Exercises 18.2 and 18.4,
-- run against lantern.runtime2 (on Lua 5.4 and on LuaJIT: Exercise 18.5).
local Runtime = require("lantern.runtime2")

local function make(files)
  local log = {}
  local rt = Runtime.new({
    budget = 50000,
    read_file = function(path) return files[path] end,
    log = function(msg) log[#log + 1] = msg end,
  })
  return rt, log
end

describe("lantern.runtime", function()
  it("quarantines a script that exceeds its frame budget", function()
    local rt, log = make({ ["scripts/spin.lua"] =
      "return { start = function() while true do end end }" })
    rt:spawn("spin")
    assert.is_true(rt.scripts.spin.disabled)
    assert.matches("disabled: instruction budget exceeded", log[#log])
  end)

  it("does not let pcall swallow the budget stop", function()
    local rt = make({ ["scripts/sly.lua"] = [[
      return { start = function()
        while true do pcall(function() while true do end end) end
      end }]] })
    rt:spawn("sly")
    assert.is_true(rt.scripts.sly.disabled)
  end)

  it("keeps entity state across a reload and rejects broken code", function()
    local files = { ["scripts/c.lua"] =
      "return { start = function(self) while true do self.n = (self.n or 0) + 1; wait(1) end end }" }
    local rt, log = make(files)
    local e = rt:spawn("c")
    for _ = 1, 3 do rt:update(1) end
    assert.equal(4, e.n)
    files["scripts/c.lua"] = "return {"                       -- broken
    rt:reload("c")
    assert.matches("rejected", log[#log])
    files["scripts/c.lua"] =
      "return { start = function(self) while true do self.n = self.n + 10; wait(1) end end }"
    rt:reload("c")
    assert.equal(14, e.n)                                       -- state kept, new code runs
  end)

  it("lets rules wake scripts waiting for a signal", function()
    local rt, log = make({ ["scripts/d.lua"] =
      "return { start = function() wait_signal('alarm'); say('shut') end }" })
    rt:load_rules([[when "enter" "cave" { signal "alarm" }]])
    rt:spawn("d")
    rt:fire("enter", "cave")
    assert.equal("[d] shut", log[#log])
  end)

  it("refuses a huge string.rep, also through the string metatable", function()  -- 18.2
    local rt, log = make({ ["scripts/big.lua"] = [[
      return { start = function() local s = ("x"):rep(2^28) end }]] })
    rt:spawn("big")
    assert.matches("string.rep result too large", log[#log])
    assert.equal(2^21, #string.rep("x", 2^21))                   -- the host's string.rep is the real one
    assert.is_false(getmetatable(""))                              -- the metatable is locked
  end)

  it("saves entities and restores them, restarting their tasks", function()  -- 18.4
    local files = { ["scripts/g.lua"] =
      "return { start = function(self) while true do self.n = (self.n or 0) + 1; wait(1) end end }" }
    local rt, log = make(files)
    rt.write_file = function(path, text) files[path] = text end
    local a = rt:spawn("g", { name = 'Ann "the" Guard', speed = 0.1 + 0.2 })
    rt:spawn("g", { name = "Bo", alert = true })
    for _ = 1, 3 do rt:update(1) end
    rt:command("save")
    assert.equal(4, a.n)
    for _ = 1, 5 do rt:update(1) end                               -- play on, then go back
    rt:command("load")
    assert.matches("loaded 2 entities", log[#log])
    local back = rt.scripts.g.entities[1]
    assert.equal('Ann "the" Guard', back.name)
    assert.equal(0.1 + 0.2, back.speed)                           -- exact float round trip
    assert.equal(5, back.n)                                       -- restored at 4, task ran once
    assert.is_true(rt.scripts.g.entities[2].alert)
  end)
end)
```

3. The runtime cannot measure memory itself, so it tells the host whose code is about to run: the host passes a `set_owner` function in the options, and the runtime calls it with the script's name around every resume and around running a script's main chunk, and with `nil` afterwards. The host's allocator is the one from Exercise 10.2, which tags every block with its owner, so a block freed later by the collector, while another script runs, is still credited to the script that made it. When a script's allocation would pass its limit, the allocator returns `NULL`; Lua turns that into a "not enough memory" error inside the script's coroutine, after an emergency collection, and the runtime quarantines the script:

```c
/* host18.c: Exercise 18.3. Per-script memory budgets for the Chapter 18 runtime.
   The allocator is the one from Exercise 10.2 (owners.c): every block carries a header
   naming the script that allocated it. The runtime tells the host whose code is about
   to run through opts.set_owner, and quarantines a script whose allocation fails. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_OWNERS 16
#define LIMIT (512 * 1024)                      /* 512 KB per script */
typedef struct { char name[32]; size_t used, peak, limit; } Owner;
typedef struct { Owner owners[MAX_OWNERS]; int count, current; } Budget;
typedef union { struct { size_t size; int owner; } h; max_align_t align; } Header;

static void *owner_alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Budget *b = ud;
  (void)osize;
  Header *old = ptr ? (Header *)ptr - 1 : NULL;
  int who = old ? old->h.owner : b->current;    /* a block stays charged to its creator */
  Owner *o = &b->owners[who];
  size_t before = old ? old->h.size : 0;
  if (nsize == 0) { o->used -= before; free(old); return NULL; }
  if (nsize > before && o->limit && o->used + (nsize - before) > o->limit)
    return NULL;                                /* over this script's budget */
  Header *n = realloc(old, sizeof(Header) + nsize);
  if (!n) return NULL;
  n->h.size = nsize; n->h.owner = who;
  o->used = o->used - before + nsize;
  if (o->used > o->peak) o->peak = o->used;
  return n + 1;
}

static int find_owner(Budget *b, const char *name) {
  for (int i = 0; i < b->count; i++) if (strcmp(b->owners[i].name, name) == 0) return i;
  if (b->count == MAX_OWNERS) return 0;         /* table full: charge the host */
  Owner *o = &b->owners[b->count];
  snprintf(o->name, sizeof o->name, "%s", name);
  o->used = o->peak = 0;
  o->limit = LIMIT;
  return b->count++;
}

static int set_owner(lua_State *L) {            /* set_owner(name) or set_owner(nil) */
  Budget *b = lua_touserdata(L, lua_upvalueindex(1));
  b->current = lua_isnoneornil(L, 1) ? 0 : find_owner(b, luaL_checkstring(L, 1));
  return 0;
}

static int usage(lua_State *L) {                /* usage() -> { name = {used, peak} } */
  Budget *b = lua_touserdata(L, lua_upvalueindex(1));
  lua_newtable(L);
  for (int i = 0; i < b->count; i++) {
    lua_createtable(L, 2, 0);
    lua_pushinteger(L, (lua_Integer)(b->owners[i].used / 1024)); lua_rawseti(L, -2, 1);
    lua_pushinteger(L, (lua_Integer)(b->owners[i].peak / 1024)); lua_rawseti(L, -2, 2);
    lua_setfield(L, -2, b->owners[i].name);
  }
  return 1;
}

int main(int argc, char **argv) {
  static Budget budget;
  snprintf(budget.owners[0].name, sizeof budget.owners[0].name, "(host)");
  budget.count = 1;                             /* owner 0, the host, has no limit */
  lua_State *L = lua_newstate(owner_alloc, &budget);
  luaL_openlibs(L);
  lua_pushlightuserdata(L, &budget); lua_pushcclosure(L, set_owner, 1);
  lua_setglobal(L, "lantern_set_owner");
  lua_pushlightuserdata(L, &budget); lua_pushcclosure(L, usage, 1);
  lua_setglobal(L, "lantern_usage");
  if (luaL_dofile(L, argc > 1 ? argv[1] : "mem18.lua") != LUA_OK) {
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
    return 1;
  }
  lua_close(L);
  return 0;
}
```

```lua
-- mem18.lua: run by host18. Three scripts; one of them keeps every string it builds.
package.path = "./?.lua;" .. package.path
local Runtime = require("lantern.runtime2")
local files = {
  ["scripts/mover.lua"] = "return { start = function(self) self.x = 0\n" ..
    "  while true do self.x = self.x + 1; wait(0) end end }",
  ["scripts/cache.lua"] = "return { start = function(self) self.t = {}\n" ..   -- about 200 KB
    "  while true do if #self.t < 4 then self.t[#self.t + 1] = ('c'):rep(50000) end; wait(0) end end }",
  ["scripts/hog.lua"] = "return { start = function(self) self.junk = {}\n" ..   -- no limit
    "  while true do self.junk[#self.junk + 1] = ('x'):rep(100000); wait(0) end end }",
}
local rt                                         -- declared first: log refers to it
rt = Runtime.new({
  read_file = function(path) return files[path] end,
  set_owner = lantern_set_owner,
  log = function(msg) print(("%2d  %s"):format(rt and rt.frame or 0, msg)) end,
})
rt:spawn("mover"); rt:spawn("cache"); rt:spawn("hog")
for _ = 1, 8 do rt:update(1 / 60) end
rt.scripts.hog.entities = {}                     -- forget the hog's entity, then collect
collectgarbage(); collectgarbage()
local use = lantern_usage()
print(("%-8s %8s %8s"):format("owner", "now KB", "peak KB"))
for _, name in ipairs({ "(host)", "mover", "cache", "hog" }) do
  print(("%-8s %8d %8d"):format(name, use[name][1], use[name][2]))
end
```

```text
$ gcc -O2 -Wall -o host18 host18.c -I/usr/include/lua5.4 -llua5.4 && ./host18
 4  script hog disabled: memory budget exceeded
owner      now KB  peak KB
(host)         78       84
mover           0        1
cache         196      245
hog             0      489
```

The hog builds a 100 KB string every frame and keeps them all, so it passes 512 KB on its fifth allocation and is disabled; once its entity is dropped and the collector runs, everything it allocated is freed and its charge falls back to zero. The cache stops at four strings and stays well under its limit. Two cautions. Everything allocated while a script runs is charged to it, including the runtime's own work on its behalf, such as the heap entry for its `wait`; that is fair, but the limit must leave room for it. And a failed allocation can surface in the runtime's code rather than the script's, for example while it records a profile sample; the runtime treats any "not enough memory" from a script's resume the same way.

4. `save` writes every entity as one `E{...}` constructor, using an encoder generated for each distinct set of field names, as in Section 12.4: straight-line code with the field names compiled in, cached by the sorted list of names. Numbers are written with `%.17g`, which round-trips every double exactly; infinities and NaN are refused, since `%.17g` would write `inf`, which does not read back. Booleans are written with `tostring`, because LuaJIT's `%q` would turn `true` into the string `"true"`, a difference the LuaJIT test run found. Only string keys with number, string or boolean values are saved; a production version would save nested tables too, with the generator recursing. `load` runs the file with nothing but `E` in its environment, so a save file cannot run code, stops every task, and spawns each record again with its script:

```lua
-- peek.lua: Exercise 18.4. What a save file looks like.
package.path = "./?.lua;" .. package.path
local Runtime = require("lantern.runtime2")
local files = { ["scripts/g.lua"] = "return { start = function(self) wait(1) end }" }
local rt = Runtime.new({ read_file = function(p) return files[p] end, log = function() end })
rt:spawn("g", { name = 'Ann "the" Guard', speed = 0.1 + 0.2, alert = true, n = 4 })
io.write(rt:save())
```

Output:

```text
E{script="g", ["alert"]=true, ["n"]=4, ["name"]="Ann \"the\" Guard", ["speed"]=0.30000000000000004}
```

The test in the spec above saves after three frames, runs five more, loads, and checks that the names, the float and the boolean come back exactly and that the restored tasks run again.

5. The port needs four changes. `table.pack`, `table.unpack` and a text-only `load` come from Chapter 17's compatibility module; `coroutine.close` is called only where it exists; script chunks are compiled with `jit.off(chunk, true)`, so that their code stays in the interpreter, where count hooks fire; and the meter becomes one hook shared by all tasks, which looks up the running coroutine's script itself. The last change is the important one. On 5.4 a hook belongs to a coroutine, so the chapter installed a hook per script; LuaJIT has a single, global hook, so the chapter's version would charge every script to whichever was started last. The shared hook also ignores code running outside any task, which matters on LuaJIT, where it fires in the host's code too.

```text
$ busted --lua=luajit && busted --lua=lua5.4 && luacheck -q --no-color --std luajit lantern/runtime2.lua && luacheck -q --no-color --std lua54 lantern/runtime2.lua
++++++
6 successes / 0 failures / 0 errors / 0 pending : 0.006854 seconds
++++++
6 successes / 0 failures / 0 errors / 0 pending : 0.014242 seconds
Total: 0 warnings / 0 errors in 1 file
Total: 0 warnings / 0 errors in 1 file
```

Chapter 18's session runs on all three implementations with `main2.lua`, which is `main.lua` with `require("lantern.runtime2")`:

```text
$ luajit main2.lua
  0  [door] door is open
  9  profiling the next 20 frames
 29  profile: 1200 samples
 29    100%  scripts/bat.lua:2
 30  [guard] patrol round 3
 34  [rules] Something stirs in the dark.
 34  [door] door slams shut
 49  script bat disabled: instruction budget exceeded
 59  reload of guard rejected: scripts/guard.lua:8: '<eof>' expected near 'end'
 59  reloaded guard
 69  [guard] (v2) round 6
 98  frame 98: 1 tasks; scripts: bat(1, disabled) door(1) guard(1)
 99  [guard] (v2) round 9
```

Lua 5.4 and 5.5 print identical output, and LuaJIT differs from them in three small details. Its sample count is slightly different (1,200 against 1,249), since the two interpreters execute different numbers of instructions for the same code. The profile on 5.4 and 5.5 also lists two lines of the runtime itself with almost no samples (`wait`, called from the script, runs inside the script's coroutine and is charged to it, which is correct). And LuaJIT's parser quotes `'<eof>'` in its error message. Turning compilation off for scripts costs them LuaJIT's speed, so the trade is explicit: run untrusted scripts metered in the interpreter, and let the trusted engine code around them be compiled.
