# Modding Games: A Practical Guide from First Texture Swap to Published Mod

Dec 24, 2026 · @Mark Gidley

## Preface

Modding is the craft of changing a game you did not make. A mod can be a sharper texture, a new sword, a rebalanced economy, a quest line, a new planet or an entire new game built inside an old one. Counter-Strike, Dota and the whole battle royale genre started as mods. Today millions of players run mods every day, and many professional game developers got their first job on the strength of a mod.

This book teaches modding as a professional skill: how games store their data, how to change it safely, how to write code that runs inside someone else’s game, and how to ship, support and maintain a mod that thousands of people rely on. It also teaches the rules: what game makers allow, what they forbid, and why some lines (cheating in online games, bypassing anti-cheat, piracy) are never worth crossing.

### Who it is for

1. **Players who want to make their first mod.** You can follow Parts I and II with no programming background, and the book teaches the code you need in Part III.
2. **Programmers new to modding.** You know how to code but not how a mod loader finds your code, how patching works, or why your mod breaks every time the game updates.
3. **Game developers.** Making your own game moddable is a design decision. Chapters 4, 6 and 8 show what modders need from you, and the running example shows a complete mod loader you can study.

### What you need

A computer that runs the games you want to mod, a good text editor (Visual Studio Code is used in the examples), Git, and Python 3 for the book’s tools. Each game section lists the extra tools that game needs, such as an IDE for Java or C#, or an image editor for textures.

### How the examples were checked

Every Python example was run with Python 3 on Linux, and the output shown is what it printed. The Lua examples (the Factorio mod in Chapter 10 and the sandbox in Chapter 7) were run in Lua 5.4 through the lupa library, against a small test harness that stands in for the game’s API. Factorio itself embeds a modified Lua 5.2; nothing in these examples depends on the difference. JSON and XML examples were parsed by a script to confirm they are well formed.

Some code cannot run outside its game: C# for tModLoader, SMAPI and Harmony, Java for Fabric and NeoForge, Papyrus for Bethesda games. Those listings are marked **not run** in their first line. They follow each project’s current documentation, but always check them against the version of the game and loader you use, because modding APIs change often.

Facts about versions and tools were checked against official sources in December 2026. Where something moves fast (loader versions, pack format numbers, which games a site supports), the text tells you where to look for the current answer.

### How the book is organised

- **Part I, Foundations (Chapters 1 to 3):** what modding is, the legal and ethical ground rules, and a modding workbench.
- **Part II, How games are built for modding (Chapters 4 to 6):** game files and archives, replacing textures, models and audio, and data-driven mods in JSON, XML and Lua tables.
- **Part III, Code mods (Chapters 7 and 8):** scripting languages used in mods, and the loaders, frameworks and patching tools that inject your code.
- **Part IV, Field guide (Chapter 9):** how modding works in Minecraft, Bethesda games, Stardew Valley, Terraria, Factorio, RimWorld, Garry’s Mod and s&box, Paradox games, Cities: Skylines, and Unity or Unreal games without official tools.
- **Part V, Shipping (Chapters 10 to 14):** a complete mod built from idea to release, testing and compatibility, packaging and publishing, version control and maintenance, and building a community.
- **Appendices:** exercise solutions, a glossary, release checklists and a resource list.

### The running example: Tinkerton

Tinkerton is a tiny crafting game written for this book in about 250 lines of Python. It has no graphics. It exists so you can see, in code you can read in ten minutes, everything a real mod loader does: find mods, read their manifests, check versions and dependencies, sort a load order, merge data, apply patches and report conflicts. Chapters 4, 6, 8 and 11 use it, and many exercises ask you to mod it or extend its loader. Because it runs anywhere Python runs, every Tinkerton exercise can be checked for real.

### Related books in this library

This book assumes you can read basic code. *Programming Fundamentals with Python* covers that ground. For the languages modders meet most, see *The Lua Handbook* and *Advanced Lua* (its sandboxed mod loader pairs well with Chapter 7 here), *Unity and C#* (for BepInEx and Harmony mods) and *Roblox and Luau*. *Blender for Game Developers* covers the 3D models and textures behind Chapter 5. *Git, the Command Line and Developer Tools* goes deeper into the version control in Chapter 13.

### Conventions

- Code is in monospace. A block that follows a command and starts with `Output` shows what the command printed.
- File paths use forward slashes. On Windows, read `mods/copper_age/mod.json` as `mods\copper_age\mod.json`.
- “The game folder” means the folder where a game is installed. “The user folder” means where it keeps saves and settings, often under Documents or AppData on Windows.
- Each chapter ends with exercises. Solutions are in Appendix A. Try each one before you look.

# Part I: Foundations

## Chapter 1: What Modding Is

A mod is any change a player makes to a game after it ships, using the game’s own files, tools or code hooks rather than the developer’s source code. This chapter maps the kinds of mods, how they reach a game, what makes a game easy or hard to mod, and how to pick a first project you will actually finish.

### 1.1 The spectrum of mods

Mods range from a one-line settings change to a new game. Knowing where your idea sits tells you which skills and tools you need.

| Kind | What it changes | Typical skills | Example idea |
| --- | --- | --- | --- |
| Cosmetic | Textures, models, sounds, UI art | Image editing, 3D modelling | A higher-resolution armour set |
| Quality of life | Small rules and interface fixes | Data editing, light scripting | Stack sizes of 100 instead of 20 |
| Balance | Numbers: damage, prices, timers | Data editing, spreadsheets | A harder economy for veterans |
| Content | New items, creatures, quests, maps | Data, art, scripting | A new biome with its own enemies |
| Overhaul | Many systems at once | All of the above, design | A survival rework of combat and hunger |
| Total conversion | Almost everything; a new game on the old engine | A team | A science-fiction game inside a fantasy one |
| Framework or library | Tools that other mods build on | Strong programming | An API for adding new crafting stations |
| Utility | Tools outside the game: editors, managers | Programming | A save-file viewer |

Most famous mods sit at the bottom of this table, but almost every modder starts at the top. A good first mod changes one thing and ships.

### 1.2 A short history

Modding is as old as home computer games. In the early 1980s, players edited the data of Castle Wolfenstein to make parody versions. The turning point came in 1993 with Doom: id Software kept its levels, sounds and graphics in separate data files called WADs, and players quickly built editors for them. Every serious engine since has been judged partly by how moddable it is.

The late 1990s and 2000s turned mods into new genres. Counter-Strike began in 1999 as a Half-Life mod. Defense of the Ancients, the map that founded the multiplayer online battle arena genre, was built in Warcraft III’s editor. In 2012, the DayZ mod for Arma 2 popularised open-world survival, and modders working in the same series went on to shape the battle royale genre. Minecraft and The Elder Scrolls V: Skyrim (both 2011) built two of the largest modding communities ever, and Valve’s Steam Workshop, launched in 2011, made installing a mod a single click.

Today modding is part of how games are designed. Many developers ship editors and documentation on day one, some run official marketplaces where creators are paid, and a few (Factorio, RimWorld, Stardew Valley) have shaped their own code around what modders need.

### 1.3 How mods reach a game

Every mod enters a game through one of four doors. The door decides what is possible and how fragile the result will be.

| Door | How it works | Stability across game updates | Examples |
| --- | --- | --- | --- |
| Official modding support | The game loads mods from a folder and exposes data formats and a scripting API it promises to keep | Best: the developer maintains it | Factorio, RimWorld, Paradox games, Garry’s Mod, Bethesda Creation Kit |
| Community framework | A loader written by modders injects itself into the game and offers an API to other mods | Good, once the framework updates | SMAPI for Stardew Valley, tModLoader for Terraria, Fabric and NeoForge for Minecraft Java, SKSE for Skyrim |
| Asset replacement | Mods swap or add files the game already reads, such as textures and sounds | Fair: breaks when file formats or names change | Texture packs, sound replacers |
| Code patching | Mods change the game’s compiled code at load time or in memory | Fragile: breaks on most updates | Harmony patches, BepInEx plugins, script extenders |

The doors stack. A Stardew Valley mod that uses SMAPI (a framework) might also replace textures (assets) and patch one game method with Harmony (code patching). Professional modders use the highest door that can do the job, because each step down makes the mod more fragile.

### 1.4 What makes a game moddable

Four design choices make the difference between a game that invites mods and one that resists them.

1. **Data separate from code.** When items, recipes and creatures live in text files (JSON, XML, Lua tables), a modder can add a sword without touching code. This is called data-driven design, and Chapter 6 is about it.
2. **Open or documented file formats.** Standard formats (PNG, OGG, glTF) can be edited with ordinary tools. Custom packed formats need community tools before anyone can start.
3. **A scripting layer.** An embedded language such as Lua, or a documented C# or Java API, lets mods add behaviour, not just data.
4. **A load order and conflict rules.** When two mods change the same thing, the game needs a rule for who wins. Games without one leave players to sort it out by hand.

You will meet all four in Tinkerton, the book’s example game, starting in Chapter 4.

### 1.5 What a modder does

Big mods are made by small teams whose members play roles that mirror a game studio.

| Role | Responsibilities |
| --- | --- |
| Designer | Decides what the mod does and why it is fun, writes the feature list, says no to scope creep |
| Programmer | Writes scripts and code, keeps the mod compatible with others and with new game versions |
| Artist | Makes textures, models, animations, icons and UI |
| Audio | Records or edits sounds and music, keeps volumes consistent with the base game |
| Writer | Dialogue, item descriptions, quests, translations |
| Tester | Plays builds, writes clear bug reports, checks compatibility with popular mods |
| Maintainer | Releases, answers users, updates the mod when the game changes |

A solo modder plays every role. The maintainer role is the one most people forget, and it is the one that decides whether a mod is still alive a year later.

### 1.6 Choosing a first project

Most abandoned mods died of scope. Use a ladder: finish one rung, publish it, then climb.

1. Change one value (a stack size, a price, a timer) and see the change in game.
2. Replace one asset (an icon or texture) with your own art.
3. Add one new thing (an item with a recipe) that uses the game’s existing systems.
4. Add one new behaviour with a script (an event that reacts when the player crafts the item).
5. Combine them into a small themed mod of five to ten items, with a settings option.
6. Only then plan an overhaul.

A good first idea is small, testable in under a minute, and something you personally want while playing.

### Exercises

1. Pick a game you play. Write down which of the four doors from Section 1.3 it offers, with evidence (a mods folder, an official tool, a community loader).
2. Classify these ideas using the table in Section 1.1: (a) every gun’s magazine holds 50% more; (b) a new playable race with its own quests; (c) a mod manager that sorts load order; (d) cartoon-style textures for every creature.
3. Write a ladder (as in Section 1.6) for the idea “add fishing to a game that has none”.

## Chapter 2: Legal and Ethical Ground Rules

Modding is legal and welcome in most games, within rules set by copyright law, the game’s licence and the community’s norms. This chapter explains those rules in plain language so you can build and share mods with confidence. It is general information, not legal advice. When real money or a takedown notice is involved, read the actual terms and ask a lawyer.

### 2.1 Who owns what

The game’s code, art, music and story belong to its developer or publisher. Your mod’s original work (your textures, your scripts, your writing) belongs to you, but it only works inside their game, and in many legal systems it is a derivative work that depends on their permission. That permission comes from three places:

1. **The licence you agreed to** when you installed the game, often called the EULA (End User Licence Agreement) or terms of service.
2. **A modding policy or usage guidelines**, which many publishers publish separately to say what mods may and may not do. Mojang’s Minecraft Usage Guidelines and the terms that ship with official tools such as Bethesda’s Creation Kit are examples.
3. **The terms of the platform where you share**, such as Steam Workshop, Nexus Mods, CurseForge, Modrinth or an official portal.

Read all three for every game you mod seriously. They differ more than people expect.

### 2.2 What is generally fine, and what is not

| Usually fine | Usually not allowed | Never do |
| --- | --- | --- |
| Changing your own copy for single-player play | Redistributing the game’s own files, even edited ones | Distributing pirated games or cracks |
| Sharing mods that contain only your own work | Selling mods without the publisher’s permission | Bypassing DRM or anti-cheat |
| Using official tools and APIs as documented | Using assets ripped from other games or films | Cheating in online or competitive play |
| Asking for donations where the policy allows | Mods that break platform content rules | Shipping malware, miners or hidden data collection |
| Server-side mods on servers you run | Using the game’s trademarks to look official | Harassing or doxxing people |

The most common beginner mistake is in the middle column: shipping a modified copy of an original game file. Distribute only what you made. If your mod must change an original file, ship a patch (a description of the change) or a script that applies the change on the player’s machine, not the file itself.

### 2.3 Multiplayer, cheating and anti-cheat

Single-player mods affect only the person who installs them. Online games are different: other people’s time, rankings and purchases are at stake. Three rules hold everywhere:

1. **Cheating in multiplayer is not modding.** Aim assistance, wall hacks, speed hacks, item duplication and automated play in competitive games harm other players, break terms of service and get accounts banned. This book does not teach them.
2. **Never bypass or tamper with anti-cheat or DRM.** These systems exist to protect other players and the developer. Tampering breaks terms of service and, in many countries, laws against circumventing technical protection measures.
3. **Use the multiplayer channel the game provides.** Many games support mods online the right way: dedicated servers that load server-side mods, official mod sync that makes every player download the same mods (Factorio and Garry’s Mod do this), or private servers with the owner’s consent. Some games allow mods in single-player only and ban any modification online, even cosmetic ones. Respect that split.

If you are not sure whether a mod is allowed online, the answer is to keep it offline and ask the developer.

### 2.4 Reverse engineering

Some mods need you to understand code the developer did not document. Reading files to learn their format, or decompiling to see which method to hook, is common practice in modding communities, and many publishers tolerate it. The legal picture varies by country and by licence. Some legal systems allow limited reverse engineering for interoperability, while some EULAs forbid it outright. Practical guidance:

- Prefer documented APIs and community-maintained mappings and documentation over your own decompiling.
- Never publish the game’s decompiled code. Publish only your own mod code.
- Respect any rule in the game’s terms about reverse engineering. If the terms forbid it, use only the official tools.

### 2.5 Money

Many modders fund their work through donations or memberships, and many policies allow that as long as the mod itself stays free. Selling a mod outright, or locking features behind payment, usually needs the publisher’s explicit permission. Some publishers offer official paid programmes. Bethesda’s Creations system, introduced for Skyrim Special Edition in December 2023, pays Verified Creators. Minecraft Bedrock Edition has the Minecraft Marketplace for approved partners. Facepunch’s s&box pays creators whose games people play. An earlier paid-mod experiment for Skyrim on Steam in 2015 was withdrawn within days after a strong community backlash, which shows how sensitive this topic is.

Before you take money, check three things: the game’s policy on monetisation, the platform’s rules, and the licences of every asset and library in your mod.

### 2.6 Respecting other modders

The modding community runs on trust and credit.

- **Ask before you include someone else’s work**, even a small texture or script. Many authors state permissions on their mod page (Nexus Mods has a permissions section on every file page).
- **Credit people** in your mod’s description and in a credits file inside the mod.
- **Never re-upload another person’s mod** to a different site without permission. It is one of the fastest ways to be banned from a community.
- **License your own work clearly.** Code is commonly released under open source licences such as MIT (permissive) or GPL (copyleft, requires derivative code to stay open). Art is often released under a Creative Commons licence. A clear licence tells others what they may build on.
- **Make compatibility, not war.** If your mod conflicts with a popular one, contact its author and look for a compatibility patch rather than telling users to choose.

### 2.7 Keeping players safe

Players install your files on their computers and trust you.

- Ship as few executable files as possible. A texture pack never needs an .exe or .dll.
- Build releases from clean source on your own machine, and publish checksums (Chapter 12 shows how).
- Never collect data about players without telling them and asking for consent.
- Keep your accounts secure with strong unique passwords and two-factor sign-in. A stolen modder account is a common way malware reaches players.
- Warn clearly when a mod changes saves permanently, and say how to back them up.

### 2.8 A pre-release checklist

Run through these questions before you publish anything:

1. Does the game’s licence or modding policy allow this kind of mod?
2. Does my mod contain only files I made, or files I have permission to use, with credit?
3. Does it work only in single-player, or through the game’s supported multiplayer channel?
4. Does it avoid touching anti-cheat, DRM and other players’ experience?
5. Does it follow the platform’s content rules and age ratings?
6. If money is involved, is it allowed by the publisher, the platform and every licence in the mod?
7. Does the description say honestly what the mod does, what it changes, and how to remove it?

If any answer is no or unsure, fix it before you ship.

### Exercises

1. Find the modding policy or usage guidelines for one game you play. Summarise in three bullet points what it allows and forbids.
2. Your friend wants to upload a mod that includes the game’s own edited weapon models file. Explain what is wrong and suggest two better ways to ship the change.
3. Decide whether each is acceptable and why: (a) a server-side mod for a private Minecraft server you run; (b) a cosmetic skin changer for a competitive online shooter; (c) a donation link on a free Stardew Valley mod; (d) bundling another author’s library inside your mod without asking.

## Chapter 3: Setting Up a Modding Workbench

Good modders protect the original game, keep every change in version control, and can rebuild any release from source. This chapter sets up a workbench that does all three, and runs Tinkerton for the first time.

### 3.1 Protect the original

Never mod your only copy of a game without a way back.

- **Know how to restore.** Steam can verify and restore game files (Properties, Installed Files, Verify integrity). Other launchers have similar options. Learn where yours is before you change anything.
- **Keep a clean reference copy** of the files you study, outside the game folder, so you can always compare against the original.
- **Back up saves** before testing any mod that touches save data.
- **Use profiles or instances.** Many communities have tools that keep mods out of the game folder entirely. Mod Organizer 2 (popular for Bethesda games) builds a virtual game folder from separate mod folders, so the real install is never touched. Minecraft launchers such as Prism Launcher create separate instances, each with its own mods and settings. Use one clean profile for playing and one for developing.

### 3.2 The toolkit

| Job | Tools (free unless noted) | Notes |
| --- | --- | --- |
| Code and data editing | Visual Studio Code | Add extensions for your languages: Lua, C#, Java, JSON schemas |
| Version control | Git, with GitHub, GitLab or Codeberg for hosting | Chapter 13 covers workflow |
| Archives | 7-Zip, game-specific unpackers | Many games pack files; Chapter 4 explains |
| 2D art | Krita, GIMP, Paint.NET; Photoshop (paid) | Must export PNG and, for some games, DDS |
| 3D art | Blender | Plus the game’s import and export plugins |
| Audio | Audacity | Export OGG or WAV to match the game |
| Binary inspection | A hex editor such as ImHex or HxD | For learning unknown file formats |
| Java mods | IntelliJ IDEA Community, a current JDK | Minecraft Java 26.1 and later need Java 25 |
| C# mods | Visual Studio Community or JetBrains Rider, the .NET SDK | Used by tModLoader, SMAPI, RimWorld, BepInEx |
| Reading .NET code | ILSpy or dnSpyEx | Only where the game’s terms allow; never publish the output |
| Game-specific | Creation Kit, xEdit, Content Patcher, mod portals’ uploaders | Listed per game in Chapter 9 |
| Book tools | Python 3 | Runs Tinkerton and the helper scripts |

Install only what your first project needs. You can add the rest when you climb the ladder from Chapter 1.

### 3.3 Lay out a mod project

Keep your working project separate from the folder the game loads. A layout that scales from a one-file mod to a team project:

```text
my-mod/
  README.md          what it does, how to build, credits
  LICENSE            your licence
  CHANGELOG.md       every release, newest first
  src/               the mod exactly as the game will load it
  art-src/           layered source art (.kra, .psd, .blend), never shipped
  tools/             build and packaging scripts
  dist/              release zips, never committed to Git
  .gitignore
```

During development, link or copy `src/` into the game’s mods folder. On Windows, `mklink /J` makes a directory junction; on Linux and macOS, `ln -s` makes a symbolic link. The game then loads your working files directly, and every save in your editor is one restart away from being tested. Some games refuse links; then use a small copy script.

### 3.4 Logs and consoles

Your most useful debugging tool is the game’s log file. Find it before you write any code.

- Many games write a log to the user folder, for example `latest.log` for Minecraft or `factorio-current.log` for Factorio.
- Frameworks keep their own logs: SMAPI shows a console window and writes a log file, and BepInEx writes `LogOutput.log` in its folder.
- Many games have a developer console or debug mode. RimWorld has Development mode, Factorio has an in-game console and debug settings, and Bethesda games have a console opened with the tilde key.

When something goes wrong, read the log from the first error, not the last. The first error usually causes the rest.

### 3.5 Run Tinkerton

Create a folder for the book’s examples, save `tinkerton.py` from Appendix D (its full listing), and add the base data file `base/items.json`:

```json
{
  "items": {
    "iron_ore":   {"name": "Iron Ore",   "value": 2},
    "iron_plate": {"name": "Iron Plate", "value": 5},
    "gear":       {"name": "Gear",       "value": 12}
  },
  "recipes": {
    "iron_plate": {"inputs": {"iron_ore": 1}, "output": "iron_plate", "time": 3.2},
    "gear":       {"inputs": {"iron_plate": 2}, "output": "gear", "time": 1.0}
  }
}
```

Then run the base game without mods:

```text
$ python3 tinkerton.py --no-mods
Tinkerton 1.2.0
Load order: base
Recipes:
  Gear           <- 2 Iron Plate  (1.0s)
  Iron Plate     <- 1 Iron Ore  (3.2s)
```

That is the whole game: data in, recipes out. Chapter 4 opens it up and shows what happens when mods arrive.

### Exercises

1. Find the log file and the mods folder (if any) for two games you own. Write down both paths.
2. Create the project layout from Section 3.3 for an imaginary mod, initialise a Git repository in it, and write a `.gitignore` that keeps `dist/` and source art backups (`*.blend1`, `*.kra~`) out of Git.
3. Run Tinkerton with `--no-mods`, then change the gear recipe in `base/items.json` to need three plates. Run it again and confirm the change. Put the file back afterwards: base data belongs to the game, and Chapter 6 shows how a mod changes it without editing it.

# Part II: How Games Are Built for Modding

## Chapter 4: Game Files and Assets

Before you change a game, learn how it stores itself. Every game is an executable plus a pile of data, and modding is mostly the art of finding the right file, knowing its format and changing it in a way the game accepts. This chapter tours a typical install, the archive and file formats you will meet, how to identify an unknown file, and how load order decides which change wins.

### 4.1 Anatomy of an install

Open any game folder and you will find the same parts under different names.

| Part | What it holds | Where to look |
| --- | --- | --- |
| Executable | The engine and game code compiled for your platform | `Game.exe`, a launcher, `.app` bundles on macOS |
| Engine libraries | Shared code: physics, audio, the scripting runtime | `.dll`, `.so` or `.dylib` files beside the executable |
| Game code | The game’s own logic, sometimes in a managed language | Unity Mono games: `Game_Data/Managed/Assembly-CSharp.dll`; Unity IL2CPP games: `GameAssembly.dll` with a metadata file |
| Data and archives | Textures, models, sounds, levels, item tables | `Data/`, `Content/`, `.pak`, `.pck`, `.vpk`, `.bsa`, `.ba2` files |
| User folder | Saves, settings, logs, often the mods folder | Documents, `AppData` on Windows, `~/.local/share` or `~/.config` on Linux |

The engine tells you a lot. Unity games have a `Game_Data` folder and `UnityPlayer.dll`. Unreal Engine games keep content in `.pak` files (newer versions also use `.utoc` and `.ucas` files) under `Content/Paks`. Godot games ship a `.pck` file. Source engine games use `.vpk` archives. Bethesda’s Creation Engine games use plugin files (`.esm`, `.esp`, `.esl`) for game data and `.bsa` or `.ba2` archives for assets. Knowing the engine tells you which community tools and guides apply.

### 4.2 Archives and loose files

Games pack thousands of files into a few large archives because one big file loads faster, compresses better and is harder to break by accident. Archives are often ordinary formats in disguise: Minecraft’s `.jar` files and many `.pk3` and `.pak` files are ZIP archives with a different extension.

Most engines also read **loose files**: files sitting in a data folder outside any archive. When a loose file has the same path as one inside an archive, many games use the loose file. That rule is what makes simple asset replacement work. Some games instead read archives in a fixed **mount order**, where a later archive overrides an earlier one, and mods ship their own small archive that mounts last. Find out which rule your game uses before you ship anything.

### 4.3 Formats you will meet

| Category | Common formats | Notes |
| --- | --- | --- |
| Textures | PNG, TGA, DDS, KTX2 | DDS holds GPU-compressed data (BC1, BC3, BC5, BC7) and mipmaps; games often require it |
| Models | FBX, glTF and GLB, OBJ, engine formats such as NIF or MDL | Engine formats need a converter or Blender plugin |
| Animation | FBX, glTF, engine-specific | Must match the game’s skeleton bone names |
| Audio | WAV, OGG Vorbis, Opus, FMOD `.bank`, Wwise `.bnk` and `.wem` | Middleware banks need the game’s middleware tools or community unpackers |
| Data | JSON, XML, YAML, CSV, INI, TOML, Lua tables, binary tables | Text data is the easiest door into a game |
| Text and localisation | `.json`, `.csv`, `.cfg`, `.po`, string tables | Usually one file per language |
| Levels and maps | Engine-specific | Usually edited only with official editors |
| Scripts | Lua, Python, C#, Java, Papyrus, custom languages | Chapter 7 covers them |

### 4.4 Identifying an unknown file

Extensions lie. A file called `music.dat` might be ordinary Ogg audio. Most formats begin with a fixed signature called a **magic number**, so the first few bytes reveal what a file really is. This short tool checks the common ones:

```python
"""Guess what a game file really is from its first bytes (its "magic number").
Usage: python3 sniff.py FOLDER   -> counts file kinds under FOLDER"""
import sys
from collections import Counter
from pathlib import Path

MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"DDS ", "DDS texture"),
    (b"OggS", "Ogg audio (Vorbis/Opus)"),
    (b"RIFF", "RIFF container (WAV audio or similar)"),
    (b"PK\x03\x04", "ZIP archive (also .jar, .pk3, many mod formats)"),
    (b"glTF", "binary glTF model (.glb)"),
    (b"UnityFS", "Unity asset bundle"),
    (b"BSA\x00", "Bethesda archive (BSA)"),
    (b"BTDX", "Bethesda archive (BA2)"),
    (b"GDPC", "Godot pack (.pck)"),
    (b"\x7fELF", "Linux executable or library"),
    (b"MZ", "Windows executable or DLL"),
    (b"{", "probably JSON"),
    (b"<?xml", "XML"),
]


def sniff(path):
    with open(path, "rb") as f:
        head = f.read(16).lstrip(b"\xef\xbb\xbf \t\r\n")   # skip BOM and whitespace
    for magic, name in MAGIC:
        if head.startswith(magic):
            return name
    return "unknown"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    kinds = Counter()
    for p in root.rglob("*"):
        if p.is_file():
            kind = sniff(p)
            kinds[kind] += 1
            if p.suffix.lower() in (".dat", ".bin", "") or kind == "unknown":
                print(f"{p.relative_to(root)}: {kind}")
    for kind, n in kinds.most_common():
        print(f"{n:4}  {kind}")
```

Run against a small test folder that mimics a game install, it finds that `content.pak` is really a ZIP archive and `music.dat` is Ogg audio:

```text
$ python3 sniff.py fakegame
data/save.bin: unknown
data/sounds/music.dat: Ogg audio (Vorbis/Opus)
   2  Ogg audio (Vorbis/Opus)
   1  Windows executable or DLL
   1  ZIP archive (also .jar, .pk3, many mod formats)
   1  probably JSON
   1  unknown
   1  DDS texture
   1  PNG image
```

When the magic number is unknown, search the game’s modding wiki and community forums before you open a hex editor. Someone has usually documented the format already, and community tools are safer than home-made ones.

### 4.5 IDs, names and namespaces

Games refer to everything by an identifier: `iron_plate`, `minecraft:stone`, `Steel`, object `24`. Your mod’s content needs IDs too, and two mods that pick the same ID will collide. The cure is a **namespace**: a prefix unique to your mod.

- Minecraft uses `namespace:path` IDs, such as `mymod:ruby_sword`.
- Stardew Valley 1.6 asks mods to prefix IDs with their unique mod ID, such as `{{ModId}}_RubySword` in Content Patcher.
- Factorio and many others use a name prefix by convention, such as `mymod-ruby-sword`.

Two rules follow. Reuse a base-game ID only when you deliberately mean to change that thing. Never change an ID after release, because players’ saves store IDs, and a renamed item vanishes from every save that had it.

### 4.6 Load order and overrides

When several mods change the same thing, the game needs a rule. Nearly all games use some version of **last one wins**: mods load in an order, and a later mod’s change replaces an earlier one’s. What differs is the size of the thing being replaced:

- **File level:** two mods ship `textures/armor/iron_d.dds`; the later file is used and the earlier one is ignored entirely.
- **Record level:** Bethesda plugins override individual records (one weapon, one NPC), so two mods conflict only if they edit the same record.
- **Field level:** data-driven loaders such as Tinkerton, Factorio and Content Patcher merge individual fields, so one mod can change a recipe’s time while another changes its inputs.

The smaller the unit, the fewer real conflicts. Tinkerton shows all of this. Its `mods` folder holds six sample mods, including one with a broken manifest and one built for an older game version. Running it with mods:

```text
$ python3 tinkerton.py
Tinkerton 1.2.0
Load order: base > copper_age > electric_tools > faster_smelting > hard_mode
SKIP  broken_mod: mod.json is missing 'name'
SKIP  ancient_mod: needs game <1.0, have 1.2.0
CONFLICT items.iron_plate.value: copper_age then hard_mode (last one wins)
Recipes:
  Circuit        <- 3 Copper Wire, 1 Iron Plate  (2.0s)
  Copper Plate   <- 1 Copper Ore  (3.2s)
  Gear           <- 2 Iron Plate  (1.0s)
  Iron Plate     <- 2 Iron Ore  (1.6s)
  Copper Wire    <- 1 Copper Plate  (0.5s)
```

Each line is a real loader decision. Broken and outdated mods are skipped with a reason instead of crashing the game. `electric_tools` loads after `copper_age` because it depends on it. Two mods both set the iron plate’s value, and the loader reports the conflict and names the winner. And three mods changed the iron plate recipe without destroying each other’s work: `faster_smelting` halved its time, and `hard_mode` doubled its ore cost. Chapter 6 shows how those last two changes were written, and Chapter 8 walks through the loader code.

### 4.7 Saves and mods

Mods change what a save file contains. A save made with a mod that adds items will hold those item IDs, and removing the mod later can leave the game with references it cannot resolve. Depending on the game, the result is a warning, missing items, or a crash. As a modder:

- State clearly on your mod page whether the mod is safe to add to, and to remove from, an existing save.
- Store your mod’s own save data under your namespace, never in base-game fields.
- When you change data structures between versions, write a migration that upgrades old saves (Chapter 13).

### Exercises

1. Identify the engine of two games you own from their install folders. List the clues.
2. Extend `sniff.py` with two more signatures: `fLaC` (FLAC audio) and `BM` (bitmap image). Test it on a folder of your own files.
3. In Tinkerton, which mod would win the `items.iron_plate.value` conflict if `hard_mode` had no `load_after` field? Reason it out from the sorting rule, then check by editing the manifest and running the game.

## Chapter 5: Replacing Textures, Models and Audio

Asset replacement is where most modders start, because it needs art skills more than code. It is also where many mods look wrong: blurry textures, oversized models, sounds far louder than the base game. This chapter covers the technical rules that make replacement assets look and sound native.

### 5.1 The replacement workflow

1. **Find the original** and keep an untouched copy. Note its exact path, file name and case.
2. **Measure it:** resolution, format, compression, alpha channel, for a model its bone names and scale, for audio its sample rate and length.
3. **Make yours** in source formats (layered `.kra` or `.psd`, `.blend`) kept in your `art-src` folder.
4. **Export to match** the original’s technical properties unless you have a reason not to.
5. **Install as an override** using the game’s rule (loose file, later archive, resource pack).
6. **Compare in game** side by side, in several lighting conditions and distances.

### 5.2 Textures

A texture is an image the GPU wraps over a model or draws as a sprite. Several technical properties matter.

- **Resolution.** Many engines expect sizes that are powers of two (64, 128, 256, 512, 1024, 2048), because mipmaps and GPU compression work on them. A 100 by 60 texture may be rejected, stretched or blurred.
- **Mipmaps** are smaller pre-scaled copies used at a distance. If the original has them, yours needs them, or distant objects shimmer.
- **Compression.** DDS files store GPU formats: BC1 for colour without alpha, BC3 for colour with smooth alpha, BC5 for normal maps, BC7 for high quality colour with alpha. Match the original format unless the game’s guides say otherwise.
- **Colour space.** Colour (albedo) textures are sRGB. Normal, roughness and mask textures are linear data. Exporting a normal map as sRGB makes lighting look wrong.
- **Normal map conventions.** Engines disagree on the direction of the green channel (often called DirectX style versus OpenGL style). If your bumps look inverted, flip the green channel.
- **Texture sets.** A modern material uses several textures together, often with suffixes such as `_d` (diffuse), `_n` (normal), `_s` or `_m` (specular or mask). Replace the whole set consistently.
- **Sprites and atlases.** 2D games often pack many images into one sheet (an atlas) and read regions from it. Keep each sprite exactly in its original cell.

This checker reads PNG headers without any image library and flags sizes that are not powers of two. With no arguments it writes two test images and checks them:

```python
"""Check PNG textures without any image library: size, power-of-two, colour type.
Usage: python3 png_check.py file.png [more.png ...]"""
import struct
import sys
import zlib

COLOUR = {0: "grey", 2: "RGB", 3: "palette", 4: "grey+alpha", 6: "RGBA"}


def read_header(path):
    with open(path, "rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("not a PNG file")
        length, kind = struct.unpack(">I4s", f.read(8))
        if kind != b"IHDR":
            raise ValueError("PNG has no IHDR chunk first")
        w, h, depth, colour = struct.unpack(">IIBB", f.read(10))
    return w, h, depth, COLOUR.get(colour, "unknown")


def pow2(n):
    return n > 0 and n & (n - 1) == 0


def make_png(path, w, h):
    """Write a tiny solid RGBA PNG, used for the self-test below."""
    raw = b"".join(b"\x00" + b"\x88\x44\x22\xff" * w for _ in range(h))
    chunk = lambda k, d: (struct.pack(">I", len(d)) + k + d +
                          struct.pack(">I", zlib.crc32(k + d)))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    paths = sys.argv[1:]
    if not paths:  # self-test
        make_png("good_64.png", 64, 64)
        make_png("odd_100x60.png", 100, 60)
        paths = ["good_64.png", "odd_100x60.png", __file__]
    for p in paths:
        try:
            w, h, depth, colour = read_header(p)
        except (ValueError, OSError, struct.error) as e:
            print(f"{p}: ERROR {e}")
            continue
        flag = "ok" if pow2(w) and pow2(h) else "WARNING: not power-of-two"
        print(f"{p}: {w}x{h} {colour} {depth}-bit  {flag}")
```

```text
$ python3 png_check.py
good_64.png: 64x64 RGBA 8-bit  ok
odd_100x60.png: 100x60 RGBA 8-bit  WARNING: not power-of-two
png_check.py: ERROR not a PNG file
```

(The third line comes from passing the script itself, which shows the error path working.) The `n & (n - 1) == 0` test is a classic trick: a power of two has exactly one bit set, so subtracting one flips that bit and every bit below it, and the AND of the two is zero.

### 5.3 Models

A replacement model must fit everything the game expects of the original.

- **Scale and axes.** Engines differ in units (metres, centimetres, game units) and in which axis points up. Import the original into Blender first and build your model around it.
- **Skeleton.** Animated models are bound to a skeleton. A replacement must use the same bone names and hierarchy, or animations will twist it. Weight-paint to the original skeleton rather than making a new one.
- **Pivot and origin.** Weapons and props rotate around their origin. Put it where the original’s is, usually the grip point.
- **Level of detail (LOD).** Many games swap in simpler models at a distance. If the original has LOD meshes, supply them too or the object will pop.
- **Collision.** Physics usually uses a separate simple mesh. Keep the original collision unless your shape is very different.
- **Budget.** Match the original’s polygon count and material count roughly. A model ten times heavier hurts every player’s frame rate.

For game formats Blender cannot open natively, the community usually maintains import and export add-ons. *Blender for Game Developers* in this library covers modelling, UVs, rigging and baking in depth.

### 5.4 Audio

- **Format and sample rate.** Match the original: commonly OGG Vorbis at 44.1 or 48 kHz.
- **Mono or stereo.** Sounds placed in the 3D world are usually mono so the engine can position them. Music and interface sounds are usually stereo.
- **Loudness.** Match the perceived loudness of the sound you replace. Loudness meters measure LUFS (loudness units relative to full scale); bring your sound within a decibel or two of the original. Nothing makes a mod feel amateur faster than a sound twice as loud as everything around it.
- **Loops.** Ambient and music loops must start and end at zero crossings, or they click at the seam.
- **Middleware.** Many games use FMOD or Wwise, which pack sounds into banks with their own event logic. Replacing those sounds needs the game’s middleware project or community tools.

### 5.5 Interface and fonts

UI art follows the same rules as textures, with two extra cautions. Interfaces are often scaled, so test at several resolutions and UI scale settings. And fonts are software with their own licences: use only fonts whose licence allows embedding and redistribution, such as fonts under the SIL Open Font License.

### 5.6 Resource packs: replacement done right

Some games make asset replacement an official feature. Minecraft Java Edition’s resource packs are the classic example: a folder or ZIP with a `pack.mcmeta` file and an `assets` tree that mirrors the game’s own. The game layers packs in an order the player chooses. Since Java Edition 1.21.9, `pack.mcmeta` declares a range of supported formats instead of a single number:

```json
{
  "pack": {
    "description": "Warm stone textures",
    "min_format": 84,
    "max_format": 84
  }
}
```

Format 84 is the resource pack format for Java Edition 26.1. Format numbers change with most releases, so look up the number for your version on the Minecraft Wiki’s pack format page, and widen `max_format` only after testing on newer versions. A replacement stone texture then lives at `assets/minecraft/textures/block/stone.png`, the same path as the original.

### Exercises

1. Run `png_check.py` over a folder of game icons or your own images. Which would a power-of-two engine reject?
2. A modder’s new sword model appears tiny and lies flat on the ground when held. Name the two most likely causes and how to fix each.
3. Write the full file path for a resource pack that replaces Minecraft’s diamond sword item texture, given that item textures live under `textures/item/`.

## Chapter 6: Data-Driven Mods

The most powerful mods often contain no code at all. When a game keeps its items, recipes, creatures and rules in data files, a mod can add or rebalance content by supplying more data. This chapter teaches the three ways to change data (add, override, patch), shows them in JSON, XML and Lua tables, and ends with validation and balancing practice.

### 6.1 Add, override, patch

| Technique | What it does | Strength | Risk |
| --- | --- | --- | --- |
| Add | Defines new things with new IDs | Never conflicts if IDs are namespaced | None, beyond balance |
| Override | Redefines an existing thing completely | Simple | Wipes every other mod’s change to that thing |
| Patch | Changes one field or list entry of an existing thing | Plays well with other mods | Breaks if the target’s structure changes |

Prefer adding, then patching. Override only when you truly replace something. The single biggest cause of mod incompatibility is two mods overriding the same record when each only wanted to change one field.

### 6.2 JSON: Tinkerton’s mods

Tinkerton merges every mod’s data files into the base data. Dictionaries merge field by field; any other value replaces the old one. The `copper_age` mod adds new items and recipes, and slips in one change to an existing item:

```json
{
  "items": {
    "copper_ore":   {"name": "Copper Ore",   "value": 2},
    "copper_plate": {"name": "Copper Plate", "value": 5},
    "wire":         {"name": "Copper Wire",  "value": 3},
    "iron_plate":   {"value": 6}
  },
  "recipes": {
    "copper_plate": {"inputs": {"copper_ore": 1}, "output": "copper_plate", "time": 3.2},
    "wire":         {"inputs": {"copper_plate": 1}, "output": "wire", "time": 0.5}
  }
}
```

Notice `"iron_plate": {"value": 6}`. Because dictionaries merge, this changes only the value and keeps the item’s name. A careless override that rewrote the whole item would have deleted its name.

Merging cannot express everything. “Make smelting twice as fast” depends on the current value, which another mod may already have changed. For that, Tinkerton supports explicit patch operations, as many real games do. The whole `faster_smelting` mod is a manifest and this `patches.json`:

```json
[{"op": "multiply", "path": "recipes.iron_plate.time", "by": 0.5}]
```

And its manifest, `mod.json`, which states the game versions it supports:

```json
{"id": "faster_smelting", "name": "Faster Smelting", "version": "1.1.0", "game_version": ">=1.2"}
```

A multiply patch composes with other mods: if another mod had already set the time to 4.0, this one makes it 2.0 rather than resetting it to a fixed number.

### 6.3 XML: RimWorld-style definitions and patches

RimWorld defines nearly all content in XML files called Defs, and lets mods change other mods’ Defs with **patch operations** that select nodes with XPath, a query language for XML. A simplified Def file:

```xml
<Defs>
  <ThingDef>
    <defName>Steel</defName>
    <label>steel</label>
    <statBases>
      <MarketValue>1.9</MarketValue>
      <Mass>0.5</Mass>
    </statBases>
  </ThingDef>
  <ThingDef>
    <defName>Plasteel</defName>
    <label>plasteel</label>
    <statBases>
      <MarketValue>9</MarketValue>
    </statBases>
  </ThingDef>
</Defs>
```

A patch file with four operations: replace a value, add a field, remove a field, and one that targets a Def that does not exist:

```xml
<Patch>
  <Operation Class="PatchOperationReplace">
    <xpath>ThingDef[defName="Steel"]/statBases/MarketValue</xpath>
    <value><MarketValue>2.5</MarketValue></value>
  </Operation>
  <Operation Class="PatchOperationAdd">
    <xpath>ThingDef[defName="Plasteel"]/statBases</xpath>
    <value><Mass>0.4</Mass></value>
  </Operation>
  <Operation Class="PatchOperationRemove">
    <xpath>ThingDef[defName="Steel"]/statBases/Mass</xpath>
  </Operation>
  <Operation Class="PatchOperationAdd">
    <xpath>ThingDef[defName="Uranium"]/statBases</xpath>
    <value><Mass>1.0</Mass></value>
  </Operation>
</Patch>
```

In real RimWorld patches the XPath starts from the document root, as in `/Defs/ThingDef[defName="Steel"]/statBases`. Here the paths are relative because the miniature below evaluates them from the `Defs` element, using Python’s built-in ElementTree, which supports a useful subset of XPath:

```python
"""A miniature of RimWorld-style XML patch operations, using only the standard library.
Usage: python3 xml_patch.py Defs.xml Patch.xml"""
import copy
import sys
import xml.etree.ElementTree as ET


def find_with_parents(root, xpath):
    """Return (parent, element) pairs that match xpath under root."""
    parents = {child: parent for parent in root.iter() for child in parent}
    return [(parents.get(el), el) for el in root.findall(xpath)]


def apply(root, patch_root, log):
    for i, op in enumerate(patch_root.findall("Operation"), 1):
        kind = op.get("Class")
        xpath = op.findtext("xpath").strip()
        matches = find_with_parents(root, xpath)
        if not matches:
            log.append(f"op {i} {kind}: no match for {xpath} (patch failed)")
            continue
        value = op.find("value")
        for parent, el in matches:
            if kind == "PatchOperationAdd":
                for child in value:
                    el.append(copy.deepcopy(child))
            elif kind == "PatchOperationReplace":
                idx = list(parent).index(el)
                parent.remove(el)
                for offset, child in enumerate(value):
                    parent.insert(idx + offset, copy.deepcopy(child))
            elif kind == "PatchOperationRemove":
                parent.remove(el)
            else:
                log.append(f"op {i}: unknown operation {kind}")
                break
        else:
            log.append(f"op {i} {kind}: {len(matches)} match(es)")


if __name__ == "__main__":
    defs = ET.parse(sys.argv[1]).getroot()
    patch = ET.parse(sys.argv[2]).getroot()
    log = []
    apply(defs, patch, log)
    print("\n".join(log))
    ET.indent(defs)
    print(ET.tostring(defs, encoding="unicode"))
```

```text
$ python3 xml_patch.py Steel.xml MyPatch.xml
op 1 PatchOperationReplace: 1 match(es)
op 2 PatchOperationAdd: 1 match(es)
op 3 PatchOperationRemove: 1 match(es)
op 4 PatchOperationAdd: no match for ThingDef[defName="Uranium"]/statBases (patch failed)
<Defs>
  <ThingDef>
    <defName>Steel</defName>
    <label>steel</label>
    <statBases>
      <MarketValue>2.5</MarketValue>
    </statBases>
  </ThingDef>
  <ThingDef>
    <defName>Plasteel</defName>
    <label>plasteel</label>
    <statBases>
      <MarketValue>9</MarketValue>
      <Mass>0.4</Mass>
    </statBases>
  </ThingDef>
</Defs>
```

The failed fourth operation matters. A patch that matches nothing usually means the target changed or a mod it expected is missing. RimWorld logs failed patches as errors, and offers conditional operations (`PatchOperationFindMod`, `PatchOperationConditional`) so a patch can apply only when another mod is present. Use them for compatibility patches instead of letting a patch fail.

### 6.4 Lua tables: Factorio’s data stage

Factorio defines its prototypes (items, recipes, technologies, entities) in Lua during a **data stage** that runs before the game starts. Each mod’s `data.lua` adds prototypes with `data:extend`, and the whole table `data.raw` is open to every mod. Loading runs in three passes, `data.lua`, then `data-updates.lua`, then `data-final-fixes.lua`, each across all mods in order, so a mod can add content first and adjust other mods’ content in a later pass. A new item:

```lua
data:extend({
  {
    type = "item",
    name = "reinforced-gear",
    icon = "__reinforced-gears__/graphics/icons/reinforced-gear.png",
    icon_size = 64,
    subgroup = "intermediate-product",
    order = "c[iron-gear-wheel]-b[reinforced-gear]",
    stack_size = 100
  }
})
```

And a careful patch, written for `data-updates.lua`, that changes one ingredient of a base recipe only if the recipe looks as expected:

```lua
local engine = data.raw.recipe["engine-unit"]
if engine and engine.ingredients then
  for _, ingredient in pairs(engine.ingredients) do
    if ingredient.name == "iron-gear-wheel" then
      ingredient.name = "reinforced-gear"
      ingredient.amount = 1
    end
  end
end
```

Because data is code, Lua data mods can compute: scale every recipe by a setting, copy a prototype with `table.deepcopy` and tweak it, or add variants in a loop. Chapter 10 builds this mod in full and runs it.

### 6.5 Content packs: Stardew Valley with Content Patcher

Stardew Valley’s most popular data framework is Content Patcher, a SMAPI mod that applies JSON edits to the game’s assets. A content pack is a folder with a `manifest.json` and a `content.json`. The manifest names Content Patcher as the framework it is for:

```json
{
  "Name": "Spiced Tea",
  "Author": "YourName",
  "Version": "1.0.0",
  "Description": "Adds spiced tea and makes parsnips a little cheaper.",
  "UniqueID": "YourName.SpicedTea",
  "UpdateKeys": [],
  "ContentPackFor": {
    "UniqueID": "Pathoschild.ContentPatcher"
  }
}
```

The content file loads a sprite sheet, adds a new object with a namespaced ID, and patches one field of a base object (24 is the parsnip):

```json
{
  "Format": "2.3.0",
  "Changes": [
    {
      "Action": "Load",
      "Target": "Mods/{{ModId}}/Objects",
      "FromFile": "assets/objects.png"
    },
    {
      "Action": "EditData",
      "Target": "Data/Objects",
      "Entries": {
        "{{ModId}}_SpicedTea": {
          "Name": "{{ModId}}_SpicedTea",
          "DisplayName": "Spiced Tea",
          "Description": "Warm, sweet and a little peppery.",
          "Type": "Basic",
          "Category": -26,
          "Price": 220,
          "Texture": "Mods/{{ModId}}/Objects",
          "SpriteIndex": 0,
          "Edibility": 30,
          "IsDrink": true
        }
      }
    },
    {
      "Action": "EditData",
      "Target": "Data/Objects",
      "Fields": {
        "24": { "Price": 30 }
      }
    }
  ]
}
```

`Entries` adds or replaces a whole entry; `Fields` patches individual fields, which is the polite choice for base-game content. `Format` tells Content Patcher which version of its format you wrote for; set it to the version you test with (2.0.0 or later for Stardew Valley 1.6). Content Patcher’s author guide lists every action and field, and the Stardew Valley wiki documents each data asset.

### 6.6 Minecraft data packs

Minecraft Java Edition data packs change recipes, loot tables, advancements, world generation and more, with no code and no mod loader. A data pack has a `pack.mcmeta` and a `data/<namespace>/` tree. A shaped crafting recipe at `data/mymod/recipe/golden_lantern.json`:

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "GGG",
    "GTG",
    "GGG"
  ],
  "key": {
    "G": "minecraft:gold_nugget",
    "T": "minecraft:torch"
  },
  "result": {
    "id": "minecraft:lantern",
    "count": 1
  }
}
```

Recipe and folder formats have changed several times (folder names became singular in 1.21, and ingredient keys became plain item IDs in 1.21.2), so check the Minecraft Wiki’s recipe page for the exact format of your version. Data pack format numbers differ from resource pack numbers.

### 6.7 Validate everything

A typo in data is the most common mod bug, and many games react with a vague crash. Validate before you test in game:

- **Parse every file** with a strict parser (`python3 -m json.tool file.json`, or an XML parser) as part of your build.
- **Use schemas** where they exist. VS Code validates JSON against a JSON Schema and underlines mistakes as you type; community schemas exist for many games.
- **Check references:** every ID your data mentions should exist in the base game or your mod. Tinkerton’s `craft_report` would crash on a recipe that uses an unknown item; Exercise 3 asks you to catch that early.
- **Read the game log** after the first load of every change.

### 6.8 Balancing with numbers

Data mods are balance mods, whether you intend it or not. A professional habit: model the economy in a spreadsheet before you set values. For a crafting game, compute each item’s raw material cost and crafting time, then compare value per second of crafting. If your new item earns ten times more per minute than anything at its tier, it will dominate play. Write down your intended tier and target numbers in the mod’s design notes, so you can explain every value when players ask.

### Exercises

1. Write a Tinkerton mod called `steel_works` that adds `steel` (made from 2 iron plates in 5 seconds) and depends on nothing. Run the game and confirm the new recipe appears and no conflict is reported.
2. Write a Tinkerton `patches.json` that makes every gear cost one more iron plate, using an `add` operation. Why is `add` safer here than setting the value to 3?
3. Add a reference check to Tinkerton: after loading, report any recipe whose inputs or output name an item that does not exist, instead of crashing. Test it with a mod that has a typo.
4. Write a RimWorld-style patch that adds `<Flammability>0</Flammability>` to Plasteel’s `statBases`, and run it through `xml_patch.py`.

# Part III: Code Mods

## Chapter 7: Scripting Mods

Data changes what exists; scripts change what happens. This chapter explains the event-driven model almost every modding API shares, then shows real scripting in the languages modders meet most: Lua, C#, Java and Papyrus. It ends with the sandbox that keeps players safe, and the habits that keep scripts fast and compatible.

### 7.1 The event model

A game runs a loop many times a second: read input, update the world, draw a frame. Mods rarely get to run their own loop. Instead the game offers **events** (also called hooks or callbacks) at interesting moments, and your script registers a function to run when each one happens:

- lifecycle events: the mod is loaded, a save is created or loaded, the game version changed;
- world events: an entity is created or destroyed, a day starts, a chunk is generated;
- player events: a player joins, crafts an item, opens a menu, dies;
- time events: every tick, or every N ticks.

The pattern is the same everywhere: subscribe to the narrowest event that tells you what you need, do a small amount of work, and return. Per-tick handlers run tens of times a second for the whole session, so they are where mods most often waste performance.

### 7.2 Lua

Lua is the most common embedded language in games because it is small, fast, easy to sandbox and easy to embed in C and C++. You will find it in Factorio, Garry’s Mod, Don’t Starve, Noita, World of Warcraft’s interface add-ons and many more; Roblox uses Luau, a Lua derivative. *The Lua Handbook* in this library teaches the language itself.

**Factorio** runs mod scripts in a control stage that is separate from the data stage of Chapter 6. A script registers event handlers and keeps its persistent state in a table called `storage`, which the game saves and loads for you (it was called `global` before Factorio 2.0):

```lua
script.on_init(function()
  storage.crafted = {}
end)

script.on_event(defines.events.on_player_crafted_item, function(event)
  local name = event.item_stack.name
  storage.crafted[name] = (storage.crafted[name] or 0) + event.item_stack.count
end)
```

Factorio multiplayer is deterministic lockstep: every player’s computer runs the same simulation and only inputs travel over the network. So a control script must give the same result on every machine. Never use the wall clock or your own random numbers to change game state, and keep all state in `storage`. Chapter 10 builds and tests a complete Factorio mod.

**Garry’s Mod** uses its own Lua dialect, often called GLua, running on LuaJIT. Code runs in realms: server, client or shared, decided by where the file lives. Hooks connect code to game events (not run):

```lua
-- not run: garrysmod/addons/starter_kit/lua/autorun/server/starter_kit.lua
hook.Add("PlayerSpawn", "StarterKit_GiveCrowbar", function(ply)
  ply:Give("weapon_crowbar")
end)
```

The second argument is a unique name for your hook. Unique names let other code remove or replace it, and stop two mods from overwriting each other’s hooks.

### 7.3 Sandboxing: how games keep players safe

A mod script runs on the player’s computer. A game that allowed scripts to open files, run programs or reach the network would let any mod act as malware. Well-designed games run mod scripts in a **sandbox**: an environment that exposes only an approved game API. Knowing how a sandbox works helps you understand why some functions are missing in a game’s Lua, and helps game developers build one.

This host program runs four mods with Lua 5.4 through Python’s lupa library. One is well behaved; one tries to read a file; one loops forever; one tries to load precompiled bytecode, which can bypass Lua’s safety checks:

```python
"""How a game can run untrusted Lua mod scripts safely-ish (pip install lupa).

The host gives each mod its own environment table holding only a small,
approved API, rejects precompiled bytecode, and stops scripts that run too long.
"""
from lupa import lua54

lua = lua54.LuaRuntime(unpack_returned_tuples=True, register_eval=False)

lua.execute(r'''
SANDBOX = {}
local SAFE = { "assert", "error", "ipairs", "next", "pairs", "pcall", "select",
               "tonumber", "tostring", "type", "unpack" }
local SAFE_LIBS = { math = math, string = string, table = table }

function SANDBOX.run(mod_id, source, api, max_steps)
  local env = {}
  for _, name in ipairs(SAFE) do env[name] = _G[name] end
  for lib, t in pairs(SAFE_LIBS) do       -- copies, so mods cannot alter the real libs
    local copy = {}
    for k, v in pairs(t) do copy[k] = v end
    env[lib] = copy
  end
  env.string.dump = nil                   -- no bytecode out
  env.game = api                          -- the only door into the game
  env.print = function(...) api.log(mod_id, table.concat({...}, " ")) end

  local chunk, err = load(source, "=" .. mod_id, "t", env)   -- "t": text only
  if not chunk then return false, err end
  local steps = 0
  debug.sethook(function()
    steps = steps + 1000
    if steps > max_steps then error("script ran too long", 2) end
  end, "", 1000)
  local ok, result = pcall(chunk)
  debug.sethook()
  return ok, result
end
''')

log = []
api = lua.table_from({
    "log": lambda mod, msg: log.append(f"[{mod}] {msg}"),
    "add_item": lambda name, value: log.append(f"registered item {name} = {value}"),
})

mods = {
    "good_mod": 'game.add_item("lantern", 15); print("hello from good_mod")',
    "nosy_mod": 'local f = io.open("/etc/passwd")',
    "loop_mod": 'while true do end',
    "bytecode_mod": '\x1bLua',
}
for mod_id, src in mods.items():
    ok, result = lua.globals().SANDBOX.run(mod_id, src, api, 1_000_000)
    print(f"{mod_id:<13} ok={ok!s:<5} {'' if ok else result}")
print("\n".join(log))
```

```text
$ python3 sandbox.py
good_mod      ok=True  
nosy_mod      ok=False nosy_mod:1: attempt to index a nil value (global 'io')
loop_mod      ok=False loop_mod:1: script ran too long
bytecode_mod  ok=False attempt to load a binary chunk (mode is 't')
registered item lantern = 15
[good_mod] hello from good_mod
```

Three techniques do the work. Each mod gets its own environment table, so the `io` and `os` libraries simply do not exist for it. Loading in text-only mode (`"t"`) refuses bytecode. And a count hook stops runaway scripts so one bad mod cannot freeze the game. Real games add more: memory limits, per-mod error isolation, and API functions that check their arguments. *Advanced Lua* in this library builds a fuller sandboxed mod loader.

Not every game sandboxes. Many C# and Java mods (tModLoader, SMAPI, Minecraft loaders, BepInEx) run with the same rights as the game itself. That is one more reason to install mods only from trusted sources, and to ship only what your mod needs.

### 7.4 C#

C# is the language of Unity games and of several major modding frameworks. *Unity and C#* in this library covers the language.

**tModLoader** (Terraria) mods are C# projects compiled by tModLoader itself. Each item is a class; its sprite is a PNG with the same name beside the source file (not run):

```csharp
// not run: tModLoader 1.4.4, file Content/Items/RubySword.cs (sprite: RubySword.png)
using Terraria;
using Terraria.ID;
using Terraria.ModLoader;

namespace RubyMod.Content.Items
{
    public class RubySword : ModItem
    {
        public override void SetDefaults()
        {
            Item.damage = 40;
            Item.DamageType = DamageClass.Melee;
            Item.width = 40;
            Item.height = 40;
            Item.useTime = 20;
            Item.useAnimation = 20;
            Item.useStyle = ItemUseStyleID.Swing;
            Item.knockBack = 6f;
            Item.value = Item.buyPrice(silver: 50);
            Item.rare = ItemRarityID.Green;
            Item.UseSound = SoundID.Item1;
            Item.autoReuse = true;
        }

        public override void AddRecipes()
        {
            CreateRecipe()
                .AddIngredient(ItemID.Ruby, 8)
                .AddIngredient(ItemID.GoldBar, 10)
                .AddTile(TileID.Anvils)
                .Register();
        }
    }
}
```

The item’s display name and tooltip live in tModLoader’s localisation files (`.hjson`), not in code, so translators can work without touching C#.

**SMAPI** (Stardew Valley) code mods are .NET 6 class libraries with a `ModEntry` class. Events are C# events on the helper object (not run):

```csharp
// not run: SMAPI 4 code mod for Stardew Valley 1.6
using StardewModdingAPI;
using StardewModdingAPI.Events;
using StardewValley;

namespace MorningReport
{
    internal sealed class ModEntry : Mod
    {
        public override void Entry(IModHelper helper)
        {
            helper.Events.GameLoop.DayStarted += this.OnDayStarted;
        }

        private void OnDayStarted(object? sender, DayStartedEventArgs e)
        {
            this.Monitor.Log($"Day {Game1.dayOfMonth} of {Game1.currentSeason} started.", LogLevel.Info);
        }
    }
}
```

Its `manifest.json` uses `EntryDll` instead of the `ContentPackFor` field you saw in Chapter 6. SMAPI’s modding pages on the Stardew Valley wiki include a project template and the build package that copies your mod into the game folder.

**RimWorld** C# mods are .NET Framework class libraries placed in a mod’s `Assemblies` folder. They usually work alongside XML Defs: Defs declare content, and C# adds behaviour through custom classes the Defs name, plus Harmony patches (Chapter 8) where the game offers no hook.

### 7.5 Java

Minecraft Java Edition mods are Java, loaded by Fabric or NeoForge. From version 26.1 (2026), Minecraft ships unobfuscated with Mojang’s own names for classes and methods, needs Java 25, and Fabric’s Loom build plugin no longer remaps the game, which removed a whole layer of tooling from modding. Registering an item with Fabric for 26.1 looks like this (not run):

```java
// not run: Fabric for Minecraft 26.1 (Mojang names, Java 25)
package com.example.rubymod;

import java.util.function.Function;
import net.fabricmc.api.ModInitializer;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;

public class RubyMod implements ModInitializer {
    public static final String MOD_ID = "rubymod";

    public static final Item RUBY = register("ruby", Item::new, new Item.Properties());

    static Item register(String name, Function<Item.Properties, Item> factory, Item.Properties props) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(MOD_ID, name));
        Item item = factory.apply(props.setId(key));
        return Registry.register(BuiltInRegistries.ITEM, key, item);
    }

    @Override
    public void onInitialize() {
        // Static fields above register on class load; this log line confirms it.
        System.out.println(MOD_ID + " registered " + BuiltInRegistries.ITEM.getKey(RUBY));
    }
}
```

The item still needs a model, a texture and a language entry in the mod’s `assets` folder, exactly like a resource pack (Chapter 5). Class names in this area have changed between versions (`Identifier` was called `ResourceLocation` in older mappings), so treat the Fabric documentation for your exact version as the source of truth.

### 7.6 Papyrus

Bethesda’s Creation Engine games (Skyrim, Fallout 4, Starfield) use Papyrus, an event-driven language compiled by the Creation Kit. Scripts attach to objects and react to events. A shrine that blesses the player when activated (not run):

```papyrus
; not run: Skyrim Special Edition, compiled in the Creation Kit
Scriptname BlessingShrineScript extends ObjectReference

Spell Property BlessingSpell Auto

Event OnActivate(ObjectReference akActionRef)
    if akActionRef == Game.GetPlayer()
        BlessingSpell.Cast(akActionRef, akActionRef)
        Debug.Notification("You feel blessed.")
    endif
EndEvent
```

The `Property` is filled in the Creation Kit, not in code: you pick which spell the shrine casts in the editor. That split between code and editor-configured data is typical of Bethesda modding. Papyrus scripts are stored in saves while they run, which is one reason removing script-heavy mods mid-playthrough is risky.

### 7.7 Habits of good mod scripts

1. **Prefer events to polling.** React to “item crafted” rather than checking every inventory every tick.
2. **Budget per-tick work.** If you must scan, spread the work: check a few entities each tick rather than all of them at once.
3. **Cache lookups** such as prototype tables and settings, and refresh the cache when the game tells you settings changed.
4. **Be defensive.** Entities can be destroyed between events. Check that a reference is still valid before using it.
5. **Namespace everything:** global names, hook names, save data keys, network message names.
6. **Keep state where the game saves it** (`storage` in Factorio, the save data APIs in SMAPI and tModLoader), never in files you write yourself.
7. **Log with a prefix** that names your mod, and at the right level, so users can send you useful logs.
8. **Respect determinism and authority in multiplayer:** change game state only where the game says it is safe, usually on the server.

### Exercises

1. Change `sandbox.py` so the sandbox also blocks `string.rep`, which a malicious script could use to allocate huge strings. Prove it with a test mod.
2. Add a fifth test mod to `sandbox.py` that calls `game.add_item` with the wrong argument types. Make the API function reject it with a clear error instead of registering a broken item.
3. Rewrite the Garry’s Mod hook so it gives the crowbar only on a player’s first spawn of the session. (Hint: keep a table keyed by the player’s SteamID.)
4. For the Factorio script in Section 7.2, explain why `os.time()` would be a bad way to timestamp crafts in a multiplayer game.

## Chapter 8: Mod Loaders, Frameworks and Patching

A mod loader is the program that turns a folder of mods into a running, modded game. This chapter opens up Tinkerton’s loader to show exactly what that involves, compares manifests and dependency rules across real games, surveys the big community frameworks, and teaches runtime patching with Harmony and Mixin, the techniques behind most code mods for games without official APIs.

### 8.1 Inside a loader

Tinkerton’s `load_game` function does what every loader does, in this order:

1. **Discover** mod folders in the mods directory.
2. **Read manifests** and reject broken ones with a clear reason.
3. **Check** game version, dependencies and incompatibilities, repeating until nothing changes, because rejecting one mod can break another that depends on it.
4. **Sort** a load order that puts dependencies first.
5. **Apply** each mod’s data, then its patches, recording who changed what.
6. **Report** skipped mods, failed patches and conflicts.

The heart of step 4 is a topological sort: an ordering in which every mod comes after everything it depends on or asked to load after. Ties are broken alphabetically, so every player with the same mods gets the same order:

```python
def load_order(mods):
    """Topological sort: dependencies and load_after come first.
    Ties are broken alphabetically so the order is the same on every PC."""
    after = {mid: set() for mid in mods}
    for mid, m in mods.items():
        for dep in list(m["dependencies"]) + m["load_after"]:
            if dep in mods:  # load_after on an absent mod is simply ignored
                after[mid].add(dep)
    order, ready = [], sorted(mid for mid, deps in after.items() if not deps)
    while ready:
        mid = ready.pop(0)
        order.append(mid)
        for other, deps in after.items():
            if mid in deps:
                deps.discard(mid)
                if not deps and other not in order and other not in ready:
                    ready.append(other)
                    ready.sort()
    if len(order) != len(mods):
        stuck = sorted(set(mods) - set(order))
        raise ModError(f"load order cycle between: {', '.join(stuck)}")
    return order
```

If two mods each insist on loading after the other, no order exists. The loader names the cycle instead of guessing, because a guessed order would behave differently on different machines. The full loader is in Appendix D.

### 8.2 Manifests compared

Every loader reads a manifest that identifies the mod. The details differ, but the questions are the same.

| Game or loader | Manifest file | ID field | Dependencies expressed as |
| --- | --- | --- | --- |
| Tinkerton | `mod.json` | `id` | `dependencies` with version ranges, `load_after`, `incompatible` |
| Factorio | `info.json` | `name` | strings such as `"base >= 2.1"`, with prefixes `?` optional, `!` incompatible, `~` no load order effect |
| Stardew Valley (SMAPI) | `manifest.json` | `UniqueID` | `Dependencies` list with `MinimumVersion` and `IsRequired` |
| RimWorld | `About/About.xml` | `packageId` | `modDependencies`, `loadBefore`, `loadAfter`, `incompatibleWith` |
| Minecraft Fabric | `fabric.mod.json` | `id` | `depends`, `recommends`, `breaks` with version ranges |
| Minecraft NeoForge | `META-INF/neoforge.mods.toml` | `modId` | `[[dependencies.<modid>]]` entries with type and version range |
| tModLoader | `build.txt` | the mod’s folder name | `modReferences`, `weakReferences` |
| BepInEx plugin | attributes in code | `[BepInPlugin]` GUID | `[BepInDependency]` attributes |

A Fabric manifest for the Java example in Chapter 7:

```json
{
  "schemaVersion": 1,
  "id": "rubymod",
  "version": "1.0.0",
  "name": "Ruby Mod",
  "description": "Adds rubies.",
  "authors": ["YourName"],
  "license": "MIT",
  "environment": "*",
  "entrypoints": {
    "main": ["com.example.rubymod.RubyMod"]
  },
  "depends": {
    "fabricloader": ">=0.18.4",
    "minecraft": "~26.1",
    "java": ">=25",
    "fabric-api": "*"
  }
}
```

From Minecraft 26.1, mods that need Fabric API depend on the ID `fabric-api`; the older `fabric` ID no longer exists.

### 8.3 Versions and dependency ranges

Most mod ecosystems use **semantic versioning**: MAJOR.MINOR.PATCH. Raise PATCH for fixes, MINOR for new features that do not break anything, and MAJOR when you break compatibility (removed items, renamed IDs, changed APIs other mods use). Dependents can then ask for safe ranges. Tinkerton’s `satisfies` function supports the common notations:

| Rule | Meaning | 1.2.0 | 1.9.4 | 2.0.0 |
| --- | --- | --- | --- | --- |
| `>=1.2.0, <2.0.0` | at least 1.2, below 2 | yes | yes | no |
| `^1.2` | same major version, at least 1.2 | yes | yes | no |
| `~1.2.3` | same minor version, at least 1.2.3 | no | no | no |
| `*` | anything | yes | yes | yes |

Every cell was checked by running Tinkerton’s `satisfies` function, and Chapter 11’s unit tests cover the same rules. As a dependent, ask for the lowest version that has what you use and cap below the next major version. As a library author, take the promise seriously: a breaking change in a minor release breaks every mod that trusted you.

### 8.4 The big frameworks

Where a game has no official mod support, community frameworks fill the gap. They are often larger engineering projects than the mods built on them.

| Framework | Game or engine | What it provides | Language |
| --- | --- | --- | --- |
| SMAPI | Stardew Valley | Loader, events, content API, update checks, error isolation | C# |
| tModLoader | Terraria | A modded build of the game with a full API and in-game mod browser | C# |
| Fabric | Minecraft Java | Lightweight loader plus Fabric API; Mixin for patching | Java |
| NeoForge | Minecraft Java | Full-featured loader with a large API and event bus | Java |
| SKSE, F4SE, SFSE | Skyrim, Fallout 4, Starfield | Script extenders: native plugins that add Papyrus functions | C++ |
| BepInEx | Many Unity games (and others) | Plugin loader with configuration and logging; bundles HarmonyX | C# |
| MelonLoader | Many Unity games | Plugin loader supporting Mono and IL2CPP games | C# |
| UE4SS | Many Unreal Engine games | Lua scripting and C++ mods for Unreal games | Lua, C++ |

Two technical distinctions explain why some frameworks break more often than others. **Managed versus native:** Mono-based Unity games keep their code in .NET assemblies that tools can read and patch at a high level; IL2CPP games and C++ engines compile to native machine code, which needs heavier tools and breaks more easily. **Version-bound versus version-independent:** script extenders hook specific addresses in a specific executable, so every game patch breaks them until they update. Community address libraries reduce, but do not remove, that churn.

### 8.5 Runtime patching with Harmony

Harmony is a .NET library that changes methods at runtime without editing game files. It is used by RimWorld mods, BepInEx plugins (through HarmonyX, its fork), and many other .NET games. Harmony offers four patch types:

| Patch | Runs | Use it to |
| --- | --- | --- |
| Prefix | Before the original method | Inspect or change arguments; skip the original by returning false |
| Postfix | After the original method | Read or change the result; react to what happened |
| Transpiler | At patch time, on the method’s IL instructions | Change code inside the method; powerful and fragile |
| Finalizer | After the original, even if it threw | Handle or suppress exceptions |

A BepInEx plugin that doubles the experience the player gains, using a postfix on a hypothetical game method (not run; `PlayerStats.GainExperience` stands for whatever method your game really has):

```csharp
// not run: BepInEx 5 plugin with Harmony; PlayerStats is a stand-in for a real game class
using BepInEx;
using BepInEx.Configuration;
using HarmonyLib;

[BepInPlugin("com.yourname.doublexp", "Double XP", "1.0.0")]
public class DoubleXpPlugin : BaseUnityPlugin
{
    internal static ConfigEntry<float> Multiplier;

    private void Awake()
    {
        Multiplier = Config.Bind("General", "Multiplier", 2.0f, "Experience multiplier");
        new Harmony("com.yourname.doublexp").PatchAll();
        Logger.LogInfo($"Double XP loaded, multiplier {Multiplier.Value}");
    }
}

[HarmonyPatch(typeof(PlayerStats), nameof(PlayerStats.GainExperience))]
internal static class GainExperiencePatch
{
    // Prefix: change the argument before the game uses it.
    private static void Prefix(ref int amount)
    {
        amount = (int)(amount * DoubleXpPlugin.Multiplier.Value);
    }
}
```

Rules that keep Harmony mods compatible with each other:

1. **Prefer postfixes,** then prefixes that do not skip the original. A prefix that returns false stops every other mod’s prefixes and the original from running.
2. **Avoid transpilers** unless nothing else works, and fail safely if the instruction pattern you expect is not found.
3. **Use a unique Harmony ID** (reverse domain style, like `com.yourname.modname`) so patches can be identified and removed.
4. **Patch the narrowest method** that does the job, and patch as few methods as you can.
5. **Log what you patch** at startup, so users and other modders can trace conflicts.

### 8.6 Mixins in Minecraft

Minecraft Java loaders use Mixin, a bytecode transformation library, for the same job. A mixin class describes changes to a game class with annotations: inject code at the head or return of a method, redirect a call, or modify a value. An injection that runs after a living entity jumps (not run):

```java
// not run: Fabric mixin for Minecraft 26.1; list it in rubymod.mixins.json
package com.example.rubymod.mixin;

import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(LivingEntity.class)
public abstract class LivingEntityJumpMixin {
    @Inject(method = "jumpFromGround", at = @At("TAIL"))
    private void rubymod$afterJump(CallbackInfo ci) {
        // Runs after every jump by any living entity. Keep it cheap.
    }
}
```

The same compatibility rules apply as for Harmony: prefer injections over overwrites, prefix your handler names with your mod ID (`rubymod$`) to avoid clashes, and use loader events instead of mixins whenever the loader offers one.

### 8.7 If you make games: design for modders

If you build your own game (the *Unity and C#* and *Godot and GDScript* books cover that), these choices make it a good modding platform:

1. Keep content in documented data files, loaded the same way for base content and mods. Factorio’s base game is itself a mod called `base`.
2. Give everything stable, namespaced IDs, and never rename them.
3. Version your modding API, publish a changelog, and deprecate before you remove.
4. Provide a mods folder, a manifest format, load order rules and a conflict report.
5. Isolate errors: a broken mod should be disabled with a clear message, not crash the game.
6. Sandbox scripts if mods can be downloaded automatically.
7. Write logs that name the mod responsible for each error.
8. Ship your own tools: an editor, documentation, an example mod, and a way to publish.

Tinkerton does items 1, 4 and 5 in 250 lines, which shows how much modders gain from a little design.

### Exercises

1. Add optional dependencies to Tinkerton: a manifest field `optional` listing mods that should load first if present, but whose absence is not an error. Test it.
2. Give Tinkerton three mods `a`, `b`, `c` where `a` loads after `c` and `c` loads after `a`. Run it and read the error. Then explain why guessing an order would be worse.
3. Translate the Tinkerton manifest of `electric_tools` into a Factorio `info.json` dependencies list and a RimWorld `About.xml` fragment.
4. A Harmony prefix in your mod returns false to skip the original method. Another mod’s postfix on the same method stops working for some users. Explain why, and rewrite the plan using a postfix.

# Part IV: Field Guide

## Chapter 9: Modding the Big Games

Every modding community has its own tools, file layout, vocabulary and unwritten rules. This chapter is a field guide to the most modded games and engines: what you can change, which tools to install, where mods live, where they are shared, and the first steps of a first mod. Versions and tools were checked in December 2026; each section names where to find current documentation, because these ecosystems move quickly.

### 9.1 At a glance

| Game | Official support | Main languages and formats | Key tools | Main sharing sites |
| --- | --- | --- | --- | --- |
| Minecraft Java | Data and resource packs; code mods through community loaders | JSON, Java | Fabric, NeoForge, an IDE | Modrinth, CurseForge |
| Minecraft Bedrock | Add-ons and Script API | JSON, JavaScript or TypeScript | Bedrock add-on docs, VS Code | Marketplace (partners), community sites |
| Skyrim, Fallout 4, Starfield | Creation Kit | Plugins (.esp/.esm/.esl), Papyrus, C++ via script extenders | Creation Kit, xEdit, Mod Organizer 2, LOOT | Nexus Mods, Bethesda Creations |
| Stardew Valley | Community framework | JSON content packs, C# | SMAPI, Content Patcher | Nexus Mods, ModDrop, CurseForge |
| Terraria | Community framework | C# | tModLoader | Steam Workshop through tModLoader |
| Factorio | Full official API | Lua, PNG, locale files | Text editor, API docs | Factorio Mod Portal |
| RimWorld | Official XML and C# modding | XML, C# with Harmony | Development mode, Harmony | Steam Workshop, Ludeon forums |
| Garry’s Mod, s&box | Official | Lua (Garry’s Mod), C# (s&box) | Workshop tools, the s&box editor | Steam Workshop, sbox.game |
| Paradox strategy games | Official script modding | Paradox script, YAML localisation | Launcher, error log | Steam Workshop, Paradox Mods |
| Cities: Skylines II | Official editor and code modding | Assets, C# | In-game editor, Paradox toolchain | Paradox Mods |
| Unity or Unreal games without tools | None | C#, Lua (UE4SS) | BepInEx, MelonLoader, UE4SS | Thunderstore, Nexus Mods |

### 9.2 Minecraft: Java Edition

Java Edition has the largest code modding scene of any game, built entirely by the community. Three layers are available:

1. **Resource packs** replace textures, models, sounds and language files, with no loader (Chapter 5).
2. **Data packs** change recipes, loot, advancements, world generation and commands, with no loader (Chapter 6).
3. **Code mods** in Java need a loader. **Fabric** is lightweight, updates quickly to new versions, and patches the game with Mixin. **NeoForge** (a 2023 continuation of the long-running Forge project) has a larger built-in API and an event bus. Forge itself still serves older versions. Most mods support one loader; some support both through multi-loader setups.

Two changes reshaped Java modding in 2026. Mojang moved to year-based version numbers (26.1 was the first), and stopped obfuscating the game, so its class and method names are Mojang’s own readable names. From 26.1, mods are built with Java 25, Fabric’s Loom plugin no longer remaps the game, and Yarn mappings are no longer officially supported. Mods built for 1.21.11 and earlier need at least recompiling to run on 26.1.

**Start here:** install a current JDK and IntelliJ IDEA, generate a project with the Fabric template generator or the NeoForge MDK (mod development kit), run the included client launch configuration, and add one item as in Chapter 7. Use a separate launcher instance (Prism Launcher or the official launcher’s installations) for testing. Beginners who prefer visual tools can try MCreator, which generates mods without hand-written code.

**Documentation:** docs.fabricmc.net, docs.neoforged.net, and the Minecraft Wiki for data formats.

### 9.3 Minecraft: Bedrock Edition

Bedrock Edition (consoles, mobile and Windows) is modded through **add-ons**: behaviour packs (entity behaviour, items, blocks and loot in JSON) and resource packs (art and sound). Scripting uses JavaScript or TypeScript through Mojang’s Script API modules (such as `@minecraft/server`), which react to world events and change entities and blocks. Add-ons work on every Bedrock platform, which Java code mods cannot do. Commercial Bedrock content is sold through the Minecraft Marketplace by approved partners. **Documentation:** Microsoft Learn’s Minecraft Bedrock creator documentation.

### 9.4 Bethesda games: Skyrim, Fallout 4, Starfield

Bethesda’s Creation Engine games have some of the deepest official tools in gaming.

- **The Creation Kit** is Bethesda’s own editor, free on Steam, for building worlds, quests, dialogue, items and scripts. Starfield’s Creation Kit followed in 2024.
- **Plugins** hold game data as records. Master files (`.esm`) and plugins (`.esp`) load in order, and later plugins override earlier records. Light plugins (`.esl`, or ESL-flagged plugins) hold fewer records but do not use up the limited main plugin slots. Load order is everything: a wrong order can silently undo a mod’s changes.
- **Papyrus** is the scripting language (Chapter 7). **Script extenders** (SKSE for Skyrim, F4SE for Fallout 4, SFSE for Starfield) are community C++ projects that add native plugins and extra Papyrus functions. They depend on the exact game executable, so every game update breaks them until they update. Fallout 4’s 2024 next-generation update was a vivid example: script-extender mods stopped working until the community caught up.
- **Community tools:** xEdit (SSEEdit, FO4Edit) shows record-level conflicts between plugins and cleans accidental edits; Mod Organizer 2 and Vortex manage installs; LOOT suggests a load order.
- **Sharing:** Nexus Mods hosts most free mods. Bethesda’s own Creations system (Bethesda.net, in-game) hosts free mods and, since December 2023, paid content from Verified Creators.

**Start here:** in the Creation Kit, make a plugin that adds one weapon by duplicating an existing one and changing its stats and name. Load it, test it, then open your plugin in xEdit to see exactly which records you touched. Remove any record you changed by accident; these “dirty edits” cause conflicts with other mods.

### 9.5 Stardew Valley

Stardew Valley modding runs on **SMAPI**, the community mod loader, which the game’s developer has supported closely. Two kinds of mods sit on top of it:

- **Content packs** for frameworks such as Content Patcher: JSON that edits data and images (Chapter 6). Most new items, crops, characters, dialogue and visual changes are made this way, with no code.
- **Code mods** in C# (Chapter 7) for new behaviour, menus and systems.

The 1.6 update (2024) made the game far more data-driven: string item IDs, new data assets for machines, tools and locations, trigger actions and game state queries. Always prefix your IDs with your mod’s unique ID. In multiplayer, mods that add content usually need to be installed by every player.

**Start here:** install SMAPI, then Content Patcher. Copy the content pack from Chapter 6, run the game through SMAPI, and read SMAPI’s console for errors. SMAPI’s log parser (linked from the Stardew Valley wiki) turns a log into a readable report you can share when asking for help.

**Documentation:** the Modding pages of the Stardew Valley wiki and Content Patcher’s author guide.

### 9.6 Terraria

**tModLoader** is a free, separate Steam application: a modded build of Terraria with a C# API covering items, NPCs, tiles, projectiles, bosses, world generation, UI and multiplayer sync. It has an in-game mod browser backed by Steam Workshop, and compiles your C# source for you. Content classes extend `ModItem`, `ModNPC`, `ModTile`, `ModProjectile`, `ModPlayer` and `ModSystem`.

Terraria’s 1.4.5 update (“Bigger and Boulder”) arrived in January 2026. At the time of writing, tModLoader’s stable releases still track Terraria 1.4.4 while the team ports to 1.4.5, a job they expect to take many months. Check tModLoader’s monthly release notes before starting, and build against the current stable branch.

**Start here:** in tModLoader, open Workshop, Develop Mods, and create a mod from the built-in template. It generates a project with a sample sword. Change its stats, rebuild from the same menu, and test.

**Documentation:** the tModLoader GitHub wiki and the ExampleMod in tModLoader’s repository, which demonstrates almost every API feature.

### 9.7 Factorio

Factorio is a model of official mod support. The game’s own content is a mod called `base`; mods use the same Lua data stage and control stage APIs (Chapters 6 and 7); every API is documented at lua-api.factorio.com; the in-game mod browser installs from the official Mod Portal; and multiplayer servers make every player download the same mods automatically.

Version 2.0 (October 2024, alongside the Space Age expansion) brought large API changes, including `storage` replacing `global` and new recipe result formats. Version 2.1 went stable on 23 October 2026, which its developer describes as the game’s last major update, so the 2.1 API is a stable target for years. Mods declare the version they target with `factorio_version` in `info.json`.

**Start here:** Chapter 10 builds a complete Factorio mod.

### 9.8 RimWorld

RimWorld was designed for modding. Content is XML Defs (Chapter 6); behaviour is C# in assemblies, using Harmony for patches (Chapter 8). Each mod has an `About/About.xml` with a unique `packageId`, supported game versions and dependencies. A `LoadFolders.xml` file lets one mod ship separate folders for different game versions, such as `1.5/` and `1.6/`. Most players use Steam Workshop; Harmony itself is distributed as a Workshop mod that others depend on.

**Start here:** turn on Development mode in the options. Make a mod folder with `About/About.xml` and a `Defs` folder, copy one simple base ThingDef (such as a resource) into your own file with a new `defName`, change it, and look for red errors in the debug log. Then write a patch (Chapter 6) instead of a copy for your next change.

### 9.9 Garry’s Mod and s&box

Garry’s Mod (2006) is a physics sandbox whose content is almost entirely made by players: tools, weapons, game modes, maps and models, scripted in its Lua dialect (Chapter 7) and shared through Steam Workshop. Game modes such as Trouble in Terrorist Town and Prop Hunt began there.

Its successor, **s&box** from the same studio, launched on Steam on 28 April 2026 and became free to play on 15 December 2026. Built on Valve’s Source 2, it is less a game than a platform: creators build games in C# with its own editor and publish them for others to play, and the studio pays creators based on play. If you want your mods to grow into standalone games, s&box is worth a look.

### 9.10 Paradox strategy games

Crusader Kings III, Europa Universalis, Hearts of Iron IV, Stellaris and Victoria 3 are modded through plain-text script files in Paradox’s own `key = value` language, plus YAML localisation files. Mods can add events, decisions, characters, nations, technologies and interface changes; total conversions are common. Each game writes an `error.log` in its user folder, the essential debugging tool. Many Paradox games disable achievements when mods change the game’s checksum, so mod pages should say whether a mod is achievement-compatible. Mods are shared on Steam Workshop and on Paradox Mods, Paradox’s cross-platform mod service.

### 9.11 Cities: Skylines

The original Cities: Skylines (2015) has a huge Steam Workshop library of assets (built in its asset editor) and C# code mods. Cities: Skylines II uses Paradox Mods instead of Steam Workshop, with an in-game editor for maps and assets and an official code modding toolchain. Its developers have called the limited modding support at launch their biggest regret, and expanded the tools after release, which shows how much modding now matters to a game’s success.

### 9.12 Games without official tools

Many games have no modding support at all, but are still modded through community loaders:

- **Unity games** are commonly modded with **BepInEx** or **MelonLoader** plugins written in C#, patching game code with Harmony (Chapter 8). Mono builds are easier than IL2CPP builds, which need extra tooling.
- **Unreal Engine games** are commonly modded with **UE4SS** (Lua and C++ mods) and by adding `.pak` files that mount after the game’s own.
- **Thunderstore** and its mod managers are the home of many such communities, including Valheim, Risk of Rain 2 and Lethal Company; Nexus Mods hosts many more.

Working without official tools raises the stakes on Chapter 2: check the game’s terms before reverse engineering, keep mods single-player or on supported servers, and never touch anti-cheat. When a developer later adds official support, as Larian did for Baldur’s Gate 3 with an official mod manager and toolkit in 2024, move to it.

### Exercises

1. Choose one game from this chapter that you own. Follow its “Start here” steps until you have a mod that changes one visible thing. Write down every error you hit and how you fixed it.
2. A friend’s Skyrim mod list has 300 plugins and their new armour mod does nothing. List three things to check, in the order you would check them.
3. Compare how Factorio and Stardew Valley handle mods in multiplayer. Which approach is easier for players, and why?
4. You want to mod a Unity game with no official support. Write the five-step plan you would follow, including the checks from Chapter 2.

# Part V: Shipping

## Chapter 10: A Complete Mod, Start to Finish

This chapter builds one real mod from idea to release: **Reinforced Gears** for Factorio 2.1. It adds a mid-game part, unlocks it with research, works it into a base-game recipe, adds a player setting, and tracks a milestone at runtime. Along the way it uses everything from Parts I to IV: data, scripts, localisation, testing and packaging. Factorio is the example because its official API is stable and documented, and because its Lua logic can be tested outside the game. The steps transfer to any game.

### 10.1 Write a one-page design

Before any code, write down what the mod does and what it does not do:

- **Goal:** give steel a mid-game use in machinery, without adding a new production chain.
- **Content:** one item (reinforced gear: 2 iron gear wheels and 1 steel plate, 2 seconds), unlocked by a technology after steel processing.
- **Integration:** the base engine unit recipe uses 1 reinforced gear instead of its plain gear.
- **Script:** count reinforced gears each player crafts by hand and print a message at every milestone; the milestone size is a map setting.
- **Out of scope:** new machines, new graphics beyond an icon, changes to other mods’ recipes.
- **Compatibility:** if another mod has already changed the engine recipe so it has no plain gear, change nothing.
- **Saves:** safe to add to an existing save; safe to remove (the item disappears; engine recipes return to normal).

This page answers most future questions from players, and it stops the mod growing without a decision.

### 10.2 The file layout

```text
reinforced-gears/
  info.json              identity, version, target game version, dependencies
  settings.lua           mod settings (settings stage)
  data.lua               new prototypes (data stage, first pass)
  data-updates.lua       changes to other prototypes (data stage, second pass)
  control.lua            runtime script (control stage)
  locale/en/locale.cfg   every player-visible string
  graphics/icons/reinforced-gear.png
  thumbnail.png          144x144 image for the mod portal
  changelog.txt          shown in the in-game mod browser
```

### 10.3 Identity: info.json

```json
{
  "name": "reinforced-gears",
  "version": "1.0.0",
  "title": "Reinforced Gears",
  "author": "YourName",
  "factorio_version": "2.1",
  "description": "Adds reinforced gears, a mid-game part made from gears and steel, with a milestone tracker.",
  "dependencies": ["base >= 2.1.0"]
}
```

`name` is the permanent ID and must never change. `version` follows semantic versioning. `factorio_version` declares the major game version the mod targets; the game will not load a mod built for a different one.

### 10.4 A player setting: settings.lua

```lua
data:extend({
  {
    type = "int-setting",
    name = "reinforced-gears-milestone",
    setting_type = "runtime-global",
    default_value = 100,
    minimum_value = 10,
    maximum_value = 10000,
    order = "a"
  }
})
```

`runtime-global` means one value per save, changeable while playing, and the same for every player in multiplayer. Every setting name is prefixed with the mod name, because settings share one global namespace.

### 10.5 Content: data.lua

```lua
local MOD = "__reinforced-gears__"

data:extend({
  {
    type = "item",
    name = "reinforced-gear",
    icon = MOD .. "/graphics/icons/reinforced-gear.png",
    icon_size = 64,
    subgroup = "intermediate-product",
    order = "c[iron-gear-wheel]-b[reinforced-gear]",
    stack_size = 100
  },
  {
    type = "recipe",
    name = "reinforced-gear",
    enabled = false,
    energy_required = 2,
    ingredients = {
      { type = "item", name = "iron-gear-wheel", amount = 2 },
      { type = "item", name = "steel-plate", amount = 1 }
    },
    results = { { type = "item", name = "reinforced-gear", amount = 1 } }
  },
  {
    type = "technology",
    name = "reinforced-gears",
    icon = MOD .. "/graphics/icons/reinforced-gear.png",
    icon_size = 64,
    prerequisites = { "steel-processing" },
    effects = { { type = "unlock-recipe", recipe = "reinforced-gear" } },
    unit = {
      count = 50,
      ingredients = { { "automation-science-pack", 1 }, { "logistic-science-pack", 1 } },
      time = 15
    }
  }
})
```

Three details are worth noticing. `__reinforced-gears__` is how a Factorio path refers to a mod’s own folder. The recipe starts disabled because the technology enables it. And `order` sorts the item next to the iron gear wheel in menus, so it feels like part of the base game.

### 10.6 Integration: data-updates.lua

```lua
-- Runs after every mod's data.lua, so other mods' recipes exist by now.
-- Make the base game's engine unit use one reinforced gear instead of its
-- plain gears, if (and only if) the recipe looks the way we expect.
local engine = data.raw.recipe["engine-unit"]
if engine and engine.ingredients then
  for _, ingredient in pairs(engine.ingredients) do
    if ingredient.name == "iron-gear-wheel" then
      ingredient.name = "reinforced-gear"
      ingredient.amount = 1
    end
  end
end
```

This is a patch, not an override (Chapter 6). It edits one ingredient in place and leaves the rest of the recipe, including any other mod’s changes, untouched. If the recipe is missing or has no plain gear, it does nothing, which is exactly the compatibility promise in the design.

### 10.7 Behaviour: control.lua

```lua
-- Runtime script: count reinforced gears each player crafts by hand and
-- announce a milestone every N gears (N comes from the mod setting).

local function init_storage()
  storage.crafted = storage.crafted or {}
end

script.on_init(init_storage)                 -- new save, or mod added to a save
script.on_configuration_changed(init_storage) -- mod or game version changed

script.on_event(defines.events.on_player_crafted_item, function(event)
  if event.item_stack.name ~= "reinforced-gear" then return end
  local index = event.player_index
  local before = storage.crafted[index] or 0
  local after = before + event.item_stack.count
  storage.crafted[index] = after

  local step = settings.global["reinforced-gears-milestone"].value
  if math.floor(after / step) > math.floor(before / step) then
    local player = game.get_player(index)
    player.print({ "reinforced-gears.milestone", math.floor(after / step) * step })
  end
end)
```

`on_init` runs when the mod first meets a save, including an old save the player adds it to. `on_configuration_changed` runs when mods or the game update, and calling the same initialiser there means a save made with an older version gets any new storage fields. The milestone check compares before and after with integer division, so crafting 40, then 50, then 30 gears announces 100 exactly once, even though no single craft landed on 100. The message is a localised string reference, not English text, so translators can change it.

### 10.8 Words: locale/en/locale.cfg

```ini
[item-name]
reinforced-gear=Reinforced gear

[item-description]
reinforced-gear=A steel-banded gear for engines and heavy machinery.

[technology-name]
reinforced-gears=Reinforced gears

[mod-setting-name]
reinforced-gears-milestone=Milestone size

[reinforced-gears]
milestone=You have crafted __1__ reinforced gears.
```

`__1__` is replaced by the first parameter passed with the string. A translator adds `locale/de/locale.cfg` with the same keys, and the mod speaks German with no code change.

### 10.9 Test the logic outside the game

Starting Factorio to test a typo is slow. A small harness that imitates the API calls the mod uses lets you run the mod’s Lua in seconds. This harness provides `data`, `data:extend`, a simplified copy of the base engine recipe, and the runtime objects the control script touches:

```lua
-- A stand-in for the parts of Factorio's API the example mod touches.
-- It lets you run the mod's logic in a plain Lua interpreter. It is NOT Factorio:
-- the real game checks every prototype field, which this harness does not.
local harness = {}

-- Data stage --------------------------------------------------------------
data = { raw = { item = {}, recipe = {}, technology = {}, ["int-setting"] = {} } }
function data:extend(list)
  for _, proto in ipairs(list) do
    assert(proto.type and proto.name, "prototype needs type and name")
    self.raw[proto.type] = self.raw[proto.type] or {}
    self.raw[proto.type][proto.name] = proto
  end
end
-- A simplified copy of the base game's engine recipe, for data-updates.lua to find.
data.raw.recipe["engine-unit"] = {
  type = "recipe", name = "engine-unit", energy_required = 10,
  ingredients = {
    { type = "item", name = "steel-plate", amount = 1 },
    { type = "item", name = "iron-gear-wheel", amount = 1 },
    { type = "item", name = "pipe", amount = 2 },
  },
  results = { { type = "item", name = "engine-unit", amount = 1 } },
}

-- Runtime stage -----------------------------------------------------------
harness.handlers, harness.messages = {}, {}
storage = {}
defines = { events = { on_player_crafted_item = 1 } }
script = {
  on_init = function(f) harness.on_init = f end,
  on_configuration_changed = function(f) harness.on_config = f end,
  on_event = function(id, f) harness.handlers[id] = f end,
}
game = {
  get_player = function(i)
    return { index = i, print = function(msg)
      table.insert(harness.messages, { player = i, key = msg[1], arg = msg[2] })
    end }
  end,
}
function harness.craft(player_index, count)
  harness.handlers[defines.events.on_player_crafted_item]({
    player_index = player_index,
    item_stack = { name = "reinforced-gear", count = count },
  })
end
return harness
```

A Python driver runs the mod’s stages in the game’s order against the harness, then checks the results:

```python
"""Run the Reinforced Gears mod against harness.lua and check the results.
Needs: pip install lupa.  Uses Lua 5.4 (Factorio embeds a modified Lua 5.2;
nothing in this mod depends on the difference)."""
from pathlib import Path
from lupa import lua54

MOD = Path(__file__).parent / "reinforced-gears"
lua = lua54.LuaRuntime(unpack_returned_tuples=True)
run = lambda name: lua.execute((MOD / name).read_text())

h = lua.execute((Path(__file__).parent / "harness.lua").read_text())
for stage in ("settings.lua", "data.lua", "data-updates.lua"):
    run(stage)

raw = lua.globals().data.raw
setting = raw["int-setting"]["reinforced-gears-milestone"]
assert raw.item["reinforced-gear"].stack_size == 100
assert raw.recipe["reinforced-gear"].enabled is False
engine = [(i.name, i.amount) for i in raw.recipe["engine-unit"].ingredients.values()]
print("engine-unit ingredients:", engine)
assert ("reinforced-gear", 1) in engine

# runtime: settings.global is built from the setting's default value
lua.execute(f'settings = {{ global = {{ ["reinforced-gears-milestone"] = '
            f'{{ value = {setting.default_value} }} }} }}')
run("control.lua")
h.on_init()
for count in (40, 50, 30, 85):      # player 1 crafts 205 gears in four batches
    h.craft(1, count)
h.craft(2, 99)                       # player 2 stays below the first milestone
print("crafted:", dict(lua.globals().storage.crafted))
for m in h.messages.values():
    print("message to player", m.player, "->", m.key, m.arg)
assert [m.arg for m in h.messages.values()] == [100, 200]
print("all checks passed")
```

```text
$ python3 run_harness.py
engine-unit ingredients: [('steel-plate', 1), ('reinforced-gear', 1), ('pipe', 2)]
crafted: {1: 205, 2: 99}
message to player 1 -> reinforced-gears.milestone 100
message to player 1 -> reinforced-gears.milestone 200
all checks passed
```

The harness proves the logic: the engine recipe is patched, each player’s count is separate, and milestones fire exactly once each. It cannot prove that Factorio accepts every prototype field, that the icon loads, or that the technology appears in the tree. Only the game can.

### 10.10 Test in the game

The in-game tests could not be run for this book, because the game is not available in the environment where the examples were checked. This is the test plan to follow on your own machine, and it is the plan any professional mod release should pass:

1. Link the mod folder into Factorio’s `mods` folder (Chapter 3) and start the game. Fix any error the game reports while loading; it names the file and line.
2. Start a new freeplay game. Use the editor or cheat research to unlock steel processing, then confirm the Reinforced gears technology appears with the right icon, cost and prerequisite.
3. Research it, hand-craft 100 reinforced gears in batches, and confirm one milestone message.
4. Change the milestone size in map settings and confirm the new value takes effect.
5. Open the engine unit recipe and confirm it uses one reinforced gear.
6. Load a save made before the mod was installed. It must load without error, and the counter must start at zero.
7. Remove the mod and load the save again. Factorio should report the removed item and recipe and continue.
8. Host a local multiplayer game with a second client and craft on both. Each player gets their own messages, and no desync occurs.

### 10.11 Package and publish

The packaging script from Chapter 12 checks `info.json`, leaves out work files such as a stray `.psd`, names the zip as Factorio requires (`name_version.zip`, with a top folder of the same name), and refuses to overwrite a version that was already built:

```text
$ python3 pack_mod.py reinforced-gears dist
wrote reinforced-gears_1.0.0.zip: 9 files, 3349 bytes
sha256 298b258487b5a9625b6c24f03accba29548b7e30b0a4ef724777eb8e53cd5352
$ python3 pack_mod.py reinforced-gears dist
reinforced-gears_1.0.0.zip already exists: bump the version first
```

To publish, sign in to the Factorio Mod Portal with your Factorio account, create a new mod, and upload the zip; the portal reads the name, title and version from `info.json`. Add a description written from your design page, screenshots, tags and a source link. Later versions are uploaded the same way, and the in-game mod browser offers them to players automatically.

### Exercises

1. Add a second setting, `reinforced-gears-announce`, a boolean that turns milestone messages off. Update `control.lua` and the harness test so both values are checked.
2. Extend the harness with a recipe from an imaginary mod that has already replaced the engine’s gear. Show that `data-updates.lua` leaves it alone.
3. Add a German locale file for every string in Section 10.8.
4. Version 1.1.0 changes `storage.crafted` from a number per player to a table `{ total = n, last_tick = t }`. Write the code in `on_configuration_changed` that converts old saves.

## Chapter 11: Testing, Debugging and Compatibility

Players judge a mod by whether it breaks their game. This chapter turns testing from “I played it for five minutes” into a routine: automated checks on every change, a repeatable in-game plan before every release, a fast method for finding which mod is guilty, and practices that keep your mod compatible with the rest of a player’s load order.

### 11.1 Layers of testing

| Layer | What it catches | Cost | When |
| --- | --- | --- | --- |
| Static checks | Broken JSON or XML, syntax errors, missing files, bad IDs | Seconds | Every save, every commit |
| Unit tests | Wrong logic in your own functions | Seconds | Every commit |
| Harness tests | Mod logic against a stand-in API (Chapter 10) | Seconds | Every commit |
| In-game smoke test | The mod loads and its main feature works | Minutes | Every build you hand to anyone |
| Full test plan | New save, old save, removal, settings, multiplayer, popular mods | An hour or more | Every release |

The cheap layers run constantly so the expensive ones find only the problems that need a human. Linters help with the cheapest layer: luacheck for Lua, your IDE’s analysers for C# and Java, JSON Schema validation in your editor.

### 11.2 Unit tests for a loader

Tinkerton’s loader ships with tests written with Python’s built-in `unittest` module. They check version rules, load order, cycle detection, the delete marker, and the whole game loaded with the sample mods:

```python
"""Tests for the Tinkerton loader. Run: python3 -m unittest test_tinkerton -v"""
import unittest
from tinkerton import satisfies, load_order, merge, ModError, load_game


class VersionRules(unittest.TestCase):
    def test_ranges(self):
        self.assertTrue(satisfies("1.2.0", ">=1.2.0, <2.0.0"))
        self.assertFalse(satisfies("2.0.0", ">=1.2.0, <2.0.0"))

    def test_caret_and_tilde(self):
        self.assertTrue(satisfies("1.9.4", "^1.2"))
        self.assertFalse(satisfies("2.0.0", "^1.2"))
        self.assertTrue(satisfies("1.2.9", "~1.2.3"))
        self.assertFalse(satisfies("1.3.0", "~1.2.3"))


class LoadOrder(unittest.TestCase):
    def mods(self, **deps):
        return {k: {"dependencies": {d: "*" for d in v}, "load_after": []}
                for k, v in deps.items()}

    def test_dependencies_first(self):
        order = load_order(self.mods(b=["a"], a=[], c=["b"]))
        self.assertEqual(order, ["a", "b", "c"])

    def test_cycle_is_reported(self):
        with self.assertRaises(ModError):
            load_order(self.mods(a=["b"], b=["a"]))


class Merging(unittest.TestCase):
    def test_delete_marker(self):
        data, prov = {"items": {"x": {"v": 1}, "y": {"v": 2}}}, {}
        merge(data, {"items": {"x": {"__delete__": True}}}, "m", prov)
        self.assertNotIn("x", data["items"])
        self.assertIn("y", data["items"])


class WholeGame(unittest.TestCase):
    def test_sample_mods(self):
        data, order, report, conflicts = load_game()
        self.assertEqual(data["recipes"]["iron_plate"]["time"], 1.6)
        self.assertIn("items.iron_plate.value", conflicts)
        self.assertNotIn("ancient_mod", order)


if __name__ == "__main__":
    unittest.main()
```

```text
$ python3 -m unittest test_tinkerton -v
test_cycle_is_reported (test_tinkerton.LoadOrder.test_cycle_is_reported) ... ok
test_dependencies_first (test_tinkerton.LoadOrder.test_dependencies_first) ... ok
test_delete_marker (test_tinkerton.Merging.test_delete_marker) ... ok
test_caret_and_tilde (test_tinkerton.VersionRules.test_caret_and_tilde) ... ok
test_ranges (test_tinkerton.VersionRules.test_ranges) ... ok
test_sample_mods (test_tinkerton.WholeGame.test_sample_mods) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.600s

OK
```

The last test is the most valuable kind for a mod: it loads real data the way players will and checks the outcome. When a future change breaks the halved smelting time or hides the conflict report, this test fails before any player sees it.

### 11.3 A debugging method

Good debuggers follow the same five steps every time:

1. **Reproduce.** Find exact steps that make the bug happen every time, with a specific save and mod list.
2. **Read the first error** in the log. Note the file, line and mod name it mentions.
3. **Minimise.** Remove everything not needed to reproduce: other mods, unrelated settings, extra steps.
4. **Form one hypothesis and test it** with a single change. If you change three things at once, you learn nothing.
5. **Fix, then add a test** that would have caught the bug, so it never returns.

### 11.4 Finding the guilty mod by halving

When a player with 200 mods reports a problem, do not test mods one by one. Disable half of the list. If the problem disappears, the cause is in the disabled half; if not, it is in the enabled half. Repeat on the guilty half. Each round halves the suspects, so 200 mods need at most 8 rounds, because 2 to the power of 8 is 256. This is binary search, and mod managers such as Mod Organizer 2 make it fast with profiles. Two cautions: keep dependencies together when you split, and remember that some bugs need two mods at once, which shows up as the problem vanishing from both halves.

### 11.5 Compatibility by design

Most compatibility problems are avoidable:

- **Patch, do not override** (Chapter 6). Change the field you need, not the whole record.
- **Namespace everything** (Chapter 4): IDs, settings, save data, hook names, network messages.
- **Check before you change.** Code such as the engine-recipe patch in Chapter 10 tests that its target looks as expected.
- **Load in the right pass.** Use the game’s later passes (`data-updates.lua`, `data-final-fixes.lua`, `loadAfter`) to adjust content after other mods add it, rather than demanding a fixed load order from players.
- **Offer an API** if other mods will extend yours: a documented function, event or data field is easier to support than other modders patching your internals.
- **Write compatibility patches** for popular mods that conflict with yours, applied only when that mod is present (RimWorld’s `PatchOperationFindMod`, Factorio’s optional dependencies, Fabric’s `recommends`).

File-level conflicts are worth checking automatically for asset mods. This tool lists every file that several mods provide and names the winner in load order. Most games and mod managers treat paths as case-insensitive, so it compares lower-case paths:

```python
"""Show which files several mods replace, and which mod wins.
Usage: python3 find_overrides.py modA modB modC   (folders, in load order)"""
import sys
from collections import defaultdict
from pathlib import Path


def overrides(mod_folders):
    owners = defaultdict(list)
    for folder in mod_folders:
        for path in Path(folder).rglob("*"):
            if path.is_file():
                rel = path.relative_to(folder).as_posix().lower()  # most games ignore case
                owners[rel].append(Path(folder).name)
    return {rel: names for rel, names in owners.items() if len(names) > 1}


if __name__ == "__main__":
    clashes = overrides(sys.argv[1:])
    if not clashes:
        print("no overlapping files")
    for rel, names in sorted(clashes.items()):
        print(f"{rel}\n    provided by {', '.join(names)}; winner: {names[-1]}")
```

Three test mods, where two ship the same armour texture with different capitalisation:

```text
$ python3 find_overrides.py HD_Textures Better_Iron Lore_Fix
textures/armor/iron_d.dds
    provided by HD_Textures, Better_Iron; winner: Better_Iron
```

### 11.6 Performance

A mod that costs one millisecond per frame takes about 6% of a 60 frames per second budget (each frame has 16.7 ms). Measure before you optimise. Factorio can show per-mod script time in its debug options; Minecraft Java has community profilers such as spark; Unity games can be profiled with the Unity Profiler only when a development build is available, otherwise by timing your own code. Common fixes: move work from per-tick handlers to events, spread scans across ticks, cache results, and avoid creating many temporary objects in hot loops.

### 11.7 Bug reports that help

Ask players for reports in a fixed shape, and write yours the same way when you report a bug to another modder:

```text
Mod version:      Reinforced Gears 1.0.0
Game version:     Factorio 2.1.x
Other mods:       (attach the mod list or the full log)
What I did:       1. ... 2. ... 3. ...
What I expected:  ...
What happened:    ...
Log:              (attach the log file; do not paste only the last line)
Save:             (attach if the bug depends on the save)
```

Put this template in your mod page, your issue tracker and your Discord’s support channel. It halves the time spent asking follow-up questions.

### Exercises

1. Add a test to `test_tinkerton.py` that checks a mod whose dependency exists but is too old is skipped with the right message.
2. A player has 150 mods and a crash. How many halving rounds do you need in the worst case? Show the calculation.
3. Run `find_overrides.py` on two of your own folders that share some file names. Then change it to also report files whose names differ only in case, as a warning.
4. Write a smoke-test checklist of no more than five steps for the Stardew Valley content pack in Chapter 6.

## Chapter 12: Packaging and Publishing

A mod is not finished until strangers can install it, understand it and trust it. This chapter covers what goes into a release, how to build releases reliably with a script, how to write a mod page that answers questions before they are asked, and how the main publishing platforms differ.

### 12.1 What goes into a release

Ship exactly what the game loads, plus three small text files:

- **The mod files** the game needs, in the folder structure it expects.
- **A licence** (Chapter 2), so others know what they may do with your work.
- **A readme** or description file: what the mod does, requirements, credits.
- **A changelog,** newest version first, in the format the platform shows (Factorio’s in-game browser parses `changelog.txt` with strict rules).

Leave out source art, editor project files, test saves, logs, `.git` folders and anything with personal paths or names in it. Every extra file is a download cost for players, and some (old builds, debug DLLs) cause real bugs.

### 12.2 Build releases with a script

Zipping a folder by hand works until the day you forget a file or include a 300 MB Blender project. A packaging script makes every release identical and checked. This one is written for Factorio’s rules, and adapts easily to other games:

```python
"""Package a Factorio-style mod folder into a release zip, with checks.

Usage: python3 pack_mod.py path/to/mod-folder [output-dir]
Checks info.json, refuses to overwrite a released version, leaves out
work files, and prints the zip's SHA-256 so you can verify uploads.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

EXCLUDE_DIRS = {".git", ".vscode", ".idea", "__pycache__", "src-art"}
EXCLUDE_SUFFIXES = {".psd", ".kra", ".blend", ".blend1", ".xcf", ".zip", ".log"}
REQUIRED = ("name", "version", "title", "author", "factorio_version")


def check_info(folder):
    info = json.loads((folder / "info.json").read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if k not in info]
    if missing:
        raise SystemExit(f"info.json is missing: {', '.join(missing)}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", info["version"]):
        raise SystemExit("version must look like 1.2.3")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", info["name"]):
        raise SystemExit("name may use only letters, digits, - and _")
    return info


def files_to_ship(folder):
    for path in sorted(folder.rglob("*")):
        rel = path.relative_to(folder)
        if path.is_dir() or EXCLUDE_DIRS & set(rel.parts):
            continue
        if path.suffix.lower() in EXCLUDE_SUFFIXES or path.name.startswith("."):
            continue
        yield path, rel


def pack(folder, out_dir):
    info = check_info(folder)
    stem = f"{info['name']}_{info['version']}"
    target = out_dir / f"{stem}.zip"
    if target.exists():
        raise SystemExit(f"{target.name} already exists: bump the version first")
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for path, rel in files_to_ship(folder):
            z.write(path, f"{stem}/{rel.as_posix()}")   # forward slashes on every OS
            count += 1
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"wrote {target.name}: {count} files, {target.stat().st_size} bytes")
    print(f"sha256 {digest}")
    return target


if __name__ == "__main__":
    src = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.parent / "dist"
    pack(src, out)
```

Run on the Chapter 10 mod (with a stray `notes.psd` in the folder to prove the filter works), it produced a zip with these nine files and nothing else:

```text
reinforced-gears_1.0.0/changelog.txt
reinforced-gears_1.0.0/control.lua
reinforced-gears_1.0.0/data-updates.lua
reinforced-gears_1.0.0/data.lua
reinforced-gears_1.0.0/graphics/icons/reinforced-gear.png
reinforced-gears_1.0.0/info.json
reinforced-gears_1.0.0/locale/en/locale.cfg
reinforced-gears_1.0.0/settings.lua
reinforced-gears_1.0.0/thumbnail.png
```

Two details prevent common failures. Zip entries always use forward slashes, because a zip built on Windows with backslashes can fail to load on Linux servers. And the script refuses to rebuild a version that already exists, which enforces the rule that a published version number never points at two different files.

The printed SHA-256 checksum is a fingerprint of the exact file. Publish it in your release notes; players and server owners can confirm that the file they downloaded is the one you built.

### 12.3 Automate it

Once the build is a script, a continuous integration (CI) service can run your tests and build the zip on every change. A GitHub Actions workflow that runs the Tinkerton tests on every push and builds a release zip whenever you push a version tag (not run; save it as `.github/workflows/release.yml` and adjust paths):

```yaml
# not run: GitHub Actions workflow
name: test-and-package
on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Unit tests
        run: python -m unittest discover -s tinkerton -v
      - name: Validate JSON
        run: find . -name "*.json" -print0 | xargs -0 -n1 python -m json.tool > /dev/null
      - name: Package
        if: startsWith(github.ref, 'refs/tags/v')
        run: python tools/pack_mod.py reinforced-gears dist
      - uses: actions/upload-artifact@v4
        if: startsWith(github.ref, 'refs/tags/v')
        with:
          name: release-zip
          path: dist/*.zip
```

Several platforms (Modrinth, CurseForge and the Factorio Mod Portal among them) offer upload APIs, so a workflow can also publish the zip. Keep API tokens in the CI service’s encrypted secrets, never in the repository.

### 12.4 The mod page

Your mod page is your mod’s front door, its manual and its support desk. A page that answers the common questions prevents most support requests. Include, in this order:

1. **A one-sentence summary** that says what the mod does in plain words.
2. **Screenshots or a short GIF** of the main feature. Most players decide here.
3. **Features,** as a short list.
4. **Requirements:** game version, required frameworks and mods, with links.
5. **Installation,** especially if anything differs from the platform’s normal process.
6. **Compatibility:** known conflicts, mods it works well with, multiplayer support, whether it is safe to add to or remove from a save.
7. **Settings** and what each one does.
8. **Known issues,** honestly.
9. **Changelog,** or a link to it.
10. **Credits and permissions:** who helped, which assets you used with permission, and what others may do with your work.
11. **How to report a bug,** with the template from Chapter 11.

### 12.5 Where to publish

| Platform | Games | What to know |
| --- | --- | --- |
| Nexus Mods | Thousands, strongest for Bethesda games, Stardew Valley, Baldur’s Gate 3, Cyberpunk 2077 | Free; detailed permission settings; Vortex manager and collections; an author rewards programme |
| Steam Workshop | Games that integrate it (RimWorld, Garry’s Mod, Cities: Skylines, tModLoader and many more) | One-click subscription and automatic updates; uploaded through the game or its tools; you must accept the Workshop legal agreement |
| CurseForge | Minecraft, World of Warcraft and many others | Large audience; a creator rewards programme; upload API |
| Modrinth | Minecraft (Java mods, plugins, resource packs, data packs, shaders, modpacks) | Open source platform; review before listing; shares revenue with creators; upload API |
| Factorio Mod Portal | Factorio | The only source the in-game browser uses; upload API |
| Thunderstore | Many Unity and Unreal games without official support | Mod manager integration; packages declare dependencies |
| Paradox Mods | Paradox games, Cities: Skylines II | Cross-platform; the only official channel for Cities: Skylines II |
| Bethesda Creations | Skyrim, Fallout 4, Starfield | Console support; free mods and paid Verified Creator content |

Publish where the game’s players already look. Publishing on two platforms doubles your reach, and also your support load; keep version numbers and changelogs identical across both.

### 12.6 Releasing well

- Release when you can be around for a day or two to answer the first bug reports.
- Ship a small fix release quickly when an early bug appears; players forgive bugs that are fixed fast.
- Never delete a published version that players depend on without warning, because it breaks their saves and modpacks.
- Announce breaking changes in the changelog and the mod description before you ship them.

### Exercises

1. Adapt `pack_mod.py` for a Stardew Valley content pack: read `manifest.json` instead of `info.json`, require `Name`, `Author`, `Version`, `UniqueID` and `ContentPackFor`, and name the zip `Name-Version.zip`.
2. Add a check to `pack_mod.py` that fails the build if `changelog.txt` does not mention the version being packaged.
3. Write the mod page for Reinforced Gears using the eleven parts in Section 12.4. Keep the summary under 25 words.

## Chapter 13: Version Control and Maintenance

Most of a successful mod’s life happens after its first release: game updates, bug reports, new features, other mods changing around it. This chapter covers Git habits for mods, how to support several game versions, how to change data without breaking saves, and how to keep a mod alive without burning out.

### 13.1 Git for mods

Put every mod in a Git repository from its first file. *Git, the Command Line and Developer Tools* in this library teaches Git in depth; the essentials for mods are:

- Commit small, focused changes with messages that say why (“Patch engine recipe in data-updates so other mods’ changes survive”).
- Keep generated files out of the repository with a `.gitignore`:

```text
# build output
dist/
*.zip
# editor and OS clutter
.vscode/
.idea/
.DS_Store
Thumbs.db
# source-art backups and caches
*.blend1
*.kra~
__pycache__/
# logs and local test saves
*.log
test-saves/
```

- Store large binary source art with Git LFS (Large File Storage), or outside the repository, because Git keeps every version of every file forever.
- Tag every release (`git tag v1.0.0`), so you can always rebuild exactly what players have.
- Host the repository publicly if you want contributions and transparency; a public repository also proves your releases contain no hidden code.

### 13.2 Supporting several game versions

When a game update breaks mods, players split: some update immediately, others stay on the old version until their favourite mods catch up. Three strategies, from simplest to most flexible:

| Strategy | How | When to use |
| --- | --- | --- |
| Latest only | Update to the new game version and stop supporting the old one | Small mods, or games with fast player adoption |
| Release branches | A Git branch per game version (`main` for the newest, `release/1.5` for the older); fixes are cherry-picked between them | Code mods whose code differs between versions |
| Versioned folders | One package with a folder per game version, chosen by the game | Games that support it, such as RimWorld’s `LoadFolders.xml` |

Whatever you choose, state it on the mod page: “1.x supports game 1.5; 2.x supports game 1.6 and is the only one receiving features.”

### 13.3 Changing data without breaking saves

Saves remember your mod’s IDs and data. Treat them as a public interface.

- **Never rename or reuse an ID.** To replace an item, add the new one, convert the old one, and keep the old ID registered until the conversion has run.
- **Write migrations.** Factorio runs migration files in a mod’s `migrations` folder once per save, and its `on_configuration_changed` event lets scripts upgrade their `storage`. Many other games offer similar hooks; where they do not, version your save data (store a `data_version` number) and upgrade it on load.
- **Test with old saves.** Keep a folder of saves made with each released version of your mod, and load every one before each release.
- **Make removal safe where you can.** Clean up your additions when the game offers a way to detect removal, and document what is left behind when it does not.

### 13.4 When the game updates

1. Read the developer’s patch notes and modding changelogs the day they appear. Many developers publish API changes ahead of release, and test builds (experimental branches, snapshots, public betas) let you update before players arrive.
2. Update frameworks and dependencies first; your mod cannot load before they do.
3. Run your automated checks, then the full test plan from Chapter 10.
4. Release with a clear changelog line: “Updated for game 2.1. No gameplay changes.”
5. Tell players on the mod page while the update is in progress, so they do not flood you with “is it dead?” comments.

### 13.5 Working with others

- Use an issue tracker (GitHub Issues or similar) as the single list of bugs and requests.
- Ask contributors to send changes as pull requests, and review them the way you review your own code.
- Write a short `CONTRIBUTING.md`: how to build, how to test, code style, and the licence contributions fall under.
- Credit every contributor in the changelog and the mod page.

### 13.6 Ending well

Every mod eventually stops being developed. End it on purpose:

- Say so clearly on the mod page, with the last supported game version.
- If you are willing, invite someone to take it over, transfer it on the platform properly, and announce the new maintainer.
- Give it an open licence that lets others continue it, if you have not already.
- Leave the last working version available.

Modding is a hobby for most people. Set limits on support hours, mute channels that drain you, and remember that a finished small mod is worth more than an abandoned big one.

### Exercises

1. Initialise a Git repository for your Tinkerton mods, add the `.gitignore` from Section 13.1, make three commits and tag one as `v1.0.0`.
2. Your item `copper_wire` must be renamed `wire_copper` for consistency. Write the step-by-step plan that keeps existing saves working.
3. Write the changelog entries for versions 1.0.0, 1.0.1 (a fix) and 1.1.0 (a feature) of Reinforced Gears, in Factorio’s changelog format.

## Chapter 14: Building a Modding Community

The best mods have communities around them: players who report bugs well, translators, artists, other modders building add-ons. This chapter covers documentation, support, feedback, translation, collaboration and showcasing, and ends with how modding can become a career.

### 14.1 Documentation that scales

Every question you answer in documentation is a question you never answer again. Layer your documentation:

1. **The mod page** for players (Chapter 12).
2. **A FAQ** for the questions people actually ask; add to it whenever you answer the same thing twice.
3. **A wiki or docs site** for large mods: items, mechanics, settings, compatibility.
4. **Developer documentation** if other mods extend yours: your API, events and data formats, with an example add-on.

### 14.2 Support without burnout

- Choose one or two support channels (an issue tracker for bugs, a Discord server or forum for discussion) and say so on the mod page. Answering in five places means answering everything five times.
- Use the bug report template (Chapter 11) and kindly ask for the log every time.
- Label and prioritise: crashes and save corruption first, then broken features, then requests.
- Recruit help: experienced players can answer common questions, and trusted helpers can moderate.
- Write rules for your community spaces and enforce them consistently.

### 14.3 Handling feedback

Most feedback is a gift, even when it is blunt. Look for the problem behind a complaint: “this mod is too grindy” may really mean one recipe is badly balanced. Thank people for reports, say what you will and will not change, and explain why, referring back to your design page (Chapter 10). You do not have to accept every request; a focused mod is better than one that tries to please everyone. Abuse is different: you never owe anyone your time when they are rude, and blocking is a legitimate tool.

### 14.4 Translations

Keep every player-visible string in the game’s localisation files from the first release (Chapter 10 did). Then:

- Accept translations as pull requests or through a community translation platform.
- Credit translators by name in the changelog and the mod page.
- When you add strings, mark which translations are incomplete, so translators know what to update.
- Never build sentences by joining fragments in code; word order differs between languages. Use whole strings with parameters, like `__1__` in Factorio.

### 14.5 Collaborating with other modders

Compatibility is a community effort. Contact authors of mods that overlap with yours early, agree on IDs or shared libraries, and offer compatibility patches both ways. Shared libraries and frameworks (Harmony, SMAPI’s APIs, Fabric API) exist because modders cooperated; when you build a feature other mods need, consider publishing it as a library. Mod jams and community events are a good way to meet collaborators and finish small projects quickly.

### 14.6 Showcasing your work

- A short video or GIF of the main feature does more than any paragraph.
- Devlogs (short posts about what you are building and why) build interest before release and show your thinking to future collaborators and employers.
- Release notes are marketing too: lead with what players will notice.

### 14.7 From modding to a career

Modding has launched many careers. Minh Le co-created Counter-Strike as a Half-Life mod before it became a commercial game. Dean Hall’s DayZ mod for Arma 2 led to a standalone DayZ game. Brendan Greene’s battle royale mods for the Arma games led to PlayerUnknown’s Battlegrounds. Many more developers were hired because a studio saw their mod.

A mod portfolio works because it is real, shipped work. To make yours count:

- Keep public repositories with clean code, a readme, tests and a changelog.
- Write up two or three mods as case studies: the problem, your design, the hard technical decision, the result (downloads, ratings, what players said).
- Show that you can work with others: contributors you managed, compatibility you negotiated, bugs you fixed from reports.
- Learn an engine directly too. Modding teaches you to work inside someone else’s code; *Unity and C#* and *Godot and GDScript* teach you to build your own.

### Exercises

1. Write a five-question FAQ for Reinforced Gears.
2. A user comments: “This mod ruined my save, worst mod ever.” Draft a calm reply that asks for exactly the information you need.
3. Plan a 30-second video for one of your mods: the shots, in order, and the one feature it must show.
4. Write a 300-word case study of a mod you built while working through this book, using the structure in Section 14.7.

# Appendices

## Appendix A: Exercise Solutions

Solutions with code were run, and the output shown is what they printed. Discussion questions have model answers; yours may differ and still be right.

### Chapter 1

1. Answers depend on the game. Evidence for official support: a `mods` folder, an official editor, documentation from the developer. Evidence for a community framework: a separate loader you install first. Evidence for asset replacement only: guides that tell you to copy files into the data folder.
2. (a) Balance. (b) Content, approaching an overhaul. (c) Utility. (d) Cosmetic.
3. One possible ladder: change the value of an existing fish item; replace one fish texture; add one new fish item that can be sold; add a script that gives the fish when the player uses a rod at water; add five fish, a rod and a setting for catch rate; only then add a fishing minigame.

### Chapter 2

1. Answers depend on the game. A good summary names what is allowed (for example, sharing free mods), what is forbidden (for example, selling them or redistributing game files) and anything about online play.
2. The edited file contains the developer's original work, so sharing it redistributes their copyrighted file. Better: ship only new files the game loads alongside the original (an override or add-on), or ship a patch that applies the change on the player's machine.
3. (a) Acceptable: you run the server and server-side mods are the supported route. (b) Not acceptable without the developer's explicit permission: competitive online games often ban any client modification, and it risks other players' experience and your account. (c) Acceptable if the game's policy allows donations and the mod stays free. (d) Not acceptable: ask first, follow the library's licence, and credit the author.

### Chapter 3

1. Answers depend on the games.
2. A suitable `.gitignore`:

```text
dist/
*.blend1
*.kra~
```

3. With three plates, the run prints `Gear <- 3 Iron Plate (1.0s)`. Restore the base file afterwards.

### Chapter 4

1. Answers depend on the games. Typical clues: `UnityPlayer.dll` and a `_Data` folder for Unity, `.pak` files under `Content/Paks` for Unreal, `.pck` for Godot, `.vpk` for Source, `.esm` and `.bsa` for Bethesda.
2. Put the new signatures at the front of the list so they are checked first:

```python
import sniff
sniff.MAGIC[:0] = [(b"fLaC", "FLAC audio"), (b"BM", "bitmap image")]
print(sniff.sniff("a.flac"), "|", sniff.sniff("b.bmp"))
```

```text
FLAC audio | bitmap image
```

Two-byte signatures such as `BM` can match unrelated files by chance, so treat them as hints, not proof.

3. `hard_mode` still wins. With no `load_after`, it has no ordering constraints, so it is sorted alphabetically among the mods that are ready: `copper_age`, then `electric_tools` (which became ready after `copper_age`), then `faster_smelting`, then `hard_mode`. Running the game confirms the same load order. The lesson: alphabetical luck is not a plan. If your mod must load after another, say so in its manifest.

### Chapter 5

1. Answers depend on the files. Any image whose width or height is not a power of two is flagged.
2. Scale (the model was built in different units, often centimetres versus metres) and orientation or origin (the up axis or the pivot point differs from the original). Fix both by importing the original model into Blender, matching its scale, axes and origin, and exporting with the same settings.
3. `assets/minecraft/textures/item/diamond_sword.png` inside the resource pack.

### Chapter 6

1. and 2. The `steel_works` mod: `mods/steel_works/mod.json`:

```json
{"id": "steel_works", "name": "Steel Works", "version": "1.0.0"}
```

`mods/steel_works/data/steel.json`:

```json
{
  "items":   {"steel": {"name": "Steel", "value": 14}},
  "recipes": {"steel": {"inputs": {"iron_plate": 2}, "output": "steel", "time": 5.0}}
}
```

And for exercise 2, `mods/steel_works/patches.json`:

```json
[{"op": "add", "path": "recipes.gear.inputs.iron_plate", "value": 1}]
```

The recipes in the output now include steel, and gears cost three plates:

```text
Recipes:
  Circuit        <- 3 Copper Wire, 1 Iron Plate  (2.0s)
  Copper Plate   <- 1 Copper Ore  (3.2s)
  Gear           <- 3 Iron Plate  (1.0s)
  Iron Plate     <- 2 Iron Ore  (1.6s)
  Steel          <- 2 Iron Plate  (5.0s)
  Copper Wire    <- 1 Copper Plate  (0.5s)
```

`add` is safer than setting the value to 3 because it builds on whatever the value already is. If another mod had already raised the cost to 4, `add` makes it 5 and keeps both mods' intent; setting 3 would silently undo the other mod.

3. A reference checker that runs after loading:

```python
"""Chapter 6, exercise 3: report recipes that name unknown items."""
from tinkerton import load_game


def check_references(data):
    problems = []
    items = data["items"]
    for rid, recipe in sorted(data["recipes"].items()):
        for name in list(recipe["inputs"]) + [recipe["output"]]:
            if name not in items:
                problems.append(f"recipe '{rid}' uses unknown item '{name}'")
    return problems


if __name__ == "__main__":
    data, order, report, conflicts = load_game()
    for p in check_references(data):
        print("ERROR", p)
```

With a test mod whose recipe misspells `iron_plate` and forgets to define its output item `bolt`:

```text
ERROR recipe 'bolt' uses unknown item 'iron_plat'
ERROR recipe 'bolt' uses unknown item 'bolt'
```

Call `check_references` inside `load_game` and skip or disable the broken recipe, so the game reports the problem instead of crashing.

4. The patch:

```xml
<Patch>
  <Operation Class="PatchOperationAdd">
    <xpath>ThingDef[defName="Plasteel"]/statBases</xpath>
    <value><Flammability>0</Flammability></value>
  </Operation>
</Patch>
```

```text
op 1 PatchOperationAdd: 1 match(es)
    <defName>Plasteel</defName>
    <label>plasteel</label>
    <statBases>
      <MarketValue>9</MarketValue>
      <Flammability>0</Flammability>
    </statBases>
  </ThingDef>
```

### Chapter 7

1. and 2. Add one line to the sandbox after `env.string.dump = nil`:

```lua
  env.string.rep = nil                    -- no giant strings
```

Then make the API function check its arguments. The host raises a Python exception, which lupa turns into a Lua error that the sandbox's `pcall` catches:

```python
def add_item(name, value):
    if not isinstance(name, str) or not isinstance(value, (int, float)):
        raise TypeError(f"add_item(name: string, value: number), got {name!r}, {value!r}")
    log.append(f"registered item {name} = {value}")
```

With two new test mods, `rep_mod` (`local s = string.rep("x", 1e9)`) and `sloppy_mod` (`game.add_item(42, "cheap")`):

```text
good_mod      ok=True  
nosy_mod      ok=False nosy_mod:1: attempt to index a nil value (global 'io')
loop_mod      ok=False loop_mod:1: script ran too long
bytecode_mod  ok=False attempt to load a binary chunk (mode is 't')
rep_mod       ok=False rep_mod:1: attempt to call a nil value (field 'rep')
sloppy_mod    ok=False add_item(name: string, value: number), got 42, 'cheap'
registered item lantern = 15
[good_mod] hello from good_mod
```

Removing `string.rep` is a blunt fix. A real game would rather keep it and enforce a memory limit through a custom allocator.

3. Not run:

```lua
-- not run: Garry's Mod, server realm
local given = {}
hook.Add("PlayerSpawn", "StarterKit_GiveCrowbar", function(ply)
  local id = ply:SteamID()
  if given[id] then return end
  given[id] = true
  ply:Give("weapon_crowbar")
end)
```

4. `os.time()` returns each computer's own clock, which differs between players. Factorio multiplayer requires every machine to compute identical state, so storing different values desyncs the game. Factorio removes such functions from its Lua for this reason. Use `game.tick` instead, which is identical on every machine.

### Chapter 8

1. Treat optional mods like `load_after` entries: add them to the ordering constraints only if they are present. In `load_order`, change the list of wanted mods to `list(m["dependencies"]) + m["load_after"] + m.get("optional", [])`; the existing `if dep in mods` test already ignores absent ones. Tested with a compatibility mod that names a larger mod as optional:

```text
with zzz_big:    ['zzz_big', 'aaa_compat']
without zzz_big: ['aaa_compat']
```

2. The game stops with:

```text
ModError: load order cycle between: a, c
```

Guessing would produce an order that depends on details such as file system order, so two players with the same mods could get different results, and bugs would be impossible to reproduce. A clear error lets the authors fix their manifests.

3. Factorio `info.json` (Factorio names use hyphens by convention):

```json
{"dependencies": ["base >= 2.1.0", "copper-age >= 1.2.0"]}
```

RimWorld `About.xml` fragment:

```xml
<ModMetaData>
  <packageId>yourname.electrictools</packageId>
  <modDependencies>
    <li>
      <packageId>yourname.copperage</packageId>
      <displayName>Copper Age</displayName>
    </li>
  </modDependencies>
  <loadAfter>
    <li>yourname.copperage</li>
  </loadAfter>
</ModMetaData>
```

RimWorld dependencies do not state minimum versions, so put version requirements on the mod page.

4. When a prefix returns false, Harmony skips the original method and the remaining prefixes. Postfixes still run, but they now see a result the original never produced, and any mod that relied on the original's side effects breaks. Rewrite as a postfix that reads and adjusts `__result`, or as a prefix that only changes arguments and returns nothing.

### Chapter 9

1. Answers depend on the game.
2. First, that the plugin is enabled and loaded at all (the mod manager's plugin list). Second, its position in load order: a later plugin may override the same records; check with xEdit, which shows the winning record. Third, missing masters or requirements (a framework or script extender the mod needs, at the right version for the game executable).
3. Factorio's server makes every client download the same mods automatically, so joining is one click. Stardew Valley content mods usually must be installed by each player by hand. Factorio's approach is easier for players, and it is possible because the game controls mod loading and distribution itself.
4. (1) Read the game's terms and any modding statement; stop if mods are forbidden. (2) Choose a loader that supports the game's build (BepInEx or MelonLoader, Mono or IL2CPP). (3) Study the game's code only as far as needed, without publishing any of it. (4) Write a small plugin that patches one method with a Harmony postfix, single-player only. (5) Publish only your own plugin, with clear install and uninstall steps, on the site the game's community uses.

### Chapter 10

1. Add the setting to `settings.lua`:

```lua
data:extend({
  {
    type = "bool-setting",
    name = "reinforced-gears-announce",
    setting_type = "runtime-global",
    default_value = true,
    order = "b"
  }
})
```

In `control.lua`, keep counting but return before printing when announcements are off:

```lua
  if not settings.global["reinforced-gears-announce"].value then return end
  local step = settings.global["reinforced-gears-milestone"].value
```

The harness needs `["bool-setting"] = {}` in `data.raw`. Crafting 150 gears with each value gives (count, messages):

```text
announce on : (150, 1)
announce off: (150, 0)
```

2. Replace the harness engine recipe's gear with another mod's `brass-gear` before running `data-updates.lua`. The recipe is left alone:

```text
[('steel-plate', 1), ('brass-gear', 2), ('pipe', 2)]
```

3. `locale/de/locale.cfg`:

```ini
[item-name]
reinforced-gear=Verstärktes Zahnrad

[item-description]
reinforced-gear=Ein stahlbeschlagenes Zahnrad für Motoren und schwere Maschinen.

[technology-name]
reinforced-gears=Verstärkte Zahnräder

[mod-setting-name]
reinforced-gears-milestone=Meilensteingröße

[reinforced-gears]
milestone=Du hast __1__ verstärkte Zahnräder hergestellt.
```

4. Convert old numbers to tables in the initialiser that both `on_init` and `on_configuration_changed` call. It is safe to run more than once:

```lua
local function init_storage()
  storage.crafted = storage.crafted or {}
  for index, value in pairs(storage.crafted) do
    if type(value) == "number" then                   -- old format: convert
      storage.crafted[index] = { total = value, last_tick = game.tick }
    end
  end
end
```

Run against a version 1.0.0 save state, twice:

```text
1 {'last_tick': 5000, 'total': 205}
2 {'last_tick': 5000, 'total': 99}
```

The event handler must then read and write `storage.crafted[index].total`.

### Chapter 11

1. A test that calls the loader's `check` function directly:

```python
import unittest
from tinkerton import check


class TooOldDependency(unittest.TestCase):
    def test_skipped_with_reason(self):
        mods = {
            "lib": {"version": "1.0.0", "game_version": "*", "dependencies": {},
                    "incompatible": []},
            "addon": {"version": "1.0.0", "game_version": "*",
                      "dependencies": {"lib": ">=2.0"}, "incompatible": []},
        }
        report = []
        check(mods, report)
        self.assertNotIn("addon", mods)
        self.assertIn("lib", mods)
        self.assertEqual(report, ["SKIP  addon: needs lib >=2.0, found 1.0.0"])
```

It passes.

2. Eight rounds. Each round halves the suspects: 150, 75, 38, 19, 10, 5, 3, 2, 1. Equivalently, 2 to the power of 7 is 128, which is less than 150, and 2 to the power of 8 is 256, which covers it.
3. Record each file's original spelling as well as its lower-case key, and warn when one key has several spellings:

```python
from collections import defaultdict
from pathlib import Path

def overrides(folders):
    owners, spellings = defaultdict(list), defaultdict(set)
    for folder in folders:
        for p in Path(folder).rglob("*"):
            if p.is_file():
                rel = p.relative_to(folder).as_posix()
                owners[rel.lower()].append(Path(folder).name)
                spellings[rel.lower()].add(rel)
    for key, names in sorted(owners.items()):
        if len(names) > 1:
            print(f"{key}: provided by {', '.join(names)}; winner: {names[-1]}")
        if len(spellings[key]) > 1:
            print(f"  WARNING case differs: {sorted(spellings[key])} (breaks on case-sensitive systems)")
```

```text
textures/rock.dds: provided by ModA, ModB; winner: ModB
  WARNING case differs: ['Textures/Rock.dds', 'textures/rock.dds'] (breaks on case-sensitive systems)
```

4. (1) Start the game through SMAPI and confirm no red errors in the console. (2) Load a save, spawn or buy the spiced tea, and check its name, description, price and sprite. (3) Drink it and confirm it restores energy. (4) Check a parsnip's sell price is 30. (5) Quit, remove the mod, and confirm the save still loads.

### Chapter 12

1. A content pack packager:

```python
"""Chapter 12, exercise 1: package a Stardew Valley content pack."""
import json
import re
import sys
import zipfile
from pathlib import Path

REQUIRED = ("Name", "Author", "Version", "UniqueID", "ContentPackFor")
SKIP = {".kra", ".psd", ".xcf", ".zip", ".log"}


def pack(folder, out_dir):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8-sig"))
    missing = [k for k in REQUIRED if k not in manifest]
    if missing:
        raise SystemExit(f"manifest.json is missing: {', '.join(missing)}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", manifest["Version"]):
        raise SystemExit("Version must look like 1.2.3")
    safe_name = re.sub(r"[^A-Za-z0-9]+", "", manifest["Name"])
    target = out_dir / f"{safe_name}-{manifest['Version']}.zip"
    if target.exists():
        raise SystemExit(f"{target.name} already exists: bump the version first")
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.suffix.lower() not in SKIP:
                z.write(path, f"{folder.name}/{path.relative_to(folder).as_posix()}")
    print(target.name, zipfile.ZipFile(target).namelist())


if __name__ == "__main__":
    pack(Path(sys.argv[1]), Path(sys.argv[2]))
```

Run on the Chapter 6 content pack, with a stray source file `objects.kra` in its `assets` folder:

```text
SpicedTea-1.0.0.zip ['SpicedTea/assets/objects.png', 'SpicedTea/content.json', 'SpicedTea/manifest.json']
```

The `utf-8-sig` encoding accepts manifests saved with a byte order mark, which some Windows editors add.

2. Add to `pack` before building:

```python
import re

def changelog_mentions(text, version):
    return re.search(rf"^Version:\s*{re.escape(version)}\s*$", text, re.M) is not None
```

and stop with an error when `changelog_mentions((folder / "changelog.txt").read_text(), info["version"])` is false. Against the Chapter 10 changelog it returns True for 1.0.0 and False for 1.0.1.

3. Model summary: "Adds reinforced gears, a steel mid-game part used in engines, unlocked by research." The other parts follow Section 12.4, using the design page from Section 10.1.

### Chapter 13

1. `git init`, add the `.gitignore`, commit, and `git tag v1.0.0`; `git tag` lists the tag.
2. (1) Add `wire_copper` as a new item and switch every recipe to it. (2) Keep `copper_wire` registered, hidden from menus. (3) On load, convert every stored `copper_wire` to `wire_copper` (a migration). (4) Release, and say in the changelog that the old item will be removed later. (5) Several versions later, after players have loaded their saves, remove `copper_wire`.
3. Factorio changelog format:

```text
---------------------------------------------------------------------------------------------------
Version: 1.1.0
Date: 2027-02-01
  Features:
    - Setting to turn milestone messages off.
---------------------------------------------------------------------------------------------------
Version: 1.0.1
Date: 2027-01-10
  Bugfixes:
    - Fixed the technology icon size.
---------------------------------------------------------------------------------------------------
Version: 1.0.0
Date: 2026-12-24
  Features:
    - Reinforced gear item, recipe and technology.
```

### Chapter 14

1. Model questions: Is it safe to add to an existing save? (Yes.) Is it safe to remove? (Yes; reinforced gears disappear.) Does it work in multiplayer? (Yes; the server syncs it.) Does it change other mods' recipes? (Only the base engine unit, and only if unchanged.) How do I turn the messages off? (Map settings, from version 1.1.0.)
2. "Sorry your save is in trouble. I'd like to fix this. Could you share your game version, the mod version, your full log file and, if possible, the save? Until then, a backup from before the problem started is the safest option."
3. Model plan: the item in the crafting menu (3 s), researching the technology (5 s), hand-crafting gears with the milestone message appearing (10 s), the engine recipe using the gear (5 s), the mod settings screen (4 s), the mod name and portal link (3 s).
4. Answers depend on your mod.

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| Add-on | Bedrock Edition's name for behaviour and resource packs; also used generally for mods |
| Anti-cheat | Software that detects cheating in online games; never to be tampered with |
| Archive | A file holding many packed files, such as `.pak`, `.bsa` or `.zip` |
| Asset | Any game content file: texture, model, sound, animation, level |
| Content pack | A data-only mod for a framework, such as Content Patcher for Stardew Valley |
| Data stage | Factorio's prototype-loading phase, run before the game starts |
| Def | RimWorld's XML definition of a piece of content |
| Dependency | A mod or framework another mod needs in order to work |
| Deterministic lockstep | Multiplayer model where every machine runs the same simulation from the same inputs |
| Event or hook | A point where the game calls mod code when something happens |
| Framework | A community-made loader and API that other mods build on |
| Harmony | A .NET library for patching methods at runtime |
| IL2CPP | A Unity build mode that compiles C# to native code; harder to mod than Mono |
| Load order | The order in which mods are applied; later mods usually win |
| Loose file | A file read from a folder rather than an archive; often overrides archived files |
| Magic number | Fixed bytes at the start of a file that identify its format |
| Manifest | A file describing a mod: ID, version, dependencies |
| Migration | Code that upgrades old save data to a new mod version |
| Mixin | A bytecode transformation library used by Minecraft Java loaders |
| Mipmap | A smaller copy of a texture used at a distance |
| Namespace | A prefix that makes IDs unique to one mod |
| Override | Replacing an existing record or file completely |
| Patch | A targeted change to one part of an existing record, or to compiled code |
| Plugin | Bethesda's data file (`.esp`, `.esm`, `.esl`); also a BepInEx code mod |
| Prototype | Factorio's term for a definition of an item, recipe, entity or similar |
| Resource pack | Minecraft Java's official asset replacement package |
| Sandbox | A restricted environment in which untrusted scripts run |
| Script extender | A native plugin framework for Bethesda games, such as SKSE |
| Semantic versioning | MAJOR.MINOR.PATCH version numbers with defined meanings |
| Topological sort | An ordering in which each item comes after everything it depends on |
| Total conversion | A mod that replaces most of a game to make a new one |

## Appendix C: Checklists

### Before your first change to a game

- [ ] I know how to restore the original game files.
- [ ] My saves are backed up.
- [ ] I have a separate profile or instance for testing.
- [ ] I have read the game's licence and modding policy.
- [ ] I know where the log file is.

### Before every release

- [ ] Version number raised following semantic versioning.
- [ ] Changelog updated for this version.
- [ ] All automated checks and tests pass.
- [ ] Full in-game test plan passed: new save, old saves, removal, settings, multiplayer if supported.
- [ ] Tested with the most popular mods players combine with mine.
- [ ] Release built by script from a clean, tagged commit.
- [ ] Package contains no source art, logs, personal paths or unneeded executables.
- [ ] Licence, credits and permissions are correct.
- [ ] Mod page updated: requirements, compatibility, known issues.
- [ ] Checksum published.
- [ ] I can be around for a day or two to answer early reports.

### When the game updates

- [ ] Read patch notes and modding changelogs.
- [ ] Updated frameworks and dependencies first.
- [ ] Tested on the new version, including old saves.
- [ ] Updated the mod page with the supported game versions.

## Appendix D: Tinkerton Full Listing

The complete loader used throughout the book. Save it as `tinkerton.py` beside a `base` folder (Chapter 3 lists `base/items.json`) and a `mods` folder (sample mods appear in Chapters 4 and 6).

```python
"""Tinkerton: a tiny moddable crafting game used throughout the book.

It shows, in about 250 lines, what every mod loader does:
discover mods, read manifests, check versions and dependencies,
sort a load order, merge data, apply patches, and report conflicts.

Run:  python3 tinkerton.py            (loads base data and every mod in ./mods)
      python3 tinkerton.py --no-mods  (base game only)
"""
import json
import re
import sys
from pathlib import Path

GAME_VERSION = "1.2.0"
HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------- versions
def parse_version(text):
    """'1.2.3' -> (1, 2, 3). Missing parts count as 0."""
    parts = [int(p) for p in text.strip().split(".")]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def satisfies(version, constraint):
    """True if version meets every comma-separated rule in constraint.

    Supports: *, 1.2.3, =1.2.3, >=, >, <=, <, ^1.2 (same major), ~1.2.3 (same minor).
    """
    v = parse_version(version)
    for rule in constraint.split(","):
        rule = rule.strip()
        if rule in ("", "*"):
            continue
        m = re.fullmatch(r"(>=|<=|>|<|=|\^|~)?\s*([\d.]+)", rule)
        if not m:
            raise ValueError(f"bad version rule: {rule!r}")
        op, target = m.group(1) or "=", parse_version(m.group(2))
        if op == "^":
            ok = v[0] == target[0] and v >= target
        elif op == "~":
            ok = v[:2] == target[:2] and v >= target
        else:
            ok = {"=": v == target, ">=": v >= target, ">": v > target,
                  "<=": v <= target, "<": v < target}[op]
        if not ok:
            return False
    return True


# ---------------------------------------------------------------- discovery
class ModError(Exception):
    pass


def load_manifest(folder):
    path = folder / "mod.json"
    if not path.exists():
        raise ModError(f"{folder.name}: no mod.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ModError(f"{folder.name}: mod.json is not valid JSON ({e})")
    for key in ("id", "name", "version"):
        if key not in data:
            raise ModError(f"{folder.name}: mod.json is missing '{key}'")
    if not re.fullmatch(r"[a-z0-9_]+", data["id"]):
        raise ModError(f"{folder.name}: id must be lowercase letters, digits, _")
    data.setdefault("game_version", "*")
    data.setdefault("dependencies", {})
    data.setdefault("load_after", [])
    data.setdefault("incompatible", [])
    data["folder"] = folder
    return data


def discover(mods_dir, report):
    mods = {}
    if not mods_dir.exists():
        return mods
    for folder in sorted(p for p in mods_dir.iterdir() if p.is_dir()):
        try:
            m = load_manifest(folder)
        except ModError as e:
            report.append(f"SKIP  {e}")
            continue
        if m["id"] in mods:
            report.append(f"SKIP  {folder.name}: duplicate id '{m['id']}'")
            continue
        mods[m["id"]] = m
    return mods


# ---------------------------------------------------------------- checks
def check(mods, report):
    """Drop mods whose game version, dependencies or incompatibilities fail.
    Repeats until stable, because dropping one mod can break another."""
    changed = True
    while changed:
        changed = False
        for mid in list(mods):
            m = mods[mid]
            problem = None
            if not satisfies(GAME_VERSION, m["game_version"]):
                problem = f"needs game {m['game_version']}, have {GAME_VERSION}"
            for dep, rule in m["dependencies"].items():
                if problem:
                    break
                if dep not in mods:
                    problem = f"missing dependency '{dep}'"
                elif not satisfies(mods[dep]["version"], rule):
                    problem = (f"needs {dep} {rule}, "
                               f"found {mods[dep]['version']}")
            for bad in m["incompatible"]:
                if not problem and bad in mods:
                    problem = f"incompatible with '{bad}'"
            if problem:
                report.append(f"SKIP  {mid}: {problem}")
                del mods[mid]
                changed = True


# ---------------------------------------------------------------- load order
def load_order(mods):
    """Topological sort: dependencies and load_after come first.
    Ties are broken alphabetically so the order is the same on every PC."""
    after = {mid: set() for mid in mods}
    for mid, m in mods.items():
        for dep in list(m["dependencies"]) + m["load_after"]:
            if dep in mods:  # load_after on an absent mod is simply ignored
                after[mid].add(dep)
    order, ready = [], sorted(mid for mid, deps in after.items() if not deps)
    while ready:
        mid = ready.pop(0)
        order.append(mid)
        for other, deps in after.items():
            if mid in deps:
                deps.discard(mid)
                if not deps and other not in order and other not in ready:
                    ready.append(other)
                    ready.sort()
    if len(order) != len(mods):
        stuck = sorted(set(mods) - set(order))
        raise ModError(f"load order cycle between: {', '.join(stuck)}")
    return order


# ---------------------------------------------------------------- merging
def merge(target, source, owner, provenance, path=""):
    """Deep-merge source into target. Dicts merge, everything else replaces.
    {"__delete__": true} removes a key. provenance maps path -> [owners]."""
    for key, value in source.items():
        here = f"{path}.{key}" if path else key
        if isinstance(value, dict) and value.get("__delete__") is True:
            target.pop(key, None)
            provenance.setdefault(here, []).append(owner + " (deleted)")
        elif isinstance(value, dict) and isinstance(target.get(key), dict):
            merge(target[key], value, owner, provenance, here)
        else:
            target[key] = value
            provenance.setdefault(here, []).append(owner)


def walk(data, path):
    *parents, last = path.split(".")
    node = data
    for p in parents:
        node = node[p]
    return node, last


def apply_patches(data, patches, owner, report):
    """Small, explicit edits that survive other mods better than overwrites."""
    for op in patches:
        try:
            node, key = walk(data, op["path"])
            if op["op"] == "set":
                node[key] = op["value"]
            elif op["op"] == "multiply":
                node[key] = round(node[key] * op["by"], 4)
            elif op["op"] == "add":
                node[key] = node[key] + op["value"]
            elif op["op"] == "append":
                node[key].append(op["value"])
            else:
                raise KeyError(f"unknown op {op['op']}")
        except (KeyError, TypeError) as e:
            report.append(f"WARN  {owner}: patch {op.get('path')} failed ({e})")


def load_game(use_mods=True):
    report, provenance = [], {}
    data = {}
    for f in sorted((HERE / "base").glob("*.json")):
        merge(data, json.loads(f.read_text(encoding="utf-8")), "base", provenance)
    order = []
    if use_mods:
        mods = discover(HERE / "mods", report)
        check(mods, report)
        order = load_order(mods)
        for mid in order:
            folder = mods[mid]["folder"]
            for f in sorted((folder / "data").glob("*.json")):
                merge(data, json.loads(f.read_text(encoding="utf-8")),
                      mid, provenance)
            patch_file = folder / "patches.json"
            if patch_file.exists():
                apply_patches(data, json.loads(patch_file.read_text("utf-8")),
                              mid, report)
    conflicts = {p: o for p, o in provenance.items()
                 if len([x for x in o if x != "base"]) > 1}
    return data, order, report, conflicts


# ---------------------------------------------------------------- game
def craft_report(data):
    lines = []
    for rid, r in sorted(data["recipes"].items()):
        ins = ", ".join(f"{n} {data['items'][i]['name']}"
                        for i, n in r["inputs"].items())
        out = data["items"][r["output"]]["name"]
        lines.append(f"  {out:<14} <- {ins}  ({r['time']}s)")
    return "\n".join(lines)


if __name__ == "__main__":
    data, order, report, conflicts = load_game("--no-mods" not in sys.argv)
    print(f"Tinkerton {GAME_VERSION}")
    print("Load order:", " > ".join(["base"] + order))
    for line in report:
        print(line)
    for path, owners in sorted(conflicts.items()):
        print(f"CONFLICT {path}: {' then '.join(owners)} (last one wins)")
    print("Recipes:")
    print(craft_report(data))
```

The sample mods used in Chapter 4, besides `copper_age` and `faster_smelting` shown in Chapter 6:

| Mod folder | `mod.json` | Data |
| --- | --- | --- |
| `electric_tools` | `{"id": "electric_tools", "name": "Electric Tools", "version": "0.4.2", "game_version": ">=1.2.0, <2.0.0", "dependencies": {"copper_age": ">=1.2"}}` | adds `circuit` from 3 wire and 1 iron plate, 2.0 s |
| `hard_mode` | `{"id": "hard_mode", "name": "Hard Mode", "version": "2.0.0", "load_after": ["copper_age", "faster_smelting"]}` | sets iron plate value to 4 and its recipe's ore input to 2 |
| `broken_mod` | `{"id": "broken_mod", "version": "1.0.0"}` | none (manifest is missing `name`) |
| `ancient_mod` | `{"id": "ancient_mod", "name": "Ancient Mod", "version": "0.1.0", "game_version": "<1.0"}` | none |

## Appendix E: Resources

Official documentation is always the source of truth for the version you mod. Search for these by name:

- **Factorio:** the Factorio Lua API documentation (lua-api.factorio.com) and the Factorio Wiki's modding tutorials.
- **Minecraft Java:** the Fabric documentation (docs.fabricmc.net), the NeoForge documentation (docs.neoforged.net), and the Minecraft Wiki for data and resource pack formats.
- **Minecraft Bedrock:** Microsoft Learn's Minecraft Bedrock creator documentation.
- **Stardew Valley:** the Modding pages of the Stardew Valley wiki and Content Patcher's author guide.
- **Terraria:** the tModLoader GitHub wiki and its ExampleMod.
- **RimWorld:** the RimWorld Wiki's modding tutorials and Harmony's documentation.
- **Bethesda games:** the Creation Kit wiki, xEdit's documentation, and the UESP modding pages.
- **Garry's Mod and s&box:** the Garry's Mod wiki and the s&box documentation.
- **Unity games:** BepInEx, MelonLoader and Harmony documentation.
- **Unreal Engine games:** UE4SS documentation.
- **Publishing:** each platform's creator guidelines (Nexus Mods, Steam Workshop, CurseForge, Modrinth, Thunderstore, Paradox Mods).

Related books in this library: *The Lua Handbook*, *Advanced Lua*, *Unity and C#*, *Godot and GDScript*, *Blender for Game Developers*, *Advanced Blender for Game Developers*, *Roblox and Luau*, *Game Programming Fundamentals* and *Git, the Command Line and Developer Tools*.

### What was and was not run for this book

| Code | Run? | How |
| --- | --- | --- |
| Tinkerton loader, tests, sample mods, exercise solutions | Yes | Python 3 |
| `sniff.py`, `png_check.py`, `xml_patch.py`, `find_overrides.py`, `pack_mod.py`, Stardew packager | Yes | Python 3, on generated test files |
| Lua sandbox | Yes | Lua 5.4 through lupa |
| Reinforced Gears data, settings and control scripts | Logic only | Lua 5.4 through lupa against a test harness; not run inside Factorio |
| JSON and XML examples | Parsed | Checked for well-formedness |
| C# (tModLoader, SMAPI, BepInEx with Harmony) | No | Needs each game and framework |
| Java (Fabric item, Mixin) | No | Needs Minecraft and the Fabric toolchain |
| Papyrus, Garry's Mod Lua, GitHub Actions workflow | No | Needs the game or the service |
