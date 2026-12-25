# Chapter 15. Real-time cinematics, virtual production and timecode


Game engines now render final pixels for game cinematics, television, commercials and parts of feature films, and they sit at the centre of **virtual production**, where actors perform in front of LED walls showing an engine-rendered world, or a director frames a scene through a virtual camera while performers are captured live. The second book (Chapter 15) placed virtual production in the family of previs techniques. This chapter covers what animators and technical animators need to know to work in it: how engine cinematics are structured, what changes about animation when the engine is the renderer, and how everything on a stage stays in sync, which comes down to timecode.

## Engine cinematics

| Concept | Unreal Engine | Unity | What it is |
| --- | --- | --- | --- |
| Sequence editor | Sequencer | Timeline | A multi-track timeline of animation, cameras, audio and events |
| Shots | Level sequences nested as shots and takes | Timeline assets nested with control tracks | Each shot is its own asset, so artists work in parallel |
| Recording | Take Recorder | Recorder package | Capture live performance or gameplay into editable tracks |
| Live data | Live Link | Live capture and third-party plugins | Stream capture, cameras and face data into the engine in real time |
| Rigging in engine | Control Rig | Animation Rigging package | Rigs that can be animated directly in the engine |

The animation work changes in three ways when the engine renders the final image. First, **the character is the game character** (or close to it), so rig, skeleton and LOD constraints come from the game: animators may get fewer controls than a film rig and must work within bone counts and deformation methods the engine supports. Second, **everything simulates**: cloth, hair and physics run in the engine and must give the same result on every render, so cinematics either bake simulations to caches or lock their random seeds and time steps. Third, **quality settings are per shot**: cinematics force the highest LOD on characters near the camera, raise animation update rates to every frame, and render motion blur with sub-frame samples, which means animation is evaluated between frames and must be smooth there too (a key that pops between frames 10 and 11 shows as a streak in the blur).

## Virtual production on a stage

On an LED volume, the engine renders the background from the physical camera’s tracked position, so the parallax on the wall matches the lens. On a performance capture stage, actors’ bodies and faces stream into the engine as they perform, retargeted live onto the characters, and a director or camera operator frames shots with a tracked virtual camera. Industrial Light & Magic’s StageCraft volume, used on *The Mandalorian* (2019), made LED volumes widely known; many stages and productions have used the technique since.

For animation teams the stage produces three things: **live previews** for the director, **recorded takes** (body, face, camera, props, all with the same timecode) that become the starting point for animation, and **decisions** made on the day that the animation must honour. The engineering problem underneath all three is synchronisation.

## Why everything needs the same clock

A stage has dozens of devices: the optical capture system, inertial suits, head-mounted face cameras, the camera tracking system, the film or video camera, audio recorders, the engine and the LED processors. Each has its own clock and its own latency. Two mechanisms keep them together:

- **Genlock** makes every device capture or display its frames at exactly the same instant, locked to a reference signal. Without it, a 24 fps camera and a 24 fps capture system drift apart by fractions of a frame and the recorded data never quite lines up, which shows up later as feet sliding against a filmed floor.
- **Timecode** stamps every frame from every device with the same label, so recordings can be lined up afterwards. Timecode is an address, not a clock rate: it says which frame this is, not when it was captured to the microsecond.

## Drop-frame timecode

Timecode is written HH:MM:SS:FF. At whole-number frame rates (24, 25, 30), it counts real time exactly. North American broadcast video, however, runs at 30000/1001 (about 29.97) frames per second, a legacy of colour television, and the rate called 23.976 used by many cameras is 24000/1001. If timecode counted 30 frames per labelled second at 29.97 fps, it would fall behind the real clock by 3.6 seconds an hour. **Drop-frame timecode** fixes this by skipping two frame *labels* (not frames of picture) at the start of every minute except every tenth minute. It is written with a semicolon before the frame number.

```python
# c15_timecode.py
def frames_to_df(frame):
    """Frame count -> 'HH:MM:SS;FF' drop-frame timecode (30000/1001 fps)."""
    d, m = divmod(frame, 17982)            # 17,982 frames in every ten minutes
    frame += 18 * d + (2 * ((m - 2) // 1798) if m > 1 else 0)
    ff = frame % 30; ss = frame // 30 % 60; mm = frame // 1800 % 60; hh = frame // 108000
    return f"{hh:02d}:{mm:02d}:{ss:02d};{ff:02d}"

def df_to_frames(tc):
    hh, mm, ss, ff = int(tc[0:2]), int(tc[3:5]), int(tc[6:8]), int(tc[9:11])
    minutes = 60 * hh + mm
    return (3600 * hh + 60 * mm + ss) * 30 + ff - 2 * (minutes - minutes // 10)
```

Output (run):

```text
round trip for every frame of 24 hours (2,589,410 frames): True
minutes that start on ;02 (00 and 01 skipped): 01, 02, 03, 04, 05, 06, 07, 08, 09, 11, 12, 13 ...
  frame   1799 -> 00:00:59;29
  frame   1800 -> 00:01:00;02
  frame  17981 -> 00:09:59;29
  frame  17982 -> 00:10:00;00
after one real hour: drop-frame reads 01:00:00;00, non-drop would read 00:59:56.40 (3.6 s behind the clock)
```

The conversion round-trips for every one of the 2,589,410 frames in a day. Frame 1,799 is labelled 00:00:59;29 and the next frame is 00:01:00;02: the labels ;00 and ;01 do not exist in that minute. At ten minutes no labels are skipped, and after one real hour of picture, drop-frame timecode reads exactly one hour while a non-drop count would read 3.6 seconds short.

Why should animators care? Because a take that was recorded with drop-frame timecode and read as non-drop (or the reverse), or a 23.976 camera conformed as if it were 24, produces animation that drifts against picture and audio by a little more every minute: lip sync that is perfect at the start of a long take and visibly late at the end. When data from a stage does not line up, check the frame rate and the timecode mode of every device before touching a single key.

## Practical rules for a cinematic or stage pipeline

- **Agree on one project frame rate** and write it, with the timecode mode, into every shot’s metadata (Chapter 13’s time codes per second).
- **Record everything with timecode** from one master clock, and genlock everything that can be genlocked.
- **Measure latency** of each live stream (capture to screen) and compensate in the engine so the live preview of body, face and camera agree; most streaming systems let you add a per-source delay.
- **Treat recorded takes as capture data**: run Chapter 11’s checks on them and clean them like any other capture.
- **Bake before final.** Live retargeting and live simulation are for the stage; final renders use baked, checked animation and caches.

## Exercises

1. **The other direction.** Convert 01:23:45;10 to a frame count and back, and check that 00:02:00;00 is not a valid drop-frame timecode.
2. **23.976.** A 23.976 fps camera and a capture system running at true 24 fps are started together without genlock. After how many minutes are they a whole frame apart?
3. **A 50 fps stage.** A European stage runs at 50 fps with non-drop timecode. Does it need drop-frame timecode? Explain using the frame rate.
