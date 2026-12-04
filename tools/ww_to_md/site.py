"""Map Writerside topics to their MkDocs output paths.

The navigation tree ``Writerside/j.tree`` is the single source of truth:
every ``toc-element`` places a topic file somewhere in the generated
``docs/`` tree. This module turns that placement into a *venue map*
(topic id -> Markdown path relative to ``docs/``).
"""

import re
from collections.abc import Mapping
from pathlib import Path

from lxml import etree

_TOPIC_SEPARATOR = re.compile(r"[-_]+")


def kebab_to_title(stem: str) -> str:
    """Turn a topic file stem into a human title.

    ``-``/``_`` become spaces and the first word is capitalised; the
    casing of every other word is preserved so acronyms such as
    ``JIPipe``, ``ImageJ`` or ``CLI`` survive
    (``Pipeline-editor`` -> ``Pipeline editor``).
    """
    words = [word for word in _TOPIC_SEPARATOR.split(stem) if word]
    if not words:
        return stem
    first, *rest = words
    return " ".join([first[:1].upper() + first[1:], *rest])


def site_title(path: Path) -> str | None:
    """Return the product name (``instance-profile/@name``) of a j.tree."""
    return _parse(path).get("name")


def resolves_map(root: Path) -> dict[str, str]:
    """Build the fallback title -> path map (lowercase kebab) for a topics dir.

    Scans ``root`` (the Writerside ``topics/`` directory) and maps every
    topic file that this instance also places to its venue path, keyed by
    the stem with ``-``/``_`` replaced by spaces and lowercased. Topics
    the instance does not place are skipped: this only backs up imports
    that fail, so the map may legitimately be partial.
    """
    venue = Site(root.parent / "j.tree").assign()
    resolved: dict[str, str] = {}
    for file in sorted(root.iterdir()):
        if file.is_file() and file.name in venue:
            key = file.stem.replace("-", " ").replace("_", " ").lower()
            resolved[key] = venue[file.name]
    return resolved


def _parse(path: Path) -> etree._Element:
    return etree.parse(str(path)).getroot()


class Site(Mapping[str, str]):
    """Venue map for one Writerside instance: topic id -> ``docs/`` path."""

    def __init__(self, path: Path, title: str = "JIPipe documentation"):
        self.path = Path(path)
        self.title = title
        self._root = _parse(self.path)
        self._venue: dict[str, str] | None = None

    @property
    def start_page(self) -> str | None:
        """The instance profile's ``start-page`` attribute, if any."""
        return self._root.get("start-page")

    def tree_titles(self) -> dict[str, str]:
        """H1 title of every topic in the tree, keyed by topic id.

        The ``title`` attribute wins; otherwise the title is derived from
        the topic stem.
        """
        titles: dict[str, str] = {}
        for element in self._root.iter("toc-element"):
            topic = element.get("topic")
            if not topic:
                continue
            titles[topic] = element.get("title") or kebab_to_title(Path(topic).stem)
        return titles

    def assign(self) -> dict[str, str]:
        """Map every topic id to its Markdown path relative to ``docs/``.

        A childless ``toc-element`` becomes ``<stem>.md`` at the current
        level; one with children becomes ``<stem>/index.md`` and its
        children descend into the ``<stem>/`` folder.
        """
        if self._venue is None:
            venue: dict[str, str] = {}

            def walk(element, folder: list[str]) -> None:
                topic = element.get("topic")
                children = element.findall("toc-element")
                if topic:
                    slug = Path(topic).stem.lower()
                    if children:
                        venue[topic] = "/".join([*folder, slug, "index.md"])
                        folder = [*folder, slug]
                    else:
                        venue[topic] = "/".join([*folder, slug + ".md"])
                for child in children:
                    walk(child, folder)

            for element in self._root.findall("toc-element"):
                walk(element, [])
            self._venue = venue
        return dict(self._venue)

    def __getitem__(self, topic: str) -> str:
        return self._venue_map()[topic]

    def __iter__(self):
        return iter(self._venue_map())

    def __len__(self) -> int:
        return len(self._venue_map())

    def _venue_map(self) -> dict[str, str]:
        if self._venue is None:
            self.assign()
        assert self._venue is not None
        return self._venue

    def __repr__(self) -> str:
        return f"Site({str(self.path)!r}, title={self.title!r})"
