from ww_to_md.cli import main

def test_unknown_constructs_exit_nonzero(tmp_path, caplog):
    # 'foo' is not a tag, so rendering it raises UnknownTag
    topic = tmp_path / "Starter.md"
    topic.write_text("# Starter\n")
    docs = tmp_path / "docs"
    rc = main([str(topic)], docs, {}, frozenset(), [], dry_run=False)
    assert rc == 1
    assert "UnknownTag" in caplog.text
