# Chapter 8: Content-Addressed Distribution and Delta Updates


A popular large mod is downloaded far more often than it is changed. A 2 GB overhaul that fixes one script and one texture should not make a million players download 2 GB again. Mod repositories and launchers that handle large mods well use three ideas together: **content addressing**, where every piece of data is named by its hash; **chunking**, where files are split so unchanged parts can be reused; and **signed manifests**, so a launcher can trust a list of hashes that came from a mirror it does not trust. This chapter builds all three and measures the difference.

## 8.1 Naming data by its hash

In a content-addressed store, a chunk of bytes is stored and fetched under its SHA-256 hash. Three useful properties follow at once.

- **Deduplication is automatic.** Two mods, or two versions of one mod, that contain the same chunk store it once.
- **Integrity is built in.** A launcher that receives a chunk recomputes its hash. If it does not match the name it asked for, the chunk is corrupt or tampered with, whichever mirror sent it.
- **Caching is safe forever.** A chunk's name can never refer to different bytes, so caches and mirrors never need to be invalidated.

A mod version is then described by a **manifest**: a list of the hashes of its chunks, in order. Updating means fetching the new manifest and downloading only the chunks you do not already have.

## 8.2 Why fixed-size chunks fail

The obvious way to chunk a file is every 4 KB. That works until someone inserts bytes. Insert 300 bytes near the start of an archive and every 4 KB boundary after the insertion shifts by 300 bytes, so every chunk after it has new contents and a new hash. Almost the whole file must be downloaded again.

The rsync algorithm, described by Andrew Tridgell and Paul Mackerras of the Australian National University, solved this for synchronising two copies of a file by finding parts of the source that already appear anywhere in the destination and sending only the parts that cannot be matched. Content-defined chunking takes a related idea and applies it to storage: choose chunk boundaries based on the *content*, so that a boundary moves with the bytes around it.

## 8.3 Content-defined chunking

A content-defined chunker slides a rolling hash over the data, one byte at a time, and cuts a chunk wherever the hash matches a pattern, for example where certain bits are all zero. If a pattern has a one-in-4,096 chance of matching, chunks average about 4 KB. An insertion changes the hash only near the inserted bytes, so the boundaries after it reappear in the same places relative to the content, and only the chunks around the edit change.

The Gear hash makes the rolling step very cheap: shift the hash left by one bit and add a random 64-bit number chosen by the incoming byte. Because each shift pushes old bits off the top, the hash depends only on roughly the last 64 bytes. FastCDC, by Wen Xia and colleagues at USENIX ATC 2016, builds on Gear-based chunking, adds a simpler and stronger cut-point test, skips checks below a minimum chunk size, and normalises chunk sizes. Its authors report about ten times the speed of the best open-source Rabin-based chunking with nearly the same deduplication.

Tinkerton 3's chunker uses Gear with a minimum and maximum size. It tests the hash's *top* bits, because after a shift-and-add the top bits depend on the most bytes of history.

```python
"""Content-defined chunking, chunk manifests, delta updates and signatures.

Chunk boundaries come from the content itself (a rolling 'gear' hash), so
inserting bytes near the start of a file moves only the chunks around the
edit, not every chunk after it, as fixed-size chunks would.
"""
import hashlib
import json
import random

_rng = random.Random(2026)                 # fixed table: everyone must agree on it
GEAR = [_rng.getrandbits(64) for _ in range(256)]
MASK64 = (1 << 64) - 1


def chunk_cdc(data, avg_bits=12, min_size=1024, max_size=16384):
    """Split bytes into chunks averaging about 2**avg_bits bytes."""
    mask = ((1 << avg_bits) - 1) << (64 - avg_bits)   # test the hash's top bits
    chunks, start, h = [], 0, 0
    for i, byte in enumerate(data):
        h = ((h << 1) + GEAR[byte]) & MASK64
        size = i - start + 1
        if size < min_size:
            continue
        if (h & mask) == 0 or size >= max_size:
            chunks.append(data[start:i + 1])
            start, h = i + 1, 0
    if start < len(data):
        chunks.append(data[start:])
    return chunks


def chunk_fixed(data, size=4096):
    return [data[i:i + size] for i in range(0, len(data), size)]


def manifest(name, version, chunks):
    return {"name": name, "version": version,
            "size": sum(len(c) for c in chunks),
            "chunks": [hashlib.sha256(c).hexdigest() for c in chunks]}


def plan_update(have_chunks, new_manifest, sizes):
    """Which chunks must be downloaded, given the chunk hashes already held."""
    need = [h for h in dict.fromkeys(new_manifest["chunks"]) if h not in have_chunks]
    return need, sum(sizes[h] for h in need)


def canonical(obj):
    """Bytes to sign: the same manifest always gives the same bytes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
```

The Gear table comes from a seeded random generator, so every launcher and every server computes identical boundaries. If two programs used different tables, they would chunk the same file differently and deduplication would fail silently. In a real system, publish the table, or its seed and generator, as part of the format.

## 8.4 Measuring the difference

The test below makes a 2 MB archive, then a second version with 300 bytes inserted near the start and a 5 KB block changed further on, and asks how much each chunking scheme must download. It then signs the manifest.

```python
import sys, random, hashlib; sys.path.insert(0, "..")
from tinkerton3.cdc import chunk_cdc, chunk_fixed, manifest, plan_update, canonical
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

rng = random.Random(7)
# Version 1 of a mod archive: 2 MB of mixed content.
v1 = bytes(rng.getrandbits(8) for _ in range(2_000_000))
# Version 2: 300 bytes inserted near the start, and a 5 KB block changed later.
v2 = v1[:10_000] + b"N" * 300 + v1[10_000:1_200_000] + b"Z" * 5_000 + v1[1_205_000:]

for label, chunker in (("fixed 4 KB", chunk_fixed), ("content-defined", chunk_cdc)):
    c1, c2 = chunker(v1), chunker(v2)
    have = {hashlib.sha256(c).hexdigest() for c in c1}
    sizes = {hashlib.sha256(c).hexdigest(): len(c) for c in c2}
    need, nbytes = plan_update(have, manifest("bigmod", "2.0.0", c2), sizes)
    print(f"{label:16} chunks={len(c2):4}  avg={len(v2)//len(c2):5} B  "
          f"download {len(need):3} chunks = {nbytes/1e3:7.1f} KB of {len(v2)/1e3:.0f} KB")

# The author signs the manifest; the launcher checks it before trusting hashes.
key = Ed25519PrivateKey.generate()
public = key.public_key()
m = manifest("bigmod", "2.0.0", chunk_cdc(v2))
sig = key.sign(canonical(m))
public.verify(sig, canonical(m))
print("signature ok, manifest lists", len(m["chunks"]), "chunks")
m["chunks"][3] = hashlib.sha256(b"malware").hexdigest()
try:
    public.verify(sig, canonical(m))
except InvalidSignature:
    print("tampered manifest rejected")
```

```
Output
fixed 4 KB       chunks= 489  avg= 4090 B  download 487 chunks =  1992.1 KB of 2000 KB
content-defined  chunks= 376  avg= 5319 B  download   3 chunks =    38.9 KB of 2000 KB
signature ok, manifest lists 376 chunks
tampered manifest rejected
```

The difference is not subtle. With fixed chunks, the 300-byte insertion shifted every later boundary, so 487 of 489 chunks changed and the update cost almost the whole file. With content-defined chunks, only the three chunks around the two edits changed, about 39 KB, or 2 percent of the file.

The average chunk is 5.3 KB rather than 4 KB because of the minimum size: no cut is allowed in the first 1,024 bytes of a chunk, and only after that does the one-in-4,096 test begin. FastCDC's normalised chunking narrows that spread, and Exercise 8.2 explores the trade-off.

## 8.5 Signed manifests

Hashes protect chunks, but only if the manifest that lists them is genuine. A mirror that can swap the manifest can swap everything. So the mod author signs the manifest, and the launcher checks the signature against the author's public key before trusting a single hash. The example uses Ed25519, specified in RFC 8032 by Simon Josefsson and Ilari Liusvaara in January 2017, whose public keys are 32 bytes and signatures 64 bytes, small enough to put in a mod's listing page.

Two details matter in practice.

- **Sign canonical bytes.** JSON can encode the same object in many ways. `canonical` sorts keys and removes spaces so that the signer and verifier hash identical bytes.
- **Pin the key on first install.** The launcher records the author's key the first time it installs a mod and refuses a later update signed by a different key unless the player confirms. That stops a hijacked account from pushing a malicious update silently. The second book (14.5) discussed key handling for authors; this is the launcher's side.

## 8.6 Designing a mod repository

Put together, a repository has a small number of parts.

| Part | Holds | Changes |
| --- | --- | --- |
| Chunk store | Chunks named by SHA-256 | Only grows; old chunks can be removed when no manifest uses them |
| Manifests | One per mod version: chunk list, size, signature | One new file per release |
| Index | Mod names, versions, dependencies, authors' keys | Updated on every release; served often |
| Mirrors | Copies of the chunk store | Can be untrusted, because chunks verify themselves |

The index is what the resolver of Chapter 3 reads. Keep it small and cacheable, and sign it too, or a hostile mirror could hide a security update by serving an old index.

## Exercises

1. Write `assemble(manifest, store)` that rebuilds a file from a manifest and a dictionary of chunks, verifying each chunk's hash and raising an error that names the first bad chunk.
2. Run the chunker with `min_size` of 256, 1,024 and 2,048 bytes on the same two versions. Record the number of chunks, the average size and the download size for each, and explain the trade-off.
3. Add key pinning: a `Launcher` class that stores the first public key it sees for each mod name, verifies later manifests against it, and raises an error when a manifest is signed with a different key.
