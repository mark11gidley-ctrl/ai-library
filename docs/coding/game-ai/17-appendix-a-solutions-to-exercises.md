# Appendix A: Solutions to exercises


These solutions explain the reasoning and give the key code. Where an exercise asks you to run an experiment, the solution describes what you should see and why; your exact numbers may differ if you change seeds. Complete programs are given for a selection of exercises, and they were run like every other listing.

## Chapter 1

**1.** Example, the guards in a stealth game. Movement: navmesh paths between patrol points, steering with arrive at each point. Decision-making: a state machine or behavior tree with patrol, investigate, search and combat. Strategy: an alert system shared by all guards in an area, which raises everyone's alert level after a body is found. Many single-player games have only a light strategy layer of this kind.
**2.** A limited view cone, so the player can sneak behind; a suspicion meter, so being glimpsed gives time to react; and giving up the search after a while, so hiding is rewarded. Each turns a guard's weakness into a tool the player can use.
**3.** Deciding every frame costs 200 × 0.05 = 10 milliseconds, five times the budget, so no. Movement for all 200 costs 0.8 milliseconds per frame. That leaves 1.2 milliseconds, enough for 24 decisions per frame. If each villager decides every 10 frames (six times a second), that is 20 decisions per frame, which fits. Stagger them so that villager i decides on frames where frame number mod 10 equals i mod 10.
**4.** The game's state is the truth: the player is crouched behind crate 12. The guard's knowledge model says the player was last seen running toward the crates nine seconds ago. The guard should search near the crates, not walk straight to crate 12.
**5.** Smarter in what situation, against which player skill, and in what way should players notice it (flanking, using cover, communicating)? What should the player be able to do to beat them? Which current behaviour looks dumb, and can you show me a recording?

## Chapter 2

**1.** Add `max_turn_rate` and, in `update`, rotate the heading toward the velocity's direction by at most `max_turn_rate * dt` using the angle between them (from `atan2` of the cross and dot products). With a very low turn rate, arrive overshoots and circles the target, because the agent cannot point at the target quickly enough to brake along the right line; the fix is to slow down before turning, for example by scaling the desired speed by how well the heading matches the desired direction.
**2.** Predict both agents' future positions with the same look-ahead (the time to reach the current midpoint at full speed), take the midpoint of the predictions, and return `arrive(agent, midpoint)`.
**3.** A solution:

```python
# path_following_solution.py
# Solution 2.3: path following with arrive on the last waypoint.
from vec import Vec2
from steering import Agent, seek, arrive

def follow(agent, waypoints, state, switch_radius=0.8):
    i = state["index"]
    if i < len(waypoints) - 1 and agent.pos.dist(waypoints[i]) < switch_radius:
        state["index"] = i = i + 1
    return arrive(agent, waypoints[i]) if i == len(waypoints) - 1 else seek(agent, waypoints[i])

square = [Vec2(5, 0), Vec2(5, 5), Vec2(0, 5), Vec2(0, 0)]
agent, state = Agent(Vec2(0, 0)), {"index": 0}
visited = []
for step in range(150):
    agent.update(follow(agent, square, state), 0.1)
    if state["index"] not in visited:
        visited.append(state["index"])
print("waypoints reached in order:", visited)
x, y = (round(v, 2) + 0.0 for v in (agent.pos.x, agent.pos.y))   # + 0.0 turns -0.0 into 0.0
print(f"final position ({x:.2f}, {y:.2f}), distance from start {agent.pos.length():.2f}")
```

Output:

```text
waypoints reached in order: [0, 1, 2, 3]
final position (0.00, 0.00), distance from start 0.00
```

**4.** With weight 0.5, the goal force outweighs avoidance near the obstacles, and the agent clips the first obstacle (its closest approach becomes negative). With `prioritized([avoid, arrive])`, avoidance takes the whole force budget whenever it is active, and the agent clears the obstacles regardless of the goal's strength, at the cost of a slightly longer, more angular path.
**5.** For each obstacle with centre c and radius r, the hiding point is c + (c − threat).normalized() × (r + agent radius + a small margin). Choose the hiding point with the smallest distance from the agent and arrive at it.
**6.** Key cells by `(int(x // r), int(y // r))`. For each agent, check only the nine cells around its own. Results are identical because no neighbour within r can be outside those cells. With 500 agents, the pairwise version does about 125,000 distance checks per frame and the hashed version a few thousand, so expect a speed-up of one to two orders of magnitude, depending on density.

## Chapter 3

**1.** The cost stays at 27.31, but the drawn path now cuts across the corner of the mud. With mud as cheap as floor there are several equally short routes, and A\* returns whichever it reaches first. That is why the edge route was chosen before: it ties on length, and any extra cost for mud breaks the tie in its favour.
**2.** Without diagonals the path cost rises from 27.31 to 32.0. A\* with Manhattan distance expands 83 cells against Dijkstra's 132, so the heuristic still saves about a third of the work, less than octile distance saved in eight directions because the walls force more detours that Manhattan distance cannot foresee. Both find the same cost.
**3.** A solution:

```python
# regions_solution.py
# Solution 3.3: label connected regions once, then answer reachability instantly.
from collections import deque
from grid import Grid

def connected_regions(grid):
    label, next_id = {}, 0
    for y in range(grid.h):
        for x in range(grid.w):
            if grid.passable((x, y)) and (x, y) not in label:
                label[(x, y)] = next_id
                queue = deque([(x, y)])
                while queue:
                    cell = queue.popleft()
                    for n in grid.neighbours(cell):
                        if n not in label:
                            label[n] = next_id
                            queue.append(n)
                next_id += 1
    return label

grid = Grid("""
S....#....
.....#.##.
.....#.#G#
.....#.###
""")
regions = connected_regions(grid)
reachable = lambda a, b: regions.get(a) is not None and regions.get(a) == regions.get(b)
print("regions found:", len(set(regions.values())))
print("start can reach goal:", reachable(grid.start, grid.goal))
print("(6, 0) can reach (9, 0):", reachable((6, 0), (9, 0)))
```

Output:

```text
regions found: 3
start can reach goal: False
(6, 0) can reach (9, 0): True
```

**4.** Keep track of the closed node with the smallest heuristic value as you go. When `len(closed)` reaches the limit, rebuild the path from `came_from` to that node and return it with a flag saying it is partial.
**5.** Take any path from a to b. Let dx and dy be the absolute coordinate differences, with dx ≥ dy. Each straight step changes one coordinate by one and costs at least 1; each diagonal step changes both by one and costs at least √2. To cover dy in y and dx in x, a path needs at least dx steps, of which at most dy can be diagonals that help with both. The cheapest combination is dy diagonal steps and dx − dy straight steps, costing at least √2·dy + (dx − dy) = dx + (√2 − 1)·dy, which is the octile distance. So the heuristic never exceeds the true cost.
**6.** Use the heuristic `min(octile(n, g) for g in goals)` and stop when the popped node is in the goal set. The minimum of admissible heuristics is admissible, so the first goal popped is the cheapest to reach.

## Chapter 4

**1.** A rectangle `rect(4, 0, 12, 2)` joins the bottoms of the two arms, and the path becomes nearly straight across it. Note that the arms' lower rectangles must be split at y = 2 so that the new edges are shared exactly. If the connector is very narrow, the path still uses it, because the navmesh does not know the agent's width; that is why meshes are built for an agent radius.
**2.** Locate the polygons containing each end, add an entry in `self.links` from the start polygon to the end polygon with a special portal `(a_point, a_point)`, and store the link's cost and end point. During funnel processing, a link portal forces a waypoint at the link's start, after which the agent plays the jump and continues from the link's end.
**3.** The gradient direction at a cell is (cost(x−1, y) − cost(x+1, y), cost(x, y−1) − cost(x, y+1)), normalised. Following it gives smoother diagonal paths across open space, but needs care at walls, where a missing neighbour must be treated as very expensive.
**4.** With 6 × 5 clusters on a 26 × 10 map, the abstract graph has a few dozen entrance nodes. A\* on it, followed by refining each abstract edge, gives a path a little longer than optimal (typically a few percent), while expanding far fewer nodes on long queries. Short queries inside one cluster should skip the abstraction.
**5.** Sort jobs by priority and give each job, in order, as much of the 30-expansion budget as it needs. Low-priority requests can starve forever if high-priority requests keep arriving. Prevent it with aging: raise each waiting request's priority a little every frame.

## Chapter 5

**1.** Write a `Flee` state and add the health check to `Chase`, `Attack` and `Reload`, three edits plus the new class. Every future combat state needs the same check, which is the problem hierarchical machines solve.
**2.** A `Combat` superstate holds an inner `StateMachine` with chase, attack, reload and search. Its `update` first checks `health < 30` and returns "flee"; otherwise it updates the inner machine and returns "patrol" when the inner machine's search gives up. Flee is written once.
**3.** Store separate thresholds: `Chase` goes to attack when distance < 8; `Attack` goes back to chase only when distance > 10. A timeline that sets the distance to 8.0, 7.9, 8.1, 7.9 on successive seconds oscillates without hysteresis and stays in attack with it.
**4.** Add `("closing", event)` entries that map to "closing" for every customer event (or simply leave them out, since unknown events are ignored), and `("idle", "night"): "closing"` and `("closing", "morning"): "idle"`. Since "shout" is an interrupt state, "customer_leaves" during shout finds no entry and is ignored, as required.
**5.** A solution:

```python
# table_check_solution.py
# Solution 5.5: find unreachable states and dead ends in a transition table.
def check_table(transitions, initial):
    states = {s for s, _ in transitions} | set(transitions.values()) | {initial}
    reached, frontier = {initial}, [initial]
    while frontier:
        s = frontier.pop()
        for (src, _), dst in transitions.items():
            if src == s and dst not in reached:
                reached.add(dst)
                frontier.append(dst)
    has_exit = {s for s, _ in transitions}
    return sorted(states - reached), sorted(states - has_exit)

table = {("idle", "customer_arrives"): "greet", ("greet", "customer_asks"): "trade",
         ("trade", "deal_done"): "idle", ("closing", "morning"): "idle",
         ("trade", "fight"): "dead"}
unreachable, dead_ends = check_table(table, "idle")
print("unreachable:", unreachable)
print("no way out:", dead_ends)
```

Output:

```text
unreachable: ['closing']
no way out: ['dead']
```

## Chapter 6

**1.** Insert the branch second in the root. During t = 5 and 6 the soldier takes cover, and the fight resumes from t = 7. Any fight action that was running when the cover branch took over is halted and reported as interrupted in the log.
**2.** Store the start time when the child first returns Running; on later ticks, if `bb["time"] − start > seconds`, call `child.halt(bb)`, reset, and return Failure.
**3.** Tick every child each tick; if any returns Failure, halt the others and return Failure; if all return Success, return Success; otherwise return Running.
**4.** Recursive printing with a prefix, exactly as `render` in `bt_debug.py` (Chapter 15) does, without the status tags.
**5.** The library re-checks only `Condition` nodes that come before the running child. Put a condition inside a decorator, as in `Sequence([Inverter(Condition("target dead", ...)), Action("shoot", running)])`. If the target dies while the shooting action runs, the inverter is not a `Condition`, so it is not re-checked and the soldier keeps shooting at a corpse. Usually that is not what you want. One fix is to re-check every child before the running one that has never itself returned Running; another is event-driven aborts that watch the blackboard keys the guard depends on.
**6.** The tree becomes a root selector with "combat" (guarded by sees player), "search" (guarded by a recent last known position), "investigate" (guarded by a recent noise) and "patrol". Global interruptions became simpler; time-in-state logic, such as giving up after four seconds, moves into actions or blackboard timers and becomes slightly harder.

## Chapter 7

**1.** Replace the curve with one that never reaches zero, for example `lambda x: 0.3 + 0.7 * (1 - x) ** 0.5`. "Take cover" now scores above zero in the first row; whether it wins depends on the other scores. It may win in the first row, which shows how much a single curve change can alter behaviour.
**2.** Considerations: grenades (0 to 1, linear), clustered enemies (0 to 5, rising), and distance (an inverse-U: low below 10, high from 10 to 30, low above 30). A situation with three clustered enemies at 20 metres and a grenade should make it win.
**3.** Cautious: heal curve rising early, take-cover weight 1.5, attack requiring higher health. Reckless: heal only when nearly dead, attack weight 1.3, take cover weight 0.6. Print both tables and compare the choices row by row.
**4.** With a band of 15 percent, most soldiers choose heal and some choose reload if its score is within the band; with this chapter's numbers reload is too far behind, so all ten heal. Widen the band to see variety.
**5.** Score = protection (1 or 0.1) × closeness (1 − distance/15, clamped) × safety (0 if within 5 metres of the enemy, else 1). Return the maximum.
**6.** Group actions by bucket, iterate buckets from highest to lowest, and return the best action in the first bucket where any action scores above 0.05.

## Chapter 8

**1.** In a world where only `rifle_nearby` is true, the plan is pick up rifle → draw gun → reload → move to sight line → shoot, at cost 6. If a knife is also nearby, the knife route costs 6 as well, and the tie is broken arbitrarily; make one action cheaper to express a preference.
**2.** With a knife available, the knife route costs 2 plus the cost of charging, 6 in total, which beats the gun route's 7, so the soldier fetches the knife and charges. Charging would have to cost more than 5 for the soldier to fetch the ammunition instead. Costs encode preferences, but globally: a cost tuned to make one world's plan look right changes plans in every other world where the same actions compete.
**3.** Backward search starts from \{target_dead\}, and only considers actions whose effects supply a needed fact: shoot and stab. It explores far fewer states than forward search in worlds with many irrelevant actions.
**4.** Put "suppress" before "shoot from cover", with the condition `allies_flanking and enemies >= 2`. Order is preference, so place it where you want it tried.
**5.** Count nodes in a mutable counter passed down the recursion; when it passes the limit, return the longest primitive prefix found so far. Games use this to keep planning within the frame budget.
**6.** Score "kill target" by enemy visible × has a weapon; "take cover" by exposure × enemy close; "heal" by low health × has medkit. Choose the highest-scoring goal with a plan.

## Chapter 9

**1.** Halving visibility halves the fill rate, so the guard needs about twice as long in view. With this route, the player is still detected, but later and closer; change the route so the player is in view for fewer ticks to escape notice.
**2.** The second guard, looking south from above the pillar, sees the player hiding at (17, 3) if no wall blocks the line. Delay sharing with a queue of messages delivered one second later, each updating the first guard's `last_known`.
**3.** Keep a dictionary from target id to an `Awareness`, and compute confidence as 0.5 ** ((now − last_seen) / 3).
**4.** Search upward from loudness 7 for the smallest value at which guard A's cell appears in `sound_reach`. Guard A first hears it at loudness 14 (at level 0.17), because the corner rule forces the sound along a path about 13.8 long. With a door at (6, 2), the path becomes 5 and loudness 6 is enough.
**5.** Store stimuli in a list with an expiry; for each agent, return stimuli whose distance is within the agent's hearing range and, for visual stimuli, that pass `can_see`. Remove expired stimuli each update.

## Chapter 10

**1.** When the predator appears, nearby boids flee, the flock splits around the predator and order drops briefly, then recovers as alignment pulls the pieces back together, which looks like a real flock evading a hawk.
**2.** A radius of 2 gives small, loose groups and lower order, because boids see few neighbours. A radius of 8 gives one large, highly ordered flock that turns slowly.
**3.** Switch the slot list when the leader's x passes 18 and back after 22, and add the doorway as two small circular obstacles for `avoid_obstacles`.
**4.** For four members there are 24 permutations; pick the one with the smallest total distance. Greedy assignment is often optimal but sometimes a few metres worse in total.
**5.** The grenadier must take a position within 15 metres of the enemy that the suppressor is not using, and because the squad is scored as a whole, adding the role can move the flankers too. Run the permutation search with the new role to see the exact result.
**6.** With reciprocal steering, both agents step aside early and pass cleanly. With separation alone, they approach head-on and push each other sideways only at close range, often in the same direction first, which looks like the awkward shuffle of two people in a corridor.

## Chapter 11

**1.** A raid shows as an island of "-" or "x" inside our "+" region. Detect it by finding enemy-controlled cells with mostly friendly-controlled neighbours.
**2.** Linear decay ends abruptly at the range, so the frontline is sharper and neutral gaps appear between distant units; exponential decay gives smoother gradients.
**3.** With c = 0.1, MCTS exploits early estimates and often misses the right defensive move, losing more games. With c = 5.0, it explores too evenly and wastes playouts on bad moves. Values near 1.4 do best here.
**4.** Expect the 2,000-playout player to win most games, with the advantage of moving first also visible in the results.
**5.** A solution:

```python
# alpha_beta_solution.py
# Solution 11.5: alpha-beta evaluates far fewer positions than plain minimax.
from tictactoe import TicTacToe

def search(state, alpha, beta, use_pruning, counter):
    counter[0] += 1
    w = state.winner()
    if w is not None:
        return {1: 1, 2: -1, 0: 0}[w]
    best = -2 if state.player == 1 else 2
    for m in state.moves():
        v = search(state.play(m), alpha, beta, use_pruning, counter)
        if state.player == 1:
            best, alpha = max(best, v), max(alpha, v)
        else:
            best, beta = min(best, v), min(beta, v)
        if use_pruning and alpha >= beta:
            break
    return best

for pruning in (False, True):
    counter = [0]
    value = search(TicTacToe(), -2, 2, pruning, counter)
    print(f"{'alpha-beta' if pruning else 'minimax   '}: value {value}, positions evaluated {counter[0]:,}")
```

Output:

```text
minimax   : value 0, positions evaluated 549,946
alpha-beta: value 0, positions evaluated 18,297
```

Both searches agree that noughts and crosses is a draw, but alpha-beta reaches that answer after evaluating about 3 percent of the positions.

**6.** Actions: build workers, build army, expand, tech up, attack, defend. Considerations include worker saturation, army supply relative to the enemy's estimate, time since last expansion, threat near bases, and enemy army visible. Start with linear curves and tune with scenario tables.

## Chapter 12

**1.** Choose desert where height is low and moisture is below 0.4, swamp where height is low and moisture is above 0.6, and forest on high, wet ground.
**2.** Expect around two regions on average, rising with the fill probability; the largest region's share falls as fill rises. The Chapter 15 statistics give the distribution for fill 0.45.
**3.** For each small region, find its cell closest to the largest region, carve a straight or L-shaped corridor between them, and rerun `regions` to confirm a single region.
**4.** Run a breadth-first search over floor cells from the first room's centre, then mark the room centre with the largest distance.
**5.** Give tiles directional sockets and allow a road only next to road on the left and right. Pre-collapse one row to road before solving and propagate from those cells first.
**6.** Generate, measure the start-to-boss path length, and keep the dungeon whose length is closest to 60.

## Chapter 13

**1.** With a 50 percent target and faster learning, the estimate lags further and the win rate runs above target. An update factor of 20 lags more; 80 follows faster but swings more after streaks.
**2.** The adaptive system lowers difficulty after a losing streak, which helps a tilted player recover. Whether that is right is a design question: it can feel kind or patronising.
**3.** Check health in `update`; if below 25 percent, switch to relax immediately and emit a "spawn health pack" event when entering relax.
**4.** With k = 2, explorers usually stay separate and fighters merge with strugglers. With k = 4, one real group splits arbitrarily. Use interpretability and stability across seeds, along with measures such as the silhouette score, to choose k.
**5.** Sorting players by rating and pairing neighbours (1 with 2, 3 with 4, and so on) minimises the total difference; report the maximum gap among the pairs.
**6.** A good answer weighs keeping players in flow against agency and the feeling of earned success, and proposes transparency or opt-in.

## Chapter 14

**1.** At a slip probability of 0.3 the success rate drops, and the learned route keeps further from traps, preferring paths where a slip cannot land on a trap.
**2.** Without the guard's phase, the agent cannot tell when it is safe to cross the guard's row, so it learns an average policy that is caught more often.
**3.** The state must include whether the coin has been collected, which doubles the table.
**4.** Adding demonstrations in low-health situations sharply raises agreement there, which is the essence of DAgger: collect data where the learner actually goes.
**5.** Keep a set of known place names; if the reply mentions a capitalised place name not in the set, add a problem. A test case with "the Silver Citadel" should trigger the fallback.
**6.** A good design restricts the merchant to prices from a price table, items in stock and a fixed list of actions, gives the model only the merchant's facts, and tests with scripted adversarial player inputs.

## Chapter 15

**1.** Generate random chains of rectangles, compute the midpoint path length and the funnel path length, and assert that the funnel path is no longer and that each segment's midpoint lies in one of the corridor's polygons.
**2.** Feed the `Awareness` object strength 0.5 for two one-second updates and assert `level != "unaware"`; feed it zeros and assert it stays unaware.
**3.** After filling small regions or joining them, the share of the largest region becomes 1.0 for every seed; also regenerate any seed whose open fraction is out of range. Rerun until all checks pass.
**4.** Subclass `dict`, override `__getitem__` and `get` to record keys, and print the recorded set after each tick.
**5.** `cProfile` shows most time in `integration_field` and the grid's `neighbours`; caching each cell's neighbour list once would remove most of that cost.
**6.** Fields: frame, time, seed, agent, system, decision, reason, key inputs. Filter by agent "Ben" and times between 14:00 and 14:05, and read the decisions and reasons around 14:03.
