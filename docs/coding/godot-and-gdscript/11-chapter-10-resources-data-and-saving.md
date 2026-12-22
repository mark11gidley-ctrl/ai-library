# Chapter 10: Resources, data and saving


Nodes do things; **resources** hold data. This chapter explains how resources work and how to define your own, which is Godot’s best tool for game data such as items, enemy stats and level settings. It then covers where files may be written, the main save formats and their trade-offs, and finishes with a settings file and a versioned save system that the 2D game in Chapter 11 uses.

## 10.1 What a resource is

A **resource** is a data object: a texture, a sound, a font, a material, a scene (`PackedScene`), a theme, a collision shape. Resources extend `RefCounted`, so they free themselves when nothing uses them. They can be stored inside a scene file (a **built-in** resource) or in their own file: `.tres` for a readable text format, `.res` for a compact binary one.

Two properties of resources matter every day:

1. **Godot loads each resource file once.** Every `load("res://player/sword.tres")` returns the same object from a cache.
2. **Resources are shared, not copied.** If ten enemies use the same `ShaderMaterial` and one changes a shader parameter, all ten change.

Sharing is efficient but surprises people. When each instance needs its own copy, either tick **Local to Scene** in the resource’s Inspector (each scene instance then gets a copy when it loads), or call `duplicate()` in code:

```gdscript
# Fragment: give this enemy its own material before changing it
func _ready() -> void:
	$Sprite2D.material = $Sprite2D.material.duplicate()
	$Sprite2D.material.set_shader_parameter("flash_amount", 0.0)
```

## 10.2 Custom resources

You can define your own resource types with a script that extends `Resource`. Exported variables become editable fields:

```gdscript
class_name ItemData
extends Resource

enum Kind { CONSUMABLE, WEAPON, KEY }

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var icon: Texture2D
@export var kind: Kind = Kind.CONSUMABLE
@export_range(0, 9999) var price: int = 10
@export_range(1, 999) var max_stack: int = 99


func is_stackable() -> bool:
	return max_stack > 1
```

Now right-click in the FileSystem dock, choose **Create New > Resource**, pick `ItemData`, and save it as `res://items/potion.tres`. The Inspector shows your fields; fill them in. Make as many items as you like, each a small file that a designer can edit without touching code.

Nodes use them through exported variables:

```gdscript
class_name Pickup
extends Area2D

@export var item: ItemData
@export var quantity: int = 1


func _ready() -> void:
	$Sprite2D.texture = item.icon
```

Drop a `Pickup` into a level and drag `potion.tres` onto its **Item** field. Resources can contain other resources and typed arrays of them, so a `LootTable` resource can export `Array[ItemData]`, and an `EnemyData` resource can hold health, speed and a `LootTable`.

This pattern, often called **data-driven design**, separates what a thing is (the resource) from what it does (the node). It suits anything you will have many variants of: weapons, enemies, spells, dialogue lines, level definitions. It also suits the weapon hierarchy from Chapter 4, which would be easier to tune as resources than as hard-coded classes.

If your data is a big table that someone maintains in a spreadsheet, keep it as CSV or JSON instead and load it at startup; custom resources shine for data edited one item at a time in the editor.

## 10.3 Loading resources

`preload()` loads when the script loads and needs a constant path. `load()` loads when called and accepts any path. For large resources such as a whole level, both block the game until loading finishes, which can freeze the screen. `ResourceLoader` can load in the background instead, which is how loading screens work:

```gdscript
extends Control

@export_file("*.tscn") var scene_path: String

@onready var progress_bar: ProgressBar = $ProgressBar


func _ready() -> void:
	ResourceLoader.load_threaded_request(scene_path)


func _process(_delta: float) -> void:
	var progress: Array = []
	var status := ResourceLoader.load_threaded_get_status(scene_path, progress)
	if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		progress_bar.value = progress[0] * 100.0
	elif status == ResourceLoader.THREAD_LOAD_LOADED:
		var scene := ResourceLoader.load_threaded_get(scene_path) as PackedScene
		get_tree().change_scene_to_packed(scene)
	else:
		push_error("Could not load " + scene_path)
		set_process(false)
```

A parameter you deliberately do not use is named with a leading underscore, `_delta` here, which tells Godot not to warn about it.

## 10.4 Where files can be written

Two path prefixes matter:

- **`res://`** is the project folder. In an exported game it is packed inside the game’s files and is **read-only**. Never try to save there.
- **`user://`** is a writable folder for this game on the player’s machine. Save files, settings and logs go here.

By default `user://` is at `%APPDATA%\Godot\app_userdata\[project name]` on Windows, `~/Library/Application Support/Godot/app_userdata/[project name]` on macOS, and `~/.local/share/godot/app_userdata/[project name]` on Linux. Turn on **Project Settings > Application > Config > Use Custom User Dir** to drop the `Godot/app_userdata` part, which looks more professional in a shipped game. **Project > Open User Data Folder** opens it in your file manager, and `OS.get_user_data_dir()` returns the path.

## 10.5 Choosing a save format

Godot offers several ways to write data. They differ in readability, in whether they keep Godot types such as `Vector2`, and in safety:

| Format | API | Keeps Godot types | Readable | Safe to load from untrusted files | Best for |
| --- | --- | --- | --- | --- | --- |
| ConfigFile | `ConfigFile` | Yes | Yes (INI-like) | Use with care: its text format can describe objects | Settings |
| JSON | `JSON.stringify()`, `JSON.parse_string()` | No: numbers become floats, vectors need converting | Yes | Yes | Save games, data shared with other tools |
| Binary variant | `FileAccess.store_var()`, `get_var()` | Yes | No | Yes with the default `allow_objects = false` | Compact saves |
| Resource | `ResourceSaver.save()`, `load()` | Yes, including your custom resources | `.tres` is | **No** | Editor data, not player saves |

Three warnings sit behind that table.

**JSON loses types.** JSON has only one number type, so integers come back as floats (convert with `int()`), and a `Vector2` is written as a string unless you convert it. `JSON.from_native()` and `JSON.to_native()` convert Godot values to and from a JSON-friendly form that keeps their types, if you need that.

**Saving a custom resource is tempting but risky for player data.** `ResourceSaver.save(my_save_resource, "user://save.tres")` is one line, and loading it back gives you typed data. But a `.tres` or `.res` file can include or reference scripts, which run when the file is loaded. Players share save files, and a tampered one could then run code on someone’s machine. Use resources for data you ship with the game, and JSON or `store_var()` for files players can swap. ConfigFile is ideal for a player's own settings, which nobody else hands them.

**Never enable object deserialisation for untrusted data.** `get_var(true)` and `JSON.to_native(data, true)` can recreate objects with code in them. Leave those arguments at their defaults.

Godot can encrypt files with `FileAccess.open_encrypted_with_pass()`. Encryption slows down casual editing, but the key ships inside the game, so do not rely on it to stop a determined player.

## 10.6 Worked example, part 1: a settings file

Chapter 9’s volume sliders forget their values when the game closes. This autoload saves and restores settings with `ConfigFile`. Save it as `res://autoload/settings.gd` and register it as the autoload `Settings`, placed above `Audio` in the autoload list so it loads first:

```gdscript
extends Node

const PATH: String = "user://settings.cfg"

var music_volume: float = 0.8
var sfx_volume: float = 0.8
var fullscreen: bool = false


func _ready() -> void:
	load_settings()
	apply()


func load_settings() -> void:
	var config := ConfigFile.new()
	if config.load(PATH) != OK:
		return  # No file yet (first run): keep the defaults.
	music_volume = config.get_value("audio", "music_volume", music_volume)
	sfx_volume = config.get_value("audio", "sfx_volume", sfx_volume)
	fullscreen = config.get_value("video", "fullscreen", fullscreen)


func save_settings() -> void:
	var config := ConfigFile.new()
	config.set_value("audio", "music_volume", music_volume)
	config.set_value("audio", "sfx_volume", sfx_volume)
	config.set_value("video", "fullscreen", fullscreen)
	var error := config.save(PATH)
	if error != OK:
		push_error("Could not save settings: " + error_string(error))


func apply() -> void:
	_set_bus_volume("Music", music_volume)
	_set_bus_volume("SFX", sfx_volume)
	get_window().mode = Window.MODE_FULLSCREEN if fullscreen else Window.MODE_WINDOWED


func _set_bus_volume(bus_name: String, value: float) -> void:
	var index := AudioServer.get_bus_index(bus_name)
	AudioServer.set_bus_volume_linear(index, value)
	AudioServer.set_bus_mute(index, is_zero_approx(value))
```

The file it writes is plain text:

```text
[audio]

music_volume=0.8
sfx_volume=0.55

[video]

fullscreen=false
```

To connect it to the menu from Chapter 9, change the menu’s volume handler to update `Settings` and save:

```gdscript
# Fragment: replaces _on_volume_changed() in main_menu.gd
func _on_volume_changed(value: float, bus_name: String) -> void:
	if bus_name == "Music":
		Settings.music_volume = value
	else:
		Settings.sfx_volume = value
		Audio.play_click()
	Settings.apply()
	Settings.save_settings()
```

Every call to `get_value()` passes the current value as its default, so a settings file from an older version of the game, missing a newer key, still loads cleanly.

## 10.7 Worked example, part 2: a versioned save game

A save game should store the **state** of the game, not its scenes: which levels are unlocked, best times, collected totals, the player’s inventory. The game rebuilds scenes from that state. This keeps saves small, readable and independent of how you restructure scenes later.

Save this as `res://autoload/save_manager.gd` and register it as `SaveManager`:

```gdscript
extends Node

const SAVE_PATH: String = "user://save.json"
const SAVE_VERSION: int = 1

var unlocked_level: int = 1
var total_coins: int = 0
var best_times: Dictionary[String, float] = {}


func _ready() -> void:
	load_game()


func record_level_complete(level_number: int, level_id: String, time_seconds: float, coins: int) -> void:
	unlocked_level = maxi(unlocked_level, level_number + 1)
	total_coins += coins
	if not best_times.has(level_id) or time_seconds < best_times[level_id]:
		best_times[level_id] = time_seconds
	save_game()


func save_game() -> void:
	var data := {
		"version": SAVE_VERSION,
		"unlocked_level": unlocked_level,
		"total_coins": total_coins,
		"best_times": best_times,
	}
	# Write to a temporary file first, so a crash mid-write cannot destroy the old save.
	var temp_path := SAVE_PATH + ".tmp"
	var file := FileAccess.open(temp_path, FileAccess.WRITE)
	if file == null:
		push_error("Could not save: " + error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	DirAccess.rename_absolute(temp_path, SAVE_PATH)


func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(parsed) != TYPE_DICTIONARY:
		push_warning("Save file is damaged; starting a new game.")
		return
	var data: Dictionary = parsed
	var version := int(data.get("version", 0))
	if version > SAVE_VERSION:
		push_warning("Save file is from a newer version of the game; ignoring it.")
		return
	unlocked_level = int(data.get("unlocked_level", 1))
	total_coins = int(data.get("total_coins", 0))
	best_times.clear()
	var times: Dictionary = data.get("best_times", {})
	for level_id in times:
		best_times[str(level_id)] = float(times[level_id])


func delete_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(SAVE_PATH)
	unlocked_level = 1
	total_coins = 0
	best_times.clear()
```

A save file looks like this:

```json
{
	"best_times": {
		"level_1": 41.3
	},
	"total_coins": 17,
	"unlocked_level": 2,
	"version": 1
}
```

`stringify()` sorts keys alphabetically by default, and the `"\t"` argument indents the output for readability. JSON has only one number type, so when the file is read back every number, `17` included, arrives as a float, which is why `load_game()` converts with `int()` and `float()`.

The design choices are deliberate:

- **A version number.** When a later update changes the save layout (say, `best_times` gains a coin count per level), `load_game()` can read `version`, convert old data, and carry on, instead of crashing or wiping players’ progress.
- **Defaults everywhere.** `data.get(key, default)` means a missing field never crashes the load.
- **Validation.** A file that does not parse to a dictionary, whether truncated, hand-edited or corrupted, is reported and ignored rather than trusted.
- **Atomic writes.** Writing to a temporary file and renaming it over the old one means that a crash or power cut during the write leaves the previous save intact. `rename_absolute()` replaces an existing destination file.
- **No objects.** JSON cannot carry code, so a shared or tampered save file can at worst contain wrong numbers.

Call `SaveManager.record_level_complete(1, "level_1", 41.3, 12)` when a level ends, and read `SaveManager.unlocked_level` in a level select menu. Chapter 11 does both.

## Common mistakes

- **Saving to `res://`.** It works in the editor and fails in exported games. Use `user://`.
- **Changing a shared resource** and affecting every user of it. Use **Local to Scene** or `duplicate()`.
- **Loading player-supplied `.tres` or `.res` files.** They can run scripts. Use JSON, ConfigFile or `store_var()` for player data.
- **Expecting integers back from JSON.** Convert with `int()`.
- **No version field.** The first update that changes your save layout will break existing saves.
- **Assuming a file opened.** `FileAccess.open()` returns `null` on failure; check it and report `FileAccess.get_open_error()`.
- **Loading a big level with `load()` in the middle of play.** Use threaded loading behind a loading screen.

## Summary

- Resources are cached, shared, reference-counted data objects stored in scenes or in `.tres` and `.res` files.
- Custom resources (`extends Resource` with exports) make data-driven design easy: one file per item, enemy or level, edited in the Inspector.
- `ResourceLoader.load_threaded_request()` loads in the background for loading screens.
- `res://` is read-only once exported; write to `user://`.
- ConfigFile suits settings; JSON or `store_var()` suit save games; resources suit shipped data but are unsafe for player files.
- Good save systems store state, carry a version, validate input, use defaults, and write atomically.

## Exercises

1. Create an `EnemyData` resource with `display_name`, `max_health`, `speed`, `damage` and a `sprite` texture, make two enemy files from it, and write an enemy script that reads all its values from an exported `EnemyData`.
2. Two enemies share a `ShaderMaterial`. When one is hit it flashes white, and so does the other. Give two different fixes.
3. Extend `Settings` with a `fullscreen` checkbox in the options menu that updates and saves the setting.
4. Version 2 of your game stores `best_times` as a dictionary of `{"time": float, "coins": int}` per level. Write the part of `load_game()` that converts a version 1 file to the new layout.
5. Rewrite `save_game()` and `load_game()` to use `store_var()` and `get_var()` instead of JSON. What do you gain and lose?
6. Explain to a teammate, in two or three sentences, why loading `user://save.tres` written by `ResourceSaver` is a security risk while loading `user://save.json` is not.
