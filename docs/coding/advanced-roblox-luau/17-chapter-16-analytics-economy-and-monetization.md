# Chapter 16: Analytics, economy and monetization


The first book's Chapter 17 sold a game pass and a developer product and granted them exactly once. This chapter is about the decisions around them: what to measure, how to tell whether a change helped, how to keep an in-game economy from inflating, how subscriptions work, and where fair monetization ends. Most of the code is pure and tested, because the hard part of this work is not calling `AnalyticsService` but deciding what the numbers mean.

## 16.1 Decide the questions first

Logging everything produces dashboards nobody reads. Rift Raiders starts from the questions the team must answer every release:

| Question | Measure | Event |
| --- | --- | --- |
| Do new players understand the game? | Share reaching each onboarding step | Onboarding funnel |
| Is a rift too hard? | Start, complete and fail counts per rift tier | Progression events |
| Is the economy healthy? | Coins created and destroyed per day, by source and sink | Economy events |
| Does the shop work? | View, select, confirm, purchase rates | Shop funnel |
| Did this change help? | Difference between test groups, with its uncertainty | Any of the above, split by test group |

Everything else is optional. A metric earns its place when someone would change the game because of it.

## 16.2 The analytics events

`AnalyticsService` sends events to the Creator Hub's analytics dashboards. The documentation states that events can only be sent from the server and only in published games, not from Studio. The methods Rift Raiders uses, with their parameters as the reference lists them:

| Method | Parameters (after `player`) | Used for |
| --- | --- | --- |
| `LogOnboardingFunnelStepEvent` | `step, stepName, customFields?` | The first-session tutorial |
| `LogFunnelStepEvent` | `funnelName, funnelSessionId, step, stepName, customFields?` | Recurring funnels such as the shop |
| `LogProgressionStartEvent`, `LogProgressionCompleteEvent`, `LogProgressionFailEvent` | `progressionPathName, level, levelName, customFields?` | Rift tiers |
| `LogEconomyEvent` | `flowType, currencyType, amount, endingBalance, transactionType, itemSku, customFields?` | Every coin and crystal in or out |
| `LogCustomEvent` | `eventName, value?, customFields?` | Anything else worth counting |

Details that matter:

- **Economy events** use `Enum.AnalyticsEconomyFlowType.Source` (coins entering) or `Sink` (coins leaving). The amount is always positive, even for sinks, and `endingBalance` is the balance **after** the transaction. Standard transaction types come from `Enum.AnalyticsEconomyTransactionType` (`IAP`, `TimedReward`, `Onboarding`, `Shop`, `Gameplay`, `ContextualPurchase`), passed by `.Name`; you can also use your own names.
- **Custom fields** are a dictionary with up to three keys, `Enum.AnalyticsCustomFieldKeys.CustomField01.Name` to `CustomField03.Name`. Values must be strings, and there can be at most 8,000 unique combinations of values across the three fields. Any other key is ignored.
- **Limits** to design around: five currencies on the economy dashboard, 20 transaction types, 100 item SKUs, 10 funnels, and funnel steps numbered 1 to 100.
- **Funnel sessions.** A recurring funnel needs a `funnelSessionId` that is the same for every step of one attempt and new for the next attempt; `HttpService:GenerateGUID(false)` is the usual source. Without it, three shop visits look like one visit with three views.

The 8,000-combination limit is the one teams hit by accident: put a player's exact level in a custom field and you spend 200 combinations on one field. Rift Raiders always turns numbers into coarse ranges first, and keeps a guard that counts distinct names so a bug cannot flood the dashboard:

```luau
--!strict
-- Telemetry: keeps Rift Raiders' analytics events inside the dashboard's
-- limits, and turns numbers into coarse labels for custom fields.
-- The server's AnalyticsService calls go through this first (Chapter 16).
-- Runs in any Luau.

export type Limits = {
	currencies: number,
	transactionTypes: number,
	skus: number,
	funnels: number,
	customCombos: number,
}

local Telemetry = {}
Telemetry.__index = Telemetry

-- From the AnalyticsService documentation (checked December 2026).
local DEFAULT_LIMITS: Limits = {
	currencies = 5,
	transactionTypes = 20,
	skus = 100,
	funnels = 10,
	customCombos = 8000,
}

type TelemetryFields = {
	limits: Limits,
	seen: { [string]: { [string]: boolean } },
	counts: { [string]: number },
	rejected: { [string]: number },
}
export type Telemetry = setmetatable<TelemetryFields, typeof(Telemetry)>

function Telemetry.new(limits: Limits?): Telemetry
	return setmetatable({
		limits = limits or DEFAULT_LIMITS,
		seen = {},
		counts = {},
		rejected = {},
	}, Telemetry)
end

-- Records a value of a kind ("currencies", "skus", ...) and says whether it
-- is still within the limit. Values seen before are always fine.
function Telemetry.admit(self: Telemetry, kind: string, value: string): boolean
	local seen = self.seen[kind]
	if seen == nil then
		seen = {}
		self.seen[kind] = seen
		self.counts[kind] = 0
	end
	if seen[value] then
		return true
	end
	local limit = (self.limits :: any)[kind] :: number
	if self.counts[kind] >= limit then
		self.rejected[kind] = (self.rejected[kind] or 0) + 1
		return false
	end
	seen[value] = true
	self.counts[kind] += 1
	return true
end

-- Checks an economy event's names. Returns false and a reason when logging
-- it would add a currency, type or SKU past the limit.
function Telemetry.economy(self: Telemetry, currency: string, transactionType: string, sku: string?, fields: { string }?): (boolean, string?)
	if not self:admit("currencies", currency) then
		return false, "too many currencies: " .. currency
	end
	if not self:admit("transactionTypes", transactionType) then
		return false, "too many transaction types: " .. transactionType
	end
	if sku and not self:admit("skus", sku) then
		return false, "too many item SKUs: " .. sku
	end
	if fields and not self:admit("customCombos", table.concat(fields, "\0")) then
		return false, "too many custom field combinations"
	end
	return true, nil
end

-- A coarse label for a number, so custom fields stay few: with edges
-- {10, 20, 50}, 7 -> "<10", 15 -> "10-19", 75 -> "50+".
function Telemetry.rangeLabel(n: number, edges: { number }): string
	if n < edges[1] then
		return "<" .. edges[1]
	end
	for i = 1, #edges - 1 do
		if n < edges[i + 1] then
			return edges[i] .. "-" .. (edges[i + 1] - 1)
		end
	end
	return edges[#edges] .. "+"
end

Telemetry.DEFAULT_LIMITS = DEFAULT_LIMITS

return Telemetry
```

The server-side wrapper puts the guard in front of the real calls. Every gameplay system calls `TelemetryService`, never `AnalyticsService` directly:

```luau
--!strict
-- ServerScriptService/Server/Services/Telemetry/TelemetryService (Studio)
local AnalyticsService = game:GetService("AnalyticsService")
local Telemetry = require(script.Parent.Telemetry)

local TelemetryService = { name = "TelemetryService", dependencies = {} }
local guard = Telemetry.new()
local FIELD = {
	Enum.AnalyticsCustomFieldKeys.CustomField01.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField02.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField03.Name,
}

local function fieldsOf(values: { string }?): { [string]: string }?
	if values == nil then
		return nil
	end
	local out = {}
	for i, v in values do
		out[FIELD[i]] = v
	end
	return out
end

-- source: amount is positive; balance is the balance after the change.
function TelemetryService:coins(player: Player, isSource: boolean, amount: number,
	balance: number, transactionType: string, sku: string?, fields: { string }?)
	local ok, reason = guard:economy("Coins", transactionType, sku, fields)
	if not ok then
		warn("telemetry dropped: " .. tostring(reason))
		return
	end
	AnalyticsService:LogEconomyEvent(
		player,
		if isSource then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink,
		"Coins",
		amount,
		balance,
		transactionType,
		sku or "",
		fieldsOf(fields)
	)
end

function TelemetryService:riftCompleted(player: Player, tier: number, squadSize: number)
	AnalyticsService:LogProgressionCompleteEvent(player, "Rifts", tier, "Tier " .. tier,
		fieldsOf({ "Squad " .. squadSize, Telemetry.rangeLabel(player.AccountAge, { 7, 30, 365 }) }))
end

return TelemetryService
```

When a rift ends, `RiftService` calls `TelemetryService:coins(player, true, reward, newBalance, Enum.AnalyticsEconomyTransactionType.Gameplay.Name, "RiftReward", { "Tier " .. tier })`. The account-age label turns a number with thousands of values into four.

## 16.3 Economy design: faucets and sinks

Coins enter the economy through **faucets** (rift rewards, daily rewards, purchases) and leave through **sinks** (upgrades, repair fees, consumables, cosmetics). If faucets outrun sinks for long, balances grow, prices stop meaning anything, and the newest players feel poor next to everyone else. The healthy sign is a **sink-to-faucet ratio** near 1 for established players, with balances growing slowly.

The trap is that most sinks end. Upgrades stop when a player reaches the top level, and from that moment every coin they earn piles up. Rift Raiders simulates its economy before players find this out:

```luau
--!strict
-- EconomySim: a small simulation of Rift Raiders' coin economy, to see where
-- balances go before real players find out. Players play a random number of
-- rifts a day, earn coins (faucets), pay repair fees and buy upgrades (sinks).
-- Runs in any Luau.
local Rng = require("./Rng")

export type Config = {
	players: number,
	days: number,
	maxRiftsPerDay: number, -- each player plays 0..max rifts a day
	reward: (level: number) -> number, -- coins per rift
	repairFee: number, -- fraction of the reward paid back after each rift
	upgradeCost: (level: number) -> number, -- cost to go from level to level + 1
	maxLevel: number,
	consumable: { cost: number, chance: number }?, -- optional repeatable sink
	prestigeCost: ((tier: number) -> number)?, -- optional endless sink after max level
	onEvent: ((flow: "Source" | "Sink", amount: number, transactionType: string) -> ())?,
}

export type Day = {
	created: number, -- coins entering the economy that day
	destroyed: number, -- coins leaving it
	medianCoins: number,
	medianLevel: number,
	maxedPercent: number,
	medianPrestige: number,
}

local EconomySim = {}

local function median(list: { number }): number
	local sorted = table.clone(list)
	table.sort(sorted)
	return sorted[(#sorted + 1) // 2]
end

function EconomySim.run(config: Config, seed: number): { Day }
	local rng = Rng.new(seed)
	local coins, levels = table.create(config.players, 0), table.create(config.players, 0)
	local prestige = table.create(config.players, 0)
	local days = {}
	local emit = config.onEvent or function(_flow: "Source" | "Sink", _amount: number, _type: string) end
	for _ = 1, config.days do
		local created, destroyed = 0, 0
		for i = 1, config.players do
			local rifts = rng:int(0, config.maxRiftsPerDay)
			for _ = 1, rifts do
				local reward = config.reward(levels[i])
				local fee = math.floor(reward * config.repairFee)
				coins[i] += reward - fee
				created += reward
				destroyed += fee
				emit("Source", reward, "Gameplay")
				emit("Sink", fee, "Repair")
				local consumable = config.consumable
				if consumable and coins[i] >= consumable.cost and rng:next() < consumable.chance then
					coins[i] -= consumable.cost
					destroyed += consumable.cost
					emit("Sink", consumable.cost, "Consumable")
				end
			end
			while levels[i] < config.maxLevel and coins[i] >= config.upgradeCost(levels[i]) do
				local cost = config.upgradeCost(levels[i])
				coins[i] -= cost
				destroyed += cost
				emit("Sink", cost, "Upgrade")
				levels[i] += 1
			end
			local prestigeCost = config.prestigeCost
			if prestigeCost and levels[i] >= config.maxLevel then
				while coins[i] >= prestigeCost(prestige[i]) do
					local cost = prestigeCost(prestige[i])
					coins[i] -= cost
					destroyed += cost
					emit("Sink", cost, "Prestige")
					prestige[i] += 1
				end
			end
		end
		local maxed = 0
		for i = 1, config.players do
			if levels[i] >= config.maxLevel then
				maxed += 1
			end
		end
		table.insert(days, {
			created = created,
			destroyed = destroyed,
			medianCoins = median(coins),
			medianLevel = median(levels),
			maxedPercent = 100 * maxed / config.players,
			medianPrestige = median(prestige),
		})
	end
	return days
end

return EconomySim
```

The simulation runs 1,000 players for 90 days, each playing 0 to 6 rifts a day. Rewards grow with level (100 + 20 per level), 10 percent goes to repair fees, and upgrades to level 10 cost 500 × 1.35 per level. Three designs, seed 7:

| Design | Day 45 median coins | Day 90 median coins | Players at max level, day 90 | Sink/faucet, day 90 |
| --- | --- | --- | --- | --- |
| Upgrades only | 3,734 | 34,952 | 100% | 0.10 |
| Plus a 200-coin consumable bought on 15% of rifts | 2,840 | 24,604 | 100% | 0.20 |
| Plus endless prestige tiers (5,000 × 1.15 per tier) | 3,470 | 4,607 | 100% | 1.02 |

With upgrades alone, the median balance grows almost tenfold in the 45 days after players max out, and only a tenth of earned coins leave the economy. A fixed-price consumable helps a little but cannot keep up with a reward that has grown with level. Prestige tiers, a cosmetic rank with an escalating price and no end, keep the ratio near 1, and the median balance grows by about a third between day 45 and day 90 instead of almost tenfold. (Exercise 16.5 tunes the tiers until it barely grows at all.) The lessons Rift Raiders took:

- **Every faucet needs a sink that scales with it.** If rewards grow with level, the late-game sink must grow too.
- **Simulate before launch, then compare with real data.** The simulation is only as good as its assumptions; the economy dashboard tells you whether players really play six rifts a day. Fit the simulation's parameters to the dashboard and rerun it before every economy change.
- **Watch the median and the top 1 percent.** Duplication bugs and bots show up first as a top 1 percent that grows far faster than the median.

## 16.4 A/B testing

An A/B test shows two versions of something to two random groups and compares an outcome. Rift Raiders' tests are assigned with the same stable bucketing as feature flags (Chapter 15), with a separate salt per test:

```luau
--!strict
-- ABTest: stable variant assignment and the statistics to read a result.
-- assign() uses the same bucketing as feature flags (Chapter 15).
-- twoProportion() is the standard two-proportion z-test; sampleSize() is the
-- matching per-arm sample size. Runs in any Luau.
local Flags = require("./Flags")

export type Variant = { name: string, percent: number }
export type Result = {
	rateA: number,
	rateB: number,
	diff: number, -- rateB - rateA
	z: number,
	p: number, -- two-sided
	low: number, -- 95% confidence interval for diff
	high: number,
}

local ABTest = {}

-- Variants' percents must add up to 100.
function ABTest.assign(userId: number, testName: string, variants: { Variant }): string
	local bucket = Flags.bucket(userId, "ab:" .. testName)
	local edge = 0
	for _, v in variants do
		edge += v.percent
		if bucket < edge then
			return v.name
		end
	end
	error("variant percents for " .. testName .. " add up to " .. edge .. ", not 100")
end

-- Standard normal CDF via the Abramowitz and Stegun 7.1.26 erf
-- approximation (absolute error below 1.5e-7).
function ABTest.normalCdf(z: number): number
	local x = math.abs(z) / math.sqrt(2)
	local t = 1 / (1 + 0.3275911 * x)
	local poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
	local erf = 1 - poly * math.exp(-x * x)
	return if z >= 0 then 0.5 * (1 + erf) else 0.5 * (1 - erf)
end

function ABTest.twoProportion(convA: number, nA: number, convB: number, nB: number): Result
	local pA, pB = convA / nA, convB / nB
	local pooled = (convA + convB) / (nA + nB)
	local se0 = math.sqrt(pooled * (1 - pooled) * (1 / nA + 1 / nB))
	local z = if se0 > 0 then (pB - pA) / se0 else 0
	local p = 2 * (1 - ABTest.normalCdf(math.abs(z)))
	local se = math.sqrt(pA * (1 - pA) / nA + pB * (1 - pB) / nB)
	local diff = pB - pA
	return { rateA = pA, rateB = pB, diff = diff, z = z, p = p, low = diff - 1.959964 * se, high = diff + 1.959964 * se }
end

-- Players needed per arm to detect a change from baseRate to targetRate
-- with 5% false positives (two-sided) and 80% power.
function ABTest.sampleSize(baseRate: number, targetRate: number): number
	local zAlpha, zBeta = 1.959964, 0.841621
	local mean = (baseRate + targetRate) / 2
	local a = zAlpha * math.sqrt(2 * mean * (1 - mean))
	local b = zBeta * math.sqrt(baseRate * (1 - baseRate) + targetRate * (1 - targetRate))
	return math.ceil((a + b) ^ 2 / (targetRate - baseRate) ^ 2)
end

return ABTest
```

Reading a test needs statistics, because random groups differ by chance. `twoProportion` takes conversions and group sizes for A and B and returns the difference, a **p-value** (how often a difference at least this large would appear by chance if there were no real effect) and a **95 percent confidence interval** for the difference. `sampleSize` says how many players each group needs to detect a given change: to see a conversion rate move from 10 to 12 percent with the usual 5 percent false-positive rate and 80 percent power, each group needs **3,841** players, which matches the standard formula's result computed independently in Python.

The tests check that the statistics behave as claimed by simulating experiments:

```luau
local Spec = require("./Spec")
local ABTest = require("./ABTest")
local EconomySim = require("./EconomySim")
local Telemetry = require("./Telemetry")
local Rng = require("./Rng")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

describe("ABTest statistics", function()
	it("normal CDF matches reference values", function()
		expect(math.abs(ABTest.normalCdf(1.96) - 0.9750021)).toBeLessThan(1e-6)
		expect(math.abs(ABTest.normalCdf(-1) - 0.1586553)).toBeLessThan(1e-6)
		expect(math.abs(ABTest.normalCdf(2.5) - 0.9937903)).toBeLessThan(1e-6)
	end)
	it("sample size matches the textbook formula", function()
		expect(ABTest.sampleSize(0.10, 0.12)).toBe(3841)
	end)
	it("assignment is stable and close to the requested split", function()
		local variants = { { name = "control", percent = 50 }, { name = "bigButton", percent = 50 } }
		local counts = { control = 0, bigButton = 0 }
		for id = 1, 20000 do
			local v = ABTest.assign(id, "shopButton", variants)
			expect(ABTest.assign(id, "shopButton", variants)).toBe(v)
			counts[v] += 1
		end
		print(string.format("    split: %d control, %d bigButton", counts.control, counts.bigButton))
		expect(math.abs(counts.control - 10000)).toBeLessThan(400)
	end)
	local function simulate(rateA, rateB, n, trials, seed)
		local rng = Rng.new(seed)
		local significant = 0
		for _ = 1, trials do
			local a, b = 0, 0
			for _ = 1, n do
				if rng:next() < rateA then a += 1 end
				if rng:next() < rateB then b += 1 end
			end
			if ABTest.twoProportion(a, n, b, n).p < 0.05 then
				significant += 1
			end
		end
		return significant / trials
	end
	it("an A/A test is 'significant' about 5% of the time", function()
		local rate = simulate(0.10, 0.10, 3841, 400, 11)
		print(string.format("    A/A false positives: %.1f%%", rate * 100))
		expect(rate).toBeGreaterThan(0.02)
		expect(rate).toBeLessThan(0.09)
	end)
	it("a real 10% -> 12% change is detected about 80% of the time at that size", function()
		local rate = simulate(0.10, 0.12, 3841, 400, 12)
		print(string.format("    power: %.1f%%", rate * 100))
		expect(rate).toBeGreaterThan(0.74)
		expect(rate).toBeLessThan(0.86)
	end)
end)

describe("EconomySim", function()
	local function config(extra)
		local c = {
			players = 1000, days = 90, maxRiftsPerDay = 6,
			reward = function(level) return 100 + 20 * level end,
			repairFee = 0.1,
			upgradeCost = function(level) return math.floor(500 * 1.35 ^ level) end,
			maxLevel = 10,
		}
		for k, v in extra do c[k] = v end
		return c
	end
	it("is deterministic for a seed", function()
		expect(EconomySim.run(config({ days = 20 }), 3)).toEqual(EconomySim.run(config({ days = 20 }), 3))
	end)
	it("upgrades alone stop sinking coins once players max out", function()
		local days = EconomySim.run(config({}), 7)
		local d90 = days[90]
		expect(d90.maxedPercent).toBe(100)
		expect(d90.destroyed / d90.created).toBeLessThan(0.15)
		expect(d90.medianCoins).toBeGreaterThan(days[45].medianCoins * 5)
	end)
	it("an endless escalating sink keeps balances in check", function()
		local days = EconomySim.run(config({ prestigeCost = function(tier) return math.floor(5000 * 1.15 ^ tier) end }), 7)
		local d90 = days[90]
		expect(d90.destroyed / d90.created).toBeGreaterThan(0.85)
		expect(d90.medianCoins).toBeLessThan(days[45].medianCoins * 2)
	end)
end)

describe("Telemetry", function()
	it("admits up to the limit and remembers what it saw", function()
		local t = Telemetry.new()
		for i = 1, 5 do
			expect((t:economy("Currency" .. i, "Gameplay"))).toBe(true)
		end
		local ok, reason = t:economy("Currency6", "Gameplay")
		expect(ok).toBe(false)
		expect(reason).toBe("too many currencies: Currency6")
		expect((t:economy("Currency1", "Shop", "Sword"))).toBe(true)
		expect(t.rejected.currencies).toBe(1)
	end)
	it("labels ranges", function()
		local edges = { 10, 20, 50 }
		expect(Telemetry.rangeLabel(7, edges)).toBe("<10")
		expect(Telemetry.rangeLabel(10, edges)).toBe("10-19")
		expect(Telemetry.rangeLabel(49, edges)).toBe("20-49")
		expect(Telemetry.rangeLabel(75, edges)).toBe("50+")
	end)
end)

Spec.run()
```

All ten tests pass. In 400 simulated **A/A tests** (both groups identical) at 3,841 players per group, 5.8 percent came out "significant", close to the expected 5 percent. In 400 simulated tests with a real change from 10 to 12 percent, 82.8 percent were detected, close to the planned 80 percent power. A 50/50 split over 20,000 user ids gave 10,137 and 9,863.

Rules Rift Raiders follows:

1. **Decide the metric, the sample size and the end date before starting.** Then read the result once, at the end.
2. **Do not stop when the p-value first dips below 0.05.** Checking every day and stopping at the first "significant" result raises the false-positive rate far above 5 percent (Exercise 16.3 measures how far).
3. **Count by player, not by event.** One enthusiastic player opening the shop 40 times is one player.
4. **Check the split.** If a 50/50 test has 10,000 and 8,500 players, assignment or logging is broken, and the result means nothing.
5. **Guard metrics.** A shop change that lifts purchases but lowers day-7 retention is a loss. Pick one or two metrics that must not get worse.
6. **Run an A/A test once** on a new pipeline. It tests the whole chain, from assignment to dashboard.

Experience configs can also serve different values per player using conditions, read with `ConfigService:GetConfigForPlayerAsync`; check the current Configs documentation for the experiment features Roblox offers on top of that. Rift Raiders logs its own test group as a custom field on the relevant events (for example `"shopButton:bigButton"`), so results can be split on the dashboard whichever tool assigns the groups.

## 16.5 Subscriptions

**Subscriptions** charge a player monthly for an ongoing benefit, and renew until cancelled. Facts from the Subscriptions documentation that shape the design:

- A subscription is created in the Creator Hub and has an id. Each experience can have up to 50 subscriptions.
- Prices are set from a list of local-currency price points ($2.99, $4.99, $7.99, $9.99 and $14.99 in the documentation as of December 2026), and players can pay with local currency or Robux. Revenue sharing differs by how the player paid; read the current terms before planning revenue.
- `MarketplaceService:GetUserSubscriptionStatusAsync(player, subscriptionId)` returns a table whose `IsSubscribed` field says whether the player currently has the subscription.
- `MarketplaceService:PromptSubscriptionPurchase(player, subscriptionId)` shows the purchase prompt.
- `Players.UserSubscriptionStatusChanged` fires on the server when a player in the server subscribes or their subscription status changes, so perks can be granted or removed without a rejoin.

Rift Raiders' **Rift Pass** subscription gives one extra loadout slot, a monthly cosmetic and a daily crystal bonus. The server checks status when a player joins and when the event fires, and caches it on the profile's session data (never in saved data, since Roblox is the source of truth):

```luau
--!strict
-- ServerScriptService/Server/Services/Subscription/SubscriptionService (Studio)
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local RIFT_PASS = "EXP-0000000000000000000" -- replace with your subscription id

local SubscriptionService = { name = "SubscriptionService", dependencies = {} }
local active: { [Player]: boolean } = {}

local function refresh(player: Player)
	local ok, status = pcall(function()
		return MarketplaceService:GetUserSubscriptionStatusAsync(player, RIFT_PASS)
	end)
	if ok then
		active[player] = status.IsSubscribed
	else
		-- Keep the previous answer on failure; try again on the next event.
		warn("subscription status failed: " .. tostring(status))
	end
end

function SubscriptionService:start()
	Players.PlayerAdded:Connect(refresh)
	for _, player in Players:GetPlayers() do
		task.spawn(refresh, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		active[player] = nil
	end)
	Players.UserSubscriptionStatusChanged:Connect(function(player, subscriptionId)
		if subscriptionId == RIFT_PASS then
			refresh(player)
		end
	end)
end

function SubscriptionService:hasRiftPass(player: Player): boolean
	return active[player] == true
end

return SubscriptionService
```

Design a subscription so that **lapsing is gentle**: the cosmetics a subscriber received stay theirs, while the ongoing perks (the daily bonus, the extra slot's use) pause. An extra loadout slot that deletes its contents when a subscription lapses feels like a penalty and leads to complaints and refunds; Rift Raiders keeps the slot's contents and only makes it read-only.

## 16.6 Purchases at scale

The first book's receipt handler granted each purchase once by recording the purchase id in the player's profile. At scale, two more details matter:

- **Bound the history.** Keep the last few hundred purchase ids, not all of them forever, or the profile grows without limit. An unacknowledged receipt is retried the next time the player joins, so the ids that matter are recent ones; a list of a few hundred covers far more purchases than a player makes between sessions. The documentation does not state a retry deadline, so err on the generous side, and keep a separate, never-trimmed total of Robux spent per player for support questions.
- **Roblox does not keep a per-player history of developer product purchases for you.** The documentation says so directly: storing it is your responsibility, which is one more reason the purchase log lives in the profile and the audit log (Chapter 9).
- **Log purchases as economy sources** with `transactionType` `IAP` and the product as the SKU, and log the **ending balance after** granting. This is what lets the economy dashboard show how much of the coin supply was bought rather than earned.

## 16.7 Fair monetization

Most Roblox players are young. Rift Raiders follows the platform's rules and some of its own:

- **Paid random items** must show every possible outcome and its odds before purchase, and are restricted in some regions; check `PolicyService:GetPolicyInfoForPlayerAsync(player)` and its `ArePaidRandomItemsRestricted` field (the first book's Chapter 17). Rift Raiders sells no random items at all.
- **No pay-to-win in competitive modes.** Purchases buy cosmetics, convenience and more ways to play, never more damage in ranked rifts.
- **No dark patterns**: no fake countdown timers, no confusing currency conversions designed to hide real prices, no pressure messages after a failed rift ("Buy revive? Your squad is counting on you!").
- **Honest experiments.** A/B tests change layouts and offers, not the odds or value of something a player has already paid for.
- **Read the current rules.** Roblox's monetization, advertising and community standards change; the Creator Hub documentation is the reference, not this book.

These are not only ethics. Games that players trust keep them longer, and retention is worth more than a short-term lift from pressure tactics.

## 16.8 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Logging events from the client | They are never recorded, and clients can lie | Log from the server only |
| Exact numbers in custom fields | Hits the 8,000-combination limit | Coarse range labels |
| Negative amounts for sinks | Wrong totals | Always positive; flow type says the direction |
| No funnel session id for recurring funnels | Repeat visits merged into one | A new GUID per attempt |
| Only sinks that end | Inflation once players max out | A sink that scales and does not end |
| Stopping a test at the first significant day | Many false wins | Fix sample size and end date in advance |
| Counting events instead of players | One player dominates the result | Count by player |
| Subscription perks that destroy content on lapse | Complaints, refunds | Pause perks; keep what was given |

## Exercises

1. **Shop funnel.** Write a pure `ShopFunnel` that, given a player's shop actions (`open`, `view`, `select`, `confirm`, `purchased`, `close`), produces the funnel steps to log, with a new session id for each shop visit and no step logged twice in one visit. Test it with a visit that skips `select` and a player who opens the shop twice.
2. **Economy dashboard from logs.** Given a list of economy events (`{ flow, amount, transactionType }`), compute per-transaction-type totals and the overall sink-to-faucet ratio. Check it against `EconomySim` by making the simulation also produce events.
3. **The cost of peeking.** Simulate 400 A/A tests that check the p-value after every 500 players per group, up to 5,000, and stop at the first p < 0.05. Report the false-positive rate and compare it with checking once at the end.
4. **Revenue per player with uncertainty.** Average revenue per player is heavily skewed: most pay nothing, a few pay a lot. Write a bootstrap confidence interval for the mean (resample players with replacement 2,000 times) and run it on a simulated population where 3 percent of players spend.
5. **Tune the prestige sink.** Find the prestige base price and growth for which day-90 median balances stay within 20 percent of the day-45 median, using `EconomySim`. Report two settings that work and explain which you would choose.
