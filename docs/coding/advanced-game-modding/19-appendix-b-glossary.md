# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| Access widener / access transformer | Fabric and NeoForge files that make listed private members of game classes accessible |
| Bootstrap | The step that starts a mod loader before the game’s own code |
| Class loader | The JVM component that finds and defines classes; each loader has its own set |
| Contract test | A test that exercises a public API as a dependant would |
| Data version | An integer stored with saved data that changes when the data’s shape changes |
| Desync | Machines in a lockstep game computing different states |
| Deterministic | Giving the same result from the same inputs, on every machine and every run |
| Endianness | The order of bytes in a multi-byte number |
| Finalizer | A Harmony patch that runs after the original even if it threw |
| Fuzzing | Testing with large numbers of malformed inputs |
| Golden save | A stored save from a released version, used to test loading and migration |
| IL / IL2CPP | .NET intermediate language; Unity’s build mode that converts it to native code |
| Injection point | Where a Mixin injector places its code (`HEAD`, `RETURN`, `INVOKE` and so on) |
| IoStore | Unreal Engine’s container format (`.utoc` and `.ucas` files) |
| Lockstep | A network model where every machine runs the full simulation from shared inputs |
| Mappings | Translations between obfuscated and readable names |
| Migration | Code that upgrades saved data from one data version to the next |
| MixinExtras | A library of chainable Mixin operations, bundled with Fabric Loader and NeoForge |
| Property-based test | A test of a rule against many generated inputs |
| Reverse patch | A Harmony feature that copies an original method into a stub you can call |
| Sandbox | An environment that exposes only an approved API to scripts |
| Semantic versioning | Major.minor.patch versions that signal breaking changes, additions and fixes |
| Signature (digital) | Proof, checkable with a public key, that the holder of a private key approved some data |
| Transpiler | A Harmony patch that rewrites a method’s IL instructions |
| Vertical slice | A small part of a project finished to release quality in every discipline |
| Zip slip | An archive entry whose path escapes the extraction folder |
