# Chapter 9: User interface


Every game needs UI: a heads-up display (HUD) during play, menus around it, and often labels in the world itself. Unity has two UI systems, and this chapter teaches the one to use by default, UI Toolkit, and when to use the other, uGUI. By the end, Ember Run has a HUD, a main menu and a pause menu.

## 9.1 Two UI systems

| | UI Toolkit | uGUI (Unity UI) |
| --- | --- | --- |
| Model | Retained-mode tree of visual elements, styled like the web | GameObjects with `RectTransform`s on a `Canvas` |
| Authoring | UI Builder; UXML layout files; USS style sheets | Scene view; components in the Inspector |
| Layout | Flexbox | Anchors and pivots, plus layout groups |
| Best at | Menus, HUDs, settings screens, editor tools | World-space UI, UI that mixes with 3D, existing projects |
| Text | Built in | TextMeshPro (part of the uGUI package in Unity 6) |

Unity's own guidance for 6.7 is that UI Toolkit "covers most of what you need for game UI" ([Unity, 2026a](https://discussions.unity.com/t/unity-6-7-lts-is-now-available/1743329)). Use UI Toolkit for screen-space HUDs and menus, and uGUI for health bars and labels that float in the 3D world, which is where uGUI's world-space canvases are mature and simple. Both can live in one project.

## 9.2 UI Toolkit in five pieces

1. **UXML** files describe the element tree: which labels, buttons and containers, nested how.
2. **USS** files style it with a CSS-like syntax: sizes, colours, fonts, layout.
3. **UI Builder** (**Window > UI Toolkit > UI Builder**) edits both visually. You will rarely type UXML by hand, but it helps to read it.
4. A **Panel Settings** asset says how the UI is drawn: its scale mode, sort order and theme. Set **Scale Mode** to *Scale With Screen Size* with a reference resolution such as 1920 × 1080, so the UI looks the same on every screen.
5. A **UI Document** component on a GameObject puts a UXML file on screen using a Panel Settings asset. Your scripts find elements through it.

Here is Ember Run's HUD layout, as UI Builder would save it:

```xml
<ui:UXML xmlns:ui="UnityEngine.UIElements">
    <Style src="Hud.uss" />
    <ui:VisualElement name="hud" class="hud">
        <ui:Label name="embers-label" text="0 / 12" class="hud-value" />
        <ui:Label name="timer-label" text="01:30.0" class="hud-value" />
        <ui:Label name="lives-label" text="Lives 3" class="hud-value" />
    </ui:VisualElement>
</ui:UXML>
```

And its style sheet:

```css
.hud {
    flex-direction: row;
    justify-content: space-between;
    padding: 24px 40px;
}

.hud-value {
    font-size: 40px;
    color: rgb(255, 214, 140);
    -unity-font-style: bold;
    -unity-text-outline-width: 1px;
    -unity-text-outline-color: rgb(40, 20, 0);
}

.hud-value.warning {
    color: rgb(255, 90, 60);
}
```

Elements are laid out with **flexbox**: a container arranges its children in a row or column (`flex-direction`), and properties such as `justify-content` and `flex-grow` distribute the space. If you have used CSS flexbox on the web, it works the same way. Properties that start with `-unity-` are Unity's own additions.

## 9.3 Driving the UI from code

Find elements by name with the `Q` (query) method, and keep the references. Do it in `OnEnable`, because a UI Document rebuilds its tree when it is enabled.

Keep the formatting logic in plain C# so you can test it. This helper formats the countdown and, just as importantly, only rebuilds a label's text when the displayed value actually changes. Building a new string every frame for a value that changes once a second creates needless garbage (Chapter 14):

```csharp
// Plain C# (C# 9). Compiled and run.
using System;

public static class TimeFormat
{
    // 75.38 seconds -> "01:15.3". Truncates so the clock never shows more time than is left.
    public static string Clock(float seconds)
    {
        if (seconds < 0f) seconds = 0f;
        int tenths = (int)(seconds * 10f);
        int minutes = tenths / 600;
        int secs = (tenths / 10) % 60;
        int tenth = tenths % 10;
        return $"{minutes:00}:{secs:00}.{tenth}";
    }
}

public class CachedText
{
    private int lastKey = int.MinValue;
    public string Text { get; private set; } = "";
    public int Rebuilds { get; private set; }

    // Rebuild the string only when the key (what is displayed) changes.
    public bool Update(int key, Func<string> build)
    {
        if (key == lastKey) return false;
        lastKey = key;
        Text = build();
        Rebuilds++;
        return true;
    }
}

class Program
{
    static void Main()
    {
        Console.WriteLine(TimeFormat.Clock(75.38f));
        Console.WriteLine(TimeFormat.Clock(9.99f));
        Console.WriteLine(TimeFormat.Clock(-2f));

        var label = new CachedText();
        float remaining = 3.0f;
        for (int frame = 0; frame < 180; frame++)          // three seconds at 60 fps
        {
            remaining -= 1f / 60f;
            float shown = remaining;
            label.Update((int)(shown * 10f), () => TimeFormat.Clock(shown));
        }
        Console.WriteLine($"final {label.Text}, rebuilt {label.Rebuilds} times in 180 frames");
    }
}
// Expected output:
// 01:15.3
// 00:09.9
// 00:00.0
// final 00:00.0, rebuilt 30 times in 180 frames
```

The view component that uses it:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.UIElements;

namespace EmberRun
{
    [RequireComponent(typeof(UIDocument))]
    public class HudView : MonoBehaviour
    {
        private Label embersLabel;
        private Label timerLabel;
        private Label livesLabel;
        private readonly CachedText timerText = new CachedText();

        private void OnEnable()
        {
            VisualElement root = GetComponent<UIDocument>().rootVisualElement;
            embersLabel = root.Q<Label>("embers-label");
            timerLabel  = root.Q<Label>("timer-label");
            livesLabel  = root.Q<Label>("lives-label");
        }

        public void ShowEmbers(int collected, int total) => embersLabel.text = $"{collected} / {total}";

        public void ShowLives(int lives) => livesLabel.text = $"Lives {lives}";

        public void ShowTime(float secondsLeft)
        {
            if (timerText.Update((int)(secondsLeft * 10f), () => TimeFormat.Clock(secondsLeft)))
                timerLabel.text = timerText.Text;
            timerLabel.EnableInClassList("warning", secondsLeft < 10f);
        }
    }
}
```

`EnableInClassList("warning", condition)` adds or removes a USS class, which switches the colour defined by `.hud-value.warning`. Changing classes rather than setting colours in code keeps the look in the style sheet, where an artist can change it.

The view only displays. It does not know about embers, timers or lives; a game controller (Chapter 15) calls its methods when those change. Keeping views passive like this makes UI easy to rebuild without touching game rules.

Unity 6 also supports **runtime data binding**, which connects element properties directly to fields on a data source object so labels update themselves. It removes boilerplate in large UIs. The manual's runtime binding pages cover it; the explicit approach above is easier to follow while learning.

## 9.4 Menus and buttons

A button raises `clicked`. The main menu needs three:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EmberRun
{
    [RequireComponent(typeof(UIDocument))]
    public class MainMenuView : MonoBehaviour
    {
        [SerializeField] private string gameScene = "Game";
        private Button playButton, settingsButton, quitButton;
        private VisualElement settingsPanel;

        private void OnEnable()
        {
            VisualElement root = GetComponent<UIDocument>().rootVisualElement;
            playButton     = root.Q<Button>("play-button");
            settingsButton = root.Q<Button>("settings-button");
            quitButton     = root.Q<Button>("quit-button");
            settingsPanel  = root.Q<VisualElement>("settings-panel");

            playButton.clicked     += OnPlay;
            settingsButton.clicked += OnSettings;
            quitButton.clicked     += OnQuit;

            settingsPanel.style.display = DisplayStyle.None;
            playButton.Focus();                 // so a gamepad can start navigating at once
        }

        private void OnDisable()
        {
            playButton.clicked     -= OnPlay;
            settingsButton.clicked -= OnSettings;
            quitButton.clicked     -= OnQuit;
        }

        private void OnPlay() => SceneManager.LoadScene(gameScene);

        private void OnSettings()
        {
            bool showing = settingsPanel.style.display == DisplayStyle.Flex;
            settingsPanel.style.display = showing ? DisplayStyle.None : DisplayStyle.Flex;
        }

        private void OnQuit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
```

Points to notice:

- **Show and hide with `style.display`.** `DisplayStyle.None` removes an element from layout; `DisplayStyle.Flex` brings it back. `visible = false` hides it but keeps its space.
- **Focus for gamepads.** UI Toolkit supports keyboard and gamepad navigation between focusable elements. Give something focus when a menu opens, or a controller player has nothing to navigate from.
- **Quitting.** `Application.Quit()` does nothing in the editor, and on the web it does not close the browser tab. The `#if UNITY_EDITOR` block stops Play mode instead. `UNITY_EDITOR` is one of Unity's **scripting symbols**, which let code differ between the editor and builds or between platforms (`UNITY_WEBGL`, `UNITY_ANDROID`).

## 9.5 uGUI for world-space UI

Drones show a ring when stunned. This sits in the world, so it is a uGUI **world-space canvas** on the drone prefab: add a child with a Canvas component, set **Render Mode** to *World Space*, scale it down (a canvas unit is a pixel, so a scale of 0.01 makes 100 pixels one metre), and add an **Image** set to *Filled* with a radial fill.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.UI;

namespace EmberRun
{
    public class StunRing : MonoBehaviour
    {
        [SerializeField] private Image fill;        // Image Type: Filled, Fill Method: Radial 360
        [SerializeField] private Canvas canvas;
        private Camera mainCamera;

        private void Awake() => mainCamera = Camera.main;

        public void Show(float fraction)
        {
            canvas.enabled = fraction > 0f;
            fill.fillAmount = fraction;
        }

        private void LateUpdate()
        {
            // Billboard: face the same way as the camera so the ring is always readable.
            transform.forward = mainCamera.transform.forward;
        }
    }
}
```

`Camera.main` finds the camera tagged *MainCamera*. It is cached internally in modern Unity, but caching it in `Awake` is still a good habit. Disabling the `Canvas` component, rather than the GameObject, is the cheapest way to hide a uGUI canvas, because it keeps the canvas's built geometry.

Screen-space uGUI works too: a Canvas set to *Screen Space - Overlay* with a **Canvas Scaler** set to *Scale With Screen Size*, child objects anchored to corners with `RectTransform` anchors, and an **Event System** with the **Input System UI Input Module** to receive clicks and navigation. You will meet it in older projects and many asset store packages.

## 9.6 UI that respects players

A few habits make UI usable by more people, and most cost nothing if you start with them:

- **Readable text.** Aim for HUD text at least 28 pixels high at 1080p and strong contrast against the game behind it. The outline in the HUD style sheet helps over bright backgrounds.
- **Do not rely on colour alone.** The timer turns red under ten seconds, and also has a value anyone can read. Pair colour changes with shape, text or icons.
- **Full controller and keyboard navigation.** Every menu should work without a mouse. Test it.
- **Scalable text.** A text-size setting is easy with UI Toolkit: change the root element's font size or swap a style sheet.
- **Pause where possible.** Let players pause anywhere except during cutscenes that are themselves skippable.

The Game Accessibility Guidelines ([gameaccessibilityguidelines.com](https://gameaccessibilityguidelines.com)) is a practical checklist written by developers and accessibility specialists.

## 9.7 Exercises

1. Build the HUD in UI Builder from the UXML and USS above, put it on a UI Document in the Game scene, and drive it with a test script that counts down from 90.
2. Add a "lives" display made of three lantern icons (`VisualElement`s with a background image) instead of text. Hide one per life lost.
3. Why does `HudView` query elements in `OnEnable` rather than `Awake`? What would go wrong if the UI Document were disabled and re-enabled?
4. Write the pause menu: a panel with *Resume*, *Restart* and *Main menu* buttons, shown when the *Pause* action fires. Set `Time.timeScale` to 0 while it is open. What else must you remember to restore when leaving the scene?
5. Add a text-size option (Normal, Large, Larger) to the settings panel that scales every label.
