# Chapter 12: Structuring a multi-file game


A three.js demo fits in one file. A game does not: by a few thousand lines, a single `main.ts` becomes a place where every change breaks something else. The structure in this chapter keeps Scrap Arena’s 1,300 lines of TypeScript easy to change, and it rests on one rule above all: keep the game separate from the browser.

## 12.1 The one rule: the game does not know about the browser

Scrap Arena splits into two layers:

| Layer | Files | Knows about |
| --- | --- | --- |
| Simulation | `game/Game.ts`, `entities/`, `systems/`, `world/`, `camera/`, `fx/Particles.ts`, `core/Loop.ts`, `core/Events.ts` | three.js objects, Rapier, maths, game rules |
| Platform | `main.ts`, `core/Input.ts`, `audio/Sfx.ts`, `ui/Hud.ts`, `fx/PostFX.ts` | The DOM, the canvas, the renderer, Web Audio, pointer lock, gamepads |

The simulation never touches `window`, `document`, the renderer or an `AudioContext`. It receives input as a plain `Controls` object, and it reports what happened through events. That single discipline pays off three ways:

1. **Tests run without a browser.** The whole game, physics included, runs under Node. One test plays twenty simulated seconds: the mech walks, turns, jumps and fires every step, a wave of drones is cleared, the next wave spawns, and the test checks that every position stayed finite, the mech never sank through the floor, and the walls kept it inside the arena. It takes well under a second.
2. **Platform code is swappable.** Change the renderer to `WebGPURenderer`, replace HTML menus with a framework, or add touch controls, and the simulation does not change.
3. **Multiplayer and replays become possible.** A simulation driven only by fixed steps and input objects can be re-run from recorded inputs, or run on a server.

The dependency direction follows: platform code imports simulation code, never the reverse. If you find `game/` importing from `ui/`, an event is missing.

## 12.2 Folder layout and responsibilities

```
src/
  main.ts                 wires platform to simulation; the only file that sees everything
  core/
    Loop.ts               fixed-timestep loop (Chapter 7)
    Input.ts              devices to actions (Chapter 8)
    Events.ts             typed event bus
  world/
    Physics.ts            Rapier world and sync (Chapter 9)
    Arena.ts              level construction
  entities/
    Mech.ts               the player
    Drone.ts              enemies
  systems/
    Combat.ts             projectiles and damage
    Pickups.ts            salvage
  camera/ThirdPersonCamera.ts
  fx/ Particles.ts, PostFX.ts
  audio/Sfx.ts
  ui/Hud.ts
  game/Game.ts            owns the scene and all of the above; the game's rules and states
```

Each file has one job you can say in a sentence. When a file’s sentence needs “and”, split it.

## 12.3 Communicating with events

When a drone dies, several unrelated things should happen: an explosion sound, a particle burst, a kill counter, maybe an achievement. If the combat code called each of them directly, it would import audio, effects and interface code, breaking the rule above. Instead it announces what happened, and anything interested listens:

```ts
/** A tiny typed event bus. `EventMap` maps event names to payload types. */
export class EventBus<EventMap extends Record<string, unknown>> {
  private listeners = new Map<keyof EventMap, Set<(payload: never) => void>>();

  on<K extends keyof EventMap>(type: K, fn: (payload: EventMap[K]) => void): () => void {
    let set = this.listeners.get(type);
    if (!set) this.listeners.set(type, (set = new Set()));
    set.add(fn as (payload: never) => void);
    return () => set!.delete(fn as (payload: never) => void);
  }

  emit<K extends keyof EventMap>(type: K, payload: EventMap[K]): void {
    this.listeners.get(type)?.forEach((fn) => (fn as (p: EventMap[K]) => void)(payload));
  }

  clear(): void {
    this.listeners.clear();
  }
}

export interface GameEvents extends Record<string, unknown> {
  'player:damaged': { health: number; max: number };
  'player:died': undefined;
  'enemy:killed': { position: { x: number; y: number; z: number } };
  'scrap:collected': { part: string; total: number };
  'weapon:fired': { position: { x: number; y: number; z: number } };
  'hit:spark': { position: { x: number; y: number; z: number } };
}
```

The `GameEvents` interface is the contract between layers. TypeScript checks that every `emit` sends the right payload and every listener expects it: misspell an event name or forget a field and the build fails. `on` returns an unsubscribe function, so a screen that listens while open can clean up when closed. The platform layer wires events to effects in a few readable lines in `main.ts`:

```ts
game.events.on('player:damaged', ({ health, max }) => hud.setHealth(health, max));
game.events.on('weapon:fired', () => sfx.shoot());
game.events.on('enemy:killed', () => sfx.explosion());
game.events.on('scrap:collected', () => sfx.pickup());
```

Use events for things that *happened* and that several parts may care about. Do not use them for questions (“where is the player?”), which are better answered by a direct reference, and avoid long chains where one event’s handler emits another, which become hard to follow.

## 12.4 Game states

A game moves between a handful of states: title, playing, paused, game over. Making the state explicit, a single field, prevents a whole family of bugs, such as enemies shooting during the pause menu:

```ts
export type GameState = 'title' | 'playing' | 'paused' | 'over';
```

`Game.fixedUpdate` begins with `if (this.state !== 'playing') return;`, so nothing in the simulation advances in any other state, and a test confirms that input before `start()` does not move the mech. The platform layer decides transitions: the Play button calls `game.start()`, losing pointer lock sets `'paused'`, and the game itself sets `'over'` when the player’s health reaches zero and emits `player:died` so the interface can show the result. For a bigger game with many screens, a small state machine class with `enter` and `exit` hooks per state keeps each screen’s setup and teardown in one place.

## 12.5 Entities: classes now, ECS later

Scrap Arena models each kind of thing as a class (`Mech`, `Drone`) that owns its three.js objects and its physics body, with `fixedUpdate`, `render` and `dispose` methods. With a few dozen entities and a few kinds, that is the clearest design.

The alternative is an entity component system (ECS): entities are just IDs, components are plain data (Position, Velocity, Health), and systems loop over all entities that have a given set of components. ECS shines with thousands of entities and many combinations of behaviour, for example a sandbox where any object can be made flammable, collectable or explosive. Libraries such as bitECS and miniplex bring ECS to TypeScript. The game programming fundamentals book in this series compares the two approaches in depth. A Scrapborn-scale open world with many part types is a reasonable case for moving to ECS once the class approach starts to strain.

Whichever you use, keep data that designers tune separate from code. Scrap Arena’s salvage parts are a table, not a set of classes:

```ts
export const PARTS: Record<string, { slot: Slot; color: number; stats: Partial<PartStats> }> = {
  'sprinter-legs': { slot: 'legs', color: 0x4fc3f7, stats: { speed: 1.3, jump: 1.2 } },
  'plated-torso': { slot: 'torso', color: 0x9e9e9e, stats: { armor: 0.6 } },
  'rapid-cannon': { slot: 'arm', color: 0xffb74d, stats: { fireRate: 1.8 } },
};
```

Adding a part is one line, and the table could just as well be loaded from a JSON file that a designer edits.

## 12.6 Lifecycles and disposal

Everything that allocates must have a matching release, because GPU memory, physics objects and event listeners are not freed by the garbage collector when you drop your last reference:

| Resource | Created by | Released by |
| --- | --- | --- |
| Geometry, material, texture | `new` | `.dispose()` |
| Render target, composer | `new` | `.dispose()` |
| Rapier world, bodies, colliders, controllers | `world.create...` | `world.remove...`, `world.free()` |
| DOM event listener | `addEventListener` | `removeEventListener` |
| Event bus subscription | `bus.on` | the returned function |
| Animation loop | `setAnimationLoop(fn)` | `setAnimationLoop(null)` |

Give every class that creates resources a `dispose()` method that releases them, as `Mech`, `Drone`, `Combat`, `Physics`, `Input` and `Game` all do. `Game.dispose()` calls the others in turn, so restarting a level is `game.dispose(); game = new Game(R)`. Watch `renderer.info.memory` across several restarts: if the geometry or texture counts climb, something is not being disposed. Chapter 13’s `disposeObject` helper handles a whole tree.

Vite’s hot module replacement can re-run a module while the old one’s loop and listeners are still alive, producing two games running at once. For game code, a full reload on change is usually simpler and safer than hot replacement; if you do use it, release everything in an `import.meta.hot.dispose` callback.

## 12.7 Determinism and seeds

Random level generation is much easier to debug when a seed reproduces the same level every time. `Math.random()` cannot be seeded, so Scrap Arena uses a tiny seeded generator, mulberry32, for anything that shapes the level:

```ts
/** Deterministic pseudo-random numbers (mulberry32) so a seed always builds the same level. */
export function rng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```

A test confirms two generators with seed 42 produce identical sequences in the range 0 to 1. Show the seed on the game-over screen and let players type one in, and a bug report becomes “seed 1234, wave 3” instead of “it happened once”. Keep `Math.random()` for things that should differ each time and do not affect gameplay, such as spark directions.

## 12.8 Testing game code with Vitest

Vitest runs tests through Vite’s own module pipeline, so it understands TypeScript, extensionless imports and `three/addons/...` paths with no extra configuration. Install it and add a script:

```bash
$ npm install --save-dev vitest
```

```json
"scripts": { "test": "vitest run" }
```

A test file is a list of expectations. Here is the headless play-through mentioned above:

```ts
import { describe, it, expect } from 'vitest';
import * as THREE from 'three';
import { loadRapier } from '../src/world/Physics';
import { Game, NO_CONTROLS } from '../src/game/Game';

describe('Game (headless simulation)', () => {
  it('plays 20 simulated seconds: moves, fires, clears waves and stays numerically sane', async () => {
    const R = await loadRapier();
    const game = new Game(R);
    const fired: number[] = [];
    let died = false;
    game.events.on('weapon:fired', () => fired.push(1));
    game.events.on('player:died', () => (died = true));
    game.start();
    expect(game.wave).toBe(1);
    expect(game.drones.length).toBe(3);

    for (let i = 0; i < 20 * 60; i++) {
      const t = i / 60;
      game.fixedUpdate(1 / 60, { ...NO_CONTROLS, move: { x: Math.sin(t), y: 1 }, look: { x: 2, y: 0 }, fire: true, jump: i % 120 === 0 });
      game.render(1, 1 / 60);
      if (i === 300) game.drones.forEach((d) => (d.health = 0)); // clear wave 1 by force
    }
    expect(fired.length).toBeGreaterThan(50);
    expect(game.wave).toBeGreaterThanOrEqual(2);
    expect(game.kills).toBeGreaterThanOrEqual(3);
    const p = game.mech.position;
    expect([p.x, p.y, p.z].every(Number.isFinite)).toBe(true);
    expect(p.y).toBeGreaterThan(-0.05); // never sank through the floor
    expect(Math.abs(p.x)).toBeLessThan(30); // walls kept the mech in the 60 m arena
    expect(Math.abs(p.z)).toBeLessThan(30);
    expect(game.camera.position.toArray().every(Number.isFinite)).toBe(true);
    expect(typeof died).toBe('boolean');
    game.dispose();
  });
});
```

(The `THREE` import is used by the other tests in the same file.) What to test in a game, roughly in order of value:

1. **Maths you could get backwards:** camera directions, angle wrapping, coordinate conversions. Sign errors here feel like “the controls are weird” and are hard to pin down by playing.
2. **Systems with state:** input edge detection, cooldowns, pools, the game loop’s accumulator.
3. **Physics integration:** does the character stand on the floor, stop at walls, land after jumping? These caught both of the Rapier surprises in Chapter 9.
4. **Whole-game smoke tests:** run the simulation for a while with scripted input and assert nothing went wrong.

Rendering, audio and the DOM are better checked by eye in a browser, or with a headless browser and screenshot comparison if you have one available.

## Exercises

1. Add a `'wave:started'` event with the wave number, emit it from `Game`, and show a “Wave 3” banner in the HUD that fades out after two seconds.
2. Move the `PARTS` table into `public/parts.json` and load it at startup. Add a fourth part without changing any code.
3. Add a restart button to the game-over panel that disposes the old `Game` and creates a new one without reloading the page. Check `renderer.info.memory` after five restarts.
4. Record every `Controls` object passed to `fixedUpdate` during a play session, then replay them into a fresh `Game` with the same seed and check the mech ends up in the same position. What breaks determinism, and how would you fix it?
