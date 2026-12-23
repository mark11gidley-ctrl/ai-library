# References


These are the primary sources behind this book. Each link was checked on 23 December 2026. Release dates and version facts in the text come from the Lua.org pages listed first; behaviour claims were checked by running the code, as the Preface describes.

## Lua itself

- Roberto Ierusalimschy, Luiz Henrique de Figueiredo and Waldemar Celes, *Lua 5.5 Reference Manual*. The official definition of the language and the C API. https://www.lua.org/manual/5.5/
- *Lua 5.4 Reference Manual*, for the differences this book marks. https://www.lua.org/manual/5.4/
- Lua.org, "Version history": release dates and the main changes in each version, including 5.5.0 (22 December 2025). https://www.lua.org/versions.html
- Lua.org, "News": bug-fix releases, including Lua 5.5.1 (3 August 2026) and Lua 5.4's last release (25 August 2026). https://www.lua.org/news.html
- Lua.org, "Bugs": known bugs in each release, with examples and fixes. Worth reading before you blame your own code for a crash in a C module. https://www.lua.org/bugs.html
- Lua source repository on GitHub, mirrored irregularly from the authors' own repository; the headers quoted in Chapters 2, 4, 5 and 9 are from the 5.5.1 source. https://github.com/lua/lua
- Roberto Ierusalimschy, Luiz Henrique de Figueiredo and Waldemar Celes, "The Implementation of Lua 5.0", *Journal of Universal Computer Science* 11(7), 2005. The register machine, the array part of tables, closures and coroutines; much of it still describes Lua 5.5. https://www.lua.org/doc/jucs05.pdf
- Roberto Ierusalimschy, *Programming in Lua*, 4th edition, Lua.org, 2016. The standard introduction, written for Lua 5.3.

## LuaJIT

- The LuaJIT project: documentation for the compiler, its command-line options (`-jv`, `-jdump`, `-jp`) and its extensions. https://luajit.org/
- "Extensions": what LuaJIT adds to Lua 5.1, including the parts of 5.2 it supports. https://luajit.org/extensions.html
- "FFI Library" and its API reference, the basis of Chapter 8. https://luajit.org/ext_ffi.html and https://luajit.org/ext_ffi_api.html
- LuaJIT source repository. https://github.com/LuaJIT/LuaJIT

## Tools and libraries used in this book

- luacheck, the static analyzer of Chapter 16. Its documentation states support for the syntax of Lua 5.1 to 5.4 and LuaJIT, so check 5.5-only syntax with the 5.5 compiler itself, as Exercise 17.4 does. https://github.com/lunarmodules/luacheck
- busted, the test framework of Chapters 16 to 18. https://lunarmodules.github.io/busted/ (source: https://github.com/lunarmodules/busted)
- LuaRocks, the package manager, and its rockspec format. https://luarocks.org/ and https://github.com/luarocks/luarocks/wiki/Rockspec-format
- compat53, a compatibility module that provides Lua 5.3 functions on 5.1 and 5.2, a more complete alternative to Chapter 17's small module. https://luarocks.org/modules/lunarmodules/compat53
- LPeg, Roberto Ierusalimschy's parsing library, the next step after Chapter 13's hand-written parsers. https://www.inf.puc-rio.br/~roberto/lpeg/ ; background in Roberto Ierusalimschy, "A Text Pattern-Matching Tool based on Parsing Expression Grammars", *Software: Practice and Experience* 39(3), 2009, https://www.inf.puc-rio.br/~roberto/docs/peg.pdf
- Lua Language Server (LuaLS), which adds type annotations, completion and diagnostics to editors, and complements luacheck in a large codebase. https://luals.github.io/
- lupa, the Python binding whose bundled Lua 5.5 runtime ran this book's 5.5 examples. https://github.com/scoder/lupa

## Companion books in this library

- *The Lua Handbook*, the first book, which this one continues.
- *How Computers Work: A Practical Guide Through C*, for the C used in Chapters 8 to 11.
- *Data Structures and Algorithms: A Practical Guide in Python*, for the heaps, hash tables and graphs that appear throughout.
