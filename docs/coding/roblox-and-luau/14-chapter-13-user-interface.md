# Chapter 13: User interface


Roblox interface is built from `GuiObject` instances (frames, labels, buttons, images) arranged in screen space or attached to the world. It must work on a 6-inch phone held sideways and a 4K monitor, with touch, mouse and gamepad. This chapter covers the building blocks, layout that scales, and how interface code stays in sync with server state, then builds Shard Rush's HUD and shop.

## 13.1 Where interface lives

| Container | Shows | Typical use |
| --- | --- | --- |
| `ScreenGui` in `PlayerGui` | Flat on the screen | HUD, menus, shop |
| `SurfaceGui` on a part's face | On a surface in the world | Signs, screens, scoreboards |
| `BillboardGui` attached to a part | Always facing the camera, above an object | Name tags, health bars, "+5" pop-ups |

At each spawn, Roblox copies everything in `StarterGui` into the player's `PlayerGui`, unless a `ScreenGui`'s `ResetOnSpawn` is false. For a HUD that should persist across deaths, set `ResetOnSpawn = false`; otherwise your code loses its references every respawn. Many teams build all interface from code in client controllers instead, or clone templates from `ReplicatedStorage`, which keeps the interface's life cycle in their own hands.

Interface is client-side. The server can create a `ScreenGui` inside a player's `PlayerGui`, but changing interface from the server costs replication and lags. Let the server send state; let the client draw it.

## 13.2 The building blocks

| Class | Purpose |
| --- | --- |
| `Frame` | A rectangle; a container for other elements. |
| `TextLabel`, `TextButton`, `TextBox` | Text to read, click or type into. |
| `ImageLabel`, `ImageButton` | Images. |
| `ScrollingFrame` | A container that scrolls. |
| `CanvasGroup` | Groups children so their transparency fades as one. |
| `ViewportFrame` | Renders 3D objects inside the interface: item previews. |

Modifiers change how their parent looks or lays out: `UICorner` (rounded corners), `UIStroke` (outline), `UIGradient`, `UIPadding`, `UIAspectRatioConstraint`, `UISizeConstraint`, `UITextSizeConstraint`, and layouts: `UIListLayout`, `UIGridLayout`, `UITableLayout` and `UIFlexItem` for flexible sizing inside a list layout.

## 13.3 Sizing and positioning with UDim2

Sizes and positions are `UDim2` values with a *scale* part (a fraction of the parent) and an *offset* part (pixels) for each axis: `UDim2.new(xScale, xOffset, yScale, yOffset)`.

- `UDim2.fromScale(0.5, 0.1)`: half the parent's width, a tenth of its height. Scales with the screen.
- `UDim2.fromOffset(200, 50)`: exactly 200 by 50 pixels. Same size everywhere, which means huge on a phone and tiny on a big monitor.
- `AnchorPoint` (a `Vector2`) sets which point of the element its `Position` refers to: `(0.5, 0.5)` is the centre, so `Position = UDim2.fromScale(0.5, 0.5)` centres an element.

Rules that make interfaces work on every screen:

- Size containers with scale, and give them a `UIAspectRatioConstraint` so they keep their shape.
- Keep text readable with `TextScaled` plus a `UITextSizeConstraint` that sets a maximum, or fixed text sizes chosen for phones.
- Respect the *safe area*: phones have notches and rounded corners, and Roblox draws its own buttons at the top. `ScreenGui.ScreenInsets` (`CoreUISafeInsets` by default) keeps your elements clear of them.
- Make touch targets at least about 44 by 44 points: fingers are bigger than cursors.
- Test with Studio's **Device** emulator (Test tab), which previews phone, tablet and console screens.

## 13.4 Buttons and focus

`GuiButton.Activated` fires for a click, a tap or a gamepad press on a selected button, so use it rather than `MouseButton1Click`. Gamepad players move between buttons with the D-pad; set `Selectable = true` (the default for buttons) and use `GuiService.SelectedObject` to choose where focus starts when a menu opens. `NextSelectionUp/Down/Left/Right` override the automatic navigation when it picks badly.

## 13.5 Keeping interface in sync with state

The interface shows server state: shards, upgrade levels, round time. The cleanest flow is one-way:

1. The server owns the state and replicates it, through player attributes, a `leaderstats` value or a remote event.
2. A client controller listens for changes.
3. The controller updates the interface.

Never let the interface be the source of truth. A label that you increment locally when a shard is collected will drift from the server's real count; a label that always shows the replicated value cannot.

Player attributes are a simple replication channel for per-player numbers. The server sets them; every client receives them; the local client listens to its own:

```lua
-- Studio · server side: publish state as attributes
local function publish(player: Player, shards: number, speedLevel: number, magnetLevel: number)
	player:SetAttribute("Shards", shards)
	player:SetAttribute("SpeedLevel", speedLevel)
	player:SetAttribute("MagnetLevel", magnetLevel)
end
```

Attributes on a `Player` are visible to every client, which is fine for a shard count. Information only one player should see (a private inventory, a quest reward that is a surprise) should go through `FireClient` to that player instead.

## 13.6 Shard Rush: the HUD

The HUD shows the shard count with a short "pop" when it changes, and the round timer. It is built in code so the whole thing lives in one module:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/HudController
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local localPlayer = Players.LocalPlayer

local HudController = {}

local shardLabel: TextLabel
local timerLabel: TextLabel

local function makeLabel(name: string, position: UDim2, parent: Instance): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = name
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Position = position
	label.Size = UDim2.fromScale(0.22, 0.08)
	label.BackgroundColor3 = Color3.fromRGB(20, 24, 40)
	label.BackgroundTransparency = 0.25
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.25, 0)
	corner.Parent = label
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 36
	limit.Parent = label
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 4
	ratio.Parent = label
	label.Parent = parent
	return label
end

local function pop(label: TextLabel)
	local scale = label:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	scale.Parent = label
	scale.Scale = 1.2
	TweenService:Create(scale, TweenInfo.new(0.25, Enum.EasingStyle.Back), { Scale = 1 }):Play()
end

local function refreshShards()
	local shards = localPlayer:GetAttribute("Shards")
	shardLabel.Text = `💎 {if type(shards) == "number" then shards else 0}`
	pop(shardLabel)
end

function HudController.start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Hud"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = false
	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	shardLabel = makeLabel("Shards", UDim2.new(0.5, 0, 0, 8), gui)
	timerLabel = makeLabel("Timer", UDim2.new(0.85, 0, 0, 8), gui)

	refreshShards()
	localPlayer:GetAttributeChangedSignal("Shards"):Connect(refreshShards)

	RunService.PreRender:Connect(function()
		local endsAt = workspace:GetAttribute("RoundEndsAt")
		if type(endsAt) == "number" then
			local remaining = math.max(0, math.ceil(endsAt - workspace:GetServerTimeNow()))
			timerLabel.Text = string.format("%d:%02d", remaining // 60, remaining % 60)
		else
			timerLabel.Text = "Waiting..."
		end
	end)
end

return HudController
```

The round service (Chapter 21) sets `RoundEndsAt` as an attribute on `Workspace`, which late joiners receive automatically (the approach from section 8.8). A `UIScale` modifier makes the pop easy: it scales an element and all its children without changing their `Size`.

Emoji in a `TextLabel` render with Roblox's emoji font on every platform. Keep them to decoration; screen readers and some fonts handle them unevenly.

## 13.7 Shard Rush: the shop window

The shop opens from the `ProximityPrompt` on the shop stand (Chapter 11). Each upgrade gets a row with its name, level, next cost and a Buy button. The window reads costs from the shared `Upgrades` module, so the prices shown are the prices the server charges: one source of truth for both sides.

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ShopController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Upgrades = require(ReplicatedStorage.Shared.Upgrades)

local localPlayer = Players.LocalPlayer
local ShopController = {}

local window: Frame
local rows: { [string]: { level: TextLabel, button: TextButton } } = {}
local busy = false

local function levelOf(id: string): number
	local value = localPlayer:GetAttribute(id .. "Level")
	return if type(value) == "number" then value else 0
end

local function refresh()
	local shards = localPlayer:GetAttribute("Shards")
	local balance = if type(shards) == "number" then shards else 0
	for id, row in rows do
		local level = levelOf(id)
		local def = Upgrades.Definitions[id :: Upgrades.UpgradeId]
		row.level.Text = `Level {level} / {def.maxLevel}`
		local check = Upgrades.check(id, level, balance)
		if level >= def.maxLevel then
			row.button.Text = "Max"
		else
			row.button.Text = `Buy · {Upgrades.costOf(id :: Upgrades.UpgradeId, level)} 💎`
		end
		-- Greying out is a convenience only; the server checks again.
		row.button.AutoButtonColor = check.ok
		row.button.BackgroundColor3 = if check.ok then Color3.fromRGB(60, 170, 90) else Color3.fromRGB(90, 90, 100)
	end
end

local function makeRow(id: string, order: number)
	local def = Upgrades.Definitions[id :: Upgrades.UpgradeId]
	local row = Instance.new("Frame")
	row.Size = UDim2.new(1, 0, 0.3, 0)
	row.BackgroundTransparency = 1
	row.LayoutOrder = order

	local name = Instance.new("TextLabel")
	name.Size = UDim2.fromScale(0.4, 1)
	name.BackgroundTransparency = 1
	name.TextScaled = true
	name.TextColor3 = Color3.new(1, 1, 1)
	name.Text = def.displayName
	name.Parent = row

	local level = name:Clone()
	level.Position = UDim2.fromScale(0.4, 0)
	level.Size = UDim2.fromScale(0.25, 1)
	level.Parent = row

	local button = Instance.new("TextButton")
	button.Position = UDim2.fromScale(0.67, 0.1)
	button.Size = UDim2.fromScale(0.33, 0.8)
	button.TextScaled = true
	button.TextColor3 = Color3.new(1, 1, 1)
	Instance.new("UICorner").Parent = button
	button.Parent = row

	button.Activated:Connect(function()
		if busy then
			return
		end
		busy = true
		local reply = Remotes.BuyUpgrade:InvokeServer(id)
		busy = false
		if type(reply) == "table" and type(reply.message) == "string" then
			print(reply.message) -- Exercise 3 turns this into an on-screen toast
		end
		refresh()
	end)

	row.Parent = window
	rows[id] = { level = level, button = button }
end

function ShopController.setOpen(open: boolean)
	window.Visible = open
	if open then
		refresh()
	end
end

function ShopController.start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Shop"
	gui.ResetOnSpawn = false
	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	window = Instance.new("Frame")
	window.AnchorPoint = Vector2.new(0.5, 0.5)
	window.Position = UDim2.fromScale(0.5, 0.5)
	window.Size = UDim2.fromScale(0.5, 0.4)
	window.BackgroundColor3 = Color3.fromRGB(25, 28, 45)
	window.Visible = false
	Instance.new("UICorner").Parent = window
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 2
	ratio.Parent = window
	local padding = Instance.new("UIPadding")
	padding.PaddingTop, padding.PaddingBottom = UDim.new(0.05, 0), UDim.new(0.05, 0)
	padding.PaddingLeft, padding.PaddingRight = UDim.new(0.04, 0), UDim.new(0.04, 0)
	padding.Parent = window
	local list = Instance.new("UIListLayout")
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0.05, 0)
	list.Parent = window
	window.Parent = gui

	makeRow("Speed", 1)
	makeRow("Magnet", 2)

	for _, attribute in { "Shards", "SpeedLevel", "MagnetLevel" } do
		localPlayer:GetAttributeChangedSignal(attribute):Connect(function()
			if window.Visible then
				refresh()
			end
		end)
	end

	local prompt = workspace:WaitForChild("Arena"):WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt
	prompt.Triggered:Connect(function(player)
		if player == localPlayer then
			ShopController.setOpen(not window.Visible)
		end
	end)
end

return ShopController
```

The `busy` flag stops a player hammering the button from sending a burst of requests; the server's rate limiter would refuse them anyway, but there is no reason to send them. `InvokeServer` yields, so the window stays responsive only because Roblox runs the `Activated` handler in its own thread.

## 13.8 World interface: floating "+5"

When the local player collects a shard, a `BillboardGui` above the spot shows the amount, rises and fades. It replaces the `print` in Chapter 8's `EffectsController`:

```lua
--!strict
-- Studio · EffectsController: a floating label
local TweenService = game:GetService("TweenService")

local function floatingText(position: Vector3, text: string)
	local anchor = Instance.new("Attachment")
	anchor.WorldPosition = position
	anchor.Parent = workspace.Terrain

	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(120, 50)
	billboard.StudsOffset = Vector3.new(0, 1, 0)
	billboard.AlwaysOnTop = true
	billboard.Adornee = anchor
	billboard.Parent = anchor

	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = text
	label.TextScaled = true
	label.Font = Enum.Font.GothamBlack
	label.TextColor3 = Color3.fromRGB(120, 220, 255)
	label.Parent = billboard

	local info = TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(billboard, info, { StudsOffset = Vector3.new(0, 4, 0) }):Play()
	TweenService:Create(label, info, { TextTransparency = 1 }):Play()
	task.delay(0.9, anchor.Destroy, anchor)
end
```

## 13.9 Accessibility

A few habits make your game usable by more players:

- Never carry meaning by colour alone; pair green and red with text or icons.
- Keep text at least about 14 points on phones and offer a larger-text option if your game is text-heavy.
- Make every action reachable by gamepad and by touch, not only by key.
- Avoid flashing effects; offer a setting to reduce motion and camera shake.
- Localise your text: Roblox's automatic translation can translate interface strings it can see, and `LocalizationService` lets you supply your own translations.

## 13.10 Studio walkthrough: designing interface visually

Building interface in code (as the HUD does) keeps it in one module; building it in Studio is faster to iterate on visually. A common workflow combines them: design in Studio, store the result as a template, and let a controller clone and wire it.

1. **Create a ScreenGui.** In the Explorer, insert a `ScreenGui` into `StarterGui` and name it `ShopTemplate`. Set `ResetOnSpawn` to false and `Enabled` to false while you work on others.
2. **Add a window.** Insert a `Frame`. Set `AnchorPoint` to `0.5, 0.5`, `Position` to `{0.5, 0}, {0.5, 0}` and `Size` to `{0.5, 0}, {0.4, 0}`. Add a `UICorner`, a `UIStroke` and a `UIAspectRatioConstraint` with `AspectRatio` 2.
3. **Lay out rows.** Add a `UIListLayout` (`Padding` 0.04 scale, `SortOrder` LayoutOrder) and a `UIPadding` inside the window. Each row is a `Frame` with a `TextLabel` for the name and a `TextButton` for Buy.
4. **Preview devices.** On the **Test** tab, open the Device emulator and switch between a small phone, a tablet and a 1080p monitor. Fix anything that overlaps, gets cut off or becomes unreadable.
5. **Turn it into a template.** Move the finished `ScreenGui` into `ReplicatedStorage/UI`. The controller then does `local gui = ReplicatedStorage.UI.ShopTemplate:Clone()`, finds buttons by name, connects them and parents the clone to `PlayerGui`.

Studio's **UI editor** tools (the alignment guides and the **UI** tab, where available) help with positioning. Keep names meaningful (`BuyButton`, not `TextButton3`), because code finds elements by name.

## 13.11 Formatting numbers and times

Players read numbers at a glance. "1.2M" beats "1234567", and "1:05" beats "65". The tested `Format` module handles shard counts, prices and timers. It rounds *down*, so a player never sees more shards than they have:

```lua
--!strict
-- Format: number and time formatting for the interface.

local Format = {}

local SUFFIXES = { "", "K", "M", "B", "T" }

-- 999 -> "999", 1250 -> "1.2K", 1_000_000 -> "1M", 15_600 -> "15.6K".
-- Rounds down, so a player never sees more than they have.
function Format.abbreviate(n: number): string
	if n ~= n then
		return "0"
	end
	local sign = if n < 0 then "-" else ""
	n = math.abs(n)
	local tier = 1
	while n >= 1000 and tier < #SUFFIXES do
		n /= 1000
		tier += 1
	end
	if tier == 1 then
		return sign .. tostring(math.floor(n))
	end
	local tenths = math.floor(n * 10 + 1e-9) / 10
	local text = if tenths % 1 == 0 then string.format("%d", tenths) else string.format("%.1f", tenths)
	return sign .. text .. SUFFIXES[tier]
end

-- 75 -> "1:15", 3725 -> "1:02:05".
function Format.clock(seconds: number): string
	local s = math.max(0, math.floor(seconds))
	local h, m, sec = s // 3600, (s % 3600) // 60, s % 60
	if h > 0 then
		return string.format("%d:%02d:%02d", h, m, sec)
	end
	return string.format("%d:%02d", m, sec)
end

-- 1234567 -> "1,234,567"
function Format.commas(n: number): string
	local text = tostring(math.floor(math.abs(n)))
	local out = text:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if out:sub(1, 1) == "," then
		out = out:sub(2)
	end
	return (if n < 0 then "-" else "") .. out
end

return Format
```

The HUD's shard label becomes `` `💎 \{Format.abbreviate(shards)\}` `` and the timer `Format.clock(remaining)`. Use `Format.commas` where exact values matter, such as a purchase confirmation.

## 13.12 Interface state and screens

As interfaces grow, track which screen is open in one place, so opening the shop closes the settings, gamepad focus moves correctly, and the camera or controls react:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/ScreenController (client)
local GuiService = game:GetService("GuiService")

export type Screen = { name: string, frame: GuiObject, firstButton: GuiObject? }

local ScreenController = {}
local screens: { [string]: Screen } = {}
local current: string? = nil

function ScreenController.register(screen: Screen)
	screens[screen.name] = screen
	screen.frame.Visible = false
end

function ScreenController.open(name: string)
	if current then
		screens[current].frame.Visible = false
	end
	local screen = screens[name]
	screen.frame.Visible = true
	current = name
	GuiService.SelectedObject = screen.firstButton -- gamepad focus
end

function ScreenController.close()
	if current then
		screens[current].frame.Visible = false
		current = nil
		GuiService.SelectedObject = nil
	end
end

function ScreenController.isOpen(name: string): boolean
	return current == name
end

return ScreenController
```

The shop, the daily reward window (Chapter 15) and settings register themselves; buttons and prompts call `open` and `close`. A modal screen can also disable the gameplay `InputContext` (Chapter 11) so the dash key does not fire while the player is reading.

## 13.13 Common mistakes

- **Offset sizes everywhere.** Pixel sizes look right on your monitor and wrong on phones. Use scale plus constraints.
- **`ResetOnSpawn` left on** for interface your code holds references to; the references go stale every respawn.
- **Updating interface every frame** when nothing changed. Update on change events; reserve `PreRender` for timers and animation.
- **Interface as the source of truth.** Labels that count locally drift from the server. Display replicated state.
- **Unfiltered text.** Player-written text shown to others must be filtered (Chapter 21).
- **Ignoring the safe area and Roblox's own buttons.** Elements under the top bar or a phone's notch are unreachable.

## Exercises

1. Add a third label to the HUD showing the player's current walk speed, updated whenever `SpeedLevel` changes.
2. Change `ShopController` so the window also closes when the player walks more than 15 studs from the shop stand.
3. Build a small "toast" system: `Toast.show(text)` slides a message in at the bottom of the screen, holds it for two seconds and slides it out, queuing messages that arrive while one is showing. Use it for the shop's replies.
4. Make the shop window fully usable by gamepad: when it opens, select the first Buy button with `GuiService.SelectedObject`, and close it with the B button.
5. Explain why the shop greys out buttons using the shared `Upgrades.check`, and what would go wrong if the client kept its own copy of the costs.
6. Use `Format.abbreviate` in the HUD and the shop. Then write two extra tests for `Format.abbreviate`: one at exactly 1,000,000,000 and one for 999,999 (which must not display as "1000K").
7. Register the shop window with `ScreenController` and make the dash action unavailable while any screen is open, by disabling the `Gameplay` input context.
