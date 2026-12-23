# Appendix C: References


Pages listed under each chapter were opened and checked while writing it, in December 2026. Further reading lists well-known books and talks by title and author; those were not opened for this book.

## Chapter 1

- [Blender's Directory Layout (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/advanced/blender_directory_layout.html): user and system directories per OS, the `portable` folder, `BLENDER_USER_RESOURCES`, `BLENDER_SYSTEM_SCRIPTS`, app template folders.
- [Blender's Directory Layout (Blender 4.1 Manual, Portuguese)](https://docs.blender.org/manual/pt/latest/advanced/blender_directory_layout.html): the older `config` folder convention for portable installs.
- [glTF 2.0 (Blender Manual)](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html): exporter options, +Y Up, custom attributes with an underscore prefix, GPU instances with EXT_mesh_gpu_instancing.
- [Coordinate System and Spaces in Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/coordinate-system-and-spaces-in-unreal-engine): left-handed, Z-up, X forward.
- [Units of Measurement in Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/units-of-measurement-in-unreal-engine): distance in centimeters.
- [Introduction to 3D (Godot documentation)](https://docs.godotengine.org/en/stable/tutorials/3d/introduction_to_3d.html): 1 unit = 1 meter, Y is up.
- [Preparing Assets for Unity (Unity Manual 2019.3)](https://docs.unity3d.com/2019.3/Documentation/Manual/BestPracticeMakingBelievableVisuals1.html): 1 Unity unit = 1 meter by default, import scale factor.

**Further reading**
- "The Hitchhiker's Guide to Digital Color", Troy Sobotka (the author of Blender's Filmic transform).
- "Cinematic Color", Jeremy Selan (VES Technology Committee white paper on color pipelines).

## Chapter 2

- [Fields (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/fields.html): data flow nodes versus field nodes, field context, dashed field links, Capture Attribute.
- [Attributes (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/attributes_reference.html): named and anonymous attributes, data types, domains, Boolean domain interpolation rules, naming conventions.
- [glTF 2.0 (Blender Manual)](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html): exporting attributes whose names start with an underscore, vertex color options.

**Further reading**
- "Geometry Nodes from Scratch" course materials, Blender Studio (Simon Thommes), on fields and attribute workflows.

## Chapter 3

- [Repeat Zone (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/repeat_zone.html): iterations, the Iteration socket, repeat items, inspection index, links into but not out of the zone.
- [Simulation Zone (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/simulation/simulation_zone.html): state evaluated once at the start, Delta Time, Skip, caching and baking, anonymous attributes not propagated, modifier context only.
- [For Each Geometry Element Zone (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/for_each_geometry_zone.html): domains, Element and Index outputs, main and generated outputs, performance advice.
- [Menu Switch Node (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/menu_switch.html): named entries, hiding inactive inputs, menu conflicts and the node-group workaround.
- [Warning Node (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/output/warning.html): Show, Message, warning types, propagation to parent groups and the modifier's Warnings panel.
- [Gizmos (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/gizmos.html): using and creating gizmos, two-way dependency, propagation to group inputs and modifiers, joining the Transform output.
- [List Utility Nodes (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/list/index.html): the list nodes available in 5.3.
- [Field to List Node (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/list/field_to_list.html): evaluating fields into lists.
- [Node Bundles (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/bundle/index.html): bundle nodes, typed bundles, geometry bundles, socket syncing.
- [Node Closures (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/utilities/closure/index.html): closures as function inputs, Evaluate Closure, the stack limit, the terrain-generator example.
- [Node-Based Tools (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/tools.html): Tool context, marking tools as assets and catalogs named after menus, supported modes and types, tool-only and unsupported nodes, shape keys removed.

**Further reading**
- "Geometry Nodes from Scratch" course materials, Blender Studio (Simon Thommes).

## Chapter 4

- [Fillet Curve Node (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/curve/operations/fillet_curve.html): Radius, Count in Poly mode, Limit Radius to stop fillets overlapping, Bezier and Poly modes.
- [glTF 2.0 (Blender 5.1 Manual)](https://docs.blender.org/manual/en/5.1/addons/import_export/scene_gltf2.html): the glTF add-on, its GPU Instances section and the full list of export properties. The same page's "latest" (5.3) address returned 404 when checked on 22 Dec 2026, so the 5.1 page is cited; the option names were confirmed by running them in bpy 5.3.1.
- [EXT_mesh_gpu_instancing (Khronos glTF repository)](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md): TRANSLATION, ROTATION and SCALE instance attributes, transformation order, the advice to list it in extensionsRequired, and its limitations (no per-instance materials).
- [Node type customization using name suffixes (Godot stable docs)](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html): `-col`, `-convcol`, `-colonly` and `-convcolonly` collision hints, `-noimp`, `-navmesh`, `-occ` and other suffixes, and how to opt out.

**Further reading**
- "Procedural Content Generation in Games", Noor Shaker, Julian Togelius and Mark J. Nelson.

## Chapter 5

- [Skin Modifier (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/skin.html): radius per vertex, branch smoothing, symmetry options, Create Armature, Mark Loose, Mark Root, Equalize Radii, and the B-Mesh paper the modifier is based on.
- [Select All by Trait (Blender 5.3 Manual)](https://docs.blender.org/manual/en/latest/modeling/meshes/selecting/all_by_trait.html): Non Manifold with its options, Loose Geometry, Interior Faces, Faces by Sides, Poles by Count with Pole Count, Type and Exclude Non Manifold.
- [BMesh Operators (Blender Python API)](https://docs.blender.org/api/current/bmesh.ops.html): reference for `bisect_plane`, `dissolve_edges`, `remove_doubles` and the other bmesh operators used in the chapter's scripts.

**Further reading**
- "Stop Staring: Facial Modeling and Animation Done Right", Jason Osipa.
- "B-Mesh: A Fast Modeling System for Base Meshes of 3D Articulated Shapes", Zhongping Ji, Ligang Liu and Yigang Wang (Computer Graphics Forum, 2010).

## Chapter 6

- [Multiresolution Modifier, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/multiresolution.html): every Multires control, including Reshape, Apply Base, Conform Base, Rebuild Subdivisions and Bake from Multires.

**Further reading**

- *Anatomy for Sculptors: Understanding the Human Figure*, Uldis Zarins and Sandis Kondrats.
- *Dynamic Wrinkles and Drapery*, Burne Hogarth.

## Chapter 7

- [Render Baking, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/render/cycles/baking.html): every bake type including Position, Selected to Active, Cage, Cage Extrusion, Max Ray Distance, and the Extend and Adjacent Faces margin types.
- [glTF 2.0 Specification, Khronos](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html): MikkTSpace as the default tangent algorithm when tangents are not stored; occlusion in the red channel, roughness in green and metalness in blue.
- [Normal Map Technical Details, Polycount wiki](https://wiki.polycount.com/wiki/Normal_Map_Technical_Details): why the baker and the shader must share one tangent basis, and a table of green-channel conventions (Blender and Unity Y+, Unreal Y-).
- [Normal Map, Polycount wiki](https://wiki.polycount.com/wiki/Normal_map): the high-poly to low-poly workflow, triangulation and mirroring advice.
- [Normal map (Built-in Standard shader), Unity Manual](https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/built-in/shader-built-in-configure-properties/standard-shader-texture-maps/material-parameter-normal-map/map): states that Unity uses Y+ (OpenGL format) normal maps.
- [Lit shader, Universal Render Pipeline, Unity Manual](https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/built-in/shaders-in-universalrp/reference/lit-shader): workflow mode, Metallic map with smoothness in its alpha, occlusion, emission, alpha clipping and detail inputs.
- [Channel-packed texture in URP, Unity](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@14.0/manual/shaders-in-universalrp-channel-packed-texture.html): the URP Lit packed layout (R metallic, G occlusion, A smoothness) and turning sRGB off.
- [Standard Material 3D and ORM Material 3D, Godot 4.6 docs](https://docs.godotengine.org/en/4.6/tutorials/3d/standard_material_3d.html): OpenGL-style normal maps, only red and green used, baked AO, and the ORMMaterial3D variant.
- [Using texture masks in Unreal Engine, Epic Games](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-texture-masks-in-unreal-engine): packing masks into RGBA channels, turning sRGB off for masks, and why green compresses best.

**Further reading**
- *Real-Time Rendering*, Tomas Akenine-Möller, Eric Haines and Naty Hoffman (tangent spaces and normal mapping).
- "Simulation of Wrinkled Surfaces Revisited", Morten Mikkelsen (the MikkTSpace thesis).

## Chapter 8

- [glTF 2.0, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html): which material setups the exporter recognizes, the glTF Material Output group and its Occlusion input, rounding alpha for mask mode, the list of supported extensions, the Attributes option for underscore-prefixed attributes, and the iridescence and dispersion routes.
- [glTF 2.0 Specification, Khronos](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html): the rule that application-specific attribute semantics must start with an underscore, and the core material model the exporter writes into.
- [Standard Material 3D and ORM Material 3D, Godot 4.6 docs](https://docs.godotengine.org/en/4.6/tutorials/3d/standard_material_3d.html): triplanar mapping in object or world space, ray-marched Height, emission and global illumination, and the costs of alpha blending.
- [Lit shader material Inspector window reference for URP, Unity 6000.7 Manual](https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/built-in/shaders-in-universalrp/reference/lit-shader): Metallic Map with smoothness read from its alpha by default, Height Map, Occlusion Map, emission intensity, Alpha Clipping and its 0.5 threshold.
- [Material Inputs in Unreal Engine, Epic Games](https://dev.epicgames.com/documentation/unreal-engine/material-inputs-in-unreal-engine): Emissive Color above 1 for HDR, Specular defaulting to 0.5 (about 4% reflectivity), and Ambient Occlusion relying on Static or Stationary lights.
- [Using Bump Offset in Unreal Engine, Epic Games](https://dev.epicgames.com/documentation/unreal-engine/using-bump-offset-in-unreal-engine): Bump Offset as Unreal's parallax mapping, the Height Ratio setting and the "UV swimming" it causes when too large.

**Further reading**

- *Real-Time Rendering*, Tomas Akenine-Möller, Eric Haines and Naty Hoffman (parallax mapping, transparency sorting and layered materials).
- "Physically Based Shading at Disney", Brent Burley (the model behind the Principled BSDF).

## Chapter 9

- [FBX Static Mesh Pipeline, Unreal Engine 5.9 documentation](https://dev.epicgames.com/documentation/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine): pivots at a corner of the mesh for grid snapping, and the `UCX_`, `UBX_`, `UCP_` and `USP_` collision prefixes with the full render mesh name.
- [FBX Import Options Reference, Unreal Engine 5.9 documentation](https://dev.epicgames.com/documentation/unreal-engine/fbx-import-options-reference-in-unreal-engine): Auto Generate Collision being skipped when custom collision is present, One Convex Hull per UCX, Transform Vertex to Absolute, and the centimeter unit.
- [Node type customization using name suffixes, Godot 4.6 docs](https://docs.godotengine.org/en/4.6/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html): the `-col`, `-convcol`, `-colonly` and `-convcolonly` suffixes, their separators and case rules, and the advice to prefer primitive shapes.
- [CharacterBody3D, Godot 4.6 class reference](https://docs.godotengine.org/en/4.6/classes/class_characterbody3d.html): the defaults `floor_max_angle` = 0.7853982 (45 degrees) and `floor_snap_length` = 0.1, used to size stairs and ramps.
- [GridMap, Godot 4.6 class reference](https://docs.godotengine.org/en/4.6/classes/class_gridmap.html): the default cell size of (2, 2, 2) and the `cell_center_x`, `cell_center_y`, `cell_center_z` options.
- [Using GridMaps, Godot 4.6 docs](https://docs.godotengine.org/en/4.6/tutorials/3d/using_gridmaps.html): the MeshLibrary source scene format, collision bodies per item, and exporting with Scene > Export As > MeshLibrary.
- [Model tab Import Settings reference, Unity 6000.6 Manual](https://docs.unity.com/en-us/engine/6000.6/manual/assets-and-media/asset-types/models/importing/fbximporter-model): Scale Factor and the 1 unit = 1 m expectation of Unity's physics, Convert Units, and Generate Colliders for environment geometry.
- [Snapping, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/editors/3dview/controls/snapping.html): Snap Base (Closest, Center, Median, Active), Snap Target (Increment, Grid, Vertex and others), Absolute Increment Snap and Rotation Increment.
- [Collections, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/scene_layout/collections/collections.html): Instance Offset, per-collection Exporters and File > Export All Collections, and Set Offset from Cursor.
- [glTF 2.0, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html): collection exporter options including Collection Center (World Origin, Center of Mass, Object Position, Instance Offset), and the limits on `EXT_mesh_gpu_instancing` export.

**Further reading**

- "Skyrim's Modular Approach to Level Design", Joel Burgess and Nate Purkeypile.
- "The Ultimate Trim: Texturing Techniques of Sunset Overdrive", Morten Olsen.

## Chapter 10

- [Landscape Technical Guide in Unreal Engine, Epic Games](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine): recommended landscape sizes from 127 × 127 to 8,129 × 8,129, sections of 63 or 127 quads, the heightmap size formula, 16-bit grayscale PNG and raw formats, and the Z scale rule (±256 cm at scale 1, divide the span in centimeters by 512).
- [Creating and Using Custom Heightmaps and Layers in Unreal Engine, Epic Games](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-and-using-custom-heightmaps-and-layers-in-unreal-engine): heightmaps as single-channel 16-bit grayscale, target layers as single-channel 8-bit grayscale at the landscape's Overall Resolution.
- [Working with Heightmaps, Unity 6.7 Manual](https://docs.unity.com/en-us/engine/current/manual/creating-environments/script-terrain/terrain-heightmaps): RAW 16-bit grayscale import and export, Depth, Resolution, Byte Order and Flip Vertically.
- [TerrainData, Unity Scripting API](https://docs.unity.com/en-us/engine/current/script-reference/unityengine/terraindata): heightmapResolution clamped to 33 up to 4,097, alphamap (splatmap) resolution and layers, SetAlphamaps.
- [Terrain Settings (Other Settings), Unity 6.7 Manual](https://docs.unity.com/en-us/engine/6000.7/manual/creating-environments/script-terrain/terrain-other-settings): Pixel Error, Detail Distance, Tree Distance, Billboard Start, Fade Length, Terrain Height, Heightmap Resolution as a power of two plus one, Control Texture Resolution.
- [Terrain Layers, Unity 6.7 Manual](https://docs.unity.com/en-us/engine/6000.7/manual/creating-environments/script-terrain/terrain-textures/class-terrain-layer): four layers per texture pass in URP and Built-in, up to eight in one pass in HDRP, and the layer's tiling settings.
- [LOD Group, Unity 6.7 Manual](https://docs.unity.com/en-us/engine/current/manual/analysis/graphics-performance-profiling/lod/lod-group/class-lodgroup): transitions as a percentage of screen height, the Culled level, Fade Mode (None, Cross Fade, Speed Tree) and Object Size.
- [Terrain3D class reference, Terrain3D docs](https://terrain3d.readthedocs.io/en/latest/api/class_terrain3d.html): a clipmap terrain for Godot 4, vertex_spacing (default 1.0), region sizes from 64 to 2,048 (default 256), mesh LODs.
- [Importing and Exporting Data, Terrain3D docs](https://terrain3d.readthedocs.io/en/latest/docs/import_export.html): EXR or r16 for heights, why 8-bit data terraces, 32 × 32 regions, import scale and offset, control maps in Terrain3D's own format.
- [Heightmaps, Terrain3D 1.1 docs](https://terrain3d.readthedocs.io/en/stable/docs/heightmaps.html): one pixel per meter at the standard vertex spacing, 16- or 32-bit sources only.
- [HeightMapShape3D, Godot docs](https://docs.godotengine.org/en/latest/classes/class_heightmapshape3d.html): a heightmap shape for physics collision.
- [Visibility ranges (HLOD), Godot docs](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html): Begin, End, margins, fade modes Disabled, Self and Dependencies, Visibility Parent for hierarchical LOD, simpler distant materials and dithered transitions.
- [Standard Material 3D and ORM Material 3D, Godot docs](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html): transparency modes (Alpha, Alpha Scissor, Alpha Hash, Depth Pre-Pass), Alpha Scissor for foliage, Preserve Alpha Test Coverage on mipmaps, and alpha antialiasing (alpha to coverage).
- [glTF 2.0, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html): how the exporter chooses Opaque, Mask or Blend from the nodes on the Alpha socket, the round and `1 - (alpha < cutoff)` patterns, and the GPU Instances limitations.

**Further reading**
- *Texturing and Modeling: A Procedural Approach*, David S. Ebert, F. Kenton Musgrave and others (fractal terrain and multifractal noise).
- "Realtime Procedural Terrain Generation", Jacob Olsen (thermal and hydraulic erosion on heightfields).
- *GPU Gems 3*, chapter "Next-Generation SpeedTree Rendering" (billboards and LOD for vegetation).

## Chapter 11

- [Drivers Panel, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/animation/drivers/drivers_panel.html): driver types, variable types (Transform Channel, Rotational Difference, Distance, Context Property), rotation channel modes and the simple-expression subset with its function list.
- [Rigify Basic Usage, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/addons/rigify/basics.html): adding a predefined meta-rig, positioning bones, generating the rig, binding geometry to the DEF bone collection, advanced generation options.

**Further reading:**

- *The Animator's Survival Kit*, Richard Williams.
- *Game Anim: Video Game Animation Explained*, Jonathan Cooper.
- *Digital Creature Rigging*, Tina O'Hailey.

## Chapter 12

- [ARFaceAnchor.BlendShapeLocation, Apple Developer Documentation](https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation): the 52 face blend shape identifiers grouped by region, the 0.0 to 1.0 coefficient range, and the note that a simple character can use only a few.
- [Drivers Panel, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/animation/drivers/drivers_panel.html): Transform Channel variables and the Swing and X/Y/Z Twist rotation modes, described as often needed for driving corrective shape keys.
- [glTF 2.0, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html): exporter options for shape keys (normals, tangents, sparse accessors) and skinning (bone influences, Include All Bone Influences).

**Further reading:**

- *Stop Staring: Facial Modeling and Animation Done Right*, Jason Osipa.
- *The Facial Action Coding System*, Paul Ekman, Wallace Friesen and Joseph Hager.

## Chapter 13

- [Actions, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/animation/actions.html): action slots and their names and types, layers and strips as Python-only plumbing, manual frame range and the cyclic range convention.
- [glTF 2.0, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html): animation export modes (Actions, Active Actions merged, NLA Tracks, Scene), stashing actions, Export all Armature Actions, sampling rate and Optimize Animation Size.
- [Drivers Panel, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/animation/drivers/drivers_panel.html): Transform Channel variables and rotation modes, useful when driving additive or corrective layers from bone rotation.

**Further reading:**

- *Game Anim: Video Game Animation Explained*, Jonathan Cooper.
- *Computer Animation: Algorithms and Techniques*, Rick Parent.

## Chapter 14

- [Cell Fracture, Blender Extensions](https://extensions.blender.org/add-ons/cell-fracture/): states that the add-on was part of the Blender 4.1 bundled add-ons and is now offered as it is with limited support; menu location under Quick Effects.
- [Rigid Body Introduction, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/physics/rigid_body/introduction.html): active and passive bodies, the Animated option, and how the simulation overrides object transforms like a constraint.
- [Rigid Body Settings, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/physics/rigid_body/properties/settings.html): Mass, Dynamic and Animated, and the Calculate Mass operator's presets.
- [Rigid Body Collisions, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/physics/rigid_body/properties/collisions.html): collision shapes (Convex Hull is stable and fast, Mesh is slow and unstable), Compound Parent, margins, friction and bounciness.
- [Cloth Shape, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/physics/cloth/settings/shape.html): Pin Group and how vertex weights control pin strength, sewing springs, Dynamic Mesh and Rest Shape Key.
- [Fluid Domain Settings, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/physics/fluid/type/domain/settings.html): Resolution Divisions measured along the longest axis, adaptive time steps and CFL number, gas buoyancy, vorticity and dissolve.

**Further reading:**

- *Game Physics Engine Development*, Ian Millington.
- *Fluid Simulation for Computer Graphics*, Robert Bridson.
- *Real-Time Collision Detection*, Christer Ericson.

## Chapter 15

- [Supported Image Formats, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/files/media/image_formats.html): channel depths per format (OpenEXR half and full float, PNG 8 and 16 bit), the half-float layout, EXR codecs, and the note that Blender works internally in 8-bit or 32-bit float.
- [Passes, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/render/layers/passes.html): the Vector pass as screen-space motion from the previous and next frames, disabled when motion blur is on, and the Alpha Threshold for data passes.
- [Fluid Cache, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/physics/fluid/type/domain/cache.html): Replay, Modular and All cache types, Bake All, and OpenVDB compression and precision options.
- [Spatial shaders, Godot Engine documentation](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html): vertex built-ins (VERTEX, VERTEX_ID, UV2, NORMAL, COLOR and its 8-bit precision note, INSTANCE_CUSTOM), the TIME rollover, and render modes.
- [Shading language, Godot Engine documentation](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shading_language.html): uniform hints including filter_nearest and repeat_disable, and per-instance uniforms in spatial shaders.
- [Built-in shader functions, Godot Engine documentation](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shader_functions.html): texelFetch, textureSize and textureLod signatures.
- [Importing images, Godot Engine documentation](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_images.html): PNG imported at 8 bits per channel, OpenEXR as HDR, compression modes (VRAM Uncompressed for raw float images), HDR compression, mipmaps and Detect 3D.

**Further reading:**

- *Real-Time Rendering*, Tomas Akenine-Moller, Eric Haines, Naty Hoffman and others (chapters on texturing and particle rendering).
- *A Survey of Efficient Representations for Independent Unit Vectors*, Zina Cigolle, Sam Donow, Daniel Evangelakos, Michael Mara, Morgan McGuire and Quirin Meyer (octahedral normal encoding).
- *Elemental Magic*, Joseph Gilland (effects animation timing and design).

## Chapter 16

- [Light Linking, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/render/lights/light_linking.html): receiver and blocker collections, include and exclude rules, engine support, light tree and performance notes.
- [Rendering From The Command Line, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/advanced/command_line/render.html): argument order, `-b`, `-f`, `-a`, `-o`, `-F`, `-E`, `-s`, `-e`, `-t` with examples.
- [Command Line Arguments, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html): Cycles options after `--` (`--cycles-device`, `--cycles-print-stats`) and Python options such as `--python-exit-code`.
- [Sampling, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html): adaptive sampling, noise threshold, denoisers (OpenImageDenoise, OptiX, DLSS), denoising passes, prefilter and quality.
- [Blender 5.3: Compositor release notes](https://developer.blender.org/docs/release_notes/5.3/compositor/): the scene effects stack, Group Input default tree, built-in Bloom asset, playback caching.

**Further reading:**

- *Digital Lighting and Rendering*, Jeremy Birn.
- *Light: Science and Magic*, Fil Hunter, Steven Biver and Paul Fuqua.

## Chapter 17

- [How to Create Extensions, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/advanced/extensions/getting_started.html): manifest required and optional fields, permissions, platforms, wheels, the `[build]` table, the asset-library type, and the build and validate commands.
- [bpy on PyPI](https://pypi.org/project/bpy/): release history (5.2.0 to 5.2.6, 5.3.0, 5.3.1) and the 5.3.1 wheels for Windows, Linux and macOS, all CPython 3.13.

**Further reading:**

- *Blender Python API documentation*, the `bpy.types.Operator`, `bpy.types.UIList` and `gpu` module pages (Blender Foundation).
- *Python Testing with pytest*, Brian Okken.
- *Effective Python*, Brett Slatkin.

## Chapter 18

- [FBX Static Mesh Pipeline in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine): collision naming (`UBX_`, `UCP_`, `USP_`, `UCX_[RenderMeshName]_##`), the rule that the render mesh name must be identical, convex requirements and gaps between hulls.
- [Node type customization using name suffixes, Godot documentation](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html): `-col`, `-convcol`, `-colonly`, `-convcolonly`, `-noimp`, `-occ`, `-navmesh`, `-loop` and the import options that disable suffixes.
- [actions/checkout](https://github.com/actions/checkout): current major version (v7), `fetch-depth: 0` for full history, and the `lfs` input for Git LFS files.
- [actions/setup-python](https://github.com/actions/setup-python): current major version (v7) and usage.
- [actions/upload-artifact](https://github.com/actions/upload-artifact): current major version (v7) and usage.

**Further reading:**

- *Continuous Delivery*, Jez Humble and David Farley.
- *Game Engine Architecture*, Jason Gregory (the chapters on the asset pipeline and resource management).

## Chapter 19

- [Asset Libraries: Introduction, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/files/asset_libraries/introduction.html): what assets and libraries are, the index cache, online libraries and their limits, supported asset types, marking and clearing assets, the design rule that Blender only writes the open file, and the Blender Asset Tracer.
- [Asset Catalogs, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/files/asset_libraries/catalogs.html): catalog paths, UUIDs and simple names, the catalog definition file format with an example, the backup file, and the rules for valid paths.
- [Library Overrides, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/files/linked_libraries/library_overrides.html): override hierarchies, animation and overrides, resync and its risks, non-editable (system) overrides, make, reset, clear and troubleshoot operations, the collection layout recommendation.
- [Universal Scene Description, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/files/import_export/usd.html): supported prim types on import and export, materials and UsdPreviewSurface, instancing, armatures and shape keys, import and export options and current limitations.
- [Alembic, Blender 5.3 Manual](https://docs.blender.org/manual/en/latest/files/import_export/alembic.html): Mesh Sequence Cache and Transform Cache on import, export options, custom normals, no armature support, and how time is handled.
- [Git Large File Storage](https://git-lfs.com/): what LFS does, `git lfs install`, `git lfs track`, and the current release (3.8.1).
- [File Locking, Git LFS wiki](https://github.com/git-lfs/git-lfs/wiki/File-Locking): `--lockable`, the `lockable` attribute, read-only checkouts, `lock`, `locks` and `unlock`, and server support caveats.
- [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github): the 50 MiB warning, the 100 MiB block, and recommended repository sizes.

**Further reading:**

- *Pro Git*, Scott Chacon and Ben Straub (the chapters on Git attributes and Git internals).
- *Universal Scene Description* specification and introduction, Pixar (openusd.org).
- *Blender Studio pipeline documentation*, Blender Studio.

## Chapter 20

- [Import configuration, Godot documentation (stable)](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/import_configuration.html): the Import dock's scene options (Root Type, Ensure Tangents, Generate LODs, Create Shadow Meshes, Light Baking, Use Named Skins, animation FPS, Trimming, Remove Immutable Tracks), glTF Embedded Texture Handling, Blender-specific options, import scripts, animation libraries and scene inheritance.
- [Node type customization using name suffixes, Godot documentation (stable)](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html): `-col`, `-convcol`, `-colonly`, `-convcolonly`, `-noimp`, `-occ`, `-navmesh`, and the rule that clips starting or ending with `loop` or `cycle` are imported looping.
- [Unity glTFast documentation (6.10)](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@6.10/manual/index.html): what the package is, its install name `com.unity.cloud.gltfast`, editor and runtime import, render pipeline support, and that default Lit materials on import are not yet supported.
- [Unity glTFast features (6.8)](https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@6.8/manual/features.html): the supported glTF features and extensions, skins and 4 joints per vertex, animation through the legacy system only with partial Mecanim support, and material support per pipeline.
- [Rig tab Import Settings reference, Unity 6.4 Manual](https://docs.unity3d.com/6000.4/Documentation/Manual/FBXImporter-Rig.html): Animation Type (None, Legacy, Generic, Humanoid), Avatar Definition, Root node, Skin Weights, Strip Bones and Optimize Game Object.
- [Animation tab, Unity 6.4 Manual](https://docs.unity3d.com/6000.4/Documentation/Manual/class-AnimationClip.html): animation compression, clip ranges, Loop Time, Loop Pose, and the Root Transform Bake into Pose options.
- [Importing glTF files into Unreal Engine (5.9)](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-gltf-files-into-unreal-engine): `.gltf` and `.glb`, importing assets through the Content Browser, and a full scene with File > Import Into Level.
- [Interchange Import Reference, Unreal Engine 5.9](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-import-reference-in-unreal-engine): every option of the Interchange Pipeline Configuration window, including offsets, collision by mesh name prefix, Nanite and lightmap build settings, skeletal mesh, animation, material and texture options, and which options Import Into Level supports.

**Further reading:**

- *Game Engine Architecture*, Jason Gregory (the chapters on the rendering engine and the asset pipeline).
- *Real-Time Rendering*, Tomas Akenine-Möller, Eric Haines and Naty Hoffman (draw calls, batching and texture compression).
