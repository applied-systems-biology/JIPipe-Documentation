from pathlib import Path
from ww_to_md.assets import assets, broken_references, unused_assets

REPO = Path(__file__).resolve().parents[1]

def test_every_referenced_asset_exists():
    assert broken_references(REPO / "docs") == []

def test_unused_report_finds_a_planted_file(tmp_path):
    docs = tmp_path / "docs"
    (docs / "assets" / "images").mkdir(parents=True)
    (docs / "a.md").write_text("![x](../assets/images/used.png)")
    (docs / "assets" / "images" / "used.png").write_bytes(b"x")
    (docs / "assets" / "images" / "orphan.png").write_bytes(b"x")
    assert [p.name for p in unused_assets(docs)] == ["orphan.png"]

def test_dark_variant_suffix_counts_as_a_reference(tmp_path):
    docs = tmp_path / "docs"
    (docs / "assets" / "images").mkdir(parents=True)
    (docs / "a.md").write_text("![](../assets/images/shot.png#only-dark)")
    (docs / "assets" / "images" / "shot.png").write_bytes(b"x")
    assert unused_assets(docs) == []
