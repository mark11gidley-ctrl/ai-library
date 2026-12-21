#!/usr/bin/env python3
"""Turn the 11 exported book files into an MkDocs Material site.

Each book becomes a folder under docs/books/<slug>/ with:
  index.md      the book's title page, opening text and table of contents
  NN-<ch>.md    one page per top-level section ("## ...") of the book

Display equations exported as ```latex fences become $$ ... $$ blocks,
which pymdownx.arithmatex hands to MathJax. Two diagrams that the export
replaced with a caption line are restored from images in assets/.

Run from the repository root:  python3 scripts/build_docs.py
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "books_src"
DOCS = ROOT / "docs"
BOOKS_DIR = DOCS / "books"

BOOKS = [
    ("01-handbook.md", "ai-specialists-handbook", "The AI Specialist's Handbook",
     "The core map of the field: mathematics, tooling, machine learning, deep learning, "
     "LLMs, vision, RL, evaluation, MLOps, safety, ethics, research and careers.", "Foundations"),
    ("02-math.md", "mathematics-for-ai", "Mathematics for AI: A Workbook",
     "Linear algebra, calculus, probability, statistics, optimization and information "
     "theory, taught through worked problems and checked solutions.", "Foundations"),
    ("05-research-methods.md", "ai-research-methods", "AI Research Methods",
     "How to read papers, design experiments, run sound statistics, reproduce results "
     "and write and publish research in AI.", "Foundations"),
    ("06-llms.md", "large-language-models", "Large Language Models in Depth",
     "Transformers, tokenization, pretraining, scaling, post-training, inference, "
     "retrieval, evaluation and interpretability of LLMs.", "Models and methods"),
    ("07-vision.md", "computer-vision-multimodal", "Computer Vision and Multimodal AI",
     "Image models from CNNs to vision transformers, detection, segmentation, "
     "generative vision and vision-language models.", "Models and methods"),
    ("08-rl.md", "reinforcement-learning", "Reinforcement Learning",
     "From bandits and MDPs through deep RL, PPO and SAC, offline and multi-agent RL, "
     "robotics and RL for language models.", "Models and methods"),
    ("11-agents.md", "ai-agents", "AI Agents and Autonomous Systems",
     "Designing, building, evaluating and governing agentic AI: tools, planning, "
     "memory, multi-agent systems and safety.", "Models and methods"),
    ("03-systems.md", "building-ai-systems", "Building AI Systems",
     "A practical engineering guide to shipping AI products: architecture, retrieval, "
     "evaluation, cost, reliability and security.", "Engineering"),
    ("09-data.md", "data-for-ai", "Data for AI",
     "Collecting, cleaning, labeling, filtering, governing and evaluating the data "
     "that models are trained and tested on.", "Engineering"),
    ("10-hardware.md", "ai-hardware-on-device", "AI Hardware and Efficient On-Device AI",
     "GPUs, accelerators, memory and interconnects, quantization and compression, "
     "and running models on phones, wearables and AR devices.", "Engineering"),
    ("04-safety.md", "ai-safety-governance", "AI Safety and Governance",
     "Alignment, evaluations, red teaming, interpretability, risk management, "
     "regulation and governance in practice.", "Responsibility"),
]

# Caption lines that the export left where a diagram used to be.
DIAGRAMS = {
    "*Diagram: Writes happen only after the customer confirms them (support assistant "
    "architecture · 3 paths, 1 confirmation step)*":
        ("support-assistant-architecture.png",
         "Support assistant architecture: a router sends each customer message to a policy "
         "answer path, an order path or a human hand-off; writes happen only after the "
         "customer confirms them, and output checks run before the reply."),
    "*Diagram: Each block adds attention and MLP outputs to the residual stream (pre-norm "
    "decoder block · repeated L times)*":
        ("pre-norm-decoder-block.png",
         "Pre-norm decoder block repeated L times: RMSNorm, multi-head attention and a "
         "SwiGLU feed-forward network each add their output to the residual stream."),
}


def slugify(text, maxlen=60):
    text = text.lower()
    text = re.sub(r"^(chapter|part|appendix)\s+([0-9ivxlc]+|[a-z])[.:]?\s*", r"\1-\2-", text)
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:maxlen].rstrip("-") or "section"


def escape_braces(line):
    """Escape { } outside inline code so attr_list does not read e.g. {-1, 0, +1} as attributes."""
    parts = re.split(r"(`+[^`]*`+)", line)
    return "".join(p if p.startswith("`") else p.replace("{", "\\{").replace("}", "\\}")
                   for p in parts)


def convert_lines(lines, demote):
    """Fence-aware rewrite: latex fences to $$, headings demoted by `demote` levels."""
    out = []
    in_fence = False
    fence_is_latex = False
    for line in lines:
        stripped = line.rstrip("\n")
        if stripped.startswith("```"):
            if not in_fence:
                in_fence = True
                fence_is_latex = stripped.strip() == "```latex"
                if fence_is_latex:
                    if out and out[-1].strip():
                        out.append("")
                    out.append("$$")
                    continue
            else:
                in_fence = False
                if fence_is_latex:
                    out.append("$$")
                    out.append("")
                    fence_is_latex = False
                    continue
            out.append(stripped)
            continue
        if not in_fence:
            if stripped in DIAGRAMS:
                img, alt = DIAGRAMS[stripped]
                caption = stripped.strip("*")
                out.append(f'<figure markdown="span">')
                out.append(f'  ![{alt}](../../assets/diagrams/{img}){{ loading=lazy }}')
                out.append(f'  <figcaption>{caption}</figcaption>')
                out.append("</figure>")
                continue
            m = re.match(r"^(#{2,6}) (.*)$", stripped)
            if m and demote:
                level = max(1, len(m.group(1)) - demote)
                stripped = "#" * level + " " + m.group(2)
            if "{" in stripped or "}" in stripped:
                stripped = escape_braces(stripped)
        out.append(stripped)
    return out


def split_book(text):
    """Return (title, front_lines, [(heading, body_lines)]) splitting on '## ' outside fences."""
    lines = text.split("\n")
    assert lines[0].startswith("# "), "book must start with its title"
    title = lines[0][2:].strip()
    front, sections, cur = [], [], None
    in_fence = False
    for line in lines[1:]:
        if line.startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            cur = (line[3:].strip(), [])
            sections.append(cur)
            continue
        (cur[1] if cur else front).append(line)
    return title, front, sections


def clean_byline(line):
    # The export kept the doc's author chip as "@Name"; show it as a plain byline.
    return line.replace("· @Mark Gidley", "· Mark Gidley")


def build():
    if BOOKS_DIR.exists():
        shutil.rmtree(BOOKS_DIR)
    BOOKS_DIR.mkdir(parents=True)
    nav_books = []
    for order, (fname, slug, short, blurb, group) in enumerate(BOOKS, 1):
        text = (SRC / fname).read_text(encoding="utf-8")
        title, front, sections = split_book(text)
        bdir = BOOKS_DIR / slug
        bdir.mkdir()
        pages = []
        used = set()
        for i, (heading, body) in enumerate(sections, 1):
            base = f"{i:02d}-{slugify(heading)}"
            while base in used:
                base += "-x"
            used.add(base)
            md = [f"# {heading}", ""] + convert_lines(body, demote=1)
            (bdir / f"{base}.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
            pages.append((heading, f"{base}.md"))
        # Book title page
        idx = [f"# {title}", ""]
        front_conv = convert_lines([clean_byline(l) for l in front], demote=0)
        idx += front_conv
        idx += ["", "## Contents", ""]
        for heading, fn in pages:
            idx.append(f"- [{heading}]({fn})")
        idx += ["", f'[Start reading :material-arrow-right:]({pages[0][1]}){{ .md-button .md-button--primary }}', ""]
        (bdir / "index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
        nav_books.append((order, slug, title, short, blurb, group, pages))
    return nav_books


def write_nav(nav_books):
    """Write the nav section of mkdocs.yml from a template."""
    tpl = (ROOT / "mkdocs.base.yml").read_text(encoding="utf-8")
    lines = ["nav:", "  - Home: index.md", "  - Library guide: guide.md"]
    for _, slug, title, short, _, _, pages in nav_books:
        lines.append(f'  - "{short}":')
        lines.append(f'    - "Overview": books/{slug}/index.md')
        for heading, fn in pages:
            h = heading.replace('"', '\\"')
            lines.append(f'    - "{h}": books/{slug}/{fn}')
    (ROOT / "mkdocs.yml").write_text(tpl.rstrip() + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")


def write_home(nav_books):
    groups = {}
    for b in nav_books:
        groups.setdefault(b[5], []).append(b)
    out = [
        "---",
        "hide:",
        "  - navigation",
        "  - toc",
        "---",
        "",
        "# The AI Library",
        "",
        '<p class="lead">Eleven practitioner books on artificial intelligence, from the mathematics '
        "underneath every model to building, evaluating and governing real systems. "
        "Free to read, searchable, and written for students, engineers and researchers.</p>",
        "",
        f'<div class="stats"><span><b>{len(nav_books)}</b> books</span>'
        f'<span><b>{sum(len(b[6]) for b in nav_books)}</b> chapters and appendices</span>'
        '<span>Edition of <b>December 2026</b></span></div>',
        "",
        "[New here? Start with the library guide](guide.md){ .md-button }",
        "",
    ]
    for group in ["Foundations", "Models and methods", "Engineering", "Responsibility"]:
        out += [f"## {group}", "", '<div class="grid cards" markdown>', ""]
        for order, slug, title, short, blurb, _, pages in groups[group]:
            out += [
                f"-   **[{title}](books/{slug}/index.md)**",
                "",
                "    ---",
                "",
                f"    {blurb}",
                "",
                f"    <small>{len(pages)} chapters and appendices</small>",
                "",
            ]
        out += ["</div>", ""]
    (DOCS / "index.md").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    nav = build()
    write_nav(nav)
    write_home(nav)
    print(f"Built {len(nav)} books, {sum(len(b[6]) for b in nav)} pages")
