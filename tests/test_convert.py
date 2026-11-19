import pytest
from ww_to_md.convert import Converter, UnknownTag, inject_title, expand_includes
from ww_to_md.text import build_vars, INLINE, BLOCK
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "writerside"

VARS = {"c1": "➊", "c2": "➋", "c3": "➌", "c4": "❹", "c5": "❺", "mouse": "🖱",
        "star": "⭐", "hint": "👉", "warn": "⚠", "key_enter": "Enter", "key_left": "←"}
VENUE = {"Batch-processing.topic": "concepts/batch-processing.md",
         "Annotations.topic": "concepts/annotations.md",
         "Input-manager.topic": "user-interface/nodes/input-manager.md"}

def md(inner, title="T", level=1):
    # R-10(a): the synthetic page lives one folder deep, matching the real
    # corpus placement — this is what the ../assets and sibling-link
    # assertions are pinned against.
    return Converter(VENUE, VARS).convert_text(f"<topic>{inner}</topic>", "concepts/starter.md", title, level)

def test_bare_text_before_structure_becomes_a_paragraph():
    out = md("Some prose\nabout things.\n<chapter title=\"Next\">More.</chapter>")
    assert out.startswith("# T\n\nSome prose about things.\n\n## Next\n\nMore.\n")

def test_chapter_heading_is_bold_and_whitespace_normalised():
    out = Converter(VENUE, VARS).convert_text('<topic><chapter title="Iteration modes">x</chapter></topic>',
                                              "Starter.md", "Batch processing", 2)
    assert "## Iteration modes" in out
    assert out.startswith("## Batch processing")

def test_inline_no_space_before_shortcut():
    out = md("or press\n<shortcut>F12</shortcut>\n to reset")
    assert 'or press ++"F12"++ to reset' in out
    assert "press++" not in out

def test_topic_level_vars_substitute_into_ids():
    # Review round 1: a topic-level ``<var>`` (direct ``<topic>`` child)
    # scopes its value to this topic; ids carrying ``%name%`` resolve in
    # both the raw-HTML anchor and the chapter's ``{ #… }``.
    source = ('<topic title="T">'
              '<var name="id_postfix"></var>'
              '<note id="data_storage_info%id_postfix%">Store it.</note>'
              '<chapter title="C" id="chapter%id_postfix%">x</chapter>'
              '</topic>')
    out = Converter(VENUE, VARS).convert_text(source, "concepts/starter.md", "T", 2)
    assert '<a id="data_storage_info"></a>' in out
    assert "{ #chapter }" in out
    assert "%id_postfix%" not in out

def test_internal_gitlab_urls_are_rewritten():
    # R-19: internal infrastructure hosts never reach the published docs;
    # the rewrite keeps the remaining path and covers the href, the
    # naked-URL label, and image URLs.
    out = md('<a href="https://asb-git.hki-jena.de/RGerst/jipipe/-/tree/master/dist/docker?ref_type=heads">'
             'https://asb-git.hki-jena.de/RGerst/jipipe/-/tree/master/dist/docker</a>')
    assert "asb-git.hki-jena.de" not in out
    assert "](https://github.com/applied-systems-biology/jipipe/tree/master/dist/docker?ref_type=heads)" in out
    assert "[https://github.com/applied-systems-biology/jipipe/tree/master/dist/docker]" in out
    out = md('<img src="https://asb-git.hki-jena.de/RGerst/jipipe/-/raw/master/docs/x.png" alt="x"/>')
    assert "asb-git.hki-jena.de" not in out
    assert "https://github.com/applied-systems-biology/jipipe/raw/master/docs/x.png" in out

def test_gitlab_path_shape_is_normalized_only_on_rewrite():
    # R-19a: the rewritten URL is a live GitHub link (GitLab's ``/-/``
    # segment 404s there); a bare repository URL maps with no trailing
    # slash, and non-internal hosts keep their ``/-/`` path untouched.
    out = md('<a href="https://github.com/other/project/-/tree/master/x">external</a>')
    assert "https://github.com/other/project/-/tree/master/x" in out
    out = md('<a href="https://asb-git.hki-jena.de/RGerst/jipipe">repo</a>')
    assert "https://github.com/applied-systems-biology/jipipe)" in out
    assert "jipipe/)" not in out

def test_table_cell_br_stays_on_one_row():
    # [M32]/[M13]: a ``<br>`` inside a ``<td>`` must not become a newline
    # (it split the row and shifted the columns); GFM cells accept raw
    # ``<br>`` HTML.
    out = md('<table style="header-row"><tr><td>A</td><td>B</td></tr>'
             '<tr><td>9</td><td><code>x @ y</code><br/><code>x AT y</code></td></tr></table>')
    rows = [line for line in out.splitlines() if line.startswith("| 9 ")]
    assert len(rows) == 1
    assert "\n" not in rows[0]
    assert "<br>" in rows[0] and "x @ y" in rows[0] and "x AT y" in rows[0]

def test_ui_path_is_bold_with_arrows_and_closing_period_kept():
    out = md("<ui-path>Help | Data type documentation</ui-path>.")
    assert "**Help → Data type documentation**." in out

def test_prose_link_becomes_markdown_link():
    out = md('The <a href="Annotations.topic">tables</a>, see also <a href="https://x.org/a">there</a>.')
    assert "[tables](annotations.md)" in out
    assert "[there](https://x.org/a)" in out

def test_admonitions_map_to_material():
    out = md("<tip>Be nice</tip><warning>Careful</warning>")
    assert "!!! tip\n\n    Be nice" in out
    assert "!!! warning\n\n    Careful" in out

def test_deflist_becomes_definition_list():
    out = md('<deflist><def title="Move">By dragging</def></deflist>')
    assert "`Move`" in out and ":   By dragging" in out

def test_tabs_become_content_tabs():
    out = md('<tabs><tab title="One"><code-block lang="java">int a;</code-block></tab>'
             '<tab title="Two">plain</tab></tabs>')
    assert '=== "One"' in out and '=== "Two"' in out
    # R-10(b): pymdownx tabbed requires tab bodies indented 4 spaces.
    assert "    ```java\n    int a;\n    ```" in out

def test_code_block_without_language_has_no_fence_info():
    out = md("<code-block>\n    docker pull x\n</code-block>")
    assert "```\ndocker pull x\n```" in out

def test_procedure_steps_become_ordered_list_with_bold_titles():
    out = md('<procedure><step title="Install">Run it.</step></procedure>')
    assert "1. **Install** Run it." in out

def test_table_header_row_uses_first_row_as_header():
    out = md('<table style="header-row"><tr><td>Input 1</td><td>Input 2</td></tr>'
             '<tr><td>A</td><td>B</td></tr></table>')
    assert "| Input 1 | Input 2 |\n| --- | --- |\n| A | B |" in out

def test_table_header_column_keeps_rows_on_the_left():
    out = md('<table style="header-column"><tr><td>Name</td><td>Radius</td></tr>'
             '<tr><td>Type</td><td>float</td></tr></table>')
    assert "| Name | Radius |\n| --- | --- |\n| Type | float |" in out

def test_img_and_thumbnail():
    out = md('<img src="ui_node_structure.png" alt="Basic node"/>'
             '<img src="shot.png" alt="S" thumbnail="true"/>')
    assert '![Basic node](../assets/images/ui_node_structure.png){ loading=lazy }' in out
    assert '![S](../assets/images/shot.png){ loading=lazy }' in out

def test_img_outside_p_is_its_own_block():
    # Task-11 batch 2: the old web-help renders an image standing alone
    # on its source line as a <figure> block — it must not be glued into
    # the following paragraph.
    out = md('<img src="concept.png" alt="Concept"/>\nIn the example above:')
    assert out == ("# T\n\n![Concept](../assets/images/concept.png){ loading=lazy }\n\n"
                   "In the example above:\n")

def test_img_mid_line_stays_inline():
    # An image embedded in a continuing text line (the small data-type
    # icons) stays inline inside the surrounding paragraph.
    out = md('All vertices are part of a <img src="icon.png" alt="Icon"/> '
             '<strong>Filaments</strong> graph object.')
    assert ("All vertices are part of a ![Icon](../assets/images/icon.png)"
            "{ loading=lazy } **Filaments** graph object.") in out

def test_img_after_line_break_is_its_own_block():
    # Same container, but the image follows a line break: the old help
    # gives it a figure block of its own.
    out = md('<chapter title="C">Check this:\n    <img src="shot.png" alt="S"/>\n    Next.</chapter>')
    assert "Check this:\n\n![S](../assets/images/shot.png){ loading=lazy }\n\nNext." in out

def test_img_with_same_line_text_after_stays_inline():
    # Toolbar-reference shape: the icon starts the line but the shortcut
    # text continues on that line — the old help flows them together.
    out = md('<def title="Default tool">\n    <img src="selection.png" alt="Icon"/> or '
             '<shortcut>Esc</shortcut>\n</def>')
    assert (':   ![Icon](../assets/images/selection.png){ loading=lazy } or ++"Esc"++') in out

def test_img_before_adjacent_inline_element_stays_inline():
    # No text between img and the next inline tag: they share the line,
    # and the renderer does not invent whitespace between them.
    out = md('<chapter title="C"><img src="i.png" alt="I"/><control>X</control></chapter>')
    assert "![I](../assets/images/i.png){ loading=lazy }**X**" in out

def test_img_inside_p_stays_inline():
    # The p-internal image (e.g. the inline help-button icon) keeps its
    # place within the sentence.
    out = md('<p>Click the <img src="help.png" alt="Help"/> button.</p>')
    assert out == "# T\n\nClick the ![Help](../assets/images/help.png){ loading=lazy } button.\n"

def test_img_dark_variant_pairs_get_only_light_dark():
    # R-10(c): a light/dark pair renders each file with its own scheme
    # suffix; the dark file's URL must never be swapped onto the light name.
    out = md('<img src="complete.png" alt="A"/><img src="complete_dark.png" alt="A"/>')
    assert "complete.png#only-light" in out
    assert "complete_dark.png#only-dark" in out
    assert "complete.png#only-dark" not in out

def test_list_item_continuation_blocks_hard_break_and_stay_indented():
    out = md("<list><li>First line<p>Second line</p></li></list>")
    # Finding 1: the item's first line must keep the two-space hard-break
    # marker through normalize_markdown, with the next block indented 4.
    item_line = [line for line in out.split("\n") if line.startswith("- First line")][0]
    assert item_line == "- First line  "
    assert "    Second line" in out
    # and the break really renders (Python-Markdown has no backslash form)
    import markdown
    assert "<br" in markdown.Markdown(extensions=["pymdownx.keys"]).convert(out)

def test_step_starting_with_a_code_block_moves_the_fence_below_the_marker():
    # Finding 2: "1. ```java" is not a fence — the block starts on its own
    # line, 4 spaces into the item (verified against superfences).
    out = md('<procedure><step title="S"><code-block lang="java">int a;</code-block></step></procedure>')
    assert "1. ```java" not in out
    assert "1. **S**\n\n    ```java\n    int a;\n    ```" in out

def test_step_starting_with_a_language_less_code_block_is_not_glued():
    # Review round 2: a bare ``` fence (no language token) is legitimate
    # output, so the marker-unsafe check must not require one.
    out = md('<procedure><step title="S"><code-block>docker pull x</code-block></step></procedure>')
    assert "1. ```" not in out
    assert "1. **S**\n\n    ```\n    docker pull x\n    ```" in out

def test_def_starting_with_a_code_block_moves_the_fence_below_the_marker():
    # Finding 2: ":   ```java" would break the definition; the marker line
    # keeps its two-space tail (a bare ":" would not parse as a definition).
    out = md('<deflist><def title="Term"><code-block lang="java">int a;</code-block></def></deflist>')
    assert ":   ```java" not in out
    assert ":  \n    ```java\n    int a;\n    ```" in out
    assert out.startswith("# T\n\n`Term`\n\n:  \n    ```java")

def test_step_starting_with_a_table_moves_it_below_the_marker():
    out = md('<procedure><step title="T"><table><tr><td>A</td></tr></table></step></procedure>')
    assert "1. |" not in out
    assert "1. **T**\n\n    | A |\n    | --- |" in out

def test_video_uses_poster_and_never_autoplay():
    out = md('<video src="v.mp4" preview-src="v.png"/>')
    assert '<video controls preload="metadata" poster="../assets/images/v.png"' in out
    assert "autoplay" not in out

def test_elements_that_are_not_sibling_block_text_are_inlined():
    out = md('<def title="Zooming">You can zoom by <list><li>Holding <shortcut>Ctrl</shortcut></li></list></def>')
    assert "**" in out and '- Holding ++"Ctrl"++' in out

def test_seealso_becomes_related_topic_list():
    out = md('<seealso><a href="Annotations.topic">annotations</a></seealso>')
    assert "## Related topics" in out and "[annotations](annotations.md)" in out

def test_misc_is_dropped():
    assert "unused" not in md("<misc>unused</misc>")

def test_predefined_entities_survive_in_code_blocks_and_text():
    # Task-11 batch 1: inside ``_parse_full``'s synthetic ``<ww-body>`` a
    # ``<!DOCTYPE>`` made recover mode drop even the predefined entities;
    # ``IF_ELSE(1 &lt; 3)`` came out as ``IF_ELSE(1  3)``.
    source = ('<?xml version="1.0" encoding="UTF-8"?>\n'
              '<!DOCTYPE topic SYSTEM "https://resources.jetbrains.com/writerside/1.0/xhtml-entities.dtd">\n'
              '<topic title="T"><code-block lang="JavaScript">IF_ELSE(1 &lt; 3, a &gt; b, x &amp; y)</code-block>'
              "<p>Path is C:\\dir &gt; sub</p></topic>")
    out = Converter(VENUE, VARS).convert_text(source, "concepts/starter.md", "T", 1)
    assert "IF_ELSE(1 < 3, a > b, x & y)" in out
    assert "Path is C:\\dir &gt; sub" in out  # inline text is entity-escaped for output

def test_raw_lt_inside_attribute_value_is_repaired():
    # R-integration's ``<def title="<Returns>">`` is ill-formed XML; recover
    # mode re-synced after it and dropped the entities of everything after.
    source = ('<topic title="T"><deflist>'
              '<def title="<Returns>">(String) The path</def>'
              '<def title="slot"><code-block>df &lt;- JIPipe.GetInput(slot)</code-block></def>'
              "</deflist></topic>")
    out = md(source)
    assert "`<Returns>`" in out and "df <- JIPipe.GetInput(slot)" in out

def test_titled_procedure_keeps_its_heading():
    # Task-11 batch 1: Writerside renders a procedure's title above the
    # steps (the old web help: an <h3> inside ``procedure-steps``); the
    # renderer used to drop it, losing the section heading.
    out = md('<procedure title="Installing JIPipe as plugin"><step>Do it.</step>'
             "<step>Done.</step></procedure>")
    assert out.startswith("# T\n\n### Installing JIPipe as plugin\n\n1. Do it.\n2. Done.")
    assert md("<procedure><step>Untitled stays bare.</step></procedure>").startswith("# T\n\n1.")

def test_starting_page_cards_and_buttons():
    out = md("<section-starting-page><title>Welcome</title><description>Hi</description>"
             '<spotlight><a href="Annotations.topic" summary="S">Learn</a></spotlight>'
             '<primary><title>Downloads</title><a href="https://jipipe.hki-jena.de/">Get it</a></primary>'
             "</section-starting-page>")
    assert '<div class="grid cards" markdown>' in out
    assert "**Learn**" in out and "S" in out
    assert "md-button--primary" in out

def test_unknown_tag_raises_with_name():
    with pytest.raises(UnknownTag) as exc:
        md("<frobnicate/>")
    assert exc.value.tag == "frobnicate"

def test_every_corpus_tag_is_known():
    known = INLINE | BLOCK | {"topic", "title", "description", "spotlight", "primary",
                              "secondary", "section-starting-page", "var", "td", "tr", "b", "i",
                              # R-3: the rendering table handles these; the brief's set omitted them.
                              "span", "br", "hr",
                              # Container-child and corpus-only tags the rendering table covers
                              # but the brief's `known` set omitted (see task-4-report.md).
                              "def", "li", "step", "tab", "include", "category", "resource"}
    root = FIXTURE / "topics"
    seen = set()
    import lxml.etree as ET
    # recover=True: Writerside topics carry DTD entities (&percnt;) and two topics have
    # malformed attributes; the plain-Markdown *.md sources have no XML root at all.
    parser = ET.XMLParser(recover=True)
    for f in root.glob("*"):
        if f.suffix in (".topic", ".md"):
            root_el = ET.parse(str(f), parser).getroot()
            if root_el is None:
                continue
            seen |= {el.tag for el in root_el.iter() if isinstance(el.tag, str)}
    assert seen <= known, seen - known

def test_inject_title_prefers_title_attribute_and_h1():
    assert inject_title("<topic title=\"Batch processing\"><p>x</p></topic>", "Batch processing",
                        "Batch-processing").startswith("<topic")
    # R-16: a source H1 wins verbatim even when the tree title differs.
    assert inject_title("# Starter\n\nWelcome", "Overview", "starter").startswith("# Starter")
    assert inject_title("<topic><p>x</p></topic>", "Overview", "starter").startswith("# Overview")
    assert inject_title("<topic title=\"Nodes\">x</topic>", "Overview", "Starter").count("#") >= 1

def test_inject_title_does_not_duplicate_existing_h1():
    out = inject_title("# Overview\n\nWelcome", "Overview", "starter")
    assert out.count("# Overview") == 1

def test_inject_title_keeps_source_h1_verbatim():
    # R-16 covering test: the old pin above could not distinguish
    # keep-vs-replace (same title on both sides); a differing tree title
    # must not replace the source's own H1 text or re-level it.
    out = inject_title("# Overview\n\n<body>", "Starter", "starter")
    assert out == "# Overview\n\n<body>"
    h1s = [line for line in out.splitlines() if line.startswith("# ")]
    assert h1s == ["# Overview"]

def test_expand_includes_applies_var_substitutions():
    srcs = {"Python-integration.topic": '<note id="data_storage_info%id_postfix%">Read it.</note>'}
    xhtml = ('<topic><include from="X.topic" element-id="data_storage_info">'
             '<var name="id_postfix" value="-70ea2"/></include></topic>')
    out = expand_includes(xhtml, {"data_storage_info": "Python-integration.topic"}, VARS, srcs)
    assert "data_storage_info-70ea2" in out
    assert "<include" not in out

def test_expand_includes_without_element_id_raises():
    with pytest.raises(ValueError, match="include"):
        expand_includes('<topic><include from="X.topic"/></topic>', {}, VARS, {})

def test_heading_level_offsets_from_page_h1():
    conv = Converter(VENUE, VARS)
    out = conv.convert_text('<topic><chapter title="A"><chapter title="B">x</chapter></chapter></topic>',
                            "Starter.md", "T", 1)
    assert "## A" in out and "### B" in out
    assert conv.anchors == [(1, "t"), (2, "a"), (3, "b")]
