# Chapter 7: The game loop and animation


A game loop that updates the simulation in fixed steps and renders as often as the display allows is the foundation everything else rests on. This chapter builds that loop, then covers the three kinds of animation a game uses: procedural motion written in code, keyframed clips from glTF files played through an `AnimationMixer`, and simple tweens.

## 7.1 Why a variable timestep is not enough

Chapter 1 scaled motion by the frame delta, which keeps speeds consistent. For physics and game rules that is not enough. Physics engines integrate forces in small steps, and a larger step gives a different answer, not just a bigger one. A jump that reaches 0.9 metres at 60 frames per second may reach a slightly different height at 30 and pass through a thin platform at 15. Collision checks miss more with big steps. And replays, networking and automated tests need the simulation to give the same result every time.

The classic solution comes from Glenn Fiedler’s article [“Fix Your Timestep!”](https://gafferongames.com/post/fix_your_timestep/) (2004). The renderer produces time and the simulation consumes it in fixed slices:

1. Measure real time since the last frame and add it to an accumulator.
2. While the accumulator holds at least one step (say 1/60 of a second), run one fixed update and subtract the step.
3. Render, telling the renderer how far between the last two steps we are (`alpha = accumulator / step`), so it can interpolate positions and motion looks smooth even when the display and the simulation run at different rates.

## 7.2 The loop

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

## 7.3 Interpolating between steps

With a fixed step of 60 Hz and a 144 Hz display, most rendered frames fall between two simulation states. Drawing the latest state makes motion stutter, because objects move in a 60 Hz pattern on a 144 Hz screen. The fix is to keep the previous state and blend:

```ts
// In fixedUpdate, before moving:
this.prevPosition.copy(this.position);
// ...simulate, updating this.position...

// In render:
this.root.position.lerpVectors(this.prevPosition, this.position, alpha);
```

The physics wrapper in Chapter 9 does the same for every rigid body, using `slerp` for rotations because quaternions must be interpolated on a sphere. The cost is one step of visual latency, about 17 milliseconds, which players do not notice. Snapping an object to a new place, such as a respawn, should set both previous and current positions so it does not visibly slide across the map.

## 7.4 Procedural animation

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

## 7.5 Keyframed animation with AnimationMixer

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

## 7.6 Tweens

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

## Exercises

1. Add a debug key that sets the loop’s step to 1/20 of a second. With interpolation on, does movement still look smooth? Now render without interpolation (alpha fixed at 1) and compare.
2. Write a test for `FixedLoop` showing that with a 144 Hz frame rate (6.94 ms frames) the fixed update runs exactly 60 times per simulated second.
3. Give Scrap Arena’s mech a recoil: when it fires, push the arm back along its local Z by 0.15 m and spring it forward over 150 ms using exponential smoothing.
4. Load a character with Idle, Walk and Run clips. Choose the clip from the character’s speed with thresholds, cross-fade between them, and set `timeScale` so footsteps match the ground.
