# Appendix C: Checklists


## Before starting an advanced mod

1. Terms read; code mods allowed; anti-cheat checked in every mode.
2. Established loader and frameworks identified; no second loader.
3. Clean test install per supported version; logs located; `ENVIRONMENT.md` written.
4. Every game name and address you depend on listed in one file.

## Before every release

1. Data validated for every supported game version.
2. Unit, property, contract and fuzz tests pass; golden saves load.
3. Patch report reviewed: every patched method expected, every patch owned.
4. Performance checked against the budget in a large save.
5. Migrations added for every data change; no released migration edited.
6. Release built in CI from a tag; checksums and signature published.
7. Changelog written for players, with save compatibility stated.

## When the game updates

1. Read the developer’s notes; update frameworks first.
2. Run triage (Chapter 3) and the name-dependency check (Chapter 7, 7.6).
3. Run the full test suite and golden saves.
4. Post a status line; release with a clear changelog.

## Security

1. Archives extracted with resolved-path checks, type allow list and limits.
2. Sandbox probe list passes, including shared-metatable probes.
3. No code-executing formats for shared data.
4. Two-factor sign-in everywhere; keys offline; no secrets in the repository.
