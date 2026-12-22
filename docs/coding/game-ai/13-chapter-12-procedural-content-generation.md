# Chapter 12: Procedural content generation


Procedural content generation (PCG) is the use of algorithms to create game content, such as terrain, levels, dungeons, items, quests and names, instead of making every piece by hand. It powers the endless worlds of *Minecraft* and *No Man's Sky*, the replayability of roguelikes such as *Spelunky* and *Hades*, and the loot of every action role-playing game. This chapter builds four core generators, noise terrain, cellular-automaton caves, BSP dungeons and wave function collapse, and covers the part that makes PCG work in practice: checking and controlling the output.

## 12.1 Why generate content?

Studios generate content for several reasons, and the reason shapes the method.

- **Replayability**: a roguelike's levels change every run, so players learn systems rather than memorise layouts.
- **Scale**: no team can hand-build a planet. Generation produces worlds bigger than could ever be authored.
- **Variety at low cost**: thousands of weapon variants from a few parts and rules.
- **Personalisation**: content generated for a particular player, such as a level matched to their skill (Chapter 13).
- **Small downloads**: a seed and an algorithm take less space than the content they produce, an idea used by demoscene programs and by early games such as *Elite* (1984), whose galaxies were generated from seeds.

The cost is control. Generated content can be boring, broken or ugly, and the more freedom the generator has, the harder it is to guarantee quality. Good PCG is mostly about constraints and checks. Shaker, Togelius and Nelson's textbook (Shaker et al. 2016) covers the field in depth and is free to read online.

## 12.2 Seeds and determinism

Every generator in this chapter takes a **seed**: the starting value of its random number generator. The same seed always produces the same content. That property is essential, not a convenience:

- players can share seeds for interesting worlds, as *Minecraft* players do;
- a bug report with a seed reproduces the exact level;
- a huge world can be generated on demand, a chunk at a time, by seeding each chunk from the world seed and the chunk's coordinates, without storing it;
- networked players generate identical content locally.

To keep generation deterministic, use your own random number generator object (as these listings do with `random.Random(seed)`) rather than a shared global one, and never let anything else, such as the clock or iteration order of an unordered collection, influence the output.

## 12.3 Noise terrain

Pure random values make static, not landscapes. Natural terrain is **smooth at large scales and rough at small ones**. **Value noise** produces this by placing random values on a coarse lattice and smoothly interpolating between them, giving gentle hills. Summing several **octaves**, each at twice the frequency and half the amplitude of the last (the "persistence"), adds smaller bumps on the hills, which is called fractal or fractional Brownian motion noise. Ken Perlin's gradient noise (Perlin 1985, improved in Perlin 2002) is the classic alternative; it interpolates random gradients rather than values and has fewer visible grid artefacts, and simplex noise and its open-source relatives are common in engines. The principle is the same.

```python
# file: pcg.py
"""Procedural generation building blocks: value noise, cellular-automaton caves,
BSP dungeons and a connectivity check."""
import math
import random
from collections import deque


# ---------- value noise ----------
def value_noise(width, height, scale, seed, octaves=4, persistence=0.5):
    """Smooth random terrain: random values on a coarse lattice, smoothly
    interpolated, summed over several octaves of increasing detail."""
    rng = random.Random(seed)
    lattice = {}

    def corner(ix, iy, octave):
        key = (ix, iy, octave)
        if key not in lattice:
            lattice[key] = rng.random()
        return lattice[key]

    def smooth(t):
        return t * t * (3 - 2 * t)               # smoothstep removes grid creases

    out = [[0.0] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            total, amp, freq, norm = 0.0, 1.0, 1.0 / scale, 0.0
            for o in range(octaves):
                fx, fy = x * freq, y * freq
                ix, iy = int(fx), int(fy)
                tx, ty = smooth(fx - ix), smooth(fy - iy)
                top = corner(ix, iy, o) * (1 - tx) + corner(ix + 1, iy, o) * tx
                bottom = corner(ix, iy + 1, o) * (1 - tx) + corner(ix + 1, iy + 1, o) * tx
                total += amp * (top * (1 - ty) + bottom * ty)
                norm += amp
                amp *= persistence
                freq *= 2
            out[y][x] = total / norm
    return out


# ---------- cellular automaton caves ----------
def cave(width, height, seed, fill=0.45, steps=5):
    rng = random.Random(seed)
    wall = [[x in (0, width - 1) or y in (0, height - 1) or rng.random() < fill
             for x in range(width)] for y in range(height)]
    for _ in range(steps):
        new = [row[:] for row in wall]
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                n = sum(wall[y + dy][x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                        if dx or dy)
                new[y][x] = n >= 5 or (wall[y][x] and n >= 4)
        wall = new
    return wall


def regions(wall):
    """Label connected open areas; returns a list of sets of cells, largest first."""
    h, w = len(wall), len(wall[0])
    seen, found = set(), []
    for y in range(h):
        for x in range(w):
            if wall[y][x] or (x, y) in seen:
                continue
            area, queue = set(), deque([(x, y)])
            seen.add((x, y))
            while queue:
                cx, cy = queue.popleft()
                area.add((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not wall[ny][nx] and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        queue.append((nx, ny))
            found.append(area)
    return sorted(found, key=len, reverse=True)


# ---------- BSP dungeon ----------
def bsp_dungeon(width, height, seed, min_size=7):
    rng = random.Random(seed)
    grid = [["#"] * width for _ in range(height)]
    rooms = []

    def split(x, y, w, h, depth):
        can_h, can_v = h >= 2 * min_size, w >= 2 * min_size
        if depth == 0 or not (can_h or can_v):
            rw, rh = rng.randint(4, w - 2), rng.randint(3, h - 2)
            rx, ry = x + rng.randint(1, w - rw - 1), y + rng.randint(1, h - rh - 1)
            for yy in range(ry, ry + rh):
                for xx in range(rx, rx + rw):
                    grid[yy][xx] = "."
            rooms.append((rx + rw // 2, ry + rh // 2))
            return rooms[-1]
        vertical = can_v and (not can_h or w > h or (w == h and rng.random() < 0.5))
        if vertical:
            cut = rng.randint(min_size, w - min_size)
            a = split(x, y, cut, h, depth - 1)
            b = split(x + cut, y, w - cut, h, depth - 1)
        else:
            cut = rng.randint(min_size, h - min_size)
            a = split(x, y, w, cut, depth - 1)
            b = split(x, y + cut, w, h - cut, depth - 1)
        corridor(a, b)                      # join the two halves
        return a if rng.random() < 0.5 else b

    def corridor(a, b):
        (x0, y0), (x1, y1) = a, b
        for xx in range(min(x0, x1), max(x0, x1) + 1):
            if grid[y0][xx] == "#":
                grid[y0][xx] = ","
        for yy in range(min(y0, y1), max(y0, y1) + 1):
            if grid[yy][x1] == "#":
                grid[yy][x1] = ","

    split(0, 0, width, height, depth=4)
    return grid, rooms
```

The `pcg.py` module contains all the generators for this chapter. This listing turns a noise height map into terrain by thresholds: water below 0.40, grass, hills and then mountains.

```python
# noise_terrain.py
from pcg import value_noise

height = value_noise(48, 14, scale=10, seed=11)
def tile(h):
    return "~" if h < 0.40 else "." if h < 0.55 else "^" if h < 0.68 else "A"
for row in height:
    print("".join(tile(h) for h in row))
counts = {}
for row in height:
    for h in row:
        counts[tile(h)] = counts.get(tile(h), 0) + 1
print("water ~ %(~)d, grass . %(.)d, hills ^ %(^)d, mountains A %(A)d" % counts)
```

Output:

```text
..^^...........^^^^AAAAAA^^^^^^^^^^...~~~~~~~~~~
...............^^^AAAAAAA^^^^^^^^^.^...~~~~~~~~~
......^........^^^AAAAAA^^^^^^.^^.......~~~~~~~~
.....^^........^^^AAAAAA^^^^^^..............~~~~
.................^^^^^^^^^^.............^..~~~~~
............~....^^^^^^^^^..............^^......
^^^^^^...........^^^^^^^^^............^^^^......
^A^^^^^...........^^^^^^^....~~~......^^^^......
AAAAA^^^..^......^^^^^^^.....~~~~~....^^^^...^^.
AAAAAAA^^.^^.....^^^^^^...~...~~~~~~....^..^^^^^
AAAAAA^^^^.......^^^A^^..~.....~~~~~......^^^^^^
AAAAAA^^^.^......^^AA^^....~~..~~~~~~....^^^^^^^
^AAAA^^^^^^^.....^^AAA^^...~~~..~~~~~.....^^^^^^
^^AA^^^^^^^^.....^^AAA^^....~~~~~~~...........^^
water ~ 81, grass . 319, hills ^ 207, mountains A 65
```

The result has coherent lakes, plains and mountain ranges rather than scattered tiles. The thresholds are the design controls: raise the water level for an archipelago, lower it for a continent. Real terrain generators add further passes: **domain warping** (offsetting the coordinates with more noise, for twisted, natural shapes), **erosion** simulation for realistic valleys, and separate noise fields for temperature and moisture that together choose biomes.

## 12.4 Cellular-automaton caves

Caves are irregular open spaces with smooth, organic walls. A simple and popular method uses a **cellular automaton**, a grid where each cell updates by a rule based on its neighbours. Start by filling each cell with wall at random, with about 45 percent probability. Then repeatedly apply a smoothing rule: a cell becomes wall if five or more of its eight neighbours are walls, or if it is already a wall and four neighbours are. After a few steps, noise has turned into caverns. The method is described in many roguelike development resources and is cheap and easy to tune with the fill probability and number of steps.

Its weakness is that it guarantees nothing about connectivity: some pockets of open space are cut off from others. So every cave generator needs a **connectivity check**, here a flood fill that finds each connected open region. The generator keeps the largest and fills the rest, or digs tunnels to join them.

```python
# cave_demo.py
from pcg import cave, regions

wall = cave(50, 16, seed=8)
areas = regions(wall)
print(f"{len(areas)} separate open areas; sizes {[len(a) for a in areas]}")
keep = areas[0]                     # keep the largest cave, fill in the rest
for area in areas[1:]:
    for x, y in area:
        wall[y][x] = True
for y, row in enumerate(wall):
    print("".join("#" if w else "." for w in row))
open_cells = sum(not w for row in wall for w in row)
print(f"after filling unreachable pockets: {open_cells} open cells, all connected")
```

Output:

```text
2 separate open areas; sizes [371, 21]
##################################################
##########...#####################################
#########......###########..######################
########........####...............###############
########.........##.......................##...###
#########........##.............................##
##########........##............................##
#############.....###..........................###
#############.....###.........................####
############.......#..........................####
#########.....................................####
########.......................................###
########.................##.....##.............###
#########.....###.......####..#########.......####
###################...############################
##################################################
after filling unreachable pockets: 371 open cells, all connected
```

This seed produced a large cavern and one sealed pocket of 21 cells. Without the check, a player could see a treasure in that pocket and never reach it, or the level's exit could be placed there. The rule of thumb is that every generator needs a validator.

## 12.5 BSP dungeons

Rooms joined by corridors are the classic dungeon layout of roguelikes. **Binary space partitioning** (BSP) produces it reliably. Split the map rectangle in two at a random position, split each half again, and continue to a chosen depth or until the pieces are too small to split. Place a room inside each final piece, and join the rooms of each pair of sibling pieces with a corridor while unwinding the recursion. Because every split is rejoined, every room is reachable by construction, and because the pieces do not overlap, neither do the rooms. In the drawing below, `.` is room floor and `,` is corridor.

```python
# bsp_dungeon.py
import math
from pcg import bsp_dungeon, regions

grid, rooms = bsp_dungeon(56, 20, seed=21)
for row in grid:
    print("".join(row))
wall = [[c == "#" for c in row] for row in grid]
print(f"{len(rooms)} rooms, {len(regions(wall))} connected region(s)")
```

Output:

```text
########################################################
###########....###.....##########......####....#########
#......####....###.....##########......####....#########
#......####....###.....##########......####....###.....#
#......####....###.....##########......####....###.....#
#......,,,,....###.....,,,,,,,,,,......,,,,....###.....#
#......####....###.....##########......####....,,,.....#
#......####....###.....##########......####....###.....#
####,#############.....##########......####....#########
####,###############,############......####....#########
####,###############,################,#####....#########
####,###############,################,#######,##########
##....##############,################,#######,##########
##....######....####,################,####......##.....#
##....,,,,,,....,,,,,,,,,,,,,,,,,,,.....,,......##.....#
##....######....####,##############.....##......##.....#
############....##.....############.....##......,,.....#
############....##.....###################......##.....#
############....##.....###################......########
########################################################
12 rooms, 1 connected region(s)
```

The connectivity check confirms one region, as the construction guarantees. Variants place rooms more loosely, add extra corridors to create loops (pure trees force backtracking, which players dislike), and assign room types afterwards: start, boss, treasure, shop.

## 12.6 Wave function collapse

**Wave function collapse** (WFC), introduced by Maxim Gumin in 2016 as an open-source project (Gumin 2016), generates tile maps that obey local adjacency rules. Each cell starts with every tile possible. The algorithm repeatedly picks the undecided cell with the fewest remaining options, the lowest "entropy", collapses it to one tile chosen at random by weight, and then **propagates**: neighbouring cells drop every tile that is no longer compatible, which may force their neighbours to drop tiles in turn. If some cell runs out of options, the attempt has hit a **contradiction** and restarts. Gumin's "overlapping" model learns the rules from an example image; the "simple tiled" model, used here, takes the rules directly.

```python
# file: wfc.py
"""A small wave function collapse solver for tile maps with adjacency rules."""
import random

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def collapse(width, height, tiles, weights, allowed, seed, max_restarts=20):
    """allowed[a] is the set of tiles that may sit next to tile a (in any direction).
    Returns a grid of tile names, or None if every attempt hit a contradiction."""
    for attempt in range(max_restarts):
        rng = random.Random(seed * 1000 + attempt)
        grid = [[set(tiles) for _ in range(width)] for _ in range(height)]
        ok = True
        while ok:
            # Observe: pick the undecided cell with the fewest options (lowest entropy).
            open_cells = [(len(grid[y][x]), rng.random(), x, y)
                          for y in range(height) for x in range(width) if len(grid[y][x]) > 1]
            if not open_cells:
                return [[next(iter(c)) for c in row] for row in grid]
            _, _, x, y = min(open_cells)
            options = sorted(grid[y][x])
            grid[y][x] = {rng.choices(options, [weights[t] for t in options])[0]}
            # Propagate: remove options that no longer have a compatible neighbour.
            stack = [(x, y)]
            while stack and ok:
                cx, cy = stack.pop()
                possible_next = set().union(*(allowed[t] for t in grid[cy][cx]))
                for dx, dy in DIRS:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < width and 0 <= ny < height:
                        reduced = grid[ny][nx] & possible_next
                        if not reduced:
                            ok = False              # contradiction: restart
                            break
                        if reduced != grid[ny][nx]:
                            grid[ny][nx] = reduced
                            stack.append((nx, ny))
    return None
```

The rules below describe a landscape: water may touch only water and sand, sand touches grass, grass touches forest, and forest touches mountains. Weights set how common each tile is.

```python
# wfc_demo.py
from wfc import collapse, DIRS

tiles = ["~", "-", ".", "T", "^"]          # water, sand, grass, forest, mountain
weights = {"~": 2, "-": 1, ".": 8, "T": 5, "^": 2}
pairs = [("~", "~"), ("~", "-"), ("-", "-"), ("-", "."), (".", "."),
         (".", "T"), ("T", "T"), ("T", "^"), ("^", "^")]
allowed = {t: set() for t in tiles}
for a, b in pairs:
    allowed[a].add(b)
    allowed[b].add(a)

world = collapse(40, 12, tiles, weights, allowed, seed=3)
for row in world:
    print("".join(row))
bad = sum(1 for y, row in enumerate(world) for x, t in enumerate(row)
          for dx, dy in DIRS if 0 <= x + dx < 40 and 0 <= y + dy < 12
          and world[y + dy][x + dx] not in allowed[t])
print(f"adjacency rules broken: {bad}")
```

Output:

```text
TT.T.....T^^T^TT.T.TTT.T.T.T.T....T.T...
T.TTT..-.T^T^T..-.......T...T...TT.....T
.T^TTT...TT^T..-~-.T...TTTTT.TT....-.T..
TT^TT...TT.T..T.-....T..T^^^T^TT.....T..
T^T..TT..........T.T.TT..TTT^T...TTTT.T.
T^TTTTTT.....T.T....-.....TTT..TT^^^^T..
^TTT.TT^TTT.T....--..T..-.TT.T.TTT^TT^T.
T.T....TTT.T^TT.T...TT.T...T...T.TT^^^TT
TT^TT.-.T...TT...--...T.T.T^T.T.TTT^TT..
.TT..T....-.....-~~--.....TT.TT.T..T.T.T
T.T..T...T..-.--~~~~~-...T..T^^TT..T..TT
.T..TTT..T...-~~~~~~-.....T.TTT.T.TT..TT
adjacency rules broken: 0
```

Every adjacency rule holds across the whole map: water is always ringed by sand, and mountains always sit inside forest. That guarantee is WFC's strength; local constraints are satisfied everywhere. Its weakness is also visible: with only local rules, large-scale structure is weak, and the map looks busy. Production uses add larger tiles with directional edge types, global constraints (a fixed river, a path from the left edge to the right), and backtracking instead of full restarts. *Townscaper* and *Bad North* are well-known games whose developers have described using WFC-style constraint solving.

## 12.7 Grammars, rules and generate-and-test

Other approaches are worth knowing.

- **Grammars** rewrite symbols using rules, such as "dungeon → entrance, corridor, room, boss room". They give strong control over structure and are popular for missions and quests, in which the order of events matters. L-systems, a grammar family, generate plants and trees.
- **Agent-based diggers**, sometimes called drunkard's walks, move a random walker through solid rock, carving as it goes. Cheap and organic, good for natural caves and mine tunnels.
- **Hand-made chunks assembled by rules**: *Spelunky* builds levels from a grid of hand-designed room templates, chosen so that a solution path always runs from top to bottom, then varies details inside each room. Mixing authored pieces with generated arrangement is one of the most reliable ways to get quality.
- **Generate and test**: produce many candidates cheaply, evaluate each with a fitness function (connectivity, difficulty, pacing, area), and keep the best. Search-based PCG uses evolutionary algorithms to improve candidates against such measures (Togelius et al. 2011).
- **Machine learning**: models trained on existing levels, from Markov chains to neural networks, can generate new ones in a similar style. In 2026 these are used mostly as design assistants that propose variations for designers to curate, because guaranteeing playability remains the hard part; any learned generator still needs the validators above.

## 12.8 Controlling generated content

The difference between a tech demo and a shipped generator is control. Three habits matter most.

1. **Validate everything.** Check connectivity, that key items are reachable in order, that no path requires an impossible jump, and that difficulty is within range. Reject or repair failures automatically.
2. **Expose designer parameters.** Water level, room count, cave openness, enemy density: designers should tune output without touching code, and should be able to pin parts by hand, such as a fixed town in a generated world.
3. **Measure the output.** Generate thousands of samples and plot statistics such as path length, room count and dead-end ratio. Generators drift as code changes; statistics catch regressions that eyeballing one sample misses. Chapter 15 covers this kind of testing.

## 12.9 Common mistakes

- **No connectivity check.** Generated levels with unreachable areas, or exits in sealed pockets.
- **Global random state.** Anything that touches the shared random generator breaks seed reproducibility.
- **Uniform randomness.** Content that is random everywhere feels like noise. Players need landmarks, structure and contrast.
- **Generating what should be authored.** Key story beats, tutorials and boss arenas usually deserve hand design. Generate around them.
- **Judging by one sample.** A generator that looks good on one seed may be broken on one seed in a hundred. Test many.

## 12.10 Summary

Procedural generation creates content from algorithms, for replayability, scale, variety and personalisation, at the cost of control. Seeds make generation reproducible. Fractal value or gradient noise produces natural terrain; cellular automata produce caves; binary space partitioning produces connected room-and-corridor dungeons; wave function collapse satisfies local adjacency rules everywhere; grammars, diggers, template assembly and generate-and-test add more options. Every generator needs validators, such as connectivity checks, designer parameters and statistical testing across many seeds.

## 12.11 Exercises

1. Add a moisture noise map with a different seed, and choose tiles from both height and moisture: desert where low and dry, swamp where low and wet, forest where high and wet. Print the map.
2. Run the cave generator for seeds 0 to 99 and report the average number of separate regions and the average fraction of open cells that the largest region contains. How does the fill probability affect them?
3. Instead of filling small cave pockets, connect each to the largest region with a straight tunnel between their closest cells. Verify that one region remains.
4. Extend the BSP dungeon to mark the room farthest (by path length) from the first room as the boss room `B` and the first room as the start `S`.
5. Add directional rules to the WFC demo so that a road tile `=` can only continue left and right, and force a road from the left edge to the right edge by pre-collapsing a row of cells before the solver runs.
6. Write a generate-and-test loop that generates 200 BSP dungeons and keeps the one whose start-to-boss path length is closest to 60 cells.
