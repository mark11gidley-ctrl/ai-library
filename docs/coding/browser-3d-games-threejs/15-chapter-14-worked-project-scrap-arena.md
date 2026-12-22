# Chapter 14: Worked project: Scrap Arena


This chapter assembles everything into one complete, small game. Scrap Arena is a third-person arena shooter: you pilot a mech built from boxes, drones attack in waves that grow each round, destroyed drones drop salvage, and each part you collect bolts onto your mech and changes how it plays. The game type-checks, builds, and its simulation passes the tests described throughout the book. It has not been watched running in a browser (see the preface), so treat your first `npm run dev` as the final test.

## 14.1 The design in one page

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

## 14.2 Project files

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

## 14.3 The arena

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

## 14.4 The mech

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

## 14.5 Drones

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

## 14.6 Combat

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

## 14.7 Salvage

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

## 14.8 The Game class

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

## 14.9 main.ts: connecting the browser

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

## 14.10 Running it, and where to take it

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

## Exercises

1. Balance pass: play five rounds and record the wave reached. Change one number at a time (drone fire rate, damage, drop chance) until an average player reaches wave 5 or 6.
2. Add a fourth part, `boost-thrusters`, that increases boost speed, and give it a new visual: a small emissive box on the mech’s back that appears when installed.
3. Add destructible crates: give each crate instance health, register its collider with `Combat`, and when destroyed, hide the instance by scaling its matrix to zero and remove its collider.
4. Add a minimap: a second orthographic camera looking down at the arena, rendered into a small viewport in the corner with `renderer.setViewport` and `setScissor`.
