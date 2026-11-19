#!/usr/bin/env python3
"""One-shot provenance tool: converted the original Writerside corpus
into ``docs/`` when the port was made (work item #1).

Its input tree (``Writerside/`` at the repo root) was removed in this MR —
the tool can no longer be re-run against a live source. The text-only
fixture under ``tests/fixtures/writerside/`` is the live source for the
test suite (``tests/test_corpus.py`` etc.), and ``docs/`` itself is the
published result of the one run this tool performed.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ww_to_md.cli import main_cli   # thin wrapper around write_docs with real paths
if __name__ == "__main__":
    raise SystemExit(main_cli())
