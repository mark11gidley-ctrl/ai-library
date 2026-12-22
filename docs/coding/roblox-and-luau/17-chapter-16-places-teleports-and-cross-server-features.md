# Chapter 16: Places, teleports and cross-server features


One server holds at most a few dozen players, but an experience can run thousands of servers at once and contain several places. This chapter covers teleporting players between places and servers, passing data along, talking between servers with `MessagingService`, sharing fast-changing data with `MemoryStoreService`, and awarding badges. Shard Rush gains a lobby, a live global leaderboard, a cross-server announcement when someone finds an epic shard, and badges.

## 16.1 Experiences, places and servers

An experience has one *start place*, where players arrive when they click Play, and may have more places: a lobby and several arenas, a hub and dungeons. Add places in Studio's **Asset Manager** (or the Creator Hub), and publish each one. All places in an experience share its data stores, memory stores, badges, products and passes.

Each place runs as many servers as it needs. Roblox chooses which server a joining player lands in; teleports let *you* choose: a specific place, a specific server, or a *reserved server* that only your teleports can reach (private matches, dungeon runs).

## 16.2 Teleporting

Teleports happen on the server with `TeleportService:TeleportAsync(placeId, players, teleportOptions?)`. It yields, can fail, and should be retried:

```lua
--!strict
-- Studio · ServerScriptService/Services/TeleportHelper
local TeleportService = game:GetService("TeleportService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Retry = require(ReplicatedStorage.Shared.Retry)

local TeleportHelper = {}

function TeleportHelper.send(placeId: number, players: { Player }, options: TeleportOptions?): boolean
	local ok, err = Retry.call(function()
		return TeleportService:TeleportAsync(placeId, players, options)
	end, { attempts = 5, baseDelay = 1, maxDelay = 4, wait = task.wait })
	if not ok then
		warn(`Teleport to {placeId} failed: {err}`)
	end
	return ok
end

-- Some teleports fail after starting, without an error from TeleportAsync.
TeleportService.TeleportInitFailed:Connect(function(player: Player, result: Enum.TeleportResult, message: string)
	warn(`Teleport failed for {player.UserId}: {result.Name} {message}`)
	-- Flooded: retry after a longer wait. Failure: retry soon. Other results: report, do not retry.
end)

return TeleportHelper
```

`TeleportOptions` chooses the destination server and carries data:

- `ServerInstanceId` targets a specific public server (to join a friend, for example).
- `ReservedServerId` targets a reserved server. Generate an id with `HttpService:GenerateGUID(false)` and reuse it for every teleport that should reach the same server, such as all members of one match.
- `SetTeleportData(data)` attaches a table that arrives with the player.

On arrival, read the data on the server in `PlayerAdded` with `player:GetJoinData().TeleportData`, or on the client with `TeleportService:GetLocalPlayerTeleportData()`.

**Teleport data is not secure.** It passes through the client, unencrypted, and a cheater can change it. Use it for harmless hints (which arena was chosen, a party id to group players), never for currency, inventory or permissions. Valuable state travels through data stores: the old server saves when the player leaves, and the new server loads. Chapter 15's session lock makes that hand-over safe: the new server waits until the old server's final save has released the lock.

Teleports work in Studio's Test and Team Test modes (the destination opens as another test server), but only between places in the same experience, and some features, such as private server teleports, do not.

## 16.3 MessagingService: talking between servers

`MessagingService` lets servers of the same experience publish messages on named topics and subscribe to them:

```lua
--!strict
-- Studio · cross-server publish and subscribe
local MessagingService = game:GetService("MessagingService")

local ok, connection = pcall(function()
	return MessagingService:SubscribeAsync("Announcements", function(message)
		-- message.Data is what was published; message.Sent is the Unix time it was sent
		print("announcement:", message.Data, "sent at", message.Sent)
	end)
end)

local function announce(text: string)
	pcall(function()
		MessagingService:PublishAsync("Announcements", text)
	end)
end
```

Its limits shape what it is for:

- **Best effort.** Delivery is not guaranteed and usually takes a second or two. Never rely on it for anything that must happen, such as granting items.
- **Small.** Messages are at most 1 kB; topic names 1 to 80 characters.
- **Rate-limited.** A server may send `600 + 240 × players` messages per minute; each topic can receive `40 + 80 × servers` per minute across the experience.

Good uses: global announcements, "a friend joined server X", invalidating caches, admin commands to every server ("shut down for update in 5 minutes"). Bad uses: anything transactional, anything high-frequency.

## 16.4 MemoryStoreService: shared, fast, temporary

Memory stores (introduced in Chapter 15) hold data shared by all servers, with low latency and automatic expiry (at most 45 days). Three structures:

- **Sorted maps**: key-value pairs kept in order, by key or by an optional *sort key*. Live leaderboards, server lists.
- **Queues**: first-in, first-out lists with invisibility timeouts. Matchmaking queues, job queues.
- **Hash maps**: unordered key-value storage at higher volume. Shared caches, counters.

A sorted map's main calls:

| Call | Effect |
| --- | --- |
| `MemoryStoreService:GetSortedMap(name)` | Get a map |
| `map:SetAsync(key, value, expiration, sortKey?)` | Set a value, alive for `expiration` seconds, ordered by `sortKey` if given |
| `map:GetAsync(key)` | Returns the value and sort key |
| `map:UpdateAsync(key, transform, expiration)` | Read-modify-write, retried on conflict; return `nil` to cancel |
| `map:GetRangeAsync(direction, count, lower?, upper?)` | Up to 200 items in order |
| `map:RemoveAsync(key)` | Delete |

Memory stores have their own request and memory quotas, which grow with the number of players in the experience. Treat failures like data store failures: `pcall`, and degrade gracefully (show the last good leaderboard).

## 16.5 Badges

Badges are achievements shown on a player's profile. Create them in the Creator Hub, in your experience's badges section (they need an icon, name and description; check the Creator Hub for current limits and any cost), then award them from the server:

```lua
--!strict
-- Studio · awarding a badge once
local BadgeService = game:GetService("BadgeService")

local function awardOnce(player: Player, badgeId: number)
	task.spawn(function()
		local okHas, has = pcall(BadgeService.UserHasBadgeAsync, BadgeService, player.UserId, badgeId)
		if okHas and not has then
			local okAward, err = pcall(BadgeService.AwardBadgeAsync, BadgeService, player.UserId, badgeId)
			if not okAward then
				warn(`Badge {badgeId} award failed for {player.UserId}: {err}`)
			end
		end
	end)
end
```

Rules from the reference: `AwardBadgeAsync` runs only on the server, only for a player currently in the experience, only for an enabled badge belonging to this experience, and is rate-limited (`50 + 35 × users` per minute). It returns `true` when awarded. Checking `UserHasBadgeAsync` first avoids wasted calls; Roblox does not award a badge twice either way. The older `AwardBadge` and `UserHasBadge` names are deprecated.

Award badges for genuine achievements ("Collected an epic shard", "Won a round", "Reached 10,000 shards"), not just for joining; players value badges that mean something.

## 16.6 Shard Rush: a lobby and arenas

Shard Rush becomes two places: a **Lobby** (the start place), where players gather, see the leaderboards and buy upgrades, and an **Arena** place where rounds run. A portal pad in the lobby groups waiting players and sends them together to a reserved arena server:

```lua
--!strict
-- Studio · Lobby place: ServerScriptService/Services/PortalService
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local TeleportHelper = require(ServerScriptService.Services.TeleportHelper)

local ARENA_PLACE_ID = 0 -- your Arena place id
local GROUP_SIZE = 6
local WAIT_TIME = 20

local PortalService = {}
local waiting: { Player } = {}

local function launch()
	local group = table.clone(waiting)
	table.clear(waiting)
	if #group == 0 then
		return
	end
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = HttpService:GenerateGUID(false)
	options:SetTeleportData({ arena = "Crystal Caves" }) -- harmless hint only
	TeleportHelper.send(ARENA_PLACE_ID, group, options)
end

function PortalService.join(player: Player)
	if table.find(waiting, player) then
		return
	end
	table.insert(waiting, player)
	if #waiting >= GROUP_SIZE then
		launch()
	end
end

function PortalService.start()
	Players.PlayerRemoving:Connect(function(player)
		local i = table.find(waiting, player)
		if i then
			table.remove(waiting, i)
		end
	end)
	task.spawn(function()
		while true do
			task.wait(WAIT_TIME)
			launch() -- send whoever is waiting, even if the group is not full
		end
	end)
end

return PortalService
```

The arena place reads the teleport data for display, and loads each player's profile through the same `PlayerDataService`: progress follows players between places because both places use the same data store. When a round ends, the arena can send players back to the lobby with `TeleportAsync(LOBBY_PLACE_ID, players)`. Share code between the two places with packages or Rojo (Chapter 19), so they never run different versions of `DataSchema`.

## 16.7 Shard Rush: a live global leaderboard

Chapter 15's all-time leaderboard updates every couple of minutes from an ordered data store. A *live* board of the best collectors in the last hour, across all servers, uses a memory store sorted map with the player's score as the sort key:

```lua
--!strict
-- Studio · ServerScriptService/Services/LiveBoardService
local MemoryStoreService = game:GetService("MemoryStoreService")
local ServerScriptService = game:GetService("ServerScriptService")

local ShardService = require(ServerScriptService.Services.ShardService)

local board = MemoryStoreService:GetSortedMap("LiveTopCollectors")
local EXPIRY = 60 * 60 -- entries vanish an hour after their last update

local LiveBoardService = {}
LiveBoardService.top = {} :: { { name: string, score: number } }

local pending: { [Player]: number } = {} -- shards collected since the last flush

local function flush()
	for player, amount in pending do
		pending[player] = nil
		local key = tostring(player.UserId)
		pcall(function()
			board:UpdateAsync(key, function(old: any, oldSortKey: any)
				local score = (if type(oldSortKey) == "number" then oldSortKey else 0) + amount
				return { name = player.DisplayName }, score -- value, then new sort key
			end, EXPIRY)
		end)
	end
end

local function refresh()
	local ok, items = pcall(function()
		return board:GetRangeAsync(Enum.SortDirection.Descending, 10)
	end)
	if ok then
		local top = {}
		for _, item in items do
			table.insert(top, { name = item.value.name, score = item.sortKey })
		end
		LiveBoardService.top = top
	end
end

function LiveBoardService.start()
	ShardService.collected:connect(function(player, amount)
		pending[player] = (pending[player] or 0) + amount
	end)
	while true do
		task.wait(15)
		flush()   -- batch: one update per active player every 15 seconds
		refresh()
	end
end

return LiveBoardService
```

Batching matters: writing on every pickup would burn the memory store quota with a busy server. Fifteen seconds of delay is invisible on a leaderboard.

## 16.8 Shard Rush: announcements and badges

When anyone, anywhere, collects an epic shard, every server shows a ticker message, and the collector earns a badge the first time:

```lua
--!strict
-- Studio · ServerScriptService/Services/AnnouncementService
local MessagingService = game:GetService("MessagingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local BadgeService = game:GetService("BadgeService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ShardService = require(ServerScriptService.Services.ShardService)

local TOPIC = "EpicShards"
local EPIC_BADGE_ID = 0 -- your badge id
local EPIC_VALUE = 25

local AnnouncementService = {}

function AnnouncementService.start()
	local announce = (Remotes :: any).Announcement :: RemoteEvent

	pcall(function()
		MessagingService:SubscribeAsync(TOPIC, function(message)
			if type(message.Data) == "string" and #message.Data <= 100 then
				announce:FireAllClients(message.Data)
			end
		end)
	end)

	ShardService.collected:connect(function(player: Player, amount: number)
		if amount < EPIC_VALUE then
			return
		end
		task.spawn(function()
			pcall(MessagingService.PublishAsync, MessagingService, TOPIC,
				`{player.DisplayName} found an epic shard!`)
			local okHas, has = pcall(BadgeService.UserHasBadgeAsync, BadgeService, player.UserId, EPIC_BADGE_ID)
			if okHas and not has then
				pcall(BadgeService.AwardBadgeAsync, BadgeService, player.UserId, EPIC_BADGE_ID)
			end
		end)
	end)
end

return AnnouncementService
```

Display names are already moderated by Roblox, so the announcement text needs no further filtering; any text players type themselves would (Chapter 21). The subscriber checks the message type and length anyway: other servers run your code, but defensive checks cost nothing. Epic shards are rare (2%), so the publish rate stays far below the limits; if a future event made them common, rate-limit announcements per server.

## 16.9 Common mistakes

- **Trusting teleport data.** It passes through the client. Never put anything valuable in it.
- **Saving after the teleport starts.** A player leaving by teleport triggers `PlayerRemoving` like any other exit, and your normal final save runs. Do not add a second save in the teleport code that could race with it.
- **Using MessagingService as a database.** Messages can be lost. Use it for notifications; keep state in data or memory stores.
- **Writing memory stores on every event.** Batch and flush on a timer.
- **Awarding badges from the client.** It fails; badges are awarded on the server.

## Exercises

1. Add a "Return to lobby" `ProximityPrompt` in the arena that teleports the player who triggers it back to the lobby place, with retries.
2. Make party play work: a lobby `PartyService` lets one player invite others, and the portal teleports a whole party into the same reserved server. Which `TeleportOptions` property keeps them together?
3. Write `ServerListService` for the lobby that every 30 seconds writes this server's player count to a memory store sorted map (key: `game.JobId`, expiring after 60 seconds), and shows the five busiest servers. Why does the expiry matter?
4. Award a "Shard Tycoon" badge when a player's `totalCollected` passes 10,000. Where in the code should the check live so it runs at the right moment and not on every frame?
5. An admin wants to send a message to every server: "Servers restarting for an update in 2 minutes". Write the server code, and restrict who can trigger it.
