# Chapter 5: Finite state machines


A finite state machine says that a character is always in exactly one of a small number of states, such as patrolling, chasing or reloading, and lists the events that move it from one state to another. It is the oldest decision-making technique in games and still one of the most used. This chapter builds a state machine for a guard, shows a table-driven variant and a stack for interruptions, and explains when state machines stop scaling and what to use instead.

## 5.1 States and transitions

A **finite state machine** (FSM) has:

- a set of **states**, each with its own behaviour, such as "patrol: walk the route" or "attack: shoot at the target";
- **transitions** between states, each with a condition, such as "patrol to chase when the player is seen";
- a **current state**, exactly one at any time.

Each frame (or each decision tick), the machine runs the current state's behaviour and checks its outgoing transitions. If one fires, the machine leaves the current state and enters the new one.

State machines are popular because they match how designers describe behaviour ("the guard patrols until it sees you, then it chases"), they can be drawn as a diagram of boxes and arrows that anyone can read, and they are cheap: only the current state's transitions are checked. Their behaviour is also easy to debug, because "which state is it in?" has one answer.

## 5.2 A state machine in code

There are many ways to write an FSM. The simplest is a variable holding the state's name and a big `if` statement that switches on it. That works for three states and becomes unreadable at ten. A better structure, the State pattern from *Clean Code and Software Design*, gives each state its own object with three hooks:

- `enter` runs once when the state becomes active, for setup such as starting an animation or a timer;
- `update` runs every tick and returns the name of the next state, or nothing to stay;
- `exit` runs once when the state is left, for cleanup.

```python
# file: fsm.py
"""A small finite state machine: each state is an object with enter, update
and exit hooks; update returns the name of the next state (or None to stay)."""


class State:
    name = "state"
    def enter(self, agent): pass
    def update(self, agent, dt): return None
    def exit(self, agent): pass


class StateMachine:
    def __init__(self, agent, states, initial, log=None):
        self.agent = agent
        self.states = {s.name: s for s in states}
        self.current = self.states[initial]
        self.previous = None
        self.time_in_state = 0.0
        self.log = log if log is not None else print
        self.current.enter(agent)

    def change(self, name, reason=""):
        if name == self.current.name:
            return
        self.current.exit(self.agent)
        self.previous, self.current = self.current, self.states[name]
        self.time_in_state = 0.0
        self.log(f"{self.previous.name:>11} -> {name:<11} {reason}")
        self.current.enter(self.agent)

    def revert(self, reason=""):
        if self.previous is not None:
            self.change(self.previous.name, reason)

    def update(self, dt):
        self.time_in_state += dt
        nxt = self.current.update(self.agent, dt)
        if nxt:
            target, reason = nxt if isinstance(nxt, tuple) else (nxt, "")
            self.change(target, reason)
```

The machine also tracks how long it has been in the current state, which many transitions need ("give up after four seconds"), and remembers the previous state so that a character can go back to what it was doing.

## 5.3 Worked example: a guard

The guard has six states. It patrols, investigates noises, chases the player when it sees them, attacks when in range, reloads when out of ammunition, and searches when it loses sight of the player, giving up after a few seconds. To keep the example self-contained, perception is a scripted timeline instead of a real sensor; Chapter 9 builds real perception.

```python
# guard_fsm.py
from fsm import State, StateMachine

class Guard:
    def __init__(self):
        self.sees_player = False
        self.heard_noise = False
        self.player_distance = 99.0
        self.ammo = 3
        self.clock = 0.0
        self.fsm = None

class Patrol(State):
    name = "patrol"
    def update(self, g, dt):
        if g.sees_player: return "chase", "(spotted the player)"
        if g.heard_noise: return "investigate", "(heard a noise)"

class Investigate(State):
    name = "investigate"
    def update(self, g, dt):
        if g.sees_player: return "chase", "(spotted the player)"
        if g.fsm.time_in_state > 3.0: return "patrol", "(nothing there)"

class Chase(State):
    name = "chase"
    def update(self, g, dt):
        if not g.sees_player: return "search", "(lost sight)"
        if g.player_distance < 8 and g.ammo > 0: return "attack", "(in range)"

class Attack(State):
    name = "attack"
    def update(self, g, dt):
        g.ammo -= 1
        if g.ammo == 0: return "reload", "(out of ammo)"
        if not g.sees_player: return "search", "(lost sight)"
        if g.player_distance >= 8: return "chase", "(target moved away)"

class Reload(State):
    name = "reload"
    def enter(self, g): g.reload_left = 2.0
    def update(self, g, dt):
        g.reload_left -= dt
        if g.reload_left <= 0:
            g.ammo = 3
            return "chase", "(reloaded)"

class Search(State):
    name = "search"
    def update(self, g, dt):
        if g.sees_player: return "chase", "(found the player again)"
        if g.fsm.time_in_state > 4.0: return "patrol", "(gave up the search)"

# A scripted timeline of what the guard perceives, one entry per second.
timeline = {
    2: dict(heard_noise=True),
    3: dict(heard_noise=False),
    4: dict(sees_player=True, player_distance=15),
    6: dict(player_distance=6),
    9: dict(player_distance=6),
    13: dict(sees_player=False),
}
guard = Guard()
guard.fsm = StateMachine(guard, [Patrol(), Investigate(), Chase(), Attack(), Reload(), Search()],
                         "patrol", log=lambda msg: print(f"t={guard.clock:4.1f}s  {msg}"))
for second in range(0, 20):
    guard.clock = float(second)
    for key, value in timeline.get(second, {}).items():
        setattr(guard, key, value)
    guard.fsm.update(1.0)
```

Output:

```text
t= 2.0s       patrol -> investigate (heard a noise)
t= 4.0s  investigate -> chase       (spotted the player)
t= 6.0s        chase -> attack      (in range)
t= 9.0s       attack -> reload      (out of ammo)
t=11.0s       reload -> chase       (reloaded)
t=12.0s        chase -> attack      (in range)
t=13.0s       attack -> search      (lost sight)
t=18.0s       search -> patrol      (gave up the search)
```

The log reads like a story: the guard hears a noise, investigates, spots the player, closes in, fires three shots, reloads, attacks again, loses the player, searches and gives up. Each transition carries a reason, which is cheap to add and invaluable when a designer asks why the guard did something. Chapter 15 returns to logging.

Notice where the logic lives. Each state knows only its own exits. Adding a new state, such as fleeing when badly hurt, means writing one class and adding transitions into it from the states that should be able to reach it. That last part is the problem this chapter ends with.

## 5.4 Table-driven machines and interruptions

For simple characters driven by discrete events, such as a shopkeeper or a door, a table of transitions is even simpler than state classes: a dictionary maps (current state, event) to the next state. Designers can edit the table in a spreadsheet or a data file without touching code.

Characters also get interrupted. A shopkeeper in the middle of a trade who spots a thief should shout, and then resume trading, not restart from idle. A **pushdown automaton**, a state machine with a stack, handles this: an interruption pushes a new state on top, and when it ends, popping it reveals the state underneath, which resumes.

```python
# shopkeeper_table.py
# A table-driven state machine plus a stack for interruptions.

TRANSITIONS = {
    ("idle", "customer_arrives"): "greet",
    ("greet", "customer_asks"): "trade",
    ("trade", "deal_done"): "idle",
    ("trade", "customer_leaves"): "idle",
    ("greet", "customer_leaves"): "idle",
}
INTERRUPTS = {"thief_spotted": "shout", "hit": "flinch"}


class Shopkeeper:
    def __init__(self):
        self.stack = ["idle"]          # top of the stack is the active state

    @property
    def state(self):
        return self.stack[-1]

    def handle(self, event):
        if event in INTERRUPTS:                      # push: remember what we were doing
            self.stack.append(INTERRUPTS[event])
            return f"{event:<16} push {self.state:<6} stack={self.stack}"
        if event == "interrupt_over" and len(self.stack) > 1:
            done = self.stack.pop()                  # pop: resume the previous state
            return f"{event:<16} pop {done:<7} stack={self.stack}"
        nxt = TRANSITIONS.get((self.state, event))
        if nxt is None:
            return f"{event:<16} ignored in {self.state}"
        self.stack[-1] = nxt
        return f"{event:<16} now {self.state:<7} stack={self.stack}"


keeper = Shopkeeper()
for e in ["customer_arrives", "customer_asks", "thief_spotted", "hit",
          "interrupt_over", "interrupt_over", "deal_done", "deal_done"]:
    print(keeper.handle(e))
```

Output:

```text
customer_arrives now greet   stack=['greet']
customer_asks    now trade   stack=['trade']
thief_spotted    push shout  stack=['trade', 'shout']
hit              push flinch stack=['trade', 'shout', 'flinch']
interrupt_over   pop flinch  stack=['trade', 'shout']
interrupt_over   pop shout   stack=['trade']
deal_done        now idle    stack=['idle']
deal_done        ignored in idle
```

The stack also handles nested interruptions: the shopkeeper is hit while shouting, flinches, then returns to shouting, then to trading. Events that make no sense in the current state are ignored rather than causing errors, which is usually what you want with noisy game events.

## 5.5 Hierarchical state machines

As characters grow, state machines suffer from **transition explosion**. Suppose every combat state (chase, attack, reload, take cover) should switch to "flee" when health drops low, and to "dead" when health reaches zero. That is two extra arrows out of every combat state, and every new combat state needs them too. With a few such global conditions, the diagram becomes a web nobody can read.

A **hierarchical state machine** (HFSM), based on David Harel's statecharts (Harel 1987), groups states inside **superstates**. The guard might have two top-level states, "calm" and "combat", with patrol and investigate inside calm and chase, attack, reload and search inside combat. A transition from a superstate applies to all its children: one arrow "combat to flee when health is low" replaces four. When a superstate is entered, it starts in a default child state, or in the child it was in last time if it has a **history**.

HFSMs are straightforward to implement on top of the code above: a superstate is a state whose `update` first checks its own transitions and then runs an inner `StateMachine`. Many shipped games used HFSMs for their main characters through the 2000s, and they remain a good choice for characters with clear modes, such as vehicles, bosses with phases and animation controllers. Animation state machines in Unity and Unreal are hierarchical state machines for exactly this reason.

## 5.6 When state machines stop scaling

State machines have two weaknesses that grow with the size of the character.

1. **Transitions are where the complexity goes.** The number of possible arrows grows with the square of the number of states. Each state must know about every state it can lead to, so adding a state means editing others.
2. **Behaviour is not reusable.** A "take cover" state built for a soldier has transitions wired to the soldier's other states. Reusing it in a different character means rewiring it.

Both problems come from the same design: the decision of what to do next is spread across the states. The techniques in the next three chapters gather that decision in one place. Behavior trees (Chapter 6) arrange behaviours in a priority hierarchy, so a new behaviour is added in one place and reused freely. Utility systems (Chapter 7) score every option and pick the best, so there are no transitions at all. Planners (Chapter 8) work out the sequence of actions from goals.

None of that makes state machines obsolete. They remain the right tool when a character has a handful of clearly distinct modes, when the order of modes matters (a boss fight's phases, a door's open and close cycle), and for parts of a larger system, such as the actions at the leaves of a behavior tree, which often contain a small state machine each.

## 5.7 Common mistakes

- **Doing work in transitions.** Put setup in `enter` and cleanup in `exit`; transitions should only decide.
- **Forgetting exit.** A state that starts a looping sound or a timer must stop it on exit, or interruptions leave the sound playing forever.
- **Oscillation.** Two states whose conditions overlap flip back and forth each tick, such as chase and attack at exactly the attack range. Use different thresholds to enter and leave (hysteresis) or a minimum time in state.
- **Global transitions copied everywhere.** If many states need the same arrow, use a superstate.
- **No reasons in the log.** Without them, debugging "why did it do that?" means stepping through code.

## 5.8 Summary

A finite state machine keeps a character in one state at a time and changes state when a transition's condition holds. Implementing each state as an object with enter, update and exit hooks keeps states independent and makes setup and cleanup reliable. Transition tables suit simple event-driven characters, and a stack lets interruptions resume what they interrupted. Hierarchical state machines group states into superstates so that shared transitions are written once. State machines scale badly because transitions grow with the square of the states and states cannot be reused easily; behavior trees, utility systems and planners address that.

## 5.9 Exercises

1. Add a `Flee` state to the guard that is entered from chase, attack and reload when `health < 30`, and that returns to patrol after five seconds. Count how many places you had to edit.
2. Restructure the guard as a hierarchical machine with "calm" and "combat" superstates, so that the flee transition is written once. Write the superstate class.
3. The chase and attack states can oscillate if the player stands exactly 8 metres away. Add hysteresis: attack starts below 8 metres and stops above 10. Write a timeline that would oscillate without it and confirm it no longer does.
4. Extend the shopkeeper table so that "customer_leaves" during "shout" does nothing, and add a "closing" state reachable from idle at a "night" event, in which all customer events are ignored.
5. Write a function that takes a transition table and checks it for problems: states that cannot be reached from the initial state, and states with no way out.
