# Appendix A: Solutions to exercises


Solutions with code were type-checked and, where marked tested, run as automated tests in the book’s project. Exercises that ask you to measure on your own machine give the method and what to expect rather than a number.

## Chapter 1

1. `new THREE.TorusKnotGeometry(0.6, 0.2, 128, 16)`; set `scene.background = new THREE.Color(0x1b3a4b)`. One turn every four seconds is 2π / 4 radians per second, so `cube.rotation.y += (Math.PI / 2) * dt` and remove the X rotation.
2. With the camera at (4, 3, 4) looking at the origin, the blue Z axis points toward the bottom-left of the screen, and the red X axis toward the bottom-right.
3. `function frame(t: number) { timer.update(t); /* update and render */ requestAnimationFrame(frame); } requestAnimationFrame(frame);`. `renderer.setAnimationLoop(null)` stops the loop entirely; a pause menu can use it to stop rendering and save battery, restarting the loop on resume (connect the timer to the document so the paused time is not counted as one big delta).
4. Pixels scale with the square of the ratio: 3² / 2² = 9 / 4, so 2.25 times as many pixels without the cap.

## Chapter 2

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

## Chapter 3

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

## Chapter 4

1. Highlights from a small light source become hard to see somewhere around roughness 0.6 to 0.7, as the reflection spreads out; with an environment map, reflections stay visible longer. Metal spheres at metalness 1 look nearly black with no environment, which is the lesson of Chapter 5.
2. In `render`: `cockpitMat.emissiveIntensity = 1 + Math.sin(elapsed * Math.PI * 2) * 0.8`.
3. On fire: `flash.position.copy(muzzleWorld); flash.intensity = 30; flashTimer = 0.05;` and in render, when the timer runs out, set intensity back to 0. `renderer.info.programs.length` stays constant because the light already existed.
4. Metal needs something to reflect: give it lower roughness so the headlight spots appear as sharp highlights, and add a dim environment map so its surfaces are not black outside the light cones.

## Chapter 5

1. Without `colorSpace = SRGBColorSpace`, the colour map is treated as linear and then converted for output again, so mid-tones brighten and the texture looks washed out and low in contrast.
2. 4096 × 4096 × 4 bytes = 64 MiB, plus a third for mipmaps, about 85 MiB. A 1.5 GiB budget for the entire game would hold 18 such textures before geometry, render targets and the browser’s own use. In practice, aim for far fewer.
3. Add `scene.add(new THREE.CameraHelper(sun.shadow.camera))`, shrink `left`, `right`, `top` and `bottom` until shadows clip at the edge of the view, then step back up by a few metres. Remember `sun.shadow.camera.updateProjectionMatrix()` after each change.
4. Draw a radial gradient on a canvas (`createRadialGradient` from opaque black to transparent), wrap it in a `CanvasTexture`, and use it on a `PlaneGeometry` with `transparent: true` and `depthWrite: false`, rotated flat. Each frame place it at the drone’s x and z, at y = 0.01, with scale `1 / (1 + droneHeight * 0.3)`.

## Chapter 6

1. Expect large reductions for most marketplace models, often a factor of 5 to 10 in file size and fewer draw calls after joining meshes. Record the `inspect` tables before and after.
2. With `root.clone()`, the skinned meshes in every copy still reference the original skeleton, so all copies move together with the first one’s bones (or not at all). `SkeletonUtils.clone` gives each copy its own skeleton.
3. Set ` assets.onProgress((f) => bar.style.width =  `$\{f \* 100\}%`)` and `assets.manager.onLoad = () => overlay.classList.add('fade-out')`, with a CSS opacity transition on `.fade-out`.
4. `root.traverse((o) => { if (o.userData.hardpoint) hardpoints.set(o.userData.hardpoint, o); })`. Blender exports custom properties as glTF extras, which `GLTFLoader` places in `userData`.

## Chapter 7

1. With interpolation, movement still looks smooth at a 20 Hz step, though controls feel slightly laggy. Without it, motion visibly stutters in 20 Hz jumps. This is why interpolation is worth its small cost.
2. Tested. Run 1,440 frames of 1000/144 ms and count steps: the result is 600, give or take one, because adding 1,440 floating-point frame times lands a hair under 10 seconds so the 600th step can fall into the next frame. One more frame always completes it. Write the test to allow that one-step tolerance.
3. On fire, set `recoil = 0.15`. In render, `recoil += (0 - recoil) * (1 - Math.exp(-20 * dt))` and `arm.position.z = 0.3 - recoil`. A sharpness of 20 settles in about 150 ms.
4. Choose the clip with thresholds (below 0.3 m/s Idle, below 4 m/s Walk, otherwise Run), call `animator.play(name)` only when the choice changes, and set `action.timeScale = speed / clipSpeed` where `clipSpeed` is the speed at which the clip’s feet match the ground, measured once from the animation.

## Chapter 8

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

## Chapter 9

1. Stack boxes with `addDynamicBox` at heights 0.5, 1.5, 2.5 and so on. With impulses on, the mech knocks the tower over; with them off, it stops against the crates as if they were walls.
2. Each step, record the platform’s movement (new position minus old). If the mech’s ground hit is the platform’s collider (check `computedCollision(i)` for a collider whose parent body is the platform, with a normal pointing up), add that movement to the mech’s desired translation before calling `computeColliderMovement`.
3. Pass the heights from Chapter 3’s exercise 1 to `addHeightfield`. With a 45 degree maximum climb angle, the mech walks up slopes up to 45 degrees and slides back on steeper ones; lower the angle for a heavier feel.
4. Create `new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ vertexColors: true }))`. Each frame while enabled: `const { vertices, colors } = world.debugRender();` then set the `position` attribute from `vertices` (3 components) and `color` from `colors` (4 components).

## Chapter 10

1. SMAA smooths edges with a slight softening; a multisampled render target (`samples: 4`) gives crisper geometric edges at a higher memory and bandwidth cost. On a pixel-ratio-2 display the difference is small.
2. `const gui = new GUI(); gui.add(post.bloom, 'strength', 0, 3); gui.add(post.bloom, 'radius', 0, 1); gui.add(post.bloom, 'threshold', 0, 2);` Personal taste, but a strength between 0.5 and 1 usually keeps glow readable without washing the screen.
3. Keep `trauma` between 0 and 1. `shake(i)` adds to it; each frame `trauma *= Math.exp(-6 * dt)`, and offset the camera by `trauma² * maxOffset` times a random unit vector. Squaring makes small hits subtle and big ones dramatic.
4. Store `spawnTime` and `velocity` attributes per particle; in the vertex shader compute `pos = origin + velocity * age + 0.5 * gravity * age * age` from a `uTime` uniform, and discard particles whose age exceeds their life. Expect the GPU version to sustain one to two orders of magnitude more particles.

## Chapter 11

1. When health drops below 25, start an interval that calls a two-oscillator beep every 0.8 s, and add a CSS class with a `@keyframes` opacity pulse to the bar; clear both on recovery or death.
2. `const music = new Audio('./music/theme.mp3'); music.loop = true; ctx.createMediaElementSource(music).connect(musicGain).connect(master);` and call `music.play()` from the Play click.
3. Give each drone a `PositionalAudio` with the hum buffer. Each second, sort drones by distance to the player, `play()` the nearest four and `stop()` the rest.
4. Read settings with `try { JSON.parse(localStorage.getItem('settings') ?? '{}') } catch { return {} }`, merge them over defaults, and write them back on every change. Apply volume with `sfx.setVolume`, sensitivity to `cam.sensitivity`, and bloom to `post.bloom.strength`.

## Chapter 12

1. Add `'wave:started': { wave: number }` to `GameEvents`, emit it at the end of `nextWave()`, and in `main.ts` show a banner element with a CSS animation that fades it out after two seconds.
2. `const parts = await (await fetch('./parts.json')).json();` before creating the game, and assign the entries into `PARTS` (or pass the table into `Game`). A new part is one JSON entry.
3. On Play again: `renderer.setAnimationLoop(null); game.dispose(); post.dispose();` create new instances, re-register event handlers, and restart the loop. If `renderer.info.memory` grows on each restart, a resource is missing from a `dispose` method.
4. Replay diverges because of `Math.random()` in drones (cooldown and strafe direction) and `performance.now()` in their hover. Pass a seeded generator and the simulated elapsed time into the drones, and the recorded inputs reproduce the run exactly, since Rapier itself is deterministic on the same build.

## Chapter 13

1. Typical wins: share one material between all mech parts of the same colour, disable `castShadow` on small parts and pickups, and merge static wall meshes.
2. In `render`: `if (adaptive.update(frameDt)) { adaptive.apply(renderer, Math.min(devicePixelRatio, 2)); resize(); }`. With CPU throttling, the scale steps down within a few seconds.
3. Add module-level scratch vectors (`const _a = new THREE.Vector3()`) and replace each `clone()` in the hot paths with `copy` or `subVectors` into a scratch vector. Profiles show fewer minor garbage collections.
4. Install `@dimforge/rapier3d` and a WebAssembly plugin for Vite, change imports, and remove the `init()` call. Expect the Rapier download to shrink from about 1.67 MB to about 1.2 MB gzipped, based on this book’s measurements of the two forms.

## Chapter 14

1. Change one value per session and record the average wave reached. Fire interval and damage of drones affect difficulty most; drop chance changes how quickly the player’s mech grows.
2. Add `'boost-thrusters': { slot: 'back', ... }` with a new `boost` stat (and the slot type), use `this.stats.boost` in place of the constant 1.6, and add a hidden emissive box at the back of the torso that `install` makes visible.
3. Keep a `health` array per crate instance and a map from each crate collider handle to its index, registered with `Combat`. On destruction, set the instance matrix to a zero scale, mark `instanceMatrix.needsUpdate`, and `world.removeCollider(collider, true)`.
4. Create an `OrthographicCamera` above the arena. After the main render, `renderer.setScissorTest(true)`, set the viewport and scissor to a corner rectangle, render the scene with the minimap camera, then turn the scissor test off. With a composer, render the minimap after `post.render`.

## Chapter 15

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
