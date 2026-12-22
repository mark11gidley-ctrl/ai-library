# Appendix C: Glossary


| Term | Meaning |
| --- | --- |
| Action | A reusable animation clip; since 4.4 it holds keys per slot in channelbags |
| Active object | The last object selected, which many tools act on or use as their target |
| Add-on | A Python package that adds tools to Blender; distributed as an extension since 4.2 |
| AgX | Blender's default view transform since 4.0, mapping bright light to screen colours like film |
| Ambient occlusion (AO) | How much of the surroundings a point can see; darkens creases and contacts |
| Armature | An object holding a skeleton of bones |
| Atlas | One texture holding the textures of several assets, so they can share a material |
| Baking | Rendering information from the scene into an image through the UVs |
| Barycentric coordinates | The weights that express a point in a triangle as a blend of its corners |
| Bevel weight | A per-edge value that the Bevel modifier can use to decide which edges to round |
| bmesh | Blender's Python library for editing mesh connectivity |
| Bone collection | A named group of bones, used to show, hide and organise them (since 4.0) |
| bpy | Blender's Python API, and the name of Blender packaged as a Python module |
| BVH tree | A spatial structure for fast ray casts and nearest-point queries against a mesh |
| Cage | An inflated copy of a low-poly mesh that encloses the high poly for baking |
| Channelbag | The set of F-curves an action holds for one slot |
| Collection | A group of objects, like a folder; an object can be in several |
| Colour attribute | Colours stored per vertex or face corner ("vertex colours"); `COLOR_0` in glTF |
| Colour space | How an image's numbers map to colour; data maps use Non-Color |
| Context | What the user is working on now: active object, selection, mode, area |
| Convex hull | The smallest convex shape enclosing a set of points; the usual collision shape |
| Data-block | Any top-level item in a Blender file: object, mesh, material, image, action |
| Decal | Extra detail laid over a surface, as floating geometry or a projected texture |
| Depsgraph | The dependency graph that evaluates modifiers, constraints and animation |
| Draw call | One instruction to the GPU to draw a mesh with one material |
| Dyntopo | Dynamic topology: sculpting that adds and removes triangles under the brush |
| Edit Mode | The mode for editing a mesh's vertices, edges and faces |
| Extension | A packaged add-on or theme described by a `blender_manifest.toml` |
| F-curve | One animated property as a curve of keyframes over time |
| FBX | An older proprietary 3D interchange format, widely used with Unity and Unreal |
| Field | In Geometry Nodes, a value evaluated per element, such as each face's normal |
| Forward kinematics (FK) | Animating a chain by rotating each bone |
| glTF 2.0 | The Khronos open standard for 3D scenes; `.glb` is its binary form |
| GPU vertex | A unique combination of position, normal and UV; what the engine stores and draws |
| Instance | A copy that references shared geometry instead of duplicating it |
| Inverse kinematics (IK) | Moving a target and letting the chain rotate to reach it |
| Level of detail (LOD) | A simpler mesh swapped in at a distance |
| Manifold | An edge shared by exactly two faces; a closed, hole-free surface |
| Modifier | A non-destructive operation in an object's stack, evaluated live |
| Multiresolution | A modifier that subdivides a mesh into levels for sculpting detail |
| N-gon | A face with more than four sides |
| NLA | Nonlinear Animation: arranging actions as strips on tracks |
| Normal map | A texture storing normal directions to fake small surface detail |
| Normal | The direction a face or vertex faces, used for lighting |
| Object | A data-block that places data in the scene with a transform |
| Operator | A command, `bpy.ops.*`, the same as a button or menu item |
| Origin | An object's pivot point |
| PBR | Physically based rendering: materials described by measurable properties |
| Pole target | The control that sets which way an IK chain bends |
| Principled BSDF | Blender's all-purpose PBR shader node |
| Rest pose | An armature's default pose, set in Edit Mode |
| Retopology | Building a clean, low-poly mesh over a dense sculpt |
| Rigid weighting | Each vertex fully assigned to one bone |
| RNA | Blender's self-describing data system behind properties and the API |
| Sculpting | Shaping a dense mesh with brushes |
| Seam | An edge marked as a cut for UV unwrapping |
| Shape key | Stored alternative vertex positions; a morph target in glTF |
| Slot | The part of an action that holds animation for one data-block |
| Texel density | Texture pixels per metre of surface |
| Texture compression | GPU formats such as BC7, ASTC and ETC2 that store textures in less memory |
| Topology | How the faces and edges of a mesh are arranged |
| Trim sheet | A texture of tiling horizontal strips shared by many assets |
| UV map | The 2D layout that maps a texture onto a mesh |
| Vertex group | A named set of vertices with weights, used for skinning and modifiers |
| Voxel remesh | Rebuilding a mesh as even quads from a voxel grid |
| Weighted Normal | A modifier that points normals toward large faces for clean hard-surface shading |
