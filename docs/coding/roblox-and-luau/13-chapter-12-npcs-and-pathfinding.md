# Chapter 12: NPCs and pathfinding


Non-player characters fill worlds: shopkeepers, enemies, wandering animals, rival collectors. This chapter covers building an NPC, keeping it under the server's control, moving it with `PathfindingService` around obstacles, and giving it simple decision making. Shard Rush gains **Scavengers**: drones that compete with players for shards, so even a server with one player feels like a race. For deeper AI techniques (behaviour trees, utility AI, steering), see the *Game AI* book in this library.

## 12.1 Building an NPC

The quickest NPC is a character rig. In Studio, the **Avatar** tab's **Rig Builder** inserts a dummy (R15 or R6, blocky or a user's avatar) into Workspace: a `Model` with body parts, `Motor6D` joints, a `HumanoidRootPart` and a `Humanoid`. Move it to `ServerStorage/NPCTemplates` and clone it when needed, as with any template.

Two choices shape the rest:

- **`Humanoid` or `AnimationController`.** A `Humanoid` gives you walking, jumping, health, `MoveTo` and default physics for legs. It is the easy path for anything human-shaped. An `AnimationController` (with an `Animator` inside) plays animations on any rig without humanoid behaviour, and is lighter for creatures, vehicles and drones that you move yourself.
- **Who owns its physics.** An unanchored NPC near a player is, by default, simulated by that player's client (Chapter 10). A cheater could then teleport your NPCs. Give the server ownership:

```lua
-- Studio · server keeps NPC physics
local function claimForServer(npc: Model)
	local root = npc:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		root:SetNetworkOwner(nil)
	end
end
```

`SetNetworkOwner` sets ownership for the whole assembly, so calling it on the root part covers the rig. The cost is that NPC movement is simulated on the server and replicated, which is right for anything that matters to gameplay.

NPCs do not animate by themselves. A player's character gets the `Animate` script automatically; an NPC needs a copy. The usual trick is to start a test, copy the `Animate` script from your own character, stop, and paste it into the NPC template. It plays walk and idle animations from the humanoid's movement.

## 12.2 Moving with MoveTo

`Humanoid:MoveTo(position)` walks towards a point in a straight line. `Humanoid.MoveToFinished` fires with `true` when it arrives or `false` if it gave up (a single `MoveTo` stops trying after about eight seconds):

```lua
--!strict
-- Studio · walk to a point and wait
local function walkTo(humanoid: Humanoid, target: Vector3): boolean
	humanoid:MoveTo(target)
	return humanoid.MoveToFinished:Wait()
end
```

Straight lines walk into walls. For anything but open ground, compute a path.

## 12.3 PathfindingService

`PathfindingService` finds a route around obstacles for an agent of a given size:

```lua
--!strict
-- Studio · computing a path
local PathfindingService = game:GetService("PathfindingService")

local path = PathfindingService:CreatePath({
	AgentRadius = 2,       -- how wide the agent is (default 2)
	AgentHeight = 5,       -- how tall (default 5)
	AgentCanJump = true,   -- may the path use jumps (default true)
	AgentCanClimb = false, -- may it climb TrussParts (default false)
	WaypointSpacing = 4,   -- distance between waypoints (default 4)
	Costs = {
		Water = 20,          -- avoid water: 20 times as costly as normal ground
		DangerZone = math.huge, -- never enter regions labelled DangerZone
	},
})

local function computeRoute(from: Vector3, to: Vector3): { PathWaypoint }?
	local ok, err = pcall(function()
		path:ComputeAsync(from, to)
	end)
	if not ok then
		warn("path compute failed:", err)
		return nil
	end
	if path.Status ~= Enum.PathStatus.Success then
		return nil -- no route exists (target unreachable)
	end
	return path:GetWaypoints()
end
```

Each `PathWaypoint` has a `Position`, an `Action` (`Enum.PathWaypointAction.Walk` or `Jump`, among others) and a `Label`, which names special segments such as climbing or custom links.

You can shape paths in the world:

- **`Costs`** keys can be material names (`Water`, `Mud`) or labels you set on **`PathfindingModifier`** instances placed inside parts: a modifier labelled `DangerZone` in a lava region, with cost `math.huge`, makes agents walk around it. A modifier with `PassThrough = true` lets paths go through an obstacle, such as a door the NPC can open.
- **`PathfindingLink`** connects two attachments (across a gap, onto a boat, through a teleporter) with a label your movement code can react to.

Computing a path yields and costs server time. Compute when the target changes, not every frame.

## 12.4 Following a path

The follower walks waypoint to waypoint, jumps where told, and recomputes if something blocks the path ahead. `path.Blocked` fires with the index of the blocked waypoint; recompute only if that is still ahead of the agent:

```lua
--!strict
-- Studio · following waypoints
local function followRoute(humanoid: Humanoid, path: Path, waypoints: { PathWaypoint }, isStillWanted: () -> boolean): boolean
	local blocked = false
	local index = 2 -- waypoint 1 is the starting point
	local connection = path.Blocked:Connect(function(blockedIndex: number)
		if blockedIndex >= index then
			blocked = true
		end
	end)

	local arrived = true
	while index <= #waypoints do
		if blocked or not isStillWanted() then
			arrived = false
			break
		end
		local waypoint = waypoints[index]
		if waypoint.Action == Enum.PathWaypointAction.Jump then
			humanoid.Jump = true
		end
		humanoid:MoveTo(waypoint.Position)
		local reached = humanoid.MoveToFinished:Wait()
		if not reached then
			arrived = false
			break
		end
		index += 1
	end

	connection:Disconnect()
	return arrived
end
```

`isStillWanted` lets the caller abandon the trip (the target shard was collected by someone else). Roblox's documentation also shows a variant that calls `Humanoid:Move` towards each waypoint and checks arrival in a `Heartbeat` handler, which avoids `MoveTo`'s timeout and gives smoother turns; use it when you need fine control.

## 12.5 Deciding what to do

An NPC needs a decision loop: look at the world, choose a goal, act, repeat. For simple characters, a state machine (Chapter 4) is clear and debuggable:

```text
idle ──(shard available)──> seeking ──(arrived)──> collecting ──> idle
  ^                            │
  └────(target gone/stuck)─────┘
```

Two problems appear as soon as there are several NPCs:

- **Everyone chases the same target.** Keep a *claims* table: when an NPC picks a shard, it claims it, and others skip claimed shards.
- **Everyone thinks at once.** Twenty NPCs computing paths in the same frame cause a spike. Give each NPC a random offset for its think timer, so work spreads across frames.

Choosing "the nearest unclaimed shard within range" is pure logic, so it lives in the tested `Nearest` module, written on plain `{x, y, z}` tables so it runs outside Roblox:

```lua
--!strict
-- Nearest: pick the closest candidate to a point, optionally within a radius,
-- skipping candidates already claimed. Used by Scavenger NPCs to choose a shard.
-- Positions are plain {x, y, z} tables so the module runs outside Roblox.

export type Point = { x: number, y: number, z: number }
export type Candidate<T> = { item: T, position: Point }

local Nearest = {}

function Nearest.find<T>(origin: Point, candidates: { Candidate<T> }, maxDistance: number?, isClaimed: ((T) -> boolean)?): T?
	local best: T? = nil
	local bestSq = if maxDistance then maxDistance * maxDistance else math.huge
	for _, candidate in candidates do
		if isClaimed and isClaimed(candidate.item) then
			continue
		end
		local dx = candidate.position.x - origin.x
		local dy = candidate.position.y - origin.y
		local dz = candidate.position.z - origin.z
		local sq = dx * dx + dy * dy + dz * dz
		if sq < bestSq or (best == nil and sq <= bestSq) then -- the first of equal candidates wins
			best, bestSq = candidate.item, sq
		end
	end
	return best
end

return Nearest
```

## 12.6 Shard Rush: Scavengers

Scavengers are small hovering drones built on a rig with an `AnimationController` and a `Humanoid` for movement (a humanoid with a simple body works fine; give it `HipHeight` so it floats). The server spawns a few per arena, more when fewer players are present, and they collect shards exactly as players do, through the same rule: a shard is destroyed the moment it is claimed by whoever reaches it.

```lua
--!strict
-- Studio · ServerScriptService/Services/ScavengerService
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Nearest = require(ReplicatedStorage.Shared.Nearest)

local shardFolder = workspace:WaitForChild("Shards")
local template = ServerStorage:WaitForChild("NPCTemplates"):WaitForChild("Scavenger") :: Model
local spawnPoint = workspace:WaitForChild("Arena"):WaitForChild("ScavengerSpawn") :: BasePart

local MAX_SCAVENGERS = 4
local SEARCH_RADIUS = 80
local PICKUP_DISTANCE = 4

local ScavengerService = {}

local claims: { [Model]: Model } = {} -- shard -> scavenger that claimed it
local scavengers: { Model } = {}

local function toPoint(v: Vector3): Nearest.Point
	return { x = v.X, y = v.Y, z = v.Z }
end

local function chooseShard(from: Vector3): Model?
	local candidates = {}
	for _, shard in shardFolder:GetChildren() do
		if shard:IsA("Model") and shard.PrimaryPart then
			table.insert(candidates, { item = shard, position = toPoint(shard.PrimaryPart.Position) })
		end
	end
	return Nearest.find(toPoint(from), candidates, SEARCH_RADIUS, function(shard)
		return claims[shard] ~= nil
	end)
end

local function release(npc: Model)
	for shard, owner in claims do
		if owner == npc then
			claims[shard] = nil
		end
	end
end

local function think(npc: Model, humanoid: Humanoid, root: BasePart)
	local shard = chooseShard(root.Position)
	if shard == nil or shard.PrimaryPart == nil then
		task.wait(1)
		return
	end
	claims[shard] = npc
	local path = PathfindingService:CreatePath({ AgentRadius = 1.5, AgentHeight = 4, AgentCanJump = false })
	local ok = pcall(function()
		path:ComputeAsync(root.Position, (shard.PrimaryPart :: BasePart).Position)
	end)
	if ok and path.Status == Enum.PathStatus.Success then
		local waypoints = path:GetWaypoints()
		for i = 2, #waypoints do
			if shard.Parent ~= shardFolder then
				break -- someone else took it
			end
			humanoid:MoveTo(waypoints[i].Position)
			if not humanoid.MoveToFinished:Wait() then
				break
			end
		end
		-- Collect only if it is still there and we are really close.
		local primary = shard.PrimaryPart
		if shard.Parent == shardFolder and primary and (primary.Position - root.Position).Magnitude <= PICKUP_DISTANCE then
			shard:Destroy()
		end
	end
	claims[shard] = nil
end

local function spawnScavenger()
	local npc = template:Clone()
	npc:PivotTo(spawnPoint.CFrame + Vector3.new(math.random(-6, 6), 3, math.random(-6, 6)))
	npc.Parent = workspace
	local humanoid = npc:FindFirstChildOfClass("Humanoid") :: Humanoid
	local root = npc:FindFirstChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)
	table.insert(scavengers, npc)

	task.spawn(function()
		task.wait(math.random() * 2) -- stagger thinking across scavengers
		while npc.Parent ~= nil and humanoid.Health > 0 do
			think(npc, humanoid, root)
			task.wait(0.2)
		end
		release(npc)
	end)
end

local function desiredCount(): number
	-- More scavengers when the server is quiet, none when it is full.
	return math.clamp(MAX_SCAVENGERS - #Players:GetPlayers() + 1, 0, MAX_SCAVENGERS)
end

function ScavengerService.start()
	while true do
		for i = #scavengers, 1, -1 do
			if scavengers[i].Parent == nil then
				table.remove(scavengers, i)
			end
		end
		while #scavengers < desiredCount() do
			spawnScavenger()
		end
		while #scavengers > desiredCount() do
			local npc = table.remove(scavengers) :: Model
			release(npc)
			npc:Destroy()
		end
		task.wait(5)
	end
end

return ScavengerService
```

Notes on the design:

- Scavengers and players share one rule (a shard is gone once destroyed), so there are no races to resolve: whoever's code destroys it first wins, and everyone else sees `shard.Parent ~= shardFolder`.
- Claims stop two scavengers chasing the same shard, but deliberately do not stop players: a player can steal a scavenger's target, which feels fair and fun.
- A new path object per trip is simple. With many NPCs, reuse one `Path` per NPC, and compute paths in parallel actors (Chapter 18) if profiling shows the cost matters.
- The shard spawner and the round service do not know scavengers exist. Shards collected by scavengers fire no `ShardService.collected` signal, because no player earned them.

## 12.7 Making NPCs feel alive

Small touches matter more than clever AI:

- **Face where you are going.** A humanoid turns automatically when walking; a hovering drone with `AutoRotate` off can be turned with `AlignOrientation` towards its target.
- **Pause and look around.** A short random wait between goals reads as thinking.
- **React to players.** A scavenger that zips away when a player comes close, or chases briefly when a player steals its shard, gives the arena personality.
- **Sound and effects on the client.** Drones' hum and pickup sparkles should play on clients, driven by replicated state, not on the server.

## 12.8 Common mistakes

- **Leaving NPC ownership automatic.** Clients then simulate your NPCs, and they jitter or can be manipulated.
- **Computing paths every frame.** Pathfinding is expensive. Recompute on events: a new target, a `Blocked` path, or every few seconds at most.
- **Ignoring `path.Status`.** An unreachable target returns no useful waypoints; check for `Enum.PathStatus.Success`.
- **Waiting forever.** `MoveToFinished:Wait()` returns after `MoveTo`'s timeout, but your loop must still handle a target that vanished or an NPC that died mid-trip.
- **One script per NPC.** As with tagged parts, one service managing all NPCs is easier to debug and cheaper than a script in each.

## Exercises

1. Make a wandering NPC that walks to a random point within 30 studs of its home every few seconds, using pathfinding, and returns home if it wanders more than 60 studs away.
2. Add a `PathfindingModifier` labelled `Lava` to a hazard region and set its cost so Scavengers never path through it. Where do you put the cost?
3. Give each Scavenger a `Carried` attribute that counts collected shards, and show it above the drone with a `BillboardGui` on the client.
4. Change `chooseShard` to prefer higher-value shards: score each shard as `value / (distance + 10)` and pick the best. Write the scoring as a pure function and test it.
5. Measure: with eight Scavengers, wrap `think` in `debug.profilebegin`/`debug.profileend` and find it in the MicroProfiler. Where does most of the time go?
