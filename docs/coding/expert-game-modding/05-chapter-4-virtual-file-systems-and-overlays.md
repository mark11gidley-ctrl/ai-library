# Chapter 4: Virtual File Systems and Overlays


The oldest way to install a mod is to copy its files over the game’s files. It is also the worst: the original files are gone, two mods silently overwrite each other, uninstalling means reinstalling the game, and nobody can tell which mod a file came from. Expert mod managers and moddable engines instead build a **virtual file system** (VFS): the game sees one folder, but it is assembled on the fly from the untouched install and a stack of mod folders. This chapter builds one and explains the design choices behind it.

## 4.1 Layers, priority and the overwrite folder

A layered VFS has three kinds of layer, from lowest to highest priority.

1. **The base layer:** the game install, read-only.
2. **Mod layers:** one per mod, read-only, in load order. A higher layer’s file hides a lower layer’s file at the same path.
3. **The overwrite layer:** the only writable layer. Anything the game writes, such as logs, settings and generated caches, lands here instead of in the install or in a mod’s folder.

This is the same design as Linux’s overlay filesystem, which unions a read-only lower directory with a writable upper one. Its documentation describes the two mechanisms every overlay needs. A **whiteout** records in an upper layer that a name has been deleted, so the lower file stays on disk but disappears from view; overlayfs uses a special character device or a zero-size file with an extended attribute for this. **Copy-up** happens when a lower file is opened for writing: the file is first copied to the upper layer, then changed there.

On Windows, Mod Organizer 2 does the same job with usvfs, a library that, in its own description, uses API hooking to fool file access functions into opening files that are really somewhere else, with the links visible only to the processes it starts. That is why Mod Organizer can run a game with hundreds of mods while the game folder stays clean. Tinkerton 3’s VFS is simpler: the game calls the VFS directly, as a game designed for modding would.

## 4.2 Paths are harder than they look

Games and their mods disagree about paths in three ways, and a VFS must settle all three before the first lookup.

- **Separators.** Windows-made mods use backslashes. Normalise to forward slashes.
- **Case.** Windows and macOS file systems usually ignore case; Linux does not. A mod that ships `Textures/Grass.png` must replace the game’s `textures/grass.png` on every system. Normalise case with `casefold()`, which handles more than English, and refuse a single layer that contains two files differing only in case, because one of them is unreachable.
- **Escapes.** A path containing `..` can climb out of the game folder. A VFS must refuse it, for safety as well as correctness (second book, 14.2).

## 4.3 Tinkerton 3’s VFS

```python
"""A layered virtual file system: the base game at the bottom, mods above it,
and a writable overwrite layer on top. Nothing on disk is ever changed except
the overwrite layer."""
import os
import posixpath
import shutil

WHITEOUT = ".delete"          # a file "foo.txt.delete" hides "foo.txt" below


def normalize(path):
    """Game-style path: forward slashes, case-insensitive, no escaping the root."""
    p = path.replace("\\", "/")
    parts = []
    for part in p.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            raise ValueError(f"path escapes the game folder: {path!r}")
        parts.append(part)
    return "/".join(parts).casefold()


class Layer:
    def __init__(self, name, root, writable=False):
        self.name, self.root, self.writable = name, root, writable

    def scan(self):
        """{normalized path: real path} for every file, plus whiteouts."""
        files, whiteouts = {}, set()
        for dirpath, _, names in os.walk(self.root):
            for n in names:
                real = os.path.join(dirpath, n)
                rel = os.path.relpath(real, self.root).replace(os.sep, "/")
                if rel.endswith(WHITEOUT):
                    whiteouts.add(normalize(rel[: -len(WHITEOUT)]))
                else:
                    key = normalize(rel)
                    if key in files:
                        raise ValueError(f"{self.name}: two files differ only in case: {rel}")
                    files[key] = real
        return files, whiteouts


class VFS:
    def __init__(self, layers):
        self.layers = layers              # lowest priority first
        self.rebuild()

    def rebuild(self):
        self.table = {}                   # path -> (layer, real path)
        self.history = {}                 # path -> [layer names, low to high]
        for layer in self.layers:
            files, whiteouts = layer.scan()
            for key in whiteouts:
                self.table.pop(key, None)
                self.history.setdefault(key, []).append(f"{layer.name} (deleted)")
            for key, real in files.items():
                self.table[key] = (layer, real)
                self.history.setdefault(key, []).append(layer.name)

    def open(self, path, mode="r"):
        key = normalize(path)
        if any(c in mode for c in "wa+"):
            return self._open_for_write(key, mode)
        if key not in self.table:
            raise FileNotFoundError(path)
        return open(self.table[key][1], mode)

    def _open_for_write(self, key, mode):
        top = self.layers[-1]
        if not top.writable:
            raise PermissionError("no writable layer")
        dest = os.path.join(top.root, *key.split("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        # Copy-on-write: appending to a lower file copies it up first.
        if "a" in mode and key in self.table and self.table[key][0] is not top:
            shutil.copyfile(self.table[key][1], dest)
        f = open(dest, mode)
        self.table[key] = (top, dest)
        self.history.setdefault(key, []).append(top.name)
        return f

    def listdir(self, path=""):
        prefix = normalize(path)
        prefix = prefix + "/" if prefix else ""
        names = {k[len(prefix):].split("/")[0] for k in self.table if k.startswith(prefix)}
        return sorted(names)

    def provider(self, path):
        return self.table[normalize(path)][0].name

    def conflicts(self):
        """Files that more than one layer provides, with the winner last."""
        return {k: v for k, v in sorted(self.history.items()) if len(v) > 1}
```

Three design decisions are worth naming.

- **Build a table once, look up in constant time.** `rebuild` walks every layer and records the winner for every path. Lookups during play are dictionary reads. Rebuild only when the mod list changes.
- **Whiteouts are ordinary files.** Overlayfs needs special device files because it is part of the kernel. A mod platform can use a naming convention, here `name.delete`, that any mod author can create in a zip.
- **History, not just winners.** `history` keeps every layer that provided each path, which turns a support question (“why is my grass purple?”) into a one-line lookup.

## 4.4 The VFS at work

```python
import sys, os, tempfile; sys.path.insert(0, "..")
from tinkerton3.vfs import VFS, Layer, normalize

def make(root, files):
    for rel, text in files.items():
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)

tmp = tempfile.mkdtemp()
base, hd, ui, over = (os.path.join(tmp, n) for n in ("base", "hd_textures", "better_ui", "overwrite"))
make(base, {"Textures/Grass.png": "base grass", "Textures/Rock.png": "base rock",
            "ui/menu.xml": "<menu/>", "ui/intro_video.txt": "long intro"})
make(hd, {"textures/grass.PNG": "HD grass", "textures/rock.png": "HD rock"})
make(ui, {"UI/Menu.xml": "<menu style='compact'/>", "ui/intro_video.txt.delete": ""})
os.makedirs(over)

vfs = VFS([Layer("base", base), Layer("hd_textures", hd),
           Layer("better_ui", ui), Layer("overwrite", over, writable=True)])

print(vfs.open("textures\\GRASS.png").read(), "<- from", vfs.provider("Textures/Grass.png"))
print(vfs.open("ui/menu.xml").read(), "<- from", vfs.provider("ui/menu.xml"))
print("ui/ contains:", vfs.listdir("ui"))
with vfs.open("logs/session.txt", "w") as f:
    f.write("started\n")
print("log written to:", vfs.provider("logs/session.txt"))
print("base folder untouched:", sorted(os.listdir(base)))
for path, layers in vfs.conflicts().items():
    print(f"{path}: {' -> '.join(layers)}")
try:
    normalize("../../Windows/system.ini")
except ValueError as e:
    print("refused:", e)
```

```
Output
HD grass <- from hd_textures
<menu style='compact'/> <- from better_ui
ui/ contains: ['menu.xml']
log written to: overwrite
base folder untouched: ['Textures', 'ui']
textures/grass.png: base -> hd_textures
textures/rock.png: base -> hd_textures
ui/intro_video.txt: base -> better_ui (deleted)
ui/menu.xml: base -> better_ui
refused: path escapes the game folder: '../../Windows/system.ini'
```

The game asked for `textures\GRASS.png` with Windows separators and the wrong case and still got the HD mod’s `grass.PNG`. The UI mod deleted the intro video without touching the base folder, so disabling the mod brings it back. The log went to the overwrite layer. The conflict report is exactly what a mod manager shows in its “conflicts” tab.

## 4.5 Directories, archives and speed

A real VFS needs three more features, each a natural extension of the table.

- **Opaque directories.** Sometimes a mod wants to replace a whole folder, not overlay it, for example a total conversion’s `maps/`. Overlayfs marks such a directory opaque with an extended attribute. A mod platform can use a marker file such as `maps/.opaque`, and `rebuild` then drops every lower entry under that prefix.
- **Archive layers.** Most mods arrive as zip files. Mounting the zip directly, with a layer whose `scan` lists the archive’s entries and whose `open` reads from it, saves disk space and installation time. The second book’s TPAK reader (Chapter 2) is exactly such a layer.
- **Indexing cost.** Walking fifty mod folders with tens of thousands of files takes noticeable time. Cache each layer’s scan with the folder’s modification times, or with the archive’s hash, and rescan only layers that changed.

## 4.6 What a VFS cannot fix

A VFS resolves *file* conflicts. It cannot merge two mods that each changed half of the same file: one wins and the other’s changes vanish. That is the case for game data such as item tables, which Chapter 5 handles by patching structured data instead of replacing files. A good platform uses both: the VFS for assets that cannot be merged, like textures and sounds, and patches for data that can.

## Exercises

1. Implement opaque directories: a marker file `.opaque` in a directory hides every file below that directory in lower layers. Test it with a mod that replaces a whole `maps/` folder.
2. Write a `ZipLayer` class with the same `scan` interface that reads a zip archive with Python’s `zipfile` module, and make `VFS.open` read from it for that layer.
3. Write `explain(vfs, path)` that prints, for one path, every layer that provides it, which one wins, and whether any layer deletes it, in a form a player can paste into a support request.
