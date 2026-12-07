#!/usr/bin/env python3
"""Sync Python wheel API sources and ``.pyi`` stubs from ``tantra-ffi``.

``mkdocstrings`` uses ``griffe`` to render API documentation for ``tantra``,
``tantra._tantra``, ``tantra.backtest.session``, ``tantra.client``,
``tantra.strategy``, and ``tantra.adapters``. Keeping a synced snapshot under
``stubs/tantra/`` lets standalone ``tantra-docs`` CI build with ``--strict``
even without a full superproject checkout, while monorepo CI fails on drift.

Usage:
    python3 scripts/sync_stubs.py           # sync from ../tantra-ffi/python/tantra
    python3 scripts/sync_stubs.py --check   # exit 1 on drift or missing snapshot
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

DOCS_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_PKG = DOCS_ROOT.parent / "tantra-ffi" / "python" / "tantra"
STUB_PKG = DOCS_ROOT / "stubs" / "tantra"
ALLOWED_SUFFIXES = {".py", ".pyi"}


def _collect_files(root: Path) -> dict[str, Path]:
    files: dict[str, Path] = {}
    if not root.exists():
        return files
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.suffix not in ALLOWED_SUFFIXES:
            continue
        rel = path.relative_to(root).as_posix()
        files[rel] = path
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify stubs/tantra matches ../tantra-ffi/python/tantra (or exists standalone).",
    )
    args = parser.parse_args()

    if not UPSTREAM_PKG.exists():
        required = [STUB_PKG / "__init__.pyi", STUB_PKG / "_tantra.pyi"]
        missing = [str(p.relative_to(DOCS_ROOT)) for p in required if not p.exists()]
        if missing:
            print(f"Missing standalone stub snapshot files: {', '.join(missing)}", file=sys.stderr)
            return 1
        return 0

    upstream = _collect_files(UPSTREAM_PKG)
    current = _collect_files(STUB_PKG)

    if args.check:
        errors: list[str] = []
        extra = sorted(set(current) - set(upstream))
        missing = sorted(set(upstream) - set(current))
        if extra:
            errors.append(f"extra stub files: {', '.join(extra[:5])}")
        if missing:
            errors.append(f"missing stub files: {', '.join(missing[:5])}")
        for rel in sorted(set(upstream) & set(current)):
            if upstream[rel].read_bytes() != current[rel].read_bytes():
                errors.append(f"drifted: stubs/tantra/{rel}")
                if len(errors) >= 10:
                    break
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            print("Run `python3 scripts/sync_stubs.py` to refresh stubs.", file=sys.stderr)
            return 1
        return 0

    STUB_PKG.mkdir(parents=True, exist_ok=True)
    for rel in set(current) - set(upstream):
        (STUB_PKG / rel).unlink()

    written = 0
    for rel, src in upstream.items():
        dst = STUB_PKG / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_bytes()
        if not dst.exists() or dst.read_bytes() != data:
            dst.write_bytes(data)
            written += 1

    print(f"synced {len(upstream)} stub/module files ({written} updated) into stubs/tantra")
    return 0


if __name__ == "__main__":
    sys.exit(main())
