# Chapter 13: Assets, data and saving


A game is code plus a great deal of content: images, sounds, music, fonts, levels, enemy statistics, dialogue, settings and the player's saved progress. How you organise and load that content decides how fast the game starts, how easily designers can change it without touching code, and whether a power cut in the middle of saving destroys forty hours of someone's progress. This chapter covers asset loading, data-driven design and robust save files.

## 13.1 Organising assets

Keep content in a predictable folder tree next to the code:

```text
my_game/
├── main.py
├── game/              # code
└── assets/
    ├── images/
    ├── sounds/
    ├── music/
    ├── fonts/
    └── data/          # levels, enemy definitions, dialogue (JSON or text)
```

Three habits prevent most asset bugs:

1. **Build paths from the code's location, not the current directory.** A game started from a different folder, by double-clicking or from an installer, has a different current directory. Use `Path(__file__).resolve().parent / "assets"`.
2. **Treat file names as case-sensitive.** Windows and the default macOS file system ignore case, so `Player.png` and `player.png` are the same file there, but Linux, many web servers and some consoles treat them as different. Use lower-case names everywhere.
3. **Never hard-code machine-specific paths** such as `C:\Users\me\Desktop\game\ship.png`.

## 13.2 An asset cache

Loading from disk is slow, and the same image or sound is used by many objects. An **asset cache** (or asset manager) loads each file once, on first request, and returns the same object every time after that. It is also the one place to apply rules such as "always call `convert_alpha()`" (Section 11.2), substitute a bright magenta placeholder for a missing image so the game does not crash, and later add preloading for a level.

This example writes a small image to disk first, so it runs without any asset files:

```python
# file: assets.py
from pathlib import Path

import pygame


class Assets:
    def __init__(self, root):
        self.root = Path(root)
        self._images = {}
        self.disk_loads = 0

    def image(self, name):
        if name not in self._images:
            path = self.root / "images" / name
            try:
                surface = pygame.image.load(path)
                self.disk_loads += 1
            except (FileNotFoundError, pygame.error):
                print(f"warning: missing image {path.name}, using placeholder")
                surface = pygame.Surface((16, 16))
                surface.fill((255, 0, 255))              # loud magenta: easy to spot
            if pygame.display.get_surface() is not None:
                surface = surface.convert_alpha()        # fast blitting (Section 11.2)
            self._images[name] = surface
        return self._images[name]


if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((64, 64))
    (Path("assets") / "images").mkdir(parents=True, exist_ok=True)
    ship = pygame.Surface((24, 16), pygame.SRCALPHA)
    pygame.draw.polygon(ship, (200, 220, 255), [(0, 16), (12, 0), (24, 16)])
    pygame.image.save(ship, "assets/images/ship.png")    # make a file to load

    assets = Assets("assets")
    a = assets.image("ship.png")
    b = assets.image("ship.png")
    print("same object both times:", a is b, "| disk loads:", assets.disk_loads)
    print("size:", a.get_size())
    missing = assets.image("boss.png")
    print("placeholder size:", missing.get_size())
```

Output:

```text
same object both times: True | disk loads: 1
size: (24, 16)
warning: missing image boss.png, using placeholder
placeholder size: (16, 16)
```

For large games the cache also unloads what a level no longer needs, and loading moves to a background thread behind a **loading screen**, so the window keeps responding. In Python, `threading` works for this because image decoding and file reading release the interpreter lock for much of their work; keep all `pygame.display` calls on the main thread.

## 13.3 Data-driven design

If the numbers that describe your game live in code, every balance change needs a programmer. If they live in data files, a designer can change an enemy's speed, a level's layout or a weapon's damage, save the file and run the game. This is **data-driven design**, and it scales from a game jam to a large studio.

JSON is a good default format for game data: human-readable, editable in any text editor, and read by Python's standard `json` module. Always **validate** data when loading it, with clear error messages, because a typing mistake in a data file should produce "enemies.json: 'bat' has negative speed" at start-up, not a crash ten minutes into play.

```python
import json

ENEMIES_JSON = """
{
  "slime": {"health": 3, "speed": 40, "damage": 1, "behaviour": "wander"},
  "bat":   {"health": 1, "speed": 120, "damage": 1, "behaviour": "chase"},
  "golem": {"health": 20, "speed": -15, "damage": 4, "behaviour": "guard"}
}
"""

REQUIRED = {"health": int, "speed": (int, float), "damage": int, "behaviour": str}
BEHAVIOURS = {"wander", "chase", "guard"}


def load_enemy_types(text, source="enemies.json"):
    data = json.loads(text)
    errors = []
    for name, spec in data.items():
        for field, kind in REQUIRED.items():
            if field not in spec:
                errors.append(f"{source}: '{name}' is missing '{field}'")
            elif not isinstance(spec[field], kind):
                errors.append(f"{source}: '{name}'.{field} has the wrong type")
        if spec.get("speed", 0) < 0:
            errors.append(f"{source}: '{name}' has negative speed")
        if spec.get("behaviour") not in BEHAVIOURS:
            errors.append(f"{source}: '{name}' has unknown behaviour {spec.get('behaviour')!r}")
    return data, errors


types, problems = load_enemy_types(ENEMIES_JSON)
print("loaded:", ", ".join(types))
for p in problems:
    print("ERROR", p)
```

Output:

```text
loaded: slime, bat, golem
ERROR enemies.json: 'golem' has negative speed
```

The same approach works for levels. Small games often store levels as text grids, as in Section 9.7, which can be edited in any text editor. Larger ones use a level editor: **Tiled**, a free, widely used map editor, saves tile maps, object layers and custom properties as XML (`.tmx`) or JSON files, and libraries exist to load them in pygame, Godot, Unity and most other engines. Unity and Godot also have their own data formats, ScriptableObjects and Resources, covered in their books. Whatever the format, put **data in data files and behaviour in code**: a file can say an enemy's behaviour is `"chase"`, but the chase logic belongs in code (or, for complex behaviour, in the data-driven AI tools of the *Game AI* book).

## 13.4 What to save

A save file should contain the **minimum state needed to reconstruct the game**, not a dump of every object. Save the player's position, health, inventory, which level they are on, which doors are open, which bosses are dead and which collectibles are taken. Do not save things that can be rebuilt: images, the level's static geometry, enemy statistics that come from data files, or anything cached. Smaller saves are faster, survive game updates better, and are easier to debug.

Identify things in the world by **stable IDs** that come from the level data ("door_03", "chest_forest_2"), not by their position in a list, which changes whenever a designer adds an object to the level.

## 13.5 Saving safely

Three rules make a save system trustworthy:

1. **Version every save.** Store a `version` number. When the save format changes in an update, write a **migration** that upgrades old saves step by step, rather than refusing to load them.
2. **Write atomically.** Never overwrite the only copy in place. Write the new save to a temporary file, flush it to disk, then rename it over the old one with `os.replace`, which on modern operating systems swaps the file in one step. If the game crashes or the power fails mid-write, the old save is still intact. Keeping the previous save as a backup is cheap extra protection.
3. **Detect corruption.** Store a checksum (such as a SHA-256 hash of the contents) and check it when loading, so a damaged file produces a clear message and a fallback to the backup, instead of strange behaviour.

A checksum detects accidental damage; it does not stop a determined player from editing their own single-player save, and that is usually fine. For anything that matters to other players (multiplayer progress, leaderboards, purchases), keep the authoritative state on a server.

**Never load save files with `pickle`.** Python's `pickle` format can run arbitrary code when loaded, so a save file shared online could take over the player's computer. Use JSON (or another plain data format) for anything a player might download or share.

```python
# file: saves.py
import hashlib
import json
import os
from pathlib import Path

CURRENT_VERSION = 3


def _checksum(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def migrate(payload):
    """Upgrade an old save one version at a time."""
    while payload["version"] < CURRENT_VERSION:
        v = payload["version"]
        if v == 1:                                    # v2 added a coin counter
            payload["coins"] = 0
        elif v == 2:                                  # v3 renamed 'hp' to 'health'
            payload["health"] = payload.pop("hp")
        payload["version"] = v + 1
    return payload


def save_game(path, state):
    path = Path(path)
    payload = dict(state, version=CURRENT_VERSION)
    blob = {"checksum": _checksum(payload), "data": payload}
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(blob, f, indent=2)
        f.flush()
        os.fsync(f.fileno())                          # make sure it reached the disk
    if path.exists():
        os.replace(path, path.with_name(path.name + ".bak"))   # keep the previous save
    os.replace(tmp, path)                             # swap in the new save in one step


def load_game(path):
    path = Path(path)
    for candidate in (path, path.with_name(path.name + ".bak")):
        try:
            blob = json.loads(candidate.read_text(encoding="utf-8"))
            if "checksum" in blob and blob["checksum"] != _checksum(blob["data"]):
                raise ValueError("checksum mismatch")
            data = blob.get("data", blob)             # very old saves had no wrapper
            return migrate(data), candidate.name
        except (OSError, ValueError, KeyError) as error:
            print(f"could not load {candidate.name}: {error}")
    return None, None
```

```python
import json
from pathlib import Path

from saves import load_game, save_game

save_dir = Path("save_demo")
save_dir.mkdir(exist_ok=True)
slot = save_dir / "slot1.json"
for f in save_dir.iterdir():
    f.unlink()

# 1. An old version-1 save from an earlier release, with no checksum wrapper
slot.write_text(json.dumps({"version": 1, "level": "forest", "hp": 5}))
state, source = load_game(slot)
print("migrated old save:", state, "from", source)

# 2. Save normally twice, then damage the newest file
save_game(slot, {"level": "forest", "health": 5, "coins": 12})
save_game(slot, {"level": "caves", "health": 4, "coins": 30})
text = slot.read_text()
slot.write_text(text.replace('"coins": 30', '"coins": 99999'))   # tampering or disk damage
state, source = load_game(slot)
print("after damage:", state, "from", source)
print("files:", sorted(p.name for p in save_dir.iterdir()))
```

Output:

```text
migrated old save: {'version': 3, 'level': 'forest', 'coins': 0, 'health': 5} from slot1.json
could not load slot1.json: checksum mismatch
after damage: {'level': 'forest', 'health': 5, 'coins': 12, 'version': 3} from slot1.json.bak
files: ['slot1.json', 'slot1.json.bak']
```

The old version-1 save is upgraded through both migrations. The damaged newest save fails its checksum, and the loader falls back to the backup, losing one save's progress instead of everything.

## 13.6 Where saves and settings go

Save files belong in the operating system's per-user application data folder, not next to the game, which may be read-only after installation:

| System | Usual location |
| --- | --- |
| Windows | `%APPDATA%\YourGame` (in the user's `AppData\Roaming` folder) |
| macOS | `~/Library/Application Support/YourGame` |
| Linux | `~/.local/share/yourgame` (or `$XDG_DATA_HOME`) |

pygame-ce provides `pygame.system.get_pref_path(org, app)`, which returns the right folder (it wraps SDL's `SDL_GetPrefPath`). With plain pygame, the `platformdirs` package does the same job, or you can build the path from the table. Engines provide their own equivalents: `Application.persistentDataPath` in Unity and the `user://` path in Godot.

Keep **settings** (volume, key bindings, screen mode, accessibility options) in a separate file from **saves**. Settings belong to the player, across every save slot, and should survive starting a new game.

## 13.7 Licences for content you did not make

Not every asset has to be made by you. Free and paid asset packs, fonts and music are widely available, but each has a licence, and the licence decides what you may do. Assets released under **CC0** (public domain dedication), such as the large packs from Kenney, can be used for anything without credit. **CC BY** requires credit to the author. Some licences forbid commercial use or redistribution in source form. Keep a `CREDITS.txt` listing every third-party asset, its author, where you got it and its licence; it is good practice, often required, and it saves a frantic search before release.

## Common mistakes

- **Paths relative to the current directory,** which break when the game is started differently.
- **Mixed-case file names** that work on Windows and fail on Linux or the web.
- **Loading the same file many times,** or loading during play.
- **Balance numbers buried in code.**
- **Saving everything** instead of the minimum state, so saves break with every update.
- **Overwriting the only save in place,** so a crash corrupts it.
- **No version number,** so old saves cannot be migrated.
- **Using `pickle` for save files.**
- **Shipping assets without checking their licences.**

## Summary

- Keep assets in a clear folder tree; build paths from the code's location; use lower-case names.
- An asset cache loads each file once, converts images, and supplies placeholders for missing files.
- Put tunable numbers and level layouts in validated data files.
- Save the minimum state with stable IDs and a version number; migrate old saves.
- Write saves atomically, keep a backup, and verify a checksum on load.
- Store saves and settings in the per-user data folder; credit and respect asset licences.

## Exercises

13.1 Add a `sound(name)` method to `Assets` that caches `pygame.mixer.Sound` objects the same way, with a silent placeholder for missing files.

13.2 Extend `load_enemy_types` so that every enemy may also have an optional `"drops"` list, each item a name that must exist in a separate `items.json`. Report an error for unknown items.

13.3 Write a version 4 of the save format that adds `"settings_hash"` and splits `"level"` into `"world"` and `"stage"` (so `"forest"` becomes world `"forest"`, stage `1`). Add the migration and show a version-1 save loading as version 4.

13.4 Simulate a crash during saving: change `save_game` so that, when a `crash` flag is set, it raises an exception after writing half the temporary file. Show that `load_game` still returns the previous good save.

13.5 Write a `Settings` class with `load()` and `save()` that stores volume levels and key bindings (from Chapter 5's `InputMap`) as JSON, uses defaults for any missing value, and ignores unknown keys, so that settings files from older and newer versions both load.
