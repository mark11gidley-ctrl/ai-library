# Chapter 13: Version Control and Maintenance


Most of a successful mod’s life happens after its first release: game updates, bug reports, new features, other mods changing around it. This chapter covers Git habits for mods, how to support several game versions, how to change data without breaking saves, and how to keep a mod alive without burning out.

## 13.1 Git for mods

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

## 13.2 Supporting several game versions

When a game update breaks mods, players split: some update immediately, others stay on the old version until their favourite mods catch up. Three strategies, from simplest to most flexible:

| Strategy | How | When to use |
| --- | --- | --- |
| Latest only | Update to the new game version and stop supporting the old one | Small mods, or games with fast player adoption |
| Release branches | A Git branch per game version (`main` for the newest, `release/1.5` for the older); fixes are cherry-picked between them | Code mods whose code differs between versions |
| Versioned folders | One package with a folder per game version, chosen by the game | Games that support it, such as RimWorld’s `LoadFolders.xml` |

Whatever you choose, state it on the mod page: “1.x supports game 1.5; 2.x supports game 1.6 and is the only one receiving features.”

## 13.3 Changing data without breaking saves

Saves remember your mod’s IDs and data. Treat them as a public interface.

- **Never rename or reuse an ID.** To replace an item, add the new one, convert the old one, and keep the old ID registered until the conversion has run.
- **Write migrations.** Factorio runs migration files in a mod’s `migrations` folder once per save, and its `on_configuration_changed` event lets scripts upgrade their `storage`. Many other games offer similar hooks; where they do not, version your save data (store a `data_version` number) and upgrade it on load.
- **Test with old saves.** Keep a folder of saves made with each released version of your mod, and load every one before each release.
- **Make removal safe where you can.** Clean up your additions when the game offers a way to detect removal, and document what is left behind when it does not.

## 13.4 When the game updates

1. Read the developer’s patch notes and modding changelogs the day they appear. Many developers publish API changes ahead of release, and test builds (experimental branches, snapshots, public betas) let you update before players arrive.
2. Update frameworks and dependencies first; your mod cannot load before they do.
3. Run your automated checks, then the full test plan from Chapter 10.
4. Release with a clear changelog line: “Updated for game 2.1. No gameplay changes.”
5. Tell players on the mod page while the update is in progress, so they do not flood you with “is it dead?” comments.

## 13.5 Working with others

- Use an issue tracker (GitHub Issues or similar) as the single list of bugs and requests.
- Ask contributors to send changes as pull requests, and review them the way you review your own code.
- Write a short `CONTRIBUTING.md`: how to build, how to test, code style, and the licence contributions fall under.
- Credit every contributor in the changelog and the mod page.

## 13.6 Ending well

Every mod eventually stops being developed. End it on purpose:

- Say so clearly on the mod page, with the last supported game version.
- If you are willing, invite someone to take it over, transfer it on the platform properly, and announce the new maintainer.
- Give it an open licence that lets others continue it, if you have not already.
- Leave the last working version available.

Modding is a hobby for most people. Set limits on support hours, mute channels that drain you, and remember that a finished small mod is worth more than an abandoned big one.

## Exercises

1. Initialise a Git repository for your Tinkerton mods, add the `.gitignore` from Section 13.1, make three commits and tag one as `v1.0.0`.
2. Your item `copper_wire` must be renamed `wire_copper` for consistency. Write the step-by-step plan that keeps existing saves working.
3. Write the changelog entries for versions 1.0.0, 1.0.1 (a fix) and 1.1.0 (a feature) of Reinforced Gears, in Factorio’s changelog format.
