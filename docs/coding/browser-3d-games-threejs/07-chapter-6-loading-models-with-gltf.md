# Chapter 6: Loading models with glTF


glTF is the file format for 3D on the web, and the only one you should plan your asset pipeline around. It stores meshes, PBR materials, textures, skeletons, animations and the node hierarchy in a form the GPU can use almost directly, and three.js’s `GLTFLoader` is its most complete implementation.

## 6.1 Why glTF

The Khronos Group, which also maintains WebGL and Vulkan, publishes glTF as an open standard. The [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) fixes the conventions this book already uses: distances in metres, +Y up, and the front of an asset facing +Z. It comes in two forms:

| Form | Files | When to use |
| --- | --- | --- |
| `.gltf` | A JSON file plus separate `.bin` buffers and image files | Debugging, hand-editing, sharing textures between models |
| `.glb` | One binary file containing the JSON, buffers and usually the images | Shipping: one request, no path problems |

Older formats each have a catch for games. FBX is proprietary and its web loader is incomplete. OBJ has no animation, skeletons or PBR materials. Export glTF from your tool, or convert to it, and keep the originals as source files.

## 6.2 Getting models

- **Blender** exports glTF natively (File, Export, glTF 2.0). Apply transforms before export, use the Principled BSDF shader so materials map to PBR, and name objects you need in code, such as `Cannon_R` or `Hatch`. Names survive into three.js as `object.name`, and Blender custom properties arrive in `object.userData`.
- **Free asset libraries.** Kenney (CC0), Quaternius (CC0) and Poly Pizza publish game-ready low-poly glTF models. The Khronos [glTF sample assets](https://github.com/KhronosGroup/glTF-Sample-Assets) are the standard test models.
- **Generated or purchased models** are often far heavier than a browser game needs. Always run them through the optimisation step in 6.5.

Whatever the source, check the licence and keep a credits file. Portals and itch.io pages are expected to credit third-party assets.

## 6.3 Loading one model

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

## 6.4 A loader for a whole game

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

## 6.5 The optimisation pipeline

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

## 6.6 Loading screens and first-frame time

Players on portals leave if nothing happens for a few seconds. CrazyGames, for example, measures the download until gameplay starts and caps the initial download at 50 MB, or 20 MB to be eligible for its mobile homepage ([technical requirements](https://docs.crazygames.com/requirements/technical/), checked December 2026). Strategies that keep the first frame quick:

1. Load only what the first level needs before showing the title screen; stream the rest in the background.
2. Start every download at once with `Promise.all` instead of awaiting them one by one.
3. Show progress from the `LoadingManager`, and have something animated on screen within a second.
4. Compile shaders during loading by calling `renderer.compileAsync(scene, camera)` after the models are added, so the first gameplay frame does not stall (Chapter 13).

## Exercises

1. Download a CC0 robot or mech model, run it through `gltf-transform inspect`, then `optimize`. Record the file size and draw calls (from `inspect`) before and after.
2. Use `Assets.instance` to place ten copies of an animated model, each playing its animation at a different speed. Then change one line to use `root.clone()` instead and describe what goes wrong.
3. Build a loading screen: an HTML progress bar driven by `assets.onProgress`, which fades out when the `LoadingManager`’s `onLoad` fires.
4. In Blender, add a custom property `hardpoint = "arm"` to an empty object, export, and write code that finds every object whose `userData.hardpoint` is set.
