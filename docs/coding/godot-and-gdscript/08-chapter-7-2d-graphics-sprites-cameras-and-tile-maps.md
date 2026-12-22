# Chapter 7: 2D graphics: sprites, cameras and tile maps


This chapter covers how a 2D game looks: importing images, drawing them with `Sprite2D`, the coordinate system, making the game fit any window, following the action with `Camera2D`, building levels from tiles with `TileSet` and `TileMapLayer`, and parallax backgrounds. It ends with a generated, scrolling tile world you can dig through with the mouse.

## 7.1 Importing images

Copy PNG, WebP, JPEG or SVG files into your project folder (or drag them onto the FileSystem dock) and Godot imports them automatically, creating a `.import` file beside each. Select an image and open the **Import** dock (next to the Scene dock) to change how it is imported, then click **Reimport**.

The setting that matters most for 2D is **texture filtering**, which decides how an image looks when scaled:

- **Linear** (the default) blends neighbouring pixels. Good for smooth, high-resolution art.
- **Nearest** keeps hard pixel edges. Essential for pixel art, which otherwise looks blurred.

Filtering is a property of the node that draws the image, not of the image file. Set it for the whole project in **Project Settings > Rendering > Textures > Canvas Textures > Default Texture Filter**, or per node with the `texture_filter` property, which children inherit.

If you need art to practise with, Kenney (kenney.nl) publishes large free asset packs under the CC0 licence, which allows any use without credit.

## 7.2 Sprite2D

`Sprite2D` draws one texture. Its main properties:

| Property | Effect |
| --- | --- |
| `texture` | The image to draw |
| `centered`, `offset` | Whether the image is centred on the node’s position, and an extra offset; set the offset so a character’s feet sit on its origin |
| `flip_h`, `flip_v` | Mirror the image, for example to face left |
| `hframes`, `vframes`, `frame` | Treat the texture as a grid of frames (a sprite sheet) and show one |
| `region_enabled`, `region_rect` | Draw only a rectangle of the texture |
| `modulate`, `self_modulate` | Tint the sprite (and its children, for `modulate`); setting alpha below 1 fades it |

Two inherited properties control what is drawn in front. `z_index` overrides tree order: higher values draw on top, whatever their place in the tree. `y_sort_enabled` on a parent node draws its children in order of their y position, so a character standing lower on the screen appears in front of one standing higher, the standard trick for top-down games.

## 7.3 Coordinates and transforms

In 2D, the origin is the top-left of the world, x grows to the right and **y grows downwards**. Units are pixels. Angles are in radians, measured clockwise because y points down; `rotation_degrees` is available when degrees are easier.

Every `Node2D` has a local transform (`position`, `rotation`, `scale`, `skew`) relative to its parent, and a global transform relative to the world. Use the global versions when comparing nodes that have different parents:

```gdscript
# Fragment
var distance := global_position.distance_to(enemy.global_position)
var direction := global_position.direction_to(enemy.global_position)
look_at(enemy.global_position)  # rotate this node to face the enemy
var point_in_my_space := to_local(enemy.global_position)
```

## 7.4 Fitting the window

The **viewport size** in **Project Settings > Display > Window > Size** (1152 by 648 by default) is the size of the game world the camera shows. When the player resizes the window or plays full screen on a different monitor, the **stretch** settings decide what happens:

| Setting | Values | Effect |
| --- | --- | --- |
| Stretch Mode | `disabled` (default), `canvas_items`, `viewport` | `disabled` shows more or less of the world as the window changes; `canvas_items` scales everything smoothly; `viewport` renders at the base size and scales the result, keeping pixels crisp |
| Stretch Aspect | `keep` (default), `expand`, `keep_width`, `keep_height`, `ignore` | `keep` adds black bars to preserve the aspect ratio; `expand` shows extra world instead |
| Stretch Scale Mode | `fractional` (default), `integer` | `integer` only scales by whole numbers, avoiding uneven pixels in pixel art |

For most 2D games choose **canvas\_items** and **expand**. For pixel art, use a small viewport (for example 384 by 216), **viewport** mode, **integer** scale mode and **Nearest** filtering.

## 7.5 Camera2D

Without a camera, the screen shows the world from the origin. Add a `Camera2D` as a child of the player and it follows the player, because it inherits its parent’s position. The first enabled camera in the tree becomes current; call `make_current()` to switch cameras. Useful properties:

| Property | Effect |
| --- | --- |
| `zoom` | `Vector2(2, 2)` shows the world twice as large; `Vector2(0.5, 0.5)` zooms out |
| `position_smoothing_enabled`, `position_smoothing_speed` | The camera eases after its target instead of locking to it |
| `limit_left`, `limit_top`, `limit_right`, `limit_bottom` | World coordinates the view will not pass, so the camera stops at the level’s edges |
| `drag_horizontal_enabled`, `drag_vertical_enabled` and the margins | A dead zone in which the target can move without the camera following |
| `offset` | Shifts the view without moving the camera node; ideal for screen shake |

A simple screen shake adds a random offset that fades out:

```gdscript
extends Camera2D

var _shake_strength: float = 0.0


func shake(strength: float) -> void:
	_shake_strength = maxf(_shake_strength, strength)


func _process(delta: float) -> void:
	if _shake_strength > 0.0:
		offset = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * _shake_strength
		_shake_strength = move_toward(_shake_strength, 0.0, 30.0 * delta)
	else:
		offset = Vector2.ZERO
```

## 7.6 Tile maps: TileSet and TileMapLayer

Most 2D levels are built from a grid of small, reusable images called **tiles**. Godot splits this into two parts:

- A **`TileSet`** resource describes the tiles: which images they come from, their size, and extra data such as collision shapes, terrain rules and your own custom data.
- A **`TileMapLayer`** node paints a grid using one `TileSet`. Use several layers for background, ground, decoration and so on.

`TileMapLayer` replaced the older multi-layer `TileMap` node in Godot 4.3. `TileMap` still works but is deprecated; use `TileMapLayer` in new projects, and convert old maps with the extract option in the old node’s TileMap panel, which splits each layer into its own `TileMapLayer`.

**Creating a tile set.** Add a `TileMapLayer` to your scene. In the Inspector, set **Tile Set** to **New TileSet** and set its **Tile Size** (16 by 16 by default). The **TileSet** panel opens at the bottom of the editor. Drag your tile sheet image into its left column; Godot offers to create tiles automatically for every non-transparent region, which is usually right. The image becomes an **atlas source** with an ID (0 for the first) and each tile has **atlas coordinates**: its column and row in the sheet.

**Painting.** Switch the bottom panel to **TileMap**, pick a tile, and paint in the 2D viewport. The toolbar offers paint, line, rectangle, bucket fill, picker and eraser tools. Right-click erases.

**Collision.** In the TileSet’s Inspector properties, add a **Physics Layer**. Then, in the TileSet panel’s **Paint** mode, choose that physics layer and click tiles to give them a full-square collision shape, or switch to **Select** mode to draw custom polygons. Bodies will now collide with those tiles (Chapter 8). Since Godot 4.5, `TileMapLayer` merges neighbouring tiles’ collision shapes into larger ones, which keeps physics fast and stops characters snagging on the seams between tiles.

**Terrains.** Rather than choosing each corner and edge tile by hand, define a **terrain set** in the TileSet, mark which part of each tile belongs to which terrain (a process called peering), and paint with the terrain tool. Godot picks the right tile to make grass meet dirt cleanly. Terrains take some setup; the official manual’s *Using TileSets* page walks through it.

**Custom data.** Add a **Custom Data Layer** to the TileSet, for example `damage` of type `int`, and give lava tiles the value 5. Code can then read it:

```gdscript
# Fragment: checking the tile under a world position
var cell := ground.local_to_map(ground.to_local(player.global_position))
var data := ground.get_cell_tile_data(cell)
if data != null and data.get_custom_data("damage") > 0:
	player.take_damage(data.get_custom_data("damage"))
```

**Tiles from code.** `set_cell(coords, source_id, atlas_coords)` places a tile, `erase_cell(coords)` removes one, `get_cell_source_id(coords)` returns -1 for an empty cell, and `local_to_map()` and `map_to_local()` convert between pixels and grid coordinates. The worked example uses them.

## 7.7 Parallax backgrounds

In a side-scroller, distant hills should move more slowly than the foreground. The `Parallax2D` node (Godot 4.3 and later) does this. Put background sprites under a `Parallax2D` and set its `scroll_scale`: `Vector2(0.2, 1)` makes it scroll horizontally at a fifth of the camera’s speed. Set `repeat_size` to the image’s width to tile it endlessly, and `autoscroll` to make clouds drift on their own.

## 7.8 Drawing with code

For simple shapes, debug overlays or effects, any `CanvasItem` can draw directly by overriding `_draw()`:

```gdscript
extends Node2D

@export var radius: float = 40.0
@export var color: Color = Color.ORANGE


func _draw() -> void:
	draw_circle(Vector2.ZERO, radius, color)
	draw_line(Vector2.ZERO, Vector2(radius, 0), Color.BLACK, 2.0)
	draw_rect(Rect2(-radius, radius + 8, radius * 2, 6), Color.GREEN)
```

Godot caches what `_draw()` draws. If the drawing should change, call `queue_redraw()` and Godot calls `_draw()` again before the next frame.

## 7.9 Worked example: a generated tile world

This example generates an 80 by 50 tile cave, lets the top-down mover from Chapter 6 explore it with a following camera, and lets you dig through rock by clicking.

**Art.** You need a tile sheet with two 16 by 16 tiles side by side: a floor tile on the left and a rock tile on the right, saved as `res://art/tiles.png` (32 by 16 pixels). Draw two coloured squares in any paint program if you have nothing else. Set **Default Texture Filter** to **Nearest** if your tiles are pixel art.

**Scene.** Build `res://world/world.tscn`:

```text
World (Node2D)                world.gd
├── Ground (TileMapLayer)     new TileSet, tile size 16x16, atlas source 0 = tiles.png
└── Mover (Node2D)            mover.gd from Chapter 6, position (640, 400)
    ├── Sprite2D              icon.svg, scale (0.15, 0.15)
    └── Camera2D              Position Smoothing enabled, zoom (2, 2)
```

In `mover.gd`, delete the line that clamps the position to the screen, since the world is now larger than the screen.

`res://world/world.gd`:

```gdscript
extends Node2D

const SOURCE_ID: int = 0
const FLOOR_TILE := Vector2i(0, 0)
const ROCK_TILE := Vector2i(1, 0)

@export var map_size: Vector2i = Vector2i(80, 50)
@export_range(0.0, 1.0, 0.01) var rock_chance: float = 0.12

@onready var ground: TileMapLayer = $Ground
@onready var camera: Camera2D = $Mover/Camera2D


func _ready() -> void:
	generate()
	fit_camera_to_map()


func generate() -> void:
	ground.clear()
	for x in map_size.x:
		for y in map_size.y:
			var cell := Vector2i(x, y)
			var tile := ROCK_TILE if _is_border(cell) or randf() < rock_chance else FLOOR_TILE
			ground.set_cell(cell, SOURCE_ID, tile)


func fit_camera_to_map() -> void:
	var used := ground.get_used_rect()
	var tile_size := ground.tile_set.tile_size
	camera.limit_left = used.position.x * tile_size.x
	camera.limit_top = used.position.y * tile_size.y
	camera.limit_right = used.end.x * tile_size.x
	camera.limit_bottom = used.end.y * tile_size.y


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var cell := ground.local_to_map(ground.get_local_mouse_position())
		if ground.get_cell_atlas_coords(cell) == ROCK_TILE and not _is_border(cell):
			ground.set_cell(cell, SOURCE_ID, FLOOR_TILE)


func _is_border(cell: Vector2i) -> bool:
	return cell.x == 0 or cell.y == 0 or cell.x == map_size.x - 1 or cell.y == map_size.y - 1
```

Run it. The camera follows the mover, eases behind it, and stops at the edges of the map instead of showing empty space. Clicking a rock tile turns it into floor; the border cannot be dug.

Points to notice:

- `get_local_mouse_position()` gives the mouse position in the tile map’s own coordinates, already accounting for the camera’s position and zoom, so `local_to_map()` turns it straight into a cell.
- The camera limits are in pixels, so the grid rectangle from `get_used_rect()` is multiplied by the tile size. `Rect2i.end` is the corner just past the last cell.
- The mover still walks through rock, because it is a plain `Node2D` and the tiles have no collision yet. Chapter 8 gives the tile set a physics layer and replaces the mover with a `CharacterBody2D` so walls are solid.

## Common mistakes

- **Blurry pixel art.** Set the texture filter to **Nearest**, project-wide or on the nodes.
- **Assuming y points up.** In Godot 2D it points down; `Vector2.UP` is `(0, -1)`.
- **Mixing local and global positions.** Compare `global_position` values when nodes have different parents.
- **Using the deprecated `TileMap` node** from older tutorials. Use one `TileMapLayer` per layer.
- **Camera limits in tiles instead of pixels.** Multiply by the tile size.
- **Forgetting `queue_redraw()`** after changing what `_draw()` should show.

## Summary

- Godot imports images automatically; filtering (Linear or Nearest) is set on the drawing node or project-wide.
- `Sprite2D` draws textures, with flipping, sprite-sheet frames, regions and tinting; `z_index` and Y-sort control drawing order.
- 2D uses pixels with y pointing down; local transforms are relative to the parent, global ones to the world.
- Stretch mode and aspect decide how the game fits different windows; pixel art wants viewport mode with integer scaling.
- `Camera2D` follows its parent, with smoothing, limits, drag margins, zoom and an offset for shake.
- A `TileSet` describes tiles and their collision, terrain and custom data; `TileMapLayer` paints them, by hand or with `set_cell()`.
- `Parallax2D` scrolls backgrounds at a fraction of camera speed; `_draw()` draws shapes from code.

## Exercises

1. You are making a pixel-art game with 16-pixel tiles that should show about 24 by 13.5 tiles on screen. What viewport size and stretch settings would you choose?
2. Change the world generator so that, instead of scattered single rocks, it carves the cave with a **random walk**: start with all rock, then move a digger from the centre in random directions for 3,000 steps, turning each cell it visits into floor.
3. Add right-click to the world to place rock on a floor cell, but refuse if the cell is under the mover.
4. Add a `Parallax2D` background behind the tile map that scrolls at 30 percent of the camera’s speed and repeats horizontally.
5. Make the camera shake from Section 7.5 trigger each time the player digs a rock, with a strength of 4 pixels.
6. A level designer complains that collision feels “bumpy” when a character slides along a floor made of many square tiles in an old Godot 4.2 project. What changed in Godot 4.5 that addresses this?
