# Chapter 13: Difficulty, adaptation and player modeling


The right difficulty is different for every player and changes as they improve. This chapter covers how games set and adapt challenge: fixed difficulty levels and what they should change, dynamic difficulty adjustment driven by an estimate of the player's skill, pacing directors that shape tension over time, and player modeling, which groups players by how they play. It ends with the ethics of adapting a game to its player without their knowledge.

## 13.1 Challenge, skill and flow

Psychologist Mihaly Csikszentmihalyi described **flow** as a state of deep, enjoyable absorption that occurs when a task's challenge matches the person's skill (Csikszentmihalyi 1990). Too much challenge produces anxiety; too little produces boredom. Game designers adopted the idea because it describes exactly what difficulty is for: keeping each player in the channel between frustration and boredom as their skill grows.

Two consequences follow. First, difficulty is not one number. A player can be skilled at aiming but poor at puzzles, or at resource management but not reflexes. Second, difficulty should rise over time even for the same player, because the player learns. Good level design does this by hand, introducing mechanics and then combining them. The techniques in this chapter adjust it automatically.

## 13.2 What a difficulty setting should change

The most common approach is still the most reliable: let players choose a difficulty level. What the level changes matters a great deal. The crude method, scaling enemy health and damage, makes harder levels longer and more punishing but not more interesting. Better levers change how the AI plays and how much the player can learn:

- **Perception**: view cone width, detection speed, memory length (Chapter 9).
- **Reaction and accuracy**: how long enemies wait before shooting, how quickly their aim settles, how often they deliberately miss the first shot to warn the player. Many shooters miss on purpose early in an engagement.
- **Tactics**: which behaviours are enabled. On easy, enemies attack one at a time and rarely flank; on hard, they coordinate (Chapter 10).
- **Search budget**: for MCTS or minimax opponents, fewer playouts or a shallower depth (Chapter 11).
- **Economy and handicaps**: in strategy games, resource bonuses at higher levels, disclosed to the player.
- **Assistance**: aim assist, more checkpoints, more resources found, more generous timing windows.

Accessibility options have joined difficulty as a design area in their own right: separate settings for combat challenge, puzzle hints, timing and visual or audio aids, so that a player can tune each to their needs. *The Last of Us Part II* (2020) is widely cited for its long list of such options.

## 13.3 Dynamic difficulty adjustment

**Dynamic difficulty adjustment** (DDA) changes difficulty during play, based on how the player is doing. Hunicke's work on the Hamlet system argued the case for it and its design problems early on (Hunicke 2005). Commercial examples include racing games' "rubber banding", in which opponents speed up when behind and slow down when ahead, and *Resident Evil 4* (2005), which adjusted enemy aggression and item drops behind the scenes according to performance.

A principled DDA system needs two parts: an **estimate of the player's skill** and a **policy** that chooses challenge from it. A neat way to estimate skill borrows from chess ratings. The Elo system (Elo 1978) gives each player and each opponent a rating and predicts the probability of a win from the difference. After each game, each rating moves by an amount proportional to the surprise: winning against the odds moves the rating a lot, winning as expected barely at all. Microsoft's TrueSkill extends the idea with an explicit measure of uncertainty (Herbrich, Minka and Graepel 2006).

In this simulation a player faces 300 encounters, improving steadily with practice. Under fixed difficulty, the encounters stay the same. Under adaptive difficulty, the game updates an Elo-style estimate of the player's skill after each encounter, and picks the difficulty that its estimate says gives a 70 percent chance of winning.

```python
# dda_simulation.py
import math, random

def win_prob(skill, difficulty, scale=200.0):
    """Elo-style logistic: equal skill and difficulty gives a 50 percent chance."""
    return 1.0 / (1.0 + 10 ** ((difficulty - skill) / (scale * 2)))

def play_session(adaptive, seed, encounters=300, target=0.7):
    rng = random.Random(seed)
    true_skill = 1000.0                    # the player gets better with practice
    estimate, difficulty = 1000.0, 1000.0
    wins_by_block = []
    wins = 0
    for i in range(encounters):
        if adaptive:
            # Choose the difficulty that gives the target win chance at our estimate.
            difficulty = estimate - 400 * math.log10(target / (1 - target))
        won = rng.random() < win_prob(true_skill, difficulty)
        wins += won
        # Update the estimate the way Elo does: move toward the surprise.
        expected = win_prob(estimate, difficulty)
        estimate += 40 * (won - expected)
        true_skill += 2.0                  # learning
        if i % 60 == 59:
            wins_by_block.append(wins / 60)
            wins = 0
    return wins_by_block, estimate, true_skill

for adaptive in (False, True):
    rates, est, skill = play_session(adaptive, seed=1)
    label = "adaptive difficulty" if adaptive else "fixed difficulty   "
    print(f"{label} win rate per 60 encounters: " + "  ".join(f"{r:.0%}" for r in rates)
          + f"   (skill estimate {est:.0f}, true {skill:.0f})")
```

Output:

```text
fixed difficulty    win rate per 60 encounters: 63%  68%  92%  90%  90%   (skill estimate 1350, true 1600)
adaptive difficulty win rate per 60 encounters: 72%  75%  78%  68%  78%   (skill estimate 1520, true 1600)
```

With fixed difficulty, the win rate climbs from 63 to about 90 percent as the player improves, and the late game becomes easy. With adaptive difficulty, the win rate stays close to the 70 percent target throughout, because the estimate follows the player's improvement. The estimate lags the true skill a little, since it only learns from outcomes, which is why a target somewhat above 50 percent is wise: players tolerate a game that is slightly too easy better than one that is slightly too hard.

The policy is a design decision. Seventy percent suits a power-fantasy action game; a competitive puzzle game might target 50 percent. The update rate trades responsiveness against stability: too fast, and one lucky win spikes the difficulty; too slow, and the game falls behind a quickly improving player.

## 13.4 Pacing directors

Difficulty is not only about winning and losing. The rhythm of tension and release matters just as much: a game that is always intense becomes exhausting, and one that is never intense is dull. *Left 4 Dead*'s **AI Director** made this explicit (Booth 2009). It estimated each survivor's "emotional intensity" from events such as taking damage and enemies dying nearby, built up enemy populations, let intensity peak, then deliberately held off attacks for a relax period before building again. It also decided where to place enemies and items based on the players' situation, so each playthrough differed.

Here is a director in that spirit. Intensity rises when the player takes damage or kills enemies nearby and decays over time. The director cycles through build-up (spawn often), peak (spawn little, the player is already busy) and relax (spawn nothing until intensity has fallen and a minimum calm time has passed).

```python
# file: director.py
"""A pacing director in the spirit of Left 4 Dead's: track how intense the
experience has been for the player, and cycle build-up, peak and relax."""


class Director:
    BUILD_UP, PEAK, RELAX = "build-up", "peak", "relax"

    def __init__(self, peak_threshold=0.8, relax_seconds=12):
        self.intensity = 0.0
        self.phase = self.BUILD_UP
        self.peak_threshold, self.relax_seconds = peak_threshold, relax_seconds
        self.relax_left = 0.0

    def on_player_event(self, damage=0.0, kills_nearby=0):
        self.intensity = min(1.0, self.intensity + damage / 100 + 0.04 * kills_nearby)

    def update(self, dt):
        self.intensity = max(0.0, self.intensity - 0.03 * dt)   # calm down over time
        if self.phase == self.BUILD_UP and self.intensity >= self.peak_threshold:
            self.phase = self.PEAK
        elif self.phase == self.PEAK and self.intensity < self.peak_threshold - 0.1:
            self.phase, self.relax_left = self.RELAX, self.relax_seconds
        elif self.phase == self.RELAX:
            self.relax_left -= dt
            if self.relax_left <= 0 and self.intensity < 0.3:
                self.phase = self.BUILD_UP

    def spawn_rate(self):
        """Enemies per second the spawner should aim for."""
        return {self.BUILD_UP: 1.0, self.PEAK: 0.3, self.RELAX: 0.0}[self.phase]
```

In this simulation the spawner follows the director's rate, and each enemy that reaches the player is either killed cleanly or deals some damage.

```python
# director_demo.py
import random
from director import Director

rng = random.Random(2)
d = Director()
skill = 0.6                       # chance the player kills an approaching enemy cleanly
pending = 0.0
for t in range(150):
    pending += d.spawn_rate()
    while pending >= 1.0:         # each spawned enemy reaches the player
        pending -= 1.0
        if rng.random() < skill:
            d.on_player_event(kills_nearby=1)
        else:
            d.on_player_event(damage=rng.uniform(5, 15))
    d.update(1.0)
    if t % 6 == 5:
        bar = "#" * round(d.intensity * 20)
        print(f"t={t + 1:3}s  {d.phase:<9} spawn {d.spawn_rate():.2f}/s  intensity {d.intensity:.2f} {bar}")
```

Output:

```text
t=  6s  build-up  spawn 1.00/s  intensity 0.36 #######
t= 12s  build-up  spawn 1.00/s  intensity 0.59 ############
t= 18s  build-up  spawn 1.00/s  intensity 0.65 #############
t= 24s  build-up  spawn 1.00/s  intensity 0.78 ################
t= 30s  peak      spawn 0.30/s  intensity 0.79 ################
t= 36s  peak      spawn 0.30/s  intensity 0.78 ################
t= 42s  peak      spawn 0.30/s  intensity 0.87 #################
t= 48s  peak      spawn 0.30/s  intensity 0.88 ##################
t= 54s  peak      spawn 0.30/s  intensity 0.86 #################
t= 60s  peak      spawn 0.30/s  intensity 0.72 ##############
t= 66s  relax     spawn 0.00/s  intensity 0.58 ############
t= 72s  relax     spawn 0.00/s  intensity 0.40 ########
t= 78s  build-up  spawn 1.00/s  intensity 0.36 #######
t= 84s  build-up  spawn 1.00/s  intensity 0.65 #############
t= 90s  peak      spawn 0.30/s  intensity 0.89 ##################
t= 96s  peak      spawn 0.30/s  intensity 0.75 ###############
t=102s  peak      spawn 0.30/s  intensity 0.72 ##############
t=108s  relax     spawn 0.00/s  intensity 0.54 ###########
t=114s  relax     spawn 0.00/s  intensity 0.36 #######
t=120s  build-up  spawn 1.00/s  intensity 0.30 ######
t=126s  build-up  spawn 1.00/s  intensity 0.60 ############
t=132s  build-up  spawn 1.00/s  intensity 0.77 ###############
t=138s  peak      spawn 0.30/s  intensity 0.78 ################
t=144s  relax     spawn 0.00/s  intensity 0.65 #############
t=150s  relax     spawn 0.00/s  intensity 0.47 #########
```

The output shows three waves in two and a half minutes. Each build-up raises intensity until it crosses the threshold, the director backs off to a trickle during the peak, then holds off entirely while the player recovers. Note that the director never decides whether the player wins; it shapes the experience around the player's own performance. Pacing systems of this kind now appear in many genres, from horror games to open-world encounter systems.

## 13.5 Player modeling

**Player modeling** builds a model of how a player plays, from telemetry: what they spend time on, how they fight, how often they die, whether they explore. Uses include adapting content ("this player loves exploring; place more secrets"), tuning ("a fifth of players die at this ledge; it is too hard"), and personalisation in live games. Richard Bartle's taxonomy of player types for online worlds (Bartle 1996) is a famous early qualitative model; data-driven player modeling is a research field of its own, covered in depth by Yannakakis and Togelius (2018). Drachen, Canossa and Yannakakis (2009) clustered telemetry from *Tomb Raider: Underworld* into a few play styles, an early example on a commercial game.

The basic method is **clustering**: describe each player by a handful of numbers and group similar players. This listing generates synthetic telemetry for 100 players of three hidden kinds, scales each feature so none dominates, and runs k-means clustering to recover the groups without being told them.

```python
# player_clusters.py
import random

FEATURES = ["combat share", "exploration share", "deaths per hour", "puzzle hints"]
rng = random.Random(9)

def player(kind):
    """Synthetic telemetry for three hidden kinds of player."""
    base = {"fighter":  (0.70, 0.15, 6.0, 1.0),
            "explorer": (0.20, 0.65, 2.0, 0.5),
            "struggler": (0.40, 0.30, 14.0, 6.0)}[kind]
    noise = (0.08, 0.08, 2.0, 1.0)
    return [max(0.0, b + rng.gauss(0, n)) for b, n in zip(base, noise)]

kinds = ["fighter"] * 40 + ["explorer"] * 40 + ["struggler"] * 20
data = [player(k) for k in kinds]

# Scale each feature to mean 0, spread 1, so no feature dominates the distances.
means = [sum(col) / len(col) for col in zip(*data)]
spreads = [(sum((v - m) ** 2 for v in col) / len(col)) ** 0.5 for col, m in zip(zip(*data), means)]
scaled = [[(v - m) / s for v, m, s in zip(row, means, spreads)] for row in data]

def kmeans(points, k, seed, iters=20):
    r = random.Random(seed)
    centres = r.sample(points, k)
    for _ in range(iters):
        groups = [[] for _ in range(k)]
        for p in points:
            nearest = min(range(k), key=lambda i: sum((a - b) ** 2 for a, b in zip(p, centres[i])))
            groups[nearest].append(p)
        centres = [[sum(c) / len(g) for c in zip(*g)] if g else centres[i]
                   for i, g in enumerate(groups)]
    labels = [min(range(k), key=lambda i: sum((a - b) ** 2 for a, b in zip(p, centres[i])))
              for p in points]
    return labels

labels = kmeans(scaled, 3, seed=1)
print("cluster  size  " + "  ".join(f"{f:>17}" for f in FEATURES) + "   true kinds")
for c in range(3):
    members = [i for i, l in enumerate(labels) if l == c]
    avg = [sum(data[i][j] for i in members) / len(members) for j in range(4)]
    truth = {k: sum(kinds[i] == k for i in members) for k in ("fighter", "explorer", "struggler")}
    truth = ", ".join(f"{n} {k}" for k, n in truth.items() if n)
    print(f"{c:>7}  {len(members):>4}  " + "  ".join(f"{v:>17.2f}" for v in avg) + f"   {truth}")
```

Output:

```text
cluster  size       combat share  exploration share    deaths per hour       puzzle hints   true kinds
      0    40               0.70               0.15               5.61               1.15   40 fighter
      1    40               0.18               0.64               2.35               0.86   40 explorer
      2    20               0.42               0.29              14.54               5.69   20 struggler
```

The clusters match the hidden kinds exactly: fighters who spend most time in combat, explorers who wander, and strugglers who die often and ask for hints. In real telemetry the groups overlap far more and the features need careful choice, but the pipeline is the same: choose features, scale them, cluster, inspect the clusters and give them meaning, then decide what the game should do for each. The strugglers are the group a designer would worry about first: high deaths and heavy hint use suggest that a difficulty or tutorial problem is about to make them quit.

## 13.6 Adaptation without betrayal

Adapting a game to a player raises questions of trust.

- **Should players know?** Hidden adaptation can feel like magic, but discovered adaptation can feel like a cheat or a condescension: "the game let me win." Many designers prefer transparent options, such as offering an easier setting after repeated deaths, which keeps the player in control.
- **Do not punish skill.** Rubber banding that makes a leading player's lead meaningless, or a director that floods skilled players with enemies, can make improvement feel pointless. Adapt the shape of the challenge rather than erasing the player's advantage.
- **Competitive fairness.** In multiplayer games, adaptation for one player is a handicap against another and must be explicit. Matchmaking, which pairs players of similar estimated skill, is the fair version.
- **Data and monetisation.** Player modeling uses personal data and is subject to privacy law in many places. Models that target spending, especially by people who are young or vulnerable, are widely criticised and regulated in several countries; the same tools that help a struggling player can be used to exploit one. *AI Safety and Governance* in this library discusses fairness and privacy more broadly.

## 13.7 Common mistakes

- **Health sponges.** Scaling health and damage makes hard modes longer, not better. Change behaviour and information instead.
- **Over-reactive adjustment.** Difficulty that swings after every encounter feels random. Smooth the estimate.
- **Adapting the wrong thing.** A player stuck on a puzzle does not need weaker enemies.
- **No relief.** Constant intensity exhausts players. Build relax phases into pacing.
- **Clustering raw features.** Without scaling, the feature with the biggest numbers decides the clusters.

## 13.8 Summary

Difficulty should keep players in the flow channel between frustration and boredom as their skill grows. Difficulty levels work best when they change perception, reaction, tactics and assistance rather than only health and damage. Dynamic difficulty adjustment estimates skill, for example with an Elo-style rating, and chooses challenge to hit a target success rate; in this chapter's simulation it held the win rate near 70 percent while fixed difficulty drifted to 90. Pacing directors cycle build-up, peak and relax around the player's measured intensity. Player modeling clusters telemetry into play styles to guide design and adaptation. Adaptation should respect player agency, never make skill pointless, be explicit in competition and treat player data responsibly.

## 13.9 Exercises

1. Change the adaptive target from 70 to 50 percent and the learning rate from 2.0 to 6.0 skill points per encounter. How well does the estimate keep up? Try update factors of 20 and 80.
2. Add a "tilt" effect to the simulated player: after three losses in a row, their effective skill drops by 100 until they win. How does the adaptive system respond, and is that what you want?
3. Modify the director so that a player whose health is below 25 percent forces a relax phase immediately, and add a health pack spawn at the start of each relax phase.
4. Rerun the clustering with k = 2 and k = 4. Which groups merge or split? Write a short note on how you would choose k for real telemetry.
5. Implement simple matchmaking: given 20 players with Elo ratings, pair them to minimise the total rating difference of pairs, and report the largest difference in any pair.
6. Write a short design note, in about 200 words, arguing for or against hidden dynamic difficulty in a single-player action game of your choice.
