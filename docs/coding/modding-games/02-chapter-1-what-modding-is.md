# Chapter 1: What Modding Is


A mod is any change a player makes to a game after it ships, using the game’s own files, tools or code hooks rather than the developer’s source code. This chapter maps the kinds of mods, how they reach a game, what makes a game easy or hard to mod, and how to pick a first project you will actually finish.

## 1.1 The spectrum of mods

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

## 1.2 A short history

Modding is as old as home computer games. In the early 1980s, players edited the data of Castle Wolfenstein to make parody versions. The turning point came in 1993 with Doom: id Software kept its levels, sounds and graphics in separate data files called WADs, and players quickly built editors for them. Every serious engine since has been judged partly by how moddable it is.

The late 1990s and 2000s turned mods into new genres. Counter-Strike began in 1999 as a Half-Life mod. Defense of the Ancients, the map that founded the multiplayer online battle arena genre, was built in Warcraft III’s editor. In 2012, the DayZ mod for Arma 2 popularised open-world survival, and modders working in the same series went on to shape the battle royale genre. Minecraft and The Elder Scrolls V: Skyrim (both 2011) built two of the largest modding communities ever, and Valve’s Steam Workshop, launched in 2011, made installing a mod a single click.

Today modding is part of how games are designed. Many developers ship editors and documentation on day one, some run official marketplaces where creators are paid, and a few (Factorio, RimWorld, Stardew Valley) have shaped their own code around what modders need.

## 1.3 How mods reach a game

Every mod enters a game through one of four doors. The door decides what is possible and how fragile the result will be.

| Door | How it works | Stability across game updates | Examples |
| --- | --- | --- | --- |
| Official modding support | The game loads mods from a folder and exposes data formats and a scripting API it promises to keep | Best: the developer maintains it | Factorio, RimWorld, Paradox games, Garry’s Mod, Bethesda Creation Kit |
| Community framework | A loader written by modders injects itself into the game and offers an API to other mods | Good, once the framework updates | SMAPI for Stardew Valley, tModLoader for Terraria, Fabric and NeoForge for Minecraft Java, SKSE for Skyrim |
| Asset replacement | Mods swap or add files the game already reads, such as textures and sounds | Fair: breaks when file formats or names change | Texture packs, sound replacers |
| Code patching | Mods change the game’s compiled code at load time or in memory | Fragile: breaks on most updates | Harmony patches, BepInEx plugins, script extenders |

The doors stack. A Stardew Valley mod that uses SMAPI (a framework) might also replace textures (assets) and patch one game method with Harmony (code patching). Professional modders use the highest door that can do the job, because each step down makes the mod more fragile.

## 1.4 What makes a game moddable

Four design choices make the difference between a game that invites mods and one that resists them.

1. **Data separate from code.** When items, recipes and creatures live in text files (JSON, XML, Lua tables), a modder can add a sword without touching code. This is called data-driven design, and Chapter 6 is about it.
2. **Open or documented file formats.** Standard formats (PNG, OGG, glTF) can be edited with ordinary tools. Custom packed formats need community tools before anyone can start.
3. **A scripting layer.** An embedded language such as Lua, or a documented C# or Java API, lets mods add behaviour, not just data.
4. **A load order and conflict rules.** When two mods change the same thing, the game needs a rule for who wins. Games without one leave players to sort it out by hand.

You will meet all four in Tinkerton, the book’s example game, starting in Chapter 4.

## 1.5 What a modder does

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

## 1.6 Choosing a first project

Most abandoned mods died of scope. Use a ladder: finish one rung, publish it, then climb.

1. Change one value (a stack size, a price, a timer) and see the change in game.
2. Replace one asset (an icon or texture) with your own art.
3. Add one new thing (an item with a recipe) that uses the game’s existing systems.
4. Add one new behaviour with a script (an event that reacts when the player crafts the item).
5. Combine them into a small themed mod of five to ten items, with a settings option.
6. Only then plan an overhaul.

A good first idea is small, testable in under a minute, and something you personally want while playing.

## Exercises

1. Pick a game you play. Write down which of the four doors from Section 1.3 it offers, with evidence (a mods folder, an official tool, a community loader).
2. Classify these ideas using the table in Section 1.1: (a) every gun’s magazine holds 50% more; (b) a new playable race with its own quests; (c) a mod manager that sorts load order; (d) cartoon-style textures for every creature.
3. Write a ladder (as in Section 1.6) for the idea “add fishing to a game that has none”.
