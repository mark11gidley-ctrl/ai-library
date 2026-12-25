# Chapter 1: Advanced Modding, Scope and Rules


Advanced modding is the same craft as beginner modding, practised for other people. Once players and other modders depend on your work, every choice about technique, compatibility and safety has consequences beyond your own install. This chapter maps the techniques the book covers, shows where each one meets the legal and ethical rules from the first book, and sets up a working environment fit for serious work.

## 1.1 What changes when a mod gets serious

A mod becomes serious in one of three ways: many players install it, other mods depend on it, or it changes the game deeply enough that mistakes damage saves. Each brings new duties.

| Situation | What it demands |
| --- | --- |
| Thousands of players | Releases that never break saves, clear changelogs, fast fixes after game updates |
| Other mods depend on you | A stable, versioned API, deprecation before removal, documentation |
| Deep changes (code patches, new systems) | Compatibility with other code mods, performance budgets, automated tests |
| Multiplayer support | Determinism, server and client separation, version checks that refuse mismatches |
| A team | Version control discipline, code review, shared build scripts, a decision process |

None of this needs a big studio. It needs habits, and most of this book is about turning those habits into tools and code.

## 1.2 A map of advanced techniques

| Technique | What it is for | Main risk | Chapter |
| --- | --- | --- | --- |
| Binary format parsing | Reading and repacking archives, saves and assets the game has no tools for | Corrupting data; distributing game files | 2 |
| Custom tools | Validating, diffing, converting and building mods at scale | Tools that silently change data | 3 |
| Code injection through a loader | Running your code in a game without official scripting | Instability; breaking terms | 4, 7 |
| Runtime patching (Harmony, Mixin) | Changing game methods without editing files | Conflicts with other mods; breaking on updates | 5, 6 |
| API and framework design | Letting other mods build on yours | Breaking dependants with every change | 8 |
| Deterministic simulation | Mods that work in lockstep multiplayer | Desyncs that ruin sessions | 9, 10 |
| Save migration | Changing your data model without losing players’ progress | Destroyed saves | 11 |
| Profiling | Keeping mods fast in long sessions | Lag that players blame on the game | 12 |
| Automated testing and CI | Catching regressions before players do | False confidence from weak tests | 13 |
| Hardening loaders | Keeping untrusted mods and archives from harming players | Remote code execution through a mod or save | 14 |

## 1.3 Where advanced techniques meet the rules

The first book’s Chapter 2 set out the ground rules. Advanced techniques push closer to them, so here is how each one sits.

| Technique | Generally acceptable | Crosses the line |
| --- | --- | --- |
| Reading game files | Studying formats to make your mod work, where the licence does not forbid it | Publishing the game’s extracted files or a tool that ships them |
| Decompiling code | Reading it to find which method to patch, with community mappings | Publishing decompiled game code; doing it where the licence forbids it |
| Runtime patching | Single-player mods; mods on servers you run; games whose policy allows code mods | Patching an online client to gain an advantage |
| Memory inspection | Debugging your own mod; single-player tools the community accepts, such as trainers for offline games | Reading or writing memory of an online or anti-cheat-protected game |
| Loader and injector use | Established, documented loaders the community uses for that game | Anything that hides from, disables or fools anti-cheat or DRM |
| Multiplayer mods | Dedicated servers, official mod sync, private servers with the owner’s consent | Client-side changes that other players cannot see or refuse |

Two principles cover the cases the table misses. First, your mod should only ever change the experience of people who chose to install it. Second, if a technique only works by deceiving the game’s protection systems, it is not a modding technique. When a game’s terms forbid code mods entirely, use only what its official tools allow.

## 1.4 If you find a security bug

Advanced modders read code and formats closely, so they find bugs that developers missed: a save file that can run code, a mod loader that extracts files outside its folder, a server that trusts what a client sends. Treat these as security vulnerabilities, not as features.

1. **Stop exploring once you understand the problem.** Do not test it against other people’s machines or servers.
2. **Report it privately** to the developer or the loader’s maintainers. Many projects publish a security contact or a `SECURITY.md` file; otherwise use their official support channel and ask for a private contact.
3. **Give them time to fix it**, commonly 90 days, before you discuss it publicly, and agree a date with them.
4. **Never publish a working exploit** that harms players. A description of the bug class and the fix is enough for others to learn from.

Chapter 14 shows how to avoid creating such bugs in your own loaders and tools.

## 1.5 Working with developers and other modders

The best advanced mods are made with the developer’s knowledge, not around it.

- **Use the official channels.** Many developers run modding forums or Discord servers, publish API changelogs, and offer test branches before big updates.
- **Ask before you depend on internals.** A developer who knows your mod patches a method may keep it stable, or add an official hook so you do not need the patch.
- **Read the licence of every framework you use.** Harmony and the Mixin library are released under the MIT licence; the Fabric loader under Apache 2.0; BepInEx under LGPL 2.1. Each sets terms for redistribution and attribution that your release must follow.
- **Build on shared frameworks** rather than writing your own loader for a game that already has one. Two loaders in one game usually means two incompatible mod ecosystems.

## 1.6 A professional workbench

The first book’s workbench was one game install, an editor and Git. Advanced work needs more structure.

1. **One clean, untouched install per supported game version.** Keep them separate from the copy you play. Steam’s beta branches and the game’s own launchers can usually give you older versions.
2. **A scripted setup.** A script that installs your loader, frameworks and mod into a clean install, so every test starts from a known state.
3. **Logs you can find.** Note where each game, loader and framework writes its logs, and turn on verbose logging in test installs.
4. **A test saves library.** Saves made with each released version of your mod, plus saves from a vanilla game, kept in version control or a shared folder.
5. **Reference material, kept separately.** Community mappings, format notes and API documentation for each game version you support, with the version written on each.
6. **An environment file.** A short `ENVIRONMENT.md` in your repository that lists game versions, loader and framework versions, tool versions and paths, so another contributor can reproduce your setup.

## Exercises

1. For a game you mod, find out whether its terms allow code mods, and whether it uses anti-cheat. Write down which rows of the 1.3 table apply to it.
2. You notice that a game loads a mod’s Lua scripts from a save file without sandboxing, so a shared save could run code on anyone who opens it. Write the private report you would send the developer, in under 150 words.
3. Write an `ENVIRONMENT.md` for one of your mods, covering game version, loader, frameworks, tools and test saves.
