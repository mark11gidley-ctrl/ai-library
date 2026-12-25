#!/usr/bin/env python3
"""Turn the exported book files into an MkDocs Material site with two shelves.

The site has two shelves, each with its own tab, landing page and book list:
  AI Library  books_src/*.md          -> docs/books/<slug>/   (landing page docs/ai/index.md)
  Coding      books_src/coding/*.md   -> docs/coding/<slug>/  (landing page docs/coding/index.md)

To add a book, put its exported Markdown in the shelf's source folder and add an
entry to AI_BOOKS or CODING_BOOKS below. A shelf with no books is left off the site.

Each book becomes a folder with:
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
CODING_SRC = SRC / "coding"
CODING_DIR = DOCS / "coding"

# (source file, slug, short title for navigation, blurb for the shelf card, group)
AI_BOOKS = [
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
    ("12-prompting.md", "prompting-ai-well", "Prompting AI Well: A Practical Handbook",
     "Writing prompts that get reliable results: clear instructions, examples, system prompts, "
     "structured output, reasoning, retrieval, tools and agents, code, evaluation and prompt injection.",
     "Engineering"),
    ("13-advanced-prompting.md", "advanced-prompting", "Advanced Prompting: Engineering Reliable Prompts at Scale",
     "The sequel to Prompting AI Well: context engineering, prompt pipelines, agents, rigorous "
     "evaluation and running prompts in production.",
     "Engineering"),
    ("14-expert-prompting.md", "expert-prompting", "Expert Prompting: The Science of Steering Language Models",
     "The third prompting book: the evidence base, reasoning models and test-time compute, long-horizon "
     "agents, specifying behaviour, security architecture, prompt optimisation and doing prompt research.",
     "Engineering"),
    ("15-prompting-in-the-field.md", "prompting-in-the-field",
     "Prompting in the Field: Domain Playbooks for Building with Language Models",
     "The fourth prompting book: playbooks for support, coding, data, documents, research, tutoring, "
     "writing, games, voice and high-stakes domains, plus assistants that act for people.",
     "Engineering"),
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
AI_GROUPS = ["Foundations", "Models and methods", "Engineering", "Responsibility"]

# Coding books, added here as each one is finished. Files live in books_src/coding/.
CODING_BOOKS = [
    ("01-programming-fundamentals-python.md", "programming-fundamentals-python",
     "Programming Fundamentals with Python",
     "Learn to program from zero: values, decisions, loops, functions, collections, files, "
     "classes, testing and debugging, ending with three small projects.", "General programming"),
    ("02-data-structures-and-algorithms.md", "data-structures-and-algorithms",
     "Data Structures and Algorithms",
     "Arrays, linked lists, hash tables, trees, heaps and graphs built from scratch in Python, "
     "with sorting, greedy methods, dynamic programming and interview technique.",
     "General programming"),
    ("03-clean-code-and-software-design.md", "clean-code-and-software-design",
     "Clean Code and Software Design",
     "Write code that stays easy to read, test and change: naming, functions, testing, "
     "refactoring, design principles, patterns, architecture and code review.",
     "General programming"),
    ("04-git-command-line-and-developer-tools.md", "developers-toolkit",
     "The Developer's Toolkit",
     "The terminal and shell, Git and GitHub, editors, debuggers, profilers, package managers, "
     "build tools, containers and continuous integration.", "General programming"),
    ("05-how-computers-work-c.md", "how-computers-work-c",
     "How Computers Work: A Practical Guide Through C",
     "Bits, memory, pointers, the CPU, caches, compiling and linking, the operating system, "
     "threads and networking, explored hands-on in C.", "General programming"),
    ("06-game-programming-fundamentals.md", "game-programming-fundamentals",
     "Game Programming Fundamentals",
     "How games work under any engine: the game loop, timesteps, vectors and transforms, input, "
     "entities, collisions, physics, cameras, rendering, audio and finishing a game.",
     "Game development"),
    ("07-browser-3d-games-threejs.md", "browser-3d-games-threejs",
     "3D Browser Games with three.js",
     "Build 3D games that run in the browser: scenes, PBR materials, glTF models, input, "
     "Rapier physics, effects, performance and publishing, with a complete arena game.",
     "Game development"),
    ("08-unity-and-csharp.md", "unity-and-csharp",
     "Unity and C# for Game Development",
     "C# for games and the Unity editor: GameObjects, the MonoBehaviour lifecycle, prefabs, "
     "input, physics, UI, ScriptableObjects, saving, profiling and shipping a small game.",
     "Game development"),
    ("09-godot-and-gdscript.md", "godot-and-gdscript",
     "Godot 4 and GDScript",
     "Nodes, scenes, signals and typed GDScript, then a complete 2D platformer and a small "
     "3D game, with physics, UI, shaders, performance and exporting.", "Game development"),
    ("10-game-ai.md", "game-ai",
     "Game AI",
     "Steering, A* and navigation meshes, state machines, behavior trees, utility AI, planning, "
     "perception, crowds, procedural generation and machine learning in games.",
     "Game development"),
    ("17-modding-games.md", "modding-games",
     "Modding Games",
     "From a first texture swap to a published mod: game files and assets, data-driven and scripted "
     "mods, mod loaders, testing, packaging, publishing and the legal ground rules.",
     "Game development"),
    ("19-advanced-game-modding.md", "advanced-game-modding",
     "Advanced Game Modding",
     "The sequel to Modding Games: binary formats, modding tools, Harmony and Mixin code mods, "
     "mod APIs, multiplayer, saves, performance, testing and security, within the same rules.",
     "Game development"),
    ("21-expert-game-modding.md", "expert-game-modding",
     "Expert Game Modding",
     "The third modding book: engine architecture, dependency resolution, virtual file systems, "
     "structured patching, hot reload, modpacks, crash triage, porting and leading large mod teams.",
     "Game development"),
    ("23-master-game-modding.md", "master-game-modding",
     "Master Game Modding",
     "The fourth modding book: ecosystem datasets, dependency graphs, static analysis, conflict "
     "prediction, fuzzing, interaction testing, honest models and AI assistants for mod ecosystems.",
     "Game development"),
    ("18-3d-animation.md", "3d-animation",
     "3D Animation",
     "From first keyframe to demo reel in Blender: animation principles, timing, rigging, walk "
     "cycles, acting and lip sync, motion capture, game animation and exporting to game engines.",
     "Game development"),
    ("20-advanced-3d-animation.md", "advanced-3d-animation",
     "Advanced 3D Animation",
     "The sequel to 3D Animation: creature locomotion, advanced rigging and deformation, facial "
     "systems, directable dynamics, runtime animation, animator tools and pipelines.",
     "Game development"),
    ("22-expert-3d-animation.md", "expert-3d-animation",
     "Expert 3D Animation",
     "The third animation book: procedural motion, runtime animation systems and animation "
     "technology for games and real-time engines.",
     "Game development"),
    ("24-master-3d-animation.md", "master-3d-animation",
     "Master 3D Animation",
     "The fourth animation book: full-body IK, automatic skin weights, Delta Mush, cage and learned "
     "deformers, cloth, hair, motion warping and building a tested Blender add-on.",
     "Game development"),
    ("11-lua.md", "lua-handbook",
     "The Lua Handbook",
     "Lua from first steps to tables, metatables, coroutines and the C API, then Lua in games "
     "with LÖVE, Defold and Roblox, in tools such as Neovim, and data-driven game design.",
     "Scripting and tools"),
    ("15-advanced-lua.md", "advanced-lua",
     "Advanced Lua",
     "Lua's internals and performance: values, tables and closures under the hood, bytecode, "
     "the garbage collector, LuaJIT and its FFI, the C API, embedding, sandboxing and DSLs.",
     "Scripting and tools"),
    ("13-roblox-and-luau.md", "roblox-and-luau",
     "Building Roblox Games with Luau",
     "Luau and its type system, client-server replication and security, physics, NPCs and "
     "pathfinding, UI, DataStores, teleports, monetization, performance and running a live game.",
     "Scripting and tools"),
    ("14-advanced-roblox-luau.md", "advanced-roblox-luau",
     "Advanced Roblox Development with Luau",
     "Strict Luau, large codebases, Rojo and testing, ECS, networking and anti-exploit design, "
     "client prediction, data at scale, Parallel Luau, live operations and a capstone game.",
     "Scripting and tools"),
    ("12-blender-for-game-developers.md", "blender-for-game-developers",
     "Blender for Game Developers",
     "Game-ready modeling, sculpting and retopology, UVs, materials, baking, texture painting, "
     "rigging and animation, exporting, optimization, and automating Blender with Python.",
     "Scripting and tools"),
    ("16-advanced-blender-for-game-developers.md", "advanced-blender-for-game-developers",
     "Advanced Blender for Game Developers",
     "Geometry Nodes in depth, procedural assets, characters and production rigs, baking, "
     "environments, simulation and VFX, add-ons, and studio pipelines, ending in a full level.",
     "Scripting and tools"),
]
CODING_GROUPS = ["General programming", "Game development", "Scripting and tools"]

# Security books, added here as each one is finished. Files live in books_src/security/.
SECURITY_SRC = SRC / "security"
SECURITY_DIR = DOCS / "security"
SECURITY_BOOKS = [
    ("01-cybersecurity-foundations.md", "cybersecurity-foundations",
     "Cybersecurity Foundations",
     "How attacks and defenses work: threat modelling, networking, cryptography, identity, "
     "endpoints, web and cloud security, ATT&CK, risk frameworks, security operations and careers.",
     "Cybersecurity"),
    ("02-defensive-security-and-incident-response.md", "defensive-security-incident-response",
     "Defensive Security and Incident Response",
     "Harden Linux, Windows and networks, collect logs, write detections, hunt threats, manage "
     "vulnerabilities, defend cloud workloads, and handle incidents from first alert to forensics.",
     "Cybersecurity"),
    ("04-web-application-hacking-and-bug-bounties.md", "web-application-hacking",
     "Web Application Hacking and Bug Bounties",
     "Find and fix web flaws legally, in your own lab: injection, XSS, access control, "
     "authentication, SSRF, API security and business logic, then bug bounty reports and careers.",
     "Ethical hacking"),
    ("05-network-wireless-and-active-directory-hacking.md", "network-wireless-ad-hacking",
     "Network, Wireless and Active Directory Hacking",
     "Authorized network testing in your own lab: scanning, enumeration, pivoting, Wi-Fi, "
     "Kerberos and NTLM attacks on Active Directory, with detection for every step and the report.",
     "Ethical hacking"),
]
SECURITY_GROUPS = ["Cybersecurity", "Ethical hacking"]

# Kept for older scripts that read the AI list under its first name.
BOOKS = AI_BOOKS

SHELVES = [
    {
        "key": "ai", "name": "AI books", "src": SRC, "out": BOOKS_DIR, "url": "books",
        "landing": "ai/index.md", "books": AI_BOOKS, "groups": AI_GROUPS,
        "title": "AI books",
        "lead": "Practitioner books on artificial intelligence, from the mathematics underneath "
                "every model to building, evaluating and governing real systems.",
        "card": "Artificial intelligence from the mathematics up: models, data, hardware, "
                "agents, research and safety.",
        "guide": True,
    },
    {
        "key": "coding", "name": "Coding books", "src": CODING_SRC, "out": CODING_DIR, "url": "coding",
        "landing": "coding/index.md", "books": CODING_BOOKS, "groups": CODING_GROUPS,
        "title": "Coding books",
        "lead": "Practitioner books on programming, from writing your first programs to "
                "designing clean software, working with developer tools and understanding "
                "the machine underneath, then building games in Python, the browser, Unity, "
                "Godot and Roblox, with Lua and Blender alongside.",
        "card": "Programming from first principles: Python, algorithms, software design, "
                "developer tools and how computers work, plus game development from the "
                "game loop to game AI, and Lua, Roblox and Blender from first steps to advanced.",
        "guide": False,
    },
    {
        "key": "security", "name": "Security books", "src": SECURITY_SRC, "out": SECURITY_DIR,
        "url": "security", "landing": "security/index.md", "books": SECURITY_BOOKS,
        "groups": SECURITY_GROUPS, "title": "Security books",
        "lead": "Practitioner books on defending systems and on authorized security testing.",
        "card": "Cybersecurity and ethical hacking for defenders and authorized testers.",
        "guide": False,
    },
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


FENCE_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")


def fence_step(state, line):
    """Track fenced code blocks the way CommonMark does.

    state is None outside a fence, or (char, length) inside one. Returns the new
    state and whether this line opens or closes a fence. A fence closes only on a
    run of the same character at least as long as the opener, so a ```` fence can
    show ``` lines inside it (as a Markdown or Git book often does).
    """
    m = FENCE_RE.match(line.rstrip("\n"))
    if state is None:
        if m and not (m.group(2)[0] == "`" and "`" in m.group(3)):
            return (m.group(2)[0], len(m.group(2))), True
        return None, False
    if m and m.group(2)[0] == state[0] and len(m.group(2)) >= state[1] and not m.group(3).strip():
        return None, True
    return state, False


# Raw HTML that a book may legitimately use. Anything else that looks like a tag in
# prose, such as "git switch <branch>", is shown as text instead of being swallowed.
HTML_TAGS = {
    "a", "abbr", "b", "br", "code", "del", "details", "div", "em", "figcaption", "figure",
    "hr", "i", "img", "ins", "kbd", "li", "mark", "ol", "p", "pre", "s", "small", "span",
    "strong", "sub", "summary", "sup", "table", "tbody", "td", "th", "thead", "tr", "u", "ul",
}
ANGLE_RE = re.compile(r"<(/?)([A-Za-z][^\s>/]*)([^<>]*)>")


def escape_angles(line):
    """Escape <placeholder> text outside inline code so the browser shows it."""
    def fix(m):
        name = m.group(2).lower()
        if name in HTML_TAGS or re.match(r"(https?|mailto|ftp):", m.group(2)) or "@" in m.group(2):
            return m.group(0)
        start = m.start()
        if m.string[max(0, start - 2):start] == "](":  # [text](<url with spaces>)
            return m.group(0)
        return "&lt;" + m.group(0)[1:]
    parts = re.split(r"(`+[^`]*`+)", line)
    return "".join(p if p.startswith("`") else ANGLE_RE.sub(fix, p) for p in parts)


# A picture on a line of its own, stored beside the book (for example images/blender/x.png).
# Its alt text doubles as the caption, so it is shown under the picture.
LOCAL_IMAGE_RE = re.compile(r"^!\[([^\]]+)\]\(((?:images|img|assets)/[^)\s]+)\)$")


def copy_book_images(src_file, text, bdir):
    """Copy the local pictures a book refers to into its output folder, keeping their paths."""
    for rel in sorted(set(re.findall(r"!\[[^\]]*\]\(((?:images|img|assets)/[^)\s]+)\)", text))):
        src = src_file.parent / rel
        assert src.is_file(), f"{src_file.name}: missing picture {rel}"
        dest = bdir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)


def convert_lines(lines, demote):
    """Fence-aware rewrite: latex fences to $$, headings demoted by `demote` levels."""
    out = []
    state = None
    fence_is_latex = False
    for line in lines:
        stripped = line.rstrip("\n")
        state, is_fence = fence_step(state, stripped)
        if is_fence:
            if state is not None:  # opening fence
                fence_is_latex = stripped.strip() == "```latex"
                if fence_is_latex:
                    if out and out[-1].strip():
                        out.append("")
                    out.append("$$")
                    continue
            elif fence_is_latex:  # closing a latex fence
                out.append("$$")
                out.append("")
                fence_is_latex = False
                continue
            out.append(stripped)
            continue
        if state is None:
            if stripped in DIAGRAMS:
                img, alt = DIAGRAMS[stripped]
                caption = stripped.strip("*")
                out.append(f'<figure markdown="span">')
                out.append(f'  ![{alt}](../../assets/diagrams/{img}){{ loading=lazy }}')
                out.append(f'  <figcaption>{caption}</figcaption>')
                out.append("</figure>")
                continue
            fig = LOCAL_IMAGE_RE.match(stripped)
            if fig:
                alt, src = fig.group(1), fig.group(2)
                out.append('<figure markdown="span">')
                out.append(f'  ![{alt}]({src}){{ loading=lazy }}')
                out.append(f'  <figcaption>{escape_angles(escape_braces(alt))}</figcaption>')
                out.append("</figure>")
                continue
            m = re.match(r"^(#{2,6}) (.*)$", stripped)
            if m and demote:
                level = max(1, len(m.group(1)) - demote)
                stripped = "#" * level + " " + m.group(2)
            if "{" in stripped or "}" in stripped:
                stripped = escape_braces(stripped)
            if "<" in stripped:
                stripped = escape_angles(stripped)
        out.append(stripped)
    return out


def split_book(text):
    """Return (title, front_lines, [(heading, body_lines)]) splitting on '## ' outside fences."""
    lines = text.split("\n")
    assert lines[0].startswith("# "), "book must start with its title"
    title = lines[0][2:].strip()
    front, sections, cur = [], [], None
    state = None
    for line in lines[1:]:
        state, _ = fence_step(state, line)
        if state is None and line.startswith("## "):
            cur = (line[3:].strip(), [])
            sections.append(cur)
            continue
        (cur[1] if cur else front).append(line)
    return title, front, sections


def clean_byline(line):
    # The export kept the doc's author chip as "@Name"; show it as a plain byline.
    return line.replace("· @Mark Gidley", "· Mark Gidley")


def build_book(src_file, bdir):
    """Split one book into chapter pages in bdir. Returns (title, [(heading, file)])."""
    text = src_file.read_text(encoding="utf-8")
    title, front, sections = split_book(text)
    bdir.mkdir(parents=True)
    copy_book_images(src_file, text, bdir)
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
    idx += convert_lines([clean_byline(l) for l in front], demote=0)
    idx += ["", "## Contents", ""]
    for heading, fn in pages:
        idx.append(f"- [{heading}]({fn})")
    idx += ["", f'[Start reading :material-arrow-right:]({pages[0][1]}){{ .md-button .md-button--primary }}', ""]
    (bdir / "index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    return title, pages


def build():
    """Build every shelf. Returns the shelves that have books, each with its built books."""
    built = []
    for shelf in SHELVES:
        if shelf["out"].exists():
            shutil.rmtree(shelf["out"])
        books = []
        for order, (fname, slug, short, blurb, group) in enumerate(shelf["books"], 1):
            assert group in shelf["groups"], f"{slug}: unknown group {group!r}"
            title, pages = build_book(shelf["src"] / fname, shelf["out"] / slug)
            books.append((order, slug, title, short, blurb, group, pages))
        if books:
            built.append(dict(shelf, built=books))
    return built


def chapters_label(n):
    return f"{n} chapter" if n == 1 else f"{n} chapters and appendices"


def chapter_count(books):
    return sum(len(b[6]) for b in books)


NUMBER_WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                "fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()


def plural(n, word):
    count = NUMBER_WORDS[n] if n < len(NUMBER_WORDS) else str(n)
    return f"{count} {word}" + ("" if n == 1 else "s")


def write_nav(shelves):
    """Write mkdocs.yml: the shared settings from mkdocs.base.yml plus one tab per shelf."""
    tpl = (ROOT / "mkdocs.base.yml").read_text(encoding="utf-8")
    if len(shelves) > 1:
        tpl = re.sub(r"(?m)^site_description: .*$",
                     "site_description: Practitioner books on artificial intelligence, "
                     + ("programming and security" if len(shelves) > 2 else "programming")
                     + ", free to read and searchable.", tpl)
    lines = ["nav:", "  - Home: index.md"]
    for shelf in shelves:
        lines.append(f'  - "{shelf["name"]}":')
        lines.append(f'    - {shelf["landing"]}')
        if shelf["guide"]:
            lines.append("    - Library guide: guide.md")
        grouped = shelf["key"] != "ai"  # coding and security books sit under group headings
        for group in shelf["groups"]:
            books = [b for b in shelf["built"] if b[5] == group]
            if not books:
                continue
            ind = "    "
            if grouped:
                lines.append(f'    - "{group}":')
                ind = "      "
            for _, slug, title, short, _, _, pages in books:
                lines.append(f'{ind}- "{short}":')
                lines.append(f'{ind}  - "Overview": {shelf["url"]}/{slug}/index.md')
                for heading, fn in pages:
                    h = heading.replace('"', '\\"')
                    lines.append(f'{ind}  - "{h}": {shelf["url"]}/{slug}/{fn}')
    (ROOT / "mkdocs.yml").write_text(tpl.rstrip() + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")


def card(link, title, blurb, pages):
    return [
        f"-   **[{title}]({link})**",
        "",
        "    ---",
        "",
        f"    {blurb}",
        "",
        f"    <small>{chapters_label(len(pages))}</small>",
        "",
    ]


def write_shelf(shelf):
    """Write a shelf's landing page: its books as cards under their group headings."""
    books = shelf["built"]
    page = DOCS / shelf["landing"]
    page.parent.mkdir(parents=True, exist_ok=True)
    out = [
        "---",
        "hide:",
        "  - toc",
        "---",
        "",
        f"# {shelf['title']}",
        "",
        f'<p class="lead">{shelf["lead"]}</p>',
        "",
        f'<div class="stats"><span><b>{len(books)}</b> {"book" if len(books) == 1 else "books"}</span>'
        f'<span><b>{chapter_count(books)}</b> {chapters_label(chapter_count(books)).split(" ", 1)[1]}</span>'
        '<span>Edition of <b>December 2026</b></span></div>',
        "",
    ]
    if shelf["guide"]:
        out += ["[New here? Start with the library guide](../guide.md){ .md-button }", ""]
    for group in shelf["groups"]:
        group_books = [b for b in books if b[5] == group]
        if not group_books:
            continue
        out += [f"## {group}", "", '<div class="grid cards" markdown>', ""]
        for _, slug, title, _, blurb, _, pages in group_books:
            out += card(f"../{shelf['url']}/{slug}/index.md", title, blurb, pages)
        out += ["</div>", ""]
    page.write_text("\n".join(out), encoding="utf-8")


def write_home(shelves):
    """Write the home page: one card per shelf, each listing its books."""
    total_books = sum(len(s["built"]) for s in shelves)
    total_pages = sum(chapter_count(s["built"]) for s in shelves)
    if len(shelves) > 1:
        topics = {2: "artificial intelligence and programming",
                  3: "artificial intelligence, programming and security"}.get(len(shelves), "technology")
        lead = (f"Practitioner books on {topics}, from the mathematics underneath every model "
                "and the code underneath every program to building, evaluating, securing and "
                "governing real systems. Free to read, searchable, and written for students, "
                "engineers and researchers.")
    else:
        lead = (f"{plural(total_books, 'practitioner book').capitalize()} on artificial "
                "intelligence, from the mathematics underneath every model to building, "
                "evaluating and governing real systems. Free to read, searchable, and written "
                "for students, engineers and researchers.")
    out = [
        "---",
        "hide:",
        "  - navigation",
        "  - toc",
        "---",
        "",
        "# The AI Library",
        "",
        f'<p class="lead">{lead}</p>',
        "",
        f'<div class="stats"><span><b>{total_books}</b> books</span>'
        + (f'<span><b>{len(shelves)}</b> shelves</span>' if len(shelves) > 1 else "")
        + f'<span><b>{total_pages}</b> chapters and appendices</span>'
        '<span>Edition of <b>December 2026</b></span></div>',
        "",
        "## Shelves",
        "",
        '<div class="grid cards shelves" markdown>',
        "",
    ]
    for shelf in shelves:
        books = shelf["built"]
        out += [
            f"-   **[{shelf['name']}]({shelf['landing']})**",
            "",
            "    ---",
            "",
            f"    {shelf['card']}",
            "",
            f"    <small>{len(books)} {'book' if len(books) == 1 else 'books'} · {chapters_label(chapter_count(books))}</small>",
            "",
        ]
        for group in shelf["groups"]:
            group_books = [b for b in books if b[5] == group]
            if not group_books:
                continue
            out += [f"    **{group}**", ""]
            for _, slug, title, short, _, _, _ in group_books:
                out.append(f"    - [{short}]({shelf['url']}/{slug}/index.md)")
            out.append("")
        out += [f"    [Browse the {shelf['name']} :material-arrow-right:]({shelf['landing']})", ""]
    out += ["</div>", ""]
    if any(s["guide"] for s in shelves):
        label = "New to AI? Start with the library guide" if len(shelves) > 1 else "New here? Start with the library guide"
        out += [f"[{label}](guide.md){{ .md-button }}", ""]
    (DOCS / "index.md").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    shelves = build()
    write_nav(shelves)
    for shelf in shelves:
        write_shelf(shelf)
    write_home(shelves)
    for shelf in shelves:
        print(f"{shelf['name']}: {len(shelf['built'])} books, {chapter_count(shelf['built'])} pages")
