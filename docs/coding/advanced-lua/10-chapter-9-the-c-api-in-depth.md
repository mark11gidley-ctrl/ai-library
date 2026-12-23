# Chapter 9: The C API in Depth


The Handbook's Chapter 14 covered the C API's everyday use: the virtual stack, pushing and reading values, writing a C module and a userdata type. This chapter covers what goes wrong in real bindings and how to prevent it: errors that unwind through C and leak resources, strings whose memory disappears, userdata that scripts can misuse, C code that must hold Lua values between calls, and C functions that need to cooperate with coroutines. It ends with the changes to the C API in Lua 5.5.

All C listings were compiled with GCC 13.3 against the Lua 5.4.6 headers (`-I/usr/include/lua5.4 -llua5.4`) and run. Section 9.8 shows the 5.5 form of every call that differs.

## 9.1 The rules of the stack

Every C function called from Lua gets its own stack frame. Its arguments are at indices 1 to `lua_gettop(L)`; negative indices count from the top; and three kinds of **pseudo-indices** name places that are not on the stack:

- `LUA_REGISTRYINDEX`: the registry, a table only C code can reach.
- `lua_upvalueindex(n)`: the *n*th upvalue of the running C closure.
- (Lua 5.1 also had `LUA_GLOBALSINDEX` and `LUA_ENVIRONINDEX`; both are gone. Get globals with `lua_getglobal` or from the registry's `LUA_RIDX_GLOBALS` entry.)

A C function is guaranteed only `LUA_MINSTACK` (20) free slots. If it pushes more, for example while building a large result or recursing over a nested table, it must call `luaL_checkstack(L, n, msg)` first. Overflowing the stack without checking does not raise a clean error; it corrupts memory.

The discipline that keeps C bindings correct is simple to state: **at every point, know exactly what is on the stack**, and write it in a comment when it is not obvious. Most binding bugs are a value left behind or an index that was right before an earlier push moved everything.

## 9.2 Errors unwind through C

When Lua raises an error, the interpreter does not return through your C function; it jumps out of it, with `longjmp` (or a C++ exception, if Lua was compiled as C++), straight to the nearest `lua_pcall`. Any C code between the error and the `pcall` simply stops. Every `luaL_check*` function, every `lua_error`, every allocation that fails and every metamethod that raises can trigger this.

The consequence: **a C function must not hold a resource that only C knows about at any moment when an error can occur.** This program shows the failure and the fix:

```c
/* leak.c: what happens to C resources when a Lua error unwinds through C? */
#include <stdio.h>
#include <stdlib.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

static int live = 0;                         /* buffers currently allocated */
static void *xalloc(size_t n) { live++; return malloc(n); }
static void xfree(void *p) { live--; free(p); }

/* BAD: allocates, then calls a function that can raise an error. */
static int sum_bad(lua_State *L) {
  lua_Integer n = luaL_checkinteger(L, 1);
  double *tmp = xalloc((size_t)n * sizeof(double));
  double total = 0;
  for (lua_Integer i = 1; i <= n; i++) {
    tmp[i - 1] = luaL_checknumber(L, (int)i + 1);   /* may longjmp out: tmp leaks */
    total += tmp[i - 1];
  }
  xfree(tmp);
  lua_pushnumber(L, total);
  return 1;
}

/* GOOD: the buffer is owned by a userdata whose __gc frees it. */
typedef struct { double *data; } box;
static int box_gc(lua_State *L) {
  box *b = luaL_checkudata(L, 1, "demo.box");
  if (b->data) { xfree(b->data); b->data = NULL; }
  return 0;
}
static int sum_good(lua_State *L) {
  lua_Integer n = luaL_checkinteger(L, 1);
  box *b = lua_newuserdatauv(L, sizeof(box), 0);    /* on the stack, so reachable */
  b->data = NULL;
  luaL_setmetatable(L, "demo.box");
  b->data = xalloc((size_t)n * sizeof(double));
  double total = 0;
  for (lua_Integer i = 1; i <= n; i++) {
    b->data[i - 1] = luaL_checknumber(L, (int)i + 1);  /* an error now leaks nothing */
    total += b->data[i - 1];
  }
  lua_pushnumber(L, total);
  return 1;
}

static void run(lua_State *L, const char *code) {
  if (luaL_dostring(L, code) != LUA_OK) {
    fprintf(stderr, "error: %s\n", lua_tostring(L, -1));
    lua_pop(L, 1);
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  luaL_newmetatable(L, "demo.box");
  lua_pushcfunction(L, box_gc); lua_setfield(L, -2, "__gc");
  lua_pop(L, 1);
  lua_register(L, "sum_bad", sum_bad);
  lua_register(L, "sum_good", sum_good);
  run(L,
    "for i = 1, 1000 do pcall(sum_bad, 3, 1, 2, 'oops') end\n"
    "print('after 1000 failed sum_bad calls')");
  printf("  live buffers: %d\n", live);
  live = 0;
  run(L,
    "for i = 1, 1000 do pcall(sum_good, 3, 1, 2, 'oops') end\n"
    "collectgarbage()\n"
    "print('after 1000 failed sum_good calls and a collection')");
  printf("  live buffers: %d\n", live);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o leak leak.c -I/usr/include/lua5.4 -llua5.4 && ./leak
after 1000 failed sum_bad calls
  live buffers: 1000
after 1000 failed sum_good calls and a collection
  live buffers: 0
```

`sum_bad` allocates a buffer with `malloc` and then calls `luaL_checknumber`, which raises an error on the string argument. The `longjmp` skips the `free`, and a thousand calls leak a thousand buffers. `sum_good` makes the buffer the property of a userdata **before** anything can fail. The userdata is on the Lua stack, so the collector can reach it, and its `__gc` frees the C memory whenever the userdata is collected, whether the function returned normally or not.

The patterns, in order of preference:

1. **Let Lua own it.** Allocate with `lua_newuserdatauv`, or build strings with a `luaL_Buffer`, so the memory is collected like any Lua object.
2. **Validate first, allocate second.** Check every argument before acquiring anything, so the risky part comes before the resource exists.
3. **Wrap it in a userdata with `__gc` (and `__close`)** when the resource is not memory: a file descriptor, a lock, a GPU handle.
4. **Run the risky part in a protected call** (`lua_pcall` on a helper C function) and release the resource yourself before re-raising the error with `lua_error`.

A related rule for hosts: **never call API functions that can raise errors outside a protected call.** In the host's `main`, an error with no `pcall` to catch it calls the **panic function** (`lua_atpanic`), whose default prints a message and calls `abort()`. Run all Lua code, and all setup that could fail, under `lua_pcall`.

## 9.3 Strings and lifetimes

`lua_tostring(L, i)` returns a `const char *` that points **into the Lua string object**. It stays valid only while that string is reachable from Lua. If you pop the string from the stack and nothing else refers to it, the collector may free it, and the pointer dangles. The safe patterns:

- Use the pointer only while the value stays on the stack (for the rest of the C function, if you do not pop it).
- Copy it (`strdup`, or into your own buffer) if C needs it later.
- Store the string in the registry or a user value if C needs the Lua string itself later.

A related trap: `lua_tostring` **converts numbers to strings in place**. Called on a number during a `lua_next` traversal, it changes the key on the stack and confuses `lua_next`. Use `lua_type` to check, and convert a copy (`lua_pushvalue` first) if you must.

For building strings in C, use `luaL_Buffer`: it grows on the Lua stack, so an error mid-construction leaks nothing. Remember that the buffer occupies stack slots between `luaL_buffinit` and `luaL_pushresult`, so do not use stack-relative negative indices across buffer operations.

## 9.4 Userdata done properly

A userdata type is an API that scripts will misuse, by accident or deliberately. This one, an `Entity` for the Lantern runtime, shows the complete set of protections and conveniences:

```c
/* entity.c: a userdata type done properly: checked access, methods,
   a user value for script-defined fields, __name, __tostring, __close, __gc. */
#include <stdio.h>
#include <string.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define ENTITY "lantern.Entity"
typedef struct { int id; double x, y; int alive; } Entity;

static int next_id = 1;

static Entity *check(lua_State *L, int i) { return luaL_checkudata(L, i, ENTITY); }

static int entity_new(lua_State *L) {
  double x = luaL_optnumber(L, 1, 0), y = luaL_optnumber(L, 2, 0);
  Entity *e = lua_newuserdatauv(L, sizeof(Entity), 1);   /* 1 user value slot */
  e->id = next_id++; e->x = x; e->y = y; e->alive = 1;
  luaL_setmetatable(L, ENTITY);
  lua_newtable(L);                       /* the script-side field table */
  lua_setiuservalue(L, -2, 1);
  return 1;
}

static int entity_move(lua_State *L) {
  Entity *e = check(L, 1);
  luaL_argcheck(L, e->alive, 1, "entity was destroyed");
  e->x += luaL_checknumber(L, 2);
  e->y += luaL_checknumber(L, 3);
  lua_settop(L, 1);                      /* return self, for chaining */
  return 1;
}

static int entity_destroy(lua_State *L) {
  Entity *e = check(L, 1);
  if (e->alive) { e->alive = 0; printf("  [C] entity %d released\n", e->id); }
  return 0;
}

static const luaL_Reg methods[] = {
  { "move", entity_move }, { "destroy", entity_destroy }, { NULL, NULL }
};

/* __index: built-in fields, then methods, then the per-entity user value table. */
static int entity_index(lua_State *L) {
  Entity *e = check(L, 1);
  const char *k = lua_tostring(L, 2);
  if (k) {
    if (k[0] == 'x' && !k[1]) { lua_pushnumber(L, e->x); return 1; }
    if (k[0] == 'y' && !k[1]) { lua_pushnumber(L, e->y); return 1; }
    if (!strcmp(k, "id"))     { lua_pushinteger(L, e->id); return 1; }
    lua_pushvalue(L, 2);
    if (lua_gettable(L, lua_upvalueindex(1)) != LUA_TNIL) return 1;   /* a method */
    lua_pop(L, 1);
  }
  lua_getiuservalue(L, 1, 1);            /* script fields */
  lua_pushvalue(L, 2);
  lua_gettable(L, -2);
  return 1;
}

static int entity_newindex(lua_State *L) {
  Entity *e = check(L, 1);
  const char *k = lua_tostring(L, 2);
  if (k && k[0] == 'x' && !k[1]) { e->x = luaL_checknumber(L, 3); return 0; }
  if (k && k[0] == 'y' && !k[1]) { e->y = luaL_checknumber(L, 3); return 0; }
  if (k && !strcmp(k, "id")) return luaL_error(L, "id is read-only");
  lua_getiuservalue(L, 1, 1);
  lua_insert(L, 2);                      /* stack: e, fields, k, v */
  lua_settable(L, 2);
  return 0;
}

static int entity_tostring(lua_State *L) {
  Entity *e = check(L, 1);
  lua_pushfstring(L, "Entity#%d(%f, %f)%s", e->id, e->x, e->y, e->alive ? "" : " [destroyed]");
  return 1;
}

int luaopen_entity(lua_State *L) {
  luaL_newmetatable(L, ENTITY);          /* also sets __name = ENTITY */
  luaL_newlib(L, methods);
  lua_pushcclosure(L, entity_index, 1);  /* method table as upvalue 1 */
  lua_setfield(L, -2, "__index");
  lua_pushcfunction(L, entity_newindex); lua_setfield(L, -2, "__newindex");
  lua_pushcfunction(L, entity_tostring); lua_setfield(L, -2, "__tostring");
  lua_pushcfunction(L, entity_destroy);  lua_setfield(L, -2, "__close");
  lua_pushcfunction(L, entity_destroy);  lua_setfield(L, -2, "__gc");
  lua_pop(L, 1);
  lua_pushcfunction(L, entity_new);
  return 1;                              /* require("entity") returns the constructor */
}
```

```c
/* host.c: a minimal host that preloads the entity module and runs a script
   with a traceback message handler. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

int luaopen_entity(lua_State *L);

static int traceback(lua_State *L) {     /* message handler: add a stack trace */
  const char *msg = lua_tostring(L, 1);
  luaL_traceback(L, L, msg ? msg : "(error object is not a string)", 1);
  return 1;
}

int main(int argc, char **argv) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  luaL_requiref(L, "entity", luaopen_entity, 0);   /* package.loaded.entity */
  lua_pop(L, 1);
  lua_pushcfunction(L, traceback);
  int handler = lua_gettop(L);
  if (luaL_loadfile(L, argc > 1 ? argv[1] : "script.lua") != LUA_OK ||
      lua_pcall(L, 0, 0, handler) != LUA_OK) {
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return 1;
  }
  lua_close(L);
  return 0;
}
```

```lua
local Entity = require("entity")
local e = Entity(10, 20)
print(e, e.id, e.x)
e:move(1, 2):move(1, 2)                  -- methods chain
e.hp = 100                               -- a script-defined field, stored in the user value
e.x = 0
print(e, "hp =", e.hp)
print(pcall(function() e.id = 5 end))
print(pcall(e.move, {}, 1, 1))           -- wrong type is caught by luaL_checkudata
do
  local tmp <close> = Entity()           -- released deterministically at block exit
  print("inside block:", tmp)
end
print("after block")
e:destroy()
print(e, pcall(e.move, e, 1, 1))
```

```text
$ gcc -O2 -Wall -o host host.c entity.c -I/usr/include/lua5.4 -llua5.4 && ./host entity_demo.lua
Entity#1(10.0, 20.0)	1	10.0
Entity#1(0.0, 24.0)	hp =	100
false	entity_demo.lua:8: id is read-only
false	bad argument #1 to '?' (lantern.Entity expected, got table)
inside block:	Entity#2(0.0, 0.0)
  [C] entity 2 released
after block
  [C] entity 1 released
Entity#1(0.0, 24.0) [destroyed]	false	bad argument #1 to '?' (entity was destroyed)
```

What each part does:

- **`luaL_newmetatable(L, ENTITY)` and `luaL_checkudata`.** The metatable is registered under a unique name, and every method checks its argument against it. Passing a table, or a userdata of another type, produces a clean error (`lantern.Entity expected, got table`) instead of a crash from reinterpreting someone else's memory. `luaL_newmetatable` also sets `__name`, which error messages and `tostring` use.
- **A user value** (`lua_newuserdatauv(L, size, 1)` plus `lua_setiuservalue`) holds a Lua table attached to each entity. The `__index` and `__newindex` metamethods serve the C fields (`x`, `y`, `id`) from the struct and send every other key to that table, so scripts can add their own fields (`e.hp = 100`) without C knowing about them. Lua 5.4 and later allow any number of user values per userdata.
- **Methods through an upvalue.** `__index` is a C closure with the method table as its upvalue, so looking up `move` needs no global and no registry access.
- **A liveness flag.** `destroy` releases the entity but cannot make the userdata disappear: scripts may still hold references. Every method checks `alive` and raises a clear error, rather than touching released state.
- **`__close` and `__gc` both call `destroy`**, which is idempotent. A script can release an entity deterministically with `local e <close> = Entity()`, and the collector releases any it forgets.
- **Read-only fields** are enforced in `__newindex`.

## 9.5 Holding Lua values in C

C code often needs to keep a Lua value between calls: a callback to call later, a configuration table, an object the C side owns. A pointer from `lua_topointer` is not a reference and does not keep the value alive. The tools that do:

| Tool | Use for |
| --- | --- |
| `luaL_ref(L, LUA_REGISTRYINDEX)` / `luaL_unref` | values C holds for an open-ended time, identified by an integer |
| registry fields with a unique key (a string with your module's prefix, or a light userdata of a static variable's address) | per-state singletons, such as a module's metatable or configuration |
| upvalues of C closures (`lua_pushcclosure(L, f, n)`) | state shared by a group of functions, with no global lookup |
| user values of a userdata | Lua values that belong to one C object |

This timer service combines three of them. The service state lives in a userdata stored as an upvalue of the `after` function (so there are no C globals, and several Lua states can each have their own service), and each pending callback is held by a registry reference until it fires:

```c
/* refs.c: C code that holds on to Lua values between calls, safely.
   A timer service: Lua registers callbacks; C fires them later. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

#define MAX_TIMERS 16
typedef struct { int ref; double due; } Timer;
typedef struct { Timer timers[MAX_TIMERS]; int count; double now; } Service;

/* The service lives in a userdata stored as an upvalue of every function,
   so there are no C globals and several Lua states can coexist. */
static Service *service(lua_State *L) { return lua_touserdata(L, lua_upvalueindex(1)); }

static int after(lua_State *L) {                 /* after(seconds, f) */
  Service *s = service(L);
  double delay = luaL_checknumber(L, 1);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  luaL_argcheck(L, s->count < MAX_TIMERS, 1, "too many timers");
  lua_settop(L, 2);
  int ref = luaL_ref(L, LUA_REGISTRYINDEX);      /* pops f, keeps it alive */
  s->timers[s->count++] = (Timer){ ref, s->now + delay };
  return 0;
}

static void advance(lua_State *L, Service *s, double dt) {
  s->now += dt;
  for (int i = 0; i < s->count; ) {
    if (s->timers[i].due <= s->now) {
      int ref = s->timers[i].ref;
      s->timers[i] = s->timers[--s->count];     /* remove before calling */
      lua_rawgeti(L, LUA_REGISTRYINDEX, ref);
      luaL_unref(L, LUA_REGISTRYINDEX, ref);     /* release our hold on f */
      lua_pushnumber(L, s->now);
      if (lua_pcall(L, 1, 0, 0) != LUA_OK) {     /* a bad callback must not kill the host */
        fprintf(stderr, "timer error: %s\n", lua_tostring(L, -1));
        lua_pop(L, 1);
      }
    } else i++;
  }
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  Service *s = lua_newuserdatauv(L, sizeof(Service), 0);
  s->count = 0; s->now = 0;
  lua_pushvalue(L, -1);
  lua_pushcclosure(L, after, 1);                 /* 'after' with the service as upvalue */
  lua_setglobal(L, "after");
  lua_setfield(L, LUA_REGISTRYINDEX, "timer.service");  /* keep the service alive */
  if (luaL_dostring(L,
      "after(0.5, function(t) print('half a second', t) end)\n"
      "after(0.2, function(t) print('fifth', t); after(0.2, function(t2) print('chained', t2) end) end)\n"
      "after(0.3, function() error('this callback is broken') end)") != LUA_OK)
    fprintf(stderr, "%s\n", lua_tostring(L, -1));
  for (int frame = 0; frame < 8; frame++) advance(L, s, 0.1);
  printf("timers left: %d\n", s->count);
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o refs refs.c -I/usr/include/lua5.4 -llua5.4 && ./refs 2>&1
fifth	0.2
timer error: [string "after(0.5, function(t) print('half a second',..."]:3: this callback is broken
chained	0.4
half a second	0.5
timers left: 0
```

Three details matter in `advance`. It removes the timer from its array *before* calling the callback, because the callback may register new timers (as the second one does) and change the array. It releases the registry reference before the call, since the function is safely on the stack. And it calls each callback with `lua_pcall`, so a broken script (the third timer) produces an error message instead of unwinding through the host's frame loop.

## 9.6 Calling Lua from C, with a traceback

`lua_pcall(L, nargs, nresults, msgh)` takes a **message handler**: the stack index of a function that is called with the error object *before* the stack unwinds, while the frames of the failing code still exist. That is the only moment a traceback can be produced. The host in Section 9.4 installs one built on `luaL_traceback`; every host should, because an error message without a stack trace is a poor thing to debug from a player's log file.

Three rules for calling Lua from C:

1. Push the function and its arguments, call, and pop the results; leave the stack as you found it.
2. Use `lua_pcall` with a handler for anything that runs user code. Use `lua_call` only where an error should propagate to your own caller, which must itself be protected.
3. Treat a non-`LUA_OK` status as normal operation. Scripts fail; the host must report the failure and carry on.

## 9.7 C functions and coroutines

A Lua coroutine can yield from any depth of Lua calls, because Lua frames live on the coroutine's own Lua stack. A C frame lives on the C stack, which the coroutine does not own, so it cannot be suspended. If a C function calls Lua code with `lua_call` and that code yields, Lua raises "attempt to yield across a C-call boundary".

Lua 5.2 and later solve this with **continuations**. A C function calls Lua with `lua_callk` or `lua_pcallk`, passing a continuation function. If the callee yields, Lua abandons the C frame; when the coroutine is resumed and the callee returns, Lua calls the continuation instead of returning into the abandoned frame. For this to work, all of the C function's state must live on the Lua stack, not in C locals:

```c
/* yield.c: a C function that calls Lua callbacks which may yield. */
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

/* each_plain(t, f): calls f(t[i]) for i = 1..#t with lua_call.
   If f yields, Lua cannot save this C frame: an error results. */
static int each_plain(lua_State *L) {
  luaL_checktype(L, 1, LUA_TTABLE);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  lua_Integer n = luaL_len(L, 1);
  for (lua_Integer i = 1; i <= n; i++) {
    lua_pushvalue(L, 2);
    lua_geti(L, 1, i);
    lua_call(L, 1, 0);
  }
  return 0;
}

/* each_k: the same loop written so it can be suspended. All loop state lives
   on the Lua stack (index 3 holds i), and the continuation resumes the loop. */
static int each_k_continue(lua_State *L, int status, lua_KContext ctx);

static int each_k_loop(lua_State *L) {
  lua_Integer n = luaL_len(L, 1);
  for (lua_Integer i = lua_tointeger(L, 3); i <= n; i = lua_tointeger(L, 3)) {
    lua_pushinteger(L, i + 1);
    lua_replace(L, 3);                   /* save the next index before calling */
    lua_pushvalue(L, 2);
    lua_geti(L, 1, i);
    lua_callk(L, 1, 0, 0, each_k_continue);   /* if f yields, we resume below */
  }
  return 0;
}

static int each_k_continue(lua_State *L, int status, lua_KContext ctx) {
  (void)status; (void)ctx;
  return each_k_loop(L);                 /* pick the loop up where it left off */
}

static int each_k(lua_State *L) {
  luaL_checktype(L, 1, LUA_TTABLE);
  luaL_checktype(L, 2, LUA_TFUNCTION);
  lua_settop(L, 2);
  lua_pushinteger(L, 1);                 /* index 3: next element */
  return each_k_loop(L);
}

int main(void) {
  lua_State *L = luaL_newstate();
  luaL_openlibs(L);
  lua_register(L, "each_plain", each_plain);
  lua_register(L, "each_k", each_k);
  const char *script =
    "for _, each in ipairs{ {'each_plain', each_plain}, {'each_k', each_k} } do\n"
    "  local co = coroutine.wrap(function()\n"
    "    each[2]({'a', 'b', 'c'}, function(v) coroutine.yield(v) end)\n"
    "    return 'done'\n"
    "  end)\n"
    "  local ok, r1 = pcall(co)\n"
    "  if not ok then print(each[1], 'failed:', r1)\n"
    "  else print(each[1], r1, co(), co(), co()) end\n"
    "end\n";
  if (luaL_dostring(L, script) != LUA_OK) fprintf(stderr, "%s\n", lua_tostring(L, -1));
  lua_close(L);
  return 0;
}
```

```text
$ gcc -O2 -Wall -o yield yield.c -I/usr/include/lua5.4 -llua5.4 && ./yield
each_plain	failed:	attempt to yield across a C-call boundary
each_k	a	b	c	done
```

`each_k` keeps its loop index in stack slot 3 and saves the next index *before* each call, so the continuation can carry on from the right place. The same technique lets C functions yield themselves (`lua_yieldk`), which is how a host can offer blocking-looking operations such as `wait(seconds)` or `http.get(url)` to scripts running in coroutines. Chapter 14 builds a scheduler on it.

If your C function only calls Lua callbacks that should never yield (comparison functions, for example), `lua_call` is fine, and the "attempt to yield" error is the correct response to a callback that tries.

## 9.8 Changes in the Lua 5.5 C API

Most of the API is unchanged between 5.4 and 5.5. The differences you are likely to meet, from the 5.5.1 headers:

| Area | Lua 5.4 | Lua 5.5 |
| --- | --- | --- |
| Creating a state with your own allocator | `lua_newstate(f, ud)` | `lua_newstate(f, ud, seed)`: a third argument seeds string hashing; use `luaL_makeseed(L)` for a random seed |
| Opening libraries | `luaL_openlibs(L)`, or `luaL_requiref` per library | `luaL_openlibs` is now a macro for `luaL_openselectedlibs(L, ~0, 0)`; the new function takes bit masks (`LUA_GLIBK`, `LUA_TABLIBK`, `LUA_STRLIBK`, ...) of libraries to load and to preload |
| External strings | none | `lua_pushexternalstring(L, s, len, falloc, ud)` pushes a string whose bytes stay in your memory; Lua calls `falloc` to release them when the string is collected |
| Resetting a coroutine | `lua_resetthread` (5.4.0 to 5.4.5), `lua_closethread` (5.4.6) | `lua_closethread(L, from)`; `lua_resetthread` remains as a macro |
| Collector parameters | `lua_gc(L, LUA_GCINC, pause, stepmul, stepsize)` | `lua_gc(L, LUA_GCPARAM, LUA_GCPPAUSE, value)` and friends; `LUA_GCINC` and `LUA_GCGEN` take no parameters; `LUA_GCSTEP` counts bytes |
| Warnings | `luaL_newstate` starts with warnings **off** | `luaL_newstate` starts with warnings **on** (the standalone `lua` still turns them off) |

The last row is easy to miss. An embedded 5.5 state prints `Lua warning: error in __gc (...)` to standard error when a finalizer fails, where an embedded 5.4 state stayed silent. That is an improvement, but a host that captures standard error for its own purposes should install its own warning function with `lua_setwarnf`.

A host that must compile against both versions can hide the differences behind a few macros:

```c
#if LUA_VERSION_NUM >= 505
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud), luaL_makeseed(NULL))
#else
#  define lantern_newstate(f, ud)  lua_newstate((f), (ud))
#endif
```

## 9.9 Threads and states

A `lua_State` is not thread-safe. Two OS threads must never use the same state, or two states that share a main state (coroutines created with `lua_newthread`), at the same time, unless you rebuild Lua with `lua_lock` and `lua_unlock` defined, which serialises everything and is rarely worth it. The usual architectures are:

- **One state per OS thread**, communicating by copying data (strings, serialised tables) through queues the host provides.
- **One state, one thread**, with other threads posting work to it.

A coroutine created with `lua_newthread` is not an OS thread. It shares the global state (the heap, the registry, the string table) with its parent and must be run from the same OS thread.

## 9.10 Common mistakes

- **Allocating a C resource, then calling something that can raise an error.** Make Lua own it, or validate first.
- **Calling API functions outside protected mode in the host.** Errors there call the panic handler and abort.
- **Keeping `lua_tostring` pointers after popping the string.**
- **`lua_tostring` on a key during `lua_next`.** It converts numbers in place.
- **Trusting a userdata's type without `luaL_checkudata`.**
- **Storing Lua values in C globals or behind raw pointers.** Use references, upvalues or user values.
- **Calling yielding Lua code with `lua_call`.** Use `lua_callk` with a continuation, and keep state on the stack.
- **Pushing more than 20 values without `luaL_checkstack`.**

## 9.11 Summary

C functions work on a private stack window, with pseudo-indices for the registry and upvalues, and are guaranteed only 20 slots without `luaL_checkstack`. Errors unwind through C by `longjmp`, so C must never hold an unowned resource when an error can occur; userdata with `__gc` and `__close`, `luaL_Buffer` and validate-first ordering prevent leaks. String pointers live only as long as their strings. Robust userdata types check their type, carry a liveness flag, store script fields in user values and release resources idempotently. C keeps Lua values alive with registry references, upvalues and user values, never raw pointers. Continuations (`lua_callk`, `lua_yieldk`) let C cooperate with coroutines. Lua 5.5 changes `lua_newstate`, library opening, collector parameters and the default for warnings, and adds external strings.

## Exercises

1. Write a C function `read_numbers(path)` that opens a file, reads numbers into a dynamically grown array and returns them as a Lua table. Make it leak-free when the file contains a non-number (the function should raise an error) by applying the patterns of Section 9.2. Prove it with a counter as in `leak.c`.
2. Add a `__eq` metamethod to `Entity` that compares ids, and a `__lt` that orders by id. What happens if a script compares an entity with a table?
3. Extend the timer service with `cancel(handle)`: `after` returns a handle (a light userdata or an integer), and `cancel` releases the reference. Make sure cancelling an already fired timer is harmless.
4. Write a C function `wait(seconds)` that yields the running coroutine with `lua_yieldk`, and a host loop in C that resumes each waiting coroutine when its time comes. Test it with three scripts that print and wait different amounts.
5. Compile one of this chapter's hosts against both 5.4 and 5.5 headers (if you have 5.5 available) using version macros for the calls in Section 9.8. Install a warning function that prefixes warnings with the script's name.
