# Chapter 3: Geometry and meshes


A mesh is a geometry (the shape) plus a material (how its surface responds to light). This chapter covers the shape half: the built-in primitives, how geometry is stored in GPU buffers, how to build your own, and the two techniques that keep a scene full of objects fast, merging and instancing.

## 3.1 Built-in geometry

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

## 3.2 How geometry is stored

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

## 3.3 Building your own: a heightfield terrain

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

## 3.4 Cutting draw calls: merging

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

## 3.5 Cutting draw calls: instancing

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

## 3.6 Groups and multiple materials

A geometry can be split into **groups**, each drawn with a different material from an array: `new THREE.Mesh(geometry, [materialA, materialB])`. `BoxGeometry` creates six groups, one per face, so passing six materials gives a die. Each group is a separate draw call, so this is a convenience, not an optimisation.

## 3.7 Freeing geometry

Geometry lives in GPU memory until you call `geometry.dispose()`. Removing a mesh from the scene does *not* free it. A game that builds and removes levels without disposing will slowly run out of GPU memory, especially on phones. Chapter 13 gives a helper that disposes a whole object tree safely, including shared resources.

## Exercises

1. Modify `makeTerrain` so it also returns the raw `Float32Array` of heights in row order, ready to pass to a physics heightfield.
2. Write `heightAt(x, z)` for the terrain that bilinearly interpolates between the four nearest grid heights, so a character or a camera can stand on it without a raycast.
3. Build a picket fence of 50 posts as an `InstancedMesh`. Then make one post fall over when clicked, using the `instanceId` from a raycast.
4. Measure: create 2,000 separate meshes, then the same 2,000 as one `InstancedMesh`. Compare `renderer.info.render.calls` and the frame time in each case.
