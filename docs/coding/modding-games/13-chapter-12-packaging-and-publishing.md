# Chapter 12: Packaging and Publishing


A mod is not finished until strangers can install it, understand it and trust it. This chapter covers what goes into a release, how to build releases reliably with a script, how to write a mod page that answers questions before they are asked, and how the main publishing platforms differ.

## 12.1 What goes into a release

Ship exactly what the game loads, plus three small text files:

- **The mod files** the game needs, in the folder structure it expects.
- **A licence** (Chapter 2), so others know what they may do with your work.
- **A readme** or description file: what the mod does, requirements, credits.
- **A changelog,** newest version first, in the format the platform shows (Factorio’s in-game browser parses `changelog.txt` with strict rules).

Leave out source art, editor project files, test saves, logs, `.git` folders and anything with personal paths or names in it. Every extra file is a download cost for players, and some (old builds, debug DLLs) cause real bugs.

## 12.2 Build releases with a script

Zipping a folder by hand works until the day you forget a file or include a 300 MB Blender project. A packaging script makes every release identical and checked. This one is written for Factorio’s rules, and adapts easily to other games:

```python
"""Package a Factorio-style mod folder into a release zip, with checks.

Usage: python3 pack_mod.py path/to/mod-folder [output-dir]
Checks info.json, refuses to overwrite a released version, leaves out
work files, and prints the zip's SHA-256 so you can verify uploads.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

EXCLUDE_DIRS = {".git", ".vscode", ".idea", "__pycache__", "src-art"}
EXCLUDE_SUFFIXES = {".psd", ".kra", ".blend", ".blend1", ".xcf", ".zip", ".log"}
REQUIRED = ("name", "version", "title", "author", "factorio_version")


def check_info(folder):
    info = json.loads((folder / "info.json").read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if k not in info]
    if missing:
        raise SystemExit(f"info.json is missing: {', '.join(missing)}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", info["version"]):
        raise SystemExit("version must look like 1.2.3")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", info["name"]):
        raise SystemExit("name may use only letters, digits, - and _")
    return info


def files_to_ship(folder):
    for path in sorted(folder.rglob("*")):
        rel = path.relative_to(folder)
        if path.is_dir() or EXCLUDE_DIRS & set(rel.parts):
            continue
        if path.suffix.lower() in EXCLUDE_SUFFIXES or path.name.startswith("."):
            continue
        yield path, rel


def pack(folder, out_dir):
    info = check_info(folder)
    stem = f"{info['name']}_{info['version']}"
    target = out_dir / f"{stem}.zip"
    if target.exists():
        raise SystemExit(f"{target.name} already exists: bump the version first")
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for path, rel in files_to_ship(folder):
            z.write(path, f"{stem}/{rel.as_posix()}")   # forward slashes on every OS
            count += 1
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"wrote {target.name}: {count} files, {target.stat().st_size} bytes")
    print(f"sha256 {digest}")
    return target


if __name__ == "__main__":
    src = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.parent / "dist"
    pack(src, out)
```

Run on the Chapter 10 mod (with a stray `notes.psd` in the folder to prove the filter works), it produced a zip with these nine files and nothing else:

```text
reinforced-gears_1.0.0/changelog.txt
reinforced-gears_1.0.0/control.lua
reinforced-gears_1.0.0/data-updates.lua
reinforced-gears_1.0.0/data.lua
reinforced-gears_1.0.0/graphics/icons/reinforced-gear.png
reinforced-gears_1.0.0/info.json
reinforced-gears_1.0.0/locale/en/locale.cfg
reinforced-gears_1.0.0/settings.lua
reinforced-gears_1.0.0/thumbnail.png
```

Two details prevent common failures. Zip entries always use forward slashes, because a zip built on Windows with backslashes can fail to load on Linux servers. And the script refuses to rebuild a version that already exists, which enforces the rule that a published version number never points at two different files.

The printed SHA-256 checksum is a fingerprint of the exact file. Publish it in your release notes; players and server owners can confirm that the file they downloaded is the one you built.

## 12.3 Automate it

Once the build is a script, a continuous integration (CI) service can run your tests and build the zip on every change. A GitHub Actions workflow that runs the Tinkerton tests on every push and builds a release zip whenever you push a version tag (not run; save it as `.github/workflows/release.yml` and adjust paths):

```yaml
# not run: GitHub Actions workflow
name: test-and-package
on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Unit tests
        run: python -m unittest discover -s tinkerton -v
      - name: Validate JSON
        run: find . -name "*.json" -print0 | xargs -0 -n1 python -m json.tool > /dev/null
      - name: Package
        if: startsWith(github.ref, 'refs/tags/v')
        run: python tools/pack_mod.py reinforced-gears dist
      - uses: actions/upload-artifact@v4
        if: startsWith(github.ref, 'refs/tags/v')
        with:
          name: release-zip
          path: dist/*.zip
```

Several platforms (Modrinth, CurseForge and the Factorio Mod Portal among them) offer upload APIs, so a workflow can also publish the zip. Keep API tokens in the CI service’s encrypted secrets, never in the repository.

## 12.4 The mod page

Your mod page is your mod’s front door, its manual and its support desk. A page that answers the common questions prevents most support requests. Include, in this order:

1. **A one-sentence summary** that says what the mod does in plain words.
2. **Screenshots or a short GIF** of the main feature. Most players decide here.
3. **Features,** as a short list.
4. **Requirements:** game version, required frameworks and mods, with links.
5. **Installation,** especially if anything differs from the platform’s normal process.
6. **Compatibility:** known conflicts, mods it works well with, multiplayer support, whether it is safe to add to or remove from a save.
7. **Settings** and what each one does.
8. **Known issues,** honestly.
9. **Changelog,** or a link to it.
10. **Credits and permissions:** who helped, which assets you used with permission, and what others may do with your work.
11. **How to report a bug,** with the template from Chapter 11.

## 12.5 Where to publish

| Platform | Games | What to know |
| --- | --- | --- |
| Nexus Mods | Thousands, strongest for Bethesda games, Stardew Valley, Baldur’s Gate 3, Cyberpunk 2077 | Free; detailed permission settings; Vortex manager and collections; an author rewards programme |
| Steam Workshop | Games that integrate it (RimWorld, Garry’s Mod, Cities: Skylines, tModLoader and many more) | One-click subscription and automatic updates; uploaded through the game or its tools; you must accept the Workshop legal agreement |
| CurseForge | Minecraft, World of Warcraft and many others | Large audience; a creator rewards programme; upload API |
| Modrinth | Minecraft (Java mods, plugins, resource packs, data packs, shaders, modpacks) | Open source platform; review before listing; shares revenue with creators; upload API |
| Factorio Mod Portal | Factorio | The only source the in-game browser uses; upload API |
| Thunderstore | Many Unity and Unreal games without official support | Mod manager integration; packages declare dependencies |
| Paradox Mods | Paradox games, Cities: Skylines II | Cross-platform; the only official channel for Cities: Skylines II |
| Bethesda Creations | Skyrim, Fallout 4, Starfield | Console support; free mods and paid Verified Creator content |

Publish where the game’s players already look. Publishing on two platforms doubles your reach, and also your support load; keep version numbers and changelogs identical across both.

## 12.6 Releasing well

- Release when you can be around for a day or two to answer the first bug reports.
- Ship a small fix release quickly when an early bug appears; players forgive bugs that are fixed fast.
- Never delete a published version that players depend on without warning, because it breaks their saves and modpacks.
- Announce breaking changes in the changelog and the mod description before you ship them.

## Exercises

1. Adapt `pack_mod.py` for a Stardew Valley content pack: read `manifest.json` instead of `info.json`, require `Name`, `Author`, `Version`, `UniqueID` and `ContentPackFor`, and name the zip `Name-Version.zip`.
2. Add a check to `pack_mod.py` that fails the build if `changelog.txt` does not mention the version being packaged.
3. Write the mod page for Reinforced Gears using the eleven parts in Section 12.4. Keep the summary under 25 words.
