# Chapter 8: Collaborating on GitHub


A remote repository is a copy of your project on a server that everyone on the team pushes to and fetches from. GitHub is the largest host. GitLab, Bitbucket, Codeberg and self-hosted Forgejo or Gitea work the same way at the Git level, with different names for some features (GitLab says "merge request" where GitHub says "pull request").

## 8.1 Remotes, push and fetch

A **remote** is a named URL. `git clone` creates one called `origin` automatically. Four commands move commits between your clone and a remote:

| Command | Direction | Effect |
| --- | --- | --- |
| `git fetch` | Remote to you | Download new commits and update `origin/*` branches. Your own branches do not change |
| `git pull` | Remote to you | `fetch`, then merge (or rebase) into your current branch |
| `git push` | You to remote | Upload your commits and move the remote branch |
| `git clone <url>` | Remote to you | Copy a whole repository and set up `origin` |

`origin/main` is a **remote-tracking branch**: your clone's memory of where `main` was on the server the last time you fetched. It is read-only from your side.

All the commands in this section were run against a local "server" made with `git init --bare server.git`, which behaves exactly like a GitHub remote without the network. Two clones, `alice` and `bob`, play two developers.

```
$ git clone server.git alice && cd alice
$ # ...create README.md and commit...
$ git push -u origin main
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
$ git remote -v
origin	/home/user/lab/ch8/server.git (fetch)
origin	/home/user/lab/ch8/server.git (push)
```

`-u` (short for `--set-upstream`) links your local `main` to `origin/main`, so later a bare `git push` or `git pull` knows where to go, and `git status` can tell you if you are ahead or behind.

## 8.2 When the remote has moved on

Alice and Bob both commit to `main`. Alice pushes first. Bob's push is then rejected, because accepting it would throw away Alice's commit:

```
$ git push
To /home/user/lab/ch8/server.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/home/user/lab/ch8/server.git'
hint: Updates were rejected because the remote contains work that you do not
...
$ git pull --rebase
Successfully rebased and updated refs/heads/main.
$ git log --oneline --graph
* c602805 Bob adds a file
* 9d9f64a Alice adds a file
* b9ec5ce Start project
$ git push
```

`git pull --rebase` fetched Alice's commit and replayed Bob's on top, giving a straight history. Plain `git pull` would have created a merge commit instead. Choose a default once:

```
$ git config --global pull.rebase true     # or false for merge
```

Rebasing here is safe because Bob's commit had never been pushed (Chapter 7's rule).

## 8.3 Authenticating to GitHub

GitHub does not accept your account password for Git operations. Use one of these (**not run**: they need a GitHub account):

| Method | Setup |
| --- | --- |
| GitHub CLI (easiest) | `gh auth login`, then choose HTTPS. It stores a token and configures Git for you |
| SSH key | `ssh-keygen -t ed25519 -C "you@example.com"`, add the `.pub` file in GitHub's settings under SSH keys, then use `git@github.com:owner/repo.git` URLs |
| Personal access token | Create a fine-grained token in settings and use it as the password for HTTPS. Git Credential Manager (bundled with Git for Windows) can store it |

GitHub's guide to [connecting with SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh) covers each step. Keep private keys private (`chmod 600`, Chapter 2), protect them with a passphrase, and never commit them. Turn on two-factor authentication for your GitHub account.

## 8.4 The pull request workflow

The **pull request** (PR) is how most teams and almost all open-source projects review and merge changes. It is GitHub flow from Chapter 6 in practice:

```
  1. branch      2. commit and push      3. open PR       4. review + CI      5. merge
  main ──┬──────────────────────────────────────────────────────────────────►●──►
         │                                                                   ▲
         └─► fix/readme ──●──●── push ──► PR #12 ──► comments, fixes, ✓ ────┘
```

With the GitHub CLI (**not run**: needs an account and network):

```
$ git switch -c fix/readme
$ # ...edit, commit...
$ git push -u origin fix/readme
$ gh pr create --title "Explain how to run" --body "Adds run instructions. Closes #11."
$ gh pr status                  # PRs involving you
$ gh pr checks                  # CI results for this branch's PR
$ gh pr merge --squash --delete-branch
```

The same steps work entirely in the browser: after you push a branch, GitHub offers a "Compare & pull request" button.

**A good pull request** is small (a few hundred changed lines at most), does one thing, and explains itself:

- **What and why** in the description, with a link to the issue it addresses. Writing `Closes #11` closes that issue automatically when the PR merges.
- **How it was tested**, and screenshots for visual changes.
- **Draft status** (`gh pr create --draft`) when you want early feedback before it is ready.

## 8.5 Reviewing code

Reviews catch bugs, spread knowledge and keep a code base consistent. On GitHub a reviewer can comment on lines, suggest an exact change the author applies with one click, and finish with **Comment**, **Approve** or **Request changes**.

As a reviewer:

1. Read the description first, then the tests, then the code.
2. Check correctness, clarity and missing tests before style. Leave style to automated formatters and linters.
3. Ask questions rather than issue orders ("What happens if `items` is empty?").
4. Label optional points as such ("nit:") so the author knows what blocks merging.
5. Review promptly. A pull request waiting two days slows the whole team.

As an author, reply to every comment, push fixes as new commits during review (easier to re-review), and squash at merge time. The clean code book in this series covers what to look for in well-designed code.

## 8.6 Forks: contributing to projects you do not own

For open-source projects where you cannot push, you **fork**: GitHub makes a copy of the repository under your account. You push branches to your fork and open pull requests to the original, called **upstream**.

```
$ gh repo fork owner/project --clone       # not run: forks and clones in one step
$ git remote -v                            # origin = your fork, upstream = the original
$ git fetch upstream
$ git rebase upstream/main                 # keep your branch current
```

Read the project's `CONTRIBUTING.md` before you start. It says how to set up, test and format, and what the maintainers will accept.

## 8.7 Issues, projects and discussions

Beyond code, a repository is a coordination space:

| Feature | Use |
| --- | --- |
| Issues | Bug reports and feature requests, with labels, assignees and milestones. Issue templates in `.github/ISSUE_TEMPLATE/` collect the details you need |
| Projects | Boards and tables that track issues and PRs across repositories |
| Discussions | Questions and open-ended conversation that should not clutter issues |
| Wiki | Long-form documentation, though many teams prefer a `docs/` folder in the repository |

From the terminal: `gh issue list`, `gh issue create`, `gh issue view 11`.

## 8.8 Protecting main and keeping the repository safe

Settings that every shared repository should have:

| Setting | Why |
| --- | --- |
| Branch protection or a ruleset on `main` | Require pull requests, at least one approval and passing CI before merging. Block force-pushes and deletion |
| `CODEOWNERS` file | Automatically requests review from the owners of the paths a PR touches |
| Secret scanning and push protection | GitHub detects known token formats and can block a push that contains one. Free for public repositories |
| Dependabot | Opens PRs to update vulnerable or outdated dependencies (Chapter 11) |
| Required signed commits (optional) | Proves commits really came from their stated author |

Rulesets are GitHub's newer, more flexible form of branch protection ([GitHub Docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)).

## 8.9 Tags and releases

A **tag** marks a specific commit permanently, usually a released version. Use **annotated** tags for releases: they store a message, the tagger and a date.

```
$ git tag -a v1.0.0 -m "First release"
$ git push origin v1.0.0            # tags are not pushed by default
$ git tag -n
v1.0.0          First release
$ git describe
v1.0.0
```

`git describe` names the current commit relative to the nearest tag, for example `v1.0.0-3-g946d347` three commits later (the `g` prefixes an abbreviated commit hash), which makes a handy build version string. Most projects number releases with [Semantic Versioning](https://semver.org/): MAJOR.MINOR.PATCH, where a major bump signals breaking changes. A **GitHub release** attaches notes and downloadable files to a tag (`gh release create v1.0.0 --generate-notes`). Chapter 14 automates it.

## 8.10 A clean collaboration routine

The daily loop that keeps a team out of trouble:

```
$ git switch main && git pull           # start from the latest main
$ git switch -c feature/thing           # one branch per change
$ # ...small commits...
$ git fetch && git rebase origin/main   # stay current while working
$ git push -u origin feature/thing      # back up and share
$ gh pr create --fill                   # open the PR; CI runs; ask for review
$ # ...after merge...
$ git switch main && git pull && git branch -d feature/thing
$ git fetch --prune                     # forget remote branches deleted on GitHub
```

## Exercises

1. Recreate the two-developer setup from this chapter with a bare repository and two clones. Produce a rejected push and fix it with `git pull --rebase`.
2. Create a GitHub account if you do not have one, authenticate with `gh auth login`, and create a private repository from an existing local project with `gh repo create --private --source=. --push`.
3. Open a pull request against your own repository, review it yourself in the browser, leave a suggestion, apply it, and squash-merge.
4. Fork a small open-source project, read its `CONTRIBUTING.md`, and make a documentation fix on a branch. You need not open the PR.
5. Turn on a ruleset for `main` in a test repository that requires a pull request. Try to push to `main` directly and read the error.
6. Tag a commit `v0.1.0`, make two more commits, and run `git describe`. Explain each part of the output.
