# Chapter 12: Saving and loading


Players expect a game to remember their settings and progress, and they do not forgive losing either. This chapter covers what to save, where Unity lets you put it, how to serialize it, and how to write files so that a crash or a full disk does not destroy a player's save. Ember Run saves volume and control settings, the chosen difficulty, and the best score and time for each difficulty.

## 12.1 Decide what to save

Saving is easiest when you decide early what state matters, and keep that state in plain data objects separate from GameObjects. You cannot save a GameObject directly; you save the facts needed to rebuild it.

Sort what you might save into kinds:

| Kind | Examples | Where |
| --- | --- | --- |
| Settings | Volume, bindings, text size, difficulty | `PlayerPrefs` or a small settings file |
| Progress | Unlocks, best scores, story flags | A save file |
| Session state | Positions of everything mid-level | A save file, only if the game supports saving mid-level |

Ember Run rounds last 90 seconds, so it saves settings and progress but not session state. Many good games make the same choice; saving mid-level multiplies the work, because every object that can change must be able to write and restore itself.

## 12.2 PlayerPrefs for small settings

`PlayerPrefs` stores ints, floats and strings by key. It is the quickest option and suits settings:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public static class SettingsPrefs
{
    private const string MusicKey = "music-volume";
    private const string DifficultyKey = "difficulty";

    public static float MusicVolume
    {
        get => PlayerPrefs.GetFloat(MusicKey, 0.8f);   // second argument: value if the key is missing
        set { PlayerPrefs.SetFloat(MusicKey, Mathf.Clamp01(value)); PlayerPrefs.Save(); }
    }

    public static int Difficulty
    {
        get => PlayerPrefs.GetInt(DifficultyKey, 1);
        set { PlayerPrefs.SetInt(DifficultyKey, value); PlayerPrefs.Save(); }
    }
}
```

Its limits: it stores only those three types, it lives in a platform-specific place (the registry on Windows, a preferences file on macOS, browser storage on the web), and it is not designed for large data. Unity writes it to disk when the application quits normally; calling `PlayerPrefs.Save()` after important changes protects against crashes. Use it for settings, and a real file for progress.

## 12.3 Serializing with JsonUtility

`JsonUtility` converts objects to and from JSON using the same rules as Unity's serializer (Chapter 11): public fields and `[SerializeField]` private fields of serializable types, on classes and structs marked `[Serializable]`.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using System.Collections.Generic;

namespace EmberRun
{
    [Serializable]
    public class DifficultyRecord
    {
        public string difficulty;      // "Easy", "Normal", "Hard"
        public int bestEmbers;
        public float bestTimeLeft;     // seconds left on the clock when the last ember was taken
    }

    [Serializable]
    public class SaveData
    {
        public const int CurrentVersion = 2;

        public int version = CurrentVersion;
        public List<DifficultyRecord> records = new List<DifficultyRecord>();
        public bool tutorialSeen;      // added in version 2
    }
}
```

`JsonUtility.ToJson(data, prettyPrint: true)` turns it into text such as:

```json
{
    "version": 2,
    "records": [
        { "difficulty": "Normal", "bestEmbers": 12, "bestTimeLeft": 21.5 }
    ],
    "tutorialSeen": true
}
```

`JsonUtility.FromJson<SaveData>(json)` reads it back. Its limits follow from Unity's serializer: no dictionaries (use a list of records, as above), no properties, no polymorphism, and the top level must be an object, not a bare array. For more flexible JSON, the **Newtonsoft Json** package (`com.unity.nuget.newtonsoft-json`, installable from the Package Manager by name) handles dictionaries and polymorphism, and is slower.

## 12.4 Where save files go

Write save files to `Application.persistentDataPath`, a per-user, per-game folder that survives updates: under the user's `AppData\LocalLow` on Windows, `~/Library/Application Support` on macOS, the app's private storage on mobile. Never write into the game's install folder, which may be read-only. On the **Web** platform, files written there are kept in the browser's storage, where the player may clear them along with cookies, so keep web saves small and treat them as fragile.

## 12.5 Write files so they survive crashes

The naive save, `File.WriteAllText(path, json)`, has a nasty failure mode. If the game crashes, the device loses power or the disk fills up halfway through the write, the file is left half-written and the player's progress is gone. Three habits prevent this:

1. **Write to a temporary file, then swap it in.** Replacing a file is close to atomic on desktop file systems, so the save on disk is always either the old version or the new one.
2. **Keep the previous version as a backup**, and fall back to it if the main file is damaged.
3. **Detect damage with a checksum** stored alongside the data.

This code is plain .NET file IO, so it runs inside Unity as written and is tested here without it:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.IO;
using System.Text;

public static class SafeFile
{
    // FNV-1a: a fast 32-bit hash. It detects accidental damage; it is not security.
    public static uint Checksum(string text)
    {
        uint hash = 2166136261;
        foreach (byte b in Encoding.UTF8.GetBytes(text)) { hash ^= b; hash *= 16777619; }
        return hash;
    }

    public static void Write(string path, string contents)
    {
        string temp = path + ".tmp";
        File.WriteAllText(temp, $"{Checksum(contents):x8}\n{contents}");
        if (File.Exists(path)) File.Replace(temp, path, path + ".bak");   // old file becomes the backup
        else File.Move(temp, path);
    }

    public static bool TryRead(string path, out string contents, out string source)
    {
        foreach (string candidate in new[] { path, path + ".bak" })
        {
            source = Path.GetFileName(candidate);
            if (!File.Exists(candidate)) continue;
            string raw = File.ReadAllText(candidate);
            int newline = raw.IndexOf('\n');
            if (newline != 8) continue;                                     // header missing or damaged
            string body = raw.Substring(newline + 1);
            if (raw.Substring(0, 8) == $"{Checksum(body):x8}") { contents = body; return true; }
        }
        contents = null; source = null;
        return false;
    }
}

class Program
{
    static void Main()
    {
        string dir = Path.Combine(Path.GetTempPath(), "emberrun-save-demo");
        if (Directory.Exists(dir)) Directory.Delete(dir, recursive: true);
        Directory.CreateDirectory(dir);
        string path = Path.Combine(dir, "save.json");

        SafeFile.Write(path, "{\"version\":2,\"best\":9}");
        SafeFile.Write(path, "{\"version\":2,\"best\":12}");
        SafeFile.TryRead(path, out string data, out string from);
        Console.WriteLine($"{from}: {data}");

        // Simulate a crash mid-write: the main file is truncated.
        string damaged = File.ReadAllText(path);
        File.WriteAllText(path, damaged.Substring(0, damaged.Length - 6));
        SafeFile.TryRead(path, out data, out from);
        Console.WriteLine($"{from}: {data}");

        // Both copies destroyed: the caller must start a fresh save.
        File.WriteAllText(path, "garbage");
        File.WriteAllText(path + ".bak", "garbage");
        Console.WriteLine($"readable: {SafeFile.TryRead(path, out data, out from)}");
    }
}
// Expected output:
// save.json: {"version":2,"best":12}
// save.json.bak: {"version":2,"best":9}
// readable: False
```

When the main file is damaged, the player loses only their most recent change, not everything. That is the difference between a shrug and a one-star review.

## 12.6 Versioning and migration

Your save format will change after release. Version 1 of Ember Run had no `tutorialSeen` flag; version 2 does. Every save file carries a `version` field, and the loader upgrades old saves step by step:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.IO;
using UnityEngine;

namespace EmberRun
{
    public class SaveService
    {
        private readonly string path = Path.Combine(Application.persistentDataPath, "save.json");

        public SaveData Load()
        {
            if (!SafeFile.TryRead(path, out string json, out string source))
                return new SaveData();                       // first run, or both copies lost

            var data = new SaveData();
            JsonUtility.FromJsonOverwrite(json, data);       // fields missing from old files keep defaults
            if (source.EndsWith(".bak"))
                Debug.LogWarning("Main save was damaged; restored the backup.");
            return Migrate(data);
        }

        public void Save(SaveData data)
        {
            data.version = SaveData.CurrentVersion;
            SafeFile.Write(path, JsonUtility.ToJson(data, prettyPrint: true));
        }

        private static SaveData Migrate(SaveData data)
        {
            if (data.version < 2)
            {
                // Players who already have records have obviously played; skip the tutorial for them.
                data.tutorialSeen = data.records.Count > 0;
                data.version = 2;
            }
            // if (data.version < 3) { ... } added when version 3 exists
            return data;
        }
    }
}
```

`FromJsonOverwrite` fills an existing object rather than creating a new one, so any field missing from an old file keeps the default from `new SaveData()`. Each migration step upgrades one version to the next, so a version 1 save loaded by version 5 of the game passes through every step in order. Keep old save files from each released version as test fixtures, and check that they all load.

## 12.7 When to save

- **After meaningful changes**, such as a round ending with a new best score, not every frame.
- **When the application may be killed.** On mobile, the operating system can stop a backgrounded game without warning, and `OnApplicationQuit` may never run. Save in `OnApplicationPause(true)`, which Unity calls when the app goes to the background. On desktop, `OnApplicationFocus(false)` is a good extra moment.
- **Off the main thread, for big saves.** Serializing and writing a large file can cause a visible hitch. `Awaitable.BackgroundThreadAsync()` (Chapter 3) can move the file write to a worker thread; take a snapshot of the data on the main thread first, because Unity APIs, including `JsonUtility` on objects that reference engine types, must not be used from other threads while the game keeps changing the data.

## 12.8 Cheating, cloud saves and privacy

Save files on a player's device can always be edited. A checksum stops accidental damage and casual tinkering, not a determined player, and for a single-player game that is fine: the player is cheating only themselves. Anything that affects other players, such as leaderboards or multiplayer economies, must be validated on a server you control.

Cloud saves let players continue on another device. Platform services such as Steam Cloud can sync files in `persistentDataPath` with configuration only; Unity's **Cloud Save** service stores data through an API. Either way, design for conflicts: two devices may both have newer saves than the cloud.

If you save anything that identifies a person, such as an email address or a player name tied to an account, privacy laws such as the EU's GDPR may apply. The simplest policy for a small game is not to collect personal data at all.

## 12.9 Exercises

1. Add `SettingsPrefs` properties for SFX volume and text size, and load them into the mixer and UI at start-up.
2. Write `RecordFor(string difficulty)` on `SaveData`, returning the record for a difficulty and creating it if missing. Why not use a dictionary in `SaveData` itself?
3. Extend the `SafeFile` test so it also checks what happens when the `.tmp` file is left behind by a crash between writing and replacing. Does the next save still work?
4. Version 3 of Ember Run renames `bestTimeLeft` to `bestClearSeconds` (time taken rather than time left, for a 90-second round). Write the migration step. What information do you need that the old save does not contain?
5. Save the game when the player alt-tabs away on desktop. Which method do you use, and how do you avoid saving twice when the game also quits?
