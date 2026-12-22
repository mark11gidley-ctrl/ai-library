# Appendix B: Glossary


| Term | Meaning |
| --- | --- |
| Array part | The section of a table that stores integer keys 1..n contiguously, for speed (Chapter 5). |
| Border | An index n where `t[n]` is not nil and `t[n+1]` is nil; `#t` returns some border (Chapter 5). |
| Bytecode | The instructions of Lua's virtual machine, produced by the compiler and listed by `luac -l` (Chapter 13). |
| C API | The functions and macros through which C code embeds and extends Lua (Chapter 14). |
| Chunk | A unit of Lua code that is compiled and run as a whole: a file or a string passed to `load`. |
| Closure | A function together with the outer local variables (upvalues) it captures (Chapter 4). |
| Coroutine | A function that can suspend itself with `yield` and be resumed later, keeping its state (Chapter 11). |
| Dispatch table | A table that maps keys to functions, used instead of a `switch` statement (Chapter 5). |
| Embedding | Running Lua inside a host program written in C or C++ (Chapter 14). |
| Environment | The table a chunk uses for its global names: `_ENV` in 5.2 and later, `setfenv` in 5.1 (Chapters 2 and 15). |
| Finalizer | A `__gc` metamethod, run before the garbage collector frees an object (Chapter 13). |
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
| Protected call | Calling a function with `pcall`, `xpcall` or `lua_pcall` so errors are caught, not propagated (Chapter 10). |
| Proper tail call | A call in the form `return f(args)` that reuses the caller's stack frame (Chapter 4). |
| Proxy | An empty table whose metamethods intercept every read and write to another table (Chapter 7). |
| Registry | A table only C code can reach, used to hold Lua values between C calls (Chapter 14). |
| Sandbox | A restricted environment for running untrusted code safely (Chapter 16). |
| Sequence | A table whose positive integer keys are exactly 1..n with no holes (Chapter 5). |
| Stack (virtual) | The array of values through which C and Lua pass arguments and results (Chapter 14). |
| To-be-closed variable | A local declared with `<close>`, whose value's `__close` metamethod runs when it leaves scope (Chapters 2 and 7). |
| Upvalue | An outer local variable captured by a closure (Chapter 4). |
| Userdata | A block of raw memory managed by Lua, used by C code to represent its own objects (Chapter 14). |
| Weak table | A table whose keys or values do not keep objects alive, set with `__mode` (Chapter 13). |
