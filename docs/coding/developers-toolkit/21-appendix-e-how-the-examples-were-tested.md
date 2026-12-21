# Appendix E: How the examples were tested


All local examples were run on 21 December 2026 in a sandbox running Ubuntu 24.04 (x86-64) as the root user, which is why some outputs show `/root` or `root root` as owner. Commit hashes, process IDs, memory addresses and timings will differ on your machine.

| Tool | Version used |
| --- | --- |
| bash | 5.2.21 |
| Git | 2.43.0 |
| GitHub CLI | 2.89.0 (help output only) |
| GNU Make / CMake / Ninja | 4.3 / 3.28.3 / 1.11.1 |
| GCC / GDB / Valgrind | 13.3.0 / 15.1 / 3.22.0 |
| Python / uv | 3.13.18 / 0.11.32 |
| Node / npm | 22.24.0 / 10.9.9 |
| Ruff / pre-commit / ShellCheck | 0.17.8 / 4.7.0 / 0.12.0 |
| py-spy / actionlint / MkDocs | 0.4.4 / 1.7.12 / 1.6.1 |
| Docker Engine / Docker Compose | 29.10.1 / 5.8.1 |

**Run and checked:** every shell, text-tool, scripting, Git (local and against a local bare "server"), Python, C, Make, CMake, uv, npm, Ruff, pre-commit, ShellCheck, debugger, profiler, Docker and Docker Compose example in Chapters 1 to 15, including the whole `tally` capstone (tests, lint, wheel build, container build and run).

**Checked but not run:** the three GitHub Actions workflows (validated with actionlint; their commands run locally; action version tags confirmed to exist).

**Not run:**

- Anything that needs a GitHub account or network remote: `gh auth login`, `gh pr`, `gh repo create`, `gh repo fork`, `gh release create`, pushing to GitHub, force-pushing, and live Actions or Pages runs.
- `ssh-keygen` (not installed in the sandbox), `git filter-repo` (rewrites a whole repository), `uv publish` (makes a public release).
- macOS-only, Windows-only and PowerShell commands, graphical editors (VS Code, JetBrains), Dev Containers and Codespaces.
- `perf` (not available in the sandbox; py-spy was used instead) and cron schedules.
