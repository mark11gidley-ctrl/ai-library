# Chapter 14: Security for Mod Authors and Loader Makers


Mods are code and data from strangers, installed by people who trust them. That makes the modding ecosystem a target: malicious uploads, stolen modder accounts, poisoned archives, hostile saves and servers. This chapter is defensive. It shows how to install archives safely, how to audit a script sandbox, why some file formats must never be loaded from untrusted sources, and how to sign releases so players can tell yours from a forgery. Two of its examples find real weaknesses in code from earlier chapters.

## 14.1 The threat model

| Threat | How it reaches players | Defence |
| --- | --- | --- |
| A malicious mod | Uploaded to a mod site, often copying a popular mod's name | Sandboxed scripting, site moderation, signed releases, players installing only from trusted pages |
| A stolen modder account | An attacker publishes an update to a trusted mod | Two-factor sign-in, signing keys kept separately from site accounts, CI-built releases |
| A poisoned archive | A mod zip whose paths escape the mod folder | Safe extraction (14.2) |
| A hostile save, map or blueprint | Shared files that the game or a mod interprets | Data-only parsers; no code in data (14.4) |
| A hostile server | Servers that send mods, scripts or files to joining players | Sandboxes for downloaded scripts; never run downloaded native code |
| A careless mod | Leaked API keys, unannounced data collection, auto-updaters | The habits in 14.6 |

## 14.2 Installing archives safely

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

## 14.3 Auditing a sandbox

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

## 14.4 Never load code disguised as data

Some formats run code while loading: Python's `pickle`, .NET's `BinaryFormatter`, Java serialisation of arbitrary classes, YAML loaders that construct arbitrary objects, and Lua chunks used as data files. A save, map or blueprint loaded with one of these is a program written by whoever shared the file.

This book's own Lua harness (Chapter 9) restores `storage` by executing `"return " .. saved`. That is acceptable there, because the harness only ever loads saves it wrote itself. A real game must never do it with saves players share. Use a data-only format (JSON, a binary format with a strict parser like TPAK's), or at minimum load Lua data in text mode, in an empty environment, with instruction limits. Factorio, for example, uses its own binary serialisation for saves rather than executing them as code.

## 14.5 Signing releases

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

## 14.6 Habits for every mod author

1. **Two-factor sign-in on every account** that can publish your mod: mod sites, Git hosting, CI.
2. **Build releases in CI from tagged source**, so what players download matches what anyone can read.
3. **Pin and review dependencies.** A library you bundle is code you ship.
4. **Never ship secrets.** An API key in a mod is public the moment you upload it.
5. **No data collection without consent.** No analytics, no phone-home, no update checks unless the player switches them on, and say exactly what is sent.
6. **No self-updaters that download and run code.** Let the platform's mod manager update your mod.
7. **Treat reports seriously.** If someone reports a security problem in your mod, thank them, fix it quickly, and tell players what to do (Chapter 1, 1.4).

## Exercises

1. Windows treats `Readme.txt` and `README.TXT` as the same file. Extend `safe_extract` to refuse archives containing two entries whose paths differ only by case.
2. Add probes to the sandbox audit for `setmetatable`, `coroutine` and `collectgarbage`. For each, decide whether a mod sandbox should allow it, and why.
3. Change the Chapter 9 harness so `storage` is saved and loaded as JSON instead of executable Lua. What can `storage` no longer hold, and is that a loss?
4. Write a key-loss plan for a popular mod in under 150 words: what you announce, where, and how players verify future releases.
