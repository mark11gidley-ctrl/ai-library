# Chapter 4: Materials, PBR and lighting


Three.js’s default materials are physically based: you describe what a surface is made of, and the renderer works out how it reacts to any light. Learn four numbers (colour, metalness, roughness, emissive) and a light rig of three lights, and almost every surface in an action game is covered.

## 4.1 The material family

| Material | Lighting model | Cost | Use it for |
| --- | --- | --- | --- |
| `MeshBasicMaterial` | None (unlit) | Lowest | UI in 3D, bullets, glowing effects, debug |
| `MeshLambertMaterial` | Diffuse only | Low | Very low-end targets, matte stylised scenes |
| `MeshPhongMaterial` | Diffuse plus a simple highlight | Low | Older or stylised looks |
| `MeshToonMaterial` | Banded cel shading | Low | Cartoon games |
| `MeshStandardMaterial` | Physically based (metal/rough) | Medium | The default for almost everything |
| `MeshPhysicalMaterial` | Standard plus clearcoat, transmission, sheen, iridescence | Higher | Glass, car paint, fabric, hero props |
| `MeshNormalMaterial`, `MeshDepthMaterial` | Debug views | Lowest | Checking normals and depth |
| `ShaderMaterial` | Your own GLSL | Varies | Water, force fields, custom effects |

Materials, like geometries, should be shared. Every distinct material can mean a distinct shader program and breaks batching. Twenty crates with twenty identical `MeshStandardMaterial` objects cost more than twenty crates sharing one.

## 4.2 Physically based rendering in four numbers

Physically based rendering (PBR) models light the way it behaves: a surface cannot reflect more light than hits it, smooth surfaces give sharp reflections and rough ones blurry reflections, and metals reflect in their own colour while non-metals reflect white. Three.js uses the metallic-roughness model, the same one glTF uses, so models from Blender look the same in your game.

| Property | Range | What it means |
| --- | --- | --- |
| `color` | any colour | For non-metals, the diffuse colour. For metals, the colour of reflections |
| `metalness` | 0 to 1 | 0 for paint, plastic, wood, rubber, skin, stone. 1 for bare metal. In-between values are mostly for blending at edges such as worn paint |
| `roughness` | 0 to 1 | 0 is a mirror, 1 completely matte. Most real surfaces sit between 0.3 and 0.9 |
| `emissive`, `emissiveIntensity` | colour, number | Light the surface gives off itself, unaffected by scene lighting. Screens, LEDs, engine glow |

Here is a palette for a mech game, used throughout the book:

```ts
// Chapter 4: physically based materials and a game-friendly light rig.
import * as THREE from 'three';

export function materialSamples() {
  return {
    paintedMetal: new THREE.MeshStandardMaterial({ color: 0xb33a2b, metalness: 0.6, roughness: 0.45 }),
    rawSteel: new THREE.MeshStandardMaterial({ color: 0xaaaaaa, metalness: 1.0, roughness: 0.25 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x111111, metalness: 0.0, roughness: 0.95 }),
    glowingCore: new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0x33ccff, emissiveIntensity: 3 }),
    cockpitGlass: new THREE.MeshPhysicalMaterial({
      color: 0x88ccff, metalness: 0, roughness: 0.05, transmission: 0.9, thickness: 0.05, ior: 1.5,
    }),
    clearcoatPaint: new THREE.MeshPhysicalMaterial({ color: 0x1f6feb, metalness: 0.5, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.1 }),
    unlitUi: new THREE.MeshBasicMaterial({ color: 0xffffff }),
  };
}
```

Three observations. First, fully metallic surfaces look dark and dull unless there is something to reflect, which is why Chapter 5’s environment map matters so much for metal. Second, `emissiveIntensity: 3` pushes the colour above 1.0, which is meaningless on a screen but exactly what bloom (Chapter 10) looks for: only pixels brighter than the threshold glow. Third, `transmission` renders the scene behind the object an extra time to refract it, so keep real glass for a few hero objects and use plain transparency elsewhere.

## 4.3 Transparency

Set `transparent: true` and an `opacity` below 1 for see-through surfaces. Transparent objects are sorted back to front by their centre and drawn after opaque ones, which goes wrong when transparent objects intersect or are large. Three rules prevent most artefacts:

1. Use `alphaTest` (for example `alphaTest: 0.5`) for cut-outs like foliage and fences instead of transparency. Pixels are either kept or discarded, so no sorting is needed.
2. Set `depthWrite: false` on effects such as glows and particles, so they don’t hide each other.
3. Use `renderOrder` on an object to force a drawing order when the automatic sort is wrong.

## 4.4 Lights

| Light | Shape | Shadows | Cost | Typical use |
| --- | --- | --- | --- | --- |
| `AmbientLight` | Equal from everywhere | No | Very low | Minimum fill; looks flat on its own |
| `HemisphereLight` | Sky colour from above, ground colour from below | No | Very low | Outdoor fill that gives shape |
| `DirectionalLight` | Parallel rays, like the sun | Yes (orthographic) | Medium | The main light outdoors |
| `PointLight` | From a point in all directions | Yes (six-sided cube) | Medium, high with shadows | Lamps, explosions, muzzle flashes |
| `SpotLight` | A cone | Yes (perspective) | Medium | Torches, headlights, searchlights |
| `RectAreaLight` | A rectangle | No | High | Soft studio light, neon panels; Standard and Physical materials only |
| `LightProbe` and `scene.environment` | Captured lighting from all directions | No | Low per pixel | Realistic ambient and reflections (Chapter 5) |

Point and spot lights use real physical falloff: brightness drops with the square of the distance when `decay` is 2, the default and the physically correct value, and their intensity is in candela. A `distance` greater than zero forces the light to reach zero at that range, which is useful for gameplay readability and for performance.

This rig is cheap, readable and suits most outdoor action games:

```ts
/** Sky/ground fill + one shadow-casting sun + a cool rim light: cheap and readable for action games. */
export function addLightRig(scene: THREE.Scene) {
  const hemi = new THREE.HemisphereLight(0xcfe3ff, 0x3b2f25, 1.0);
  const sun = new THREE.DirectionalLight(0xfff0dd, 3.0);
  sun.position.set(10, 20, 8);
  const rim = new THREE.DirectionalLight(0x88aaff, 1.0);
  rim.position.set(-10, 6, -12);
  scene.add(hemi, sun, rim);
  // A point light for a muzzle flash: intensity in candela, physically correct falloff (decay 2).
  const flash = new THREE.PointLight(0xffaa55, 0, 8, 2);
  scene.add(flash);
  return { hemi, sun, rim, flash };
}
```

The warm sun against a cool sky and rim gives forms a light side and a shadow side of different colours, which reads as depth. The rim light from behind picks out silhouettes, which matters in a game where the player must spot enemies against the background.

## 4.5 The number of lights is part of the shader

Three.js’s WebGL renderer is a *forward* renderer: every lit pixel of every mesh loops over every light. Two consequences shape how you use lights in a game.

- **Cost grows with lights times pixels.** Ten point lights on a full-screen floor is ten lighting calculations for every pixel of it. Keep the count small, use `distance` to limit reach, and fake distant lights with emissive materials and bloom.
- **Adding or removing a light recompiles shaders.** The light count is compiled into each material’s shader. Adding a muzzle-flash light at the moment of firing makes every material recompile, which shows up as a hitch. Instead, create the light once at intensity 0, as the rig above does, and raise its intensity for a frame or two when firing.

## 4.6 Tone mapping and exposure

With physically based lighting, a sunlit surface can be many times brighter than 1.0. Without tone mapping, those values clip to white and bright areas lose detail. Tone mapping compresses the range smoothly:

```ts
renderer.toneMapping = THREE.ACESFilmicToneMapping; // filmic, punchy; Scrap Arena uses this
// renderer.toneMapping = THREE.AgXToneMapping;      // softer highlights, better colour in very bright light
// renderer.toneMapping = THREE.NeutralToneMapping;  // keeps colours closest to the original
renderer.toneMappingExposure = 1.0;
```

Pick one early and tune materials and lights under it, because changing tone mapping later shifts every colour in the game. When you add post-processing, tone mapping moves into the final `OutputPass` (Chapter 10).

## Exercises

1. Make a row of eleven spheres with roughness from 0 to 1 in steps of 0.1, and a second row with metalness from 0 to 1. Light them with the rig above. At what roughness do highlights stop being visible?
2. Give the mech’s cockpit an emissive colour that pulses between dim and bright once per second.
3. Add a muzzle flash: on each shot, move the rig’s `flash` light to the muzzle and set its intensity to 30 for 50 milliseconds. Confirm in the console that no shader recompiles happen when you fire (watch `renderer.info.programs.length`).
4. Build a night scene with only a hemisphere light at low intensity and two spot lights as headlights on the mech. Which material settings make the metal still read as metal?
