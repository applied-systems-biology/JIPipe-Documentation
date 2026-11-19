"""Command-line conversion of a Writerside corpus into ``docs/``.

``write_docs`` converts every ``.topic``/``.md`` source of a Writerside
instance into its ``j.tree``-derived venue path; ``main`` is the per-file
entry point pinned by the Task 2 test; ``main_cli`` is the one-shot
provenance entry behind ``tools/convert_writerside.py`` (its original
``Writerside/`` input tree was removed in this MR — the text-only fixture
under ``tests/fixtures/writerside/`` is the live source for tests).

The start page becomes ``docs/index.md`` (Task 2's nav applies the same
single rewrite to the venue map).
"""

from __future__ import annotations

import logging
import shutil
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

from .convert import Converter, UnknownTag, _parse, expand_includes, inject_title
from .site import Site, kebab_to_title, resolves_map
from .text import build_vars

_LOG = logging.getLogger(__name__)

#: Source file suffixes converted by :func:`write_docs`.
_SOURCE_SUFFIXES = (".topic", ".md")


def build_venue(tree_path: Path) -> dict[str, str]:
    """Venue map of one instance with the start page rewritten to ``index.md``."""
    site = Site(tree_path)
    venue = site.assign()
    start = site.start_page
    if start and start in venue:
        venue[start] = "index.md"
    return venue


def _element_sources(sources: Mapping[str, str]) -> dict[str, str]:
    """Map every element id (and its ``%``-parameterized base) to its topic file.

    ``expand_includes`` looks an include's ``element-id`` up here; the
    include's ``from`` attribute remains the fallback.
    """
    owners: dict[str, str] = {}
    for name, text in sources.items():
        root = _parse(text)
        if root is None:
            continue
        for el in root.iter():
            if not isinstance(el.tag, str) or not el.get("id"):
                continue
            owners.setdefault(el.get("id"), name)
            owners.setdefault(el.get("id").split("%")[0], name)
    return owners


def _own_title(text: str) -> str | None:
    """The ``title`` attribute of a source's ``<topic>`` root, if any."""
    root = _parse(text)
    if root is not None and isinstance(root.tag, str) and root.get("title"):
        return root.get("title")
    return None


def _page_titles(tree_titles: Mapping[str, str], sources: Mapping[str, str]) -> dict[str, str]:
    """Page H1 titles: j.tree entries refined by the topics' own titles.

    A ``toc-element`` ``title`` attribute is the tree's authored override
    and wins. Otherwise the topic file's ``<topic title="…">`` attribute is
    the authored page title — what the Writerside nav and the old web help
    displayed ("Generating filaments", not the stem-derived "Filament
    creation") — and beats the stem-derived fallback (task-11 reading
    pass; the landing-page case of task 5's report is the same rule).
    """
    titles = dict(tree_titles)
    for topic, title in titles.items():
        source = sources.get(topic)
        own = _own_title(source) if source else None
        if own and title == kebab_to_title(Path(topic).stem):
            titles[topic] = own
    return titles


def _sources(inputs: Sequence[Path], notes: list[str]) -> dict[str, str]:
    """Read every ``.topic``/``.md`` file of the input directories."""
    sources: dict[str, str] = {}
    for directory in inputs:
        for file in sorted(directory.iterdir()):
            if file.is_file() and file.suffix in _SOURCE_SUFFIXES:
                sources[file.name] = file.read_text(encoding="utf-8")
            elif file.is_file():
                notes.append(f"{file.name}: not a .topic/.md source; skipped")
    return sources


def _heading_level(rel: str) -> int:
    """Every page title is an H1 (R-16, superseding R-13's depth formula).

    Chapters render at ``##`` plus their nesting depth via the renderer's
    chapter stack — the flat scheme of the old Writerside web help. The
    venue path no longer offsets the title level.
    """
    return 1


def write_docs(inputs, docs_dir, *, dry_run: bool = False, images_dir=None,
               resources_dir=None, copy_assets: bool = True) -> int:
    """Convert every source topic into ``docs_dir``.

    ``inputs`` lists Writerside ``topics/`` directories; the instance's
    ``j.tree`` and ``v.list`` sit in their parent directory. ``dry_run``
    converts everything and writes nothing. ``images_dir``/``resources_dir``
    override the asset sources (default: the instance's ``Writerside``
    folders), which are **copied** into ``docs/assets/`` when *copy_assets*
    is set. Returns ``0`` on success, ``1`` when any file failed
    (UnknownTag/ValueError/OSError, named on stderr).
    """
    inputs = [Path(p) for p in inputs]
    docs_dir = Path(docs_dir)
    notes: list[str] = []

    root = inputs[0].parent
    tree_path = root / "j.tree"
    site = Site(tree_path)
    venue = build_venue(tree_path)
    variables = build_vars(root / "v.list")
    sources = _sources(inputs, notes)
    titles = _page_titles(site.tree_titles(), sources)
    element_owners = _element_sources(sources)

    # Unplaced topics fall back to the resolves_map layout; the rendered
    # page then takes its title from its own <topic> element.
    fallback = resolves_map(inputs[0])

    failures: list[str] = []
    converted = 0
    for topic in [*venue, *(name for name in sorted(sources) if name not in venue)]:
        if topic not in sources:
            continue  # tree entry without a source file
        rel = venue.get(topic)
        page_title = titles.get(topic)
        if rel is None:
            key = Path(topic).stem.replace("-", " ").replace("_", " ").lower()
            rel = fallback.get(key)
            if rel is None:
                notes.append(f"{topic}: no placement in j.tree or resolves_map; skipped")
                continue
            page_title = page_title or _own_title(sources[topic])
            notes.append(f"{topic}: not placed by j.tree; resolves_map fallback {rel!r}")
        try:
            local_notes: list[str] = []
            xhtml = expand_includes(sources[topic], element_owners, variables, sources,
                                    notes=local_notes)
            xhtml = inject_title(xhtml, page_title, Path(topic).stem)
            converter = Converter(venue, variables, (), dry_run=dry_run)
            rendered = converter.convert_text(xhtml, topic, page_title,
                                              _heading_level(rel))
            local_notes.extend(converter.notes)
            # Most converter notes already carry the source name; the rest
            # (include bookkeeping) get it here.
            notes.extend(note if note.startswith(f"{topic}:") else f"{topic}: {note}"
                         for note in local_notes)
            if not dry_run:
                target = docs_dir / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(rendered, encoding="utf-8")
        except (UnknownTag, ValueError, OSError) as exc:
            failures.append(topic)
            print(f"{topic}: {exc!r}", file=sys.stderr)
            _LOG.error("%s: %r", topic, exc)
            continue
        converted += 1

    if copy_assets and not dry_run:
        _copy_assets(root / "images", docs_dir / "assets" / "images", images_dir, notes)
        _copy_assets(root / "resources", docs_dir / "assets" / "resources", resources_dir, notes)

    for note in notes:
        print(f"note: {note}", file=sys.stderr)
    print(f"converted {converted} pages" + (" (dry run)" if dry_run else ""))
    if failures:
        print(f"failed: {', '.join(failures)}", file=sys.stderr)
        return 1
    return 0


def _copy_assets(default: Path, target: Path, override, notes: list[str]) -> None:
    source = Path(override) if override is not None else default
    if not source.is_dir():
        notes.append(f"assets: source directory {source} does not exist; skipped")
        return
    # Writerside organises its asset tree in subfolders (icons/, ui/, …) but
    # references every asset by bare file name, and its own web-help build
    # emits a flat ``images/`` directory. Flatten here so the renderer's
    # ``assets/images/<name>`` URLs resolve (the corpus has no basename
    # collisions across the source subfolders).
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted(source.rglob("*")):
        if path.is_file():
            shutil.copy2(path, target / path.name)


def main(argv, docs_dir, venue, variables, transforms=(), dry_run: bool = False) -> int:
    """Convert the topic *argv* file paths into *docs_dir*.

    ``venue`` maps a source file name to its venue path relative to
    ``docs_dir``; unlisted files land flat in ``docs_dir``. Returns ``0``
    on success, ``1`` on any UnknownTag/ValueError/OSError with the
    failing file named on stderr.
    """
    docs_dir = Path(docs_dir)
    failures: list[str] = []
    for arg in argv:
        path = Path(arg)
        source = path.name
        rel = venue.get(source, source)
        try:
            text = path.read_text(encoding="utf-8")
            converter = Converter(venue, variables, transforms, dry_run=dry_run)
            rendered = converter.convert_text(text, source, None, _heading_level(rel))
            if not dry_run:
                target = docs_dir / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(rendered, encoding="utf-8")
        except (UnknownTag, ValueError, OSError) as exc:
            failures.append(source)
            print(f"{source}: {exc!r}", file=sys.stderr)
            _LOG.error("%s: %r", source, exc)
    return 1 if failures else 0


def main_cli() -> int:
    """One-shot provenance entry: the original ``Writerside/`` tree → ``docs/``.

    The input tree was removed in this MR; running this against the real
    repo paths now fails. It is kept to document how ``docs/`` was
    produced; the test suite converts ``tests/fixtures/writerside/`` instead.
    """
    repo = Path(__file__).resolve().parents[2]
    writerside = repo / "Writerside"
    return write_docs(
        [writerside / "topics"],
        repo / "docs",
        images_dir=writerside / "images",
        resources_dir=writerside / "resources",
    )
