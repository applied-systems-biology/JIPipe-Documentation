#!/usr/bin/env python3
"""One-shot Writerside → Material for MkDocs content converter (work item #1)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ww_to_md.cli import main_cli   # thin wrapper around write_docs with real paths
if __name__ == "__main__":
    raise SystemExit(main_cli())
