# Chapter 14: Continuous integration, GitHub Actions and Pages


Continuous integration (CI) means every change is automatically built and tested the moment it is pushed, on a clean machine, before it can merge. It turns "I think it works" into a green tick that everyone can see. Continuous delivery (CD) extends the same automation to packaging, releasing and deploying.

## 14.1 What CI gives you

- **A clean-machine test.** CI starts from nothing each time, so it catches files you forgot to commit and setup steps that exist only on your laptop.
- **Every platform.** One push can test on Linux, macOS and Windows and on several language versions.
- **A gate on `main`.** With branch protection (Chapter 8), a pull request cannot merge until CI passes.
- **Checks humans skip.** Linters, formatters, type checkers and security scanners run every time, even when someone used `git commit --no-verify`.
- **Repeatable releases.** Building and publishing from CI means every release is made the same way, from a known commit.

GitHub Actions is built into GitHub and free for public repositories, with a monthly allowance of minutes for private ones. GitLab CI/CD, CircleCI, Jenkins, Buildkite and Azure Pipelines use the same ideas with different file formats.

## 14.2 Anatomy of a GitHub Actions workflow

A **workflow** is a YAML file in `.github/workflows/`. GitHub runs it when one of its trigger events happens.

| Concept | Meaning |
| --- | --- |
| Event (`on:`) | What starts the workflow: `push`, `pull_request`, `schedule` (cron), `workflow_dispatch` (a manual button), a tag, a release |
| Job | A set of steps that run on one machine. Jobs run in parallel unless one `needs` another |
| Runner (`runs-on:`) | The machine: GitHub-hosted `ubuntu-latest`, `macos-latest`, `windows-latest`, or your own self-hosted runner |
| Step | One shell command (`run:`) or one reusable action (`uses:`) |
| Action | A packaged, reusable step, such as `actions/checkout` to fetch the code |
| Matrix | Run the same job across combinations of values, such as operating systems and versions |
| Secrets and `GITHUB_TOKEN` | Encrypted values for credentials. `GITHUB_TOKEN` is created per run with only the permissions you grant |

The full syntax is in the [workflow syntax reference](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

## 14.3 A CI workflow for a Python project

This is the CI workflow of the capstone project in Chapter 15, `.github/workflows/ci.yml`:

```
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ["3.13", "3.14"]
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
        with:
          python-version: ${{ matrix.python-version }}
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest -q

  image:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
      - run: uv build
      - run: docker build -t tally:ci .
      - run: docker run --rm tally:ci --version
```

Reading it top to bottom:

1. It runs on every push to `main` and on every pull request.
2. `permissions: contents: read` gives the automatic token read-only access. Grant more only where a job needs it.
3. The `test` job expands into six jobs: three operating systems times two Python versions. `fail-fast: false` lets all six finish, so you see every failure, not just the first.
4. `uv sync --locked` fails if `uv.lock` is out of date with `pyproject.toml`, so CI catches a forgotten lock update (Chapter 11).
5. The `image` job runs only after all tests pass (`needs: test`), and proves the container builds and starts (Chapter 13).

Every `run:` command is exactly what a developer runs locally. That is deliberate: when CI fails, you reproduce it with the same command on your own machine. Many projects go one step further and have CI call `make check` directly (Chapter 12).

**Testing status of this chapter.** Workflows run only on GitHub, so none of the workflows in this chapter were executed on GitHub's runners (**not run**). Instead: each workflow was checked with [actionlint](https://github.com/rhysd/actionlint) 1.7.12, a static checker for workflow files, which reported no problems; every shell command inside them was run locally; the action versions (`@v7` and so on) were confirmed to exist as release tags in December 2026; and the documentation build in Section 14.7 was run locally with MkDocs 1.6.1.

## 14.4 Speed: caching and artifacts

CI time is developer waiting time. Three habits keep pipelines fast:

| Technique | How |
| --- | --- |
| Cache dependencies | `astral-sh/setup-uv` and `actions/setup-node` have built-in caching options; `actions/cache` caches any folder, keyed on a hash of the lock file |
| Run independent jobs in parallel | Split lint, tests and builds into separate jobs; only add `needs` where order matters |
| Run only what changed | Path filters such as `on: push: paths: ["src/**"]`, or skipping docs-only changes |

**Artifacts** pass files between jobs or keep them after a run, such as test reports, coverage data or built packages: `actions/upload-artifact` and `actions/download-artifact`.

## 14.5 Workflow security

A workflow runs code with access to your repository and secrets, so treat it like production code.

1. **Least privilege.** Set `permissions:` at the top to read-only and widen per job.
2. **Never put untrusted input straight into a script.** Issue titles, branch names and pull request text are written by outsiders. `${{ ... }}` is pasted into the script before the shell sees it, so a crafted title can run commands. actionlint catches this:

```
$ actionlint bad.yml
bad.yml:6:23: "github.event.pull_request.title" is potentially untrusted. avoid
using it directly in inline scripts. instead, pass it through an environment
variable. ...
  |
6 |       - run: echo ${{ github.event.pull_request.title }}
```

The fix is to pass it through an environment variable, which the shell treats as data:

```
      - env:
          TITLE: ${{ github.event.pull_request.title }}
        run: echo "$TITLE"
```

3. **Pin third-party actions.** A tag like `@v7` can be moved by the action's owner. For actions outside GitHub's own organisations, pin to a full commit SHA with the version in a comment (`uses: owner/action@<40-char-sha> # v2.1.0`) and let Dependabot update it.
4. **Keep secrets in GitHub's secret store**, never in the workflow file. They are masked in logs, but a script can still leak them, so expose them only to the steps that need them.
5. **Prefer short-lived credentials.** OpenID Connect (`id-token: write`) lets a workflow prove its identity to a cloud provider or to the Python Package Index without storing any long-lived token. PyPI calls this [trusted publishing](https://docs.pypi.org/trusted-publishers/).
6. **Be careful with `pull_request_target`.** It runs with write permissions in the context of the base repository, even for pull requests from forks. Never check out and run a fork's code in it.

## 14.6 Releasing from a tag

The capstone's release workflow runs when a version tag is pushed (Chapter 8). It tests, builds the Python package, pushes a container image to GitHub Container Registry, and creates a GitHub release with the files attached:

```
name: Release

on:
  push:
    tags: ["v*"]

permissions:
  contents: write   # create the GitHub release
  packages: write   # push to GitHub Container Registry

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
      - run: uv sync --locked
      - run: uv run pytest -q
      - run: uv build

      - name: Log in to GitHub Container Registry
        uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push the image
        run: |
          image="ghcr.io/${GITHUB_REPOSITORY,,}:${GITHUB_REF_NAME}"
          docker build -t "$image" .
          docker push "$image"

      - name: Create the GitHub release
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh release create "$GITHUB_REF_NAME" dist/* --generate-notes
```

`${GITHUB_REPOSITORY,,}` is bash's lower-casing expansion, needed because image names must be lower case while GitHub owner names may not be. Run locally with sample values, it gives `ghcr.io/ada/tally:v0.1.0` for a repository named `Ada/Tally` and the tag `v0.1.0`. Releasing then takes two commands on a developer's machine:

```
$ git tag -a v0.2.0 -m "Release 0.2.0"
$ git push origin v0.2.0
```

## 14.7 Publishing a website with GitHub Pages

**GitHub Pages** hosts a static website (HTML, CSS, JavaScript) directly from a repository, free for public repositories, at `https://<owner>.github.io/<repo>/`. It suits documentation, project sites, portfolios and books. This library's own website is built and deployed with this exact approach.

Choose the source under the repository's Settings, Pages:

| Source | How it works | Use when |
| --- | --- | --- |
| Deploy from a branch | GitHub serves the files in a branch (often `gh-pages`, or `/docs` on `main`) | Plain HTML, or Jekyll sites GitHub builds for you |
| GitHub Actions | Your workflow builds the site and deploys the result | Any static site generator: MkDocs, Sphinx, Hugo, Astro, Docusaurus |

The capstone documents itself with [MkDocs](https://www.mkdocs.org/) and the Material theme. Two small files define the site:

```
# mkdocs.yml
site_name: tally
theme:
  name: material
nav:
  - Home: index.md
```

`docs/index.md` holds the page in Markdown. The workflow builds the site and deploys it:

```
name: Docs

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v7
      - run: uvx --with mkdocs-material mkdocs build --strict
      - uses: actions/upload-pages-artifact@v5
        with:
          path: site

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
```

The build step was run locally:

```
$ uvx --with mkdocs-material mkdocs build --strict
INFO    -  Cleaning site directory
INFO    -  Building documentation to directory: /home/user/lab/ch15/tally/site
INFO    -  Documentation built in 0.28 seconds
```

`--strict` turns warnings, such as a broken internal link, into errors, so a broken site fails CI instead of being published. `uvx` runs a tool in a temporary environment without installing it. The `concurrency` group stops two deployments from racing. To switch it on, set Settings, Pages, Source to "GitHub Actions". On a free plan, Pages requires a public repository, and anything you publish there is visible to everyone ([GitHub Docs: What is GitHub Pages?](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)).

## 14.8 From CI to continuous deployment

Once tests and builds are automatic, deployment can be too. A typical progression:

1. **CI**: every push is built and tested.
2. **Continuous delivery**: every merge to `main` produces a release-ready artifact, such as a container image, and deploying it is one button.
3. **Continuous deployment**: every merge that passes all checks goes to production automatically, often first to a staging environment, then gradually to all users.

GitHub **environments** (like `github-pages` above) add protection rules to deployments: required reviewers, wait timers and environment-specific secrets. Pair automatic deployment with monitoring and a fast rollback, so that a bad release is a minor event rather than an outage.

## Exercises

1. Add the CI workflow from Section 14.3 to a project of yours on GitHub. Push a commit that breaks a test, watch the run fail, read the log, and fix it.
2. Install actionlint and run it on every workflow in a repository you use. Fix or explain each finding.
3. Add a matrix entry for an older Python version that your code does not support. What happens? Use `exclude:` to remove one combination.
4. Write a workflow that runs `shellcheck` on every `.sh` file in a repository on each pull request.
5. Publish a one-page site with GitHub Pages using MkDocs, Sphinx or plain HTML. Break an internal link and confirm `--strict` fails the build.
6. Rewrite one workflow step that uses `${{ github.event... }}` inside `run:` so that it passes the value through `env:` instead, and explain why that is safer.
