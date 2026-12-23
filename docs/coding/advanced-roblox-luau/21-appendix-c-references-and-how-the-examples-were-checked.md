# Appendix C: References and how the examples were checked


## How the code in this book was checked

- **Pure modules ran.** Every module marked "Runs in any Luau" was run on the open-source Luau virtual machine (Luau 0.663, embedded in a small Rust runner through the `mlua` crate, in a sandboxed global environment like Roblox's). The final run of the whole suite: **217 tests in 36 test files, all passing**, taking about 45 seconds; 119 of those tests are the chapters' unit tests and run in under four seconds. Every `luau` code block in the book (155 of them) was also compiled to check its syntax.
- **Benchmarks were measured,** on one Linux machine in December 2026, with the method in Chapter 11. Absolute times will differ on your hardware and in the Roblox client; the ratios are what to take away.
- **Engine code was not run in Studio.** Listings marked "Studio" were written against the documentation pages below as they stood in December 2026 and checked API by API, but not executed inside Roblox. Before relying on one, check it against the current reference, especially for features that were recent in 2026 (the server authority model, experience configs, require-by-string aliases, memory store hash maps and the Open Cloud Luau execution API).
- **Statistics were checked independently.** The A/B sample-size formula and normal distribution values were compared with Python's `statistics.NormalDist`; the Mulberry32 random generator was compared with a Python implementation of the same algorithm.

## Roblox documentation (create.roblox.com)

Language and libraries:
- Luau overview: https://create.roblox.com/docs/luau
- Luau globals: https://create.roblox.com/docs/reference/engine/globals/LuaGlobals
- buffer library: https://create.roblox.com/docs/reference/engine/libraries/buffer
- ModuleScripts and require: https://create.roblox.com/docs/scripting/scripts/modulescripts
- Deferred events: https://create.roblox.com/docs/scripting/events/deferred
- Remote events and callbacks: https://create.roblox.com/docs/scripting/events/remote
- UnreliableRemoteEvent: https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent

Simulation, security and input:
- Server authority: https://create.roblox.com/docs/projects/server-authority
- Input action system: https://create.roblox.com/docs/input/input-action-system
- Parallel Luau: https://create.roblox.com/docs/scripting/multithreading

Data and cross-server:
- Data stores: https://create.roblox.com/docs/cloud-services/data-stores
- Data store error codes and limits: https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits
- Data store versioning, listing and caching: https://create.roblox.com/docs/cloud-services/data-stores/versioning-listing-and-caching
- Memory stores: https://create.roblox.com/docs/cloud-services/memory-stores
- Memory store hash map: https://create.roblox.com/docs/cloud-services/memory-stores/hash-map
- Memory store queue: https://create.roblox.com/docs/cloud-services/memory-stores/queue
- Memory store best practices: https://create.roblox.com/docs/cloud-services/memory-stores/best-practices
- MemoryStoreService: https://create.roblox.com/docs/reference/engine/classes/MemoryStoreService
- MessagingService: https://create.roblox.com/docs/reference/engine/classes/MessagingService
- Teleporting between places: https://create.roblox.com/docs/projects/teleport

Performance:
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- MicroProfiler walkthrough: https://create.roblox.com/docs/performance-optimization/microprofiler/use-microprofiler
- Script Profiler: https://create.roblox.com/docs/studio/optimization/scriptprofiler
- Improve performance: https://create.roblox.com/docs/performance-optimization/improve

Live operations, analytics and monetization:
- Experience configs: https://create.roblox.com/docs/production/configs
- AnalyticsService: https://create.roblox.com/docs/reference/engine/classes/AnalyticsService
- Economy events: https://create.roblox.com/docs/production/analytics/economy-events
- Custom fields: https://create.roblox.com/docs/production/analytics/custom-fields
- Subscriptions: https://create.roblox.com/docs/production/monetization/subscriptions
- MarketplaceService: https://create.roblox.com/docs/reference/engine/classes/MarketplaceService
- Developer products: https://create.roblox.com/docs/production/monetization/developer-products
- Paid random items: https://create.roblox.com/docs/production/monetization/paid-random-items
- Text filtering: https://create.roblox.com/docs/ui/text-filtering

Open Cloud:
- Places (including place publishing): https://create.roblox.com/docs/cloud/reference/features/places
- Luau execution: https://create.roblox.com/docs/cloud/reference/features/luau-execution

## Language and tools

- Luau source code and tests: https://github.com/luau-lang/luau
- Luau RFCs: https://github.com/luau-lang/rfcs
- Luau syntax reference: https://luau.org/syntax/
- Announcement of the new type solver's general release: https://devforum.roblox.com/t/general-release-luau%E2%80%99s-new-type-solver/4084991
- Rojo: https://github.com/rojo-rbx/rojo
- Rokit: https://github.com/rojo-rbx/rokit
- Wally: https://github.com/UpliftGames/wally
- StyLua: https://github.com/JohnnyMorganz/StyLua
- Selene: https://github.com/Kampfkarren/selene
- luau-lsp: https://github.com/JohnnyMorganz/luau-lsp
- Lune: https://github.com/lune-org/lune
- Jest-Lua: https://github.com/jsdotlua/jest-lua
- React-lua: https://github.com/jsdotlua/react-lua
- Fusion 0.3: https://elttob.uk/Fusion/0.3/
- ProfileStore: https://madstudioroblox.github.io/ProfileStore/api
- jecs: https://github.com/Ukendio/jecs
- Zap: https://github.com/red-blox/zap
- mlua (used to run the tests): https://github.com/mlua-rs/mlua

## Algorithms

- Longest processing time first scheduling: R. L. Graham, "Bounds on Multiprocessing Timing Anomalies", *SIAM Journal on Applied Mathematics* 17(2), 1969.
- Poisson disk sampling: R. Bridson, "Fast Poisson Disk Sampling in Arbitrary Dimensions", SIGGRAPH 2007 sketches.
- Normal distribution approximation: M. Abramowitz and I. A. Stegun, *Handbook of Mathematical Functions*, 1964, formula 7.1.26.
- Client prediction and lag compensation: Y. W. Bernier, "Latency Compensating Methods in Client/Server In-game Protocol Design and Optimization", Game Developers Conference, 2001.
- Peeking at A/B tests: R. Johari, P. Koomen, L. Pekelis and D. Walsh, "Always Valid Inference: Bringing Sequential Analysis to A/B Testing", *Operations Research* 70(3), 2022.
