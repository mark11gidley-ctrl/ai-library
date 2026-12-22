# Chapter 5: Textures, environment maps and shadows


Textures add the detail geometry cannot, environment maps make metal look like metal, and shadows anchor objects to the ground. All three are where GPU memory and frame time go, so this chapter covers both how to use them and how to keep them affordable.

## 5.1 Loading textures

A texture is an image the GPU samples across a surface using the geometry’s UV coordinates. A full PBR material uses several maps, each read differently:

| Map | Material property | Colour space | What it stores |
| --- | --- | --- | --- |
| Base colour (albedo) | `map` | sRGB | Surface colour without lighting |
| Normal | `normalMap` | Linear | Fine surface direction, faking bumps and panel lines |
| Roughness | `roughnessMap` | Linear | Read from the green channel |
| Metalness | `metalnessMap` | Linear | Read from the blue channel |
| Ambient occlusion | `aoMap` | Linear | Read from the red channel: crevice darkening |
| Emissive | `emissiveMap` | sRGB | Where and what colour the surface glows |
| Alpha | `alphaMap` | Linear | Cut-outs and transparency |

Because roughness, metalness and occlusion each read a different channel, artists usually pack them into one “ORM” image (occlusion, roughness, metalness). One file, one download, one texture in memory instead of three. glTF uses the same packing.

```ts
// Chapter 5: textures with the right colour space, environment lighting and shadows.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export async function loadPbrTextures(renderer: THREE.WebGLRenderer, base: string) {
  const loader = new THREE.TextureLoader();
  const [color, normal, orm] = await Promise.all([
    loader.loadAsync(`${base}_color.jpg`),
    loader.loadAsync(`${base}_normal.jpg`),
    loader.loadAsync(`${base}_orm.jpg`), // occlusion (R), roughness (G), metalness (B)
  ]);
  color.colorSpace = THREE.SRGBColorSpace; // colour data is sRGB; normal and ORM maps stay linear
  for (const t of [color, normal, orm]) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(4, 4);
    t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  }
  return new THREE.MeshStandardMaterial({
    map: color, normalMap: normal, aoMap: orm, roughnessMap: orm, metalnessMap: orm,
  });
}
```

The single most common texture bug is forgetting `colorSpace = THREE.SRGBColorSpace` on colour maps, which makes everything look washed out and pale. Only colour data (base colour, emissive) is sRGB. Data maps (normal, roughness, metalness, occlusion) must stay linear, or lighting comes out wrong in subtle ways. Textures loaded through `GLTFLoader` get the right colour spaces automatically.

The other settings in the listing:

- **Wrapping and repeat.** `RepeatWrapping` tiles the image; `repeat.set(4, 4)` tiles it four times across the UV range. Floors and walls use this constantly.
- **Anisotropic filtering.** Surfaces seen at a grazing angle, like a floor stretching away from the camera, turn blurry with ordinary filtering. Anisotropy keeps them sharp for a small cost. 4 to 8 is plenty; the hardware maximum is often 16.
- **Mipmaps.** Three.js generates smaller copies of each power-of-two texture so distant surfaces sample a small, pre-filtered version instead of shimmering. They add a third to the memory. Leave them on for anything in the world.

## 5.2 Texture memory, and why file size lies

A 2048 by 2048 JPEG may be 500 KB on disk, but the GPU cannot use JPEG. It decodes the image to raw pixels: 2048 times 2048 times 4 bytes is 16 MiB, plus about 5 MiB of mipmaps, for one texture. A character with four such maps uses over 80 MiB of video memory. Phones and integrated GPUs run out quickly, and when they do the browser can lose the WebGL context entirely.

The fix is GPU texture compression. A **KTX2** file with **Basis Universal** compression stays compressed in GPU memory, typically 4 to 8 times smaller than raw pixels, and the `KTX2Loader` transcodes it at load time into whatever format the player’s GPU supports. Chapter 6 shows how to produce KTX2 textures with the glTF tool chain. As a budget, aim for most textures at 1024 or smaller and keep 2048 for large hero surfaces.

## 5.3 Environment maps: image-based lighting

A PBR surface reflects its surroundings. With only direct lights, there are no surroundings, so metals look like dark plastic. An environment map supplies the surroundings: a 360-degree image that every material samples for reflections and soft ambient light. Set it once on the scene:

```ts
/** Image-based lighting without downloading an HDR: a procedural room, prefiltered by PMREM. */
export function useRoomEnvironment(renderer: THREE.WebGLRenderer, scene: THREE.Scene) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTexture = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTexture;
  scene.environmentIntensity = 0.6;
  pmrem.dispose();
  return envTexture;
}
```

`PMREMGenerator` pre-filters the environment into a set of increasingly blurred versions, so a rough surface samples a blurry reflection and a smooth one a sharp reflection, with no cost per frame. `RoomEnvironment` is a procedural studio built into three.js: it costs no download and makes metal read well immediately. For outdoor realism, load an HDR panorama instead with `HDRLoader` from `three/addons/loaders/HDRLoader.js` (it replaced `RGBELoader`, deprecated in r180), set its `mapping` to `THREE.EquirectangularReflectionMapping`, and pass it through `pmrem.fromEquirectangular`. Polyhaven publishes free HDRIs under CC0. A 1K or 2K HDR is enough for lighting; use `scene.background` separately if you want the sky visible.

`scene.environment` lights every Standard and Physical material at once. You can override it per material with `material.envMap`, and turn its strength down with `scene.environmentIntensity`. With a good environment map you can often drop the hemisphere light and keep one sun for shadows.

## 5.4 How shadow maps work

Three.js computes shadows with shadow maps. For each shadow-casting light, it renders the scene’s depth from the light’s point of view into a texture. Then, while drawing the scene normally, each pixel checks whether something nearer to the light was recorded there. If so, it is in shadow.

That means each shadow-casting light renders the shadow casters again, every frame. A directional light renders once, a spot light once, and a point light six times, once per cube face. So use as few shadow-casting lights as possible: usually one sun. Enabling shadows takes four steps, and forgetting any one gives no shadows and no error:

1. `renderer.shadowMap.enabled = true`
2. `light.castShadow = true` on the light
3. `mesh.castShadow = true` on objects that block light
4. `mesh.receiveShadow = true` on objects shadows fall on

Filtering softens the blocky edges. `PCFShadowMap` (percentage-closer filtering) is the default and the right choice; adjust softness with `light.shadow.radius`. `VSMShadowMap` gives softer shadows with different artefacts. `PCFSoftShadowMap` was deprecated in r182 and removed in r186, and the renderer now warns and falls back to `PCFShadowMap` if you use it.

## 5.5 A sun that follows the player

A directional light’s shadow is cast through an orthographic box (`light.shadow.camera`). Every texel of the shadow map covers a patch of that box, so a box covering a whole 500 metre level gives huge, blocky shadows. The standard game solution is a smaller box, about 40 metres across, that follows the player:

```ts
/** A directional light whose shadow box follows the player, so a big level keeps sharp shadows. */
export function makeFollowSun(scene: THREE.Scene, renderer: THREE.WebGLRenderer) {
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap; // PCFSoftShadowMap was removed in r186
  const sun = new THREE.DirectionalLight(0xffffff, 3);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.radius = 3; // softens PCF edges
  const cam = sun.shadow.camera;
  cam.left = cam.bottom = -20;
  cam.right = cam.top = 20;
  cam.near = 1;
  cam.far = 60;
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target); // the target must be in the scene for its matrix to update
  const offset = new THREE.Vector3(15, 25, 10);
  // Rotation from light space to world space (the light looks along -offset).
  const toWorld = new THREE.Matrix4().lookAt(offset, new THREE.Vector3(), THREE.Object3D.DEFAULT_UP);
  const toLight = toWorld.clone().invert();
  const texel = (cam.right - cam.left) / sun.shadow.mapSize.x;
  const p = new THREE.Vector3();
  return {
    sun,
    texel,
    toLight,
    follow(focus: THREE.Vector3) {
      // Snap the focus to whole shadow-map texels in light space, so shadow edges don't shimmer
      // ("swim") as the camera follows the player.
      p.copy(focus).applyMatrix4(toLight);
      p.x = Math.round(p.x / texel) * texel;
      p.y = Math.round(p.y / texel) * texel;
      p.applyMatrix4(toWorld);
      sun.target.position.copy(p);
      sun.position.copy(p).add(offset);
    },
  };
}
```

Call `follow(player.position)` every frame. A light whose shadow box slides smoothly makes shadow edges crawl, because the shadow map’s texel grid slides across the world. Snapping the box to whole texels, measured in the light’s own coordinate frame, keeps the grid fixed relative to the world. A test moved the focus to three arbitrary positions and confirmed that the snapped centre landed on a whole texel in light space every time. The texel here is 40 metres divided by 2048, about 2 centimetres.

## 5.6 Shadow artefacts and their fixes

| Symptom | Cause | Fix |
| --- | --- | --- |
| Stripes or dots across lit surfaces (“shadow acne”) | A surface shadows itself because of limited depth precision | Increase `normalBias` slightly (0.01 to 0.05), or make `bias` slightly negative |
| Shadows detach from objects’ feet (“peter-panning”) | Too much bias | Reduce bias; prefer `normalBias` over `bias` |
| Blocky, jagged shadows | Too few texels per metre | Shrink the shadow camera box, or raise `mapSize` (memory grows with the square) |
| Shadows cut off at a distance | Objects outside the shadow camera box | Enlarge the box, follow the player, or use cascades |
| No shadows at all | One of the four switches is off, or `castShadow` is on a parent group, not the meshes | Check all four; `traverse` loaded models to set flags on every mesh |
| Shadow edges crawl while moving | The shadow box slides between texels | Snap to texels as in 5.5 |

Use `new THREE.CameraHelper(sun.shadow.camera)` to draw the shadow box while tuning. It removes all guesswork.

## 5.7 Big worlds and cheap alternatives

For an open world like Scrapborn’s, one shadow box cannot give sharp shadows near the player and any shadows far away. **Cascaded shadow maps** split the view into distance bands, each with its own shadow map, sharp near and coarse far. Three.js ships two implementations as addons: `CSM` in `three/addons/csm/CSM.js` for `WebGLRenderer`, and the newer `SunLight` in `three/addons/lights/SunLight.js`, a sun-like light that casts cascaded shadows and also works with `WebGPURenderer` once its node is registered. Its own documentation warns that cascades do not help small, bounded scenes, where most content falls into one cascade anyway. Scrap Arena’s 60-metre arena uses one ordinary shadow box for that reason.

Two cheaper options are worth knowing:

- **Baked lighting.** For static levels, bake lighting and shadows into a lightmap texture in Blender and assign it as `lightMap`. It costs nothing per frame and looks better than real-time shadows, but cannot change.
- **Blob shadows.** A dark, blurred circle on a plane under each enemy reads perfectly well at game speed and costs one transparent quad. Use them for small or numerous objects and keep real shadows for the player and the scenery.

## Exercises

1. Load any free PBR texture set with `loadPbrTextures` and apply it to the floor. Then deliberately remove the `colorSpace` line and describe what changes.
2. Calculate the GPU memory used by a 4096 by 4096 RGBA texture with mipmaps. How many would fit in a phone’s 1.5 GiB budget for the whole game?
3. Add `CameraHelper` for the sun’s shadow camera, shrink the box until shadows begin to clip at the screen edges, then set it to the smallest size that does not clip.
4. Implement blob shadows for drones: a `PlaneGeometry` with a radial gradient `CanvasTexture`, kept on the ground under each drone and shrinking as the drone rises.
