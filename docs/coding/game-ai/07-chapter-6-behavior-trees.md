# Chapter 6: Behavior trees


A behavior tree organises a character's behaviours into a hierarchy of priorities, and each tick it walks the tree from the top to find the most important thing the character can do right now. Behavior trees became the dominant decision-making structure in commercial games in the late 2000s, and every major engine ships an editor for them. This chapter explains how they work, builds a small library, runs a soldier with it, and covers the design questions that matter in practice.

## 6.1 Where behavior trees came from

Damian Isla's GDC 2005 talk on *Halo 2* described a "behavior DAG" in which behaviours were arranged by priority and each decided whether it was relevant (Isla 2005). Over the following years, developers including Alex Champandard turned the idea into the behavior tree as it is known today (Champandard and Dunstan 2013), and by the early 2010s it was standard. Robotics researchers later adopted behavior trees too, and Colledanchise and Ögren's book gives a formal treatment that is useful for game programmers as well (Colledanchise and Ögren 2018).

Behavior trees fix the two problems that sank large state machines. There are no transitions: priority comes from position in the tree, so adding a behaviour means inserting one subtree, without editing anything else. And subtrees are self-contained, so "take cover" can be reused in any character that needs it.

## 6.2 How a tree is ticked

A behavior tree is a tree of **nodes**. Each tick, the root is **ticked**, and it ticks its children according to its type. Every node returns one of three results:

- **Success**: the node did its job, or its condition is true.
- **Failure**: the node could not do its job, or its condition is false.
- **Running**: the node has started a job that takes more than one tick, such as walking somewhere, and needs to be ticked again.

The third result is what makes behavior trees work in games. An action such as "move to cover" returns Running for many ticks while the character walks, then Success when it arrives, or Failure if the path is blocked.

There are four kinds of node.

1. **Conditions** are leaves that test something and return Success or Failure: "can I see an enemy?", "is my health below 30?"
2. **Actions** are leaves that do something: "fire", "reload", "move to cover".
3. **Composites** have several children and decide which to tick. The two essential ones are the **selector** and the **sequence**.
4. **Decorators** have one child and modify its result or when it runs: invert it, repeat it, limit it with a cooldown or a timeout.

A **selector** (also called a fallback or priority node) ticks its children in order and stops at the first one that does not fail. It means "try these options in order of preference". A **sequence** ticks its children in order and stops at the first one that does not succeed. It means "do these steps in order, and give up if any step fails". A sequence that starts with conditions acts as a guarded behaviour: "if hurt, then run to safety".

Here is a library of these nodes. Its selector re-evaluates from the top every tick, so a higher-priority branch can interrupt a lower one that is running. When that happens, the interrupted node's `halt` method is called so it can clean up, for example stopping a reload animation. Its sequence remembers which child was running, so that a multi-step sequence does not restart from step one every tick, but it re-checks the conditions before that child, so a sequence whose guard stops being true is abandoned at once.

```python
# file: bt.py
"""A compact behavior tree library: composites, decorators and leaves."""
from enum import Enum


class Status(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    RUNNING = "running"


class Node:
    def __init__(self, name):
        self.name = name
    def tick(self, bb): raise NotImplementedError
    def halt(self, bb): pass            # called when a running node is abandoned


class Condition(Node):
    """Leaf that checks the blackboard. Never RUNNING."""
    def __init__(self, name, test):
        super().__init__(name)
        self.test = test
    def tick(self, bb):
        return Status.SUCCESS if self.test(bb) else Status.FAILURE


class Action(Node):
    """Leaf that does something. fn(bb) returns a Status."""
    def __init__(self, name, fn, on_halt=None):
        super().__init__(name)
        self.fn, self.on_halt = fn, on_halt
    def tick(self, bb):
        status = self.fn(bb)
        if status is Status.RUNNING:
            bb.setdefault("trace", []).append(self.name)
        return status
    def halt(self, bb):
        if self.on_halt:
            self.on_halt(bb)


class Composite(Node):
    def __init__(self, name, children):
        super().__init__(name)
        self.children = children
        self.running = None             # index of the child that returned RUNNING

    def _switch_running(self, bb, index, finished=None):
        """Record which child is running; halt the old one if it was abandoned
        (not if it is the child that has just finished by itself)."""
        if self.running is not None and self.running not in (index, finished):
            self.children[self.running].halt(bb)
        self.running = index

    def halt(self, bb):
        self._switch_running(bb, None)


class Selector(Composite):
    """Try children in priority order; succeed at the first that succeeds.
    Re-evaluated from the top every tick, so higher priorities can interrupt."""
    def tick(self, bb):
        for i, child in enumerate(self.children):
            status = child.tick(bb)
            if status is not Status.FAILURE:
                self._switch_running(bb, i if status is Status.RUNNING else None, finished=i)
                return status
        self._switch_running(bb, None)
        return Status.FAILURE


class Sequence(Composite):
    """Run children in order; fail at the first failure. Remembers which child
    was running, so earlier steps are not repeated (a 'sequence with memory')."""
    def __init__(self, name, children, reactive_conditions=True):
        super().__init__(name, children)
        self.reactive = reactive_conditions
        self.resume = 0

    def tick(self, bb):
        start = self.resume
        if self.reactive:               # re-check leading conditions every tick
            for child in self.children[:start]:
                if isinstance(child, Condition) and child.tick(bb) is Status.FAILURE:
                    self.halt(bb)
                    return Status.FAILURE
        for i in range(start, len(self.children)):
            status = self.children[i].tick(bb)
            if status is Status.RUNNING:
                self.resume = i
                self._switch_running(bb, i)
                return status
            if status is Status.FAILURE:
                self._switch_running(bb, None, finished=i)
                self.resume = 0
                return status
        self._switch_running(bb, None, finished=len(self.children) - 1)
        self.resume = 0
        return Status.SUCCESS

    def halt(self, bb):
        super().halt(bb)
        self.resume = 0


class Inverter(Node):
    def __init__(self, child):
        super().__init__("not " + child.name)
        self.child = child
    def tick(self, bb):
        s = self.child.tick(bb)
        return {Status.SUCCESS: Status.FAILURE, Status.FAILURE: Status.SUCCESS}.get(s, s)
    def halt(self, bb):
        self.child.halt(bb)


class Cooldown(Node):
    """Fails without ticking its child until `seconds` after the child last succeeded."""
    def __init__(self, child, seconds):
        super().__init__(f"cooldown({child.name})")
        self.child, self.seconds, self.ready_at = child, seconds, 0.0
    def tick(self, bb):
        if bb["time"] < self.ready_at:
            return Status.FAILURE
        s = self.child.tick(bb)
        if s is Status.SUCCESS:
            self.ready_at = bb["time"] + self.seconds
        return s
    def halt(self, bb):
        self.child.halt(bb)
```

## 6.3 Worked example: a soldier

The soldier's tree, written as an outline, has three priorities. The selector at the root tries them from top to bottom every tick.

```text
Selector root
├── Sequence "flee when hurt"
│   ├── Condition health < 30
│   └── Action run to safety            (takes 3 ticks)
├── Sequence "fight"
│   ├── Condition sees enemy
│   └── Selector "attack or reload"
│       ├── Sequence "shoot"
│       │   ├── Condition has ammo
│       │   └── Cooldown 2s → Action fire
│       ├── Sequence "reload when empty"
│       │   ├── Condition out of ammo
│       │   └── Action reload            (takes 2 ticks)
│       └── Action aim                   (while the gun cools down)
└── Action patrol leg                    (takes 4 ticks)
```

This listing builds that tree and ticks it once a second while a script changes the world: an enemy appears at t=2, and the soldier is badly hurt at t=9.

```python
# soldier_bt.py
from bt import Status, Selector, Sequence, Condition, Action, Cooldown

S, F, R = Status.SUCCESS, Status.FAILURE, Status.RUNNING

def timed(name, seconds, on_done=None):
    """An action that stays RUNNING for `seconds`, then succeeds."""
    key = name + "_left"
    def run(bb):
        bb[key] = bb.get(key, seconds) - 1
        if bb[key] <= 0:
            del bb[key]
            if on_done:
                on_done(bb)
            return S
        return R
    def stop(bb):
        bb.pop(key, None)
        bb["events"].append(f"{name} interrupted")
    return Action(name, run, on_halt=stop)

def shoot(bb):
    bb["ammo"] -= 1
    return S

tree = Selector("root", [
    Sequence("flee when hurt", [
        Condition("health < 30", lambda bb: bb["health"] < 30),
        timed("run to safety", 3),
    ]),
    Sequence("fight", [
        Condition("sees enemy", lambda bb: bb["sees_enemy"]),
        Selector("attack or reload", [
            Sequence("shoot", [
                Condition("has ammo", lambda bb: bb["ammo"] > 0),
                Cooldown(Action("fire", shoot), seconds=2),
            ]),
            Sequence("reload when empty", [
                Condition("out of ammo", lambda bb: bb["ammo"] == 0),
                timed("reload", 2, on_done=lambda bb: bb.update(ammo=2)),
            ]),
            Action("aim", lambda bb: R),      # gun on cooldown: keep aiming
        ]),
    ]),
    timed("patrol leg", 4),
])

bb = {"health": 100, "sees_enemy": False, "ammo": 2, "events": []}
script = {2: {"sees_enemy": True}, 9: {"health": 20}}
for t in range(13):
    bb["time"] = float(t)
    bb.update(script.get(t, {}))
    bb["trace"], bb["events"] = [], []
    status = tree.tick(bb)
    fired = " (fired)" if bb["ammo"] < bb.get("last_ammo", bb["ammo"]) else ""
    bb["last_ammo"] = bb["ammo"]
    note = "; ".join(bb["events"])
    running = ",".join(bb["trace"]) or "-"
    print(f"t={t:2}  {status.value:<8} running={running:<14} ammo={bb['ammo']}{fired} {note}")
```

Output:

```text
t= 0  running  running=patrol leg     ammo=2 
t= 1  running  running=patrol leg     ammo=2 
t= 2  success  running=-              ammo=1 (fired) patrol leg interrupted
t= 3  running  running=aim            ammo=1 
t= 4  success  running=-              ammo=0 (fired) 
t= 5  running  running=reload         ammo=0 
t= 6  success  running=-              ammo=2 
t= 7  success  running=-              ammo=1 (fired) 
t= 8  running  running=aim            ammo=1 
t= 9  running  running=run to safety  ammo=1 
t=10  running  running=run to safety  ammo=1 
t=11  success  running=-              ammo=1 
t=12  running  running=run to safety  ammo=1
```

Read the log against the tree. For the first two ticks nothing higher applies, so the soldier patrols. At t=2 the "fight" branch becomes possible; because the root re-evaluates from the top, fight takes over and the patrol is halted, which the log reports as interrupted. The soldier fires, aims while the cooldown runs, fires again, reloads when empty, and keeps fighting. At t=9 health drops below 30, the highest-priority branch wins, and the soldier abandons its aim to run for safety. Nothing in the fight subtree knows that fleeing exists; priority alone produced the interruption. That is the property that makes behavior trees scale.

## 6.4 The blackboard

Nodes need shared data: the current target, the chosen cover point, the time, the ammunition count. Passing it all through function arguments is clumsy, so behavior trees use a **blackboard**, a key-value store the whole tree can read and write. In the example the blackboard is a Python dictionary. One node writes "target" when it picks an enemy; later nodes read it.

Blackboards keep nodes decoupled, which is their purpose, but they also make data flow invisible. Two habits help. Name keys consistently and document which nodes write each one. And keep perception separate from decision: a sensing system writes facts such as "sees enemy" into the blackboard before the tick, and the tree only reads them. Unreal Engine's behavior trees formalise this with a typed blackboard asset that each tree declares, and with decorators that watch blackboard keys and abort branches when they change. Squads can also share a blackboard so that members coordinate; Chapter 10 uses one.

## 6.5 Reactivity and event-driven trees

There is a tension between reacting quickly and doing one thing at a time. A tree that re-evaluates everything every tick is maximally reactive but wastes time re-checking conditions that cannot have changed, and it can flip between branches when two conditions are close. A tree that resumes the running node and checks nothing else is cheap but blind to danger.

Three design patterns resolve this in practice.

1. **Guarded sequences** that re-check their own conditions each tick, as the library does, so a running branch stops when its reason disappears.
2. **Priority selectors** that re-check higher-priority branches each tick, as the root does, so important events interrupt.
3. **Event-driven trees**, used by Unreal Engine, which do not tick from the root every frame. They resume the running node, and only re-evaluate when an observed blackboard value changes, using decorators with abort rules ("abort lower priority" or "abort self"). This gives the reactivity of re-evaluation at a fraction of the cost.

## 6.6 Useful decorators and composites

A small vocabulary covers most needs.

- **Inverter**: swaps success and failure. "Not in cover."
- **Cooldown**: fails until a time has passed since the child last succeeded. Stops a grenade being thrown every second.
- **Timeout**: fails the child if it runs too long. A "move to" that has not arrived after ten seconds is probably stuck.
- **Repeat and retry**: run the child N times, or until it succeeds.
- **Random selector**: tries children in a random order, for variety in idle behaviour.
- **Parallel**: ticks all children every tick and succeeds or fails by a policy, such as "succeed when one succeeds". Useful for "move to cover while shooting", but use it sparingly; parallel branches that write the same blackboard keys or drive the same body cause conflicts.
- **Subtree reference**: a leaf that runs another tree asset. This is how large trees are kept manageable and how behaviours are reused across characters.

## 6.7 Designing good trees

Behavior trees make it easy to add behaviour, which also makes it easy to build an unmaintainable tree. A few guidelines from practice:

- **Order the root by urgency.** Survival first, then responses to threats, then goals, then idle behaviour at the bottom as the fallback that always succeeds or runs.
- **Keep leaves small and generic.** "Move to (blackboard key)" is better than "move to cover point near the left door".
- **Push decisions up, details down.** The upper levels decide what to do; the leaves know how. If a leaf contains a long chain of `if` statements, part of the tree is hiding inside it.
- **Do not make the tree do the work of a scorer.** Choosing which target or which cover point is best is a scoring problem; a utility consideration (Chapter 7) or a query system does it better than a tower of selectors. Many studios combine the two: the tree decides "take cover" and a scoring query picks the cover.
- **Make every branch visible at runtime.** A debugger that highlights the running path through the tree each frame is the single most useful tool for behavior tree work. Chapter 15 shows a text version.

## 6.8 Common mistakes

- **Forgetting Running.** Actions that take time but return Success immediately make characters start and abandon behaviour every tick.
- **Not cleaning up interrupted actions.** Without `halt`, an interrupted reload leaves a timer running or an animation playing.
- **No fallback at the bottom.** If every branch can fail, the tree returns Failure and the character freezes. End the root with an idle behaviour that cannot fail.
- **Flip-flopping between branches.** Two conditions near a threshold swap control every tick. Add hysteresis or a minimum commitment time.
- **Logic in the blackboard.** Writing computed decisions into the blackboard from many nodes recreates the hidden-transition problem of state machines.

## 6.9 Summary

A behavior tree arranges behaviours in a priority hierarchy. Every node returns success, failure or running. Selectors try children in priority order; sequences run children in order; decorators modify a single child; conditions and actions are the leaves. Re-evaluating higher-priority branches each tick lets urgent behaviour interrupt running behaviour, and halt hooks let interrupted actions clean up. A blackboard shares data between nodes. Behavior trees scale better than state machines because new behaviour is added in one place and subtrees can be reused, but they need discipline in structure and good runtime debugging.

## 6.10 Exercises

1. Add a "take cover when shot at" branch between "flee when hurt" and "fight", which runs a 2-tick action when `bb["under_fire"]` is true. Change the script so the soldier is shot at during t=5 to t=6 and predict the log before running it.
2. Implement a `Timeout(child, seconds)` decorator that halts its child and returns Failure if the child has been running longer than the limit.
3. Implement a `Parallel` composite with a policy of "succeed when all succeed, fail when one fails", and use it to run "aim" and "move to cover" together.
4. Write `print_tree(node)` that prints any tree from this library in the outline format used in Section 6.3.
5. The sequence in the library re-checks only its leading conditions. Construct a tree where a condition in the middle of a sequence becomes false while a later action is running, and show what happens. Is that the behaviour you want? Propose a fix.
6. Convert the guard state machine from Chapter 5 into a behavior tree. Which parts became simpler, and which became harder?
