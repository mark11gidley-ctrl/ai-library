# Chapter 5: Git fundamentals


Git records snapshots of your project so that you can see what changed, when and why, return to any earlier state, and work on several ideas at once. It is the single most important tool in this book. Every later chapter assumes your work is in a Git repository.

## 5.1 What version control gives you

Without version control, projects collect folders named `final`, `final2` and `final-really`. With Git you get:

- **History.** Every saved state, with who made it and a message saying why.
- **Safety.** You can undo almost anything, and experiments cost nothing.
- **Parallel work.** Branches let several features, or several people, move forward at once (Chapter 6).
- **Collaboration.** A shared copy on a server such as GitHub lets a team review and combine work (Chapter 8).

Git is **distributed**: every clone holds the full history, so you can commit, branch and browse history offline. It was created by Linus Torvalds in 2005 for Linux kernel development, and the free book [*Pro Git*](https://git-scm.com/book/en/v2) by Scott Chacon and Ben Straub is the best long-form reference after this chapter.

## 5.2 Install and configure

| System | Install |
| --- | --- |
| Linux (Debian, Ubuntu) | `sudo apt install git` |
| macOS | `xcode-select --install` or `brew install git` |
| Windows | Git for Windows from [git-scm.com](https://git-scm.com/downloads), or `winget install --id Git.Git -e`. It includes Git Bash |

Tell Git who you are, once per machine. This information is stamped on every commit:

```
$ git config --global user.name "Ada Lovelace"
$ git config --global user.email "ada@example.com"
$ git config --global init.defaultBranch main
$ git config --global core.editor "code --wait"     # or nano, vim
$ git config --list --show-origin                   # see everything and where it was set
```

Settings live in three places: `--system` for the machine, `--global` for your user (in `~/.gitconfig`), and `--local` for one repository (in `.git/config`). The more specific one wins.

## 5.3 The three areas

Git's central idea is that a change moves through three places before it is safely in history.

```
 working tree           staging area (index)         repository (.git)
 your files on disk ──► what will go in the ──►      committed snapshots,
                  git add    next commit      git commit   permanent history
       ◄────────────────────────────────────────────────
                   git restore / git checkout
```

The **staging area** is what makes Git different from a simple "save". It lets you choose exactly which changes go into a commit, so one commit can hold one logical change even if you edited five things at once.

## 5.4 A first repository, step by step

Every command below was run as shown, with Git 2.43.

```
$ git init greeter
Initialized empty Git repository in /home/user/lab/ch5/greeter/.git/
$ cd greeter
$ git status
On branch main

No commits yet

nothing to commit (create/copy files and use "git add" to track)
```

Create two files, `greet.py` and `README.md`:

```
def greet(name):
    return f"Hello, {name}!"

if __name__ == "__main__":
    print(greet("world"))
```

```
$ git status --short          # ?? means untracked: Git sees it but is not tracking it
?? README.md
?? greet.py
$ git add greet.py README.md
$ git status --short          # A means added to the staging area
A  README.md
A  greet.py
$ git commit -m "Add greeter script and README"
[main (root-commit) 65ca2e9] Add greeter script and README
 2 files changed, 6 insertions(+)
 create mode 100644 README.md
 create mode 100644 greet.py
```

`65ca2e9` is the start of the commit's **hash**, a 40-character fingerprint of its contents and history. Yours will differ, because the hash includes your name, email and the time.

Now change `"world"` to `"Git"` in `greet.py` and look at the difference before staging it:

```
$ git diff
diff --git a/greet.py b/greet.py
index 834c649..51dd071 100644
--- a/greet.py
+++ b/greet.py
@@ -2,4 +2,4 @@ def greet(name):
     return f"Hello, {name}!"
 
 if __name__ == "__main__":
-    print(greet("world"))
+    print(greet("Git"))
```

Lines starting `-` were removed and `+` were added. The `@@` line says where in the file the change is.

```
$ git add greet.py
$ git diff --staged --stat     # what is staged, summarised
 greet.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git commit -m "Greet Git instead of the world"
$ git log --oneline --graph --decorate
* fd037cf (HEAD -> main) Greet Git instead of the world
* 65ca2e9 Add greeter script and README
```

`HEAD` is Git's name for "where you are now". Here it points at the branch `main`, which points at the newest commit.

## 5.5 Everyday commands

| Command | What it does |
| --- | --- |
| `git status` (`-s` for short) | What is changed, staged and untracked |
| `git add <file>` | Stage a file's current contents |
| `git add -p` | Stage part of a file, hunk by hunk. Answer `y` or `n` for each change |
| `git commit -m "message"` | Record the staged snapshot |
| `git commit` | Open your editor for a longer message |
| `git diff` | Unstaged changes |
| `git diff --staged` | Staged changes, what the next commit will contain |
| `git log --oneline --graph` | Compact history |
| `git show <commit>` | One commit's message and changes |
| `git restore <file>` | Throw away unstaged changes to a file |
| `git restore --staged <file>` | Unstage a file but keep the changes |
| `git mv old new` / `git rm file` | Rename or delete a tracked file and stage that change |
| `git blame <file>` | Which commit last changed each line |

`git restore` and `git switch` (Chapter 6) arrived in Git 2.23 in 2019 to split up the overloaded `git checkout`. Older tutorials use `git checkout -- <file>` for what `git restore` does now.

**Safety:** `git restore <file>` discards uncommitted changes permanently. Git cannot recover work it never saw. Commit or stash first if in doubt (Section 5.9).

## 5.6 Exploring history

```
$ git log --follow --format='%h %s' -- greet.py    # commits that touched one file
fd037cf Greet Git instead of the world
65ca2e9 Add greeter script and README
$ git blame -s greet.py
^65ca2e9 1) def greet(name):
^65ca2e9 2)     return f"Hello, {name}!"
^65ca2e9 3) 
^65ca2e9 4) if __name__ == "__main__":
fd037cfe 5)     print(greet("Git"))
```

Other useful queries:

| Question | Command |
| --- | --- |
| What changed in the last three commits? | `git log -p -3` |
| Which commits mention "login"? | `git log --grep=login` |
| When did this string appear or disappear? | `git log -S "API_KEY" --oneline` |
| What did the file look like then? | `git show 65ca2e9:greet.py` |
| Who changed what this week? | `git log --since="1 week ago" --format="%an %s"` |

## 5.7 Ignoring files

Some files should never be committed: build output, dependency folders, editor settings, logs and, above all, secrets. List patterns in a `.gitignore` file at the root of the repository, and commit that file.

```
$ printf '__pycache__/\n*.pyc\n.env\n' > .gitignore
$ git status --short             # __pycache__ and .env no longer appear
?? .gitignore
$ git check-ignore -v .env       # which rule ignores this file?
.gitignore:3:.env	.env
```

GitHub maintains starter `.gitignore` files for most languages in the [github/gitignore](https://github.com/github/gitignore) repository.

**Never commit secrets** such as API keys, passwords or private keys. Once pushed, assume they are compromised: deleting the file in a later commit leaves it in history. Revoke and replace the secret first, then clean history if needed (Chapter 7). Keep secrets in environment variables or a `.env` file that is ignored, and see the clean code book in this series for configuration patterns.

## 5.8 Writing good commit messages

A commit message is a note to the future, often to yourself. The widely used convention:

```
Short summary in the imperative, about 50 characters

Wrap the body at about 72 characters. Explain what changed and why,
not how: the diff already shows how. Mention the issue it fixes.

Fixes #42
```

"Add retry to the upload client" reads as an instruction to the code base, matching Git's own messages such as "Merge branch". Make each commit one logical change that leaves the project working. Small, focused commits make review, `git bisect` and reverting far easier (Chapter 7). Some teams also use the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) format (`feat:`, `fix:`, `docs:`) so tools can generate changelogs.

## 5.9 Stashing work in progress

`git stash` puts uncommitted changes on a shelf and gives you a clean working tree, for example to switch tasks urgently.

```
$ git stash push -m "half-done refactor"
Saved working directory and index state On main: half-done refactor
$ git stash list
stash@{0}: On main: half-done refactor
$ git stash pop              # reapply the newest stash and remove it from the shelf
```

## 5.10 How Git stores things

Knowing a little of the internals makes Git's behaviour predictable. A repository is a database of four kinds of **objects**, each named by the hash of its contents:

| Object | Holds |
| --- | --- |
| blob | The contents of one file |
| tree | A folder listing: names, modes and the hashes of blobs and sub-trees |
| commit | A tree hash, parent commit hashes, author, committer, date and message |
| tag | A named, annotated pointer to a commit (Chapter 8) |

You can look at them directly:

```
$ git cat-file -p HEAD
tree 34ff96c9d49ef6a5ef157e4f039d252a498cfd10
parent 65ca2e92de5cda744c6d1deb734de37862b13aa2
author Ada Lovelace <ada@example.com> 1797847500 +0000
committer Ada Lovelace <ada@example.com> 1797847500 +0000
...
$ git ls-tree HEAD
100644 blob c6707f32c62c913afc80f60f8dad4cb89d265e6c	README.md
100644 blob 51dd071241741adc4c2f476bec548a0b28dc3f3e	greet.py
```

Three consequences follow. A commit is a full snapshot, not a list of changes; Git computes diffs when you ask. Changing anything in an old commit changes its hash and every hash after it, which is why rewriting shared history causes trouble (Chapter 7). And a **branch** is nothing more than a small file holding one commit hash, which is why branches in Git are instant and cheap (Chapter 6). Git has used SHA-1 hashes for most of its history. It can also create SHA-256 repositories (`git init --object-format=sha256`), and the Git project has announced plans to make SHA-256 the default in Git 3.0.

## 5.11 Line endings across systems

Windows tools write CRLF line endings and Linux tools expect LF (Chapter 2). Without care, every line of a file shows as changed when a Windows and a Linux developer edit it. Add a `.gitattributes` file to the repository so the rule travels with the project:

```
* text=auto eol=lf
*.bat text eol=crlf
*.png binary
```

`text=auto` lets Git normalise text files to LF in the repository. See the [gitattributes documentation](https://git-scm.com/docs/gitattributes) for details.

## Exercises

1. Configure your name, email and default branch. Run `git config --list --show-origin` and find where each value came from.
2. Create a repository, make three commits that each change one thing, and view them with `git log --oneline --graph`.
3. Edit two unrelated parts of one file. Use `git add -p` to commit them as two separate commits.
4. Make a change, stage it, then unstage it with `git restore --staged`. Make another change and discard it with `git restore`. Explain the difference.
5. Add a `.gitignore` that ignores `*.log` and a `build/` folder. Prove it works with `git status` and `git check-ignore -v`.
6. Use `git cat-file -p` to walk from `HEAD` to its tree to one blob, and print the file's contents from the blob hash alone.
7. Rewrite three commit messages from a project you know, following the conventions in Section 5.8.
