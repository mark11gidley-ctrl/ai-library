# Chapter 8: Client, server and replication


A Roblox game is a distributed program: one server and many clients, connected over the internet, each running its own scripts. Replication keeps the world in step automatically; *remotes* carry your own messages between the two sides. This chapter covers both, then reworks Shard Rush so the server decides every pickup.

## 8.1 What replicates on its own

Section 4.8 gave the rules for the tree. The practical consequences:

- **The server builds the shared world.** Anything all players should see (shards, doors, scores) must be created or changed by the server.
- **Clients own their presentation.** User interface, camera, sounds, particle effects and local-only decorations are client work. They do not need to replicate, and making them on the client keeps the server and network free.
- **A player's character is simulated by its client.** For responsive movement, the client has *network ownership* of its own character's parts and sends their positions to the server. This is why speed and fly cheats exist, and why Chapter 9 validates positions.
- **Unanchored parts near a player may be owned by that player's client** too, by default. Chapter 10 covers network ownership.
- **Attributes and properties of `Player` objects replicate to every client.** Use player attributes for state everyone may see, such as a shard count shown above heads.

Replication is not instant. A change on the server reaches a client after the network round trip, typically 50 to 200 milliseconds, more on mobile networks. Code that assumes both sides see the same thing at the same moment will have bugs.

## 8.2 Remotes

Three classes carry messages you send yourself:

| Class | Direction | Delivery | Use for |
| --- | --- | --- | --- |
| `RemoteEvent` | Either way, one-way message | Reliable and ordered | Requests ("buy this"), notifications ("you collected 5") |
| `RemoteFunction` | Client asks, server answers (or the reverse) | Reliable; the caller yields for the reply | Requests that need an answer ("can I buy this?") |
| `UnreliableRemoteEvent` | Either way, one-way message | May be dropped or reordered; 1,000-byte limit | Frequent, cosmetic updates where only the latest matters |

Put remotes in a folder in `ReplicatedStorage`, so both sides can see them.

**`RemoteEvent`**:

- Client to server: the client calls `remote:FireServer(...)`; the server connects `remote.OnServerEvent:Connect(function(player, ...) end)`. Roblox adds the sending `Player` as the first argument. The client cannot fake it.
- Server to one client: `remote:FireClient(player, ...)`; the client connects `remote.OnClientEvent`.
- Server to every client: `remote:FireAllClients(...)`.
- Client to client: impossible directly. The client fires the server, which decides whether to pass it on.

**`RemoteFunction`**:

- Client to server: `local result = remote:InvokeServer(...)` yields until the server's callback returns. The server sets `remote.OnServerInvoke = function(player, ...) return result end`. Only one callback can be set; setting it again replaces it.
- Server to client (`InvokeClient`): avoid it. If the client errors, the server errors; if the client leaves mid-call, the server errors; if the client never returns, a malicious one can simply not answer, and the server thread waits forever. Use a `RemoteEvent` to tell clients things.

**`UnreliableRemoteEvent`** has the same methods and events as `RemoteEvent`. Messages over 1,000 bytes are dropped, as are messages beyond the throttle and messages with no connected handler. Because they can arrive out of order, include a sequence number or timestamp and ignore anything older than the last one you used. Client-to-server sends are limited to roughly 500 per second per client, shared across all unreliable events.

## 8.3 What can be sent

Arguments are serialised and copied:

- Numbers, strings, booleans, `nil`, Roblox data types (`Vector3`, `CFrame`, `Color3`...), `Enum` items, buffers and tables of these can be sent.
- Instances are sent as references. The receiver gets the same instance if it can see it, and `nil` if it cannot (a server-only object sent to a client, or a part a client created sent to the server).
- Functions arrive as `nil`. Metatables are stripped, so an object built with a metatable arrives as a plain table without its methods.
- Tables are copied, so the receiver's table is a different object.
- Do not mix array and dictionary keys in one table, and avoid `nil` holes in arrays: parts of such tables can be lost. Non-string dictionary keys are converted to strings.

Send the smallest description that does the job. Send an upgrade's id (`"Speed"`), not its whole definition; the receiver can look up the rest.

## 8.4 A Remotes module

Scattering `ReplicatedStorage.Remotes:WaitForChild("BuyUpgrade")` through every script spreads remote names everywhere and loses types. A small shared module keeps them in one place. On the server it creates any missing remote; on the client it waits for it:

```lua
--!strict
-- Studio · ReplicatedStorage/Shared/Remotes
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local folder = ReplicatedStorage:WaitForChild("Remotes")
local isServer = RunService:IsServer()

local function get(name: string, className: string): Instance
	if isServer then
		local existing = folder:FindFirstChild(name)
		if existing then
			return existing
		end
		local remote = Instance.new(className)
		remote.Name = name
		remote.Parent = folder
		return remote
	end
	return folder:WaitForChild(name)
end

local Remotes = {
	-- server -> client: a shard was collected (who, how much, where)
	ShardCollected = get("ShardCollected", "RemoteEvent") :: RemoteEvent,
	-- client -> server: please buy the next level of an upgrade
	BuyUpgrade = get("BuyUpgrade", "RemoteFunction") :: RemoteFunction,
	-- client -> server: cosmetic aim direction, sent often
	LookDirection = get("LookDirection", "UnreliableRemoteEvent") :: UnreliableRemoteEvent,
	-- server -> client: round state changed
	RoundState = get("RoundState", "RemoteEvent") :: RemoteEvent,
}

return Remotes
```

Require this module once on the server early (the entry script's first services do), so the remotes exist before clients look for them. Clients that load first simply wait.

## 8.5 Designing who decides

For every feature, ask: *if a cheater controlled this client completely, what could they do with this remote?* Then design so that the answer is "nothing harmful". Three patterns cover most features:

1. **Server-only.** The server detects the event itself and the client never asks. Shard pickup can work like this: the server knows where characters and shards are.
2. **Client requests, server decides.** The client sends an *intent* ("buy Speed"), never a *result* ("I now have Speed level 3"). The server checks the request against its own state and either applies it or refuses.
3. **Client reports, server sanity-checks.** For things only the client can know, such as where it aimed, the server accepts the report only within limits (Chapter 9).

A remote named `GiveShards(amount)` is the classic mistake. Any client can fire it with any amount. The server must never trust a client about anything valuable.

## 8.6 Shard Rush: pickups decided by the server

The `Touched` version from Chapter 6 works but has two problems. `Touched` is computed by whoever owns the physics, and a player's character is owned by their client, so a cheater can generate touches. And the magnet upgrade needs pickups at a distance, which touching cannot express.

The new design is server-only. Several times a second, the server asks the engine which shard parts lie within each player's magnet radius of their character, and collects them:

```lua
--!strict
-- Studio · ServerScriptService/Services/ShardService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Upgrades = require(ReplicatedStorage.Shared.Upgrades)
local Signal = require(ReplicatedStorage.Shared.Signal)

local shardFolder = workspace:WaitForChild("Shards")

local ShardService = {}

-- Fired on the server whenever a player collects a shard: (player, value)
ShardService.collected = Signal.new() :: Signal.Signal<Player, number>

local overlap = OverlapParams.new()
overlap.FilterType = Enum.RaycastFilterType.Include
overlap.FilterDescendantsInstances = { shardFolder }

local CHECK_INTERVAL = 0.1 -- seconds between pickup checks
local accumulated = 0

local function collectFor(player: Player, root: BasePart)
	-- MagnetLevel is an attribute the server itself sets from the saved profile (Chapter 15),
	-- so reading it here is safe: clients cannot change the server's copy.
	local level = player:GetAttribute("MagnetLevel")
	local radius = Upgrades.magnetRadiusFor(if type(level) == "number" then level else 0)
	local parts = workspace:GetPartBoundsInRadius(root.Position, radius, overlap)
	for _, part in parts do
		local shard = part:FindFirstAncestorOfClass("Model")
		if shard and shard.Parent == shardFolder then
			local value = shard:GetAttribute("Value")
			local amount = if type(value) == "number" then value else 1
			local position = part.Position
			shard:Destroy() -- removed at once, so no one else can collect it
			ShardService.collected:fire(player, amount)
			Remotes.ShardCollected:FireAllClients(player, amount, position)
		end
	end
end

local function step(deltaTime: number)
	accumulated += deltaTime
	if accumulated < CHECK_INTERVAL then
		return
	end
	accumulated = 0
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if root and root:IsA("BasePart") and humanoid and humanoid.Health > 0 then
			collectFor(player, root)
		end
	end
end

function ShardService.start()
	RunService.Heartbeat:Connect(step)
end

return ShardService
```

Several details are deliberate:

- `GetPartBoundsInRadius` runs in the engine and only considers parts inside `shardFolder`, so the check costs little even with many players.
- The shard is destroyed *before* anything is announced, so two players in range in the same check cannot both collect it: the second loop iteration finds it gone (`shard.Parent == shardFolder` fails).
- The server still trusts the character's position, which the client controls. Chapter 9 adds a check that the character has not teleported or moved impossibly fast.
- `ShardService.collected` is a server-side `Signal`. Other services (player data, the leaderboard) connect to it without `ShardService` knowing they exist.

## 8.7 The client side: feedback

Clients learn about pickups through `ShardCollected` and show feedback: a sound and a burst at the spot, plus a "+5" for the collecting player. The client does not decide anything here; it only presents what the server did.

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/EffectsController
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)

local localPlayer = Players.LocalPlayer

local EffectsController = {}

local function burstAt(position: Vector3)
	local attachment = Instance.new("Attachment")
	attachment.WorldPosition = position
	attachment.Parent = workspace.Terrain
	local particles = Instance.new("ParticleEmitter")
	particles.Rate = 0
	particles.Speed = NumberRange.new(6, 10)
	particles.Lifetime = NumberRange.new(0.3, 0.6)
	particles.Parent = attachment
	particles:Emit(20)
	task.delay(1, attachment.Destroy, attachment)
end

function EffectsController.start()
	Remotes.ShardCollected.OnClientEvent:Connect(function(who: Player, amount: number, position: Vector3)
		burstAt(position)
		if who == localPlayer then
			print(`+{amount}`) -- Chapter 13 replaces this with a floating label
		end
	end)
end

return EffectsController
```

Parenting an `Attachment` to `workspace.Terrain` is a common way to place a free-standing effect in the world without creating a part.

## 8.8 Shared time

Countdowns are a frequent source of client-server disagreement. Each device's clock differs. `workspace:GetServerTimeNow()` returns the server's clock as seen from either side, kept in sync by the engine, so the server can send "the round ends at time T" and every client counts down to the same moment:

```lua
-- Studio · server announces a round end time
local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)
local ROUND_LENGTH = 120
local endsAt = workspace:GetServerTimeNow() + ROUND_LENGTH
Remotes.RoundState:FireAllClients("playing", endsAt)
```

```lua
-- Studio · client shows the countdown
local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)
local RunService = game:GetService("RunService")

local endsAt = 0
Remotes.RoundState.OnClientEvent:Connect(function(phase: string, time: number)
	if phase == "playing" then
		endsAt = time
	end
end)

RunService.PreRender:Connect(function()
	local remaining = math.max(0, endsAt - workspace:GetServerTimeNow())
	-- update a label with math.ceil(remaining) here (Chapter 13)
end)
```

Send *end times*, not "seconds remaining": a remaining count is stale by the time it arrives, while an end time is correct whenever it arrives.

A player who joins mid-round missed the `FireAllClients`. Either fire `RoundState` to each player in `PlayerAdded`, or store the state as attributes on a replicated object (say `ReplicatedStorage:SetAttribute("RoundEndsAt", endsAt)`), which late joiners receive automatically. Attributes are often the simpler choice for state; remotes suit events.

## 8.9 The server authority model

Roblox's newer *server authority* mode, switched on with `Workspace.AuthorityMode = Server`, changes the bargain in section 8.1. The server simulates everything, including characters, and clients only send inputs; each client predicts a few frames ahead so movement still feels instant, and corrects itself when the server disagrees. It is aimed at competitive games where movement cheats matter. It requires `StreamingEnabled`, deferred signals, the Input Action System and a fixed simulation rate, and simulation code must be written in functions bound with `RunService:BindToSimulation()`. This book uses the classic model, which most games still use, and Chapter 9's checks are written for it. If you build a shooter or a racing game, read the server authority documentation before you start.

## 8.10 Hiding latency

With the server deciding everything, every action costs a round trip: 50 to 300 milliseconds before the player sees the result. Three techniques make that invisible without trusting the client:

- **Immediate feedback, authoritative result.** Show *something* the instant the player acts (a button press animation, a "buying..." state, a sound), then show the real result when the server answers. The feedback promises nothing; the server's reply decides.
- **Optimistic updates with correction.** For likely outcomes, show the result straight away and correct it if the server disagrees. The shop could subtract the cost locally and refresh from the replicated attributes when they arrive; if the server refused, the attribute never changed and the display snaps back. Use this for low-stakes displays, never for anything the player could exploit.
- **Interpolation for others, prediction for yourself.** Roblox already does this for characters: your own character responds instantly (your client simulates it), and other players are smoothed between updates. For custom moving objects you replicate yourself, keep a short buffer of received positions and draw others slightly in the past, interpolating between known points, rather than snapping to each update.

## 8.11 Choosing between attributes, values and remotes

Three ways to get data from the server to clients:

| Mechanism | Late joiners get it? | Change events on the client? | Visible to | Best for |
| --- | --- | --- | --- | --- |
| Attribute on a replicated instance | Yes | `GetAttributeChangedSignal` | Every client that can see the instance | State: round phase, a player's shard count |
| `ValueBase` objects (`IntValue`...) | Yes | `.Changed` | Same | Legacy code and `leaderstats` |
| `RemoteEvent:FireClient` / `FireAllClients` | No | `OnClientEvent` | Only the recipients | Events: "you collected 5", "round ended" |

Rule of thumb: *state* in attributes, *events* through remotes. Private state (one player's inventory others must not see) goes through `FireClient` to that player, or in an instance only that player can see, such as a folder inside their `PlayerGui` created by the server.

## 8.12 Debugging remotes

When a remote "does nothing":

1. **Is the remote the same object on both sides?** A client that waits for `BuyUpgrade` while the server created `Buyupgrade` waits forever. The `Remotes` module removes this class of bug.
2. **Is a handler connected?** Remote events fired before the receiving side connects can be dropped once the queue fills; connect handlers early.
3. **Is the handler erroring?** An error inside `OnServerEvent` appears in the server's Output, not the client's. Switch the Output view.
4. **Is validation rejecting it?** A temporary logpoint on each early `return` shows which check fails.
5. **Is a `RemoteFunction` waiting forever?** If the server's `OnServerInvoke` yields indefinitely, the client's `InvokeServer` never returns. Keep server invoke handlers fast and free of long yields.

## 8.13 Common mistakes

- **Trusting a client's message about what happened.** Clients send intents; servers decide results.
- **Using `InvokeClient`.** A client can hang the server thread. Use events.
- **Sending big tables often.** Send ids and changes, not whole objects.
- **Forgetting late joiners.** State announced only with `FireAllClients` is missed by players who join later; use attributes for state.
- **Assuming order between remotes and replication.** A remote can arrive before or after the property change it describes. If the client needs both, send what it needs in the remote, or wait for the property.
- **Connecting handlers after firing.** In client startup code, connect `OnClientEvent` before anything else so early messages are not lost.

## Exercises

1. A game has a remote `SetWalkSpeed(speed)` that clients fire when they buy speed boots. Explain how a cheater abuses it and redesign the feature using pattern 2 from section 8.5.
2. Write a `RemoteFunction` handler `GetLeaderboard` that returns the top five players' names and shard counts as an array of `{ name: string, shards: number }`. Why is it safe to answer this request from any client?
3. Make `RoundState` survive late joins using the attribute approach from section 8.8. Show both the server and client code.
4. Use `LookDirection` (an `UnreliableRemoteEvent`) so each client sends its camera's look vector ten times a second, and the server passes it on to other clients to turn each character's head. Include a sequence number and ignore stale messages.
5. In `ShardService`, what would go wrong if the order of `shard:Destroy()` and `Remotes.ShardCollected:FireAllClients(...)` were swapped and a yielding call sat between them?
6. Make the shop optimistic: when the player clicks Buy, immediately show the new level and balance on the button, then reconcile with the server's reply. What must happen when the server refuses?
7. Write a client module `Interpolated` that receives `(time, position)` updates for an object at about ten per second and, every frame, places a local copy at the position interpolated for `now - 0.1` seconds. Use `workspace:GetServerTimeNow()` for time.
8. List every remote in Shard Rush so far, with its direction, its arguments and the checks the receiving side performs. Which one would you test first for abuse, and why?
