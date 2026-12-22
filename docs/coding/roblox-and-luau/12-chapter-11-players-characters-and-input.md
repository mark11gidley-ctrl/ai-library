# Chapter 11: Players, characters and input


Players are the heart of every Roblox game, and each one arrives with an avatar, a device and a preferred way to play. This chapter covers the `Player` object and its life cycle, characters and humanoids, and input across keyboard, touch and gamepad, including Roblox's newer Input Action System and the ready-made `ProximityPrompt`.

## 11.1 The Player object

Each connected person has a `Player` instance under the `Players` service. Its useful members:

| Member | Meaning |
| --- | --- |
| `UserId` | A permanent number identifying the account. Use it as the key for saved data. |
| `Name` | The account's username. Can change (users can rename), so never key data on it. |
| `DisplayName` | The name the player chose to show. Use it in your interface. |
| `Character` | Their current avatar model, or `nil` between lives. |
| `Team` | Their `Team`, if your game uses teams. |
| `PlayerGui`, `Backpack` | Per-player containers for interface and tools. |
| `:Kick(message)` | Disconnects them with a message. |

The join and leave events live on the service: `Players.PlayerAdded` and `Players.PlayerRemoving`. One subtlety catches everyone: a script that connects `PlayerAdded` might start *after* the first player joined (common in Studio, where you join instantly), and that player never triggers the handler. Always handle players already present:

```lua
--!strict
-- Studio · the safe PlayerAdded pattern
local Players = game:GetService("Players")

local function onPlayerAdded(player: Player)
	print(`{player.DisplayName} ({player.UserId}) joined`)
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
```

`task.spawn` keeps one slow handler (say, a data load) from delaying the others.

## 11.2 Characters and humanoids

When a player spawns, Roblox builds their *character*: a `Model` named after them, in `Workspace`, containing body parts, accessories and a `Humanoid`. The `HumanoidRootPart` is the invisible box at the character's centre that physics moves; treat it as the character's position. `player.CharacterAdded` fires on every spawn, `CharacterRemoving` before each removal.

The `Humanoid` object controls movement and health:

| Member | Meaning |
| --- | --- |
| `Health`, `MaxHealth` | Hit points; reaching 0 kills the character. |
| `WalkSpeed` | Studs per second when walking (default 16). |
| `JumpPower` or `JumpHeight` | Jump strength; `UseJumpPower` chooses which one is used. |
| `MoveDirection` | The direction the player is trying to move. |
| `:TakeDamage(amount)` | Reduces health, respecting force fields. |
| `:MoveTo(position)` | Walks towards a point; used for NPCs. |
| `Died` | Fires when health reaches 0. |
| `:GetState()`, `StateChanged` | Running, jumping, freefall, swimming, seated... |

Roblox respawns dead characters automatically after `Players.RespawnTime` seconds. Set `Players.CharacterAutoLoads = false` and call `player:LoadCharacter()` yourself if spawning is part of your game's flow, such as a lobby that waits for the next round.

Character code must expect characters to come and go. Everything you attach to a character (connections, effects, stat changes) is lost at the next spawn, so apply it in `CharacterAdded` each time:

```lua
--!strict
-- Studio · applying stats on every spawn
local Players = game:GetService("Players")

local function onCharacterAdded(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	humanoid.WalkSpeed = 20
	humanoid.Died:Once(function()
		print(`{character.Name} was knocked out`)
	end)
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(onCharacterAdded)
	if player.Character then
		onCharacterAdded(player.Character)
	end
end)
```

A `WalkSpeed` set on the server replicates to the client that simulates the character, so the server stays in charge of what speed the player has earned (and Chapter 9's movement guard reads the same value).

## 11.3 Leaderstats and teams

Roblox has a built-in leaderboard in the top-right corner. Create a folder named exactly `leaderstats` inside a `Player`, and every `IntValue`, `NumberValue` or `StringValue` inside it becomes a column:

```lua
-- Studio · a leaderstats column
local function addLeaderstats(player: Player): IntValue
	local folder = Instance.new("Folder")
	folder.Name = "leaderstats"
	local shards = Instance.new("IntValue")
	shards.Name = "Shards"
	shards.Value = 0
	shards.Parent = folder
	folder.Parent = player
	return shards
end
```

Values must be set by the server. A client that changes its own leaderstats changes only its own view.

Teams are `Team` instances under the `Teams` service, each with a `TeamColor`. Set `player.Team` to move a player; `SpawnLocation`s with matching `TeamColor` spawn that team. Shard Rush has no teams, but round-based team modes are a common extension.

## 11.4 Reading input: UserInputService

Input is read on the client. `UserInputService` reports raw input from every device:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers (example) raw key input
local UserInputService = game:GetService("UserInputService")

UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessedEvent: boolean)
	if gameProcessedEvent then
		return -- the player was typing in chat or clicking a button: not for us
	end
	if input.KeyCode == Enum.KeyCode.Q then
		print("Q pressed")
	elseif input.UserInputType == Enum.UserInputType.MouseButton1 then
		print("clicked at", input.Position)
	end
end)
```

Always check `gameProcessedEvent`: without it, pressing Q while typing a chat message triggers your ability. Other useful members: `InputEnded`, `InputChanged` (mouse movement, thumbsticks), `TouchEnabled`, `KeyboardEnabled`, `GamepadEnabled`, `GetLastInputType()` and `LastInputTypeChanged`, which let your interface show the right button hints.

`UserInputService` gives you everything, but you must map keys to actions yourself, handle each device and draw touch buttons for mobile players, who are often the majority of a Roblox game's audience.

## 11.5 The Input Action System

The Input Action System maps *actions* to inputs declaratively, for every device at once. You build it from instances, usually in Studio, in a folder such as `ReplicatedStorage/Inputs`:

- An **`InputContext`** groups actions that are active together, such as `Gameplay` or `Menu`. Its `Enabled` property switches the whole group; `Priority` and `Sink` decide which context wins when two bind the same key.
- An **`InputAction`** is one thing the player can do, such as `Dash`. Its `Type` is `Bool` (pressed or not), `Direction1D`, `Direction2D`, `Direction3D` or `ViewportPosition`.
- An **`InputBinding`** under an action names an input that triggers it: a `KeyCode` such as `Enum.KeyCode.LeftShift` or `Enum.KeyCode.ButtonX`, or a `UIButton` (a `GuiButton` on screen, for touch).

Scripts then listen to the action rather than to keys:

```lua
--!strict
-- Studio · listening to an InputAction
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local dash = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("Gameplay"):WaitForChild("Dash") :: InputAction

dash.Pressed:Connect(function()
	print("dash!")
end)
```

`Pressed` and `Released` fire for `Bool` actions; `StateChanged` fires for every type with the new value, and for continuous inputs like thumbsticks you call `action:GetState()` each frame. The binding layout lives in data, not code, so adding a gamepad button is a new `InputBinding`, not a code change. Roblox's own default player and camera scripts use the system (controlled by `Workspace.PlayerScriptsUseInputActionSystem`), and the server authority model requires it for simulation inputs.

You can still create the instances from code, which is handy in a module:

```lua
--!strict
-- Studio · building a context, action and bindings in code
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local function makeDashAction(touchButton: GuiButton?): InputAction
	local context = Instance.new("InputContext")
	context.Name = "Gameplay"

	local action = Instance.new("InputAction")
	action.Name = "Dash"
	action.Type = Enum.InputActionType.Bool
	action.Parent = context

	local keyboard = Instance.new("InputBinding")
	keyboard.KeyCode = Enum.KeyCode.LeftShift
	keyboard.Parent = action

	local gamepad = Instance.new("InputBinding")
	gamepad.KeyCode = Enum.KeyCode.ButtonX
	gamepad.Parent = action

	if touchButton then
		local touch = Instance.new("InputBinding")
		touch.UIButton = touchButton
		touch.Parent = action
	end

	context.Parent = ReplicatedStorage:WaitForChild("Inputs")
	return action
end
```

`ContextActionService`, the older action API, still works and you will see it in existing code: `ContextActionService:BindAction(name, handler, createTouchButton, ...inputs)` binds a function to several inputs and can create an on-screen touch button. For new work, prefer the Input Action System.

## 11.6 ProximityPrompt: interaction for free

For "walk up to it and press a key", use a `ProximityPrompt`. Put one inside a part or attachment, set its `ActionText` ("Open shop"), `KeyboardKeyCode`, `GamepadKeyCode`, `HoldDuration` and `MaxActivationDistance`, and Roblox draws the prompt, handles every device including touch, and fires `Triggered(player)` on the server and the client:

```lua
--!strict
-- Studio · a prompt that opens the shop on the client
local Players = game:GetService("Players")

local prompt = workspace:WaitForChild("Arena"):WaitForChild("ShopStand"):WaitForChild("ShopPrompt") :: ProximityPrompt

prompt.Triggered:Connect(function(player: Player)
	if player == Players.LocalPlayer then
		print("open the shop window") -- Chapter 13
	end
end)
```

On the server, `Triggered` is a good place for actions with consequences (opening a door for everyone), because the server checks the player's distance from the prompt before firing it. Still validate anything valuable, as Chapter 9 says.

## 11.7 The camera

Each client has its own camera: `workspace.CurrentCamera`. By default Roblox's player scripts control it, following the character. To take over, set `camera.CameraType = Enum.CameraType.Scriptable` and set `camera.CFrame` yourself, typically in a `RunService:BindToRenderStep` callback or `PreRender`. Set `CameraType` back to `Custom` to return control. Cut-scenes, top-down views and shop close-ups are all done this way. `camera:ViewportPointToRay(x, y)` turns a screen point into a world ray, which is how mouse picking works.

## 11.8 Shard Rush: speed from upgrades, and a dash

Apply the Speed upgrade on the server at every spawn. `PlayerDataService` (Chapter 15) owns profiles; this hook lives there or in a small `CharacterService`:

```lua
--!strict
-- Studio · ServerScriptService/Services/CharacterService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Upgrades = require(ReplicatedStorage.Shared.Upgrades)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local CharacterService = {}

function CharacterService.applyStats(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local profile = PlayerDataService.get(player)
	if humanoid and profile then
		humanoid.WalkSpeed = Upgrades.walkSpeedFor(profile.upgrades.Speed)
	end
end

function CharacterService.start()
	local function hook(player: Player)
		player.CharacterAdded:Connect(function(character)
			character:WaitForChild("Humanoid")
			CharacterService.applyStats(player)
		end)
		if player.Character then
			CharacterService.applyStats(player)
		end
	end
	Players.PlayerAdded:Connect(hook)
	for _, player in Players:GetPlayers() do
		hook(player)
	end
end

return CharacterService
```

`ShopService` should call `CharacterService.applyStats(player)` after a successful Speed purchase so the new speed takes effect at once (Exercise 2).

The dash is a short burst forward. Movement is the client's job (it owns the character), but the cooldown is a rule, so the server enforces it. The client asks; the server checks the cooldown, tells the movement guard to expect a burst, and replies; the client then applies the impulse:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/DashController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local DashController = {}
local DASH_SPEED = 60

function DashController.start()
	local action = ReplicatedStorage:WaitForChild("Inputs"):WaitForChild("Gameplay"):WaitForChild("Dash") :: InputAction
	local requestDash = (Remotes :: any).RequestDash :: RemoteFunction

	action.Pressed:Connect(function()
		local character = Players.LocalPlayer.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not (root and root:IsA("BasePart") and humanoid) then
			return
		end
		local allowed = requestDash:InvokeServer()
		if allowed == true then
			local direction = if humanoid.MoveDirection.Magnitude > 0.1
				then humanoid.MoveDirection
				else root.CFrame.LookVector
			root.AssemblyLinearVelocity = direction.Unit * DASH_SPEED + Vector3.new(0, 5, 0)
		end
	end)
end

return DashController
```

The server side checks a per-player cooldown and grants the movement guard a short allowance (Exercise 4 has you add `MovementGuard.allowBurst`). Add `RequestDash = get("RequestDash", "RemoteFunction") :: RemoteFunction` to the `Remotes` module so the cast through `any` above becomes unnecessary.

The round trip adds latency before the dash starts. Many games instead dash immediately on the client and let the server check afterwards, correcting cheaters through the movement guard. Responsiveness against strictness is a design choice you will make again and again.

## 11.9 Designing for every device

On many Roblox games, most players are on phones. Design for touch first, then make sure keyboard and gamepad feel natural:

- **Touch.** Roblox's default touch controls (a thumbstick and jump button) handle movement. Put your own buttons where thumbs rest (lower corners), at least about 44 points across, and never over the thumbstick. The Input Action System's `UIButton` bindings (section 11.5) connect an on-screen button to the same action a key triggers.
- **Gamepad.** Every action needs a button; every menu must be navigable with the D-pad (Chapter 13). Show button hints with `UserInputService:GetStringForKeyCode` or `GetImageForKeyCode`, so players see the right glyph for their controller.
- **Keyboard and mouse.** Offer keys for actions mobile players tap, and do not require precise mouse aiming for basic play.
- **Vibration.** `HapticService` can vibrate supported gamepads and some phones (`HapticService:SetMotor(Enum.UserInputType.Gamepad1, Enum.VibrationMotor.Large, 0.5)`); use it sparingly for big moments, and stop the motor afterwards.
- **Screen size.** Test the Device emulator presets for small phones in landscape. Anything that only fits on a monitor is broken for most of your players.

## 11.10 Characters in depth: R15, R6 and HumanoidDescription

Experiences choose an avatar type in **Game Settings ⟩ Avatar**: R15 (15 body parts, smoother animation, layered clothing) or R6 (6 parts, classic look). Most new games use R15. Character code that names body parts (`LeftLowerLeg`) breaks on R6; prefer `HumanoidRootPart`, `Head` and the `Humanoid`, which both have.

`HumanoidDescription` describes an avatar's body, clothing and accessories. The server can read a player's description with `Players:GetHumanoidDescriptionFromUserIdAsync(userId)`, change it, and apply it with `humanoid:ApplyDescription(description)`: team uniforms, size changes, costumes. Applying descriptions is server-side for player characters and yields while assets load.

## 11.11 Common mistakes

- **Handling only `PlayerAdded`.** Players already in the server when your script starts are missed. Loop over `GetPlayers()` too.
- **Keeping references to an old character.** After respawn, `player.Character` is a new model; cached `humanoid` variables point at the dead one. Re-fetch in `CharacterAdded`.
- **Ignoring `gameProcessedEvent`.** Typing in chat triggers your keybinds.
- **Setting stats on the client.** `WalkSpeed` set by a client script works for that player and teaches you nothing about security; the server must set earned stats.
- **Assuming a keyboard.** Every action needs a touch and a gamepad route.
- **Using deprecated input APIs** such as `Mouse.KeyDown`. Use `UserInputService` or the Input Action System.

## Exercises

1. Write a server script that gives each player a `ForceField` for five seconds every time they spawn.
2. Change `ShopService` (Chapter 9) so that a successful Speed purchase immediately updates the player's walk speed through `CharacterService.applyStats`.
3. Using `UserInputService.LastInputTypeChanged`, write a client function that returns `"keyboard"`, `"gamepad"` or `"touch"` for the player's current device, so the interface can show the right hint.
4. Write the server half of the dash: a `RequestDash` handler that allows one dash per 2 seconds per player and calls `MovementGuard.allowBurst(player, 0.6)`, then add `allowBurst` to the guard so that for that many seconds it permits horizontal speeds up to the dash speed.
5. Build a `ProximityPrompt` on a "drink" fountain that heals a player to full health, on the server, at most once every 30 seconds per player.
6. Add a touch button for the dash: create an `ImageButton` in the HUD on touch devices only (`UserInputService.TouchEnabled`), and bind it to the `Dash` action with an `InputBinding` whose `UIButton` is that button.
7. Write a server function `applyTeamUniform(player: Player, shirtId: number, pantsId: number)` that loads the player's `HumanoidDescription`, sets `Shirt` and `Pants`, and applies it on every spawn. Why must it run on the server?
