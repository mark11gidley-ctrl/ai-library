# Appendix F: What Was and Was Not Run


| Chapter | Run | Not run, and why |
| --- | --- | --- |
| 1 | Exercise 1.3 licence report | Legal discussion only |
| 2 | ECS world and registry; all three exercises | None |
| 3 | Semantic versions, resolver, backjumping comparison, lockfile; all three exercises | None |
| 4 | VFS with case folding, whiteouts and overwrite layer; all three exercises | None |
| 5 | Patch engine against RFC 6901’s example table and cases built from RFC 6902 and RFC 7396 examples; game data demo; exercises 5.2 and 5.3 | Exercise 5.1 points to `merge_patch_paths`, which runs in Chapter 15 |
| 6 | Hot reload session; all three exercises | None |
| 7 | Budget scheduler in Lua 5.4 through lupa 2.9; all three exercises | Wasmtime is described from its documentation, not run |
| 8 | Chunking comparison and Ed25519 signing with cryptography 50; all three exercises | None |
| 9 | Bisection, naive bisection, ddmin; all three exercises | Real game launches are simulated by functions |
| 10 | Triage on 520 generated reports; all three exercises | Symbolication of native crash dumps is described, not run |
| 11 | Data diff, rename detection, remapping, API diff, codemod; all three exercises | LibCST is described, not run |
| 12 | Release detection; exercises 12.1 and 12.2 | Exercise 12.3 is writing |
| 13 | Sign-off checker on a test Git repository; exercise 13.2 | Exercise 13.1 is described in words; 13.3 is writing |
| 14 | None | Research and writing only |
| 15 | Full platform session; all three exercises | None |

All Python was run with Python 3.13 on Linux. Output is shown exactly as printed, except that temporary folder names and Git commit ids differ on every run. Timings in milliseconds depend on the machine.
