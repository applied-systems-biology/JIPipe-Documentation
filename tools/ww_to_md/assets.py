"""Asset index and reference check for the converted ``docs/`` tree.

Spec §9.4: every asset referenced from a page exists on disk
(:func:`broken_references`). Spec §9.5: the unused-asset report is
informational — nothing is deleted (:func:`unused_assets`, rendered by
``tools/find_unused_assets.py``).

References are extracted from every ``*.md`` page with one regex over
Markdown ``[text](target)`` links and HTML ``src="…"``/``poster="…"``
attributes (the corpus only emits double-quoted video attributes).
External URLs and pure ``#anchor`` links never resolve to a file;
``#only-light``/``#only-dark`` suffix the URL instead of the file name,
so they are stripped before resolution — a dark variant therefore counts
as a reference to the shared asset.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path, PurePosixPath

#: One regex over Markdown link/image targets and HTML media attributes.
_TARGET = re.compile(
    r"""\[[^\]]*\]\(\s*(?P<markdown>[^)\s]+)[^)]*\)"""
    r'''|\b(?:src|poster)="(?P<html>[^"]+)"'''
)

#: A target with a URL scheme (``https:``, ``mailto:``, …) is external.
_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")

#: Dark/light variants of one asset share the file behind the suffix.
_VARIANT_SUFFIXES = ("#only-light", "#only-dark")


def assets(docs: Path) -> list[Path]:
    """Every file under ``docs/assets``, sorted (the spec §9.5 index)."""
    root = (Path(docs) / "assets").resolve()
    if not root.is_dir():
        return []
    return sorted(path.resolve() for path in root.rglob("*") if path.is_file())


def broken_references(docs: Path) -> list[Path]:
    """Referenced paths that do not exist on disk (spec §9.4)."""
    return sorted(path for path in _references(docs) if not path.exists())


def unused_assets(docs: Path) -> list[Path]:
    """Files under ``docs/assets`` no page references (spec §9.5 report)."""
    referenced = _references(docs)
    return [path for path in assets(docs) if path not in referenced]


def _references(docs: Path) -> set[Path]:
    """Absolute paths every ``*.md`` page under *docs* points at."""
    docs = Path(docs)
    found: set[Path] = set()
    for page in sorted(docs.rglob("*.md")):
        for target in _targets(page):
            found.add(_resolve(target, page, docs).resolve())
    return found


def _targets(page: Path) -> Iterator[str]:
    """The resolvable link/attribute targets of one page, in order."""
    for match in _TARGET.finditer(page.read_text(encoding="utf-8")):
        raw = (match.group("markdown") or match.group("html") or "").strip()
        raw = raw.removeprefix("<").removesuffix(">")
        for suffix in _VARIANT_SUFFIXES:
            if raw.endswith(suffix):
                raw = raw[: -len(suffix)]
                break
        if not raw or raw.startswith("#") or _SCHEME.match(raw):
            continue  # empty, in-page anchor, or external URL
        yield raw


def _resolve(target: str, page: Path, docs: Path) -> Path:
    """Resolve *target* relative to the page's directory.

    A target that would leave the docs root (a root-level page writing
    ``../assets/…``) falls back to docs-root-relative with the leading
    ``..`` segments dropped. A target that exists under neither rule is
    returned page-relative, so it is reported missing where the page
    wrote it.
    """
    page_relative = page.parent / target
    if page_relative.exists():
        return page_relative
    docs_relative = docs / Path(
        *(part for part in PurePosixPath(target).parts if part != "..")
    )
    if docs_relative.exists():
        return docs_relative
    return page_relative
