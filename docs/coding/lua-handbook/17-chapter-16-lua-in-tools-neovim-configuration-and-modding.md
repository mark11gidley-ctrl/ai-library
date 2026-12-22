# Chapter 16: Lua in Tools: Neovim, Configuration and Modding


Outside game engines, Lua is the scripting layer of a remarkable range of tools: text editors, terminals, window managers, databases, web servers and network analysers. Inside games, it is the language of mods. This chapter shows how Lua is used to configure tools, takes Neovim as a worked example, and then builds the final piece of Skirmish: a sandboxed mod loader that runs untrusted scripts safely.

## 16.1 Lua as a configuration language

Lua began as a configuration language, and it is still an excellent one. A configuration file written in Lua is just a chunk that builds a table:

```lua
local config_source = [[
window = { width = 1280, height = 720, fullscreen = false }
volume = 0.8
keys = { jump = "space", fire = "z" }
-- computed values are possible, which INI or JSON cannot do
window.aspect = window.width / window.height
]]

local function load_config(src, defaults)
  local env = setmetatable({}, { __index = defaults })   -- unknown names fall back to defaults
  local chunk, err = load(src, "config", "t", env)
  if not chunk then return nil, err end
  local ok, run_err = pcall(chunk)
  if not ok then return nil, run_err end
  return env
end

local cfg = assert(load_config(config_source, { volume = 1.0, language = "en" }))
print(cfg.window.width, cfg.volume, cfg.language, ("%.3f"):format(cfg.window.aspect))
```

Output:

```text
1280	0.8	en	1.778
```

Running the config with an environment that contains no functions means it can compute values but cannot open files or run programs. Many tools follow this pattern: WezTerm, Hammerspoon, the AwesomeWM window manager and the mpv media player all read Lua configuration or scripts, each with its own API.

## 16.2 Neovim

Neovim embeds LuaJIT and exposes almost its entire API to Lua. Since version 0.5, an `init.lua` file can replace the traditional `init.vim`. The main entry points are the `vim` global table and its namespaces:

| API | Purpose |
| --- | --- |
| `vim.opt.number = true` | Set editor options |
| `vim.g.mapleader = " "` | Global variables |
| `vim.keymap.set(mode, lhs, rhs, opts)` | Key mappings, where `rhs` can be a Lua function |
| `vim.api.nvim_create_autocmd(event, opts)` | Run code on editor events |
| `vim.api.nvim_create_user_command(name, fn, opts)` | Define `:Commands` |
| `vim.api.*` | The full C API: buffers, windows, extmarks |
| `vim.fn.*` | Call Vimscript functions |
| `vim.lsp`, `vim.diagnostic`, `vim.treesitter` | Language servers, diagnostics and syntax trees |

A small but complete `init.lua`:

```lua
-- not run: needs Neovim (~/.config/nvim/init.lua)
vim.g.mapleader = " "

vim.opt.number = true
vim.opt.relativenumber = true
vim.opt.expandtab = true
vim.opt.shiftwidth = 2
vim.opt.ignorecase = true
vim.opt.smartcase = true

-- save with <leader>w, clear search highlight with <Esc>
vim.keymap.set("n", "<leader>w", "<cmd>write<cr>", { desc = "Save file" })
vim.keymap.set("n", "<Esc>", "<cmd>nohlsearch<cr>")

-- remove trailing whitespace before saving Lua files
vim.api.nvim_create_autocmd("BufWritePre", {
  pattern = "*.lua",
  callback = function()
    local view = vim.fn.winsaveview()
    vim.cmd([[%s/\s\+$//e]])
    vim.fn.winrestview(view)
  end,
})

-- a user command written in Lua
vim.api.nvim_create_user_command("WordCount", function()
  local words = 0
  for _, line in ipairs(vim.api.nvim_buf_get_lines(0, 0, -1, false)) do
    for _ in line:gmatch("%S+") do words = words + 1 end
  end
  print(("%d words"):format(words))
end, {})
```

Notice how ordinary the Lua is: tables for options, functions as callbacks, `gmatch` for counting. Neovim plugins are Lua modules on the `runtimepath`, loaded with `require`, so Chapter 9 applies directly. Plugin managers such as lazy.nvim install and load them.

## 16.3 Lua in servers and network tools

- **OpenResty** embeds LuaJIT in the Nginx web server. Lua handlers run at each phase of a request, and the non-blocking `ngx` API uses coroutines so that each request reads like sequential code while thousands run concurrently.
- **Redis** runs Lua 5.1 scripts on the server with `EVAL`, atomically, which lets you implement operations that need several commands without race conditions.
- **Wireshark** lets you write protocol dissectors in Lua.
- **HAProxy**, **Envoy**, **Kong** and other proxies and gateways accept Lua for request processing.

Each environment provides its own API and usually a restricted standard library. Read its documentation for which Lua version it embeds; many still use 5.1 or LuaJIT.

## 16.4 Modding: why sandboxing matters

A mod is code written by someone else that runs inside your game. Players download mods from the internet, so mod code must be treated as **untrusted**. A careless mod loader that simply calls `dofile` gives every mod the full power of the game process: it could delete files with `os.remove`, run programs with `os.execute`, read the player's documents with `io.open`, or freeze the game with an infinite loop.

A sandbox limits what code can do. In Lua, the main tools are:

1. **A custom environment.** Load mod code with `load(src, name, "t", env)`, where `env` contains only the functions you choose to give it. Code cannot reach anything that is not in its environment, except through values you hand it.
2. **Text-only loading.** Mode `"t"` refuses precompiled bytecode, which can be crafted to crash or subvert the interpreter.
3. **An instruction limit.** A count hook set with `debug.sethook` stops runaway loops. Hooks belong to a coroutine, so set the hook on the coroutine that runs the mod.
4. **A memory limit.** Pure Lua cannot cap memory reliably. A C host does it with a custom allocator passed to `lua_newstate` that refuses allocations beyond a budget.
5. **Careful API design.** Pass mods copies or views of game objects, not the real ones, validate every value they give back, and commit a mod's changes only if the whole mod loads successfully.

Some functions must never go into a sandbox: `load`, `loadstring`, `dofile`, `loadfile` and `require`; `rawset`, `rawget`, `setmetatable` and `getmetatable` on shared values (every string shares one metatable, so a mod that can modify it changes string behaviour for the whole game); `collectgarbage`; everything in `debug`; `io` and `os`, except perhaps `os.time` and `os.clock`; and `string.rep` without a size cap, which can allocate a huge string in one call.

## 16.5 Project: the Skirmish mod loader

Skirmish's final feature lets players add new fighters and behaviours as mods. A mod is a Lua source string; in a real game it would be a file in a `mods/` folder. A mod may call two functions the game provides, `register_fighter` and `register_behaviour`, and use a safe subset of the standard library. Behaviours are coroutine scripts in the style of Chapter 11, run under an instruction limit. The listing loads four mods: a good one, one that reaches for the operating system, one with a runaway loop, and one that tries to cheat.

```lua
-- the safe library subset a mod may use
local function safe_lib()
  local env = {
    assert = assert, error = error, ipairs = ipairs, next = next, pairs = pairs,
    pcall = pcall, select = select, tonumber = tonumber, tostring = tostring, type = type,
    math = {}, string = {}, table = {},
    coroutine = { yield = coroutine.yield },
  }
  for k, v in pairs(math) do env.math[k] = v end
  for _, k in ipairs({ "byte", "char", "find", "format", "gmatch", "gsub", "len",
                       "lower", "match", "reverse", "sub", "upper" }) do
    env.string[k] = string[k]
  end
  env.string.rep = function(s, n, sep)            -- capped, so a mod cannot exhaust memory
    if #s * n > 10000 then error("string.rep result too large", 2) end
    return string.rep(s, n, sep)
  end
  for _, k in ipairs({ "concat", "insert", "remove", "sort", "unpack" }) do
    env.table[k] = table[k]
  end
  return env
end

local registry = { fighters = {}, behaviours = {} }
local MAX_INSTRUCTIONS = 100000

local function load_mod(name, src)
  local pending = {}                               -- commit only if the whole mod succeeds
  local env = safe_lib()
  env.register_fighter = function(def)
    assert(type(def) == "table", "fighter definition must be a table")
    assert(type(def.name) == "string" and #def.name <= 20, "bad fighter name")
    local hp, atk = tonumber(def.hp), tonumber(def.atk)
    assert(hp and hp >= 1 and hp <= 50, "hp must be 1 to 50")
    assert(atk and atk >= 1 and atk <= 10, "atk must be 1 to 10")
    pending[#pending + 1] = { name = def.name, hp = hp, atk = atk, behaviour = def.behaviour, mod = name }
  end
  local pending_behaviours = {}
  env.register_behaviour = function(bname, fn)
    assert(type(bname) == "string" and type(fn) == "function", "bad behaviour")
    pending_behaviours[bname] = fn
  end

  local chunk, err = load(src, "=" .. name, "t", env)
  if not chunk then return false, err end

  local co = coroutine.create(chunk)
  debug.sethook(co, function() error("instruction limit exceeded") end, "", MAX_INSTRUCTIONS)
  local ok, run_err = coroutine.resume(co)
  if not ok then return false, run_err end

  for _, f in ipairs(pending) do registry.fighters[#registry.fighters + 1] = f end
  for k, fn in pairs(pending_behaviours) do registry.behaviours[k] = fn end
  return true
end

-- run a behaviour coroutine safely: one intent per call, under an instruction limit
local function behaviour_runner(fn)
  local co = coroutine.create(fn)
  debug.sethook(co, function() error("instruction limit exceeded") end, "", MAX_INSTRUCTIONS)
  return function(view)
    if coroutine.status(co) == "dead" then return "wait" end
    local ok, intent = coroutine.resume(co, view)
    if not ok then return "wait" end               -- a broken behaviour just waits
    if intent == "advance" or intent == "attack" or intent == "retreat" then return intent end
    return "wait"
  end
end

-- four mods: a good one, one that reaches for the OS, a runaway loop, and a cheat
local mods = {
  { "berserker_mod", [[
      register_behaviour("berserk", function(view)
        while true do
          if view.range > 1 then view = coroutine.yield("advance")
          else view = coroutine.yield("attack") end
        end
      end)
      register_fighter{ name = "Berserker", hp = 18, atk = 7, behaviour = "berserk" }
      register_fighter{ name = string.upper("ogre"), hp = 40, atk = 6 }
  ]] },
  { "snoop_mod", [[ return os.getenv("HOME") ]] },
  { "loop_mod", [[ register_fighter{ name = "Never", hp = 1, atk = 1 }; while true do end ]] },
  { "cheat_mod", [[ register_fighter{ name = "Titan", hp = 500, atk = 10 } ]] },
}

for _, m in ipairs(mods) do
  local ok, err = load_mod(m[1], m[2])
  local msg = ok and "loaded" or ("rejected: " .. tostring(err):gsub("^[^:]*:%d+: ", ""))
  print(m[1], msg)
end

for _, f in ipairs(registry.fighters) do
  print(("%-10s hp %2d  atk %d  from %s"):format(f.name, f.hp, f.atk, f.mod))
end

local run = behaviour_runner(registry.behaviours.berserk)
local view, intents = { range = 3 }, {}
for _ = 1, 4 do
  local intent = run(view)
  intents[#intents + 1] = intent
  if intent == "advance" then view.range = view.range - 1 end
end
print(table.concat(intents, " "))
```

Output:

```text
berserker_mod	loaded
snoop_mod	rejected: attempt to index a nil value (global 'os')
loop_mod	rejected: instruction limit exceeded
cheat_mod	rejected: hp must be 1 to 50
Berserker  hp 18  atk 7  from berserker_mod
OGRE       hp 40  atk 6  from berserker_mod
advance advance attack attack
```

Each defence did its job:

- `snoop_mod` failed because `os` does not exist in its environment.
- `loop_mod` registered a fighter, then looped forever; the count hook stopped it after 100,000 instructions, and because changes are committed only after a mod loads successfully, its fighter "Never" was discarded.
- `cheat_mod` was rejected by the validation in `register_fighter`.
- The berserker's behaviour script runs as a coroutine with its own instruction limit, and the runner accepts only the three known intents.

What remains for a production loader is mostly engineering: reading files from a mods folder, giving each mod a version and dependencies, a C-side memory limit, and an API surface designed so that no game object is ever handed to a mod directly.

## 16.6 Closing thoughts

You have now seen Lua from both sides: as a language, small enough to learn completely, and as a tool, embedded in games, editors and servers. The ideas that make it powerful are few. Tables model all data. Functions are values, and closures carry state. Metatables let you redefine how values behave. Coroutines turn waiting into straight-line code. The C API lets a host program and Lua share work cleanly. Skirmish used every one of them, and grew from three tables into a tested, saved, embedded, drawn and moddable game.

The best next step is to build something. Write a small LÖVE game, script your editor, add a scripting layer to a program you already have, or open a game's mod folder and read what is there. Lua rewards reading other people's code, because there is so little language between you and the idea.

## 16.7 Summary

- Lua makes an excellent configuration language: run config files in an environment with no dangerous functions.
- Neovim, OpenResty, Redis, Wireshark and many other tools are scripted in Lua, often 5.1 or LuaJIT.
- Mods are untrusted code: use a whitelist environment, text-only loading, an instruction limit, validation and, from C, a memory limit.
- Commit a mod's changes only after it loads successfully.

## Exercises

1. Extend `load_config` so that it reports unknown top-level keys, comparing them against a list of allowed names.
2. Write a Neovim user command `:Todo` that lists every line containing "TODO" in the current buffer (solution sketched, not run).
3. Add a `log(message)` function to the mod API that keeps at most 100 messages per mod and truncates each to 200 characters.
4. Give mods read-only access to the arena state: write `readonly_view(t)` that returns a proxy which allows reading nested tables but raises an error on any write.
5. Show that a mod which gets the real `getmetatable` can break the game: write a mod that changes `getmetatable("").__index`, demonstrate the effect, and explain why the Skirmish loader leaves `getmetatable` out.
