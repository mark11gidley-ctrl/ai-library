# Chapter 5: Input


The player experiences your game through their hands. A jump that fires a few frames late, a character that drifts when the stick is centred, or a menu that ignores a quick tap makes a game feel broken even when everything else is right. This chapter covers the two ways to read input, how to turn raw keys and buttons into game **actions**, mouse and gamepad handling, and the small timing tricks that make controls feel responsive.

## 5.1 Events and polling

There are two ways to ask about input, and games need both.

**Events** report changes: "the space bar went down", "the mouse button came up", "the window was closed". They arrive in a queue, in order, and each happens once. Use events for things that happen at a moment: jumping, firing a single shot, opening a menu, typing text.

**Polling** asks for the current state: "is the right arrow held down right now?". Use polling for things that last: walking while a key is held, accelerating while a trigger is pressed.

In pygame, `pygame.event.get()` gives events, and `pygame.key.get_pressed()` and `pygame.mouse.get_pressed()` give the current state. A common bug is to use polling for a one-off action: `if keys[pygame.K_SPACE]: jump()` fires a jump on every frame the key is held, not once per press. Another is the opposite: using `KEYDOWN` events for movement, so the character moves one step per press and then stops, because holding a key produces one `KEYDOWN` (plus operating-system key repeats, if enabled, which arrive at typing speed rather than game speed).

## 5.2 From keys to actions

Game code should never ask "is the W key down?". It should ask "is the player moving up?". The layer in between is an **input map**: a table from physical inputs to named **actions**. It gives you three things almost for free:

1. **Rebinding:** change the table, and every part of the game follows.
2. **Several devices:** arrow keys, WASD and a gamepad's D-pad can all map to the same action.
3. **Testability:** game logic reads actions, so tests can feed actions directly.

Unity's Input System, Godot's Input Map and most other engines provide exactly this layer. Here is a small one that tracks, for each action, whether it is held, whether it was pressed this frame and whether it was released this frame.

```python
# file: input_map.py
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

DEFAULT_BINDINGS = {
    "left": [pygame.K_LEFT, pygame.K_a],
    "right": [pygame.K_RIGHT, pygame.K_d],
    "up": [pygame.K_UP, pygame.K_w],
    "down": [pygame.K_DOWN, pygame.K_s],
    "jump": [pygame.K_SPACE],
    "pause": [pygame.K_ESCAPE, pygame.K_p],
}


class InputMap:
    def __init__(self, bindings=None):
        self.bindings = {a: list(keys) for a, keys in (bindings or DEFAULT_BINDINGS).items()}
        self.keys_down = set()
        self.pressed = set()      # actions that went down this frame
        self.released = set()     # actions that went up this frame

    def actions_for(self, key):
        return [a for a, keys in self.bindings.items() if key in keys]

    def begin_frame(self):
        self.pressed.clear()
        self.released.clear()

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key not in self.keys_down:
            self.keys_down.add(event.key)
            for action in self.actions_for(event.key):
                if not self.is_held(action, ignore=event.key):
                    self.pressed.add(action)
        elif event.type == pygame.KEYUP and event.key in self.keys_down:
            self.keys_down.discard(event.key)
            for action in self.actions_for(event.key):
                if not self.is_held(action):
                    self.released.add(action)

    def is_held(self, action, ignore=None):
        return any(k in self.keys_down and k != ignore for k in self.bindings[action])

    def axis(self, negative, positive):
        return float(self.is_held(positive)) - float(self.is_held(negative))

    def rebind(self, action, keys):
        self.bindings[action] = list(keys)
```

Notice that the map is driven by events but answers polling questions (`is_held`) as well as event questions (`pressed`, `released`). It also handles a subtle case: if both the left arrow and A are held and one is released, "left" is still held and no release is reported.

Because the map only reads event objects, you can test it by creating events yourself, with no keyboard and no window:

```python
import pygame

from input_map import InputMap


def key(kind, k):
    return pygame.event.Event(kind, key=k)


inp = InputMap()
frames = [
    [key(pygame.KEYDOWN, pygame.K_d)],                                  # frame 0: press D
    [],                                                                 # frame 1: hold
    [key(pygame.KEYDOWN, pygame.K_RIGHT)],                              # frame 2: also press Right
    [key(pygame.KEYUP, pygame.K_d)],                                    # frame 3: let go of D
    [key(pygame.KEYUP, pygame.K_RIGHT), key(pygame.KEYDOWN, pygame.K_SPACE)],
]
for n, events in enumerate(frames):
    inp.begin_frame()
    for e in events:
        inp.handle(e)
    print(f"frame {n}: right held={inp.is_held('right')!s:5} "
          f"pressed={sorted(inp.pressed)} released={sorted(inp.released)}")

inp.rebind("jump", [pygame.K_j])
print("jump is now bound to:", [pygame.key.name(k) for k in inp.bindings["jump"]])
```

Output:

```text
frame 0: right held=True  pressed=['right'] released=[]
frame 1: right held=True  pressed=[] released=[]
frame 2: right held=True  pressed=[] released=[]
frame 3: right held=True  pressed=[] released=[]
frame 4: right held=False pressed=['jump'] released=['right']
jump is now bound to: ['j']
```

> **Note.** `pygame.key.name` returns the label of a key on a US keyboard layout. For key bindings that should follow the *position* of a key whatever the layout, such as WASD on a French AZERTY keyboard, check the event's `scancode` attribute instead of `key`. Many games use scancodes for movement and key names for text shown to the player.

## 5.3 Movement from input: fixing the diagonal

Section 3.4 warned that adding a right input to a down input gives a vector of length √2. The fix belongs in the input layer: build the direction, then normalise it if its length is over 1.

```python
import math


def move_direction(left, right, up, down):
    x = float(right) - float(left)
    y = float(down) - float(up)          # screen y grows downwards
    length = math.hypot(x, y)
    if length > 1:
        x, y = x / length, y / length
    return x, y


for held in [dict(right=True), dict(right=True, down=True), dict(left=True, right=True)]:
    args = {k: held.get(k, False) for k in ("left", "right", "up", "down")}
    x, y = move_direction(**args)
    print(f"{sorted(held)!s:20} -> ({x:.3f}, {y:.3f}) length {math.hypot(x, y):.3f}")
```

Output:

```text
['right']            -> (1.000, 0.000) length 1.000
['down', 'right']    -> (0.707, 0.707) length 1.000
['left', 'right']    -> (0.000, 0.000) length 0.000
```

Holding left and right together cancels to zero, which is one reasonable choice. Some games instead let the most recently pressed key win, which feels better on a keyboard for fast dodging; that needs the order of presses, which an event-driven map can track.

Note the check is "longer than 1", not "always normalise". An analogue stick pushed halfway gives a vector of length 0.5, meaning walk slowly, and normalising it would throw that away.

## 5.4 The mouse

pygame reports mouse motion as `MOUSEMOTION` events, with `pos` (position in window pixels) and `rel` (movement since the last event), and clicks as `MOUSEBUTTONDOWN` and `MOUSEBUTTONUP` with a `button` number (1 left, 2 middle, 3 right). The wheel arrives as `MOUSEWHEEL` events with `x` and `y`. `pygame.mouse.get_pos()` polls the position.

Three things to remember:

- The mouse position is in **screen space**. To find what is under the cursor in a scrolling or zoomed world, convert it with the inverse camera transform from Section 4.6.
- For aiming in a first-person or twin-stick game you want relative motion, not position. In pygame, call `pygame.event.set_grab(True)` and `pygame.mouse.set_visible(False)` and read each event's `rel`; pygame-ce also offers `pygame.mouse.set_relative_mode(True)`, which does the same job through SDL's relative mouse mode.
- Mouse aim should **not** be multiplied by `dt`. The player moved the mouse a certain distance, and that distance is the input; scaling it by frame time makes aiming feel wrong at different frame rates.

## 5.5 Gamepads and dead zones

pygame's `pygame.joystick` module reads controllers. Plug-in and unplug events arrive as `JOYDEVICEADDED` and `JOYDEVICEREMOVED`; buttons as `JOYBUTTONDOWN` and `JOYBUTTONUP`; sticks and triggers as `JOYAXISMOTION`, with values from −1 to 1. pygame also has a higher-level `pygame._sdl2.controller` module using SDL's game controller database, which maps hundreds of pads to a standard layout; the *Unity and C# for Game Development* and *Godot 4 and GDScript* books use their engines' equivalents.

Analogue sticks are never perfectly centred. A stick at rest may read (0.03, −0.05), and over time a worn stick reads more. Without a **dead zone**, characters slowly drift. The naive fix, ignoring each axis below a threshold separately (an **axial** dead zone), makes diagonal movement snap to the axes. The better fix is a **radial** dead zone on the stick's length, rescaled so that output starts smoothly from zero just past the dead zone:

```python
import math


def radial_deadzone(x, y, dead=0.2, outer=0.95):
    """Map a raw stick reading to a cleaned direction with length 0..1."""
    length = math.hypot(x, y)
    if length < dead:
        return 0.0, 0.0
    scaled = min((length - dead) / (outer - dead), 1.0)   # 0 at the dead zone, 1 near the rim
    return x / length * scaled, y / length * scaled


for raw in [(0.03, -0.05), (0.25, 0.0), (0.5, 0.5), (0.0, 1.0)]:
    x, y = radial_deadzone(*raw)
    print(f"raw {raw!s:13} -> ({x:.2f}, {y:.2f})")
```

Output:

```text
raw (0.03, -0.05) -> (0.00, 0.00)
raw (0.25, 0.0)   -> (0.07, 0.00)
raw (0.5, 0.5)    -> (0.48, 0.48)
raw (0.0, 1.0)    -> (0.00, 1.00)
```

The **outer** value treats anything near the rim as full speed, because many sticks never quite report 1.0. Both thresholds belong in the options menu: players with worn controllers or motor impairments need different values.

## 5.6 Responsiveness: buffering and coyote time

Human timing is imprecise. A player who presses jump 80 milliseconds before landing feels that they pressed it on time, and a player who presses jump just after running off a ledge feels that they were still on it. Two small tricks, used in many well-loved platformers, make controls forgive both:

- **Input buffering:** remember a jump press for a short window, such as 0.1 seconds. If the player lands within that window, jump then.
- **Coyote time:** let the player jump for a short window after leaving the ground, named after the cartoon coyote who runs off cliffs and only falls when he notices.

Both are just timers, measured in game time:

```python
STEP = 1 / 60
BUFFER_TIME = 0.10
COYOTE_TIME = 0.08


def run(events, label):
    """events: per fixed step, a tuple (on_ground, jump_pressed)."""
    buffer_left = 0.0
    coyote_left = 0.0
    for step, (on_ground, pressed) in enumerate(events):
        coyote_left = COYOTE_TIME if on_ground else max(0.0, coyote_left - STEP)
        buffer_left = BUFFER_TIME if pressed else max(0.0, buffer_left - STEP)
        if buffer_left > 0 and coyote_left > 0:
            print(f"{label}: jump on step {step}")
            return
    print(f"{label}: no jump")


early = [(False, True)] + [(False, False)] * 3 + [(True, False)] * 3   # pressed 4 steps before landing
late = [(True, False)] * 3 + [(False, False)] * 3 + [(False, True)]    # pressed 4 steps after the ledge
too_late = [(True, False)] * 3 + [(False, False)] * 8 + [(False, True)]

run(early, "pressed early  ")
run(late, "pressed late   ")
run(too_late, "pressed too late")
```

Output:

```text
pressed early  : jump on step 4
pressed late   : jump on step 6
pressed too late: no jump
```

Clear both timers once a jump happens, so one press cannot produce two jumps. Steve Swink's book *Game Feel* is the classic study of why these small details matter so much.

## 5.7 Where input fits in the loop

Read input once per rendered frame, at the start of the frame, and store the result in the input map. With a fixed timestep (Chapter 2), one frame may run zero, one or several physics steps. If a "pressed this frame" flag is consumed by the first step, later steps on the same frame will not see it; if a frame runs zero steps, a press can be lost entirely. The safe pattern is to latch one-off actions (like the jump buffer above) until a fixed step consumes them, and to read held actions freely in every step.

Text entry is a separate problem from game controls. Use `TEXTINPUT` events, which deliver characters after the operating system has applied the keyboard layout, accents and input methods for languages such as Japanese and Chinese, rather than trying to build text from `KEYDOWN` events.

## 5.8 Accessibility

Good input design is good accessibility design. The essentials, from guidelines such as the *Game Accessibility Guidelines*, are: let players remap every control; avoid requiring rapid button mashing or long holds, or offer toggles instead; support more than one input device; and make timing windows, dead zones and sensitivity adjustable. An input map makes all of these straightforward, which is one more reason to build one from day one.

## Common mistakes

- **Polling for one-off actions,** so a held key jumps every frame.
- **Using events for continuous movement,** so holding a key does nothing after the first step.
- **Hard-coding keys in game logic** instead of going through an action map.
- **Not normalising diagonal input,** or normalising analogue input and losing half-pushes.
- **Axial dead zones** that snap diagonals, or no dead zone at all.
- **Multiplying mouse movement by `dt`.**
- **Losing presses with a fixed timestep** because a "pressed" flag was cleared before any step ran.

## Summary

- Events report changes; polling reports state. Use each for its own job.
- Map physical inputs to named actions; game code reads only actions.
- Normalise movement vectors longer than 1; keep analogue magnitude.
- Use radial dead zones and make them configurable.
- Input buffering and coyote time make controls forgiving.
- Latch one-off actions until a fixed step consumes them.

## Exercises

5.1 Extend `InputMap` with an `"interact"` action bound to E and to the Enter key. Write a test using synthetic events that shows pressing E and then Enter while E is still held reports `interact` as pressed only once.

5.2 Change `move_direction` so that when left and right are both held, the one pressed most recently wins. You will need to pass in the order of presses.

5.3 Apply `radial_deadzone` with `dead=0.2` to the raw reading (0.15, 0.15). Is it inside the dead zone? Would an axial dead zone of 0.2 per axis give the same answer?

5.4 In the buffering example, what is the latest step on which a press can arrive in the `late` sequence and still produce a jump? Work it out from `COYOTE_TIME` and `STEP`, then check by editing the sequence.

5.5 Write a pygame program that moves a circle with the input map and `move_direction`, at 200 pixels per second, using a variable `dt` from `clock.tick`. Add a key that cycles the movement keys between arrows-only and WASD-only by calling `rebind`.
