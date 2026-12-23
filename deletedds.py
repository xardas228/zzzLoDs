#!/usr/bin/env python3
"""Recursively delete all .dds files in a folder and its subfolders."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


def find_dds_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() == ".dds"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Delete all .dds files recursively under a target folder."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=None,
        help="Target folder (defaults to the directory containing this script).",
    )
    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Delete without prompting for confirmation.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List matching .dds files without deleting them.",
    )
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    root = Path(args.target).expanduser().resolve() if args.target else script_dir

    if not root.exists() or not root.is_dir():
        print(f"Error: target folder does not exist: {root}", file=sys.stderr)
        return 1

    files = find_dds_files(root)
    if not files:
        print(f"No .dds files found in {root}")
        return 0

    total_bytes = sum(f.stat().st_size for f in files)
    print(f"Found {len(files)} .dds file(s) ({total_bytes / (1024 * 1024):.2f} MiB) in {root}:")
    for f in files:
        print(f"  {f}")

    if args.dry_run:
        print("Dry run complete; nothing was deleted.")
        return 0

    if not args.yes:
        answer = input("Delete all listed .dds files permanently? [y/N]: ").strip().lower()
        if answer not in {"y", "yes"}:
            print("Cancelled.")
            return 0

    deleted = 0
    failed = 0
    for f in files:
        try:
            f.unlink()
            deleted += 1
        except OSError as exc:
            print(f"Failed to delete {f}: {exc}", file=sys.stderr)
            failed += 1

    print(f"Deleted {deleted} file(s)" + (f", {failed} failed." if failed else "."))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())