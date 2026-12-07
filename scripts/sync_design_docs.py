#!/usr/bin/env python3
"""Sync canonical root Architecture Decision Records into ``docs/design/``.

Root ``docs/design/`` is the single owner for cross-repo architecture ADRs
(plan 0006 R2). This script copies the clean, self-contained ADRs from
``../docs/design/`` into ``tantra-docs/docs/design/`` so standalone builds
remain hermetic while monorepo CI enforces byte-for-byte parity.

Usage:
    python3 scripts/sync_design_docs.py           # copy from ../docs/design
    python3 scripts/sync_design_docs.py --check   # fail if local copies drift
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_DIR = DOCS_ROOT.parent / "docs" / "design"
TARGET_DIR = DOCS_ROOT / "docs" / "design"

SYNCED_FILES = (
    "architecture.md",
    "0005-agent-orchestration-over-acp.md",
    "0006-runtime-api-surface.md",
    "0008-shared-in-process-risk-gate.md",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify synced design docs match upstream (or exist in standalone checkouts).",
    )
    args = parser.parse_args()

    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    upstream_present = UPSTREAM_DIR.exists()

    drifted: list[str] = []
    for name in SYNCED_FILES:
        dst = TARGET_DIR / name
        if not upstream_present:
            if not dst.exists():
                drifted.append(f"missing local synced ADR: {dst.relative_to(DOCS_ROOT)}")
            continue

        src = UPSTREAM_DIR / name
        if not src.exists():
            drifted.append(f"missing upstream ADR: {src}")
            continue

        src_text = src.read_text(encoding="utf-8")
        if args.check:
            dst_text = dst.read_text(encoding="utf-8") if dst.exists() else None
            if dst_text != src_text:
                drifted.append(
                    f"{dst.relative_to(DOCS_ROOT)} differs from {src}; "
                    "run scripts/sync_design_docs.py"
                )
        else:
            dst.write_text(src_text, encoding="utf-8")
            print(f"synced {dst.relative_to(DOCS_ROOT)}")

    if drifted:
        for msg in drifted:
            print(msg, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
