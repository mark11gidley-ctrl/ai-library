# Appendix C: References


## Pages checked for this book

These pages were opened while writing this book, in December 2026, to confirm the APIs and limits it uses. Roblox updates its documentation often; check the live page when something differs.

- [Data stores](https://create.roblox.com/docs/cloud-services/data-stores) (Roblox Creator Documentation): `GetDataStore`, `UpdateAsync` rules, metadata, Studio access.
- [Data store error codes and limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits): key and value sizes, request budgets, throughput and storage limits.
- [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote): `RemoteEvent`, `RemoteFunction`, `UnreliableRemoteEvent`, argument limitations.
- [UnreliableRemoteEvent reference](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent): the 1,000-byte payload limit and send throttling.
- [Script types and locations](https://create.roblox.com/docs/scripting/locations): `RunContext`, containers and the recommended project structure.
- [ModuleScripts](https://create.roblox.com/docs/scripting/scripts/modulescripts).
- [Deferred engine events](https://create.roblox.com/docs/scripting/events/deferred): `SignalBehavior` and its pitfalls.
- [Parallel Luau](https://create.roblox.com/docs/scripting/multithreading): actors, thread safety levels, `SharedTable`, messaging.
- [Input Action System](https://create.roblox.com/docs/input/input-action-system): contexts, actions, bindings and their events.
- [Server authority model](https://create.roblox.com/docs/projects/server-authority): `AuthorityMode`, prediction and its requirements.
- [Developer products](https://create.roblox.com/docs/production/monetization/developer-products): `ProcessReceipt`, creating products.
- [MarketplaceService reference](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService): `BindReceiptHandler`, receipt fields, purchase methods and events.
- [Game passes](https://create.roblox.com/docs/production/monetization/passes): ownership checks, prompts, free trial caveats.
- [Paid random items](https://create.roblox.com/docs/production/monetization/paid-random-items): odds disclosure and `ArePaidRandomItemsRestricted`.
- [Text filtering](https://create.roblox.com/docs/ui/text-filtering): `TextService:FilterStringAsync` and when filtering is required.
- [Luau syntax](https://luau.org/syntax/) (luau.org): every syntax extension over Lua 5.1 used in Chapter 2.
- [General release: Luau's new type solver](https://devforum.roblox.com/t/general-release-luau%E2%80%99s-new-type-solver/4084991) (Roblox Developer Forum, November 2025): defaults, `UseNewLuauTypeSolver`, `LuauTypeCheckMode`.

## Further reading

These were not opened for this book but are the standard places to go next:

- The **Roblox Creator Documentation** at create.roblox.com/docs, especially the Engine API reference for every class used in this book.
- The **Roblox Developer Forum** (devforum.roblox.com) for announcements of engine changes.
- The **Luau** website (luau.org) for the type system, type functions and the standard library.
- **Rojo** (rojo.space) for file-based development.
- **ProfileStore** by loleris, a widely used session-locked data store library.
- **Lune** for running Luau scripts and tests outside Roblox.
- **luau-lsp**, **Selene** and **StyLua** for editor support, linting and formatting.
