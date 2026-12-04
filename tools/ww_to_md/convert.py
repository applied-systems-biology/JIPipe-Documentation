"""Writerside XHTML → Markdown renderer (Material for MkDocs dialect).

The rendering rules follow the task-4 table: inline markers via an open
stack, GFM pipe tables, Material admonitions/tabs/grid cards, and the
dark-mode image pairing from spec §5.3. ``inject_title`` and
``expand_includes`` run before rendering; ``normalize_markdown`` cleans
up after it.

Rendering-table addition (R-10(d)): a ``def`` outside a ``deflist``
(the table defines ``def`` only as a deflist item) falls back to a
bold lead-in — ``**Title**`` term + ``:   `` body — so the brief's
bare-def test holds; corpus defs all sit inside deflists and keep the
backticked term.
"""

from __future__ import annotations

import os
import re
import textwrap
from collections.abc import Mapping
from pathlib import Path

from lxml import etree

from .text import INLINE, BLOCK, close_open_inline, normalize_text, subst

#: Writerside DTD entities lxml cannot resolve offline (recover mode would
#: silently drop them, losing content such as ``%APPDATA%``).
_ENTITIES = {"&percnt;": "&#37;"}

#: XML prolog and DOCTYPE, stripped before the tolerant parse. Inside the
#: synthetic ``<ww-body>`` root of ``_parse_full`` a ``<!DOCTYPE>`` is
#: bogus markup: libxml2's recover mode then treats even the *predefined*
#: entities (``&lt;``, ``&gt;``, ``&amp;``) as unresolved references and
#: silently drops them — losing ``<``/``>``/``&`` from code blocks, tables,
#: and control labels (task-11 reading pass, batch 1). Neither the corpus
#: nor loose Markdown sources carry an internal DTD subset, so a plain
#: ``<!DOCTYPE … >`` cover is enough.
_XML_PROLOG = re.compile(r"^(?:\s*<\?xml\b[^?]*\?>)?(?:\s*<!DOCTYPE\b[^>]*>)?\s*")

#: A raw ``<`` inside a double-quoted attribute value (ill-formed XML the
#: Writerside editor tolerates — e.g. R-integration's ``title="<Returns>"``).
#: libxml2's recover mode re-syncs after each one and *degrades the rest of
#: the document*, dropping ``&lt;``/``&gt;``/``&amp;`` entities from later
#: text nodes; escaping them up front keeps the parse well-formed.
_BAD_ATTR_LT = re.compile(r'([a-zA-Z-]+\s*=\s*")([^"<]*<[^"]*)(")')

_INLINE_EXTRA = frozenset({"b", "i", "span", "br", "abbr", "resource"})

#: Opening Markdown marker per inline tag (closed by the same marker).
_MARKER: dict[str, str] = {
    "emphasis": "*",
    "strong": "**",
    "control": "**",
    "b": "**",
    "i": "*",
    "code": "`",
    "path": "`",
    "shortcut": "++",
}

#: Tab captions for tabs whose first child is a language code block.
_LANG_TITLES = {"python": "Python", "r": "R", "java": "Java", "bash": "Bash", "sh": "Bash"}

_H1_LINE = re.compile(r"[ \t]*#[ \t]+([^\n]*)\n")

#: Blocks that must never be glued onto a marker line ("1. ```java" is
#: literal text and ":   ```java"/":   | A |" break the construct): fenced
#: code — with or without a language token, hence no word boundary after
#: the backticks — and tables (raw-HTML fallback or GFM pipe shape).
_MARKER_UNSAFE = re.compile(r"^\s*(```|<table)")

#: A ``<shortcut>``'s ``+`` separator: a ``+`` only separates when text
#: (possibly after spaces) follows, so ``Ctrl + Numpad+`` keeps its
#: key-internal trailing ``+`` inside the chip.
_SHORTCUT_SPLIT = re.compile(r"\+\s*(?=[^\s+])")


def _shortcut_key(token: str) -> str:
    """One shortcut token as a quoted pymdownx-keys literal chip.

    Quoting renders any text — phrases, glyphs, ``Numpad+``, authored
    casing — as one chip, like the old web-help's ``<kbd
    class="keystroke">``. Bare key names would lowercase the text and
    merge adjacent words in the Markdown source, so the corpus gate
    would lose ``Ctrl``/``Z`` from ``Ctrl + Z``.
    """
    escaped = token.replace("\\", "\\\\").replace('"', '\\"').replace("+", "\\+")
    return f'"{escaped}"'


#: Internal infrastructure hosts never reach the published docs (R-19):
#: link/image URLs are rewritten to their public counterparts, keeping
#: the remaining path.
_PUBLIC_HOSTS = {
    "asb-git.hki-jena.de/RGerst/jipipe": "github.com/applied-systems-biology/jipipe",
}


def _public_url(url: str) -> str:
    """Rewrite internal hosts in *url* to their public counterparts.

    A rewritten URL also loses GitLab's ``/-/`` path segment (R-19a):
    ``…/jipipe/-/tree/master/…`` is a 404 on GitHub, whose tree/blob
    URLs carry no such segment. Only rewritten URLs are normalized —
    every other host keeps its path untouched.
    """
    for internal, public in _PUBLIC_HOSTS.items():
        if internal in url:
            return url.replace(internal, public).replace("/-/", "/")
    return url


def _is_marker_unsafe(block: str) -> bool:
    if _MARKER_UNSAFE.match(block):
        return True
    if block.startswith("|"):
        return re.search(r"^\| --", block, re.M) is not None  # GFM pipe table
    return False


def _img_starts_line(run: list[tuple[str, object]]) -> bool:
    """True when an ``<img>`` about to be rendered sits at a line start.

    The old web-help renders a line-starting image as a figure-level
    ``<figure>`` block, while an image embedded *mid-line* — text
    continues on the same line before it, e.g. the small data-type
    icons — stays inline inside the run's paragraph (task-11 reading
    pass, batch 2). An image with no preceding content in the container
    starts the line by definition.
    """
    if not run:
        return True
    kind, value = run[-1]
    if kind != "t":
        return False  # directly after an element: same line
    return value.split("\n")[-1].strip() == ""


def _img_is_block(run: list[tuple[str, object]], img: etree._Element) -> bool:
    """True when *img* stands alone on its source line (figure block).

    Line-starting images with nothing else on that line render as a
    ``<figure>`` block in the old web-help; an image with content
    continuing on the same line — before *or* after it, e.g. the
    toolbar-reference icons followed by ``or ++F1++`` on one line —
    stays inline inside the run's paragraph (task-11 reading pass,
    batch 2; verified against every non-``<p>`` image of the corpus).
    """
    if not _img_starts_line(run):
        return False
    tail = img.tail or ""
    if tail.split("\n", 1)[0].strip():
        return False  # text continues on the img's line
    if "\n" not in tail:
        sibling = img.getnext()
        while sibling is not None and not isinstance(sibling.tag, str):
            sibling = sibling.getnext()
        if sibling is not None and (sibling.tag in INLINE or sibling.tag in _INLINE_EXTRA):
            return False  # an inline element continues the img's line
    return True


def _strip_trailing(line: str) -> str:
    """Strip trailing whitespace, keeping the two-space hard-break marker."""
    return re.sub(r"[ \t]+$", lambda run: "  " if run.group(0) == "  " else "", line)


class UnknownTag(Exception):
    """Raised by the renderer for a tag without a rendering rule."""

    def __init__(self, tag: str, title: str | None = None):
        super().__init__(tag)
        self.tag = tag
        self.title = title


def _parse(text: str) -> etree._Element | None:
    """Parse XHTML tolerantly; returns None when nothing usable remains."""
    for entity, reference in _ENTITIES.items():
        text = text.replace(entity, reference)
    text = _BAD_ATTR_LT.sub(
        lambda m: m.group(1) + m.group(2).replace("<", "&lt;").replace(">", "&gt;") + m.group(3),
        text,
    )
    try:
        return etree.fromstring(text.encode("utf-8"), etree.XMLParser(recover=True))
    except etree.XMLSyntaxError:
        return None


def _text_volume(root: etree._Element) -> int:
    return sum(len(text) for text in root.itertext())


def _parse_full(text: str) -> etree._Element | None:
    """Parse tolerantly, preferring the parse that keeps the most text.

    Loose Markdown-ish sources mix bare text with several top-level
    elements; libxml2's recover mode then keeps only the *first* element
    and silently discards every following sibling. Re-parsing inside a
    synthetic ``<ww-body>`` root keeps all elements and text runs, so it
    wins whenever the direct parse lost content. Well-formed documents
    parse identically either way and keep their original root (equal
    text volume → direct parse), preserving the
    ``<section-starting-page>`` root handling.

    The XML prolog/DOCTYPE is stripped first: inside ``<ww-body>`` the
    DOCTYPE is bogus markup, and recover mode then drops even the
    predefined entities (``&lt;``, ``&gt;``, ``&amp;``) — silently losing
    characters. Without it the leaked ``!DOCTYPE …`` text also inflates
    the wrapped volume, making the mangled parse win for every
    DOCTYPE-carrying topic.
    """
    direct = _parse(_XML_PROLOG.sub("", text, count=1))
    wrapped = _parse(f"<ww-body>{_XML_PROLOG.sub('', text, count=1)}</ww-body>")
    if direct is None:
        return wrapped
    if wrapped is None:
        return direct
    return wrapped if _text_volume(wrapped) > _text_volume(direct) else direct


def _slug(title: str) -> str:
    """MkDocs-style anchor: lowercase, alphanumerics and hyphens."""
    slug = re.sub(r"\s+", "-", title.strip().lower())
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    return slug or "section"


def _indent(text: str, width: int) -> str:
    pad = " " * width
    return "\n".join(pad + line if line.strip() else line for line in text.split("\n"))


def inject_title(xhtml: str, title: str | None, source_stem: str) -> str:
    """Ensure the document starts with a level-1 page title.

    A source-owned top-level H1 wins verbatim (R-16): its text and level
    are kept — never replaced, never re-leveled. Only a source *without*
    an H1 gets ``# {title}`` (the tree title) prepended. A ``<topic
    title="…">`` equal to *title* suppresses injection (the renderer
    takes the title from the ``page_title`` argument, never from the
    attribute). Unparseable input (e.g. an already-Markdown page) is
    handled on the raw text.
    """
    if not title:
        return xhtml
    stripped = xhtml.lstrip()
    if _H1_LINE.match(stripped):
        return xhtml
    root = _parse(xhtml)
    if root is not None and isinstance(root.tag, str) and root.tag == "topic" and root.get("title") == title:
        return xhtml
    return f"# {title}\n\n{xhtml}"


def expand_includes(xhtml: str, titles: Mapping[str, str], variables: Mapping[str, str],
                    sources: Mapping[str, str], notes: list[str] | None = None) -> str:
    """Inline every ``<include>`` from its source topic.

    ``titles`` maps an element id to the topic file holding it; the
    ``from`` attribute is the fallback. The include's ``<var>`` children
    substitute ``%name%`` tokens in the copied fragment's ``id``
    attributes (Writerside's parameterized ids, e.g.
    ``data_storage_info%id_postfix%`` — matched by their base name).
    Unresolvable includes are left in place and reported via *notes*.
    """
    if "<include" not in xhtml:
        return xhtml
    root = _parse(xhtml)
    if root is None:
        return xhtml
    for include in list(root.iter("include")):
        element_id = include.get("element-id")
        if not element_id:
            raise ValueError("include: element-id required")
        local_vars = {v.get("name"): v.get("value") or "" for v in include.findall("var")}
        source_name = titles.get(element_id) or include.get("from")
        source_text = sources.get(source_name) if source_name else None
        if not source_text:
            if notes is not None:
                notes.append(f"include: source {source_name!r} not found for element-id {element_id!r}")
            continue
        source_root = _parse(source_text)
        target = None
        if source_root is not None:
            for el in source_root.iter():
                if isinstance(el.tag, str) and el.get("id"):
                    if el.get("id") == element_id or el.get("id").split("%")[0] == element_id:
                        target = el
                        break
        if target is None:
            if notes is not None:
                notes.append(f"include: element-id {element_id!r} not found in {source_name!r}")
            continue
        copy = etree.fromstring(etree.tostring(target), etree.XMLParser(recover=True))
        for el in copy.iter():
            if el.get("id"):
                el.set("id", subst(el.get("id"), local_vars))
        if include.getparent() is not None:
            include.getparent().replace(include, copy)
        if notes is not None:
            notes.append(f"include: inlined {element_id!r} from {source_name!r} {local_vars or ''}".rstrip())
    return etree.tostring(root, encoding="unicode")


def normalize_markdown(md: str) -> str:
    """Tidy rendered Markdown outside fenced blocks.

    Trailing whitespace is stripped and runs of 3+ newlines collapse to
    a single blank line; fenced code blocks pass through untouched. A
    line ending in *exactly two* spaces keeps them: that is a Markdown
    hard break (Python-Markdown has no backslash form — a trailing
    backslash renders literally), and list/step items rely on it to
    keep continuation blocks inside the item. A single trailing newline
    is ensured.
    """
    lines: list[str] = []
    in_fence = False
    for line in md.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            lines.append(line.rstrip())
            continue
        lines.append(line if in_fence else _strip_trailing(line))
    collapsed: list[str] = []
    blanks = 0
    in_fence = False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            blanks = 0
            collapsed.append(line)
            continue
        if not in_fence and not line:
            blanks += 1
            if blanks >= 2:
                continue
        else:
            blanks = 0
        collapsed.append(line)
    text = "\n".join(collapsed)
    if text.strip():
        return text.rstrip("\n") + "\n"
    return ""


class Converter:
    """Renders one Writerside XHTML document into Material Markdown."""

    def __init__(self, venue: Mapping[str, str], variables: Mapping[str, str],
                 transforms=(), dry_run: bool = False):
        self.venue = venue
        self.variables = variables
        self.transforms = tuple(transforms)
        self.dry_run = dry_run
        self.notes: list[str] = []
        self.current_source: str = ""
        self.current_fmt: str = "md"
        self.current_page_dir: str = "."
        self.anchors: list[tuple[int, str]] = []
        self._open: list[str] = []
        self._heading_level = 1
        self._page_images: set[str] = set()

    # ------------------------------------------------------------------ top

    def convert_text(self, xhtml: str, source: str, page_title: str | None = None,
                     heading_level: int = 1) -> str:
        """Full document → Markdown.

        Applies ``inject_title``, then ``expand_includes``, then the
        renderer, then trailing-whitespace cleanup. A leading injected
        H1 becomes the page heading at *heading_level*.
        """
        self.current_source = source
        # Task 5 passes the topic file name; the venue placement gives the
        # real page directory for link/asset relativity.
        self.current_page_dir = os.path.dirname(self.venue.get(source) or source)
        self._heading_level = heading_level
        # Topic-level ``<var>`` definitions (direct ``<topic>`` children)
        # scope their values to this one topic — Writerside's per-topic
        # defaults (e.g. an empty ``id_postfix``). Merged over the instance
        # variables; each conversion owns its map, so nothing leaks across
        # topics.
        root = _parse(xhtml)
        if root is not None and isinstance(root.tag, str) and root.tag == "topic":
            topic_vars = {var.get("name"): var.get("value") or ""
                          for var in root.findall("var") if var.get("name")}
            if topic_vars:
                self.variables = {**self.variables, **topic_vars}
        xhtml = inject_title(xhtml, page_title, Path(source).stem)

        h1 = None
        match = _H1_LINE.match(xhtml)
        if match:
            h1 = match.group(1).strip()
            xhtml = xhtml[match.end():]

        xhtml = expand_includes(xhtml, {}, self.variables, {self.current_source: xhtml},
                                notes=self.notes)

        parts: list[str] = []
        if h1 is not None:
            parts.append(self._heading_line(h1, heading_level))
        elif page_title:
            parts.append(self._heading_line(subst(page_title, self.variables), heading_level))

        root = _parse_full(xhtml)
        if root is None:
            body = xhtml.strip()
            if body:
                self.notes.append(f"{source}: not XML; passed through as Markdown")
                parts.append(body)
        else:
            self._collect_images(root)
            if isinstance(root.tag, str) and root.tag == "section-starting-page":
                # Markdown starting pages embed the block after their H1;
                # the recovered root is the block itself.
                parts.append(self.render_element(root))
            else:
                parts.extend(self.render_children(root))
        return normalize_markdown("\n\n".join(p for p in parts if p))

    def _heading_line(self, title: str, level: int) -> str:
        title = subst(title, self.variables).strip()
        self.anchors.append((level, _slug(title)))
        return f"{'#' * level} {title}"

    def _collect_images(self, root: etree._Element) -> None:
        self._page_images = {
            os.path.basename(img.get("src") or "")
            for img in root.iter("img") if img.get("src")
        }

    # -------------------------------------------------------------- blocks

    def render_children(self, el: etree._Element) -> list[str]:
        """Render *el*'s children in block context.

        Inline runs between block elements are wrapped into paragraphs
        (spec §5.2) so bare text is never dropped. A direct-child
        ``<img>`` of a non-``<p>`` container that stands alone on its
        source line is its own block — the old web-help renders it as a
        ``<figure>`` (task-11 reading pass, batch 2). An image with
        content continuing on its line (e.g. the small data-type icons,
        or the toolbar-reference ``[icon] or ++F1++`` shape) stays in
        the run's paragraph; images inside a ``<p>`` are always inline.
        """
        blocks: list[str] = []
        run: list[tuple[str, object]] = []

        def flush() -> None:
            if run:
                text = self._render_inline_run(run)
                if text.strip():
                    blocks.append(text)
                run.clear()

        if el.text:
            run.append(("t", el.text))
        for child in el:
            if not isinstance(child.tag, str):
                continue
            if child.tag == "img" and el.tag != "p" and _img_is_block(run, child):
                flush()
                # ``_render_img`` directly (not ``render_element``): it
                # already emits its own anchor prefix, which the generic
                # wrapper would prepend a second time.
                blocks.append(self._render_img(child))
            elif child.tag in INLINE or child.tag in _INLINE_EXTRA:
                run.append(("e", child))
            else:
                flush()
                blocks.append(self.render_element(child))
            if child.tail:
                run.append(("t", child.tail))
        flush()
        return blocks

    def render_element(self, el: etree._Element) -> str:
        method = getattr(self, "_render_" + el.tag.replace("-", "_"), None)
        if method is None:
            raise UnknownTag(el.tag)
        rendered = method(el)
        # Headings keep their ids via ``{ #… }`` (``_render_chapter``);
        # every other id-bearing block would lose its anchor, so an
        # explicit raw-HTML anchor keeps in-page ``#…`` links resolvable.
        if el.tag != "chapter":
            prefix = self._anchor_prefix(el)
            if prefix:
                rendered = f"{prefix}\n\n{rendered}"
        return rendered

    def _anchor_prefix(self, el: etree._Element) -> str:
        """``<a id="…"></a>`` for a non-heading element that carries an id.

        The id is substituted (topic-level ``%var%`` tokens resolve) and
        MkDocs registers anchors from any raw-HTML ``id`` attribute, so
        this keeps source ids (img, tab, …) linkable. Empty after
        substitution (e.g. an id that *is* an empty var) → no anchor.
        """
        element_id = subst(el.get("id") or "", self.variables)
        return f'<a id="{element_id}"></a>' if element_id else ""

    def _render_topic(self, el: etree._Element) -> str:
        return "\n\n".join(self.render_children(el))

    def _render_chapter(self, el: etree._Element) -> str:
        level = self._heading_level + 1
        title = subst(el.get("title") or el.get("id") or "Untitled", self.variables).strip()
        element_id = subst(el.get("id") or "", self.variables) or None
        self.anchors.append((level, element_id or _slug(title)))
        head = f"{'#' * level} {title}"
        if element_id:
            head += f" {{ #{element_id} }}"
        outer = self._heading_level
        self._heading_level = level
        try:
            body = self.render_children(el)
        finally:
            self._heading_level = outer
        return "\n\n".join([head, *body])

    def _render_p(self, el: etree._Element) -> str:
        return "\n\n".join(self.render_children(el))

    def _admonition(self, el: etree._Element, kind: str, name: str | None = None) -> str:
        head = f"!!! {kind}" + (f' "{name}"' if name else "")
        inner = "\n\n".join(self.render_children(el))
        if not inner.strip():
            return head
        return f"{head}\n\n{_indent(inner, 4)}"

    def _render_tip(self, el): return self._admonition(el, "tip")

    def _render_note(self, el): return self._admonition(el, "note")

    def _render_warning(self, el): return self._admonition(el, "warning")

    def _render_todo(self, el): return self._admonition(el, "warning", "Todo")

    def _render_list(self, el: etree._Element) -> str:
        ordered = el.get("type") == "decimal"
        items = []
        for index, li in enumerate(el.findall("li"), 1):
            marker = f"{index}. " if ordered else "- "
            items.append(marker + self._item_content(li))
        return "\n".join(items)

    def _render_ul(self, el: etree._Element) -> str:
        """Raw-HTML unordered list (loose-Markdown sources embed XHTML)."""
        return self._render_list(el)

    def _render_ol(self, el: etree._Element) -> str:
        """Raw-HTML ordered list (loose-Markdown sources embed XHTML)."""
        ordered = _wrap("list", list(el))
        ordered.set("type", "decimal")
        return self._render_list(ordered)

    def _render_li(self, el: etree._Element) -> str:
        """A bare ``<li>`` outside a list renders as one unordered item."""
        return self._render_list(_wrap("ul", [el]))

    def _item_content(self, el: etree._Element) -> str:
        """Content of a list item: first block on the marker line."""
        blocks = [b for b in self.render_children(el) if b.strip()]
        if not blocks:
            return ""
        first, *rest = blocks
        if rest:
            first += "  "  # hard break; normalize_markdown keeps exactly two spaces
        return "\n".join([first, *(_indent(b, 4) for b in rest)])

    def _render_deflist(self, el: etree._Element) -> str:
        return "\n\n".join(self._def_item(d) for d in el.findall("def"))

    def _def_item(self, el: etree._Element) -> str:
        """Definition-list item inside a ``<deflist>``: backticked term."""
        return self._def_markdown(el, f"`{subst(el.get('title') or '', self.variables).strip()}`")

    def _render_def(self, el: etree._Element) -> str:
        """Generic ``<def>`` entry (outside a ``<deflist>``): bold term.

        The rendering table defines ``def`` only inside a deflist; the
        brief's own inline test requires a bare def to carry a bold
        term, so a standalone def degrades to a bold term paragraph
        (see task-4-report.md).
        """
        title = subst(el.get("title") or "", self.variables).strip()
        return self._def_markdown(el, f"**{title}**" if title else "")

    def _def_markdown(self, el: etree._Element, term: str) -> str:
        blocks = [b for b in self.render_children(el) if b.strip()]
        if not blocks:
            return term
        first, *rest = blocks
        if _is_marker_unsafe(first):
            # A fence/table first block goes below the definition marker at
            # the 4-space definition indent. The marker line keeps exactly
            # two trailing spaces — normalize_markdown preserves them, and a
            # bare ":" would no longer parse as a def_list definition.
            body = "\n\n".join(_indent(b, 4) for b in blocks)
            return f"{term}\n\n:  \n{body}" if term else body
        indented = _indent("\n\n".join(blocks), 4)
        first_line, *rest_lines = indented.split("\n")
        definition = "\n".join([":   " + first_line[4:], *rest_lines])
        return f"{term}\n\n{definition}" if term else definition

    def _render_procedure(self, el: etree._Element) -> str:
        items = []
        for index, step in enumerate(el.findall("step"), 1):
            title = subst(step.get("title") or "", self.variables).strip()
            head = f"{index}. **{title}**" if title else f"{index}."
            blocks = [b for b in self.render_children(step) if b.strip()]
            items.append(self._marker_blocks(head, blocks))
        body = "\n".join(items)
        # A titled procedure carries its own heading (Writerside renders it
        # above the steps; the old web help shows it as an <h3> inside
        # ``procedure-steps``) — without it the section heading is lost
        # (task-11 reading pass: ImageJ-update-site, Manual-installation).
        title = subst(el.get("title") or "", self.variables).strip()
        if not title:
            return body
        level = self._heading_level + 2
        element_id = subst(el.get("id") or "", self.variables) or None
        self.anchors.append((level, element_id or _slug(title)))
        head = f"{'#' * level} {title}"
        if element_id:
            head += f" {{ #{element_id} }}"
        return f"{head}\n\n{body}"

    def _marker_blocks(self, head: str, blocks: list[str]) -> str:
        """A step's marker line plus its content blocks.

        A fence or table as the first block must not be glued onto the
        marker ("1. ```java" is literal text, not a fence): it moves to
        its own line, indented 4 spaces into the item — verified against
        pymdownx/superfences, which accepts the 4-space indent inside
        the <li> while 3 spaces lets the fence fall out of the list.
        Otherwise the first block sits on the marker line and further
        blocks follow after a two-space hard break (kept alive by
        normalize_markdown).
        """
        if not blocks:
            return head
        first, *rest = blocks
        if _is_marker_unsafe(first):
            return "\n\n".join([head, *(_indent(b, 4) for b in blocks)])
        line = f"{head} {first}"
        if rest:
            line += "  "  # hard break; normalize_markdown keeps exactly two spaces
        return "\n".join([line, *(_indent(b, 4) for b in rest)])

    def _render_step(self, el: etree._Element) -> str:
        return self._render_procedure(_wrap("procedure", [el]))

    def _render_tabs(self, el: etree._Element) -> str:
        parts = []
        for tab in el.findall("tab"):
            title = subst(tab.get("title") or "", self.variables).strip() or self._caption_of(tab)
            inner = "\n\n".join(b for b in self.render_children(tab) if b.strip())
            anchor = self._anchor_prefix(tab)
            if anchor:
                inner = f"{anchor}\n\n{inner}" if inner else anchor
            body = _indent(inner, 4) if inner else ""
            parts.append(f'=== "{title}"\n\n{body}'.rstrip())
        return "\n\n".join(parts)

    def _render_tab(self, el: etree._Element) -> str:
        return self._render_tabs(_wrap("tabs", [el]))

    def _caption_of(self, tab: etree._Element) -> str:
        """Tab caption for tabs whose first child is a language code block."""
        for child in tab:
            if isinstance(child.tag, str) and child.tag == "code-block":
                lang = (child.get("lang") or "").strip()
                return _LANG_TITLES.get(lang.lower(), lang) if lang else ""
            break
        return ""

    def _render_code_block(self, el: etree._Element) -> str:
        if el.get("collapsible"):
            self.notes.append(f"{self.current_source}: code-block collapsible attribute dropped")
        text = el.text or ""
        for child in el:
            text += child.text or ""
            text += child.tail or ""
        code = textwrap.dedent(text).strip("\n")
        info = (el.get("lang") or "").strip()
        caption = el.get("caption")
        if caption:
            info = (info + f' title="{caption}"').strip()
        fence = "```" + info
        return f"{fence}\n{code}\n```" if code else f"{fence}\n```"

    def _render_table(self, el: etree._Element) -> str:
        rows = el.findall("tr")
        if not rows:
            return ""
        counts = [len(tr.findall("td")) for tr in rows]
        if len(set(counts)) > 1:
            self.notes.append(f"{self.current_source}: ragged table → raw HTML fallback")
            return etree.tostring(el, encoding="unicode")
        grid = [[self._cell(td) for td in tr.findall("td")] for tr in rows]
        width = max(counts)
        grid = [row + [""] * (width - len(row)) for row in grid]
        lines = ["| " + " | ".join(grid[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
        both = (el.get("style") or "") == "both"
        for row in grid[1:]:
            cells = list(row)
            if both and cells and cells[0]:
                cells[0] = f"**{cells[0]}**"
            lines.append("| " + " | ".join(cells) + " |")
        return "\n".join(lines)

    def _cell(self, td: etree._Element) -> str:
        text = self.render_inline_as_block(td).replace("|", "\\|")
        # A ``<br>`` inside a GFM cell must not become a newline — it
        # would split the row and shift the columns. Emit raw ``<br>``
        # HTML (valid inside cells) and flatten any other newline that
        # would break the single-line row shape.
        text = text.replace("  \n", "<br>").replace("\n", " ")
        return text.strip()

    def _render_hr(self, el: etree._Element) -> str:
        return "---"

    def _render_misc(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: <misc> dropped")
        return ""

    def _render_include(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: unresolved <include> dropped")
        return ""

    def _render_var(self, el: etree._Element) -> str:
        return ""

    def _render_title(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: stray <title> dropped")
        return ""

    def _render_description(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: stray <description> dropped")
        return ""

    def _render_category(self, el: etree._Element) -> str:
        return "\n\n".join(self.render_children(el))

    def _render_seealso(self, el: etree._Element) -> str:
        links = [self._render_a(a) for a in el.iter("a")]
        body = "\n".join(f"- {link}" for link in links if link)
        return f"## Related topics\n\n{body}" if body else "## Related topics"

    def _render_spotlight(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: <spotlight> outside a starting page")
        return self._grid(self._spotlight_cards(el))

    def _render_primary(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: <primary> outside a starting page")
        return self._grid(self._group_cards(el, "primary"))

    def _render_secondary(self, el: etree._Element) -> str:
        self.notes.append(f"{self.current_source}: <secondary> outside a starting page")
        return self._grid(self._group_cards(el, "secondary"))

    def _render_section_starting_page(self, el: etree._Element) -> str:
        cards: list[list[str]] = []
        hero_title = hero_description = None
        for child in el:
            tag = child.tag
            if tag == "title":
                hero_title = child
            elif tag == "description":
                hero_description = child
            elif tag == "spotlight":
                cards.extend(self._spotlight_cards(child))
            elif tag in ("primary", "secondary"):
                cards.extend(self._group_cards(child, tag))
            else:
                self.render_element(child)  # misc &c.: dispatched for their notes/drops
        if hero_title is not None or hero_description is not None:
            card = []
            if hero_title is not None:
                card.append(f"<h3>{normalize_text(subst(hero_title.text or '', self.variables))}</h3>")
            card.append("---")
            if hero_description is not None:
                text = self.render_inline_as_block(hero_description).strip()
                if text:
                    card.append(text)
            cards.insert(0, [block for block in card if block])
        return self._grid(cards)

    @staticmethod
    def _grid(cards: list[list[str]]) -> str:
        rendered = []
        for card in cards:
            first, *rest = card
            body = "\n\n".join([first, *(_indent(b, 4) for b in rest)]) if rest else first
            rendered.append(f"-   {body}")
        return "\n\n".join(["<div class=\"grid cards\" markdown>", *rendered, "</div>"])

    def _spotlight_cards(self, el: etree._Element) -> list[list[str]]:
        cards = []
        for a in el.findall("a"):
            summary = subst(a.get("summary") or "", self.variables).strip()
            label = self._inline_label(a)
            card = [f"**{label}**", "---"]
            if summary:
                card.append(f"*{summary}*")
            card.append(f"[:octicons-arrow-right-24: {label}]({self._resolve_href(a)})")
            cards.append(card)
        return cards

    def _group_cards(self, el: etree._Element, kind: str) -> list[list[str]]:
        title_el = el.find("title")
        head = (f"<h3>{normalize_text(subst(title_el.text or '', self.variables))}</h3>"
                if title_el is not None else "")
        suffix = " .md-button--primary" if kind == "primary" else ""
        card = [block for block in [head, "---"] if block]
        for a in el.findall("a"):
            summary = subst(a.get("summary") or "", self.variables).strip()
            if summary:
                card.append(f"*{summary}*")
            href = self._resolve_href(a)
            card.append(f"[:octicons-arrow-right-24: {self._inline_label(a)}]({href}){{ .md-button{suffix} }}")
        return [card] if card else []

    # -------------------------------------------------------------- inline

    def render_inline_as_block(self, el: etree._Element) -> str:
        """Block content flattened to one inline string (cells, steps)."""
        if el.tag == "deflist":
            return " ".join(self.render_inline_as_block(d) for d in el.findall("def"))
        if el.tag == "def":
            title = subst(el.get("title") or "", self.variables).strip()
            body = self.render_inline_as_block(_wrap("span", list(el), text=el.text))
            return f"`{title}`: {body}" if title else body
        if el.tag == "list":
            return " ".join(self.render_inline_as_block(li) for li in el.findall("li"))
        pieces = []
        if el.text and el.text.strip():
            pieces.append(self._text_piece(el.text))
        for child in el:
            if not isinstance(child.tag, str):
                continue
            if child.tag in INLINE or child.tag in _INLINE_EXTRA:
                pieces.append(self._render_inline_element(child))
            else:
                pieces.append(self.render_inline_as_block(child))
            if child.tail and child.tail.strip():
                pieces.append(self._text_piece(child.tail))
        return " ".join(piece for piece in pieces if piece)

    def _inline_label(self, el: etree._Element) -> str:
        return self.render_inline_as_block(_wrap("span", list(el), text=el.text)).strip()

    def _tokens(self, el: etree._Element) -> list[tuple[str, object]]:
        tokens: list[tuple[str, object]] = []
        if el.text:
            tokens.append(("t", el.text))
        for child in el:
            if isinstance(child.tag, str):
                tokens.append(("e", child))
            if child.tail:
                tokens.append(("t", child.tail))
        return tokens

    def _render_inline_run(self, tokens: list[tuple[str, object]]) -> str:
        pieces: list[str] = []
        pending_space = False

        def emit(piece: str) -> None:
            nonlocal pending_space
            if piece:
                if pending_space and pieces:
                    pieces.append(" ")
                pieces.append(piece)
            pending_space = False

        for kind, value in tokens:
            if kind == "t":
                raw = value  # type: ignore[union-attr]
                if not raw.strip():
                    pending_space = pending_space or bool(raw)
                    continue
                if raw[:1].isspace():
                    pending_space = pending_space or bool(pieces)
                emit(self._text_piece(raw))
                pending_space = raw[-1:].isspace()
            else:
                el = value  # type: ignore[assignment]
                if el.tag in BLOCK:
                    # Block child mid-run (open-stack trick): balance the
                    # open markers around the flattened block.
                    if self._open:
                        emit("".join(close_open_inline(self._open)))
                        emit(self.render_inline_as_block(el))
                        emit("".join(_MARKER.get(t, "") for t in self._open))
                    else:
                        emit(self.render_inline_as_block(el))
                else:
                    emit(self._render_inline_element(el))
        return "".join(pieces)

    def _render_inline_element(self, el: etree._Element) -> str:
        tag = el.tag
        marker = _MARKER.get(tag, "")
        if marker:
            self._open.append(tag)
        try:
            if tag == "ui-path":
                return f"**{self._ui_path_text(el)}**"
            if tag == "shortcut":
                return f"++{self._shortcut_text(el)}++"
            if tag in ("code", "path"):
                return f"`{self._plain_text(el)}`"
            if tag == "a":
                return self._render_a(el)
            if tag == "img":
                return self._render_img(el)
            if tag in ("tooltip", "abbr"):
                return self._render_abbr(el)
            if tag == "resource":
                return self._render_resource(el)
            if tag == "br":
                # Two trailing spaces = hard break; normalize_markdown keeps
                # exactly-two-space line endings (a trailing backslash would
                # render literally in Python-Markdown).
                return "  \n"
            if tag not in INLINE and tag not in _INLINE_EXTRA:
                raise UnknownTag(tag)
            inner = self._render_inline_run(self._tokens(el))
            return f"{marker}{inner}{marker}"
        finally:
            if marker:
                self._open.pop()

    def _text_piece(self, raw: str) -> str:
        core = normalize_text(raw)
        core = subst(core, self.variables)
        return core.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def _plain_text(self, el: etree._Element) -> str:
        return normalize_text("".join(el.itertext()))

    def _ui_path_text(self, el: etree._Element) -> str:
        text = subst(normalize_text("".join(el.itertext())), self.variables)
        return " → ".join(part.strip() for part in text.split("|"))

    def _shortcut_text(self, el: etree._Element) -> str:
        text = subst(normalize_text("".join(el.itertext())), self.variables)
        tokens = [token.strip() for token in _SHORTCUT_SPLIT.split(text)]
        return "+".join(_shortcut_key(token) for token in tokens if token)

    def _render_abbr(self, el: etree._Element) -> str:
        term = subst(el.get("term") or el.get("title") or "", self.variables)
        return f'<abbr title="{term}">{self.render_inline_as_block(_wrap("span", list(el), text=el.text))}</abbr>'

    def _render_a(self, el: etree._Element) -> str:
        href = el.get("href")
        label = self._inline_label(el)
        if not href:
            return label
        if label.startswith(("http://", "https://")):
            # Naked-URL link: the visible label *is* the URL, so the
            # internal-host rewrite (R-19) must cover it too.
            label = _public_url(label)
        title_attr = el.get("title")
        suffix = f' "{title_attr}"' if title_attr else ""
        return f"[{label}]({self._resolve_href(el)}{suffix})"

    def _resolve_href(self, el_or_href) -> str:
        href = el_or_href if isinstance(el_or_href, str) else (el_or_href.get("href") or "")
        if href.startswith(("http://", "https://", "mailto:", "#")):
            return _public_url(href)
        if href.endswith((".topic", ".md")):
            target = self.venue.get(href)
            if target is None:
                self.notes.append(f"{self.current_source}: link {href!r} not in venue map")
                target = Path(href).stem.lower() + ".md"
            return os.path.relpath(target, self.current_page_dir or ".")
        return href

    def _asset_url(self, src: str, folder: str) -> str:
        if src.startswith(("http://", "https://")):
            return _public_url(src)
        name = os.path.basename(src.replace("\\", "/"))
        target = f"assets/{folder}/{name}"
        rel = os.path.relpath(target, self.current_page_dir or ".") if self.current_page_dir else target
        if not rel.startswith(".."):
            rel = "../" + rel
        return rel

    def _render_img(self, el: etree._Element) -> str:
        for transform in self.transforms:
            transform(el)
        src = el.get("src") or ""
        alt = subst(el.get("alt") or "", self.variables)
        url = self._asset_url(src, "images") + self._scheme_suffix(src)
        prefix = self._anchor_prefix(el)
        return f'{prefix}![{alt}]({url}){{ loading=lazy }}'

    def _scheme_suffix(self, src: str) -> str:
        """``#only-light``/``#only-dark`` for page-local dark-variant pairs."""
        name = os.path.basename(src.replace("\\", "/"))
        base, ext = os.path.splitext(name)
        if base.endswith("_dark"):
            if base[:-5] + ext in self._page_images:
                return "#only-dark"
        elif base + "_dark" + ext in self._page_images:
            return "#only-light"
        return ""

    def _render_video(self, el: etree._Element) -> str:
        attrs = '<video controls preload="metadata"'
        if el.get("preview-src"):
            attrs += f' poster="{self._asset_url(el.get("preview-src"), "images")}"'
        attrs += f' src="{self._asset_url(el.get("src") or "", "images")}"></video>'
        return attrs

    def _render_resource(self, el: etree._Element) -> str:
        label = self._inline_label(el)
        return f"[{label}]({self._asset_url(el.get('src') or '', 'resources')})"


def _wrap(tag: str, children, text: str | None = None) -> etree._Element:
    """Small helper to re-dispatch an orphan child through its parent's renderer."""
    el = etree.Element(tag)
    el.text = text
    for child in children:
        el.append(child)
    return el
