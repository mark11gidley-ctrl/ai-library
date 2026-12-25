# Chapter 12: Source Ports and Engine Reimplementations


Some modding projects outgrow the game’s engine entirely. A **source port** takes an engine whose source code has been released and carries it forward: new platforms, fixed bugs, modern graphics. An **engine reimplementation** writes a new engine from scratch that runs the original game’s data. Both keep old games alive long after their publishers stop supporting them, and both become modding platforms in their own right. They are also the expert projects with the most legal care to take, which is why this chapter starts there.

## 12.1 Three kinds of engine-level project

| Kind | Starting point | Example | What players supply |
| --- | --- | --- | --- |
| Source port | Engine source released under an open licence | ioquake3, built on id Tech 3’s source | The original game data, unless the project ships free replacement content |
| Reimplementation | Nothing but the game’s behaviour and data formats | OpenMW for Morrowind; OpenRA for early Westwood strategy games | The original game data |
| Decompilation project | The game’s compiled code, translated back to source | Various fan projects | The original game data |

id Tech 3, the engine of Quake III Arena, had its source released under the GNU General Public License on August 19, 2005, and the repository id Software published is under GPL-2.0. ioquake3 is a community project that builds on that release, fixing bugs, cleaning up the code and adding features through SDL and OpenAL, and games including OpenArena, Tremulous and Urban Terror use it as a base.

OpenMW is a free, open-source recreation of the engine of *The Elder Scrolls III: Morrowind*, written in C++ and licensed under the GPL version 3 or later. It ships none of Bethesda’s assets, so players need a copy of the original game; its first public release, 0.1.0, came out in June 2008. OpenRA, licensed under GPL-3.0, re-creates the engines of Command and Conquer: Red Alert, Tiberian Dawn and Dune 2000.

Decompilation projects carry the most risk. Translating a game’s compiled code back to source and publishing it is reproduction of the program’s code. The interoperability rules of Chapter 1 permit decompilation only within narrow limits, and the EU rule explicitly forbids using the information to make a program substantially similar in its expression. If you are considering one, take legal advice before you publish anything.

## 12.2 The legal shape of a reimplementation

Successful reimplementations follow the same pattern.

- **Ship code, never assets.** The engine is new work under an open licence. The game’s models, textures, sounds, text and levels stay the publisher’s, and the player supplies them from a copy they own.
- **Learn from behaviour and formats.** Study how the original behaves, document the file formats (the second book’s Chapter 2 is exactly this work), and write new code to match. Do not copy the original’s code.
- **Keep a clean record.** Record where each piece of knowledge came from: a format specification you wrote, a test you ran, public documentation. If anyone ever questions the project, that record is its defence.
- **Respect the name.** A project may need to say which game it runs, but it should not look official. Choose its own name and logo, and say plainly that it is not affiliated with the publisher.

## 12.3 Finding the player’s own copy

Because a reimplementation ships no data, its first job on launch is to find the player’s install and check that the files are what it expects. Identifying the release by file hashes lets the engine adapt to differences between versions and refuse files it does not understand, instead of crashing later in a confusing way.

```python
"""How an engine reimplementation finds the player's own copy of the game.

The project ships code only. It looks for the original data files where the
player installed them, identifies the release by hashes, and refuses to guess
when the files do not match any release it knows."""
import hashlib, os, sys, tempfile

# Published by the project: hashes of files from each supported release.
# (The values here belong to this example's made-up files.)
KNOWN_RELEASES = {
    "1.0 (disc)": {"data/main.pak": "a2d6c5bd", "data/sounds.pak": "1c7f2a90"},
    "1.2 (patched)": {"data/main.pak": "53b0e1f4", "data/sounds.pak": "1c7f2a90"},
}
CANDIDATE_DIRS = ["~/Games/OldGame", "~/.steam/steam/steamapps/common/OldGame"]


def short_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:8]


def identify(root):
    for release, files in KNOWN_RELEASES.items():
        try:
            if all(short_hash(os.path.join(root, p)) == h for p, h in files.items()):
                return release
        except FileNotFoundError:
            continue
    return None


def find_data(extra_dirs=()):
    for d in [*extra_dirs, *CANDIDATE_DIRS]:
        root = os.path.expanduser(d)
        if os.path.isdir(root):
            release = identify(root)
            if release:
                return root, release
            print(f"found a folder at {root}, but its files match no known release")
    return None, None


if __name__ == "__main__":
    # Build a stand-in install so the example runs anywhere.
    demo = tempfile.mkdtemp()
    os.makedirs(os.path.join(demo, "data"))
    contents = {"data/main.pak": b"", "data/sounds.pak": b""}
    for p, body in contents.items():
        open(os.path.join(demo, p), "wb").write(body)
    print("empty files:", find_data([demo]))
    # Write content whose hashes we then publish as release "1.0 (disc)".
    open(os.path.join(demo, "data/main.pak"), "wb").write(b"MAIN" * 1000)
    open(os.path.join(demo, "data/sounds.pak"), "wb").write(b"SND" * 1000)
    KNOWN_RELEASES["1.0 (disc)"] = {p: short_hash(os.path.join(demo, p)) for p in contents}
    root, release = find_data([demo])
    print("identified release:", release)
```

```
Output
found a folder at /tmp/tmp3d2bxi62, but its files match no known release
empty files: (None, None)
identified release: 1.0 (disc)
```

The empty stand-in files matched no release, so the program said so and returned nothing rather than starting with bad data. Once the files matched a published set of hashes, it identified the release. A real engine would then load release-specific behaviour, such as a bug the 1.2 patch fixed, from a table keyed by that name.

The hashes published here are truncated to eight hex digits to keep the example readable. A real project should publish full SHA-256 hashes, because the list is also a guard against modified or corrupted data.

## 12.4 Faithful first, then better

Players come to a reimplementation for the original game. The engine should therefore run the original faithfully before it improves anything, and keep improvements optional.

- **Bug compatibility.** Some original bugs are features that players and level designers rely on. Reproduce them by default and offer a switch to fix them.
- **Separate fidelity from features.** Keep a “classic” mode that matches the original as closely as possible, and put new features such as wider screens, higher frame rates and better pathfinding behind settings.
- **Test against the original.** Record the original’s behaviour in situations you can reproduce: a demo file played back, a scripted scene, a saved game loaded and run for a fixed number of ticks. Compare your engine’s results to those recordings automatically. This is the golden-output testing of the second book’s Chapter 13, with the original game as the oracle.

## 12.5 A reimplementation as a modding platform

Once the engine is yours, everything in Parts II and III becomes possible: proper mod loading, a VFS, budgets, a modern scripting API. Reimplementations often become better modding platforms than the originals were. They can also host entirely new games. OpenMW’s editor, OpenMW-CS, can be used without any third-party assets, and the ioquake3-based games named above are standalone games, not mods of Quake III.

Keep mods for the original working. Players arrive with existing mods, and a reimplementation that cannot load them loses its audience on the first day. Support the original mod formats first, and add new formats alongside them.

## Exercises

1. Change `identify` to report *which* file did not match when a folder is close to a known release, so the player can be told “sounds.pak is from a different version” rather than “no known release”.
2. Write `golden_test(run_engine, recordings)` where each recording is a dictionary with an input (such as a list of commands) and the original’s output, and report every mismatch with the first tick at which the outputs differ.
3. Draft, in a paragraph, the “About” text for a reimplementation of an imaginary game called *Hollow Keep*: what the project is, what players need, and how it makes clear that it is not affiliated with the game’s publisher.
