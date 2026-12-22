# Chapter 8: Input and controls


Browser input arrives as events, but a game wants to ask questions at a moment of its choosing: is the fire button held, was jump pressed since the last step, how far did the mouse move? This chapter builds an input layer that turns events into polled state, then uses it for first-person and third-person controls, with mouse, keyboard, gamepad and touch.

## 8.1 Events versus polling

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

## 8.2 The mouse and pointer lock

For aiming, the cursor must disappear and mouse movement must be unlimited by the screen edges. The [Pointer Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_Lock_API) does both. After `canvas.requestPointerLock()`, `mousemove` events keep arriving with `movementX` and `movementY` deltas even though the cursor is hidden.

- A request must come from a user gesture such as a click. Browsers reject it otherwise.
- The player can always leave with Escape. Listen for `pointerlockchange` and pause the game when `document.pointerLockElement` becomes `null`, as Scrap Arena does. You cannot prevent this, and should not try.
- After leaving, browsers can refuse to lock again for a short time, and always need a new user gesture. Use a “click to resume” overlay rather than locking automatically.
- In current Chromium, `requestPointerLock({ unadjustedMovement: true })` asks for raw mouse input without the operating system’s pointer acceleration, which most shooter players prefer. Fall back to a plain call if it is rejected.

Mouse sensitivity should be a setting. The book’s camera uses 0.0025 radians per pixel, a middle value. Offer an option to invert vertical look, which a sizeable minority of players expect.

## 8.3 Gamepads

The [Gamepad API](https://developer.mozilla.org/en-US/docs/Web/API/Gamepad_API) is polled, not event-driven: each frame, call `navigator.getGamepads()` and read the axes and buttons. Two events tell you when a pad is connected or removed:

```ts
window.addEventListener('gamepadconnected', (e) => (input.gamepadIndex = e.gamepad.index));
window.addEventListener('gamepaddisconnected', () => (input.gamepadIndex = null));
```

Browsers expose a pad only after the player presses a button on it, as a privacy measure, so tell players to press a button if a pad seems missing. When `gamepad.mapping === 'standard'`, the layout is fixed: axes 0 and 1 are the left stick, 2 and 3 the right stick, button 0 the bottom face button (A on Xbox, Cross on PlayStation), and buttons 6 and 7 the triggers, which report an analogue `value` from 0 to 1.

Sticks never rest exactly at zero, so apply a dead zone. The `deadzone` function rescales after removing the dead region, so output still reaches 1 at full tilt and starts from 0 just outside the zone, rather than jumping. A test confirmed that an input of 0.1 gives 0, 1 gives 1, and -0.575 maps to exactly -0.5 with the default zone of 0.15. Use the right stick for look by adding `deadzone(axes[2]) * speed * dt` to the camera yaw each fixed step.

## 8.4 Touch

Touch screens need on-screen controls. Use Pointer Events (`pointerdown`, `pointermove`, `pointerup`), which unify mouse, pen and touch, and set `touch-action: none` on the canvas (Chapter 1) so the browser does not scroll. A virtual joystick is a circle where the first touch lands: the vector from its centre to the current finger position, divided by the radius and clamped to length 1, is your `moveAxis`. A second touch on the right half of the screen drives the camera with its movement deltas. Track touches by `pointerId` so two thumbs do not interfere.

Portals care about this: CrazyGames asks that mobile games support touch and not rely on touch detection to decide when to show mobile controls, using the platform’s device information instead.

## 8.5 First-person controls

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

## 8.6 A third-person spring-arm camera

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

## 8.7 Picking: what is under the cursor?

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

## Exercises

1. Add a `crouch` action bound to `ControlLeft` and `KeyC`, and a settings screen that lets the player rebind any action by pressing a key. Save bindings to `localStorage`.
2. Implement right-stick camera look in Scrap Arena, with a separate sensitivity setting and a response curve (`Math.sign(v) * v * v`) for finer aim near the centre.
3. Build a virtual joystick for touch screens that appears where the left thumb first touches and returns `moveAxis` values.
4. Change the spring arm so it pulls in instantly when blocked but eases back out over half a second. Write a test that checks both behaviours.
