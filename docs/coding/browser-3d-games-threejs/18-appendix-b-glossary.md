# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| Accumulator | In a fixed-timestep loop, the real time not yet consumed by fixed updates (Chapter 7) |
| Additive blending | Drawing that adds a pixel’s colour to what is behind it; used for sparks and glows |
| Albedo | A surface’s base colour without lighting; the `map` of a PBR material |
| Alpha (loop) | How far rendering is between the last two simulation steps, from 0 to 1, used to interpolate |
| Anisotropic filtering | Texture filtering that keeps surfaces sharp when seen at a grazing angle |
| `AnimationMixer` | Three.js player that runs and blends animation clips on one object tree |
| Autostep | Character controller feature that climbs small ledges and stairs automatically |
| Bloom | A post-processing effect that makes bright pixels glow |
| `BufferGeometry` | Three.js geometry stored as typed-array attributes ready for the GPU |
| Cascaded shadow maps (CSM) | Several shadow maps covering bands of distance, sharp near the camera and coarse far away |
| CCD | Continuous collision detection: physics that checks the path between steps so fast bodies do not tunnel |
| Collider | A physics shape attached to a rigid body |
| Collision groups | Bit masks that decide which colliders interact |
| Compat build | Rapier’s package that embeds its WebAssembly in JavaScript, for zero bundler setup |
| Draw call | One request from the CPU to the GPU to draw a mesh with a material; the usual limit in WebGL games |
| `EffectComposer` | Three.js’s WebGL post-processing chain manager |
| Emissive | Light a surface gives off itself, independent of scene lighting |
| Environment map | A 360-degree image used for reflections and ambient light |
| Fixed timestep | Advancing the simulation in equal steps regardless of frame rate |
| Frustum culling | Skipping objects outside the camera’s view volume |
| glTF, GLB | The Khronos standard 3D file format for the web; GLB is its single-file binary form |
| Heightfield | A grid of heights used for terrain meshes and colliders |
| HDR | High dynamic range: colour values above 1.0, kept for lighting and effects before tone mapping |
| Instancing | Drawing many copies of one mesh in one draw call, each with its own transform (`InstancedMesh`) |
| Interpolation | Blending between previous and current states to render smoothly between simulation steps |
| Kinematic body | A physics body moved by code rather than forces, which pushes dynamic bodies but is not pushed |
| KCC | Kinematic character controller: computes collision-aware movement for a character |
| KTX2, Basis Universal | A GPU-compressed texture container and codec that stay compressed in video memory |
| Linear colour | Colour values proportional to light intensity, used for lighting maths |
| Meshopt, Draco | Geometry compression methods for glTF; Meshopt also compresses animation |
| Metalness, roughness | PBR parameters: whether a surface is metal, and how blurry its reflections are |
| Mipmaps | Pre-filtered smaller copies of a texture used for distant surfaces |
| NDC | Normalised device coordinates: screen positions from -1 to 1 used for picking |
| Normal map | A texture storing surface directions to fake fine detail in lighting |
| ORM texture | One texture packing occlusion, roughness and metalness into the R, G and B channels |
| `OutputPass` | Final post-processing pass that applies tone mapping and sRGB conversion |
| PBR | Physically based rendering: lighting that models how real materials reflect light |
| PCF | Percentage-closer filtering, which softens shadow-map edges |
| Pixel ratio | Rendered pixels per CSS pixel; capped at 2 for performance |
| PMREM | Pre-filtered mipmapped radiance environment map, so rough surfaces sample blurred reflections |
| Pointer lock | Browser feature that hides the cursor and reports raw mouse movement |
| Pool | A fixed set of reusable objects, such as projectiles, to avoid allocation during play |
| Raycast | Testing a line from a point in a direction against geometry or colliders |
| Render target | An off-screen texture the renderer can draw into |
| Rigid body | A physics object with position, velocity and mass |
| Scene graph | The tree of objects in which each child’s transform is relative to its parent |
| Sensor | A collider that reports overlaps without pushing anything |
| Shadow acne | Striped self-shadowing artefacts fixed with bias or normal bias |
| Snap to ground | Character controller feature that keeps a character on the floor when walking down slopes |
| Spring arm | A third-person camera boom that shortens when something blocks it |
| sRGB | The standard non-linear colour encoding used by screens and image files |
| `Timer` | Three.js class that turns frame timestamps into deltas; replaced `Clock` in r183 |
| Tone mapping | Compressing HDR colour into the displayable range |
| TSL | Three.js shading language: shaders built from TypeScript functions for `WebGPURenderer` |
| Tunnelling | A fast object passing through a thin obstacle between two simulation steps |
| UV coordinates | Per-vertex positions on a texture, from 0 to 1 |
| WebGL 2 | The widely supported browser graphics API three.js’s `WebGLRenderer` uses |
| WebGPU | The modern successor to WebGL, with compute shaders; used by `WebGPURenderer` |
| Winding order | The order of a triangle’s vertices, which decides which side is the front |
| Z-fighting | Flickering where two surfaces are at nearly the same depth |
