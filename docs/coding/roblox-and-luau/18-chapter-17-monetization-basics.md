# Chapter 17: Monetization basics


Roblox games earn Robux, which creators can exchange for real money through the Developer Exchange program once they meet its requirements. This chapter covers the two products you will build first, game passes and developer products, the code that grants them safely, and the rules that keep monetization fair to players, many of whom are young.

## 17.1 How money flows

Players buy Robux from Roblox. When they spend Robux in your game, Roblox keeps a share and credits the rest to the experience's owner (you or your group). Other income routes exist (Premium Payouts based on time Roblox Premium members spend in your game, subscriptions, rewarded and immersive ads, selling avatar items), and Roblox changes their terms over time, so read the current Monetization pages in the Creator Hub documentation before planning around any of them. This chapter sticks to the two building blocks every game uses.

| Product | Bought | Good for |
| --- | --- | --- |
| **Game pass** | Once, owned permanently (unless it was a free trial) | Ongoing perks: double rewards, a VIP area, an extra slot |
| **Developer product** | Any number of times | Consumables: currency bundles, revives, boosts |

Both are created in the Creator Hub under your experience's **Monetization** section, after the experience is published. Each gets an id you use in code, an icon (up to 512 by 512 pixels, important details inside the circle), a name, a description and a price in Robux.

## 17.2 Game passes

Ownership is checked with `MarketplaceService:UserOwnsGamePassAsync(userId, passId)`, which yields and can fail, so wrap it in `pcall`. A purchase is started on the client with `MarketplaceService:PromptGamePassPurchase(player, passId)`; Roblox shows its own confirmation, and the server learns of the result through the `PromptGamePassPurchaseFinished(player, passId, wasPurchased)` event.

Three rules from Roblox's guidance:

- **Do not save "owns the pass" in your data store.** Passes can be offered as free trials: during a trial `UserOwnsGamePassAsync` returns true, and no event fires when the trial ends. A saved flag would keep the perk forever.
- **Check when it matters** (on join, at spawn, when the perk is used). Roblox caches the answer, so repeated checks are cheap.
- **If the check fails, deny the perk for now** and check again later.

So pass benefits are applied at runtime, from a fresh ownership check, never stored. Anything that should be permanent after purchase (a permanent item or a currency grant) belongs to a developer product, whose receipts you do store.

## 17.3 Developer products and receipts

A developer product purchase is started on the client with `MarketplaceService:PromptProductPurchase(player, productId)`. Roblox charges the player and then delivers a *receipt* to one of your servers. You must grant the product and tell Roblox you did. Until you do, Roblox keeps the receipt unresolved and delivers it again later, for example the next time the player joins.

There are two ways to receive receipts:

- **`MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handler, productIds?)`** is the newer API. You can bind a separate handler per product (the optional array of product ids) plus one catch-all, and it returns a connection. The handler receives a receipt dictionary (`PurchaseId`, `PlayerId`, `ProductId`, `CurrencySpent`, `CurrencyType`, `PlaceIdWherePurchased`...) and returns `Enum.ReceiptDecision.Processed` when the item has been granted, or `Enum.ReceiptDecision.NotProcessedYet` to have the receipt delivered again later.
- **`MarketplaceService.ProcessReceipt`** is the original callback, set once by one server script. It receives the same kind of receipt and returns `Enum.ProductPurchaseDecision.PurchaseGranted` or `NotProcessedYet`. It still works; receipts that no bound handler claims fall through to it, so you can adopt the newer API gradually.

Never grant products from `PromptProductPurchaseFinished`. It fires when the prompt closes and does not prove a purchase succeeded.

## 17.4 Granting exactly once

Receipts can arrive more than once: Roblox retries until it hears `Processed`, a handler can fail half-way, a server can crash after granting but before replying. Your grant must therefore be *idempotent*: delivering the same receipt twice must grant once. The key is `PurchaseId`, unique per purchase. Record which ids you have granted, in the player's saved profile, and skip ids you have seen. The tested `Receipts` module does exactly this:

```lua
--!strict
-- Tested · ReplicatedStorage/Shared/Receipts (server use only)
export type Grant = (productId: number) -> boolean

export type ReceiptLike = { PurchaseId: string, ProductId: number }

local Receipts = {}

-- `granted` is the profile's set of PurchaseIds already handled.
-- Returns true when the purchase is now (or was already) granted.
function Receipts.apply(granted: { [string]: boolean }, receipt: ReceiptLike, grant: Grant): boolean
	if granted[receipt.PurchaseId] then
		return true -- already granted on an earlier delivery: do not grant twice
	end
	local ok = grant(receipt.ProductId)
	if ok then
		granted[receipt.PurchaseId] = true
	end
	return ok
end

return Receipts
```

The order of the final steps matters too. Grant and record in memory, **save the profile**, and only then return `Processed`. If you returned `Processed` first and the server crashed before the next autosave, the player would have paid and lost the item, and Roblox would never redeliver. If the save fails, return `NotProcessedYet`: the receipt comes back later, the recorded `PurchaseId` (if this server is still running) prevents a double grant, and if the server crashed, both the grant and the record were lost together, so granting again is correct.

## 17.5 Shard Rush: MonetizationService

Shard Rush sells a **Double Shards** game pass and a **250 Shards** developer product. Create both in the Creator Hub and put their ids in the constants:

```lua
--!strict
-- Studio · ServerScriptService/Services/MonetizationService
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Receipts = require(ReplicatedStorage.Shared.Receipts)
local PlayerDataService = require(ServerScriptService.Services.PlayerDataService)

local PASS_DOUBLE_SHARDS = 0       -- replace with your game pass id
local PRODUCT_250_SHARDS = 0       -- replace with your developer product id
local PASS_RECHECK_INTERVAL = 300  -- seconds; catches free trials that ended

local MonetizationService = {}

local ownsDouble: { [Player]: boolean } = {}

local function refreshPass(player: Player)
	local ok, owns = pcall(function()
		return MarketplaceService:UserOwnsGamePassAsync(player.UserId, PASS_DOUBLE_SHARDS)
	end)
	ownsDouble[player] = ok and owns == true -- on failure, deny for now
	player:SetAttribute("DoubleShards", ownsDouble[player])
end

function MonetizationService.multiplierFor(player: Player): number
	return if ownsDouble[player] then 2 else 1
end

-- What each developer product grants. Return true only if the grant happened.
local grants: { [number]: (Player) -> boolean } = {
	[PRODUCT_250_SHARDS] = function(player)
		PlayerDataService.addShards(player, 250)
		return true
	end,
}

local function handleReceipt(receipt: { [string]: any }): Enum.ReceiptDecision
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if player == nil then
		return Enum.ReceiptDecision.NotProcessedYet -- they left; deliver again next time
	end
	local profile = PlayerDataService.get(player)
	if profile == nil then
		return Enum.ReceiptDecision.NotProcessedYet -- data not loaded yet
	end
	local grant = grants[receipt.ProductId]
	if grant == nil then
		warn(`No grant defined for product {receipt.ProductId}`)
		return Enum.ReceiptDecision.NotProcessedYet
	end

	local granted = Receipts.apply(profile.receipts, {
		PurchaseId = tostring(receipt.PurchaseId),
		ProductId = receipt.ProductId,
	}, function()
		local ok, result = pcall(grant, player)
		return ok and result == true
	end)
	if not granted then
		return Enum.ReceiptDecision.NotProcessedYet
	end

	-- Persist before telling Roblox it is done.
	if PlayerDataService.saveNow(player) then
		return Enum.ReceiptDecision.Processed
	end
	return Enum.ReceiptDecision.NotProcessedYet
end

function MonetizationService.start()
	MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handleReceipt)

	local function onPlayerAdded(player: Player)
		refreshPass(player)
	end
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		ownsDouble[player] = nil
	end)

	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, wasPurchased)
		if wasPurchased and passId == PASS_DOUBLE_SHARDS then
			refreshPass(player)
		end
	end)

	task.spawn(function()
		while true do
			task.wait(PASS_RECHECK_INTERVAL)
			for _, player in Players:GetPlayers() do
				task.spawn(refreshPass, player)
			end
		end
	end)
end

return MonetizationService
```

Wire the multiplier into collection where `ShardService.collected` is connected:

```lua
-- Studio · connecting pickups to data and the pass (for example in PlayerDataService.start)
local ShardService = require(ServerScriptService.Services.ShardService)
local MonetizationService = require(ServerScriptService.Services.MonetizationService)

ShardService.collected:connect(function(player: Player, amount: number)
	PlayerDataService.addShards(player, amount * MonetizationService.multiplierFor(player))
end)
```

Make that connection in an `init` or `start` function, not at the top of `PlayerDataService`, because `MonetizationService` requires `PlayerDataService` and a top-level require back would be circular (Chapter 6). A neat home is a small `GameplayLinks` service whose only job is connecting other services' signals.

The `PurchaseId` is converted with `tostring` because profile keys are saved as JSON object keys, which must be strings.

## 17.6 The client side: offering products

Prompts come from the client, usually from a button in the shop window. The client may check pass ownership to show "Owned" instead of a price, but that check is presentation only; the server decides the perk.

```lua
--!strict
-- Studio · ShopController additions: buying the pass and the bundle
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local PASS_DOUBLE_SHARDS = 0  -- same ids as the server; keep them in a shared Config module
local PRODUCT_250_SHARDS = 0

local localPlayer = Players.LocalPlayer

local function buyDoubleShards()
	if localPlayer:GetAttribute("DoubleShards") == true then
		return -- already owned; the button should say so
	end
	MarketplaceService:PromptGamePassPurchase(localPlayer, PASS_DOUBLE_SHARDS)
end

local function buyShardBundle()
	MarketplaceService:PromptProductPurchase(localPlayer, PRODUCT_250_SHARDS)
end
```

Product and pass ids are not secret. Put them in a shared `Config` module in `ReplicatedStorage/Shared` so the client and server cannot disagree.

Prices and names can be read at runtime with `MarketplaceService:GetProductInfoAsync(id, Enum.InfoType.Product)` (or `Enum.InfoType.GamePass`), so your shop shows the current price even if you change it in the Creator Hub. Roblox may show players localised prices through its own price optimisation features; reading prices at runtime keeps your interface honest.

## 17.7 Testing purchases

In Studio, purchase prompts run in a test mode: you can complete a "purchase" without spending Robux, and receipts are delivered to your handler, so the whole flow, including idempotency, can be tested. Things worth testing deliberately:

- Buy the bundle, then stop the test before the save completes. Restart: is the receipt redelivered and granted once?
- Make the handler return `NotProcessedYet` once on purpose. Is the second delivery granted, and only once?
- Buy the pass mid-session. Does the multiplier change without rejoining?

## 17.8 Rules and fairness

Roblox has firm policies, and your audience includes children. Follow them, and go further where your conscience says to:

- **Paid random items** (loot boxes, egg hatching, spin wheels, chests, luck boosts bought directly or with currency bought with Robux) must show every outcome and its odds as percentages before purchase. In some regions they are not allowed at all: check `PolicyService:GetPolicyInfoForPlayerAsync(player)` and its `ArePaidRandomItemsRestricted` field, and offer a non-random alternative or hide the feature. Shard Rush's random shard rarities are fine because no money is involved in them.
- **Every purchase must give real benefit.** No selling things the player cannot use.
- **No misleading prompts.** Do not disguise purchase buttons, fake countdowns or pressure players with false scarcity. Roblox's Advertising Standards and Community Standards apply inside your game.
- **Do not make the game unplayable without paying.** Players who feel squeezed leave, and they tell their friends. Sell convenience, cosmetics and speed, not the ability to play.

## 17.9 Designing a small economy

Monetization works best on top of a healthy in-game economy. Think in *sources* (where currency comes from) and *sinks* (where it goes):

- **Sources** in Shard Rush: collecting shards (1, 5 or 25 each, doubled by the pass), daily rewards (Chapter 15), round wins (Chapter 21), and the 250-shard bundle.
- **Sinks**: upgrades, with costs growing geometrically (`baseCost × growth^level`), and later cosmetics.

Some principles:

- **Measure the earn rate.** With ~30 shards on the field and fast collection, an active player might earn a few hundred shards in a round. Log `AnalyticsService:LogEconomyEvent` for every source and sink (Chapter 19) and look at real numbers, not guesses.
- **Price paid items against play time.** If the 250-shard bundle equals ten minutes of play, it sells convenience. If it equals ten hours, players feel the free path is a trap.
- **Make sinks grow.** Geometric upgrade costs keep shards meaningful as players earn more. Linear costs let currency pile up and lose value.
- **Never sell what players can lose to others.** Paid items that can be stolen, or currency that vanishes on death, generate anger and refund requests.
- **Keep paid power modest in competitive modes.** Double Shards speeds up progress; it does not let a payer win a round against better players, because round winners are decided by shards collected *in the round*, before multipliers if you choose (Exercise 6).

The tested `Upgrades` module is the single place costs live, so rebalancing is a one-line change that the shop interface and the server both pick up.

## 17.10 Showing live prices

Prices can change in the Creator Hub, and Roblox may show regional prices. Read them at runtime rather than hard-coding them in the interface:

```lua
--!strict
-- Studio · ReplicatedStorage/Controllers/PriceCache (client)
local MarketplaceService = game:GetService("MarketplaceService")

local PriceCache = {}
local cache: { [string]: { price: number?, name: string, at: number } } = {}
local MAX_AGE = 300

function PriceCache.get(id: number, infoType: Enum.InfoType): (number?, string?)
	local key = `{infoType.Name}:{id}`
	local entry = cache[key]
	if entry and os.clock() - entry.at < MAX_AGE then
		return entry.price, entry.name
	end
	local ok, info = pcall(function()
		return MarketplaceService:GetProductInfoAsync(id, infoType)
	end)
	if not ok or type(info) ~= "table" then
		return nil, nil
	end
	cache[key] = { price = info.PriceInRobux, name = info.Name, at = os.clock() }
	return info.PriceInRobux, info.Name
end

return PriceCache
```

The shop shows `PriceCache.get(Config.PRODUCT_250_SHARDS, Enum.InfoType.Product)` next to the bundle, and `Enum.InfoType.GamePass` for the pass. If the call fails, show the button without a price rather than a wrong one. The purchase prompt itself always shows the real price before the player confirms.

## 17.11 Common mistakes

- **Granting products from `PromptProductPurchaseFinished`.** It fires when the prompt closes, not when Roblox charges. Use receipts.
- **Returning `Processed` before saving.** A crash then loses a paid item forever.
- **No idempotency.** Duplicate receipts grant twice. Record `PurchaseId`s.
- **Saving pass ownership.** Free trials end silently; check at runtime.
- **Hard-coded ids scattered through scripts.** Keep them in one shared `Config` module.
- **Testing purchases only in Studio.** Test once more in a private live server after publishing, with the real product ids.
- **Paid random items without odds**, or in regions where they are restricted.

## Exercises

1. Add a "Revive" developer product that, when bought, restores the buyer's character at the spot where they died. What must the handler do if the player has already respawned by the time the receipt arrives?
2. Write the same receipt handling with the legacy `ProcessReceipt` callback instead of `BindReceiptHandler`, returning `Enum.ProductPurchaseDecision` values.
3. Move the pass and product ids into a shared `Config` module, frozen with `table.freeze`, and update both the server and the client to use it.
4. A player claims they bought 250 shards and did not get them. List the places in your code and data you would look to find out what happened, in order.
5. Design a "Lucky Crate" that costs 50 in-game shards (earned only by playing, never bought with Robux). Does the paid random items policy apply? What changes if you later add a developer product that sells shards?
6. Decide whether the Double Shards pass should count towards a player's round score (Chapter 21) or only their saved shards. Argue both sides, then implement your choice by passing the right amount to each signal handler.
7. Add a second bundle (1,000 shards) to `grants` and `Config`, and show both bundles in the shop with live prices from `PriceCache`. What happens in your shop if `GetProductInfoAsync` fails?
