# Chapter 7: State machines and game flow


A platformer character can stand, run, jump, fall, duck and slide. A game moves between a title screen, play, a pause menu and a game-over screen. A door is open, closed, opening or locked. Each of these is something that is always in exactly one of a small number of **states**, and changes state in response to **events**. The tool for this is the **finite state machine**, and it is the most useful structural idea in game programming after the loop itself.

## 7.1 The boolean trap

Here is how character code often starts:

```python
# not run: the "before" picture, shown only to explain the problem
if keys.jump and not is_jumping and not is_ducking:
    is_jumping = True
    vy = -JUMP_SPEED
if keys.down and not is_jumping:
    is_ducking = True
if is_ducking and keys.jump:
    is_sliding = True      # but is_ducking is still True... and what about is_jumping?
```

Every new ability adds a flag, and the number of flag combinations doubles each time. Most combinations are impossible (ducking in mid-air, sliding while jumping) but nothing in the code prevents them, so bugs appear exactly there. Nystrom's chapter on the State pattern opens with this same example.

A state machine replaces the flags with one variable that can only hold one value, and an explicit list of which changes are allowed.

## 7.2 Finite state machines

A **finite state machine** (FSM) has:

- a fixed set of **states**, exactly one of which is current;
- **transitions** between states, each triggered by an event or condition;
- optionally, **actions** that run when a state is entered, while it is active, or when it is left.

It is easiest to design on paper as a table. For the character:

| From | Event | To |
| --- | --- | --- |
| standing | jump pressed | jumping |
| standing | down held | ducking |
| ducking | down released | standing |
| ducking | jump pressed | sliding |
| jumping | vertical speed turns downward | falling |
| falling | landed | standing |
| sliding | slide timer ends | ducking |

Anything not in the table cannot happen. There is no way to be ducking in mid-air, because no transition leads there.

## 7.3 An enum and a `match`

The simplest implementation is an `Enum` for the states and one function that handles each event according to the current state. Python's `match` statement (Python 3.10 and later) reads like the table.

```python
from enum import Enum, auto


class S(Enum):
    STANDING = auto()
    DUCKING = auto()
    JUMPING = auto()
    FALLING = auto()
    SLIDING = auto()


def next_state(state, event):
    match state, event:
        case S.STANDING, "jump":
            return S.JUMPING
        case S.STANDING, "down":
            return S.DUCKING
        case S.DUCKING, "up":
            return S.STANDING
        case S.DUCKING, "jump":
            return S.SLIDING
        case S.JUMPING, "apex":
            return S.FALLING
        case S.FALLING, "land":
            return S.STANDING
        case S.SLIDING, "slide_done":
            return S.DUCKING
        case _:
            return state            # events that mean nothing in this state are ignored


state = S.STANDING
for event in ["down", "jump", "jump", "slide_done", "up", "jump", "down", "apex", "land"]:
    new = next_state(state, event)
    note = "" if new != state else "  (ignored)"
    print(f"{state.name:8} --{event:>10}--> {new.name}{note}")
    state = new
```

Output:

```text
STANDING --      down--> DUCKING
DUCKING  --      jump--> SLIDING
SLIDING  --      jump--> SLIDING  (ignored)
SLIDING  --slide_done--> DUCKING
DUCKING  --        up--> STANDING
STANDING --      jump--> JUMPING
JUMPING  --      down--> JUMPING  (ignored)
JUMPING  --      apex--> FALLING
FALLING  --      land--> STANDING
```

Notice the ignored events: pressing jump in the middle of a slide does nothing, and pressing down in mid-air does nothing. The machine enforces the rules instead of hoping every `if` remembered them.

## 7.4 States as objects

For a real character each state has its own behaviour as well as its own transitions: the running state applies ground friction, the jumping state applies a lower gravity while the button is held, the sliding state counts down a timer. Putting each state in its own class keeps that behaviour together. This is the **State pattern**. Each state has three hooks:

- `enter()`: runs once when the machine switches into the state (start an animation, play a sound, reset a timer).
- `update(dt)`: runs every step while the state is current, and may return the next state.
- `exit()`: runs once when leaving (stop a sound, restore a hitbox).

```python
# file: fsm.py
class State:
    name = "state"

    def enter(self, owner):
        pass

    def update(self, owner, dt):
        return None                 # stay in this state

    def exit(self, owner):
        pass


class StateMachine:
    def __init__(self, owner, initial):
        self.owner = owner
        self.current = initial
        self.current.enter(owner)

    def change(self, new_state):
        self.current.exit(self.owner)
        self.current = new_state
        self.current.enter(self.owner)

    def update(self, dt):
        nxt = self.current.update(self.owner, dt)
        if nxt is not None:
            self.change(nxt)
```

Now a door that opens over half a second when the player has the key, waits, and closes again:

```python
from fsm import State, StateMachine


class Closed(State):
    name = "closed"

    def update(self, door, dt):
        if door.player_near and door.player_has_key:
            return Opening()


class Opening(State):
    name = "opening"

    def enter(self, door):
        print("  play sound: creak")

    def update(self, door, dt):
        door.openness = min(1.0, door.openness + dt / 0.5)
        if door.openness >= 1.0:
            return Open()


class Open(State):
    name = "open"

    def enter(self, door):
        self.timer = 1.0

    def update(self, door, dt):
        self.timer -= dt
        if self.timer <= 0 and not door.player_near:
            return Closing()


class Closing(State):
    name = "closing"

    def update(self, door, dt):
        door.openness = max(0.0, door.openness - dt / 0.5)
        if door.openness <= 0.0:
            return Closed()

    def exit(self, door):
        print("  play sound: thud")


class Door:
    def __init__(self):
        self.openness = 0.0
        self.player_near = False
        self.player_has_key = True
        self.fsm = StateMachine(self, Closed())


door = Door()
dt = 0.25
for t in range(12):
    door.player_near = 1 <= t <= 5              # the player walks up, waits, walks away
    door.fsm.update(dt)
    print(f"t={t * dt:4.2f}s near={door.player_near!s:5} {door.fsm.current.name:8} "
          f"openness={door.openness:.2f}")
```

Output:

```text
t=0.00s near=False closed   openness=0.00
  play sound: creak
t=0.25s near=True  opening  openness=0.00
t=0.50s near=True  opening  openness=0.50
t=0.75s near=True  open     openness=1.00
t=1.00s near=True  open     openness=1.00
t=1.25s near=True  open     openness=1.00
t=1.50s near=False open     openness=1.00
t=1.75s near=False closing  openness=1.00
t=2.00s near=False closing  openness=0.50
  play sound: thud
t=2.25s near=False closed   openness=0.00
t=2.50s near=False closed   openness=0.00
t=2.75s near=False closed   openness=0.00
```

Every piece of door behaviour lives in one obvious place, the sound effects fire exactly once at the right moments, and a "locked" state is one more small class. Creating a new state object on every transition, as here, keeps each state's private data (like `Open.timer`) fresh. If allocation matters, keep one instance of each state and reset it in `enter`.

## 7.5 Game flow: screens as a state stack

The whole game is also a state machine: title, playing, paused, game over. But a pause menu is different from the other transitions. When you leave it, you want to return to *exactly* the game you paused, not a new one. A plain FSM forgets where it came from.

The answer is a **stack** of states, sometimes called a **pushdown automaton** or, in engines, a **scene stack**:

- **push** a state on top to enter it (open the pause menu); the state underneath is kept, frozen;
- **pop** it to return to the state underneath (close the menu);
- **switch** (pop, then push) to replace the top state (title to playing).

Usually only the top scene receives input and updates, but every scene can be drawn from the bottom up, so the pause menu can appear over a dimmed view of the frozen game.

```python
class Scene:
    def __init__(self, name):
        self.name = name

    def handle(self, event, stack):
        pass


class Title(Scene):
    def handle(self, event, stack):
        if event == "start":
            stack.switch(Playing("playing"))


class Playing(Scene):
    def __init__(self, name):
        super().__init__(name)
        self.score = 0

    def handle(self, event, stack):
        if event == "coin":
            self.score += 10
        elif event == "pause":
            stack.push(Paused("paused"))
        elif event == "die":
            stack.switch(GameOver("game over"))


class Paused(Scene):
    def handle(self, event, stack):
        if event == "pause":
            stack.pop()
        elif event == "quit":
            stack.clear_to(Title("title"))


class GameOver(Scene):
    def handle(self, event, stack):
        if event == "start":
            stack.switch(Title("title"))


class SceneStack:
    def __init__(self, first):
        self.scenes = [first]

    def push(self, scene):
        self.scenes.append(scene)

    def pop(self):
        self.scenes.pop()

    def switch(self, scene):
        self.scenes.pop()
        self.scenes.append(scene)

    def clear_to(self, scene):
        self.scenes = [scene]

    def handle(self, event):
        self.scenes[-1].handle(event, self)       # only the top scene gets input

    def describe(self):
        parts = []
        for s in self.scenes:
            parts.append(f"{s.name}(score={s.score})" if isinstance(s, Playing) else s.name)
        return " > ".join(parts)


stack = SceneStack(Title("title"))
for event in ["start", "coin", "coin", "pause", "coin", "pause", "coin", "pause", "quit"]:
    stack.handle(event)
    print(f"{event:6} -> {stack.describe()}")
```

Output:

```text
start  -> playing(score=0)
coin   -> playing(score=10)
coin   -> playing(score=20)
pause  -> playing(score=20) > paused
coin   -> playing(score=20) > paused
pause  -> playing(score=20)
coin   -> playing(score=30)
pause  -> playing(score=30) > paused
quit   -> title
```

Notice the coin collected while paused is ignored, because the paused scene is on top, and the score survives the pause. Unity's additive scene loading, Godot's `get_tree().paused` with per-node process modes, and the screen managers in many 2D frameworks are variations on this idea.

## 7.6 Hierarchical and concurrent states

Two refinements solve most of the remaining awkward cases.

**Hierarchical state machines** (statecharts, introduced by David Harel in 1987) let states contain sub-states. "On the ground" can contain standing, running and ducking; "in the air" can contain jumping and falling. A transition defined on the parent, such as "took damage → hurt", applies to all its children, so you write it once instead of five times.

**Concurrent (orthogonal) machines** run side by side. A character's movement state (running, jumping) and its weapon state (idle, reloading, firing) are independent; modelling them as one machine would need a state for every combination. Two small machines are simpler.

## 7.7 Where state machines appear

Once you look for them, they are everywhere:

- **Animation:** engines' animation controllers (Unity's Animator, Godot's `AnimationTree` state machine) are visual state machines whose states play clips and whose transitions blend between them.
- **AI:** guard behaviour (patrol, investigate, chase, search, return) is a classic FSM. The *Game AI* book covers FSM-based AI in depth, and explains when to move to **behaviour trees** or utility AI, which scale better for complex agents.
- **UI and menus:** which panel is open, which button has focus.
- **Networking:** connecting, logged in, in a match, disconnected.
- **Tutorials and quests:** each step is a state; each objective completion is a transition.

## Common mistakes

- **Flags instead of states,** allowing impossible combinations.
- **Transition logic scattered** across many functions instead of collected per state or in a table.
- **Changing state in the middle of an update** and then continuing to run the old state's code for the rest of the frame. Return the next state and let the machine switch.
- **Forgetting `exit` actions,** so a looping sound or a temporary hitbox outlives its state.
- **Plain FSM for pausing,** losing the game underneath. Use a stack.
- **One giant machine** for things that are really independent. Split it into concurrent machines.

## Summary

- A finite state machine has one current state and explicit, allowed transitions.
- Design it as a table first; anything not in the table cannot happen.
- Small machines fit an `Enum` and `match`; richer ones use state objects with `enter`, `update` and `exit`.
- Game screens form a stack: push to pause, pop to resume, switch to move on.
- Hierarchical states share transitions; concurrent machines model independent concerns.

## Exercises

7.1 Add a `RUNNING` state to the `match` example: `"move"` from standing goes to running, `"stop"` goes back, and running accepts `"jump"` and `"down"` like standing does. Run an event sequence that exercises every new transition.

7.2 Add a `Locked` state to the door. It ignores the player unless `player_has_key` is true, in which case it moves to `Closed` and prints "click". Start a door in `Locked` with no key, give the player the key halfway through the simulation, and show the door opening.

7.3 Write a `TransitionTable` class that takes a list of `(from, event, to)` tuples, checks that no `(from, event)` pair appears twice, and provides `next_state(state, event)`. Use it to rebuild the Section 7.3 machine from the table in Section 7.2.

7.4 Extend the scene stack with an `Options` scene that can be pushed from `Paused` and popped back to it. What does `describe()` print with all three open?

7.5 A boss has three phases, each a state, entered when its health drops below 66% and then 33%. Write the machine with state objects. Phase changes must happen exactly once, even if one hit takes the boss from 70% to 20%.
