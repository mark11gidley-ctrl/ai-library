# Chapter 14: The C API: Embedding and Extending


Lua was built to be embedded. A C or C++ program creates a Lua state, runs scripts in it, calls Lua functions and exposes its own functions and data to scripts. The same API lets you write Lua modules in C for speed or to reach system libraries. This chapter covers the parts of the C API you need in practice: the stack, calling in both directions, registering functions, userdata with metatables, the registry, and how a game engine typically wires it all together.

All C examples in this chapter were compiled with GCC against the Lua 5.4 headers (`gcc -I/usr/include/lua5.4 file.c -llua5.4`) and run; the output shown is what they printed. The code also builds against Lua 5.5, whose API is largely the same. The 5.5 additions most relevant here are `luaL_openselectedlibs`, for opening only some standard libraries, and `luaL_makeseed`.

## 14.1 The virtual stack

Every exchange between C and Lua goes through a *virtual stack* belonging to the Lua state. C pushes values onto it, Lua functions find their arguments on it, and results come back on it. Positions are addressed by index: `1` is the bottom, `-1` the top, `-2` just below the top.

| Operation | Functions |
| --- | --- |
| Push a value | `lua_pushnil`, `lua_pushboolean`, `lua_pushinteger`, `lua_pushnumber`, `lua_pushstring`, `lua_pushcfunction`, `lua_newtable` |
| Read a value | `lua_toboolean`, `lua_tointeger`, `lua_tonumber`, `lua_tostring`, `lua_touserdata` |
| Check an argument | `luaL_checkinteger`, `luaL_checknumber`, `luaL_checkstring`, `luaL_optinteger`, `luaL_checkudata` |
| Types | `lua_type`, `lua_isnumber`, `lua_isstring`, `lua_istable` |
| Stack management | `lua_gettop`, `lua_settop`, `lua_pop`, `lua_pushvalue`, `lua_rotate`, `lua_insert`, `lua_remove` |
| Tables | `lua_getfield`, `lua_setfield`, `lua_geti`, `lua_seti`, `lua_rawget`, `lua_createtable` |
| Globals | `lua_getglobal`, `lua_setglobal` |

The golden rule: **keep the stack balanced.** Every function that pushes should leave the stack as the caller expects, so pop what you no longer need. Most C API bugs are stack imbalances, and `lua_gettop` is the tool for finding them.

## 14.2 Embedding: running Lua from C

The smallest useful host creates a state, opens the standard libraries, runs a script, reads a global and calls a Lua function:

```c
/* host.c: embed Lua, run a script, read a global and call a Lua function */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

int main(void) {
    lua_State *L = luaL_newstate();          /* a new, empty interpreter */
    luaL_openlibs(L);                        /* load the standard libraries */

    const char *script =
        "difficulty = 'hard'\n"
        "function damage(base, armour)\n"
        "  return math.max(1, base - armour), 'hit'\n"
        "end\n";
    if (luaL_dostring(L, script) != LUA_OK) {
        fprintf(stderr, "error: %s\n", lua_tostring(L, -1));
        lua_close(L);
        return 1;
    }

    lua_getglobal(L, "difficulty");          /* push the global's value */
    printf("difficulty = %s\n", lua_tostring(L, -1));
    lua_pop(L, 1);                           /* keep the stack balanced */

    lua_getglobal(L, "damage");              /* push the function */
    lua_pushinteger(L, 10);                  /* first argument */
    lua_pushinteger(L, 4);                   /* second argument */
    if (lua_pcall(L, 2, 2, 0) != LUA_OK) {   /* 2 args, 2 results, no handler */
        fprintf(stderr, "error: %s\n", lua_tostring(L, -1));
    } else {
        long long dmg = lua_tointeger(L, -2);
        const char *kind = lua_tostring(L, -1);
        printf("damage = %lld (%s)\n", dmg, kind);
        lua_pop(L, 2);
    }
    printf("stack size at end: %d\n", lua_gettop(L));
    lua_close(L);
    return 0;
}
```

Output:

```text
difficulty = hard
damage = 6 (hit)
stack size at end: 0
```

`lua_pcall(L, nargs, nresults, msgh)` is the protected call: it never lets an error escape into C, and returns a status code with the error message on the stack. Always use it for calls into script code, because an unprotected error in Lua `longjmp`s past your C frames.

## 14.3 Extending: calling C from Lua

A C function that Lua can call has the type `int f(lua_State *L)`. It reads its arguments from the stack (index 1 is the first argument), pushes its results, and returns how many results it pushed. The `luaL_check*` functions validate arguments and raise a properly worded Lua error if they are wrong:

```c
/* cfunc.c: expose a C function to Lua scripts */
#include <stdio.h>
#include <math.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

/* distance(x1, y1, x2, y2) -> number */
static int l_distance(lua_State *L) {
    double x1 = luaL_checknumber(L, 1), y1 = luaL_checknumber(L, 2);
    double x2 = luaL_checknumber(L, 3), y2 = luaL_checknumber(L, 4);
    lua_pushnumber(L, hypot(x2 - x1, y2 - y1));
    return 1;                                /* number of results */
}

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);
    lua_register(L, "distance", l_distance); /* set the global 'distance' */
    (void)luaL_dostring(L, "print(distance(0, 0, 3, 4))");
    if (luaL_dostring(L, "print(distance(0, 0, 'three', 4))") != LUA_OK) {
        printf("caught: %s\n", lua_tostring(L, -1));
        lua_pop(L, 1);
    }
    lua_close(L);
    return 0;
}
```

Output:

```text
5.0
caught: [string "print(distance(0, 0, 'three', 4))"]:1: bad argument #3 to 'distance' (number expected, got string)
```

The error message, including the argument number and the function name, is generated by `luaL_checknumber`. Scripts get the same quality of errors from your C functions as from the standard library.

## 14.4 Writing a C module

A C module is a shared library with an entry point named `luaopen_<name>`. When Lua code calls `require("counter")` and the searcher finds `counter.so` (or `counter.dll`) along `package.cpath`, it calls `luaopen_counter`, which returns the module table. This module also defines a *userdata* type: a block of memory managed by Lua, with a metatable giving it methods:

```c
/* counter.c: a C module with a userdata type, loaded with require("counter") */
#include <lua.h>
#include <lauxlib.h>

typedef struct { lua_Integer value, step; } Counter;
#define COUNTER_MT "Skirmish.Counter"

static Counter *check_counter(lua_State *L) {
    return (Counter *)luaL_checkudata(L, 1, COUNTER_MT);
}

static int counter_new(lua_State *L) {                /* counter.new(step) */
    lua_Integer step = luaL_optinteger(L, 1, 1);
    Counter *c = (Counter *)lua_newuserdatauv(L, sizeof(Counter), 0);
    c->value = 0;
    c->step = step;
    luaL_setmetatable(L, COUNTER_MT);
    return 1;
}

static int counter_tick(lua_State *L) {               /* c:tick() */
    Counter *c = check_counter(L);
    c->value += c->step;
    lua_pushinteger(L, c->value);
    return 1;
}

static int counter_tostring(lua_State *L) {
    Counter *c = check_counter(L);
    lua_pushfstring(L, "Counter(%d, step %d)", (int)c->value, (int)c->step);
    return 1;
}

static const luaL_Reg methods[] = {
    { "tick", counter_tick },
    { "__tostring", counter_tostring },
    { NULL, NULL }
};

static const luaL_Reg functions[] = {
    { "new", counter_new },
    { NULL, NULL }
};

int luaopen_counter(lua_State *L) {
    luaL_newmetatable(L, COUNTER_MT);        /* the type's metatable */
    luaL_setfuncs(L, methods, 0);
    lua_pushvalue(L, -1);
    lua_setfield(L, -2, "__index");          /* methods found through __index */
    lua_pop(L, 1);
    luaL_newlib(L, functions);               /* the module table */
    return 1;
}
```

Build it as a shared library and use it from Lua:

```text
gcc -O2 -shared -fPIC -I/usr/include/lua5.4 counter.c -o counter.so
```

```lua
-- not run by the Lua checker: needs counter.so; it was run with lua5.4
package.cpath = "./?.so;" .. package.cpath
local counter = require("counter")
local c = counter.new(5)
c:tick(); c:tick()
print(c:tick(), tostring(c))
print(pcall(c.tick, {}))      -- a wrong self is rejected by luaL_checkudata
```

Output:

```text
15	Counter(15, step 5)
false	bad argument #1 to '?' (Skirmish.Counter expected, got table)
```

Key points:

- `lua_newuserdatauv` allocates memory that Lua's garbage collector owns. Never keep a C pointer to it after the userdata becomes unreachable.
- `luaL_newmetatable` creates a metatable registered under a unique name; `luaL_checkudata` checks that an argument really is a userdata with that metatable. This type check is what stops a script from passing a table where a `Counter` is expected and crashing your program.
- Giving the metatable an `__index` that points to itself makes the C functions available as methods, exactly like a Lua class (Chapter 8).
- Add a `__gc` metamethod if the userdata owns external resources (a file, a texture), and a `__close` metamethod so scripts can release it deterministically.

## 14.5 The registry and references

C code often needs to hold on to Lua values between calls, for example a callback a script registered, or the table returned by a rules script. C variables cannot hold Lua values directly, because the garbage collector would not know about them. Instead, store them in the **registry**, a table only C code can reach, at pseudo-index `LUA_REGISTRYINDEX`:

- `int ref = luaL_ref(L, LUA_REGISTRYINDEX)` pops the top value, stores it and returns an integer key.
- `lua_rawgeti(L, LUA_REGISTRYINDEX, ref)` pushes the value back.
- `luaL_unref(L, LUA_REGISTRYINDEX, ref)` releases it.

Upvalues of C closures (`lua_pushcclosure`) are the other way for C functions to keep private Lua state.

## 14.6 Errors, coroutines and threads

- Inside a C function called from Lua, raise errors with `luaL_error(L, fmt, ...)` or `lua_error(L)`. They unwind through C with `longjmp` (or a C++ exception if Lua is compiled as C++), so do not leave resources unreleased on the C stack: allocate through userdata, or use `lua_toclose` to mark a stack slot to be closed on error.
- A C function cannot simply call `lua_yield` from inside a nested `lua_call`. To allow scripts to yield through your C code, use `lua_callk` / `lua_pcallk` / `lua_yieldk` with a continuation function.
- A `lua_State` is not thread-safe. Use one state per OS thread, or protect a shared state with a lock. Separate states share nothing, which is ideal for running independent scripts in parallel.
- For untrusted scripts, set an instruction limit with `lua_sethook` and a memory limit with a custom allocator passed to `lua_newstate` (Chapter 16).

## 14.7 Binding generators and C++

Writing bindings by hand is educational but slow for large APIs. In C++, **sol2** (sol3) is the most widely used binding library: it binds classes, functions and containers with a few lines of template code. **LuaBridge3** is a lighter alternative. In LuaJIT, the **FFI** removes the need for most bindings: you declare C functions and structs in a string and call them directly. Whatever tool you use, the concepts of this chapter (stack, userdata, metatables, registry, protected calls) are what it generates for you.

## 14.8 Project: a C core for Skirmish

Many engines split work this way: the C or C++ core owns the data and the main loop, while gameplay rules live in Lua so designers can change them without recompiling. This host keeps the units in C structs, converts them to Lua tables, and asks a rules script to resolve each attack. The script also gets a small `host` table to talk back to the engine.

```lua
-- not run on its own: rules.lua is loaded by the C host below
-- rules.lua: game rules that designers can change without recompiling
local rules = {}

function rules.resolve_attack(attacker, defender)
  local dmg = math.max(1, attacker.atk - defender.armour)
  if attacker.class == "rogue" and defender.hp < 10 then dmg = dmg * 2 end
  return { damage = dmg, text = attacker.name .. " hits " .. defender.name }
end

host.log("rules loaded, version " .. host.version)
return rules
```

```c
/* skirmish_host.c: a C game core that delegates combat rules to Lua */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

typedef struct { const char *name, *class; int hp, atk, armour; } Unit;

static int host_log(lua_State *L) {                 /* host.log(msg) */
    printf("[lua] %s\n", luaL_checkstring(L, 1));
    return 0;
}

static void push_unit(lua_State *L, const Unit *u) { /* C struct -> Lua table */
    lua_createtable(L, 0, 5);
    lua_pushstring(L, u->name);  lua_setfield(L, -2, "name");
    lua_pushstring(L, u->class); lua_setfield(L, -2, "class");
    lua_pushinteger(L, u->hp);   lua_setfield(L, -2, "hp");
    lua_pushinteger(L, u->atk);  lua_setfield(L, -2, "atk");
    lua_pushinteger(L, u->armour); lua_setfield(L, -2, "armour");
}

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);

    /* expose a 'host' table to scripts */
    lua_createtable(L, 0, 2);
    lua_pushcfunction(L, host_log);  lua_setfield(L, -2, "log");
    lua_pushstring(L, "1.0");        lua_setfield(L, -2, "version");
    lua_setglobal(L, "host");

    /* load rules.lua and keep the returned table in the registry */
    if (luaL_dofile(L, "rules.lua") != LUA_OK) {
        fprintf(stderr, "rules failed: %s\n", lua_tostring(L, -1));
        return 1;
    }
    int rules_ref = luaL_ref(L, LUA_REGISTRYINDEX);  /* pops the table */

    Unit units[] = { { "Pip", "fighter", 20, 6, 1 }, { "Nix", "rogue", 8, 5, 0 },
                     { "Grub", "goblin", 9, 4, 2 } };
    int pairs[][2] = { { 0, 2 }, { 1, 2 }, { 2, 0 } };

    for (int i = 0; i < 3; i++) {
        Unit *a = &units[pairs[i][0]], *d = &units[pairs[i][1]];
        lua_rawgeti(L, LUA_REGISTRYINDEX, rules_ref);  /* push rules */
        lua_getfield(L, -1, "resolve_attack");         /* push rules.resolve_attack */
        push_unit(L, a);
        push_unit(L, d);
        if (lua_pcall(L, 2, 1, 0) != LUA_OK) {
            fprintf(stderr, "rule error: %s\n", lua_tostring(L, -1));
            lua_pop(L, 2);
            continue;
        }
        lua_getfield(L, -1, "damage");
        lua_getfield(L, -2, "text");
        int dmg = (int)lua_tointeger(L, -2);
        d->hp -= dmg;
        printf("%s for %d, %s has %d hp\n", lua_tostring(L, -1), dmg, d->name, d->hp);
        lua_pop(L, 4);                                 /* damage, text, result, rules */
    }
    luaL_unref(L, LUA_REGISTRYINDEX, rules_ref);
    printf("stack size at end: %d\n", lua_gettop(L));
    lua_close(L);
    return 0;
}
```

Output:

```text
[lua] rules loaded, version 1.0
Pip hits Grub for 4, Grub has 5 hp
Nix hits Grub for 6, Grub has -1 hp
Grub hits Pip for 3, Pip has 17 hp
stack size at end: 0
```

The rogue's double damage against a weakened target came from the Lua rule, not the C code. A designer can change `rules.lua` and rerun the game with no compiler involved. (The core does not yet stop a unit at 0 hp from attacking; that is Exercise 5.)

## 14.9 Summary

- C and Lua exchange values through a virtual stack; keep it balanced.
- Embed with `luaL_newstate`, `luaL_openlibs` and `lua_pcall`; extend with `int f(lua_State *L)` functions.
- C modules export `luaopen_<name>`; userdata with a named metatable gives safe, typed C objects.
- Hold Lua values from C through the registry with `luaL_ref`.
- Use protected calls, continuations for yielding, one state per thread, and hooks and allocators to limit untrusted code.

## Exercises

1. Extend `host.c` so it reads a file name from the command line, runs it, and prints a traceback using `luaL_traceback` when the script fails.
2. Add a `reset` method and a `__eq` metamethod to the `Counter` userdata.
3. Write a C function `sum(t)` that takes a Lua array and returns the sum of its numbers, raising an error for non-numbers.
4. Make the Skirmish host call an optional Lua function `on_death(unit)` stored in the registry when a unit's hp reaches 0.
5. Fix the Skirmish host so units at 0 hp or less no longer attack, and let `rules.lua` decide the turn order by returning a list of unit names.
