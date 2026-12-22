# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| **Actor** | An instance whose descendant scripts can run in parallel with other actors (Parallel Luau). |
| **Anchored** | A part property; anchored parts are never moved by physics. |
| **Assembly** | A group of parts joined rigidly that physics moves as one body. |
| **Attribute** | A custom property you attach to any instance; replicates like a real property. |
| **Backoff** | Waiting longer after each failed retry (1, 2, 4 seconds...), so a busy service is not hammered. |
| **Badge** | An achievement on a player's profile, awarded by the server with `BadgeService:AwardBadgeAsync`. |
| **BindToClose** | `game:BindToClose(f)`: runs `f` before a server shuts down, with up to 30 seconds to finish. |
| **CFrame** | Coordinate frame: a position plus a rotation. |
| **Character** | A player's avatar model in `Workspace`, rebuilt at every spawn. |
| **Client** | A player's device, running client scripts; fully controlled by the player. |
| **CollectionService** | The service that manages tags on instances. |
| **Component** | An object attached to a tagged instance, created and destroyed as the tag comes and goes. |
| **Composition** | Building objects from small parts (health, attack, movement) instead of inheritance trees. |
| **Controller** | In this book, a client-side module with `init` and `start` functions. |
| **Creator Hub** | create.roblox.com: where you manage experiences, products, analytics and documentation. |
| **Data model** | The tree of all instances in a running game, rooted at `game`. |
| **Data store** | Roblox's persistent cloud key-value storage, used through `DataStoreService`. |
| **Deferred events** | The signal mode in which event handlers run at the next resumption point rather than instantly. |
| **Developer product** | A product that can be bought any number of times; granted through receipts. |
| **Experience** | Roblox's word for a game: one or more places published together. |
| **Exploit** | A program that injects code into the Roblox client to cheat. |
| **Game pass** | A product bought once that grants a lasting perk; checked with `UserOwnsGamePassAsync`. |
| **Generalized iteration** | Luau's `for k, v in t do`, which loops over a table without `pairs` or `ipairs`. |
| **Humanoid** | The object inside a character that handles movement, health and animation. |
| **HumanoidRootPart** | The invisible central part of a character; its position is the character's position. |
| **Idempotent** | Safe to apply more than once with the same result; required of receipt handling. |
| **IKControl** | An instance that bends a joint chain so a body part reaches a target (inverse kinematics). |
| **Input Action System** | Declarative input: `InputContext`, `InputAction` and `InputBinding` instances. |
| **Instance** | Any object in the data model; the base class of all engine objects. |
| **JobId** | `game.JobId`: a unique id for the running server; used as a session lock owner. |
| **Luau** | Roblox's programming language: Lua 5.1 with types, a faster VM and extensions. |
| **MemoryStoreService** | Fast, short-lived storage shared by all servers of an experience. |
| **MessagingService** | Best-effort messages between the servers of one experience, by topic. |
| **Metamethod** | A special key in a metatable (`__index`, `__add`, `__eq`...) that changes how a table behaves. |
| **ModuleScript** | A script that returns a value to whoever requires it; runs once per environment. |
| **Native code generation** | Compiling Luau to machine code with `--!native` or `@native`. |
| **Network ownership** | Which machine (server or a client) simulates an unanchored assembly. |
| **NPC** | Non-player character: a character controlled by your scripts. |
| **Ordered data store** | A data store that keeps integer values sorted, used for leaderboards. |
| **PathfindingService** | Computes routes around obstacles for an agent of a given size. |
| **Place** | One world within an experience, saved as a place file. |
| **ProximityPrompt** | A built-in interaction prompt that works on every device. |
| **Receipt** | Roblox's notice that a developer product was bought; must be acknowledged once granted. |
| **Refinement** | The type checker narrowing a value's type after a check such as `if x then`. |
| **RemoteEvent / RemoteFunction** | Instances that carry messages between server and clients. |
| **Replication** | The engine copying the server's changes to clients. |
| **Reserved server** | A server only your teleports can reach, used for private matches. |
| **Robux** | Roblox's virtual currency. |
| **Rojo** | A community tool that syncs files on disk into Studio. |
| **RunContext** | A `Script` property deciding whether it runs on the server or the client. |
| **ScriptContext.Error** | An event that fires whenever any script on that side errors; used for error logging. |
| **Service** | A singleton instance under `game` that owns part of the engine; in this book also a server module. |
| **Session lock** | A marker in saved data recording which server currently owns a player's profile. |
| **Signal** | An event object; Roblox's are `RBXScriptSignal`, and this book has a pure-Luau `Signal` module. |
| **State machine** | A model with a fixed set of states and allowed transitions between them. |
| **StreamingEnabled** | The setting that sends clients only the parts of the world near them. |
| **Strict mode** | `--!strict`: full type checking for a script. |
| **Stud** | Roblox's unit of length. |
| **Studio** | Roblox's editor for building and testing experiences. |
| **Tag** | A string label on an instance, used with `CollectionService`. |
| **Teleport data** | A table sent with a teleport; visible to the client, so never trusted. |
| **Template** | A model kept in storage and cloned when needed. |
| **Token bucket** | A rate-limiting scheme allowing a burst, then a steady refill rate. |
| **Tween** | A smooth change of properties over time, made with `TweenService`. |
| **UDim2** | The scale-plus-offset type used to size and position interface. |
| **UnreliableRemoteEvent** | A remote whose messages may be dropped or reordered; for frequent cosmetic data. |
| **Yield** | To pause a thread until something happens, letting other code run. |
