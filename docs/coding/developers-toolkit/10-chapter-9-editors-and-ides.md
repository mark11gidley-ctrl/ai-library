# Chapter 9: Editors and IDEs


Your editor is where you spend most of your working day, so a small investment in setting it up pays back every hour. This chapter explains what modern editors do, compares the main choices, and shows the setup that matters most: automatic formatting, linting and the language features that catch mistakes as you type.

## 9.1 Editor or IDE?

The line has blurred. A **text editor** edits files and is extended with plugins. An **integrated development environment** (IDE) bundles editing, running, debugging, testing and refactoring for particular languages out of the box.

| Tool | Kind | Strengths | Cost |
| --- | --- | --- | --- |
| Visual Studio Code | Extensible editor | Huge extension ecosystem, good for nearly every language, built-in Git and terminal, remote development | Free |
| JetBrains IDEs (PyCharm, IntelliJ IDEA, CLion, WebStorm, Rider) | IDEs | Deep code understanding and refactoring for their language | Free community or limited editions for some; paid for full versions |
| Visual Studio | IDE | C#, .NET and C++ on Windows | Free Community edition; paid editions for companies |
| Vim and Neovim | Terminal editors | Fast, keyboard-driven, available on every server, endlessly configurable | Free |
| Emacs | Extensible editor | Programmable in Lisp, strong for text and many languages | Free |
| Zed, Sublime Text, Helix and others | Editors | Speed and focused design | Varies |

There is no single right answer. A sound default for a beginner is VS Code, plus enough Vim to edit a file on a server. Whatever you pick, learn it deeply rather than switching every few months.

## 9.2 What a modern editor should do for you

| Feature | What it gives you |
| --- | --- |
| Syntax highlighting | Colours that make structure and typos visible |
| Code intelligence | Completion, go to definition, find all references, rename across files, hover documentation |
| Inline diagnostics | Errors and warnings underlined as you type |
| Format on save | Consistent layout with no effort and no arguments in code review |
| Integrated terminal | Run commands without leaving the window |
| Git integration | See changed lines in the margin, stage hunks, resolve conflicts with buttons |
| Debugger | Breakpoints and variable inspection (Chapter 10) |
| Test runner | Run and debug individual tests from the editor |

## 9.3 The Language Server Protocol

Code intelligence used to be rebuilt by every editor for every language. The [Language Server Protocol](https://microsoft.github.io/language-server-protocol/) (LSP), published by Microsoft in 2016, split the work: a **language server** understands one language, and any editor that speaks LSP can use it.

```
   VS Code ─┐                         ┌─ pyright / basedpyright (Python)
   Neovim  ─┼──── LSP (JSON-RPC) ─────┼─ clangd (C, C++)
   Helix   ─┤                         ├─ rust-analyzer (Rust)
   Emacs   ─┘                         └─ gopls (Go), typescript-language-server ...
```

The practical consequence: whichever editor you choose, you get similar completion, navigation and diagnostics, as long as the right language server is installed. When "go to definition" stops working, the language server has usually crashed or cannot find your project's virtual environment (Chapter 11).

## 9.4 Setting up VS Code well

A few steps give you most of the benefit.

1. **Learn the Command Palette:** Ctrl+Shift+P (Cmd+Shift+P on macOS). Every command is searchable there, so you never need to hunt through menus.
2. **Learn Quick Open:** Ctrl+P, then type part of a file name.
3. **Install the language extension** for each language you use (for example the Python extension, which brings the Pylance language server and debugger).
4. **Turn on format on save** and pick a formatter.
5. **Open folders, not files**, so the editor understands the whole project.
6. **Commit shared settings** in `.vscode/settings.json` and recommended extensions in `.vscode/extensions.json`, so the team gets the same setup.

A project-level `settings.json` for a Python project using Ruff:

```
{
  "editor.formatOnSave": true,
  "editor.rulers": [88],
  "files.trimTrailingWhitespace": true,
  "files.insertFinalNewline": true,
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.codeActionsOnSave": { "source.organizeImports": "explicit" }
  }
}
```

**Remote development.** VS Code's Remote extensions run the editor's back end inside WSL, a container or a server over SSH, while the window stays on your machine. Dev Containers go a step further: a `.devcontainer/devcontainer.json` file in the repository describes a container with every tool the project needs, so a new team member can start coding in minutes (Chapter 13). GitHub Codespaces runs the same configuration in the cloud.

## 9.5 Formatters and linters

A **formatter** rewrites code into a standard layout. A **linter** reports likely bugs and bad patterns. Run both automatically: in the editor on save, in a pre-commit hook before each commit (Section 9.7), and in CI on every push (Chapter 14).

| Language | Formatter | Linter |
| --- | --- | --- |
| Python | Ruff (`ruff format`) or Black | Ruff (`ruff check`), plus a type checker such as mypy or pyright |
| JavaScript, TypeScript | Prettier or Biome | ESLint or Biome |
| C, C++ | clang-format | clang-tidy |
| Go | `gofmt` (built in) | `go vet`, staticcheck |
| Rust | `rustfmt` (`cargo fmt`) | Clippy (`cargo clippy`) |
| Shell | shfmt | ShellCheck (Chapter 4) |

A worked example with [Ruff](https://docs.astral.sh/ruff/) 0.17.8, run on this deliberately messy file:

```
import os, sys
def area( w,h ):
    unused = 1
    return w*h
print(area(2,3))
```

```
$ ruff check --output-format concise messy.py
messy.py:1:1: I001 [*] Import block is un-sorted or un-formatted
messy.py:1:8: F401 [*] `os` imported but unused
messy.py:1:12: F401 [*] `sys` imported but unused
messy.py:3:5: F841 Local variable `unused` is assigned to but never used
Found 4 errors.
[*] 3 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
$ ruff check --fix messy.py
Found 3 errors (2 fixed, 1 remaining).
$ ruff format messy.py
1 file reformatted
$ cat messy.py
def area(w, h):
    unused = 1
    return w * h


print(area(2, 3))
```

Ruff removed the unused imports and fixed the layout. It left the unused variable alone because deleting an assignment could change behaviour if the right-hand side had side effects. That one is for a human to decide, which is exactly the right division of labour.

## 9.6 EditorConfig: settings that work in every editor

Teams rarely all use the same editor. An `.editorconfig` file at the repository root sets the basics for VS Code (with an extension), JetBrains IDEs, Vim, Visual Studio and many others ([editorconfig.org](https://editorconfig.org/)):

```
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.{js,ts,json,yml,yaml}]
indent_size = 2

[Makefile]
indent_style = tab
```

The `Makefile` rule matters: Make requires tabs, and an editor that silently converts them to spaces breaks the build (Chapter 12).

## 9.7 Pre-commit hooks

Git can run scripts at points in its workflow, called **hooks**. A `pre-commit` hook runs before each commit and aborts it if the script fails, which stops unformatted code or accidental secrets from ever entering history. Hooks live in `.git/hooks/` and are not shared through the repository, so most teams use the [pre-commit](https://pre-commit.com/) framework, which installs hooks from a committed `.pre-commit-config.yaml`:

```
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-added-large-files
```

Then run `pre-commit install` once per clone. This configuration was tested with pre-commit 4.7 on a file containing unused imports and trailing spaces. The first commit attempt was stopped and the files were fixed in place:

```
$ pre-commit install
pre-commit installed at .git/hooks/pre-commit
$ git add a.py && git commit -m "Add a.py"
ruff check...............................................................Failed
- hook id: ruff-check
- files were modified by this hook

Found 2 errors (2 fixed, 0 remaining).

ruff format..............................................................Failed
- hook id: ruff-format
- files were modified by this hook
...
$ git add a.py && git commit -qm "Add a.py"     # stage the fixes and try again
ruff check...............................................................Passed
ruff format..............................................................Passed
trim trailing whitespace.................................................Passed
fix end of files.........................................................Passed
check for added large files..............................................Passed
```

Pin `rev` to real release tags (the ones above existed in December 2026) and update them with `pre-commit autoupdate`. Hooks can be skipped in an emergency with `git commit --no-verify`, which is exactly why CI must run the same checks again (Chapter 14).

## 9.8 Enough Vim to survive

Sooner or later you will be on a server where the only editor is Vim, or Git will open it for a commit message. Vim is **modal**: keys type text in Insert mode and run commands in Normal mode.

| Keys | Effect |
| --- | --- |
| `i` | Enter Insert mode before the cursor (start typing) |
| Esc | Return to Normal mode |
| `:w` Enter | Save |
| `:q` Enter | Quit |
| `:wq` or `ZZ` | Save and quit |
| `:q!` | Quit without saving |
| `h j k l` | Left, down, up, right in Normal mode |
| `dd` / `yy` / `p` | Delete (cut) line / copy line / paste |
| `u` / Ctrl+R | Undo / redo |
| `/text` Enter, then `n` | Search, then next match |
| `:%s/old/new/g` | Replace throughout the file |

Vim can also run non-interactively, which is handy in scripts:

```
$ printf 'hello world\n' > v.txt
$ vim -es -c '%s/world/vim/' -c 'wq' v.txt
$ cat v.txt
hello vim
```

Run `vimtutor` for a 30-minute interactive lesson. If you never want to see Vim, set `git config --global core.editor "nano"` or your editor of choice (Chapter 5).

## 9.9 AI coding assistants

By late 2026 most editors offer AI assistance: inline completion, chat about the code base, and agents that can edit several files and run commands. Used well, they speed up boilerplate, tests and unfamiliar APIs. Three habits keep them safe:

- **Review every change as if a stranger wrote it.** Generated code can look right and be subtly wrong. Your tests, linters and the review steps in Chapter 8 apply in full.
- **Keep changes small and committed**, so you can see exactly what an assistant changed and revert it with Git.
- **Mind secrets and licences.** Know what code and data your tool sends to its provider, and follow your organisation's policy.

The AI library in this collection, especially the volume on building AI systems and the one on AI agents, covers how these tools work.

## Exercises

1. Learn ten keyboard shortcuts in your editor for actions you use daily: open file, find in project, go to definition, rename symbol, toggle terminal, comment line. Use only the keyboard for one hour.
2. Configure format on save for one language. Introduce bad formatting, save, and check that it is fixed.
3. Run Ruff (or your language's linter) on an existing project. Fix or explain every warning.
4. Add an `.editorconfig` to a project and open a file in two different editors to confirm both obey it.
5. Install pre-commit in a test repository with the trailing-whitespace hook. Try to commit a file with trailing spaces and watch the hook fix it.
6. Complete `vimtutor`. Then edit a file over SSH or in a container using only Vim.
