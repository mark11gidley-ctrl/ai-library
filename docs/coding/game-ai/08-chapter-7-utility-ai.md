# Chapter 7: Utility AI


Utility AI scores every option a character has, using curves that turn facts about the world into numbers between zero and one, and picks the best. There are no transitions and no fixed priorities, so behaviour emerges from the balance of many small considerations. This chapter builds a utility reasoner, shows how response curves shape personality, and covers the practical problems of combining scores and keeping decisions stable.

## 7.1 Why score options?

State machines and behavior trees encode decisions as structure: this state leads to that one, this branch outranks that one. That works when priorities are clear. It works badly when the right choice depends on how much of several things are true at once. Should a wounded soldier with half a magazine, a medkit and an enemy at twenty metres heal, reload, shoot or take cover? A behavior tree must choose an order for those branches, and whichever order you pick is wrong in some situations.

**Utility theory**, borrowed from economics, says that a rational agent assigns each option a number expressing how desirable it is and chooses the highest. Applied to games, each action gets a score computed from the current situation, and the character does the highest-scoring action. Dave Mark's book *Behavioral Mathematics for Game AI* (Mark 2009) and the GDC talks by Kevin Dill and Dave Mark (Dill and Mark 2010) codified the approach. *The Sims* is the best-known commercial example of needs-driven, score-based choice, and Mark later generalised the method as the "Infinite Axis Utility System".

## 7.2 Considerations and response curves

An action's score is built from **considerations**. Each consideration reads one input, such as health, distance to the enemy or ammunition, normalises it to the range zero to one, and passes it through a **response curve** that expresses how much that input matters.

The curve is where design happens. Take health as the input for "heal":

- A **linear** inverse curve says that each lost point of health makes healing equally more urgent.
- A **power** curve with an exponent below one rises fast and then flattens: a little damage already makes healing attractive.
- A **logistic** (S-shaped) curve stays near zero, then rises steeply around a threshold, then flattens: "ignore scratches, but heal when below about a third".

Different curves on the same inputs produce characters with different personalities. A cautious medic uses a gentle curve that heals early; a berserker uses a steep curve that only heals when nearly dead. Designers can tune behaviour by adjusting curves in a graph editor, without changing code, which is the main reason studios like utility systems.

```python
# file: utility.py
"""Utility AI: response curves, considerations and action selection."""
import math
import random


def clamp01(x):
    return max(0.0, min(1.0, x))


# Response curves map a normalised input in [0, 1] to a score in [0, 1].
def linear(slope=1.0, shift=0.0):
    return lambda x: clamp01(slope * x + shift)

def power(exponent):
    return lambda x: clamp01(x) ** exponent

def logistic(midpoint=0.5, steepness=10.0):
    return lambda x: 1.0 / (1.0 + math.exp(-steepness * (x - midpoint)))

def inverse(curve):
    return lambda x: 1.0 - curve(x)


class Consideration:
    """One reason for or against an action: an input, normalised, through a curve."""
    def __init__(self, name, read, lo, hi, curve):
        self.name, self.read, self.lo, self.hi, self.curve = name, read, lo, hi, curve

    def score(self, ctx):
        x = (self.read(ctx) - self.lo) / (self.hi - self.lo)
        return clamp01(self.curve(clamp01(x)))


class UtilityAction:
    def __init__(self, name, considerations, weight=1.0):
        self.name, self.considerations, self.weight = name, considerations, weight

    def score(self, ctx):
        """Multiply consideration scores, with a correction so that actions with
        many considerations are not punished just for having more of them."""
        n = len(self.considerations)
        total = 1.0
        for c in self.considerations:
            s = c.score(ctx)
            if n > 1:                      # compensation (after Dave Mark's IAUS)
                s = s + (1.0 - s) * (1.0 - 1.0 / n) * s
            total *= s
            if total == 0.0:
                break                      # one veto is enough
        return total * self.weight


class Reasoner:
    def __init__(self, actions, inertia=0.0, seed=None):
        self.actions = actions
        self.inertia = inertia             # bonus for the action already running
        self.current = None
        self.rng = random.Random(seed)

    def scores(self, ctx):
        out = {}
        for a in self.actions:
            s = a.score(ctx)
            if a is self.current:
                s *= 1.0 + self.inertia
            out[a.name] = s
        return out

    def choose(self, ctx, top_band=None):
        """Pick the best action; with top_band, pick at random (weighted by score)
        among actions scoring within that fraction of the best."""
        scored = sorted(((a.score(ctx) * (1.0 + self.inertia if a is self.current else 1.0), a)
                         for a in self.actions), key=lambda p: -p[0])
        best = scored[0][0]
        if top_band is not None and best > 0:
            pool = [(s, a) for s, a in scored if s >= best * (1.0 - top_band)]
            pick = self.rng.uniform(0, sum(s for s, _ in pool))
            for s, a in pool:
                pick -= s
                if pick <= 0:
                    break
            self.current = a
        else:
            self.current = scored[0][1]
        return self.current
```

## 7.3 Combining considerations

An action with several considerations needs one score. There are three common ways to combine them.

1. **Multiplication**, used here, treats each consideration as a requirement: if any consideration scores zero, the action scores zero. A heal with no medkit is impossible, whatever the health. Multiplication makes vetoes natural.
2. **Weighted average** treats considerations as votes. Nothing vetoes, which makes impossible actions score above zero unless they are filtered out first.
3. **Minimum** scores an action by its worst consideration. Simple and vetoing, but it ignores everything except the bottleneck.

Multiplication has a side effect: every consideration below one lowers the product, so an action with five considerations tends to score lower than one with two, just because it has more factors. The `score` method applies the **compensation factor** Dave Mark describes for this: each consideration's score is raised toward one by an amount that grows with the number of considerations, so that adding a mildly relevant consideration does not sink the action. A per-action **weight** then expresses importance directly, such as making "take cover" 20 percent more valuable than its considerations alone suggest.

## 7.4 Worked example: a soldier's choices

This soldier has four actions, each with two or three considerations. The listing scores all four in four situations.

```python
# soldier_utility.py
from utility import (Consideration, UtilityAction, Reasoner,
                     linear, power, logistic, inverse)

health_low = Consideration("health is low", lambda c: c["health"], 0, 100, inverse(power(0.5)))
health_ok = Consideration("health is fine", lambda c: c["health"], 0, 100, logistic(0.3, 12))
has_medkit = Consideration("has medkit", lambda c: c["medkits"], 0, 1, linear())
ammo_low = Consideration("ammo is low", lambda c: c["ammo"], 0, 30, inverse(linear()))
has_ammo = Consideration("has ammo", lambda c: c["ammo"], 0, 5, linear())
enemy_close = Consideration("enemy is close", lambda c: c["enemy_dist"], 0, 40, inverse(power(2)))
enemy_far = Consideration("enemy is far", lambda c: c["enemy_dist"], 0, 40, linear())
exposed = Consideration("exposed", lambda c: c["cover"], 0, 1, inverse(linear()))

actions = [
    UtilityAction("heal", [health_low, has_medkit]),
    UtilityAction("reload", [ammo_low, enemy_far]),
    UtilityAction("attack", [has_ammo, health_ok, enemy_close]),
    UtilityAction("take cover", [exposed, enemy_close, health_low], weight=1.2),
]
brain = Reasoner(actions)

situations = {
    "fresh, enemy near, in the open": dict(health=100, medkits=1, ammo=30, enemy_dist=8, cover=0),
    "hurt, enemy far, in cover":      dict(health=25, medkits=1, ammo=20, enemy_dist=35, cover=1),
    "hurt, no medkit, enemy near":    dict(health=25, medkits=0, ammo=20, enemy_dist=6, cover=0),
    "low ammo, enemy far":            dict(health=90, medkits=0, ammo=3, enemy_dist=30, cover=1),
}
names = [a.name for a in actions]
print(f"{'situation':<31}" + "".join(f"{n:>11}" for n in names) + "   choice")
for label, ctx in situations.items():
    s = brain.scores(ctx)
    print(f"{label:<31}" + "".join(f"{s[n]:>11.2f}" for n in names) + f"   {brain.choose(ctx).name}")
```

Output:

```text
situation                             heal     reload     attack take cover   choice
fresh, enemy near, in the open        0.00       0.00       0.99       0.00   attack
hurt, enemy far, in cover             0.62       0.41       0.18       0.00   heal
hurt, no medkit, enemy near           0.00       0.10       0.50       0.79   take cover
low ammo, enemy far                   0.00       0.80       0.46       0.00   reload
```

Each row is a different decision, and none of it was written as a rule. A healthy soldier near an enemy in the open attacks. A hurt soldier in cover with the enemy far away heals, and reload comes second. A hurt soldier with no medkit near an enemy takes cover; attacking is still possible but scores lower. A healthy soldier with three rounds and a distant enemy reloads.

The first row shows a property of multiplication worth noticing: "take cover" scores zero for a soldier at full health, because its "health is low" consideration is zero and vetoes it. Whether that is right is a design question. If healthy soldiers should also seek cover when exposed, change the curve so that full health scores a little above zero, or move health out of that action. The scores make the question visible, which is half the value of the method.

## 7.5 Choosing among scores

Always picking the highest score gives consistent, predictable behaviour, which is good for readability and testing. It also makes characters identical: ten soldiers in the same situation do exactly the same thing. Two refinements are common.

- **Weighted random from the top band.** Take every action scoring within, say, 10 percent of the best, and choose among them at random in proportion to score. Characters vary but never do anything clearly worse than the best. `Reasoner.choose(ctx, top_band=0.1)` does this.
- **Buckets or tiers.** Group actions into priority buckets, such as emergency, combat and idle, and only score the highest bucket that has any valid action. This restores hard priorities where they are needed, such as never ignoring a grenade at your feet, without giving up scoring within a bucket.

## 7.6 Stability: inertia and commitment

Utility systems re-score every option on every decision tick. When two actions have similar scores, small changes in the inputs can flip the choice back and forth, and the character twitches between behaviours. The fix is **inertia**: give the action already running a bonus, so that a new action must be clearly better to take over. This listing shows two actions whose scores cross repeatedly as an enemy's distance wanders around the crossover point, with and without a 25 percent bonus.

```python
# inertia_demo.py
import math, random
from utility import Consideration, UtilityAction, Reasoner, linear, inverse

# Two options whose scores cross back and forth as the enemy drifts around 20 m.
close = Consideration("enemy close", lambda c: c["dist"], 0, 40, inverse(linear()))
far = Consideration("enemy far", lambda c: c["dist"], 0, 40, linear())
actions = [UtilityAction("melee", [close]), UtilityAction("shoot", [far])]

rng = random.Random(4)
distances = [20 + 3 * math.sin(t / 6) + rng.uniform(-1.5, 1.5) for t in range(60)]

for inertia in (0.0, 0.25):
    brain = Reasoner(actions, inertia=inertia)
    picks = [brain.choose({"dist": d}).name for d in distances]
    switches = sum(a != b for a, b in zip(picks, picks[1:]))
    line = "".join("M" if p == "melee" else "s" for p in picks)
    print(f"inertia {inertia:.2f}: {switches:2} switches  {line}")
```

Output:

```text
inertia 0.00:  8 switches  MMsssssssssssssssssMMMMMMMMMMMMMMMMMsMsssssssssssssssssMsMMM
inertia 0.25:  3 switches  MMMMMMsssssssssssssssssssMMMMMMMMMMMMMMMMMssssssssssssssssss
```

Without inertia the character switches eight times in sixty ticks, often for a single tick; with it, three switches, each a real change of situation. Other stability techniques include a minimum time before an action can be replaced, and letting actions declare themselves uninterruptible during critical moments, such as the middle of a melee swing.

## 7.7 Targets and positions: scoring more than actions

Utility thinking is most valuable for questions with many candidates. Which enemy to shoot? Score each target by distance, threat, health and line of sight. Which cover point to use? Score each candidate by protection from known enemies, distance from the character, distance from allies and whether it flanks the enemy. The structure is the same: considerations per candidate, a combined score, the best one wins.

Engines provide tools built on this idea. Unreal Engine's Environment Query System generates candidate points around a character, filters them by tests such as visibility and path length, scores the rest, and returns the best, so that a behavior tree action can ask "find me cover" and receive a point. Mixing structures in this way, a behavior tree for "what kind of thing to do" and utility scoring for "which one exactly", is one of the most common designs in modern games.

## 7.8 Strengths and weaknesses

Utility AI is good at:

- weighing many factors at once, producing nuanced, situation-appropriate choices;
- adding new actions without rewiring anything: each action is self-contained;
- expressing personality through curves and weights that designers can tune.

It is weaker at:

- **sequences**: scoring picks one action at a time; multi-step plans need a planner or a sequence inside the action;
- **predictability for designers**: "why did it heal instead of shoot?" needs tools that show every score, or tuning becomes guesswork;
- **tuning effort**: many curves interact, and a change to one can alter decisions far away. Scenario tests such as the table above are essential.

## 7.9 Common mistakes

- **Unnormalised inputs.** Feeding raw distances or health values into curves without mapping them to zero to one makes curves meaningless.
- **Forgetting vetoes with averages.** Averaged scores let impossible actions win.
- **No inertia.** Characters twitch between two similar options.
- **Tuning without a scenario table.** Write the situations down and check the choices after every change.
- **Scoring sequences.** If the right answer is "reload, then advance, then throw a grenade", that is a plan, not a score.

## 7.10 Summary

Utility AI gives each option a score built from considerations, each mapping one normalised input through a response curve, and chooses the best option. Curves express how much each factor matters and give characters personality. Multiplying considerations makes vetoes natural; a compensation factor stops actions with many considerations being penalised for it. Weighted random choice among the top scores adds variety, buckets restore hard priorities, and inertia keeps choices stable. Utility scoring is especially effective for choosing targets and positions, often inside a behavior tree.

## 7.11 Exercises

1. Make "take cover" possible at full health by changing its health consideration so that full health scores 0.3 instead of zero. Which rows of the table change?
2. Add an action "throw grenade" with considerations for grenade count, enemies clustered (an input from 0 to 5) and distance between 10 and 30 metres. Add a situation where it should win and confirm that it does.
3. Create two personalities, "cautious" and "reckless", by changing only curves and weights, and print the table for both.
4. Use `choose(ctx, top_band=0.15)` with a fixed seed to pick an action for ten identical soldiers in the "hurt, enemy far, in cover" situation. How many choose each action?
5. Write a cover-point scorer: given a soldier position, an enemy position and a list of candidate points each with a flag for whether it blocks the enemy's line of sight, score each by protection, distance from the soldier (closer is better, up to 15 metres) and distance from the enemy (not closer than 5 metres). Return the best.
6. Implement buckets: give each action a bucket number and change `Reasoner.choose` so that it only considers the highest bucket containing an action with a score above 0.05.
