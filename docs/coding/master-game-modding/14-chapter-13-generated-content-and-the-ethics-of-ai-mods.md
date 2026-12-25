# Chapter 13: Generated Content and the Ethics of AI Mods


Mods have generated content for decades: random dungeons, procedural terrain, names stitched from syllables. Generative AI adds upscaled textures, synthetic voices, written dialogue and characters that talk back. Players and platforms now ask a new question about every mod: how was this made? This chapter covers the two ends of that question: building generation you can explain and reproduce, and the rules and obligations around AI-made content.

## 13.1 Procedural generation you can explain

Classic procedural generation has a property worth keeping: given the rules and a seed, the output is the same every time. That makes it testable, reviewable and fixable. **Wave Function Collapse**, published by Maxim Gumin, is a popular modern method. In its simple tiled model, every cell of a grid starts able to hold any tile; the algorithm repeatedly picks a cell with the fewest remaining options (the "minimal nonzero entropy"), fixes it to one tile, and propagates the consequences to its neighbours, which lose any tile that cannot sit next to it. If a cell runs out of options, that is a contradiction and the run restarts. Its author notes that "the algorithm runs into contradictions surprisingly rarely".

Generated content still needs checking. A dungeon whose rooms cannot all be reached is a bug no tile rule prevents, so the generator below **validates** every map: tile rules hold on every edge, all walkable cells form one connected region, and enough of the room is walkable. Small unreachable pockets are filled with rock rather than thrown away, and a map that still fails is regenerated. Then it writes a **provenance record**: the generator, seed, size, a hash of the rules, how many attempts it took, what it was validated against, and that no generative AI was involved.

```python
"""Procedural dungeon rooms for a content mod: the simple tiled model of
Wave Function Collapse, a validator that rejects bad maps, and a provenance
record so players can see how the content was made."""
import hashlib
import json
import random
from collections import deque

# Each tile lists its edges as (north, east, south, west):
# w = rock, f = floor, c = corridor mouth.
TILES = {
    "#": ("w", "w", "w", "w"),   # solid rock
    " ": ("f", "f", "f", "f"),   # open floor
    "-": ("w", "c", "w", "c"),   # corridor east-west
    "|": ("c", "w", "c", "w"),   # corridor north-south
    "+": ("c", "c", "c", "c"),   # corridor crossing
}
# Which edges may touch. A corridor may open onto floor or another corridor,
# but never run into rock: no dead ends.
COMPAT = {("w", "w"), ("w", "f"), ("f", "w"), ("f", "f"),
          ("c", "c"), ("c", "f"), ("f", "c")}
WEIGHTS = {"#": 5, " ": 4, "-": 2, "|": 2, "+": 1}
DIRS = [(0, -1, 0, 2), (1, 0, 1, 3), (0, 1, 2, 0), (-1, 0, 3, 1)]   # dx, dy, my edge, their edge


def wfc(width, height, rng, max_restarts=50):
    for restart in range(max_restarts):
        grid = [[set(TILES) for _ in range(width)] for _ in range(height)]
        # Outside the map is rock, so border edges must be able to touch rock.
        for y in range(height):
            for x in range(width):
                for dx, dy, mine, _ in DIRS:
                    if not (0 <= x + dx < width and 0 <= y + dy < height):
                        grid[y][x] = {t for t in grid[y][x] if (TILES[t][mine], "w") in COMPAT}
        for y in range(height):
            for x in range(width):
                _propagate(grid, x, y, width, height)
        ok = True
        while True:
            open_cells = [(len(grid[y][x]) + rng.random() * 0.1, x, y)
                          for y in range(height) for x in range(width) if len(grid[y][x]) > 1]
            if not open_cells:
                break
            _, x, y = min(open_cells)                     # lowest entropy first
            choices = sorted(grid[y][x])
            grid[y][x] = {rng.choices(choices, [WEIGHTS[c] for c in choices])[0]}
            if not _propagate(grid, x, y, width, height):
                ok = False
                break
        if ok and all(len(c) == 1 for row in grid for c in row):
            return ["".join(next(iter(c)) for c in row) for row in grid], restart
    raise RuntimeError("too many contradictions")


def _propagate(grid, x, y, width, height):
    queue = deque([(x, y)])
    while queue:
        cx, cy = queue.popleft()
        for dx, dy, mine, theirs in DIRS:
            nx, ny = cx + dx, cy + dy
            if not (0 <= nx < width and 0 <= ny < height):
                continue
            edges = {TILES[t][mine] for t in grid[cy][cx]}
            keep = {t for t in grid[ny][nx]
                    if any((e, TILES[t][theirs]) in COMPAT for e in edges)}
            if not keep:
                return False                              # a contradiction
            if keep != grid[ny][nx]:
                grid[ny][nx] = keep
                queue.append((nx, ny))
    return True


def regions(rows):
    """Groups of walkable cells joined through non-rock edges."""
    def walkable(x, y):
        return rows[y][x] != "#"
    seen, out = set(), []
    for y, r in enumerate(rows):
        for x, _ in enumerate(r):
            if (x, y) in seen or not walkable(x, y):
                continue
            region, queue = {(x, y)}, deque([(x, y)])
            seen.add((x, y))
            while queue:
                cx, cy = queue.popleft()
                for dx, dy, mine, theirs in DIRS:
                    nx, ny = cx + dx, cy + dy
                    if (nx, ny) in seen or not (0 <= ny < len(rows) and 0 <= nx < len(r)):
                        continue
                    if walkable(nx, ny) and TILES[rows[cy][cx]][mine] != "w" \
                            and TILES[rows[ny][nx]][theirs] != "w":
                        seen.add((nx, ny)); region.add((nx, ny)); queue.append((nx, ny))
            out.append(region)
    return out


def cull(rows):
    """Keep the largest region and fill every other walkable cell with rock,
    so no part of the room is unreachable. Rock may sit next to floor, so
    filling never breaks the tile rules, but a corridor next to new rock
    would, so corridor cells left outside the region are filled too."""
    groups = regions(rows)
    if not groups:
        return rows
    keep = max(groups, key=len)
    grid = [list(r) for r in rows]
    for y, r in enumerate(grid):
        for x, c in enumerate(r):
            if c != "#" and (x, y) not in keep:
                grid[y][x] = "#"
    return ["".join(r) for r in grid]


def valid(rows):
    """Tile rules hold on every edge and all walkable cells are connected."""
    h, w = len(rows), len(rows[0])
    for y in range(h):
        for x in range(w):
            for dx, dy, mine, theirs in DIRS:
                nx, ny = x + dx, y + dy
                other = TILES[rows[ny][nx]][theirs] if 0 <= nx < w and 0 <= ny < h else "w"
                if (TILES[rows[y][x]][mine], other) not in COMPAT:
                    return False
    return len(regions(rows)) == 1


def generate_room(seed, width=16, height=8, min_floor=0.35):
    """Generate until a map passes validation; return it with its provenance."""
    rng = random.Random(seed)
    attempts = 0
    while True:
        attempts += 1
        rows, restarts = wfc(width, height, rng)
        rows = cull(rows)
        walk = sum(c != "#" for r in rows for c in r) / (width * height)
        if walk >= min_floor and valid(rows):
            break
    rules = json.dumps({"tiles": TILES, "compat": sorted(COMPAT), "weights": WEIGHTS}, sort_keys=True)
    provenance = {
        "generator": "tinklab.generate.wfc (simple tiled model)",
        "seed": seed, "size": [width, height],
        "rules_sha256": hashlib.sha256(rules.encode()).hexdigest()[:16],
        "attempts": attempts, "generative_ai": "none",
        "validated": ["tile rules", "one connected region", f"walkable >= {min_floor:.0%}"],
    }
    return rows, provenance
```

Generate one room, check that its seed reproduces it, and count attempts over 100 seeds:

```python
import json
from tinklab import generate

rows, prov = generate.generate_room(seed=11)
print("\n".join("|" + r.replace(" ", ".") + "|" for r in rows))
print(json.dumps(prov, indent=2))

# Same seed, same room: content is reproducible and can be reviewed.
assert generate.generate_room(seed=11)[0] == rows
stats = [generate.generate_room(seed=s)[1]["attempts"] for s in range(100)]
print(f"100 seeds: {sum(stats)} maps generated to get 100 valid rooms"
      f" ({sum(a > 1 for a in stats)} seeds needed more than one try)")
```

It prints:

```
Output
|..-.#####....--.|
|.##|.-.##.#|.##.|
|..#..-...##.####|
|#.#.#..----.####|
|###|############|
|....#.##########|
|#.-.#|##########|
|###.-.##########|
{
  "generator": "tinklab.generate.wfc (simple tiled model)",
  "seed": 11,
  "size": [
    16,
    8
  ],
  "rules_sha256": "aaae369aa60df547",
  "attempts": 1,
  "generative_ai": "none",
  "validated": [
    "tile rules",
    "one connected region",
    "walkable >= 35%"
  ]
}
100 seeds: 148 maps generated to get 100 valid rooms (30 seeds needed more than one try)
```

The same seed gives the same room, which the demo checks. Across 100 seeds, 148 maps were generated to get 100 valid ones, so the validator rejected about a third. Every rejection was a map whose walkable area fell below 35% after culling: the tile rules and the culling step already guarantee the other checks, and the validator confirms it. Without the validator, those would have shipped.

## 13.2 What platforms ask of AI-made mods

Policies are changing fast, so read the current version before you publish. As of December 2026:

- **Nexus Mods** wrote in April 2023 that AI-generated mod content is not against its rules, but that it may remove content after "a credible complaint from an affected creator/rights holder", and singled out AI-generated voice acting, advising creators to avoid such tools unless they have "explicit permission to use all the assets". From 3 November 2026 it requires every upload to declare whether it is AI-generated, AI-assisted (with an explanation of where and how AI was used) or made without AI, with a grace period for existing mods to 2 January 2027. It also lets authors say whether others may use their work for AI training, defaulting to "Ask Me", and says it will not use mods to train AI or sell them for that purpose.
- **Steam** has required games to disclose generative AI use since early 2024, separately for content generated before release and content generated live while the game runs. In January 2026 Valve clarified that the disclosure is about content that ships with the game and is consumed by players, not about tools used for efficiency during development.

Two lessons carry across platforms. Disclosure is becoming normal, so record what you used as you work rather than reconstructing it at upload time. And permission matters more than technique: the question is not whether a model was involved but whose work, voice or likeness went in.

## 13.3 Voices and likenesses

A voice mod that clones a game's voice actor uses that person's voice, which is their livelihood, often without their consent. In July 2023, GamesRadar+ reported that AI imitations of voice actors from *Skyrim* and other games were spreading in adult *Skyrim* mods, and several of the actors objected publicly; one, Abbey Veffer, wrote: "I do not, and never will, consent to my voice being used for AI synthesis, cloning, deepfakes, etc." Nexus Mods' 2023 policy names voice acting as the case where permission matters most. The ethical rule is simple and stricter than many policies: **do not synthesise a real person's voice or likeness without their explicit permission**, and do not distribute models trained to imitate them. Licensed voice libraries and voice actors who agree to it, paid and credited, are the alternative.

## 13.4 Upscaled textures and other derived assets

AI upscaling of a game's textures is popular and technically simple. But an upscaled texture is still derived from the game's art, so whether you may distribute it is set by the game's licence and modding policy, exactly as for hand-edited textures in the first book's Chapter 2. Many studios allow it in mods; some do not. Ship upscaled assets only where the game's policy allows derived assets, and label them as AI-upscaled.

## 13.5 Characters that talk back

Mods that connect game characters to a language model can make conversations feel alive. They also bring the problems of Chapter 12 into the game, live, in front of players. A responsible design:

1. **Prefer a local model** where the player's hardware allows it, so conversations do not leave their machine. If a remote service is used, say so in the mod's description and settings, and never send anything without the player's consent.
2. **Ground the character** in a written character sheet and game state, and keep the model's output inside the game's rating: filter output, refuse topics the game would not cover, and let the player report bad lines.
3. **Treat game text as untrusted.** Item names and other players' messages can carry injected instructions; the model should never be able to trigger game actions without the same mechanical checks as Chapter 12's verifier.
4. **Disclose live generation** where the platform asks, as Steam's live-generated category does, and keep the mod off servers whose rules forbid it.
5. **Respect the cast.** A talking character should not use the voice actor's cloned voice unless the actor agreed.

## 13.6 A provenance habit

Every asset in a mod can carry a line of provenance: made by hand, generated by rules with a seed, upscaled by a named tool from the game's own asset, or generated by a named model from a prompt. Keep it in a file in the mod's source, as the generator above does for its rooms. It answers the disclosure form, settles disputes, and lets you replace any asset quickly if its source turns out to be a problem.

## Exercises

1. The validator rejected about a third of maps for having too little floor. Halve rock's weight, rerun the 100 seeds, and report how many maps were generated and the average walkable share. Then explain why lowering the 35% threshold instead would be the wrong fix.
2. Write the provenance file for a mod that contains hand-made models, AI-upscaled vanilla textures and a procedurally generated map, in a format a mod site could read, and say which Nexus Mods disclosure category the mod falls under.
3. A player asks you to add a voice pack cloned from the game's lead actor, saying "it's only for my own playthrough". Write your answer to them in three or four sentences.

# Part V: The Study
