# Chapter 15: Total Conversions and Large Projects


A total conversion replaces most of a game's content to make a new game inside it. Some of the most important games began this way: DayZ started as a mod for Arma 2, Black Mesa rebuilt Half-Life in the Source engine and was later sold with Valve's approval, Enderal turned Skyrim into a new world, and The Forgotten City began as a Skyrim mod before becoming a standalone game. Most total conversions, though, are never finished. This chapter is about finishing: scoping, organising a volunteer team, building a content pipeline, and releasing in stages.

## 15.1 Why big mods fail

| Cause | What it looks like | Prevention |
| --- | --- | --- |
| Scope | A design document for a hundred-hour game, made by five volunteers | A vertical slice first; a cut list from day one |
| People leave | The only person who understood the quest system disappears | Documentation, code review, no single owners of critical systems |
| No pipeline | Every asset is converted by hand by one person | Scripted, incremental builds anyone can run |
| Game updates | Each update breaks months of work | Version pinning, triage tools (Chapter 3), automated checks |
| Unclear rights | A contributor leaves and asks for their work to be removed | Written agreement on licences and credit before work starts |
| No release | Years of work never reach players | Staged public releases from early on |

## 15.2 Scope with a vertical slice

A **vertical slice** is a small piece of the final product finished to release quality across every discipline: one area, one quest line, final art, final sound, working saves and translations. It proves the pipeline, shows the team what "done" means, and gives players and potential contributors something real.

Plan in phases with exit criteria rather than dates alone:

1. **Prototype:** the core mechanic works with placeholder content. Exit when the team agrees it is fun.
2. **Vertical slice:** one complete, polished piece. Exit when an outsider plays it start to finish without help.
3. **Content production:** repeat the slice's process across the remaining content, in priority order, so that stopping at any point leaves a coherent game.
4. **Beta:** content complete; public testing; only fixes.
5. **Release and support.**

Keep a **cut list**: features and content in priority order with a line marking what ships. When time runs short, move the line, not the release.

## 15.3 Organising a volunteer team

Volunteer teams run on goodwill and clarity.

- **Roles with owners and deputies.** Every system and content area has an owner and at least one other person who understands it.
- **One place for decisions.** Record decisions and their reasons in the repository or a wiki, so new members do not reopen them.
- **A contributor agreement.** Before anyone contributes, agree in writing on the licence their work is released under, how they are credited, and what happens to their work if they leave. Without it, one departure can force you to remove content.
- **Reviews for everything.** Code, data and art all go through review, which spreads knowledge and catches problems.
- **Respect people's time.** Short meetings, clear tasks, visible progress, and public credit.

## 15.4 A content pipeline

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

## 15.5 Repositories for big content

Git handles code and text data well and large binary files badly. Common arrangements:

| Approach | Good for | Watch out for |
| --- | --- | --- |
| Git with Git LFS (Large File Storage) for binaries | Teams that want one repository | Storage and bandwidth quotas on hosting services; everyone must install LFS |
| Code and data in Git; source art in a shared drive or asset manager | Art-heavy teams | Keeping art versions in step with code |
| Generated files never committed | Everything the pipeline can rebuild | The build must be reliable and documented |

Whatever you choose, commit the pipeline's inputs and its scripts, never its outputs, and never the game's files.

## 15.6 Content at scale

- **Data-driven everything.** Quests, items, dialogue and spawn tables in data files can be validated, diffed, translated and reviewed. Logic hard-coded in scripts cannot.
- **ID conventions.** Decide on a namespaced, readable ID scheme at the start (`tc_frontier:quest/the_well`) and enforce it in the validator.
- **Localisation from day one.** Every player-visible string goes through a string table with a stable key. Adding translation later means touching every file.
- **Validators in CI** for references between files: every quest's reward item exists, every dialogue line has a speaker, every string key has English text.

## 15.7 Releasing in stages

Release early and in public. A playable slice attracts contributors and testers, and feedback prevents months of work on the wrong thing. Use release channels so players choose their risk: a stable channel with save compatibility promises, and a testing channel that may break saves, clearly labelled. Every release has a changelog, a list of known issues, and a statement on save compatibility (Chapter 11).

## 15.8 Going standalone

Some teams eventually want to sell their work. A mod depends on the original game, its engine and often its assets, so selling it requires the publisher's permission, and a standalone game requires an engine licence and replacement of every asset you did not make. The successful examples above either negotiated permission (Black Mesa) or rebuilt their game in a different engine (The Forgotten City moved to Unreal Engine). Start that conversation with the publisher before any money changes hands (first book, 2.5).

## Exercises

1. Add a dependency to `build.py`: a generated `build/index.json` that lists every item ID, rebuilt whenever any item file changes, and only then.
2. Write a one-page plan for a vertical slice of a total conversion you would like to make: the slice's content, its exit criteria, and the first five entries of your cut list.
3. Draft the key points of a contributor agreement for a volunteer team: licence of contributions, credit, departure, and commercial use.
4. A team member proposes committing the `build` folder so testers do not need to run the pipeline. Give two problems this causes and a better way to give testers builds.
