# Chapter 13: Advanced UI with declarative frameworks


Rift Raiders' inventory holds up to 2,000 items, filterable by kind, sortable five ways, with drag-to-equip, a trade window, tooltips that compare stats, and full gamepad support. Written the way Chapter 13 of the first book wrote Shard Rush's HUD, with scripts that find frames and set their properties when something changes, a screen like that becomes a tangle: every event handler must remember every frame that depends on what it changed. **Declarative** UI turns this around: you describe what the screen should look like for a given state, and a framework works out what to change. This chapter explains how that works underneath, builds the state layer Rift Raiders uses, makes huge lists cheap with virtualisation, and shows the inventory in both of the main frameworks, React and Fusion.

## 13.1 Imperative and declarative

Imperative UI code says *how* to change the screen:

```luau
-- Imperative: every change must find and update every affected frame.
local function onCoinsChanged(coins: number)
	hud.CoinsLabel.Text = tostring(coins)
	for _, button in shop.Items:GetChildren() do
		local price = button:GetAttribute("Price") :: number
		button.BackgroundColor3 = if coins >= price then Color3.fromRGB(60, 160, 90) else Color3.fromRGB(90, 90, 90)
	end
end
```

Declarative UI says *what* the screen is, as a function of state:

```text
CoinsLabel.Text = tostring(state.coins)
each shop button's color = state.coins >= item.price ? green : grey
```

The framework keeps the screen equal to that description. Add a new place that depends on coins, and you add it to the description; nobody has to remember to update it in `onCoinsChanged`. The two dominant approaches differ in how the framework finds out what changed:

- **React** (React-lua, a Luau port of React maintained by the jsdotlua project) re-runs your component functions when their state changes, compares the new description with the old one, and applies the difference to real instances.
- **Fusion** tracks fine-grained dependencies: each property is bound to a state object, and when that state changes, only the properties that read it are updated, without re-running whole components.

## 13.2 One source of truth: a store

Whatever framework draws the screen, Rift Raiders keeps UI state in one **store**: the current inventory as the server last reported it, filters, sort order, which panel is open, the trade in progress. State changes only by **dispatching actions** to a **reducer**, a pure function from the old state and an action to the new state. The reducer never modifies the old state; it returns a new table when something changed, and the same table when nothing did. That makes "did anything change?" a single `==` comparison.

```luau
--!strict
-- Store: one place for UI state, changed only by dispatching actions to a
-- pure reducer. Listeners are told after each change; selectors read
-- derived data. The same idea as Rodux or Redux, small enough to read.
-- Runs in any Luau.

export type Action = { type: string, [string]: any }
export type Reducer<S> = (state: S, action: Action) -> S

local Store = {}
Store.__index = Store

type Fields<S> = { state: S, reducer: Reducer<S>, listeners: { (S, S) -> () }, dispatching: boolean }
export type Store<S> = setmetatable<Fields<S>, typeof(Store)>

function Store.new<S>(reducer: Reducer<S>, initial: S): Store<S>
	return setmetatable({ state = initial, reducer = reducer, listeners = {}, dispatching = false }, Store)
end

function Store.getState<S>(self: Store<S>): S
	return self.state
end

function Store.dispatch<S>(self: Store<S>, action: Action)
	assert(not self.dispatching, "reducers may not dispatch")
	self.dispatching = true
	local ok, newState = pcall(self.reducer, self.state, action)
	self.dispatching = false
	if not ok then
		error(newState, 0)
	end
	local old = self.state
	if newState == old then
		return -- nothing changed: nobody is told
	end
	self.state = newState
	for _, listener in table.clone(self.listeners) do
		listener(newState, old)
	end
end

-- Returns a function that unsubscribes.
function Store.subscribe<S>(self: Store<S>, listener: (S, S) -> ()): () -> ()
	table.insert(self.listeners, listener)
	return function()
		local i = table.find(self.listeners, listener)
		if i then
			table.remove(self.listeners, i)
		end
	end
end

-- Remembers its last input and output, so a selector called with the same
-- state (or the same slice) recomputes nothing.
function Store.memo<A, R>(fn: (A) -> R): (A) -> R
	local lastInput: any = {} -- a unique value no real input equals
	local lastOutput: any = nil
	return function(input: A): R
		if input ~= lastInput then
			lastInput = input
			lastOutput = fn(input)
		end
		return lastOutput
	end
end

return Store
```

Why this structure pays off in a large UI:

- **Every change goes through one door.** Logging dispatched actions shows exactly what happened before a bug, and the action log can be replayed in a test.
- **Reducers are pure**, so they are tested without any UI.
- **Selectors derive data**: "visible items after filtering and sorting" is computed from state, not stored, so it can never disagree with the inventory. `Store.memo` remembers the last input and output, so a selector called again with the same state does no work.

The server is the authority on inventory (Chapter 9); the store holds the client's copy. When the server sends an inventory update, the client dispatches `inventoryReplaced` or `itemAdded`, and the screen follows.

## 13.3 How reactive state works

Fusion's model, and the "signals" found in many web frameworks, rests on three ideas that fit in one module:

1. A **Value** holds a piece of state that you set directly.
2. A **Computed** derives its value from other state objects. While it runs, every state object it reads through `use` is recorded as a **dependency**.
3. When a Value is set, everything downstream is marked stale and recomputed **once**, in an order where each node's inputs are already fresh, and **observers** of changed nodes run.

```luau
--!strict
-- Reactive: the core of frameworks like Fusion, from scratch.
-- A Value holds state. A Computed derives a value from others, tracking
-- which ones it read through `use`. When a Value changes, everything that
-- depends on it is marked stale and recomputed, once, in dependency order.
-- An Observer runs a callback when what it watches changes.
-- Runs in any Luau.

local Reactive = {}

type Node = {
	kind: "value" | "computed",
	value: any,
	dependents: { [Node]: true },
	dependencies: { [Node]: true },
	compute: ((use: (Node) -> any) -> any)?,
	observers: { () -> () },
	depth: number, -- longest path from a Value; used to recompute in order
}
export type State = Node

local function use(self: Node, other: Node): any
	self.dependencies[other] = true
	other.dependents[self] = true
	self.depth = math.max(self.depth, other.depth + 1)
	return other.value
end

local function recompute(node: Node): boolean
	for dep in node.dependencies do
		dep.dependents[node] = nil -- dependencies are re-discovered every run
	end
	node.dependencies = {}
	node.depth = 0
	local new = (node.compute :: any)(function(other: Node)
		return use(node, other)
	end)
	local changed = new ~= node.value
	node.value = new
	return changed
end

function Reactive.Value(initial: any): State
	return { kind = "value", value = initial, dependents = {}, dependencies = {}, observers = {}, depth = 0 }
end

function Reactive.Computed(compute: (use: (State) -> any) -> any): State
	local node: Node = { kind = "computed", value = nil, dependents = {}, dependencies = {}, compute = compute, observers = {}, depth = 0 }
	recompute(node)
	return node
end

function Reactive.peek(node: State): any
	return node.value
end

-- Sets a Value and updates everything downstream exactly once.
function Reactive.set(node: State, newValue: any)
	assert(node.kind == "value", "only Values can be set")
	if node.value == newValue then
		return
	end
	node.value = newValue
	-- Collect every node downstream.
	local stale: { Node } = {}
	local seen: { [Node]: boolean } = {}
	local function collect(n: Node)
		for d in n.dependents do
			if not seen[d] then
				seen[d] = true
				table.insert(stale, d)
				collect(d)
			end
		end
	end
	collect(node)
	-- Recompute shallow nodes first, so each sees fresh inputs.
	table.sort(stale, function(a, b)
		return a.depth < b.depth
	end)
	local changed: { [Node]: boolean } = { [node] = true }
	for _, n in stale do
		local inputChanged = false
		for dep in n.dependencies do
			if changed[dep] then
				inputChanged = true
				break
			end
		end
		if inputChanged and recompute(n) then
			changed[n] = true
		end
	end
	for n in changed do
		for _, callback in n.observers do
			callback()
		end
	end
end

-- Calls callback whenever node's value changes. Returns a disconnect function.
function Reactive.observe(node: State, callback: () -> ()): () -> ()
	table.insert(node.observers, callback)
	return function()
		local i = table.find(node.observers, callback)
		if i then
			table.remove(node.observers, i)
		end
	end
end

return Reactive
```

The tests show the behaviour a UI needs:

```luau
local Spec = require("./Spec")
local Store = require("./Store")
local Reactive = require("./Reactive")
local Virtualize = require("./Virtualize")
local describe, it, expect = Spec.describe, Spec.it, Spec.expect

local function reducer(state, action)
	if action.type == "setFilter" then
		if state.filter == action.filter then return state end
		return { items = state.items, filter = action.filter }
	elseif action.type == "addItem" then
		local items = table.clone(state.items)
		table.insert(items, action.item)
		return { items = items, filter = state.filter }
	end
	return state
end

describe("Store", function()
	it("notifies listeners only when state changes", function()
		local store = Store.new(reducer, { items = {}, filter = "all" })
		local calls = 0
		local unsubscribe = store:subscribe(function() calls += 1 end)
		store:dispatch({ type = "setFilter", filter = "weapon" })
		store:dispatch({ type = "setFilter", filter = "weapon" }) -- same: no change
		store:dispatch({ type = "unknown" })
		expect(calls).toBe(1)
		unsubscribe()
		store:dispatch({ type = "setFilter", filter = "armor" })
		expect(calls).toBe(1)
	end)
	it("memoised selectors recompute only for new state", function()
		local store = Store.new(reducer, { items = { { kind = "weapon" }, { kind = "armor" } }, filter = "weapon" })
		local runs = 0
		local visible = Store.memo(function(state)
			runs += 1
			local out = {}
			for _, item in state.items do
				if state.filter == "all" or item.kind == state.filter then table.insert(out, item) end
			end
			return out
		end)
		expect(#visible(store:getState())).toBe(1)
		visible(store:getState())
		expect(runs).toBe(1)
		store:dispatch({ type = "setFilter", filter = "all" })
		expect(#visible(store:getState())).toBe(2)
		expect(runs).toBe(2)
	end)
	it("forbids dispatching from a reducer", function()
		local store
		store = Store.new(function(s, a)
			if a.type == "loop" then store:dispatch({ type = "x" }) end
			return s
		end, {})
		expect(function() store:dispatch({ type = "loop" }) end).toThrow("reducers may not dispatch")
	end)
end)

describe("Reactive", function()
	it("recomputes derived values and observers once per change", function()
		local coins = Reactive.Value(100)
		local price = Reactive.Value(30)
		local canAfford = Reactive.Computed(function(use) return use(coins) >= use(price) end)
		local label = Reactive.Computed(function(use)
			return if use(canAfford) then "Buy" else "Need " .. (use(price) - use(coins)) .. " more"
		end)
		local labelRuns = 0
		local seen = {}
		Reactive.observe(label, function() labelRuns += 1 table.insert(seen, Reactive.peek(label)) end)
		expect(Reactive.peek(label)).toBe("Buy")
		Reactive.set(coins, 10)
		expect(seen).toEqual({ "Need 20 more" })
		Reactive.set(coins, 15) -- canAfford stays false, but the label text changes
		expect(seen).toEqual({ "Need 20 more", "Need 15 more" })
		Reactive.set(price, 30) -- unchanged value: nothing runs
		expect(labelRuns).toBe(2)
	end)
	it("re-discovers dependencies when a branch changes", function()
		local showDetails = Reactive.Value(false)
		local details = Reactive.Value("rare rifle")
		local text = Reactive.Computed(function(use) return if use(showDetails) then use(details) else "..." end)
		Reactive.set(details, "epic rifle") -- not read yet: no effect
		expect(Reactive.peek(text)).toBe("...")
		Reactive.set(showDetails, true)
		expect(Reactive.peek(text)).toBe("epic rifle")
		Reactive.set(details, "legendary rifle")
		expect(Reactive.peek(text)).toBe("legendary rifle")
	end)
end)

describe("Virtualize", function()
	it("creates only visible rows plus a buffer", function()
		local w = Virtualize.window(2000, 48, 0, 576, 2)
		expect(w.first).toBe(1)
		expect(w.last).toBe(14) -- 12 visible + 2 buffer
		expect(w.totalHeight).toBe(96000)
		local mid = Virtualize.window(2000, 48, 4800, 576, 2)
		expect(mid.first).toBe(99) -- row 101 is at the top; 2 buffer rows above
		expect(mid.last).toBe(114)
		expect(mid.offset).toBe(98 * 48)
	end)
	it("clamps at the end and handles empty lists and grids", function()
		local w = Virtualize.window(20, 48, 99999, 576, 2)
		expect(w.last).toBe(20)
		expect(Virtualize.window(0, 48, 0, 576, 2).last).toBe(0)
		local g = Virtualize.grid(103, 5, 100, 0, 400, 1)
		expect(g.first).toBe(1)
		expect(g.last).toBe(25) -- rows 1-5 (4 visible + 1 buffer), 5 per row
	end)
end)
Spec.run()
```

All seven tests pass. Two subtleties are worth reading closely in the second reactive test. Dependencies are **re-discovered on every run**: when `showDetails` is false, the computed text does not read `details`, so changing `details` does nothing; once `showDetails` is true, it does. And an update whose value is unchanged stops there: setting the price to the price it already had runs nothing.

Real Fusion adds what this sketch omits: **scopes** that own state objects and destroy them together, instance creation bound to state, list helpers such as `ForValues` that create and destroy UI for each item, animation helpers (`Tween` and `Spring`), and careful handling of cleanup. Knowing the core makes all of that predictable.

## 13.4 Virtualised lists

An inventory with 2,000 items does not need 2,000 row frames. Only about a dozen are visible at a time. A **virtualised list** creates frames only for the visible rows plus a small buffer, and as the player scrolls, it reuses those frames for different items:

```luau
--!strict
-- Virtualize: which rows of a long list need real UI objects.
-- An inventory of 2,000 items shows about 12 rows at once; creating 2,000
-- row frames wastes memory and time. Instead, create only the visible rows
-- (plus a small buffer) and reposition them as the list scrolls.
-- Runs in any Luau.

local Virtualize = {}

export type Window = { first: number, last: number, offset: number, totalHeight: number }

-- scrollY: the canvas position at the top of the view, in pixels.
-- viewHeight: the visible height. rowHeight: height of one row.
-- buffer: extra rows above and below, so fast scrolling does not show gaps.
function Virtualize.window(count: number, rowHeight: number, scrollY: number, viewHeight: number, buffer: number): Window
	local totalHeight = count * rowHeight
	if count == 0 then
		return { first = 1, last = 0, offset = 0, totalHeight = 0 }
	end
	local maxScroll = math.max(0, totalHeight - viewHeight)
	local y = math.clamp(scrollY, 0, maxScroll)
	local first = math.max(1, math.floor(y / rowHeight) + 1 - buffer)
	local last = math.min(count, math.ceil((y + viewHeight) / rowHeight) + buffer)
	return { first = first, last = last, offset = (first - 1) * rowHeight, totalHeight = totalHeight }
end

-- Grid version: items laid out in rows of `columns`.
function Virtualize.grid(count: number, columns: number, cellHeight: number, scrollY: number, viewHeight: number, buffer: number): Window
	local rows = math.ceil(count / columns)
	local w = Virtualize.window(rows, cellHeight, scrollY, viewHeight, buffer)
	if rows == 0 then
		return w
	end
	return {
		first = (w.first - 1) * columns + 1,
		last = math.min(count, w.last * columns),
		offset = w.offset,
		totalHeight = w.totalHeight,
	}
end

return Virtualize
```

How it fits into a `ScrollingFrame`:

1. Set the canvas height to `totalHeight`, so the scroll bar is the right size for 2,000 items.
2. On each change of `CanvasPosition.Y` (and on resize), compute the window.
3. Show items `first` to `last` in a pool of row frames, positioned starting at `offset`. Rows that left the window go back to the pool.

With 48-pixel rows and a 576-pixel view, the window holds 12 visible rows plus 2 buffer rows: 14 frames instead of 2,000. Creating and laying out a frame is one of the more expensive things UI code does, so this is the single biggest performance win for large lists, in any framework.

## 13.5 The inventory in React

React-lua is installed with Wally (packages `jsdotlua/react` and `jsdotlua/react-roblox`). A component is a function from props to elements; hooks hold state and side effects:

```luau
--!strict
-- StarterPlayerScripts/Client/UI/InventoryApp (Studio, React-lua)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local React = require(ReplicatedStorage.Packages.React)
local ReactRoblox = require(ReplicatedStorage.Packages.ReactRoblox)
local Virtualize = require(ReplicatedStorage.Shared.Util.Virtualize)
local store = require(script.Parent.InventoryStore)

local e = React.createElement
local ROW_HEIGHT = 48

-- Subscribes a component to the store and re-renders when the selected data changes.
local function useSelector<T>(select: (any) -> T): T
	local value, setValue = React.useState(select(store:getState()))
	React.useEffect(function()
		return store:subscribe(function(state)
			setValue(select(state))
		end)
	end, {})
	return value
end

local function ItemRow(props: { item: any, y: number })
	return e("TextButton", {
		Size = UDim2.new(1, 0, 0, ROW_HEIGHT),
		Position = UDim2.fromOffset(0, props.y),
		Text = props.item.name,
		[React.Event.Activated] = function()
			store:dispatch({ type = "selectItem", id = props.item.id })
		end,
	})
end

local function InventoryList()
	local items = useSelector(require(script.Parent.Selectors).visibleItems)
	local scrollY, setScrollY = React.useState(0)
	local window = Virtualize.window(#items, ROW_HEIGHT, scrollY, 576, 2)
	local rows = {}
	for i = window.first, window.last do
		local item = items[i]
		rows[item.id] = e(ItemRow, { item = item, y = (i - 1) * ROW_HEIGHT })
	end
	return e("ScrollingFrame", {
		Size = UDim2.fromOffset(400, 576),
		CanvasSize = UDim2.fromOffset(0, window.totalHeight),
		[React.Change.CanvasPosition] = function(frame: ScrollingFrame)
			setScrollY(frame.CanvasPosition.Y)
		end,
	}, rows)
end

local root = ReactRoblox.createRoot(Instance.new("Folder"))
local gui = Instance.new("ScreenGui")
gui.Name = "Inventory"
gui.ResetOnSpawn = false
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
root:render(ReactRoblox.createPortal(e(InventoryList), gui))
```

Points that matter:

- **Keys.** Rows are keyed by item id, so when the list scrolls or is re-sorted, React moves existing row instances instead of destroying and recreating them.
- **Selectors, not whole state.** `useSelector` re-renders only when the selected data changes; with `Store.memo` selectors, unrelated changes (a panel opening) do not rebuild the item list.
- **Only the window renders.** At most 14 rows exist, whatever the inventory size.

## 13.6 The inventory in Fusion

The same list in Fusion 0.3, where state objects live in a **scope** and properties bind directly to state:

```luau
--!strict
-- StarterPlayerScripts/Client/UI/InventoryFusion (Studio, Fusion 0.3)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Fusion = require(ReplicatedStorage.Packages.Fusion)
local Virtualize = require(ReplicatedStorage.Shared.Util.Virtualize)
local store = require(script.Parent.InventoryStore)
local Selectors = require(script.Parent.Selectors)

local Children, OnEvent, OnChange = Fusion.Children, Fusion.OnEvent, Fusion.OnChange
local ROW_HEIGHT = 48

local scope = Fusion.scoped(Fusion)
local items = scope:Value(Selectors.visibleItems(store:getState()))
table.insert(scope, store:subscribe(function(state)
	items:set(Selectors.visibleItems(state))
end))

local scrollY = scope:Value(0)
local window = scope:Computed(function(use)
	return Virtualize.window(#use(items), ROW_HEIGHT, use(scrollY), 576, 2)
end)
local visible = scope:Computed(function(use)
	local w, list = use(window), use(items)
	local out = {}
	for i = w.first, w.last do
		table.insert(out, { item = list[i], y = (i - 1) * ROW_HEIGHT })
	end
	return out
end)

scope:New "ScreenGui" {
	Name = "Inventory",
	ResetOnSpawn = false,
	Parent = Players.LocalPlayer:WaitForChild("PlayerGui"),
	[Children] = scope:New "ScrollingFrame" {
		Size = UDim2.fromOffset(400, 576),
		CanvasSize = scope:Computed(function(use)
			return UDim2.fromOffset(0, use(window).totalHeight)
		end),
		[OnChange "CanvasPosition"] = function(position: Vector2)
			scrollY:set(position.Y)
		end,
		[Children] = scope:ForValues(visible, function(_use, rowScope, row)
			return rowScope:New "TextButton" {
				Size = UDim2.new(1, 0, 0, ROW_HEIGHT),
				Position = UDim2.fromOffset(0, row.y),
				Text = row.item.name,
				[OnEvent "Activated"] = function()
					store:dispatch({ type = "selectItem", id = row.item.id })
				end,
			}
		end),
	},
}
```

Fusion's `ForValues` creates a button per entry of `visible`. Because entries are new tables on each recompute, this simple version recreates row buttons as the window moves; a production version keys rows by item id (Fusion's `ForPairs` with item ids as keys) so existing buttons are reused. `scope:doCleanup()` destroys everything the scope created when the screen closes, which is how Fusion avoids the leaks that hand-written UI suffers.

The APIs above follow Fusion 0.3's documentation; Fusion's API changed substantially between 0.2 and 0.3, so check the version you install.

## 13.7 Choosing between them

| Question | React-lua | Fusion |
| --- | --- | --- |
| Team knows web React | Strong fit: same concepts and hooks | New concepts to learn |
| Very frequent small updates (health bars, timers) | Re-renders components; fine with care | Updates only the bound property |
| Large component trees, shared patterns, testing tools | Mature ecosystem, testing library | Smaller ecosystem |
| Mental model | "UI is a function of state, re-run on change" | "Properties are bound to state objects" |

Both are good choices, and both work with the same store. Rift Raiders uses React for menus and inventory, because its UI team knows React, and plain property updates (driven by `Reactive`-style observers) for the in-game HUD, where a few numbers change every frame.

## 13.8 Gamepads, touch and accessibility

A third of players may use a gamepad or a touch screen. Rules that keep complex UI usable:

- **Every action reachable without a mouse.** Buttons must be selectable (`Selectable = true` on interactive elements) and reachable with the D-pad. Set `GuiService.SelectedObject` to a sensible first element when a menu opens, and restore it when a submenu closes.
- **Explicit navigation where the automatic order is wrong.** `NextSelectionUp`, `NextSelectionDown` and friends override the engine's guess between elements.
- **Touch targets at least 44 pixels**, and nothing important under the thumbs' resting positions.
- **Do not rely on colour alone.** Rarity is shown by colour and by an icon or label, for colour-blind players.
- **Text scales.** Use `TextScaled` sparingly; prefer layouts with `UITextSizeConstraint` and enough room for longer translations.
- **Localisation.** Rift Raiders' UI strings go through the localisation table, never concatenated from pieces, because word order differs between languages. Use format strings with named parameters ("Need \{amount\} more") so translators can move the number.

## 13.9 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| UI state scattered across instances | Screens disagree with each other and with the server | One store; UI derives from it |
| Reducers that modify old state | Changes go unnoticed (same table), or undo breaks | Return new tables for changes, the same table for no change |
| Creating a frame per item for long lists | Slow opening, high memory | Virtualise |
| Unkeyed lists | Rows recreated on every change; scroll position and focus lost | Key by stable item id |
| Subscribing components to the whole store | Every change re-renders everything | Memoised selectors per component |
| Forgetting cleanup | Connections and instances leak each time a menu opens | Scopes (Fusion) or effect cleanups (React) |
| Mouse-only interactions | Gamepad and touch players cannot use the screen | Selection, navigation and large targets |

## Exercises

1. **Sorting reducer.** Add `setSort` with modes `name`, `rarity`, `newest` to the inventory reducer and a memoised `visibleItems` selector that filters and sorts. Test that dispatching the current sort mode again does not notify listeners.
2. **Undo.** Write `withUndo(reducer)` that wraps any reducer so an `undo` action restores the previous state, keeping up to 20 states. Test undoing a filter change twice.
3. **Diamond dependencies.** In the reactive core, create `a`, then `b = a * 2` and `c = a + 1`, then `d = b + c`. Set `a` and count how many times `d` recomputes. Explain why sorting by depth matters for this shape.
4. **Variable row heights.** Some inventory rows are expanded (96 pixels) and others collapsed (48). Write `windowVariable(heights, scrollY, viewHeight, buffer)` using a prefix sum of heights and binary search, so finding the window is logarithmic in the number of rows. Test it against a brute-force scan.
5. **Selection memory.** Write a pure `SelectionStack` with `push(menuId, selectedId)` and `pop()` that remembers which element was selected in each menu, so closing a submenu returns the gamepad selection to where it was. Test nested menus three deep.
