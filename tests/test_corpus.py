"""Corpus word-preservation gate (task 5, the drop-in guarantee).

Every word of every source topic must survive into its rendered Markdown
page (tolerance: 2 free-form gaps per word). The venue layout mirrors the
converter's: ``Site.assign()`` with Task 2's single approved rewrite of the
start page (``starter.md`` → ``index.md``).
"""

import re
from collections import Counter
from pathlib import Path

import lxml.etree as ET

# Task 12 Step 2b: corpus fixture — survives the Writerside deletion.
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "writerside"
TOPICS = FIXTURE / "topics"

WORDS = re.compile(r"[A-Za-zÄÖÜäöüß0-9][0-9A-Za-zÄÖÜäöüß\-_.]*")

# ``%name%`` tokens are template placeholders (Writerside v.list); their
# payloads in this corpus are symbols (🖱, →, ⭐ …), not words. The
# guarantee tracks reader-visible words, so the placeholder syntax itself
# is not a word. Same grammar as ww_to_md.text._VAR_TOKEN (digit-bearing
# names like ``c1`` are variables); uppercase tokens such as the literal
# Windows path ``%APPDATA%`` in Cloud-desktop.topic are content and stay
# counted.
_VAR_TOKEN = re.compile(r"%[a-z_][a-z0-9_]*%")

# DTD entities lxml cannot resolve offline (same map as the renderer's
# parse pre-pass); without it Cloud-desktop.topic does not even parse.
_ENTITIES = {"&percnt;": "&#37;"}


def expected_venue() -> dict[str, str]:
    """The converter's venue layout: ``Site.assign()`` + start-page rewrite."""
    from ww_to_md.site import Site

    site = Site(FIXTURE / "j.tree")
    venue = site.assign()
    start = site.start_page
    if start and start in venue:
        venue[start] = "index.md"
    return venue


def _source_words(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    if path.suffix != ".topic":
        # Plain-Markdown topic: no XML layer, the raw text is the content.
        # Embedded raw XHTML tags (``<step>``, ``<img src=…>``) are markup,
        # not words — strip them like the Markdown side does.
        text = re.sub(r"<[^>\n]+>", " ", text)
        text = re.sub(r"[*`+|#>{}\[\]()]", " ", text)
        return WORDS.findall(_VAR_TOKEN.sub(" ", text))
    for entity, reference in _ENTITIES.items():
        text = text.replace(entity, reference)
    el = ET.fromstring(text.encode("utf-8"), ET.XMLParser(recover=True))
    if el is None:
        return []
    joined = " ".join(t.strip() for t in el.itertext() if t and t.strip())
    return WORDS.findall(_VAR_TOKEN.sub(" ", joined))


def _markdown_words(text: str) -> list[str]:
    # Fenced blocks are copied verbatim and stay counted ("code blocks are
    # copied verbatim, still counted"): they alternate prose/code segments.
    # Raw-HTML stripping applies to prose only — Java generics inside a
    # fence (``Map<String, X>``) are not markup.
    segments = re.split(r"(?m)^[ \t]*```.*$", text)
    pieces = []
    for index, segment in enumerate(segments):
        if index % 2 == 0:
            segment = re.sub(r"<[^>\n]+>", " ", segment)
        pieces.append(re.sub(r"[*`+|#>{}\[\]()]", " ", segment))
    return WORDS.findall(" ".join(pieces))


def test_real_corpus_loses_no_words(tmp_path):
    from ww_to_md.cli import write_docs

    out = tmp_path / "docs"
    rc = write_docs([TOPICS], out, copy_assets=False)
    assert rc == 0
    missing = {}
    for topic, rel in expected_venue().items():
        src = TOPICS / topic
        want = Counter(_source_words(src))
        got = Counter(_markdown_words((out / rel).read_text(encoding="utf-8")))
        lost = {w: n for w, n in want.items() if n > got[w] + 2}  # tolerance: 2 free-form gaps per word
        if lost:
            missing[topic] = sorted(lost)[:10]
    assert missing == {}, missing


def test_real_corpus_leaks_no_defined_variables(tmp_path):
    """Post-condition (review round 1): every ``%name%`` token that a
    ``v.list`` or topic-level ``<var>`` defines must be substituted — a
    leak lands in emitted anchors/headings verbatim. Undefined tokens
    (e.g. the literal Windows path ``%APPDATA%``) are content and stay.
    """
    from ww_to_md.cli import write_docs

    out = tmp_path / "docs"
    assert write_docs([TOPICS], out, copy_assets=False) == 0

    # Defined names: v.list plus every topic's top-level ``<var>`` children.
    defined = set(build_vars_vlist())
    for source in sorted(TOPICS.glob("*.topic")):
        text = source.read_text(encoding="utf-8")
        for entity, reference in _ENTITIES.items():
            text = text.replace(entity, reference)
        root = ET.fromstring(text.encode("utf-8"), ET.XMLParser(recover=True))
        if root is not None and root.tag == "topic":
            defined.update(var.get("name") for var in root.findall("var")
                           if var.get("name"))

    leaked: dict[str, set[str]] = {}
    for page in out.rglob("*.md"):
        for match in re.finditer(r"%([a-z_][a-z0-9_]*)%", page.read_text(encoding="utf-8")):
            if match.group(1) in defined:
                leaked.setdefault(page.relative_to(out).as_posix(), set()).add(match.group(1))
    assert leaked == {}, leaked


def build_vars_vlist() -> dict[str, str]:
    """The instance variables (``Writerside/v.list``)."""
    from ww_to_md.text import build_vars

    return build_vars(FIXTURE / "v.list")


def _headings_outside_fences(text: str) -> list[str]:
    """Heading lines (``^#… ``) of *text*, skipping fenced blocks — bash/
    java comments inside fences are not headings."""
    return [line for line in _lines_outside_fences(text) if re.match(r"#{1,6} ", line)]


def _lines_outside_fences(text: str) -> list[str]:
    """*text*'s lines with fenced code blocks skipped."""
    lines: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return lines


def test_real_corpus_titles_are_h1_and_unique(tmp_path):
    """R-16 post-condition: every converted page starts with a level-1
    title and no page carries a second ``# `` heading (no duplicate
    page-title headings in the built site)."""
    from ww_to_md.cli import write_docs

    out = tmp_path / "docs"
    assert write_docs([TOPICS], out, copy_assets=False) == 0
    offenders: dict[str, list[str]] = {}
    for page in sorted(out.rglob("*.md")):
        headings = _headings_outside_fences(page.read_text(encoding="utf-8"))
        problems = []
        if not headings or not headings[0].startswith("# "):
            problems.append(f"first heading not H1: {headings[:1]}")
        extra = [h for h in headings if h.startswith("# ")]
        if len(extra) > 1:
            problems.append(f"{len(extra)} H1s: {extra[:3]}")
        if problems:
            offenders[page.relative_to(out).as_posix()] = problems
    assert offenders == {}, offenders


def test_real_corpus_deep_page_chapters_are_h2(tmp_path):
    """R-16 covering test: a depth-3 venue page takes its title as ``#``
    and its top-level chapters as ``##`` (the old web help's flat scheme)."""
    from ww_to_md.cli import write_docs

    out = tmp_path / "docs"
    assert write_docs([TOPICS], out, copy_assets=False) == 0
    text = (out / "user-interface" / "nodes" / "adding-nodes.md").read_text(encoding="utf-8")
    assert text.startswith("# Adding nodes\n")
    headings = _headings_outside_fences(text)
    assert headings[0] == "# Adding nodes"
    assert "## Add nodes panel" in headings
    assert "## Find matching node dialog" in headings


def test_real_corpus_has_no_internal_gitlab_urls(tmp_path):
    """R-19 post-condition: the internal GitLab host never reaches the
    published docs (link hrefs, naked-URL labels, image URLs)."""
    from ww_to_md.cli import write_docs

    out = tmp_path / "docs"
    assert write_docs([TOPICS], out, copy_assets=False) == 0
    hits = [page.relative_to(out).as_posix() for page in sorted(out.rglob("*.md"))
            if "asb-git.hki-jena.de" in page.read_text(encoding="utf-8")]
    assert hits == [], hits


def test_real_corpus_table_rows_are_intact(tmp_path):
    """[M32]/[M13] post-condition: every GFM table row is one line — a
    ``|``-starting line always ends with ``|`` (a ``<br>`` inside a cell
    must not split the row) — and the expressions operators row that
    regressed keeps all five columns on one line."""
    from ww_to_md.cli import write_docs

    out = tmp_path / "docs"
    assert write_docs([TOPICS], out, copy_assets=False) == 0
    broken: dict[str, list[int]] = {}
    for page in sorted(out.rglob("*.md")):
        numbers = [n for n, line in enumerate(_lines_outside_fences(page.read_text(encoding="utf-8")), 1)
                   if line.startswith("|") and not line.endswith("|")]
        if numbers:
            broken[page.relative_to(out).as_posix()] = numbers
    assert broken == {}, broken

    operators = [line for line in _lines_outside_fences(
        (out / "concepts" / "expressions.md").read_text(encoding="utf-8"))
        if line.startswith("| 9 ")]
    assert len(operators) == 1
    assert "x @ y" in operators[0] and "x AT y" in operators[0]
    assert operators[0].endswith("|")
