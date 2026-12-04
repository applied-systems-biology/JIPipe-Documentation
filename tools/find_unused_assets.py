#!/usr/bin/env python3
"""Unused-asset report for ``docs/`` (spec §9.5 — informational only).

Prints how many of the files under ``docs/assets`` no page references,
then the 20 largest unused files by size. Nothing is deleted in this
phase; the report tells phase 3 where the weight is.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ww_to_md.assets import assets, unused_assets


def main_cli() -> int:
    repo = Path(__file__).resolve().parents[1]
    docs = repo / "docs"
    unused = unused_assets(docs)
    total = len(assets(docs))
    print(f"unused: {len(unused)} of {total}")
    largest = sorted(unused, key=lambda path: path.stat().st_size, reverse=True)[:20]
    for path in largest:
        print(f"{path.stat().st_size:>10}  {path.relative_to(docs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main_cli())
