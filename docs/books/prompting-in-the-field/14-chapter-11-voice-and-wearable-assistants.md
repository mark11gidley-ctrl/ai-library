# Chapter 11: Voice and wearable assistants


When an assistant moves from a screen to a voice, a watch or a pair of glasses, almost every habit of text prompting breaks. There is no markdown, no scrolling back, no list the user can scan. The user may be walking, cooking or driving. Input arrives through speech recognition, with its own errors. Output competes with the real world for attention. And a camera or microphone that is always near the user raises questions about the people around them. This chapter covers prompting for speech in and speech out, timing, small displays, situational context, and privacy for wearables.

## 11.1 What is different about voice and wearables

- **Time is the interface.** Conversation is fast; people notice delays of a fraction of a second (Chapter 2 and [Stivers et al., 2009](https://www.pnas.org/doi/10.1073/pnas.0903616106)).
- **Memory is the user's, not the screen's.** A listener holds a few items at most; a spoken list of eight options is unusable.
- **Attention is shared.** The user is doing something else. Output must be short, interruptible and safe to receive while moving.
- **Input is noisy.** Speech recognition mishears names, numbers and rare words, and decides on its own when the user has finished speaking.
- **The device sees and hears others.** Cameras and microphones capture bystanders who have not agreed to anything.

## 11.2 Prompting for speech out

The system prompt for a voice assistant needs explicit rules that text assistants never need:

```text
You are speaking aloud. The user cannot see your words.
- Answer in one or two short sentences. Put the answer first.
- No lists, headings, bold, links, emoji or code. Say things as a person would.
- Offer at most two choices at a time. If there are more, say how many and
  offer the top two.
- Spell out what would be ambiguous when heard: "the 3:15 train", "fifteen
  minutes", "Oak Street".
- If you need more information, ask one question and stop.
- End when you have answered. Offer more only if the user is likely to want it:
  "Want the rest of the route?"
```

Then enforce the rules in code, because models drift back to text habits, especially when retrieved content is formatted text. The listing below shapes a response for speech and for a small display.

## 11.3 Speech in: mishearing, endpointing and barge-in

- **Expect recognition errors.** Give the model the recognition transcript and, where available, alternative hypotheses, plus the context that makes a correction likely: the user's contacts, recent places, the product catalogue. Ask it to confirm high-stakes items it may have misheard ("Calling Dana Okafor, right?") and not low-stakes ones.
- **Endpointing.** The system must decide when the user has finished. Too eager and it interrupts; too patient and every reply feels slow. Tune it per task: short commands can end quickly; dictation needs patience.
- **Barge-in.** Users interrupt. When they do, stop speaking at once, keep track of what was actually heard before the interruption, and treat the interruption as the new turn. The conversation history should record what the user heard, not the full text the model generated.

## 11.4 Small displays and glanceable text

Watches and head-worn displays show a few short lines at a time. Text written for a phone screen does not fit, and text that requires reading while walking is a safety problem. Rules for glanceable text:

- One idea per screen; the most important words first.
- A fixed character budget per line and a maximum number of lines per screen, set by the hardware and its typography.
- At most one or two screens per response, with the full detail available on the phone.
- Numbers and directions beat prose: "Left in 200 m, Oak St" rather than a sentence.

The listing takes a model's reply written in text habits and shapes it both for speech, with an estimate of speaking time, and for a display of three lines of 24 characters.

```python
import re, textwrap

reply = ("**Turn left** in 200 m onto Oak St. Then walk 1.5 km, about 18 min. "
         "- The cafe you saved is on your right.\n- The pharmacy closes at 6 pm.")
WORDS_PER_MINUTE = 150            # a typical conversational speaking rate (assumption)
LINE_CHARS, LINES_PER_SCREEN = 24, 3
SPOKEN_UNITS = {r"(\d) m\b": r"\1 metres", r"(\d) km\b": r"\1 kilometres",
                r"(\d) min\b": r"\1 minutes", r"\bSt\.": "Street.", r"(\d) pm\b\.?": r"\1 p.m."}

def strip_text_habits(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)              # bold
    text = re.sub(r"(?:^|(?<=\s))[-*]\s+", "", text)            # list bullets
    return " ".join(text.split())

def for_speech(text, moving):
    text = strip_text_habits(text)
    for pattern, spoken in SPOKEN_UNITS.items():
        text = re.sub(pattern, spoken, text)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    if moving and len(sentences) > 2:                          # keep it short on the move
        sentences = sentences[:2] + ["Want the rest?"]
    spoken = " ".join(sentences)
    seconds = len(spoken.split()) / WORDS_PER_MINUTE * 60
    return spoken, seconds

def for_display(text):
    text = strip_text_habits(text).replace(" onto ", ", ")
    lines = textwrap.wrap(text, LINE_CHARS)
    return [lines[i:i + LINES_PER_SCREEN] for i in range(0, len(lines), LINES_PER_SCREEN)]

for moving in (False, True):
    spoken, secs = for_speech(reply, moving)
    print(f"Speech ({'walking' if moving else 'standing'}, about {secs:.0f} s): {spoken}")
screens = for_display(reply)
print(f"Display: {len(screens)} screens; while walking show screen 1 only, rest on the phone")
for n, screen in enumerate(screens, 1):
    print(f"  screen {n}: " + " | ".join(f"{line:<{LINE_CHARS}}" for line in screen))
```

Output:

```text
Speech (standing, about 12 s): Turn left in 200 metres onto Oak Street. Then walk 1.5 kilometres, about 18 minutes. The cafe you saved is on your right. The pharmacy closes at 6 p.m.
Speech (walking, about 7 s): Turn left in 200 metres onto Oak Street. Then walk 1.5 kilometres, about 18 minutes. Want the rest?
Display: 2 screens; while walking show screen 1 only, rest on the phone
  screen 1: Turn left in 200 m, Oak  | St. Then walk 1.5 km,    | about 18 min. The cafe  
  screen 2: you saved is on your     | right. The pharmacy      | closes at 6 pm.         
```

The raw reply would have been read aloud with "asterisk asterisk" or silently mangled, and "200 m" might be spoken as "200 em". Shaped for speech, it takes about 12 seconds standing; while walking, the user hears the next instruction and an offer of the rest in about 7. On the display the same content fills two screens, and the wrap splits sentences across lines and screens, which is hard to read at a glance. While walking, the device shows only the first screen and sends the rest to the phone; a better layout gives each instruction its own screen, which Exercise 11.1 explores. In a real product, the shaping is also applied to the prompt (Section 11.2), so that the model writes for the medium in the first place and the code catches what slips through.

## 11.5 Situational context

Wearables know things a chat app does not: location, motion, time, what the camera sees, what the microphone hears. Context makes assistants far more useful ("Is this the right platform?" needs to know where the user is standing), but use it with care:

- **Pass only the context the request needs**, as structured fields ("walking; near platform 4; 3:07 pm"), not raw sensor streams.
- **Adapt to activity.** Walking: shorter, defer non-urgent detail. Driving: the strictest rules the platform and the law require, and nothing that needs the eyes.
- **Do not guess intent from sensors alone.** Ask before acting on an inference.

## 11.6 Privacy and the people nearby

A camera on a person's face captures everyone in front of them. Design for bystanders as well as users:

- Make capture visible (a light or sound when recording or analysing), and make it hard to disable.
- Process on the device where possible; send to the cloud only what the request needs; keep nothing by default.
- Do not identify people by face, or infer sensitive traits about people in view, unless there is a clear lawful basis and the product has been designed and reviewed for it.
- Be cautious with the wake word: false activations record conversations nobody meant to share. Measure the false activation rate in real environments.
- Tell users plainly what is captured, where it goes and how long it is kept.

## Worked example: navigation on smart glasses

A team builds walking navigation for glasses with a small monochrome display and a speaker.

- **Medium split.** The display shows the next manoeuvre and distance; speech gives the instruction when the manoeuvre is close and answers questions. Nothing else appears on the display while the user is crossing a road, detected from the map and motion.
- **Prompt.** The voice rules of Section 11.2, plus: "Directions come from the routing tool. Never estimate distances or turns yourself."
- **Shaping.** The listing's functions, with the character budget taken from the display's real typography, run on every response.
- **Speech in.** Place names are matched against nearby points of interest before the model sees them, so "the cafe I saved" resolves to a real saved place.
- **Privacy.** The camera is used only when the user asks a question about what they see, with a visible indicator, and images are not stored.
- **Test.** Scripted walks in a test city check that every instruction fits the display, that speech stays under ten seconds while moving, and that no instruction comes from the model rather than the routing tool.

The details are illustrative. The general lesson: in voice and wearables, the medium is a hard constraint on content, and much of the work is shaping, timing and restraint.

## Exercises

**11.1** Change `for_display` so that each sentence starts on a new screen and the display is 2 lines of 32 characters. How many screens does the reply need? Which layout do you prefer for walking, and why?

**11.2** Rewrite this text answer for speech, following Section 11.2: "Here are your options: 1) the 3:15 express (platform 4, 22 min), 2) the 3:22 local (platform 2, 41 min), 3) the 3:40 express (platform 4, 22 min)."

**11.3** A user asks their glasses, "Who is that person?" Write the assistant's spoken reply and describe the product rule behind it.
