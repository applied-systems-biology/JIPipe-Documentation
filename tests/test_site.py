from pathlib import Path
from ww_to_md.site import Site, site_title, resolves_map
import pytest

REPO = Path(__file__).resolve().parents[1]
# Task 12 Step 2b: the corpus lives on as a text-only fixture so the suite
# keeps running after the Writerside toolchain is deleted.
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "writerside"

def write_tree(tmp_path, body, start="starter.md"):
    p = tmp_path / "j.tree"
    p.write_text(f'''<?xml version="1.0"?>
<instance-profile id="j" name="JIPipe" start-page="{start}">
{body}
</instance-profile>''')
    return p

def test_tree_titles_are_h1s_and_title_attribute_wins(tmp_path):
    tree = write_tree(tmp_path, '''<toc-element topic="starter.md"/>
    <toc-element topic="Pipeline-editor.topic"/>
    <toc-element topic="User-interface.md"/><toc-element topic="Nodes.topic" title="Node anatomy"/>''')
    titles = Site(tree).tree_titles()
    assert titles["Pipeline-editor.topic"] == "Pipeline editor"
    assert titles["User-interface.md"] == "User interface"
    assert titles["Nodes.topic"] == "Node anatomy"

def test_sections_nest_and_top_level_pages_stay_at_root(tmp_path):
    tree = write_tree(tmp_path, '''<toc-element topic="starter.md"/>
    <toc-element topic="Installation.md">
        <toc-element topic="Prepackaged-JIPipe.md"/>
        <toc-element topic="Manual-installation.md"><toc-element topic="Deeper.topic"/></toc-element>
    </toc-element>
    <toc-element topic="FAQ.topic"/>''')
    venue = Site(tree).assign()
    assert venue["Installation.md"] == "installation/index.md"
    assert venue["Prepackaged-JIPipe.md"] == "installation/prepackaged-jipipe.md"
    assert venue["Deeper.topic"] == "installation/manual-installation/deeper.md"
    assert venue["FAQ.topic"] == "faq.md"

def test_start_page_is_recorded(tmp_path):
    assert Site(write_tree(tmp_path, '<toc-element topic="starter.md"/>')).start_page == "starter.md"

def test_unknown_topic_raises(tmp_path):
    tree = write_tree(tmp_path, '<toc-element topic="starter.md"/>')
    site = Site(tree)
    with pytest.raises(KeyError):
        site["Missing.topic"]

def test_site_title_from_real_tree():
    assert site_title(FIXTURE / "j.tree") == "JIPipe"

def test_resolves_map_mirrors_instance_for_conforming_tree():
    tree = FIXTURE / "j.tree"
    resolved = resolves_map(FIXTURE / "topics")
    assert resolved.get("pipeline editor") == Site(tree).assign()["Pipeline-editor.topic"]
    assert resolved.get("nodes") == Site(tree).assign()["Nodes.topic"]
