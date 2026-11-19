"""CLI contract tests (task 2's pinned ``main`` + task 5's ``write_docs``).

R-4: all outputs go to pytest ``tmp_path``. R-11: asset copying is off
(``copy_assets=False``) except where assets themselves are under test.
R-12: the corpus is 48 topics (41 .topic + 7 .md).
"""

import logging
from pathlib import Path

from ww_to_md.cli import main, write_docs

REPO = Path(__file__).resolve().parents[1]
# Task 12 Step 2b: corpus fixture — survives the Writerside deletion.
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "writerside"


def expected_venue() -> dict[str, str]:
    """Site.assign() with Task 2's single approved rewrite: start page → index.md."""
    from ww_to_md.site import Site

    site = Site(FIXTURE / "j.tree")
    venue = site.assign()
    start = site.start_page
    if start and start in venue:
        venue[start] = "index.md"
    return venue


def test_unknown_constructs_exit_nonzero(tmp_path, caplog):
    # 'foo' is not a tag, so rendering it raises UnknownTag. The renderer
    # dispatches the children of the document root, so the unknown tag sits
    # inside the <topic> root (a bare <foo> document would render its text
    # without dispatching the root itself).
    topic = tmp_path / "Starter.md"
    topic.write_text("<topic><foo>no rule for this tag</foo></topic>\n")
    docs = tmp_path / "docs"
    with caplog.at_level(logging.ERROR):
        rc = main([str(topic)], docs, {}, frozenset(), [], dry_run=False)
    assert rc == 1
    assert "UnknownTag" in caplog.text
    assert not (docs / "Starter.md").exists()


def test_every_topic_produces_its_page(tmp_path):
    docs = tmp_path / "docs"
    write_docs([FIXTURE / "topics"], docs, copy_assets=False)
    venue = expected_venue()
    assert len(venue) == 48  # R-12: 41 .topic + 7 .md (the spec §3's "41" is a known error)
    assert sorted(venue.values()) == sorted(str(p.relative_to(docs)) for p in docs.rglob("*.md"))
    assert (docs / "index.md").exists()


def test_writes_are_deterministic(tmp_path):
    a = tmp_path / "a"
    b = tmp_path / "b"
    write_docs([FIXTURE / "topics"], a, copy_assets=False)
    write_docs([FIXTURE / "topics"], b, copy_assets=False)
    assert sorted(p.relative_to(a) for p in a.rglob("*.md")) == sorted(
        p.relative_to(b) for p in b.rglob("*.md")
    )
    for p in a.rglob("*.md"):
        assert p.read_text() == (b / p.relative_to(a)).read_text()


def test_dry_run_writes_nothing(tmp_path):
    write_docs([FIXTURE / "topics"], tmp_path / "docs", dry_run=True)
    assert not (tmp_path / "docs").exists()


def test_resource_elements_link_into_assets_resources(tmp_path):
    # R-10 carry-over: the word test does not cover hrefs. Running-nodes.topic
    # carries <resource src="blobs-example-single.zip">example project</resource>.
    docs = tmp_path / "docs"
    write_docs([FIXTURE / "topics"], docs, copy_assets=False)
    text = (docs / "user-interface" / "nodes" / "running-nodes.md").read_text(encoding="utf-8")
    assert "](../../assets/resources/blobs-example-single.zip)" in text


def test_assets_are_copied_into_docs_assets(tmp_path):
    # R-11: one test verifies the copy with tiny synthetic dirs instead of
    # the real 61 MB Writerside/images tree.
    images = tmp_path / "in-images"
    images.mkdir()
    (images / "tiny.png").write_bytes(b"png")
    resources = tmp_path / "in-resources"
    resources.mkdir()
    (resources / "doc.zip").write_bytes(b"zip")
    docs = tmp_path / "docs"
    write_docs(
        [FIXTURE / "topics"],
        docs,
        images_dir=images,
        resources_dir=resources,
    )
    assert (docs / "assets" / "images" / "tiny.png").read_bytes() == b"png"
    assert (docs / "assets" / "resources" / "doc.zip").read_bytes() == b"zip"


def test_authored_topic_titles_win_over_stem_derived_ones(tmp_path):
    # Task-11 batch 1: with no source H1 the page title is the authored
    # <topic title="…"> (what the old web help displayed), not the
    # stem-derived j.tree fallback; an explicit toc-element title still
    # wins over both, and a source H1 wins over everything (R-16).
    topics = tmp_path / "topics"
    topics.mkdir()
    (topics / "a.md").write_text("# Source H1\n\nProse.\n", encoding="utf-8")
    (topics / "B.topic").write_text('<topic title="Authored B"><p>x</p></topic>', encoding="utf-8")
    (topics / "C.topic").write_text('<topic title="Authored C"><p>y</p></topic>', encoding="utf-8")
    (tmp_path / "j.tree").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<instance-profile id="t" start-page="a.md">\n'
        '  <toc-element topic="a.md"/>\n'
        '  <toc-element topic="B.topic" title="Tree override"/>\n'
        '  <toc-element topic="C.topic"/>\n'
        "</instance-profile>\n",
        encoding="utf-8",
    )
    (tmp_path / "v.list").write_text("<vlist/>", encoding="utf-8")
    docs = tmp_path / "docs"
    assert write_docs([topics], docs, copy_assets=False) == 0
    assert (docs / "index.md").read_text(encoding="utf-8").startswith("# Source H1")
    assert (docs / "b.md").read_text(encoding="utf-8").startswith("# Tree override")
    assert (docs / "c.md").read_text(encoding="utf-8").startswith("# Authored C")


def test_real_corpus_pages_carry_their_authored_titles(tmp_path):
    docs = tmp_path / "docs"
    write_docs([FIXTURE / "topics"], docs, copy_assets=False)
    assert (docs / "faq.md").read_text(encoding="utf-8").startswith("# Frequently asked questions")
    assert (docs / "features" / "filament-toolbox" / "filament-creation.md").read_text(
        encoding="utf-8"
    ).startswith("# Generating filaments")
