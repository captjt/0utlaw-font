#!/usr/bin/env python3
"""Build, QA, and package downloadable release archives for the Outlaw superfamily.

Outputs into `dist/`:
  - outlaw-v<version>.zip           (Complete superfamily: variable, OTF, TTF, WOFF2, CSS, PDFs)
  - outlaw-display-v<version>.zip   (Outlaw Display standalone bundle)
  - outlaw-sans-v<version>.zip      (Outlaw Sans standalone bundle)
  - outlaw-mono-v<version>.zip      (Outlaw Mono standalone bundle)
  - SHA256SUMS.txt                  (SHA-256 checksums for all archives)
  - RELEASE-NOTES.md                (Formatted release body for GitHub Releases)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tomllib
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FAMILIES_DIR = REPO_ROOT / "families"
BUILD_ROOT = REPO_ROOT / "build"
PROOFS_ROOT = REPO_ROOT / "proofs"
DIST_ROOT = REPO_ROOT / "dist"


def run_step(cmd: list[str]) -> None:
    print(f"+ {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=REPO_ROOT)
    if res.returncode != 0:
        raise SystemExit(res.returncode)


def discover_families() -> list[str]:
    preferred = ["display", "sans", "mono"]
    found = sorted(p.parent.name for p in FAMILIES_DIR.glob("*/family.toml"))
    return [f for f in preferred if f in found] + [f for f in found if f not in preferred]


def build_web_css(manifests: list[dict], *, url_prefix: str = "../variable") -> str:
    blocks = [
        "/* Outlaw Type Superfamily — Variable Web Font Declarations (SIL OFL 1.1) */",
        "",
    ]
    for m in manifests:
        w_axis = next((a for a in m.get("axes", []) if a["tag"] == "wght"), {"minimum": 400, "maximum": 900})
        woff2_name = Path(m["variable"]["woff2"]).name
        blocks.extend(
            [
                "@font-face {",
                f'  font-family: "{m["name"]}";',
                f'  src: url("{url_prefix}/{woff2_name}") format("woff2");',
                f'  font-weight: {int(w_axis["minimum"])} {int(w_axis["maximum"])};',
                "  font-style: normal;",
                "  font-display: swap;",
                "}",
                "",
            ]
        )
    return "\n".join(blocks)


def add_file(zf: zipfile.ZipFile, src: Path, arcname: str) -> None:
    if src.exists():
        zf.write(src, arcname=arcname)


def package_family_zip(slug: str, version: str, manifest: dict) -> Path:
    root_name = f"outlaw-{slug}-v{version}"
    zip_path = DIST_ROOT / f"{root_name}.zip"
    fam_build = BUILD_ROOT / slug
    fam_proof = PROOFS_ROOT / slug

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        add_file(zf, REPO_ROOT / "OFL.txt", f"{root_name}/OFL.txt")
        add_file(zf, FAMILIES_DIR / slug / "README.md", f"{root_name}/README.md")
        zf.writestr(f"{root_name}/css/outlaw-{slug}.css", build_web_css([manifest]))

        for p in sorted((fam_build / "variable").glob("*")):
            if p.is_file():
                add_file(zf, p, f"{root_name}/variable/{p.name}")
        for fmt in ("otf", "ttf", "woff2"):
            for p in sorted((fam_build / "static" / fmt).glob("*")):
                if p.is_file():
                    add_file(zf, p, f"{root_name}/{fmt}/{p.name}")
        pdf = fam_proof / "specimen.pdf"
        if pdf.exists():
            add_file(zf, pdf, f"{root_name}/specimens/{slug}-specimen.pdf")

    return zip_path


def package_superfamily_zip(version: str, manifests: list[dict]) -> Path:
    root_name = f"outlaw-v{version}"
    zip_path = DIST_ROOT / f"{root_name}.zip"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        add_file(zf, REPO_ROOT / "OFL.txt", f"{root_name}/OFL.txt")
        add_file(zf, REPO_ROOT / "README.md", f"{root_name}/README.md")
        zf.writestr(f"{root_name}/css/outlaw.css", build_web_css(manifests))

        for m in manifests:
            slug = m["slug"]
            fam_build = BUILD_ROOT / slug
            fam_proof = PROOFS_ROOT / slug
            for p in sorted((fam_build / "variable").glob("*")):
                if p.is_file():
                    add_file(zf, p, f"{root_name}/variable/{p.name}")
            for fmt in ("otf", "ttf", "woff2"):
                for p in sorted((fam_build / "static" / fmt).glob("*")):
                    if p.is_file():
                        add_file(zf, p, f"{root_name}/{fmt}/{p.name}")
            pdf = fam_proof / "specimen.pdf"
            if pdf.exists():
                add_file(zf, pdf, f"{root_name}/specimens/{slug}-specimen.pdf")

    return zip_path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_release_notes(version: str, manifests: list[dict], archives: list[Path]) -> Path:
    lines = [
        f"# Outlaw Type Superfamily `v{version}`",
        "",
        "Custom open-source typeface superfamily for **[0utlaw.xyz](https://0utlaw.xyz)** and **[muse.0utlaw.xyz](https://muse.0utlaw.xyz)**, licensed under the **SIL Open Font License 1.1**.",
        "",
        "## Included Families",
        "",
        "| Family | Role | Weight Axis | Glyphs | Highlights |",
        "|---|---|---|---:|---|",
    ]
    highlights = {
        "display": "Variable slab-serif · signature slashed `0` (`ss01` plain)",
        "sans": "3-master editorial & UI sans · `fi`/`fl` (`liga`) · slashed `0` (`zero`/`ss01`)",
        "mono": "Strict 600u coding monospace · 16 `calt` ligatures · `ss01`/`ss02` zero alternates",
    }
    roles = {
        "display": "Display / Headlines",
        "sans": "Editorial & UI",
        "mono": "Coding & Terminal",
    }
    for m in manifests:
        slug = m["slug"]
        w_axis = next((a for a in m.get("axes", []) if a["tag"] == "wght"), {"minimum": 400, "maximum": 900})
        lines.append(
            f"| **{m['name']}** | {roles.get(slug, slug)} | `wght` {int(w_axis['minimum'])}–{int(w_axis['maximum'])} | {m['glyphCount']} | {highlights.get(slug, '')} |"
        )

    lines.extend(
        [
            "",
            "## Downloads",
            "",
            "- **`outlaw-v{version}.zip`** — Complete superfamily (Variable TTF/WOFF2, Static OTF/TTF/WOFF2, `css/outlaw.css`, and 4-page PDF specimens)".format(
                version=version
            ),
            *[f"- **`{p.name}`** — Standalone family bundle" for p in archives[1:]],
            "- **`SHA256SUMS.txt`** — Archive verification checksums",
            "",
            "### Quick Install",
            "- **macOS**: Unzip and open `otf/*.otf` (or `variable/*.ttf`) in **Font Book** → *Install*.",
            "- **Web**: Serve `variable/*.woff2` and include `css/outlaw.css`.",
            "- **Terminals (Ghostty, Zed, iTerm2, VS Code)**: Install `OutlawMono[wght].ttf` or `ttf/OutlawMono-*.ttf` and enable `calt` for coding ligatures.",
            "",
        ]
    )

    notes_path = DIST_ROOT / "RELEASE-NOTES.md"
    notes_path.write_text("\n".join(lines), encoding="utf-8")
    return notes_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build, QA, and package Outlaw font release archives.")
    parser.add_argument(
        "--version",
        default=None,
        help="Release version without leading 'v' (defaults to families/display/family.toml version)",
    )
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help="Package existing build/ and proofs/ outputs without rebuilding",
    )
    args = parser.parse_args()

    families = discover_families()
    if not families:
        raise SystemExit("No active families found under families/.")

    default_ver = tomllib.loads((FAMILIES_DIR / families[0] / "family.toml").read_text(encoding="utf-8"))["family"][
        "version"
    ]
    version = (args.version or default_ver).lstrip("v")

    if not args.skip_build:
        run_step([sys.executable, "scripts/build.py", "--all"])
        for slug in families:
            run_step([sys.executable, "scripts/qa.py", "--family", slug])
        run_step([sys.executable, "scripts/proof.py", "--all"])

    manifests = [
        json.loads((BUILD_ROOT / slug / "manifest.json").read_text(encoding="utf-8")) for slug in families
    ]

    if DIST_ROOT.exists():
        shutil.rmtree(DIST_ROOT)
    DIST_ROOT.mkdir(parents=True, exist_ok=True)

    archives: list[Path] = [package_superfamily_zip(version, manifests)]
    for slug, manifest in zip(families, manifests):
        archives.append(package_family_zip(slug, version, manifest))

    checksum_lines = [f"{sha256_file(p)}  {p.name}" for p in archives]
    sums_path = DIST_ROOT / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    notes_path = write_release_notes(version, manifests, archives)

    print(f"\nPackaged Outlaw v{version} release into dist/:")
    for p in [*archives, sums_path, notes_path]:
        kb = p.stat().st_size / 1024
        print(f"  - {p.name:<34} {kb:7.1f} KB")


if __name__ == "__main__":
    main()
