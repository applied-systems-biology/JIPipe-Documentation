"""Text-layer primitives for the Writerside→Markdown converter.

The tag sets from spec §5, ``%var%`` substitution backed by
``Writerside/v.list``, whitespace normalisation for boundary text
nodes, and the closing-marker helper for the renderer's inline
open-stack.
"""

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

from lxml import etree

#: Inline tags (spec §5): rendered within a single paragraph line.
INLINE: frozenset[str] = frozenset({
    "code", "emphasis", "strong", "a", "shortcut", "ui-path", "path",
    "control", "img", "tooltip",
})

#: Block tags (spec §5): each owns whole lines around itself.
BLOCK: frozenset[str] = frozenset({
    "p", "list", "deflist", "table", "code-block", "video", "note",
    "tip", "warning", "chapter", "procedure", "tabs", "todo", "misc",
    "seealso",
})

#: ``%name%`` tokens: Writerside variable references. Names may carry
#: digits (the corpus defines ``c1``…``c5``); unknown tokens (e.g. the
#: include-scoped ``%id_postfix%``) pass through. Uppercase tokens such
#: as the literal Windows path ``%APPDATA%`` are content, not variables.
_VAR_TOKEN = re.compile(r"%([a-z_][a-z0-9_]*)%")
_WHITESPACE_RUN = re.compile(r"\s+")

#: Closing Markdown marker per inline tag; anything unknown closes bare.
_CLOSER: dict[str, str] = {
    "emphasis": "*",
    "strong": "**",
    "control": "**",
    "code": "`",
    "path": "`",
    "shortcut": "++",
}


def build_vars(vlist: Path) -> dict[str, str]:
    """Parse a Writerside ``v.list`` into a ``{name: value}`` map.

    Every ``<var>`` element is taken literally; a missing or empty
    ``value`` attribute maps to ``""``.
    """
    root = etree.parse(str(vlist)).getroot()
    return {var.get("name"): var.get("value") or "" for var in root.iter("var")}


def subst(text: str, variables: Mapping[str, str]) -> str:
    """Replace every ``%name%`` whose ``name`` is in ``variables``.

    Unknown tokens (e.g. the include-scoped ``%id_postfix%``) are left
    untouched — they are substituted where they are defined, not here.
    """
    return _VAR_TOKEN.sub(lambda match: variables.get(match.group(1), match.group(0)), text)


def normalize_text(text: str | None) -> str:
    """Collapse each whitespace run to one space and strip the ends.

    Applied by the renderer only to whitespace-only/boundary text
    nodes; ``None`` becomes the empty string.
    """
    if text is None:
        return ""
    return _WHITESPACE_RUN.sub(" ", text).strip()


def close_open_inline(stack: Sequence[str]) -> list[str]:
    """Closing markers for the open inline stack, innermost first.

    The stack holds tags in opening order (outermost pushed first), so
    the returned list is ``reversed(stack)`` mapped through
    :data:`_CLOSER`; unknown tags close with ``""``.
    """
    return [_CLOSER.get(tag, "") for tag in reversed(stack)]
