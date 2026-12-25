# Chapter 5: Reading Mod Code Without Running It


Running hundreds of mods to see what they do is slow and, for unreviewed code, unsafe. Static analysis reads code instead: it parses each script into a tree and walks the tree, noting what the mod calls, writes, hooks and imports. It cannot see everything, and Chapters 6 and 7 measure what it misses, but it can read the whole ecosystem in under a second.

## 5.1 From text to a tree

Python's `ast` module turns source code into an **abstract syntax tree**: a tree of nodes such as `Call`, `Attribute`, `Name` and `Constant`, without the comments and spacing. The call `api.data.set('/items/sword/damage', 12)` becomes a `Call` whose function is the attribute chain `api` → `data` → `set` and whose first argument is the string constant `'/items/sword/damage'`. A `NodeVisitor` subclass gets a method called for each node type it cares about.

Lua mods, C# mods and JavaScript mods work the same way with their own parsers; the third book used LibCST for Python codemods, and every major language has a parser library. Tinkerton 3's script mods are Python, so this chapter uses `ast`.

## 5.2 What the scanner records

For each mod, `ModScanner` records:

- **API calls:** every call that goes through the Tinkerton 3 API, by name.
- **Data writes:** `api.data.set` calls with a constant path, and whether they sit inside an `if`. A write inside an `if` might never run.
- **Computed writes:** `api.data.set` calls whose path is built at run time. The scanner cannot know the path, so it records the expression's source text.
- **Hooks, events and requirements:** decorators such as `@api.hook('Combat.damage', mode='replace')`, `@api.on('tick')` and calls to `api.require`.
- **Capabilities:** what the mod can reach outside the game: files, network, other processes, and code built at run time.

Two details make it reliable. It tracks **aliases**: `from tinkerton import api as t` binds the API to `t`, so calls through `t` still count. And it records **findings** with line numbers, so a reviewer can jump to the line.

## 5.3 The scanner

```python
"""Static analysis of mod scripts with Python's ast module: what a mod calls,
what data it writes, what it hooks and what it can reach, without running it."""
import ast
from collections import Counter

NET_MODULES = {"socket", "urllib", "urllib.request", "http.client", "requests"}
PROC_MODULES = {"subprocess"}
PROC_CALLS = {"os.system", "os.popen", "subprocess.run", "subprocess.Popen"}
DYNAMIC_CALLS = {"exec", "eval", "compile", "__import__"}


def dotted(node):
    """Turn api.data.set into 'api.data.set'; None if it is not a plain name."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


class ModScanner(ast.NodeVisitor):
    def __init__(self):
        self.api_names = set()      # local names bound to the Tinkerton API
        self.calls = Counter()      # API function -> count
        self.writes = []            # (path, conditional)
        self.unknown_writes = []    # source text of writes whose path is computed
        self.hooks = []             # (target, mode)
        self.events = []
        self.requires = []
        self.caps = set()
        self.findings = []          # (line, message)
        self._if_depth = 0

    # --- names ---------------------------------------------------------------
    def visit_ImportFrom(self, node):
        if node.module == "tinkerton":
            for a in node.names:
                if a.name == "api":
                    self.api_names.add(a.asname or "api")
        self._import(node.module or "", node.lineno)
        self.generic_visit(node)

    def visit_Import(self, node):
        for a in node.names:
            if a.name == "tinkerton":
                self.api_names.add((a.asname or "tinkerton") + ".api")
            self._import(a.name, node.lineno)

    def _import(self, module, line):
        if module in NET_MODULES or module.split(".")[0] in {"socket", "requests"}:
            self.caps.add("network"); self.findings.append((line, f"imports {module}"))
        if module in PROC_MODULES:
            self.caps.add("process"); self.findings.append((line, f"imports {module}"))

    # --- control flow ----------------------------------------------------------
    def visit_If(self, node):
        self.visit(node.test)
        self._if_depth += 1
        for child in node.body + node.orelse:
            self.visit(child)
        self._if_depth -= 1

    # --- calls -------------------------------------------------------------------
    def _api_call(self, name):
        for alias in self.api_names:
            if name == alias or name.startswith(alias + "."):
                return name[len(alias) + 1:]
        return None

    def visit_Call(self, node):
        name = dotted(node.func)
        if name is not None:
            api = self._api_call(name)
            if api is not None:
                self._handle_api(api, node)
            elif name in DYNAMIC_CALLS:
                self.caps.add("dynamic_code")
                self.findings.append((node.lineno, f"calls {name}()"))
            elif name in PROC_CALLS:
                self.caps.add("process")
            elif name == "open":
                self.caps.add("files")
            elif name == "getattr" and len(node.args) > 1 and \
                    not isinstance(node.args[1], ast.Constant):
                self.caps.add("dynamic_code")
                self.findings.append((node.lineno, "getattr with a computed name"))
        self.generic_visit(node)

    def _const(self, node):
        return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None

    def _handle_api(self, api, node):
        self.calls[api] += 1
        first = self._const(node.args[0]) if node.args else None
        if api == "data.set":
            if first is not None:
                self.writes.append((first, self._if_depth > 0))
            else:
                self.unknown_writes.append(ast.unparse(node.args[0]))
                self.findings.append((node.lineno, "data path computed at run time"))
        elif api == "hook":
            mode = next((self._const(k.value) for k in node.keywords if k.arg == "mode"), "postfix")
            self.hooks.append((first, mode))
        elif api == "on":
            self.events.append(first)
        elif api == "require":
            self.requires.append(first)
        elif api == "read_file":
            self.caps.add("files")
        elif api == "http_get":
            self.caps.add("network")


def scan(source):
    tree = ast.parse(source)
    s = ModScanner()
    s.visit(tree)
    return s


def api_usage(mods):
    """Ecosystem-wide index: API function -> number of mods that call it."""
    usage = Counter()
    for m in mods:
        usage.update(set(scan(m["script"]).calls))
    return usage
```

## 5.4 One mod, then the whole ecosystem

```python
from tinklab import ecosystem, scan

mods = ecosystem.generate()
m = next(m for m in mods if m["dynamic_write"] and "files" in m["uses"])
print(m["id"], "script:\n" + m["script"])
s = scan.scan(m["script"])
print("API calls:", dict(s.calls))
print("writes:", s.writes)
print("computed writes:", s.unknown_writes)
print("hooks:", s.hooks, " events:", s.events, " requires:", s.requires)
print("capabilities:", sorted(s.caps))

usage = scan.api_usage(mods)
print("\nAPI usage across", len(mods), "mods:")
for name, n in usage.most_common():
    print(f"  {name:10} {n:4}")
```

It prints:

```
Output
m018 script:
from tinkerton import api

api.data.set('/items/sword/cost', 31)
leaf = 'scale'
api.data.set('/ui/hud/' + leaf, 7)

@api.on('tick')
def on_tick(ctx):
    pass

@api.on('craft')
def on_craft(ctx):
    pass
api.require('m000')
api.read_file('config/m018.json')

API calls: {'data.set': 2, 'on': 2, 'require': 1, 'read_file': 1}
writes: [('/items/sword/cost', False)]
computed writes: ["'/ui/hud/' + leaf"]
hooks: []  events: ['tick', 'craft']  requires: ['m000']
capabilities: ['files']

API usage across 300 mods:
  data.set    233
  on          196
  require     171
  hook        159
  read_file   102
  config       54
  http_get     16
```

The scanner found everything in `m018` except one thing: the second write's path is `'/ui/hud/' + leaf`, so it records the expression and flags it instead of guessing. That honesty matters in Chapter 6, where a guessed path would become a wrong conflict report.

## 5.5 The API usage index

The ecosystem-wide count at the end is the most useful single table a game's API designer can have. It says which functions mods actually use and how many mods would break if each changed. In Tinkerton 3, `data.set` is used by 233 of 300 mods and `hook` by 159; `http_get` by only 16.

Three decisions follow from an index like this.

1. **What to keep stable.** A function used by three quarters of the ecosystem cannot change without a long deprecation period (second book, Chapter 8).
2. **What to deprecate.** A function used by almost nobody can go, after the third book's porting tools (Chapter 11) help the few users move.
3. **What is missing.** If 159 mods hook game functions, the API is probably missing events or data that would let many of them avoid hooks. Chapter 6 shows why that matters: hooks are where conflicts come from.

## 5.6 Where static analysis stops

Static analysis sees the code, not the running program. It cannot know:

- **Values computed at run time:** paths built from strings, targets read from config, names assembled from pieces.
- **Which branch runs:** a write inside `if api.config('hard_mode')` runs only for players who turn hard mode on.
- **What loaded code does:** `exec(api.read_file('scripts/extra.py'))` runs a file the scanner never read.

Each limit can be pushed back. **Constant propagation** follows simple assignments such as `leaf = 'scale'` and resolves the path; Exercise 5.2 adds it. **Path conditions** label findings with the condition they depend on. Scanning loaded files, when they ship with the mod, covers the third. But some limits are fundamental: no analysis can decide in general what an arbitrary program will do, so every static tool must choose between missing things and reporting things that are not there. Chapter 6 measures that choice.

## Exercises

1. Make the scanner record the line number of every data write, and print a table of every mod that writes `/items/sword/damage`, with lines.
2. Add constant propagation: when a module-level assignment binds a name to a string constant, use it to resolve paths built with `+` from constants and that name. How many of the ecosystem's computed writes does it resolve?
3. The API usage index counts mods. Write a version that weights each mod by its installs, and say which API function would affect the most players if it changed.
