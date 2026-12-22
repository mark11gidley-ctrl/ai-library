# Chapter 7: The Input System


Players use keyboards, mice, gamepads, touchscreens and XR controllers, and they expect to rebind controls. Unity's **Input System** package handles all of these through one abstraction, the **action**: your code asks "how much is the player moving?", not "is the W key down?". This chapter sets up Ember Run's controls and covers reading input, gamepad support and rebinding.

## 7.1 Two input systems

Unity has two input systems, and tutorials use both.

- The **Input Manager** is the original system: `Input.GetKey(KeyCode.Space)`, `Input.GetAxis("Horizontal")`. It is simple but handles new devices and rebinding poorly.
- The **Input System** package (namespace `UnityEngine.InputSystem`) is the current system. In Unity 6.7 the package's version number matches the editor, 6.7.0 ([Unity, 2026h](https://docs.unity3d.com/Packages/com.unity.inputsystem@6.7/manual/quick-start-guide.html)).

New Unity 6 projects are set up for the Input System. **Edit > Project Settings > Player > Active Input Handling** chooses which system runs: *Input System Package (New)*, *Input Manager (Old)*, or *Both*. Use the new system for new work. If you paste an old tutorial's `Input.GetAxis` into a project set to the new system only, it throws an `InvalidOperationException` at run time.

## 7.2 Actions, bindings and maps

Three ideas carry the whole system:

- An **action** is something the player does: *Move*, *Look*, *Jump*, *Pause*. Actions have a type: **Value** actions report a continuous value such as a `Vector2` for a stick; **Button** actions report presses.
- A **binding** connects an action to a control: *Move* to the left stick, and also to W, A, S and D through a **composite** that turns four keys into a `Vector2`.
- An **action map** is a named group of actions that you enable together: a *Player* map for gameplay and a *UI* map for menus.

All of this lives in an **Input Actions asset**. Unity 6 projects use a **project-wide** actions asset, created from **Edit > Project Settings > Input System Package > Input Actions**, with the button **Create and assign a default project-wide Action Asset**. The default asset contains a *Player* map (Move, Look, Jump, Attack and others) and a *UI* map (Navigate, Submit, Cancel and others), already bound to keyboard, mouse, gamepad, touch and XR. It is enabled automatically when you enter Play mode.

For Ember Run, open the asset and add two Button actions to the *Player* map:

| Action | Keyboard binding | Gamepad binding |
| --- | --- | --- |
| **Dash** | Left Shift | Button East |
| **Pause** | Escape | Start |

Keep the existing *Move*. The Ember Run player moves on the ground and dashes; it does not jump.

Bindings can also carry **interactions**, which change when an action fires (*Hold* fires after a button is held for a time; *Tap* fires only for a short press), and **processors**, which transform values (*Normalize*, *Invert*, *Scale*, *Stick Deadzone*).

## 7.3 Reading actions in code

The most direct way to read an action is to find it in the project-wide asset and poll it:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EmberRun
{
    public class PlayerInputReader : MonoBehaviour
    {
        private InputAction move;
        private InputAction dash;
        private InputAction pause;

        public Vector2 Move { get; private set; }
        public event Action DashPressed;
        public event Action PausePressed;

        private void Awake()
        {
            move  = InputSystem.actions.FindAction("Player/Move",  throwIfNotFound: true);
            dash  = InputSystem.actions.FindAction("Player/Dash",  throwIfNotFound: true);
            pause = InputSystem.actions.FindAction("Player/Pause", throwIfNotFound: true);
        }

        private void Update()
        {
            Move = move.ReadValue<Vector2>();                 // (0,0) when nothing is pressed
            if (dash.WasPressedThisFrame())  DashPressed?.Invoke();
            if (pause.WasPressedThisFrame()) PausePressed?.Invoke();
        }
    }
}
```

Polling methods on `InputAction`:

| Method | Returns |
| --- | --- |
| `ReadValue<T>()` | The current value, such as a `Vector2` for *Move* or a `float` for a trigger |
| `IsPressed()` | Whether a button is held down now |
| `WasPressedThisFrame()` | Whether it went down during this frame |
| `WasReleasedThisFrame()` | Whether it came up during this frame |

`throwIfNotFound: true` turns a typo in an action name into an immediate, clear error rather than a `null` that surfaces later. Use the `"Map/Action"` form when two maps have actions with the same name.

This reader is a separate component on purpose. The movement code in Chapter 8 depends on `Move` and `DashPressed`, not on the Input System, so you could drive the player from a replay or an AI by swapping the reader. The events are plain C# events, so `?.Invoke` is correct here.

## 7.4 Callbacks instead of polling

Actions also raise events. `started` fires when a control begins to move, `performed` when the action triggers, and `canceled` when it stops.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

public class PauseListener : MonoBehaviour
{
    [SerializeField] private InputActionReference pauseAction;   // drag the action in from the asset

    private void OnEnable()  => pauseAction.action.performed += OnPause;
    private void OnDisable() => pauseAction.action.performed -= OnPause;

    private void OnPause(InputAction.CallbackContext context)
    {
        Debug.Log($"Pause pressed on {context.control.device.displayName}");
    }
}
```

An `InputActionReference` field lets you pick an action from the asset in the Inspector instead of typing its name. Callbacks suit actions that happen occasionally, like pausing; polling in `Update` suits continuous values like movement. Both are fine; pick one style per project and stick to it.

## 7.5 The PlayerInput component

The **Player Input** component is a no-code way to connect actions to scripts. Add it to the player, assign the actions asset, and choose a **Behavior**: *Send Messages* calls methods named after the actions, such as `OnMove(InputValue value)`, on the same GameObject; *Invoke Unity Events* exposes a UnityEvent per action in the Inspector. Player Input also manages control schemes and is the basis of local multiplayer, where a **Player Input Manager** creates a player each time a new gamepad presses a button.

For a single-player game, the code-first reader above is more explicit and easier to debug. Reach for Player Input when you need local multiplayer or automatic control-scheme switching.

## 7.6 Devices directly

For debug keys and quick prototypes you can read devices directly:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

public class DebugKeys : MonoBehaviour
{
    private void Update()
    {
        if (Keyboard.current != null && Keyboard.current.f1Key.wasPressedThisFrame)
            Debug.Log("Toggle debug overlay");

        if (Gamepad.current != null && Gamepad.current.leftShoulder.isPressed)
            Debug.Log("Left shoulder held");
    }
}
```

`Keyboard.current` and `Gamepad.current` are `null` when no such device is connected, so always check. Do not ship gameplay controls written this way: they cannot be rebound and ignore other devices.

## 7.7 Sticks, deadzones and feel

Analogue sticks never rest at exactly zero, and they report values in a circle, not a square. The Input System's *Stick Deadzone* processor handles both, but it helps to know what it does, because input feel is one of the most noticeable qualities of a game.

There are two ways to apply a deadzone. An **axial** deadzone zeroes each axis separately, which makes diagonal movement snap towards the axes. A **radial** deadzone looks at the stick's distance from centre and rescales it so movement starts smoothly just outside the deadzone:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Numerics;

public static class StickFilter
{
    public static Vector2 Axial(Vector2 v, float dead) =>
        new Vector2(Math.Abs(v.X) < dead ? 0 : v.X, Math.Abs(v.Y) < dead ? 0 : v.Y);

    public static Vector2 Radial(Vector2 v, float dead, float max = 0.95f)
    {
        float m = v.Length();
        if (m < dead) return Vector2.Zero;
        float scaled = Math.Clamp((m - dead) / (max - dead), 0f, 1f);
        return v / m * scaled;     // keep the direction, remap the length to 0..1
    }
}

class Program
{
    static string F(Vector2 v) => $"({v.X:0.00}, {v.Y:0.00})";

    static void Main()
    {
        var nearlyUp = new Vector2(0.15f, 0.70f);   // pushing up, a little to the right
        Console.WriteLine($"axial : {F(StickFilter.Axial(nearlyUp, 0.2f))}");
        Console.WriteLine($"radial: {F(StickFilter.Radial(nearlyUp, 0.2f))}");

        var resting = new Vector2(0.08f, -0.05f);   // a worn stick at rest
        Console.WriteLine($"rest  : {F(StickFilter.Radial(resting, 0.2f))}");

        var full = new Vector2(0.70f, 0.70f);       // full diagonal
        Console.WriteLine($"full  : {StickFilter.Radial(full, 0.2f).Length():0.00}");
    }
}
// Expected output:
// axial : (0.00, 0.70)
// radial: (0.14, 0.67)
// rest  : (0.00, 0.00)
// full  : 1.00
```

The axial filter throws away the sideways component entirely, so a player gently steering up and to the right goes straight up. The radial filter keeps the direction. Note also that a full diagonal on a real stick has a length of about 0.99, not 1.41, while W plus D on a keyboard composite gives `(1, 1)` unless the composite's mode is set to normalise it. Set the *Move* composite to **Digital Normalized** so keyboard players do not move faster diagonally.

`Math.Clamp` exists in modern .NET but not in .NET Standard 2.1. In Unity, use `Mathf.Clamp` or `Mathf.Clamp01`.

## 7.8 Rebinding and saving bindings

Players expect to change controls, and some need to for accessibility. The Input System supports interactive rebinding: you start an operation, the player presses a control, and the binding is overridden. Overrides are stored separately from the asset and can be saved as JSON.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.InputSystem;

public class RebindDash : MonoBehaviour
{
    private const string PrefsKey = "input-bindings";

    private void Start()
    {
        string saved = PlayerPrefs.GetString(PrefsKey, string.Empty);
        if (!string.IsNullOrEmpty(saved))
            InputSystem.actions.LoadBindingOverridesFromJson(saved);
    }

    public void StartRebind()
    {
        InputAction dash = InputSystem.actions.FindAction("Player/Dash", throwIfNotFound: true);
        dash.Disable();                                   // actions must be disabled while rebinding
        dash.PerformInteractiveRebinding(0)               // binding index 0: the first binding
            .WithControlsExcluding("<Mouse>/position")
            .WithCancelingThrough("<Keyboard>/escape")
            .OnComplete(operation =>
            {
                operation.Dispose();
                dash.Enable();
                PlayerPrefs.SetString(PrefsKey, InputSystem.actions.SaveBindingOverridesAsJson());
                PlayerPrefs.Save();
            })
            .OnCancel(operation =>
            {
                operation.Dispose();
                dash.Enable();
            })
            .Start();
    }
}
```

The rebinding operation allocates native memory, so it must be disposed when it ends, whether completed or cancelled. Binding index 0 rebinds the first binding of the action; for an action with both keyboard and gamepad bindings, find the right index by control scheme or binding group. The Input System package includes a **Rebinding UI** sample, installable from the Package Manager, which handles these details and is a good starting point for a real settings screen.

## 7.9 Exercises

1. Add a *Look* readout to `PlayerInputReader` and log the mouse delta and the right stick. What units does each report?
2. Change the radial deadzone to also apply a response curve, raising the remapped length to the power 2 so small movements are finer. Print the result for stick lengths 0.3, 0.6 and 0.9.
3. Make the *Dash* action use a *Hold* interaction of 0.3 seconds as an alternative "charged dash". How do you tell a tap from a hold in code?
4. Switch from the *Player* map to the *UI* map when the pause menu opens, and back when it closes. Which API calls do this?
5. Why does `RebindDash` disable the action before rebinding? What might happen if it did not?
