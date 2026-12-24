# Chapter 9: Modding the Big Games


Every modding community has its own tools, file layout, vocabulary and unwritten rules. This chapter is a field guide to the most modded games and engines: what you can change, which tools to install, where mods live, where they are shared, and the first steps of a first mod. Versions and tools were checked in December 2026; each section names where to find current documentation, because these ecosystems move quickly.

## 9.1 At a glance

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

## 9.2 Minecraft: Java Edition

Java Edition has the largest code modding scene of any game, built entirely by the community. Three layers are available:

1. **Resource packs** replace textures, models, sounds and language files, with no loader (Chapter 5).
2. **Data packs** change recipes, loot, advancements, world generation and commands, with no loader (Chapter 6).
3. **Code mods** in Java need a loader. **Fabric** is lightweight, updates quickly to new versions, and patches the game with Mixin. **NeoForge** (a 2023 continuation of the long-running Forge project) has a larger built-in API and an event bus. Forge itself still serves older versions. Most mods support one loader; some support both through multi-loader setups.

Two changes reshaped Java modding in 2026. Mojang moved to year-based version numbers (26.1 was the first), and stopped obfuscating the game, so its class and method names are Mojang’s own readable names. From 26.1, mods are built with Java 25, Fabric’s Loom plugin no longer remaps the game, and Yarn mappings are no longer officially supported. Mods built for 1.21.11 and earlier need at least recompiling to run on 26.1.

**Start here:** install a current JDK and IntelliJ IDEA, generate a project with the Fabric template generator or the NeoForge MDK (mod development kit), run the included client launch configuration, and add one item as in Chapter 7. Use a separate launcher instance (Prism Launcher or the official launcher’s installations) for testing. Beginners who prefer visual tools can try MCreator, which generates mods without hand-written code.

**Documentation:** docs.fabricmc.net, docs.neoforged.net, and the Minecraft Wiki for data formats.

## 9.3 Minecraft: Bedrock Edition

Bedrock Edition (consoles, mobile and Windows) is modded through **add-ons**: behaviour packs (entity behaviour, items, blocks and loot in JSON) and resource packs (art and sound). Scripting uses JavaScript or TypeScript through Mojang’s Script API modules (such as `@minecraft/server`), which react to world events and change entities and blocks. Add-ons work on every Bedrock platform, which Java code mods cannot do. Commercial Bedrock content is sold through the Minecraft Marketplace by approved partners. **Documentation:** Microsoft Learn’s Minecraft Bedrock creator documentation.

## 9.4 Bethesda games: Skyrim, Fallout 4, Starfield

Bethesda’s Creation Engine games have some of the deepest official tools in gaming.

- **The Creation Kit** is Bethesda’s own editor, free on Steam, for building worlds, quests, dialogue, items and scripts. Starfield’s Creation Kit followed in 2024.
- **Plugins** hold game data as records. Master files (`.esm`) and plugins (`.esp`) load in order, and later plugins override earlier records. Light plugins (`.esl`, or ESL-flagged plugins) hold fewer records but do not use up the limited main plugin slots. Load order is everything: a wrong order can silently undo a mod’s changes.
- **Papyrus** is the scripting language (Chapter 7). **Script extenders** (SKSE for Skyrim, F4SE for Fallout 4, SFSE for Starfield) are community C++ projects that add native plugins and extra Papyrus functions. They depend on the exact game executable, so every game update breaks them until they update. Fallout 4’s 2024 next-generation update was a vivid example: script-extender mods stopped working until the community caught up.
- **Community tools:** xEdit (SSEEdit, FO4Edit) shows record-level conflicts between plugins and cleans accidental edits; Mod Organizer 2 and Vortex manage installs; LOOT suggests a load order.
- **Sharing:** Nexus Mods hosts most free mods. Bethesda’s own Creations system (Bethesda.net, in-game) hosts free mods and, since December 2023, paid content from Verified Creators.

**Start here:** in the Creation Kit, make a plugin that adds one weapon by duplicating an existing one and changing its stats and name. Load it, test it, then open your plugin in xEdit to see exactly which records you touched. Remove any record you changed by accident; these “dirty edits” cause conflicts with other mods.

## 9.5 Stardew Valley

Stardew Valley modding runs on **SMAPI**, the community mod loader, which the game’s developer has supported closely. Two kinds of mods sit on top of it:

- **Content packs** for frameworks such as Content Patcher: JSON that edits data and images (Chapter 6). Most new items, crops, characters, dialogue and visual changes are made this way, with no code.
- **Code mods** in C# (Chapter 7) for new behaviour, menus and systems.

The 1.6 update (2024) made the game far more data-driven: string item IDs, new data assets for machines, tools and locations, trigger actions and game state queries. Always prefix your IDs with your mod’s unique ID. In multiplayer, mods that add content usually need to be installed by every player.

**Start here:** install SMAPI, then Content Patcher. Copy the content pack from Chapter 6, run the game through SMAPI, and read SMAPI’s console for errors. SMAPI’s log parser (linked from the Stardew Valley wiki) turns a log into a readable report you can share when asking for help.

**Documentation:** the Modding pages of the Stardew Valley wiki and Content Patcher’s author guide.

## 9.6 Terraria

**tModLoader** is a free, separate Steam application: a modded build of Terraria with a C# API covering items, NPCs, tiles, projectiles, bosses, world generation, UI and multiplayer sync. It has an in-game mod browser backed by Steam Workshop, and compiles your C# source for you. Content classes extend `ModItem`, `ModNPC`, `ModTile`, `ModProjectile`, `ModPlayer` and `ModSystem`.

Terraria’s 1.4.5 update (“Bigger and Boulder”) arrived in January 2026. At the time of writing, tModLoader’s stable releases still track Terraria 1.4.4 while the team ports to 1.4.5, a job they expect to take many months. Check tModLoader’s monthly release notes before starting, and build against the current stable branch.

**Start here:** in tModLoader, open Workshop, Develop Mods, and create a mod from the built-in template. It generates a project with a sample sword. Change its stats, rebuild from the same menu, and test.

**Documentation:** the tModLoader GitHub wiki and the ExampleMod in tModLoader’s repository, which demonstrates almost every API feature.

## 9.7 Factorio

Factorio is a model of official mod support. The game’s own content is a mod called `base`; mods use the same Lua data stage and control stage APIs (Chapters 6 and 7); every API is documented at lua-api.factorio.com; the in-game mod browser installs from the official Mod Portal; and multiplayer servers make every player download the same mods automatically.

Version 2.0 (October 2024, alongside the Space Age expansion) brought large API changes, including `storage` replacing `global` and new recipe result formats. Version 2.1 went stable on 23 October 2026, which its developer describes as the game’s last major update, so the 2.1 API is a stable target for years. Mods declare the version they target with `factorio_version` in `info.json`.

**Start here:** Chapter 10 builds a complete Factorio mod.

## 9.8 RimWorld

RimWorld was designed for modding. Content is XML Defs (Chapter 6); behaviour is C# in assemblies, using Harmony for patches (Chapter 8). Each mod has an `About/About.xml` with a unique `packageId`, supported game versions and dependencies. A `LoadFolders.xml` file lets one mod ship separate folders for different game versions, such as `1.5/` and `1.6/`. Most players use Steam Workshop; Harmony itself is distributed as a Workshop mod that others depend on.

**Start here:** turn on Development mode in the options. Make a mod folder with `About/About.xml` and a `Defs` folder, copy one simple base ThingDef (such as a resource) into your own file with a new `defName`, change it, and look for red errors in the debug log. Then write a patch (Chapter 6) instead of a copy for your next change.

## 9.9 Garry’s Mod and s&box

Garry’s Mod (2006) is a physics sandbox whose content is almost entirely made by players: tools, weapons, game modes, maps and models, scripted in its Lua dialect (Chapter 7) and shared through Steam Workshop. Game modes such as Trouble in Terrorist Town and Prop Hunt began there.

Its successor, **s&box** from the same studio, launched on Steam on 28 April 2026 and became free to play on 15 December 2026. Built on Valve’s Source 2, it is less a game than a platform: creators build games in C# with its own editor and publish them for others to play, and the studio pays creators based on play. If you want your mods to grow into standalone games, s&box is worth a look.

## 9.10 Paradox strategy games

Crusader Kings III, Europa Universalis, Hearts of Iron IV, Stellaris and Victoria 3 are modded through plain-text script files in Paradox’s own `key = value` language, plus YAML localisation files. Mods can add events, decisions, characters, nations, technologies and interface changes; total conversions are common. Each game writes an `error.log` in its user folder, the essential debugging tool. Many Paradox games disable achievements when mods change the game’s checksum, so mod pages should say whether a mod is achievement-compatible. Mods are shared on Steam Workshop and on Paradox Mods, Paradox’s cross-platform mod service.

## 9.11 Cities: Skylines

The original Cities: Skylines (2015) has a huge Steam Workshop library of assets (built in its asset editor) and C# code mods. Cities: Skylines II uses Paradox Mods instead of Steam Workshop, with an in-game editor for maps and assets and an official code modding toolchain. Its developers have called the limited modding support at launch their biggest regret, and expanded the tools after release, which shows how much modding now matters to a game’s success.

## 9.12 Games without official tools

Many games have no modding support at all, but are still modded through community loaders:

- **Unity games** are commonly modded with **BepInEx** or **MelonLoader** plugins written in C#, patching game code with Harmony (Chapter 8). Mono builds are easier than IL2CPP builds, which need extra tooling.
- **Unreal Engine games** are commonly modded with **UE4SS** (Lua and C++ mods) and by adding `.pak` files that mount after the game’s own.
- **Thunderstore** and its mod managers are the home of many such communities, including Valheim, Risk of Rain 2 and Lethal Company; Nexus Mods hosts many more.

Working without official tools raises the stakes on Chapter 2: check the game’s terms before reverse engineering, keep mods single-player or on supported servers, and never touch anti-cheat. When a developer later adds official support, as Larian did for Baldur’s Gate 3 with an official mod manager and toolkit in 2024, move to it.

## Exercises

1. Choose one game from this chapter that you own. Follow its “Start here” steps until you have a mod that changes one visible thing. Write down every error you hit and how you fixed it.
2. A friend’s Skyrim mod list has 300 plugins and their new armour mod does nothing. List three things to check, in the order you would check them.
3. Compare how Factorio and Stardew Valley handle mods in multiplayer. Which approach is easier for players, and why?
4. You want to mod a Unity game with no official support. Write the five-step plan you would follow, including the checks from Chapter 2.

# Part V: Shipping
