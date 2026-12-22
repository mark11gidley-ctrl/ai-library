# Chapter 1: Unity in late 2026


Unity is a game engine and editor that lets one person or a large team build games for desktop, mobile, web, consoles and XR from one project. This chapter explains what that means, which version to install, what it costs, and how to make and run your first project.

## 1.1 What an engine gives you

A game is a loop. Many times a second it reads input, updates the state of the world, simulates physics, and draws a picture. The game programming fundamentals book builds that loop by hand. An engine gives it to you ready-made, together with the systems around it:

- a **renderer** that draws meshes, sprites, lights and effects on the GPU;
- **physics** engines for 3D (NVIDIA PhysX) and 2D (Box2D);
- **audio**, **animation**, **input**, **UI** and **networking** systems;
- an **asset pipeline** that imports models, textures and sounds and converts them for each platform;
- an **editor** where you assemble scenes visually and see your game running inside it;
- **build tools** that package the same project for many platforms.

You write C# scripts that plug into this machinery. Unity calls your code at defined moments, such as once when an object appears and once every frame, and you change the world through its APIs. Learning Unity is mostly learning which moments exist and which APIs to call in them.

## 1.2 Versions: Unity 6.7 LTS and Unity 7

Unity renamed its versions in 2024. After Unity 2023 came **Unity 6**, whose internal version numbers start with 6000 (for example 6000.0, 6000.3, 6000.7). Unity 6 had a series of updates through 2025 and 2026: some were supported short term, and some were LTS releases supported for two years.

**Unity 6.7 LTS** was announced on 4 December 2026 and is the last release of the Unity 6 family ([Unity, 2026a](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329); [The Inference, 2026](https://theinference.org/article/unity-trading-at-10-61-times-sales-ships-the-final-unity-6-release-with-two-years-of-support)). Its headline changes are in the URP renderer, faster code reloading in the editor, and experimental support for **CoreCLR**, the modern .NET runtime, alongside the long-standing Mono runtime.

**Unity 7** is in preview. Its main change is moving the engine's scripting runtime from Mono to CoreCLR. A preview is for trying things, not for shipping, so this book uses 6.7. Almost everything here carries over: GameObjects, components, prefabs, scenes and the C# you write stay the same. When you move to Unity 7 later, expect to update packages and some editor workflows, not to relearn the engine.

One more change matters to newcomers. Unity has had three render pipelines: the old **Built-in Render Pipeline**, the **Universal Render Pipeline (URP)** that runs everywhere, and the **High Definition Render Pipeline (HDRP)** for high-end PCs and consoles. The Built-in pipeline is now deprecated, though still supported through the 6.7 LTS lifecycle ([Unity, 2026b](https://docs.unity.com/en-us/engine/6000.7/manual/scripting/managing-update-order/execution-order)). Start new projects on URP. Older tutorials that use Built-in still teach useful scripting, but their rendering steps will not match.

## 1.3 What Unity costs

Unity's licensing changed several times between 2023 and 2025, and old articles still describe plans that no longer exist. The rules that apply in late 2026:

| Plan | Price | Who must use it |
| --- | --- | --- |
| Personal | Free | Individuals and small companies (Pro is required above the $200,000 USD line) |
| Pro | $2,310 USD a year per seat (or $210 a month) | Required for businesses with over $200,000 USD in funding or annual revenue |
| Enterprise | Custom pricing | Required for businesses with over $25 million USD in funding or annual revenue |

Prices and thresholds are from Unity's plans page as read on 21 December 2026 ([Unity, 2026c](https://unity.com/en/products)). Three further facts are worth knowing:

- **There is no per-install Runtime Fee.** Unity announced one in 2023 and cancelled it for games in September 2024 ([Unity, 2024](https://unity.com/en/blog/unity-is-canceling-the-runtime-fee)).
- **The "Made with Unity" splash screen is optional** on Personal for games built with Unity 6 and later (same source).
- **Publishing to consoles needs Pro or above**, plus the console maker's own developer programme. Desktop, mobile, web and most XR devices are included in Personal.

Students can get Unity through Unity's education programmes, which are listed from the plans page. Licences change; check the plans page before you sign anything.

## 1.4 Installing Unity

Unity is installed through the **Unity Hub**, a small launcher that manages editor versions, projects and your licence.

1. Download Unity Hub from [unity.com/download](https://unity.com/download) and sign in with a Unity account. Personal activates automatically.
2. In the Hub, open **Installs**, choose **Install Editor**, and pick the latest **Unity 6.7 LTS** release.
3. Add **modules** for the platforms you will build for. For this book, add the build support for your own desktop operating system and **Web**. Add Android or iOS only if you need them; each module is several gigabytes.
4. Make sure a code editor is selected. On Windows and macOS the installer offers Visual Studio. Many Unity developers use **JetBrains Rider** or **Visual Studio Code** with the Unity extension instead. All three give you code completion and let you attach a debugger to the editor.

Keep projects on a fast local drive, not a cloud-synced folder. Unity writes thousands of small files into a `Library` folder that cloud sync tools handle badly.

## 1.5 Your first project

In the Hub, choose **Projects > New project** and pick the **Universal 3D** template. Name it `EmberRun`. When the editor opens you will see a default scene with a camera, a light and a ground plane.

Every Unity project has the same top-level folders:

| Folder | What it holds | Put it in version control? |
| --- | --- | --- |
| `Assets/` | Everything you make or import: scenes, scripts, models, textures, sounds | Yes |
| `Packages/` | The manifest that lists the packages the project uses | Yes |
| `ProjectSettings/` | Project-wide settings: input, physics, quality, tags and layers | Yes |
| `Library/` | Unity's cache of imported assets; rebuilt automatically | No |
| `Temp/`, `Logs/`, `UserSettings/` | Temporary and per-user files | No |

The Git and developer tools book explains version control. For Unity, use Git with Git LFS for large binary assets, or Unity Version Control, and start from a standard Unity `.gitignore` such as the one in GitHub's [gitignore repository](https://github.com/github/gitignore/blob/main/Unity.gitignore). Also set **Edit > Project Settings > Editor > Asset Serialization** to **Force Text** (the default in new projects) so scenes and prefabs are text files that Git can diff and merge.

## 1.6 A first script

Right-click in the **Project** window and choose **Create > MonoBehaviour Script** (in some versions, **Create > Scripting > MonoBehaviour Script**). Name it `Spinner`. The file name and the class name must match. Open it and replace its contents:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

public class Spinner : MonoBehaviour
{
    [SerializeField] private float degreesPerSecond = 90f;

    private void Update()
    {
        transform.Rotate(0f, degreesPerSecond * Time.deltaTime, 0f);
    }
}
```

Back in the editor, create a cube with **GameObject > 3D Object > Cube**, select it, and drag the `Spinner` script onto it in the **Inspector**. Press **Play**. The cube turns at 90 degrees a second.

Three ideas in these few lines run through the whole book:

- **A script is a component.** `Spinner` derives from `MonoBehaviour`, which lets it be attached to a GameObject. The cube is a GameObject with several components; you just added one.
- **Unity calls you.** You never call `Update`. Unity finds it by name and calls it once per frame.
- **Frame rate independence.** Frames do not take a fixed time. `Time.deltaTime` is the time in seconds since the last frame, so multiplying a per-second speed by it gives the right amount of rotation for this frame whatever the frame rate.

`[SerializeField]` makes the private field appear in the Inspector, where you can change it without editing code. While the game is playing, try changing **Degrees Per Second** in the Inspector. The cube responds at once. When you stop Play mode, the value goes back to what it was before you pressed Play. That surprises everyone once; Chapter 4 explains why it happens and how to keep changes you like.

## 1.7 Where to get help

- The [Unity Manual](https://docs.unity.com/en-us/engine/6000.7/manual) explains systems and workflows.
- The [Scripting API reference](https://docs.unity.com/en-us/engine/6000.7/script-reference) documents every class and member. When a listing in this book uses an API you do not know, look it up there.
- [Unity Learn](https://learn.unity.com) has free guided courses, including "Unity Essentials" and the "Junior Programmer" pathway.
- [Unity Discussions](https://discussions.unity.com) is the official forum.

Make sure any page you read is for Unity 6. The version is in the URL (`6000.7`) and in the page header.

## 1.8 Exercises

1. Install Unity 6.7 LTS with Web build support and create the `EmberRun` project from the Universal 3D template.
2. Add `Spinner` to three cubes. Give each a different speed in the Inspector. Why can one script produce three different behaviours?
3. Change `Spinner` so the cube also bobs up and down by 0.5 units, once every two seconds. Use `Mathf.Sin` and `Time.time`.
4. Your friend's studio made $240,000 in revenue last year and raised no outside funding. Which Unity plan must they use, and what will it cost for two developers for a year at the prices above?
5. Put your project under Git. Which folders did you leave out, and why?
