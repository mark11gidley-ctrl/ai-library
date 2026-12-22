# Chapter 10: Squads, formations and crowds


Groups of characters should look like groups, not like individuals who happen to be near each other. A flock wheels together, a squad moves in formation and splits up to flank, a crowd streams through a plaza without collisions. This chapter builds Reynolds' flocking rules, slot-based formations that follow a leader, and a squad that assigns roles and cover points together. It closes with how large crowds are handled.

## 10.1 Two ways to coordinate

There are two broad approaches to group behaviour, and real games use both.

- **Emergent coordination**: each member follows simple local rules about its neighbours, and group behaviour arises from the interactions. Flocking is the classic example. It is cheap, scales to hundreds of agents and looks organic, but nobody is in charge, so it cannot carry out a plan.
- **Explicit coordination**: a group-level controller, a squad leader or a squad manager, makes decisions for the group and hands members roles and destinations. It can carry out tactics, such as suppress and flank, but costs more and must be designed carefully so members still behave sensibly as individuals.

A common architecture is layered: a squad manager decides what the squad does and gives each member an order, each member's own behavior tree or utility system carries out the order, and steering with separation keeps members from colliding.

## 10.2 Flocking

Craig Reynolds' "boids" model (Reynolds 1987) produces convincing flocks, schools and herds from three rules, each applied using only the neighbours within a small radius:

1. **Separation**: steer away from neighbours that are too close.
2. **Alignment**: steer toward the average heading of neighbours.
3. **Cohesion**: steer toward the average position of neighbours.

Each rule is a steering behaviour from Chapter 2, and the three are blended with weights.

```python
# file: boids.py
"""Reynolds' flocking: separation, alignment and cohesion."""
import random
from vec import Vec2
from steering import Agent, steer_toward, weighted_sum


def neighbours_of(boid, flock, radius):
    return [b for b in flock if b is not boid and b.pos.dist(boid.pos) < radius]


def flock_forces(boid, flock, radius=4.0, weights=(1.5, 1.0, 1.0)):
    w_sep, w_ali, w_coh = weights
    near = neighbours_of(boid, flock, radius)
    if not near:
        return Vec2()
    sep = Vec2()
    for b in near:
        offset = boid.pos - b.pos
        d = offset.length()
        if d < radius / 2:
            sep = sep + offset.normalized() * ((radius / 2 - d) / (radius / 2))
    sep = sep.normalized() * boid.max_speed
    avg_vel = sum((b.vel for b in near), Vec2()) / len(near)
    centre = sum((b.pos for b in near), Vec2()) / len(near)
    alignment = steer_toward(boid, avg_vel.normalized() * boid.max_speed)
    cohesion = steer_toward(boid, (centre - boid.pos).normalized() * boid.max_speed)
    separation = steer_toward(boid, sep) if sep.length() > 0 else Vec2()
    return weighted_sum(boid, [(w_sep, separation), (w_ali, alignment), (w_coh, cohesion)])


def make_flock(n, seed=0, size=12.0):
    rng = random.Random(seed)
    return [Agent(Vec2(rng.uniform(0, size), rng.uniform(0, size)),
                  vel=Vec2(rng.uniform(-1, 1), rng.uniform(-1, 1)),
                  max_speed=2.0, max_force=3.0) for _ in range(n)]


def order(flock):
    """1.0 when every boid heads the same way, near 0 when headings are random."""
    total = sum((b.vel.normalized() for b in flock), Vec2())
    return total.length() / len(flock)
```

The `order` function measures how aligned the flock is: the length of the average of all headings, which is 1.0 when every boid flies the same way and near zero when headings are random. This listing runs thirty boids with different combinations of rules.

```python
# flocking_demo.py
import itertools
from boids import make_flock, flock_forces, order

for label, weights in [("separation only", (1.5, 0.0, 0.0)),
                       ("separation + cohesion", (1.5, 0.0, 1.0)),
                       ("all three rules", (1.5, 1.0, 1.0))]:
    flock = make_flock(30, seed=2)
    history = []
    for step in range(200):
        forces = [flock_forces(b, flock, weights=weights) for b in flock]
        for b, f in zip(flock, forces):
            b.update(f, 0.1)
        if step % 50 == 49:
            history.append(order(flock))
    gap = min(a.pos.dist(b.pos) for a, b in itertools.combinations(flock, 2))
    trend = "  ".join(f"{o:.2f}" for o in history)
    print(f"{label:<22} order after 5,10,15,20 s: {trend}   closest pair {gap:.2f}")
```

Output:

```text
separation only        order after 5,10,15,20 s: 0.17  0.17  0.17  0.17   closest pair 2.30
separation + cohesion  order after 5,10,15,20 s: 0.24  0.61  0.36  0.42   closest pair 1.88
all three rules        order after 5,10,15,20 s: 0.87  0.90  0.96  0.89   closest pair 1.93
```

Separation alone spreads the boids apart, but they never organise: order stays low. Adding cohesion pulls them into clumps that still mill about. With alignment as well, the flock organises within five seconds and stays organised, while separation keeps every pair apart. No boid knows about the flock as a whole; the order is emergent.

Flocking is widely used for birds, fish, bats, swarms of small enemies and herds of animals in open-world games. It combines naturally with other behaviours: add a seek toward a goal for a migrating herd, or flee from a predator, and the flock carries out the motion as a group.

## 10.3 Formations

Soldiers, cavalry and escorts move in **formations**. The standard technique is **slot-based**: a formation is a list of slots defined relative to a leader, such as "two metres behind and two metres to the left". Each frame, the slots are transformed into world positions using the leader's position and heading, each member is assigned a slot, and each member steers to arrive at its slot. The leader can be a real character or an invisible anchor point that follows the path.

```python
# file: formation.py
"""Slot-based formations that follow a leader's position and heading."""
from vec import Vec2

# Slots in the leader's frame: x is forward, y is to the left.
WEDGE = [Vec2(-2, 2), Vec2(-2, -2), Vec2(-4, 4), Vec2(-4, -4)]
COLUMN = [Vec2(-2, 0), Vec2(-4, 0), Vec2(-6, 0), Vec2(-8, 0)]
LINE = [Vec2(0, 2), Vec2(0, -2), Vec2(0, 4), Vec2(0, -4)]


def slot_positions(leader_pos, leader_heading, slots):
    fwd = leader_heading.normalized()
    left = fwd.perp()
    return [leader_pos + fwd * s.x + left * s.y for s in slots]


def assign_slots(members, targets):
    """Greedy assignment: repeatedly give the closest remaining (member, slot) pair.
    Good enough for small squads; use the Hungarian algorithm for an optimum."""
    pairs = sorted(((m.pos.dist(t), i, j) for i, m in enumerate(members)
                    for j, t in enumerate(targets)))
    taken_m, taken_t, result = set(), set(), {}
    for _, i, j in pairs:
        if i not in taken_m and j not in taken_t:
            result[i] = j
            taken_m.add(i)
            taken_t.add(j)
    return result
```

In this listing a leader walks to a waypoint with four followers in a wedge, then switches to a column for the next leg. The map is drawn with y increasing upward; `L` is the leader.

```python
# formation_demo.py
from vec import Vec2
from steering import Agent, arrive
from formation import WEDGE, COLUMN, slot_positions, assign_slots

def draw(leader, members, w=34, h=13):
    grid = [["."] * w for _ in range(h)]
    for i, m in enumerate(members):
        x, y = round(m.pos.x), round(m.pos.y)
        if 0 <= x < w and 0 <= y < h:
            grid[y][x] = str(i + 1)
    grid[round(leader.pos.y)][round(leader.pos.x)] = "L"
    return "\n".join("".join(r) for r in reversed(grid))

leader = Agent(Vec2(4, 6), vel=Vec2(1, 0), max_speed=1.5)
members = [Agent(Vec2(1, 1 + 3 * i), max_speed=3.0) for i in range(4)]
plan = [(WEDGE, Vec2(16, 6)), (COLUMN, Vec2(28, 6))]
for shape, waypoint in plan:
    for _ in range(130):
        leader.update(arrive(leader, waypoint), 0.1)
        targets = slot_positions(leader.pos, leader.heading, shape)
        for i, j in assign_slots(members, targets).items():
            members[i].update(arrive(members[i], targets[j], slow_radius=2.0), 0.1)
    worst = max(min(m.pos.dist(t) for m in members) for t in targets)
    name = "wedge" if shape is WEDGE else "column"
    print(f"{name} around the leader at {leader.pos}, every slot filled within {worst:.2f} m:")
    print(draw(leader, members))
```

Output:

```text
wedge around the leader at (15.94, 6.00), every slot filled within 0.03 m:
..................................
..................................
............4.....................
..................................
..............3...................
..................................
................L.................
..................................
..............2...................
..................................
............1.....................
..................................
..................................
column around the leader at (27.93, 6.00), every slot filled within 0.03 m:
..................................
..................................
..................................
..................................
..................................
..................................
....................1.4.3.2.L.....
..................................
..................................
..................................
..................................
..................................
..................................
```

The followers hold the wedge and then reform into a column. Notice that the members reached different slots in the column than their numbers suggest: the assignment step re-matches members to slots each frame by distance, so whoever is closest to a slot takes it. That avoids members crossing through each other when the shape changes. The greedy assignment used here is adequate for small squads; for larger groups the Hungarian algorithm gives the minimum total distance.

Practical formation systems add several refinements:

- **Leader speed limits.** The leader must move slower than the followers' maximum speed, or followers can never catch up to their slots. The demo leader moves at half the followers' speed.
- **Slot validity.** A slot inside a wall is unreachable. Check slots against the navigation mesh and move or drop invalid ones; formations should squeeze through doorways, typically by switching to a column, and spread out again in open ground.
- **Scalable formations.** Define formations as patterns that work for any number of members, such as "rows of four behind the leader", so that losses and reinforcements do not break the shape.
- **Loose formations.** Real soldiers do not hold perfect geometry. Adding a little lag and noise, and letting members break formation to take cover, looks more natural.

## 10.4 Squad tactics

Tactical squads go beyond moving together. Typical squad behaviours include:

- **Bounding overwatch**: half the squad moves while the other half covers, then they swap.
- **Suppress and flank**: some members pin the enemy with fire while others move around to a side.
- **Covering fire for a teammate** who is reloading or advancing.
- **Spreading out** so a single grenade cannot hit everyone.

A **squad manager** implements these by choosing a tactic and then solving an assignment problem: which member takes which role, and which position. The positions come from the cover-point scoring of Chapter 7; the assignment maximises the total score across the squad, so that the squad's choice is better than each member choosing greedily. Here three soldiers with fixed roles choose among five cover points. The suppressor must be able to see the enemy and should not be too close; flankers want to attack from a different angle than the squad's starting position; everyone prefers shorter moves.

```python
# squad_cover.py
import itertools, math

enemy = (20, 10)
squad = {"Ada": (2, 9), "Ben": (3, 12), "Cy": (2, 6)}
# Candidate cover points: position and whether it can see the enemy.
cover = {"crate": ((10, 10), True), "wall": ((8, 14), True), "car": ((14, 3), True),
         "ruin": ((17, 17), True), "ditch": ((6, 7), False)}
roles = {"Ada": "suppress", "Ben": "flank", "Cy": "flank"}

def bearing(p):                      # direction from the enemy to a point, in degrees
    return math.degrees(math.atan2(p[1] - enemy[1], p[0] - enemy[0]))

def score(member, point_name):
    (pos, sees) = cover[point_name]
    travel = math.dist(squad[member], pos)
    s = -0.2 * travel                                    # shorter moves are better
    if roles[member] == "suppress":
        s += 3.0 if sees else -10.0                      # must see the enemy
        s += 1.0 if math.dist(pos, enemy) > 8 else 0.0   # and not be too close
    else:
        # flankers want to attack from a different angle than the squad's start
        angle = abs((bearing(pos) - bearing((2, 9)) + 180) % 360 - 180)
        s += 4.0 * min(angle, 90) / 90
    return s

best = max(itertools.permutations(cover, len(squad)),
           key=lambda pts: sum(score(m, p) for m, p in zip(squad, pts)))
for member, point in zip(squad, best):
    pos = cover[point][0]
    print(f"{member:<4} {roles[member]:<9} -> {point:<6} at {pos}, score {score(member, point):5.2f}")
```

Output:

```text
Ada  suppress  -> wall   at (8, 14), score  2.44
Ben  flank     -> ruin   at (17, 17), score  0.14
Cy   flank     -> car    at (14, 3), score -0.42
```

The suppressor takes the wall, which sees the enemy from a safe distance. The two flankers go to opposite sides, one to the ruin on one side and one to the car on the other, so the enemy is attacked from three directions at once. Because the squad is scored as a whole, the two flankers do not both pick the same good flanking spot. Trying every permutation is fine for a squad of three or four and five candidates; larger problems use the Hungarian algorithm or a greedy method with priority by role.

Two details make squads read well to the player. First, **communication**: members announce their roles ("Moving up!", "Covering!", "Flanking left!"), which shows the player the tactic as it happens. *F.E.A.R.*'s soldiers are the well-known example, and Orkin described how squad-level orders and barks made the soldiers seem far more coordinated than the underlying system was (Orkin 2006). Second, **fallbacks**: if a member cannot reach its position, the squad manager must notice and reassign, or the plan silently fails.

## 10.5 Crowds

Crowds raise two problems that small groups do not: scale and collisions. Hundreds of pedestrians crossing a square cannot each run A\*, and simple separation cannot prevent jams when people walk toward each other.

For navigation at scale, the tools from Chapter 4 apply: flow fields when many agents share destinations, and hierarchical paths with caching otherwise. Continuum crowds (Treuille, Cooper and Popović 2006) go further and treat the crowd as a fluid, computing a single dynamic potential field per group that accounts for density and so routes people around congestion.

For local collision avoidance, **velocity obstacle** methods are the standard. A velocity obstacle is the set of velocities that would cause a collision with a given neighbour within a time horizon. Reciprocal Velocity Obstacles (van den Berg, Lin and Manocha 2008) assume that each agent will do half the work of avoiding each collision, which removes the oscillations of naive avoidance, where two people step the same way repeatedly. ORCA (van den Berg et al. 2011) turns the problem into a small linear program per agent and is fast enough for thousands of agents. Open-source implementations such as RVO2 exist, and most engines' crowd systems use a related method; Recast and Detour include a crowd module built on these ideas.

For believability, crowds also need variety: different walking speeds, small groups of friends who walk together, people who stop to look in shop windows. These come from simple per-agent parameters and small behaviour trees rather than from the avoidance algorithm.

## 10.6 Common mistakes

- **Leaders faster than followers.** Followers never reach their slots and trail behind.
- **Fixed slot assignment.** Members cross through each other when the shape changes. Reassign by distance.
- **Greedy individual choices.** Members each pick the best cover point and pile into the same one. Assign as a squad.
- **Silent tactics.** Coordination the player cannot see or hear is wasted. Announce roles.
- **Separation for dense crowds.** Separation alone causes jams and jitter in head-on flows. Use velocity-obstacle avoidance.

## 10.7 Summary

Groups are coordinated either emergently, through local rules, or explicitly, through a group-level controller, and real games layer both. Flocking blends separation, alignment and cohesion to produce organised flocks from purely local information. Slot-based formations place slots relative to a leader and reassign members by distance, with leaders slower than followers and slots checked against the level. Squad managers choose tactics and assign roles and positions to maximise the squad's total score, and announce them so the player can see the coordination. Crowds use flow fields or continuum methods for navigation and velocity-obstacle methods such as RVO and ORCA for collision avoidance.

## 10.8 Exercises

1. Add a predator to the flocking demo: an agent that pursues the nearest boid, with each boid fleeing the predator when within six metres. Measure the order of the flock before and after the predator appears.
2. Change the flocking radius from 4 to 2 and then to 8. How does the flock's order and shape change?
3. Write a `LINE` to `COLUMN` transition for the formation demo when the leader passes through a doorway at x = 20, and back to a line after it. Represent the doorway as two wall points and check that no member crosses a wall.
4. Replace `assign_slots` with an optimal assignment by trying every permutation (fine for four members), and compare the total distance with the greedy method for ten random starting positions.
5. Extend the squad cover example with a "grenadier" role who wants to be within 15 metres of the enemy and must not share a position with the suppressor. Which positions does the squad choose now?
6. Implement a simple version of reciprocal avoidance for two agents walking head-on: each agent computes the time to closest approach and, if a collision is predicted within two seconds, steers half of the needed sideways offset to its own right. Compare it with separation alone.
