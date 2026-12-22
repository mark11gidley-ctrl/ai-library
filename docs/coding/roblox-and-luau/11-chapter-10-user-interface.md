# Chapter 10: User interface


Roblox interface is built from `GuiObject` instances (frames, labels, buttons, images) arranged in screen space or attached to the world. It must work on a 6-inch phone held sideways and a 4K monitor, with touch, mouse and gamepad. This chapter covers the building blocks, layout that scales, and how interface code stays in sync with server state, then builds Shard Rush's HUD and shop.

## 10.1 Where interface lives

| Container | Shows | Typical use |
| --- | --- | --- |
| `ScreenGui` in `PlayerGui` | Flat on the screen | HUD, menus, shop |
| `SurfaceGui` on a part's face | On a surface in the world | Signs, screens, scoreboards |
| `BillboardGui` attached to a part | Always facing the camera, above an object | Name tags, health bars, "+5" pop-ups |

At each spawn, Roblox copies everything in `StarterGui` into the player's `PlayerGui`, unless a `ScreenGui`'s `ResetOnSpawn` is false. For a HUD that should persist across deaths, set `ResetOnSpawn = false`; otherwise your code loses its references every respawn. Many teams build all interface from code in client controllers instead, or clone templates from `ReplicatedStorage`, which keeps the interface's life cycle in their own hands.

Interface is client-side. The server can create a `ScreenGui` inside a player's `PlayerGui`, but changing interface from the server costs replication and lags. Let the server send state; let the client draw it.

## 10.2 The building blocks

| Class | Purpose |
| --- | --- |
| `Frame` | A rectangle; a container for other elements. |
| `TextLabel`, `TextButton`, `TextBox` | Text to read, click or type into. |
| `ImageLabel`, `ImageButton` | Images. |
| `ScrollingFrame` | A container that scrolls. |
| `CanvasGroup` | Groups children so their transparency fades as one. |
| `ViewportFrame` | Renders 3D objects inside the interface: item previews. |

Modifiers change how their parent looks or lays out: `UICorner` (rounded corners), `UIStroke` (outline), `UIGradient`, `UIPadding`, `UIAspectRatioConstraint`, `UISizeConstraint`, `UITextSizeConstraint`, and layouts: `UIListLayout`, `UIGridLayout`, `UITableLayout` and `UIFlexItem` for flexible sizing inside a list layout.

## 10.3 Sizing and positioning with UDim2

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

## 10.4 Buttons and focus

`GuiButton.Activated` fires for a click, a tap or a gamepad press on a selected button, so use it rather than `MouseButton1Click`. Gamepad players move between buttons with the D-pad; set `Selectable = true` (the default for buttons) and use `GuiService.SelectedObject` to choose where focus starts when a menu opens. `NextSelectionUp/Down/Left/Right` override the automatic navigation when it picks badly.

## 10.5 Keeping interface in sync with state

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

## 10.6 Shard Rush: the HUD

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

The round service (Chapter 16) sets `RoundEndsAt` as an attribute on `Workspace`, which late joiners receive automatically (the approach from section 6.8). A `UIScale` modifier makes the pop easy: it scales an element and all its children without changing their `Size`.

Emoji in a `TextLabel` render with Roblox's emoji font on every platform. Keep them to decoration; screen readers and some fonts handle them unevenly.

## 10.7 Shard Rush: the shop window

The shop opens from the `ProximityPrompt` on the shop stand (Chapter 9). Each upgrade gets a row with its name, level, next cost and a Buy button. The window reads costs from the shared `Upgrades` module, so the prices shown are the prices the server charges: one source of truth for both sides.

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

## 10.8 World interface: floating "+5"

When the local player collects a shard, a `BillboardGui` above the spot shows the amount, rises and fades. It replaces the `print` in Chapter 6's `EffectsController`:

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

## 10.9 Accessibility

A few habits make your game usable by more players:

- Never carry meaning by colour alone; pair green and red with text or icons.
- Keep text at least about 14 points on phones and offer a larger-text option if your game is text-heavy.
- Make every action reachable by gamepad and by touch, not only by key.
- Avoid flashing effects; offer a setting to reduce motion and camera shake.
- Localise your text: Roblox's automatic translation can translate interface strings it can see, and `LocalizationService` lets you supply your own translations.

## Exercises

1. Add a third label to the HUD showing the player's current walk speed, updated whenever `SpeedLevel` changes.
2. Change `ShopController` so the window also closes when the player walks more than 15 studs from the shop stand.
3. Build a small "toast" system: `Toast.show(text)` slides a message in at the bottom of the screen, holds it for two seconds and slides it out, queuing messages that arrive while one is showing. Use it for the shop's replies.
4. Make the shop window fully usable by gamepad: when it opens, select the first Buy button with `GuiService.SelectedObject`, and close it with the B button.
5. Explain why the shop greys out buttons using the shared `Upgrades.check`, and what would go wrong if the client kept its own copy of the costs.
