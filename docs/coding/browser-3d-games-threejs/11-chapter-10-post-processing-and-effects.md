# Chapter 10: Post-processing and effects


Post-processing treats the rendered frame as an image and runs it through full-screen passes: glow, colour grading, anti-aliasing. Particles and other effects add sparks, smoke and impacts on top. Together they make a game feel alive, and both can quietly eat the frame budget, so this chapter measures as it goes.

## 10.1 How the effect chain works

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

## 10.2 Bloom as a game design tool

With a threshold of 1.0, nothing glows unless you ask it to. In a lit scene, ordinary surfaces rarely exceed 1.0 after lighting; emissive materials with an intensity above 1, and colours set above 1 deliberately, do. Scrap Arena uses this as a visual language:

- Player bullets use `new THREE.Color(4, 2.5, 0.8)` on an unlit `MeshBasicMaterial`, four times brighter than white in the red channel, so they glow orange.
- Enemy bullets glow magenta, so threats read instantly against the arena.
- Drones have a dim emissive red, and pickups pulse with their part’s colour.

The player learns that glowing things matter. If everything glows, nothing stands out, so keep bloom for gameplay-relevant objects.

## 10.3 Anti-aliasing with a composer

Rendering into a composer’s render target bypasses the canvas’s own multisampling, so `antialias: true` on the renderer no longer smooths edges once post-processing is on. Scrap Arena sets it to `false` to avoid paying for unused samples. Three ways to get smooth edges back:

| Method | How | Cost | Quality |
| --- | --- | --- | --- |
| Multisampled render target | Pass `new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 })` as the composer’s second constructor argument | Moderate memory and bandwidth | Best geometric edges |
| SMAA | Add `SMAAPass` from `three/addons/postprocessing/SMAAPass.js` after the output pass | One pass | Good, slightly soft |
| FXAA | Add `FXAAPass` after the output pass | Cheapest pass | Blurs fine detail and text |

On a high-density display (device pixel ratio 2) aliasing is far less visible and you may skip anti-aliasing entirely, which is the best performance trade of all.

## 10.4 What post-processing costs

Every full-screen pass touches every pixel at least once. At 1920 by 1080 with a pixel ratio of 2, that is over 8 million pixels per pass, per frame. Bloom alone runs a downsample and blur chain of around ten small passes. On a desktop GPU this is fine. On a phone or a low-end laptop with integrated graphics, three or four effects can halve the frame rate.

Practical rules:

- Give players a graphics setting that turns post-processing off, and fall back to `renderer.render` when it is off.
- Render bloom at reduced resolution: the blur hides it.
- Merge effects. The pmndrs `postprocessing` library (version 6.39.6 on npm in December 2026) combines several effects into a single pass, which can be much faster than one `EffectComposer` pass each.
- With `WebGPURenderer`, post-processing is built from TSL nodes in a `RenderPipeline` (named `PostProcessing` before r183), and the node system can fuse effects together.

## 10.5 A particle system on one draw call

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

## 10.6 Small effects with big impact

Game feel comes from many small, cheap effects layered together. Each of these is a few lines:

- **Hit sparks.** Scrap Arena calls `particles.burst(point, 12, 4)` wherever a projectile hits, and a bigger burst of 60 when a drone is destroyed.
- **Screen shake.** Offset the camera by a small random vector that decays over 0.2 seconds after a big hit or explosion. Apply it after the spring arm so it never pushes the camera into walls, and let players turn it off: it causes discomfort for some.
- **Muzzle flash.** A brief point light (Chapter 4) plus a bright billboard quad at the muzzle for one or two frames.
- **Hit flash.** Set an enemy’s `emissive` to white for 60 milliseconds when it takes damage. If enemies share a material, clone it once per enemy at spawn, or use a per-instance colour.
- **Decals.** Scorch marks and bullet holes on walls use `DecalGeometry` from `three/addons/geometries/DecalGeometry.js`, which projects a texture onto the surface it hits. Keep a capped pool and remove the oldest.
- **Trails.** A ribbon behind a projectile or a mech’s boost thruster is a strip of quads whose vertices follow the last N positions, drawn with additive blending.

## Exercises

1. Add an `SMAAPass` after the output pass and compare edges with and without it. Then switch to a multisampled render target instead and compare again.
2. Expose bloom strength, radius and threshold through lil-gui and find values you prefer for Scrap Arena.
3. Implement screen shake as a function `shake(intensity)` that the explosion event calls, with an amplitude that decays exponentially.
4. Rewrite the particle system so positions are computed in the vertex shader from a spawn time and velocity attribute. Measure how many particles each version sustains at 60 frames per second.
