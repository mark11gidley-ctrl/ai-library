# Chapter 8: Goal-oriented action planning and HTN planners


A planner works out a sequence of actions that reaches a goal, instead of following behaviour that a designer wired up in advance. Give a soldier the goal "the target is dead" and a set of actions with preconditions and effects, and the planner discovers that it should draw its gun, pick up ammunition, reload, move to a sight line and shoot, or pick up a knife and charge if there is no ammunition anywhere. This chapter builds goal-oriented action planning (GOAP), the forward planner made famous by *F.E.A.R.*, and a hierarchical task network (HTN) planner, the approach many later games preferred.

## 8.1 From choosing actions to planning sequences

The decision techniques so far choose one behaviour at a time. A behavior tree can encode a fixed sequence, but every sequence must be written by hand, and when the world changes, the designer must have anticipated it. Planning flips the responsibility. Designers describe **what each action needs and what it does**; the planner searches for a sequence that turns the current world into one where the goal is true.

The idea is old. STRIPS, the planner built for the Shakey robot at Stanford Research Institute (Fikes and Nilsson 1971), described actions with preconditions and effects in exactly this way. Jeff Orkin adapted it for games as goal-oriented action planning (Orkin 2003) and used it for the soldiers in Monolith's *F.E.A.R.* (2005). His GDC 2006 talk, "Three States and a Plan", explained that the game's soldiers ran a state machine with only three states (go to, animate and use smart object) and that all the tactical variety, flanking, taking cover, suppressing fire, came from the planner choosing which actions to string together (Orkin 2006).

## 8.2 States, actions and search

GOAP needs three things.

1. A **world state**: a set of facts, each with a value, such as `has_gun: True`, `gun_loaded: False`, `target_visible: True`. It describes the world as the agent believes it to be, not the whole game.
2. **Actions**, each with **preconditions** (facts that must hold before it can run), **effects** (facts it changes) and a **cost**.
3. A **goal**: a set of facts that should be true, such as `target_dead: True`.

Planning is then a search problem: the nodes are world states, the edges are actions whose preconditions hold, edge costs are action costs, and the target is any state that satisfies the goal. That is exactly what A\* from Chapter 3 solves. The planner below reuses the `astar` function unchanged, with a virtual goal node that every satisfying state links to at zero cost. The heuristic counts the goal facts not yet true, which never overestimates when every action costs at least one and fixes at most one goal fact.

```python
# file: goap.py
"""Goal-oriented action planning: A* search through world states.
A world state is a frozenset of (fact, value) pairs."""
from astar import astar


class GoapAction:
    def __init__(self, name, pre, post, cost=1.0):
        self.name, self.pre, self.post, self.cost = name, pre, post, cost

    def applicable(self, state):
        facts = dict(state)
        return all(facts.get(k, False) == v for k, v in self.pre.items())

    def apply(self, state):
        facts = dict(state)
        facts.update(self.post)
        return frozenset(facts.items())


def satisfies(state, goal):
    facts = dict(state)
    return all(facts.get(k, False) == v for k, v in goal.items())


def plan(start_facts, goal, actions):
    """Return (list of action names, total cost), or (None, inf) if impossible."""
    start = frozenset(start_facts.items())
    GOAL = "goal"                                   # a virtual node for "goal reached"
    by_edge = {}

    def neighbours(state):
        if state == GOAL:
            return
        if satisfies(state, goal):
            yield GOAL
        for a in actions:
            if a.applicable(state):
                nxt = a.apply(state)
                old = by_edge.get((state, nxt))
                if old is None or a.cost < old.cost:    # keep the cheapest action
                    by_edge[(state, nxt)] = a
                yield nxt

    def cost(s, t):
        return 0.0 if t == GOAL else by_edge[(s, t)].cost

    def unmet(s, _):                                # admissible if every action costs >= 1
        if s == GOAL:                               # and fixes at most one goal fact
            return 0
        facts = dict(s)
        return sum(1 for k, v in goal.items() if facts.get(k, False) != v)

    path, total, _ = astar(start, GOAL, neighbours, cost, unmet)
    if not path:
        return None, float("inf")
    states = path[:-1]                              # drop the virtual goal node
    steps = [by_edge[(a, b)].name for a, b in zip(states, states[1:])]
    return steps, total
```

## 8.3 Worked example: a soldier that plans

This soldier knows eight actions. Two routes reach the goal: shooting, which needs a drawn and loaded gun and a visible target, and stabbing, which needs a knife and melee range. Charging into melee is expensive, so the planner prefers the gun when it can use one.

```python
# goap_soldier.py
from goap import GoapAction, plan

actions = [
    GoapAction("draw gun", {"has_gun": True}, {"gun_drawn": True}),
    GoapAction("reload", {"has_gun": True, "has_ammo": True}, {"gun_loaded": True}),
    GoapAction("pick up ammo", {"ammo_nearby": True}, {"has_ammo": True}, cost=2),
    GoapAction("shoot", {"gun_drawn": True, "gun_loaded": True, "target_visible": True},
               {"target_dead": True}),
    GoapAction("move to sight line", {}, {"target_visible": True}, cost=2),
    GoapAction("pick up knife", {"knife_nearby": True}, {"has_knife": True}),
    GoapAction("charge", {}, {"in_melee_range": True}, cost=4),
    GoapAction("stab", {"has_knife": True, "in_melee_range": True}, {"target_dead": True}),
]
goal = {"target_dead": True}
worlds = {
    "armed, ammo in pocket, target visible":
        dict(has_gun=True, has_ammo=True, target_visible=True),
    "armed, empty, ammo on the floor":
        dict(has_gun=True, ammo_nearby=True),
    "unarmed, knife nearby":
        dict(knife_nearby=True),
    "armed, no ammo anywhere, knife nearby":
        dict(has_gun=True, knife_nearby=True, target_visible=True),
    "nothing to fight with":
        dict(),
}
for label, facts in worlds.items():
    steps, cost = plan(facts, goal, actions)
    result = " -> ".join(steps) if steps else "no plan"
    print(f"{label}:\n    {result}   (cost {cost:g})")
```

Output:

```text
armed, ammo in pocket, target visible:
    draw gun -> reload -> shoot   (cost 3)
armed, empty, ammo on the floor:
    draw gun -> pick up ammo -> reload -> move to sight line -> shoot   (cost 7)
unarmed, knife nearby:
    pick up knife -> charge -> stab   (cost 6)
armed, no ammo anywhere, knife nearby:
    pick up knife -> charge -> stab   (cost 6)
nothing to fight with:
    no plan   (cost inf)
```

The same eight actions produce five different behaviours. With everything to hand, the soldier draws, reloads and shoots. With no ammunition in its pocket, it picks some up and moves to a sight line first. With no gun, or a gun and no ammunition anywhere, it fetches a knife and charges. With nothing at all, it reports that no plan exists, and a higher layer can pick a different goal, such as fleeing. No designer wrote any of those sequences.

This is the main attraction of planning. Adding a new action, say "pick up a dropped rifle", automatically extends every plan that could use it. In a behavior tree, someone would have to find and edit every branch where it might apply.

## 8.4 Making GOAP work in a real game

Orkin's papers and later practice add several details that the small planner leaves out.

- **Goals are chosen, then planned for.** A character has several goals, such as kill enemy, take cover, investigate a disturbance and patrol, each with a relevance score that depends on the situation. A utility scorer (Chapter 7) or a simple priority picks the most relevant goal, and the planner plans for it. If no plan exists, the next goal is tried.
- **Procedural preconditions.** Some preconditions are not facts but checks against the world: is there a path to the cover point? Is the target in range? These are evaluated by code during search. They are often expensive, so planners cache them or check them only for the actions near the front of the plan.
- **Context effects.** Some effects can only be known at run time, such as where exactly the agent will end up. Planners model these approximately.
- **Re-planning.** A plan is a guess about the future, and the world changes. The agent executes the first action, monitors whether the plan is still valid, and re-plans when a precondition breaks or a more relevant goal appears. *F.E.A.R.* soldiers re-planned constantly, which is part of why they seemed to react intelligently.
- **Keeping the search small.** The number of possible world states grows exponentially with the number of facts. Practical GOAP systems keep the fact set small, usually a few dozen symbols per agent, and keep plans short. Searching backward from the goal, as Orkin's planner did, also helps, because only actions that achieve some needed fact are considered.

## 8.5 Hierarchical task networks

GOAP gives designers little control over *how* a goal is reached. The planner may find valid but odd plans, such as reloading at a strange moment, and designers can only influence it indirectly by adjusting costs. Hierarchical task network planning takes a different approach that many studios found easier to control.

An **HTN** planner starts with a task to accomplish, not a goal state. Tasks are either **primitive**, actions the agent can perform directly with preconditions and effects, or **compound**, higher-level tasks that can be accomplished in one of several ways called **methods**. Each method has a condition and a list of subtasks. The planner **decomposes** the top task by trying its methods in order, recursively decomposing their subtasks, until only primitive tasks remain. If a method's subtasks cannot be completed, it **backtracks** and tries the next method.

The domain encodes expert knowledge about how things should be done, in the order designers prefer, while the planner still handles the combinatorics of checking which options work in the current state. The formal foundations go back to Erol, Hendler and Nau (1994) and the SHOP planner (Nau et al. 1999). Guerrilla Games used an HTN planner for the multiplayer bots of *Killzone 2* (Champandard, Verweij and Straatman 2009), and Troy Humphreys' Game AI Pro chapter walks through an HTN planner for an action game step by step (Humphreys 2013).

```python
# file: htn.py
"""A minimal total-order HTN planner. Primitive tasks change the state;
compound tasks have methods, tried in order, each with a condition and subtasks."""


class Primitive:
    def __init__(self, name, pre, effect):
        self.name, self.pre, self.effect = name, pre, effect


class Compound:
    def __init__(self, name, methods):
        self.name, self.methods = name, methods     # [(label, condition, [tasks])]


def decompose(tasks, state, depth=0, trace=None):
    """Return a list of primitive task names, or None if no decomposition works."""
    if not tasks:
        return []
    first, rest = tasks[0], tasks[1:]
    if isinstance(first, Primitive):
        if not first.pre(state):
            return None
        new_state = dict(state)
        first.effect(new_state)
        tail = decompose(rest, new_state, depth, trace)
        return None if tail is None else [first.name] + tail
    for label, condition, subtasks in first.methods:
        if condition(state):
            if trace is not None:
                trace.append("  " * depth + f"{first.name}: trying '{label}'")
            result = decompose(subtasks + rest, state, depth + 1, trace)
            if result is not None:
                return result
    return None
```

## 8.6 Worked example: an HTN for attacking

The domain below has one top-level compound task, "attack enemy", with four methods in order of preference: grenade a group, shoot from cover, shoot directly and fall back. "Ready weapon" is a compound task used inside two of them. The listing prints each plan and the trace of methods the planner tried.

```python
# htn_attack.py
from htn import Primitive, Compound, decompose

def set_(**kw):
    return lambda s: s.update(kw)

always = lambda s: True
draw = Primitive("draw gun", always, set_(drawn=True))
reload = Primitive("reload", lambda s: s["spare_mags"] > 0,
                   lambda s: s.update(loaded=True, spare_mags=s["spare_mags"] - 1))
shoot = Primitive("shoot", lambda s: s["drawn"] and s["loaded"], set_(target_down=True))
goto_cover = Primitive("move to cover", always, set_(in_cover=True))
throw = Primitive("throw grenade", lambda s: s["grenades"] > 0, set_(target_down=True))
call_help = Primitive("radio for help", always, set_(help_coming=True))
retreat = Primitive("retreat", always, set_(retreated=True))

ready_weapon = Compound("ready weapon", [
    ("already ready", lambda s: s["drawn"] and s["loaded"], []),
    ("draw and reload", always, [draw, reload]),
])
attack = Compound("attack enemy", [
    ("grenade a group", lambda s: s["enemies"] >= 3 and s["grenades"] > 0, [goto_cover, throw]),
    ("shoot from cover", lambda s: s["enemies"] >= 2, [goto_cover, ready_weapon, shoot]),
    ("shoot directly", always, [ready_weapon, shoot]),
    ("fall back", always, [call_help, retreat]),
])

for label, state in {
    "lone enemy, gun holstered":  dict(enemies=1, grenades=1, spare_mags=2, drawn=False, loaded=False),
    "three enemies, has grenade": dict(enemies=3, grenades=1, spare_mags=2, drawn=True, loaded=True),
    "two enemies, out of mags":   dict(enemies=2, grenades=0, spare_mags=0, drawn=True, loaded=False),
}.items():
    trace = []
    plan = decompose([attack], state, trace=trace)
    print(f"{label}: {' -> '.join(plan)}")
    print("\n".join(trace))
```

Output:

```text
lone enemy, gun holstered: draw gun -> reload -> shoot
attack enemy: trying 'shoot directly'
  ready weapon: trying 'draw and reload'
three enemies, has grenade: move to cover -> throw grenade
attack enemy: trying 'grenade a group'
two enemies, out of mags: radio for help -> retreat
attack enemy: trying 'shoot from cover'
  ready weapon: trying 'draw and reload'
attack enemy: trying 'shoot directly'
  ready weapon: trying 'draw and reload'
attack enemy: trying 'fall back'
```

The third case shows backtracking at work. With two enemies the planner first tries "shoot from cover", which needs the weapon readied. Readying needs a reload, which needs a spare magazine, and there is none. That method fails, so it tries "shoot directly", which fails for the same reason, and settles on "fall back": radio for help and retreat. The designer controls the order of preference completely; the planner only checks what is possible.

Compare this with GOAP. In GOAP, preference comes from costs, and the designer cannot easily say "always try a grenade first against groups". In HTN, the method order says it directly. The price is that HTN can only find plans the domain describes; it will never invent a novel combination the designer did not anticipate. For game characters, that is usually a feature.

## 8.7 Choosing between the decision techniques

With state machines, behavior trees, utility systems and planners all covered, a short comparison helps.

| Technique | Strength | Weakness | Good fit |
| --- | --- | --- | --- |
| Finite state machine | Simple, explicit, cheap | Transitions explode with size | Characters with few clear modes, bosses with phases |
| Behavior tree | Scalable priorities, reusable subtrees, good tools | Poor at weighing many factors | General-purpose character logic |
| Utility AI | Nuanced choices from many factors, personality via curves | Harder to predict, no sequences | Target and position choice, needs-driven characters |
| GOAP | Discovers sequences, easy to extend with new actions | Hard to control, search cost | Tactical characters with many interchangeable actions |
| HTN | Plans with designer-controlled structure | Only finds anticipated plans | Squads and characters with clear doctrine |

Most shipped games combine several of these, as Chapter 1 noted. A common pattern is utility scoring to choose a goal, a planner or behavior tree to pursue it, and small state machines inside the actions.

## 8.8 Common mistakes

- **Too many facts.** Every boolean added can double the state space. Keep the planning model abstract.
- **Planning every frame.** Plan when a goal changes or a plan breaks, not continuously.
- **No plan validation.** Executing a stale plan makes characters do absurd things, such as reloading next to a grenade.
- **Expecting the planner to be fun.** An optimal plan is not necessarily an entertaining one. Costs and methods are design tools; tune them for the experience.
- **Hiding plans.** Players only appreciate planning when they can see it. *F.E.A.R.*'s soldiers called out their intentions to each other, which made their plans visible.

## 8.9 Summary

Planners find sequences of actions that achieve goals, from action descriptions with preconditions, effects and costs. GOAP searches through world states with A\*, choosing the cheapest plan, so new actions automatically enter any plan that can use them; *F.E.A.R.* popularised it. HTN planners decompose tasks into subtasks using methods tried in a designer-specified order, with backtracking, which gives designers more control at the cost of only finding plans the domain anticipates. Both need a goal-selection layer above them, small state models, and plan monitoring with re-planning.

## 8.10 Exercises

1. Add a "pick up rifle" action to the GOAP soldier that requires `rifle_nearby` and gives `has_gun` and `has_ammo`. Construct a world where the planner uses it.
2. Add `knife_nearby=True` to the second world. Which plan does the soldier choose now, and why? What cost for "charge" would make it fetch the ammunition instead? What does this say about tuning GOAP with costs?
3. Write a backward-search GOAP planner: start from the goal facts and repeatedly choose an action whose effects satisfy an unmet fact, adding its preconditions as new needs. Compare the number of states explored with the forward planner on the second world.
4. Add a "suppress" method to the HTN domain, used when `allies_flanking` is true, consisting of "move to cover" and three "shoot" tasks. Where in the method order should it go?
5. Extend `decompose` to stop after examining 50 nodes and return the best partial plan found so far. Why might a game want this?
6. Write a goal selector for the GOAP soldier with three goals (kill target, take cover, heal) scored by utility considerations, and print which goal and plan it chooses in three situations.
