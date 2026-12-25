# Advanced Game Modding

Dec 24, 2026 · @Mark Gidley

## Preface

*Modding Games* took you from a first texture swap to a published, maintained mod. This book picks up where it stopped. It is about the work that separates a hobby mod from a mod that thousands of people and other modders depend on: reading and writing binary formats, building your own tools, patching code at runtime without breaking other mods, designing APIs that other modders build on, keeping multiplayer games in sync, migrating saves safely, profiling, automated testing, security, and running a project the size of a total conversion.

The book stays inside the same rules as the first one. Everything here is for single-player play, for officially supported multiplayer channels such as dedicated servers and mod sync, or for your own games and tools. It does not teach cheating in online games, bypassing anti-cheat or DRM, or redistributing a game’s files, and Chapter 1 explains where advanced techniques meet those lines.

### Who it is for

1. **Modders who have shipped something.** You have read *Modding Games* or have equivalent experience: you know manifests, load orders, data mods, scripting mods and the basics of Harmony or Mixin.
2. **Framework and tool authors.** You want to write the library, loader, unpacker or editor that other modders use.
3. **Game developers.** You want your game to be a good modding platform, and you want to see the problems your modders will hit before they hit them.

### What it assumes

You can program comfortably in at least one language and read Python, Lua, C# and Java at the level of the first book. You know Git. Part II is easier if you have read the *Unity and C#* book (for Harmony) and *Advanced Lua* (for sandboxing and Lua internals). Chapter 2 uses Python’s `struct` module, which it explains.

### How the examples were checked

Every Python example was run with Python 3.13 on Linux, and the output shown is what it printed. Lua examples were run in Lua 5.4 through the lupa library (version 2.9), against a small harness that stands in for a game’s API. Java examples that do not need a game (Chapter 6’s plugin loader) were compiled and run with Java 21.

Some code only runs inside a game or needs tools that were not available: C# for Harmony, BepInEx and tModLoader, Java mixins for Fabric, UE4SS Lua for Unreal games, Kaitai Struct specifications and GitHub Actions workflows. Those listings say **not run** in their first line. They follow each project’s documentation as of December 2026, but check them against the version you use, because modding APIs change often. Appendix F lists exactly what was and was not run.

### How the book is organised

- **Part I, Tools of the trade (Chapters 1 to 3):** the rules for advanced work, reading and writing binary formats, and building your own modding tools.
- **Part II, Code inside the game (Chapters 4 to 7):** how loaders get code into a game, Harmony in depth, the JVM and Mixin, and Unity and Unreal games without official tools.
- **Part III, Systems (Chapters 8 to 11):** designing APIs for other modders, Lua mod platforms in depth, multiplayer and determinism, and saves and data migration.
- **Part IV, Large projects (Chapters 12 to 16):** performance, testing and continuous integration, security, total conversions, and sustaining a large mod for years.
- **Appendices:** exercise solutions, a glossary, checklists, the Tinkerton 2 listings, resources, and what was run.

### The running example: Tinkerton 2

The first book used Tinkerton, a 250-line crafting game, to show what a mod loader does. This book grows it into Tinkerton 2: it gains an archive format (TPAK), a tool kit, a runtime patcher modelled on Harmony, an event bus and versioned service registry for mod APIs, a tick loop, deterministic lockstep multiplayer, versioned saves with migrations, and a hardened loader. Each piece is small enough to read in one sitting and runs anywhere Python runs, so every Tinkerton exercise can be checked for real. Appendix D lists where each piece lives.

### Conventions

- Code is in monospace. A block that starts with `Output` shows what the code printed.
- File paths use forward slashes.
- Each chapter ends with exercises. Solutions are in Appendix A. Try each one before you look.
- “The first book” means *Modding Games: A Practical Guide from First Texture Swap to Published Mod*. Section references like “first book, 8.5” point into it.

# Part I: Tools of the Trade

## Chapter 1: Advanced Modding, Scope and Rules

Advanced modding is the same craft as beginner modding, practised for other people. Once players and other modders depend on your work, every choice about technique, compatibility and safety has consequences beyond your own install. This chapter maps the techniques the book covers, shows where each one meets the legal and ethical rules from the first book, and sets up a working environment fit for serious work.

### 1.1 What changes when a mod gets serious

A mod becomes serious in one of three ways: many players install it, other mods depend on it, or it changes the game deeply enough that mistakes damage saves. Each brings new duties.

| Situation | What it demands |
| --- | --- |
| Thousands of players | Releases that never break saves, clear changelogs, fast fixes after game updates |
| Other mods depend on you | A stable, versioned API, deprecation before removal, documentation |
| Deep changes (code patches, new systems) | Compatibility with other code mods, performance budgets, automated tests |
| Multiplayer support | Determinism, server and client separation, version checks that refuse mismatches |
| A team | Version control discipline, code review, shared build scripts, a decision process |

None of this needs a big studio. It needs habits, and most of this book is about turning those habits into tools and code.

### 1.2 A map of advanced techniques

| Technique | What it is for | Main risk | Chapter |
| --- | --- | --- | --- |
| Binary format parsing | Reading and repacking archives, saves and assets the game has no tools for | Corrupting data; distributing game files | 2 |
| Custom tools | Validating, diffing, converting and building mods at scale | Tools that silently change data | 3 |
| Code injection through a loader | Running your code in a game without official scripting | Instability; breaking terms | 4, 7 |
| Runtime patching (Harmony, Mixin) | Changing game methods without editing files | Conflicts with other mods; breaking on updates | 5, 6 |
| API and framework design | Letting other mods build on yours | Breaking dependants with every change | 8 |
| Deterministic simulation | Mods that work in lockstep multiplayer | Desyncs that ruin sessions | 9, 10 |
| Save migration | Changing your data model without losing players’ progress | Destroyed saves | 11 |
| Profiling | Keeping mods fast in long sessions | Lag that players blame on the game | 12 |
| Automated testing and CI | Catching regressions before players do | False confidence from weak tests | 13 |
| Hardening loaders | Keeping untrusted mods and archives from harming players | Remote code execution through a mod or save | 14 |

### 1.3 Where advanced techniques meet the rules

The first book’s Chapter 2 set out the ground rules. Advanced techniques push closer to them, so here is how each one sits.

| Technique | Generally acceptable | Crosses the line |
| --- | --- | --- |
| Reading game files | Studying formats to make your mod work, where the licence does not forbid it | Publishing the game’s extracted files or a tool that ships them |
| Decompiling code | Reading it to find which method to patch, with community mappings | Publishing decompiled game code; doing it where the licence forbids it |
| Runtime patching | Single-player mods; mods on servers you run; games whose policy allows code mods | Patching an online client to gain an advantage |
| Memory inspection | Debugging your own mod; single-player tools the community accepts, such as trainers for offline games | Reading or writing memory of an online or anti-cheat-protected game |
| Loader and injector use | Established, documented loaders the community uses for that game | Anything that hides from, disables or fools anti-cheat or DRM |
| Multiplayer mods | Dedicated servers, official mod sync, private servers with the owner’s consent | Client-side changes that other players cannot see or refuse |

Two principles cover the cases the table misses. First, your mod should only ever change the experience of people who chose to install it. Second, if a technique only works by deceiving the game’s protection systems, it is not a modding technique. When a game’s terms forbid code mods entirely, use only what its official tools allow.

### 1.4 If you find a security bug

Advanced modders read code and formats closely, so they find bugs that developers missed: a save file that can run code, a mod loader that extracts files outside its folder, a server that trusts what a client sends. Treat these as security vulnerabilities, not as features.

1. **Stop exploring once you understand the problem.** Do not test it against other people’s machines or servers.
2. **Report it privately** to the developer or the loader’s maintainers. Many projects publish a security contact or a `SECURITY.md` file; otherwise use their official support channel and ask for a private contact.
3. **Give them time to fix it**, commonly 90 days, before you discuss it publicly, and agree a date with them.
4. **Never publish a working exploit** that harms players. A description of the bug class and the fix is enough for others to learn from.

Chapter 14 shows how to avoid creating such bugs in your own loaders and tools.

### 1.5 Working with developers and other modders

The best advanced mods are made with the developer’s knowledge, not around it.

- **Use the official channels.** Many developers run modding forums or Discord servers, publish API changelogs, and offer test branches before big updates.
- **Ask before you depend on internals.** A developer who knows your mod patches a method may keep it stable, or add an official hook so you do not need the patch.
- **Read the licence of every framework you use.** Harmony and the Mixin library are released under the MIT licence; the Fabric loader under Apache 2.0; BepInEx under LGPL 2.1. Each sets terms for redistribution and attribution that your release must follow.
- **Build on shared frameworks** rather than writing your own loader for a game that already has one. Two loaders in one game usually means two incompatible mod ecosystems.

### 1.6 A professional workbench

The first book’s workbench was one game install, an editor and Git. Advanced work needs more structure.

1. **One clean, untouched install per supported game version.** Keep them separate from the copy you play. Steam’s beta branches and the game’s own launchers can usually give you older versions.
2. **A scripted setup.** A script that installs your loader, frameworks and mod into a clean install, so every test starts from a known state.
3. **Logs you can find.** Note where each game, loader and framework writes its logs, and turn on verbose logging in test installs.
4. **A test saves library.** Saves made with each released version of your mod, plus saves from a vanilla game, kept in version control or a shared folder.
5. **Reference material, kept separately.** Community mappings, format notes and API documentation for each game version you support, with the version written on each.
6. **An environment file.** A short `ENVIRONMENT.md` in your repository that lists game versions, loader and framework versions, tool versions and paths, so another contributor can reproduce your setup.

### Exercises

1. For a game you mod, find out whether its terms allow code mods, and whether it uses anti-cheat. Write down which rows of the 1.3 table apply to it.
2. You notice that a game loads a mod’s Lua scripts from a save file without sandboxing, so a shared save could run code on anyone who opens it. Write the private report you would send the developer, in under 150 words.
3. Write an `ENVIRONMENT.md` for one of your mods, covering game version, loader, frameworks, tools and test saves.

## Chapter 2: Reading and Writing Binary Formats

Games keep most of their data in binary files: archives, saves, meshes, maps and compiled scripts. When a game has no official tools for a format, the community writes readers and writers for it, and those tools become the foundation every other mod builds on. This chapter teaches you to read a binary layout, write a correct and defensive parser, and describe a format so others can use it. The worked example is TPAK, Tinkerton 2’s archive format, so everything can be run and checked.

Apply these skills to formats you are allowed to study (Chapter 1, 1.3): your own formats, open formats, and game formats whose licence and community practice allow it. Never publish a game’s extracted files.

### 2.1 Bytes, integers and endianness

A binary file is a sequence of bytes. A format gives those bytes meaning: these four bytes are a magic number, the next two are a version, the next eight are an offset. Three facts decide how bytes become numbers.

1. **Width.** An integer takes 1, 2, 4 or 8 bytes (8, 16, 32 or 64 bits). A 16-bit unsigned integer holds 0 to 65,535.
2. **Signedness.** A signed integer uses two’s complement, so the byte `ff` is 255 unsigned but -1 signed.
3. **Byte order (endianness).** In little-endian order the least significant byte comes first, so the 32-bit number 88 is stored as `58 00 00 00`. Big-endian stores `00 00 00 58`. PCs, consoles of the last two decades and phones are little-endian, so most game formats are too; network protocols and some older or Java-derived formats are big-endian.

Floats are almost always IEEE 754: 4 bytes for single precision, 8 for double. Strings are usually stored either with a length prefix (a 1, 2 or 4-byte count, then the bytes) or terminated by a zero byte. Text is usually UTF-8, but older games use code pages or UTF-16, so check.

### 2.2 Python’s struct module

`struct` converts between bytes and numbers using a format string. The first character sets byte order; the rest name the fields.

| Code | Meaning | Bytes |
| --- | --- | --- |
| `<` / `>` | Little-endian / big-endian, no padding | 0 |
| `B` / `b` | Unsigned / signed 8-bit integer | 1 |
| `H` / `h` | Unsigned / signed 16-bit integer | 2 |
| `I` / `i` | Unsigned / signed 32-bit integer | 4 |
| `Q` / `q` | Unsigned / signed 64-bit integer | 8 |
| `f` / `d` | 32-bit / 64-bit float | 4 / 8 |
| `4s` | Four raw bytes | 4 |

Always start with `<` or `>`. Without one, `struct` uses your machine’s native order and C alignment padding, so the same code can read different bytes on different machines. A precompiled `struct.Struct` object is faster when you read the same layout many times and documents the layout in one place:

```python
import struct
HEADER = struct.Struct("<4sHHIQ")   # magic, version, flags, count, index_offset
print(HEADER.size)                   # 20
magic, version, flags, count, index_offset = HEADER.unpack_from(data, 0)
```

### 2.3 Common layout patterns

Most game formats are built from a handful of patterns. Recognising them is half the work of reading a new format.

| Pattern | What it looks like | Examples |
| --- | --- | --- |
| Magic number | A fixed tag in the first bytes that identifies the format | `PK` for ZIP, `RIFF` for WAV, `BSA` for Bethesda archives |
| Version field | A small integer right after the magic; readers branch on it | Almost every format |
| Header with counts and offsets | Fixed-size header giving the number of entries and where tables start | Archives, mesh files |
| Table of contents at the end | The index is written last, so the writer can stream data first | ZIP’s central directory, TPAK |
| Chunks (tag, length, data) | Self-describing blocks a reader can skip if it does not know the tag | RIFF (WAV, AVI), PNG, IFF |
| Length-prefixed strings | A count, then that many bytes | Names in archive indexes |
| Alignment padding | Zero bytes so data starts at multiples of 4, 16 or a sector size | Console archives, GPU data |
| Compression per entry | Each entry stored raw or compressed, with both sizes recorded | ZIP, TPAK, most game archives |
| Checksums | A CRC or hash to detect corruption | ZIP’s CRC-32, PNG chunk CRCs |

Chunked formats are the most mod-friendly design: a reader skips chunks it does not understand, so new versions of a format can add data without breaking old readers. If you design a format for your own game, prefer chunks.

### 2.4 Exploring a file methodically

When you study a format, work from evidence, one hypothesis at a time.

1. **Dump the first bytes in hex** and look for a magic number and readable text.
2. **Look for counts and offsets.** A small number near the start that matches the number of files you expect is a count. A number that falls inside the file’s size is probably an offset; jump there and see whether the bytes make sense.
3. **Find the strings.** Names of entries are usually readable. The bytes just before a string are often its length.
4. **Compare files.** Two archives that differ by one entry, or two saves that differ by one action, show you which bytes hold what.
5. **Write down every field as you confirm it**, with its offset, width and meaning. This note becomes your format specification.

A tiny hex dumper that also decodes the TPAK header:

```python
"""xray.py: hex dump the start of a file and decode it as a TPAK header."""
import struct
import sys


def hexdump(data, width=16):
    for off in range(0, len(data), width):
        chunk = data[off:off + width]
        hexes = " ".join(f"{b:02x}" for b in chunk)
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"{off:08x}  {hexes:<{width * 3}} {text}")


data = open(sys.argv[1], "rb").read()
hexdump(data[:48])
magic, version, flags, count, index_offset = struct.unpack_from("<4sHHIQ", data)
print(f"magic={magic!r} version={version} flags={flags} "
      f"count={count} index_offset={index_offset} (file is {len(data)} bytes)")
```

Run on a two-entry archive:

```
Output
00000000  54 50 41 4b 01 00 00 00 02 00 00 00 58 00 00 00  TPAK........X...
00000010  00 00 00 00 78 da ab 56 ca 2c ca cf 8b 2f c8 49  ....x..V.,.../.I
00000020  2c 49 55 b2 52 a8 56 ca 4b cc 05 31 94 3c 81 c2  ,IU.R.V.K..1.<..
magic=b'TPAK' version=1 flags=0 count=2 index_offset=88 (file is 155 bytes)
```

Read it the way you would read an unknown file. `TPAK` is the magic. `01 00` is a little-endian 1, the version. `02 00 00 00` is a count of 2. `58 00 00 00 00 00 00 00` is 88, which is less than the file size of 155, so it is an offset. At offset 20 the bytes `78 da` appear: that is the standard header of zlib data compressed at the highest level, a pattern worth memorising along with `1f 8b` for gzip and `50 4b` for ZIP.

Community tools make this faster. ImHex and 010 Editor are hex editors that apply a pattern or template to colour and name the fields as you confirm them. Kaitai Struct turns a format description into parsers in many languages (2.7).

### 2.5 A reader and writer: TPAK

TPAK stores a header, then every entry’s data, then an index at the end. Each entry may be stored raw or compressed with zlib, and records a CRC-32 of its uncompressed bytes. The complete module:

```python
"""tpak.py: read and write TPAK, Tinkerton 2's archive format.

Layout (all integers little-endian):
  header  : magic b"TPAK" | u16 version | u16 flags | u32 count | u64 index_offset
  data    : the stored bytes of each entry, one after another
  index   : per entry: u16 name_len | name (UTF-8) | u64 offset | u32 stored
            | u32 size | u32 crc32 | u8 method (0 = stored, 1 = zlib)
"""
import struct
import zlib
from pathlib import PurePosixPath

MAGIC = b"TPAK"
HEADER = struct.Struct("<4sHHIQ")          # 20 bytes
ENTRY = struct.Struct("<QIIIB")            # 21 bytes after the name
STORED, ZLIB = 0, 1


class PakError(Exception):
    pass


def safe_name(name):
    """Archive names are relative POSIX paths with no '..' and no drive."""
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name:
        raise PakError(f"unsafe entry name: {name!r}")
    return str(p)


def write_pak(path, files, compress=True):
    """files: dict name -> bytes. Names are sorted so output is reproducible."""
    index = []
    with open(path, "wb") as f:
        f.write(b"\0" * HEADER.size)               # placeholder header
        for name in sorted(files):
            raw = files[name]
            packed = zlib.compress(raw, 9) if compress else raw
            method = ZLIB if compress and len(packed) < len(raw) else STORED
            if method == STORED:
                packed = raw
            index.append((safe_name(name), f.tell(), len(packed), len(raw),
                          zlib.crc32(raw), method))
            f.write(packed)
        index_offset = f.tell()
        for name, off, stored, size, crc, method in index:
            encoded = name.encode("utf-8")
            f.write(struct.pack("<H", len(encoded)) + encoded)
            f.write(ENTRY.pack(off, stored, size, crc, method))
        f.seek(0)
        f.write(HEADER.pack(MAGIC, 1, 0, len(index), index_offset))


def read_index(data):
    if len(data) < HEADER.size:
        raise PakError("file too short for a header")
    magic, version, flags, count, index_offset = HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise PakError(f"bad magic {magic!r}")
    if version != 1:
        raise PakError(f"unsupported version {version}")
    if not HEADER.size <= index_offset <= len(data):
        raise PakError("index offset outside the file")
    entries, pos = {}, index_offset
    for _ in range(count):
        if pos + 2 > len(data):
            raise PakError("index truncated")
        (name_len,) = struct.unpack_from("<H", data, pos)
        pos += 2
        name = safe_name(data[pos:pos + name_len].decode("utf-8"))
        pos += name_len
        if pos + ENTRY.size > len(data):
            raise PakError("index truncated")
        off, stored, size, crc, method = ENTRY.unpack_from(data, pos)
        pos += ENTRY.size
        if off + stored > index_offset:
            raise PakError(f"{name}: data runs past the index")
        entries[name] = (off, stored, size, crc, method)
    return entries


def read_entry(data, entry):
    off, stored, size, crc, method = entry
    blob = data[off:off + stored]
    if method == ZLIB:
        d = zlib.decompressobj()
        try:
            raw = d.decompress(blob, size + 1)  # never inflate past the stated size
        except zlib.error as e:
            raise PakError(f"corrupt compressed data ({e})")
        if len(raw) > size or d.unconsumed_tail:
            raise PakError("entry inflates past its stated size")
    elif method == STORED:
        raw = blob
    else:
        raise PakError(f"unknown method {method}")
    if len(raw) != size or zlib.crc32(raw) != crc:
        raise PakError("size or CRC mismatch (corrupt entry)")
    return raw


def read_pak(path):
    data = open(path, "rb").read()
    return {name: read_entry(data, e) for name, e in read_index(data).items()}
```

Three design choices are worth copying. The writer puts a placeholder header first and fills it in at the end, because it does not know the index offset until all data is written. Names are sorted, so the same input always produces the same bytes. And an entry is only stored compressed when compression actually makes it smaller: random bytes such as an already-compressed PNG would grow.

The module’s self-test writes the same files twice, compares the results, lists the index, flips one data byte and tries a hostile name:

```
Output
round trip ok: True
reproducible: True
  items.json         off=20    stored=46    size=760   zlib
  lang/en.txt        off=66    stored=22    size=22    stored
  textures/ore.png   off=88    stored=256   size=256   stored
corruption caught: corrupt compressed data (Error -3 while decompressing data: incorrect data check)
bad name refused: unsafe entry name: '../../evil.txt'
```

### 2.6 Defensive parsing

A parser for mod files reads data written by strangers. Assume every number in the file could be wrong, by accident or on purpose.

1. **Check every length and offset against the file size** before you use it. `read_index` refuses an index offset outside the file and any entry whose data would run into the index.
2. **Bound decompression.** A few kilobytes of zlib data can inflate to gigabytes (a decompression bomb). `read_entry` asks zlib for at most one byte more than the stated size, and refuses the entry if there is more to come.
3. **Verify checksums** after decompression, so corruption is reported with a clear message instead of turning into strange game behaviour.
4. **Never trust names.** An entry called `../../startup/run.bat` would escape the folder you extract into. Chapter 14 covers safe extraction in depth.
5. **Fail with a reason.** `PakError("index truncated")` is a bug report a player can paste; a Python traceback is not.
6. **Never use unsafe deserialisers on untrusted data.** Formats like Python’s `pickle` or .NET’s `BinaryFormatter` can run code while loading. Parse explicitly, field by field.

Even with all six habits, the reader above still has one bug that lets a malformed archive raise something other than `PakError`. Chapter 13’s fuzzer finds it in seconds; see whether you can spot it first.

### 2.7 Describing a format declaratively

A parser written in code serves one language. A declarative description serves everyone. Kaitai Struct describes a format in YAML and compiles it into parsers for Python, C#, Java, JavaScript, C++ and more. A description of TPAK (**not run**: the Kaitai compiler was not available):

```yaml
# not run: Kaitai Struct description of TPAK version 1
meta:
  id: tpak
  file-extension: tpak
  endian: le
seq:
  - id: magic
    contents: "TPAK"
  - id: version
    type: u2
  - id: flags
    type: u2
  - id: count
    type: u4
  - id: index_offset
    type: u8
instances:
  index:
    pos: index_offset
    type: entry
    repeat: expr
    repeat-expr: count
types:
  entry:
    seq:
      - id: name_len
        type: u2
      - id: name
        type: str
        size: name_len
        encoding: UTF-8
      - id: offset
        type: u8
      - id: stored
        type: u4
      - id: size
        type: u4
      - id: crc32
        type: u4
      - id: method
        type: u1
    instances:
      body:
        io: _root._io
        pos: offset
        size: stored
```

Publish a format description alongside your tool, under an open licence, with the game versions it was confirmed against. It lets other modders write tools in their own language and check your work.

### 2.8 Round-trip testing

The test that matters most for any reader and writer is the round trip: read a file, write it back, and confirm the result is identical, byte for byte where the format allows, or value for value where it does not. Run it on every sample file you have, including the oldest and strangest. Add a second test that writes the same data twice and compares the outputs, so your tool produces reproducible files. Reproducible output makes diffs meaningful and lets players confirm that a download matches your published checksum.

### Exercises

1. Write `extract(pak_path, out_dir)` that writes every TPAK entry to a file under `out_dir`, and refuses to write outside `out_dir` even if `safe_name` were removed.
2. Generate a WAV file with Python’s `wave` module, then parse its RIFF chunks yourself with `struct`: print each chunk’s tag and length, and decode the channels, sample rate and bits per sample from the ` fmt  ` chunk.
3. Add version 2 to TPAK: each entry’s data starts at a multiple of 16 bytes, padded with zero bytes. The reader must still read version 1 files.
4. `read_index` checks that `off + stored <= index_offset`. Describe what a hostile archive could do if that check were missing.

## Chapter 3: Building Modding Tools

Every mature modding community stands on tools somebody wrote: unpackers, editors, validators, converters, conflict checkers and build scripts. Writing them is often the most valuable contribution an advanced modder can make, because one good tool improves thousands of mods. This chapter sets out what makes a tool trustworthy, then builds `modtool`, a validator and differ for Tinkerton 2 data, and uses it to triage a game update.

### 3.1 What modders need from tools

| Kind of tool | What it does | Well-known examples |
| --- | --- | --- |
| Unpacker and repacker | Reads and writes the game’s archives | BSA/BA2 tools for Bethesda games, UnrealPak and retoc for Unreal |
| Data editor | Edits records with a view of what every mod changes | xEdit for Bethesda games |
| Validator | Checks data for type errors, bad references and impossible values | Schema checks in CI, the game’s own log warnings |
| Differ and conflict checker | Shows what changed between versions or which mods touch the same records | xEdit conflict views, Tinkerton’s conflict report |
| Converter | Turns assets into the game’s formats | Blender exporters, texture converters |
| Build and release script | Turns a source repository into a clean package | The first book’s `pack_mod.py` |
| Mod manager | Installs, orders and switches sets of mods without touching the game folder | Mod Organizer 2, Vortex, r2modman, Prism Launcher |

Before you write a tool, look for one. If one exists and is maintained, contribute to it. Write your own when nothing exists, when the existing tool cannot be extended, or when you need a small script for your own project.

### 3.2 Principles of trustworthy tools

Players and modders run your tool on files they care about. These principles keep that trust.

1. **Never change input files in place.** Read inputs, write outputs somewhere else. If a tool must edit in place, make a backup first and say so.
2. **Be deterministic.** The same input gives the same output, byte for byte where possible. Sort keys and file lists; never depend on dictionary order from older languages, file system order, time stamps or random numbers.
3. **Report precisely.** Every error names the file and the path inside it, like `recipes.wire.time: must be > 0`, so the user can fix it without guessing.
4. **Use exit codes.** Return 0 on success and non-zero on failure, so the tool works in scripts and continuous integration (Chapter 13).
5. **Start with a command line.** A command-line tool can be scripted, tested and wrapped in a graphical interface later. A graphical tool rarely becomes scriptable.
6. **Keep game files out.** A tool must never ship the game’s own files or keys. It should work on the user’s own install.
7. **Document the formats it understands** and the game versions it was tested against.

### 3.3 modtool: validating data

Data mods fail in predictable ways: a number typed as text, a negative time, a recipe that points to an item that does not exist. The game may crash, or worse, load silently and misbehave. A validator catches these at build time.

```python
"""modtool.py: a small command-line toolkit for Tinkerton 2 data.

  python3 modtool.py validate DATA.json        check types, ranges and references
  python3 modtool.py diff OLD.json NEW.json    list every added, removed and changed value
"""
import json
import sys

SCHEMA = {   # field -> (type, rule); a rule returns an error string or None
    "items": {"name": (str, None),
              "value": ((int, float), lambda v: None if v >= 0 else "must be >= 0")},
    "recipes": {"inputs": (dict, None), "output": (str, None),
                "time": ((int, float), lambda v: None if v > 0 else "must be > 0")},
}


def validate(data):
    errors = []
    for section, fields in SCHEMA.items():
        for key, entry in data.get(section, {}).items():
            for field, (kind, rule) in fields.items():
                where = f"{section}.{key}.{field}"
                if field not in entry:
                    errors.append(f"{where}: missing")
                elif not isinstance(entry[field], kind) or isinstance(entry[field], bool):
                    errors.append(f"{where}: expected {getattr(kind, '__name__', 'number')}, "
                                  f"got {type(entry[field]).__name__}")
                elif rule and (msg := rule(entry[field])):
                    errors.append(f"{where}: {msg}")
    items = data.get("items", {})
    for rid, r in data.get("recipes", {}).items():     # references must resolve
        for iid in list(r.get("inputs", {})) + [r.get("output")]:
            if iid not in items:
                errors.append(f"recipes.{rid}: unknown item '{iid}'")
    return errors


def diff(old, new, path=""):
    """Yield (kind, path, old, new) for every difference, in sorted key order."""
    for key in sorted(set(old) | set(new)):
        here = f"{path}.{key}" if path else key
        if key not in new:
            yield ("removed", here, old[key], None)
        elif key not in old:
            yield ("added", here, None, new[key])
        elif isinstance(old[key], dict) and isinstance(new[key], dict):
            yield from diff(old[key], new[key], here)
        elif old[key] != new[key]:
            yield ("changed", here, old[key], new[key])


def main(argv):
    if len(argv) == 2 and argv[0] == "validate":
        errors = validate(json.load(open(argv[1], encoding="utf-8")))
        for e in errors:
            print("ERROR", e)
        print(f"{len(errors)} error(s)")
        return 1 if errors else 0
    if len(argv) == 3 and argv[0] == "diff":
        old, new = (json.load(open(p, encoding="utf-8")) for p in argv[1:])
        for kind, path, a, b in diff(old, new):
            detail = {"added": f"= {b!r}", "removed": f"(was {a!r})",
                      "changed": f"{a!r} -> {b!r}"}[kind]
            print(f"{kind:<8} {path} {detail}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

Two details matter. Python counts `True` as an integer, so the type check rejects booleans explicitly. And reference checks run after type checks, across the whole data set: a validator that checks one record at a time cannot see that a recipe points nowhere.

Run against the merged data of a broken mod:

```
Output
ERROR items.copper_wire.value: expected number, got str
ERROR recipes.wire.time: must be > 0
ERROR recipes.gear: unknown item 'gear'
ERROR recipes.wire: unknown item 'copper_plate'
4 error(s)
```

The mod deleted the `gear` item but left a recipe that makes it, added wire made from a copper plate nobody defined, typed a value as the word “two”, and gave a recipe a negative time. All four would have reached players without the check. For larger projects, describe your schema in JSON Schema and use an existing validator library; the hand-written version here shows what such libraries do.

### 3.4 modtool: diffing data

A differ answers two questions you ask constantly: what exactly does my mod change, and what changed between two versions of the game? `diff` walks both trees in sorted order and reports every leaf that was added, removed or changed. Comparing base data with the same broken mod:

```
Output
added    items.copper_wire = {'name': 'Copper wire', 'value': 'two'}
removed  items.gear (was {'name': 'Gear', 'value': 8})
changed  items.iron_plate.value 3 -> 4
changed  recipes.iron_plate.inputs.iron_ore 1 -> 2
added    recipes.wire = {'inputs': {'copper_plate': 1}, 'output': 'copper_wire', 'time': -1}
```

Put this output in your release notes and your pull request descriptions. It is the most honest description of a data mod there is.

### 3.5 Triage after a game update

When a game updates, most of its changes do not affect your mod. The ones that do are changes to anything your mod also sets. A triage tool intersects the two:

```python
"""triage.py: which game changes touch what my mod changes?

  python3 triage.py OLD_BASE.json NEW_BASE.json MOD.json
"""
import json
import sys
from modtool import diff


def leaf_paths(data, path=""):
    for key, value in data.items():
        here = f"{path}.{key}" if path else key
        if isinstance(value, dict) and value:
            yield from leaf_paths(value, here)
        else:
            yield here


def related(a, b):
    """True if one path equals the other or contains it."""
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


old, new, mod = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:4])
touched = list(leaf_paths(mod))
hits = 0
for kind, path, a, b in diff(old, new):
    mine = [t for t in touched if related(t, path)]
    if mine:
        hits += 1
        print(f"CHECK {kind:<8} {path}  (your mod sets: {', '.join(mine)})")
print(f"{hits} game change(s) touch your mod; "
      f"{sum(1 for _ in diff(old, new)) - hits} other change(s) do not")
```

Game version 1.3 renames the gear recipe from `gear` to `iron_gear`, renames the gear item’s display name, and adds steel. The mod speeds up the gear and iron plate recipes and raises the gear’s value. The full diff between the versions has five entries:

```
Output
changed  items.gear.name 'Gear' -> 'Iron gear'
added    items.steel = {'name': 'Steel', 'value': 12}
removed  recipes.gear (was {'inputs': {'iron_plate': 2}, 'output': 'gear', 'time': 0.5})
added    recipes.iron_gear = {'inputs': {'iron_plate': 2}, 'output': 'gear', 'time': 0.5}
added    recipes.steel = {'inputs': {'iron_plate': 5}, 'output': 'steel', 'time': 16}
```

Triage narrows it to the one that matters:

```
Output
CHECK removed  recipes.gear  (your mod sets: recipes.gear.time)
1 game change(s) touch your mod; 4 other change(s) do not
```

This is exactly the kind of break that slips through manual testing. After the update, the mod’s `recipes.gear.time` would create a new recipe holding only a time, with no inputs or output, while the real recipe, now `iron_gear`, keeps its old speed. The validator from 3.3 would flag the half-built recipe as missing fields; triage tells you why it happened and where to look. Run both in your update checklist.

### 3.6 When to build an editor

A graphical editor is worth building when the data is large, interlinked or visual: dialogue trees, maps, skill trees, or thousands of records where users need to see what each mod changes. Before you start, check three things:

1. **Can an existing general tool do it?** Map editors such as Tiled, spreadsheet exports, or a JSON editor with your schema loaded cover many cases.
2. **Is the command-line core finished?** Build the editor on top of the same reader, writer, validator and differ, never beside them, so the editor cannot write files the tools would reject.
3. **Who will maintain it?** Editors take far more upkeep than scripts. A browser-based editor that reads and writes files locally (no server, no uploads) is often the easiest to keep running across operating systems.

### 3.7 Releasing a tool

Treat a tool like a mod with a wider audience. Give it a licence (MIT or Apache 2.0 are common for tools), a README with examples, a list of supported game versions and formats, a changelog, and releases built by a script with published checksums. Keep sample files that you made yourself in the repository for tests; never commit the game’s files. If the tool must ship as an executable, build it in continuous integration from tagged source so users can see exactly what went into it.

### Exercises

1. Extend `validate` so a recipe whose inputs include its own output (a recipe that consumes what it makes) is reported.
2. Teach `diff` to report likely renames: a removed key and an added key in the same section whose values are equal. Run it on the 1.2 and 1.3 data and confirm it reports `recipes.gear` renamed to `recipes.iron_gear`.
3. Add a `--json` option to `modtool diff` that prints the changes as a JSON list, so other tools can consume them.
4. A user asks you to make `modtool` fix errors automatically. Which of the four errors in 3.3 could a tool safely fix, and which must a human decide? Explain.

# Part II: Code Inside the Game

## Chapter 4: How Code Gets into a Game

A code mod is code that runs inside a program written by someone else. Something has to load it, at the right moment, with access to the game’s functions. This chapter explains how that happens for each kind of game, so that when a loader misbehaves you know which layer to look at. It explains mechanisms; it does not teach you to write injectors, because for every game where code mods are acceptable, a community loader already exists and you should use it.

### 4.1 Three routes in

| Route | How it works | Examples | Your responsibilities |
| --- | --- | --- | --- |
| Official scripting | The game embeds a scripting language and loads mod scripts through a documented API, usually sandboxed | Factorio (Lua), Garry’s Mod (Lua), Roblox (Luau), Minecraft Bedrock add-ons (JavaScript) | Stay inside the API; respect performance and determinism rules |
| Official or blessed code loaders | The game or a long-standing community project loads compiled code mods with full access | tModLoader for Terraria, Fabric and NeoForge for Minecraft Java, RimWorld’s built-in assembly loading | Compatibility with other mods; following the loader’s conventions |
| Community loaders for games without support | A loader starts before the game’s code and opens a door for mods | BepInEx and MelonLoader for Unity games, UE4SS for Unreal games, script extenders such as SKSE for Bethesda games | Single-player only unless the developer allows more; checking the game’s terms; accepting that updates break things |

The further down the table, the more power you have and the more responsibility comes with it. Always use the highest route the game offers.

### 4.2 The bootstrap problem

A loader must run before the game’s own code finishes starting, so it can load mods before the game uses the things mods want to change. Community loaders solve this in a few well-known ways:

1. **A launcher** starts the game process with extra arguments or environment that make the runtime load the mod loader first. Java games can be started with extra class path entries or an agent; Minecraft loaders install a launcher profile that starts the game through the loader’s own entry point.
2. **A library the game loads anyway.** On Windows, a program looks for some system libraries in its own folder before the system folder. Unity Doorstop, the bootstrap that BepInEx and MelonLoader use, ships a small library named like one the game loads at start-up; it starts the loader and then forwards every call to the real system library.
3. **A replacement executable or a script extender launcher**, as Bethesda script extenders use, which starts the game and loads the extender before the game’s main code runs.

All three only change how the game starts on the player’s own machine, and the player chooses to install them. That is what makes them modding tools. The same techniques used to load code into a game that is protected by anti-cheat, or into another person’s process, are not modding (Chapter 1, 1.3).

### 4.3 Managed, IL2CPP, JVM and native games

What a loader can do once it runs depends on how the game was built.

| Game built as | What the code looks like at runtime | How mods change it | Typical tools |
| --- | --- | --- | --- |
| Unity with Mono | .NET assemblies containing IL (intermediate language), compiled just in time | Load extra assemblies; patch methods by generating new IL | BepInEx 5, MelonLoader, Harmony |
| Unity with IL2CPP | IL converted to C++ and compiled to native code, plus metadata | Generate stand-in .NET assemblies from the metadata, then patch native functions through them | BepInEx 6, MelonLoader, Il2CppInterop |
| Java (Minecraft) | JVM bytecode loaded class by class | Transform classes as they load | Fabric Loader with Mixin, NeoForge |
| Unreal Engine | Native C++ with a reflection system for engine objects and Blueprints | Call and hook functions the reflection system knows about; load extra content packages | UE4SS, the engine’s own pak mounting |
| Other native C++ engines | Native code with no reflection | Hook functions at known addresses, which change with every build | Game-specific script extenders with version-matched address tables |

Two consequences follow. Managed and JVM games are much easier to mod robustly, because methods have names and types that survive most updates. Native games without reflection depend on addresses that change with every patch, which is why script extenders must be updated for each game version and why they publish address libraries that map stable IDs to the current addresses.

### 4.4 A loader in miniature

Python can show the whole sequence in forty lines. The game is a package with a `combat` module and a `main` module that knows nothing about mods. The mod declares which game module it wants and a function to run when that module loads:

```python
"""mods/sharper_swords.py: a mod that adds +3 damage once the combat module exists."""
TARGET = "game.combat"


def on_module_loaded(module):
    original = module.damage

    def damage(attack, armour):
        return original(attack, armour) + 3
    module.damage = damage
    print("sharper_swords: patched", module.__name__ + ".damage")
```

The launcher runs first, loads the mods, installs an import hook, then starts the game normally:

```python
"""launcher.py: start the game with mods, the way a loader bootstraps.

1. Run before any game code (as Doorstop or a launcher does for real games).
2. Load mod code and learn which game modules each mod wants.
3. Install an import hook so each mod runs the moment its target module loads.
4. Hand control to the game's normal entry point.
"""
import importlib.abc
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
waiting = {}                                   # module name -> [mods]


class ModHookFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name not in waiting:
            return None
        sys.meta_path.remove(self)             # find the real module normally
        try:
            spec = importlib.util.find_spec(name)
        finally:
            sys.meta_path.insert(0, self)
        loader = spec.loader
        original_exec = loader.exec_module

        def exec_module(module):
            original_exec(module)              # the game's own code runs first
            for mod in waiting.pop(name):
                mod.on_module_loaded(module)   # then each mod gets its chance
        loader.exec_module = exec_module
        return spec


for path in sorted((HERE / "mods").glob("*.py")):
    spec = importlib.util.spec_from_file_location(f"mods.{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    waiting.setdefault(mod.TARGET, []).append(mod)
    print(f"loader: {path.stem} waits for {mod.TARGET}")

sys.meta_path.insert(0, ModHookFinder())
import game.main                                # noqa: E402  the game starts here
game.main.run()
```

Started through the launcher, then directly:

```
Output
loader: sharper_swords waits for game.combat
sharper_swords: patched game.combat.damage
game: sword hits goblin for 11
---
game: sword hits goblin for 8
```

Every part has a real counterpart. Running before the game is Doorstop’s job. Loading mod code and reading what it wants is BepInEx reading plugin attributes, or Fabric reading `fabric.mod.json`. Waiting for a module to load before changing it is what Mixin does when the JVM loads a class, and what plugins do when they apply Harmony patches once the game’s assemblies are loaded. Starting the game through its normal entry point keeps the game unaware of mods.

### 4.5 Timing bugs

Many strange code-mod bugs are timing bugs.

- **Patching too late.** If the game has already copied a function reference or cached a value, patching the function afterwards changes nothing for that copy. In the Python example, a game module that ran `from game.combat import damage` before the mod loaded would keep the unpatched function. The fix is to patch earlier, or patch the code that uses the copy.
- **Patching too early.** Touching a game class before the game has initialised it can trigger its static set-up at the wrong time, with missing data. Loaders offer events such as “game data loaded” or “main menu ready” for this reason.
- **Order between mods.** Two mods that patch the same function at the same moment depend on load order. Declare order explicitly (Chapter 5, 5.2).

### 4.6 Fail safe on unknown versions

A code mod that assumes the wrong game version can corrupt saves or crash in confusing ways. Every serious code mod should check where it is before it acts:

1. Read the game’s version or build number at start-up.
2. Compare it with the versions you tested. For managed games, also check that each method you patch exists with the signature you expect.
3. If anything does not match, do not patch. Log one clear line, such as `MyMod 2.3 supports game 1.4.x; found 1.5.0. MyMod is disabled.`, and show it in the game if the loader allows.

A disabled mod with a clear message costs a player a minute. A mod that half-patches costs them a save.

### 4.7 Choosing the route for a game

| Situation | Choose |
| --- | --- |
| The game has official scripting that can do what you need | Official scripting, even if it is slower to write |
| The game has an established community loader | That loader and its usual frameworks, never a second loader |
| The game is Unity with no loader yet | BepInEx or MelonLoader, after checking the game’s terms and anti-cheat |
| The game is Unreal | Content packs first; UE4SS for logic, single-player only |
| The game uses anti-cheat or forbids code mods | Only the official tools, or no code mod at all |

### Exercises

1. Change the miniature loader so a mod can list several target modules (`TARGETS = [...]`) and receives each as it loads.
2. Add a module `game/shop.py` that does `from game.combat import damage` at import time and prints the damage. Import it from `game.main` before `combat` is used. Does the mod’s patch reach it? Explain using 4.5, then fix it without changing the game.
3. Add a version check to the loader: give the game a `VERSION` constant and each mod a `SUPPORTS` range, and skip mods that do not support the running version with a one-line message.
4. For a Unity game you own, find out whether it is built with Mono or IL2CPP by looking at its install folder. Which files told you?

## Chapter 5: Harmony in Depth

The first book introduced Harmony’s four patch types and five compatibility rules (first book, 8.5). That is enough for a small mod. Large mods, and mods that share methods with dozens of others, need to understand exactly how Harmony orders patches, what happens when a prefix skips the original, how to pass data between a prefix and a postfix, when a transpiler is justified, and how to debug patches in a player’s install. This chapter covers each, with C# listings (**not run**: no .NET runtime or game was available) and a runnable Python model of Harmony’s rules, `hooks.py`, so you can test your understanding.

Harmony comes in two flavours. **Harmony** (pardeike/Harmony) is the original, used directly by RimWorld and many other games. **HarmonyX** is a fork maintained by the BepInEx project and shipped with BepInEx. They share the API, but differ in a few rules that matter, which 5.3 covers.

### 5.1 A model you can run

`hooks.py` wraps a Python function with prefixes, postfixes and finalizers that belong to owners, sorted by priority, with a switch for the Harmony and HarmonyX rules on skipping:

```python
"""hooks.py: a runtime patcher for Python, modelled on Harmony.

Patches wrap a function on an object (a module or class). Each patch belongs
to an owner (a mod id) and may be a prefix, postfix or finalizer.

  prefix(args, state)          -> return False to skip the original
  postfix(args, result, state) -> may replace result.value
  finalizer(args, error, result) -> return an exception to raise, or None to swallow

skip_mode "harmony":  the first prefix returning False also skips later prefixes
skip_mode "harmonyx": every prefix runs; each can read state.run_original
"""
import functools

_REGISTRY = {}   # (id(target), name) -> PatchInfo


class Result:
    def __init__(self):
        self.value = None


class State:
    def __init__(self):
        self.run_original = True


class PatchInfo:
    def __init__(self, target, name):
        self.target, self.name = target, name
        self.original = getattr(target, name)
        self.prefixes, self.postfixes, self.finalizers = [], [], []
        self.skip_mode = "harmony"

    def ordered(self, patches):
        """Higher priority first; ties keep registration order (stable sort)."""
        return [p for p in sorted(patches, key=lambda p: -p["priority"])]

    def build(self, skip_mode):
        original, info = self.original, self

        @functools.wraps(original)
        def replacement(*args, **kwargs):
            call = {"args": list(args), "kwargs": kwargs}
            state, result, error = State(), Result(), None
            try:
                for p in info.ordered(info.prefixes):
                    if skip_mode == "harmony" and not state.run_original:
                        break
                    if p["fn"](call, state) is False:
                        state.run_original = False
                if state.run_original:
                    result.value = original(*call["args"], **call["kwargs"])
                for p in info.ordered(info.postfixes):
                    p["fn"](call, result, state)
            except Exception as e:           # noqa: BLE001 - finalizers decide
                error = e
            for p in info.ordered(info.finalizers):
                error = p["fn"](call, error, result)
            if error is not None:
                raise error
            return result.value

        replacement.__patch_info__ = self
        return replacement


def patch(target, name, owner, prefix=None, postfix=None, finalizer=None,
          priority=400, skip_mode="harmony"):
    key = (id(target), name)
    info = _REGISTRY.get(key) or PatchInfo(target, name)
    _REGISTRY[key] = info
    info.skip_mode = skip_mode
    for kind, fn in (("prefixes", prefix), ("postfixes", postfix),
                     ("finalizers", finalizer)):
        if fn:
            getattr(info, kind).append({"fn": fn, "owner": owner, "priority": priority})
    setattr(target, name, info.build(info.skip_mode))


def unpatch_all(owner):
    """Remove every patch an owner made; restore originals that have none left."""
    for key, info in list(_REGISTRY.items()):
        for kind in ("prefixes", "postfixes", "finalizers"):
            setattr(info, kind, [p for p in getattr(info, kind) if p["owner"] != owner])
        if not (info.prefixes or info.postfixes or info.finalizers):
            setattr(info.target, info.name, info.original)
            del _REGISTRY[key]
        else:
            setattr(info.target, info.name, info.build(info.skip_mode))


def report():
    """Who patches what: the list a support thread needs."""
    lines = []
    for info in _REGISTRY.values():
        owners = sorted({p["owner"] for k in ("prefixes", "postfixes", "finalizers")
                         for p in getattr(info, k)})
        lines.append(f"{info.target.__name__}.{info.name}: {', '.join(owners)}")
    return sorted(lines)
```

Like Harmony, the model keeps the original function, rebuilds one replacement whenever patches change, and records owners, so any mod’s patches can be removed and the original restored. Unlike Harmony, it wraps the function instead of rewriting machine code, which is enough to study the rules.

### 5.2 Order: priority, before and after

When several mods patch one method, Harmony sorts each kind of patch by **priority**, highest first, then by registration order. Named priorities are constants on the `Priority` class:

| Constant | Value |
| --- | --- |
| `Priority.First` | 800 |
| `Priority.VeryHigh` | 700 |
| `Priority.High` | 600 |
| `Priority.HigherThanNormal` | 500 |
| `Priority.Normal` (default) | 400 |
| `Priority.LowerThanNormal` | 300 |
| `Priority.Low` | 200 |
| `Priority.VeryLow` | 100 |
| `Priority.Last` | 0 |

Two attributes give finer control: `[HarmonyBefore("other.mod.id")]` and `[HarmonyAfter("other.mod.id")]` place your patch relative to a specific Harmony ID. Use them only for a known interaction you have tested, and say so in a comment; a web of before and after rules between many mods becomes impossible to reason about.

```csharp
// not run: a postfix that must see the value after another mod has changed it
[HarmonyPatch(typeof(Trader), nameof(Trader.GetPrice))]
internal static class FinalPriceDisplayPatch
{
    [HarmonyAfter("com.example.economyoverhaul")]
    [HarmonyPriority(Priority.Low)]
    private static void Postfix(ref int __result) => PriceLog.Record(__result);
}
```

### 5.3 Skipping the original: Harmony and HarmonyX differ

A prefix with a `bool` return type can return `false` to skip the original method. What happens to the other patches depends on the flavour:

|  | Harmony | HarmonyX (BepInEx) |
| --- | --- | --- |
| Original method | Skipped | Skipped |
| Prefixes after the one that returned false | Skipped, except prefixes with no side effects | Run by default |
| Postfixes and finalizers | Run | Run |
| How a prefix learns the original will be skipped | `ref bool __runOriginal` parameter | `ref bool __runOriginal` parameter |

The Harmony rule creates a trap for any mod that does something in a prefix and expects to undo or finish it in a postfix. The demo registers three mods on one method: mod B returns false at high priority (blocking experience in a tutorial), mod A doubles the argument, and mod C counts calls with a prefix and a postfix:

```python
"""Two mods patch the same game method. Run under both skip modes."""
import types
import hooks


def make_game():
    game = types.SimpleNamespace(__name__="Player", log=[])

    def gain_xp(amount):
        game.log.append(f"original gained {amount}")
        return amount
    game.gain_xp = gain_xp
    return game


for mode in ("harmony", "harmonyx"):
    game = make_game()

    # Mod A: double XP by changing the argument (does not skip)
    def double(call, state):
        call["args"][0] *= 2

    # Mod B: block XP while in a tutorial (skips the original)
    def tutorial_block(call, state):
        return False

    # Mod C: count every XP event, before and after; needs both halves to run
    counter = {"started": 0, "finished": 0}

    def count_start(call, state):
        counter["started"] += 1

    def count_end(call, result, state):
        counter["finished"] += 1
        if not state.run_original:
            result.value = 0               # report 0 gained when skipped

    hooks.patch(game, "gain_xp", "mod_b", prefix=tutorial_block, priority=600,
                skip_mode=mode)
    hooks.patch(game, "gain_xp", "mod_a", prefix=double, skip_mode=mode)
    hooks.patch(game, "gain_xp", "mod_c", prefix=count_start, postfix=count_end,
                priority=300, skip_mode=mode)
    value = game.gain_xp(10)
    print(f"[{mode}] returned {value}, log={game.log}, counter={counter}")
    print("   patches:", hooks.report())
    hooks.unpatch_all("mod_b")
    value = game.gain_xp(10)
    print(f"[{mode}] without mod_b: returned {value}, log={game.log}, counter={counter}")
    for owner in ("mod_a", "mod_c"):
        hooks.unpatch_all(owner)
    print("   patches left:", hooks.report())
```

```
Output
[harmony] returned 0, log=[], counter={'started': 0, 'finished': 1}
   patches: ['Player.gain_xp: mod_a, mod_b, mod_c']
[harmony] without mod_b: returned 20, log=['original gained 20'], counter={'started': 1, 'finished': 2}
   patches left: []
[harmonyx] returned 0, log=[], counter={'started': 1, 'finished': 1}
   patches: ['Player.gain_xp: mod_a, mod_b, mod_c']
[harmonyx] without mod_b: returned 20, log=['original gained 20'], counter={'started': 2, 'finished': 2}
   patches left: []
```

Under the Harmony rule, mod C’s postfix ran but its prefix did not, so its counters disagree. In a real mod the prefix might open a timer, take a lock or push a value on a stack that the postfix pops: half a pair is a bug. HarmonyX runs every prefix by default for exactly this reason. The defensive pattern works under both: never start something in a prefix that the postfix must finish unless you pass it through `__state` (5.5), and in the postfix check whether the prefix actually ran.

### 5.4 Injected parameters

Harmony fills a patch method’s parameters by name. The ones you will use most:

| Parameter | Meaning |
| --- | --- |
| Same name as an original parameter | That argument; add `ref` to change it (prefix) |
| `__instance` | The object the method was called on (not for static methods) |
| `__result` | The return value; `ref` lets a prefix set it when skipping, or a postfix change it |
| `__state` | A value of any type you choose, passed from your prefix to your postfix |
| `___fieldName` (three underscores) | A private field of the instance; `ref` to write it |
| `__args` | All arguments as `object[]` |
| `__originalMethod` | The `MethodBase` being patched |
| `__runOriginal` | Whether the original will run; `ref` lets a prefix change it |
| `__exception` | In a finalizer, the exception thrown, or null |

```csharp
// not run: read and write private state without reflection boilerplate
[HarmonyPatch(typeof(Turret), "Fire")]
internal static class TurretHeatPatch
{
    private static void Postfix(Turret __instance, ref float ___heat, bool __runOriginal)
    {
        if (!__runOriginal) return;          // another mod skipped Fire: nothing to cool
        ___heat = Math.Max(0f, ___heat - CoolingConfig.ExtraCooling.Value);
    }
}
```

### 5.5 Passing state from prefix to postfix

`__state` is the safe way to pair a prefix and a postfix. Each patch class gets its own state slot per call, so two mods never share it. A timing patch that logs slow calls:

```csharp
// not run: measure a method's duration with a paired prefix and postfix
[HarmonyPatch(typeof(PathFinder), nameof(PathFinder.FindPath))]
internal static class PathTimingPatch
{
    private static void Prefix(out long __state) => __state = Stopwatch.GetTimestamp();

    private static void Postfix(long __state)
    {
        double ms = (Stopwatch.GetTimestamp() - __state) * 1000.0 / Stopwatch.Frequency;
        if (ms > 5.0) Plugin.Log.LogWarning($"FindPath took {ms:F1} ms");
    }
}
```

If the prefix did not run (another prefix skipped it under the Harmony rule), the postfix receives the type’s default value, here 0, and would log a huge duration. Guard against it: `if (__state == 0) return;`.

### 5.6 Finalizers

A finalizer runs after the original and all postfixes, even if something threw. It receives the exception and returns the exception to throw, or null to swallow it. Use finalizers to contain known crashes in game code your mod triggers, never to hide your own bugs:

```csharp
// not run: stop a known vanilla crash from closing the game, and log it once
[HarmonyPatch(typeof(Inventory), nameof(Inventory.SortByValue))]
internal static class SortCrashGuard
{
    private static bool warned;

    private static Exception Finalizer(Exception __exception)
    {
        if (__exception is NullReferenceException && !warned)
        {
            warned = true;
            Plugin.Log.LogWarning("SortByValue failed on an empty slot; skipped sorting.");
            return null;                     // swallow this known case
        }
        return __exception;                  // everything else still surfaces
    }
}
```

### 5.7 Transpilers

A transpiler receives the original method’s IL instructions at patch time and returns a new list. It can change code in the middle of a method, which no prefix or postfix can reach. It is also the patch type most likely to break when the game updates, and the hardest for other mods to coexist with. Use it when the change cannot be made any other way, and write it to fail safely.

IL is a stack machine. `ldc.i4.s 100` pushes the constant 100; `call` calls a method, taking its arguments from the stack and pushing its result. Suppose a method uses a hard-coded stack size of 100 that you want players to configure:

```csharp
// not run: replace a hard-coded constant with a call to a config getter
[HarmonyPatch(typeof(ItemStack), nameof(ItemStack.CanMerge))]
internal static class StackSizeTranspiler
{
    private static IEnumerable<CodeInstruction> Transpiler(IEnumerable<CodeInstruction> instructions)
    {
        var matcher = new CodeMatcher(instructions)
            .MatchStartForward(new CodeMatch(ci => ci.LoadsConstant(100)));

        if (matcher.IsInvalid)
        {
            Plugin.Log.LogError("CanMerge: constant 100 not found; stack size patch skipped.");
            return instructions;             // leave the method untouched
        }

        matcher.SetInstruction(new CodeInstruction(OpCodes.Call,
            AccessTools.Method(typeof(StackConfig), nameof(StackConfig.GetMaxStack))));
        return matcher.InstructionEnumeration();
    }
}
```

Three habits make transpilers survivable:

1. **Match by meaning, not position.** `LoadsConstant(100)` matches whichever opcode the compiler chose (`ldc.i4.s` for small numbers, `ldc.i4` for larger ones); matching index 7 breaks on any change.
2. **Match exactly as much as you need to be sure**, such as the constant plus the field load next to it, and no more.
3. **If the match fails, return the original instructions unchanged and log why.** A transpiler that throws can take down every other patch on that method.

Before writing a transpiler, ask the other mods’ authors whether they patch the same method, and ask the developer whether the value could be made data-driven.

### 5.8 Private members and reverse patches

`AccessTools` finds members by name, including private ones, and builds fast accessors:

```csharp
// not run: fast typed access to a private field and a private method
private static readonly AccessTools.FieldRef<Colony, int> FoodStored =
    AccessTools.FieldRefAccess<Colony, int>("foodStored");

int food = FoodStored(colony);               // read
FoodStored(colony) = food + 10;              // write

MethodInfo recalc = AccessTools.Method(typeof(Colony), "RecalculateMorale");
```

A **reverse patch** copies an original method’s body into a stub of yours, so you can call the unmodified original (before any other mod’s patches) or a private method as if it were your own:

```csharp
// not run: call the original, unpatched implementation of a private method
[HarmonyPatch]
internal static class ColonyReverse
{
    [HarmonyReversePatch]
    [HarmonyPatch(typeof(Colony), "RecalculateMorale")]
    public static void RecalculateMorale(Colony instance) =>
        throw new NotImplementedException("replaced by Harmony at patch time");
}
```

Creating accessors once and storing them in static fields matters: looking members up by name on every call is slow.

### 5.9 Methods that resist patching

| Problem | Symptom | What to do |
| --- | --- | --- |
| Inlining | Your patch works when the method is called one way but not another | The runtime copied a small method’s body into its callers; patch the callers instead |
| Property | You cannot find the method to patch | A property `Health` compiles to `get_Health` and `set_Health`; use `MethodType.Getter` or `MethodType.Setter` in `[HarmonyPatch]` |
| Constructor | Same | Use `MethodType.Constructor` with the parameter types |
| Generic method | The patch applies to one instantiation, or none | Patch the specific closed generic method, and test each type you care about |
| IL2CPP game | A patch has no effect | The native code may call the function directly or inline it; patch a caller, or the callback that Il2CppInterop exposes |
| Async method or iterator | The code you want is not in the method you see | The compiler moved it into a generated state machine class; patch its `MoveNext` |

### 5.10 Debugging patches in a player’s install

Most support questions about Harmony mods reduce to “who else patches this method?” Answer it in code:

```csharp
// not run: log every method patched by any mod, with the owners of each patch
foreach (MethodBase method in Harmony.GetAllPatchedMethods())
{
    Patches info = Harmony.GetPatchInfo(method);
    Plugin.Log.LogInfo($"{method.DeclaringType?.FullName}.{method.Name}: " +
                       string.Join(", ", info.Owners));
}
```

The Python model’s `hooks.report()` is the same idea. Ship a configuration option or console command that writes this report, and ask players to attach it to bug reports. Harmony can also write a detailed log of the code it generates: set `Harmony.DEBUG = true` before patching with the original Harmony (it writes `harmony.log.txt` to the desktop), or turn up HarmonyX’s log level in BepInEx’s configuration.

### 5.11 Rules for large Harmony mods

The first book’s five rules still hold. Large mods add these:

1. **One Harmony ID per mod, and every patch in one place.** A `Patches` folder with one class per patched method makes your patch surface reviewable.
2. **Log your patch surface at start-up**, and refuse to patch when an expected method is missing (Chapter 4, 4.6).
3. **Pair prefixes and postfixes only through `__state`**, and check whether the prefix ran.
4. **Return early instead of skipping.** If you can achieve the change by adjusting arguments or the result, do that instead of returning false.
5. **Keep patches thin.** A patch should call into your own well-tested code, not contain your mod’s logic.
6. **Offer an API instead of asking others to patch you** (Chapter 8).

### Exercises

1. Extend `hooks.patch` with `before` and `after` lists of owner IDs, so a patch can be placed relative to another owner’s patch of the same kind regardless of priority. Test it with three owners.
2. Using `hooks.py`, write a finalizer that turns a `ZeroDivisionError` from a patched `average(values)` function into a return value of 0, while letting every other exception through.
3. Rewrite mod C from 5.3 so its counters stay consistent under both skip modes. Use the `state` argument as a stand-in for `__state`.
4. A player reports that your postfix on `Enemy.get_Speed` has no effect when enemies are spawned by a wave system, but works for enemies placed in the editor. Give two likely causes from 5.9 and how you would confirm each.

## Chapter 6: The JVM and Mixin

Minecraft: Java Edition is the largest code-modding ecosystem in the world, and everything in it rests on two JVM features: class loaders, which decide where classes come from, and bytecode transformation, which lets a loader change a class as it loads. This chapter builds a working plugin loader in plain Java so you can see class loading and service discovery run, then goes deep on Mixin: injection points, cancellation, the MixinExtras operations that keep mods compatible, accessors, and mappings.

### 6.1 Class loaders in one page

A JVM program does not load all its code at start-up. When code first uses a class, a **class loader** finds its bytecode, defines the class, and links it. Class loaders form a tree: each asks its parent first, so core classes always come from the JVM itself. A loader can also hold its own set of jars, which is how a game can load a plugin’s classes without mixing them into its own.

Two consequences matter to modders:

1. **Identity includes the loader.** The same class name loaded by two loaders is two different classes. A plugin and the game must share the API classes through a common parent loader, or a plugin object will not match the game’s interface.
2. **Loading is the moment of change.** A loader that can rewrite bytecode before defining a class can change any class it loads. Mixin works this way: Fabric and NeoForge run the game through a class loader that applies mixins as each game class loads.

### 6.2 A plugin loader in plain Java

This small game discovers plugins in jar files with `java.util.ServiceLoader`, gives each plugin its own class loader whose parent holds the API, checks API versions, namespaces every ID, and isolates a plugin that throws. It was compiled and run with Java 21.

The API is a separate jar that both the game and plugins compile against:

```java
package tinkerton.api;

/** Every plugin implements this. The game finds implementations with ServiceLoader. */
public interface GamePlugin {
    String id();
    String requiredApi();          // e.g. "2.1": same major, at least this minor
    void onLoad(GameApi api);
}
```

```java
package tinkerton.api;

import java.util.function.Consumer;

/** The only door plugins get into the game. */
public interface GameApi {
    String API_VERSION = "2.3";
    void registerItem(String id, String name, int value);
    void onCraft(Consumer<String> listener);
    void log(String message);
}
```

The game:

```java
package tinkerton.game;

import java.io.File;
import java.net.URL;
import java.net.URLClassLoader;
import java.util.*;
import java.util.function.Consumer;
import tinkerton.api.GameApi;
import tinkerton.api.GamePlugin;

public final class Game implements GameApi {
    private final Map<String, String> items = new TreeMap<>();
    private final List<Consumer<String>> craftListeners = new ArrayList<>();
    private String currentPlugin = "game";

    public void registerItem(String id, String name, int value) {
        String key = currentPlugin + ":" + id;              // namespace every ID
        items.put(key, name + " (" + value + ")");
    }
    public void onCraft(Consumer<String> listener) { craftListeners.add(listener); }
    public void log(String message) { System.out.println("[" + currentPlugin + "] " + message); }

    static boolean compatible(String have, String need) {
        String[] h = have.split("\\."), n = need.split("\\.");
        return h[0].equals(n[0]) && Integer.parseInt(h[1]) >= Integer.parseInt(n[1]);
    }

    void loadPlugins(File dir) throws Exception {
        File[] jars = dir.listFiles((d, name) -> name.endsWith(".jar"));
        Arrays.sort(jars);                                   // same order on every machine
        for (File jar : jars) {
            // One class loader per plugin: its classes cannot clash with another plugin's.
            URLClassLoader loader = new URLClassLoader(new URL[]{jar.toURI().toURL()},
                                                       GameApi.class.getClassLoader());
            for (GamePlugin plugin : ServiceLoader.load(GamePlugin.class, loader)) {
                if (!compatible(API_VERSION, plugin.requiredApi())) {
                    System.out.println("SKIP " + plugin.id() + ": needs API "
                            + plugin.requiredApi() + ", game has " + API_VERSION);
                    continue;
                }
                currentPlugin = plugin.id();
                try {
                    plugin.onLoad(this);
                } catch (RuntimeException e) {               // isolate a broken plugin
                    System.out.println("DISABLED " + plugin.id() + ": " + e);
                } finally {
                    currentPlugin = "game";
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        Game game = new Game();
        game.registerItem("iron_plate", "Iron plate", 3);
        game.loadPlugins(new File(args[0]));
        System.out.println("Items: " + game.items);
        for (Consumer<String> l : game.craftListeners) l.accept("game:iron_plate");
    }
}
```

A plugin is a class plus one text file, `META-INF/services/tinkerton.api.GamePlugin`, containing the class’s full name `com.example.lanterns.LanternsPlugin`. That file is how `ServiceLoader` finds implementations without scanning:

```java
package com.example.lanterns;

import tinkerton.api.GameApi;
import tinkerton.api.GamePlugin;

public final class LanternsPlugin implements GamePlugin {
    public String id() { return "lanterns"; }
    public String requiredApi() { return "2.1"; }
    public void onLoad(GameApi api) {
        api.registerItem("lantern", "Lantern", 12);
        api.onCraft(item -> api.log("saw craft of " + item));
        api.log("loaded");
    }
}
```

With that plugin and a second one that asks for API 2.5, built as `plugins/lanterns.jar` and `plugins/zz_future.jar`:

```
Output
[lanterns] loaded
SKIP future: needs API 2.5, game has 2.3
Items: {game:iron_plate=Iron plate (3), lanterns:lantern=Lantern (12)}
[game] saw craft of game:iron_plate
```

The last line shows a subtle bug that real loaders also have to solve: the craft listener belongs to `lanterns`, but it runs later, after the loader has reset `currentPlugin`, so its log line is attributed to the game. Errors from that listener would be blamed on the wrong code. Exercise 2 fixes it.

The same structure, at far larger scale, is what Fabric and NeoForge provide: a manifest instead of a services file, dependency resolution, entry points, and a transforming class loader underneath.

### 6.3 Mixin injection points

A mixin is a class annotated with `@Mixin(Target.class)` whose methods are merged into the target class when it loads. Each injector annotation says where its code goes. The `at` value names an **injection point**:

| Injection point | Where your code runs |
| --- | --- |
| `@At("HEAD")` | At the start of the method |
| `@At("RETURN")` | Before every return statement |
| `@At("TAIL")` | Before the final return only |
| `@At(value = "INVOKE", target = "...")` | Just before a call to the named method |
| `@At(value = "FIELD", target = "...")` | At a read or write of the named field |
| `@At("CONSTANT")` | At a constant (used with `@ModifyConstant`) |

`shift = At.Shift.AFTER` moves the point to just after the call or field access, and `ordinal = 1` picks the second match when there are several.

Cancelling works through the callback object. A cancellable injection at the head of a method that returns a value:

```java
// not run: Fabric, Minecraft 26.1, Mojang names; listed in lanternmod.mixins.json
@Mixin(Player.class)
public abstract class PlayerFallDamageMixin {
    @Inject(method = "causeFallDamage", at = @At("HEAD"), cancellable = true)
    private void lanternmod$softLanding(double distance, float multiplier,
                                        DamageSource source,
                                        CallbackInfoReturnable<Boolean> cir) {
        if (LanternConfig.noFallDamageWhileGliding() && ((Player) (Object) this).isFallFlying()) {
            cir.setReturnValue(false);       // skip the rest of the method
        }
    }
}
```

Cancelling from `HEAD` is the Mixin equivalent of a Harmony prefix returning false, with the same cost: every other mod’s code later in that method stops running for that call. Cancel only under a narrow condition, as here.

### 6.4 Modify instead of replace: MixinExtras

Some Mixin annotations are exclusive: only one mod can apply them to a given spot. `@Overwrite` replaces a whole method, and `@Redirect` replaces one call; if two mods redirect the same call, one of them fails. MixinExtras, a library bundled with Fabric Loader since version 0.15 and with NeoForge, adds operations that **chain** instead, so many mods can change the same spot:

| Instead of | Use | Why |
| --- | --- | --- |
| `@Redirect` on a call | `@WrapOperation` | Each mod wraps the call and calls `original.call(...)`; wrappers stack |
| `@Overwrite` or a cancel to change a result | `@ModifyReturnValue` | Each mod adjusts the value in turn |
| `@Redirect` on a condition | `@ModifyExpressionValue` | Changes the value an expression produced, chainably |
| A cancellable `HEAD` inject that only sometimes skips | `@WrapMethod` | Wraps the whole method; call the original or not, and other wrappers still run |

```java
// not run: halve the cost of anvil repairs, compatibly with other mods
@Mixin(AnvilMenu.class)
public abstract class AnvilCostMixin {
    @ModifyReturnValue(method = "getCost", at = @At("RETURN"))
    private int lanternmod$cheaperRepairs(int original) {
        return Math.max(1, original / 2);
    }
}
```

```java
// not run: wrap a call so other mods' wrappers of the same call still run
@Mixin(FurnaceBlockEntity.class)
public abstract class FurnaceFuelMixin {
    @WrapOperation(method = "serverTick",
        at = @At(value = "INVOKE",
                 target = "Lnet/minecraft/world/level/block/entity/AbstractFurnaceBlockEntity;getBurnDuration(Lnet/minecraft/world/item/ItemStack;)I"))
    private static int lanternmod$longerBurn(AbstractFurnaceBlockEntity self, ItemStack fuel,
                                             Operation<Integer> original) {
        return original.call(self, fuel) * 3 / 2;    // 50% longer, on top of other mods
    }
}
```

The `target` strings are JVM descriptors: `L` plus a class path and `;` for an object type, `I` for int, parentheses around parameter types, then the return type. IDE plugins for Mixin (such as Minecraft Development for IntelliJ) generate and check them, and they catch most typos before the game does.

### 6.5 Accessors, invokers and access wideners

To read a private field or call a private method, declare an interface mixin instead of using reflection:

```java
// not run: typed access to private members
@Mixin(FishingHook.class)
public interface FishingHookAccessor {
    @Accessor("timeUntilLured")
    int lanternmod$getTimeUntilLured();

    @Accessor("timeUntilLured")
    void lanternmod$setTimeUntilLured(int value);

    @Invoker("catchingFish")
    void lanternmod$invokeCatchingFish(BlockPos pos);
}
// use: ((FishingHookAccessor) hook).lanternmod$setTimeUntilLured(20);
```

When you need to extend a class or refer to a type that is not public, Fabric uses **access wideners** and NeoForge uses **access transformers**: small files listing members to make accessible, applied when the class loads. Keep these lists short; each entry is a dependency on an internal detail.

### 6.6 Mappings and names

For most of Minecraft’s history, Java Edition shipped obfuscated, with classes and methods renamed to short meaningless names. Modders worked through **mappings** that translate those names into readable ones: Mojang’s official mappings, Fabric’s community-made Yarn names, and Fabric’s stable numbered Intermediary names used at runtime so mods survived renames between versions.

That changed in late 2025. Mojang began shipping Java Edition unobfuscated from the first snapshots after 1.21.11, which led to the 26.x releases. Fabric retired Intermediary, stopped developing Yarn for new versions, and now recommends Mojang’s official names for all new mods; its build tool, Loom, can migrate a Yarn-based project automatically. In practice:

- **For 26.x and later,** write against Mojang’s names. A name in your mixin is the name in the game.
- **For 1.21.11 and earlier,** you still need the mapping set your toolchain uses, and you must keep using it consistently within a project.
- **When you port across that boundary,** budget time for renames even where the code did not change.

The lesson carries over to any game with obfuscated or unstable names: never hard-code a name from a decompiler without knowing which naming scheme it comes from and whether it will survive the next version.

### 6.7 Mixin compatibility checklist

1. Prefix every injected member with your mod ID and a `$`, so two mods’ handlers never collide.
2. Prefer loader events and APIs (Fabric API, NeoForge events) over mixins; prefer MixinExtras chaining operations over `@Redirect` and `@Overwrite`.
3. Target the narrowest method and injection point; use `ordinal` and `shift` deliberately and comment why.
4. Mark mixins that only matter on one side (client or server) in the mixin configuration, so a dedicated server never tries to load client classes.
5. Set `"required": true` in your mixin configuration only for mixins your mod cannot work without, so a failed optional mixin produces a warning rather than a crash.
6. Test with the most popular mods that touch the same classes, and list known incompatibilities on your mod page.

### Exercises

1. Add a third plugin to the Java example whose `onLoad` throws an exception. Confirm the game disables it and keeps loading the others.
2. Fix the attribution bug in 6.2: make `onCraft` remember which plugin registered each listener, set `currentPlugin` while the listener runs, and catch its exceptions with the right plugin name.
3. Two mods each use `@Redirect` on the same call inside `serverTick`. Describe what happens when both are installed, then rewrite one of them with `@WrapOperation` and explain why the conflict disappears.
4. Translate the anvil example’s intent into a Harmony postfix on a hypothetical C# `AnvilMenu.GetCost()` method. Which Harmony feature corresponds to `@ModifyReturnValue`?

## Chapter 7: Unity and Unreal Games Without Official Tools

Most commercial games are built on Unity or Unreal Engine, and most of them ship without modding support. Communities still mod many of them, for single-player play, through BepInEx, MelonLoader and UE4SS. This chapter covers how to work in these games professionally: what to check before you start, how plugins live inside the engine’s object model, how to add new content, and what breaks when the game updates. All listings here are **not run**, because they need a specific game.

### 7.1 Before you start

Games without official tools are where the rules from Chapter 1 matter most. Before writing anything, check:

1. **The terms.** Some publishers welcome mods, some tolerate them, some forbid them. Read the licence and any official statement.
2. **Anti-cheat.** If the game uses an anti-cheat system, even in single-player modes, do not load code into it. Some developers provide an offline mode without anti-cheat for exactly this purpose; use it only if they offer it.
3. **Multiplayer.** Keep mods out of online play unless the developer allows them there. A good mod detects an online session and disables itself.
4. **The existing community.** If a loader and framework are already established for the game, use them, and read their rules about which mods they host.

### 7.2 Living inside Unity

A Unity game is a tree of **GameObjects** in **scenes**, each carrying **components** (classes derived from `MonoBehaviour`) whose methods Unity calls every frame: `Awake`, `Start`, `Update`, `LateUpdate`, `OnDestroy`. A plugin fits into this model best by owning a component of its own, rather than doing everything from patches.

A BepInEx 5 plugin (Mono games) that keeps a per-frame component alive across scene loads and reacts when a scene finishes loading:

```csharp
// not run: BepInEx 5 plugin for a Mono Unity game
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using UnityEngine;
using UnityEngine.SceneManagement;

[BepInPlugin("com.example.photomode", "Photo Mode", "1.4.0")]
public class PhotoModePlugin : BaseUnityPlugin
{
    internal static ManualLogSource Log;
    internal static ConfigEntry<KeyboardShortcut> ToggleKey;

    private void Awake()
    {
        Log = Logger;
        ToggleKey = Config.Bind("Controls", "Toggle", new KeyboardShortcut(KeyCode.F8),
                                "Opens and closes photo mode");
        SceneManager.sceneLoaded += OnSceneLoaded;
        Log.LogInfo("Photo Mode loaded");
    }

    private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
    {
        // Find game objects after the scene exists, not in Awake.
        var camera = Camera.main;
        Log.LogInfo($"Scene {scene.name}: main camera {(camera ? camera.name : "missing")}");
    }

    private void Update()
    {
        if (ToggleKey.Value.IsDown()) PhotoMode.Toggle();
    }

    private void OnDestroy() => SceneManager.sceneLoaded -= OnSceneLoaded;
}
```

Three habits keep Unity plugins healthy:

- **Find objects when they exist.** Scene objects do not exist during `Awake`. Use scene events, or look them up lazily and cache the result, checking it is still alive (Unity destroyed objects compare equal to null).
- **Do little per frame.** `Update` runs 60 or more times a second. Searching the scene with `FindObjectsOfType` every frame is a classic cause of modded stutter (Chapter 12).
- **Unsubscribe what you subscribe.** Every event handler you add should be removed when your object is destroyed, or old objects keep running after a scene change.

### 7.3 IL2CPP games

In an IL2CPP build there are no game assemblies to load. BepInEx 6 and MelonLoader generate stand-in assemblies from the game’s metadata (through Il2CppInterop), so you can compile against the game’s types, and they bridge calls between your managed code and the native game. Differences you will notice:

| Topic | Mono game | IL2CPP game |
| --- | --- | --- |
| Plugin base class (BepInEx) | `BaseUnityPlugin`, itself a `MonoBehaviour` | `BasePlugin`, not a `MonoBehaviour`; add components through `AddComponent<T>()` |
| Your own `MonoBehaviour` types | Work directly | Must be registered with the native runtime (BepInEx’s `AddComponent` and Il2CppInterop’s `ClassInjector` do this) |
| Game collections and strings | Normal .NET types | Il2Cpp wrapper types; convert when you pass them across |
| Methods available | Everything in the assemblies | Only what the build kept; unused code may have been stripped |
| Patching | Harmony on IL | HarmonyX through native detours; inlined methods cannot be reached |

```csharp
// not run: BepInEx 6 plugin for an IL2CPP Unity game
using BepInEx;
using BepInEx.Unity.IL2CPP;
using UnityEngine;

[BepInPlugin("com.example.photomode", "Photo Mode", "1.4.0")]
public class PhotoModePlugin : BasePlugin
{
    public override void Load()
    {
        Log.LogInfo("Photo Mode loaded");
        AddComponent<PhotoModeBehaviour>();      // registers the type with IL2CPP, then adds it
    }
}

public class PhotoModeBehaviour : MonoBehaviour
{
    private void Update()
    {
        if (Input.GetKeyDown(KeyCode.F8)) PhotoMode.Toggle();
    }
}
```

### 7.4 New content in Unity: asset bundles

To add new models, textures, sounds or prefabs, build them into a Unity **asset bundle** with the same major Unity version the game uses (the version is usually readable from the game’s data files or its log), then load the bundle from your plugin:

```csharp
// not run: load a prefab from an asset bundle shipped beside the plugin
string path = Path.Combine(Path.GetDirectoryName(Info.Location), "lanterns.bundle");
AssetBundle bundle = AssetBundle.LoadFromFile(path);
if (bundle == null) { Log.LogError("lanterns.bundle failed to load"); return; }
GameObject lanternPrefab = bundle.LoadAsset<GameObject>("Lantern");
```

Materials in your bundle must use shaders the game includes, or they render pink. Many modding communities publish a small Unity project for their game with the right version and shader stand-ins already set up; start from it if one exists. Ship only assets you made or have permission to use.

### 7.5 Unreal Engine: content mods and logic mods

Unreal mods come in two layers.

**Content mods** replace or add assets by mounting extra packages. Unreal loads packaged content from `.pak` files, and in Unreal Engine 5 games usually from IoStore containers (a `.pak`, `.utoc` and `.ucas` file together). Mounted packages with higher priority win when they contain the same asset path, and many games give priority to files whose names end in `_P` placed in a `~mods` folder under `Content/Paks`. Your assets must be cooked with the same engine version as the game, and paths must match the game’s own asset paths exactly to replace them. Community tools exist to inspect and package these files; use them to study the paths you need, and package only your own assets.

**Logic mods** change behaviour. UE4SS injects a Lua runtime and an API built on Unreal’s reflection system, which knows every class, property and function that the engine and Blueprints expose. A UE4SS mod lives in `Mods/<ModName>/Scripts/main.lua` and is switched on in the `mods.txt` list (or with an `enabled.txt` file in its folder):

```lua
-- not run: UE4SS Lua mod; Mods/LongerDays/Scripts/main.lua
local config = { dayLengthMultiplier = 2.0 }

-- Run after the game calls a Blueprint or native function the reflection system knows.
RegisterHook("/Script/Engine.PlayerController:ClientRestart", function(context)
    local controller = context:get()
    print(string.format("[LongerDays] player restarted: %s\n", controller:GetFullName()))
end)

-- React whenever an object of a class is created.
NotifyOnNewObject("/Script/MyGame.DayNightCycle", function(cycle)
    ExecuteInGameThread(function()
        cycle.DayLengthSeconds = cycle.DayLengthSeconds * config.dayLengthMultiplier
    end)
end)

RegisterKeyBind(Key.F7, function()
    local cycle = FindFirstOf("DayNightCycle")
    if cycle:IsValid() then
        print(string.format("[LongerDays] day length is %.0f s\n", cycle.DayLengthSeconds))
    end
end)
```

The class names and properties (`DayNightCycle`, `DayLengthSeconds`) are placeholders: UE4SS can dump the game’s reflection data (its “object dump” and generated header features) so you find the real names. Always check `IsValid()` before using an object you looked up, because Unreal objects can be destroyed at any time, and change game objects on the game thread.

UE4SS also loads Blueprint-based mods (its “logic mods” folder), which lets artists and designers build mod behaviour in the Unreal editor against a project that mirrors the game’s classes.

### 7.6 When the game updates

Games without official tools change underneath you. Plan for it:

| What changed | Unity effect | Unreal effect | What to do |
| --- | --- | --- | --- |
| Game code updated | Harmony targets moved or renamed; IL2CPP stand-ins must be regenerated | Hooked functions renamed; properties moved | Version check at start-up (Chapter 4, 4.6); keep a list of every name you depend on |
| Engine version updated | Asset bundles may stop loading; loader may need an update | Paks must be re-cooked with the new engine | Wait for the loader update; rebuild content |
| Assets reorganised | Prefab or scene names differ | Asset paths differ, so replacements silently stop applying | Run your triage tool (Chapter 3) against a list of paths and names |

Keep the list of game names your mod depends on in a single file and check them all at start-up. When a check fails, disable that feature and say which name is missing. That one file turns “the mod broke” into “the game renamed `DayNightCycle` to `WorldClock`”.

### Exercises

1. Write a short checklist, in your own words, that you would run before starting a mod for an Unreal game you have never modded.
2. The Unity plugin in 7.2 looks up `Camera.main` once in `OnSceneLoaded`. Describe a situation where the cached camera becomes invalid during a scene, and change the design so photo mode always uses a live camera.
3. Write a UE4SS Lua function `safe_find(className)` that returns the first valid object of a class or nil, and logs a single warning the first time a class is not found.
4. A player reports that your Unreal content mod stopped working after a game patch, with no errors. List three causes from 7.5 and 7.6, in the order you would check them.

# Part III: Systems

## Chapter 8: Designing Mod APIs and Frameworks

The most successful mods are platforms: other mods build on them. A framework mod that hundreds of others depend on carries the same duty as a game engine: if you break it, you break everything on top. This chapter shows how to design the three main kinds of extension point (events, services and data registries), how to version them so dependants survive your updates, and how to deprecate safely. The running code is `modapi.py`, a small framework you can run and extend.

### 8.1 When a mod becomes a platform

You are designing an API the moment another mod uses your code. If you do not design it, other modders will patch your internals with Harmony or Mixin, and every refactor you make will break them. A deliberate API gives them something stable and gives you freedom inside.

There are four ways to let other mods extend yours:

| Extension point | How others use it | Good for | Examples |
| --- | --- | --- | --- |
| Data registry | Add entries to your tables (items, recipes, quests) | Content | RimWorld defs, Factorio prototypes, Content Patcher packs |
| Events | React to things your mod does, or change them | Behaviour hooks | Fabric API events, the NeoForge event bus |
| Services | Call functions you provide | Queries and actions | SMAPI mod-provided APIs, Factorio remote interfaces |
| Patching your code | Change your internals | Nothing; it is what happens when the others are missing |  |

### 8.2 Decide what is public

Everything other mods can reach is your API, whether you meant it or not. Draw the line explicitly:

1. **Put the public surface in one place**: one module, one namespace or one interface. Everything else is internal and named as such.
2. **Expose verbs and nouns, not machinery.** `price(item)` and a `price_query` event are an API. Your price cache is not.
3. **Namespace every ID** with your mod ID, and require other mods to namespace theirs.
4. **Return copies or read-only views** of your data, so other mods cannot change your state behind your back.
5. **Write the contract down**: what each function returns, what each event guarantees, and what may change between versions.

### 8.3 Events

An event bus lets other mods run code when something happens and, for some events, change the outcome. Design questions, with the answers `modapi.py` uses:

- **Order.** Handlers run by priority, highest first, then registration order. Publish what priorities mean (for example, “use negative priorities to see other mods’ final values”).
- **Cancellation.** An event may be cancellable. Handlers after a cancellation are skipped unless they ask to receive cancelled events, which logging and auditing mods need. NeoForge and Bukkit offer the same choice.
- **Errors.** One broken handler must not stop the others, and the log must name the mod responsible.
- **Mutability.** Say which fields of the event handlers may change. Here only `price` is meant to change.

```python
"""modapi.py: the pieces of a mod API that other mods build on.

EventBus        named events, priorities, cancellation, error isolation
ServiceRegistry versioned services: providers publish, consumers ask for a range
deprecated()    a decorator that warns once per caller mod, naming the replacement
"""
import functools
import warnings


def parse(v):
    return tuple(int(p) for p in v.split("."))


def compatible(have, want):
    """Same major version, and at least the wanted minor.patch (semver caret)."""
    h, w = parse(have), parse(want)
    return h[0] == w[0] and h >= w


class Event:
    def __init__(self, name, **data):
        self.name, self.data, self.cancelled = name, data, False

    def cancel(self):
        self.cancelled = True


class EventBus:
    def __init__(self, log=print):
        self.handlers, self.log = {}, log

    def on(self, name, handler, owner, priority=0, receive_cancelled=False):
        self.handlers.setdefault(name, []).append(
            (priority, len(self.handlers.get(name, [])), owner, handler, receive_cancelled))
        self.handlers[name].sort(key=lambda h: (-h[0], h[1]))

    def fire(self, name, **data):
        event = Event(name, **data)
        for priority, _, owner, handler, receive_cancelled in self.handlers.get(name, []):
            if event.cancelled and not receive_cancelled:
                continue
            try:
                handler(event)
            except Exception as e:  # noqa: BLE001 - one broken mod must not stop the rest
                self.log(f"ERROR in {owner} handling {name}: {e!r}")
        return event


class ServiceRegistry:
    def __init__(self):
        self.services = {}        # name -> list of (version, owner, impl)

    def provide(self, name, version, owner, impl):
        self.services.setdefault(name, []).append((version, owner, impl))

    def get(self, name, want):
        """Newest compatible provider, or a clear error that lists what exists."""
        offers = sorted(self.services.get(name, []), key=lambda s: parse(s[0]), reverse=True)
        for version, owner, impl in offers:
            if compatible(version, want):
                return impl
        found = ", ".join(f"{v} from {o}" for v, o, _ in offers) or "none"
        raise LookupError(f"service {name} ^{want} not available (found: {found})")


def deprecated(replacement, removal):
    """Warn once per call site, naming the replacement and the removal version."""
    def wrap(fn):
        seen = set()

        @functools.wraps(fn)
        def inner(*args, **kwargs):
            import inspect
            caller = inspect.stack()[1]
            key = (caller.filename, caller.lineno)
            if key not in seen:
                seen.add(key)
                warnings.warn(f"{fn.__qualname__} is deprecated and will be removed in "
                              f"{removal}; use {replacement} instead "
                              f"(called from {caller.filename.rsplit('/', 1)[-1]}:{caller.lineno})",
                              DeprecationWarning, stacklevel=2)
            return fn(*args, **kwargs)
        return inner
    return wrap
```

### 8.4 Services and semantic versioning

A service is an object your mod publishes for others to call. The consumer asks for a version range, not an exact version, so it keeps working through your compatible updates. That only works if your version numbers mean something. **Semantic versioning** gives them a meaning:

| Change | Version part | Example |
| --- | --- | --- |
| You removed or changed something dependants use | Major | 2.4.1 to 3.0.0 |
| You added something, and nothing old changed | Minor | 2.4.1 to 2.5.0 |
| You fixed a bug without changing the API | Patch | 2.4.1 to 2.4.2 |

A consumer that asks for `^2.1.0` accepts any 2.x at or above 2.1.0, because every such version promises to contain everything 2.1.0 had. It refuses 3.0.0, because a major version may have removed something it needs.

### 8.5 Deprecation

You cannot remove a function in a minor version, but you can announce its removal. A good deprecation warning tells the dependant author exactly three things: what is going away, when, and what to use instead. It should appear once per call site, not once per call, or it floods the log.

The demo puts all of this together. The framework mod `coinage` publishes economy version 2.4.1, with a `price_query` event and an old `get_price` name from 1.x kept as a deprecated alias. Three mods hook the event: one adds 50% inflation, one gives a 10% guild discount at low priority so it applies last, and one has a bug:

```python
"""Three mods use the economy framework's API; one of them is broken."""
import warnings
from modapi import EventBus, ServiceRegistry, deprecated

warnings.simplefilter("always")
warnings.showwarning = lambda msg, *a, **k: print("WARN", msg)
bus, services = EventBus(), ServiceRegistry()


class EconomyV2:                                     # the framework mod "coinage"
    def __init__(self):
        self.prices = {"iron_plate": 3}

    def price(self, item):
        event = bus.fire("price_query", item=item, price=self.prices[item])
        return event.data["price"]

    @deprecated(replacement="price(item)", removal="3.0.0")
    def get_price(self, item):                       # the old 1.x name, kept for now
        return self.price(item)


services.provide("economy", "2.4.1", "coinage", EconomyV2())

# mod "guild_discounts": 10% off, runs late so it sees other mods' changes
bus.on("price_query", lambda e: e.data.update(price=round(e.data["price"] * 0.9, 2)),
       owner="guild_discounts", priority=-10)
# mod "inflation": +50%, normal priority
bus.on("price_query", lambda e: e.data.update(price=e.data["price"] * 1.5),
       owner="inflation")
# mod "broken_tax": a bug raises an exception
bus.on("price_query", lambda e: e.data["price"] / 0, owner="broken_tax", priority=5)

economy = services.get("economy", "2.1.0")
print("price:", economy.price("iron_plate"))
for _ in range(3):                                   # one call site, called three times
    print("old API:", economy.get_price("iron_plate"))
try:
    services.get("economy", "3.0.0")
except LookupError as e:
    print("LookupError:", e)

# cancellation: a tutorial mod freezes prices; low-priority mods do not run
bus.on("price_query", lambda e: e.cancel(), owner="tutorial", priority=100)
bus.on("price_query", lambda e: print("  audit saw a cancelled query for", e.data["item"]),
       owner="audit_log", priority=-100, receive_cancelled=True)
print("frozen price:", economy.price("iron_plate"))
```

```
Output
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
price: 4.05
WARN EconomyV2.get_price is deprecated and will be removed in 3.0.0; use price(item) instead (called from demo.py:37)
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
old API: 4.05
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
old API: 4.05
ERROR in broken_tax handling price_query: ZeroDivisionError('division by zero')
old API: 4.05
LookupError: service economy ^3.0.0 not available (found: 2.4.1 from coinage)
  audit saw a cancelled query for iron_plate
frozen price: 3
```

Read the output against the design. The price is 3 × 1.5 = 4.5, then 10% off, 4.05, because priorities fixed the order regardless of which mod loaded first. The broken mod is named in every error and the others still run. The deprecation warning appears once for the call site even though it ran three times. A request for version 3 fails with a message that says what does exist. When the tutorial cancels the query, only the audit handler, which asked for cancelled events, still runs.

### 8.6 Prefer data to code

Wherever other mods only need to add content, let them do it with data. A registry that accepts entries like `{"id": "lanterns:brass_lantern", "price": 12}` is easier to validate (Chapter 3), merge, diff, translate and keep compatible than any code API. RimWorld’s defs, Factorio’s prototypes and Content Patcher’s packs show how far data can go. Keep code APIs for behaviour that data cannot describe.

### 8.7 How the big frameworks do it

| Framework | Events | Services | Notes worth copying |
| --- | --- | --- | --- |
| Fabric API | Typed `Event<T>` objects holding callback interfaces, registered with `register` | Plain Java classes in API modules | Small, separately versioned modules; events are fields, so they are discoverable in an IDE |
| NeoForge | An event bus with priorities and cancellable events | Capabilities and registries | Handlers can choose to receive cancelled events |
| SMAPI (Stardew Valley) | C# events on `helper.Events` | A mod returns an API object from `GetApi()`; others fetch it with `helper.ModRegistry.GetApi<T>("author.ModId")` | Consumers declare only the interface members they use, so unrelated additions never break them |
| Factorio | `script.on_event` for game events; mods can raise custom events | `remote.add_interface` and `remote.call` | Each mod runs in its own Lua state, so interfaces are the only door |

SMAPI’s approach to interfaces deserves special mention: because a consumer describes only the methods it calls, the provider can add methods freely without breaking anyone, which is exactly the minor-version promise.

### 8.8 Keeping the promise

1. **Publish an API document and an example mod** that uses every extension point. The example doubles as a test.
2. **Write contract tests**: a test suite that exercises the public API as a dependant would. If a change breaks a contract test, it is a major version.
3. **Keep a changelog section for the API** separate from gameplay changes.
4. **Deprecate for at least one minor version** before removing anything, and keep a migration note for each removal.
5. **Ask your dependants.** Before a major version, contact the authors of the most-used dependent mods and give them time.

### Exercises

1. Add a circuit breaker to `EventBus`: after a handler raises three exceptions, disable it, log one line saying so, and stop calling it.
2. Add `ServiceRegistry.get_optional(name, want)` that returns `None` instead of raising when nothing compatible exists, and use it to write a mod that works with or without the economy framework.
3. The economy framework wants to change `price(item)` to `price(item, buyer)`. Plan the change so no existing dependant breaks in 2.x, and state what happens in 3.0.
4. For each of these changes to the economy API, give the new version number starting from 2.4.1: (a) fix a rounding bug; (b) add a `sell_price` function; (c) rename the `price_query` event; (d) add an optional `quantity` field to the event.

## Chapter 9: Lua Mod Platforms in Depth

The first book built a Factorio mod and a Lua sandbox (first book, Chapters 7 and 10). This chapter goes underneath: how a Lua mod platform keeps mod state across saves, why some code may run on load and some may not, how mods talk to each other when each lives in its own Lua state, and how to spread heavy work over many ticks. The examples run against `harness.py`, a small stand-in for a Factorio-style control stage written with lupa, so every behaviour shown was observed, not assumed. The rules come from Factorio, whose design many Lua platforms share; check your own game's documentation for its exact rules.

### 9.1 The lifecycle of a mod script

A Lua mod's control script is not run once and kept. It runs again every time a save is loaded, on every machine in a multiplayer game. Three moments matter:

| Moment | Factorio handler | What you may do |
| --- | --- | --- |
| A new game starts, or the mod is added to an existing save | `script.on_init` | Create your saved state in `storage` |
| A save is loaded | `script.on_load` | Re-register handlers that depend on saved state; restore metatables; never write `storage` |
| The game, the mod, or other mods changed version | `script.on_configuration_changed` | Migrate your saved state (Chapter 11) |

Only the `storage` table survives a save. In Factorio 2.0 it replaced the older `global` table, but the rule is the same: anything kept in a local variable or an upvalue is gone after a load, and does not exist at all on a player who joined a multiplayer game after it was set.

### 9.2 A harness to experiment with

The harness gives each mod its own Lua 5.4 state, the `script` and `remote` objects, a `storage` table that is serialised on save and restored on load, and a tick loop. It also enforces the most important on-load rule by comparing `storage` before and after `on_load`:

```python
"""harness.py: a tiny stand-in for a Factorio-style control stage (pip install lupa).

Each mod gets its own Lua state, as in Factorio. The harness provides:
  script.on_init / on_load / on_event / on_nth_tick, remote.add_interface / call,
  a per-mod `storage` table that is saved and restored, and game.tick.
Saving serialises `storage` only; everything else in a mod's Lua state is lost on load.
"""
import json
from lupa import lua54

SERIALIZE = r"""
local function ser(v)
  local t = type(v)
  if t == "table" then
    local keys = {}
    for k in pairs(v) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
    local parts = {}
    for _, k in ipairs(keys) do
      local key = type(k) == "number" and ("[" .. k .. "]") or string.format("[%q]", k)
      parts[#parts + 1] = key .. "=" .. ser(v[k])
    end
    return "{" .. table.concat(parts, ",") .. "}"
  elseif t == "string" then return string.format("%q", v)
  elseif t == "number" or t == "boolean" then return tostring(v)
  else error("storage cannot hold a " .. t) end
end
return ser
"""


class Mod:
    def __init__(self, world, name, source):
        self.world, self.name = world, name
        self.lua = lua54.LuaRuntime(unpack_returned_tuples=True, register_eval=False)
        self.handlers = {"init": None, "load": None, "events": {}, "nth": {}}
        g = self.lua.globals()
        g.script = self.lua.table_from({
            "on_init": lambda f: self.handlers.__setitem__("init", f),
            "on_load": lambda f: self.handlers.__setitem__("load", f),
            "on_event": lambda ev, f: self.handlers["events"].__setitem__(ev, f),
            "on_nth_tick": lambda n, f: self.handlers["nth"].__setitem__(n, f),
        })
        g.remote = self.lua.table_from({
            "add_interface": lambda iname, funcs: world.interfaces.__setitem__(iname, funcs),
            "call": lambda iname, fname, *args: world.interfaces[iname][fname](*args),
        })
        g.game = self.lua.table_from({"tick": 0, "print": lambda s: print(f"[{name}] {s}")})
        self.ser = self.lua.execute(SERIALIZE)
        self.source = source

    def boot(self, saved=None):
        g = self.lua.globals()
        if saved is None:
            g.storage = self.lua.table()
            self.lua.execute(self.source)
            if self.handlers["init"]:
                self.handlers["init"]()
        else:
            g.storage = self.lua.execute("return " + saved)
            self.lua.execute(self.source)
            before = self.ser(g.storage)
            if self.handlers["load"]:
                self.handlers["load"]()
            if self.ser(g.storage) != before:
                raise RuntimeError(f"{self.name}: on_load changed storage (desync risk)")

    def save(self):
        return self.ser(self.lua.globals().storage)


class World:
    def __init__(self, mods):
        self.interfaces, self.tick = {}, 0
        self.mod_sources = mods
        self.mods = [Mod(self, n, s) for n, s in mods]
        for m in self.mods:
            m.boot()

    def run(self, ticks):
        for _ in range(ticks):
            self.tick += 1
            for m in self.mods:
                m.lua.globals().game.tick = self.tick
                if "on_tick" in m.handlers["events"]:
                    m.handlers["events"]["on_tick"](self.lua_event(m))
                for n, f in list(m.handlers["nth"].items()):
                    if self.tick % n == 0:
                        f(self.lua_event(m))

    def lua_event(self, m):
        return m.lua.table_from({"tick": self.tick})

    def save(self):
        return json.dumps({"tick": self.tick, "mods": {m.name: m.save() for m in self.mods}})

    @classmethod
    def load(cls, blob, mods):
        data = json.loads(blob)
        world = cls.__new__(cls)
        world.interfaces, world.tick, world.mod_sources = {}, data["tick"], mods
        world.mods = [Mod(world, n, s) for n, s in mods]
        for m in world.mods:
            m.boot(data["mods"][m.name])
        return world
```

The serialiser sorts keys before writing. That is not cosmetic: Lua's `pairs` visits keys in an order that can differ between runs, and two machines that serialise the same table in different orders produce different bytes. Determinism starts here (Chapter 10).

### 9.3 State that does not survive

Two mods run in the demo. `tally` counts one craft every 60 ticks, in `storage`, and also keeps a running total in a local variable, a common mistake. `inspect` works through a queue of ten machines, three every ten ticks, and asks `tally` for its numbers through a remote interface:

```python
"""Save/load behaviour, remote interfaces and spreading work over ticks."""
from harness import World

# Mod 1: counts crafted items, but keeps a running total in a local (a bug).
TALLY = r'''
local session_total = 0                     -- BUG: not in storage, lost on load
script.on_init(function() storage.crafted = 0 end)
script.on_nth_tick(60, function(e)
  storage.crafted = storage.crafted + 1
  session_total = session_total + 1
end)
remote.add_interface("tally", {
  report = function() return storage.crafted, session_total end
})
'''

# Mod 2: an inspector that works through a long queue, 3 entries every 10 ticks,
# and asks mod 1 for numbers through its remote interface.
INSPECT = r'''
script.on_init(function()
  storage.queue = {}
  for i = 1, 10 do storage.queue[i] = "machine_" .. i end
  storage.next = 1
  storage.done = 0
end)
script.on_nth_tick(10, function(e)
  local last = math.min(storage.next + 2, #storage.queue)
  for i = storage.next, last do storage.done = storage.done + 1 end
  storage.next = last + 1
  if storage.next > #storage.queue then storage.next = 1 end
end)
remote.add_interface("inspect", {
  status = function()
    local saved, session = remote.call("tally", "report")
    return string.format("inspected=%d tally saved=%d session=%d",
                         storage.done, saved, session)
  end
})
'''

MODS = [("tally", TALLY), ("inspect", INSPECT)]
world = World(MODS)
world.run(300)
print("tick", world.tick, world.interfaces["inspect"]["status"]())
blob = world.save()
print("save:", blob)
world = World.load(blob, MODS)
world.run(120)
print("tick", world.tick, world.interfaces["inspect"]["status"]())

# A mod that writes storage in on_load is refused.
BAD = r'''
script.on_init(function() storage.loads = 0 end)
script.on_load(function() storage.loads = storage.loads + 1 end)
'''
w = World([("bad", BAD)])
try:
    World.load(w.save(), [("bad", BAD)])
except RuntimeError as e:
    print("refused:", e)
```

```
Output
tick 300 inspected=76 tally saved=5 session=5
save: {"tick": 300, "mods": {"tally": "{[\"crafted\"]=5}", "inspect": "{[\"done\"]=76,[\"next\"]=7,[\"queue\"]={[1]=\"machine_1\",[10]=\"machine_10\",[2]=\"machine_2\",[3]=\"machine_3\",[4]=\"machine_4\",[5]=\"machine_5\",[6]=\"machine_6\",[7]=\"machine_7\",[8]=\"machine_8\",[9]=\"machine_9\"}}"}}
tick 420 inspected=106 tally saved=7 session=2
refused: bad: on_load changed storage (desync risk)
```

Before the save, the saved count and the session count agree at 5. After loading, the saved count carries on to 7, but the session count restarted at 0 and reached only 2. In single-player this is a wrong number in a GUI. In multiplayer it is a desync: a player who joined after tick 300 has `session_total` 0 while the host has 5, and if any game decision depends on it, their simulations diverge. The rule is simple: game state goes in `storage`, always.

The last line shows the other half of the rule. `on_load` runs on each machine as it loads, so if it writes `storage`, machines that loaded at different times hold different state. Factorio refuses such a mod with an error, and the harness does the same.

### 9.4 What on\_load is for

If `on_load` may not write state, what is it for? Two jobs:

1. **Re-registering conditional handlers.** If your mod only listens to `on_tick` while some work is queued, the registration itself is not saved. On load, look at `storage` and register again if needed. Registering in `on_load` must give the same result as the save had, or Factorio reports a mismatch.
2. **Restoring metatables.** `storage` cannot save functions or metatables, so objects with methods come back as plain tables. Factorio's `script.register_metatable(name, mt)` records a metatable by name so the game reattaches it on load; otherwise reattach it yourself in `on_load` without changing any data.

Caching derived data in locals (for example, an index built from `storage`) is fine as long as the cache can always be rebuilt from `storage` and never decides anything that `storage` does not.

### 9.5 Mods talking to mods

Each Factorio mod has its own Lua state, so one mod cannot read another's variables. They communicate in three ways:

| Channel | Use for | Note |
| --- | --- | --- |
| Remote interfaces | Synchronous calls with results: queries and commands | `remote.call("tally", "report")` returns values, as in the demo; only plain data crosses, not functions |
| Custom events | Telling any interested mod that something happened | Generate an event ID with `script.generate_event_name()`, publish it through a remote interface, raise it with `script.raise_event` |
| Shared data stage | Adding or changing prototypes before the game starts | Load order and `data-updates.lua` / `data-final-fixes.lua` decide who sees what |

Treat a remote interface exactly like the service API of Chapter 8: name it after your mod, document it, version it (add a `version` function that returns your interface version), and never remove a function without a deprecation period. Check that an interface exists with `remote.interfaces["tally"]` before calling it, so your mod works without the other.

### 9.6 Spreading work over ticks

A game running at 60 ticks per second has about 16.7 milliseconds for everything in each tick, shared with the game itself and every other mod. A mod that inspects 10,000 machines in one tick causes a visible stutter. `inspect` shows the standard fix: keep a cursor in `storage` and do a fixed amount of work each time:

- **Fixed batch per interval.** Three machines every ten ticks here; in a real mod, measure and pick a batch that costs well under a millisecond.
- **Cursor in storage**, so the work resumes correctly after a save and is identical on every machine.
- **Wrap around** when you reach the end, so the scan runs forever at a steady cost.
- **Choose the interval with `on_nth_tick`** instead of checking `game.tick % n` inside an `on_tick` handler; the game then does not call you at all on the other ticks.

The result is predictable: 300 ticks gave 30 runs, and with batches of 3, 3, 3 and 1 per cycle of ten machines, exactly 76 inspections. Predictable cost is as important as low cost.

### 9.7 Performance habits in Lua mods

1. **Cache API lookups in locals** inside hot loops; every `game.something` access crosses into the engine.
2. **Avoid creating tables per tick.** Reuse tables; garbage collection pauses are a common cause of periodic stutters.
3. **Prefer events to polling.** React to `on_built_entity` instead of scanning the map for new buildings.
4. **Use the game's filters.** Factorio lets you register event filters so your handler only runs for the entity types you care about.
5. **Measure.** Factorio shows per-mod script time in its debug overlay, and Chapter 12 shows how to measure in your own harness.

### Exercises

1. Fix `tally` so its session total survives save and load, while keeping the idea of a count since the save was loaded on this machine for display only. Explain which value may be used for game decisions.
2. Add a `version` function to the `tally` interface that returns `"1.1.0"`, and make `inspect` refuse to use `tally` unless it is at least 1.1.0 with the same major version.
3. Change `inspect` so it only registers its `on_nth_tick` handler while the queue has work, and re-registers correctly in `on_load`. Confirm with the harness that save and load still give the same counts.
4. Explain why the serialiser sorts keys, and what could happen in a multiplayer game if two machines saved the same `storage` with different key orders.

## Chapter 10: Multiplayer and Determinism

Multiplayer is where mods go wrong most expensively. A single-player bug costs one player an evening; a multiplayer bug ruins a session for everyone on the server. This chapter explains the two network models games use, why mods for lockstep games must be perfectly deterministic, how to find a desync, and how client-server games split mod code between the machines. It ends with the line that must not be crossed: changing other players’ experience without their consent.

### 10.1 Two network models

| Model | How it works | Games | What it demands of mods |
| --- | --- | --- | --- |
| Deterministic lockstep | Every machine runs the full simulation; only player inputs are sent. All machines must compute exactly the same result every tick | Factorio, many real-time strategy games | Every mod must be installed on every machine at the same version, and must be perfectly deterministic |
| Client-server (authoritative server) | The server runs the real simulation and sends state to clients; clients predict and display | Minecraft, Garry’s Mod, most action games | Server mods change the game for everyone; client mods change only what one player sees and does; the two sides must agree on shared content |

Lockstep games sync mods automatically (Factorio downloads the server’s mod set when you join) because a single difference breaks everything. Client-server games tolerate different client mods, which is why they need clear rules about what a client mod may do.

### 10.2 What makes a simulation non-deterministic

In lockstep, any value that can differ between machines and reaches game state causes a desync. The usual suspects:

| Source | Example | Fix |
| --- | --- | --- |
| Unseeded randomness | `math.random()` seeded from the clock | Use the game’s synchronised random generator, or one seeded from saved state |
| Iteration order | Looping over a hash table or set whose order varies by machine or run | Sort keys before iterating, or keep an ordered list |
| Local or session state | A variable not stored in saved state (Chapter 9, 9.3) | Keep all game state in the saved table |
| Time and the outside world | Wall-clock time, file reads, player names from the operating system | Never let them reach game state |
| Floating point differences | Different maths libraries or instructions on different machines | Use the game’s own maths functions; prefer integers or fixed point for state |
| Per-player settings used in logic | A client-side setting changes a calculation | Use only settings the game synchronises (Factorio’s startup and map settings) for simulation |

### 10.3 A lockstep simulation in miniature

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

### 10.4 Finding a desync

Games that use lockstep compare a checksum of the state every tick or every few ticks, as the demo does. When they differ, a good game writes a desync report: the state of each machine at the moment of divergence. Factorio saves a desync report folder containing the level as both sides saw it. To find the cause:

1. **Find the first divergent tick.** Everything after it is noise. The demo’s search for the first unequal hash is the core of every desync tool.
2. **Diff the two states at that tick**, using a differ like the one in Chapter 3. The first differing value names the system responsible.
3. **Check what ran on that tick.** In the demo, the bonus mod runs every ten ticks and the desync appears exactly at tick 10.
4. **Reproduce with two local instances** under different conditions (different hash seeds, different join times, a save and load in the middle).
5. **Bisect the mod list** (first book, 11.4) if you do not know which mod is responsible.

### 10.5 Client-server games: which side runs what

In client-server games, a mod has code that may run on the server, the client, or both. Getting it wrong crashes dedicated servers (which have no graphics or input classes) or produces mods that only work in single-player.

| Code that | Runs on | Example |
| --- | --- | --- |
| Changes game rules, spawns, damage, loot | Server | A custom boss fight |
| Defines shared content (items, blocks, entities) | Both, identically | A new ore; the client needs it to display, the server to simulate |
| Draws interfaces, plays sounds, handles keys | Client | A minimap |
| Sends player intent | Client sends, server checks | “Open the mod’s shop” packet; the server checks the player may and the price is right |

Two rules follow. **Keep client-only classes out of common code**, or a dedicated server will crash trying to load them; Fabric and NeoForge separate client entry points and mark client-only mixins for this reason. **Never trust the client.** A server mod that accepts “give me 100 gold” from a packet will be abused. Clients send requests; servers validate them against server state and apply only what the rules allow.

Shared content must match exactly: same IDs, same versions. Good loaders check this when a player connects and refuse with a message that lists the differences. If yours does not, add a handshake that compares mod lists and versions.

### 10.6 Consent and fairness

On a server, other people’s experience is at stake. A client-side mod is acceptable in multiplayer only when it changes nothing other players can see or compete against, and the server and community allow it: interface layouts, accessibility aids, performance tweaks. A mod that reveals hidden information, automates play, or changes what other players experience without the server’s consent is cheating, whatever it is called (Chapter 1, 1.3). Server owners decide what their server runs, and players decide what they join; build mods that respect both.

### Exercises

1. Fix `bonus_bad` without using `sorted`, by keeping the player list in a fixed order. Run `peers.py` with ten pairs of hash seeds and confirm every pair stays in sync.
2. Add a third mod to `lockstep.py` that gives a random player a gift every 15 ticks. Write it once with the game’s seeded generator and once with an unseeded `random.Random()`, and show which desyncs and why.
3. Write `first_difference(state_a, state_b)` that returns the first path at which two state dictionaries differ, and use it to report which player’s ore diverged at tick 10.
4. A Minecraft server mod adds a shop. Describe the packets the client sends and the checks the server must make before completing a purchase.

## Chapter 11: Saves and Data Migration

Players forgive a crash. They do not forgive a lost save. Every mod that stores anything in a save takes on a duty to read that data correctly in every later version. The first book gave the rules in one section (first book, 13.3). This chapter turns them into a system: versioned mod data, a chain of migrations that upgrades old saves one step at a time, safe handling of removed content and uninstalled mods, and a test library that proves it all works.

### 11.1 What a save remembers about mods

| Kind of data | Example | What breaks it |
| --- | --- | --- |
| IDs of your content | `copper_age:gear` in an inventory | Renaming or removing an item |
| Your mod’s own state | A quest’s progress, a machine’s buffer | Changing the structure of that state |
| The mod list | Which mods and versions made the save | Removing a mod; loading with an older version |
| Derived data | Cached totals, indexes | Usually nothing, if you rebuild it on load instead of saving it |

The last row is a design rule: save only what you cannot recompute. Every field you save is a field you must migrate forever.

### 11.2 Version the data, not just the mod

Store a **data version** with your mod’s saved data: a single integer that changes only when the shape or meaning of the saved data changes. It is separate from the mod’s release version. Mod 2.7.3 might still write data version 4, because only some releases change the data. An integer makes migrations a simple chain: from 1 to 2, from 2 to 3, and so on.

### 11.3 A migration chain

`migrate.py` stores each mod’s data with its data version, registers one migration per step, and upgrades data on load. It refuses saves from a newer version of the mod, and it keeps the data of mods that are not installed instead of deleting it:

```python
"""migrate.py: versioned save data with a chain of migrations.

A save stores, per mod, {"data_version": N, "data": {...}}. On load each mod's
data is upgraded one step at a time to the version the installed mod expects.
"""
import copy
import json

MIGRATIONS = {}            # (mod_id, from_version) -> function(data) -> data


def migration(mod_id, from_version):
    def register(fn):
        MIGRATIONS[(mod_id, from_version)] = fn
        return fn
    return register


class SaveError(Exception):
    pass


def upgrade(mod_id, entry, target, report):
    version, data = entry["data_version"], copy.deepcopy(entry["data"])
    if version > target:
        raise SaveError(f"{mod_id}: save has data version {version}, but the installed "
                        f"mod only understands up to {target}. Update the mod; the save "
                        f"was not changed.")
    while version < target:
        step = MIGRATIONS.get((mod_id, version))
        if step is None:
            raise SaveError(f"{mod_id}: no migration from data version {version}")
        data = step(data)
        report.append(f"{mod_id}: data version {version} -> {version + 1}")
        version += 1
    return {"data_version": version, "data": data}


def load_save(text, installed):
    """installed: mod_id -> current data version. Unknown mods' data is kept, untouched."""
    save, report = json.loads(text), []
    for mod_id, entry in save["mods"].items():
        if mod_id in installed:
            save["mods"][mod_id] = upgrade(mod_id, entry, installed[mod_id], report)
        else:
            report.append(f"{mod_id}: not installed; its data is kept for when it returns")
    return save, report


# ---- the "copper_age" mod's history -----------------------------------------
@migration("copper_age", 1)
def v1_to_v2(data):
    """2.0 renamed the gear item. Old IDs in inventories become the new ID."""
    data["inventory"] = [("iron_gear" if i == "gear" else i) for i in data["inventory"]]
    return data


@migration("copper_age", 2)
def v2_to_v3(data):
    """3.0 stores inventories as counts instead of one entry per item."""
    counts = {}
    for item in data["inventory"]:
        counts[item] = counts.get(item, 0) + 1
    data["inventory"] = dict(sorted(counts.items()))
    return data


@migration("copper_age", 3)
def v3_to_v4(data):
    """4.0 removed the 'tin_ore' item. Refund it as copper ore, and say so."""
    tin = data["inventory"].pop("tin_ore", 0)
    if tin:
        data["inventory"]["copper_ore"] = data["inventory"].get("copper_ore", 0) + tin
        data.setdefault("notices", []).append(f"{tin} tin ore converted to copper ore")
    return data


if __name__ == "__main__":
    old_save = json.dumps({"game_version": "1.2.0", "mods": {
        "copper_age": {"data_version": 1,
                       "data": {"inventory": ["gear", "gear", "tin_ore", "copper_ore"]}},
        "lanterns": {"data_version": 2, "data": {"lit": 14}}}})
    save, report = load_save(old_save, {"copper_age": 4})
    print("\n".join(report))
    print(json.dumps(save["mods"]["copper_age"], sort_keys=True))
    # loading twice gives the same result (migrations run once per version step)
    again, report2 = load_save(json.dumps(save), {"copper_age": 4})
    print("second load changes:", [r for r in report2 if "->" in r], "| same:", again == save)
    try:
        load_save(json.dumps(save), {"copper_age": 3})
    except SaveError as e:
        print("SaveError:", e)
```

```
Output
copper_age: data version 1 -> 2
copper_age: data version 2 -> 3
copper_age: data version 3 -> 4
lanterns: not installed; its data is kept for when it returns
{"data": {"inventory": {"copper_ore": 2, "iron_gear": 2}, "notices": ["1 tin ore converted to copper ore"]}, "data_version": 4}
second load changes: [] | same: True
SaveError: copper_age: save has data version 4, but the installed mod only understands up to 3. Update the mod; the save was not changed.
```

A save made with version 1 reached version 4 through three small, separately tested steps. A second load changed nothing, because the data version records which steps have run. Loading the upgraded save with an older mod failed with an explanation instead of silently misreading data it does not understand.

### 11.4 Rules for migrations

1. **One step per data version.** Never write a migration that jumps from 1 straight to 4. Each step is small and is written while its change is fresh in your mind.
2. **Never edit a released migration.** Players have saves at every version. Changing an old step changes the result for some of them and not others. Fix mistakes with a new step.
3. **Work on a copy.** If any step fails, the original data is untouched and the player can still go back to the old version.
4. **Refuse the future.** Data from a newer version must never be loaded by an older mod; it may contain fields the old mod would drop when it saves.
5. **Keep what you do not understand.** Data from mods that are not installed, and fields your mod does not know, should survive load and save untouched.
6. **Tell the player about conversions** that change what they own, as the tin ore notice does.
7. **Make steps total.** A migration must handle every value it might meet, including empty inventories and data that earlier bugs wrote.

### 11.5 Removed content and uninstalled mods

When content disappears, a save still refers to it. Choose deliberately:

| Strategy | When to use | Cost |
| --- | --- | --- |
| Convert to something equivalent | The item was replaced or merged | Needs a migration and a notice |
| Refund | The item had a clear value in other resources | Players keep their progress |
| Keep a placeholder | You might bring it back, or another mod might use it | The player sees an unknown item |
| Delete with warning | Nothing sensible remains | Players lose something; say so in the changelog and on load |

Uninstalling is harder, because your code is no longer there to help. Where the game lets you, keep your saved data separate from the game’s so that the game can load without you (the save format in 11.3 does this), and document what happens when your mod is removed. Factorio, for example, removes a missing mod’s entities and items on load and tells the player; many other games simply leave orphaned data. Never promise that removal is safe unless you have tested it.

### 11.6 Writing saves safely

If your mod writes its own files, write them so a crash mid-write cannot destroy the previous version:

1. Write the new data to a temporary file in the same folder.
2. Flush it to disk.
3. Rename it over the old file. On the same disk, a rename replaces the file in one step.
4. Keep the previous version as a backup, and the backup from before the last migration until the player has played a while on the new version.

### 11.7 A test library of saves

The only proof that migrations work is loading real old saves. Keep a folder of **golden saves**, one or more made with each released data version, including awkward ones (empty, very large, made with known bugs). A test loads each through the current chain and checks properties that must hold: the load succeeds, the data version is current, no item IDs are unknown, and nothing the player owned disappeared without a notice. Run it on every change (Chapter 13).

### 11.8 How games provide migrations

| Game | Mechanism |
| --- | --- |
| Factorio | JSON files in a mod’s `migrations` folder rename prototypes (for example `{"item": [["gear", "iron-gear"]]}`); Lua migration files run once per save; `on_configuration_changed` lets scripts upgrade `storage` |
| Minecraft: Java Edition | The game upgrades its own data through its data fixer; mods use the loader’s registry remapping and their own versioned data |
| RimWorld | Save data is read through the game’s scribing system; mods handle missing or renamed fields in their own load code |
| Stardew Valley (SMAPI) | Mods store their own data through SMAPI’s data API, so they control its format and versioning |
| Bethesda games | No migration system; script data persists in saves, so authors document safe update and removal steps |

Use the game’s mechanism where one exists; it knows the save format better than you do. Where none exists, the pattern in 11.3 is enough.

### Exercises

1. Add a step from data version 4 to 5: stacks are capped at 100, and any extra goes to a new `overflow` dictionary with a notice. Test it on a save holding 250 copper ore.
2. Write `save_atomically(path, text)` that follows 11.6, keeping one `.bak` copy of the previous file. Test that a simulated crash after step 1 leaves the old file intact.
3. Write a test that loads every file in a `golden_saves` folder through `load_save` and checks the properties listed in 11.7.
4. A teammate wants to fix a typo bug in the released `v2_to_v3` migration by editing it. Explain what goes wrong for players, and what to do instead.

# Part IV: Large Projects

## Chapter 12: Performance

Players rarely blame a mod for lag. They blame the game, then they uninstall mods at random until it goes away. A mod that costs two milliseconds a frame is invisible alone and painful in a list of eighty. This chapter shows how to set a budget, measure where time goes, fix the usual causes, and spread unavoidable work so it never shows up as a stutter.

### 12.1 Budgets

At 60 frames per second, the whole game has 16.7 milliseconds per frame; at 144, it has 6.9. Simulation games often run a fixed tick (Factorio runs 60 updates per second) and must finish each tick in time or the game slows down. Your mod shares that time with the game and every other mod, so give it a budget and hold it to that:

| Kind of mod | A reasonable per-frame or per-tick budget |
| --- | --- |
| Interface or cosmetic mod | Well under 0.1 ms on average |
| Gameplay system | Under 0.5 ms on average, with no single frame over 2 ms |
| Large overhaul | A few milliseconds at most, measured and documented |

Averages hide stutters. A mod that does nothing for 59 frames and 30 milliseconds of work on the 60th averages 0.5 ms and still produces a visible hitch once a second. Measure the worst frames as well as the average.

### 12.2 Measure before you fix

Guessing where time goes is wrong more often than right. Every platform has a profiler:

| Platform | Tools |
| --- | --- |
| Python tools and harnesses | `cProfile` in the standard library; sampling profilers such as py-spy |
| Unity games | The Unity Profiler (with a development build where available), .NET profilers, simple `Stopwatch` timing around your code |
| Minecraft: Java Edition | The spark profiler mod; Java Flight Recorder |
| Factorio | The game’s debug option that shows script time per mod |
| Unreal games | Unreal Insights where the build supports it; timing around your hooks |

Profile with a realistic save: a large base, many entities, long play time. A mod that is fast in a new game can be slow in the save of a player with 300 hours.

### 12.3 A worked example

A mod checks every tick which of 3,000 machines are within 10 tiles of any of 400 power poles. The first version scans every pole for every machine. Profiling one tick with `cProfile` (paths shortened):

```python
"""perf.py: profile a slow mod tick, fix it, and spread leftover work over a budget."""
import cProfile
import io
import pstats
import random
import time

rng = random.Random(7)
MACHINES = [{"id": i, "kind": rng.choice(["smelter", "press", "drill"]),
             "x": rng.randrange(500), "y": rng.randrange(500)} for i in range(3000)]
POWER_POLES = [{"x": rng.randrange(500), "y": rng.randrange(500)} for _ in range(400)]


def powered_slow(machine):
    """Is any pole within 10 tiles? Scans every pole for every machine."""
    return any(abs(p["x"] - machine["x"]) <= 10 and abs(p["y"] - machine["y"]) <= 10
               for p in POWER_POLES)


def tick_slow():
    return sum(1 for m in MACHINES if powered_slow(m))


# ---- fix: a spatial grid, built once, updated when poles change ----------------
CELL = 10
GRID = {}
for p in POWER_POLES:
    GRID.setdefault((p["x"] // CELL, p["y"] // CELL), []).append(p)


def powered_fast(machine):
    cx, cy = machine["x"] // CELL, machine["y"] // CELL
    for gx in (cx - 1, cx, cx + 1):
        for gy in (cy - 1, cy, cy + 1):
            for p in GRID.get((gx, gy), ()):
                if abs(p["x"] - machine["x"]) <= 10 and abs(p["y"] - machine["y"]) <= 10:
                    return True
    return False


def tick_fast():
    return sum(1 for m in MACHINES if powered_fast(m))


def timed(fn, runs=5):
    best = float("inf")
    for _ in range(runs):
        start = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - start)
    return result, best * 1000


if __name__ == "__main__":
    prof = cProfile.Profile()
    prof.enable()
    tick_slow()
    prof.disable()
    out = io.StringIO()
    pstats.Stats(prof, stream=out).sort_stats("cumulative").print_stats(4)
    lines = [l for l in out.getvalue().splitlines() if l.strip()]
    print("\n".join(lines[:4] + [l for l in lines if "perf.py" in l][:3]))
    slow, slow_ms = timed(tick_slow)
    fast, fast_ms = timed(tick_fast)
    print(f"slow: {slow} powered in {slow_ms:.1f} ms | fast: {fast} powered in {fast_ms:.2f} ms "
          f"| same answer: {slow == fast} | speed-up about {slow_ms / fast_ms:.0f}x")
```

```
Output
         1790954 function calls in 0.511 seconds
   Ordered by: cumulative time
   List reduced from 8 to 4 due to restriction <4>
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.511    0.511 perf.py:20(tick_slow)
     1471    0.002    0.000    0.510    0.000 perf.py:21(<genexpr>)
     3000    0.004    0.000    0.509    0.000 perf.py:14(powered_slow)
slow: 1470 powered in 68.9 ms | fast: 1470 powered in 2.83 ms | same answer: True | speed-up about 24x
```

The profiler points straight at `powered_slow`: 3,000 calls, nearly all the time, and 1.8 million function calls in total from scanning poles. (The profiled run is slower than the plain timing because profiling itself adds overhead.) The fix is a spatial grid: poles are put in 10-tile cells once, and each machine checks only the nine cells around it. Same answer, about 24 times faster on this machine. Exact timings will differ on yours; the ratio is what matters.

The pattern generalises. When a mod is slow, it is usually doing work proportional to *everything* when it only needs *what is near* or *what changed*. Grids, indexes, and event-driven updates turn “every tick, check everything” into “when something changes, update one entry”.

### 12.4 Usual suspects

| Cause | Typical example | Fix |
| --- | --- | --- |
| Scanning everything every tick | Searching all entities or scene objects each frame | Index by location or type; react to events instead of polling |
| Allocation in hot paths | Creating lists, strings or closures per entity per tick | Reuse buffers; build strings only when they are shown |
| Logging in hot paths | A debug log line inside a per-entity loop | Guard with a check that is off by default; log summaries |
| Reflection and name lookups | Finding a method or field by name on every call | Look up once and cache (Chapter 5, 5.8) |
| Patches on very hot methods | A Harmony postfix on a method called a million times a second | Patch a less frequent caller, or keep the patch to a few instructions |
| Unbounded caches | A dictionary that remembers every entity ever seen | Remove entries when entities are destroyed; use weak references where the language has them |
| Doing work the player cannot see | Updating machines in unloaded or off-screen areas | Skip or slow down updates outside the player’s view, if the game’s rules allow it |

### 12.5 Spreading work

Some work cannot be made small, such as rebuilding a large map overlay. Spread it over frames instead. There are two kinds of budget, and choosing the wrong one causes bugs:

- **Count budgets** do a fixed number of items per tick (Chapter 9, 9.6). They are deterministic, so they are the only safe choice for anything that affects shared simulation state in a lockstep game.
- **Time budgets** do as much as fits in a few milliseconds. They adapt to the player’s machine, which is ideal for client-side work such as rebuilding meshes or interface caches, and wrong for simulation state, because two machines would process different amounts.

```python
"""budget.py: process a long job a little each frame, within a time budget."""
import time
from collections import deque


class BudgetedQueue:
    """Run queued jobs until this frame's budget is spent; carry the rest over.

    Time budgets adapt to the player's machine, so use them only for work that
    never affects shared simulation state (client-side, or single-player only).
    In lockstep games use a fixed count per tick instead (Chapter 9, 9.6).
    """

    def __init__(self, budget_ms):
        self.jobs, self.budget = deque(), budget_ms / 1000

    def add(self, job):
        self.jobs.append(job)

    def run_frame(self):
        start, done = time.perf_counter(), 0
        while self.jobs and time.perf_counter() - start < self.budget:
            self.jobs.popleft()()
            done += 1
        return done


def rebuild_chunk_mesh():                 # stands in for ~0.2 ms of real work
    end = time.perf_counter() + 0.0002
    while time.perf_counter() < end:
        pass


q = BudgetedQueue(budget_ms=2.0)
for _ in range(100):
    q.add(rebuild_chunk_mesh)
frames, per_frame = 0, []
while q.jobs:
    per_frame.append(q.run_frame())
    frames += 1
print(f"100 jobs finished in {frames} frames; jobs per frame: {per_frame}")
```

```
Output
100 jobs finished in 10 frames; jobs per frame: [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
```

One hundred jobs of about 0.2 ms each would have been one 20 ms hitch. With a 2 ms budget they finish in ten frames of 2 ms each, and the player sees no stutter. On a slower machine the same queue would take more frames, which is fine for a visual rebuild and exactly why it would be wrong for game state.

### 12.6 Memory

Long sessions expose memory problems that short tests never show. The most common in mods are event handlers that are never removed (so destroyed objects stay referenced and keep running), caches that grow forever, and textures or asset bundles loaded repeatedly instead of once. Watch your mod’s memory over an hour of play, and again after several scene or level changes; it should level off, not climb.

### 12.7 Benchmark honestly

1. **Warm up** before timing, so just-in-time compilation and caches settle.
2. **Take the best of several runs** for code speed, and the distribution of frame times for stutters.
3. **Change one thing at a time,** and keep the answer identical, as the example checks with `same answer: True`.
4. **Record results** with the machine, game version and save used, so later comparisons mean something.
5. **Guard against regressions** with a benchmark in continuous integration that fails only on large slow-downs, because shared build machines are noisy (Chapter 13).

### Exercises

1. The grid in 12.3 is built once. Add `add_pole(p)` and `remove_pole(p)` that keep it correct when players build and remove poles, and test that results match `powered_slow` after random changes.
2. Change `budget.py` so it reports the longest frame as well as the counts, and add one job that takes 5 ms. What happens to that frame, and how would you split such a job?
3. A Unity mod calls `FindObjectsOfType<Enemy>()` in `Update`. Explain the cost, and design a replacement using events when enemies spawn and despawn.
4. A player says your mod makes their 300-hour save stutter every few seconds but runs smoothly in a new game. List what you would measure, in order.

## Chapter 13: Testing and Continuous Integration

A large mod changes every week and runs on thousands of different setups. Manual testing alone cannot keep up. This chapter builds a testing strategy for mods, then shows two techniques that find bugs no hand-written test would: property-based testing and fuzzing. The fuzzer finds a real bug in the TPAK reader from Chapter 2. It ends with a continuous integration pipeline that runs everything on every change.

### 13.1 Layers of tests for a mod

| Layer | What it checks | Speed | Where it runs |
| --- | --- | --- | --- |
| Unit tests | Your logic, outside the game | Milliseconds | Anywhere |
| Property tests and fuzzing | Rules that must hold for all inputs | Seconds | Anywhere |
| Contract tests | Your public API behaves as documented (Chapter 8) | Seconds | Anywhere |
| Data validation | Every data file passes your validator (Chapter 3) | Seconds | Anywhere |
| Golden saves | Every old save still loads and migrates (Chapter 11) | Seconds to minutes | Anywhere, if save logic is separate from the game |
| Harness and headless tests | Scripts in a stand-in or a headless game | Minutes | CI, where licensing allows |
| Manual playtests | Feel, visuals, things no test describes | Hours | A person |

The higher layers are slower and catch fewer kinds of bug per minute. Push as much logic as possible into the lower layers by keeping game calls at the edges of your code: thin patches and handlers that call well-tested functions (Chapter 5, 5.11).

### 13.2 Property-based tests

An example-based test checks one input. A property-based test states a rule that must hold for every input, then checks it against thousands of generated ones. For a differ, the obvious property is that applying the diff to the old data must give the new data. Libraries such as Hypothesis for Python automate generation and shrink failing cases to the smallest example; this version uses a seeded random generator so it needs nothing beyond the standard library:

```python
"""test_props.py: property-based tests with a seeded random generator (unittest)."""
import copy
import random
import unittest
from modtool import diff


def apply_diff(old, changes):
    """Rebuild the new data from old data plus the output of diff()."""
    data = copy.deepcopy(old)
    for kind, path, _, new_value in changes:
        *parents, last = path.split(".")
        node = data
        for p in parents:
            node = node.setdefault(p, {})
        if kind == "removed":
            del node[last]
        else:
            node[last] = copy.deepcopy(new_value)
    return data


def random_tree(rng, depth=0):
    tree = {}
    for _ in range(rng.randint(0, 4)):
        key = rng.choice("abcdefg")
        if depth < 3 and rng.random() < 0.4:
            tree[key] = random_tree(rng, depth + 1)
        else:
            tree[key] = rng.choice([0, 1, 2.5, "x", "y", True, None])
    return tree


class DiffProperties(unittest.TestCase):
    def test_apply_diff_rebuilds_new(self):
        rng = random.Random(99)
        for case in range(2000):
            old, new = random_tree(rng), random_tree(rng)
            with self.subTest(case=case):
                self.assertEqual(apply_diff(old, list(diff(old, new))), new)

    def test_diff_of_equal_trees_is_empty(self):
        rng = random.Random(100)
        for _ in range(500):
            tree = random_tree(rng)
            self.assertEqual(list(diff(tree, copy.deepcopy(tree))), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

```
Output
test_apply_diff_rebuilds_new (__main__.DiffProperties.test_apply_diff_rebuilds_new) ... ok
test_diff_of_equal_trees_is_empty (__main__.DiffProperties.test_diff_of_equal_trees_is_empty) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.063s

OK
```

Both properties pass across 2,500 generated trees. They also hide a subtle gap worth knowing about: in Python, `1 == True`, so neither `diff` nor the test notices when a value changes from `1` to `True`. In a data file those are different, and a game may treat them differently. A property is only as strong as the equality it uses; Exercise 1 makes it stricter.

Good properties for mod code are easy to find once you look: a save written and read back is unchanged; a migration chain run twice changes nothing the second time; the load order puts every dependency before its dependant; a merge with an empty mod changes nothing.

### 13.3 Fuzzing

A fuzzer feeds a program malformed input to find crashes. For a parser of files written by strangers (Chapter 2, 2.6), the rule to test is simple: whatever the bytes, the reader either succeeds or raises its own clear error, never anything else. This fuzzer starts from a valid archive and applies random byte changes and deletions:

```python
"""fuzz_tpak.py: mutate a valid archive thousands of times; only PakError may escape."""
import collections
import os
import random
import tempfile
import tpak

rng = random.Random(2026)
path = os.path.join(tempfile.mkdtemp(), "seed.tpak")
tpak.write_pak(path, {"items.json": b'{"a": 1}' * 30, "lang/en.txt": b"a=b\n"})
seed = open(path, "rb").read()

crashes = collections.Counter()
examples = {}
for case in range(5000):
    data = bytearray(seed)
    for _ in range(rng.randint(1, 4)):                 # flip, set or drop bytes
        pos = rng.randrange(len(data))
        choice = rng.random()
        if choice < 0.6:
            data[pos] = rng.randrange(256)
        elif choice < 0.8:
            data[pos] ^= 1 << rng.randrange(8)
        else:
            del data[pos:pos + rng.randint(1, 8)]
    try:
        for entry in tpak.read_index(bytes(data)).values():
            tpak.read_entry(bytes(data), entry)
    except tpak.PakError:
        pass                                           # expected: a clear refusal
    except Exception as e:                             # noqa: BLE001 - this is the bug
        crashes[type(e).__name__] += 1
        examples.setdefault(type(e).__name__, (case, str(e)[:70]))
print("cases: 5000, unexpected exceptions:", dict(crashes) or "none")
for name, (case, msg) in examples.items():
    print(f"  first {name} at case {case}: {msg}")
```

Run against the Chapter 2 reader:

```
Output
cases: 5000, unexpected exceptions: {'UnicodeDecodeError': 1146}
  first UnicodeDecodeError at case 1: 'utf-8' codec can't decode byte 0xfb in position 22: invalid start byt
```

The reader checks every length and offset, but it decodes entry names as UTF-8 without catching invalid bytes. A corrupt archive therefore produced a Python traceback instead of a clear message, in almost a quarter of the cases. The fix is three lines in `read_index`:

```python
        try:
            name = safe_name(data[pos:pos + name_len].decode("utf-8"))
        except UnicodeDecodeError:
            raise PakError("entry name is not valid UTF-8")
```

```
Output
cases: 5000, unexpected exceptions: none
```

Keep the fuzzer in your test suite with a fixed seed, so it runs the same cases every time and catches regressions, and run it occasionally with new seeds or for longer to explore further. For native code, coverage-guided fuzzers such as libFuzzer and AFL++ go much further by steering mutations towards new code paths; the idea is the same.

### 13.4 Tests that need the game

Some behaviour can only be tested in the game. Options, from most to least automated:

1. **The game’s own test framework.** Minecraft has a built-in GameTest framework, exposed by Fabric and NeoForge, that runs test structures in a real world on a server and reports pass or fail.
2. **A headless or dedicated server.** Many games ship a dedicated server that runs without graphics. If the developer distributes it for download and the licence allows automated use, CI can start it with your mod and a test save, run scripted checks, and read the log.
3. **A harness that stands in for the game**, like this book’s Lua harness (Chapter 9). It cannot catch every engine behaviour, but it runs anywhere.
4. **A scripted manual test plan** for what remains (first book, 10.10), kept short and run before every release.

Never put a game’s files in a public repository or a CI cache to make tests easier. If a test needs the game, run it on a machine where the game is legitimately installed.

### 13.5 Continuous integration

Continuous integration (CI) runs your checks automatically on every push and pull request. A workflow for a Python-tooled mod with Lua scripts (**not run**: GitHub Actions workflows only run on GitHub):

```yaml
# not run: .github/workflows/test.yml
name: test
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        data-version: ["1.4", "1.5"]        # one job per supported game data set
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install lupa
      - name: Validate data against the game version's base data
        run: python3 tools/modtool.py validate build/merged-${{ matrix.data-version }}.json
      - name: Unit, property and contract tests
        run: python3 -m unittest discover -s tests -v
      - name: Fuzz the archive reader (fixed seed)
        run: python3 tests/fuzz_tpak.py
      - name: Load every golden save
        run: python3 tests/test_golden_saves.py
```

Three habits make CI useful rather than noisy:

1. **Keep it fast.** A pipeline under five minutes gets run and read; one that takes an hour gets ignored.
2. **Keep it deterministic.** Fixed seeds, sorted inputs, no network calls in tests. A test that fails one time in twenty teaches everyone to ignore failures.
3. **Make red mean stop.** Protect your main branch so pull requests cannot be merged while checks fail.

### 13.6 The release gate

Before every release, all of these should be green: data validation for every supported game version; unit, property, contract and fuzz tests; every golden save; the harness or headless tests; and the short manual plan. Put the list in your release script so it cannot be skipped.

### Exercises

1. Make the property test strict about types (so `1` and `True`, or `1` and `1.0`, count as different), confirm it now fails, and fix `diff` so the property holds again.
2. Write a fuzzer for `modtool.validate`: generate random JSON-like data (wrong types, missing sections, nested surprises) and check that `validate` always returns a list of strings and never raises.
3. Write a golden-output test for `triage.py` that runs it on the 1.2 and 1.3 data from Chapter 3 and compares the output with a stored expected file.
4. Your mod supports game versions 1.4 and 1.5, and two loaders. Design the CI matrix, and say which checks must run in every combination and which only once.

## Chapter 14: Security for Mod Authors and Loader Makers

Mods are code and data from strangers, installed by people who trust them. That makes the modding ecosystem a target: malicious uploads, stolen modder accounts, poisoned archives, hostile saves and servers. This chapter is defensive. It shows how to install archives safely, how to audit a script sandbox, why some file formats must never be loaded from untrusted sources, and how to sign releases so players can tell yours from a forgery. Two of its examples find real weaknesses in code from earlier chapters.

### 14.1 The threat model

| Threat | How it reaches players | Defence |
| --- | --- | --- |
| A malicious mod | Uploaded to a mod site, often copying a popular mod's name | Sandboxed scripting, site moderation, signed releases, players installing only from trusted pages |
| A stolen modder account | An attacker publishes an update to a trusted mod | Two-factor sign-in, signing keys kept separately from site accounts, CI-built releases |
| A poisoned archive | A mod zip whose paths escape the mod folder | Safe extraction (14.2) |
| A hostile save, map or blueprint | Shared files that the game or a mod interprets | Data-only parsers; no code in data (14.4) |
| A hostile server | Servers that send mods, scripts or files to joining players | Sandboxes for downloaded scripts; never run downloaded native code |
| A careless mod | Leaked API keys, unannounced data collection, auto-updaters | The habits in 14.6 |

### 14.2 Installing archives safely

A zip entry's name is just text. An entry called `../../startup/evil.lua` makes a naive installer write outside the mod folder, a bug class known as **zip slip**. A safe installer resolves every destination path and checks it stays inside the folder, refuses links and unexpected file types, limits counts and sizes, and writes nothing until every entry has passed:

```python
"""safe_extract.py: install a mod archive without letting it escape its folder."""
import io
import os
import stat
import tempfile
import zipfile
from pathlib import Path

MAX_FILES, MAX_TOTAL = 2000, 200 * 1024 * 1024      # limits for one mod
ALLOWED = {".json", ".lua", ".png", ".ogg", ".txt", ".cfg", ".tpak"}


class InstallError(Exception):
    pass


def safe_extract(zip_bytes, dest):
    dest = Path(dest).resolve()
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        infos = z.infolist()
        if len(infos) > MAX_FILES:
            raise InstallError(f"too many files ({len(infos)})")
        if sum(i.file_size for i in infos) > MAX_TOTAL:
            raise InstallError("archive expands past the size limit")
        for info in infos:
            name = info.filename
            if info.is_dir():
                continue
            if stat.S_ISLNK(info.external_attr >> 16):
                raise InstallError(f"{name}: symbolic links are not allowed")
            target = (dest / name).resolve()
            if not target.is_relative_to(dest):
                raise InstallError(f"{name}: would be written outside the mod folder")
            if target.suffix.lower() not in ALLOWED:
                raise InstallError(f"{name}: file type {target.suffix or '(none)'} not allowed")
        for info in infos:                         # only write once everything passed
            if not info.is_dir():
                target = (dest / info.filename).resolve()
                target.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, open(target, "wb") as out:
                    out.write(src.read(MAX_TOTAL + 1))


def make_zip(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in entries.items():
            z.writestr(name, data)
    return buf.getvalue()


if __name__ == "__main__":
    root = Path(tempfile.mkdtemp())
    cases = {
        "good": {"mod.json": "{}", "scripts/control.lua": "-- ok", "gfx/icon.png": "png"},
        "zip slip": {"mod.json": "{}", "../../startup/evil.lua": "-- escape"},
        "absolute path": {"/etc/cron.d/evil.txt": "x"},
        "executable": {"mod.json": "{}", "helper.exe": "MZ"},
    }
    for label, entries in cases.items():
        dest = root / label.replace(" ", "_")
        try:
            safe_extract(make_zip(entries), dest)
            written = sorted(str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file())
            print(f"{label:<14} installed: {written}")
        except InstallError as e:
            print(f"{label:<14} refused: {e}")
    print("anything outside the mod folders?",
          sorted(p.name for p in root.parent.glob("startup*")) or "no")
```

```
Output
good           installed: ['gfx/icon.png', 'mod.json', 'scripts/control.lua']
zip slip       refused: ../../startup/evil.lua: would be written outside the mod folder
absolute path  refused: /etc/cron.d/evil.txt: would be written outside the mod folder
executable     refused: helper.exe: file type .exe not allowed
anything outside the mod folders? no
```

The check is on the **resolved** path, after `..` and absolute paths are interpreted, not on the text of the name, because there are many ways to spell an escape. The file-type allow list reflects a policy: a data and script mod for this game never needs an executable. Choose your own list deliberately; an allow list is safer than a deny list because new dangerous types do not slip through.

### 14.3 Auditing a sandbox

The first book built a Lua sandbox that gives mods only an approved environment (first book, 7.3). A sandbox is only as good as its weakest route out, so test it the way an attacker would: with a list of probes, each trying one known escape. This audit builds a sandbox in the usual way (copy safe functions and libraries into a fresh environment, remove `string.dump`, allow only text chunks in `load`) and runs the probes:

```python
"""sandbox_audit.py: check a Lua sandbox for well-known escape routes (pip install lupa)."""
from lupa import lua54

lua = lua54.LuaRuntime(unpack_returned_tuples=True, register_eval=False)
lua.execute(r'''
local SAFE = { "assert", "error", "ipairs", "next", "pairs", "pcall", "select",
               "tonumber", "tostring", "type", "unpack", "xpcall" }
local SAFE_LIBS = { math = true, table = true, string = true }

function make_env()
  local env = {}
  for _, name in ipairs(SAFE) do env[name] = _G[name] end
  for lib in pairs(SAFE_LIBS) do
    local copy = {}
    for k, v in pairs(_G[lib]) do copy[k] = v end
    env[lib] = copy
  end
  env.string.dump = nil                       -- bytecode can bypass the verifier
  env.load = function(src, name)              -- text only, always in the sandbox
    if type(src) ~= "string" then return nil, "only source strings" end
    return load(src, name, "t", env)
  end
  return env
end

function run(src)
  local env = make_env()
  local fn, err = load(src, "mod", "t", env)
  if not fn then return "compile error: " .. err end
  local ok, result = pcall(fn)
  return ok and ("ok: " .. tostring(result)) or ("blocked: " .. tostring(result))
end
''')

PROBES = {
    "read a file": "return io.open('/etc/passwd')",
    "run a program": "return os.execute('echo hi')",
    "load bytecode": "return load(string.dump(function() end))",
    "reach the real _G": "return debug.getinfo(1)",
    "string metatable": "return getmetatable('').__index == string",
    "raw global set": "rawset(_G, 'x', 1) return 'set'",
    "dump via a string": "return type(('').dump)",
    "bytecode via load": "return load(string.char(27) .. 'Lua')",
    "normal maths": "return math.floor(7.9) + #('abc')",
}


def audit(title):
    print(title)
    for label, src in PROBES.items():
        print(f"  {label:<18} {lua.globals().run(src)}")


audit("before the fix:")
# Strings share one metatable whose __index is the REAL string library, so
# ('').dump reaches string.dump even though the sandbox's copy removed it.
lua.execute("string.dump = nil")      # the host never needs it; remove it everywhere
audit("after removing string.dump from the real library:")
```

```
Output
before the fix:
  read a file        blocked: [string "mod"]:1: attempt to index a nil value (global 'io')
  run a program      blocked: [string "mod"]:1: attempt to index a nil value (global 'os')
  load bytecode      blocked: [string "mod"]:1: attempt to call a nil value (field 'dump')
  reach the real _G  blocked: [string "mod"]:1: attempt to index a nil value (global 'debug')
  string metatable   blocked: [string "mod"]:1: attempt to call a nil value (global 'getmetatable')
  raw global set     blocked: [string "mod"]:1: attempt to call a nil value (global 'rawset')
  dump via a string  ok: function
  bytecode via load  ok: nil
  normal maths       ok: 10
after removing string.dump from the real library:
  read a file        blocked: [string "mod"]:1: attempt to index a nil value (global 'io')
  run a program      blocked: [string "mod"]:1: attempt to index a nil value (global 'os')
  load bytecode      blocked: [string "mod"]:1: attempt to call a nil value (field 'dump')
  reach the real _G  blocked: [string "mod"]:1: attempt to index a nil value (global 'debug')
  string metatable   blocked: [string "mod"]:1: attempt to call a nil value (global 'getmetatable')
  raw global set     blocked: [string "mod"]:1: attempt to call a nil value (global 'rawset')
  dump via a string  ok: nil
  bytecode via load  ok: nil
  normal maths       ok: 10
```

The audit found a real hole. The sandbox removed `dump` from its own copy of the string library, but every string in Lua shares one metatable, and that metatable's `__index` points at the **real** string library. So `('').dump` still reached `string.dump`, which turns functions into bytecode, the raw material for escaping a Lua sandbox. Here the damage was contained, because `load` only accepts text ("bytecode via load" returned nil), but defences should not depend on each other. The fix removes `string.dump` from the real library, since the host never needs it. Libraries shared through metatables are the classic sandbox leak; audit for them specifically.

Keep the probe list in your test suite and add a probe for every escape you read about. Combine it with the protections from the first book (instruction limits, memory limits) and keep the sandbox's Lua version patched.

### 14.4 Never load code disguised as data

Some formats run code while loading: Python's `pickle`, .NET's `BinaryFormatter`, Java serialisation of arbitrary classes, YAML loaders that construct arbitrary objects, and Lua chunks used as data files. A save, map or blueprint loaded with one of these is a program written by whoever shared the file.

This book's own Lua harness (Chapter 9) restores `storage` by executing `"return " .. saved`. That is acceptable there, because the harness only ever loads saves it wrote itself. A real game must never do it with saves players share. Use a data-only format (JSON, a binary format with a strict parser like TPAK's), or at minimum load Lua data in text mode, in an empty environment, with instruction limits. Factorio, for example, uses its own binary serialisation for saves rather than executing them as code.

### 14.5 Signing releases

A checksum proves a download matches what is published next to it; it does not prove who published it, because an attacker who can change the file can change the checksum. A **digital signature** can only be made with the author's private key and checked by anyone with the public key. Sign the list of checksums for each release:

```python
"""sign_release.py: sign a mod release's checksum list with Ed25519 (pip install cryptography)."""
import hashlib
import json
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def manifest(files):
    """files: name -> bytes. A sorted list of SHA-256 sums, as canonical JSON bytes."""
    sums = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}
    return json.dumps(sums, sort_keys=True, separators=(",", ":")).encode()


def verify(public_key, files, signature):
    try:
        public_key.verify(signature, manifest(files))
        return "valid"
    except InvalidSignature:
        return "INVALID: do not install"


private_key = Ed25519PrivateKey.generate()     # kept offline by the author
public_key = private_key.public_key()          # published on the mod page and in the loader
release = {"mod.json": b'{"id": "lanterns", "version": "2.4.0"}',
           "scripts/control.lua": b"-- lantern logic"}
signature = private_key.sign(manifest(release))
print("signature bytes:", len(signature))
print("untouched release:", verify(public_key, release, signature))
tampered = dict(release, **{"scripts/control.lua": b"-- lantern logic; os.execute(...)"})
print("tampered release:", verify(public_key, tampered, signature))
other_key = Ed25519PrivateKey.generate()
print("signed by someone else:", verify(public_key, release, other_key.sign(manifest(release))))
```

```
Output
signature bytes: 64
untouched release: valid
tampered release: INVALID: do not install
signed by someone else: INVALID: do not install
```

Signing helps only if the private key stays private and players or loaders know the real public key. Keep the key offline or in a hardware token, never in the repository or the CI configuration of a public project; publish the public key in several places you control; and plan what to do if the key is lost or stolen (announce, publish a new key signed by the old one if you still have it, re-sign recent releases). Established tools such as minisign and Sigstore handle much of this for you.

### 14.6 Habits for every mod author

1. **Two-factor sign-in on every account** that can publish your mod: mod sites, Git hosting, CI.
2. **Build releases in CI from tagged source**, so what players download matches what anyone can read.
3. **Pin and review dependencies.** A library you bundle is code you ship.
4. **Never ship secrets.** An API key in a mod is public the moment you upload it.
5. **No data collection without consent.** No analytics, no phone-home, no update checks unless the player switches them on, and say exactly what is sent.
6. **No self-updaters that download and run code.** Let the platform's mod manager update your mod.
7. **Treat reports seriously.** If someone reports a security problem in your mod, thank them, fix it quickly, and tell players what to do (Chapter 1, 1.4).

### Exercises

1. Windows treats `Readme.txt` and `README.TXT` as the same file. Extend `safe_extract` to refuse archives containing two entries whose paths differ only by case.
2. Add probes to the sandbox audit for `setmetatable`, `coroutine` and `collectgarbage`. For each, decide whether a mod sandbox should allow it, and why.
3. Change the Chapter 9 harness so `storage` is saved and loaded as JSON instead of executable Lua. What can `storage` no longer hold, and is that a loss?
4. Write a key-loss plan for a popular mod in under 150 words: what you announce, where, and how players verify future releases.

## Chapter 15: Total Conversions and Large Projects

A total conversion replaces most of a game's content to make a new game inside it. Some of the most important games began this way: DayZ started as a mod for Arma 2, Black Mesa rebuilt Half-Life in the Source engine and was later sold with Valve's approval, Enderal turned Skyrim into a new world, and The Forgotten City began as a Skyrim mod before becoming a standalone game. Most total conversions, though, are never finished. This chapter is about finishing: scoping, organising a volunteer team, building a content pipeline, and releasing in stages.

### 15.1 Why big mods fail

| Cause | What it looks like | Prevention |
| --- | --- | --- |
| Scope | A design document for a hundred-hour game, made by five volunteers | A vertical slice first; a cut list from day one |
| People leave | The only person who understood the quest system disappears | Documentation, code review, no single owners of critical systems |
| No pipeline | Every asset is converted by hand by one person | Scripted, incremental builds anyone can run |
| Game updates | Each update breaks months of work | Version pinning, triage tools (Chapter 3), automated checks |
| Unclear rights | A contributor leaves and asks for their work to be removed | Written agreement on licences and credit before work starts |
| No release | Years of work never reach players | Staged public releases from early on |

### 15.2 Scope with a vertical slice

A **vertical slice** is a small piece of the final product finished to release quality across every discipline: one area, one quest line, final art, final sound, working saves and translations. It proves the pipeline, shows the team what "done" means, and gives players and potential contributors something real.

Plan in phases with exit criteria rather than dates alone:

1. **Prototype:** the core mechanic works with placeholder content. Exit when the team agrees it is fun.
2. **Vertical slice:** one complete, polished piece. Exit when an outsider plays it start to finish without help.
3. **Content production:** repeat the slice's process across the remaining content, in priority order, so that stopping at any point leaves a coherent game.
4. **Beta:** content complete; public testing; only fixes.
5. **Release and support.**

Keep a **cut list**: features and content in priority order with a line marking what ships. When time runs short, move the line, not the release.

### 15.3 Organising a volunteer team

Volunteer teams run on goodwill and clarity.

- **Roles with owners and deputies.** Every system and content area has an owner and at least one other person who understands it.
- **One place for decisions.** Record decisions and their reasons in the repository or a wiki, so new members do not reopen them.
- **A contributor agreement.** Before anyone contributes, agree in writing on the licence their work is released under, how they are credited, and what happens to their work if they leave. Without it, one departure can force you to remove content.
- **Reviews for everything.** Code, data and art all go through review, which spreads knowledge and catches problems.
- **Respect people's time.** Short meetings, clear tasks, visible progress, and public credit.

### 15.4 A content pipeline

A pipeline turns source content (Blender files, layered textures, spreadsheets of items, scripts with translations) into what the game loads. Two properties matter at scale: anyone on the team can run it with one command, and it only rebuilds what changed. Full rebuilds of thousands of assets waste hours every day.

`build.py` shows the core of an incremental build. Each output remembers a hash of its input's content together with the build step's version. A source file is processed again only when its content changed or the processing code changed, and outputs whose sources were deleted are removed:

```python
"""build.py: an incremental content build for a large mod.

Each source file is processed only when its content, or the build step's own
version, changed since the last build. The cache maps output -> input hash.
"""
import hashlib
import json
import sys
from pathlib import Path

SRC, OUT, CACHE = Path("src"), Path("build"), Path(".buildcache.json")
STEP_VERSION = "items-v3"          # bump when the processing code changes


def digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else p.encode())
    return h.hexdigest()


def process(path, raw):
    """The real work: here, validate and minify JSON; lang files are copied."""
    if path.suffix == ".json":
        return json.dumps(json.loads(raw), sort_keys=True, separators=(",", ":")).encode()
    return raw


def build():
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    built, skipped, new_cache = [], 0, {}
    for src in sorted(p for p in SRC.rglob("*") if p.is_file()):
        out = OUT / src.relative_to(SRC)
        key = str(out)
        raw = src.read_bytes()
        stamp = digest(STEP_VERSION, raw)
        new_cache[key] = stamp
        if cache.get(key) == stamp and out.exists():
            skipped += 1
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(process(src, raw))
        built.append(key)
    for stale in set(cache) - set(new_cache):           # sources that were deleted
        Path(stale).unlink(missing_ok=True)
        built.append(f"removed {stale}")
    CACHE.write_text(json.dumps(new_cache, sort_keys=True, indent=1))
    print(f"built {len(built)}, skipped {skipped}: {built}")


if __name__ == "__main__":
    build()
```

A first build of three item files and a language file, an immediate second build, and a third after editing one item and deleting another:

```
Output
built 4, skipped 0: ['build/items/item1.json', 'build/items/item2.json', 'build/items/item3.json', 'build/lang/en.txt']
built 0, skipped 4: []
built 2, skipped 2: ['build/items/item2.json', 'removed build/items/item3.json']
```

Hashing content instead of comparing file times makes the build reliable across machines and version control checkouts, which do not preserve times. Including `STEP_VERSION` in the hash means a change to the processing code rebuilds everything it affects, the most common way incremental builds go stale. Real pipelines add dependencies between steps (a texture atlas depends on every texture in it) and run independent steps in parallel, but the idea is the same.

### 15.5 Repositories for big content

Git handles code and text data well and large binary files badly. Common arrangements:

| Approach | Good for | Watch out for |
| --- | --- | --- |
| Git with Git LFS (Large File Storage) for binaries | Teams that want one repository | Storage and bandwidth quotas on hosting services; everyone must install LFS |
| Code and data in Git; source art in a shared drive or asset manager | Art-heavy teams | Keeping art versions in step with code |
| Generated files never committed | Everything the pipeline can rebuild | The build must be reliable and documented |

Whatever you choose, commit the pipeline's inputs and its scripts, never its outputs, and never the game's files.

### 15.6 Content at scale

- **Data-driven everything.** Quests, items, dialogue and spawn tables in data files can be validated, diffed, translated and reviewed. Logic hard-coded in scripts cannot.
- **ID conventions.** Decide on a namespaced, readable ID scheme at the start (`tc_frontier:quest/the_well`) and enforce it in the validator.
- **Localisation from day one.** Every player-visible string goes through a string table with a stable key. Adding translation later means touching every file.
- **Validators in CI** for references between files: every quest's reward item exists, every dialogue line has a speaker, every string key has English text.

### 15.7 Releasing in stages

Release early and in public. A playable slice attracts contributors and testers, and feedback prevents months of work on the wrong thing. Use release channels so players choose their risk: a stable channel with save compatibility promises, and a testing channel that may break saves, clearly labelled. Every release has a changelog, a list of known issues, and a statement on save compatibility (Chapter 11).

### 15.8 Going standalone

Some teams eventually want to sell their work. A mod depends on the original game, its engine and often its assets, so selling it requires the publisher's permission, and a standalone game requires an engine licence and replacement of every asset you did not make. The successful examples above either negotiated permission (Black Mesa) or rebuilt their game in a different engine (The Forgotten City moved to Unreal Engine). Start that conversation with the publisher before any money changes hands (first book, 2.5).

### Exercises

1. Add a dependency to `build.py`: a generated `build/index.json` that lists every item ID, rebuilt whenever any item file changes, and only then.
2. Write a one-page plan for a vertical slice of a total conversion you would like to make: the slice's content, its exit criteria, and the first five entries of your cut list.
3. Draft the key points of a contributor agreement for a volunteer team: licence of contributions, credit, departure, and commercial use.
4. A team member proposes committing the `build` folder so testers do not need to run the pipeline. Give two problems this causes and a better way to give testers builds.

## Chapter 16: Sustaining a Large Mod for Years

The best-loved mods are maintained for years, through dozens of game updates, by people whose lives change around them. This last chapter covers the long run: a support policy players can rely on, communication that prevents support overload, crash reporting that respects consent, governance for projects with several maintainers, funding within the rules, and handing a project on or ending it well.

### 16.1 A support policy

State plainly which versions you support, and keep to it. A policy for a large mod might read:

| Line | Game versions | Receives |
| --- | --- | --- |
| 4.x (current) | 1.5 and later | Features and fixes |
| 3.x (long-term support) | 1.4 | Fixes for crashes and save problems for six months after 4.0 |
| 2.x and earlier | 1.3 and earlier | Nothing; still downloadable, clearly marked unsupported |

A long-term support line lets players on an older game version keep playing safely while you move on. Its cost is cherry-picking fixes between branches (first book, 13.2), so keep it short and finite.

### 16.2 Communication that scales

Every question you answer once in public saves you answering it a hundred times in private.

- **Changelogs written for players:** what changed for them, what to do, and any save compatibility notes, before the technical detail.
- **A known issues list**, pinned where players report bugs, so duplicates drop.
- **A status line during game updates:** “Game 1.6 broke the economy panel; a fix is in testing; expected within days.” Silence produces floods of “is this dead?”.
- **A roadmap with honest uncertainty**, if you publish one at all. Promise directions, not dates.
- **One front door for reports**, such as an issue tracker with a template that asks for the mod list, logs and steps (first book, 11.7).

### 16.3 Crash reports with consent

Automatic crash reports help find bugs that players never report, but they send data from players’ machines, so they need explicit consent:

1. **Off by default.** Ask once, in plain words, saying exactly what is sent and where.
2. **Collect the minimum:** mod version, game version, loader version, mod list, the error and stack trace. Strip user names from file paths. Never collect saves, chat or anything personal without a separate, specific request.
3. **Show the report** before it is sent, or let the player choose to send it manually.
4. **Say how long you keep reports** and who can see them, and honour requests to delete them.

Many players will be happier pasting a log into an issue themselves. Make that easy too: a command that writes a ready-to-paste report, with the patch report from Chapter 5 (5.10) included.

### 16.4 Governance

When a mod has several maintainers, decide how decisions are made before the first disagreement.

- **Maintainers and areas.** Write down who maintains what. Git hosting services let you list required reviewers per folder, often in a `CODEOWNERS` file.
- **A decision process.** For example: anyone may propose; the area maintainer decides; disputes go to a vote of maintainers; decisions are recorded.
- **A code of conduct** for the project’s spaces, with someone named to enforce it.
- **Access hygiene.** Publishing rights, signing keys and site accounts are held by at least two trusted people, with two-factor sign-in, and reviewed when people leave.

### 16.5 Funding within the rules

The first book set out the rules on money (first book, 2.5): donations and memberships are usually allowed for free mods; selling mods or paywalling features usually needs the publisher’s permission, except through official programmes. For a large project, add:

- **Be transparent** about what donations fund (hosting, tools, time).
- **Never trade features for money** unless the publisher’s terms and the platform allow it.
- **Split fairly** when a team receives money, by an agreement made in advance.
- **Mind taxes and platform rules** where you live once amounts become significant.

### 16.6 Handing on, or ending well

Every maintainer eventually stops. Plan for it while you still care:

1. **Keep the project transferable:** documented build, environment file (Chapter 1, 1.6), contribution guide, and no knowledge that lives only in your head.
2. **State your permissions** on the mod page: may others continue it, fork it, port it? A clear licence (first book, 2.6) answers most questions.
3. **Hand over deliberately.** Announce a successor, transfer access and keys in a planned way, and stay available for a few weeks.
4. **Or end clearly.** Mark the mod as discontinued, say which game version is the last supported, leave the final release downloadable, and point to alternatives if there are any.

### 16.7 From maintainer to professional

The skills in this book are professional skills: reading formats, writing tools, patching live systems safely, designing APIs, managing determinism, migrating data, testing, securing a supply chain, and leading volunteers. Present them that way. A portfolio that links to your repositories, shows a before-and-after performance fix, explains an API you designed and how dependants survived a major version, or describes a desync you tracked down, tells an employer more than any certificate. Many studios hire from modding communities because the work is real and public.

### Exercises

1. Write a support policy for one of your mods, in the form of the table in 16.1, with the reasoning for each line.
2. Write the consent prompt for an optional crash reporter in under 80 words, then list exactly which fields the report contains.
3. Draft a `GOVERNANCE.md` for a mod with three maintainers covering areas, decisions, conduct and access.
4. Write the discontinuation notice for a mod you are ending: what players should know, what still works, and where to go next.

# Appendices

## Appendix A: Exercise Solutions

Solutions with code were run as shown, with the outputs printed. Where an exercise asks for writing or judgement, the answer gives the points a good response covers. The full solution scripts are listed in Appendix D.

### Chapter 1

1. Answers vary by game. A good answer names the licence or policy you read, says whether code mods are allowed, whether the game uses anti-cheat (and in which modes), and maps each technique you plan to use to a row of the 1.3 table.
2. A good report is private, short and actionable: “Hello, I found that saves can carry Lua scripts that run without a sandbox when the save is loaded, so a shared save could run code on another player’s computer. I have only tested this on my own machine and have not shared details publicly. I can send reproduction steps privately. Could you tell me a secure contact, and when you expect a fix? I will keep this private until then.”
3. A good `ENVIRONMENT.md` lists the exact game version and build, loader and framework versions, tool versions (editor, Python, Lua), where test installs live, how to install the mod into a clean install, where logs are written, and where the test saves are.

### Chapter 2

1. Resolve each destination and check it stays inside the output folder; this holds even if `safe_name` were bypassed:

```python
def extract(pak_path, out_dir):
    out = Path(out_dir).resolve()
    data = open(pak_path, "rb").read()
    for name, entry in tpak.read_index(data).items():
        target = (out / name).resolve()
        if not target.is_relative_to(out):
            raise tpak.PakError(f"{name}: outside {out}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(tpak.read_entry(data, entry))
    return sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
```

2. A WAV file is a `RIFF` header (tag, size, `WAVE`) followed by chunks of tag, length and data, each padded to an even length:

```python
riff, size, form = struct.unpack_from("<4sI4s", data, 0)
pos = 12
while pos + 8 <= len(data):
    tag, length = struct.unpack_from("<4sI", data, pos)
    print(f"    chunk {tag!r} length {length}")
    if tag == b"fmt ":
        fmt, ch, rate, byte_rate, align, bits = struct.unpack_from("<HHIIHH", data, pos + 8)
        print(f"    channels={ch} sample_rate={rate} bits={bits}")
    pos += 8 + length + (length & 1)           # chunks are padded to even length
```

```
Output
ex2 b'RIFF' 436 b'WAVE'
    chunk b'fmt ' length 16
    channels=2 sample_rate=44100 bits=16
    chunk b'data' length 400
```

3. The writer pads with zero bytes before each entry so `f.tell()` is a multiple of 16 (`pad = (-f.tell()) % 16`) and writes version 2 in the header. The reader accepts both versions; for version 2 it also checks that every offset is aligned. Run on three entries, the data offsets were 32, 64 and 80, the round trip was exact, and a version 1 archive still read correctly.
4. Without the check, an entry could claim data that overlaps the index or runs past the end of the file. A hostile archive could make two entries share bytes, make the reader return part of the index as file content, or (in a reader that trusted sizes when allocating) request enormous reads. Each entry’s data must lie between the header and the index.

### Chapter 3

1. Add a check that a recipe’s output is not among its inputs: `if r.get("output") in r.get("inputs", {}): errors.append(...)`. On a recipe that turns one `a` into one `a`, it reports `recipes.a: consumes its own output 'a'`.
2. After computing the diff, pair each removed key with an added key in the same section whose value is equal, and report it as a rename:

```
Output
ex2: changed items.gear.name
ex2: added items.steel
ex2: renamed recipes.gear -> recipes.iron_gear
ex2: added recipes.steel
```

3. Build a list of dictionaries and print it with `json.dumps(..., sort_keys=True)`: `[{"kind": "changed", "new": "Iron gear", "old": "Gear", "path": "items.gear.name"}, ...]`.
4. None should be fixed silently. A tool could *suggest* likely fixes (for example, the closest existing item ID for a typo), but the number written as “two”, the negative time, the deleted item still used by a recipe and the undefined copper plate are all decisions about what the author meant. Auto-fixing them would hide bugs and produce data nobody wrote.

### Chapter 4

1. Replace `TARGET` with a list `TARGETS`, and in the loader register the mod under each: `for t in mod.TARGETS: waiting.setdefault(t, []).append(mod)`. The mod’s `on_module_loaded` checks `module.__name__` to know which one arrived.
2. In this loader, the patch does reach the shop. When `shop` runs `from game.combat import damage`, Python first loads `game.combat`, and the hook patches it the moment it finishes, before `shop` copies the name, so the shop prints 11. The copy problem appears when a mod patches later. A variant that patches only once `game.main` has loaded shows it:

```
Output
--- patching after game.main loads, without the fix
shop: price of a sword hit is 8
late_swords: shop now computes 8
game: sword hits goblin for 11
--- with the fix
shop: price of a sword hit is 8
late_swords: shop now computes 11
game: sword hits goblin for 11
```

The fix, without changing the game, is for the mod to also replace the copy: `game.shop.damage = damage`. The shop’s import-time print still shows 8, because that code ran before any mod could act, which is the general lesson: patch at load time when you can.

3. Give the game a version and each mod a `SUPPORTS` tuple such as `(">=1.4", "<1.5")`; skip mods whose rules the version does not satisfy. With game 1.4.2, a mod requiring `>=2.0` was skipped with `loader: future_mod supports game >=2.0; found 1.4.2; skipped`.
4. A Mono build has a `<Game>_Data/Managed` folder containing `Assembly-CSharp.dll` and other .NET assemblies. An IL2CPP build has `GameAssembly.dll` beside the executable and `il2cpp_data/Metadata/global-metadata.dat` under the data folder, and no game assemblies in `Managed`.

### Chapter 5

1. Sort by priority, then repeatedly pick the first patch that no remaining patch must precede (honouring `before` and `after`), and report a cycle if none can be picked. With owner x at priority 800, y at 400 marked `before x`, and z at 0 marked `before y`, the order became `['z', 'y', 'x', 'original']`, where priority alone would have given x, y, z.
2. With finalizers that receive the result (as in the updated `hooks.py`):

```python
def zero_on_empty(call, error, result):
    if isinstance(error, ZeroDivisionError):
        result.value = 0                          # like setting __result in Harmony
        return None                               # swallow this one case
    return error                                  # everything else still raises
```

`average([2, 4])` returned 3.0, `average([])` returned 0, and `average(None)` still raised `TypeError`.

3. Record in the shared state that the prefix ran (`state.c_started = True`), and have the postfix finish only what was started. Under the Harmony rule the counters were 0 and 0; under HarmonyX, 1 and 1. Both are consistent.
4. Likely causes: the `Speed` getter is small enough to be inlined into the wave system’s spawning code, so calls there never reach your patch; or the wave system reads a backing field directly rather than calling the getter. Confirm the first by patching the wave system’s caller instead and seeing whether it works; confirm the second by reading the decompiled spawning method (without publishing it) to see which member it uses.

### Chapter 6

1. and 2. A plugin whose `onLoad` throws is caught and disabled, and loading continues. To fix attribution, store each listener with the plugin that registered it, set `currentPlugin` while it runs, and catch its exceptions:

```java
private record Listener(String owner, Consumer<String> fn) {}
private final List<Listener> craftListeners = new ArrayList<>();

public void onCraft(Consumer<String> listener) {
    craftListeners.add(new Listener(currentPlugin, listener));   // remember the owner
}

void fireCraft(String item) {
    for (Listener l : craftListeners) {
        String previous = currentPlugin;
        currentPlugin = l.owner();
        try {
            l.fn().accept(item);
        } catch (RuntimeException e) {
            System.out.println("ERROR in " + l.owner() + " craft listener: " + e);
        } finally {
            currentPlugin = previous;
        }
    }
}
```

```
Output
DISABLED broken: java.lang.IllegalStateException: config file missing
[lanterns] loaded
SKIP future: needs API 2.5, game has 2.3
Items: {game:iron_plate=Iron plate (3), lanterns:lantern=Lantern (12)}
ERROR in broken craft listener: java.lang.IllegalStateException: listener bug
[lanterns] saw craft of game:iron_plate
```

The output exposes one more design flaw worth fixing in a real loader: the broken plugin registered a listener before it threw, and that listener still runs. A loader should roll back everything a plugin registered when it disables it.

3. Mixin applies one redirect and fails the other (with an error or a warning, depending on configuration), so one mod’s change silently disappears or the game refuses to start. With `@WrapOperation`, each mod wraps the call and calls `original.call(...)`, so the wrappers form a chain and both changes apply.
4. A Harmony postfix with `ref int __result` that sets `__result = Math.Max(1, __result / 2)`. Changing `__result` in a postfix is Harmony’s equivalent of `@ModifyReturnValue`, and like it, several mods’ postfixes compose.

### Chapter 7

1. A good checklist: read the licence and any modding statement; check for anti-cheat in every mode; look for an existing community and loader; find the engine version; decide content-only or logic; plan single-player only; set up a clean test install and logs.
2. The main camera can be destroyed and replaced when the player enters a vehicle, a cutscene starts, or a sub-level loads. Fetch `Camera.main` when photo mode opens (and check it is alive each frame while open) instead of caching it at scene load.
3. A function that calls `FindFirstOf(className)`, returns it if `IsValid()`, otherwise records the class name in a `warned` table and prints one warning the first time, returning nil.
4. Check, in order: whether the asset paths you replace still exist (assets reorganised); whether the game moved to a new engine version, so your paks need re-cooking; whether the game changed its pak or IoStore layout or priority, so your files no longer win.

### Chapter 8

1. Count errors per handler and disable it at the limit:

```
Output
DISABLED broken_tax's tick handler after 3 errors (last: ZeroDivisionError('division by zero'))
ex1 disabled: ['broken_tax']
```

2. `get_optional` wraps `get` and returns `None` on `LookupError`. A shop that falls back to its own price when no economy exists printed 7 with the framework installed and 10 without it.
3. In 2.x, add `price(item, buyer=None)` (a new optional parameter is a minor change), document that callers should pass a buyer, and include the buyer in the event when present. Mark calls without a buyer as deprecated in a later 2.x. In 3.0, make `buyer` required and remove the deprecated path.
4. (a) 2.4.2; (b) 2.5.0; (c) 3.0.0, because dependants listening to the old name stop working; (d) 2.5.0, because handlers that ignore the new field are unaffected.

### Chapter 9

1. Keep the authoritative count in `storage` and rename the local to `since_load`, documented as display-only. Only `storage.crafted` may be used for game decisions, because it is identical on every machine; `since_load` legitimately differs between a host and a player who joined later.
2. Add `version = function() return "1.1.0" end` to the interface, and in `inspect` compare major versions for equality and minor versions as at least 1. If the check fails, `status` returns a message instead of calling `report`.
3. Register the `on_nth_tick` handler from a function that checks `#storage.queue > 0`; call it from `on_init` and from `on_load` (which writes nothing), and unregister with `script.on_nth_tick(10, nil)` when the queue empties. The harness needed one fix to support unregistering during a tick (iterating over a copy of the handler table), which the Chapter 9 listing includes:

```
Output
tick 25: inspected=6 queue=10 tally=0 | handlers: [10]
tick 125: inspected=10 queue=0 tally=2 | handlers: []
after another load, handlers: []
```

4. Sorting makes the serialised bytes a function of the table’s contents only. Without it, two machines could write different bytes for the same state. If saves or checksums are compared between machines (as lockstep games do when a player joins, or in desync detection), identical states would look different, causing false desync reports or rejected joins.

### Chapter 10

1. Iterate a fixed tuple `ORDER = ("ana", "ben", "cy")` instead of a set. Over ten pairs of hash seeds: `fixed desynced pairs: 0/10`.
2. A gift chosen with `game.rng` stayed in sync in 10 of 10 pairs; a gift chosen with an unseeded `random.Random()` desynced in 10 of 10, because each process seeds it from the operating system.
3. A recursive comparison that walks sorted keys and returns the first path whose values differ reported `ana.ore: 4 vs 5` for a pair of peers that disagreed at tick 10.
4. The client sends only intent: “buy item X, quantity N”, with nothing about price or result. The server checks that the player is near the shop or allowed to use it remotely, the item exists and is for sale, N is in range, the player can afford the server’s price, has room for the item, and is not sending requests faster than a human could. It then applies the purchase atomically and sends the new state back.

### Chapter 11

1. A step from 4 to 5 caps each stack at 100 and moves the rest to `overflow`, with a notice. A save holding 250 copper ore became `{"inventory": {"copper_ore": 100}, "notices": ["150 copper_ore moved to overflow"], "overflow": {"copper_ore": 150}}`.
2. Write to `world.json.tmp`, flush and `fsync`, move the old file to `.bak`, then `os.replace` the temporary file into place. A simulated crash after the first step left `version one` in place, with the temporary file beside it; a normal save then produced `version two` with `version one` in the backup. Between the two renames there is a brief moment with no main file, so a loader that finds only the `.bak` should load it.
3. A test that loads each golden save to the current data version and checks the version and that no unknown item IDs remain:

```
Output
ex3 v1_basic  version=5 unknown=[] notices=1 PASS
ex3 v1_empty  version=5 unknown=[] notices=0 PASS
ex3 v3_big    version=5 unknown=[] notices=2 PASS
```

4. Players who already loaded their saves past version 2 ran the old step; anyone loading an older save after the edit runs the new one. The same mod version would then produce different data from the same starting point, and the bug’s effects in already-migrated saves would never be repaired. Fix it with a new migration step that corrects the data the buggy step produced.

### Chapter 12

1. `add_pole` appends to the list and to its grid cell; `remove_pole` removes from both and deletes empty cells. After 200 random additions and removals, `tick_slow() == tick_fast()` was `True`.
2. With a 5 ms job among 0.2 ms jobs, the frame containing it took about 5 ms: a time budget is only checked between jobs, so one job longer than the budget overruns it. Split such a job into resumable steps (process part of the work, keep a cursor, return), so each step fits the budget.
3. `FindObjectsOfType` searches every object in the scene, allocating a new array, every frame. Keep a set of enemies instead: add in the enemy’s `Awake` or spawn event and remove in `OnDestroy` or the despawn event (with a Harmony postfix if the game has no events), and iterate that set.
4. Measure, in order: frame times over a few minutes to see the pattern of the stutter; a profile of a stuttering frame to see which code runs; how many entities your mod tracks in that save compared with a new game; memory over time (a growing cache causes periodic garbage collection); and whether the stutter lines up with a periodic task in your mod.

### Chapter 13

1. Compare with a strict function that also compares types. The original `diff` then failed in 13 of 2,000 cases; adding `type(old[key]) is not type(new[key]) or` to the change test fixed it, with 0 failures.
2. The fuzzer found crashes immediately: 1,064 of 3,000 random inputs made `validate` raise, the first an `AttributeError` from calling `.items()` on a list. Checking shapes before contents (top level, sections and entries must be objects; inputs an object; output text) reduced crashes to 0.
3. Run `triage.py` as a subprocess on the stored inputs and compare its output with the expected text; the comparison was `True`. Update the expected file deliberately when the output should change.
4. Run data validation and golden saves in every game-version job, because both depend on the game data; run loader-specific tests in each loader-and-version combination (four jobs); run pure unit tests, property tests and the fuzzer once, because they do not depend on either.

### Chapter 14

1. Before extracting, normalise each name with `casefold()` and refuse duplicates: `README.TXT: same path as Readme.txt on case-insensitive systems`.
2. In the audit’s sandbox all three are absent. `setmetatable` is usually allowed for mods’ own tables (it is needed for object-oriented code), but `getmetatable` on strings must not expose the real library, and `__gc` metamethods should be considered. `coroutine` is generally safe and useful, as long as instruction limits apply inside coroutines. `collectgarbage` should be removed or limited, because a mod can use it to stall the game or observe memory.
3. JSON keeps numbers, strings, booleans, arrays and objects. It cannot hold functions, which `storage` should never contain anyway, and it turns number keys into strings (`{1: "a", 3: "c"}` came back as `{'1': 'a', '3': 'c'}`), so sparse arrays need converting. That is a small loss for removing code execution from save loading.
4. A good plan announces on every channel you control (mod page, repository, community server) that the old key must no longer be trusted, from which date or version; publishes the new public key in those same places, signed with the old key if it is still available; re-signs the current release; and tells players how to verify a download and what to do if they installed anything signed after the loss.

### Chapter 15

1. Compute one hash over every item file’s name and contents (plus a step version) and rebuild `build/index.json` only when it changes:

```
Output
built 2, skipped 0: ['build/items/item1.json', 'build/items/item2.json']
index: rebuilt ['item1', 'item2']
built 0, skipped 2: []
index: up to date
built 1, skipped 2: ['build/items/item3.json']
index: rebuilt ['item1', 'item2', 'item3']
```

2. A good plan describes one area and one quest line finished to release quality, exit criteria an outsider can check (“a new player completes it in under an hour without help; no placeholder assets; saves load across a restart; English and one other language”), and a cut list whose first entries are core to the slice.
3. Key points: contributions are released under a named licence (code under an open source licence, art under a stated Creative Commons or custom licence); every contributor is credited in the credits file and on the mod page; work stays in the project if a contributor leaves; any commercial use requires a new written agreement with every affected contributor.
4. Committed outputs bloat the repository with every rebuild and go stale or conflict when someone forgets to rebuild. Instead, have CI build each change and publish the result as a downloadable artifact or a testing-channel release.

### Chapter 16

These exercises have no single answer. Good answers are specific: real version numbers and durations in the support policy; a consent prompt that names each field sent and where it goes, with a clear “no” option; a governance document that names maintainers per area, a decision rule, a conduct contact and an access review; and a discontinuation notice that states the last supported game version, what still works, where the final download is, and any successor or alternative.

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| Access widener / access transformer | Fabric and NeoForge files that make listed private members of game classes accessible |
| Bootstrap | The step that starts a mod loader before the game’s own code |
| Class loader | The JVM component that finds and defines classes; each loader has its own set |
| Contract test | A test that exercises a public API as a dependant would |
| Data version | An integer stored with saved data that changes when the data’s shape changes |
| Desync | Machines in a lockstep game computing different states |
| Deterministic | Giving the same result from the same inputs, on every machine and every run |
| Endianness | The order of bytes in a multi-byte number |
| Finalizer | A Harmony patch that runs after the original even if it threw |
| Fuzzing | Testing with large numbers of malformed inputs |
| Golden save | A stored save from a released version, used to test loading and migration |
| IL / IL2CPP | .NET intermediate language; Unity’s build mode that converts it to native code |
| Injection point | Where a Mixin injector places its code (`HEAD`, `RETURN`, `INVOKE` and so on) |
| IoStore | Unreal Engine’s container format (`.utoc` and `.ucas` files) |
| Lockstep | A network model where every machine runs the full simulation from shared inputs |
| Mappings | Translations between obfuscated and readable names |
| Migration | Code that upgrades saved data from one data version to the next |
| MixinExtras | A library of chainable Mixin operations, bundled with Fabric Loader and NeoForge |
| Property-based test | A test of a rule against many generated inputs |
| Reverse patch | A Harmony feature that copies an original method into a stub you can call |
| Sandbox | An environment that exposes only an approved API to scripts |
| Semantic versioning | Major.minor.patch versions that signal breaking changes, additions and fixes |
| Signature (digital) | Proof, checkable with a public key, that the holder of a private key approved some data |
| Transpiler | A Harmony patch that rewrites a method’s IL instructions |
| Vertical slice | A small part of a project finished to release quality in every discipline |
| Zip slip | An archive entry whose path escapes the extraction folder |

## Appendix C: Checklists

### Before starting an advanced mod

1. Terms read; code mods allowed; anti-cheat checked in every mode.
2. Established loader and frameworks identified; no second loader.
3. Clean test install per supported version; logs located; `ENVIRONMENT.md` written.
4. Every game name and address you depend on listed in one file.

### Before every release

1. Data validated for every supported game version.
2. Unit, property, contract and fuzz tests pass; golden saves load.
3. Patch report reviewed: every patched method expected, every patch owned.
4. Performance checked against the budget in a large save.
5. Migrations added for every data change; no released migration edited.
6. Release built in CI from a tag; checksums and signature published.
7. Changelog written for players, with save compatibility stated.

### When the game updates

1. Read the developer’s notes; update frameworks first.
2. Run triage (Chapter 3) and the name-dependency check (Chapter 7, 7.6).
3. Run the full test suite and golden saves.
4. Post a status line; release with a clear changelog.

### Security

1. Archives extracted with resolved-path checks, type allow list and limits.
2. Sandbox probe list passes, including shared-metatable probes.
3. No code-executing formats for shared data.
4. Two-factor sign-in everywhere; keys offline; no secrets in the repository.

## Appendix D: Tinkerton 2 Listings

Every listing in this book is complete as printed. This table shows where each piece of Tinkerton 2 appears and what it depends on.

| File | Chapter | Purpose | Needs |
| --- | --- | --- | --- |
| `tpak.py` | 2 (fix in 13.3) | TPAK archive reader and writer | Python 3 |
| `xray.py` | 2 | Hex dump and header decoder | Python 3 |
| `modtool.py`, `triage.py` | 3 | Validator, differ, update triage | Python 3 |
| `launcher.py` and `game/` | 4 | Loader bootstrap in miniature | Python 3 |
| `hooks.py`, `demo.py` | 5 | Harmony-style patcher and the skip-mode demo | Python 3 |
| `GamePlugin.java`, `GameApi.java`, `Game.java`, `LanternsPlugin.java` | 6 | Plugin loader with class loaders and ServiceLoader | Java 21 |
| `modapi.py`, `demo.py` | 8 | Event bus, service registry, deprecation | Python 3 |
| `harness.py`, `demo.py` | 9 | Factorio-style control stage | Python 3, lupa |
| `lockstep.py`, `peers.py` | 10 | Lockstep simulation and desync detection | Python 3 |
| `migrate.py` | 11 | Versioned saves and migrations | Python 3 |
| `perf.py`, `budget.py` | 12 | Profiling, spatial grid, time budget | Python 3 |
| `test_props.py`, `fuzz_tpak.py` | 13 | Property tests and fuzzer | Python 3 |
| `safe_extract.py`, `sandbox_audit.py`, `sign_release.py` | 14 | Safe install, sandbox audit, release signing | Python 3, lupa, cryptography |
| `build.py` | 15 | Incremental content build | Python 3 |

The Java plugin is packaged with its services file: compile the API, game and plugin separately, copy `META-INF/services/tinkerton.api.GamePlugin` into the plugin’s output folder, and build the jar with `jar cf plugins/lanterns.jar .` from that folder. Run with `java -cp out/api:out/game tinkerton.game.Game plugins`.

## Appendix E: Resources

Official documentation is the source of truth for the version you mod. Search for these by name:

- **Harmony** documentation and wiki (pardeike/Harmony) and **HarmonyX** wiki (BepInEx), including its page on prefix changes.
- **BepInEx** and **MelonLoader** documentation; **Il2CppInterop** for IL2CPP games.
- **Fabric** documentation (including the guide to migrating mappings), **Mixin** wiki, **MixinExtras** wiki, and **NeoForge** documentation.
- **Factorio** Lua API documentation, especially the data lifecycle, `storage`, `on_load` and migrations pages.
- **UE4SS** documentation for Unreal Engine games.
- **Kaitai Struct** user guide and format gallery; **ImHex** pattern language documentation.
- **Python** documentation for `struct`, `zipfile`, `importlib`, `unittest` and `cProfile`; **Hypothesis** for property-based testing.
- **minisign** and **Sigstore** for signing releases.

Related books in this library: *Modding Games*, *The Lua Handbook*, *Advanced Lua*, *Unity and C#*, *Game Programming Fundamentals*, *Data Structures and Algorithms*, *Git, the Command Line and Developer Tools*, and the cyber security books for Chapter 14’s topics in more depth.

## Appendix F: What Was and Was Not Run

| Code | Run? | How |
| --- | --- | --- |
| Every Python listing and every Python exercise solution | Yes | Python 3.13 on Linux; outputs shown are what it printed (profiling paths shortened) |
| Lua in Chapters 9 and 14 and their solutions | Yes | Lua 5.4 through lupa 2.9, in the book’s harness |
| Java plugin loader (Chapter 6) and its solution | Yes | Java 21 (javac, jar, java) |
| Harmony, BepInEx, tModLoader and other C# listings | No | No .NET runtime or game available; follows current documentation |
| Fabric mixins (Chapter 6) | No | Needs Minecraft and the Fabric toolchain |
| UE4SS Lua (Chapter 7) | No | Needs an Unreal game with UE4SS |
| Kaitai Struct description (Chapter 2) | No | The Kaitai compiler was not available |
| GitHub Actions workflow (Chapter 13) | No | Runs only on GitHub |

Two bugs in this book’s own code were found by its own tools and are shown, with their fixes, where they were found: the TPAK reader’s unchecked UTF-8 decoding (Chapter 13) and the sandbox’s shared string metatable (Chapter 14). Facts about tools and versions were checked against official sources in December 2026.
