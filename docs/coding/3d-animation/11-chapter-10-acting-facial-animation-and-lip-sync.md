# Chapter 10. Acting, facial animation and lip sync


Animation acting is thinking made visible: the audience should see a character have a thought, feel something about it, and decide what to do, before and during every action. Mechanics make a character move correctly; acting makes the audience care. This chapter covers how to plan a performance, the eyes and face, and the craft of lip sync.

## The thought before the action

The most useful rule in animation acting comes from stage and screen acting teachers such as Ed Hooks, whose *Acting for Animators* is a standard text: **thinking leads to emotion, and emotion leads to action**. In practice:

1. **The eyes move first.** A character notices something with the eyes, then the head turns, then the body follows. Reverse the order and the character looks like a robot.
2. **The beat before the move.** A short pause, a change of expression, a breath: these show the decision being made.
3. **Every action has an objective.** Before animating, write down what the character wants in this shot and what stands in the way. An action with no objective reads as generic.

## Planning a performance

1. **Listen to the dialogue many times** (if there is any). Mark the stressed words, the pauses and the changes of thought.
2. **Find the subtext.** What does the character mean, as opposed to what they say? “I’m fine” can mean a dozen things.
3. **Choose specific, not general.** “Angry” is general. “Trying to stay polite while their boss takes credit for their work” is specific and gives you choices.
4. **Shoot acting reference** of yourself performing the line several ways. Pick the most interesting take, not the first one.
5. **Thumbnail the key poses**, with one pose per thought, not per word. A common beginner fault is a new gesture on every word, which looks busy and fake.

## Gestures and the body

- **Gesture on the thought, not the word.** A gesture usually starts slightly before the stressed word it supports and lands on it.
- **Fewer, clearer gestures.** Hold poses and let the face carry the performance between them.
- **Avoid twinning** in gestures: both hands doing the same thing at the same time looks mechanical.
- **Status and energy.** High-status characters move less and take up more space; nervous characters fidget and make themselves small.

## The eyes

The eyes are where the audience looks, and the most common reason animation feels dead.

| Element | Guideline |
| --- | --- |
| **Eye darts** | Real eyes jump between points (saccades) rather than drifting. Animate quick moves of 1 to 3 frames between holds, with tiny darts while a character thinks or looks at another face. |
| **Blinks** | People blink roughly 15 to 20 times a minute, and a blink takes about a tenth to a third of a second, so 3 to 6 frames at 24 fps (close fast, open a little slower). Use blinks deliberately: on a change of thought, at the start of a head turn, or to punctuate a line. |
| **Head turns** | A blink often accompanies a large head turn, and the eyes usually lead the head. |
| **Lids** | The upper lid follows the eyeball when the eye looks up and down. Lids at the top edge of the iris read as alert; lower lids read as tired, bored or sly. |
| **Focus** | Both eyes must converge on what the character looks at. Divergent eyes (“wall-eyed”) are a common error when eyes are animated separately or when the look-at target is too far away. |

## Expressions

Build expressions from parts. The brows show most emotion; the mouth corners show the rest; the lids and cheeks tie them together. Keep asymmetry: a slightly raised brow on one side reads as thought or doubt, while a perfectly symmetrical face looks like a mask. When changing between expressions, go through a breakdown expression rather than blending straight across, the way a real face passes through intermediate states.

## Lip sync

Lip sync matches mouth shapes to dialogue. The workflow:

1. **Break down the audio.** Mark where each sound happens in the timeline. In Blender, add the audio file in the Video Sequencer (or as a scene speaker), turn on audio scrubbing, and enable the waveform display in the Timeline or Sequencer.
2. **Animate the jaw first.** The jaw opens on vowels and closes on consonants. Get the rhythm of open and closed right before any mouth shapes.
3. **Add mouth shapes (visemes)** on top: the shapes the lips make for groups of sounds.
4. **Add the tongue and teeth**, then refine with the cheeks, nostrils and lip corners.
5. **Polish with the face.** Brows, eyes and head movement on the stressed words do as much for believable speech as the mouth does.

A **phoneme** is a unit of sound; a **viseme** is a visible mouth shape. Many sounds share a shape, so a small set of visemes covers speech. A common set for animation, close to those used in classic studio mouth charts:

| Viseme | Sounds | Shape |
| --- | --- | --- |
| Closed | M, B, P | Lips pressed together. Always close fully, or the sound will not read |
| F/V | F, V | Lower lip tucked under the upper teeth |
| Wide | EE, I (as in “see”), some E | Lips stretched, teeth close together |
| Open | AH, A (as in “father”) | Jaw open, relaxed lips |
| O | OH | Jaw open, lips rounded |
| U/W | OO, W | Lips pushed forward into a small round shape |
| L/Th | L, TH | Tongue visible behind or against the teeth |
| Rest/Other | Most remaining consonants (D, T, K, G, N, S...) | Slightly open, teeth close together; mostly shaped by the surrounding vowels |

Rules of thumb that animators share:

- **Lead the sound.** Place the mouth shape 1 to 2 frames *before* the sound in the audio. Audiences read sync as late if the shape lands exactly on the sound.
- **Do not animate every phoneme.** Fast speech has more sounds than frames. Hit the shapes that are visible (closed lips for M, B, P; F and V; strong vowels) and let the jaw carry the rest.
- **Watch your own mouth.** A mirror is the best lip sync reference there is.
- **Mumble test.** Turn the sound off. If the mouth still looks like speech with the right rhythm, the sync is good.

## Automatic lip sync

Tools can produce a first pass from the audio. Rhubarb Lip Sync is an open-source command-line tool that analyses a recording and outputs timed mouth shapes from a small set modelled on classic cartoon mouths; community add-ons bring its output into Blender. Game studios often use audio-driven or text-driven facial animation systems for large amounts of dialogue, and face capture (chapter 12) for hero scenes. In every case the output is a starting point that an animator polishes, especially the closed-lip shapes and the accents.

## Exercises

1. **Thought shot.** Animate a character sitting at a table who notices their phone buzz, decides not to answer, then changes their mind. No dialogue. Show three distinct thoughts.
2. **Viseme breakdown.** Write the visemes for the sentence “Maybe we should leave before five”, and mark which shapes you must hit.
3. **Lip sync.** Animate a 3 to 5 second line of dialogue: jaw pass, then visemes, then face polish. Do a mumble test at the end.
