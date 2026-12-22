# Chapter 9: Perception, sensing and memory


Perception decides what each character knows. A guard should react to what it could plausibly see and hear, not to the player's true position in the game's memory, and it should remember what it perceived after the player slips out of view. This chapter builds sight with a view cone and line of sight, hearing that travels around walls, and an awareness model with a suspicion meter and a last known position. These are the systems stealth games are built on, and every combat game needs a version of them.

## 9.1 Why characters should not read the truth

Chapter 1 introduced the difference between the game's state and an agent's knowledge. It matters most in perception. A character that reacts to the player's true position, even through walls, makes the game feel unfair, and the player cannot use the systems that make games interesting: hiding, distracting, flanking, ambushing. A character that reacts only to what it perceives, and remembers it imperfectly, gives the player something to play against.

There is also a performance reason. Perception is where a character's view of the world is filtered down to a few facts: "I can see an enemy at this position", "I heard a gunshot over there". The decision layer then works with those facts instead of querying the world freely, which keeps it simpler and cheaper.

## 9.2 Sight: cones, range and line of sight

Most games model sight with three tests, cheapest first so that most candidates are rejected early.

1. **Range**: is the target within the view distance?
2. **Cone**: is the angle between the character's facing and the direction to the target within half the field of view?
3. **Line of sight**: does a ray from the eyes to the target hit nothing that blocks vision?

The first two are a few multiplications. The third is a raycast against level geometry, which is expensive, so it comes last, and games often cast to two or three points on the target (head, chest, feet) to handle partial cover.

Real vision is not all-or-nothing, and good stealth games do not treat it that way. The function below returns a **visibility strength** between zero and one instead of a yes or no: strongest close up and in the centre of the cone, weaker at long range and in peripheral vision. Lighting, the target's posture (crouching, prone) and movement speed are common further factors; a crouching player in shadow at the edge of the cone may take many seconds to notice.

```python
# file: senses.py
"""Sight, hearing and memory for grid-based agents."""
import math
from collections import deque


def clear_line(grid, a, b):
    """True if no wall cell lies on the straight line between cell centres."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0)) * 3
    for i in range(1, n):
        t = i / n
        cell = (round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t))
        if not grid.passable(cell):
            return False
    return True


def can_see(grid, eye, facing, target, fov_degrees=90, view_range=10):
    """Return a visibility strength in [0, 1]: 0 if outside the cone, out of
    range or blocked; otherwise stronger when closer and nearer the centre."""
    dx, dy = target[0] - eye[0], target[1] - eye[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return 1.0
    if dist > view_range:
        return 0.0
    cos_angle = (dx * facing[0] + dy * facing[1]) / (dist * math.hypot(*facing))
    angle = math.degrees(math.acos(max(-1.0, min(1.0, cos_angle))))
    if angle > fov_degrees / 2 or not clear_line(grid, eye, target):
        return 0.0
    distance_factor = 1.0 - dist / view_range
    centre_factor = 1.0 - 0.5 * angle / (fov_degrees / 2)   # peripheral vision is weaker
    return distance_factor * centre_factor


def sound_reach(grid, source, loudness):
    """Spread a sound through open cells: each step along a path costs 1 of
    loudness. Returns {cell: remaining loudness}. Walls block; sound goes round."""
    reach = {source: float(loudness)}
    queue = deque([source])
    while queue:
        cell = queue.popleft()
        for nxt in grid.neighbours(cell):
            level = reach[cell] - grid.cost(cell, nxt)
            if level > 0 and level > reach.get(nxt, 0.0):
                reach[nxt] = level
                queue.append(nxt)
    return reach


class Awareness:
    """A suspicion meter plus memory of where the target was last perceived."""
    UNAWARE, SUSPICIOUS, ALERTED = "unaware", "suspicious", "alerted"

    def __init__(self, fill_rate=1.2, drain_rate=0.15):
        self.suspicion = 0.0                 # 0..1
        self.fill_rate, self.drain_rate = fill_rate, drain_rate
        self.last_known = None
        self.last_seen_time = None

    @property
    def level(self):
        if self.suspicion >= 1.0:
            return self.ALERTED
        return self.SUSPICIOUS if self.suspicion >= 0.3 else self.UNAWARE

    def update(self, strength, target_pos, now, dt):
        if strength > 0:
            self.suspicion = min(1.0, self.suspicion + self.fill_rate * strength * dt)
            self.last_known, self.last_seen_time = target_pos, now
        elif self.level != self.ALERTED or now - self.last_seen_time > 4.0:
            self.suspicion = max(0.0, self.suspicion - self.drain_rate * dt)

    def hear(self, loudness_heard, source, now):
        if loudness_heard > 0:
            self.suspicion = min(1.0, self.suspicion + 0.08 * loudness_heard)
            if self.last_known is None or self.level != self.ALERTED:
                self.last_known, self.last_seen_time = source, now
```

## 9.3 Awareness: suspicion, not a switch

If a guard sees the player for a single frame at the edge of its vision and instantly attacks, the player feels cheated. Stealth games therefore use an **awareness meter**, often shown to the player as a filling icon above the guard's head. Visibility fills the meter at a rate proportional to its strength; not seeing the player drains it slowly. Thresholds turn the number into states: unaware, suspicious (the guard looks around, says "Who's there?", maybe walks over), and alerted (full combat). This gives the player a window to react, which is what makes being spotted exciting rather than frustrating.

The `Awareness` class also keeps **memory**: the position where the target was last perceived and when. When the player breaks line of sight, an alerted guard does not lose track instantly; it keeps the **last known position** and searches there. Only after several seconds without new information does suspicion begin to drain.

In this scene, a guard stands in the left part of a room facing east. The player creeps along the bottom wall behind a block, steps into view, runs east and hides behind a pillar on the right.

```python
# stealth_scene.py
from grid import Grid
from senses import can_see, Awareness

LEVEL = """
####################
#..................#
#..G...........#...#
#..............#...#
#.......####...#...#
#..................#
####################
"""
grid = Grid(LEVEL)
guard_pos, facing = grid.find("G"), (1, 0)        # looking east
# The player sneaks along the bottom wall, steps into view, runs east and
# hides behind the pillar on the right, then waits there.
route = ([(x, 5) for x in range(12, 6, -1)] + [(7, 4), (7, 3)] +
         [(x, 3) for x in range(8, 17, 2)] + [(17, 3)] * 8)
awareness = Awareness()
for t, pos in enumerate(route):
    strength = can_see(grid, guard_pos, facing, pos)
    awareness.update(strength, pos, now=float(t), dt=1.0)
    print(f"t={t:2} player at {pos}  seen={strength:.2f}  "
          f"suspicion={awareness.suspicion:.2f}  {awareness.level:<10} last known {awareness.last_known}")
```

Output:

```text
t= 0 player at (12, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 1 player at (11, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 2 player at (10, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 3 player at (9, 5)  seen=0.00  suspicion=0.00  unaware    last known None
t= 4 player at (8, 5)  seen=0.27  suspicion=0.33  suspicious last known (8, 5)
t= 5 player at (7, 5)  seen=0.30  suspicion=0.68  suspicious last known (7, 5)
t= 6 player at (7, 4)  seen=0.39  suspicion=1.00  alerted    last known (7, 4)
t= 7 player at (7, 3)  seen=0.50  suspicion=1.00  alerted    last known (7, 3)
t= 8 player at (8, 3)  seen=0.43  suspicion=1.00  alerted    last known (8, 3)
t= 9 player at (10, 3)  seen=0.27  suspicion=1.00  alerted    last known (10, 3)
t=10 player at (12, 3)  seen=0.09  suspicion=1.00  alerted    last known (12, 3)
t=11 player at (14, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=12 player at (16, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=13 player at (17, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=14 player at (17, 3)  seen=0.00  suspicion=1.00  alerted    last known (12, 3)
t=15 player at (17, 3)  seen=0.00  suspicion=0.85  suspicious last known (12, 3)
t=16 player at (17, 3)  seen=0.00  suspicion=0.70  suspicious last known (12, 3)
t=17 player at (17, 3)  seen=0.00  suspicion=0.55  suspicious last known (12, 3)
t=18 player at (17, 3)  seen=0.00  suspicion=0.40  suspicious last known (12, 3)
t=19 player at (17, 3)  seen=0.00  suspicion=0.25  unaware    last known (12, 3)
t=20 player at (17, 3)  seen=0.00  suspicion=0.10  unaware    last known (12, 3)
```

The log shows every part of the model. While the block hides the player, nothing happens. Stepping into the edge of the cone at eight cells away, the player only makes the guard suspicious; a couple more seconds of exposure, closer and nearer the centre of view, bring it to alerted. When the player passes out of range and behind the pillar, the guard's knowledge freezes at (12, 3), the last place it saw the player, even though the player is at (17, 3). It stays alerted for four seconds, then suspicion drains back through suspicious to unaware. A behavior tree reading this awareness would chase, then search around (12, 3), then return to patrol, and the player who hid well is rewarded.

## 9.4 Hearing: sound travels around corners

Sound should not pass through walls the way a straight-line distance check suggests. A gunshot in the next room should be heard by a guard down the corridor, through the open door, before a guard on the other side of a thick wall that is closer as the crow flies. *Thief: The Dark Project* was an influential early example of propagating sound through the level's room structure so that guards heard what a person in their position would (Leonard 2003).

The `sound_reach` function spreads a sound through open cells from its source, losing loudness with each unit of path length, and stops where the loudness runs out. A guard hears the sound at whatever loudness reaches its cell. This listing places a noise in a room with two guards: guard A is closer in a straight line but on the far side of a wall, and guard B is farther away but has an open path.

```python
# hearing_demo.py
import math
from grid import Grid
from senses import sound_reach

LEVEL = """
###############
#.....#.......#
#...A.#..N....#
#.....#.......#
#.....#####.###
#.............#
#............B#
###############
"""
grid = Grid(LEVEL)
noise = grid.find("N")
for loudness in (7, 14):
    heard = sound_reach(grid, noise, loudness)
    print(f"a noise of loudness {loudness} at {noise}:")
    for name in "AB":
        pos = grid.find(name)
        straight = math.dist(pos, noise)
        level = heard.get(pos, 0.0)
        verdict = f"hears it at level {level:.1f}" if level > 0 else "hears nothing"
        print(f"  guard {name} at {pos}: {straight:.1f} cells away in a straight line, {verdict}")
```

Output:

```text
a noise of loudness 7 at (9, 2):
  guard A at (4, 2): 5.0 cells away in a straight line, hears nothing
  guard B at (13, 6): 5.7 cells away in a straight line, hears it at level 0.2
a noise of loudness 14 at (9, 2):
  guard A at (4, 2): 5.0 cells away in a straight line, hears it at level 0.2
  guard B at (13, 6): 5.7 cells away in a straight line, hears it at level 7.2
```

A quiet sound reaches only guard B, whose path is short. Guard A, five cells away through the wall, hears nothing, because the sound has to travel around through the gap and along the corridor, a path more than twice as long. A louder sound reaches both, but guard B hears it far more strongly. In a real game, the heard loudness would feed the awareness meter (the `hear` method does this) and the source would become the last known position to investigate.

Computing a full propagation for every footstep would be wasteful. Games precompute distances between rooms or navigation regions, give sounds a radius and a loudness category, and check only guards inside the radius. The idea stays the same: hearing follows paths, not straight lines.

## 9.5 Stimuli and sense managers

In a real game there are many kinds of things to perceive: the player, other enemies, bodies, broken windows, footsteps, gunshots, thrown bottles. Checking every agent against every possible stimulus every frame is too slow. Engines centralise this in a **sense manager** or perception system.

- **Stimuli** register themselves with the manager: "I am a gunshot at this position, loudness 30, lasting 0.5 seconds", or "I am a visible actor, the player, at this position".
- **Agents** register sensors with properties: sight range and angle, hearing threshold.
- The manager checks only plausible pairs, using spatial partitioning and cheap tests first, **staggers** expensive tests such as raycasts across frames (each agent's sight is checked a few times per second, not every frame), and delivers **perception events** to agents.

Unreal Engine's AI Perception component and Unity's community perception packages follow this pattern, and a sense manager of this kind is described in detail in Millington's textbook (Millington 2019). The important design property is that the decision layer receives events and facts, and never queries the world directly.

## 9.6 Memory and knowledge representation

Each agent keeps a small **working memory** of perceived things. A typical record holds:

- what it is (enemy, body, noise) and its identity, if known;
- where it was last perceived and when;
- how it was perceived (seen, heard, told by a teammate);
- a **confidence** that decays with time since the last perception.

Memory makes behaviour feel intelligent with little effort. A guard that remembers where the player was last seen can search there. One that remembers a body it found can stay on high alert for the rest of the level. One that loses confidence over time can eventually return to patrol, saying "Must have been the wind", which tells the player the danger has passed. Records should also be forgotten when they become irrelevant, or memory grows without limit.

**Blackboards** extend memory to groups. A squad blackboard lets one soldier who sees the player share the position with others, who then have it as "told by a teammate" with lower confidence. Shared knowledge needs a delay and a communication act, such as a shout or a radio call: soldiers who all react the instant one of them sees the player feel like a hive mind, while soldiers who shout "Contact, by the generator!" and then react feel like a team. Chapter 10 builds on this.

## 9.7 Tuning perception for fun

Perception values are some of the most heavily tuned numbers in action and stealth games. A few principles from practice:

- **Telegraph state changes.** Every awareness level should be visible or audible to the player: a sound, an animation, a bark, an icon.
- **Be generous at range and at the edges.** Detection that is slow at the edge of the cone and fast in the centre lets players learn the system.
- **Give the player information too.** Many stealth games show the guards' view cones or a noise indicator. That is not cheating; it makes the perception model learnable.
- **Differentiate difficulty with perception.** Higher difficulties usually widen cones, speed up detection and lengthen memory rather than making enemies hit harder. Chapter 13 discusses this.
- **Avoid perfect knowledge after combat starts.** Even alerted enemies should lose track of a player who breaks line of sight and moves. Updating the last known position only on actual perception does this automatically.

## 9.8 Common mistakes

- **Reacting to the truth.** Using the player's real position after line of sight is broken makes enemies psychic.
- **Instant detection.** A binary seen or not seen test with no meter gives the player no chance to react.
- **Straight-line hearing.** Sound through walls makes stealth impossible to reason about.
- **Raycasting everything every frame.** Stagger and order tests from cheap to expensive.
- **Hive minds.** Sharing knowledge instantly between all enemies feels unfair; share it through visible communication with a delay.

## 9.9 Summary

Perception filters the world into what each agent can plausibly know. Sight checks range, then the view cone, then line of sight, and good systems return a strength rather than a yes or no. An awareness meter accumulates evidence and moves the agent between unaware, suspicious and alerted, which gives the player time to react. Memory keeps the last known position and decays over time. Hearing should follow paths around walls, not straight lines. Sense managers centralise stimuli and stagger expensive checks, and the decision layer acts only on the agent's knowledge. Perception values are design tools, tuned for readability and fairness.

## 9.10 Exercises

1. Give `can_see` a `crouching` flag on the target that halves the visibility strength. Rerun the stealth scene with the player crouched throughout. Is the player still detected?
2. Add a second guard to the stealth scene at (16, 1) facing south. Does it see the player behind the pillar? Combine the two guards' awareness so that the first guard's last known position is updated when the second sees the player, but only one second later.
3. Make `Awareness` track several targets, each with its own suspicion and last known position, and decay confidence in a position exponentially, halving every three seconds.
4. In the hearing demo, find the smallest loudness at which guard A hears the noise. Then open a door in the wall at (6, 2) and find it again.
5. Write a `SenseManager` that accepts stimulus registrations with a type, position, radius and expiry time, and returns, for a given agent, the list of stimuli inside the agent's hearing or sight range. Use it to deliver a gunshot to two guards.
