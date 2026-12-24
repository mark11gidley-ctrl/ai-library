# The AI Library

Practitioner books on artificial intelligence, programming and security by Mark Gidley, published as one searchable website.

AI books:

| # | Book |
| --- | --- |
| 1 | The AI Specialist's Handbook |
| 2 | Mathematics for AI: A Workbook |
| 3 | AI Research Methods: A Practitioner's Handbook |
| 4 | Large Language Models in Depth |
| 5 | Computer Vision and Multimodal AI: A Practitioner's Guide |
| 6 | Reinforcement Learning: From Foundations to the Frontier |
| 7 | AI Agents and Autonomous Systems |
| 8 | Building AI Systems: A Practical Engineering Guide |
| 9 | Data for AI: A Practitioner's Guide |
| 10 | AI Hardware and Efficient On-Device AI |
| 11 | AI Safety and Governance: A Practitioner's Handbook |

Coding books are listed in `CODING_BOOKS` in `scripts/build_docs.py`.

Site: https://mark11gidley-ctrl.github.io/ai-library/

## How it is built

The site has two shelves, each with its own tab and landing page:

| Shelf | Source files | Pages | Landing page |
| --- | --- | --- | --- |
| AI books | `books_src/*.md` | `docs/books/<slug>/` | `docs/ai/index.md` |
| Coding books | `books_src/coding/*.md` | `docs/coding/<slug>/` | `docs/coding/index.md` |
| Security books | `books_src/security/*.md` | `docs/security/<slug>/` | `docs/security/index.md` |

Coding books sit in groups (General programming, Game development, Scripting and tools), and Security books in Cybersecurity and Ethical hacking. A shelf or group with no books is left off the site.

- `books_src/` holds each book as one Markdown file, exported from its Claude Doc.
- `scripts/build_docs.py` splits every book into one page per chapter, turns equations into MathJax, restores the two diagrams from `docs/assets/diagrams/`, and writes the home page, both shelf pages and the `mkdocs.yml` navigation. It tracks code fences the CommonMark way, so a ```` fence can show ``` lines inside it, and it shows `<placeholder>` text in prose instead of letting the browser hide it.
- `scripts/verify_content.py` checks that every line of every book on both shelves reached the site.

## Adding a book

1. Export the book's Claude Doc as Markdown into `books_src/` (AI), `books_src/coding/` (Coding) or `books_src/security/` (Security). The file starts with `# Title`, and each `## ` heading becomes its own page.
2. Add an entry to `AI_BOOKS`, `CODING_BOOKS` or `SECURITY_BOOKS` in `scripts/build_docs.py`: file name, URL slug, short menu title, one-sentence blurb, and group.
3. Build and verify locally (below), then push to `main`.
- The site uses [MkDocs](https://www.mkdocs.org/) with the [Material](https://squidfunk.github.io/mkdocs-material/) theme, with built-in search, dark mode and code copy buttons.

## Build locally

```bash
pip install -r requirements.txt
python3 scripts/build_docs.py
mkdocs build --strict
python3 scripts/verify_content.py
mkdocs serve   # preview at http://127.0.0.1:8000/ai-library/
```

To update a book, replace its file in `books_src/` and push to `main`.

## Publishing

`.github/workflows/deploy.yml` builds the site and deploys it to GitHub Pages on every push to `main`. It runs once the repository is public and Pages is set to deploy from GitHub Actions (Settings, Pages, Source: GitHub Actions).

Written by Mark Gidley, December 2026.
