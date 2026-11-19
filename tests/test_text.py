from pathlib import Path
from ww_to_md.text import build_vars, subst, normalize_text, close_open_inline

VARS = {"c1": "➊", "c2": "➋", "c3": "➌", "c4": "❹", "c5": "❺", "mouse": "🖱",
        "star": "⭐", "recommended": "⭐", "default": "⭐", "hint": "👉", "warn": "⚠",
        "key_left": "←", "key_up": "↑", "key_right": "→", "key_down": "↓", "key_enter": "Enter",
        "product": "JIPipe"}

def test_vars_match_spec_table():
    built = build_vars(Path(__file__).resolve().parents[1] / "Writerside" / "v.list")
    assert built == VARS

def test_subst_known_tokens_only():
    assert subst("%mouse% moving the %star% wheel", VARS) == "🖱 moving the ⭐ wheel"
    # Digit-bearing names: the corpus defines c1…c5 (task 5 corpus fix).
    assert subst("%c1% Recent projects list", VARS) == "➊ Recent projects list"

def test_subst_leaves_unknown_tokens():
    assert subst("storage%id_postfix%", VARS) == "storage%id_postfix%"

def test_vars_used_in_corpus_are_all_defined():
    used = {t for t in Path(__file__).resolve().parents[1].joinpath("Writerside/topics").glob("*.topic")
            for t in __import__("re").findall(r"%([a-z_]+)%", t.read_text())}
    # id_postfix is an <include> parameter substituted by expand_includes,
    # not a v.list variable — every other topic variable must be defined.
    assert used - {"id_postfix"} <= VARS.keys()

def test_normalize_collapses_whitespace():
    assert normalize_text("\n     or  press\n   ") == "or press"

def test_close_open_inline_innermost_first():
    assert close_open_inline(["emphasis", "strong"]) == ["**", "*"]
