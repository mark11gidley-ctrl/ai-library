# The AI Library

Eleven practitioner books on artificial intelligence by Mark Gidley, published as one searchable website.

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

Site: https://mark11gidley-ctrl.github.io/ai-library/ (once GitHub Pages is turned on)

## How it is built

- `books_src/` holds each book as one Markdown file, exported from its Claude Doc.
- `scripts/build_docs.py` splits every book into one page per chapter, turns equations into MathJax, restores the two diagrams from `docs/assets/diagrams/`, and writes the home page and `mkdocs.yml` navigation.
- `scripts/verify_content.py` checks that every line of every book reached the site.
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
