# Chapter 10: Embedding Lua in a Real Host


Chapter 9 covered the individual API calls. This chapter is about architecture: how to structure a program that embeds Lua so that scripts are productive to write, cannot take the host down, stay within memory limits, and can be changed while the program runs. The result is the core of the Lantern runtime, about 150 lines of C and 100 of Lua, run end to end with a misbehaving set of scripts.

## 10.1 Decisions to make first

Every embedding answers the same questions, explicitly or by accident. Answer them explicitly.

1. **Who owns the main loop?** In almost every game and application, the host does: it calls into Lua at defined points (each frame, each event, each request). Letting Lua own the loop makes the host a library of Lua and is right only for tools that are mostly script.
2. **One state or many?** One state is simplest and lets scripts share data cheaply. Several states isolate scripts from each other completely (separate heaps, separate globals, separate collectors) and allow parallelism across OS threads, at the cost of copying data between them. Lantern uses one state, with per-script environments for isolation of globals, and Chapter 11 discusses when to split.
3. **How thick is each side?** A common and effective split is **thin C, thick Lua**: C owns the process, the frame loop, memory, files and anything performance-critical; a Lua "boot" module owns script loading, entities and error policy, because that logic changes often and is easier to write in Lua. Lantern follows it.
4. **What happens when a script fails?** Decide the policy before the first bug: log and continue, retry, disable the script, or stop the program. A script error must never be an unhandled condition in the host.
5. **What is the API surface?** A small, deliberate set of functions and types that scripts may use, designed for the host's needs, not a mirror of the host's internals.

## 10.2 The C half

Here is Lantern's host. It creates a state with a custom allocator that enforces a memory budget, installs a panic handler and a warning function, loads the boot module, spawns three entities from three scripts, and runs six frames. Between frames it checks script files' modification times and asks the boot module to reload any that changed. To exercise everything, it also plays the part of a level designer: it writes the scripts at start-up (one has a bug, one leaks memory) and edits one of them while the game runs:

```c
/* host.c: the C half of the Lantern host: a memory-limited state, a panic
   handler, a warning function, hot reload by file timestamp, and a frame loop. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

/* ---- memory accounting and a hard limit ---- */
typedef struct { size_t used, peak, limit; } Mem;

static void *budget_alloc(void *ud, void *ptr, size_t osize, size_t nsize) {
  Mem *m = ud;
  if (ptr == NULL) osize = 0;               /* for new blocks, osize is a type code */
  if (nsize == 0) { free(ptr); m->used -= osize; return NULL; }
  if (nsize > osize && m->used + (nsize - osize) > m->limit)
    return NULL;                            /* Lua turns this into "not enough memory" */
  void *p = realloc(ptr, nsize);
  if (p) { m->used = m->used - osize + nsize; if (m->used > m->peak) m->peak = m->used; }
  return p;
}

static int panic(lua_State *L) {            /* last resort: an error outside any pcall */
  fprintf(stderr, "PANIC: %s\n", lua_tostring(L, -1));
  return 0;                                 /* Lua will abort() after this returns */
}

static void warning(void *ud, const char *msg, int tocont) {
  (void)ud;
  fprintf(stdout, "%s%s", msg, tocont ? "" : "\n");
}

/* ---- calling into the boot module ---- */
static int traceback(lua_State *L) {
  luaL_traceback(L, L, lua_tostring(L, 1), 1);
  return 1;
}

/* Call lantern[fn](arg) in protected mode. Returns 1 on success. */
static int call_boot(lua_State *L, int boot_ref, const char *fn, const char *sarg, double narg) {
  lua_pushcfunction(L, traceback);
  int h = lua_gettop(L);
  lua_rawgeti(L, LUA_REGISTRYINDEX, boot_ref);
  lua_getfield(L, -1, fn);
  lua_remove(L, -2);                        /* stack: traceback, function */
  if (sarg) lua_pushstring(L, sarg); else lua_pushnumber(L, narg);
  int ok = lua_pcall(L, 1, 1, h) == LUA_OK;
  if (!ok) fprintf(stdout, "host: %s failed: %s\n", fn, lua_tostring(L, -1));
  lua_settop(L, h - 1);
  return ok;
}

static void write_file(const char *path, const char *text) {
  FILE *f = fopen(path, "w");
  if (f) { fputs(text, f); fclose(f); }
}

static long long stamp(const char *path) { /* modification time in nanoseconds */
  struct stat st;
  if (stat(path, &st) != 0) return 0;
  return (long long)st.st_mtim.tv_sec * 1000000000LL + st.st_mtim.tv_nsec + st.st_size;
}

int main(void) {
  Mem mem = { 0, 0, 2 * 1024 * 1024 };     /* a 2 MB budget for all scripts */
  lua_State *L = lua_newstate(budget_alloc, &mem);
  if (!L) return 1;
  lua_atpanic(L, panic);
  lua_setwarnf(L, warning, NULL);
  luaL_openlibs(L);

  /* The scripts a level designer might have written. */
  write_file("scripts/mover.lua",
    "local M = {}\n"
    "function M.init(s) s.x = 0 end\n"
    "function M.update(s, dt) s.x = s.x + 1 end\n"
    "return M\n");
  write_file("scripts/greeter.lua",
    "local M = {}\n"
    "function M.update(s, dt)\n"
    "  s.n = (s.n or 0) + 1\n"
    "  if s.n == 2 then local t = nil; return t.boom end   -- a bug on frame 2\n"
    "  say('greeter frame', s.n)\n"
    "end\n"
    "return M\n");
  write_file("scripts/hog.lua",
    "local M = {}\n"
    "function M.init(s) s.junk = {} end\n"
    "function M.update(s, dt) s.junk[#s.junk + 1] = string.rep('x', 400000) end\n"
    "return M\n");

  if (luaL_loadfilex(L, "boot.lua", "t") != LUA_OK || lua_pcall(L, 0, 1, 0) != LUA_OK) {
    fprintf(stderr, "boot failed: %s\n", lua_tostring(L, -1));
    return 1;
  }
  int boot = luaL_ref(L, LUA_REGISTRYINDEX);

  const char *names[] = { "mover", "greeter", "hog" };
  long long stamps[3];
  for (int i = 0; i < 3; i++) {
    call_boot(L, boot, "spawn", names[i], 0);
    char path[64]; snprintf(path, sizeof path, "scripts/%s.lua", names[i]);
    stamps[i] = stamp(path);
  }

  for (int frame = 1; frame <= 6; frame++) {
    /* Simulate a designer editing mover.lua while the game runs. */
    if (frame == 4) write_file("scripts/mover.lua",
      "local M = {}\nfunction M.update(s, dt) s.x = s.x + 10 end\nreturn M end\n");  /* typo */
    if (frame == 5) write_file("scripts/mover.lua",
      "local M = {}\nfunction M.update(s, dt) s.x = s.x + 10 end\nreturn M\n");      /* fixed */

    for (int i = 0; i < 3; i++) {          /* hot reload anything that changed */
      char path[64]; snprintf(path, sizeof path, "scripts/%s.lua", names[i]);
      long long s = stamp(path);
      if (s != stamps[i]) { stamps[i] = s; call_boot(L, boot, "reload", names[i], 0); }
    }
    call_boot(L, boot, "update", NULL, 1.0 / 60);

    lua_rawgeti(L, LUA_REGISTRYINDEX, boot);
    lua_getfield(L, -1, "report");
    const char *report = lua_pcall(L, 0, 1, 0) == LUA_OK ? lua_tostring(L, -1) : "?";
    printf("frame %d: %-28s heap %4zu KB (peak %4zu KB)\n",
           frame, report, mem.used / 1024, mem.peak / 1024);
    lua_settop(L, 0);
  }
  lua_close(L);
  printf("after lua_close: %zu bytes still allocated\n", mem.used);
  return 0;
}
```

Three parts of this host matter for any embedding.

**The allocator.** `lua_newstate` takes an allocation function, which Lua calls for every allocation, reallocation and free. The allocator here keeps an exact count of bytes in use and the peak, and refuses any growth beyond a 2 MB budget by returning `NULL`. Lua responds to a refused allocation with a memory error, which unwinds like any other error to the nearest protected call. One subtlety from the manual: when `ptr` is `NULL`, `osize` does not hold a size but a code for the type of object being created, so the allocator must treat it as zero. (On 5.5, `lua_newstate` also takes a seed; see Section 9.8.)

**The panic handler and warning function.** The panic handler is the last line of defence, called if an error escapes every protected call; after it returns, Lua calls `abort`. In a well-built host it never runs, because every call into Lua is protected. The warning function receives messages such as errors in finalizers (Chapter 5); routing them into the host's log means they are seen.

**Every call into Lua is protected.** `call_boot` pushes a traceback handler, looks up the boot function, and calls it with `lua_pcall`. If anything fails, the host logs it and carries on with the next frame.

## 10.3 The Lua half

The boot module owns the script lifecycle:

```lua
-- boot.lua: the Lua half of the Lantern host. C owns the process, the frame
-- loop, memory and files; this module owns scripts, entities and error policy.
local lantern = {}
local scripts = {}      -- name -> { module = table, failures = n, disabled = bool }
local entities = {}     -- list of { id = n, script = name, state = table }
local next_id = 1

local function log(fmt, ...) io.write("  [lantern] ", string.format(fmt, ...), "\n") end

-- The API every script sees. Scripts get their own environment whose
-- __index is this table, so they cannot overwrite it or each other's globals.
local api = { math = math, string = string, table = table, pairs = pairs,
              ipairs = ipairs, tostring = tostring, type = type, error = error }
function api.say(...) io.write("  [script] ", table.concat({ ... }, " "), "\n") end

local function load_module(name)
  local path = "scripts/" .. name .. ".lua"
  local env = setmetatable({}, { __index = api })
  local chunk, err = loadfile(path, "t", env)          -- text only: never bytecode
  if not chunk then return nil, err end
  local ok, mod = pcall(chunk)
  if not ok then return nil, mod end
  if type(mod) ~= "table" or type(mod.update) ~= "function" then
    return nil, path .. ": a script must return a table with an update function"
  end
  return mod
end

function lantern.spawn(name)
  local s = scripts[name]
  if not s then
    local mod, err = load_module(name)
    if not mod then log("cannot load %s: %s", name, err); return nil end
    s = { module = mod, failures = 0 }
    scripts[name] = s
  end
  local e = { id = next_id, script = name, state = {} }
  next_id = next_id + 1
  if s.module.init then s.module.init(e.state) end
  entities[#entities + 1] = e
  return e.id
end

-- Hot reload: swap the code, keep every entity's state. A broken new version
-- is rejected and the old code keeps running.
function lantern.reload(name)
  local s = scripts[name]
  if not s then return end
  local mod, err = load_module(name)
  if not mod then log("reload of %s rejected, old version kept: %s", name, err); return end
  s.module, s.failures, s.disabled = mod, 0, false
  log("reloaded %s", name)
end

local function handler(msg)                             -- runs before the stack unwinds
  return debug.traceback(tostring(msg), 2)
end

local function quarantine(name, why)
  scripts[name].disabled = true
  for i = #entities, 1, -1 do                           -- drop its entities and their state
    if entities[i].script == name then table.remove(entities, i) end
  end
  log("script %s disabled: %s", name, why)
end

function lantern.update(dt)
  local quarantined = false
  for i = 1, #entities do
    local e = entities[i]
    local s = e and scripts[e.script]
    if s and not s.disabled then
      local ok, err = xpcall(s.module.update, handler, e.state, dt)
      if not ok then
        s.failures = s.failures + 1
        local first = tostring(err):match("^[^\n]*")    -- first line of the message
        if first == "not enough memory" or s.failures >= 3 then
          quarantine(e.script, first)
          quarantined = true
        else
          log("error in %s (entity %d), failure %d of 3: %s", e.script, e.id, s.failures, first)
        end
      end
    end
  end
  if quarantined then collectgarbage() end              -- return the memory at once
end

function lantern.report()
  local parts = {}
  for _, e in ipairs(entities) do
    parts[#parts + 1] = string.format("%s#%d%s", e.script, e.id,
      e.state.x and string.format("(x=%g)", e.state.x) or "")
  end
  return table.concat(parts, " ")
end

return lantern
```

The design decisions it encodes:

- **Scripts are modules with callbacks.** Each script returns a table with an `update(state, dt)` function and optionally `init(state)`. The host never calls arbitrary global functions in scripts, so a script's interface is explicit and checkable at load time.
- **State is separate from code.** Each entity's state is a table that the boot module owns and passes to the script's functions. Scripts keep no per-entity state in upvalues or globals. This one rule is what makes hot reloading trivial (Section 10.5).
- **Each script gets its own environment** whose `__index` is the API table. A script can create globals, but they land in its own environment; it cannot overwrite `say`, break another script's globals or see the host's internals. This is not yet a security sandbox (Chapter 11 makes it one), but it prevents most accidents.
- **Scripts are loaded as text only** (mode `"t"`), never as bytecode (Section 4.8).
- **The error policy is explicit.** Each call runs under `xpcall` with a traceback handler. A script that fails three times, or runs out of memory, is **quarantined**: disabled, its entities removed, and their state released. Other scripts keep running.

## 10.4 Running it

```text
$ mkdir -p scripts && gcc -O2 -Wall -o host host.c -I/usr/include/lua5.4 -llua5.4 && ./host
  [script] greeter frame 1
frame 1: mover#1(x=1) greeter#2 hog#3 heap  425 KB (peak  816 KB)
  [lantern] error in greeter (entity 2), failure 1 of 3: scripts/greeter.lua:4: attempt to index a nil value (local 't')
frame 2: mover#1(x=2) greeter#2 hog#3 heap  817 KB (peak 1207 KB)
  [script] greeter frame 3
frame 3: mover#1(x=3) greeter#2 hog#3 heap 1207 KB (peak 1599 KB)
  [lantern] reload of mover rejected, old version kept: scripts/mover.lua:3: <eof> expected near 'end'
  [script] greeter frame 4
frame 4: mover#1(x=4) greeter#2 hog#3 heap 1599 KB (peak 1990 KB)
  [lantern] reloaded mover
  [script] greeter frame 5
  [lantern] script hog disabled: not enough memory
frame 5: mover#1(x=14) greeter#2      heap   34 KB (peak 1991 KB)
  [script] greeter frame 6
frame 6: mover#1(x=24) greeter#2      heap   34 KB (peak 1991 KB)
after lua_close: 0 bytes still allocated
```

Follow the run frame by frame:

- **Frames 1 to 3.** `mover` increments its `x`. `greeter` crashes on frame 2 (it indexes a nil local); the boot module logs the error with the script name, entity and failure count, and the greeter carries on in frame 3. `hog` appends a 400 KB string to its state every frame, and the heap grows by about 400 KB per frame.
- **Frame 4.** Before the frame, the host wrote a new `mover.lua` with a syntax error. The reload is **rejected**, the error is logged, and the old version keeps running: `x` reaches 4. A designer's typo must never break the running game.
- **Frame 5.** The fixed file arrives and is reloaded. The entity's state survives the reload, so `x` continues from 4 and the new code adds 10 per frame. In the same frame, `hog`'s next allocation would exceed the 2 MB budget; the allocator refuses, Lua raises "not enough memory", the boot module quarantines `hog`, and the collection that follows returns the heap to 34 KB.
- **After `lua_close`**, the allocator's count is exactly zero: every byte Lua allocated was returned.

## 10.5 Hot reloading

Hot reloading is the single most valuable feature an embedding can offer designers, and it is easy if you design for it from the start.

The rule is the one from Section 10.3: **code holds no state; state holds no code.** If every piece of per-entity and per-level data lives in tables the host owns, reloading is just replacing the module table, as `lantern.reload` does. If scripts keep state in upvalues or module-level locals, a reload throws that state away, and you are into the much harder territory of transplanting it: matching old upvalues to new ones by name with `debug.getupvalue` and joining them with `debug.upvaluejoin` (Section 3.5). That works for simple cases and fails subtly for others.

Three refinements for production:

1. **Validate before swapping.** Load and check the new module completely (it returned a table, `update` is a function, perhaps a `version` field) before touching the old one. Lantern rejects anything that fails.
2. **Offer a migration hook.** If a new version changes the shape of state (renames a field, say), let the module export `migrate(state, old_version)`, and call it on every entity after a successful reload.
3. **Keep references indirect.** Code that stores `local update = scripts.mover.module.update` holds the old function forever. Always look up the current module at call time, as `lantern.update` does.

On LuaJIT, call `jit.flush()` after a reload if old traces might still run the replaced code paths; they will be recompiled for the new code.

## 10.6 Memory budgets

A counting allocator is cheap: one addition per allocation. It gives you three things you cannot get otherwise:

- **Exact accounting**, independent of `collectgarbage("count")`, which a script can call but cannot fake.
- **A hard limit.** A runaway or malicious script hits a memory error instead of exhausting the machine. The error is ordinary: it unwinds to the protected call, and the host decides what to do.
- **Attribution**, if you need it. With one state per script (or per mod), each state can have its own budget. With one state, you can only attribute memory approximately, by measuring around each script's calls.

Two cautions. When the budget is nearly full, *any* allocation can fail, including in your boot module's error handling, so the error path must allocate as little as possible and the policy should free memory (as the quarantine does) before doing anything else. And memory errors do not call the message handler of `xpcall` (the manual says so explicitly), so the error object is the plain string "not enough memory", with no traceback.

## 10.7 Designing the API scripts see

The API is a contract with every script ever written for your host. Guidelines that hold up:

1. **Expose handles, not pointers.** An entity should be an id (with a generation counter to detect reuse) or a userdata with a liveness flag (Section 9.4), never a raw pointer that dangles when the engine destroys the object.
2. **Batch across the boundary.** `world.query(cx, cy, radius)` returning a table of ids is far cheaper than a script looping over every entity and calling `entity.distance` on each. Every C call has a fixed cost; put loops on the side that owns the data.
3. **Prefer data to callbacks.** A script that returns a description ("spawn three enemies here") is easier to validate, replay and test than a script that calls fifty engine functions. Chapter 13 develops this into a domain-specific language.
4. **Validate every argument** in C, with `luaL_check*`. The script author is not always the person who wrote the binding.
5. **Version the API.** Give scripts `api.version` and keep old functions working for a release after you replace them.

## 10.8 Testing an embedding

The boot module is ordinary Lua, so it can be tested without the C host: give it a fake `scripts/` directory and drive `spawn`, `update` and `reload` from a test runner (Chapter 16). The C host is best tested as a whole program, as above: scripted scenarios (a crashing script, a leaking script, a broken reload) with expected output. Run that scenario in continuous integration; it catches regressions in the error paths, which are the paths that ordinary play-testing never exercises.

## 10.9 Common mistakes

- **Unprotected calls into Lua from the host.** One escaped error aborts the program.
- **Letting a broken reload replace working code.** Load and validate first; swap only on success.
- **Keeping state in script upvalues and module locals.** It makes reloading lose state.
- **No memory limit.** One bad script can take the whole process down.
- **Allocating in the out-of-memory path.** Free first, log second.
- **An API that mirrors engine internals.** It ties every script to today's engine structure and exposes unsafe pointers.

## 10.10 Summary

An embedding is a set of decisions: the host owns the loop; one state with per-script environments or several isolated states; thin C for process, memory and loop, thick Lua for script management; an explicit failure policy; a deliberate API. Lantern's host enforces a memory budget with a counting allocator, protects every call with a traceback handler, routes warnings to its log, and hot-reloads scripts by timestamp. Its boot module loads scripts as text into their own environments, keeps entity state separate from code so reloads preserve it, rejects broken reloads, and quarantines scripts that keep failing or exhaust memory, all of which the run demonstrated.

## Exercises

1. Add a `migrate(state, old_version)` hook to Lantern: if a reloaded module has a `version` field different from the old one and exports `migrate`, call it on every entity of that script. Test it by renaming a state field between versions.
2. Change the allocator to keep a separate budget per script by tracking which script is running (the boot module can tell C through a small C function `lantern_set_owner(name)` called before and after each script call). Report per-script peak memory at exit.
3. Give scripts an event API: `on(event, f)` registers a handler, and the host calls `lantern.emit(event, payload)` when something happens. Make sure handlers are removed when their script is reloaded or quarantined.
4. Replace the timestamp polling with a list of changed files supplied by the host (as a real engine's file watcher would) and make the boot module reload them in dependency order.
5. Write a test scenario that reloads a script 1,000 times in a row and checks that memory returns to its starting level afterwards.
