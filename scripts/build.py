#!/usr/bin/env python3
"""Compile UFO 3 + Designspace sources into Variable & Static OTF/TTF/WOFF2 fonts.

Also emits `manifest.json` and `ufo-inspect.json` inside `build/<family>/` so the
local Bun type-tester and Bezier glyph inspector always stay in sync with sources.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import tomllib
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.ttLib import TTFont
from ufoLib2 import Font

REPO_ROOT = Path(__file__).resolve().parent.parent
FAMILIES_DIR = REPO_ROOT / "families"
BUILD_ROOT = REPO_ROOT / "build"


def run_cmd(cmd: list[str], cwd: Path = REPO_ROOT) -> None:
    res = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    if res.returncode != 0:
        print(f"Command failed: {' '.join(cmd)}", file=sys.stderr)
        if res.stdout:
            print(res.stdout, file=sys.stderr)
        if res.stderr:
            print(res.stderr, file=sys.stderr)
        raise SystemExit(res.returncode)


def convert_to_woff2(ttf_path: Path, woff2_path: Path) -> None:
    woff2_path.parent.mkdir(parents=True, exist_ok=True)
    font = TTFont(ttf_path)
    font.flavor = "woff2"
    font.save(woff2_path)


def export_ufo_inspection(ds_path: Path, out_path: Path) -> dict:
    """Serialize UFO masters (contours, Bezier handles, metrics, kerning) for the web inspector."""
    ds = DesignSpaceDocument.fromfile(ds_path)
    axes = [
        {
            "tag": ax.tag,
            "name": ax.name,
            "minimum": ax.minimum,
            "default": ax.default,
            "maximum": ax.maximum,
        }
        for ax in ds.axes
    ]
    instances = [
        {
            "name": inst.styleName,
            "location": inst.location,
            "postscript": inst.postScriptFontName,
        }
        for inst in ds.instances
    ]

    masters_data = []
    glyph_order: list[str] = []
    for src in ds.sources:
        ufo_path = Path(src.path) if src.path else (ds_path.parent / src.filename)
        ufo = Font.open(ufo_path)
        if not glyph_order:
            glyph_order = list(ufo.lib.get("public.glyphOrder", ufo.keys()))
        glyphs = {}
        for name in glyph_order:
            if name not in ufo:
                continue
            g = ufo[name]
            contours = []
            for contour in g.contours:
                pts = [
                    {
                        "x": pt.x,
                        "y": pt.y,
                        "type": pt.type,  # 'line', 'curve', 'qcurve', or None (off-curve)
                        "smooth": bool(pt.smooth),
                    }
                    for pt in contour.points
                ]
                contours.append(pts)
            bounds = g.getBounds(ufo)
            glyphs[name] = {
                "width": g.width,
                "unicode": g.unicode,
                "contours": contours,
                "bounds": list(bounds) if bounds else None,
            }

        kerning = [
            {"left": k[0], "right": k[1], "value": v}
            for k, v in sorted(ufo.kerning.items())
        ]
        masters_data.append(
            {
                "styleName": ufo.info.styleName,
                "location": src.location,
                "metrics": {
                    "upm": ufo.info.unitsPerEm,
                    "ascender": ufo.info.ascender,
                    "capHeight": ufo.info.capHeight,
                    "xHeight": ufo.info.xHeight,
                    "descender": ufo.info.descender,
                },
                "glyphs": glyphs,
                "kerning": kerning,
            }
        )

    payload = {
        "axes": axes,
        "instances": instances,
        "glyphOrder": glyph_order,
        "masters": masters_data,
    }
    out_path.write_text(json.dumps(payload), encoding="utf-8")
    return payload


def build_family(
    family_slug: str,
    *,
    regenerate: bool = False,
    variable_only: bool = False,
) -> None:
    t0 = time.perf_counter()
    family_dir = FAMILIES_DIR / family_slug
    config_path = family_dir / "family.toml"
    if not config_path.exists():
        raise SystemExit(f"Family '{family_slug}' not found (missing {config_path}).")

    cfg = tomllib.loads(config_path.read_text(encoding="utf-8"))
    fam = cfg["family"]
    var_cfg = cfg["variable"]

    if regenerate and fam.get("generator"):
        gen_script = family_dir / fam["generator"]
        print(f"[{family_slug}] Regenerating UFO sources from {gen_script.name}...")
        run_cmd([sys.executable, str(gen_script)])

    ds_path = family_dir / fam["designspace"]
    if not ds_path.exists():
        raise SystemExit(f"Designspace missing at {ds_path}. Run `make sources` first.")

    out_dir = BUILD_ROOT / family_slug
    var_dir = out_dir / "variable"
    static_ttf_dir = out_dir / "static" / "ttf"
    static_otf_dir = out_dir / "static" / "otf"
    static_woff2_dir = out_dir / "static" / "woff2"
    var_dir.mkdir(parents=True, exist_ok=True)

    # 1. Variable TTF + WOFF2
    vf_name = var_cfg["filename"]
    vf_ttf = var_dir / f"{vf_name}.ttf"
    vf_woff2 = var_dir / f"{vf_name}.woff2"
    print(f"[{family_slug}] Compiling variable TTF -> {vf_ttf.relative_to(REPO_ROOT)}")
    run_cmd(
        [
            sys.executable,
            "-m",
            "fontmake",
            "-m",
            str(ds_path),
            "-o",
            "variable",
            "--output-path",
            str(vf_ttf),
        ]
    )
    convert_to_woff2(vf_ttf, vf_woff2)

    static_outputs: dict[str, list[str]] = {"ttf": [], "otf": [], "woff2": []}

    if not variable_only:
        static_ttf_dir.mkdir(parents=True, exist_ok=True)
        static_otf_dir.mkdir(parents=True, exist_ok=True)
        static_woff2_dir.mkdir(parents=True, exist_ok=True)

        print(f"[{family_slug}] Compiling static TTF instances (with pathops overlap removal)...")
        run_cmd(
            [
                sys.executable,
                "-m",
                "fontmake",
                "-m",
                str(ds_path),
                "-i",
                "-o",
                "ttf",
                "--overlaps-backend",
                "pathops",
                "--output-dir",
                str(static_ttf_dir),
            ]
        )

        print(f"[{family_slug}] Compiling static OTF instances (with pathops + cffsubr)...")
        run_cmd(
            [
                sys.executable,
                "-m",
                "fontmake",
                "-m",
                str(ds_path),
                "-i",
                "-o",
                "otf",
                "--overlaps-backend",
                "pathops",
                "--output-dir",
                str(static_otf_dir),
            ]
        )

        for ttf in sorted(static_ttf_dir.glob("*.ttf")):
            w2 = static_woff2_dir / f"{ttf.stem}.woff2"
            convert_to_woff2(ttf, w2)
            static_outputs["ttf"].append(str(ttf.relative_to(BUILD_ROOT)))
            static_outputs["woff2"].append(str(w2.relative_to(BUILD_ROOT)))
        for otf in sorted(static_otf_dir.glob("*.otf")):
            static_outputs["otf"].append(str(otf.relative_to(BUILD_ROOT)))

    # 2. Export UFO inspection data for the live browser Bezier inspector
    inspect_path = out_dir / "ufo-inspect.json"
    inspect_payload = export_ufo_inspection(ds_path, inspect_path)

    # 3. Write manifest.json for the type-tester & downstream tooling
    manifest = {
        "slug": family_slug,
        "name": fam["name"],
        "version": fam["version"],
        "isMono": bool(fam.get("is_mono", False)),
        "designer": fam["designer"],
        "license": fam["license"],
        "builtAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "axes": inspect_payload["axes"],
        "instances": inspect_payload["instances"],
        "glyphCount": len(inspect_payload["glyphOrder"]),
        "variable": {
            "ttf": str(vf_ttf.relative_to(BUILD_ROOT)),
            "woff2": str(vf_woff2.relative_to(BUILD_ROOT)),
        },
        "static": static_outputs,
        "proof": cfg.get("proof", {}),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Touch reload marker for live-dev server
    (BUILD_ROOT / ".reload").write_text(str(time.time()), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    print(
        f"[{family_slug}] Built variable + "
        f"{'0 (fast mode)' if variable_only else len(static_outputs['ttf'])} static weights "
        f"in {elapsed:.2f}s"
    )


def discover_families() -> list[str]:
    return sorted(p.parent.name for p in FAMILIES_DIR.glob("*/family.toml"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Outlaw font families from UFO sources.")
    parser.add_argument("--family", default="display", help="Family slug (default: display)")
    parser.add_argument("--all", action="store_true", help="Build all active families")
    parser.add_argument(
        "--regenerate",
        action="store_true",
        help="Run the family's parametric UFO generator before compiling",
    )
    parser.add_argument(
        "--variable-only",
        action="store_true",
        help="Fast mode: compile only variable TTF/WOFF2 + inspector JSON (used in watch loop)",
    )
    args = parser.parse_args()

    targets = discover_families() if args.all else [args.family]
    for slug in targets:
        build_family(slug, regenerate=args.regenerate, variable_only=args.variable_only)


if __name__ == "__main__":
    main()
