# Chapter 15: Building and publishing a complete small game


A game that only runs in your editor is a prototype. This chapter finishes Ember Run: it adds the round rules that tie the systems together, the pause and end screens, and the save hooks, then builds the game for desktop and the web and publishes it on itch.io. It ends with what changes when you aim for Steam or mobile stores.

## 15.1 The round rules

Every system so far, from movement and drones to the HUD and saving, needs someone to say when a round starts, when it ends, and how. That is the job of a small rules object. As with the drone brain and the dash gate, keeping it in plain C# lets you test the whole game's logic in milliseconds:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public enum RoundState { Ready, Playing, Paused, Won, Lost }

public class RoundRules
{
    public RoundState State { get; private set; } = RoundState.Ready;
    public float TimeLeft { get; private set; }
    public int Embers { get; private set; }
    public int EmbersNeeded { get; }
    public int Lives { get; private set; }

    public event Action<RoundState> StateChanged;

    public RoundRules(float seconds, int embersNeeded, int lives)
    {
        TimeLeft = seconds; EmbersNeeded = embersNeeded; Lives = lives;
    }

    public void Start() { if (State == RoundState.Ready) Set(RoundState.Playing); }

    public void TogglePause()
    {
        if (State == RoundState.Playing) Set(RoundState.Paused);
        else if (State == RoundState.Paused) Set(RoundState.Playing);
    }

    public void Tick(float dt)
    {
        if (State != RoundState.Playing) return;
        TimeLeft = Math.Max(0f, TimeLeft - dt);
        if (TimeLeft == 0f) Set(RoundState.Lost);
    }

    public void CollectEmber()
    {
        if (State != RoundState.Playing) return;
        Embers++;
        if (Embers >= EmbersNeeded) Set(RoundState.Won);
    }

    public void LoseLife()
    {
        if (State != RoundState.Playing) return;
        Lives--;
        if (Lives <= 0) Set(RoundState.Lost);
    }

    private void Set(RoundState next)
    {
        State = next;
        StateChanged?.Invoke(next);
    }
}

class Program
{
    static void Main()
    {
        var round = new RoundRules(seconds: 90f, embersNeeded: 3, lives: 2);
        round.StateChanged += s => Console.WriteLine($"-> {s} (time {round.TimeLeft:0.0}, embers {round.Embers}, lives {round.Lives})");

        round.CollectEmber();                 // ignored: not started
        round.Start();
        for (int i = 0; i < 600; i++) round.Tick(1f / 60f);   // 10 seconds
        round.CollectEmber();
        round.TogglePause();
        round.Tick(5f);                       // paused: the clock does not move
        round.CollectEmber();                 // paused: ignored
        round.TogglePause();
        round.LoseLife();
        round.CollectEmber();
        round.CollectEmber();                 // third ember wins
        round.LoseLife();                     // after the round ends: ignored

        var timeout = new RoundRules(seconds: 1f, embersNeeded: 3, lives: 2);
        timeout.Start();
        timeout.Tick(0.6f); timeout.Tick(0.6f);
        Console.WriteLine($"timeout: {timeout.State}, time left {timeout.TimeLeft}");
    }
}
// Expected output:
// -> Playing (time 90.0, embers 0, lives 2)
// -> Paused (time 80.0, embers 1, lives 2)
// -> Playing (time 80.0, embers 1, lives 2)
// -> Won (time 80.0, embers 3, lives 1)
// timeout: Lost, time left 0
```

Each method ignores calls in the wrong state, which makes the rules robust to the messy order in which game events really arrive: an ember collected on the same frame the timer ran out, a life lost after winning. Writing these cases down as a test catches the bugs that otherwise appear only in playtesting.

## 15.2 The game controller

The controller is the one component that knows about everything. It creates the rules from the chosen difficulty, connects events between systems, and translates rule states into Unity actions: time scale, input maps, screens and saving.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

namespace EmberRun
{
    public class GameController : MonoBehaviour
    {
        [SerializeField] private DifficultyConfig difficulty;
        [SerializeField] private EmberSpawner spawner;
        [SerializeField] private PlayerInputReader input;
        [SerializeField] private HudView hud;
        [SerializeField] private EndScreenView endScreen;
        [SerializeField] private PauseMenuView pauseMenu;
        [SerializeField, Min(1)] private int lives = 3;

        private RoundRules rules;
        private SaveService saves;
        private SaveData save;

        private void Awake()
        {
            saves = new SaveService();
            save = saves.Load();
            rules = new RoundRules(difficulty.RoundSeconds, difficulty.EmberCount, lives);
        }

        private void OnEnable()
        {
            rules.StateChanged += OnStateChanged;
            input.PausePressed += rules.TogglePause;
        }

        private void OnDisable()
        {
            rules.StateChanged -= OnStateChanged;
            input.PausePressed -= rules.TogglePause;
            Time.timeScale = 1f;                      // never leave the game paused behind us
        }

        private void Start()
        {
            spawner.SpawnAll();
            foreach (Ember ember in spawner.Spawned)
                ember.Collected += OnEmberCollected;
            hud.ShowEmbers(0, rules.EmbersNeeded);
            hud.ShowLives(rules.Lives);
            rules.Start();
        }

        private void Update()
        {
            rules.Tick(Time.deltaTime);
            hud.ShowTime(rules.TimeLeft);
        }

        public void OnPlayerFellOff()                 // called by the KillZone (Chapter 8 exercise)
        {
            rules.LoseLife();
            hud.ShowLives(rules.Lives);
        }

        private void OnEmberCollected(Ember ember)
        {
            rules.CollectEmber();
            hud.ShowEmbers(rules.Embers, rules.EmbersNeeded);
        }

        private void OnStateChanged(RoundState state)
        {
            bool paused = state == RoundState.Paused;
            Time.timeScale = paused ? 0f : 1f;
            pauseMenu.SetVisible(paused);

            if (state == RoundState.Won || state == RoundState.Lost)
            {
                Time.timeScale = 0f;
                InputSystem.actions.FindActionMap("Player").Disable();
                bool newBest = RecordResult(state == RoundState.Won);
                endScreen.Show(state == RoundState.Won, rules.Embers, rules.TimeLeft, newBest);
            }
        }

        private bool RecordResult(bool won)
        {
            DifficultyRecord record = save.RecordFor(difficulty.name);   // Chapter 12, exercise 2
            bool better = rules.Embers > record.bestEmbers ||
                          (won && rules.Embers == record.bestEmbers && rules.TimeLeft > record.bestTimeLeft);
            if (better)
            {
                record.bestEmbers = rules.Embers;
                record.bestTimeLeft = won ? rules.TimeLeft : 0f;
                saves.Save(save);
            }
            return better;
        }
    }
}
```

`EndScreenView` and `PauseMenuView` follow the `MainMenuView` pattern from Chapter 9; their *Restart* buttons reload the Game scene, and *Main menu* loads MainMenu. When the scene reloads, `OnDisable` restores `Time.timeScale` and the new scene's controller re-enables the *Player* map in its own start-up, which the exercises ask you to add. Forgetting to restore global state such as time scale and input maps when leaving a scene is one of the most common shipping bugs in Unity games.

## 15.3 Finishing: the last ten percent

Before building, play the whole game as a stranger would, from launch to quit, and fix what you find. A checklist for Ember Run, and most small games:

- [ ] The game starts in the main menu, and every menu works with mouse, keyboard and gamepad.
- [ ] Settings (volume, text size, difficulty, bindings) apply immediately and persist after quitting.
- [ ] Pausing stops everything that should stop; unpausing resumes it.
- [ ] Every way a round can end (win, timeout, last life) shows the end screen, and *Restart* produces a clean round.
- [ ] No errors or warnings appear in the Console during a full session.
- [ ] The game looks right at 16:9, 16:10, 21:9 and in a small window.
- [ ] Quitting from the menu works on every platform you ship.
- [ ] Credits list every asset you did not make, with its licence.

Then have three people who have never seen the game play it while you watch silently. Note where they hesitate; that is your to-do list.

## 15.4 Player settings

Open **Edit > Project Settings > Player** and set, at least:

| Setting | Why |
| --- | --- |
| **Company Name**, **Product Name** | Used for the window title and the save folder path under `persistentDataPath`. Changing them after release moves players' saves |
| **Version** | Shown to players and stored with saves; bump it for every release |
| **Default Icon** | The application icon |
| **Resolution and Presentation** | Fullscreen mode and default window size for desktop |
| **Splash Image** | Your own logo; on Personal with Unity 6 the Unity logo is optional (Chapter 1) |
| **Scripting Backend** | *Mono* builds faster; *IL2CPP* runs faster and is required on some platforms |

Set the company and product names before your first public build, precisely because they decide where saves live.

## 15.5 Build Profiles

Builds are configured in **File > Build Profiles** ([Unity, 2026g](https://docs.unity.com/en-us/engine/6000.7/manual/building-and-publishing/build-settings/build-profiles-reference)). The window lists platforms on the left. Each platform has settings, and you can create several **build profiles** per platform, for example *Windows Demo* and *Windows Release*, each with its own scene list and settings overrides.

1. Select **Windows** (or **macOS**, **Linux**) and make it the active platform. Switching platform re-imports assets for that platform, which can take a while in large projects.
2. Check the scene list: MainMenu first, then Game.
3. For a test build, tick **Development Build** and **Autoconnect Profiler** (Chapter 14). For a release, untick both.
4. Click **Build**, choose an empty folder, and wait.

A desktop build is a folder: the executable plus a `_Data` folder (and on Windows a `UnityPlayer.dll` and others). Ship the whole folder, usually as a zip. **Build and Run** builds and launches in one step.

## 15.6 Web builds

A Web build runs in browsers via WebAssembly, which makes it the easiest way to let people try your game: no download, no installer. Select **Web** in Build Profiles and note:

- **Compression.** Builds are compressed with Brotli (smallest) or Gzip. Servers must send the matching `Content-Encoding` header, or the browser fails to load the game. itch.io and most game portals handle this for you; on your own server, either configure the headers or tick **Decompression Fallback** in Player settings, which works anywhere at the cost of slower loading.
- **Size and memory.** Players download the whole build before playing. Keep it small: compress textures, strip unused packages, and check the build report (Chapter 14's habits pay off here).
- **Input and audio.** Browsers block audio until the player interacts with the page, and the Escape key leaves fullscreen rather than reaching your game. Bind *Pause* to another key as well, such as P, for web players.
- **Quitting.** There is nothing to quit to; hide the *Quit* button with `#if !UNITY_WEBGL` or check `Application.platform` at run time.
- **Saves** live in browser storage and are fragile (Chapter 12).

You cannot open a Web build by double-clicking its `index.html`; browsers block the files from loading. Use **Build and Run**, which serves it locally, or upload it.

## 15.7 Publishing on itch.io

[itch.io](https://itch.io) is an open marketplace where anyone can publish a game for free, set a price or "pay what you want", and keep most of the revenue. It is the usual first home for small and jam games.

1. Create an account, then **Upload new project**. Set the kind of project to *HTML* for a web build or *Downloadable* for desktop builds.
2. For the web version, zip the Web build folder so that `index.html` is at the top level of the zip, upload it, and tick **This file will be played in the browser**. Set the embed size to match your game's resolution.
3. For desktop versions, zip each build folder and upload them, tagging each with its platform.
4. Write the page: a short description, at least three screenshots, a GIF of play, the controls, and credits.
5. Save as a draft, check it from another browser where you are not logged in, then make it public.

For repeated uploads, itch.io's command-line tool **butler** uploads only what changed. Its basic form is `butler push directory user/game:channel`, where the channel name (such as `windows` or `html5`) tells itch.io the platform ([itch.io, n.d.](https://itch.io/docs/butler/pushing.html)):

```bash
butler push Builds/Windows yourname/ember-run:windows --userversion 1.0.1
butler push Builds/Web yourname/ember-run:html5 --userversion 1.0.1
```

## 15.8 Steam, consoles and mobile

**Steam.** Join the Steamworks partner programme and pay the Steam Direct fee of $100 USD per game, which is recouped once the game earns $1,000 USD in adjusted gross revenue ([Valve, n.d.](https://partner.steamgames.com/doc/gettingstarted/appfee)). Build with your usual desktop profiles; the Steamworks SDK, used through a community wrapper such as Steamworks.NET or Facepunch.Steamworks, adds achievements, cloud saves and overlays. Plan the store page weeks ahead, because wishlists before launch drive visibility.

**Consoles** need Unity Pro or above (Chapter 1), a developer agreement with the console maker, development kits and certification. Treat it as a project of its own after a PC release.

**Mobile.** Add the Android or iOS module, switch platform, and design for touch from the start, using the Input System's touch support or on-screen controls. Building for iOS requires a Mac with Xcode. Both stores require developer accounts, privacy information and age ratings, and review your app before release.

Whatever the store, respect asset licences. Asset Store items may be used in your games but not redistributed as assets; free assets from other sites carry their own licences, some requiring credit and some forbidding commercial use. Keep a list of every third-party asset and its licence as you go, not at the end.

## 15.9 After release

- **Version everything.** Bump the version for each upload, tag the commit in Git (the Git and developer tools book covers tags), and keep the build. When a player reports a bug in 1.0.1, you need to be able to reproduce 1.0.1.
- **Collect crashes.** Unity's diagnostics services, or the platform's own crash reporting, show you exceptions from players' machines. Exceptions logged in a build also appear in the player log file, whose location for each platform is listed in the Unity Manual's log files page.
- **Patch carefully.** Test that old saves load in the new version (Chapter 12).
- **Scope the next one.** Every finished game teaches more than three abandoned ones. Ember Run took fifteen chapters; your next small game should be similar in size, with one new idea.

## 15.10 Exercises

1. Write `EndScreenView` and `PauseMenuView` in the style of Chapter 9, and make the Game scene re-enable the *Player* action map when it starts.
2. Add a three-second "Ready" countdown before `rules.Start()`. Should the countdown use scaled or unscaled time, and why?
3. Extend the `RoundRules` test with a case where the last ember is collected on the same frame the timer reaches zero. Which should win, and how do you make the code do that deliberately rather than by accident?
4. Build Ember Run for your desktop and for the Web. Compare the sizes. Which three assets contribute most to each? (The editor log, opened from the Console menu, lists asset sizes after a build.)
5. Publish Ember Run on itch.io as a draft, test the web version in two browsers, and ask a friend to play it. Write down three changes you would make for version 1.1.
