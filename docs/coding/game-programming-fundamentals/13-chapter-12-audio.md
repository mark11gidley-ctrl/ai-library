# Chapter 12: Audio


Sound is half of how a game feels. A jump with a crisp sound feels lighter, a hit with a heavy thud feels stronger, and music sets the mood before the player has read a single word. Players rarely praise good audio, but they notice immediately when it is missing, late or repetitive. This chapter covers how digital sound works, how to play effects and music with pygame, how to organise volumes, and the techniques that make game audio feel alive: variation, positional sound and limiting.

## 12.1 How digital sound works

Sound is a vibration of air pressure. A microphone turns it into a voltage, and a computer measures that voltage many times a second; each measurement is a **sample**. Three numbers describe digital audio:

- **Sample rate:** samples per second. 44,100 Hz (CD quality) and 48,000 Hz (video and most game consoles) are standard. The highest frequency a sample rate can represent is half of it, which is why 44.1 kHz comfortably covers the roughly 20 kHz limit of human hearing.
- **Bit depth:** how precisely each sample is stored. 16-bit gives 65,536 levels and is standard for playback.
- **Channels:** 1 for mono, 2 for stereo, more for surround.

One second of 16-bit stereo at 44.1 kHz is 44,100 × 2 bytes × 2 channels = 176,400 bytes, so a three-minute song uncompressed is about 32 MB. That is why games store short effects uncompressed (fast to start, no decoding) and music compressed.

| Use | Typical format | Why |
| --- | --- | --- |
| Short sound effects | WAV (uncompressed) | instant playback, no decoding cost |
| Music, long ambience | OGG Vorbis (or MP3) | about a tenth of the size; decoded while streaming |

## 12.2 Making a sound from nothing

To show that a sound really is just a list of numbers, this program generates a short beep as a sine wave and turns it into a pygame `Sound`. It runs with no audio files at all.

```python
# file: synth.py
import array
import math

import pygame

RATE = 44100


def tone(freq, seconds, volume=0.5, fade=0.01):
    """A sine wave as 16-bit mono samples, with short fades to avoid clicks."""
    n = int(RATE * seconds)
    fade_n = int(RATE * fade)
    samples = array.array("h")
    for i in range(n):
        envelope = min(1.0, i / fade_n, (n - i) / fade_n)
        samples.append(int(volume * envelope * 32767 * math.sin(2 * math.pi * freq * i / RATE)))
    return samples


if __name__ == "__main__":
    pygame.mixer.pre_init(RATE, -16, 1)          # 44.1 kHz, signed 16-bit, mono
    pygame.init()
    beep = tone(880, 0.15)
    print("samples:", len(beep), " peak:", max(beep), " duration:", len(beep) / RATE, "s")
    sound = pygame.mixer.Sound(buffer=beep)
    print("pygame reports length:", round(sound.get_length(), 3), "s")
    channel = sound.play()
    print("playing on a channel:", channel is not None)
```

Output:

```text
samples: 6615  peak: 16383  duration: 0.15 s
pygame reports length: 0.15 s
playing on a channel: True
```

The short fade-in and fade-out (the **envelope**) matter: a sound that starts or stops abruptly at a non-zero sample makes an audible click. `pygame.mixer.pre_init` must be called before `pygame.init()` to choose the mixer's format; many games also lower the mixer's **buffer** size there to reduce latency, the delay between `play()` and hearing the sound. Too small a buffer causes crackles on slow machines; around 512 samples (about 12 milliseconds at 44.1 kHz) is a common compromise.

Procedural sound is a real technique, not just a demonstration. Tools such as sfxr and its descendants (jsfxr, Bfxr) generate retro sound effects from a few parameters, and many small games ship sounds made that way.

## 12.3 Effects and music in pygame

pygame separates the two jobs:

- `pygame.mixer.Sound` loads a whole sound into memory. Use it for effects. `sound.play()` returns the **Channel** it plays on, or `None` if every channel is busy. pygame mixes 8 channels by default; `pygame.mixer.set_num_channels(32)` raises that.
- `pygame.mixer.music` **streams** one long file from disk while it plays, so a large song never sits in memory all at once. Use it for background music: `music.load("theme.ogg")`, `music.play(loops=-1)` to loop forever, and `music.fadeout(1000)` to fade out over a second.

```python
# not run: needs music and sound files on disk
pygame.mixer.music.load("assets/music/level1.ogg")
pygame.mixer.music.set_volume(0.6)
pygame.mixer.music.play(loops=-1, fade_ms=2000)     # fade in over two seconds, loop forever

jump = pygame.mixer.Sound("assets/sfx/jump.wav")
jump.set_volume(0.8)
jump.play()
```

For crossfading between two pieces of music (exploration to combat, say), `pygame.mixer.music` is too limited, because it plays one stream at a time. Load both tracks as `Sound` objects on two dedicated channels and fade their volumes against each other, or use the audio middleware of Section 12.8.

## 12.4 Volume and decibels

Every game needs at least three volume sliders: **master**, **music** and **effects**, and often voice and ambience too. Implement them as multipliers that combine: an effect's final volume is master × effects × the sound's own volume. Store the slider values in the settings file (Chapter 13), not in code.

Human hearing is roughly **logarithmic**: halving the amplitude does not sound half as loud. Sound levels are therefore measured in **decibels** (dB), where every −6 dB roughly halves the amplitude and about −10 dB sounds roughly half as loud. A slider that maps linearly from 0 to 1 spends most of its travel sounding almost the same and then drops off suddenly at the bottom. Map the slider through decibels instead:

```python
import math


def db_to_gain(db):
    return 10 ** (db / 20)


def gain_to_db(gain):
    return 20 * math.log10(gain) if gain > 0 else float("-inf")


def slider_to_gain(position, floor_db=-40.0):
    """Map a 0..1 slider through decibels so each step sounds like a similar change."""
    if position <= 0:
        return 0.0
    return db_to_gain(floor_db * (1 - position))


for p in (1.0, 0.75, 0.5, 0.25, 0.1, 0.0):
    g = slider_to_gain(p)
    print(f"slider {p:4.2f} -> gain {g:.3f} ({gain_to_db(g):6.1f} dB)")
print(f"halving the gain is {gain_to_db(0.5):.1f} dB")
```

Output:

```text
slider 1.00 -> gain 1.000 (   0.0 dB)
slider 0.75 -> gain 0.316 ( -10.0 dB)
slider 0.50 -> gain 0.100 ( -20.0 dB)
slider 0.25 -> gain 0.032 ( -30.0 dB)
slider 0.10 -> gain 0.016 ( -36.0 dB)
slider 0.00 -> gain 0.000 (  -inf dB)
halving the gain is -6.0 dB
```

## 12.5 Variation: avoiding the machine-gun effect

Hearing exactly the same footstep or gunshot sample over and over sounds mechanical, an artefact sometimes called the **machine-gun effect**. Three cheap remedies:

1. **Several variants:** record or generate three to five versions of each common sound and pick one at random, avoiding the one played last.
2. **Random volume:** vary volume by a few decibels each time.
3. **Random pitch:** vary pitch by a few per cent. pygame's mixer cannot change pitch on playback, but you can pre-generate pitched variants when loading, and every engine's audio system (and middleware) can do it live.

## 12.6 Limiting: when twenty coins are collected at once

If a hundred enemies die in the same frame, playing a hundred explosion sounds produces a deafening, distorted roar, and uses up every channel so the player's own important sounds are cut off. Games limit sounds in several ways: a **cooldown** per sound (do not replay within, say, 50 milliseconds), a **maximum number of instances** per sound, and **priorities**, so that the player's sounds and dialogue steal channels from distant background effects rather than the other way round.

```python
class SoundLimiter:
    def __init__(self, cooldown=0.05, max_instances=3, instance_length=0.3):
        self.cooldown, self.max_instances, self.length = cooldown, max_instances, instance_length
        self.last_played = {}         # name -> game time it last started
        self.playing = {}             # name -> list of start times still sounding

    def request(self, name, now):
        starts = [t for t in self.playing.get(name, []) if now - t < self.length]
        if now - self.last_played.get(name, -1e9) < self.cooldown:
            return False
        if len(starts) >= self.max_instances:
            return False
        starts.append(now)
        self.playing[name] = starts
        self.last_played[name] = now
        return True


limiter = SoundLimiter()
requests = [0.000, 0.000, 0.010, 0.060, 0.120, 0.180, 0.240, 0.400]   # coin pickups, in seconds
played = [t for t in requests if limiter.request("coin", t)]
print(f"{len(requests)} requests, {len(played)} played at {played}")
```

Output:

```text
8 requests, 4 played at [0.0, 0.06, 0.12, 0.4]
```

Two pickups in the same frame produce one sound, and a third request 10 milliseconds later falls inside the cooldown and is dropped. Requests at 0.18 and 0.24 seconds are dropped too, because three coin sounds are still playing; by 0.4 seconds the first has finished and the next request plays. The player still hears a satisfying stream of coins, not a wall of noise.

## 12.7 Positional sound

Sound tells players where things are. In 2D, two settings carry most of the effect:

- **Panning:** a sound to the left of the camera plays louder in the left speaker. pygame's `Channel.set_volume(left, right)` takes separate left and right volumes.
- **Attenuation:** distant sounds are quieter, down to silence beyond a maximum distance. Real sound falls off with the inverse of distance, but games usually use a gentler curve that designers can tune, with a **minimum distance** inside which the sound plays at full volume.

```python
import math


def positional(source_x, source_y, listener_x, listener_y,
               min_dist=100.0, max_dist=800.0, pan_width=400.0):
    dx, dy = source_x - listener_x, source_y - listener_y
    dist = math.hypot(dx, dy)
    if dist >= max_dist:
        return 0.0, 0.0
    if dist <= min_dist:
        loudness = 1.0
    else:
        loudness = 1.0 - (dist - min_dist) / (max_dist - min_dist)   # linear falloff
    pan = max(-1.0, min(1.0, dx / pan_width))                         # -1 left .. +1 right
    angle = (pan + 1) * math.pi / 4                                   # equal-power pan law
    return loudness * math.cos(angle), loudness * math.sin(angle)


for label, (x, y) in [("on top of you", (0, 0)), ("far left", (-400, 0)),
                      ("right, mid distance", (300, 200)), ("out of range", (900, 0))]:
    left, right = positional(x, y, 0, 0)
    print(f"{label:20}: left {left:.2f}  right {right:.2f}")
```

Output:

```text
on top of you       : left 0.71  right 0.71
far left            : left 0.57  right 0.00
right, mid distance : left 0.12  right 0.62
out of range        : left 0.00  right 0.00
```

The **equal-power pan law** uses cosine and sine, rather than a straight line, so that a sound panned to the centre is not quieter than one panned to a side: the total power, left² + right², stays constant. The listener is usually the camera, or a point between the camera and the player. In 3D engines the same model extends to full 3D positions, with the Doppler effect, occlusion by walls, and reverb zones.

## 12.8 Audio in larger games

Professional games usually move audio logic out of game code into **audio middleware**, chiefly **FMOD** and **Audiokinetic Wwise**. Sound designers build events in the middleware's own tool ("footstep": choose a variant by surface type, randomise pitch, attenuate with distance, duck the music) and the game simply triggers the event by name and passes parameters such as surface material or player health. This splits work cleanly between programmers and designers and enables **adaptive music**, which changes layers or sections smoothly as the game state changes. Unity, Unreal and Godot all have integrations, and Unity and Godot have capable built-in mixers with buses and effects.

Two more ideas from that world are worth using even in small games. **Ducking** lowers the music automatically while dialogue or an important sound plays. **Buses** group sounds (music, effects, UI, voice) so that volume, effects and muting apply to a whole group at once, which is exactly the three-slider design of Section 12.4.

## Common mistakes

- **Playing sound from game logic deep inside physics,** so one collision can trigger it dozens of times. Route sound requests through one place that applies cooldowns and limits.
- **Linear volume sliders.**
- **No variation** on frequently repeated sounds.
- **Sounds that start or stop abruptly,** causing clicks. Fade the ends.
- **Loading sounds during play,** causing hitches. Load at start-up or level load.
- **Forgetting players who play muted.** Important information carried only by sound needs a visual cue too; subtitles and captions are basic accessibility features.

## Summary

- Digital audio is samples at a sample rate and bit depth; effects are usually WAV, music usually OGG.
- `pygame.mixer.Sound` plays effects from memory; `pygame.mixer.music` streams one music track.
- Combine master, music and effects volumes as multipliers, and map sliders through decibels.
- Vary repeated sounds and limit how often and how many play at once.
- Pan and attenuate by position relative to the listener; use an equal-power pan law.
- Large games use middleware such as FMOD or Wwise for events, buses, ducking and adaptive music.

## Exercises

12.1 How many bytes does one minute of 16-bit mono audio at 48 kHz take? Of 16-bit stereo at 44.1 kHz?

12.2 Using `tone`, build a two-note "coin" jingle (for example 988 Hz for 0.08 s, then 1319 Hz for 0.2 s) by joining arrays, and play it. Then make a "hurt" sound by lowering the frequency steadily during the tone.

12.3 Write `pick_variant(variants, last)` that chooses a random variant different from the last one played. Show over twenty picks that the same variant never plays twice in a row.

12.4 Change `positional` to use an inverse-distance falloff, loudness = min_dist / distance beyond `min_dist`, cut to zero beyond `max_dist`. Compare the two curves at 100, 200, 400 and 799 pixels. Which sounds more natural, and which is easier for a designer to control?

12.5 Implement ducking: write `music_volume(base, voice_playing, t_since_change, fade=0.3, duck_db=-12)` that returns the music volume, moving smoothly to base × the gain for −12 dB while a voice line plays, and back afterwards.
