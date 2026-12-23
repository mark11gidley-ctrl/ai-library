# Appendix B: Glossary


Terms the first book already defined (service, RemoteEvent, ModuleScript and so on) are not repeated. The chapter where a term is explained is in brackets.

| Term | Meaning |
| --- | --- |
| **A/A test** | An experiment where both groups get the same thing; any "significant" result is a false positive. Used to test the experiment pipeline itself. (16) |
| **A/B test** | Showing two versions to two random groups and comparing an outcome. (16) |
| **Actor** | An instance whose scripts can run in parallel with other actors' scripts. (12) |
| **Archetype** | In some ECS designs, the set of component types an entity has; entities with the same set are stored together. (5) |
| **Authority (server)** | The rule that the server's simulation decides what really happened. The server authority model makes the engine enforce it. (7) |
| **Baseline** | The last snapshot a client confirmed receiving; deltas are encoded against it. (6) |
| **Bootstrap** | Estimating uncertainty by resampling the data with replacement many times. (16) |
| **Bucket** | A stable number from 0 to 99 derived from a player's user id and a salt, used for rollouts and test groups. (15) |
| **Component** | A piece of data attached to an entity in an ECS, such as Position or Health. (5) |
| **Confidence interval** | A range that, by a stated method, contains the true value in a stated share of repeated experiments (95 percent here). (16) |
| **Delta** | An encoding of only what changed since a baseline. (6) |
| **Deferred signals** | The engine mode in which event handlers run at defined points rather than immediately. (3, 7) |
| **Dependency injection** | Giving a module the things it uses (a data store, a clock) instead of letting it fetch them, so tests can pass fakes. (2) |
| **ECS** | Entity component system: entities are ids, components are data, systems are functions over entities with certain components. (5) |
| **End-to-end test** | A test that runs many systems together through a whole session, such as a full rift. (17) |
| **Envelope** | A wrapper around a cross-server message carrying its version, sender and time. (10) |
| **Experience config** | A server-side setting edited on the Creator Dashboard and read with `ConfigService`, changeable without a release. (15) |
| **Extrapolation** | Guessing an entity's position past the newest snapshot; used only briefly when snapshots are late. (8) |
| **Fake** | A working, simplified replacement for a dependency in tests, such as an in-memory data store. (4) |
| **Faucet** | Anything that adds currency to the economy. (16) |
| **Feature flag** | A setting that turns a feature on or off for some or all players. (15) |
| **Functional core, imperative shell** | Keeping decisions in pure functions and side effects in a thin outer layer. (2) |
| **Funnel** | A sequence of steps (open shop, view, buy) measured by how many players reach each. (16) |
| **Golden test** | A test that compares output with a saved, reviewed result. (4, 6) |
| **Idempotent** | Safe to do twice: the second time has no further effect. (9, 16, 17) |
| **Interest management** | Sending each client only the entities relevant to it, usually those nearby. (6) |
| **Interpolation** | Showing remote entities slightly in the past, blending between two received snapshots. (8) |
| **Kill switch** | A flag that turns off one risky system immediately. (15) |
| **Lag compensation** | Checking a hit against where targets were when the shooter fired, not where they are now. (7) |
| **Lease** | A lock with an expiry, so a crashed holder cannot hold it forever. (10) |
| **Ledger** | An append-only record of a multi-step operation, used to finish or undo it after a crash. (9) |
| **LPT** | Longest processing time first: a simple, good way to balance jobs across workers. (12) |
| **Migration** | A function that upgrades saved data from one schema version to the next. (9) |
| **Mock** | A test double that records calls so a test can check them. Prefer fakes where possible. (4) |
| **p-value** | How often a difference at least this large would appear by chance if there were no real effect. (16) |
| **Partition** | One shard of a memory store's data, with its own throughput limit. (10) |
| **Pity** | Bad-luck protection that raises the chance of a rare drop after misses. (14) |
| **Poisson disk sampling** | Placing points randomly but no closer than a minimum distance. (14) |
| **Power** | The chance an experiment detects a real effect of a given size. (16) |
| **Prediction** | The client applying its own input immediately instead of waiting for the server. (8) |
| **Prestige** | An endless, escalating sink for players who have finished progression. (16) |
| **Property-based testing** | Testing that a rule holds for many generated inputs, then shrinking a failing input to the smallest. (4) |
| **Quantization** | Rounding values to a fixed precision so they take fewer bits. (6) |
| **Reconciliation** | Correcting a predicted state to the server's, then replaying unacknowledged inputs. (8) |
| **Require-by-string** | Requiring modules by relative path (`./Foo`, `@self/Bar`) instead of instance paths. (3) |
| **Rollback** | Republishing the previous build to undo a bad release. (15, 17) |
| **Rollout** | The share of players a feature is on for; grown in stages. (15) |
| **Salt** | A string mixed into a hash so different flags or tests get independent groups. (15) |
| **Seed** | The number a deterministic generator starts from; the same seed gives the same output. (4, 14) |
| **Session lock** | A marker in saved data saying which server currently owns a profile. (9) |
| **Shrinking** | Reducing a failing generated input to a minimal one. (4) |
| **Sink** | Anything that removes currency from the economy. (16) |
| **Snapshot** | The state of many entities at one tick, as sent to clients. (6) |
| **Soft shutdown** | Moving players off an old server to new ones without kicking them out of the game. (15) |
| **Sparse set** | A data structure with a dense array of values and an index from ids, giving fast add, remove and iteration. (5) |
| **Spatial hash** | A grid of buckets for finding nearby things quickly. (6) |
| **Staged config** | A config edit visible only in Studio play tests until published. (15) |
| **Thread safety level** | How safely an API can be called from parallel Luau: Unsafe, Read Parallel, Local Safe or Safe. (12) |
| **Tick** | One fixed step of simulation. (7, 8) |
| **Time slicing** | Spreading work across frames so no single frame takes too long. (11) |
| **Varint** | An integer encoding that uses fewer bytes for small numbers. (6) |
| **Virtualization (UI)** | Creating only the list rows that are visible. (13) |
