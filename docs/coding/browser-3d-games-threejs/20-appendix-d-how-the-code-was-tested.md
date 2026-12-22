# Appendix D: How the code was tested


All 46 automated tests passed on 21 December 2026, the type checker reported no errors, and the production build succeeded. Nothing that draws pixels or plays sound was seen or heard running, because the writing environment had no browser with a GPU. This appendix lists exactly what ran, and how.

## D.1 Environment

| Item | Version |
| --- | --- |
| Operating system | Linux (container) |
| Node.js | 22.24.0 |
| three.js | 0.188.0 (r188), with `@types/three` 0.188.0 |
| Rapier | `@dimforge/rapier3d-compat` 0.21.0 |
| TypeScript | 7.1.2 |
| Vite | 8.4.5 |
| Vitest | 5.1.2 |

A headless browser could not be installed: the environment does not allow browser downloads. So the strategy was to test everything that does not need one, and to type-check and build everything that does.

## D.2 What was run

| Check | Command | Result |
| --- | --- | --- |
| Type-check every listing in strict mode | `npx tsc` | No errors |
| Production build of Scrap Arena | `npm run build` | Built: 596 kB game chunk (150 kB gzipped), 4,333 kB Rapier chunk (1,669 kB gzipped) |
| Serve the build and fetch every file | `npx vite preview` and HTTP requests | `index.html` and all three assets returned 200 |
| Upload zip structure | `zip -r` of `dist/` | `index.html` and `assets/` at the zip root; 1.8 MB |
| Automated tests | `npm test` | 46 tests in 9 files, all passed, in about one second |

## D.3 The tests

| File | Tests | What they cover | Chapter |
| --- | --- | --- | --- |
| `loop.test.ts` | 3 | Step counting and alpha, stall clamping, spiral-of-death guard | 7 |
| `input.test.ts` | 5 | One-step presses, auto-repeat, blur, diagonal normalisation, mouse accumulation, gamepad dead zone, disposal | 8 |
| `events.test.ts` | 1 | Typed delivery and unsubscribe | 12 |
| `physics.test.ts` | 13 | Falling box and interpolation; raycasts with exclusion; mech walking in two camera directions, strafing, jumping, wall collision, salvage stats, angle wrapping; spring-arm camera position, wall avoidance and turn direction; projectile hits, anti-tunnelling and pool exhaustion; seeded random numbers | 9, 8, 14, 12 |
| `physics-extras.test.ts` | 3 | Heightfield orientation against the terrain function, sensor events, collision groups | 9 |
| `snippets.test.ts` | 10 | Scene graph world positions, terrain geometry and normals, merging, instancing, materials, light-space shadow snapping, model normalisation, animation cross-fades and one-shots, picking, disposal, adaptive resolution | 2 to 8, 13 |
| `gltf.test.ts` | 1 | Parsing a hand-built glTF with `GLTFLoader` and playing its clip | 6, 7 |
| `game.test.ts` | 4 | A 20-second headless play-through; input ignored before start; particles; pickups | 10, 12, 14 |
| `solutions.test.ts` | 6 | Appendix A solutions for exercises 2.2, 3.2, 7.2, 8.4 and 15.3, and Chapter 7’s tween | Appendix A |

## D.4 Running three.js and Rapier under Node

Three.js’s core (maths, the scene graph, geometry, materials as objects, raycasting, animation) runs in Node without a browser, and Rapier’s compat build loads its embedded WebAssembly in Node too. Two small things were needed:

- **`ProgressEvent`.** `GLTFLoader` reports progress with the browser’s `ProgressEvent`, which Node lacks. The glTF test defines a minimal stand-in before loading:

```ts
// FileLoader reports progress with the browser's ProgressEvent; Node lacks it, so supply a minimal one.
if (!('ProgressEvent' in globalThis)) {
  (globalThis as any).ProgressEvent = class extends Event {
    lengthComputable: boolean; loaded: number; total: number;
    constructor(type: string, init: { lengthComputable?: boolean; loaded?: number; total?: number } = {}) {
      super(type);
      this.lengthComputable = !!init.lengthComputable;
      this.loaded = init.loaded ?? 0;
      this.total = init.total ?? 0;
    }
  };
}
```

- **Timestamps on the right clock.** `THREE.Timer` measures timestamps relative to `performance.now()` at its creation, as `requestAnimationFrame` timestamps are. Tests that drive the loop by hand use `performance.now()` as their base time, as Chapter 7 explains.

The tests also shaped the code. They exposed the two Rapier behaviours in Chapter 9 (colliders invisible to queries until the next step, and a character sinking when spawned touching the floor), a negative time delta when timestamps came from the wrong clock, and the one-step floating-point tolerance in exercise 7.2. Each fix is in the listings.

## D.5 Built but not run

These listings type-checked and are part of the successful build, but render, play audio or need browser APIs, so they were not run: `ch01-cube.ts` (Chapter 1), `resizeRendererToDisplaySize` (Chapter 2), the light rig (Chapter 4), `loadPbrTextures` and `useRoomEnvironment` (Chapter 5), the `Assets` loader with Draco, KTX2 and Meshopt decoders (Chapter 6), `makeFirstPerson` (Chapter 8), `createPostFX` (Chapter 10), `Sfx`, `attachEngineHum` and `Hud` (Chapter 11), `frameReport` and the WebGPU example (Chapter 13), and `main.ts` (Chapter 14). The light-space shadow snapping in Chapter 5 was tested with a stand-in renderer object, since only the shadow map settings are read.

## D.6 Getting the code

The book has no separate download. The game’s code is printed across the chapters: Chapter 1 has the setup files, Section 12.2 shows where each source file goes, and Chapter 14 brings the game together. Copy the listings into a new folder, run `npm install`, then `npm run dev` to play. The test files are not printed, but the table in Section D.3 lists what each one checks, and Chapter 12 shows how to write tests like them with Vitest.
