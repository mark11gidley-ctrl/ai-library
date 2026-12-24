# Chapter 4: Game Files and Assets


Before you change a game, learn how it stores itself. Every game is an executable plus a pile of data, and modding is mostly the art of finding the right file, knowing its format and changing it in a way the game accepts. This chapter tours a typical install, the archive and file formats you will meet, how to identify an unknown file, and how load order decides which change wins.

## 4.1 Anatomy of an install

Open any game folder and you will find the same parts under different names.

| Part | What it holds | Where to look |
| --- | --- | --- |
| Executable | The engine and game code compiled for your platform | `Game.exe`, a launcher, `.app` bundles on macOS |
| Engine libraries | Shared code: physics, audio, the scripting runtime | `.dll`, `.so` or `.dylib` files beside the executable |
| Game code | The game’s own logic, sometimes in a managed language | Unity Mono games: `Game_Data/Managed/Assembly-CSharp.dll`; Unity IL2CPP games: `GameAssembly.dll` with a metadata file |
| Data and archives | Textures, models, sounds, levels, item tables | `Data/`, `Content/`, `.pak`, `.pck`, `.vpk`, `.bsa`, `.ba2` files |
| User folder | Saves, settings, logs, often the mods folder | Documents, `AppData` on Windows, `~/.local/share` or `~/.config` on Linux |

The engine tells you a lot. Unity games have a `Game_Data` folder and `UnityPlayer.dll`. Unreal Engine games keep content in `.pak` files (newer versions also use `.utoc` and `.ucas` files) under `Content/Paks`. Godot games ship a `.pck` file. Source engine games use `.vpk` archives. Bethesda’s Creation Engine games use plugin files (`.esm`, `.esp`, `.esl`) for game data and `.bsa` or `.ba2` archives for assets. Knowing the engine tells you which community tools and guides apply.

## 4.2 Archives and loose files

Games pack thousands of files into a few large archives because one big file loads faster, compresses better and is harder to break by accident. Archives are often ordinary formats in disguise: Minecraft’s `.jar` files and many `.pk3` and `.pak` files are ZIP archives with a different extension.

Most engines also read **loose files**: files sitting in a data folder outside any archive. When a loose file has the same path as one inside an archive, many games use the loose file. That rule is what makes simple asset replacement work. Some games instead read archives in a fixed **mount order**, where a later archive overrides an earlier one, and mods ship their own small archive that mounts last. Find out which rule your game uses before you ship anything.

## 4.3 Formats you will meet

| Category | Common formats | Notes |
| --- | --- | --- |
| Textures | PNG, TGA, DDS, KTX2 | DDS holds GPU-compressed data (BC1, BC3, BC5, BC7) and mipmaps; games often require it |
| Models | FBX, glTF and GLB, OBJ, engine formats such as NIF or MDL | Engine formats need a converter or Blender plugin |
| Animation | FBX, glTF, engine-specific | Must match the game’s skeleton bone names |
| Audio | WAV, OGG Vorbis, Opus, FMOD `.bank`, Wwise `.bnk` and `.wem` | Middleware banks need the game’s middleware tools or community unpackers |
| Data | JSON, XML, YAML, CSV, INI, TOML, Lua tables, binary tables | Text data is the easiest door into a game |
| Text and localisation | `.json`, `.csv`, `.cfg`, `.po`, string tables | Usually one file per language |
| Levels and maps | Engine-specific | Usually edited only with official editors |
| Scripts | Lua, Python, C#, Java, Papyrus, custom languages | Chapter 7 covers them |

## 4.4 Identifying an unknown file

Extensions lie. A file called `music.dat` might be ordinary Ogg audio. Most formats begin with a fixed signature called a **magic number**, so the first few bytes reveal what a file really is. This short tool checks the common ones:

```python
"""Guess what a game file really is from its first bytes (its "magic number").
Usage: python3 sniff.py FOLDER   -> counts file kinds under FOLDER"""
import sys
from collections import Counter
from pathlib import Path

MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"DDS ", "DDS texture"),
    (b"OggS", "Ogg audio (Vorbis/Opus)"),
    (b"RIFF", "RIFF container (WAV audio or similar)"),
    (b"PK\x03\x04", "ZIP archive (also .jar, .pk3, many mod formats)"),
    (b"glTF", "binary glTF model (.glb)"),
    (b"UnityFS", "Unity asset bundle"),
    (b"BSA\x00", "Bethesda archive (BSA)"),
    (b"BTDX", "Bethesda archive (BA2)"),
    (b"GDPC", "Godot pack (.pck)"),
    (b"\x7fELF", "Linux executable or library"),
    (b"MZ", "Windows executable or DLL"),
    (b"{", "probably JSON"),
    (b"<?xml", "XML"),
]


def sniff(path):
    with open(path, "rb") as f:
        head = f.read(16).lstrip(b"\xef\xbb\xbf \t\r\n")   # skip BOM and whitespace
    for magic, name in MAGIC:
        if head.startswith(magic):
            return name
    return "unknown"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    kinds = Counter()
    for p in root.rglob("*"):
        if p.is_file():
            kind = sniff(p)
            kinds[kind] += 1
            if p.suffix.lower() in (".dat", ".bin", "") or kind == "unknown":
                print(f"{p.relative_to(root)}: {kind}")
    for kind, n in kinds.most_common():
        print(f"{n:4}  {kind}")
```

Run against a small test folder that mimics a game install, it finds that `content.pak` is really a ZIP archive and `music.dat` is Ogg audio:

```text
$ python3 sniff.py fakegame
data/save.bin: unknown
data/sounds/music.dat: Ogg audio (Vorbis/Opus)
   2  Ogg audio (Vorbis/Opus)
   1  Windows executable or DLL
   1  ZIP archive (also .jar, .pk3, many mod formats)
   1  probably JSON
   1  unknown
   1  DDS texture
   1  PNG image
```

When the magic number is unknown, search the game’s modding wiki and community forums before you open a hex editor. Someone has usually documented the format already, and community tools are safer than home-made ones.

## 4.5 IDs, names and namespaces

Games refer to everything by an identifier: `iron_plate`, `minecraft:stone`, `Steel`, object `24`. Your mod’s content needs IDs too, and two mods that pick the same ID will collide. The cure is a **namespace**: a prefix unique to your mod.

- Minecraft uses `namespace:path` IDs, such as `mymod:ruby_sword`.
- Stardew Valley 1.6 asks mods to prefix IDs with their unique mod ID, such as `{{ModId}}_RubySword` in Content Patcher.
- Factorio and many others use a name prefix by convention, such as `mymod-ruby-sword`.

Two rules follow. Reuse a base-game ID only when you deliberately mean to change that thing. Never change an ID after release, because players’ saves store IDs, and a renamed item vanishes from every save that had it.

## 4.6 Load order and overrides

When several mods change the same thing, the game needs a rule. Nearly all games use some version of **last one wins**: mods load in an order, and a later mod’s change replaces an earlier one’s. What differs is the size of the thing being replaced:

- **File level:** two mods ship `textures/armor/iron_d.dds`; the later file is used and the earlier one is ignored entirely.
- **Record level:** Bethesda plugins override individual records (one weapon, one NPC), so two mods conflict only if they edit the same record.
- **Field level:** data-driven loaders such as Tinkerton, Factorio and Content Patcher merge individual fields, so one mod can change a recipe’s time while another changes its inputs.

The smaller the unit, the fewer real conflicts. Tinkerton shows all of this. Its `mods` folder holds six sample mods, including one with a broken manifest and one built for an older game version. Running it with mods:

```text
$ python3 tinkerton.py
Tinkerton 1.2.0
Load order: base > copper_age > electric_tools > faster_smelting > hard_mode
SKIP  broken_mod: mod.json is missing 'name'
SKIP  ancient_mod: needs game <1.0, have 1.2.0
CONFLICT items.iron_plate.value: copper_age then hard_mode (last one wins)
Recipes:
  Circuit        <- 3 Copper Wire, 1 Iron Plate  (2.0s)
  Copper Plate   <- 1 Copper Ore  (3.2s)
  Gear           <- 2 Iron Plate  (1.0s)
  Iron Plate     <- 2 Iron Ore  (1.6s)
  Copper Wire    <- 1 Copper Plate  (0.5s)
```

Each line is a real loader decision. Broken and outdated mods are skipped with a reason instead of crashing the game. `electric_tools` loads after `copper_age` because it depends on it. Two mods both set the iron plate’s value, and the loader reports the conflict and names the winner. And three mods changed the iron plate recipe without destroying each other’s work: `faster_smelting` halved its time, and `hard_mode` doubled its ore cost. Chapter 6 shows how those last two changes were written, and Chapter 8 walks through the loader code.

## 4.7 Saves and mods

Mods change what a save file contains. A save made with a mod that adds items will hold those item IDs, and removing the mod later can leave the game with references it cannot resolve. Depending on the game, the result is a warning, missing items, or a crash. As a modder:

- State clearly on your mod page whether the mod is safe to add to, and to remove from, an existing save.
- Store your mod’s own save data under your namespace, never in base-game fields.
- When you change data structures between versions, write a migration that upgrades old saves (Chapter 13).

## Exercises

1. Identify the engine of two games you own from their install folders. List the clues.
2. Extend `sniff.py` with two more signatures: `fLaC` (FLAC audio) and `BM` (bitmap image). Test it on a folder of your own files.
3. In Tinkerton, which mod would win the `items.iron_plate.value` conflict if `hard_mode` had no `load_after` field? Reason it out from the sorting rule, then check by editing the manifest and running the game.
