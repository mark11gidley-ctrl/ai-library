# Chapter 10: Animation and audio


Animation and sound are where a game starts to feel alive. A character that leans into a run, a drone that whines louder as it approaches, an ember that chimes when collected: none of these change the rules, and all of them change how the game feels. This chapter covers Unity's Animator, simple animation from code, and the audio system with its mixer.

## 10.1 Animation clips and the Animator

An **Animation Clip** asset stores how properties change over time: bone rotations for a character, or any animatable property of any component, such as a light's intensity or an object's scale. Clips come from two places: imported with a 3D model from tools such as Blender or Maya, or made in Unity's **Animation** window (**Window > Animation > Animation**) by recording keyframes.

An **Animator** component plays clips on an object. It is driven by an **Animator Controller** asset, which is a state machine of exactly the kind Chapter 3 described:

- **States** each play a clip (or a blend tree, below).
- **Transitions** move between states. Each has conditions and a blend duration.
- **Parameters** (Float, Int, Bool, Trigger) are the inputs your scripts set and transitions test.

Edit it in the **Animator** window. For Ember Run's player you need three states, *Idle*, *Run* and *Dash*, and two parameters, a Float `Speed` and a Trigger `Dash`.

Transitions have two settings that confuse everyone at first:

- **Has Exit Time.** If ticked, the transition waits until the current clip reaches a given point before it can happen. Turn it off for transitions that must respond to input immediately, such as Idle to Run. Leave it on for "play this, then go back", such as Dash back to Run.
- **Transition Duration.** How long the two clips blend. Short (0.05 to 0.15 s) feels responsive; long feels smooth but sluggish.

## 10.2 Blend trees

Switching between Idle and Run at a speed threshold looks abrupt. A **blend tree** blends several clips by a parameter instead: at speed 0 it plays Idle, at 3 a walk, at 6 a run, and in between it mixes the neighbours. Right-click in the Animator, choose **Create State > From New Blend Tree**, add the clips as motions, and set their thresholds. 2D blend trees blend by two parameters, such as forward and sideways speed, for strafing characters.

## 10.3 Driving the Animator from code

Set parameters by name, or better, by a hashed ID computed once:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    public class PlayerAnimation : MonoBehaviour
    {
        private static readonly int SpeedId = Animator.StringToHash("Speed");
        private static readonly int DashId  = Animator.StringToHash("Dash");

        [SerializeField] private Animator animator;
        [SerializeField] private Rigidbody body;
        [SerializeField] private PlayerInputReader input;
        [SerializeField] private float speedDamping = 0.1f;

        private void OnEnable()  => input.DashPressed += OnDash;
        private void OnDisable() => input.DashPressed -= OnDash;

        private void Update()
        {
            Vector3 v = body.linearVelocity;
            float groundSpeed = new Vector2(v.x, v.z).magnitude;
            animator.SetFloat(SpeedId, groundSpeed, speedDamping, Time.deltaTime);   // smoothed
        }

        private void OnDash() => animator.SetTrigger(DashId);
    }
}
```

Two details:

- `SetFloat(id, value, dampTime, deltaTime)` eases the parameter towards the target, which stops the blend tree flickering when speed changes sharply.
- Animation here only **follows** the game state. It reads the Rigidbody's velocity; it does not decide how fast the player moves. Keeping animation downstream of gameplay means the game plays the same whatever the animator does. The opposite approach, **root motion**, lets animation clips move the character, which looks more natural for realistic characters but ties movement to the art. Untick **Apply Root Motion** on the Animator unless you want that.

## 10.4 Animation events and state behaviours

An **animation event** calls a method on the object at a chosen frame of a clip: play a footstep sound when a foot lands, or enable a hitbox at the moment a sword swings. Add events in the Animation window's event row; the method must exist on a component on the same GameObject as the Animator.

A **StateMachineBehaviour** is a script attached to an Animator state that receives `OnStateEnter`, `OnStateUpdate` and `OnStateExit` calls. It is useful for effects tied to states, such as spawning a dash trail when the Dash state begins.

## 10.5 Animating from code

Not everything needs a clip. Small procedural motions, such as an ember bobbing, a pickup popping or a button pulsing, are often simpler in code, and they can respond to gameplay values:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using System.Collections;
using UnityEngine;

namespace EmberRun
{
    public class EmberVisual : MonoBehaviour
    {
        [SerializeField] private float bobHeight = 0.15f;
        [SerializeField] private float bobSpeed = 2f;
        [SerializeField] private float spinSpeed = 90f;
        private Vector3 basePosition;
        private float phase;

        private void OnEnable()
        {
            basePosition = transform.localPosition;
            phase = Random.value * Mathf.PI * 2f;   // so embers do not bob in unison
        }

        private void Update()
        {
            float y = Mathf.Sin(Time.time * bobSpeed + phase) * bobHeight;
            transform.localPosition = basePosition + Vector3.up * y;
            transform.Rotate(0f, spinSpeed * Time.deltaTime, 0f, Space.World);
        }

        public IEnumerator Pop(float duration = 0.2f)
        {
            Vector3 start = transform.localScale;
            for (float t = 0f; t < duration; t += Time.deltaTime)
            {
                float k = t / duration;
                float s = 1f + Mathf.Sin(k * Mathf.PI) * 0.5f;   // swell then shrink back
                transform.localScale = start * s;
                yield return null;
            }
            transform.localScale = start;
        }
    }
}
```

For anything more elaborate, a tweening library saves time; DOTween and PrimeTween are widely used free options on the Asset Store. For cutscenes and choreographed sequences, Unity's **Timeline** package arranges animation, audio, camera cuts and custom events on tracks, like a video editor.

## 10.6 Audio basics

Unity's audio has three parts:

- An **Audio Clip** is a sound file asset (WAV, OGG, MP3, AIFF).
- An **Audio Source** component plays clips from a position in the world.
- One **Audio Listener**, usually on the main camera, hears them. A scene must have exactly one; Unity warns if there are two.

Each clip's import settings matter more than people expect:

| Setting | Short sound effects | Music and long ambience |
| --- | --- | --- |
| Load Type | Decompress On Load | Streaming |
| Compression Format | ADPCM or Vorbis | Vorbis |
| Force To Mono | Usually yes, for 3D sounds | No |

Decompress On Load uses more memory but plays instantly with no CPU cost; Streaming reads from disk as it plays, saving memory for long files.

An Audio Source's **Spatial Blend** slider runs from 2D (heard equally everywhere, for music and UI) to 3D (positioned in the world, louder when near the listener and panned left or right). 3D sources also have a **rolloff** curve and minimum and maximum distances that control how volume falls with distance.

## 10.7 Playing sounds without repetition fatigue

`audioSource.PlayOneShot(clip, volume)` plays a clip on a source without interrupting what it is already playing, which is what you want for effects. Hearing the identical sample twenty times in a row is tiring, so games vary it: pick from several recordings, never the same one twice in a row, and vary the pitch slightly. The selection logic is plain C#:

```csharp
// Plain C# (C# 9). Compiled and run.
using System;
using System.Collections.Generic;

public class NoRepeatPicker
{
    private readonly Random rng;
    private int last = -1;
    public NoRepeatPicker(int seed) { rng = new Random(seed); }

    public int Next(int count)
    {
        if (count <= 1) return 0;
        int pick = rng.Next(count - 1);     // choose among the others...
        if (pick >= last && last >= 0) pick++;   // ...by skipping over the last index
        last = pick;
        return pick;
    }
}

public static class Volume
{
    public const float MinDb = -80f;

    // A slider from 0 to 1 feels even to the ear only on a logarithmic scale.
    public static float LinearToDecibels(float linear) =>
        linear <= 0.0001f ? MinDb : 20f * (float)Math.Log10(linear);
}

class Program
{
    static void Main()
    {
        var picker = new NoRepeatPicker(seed: 3);
        var picks = new List<int>();
        bool repeated = false;
        for (int i = 0; i < 1000; i++)
        {
            int p = picker.Next(4);
            if (picks.Count > 0 && picks[picks.Count - 1] == p) repeated = true;
            picks.Add(p);
        }
        Console.WriteLine($"any immediate repeat: {repeated}");
        Console.WriteLine($"all four used: {picks.Contains(0) && picks.Contains(1) && picks.Contains(2) && picks.Contains(3)}");

        foreach (float slider in new[] { 1f, 0.5f, 0.1f, 0f })
            Console.WriteLine($"slider {slider:0.0} -> {Volume.LinearToDecibels(slider):0.0} dB");
    }
}
// Expected output:
// any immediate repeat: False
// all four used: True
// slider 1.0 -> 0.0 dB
// slider 0.5 -> -6.0 dB
// slider 0.1 -> -20.0 dB
// slider 0.0 -> -80.0 dB
```

Picking from `count - 1` options and skipping over the last index gives every other clip an equal chance, with no retry loop. The Unity component that uses it:

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;

namespace EmberRun
{
    [RequireComponent(typeof(AudioSource))]
    public class SfxPlayer : MonoBehaviour
    {
        [SerializeField] private AudioClip[] clips;
        [SerializeField, Range(0f, 1f)] private float volume = 0.8f;
        [SerializeField, Range(0f, 0.3f)] private float pitchVariation = 0.08f;

        private AudioSource source;
        private NoRepeatPicker picker;

        private void Awake()
        {
            source = GetComponent<AudioSource>();
            picker = new NoRepeatPicker(GetInstanceID());
        }

        public void Play()
        {
            if (clips.Length == 0) return;
            source.pitch = 1f + Random.Range(-pitchVariation, pitchVariation);
            source.PlayOneShot(clips[picker.Next(clips.Length)], volume);
        }
    }
}
```

Note that changing `pitch` affects every sound currently playing on that source. For overlapping sounds at different pitches, use several sources or a small pool of them.

`AudioSource.PlayClipAtPoint(clip, position)` is a shortcut that creates a temporary source at a point and destroys it afterwards. It is handy for a sound at the place an ember was collected, after the ember itself has been disabled, but it allocates a new GameObject each time, so avoid it for very frequent sounds.

## 10.8 The Audio Mixer

An **Audio Mixer** asset (**Create > Audio Mixer**) routes sources through **groups**, like channels on a mixing desk. A typical setup is a Master group with Music, SFX and UI groups under it. Set each Audio Source's **Output** to the right group. Groups can carry effects such as low-pass filters and reverb, and **snapshots** store whole mixer states you can blend between, such as a muffled "paused" snapshot.

To control a group's volume from a settings slider, expose its Volume: select the group, right-click **Volume** in the Inspector and choose **Expose**, then rename the exposed parameter (for example `MusicVolume`) in the mixer window's **Exposed Parameters** list.

```csharp
// Unity 6.7 listing. Checked against the docs; not run.
using UnityEngine;
using UnityEngine.Audio;

namespace EmberRun
{
    public class VolumeSettings : MonoBehaviour
    {
        [SerializeField] private AudioMixer mixer;

        public void SetMusic(float slider01) => mixer.SetFloat("MusicVolume", Volume.LinearToDecibels(slider01));
        public void SetSfx(float slider01)   => mixer.SetFloat("SfxVolume",   Volume.LinearToDecibels(slider01));
    }
}
```

Mixer volumes are in decibels, from -80 dB (silent) to +20 dB. Passing the slider value straight through would make most of the slider's travel inaudible and the rest jump; the conversion above makes the slider feel even. Exposed parameters cannot be set reliably in `Awake`, so apply saved volumes in `Start`.

## 10.9 Pausing animation and audio

When the game pauses with `Time.timeScale = 0`, Animators on normal update mode freeze. Set **Update Mode** to *Unscaled Time* on the Animators of pause-menu UI so they keep moving. For audio, `AudioListener.pause = true` pauses all sources, and a source with `ignoreListenerPause = true` keeps playing, which is how pause-menu sounds and music can continue.

## 10.10 Exercises

1. Build an Animator Controller for the player with Idle, Run and Dash. Use a 1D blend tree for Idle and Run. Which transitions should have exit time?
2. Add footstep sounds with an animation event on the run clip, played through `SfxPlayer`.
3. Prove that `NoRepeatPicker` is fair: count picks of each index over 100,000 calls with four clips. What proportions do you expect, and what do you get?
4. Make the drones' hum louder and higher-pitched as they speed up during a chase. Which Audio Source properties do you change, and where in the lifecycle?
5. Create a "Paused" mixer snapshot that applies a low-pass filter to the Music group, and blend to it over 0.3 seconds when the game pauses. Which method blends snapshots?
