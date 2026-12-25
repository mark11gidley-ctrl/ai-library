# Chapter 3. Advanced acting and two-character scenes


The first book taught the thought before the action, gestures and lip sync. At the next level the question changes from “what is the character doing?” to “what does the character want, what stops them, and what are they hiding?” Audiences read the answers in tiny choices: when the eyes move, how long a pause lasts, who looks away first. This chapter gives you working vocabulary from the theatre, a method for scenes with two characters, and the mechanics of eyes and thinking.

## Objective, obstacle, action

Every approach to acting that animators borrow, from Stanislavski through Ed Hooks’s *Acting for Animators*, comes down to three questions per shot:

1. **Objective.** What does the character want from the other person, right now? Phrase it as a verb aimed at someone: *to make her laugh*, *to get him to leave*, *to be forgiven*. “To be sad” is not an objective; it is a result.
2. **Obstacle.** What is in the way? The other character, a rule, their own fear or pride.
3. **Action.** What tactic do they try to get past it? Charm, threaten, plead, ignore. When a tactic fails, they change tactic, and **that change is a beat**. Beats are where the performance turns, and they are where you put your strongest poses and your clearest thought changes.

Write the beats on your exposure sheet or in the timeline as markers before you block. A ten-second dialogue shot usually has two to four beats. If you cannot find any, the shot has no change in it and will feel flat however well it moves.

## Subtext: what they are not saying

In good writing the words and the want differ. “I’m fine” can mean *leave me alone*, *ask me again*, or *I’m not ready to tell you*. Animation shows subtext the same way stage actors do: through the body contradicting the words. The hand that keeps gripping the cup, the smile that drops a frame too early when the other character looks away, the eyes that go to the door during “of course I’ll stay”. Decide the subtext before you animate, write it under the dialogue line, and choose one or two places where it leaks. More than that and it stops being hidden.

## Status

Keith Johnstone’s *Impro* (1979) describes most human exchanges as small trades in **status**: who is higher, who is lower, and who is trying to change it. Status is played physically, which makes it ideal for animation:

| High status | Low status |
| --- | --- |
| Holds still; moves when ready | Fidgets, adjusts, touches face or hair |
| Holds eye contact, breaks it calmly | Breaks eye contact quickly, looks back to check |
| Takes up space; head steady | Makes self smaller; head tilts and bobs |
| Pauses before answering | Answers fast, talks over silence |

The interesting shots are the ones where status shifts: the boss who loses control of the meeting, the shy character who finally holds a gaze. Plan where in the shot the shift happens and make it a beat.

## Laban efforts: a vocabulary for movement quality

Rudolf Laban’s movement analysis, used in dance and actor training, describes the quality of a movement with four factors: **weight** (strong or light), **time** (sudden or sustained), **space** (direct or indirect) and **flow** (bound or free). Three of them combine into eight basic efforts that make useful shorthand in notes:

| Effort | Weight | Time | Space | Example |
| --- | --- | --- | --- | --- |
| Punch | Strong | Sudden | Direct | Slamming a fist on a table |
| Press | Strong | Sustained | Direct | Pushing a heavy door |
| Slash | Strong | Sudden | Indirect | Sweeping papers off a desk |
| Wring | Strong | Sustained | Indirect | Twisting a towel; anxious hands |
| Dab | Light | Sudden | Direct | Tapping a key; a quick point |
| Glide | Light | Sustained | Direct | Smoothing a tablecloth |
| Flick | Light | Sudden | Indirect | Brushing off crumbs; a dismissive wave |
| Float | Light | Sustained | Indirect | Drifting, daydreaming |

In timing terms, sudden means few frames with strong ease into a sharp stop; sustained means even spacing over many frames. Direct means a straight path to a target; indirect means arcs and changes of direction. Giving a character a home effort (a nervous character who *dabs*, a weary one who *presses*) and breaking it at a beat is a quick way to give a performance shape.

## Phrasing gestures over speech

The most common acting note at review is “too busy”: a gesture for every word. Real speakers phrase gestures over whole ideas. A gesture has a **preparation** (the hand gets into position), a **stroke** (the meaningful part) and a **retraction** or hold, and the stroke lands on or just before the stressed word, the **operative word** of the line. Between ideas, hands settle.

Work through the line like this: underline the one or two operative words, plan one gesture phrase per idea with its stroke on the operative word, and let the rest of the line ride on holds and small head moves. Then delete one gesture. It almost always gets better.

## Two-character scenes

A scene with two characters is two performances that must listen to each other. Practical rules from feature animation:

1. **Decide who drives each beat.** At any moment one character pushes the scene and the other reacts. Give the driving character the larger moves and let the reacting character’s stillness frame them.
2. **Listening is acting.** The listener’s thoughts should be visible: a reaction that starts *before* the speaker finishes (we anticipate where a sentence is going), small nods placed on the speaker’s stresses, eyes that move between the speaker’s eyes and mouth.
3. **Reactions lead or lag on purpose.** A reaction three or four frames before the line ends reads as quick and engaged; one that lands a second after reads as shock, hurt or slow thinking.
4. **Eye lines must hit.** Check from the camera that each character is looking at the other’s eyes, not their chin or through their head. Use an eye-aim target constrained to the other character’s head so it survives changes to staging.
5. **Contact needs both sides.** A hand on a shoulder needs the shoulder to give a little and the receiver to respond. Chapter 8 covers the rigging and constraints for contact.
6. **Stage for the camera, not the room.** Cheat positions so both faces read. Animators routinely turn a character 20 degrees further toward the lens than they would really stand.

If the shot is a shot-reverse-shot sequence, animate the listener in both shots, even when they are only a shoulder at the edge of the frame. Editors cut on reactions, and an off-screen shoulder that stays frozen breaks the scene.

## Eyes and thinking

The eyes are where audiences look first, and they reveal thinking more than any other part of the body. A few measured facts help:

- **Saccades** (the quick jumps between fixation points) are fast: the larger ones take tens of milliseconds, so in animation an eye dart takes one or two frames, never an ease over six.
- **Eyes lead the head, the head leads the body.** When a character turns to look, the eyes dart first, the head follows a few frames later, and the chest follows the head. Reversing the order makes the character look pulled by a string.
- **Blinks** at rest come every few seconds, and more often under stress or during conversation. A blink often accompanies a large head turn and a change of thought. An animated blink is fast to close (about 2 frames), may hold closed for a frame, and is slower to open (3 to 5 frames). The lids also follow the eyes up and down.
- **Thinking darts.** When someone forms a thought, their eyes make small darts, often looking away from the listener, then come back when the thought is ready.

The listing below turns a list of beats into a plan for eye and lid keys. It is not meant to animate for you; it is a checklist generator that stops you from leaving a character staring for ten seconds or turning the head before the eyes.

```python
# eyes.py: plan blinks and eye darts from a list of thought changes
import random

FPS = 24
def plan_eyes(beats, length, seed=7):
    rng = random.Random(seed)
    events = []
    for frame, kind in beats:
        if kind == "look":
            events.append((frame, "eyes: dart to new target (2 frames)"))
            events.append((frame + rng.randint(2, 4), "head: start turn"))
            events.append((frame + 1, "lids: blink (close 2, hold 1, open 4)"))
        elif kind == "thought":
            events.append((frame, "lids: blink (close 2, hold 1, open 4)"))
            t = frame + 8
            for _ in range(rng.randint(2, 3)):
                events.append((t, "eyes: small dart (1-2 frames)"))
                t += rng.randint(6, 14)
        elif kind == "listen":
            t = frame
            while t < frame + 2*FPS:
                events.append((t, "eyes: micro dart between speaker's eyes"))
                t += rng.randint(10, 20)
    # Fill long gaps: at rest people blink roughly every 2 to 6 seconds.
    lid_frames = sorted(f for f, e in events if e.startswith("lids"))
    last = 0
    for f in lid_frames + [length]:
        while f - last > 5*FPS:
            last += rng.randint(3*FPS, 5*FPS)
            events.append((last, "lids: idle blink (close 2, open 3)"))
        last = f
    return sorted(events)

beats = [(12, "look"), (40, "listen"), (110, "thought"), (150, "look")]
for f, e in plan_eyes(beats, 300):
    print(f"{f:4d}  {e}")
```

Output (run):

```text
  12  eyes: dart to new target (2 frames)
  13  lids: blink (close 2, hold 1, open 4)
  15  head: start turn
  40  eyes: micro dart between speaker's eyes
  52  eyes: micro dart between speaker's eyes
  68  eyes: micro dart between speaker's eyes
 110  lids: blink (close 2, hold 1, open 4)
 118  eyes: small dart (1-2 frames)
 125  eyes: small dart (1-2 frames)
 150  eyes: dart to new target (2 frames)
 151  lids: blink (close 2, hold 1, open 4)
 152  head: start turn
 246  lids: idle blink (close 2, open 3)
```

Notice the gap between frames 152 and 246: almost four seconds with no event, filled by one idle blink. Whether that is right depends on the scene. A character listening calmly can hold that long; one who is anxious should blink and dart more. Change the rules in the planner to match the character, and treat its output as markers, not keys.

## Working from a voice recording

1. **Listen until you can mouth it.** Dozens of times, with eyes closed. Note breaths, hesitations and where the voice actor smiled or tightened.
2. **Mark the waveform.** Place markers on the beats, the operative words and the breaths.
3. **Film reference of yourself.** Do ten takes, then do ten more that are deliberately different. The first idea is usually the obvious one. Pick moments from several takes.
4. **Thumbnail the key poses** for each beat before touching the rig.
5. **Block acting first, lip sync last.** The body and eyes carry the performance; mouth shapes go on top once the acting is approved.

## Exercises

1. **Beats.** Take the line “I said I’d be there, didn’t I?” Write two different objectives for it, the beat changes for each, and the operative word for each.
2. **Status swap.** Plan a ten-second, two-character shot in which status flips. List the frame of the flip and three physical changes that show it, one from each character and one in the staging.
3. **Anxious planner.** Change `plan_eyes` so that a character marked as anxious blinks every 1.5 to 3 seconds and adds a thinking dart before each look. Print the new plan for the same beats.
