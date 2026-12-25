# Chapter 6. Facial systems: FACS rigs, capture and lip sync


The first book introduced facial rigs, FACS and lip sync, and *Advanced Blender for Game Developers* (chapter 12) builds the 52 face-capture shapes for a game character. This chapter is about the systems around a face: how FACS rigs combine shapes without breaking, how captured faces become animation, how eyes are built to look alive, and how a lip-sync pass is planned with the rules animators apply by hand.

## How a FACS rig is built

A FACS-based face is built from **action units** (AUs), each one muscle movement: AU1 inner brow raiser, AU4 brow lowerer, AU6 cheek raiser, AU12 lip corner puller, AU26 jaw drop, and so on. A typical film face has 50 to 150 base shapes, split left and right where the face is asymmetric. Three layers sit on top:

1. **Base shapes**, one per AU (and side), sculpted from scans or reference of the actor or from the character designer’s model sheets.
2. **Combination shapes**. Some AUs look wrong when added together. A smile (AU12) on an open jaw (AU26) needs the corners to stretch differently than either shape alone gives. A combination shape stores the fix, and its weight is the **product** of the two base weights: w = w₁₂ · w₂₆. At half smile and half open, the fix is at a quarter; it only reaches full strength when both are full. Triple combinations use the product of three.
3. **Controls**. Animators rarely key AUs directly. On-face controls and sliders drive groups of AUs through drivers or a mapping layer, so one “smile” control may raise AU6 and AU12 together, with the AU sliders still available for fine work.

The product rule is why FACS rigs scale well: you only sculpt fixes for the pairs that need them, and the rig never double-applies a fix when only one shape is active. The cost is count. Film faces can carry hundreds of combination shapes, which is acceptable offline but not on a phone. Game faces usually stop at the 52 ARKit-style shapes plus a handful of correctives.

## From captured face to animation

Face capture has three stages, and each one is a place where quality is won or lost:

1. **Tracking.** A head-mounted camera, a phone’s depth camera or several studio cameras follow points or the whole surface of the actor’s face.
2. **Solving.** Software turns the tracking into weights for the rig’s shapes, frame by frame. Phone tracking outputs ARKit’s 52 coefficients directly; film systems solve to the character’s own FACS shapes using a calibration session in which the actor performs each AU.
3. **Retargeting and cleanup.** The actor’s face is not the character’s face. A stylised character with a huge mouth needs the jaw and lip values remapped, often with curves rather than a straight multiply. Animators then clean up: lips that do not quite close on M, B and P; eyelids that do not meet in blinks; jitter on small shapes; eye lines that miss because the actor was looking at a camera, not the other character.

A well-known rule from performance-capture productions: capture gives you the actor’s timing and the subtle movement between expressions, but animators still own the eyes, the lip contacts and anything the character’s design changes. Budget cleanup time for every second of face capture.

Unreal Engine’s MetaHuman tools and similar systems package these stages for real-time characters, solving video or depth capture onto a standard face rig. They raise the floor a great deal, but the same three problems (closures, eye lines and retargeting to a different face) still need an animator.

## Building eyes that look alive

Most “dead” eyes are a rigging problem as much as an animation one:

- **Pivot.** Each eyeball rotates around its own centre. Place the bone exactly at the centre of the sphere, or the eye will slide in its socket.
- **Lid follow.** When the eye looks up, the upper lid rises with it; when it looks down, the lid drops and the lower lid rises slightly. Drive the lids from the eye’s rotation, with an animator-facing multiplier.
- **Corneal bulge.** The cornea sticks out from the eyeball, so the lid surface rides over a bump that moves with the gaze. High-end rigs move a small bulge in the lid with the eye; it reads subconsciously as a real eye.
- **Convergence.** Both eyes aim at one target. As the target comes close, the eyes turn in. An aim target with a separate control for each eye’s offset lets animators fix the cross-eyed look that cameras often exaggerate.
- **Wetness and highlights.** Even in stylised work, a specular highlight that moves with the eye and a little shine on the lower lid line sell life. Check eye highlights in the final lighting, not just in the animation preview.

## Lip sync with the rules written down

Automatic tools (Rhubarb Lip Sync, the auto lip sync in many game engines, and audio-to-face neural systems) produce a first pass. Animators then apply a set of rules that are easy to state and easy to forget. The listing below encodes them so you can see the effect of each:

1. **Lead the sound.** The mouth reaches a shape slightly before the sound is heard, because we see the lips form the sound before it reaches us. Two frames at 24 fps is the usual starting point.
2. **Hit every closure.** M, B and P must close the lips fully, and F and V must bring the lower lip to the teeth. These are the shapes audiences notice when missed.
3. **Drop flutter.** Shapes shorter than two frames are absorbed into their neighbours, unless they are closures.
4. **Hold repeats.** Two closures in a row, as in “Bob moves”, are one held closure, not a pop open between them.
5. **Coarticulate.** Lips start rounding for an upcoming rounded vowel (OO, OH, W) during the consonants before it: in “soon”, the lips are already pushed forward on the S.
6. **Separate jaw and lips.** The jaw carries loudness and openness; the lips carry the shape. Research such as the JALI model (Pif Edwards, Chris Landreth, Eugene Fiume and Karan Singh, SIGGRAPH 2016) treats them as two independent channels, which matches how animators work: animate the jaw first, then shape the lips on top.

```python
# lipsync.py: timed phonemes to jaw and lip keys
FPS = 24
LEAD = 2           # mouth shapes start 2 frames before the sound
MIN_FRAMES = 2     # shorter shapes are absorbed, except closures

# ARPAbet phoneme -> (viseme, jaw open 0-1, lip pucker 0-1, lip closure rule)
SHAPES = {
    "M": ("MBP", 0.0, 0.0, "closed"), "B": ("MBP", 0.0, 0.0, "closed"),
    "P": ("MBP", 0.0, 0.0, "closed"),
    "F": ("FV", 0.1, 0.0, "lip_to_teeth"), "V": ("FV", 0.1, 0.0, "lip_to_teeth"),
    "AA": ("AH", 0.8, 0.0, None), "AE": ("AH", 0.6, 0.0, None),
    "AH": ("AH", 0.5, 0.0, None), "IY": ("EE", 0.2, 0.0, None),
    "EH": ("EH", 0.4, 0.0, None), "UW": ("OO", 0.2, 0.9, None),
    "OW": ("OH", 0.5, 0.7, None), "W": ("OO", 0.1, 0.9, None),
    "S": ("S", 0.1, 0.0, None), "Z": ("S", 0.1, 0.0, None),
    "N": ("N", 0.2, 0.0, None), "L": ("L", 0.3, 0.0, None),
    "D": ("N", 0.2, 0.0, None), "T": ("N", 0.2, 0.0, None),
    "SIL": ("REST", 0.0, 0.0, None),
}
ROUNDED = {"UW", "OW", "W"}

def lipsync(phonemes):
    """phonemes: list of (phoneme, start_seconds, end_seconds)."""
    keys = []
    for i, (ph, start, end) in enumerate(phonemes):
        vis, jaw, pucker, rule = SHAPES[ph]
        f0 = round(start * FPS) - LEAD
        dur = round(end * FPS) - round(start * FPS)
        if dur < MIN_FRAMES and rule is None and ph != "SIL":
            continue                       # too short to read
        # Anticipatory rounding: consonants before a rounded vowel take its pucker.
        if rule is None and ph not in ROUNDED:
            for nxt, ns, ne in phonemes[i + 1:i + 3]:
                if nxt in ROUNDED and ns - end < 0.25:
                    pucker = max(pucker, 0.6 * SHAPES[nxt][2]); break
                if SHAPES[nxt][3] == "closed" or nxt == "SIL":
                    break
        if keys and keys[-1][1] == vis:
            continue                       # same shape again: hold it, e.g. "b m"
        keys.append((max(f0, 0), vis, jaw, pucker, rule))
    return keys

# "Bob moves soon." Phoneme timings as a forced aligner would give them.
phonemes = [("SIL", 0.00, 0.20), ("B", 0.20, 0.27), ("AA", 0.27, 0.42),
            ("B", 0.42, 0.50), ("M", 0.55, 0.62), ("UW", 0.62, 0.80),
            ("V", 0.80, 0.86), ("Z", 0.86, 0.95), ("S", 1.02, 1.14),
            ("UW", 1.14, 1.30), ("N", 1.30, 1.40), ("SIL", 1.40, 1.80)]
```

Output (run):

```text
frame  viseme  jaw   pucker  rule
    0  REST    0.0    0.00
    3  MBP     0.0    0.00  closed
    4  AH      0.8    0.00
    8  MBP     0.0    0.00  closed
   13  OO      0.2    0.90
   17  FV      0.1    0.00  lip_to_teeth
   19  S       0.1    0.54
   25  OO      0.2    0.90
   29  N       0.2    0.00
   32  REST    0.0    0.00
```

Read the result as an animator would. The “b m” in “Bob moves” became one closure held from frame 8 to 13. The Z of “moves” and the S of “soon” merged into one S shape that already carries 0.54 pucker, because the lips anticipate the OO. And the first B lasts only one frame (frame 3) before the jaw opens for the AH. That closure is real but will flash past on screen; most animators would hold it for two frames and start the AH a frame later, stealing the time from the vowel, which is the kind of judgement no rule table makes for you. Exercise 2 adds that rule.

The phoneme timings would come from a **forced aligner**, a tool that takes the audio and its transcript and returns each phoneme’s start and end. Open-source aligners such as the Montreal Forced Aligner do this well for clear studio dialogue.

## Acting on top of the mouth

Lip sync is the least important part of a talking shot, which is why it is done last. Once the mouth hits its shapes, go back to the acting layer from Chapter 3: the emotion changes the whole face, including the mouth corners and the cheeks, and the strongest moments in dialogue are often between words. A sad line keeps the corners down through every viseme; an angry one keeps the upper lip and the brows tight. If the mouth shapes fight the expression, the expression wins.

## Exercises

1. **Combination weight.** A rig has a combination shape for AU12 and AU26. The smile is at 0.8 and the jaw at 0.5. What is the combination weight? What happens to it if the jaw closes?
2. **Hold closures.** Change `lipsync` so every closure is held for at least two frames, pushing the next shape later if needed. Print the new keys for the same line.
3. **Different character.** A cartoon character with a very wide mouth should open its jaw 1.5 times more on open vowels but keep closures and F/V exactly as they are. Where in the code would you add this, and why not simply multiply every jaw value?
