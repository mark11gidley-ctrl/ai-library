# Appendix D: Tinkerton 2 Listings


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
