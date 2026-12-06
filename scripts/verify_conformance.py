#!/usr/bin/env python3
"""Code-to-documentation conformance checker for tantra-docs.

Parses workspace repository manifests and the mkdocs.yml nav to detect:
1. Workspace repositories/crates with no documentation reference.
2. Docs nav entries that point to missing files.
3. Architecture pages missing a valid status badge.

Usage:
    python scripts/verify_conformance.py          # run from tantra-docs root
    python scripts/verify_conformance.py --strict # exit non-zero on any drift

Exit codes:
    0 — conformant (or only informational notes)
    1 — drift detected (when --strict)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent  # tantra-labs/
DOCS_ROOT = Path(__file__).resolve().parent.parent  # tantra-docs/
MKDOCS_YML = DOCS_ROOT / "mkdocs.yml"
ARCHITECTURE_DIR = DOCS_ROOT / "docs" / "architecture"

VALID_BADGES = {
    "[STATUS: IMPLEMENTED]",
    "[STATUS: IN-PROGRESS]",
    "[STATUS: SCAFFOLD]",
    "[STATUS: PLANNED]",
}


def discover_workspace_repos() -> set[str]:
    """Return the set of Tantra workspace repository names on disk.

    Excludes git worktree checkouts (names matching ``*-wt-*``). Returns an
    empty set when ``tantra-docs`` is checked out standalone (e.g. CI).
    """
    repos: set[str] = set()
    if not WORKSPACE_ROOT.exists():
        return repos
    for entry in WORKSPACE_ROOT.iterdir():
        if not entry.is_dir():
            continue
        if not entry.name.startswith("tantra-"):
            continue
        if "-wt-" in entry.name:
            continue
        if any(
            (entry / marker).exists()
            for marker in ("Cargo.toml", "pyproject.toml", "package.json", "mkdocs.yml")
        ):
            repos.add(entry.name)
    return repos


def parse_mkdocs_nav() -> list[str]:
    """Return referenced markdown paths from mkdocs.yml nav."""
    text = MKDOCS_YML.read_text(encoding="utf-8")
    referenced: list[str] = []
    in_nav = False
    for line in text.splitlines():
        if re.match(r"^nav\s*:", line):
            in_nav = True
            continue
        if in_nav and re.match(r"^[a-zA-Z0-9_]+\s*:", line):
            in_nav = False
            continue
        if not in_nav:
            continue
        m = re.match(r"^\s*-\s*(?:.+?:\s+)?(\S+\.md)\s*$", line)
        if m:
            referenced.append(m.group(1))
    return referenced


def check_nav_files(referenced: list[str]) -> list[str]:
    """Return list of problems: nav entries pointing to missing docs files."""
    problems: list[str] = []
    for ref in referenced:
        p = DOCS_ROOT / "docs" / ref
        if not p.exists():
            problems.append(f"  * nav entry '{ref}' does not exist in docs/")
    return problems


def check_architecture_badges() -> list[str]:
    """Return list of architecture pages missing a valid status badge."""
    problems: list[str] = []
    if not ARCHITECTURE_DIR.exists():
        return [f"  * architecture dir {ARCHITECTURE_DIR} missing"]
    for page in sorted(ARCHITECTURE_DIR.glob("*.md")):
        if page.name == "index.md":
            continue
        text = page.read_text(encoding="utf-8")
        if not any(badge in text for badge in VALID_BADGES):
            problems.append(f"  * {page.relative_to(DOCS_ROOT)} has no status badge")
    return problems


def check_repo_doc_coverage(repos: set[str]) -> list[str]:
    """Return list of workspace repos with no documentation reference."""
    if not repos:
        return []
    doc_text = "\n".join(
        page.read_text(encoding="utf-8") for page in (DOCS_ROOT / "docs").rglob("*.md")
    )
    problems: list[str] = []
    for repo in sorted(repos):
        if repo not in doc_text:
            problems.append(
                f"  * workspace repo '{repo}' is not referenced in any docs page"
            )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check tantra-docs conformance with the implemented workspace."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero if any conformance drift is detected.",
    )
    args = parser.parse_args()

    problems: list[str] = []

    repos = discover_workspace_repos()
    referenced = parse_mkdocs_nav()

    problems.extend(check_nav_files(referenced))
    problems.extend(check_architecture_badges())
    problems.extend(check_repo_doc_coverage(repos))

    if problems:
        print("Conformance drift detected:")
        for prob in problems:
            print(prob)
        if args.strict:
            print(
                f"\n{len(problems)} issue(s). Fix or update docs/conformance_matrix.md."
            )
            return 1
        print(f"\n{len(problems)} issue(s) (non-strict).")
        return 0

    print(
        "Conformance OK: nav entries resolve, architecture badges present, "
        f"{len(repos)} workspace repos referenced in docs."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
