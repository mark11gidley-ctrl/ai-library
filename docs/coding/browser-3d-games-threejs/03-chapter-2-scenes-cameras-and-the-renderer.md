# Chapter 2: Scenes, cameras and the renderer


A three.js scene is a tree of objects, and each object’s position is relative to its parent. Get this one idea right and a mech’s cannon follows its arm, which follows its torso, which follows its hips, without you writing a line of trigonometry.

## 2.1 Object3D: the base of everything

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

## 2.2 The scene graph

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

## 2.3 Cameras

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

## 2.4 The renderer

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

## 2.5 Sizing the canvas properly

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

## 2.6 One frame, step by step

When you call `renderer.render(scene, camera)`, three.js:

1. Updates every world matrix that has changed (`scene.updateMatrixWorld()`).
2. Builds the camera’s view frustum and skips objects whose bounding sphere lies outside it (frustum culling).
3. Sorts the visible objects: opaque ones front to back, so hidden pixels can be rejected early, then transparent ones back to front, so blending looks right.
4. Compiles any shader programs it has not seen before. This can stall a frame the first time a material appears. Chapter 13 shows how to warm shaders up during loading.
5. Issues one draw call per mesh and material pair, setting uniforms such as matrices and light data.

That last point is the root of most three.js performance work: the number of draw calls, not the number of triangles, is usually what limits a browser game. Chapter 3 introduces instancing and merging to cut it.

## Exercises

1. Build a three-level hierarchy: a planet that spins, a moon that orbits the planet, and a satellite that orbits the moon. Use only `rotation.y` on three groups.
2. Using the turret, write a function `aimAt(target: Vector3)` that sets the base’s yaw and the yoke’s pitch so the barrel points at the target. Hint: use `Math.atan2`, and remember the base may itself be moved.
3. Swap the perspective camera in Chapter 1 for an `OrthographicCamera` that shows a 6 metre tall slice of the world and keeps that height when the window is resized.
4. Explain in one sentence each why `group.add` and `group.attach` give different results when a mech picks up a part lying on the ground.
