# Chapter 3: Setting Up a Modding Workbench


Good modders protect the original game, keep every change in version control, and can rebuild any release from source. This chapter sets up a workbench that does all three, and runs Tinkerton for the first time.

## 3.1 Protect the original

Never mod your only copy of a game without a way back.

- **Know how to restore.** Steam can verify and restore game files (Properties, Installed Files, Verify integrity). Other launchers have similar options. Learn where yours is before you change anything.
- **Keep a clean reference copy** of the files you study, outside the game folder, so you can always compare against the original.
- **Back up saves** before testing any mod that touches save data.
- **Use profiles or instances.** Many communities have tools that keep mods out of the game folder entirely. Mod Organizer 2 (popular for Bethesda games) builds a virtual game folder from separate mod folders, so the real install is never touched. Minecraft launchers such as Prism Launcher create separate instances, each with its own mods and settings. Use one clean profile for playing and one for developing.

## 3.2 The toolkit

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

## 3.3 Lay out a mod project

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

## 3.4 Logs and consoles

Your most useful debugging tool is the game’s log file. Find it before you write any code.

- Many games write a log to the user folder, for example `latest.log` for Minecraft or `factorio-current.log` for Factorio.
- Frameworks keep their own logs: SMAPI shows a console window and writes a log file, and BepInEx writes `LogOutput.log` in its folder.
- Many games have a developer console or debug mode. RimWorld has Development mode, Factorio has an in-game console and debug settings, and Bethesda games have a console opened with the tilde key.

When something goes wrong, read the log from the first error, not the last. The first error usually causes the rest.

## 3.5 Run Tinkerton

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

## Exercises

1. Find the log file and the mods folder (if any) for two games you own. Write down both paths.
2. Create the project layout from Section 3.3 for an imaginary mod, initialise a Git repository in it, and write a `.gitignore` that keeps `dist/` and source art backups (`*.blend1`, `*.kra~`) out of Git.
3. Run Tinkerton with `--no-mods`, then change the gear recipe in `base/items.json` to need three plates. Run it again and confirm the change. Put the file back afterwards: base data belongs to the game, and Chapter 6 shows how a mod changes it without editing it.

# Part II: How Games Are Built for Modding
