# Chapter 2: Scenes, objects and data-blocks


Every thing in a Blender file is a **data-block**: an object, a mesh, a material, an image, an action, a camera, a world. Data-blocks link to each other by reference. An **object** is a data-block that places something in the scene, with a location, rotation and scale; the thing itself, such as a mesh, lives in a separate data-block that several objects can share. Once you understand this split, linked duplicates, instancing, the Outliner, "apply scale" and the Python API all make sense.

## 2.1 Objects and their data

Select the default cube and look at the Properties editor. The orange square tab is the **Object** tab: name, transform, parent, visibility. The green triangle tab is the **Object Data** tab, here the mesh: vertex groups, UV maps, shape keys, attributes. The cube object is named "Cube" and its mesh is also named "Cube", but they are two data-blocks and you can rename them separately.

Object types include:

| Object type | Data-block it uses | Game use |
| --- | --- | --- |
| Mesh | Mesh | Everything you can see |
| Armature | Armature | Skeletons for skinned characters |
| Empty | none | Pivots, sockets, markers, parents |
| Camera, Light | Camera, Light | Renders, cut scenes, baking light |
| Curve | Curve | Paths, cables, bevelled pipes |

An Empty has no data at all. Game developers use empties as attachment points: a muzzle position on a gun, a socket for a hat, a spawn marker. They export to glTF as plain nodes your engine can find by name.

## 2.2 Shared data: duplicates and instances

**Shift+D** duplicates an object and its mesh: two independent objects. **Alt+D** makes a **linked duplicate**: a new object that uses the same mesh. Edit one and the other changes too. The Object Data tab shows a number beside the mesh name when more than one user shares it; click the number to make that object's copy single-user.

Linked duplicates are how you should place repeated props, such as a crate used fifty times in a level. The file stores one mesh, and a glTF export writes one mesh that all fifty nodes reference, which the engine can draw with instancing.

## 2.3 Collections and the Outliner

**Collections** group objects, like folders, except that one object can be in several collections. Every scene has a root collection, the **Scene Collection**, and you create others with **M** (move to collection) or in the Outliner. Each collection has checkboxes to exclude it from the view layer, hide it in the viewport and disable it in renders. Use collections to separate what ships from what does not: a `Game` collection for exported assets, a `Work` collection for high-poly sources and reference images.

In the Outliner, filter by type and search by name when a scene grows. Click the small icons to toggle visibility and selectability per object. Right-click gives you delete, rename and select-hierarchy commands.

## 2.4 Transforms, parents and origins

Every object has a **location**, **rotation** and **scale**, stored relative to its parent, and an **origin**, the orange dot that is the pivot for those transforms. Together they make the object's **matrix**. The mesh's vertices are stored relative to the origin, in the object's own local space.

**Ctrl+P** parents the selected objects to the active one. Children then move, rotate and scale with the parent. A parent's scale also scales its children, which is why a lid placed half a metre above a crate that is scaled 2 on Z ends up a metre above it.

The origin matters for games: the engine rotates and places the object around it. Put a door's origin on its hinge, a character's between its feet on the floor, a weapon's on its grip. Use **Object > Set Origin** to move it to the 3D cursor, the geometry's centre or the bounds' centre. **Shift+S** snaps the 3D cursor to the selection or the world origin first.

## 2.5 Applying transforms

The most common game-asset bug is an unapplied scale. Scaling an object in Object Mode leaves its mesh unchanged and records the scale on the object. The object looks right, but tools that work on the mesh, such as Bevel, Solidify, UV unwrapping and physics, see the unscaled size, and some exporters and engines handle non-uniform scale badly with skinning.

**Ctrl+A > Scale** (or **All Transforms**) bakes the object's scale into the mesh vertices and resets scale to 1. Do it before you add modifiers, before you rig, and before you export. The one case where you must not is a linked duplicate whose mesh is shared, because applying would change every other user; Blender warns you and asks to make the data single-user first.

## 2.6 The same ideas in Python

This script builds a mesh from raw vertex and face lists, uses it for two objects, parents an empty, and applies a scale by hand. Read the comments, then compare each step with what you did with the mouse.

```python
# file: scene_data.py
import bpy
from mathutils import Vector

def reset_scene():
    """Remove every object, mesh and collection we might have made before."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)

reset_scene()
scene = bpy.context.scene

# 1. One mesh data-block: a unit cube built from raw vertex and face lists.
verts = [(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
mesh = bpy.data.meshes.new("CrateMesh")
mesh.from_pydata(verts, [], faces)

# 2. Two objects sharing that mesh (a "linked duplicate", Alt+D in the UI).
props = bpy.data.collections.new("Props")
scene.collection.children.link(props)
crate_a = bpy.data.objects.new("Crate_A", mesh)
crate_b = bpy.data.objects.new("Crate_B", mesh)
for ob in (crate_a, crate_b):
    props.objects.link(ob)
crate_b.location = (2.0, 0.0, 0.0)
crate_b.scale = (1.0, 1.0, 2.0)
print("Mesh users:", mesh.users, "| objects using it:",
      sorted(o.name for o in bpy.data.objects if o.data == mesh))

# 3. Parenting: a lid that follows Crate_B.
lid = bpy.data.objects.new("Lid", None)          # an Empty has no data
props.objects.link(lid)
lid.parent = crate_b
lid.location = (0.0, 0.0, 0.5)                    # in the parent's space
bpy.context.view_layer.update()                   # refresh matrix_world
print("Lid local Z:", lid.location.z, "| world Z:", round(lid.matrix_world.translation.z, 3))

# 4. Object scale versus mesh size: dimensions include the object scale.
print("Crate_B dimensions:", tuple(round(d, 3) for d in crate_b.dimensions))
print("Crate_B scale:     ", tuple(crate_b.scale))

# 5. "Apply scale" by hand: bake the scale into a *copy* of the mesh.
crate_b.data = mesh.copy()                        # give B its own mesh first
crate_b.data.transform(crate_b.matrix_basis.to_3x3().to_4x4())
crate_b.scale = (1.0, 1.0, 1.0)
print("After apply -> scale:", tuple(crate_b.scale),
      "dimensions:", tuple(round(d, 3) for d in crate_b.dimensions))
print("Shared mesh users now:", mesh.users)

# 6. Every property has a data path you can resolve from its ID.
vert = crate_b.data.vertices[7]
path = vert.path_from_id("co")
print("Data path:", repr(path), "->", tuple(crate_b.data.path_resolve(path)))
```

Output:

```text
Mesh users: 2 | objects using it: ['Crate_A', 'Crate_B']
Lid local Z: 0.5 | world Z: 1.0
Crate_B dimensions: (1.0, 1.0, 2.0)
Crate_B scale:      (1.0, 1.0, 2.0)
After apply -> scale: (1.0, 1.0, 1.0) dimensions: (1.0, 1.0, 2.0)
Shared mesh users now: 1
Data path: 'vertices[7].co' -> (0.5, 0.5, 1.0)
```

Notice four things in that output:

1. `mesh.users` is 2 because two objects reference one mesh.
2. The lid's world Z is 1.0 although its local Z is 0.5, because its parent's Z scale is 2.
3. Applying the scale left the dimensions at 2 m but reset scale to 1, and Crate_B now has its own mesh, so the shared mesh has one user left.
4. Every property has a **data path**, a string such as `vertices[7].co`, relative to the data-block that owns it. Drivers, animation and the API all address properties this way. Chapter 13 returns to it.

When you write scripts, prefer `bpy.data` and object properties, as here, over calling operators such as `bpy.ops.object.transform_apply`. Operators work on the current selection and context, exactly like the user's clicks, which makes them fragile in scripts. Chapter 13 explains when each is the right choice.

## 2.7 Running project: set up the Walker file

Start the Walker project with a clean file:

1. **File > New > General**, then delete the default cube, light and camera (select all with A, then X).
2. In **Scene > Units** check Metric and unit scale 1.0.
3. Create two collections, `Walker` and `Reference`. Put a 1.8 m tall box in `Reference` as a size guide for a person, and disable it in renders.
4. Save as `walker.blend` in a new project folder. The scripts in this book read and write their files in the current folder, so keep everything for the project there.

## 2.8 Snapping, pivot points and transform orientations

Precise placement needs three settings in the viewport header.

**Snapping** (the magnet icon, or hold **Ctrl** while transforming) snaps to the grid, to vertices, edges, faces or volume, depending on the **Snap To** menu. For placing one part on another, choose **Face Project** and turn on **Align Rotation to Target**: a bolt dragged across a curved surface then sits flush and upright on it.

**Pivot point** (the period pie) decides what objects rotate and scale around: the **Median Point** of the selection, each object's **Individual Origins**, the **3D Cursor**, the **Active Element** or the **Bounding Box Center**. Scaling a row of crates with Individual Origins grows each crate in place; with Median Point they also spread apart.

**Transform orientation** (the axes menu) decides what X, Y and Z mean while transforming: **Global** (the world), **Local** (the object's own axes), **Normal** (the face or vertex normal in Edit Mode), **View** or **Cursor**. Pressing an axis key twice switches to the orientation set here; pressing **G Z Z** in Normal orientation moves a face along its own normal.

The **3D cursor**, the red-and-white circle, is where new objects appear and a possible pivot. **Shift+right-click** places it; **Shift+S** snaps it to the selection, the grid or the world origin; **Shift+C** resets it to the origin and frames everything.

## 2.9 Naming and organising game assets

Engines show your Blender names to everyone on the team, and scripts look objects up by name, so pick a convention and keep to it. One that works:

| Item | Convention | Example |
| --- | --- | --- |
| Asset collection | The asset's name | `Walker` |
| Render mesh | Asset name, then LOD | `Walker_LOD0` |
| Armature | Asset name + `Rig` | `WalkerRig` |
| Bones | Lower case, `.L` and `.R` suffixes | `thigh.L` |
| Sockets (empties) | `socket_` + purpose | `socket_muzzle.L` |
| Collision | Engine suffix or prefix | `torso-col` (Godot), `UCX_Torso` (Unreal) |
| Materials | `M_` + asset + surface | `M_Walker_Paint` |
| Textures | Asset, surface, map | `Walker_BaseColor.png` |
| Actions | Verb or state, title case | `Walk`, `Idle`, `Fire` |

Rename quickly with **F2** over an object, or rename many at once with **Edit > Batch Rename** (Ctrl+F2), which can find and replace, add prefixes and change case for all selected objects or data.

## 2.10 Common mistakes with objects and data

| Mistake | What you see | Fix |
| --- | --- | --- |
| Editing a linked duplicate by accident | Several props change at once | Object Data tab: click the user count to make single-user |
| Scaling in Object Mode, then bevelling | Bevel uneven or tiny on one axis | Apply scale first |
| Parenting with Ctrl+P after moving the child | Child jumps when the parent is cleared | Use **Clear Parent and Keep Transform** (Alt+P) |
| Origin far from the geometry | Object rotates around a distant point in the engine | Set Origin > Origin to Geometry, or to the 3D cursor where you placed it |
| Hidden objects exported | Stray helpers appear in the engine | Export selection only, or exclude a `Work` collection |

**Pro tip:** objects and data can be renamed in the Outliner by double-clicking, and the **Blender File** display mode of the Outliner lists every data-block in the file by type, including orphans, which is the quickest way to find out what is really inside a `.blend`.

## Exercises

1. **A row of instances.** Make a 1 m crate and use Alt+D to place nine linked duplicates in a 3 by 3 grid with 1.5 m spacing. Change the original's mesh in Edit Mode and confirm all ten change. Then write a short script that builds the same grid with `bpy.data.objects.new`, all sharing one mesh.
2. **Origins for gameplay.** Model a simple door, 1 m wide and 2 m tall, as a box. Put its origin on the hinge edge at floor level and test by rotating it 90 degrees on Z. Then do the same for a lever whose origin must be at its base.
3. **Orphans.** Data-blocks with zero users are called orphans and are not saved. Write a script that creates an unused mesh and an unused material, lists every data-block with zero users across meshes, materials, images, actions, armatures and node groups, then purges them. Which built-in function does the purge for you?
4. **Snap a socket.** Add an Empty named `socket_muzzle.L` and snap it to the centre of the left gun barrel's front cap, using vertex snapping on the cap's vertices with the pivot at the median point. Parent it to the gun. What is its world location?
5. **Batch rename.** Select all of the Walker's parts and use Batch Rename to add the prefix `WLK_` to the object names but not the mesh names. Then undo it and explain when prefixes like this help in a large game project and when they get in the way.
