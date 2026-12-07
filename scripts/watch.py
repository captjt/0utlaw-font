#!/usr/bin/env python3
"""Watch UFO sources, parametric design files, and OpenType features for live rebuilds."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from watchfiles import watch

REPO_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Watch a font family and trigger fast variable rebuilds.")
    parser.add_argument("--family", default="display", help="Family slug to watch (default: display)")
    args = parser.parse_args()

    family_dir = REPO_ROOT / "families" / args.family
    watch_paths = [
        p
        for p in (
            family_dir / "design",
            family_dir / "features",
            family_dir / "sources",
            family_dir / "family.toml",
        )
        if p.exists()
    ]

    print(f"[watch:{args.family}] Watching {', '.join(str(p.relative_to(REPO_ROOT)) for p in watch_paths)}")
    for changes in watch(*watch_paths):
        changed_files = [Path(path) for _, path in changes]
        # Ignore temporary/pycache files
        relevant = [p for p in changed_files if "__pycache__" not in p.parts and not p.name.endswith(".pyc")]
        if not relevant:
            continue

        touched_design = any(
            (family_dir / "design") in p.parents or (family_dir / "features") in p.parents
            for p in relevant
        )
        cmd = [
            sys.executable,
            str(REPO_ROOT / "scripts" / "build.py"),
            "--family",
            args.family,
            "--variable-only",
        ]
        if touched_design:
            cmd.append("--regenerate")

        names = ", ".join(p.name for p in relevant[:3])
        print(f"[watch:{args.family}] Change in {names} -> rebuilding...")
        subprocess.run(cmd, cwd=REPO_ROOT)


if __name__ == "__main__":
    main()
