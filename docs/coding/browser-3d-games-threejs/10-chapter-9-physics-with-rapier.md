# Chapter 9: Physics with Rapier


Three.js draws things; it does not know that a crate should fall or a wall should stop a mech. For that you add a physics engine. This book uses Rapier, an open-source engine written in Rust and compiled to WebAssembly, which is fast, deterministic, actively maintained and has a built-in character controller. This chapter covers rigid bodies, colliders, keeping three.js in step with physics, a kinematic character controller for a heavy mech, raycasts, sensors, collision groups and events.

## 9.1 Choosing an engine

| Engine | Language | Strengths | Trade-offs |
| --- | --- | --- | --- |
| Rapier (`@dimforge/rapier3d`) | Rust compiled to WebAssembly | Fast, deterministic, character controller, joints, CCD, good TypeScript types | WebAssembly download of a few MB; API uses handles you must free |
| Jolt (`jolt-physics`) | C++ compiled to WebAssembly | Used in commercial games; very fast, strong vehicle support | Lower-level JavaScript bindings, manual memory management |
| cannon-es | Pure JavaScript | Tiny, easy to read and debug | Slower with many bodies; less maintained |
| ammo.js | C++ Bullet compiled to WebAssembly | Mature feature set | Old-style bindings, awkward to use |

The game programming fundamentals book in this series explains how collision detection and integration work inside any engine. Here we use one.

Rapier ships two npm packages. `@dimforge/rapier3d` loads its `.wasm` file separately and needs a bundler plugin for WebAssembly. `@dimforge/rapier3d-compat` embeds the WebAssembly as base64 text inside the JavaScript, so it works with any bundler and no configuration, at the cost of a larger download. This book uses the compat package for simplicity; Chapter 13 measures the difference and shows when to switch.

## 9.2 Initialising Rapier and owning the world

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

## 9.3 Bodies and colliders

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

## 9.4 Two lessons the tests taught

Writing this chapter’s tests exposed two behaviours that tutorials rarely mention. Both cost hours when you meet them in a game.

**New colliders are invisible to queries until the next step.** Rapier updates its spatial structures for raycasts and the character controller during `world.step()`. If you build a level and immediately move a character or cast a ray, the new colliders are not there yet. The raycast test steps once before casting, and Scrap Arena’s `Game` constructor calls `physics.step()` once after building the arena so the character sees the floor on the very first frame.

**A character controller cannot escape a collider it starts inside.** The first version of the mech spawned with its capsule exactly touching the floor. Because the controller keeps a small gap (its “offset”, 0.02 m here) and treats anything closer as already penetrating, the mech did not stand on the floor: it sank a little further with almost every step. A minimal Rapier test reproduced it: a capsule created 0.1 m above the floor stood perfectly still, while the same capsule created touching the floor sank 27 centimetres in 40 steps. The fix is to spawn characters slightly above the ground and let gravity settle them.

## 9.5 A kinematic character controller for a mech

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

## 9.6 Raycasts

Raycasts answer “what is in this direction?” They are used for hitscan weapons, line of sight, the camera’s spring arm, ground checks and placing objects. The wrapper’s `raycast` method returns the hit point, collider and distance, and can exclude one collider, typically the shooter’s own. Rapier calls the distance `timeOfImpact`: with a unit-length direction it is the distance in metres. Always normalise ray directions, or the distances come back scaled. The raycast test cast from the origin toward a wall whose face was 4.5 m away and got exactly 4.5, then excluded the wall and got no hit.

## 9.7 Terrain, sensors, groups and events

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

## 9.8 Fast objects and debugging

A bullet moving at 300 m/s travels 5 metres per step, so it can start a step in front of a wall and end it behind, never overlapping it: this is called tunnelling. There are two fixes. For physics bodies, enable continuous collision detection with `RigidBodyDesc.dynamic().setCcdEnabled(true)`. For game projectiles, do as Scrap Arena does in Chapter 14: raycast along the segment the projectile is about to travel each step, which can never miss.

When something behaves oddly, look at the colliders, not the meshes. `world.debugRender()` returns line vertices and colours for every collider; copy them into a `THREE.LineSegments` each frame behind a debug key. Mismatches between what you see and what the physics engine sees (a box twice the expected size, a capsule floating above the model) jump out immediately.

## Exercises

1. Add five dynamic crates to an arena with `addDynamicBox`, stacked in a tower. Enable `setApplyImpulsesToDynamicBodies(true)` on the mech’s controller and walk into the tower.
2. Build a moving platform with a `kinematicPositionBased` body that travels back and forth. Make the mech ride it by adding the platform’s movement since the last step to the mech’s desired movement when the mech is standing on it.
3. Use the heightfield from this chapter and the terrain mesh from Chapter 3 together, and make the mech walk over hills. Set a maximum climb angle and find the steepest slope it can manage.
4. Write a debug renderer: a `LineSegments` whose geometry is refilled from `world.debugRender()` each frame while the F3 key is toggled on.
