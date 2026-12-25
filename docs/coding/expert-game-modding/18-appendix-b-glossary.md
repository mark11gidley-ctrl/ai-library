# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| Backjumping | In a search, returning straight to the most recent decision that caused a failure, skipping decisions that did not |
| Blame | The mod a crash is attributed to, usually the first mod frame on the stack |
| Bisection | Finding a culprit by repeatedly testing half of the suspects |
| Chunk | A piece of a file stored and fetched under its hash |
| Codemod | A program that rewrites source code mechanically by transforming its syntax tree |
| Content-defined chunking | Choosing chunk boundaries from the content, so that edits move only nearby boundaries |
| Copy-up | Copying a lower-layer file to the writable layer before changing it |
| Delta debugging (ddmin) | Reducing a failing input to a subset from which no single element can be removed |
| DCO | Developer Certificate of Origin: a contributor’s statement that they may submit their work under the project’s licence |
| ECS | Entity-component-system: entities are ids, components are data, systems are functions over components |
| Hot reload | Replacing code in a running program while keeping its state |
| JSON Merge Patch | RFC 7396: a partial document whose members replace the target’s, with `null` deleting |
| JSON Patch | RFC 6902: a list of add, remove, replace, move, copy and test operations |
| JSON Pointer | RFC 6901: a string such as `/items/bow/damage` naming a location in a JSON document |
| Keyed list merge | Merging lists of records by an id field rather than by position |
| Lockfile | A record of the exact versions and hashes that were installed |
| Manifest | A signed list of a mod version’s chunk hashes and size |
| Opaque directory | A directory in an upper layer that hides everything below it in lower layers |
| Rate | Crashes per thousand installs, the fair way to compare mods of different popularity |
| Reimplementation | A new engine written to run an existing game’s data |
| Safe point | A moment when no mod code is running and the world is consistent, such as between ticks |
| Signature (crash) | A short string computed from a crash report so that reports of the same bug match |
| Source port | An engine carried forward from its released source code |
| SPDX identifier | A standard short name for a licence, written in a source file comment |
| Three-way merge | Merging two edits of a common base, keeping both where they do not conflict |
| Virtual file system (VFS) | One view of files assembled from a stack of read-only layers and a writable layer |
| Whiteout | A marker in an upper layer that hides a file in lower layers |
