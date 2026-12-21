# Chapter 15: Capstone, a project from zero


This chapter builds one small but complete project, `tally`, a command-line tool that counts the most common words in text files. Along the way it uses every part of the book: the shell, Git, an editor's formatter and linter, tests, a package manager, a build, a container, CI, a release and a documentation site. Every local step below was run as shown on 21 December 2026. The GitHub steps are marked **not run**, for the reasons given in Chapter 14.

The finished repository has this shape:

```
tally/
├── .github/workflows/
│   ├── ci.yml            # lint, test on 3 OSes x 2 Pythons, build the image (Ch 14)
│   ├── release.yml       # on a v* tag: package, image to ghcr.io, GitHub release (Ch 14)
│   └── pages.yml         # build and publish the docs site (Ch 14)
├── docs/index.md         # documentation source (Ch 14)
├── src/tally/__init__.py # the program
├── tests/test_tally.py   # pytest tests (Ch 10)
├── .dockerignore  Dockerfile           # container (Ch 13)
├── .gitignore  .python-version         # Git and uv (Ch 5, 11)
├── Makefile                            # one-command tasks (Ch 12)
├── mkdocs.yml  README.md
├── pyproject.toml  uv.lock             # metadata, dependencies, lock (Ch 11)
```

## 15.1 Create the project

```
$ uv init --package --vcs git tally
$ cd tally
$ git config user.email ada@example.com      # if not set globally (Ch 5)
```

`--package` creates the `src/` layout and a `tally` command entry point (Chapter 12). `--vcs git` runs `git init` and writes a Python `.gitignore`. Set a real description in `pyproject.toml` and add the development tools:

```
$ uv add --dev pytest ruff
```

Configure Ruff in `pyproject.toml` with a few extra rule sets beyond the defaults (import sorting, likely bugs and modern syntax):

```
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

## 15.2 Write the code

`src/tally/__init__.py`, in its final form:

```
"""tally: count the most common words in text files."""

import argparse
import re
import sys
from collections import Counter
from collections.abc import Iterable

__version__ = "0.2.0"

WORD = re.compile(r"[a-z']+")


def count_words(lines: Iterable[str], min_length: int = 1) -> Counter[str]:
    """Count lower-cased words of at least min_length letters across lines of text."""
    counts: Counter[str] = Counter()
    for line in lines:
        counts.update(w for w in WORD.findall(line.lower()) if len(w) >= min_length)
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tally", description=__doc__)
    parser.add_argument("files", nargs="*", help="files to read (default: stdin)")
    parser.add_argument("-n", "--top", type=int, default=10, help="how many words to show")
    parser.add_argument(
        "-m", "--min-length", type=int, default=1, help="ignore words shorter than this"
    )
    parser.add_argument("--version", action="version", version=f"tally {__version__}")
    args = parser.parse_args(argv)

    counts: Counter[str] = Counter()
    if not args.files:
        counts = count_words(sys.stdin, args.min_length)
    for name in args.files:
        try:
            with open(name, encoding="utf-8") as f:
                counts += count_words(f, args.min_length)
        except OSError as err:
            print(f"tally: {err}", file=sys.stderr)
            return 1

    for word, n in counts.most_common(args.top):
        print(f"{n:>6}  {word}")
    return 0
```

It follows the conventions of a good command-line tool from Part I: it reads files or standard input, so it works in pipelines; it writes results to stdout and errors to stderr; and it returns exit status 0 or 1 (Chapters 1 and 3). The design ideas, such as keeping the pure counting logic separate from input and output so it is easy to test, are covered in depth by the clean code book in this series.

## 15.3 Test it

`tests/test_tally.py`:

```
from tally import count_words, main


def test_counts_are_case_insensitive():
    counts = count_words(["The cat", "the CAT sat"])
    assert counts["the"] == 2
    assert counts["cat"] == 2
    assert counts["sat"] == 1


def test_main_prints_top_words(tmp_path, capsys):
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be\n", encoding="utf-8")
    assert main([str(sample), "--top", "2"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == ["     2  to", "     2  be"]


def test_missing_file_returns_error(capsys):
    assert main(["does-not-exist.txt"]) == 1
    assert "does-not-exist.txt" in capsys.readouterr().err


def test_min_length_skips_short_words():
    counts = count_words(["a cat and a dog"], min_length=3)
    assert "a" not in counts
    assert counts["cat"] == 1
```

`tmp_path` and `capsys` are pytest fixtures: a fresh temporary folder, and a way to capture printed output.

## 15.4 One command for every check

The `Makefile` (Chapter 12) gives the project a standard menu. Remember that recipe lines start with a tab:

```
.PHONY: install lint format test check build image clean

install:
	uv sync

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest -q

check: lint test

build:
	rm -rf dist
	uv build

image: build
	docker build -t tally:dev .

clean:
	rm -rf dist .pytest_cache .ruff_cache
```

```
$ make check
uv run ruff check .
All checks passed!
uv run ruff format --check .
4 files already formatted
uv run pytest -q
....                                                                     [100%]
4 passed in 0.03s
```

Try the tool itself:

```
$ uv run tally -n 3 -m 4 dickens.txt
     2  times
     1  best
     1  worst
$ uv run tally --version
tally 0.2.0
```

To catch problems before they are even committed, add the `.pre-commit-config.yaml` from Chapter 9 and run `pre-commit install`.

## 15.5 Package it in a container

The `Dockerfile` installs the wheel that `make build` produces, as a non-root user (Chapter 13):

```
# syntax=docker/dockerfile:1
# Build the wheel first with `uv build`; this image installs it.
FROM python:3.13-slim

RUN useradd --create-home tally
COPY dist/*.whl /tmp/
RUN pip install --no-cache-dir --no-index /tmp/*.whl && rm /tmp/*.whl
USER tally
WORKDIR /data

ENTRYPOINT ["tally"]
CMD ["--help"]
```

`ENTRYPOINT` makes the container behave like the command, and `CMD` supplies a default argument. `--no-index` means pip installs only the copied wheel and never reaches the network, so the image contains exactly what was tested. That is also why `make build` starts by removing `dist/`: two wheels in the folder would both be copied in.

```
$ make image
$ echo "the cat and the hat" | docker run --rm -i tally:dev -n 2
     2  the
     1  cat
$ docker run --rm -v "$PWD":/data tally:dev -n 3 sample.txt     # read files from the host
```

## 15.6 Record the history

The project's history after the first release and one feature, as `git log` shows it:

```
$ git log --oneline --decorate
52d98de (HEAD -> main, tag: v0.2.0) Release 0.2.0
998e7db Rebuild dist cleanly before building the image
ddd213e Add --min-length option to skip short words (#2)
174f146 (tag: v0.1.0) Add tally CLI, tests, tooling, container and CI
```

The `--min-length` feature was developed the GitHub-flow way (Chapters 6 and 8): on its own branch, checked with `make check`, then squash-merged so it lands on `main` as one commit, with the pull request number in its message.

```
$ git switch -c feature/min-length
$ # ...edit code, add a test...
$ make check
$ git commit -am "Add --min-length option to skip short words"
$ git push -u origin feature/min-length       # not run: needs a GitHub remote
$ gh pr create --fill                         # not run; CI runs on the PR
$ gh pr merge --squash --delete-branch        # not run; after review and green CI
```

Locally, the same result came from `git merge --squash feature/min-length` followed by a commit. Releasing was a version bump in `pyproject.toml` and `__version__`, `uv lock` to record it, a commit, and an annotated tag:

```
$ git tag -a v0.2.0 -m "Release 0.2.0"
$ git push origin main v0.2.0                 # not run: triggers release.yml on GitHub
```

## 15.7 Automate it on GitHub

The three workflows from Chapter 14 complete the project (**not run** on GitHub; all three passed actionlint, and their commands were run locally):

| Workflow | Trigger | What it does |
| --- | --- | --- |
| `ci.yml` | Every push to `main` and every pull request | Ruff and pytest on Linux, macOS and Windows with Python 3.13 and 3.14, then builds and smoke-tests the container |
| `release.yml` | Pushing a tag such as `v0.2.0` | Tests, builds the wheel, pushes `ghcr.io/<owner>/tally:v0.2.0`, creates a GitHub release with the files and generated notes |
| `pages.yml` | Every push to `main` | Builds the MkDocs site with `--strict` and deploys it to GitHub Pages |

To put the project on GitHub (**not run**: needs an account):

```
$ gh repo create tally --private --source=. --push
$ git push origin --tags
```

Then, in the repository settings: add a ruleset on `main` that requires a pull request and a passing CI check (Chapter 8); set Pages to deploy from GitHub Actions if you make the repository public (Chapter 14); and turn on Dependabot alerts and secret scanning. Note that GitHub Pages on a free plan requires a public repository.

## 15.8 What you have built

Look back at what now happens without anyone remembering to do it:

- Every edit is formatted on save and linted before commit (Chapter 9).
- Every change has a reviewed, reversible history (Chapters 5 to 8).
- Every push is tested on three operating systems and two Python versions (Chapter 14).
- Every dependency is pinned in a lock file and audited (Chapter 11).
- Every release is built the same way, from a tag, into a tested wheel and container image (Chapters 12 to 14).
- The documentation publishes itself (Chapter 14).

That is a professional development workflow. The tools will change over the years; uv, Ruff and Actions may give way to something else. The habits, small commits, automated checks, reproducible builds, one command to do the right thing, will not.

## Exercises

1. Build `tally` yourself from an empty folder, following this chapter, without copying the files. Compare your result with the listing at the start.
2. Add a `--json` option that prints the counts as JSON. Write the test first, watch it fail, then implement it on a branch and merge it.
3. Add a type checker (`mypy` or `pyright`) as a development dependency, a `typecheck` target in the Makefile, and a step in `ci.yml`.
4. Make `tally` handle a file that is not valid UTF-8 with a clear error message and exit status 1, and add a test for it.
5. Push the project to a GitHub repository of your own, watch the CI run, and publish a `v0.3.0` release with a container image.
6. Write a `CONTRIBUTING.md` that tells a newcomer how to set up, test, format and submit a change, using only commands from this book.
