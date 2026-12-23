# Chapter 3: The professional toolchain: Rojo, Wally, Git and CI


Studio is a fine editor for one person. For a team it has three weaknesses: the code lives inside a place file that Git cannot diff, every tool you might want (a linter, a formatter, a type checker in CI) has to run inside Studio, and two people editing the same script at once overwrite each other. The professional answer is to keep code as files on disk, sync them into Studio with Rojo, manage packages with Wally, check every change automatically, and publish from a pipeline rather than from someone's laptop.

Chapter 19 of the first book introduced Rojo in outline. This chapter sets up Rift Raiders' whole toolchain, step by step, and explains each choice.

## 3.1 The pieces and what each one does

| Tool | Job | Config file |
| --- | --- | --- |
| Rokit | Installs pinned versions of every other tool, per project | `rokit.toml` |
| Rojo | Syncs files on disk into Studio, and builds place files | `default.project.json` |
| Wally | Installs Luau packages from a registry | `wally.toml` |
| StyLua | Formats Luau code | `stylua.toml` |
| Selene | Lints Luau for common bugs | `selene.toml` |
| luau-lsp | Type checking and autocomplete in VS Code, and `luau-lsp analyze` in CI | `.luaurc` |
| Lune | Runs Luau scripts outside Roblox: build steps, data checks, tests | none |
| Git and GitHub | History, review and CI | `.github/workflows/*.yml` |

None of these are made by Roblox, though Roblox's own documentation recommends Rojo and Rokit and its own example `rokit.toml` pins Rojo, Wally and Lune. All are open source and widely used.

## 3.2 Pinning tools with Rokit

Every developer, and every CI machine, must run the same tool versions, or the formatter on one laptop rewrites what another laptop formatted. Rokit reads a `rokit.toml` at the project root and installs exactly those versions:

```toml
[tools]
rojo = "rojo-rbx/rojo@7.7.1"
wally = "upliftgames/wally@0.3.2"
lune = "lune-org/lune@0.10.4"
# stylua, selene and luau-lsp are added the same way with rokit add
```

Walkthrough, once per machine and once per project:

1. Install Rokit with the script from its GitHub page (or `cargo install rokit --locked`, then `rokit self-install`).
2. In a new project folder, run `rokit init` to create an empty `rokit.toml`.
3. Add each tool with `rokit add`, for example `rokit add rojo-rbx/rojo`. Rokit writes the latest version into the file. Commit the file.
4. On any other machine, `rokit install` installs every pinned tool.

The three versions above are the ones in Roblox's own Rojo documentation in December 2026. Pin whatever is current when you start, and upgrade deliberately, one tool per pull request, so a broken upgrade is easy to find and revert.

## 3.3 The Rojo project file

Rojo maps folders on disk to places in the Roblox data model. Rift Raiders' `default.project.json`:

```json
{
	"name": "RiftRaiders",
	"tree": {
		"$className": "DataModel",
		"ReplicatedStorage": {
			"Shared": { "$path": "src/shared" },
			"Packages": { "$path": "Packages" }
		},
		"ServerScriptService": {
			"Server": { "$path": "src/server" }
		},
		"ServerStorage": {
			"ServerPackages": { "$path": "ServerPackages" },
			"Tests": { "$path": "tests" }
		},
		"StarterPlayer": {
			"StarterPlayerScripts": {
				"Client": { "$path": "src/client" }
			}
		},
		"Workspace": {
			"$properties": {
				"StreamingEnabled": true,
				"SignalBehavior": "Deferred"
			}
		}
	}
}
```

How files become instances:

| On disk | In Studio |
| --- | --- |
| `Foo.luau` | ModuleScript named `Foo` |
| `Foo.server.luau` | Script named `Foo` (server) |
| `Foo.client.luau` | LocalScript named `Foo` |
| A folder | Folder |
| A folder with `init.luau` | ModuleScript whose children are the folder's other files |
| `Foo.model.json` | An instance described in JSON |
| `Foo.rbxm` / `Foo.rbxmx` | A model file, for assets built in Studio |
| `Foo.meta.json` | Extra properties for `Foo` |

A note on folders with `init.luau`: Roblox's require-by-string treats a ModuleScript's children as reachable with `@self/`, and recent engine versions reject implicit `Init` modules. If a folder needs to be a module, make it one explicitly with `init.luau` and require its children with `require("@self/Child")`.

What stays in Studio: maps, models, terrain, lighting and UI layouts built visually. Rojo can sync those too, as `.rbxm` files, but artists usually keep working in a place file, and programmers sync code into it. Rift Raiders keeps the map in a place file under version control as a binary `.rbxl` (Git stores it; it just cannot diff it), and keeps all code on disk.

## 3.4 Daily work with `rojo serve`

1. Install the Studio plugin once with `rojo plugin install`.
2. In a terminal at the project root, run `rojo serve`. It watches the files.
3. In Studio, open the Rojo plugin and click **Connect**. The code tree in Studio now mirrors the disk.
4. Edit code in VS Code (or any editor). Each save appears in Studio within a moment. Rojo 7.7 sends changes over a WebSocket, so sync is fast even on large projects.
5. Press Play in Studio to test as usual.

Two rules keep sync safe. **Edit code only on disk.** A change made to a synced script inside Studio is overwritten by the next sync from disk. And **do not sync into a live Team Create session that others are editing**; use a personal copy of the place for development.

For a project that started in Studio, Rojo 7.7 added `rojo syncback`, which turns an existing place file into a project on disk according to `syncbackRules` in the project file. Run it once, review the result, commit it, and from then on work from disk.

## 3.5 Packages with Wally

Wally installs Luau packages (libraries other people publish) into a `Packages` folder. Rift Raiders' `wally.toml`:

```toml
[package]
name = "riftraiders/game"
version = "0.1.0"
registry = "https://github.com/UpliftGames/wally-index"
realm = "shared"

[dependencies]
Promise = "evaera/promise@4.0.0"

[server-dependencies]
# server-only packages, such as a data library, go here

[dev-dependencies]
Jest = "jsdotlua/jest@3.10.0"
JestGlobals = "jsdotlua/jest-globals@3.10.0"
```

- `dependencies` go to `Packages` (replicated, usable on both sides).
- `server-dependencies` go to `ServerPackages`, mapped into `ServerStorage` so clients never receive them.
- `dev-dependencies` go to `DevPackages`, used only by tests and never mapped into the shipped game.

Run `wally install` after changing the file. The `Packages` folders are generated: add them to `.gitignore` and commit `wally.lock`, which pins exact versions so everyone gets the same code.

Treat every dependency as code you now own. Before adding one, read its source, check how recently it was maintained and how many projects use it, and prefer small libraries that do one thing. A package can do anything your game can do, including read player data and call remotes. The versions above are examples; check the registry for current ones.

## 3.6 Formatting and linting

A formatter ends arguments about style, and makes diffs show only real changes. Rift Raiders' `stylua.toml`:

```toml
column_width = 120
line_endings = "Unix"
indent_type = "Tabs"
indent_width = 4
quote_style = "AutoPreferDouble"
call_parentheses = "Always"
```

Run `stylua src tests` to format, and `stylua --check src tests` in CI to fail on unformatted code.

Selene catches bugs the type checker does not care about: unused variables, shadowed locals, `if` branches that are identical, comparisons with `NaN`, and deprecated Roblox APIs. Its `selene.toml`:

```toml
std = "roblox"

[lints]
shadowing = "warn"
unused_variable = "warn"
deprecated = "warn"
```

With `std = "roblox"`, Selene generates a description of Roblox's globals on first run and refreshes it every few hours, so it knows `game`, `workspace` and the services. Run `selene src` locally and in CI.

## 3.7 Types in your editor and in CI

The `luau-lsp` extension for VS Code gives you the same type checking and autocomplete as Studio's script editor, plus types for your Rojo tree:

1. Install the **Luau Language Server** extension in VS Code.
2. Generate a sourcemap so it knows where each file sits in the data model: `rojo sourcemap default.project.json --output sourcemap.json`. With `rojo sourcemap --watch`, it updates as you add files. Add `sourcemap.json` to `.gitignore`.
3. The extension reads `.luaurc` (Chapter 1) for strictness and lint settings.

For CI, the same tool has a command-line mode, `luau-lsp analyze`, which type-checks files without an editor. It needs the sourcemap and a file of Roblox type definitions; the luau-lsp project publishes the definitions file it uses. A typical invocation:

```bash
rojo sourcemap default.project.json --output sourcemap.json
luau-lsp analyze --sourcemap=sourcemap.json --definitions=globalTypes.d.luau --base-luaurc=.luaurc src
```

Flags change between versions, so check `luau-lsp analyze --help` for yours. The point is the habit: a pull request whose types do not check does not merge.

## 3.8 Git for a Roblox team

*Git, the Command Line and Developer Tools* in this library teaches Git itself. What is specific to Roblox teams:

- **`.gitignore`**: `Packages/`, `ServerPackages/`, `DevPackages/`, `sourcemap.json`, `*.rbxl.lock`, `*.rbxlx.lock` and any build output.
- **Binary place files**: Git LFS (Large File Storage) keeps large `.rbxl` files out of the main history. Enable it for `*.rbxl` and `*.rbxm` before the first commit of one.
- **Branch per change, small pull requests.** A pull request that touches one service and its tests is reviewed in minutes; one that touches twenty files waits for days and conflicts with everything.
- **Protect `main`.** In the repository settings, require a passing CI run and one approving review before merging. Nobody pushes to `main` directly, including leads.
- **Map edits are serialised.** Two people cannot merge edits to the same binary place file. Agree who holds the map file at a time, or split the map into several `.rbxm` models that different people own.

## 3.9 Continuous integration with GitHub Actions

Continuous integration (CI) runs the same checks on every pull request, on a clean machine, so "it works on my machine" stops being an argument. Rift Raiders' workflow, in `.github/workflows/ci.yml`:

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install Rokit
        run: |
          curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash
          echo "$HOME/.rokit/bin" >> "$GITHUB_PATH"
      - name: Install tools
        run: rokit install
      - name: Install packages
        run: wally install
      - name: Format
        run: stylua --check src tests
      - name: Lint
        run: selene src
      - name: Types
        run: |
          rojo sourcemap default.project.json --output sourcemap.json
          luau-lsp analyze --sourcemap=sourcemap.json --definitions=globalTypes.d.luau --base-luaurc=.luaurc src
      - name: Unit tests
        run: lune run scripts/run-tests
      - name: Build place
        run: rojo build default.project.json --output RiftRaiders.rbxl
      - uses: actions/upload-artifact@v4
        with:
          name: place
          path: RiftRaiders.rbxl
```

The steps run cheapest first, so a formatting mistake fails in seconds, not after the build. The unit tests run with Lune, which executes Luau outside Roblox; they cover the shared core, which by the rule in Chapter 2 never touches the engine. Engine-dependent tests run inside Roblox instead, through Open Cloud (Chapter 4).

The `globalTypes.d.luau` file is committed to the repository (downloaded from the luau-lsp project when you upgrade luau-lsp), so CI does not depend on a download at run time. Rokit asks a person to trust each tool the first time it installs it; on a CI machine nobody can answer, so check Rokit's documentation for the non-interactive option in your version and add it to the install step.

## 3.10 Publishing from a pipeline

Publishing by pressing **File > Publish** in Studio has two problems: it publishes whatever is in that person's Studio, which may include unsynced experiments, and it leaves no record of which commit is live. Rift Raiders publishes from CI instead, using the Open Cloud place publishing API.

Set up once:

1. On the Creator Dashboard, create an Open Cloud API key **under your user account** (group-owned keys cannot be given the publish permission). Give it the `universe-places:write` permission for the game, which allows saving, and `universe:publish`, which allows publishing.
2. Restrict the key to the CI provider's IP ranges if you can, and set an expiry.
3. Store the key as a GitHub Actions secret named `ROBLOX_API_KEY`. Never commit it.

The publish step uploads the built place file:

```bash
curl --fail --location --request PATCH \
  "https://apis.roblox.com/assets/v1/assets/${PLACE_ID}" \
  --header "x-api-key: ${ROBLOX_API_KEY}" \
  --form 'request={"assetId": '"${PLACE_ID}"', "assetType": "Place", "published": true}' \
  --form "fileContent=@RiftRaiders.rbxl;type=application/octet-stream"
```

The response contains an operation path. The upload finishes asynchronously; poll `GET https://apis.roblox.com/assets/v1/operations/{operationId}` with the same key until `done` is `true`, then check for an error in the result. With `"published": false`, the same call saves a new version without making it live, which is how Rift Raiders deploys to its test place first.

Rift Raiders' release flow:

1. Merging to `main` builds and saves a version to the **test place** (a separate place in a separate test experience, with its own DataStores).
2. QA plays the test place. Automated smoke tests run there too (Chapter 4).
3. A person creates a Git tag such as `v1.14.0`. The tag triggers a workflow that publishes the same built file to the live place.
4. The workflow writes the commit hash and version into the place before building (a generated `Shared/Version.luau`), so the live game can log which code it is running.

Step 3 is a person on purpose. Publishing is the moment real players get new code. A tag is a deliberate, reviewable act, and the build it publishes is byte-for-byte the one QA tested.

## 3.11 Collaboration settings in Studio

When code lives on disk, Studio's own collaboration features matter less, but two still apply:

- **Team Create** is still how artists and level designers share the place file. Programmers connect Rojo to their own copy, not to the shared Team Create place.
- **Drafts and collaborative editing** for scripts should be off in places where Rojo owns the code, so there is exactly one source of truth.

## 3.12 Common mistakes

| Mistake | What goes wrong | Fix |
| --- | --- | --- |
| Editing synced scripts in Studio | The next sync silently overwrites the change | Edit on disk only |
| Unpinned tool versions | Formatter or linter disagrees between machines and CI | Rokit with exact versions |
| Committing `Packages/` | Huge diffs, merge conflicts in vendored code | Ignore it; commit `wally.lock` |
| Dev packages mapped into the game | Test frameworks ship to every client | `dev-dependencies` go to `DevPackages`, never mapped into the shipped tree |
| API key in the repository | Anyone with read access can publish your game | CI secret, IP restriction, expiry |
| Publishing from Studio | Unknown code goes live; nothing ties it to a commit | Publish from CI on a tag; stamp the version |
| One huge pull request per feature | Slow reviews, constant conflicts | Small pull requests per service |

## Exercises

1. **Project file.** Write the `default.project.json` entries that map `src/shared/Net` into `ReplicatedStorage/Shared/Net` and put a `Remotes.model.json` defining a Folder with two RemoteEvents (`Fire`, `Reload`) and one UnreliableRemoteEvent (`Aim`) inside it.
2. **Version stamping.** Write a Lune script (or plain shell) that writes `src/shared/Version.luau` returning `{ commit = "<hash>", builtAt = <unix time> }` from environment variables, and a Luau test that checks the file returns a table with a 40-character hexadecimal commit.
3. **CI order.** The CI job above takes 40 seconds to format-check, 2 minutes to install packages, 30 seconds to lint and 3 minutes to type-check. A teammate proposes running type-checking first "because it catches the most". Argue for or against in four sentences.
4. **Two places, two data stores.** Explain how a separate test experience protects live player data, and name two things that must differ between the test and live builds (hint: one is in `Version.luau`, one is an ID).
5. **Poll the publish operation.** Write a shell function that takes the operation path from the publish response and polls it every 5 seconds, up to 2 minutes, failing the job if it reports an error or never finishes. Use `curl` and `jq`.
