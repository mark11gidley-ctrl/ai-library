# Chapter 20: Frameworks and community libraries


The Roblox community has built libraries for almost every hard problem in this book: saving data, async code, cleanup, networking, reactive interface. Knowing them saves weeks; using them blindly costs you understanding and control. This chapter surveys the most widely used ones, shows how to evaluate and install a library, and rewrites Shard Rush's data service on top of ProfileStore so you can compare it with the hand-written version from Chapter 15.

Library APIs change faster than Roblox's own. The examples here follow each library's documentation as it stood when this book was written; check the current docs before you depend on any detail. Only the ProfileStore example was checked against its published API page for this book, and none of the library code was run.

## 20.1 Should you use a library?

Every dependency is code you did not write running in your game with full access. Before adding one, ask:

- **Does it solve a problem I have?** Not one I might have one day.
- **Do I understand what it does?** You will debug it at 2 a.m. after an update. This book teaches the ideas behind each library first for that reason.
- **Is it maintained?** Recent releases, open issues answered, compatible with current Roblox.
- **Is it trustworthy?** Read the source of anything that touches data, purchases or remotes. Libraries from the Toolbox that you cannot read are a common route for backdoors (Chapter 1).
- **What is the licence?** Most Roblox libraries are MIT-licensed, which allows commercial use; check.

Small, focused libraries (a signal, a cleanup helper, a promise) are low risk. Large frameworks that shape your whole architecture are a bigger commitment; adopt them early or not at all.

## 20.2 Installing libraries

There are three common ways:

- **Wally**, the community package manager. List dependencies in a `wally.toml` file, run `wally install`, and packages land in a `Packages` folder that Rojo maps into `ReplicatedStorage` (Chapter 19). Versions are pinned in a lock file, so every teammate gets the same code.
- **Creator Store models and packages.** Some libraries are published as models you insert from the Toolbox. Prefer the author's official asset, check the source, and convert it to a Roblox *package* if several places use it, so updates reach every copy.
- **Copying the source.** For a single small module, copying the file into `ReplicatedStorage/Packages` with its licence header is fine and removes a tool from your setup.

A `wally.toml` looks like this. The package names and versions are examples: copy the exact dependency line from each library's README, because names and versions change:

```toml
[package]
name = "yourname/shard-rush"
version = "0.1.0"
registry = "https://github.com/UpliftGames/wally-index"
realm = "shared"

[dependencies]
Promise = "evaera/promise@4.0.0"
Trove = "sleitnick/trove@1.0.0"

[server-dependencies]
ProfileStore = "lm-loleris/profilestore@1.0.0"
```

Server-only packages go under `[server-dependencies]` and land in a separate folder that Rojo maps into `ServerScriptService`, so clients never receive them.

## 20.3 Saving data: ProfileStore

**ProfileStore**, by loleris (the successor to his widely used ProfileService), wraps data stores with everything Chapter 15 built by hand: session locking, a data template, reconciling missing fields, autosaving, saving on shutdown, and handling the case where the same profile is opened on another server. Its basic use, following its documentation:

```lua
-- Studio · ServerScriptService/Services/PlayerDataService (ProfileStore version)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ServerScriptService.ServerPackages.ProfileStore)
local DataSchema = require(ServerScriptService.Services.DataSchema)

local store = ProfileStore.New("ShardRushPlayers_v2", DataSchema.default())
if RunService:IsStudio() then
	store = store.Mock -- in Studio, never touch live data
end

local profiles = {}

local PlayerDataService = {}

local function onPlayerAdded(player: Player)
	local profile = store:StartSessionAsync(tostring(player.UserId), {
		Cancel = function()
			return player.Parent ~= Players -- stop retrying if they leave
		end,
	})
	if profile == nil then
		player:Kick("We couldn't load your Shard Rush progress. Please rejoin.")
		return
	end
	profile:AddUserId(player.UserId) -- for data-erasure requests
	profile:Reconcile()              -- fill missing fields from the template
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick("Your progress was opened on another server.")
	end)
	if player.Parent == Players then
		profiles[player] = profile
	else
		profile:EndSession()
	end
end

function PlayerDataService.get(player: Player)
	local profile = profiles[player]
	return if profile and profile:IsActive() then profile.Data else nil
end

function PlayerDataService.saveNow(player: Player): boolean
	local profile = profiles[player]
	if profile and profile:IsActive() then
		profile:Save()
		return true
	end
	return false
end

function PlayerDataService.start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		local profile = profiles[player]
		if profile then
			profile:EndSession() -- final save and lock release
			profiles[player] = nil
		end
	end)
end

return PlayerDataService
```

Compare it with Chapter 15's version:

| | Hand-written (Chapter 15) | ProfileStore |
| --- | --- | --- |
| Session locking | Yours: lock field, stale timeout | Built in, with a message to the other server |
| Autosave and shutdown save | Yours | Built in |
| Migrations | `DataSchema.load` runs them | Not built in: run your migrations on `profile.Data` after loading |
| Studio safety | A separate test place | `store.Mock` |
| Understanding | You wrote every line | Read its source once |

Note `profile:Save()` in `saveNow`: ProfileStore's documentation suggests saving at critical moments such as purchases, but check how it reports save completion before relying on it for the "save before returning `Processed`" rule of Chapter 17. Moving an existing game from one save format to another needs a migration path: read the old store once for players who have no profile in the new one.

## 20.4 Async code: Promises

Roblox code yields: `task.wait`, every `Async` call. Most of the time plain yielding code with `pcall` is the clearest style, and this book uses it. Some teams prefer *promises*, objects representing a result that will arrive later, which compose: run several things at once, time out, cancel, chain steps. The community standard is evaera's **Promise** library. In outline:

```lua
-- Studio · Promise style (illustrative)
local Promise = require(game:GetService("ReplicatedStorage").Packages.Promise)
local MarketplaceService = game:GetService("MarketplaceService")

local function ownsPass(userId: number, passId: number)
	return Promise.new(function(resolve, reject)
		local ok, result = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, userId, passId)
		if ok then resolve(result) else reject(result) end
	end)
end

ownsPass(12345, 0)
	:timeout(5)
	:andThen(function(owns)
		print("owns pass:", owns)
	end)
	:catch(function(err)
		warn("check failed:", err)
	end)
```

Promises shine when you combine many asynchronous steps (load three things in parallel, give up after five seconds, cancel if the player leaves). They add a learning curve and a different error model; mixing styles at random makes code harder to read. Choose one style per project.

## 20.5 Cleanup: Trove, Janitor and Maid

Chapter 18's `Cleanup` object is a small version of a family of libraries: **Maid** (the original), **Janitor** and **Trove** (by sleitnick). They track connections, instances, functions and threads and clean them all with one call. Trove's typical use looks like:

```lua
-- Studio · Trove style (illustrative)
local Trove = require(game:GetService("ReplicatedStorage").Packages.Trove)

local trove = Trove.new()
trove:Connect(workspace.ChildAdded, function(child) print(child.Name) end)
local part = trove:Add(Instance.new("Part"))
trove:Add(function() print("cleaned up") end)
-- later:
trove:Clean() -- disconnects, destroys the part, runs the function
```

Any of them is fine; the important part is the habit of attaching every resource to the lifetime that owns it.

## 20.6 Signals

Roblox's `BindableEvent` and this book's `Signal` both work for in-process events. Community signal libraries (`GoodSignal` and variants) are fast, typed implementations with the same `Connect`/`Fire`/`Once`/`Wait` shape as Roblox's own signals, so code reads the same whether it listens to an engine event or a library one. If you adopt one, use it everywhere instead of mixing three signal styles.

## 20.7 Networking libraries

Remotes send Luau values, and Roblox serialises them for you. For high-frequency traffic, community tools go further:

- **Typed remote wrappers** declare every remote and its argument types in one place and generate checked send and receive functions, so a typo in a remote name or a wrong argument type is caught by the type checker.
- **Buffer-based serialisers** such as **Zap** and **Blink** compile a schema file into Luau code that packs messages into `buffer`s, cutting bandwidth substantially for things like many unit positions. They also validate incoming types for you.
- **Batching libraries** combine all messages for a frame into one remote call.

You do not need them for Shard Rush; one small event per pickup is nothing. Reach for them when the Developer Console's network tab shows remotes using real bandwidth (Chapter 18). They do not replace the *possibility* checks of Chapter 9: a correctly typed request can still be a cheat.

## 20.8 Reactive interface: Fusion and React

Chapter 13 built interface imperatively: create instances, then update their properties when state changes. Reactive libraries invert that: you declare what the interface looks like *as a function of state*, and the library updates instances when state changes.

- **Fusion** (by Elttob; version 0.3 at the time of writing) is designed for Roblox. You create state objects (`Value`), derived state (`Computed`), and instances (`New`) whose properties can be state. Version 0.3 manages lifetimes with *scopes*.
- **React Lua** is Roblox's port of Facebook's React, maintained by Roblox and the community (it powers much of Roblox's own app interface). It suits teams who know React and large interfaces built from many components.

A Fusion 0.3 sketch of Shard Rush's shard counter, illustrative only:

```lua
-- Studio · Fusion 0.3 style (illustrative, not run)
local Players = game:GetService("Players")
local Fusion = require(game:GetService("ReplicatedStorage").Packages.Fusion)

local scope = Fusion.scoped(Fusion)
local player = Players.LocalPlayer
local shards = scope:Value(player:GetAttribute("Shards") or 0)

player:GetAttributeChangedSignal("Shards"):Connect(function()
	shards:set(player:GetAttribute("Shards") or 0)
end)

scope:New "ScreenGui" {
	Name = "FusionHud",
	ResetOnSpawn = false,
	Parent = player:WaitForChild("PlayerGui"),
	[Fusion.Children] = scope:New "TextLabel" {
		Size = UDim2.fromScale(0.2, 0.08),
		Position = UDim2.fromScale(0.4, 0.02),
		Text = scope:Computed(function(use)
			return `💎 {use(shards)}`
		end),
	},
}
-- scope:doCleanup() destroys everything this scope created
```

The label's text follows `shards` automatically. For a HUD and a shop, the imperative style of Chapter 13 is perfectly adequate; reactive libraries pay off as interfaces grow to dozens of screens with shared state.

## 20.9 Frameworks and other approaches

- **Service/controller frameworks.** Knit popularised the pattern Chapter 6 builds in thirty lines: services on the server, controllers on the client, `init` then `start`, plus built-in remotes per service. Check any framework's repository for its current maintenance status before adopting it; many teams now prefer a small hand-written loader like this book's.
- **Entity component systems.** `jecs` and `matter` store game state as components on entities and run systems over them every frame. They suit games with thousands of similar objects (units, projectiles) and teams comfortable with data-oriented design.
- **roblox-ts** compiles TypeScript to Luau, with types for the whole Roblox API. Teams coming from web development sometimes prefer it; the resulting game is still Luau running in Roblox, and everything in this book still applies.
- **Testing**: Jest Lua and TestEZ (Chapter 19).

## 20.10 Choosing for Shard Rush

| Need | Hand-written in this book | Library worth considering |
| --- | --- | --- |
| Player data | `PlayerDataService` + `DataSchema` | ProfileStore (keep `DataSchema` for migrations) |
| Cleanup | `Cleanup` | Trove, Janitor |
| Signals | `Signal` | A GoodSignal variant |
| Async | `Retry` + `pcall` | Promise |
| Networking | `Remotes` module | Zap or Blink, if bandwidth matters |
| Interface | Imperative controllers | Fusion or React Lua, for big interfaces |
| Structure | Entry scripts + services/controllers | Keep the hand-written loader |

The book's own modules stay small enough to read in a few minutes, which is their main virtue. Replace one with a library when the library does something you need and would otherwise have to build: ProfileStore is the strongest candidate, because data loss is the most expensive bug a game can have.

## Exercises

1. Write a short review checklist (five to eight questions) you would apply to any library before adding it to Shard Rush, and apply it to one library from this chapter by reading its repository.
2. The ProfileStore version of `PlayerDataService` has no migrations. Add them: after `Reconcile`, run Chapter 15's migration steps on `profile.Data` based on its `version` field. Where must this happen relative to `Reconcile`, and why?
3. Rewrite `MonetizationService.refreshPass` (Chapter 17) in Promise style with a five-second timeout, then argue whether the change is an improvement for this particular function.
4. Sketch the shop window of Chapter 13 in Fusion: a `Value` for shards and for each upgrade level, `Computed` text for each Buy button, and an `OnEvent` handler for `Activated`. Which parts of Chapter 13's controller disappear?
5. A teammate wants to add a networking library to Shard Rush "for performance". What would you measure first, and what result would justify it?
