# Chapter 1: Setting up a modern project


A modern three.js game is an ordinary web project: TypeScript source files, a development server that reloads the page as you save, and a bundler that turns your source into a few small files for players to download. Vite does both jobs, and this chapter gets a spinning, lit cube on screen with it.

## 1.1 What you need

| Tool | Why | How to get it |
| --- | --- | --- |
| Node.js 22 or 24 LTS | Runs Vite, TypeScript and the test runner on your machine | nodejs.org, or a version manager such as nvm or fnm |
| A code editor with TypeScript support | Autocompletion and errors as you type | VS Code works well out of the box |
| A current desktop browser | Chrome, Edge, Firefox or Safari, with developer tools | Test in at least two |
| A GPU driver that is not ancient | WebGL 2 runs on almost everything made since about 2015 | Update drivers if the browser reports WebGL as unavailable |

Node is only for your tools. The game itself runs in the player’s browser and never needs Node.

## 1.2 Creating the project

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

## 1.3 Project layout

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

## 1.4 Configuring Vite and TypeScript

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

## 1.5 The three objects every scene needs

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

## 1.6 The coordinate system

Three.js uses a right-handed coordinate system: +X points right, +Y points up, and +Z points out of the screen toward you. A camera looks down its own -Z axis. glTF models and the Rapier physics engine use the same convention, with one unit meaning one metre.

Rotations are in radians. `Math.PI` is a half turn, `Math.PI / 2` a quarter. Positive rotation follows the right-hand rule: point your right thumb along the axis, and your fingers curl in the positive direction. So a positive rotation around Y turns an object anticlockwise when you look down from above.

Add `scene.add(new THREE.AxesHelper(2))` while you work. It draws red, green and blue lines along X, Y and Z, and it settles most “which way is forward?” arguments immediately.

## 1.7 Without a build step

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

## 1.8 Tools to keep open

- **Browser developer tools.** The console shows three.js warnings, which are usually precise. Read them: “PCFSoftShadowMap has been removed” tells you exactly what to change.
- **lil-gui**, shipped with three.js as `three/addons/libs/lil-gui.module.min.js`, gives you sliders for tweaking light intensity, speed or field of view while the game runs.
- **stats.js**, shipped as `three/addons/libs/stats.module.js`, draws a small frame-rate graph.
- **Spector.js**, a browser extension, captures one WebGL frame and lists every draw call. Chapter 13 uses it.

## Exercises

1. Change the cube to a `THREE.TorusKnotGeometry(0.6, 0.2, 128, 16)` and the background to a colour of your choice. Then make it rotate exactly once every four seconds around Y.
2. Add an `AxesHelper` and move the camera to `(4, 3, 4)`. Which colour of axis points toward the bottom-left of the screen?
3. Replace `setAnimationLoop` with a hand-written `requestAnimationFrame` loop that still passes the timestamp to the timer. What does `setAnimationLoop(null)` do, and why is it useful for a pause menu?
4. Open the developer tools, set the device pixel ratio to 3 in device emulation, and remove the `Math.min` cap. How many times more pixels are drawn than with the cap?
