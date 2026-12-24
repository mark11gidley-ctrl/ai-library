#!/usr/bin/env python3
"""Check that no book lost content on the way to the site.

Covers every book on every shelf (AI books and Coding books).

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
    # Code escapes such as "\\nreturn", "\\tfour" or "\\ufeffdate" are split by the
    # highlighter into an escape and a word, so drop the escape on both sides.
    text = text.replace("\\\\", " ")
    text = re.sub(r"\\u[0-9A-Fa-f]{4}|\\[A-Za-z]", " ", text)
    # Highlighters split number literals such as 0xFFULL or 1000LL into pieces; drop the
    # hex digits and type suffixes on both sides.
    text = re.sub(r"\b0[xX][0-9A-Fa-f]+", " ", text)
    text = re.sub(r"(\d)[uUlLfF]+\b", r"\1 ", text)
    # Numbers and letters count separately: a highlighter splits CSS "24px" into "24" and "px".
    return re.findall(r"[a-z]+|[0-9]+", text.lower())


def norm_line(line):
    line = line.strip()
    line = re.sub(r"^#{1,6} ", "", line)
    return line


ALL_BOOKS = [(shelf, fname, slug) for shelf in b.SHELVES for fname, slug, *_ in shelf["books"]]

for shelf, fname, slug in ALL_BOOKS:
    src = (shelf["src"] / fname).read_text(encoding="utf-8").split("\n")
    gen_dir = shelf["out"] / slug
    gen_text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(gen_dir.glob("*.md")))
    gen_lines = set()
    for l in gen_text.split("\n"):
        gen_lines.add(norm_line(l))
        unescaped = l.replace("\\{", "{").replace("\\}", "}").replace("&lt;", "<")
        gen_lines.add(norm_line(unescaped))
    missing = []
    for line in src[1:]:
        s = line.strip()
        if not s or s.startswith(("```", "~~~")) or s in b.DIAGRAMS or b.LOCAL_IMAGE_RE.match(s):
            continue
        s = norm_line(b.clean_byline(s))
        if s not in gen_lines:
            missing.append(s)
    # Rendered HTML word check
    site_dir = ROOT / "site" / shelf["url"] / slug
    html_text = ""
    for p in sorted(site_dir.rglob("index.html")):
        t = p.read_text(encoding="utf-8")
        m = re.search(r'<article class="md-content__inner md-typeset">(.*?)</article>', t, re.S)
        body = m.group(1) if m else ""
        # Inside a code block the highlighter's tags never separate characters on screen,
        # so remove them without a gap there; everywhere else a tag ends a word.
        body = re.sub(r"<pre\b.*?</pre>", lambda m: re.sub(r"<[^>]+>", "", m.group(0)), body, flags=re.S)
        body = re.sub(r"<[^>]+>", " ", body)
        html_text += " " + html.unescape(body)
    # Ordered-list numbers, fence language tags and raw HTML tags in prose are not
    # visible text in HTML.
    prose_tag = re.compile(r"</?(?:%s)\b[^>]*>" % "|".join(sorted(b.HTML_TAGS)), re.I)
    src_lines, state = [], None
    for l in src[1:]:
        state, is_fence = b.fence_step(state, l)
        if state is None and not is_fence:
            parts = re.split(r"(`+[^`]*`+)", l)
            l = "".join(p if p.startswith("`") else prose_tag.sub(" ", p) for p in parts)
        src_lines.append(re.sub(r"^(\s*)\d+\. ", r"\1", l))
    src_text = "\n".join(src_lines)
    src_text = re.sub(r"(```|~~~)[A-Za-z0-9_+-]+", "```", src_text)
    src_text = src_text.replace("~~~", "")
    src_text = "\n".join(b.LOCAL_IMAGE_RE.sub(lambda m: m.group(1), l) for l in src_text.split("\n"))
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
