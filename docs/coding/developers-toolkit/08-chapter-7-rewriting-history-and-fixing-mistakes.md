# Chapter 7: Rewriting history and fixing mistakes


Almost nothing you do in Git is truly lost, because Git keeps old commits for weeks even after you move away from them. This chapter teaches the repair tools, and one rule that keeps them safe: **rewrite only commits you have not shared**. Once others have a commit, fix it with a new commit instead.

## 7.1 Which tool for which mistake

| Situation | Shared already? | Tool |
| --- | --- | --- |
| Typo in the last commit's message, or forgot a file | No | `git commit --amend` |
| Want to undo the last few commits but keep the changes | No | `git reset --soft` or `git reset` |
| Want to throw away the last few commits entirely | No | `git reset --hard` (careful) |
| A pushed commit introduced a bug | Yes | `git revert <commit>` |
| Tidy a messy branch before review | No (or only on your own branch) | `git rebase -i` |
| Bring your branch up to date with `main` | Either | `git rebase main` or `git merge main` |
| Need one commit from another branch | Either | `git cherry-pick <commit>` |
| Deleted a branch or reset too far | Either | `git reflog`, then `git branch` or `git reset` |
| Find which commit introduced a bug | Either | `git bisect` |
| Committed a secret | Yes or no | Revoke the secret first, then rewrite (Section 7.9) |

## 7.2 Amending the last commit

`git commit --amend` replaces the last commit with a new one that includes whatever is staged, and lets you change the message.

```
$ echo "c" >> notes.txt
$ git add notes.txt
$ git commit --amend -m "Add b and c"
$ git log --oneline
ab052a2 Add b and c
f55cbb0 Add notes
```

The old commit is replaced, not edited: the new one has a different hash. That is harmless locally and a problem if the old one was already pushed.

## 7.3 Reset: moving a branch backwards

`git reset <commit>` moves the current branch label to another commit. Its three modes differ in what happens to the changes from the commits you step back over:

| Mode | Branch moves | Staging area | Working files |
| --- | --- | --- | --- |
| `--soft` | Yes | Keeps the changes, staged | Unchanged |
| `--mixed` (default) | Yes | Changes unstaged | Unchanged |
| `--hard` | Yes | Reset | **Changes discarded** |

```
$ git commit -qam "Add d"
$ git reset --soft HEAD~1         # undo the commit, keep the change staged
$ git status --short
M  notes.txt
$ git reset                        # unstage it (mixed reset to HEAD)
$ git status --short
 M notes.txt
$ git reset --hard                 # discard the change entirely
$ git status --short
$
```

`HEAD~1` means "one commit before `HEAD`", and `HEAD~3` three before. `HEAD^2` is different: it means the second parent of a merge commit.

**Safety:** `git reset --hard` deletes uncommitted work with no undo. Committed work it moves past is still recoverable through the reflog (Section 7.7), but uncommitted edits are not.

## 7.4 Revert: undoing a shared commit safely

`git revert` creates a new commit that applies the exact opposite of an earlier one. History only moves forward, so it is safe on shared branches.

```
$ git commit -qam "Introduce bug"
$ git revert --no-edit HEAD
[main 85c176f] Revert "Introduce bug"
$ git log --oneline
85c176f Revert "Introduce bug"
6dd96d7 Introduce bug
ab052a2 Add b and c
```

To revert a merge commit, tell Git which parent is the main line: `git revert -m 1 <merge-commit>`.

## 7.5 Rebase: replaying commits on a new base

`git rebase main` takes the commits on your branch that are not on `main` and replays them, one by one, on top of the newest `main`. The result looks as if you had started your work from today's `main`.

```
$ git log --oneline --graph --all          # before
* 07307ec Main moves on
| * fdb39d2 Feature part 2
| * 00932e7 Feature part 1
|/  
* 1476031 Initial
$ git switch feature
$ git rebase main
Successfully rebased and updated refs/heads/feature.
$ git log --oneline --graph --all          # after
* 572a989 Feature part 2
* ef8aebb Feature part 1
* 07307ec Main moves on
* 1476031 Initial
```

Look at the hashes. `Feature part 1` was `00932e7` and is now `ef8aebb`. Rebasing creates **new** commits with the same changes and throws the old ones away. That is why the rule at the top of this chapter matters: if a teammate had built on `00932e7`, their history and yours now disagree.

If a replayed commit conflicts, Git stops. Resolve the conflict as in Chapter 6, then `git add` the file and run `git rebase --continue`. `git rebase --abort` returns everything to how it was before you started.

**Merge or rebase to update a branch?** Both are correct. Merging preserves exactly what happened and never rewrites anything. Rebasing gives a straight, easy-to-read history. A common team rule is: rebase your own unshared branch onto `main` freely; never rebase `main` or any branch others are using.

## 7.6 Interactive rebase: editing a series of commits

`git rebase -i <base>` opens an editable to-do list of the commits after `<base>`:

```
pick b43d670 Feature part 1
pick f6e4b1b Feature part 2

# Rebase 07307ec..f6e4b1b onto 07307ec (2 commands)
```

Change the word in front of each line, reorder lines, or delete them, then save and close.

| Command | Effect |
| --- | --- |
| `pick` | Keep the commit as is |
| `reword` | Keep it but edit the message |
| `edit` | Stop after it so you can change it or split it |
| `squash` | Combine with the previous commit and merge the messages |
| `fixup` | Combine with the previous commit and discard this message |
| `drop` | Remove the commit |

Changing the second `pick` to `squash` and writing a new message turned two commits into one:

```
$ git rebase -i main          # changed line 2 to "squash", message "Add the feature"
$ git log --oneline
adf5349 Add the feature
07307ec Main moves on
1476031 Initial
```

**Fixup commits** make this nearly automatic. When you spot a small mistake in an earlier commit on your branch, commit the correction with `--fixup` pointing at it, and let `--autosquash` fold it in:

```
$ git commit --fixup=<commit-to-fix>
$ git log --oneline
4585ece fixup! Feature part 1
572a989 Feature part 2
ef8aebb Feature part 1
$ git rebase -i --autosquash main     # the to-do list arrives pre-arranged; just save
$ git log --oneline
f6e4b1b Feature part 2
b43d670 Feature part 1
...
```

Set `git config --global rebase.autoSquash true` to make `--autosquash` the default.

## 7.7 The reflog: Git's safety net

Every time `HEAD` moves (a commit, switch, reset, rebase or merge), Git writes a line to the **reflog**. It is local to your clone and kept for 90 days by default. Here a branch with an unmerged commit was force-deleted, then rescued:

```
$ git branch -D experiment
Deleted branch experiment (was 257cfd4).
$ git reflog
85c176f HEAD@{0}: checkout: moving from experiment to main
257cfd4 HEAD@{1}: commit: Experimental e
85c176f HEAD@{2}: checkout: moving from main to experiment
85c176f HEAD@{3}: revert: Revert "Introduce bug"
$ git branch experiment 257cfd4
$ git log --oneline -1 experiment
257cfd4 Experimental e
```

The same technique undoes a bad reset or rebase: find the line from before it and run `git reset --hard HEAD@{n}`. When something goes wrong in Git, stop, run `git reflog`, and read before typing anything else.

## 7.8 Cherry-pick and bisect

**Cherry-pick** copies one commit from anywhere onto the current branch, as a new commit. It is the standard way to bring a bug fix from `main` to a release branch.

```
$ git switch main
$ git cherry-pick feature
[main ff67b15] Add the feature
```

**Bisect** finds the commit that introduced a bug by binary search. You name one good and one bad commit, and Git checks out the midpoint for you to test, halving the range each time. Twelve commits need about four tests, and a thousand need about ten. Better still, give it a script that exits 0 for good and non-zero for bad, and it runs unattended.

Here a 12-commit history has a broken `add()` function somewhere, and `test_calc.py` asserts that `add(2, 3) == 5`:

```
$ git bisect start HEAD HEAD~11        # bad, then good
$ git bisect run python3 -B test_calc.py
Bisecting: 5 revisions left to test after this (roughly 3 steps)
[f3e5f08...] Revision 6
running 'python3' '-B' 'test_calc.py'
ok
Bisecting: 2 revisions left to test after this (roughly 2 steps)
[f2e9b8b...] Revision 9
running 'python3' '-B' 'test_calc.py'
...
2f39094f011b94b7457ea53b467f3e7615028432 is the first bad commit
    Revision 8
$ git bisect reset                     # return to where you started
```

A real lesson from testing this example: the first run without `-B` reported the wrong commit. Python caches compiled modules in `__pycache__`, and because `git bisect` swaps files faster than the cache's timestamp check can notice, a stale cached `calc` module was used. `python3 -B` disables writing the cache. When a bisect result looks wrong, suspect build artefacts left over from another commit, and clean them in the test script (`git clean -fdx` removes everything untracked, so use it with care).

## 7.9 Removing a secret from history

If you commit a password, key or token, do these steps in this order:

1. **Revoke or rotate the secret immediately.** Assume it is already copied. Bots scan public repositories for keys within minutes. Rewriting history does not un-leak anything.
2. If the commit was never pushed, remove it with `git reset` or an interactive rebase.
3. If it was pushed, rewrite history with [git filter-repo](https://github.com/newren/git-filter-repo), which the Git project recommends over the older `git filter-branch`. For example `git filter-repo --path config/secrets.yml --invert-paths` removes a file from every commit (**not run**: it rewrites a whole repository). Then force-push and ask every collaborator to re-clone.
4. Prevent a repeat with `.gitignore`, a pre-commit secret scanner, and GitHub's push protection (Chapter 8).

## 7.10 Force-pushing safely

After rewriting commits that you have already pushed to your own branch, a normal push is rejected because the remote branch is no longer an ancestor of yours. Use:

```
$ git push --force-with-lease       # not run: needs a remote
```

`--force-with-lease` overwrites the remote branch only if it still points where your clone last saw it, so you cannot silently destroy a commit a colleague pushed in the meantime. Plain `--force` has no such check. Never force-push to `main` or any shared branch. Protect those branches on GitHub so nobody can (Chapter 8).

## Exercises

1. Make a commit, then amend it twice: once to fix the message and once to add a forgotten file. Compare the hashes with `git reflog`.
2. Make three commits. Use `git reset --soft HEAD~3` and recommit them as one. Then do it again with `git rebase -i` and `squash`. Which did you prefer?
3. Make a "bad" commit (do not push it), revert it, and look at the revert's diff with `git show`.
4. Create a branch with two commits, delete it with `git branch -D`, and recover it from the reflog.
5. Create a branch that diverges from `main`, then integrate it once with `git merge main` and once (on a copy) with `git rebase main`. Draw both resulting graphs.
6. Write a 20-commit history where one commit breaks a test, and find it with `git bisect run`. Then reproduce the stale-cache trap from Section 7.8 by removing `-B`.
