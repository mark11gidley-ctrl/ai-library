# Appendix D: Tinkerton 3 Listings


Every module of the `tinkerton3` package is listed in full in the chapter that introduces it, and every demonstration script is listed beside its output.

| Module | What it does | Listed in |
| --- | --- | --- |
| `tinkerton3/ecs.py` | Type registry with namespaces and owners; entity-component world with ordered systems | Chapter 2 (2.3) |
| `tinkerton3/semver.py` | Semantic versions and constraints with caret, tilde, ranges and alternatives | Chapter 3 (3.2) |
| `tinkerton3/resolve.py` | Backtracking resolver with backjumping, explanations and lockfiles | Chapter 3 (3.4) |
| `tinkerton3/vfs.py` | Layered virtual file system with whiteouts, copy-on-write and conflict history | Chapter 4 (4.3) |
| `tinkerton3/patch.py` | JSON Pointer, JSON Patch, Merge Patch, keyed list merge, conflict detection, three-way merge | Chapter 5 (5.3) |
| `tinkerton3/reload.py` | Hot reload host with safe points and state handover | Chapter 6 (6.3) |
| `tinkerton3/budget.py` | Budgeted Lua script mods: instruction hook, memory cap, coroutines, strikes | Chapter 7 (7.4) |
| `tinkerton3/cdc.py` | Gear-based content-defined chunking, manifests, update planning, canonical bytes for signing | Chapter 8 (8.3) |
| `tinkerton3/bisect.py` | Dependency closure, topological order, dependency-aware bisection, ddmin | Chapter 9 (9.3) |
| `tinkerton3/triage.py` | Crash report parsing, signatures, blame and rate-based ranking | Chapter 10 (10.4) |
| `tinkerton3/port.py` | Data diffs, rename detection, id remapping, API diffs, codemods | Chapter 11 (11.4) |
| `tinkerton3/platform.py` | The platform that joins them all | Chapter 15 (15.2) |

The package was tested with Python 3.13 and needs `lupa` for Chapter 7 and Chapter 15, and `cryptography` for Chapter 8. Create an empty `tinkerton3/__init__.py` beside the modules.
