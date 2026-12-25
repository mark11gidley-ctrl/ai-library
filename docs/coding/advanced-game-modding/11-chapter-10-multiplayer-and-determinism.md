# Chapter 10: Multiplayer and Determinism


Multiplayer is where mods go wrong most expensively. A single-player bug costs one player an evening; a multiplayer bug ruins a session for everyone on the server. This chapter explains the two network models games use, why mods for lockstep games must be perfectly deterministic, how to find a desync, and how client-server games split mod code between the machines. It ends with the line that must not be crossed: changing other players’ experience without their consent.

## 10.1 Two network models

| Model | How it works | Games | What it demands of mods |
| --- | --- | --- | --- |
| Deterministic lockstep | Every machine runs the full simulation; only player inputs are sent. All machines must compute exactly the same result every tick | Factorio, many real-time strategy games | Every mod must be installed on every machine at the same version, and must be perfectly deterministic |
| Client-server (authoritative server) | The server runs the real simulation and sends state to clients; clients predict and display | Minecraft, Garry’s Mod, most action games | Server mods change the game for everyone; client mods change only what one player sees and does; the two sides must agree on shared content |

Lockstep games sync mods automatically (Factorio downloads the server’s mod set when you join) because a single difference breaks everything. Client-server games tolerate different client mods, which is why they need clear rules about what a client mod may do.

## 10.2 What makes a simulation non-deterministic

In lockstep, any value that can differ between machines and reaches game state causes a desync. The usual suspects:

| Source | Example | Fix |
| --- | --- | --- |
| Unseeded randomness | `math.random()` seeded from the clock | Use the game’s synchronised random generator, or one seeded from saved state |
| Iteration order | Looping over a hash table or set whose order varies by machine or run | Sort keys before iterating, or keep an ordered list |
| Local or session state | A variable not stored in saved state (Chapter 9, 9.3) | Keep all game state in the saved table |
| Time and the outside world | Wall-clock time, file reads, player names from the operating system | Never let them reach game state |
| Floating point differences | Different maths libraries or instructions on different machines | Use the game’s own maths functions; prefer integers or fixed point for state |
| Per-player settings used in logic | A client-side setting changes a calculation | Use only settings the game synchronises (Factorio’s startup and map settings) for simulation |

## 10.3 A lockstep simulation in miniature

`lockstep.py` runs a tiny three-player game from a fixed list of inputs and prints a hash of the whole state after every tick. All randomness comes from one generator seeded from the game’s seed. Two mods implement the same idea: every ten ticks, the player with the fewest towers gets a bonus ore. One breaks ties by name; the other iterates a Python `set`, whose order for strings depends on a per-process hash seed, just as Lua’s `pairs` order can differ between machines:

```python
"""lockstep.py: a deterministic lockstep simulation with desync detection.

Every peer runs the same simulation from the same inputs and publishes a hash
of its state each tick. The first tick where hashes differ is the desync.
  python3 lockstep.py MODSET   -> prints one state hash per tick as JSON
"""
import hashlib
import json
import random
import sys

TICKS = 40
INPUTS = {5: ("ana", "mine"), 9: ("ben", "mine"), 14: ("cy", "build"),
          20: ("ana", "build"), 31: ("ben", "mine")}


class Game:
    def __init__(self, seed):
        self.tick = 0
        self.rng = random.Random(seed)            # the ONLY randomness allowed
        self.players = {name: {"ore": 0, "towers": 0} for name in ("ana", "ben", "cy")}

    def state_hash(self):
        blob = json.dumps({"tick": self.tick, "players": self.players}, sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()[:12]


def apply_input(game, who, action):
    p = game.players[who]
    if action == "mine":
        p["ore"] += game.rng.randint(1, 6)       # seeded, so identical on every peer
    elif action == "build" and p["ore"] >= 3:
        p["ore"] -= 3
        p["towers"] += 1


# ---- mods -------------------------------------------------------------------
def bonus_good(game):
    """Every 10 ticks, the player with the fewest towers gets 1 ore.
    Ties are broken by name, so every peer picks the same player."""
    if game.tick % 10 == 0:
        name = min(sorted(game.players), key=lambda n: game.players[n]["towers"])
        game.players[name]["ore"] += 1


def bonus_bad(game):
    """Same idea, but iterates a set: its order depends on the process's hash seed."""
    if game.tick % 10 == 0:
        fewest = min(p["towers"] for p in game.players.values())
        for name in set(game.players):           # BUG: order differs between processes
            if game.players[name]["towers"] == fewest:
                game.players[name]["ore"] += 1
                break


MODSETS = {"good": [bonus_good], "bad": [bonus_bad]}


def run(modset, seed=1234):
    game, hashes = Game(seed), []
    for tick in range(1, TICKS + 1):
        game.tick = tick
        if tick in INPUTS:
            apply_input(game, *INPUTS[tick])
        for mod in MODSETS[modset]:
            mod(game)
        hashes.append(game.state_hash())
    return hashes


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1])))
```

Two peers run as separate processes with different hash seeds, the way two computers would differ:

```python
"""Run two peers as separate processes (different hash seeds, like two PCs)."""
import json
import os
import subprocess
import sys


def peer(modset, hash_seed):
    env = dict(os.environ, PYTHONHASHSEED=str(hash_seed))
    out = subprocess.run([sys.executable, "lockstep.py", modset], env=env,
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


for modset in ("good", "bad"):
    for seeds in ((1, 2), (3, 4), (5, 6)):
        a, b = peer(modset, seeds[0]), peer(modset, seeds[1])
        first = next((i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
        result = "in sync" if first is None else f"DESYNC at tick {first}"
        print(f"{modset:<5} hash seeds {seeds}: {result}")
```

```
Output
good  hash seeds (1, 2): in sync
good  hash seeds (3, 4): in sync
good  hash seeds (5, 6): in sync
bad   hash seeds (1, 2): DESYNC at tick 10
bad   hash seeds (3, 4): in sync
bad   hash seeds (5, 6): DESYNC at tick 10
```

The second pair of peers stayed in sync by luck: both happened to iterate the set in an order that picked the same player. That is why non-determinism bugs survive testing. A mod can pass a dozen two-player sessions and then desync the first time four players with different machines join. Test with as many different machines and configurations as you can, and treat “it worked for me” as no evidence at all.

## 10.4 Finding a desync

Games that use lockstep compare a checksum of the state every tick or every few ticks, as the demo does. When they differ, a good game writes a desync report: the state of each machine at the moment of divergence. Factorio saves a desync report folder containing the level as both sides saw it. To find the cause:

1. **Find the first divergent tick.** Everything after it is noise. The demo’s search for the first unequal hash is the core of every desync tool.
2. **Diff the two states at that tick**, using a differ like the one in Chapter 3. The first differing value names the system responsible.
3. **Check what ran on that tick.** In the demo, the bonus mod runs every ten ticks and the desync appears exactly at tick 10.
4. **Reproduce with two local instances** under different conditions (different hash seeds, different join times, a save and load in the middle).
5. **Bisect the mod list** (first book, 11.4) if you do not know which mod is responsible.

## 10.5 Client-server games: which side runs what

In client-server games, a mod has code that may run on the server, the client, or both. Getting it wrong crashes dedicated servers (which have no graphics or input classes) or produces mods that only work in single-player.

| Code that | Runs on | Example |
| --- | --- | --- |
| Changes game rules, spawns, damage, loot | Server | A custom boss fight |
| Defines shared content (items, blocks, entities) | Both, identically | A new ore; the client needs it to display, the server to simulate |
| Draws interfaces, plays sounds, handles keys | Client | A minimap |
| Sends player intent | Client sends, server checks | “Open the mod’s shop” packet; the server checks the player may and the price is right |

Two rules follow. **Keep client-only classes out of common code**, or a dedicated server will crash trying to load them; Fabric and NeoForge separate client entry points and mark client-only mixins for this reason. **Never trust the client.** A server mod that accepts “give me 100 gold” from a packet will be abused. Clients send requests; servers validate them against server state and apply only what the rules allow.

Shared content must match exactly: same IDs, same versions. Good loaders check this when a player connects and refuse with a message that lists the differences. If yours does not, add a handshake that compares mod lists and versions.

## 10.6 Consent and fairness

On a server, other people’s experience is at stake. A client-side mod is acceptable in multiplayer only when it changes nothing other players can see or compete against, and the server and community allow it: interface layouts, accessibility aids, performance tweaks. A mod that reveals hidden information, automates play, or changes what other players experience without the server’s consent is cheating, whatever it is called (Chapter 1, 1.3). Server owners decide what their server runs, and players decide what they join; build mods that respect both.

## Exercises

1. Fix `bonus_bad` without using `sorted`, by keeping the player list in a fixed order. Run `peers.py` with ten pairs of hash seeds and confirm every pair stays in sync.
2. Add a third mod to `lockstep.py` that gives a random player a gift every 15 ticks. Write it once with the game’s seeded generator and once with an unseeded `random.Random()`, and show which desyncs and why.
3. Write `first_difference(state_a, state_b)` that returns the first path at which two state dictionaries differ, and use it to report which player’s ore diverged at tick 10.
4. A Minecraft server mod adds a shop. Describe the packets the client sends and the checks the server must make before completing a purchase.
