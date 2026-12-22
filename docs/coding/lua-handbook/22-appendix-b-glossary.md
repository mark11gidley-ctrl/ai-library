# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| A* | A pathfinding algorithm that explores cells in order of known cost plus estimated remaining cost, and finds a shortest path when the estimate never overestimates (Chapter 17). |
| Accumulator | In a fixed-timestep loop, the stored leftover frame time that is spent in whole simulation steps (Chapter 15). |
| Array part | The section of a table that stores integer keys 1..n contiguously, for speed (Chapter 5). |
| Behaviour tree | AI built from small nodes (sequence, selector, condition, action) that each return success, failure or running (Chapter 18). |
| Binary heap | An array arranged so each parent is no larger than its children, giving the smallest item in O(log n); used as a priority queue (Chapter 17). |
| Border | An index n where `t[n]` is not nil and `t[n+1]` is nil; `#t` returns some border (Chapter 5). |
| Bytecode | The instructions of Lua's virtual machine, produced by the compiler and listed by `luac -l` (Chapter 13). |
| C API | The functions and macros through which C code embeds and extends Lua (Chapter 14). |
| Chunk | A unit of Lua code that is compiled and run as a whole: a file or a string passed to `load`. |
| Closure | A function together with the outer local variables (upvalues) it captures (Chapter 4). |
| Coroutine | A function that can suspend itself with `yield` and be resumed later, keeping its state (Chapter 11). |
| Dispatch table | A table that maps keys to functions, used instead of a `switch` statement (Chapter 5). |
| Easing function | A function mapping time from 0 to 1 onto progress from 0 to 1, used to shape tweens (Chapter 18). |
| Embedding | Running Lua inside a host program written in C or C++ (Chapter 14). |
| Entity-component-system (ECS) | A design where entities are ids, components are plain data attached to them, and systems process every entity with a given set of components (Chapter 17). |
| Environment | The table a chunk uses for its global names: `_ENV` in 5.2 and later, `setfenv` in 5.1 (Chapters 2 and 15). |
| Error boundary | A protected call around one independent piece of work, so that its failure is logged and contained (Chapter 10). |
| Finalizer | A `__gc` metamethod, run before the garbage collector frees an object (Chapter 13). |
| Finite state machine | A set of states with rules for moving between them, often written as a transition table (Chapter 18). |
| Fixed timestep | Running the simulation in steps of constant length, independent of the frame rate (Chapter 15). |
| Full coroutine | A coroutine that can yield from any depth of nested function calls (Chapter 11). |
| Garbage collector | The part of Lua that frees memory no longer reachable from the program (Chapter 13). |
| Generational mode | A garbage collection mode that collects young objects often and old ones rarely (Chapter 13). |
| Generic `for` | The loop `for vars in iterator do`, driven by an iterator function (Chapters 3 and 4). |
| Global declaration | The 5.5 `global` statement; once one is in scope, every free name must be declared (Chapter 2). |
| Hash part | The section of a table that stores keys other than consecutive integers (Chapter 5). |
| Hook | A function the debug library calls on calls, returns, lines or every N instructions (Chapter 10). |
| Incremental mode | A garbage collection mode that interleaves small collection steps with the program (Chapter 13). |
| Iterator | A function that returns the next value of a sequence each time it is called (Chapter 4). |
| LuaJIT | A separate, very fast implementation of Lua 5.1 with a just-in-time compiler and an FFI (Chapter 13). |
| LuaRocks | Lua's package manager; a package is a rock described by a rockspec (Chapter 9). |
| Luau | Roblox's language, derived from Lua 5.1, with gradual typing and extra syntax (Chapter 15). |
| Metamethod | A field in a metatable, such as `__add` or `__index`, that defines behaviour for an operation (Chapter 7). |
| Metatable | A table attached to a value that changes how operations on that value behave (Chapter 7). |
| Method | A function stored in a table that takes the object as its first argument, `self`, called with `:` (Chapter 8). |
| Mixin | A set of functions copied into a class to give it a capability without inheritance (Chapter 8). |
| Module | A file that returns a value, usually a table of functions, loaded with `require` (Chapter 9). |
| Named vararg | The 5.5 syntax `function f(...name)` that gives the extra arguments a table name (Chapter 4). |
| Proper tail call | A call in the form `return f(args)` that reuses the caller's stack frame (Chapter 4). |
| Protected call | Calling a function with `pcall`, `xpcall` or `lua_pcall` so errors are caught, not propagated (Chapter 10). |
| Proxy | An empty table whose metamethods intercept every read and write to another table (Chapter 7). |
| Registry | A table only C code can reach, used to hold Lua values between C calls (Chapter 14). |
| Ring buffer | A fixed-size array that overwrites its oldest item, used for logs and input history (Chapter 17). |
| Sandbox | A restricted environment for running untrusted code safely (Chapter 16). |
| Schema | A table that describes the allowed keys, types and defaults of a configuration, used to validate it (Chapter 16). |
| Sequence | A table whose positive integer keys are exactly 1..n with no holes (Chapter 5). |
| Spatial hash | A table of buckets keyed by position, used to find nearby objects without checking every object (Chapter 17). |
| Stack (virtual) | The array of values through which C and Lua pass arguments and results (Chapter 14). |
| State stack | A stack of game states in which only the top one receives updates and input (Chapter 15). |
| Strict mode | A metatable on `_G` that raises an error on reads and writes of undeclared globals (Chapter 9). |
| To-be-closed variable | A local declared with `<close>`, whose value's `__close` metamethod runs when it leaves scope (Chapters 2 and 7). |
| Tween | An animation of a field from one value to another over a duration (Chapter 18). |
| Upvalue | An outer local variable captured by a closure (Chapter 4). |
| Userdata | A block of raw memory managed by Lua, used by C code to represent its own objects (Chapter 14). |
| Weak table | A table whose keys or values do not keep objects alive, set with `__mode` (Chapter 13). |
