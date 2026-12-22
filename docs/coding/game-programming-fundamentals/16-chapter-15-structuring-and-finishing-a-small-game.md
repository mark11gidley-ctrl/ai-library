# Chapter 15: Structuring and finishing a small game


Most games that are started are never finished. The usual reason is not a lack of skill but a lack of scope control: the idea grows faster than the code. This chapter is about the craft of finishing. It shows how to scope a small game, how to structure its code, and then builds a complete one, *Orbital Salvage*, which uses nearly every technique in this book: a fixed-timestep loop with interpolation, vectors, input, a scene stack, collision detection and response, a camera shake, procedural sound, data-driven settings and an atomically saved high score. It ends with polish, playtesting, packaging and where to go next.

## 15.1 Scope: make it small, then make it smaller

A finished small game teaches more than an unfinished large one, and it is something you can show people. Three habits keep scope under control.

**Write a one-page design.** Before any code, write down, on one page: the core idea in a sentence, what the player does second to second (the **core loop**), how they win or lose, the controls, and a list of features split into "must have", "nice to have" and "not this game". Everything in "not this game" is a decision already made, which saves arguing with yourself later.

**Find the fun first.** Build the smallest playable version of the core loop with coloured rectangles and no menus, sound or art. If moving and collecting is not fun with rectangles, art will not save it. If it is, everything else is decoration on a solid base.

**Cut, don't stretch.** When time runs short, and it always does, cut features rather than extending the deadline indefinitely. A game with three polished mechanics beats one with ten half-working ones. Game jams, where people make a whole game in 48 hours or a week, are excellent practice at exactly this.

Here is the one-page design for this chapter's game:

| | *Orbital Salvage* |
| --- | --- |
| Idea | Pilot a small salvage drone in a walled arena, collecting energy crystals while dodging drifting rocks. |
| Core loop | Steer towards the crystal, grab it, a new one appears elsewhere; rocks multiply over time. |
| Win / lose | No win: survive and score as high as you can. Three lives; a rock hit costs one, then two seconds of invulnerability. |
| Controls | Arrow keys or WASD to move, P or Escape to pause, Enter or Space to start. |
| Must have | Movement with momentum, crystals, bouncing rocks, lives, score, title, pause and game-over screens, saved high score. |
| Nice to have | Sound, screen shake, combo multiplier for quick pickups. |
| Not this game | Shooting, power-ups, levels, online leaderboards, a story. |

## 15.2 Structuring the code

For a game this size, one file of about 300 lines is easiest to read in a book, and it is split into clear layers that would become separate modules in a larger project:

```text
orbital_salvage/
├── main.py           # start-up: create the Game and run it
├── settings.json     # tunable numbers (Section 13.3)
├── game/
│   ├── world.py      # game rules and simulation only: no pygame, fully testable
│   ├── scenes.py     # title, play, pause, game over (Chapter 7)
│   ├── render.py     # drawing (Chapter 11) and the camera shake (Chapter 10)
│   ├── audio.py      # sound generation and playback (Chapter 12)
│   └── storage.py    # high score and settings files (Chapter 13)
└── tests/
    └── test_world.py
```

The most important split is the first: **keep the rules of the game separate from pygame.** The `World` class below knows about positions, scores and lives, but nothing about windows, keyboards or pixels. That one decision means the whole simulation can run in a test, a replay system or a server, at any speed, with scripted input, as Section 15.4 shows.

## 15.3 The complete game

```python
# file: salvage.py
"""Orbital Salvage: a complete small game built from the techniques in this book."""
import array
import json
import math
import os
import random
from pathlib import Path

import pygame

W, H = 640, 360
STEP = 1 / 60                                    # fixed physics step (Chapter 2)
HIGHSCORE_FILE = Path("salvage_highscore.json")

# Tunable numbers live in data, not code (Section 13.3). A real project loads them from JSON.
SETTINGS = {
    "player_speed": 240.0, "player_accel": 8.0, "player_radius": 10.0,
    "rock_speed": [50.0, 110.0], "rock_radius": [12.0, 26.0],
    "first_spawn": 3.5, "min_spawn": 1.2, "spawn_ramp": 0.03, "max_rocks": 14,
    "crystal_radius": 7.0, "combo_window": 2.0, "lives": 3, "invulnerable": 2.0,
}


# ---------------------------------------------------------------- game rules (no pygame)
class Body:
    def __init__(self, x, y, r, vx=0.0, vy=0.0):
        self.x, self.y, self.r, self.vx, self.vy = x, y, r, vx, vy
        self.prev_x, self.prev_y = x, y                  # for interpolation (Section 2.5)

    def overlaps(self, other):                           # circle test (Section 8.4)
        return (self.x - other.x) ** 2 + (self.y - other.y) ** 2 < (self.r + other.r) ** 2


class World:
    def __init__(self, seed=None, settings=SETTINGS):
        self.s = settings
        self.rng = random.Random(seed)
        self.player = Body(W / 2, H / 2, settings["player_radius"])
        self.rocks, self.events = [], []
        self.crystal = self._new_crystal()
        self.score, self.lives, self.combo = 0, settings["lives"], 1
        self.time = self.invulnerable = self.since_pickup = 0.0
        self.spawn_timer = settings["first_spawn"]

    def _new_crystal(self):
        while True:                                       # not right on top of the player
            c = Body(self.rng.uniform(40, W - 40), self.rng.uniform(40, H - 40), self.s["crystal_radius"])
            if math.hypot(c.x - self.player.x, c.y - self.player.y) > 120:
                return c

    def _spawn_rock(self):
        r = self.rng.uniform(*self.s["rock_radius"])
        side = self.rng.choice("lrtb")                    # enter from a random edge
        x = {"l": r, "r": W - r}.get(side, self.rng.uniform(r, W - r))
        y = {"t": r, "b": H - r}.get(side, self.rng.uniform(r, H - r))
        angle = math.atan2(H / 2 - y, W / 2 - x) + self.rng.uniform(-0.6, 0.6)
        speed = self.rng.uniform(*self.s["rock_speed"])
        self.rocks.append(Body(x, y, r, math.cos(angle) * speed, math.sin(angle) * speed))

    @property
    def game_over(self):
        return self.lives <= 0

    def update(self, move_x, move_y, dt=STEP):
        self.events.clear()
        if self.game_over:
            return
        self.time += dt
        p = self.player
        for b in [p, *self.rocks]:
            b.prev_x, b.prev_y = b.x, b.y

        # Player: steer towards the input velocity with momentum (Sections 3.8 and 5.3)
        length = math.hypot(move_x, move_y)
        if length > 1:
            move_x, move_y = move_x / length, move_y / length
        t = 1 - math.exp(-self.s["player_accel"] * dt)
        p.vx += (move_x * self.s["player_speed"] - p.vx) * t
        p.vy += (move_y * self.s["player_speed"] - p.vy) * t
        p.x = min(max(p.x + p.vx * dt, p.r), W - p.r)
        p.y = min(max(p.y + p.vy * dt, p.r), H - p.r)

        # Rocks drift and bounce off the arena walls (Section 3.9)
        for rock in self.rocks:
            rock.x += rock.vx * dt
            rock.y += rock.vy * dt
            if not rock.r <= rock.x <= W - rock.r:
                rock.vx = -rock.vx
                rock.x = min(max(rock.x, rock.r), W - rock.r)
            if not rock.r <= rock.y <= H - rock.r:
                rock.vy = -rock.vy
                rock.y = min(max(rock.y, rock.r), H - rock.r)

        # Spawning gets faster over time
        self.spawn_timer -= dt
        if self.spawn_timer <= 0 and len(self.rocks) < self.s["max_rocks"]:
            self._spawn_rock()
            self.spawn_timer = max(self.s["min_spawn"],
                                   self.s["first_spawn"] - self.s["spawn_ramp"] * self.time)

        # Crystal pickup, with a combo for quick pickups
        self.since_pickup += dt
        if p.overlaps(self.crystal):
            self.combo = self.combo + 1 if self.since_pickup < self.s["combo_window"] else 1
            self.score += 10 * self.combo
            self.since_pickup = 0.0
            self.crystal = self._new_crystal()
            self.events.append("pickup")

        # Rock hits cost a life, then a short invulnerability
        self.invulnerable = max(0.0, self.invulnerable - dt)
        if self.invulnerable == 0 and any(p.overlaps(r) for r in self.rocks):
            self.lives -= 1
            self.invulnerable = self.s["invulnerable"]
            self.combo = 1
            self.events.append("game_over" if self.game_over else "hit")


# ---------------------------------------------------------------- storage (Chapter 13)
def load_highscore():
    try:
        return int(json.loads(HIGHSCORE_FILE.read_text())["highscore"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def save_highscore(value):
    tmp = HIGHSCORE_FILE.with_name(HIGHSCORE_FILE.name + ".tmp")
    tmp.write_text(json.dumps({"version": 1, "highscore": value}))
    os.replace(tmp, HIGHSCORE_FILE)                       # atomic swap (Section 13.5)


# ---------------------------------------------------------------- audio (Chapter 12)
class Audio:
    def __init__(self):
        self.sounds = {}
        try:
            pygame.mixer.init(44100, -16, 1)
        except pygame.error:
            return                                        # no audio device: play silently
        self.sounds["pickup"] = self._sweep(660, 1320, 0.12)
        self.sounds["hit"] = self._sweep(220, 70, 0.30)
        self.sounds["game_over"] = self._sweep(330, 55, 0.80)

    @staticmethod
    def _sweep(f0, f1, seconds, rate=44100):
        n, phase, samples = int(rate * seconds), 0.0, array.array("h")
        for i in range(n):
            phase += 2 * math.pi * (f0 + (f1 - f0) * i / n) / rate
            envelope = min(1.0, i / 200, (n - i) / 400)
            samples.append(int(9000 * envelope * math.sin(phase)))
        return pygame.mixer.Sound(buffer=samples)

    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()


# ---------------------------------------------------------------- scenes (Chapter 7)
class Scene:
    def handle(self, event, game): ...
    def update(self, frame_time, game): ...
    def draw(self, screen, game): ...


class TitleScene(Scene):
    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            game.switch(PlayScene())

    def draw(self, screen, game):
        screen.fill((10, 12, 24))
        game.text(screen, "ORBITAL SALVAGE", 48, (W / 2, 130))
        game.text(screen, "Collect crystals. Dodge rocks.", 22, (W / 2, 190))
        game.text(screen, f"High score {game.highscore}   -   Enter to start", 22, (W / 2, 230))


class PlayScene(Scene):
    def __init__(self, seed=None):
        self.world = World(seed)
        self.accumulator = 0.0
        self.trauma = 0.0                                  # screen shake (Section 10.6)

    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            game.push(PausedScene())

    def update(self, frame_time, game, move=None):
        if move is None:                                   # read held keys (Section 5.1)
            keys = pygame.key.get_pressed()
            move = (float(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - float(keys[pygame.K_LEFT] or keys[pygame.K_a]),
                    float(keys[pygame.K_DOWN] or keys[pygame.K_s]) - float(keys[pygame.K_UP] or keys[pygame.K_w]))
        self.accumulator += min(frame_time, 0.25)          # avoid the spiral of death
        while self.accumulator >= STEP:
            self.world.update(*move)
            for e in self.world.events:
                game.audio.play(e)
                if e in ("hit", "game_over"):
                    self.trauma = min(1.0, self.trauma + 0.7)
            self.accumulator -= STEP
        self.trauma = max(0.0, self.trauma - 1.5 * frame_time)
        if self.world.game_over:
            game.switch(GameOverScene(self.world.score))

    def draw(self, screen, game):
        alpha = self.accumulator / STEP                    # interpolation (Section 2.5)
        shake = 10 * self.trauma ** 2
        t = self.world.time
        ox, oy = shake * math.sin(t * 47), shake * math.sin(t * 61 + 1.7)

        def at(b):
            return (int(b.prev_x + (b.x - b.prev_x) * alpha + ox),
                    int(b.prev_y + (b.y - b.prev_y) * alpha + oy))

        screen.fill((10, 12, 24))
        c = self.world.crystal
        pulse = 1 + 0.2 * math.sin(t * 8)
        pygame.draw.circle(screen, (120, 255, 200), at(c), int(c.r * pulse))
        for rock in self.world.rocks:
            pygame.draw.circle(screen, (150, 130, 120), at(rock), int(rock.r))
        p = self.world.player
        blink = self.world.invulnerable > 0 and int(t * 10) % 2 == 0
        if not blink:
            pygame.draw.circle(screen, (255, 210, 90), at(p), int(p.r))
        hud = f"Score {self.world.score}   Lives {self.world.lives}   Combo x{self.world.combo}"
        game.text(screen, hud, 22, (W / 2, 16))


class PausedScene(Scene):
    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_p, pygame.K_ESCAPE):
            game.pop()

    def draw(self, screen, game):
        game.scenes[-2].draw(screen, game)                 # the frozen game underneath
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        screen.blit(veil, (0, 0))
        game.text(screen, "PAUSED", 48, (W / 2, H / 2))


class GameOverScene(Scene):
    def __init__(self, score):
        self.score = score
        self.new_best = False

    def handle(self, event, game):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            game.switch(TitleScene())

    def update(self, frame_time, game):
        if self.score > game.highscore:                    # runs once: the score then equals it
            game.highscore = self.score
            save_highscore(self.score)
            self.new_best = True

    def draw(self, screen, game):
        screen.fill((24, 10, 14))
        game.text(screen, "GAME OVER", 48, (W / 2, 130))
        game.text(screen, f"Score {self.score}" + ("   New high score!" if self.new_best else ""), 26, (W / 2, 190))
        game.text(screen, "Enter for the title screen", 22, (W / 2, 240))


# ---------------------------------------------------------------- the game and its loop
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Orbital Salvage")
        self.clock = pygame.time.Clock()
        self.audio = Audio()
        self.highscore = load_highscore()
        self.scenes = [TitleScene()]
        self._fonts, self._text_cache = {}, {}

    # scene stack (Section 7.5)
    def push(self, scene): self.scenes.append(scene)
    def pop(self): self.scenes.pop()
    def switch(self, scene): self.scenes[-1] = scene

    def text(self, screen, message, size, centre):
        key = (message, size)
        if key not in self._text_cache:                     # cache rendered text (Section 11.6)
            if size not in self._fonts:
                self._fonts[size] = pygame.font.Font(None, size)
            self._text_cache[key] = self._fonts[size].render(message, True, (235, 235, 245))
            if len(self._text_cache) > 200:
                self._text_cache.clear()
        image = self._text_cache[key]
        screen.blit(image, image.get_rect(center=(int(centre[0]), int(centre[1]))))

    def run(self):
        running = True
        while running:
            frame_time = self.clock.tick(120) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.scenes[-1].handle(event, self)
            self.scenes[-1].update(frame_time, self)
            self.scenes[-1].draw(self.screen, self)
            pygame.display.flip()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
```

A few design points deserve comment.

- **Momentum without physics.** The drone does not use forces and mass. Its velocity eases towards the input direction times its top speed, with the exponential smoothing of Section 3.8. That feels weighty yet responsive, and one number, `player_accel`, tunes it.
- **Events from the world.** The world does not play sounds or shake the screen. It records what happened (`"pickup"`, `"hit"`, `"game_over"`) in `world.events`, and the play scene reacts. This is the event queue of Section 6.4, and it is what keeps `World` free of pygame.
- **The scene owns the clock.** The play scene runs the fixed-step accumulator; the title and game-over screens do not need one. Pausing is simply a scene pushed on top, so the world stops updating, while the paused scene draws the frozen game underneath a dark veil.
- **Robustness.** If no audio device is available, the game runs silently instead of crashing. If the high-score file is missing or damaged, the high score starts at zero.

## 15.4 Testing the game without a window

Because `World` does not touch pygame, it can be tested by feeding it scripted input. This test plays two scripted runs: one that sits still and one that steers towards each crystal. Then it drives the real scenes, including drawing, for two seconds with scripted input, using pygame's dummy video driver, which is how this book's checker ran every game listing.

```python
import math
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import salvage
from salvage import STEP, World


def play(world, steer, seconds):
    for _ in range(int(seconds / STEP)):
        mx = my = 0.0
        if steer:
            dx = world.crystal.x - world.player.x
            dy = world.crystal.y - world.player.y
            d = math.hypot(dx, dy) or 1.0
            mx, my = dx / d, dy / d
        world.update(mx, my)
        if world.game_over:
            break
    return world


idle = play(World(seed=4), steer=False, seconds=60)
chaser = play(World(seed=4), steer=True, seconds=60)
for name, w in [("sits still", idle), ("chases crystals", chaser)]:
    print(f"{name:16}: score {w.score:4}, lives {w.lives}, rocks {len(w.rocks):2}, "
          f"survived {w.time:5.1f} s")

same = play(World(seed=4), steer=True, seconds=60)
print("same seed, same result:", (same.score, same.lives, same.time) == (chaser.score, chaser.lives, chaser.time))

# Drive the real scenes and drawing for two seconds, headless
salvage.HIGHSCORE_FILE = salvage.Path("test_highscore.json")
game = salvage.Game()
game.switch(salvage.PlayScene(seed=4))
for frame in range(120):
    scene = game.scenes[-1]
    if isinstance(scene, salvage.PlayScene):
        scene.update(1 / 60, game, move=(1.0, 0.0))
    scene.draw(game.screen, game)
print("after two seconds of play the scene is:", type(game.scenes[-1]).__name__,
      "| drone x =", round(game.scenes[-1].world.player.x))
salvage.pygame.quit()
```

Output:

```text
sits still      : score    0, lives 0, rocks 10, survived  31.8 s
chases crystals : score  490, lives 0, rocks  5, survived  18.5 s
same seed, same result: True
after two seconds of play the scene is: PlayScene | drone x = 630
```

Tests like this catch regressions in the rules, prove that the simulation is **deterministic** for a given seed (the foundation for replays and bug reports, Section 2.8), and even work as a crude balancing tool. The bot that steers straight at crystals scores points quickly but, because it ignores the rocks entirely, flies into one within half a minute, while the bot that sits still scores nothing and is eventually hit anyway. Together they confirm that a run can neither be won by doing nothing nor go on for ever, and that dodging is the skill the game rewards; running such bots over many seeds after every change to `SETTINGS` shows at once whether the game got easier or harder. The *Game AI* book develops smarter bots for exactly this kind of automated playtesting.

## 15.5 Polish: game feel

The game works. Making it feel good is a separate, deliberate step, often called adding **juice**. A short list of high-value polish, most of which this game already has:

- **Feedback for every action:** a sound and a visual change whenever the player does something or something happens to them.
- **Screen shake and hit pause** on big impacts (a hit pause freezes the game for a few frames, 50 to 100 milliseconds, to give a blow weight).
- **Easing and smoothing** on movement, cameras and UI rather than instant jumps.
- **Particles** on pickups and impacts (Exercise 15.3).
- **Invulnerability flashing** so the player knows they are temporarily safe.
- **Readable silhouettes and colours:** danger (rocks) and reward (crystals) should never be confused, even at a glance or for colour-blind players. Shape and brightness differences matter as much as hue.

Martin Jonasson and Petri Purho's talk "Juice it or lose it" shows a plain breakout game transformed by exactly these techniques; Steve Swink's *Game Feel* explains why they work.

## 15.6 Playtesting

You cannot judge your own game's difficulty or clarity: you know too much. Watch other people play, without helping. Note where they hesitate, what they misunderstand and when they stop smiling. Ask afterwards what they thought the goal was. Test early, with rectangles if need be, and often. Change one thing at a time between tests so you know what made the difference. Keep a simple list of every bug and request, with the most important at the top, and work from the top.

## 15.7 Packaging and sharing

A game is finished when someone else can play it. Three common routes for a pygame game:

- **A desktop executable** with PyInstaller, which bundles Python, pygame and your assets into a folder or a single file for Windows, macOS or Linux. Build on each target system, and remember the path advice of Section 13.1, because bundled assets live in a different place from your source tree.
- **The web** with pygbag, which runs pygame games in a browser through WebAssembly. The game loop must be made asynchronous (an `async def main()` with `await asyncio.sleep(0)` once per frame), which pygbag's documentation explains.
- **A distribution site** such as itch.io, which hosts both downloadable and browser games for free and is where most game jam entries are published.

Before release, run a checklist: test on a clean machine that has never seen your code; check every asset's licence and write the credits (Section 13.7); check the game works with the window resized or full screen; make sure settings and saves go to the user data folder; and play it once more from the title screen to the end.

## 15.8 Where to go next

You now know what every engine does underneath. The next step is to choose a road. This library's Game development group continues with four books:

- *Building 3D Browser Games with three.js:* 3D rendering, cameras, lighting and physics in the browser, and how to ship a game as a web page.
- *Unity and C# for Game Development:* a commercial engine with a huge ecosystem, used for many indie and mobile games.
- *Godot 4 and GDScript:* a free, open-source engine with an approachable scripting language and excellent 2D support.
- *Game AI:* steering, pathfinding, decision-making with state machines, behaviour trees and utility AI, and procedural content.

If you want to keep building with Python, try remaking *Orbital Salvage* with the full module layout of Section 15.2, then make a different small game in each genre that interests you: a platformer (Chapter 9's tile collision), a top-down adventure (y-sorting and cameras), a puzzle game (state machines). Finish each one.

## Common mistakes

- **Starting with the biggest idea you have.** Start with the smallest one that is still fun.
- **Polishing before the core loop is fun.**
- **Mixing game rules with rendering and input,** so nothing can be tested without playing.
- **Never letting anyone else play** until the end.
- **Adding features instead of finishing.**
- **"It works on my machine":** test packaged builds on other computers.

## Summary

- Scope with a one-page design; find the fun with rectangles; cut features to finish.
- Separate the game rules from pygame so they can be tested and replayed.
- *Orbital Salvage* combines a fixed-step loop, interpolation, input, scenes, collision, shake, sound, data-driven settings and an atomic high-score save.
- Polish with feedback, easing, shake and particles; playtest by watching others.
- Package with PyInstaller or pygbag and share on sites such as itch.io; then choose an engine road.

## Exercises

15.1 Move `SETTINGS` into a `settings.json` file loaded and validated at start-up (Section 13.3). Make an "easy" and a "hard" file and let the title screen choose between them with the 1 and 2 keys.

15.2 Add a hit pause: when the drone is hit, stop updating the world for 80 milliseconds while still drawing. Where in `PlayScene.update` does the change belong?

15.3 Add a particle burst (Exercise 11.4) when a crystal is collected, coloured like the crystal, and a grey one when a rock hits the drone. Drive both from `world.events`.

15.4 Write three more tests for `World`: lives never go below zero; the score only changes when a crystal is collected; and the drone never leaves the arena whatever the input. Run each for several seeds.

15.5 Split `salvage.py` into the module layout of Section 15.2, with `world.py` importing nothing from pygame. Then package the game with PyInstaller and run it on a computer that does not have Python installed.
