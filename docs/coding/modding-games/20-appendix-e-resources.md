# Appendix E: Resources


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

## What was and was not run for this book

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
