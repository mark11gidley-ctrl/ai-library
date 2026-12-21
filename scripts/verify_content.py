#!/usr/bin/env python3
"""Check that no book lost content on the way to the site.

1. Every non-empty source line (outside the title and the two diagram captions)
   must appear, after the known rewrites, in that book's generated markdown.
2. Every source word must appear in the built HTML for that book, with counts
   no lower than in the source (words compared after stripping markup).

Run after scripts/build_docs.py and `mkdocs build`.
"""
import html
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_docs as b  # noqa: E402

ROOT = b.ROOT
problems = 0


def words(text):
    # Treat an escaped newline in code ("\\nreturn") the way the highlighter splits it.
    text = text.replace("\\n", " ")
    return re.findall(r"[A-Za-z0-9]+", text.lower())


def norm_line(line):
    line = line.strip()
    line = re.sub(r"^#{1,6} ", "", line)
    return line


for fname, slug, *_ in b.BOOKS:
    src = (b.SRC / fname).read_text(encoding="utf-8").split("\n")
    gen_dir = b.BOOKS_DIR / slug
    gen_text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(gen_dir.glob("*.md")))
    gen_lines = set()
    for l in gen_text.split("\n"):
        gen_lines.add(norm_line(l))
        gen_lines.add(norm_line(l.replace("\\{", "{").replace("\\}", "}")))
    missing = []
    for line in src[1:]:
        s = line.strip()
        if not s or s.startswith("```") or s in b.DIAGRAMS:
            continue
        s = norm_line(b.clean_byline(s))
        if s not in gen_lines:
            missing.append(s)
    # Rendered HTML word check
    site_dir = ROOT / "site" / "books" / slug
    html_text = ""
    for p in sorted(site_dir.rglob("index.html")):
        t = p.read_text(encoding="utf-8")
        m = re.search(r'<article class="md-content__inner md-typeset">(.*?)</article>', t, re.S)
        body = m.group(1) if m else ""
        body = re.sub(r"<[^>]+>", " ", body)
        html_text += " " + html.unescape(body)
    # Ordered-list numbers and fence language tags are not visible text in HTML.
    src_text = "\n".join(re.sub(r"^(\s*)\d+\. ", r"\1", l) for l in src[1:])
    src_text = re.sub(r"```[a-z]+", "```", src_text)
    src_text = re.sub(r"\]\(<[^>]+>\)|\]\((https?://[^)]+)\)", "]", src_text)  # link targets are not visible text
    src_text = src_text.replace("@Mark Gidley", "Mark Gidley").replace("```latex", "").replace("```", "")
    for cap in b.DIAGRAMS:
        src_text = src_text.replace(cap, cap.strip("*"))
    sc, hc = Counter(words(src_text)), Counter(words(html_text))
    short = {w: (n, hc[w]) for w, n in sc.items() if hc[w] < n}
    status = "OK" if not missing and not short else "CHECK"
    if status != "OK":
        problems += 1
    print(f"{status:5} {slug:32} source words {sum(sc.values()):6}  "
          f"html words {sum(hc.values()):6}  missing lines {len(missing)}  short words {len(short)}")
    for s in missing[:5]:
        print("   missing line:", s[:120])
    for w, (n, h) in list(short.items())[:10]:
        print(f"   word {w!r}: source {n}, html {h}")

sys.exit(1 if problems else 0)
