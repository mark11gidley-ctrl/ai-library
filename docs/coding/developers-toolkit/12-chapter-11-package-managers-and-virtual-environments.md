# Chapter 11: Package managers and virtual environments


Modern software is mostly other people's code. A typical web application pulls in hundreds of open-source packages. Package managers fetch them, record exactly which versions you used, and keep each project's dependencies separate, so that "it works on my machine" also means "it works on yours".

## 11.1 Three kinds of package manager

| Kind | Installs | Examples |
| --- | --- | --- |
| System | Programs and libraries for the whole machine | `apt` and `dnf` (Linux), Homebrew (macOS, Linux), winget, Chocolatey and Scoop (Windows) |
| Language | Libraries for one project in one language | pip and uv (Python), npm, pnpm and Yarn (JavaScript), Cargo (Rust), Go modules, Maven and Gradle (Java), NuGet (.NET) |
| Version manager | Several versions of a language side by side | uv's Python management, pyenv, nvm and fnm (Node), rustup |

Use system package managers for tools (Git, ShellCheck, Docker), language package managers for a project's libraries, and version managers when projects need different versions of a language.

```
$ sudo apt install ripgrep           # Debian, Ubuntu
$ brew install ripgrep               # macOS with Homebrew
PS> winget install BurntSushi.ripgrep.MSVC
```

**Avoid installing project libraries system-wide.** On recent Debian and Ubuntu releases, among others, `pip install` outside a virtual environment is refused with an "externally-managed-environment" error ([PEP 668](https://peps.python.org/pep-0668/)), precisely because mixing pip and the system's own Python packages broke systems.

## 11.2 Why isolation matters

Project A needs version 1 of a library and project B needs version 2. Installed globally, only one can win. Each project therefore gets its own isolated set of packages:

| Ecosystem | Isolation mechanism |
| --- | --- |
| Python | A **virtual environment**: a folder (usually `.venv`) with its own `python` and `site-packages` |
| JavaScript | A `node_modules` folder inside each project |
| Rust, Go | A shared cache keyed by exact version, so projects never interfere |

Isolation folders are generated and machine-specific. Add `.venv/` and `node_modules/` to `.gitignore` and never commit them. Commit the files that describe how to rebuild them.

## 11.3 Python with venv and pip

The standard library's `venv` module and pip are available everywhere Python is. Run with Python 3.13:

```
$ python3 -m venv .venv               # create the environment
$ source .venv/bin/activate           # Windows PowerShell: .venv\Scripts\Activate.ps1
(.venv) $ command -v python
/home/user/lab/ch11/venvdemo/.venv/bin/python
(.venv) $ python -m pip install requests==2.32.3
(.venv) $ python -m pip freeze
certifi==2026.11.20
charset-normalizer==3.5.3
idna==3.22
requests==2.32.3
urllib3==2.8.1
(.venv) $ deactivate
$ command -v python3
/usr/bin/python3
```

Activation only changes `PATH` so that `python` and `pip` mean the environment's copies. You can skip it and call `.venv/bin/python` directly, which is what scripts and CI usually do.

Installing one package brought in four more: these are **transitive dependencies**. `pip freeze > requirements.txt` records the full list with exact versions, and `pip install -r requirements.txt` recreates it. Prefer `python -m pip` over bare `pip`: it guarantees the pip you run belongs to the Python you mean.

## 11.4 Python with uv and pyproject.toml

Modern Python projects describe themselves in a `pyproject.toml` file ([Python Packaging User Guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)). [uv](https://docs.astral.sh/uv/) is a fast project manager that creates the environment, resolves dependencies, writes a lock file and can even install Python itself. Run with uv 0.11:

```
$ uv init uvdemo && cd uvdemo
$ ls -A
.git  .gitignore  .python-version  README.md  main.py  pyproject.toml
$ uv add requests
 + idna==3.22
 + requests==2.34.2
 + urllib3==2.8.1
$ grep -A2 dependencies pyproject.toml
dependencies = [
    "requests>=2.34.2",
]
$ uv run python -c "import requests; print(requests.__version__)"
2.34.2
$ uv add --dev pytest
 + pytest==9.2.0
$ uv tree --depth 1
uvdemo v0.1.0
├── requests v2.34.2
└── pytest v9.2.0 (group: dev)
```

`uv add` updated `pyproject.toml` with a **range** (`>=2.34.2`), created `.venv`, and wrote `uv.lock` with the **exact** version and hash of every package. `uv run` makes sure the environment matches the lock file before running the command, so there is no activation step to forget. A teammate who clones the repository runs `uv sync` and gets an identical environment. pip, Poetry, PDM and Hatch remain common, and the ideas carry over directly.

## 11.5 JavaScript with npm

npm comes with Node.js. Run with Node 22 and npm 10:

```
$ npm init -y                         # create package.json
$ npm install lodash@4                # a runtime dependency
$ npm install --save-dev prettier     # a development-only tool
$ cat package.json
{
  ...
  "dependencies": {
    "lodash": "^4.18.1"
  },
  "devDependencies": {
    "prettier": "^3.10.3"
  }
}
$ npm ls --depth=0
npmdemo@1.0.0 /home/user/lab/ch11/npmdemo
+-- lodash@4.18.1
`-- prettier@3.10.3
$ npx prettier a.js                   # run a tool installed in this project
const x = { a: 1, b: 2 };
$ npm audit
found 0 vulnerabilities
```

`package-lock.json` is npm's lock file. In CI use `npm ci` instead of `npm install`: it installs exactly what the lock file says and fails if `package.json` and the lock file disagree. The `scripts` section of `package.json` holds project commands (`npm test`, `npm run build`), a role Chapter 12 gives to build tools.

## 11.6 Versions, ranges and lock files

Packages are versioned, mostly with Semantic Versioning (Chapter 8): MAJOR.MINOR.PATCH. Manifests usually declare a **range** of acceptable versions:

| Range | Meaning | Allows |
| --- | --- | --- |
| `^4.17.0` (npm) | Compatible: same major version | 4.17.21 and 4.18.0, not 5.0.0 |
| `~4.17.0` (npm) | Same minor version | 4.17.21, not 4.18.0 |
| `>=2.34,<3` (Python) | Explicit bounds | Anything from 2.34 up to, not including, 3 |
| `==2.32.3` (Python) | Exactly one version | 2.32.3 only |

The caret rule was checked with the `semver` package that npm itself uses:

```
$ npx semver -r '^4.17.0' 4.17.21 4.18.0 5.0.0
4.17.21
4.18.0
```

Ranges in the manifest say what *should* work. The **lock file** says what *was* installed, down to the exact version and a checksum of every transitive dependency. Together they give you both flexibility and reproducibility.

| Ecosystem | Manifest (edit by hand) | Lock file (generated, commit it) |
| --- | --- | --- |
| Python (uv) | `pyproject.toml` | `uv.lock` |
| Python (pip) | `requirements.in` or `pyproject.toml` | `requirements.txt` from `pip freeze` or pip-tools |
| JavaScript (npm) | `package.json` | `package-lock.json` |
| Rust | `Cargo.toml` | `Cargo.lock` |
| Go | `go.mod` | `go.sum` |

**Commit lock files for applications.** For a library that others install, the lock file pins only your own development environment, and your published ranges decide what users get.

## 11.7 Managing language versions

Your project may need Python 3.12 while another needs 3.13, or Node 20 alongside Node 22. Version managers install several side by side and pick one per project, usually from a small file in the repository:

| Tool | Install a version | Per-project file |
| --- | --- | --- |
| uv | `uv python install 3.12` | `.python-version` |
| pyenv | `pyenv install 3.12` | `.python-version` |
| nvm / fnm | `nvm install 22` | `.nvmrc` or `.node-version` |
| rustup | `rustup toolchain install stable` | `rust-toolchain.toml` |

Containers (Chapter 13) take this further by fixing the operating system and every tool along with the language version.

## 11.8 Supply-chain safety

Every dependency is code you run with your own permissions, written by people you have not met. Treat adding one as a decision:

1. **Check it is the package you meant.** Attackers publish look-alike names (typosquatting) such as `reqeusts`. Copy names from official documentation.
2. **Prefer maintained, widely used packages.** Look at recent releases, open issues and the number of maintainers.
3. **Commit lock files** so a compromised new release cannot slip in unnoticed between installs.
4. **Audit regularly.** `npm audit` and `pip-audit` check installed versions against vulnerability databases. GitHub's Dependabot opens pull requests for vulnerable and outdated dependencies automatically.
5. **Update on purpose, a little at a time,** with tests to catch breakage. A project that never updates accumulates known vulnerabilities. One that updates everything at once cannot tell which update broke it.
6. **Be wary of install scripts.** npm packages can run code at install time. `npm install --ignore-scripts` disables that where you do not need it.

## Exercises

1. Create a virtual environment, install two packages, save `requirements.txt`, delete the environment, and recreate it from the file.
2. Start a project with `uv init`, add a dependency and a development dependency, and look at `uv.lock`. Find the hash for one package.
3. Explain, using the table in Section 11.6, which of these satisfy `^1.4.2`: 1.4.9, 1.10.0, 2.0.0, 1.4.1. Check your answer with `npx semver`.
4. Run `npm audit` or `pip-audit` on a project you have. Read one advisory and decide whether it affects how you use the package.
5. Make two projects that need different Python versions and switch between them with uv or pyenv. Confirm with `python --version` in each.
6. Write three rules your team will follow before adding a new dependency.
