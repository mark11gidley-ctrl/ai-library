# Chapter 2: Reading and Writing Binary Formats


Games keep most of their data in binary files: archives, saves, meshes, maps and compiled scripts. When a game has no official tools for a format, the community writes readers and writers for it, and those tools become the foundation every other mod builds on. This chapter teaches you to read a binary layout, write a correct and defensive parser, and describe a format so others can use it. The worked example is TPAK, Tinkerton 2’s archive format, so everything can be run and checked.

Apply these skills to formats you are allowed to study (Chapter 1, 1.3): your own formats, open formats, and game formats whose licence and community practice allow it. Never publish a game’s extracted files.

## 2.1 Bytes, integers and endianness

A binary file is a sequence of bytes. A format gives those bytes meaning: these four bytes are a magic number, the next two are a version, the next eight are an offset. Three facts decide how bytes become numbers.

1. **Width.** An integer takes 1, 2, 4 or 8 bytes (8, 16, 32 or 64 bits). A 16-bit unsigned integer holds 0 to 65,535.
2. **Signedness.** A signed integer uses two’s complement, so the byte `ff` is 255 unsigned but -1 signed.
3. **Byte order (endianness).** In little-endian order the least significant byte comes first, so the 32-bit number 88 is stored as `58 00 00 00`. Big-endian stores `00 00 00 58`. PCs, consoles of the last two decades and phones are little-endian, so most game formats are too; network protocols and some older or Java-derived formats are big-endian.

Floats are almost always IEEE 754: 4 bytes for single precision, 8 for double. Strings are usually stored either with a length prefix (a 1, 2 or 4-byte count, then the bytes) or terminated by a zero byte. Text is usually UTF-8, but older games use code pages or UTF-16, so check.

## 2.2 Python’s struct module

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

## 2.3 Common layout patterns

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

## 2.4 Exploring a file methodically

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

## 2.5 A reader and writer: TPAK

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

## 2.6 Defensive parsing

A parser for mod files reads data written by strangers. Assume every number in the file could be wrong, by accident or on purpose.

1. **Check every length and offset against the file size** before you use it. `read_index` refuses an index offset outside the file and any entry whose data would run into the index.
2. **Bound decompression.** A few kilobytes of zlib data can inflate to gigabytes (a decompression bomb). `read_entry` asks zlib for at most one byte more than the stated size, and refuses the entry if there is more to come.
3. **Verify checksums** after decompression, so corruption is reported with a clear message instead of turning into strange game behaviour.
4. **Never trust names.** An entry called `../../startup/run.bat` would escape the folder you extract into. Chapter 14 covers safe extraction in depth.
5. **Fail with a reason.** `PakError("index truncated")` is a bug report a player can paste; a Python traceback is not.
6. **Never use unsafe deserialisers on untrusted data.** Formats like Python’s `pickle` or .NET’s `BinaryFormatter` can run code while loading. Parse explicitly, field by field.

Even with all six habits, the reader above still has one bug that lets a malformed archive raise something other than `PakError`. Chapter 13’s fuzzer finds it in seconds; see whether you can spot it first.

## 2.7 Describing a format declaratively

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

## 2.8 Round-trip testing

The test that matters most for any reader and writer is the round trip: read a file, write it back, and confirm the result is identical, byte for byte where the format allows, or value for value where it does not. Run it on every sample file you have, including the oldest and strangest. Add a second test that writes the same data twice and compares the outputs, so your tool produces reproducible files. Reproducible output makes diffs meaningful and lets players confirm that a download matches your published checksum.

## Exercises

1. Write `extract(pak_path, out_dir)` that writes every TPAK entry to a file under `out_dir`, and refuses to write outside `out_dir` even if `safe_name` were removed.
2. Generate a WAV file with Python’s `wave` module, then parse its RIFF chunks yourself with `struct`: print each chunk’s tag and length, and decode the channels, sample rate and bits per sample from the ` fmt  ` chunk.
3. Add version 2 to TPAK: each entry’s data starts at a multiple of 16 bytes, padded with zero bytes. The reader must still read version 1 files.
4. `read_index` checks that `off + stored <= index_offset`. Describe what a hostile archive could do if that check were missing.
