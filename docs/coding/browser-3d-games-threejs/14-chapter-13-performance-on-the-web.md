# Chapter 13: Performance on the web


A browser game must hold its frame rate on hardware you will never see, from a gaming desktop to a five-year-old laptop with integrated graphics, and it must download fast enough that players do not leave. This chapter is about measuring first, then fixing the usual suspects: draw calls, shader compilation, garbage, GPU memory, pixel count and download size. It ends with WebGPU.

## 13.1 The budget

At 60 frames per second, everything (input, game logic, physics, building the frame in JavaScript, and the GPU drawing it) must fit in 16.7 milliseconds. At 120 Hz it is 8.3. The browser needs some of that time for itself, so aim to finish your own work in about 10 to 12 ms on your target hardware.

The first question for any slow frame is *which processor is the bottleneck*:

| Symptom | Likely bound by | Quick test |
| --- | --- | --- |
| Frame rate rises sharply when the window is made small | GPU, fill rate (too many pixels or expensive shaders) | Set pixel ratio to 0.5; if frame time halves, you are pixel bound |
| Frame rate barely changes with window size | CPU: JavaScript, draw calls, physics | Record a Performance profile and look at the main thread |
| Regular hitches every few seconds | Garbage collection | Look for sawtooth memory and GC events in the profile |
| One long freeze when something appears for the first time | Shader compilation or texture upload | Warm up during loading (13.4) |
| Gets slower over minutes of play | A leak: objects, listeners or GPU resources not freed | Watch `renderer.info.memory` and heap snapshots |

## 13.2 Measuring

Use these tools, from quickest to deepest:

- **`renderer.info`.** After each render it holds the number of draw calls and triangles in the last frame, and counts of geometries, textures and shader programs alive on the GPU. A one-line report helps on screen during development:

```ts
/** A text summary of what the last frame cost. */
export function frameReport(renderer: THREE.WebGLRenderer): string {
  const { render, memory, programs } = renderer.info;
  return `calls ${render.calls}  tris ${render.triangles}  geo ${memory.geometries}  tex ${memory.textures}  programs ${programs?.length ?? 0}`;
}
```

With post-processing, the composer renders several times per frame and `info` resets on each call by default. Set `renderer.info.autoReset = false` and call `renderer.info.reset()` once at the start of each frame to see the whole frame’s totals.

- **stats.js** (`three/addons/libs/stats.module.js`) shows frames per second and milliseconds per frame in a corner.
- **The browser’s Performance panel.** Record a few seconds of play. The main-thread flame chart shows exactly which functions take time; look for long tasks, frequent garbage collection and layout work triggered by the interface.
- **Spector.js**, a browser extension, captures every WebGL call in one frame with its state and textures. It is the definitive answer to “how many draw calls, and why”.
- **Test on weak hardware.** A low-end Chromebook or an older phone tells you more than any profiler on a fast desktop.

## 13.3 Draw calls

In WebGL, each draw call costs JavaScript time in three.js and validation time in the browser’s graphics layer, so on most machines the CPU limit arrives long before the GPU’s triangle limit. Rough budgets for a smooth game: a few hundred draw calls on phones and low-end laptops, under about a thousand on desktops. Ways to reduce them, from Chapter 3 and beyond:

1. **Instancing** for many copies of one mesh: Scrap Arena’s 40 crates are one call.
2. **Merging** static scenery that shares a material.
3. **`BatchedMesh`** for many different static meshes with one material.
4. **Fewer materials.** A texture atlas lets many objects share one material, which allows merging.
5. **Culling.** Three.js skips objects outside the camera’s view automatically, but only per object, so split huge merged or instanced meshes into chunks.
6. **Level of detail.** `THREE.LOD` swaps a distant object for a simpler version, cutting triangles and sometimes draw calls.
7. **Shadows count double.** Every shadow caster is drawn again into the shadow map. Turn `castShadow` off on small or distant objects.

## 13.4 Shader compilation hitches

The first time a material is drawn with a particular combination of features (lights, shadows, fog, maps), three.js compiles a shader program, which can take tens of milliseconds and freeze a frame. Three tactics remove these hitches:

- **Warm up during loading.** After adding everything to the scene, call `await renderer.compileAsync(scene, camera)` behind the loading screen. It compiles all needed programs, using the parallel shader compilation extension where the browser supports it.
- **Keep the light count fixed.** Changing how many lights exist changes every lit shader (Chapter 4). Create lights up front and change intensity instead.
- **Pre-spawn effects.** Add one hidden explosion, projectile and pickup to the scene during warm-up so their materials compile before the first fight.

## 13.5 Garbage

JavaScript frees memory automatically, but collecting it takes time, and a game that allocates many short-lived objects every frame triggers frequent collections that show up as hitches. In three.js code the classic culprit is creating vectors in hot paths:

```ts
// Allocates two objects per enemy per frame:
const toPlayer = player.position.clone().sub(enemy.position);

// Allocation-free: reuse a scratch vector owned by the module.
const _tmp = new THREE.Vector3();
const toPlayerFast = _tmp.subVectors(player.position, enemy.position);
```

Scrap Arena deliberately keeps some `clone()` calls for readability; with a dozen drones they cost nothing measurable. When a profile shows garbage collection taking real time, convert the hottest loops to scratch objects. Pools (Chapter 10’s particles, Chapter 14’s projectiles) apply the same idea to whole objects: allocate once, reuse forever.

## 13.6 GPU memory and disposal

Removing an object from the scene leaves its geometry, materials and textures on the GPU. This helper frees a whole tree, counting each shared resource once:

```ts
// Chapter 13: measuring, freeing GPU memory, and adapting resolution to hold a frame rate.
import * as THREE from 'three';

/** Free everything an object tree owns on the GPU. three.js never does this for you. */
export function disposeObject(root: THREE.Object3D): { geometries: number; materials: number; textures: number } {
  const geometries = new Set<THREE.BufferGeometry>();
  const materials = new Set<THREE.Material>();
  const textures = new Set<THREE.Texture>();
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (mesh.geometry) geometries.add(mesh.geometry);
    if (mesh.material) {
      for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) {
        materials.add(m);
        for (const value of Object.values(m)) if (value instanceof THREE.Texture) textures.add(value);
      }
    }
  });
  geometries.forEach((g) => g.dispose());
  materials.forEach((m) => m.dispose());
  textures.forEach((t) => t.dispose());
  root.removeFromParent();
  return { geometries: geometries.size, materials: materials.size, textures: textures.size };
}
```

The test built two meshes sharing one geometry, one material and one texture used in two slots. The helper reported one of each and the geometry’s `dispose` event fired exactly once. Be careful with shared resources: disposing a tree that shares materials with objects still in the scene makes those objects re-upload the resources on their next render. Dispose shared assets only when the last user is gone, for example when leaving a level.

If the GPU runs out of memory, or the operating system resets the driver, the browser fires `webglcontextlost` on the canvas and everything on the GPU is gone. Listen for it, show a message, and either reload or rebuild your resources on `webglcontextrestored`. Phones do this more than you would expect when a game uses too much texture memory.

## 13.7 Pixels: resolution is the biggest dial

A full-screen game at device pixel ratio 2 on a 1440p display renders over 14 million pixels per frame, before post-processing multiplies that. The pixel ratio cap of 2 from Chapter 1 is the first fix. The next is to adapt resolution to the frame rate the device can actually hold:

```ts
/**
 * Dynamic resolution: if frames are slow for a while, render fewer pixels; if there is headroom, render more.
 * Uses a smoothed frame time so one hitch doesn't change the resolution.
 */
export class AdaptiveResolution {
  scale = 1;
  private avg = 1 / 60;
  private cooldown = 0;

  constructor(
    private readonly targetMs = 16.7,
    readonly min = 0.5,
    readonly max = 1,
  ) {}

  /** Feed the frame time in seconds; returns true when the scale changed. */
  update(frameDt: number): boolean {
    this.avg += (frameDt - this.avg) * 0.05;
    this.cooldown -= frameDt;
    if (this.cooldown > 0) return false;
    const ms = this.avg * 1000;
    let next = this.scale;
    if (ms > this.targetMs * 1.15) next = Math.max(this.min, this.scale - 0.1);
    else if (ms < this.targetMs * 0.8) next = Math.min(this.max, this.scale + 0.05);
    if (next === this.scale) return false;
    this.scale = Math.round(next * 100) / 100;
    this.cooldown = 1; // wait a second for the change to show up in the average
    return true;
  }

  apply(renderer: THREE.WebGLRenderer, basePixelRatio: number): void {
    renderer.setPixelRatio(basePixelRatio * this.scale);
  }
}
```

Three design choices stop it from oscillating. It smooths frame times so a single hitch does nothing. It waits a second after each change before judging again. And it steps down faster (0.1) than it steps up (0.05), with a gap between the two thresholds. The test simulated ten seconds at 30 frames per second: resolution fell to the 0.5 floor. Then twenty seconds at 120 frames per second brought it back to 1.0. When `update` returns true, call `apply` and then your resize function, since the post-processing composer must be resized too.

One caution: on a 120 Hz display, browsers call the loop 120 times a second, so a 16.7 ms target will see plenty of headroom. Measure frame time as the time your own frame work takes, or target the display’s actual rate.

## 13.8 Mobile and laptops

Phones and thin laptops throttle their processors when they get hot, so a game that runs at 60 for two minutes may drop to 40 after ten. Design for sustained performance:

- Default to a pixel ratio of 1 to 1.5 on phones, shadows at 1024 or off, and no post-processing; let players raise them.
- Prefer baked lighting, blob shadows and emissive materials over real-time lights.
- Keep textures at 1024 or below and use KTX2 compression (Chapter 6).
- Respect the frame rate the device holds: a steady 30 feels better than a frame rate that swings between 60 and 35.
- On laptops, `powerPreference: 'high-performance'` in the renderer options asks for the discrete GPU where there is one.

## 13.9 Download size

On the web, load time is part of performance. Scrap Arena’s production build, measured on 21 December 2026:

| File | Size | Gzipped |
| --- | --- | --- |
| Game code including three.js (`index-*.js`) | 596 kB | 150 kB |
| Rapier physics (`rapier-*.js`, compat build) | 4,333 kB | 1,669 kB |
| HTML and CSS | 1.4 kB | 0.8 kB |

Physics dominates. The compat package stores its 3.08 MB WebAssembly module as base64 text, which is a third larger and compresses worse: the raw `.wasm` file gzips to 1,171 kB against the compat chunk’s 1,669 kB. Switching to the standard `@dimforge/rapier3d` package with a Vite WebAssembly plugin saves roughly half a megabyte of download, and the browser can compile WebAssembly while it streams. For a portal with a 20 MB mobile limit the compat build is fine; for the fastest possible first load, switch.

Other ways to keep downloads small:

- **Load physics in parallel.** Scrap Arena’s dynamic `import()` already puts Rapier in its own chunk; start that import before you load models, so the two download together.
- **Import only what you use from addons.** Import individual files such as `three/addons/loaders/GLTFLoader.js`, never the `three/addons` barrel module, which pulls in far more.
- **Compress assets** with glTF Transform (Chapter 6) and keep audio small (Chapter 11).
- **Serve compressed.** itch.io, GitHub Pages and most hosts gzip or Brotli-compress JavaScript automatically.
- **Split by level.** Load the first level’s assets up front and the rest in the background.

## 13.10 WebGPU

WebGPU is the successor to WebGL: a modern graphics interface with compute shaders, lower driver overhead and features that WebGL never had. Three.js supports it through `WebGPURenderer`, imported from `three/webgpu`, which uses WebGPU where the browser offers it and automatically falls back to a WebGL 2 backend elsewhere:

```ts
// Chapter 13: the same scene on WebGPURenderer, which falls back to a WebGL 2 backend automatically.
import * as THREE from 'three/webgpu';

export async function startWebGPU(canvas: HTMLCanvasElement) {
  const renderer = new THREE.WebGPURenderer({ canvas, antialias: true });
  await renderer.init(); // picks WebGPU if the browser has it, otherwise WebGL 2
  renderer.setSize(innerWidth, innerHeight);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.1, 100);
  camera.position.set(0, 1, 3);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x444444, 2));
  const cube = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshStandardNodeMaterial({ color: 0x44aa88 }));
  scene.add(cube);
  renderer.setAnimationLoop(() => {
    cube.rotation.y += 0.01;
    renderer.render(scene, camera);
  });
  const backend = (renderer.backend as { isWebGPUBackend?: boolean }).isWebGPUBackend ? 'WebGPU' : 'WebGL 2';
  return { renderer, backend };
}
```

This listing type-checks and builds; it draws, so it was not run (see the preface). The ordinary `Mesh`, `Scene` and camera classes are the same; materials come in “node” versions such as `MeshStandardNodeMaterial`, and custom shaders are written in TSL, the three.js shading language, a TypeScript-friendly way of building shaders from functions that compiles to WGSL for WebGPU or GLSL for WebGL.

Should your game use it? For a new project in late 2026 that wants compute shaders (GPU particles, crowds, procedural terrain), heavy instancing or TSL-based effects, `WebGPURenderer` is a good choice, and its WebGL fallback means you do not lose players. For a game built on `ShaderMaterial` and `EffectComposer`, as most existing three.js games are, `WebGLRenderer` remains fully supported and the conversion means rewriting custom shaders and post-processing in TSL. Scrap Arena stays on `WebGLRenderer` because it is the path most readers’ existing code and tutorials follow.

## Exercises

1. Add `frameReport` and stats.js to Scrap Arena behind a debug key. Record the draw call count, then find and remove at least five calls.
2. Wire `AdaptiveResolution` into Scrap Arena’s render callback, including resizing the composer. Throttle the CPU in the browser’s Performance panel and watch resolution adapt.
3. Remove every per-frame allocation from `Game.fixedUpdate` and `Combat.fixedUpdate` using scratch vectors. Measure garbage collection before and after with a ten-second profile.
4. Switch Scrap Arena from `@dimforge/rapier3d-compat` to `@dimforge/rapier3d` with a WebAssembly plugin for Vite, and measure the new download size of the build.
