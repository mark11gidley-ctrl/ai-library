# Building 3D Browser Games with three.js

Dec 21, 2026 · @Mark Gidley

## Preface

This book teaches you to build real-time 3D games that run in a web browser, using three.js, TypeScript, the Vite build tool and the Rapier physics engine. By the last chapter you will have built, tested and published Scrap Arena, a small but complete third-person mech shooter in which you salvage parts from destroyed drones and bolt them onto your own machine.

A browser game has one huge advantage over every other platform: a link is the whole install. A player clicks, and two seconds later they are playing, on Windows, macOS, Linux, ChromeOS, and often a phone. The cost is that you work inside a sandbox with a fixed frame budget, a download that players feel, and APIs that behave slightly differently in each browser. This book is about doing well inside those limits.

### Who it is for

The book is for programmers who know a little JavaScript or TypeScript and want to make 3D games. You do not need prior 3D graphics experience: every concept, from a vertex to a shadow map, is introduced when it is first needed. You should be comfortable with functions, classes, arrays and `async`/`await`. If those are new, read the programming fundamentals book in this library first.

It is also written for people who already have a three.js project and want to make it into a game that holds together: a loop that behaves the same on a 60 Hz laptop and a 144 Hz monitor, physics that does not jitter, input that does not stick, assets that load quickly and memory that does not leak.

### Where it sits in the series

This is the second of five game development books in this library. The others are written to sit beside it, so this book keeps overlap small and points to them:

| Book | What it covers that this book does not repeat |
| --- | --- |
| Game programming fundamentals | Engine-independent ideas: game design loops, entity patterns, vector maths in depth, collision theory, game feel |
| Building 3D browser games with three.js (this book) | The web platform, three.js rendering, Rapier physics, browser input and audio, shipping to itch.io, portals and GitHub Pages |
| Unity and C# | A full commercial engine and editor workflow |
| Godot and GDScript | An open-source engine with an editor and scene system |
| Game AI | Steering, pathfinding, behaviour trees, utility AI and planning in depth |

Three.js is a rendering library, not an engine. Unity and Godot give you an editor, a scene format, physics, audio and a build pipeline in one box. With three.js you assemble those yourself. That is more work, but you control every byte the player downloads, and you learn how engines work underneath.

### How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. Rendering | 1 to 6 | Set up a project, draw scenes, build geometry, light them physically, add textures and shadows, and load glTF models |
| II. Making it a game | 7 to 11 | Run a fixed-timestep loop, animate characters, read keyboard, mouse and gamepad, simulate physics, add effects, sound and a user interface |
| III. Shipping | 12 to 15 | Structure a multi-file game, make it fast, build the complete Scrap Arena game, and publish it |

Read Part I in order. Part II chapters lean on each other but can be read in any order once Chapter 7 is done. Chapter 14 assembles everything into one game, and Chapter 15 ships it.

### Versions used

The web moves quickly, and three.js publishes a new numbered release roughly every month. Everything here was written and checked on 21 December 2026 against these exact versions:

| Tool | Version | Notes |
| --- | --- | --- |
| three.js | r188 (npm `three@0.188.0`) | Released 21 December 2026 |
| TypeScript types for three.js | `@types/three@0.188.0` | Matches the three.js release |
| Rapier physics | `@dimforge/rapier3d-compat@0.21.0` | WebAssembly physics engine |
| Vite | 8.4.5 | Dev server and production bundler |
| TypeScript | 7.1.2 | The native compiler, still run as `tsc` |
| Vitest | 5.1.2 | Test runner used for the book’s tests |
| Node.js | 22.24 LTS | Runs the tools, not the game |

Where three.js changed recently, the text says so. Three changes matter most if you learned three.js from older tutorials. `THREE.Clock` has been deprecated since r183 in favour of `THREE.Timer`. `PCFSoftShadowMap` was deprecated in r182 and removed in r186, so use `PCFShadowMap`, which is now soft too, with a shadow radius. And on the WebGPU side, `PostProcessing` was renamed `RenderPipeline` in r183. The official [migration guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide) lists every breaking change, release by release, and is worth reading whenever you upgrade.

### How the code was tested

Every code listing in this book comes from one project, the Scrap Arena game plus a folder of chapter snippets, and that project was type-checked, built and tested on 21 December 2026:

- `tsc` type-checked every listing in strict mode with no errors.
- `vite build` produced a working production bundle, which was served locally and every file returned correctly.
- 46 automated tests ran under Vitest in Node.js and all passed. They cover the game loop, input handling, scene graph maths, geometry, glTF loading and animation, the Rapier character controller, terrain colliders, sensors and collision groups, the camera, projectiles, pickups, particles, memory disposal, adaptive resolution, several exercise solutions, and a 20-second headless play-through of the whole game.

One thing could not be run in the writing environment: a real browser with a GPU. So nothing that draws pixels (the renderer, shadows, post-processing, Web Audio and the HTML interface) was watched running on screen. That code was type-checked against the official type definitions and built, and the logic around it was tested, but you are the first person to see it render. Listings that draw are marked as built but not run. Appendix D lists exactly what ran and how, and it shows a debugging habit worth stealing: keeping game logic separate from the browser so that most of a game can be tested without one.

### Conventions

- Code is TypeScript. If you prefer JavaScript, delete the type annotations and it will run.
- `$ command` is something you type in a terminal. Do not type the `$`.
- Distances are in metres, angles in radians, time in seconds, and +Y is up. This matches three.js, Rapier and the glTF file format, and mixing units is the most common source of “my game feels wrong” bugs.
- Each chapter ends with exercises. Worked solutions are in Appendix A.

### A note on Scrapborn

The running example is a mech game because one reader of this library is building one: Scrapborn, a free-roam three.js mech game in which you steal parts to grow your machine. Scrap Arena is deliberately small and its own thing, but the patterns in it (a part-based mech hierarchy, a heavy character controller, a spring-arm camera, salvage that changes stats) are the ones that kind of game needs. Wherever a pattern matters more for a bigger open-world game, the text says so.

## Chapter 1: Setting up a modern project

A modern three.js game is an ordinary web project: TypeScript source files, a development server that reloads the page as you save, and a bundler that turns your source into a few small files for players to download. Vite does both jobs, and this chapter gets a spinning, lit cube on screen with it.

### 1.1 What you need

| Tool | Why | How to get it |
| --- | --- | --- |
| Node.js 22 or 24 LTS | Runs Vite, TypeScript and the test runner on your machine | nodejs.org, or a version manager such as nvm or fnm |
| A code editor with TypeScript support | Autocompletion and errors as you type | VS Code works well out of the box |
| A current desktop browser | Chrome, Edge, Firefox or Safari, with developer tools | Test in at least two |
| A GPU driver that is not ancient | WebGL 2 runs on almost everything made since about 2015 | Update drivers if the browser reports WebGL as unavailable |

Node is only for your tools. The game itself runs in the player’s browser and never needs Node.

### 1.2 Creating the project

Vite ships a project generator. The `vanilla-ts` template is plain TypeScript with no user interface framework, which is what a game wants.

```bash
$ npm create vite@latest my-game -- --template vanilla-ts
$ cd my-game
$ npm install
$ npm install three
$ npm install --save-dev @types/three
$ npm run dev
```

The last command starts the development server and prints a local address, usually `http://localhost:5173`. Open it and you will see the template’s demo page. Leave the server running: every time you save a file, the page updates.

On 21 December 2026 the generator (create-vite 9.4.2) produced this `package.json`, to which the two install commands add `three` and `@types/three`:

```json
{
  "name": "my-game",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "devDependencies": {
    "typescript": "~7.1.2",
    "vite": "^8.4.5"
  }
}
```

The three scripts are the whole workflow. `dev` runs the server. `build` type-checks with `tsc`, then bundles into a `dist` folder. `preview` serves that `dist` folder locally so you can test exactly what players will download.

Three.js uses an unusual version scheme. Release r188 is published to npm as `0.188.0`, and every release can contain breaking changes, so the leading zero is honest. Pin an exact version in a game you intend to ship, and upgrade deliberately with the migration guide open.

### 1.3 Project layout

Delete the template’s demo files (`counter.ts`, the assets folder and the contents of `main.ts` and `style.css`) and aim for this shape. Chapter 12 explains the folders in depth.

```
my-game/
  index.html        the page: a canvas, an overlay for the HUD, one script tag
  public/           files copied to the build untouched (models, sounds, decoders)
  src/
    main.ts         wiring: renderer, loop, input, start the game
    style.css
    core/           loop, input, events, asset loading
    world/          physics, level building
    entities/       player, enemies
    systems/        combat, pickups
    fx/ audio/ ui/ camera/ game/
  tests/            Vitest tests for the parts that don't need a browser
  vite.config.ts
  tsconfig.json
```

Here is the page. The canvas fills the window and the `#hud` div sits on top of it for HTML user interface (Chapter 11).

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Scrap Arena</title>
    <link rel="stylesheet" href="./src/style.css" />
  </head>
  <body>
    <canvas id="game"></canvas>
    <div id="hud"></div>
    <script type="module" src="./src/main.ts"></script>
  </body>
</html>
```

The minimum CSS removes the page margin and scroll bars and makes the canvas fill the window:

```css
html, body { margin: 0; height: 100%; overflow: hidden; background: #000; }
#game { display: block; width: 100vw; height: 100vh; touch-action: none; }
```

`display: block` removes a few pixels of gap that inline canvases get below them. `touch-action: none` stops a touch screen from scrolling or zooming the page when the player drags on the game.

### 1.4 Configuring Vite and TypeScript

One Vite setting matters on day one: `base`. By default Vite writes absolute paths such as `/assets/index.js` into the built page, which breaks when the game is served from a sub-folder, as it is on itch.io, game portals and GitHub Pages project sites. A relative base avoids that:

```ts
import { defineConfig } from 'vite';

export default defineConfig({
  // Relative base so the build works on itch.io, portals and GitHub Pages sub-paths.
  base: './',
  build: {
    target: 'es2022',
    chunkSizeWarningLimit: 1500,
  },
});
```

The `es2022` target allows top-level `await` in `main.ts`, which is convenient for loading the physics engine before the game starts. Every browser that supports WebGL 2 well also supports ES2022.

The TypeScript configuration used for every listing in this book is strict. Strict mode catches the bugs that are most painful to find at runtime, such as reading a property of something that might be `null`.

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "types": ["vite/client"],
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "isolatedModules": true,
    "skipLibCheck": true,
    "noEmit": true
  },
  "include": ["src", "tests", "snippets"]
}
```

`noEmit` is there because Vite, not `tsc`, produces the JavaScript. `tsc` only checks types. `moduleResolution: "bundler"` lets you write imports without file extensions, the way Vite expects.

### 1.5 The three objects every scene needs

Every three.js program has the same three parts:

1. A **renderer**, which owns the `<canvas>` and the GPU connection, and draws.
2. A **scene**, a tree of objects: meshes, lights, cameras, groups.
3. A **camera**, which says where the scene is viewed from and how it is projected onto the flat screen.

Each frame you call `renderer.render(scene, camera)`. Everything else is detail. Here is the smallest complete program, a lit cube that spins at the same speed on every display:

```ts
// Chapter 1: the smallest complete three.js program.
import * as THREE from 'three';

export function startCube(canvas: HTMLCanvasElement) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x202530);

  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 100);
  camera.position.set(0, 1.5, 4);
  camera.lookAt(0, 0, 0);

  const cube = new THREE.Mesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ color: 0xff8a3d, roughness: 0.4, metalness: 0.2 }),
  );
  scene.add(cube);

  scene.add(new THREE.AmbientLight(0xffffff, 0.4));
  const sun = new THREE.DirectionalLight(0xffffff, 2);
  sun.position.set(3, 5, 2);
  scene.add(sun);

  const timer = new THREE.Timer();
  timer.connect(document);
  renderer.setAnimationLoop((time) => {
    timer.update(time);
    const dt = timer.getDelta();
    cube.rotation.x += 0.6 * dt; // radians per second, so speed is the same on every display
    cube.rotation.y += 0.9 * dt;
    renderer.render(scene, camera);
  });

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });
  return { renderer, scene, camera, cube };
}
```

Save it as `src/cube.ts` and call it from `src/main.ts`:

```ts
import './style.css';
import { startCube } from './cube';

startCube(document.querySelector<HTMLCanvasElement>('#game')!);
```

This listing type-checks and builds; it draws, so it was not run in the writing environment (see the preface).

Walk through it line by line, because every later chapter builds on these lines.

- `antialias: true` asks the browser for multisampled anti-aliasing, which smooths jagged edges. It is cheap on most hardware. When you add post-processing (Chapter 10) you will switch it off and anti-alias in a pass instead.
- `setPixelRatio` matters on high-density screens. A phone with a device pixel ratio of 3 would otherwise render nine times as many pixels as its CSS size. Capping at 2 is the most common performance fix in three.js games.
- `PerspectiveCamera(60, aspect, 0.1, 100)` takes a vertical field of view in degrees, the aspect ratio, and the near and far clipping distances in metres. Keep the ratio of far to near modest: depth precision is spread across that range, and a near plane of 0.0001 causes flickering surfaces (“z-fighting”).
- `MeshStandardMaterial` is physically based: it needs light to be seen. Remove both lights and the cube turns black. Chapter 4 covers why.
- `renderer.setAnimationLoop` calls your function once per display refresh, using the browser’s `requestAnimationFrame` underneath. It passes a timestamp in milliseconds, and it also drives WebXR sessions, which a bare `requestAnimationFrame` does not.
- `THREE.Timer` turns timestamps into a frame delta in seconds. Since r183 it replaces the deprecated `THREE.Clock`. Calling `timer.connect(document)` makes it use the Page Visibility API, so switching tabs for a minute does not produce a one-minute delta when you come back.

The most important habit in the listing is `rotation += speed * dt`. Display refresh rates vary from 30 Hz to 240 Hz. Code that adds a fixed amount per frame runs four times faster on a 240 Hz monitor than a 60 Hz one. Always scale motion by elapsed time. Chapter 7 goes further, with a fixed timestep for physics and game rules.

### 1.6 The coordinate system

Three.js uses a right-handed coordinate system: +X points right, +Y points up, and +Z points out of the screen toward you. A camera looks down its own -Z axis. glTF models and the Rapier physics engine use the same convention, with one unit meaning one metre.

Rotations are in radians. `Math.PI` is a half turn, `Math.PI / 2` a quarter. Positive rotation follows the right-hand rule: point your right thumb along the axis, and your fingers curl in the positive direction. So a positive rotation around Y turns an object anticlockwise when you look down from above.

Add `scene.add(new THREE.AxesHelper(2))` while you work. It draws red, green and blue lines along X, Y and Z, and it settles most “which way is forward?” arguments immediately.

### 1.7 Without a build step

You can use three.js with no tools at all, using an import map to tell the browser where the modules live. This is handy for a quick experiment or a game jam, but you lose TypeScript checking, minification, tree-shaking and asset hashing, so this book uses Vite.

```html
<script type="importmap">
{ "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.188.0/examples/jsm/"
} }
</script>
<script type="module">
  import * as THREE from 'three';
  import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
  // ...
</script>
```

The `three/addons/` path is worth noticing either way. Everything that is not in three.js core lives in `examples/jsm` and is imported as `three/addons/...`: controls, loaders, post-processing passes, helpers and utilities. With npm the same import paths work, because the package declares them in its exports map.

### 1.8 Tools to keep open

- **Browser developer tools.** The console shows three.js warnings, which are usually precise. Read them: “PCFSoftShadowMap has been removed” tells you exactly what to change.
- **lil-gui**, shipped with three.js as `three/addons/libs/lil-gui.module.min.js`, gives you sliders for tweaking light intensity, speed or field of view while the game runs.
- **stats.js**, shipped as `three/addons/libs/stats.module.js`, draws a small frame-rate graph.
- **Spector.js**, a browser extension, captures one WebGL frame and lists every draw call. Chapter 13 uses it.

### Exercises

1. Change the cube to a `THREE.TorusKnotGeometry(0.6, 0.2, 128, 16)` and the background to a colour of your choice. Then make it rotate exactly once every four seconds around Y.
2. Add an `AxesHelper` and move the camera to `(4, 3, 4)`. Which colour of axis points toward the bottom-left of the screen?
3. Replace `setAnimationLoop` with a hand-written `requestAnimationFrame` loop that still passes the timestamp to the timer. What does `setAnimationLoop(null)` do, and why is it useful for a pause menu?
4. Open the developer tools, set the device pixel ratio to 3 in device emulation, and remove the `Math.min` cap. How many times more pixels are drawn than with the cap?

## Chapter 2: Scenes, cameras and the renderer

A three.js scene is a tree of objects, and each object’s position is relative to its parent. Get this one idea right and a mech’s cannon follows its arm, which follows its torso, which follows its hips, without you writing a line of trigonometry.

### 2.1 Object3D: the base of everything

Meshes, lights, cameras, groups and the scene itself all inherit from `THREE.Object3D`. Every one of them has the same transform properties:

| Property | Type | Meaning |
| --- | --- | --- |
| `position` | `Vector3` | Offset from the parent, in metres |
| `rotation` | `Euler` | Rotation in radians around X, Y and Z, applied in the order given by `rotation.order` (default `'XYZ'`) |
| `quaternion` | `Quaternion` | The same rotation as a quaternion. Changing one updates the other |
| `scale` | `Vector3` | Scale along each local axis |
| `matrix` | `Matrix4` | The local transform, rebuilt from the three above before rendering |
| `matrixWorld` | `Matrix4` | The transform all the way to the scene root |

Use `rotation` when you think in angles, for example a turret’s yaw. Use `quaternion` when you blend or interpolate rotations, because interpolating Euler angles takes strange paths and suffers gimbal lock, where two axes line up and you lose a degree of freedom. For a character that only turns around Y, Euler angles are fine. Set `rotation.order = 'YXZ'` for a first-person camera, so yaw is applied before pitch and the horizon stays level.

### 2.2 The scene graph

Adding an object to another makes it a child. Its transform is then relative to the parent, and three.js multiplies the matrices down the tree for you each frame. Here is a turret: a base that yaws, a yoke that pitches, a barrel, and an empty marker at the muzzle.

```ts
// Chapter 2: transforms, the scene graph and canvas sizing.
import * as THREE from 'three';

/** A turret: base yaws, barrel pitches, muzzle is a child marker at the barrel tip. */
export function buildTurret() {
  const base = new THREE.Group();
  base.name = 'base';
  const yoke = new THREE.Group();
  yoke.position.y = 1;
  base.add(yoke);
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 2), new THREE.MeshStandardMaterial());
  barrel.rotation.x = Math.PI / 2; // cylinders are built along Y; lay it along +Z
  barrel.position.z = 1;
  yoke.add(barrel);
  const muzzle = new THREE.Object3D();
  muzzle.position.z = 2;
  yoke.add(muzzle);
  return { base, yoke, muzzle };
}
```

To aim, you only rotate two objects. To spawn a bullet, ask the muzzle where it is in the world:

```ts
const { base, yoke, muzzle } = buildTurret();
base.position.set(10, 0, 0);
base.rotation.y = Math.PI / 2; // face +X
yoke.rotation.x = -Math.PI / 4; // pitch up 45 degrees
base.updateMatrixWorld(true);
const p = muzzle.getWorldPosition(new THREE.Vector3());
// p is (10 + 1.414, 1 + 1.414, 0)
```

This was run as a test, and the muzzle came out at (11.414, 2.414, 0), exactly as the geometry predicts: two metres along a barrel pitched up 45 degrees adds the square root of 2 to both X and Y. Note `updateMatrixWorld(true)`. Three.js refreshes world matrices just before rendering, so if you read a world position in game logic between frames, refresh it first or you will get last frame’s value.

A few scene graph tools you will use constantly:

- `group.add(child)` re-parents and keeps the child’s *local* transform, so it jumps. `group.attach(child)` re-parents and keeps its *world* transform, so it stays put. Use `attach` when a mech picks up a part from the ground.
- `object.getObjectByName('cannon')` finds a descendant by name. Name things you load from glTF in your modelling tool, and you can find them in code.
- `object.traverse(fn)` visits every descendant. It is how you switch on shadows for a whole loaded model.
- `object.visible = false` hides an object and all its children, and skips them when rendering.
- `object.userData` is a plain object for your own data. glTF “extras” from Blender custom properties arrive here.
- `object.layers` lets a camera or raycaster include or ignore groups of objects, for example a minimap camera that sees only icons.

### 2.3 Cameras

Three.js has two cameras you will use in games.

**PerspectiveCamera** mimics an eye: distant things look smaller. Its field of view (FOV) is vertical, in degrees. Typical game values:

| Game type | Vertical FOV | Why |
| --- | --- | --- |
| Third-person action | 55 to 70 | Enough context around the character without distortion |
| First-person shooter | 70 to 80 (around 100 to 110 horizontal on 16:9) | Peripheral awareness; too low causes motion sickness for some players |
| Racing | 50 to 65, widened slightly with speed | A small FOV increase sells speed |
| Strategy, top-down | 30 to 45 from high up, or orthographic | Flatter perspective keeps the map readable |

After changing `fov`, `aspect`, `near` or `far`, call `camera.updateProjectionMatrix()`. Forgetting this is the most common reason a resize “does nothing”.

**OrthographicCamera** has no perspective: parallel lines stay parallel and size does not change with distance. Use it for isometric games, strategy maps, 2D games drawn with 3D tools, and shadow cameras (which are orthographic internally). Its constructor takes the edges of the view box: `new THREE.OrthographicCamera(left, right, top, bottom, near, far)`. To keep a constant zoom when the window resizes, recompute `left` and `right` from the aspect ratio.

### 2.4 The renderer

`WebGLRenderer` draws with WebGL 2, which almost every browser in use supports. Three.js also has `WebGPURenderer`, covered in Chapter 13, which uses WebGPU where available and falls back to WebGL 2.

Renderer settings worth knowing from the start:

| Setting | Default | What it does |
| --- | --- | --- |
| `outputColorSpace` | `SRGBColorSpace` | Converts the linear colours used for lighting into sRGB for the screen. Leave it |
| `toneMapping` | `NoToneMapping` | Maps bright HDR colours into the displayable range. `ACESFilmicToneMapping`, `AgXToneMapping` and `NeutralToneMapping` are good game choices |
| `toneMappingExposure` | `1` | Overall brightness when tone mapping is on |
| `shadowMap.enabled` | `false` | Switch on to allow shadows (Chapter 5) |
| `setPixelRatio(n)` | `1` | Rendered pixels per CSS pixel. Cap at 2 |
| `setClearColor(color, alpha)` | black | What empty pixels are filled with, if the scene has no background |
| `info` |  | Draw calls, triangles and GPU memory counts from the last frame (Chapter 13) |

Colour management deserves a sentence of its own, because getting it wrong makes everything look washed out or too dark. Lighting maths must happen in *linear* colour, where doubling a number doubles the light. Screens and image files use *sRGB*, a non-linear encoding. Three.js handles the conversions if you tell it which textures hold colour (Chapter 5). Colours you type in code, like `0xff8a3d`, are treated as sRGB and converted for you.

### 2.5 Sizing the canvas properly

The canvas has two sizes: its CSS size on the page, and its drawing buffer size in real pixels. The resize handler in Chapter 1 assumes the canvas fills the window. A more robust approach, which also works for a canvas inside a page layout or an itch.io embed, checks the canvas’s own size each frame and resizes only when it has changed:

```ts
/** Resize the drawing buffer only when the CSS size changed. Works for any canvas, not just full-window. */
export function resizeRendererToDisplaySize(renderer: THREE.WebGLRenderer, camera: THREE.PerspectiveCamera): boolean {
  const canvas = renderer.domElement;
  const dpr = Math.min(window.devicePixelRatio, 2);
  const width = Math.floor(canvas.clientWidth * dpr);
  const height = Math.floor(canvas.clientHeight * dpr);
  const needResize = canvas.width !== width || canvas.height !== height;
  if (needResize) {
    renderer.setSize(width, height, false); // false: leave the CSS size alone
    camera.aspect = canvas.clientWidth / canvas.clientHeight;
    camera.updateProjectionMatrix();
  }
  return needResize;
}
```

Call it at the top of every frame. Passing `false` as the third argument to `setSize` matters: it stops three.js from writing an inline CSS size onto the canvas, which would fight your stylesheet. Because this helper multiplies by the pixel ratio itself, leave the renderer’s own pixel ratio at 1 when you use it.

### 2.6 One frame, step by step

When you call `renderer.render(scene, camera)`, three.js:

1. Updates every world matrix that has changed (`scene.updateMatrixWorld()`).
2. Builds the camera’s view frustum and skips objects whose bounding sphere lies outside it (frustum culling).
3. Sorts the visible objects: opaque ones front to back, so hidden pixels can be rejected early, then transparent ones back to front, so blending looks right.
4. Compiles any shader programs it has not seen before. This can stall a frame the first time a material appears. Chapter 13 shows how to warm shaders up during loading.
5. Issues one draw call per mesh and material pair, setting uniforms such as matrices and light data.

That last point is the root of most three.js performance work: the number of draw calls, not the number of triangles, is usually what limits a browser game. Chapter 3 introduces instancing and merging to cut it.

### Exercises

1. Build a three-level hierarchy: a planet that spins, a moon that orbits the planet, and a satellite that orbits the moon. Use only `rotation.y` on three groups.
2. Using the turret, write a function `aimAt(target: Vector3)` that sets the base’s yaw and the yoke’s pitch so the barrel points at the target. Hint: use `Math.atan2`, and remember the base may itself be moved.
3. Swap the perspective camera in Chapter 1 for an `OrthographicCamera` that shows a 6 metre tall slice of the world and keeps that height when the window is resized.
4. Explain in one sentence each why `group.add` and `group.attach` give different results when a mech picks up a part lying on the ground.

## Chapter 3: Geometry and meshes

A mesh is a geometry (the shape) plus a material (how its surface responds to light). This chapter covers the shape half: the built-in primitives, how geometry is stored in GPU buffers, how to build your own, and the two techniques that keep a scene full of objects fast, merging and instancing.

### 3.1 Built-in geometry

Three.js includes parametric shapes that are perfect for prototypes, level blockouts and stylised games. Scrap Arena’s mech, crates, walls and drones are all built from them.

| Geometry | Key parameters | Typical game use |
| --- | --- | --- |
| `BoxGeometry` | width, height, depth, segments | Crates, walls, blockout |
| `SphereGeometry` | radius, width and height segments | Projectiles, planets, pickups |
| `CylinderGeometry` | top and bottom radius, height | Barrels, pillars, gun barrels |
| `CapsuleGeometry` | radius, length | Character placeholders; matches a physics capsule |
| `PlaneGeometry` | width, height, segments | Floors, water, terrain base |
| `TorusGeometry`, `TorusKnotGeometry` | radius, tube | Rings, test objects |
| `IcosahedronGeometry`, `OctahedronGeometry`, `DodecahedronGeometry` | radius, detail | Low-poly rocks, gems, drones |
| `ConeGeometry` | radius, height | Markers, spikes |
| `ExtrudeGeometry`, `LatheGeometry`, `TubeGeometry` | a 2D shape or path | Logos, vases, pipes along curves |

All of them build a `BufferGeometry` on the CPU when constructed. Construct each shape once and share it between meshes. A hundred crates should share one `BoxGeometry`, not create a hundred.

### 3.2 How geometry is stored

A `BufferGeometry` is a set of named attributes, each a typed array the GPU reads directly:

| Attribute | Components | Meaning |
| --- | --- | --- |
| `position` | 3 (x, y, z) | Vertex positions in the mesh’s local space |
| `normal` | 3 | The direction the surface faces at each vertex, used for lighting |
| `uv` | 2 (u, v) | Texture coordinates, 0 to 1 across an image |
| `color` | 3 or 4 | Optional per-vertex colour (set `vertexColors: true` on the material) |
| `skinIndex`, `skinWeight` | 4 | Which bones move each vertex, and how much (skinned characters) |

An optional **index** lists which vertices make each triangle, three indices per triangle. Without an index, every three vertices form a triangle and shared corners are duplicated. With one, a vertex shared by six triangles is stored once.

Triangle **winding order** decides which side is the front. Three.js treats a triangle as front-facing when its vertices go anticlockwise as you look at it. Materials draw only the front side by default (`side: THREE.FrontSide`), so a triangle wound the wrong way is invisible from where you expect to see it. If a surface you built disappears, flip two indices or set `side: THREE.DoubleSide` while debugging.

### 3.3 Building your own: a heightfield terrain

Custom geometry is the way to make terrain, procedural levels, roads and debris. This function builds a square heightfield from any height function:

```ts
// Chapter 3: custom BufferGeometry, merging and instancing.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/** A heightfield terrain: (segments+1)^2 vertices, 2 triangles per cell, indexed. */
export function makeTerrain(size: number, segments: number, height: (x: number, z: number) => number) {
  const verts = segments + 1;
  const positions = new Float32Array(verts * verts * 3);
  const uvs = new Float32Array(verts * verts * 2);
  for (let iz = 0; iz < verts; iz++) {
    for (let ix = 0; ix < verts; ix++) {
      const i = iz * verts + ix;
      const x = (ix / segments - 0.5) * size;
      const z = (iz / segments - 0.5) * size;
      positions.set([x, height(x, z), z], i * 3);
      uvs.set([ix / segments, 1 - iz / segments], i * 2);
    }
  }
  const indices: number[] = [];
  for (let iz = 0; iz < segments; iz++) {
    for (let ix = 0; ix < segments; ix++) {
      const a = iz * verts + ix;
      const b = a + 1;
      const c = a + verts;
      const d = c + 1;
      // Counter-clockwise when seen from above (+Y), so faces point up.
      indices.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
  return geo;
}
```

Use it with any function of x and z. Layered sine waves give gentle hills; for natural terrain use a noise function such as simplex noise (`three/addons/math/SimplexNoise.js`):

```ts
const terrain = new THREE.Mesh(
  makeTerrain(200, 128, (x, z) => Math.sin(x * 0.05) * 4 + Math.cos(z * 0.07) * 3),
  new THREE.MeshStandardMaterial({ color: 0x5f7a45, roughness: 0.95 }),
);
```

A test built a flat 4-by-4 terrain and checked it: 25 vertices, 96 indices (16 cells, 2 triangles each, 3 indices each), and every computed normal pointing straight up. That last check is how you catch a winding-order mistake, because reversed triangles produce normals pointing down.

Three details from the listing are worth keeping:

- `computeVertexNormals()` averages the face normals around each shared vertex, which gives smooth shading. For a faceted low-poly look, call `geo.toNonIndexed()` first, so no vertices are shared, then compute normals.
- `computeBoundingSphere()` gives frustum culling and raycasting a bound to test against. If you later move vertices, recompute it, or the object may vanish when its old bound leaves the view.
- If you change vertex data after the first render, set `attribute.needsUpdate = true` so three.js uploads it again. For data that changes every frame, mark the attribute with `setUsage(THREE.DynamicDrawUsage)` as Chapter 10’s particle system does.

For a game you also need the physics shape of the terrain. Rapier has a heightfield collider that takes the same grid of heights, so generate the heights once and feed both. Chapter 9 covers colliders.

### 3.4 Cutting draw calls: merging

Each mesh costs at least one draw call, and each draw call costs CPU time in JavaScript and in the browser’s graphics layer, which validates every WebGL call for security. Several hundred draw calls is comfortable on a desktop; a few thousand is where frame rates drop, sooner on phones.

When several static pieces share one material, merge their geometry into one. This barrier is four boxes but one draw call:

```ts
/** Bake several static parts that share a material into one geometry: one draw call instead of many. */
export function mergeBarrier(): THREE.BufferGeometry {
  const parts = [-1.5, 0, 1.5].map((x) => new THREE.BoxGeometry(0.3, 1.2, 0.3).translate(x, 0.6, 0));
  parts.push(new THREE.BoxGeometry(3.6, 0.2, 0.2).translate(0, 1.0, 0));
  const merged = mergeGeometries(parts)!;
  parts.forEach((p) => p.dispose());
  return merged;
}
```

`translate` moves the vertices themselves, not an object, so each part is baked into position before merging. The merged result here has 96 vertices (a box has 24, because each face has its own corners for sharp normals), as the test confirmed. The trade-off: a merged mesh is culled as a whole and its parts cannot move separately. Merge static scenery, not things that move.

### 3.5 Cutting draw calls: instancing

When you need many copies of the same geometry and material, each with its own position, rotation, scale or colour, use `InstancedMesh`. The GPU draws every copy in one call.

```ts
/** 10,000 rocks in one draw call. Each instance gets its own matrix and colour. */
export function makeRockField(count: number, area: number, seed = 1) {
  let s = seed;
  const rand = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  const mesh = new THREE.InstancedMesh(
    new THREE.DodecahedronGeometry(0.5),
    new THREE.MeshStandardMaterial({ roughness: 1 }),
    count,
  );
  const dummy = new THREE.Object3D();
  const color = new THREE.Color();
  for (let i = 0; i < count; i++) {
    dummy.position.set((rand() - 0.5) * area, 0, (rand() - 0.5) * area);
    dummy.rotation.set(rand() * Math.PI, rand() * Math.PI, 0);
    dummy.scale.setScalar(0.3 + rand());
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, color.setHSL(0.08, 0.15, 0.3 + rand() * 0.2));
  }
  mesh.instanceMatrix.needsUpdate = true;
  mesh.computeBoundingSphere(); // needed for frustum culling to see all instances
  return mesh;
}
```

The `dummy` object is the usual trick: set position, rotation and scale on a throwaway `Object3D`, let it compose the matrix, and copy that into the instance. Things to know about instancing:

- To move an instance later, call `setMatrixAt` again and set `instanceMatrix.needsUpdate = true`.
- `computeBoundingSphere()` makes the bound cover all instances. Without it, culling uses only the base geometry’s bound and the whole field can disappear when the origin leaves the screen.
- Instances are culled together. A field spread across a huge level is drawn even when only one rock is on screen. Split large fields into a grid of `InstancedMesh` chunks so culling can skip whole chunks.
- Raycasting an `InstancedMesh` returns an `instanceId` on each hit, so you can tell which crate was shot.
- `mesh.count` can be lowered to draw only the first N instances, which is useful for pools of bullets or effects.

Scrap Arena draws its 40 crates as one `InstancedMesh` (Chapter 14). For objects with *different* geometries that share a material, three.js also has `BatchedMesh`, which packs many geometries into one buffer and draws them with one call. It suits city blocks or modular level kits where pieces vary.

### 3.6 Groups and multiple materials

A geometry can be split into **groups**, each drawn with a different material from an array: `new THREE.Mesh(geometry, [materialA, materialB])`. `BoxGeometry` creates six groups, one per face, so passing six materials gives a die. Each group is a separate draw call, so this is a convenience, not an optimisation.

### 3.7 Freeing geometry

Geometry lives in GPU memory until you call `geometry.dispose()`. Removing a mesh from the scene does *not* free it. A game that builds and removes levels without disposing will slowly run out of GPU memory, especially on phones. Chapter 13 gives a helper that disposes a whole object tree safely, including shared resources.

### Exercises

1. Modify `makeTerrain` so it also returns the raw `Float32Array` of heights in row order, ready to pass to a physics heightfield.
2. Write `heightAt(x, z)` for the terrain that bilinearly interpolates between the four nearest grid heights, so a character or a camera can stand on it without a raycast.
3. Build a picket fence of 50 posts as an `InstancedMesh`. Then make one post fall over when clicked, using the `instanceId` from a raycast.
4. Measure: create 2,000 separate meshes, then the same 2,000 as one `InstancedMesh`. Compare `renderer.info.render.calls` and the frame time in each case.

## Chapter 4: Materials, PBR and lighting

Three.js’s default materials are physically based: you describe what a surface is made of, and the renderer works out how it reacts to any light. Learn four numbers (colour, metalness, roughness, emissive) and a light rig of three lights, and almost every surface in an action game is covered.

### 4.1 The material family

| Material | Lighting model | Cost | Use it for |
| --- | --- | --- | --- |
| `MeshBasicMaterial` | None (unlit) | Lowest | UI in 3D, bullets, glowing effects, debug |
| `MeshLambertMaterial` | Diffuse only | Low | Very low-end targets, matte stylised scenes |
| `MeshPhongMaterial` | Diffuse plus a simple highlight | Low | Older or stylised looks |
| `MeshToonMaterial` | Banded cel shading | Low | Cartoon games |
| `MeshStandardMaterial` | Physically based (metal/rough) | Medium | The default for almost everything |
| `MeshPhysicalMaterial` | Standard plus clearcoat, transmission, sheen, iridescence | Higher | Glass, car paint, fabric, hero props |
| `MeshNormalMaterial`, `MeshDepthMaterial` | Debug views | Lowest | Checking normals and depth |
| `ShaderMaterial` | Your own GLSL | Varies | Water, force fields, custom effects |

Materials, like geometries, should be shared. Every distinct material can mean a distinct shader program and breaks batching. Twenty crates with twenty identical `MeshStandardMaterial` objects cost more than twenty crates sharing one.

### 4.2 Physically based rendering in four numbers

Physically based rendering (PBR) models light the way it behaves: a surface cannot reflect more light than hits it, smooth surfaces give sharp reflections and rough ones blurry reflections, and metals reflect in their own colour while non-metals reflect white. Three.js uses the metallic-roughness model, the same one glTF uses, so models from Blender look the same in your game.

| Property | Range | What it means |
| --- | --- | --- |
| `color` | any colour | For non-metals, the diffuse colour. For metals, the colour of reflections |
| `metalness` | 0 to 1 | 0 for paint, plastic, wood, rubber, skin, stone. 1 for bare metal. In-between values are mostly for blending at edges such as worn paint |
| `roughness` | 0 to 1 | 0 is a mirror, 1 completely matte. Most real surfaces sit between 0.3 and 0.9 |
| `emissive`, `emissiveIntensity` | colour, number | Light the surface gives off itself, unaffected by scene lighting. Screens, LEDs, engine glow |

Here is a palette for a mech game, used throughout the book:

```ts
// Chapter 4: physically based materials and a game-friendly light rig.
import * as THREE from 'three';

export function materialSamples() {
  return {
    paintedMetal: new THREE.MeshStandardMaterial({ color: 0xb33a2b, metalness: 0.6, roughness: 0.45 }),
    rawSteel: new THREE.MeshStandardMaterial({ color: 0xaaaaaa, metalness: 1.0, roughness: 0.25 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x111111, metalness: 0.0, roughness: 0.95 }),
    glowingCore: new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x33ccff, emissiveIntensity: 3 }),
    cockpitGlass: new THREE.MeshPhysicalMaterial({
      color: 0x88ccff, metalness: 0, roughness: 0.05, transmission: 0.9, thickness: 0.05, ior: 1.5,
    }),
    clearcoatPaint: new THREE.MeshPhysicalMaterial({ color: 0x1f6feb, metalness: 0.5, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.1 }),
    unlitUi: new THREE.MeshBasicMaterial({ color: 0xffffff }),
  };
}
```

Three observations. First, fully metallic surfaces look dark and dull unless there is something to reflect, which is why Chapter 5’s environment map matters so much for metal. Second, `emissiveIntensity: 3` pushes the colour above 1.0, which is meaningless on a screen but exactly what bloom (Chapter 10) looks for: only pixels brighter than the threshold glow. Third, `transmission` renders the scene behind the object an extra time to refract it, so keep real glass for a few hero objects and use plain transparency elsewhere.

### 4.3 Transparency

Set `transparent: true` and an `opacity` below 1 for see-through surfaces. Transparent objects are sorted back to front by their centre and drawn after opaque ones, which goes wrong when transparent objects intersect or are large. Three rules prevent most artefacts:

1. Use `alphaTest` (for example `alphaTest: 0.5`) for cut-outs like foliage and fences instead of transparency. Pixels are either kept or discarded, so no sorting is needed.
2. Set `depthWrite: false` on effects such as glows and particles, so they don’t hide each other.
3. Use `renderOrder` on an object to force a drawing order when the automatic sort is wrong.

### 4.4 Lights

| Light | Shape | Shadows | Cost | Typical use |
| --- | --- | --- | --- | --- |
| `AmbientLight` | Equal from everywhere | No | Very low | Minimum fill; looks flat on its own |
| `HemisphereLight` | Sky colour from above, ground colour from below | No | Very low | Outdoor fill that gives shape |
| `DirectionalLight` | Parallel rays, like the sun | Yes (orthographic) | Medium | The main light outdoors |
| `PointLight` | From a point in all directions | Yes (six-sided cube) | Medium, high with shadows | Lamps, explosions, muzzle flashes |
| `SpotLight` | A cone | Yes (perspective) | Medium | Torches, headlights, searchlights |
| `RectAreaLight` | A rectangle | No | High | Soft studio light, neon panels; Standard and Physical materials only |
| `LightProbe` and `scene.environment` | Captured lighting from all directions | No | Low per pixel | Realistic ambient and reflections (Chapter 5) |

Point and spot lights use real physical falloff: brightness drops with the square of the distance when `decay` is 2, the default and the physically correct value, and their intensity is in candela. A `distance` greater than zero forces the light to reach zero at that range, which is useful for gameplay readability and for performance.

This rig is cheap, readable and suits most outdoor action games:

```ts
/** Sky/ground fill + one shadow-casting sun + a cool rim light: cheap and readable for action games. */
export function addLightRig(scene: THREE.Scene) {
  const hemi = new THREE.HemisphereLight(0xcfe3ff, 0x3b2f25, 1.0);
  const sun = new THREE.DirectionalLight(0xfff0dd, 3.0);
  sun.position.set(10, 20, 8);
  const rim = new THREE.DirectionalLight(0x88aaff, 1.0);
  rim.position.set(-10, 6, -12);
  scene.add(hemi, sun, rim);
  // A point light for a muzzle flash: intensity in candela, physically correct falloff (decay 2).
  const flash = new THREE.PointLight(0xffaa55, 0, 8, 2);
  scene.add(flash);
  return { hemi, sun, rim, flash };
}
```

The warm sun against a cool sky and rim gives forms a light side and a shadow side of different colours, which reads as depth. The rim light from behind picks out silhouettes, which matters in a game where the player must spot enemies against the background.

### 4.5 The number of lights is part of the shader

Three.js’s WebGL renderer is a *forward* renderer: every lit pixel of every mesh loops over every light. Two consequences shape how you use lights in a game.

- **Cost grows with lights times pixels.** Ten point lights on a full-screen floor is ten lighting calculations for every pixel of it. Keep the count small, use `distance` to limit reach, and fake distant lights with emissive materials and bloom.
- **Adding or removing a light recompiles shaders.** The light count is compiled into each material’s shader. Adding a muzzle-flash light at the moment of firing makes every material recompile, which shows up as a hitch. Instead, create the light once at intensity 0, as the rig above does, and raise its intensity for a frame or two when firing.

### 4.6 Tone mapping and exposure

With physically based lighting, a sunlit surface can be many times brighter than 1.0. Without tone mapping, those values clip to white and bright areas lose detail. Tone mapping compresses the range smoothly:

```ts
renderer.toneMapping = THREE.ACESFilmicToneMapping; // filmic, punchy; Scrap Arena uses this
// renderer.toneMapping = THREE.AgXToneMapping;      // softer highlights, better colour in very bright light
// renderer.toneMapping = THREE.NeutralToneMapping;  // keeps colours closest to the original
renderer.toneMappingExposure = 1.0;
```

Pick one early and tune materials and lights under it, because changing tone mapping later shifts every colour in the game. When you add post-processing, tone mapping moves into the final `OutputPass` (Chapter 10).

### Exercises

1. Make a row of eleven spheres with roughness from 0 to 1 in steps of 0.1, and a second row with metalness from 0 to 1. Light them with the rig above. At what roughness do highlights stop being visible?
2. Give the mech’s cockpit an emissive colour that pulses between dim and bright once per second.
3. Add a muzzle flash: on each shot, move the rig’s `flash` light to the muzzle and set its intensity to 30 for 50 milliseconds. Confirm in the console that no shader recompiles happen when you fire (watch `renderer.info.programs.length`).
4. Build a night scene with only a hemisphere light at low intensity and two spot lights as headlights on the mech. Which material settings make the metal still read as metal?

## Chapter 5: Textures, environment maps and shadows

Textures add the detail geometry cannot, environment maps make metal look like metal, and shadows anchor objects to the ground. All three are where GPU memory and frame time go, so this chapter covers both how to use them and how to keep them affordable.

### 5.1 Loading textures

A texture is an image the GPU samples across a surface using the geometry’s UV coordinates. A full PBR material uses several maps, each read differently:

| Map | Material property | Colour space | What it stores |
| --- | --- | --- | --- |
| Base colour (albedo) | `map` | sRGB | Surface colour without lighting |
| Normal | `normalMap` | Linear | Fine surface direction, faking bumps and panel lines |
| Roughness | `roughnessMap` | Linear | Read from the green channel |
| Metalness | `metalnessMap` | Linear | Read from the blue channel |
| Ambient occlusion | `aoMap` | Linear | Read from the red channel: crevice darkening |
| Emissive | `emissiveMap` | sRGB | Where and what colour the surface glows |
| Alpha | `alphaMap` | Linear | Cut-outs and transparency |

Because roughness, metalness and occlusion each read a different channel, artists usually pack them into one “ORM” image (occlusion, roughness, metalness). One file, one download, one texture in memory instead of three. glTF uses the same packing.

```ts
// Chapter 5: textures with the right colour space, environment lighting and shadows.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export async function loadPbrTextures(renderer: THREE.WebGLRenderer, base: string) {
  const loader = new THREE.TextureLoader();
  const [color, normal, orm] = await Promise.all([
    loader.loadAsync(`${base}_color.jpg`),
    loader.loadAsync(`${base}_normal.jpg`),
    loader.loadAsync(`${base}_orm.jpg`), // occlusion (R), roughness (G), metalness (B)
  ]);
  color.colorSpace = THREE.SRGBColorSpace; // colour data is sRGB; normal and ORM maps stay linear
  for (const t of [color, normal, orm]) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(4, 4);
    t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  }
  return new THREE.MeshStandardMaterial({
    map: color, normalMap: normal, aoMap: orm, roughnessMap: orm, metalnessMap: orm,
  });
}
```

The single most common texture bug is forgetting `colorSpace = THREE.SRGBColorSpace` on colour maps, which makes everything look washed out and pale. Only colour data (base colour, emissive) is sRGB. Data maps (normal, roughness, metalness, occlusion) must stay linear, or lighting comes out wrong in subtle ways. Textures loaded through `GLTFLoader` get the right colour spaces automatically.

The other settings in the listing:

- **Wrapping and repeat.** `RepeatWrapping` tiles the image; `repeat.set(4, 4)` tiles it four times across the UV range. Floors and walls use this constantly.
- **Anisotropic filtering.** Surfaces seen at a grazing angle, like a floor stretching away from the camera, turn blurry with ordinary filtering. Anisotropy keeps them sharp for a small cost. 4 to 8 is plenty; the hardware maximum is often 16.
- **Mipmaps.** Three.js generates smaller copies of each power-of-two texture so distant surfaces sample a small, pre-filtered version instead of shimmering. They add a third to the memory. Leave them on for anything in the world.

### 5.2 Texture memory, and why file size lies

A 2048 by 2048 JPEG may be 500 KB on disk, but the GPU cannot use JPEG. It decodes the image to raw pixels: 2048 times 2048 times 4 bytes is 16 MiB, plus about 5 MiB of mipmaps, for one texture. A character with four such maps uses over 80 MiB of video memory. Phones and integrated GPUs run out quickly, and when they do the browser can lose the WebGL context entirely.

The fix is GPU texture compression. A **KTX2** file with **Basis Universal** compression stays compressed in GPU memory, typically 4 to 8 times smaller than raw pixels, and the `KTX2Loader` transcodes it at load time into whatever format the player’s GPU supports. Chapter 6 shows how to produce KTX2 textures with the glTF tool chain. As a budget, aim for most textures at 1024 or smaller and keep 2048 for large hero surfaces.

### 5.3 Environment maps: image-based lighting

A PBR surface reflects its surroundings. With only direct lights, there are no surroundings, so metals look like dark plastic. An environment map supplies the surroundings: a 360-degree image that every material samples for reflections and soft ambient light. Set it once on the scene:

```ts
/** Image-based lighting without downloading an HDR: a procedural room, prefiltered by PMREM. */
export function useRoomEnvironment(renderer: THREE.WebGLRenderer, scene: THREE.Scene) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTexture = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTexture;
  scene.environmentIntensity = 0.6;
  pmrem.dispose();
  return envTexture;
}
```

`PMREMGenerator` pre-filters the environment into a set of increasingly blurred versions, so a rough surface samples a blurry reflection and a smooth one a sharp reflection, with no cost per frame. `RoomEnvironment` is a procedural studio built into three.js: it costs no download and makes metal read well immediately. For outdoor realism, load an HDR panorama instead with `HDRLoader` from `three/addons/loaders/HDRLoader.js` (it replaced `RGBELoader`, deprecated in r180), set its `mapping` to `THREE.EquirectangularReflectionMapping`, and pass it through `pmrem.fromEquirectangular`. Polyhaven publishes free HDRIs under CC0. A 1K or 2K HDR is enough for lighting; use `scene.background` separately if you want the sky visible.

`scene.environment` lights every Standard and Physical material at once. You can override it per material with `material.envMap`, and turn its strength down with `scene.environmentIntensity`. With a good environment map you can often drop the hemisphere light and keep one sun for shadows.

### 5.4 How shadow maps work

Three.js computes shadows with shadow maps. For each shadow-casting light, it renders the scene’s depth from the light’s point of view into a texture. Then, while drawing the scene normally, each pixel checks whether something nearer to the light was recorded there. If so, it is in shadow.

That means each shadow-casting light renders the shadow casters again, every frame. A directional light renders once, a spot light once, and a point light six times, once per cube face. So use as few shadow-casting lights as possible: usually one sun. Enabling shadows takes four steps, and forgetting any one gives no shadows and no error:

1. `renderer.shadowMap.enabled = true`
2. `light.castShadow = true` on the light
3. `mesh.castShadow = true` on objects that block light
4. `mesh.receiveShadow = true` on objects shadows fall on

Filtering softens the blocky edges. `PCFShadowMap` (percentage-closer filtering) is the default and the right choice; adjust softness with `light.shadow.radius`. `VSMShadowMap` gives softer shadows with different artefacts. `PCFSoftShadowMap` was deprecated in r182 and removed in r186, and the renderer now warns and falls back to `PCFShadowMap` if you use it.

### 5.5 A sun that follows the player

A directional light’s shadow is cast through an orthographic box (`light.shadow.camera`). Every texel of the shadow map covers a patch of that box, so a box covering a whole 500 metre level gives huge, blocky shadows. The standard game solution is a smaller box, about 40 metres across, that follows the player:

```ts
/** A directional light whose shadow box follows the player, so a big level keeps sharp shadows. */
export function makeFollowSun(scene: THREE.Scene, renderer: THREE.WebGLRenderer) {
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap; // PCFSoftShadowMap was removed in r186
  const sun = new THREE.DirectionalLight(0xffffff, 3);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.radius = 3; // softens PCF edges
  const cam = sun.shadow.camera;
  cam.left = cam.bottom = -20;
  cam.right = cam.top = 20;
  cam.near = 1;
  cam.far = 60;
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target); // the target must be in the scene for its matrix to update
  const offset = new THREE.Vector3(15, 25, 10);
  // Rotation from light space to world space (the light looks along -offset).
  const toWorld = new THREE.Matrix4().lookAt(offset, new THREE.Vector3(), THREE.Object3D.DEFAULT_UP);
  const toLight = toWorld.clone().invert();
  const texel = (cam.right - cam.left) / sun.shadow.mapSize.x;
  const p = new THREE.Vector3();
  return {
    sun,
    texel,
    toLight,
    follow(focus: THREE.Vector3) {
      // Snap the focus to whole shadow-map texels in light space, so shadow edges don't shimmer
      // ("swim") as the camera follows the player.
      p.copy(focus).applyMatrix4(toLight);
      p.x = Math.round(p.x / texel) * texel;
      p.y = Math.round(p.y / texel) * texel;
      p.applyMatrix4(toWorld);
      sun.target.position.copy(p);
      sun.position.copy(p).add(offset);
    },
  };
}
```

Call `follow(player.position)` every frame. A light whose shadow box slides smoothly makes shadow edges crawl, because the shadow map’s texel grid slides across the world. Snapping the box to whole texels, measured in the light’s own coordinate frame, keeps the grid fixed relative to the world. A test moved the focus to three arbitrary positions and confirmed that the snapped centre landed on a whole texel in light space every time. The texel here is 40 metres divided by 2048, about 2 centimetres.

### 5.6 Shadow artefacts and their fixes

| Symptom | Cause | Fix |
| --- | --- | --- |
| Stripes or dots across lit surfaces (“shadow acne”) | A surface shadows itself because of limited depth precision | Increase `normalBias` slightly (0.01 to 0.05), or make `bias` slightly negative |
| Shadows detach from objects’ feet (“peter-panning”) | Too much bias | Reduce bias; prefer `normalBias` over `bias` |
| Blocky, jagged shadows | Too few texels per metre | Shrink the shadow camera box, or raise `mapSize` (memory grows with the square) |
| Shadows cut off at a distance | Objects outside the shadow camera box | Enlarge the box, follow the player, or use cascades |
| No shadows at all | One of the four switches is off, or `castShadow` is on a parent group, not the meshes | Check all four; `traverse` loaded models to set flags on every mesh |
| Shadow edges crawl while moving | The shadow box slides between texels | Snap to texels as in 5.5 |

Use `new THREE.CameraHelper(sun.shadow.camera)` to draw the shadow box while tuning. It removes all guesswork.

### 5.7 Big worlds and cheap alternatives

For an open world like Scrapborn’s, one shadow box cannot give sharp shadows near the player and any shadows far away. **Cascaded shadow maps** split the view into distance bands, each with its own shadow map, sharp near and coarse far. Three.js ships two implementations as addons: `CSM` in `three/addons/csm/CSM.js` for `WebGLRenderer`, and the newer `SunLight` in `three/addons/lights/SunLight.js`, a sun-like light that casts cascaded shadows and also works with `WebGPURenderer` once its node is registered. Its own documentation warns that cascades do not help small, bounded scenes, where most content falls into one cascade anyway. Scrap Arena’s 60-metre arena uses one ordinary shadow box for that reason.

Two cheaper options are worth knowing:

- **Baked lighting.** For static levels, bake lighting and shadows into a lightmap texture in Blender and assign it as `lightMap`. It costs nothing per frame and looks better than real-time shadows, but cannot change.
- **Blob shadows.** A dark, blurred circle on a plane under each enemy reads perfectly well at game speed and costs one transparent quad. Use them for small or numerous objects and keep real shadows for the player and the scenery.

### Exercises

1. Load any free PBR texture set with `loadPbrTextures` and apply it to the floor. Then deliberately remove the `colorSpace` line and describe what changes.
2. Calculate the GPU memory used by a 4096 by 4096 RGBA texture with mipmaps. How many would fit in a phone’s 1.5 GiB budget for the whole game?
3. Add `CameraHelper` for the sun’s shadow camera, shrink the box until shadows begin to clip at the screen edges, then set it to the smallest size that does not clip.
4. Implement blob shadows for drones: a `PlaneGeometry` with a radial gradient `CanvasTexture`, kept on the ground under each drone and shrinking as the drone rises.

## Chapter 6: Loading models with glTF

glTF is the file format for 3D on the web, and the only one you should plan your asset pipeline around. It stores meshes, PBR materials, textures, skeletons, animations and the node hierarchy in a form the GPU can use almost directly, and three.js’s `GLTFLoader` is its most complete implementation.

### 6.1 Why glTF

The Khronos Group, which also maintains WebGL and Vulkan, publishes glTF as an open standard. The [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) fixes the conventions this book already uses: distances in metres, +Y up, and the front of an asset facing +Z. It comes in two forms:

| Form | Files | When to use |
| --- | --- | --- |
| `.gltf` | A JSON file plus separate `.bin` buffers and image files | Debugging, hand-editing, sharing textures between models |
| `.glb` | One binary file containing the JSON, buffers and usually the images | Shipping: one request, no path problems |

Older formats each have a catch for games. FBX is proprietary and its web loader is incomplete. OBJ has no animation, skeletons or PBR materials. Export glTF from your tool, or convert to it, and keep the originals as source files.

### 6.2 Getting models

- **Blender** exports glTF natively (File, Export, glTF 2.0). Apply transforms before export, use the Principled BSDF shader so materials map to PBR, and name objects you need in code, such as `Cannon_R` or `Hatch`. Names survive into three.js as `object.name`, and Blender custom properties arrive in `object.userData`.
- **Free asset libraries.** Kenney (CC0), Quaternius (CC0) and Poly Pizza publish game-ready low-poly glTF models. The Khronos [glTF sample assets](https://github.com/KhronosGroup/glTF-Sample-Assets) are the standard test models.
- **Generated or purchased models** are often far heavier than a browser game needs. Always run them through the optimisation step in 6.5.

Whatever the source, check the licence and keep a credits file. Portals and itch.io pages are expected to credit third-party assets.

### 6.3 Loading one model

The loader is asynchronous, because the file must be downloaded and parsed:

```ts
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const gltf = await new GLTFLoader().loadAsync('./models/mech.glb');
scene.add(gltf.scene);
```

The result object holds:

| Field | Contents |
| --- | --- |
| `gltf.scene` | A `Group` containing the model’s node hierarchy |
| `gltf.scenes` | All scenes in the file (usually one) |
| `gltf.animations` | An array of `AnimationClip`s, ready for an `AnimationMixer` (Chapter 7) |
| `gltf.cameras` | Cameras defined in the file |
| `gltf.asset` | Metadata such as the generator |
| `gltf.parser` | Low-level access, for advanced use |

Put files that are loaded at runtime in `public/`. Vite copies that folder into the build unchanged, so `./models/mech.glb` works in development and in the built game. Use relative paths, starting with `./`, never `/`, so the game still works from an itch.io or GitHub Pages sub-folder.

A test in this book’s project built a tiny glTF by hand (one triangle and a one-second animation that moves it up two metres), parsed it with `GLTFLoader.parseAsync`, and played the clip. Half a second in, the triangle was at y = 1; after the clip ended with `clampWhenFinished`, it rested at y = 2. The loader expects a browser: under Node the test needed a five-line stand-in for the browser’s `ProgressEvent` class. Appendix D shows it.

### 6.4 A loader for a whole game

A real game loads dozens of models, wants a progress bar, must not download the same file twice, and needs several independent copies of each model. This class does all of that:

```ts
// Chapter 6: one place that loads, compresses-aware decodes, caches and clones glTF assets.
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';

export class Assets {
  readonly manager = new THREE.LoadingManager();
  private gltf: GLTFLoader;
  private cache = new Map<string, Promise<GLTF>>();

  constructor(renderer: THREE.WebGLRenderer, decoderPath = './decoders/') {
    const draco = new DRACOLoader(this.manager).setDecoderPath(`${decoderPath}draco/`);
    const ktx2 = new KTX2Loader(this.manager).setTranscoderPath(`${decoderPath}basis/`).detectSupport(renderer);
    this.gltf = new GLTFLoader(this.manager)
      .setDRACOLoader(draco)
      .setKTX2Loader(ktx2)
      .setMeshoptDecoder(MeshoptDecoder);
  }

  /** Loads each URL once; later calls share the same promise. */
  load(url: string): Promise<GLTF> {
    let p = this.cache.get(url);
    if (!p) {
      p = this.gltf.loadAsync(url);
      this.cache.set(url, p);
    }
    return p;
  }

  /** A fresh copy for placing in the world. SkeletonUtils.clone rebinds skinned meshes to their new bones. */
  async instance(url: string): Promise<{ root: THREE.Object3D; clips: THREE.AnimationClip[] }> {
    const gltf = await this.load(url);
    const root = cloneSkinned(gltf.scene);
    root.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) o.castShadow = o.receiveShadow = true;
    });
    return { root, clips: gltf.animations };
  }

  /** Report overall progress (0..1) for a loading screen. */
  onProgress(fn: (fraction: number) => void): void {
    this.manager.onProgress = (_url, loaded, total) => fn(total ? loaded / total : 0);
  }
}
```

The design choices, one at a time:

- **Caching the promise, not the result.** If two enemies request the same model in the same frame, both await the one download already in flight.
- **Cloning with `SkeletonUtils.clone`.** A plain `object.clone()` copies the hierarchy but leaves cloned skinned meshes bound to the *original* skeleton, so every copy animates as one. `SkeletonUtils.clone` rebinds each copy to its own bones. Clones still share geometry, materials and textures, so ten drones cost one set of GPU buffers.
- **The `LoadingManager`** counts every file requested through the loaders attached to it, including textures inside the glTF, and reports progress. The count can grow while loading, as a model reveals its textures, so a progress bar can step backwards; smooth it or show items loaded.
- **Decoders.** Draco geometry, Meshopt geometry and KTX2 textures need decoder code. Meshopt’s decoder is a small JavaScript module imported directly. Draco and Basis ship as WebAssembly in `node_modules/three/examples/jsm/libs/draco/` and `.../libs/basis/`. Copy those two folders into `public/decoders/` so they are served with your game rather than fetched from a third-party CDN at runtime.

Models from different sources come at different scales. This helper fits any model to a target height and stands it on the ground:

```ts
/** Fit a model of unknown scale to a target height and stand it on y = 0. */
export function normaliseModel(root: THREE.Object3D, targetHeight: number): THREE.Object3D {
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  root.scale.multiplyScalar(targetHeight / size.y);
  root.updateMatrixWorld(true);
  box.setFromObject(root);
  root.position.y -= box.min.y;
  return root;
}
```

A test fed it a 40 metre box sunk 7 metres into the ground; it came out exactly 2 metres tall with its base at y = 0. Use it for prototyping, then fix the scale in the source file, because scaling at runtime also scales animations and physics shapes you derive from the mesh.

### 6.5 The optimisation pipeline

A model straight from a modelling tool or a marketplace is often ten times larger than it needs to be. glTF Transform, an open-source command-line tool, applies the standard fixes in one command:

```bash
$ npm install --save-dev @gltf-transform/cli
$ npx gltf-transform optimize mech_source.glb public/models/mech.glb --compress meshopt --texture-compress webp --texture-size 1024
$ npx gltf-transform inspect public/models/mech.glb
```

The `optimize` command (version 4.5.1 was checked) removes unused data, merges duplicate vertices, simplifies dense meshes, compresses geometry, resizes and recompresses textures, and joins meshes to reduce draw calls. `inspect` prints a table of meshes, materials, textures and their sizes, so you can see what is heavy.

Choose the compression to fit the asset:

| Option | What it compresses | Decoder cost | Choose it for |
| --- | --- | --- | --- |
| `--compress meshopt` (default) | Geometry and animation | Very small, fast | Almost everything, especially animated characters |
| `--compress draco` | Geometry only, smallest | Larger WebAssembly decoder, slower | Large static meshes such as terrain or buildings |
| `--texture-compress webp` or `avif` | Texture download size | Browser decodes natively | Smaller downloads; GPU memory unchanged |
| `--texture-compress ktx2` | Download size and GPU memory | Basis transcoder | Texture-heavy games, phones. Requires KTX-Software’s `ktx` tool installed |

One warning for part-based games like Scrapborn: `optimize` flattens the hierarchy and joins meshes by default. That is ideal for scenery and fatal for a mech whose arm, cannon and legs you need to find by name and move separately. For those models, keep the structure:

```bash
$ npx gltf-transform optimize mech_source.glb public/models/mech.glb --flatten false --join false --simplify false
```

### 6.6 Loading screens and first-frame time

Players on portals leave if nothing happens for a few seconds. CrazyGames, for example, measures the download until gameplay starts and caps the initial download at 50 MB, or 20 MB to be eligible for its mobile homepage ([technical requirements](https://docs.crazygames.com/requirements/technical/), checked December 2026). Strategies that keep the first frame quick:

1. Load only what the first level needs before showing the title screen; stream the rest in the background.
2. Start every download at once with `Promise.all` instead of awaiting them one by one.
3. Show progress from the `LoadingManager`, and have something animated on screen within a second.
4. Compile shaders during loading by calling `renderer.compileAsync(scene, camera)` after the models are added, so the first gameplay frame does not stall (Chapter 13).

### Exercises

1. Download a CC0 robot or mech model, run it through `gltf-transform inspect`, then `optimize`. Record the file size and draw calls (from `inspect`) before and after.
2. Use `Assets.instance` to place ten copies of an animated model, each playing its animation at a different speed. Then change one line to use `root.clone()` instead and describe what goes wrong.
3. Build a loading screen: an HTML progress bar driven by `assets.onProgress`, which fades out when the `LoadingManager`’s `onLoad` fires.
4. In Blender, add a custom property `hardpoint = "arm"` to an empty object, export, and write code that finds every object whose `userData.hardpoint` is set.

## Chapter 7: The game loop and animation

A game loop that updates the simulation in fixed steps and renders as often as the display allows is the foundation everything else rests on. This chapter builds that loop, then covers the three kinds of animation a game uses: procedural motion written in code, keyframed clips from glTF files played through an `AnimationMixer`, and simple tweens.

### 7.1 Why a variable timestep is not enough

Chapter 1 scaled motion by the frame delta, which keeps speeds consistent. For physics and game rules that is not enough. Physics engines integrate forces in small steps, and a larger step gives a different answer, not just a bigger one. A jump that reaches 0.9 metres at 60 frames per second may reach a slightly different height at 30 and pass through a thin platform at 15. Collision checks miss more with big steps. And replays, networking and automated tests need the simulation to give the same result every time.

The classic solution comes from Glenn Fiedler’s article [“Fix Your Timestep!”](https://gafferongames.com/post/fix_your_timestep/) (2004). The renderer produces time and the simulation consumes it in fixed slices:

1. Measure real time since the last frame and add it to an accumulator.
2. While the accumulator holds at least one step (say 1/60 of a second), run one fixed update and subtract the step.
3. Render, telling the renderer how far between the last two steps we are (`alpha = accumulator / step`), so it can interpolate positions and motion looks smooth even when the display and the simulation run at different rates.

### 7.2 The loop

This is the loop Scrap Arena uses. It takes two callbacks: `fixedUpdate` for game logic and physics, and `render` for drawing.

```ts
import { Timer, MathUtils } from 'three';

const { clamp } = MathUtils;

export interface LoopCallbacks {
  /** Advance the simulation by exactly `dt` seconds. */
  fixedUpdate(dt: number): void;
  /** Draw. `alpha` (0..1) is how far we are between the last two fixed steps. */
  render(alpha: number, frameDt: number): void;
}

/**
 * Fixed-timestep game loop ("Fix Your Timestep!", Glenn Fiedler).
 * Physics and game rules always step by the same dt; rendering runs as fast as the display allows.
 */
export class FixedLoop {
  readonly timer = new Timer();
  private accumulator = 0;

  constructor(
    private readonly callbacks: LoopCallbacks,
    readonly step = 1 / 60,
    private readonly maxFrame = 0.25,
    private readonly maxSteps = 8,
  ) {}

  /** Call once per animation frame with the rAF timestamp (milliseconds). */
  tick(timestampMs?: number): number {
    this.timer.update(timestampMs);
    const frameDt = clamp(this.timer.getDelta(), 0, this.maxFrame);
    this.accumulator += frameDt;

    let steps = 0;
    while (this.accumulator >= this.step && steps < this.maxSteps) {
      this.callbacks.fixedUpdate(this.step);
      this.accumulator -= this.step;
      steps++;
    }
    // If we hit maxSteps we are falling behind: drop the backlog instead of spiralling.
    if (steps === this.maxSteps) this.accumulator = 0;

    this.callbacks.render(this.accumulator / this.step, frameDt);
    return steps;
  }
}
```

Drive it from the renderer:

```ts
const loop = new FixedLoop({
  fixedUpdate(dt) { /* input, game rules, physics */ },
  render(alpha, frameDt) { /* interpolate visuals, then draw */ },
});
loop.timer.connect(document); // pause the clock while the tab is hidden
renderer.setAnimationLoop((t) => loop.tick(t));
```

Three safety valves in the loop each solve a real problem:

- **`maxFrame` (0.25 s).** If the browser freezes for five seconds (a garbage collection pause, a debugger breakpoint, a slow tab), the loop simulates only a quarter of a second, not 300 steps in one frame. Tested: a 5,000 ms gap produced exactly 15 fixed steps.
- **`maxSteps` (8).** If each fixed step takes longer than a step’s worth of real time on a slow device, an unbounded loop falls further behind every frame: the “spiral of death”. Capping the steps and dropping the backlog lets the game slow down instead of locking up. Tested: a 200 ms frame with a cap of 4 ran 4 steps and reset alpha to 0.
- **Clamping at zero.** `Timer` measures timestamps relative to the moment it was created on the `performance.now()` clock, which is the clock `requestAnimationFrame` uses. A timestamp from a different clock would produce a negative delta, so the loop clamps it rather than running time backwards. The book’s tests found this the honest way: they fed made-up timestamps starting at 0 and got negative deltas until they used `performance.now()` as the base.

A test also checked the basic arithmetic: after a 25 ms frame (1.5 steps at 60 Hz) the loop ran one step and reported alpha 0.5; after another 25 ms it had run three steps in total and alpha was back near 0.

Which step size? 60 Hz suits most games, matches the most common display rate and keeps physics stable. Fast, precise games sometimes use 120 Hz. Never tie the step to the display’s refresh rate: a 144 Hz monitor would make the whole game run faster.

### 7.3 Interpolating between steps

With a fixed step of 60 Hz and a 144 Hz display, most rendered frames fall between two simulation states. Drawing the latest state makes motion stutter, because objects move in a 60 Hz pattern on a 144 Hz screen. The fix is to keep the previous state and blend:

```ts
// In fixedUpdate, before moving:
this.prevPosition.copy(this.position);
// ...simulate, updating this.position...

// In render:
this.root.position.lerpVectors(this.prevPosition, this.position, alpha);
```

The physics wrapper in Chapter 9 does the same for every rigid body, using `slerp` for rotations because quaternions must be interpolated on a sphere. The cost is one step of visual latency, about 17 milliseconds, which players do not notice. Snapping an object to a new place, such as a respawn, should set both previous and current positions so it does not visibly slide across the map.

### 7.4 Procedural animation

Much of a game’s motion is best written in code: bobbing pickups, spinning radar dishes, recoil, and the walk cycle of a mech built from separate parts. Scrap Arena’s mech has no animation file at all. In its render method, the legs swing in opposite directions and the hips bob twice per stride, with the swing scaled by how fast the mech moves:

```ts
// Procedural walk cycle: legs swing opposite, hips bob twice per stride.
const swing = Math.sin(this.walkPhase) * 0.6 * this.walkAmount;
this.parts.legL.rotation.x = swing;
this.parts.legR.rotation.x = -swing;
this.parts.hips.position.y = 1.0 + Math.abs(Math.cos(this.walkPhase)) * 0.08 * this.walkAmount;
```

`walkPhase` advances in the fixed update by distance travelled, not time, so the feet keep pace with the ground at any speed instead of sliding. `walkAmount` runs from 0 when standing to 1 at full speed, so the legs settle naturally when the mech stops. This is the right approach for a part-swapping mech: when the player bolts on new legs, the procedural cycle drives them with no new animation data.

For smoothing toward a target (turning to face a direction, a camera following), use exponential smoothing with the step time:

```ts
value += (target - value) * (1 - Math.exp(-sharpness * dt));
```

Unlike the common `value += (target - value) * 0.1`, this behaves identically at any frame rate. A sharpness of 10 closes about 63 percent of the gap in a tenth of a second. Scrap Arena uses it for the mech’s turning and the camera.

### 7.5 Keyframed animation with AnimationMixer

Characters made in Blender come with animation clips: idle, walk, run, fire, die. Three.js plays them through three classes:

| Class | Role |
| --- | --- |
| `AnimationClip` | The data: named tracks of keyframes (“position of the left foot over time”) |
| `AnimationMixer` | The player for one model: owns the clock and mixes active clips |
| `AnimationAction` | One clip being played on one mixer, with its own weight, speed, loop mode and fades |

Games almost always need to blend: walking should not snap to running. This helper cross-fades between looping clips and plays one-shots such as a firing animation:

```ts
// Chapter 7: an animation state helper that cross-fades between clips.
import * as THREE from 'three';

export class Animator {
  readonly mixer: THREE.AnimationMixer;
  private actions = new Map<string, THREE.AnimationAction>();
  current: THREE.AnimationAction | null = null;

  constructor(root: THREE.Object3D, clips: THREE.AnimationClip[]) {
    this.mixer = new THREE.AnimationMixer(root);
    for (const clip of clips) this.actions.set(clip.name, this.mixer.clipAction(clip));
  }

  /** Switch to a looping clip, blending over `fade` seconds. Calling it with the playing clip does nothing. */
  play(name: string, fade = 0.25): THREE.AnimationAction {
    const next = this.actions.get(name);
    if (!next) throw new Error(`No clip named ${name}`);
    if (next === this.current) return next;
    next.reset().setEffectiveWeight(1).fadeIn(fade).play();
    if (this.current) this.current.fadeOut(fade);
    this.current = next;
    return next;
  }

  /** Play a one-shot (e.g. "Fire") over the current clip and resolve when it ends. */
  oneShot(name: string): Promise<void> {
    const action = this.actions.get(name)!;
    action.reset().setLoop(THREE.LoopOnce, 1).play();
    action.clampWhenFinished = false;
    return new Promise((resolve) => {
      const done = (e: { action: THREE.AnimationAction }) => {
        if (e.action !== action) return;
        this.mixer.removeEventListener('finished', done);
        resolve();
      };
      this.mixer.addEventListener('finished', done);
    });
  }

  update(dt: number): void {
    this.mixer.update(dt);
  }
}

/** Build a clip in code: a bob up and down. Handy for tests and for procedural props. */
export function makeBobClip(name: string, height: number, duration: number): THREE.AnimationClip {
  const track = new THREE.NumberKeyframeTrack('.position[y]', [0, duration / 2, duration], [0, height, 0]);
  return new THREE.AnimationClip(name, duration, [track]);
}
```

The test for this class built three clips in code, played Idle for a second, then cross-faded to Walk over half a second. A quarter of a second into the fade, both actions had an effective weight of 0.5; after the fade, Walk was at 1 and Idle had stopped. The one-shot’s promise resolved when its clip finished. Building clips in code with `NumberKeyframeTrack`, as `makeBobClip` does, is also how to test animation logic without a model file.

Practical points for animated characters:

- **Find clips by name**, with `THREE.AnimationClip.findByName(gltf.animations, 'Walk')`, never by array index. Re-exporting from Blender can reorder them.
- **Match playback speed to movement speed.** Set `walkAction.timeScale = currentSpeed / clipNativeSpeed` so the feet do not slide on the ground.
- **Update the mixer in `render`, with the frame delta,** not in the fixed update. Animation is visual, and updating it per rendered frame is smoother. If gameplay depends on an animation (a melee hit landing on frame 12), drive the timing from game logic and keep the animation in step with it.
- **Layer with additive clips.** `THREE.AnimationUtils.makeClipAdditive(clip)` turns a clip into a difference from its first frame, so a “recoil” or “breathing” clip can be added on top of walking. Play it with `blendMode = THREE.AdditiveAnimationBlendMode`.
- **Split long takes** with `THREE.AnimationUtils.subclip(clip, 'Run', startFrame, endFrame)` when an artist exports all animations in one timeline.
- **Morph targets** (blend shapes) animate the same way and drive facial expressions or damage deformation; their weights are in `mesh.morphTargetInfluences`.

### 7.6 Tweens

For one-off transitions (a door sliding open, a menu camera move, a health bar draining), a tween interpolates a value from A to B over a set time with an easing curve. Three.js ships tween.js as `three/addons/libs/tween.module.js`, but a tiny function is often enough (tested: a half-second tween stepped at 0.1 s runs five steps, moves fastest at the start and ends exactly at 1):

```ts
function easeOutCubic(t: number) { return 1 - Math.pow(1 - t, 3); }

/** Advance a tween by dt; returns true while still running. */
function tweenStep(state: { t: number; duration: number }, dt: number, apply: (k: number) => void) {
  state.t = Math.min(state.t + dt, state.duration);
  apply(easeOutCubic(state.t / state.duration));
  return state.t < state.duration;
}
```

Easing is game feel. Linear motion looks mechanical; ease-out (fast then settling) suits things that arrive; ease-in (slow then fast) suits things that leave or fall. The game programming fundamentals book in this series covers game feel and easing in depth.

### Exercises

1. Add a debug key that sets the loop’s step to 1/20 of a second. With interpolation on, does movement still look smooth? Now render without interpolation (alpha fixed at 1) and compare.
2. Write a test for `FixedLoop` showing that with a 144 Hz frame rate (6.94 ms frames) the fixed update runs exactly 60 times per simulated second.
3. Give Scrap Arena’s mech a recoil: when it fires, push the arm back along its local Z by 0.15 m and spring it forward over 150 ms using exponential smoothing.
4. Load a character with Idle, Walk and Run clips. Choose the clip from the character’s speed with thresholds, cross-fade between them, and set `timeScale` so footsteps match the ground.

## Chapter 8: Input and controls

Browser input arrives as events, but a game wants to ask questions at a moment of its choosing: is the fire button held, was jump pressed since the last step, how far did the mouse move? This chapter builds an input layer that turns events into polled state, then uses it for first-person and third-person controls, with mouse, keyboard, gamepad and touch.

### 8.1 Events versus polling

Keyboard and mouse events fire whenever the browser gets them, between frames. If game logic reacts directly inside an event handler, it runs at unpredictable times, out of step with the fixed update, and a key pressed and released within one frame can be missed or handled twice. The fix is to have events only record state, and to read that state inside `fixedUpdate`:

```ts
export type Action = 'forward' | 'back' | 'left' | 'right' | 'jump' | 'fire' | 'boost' | 'pause';

/** Default bindings use KeyboardEvent.code, which follows physical key position (WASD works on AZERTY). */
export const DEFAULT_BINDINGS: Record<Action, string[]> = {
  forward: ['KeyW', 'ArrowUp'],
  back: ['KeyS', 'ArrowDown'],
  left: ['KeyA', 'ArrowLeft'],
  right: ['KeyD', 'ArrowRight'],
  jump: ['Space'],
  fire: ['Mouse0'],
  boost: ['ShiftLeft'],
  pause: ['Escape', 'KeyP'],
};

/** The minimal slice of the DOM that Input needs, so tests can pass a fake. */
export interface InputTarget {
  addEventListener(type: string, fn: (e: any) => void): void;
  removeEventListener(type: string, fn: (e: any) => void): void;
}

/**
 * Polled input. Events only record state; game code asks "is fire down?" or
 * "was jump pressed this step?" inside fixedUpdate, so input never races the simulation.
 */
export class Input {
  private down = new Set<string>();
  private pressedThisStep = new Set<string>();
  /** Accumulated mouse movement since the last `consumeLook()`. */
  private look = { x: 0, y: 0 };
  private disposers: Array<() => void> = [];
  gamepadIndex: number | null = null;

  constructor(
    private readonly target: InputTarget,
    readonly bindings: Record<Action, string[]> = DEFAULT_BINDINGS,
  ) {
    this.listen('keydown', (e: KeyboardEvent) => {
      if (e.repeat) return;
      this.press(e.code);
    });
    this.listen('keyup', (e: KeyboardEvent) => this.down.delete(e.code));
    this.listen('mousedown', (e: MouseEvent) => this.press(`Mouse${e.button}`));
    this.listen('mouseup', (e: MouseEvent) => this.down.delete(`Mouse${e.button}`));
    this.listen('mousemove', (e: MouseEvent) => {
      this.look.x += e.movementX;
      this.look.y += e.movementY;
    });
    // Losing focus would otherwise leave keys "stuck" down.
    this.listen('blur', () => this.down.clear());
  }

  private listen(type: string, fn: (e: any) => void) {
    this.target.addEventListener(type, fn);
    this.disposers.push(() => this.target.removeEventListener(type, fn));
  }

  private press(code: string) {
    if (!this.down.has(code)) this.pressedThisStep.add(code);
    this.down.add(code);
  }

  isDown(action: Action): boolean {
    return this.bindings[action].some((c) => this.down.has(c));
  }

  wasPressed(action: Action): boolean {
    return this.bindings[action].some((c) => this.pressedThisStep.has(c));
  }

  /** Movement intent as a vector in [-1, 1]: x = strafe right, y = forward. Keyboard and left stick combined. */
  moveAxis(pads: ArrayLike<Gamepad | null> = []): { x: number; y: number } {
    let x = (this.isDown('right') ? 1 : 0) - (this.isDown('left') ? 1 : 0);
    let y = (this.isDown('forward') ? 1 : 0) - (this.isDown('back') ? 1 : 0);
    const pad = this.gamepadIndex !== null ? pads[this.gamepadIndex] : null;
    if (pad) {
      x += deadzone(pad.axes[0] ?? 0);
      y -= deadzone(pad.axes[1] ?? 0); // stick up is negative
    }
    const len = Math.hypot(x, y);
    return len > 1 ? { x: x / len, y: y / len } : { x, y };
  }

  consumeLook(): { x: number; y: number } {
    const l = { ...this.look };
    this.look.x = this.look.y = 0;
    return l;
  }

  /** Call at the end of every fixed step. */
  endStep(): void {
    this.pressedThisStep.clear();
  }

  dispose(): void {
    this.disposers.forEach((d) => d());
    this.disposers = [];
  }
}

/** Radial dead zone with rescaling, so small stick drift is ignored and output still reaches 1. */
export function deadzone(v: number, dz = 0.15): number {
  const a = Math.abs(v);
  if (a < dz) return 0;
  return Math.sign(v) * Math.min(1, (a - dz) / (1 - dz));
}
```

The design decisions are each a bug avoided:

- **`KeyboardEvent.code`, not `key`.** `code` names the physical key position (`KeyW` is the key where W sits on a US keyboard). On a French AZERTY keyboard that key prints Z, but `code` is still `KeyW`, so WASD movement works everywhere. Use `key` only for text entry.
- **Actions, not keys.** Game code asks about `'jump'`, never `'Space'`. Rebinding controls, an accessibility requirement for many players, becomes a change to the bindings table.
- **Ignoring `repeat`.** Holding a key makes the operating system send repeated `keydown` events. Without the check, holding Space would count as many jump presses.
- **Clearing on `blur`.** If the player alt-tabs away while holding W, the `keyup` goes to another window, and on return the mech walks forever. Clearing all keys on blur fixes this.
- **Presses last one step.** `wasPressed` is true for exactly one fixed update after the key goes down, then `endStep()` clears it. A quick tap is never missed, even if it starts and ends between two steps.
- **Diagonals normalised.** Without the final normalisation, W plus D gives a vector of length 1.41 and diagonal movement is 41 percent faster, a bug that shipped in many classic games.
- **A fake-able target.** The constructor takes anything with `addEventListener`, so tests pass a fake object and fire synthetic events. Five tests in the book’s project do exactly that: one checks the one-step press, another that auto-repeat is ignored and blur clears keys, another that diagonals have length 1, another that mouse movement accumulates and resets, and the last that `dispose` really removes the listeners.

In the main loop, read the input inside `fixedUpdate` and call `endStep` at the end of each step, as Chapter 14’s `main.ts` does.

### 8.2 The mouse and pointer lock

For aiming, the cursor must disappear and mouse movement must be unlimited by the screen edges. The [Pointer Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_Lock_API) does both. After `canvas.requestPointerLock()`, `mousemove` events keep arriving with `movementX` and `movementY` deltas even though the cursor is hidden.

- A request must come from a user gesture such as a click. Browsers reject it otherwise.
- The player can always leave with Escape. Listen for `pointerlockchange` and pause the game when `document.pointerLockElement` becomes `null`, as Scrap Arena does. You cannot prevent this, and should not try.
- After leaving, browsers can refuse to lock again for a short time, and always need a new user gesture. Use a “click to resume” overlay rather than locking automatically.
- In current Chromium, `requestPointerLock({ unadjustedMovement: true })` asks for raw mouse input without the operating system’s pointer acceleration, which most shooter players prefer. Fall back to a plain call if it is rejected.

Mouse sensitivity should be a setting. The book’s camera uses 0.0025 radians per pixel, a middle value. Offer an option to invert vertical look, which a sizeable minority of players expect.

### 8.3 Gamepads

The [Gamepad API](https://developer.mozilla.org/en-US/docs/Web/API/Gamepad_API) is polled, not event-driven: each frame, call `navigator.getGamepads()` and read the axes and buttons. Two events tell you when a pad is connected or removed:

```ts
window.addEventListener('gamepadconnected', (e) => (input.gamepadIndex = e.gamepad.index));
window.addEventListener('gamepaddisconnected', () => (input.gamepadIndex = null));
```

Browsers expose a pad only after the player presses a button on it, as a privacy measure, so tell players to press a button if a pad seems missing. When `gamepad.mapping === 'standard'`, the layout is fixed: axes 0 and 1 are the left stick, 2 and 3 the right stick, button 0 the bottom face button (A on Xbox, Cross on PlayStation), and buttons 6 and 7 the triggers, which report an analogue `value` from 0 to 1.

Sticks never rest exactly at zero, so apply a dead zone. The `deadzone` function rescales after removing the dead region, so output still reaches 1 at full tilt and starts from 0 just outside the zone, rather than jumping. A test confirmed that an input of 0.1 gives 0, 1 gives 1, and -0.575 maps to exactly -0.5 with the default zone of 0.15. Use the right stick for look by adding `deadzone(axes[2]) * speed * dt` to the camera yaw each fixed step.

### 8.4 Touch

Touch screens need on-screen controls. Use Pointer Events (`pointerdown`, `pointermove`, `pointerup`), which unify mouse, pen and touch, and set `touch-action: none` on the canvas (Chapter 1) so the browser does not scroll. A virtual joystick is a circle where the first touch lands: the vector from its centre to the current finger position, divided by the radius and clamped to length 1, is your `moveAxis`. A second touch on the right half of the screen drives the camera with its movement deltas. Track touches by `pointerId` so two thumbs do not interfere.

Portals care about this: CrazyGames asks that mobile games support touch and not rely on touch detection to decide when to show mobile controls, using the platform’s device information instead.

### 8.5 First-person controls

Three.js includes `PointerLockControls`, which handles the mouse-look half of a first-person camera:

```ts
// Chapter 8: first-person controls with PointerLockControls, and mouse picking with Raycaster.
import * as THREE from 'three';
import { PointerLockControls } from 'three/addons/controls/PointerLockControls.js';

export function makeFirstPerson(camera: THREE.PerspectiveCamera, canvas: HTMLCanvasElement) {
  const controls = new PointerLockControls(camera, canvas);
  canvas.addEventListener('click', () => controls.lock()); // pointer lock requires a user gesture
  const keys = new Set<string>();
  addEventListener('keydown', (e) => keys.add(e.code));
  addEventListener('keyup', (e) => keys.delete(e.code));
  const speed = 5;
  return {
    controls,
    update(dt: number) {
      if (!controls.isLocked) return;
      const f = (keys.has('KeyW') ? 1 : 0) - (keys.has('KeyS') ? 1 : 0);
      const r = (keys.has('KeyD') ? 1 : 0) - (keys.has('KeyA') ? 1 : 0);
      controls.moveForward(f * speed * dt); // moves on the ground plane, ignoring pitch
      controls.moveRight(r * speed * dt);
    },
  };
}
```

This is a good starting point for a walking simulator or a level editor fly-through. For a real first-person game, move a physics character (Chapter 9) instead of the camera, and place the camera at the character’s eye height each frame, so walls and stairs work.

### 8.6 A third-person spring-arm camera

Third-person games, Scrap Arena included, orbit the camera around the character. The mouse sets yaw and pitch, the character moves relative to where the camera looks, and the camera must never end up inside a wall:

```ts
import * as THREE from 'three';
import type { Physics } from '../world/Physics';
import type RAPIER from '@dimforge/rapier3d-compat';

/**
 * Orbit camera on a "spring arm": mouse sets yaw/pitch, the arm shortens when a wall is in the way,
 * and position is smoothed so the view never snaps.
 */
export class ThirdPersonCamera {
  yaw = 0; // 0 looks along +Z
  pitch = 0.35; // radians, positive looks down
  distance = 7;
  readonly pivotOffset = new THREE.Vector3(0, 2.2, 0);
  sensitivity = 0.0025;
  private readonly current = new THREE.Vector3();
  private initialised = false;

  constructor(
    readonly camera: THREE.PerspectiveCamera,
    private readonly physics?: Physics,
    private readonly ignore?: RAPIER.Collider,
  ) {}

  /** Apply mouse movement (pixels). */
  look(dx: number, dy: number): void {
    this.yaw -= dx * this.sensitivity;
    this.pitch = THREE.MathUtils.clamp(this.pitch + dy * this.sensitivity, -0.4, 1.2);
  }

  /** Direction the camera looks, as a unit vector. */
  forward(out = new THREE.Vector3()): THREE.Vector3 {
    const cp = Math.cos(this.pitch);
    return out.set(Math.sin(this.yaw) * cp, -Math.sin(this.pitch), Math.cos(this.yaw) * cp);
  }

  /** Where the camera wants to be for a target, after shortening the arm against walls. */
  desiredPosition(target: THREE.Vector3, out = new THREE.Vector3()): THREE.Vector3 {
    const pivot = target.clone().add(this.pivotOffset);
    const back = this.forward().negate();
    let dist = this.distance;
    if (this.physics) {
      const hit = this.physics.raycast(pivot, back, this.distance, this.ignore);
      if (hit) dist = Math.max(0.5, hit.distance - 0.3);
    }
    return out.copy(pivot).addScaledVector(back, dist);
  }

  update(target: THREE.Vector3, dt: number): void {
    const want = this.desiredPosition(target);
    if (!this.initialised) {
      this.current.copy(want);
      this.initialised = true;
    } else {
      // Exponential smoothing: the same feel at 30, 60 or 144 fps.
      this.current.lerp(want, 1 - Math.exp(-12 * dt));
    }
    this.camera.position.copy(this.current);
    this.camera.lookAt(target.clone().add(this.pivotOffset));
  }
}
```

The geometry needs care, because sign mistakes here make controls feel inverted. With yaw 0 the camera looks along +Z, so it sits behind the target on the -Z side. Moving the mouse right should turn the view right. Looking along +Z with +Y up, “right” is -X in three.js’s right-handed frame, so moving right *decreases* yaw. Two tests pin these down: with nothing in the way the camera sits exactly 7 metres behind at z = -7, and after a 200 pixel mouse movement to the right the camera’s forward vector points toward -X.

The spring arm is the `desiredPosition` raycast. It casts from the pivot (above the character’s shoulders) backwards along the arm, ignoring the character’s own collider. If it hits a wall, the arm shortens to just in front of the hit. A third test placed a wall 3 metres behind the target and confirmed the camera moved in front of it. Pull in quickly and let out slowly if you want to avoid the camera popping in and out near corners: smooth only when the arm is lengthening.

The character then moves relative to the camera’s yaw. Chapter 9’s mech converts the input vector using the camera’s forward direction (sin yaw, cos yaw) and right direction (-cos yaw, sin yaw), so W always walks away from the camera and D always walks to the screen’s right.

### 8.7 Picking: what is under the cursor?

For strategy games, editors, menus in 3D and click-to-move, cast a ray from the camera through the pointer with `Raycaster`:

```ts
/** Which object is under the mouse? `ndc` is the pointer in normalised device coordinates (-1..1). */
export function pick(camera: THREE.Camera, ndc: THREE.Vector2, candidates: THREE.Object3D[]) {
  const raycaster = new THREE.Raycaster();
  raycaster.setFromCamera(ndc, camera);
  const hits = raycaster.intersectObjects(candidates, true);
  return hits[0] ?? null;
}

export function pointerToNdc(e: PointerEvent, el: HTMLElement): THREE.Vector2 {
  const r = el.getBoundingClientRect();
  return new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
}
```

Normalised device coordinates run from -1 to 1 across the canvas, with +Y up, which is why the Y conversion is negated. Hits come back sorted nearest first, each with the `object`, `point`, `distance`, `face` and, for instanced meshes, `instanceId`. A test placed two boxes on the camera’s axis and confirmed the nearer was returned at a distance of 9.5 metres (the camera at z = 10 and the box’s front face at z = 0.5), and that a ray toward an empty corner returned nothing.

Three.js’s raycaster rejects objects by their bounding sphere first, but for every mesh the ray does pass near, it tests every triangle. That is fine for a few hundred objects, but slow against a detailed level. For gameplay rays (bullets, line of sight, the camera arm) use the physics engine’s raycasts instead, as this book does, or accelerate three.js raycasts with the `three-mesh-bvh` library.

### Exercises

1. Add a `crouch` action bound to `ControlLeft` and `KeyC`, and a settings screen that lets the player rebind any action by pressing a key. Save bindings to `localStorage`.
2. Implement right-stick camera look in Scrap Arena, with a separate sensitivity setting and a response curve (`Math.sign(v) * v * v`) for finer aim near the centre.
3. Build a virtual joystick for touch screens that appears where the left thumb first touches and returns `moveAxis` values.
4. Change the spring arm so it pulls in instantly when blocked but eases back out over half a second. Write a test that checks both behaviours.

## Chapter 9: Physics with Rapier

Three.js draws things; it does not know that a crate should fall or a wall should stop a mech. For that you add a physics engine. This book uses Rapier, an open-source engine written in Rust and compiled to WebAssembly, which is fast, deterministic, actively maintained and has a built-in character controller. This chapter covers rigid bodies, colliders, keeping three.js in step with physics, a kinematic character controller for a heavy mech, raycasts, sensors, collision groups and events.

### 9.1 Choosing an engine

| Engine | Language | Strengths | Trade-offs |
| --- | --- | --- | --- |
| Rapier (`@dimforge/rapier3d`) | Rust compiled to WebAssembly | Fast, deterministic, character controller, joints, CCD, good TypeScript types | WebAssembly download of a few MB; API uses handles you must free |
| Jolt (`jolt-physics`) | C++ compiled to WebAssembly | Used in commercial games; very fast, strong vehicle support | Lower-level JavaScript bindings, manual memory management |
| cannon-es | Pure JavaScript | Tiny, easy to read and debug | Slower with many bodies; less maintained |
| ammo.js | C++ Bullet compiled to WebAssembly | Mature feature set | Old-style bindings, awkward to use |

The game programming fundamentals book in this series explains how collision detection and integration work inside any engine. Here we use one.

Rapier ships two npm packages. `@dimforge/rapier3d` loads its `.wasm` file separately and needs a bundler plugin for WebAssembly. `@dimforge/rapier3d-compat` embeds the WebAssembly as base64 text inside the JavaScript, so it works with any bundler and no configuration, at the cost of a larger download. This book uses the compat package for simplicity; Chapter 13 measures the difference and shows when to switch.

### 9.2 Initialising Rapier and owning the world

Rapier must load its WebAssembly before you create anything. A dynamic `import()` also puts Rapier in its own chunk, which downloads in parallel with the rest of the game:

```ts
import type RAPIER from '@dimforge/rapier3d-compat';
import * as THREE from 'three';

export type Rapier = typeof RAPIER;

/**
 * Load the WASM physics engine once. The compat build embeds the .wasm as base64, so no bundler
 * setup is needed; the dynamic import() puts it in its own chunk that loads in parallel with the page.
 */
export async function loadRapier(): Promise<Rapier> {
  const R = (await import('@dimforge/rapier3d-compat')).default;
  await R.init();
  return R;
}

interface Synced {
  body: RAPIER.RigidBody;
  object: THREE.Object3D;
  prevPos: THREE.Vector3;
  prevRot: THREE.Quaternion;
}

/**
 * Owns the Rapier world and keeps three.js objects in step with rigid bodies.
 * Rapier uses metres, seconds and +Y up, which matches glTF and three.js conventions.
 */
export class Physics {
  readonly world: RAPIER.World;
  private synced: Synced[] = [];

  constructor(readonly R: Rapier, step = 1 / 60) {
    this.world = new R.World({ x: 0, y: -9.81, z: 0 });
    this.world.timestep = step;
  }

  /** A static (immovable) box collider, given full size like BoxGeometry. */
  addStaticBox(size: THREE.Vector3, position: THREE.Vector3, rotationY = 0): RAPIER.Collider {
    const body = this.world.createRigidBody(
      this.R.RigidBodyDesc.fixed()
        .setTranslation(position.x, position.y, position.z)
        .setRotation(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), rotationY)),
    );
    return this.world.createCollider(this.R.ColliderDesc.cuboid(size.x / 2, size.y / 2, size.z / 2), body);
  }

  /** A dynamic box whose mesh follows the body. */
  addDynamicBox(mesh: THREE.Mesh, size: THREE.Vector3, mass = 1): RAPIER.RigidBody {
    const body = this.world.createRigidBody(
      this.R.RigidBodyDesc.dynamic()
        .setTranslation(mesh.position.x, mesh.position.y, mesh.position.z)
        .setRotation(mesh.quaternion),
    );
    this.world.createCollider(
      this.R.ColliderDesc.cuboid(size.x / 2, size.y / 2, size.z / 2).setMass(mass).setFriction(0.8),
      body,
    );
    this.sync(body, mesh);
    return body;
  }

  sync(body: RAPIER.RigidBody, object: THREE.Object3D): void {
    this.synced.push({ body, object, prevPos: object.position.clone(), prevRot: object.quaternion.clone() });
  }

  unsync(body: RAPIER.RigidBody): void {
    this.synced = this.synced.filter((s) => s.body !== body);
  }

  step(): void {
    for (const s of this.synced) {
      const t = s.body.translation();
      const r = s.body.rotation();
      s.prevPos.set(t.x, t.y, t.z);
      s.prevRot.set(r.x, r.y, r.z, r.w);
    }
    this.world.step();
  }

  /** Blend each synced object between its previous and current physics state. */
  interpolate(alpha: number): void {
    const cur = new THREE.Vector3();
    const curQ = new THREE.Quaternion();
    for (const s of this.synced) {
      const t = s.body.translation();
      const r = s.body.rotation();
      cur.set(t.x, t.y, t.z);
      curQ.set(r.x, r.y, r.z, r.w);
      s.object.position.lerpVectors(s.prevPos, cur, alpha);
      s.object.quaternion.slerpQuaternions(s.prevRot, curQ, alpha);
    }
  }

  /** First hit along a ray, or null. Returns the hit point and the collider. */
  raycast(origin: THREE.Vector3, dir: THREE.Vector3, maxDist: number, exclude?: RAPIER.Collider) {
    const ray = new this.R.Ray(origin, dir);
    const hit = this.world.castRay(ray, maxDist, true, undefined, undefined, exclude);
    if (!hit) return null;
    const point = origin.clone().addScaledVector(dir, hit.timeOfImpact);
    return { point, collider: hit.collider, distance: hit.timeOfImpact };
  }

  dispose(): void {
    this.world.free();
    this.synced = [];
  }
}
```

Three points about this wrapper. Rapier’s vectors are plain `{x, y, z}` objects, and three.js vectors have those fields, so you can pass a `THREE.Vector3` wherever Rapier wants a vector, as `raycast` does. Rapier objects live in WebAssembly memory that the JavaScript garbage collector cannot see, so call `world.free()` when you are done with a world. And notice `world.timestep`: it matches the game loop’s fixed step, so one `step()` call advances exactly one fixed update.

### 9.3 Bodies and colliders

Rapier separates *what moves* from *what shape it has*. A **rigid body** has a position, velocity and mass. A **collider** is a shape attached to a body (or to nothing, if it never moves). One body can have several colliders, for example a box and a capsule together forming a vehicle.

| Body type | Moved by | Pushed by others? | Use for |
| --- | --- | --- | --- |
| `fixed()` | Never moves | No | Floors, walls, level geometry |
| `dynamic()` | Forces, gravity, collisions | Yes | Crates, debris, ragdolls, vehicles |
| `kinematicPositionBased()` | You set its next position each step | No, but it pushes dynamic bodies | Characters, moving platforms, doors |
| `kinematicVelocityBased()` | You set its velocity | No, but it pushes dynamic bodies | Platforms on a constant path |

| Collider shape | Constructor | Notes |
| --- | --- | --- |
| Box | `ColliderDesc.cuboid(hx, hy, hz)` | Takes **half** sizes. The most common bug: passing full sizes doubles every box |
| Sphere | `ColliderDesc.ball(r)` | Cheapest shape |
| Capsule | `ColliderDesc.capsule(halfHeight, r)` | Half-height of the straight part only; total height is 2 × halfHeight + 2 × r. Best for characters |
| Cylinder, cone | `cylinder(halfHeight, r)`, `cone(halfHeight, r)` |  |
| Convex hull | `convexHull(points)` | Wraps a cloud of points; good for props |
| Triangle mesh | `trimesh(vertices, indices)` | Exact level geometry. Fixed bodies only in practice: slow and hollow for dynamic ones |
| Heightfield | `heightfield(rows, cols, heights, scale)` | Terrain; much cheaper than a triangle mesh |

Material properties go on the collider: `setFriction` (0 is ice, 1 is rubber), `setRestitution` (bounciness, 0 to 1) and `setDensity` or `setMass`. The physics test suite dropped a 1 kg box from 5 metres onto a floor; after three simulated seconds it rested with its centre at y = 0.5, half its height, and the synced mesh had been interpolated to the same place.

### 9.4 Two lessons the tests taught

Writing this chapter’s tests exposed two behaviours that tutorials rarely mention. Both cost hours when you meet them in a game.

**New colliders are invisible to queries until the next step.** Rapier updates its spatial structures for raycasts and the character controller during `world.step()`. If you build a level and immediately move a character or cast a ray, the new colliders are not there yet. The raycast test steps once before casting, and Scrap Arena’s `Game` constructor calls `physics.step()` once after building the arena so the character sees the floor on the very first frame.

**A character controller cannot escape a collider it starts inside.** The first version of the mech spawned with its capsule exactly touching the floor. Because the controller keeps a small gap (its “offset”, 0.02 m here) and treats anything closer as already penetrating, the mech did not stand on the floor: it sank a little further with almost every step. A minimal Rapier test reproduced it: a capsule created 0.1 m above the floor stood perfectly still, while the same capsule created touching the floor sank 27 centimetres in 40 steps. The fix is to spawn characters slightly above the ground and let gravity settle them.

### 9.5 A kinematic character controller for a mech

Players expect characters to stop instantly, turn on the spot, climb small steps and never be shoved around by a crate. A dynamic rigid body with forces does none of that well. The standard answer is a **kinematic character controller** (KCC): you say where you *want* to move each step, and it slides that movement along walls, climbs steps and reports whether you are on the ground. [Rapier’s character controller](https://rapier.rs/docs/user_guides/javascript/character_controller) works with any collider. Here is Scrap Arena’s mech, with the physics parts in full; Chapter 14 shows the rest of the class:

```ts
    // Physics: a capsule that the character controller slides around the level.
    // Spawn it a little above the ground: the controller cannot push itself out of a collider it
    // already overlaps (its 0.02 m "offset" counts), and it would slowly sink through the floor.
    const R = physics.R;
    const halfHeight = 0.5;
    const radius = 0.6;
    this.body = physics.world.createRigidBody(
      R.RigidBodyDesc.kinematicPositionBased().setTranslation(spawn.x, spawn.y + halfHeight + radius + 0.1, spawn.z),
    );
    this.collider = physics.world.createCollider(R.ColliderDesc.capsule(halfHeight, radius), this.body);
    this.controller = physics.world.createCharacterController(0.02);
    this.controller.setUp({ x: 0, y: 1, z: 0 });
    this.controller.setMaxSlopeClimbAngle((45 * Math.PI) / 180);
    this.controller.enableAutostep(0.4, 0.2, false);
    this.controller.enableSnapToGround(0.3);
```

The controller’s settings, in order: the offset (the skin gap it keeps from obstacles), the up direction, the steepest slope it will walk up, autostep (climb ledges up to 0.4 m high when there is at least 0.2 m of floor beyond them, ignoring dynamic bodies), and snap-to-ground (stick to the floor when walking down slopes or steps up to 0.3 m, instead of briefly flying off).

Each fixed step, the mech turns the player’s intent into a desired movement, asks the controller what is possible, and moves the kinematic body there:

```ts
  fixedUpdate(dt: number, intent: MechIntent): void {
    this.prevPosition.copy(this.position);
    this.prevYaw = this.yaw;

    // Camera-relative movement on the ground plane.
    const sin = Math.sin(intent.cameraYaw);
    const cos = Math.cos(intent.cameraYaw);
    const speed = this.stats.speed * (intent.boost ? 1.6 : 1);
    // forward = (sin, 0, cos); right = (-cos, 0, sin) in three.js's right-handed frame.
    const vx = (-intent.move.x * cos + intent.move.y * sin) * speed;
    const vz = (intent.move.x * sin + intent.move.y * cos) * speed;

    if (this.grounded && intent.jump) this.velocityY = this.stats.jump;
    this.velocityY -= 9.81 * 2 * dt; // mechs feel heavier with stronger gravity
    if (this.grounded && this.velocityY < 0) this.velocityY = -1; // keep pressed onto the ground

    const desired = { x: vx * dt, y: this.velocityY * dt, z: vz * dt };
    this.controller.computeColliderMovement(this.collider, desired);
    const move = this.controller.computedMovement();
    const t = this.body.translation();
    this.body.setNextKinematicTranslation({ x: t.x + move.x, y: t.y + move.y, z: t.z + move.z });
    this.grounded = this.controller.computedGrounded();
    if (this.grounded && this.velocityY > 0 && move.y < desired.y * 0.5) this.velocityY = 0; // hit a ceiling

    // Turn to face the direction of travel, smoothly (exponential approach is frame-rate independent).
    const planar = Math.hypot(vx, vz);
    if (planar > 0.1) {
      const target = Math.atan2(vx, vz);
      this.yaw += shortestAngle(this.yaw, target) * (1 - Math.exp(-10 * dt));
    }
    this.walkPhase += planar * dt * 1.6;
    this.walkAmount = Math.min(1, planar / this.stats.speed);
  }
```

The controller handles horizontal collisions, but vertical motion is yours: the character keeps its own vertical velocity, gravity reduces it, jumping sets it, and when grounded it is held at a small downward value so the controller keeps detecting the floor. Doubling gravity is a deliberate game-feel choice: heavy machines should fall fast. The jump test measured the result: a jump velocity of 6 m/s against 19.6 m/s² of gravity lifted the mech 0.87 m above where it stood (the textbook figure for those numbers is 0.92 m; the first step’s gravity and the controller’s skin account for the rest), and it landed and reported grounded again within a second.

After `world.step()`, the mech reads its body’s solved position back (`postPhysics`), and its render method interpolates between the previous and current positions as Chapter 7 described. Five tests drive this controller through real Rapier physics:

| Test | Result |
| --- | --- |
| Walk forward for 1 s with camera yaw 0 | Moved more than 5 m along +Z, under 1 cm sideways |
| Walk forward with camera yaw π/2 | Moved along +X instead |
| Strafe right for 0.5 s looking down +Z | Moved toward -X (screen right) |
| Jump | Rose 0.87 m, landed, grounded again |
| Walk into a wall 5 m ahead for 3 s | Stopped at the wall face minus the capsule radius |

For Scrapborn-style games, two refinements matter. Set `setApplyImpulsesToDynamicBodies(true)` so a mech shoves loose crates and debris as it walks through them. And when the mech grows by bolting on parts, grow its collider too: remove the capsule and create a larger one, re-spawning it a little higher than before so it does not start inside the floor.

### 9.6 Raycasts

Raycasts answer “what is in this direction?” They are used for hitscan weapons, line of sight, the camera’s spring arm, ground checks and placing objects. The wrapper’s `raycast` method returns the hit point, collider and distance, and can exclude one collider, typically the shooter’s own. Rapier calls the distance `timeOfImpact`: with a unit-length direction it is the distance in metres. Always normalise ray directions, or the distances come back scaled. The raycast test cast from the origin toward a wall whose face was 4.5 m away and got exactly 4.5, then excluded the wall and got no hit.

### 9.7 Terrain, sensors, groups and events

These four features come up in every physics-heavy game. They are collected in one small module so each can be tested:

```ts
// Chapter 9: heightfield terrain colliders, sensors and collision events with Rapier.
import type RAPIER from '@dimforge/rapier3d-compat';

type R = typeof RAPIER;

/**
 * A Rapier heightfield matching makeTerrain() from Chapter 3.
 * `heights` is row-major: index = iz * (segments + 1) + ix. Rapier wants column-major, so we transpose.
 */
export function addHeightfield(R: R, world: RAPIER.World, size: number, segments: number, heights: Float32Array) {
  const n = segments + 1;
  const colMajor = new Float32Array(n * n);
  for (let iz = 0; iz < n; iz++) {
    for (let ix = 0; ix < n; ix++) colMajor[ix * n + iz] = heights[iz * n + ix];
  }
  const desc = R.ColliderDesc.heightfield(segments, segments, colMajor, { x: size, y: 1, z: size });
  return world.createCollider(desc);
}

/** A trigger volume: reports overlaps but never pushes anything. */
export function addSensor(R: R, world: RAPIER.World, pos: { x: number; y: number; z: number }, half: number) {
  const desc = R.ColliderDesc.cuboid(half, half, half)
    .setTranslation(pos.x, pos.y, pos.z)
    .setSensor(true)
    .setActiveEvents(R.ActiveEvents.COLLISION_EVENTS);
  return world.createCollider(desc);
}

/** Step the world and collect "started touching" pairs as collider handles. */
export function stepWithEvents(world: RAPIER.World, queue: RAPIER.EventQueue): Array<[number, number]> {
  world.step(queue);
  const started: Array<[number, number]> = [];
  queue.drainCollisionEvents((h1, h2, isStarted) => {
    if (isStarted) started.push([h1, h2]);
  });
  return started;
}

/** Collision groups: 16 bits of "I am" (membership) and 16 bits of "I collide with" (filter). */
export const GROUP = { WORLD: 1 << 0, PLAYER: 1 << 1, ENEMY: 1 << 2, PLAYER_BULLET: 1 << 3, ENEMY_BULLET: 1 << 4 };
export function groups(member: number, collidesWith: number): number {
  return (member << 16) | collidesWith;
}
```

**Heightfields** are the right collider for terrain: Rapier knows the grid structure and tests only the cells under an object. The trap is memory order. Rapier stores heights column by column, while the terrain from Chapter 3 is stored row by row, so the function transposes. A test built a slope that rises at different rates along X and Z (so a transposed grid would give wrong answers), and raycasts at four points matched the terrain function to three decimal places.

**Sensors** are colliders that detect overlaps without pushing anything: pickup zones, checkpoints, damage areas, trigger doors. A test dropped a ball from 5 m through a sensor cube at the origin. The sensor reported the ball entering after about a second of fall, and the ball kept falling straight through.

**Collision events** are only generated for colliders that ask for them with `setActiveEvents`, and are collected by passing an `EventQueue` to `world.step`. Events report collider *handles* (numbers). Keep a `Map` from handle to your game object, as Scrap Arena’s combat system does, to find out what hit what.

**Collision groups** decide which colliders interact. Each collider has a 32-bit value: the top 16 bits say which groups it belongs to, the bottom 16 which groups it collides with. Two colliders interact only if each one’s membership matches the other’s filter. A test showed the classic use: a ray cast with player-bullet groups passed straight through the player, while the same ray with enemy-bullet groups hit the player at exactly 4 m.

### 9.8 Fast objects and debugging

A bullet moving at 300 m/s travels 5 metres per step, so it can start a step in front of a wall and end it behind, never overlapping it: this is called tunnelling. There are two fixes. For physics bodies, enable continuous collision detection with `RigidBodyDesc.dynamic().setCcdEnabled(true)`. For game projectiles, do as Scrap Arena does in Chapter 14: raycast along the segment the projectile is about to travel each step, which can never miss.

When something behaves oddly, look at the colliders, not the meshes. `world.debugRender()` returns line vertices and colours for every collider; copy them into a `THREE.LineSegments` each frame behind a debug key. Mismatches between what you see and what the physics engine sees (a box twice the expected size, a capsule floating above the model) jump out immediately.

### Exercises

1. Add five dynamic crates to an arena with `addDynamicBox`, stacked in a tower. Enable `setApplyImpulsesToDynamicBodies(true)` on the mech’s controller and walk into the tower.
2. Build a moving platform with a `kinematicPositionBased` body that travels back and forth. Make the mech ride it by adding the platform’s movement since the last step to the mech’s desired movement when the mech is standing on it.
3. Use the heightfield from this chapter and the terrain mesh from Chapter 3 together, and make the mech walk over hills. Set a maximum climb angle and find the steepest slope it can manage.
4. Write a debug renderer: a `LineSegments` whose geometry is refilled from `world.debugRender()` each frame while the F3 key is toggled on.

## Chapter 10: Post-processing and effects

Post-processing treats the rendered frame as an image and runs it through full-screen passes: glow, colour grading, anti-aliasing. Particles and other effects add sparks, smoke and impacts on top. Together they make a game feel alive, and both can quietly eat the frame budget, so this chapter measures as it goes.

### 10.1 How the effect chain works

Without post-processing, the renderer draws straight to the canvas. With it, the scene is drawn into an off-screen texture (a render target), each pass reads the previous texture and writes a new one, and the last pass writes to the screen. In three.js’s WebGL renderer the chain is managed by `EffectComposer`:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/**
 * Render -> bloom -> output. OutputPass applies tone mapping and sRGB conversion at the end,
 * so the passes before it work in linear HDR colour.
 */
export function createPostFX(renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.Camera) {
  const size = renderer.getSize(new THREE.Vector2());
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  // strength, radius, threshold: only pixels brighter than 1.0 (emissive, HDR colours) glow.
  const bloom = new UnrealBloomPass(size, 0.8, 0.4, 1.0);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  return {
    composer,
    bloom,
    setSize(w: number, h: number) {
      composer.setPixelRatio(renderer.getPixelRatio());
      composer.setSize(w, h);
    },
    render(dt: number) {
      composer.render(dt);
    },
    dispose() {
      composer.dispose();
      bloom.dispose();
    },
  };
}
```

This listing type-checks and builds; it draws, so it was not run (see the preface). Replace `renderer.render(scene, camera)` with `post.render(dt)` in the loop, and call `post.setSize` from the resize handler. Three passes do the work:

1. **`RenderPass`** draws the scene into the composer’s first render target. The composer’s targets use half-float colour, so values above 1.0 survive instead of clipping.
2. **`UnrealBloomPass`** extracts pixels brighter than the threshold, blurs them at several sizes and adds them back. Its three numbers are strength (how strong the glow is), radius (how far it spreads) and threshold.
3. **`OutputPass`** applies the renderer’s tone mapping and converts to sRGB for the screen. When you use a composer, tone mapping and colour conversion move here; set `renderer.toneMapping` as usual and the output pass reads it. Without an `OutputPass`, a post-processed scene looks dark and flat.

### 10.2 Bloom as a game design tool

With a threshold of 1.0, nothing glows unless you ask it to. In a lit scene, ordinary surfaces rarely exceed 1.0 after lighting; emissive materials with an intensity above 1, and colours set above 1 deliberately, do. Scrap Arena uses this as a visual language:

- Player bullets use `new THREE.Color(4, 2.5, 0.8)` on an unlit `MeshBasicMaterial`, four times brighter than white in the red channel, so they glow orange.
- Enemy bullets glow magenta, so threats read instantly against the arena.
- Drones have a dim emissive red, and pickups pulse with their part’s colour.

The player learns that glowing things matter. If everything glows, nothing stands out, so keep bloom for gameplay-relevant objects.

### 10.3 Anti-aliasing with a composer

Rendering into a composer’s render target bypasses the canvas’s own multisampling, so `antialias: true` on the renderer no longer smooths edges once post-processing is on. Scrap Arena sets it to `false` to avoid paying for unused samples. Three ways to get smooth edges back:

| Method | How | Cost | Quality |
| --- | --- | --- | --- |
| Multisampled render target | Pass `new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 })` as the composer’s second constructor argument | Moderate memory and bandwidth | Best geometric edges |
| SMAA | Add `SMAAPass` from `three/addons/postprocessing/SMAAPass.js` after the output pass | One pass | Good, slightly soft |
| FXAA | Add `FXAAPass` after the output pass | Cheapest pass | Blurs fine detail and text |

On a high-density display (device pixel ratio 2) aliasing is far less visible and you may skip anti-aliasing entirely, which is the best performance trade of all.

### 10.4 What post-processing costs

Every full-screen pass touches every pixel at least once. At 1920 by 1080 with a pixel ratio of 2, that is over 8 million pixels per pass, per frame. Bloom alone runs a downsample and blur chain of around ten small passes. On a desktop GPU this is fine. On a phone or a low-end laptop with integrated graphics, three or four effects can halve the frame rate.

Practical rules:

- Give players a graphics setting that turns post-processing off, and fall back to `renderer.render` when it is off.
- Render bloom at reduced resolution: the blur hides it.
- Merge effects. The pmndrs `postprocessing` library (version 6.39.6 on npm in December 2026) combines several effects into a single pass, which can be much faster than one `EffectComposer` pass each.
- With `WebGPURenderer`, post-processing is built from TSL nodes in a `RenderPipeline` (named `PostProcessing` before r183), and the node system can fuse effects together.

### 10.5 A particle system on one draw call

Sparks, debris, smoke and muzzle flashes are particles: many tiny sprites with short lives. Creating a mesh per spark would mean hundreds of objects and draw calls per explosion. Instead, keep one `THREE.Points` object with a fixed-size buffer and reuse its slots:

```ts
import * as THREE from 'three';

/**
 * A fixed-size particle system on one THREE.Points draw call.
 * Dead particles are parked far away; spawning reuses the oldest slot (ring buffer), so nothing is allocated per frame.
 */
export class Particles {
  readonly points: THREE.Points;
  private readonly positions: Float32Array;
  private readonly velocities: Float32Array;
  private readonly life: Float32Array;
  private next = 0;

  constructor(readonly capacity = 2000) {
    this.positions = new Float32Array(capacity * 3).fill(1e5);
    this.velocities = new Float32Array(capacity * 3);
    this.life = new Float32Array(capacity);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(this.positions, 3).setUsage(THREE.DynamicDrawUsage));
    const mat = new THREE.PointsMaterial({
      color: new THREE.Color(3, 1.6, 0.5),
      size: 0.15,
      sizeAttenuation: true,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    this.points = new THREE.Points(geo, mat);
    this.points.frustumCulled = false; // particles move outside the geometry's original bounds
  }

  burst(origin: THREE.Vector3, count = 30, speed = 6): void {
    for (let n = 0; n < count; n++) {
      const i = this.next;
      this.next = (this.next + 1) % this.capacity;
      const dir = new THREE.Vector3().randomDirection();
      this.positions.set([origin.x, origin.y, origin.z], i * 3);
      this.velocities.set([dir.x * speed, Math.abs(dir.y) * speed, dir.z * speed], i * 3);
      this.life[i] = 0.4 + Math.random() * 0.4;
    }
  }

  update(dt: number): void {
    const p = this.positions;
    const v = this.velocities;
    for (let i = 0; i < this.capacity; i++) {
      if (this.life[i] <= 0) continue;
      this.life[i] -= dt;
      if (this.life[i] <= 0) {
        p[i * 3 + 1] = 1e5;
        continue;
      }
      v[i * 3 + 1] -= 15 * dt;
      p[i * 3] += v[i * 3] * dt;
      p[i * 3 + 1] += v[i * 3 + 1] * dt;
      p[i * 3 + 2] += v[i * 3 + 2] * dt;
    }
    (this.points.geometry.attributes.position as THREE.BufferAttribute).needsUpdate = true;
  }

  get alive(): number {
    let n = 0;
    for (let i = 0; i < this.capacity; i++) if (this.life[i] > 0) n++;
    return n;
  }
}
```

The techniques in this class apply to any effect system:

- **Fixed capacity, ring buffer.** `burst` writes into the next slot and wraps around. When the buffer is full, the oldest particle is recycled, which is usually invisible because it was about to die anyway. The test spawned 30 then 90 particles into a buffer of 100: exactly 100 were alive (the oldest 20 recycled), and after one simulated second all had died.
- **No allocation per frame.** Positions live in one typed array that the GPU reads directly. The only work each frame is a loop over numbers and one buffer upload, flagged with `needsUpdate` and `DynamicDrawUsage`.
- **Additive blending, no depth writes.** Sparks add their light to whatever is behind them, so overlapping sparks get brighter and their draw order never matters. With an HDR colour of (3, 1.6, 0.5) they also trigger bloom.
- **Culling switched off.** The geometry’s bounding sphere was computed when everything was parked far away, so three.js would cull the system wrongly. Turning off frustum culling for one object is cheaper than recomputing a bound every frame.

The loop over all slots is fine for a few thousand particles. For tens of thousands, move the simulation to the GPU: store each particle’s start time and velocity as attributes and compute its position in a vertex shader from the current time, so the CPU never touches them after spawning. With `WebGPURenderer`, compute shaders written in TSL can simulate millions.

For soft smoke or fire, give the `PointsMaterial` a `map` with a radial gradient texture and `alphaMap`, or use instanced camera-facing quads when you need per-particle rotation and size.

### 10.6 Small effects with big impact

Game feel comes from many small, cheap effects layered together. Each of these is a few lines:

- **Hit sparks.** Scrap Arena calls `particles.burst(point, 12, 4)` wherever a projectile hits, and a bigger burst of 60 when a drone is destroyed.
- **Screen shake.** Offset the camera by a small random vector that decays over 0.2 seconds after a big hit or explosion. Apply it after the spring arm so it never pushes the camera into walls, and let players turn it off: it causes discomfort for some.
- **Muzzle flash.** A brief point light (Chapter 4) plus a bright billboard quad at the muzzle for one or two frames.
- **Hit flash.** Set an enemy’s `emissive` to white for 60 milliseconds when it takes damage. If enemies share a material, clone it once per enemy at spawn, or use a per-instance colour.
- **Decals.** Scorch marks and bullet holes on walls use `DecalGeometry` from `three/addons/geometries/DecalGeometry.js`, which projects a texture onto the surface it hits. Keep a capped pool and remove the oldest.
- **Trails.** A ribbon behind a projectile or a mech’s boost thruster is a strip of quads whose vertices follow the last N positions, drawn with additive blending.

### Exercises

1. Add an `SMAAPass` after the output pass and compare edges with and without it. Then switch to a multisampled render target instead and compare again.
2. Expose bloom strength, radius and threshold through lil-gui and find values you prefer for Scrap Arena.
3. Implement screen shake as a function `shake(intensity)` that the explosion event calls, with an amplitude that decays exponentially.
4. Rewrite the particle system so positions are computed in the vertex shader from a spawn time and velocity attribute. Measure how many particles each version sustains at 60 frames per second.

## Chapter 11: Audio and user interface

Sound tells the player what happened before their eyes catch up, and the interface tells them where they stand. In a browser game both have one firm rule each: audio cannot start until the player interacts with the page, and interface text and menus are best built in HTML on top of the canvas, not inside WebGL.

### 11.1 The autoplay rule

Browsers block sound until the user has interacted with the page. Chrome has applied this to the Web Audio API since Chrome 71: an `AudioContext` created before a user gesture starts in the `"suspended"` state, and you must call `resume()` from a click, tap or key press ([Chrome’s autoplay policy](https://developer.chrome.com/blog/autoplay)). Safari and Firefox behave similarly, and on iOS a suspended context must be resumed inside the gesture handler itself.

The practical consequence for every web game: a title screen with a Play button. The click on that button unlocks audio, requests pointer lock and starts the game, all in one gesture. Scrap Arena’s `play` function does exactly that, in that order, with the `await sfx.unlock()` first so the resume runs while the browser still counts it as part of the click.

### 11.2 Sound effects without sound files

The Web Audio API is a graph: sources (oscillators, decoded audio buffers, noise) flow through processing nodes (gain, filters, panners) to the output. You can synthesise many classic game sounds directly, with no files to download:

```ts
/**
 * Synthesised sound effects with the Web Audio API: no audio files to download.
 * Browsers start an AudioContext "suspended" until a user gesture, so call unlock() from a click or key press.
 */
export class Sfx {
  private ctx: AudioContext | null = null;
  private master: GainNode | null = null;
  private noise: AudioBuffer | null = null;
  volume = 0.5;

  async unlock(): Promise<void> {
    if (!this.ctx) {
      this.ctx = new AudioContext();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.volume;
      this.master.connect(this.ctx.destination);
      // One second of white noise, reused for shots and explosions.
      const buf = this.ctx.createBuffer(1, this.ctx.sampleRate, this.ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      this.noise = buf;
    }
    if (this.ctx.state === 'suspended') await this.ctx.resume();
  }

  setVolume(v: number): void {
    this.volume = v;
    if (this.master && this.ctx) this.master.gain.setTargetAtTime(v, this.ctx.currentTime, 0.05);
  }

  private envelope(peak: number, attack: number, decay: number): GainNode {
    const ctx = this.ctx!;
    const g = ctx.createGain();
    const t = ctx.currentTime;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay);
    g.connect(this.master!);
    return g;
  }

  shoot(): void {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    osc.type = 'square';
    osc.frequency.setValueAtTime(880, t);
    osc.frequency.exponentialRampToValueAtTime(110, t + 0.12);
    osc.connect(this.envelope(0.25, 0.005, 0.12));
    osc.start(t);
    osc.stop(t + 0.15);
  }

  explosion(): void {
    if (!this.ctx || !this.noise) return;
    const t = this.ctx.currentTime;
    const src = this.ctx.createBufferSource();
    src.buffer = this.noise;
    const filter = this.ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(2000, t);
    filter.frequency.exponentialRampToValueAtTime(60, t + 0.6);
    src.connect(filter).connect(this.envelope(0.8, 0.01, 0.6));
    src.start(t);
    src.stop(t + 0.7);
  }

  pickup(): void {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    [660, 880, 1320].forEach((f, i) => {
      const osc = this.ctx!.createOscillator();
      osc.type = 'triangle';
      osc.frequency.value = f;
      const g = this.ctx!.createGain();
      g.gain.setValueAtTime(0.0001, t + i * 0.07);
      g.gain.exponentialRampToValueAtTime(0.2, t + i * 0.07 + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t + i * 0.07 + 0.2);
      osc.connect(g).connect(this.master!);
      osc.start(t + i * 0.07);
      osc.stop(t + i * 0.07 + 0.25);
    });
  }
}
```

This class type-checks and builds; audio cannot be heard in the writing environment, so it was not run (see the preface). How each sound is made:

- **Shot:** a square wave whose pitch falls from 880 Hz to 110 Hz in 0.12 s. The falling pitch is the classic arcade “pew”.
- **Explosion:** white noise through a low-pass filter whose cut-off falls from 2,000 Hz to 60 Hz, so the bang starts bright and rumbles away.
- **Pickup:** three quick triangle-wave notes rising in pitch, an arpeggio that reads as “reward” in almost every game.

The envelope ramps volume exponentially from near zero to a peak and back. Exponential ramps cannot start or end at exactly zero, hence the 0.0001. Starting a sound at full volume instantly causes an audible click; a 5 millisecond attack removes it. Every node plays once and is then collected by the garbage collector, which the Web Audio API is designed for; there is no need to pool oscillators. All sounds go through one `master` gain node, so the volume setting changes everything at once, smoothly via `setTargetAtTime` to avoid clicks.

### 11.3 Sound files

For real recorded sounds and music, load files and decode them once into `AudioBuffer`s with `ctx.decodeAudioData(arrayBuffer)`, then play each with a new `AudioBufferSourceNode`. Choose formats for support and size:

| Format | Browser support | Use for |
| --- | --- | --- |
| MP3 | Universal | Music and effects when you want one file that works everywhere |
| AAC in .m4a | Universal in current browsers | A good alternative to MP3 at the same bitrate |
| Opus in .webm or .ogg | Chromium and Firefox; check Safari with `canPlayType` before relying on it | Best quality per byte; serve with an MP3 fallback |
| WAV | Universal | Development only: uncompressed and large |

Keep effects short and mono, and music at 96 to 128 kbit/s. Decoded audio is uncompressed in memory: a three-minute stereo track at 48 kHz decodes to about 69 MB (66 MiB) of 32-bit floating-point samples, so stream long music through an `<audio>` element connected with `createMediaElementSource` instead of decoding it whole.

### 11.4 Positional audio in three.js

Three.js wraps Web Audio with classes that tie sounds to objects in the scene: an `AudioListener` (your ears, usually attached to the camera) and `PositionalAudio` (a sound that gets quieter with distance and pans left and right as the source moves around you):

```ts
// Chapter 11: positional sound attached to 3D objects with three.js's audio wrappers.
import * as THREE from 'three';

export async function attachEngineHum(camera: THREE.Camera, mech: THREE.Object3D, url: string) {
  const listener = new THREE.AudioListener(); // wraps one AudioContext; usually a child of the camera
  camera.add(listener);
  const buffer = await new THREE.AudioLoader().loadAsync(url);
  const hum = new THREE.PositionalAudio(listener);
  hum.setBuffer(buffer);
  hum.setLoop(true);
  hum.setRefDistance(4); // full volume within 4 m
  hum.setRolloffFactor(1.5);
  hum.setDistanceModel('inverse');
  mech.add(hum);
  return {
    listener,
    hum,
    /** Call from a click/keydown handler: the AudioContext starts suspended until a user gesture. */
    async start() {
      if (listener.context.state === 'suspended') await listener.context.resume();
      if (!hum.isPlaying) hum.play();
    },
  };
}
```

Because the sound is a child of the mech and the listener a child of the camera, three.js updates the Web Audio panner’s position and orientation every frame automatically. Use positional audio for things the player should locate: enemy engines, gunfire from off-screen, a pickup’s hum. Keep interface sounds and music non-positional (`THREE.Audio`), or they will pan oddly as the camera turns. Each `PositionalAudio` runs an HRTF or equal-power panner, which costs CPU, so cap how many play at once and drop the quietest.

### 11.5 Mixing for clarity

A chaotic fight with every sound at full volume becomes noise. Three habits keep the mix readable:

1. **Buses.** Route sound effects, music and interface sounds through separate gain nodes into the master, so each has its own volume slider in settings.
2. **Priority.** Limit simultaneous instances of the same sound (no more than four shots at once) and give important sounds (the player taking damage, a low-health warning) a reserved slot.
3. **Ducking.** Lower the music gain briefly under big events, such as the player’s mech being destroyed, so the moment lands.

When the game pauses, call `ctx.suspend()` to silence everything at once and save battery, and `resume()` when play continues.

### 11.6 The interface as HTML

Text, buttons, sliders, menus and layout are things the browser already does superbly, with accessibility, localisation, high-resolution text and input handling built in. Drawing them inside WebGL means reimplementing all of that. So most three.js games draw their interface as ordinary HTML on top of the canvas:

```ts
/**
 * HTML overlay for the HUD and menus. The DOM is better than WebGL at text, layout and accessibility,
 * so 3D games on the web usually draw UI as ordinary HTML on top of the canvas.
 */
export class Hud {
  private health: HTMLDivElement;
  private stats: HTMLDivElement;
  private panel: HTMLDivElement;
  private title: HTMLHeadingElement;
  private body: HTMLParagraphElement;
  private button: HTMLButtonElement;
  private lastHealth = -1;

  constructor(root: HTMLElement) {
    root.innerHTML = `
      <div class="crosshair"></div>
      <div class="stats"></div>
      <div class="bar"><div></div></div>
      <div class="panel"><div><h1></h1><p></p><button type="button"></button></div></div>`;
    this.health = root.querySelector('.bar > div')!;
    this.stats = root.querySelector('.stats')!;
    this.panel = root.querySelector('.panel')!;
    this.title = root.querySelector('.panel h1')!;
    this.body = root.querySelector('.panel p')!;
    this.button = root.querySelector('.panel button')!;
  }

  /** Only touch the DOM when a value changed: layout work every frame is a common hidden cost. */
  setHealth(health: number, max: number): void {
    if (health === this.lastHealth) return;
    this.lastHealth = health;
    this.health.style.width = `${(100 * health) / max}%`;
  }

  setStats(text: string): void {
    if (this.stats.textContent !== text) this.stats.textContent = text;
  }

  showPanel(title: string, body: string, buttonLabel: string, onClick: () => void): void {
    this.title.textContent = title;
    this.body.textContent = body;
    this.button.textContent = buttonLabel;
    this.button.onclick = onClick;
    this.panel.classList.remove('hidden');
    this.button.focus();
  }

  hidePanel(): void {
    this.panel.classList.add('hidden');
  }
}
```

The stylesheet places the overlay over the canvas and, crucially, sets `pointer-events: none` on it so clicks pass through to the game, re-enabling them only on the menu panel:

```css
body { user-select: none; -webkit-user-select: none; font-family: system-ui, sans-serif; }
#hud { position: fixed; inset: 0; pointer-events: none; color: #e8f0ff; }
#hud .bar { position: absolute; left: 24px; bottom: 24px; width: 240px; height: 14px;
  background: #0008; border: 1px solid #fff4; border-radius: 4px; overflow: hidden; }
#hud .bar > div { height: 100%; background: linear-gradient(90deg, #ff5a36, #ffc845); }
#hud .stats { position: absolute; left: 24px; bottom: 48px; font-size: 14px; text-shadow: 0 1px 2px #000; }
#hud .crosshair { position: absolute; left: 50%; top: 50%; width: 6px; height: 6px;
  margin: -3px 0 0 -3px; border-radius: 50%; background: #fff; opacity: .8; }
#hud .panel { position: absolute; inset: 0; display: grid; place-items: center;
  background: #000a; pointer-events: auto; text-align: center; }
#hud .panel button { font-size: 18px; padding: 10px 28px; margin-top: 12px; cursor: pointer; }
#hud .hidden { display: none; }
```

The rules that make an HTML interface fast and pleasant in a game:

- **Write to the DOM only when values change.** Setting `style.width` or `textContent` every frame triggers style and layout work even when nothing visible changed. `setHealth` and `setStats` compare before writing.
- **Use `textContent`, never `innerHTML`, for dynamic text.** A player name containing `<img onerror=...>` inserted with `innerHTML` runs script. `textContent` treats everything as text.
- **Disable text selection** with `user-select: none` on the body, or fast clicking selects interface text. CrazyGames’ requirements ask for this on mobile.
- **Animate with CSS transforms and opacity,** which the browser can composite without layout, rather than `left`, `top`, `width` or `height` where possible.
- **Keep the menu keyboard-accessible.** Real `<button>` elements are focusable and respond to Enter and Space for free. `showPanel` focuses the button so a player can press Enter to start.

### 11.7 Interface in the world

Some interface belongs in 3D space: enemy health bars, name tags, waypoint markers. Three options:

| Technique | How | Good for |
| --- | --- | --- |
| `CSS2DRenderer` (addon) | Positions real HTML elements over 3D points each frame | Labels and name tags with crisp text; a few dozen at most |
| `Sprite` with a `SpriteMaterial` | A camera-facing quad in the scene | Many markers, health bars drawn with a texture or canvas |
| Instanced quads with a shader | One draw call for hundreds of bars | Large battles |

Project a world position to the screen yourself with `vector.project(camera)`, which yields normalised device coordinates, then convert to pixels. That is all `CSS2DRenderer` does internally, and doing it by hand lets you clamp off-screen markers to the screen edge with an arrow pointing toward the target.

### 11.8 Menus, pause and settings

A game needs a title screen, a pause screen and a game-over screen at minimum. Scrap Arena uses one panel for all three, driven by the game state (Chapter 12). Pause whenever pointer lock is lost, because that means the player pressed Escape or switched windows. Save settings (volume, sensitivity, invert Y, graphics quality, key bindings) as JSON in `localStorage`, and load them before the first frame. Read stored values defensively, because a player may have an old or corrupted entry.

### Exercises

1. Add a low-health warning: when health drops below 25 percent, play a repeating two-tone beep every 0.8 s and pulse the health bar with a CSS animation.
2. Add music on its own gain bus with a separate volume slider, streamed through an `<audio>` element with `createMediaElementSource`.
3. Give each drone a looping positional hum using `PositionalAudio`, and limit playback to the four nearest drones.
4. Build a settings panel with sliders for master volume, mouse sensitivity and bloom strength, saved to and restored from `localStorage`.

## Chapter 12: Structuring a multi-file game

A three.js demo fits in one file. A game does not: by a few thousand lines, a single `main.ts` becomes a place where every change breaks something else. The structure in this chapter keeps Scrap Arena’s 1,300 lines of TypeScript easy to change, and it rests on one rule above all: keep the game separate from the browser.

### 12.1 The one rule: the game does not know about the browser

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

### 12.2 Folder layout and responsibilities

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

### 12.3 Communicating with events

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

### 12.4 Game states

A game moves between a handful of states: title, playing, paused, game over. Making the state explicit, a single field, prevents a whole family of bugs, such as enemies shooting during the pause menu:

```ts
export type GameState = 'title' | 'playing' | 'paused' | 'over';
```

`Game.fixedUpdate` begins with `if (this.state !== 'playing') return;`, so nothing in the simulation advances in any other state, and a test confirms that input before `start()` does not move the mech. The platform layer decides transitions: the Play button calls `game.start()`, losing pointer lock sets `'paused'`, and the game itself sets `'over'` when the player’s health reaches zero and emits `player:died` so the interface can show the result. For a bigger game with many screens, a small state machine class with `enter` and `exit` hooks per state keeps each screen’s setup and teardown in one place.

### 12.5 Entities: classes now, ECS later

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

### 12.6 Lifecycles and disposal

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

### 12.7 Determinism and seeds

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

### 12.8 Testing game code with Vitest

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

### Exercises

1. Add a `'wave:started'` event with the wave number, emit it from `Game`, and show a “Wave 3” banner in the HUD that fades out after two seconds.
2. Move the `PARTS` table into `public/parts.json` and load it at startup. Add a fourth part without changing any code.
3. Add a restart button to the game-over panel that disposes the old `Game` and creates a new one without reloading the page. Check `renderer.info.memory` after five restarts.
4. Record every `Controls` object passed to `fixedUpdate` during a play session, then replay them into a fresh `Game` with the same seed and check the mech ends up in the same position. What breaks determinism, and how would you fix it?

## Chapter 13: Performance on the web

A browser game must hold its frame rate on hardware you will never see, from a gaming desktop to a five-year-old laptop with integrated graphics, and it must download fast enough that players do not leave. This chapter is about measuring first, then fixing the usual suspects: draw calls, shader compilation, garbage, GPU memory, pixel count and download size. It ends with WebGPU.

### 13.1 The budget

At 60 frames per second, everything (input, game logic, physics, building the frame in JavaScript, and the GPU drawing it) must fit in 16.7 milliseconds. At 120 Hz it is 8.3. The browser needs some of that time for itself, so aim to finish your own work in about 10 to 12 ms on your target hardware.

The first question for any slow frame is *which processor is the bottleneck*:

| Symptom | Likely bound by | Quick test |
| --- | --- | --- |
| Frame rate rises sharply when the window is made small | GPU, fill rate (too many pixels or expensive shaders) | Set pixel ratio to 0.5; if frame time halves, you are pixel bound |
| Frame rate barely changes with window size | CPU: JavaScript, draw calls, physics | Record a Performance profile and look at the main thread |
| Regular hitches every few seconds | Garbage collection | Look for sawtooth memory and GC events in the profile |
| One long freeze when something appears for the first time | Shader compilation or texture upload | Warm up during loading (13.4) |
| Gets slower over minutes of play | A leak: objects, listeners or GPU resources not freed | Watch `renderer.info.memory` and heap snapshots |

### 13.2 Measuring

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

### 13.3 Draw calls

In WebGL, each draw call costs JavaScript time in three.js and validation time in the browser’s graphics layer, so on most machines the CPU limit arrives long before the GPU’s triangle limit. Rough budgets for a smooth game: a few hundred draw calls on phones and low-end laptops, under about a thousand on desktops. Ways to reduce them, from Chapter 3 and beyond:

1. **Instancing** for many copies of one mesh: Scrap Arena’s 40 crates are one call.
2. **Merging** static scenery that shares a material.
3. **`BatchedMesh`** for many different static meshes with one material.
4. **Fewer materials.** A texture atlas lets many objects share one material, which allows merging.
5. **Culling.** Three.js skips objects outside the camera’s view automatically, but only per object, so split huge merged or instanced meshes into chunks.
6. **Level of detail.** `THREE.LOD` swaps a distant object for a simpler version, cutting triangles and sometimes draw calls.
7. **Shadows count double.** Every shadow caster is drawn again into the shadow map. Turn `castShadow` off on small or distant objects.

### 13.4 Shader compilation hitches

The first time a material is drawn with a particular combination of features (lights, shadows, fog, maps), three.js compiles a shader program, which can take tens of milliseconds and freeze a frame. Three tactics remove these hitches:

- **Warm up during loading.** After adding everything to the scene, call `await renderer.compileAsync(scene, camera)` behind the loading screen. It compiles all needed programs, using the parallel shader compilation extension where the browser supports it.
- **Keep the light count fixed.** Changing how many lights exist changes every lit shader (Chapter 4). Create lights up front and change intensity instead.
- **Pre-spawn effects.** Add one hidden explosion, projectile and pickup to the scene during warm-up so their materials compile before the first fight.

### 13.5 Garbage

JavaScript frees memory automatically, but collecting it takes time, and a game that allocates many short-lived objects every frame triggers frequent collections that show up as hitches. In three.js code the classic culprit is creating vectors in hot paths:

```ts
// Allocates two objects per enemy per frame:
const toPlayer = player.position.clone().sub(enemy.position);

// Allocation-free: reuse a scratch vector owned by the module.
const _tmp = new THREE.Vector3();
const toPlayerFast = _tmp.subVectors(player.position, enemy.position);
```

Scrap Arena deliberately keeps some `clone()` calls for readability; with a dozen drones they cost nothing measurable. When a profile shows garbage collection taking real time, convert the hottest loops to scratch objects. Pools (Chapter 10’s particles, Chapter 14’s projectiles) apply the same idea to whole objects: allocate once, reuse forever.

### 13.6 GPU memory and disposal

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

### 13.7 Pixels: resolution is the biggest dial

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

### 13.8 Mobile and laptops

Phones and thin laptops throttle their processors when they get hot, so a game that runs at 60 for two minutes may drop to 40 after ten. Design for sustained performance:

- Default to a pixel ratio of 1 to 1.5 on phones, shadows at 1024 or off, and no post-processing; let players raise them.
- Prefer baked lighting, blob shadows and emissive materials over real-time lights.
- Keep textures at 1024 or below and use KTX2 compression (Chapter 6).
- Respect the frame rate the device holds: a steady 30 feels better than a frame rate that swings between 60 and 35.
- On laptops, `powerPreference: 'high-performance'` in the renderer options asks for the discrete GPU where there is one.

### 13.9 Download size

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

### 13.10 WebGPU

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

### Exercises

1. Add `frameReport` and stats.js to Scrap Arena behind a debug key. Record the draw call count, then find and remove at least five calls.
2. Wire `AdaptiveResolution` into Scrap Arena’s render callback, including resizing the composer. Throttle the CPU in the browser’s Performance panel and watch resolution adapt.
3. Remove every per-frame allocation from `Game.fixedUpdate` and `Combat.fixedUpdate` using scratch vectors. Measure garbage collection before and after with a ten-second profile.
4. Switch Scrap Arena from `@dimforge/rapier3d-compat` to `@dimforge/rapier3d` with a WebAssembly plugin for Vite, and measure the new download size of the build.

## Chapter 14: Worked project: Scrap Arena

This chapter assembles everything into one complete, small game. Scrap Arena is a third-person arena shooter: you pilot a mech built from boxes, drones attack in waves that grow each round, destroyed drones drop salvage, and each part you collect bolts onto your mech and changes how it plays. The game type-checks, builds, and its simulation passes the tests described throughout the book. It has not been watched running in a browser (see the preface), so treat your first `npm run dev` as the final test.

### 14.1 The design in one page

| Element | Decision |
| --- | --- |
| Camera | Third person, spring arm, mouse look, pointer lock |
| Controls | WASD move relative to camera, mouse aim, click fire, Space jump, Shift boost; gamepad left stick moves |
| Player | Mech with 100 health, base speed 6 m/s, jump 6 m/s, 4 shots a second |
| Enemies | Hovering drones; wave N has N + 2 drones; they chase, then circle at about 9 m and fire every 1.5 s when they can see you |
| Salvage | 60 percent of destroyed drones drop a part: sprinter legs (speed and jump times 1.3 and 1.2), plated torso (damage times 0.6), rapid cannon (fire rate times 1.8) |
| Level | 60 by 60 m walled arena with 40 seeded cover crates and a clear spawn area |
| End | Health reaches zero: show wave reached and kills, offer to play again |

The source layout is the one from Chapter 12. Chapters 7 to 13 already listed `Loop.ts`, `Input.ts`, `Events.ts`, `Physics.ts`, `ThirdPersonCamera.ts`, `Particles.ts`, `PostFX.ts`, `Sfx.ts` and `Hud.ts` in full. This chapter lists the rest: the arena, the mech, the drones, combat, salvage, the `Game` class that ties the simulation together, and `main.ts`, which connects it to the browser.

### 14.2 Project files

```json
{
  "name": "scrap-arena",
  "version": "1.0.0",
  "description": "Scrap Arena: the worked example game from Building 3D Browser Games with three.js",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "test": "vitest run",
    "typecheck": "tsc"
  },
  "license": "MIT",
  "dependencies": {
    "@dimforge/rapier3d-compat": "0.21.0",
    "three": "0.188.0"
  },
  "devDependencies": {
    "@types/three": "0.188.0",
    "typescript": "7.1.2",
    "vite": "8.4.5",
    "vitest": "5.1.2"
  },
  "type": "module",
  "private": true
}
```

Versions are pinned exactly, so the game builds the same way next year. `index.html`, `vite.config.ts`, `tsconfig.json` and the first part of `style.css` are in Chapter 1, and the HUD styles in Chapter 11.

### 14.3 The arena

```ts
import * as THREE from 'three';
import type { Physics } from './Physics';

export interface ArenaOptions {
  size: number;
  crateCount: number;
  seed: number;
}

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

/**
 * Builds a walled arena: floor, four walls and cover crates.
 * Crates share one InstancedMesh (one draw call) and get static colliders.
 */
export function buildArena(scene: THREE.Scene, physics: Physics, opts: ArenaOptions) {
  const { size, crateCount, seed } = opts;
  const random = rng(seed);
  const group = new THREE.Group();
  group.name = 'arena';

  const floorMat = new THREE.MeshStandardMaterial({ color: 0x3a3f47, roughness: 0.9, metalness: 0.1 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(size, size), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  group.add(floor);
  physics.addStaticBox(new THREE.Vector3(size, 1, size), new THREE.Vector3(0, -0.5, 0));

  const wallMat = new THREE.MeshStandardMaterial({ color: 0x59606b, roughness: 0.7, metalness: 0.4 });
  const wallH = 4;
  const half = size / 2;
  const walls: Array<[THREE.Vector3, THREE.Vector3]> = [
    [new THREE.Vector3(size, wallH, 1), new THREE.Vector3(0, wallH / 2, -half)],
    [new THREE.Vector3(size, wallH, 1), new THREE.Vector3(0, wallH / 2, half)],
    [new THREE.Vector3(1, wallH, size), new THREE.Vector3(-half, wallH / 2, 0)],
    [new THREE.Vector3(1, wallH, size), new THREE.Vector3(half, wallH / 2, 0)],
  ];
  for (const [s, p] of walls) {
    const wall = new THREE.Mesh(new THREE.BoxGeometry(s.x, s.y, s.z), wallMat);
    wall.position.copy(p);
    wall.castShadow = wall.receiveShadow = true;
    group.add(wall);
    physics.addStaticBox(s, p);
  }

  const crateGeo = new THREE.BoxGeometry(1, 1, 1);
  const crateMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0.3 });
  const crates = new THREE.InstancedMesh(crateGeo, crateMat, crateCount);
  crates.castShadow = crates.receiveShadow = true;
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const color = new THREE.Color();
  const placed: THREE.Vector3[] = [];
  for (let i = 0; i < crateCount; i++) {
    const s = 1 + random() * 2;
    const p = new THREE.Vector3((random() - 0.5) * (size - 8), s / 2, (random() - 0.5) * (size - 8));
    // Keep the spawn area in the middle clear.
    if (p.length() < 6) p.setLength(6 + random() * 4).setY(s / 2);
    const rotY = random() * Math.PI;
    q.setFromAxisAngle(THREE.Object3D.DEFAULT_UP, rotY);
    m.compose(p, q, new THREE.Vector3(s, s, s));
    crates.setMatrixAt(i, m);
    crates.setColorAt(i, color.setHSL(0.07 + random() * 0.05, 0.5, 0.35 + random() * 0.15));
    physics.addStaticBox(new THREE.Vector3(s, s, s), p, rotY);
    placed.push(p);
  }
  crates.computeBoundingSphere();
  group.add(crates);
  scene.add(group);
  return { group, crates, cratePositions: placed };
}
```

The visible floor is a plane, but its collider is a 1 m thick box whose top sits at y = 0: thin colliders are easier to tunnel through, and a thick one costs nothing. Each crate’s matrix and collider use the same position, rotation and scale, so what you see is what you hit. Because the crate material is white and each instance has its own colour from `setColorAt`, forty crates in four shades of rust still draw in one call.

### 14.4 The mech

Chapter 9 explained the controller and movement; here is the complete class, including the part hierarchy and salvage installation.

```ts
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../world/Physics';

export type Slot = 'legs' | 'torso' | 'arm';
export interface PartStats { speed: number; armor: number; fireRate: number; jump: number }

/** Each salvaged part changes the mech's stats. Values are multipliers or additions on the base. */
export const PARTS: Record<string, { slot: Slot; color: number; stats: Partial<PartStats> }> = {
  'sprinter-legs': { slot: 'legs', color: 0x4fc3f7, stats: { speed: 1.3, jump: 1.2 } },
  'plated-torso': { slot: 'torso', color: 0x9e9e9e, stats: { armor: 0.6 } },
  'rapid-cannon': { slot: 'arm', color: 0xffb74d, stats: { fireRate: 1.8 } },
};

export interface MechIntent {
  move: { x: number; y: number }; // x strafe, y forward, in [-1, 1]
  cameraYaw: number; // radians; movement is relative to where the camera looks
  jump: boolean;
  boost: boolean;
}

/**
 * The player's mech: a hierarchy of primitive parts driven by a Rapier kinematic character controller.
 * Rendering reads `prevPosition`/`position` to interpolate between fixed steps.
 */
export class Mech {
  readonly root = new THREE.Group();
  readonly parts: Record<Slot | 'hips' | 'legL' | 'legR' | 'armL', THREE.Object3D>;
  readonly muzzle = new THREE.Object3D();
  readonly position = new THREE.Vector3();
  readonly prevPosition = new THREE.Vector3();
  yaw = 0;
  prevYaw = 0;
  velocityY = 0;
  grounded = false;
  health = 100;
  readonly maxHealth = 100;
  stats: PartStats = { speed: 6, armor: 1, fireRate: 4, jump: 6 };
  readonly installed: Partial<Record<Slot, string>> = {};
  private walkPhase = 0;
  readonly body: RAPIER.RigidBody;
  readonly collider: RAPIER.Collider;
  private readonly controller: RAPIER.KinematicCharacterController;

  constructor(private readonly physics: Physics, spawn: THREE.Vector3) {
    const metal = (color: number) => new THREE.MeshStandardMaterial({ color, metalness: 0.7, roughness: 0.35 });
    const box = (w: number, h: number, d: number, color: number) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), metal(color));
      m.castShadow = true;
      return m;
    };

    // Build the hierarchy: root (at feet) > hips > torso > arm > muzzle; hips > legs.
    const hips = new THREE.Group();
    hips.position.y = 1.0;
    const torso = box(1.2, 0.8, 0.8, 0x8d6e63);
    torso.position.y = 0.6;
    const cockpit = box(0.5, 0.3, 0.1, 0x80deea);
    cockpit.position.set(0, 0.1, 0.42);
    (cockpit.material as THREE.MeshStandardMaterial).emissive.set(0x26c6da);
    torso.add(cockpit);
    const legL = new THREE.Group();
    const legR = new THREE.Group();
    for (const [leg, x] of [[legL, -0.35], [legR, 0.35]] as const) {
      leg.position.x = x;
      const shin = box(0.3, 1.0, 0.35, 0x6d4c41);
      shin.position.y = -0.5; // pivot at the hip joint
      leg.add(shin);
      hips.add(leg);
    }
    const arm = box(0.3, 0.3, 1.1, 0x795548);
    arm.position.set(0.8, 0.1, 0.3);
    this.muzzle.position.set(0, 0, 0.6);
    arm.add(this.muzzle);
    const armL = box(0.3, 0.3, 0.8, 0x795548);
    armL.position.set(-0.8, 0.1, 0.1);
    torso.add(arm, armL);
    hips.add(torso);
    this.root.add(hips);
    this.parts = { hips, torso, legs: hips, legL, legR, arm, armL };

    // Physics: a capsule that the character controller slides around the level.
    // Spawn it a little above the ground: the controller cannot push itself out of a collider it
    // already overlaps (its 0.02 m "offset" counts), and it would slowly sink through the floor.
    const R = physics.R;
    const halfHeight = 0.5;
    const radius = 0.6;
    this.body = physics.world.createRigidBody(
      R.RigidBodyDesc.kinematicPositionBased().setTranslation(spawn.x, spawn.y + halfHeight + radius + 0.1, spawn.z),
    );
    this.collider = physics.world.createCollider(R.ColliderDesc.capsule(halfHeight, radius), this.body);
    this.controller = physics.world.createCharacterController(0.02);
    this.controller.setUp({ x: 0, y: 1, z: 0 });
    this.controller.setMaxSlopeClimbAngle((45 * Math.PI) / 180);
    this.controller.enableAutostep(0.4, 0.2, false);
    this.controller.enableSnapToGround(0.3);
    this.footOffset = halfHeight + radius;
    this.readBody();
    this.prevPosition.copy(this.position);
  }

  private footOffset: number;

  private readBody() {
    const t = this.body.translation();
    this.position.set(t.x, t.y - this.footOffset, t.z);
  }

  fixedUpdate(dt: number, intent: MechIntent): void {
    this.prevPosition.copy(this.position);
    this.prevYaw = this.yaw;

    // Camera-relative movement on the ground plane.
    const sin = Math.sin(intent.cameraYaw);
    const cos = Math.cos(intent.cameraYaw);
    const speed = this.stats.speed * (intent.boost ? 1.6 : 1);
    // forward = (sin, 0, cos); right = (-cos, 0, sin) in three.js's right-handed frame.
    const vx = (-intent.move.x * cos + intent.move.y * sin) * speed;
    const vz = (intent.move.x * sin + intent.move.y * cos) * speed;

    if (this.grounded && intent.jump) this.velocityY = this.stats.jump;
    this.velocityY -= 9.81 * 2 * dt; // mechs feel heavier with stronger gravity
    if (this.grounded && this.velocityY < 0) this.velocityY = -1; // keep pressed onto the ground

    const desired = { x: vx * dt, y: this.velocityY * dt, z: vz * dt };
    this.controller.computeColliderMovement(this.collider, desired);
    const move = this.controller.computedMovement();
    const t = this.body.translation();
    this.body.setNextKinematicTranslation({ x: t.x + move.x, y: t.y + move.y, z: t.z + move.z });
    this.grounded = this.controller.computedGrounded();
    if (this.grounded && this.velocityY > 0 && move.y < desired.y * 0.5) this.velocityY = 0; // hit a ceiling

    // Turn to face the direction of travel, smoothly (exponential approach is frame-rate independent).
    const planar = Math.hypot(vx, vz);
    if (planar > 0.1) {
      const target = Math.atan2(vx, vz);
      this.yaw += shortestAngle(this.yaw, target) * (1 - Math.exp(-10 * dt));
    }
    this.walkPhase += planar * dt * 1.6;
    this.walkAmount = Math.min(1, planar / this.stats.speed);
  }

  private walkAmount = 0;

  /** Called after physics has stepped so position reflects the solved body. */
  postPhysics(): void {
    this.readBody();
  }

  /** Visual-only update, interpolated between fixed steps. */
  render(alpha: number): void {
    this.root.position.lerpVectors(this.prevPosition, this.position, alpha);
    this.root.rotation.y = this.prevYaw + shortestAngle(this.prevYaw, this.yaw) * alpha;
    // Procedural walk cycle: legs swing opposite, hips bob twice per stride.
    const swing = Math.sin(this.walkPhase) * 0.6 * this.walkAmount;
    this.parts.legL.rotation.x = swing;
    this.parts.legR.rotation.x = -swing;
    this.parts.hips.position.y = 1.0 + Math.abs(Math.cos(this.walkPhase)) * 0.08 * this.walkAmount;
  }

  /** Install a salvaged part: recolour that slot and recompute stats from the base. */
  install(partId: string): void {
    const part = PARTS[partId];
    if (!part) throw new Error(`Unknown part ${partId}`);
    this.installed[part.slot] = partId;
    const base: PartStats = { speed: 6, armor: 1, fireRate: 4, jump: 6 };
    for (const id of Object.values(this.installed)) {
      const s = PARTS[id!].stats;
      if (s.speed) base.speed *= s.speed;
      if (s.jump) base.jump *= s.jump;
      if (s.fireRate) base.fireRate *= s.fireRate;
      if (s.armor) base.armor *= s.armor;
    }
    this.stats = base;
    const target = part.slot === 'legs' ? [this.parts.legL, this.parts.legR] : [this.parts[part.slot]];
    for (const obj of target) {
      obj.traverse((o) => {
        if (o instanceof THREE.Mesh) (o.material as THREE.MeshStandardMaterial).color.set(part.color);
      });
    }
  }

  damage(amount: number): number {
    this.health = Math.max(0, this.health - amount * this.stats.armor);
    return this.health;
  }

  dispose(): void {
    this.physics.world.removeCharacterController(this.controller);
    this.physics.world.removeRigidBody(this.body);
    this.root.traverse((o) => {
      if (o instanceof THREE.Mesh) {
        o.geometry.dispose();
        (o.material as THREE.Material).dispose();
      }
    });
  }
}

/** Signed smallest difference from angle a to angle b, in (-PI, PI]. */
export function shortestAngle(a: number, b: number): number {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d <= -Math.PI) d += Math.PI * 2;
  return d;
}
```

Three details. `install` recomputes stats from the base every time rather than multiplying the current stats, so installing the same slot twice replaces the old part instead of stacking it; the test confirmed sprinter legs plus rapid cannon give speed 7.8 and fire rate 7.2, and adding the plated torso makes a 10 point hit cost only 6. `shortestAngle` makes turning take the short way round: without it, a mech facing 179 degrees that wants to face -179 degrees would spin almost a full circle. And each box gets its own material, which costs a few extra draw calls but lets a salvaged part recolour just its slot. For a Scrapborn-style game with many parts you would load each part as a glTF, attach it to named hardpoints, and share materials between parts of the same type.

### 14.5 Drones

```ts
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../world/Physics';

/**
 * A hovering enemy drone with a two-state brain: chase until in range, then strafe and shoot.
 * Its collider is kinematic so projectiles can hit it; movement is plain steering, not physics.
 */
export class Drone {
  readonly mesh: THREE.Group;
  readonly position = new THREE.Vector3();
  readonly prevPosition = new THREE.Vector3();
  readonly velocity = new THREE.Vector3();
  health = 30;
  cooldown = 1 + Math.random();
  state: 'chase' | 'attack' = 'chase';
  readonly body: RAPIER.RigidBody;
  readonly collider: RAPIER.Collider;
  private readonly strafeDir = Math.random() < 0.5 ? 1 : -1;

  constructor(private readonly physics: Physics, spawn: THREE.Vector3, sharedGeo: THREE.BufferGeometry, sharedMat: THREE.Material) {
    this.mesh = new THREE.Group();
    const core = new THREE.Mesh(sharedGeo, sharedMat);
    core.castShadow = true;
    this.mesh.add(core);
    this.position.copy(spawn);
    this.prevPosition.copy(spawn);
    const R = physics.R;
    this.body = physics.world.createRigidBody(
      R.RigidBodyDesc.kinematicPositionBased().setTranslation(spawn.x, spawn.y, spawn.z),
    );
    this.collider = physics.world.createCollider(R.ColliderDesc.ball(0.6), this.body);
  }

  /** Returns true when the drone wants to fire this step. */
  fixedUpdate(dt: number, target: THREE.Vector3, hasLineOfSight: boolean): boolean {
    this.prevPosition.copy(this.position);
    const toTarget = target.clone().sub(this.position);
    toTarget.y = 0;
    const dist = toTarget.length();
    this.state = dist < 12 && hasLineOfSight ? 'attack' : 'chase';

    const desired = new THREE.Vector3();
    if (this.state === 'chase') {
      desired.copy(toTarget).setLength(5);
    } else {
      // Circle the player at roughly 9 m.
      const side = new THREE.Vector3(-toTarget.z, 0, toTarget.x).setLength(3 * this.strafeDir);
      const keep = toTarget.clone().setLength((dist - 9) * 1.5);
      desired.copy(side).add(keep);
    }
    // Steering: accelerate velocity toward the desired velocity.
    this.velocity.lerp(desired, 1 - Math.exp(-3 * dt));
    this.position.addScaledVector(this.velocity, dt);
    this.position.y = 2.5 + Math.sin(performance.now() * 0.003 + this.strafeDir) * 0.2;
    this.body.setNextKinematicTranslation(this.position);

    this.cooldown -= dt;
    if (this.state === 'attack' && this.cooldown <= 0) {
      this.cooldown = 1.5;
      return true;
    }
    return false;
  }

  render(alpha: number, target: THREE.Vector3): void {
    this.mesh.position.lerpVectors(this.prevPosition, this.position, alpha);
    this.mesh.lookAt(target.x, this.mesh.position.y, target.z);
  }

  dispose(): void {
    this.physics.world.removeRigidBody(this.body);
  }
}
```

The drone’s brain is a two-state machine with steering: in the chase state it heads for the player at 5 m/s; in the attack state it combines a sideways component (circling) with a radial one that pushes it toward a 9 m ring, and it fires when its cooldown expires. Blending velocity toward the desired velocity, instead of setting it, gives smooth, slightly floaty turns that suit a drone. The hover bob uses `performance.now()` for simplicity, which makes it the one part of the simulation that is not deterministic; pass an elapsed-time value in instead if you need replays (Chapter 12, exercise 4). The game AI book in this series takes these ideas much further, with pathfinding around obstacles, flocking, behaviour trees and utility-based decisions.

### 14.6 Combat

```ts
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../world/Physics';

export interface Damageable {
  damage(amount: number): void;
}

interface Projectile {
  mesh: THREE.Mesh;
  velocity: THREE.Vector3;
  life: number;
  damage: number;
  owner: RAPIER.Collider | undefined;
  active: boolean;
}

/**
 * Pooled projectiles. Each fixed step a projectile casts a ray along the segment it is about to travel,
 * so fast bullets cannot tunnel through thin walls (a common bug when testing overlap at the end point only).
 */
export class Combat {
  private pool: Projectile[] = [];
  private targets = new Map<number, Damageable>();
  readonly group = new THREE.Group();
  onHit: (point: THREE.Vector3, hitTarget: boolean) => void = () => {};

  constructor(private readonly physics: Physics, size = 64) {
    const geo = new THREE.SphereGeometry(0.12, 8, 6);
    const playerMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 2.5, 0.8) }); // >1 so bloom picks it up
    const enemyMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.5, 0.4, 2.5) });
    for (let i = 0; i < size; i++) {
      const mesh = new THREE.Mesh(geo, i % 2 ? enemyMat : playerMat);
      mesh.visible = false;
      this.group.add(mesh);
      this.pool.push({ mesh, velocity: new THREE.Vector3(), life: 0, damage: 0, owner: undefined, active: false });
    }
    this.playerMat = playerMat;
    this.enemyMat = enemyMat;
  }

  private playerMat: THREE.Material;
  private enemyMat: THREE.Material;

  register(collider: RAPIER.Collider, target: Damageable): void {
    this.targets.set(collider.handle, target);
  }

  unregister(collider: RAPIER.Collider): void {
    this.targets.delete(collider.handle);
  }

  get activeCount(): number {
    return this.pool.filter((p) => p.active).length;
  }

  fire(origin: THREE.Vector3, direction: THREE.Vector3, opts: { speed: number; damage: number; owner?: RAPIER.Collider; enemy?: boolean }): boolean {
    const p = this.pool.find((q) => !q.active);
    if (!p) return false; // pool exhausted: skip the shot rather than allocate mid-game
    p.active = true;
    p.life = 2;
    p.damage = opts.damage;
    p.owner = opts.owner;
    p.mesh.material = opts.enemy ? this.enemyMat : this.playerMat;
    p.mesh.position.copy(origin);
    p.velocity.copy(direction).normalize().multiplyScalar(opts.speed);
    p.mesh.visible = true;
    return true;
  }

  fixedUpdate(dt: number): void {
    const dir = new THREE.Vector3();
    for (const p of this.pool) {
      if (!p.active) continue;
      p.life -= dt;
      const step = p.velocity.length() * dt;
      dir.copy(p.velocity).normalize();
      const hit = this.physics.raycast(p.mesh.position, dir, step, p.owner);
      if (hit) {
        const target = this.targets.get(hit.collider.handle);
        target?.damage(p.damage);
        this.onHit(hit.point, !!target);
        this.release(p);
        continue;
      }
      p.mesh.position.addScaledVector(dir, step);
      if (p.life <= 0) this.release(p);
    }
  }

  private release(p: Projectile) {
    p.active = false;
    p.mesh.visible = false;
  }

  dispose(): void {
    (this.pool[0]?.mesh.geometry as THREE.BufferGeometry | undefined)?.dispose();
    this.playerMat.dispose();
    this.enemyMat.dispose();
  }
}
```

The combat system never asks “what kind of thing did I hit?” It keeps a map from collider handle to anything with a `damage` method, so the player, drones, and later destructible crates or turrets all plug in the same way. Each projectile raycasts along the distance it will travel this step, excluding its owner’s collider so shots never hit the shooter. The anti-tunnelling test fired a bullet at 300 m/s (5 m per step) at a wall 5 cm thick: it stopped at the wall, then, with the wall removed, it hit the target behind. The pool test confirmed that a full pool refuses a shot instead of allocating. Hidden pooled meshes are skipped by the renderer, so 64 idle projectiles cost nothing.

### 14.7 Salvage

```ts
import * as THREE from 'three';
import { PARTS } from '../entities/Mech';

interface Pickup { mesh: THREE.Mesh; part: string; age: number }

/** Scrap parts that drop from destroyed enemies. Walk over one to bolt it onto your mech. */
export class Pickups {
  readonly group = new THREE.Group();
  private items: Pickup[] = [];
  private geo = new THREE.OctahedronGeometry(0.4);

  spawn(position: THREE.Vector3, part: string): void {
    const def = PARTS[part];
    const mat = new THREE.MeshStandardMaterial({ color: def.color, emissive: def.color, emissiveIntensity: 0.6 });
    const mesh = new THREE.Mesh(this.geo, mat);
    mesh.position.copy(position).setY(0.8);
    this.group.add(mesh);
    this.items.push({ mesh, part, age: 0 });
  }

  /** Returns the parts collected this step by something at `collector` within `radius`. */
  fixedUpdate(dt: number, collector: THREE.Vector3, radius = 1.5): string[] {
    const got: string[] = [];
    this.items = this.items.filter((it) => {
      it.age += dt;
      it.mesh.rotation.y += dt * 2;
      it.mesh.position.y = 0.8 + Math.sin(it.age * 3) * 0.15;
      const dx = it.mesh.position.x - collector.x;
      const dz = it.mesh.position.z - collector.z;
      if (dx * dx + dz * dz < radius * radius) {
        got.push(it.part);
        this.group.remove(it.mesh);
        (it.mesh.material as THREE.Material).dispose();
        return false;
      }
      return true;
    });
    return got;
  }

  get count(): number {
    return this.items.length;
  }
}
```

Pickups use a squared-distance check on the ground plane rather than physics sensors: with a handful of items, comparing squared distances (no square root) is the cheapest correct test. Chapter 9’s sensors are the better tool when many objects need overlap checks against many zones. The test placed a part 3 m away (not collected), then 1 m away (collected and removed).

### 14.8 The Game class

`Game` owns the scene and every simulation system, applies the rules (waves, deaths, drops, salvage) and emits events. It contains no browser code, which is why it runs under Node in tests.

```ts
import * as THREE from 'three';
import { EventBus, type GameEvents } from '../core/Events';
import { Physics, type Rapier } from '../world/Physics';
import { buildArena, rng } from '../world/Arena';
import { Mech, PARTS } from '../entities/Mech';
import { Drone } from '../entities/Drone';
import { Combat } from '../systems/Combat';
import { Pickups } from '../systems/Pickups';
import { Particles } from '../fx/Particles';
import { ThirdPersonCamera } from '../camera/ThirdPersonCamera';

export type GameState = 'title' | 'playing' | 'paused' | 'over';

/** One step's worth of player intent, gathered from whatever input devices exist. */
export interface Controls {
  move: { x: number; y: number };
  look: { x: number; y: number };
  jump: boolean;
  boost: boolean;
  fire: boolean;
}

export const NO_CONTROLS: Controls = { move: { x: 0, y: 0 }, look: { x: 0, y: 0 }, jump: false, boost: false, fire: false };

/**
 * Everything that is the game, and nothing that is the browser: no renderer, DOM or audio here,
 * which is what lets the whole simulation run under Node in tests.
 */
export class Game {
  readonly scene = new THREE.Scene();
  readonly camera: THREE.PerspectiveCamera;
  readonly events = new EventBus<GameEvents>();
  readonly physics: Physics;
  readonly mech: Mech;
  readonly cam: ThirdPersonCamera;
  readonly combat: Combat;
  readonly pickups = new Pickups();
  readonly particles = new Particles(1500);
  drones: Drone[] = [];
  state: GameState = 'title';
  wave = 0;
  kills = 0;
  private fireCooldown = 0;
  private droneGeo = new THREE.IcosahedronGeometry(0.6, 1);
  private droneMat = new THREE.MeshStandardMaterial({ color: 0x222831, metalness: 0.8, roughness: 0.3, emissive: 0xff2a6d, emissiveIntensity: 0.4 });
  private random = rng(7);

  constructor(R: Rapier, aspect = 16 / 9) {
    this.physics = new Physics(R);
    this.camera = new THREE.PerspectiveCamera(65, aspect, 0.1, 300);
    this.setupScene();
    buildArena(this.scene, this.physics, { size: 60, crateCount: 40, seed: 1234 });
    this.mech = new Mech(this.physics, new THREE.Vector3(0, 0, 0));
    this.scene.add(this.mech.root);
    // Colliders join Rapier's query structures on the next step. Step once now so the
    // character controller can see the floor on the very first frame.
    this.physics.step();
    this.cam = new ThirdPersonCamera(this.camera, this.physics, this.mech.collider);
    this.combat = new Combat(this.physics);
    this.combat.register(this.mech.collider, {
      damage: (n) => {
        const h = this.mech.damage(n);
        this.events.emit('player:damaged', { health: h, max: this.mech.maxHealth });
        if (h <= 0 && this.state === 'playing') {
          this.state = 'over';
          this.events.emit('player:died', undefined);
        }
      },
    });
    this.combat.onHit = (point) => {
      this.particles.burst(point, 12, 4);
      this.events.emit('hit:spark', { position: point });
    };
    this.scene.add(this.combat.group, this.pickups.group, this.particles.points);
  }

  private setupScene() {
    this.scene.background = new THREE.Color(0x10141c);
    this.scene.fog = new THREE.Fog(0x10141c, 30, 90);
    this.scene.add(new THREE.HemisphereLight(0xbcd7ff, 0x2a2018, 1.2));
    const sun = new THREE.DirectionalLight(0xfff1dd, 2.5);
    sun.position.set(20, 30, 10);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    const s = 35;
    Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: 80 });
    sun.shadow.bias = -0.0005;
    sun.shadow.normalBias = 0.02;
    this.scene.add(sun);
  }

  start(): void {
    this.state = 'playing';
    this.nextWave();
  }

  private nextWave() {
    this.wave++;
    const count = 2 + this.wave;
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + this.random();
      const p = new THREE.Vector3(Math.cos(a) * 25, 2.5, Math.sin(a) * 25);
      const d = new Drone(this.physics, p, this.droneGeo, this.droneMat);
      this.combat.register(d.collider, { damage: (n) => (d.health -= n) });
      this.drones.push(d);
      this.scene.add(d.mesh);
    }
  }

  fixedUpdate(dt: number, c: Controls): void {
    if (this.state !== 'playing') return;
    this.cam.look(c.look.x, c.look.y);
    this.mech.fixedUpdate(dt, { move: c.move, cameraYaw: this.cam.yaw, jump: c.jump, boost: c.boost });

    // Player weapon: fire along the camera's aim from the cannon muzzle.
    this.fireCooldown -= dt;
    if (c.fire && this.fireCooldown <= 0) {
      this.fireCooldown = 1 / this.mech.stats.fireRate;
      this.mech.root.updateMatrixWorld(true);
      const origin = this.mech.muzzle.getWorldPosition(new THREE.Vector3());
      const aim = this.cam.forward();
      aim.y += 0.08; // the camera looks down slightly; lift shots toward the crosshair
      if (this.combat.fire(origin, aim, { speed: 60, damage: 10, owner: this.mech.collider })) {
        this.events.emit('weapon:fired', { position: origin });
      }
    }

    const target = this.mech.position.clone().setY(1.5);
    for (const d of this.drones) {
      const toPlayer = target.clone().sub(d.position);
      const hit = this.physics.raycast(d.position, toPlayer.clone().normalize(), toPlayer.length(), d.collider);
      const los = !hit || hit.collider.handle === this.mech.collider.handle;
      if (d.fixedUpdate(dt, target, los)) {
        this.combat.fire(d.position, toPlayer, { speed: 25, damage: 8, owner: d.collider, enemy: true });
      }
    }

    this.physics.step();
    this.mech.postPhysics();
    this.combat.fixedUpdate(dt);

    // Remove destroyed drones, drop scrap.
    const parts = Object.keys(PARTS);
    this.drones = this.drones.filter((d) => {
      if (d.health > 0) return true;
      this.kills++;
      this.particles.burst(d.position, 60, 8);
      this.events.emit('enemy:killed', { position: d.position.clone() });
      if (this.random() < 0.6) this.pickups.spawn(d.position, parts[Math.floor(this.random() * parts.length)]);
      this.combat.unregister(d.collider);
      this.scene.remove(d.mesh);
      d.dispose();
      return false;
    });
    if (this.drones.length === 0) this.nextWave();

    for (const part of this.pickups.fixedUpdate(dt, this.mech.position)) {
      this.mech.install(part);
      this.events.emit('scrap:collected', { part, total: Object.keys(this.mech.installed).length });
    }
  }

  /** Visual updates between fixed steps. `alpha` blends previous and current simulation states. */
  render(alpha: number, dt: number): void {
    this.mech.render(alpha);
    const target = this.mech.root.position;
    for (const d of this.drones) d.render(alpha, target);
    this.particles.update(dt);
    this.cam.update(target, dt);
  }

  dispose(): void {
    this.mech.dispose();
    this.drones.forEach((d) => d.dispose());
    this.combat.dispose();
    this.physics.dispose();
    this.droneGeo.dispose();
    this.droneMat.dispose();
    this.events.clear();
  }
}
```

The order inside `fixedUpdate` matters and is worth memorising for any physics game:

1. **Read intent:** camera look, then the mech’s desired movement.
2. **Act:** fire weapons, run enemy brains (which also cast line-of-sight rays against last step’s world).
3. **Step physics once.**
4. **Read results:** the mech’s solved position, then projectiles, which test against the updated world.
5. **Apply consequences:** remove the dead, drop salvage, start the next wave, install collected parts.

The sun’s shadow box is a fixed 70 by 70 metres covering the whole arena, so Chapter 5’s follow-sun is unnecessary here. In a larger world, swap in `makeFollowSun`.

### 14.9 main.ts: connecting the browser

```ts
import * as THREE from 'three';
import { loadRapier } from './world/Physics';
import { Game, NO_CONTROLS } from './game/Game';
import { FixedLoop } from './core/Loop';
import { Input } from './core/Input';
import { createPostFX } from './fx/PostFX';
import { Hud } from './ui/Hud';
import { Sfx } from './audio/Sfx';

const canvas = document.querySelector<HTMLCanvasElement>('#game')!;
const hud = new Hud(document.querySelector<HTMLElement>('#hud')!);

const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const R = await loadRapier();
const game = new Game(R, window.innerWidth / window.innerHeight);
const post = createPostFX(renderer, game.scene, game.camera);
const input = new Input(window);
const sfx = new Sfx();

window.addEventListener('gamepadconnected', (e) => (input.gamepadIndex = e.gamepad.index));
window.addEventListener('gamepaddisconnected', () => (input.gamepadIndex = null));

function resize() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  renderer.setSize(w, h, false);
  post.setSize(w, h);
  game.camera.aspect = w / h;
  game.camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

game.events.on('player:damaged', ({ health, max }) => hud.setHealth(health, max));
game.events.on('weapon:fired', () => sfx.shoot());
game.events.on('enemy:killed', () => sfx.explosion());
game.events.on('scrap:collected', () => sfx.pickup());
game.events.on('player:died', () => {
  document.exitPointerLock();
  hud.showPanel('Scrapped', `You reached wave ${game.wave} with ${game.kills} kills.`, 'Play again', () => location.reload());
});

async function play() {
  await sfx.unlock(); // must happen inside the click
  hud.hidePanel();
  await canvas.requestPointerLock();
  if (game.state === 'title') game.start();
  else game.state = 'playing';
}
hud.showPanel('Scrap Arena', 'WASD move, mouse aim, click fire, Space jump, Shift boost. Salvage parts from drones.', 'Play', play);

document.addEventListener('pointerlockchange', () => {
  if (!document.pointerLockElement && game.state === 'playing') {
    game.state = 'paused';
    hud.showPanel('Paused', 'Click to return to the arena.', 'Resume', play);
  }
});

const loop = new FixedLoop({
  fixedUpdate(dt) {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    const look = input.consumeLook();
    const controls = game.state === 'playing'
      ? { move: input.moveAxis(pads), look, jump: input.wasPressed('jump'), boost: input.isDown('boost'), fire: input.isDown('fire') }
      : NO_CONTROLS;
    game.fixedUpdate(dt, controls);
    input.endStep();
  },
  render(alpha, frameDt) {
    game.render(alpha, frameDt);
    hud.setStats(`Wave ${game.wave}  Kills ${game.kills}  Parts ${Object.keys(game.mech.installed).length}/3`);
    post.render(frameDt);
  },
});
loop.timer.connect(document); // pause the clock while the tab is hidden
renderer.setAnimationLoop((t) => loop.tick(t));
```

`main.ts` is the only file that knows about everything, and it contains no game rules: it creates the platform objects, connects events to sound and interface, and pumps input into the simulation each fixed step. Two details are easy to get wrong. Mouse look is consumed once per fixed step, so mouse movement between steps is never lost or applied twice. And when the game is not playing, the simulation receives `NO_CONTROLS`, so stray clicks on the menu never fire the cannon.

### 14.10 Running it, and where to take it

```bash
$ npm install
$ npm run dev      # play at http://localhost:5173
$ npm test         # 46 tests, about a second
$ npm run build    # type-check, then bundle into dist/
$ npm run preview  # play the production build locally
```

The game’s code is printed across this book, built up chapter by chapter and brought together here. Section 12.2 shows where each file goes, so you can rebuild the project by copying the listings into a new folder.

Scrap Arena is deliberately small. Natural next steps, each building on a chapter of this book:

- Replace the box mech with a glTF model whose parts are found by name, and attach salvage as separate glTF parts on hardpoints (Chapter 6).
- Add a heightfield terrain outside the arena walls and open the arena into a larger world with a follow-sun (Chapters 3, 5 and 9).
- Give drones pathfinding around crates, and add a second enemy type that walks (the game AI book).
- Add a dash with a cooldown and a shield part that absorbs one hit.
- Save the best wave and the player’s settings to `localStorage` (Chapter 11).

### Exercises

1. Balance pass: play five rounds and record the wave reached. Change one number at a time (drone fire rate, damage, drop chance) until an average player reaches wave 5 or 6.
2. Add a fourth part, `boost-thrusters`, that increases boost speed, and give it a new visual: a small emissive box on the mech’s back that appears when installed.
3. Add destructible crates: give each crate instance health, register its collider with `Combat`, and when destroyed, hide the instance by scaling its matrix to zero and remove its collider.
4. Add a minimap: a second orthographic camera looking down at the arena, rendered into a small viewport in the corner with `renderer.setViewport` and `setScissor`.

## Chapter 15: Building and publishing

A browser game is published the moment a static folder of files is online. This chapter takes Scrap Arena from source to a production build, then to three homes: itch.io, the easiest place to share an indie game; GitHub Pages, free hosting tied to your repository; and web game portals such as CrazyGames and Poki, which bring an audience and revenue but set requirements.

### 15.1 The production build

```bash
$ npm test
$ npm run build
$ npm run preview
```

`npm run build` runs `tsc` and then `vite build`, which bundles, minifies and tree-shakes the code, copies `public/` into `dist/`, and gives every JavaScript and CSS file a content hash in its name, such as `index-ByFtjuUx.js`. The hash changes whenever the file’s content changes, so players’ browsers can cache files forever and still get updates: only `index.html`, which is small, needs to be fetched fresh. `npm run preview` serves `dist/` locally at `http://localhost:4173`. Always play the preview before uploading; the development server hides some problems that only appear in a build.

Scrap Arena’s `dist/` on 21 December 2026 held exactly four files: `index.html` and three files in `assets/`. Zipped for upload, it was 1.8 MB.

### 15.2 The pre-flight checklist

Most failed uploads come from the same few mistakes. Check each before publishing anywhere:

| Check | Why it matters | How |
| --- | --- | --- |
| Relative paths everywhere | itch.io, portals and GitHub project pages serve your game from a sub-folder, so `/assets/...` breaks | `base: './'` in Vite, and `./` paths for files in `public/` |
| File name case matches exactly | Your computer may ignore case; web servers do not. `Mech.glb` and `mech.glb` are different files online | Keep all asset names lower-case |
| No external requests you don’t control | Portals block them; third-party CDNs go down | Bundle fonts, decoders and libraries; copy Draco and Basis decoders into `public/` |
| Works without `localStorage` | Private browsing and some embeds restrict it | Wrap storage calls in `try`/`catch` |
| Audio starts after a click | Autoplay policy (Chapter 11) | A Play button that unlocks audio |
| Scales to any size | Embeds and portals use various frame sizes | Resize from the canvas size (Chapter 2) |
| Pause on focus loss | Players switch tabs; portals show ads | Pause on `pointerlockchange` and `visibilitychange` |
| Debug tools off | Stats panels and cheat keys leak into builds | Guard them with `import.meta.env.DEV` |
| Credits and licences | Asset licences often require attribution | A credits screen and a `CREDITS.md` |

`import.meta.env.DEV` is replaced by `true` in the development server and `false` in builds, and the minifier removes code behind `if (import.meta.env.DEV)` entirely, so debug code costs nothing in the shipped game.

### 15.3 Publishing on itch.io

itch.io hosts HTML5 games for free, plays them in the page, and lets you set a price or accept donations. Its [HTML5 documentation](https://itch.io/docs/creators/html5) sets these limits for an uploaded zip (checked December 2026):

| Limit | Value |
| --- | --- |
| Entry point | A file named `index.html` at the top level of the zip |
| Files after extraction | No more than 1,000 |
| Total extracted size | No more than 500 MB |
| Largest single file | 200 MB |
| Path length | 240 characters, including folders |
| File names | Case-sensitive, UTF-8 |

Zip the *contents* of `dist/`, not the folder itself, so `index.html` is at the top level of the zip:

```bash
$ cd dist
$ zip -r ../scrap-arena.zip .
$ cd ..
```

Listing the resulting zip shows `index.html` and `assets/` at its root, which is what itch.io requires. Then:

1. Create a new project on itch.io and set **Kind of project** to **HTML**.
2. Upload the zip and tick **This file will be played in the browser**.
3. Under embed options choose **Embed in page** with a viewport size such as 1280 by 720, or **Click to launch in fullscreen**. Turn on the **Fullscreen button**. Leave **Click to Play** on: the itch.io docs warn that games which start automatically may have audio muted, and the click gives your game its user gesture.
4. Tick **Mobile friendly** only if you have touch controls.
5. Add a cover image, screenshots, a short description, controls and tags, then save as a draft and play-test the page yourself before making it public.

For regular updates, use **butler**, itch.io’s command-line uploader, which sends only the bytes that changed. The [butler documentation](https://itch.io/docs/butler/pushing) gives the form `butler push directory user/game:channel`:

```bash
$ butler login
$ butler push dist yourname/scrap-arena:html5 --userversion 1.0.1
```

After the first push, mark the channel as playable in the browser on the project’s edit page. From then on, one command publishes a new version.

### 15.4 Publishing on GitHub Pages

GitHub Pages serves a static site from a repository for free. Vite’s [static deployment guide](https://vite.dev/guide/static-deploy) gives a GitHub Actions workflow that builds and deploys on every push to `main`. Save it as `.github/workflows/deploy.yml`:

```yaml
# Simple workflow for deploying static content to GitHub Pages
name: Deploy static content to Pages

on:
  # Runs on pushes targeting the default branch
  push:
    branches: ['main']

  # Allows you to run this workflow manually from the Actions tab
  workflow_dispatch:

# Sets the GITHUB_TOKEN permissions to allow deployment to GitHub Pages
permissions:
  contents: read
  pages: write
  id-token: write

# Allow one concurrent deployment
concurrency:
  group: 'pages'
  cancel-in-progress: true

jobs:
  # Single deploy job since we're just deploying
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - name: Set up Node
        uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
        with:
          node-version: lts/*
          cache: 'npm'
      - name: Install dependencies
        run: npm ci
      - name: Build
        run: npm run build
      - name: Setup Pages
        uses: actions/configure-pages@45bfe0192ca1faeb007ade9deae92b16b8254a0d # v6.0.0
      - name: Upload artifact
        uses: actions/upload-pages-artifact@fc324d3547104276b827a68afc52ff2a11cc49c9 # v5.0.0
        with:
          # Upload dist folder
          path: './dist'
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346 # v5.0.1
```

The actions are pinned to full commit hashes, as Vite’s guide does: a hash cannot be moved to point at different code later, which protects your build from a compromised tag. Two settings complete the setup:

1. In the repository, go to **Settings**, then **Pages**, and set **Source** to **GitHub Actions**.
2. Set Vite’s `base`. A project site lives at `https://<user>.github.io/<repo>/`, so Vite’s guide recommends `base: '/<repo>/'`. Scrap Arena’s `base: './'` also works there, and keeps the same build working on itch.io and portals.

Push to `main`, and the Actions tab shows the build; a minute later the game is live. Two cautions: a Pages site is public even when the source is in a private repository on plans that allow that, and the `npm test` step is worth adding before the build so a broken commit never deploys.

### 15.5 Web game portals

Portals such as CrazyGames and Poki bring millions of players and share advertising revenue, in exchange for meeting their technical requirements and integrating their SDK. Their rules change, so read each portal’s current developer documentation before you build for it. As of December 2026:

**CrazyGames** ([technical requirements](https://docs.crazygames.com/requirements/technical/)):

| Requirement | Value |
| --- | --- |
| Total size | 250 MB maximum |
| File count | 1,500 files maximum |
| Initial download | 50 MB maximum; 20 MB or less to be eligible for the mobile homepage. With the SDK, measured up to the first gameplay-start event |
| Browsers | Chrome and Edge expected; games that do not work well on Safari are disabled there |
| Low-end devices | Games are disabled on ChromeOS if they don’t run smoothly on a 4 GB RAM device |
| Input | Mouse, keyboard, and touch if mobile is supported |
| SDK | A basic launch needs the gameplay-start event; a full launch adds gameplay start and stop events and other modules |

**Poki** ([working with Poki](https://developers.poki.com/guide/working-with-poki), [requirements](https://developers.poki.com/guide/requirements-quality)) hand-picks games and asks for web exclusivity: you cannot publish the same game on other web portals, though Steam, app stores and consoles remain yours. Players who reach your game through your own links earn you 100 percent of the revenue, and those who arrive through Poki are split 50/50. Its quality requirements include loading in under 10 seconds, a 16:9 layout that scales to fill the frame, calling `gameplayStart()` on the player’s first input and `gameplayStop()` on any pause or interruption, muting audio during ads, wrapping `localStorage` in `try`/`catch`, bundling all external resources, and supporting Escape or Space to pause.

Portal SDKs share a pattern that fits the architecture of this book neatly. The SDK wants to know when gameplay starts and stops, so it can show adverts at natural breaks. Scrap Arena already has those moments as state changes and events, so an adapter in the platform layer is all it takes:

```ts
// In main.ts, with a portal's SDK loaded (names vary by portal):
game.events.on('player:died', () => portal.gameplayStop());
// in play():        portal.gameplayStart();
// on pause:         portal.gameplayStop();
```

Keep the SDK calls in `main.ts` behind a small interface, so the same build can target several portals (where exclusivity allows) and itch.io with no SDK at all. Scrap Arena’s 1.8 MB zip sits comfortably inside every portal’s size limits.

### 15.6 After launch

- **Collect crashes.** Add a `window.addEventListener('error', ...)` and `unhandledrejection` handler that reports the message and browser to a simple endpoint or an error-tracking service. If you collect any personal data, show a privacy notice, as portals require.
- **Watch the numbers that matter.** Time to first frame, the share of players who press Play, average session length and the wave players reach tell you more than total visits.
- **Version visibly.** Show the version in a corner of the title screen, injected at build time with Vite’s `define` option, so bug reports say which build they came from.
- **Iterate in public.** itch.io devlogs and a short changelog bring returning players.

### 15.7 Release checklist

1. `npm test` passes and `npm run build` succeeds with no type errors.
2. The preview build plays from title to game over in Chrome, Firefox and Safari, on desktop and on a phone if you support it.
3. Load time is measured on a throttled connection, with something on screen within a second.
4. Frame rate holds on the weakest machine you have.
5. Audio starts on the Play click; the game pauses on focus loss and resumes cleanly.
6. Debug keys and panels are gone from the build.
7. The zip has `index.html` at its root and lower-case file names.
8. Credits list every third-party asset and its licence.
9. Page text, controls, screenshots and a cover image are ready.
10. The version number is bumped and tagged in Git.

### Exercises

1. Publish Scrap Arena on itch.io as a draft with Embed in page at 1280 by 720, and play it in the itch.io page. Then push an update with butler and confirm only the changed files were uploaded.
2. Set up the GitHub Pages workflow for your own copy, adding an `npm test` step before the build so a failing test stops the deployment.
3. Write a `Portal` interface with `gameplayStart`, `gameplayStop` and `loadingFinished`, a no-op implementation for itch.io, and wire it into `main.ts`.
4. Add a `visibilitychange` listener that pauses the game when the tab is hidden, and verify that the fixed-step loop does not try to catch up when you return.

## Appendix A: Solutions to exercises

Solutions with code were type-checked and, where marked tested, run as automated tests in the book’s project. Exercises that ask you to measure on your own machine give the method and what to expect rather than a number.

### Chapter 1

1. `new THREE.TorusKnotGeometry(0.6, 0.2, 128, 16)`; set `scene.background = new THREE.Color(0x1b3a4b)`. One turn every four seconds is 2π / 4 radians per second, so `cube.rotation.y += (Math.PI / 2) * dt` and remove the X rotation.
2. With the camera at (4, 3, 4) looking at the origin, the blue Z axis points toward the bottom-left of the screen, and the red X axis toward the bottom-right.
3. `function frame(t: number) { timer.update(t); /* update and render */ requestAnimationFrame(frame); } requestAnimationFrame(frame);`. `renderer.setAnimationLoop(null)` stops the loop entirely; a pause menu can use it to stop rendering and save battery, restarting the loop on resume (connect the timer to the document so the paused time is not counted as one big delta).
4. Pixels scale with the square of the ratio: 3² / 2² = 9 / 4, so 2.25 times as many pixels without the cap.

### Chapter 2

1. Planet group spins with `rotation.y += a * dt`. A moon pivot group is a child of the planet group; the moon mesh is a child of the pivot, offset along X. A satellite pivot is a child of the moon mesh, and the satellite is offset from it. Each pivot rotates independently, and the hierarchy composes the orbits.
2. Convert the target into the base’s parent space, then use `atan2` for yaw and pitch. Tested: with the turret’s parent moved and rotated, the barrel direction matched the direction to the target with a dot product above 0.9999.

```ts
/** Exercise 2.2: point a turret's barrel at a world-space target. */
export function aimAt(base: THREE.Object3D, yoke: THREE.Object3D, target: THREE.Vector3): void {
  base.parent?.updateMatrixWorld(true);
  // Work in the base's parent space so a moved or rotated turret still aims correctly.
  const local = base.parent ? base.parent.worldToLocal(target.clone()) : target.clone();
  const dx = local.x - base.position.x;
  const dz = local.z - base.position.z;
  base.rotation.y = Math.atan2(dx, dz); // the barrel points along +Z at yaw 0
  const dy = local.y - (base.position.y + yoke.position.y);
  yoke.rotation.x = -Math.atan2(dy, Math.hypot(dx, dz)); // negative X rotation pitches +Z upward
}
```

3. With `const h = 6`, use `new THREE.OrthographicCamera(-h / 2 * aspect, h / 2 * aspect, h / 2, -h / 2, 0.1, 100)`. On resize, recompute `left` and `right` from the new aspect, keep `top` and `bottom`, and call `updateProjectionMatrix()`.
4. `add` keeps the part’s local transform, so its old world offset is now applied relative to the mech and it jumps to a new place. `attach` recomputes the local transform so the world transform is unchanged, and the part stays exactly where it was until you move it.

### Chapter 3

1. Allocate `const heights = new Float32Array(verts * verts)` and in the loop store `heights[i] = height(x, z)` where `i = iz * verts + ix`; return `{ geometry: geo, heights }`. That row-major array is what Chapter 9’s `addHeightfield` expects.
2. Tested on a 3 by 3 grid (corners, centre and an edge midpoint all correct):

```ts
/** Exercise 3.2: bilinear height lookup on a makeTerrain-style grid (row-major heights). */
export function heightAt(heights: Float32Array, size: number, segments: number, x: number, z: number): number {
  const n = segments + 1;
  const fx = THREE.MathUtils.clamp((x / size + 0.5) * segments, 0, segments);
  const fz = THREE.MathUtils.clamp((z / size + 0.5) * segments, 0, segments);
  const ix = Math.min(Math.floor(fx), segments - 1);
  const iz = Math.min(Math.floor(fz), segments - 1);
  const tx = fx - ix;
  const tz = fz - iz;
  const h = (cx: number, cz: number) => heights[cz * n + cx];
  const top = THREE.MathUtils.lerp(h(ix, iz), h(ix + 1, iz), tx);
  const bottom = THREE.MathUtils.lerp(h(ix, iz + 1), h(ix + 1, iz + 1), tx);
  return THREE.MathUtils.lerp(top, bottom, tz);
}
```

Bilinear interpolation does not exactly match the rendered triangles, which split each cell along a diagonal; for a character’s feet the difference is negligible, and for exactness, interpolate within the triangle that contains the point.

3. One `InstancedMesh` of 50 posts. On click, raycast, read `hit.instanceId`, then animate that instance: each frame compose a matrix with an increasing X rotation around its base, `setMatrixAt(id, m)` and set `instanceMatrix.needsUpdate = true`.
4. Expect about 2,000 draw calls for separate meshes against 1 for the instanced version, and a much lower CPU frame time with instancing. Read the calls from `renderer.info.render.calls`.

### Chapter 4

1. Highlights from a small light source become hard to see somewhere around roughness 0.6 to 0.7, as the reflection spreads out; with an environment map, reflections stay visible longer. Metal spheres at metalness 1 look nearly black with no environment, which is the lesson of Chapter 5.
2. In `render`: `cockpitMat.emissiveIntensity = 1 + Math.sin(elapsed * Math.PI * 2) * 0.8`.
3. On fire: `flash.position.copy(muzzleWorld); flash.intensity = 30; flashTimer = 0.05;` and in render, when the timer runs out, set intensity back to 0. `renderer.info.programs.length` stays constant because the light already existed.
4. Metal needs something to reflect: give it lower roughness so the headlight spots appear as sharp highlights, and add a dim environment map so its surfaces are not black outside the light cones.

### Chapter 5

1. Without `colorSpace = SRGBColorSpace`, the colour map is treated as linear and then converted for output again, so mid-tones brighten and the texture looks washed out and low in contrast.
2. 4096 × 4096 × 4 bytes = 64 MiB, plus a third for mipmaps, about 85 MiB. A 1.5 GiB budget for the entire game would hold 18 such textures before geometry, render targets and the browser’s own use. In practice, aim for far fewer.
3. Add `scene.add(new THREE.CameraHelper(sun.shadow.camera))`, shrink `left`, `right`, `top` and `bottom` until shadows clip at the edge of the view, then step back up by a few metres. Remember `sun.shadow.camera.updateProjectionMatrix()` after each change.
4. Draw a radial gradient on a canvas (`createRadialGradient` from opaque black to transparent), wrap it in a `CanvasTexture`, and use it on a `PlaneGeometry` with `transparent: true` and `depthWrite: false`, rotated flat. Each frame place it at the drone’s x and z, at y = 0.01, with scale `1 / (1 + droneHeight * 0.3)`.

### Chapter 6

1. Expect large reductions for most marketplace models, often a factor of 5 to 10 in file size and fewer draw calls after joining meshes. Record the `inspect` tables before and after.
2. With `root.clone()`, the skinned meshes in every copy still reference the original skeleton, so all copies move together with the first one’s bones (or not at all). `SkeletonUtils.clone` gives each copy its own skeleton.
3. Set ` assets.onProgress((f) => bar.style.width =  `${f \* 100}%`)` and `assets.manager.onLoad = () => overlay.classList.add('fade-out')`, with a CSS opacity transition on `.fade-out`.
4. `root.traverse((o) => { if (o.userData.hardpoint) hardpoints.set(o.userData.hardpoint, o); })`. Blender exports custom properties as glTF extras, which `GLTFLoader` places in `userData`.

### Chapter 7

1. With interpolation, movement still looks smooth at a 20 Hz step, though controls feel slightly laggy. Without it, motion visibly stutters in 20 Hz jumps. This is why interpolation is worth its small cost.
2. Tested. Run 1,440 frames of 1000/144 ms and count steps: the result is 600, give or take one, because adding 1,440 floating-point frame times lands a hair under 10 seconds so the 600th step can fall into the next frame. One more frame always completes it. Write the test to allow that one-step tolerance.
3. On fire, set `recoil = 0.15`. In render, `recoil += (0 - recoil) * (1 - Math.exp(-20 * dt))` and `arm.position.z = 0.3 - recoil`. A sharpness of 20 settles in about 150 ms.
4. Choose the clip with thresholds (below 0.3 m/s Idle, below 4 m/s Walk, otherwise Run), call `animator.play(name)` only when the choice changes, and set `action.timeScale = speed / clipSpeed` where `clipSpeed` is the speed at which the clip’s feet match the ground, measured once from the animation.

### Chapter 8

1. Add `crouch: ['ControlLeft', 'KeyC']` to the bindings and the `Action` type. For rebinding, show the action list; when the player clicks one, listen for the next `keydown`, replace that action’s codes with `[e.code]`, and save `JSON.stringify(bindings)` to `localStorage`.
2. Each fixed step: `const rx = deadzone(pad.axes[2] ?? 0); cam.yaw -= Math.sign(rx) * rx * rx * stickSensitivity * dt;` and the same for pitch with axis 3.
3. On the first `pointerdown` in the left half, store its `pointerId` and position as the stick centre. On `pointermove` for that id, the offset divided by the radius, clamped to length 1, is the move axis (negate Y, since screen Y points down). Reset on `pointerup`.
4. Tested:

```ts
/** Exercise 8.4: a spring arm that pulls in instantly but eases back out. */
export function springArmLength(current: number, wanted: number, dt: number, easeOutPerSecond = 6): number {
  if (wanted < current) return wanted; // blocked: snap in so the wall never hides the player
  return current + (wanted - current) * (1 - Math.exp(-easeOutPerSecond * dt));
}
```

In `ThirdPersonCamera`, keep the current arm length as a field, pass the raycast distance as `wanted`, and position the camera along the arm at the returned length.

### Chapter 9

1. Stack boxes with `addDynamicBox` at heights 0.5, 1.5, 2.5 and so on. With impulses on, the mech knocks the tower over; with them off, it stops against the crates as if they were walls.
2. Each step, record the platform’s movement (new position minus old). If the mech’s ground hit is the platform’s collider (check `computedCollision(i)` for a collider whose parent body is the platform, with a normal pointing up), add that movement to the mech’s desired translation before calling `computeColliderMovement`.
3. Pass the heights from Chapter 3’s exercise 1 to `addHeightfield`. With a 45 degree maximum climb angle, the mech walks up slopes up to 45 degrees and slides back on steeper ones; lower the angle for a heavier feel.
4. Create `new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ vertexColors: true }))`. Each frame while enabled: `const { vertices, colors } = world.debugRender();` then set the `position` attribute from `vertices` (3 components) and `color` from `colors` (4 components).

### Chapter 10

1. SMAA smooths edges with a slight softening; a multisampled render target (`samples: 4`) gives crisper geometric edges at a higher memory and bandwidth cost. On a pixel-ratio-2 display the difference is small.
2. `const gui = new GUI(); gui.add(post.bloom, 'strength', 0, 3); gui.add(post.bloom, 'radius', 0, 1); gui.add(post.bloom, 'threshold', 0, 2);` Personal taste, but a strength between 0.5 and 1 usually keeps glow readable without washing the screen.
3. Keep `trauma` between 0 and 1. `shake(i)` adds to it; each frame `trauma *= Math.exp(-6 * dt)`, and offset the camera by `trauma² * maxOffset` times a random unit vector. Squaring makes small hits subtle and big ones dramatic.
4. Store `spawnTime` and `velocity` attributes per particle; in the vertex shader compute `pos = origin + velocity * age + 0.5 * gravity * age * age` from a `uTime` uniform, and discard particles whose age exceeds their life. Expect the GPU version to sustain one to two orders of magnitude more particles.

### Chapter 11

1. When health drops below 25, start an interval that calls a two-oscillator beep every 0.8 s, and add a CSS class with a `@keyframes` opacity pulse to the bar; clear both on recovery or death.
2. `const music = new Audio('./music/theme.mp3'); music.loop = true; ctx.createMediaElementSource(music).connect(musicGain).connect(master);` and call `music.play()` from the Play click.
3. Give each drone a `PositionalAudio` with the hum buffer. Each second, sort drones by distance to the player, `play()` the nearest four and `stop()` the rest.
4. Read settings with `try { JSON.parse(localStorage.getItem('settings') ?? '{}') } catch { return {} }`, merge them over defaults, and write them back on every change. Apply volume with `sfx.setVolume`, sensitivity to `cam.sensitivity`, and bloom to `post.bloom.strength`.

### Chapter 12

1. Add `'wave:started': { wave: number }` to `GameEvents`, emit it at the end of `nextWave()`, and in `main.ts` show a banner element with a CSS animation that fades it out after two seconds.
2. `const parts = await (await fetch('./parts.json')).json();` before creating the game, and assign the entries into `PARTS` (or pass the table into `Game`). A new part is one JSON entry.
3. On Play again: `renderer.setAnimationLoop(null); game.dispose(); post.dispose();` create new instances, re-register event handlers, and restart the loop. If `renderer.info.memory` grows on each restart, a resource is missing from a `dispose` method.
4. Replay diverges because of `Math.random()` in drones (cooldown and strafe direction) and `performance.now()` in their hover. Pass a seeded generator and the simulated elapsed time into the drones, and the recorded inputs reproduce the run exactly, since Rapier itself is deterministic on the same build.

### Chapter 13

1. Typical wins: share one material between all mech parts of the same colour, disable `castShadow` on small parts and pickups, and merge static wall meshes.
2. In `render`: `if (adaptive.update(frameDt)) { adaptive.apply(renderer, Math.min(devicePixelRatio, 2)); resize(); }`. With CPU throttling, the scale steps down within a few seconds.
3. Add module-level scratch vectors (`const _a = new THREE.Vector3()`) and replace each `clone()` in the hot paths with `copy` or `subVectors` into a scratch vector. Profiles show fewer minor garbage collections.
4. Install `@dimforge/rapier3d` and a WebAssembly plugin for Vite, change imports, and remove the `init()` call. Expect the Rapier download to shrink from about 1.67 MB to about 1.2 MB gzipped, based on this book’s measurements of the two forms.

### Chapter 14

1. Change one value per session and record the average wave reached. Fire interval and damage of drones affect difficulty most; drop chance changes how quickly the player’s mech grows.
2. Add `'boost-thrusters': { slot: 'back', ... }` with a new `boost` stat (and the slot type), use `this.stats.boost` in place of the constant 1.6, and add a hidden emissive box at the back of the torso that `install` makes visible.
3. Keep a `health` array per crate instance and a map from each crate collider handle to its index, registered with `Combat`. On destruction, set the instance matrix to a zero scale, mark `instanceMatrix.needsUpdate`, and `world.removeCollider(collider, true)`.
4. Create an `OrthographicCamera` above the arena. After the main render, `renderer.setScissorTest(true)`, set the viewport and scissor to a corner rectangle, render the scene with the minimap camera, then turn the scissor test off. With a composer, render the minimap after `post.render`.

### Chapter 15

1. After the first upload, `butler push dist yourname/scrap-arena:html5` reports a small patch when only one file changed, because butler sends differences.
2. Insert a step `- name: Test` with `run: npm test` between “Install dependencies” and “Build”. A failing test fails the job before anything deploys.
3. Tested (the de-duplicating wrapper sends start, stop, start for the calls start, start, stop, stop, start):

```ts
/** Exercise 15.3: a portal adapter so the same build can run with or without a portal SDK. */
export interface Portal {
  loadingFinished(): void;
  gameplayStart(): void;
  gameplayStop(): void;
}

export const noPortal: Portal = {
  loadingFinished() {},
  gameplayStart() {},
  gameplayStop() {},
};

/** Wraps any portal so repeated calls are ignored (portals ask you not to send the same event twice in a row). */
export function dedupe(portal: Portal): Portal {
  let playing = false;
  return {
    loadingFinished: () => portal.loadingFinished(),
    gameplayStart: () => {
      if (!playing) portal.gameplayStart();
      playing = true;
    },
    gameplayStop: () => {
      if (playing) portal.gameplayStop();
      playing = false;
    },
  };
}
```

4. `document.addEventListener('visibilitychange', () => { if (document.hidden && game.state === 'playing') pause(); })`. Because the loop’s timer is connected to the document, it reports a zero delta while hidden and resets on return, and `maxFrame` caps anything else, so the loop does not try to catch up.

## Appendix B: Glossary

| Term | Meaning |
| --- | --- |
| Accumulator | In a fixed-timestep loop, the real time not yet consumed by fixed updates (Chapter 7) |
| Additive blending | Drawing that adds a pixel’s colour to what is behind it; used for sparks and glows |
| Albedo | A surface’s base colour without lighting; the `map` of a PBR material |
| Alpha (loop) | How far rendering is between the last two simulation steps, from 0 to 1, used to interpolate |
| Anisotropic filtering | Texture filtering that keeps surfaces sharp when seen at a grazing angle |
| `AnimationMixer` | Three.js player that runs and blends animation clips on one object tree |
| Autostep | Character controller feature that climbs small ledges and stairs automatically |
| Bloom | A post-processing effect that makes bright pixels glow |
| `BufferGeometry` | Three.js geometry stored as typed-array attributes ready for the GPU |
| Cascaded shadow maps (CSM) | Several shadow maps covering bands of distance, sharp near the camera and coarse far away |
| CCD | Continuous collision detection: physics that checks the path between steps so fast bodies do not tunnel |
| Collider | A physics shape attached to a rigid body |
| Collision groups | Bit masks that decide which colliders interact |
| Compat build | Rapier’s package that embeds its WebAssembly in JavaScript, for zero bundler setup |
| Draw call | One request from the CPU to the GPU to draw a mesh with a material; the usual limit in WebGL games |
| `EffectComposer` | Three.js’s WebGL post-processing chain manager |
| Emissive | Light a surface gives off itself, independent of scene lighting |
| Environment map | A 360-degree image used for reflections and ambient light |
| Fixed timestep | Advancing the simulation in equal steps regardless of frame rate |
| Frustum culling | Skipping objects outside the camera’s view volume |
| glTF, GLB | The Khronos standard 3D file format for the web; GLB is its single-file binary form |
| Heightfield | A grid of heights used for terrain meshes and colliders |
| HDR | High dynamic range: colour values above 1.0, kept for lighting and effects before tone mapping |
| Instancing | Drawing many copies of one mesh in one draw call, each with its own transform (`InstancedMesh`) |
| Interpolation | Blending between previous and current states to render smoothly between simulation steps |
| Kinematic body | A physics body moved by code rather than forces, which pushes dynamic bodies but is not pushed |
| KCC | Kinematic character controller: computes collision-aware movement for a character |
| KTX2, Basis Universal | A GPU-compressed texture container and codec that stay compressed in video memory |
| Linear colour | Colour values proportional to light intensity, used for lighting maths |
| Meshopt, Draco | Geometry compression methods for glTF; Meshopt also compresses animation |
| Metalness, roughness | PBR parameters: whether a surface is metal, and how blurry its reflections are |
| Mipmaps | Pre-filtered smaller copies of a texture used for distant surfaces |
| NDC | Normalised device coordinates: screen positions from -1 to 1 used for picking |
| Normal map | A texture storing surface directions to fake fine detail in lighting |
| ORM texture | One texture packing occlusion, roughness and metalness into the R, G and B channels |
| `OutputPass` | Final post-processing pass that applies tone mapping and sRGB conversion |
| PBR | Physically based rendering: lighting that models how real materials reflect light |
| PCF | Percentage-closer filtering, which softens shadow-map edges |
| Pixel ratio | Rendered pixels per CSS pixel; capped at 2 for performance |
| PMREM | Pre-filtered mipmapped radiance environment map, so rough surfaces sample blurred reflections |
| Pointer lock | Browser feature that hides the cursor and reports raw mouse movement |
| Pool | A fixed set of reusable objects, such as projectiles, to avoid allocation during play |
| Raycast | Testing a line from a point in a direction against geometry or colliders |
| Render target | An off-screen texture the renderer can draw into |
| Rigid body | A physics object with position, velocity and mass |
| Scene graph | The tree of objects in which each child’s transform is relative to its parent |
| Sensor | A collider that reports overlaps without pushing anything |
| Shadow acne | Striped self-shadowing artefacts fixed with bias or normal bias |
| Snap to ground | Character controller feature that keeps a character on the floor when walking down slopes |
| Spring arm | A third-person camera boom that shortens when something blocks it |
| sRGB | The standard non-linear colour encoding used by screens and image files |
| `Timer` | Three.js class that turns frame timestamps into deltas; replaced `Clock` in r183 |
| Tone mapping | Compressing HDR colour into the displayable range |
| TSL | Three.js shading language: shaders built from TypeScript functions for `WebGPURenderer` |
| Tunnelling | A fast object passing through a thin obstacle between two simulation steps |
| UV coordinates | Per-vertex positions on a texture, from 0 to 1 |
| WebGL 2 | The widely supported browser graphics API three.js’s `WebGLRenderer` uses |
| WebGPU | The modern successor to WebGL, with compute shaders; used by `WebGPURenderer` |
| Winding order | The order of a triangle’s vertices, which decides which side is the front |
| Z-fighting | Flickering where two surfaces are at nearly the same depth |

## Appendix C: References

Every page below was opened and read on 20 or 21 December 2026 while this book was written; the facts cited from it are as they stood then. Package versions were read from the npm registry on 21 December 2026, and three.js behaviour was checked against the r188 source code itself.

### Specifications and platform documentation

- Khronos Group. [glTF 2.0 Specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), version 2.0.1. Units, axes, GLB container. Chapter 6.
- MDN Web Docs. [Pointer Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_Lock_API). Engagement gestures, `movementX`/`movementY`, `unadjustedMovement`, the promise-based form. Chapter 8.
- MDN Web Docs. [Gamepad API](https://developer.mozilla.org/en-US/docs/Web/API/Gamepad_API). `getGamepads`, connection events. Chapter 8.
- Chrome for Developers. [Autoplay policy in Chrome](https://developer.chrome.com/blog/autoplay). Suspended `AudioContext` until a user gesture, since Chrome 71. Chapter 11.

### Libraries and tools

- three.js. [Migration Guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide). Release-by-release breaking changes, including `Clock` to `Timer` (r183), `PostProcessing` to `RenderPipeline` (r183), `RGBELoader` to `HDRLoader` (r180) and `PCFSoftShadowMap` (deprecated r182, removed r186). Preface and Chapters 5, 7, 10.
- three.js r188 source, npm package `three@0.188.0`. Checked for `Timer`, shadow map types, the `SunLight` and `CSM` addons, the `EffectComposer` render target type, `compileAsync`, every addon file path used in this book, and deprecation notices.
- Dimforge. [Rapier: Getting started (JavaScript)](https://rapier.rs/docs/user_guides/javascript/getting_started_js). The two npm packages and initialisation. Chapter 9.
- Dimforge. [Rapier: Character controller (JavaScript)](https://rapier.rs/docs/user_guides/javascript/character_controller). Offset, slopes, autostep, snap-to-ground, impulses. Chapter 9.
- Vite. [Deploying a static site](https://vite.dev/guide/static-deploy). The `base` setting and the GitHub Pages workflow with pinned action versions. Chapter 15.
- glTF Transform command-line interface, version 4.5.1, from the output of `gltf-transform optimize --help`. Chapter 6.
- npm registry entries checked on 21 December 2026: `three` 0.188.0 (published 21 December 2026), `@types/three` 0.188.0, `@dimforge/rapier3d-compat` and `@dimforge/rapier3d` 0.21.0, `vite` 8.4.5, `create-vite` 9.4.2, `typescript` 7.1.2, `vitest` 5.1.2, `@gltf-transform/cli` 4.5.1, `postprocessing` 6.39.6, `three-mesh-bvh` 0.10.1.

### Articles

- Glenn Fiedler. [“Fix Your Timestep!”](https://gafferongames.com/post/fix_your_timestep/), Gaffer On Games, 10 June 2004. The accumulator loop and render interpolation. Chapter 7.

### Publishing platforms

- itch.io. [Uploading HTML5 games](https://itch.io/docs/creators/html5). Zip structure, file and size limits, embed options. Chapter 15.
- itch.io. [Pushing builds with butler](https://itch.io/docs/butler/pushing). Push syntax, channels, `--userversion`. Chapter 15.
- CrazyGames. [Technical requirements](https://docs.crazygames.com/requirements/technical/). Size, file count, initial download, browser, device and SDK requirements. Chapters 6, 8, 11 and 15.
- Poki for Developers. [Working with Poki](https://developers.poki.com/guide/working-with-poki). Exclusivity and revenue share. Chapter 15.
- Poki for Developers. [Requirements](https://developers.poki.com/guide/requirements-quality). Loading time, layout, SDK event timing, ads, storage and bundling rules. Chapter 15.

### Companion books in this library

- Game programming fundamentals: game loops in depth, entity patterns, collision theory, game feel.
- Game AI: steering, pathfinding, behaviour trees and utility AI for enemies like Scrap Arena’s drones.
- Unity and C#, and Godot and GDScript: the same game ideas in full engines with editors.
- Programming fundamentals with Python, and The Developer’s Toolkit (Git, the command line and developer tools), for readers new to programming or to the tools used here.

## Appendix D: How the code was tested

All 46 automated tests passed on 21 December 2026, the type checker reported no errors, and the production build succeeded. Nothing that draws pixels or plays sound was seen or heard running, because the writing environment had no browser with a GPU. This appendix lists exactly what ran, and how.

### D.1 Environment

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

### D.2 What was run

| Check | Command | Result |
| --- | --- | --- |
| Type-check every listing in strict mode | `npx tsc` | No errors |
| Production build of Scrap Arena | `npm run build` | Built: 596 kB game chunk (150 kB gzipped), 4,333 kB Rapier chunk (1,669 kB gzipped) |
| Serve the build and fetch every file | `npx vite preview` and HTTP requests | `index.html` and all three assets returned 200 |
| Upload zip structure | `zip -r` of `dist/` | `index.html` and `assets/` at the zip root; 1.8 MB |
| Automated tests | `npm test` | 46 tests in 9 files, all passed, in about one second |

### D.3 The tests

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

### D.4 Running three.js and Rapier under Node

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

### D.5 Built but not run

These listings type-checked and are part of the successful build, but render, play audio or need browser APIs, so they were not run: `ch01-cube.ts` (Chapter 1), `resizeRendererToDisplaySize` (Chapter 2), the light rig (Chapter 4), `loadPbrTextures` and `useRoomEnvironment` (Chapter 5), the `Assets` loader with Draco, KTX2 and Meshopt decoders (Chapter 6), `makeFirstPerson` (Chapter 8), `createPostFX` (Chapter 10), `Sfx`, `attachEngineHum` and `Hud` (Chapter 11), `frameReport` and the WebGPU example (Chapter 13), and `main.ts` (Chapter 14). The light-space shadow snapping in Chapter 5 was tested with a stand-in renderer object, since only the shadow map settings are read.

### D.6 Getting the code

The book has no separate download. The game’s code is printed across the chapters: Chapter 1 has the setup files, Section 12.2 shows where each source file goes, and Chapter 14 brings the game together. Copy the listings into a new folder, run `npm install`, then `npm run dev` to play. The test files are not printed, but the table in Section D.3 lists what each one checks, and Chapter 12 shows how to write tests like them with Vitest.
