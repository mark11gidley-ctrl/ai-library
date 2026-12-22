# Chapter 17: Data Structures and Algorithms for Games


Lua has one data structure, the table, but games need many: queues of events, priority queues for pathfinding, grids for maps, spatial indexes for "who is near me?" and component stores for thousands of entities. This chapter builds each of them from tables, explains when to use it, and finishes by giving Skirmish fighters the ability to find their way around walls.

Every listing in this chapter is self-contained and was run on Lua 5.5 and Lua 5.4.

## 17.1 Choosing a structure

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

## 17.2 Queues and ring buffers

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

## 17.3 Priority queues with a binary heap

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

## 17.4 Grids and A* pathfinding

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

## 17.5 Spatial hashing: who is near me?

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

## 17.6 Entities and components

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

## 17.7 Project: Skirmish fighters find their way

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

## 17.8 Summary

- Build every structure from tables, and choose it by the operation you perform most often.
- Queues with two indices and ring buffers with a wrapping head avoid moving elements.
- A binary heap gives the smallest item in O(log n), which is what pathfinding and timers need.
- Store grids as flat arrays; A* with a Manhattan heuristic finds shortest paths on 4-way grids.
- Spatial hashing turns "who is near me?" from a scan of everything into a look at a few buckets.
- Entity-component-system designs keep data in plain tables and behaviour in systems, which scales to many kinds of objects.

## Exercises

1. Add `Queue:peek()` and make `Queue` reset `first` and `last` to 1 and 0 when it becomes empty, so the indices do not grow forever.
2. Turn the heap into a *max*-heap by passing a different comparison, and use it to pick the three highest-scoring players from a list.
3. Change `find_path` to allow diagonal moves with cost 1.5 and use the octile distance `max(dx, dy) + 0.5 * min(dx, dy)` as the heuristic. Report the number of moves and the total cost for the route of Section 17.4.
4. Add `Spatial:remove(obj)` and `Spatial:move(obj, x, y)`, which moves an object between buckets only when its bucket changes.
5. Add a `poisoned` component and a system that removes it after three ticks, and show that removing a component makes the entity drop out of that system.
