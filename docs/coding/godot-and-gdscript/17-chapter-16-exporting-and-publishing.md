# Chapter 16: Exporting and publishing


A game is finished when someone else can play it. This chapter turns a Godot project into files for Windows, macOS, Linux, the web and mobile, then covers what to check before release, how to publish on itch.io and the outline of a Steam release, and how to meet Godot’s licence terms. The worked example exports Sky Hopper for the desktop and the web and publishes it on itch.io.

## 16.1 How exporting works

An exported Godot game has two parts:

1. An **export template**: a prebuilt copy of the engine without the editor, compiled for one platform.
2. A **PCK** (pack) file holding your project’s scenes, scripts and imported assets. By default it is embedded in or placed beside the executable.

Templates are a separate download from the editor. Open **Editor > Manage Export Templates** and click **Download and Install**, or since Godot 4.7, tick only the platforms and architectures you need and install those. Templates must match your exact editor version; after upgrading Godot, install the new templates too.

Then open **Project > Export** and click **Add** to create an **export preset** per platform. Presets are saved in `export_presets.cfg` in the project folder. Each preset has:

- **Options** specific to the platform: icon, version numbers, architecture, signing, and so on. Godot 4.8 added a filter box to find options quickly.
- **Resources**: which files to include. **Export all resources in the project** is the default; you can exclude folders such as raw art sources with filters.
- **Features**: custom feature tags your code can test (Section 16.3).
- **Encryption**, which needs custom-compiled templates and is rarely worth it.

Click **Export Project**, choose a folder outside the project (for example a sibling `builds` folder), and untick **Export With Debug** for a release build. Debug builds print more information and allow remote debugging; release builds are smaller and faster and are what players should get.

Exports can also run from the command line, which suits automated builds:

```bash
godot --headless --path /path/to/sky_hopper --export-release "Windows Desktop" ../builds/windows/sky_hopper.exe
```

The preset name must match one in `export_presets.cfg`. `--export-debug` makes a debug build and `--export-pack` exports only the PCK.

## 16.2 Platforms

| Platform | What you need | Notes |
| --- | --- | --- |
| Windows | Templates | Exports an `.exe`; unsigned executables trigger SmartScreen warnings until a code signing certificate is used |
| Linux | Templates | Exports an executable for x86\_64 or ARM |
| macOS | Templates; for distribution, an Apple Developer account | Exports a `.app` in a `.zip` or `.dmg`; without signing and notarisation, macOS warns users and may block the app; Godot 4.8 can export a single architecture |
| Web | Templates; the **Compatibility** renderer | Exports HTML, JavaScript and WebAssembly; needs a web server, not a file opened from disk |
| Android | OpenJDK 17 and the Android SDK; a keystore for release | Godot 4.8’s Android SDK Manager automates most SDK setup; can export APK or AAB, and an AAR library since 4.8 |
| iOS and visionOS | A Mac with Xcode and an Apple Developer account | Exports an Xcode project you build and submit from Xcode |

Two settings matter for every platform: the **application icon** (Project Settings > Application > Config > Icon, plus platform-specific icon options in the preset) and the **version** (Project Settings > Application > Config > Version, which presets can copy into platform version fields).

On the web, three details deserve attention:

- **Threads.** Since Godot 4.3, web exports default to a single-threaded build that runs without special server configuration and works well on Apple devices. Enabling **Thread Support** can improve performance but requires the server to send cross-origin isolation headers.
- **Audio and input** only start after the player first clicks or presses a key on the page, a browser rule. A title screen with a “click to start” prompt hides this naturally.
- **Size.** The engine’s WebAssembly file is several megabytes before your content; keep textures and audio compressed.

With the **shader baker** (Godot 4.5 and later) enabled in export options, shaders are compiled for the target platform at export time, which shortens loading and removes stutter the first time an effect appears, especially on Apple and Direct3D 12 devices.

## 16.3 Feature tags: behaving differently per platform

Code can ask what kind of build it is running in with `OS.has_feature()`. Built-in tags include the platform (`windows`, `macos`, `linux`, `android`, `ios`, `web`), the kind of device (`pc`, `mobile`), and the build type (`debug`, `release`, `editor`, `template`). Presets can add custom tags such as `demo` or `steam`.

```gdscript
# Fragment: in a main menu's _ready()
# Quitting makes no sense in a browser tab, so hide the button there.
%QuitButton.visible = not OS.has_feature("web")

if OS.has_feature("mobile"):
	$TouchControls.show()

if OS.has_feature("debug"):
	$DebugOverlay.show()
```

Project settings can also be overridden per feature tag: in Project Settings, click the gear beside a setting and choose **Add Override For**, for example a lower shadow quality for `mobile`.

## 16.4 Before you release

Work through this checklist on an **exported release build**, on the platforms you are shipping to, ideally on a machine other than your own:

- **First run.** Delete `user://` (Project > Open User Data Folder in the editor; the exported game’s folder is the same unless you set a custom user directory) and start the game. Does it work with no settings or save file?
- **Paths.** Nothing writes to `res://`; every file loaded by a path string built at runtime is actually included in the export.
- **Resolution and aspect.** Try a small window, full screen, 4:3, 16:9 and ultrawide.
- **Input.** Keyboard, mouse and controller all work, including in menus; no keys are needed that some keyboards lack.
- **Performance** on the weakest hardware you support (Chapter 14), with a release build.
- **Audio** levels are balanced and the volume settings work and persist.
- **Quitting** saves what should be saved.
- **Credits and licences** are present (Section 16.7).
- **Errors.** No errors or warnings in the console or the log in `user://logs/`.

A few friends playing the exported build for ten minutes will find problems you have stopped being able to see.

## 16.5 Publishing on itch.io

itch.io is the easiest place to publish a small game: free to use, with a revenue share you choose (including 0 percent), and it runs web games directly in the browser.

1. Create an account, then **Upload new project**. Give it a title, a short description, cover image (630 by 500 pixels is the recommended size) and screenshots.
2. Choose **Kind of project**: **Downloadable** for desktop builds, **HTML** for a web game.
3. For a web build, zip the exported web folder so that `index.html` is at the top level of the zip, upload it, and tick **This file will be played in the browser**. Set the embed size to match your game’s resolution, and enable the fullscreen button. Only tick **SharedArrayBuffer support** if you exported with Thread Support.
4. For desktop builds, upload a zip per platform and tag each with its operating system.
5. Set pricing (free, paid, or “name your own price”), visibility (draft, restricted, public) and save. Test the page while it is still a draft.

For regular updates, itch.io’s command-line tool **butler** uploads only what changed, and versions each build:

```bash
butler push builds/web yourname/sky-hopper:html5 --userversion 1.0.0
butler push builds/windows yourname/sky-hopper:windows --userversion 1.0.0
butler push builds/linux yourname/sky-hopper:linux --userversion 1.0.0
```

The part after the colon is a **channel**; channel names containing `windows`, `linux`, `mac` or `osx`, and `android` are tagged with that platform automatically.

## 16.6 Steam, consoles and mobile stores

**Steam.** Join Steamworks as a developer, pay the Steam Direct fee (US $100 per game, recoupable from your revenue once the game earns at least $1,000), fill in the store page, and upload builds with Valve’s SteamPipe tools. Valve requires the store page to be reviewed before release and recommends announcing a “coming soon” page well before launch to collect wishlists. Steam features such as achievements and cloud saves need the Steamworks SDK; the community-maintained **GodotSteam** project provides Godot bindings for it.

**Mobile stores.** Google Play needs a developer account (a one-off registration fee), an Android App Bundle (AAB) signed with your upload key, a privacy policy and store listing. Apple’s App Store needs a paid annual Apple Developer Program membership, a Mac with Xcode, and Apple’s review. Check each store’s current fees and requirements before you start, as they change.

**Consoles.** Console platforms require approval as a developer from the console maker, confidential SDKs, and, for Godot, a porting partner or your own port, because console export templates cannot be distributed publicly. Several companies specialise in porting Godot games to consoles.

## 16.7 Licences and credits

Godot’s MIT licence asks one thing of you: include its licence text somewhere in your game, typically in a credits screen. Godot also includes third-party libraries with their own notices. The simplest compliant approach is to show the text Godot provides:

```gdscript
extends Control

@onready var credits_label: RichTextLabel = %CreditsLabel


func _ready() -> void:
	var version: String = ProjectSettings.get_setting("application/config/version", "dev")
	var text := "[b]Sky Hopper[/b] version %s\n\n" % version
	text += "Design and programming: your name\n"
	text += "Art and sound: Kenney (kenney.nl), CC0\n\n"
	text += "This game uses Godot Engine, available under the following license:\n\n"
	text += Engine.get_license_text()
	credits_label.text = text
```

The official manual’s *Complying with licenses* page lists the third-party notices and how to include them in full. Credit your assets too: even free assets often require attribution, and CC0 assets, which do not, are still good manners to credit.

Your own game can use any licence you like, open or proprietary. Godot takes no royalties and needs no splash screen.

## 16.8 Worked example: shipping Sky Hopper

1. **Prepare.** Set Project Settings > Application > Config > **Name** to `Sky Hopper`, **Version** to `1.0.0`, and an **Icon** (a 256 by 256 PNG works for most platforms). Turn on **Use Custom User Dir** so saves live in a folder named after the game. Add the credits screen from Section 16.7 to the main menu, and hide the Quit button on the web (Section 16.3).
2. **Install templates** for Godot 4.8 through **Editor > Manage Export Templates**.
3. **Create presets** in **Project > Export**: Windows Desktop, Linux, macOS and Web. Set the Windows icon, the macOS bundle identifier (for example `com.yourname.skyhopper`), and leave the Web preset’s Thread Support off.
4. **Export** each preset to its own folder under `builds/`, with **Export With Debug** unticked.
5. **Test the web build locally.** Browsers will not run it from a file, so serve the folder. In the editor, the Web preset’s **Run in Browser** button (the remote debug icon in the top-right of the editor once a Web preset exists) starts a local server and opens the game. Python’s built-in server also works for a single-threaded build: run `python -m http.server 8000` in the `builds/web` folder and open `http://localhost:8000`.
6. **Run the checklist** from Section 16.4 on each build.
7. **Publish on itch.io** as a draft (Section 16.5): the web build as playable in the browser at 640 by 360 with fullscreen enabled, plus the desktop zips as downloads. Play it on the itch.io page, on another computer if possible, then make it public.
8. **Announce it** with a short gameplay GIF or video, and ask for feedback. Then fix what players find and push an update with butler.

Congratulations: you have made and shipped a game.

## 16.9 Where to go next

You now know enough Godot to build small games alone and to learn the rest from the documentation. Directions worth exploring:

- **Multiplayer.** Godot’s high-level multiplayer API (`MultiplayerSpawner`, `MultiplayerSynchronizer` and `@rpc` functions) covers networked games.
- **C# and GDExtension.** Write performance-critical code in C# (with the .NET build) or in C++, Rust and other languages through GDExtension.
- **Editor tools.** `@tool` scripts and editor plugins can automate level building and content pipelines.
- **Game AI.** The *Game AI* book in this library goes far beyond navigation: steering, behaviour trees, utility AI and more.
- **Other engines.** *Unity and C#* and *Browser 3D Games with three.js* show how the same ideas look elsewhere, which deepens your understanding of all of them.
- **Game jams.** Events such as the Global Game Jam, Ludum Dare and the many jams on itch.io give you a deadline, a theme and an audience. Nothing improves game development skill faster than finishing many small games.

## Common mistakes

- **Templates for the wrong version.** Template and editor versions must match exactly.
- **Testing only in the editor.** Exported builds differ: `res://` is read-only, performance differs, and missing files show up only there.
- **Opening a web export from disk.** It needs a web server.
- **Using Forward+ for a web game.** The web needs the Compatibility renderer.
- **Shipping a debug build.** It is larger and slower. Untick Export With Debug.
- **Forgetting the licence text.** Include Godot’s licence and your assets’ credits.
- **Uploading an itch.io web zip with an extra folder level.** `index.html` must be at the top of the zip.

## Summary

- Exporting combines a platform’s export template with your project’s PCK; install templates matching your editor version, then create a preset per platform in **Project > Export**.
- Desktop exports are straightforward; macOS distribution needs signing and notarisation; the web needs the Compatibility renderer and a server; Android needs OpenJDK 17, the SDK and a keystore; iOS needs a Mac and Xcode.
- `OS.has_feature()` and per-feature setting overrides adapt one project to each platform.
- Test exported release builds against a checklist before releasing.
- itch.io is the easiest storefront, with butler for updates; Steam costs $100 per game and has a review process; mobile stores and consoles have their own accounts and requirements.
- Include Godot’s licence text, for example with `Engine.get_license_text()`, and credit your assets.

## Exercises

1. Export Sky Hopper for your own operating system as both a debug and a release build. Compare their file sizes and explain the difference.
2. Add a custom feature tag `demo` to a second preset, and make the demo build stop after level 1 with a “Thanks for playing the demo” screen.
3. Use a project setting override so that the `mobile` feature uses a 0.75 render scale in Orb Rush (**Rendering > Scaling 3D > Scale**).
4. Write a shell script or batch file that exports all four desktop and web presets from the command line into a dated folder.
5. Create an itch.io draft page for Orb Rush. Which kind of project should it be, and why can it not be played in the browser without changes?
6. List everything that must appear in Sky Hopper’s credits screen to comply with the licences of Godot and of the assets suggested in Chapter 11.
