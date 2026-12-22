# Appendix C: References


## Sources checked for this book

These pages were read while writing the book, on 21 and 22 December 2026, to confirm release dates and version details:

- [Lua version history](https://www.lua.org/versions.html): Lua 5.5 released 22 Dec 2025, current release 5.5.1 (3 Aug 2026); Lua 5.4's last release 5.4.9 (25 Aug 2026).
- [Lua 5.5 readme, "Changes since Lua 5.4"](https://www.lua.org/manual/5.5/readme.html): global declarations, named vararg tables, read-only `for` loop variables, `table.create`, float printing, incremental major collections, compact arrays, `luaL_openselectedlibs` and `luaL_makeseed`.
- [Lua 5.5 Reference Manual](https://www.lua.org/manual/5.5/manual.html): the `global` statement and its default, attributes, named varargs and `for` loop control variables.
- [LÖVE releases on GitHub](https://github.com/love2d/love/releases/latest): 11.5, released 3 Dec 2023, is the latest stable release; the [LÖVE 12.0 wiki page](https://www.love2d.org/wiki/12.0) describes the version in development.

Every behaviour shown in an output box was also checked directly by running the code on Lua 5.5 (the runtime in the [lupa](https://pypi.org/project/lupa/) 2.9 package) and Lua 5.4.6, as the preface describes.

## Further reading

These are the official homes of the projects discussed. They were not individually re-read for this book.

- **Lua:** [lua.org](https://www.lua.org), with the reference manuals for every version and the download page.
- **Programming in Lua**, by Roberto Ierusalimschy, the language's chief designer. The fourth edition (2016) covers Lua 5.3; the first edition, for Lua 5.0, is free on lua.org.
- **lua-users wiki:** [lua-users.org/wiki](http://lua-users.org/wiki/), a long-running community collection of recipes and libraries.
- **LuaRocks:** [luarocks.org](https://luarocks.org), packages and documentation.
- **LuaJIT:** [luajit.org](https://luajit.org), including the FFI documentation.
- **LÖVE:** [love2d.org](https://love2d.org) and its wiki for the complete API.
- **Defold:** [defold.com](https://defold.com), manuals and API reference.
- **Luau:** [luau.org](https://luau.org), the language reference and type system guide; Roblox's Creator Documentation covers the engine API.
- **Neovim:** the built-in help, `:help lua-guide`, and [neovim.io](https://neovim.io).
- **lua-language-server:** [luals.github.io](https://luals.github.io), for editor support and annotations.
- **sol2:** [github.com/ThePhD/sol2](https://github.com/ThePhD/sol2), the C++ binding library.

## Further reading for Chapters 15, 17 and 18

These are standard works on the game-programming techniques in the later chapters. They are cited from the author's knowledge and were not re-checked online for this edition:

- Glenn Fiedler, "Fix Your Timestep!", Gaffer On Games (2004): the classic explanation of the accumulator loop and interpolation in Section 15.7.
- Robert Nystrom, *Game Programming Patterns* (Genever Benning, 2014), also free to read online: the chapters "State", "Component", "Event Queue" and "Spatial Partition" cover Sections 17.2, 17.5, 17.6 and 18.3 in more depth.
- Peter E. Hart, Nils J. Nilsson and Bertram Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths", *IEEE Transactions on Systems Science and Cybernetics* 4(2), 1968: the original description of A*.

## Version notes at a glance

| Feature | 5.1 / LuaJIT | 5.4 | 5.5 |
| --- | --- | --- | --- |
| Integer subtype, `//`, bitwise operators | no (LuaJIT has the `bit` library) | yes | yes |
| `goto` | LuaJIT yes, 5.1 no | yes | yes |
| `_ENV` | no (`setfenv`) | yes | yes |
| `<const>`, `<close>` | no | yes | yes |
| Generational GC | no | yes | yes, with incremental major collections |
| `global` declarations | no | no | yes |
| Named varargs `...name` | no | no | yes |
| Read-only `for` loop variables | no | no | yes |
| `table.create` | no | no | yes |
| `collectgarbage("param", ...)` | no | no (`setpause`, `setstepmul`) | yes |
| Floats printed to read back exactly | no | no (14 digits) | yes |
