# Chapter 9: User interface and audio


Godot’s editor is itself built from Godot’s UI nodes, which tells you how capable they are. This chapter covers `Control` nodes, layout with anchors and containers, the common widgets, themes, keyboard and controller navigation, and putting a HUD over the game. The second half covers sound: importing audio, the three player nodes, randomised effects, and audio buses for mixing and volume settings. The worked example is a main menu with working volume sliders.

## 9.1 Control nodes and layout

Every UI element extends `Control`. A control occupies a rectangle, and its position and size come from **anchors** and **offsets**:

- **Anchors** attach each edge of the control to a fraction of its parent’s rectangle: 0 is the parent’s left or top edge, 1 its right or bottom edge.
- **Offsets** are pixel distances from those anchor points.

A control anchored at `(1, 0)` on both left and right edges, with negative offsets, stays pinned to the top-right corner however the window resizes. You rarely set anchors by hand: select a control and use the **Anchor Preset** menu in the 2D toolbar (shown as a small layout icon) to pick **Top Left**, **Center**, **Full Rect** and so on. In code, `set_anchors_preset(Control.PRESET_FULL_RECT)` does the same.

Three other properties decide how controls behave:

| Property | Effect |
| --- | --- |
| `custom_minimum_size` | The smallest size the control may take |
| `size_flags_horizontal`, `size_flags_vertical` | Inside a container, whether the control **fills** its cell and whether it **expands** to take spare space |
| `mouse_filter` | **Stop** (the default for most controls) consumes mouse events; **Pass** handles them and lets parents see them too; **Ignore** lets them through |

The mouse filter catches many beginners: a full-screen transparent `Control` used as a HUD root, left on **Stop**, swallows every click meant for the game. Set HUD containers that should not be clickable to **Ignore**.

## 9.2 Containers

Positioning every control by hand is tedious and breaks at other resolutions. **Containers** are controls that lay out their children automatically:

| Container | Arranges children |
| --- | --- |
| `VBoxContainer`, `HBoxContainer` | In a column or a row |
| `GridContainer` | In a grid with a set number of `columns` |
| `MarginContainer` | With padding around them (set in theme overrides) |
| `CenterContainer` | Centred at their minimum size |
| `PanelContainer` | On a background panel |
| `ScrollContainer` | In a scrollable area |
| `FlowContainer` | Wrapping onto new lines like text |
| `AspectRatioContainer`, `SplitContainer`, `TabContainer` | Keeping a ratio, side by side with a draggable divider, as tabs |

Inside a container, a child’s own position and anchors are ignored; only its minimum size and size flags matter. Nest containers to build any layout: a menu is usually a `CenterContainer` holding a `VBoxContainer` of buttons. The gap between children is a theme constant called `separation`, which you can override per container under **Theme Overrides > Constants** in the Inspector.

## 9.3 Common controls

| Control | Purpose | Key members |
| --- | --- | --- |
| `Label` | Plain text | `text`, `horizontal_alignment`, `autowrap_mode` |
| `RichTextLabel` | Formatted text with BBCode such as `[b]bold[/b]` and `[color=red]` | `bbcode_enabled`, `text`, `visible_ratio` for typewriter effects |
| `Button` | Clickable button with text and an optional icon | `pressed` signal, `disabled`, `toggle_mode` |
| `TextureButton` | Button drawn with images | `texture_normal`, `texture_pressed`, `texture_hover` |
| `CheckBox`, `CheckButton` | On and off toggles | `button_pressed`, `toggled(on)` signal |
| `HSlider`, `VSlider`, `SpinBox` | Choosing a number | `min_value`, `max_value`, `step`, `value`, `value_changed` signal |
| `ProgressBar`, `TextureProgressBar` | Health bars, loading bars | `value`, `max_value` |
| `LineEdit`, `TextEdit` | Single-line and multi-line text input | `text`, `text_submitted` signal |
| `OptionButton` | Drop-down list | `add_item()`, `item_selected(index)` signal |
| `TextureRect`, `NinePatchRect`, `Panel` | Images and backgrounds; a nine-patch stretches without distorting corners | `texture`, `stretch_mode` |

Godot 4.8 added automatic font sizing to `Label` and `RichTextLabel`, shrinking text between a minimum and maximum size to fit its box, which is useful for localised text of varying length.

## 9.4 Themes and fonts

A **theme** is a resource holding every visual setting for controls: fonts, colours, constants and **StyleBoxes** (backgrounds and borders). Assign a theme to a control’s `theme` property and it applies to that control and all its children; set it in **Project Settings > GUI > Theme > Custom** to apply it to the whole game.

To make one, create a **New Theme** resource and open it in the **Theme** editor at the bottom of the screen. Add the types you want to style (`Button`, `Label`, `PanelContainer`), then set their items. A `StyleBoxFlat` gives a rectangle with background colour, border and rounded corners, enough for a clean modern look without any images. **Theme type variations** let you define a style such as `TitleLabel`, based on `Label`, and pick it per control in the Inspector’s **Theme Type Variation** field.

For small changes to one control, use the Inspector’s **Theme Overrides** section instead of a full theme.

**Fonts.** Drop a TTF, OTF or WOFF font file into the project and use it as the theme’s default font or in an override. Godot renders fonts as multichannel signed distance fields if you enable that import option, which keeps text sharp at any scale. A `FontVariation` resource adds bold, spacing or OpenType features to an existing font.

**Sounds.** Since Godot 4.8 a theme can also hold sounds that play on UI events, such as a button press or a tab switch, so you can give a whole interface click sounds without code.

## 9.5 Focus and controller navigation

A game played with a keyboard or controller needs UI that can be navigated without a mouse. Controls with a **focus mode** of **All** can take keyboard focus; the focused control shows a highlight and responds to `ui_accept`. Arrow keys and the D-pad move focus between controls using the built-in `ui_up`, `ui_down`, `ui_left` and `ui_right` actions, and Godot picks the nearest control in each direction. When its guess is wrong, set the **Focus > Neighbor** properties by hand.

Nothing has focus until you give it some, so every menu should call `grab_focus()` on its first button when it opens.

## 9.6 A HUD over the game

Game UI usually lives under a `CanvasLayer`. A canvas layer draws on its own layer, unaffected by `Camera2D`, so the HUD stays still while the world scrolls. Higher `layer` values draw on top: the HUD might be layer 1 and a pause menu layer 2. For 3D games, the same `CanvasLayer` approach draws UI over the 3D view.

With the stretch mode set to `canvas_items` (Chapter 7), UI scales with the window. Design the UI at your base resolution and anchor elements to the corners and edges they belong to.

## 9.7 Translating your game

If you might translate the game, prepare early. Write UI text in your main language; Godot’s controls translate their `text` automatically when a translation is loaded, and `tr("KEY")` translates strings in code. Translations come from CSV files or gettext PO files added in **Project Settings > Localization**. Use the pseudolocalisation preview (in the editor since Godot 4.8) to spot text that will overflow when translated.

## 9.8 Importing audio

Godot imports three audio formats:

| Format | Best for | Notes |
| --- | --- | --- |
| WAV | Short sound effects | Uncompressed or lightly compressed; fastest to play; loop points set in the Import dock |
| Ogg Vorbis | Music and long ambience | Compressed; set **Loop** in the Import dock for music |
| MP3 | Music, when that is what you have | Compressed; loops supported |

Keep effects short and trimmed so they start the instant they are triggered. Sound effects can be found under free licences at sites such as freesound.org (check each file’s licence) and in Kenney’s audio packs.

## 9.9 Playing sounds

Three nodes play an `AudioStream` resource:

| Node | Sound is | Use for |
| --- | --- | --- |
| `AudioStreamPlayer` | Not positional: the same in both ears | Music, UI clicks, announcer voices |
| `AudioStreamPlayer2D` | Panned and attenuated by distance from the 2D camera’s centre | Explosions, footsteps and enemies in a 2D world |
| `AudioStreamPlayer3D` | Positioned in 3D relative to the listener (the current camera) | All world sounds in 3D games |

They share the important properties: `stream`, `volume_db` (decibels; 0 is unchanged, -6 is roughly half the perceived volume), `pitch_scale`, `autoplay`, `bus` and `max_polyphony` (how many copies of the sound may overlap; the default of 1 cuts off the previous play). Call `play()` to start, `stop()` to stop, and connect `finished` to react when a sound ends.

The same sound repeated identically sounds mechanical. Two cheap fixes: vary `pitch_scale` slightly at random before each play, or use an **AudioStreamRandomizer** resource as the stream, which picks among several variations and randomises pitch and volume within ranges you set.

A common mistake is putting the sound on a node that is about to be freed: an enemy’s death sound stops the instant the enemy is freed. Play it from a node that survives (the level, or an audio autoload), or hide the enemy and free it when the sound’s `finished` signal fires.

## 9.10 Audio buses

Every player sends its sound to a **bus**. Open the **Audio** panel at the bottom of the editor: there is one bus, **Master**, which goes to the speakers. Add buses (for example **Music** and **SFX**) that feed into Master, and set each player’s `bus` property. Now you can set each group’s volume separately, which is what a game’s settings menu needs, and add effects per bus: reverb for a cave, a low-pass filter to muffle everything while paused, a compressor on Master to stop loud moments clipping. The layout saves to `res://default_bus_layout.tres`.

In code, buses are addressed by index:

```gdscript
# Fragment
var music_bus := AudioServer.get_bus_index("Music")
AudioServer.set_bus_volume_db(music_bus, -10.0)
AudioServer.set_bus_volume_linear(music_bus, 0.5)   # 0.0 to 1.0, easier for sliders
AudioServer.set_bus_mute(music_bus, true)
```

Volume sliders should work in linear terms (0 to 1) and convert to decibels, because hearing is logarithmic: `set_bus_volume_linear()` does that conversion for you, as do the global functions `linear_to_db()` and `db_to_linear()`.

## 9.11 Worked example: a main menu with volume settings

This example builds a main menu with Start, Options and Quit buttons, an options panel with music and effects volume sliders, controller navigation, menu music and click sounds that play from an audio autoload.

**Assets and buses.** Add a short click sound as `res://audio/click.wav` and a looping music track as `res://audio/menu_music.ogg` (set **Loop** on in its Import dock). In the Audio panel, add two buses named `Music` and `SFX`.

**The audio autoload.** Save this as `res://autoload/audio.gd` and register it as the autoload `Audio`:

```gdscript
extends Node

const CLICK_SOUND: AudioStream = preload("res://audio/click.wav")

var _music_player: AudioStreamPlayer
var _ui_player: AudioStreamPlayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_music_player = AudioStreamPlayer.new()
	_music_player.bus = &"Music"
	add_child(_music_player)
	_ui_player = AudioStreamPlayer.new()
	_ui_player.bus = &"SFX"
	_ui_player.max_polyphony = 4
	_ui_player.stream = CLICK_SOUND
	add_child(_ui_player)


func play_music(stream: AudioStream) -> void:
	if _music_player.stream == stream and _music_player.playing:
		return
	_music_player.stream = stream
	_music_player.play()


func play_click() -> void:
	_ui_player.pitch_scale = randf_range(0.95, 1.05)
	_ui_player.play()
```

Because the players live in an autoload, music keeps playing across scene changes, and `play_music()` does nothing if the requested track is already playing, so returning to the menu does not restart it. The process mode keeps the audio running while the game is paused.

**The menu scene.** Build `res://ui/main_menu.tscn`. Nodes marked with `%` use **Access as Unique Name** (Chapter 2):

```text
MainMenu (Control)                  Full Rect; main_menu.gd
└── CenterContainer                 Full Rect
    └── VBoxContainer
        ├── TitleLabel (Label)      "Sky Hopper", large font
        ├── %MainButtons (VBoxContainer)
        │   ├── %StartButton (Button)    "Start"
        │   ├── %OptionsButton (Button)  "Options"
        │   └── %QuitButton (Button)     "Quit"
        └── %OptionsPanel (PanelContainer)
            └── VBoxContainer
                ├── Label               "Music"
                ├── %MusicSlider (HSlider)   min 0, max 1, step 0.05
                ├── Label               "Effects"
                ├── %SfxSlider (HSlider)     min 0, max 1, step 0.05
                └── %BackButton (Button)     "Back"
```

Give the sliders a **Custom Minimum Size** of `(300, 0)` so they are wide enough to use. Attach `res://ui/main_menu.gd`:

```gdscript
extends Control

const GAME_SCENE_PATH: String = "res://levels/test_level.tscn"
const MENU_MUSIC: AudioStream = preload("res://audio/menu_music.ogg")

@onready var main_buttons: VBoxContainer = %MainButtons
@onready var options_panel: PanelContainer = %OptionsPanel
@onready var start_button: Button = %StartButton
@onready var music_slider: HSlider = %MusicSlider
@onready var sfx_slider: HSlider = %SfxSlider


func _ready() -> void:
	options_panel.hide()
	start_button.pressed.connect(_on_start_pressed)
	%OptionsButton.pressed.connect(_on_options_pressed)
	%QuitButton.pressed.connect(_on_quit_pressed)
	%BackButton.pressed.connect(_on_back_pressed)

	music_slider.value = _get_bus_volume("Music")
	sfx_slider.value = _get_bus_volume("SFX")
	music_slider.value_changed.connect(_on_volume_changed.bind("Music"))
	sfx_slider.value_changed.connect(_on_volume_changed.bind("SFX"))

	Audio.play_music(MENU_MUSIC)
	start_button.grab_focus()


func _on_start_pressed() -> void:
	Audio.play_click()
	get_tree().change_scene_to_file(GAME_SCENE_PATH)


func _on_options_pressed() -> void:
	Audio.play_click()
	main_buttons.hide()
	options_panel.show()
	music_slider.grab_focus()


func _on_back_pressed() -> void:
	Audio.play_click()
	options_panel.hide()
	main_buttons.show()
	start_button.grab_focus()


func _on_quit_pressed() -> void:
	get_tree().quit()


func _on_volume_changed(value: float, bus_name: String) -> void:
	var index := AudioServer.get_bus_index(bus_name)
	AudioServer.set_bus_volume_linear(index, value)
	AudioServer.set_bus_mute(index, is_zero_approx(value))
	if bus_name == "SFX":
		Audio.play_click()


func _get_bus_volume(bus_name: String) -> float:
	return AudioServer.get_bus_volume_linear(AudioServer.get_bus_index(bus_name))
```

Make `main_menu.tscn` the project’s main scene and run it. Navigate with the mouse, or with the arrow keys and Enter, or with a controller; adjust the sliders and hear the difference.

Notes on the design:

- One handler serves both sliders: `bind("Music")` and `bind("SFX")` append the bus name after the slider’s own `value` argument, matching the handler’s two parameters.
- The sliders are initialised from the buses’ current volume before their signals are connected, so setting them does not trigger the handler.
- Dragging the effects slider plays the click at the new volume, so players hear what they are choosing.
- Muting the bus at zero avoids the tiny residual sound that a very low decibel value can leave.
- The volumes are lost when the game closes. Chapter 10 saves them to a settings file.

## Common mistakes

- **A full-screen control with mouse filter Stop** blocking game input. Use **Ignore** for decorative containers.
- **Setting position or size on a container’s child.** The container overrides it; use size flags and minimum size.
- **No initial focus.** Keyboard and controller players cannot use a menu until something has focus. Call `grab_focus()`.
- **UI under a `Camera2D` instead of a `CanvasLayer`.** It scrolls away with the world.
- **Sounds cut off when the node is freed.** Play them from a node that outlives the event.
- **`max_polyphony` left at 1** for rapid effects such as gunfire, so each shot cuts off the last.
- **Sliders mapped straight to decibels.** Use linear volume and let Godot convert.

## Summary

- Controls are positioned by anchors and offsets, or laid out by containers using minimum sizes and size flags.
- Mouse filters decide which controls consume clicks; set decorative full-screen controls to **Ignore**.
- Themes style every control from one resource, with StyleBoxes, fonts, type variations and, since 4.8, sounds.
- Give menus initial focus so keyboard and controller navigation work through the `ui_*` actions.
- Put HUDs and menus on `CanvasLayer` nodes.
- WAV for effects, Ogg Vorbis for music; `AudioStreamPlayer`, `AudioStreamPlayer2D` and `AudioStreamPlayer3D` play them; vary pitch or use `AudioStreamRandomizer` to avoid repetition.
- Route sounds through buses for separate volumes and effects; control them with `AudioServer` in linear terms.

## Exercises

1. Build a HUD with a heart icon and a `ProgressBar` health bar in the top-left corner and a score label in the top-right corner, using anchors and containers so both stay in their corners at any window size.
2. Add a fullscreen `CheckBox` to the options panel that toggles `get_window().mode` between `Window.MODE_WINDOWED` and `Window.MODE_FULLSCREEN`.
3. Make a `RichTextLabel` dialogue box that reveals its text one character at a time by tweening `visible_ratio` from 0 to 1 over a time proportional to the text’s length.
4. Add an `AudioStreamRandomizer` with three footstep sounds to the platformer character from Chapter 8 and play it every 0.3 seconds while the character runs on the floor.
5. Add a low-pass filter effect to the Music bus and enable it only while the game is paused, using `AudioServer.set_bus_effect_enabled()`.
6. Create a theme with a `StyleBoxFlat` for buttons (dark background, 2-pixel light border, 6-pixel rounded corners) and different background colours for the hover and pressed states, and apply it project-wide.
