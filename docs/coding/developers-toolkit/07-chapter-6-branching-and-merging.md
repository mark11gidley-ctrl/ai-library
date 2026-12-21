# Chapter 6: Branching and merging


A branch lets you develop a change in isolation and combine it with the main line when it is ready. In Git a branch is just a movable label on a commit, so creating one is instant. Use them freely: one branch per feature, fix or experiment.

## 6.1 Branches are pointers

After the commits in Chapter 5, the picture looks like this. `main` is a label pointing at the newest commit, and `HEAD` says which branch you are on.

```
            HEAD
             │
             ▼
            main
             │
             ▼
  A ◄─────── B
```

`git switch -c feature/tax` creates a new label at the same commit and moves `HEAD` to it. When you commit, only the label `HEAD` points to moves forward. `main` stays where it was.

```
  A ◄── B ◄── C     ◄── feature/tax ◄── HEAD
        ▲
        └── main
```

## 6.2 Creating and switching

| Command | Effect |
| --- | --- |
| `git branch` | List local branches; `*` marks the current one |
| `git branch -v` | Also show each branch's latest commit |
| `git switch -c <name>` | Create a branch here and switch to it |
| `git switch <name>` | Switch to an existing branch |
| `git switch -` | Switch back to the previous branch |
| `git branch -d <name>` | Delete a branch that has been merged |
| `git branch -D <name>` | Force-delete an unmerged branch (its commits become unreachable) |
| `git branch -m <old> <new>` | Rename a branch |

Switching changes the files in your working tree to match the branch. If you have uncommitted changes that would be overwritten, Git refuses. Commit or stash them first (Section 5.9).

Name branches by purpose, with a prefix your team agrees on: `feature/tax`, `fix/login-timeout`, `docs/install-guide`.

## 6.3 A fast-forward merge

The examples use a small `pricing.py` module, run with Git 2.43. Starting from one commit on `main`:

```
$ git switch -c feature/tax
Switched to a new branch 'feature/tax'
$ # ...add a with_tax() function to pricing.py...
$ git commit -qam "Add with_tax"
$ git switch main
Switched to branch 'main'
$ git merge feature/tax
Updating 227d85a..58ba59c
Fast-forward
 pricing.py | 3 +++
 1 file changed, 3 insertions(+)
$ git branch -d feature/tax
Deleted branch feature/tax (was 58ba59c).
```

`main` had not moved since the branch started, so Git simply slid the `main` label forward. That is a **fast-forward**: no new commit is created and history stays a straight line.

## 6.4 A three-way merge

Usually `main` moves on while you work. Here one commit lands on `main` while `feature/discount` gets another:

```
$ git switch -qc feature/discount
$ # ...change price() so it never returns a negative number...
$ git commit -qam "Never return a negative price"
$ git switch -q main
$ # ...add version.py...
$ git commit -qm "Add version"
$ git merge --no-edit feature/discount
Merge made by the 'ort' strategy.
 pricing.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git log --oneline --graph --all
*   8e4f6fe Merge branch 'feature/discount'
|\  
| * 91c7695 Never return a negative price
* | 4d7427a Add version
|/  
* 58ba59c Add with_tax
* 227d85a Add pricing module
```

Git found the **merge base**, the last commit both branches share (`58ba59c`), compared each side with it, and combined the two sets of changes. Because they touched different lines, it could do this automatically and record a **merge commit** with two parents. `ort` is Git's default merge strategy since version 2.34.

## 6.5 Resolving a conflict

When both sides change the same lines differently, Git cannot choose and stops with a **conflict**. Here `main` sets the default tax rate to 21% and a branch sets it to 25%:

```
$ git merge feature/rate-25
Auto-merging pricing.py
CONFLICT (content): Merge conflict in pricing.py
Automatic merge failed; fix conflicts and then commit the result.
$ git status --short
UU pricing.py
$ cat pricing.py
def price(amount):
    return round(max(amount, 0), 2)

<<<<<<< HEAD
def with_tax(amount, rate=0.21):
=======
def with_tax(amount, rate=0.25):
>>>>>>> feature/rate-25
    return price(amount * (1 + rate))
```

`UU` means "unmerged, both modified". Between `<<<<<<<` and `=======` is your side (`HEAD`, the branch you are on). Between `=======` and `>>>>>>>` is the incoming branch. The lines outside the markers merged cleanly.

To resolve: edit the file to the correct final content, remove every marker, test, then stage and commit.

```
$ # ...edit pricing.py to keep rate=0.21 and delete the markers...
$ git add pricing.py
$ git commit --no-edit
$ python3 -c "import pricing; print(pricing.with_tax(100))"
121.0
```

The right answer is a decision, not a mechanical choice. Sometimes it is one side, sometimes both, sometimes new code. Talk to the author of the other change when you are not sure what they intended.

**See the original too.** Set this once and conflicts also show the merge base, so you can see what each side changed from:

```
$ git config --global merge.conflictStyle zdiff3
```

The same kind of conflict then looks like this. The section after `|||||||` is the common ancestor, which makes it obvious that one side changed 0.21 to 0.4 and the other to 0.3:

```
<<<<<<< HEAD
def with_tax(amount, rate=0.4):
||||||| f9664fa
def with_tax(amount, rate=0.21):
=======
def with_tax(amount, rate=0.3):
>>>>>>> x
```

| When resolving | Command |
| --- | --- |
| Give up and return to before the merge | `git merge --abort` |
| Take your side for a whole file | `git checkout --ours <file>` |
| Take their side for a whole file | `git checkout --theirs <file>` |
| Use a visual merge tool | `git mergetool` (configure with `merge.tool`) |
| List files still in conflict | `git diff --name-only --diff-filter=U` |

VS Code, JetBrains IDEs and most Git GUIs show conflicts with buttons to accept either side or both (Chapter 9). **Safety:** search the whole project for `<<<<<<<` before committing a resolution. Committed conflict markers are a common and embarrassing bug.

## 6.6 How to avoid painful conflicts

- **Merge small and often.** A branch that lives for a day rarely conflicts. One that lives for a month always does.
- **Bring `main` into long branches regularly** with `git merge main` (or rebase, Chapter 7), so conflicts arrive in small pieces.
- **Keep formatting automatic.** When everyone runs the same formatter, whitespace and style never conflict (Chapter 9).
- **Separate moves from edits.** Rename or move a file in one commit and change it in the next, so Git can track the rename.

## 6.7 Branching strategies

A team needs to agree how branches flow. Three common models:

| Model | How it works | Good for |
| --- | --- | --- |
| Trunk-based development | Everyone merges small changes to `main` at least daily. Unfinished features hide behind feature flags | Teams with strong automated tests and continuous deployment |
| GitHub flow | `main` is always deployable. Each change is a short-lived branch merged through a reviewed pull request | Most web and open-source projects. The default in this book |
| Git flow | Long-lived `develop` and `main`, plus `feature/`, `release/` and `hotfix/` branches | Software shipped in numbered versions with parallel maintenance |

Git flow was popular in the 2010s. Its own author, Vincent Driessen, added a note in 2020 recommending simpler workflows such as GitHub flow for continuously delivered software ([nvie.com](https://nvie.com/posts/a-successful-git-branching-model/)). Start with GitHub flow and add structure only when you need it. Chapter 8 shows the pull request side of this workflow.

## 6.8 Merge commit, squash or rebase?

When a branch is finished, there are three ways to bring it into `main`. GitHub offers all three as buttons on a pull request.

| Method | Resulting history | Trade-off |
| --- | --- | --- |
| Merge commit (`git merge --no-ff`) | All branch commits plus a merge commit | Complete record of what happened, but the graph gets busy |
| Squash (`git merge --squash`, then commit) | One new commit on `main` containing the whole branch | Clean linear history; individual branch commits are lost from `main` |
| Rebase then fast-forward | Branch commits replayed on top of `main`, no merge commit | Linear history with every commit kept; needs care (Chapter 7) |

Pick one per project and use it consistently. Squash merging is a popular default for pull requests because each change lands as one tidy, revertable commit.

## 6.9 Working on two branches at once: worktrees

Switching branches swaps your files, which is disruptive when you are mid-change and an urgent fix arrives. A **worktree** checks out a second branch in a separate folder, sharing the same repository:

```
$ git worktree add ../shop-hotfix -b hotfix
$ git worktree list
/home/user/lab/ch6/shop         6f323fe [main]
/home/user/lab/ch6/shop-hotfix  6f323fe [hotfix]
$ git worktree remove ../shop-hotfix      # when finished
```

Each branch can be checked out in only one worktree at a time. Git refuses to switch to `hotfix` in the main folder while it is checked out in `shop-hotfix`.

## Exercises

1. Create a branch, make two commits, switch back to `main` and merge it. Was it a fast-forward? Why?
2. Recreate the three-way merge in Section 6.4 and draw the resulting graph by hand before checking it with `git log --oneline --graph --all`.
3. Deliberately create a conflict in a two-line file. Resolve it once by keeping both changes and once with `git merge --abort`.
4. Turn on `merge.conflictStyle zdiff3` and create another conflict. Explain what the middle section tells you.
5. Try `git merge --squash` on a branch with three commits. How many commits appear on `main`, and what happens when you run `git branch -d` on the branch afterwards?
6. Write a one-paragraph branching policy for a three-person team that deploys a website several times a day.
