# Chapter 16: Publishing and running a live game


A game is not finished when it works in Studio. This chapter completes Shard Rush with a round system and filtered player text, walks through publishing, and covers what happens after: updates, analytics, moderation and keeping players.

## 16.1 Shard Rush: rounds

Rounds give the game a rhythm: a short intermission, two minutes of collecting, a winner, repeat. The round service tracks shards collected *this round* (separate from saved shards), publishes the phase and end time as `Workspace` attributes so late joiners see them, and announces the winner through the `RoundState` remote:

```lua
--!strict
-- Studio · ServerScriptService/Services/RoundService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ShardService = require(ServerScriptService.Services.ShardService)

local INTERMISSION = 15
local ROUND_LENGTH = 120
local MIN_PLAYERS = 1

local RoundService = {}

local roundScores: { [Player]: number } = {}
local playing = false

local function setPhase(phase: string, endsAt: number?)
	workspace:SetAttribute("RoundPhase", phase)
	workspace:SetAttribute("RoundEndsAt", endsAt)
end

local function waitUntil(endsAt: number)
	while workspace:GetServerTimeNow() < endsAt do
		task.wait(0.25)
	end
end

local function pickWinner(): Player?
	local best: Player? = nil
	local bestScore = 0
	for player, score in roundScores do
		if player.Parent ~= nil and score > bestScore then
			best, bestScore = player, score
		end
	end
	return best
end

local function runRound()
	-- Intermission
	while #Players:GetPlayers() < MIN_PLAYERS do
		setPhase("waiting", nil)
		task.wait(1)
	end
	local intermissionEnds = workspace:GetServerTimeNow() + INTERMISSION
	setPhase("intermission", intermissionEnds)
	waitUntil(intermissionEnds)

	-- Play
	table.clear(roundScores)
	playing = true
	local roundEnds = workspace:GetServerTimeNow() + ROUND_LENGTH
	setPhase("playing", roundEnds)
	Remotes.RoundState:FireAllClients("playing", roundEnds)
	waitUntil(roundEnds)
	playing = false

	-- Results
	local winner = pickWinner()
	setPhase("ended", nil)
	Remotes.RoundState:FireAllClients("ended", winner)
	task.wait(5)
end

function RoundService.start()
	ShardService.collected:connect(function(player: Player, amount: number)
		if playing then
			roundScores[player] = (roundScores[player] or 0) + amount
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		roundScores[player] = nil
	end)
	while true do
		local ok, err = pcall(runRound)
		if not ok then
			warn("Round failed:", err)
			task.wait(5)
		end
	end
end

return RoundService
```

Shards still spawn and can be collected between rounds (they count towards saved shards, not the round), which keeps players busy during intermission. Wrapping each round in `pcall` means one bug cannot stop rounds for the rest of the server's life.

The HUD from Chapter 10 already reads `RoundEndsAt`; extend it to show `RoundPhase` ("Next round in 0:12", "Collect!", "Round over") as Exercise 1.

## 16.2 Filtering player text

Shard Rush lets players set a short *title* shown above their head ("Shard Hunter"). Any text a player writes that other players will see must be filtered by Roblox before display; if Roblox finds a game showing unfiltered user text, the game can be taken down until it is fixed. Filtering happens on the server with `TextService:FilterStringAsync`, which returns a `TextFilterResult`:

```lua
--!strict
-- Studio · ServerScriptService/Services/TitleService
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Validate = require(ReplicatedStorage.Shared.Validate)
local RateLimiter = require(ReplicatedStorage.Shared.RateLimiter)

local MAX_TITLE_LENGTH = 24
local limiter = RateLimiter.new(2, 1 / 10, os.clock) -- two changes, then one per ten seconds

local TitleService = {}

local function filterForEveryone(text: string, fromUserId: number): string?
	local ok, result = pcall(function()
		local filterResult = TextService:FilterStringAsync(text, fromUserId)
		return filterResult:GetNonChatStringForBroadcastAsync()
	end)
	if ok and type(result) == "string" then
		return result
	end
	warn("Filtering failed:", result)
	return nil -- if filtering fails, show nothing rather than unfiltered text
end

function TitleService.start()
	local setTitle = (Remotes :: any).SetTitle :: RemoteEvent
	setTitle.OnServerEvent:Connect(function(player: Player, rawText: unknown)
		if not limiter:allow(player) then
			return
		end
		if not Validate.shortString(rawText, MAX_TITLE_LENGTH) then
			return
		end
		local filtered = filterForEveryone(rawText :: string, player.UserId)
		if filtered and player.Parent ~= nil then
			player:SetAttribute("Title", filtered)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		limiter:forget(player)
	end)
end

return TitleService
```

Add `SetTitle = get("SetTitle", "RemoteEvent") :: RemoteEvent` to the `Remotes` module. Clients show each player's `Title` attribute in a `BillboardGui` above their head. The filtered string has hashes (`####`) where text was removed.

Two rules: filter when the text is *submitted*, not as each letter is typed; and filter again whenever the audience changes. A title saved in the data store and shown next session must be filtered again when it is loaded, because filtering rules and the viewers change. Use `GetNonChatStringForUserAsync(toUserId)` instead when text is shown to one specific player, which lets Roblox apply that viewer's settings.

## 16.3 Before you publish: a release checklist

Walk through this with at least two players (Studio's **Start** with two or more players, then a private live server):

- [ ] A new player can join, understand the goal in under a minute, collect shards and buy an upgrade.
- [ ] Progress saves: buy an upgrade, leave, rejoin a different server; it is there.
- [ ] Leaving and rejoining quickly does not lose or duplicate progress (session lock).
- [ ] The Double Shards pass and the 250 Shards product work in test mode; the bundle is granted once even if you stop the server mid-purchase.
- [ ] Two players racing for one shard: only one gets it.
- [ ] A player who joins mid-round sees the correct timer.
- [ ] The game is playable with touch, gamepad and keyboard; buttons are reachable on a phone screen.
- [ ] Every text a player can write is filtered.
- [ ] Developer Console shows no errors and memory levels off after 20 minutes.
- [ ] Studio's data store access is turned off in the published place, or the test place is separate.

## 16.4 Publishing

**File ⟩ Publish to Roblox** uploads the place. Then, in Studio's **Game Settings** or the Creator Hub:

- **Basic info.** Name, description, genre. Write the description for players: what you do, in a sentence.
- **Icon and thumbnails.** The icon (512 by 512) and up to several thumbnails or videos are your shop window. They decide whether anyone clicks.
- **Devices.** Choose which devices the experience supports. Shard Rush works on phone, tablet, computer and console.
- **Places and servers.** Maximum players per server, and how Roblox fills servers. Small arenas suit 8 to 12 players.
- **Maturity & Compliance questionnaire.** Required before an experience can be public. You answer questions about the content (violence, blood, crude humour, social features, and so on), and Roblox assigns a content maturity label that decides which players can see the game. Answer honestly; inaccurate answers can lead to moderation.
- **Privacy.** Start **Private** and test in a live server yourself. Then make it public, or share with friends first.
- **Monetization.** Create passes and products (Chapter 13) once the place is published, and put their real ids into `Config`.

Publishing a new version does not update running servers. Players in old servers keep the old code until those servers empty. To move everyone onto the new version, use the experience's **Restart servers for updates** option in the Creator Hub (Roblox migrates players to new servers), which is why the session lock and `BindToClose` saving from Chapter 12 matter: every update is a mass server shutdown.

## 16.5 After launch: analytics

The Creator Hub's analytics show how players behave:

- **Retention**: what share of new players come back after one day, seven days, thirty days. Day-1 retention is the clearest signal of whether your first minutes work.
- **Engagement**: session length, sessions per player, concurrent players over time.
- **Monetization**: revenue, paying users, average revenue per player, and the economy events you logged with `AnalyticsService` (Chapter 15).
- **Performance**: client crash rates, frame rates and memory by device, server performance. Phone crash rates point straight at memory problems.
- **Funnels**: where new players drop out. If many never buy their first upgrade, make the first one cheaper or the shop easier to find.

Change one thing at a time and watch the numbers. Roblox also offers experiments for comparing versions with real players; read the current Creator Hub documentation for how to set one up.

## 16.6 Moderation and community

Roblox moderates the platform: players report abuse, chat is filtered, uploaded assets are reviewed. Inside your game you are responsible for your own rules:

- **Bans.** `Players:BanAsync(config)` bans users from your experience (optionally across alt accounts and for a set duration) and `Players:UnbanAsync` lifts bans; both are server-only and recorded by Roblox, so you do not need your own ban data store. Ban sparingly and keep a record of why.
- **Admin tools.** Restrict admin commands by `UserId` (or by group rank) in server code; never trust a client claim to be an admin.
- **Communication.** A Roblox group for your game, update notes, and a place to report bugs keep players informed and coming back.

## 16.7 Where to go from here

Shard Rush is small on purpose. Natural next steps, each building on a chapter:

- **More places**: a lobby and several arena places, with `TeleportService` and data that travels with players (Chapters 6 and 12).
- **Cross-server features**: live global leaderboards and matchmaking with `MemoryStoreService` (Chapter 12).
- **NPC opponents** that compete for shards, using `PathfindingService` and the ideas in the *Game AI* book (Chapter 14's Parallel Luau for many of them).
- **Cosmetics** sold as passes or earned, shown on characters (Chapters 11 and 13).
- **Localisation** into the languages your analytics show players speak (Chapter 10).

The habits matter more than the features: the server decides, rules live in tested modules, every remote is validated, saves are locked and versioned, purchases are granted once, and you measure before you optimise. Games built that way grow without falling over.

## Exercises

1. Extend the HUD so it shows the round phase: "Waiting for players", "Next round in 0:12", "Collect!" with the timer, and "Round over" with the winner's display name.
2. Give the round winner a bonus of 50 saved shards. Where should the code live, and what must happen if the winner leaves between the end of the round and the bonus being applied?
3. Save players' titles in their profile (schema version 4), and filter them again on load before showing them. Write the migration.
4. Write a server-only admin command, available to your own `UserId`, that bans a player from the experience for one day using `Players:BanAsync`, with a reason. Which fields of the ban configuration do you need?
5. Your day-1 retention is low and the funnel shows half of new players never collect a shard. Suggest three changes to the first minute of Shard Rush and how you would measure each.
