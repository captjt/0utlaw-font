#!/usr/bin/env python3
"""Run structural UFO/interpolation checks, HarfBuzz feature verification, and FontBakery QA."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from ufoLib2 import Font

REPO_ROOT = Path(__file__).resolve().parent.parent
FAMILIES_DIR = REPO_ROOT / "families"
BUILD_ROOT = REPO_ROOT / "build"
PROOFS_ROOT = REPO_ROOT / "proofs"


def check_ufo_interpolation(ds_path: Path) -> list[str]:
    """Verify exact contour & point-type compatibility across all Designspace masters."""
    errors: list[str] = []
    ds = DesignSpaceDocument.fromfile(ds_path)
    masters: list[tuple[str, Font]] = []
    for src in ds.sources:
        ufo_path = Path(src.path) if src.path else (ds_path.parent / src.filename)
        masters.append((src.styleName or ufo_path.stem, Font.open(ufo_path)))

    if len(masters) < 2:
        return errors

    base_name, base_ufo = masters[0]
    base_glyphs = set(base_ufo.keys())

    for m_name, m_ufo in masters[1:]:
        other_glyphs = set(m_ufo.keys())
        missing = sorted(base_glyphs - other_glyphs)
        extra = sorted(other_glyphs - base_glyphs)
        if missing:
            errors.append(f"{m_name}: missing glyphs from {base_name}: {missing[:10]}")
        if extra:
            errors.append(f"{m_name}: extra glyphs not in {base_name}: {extra[:10]}")

        for gname in sorted(base_glyphs & other_glyphs):
            g0 = base_ufo[gname]
            g1 = m_ufo[gname]
            if g0.width < 0 or g1.width < 0:
                errors.append(f"{gname}: negative advance width ({g0.width}, {g1.width})")
            if len(g0.contours) != len(g1.contours):
                errors.append(
                    f"{gname}: contour count mismatch ({base_name}={len(g0.contours)}, {m_name}={len(g1.contours)})"
                )
                continue
            for ci, (c0, c1) in enumerate(zip(g0.contours, g1.contours)):
                t0 = [p.type for p in c0.points]
                t1 = [p.type for p in c1.points]
                if t0 != t1:
                    errors.append(
                        f"{gname} contour #{ci}: point topology mismatch between {base_name} and {m_name}"
                    )
    return errors


def check_harfbuzz_features(vf_path: Path, is_mono: bool = False, is_sans: bool = False) -> list[str]:
    errors: list[str] = []
    default_out = subprocess.run(
        ["hb-shape", str(vf_path), "0utlaw"], capture_output=True, text=True, check=True
    ).stdout
    ss01_out = subprocess.run(
        ["hb-shape", str(vf_path), "--features=ss01", "0utlaw"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout

    if "zero=" not in default_out:
        errors.append(f"Expected default '0utlaw' to shape `zero`, got: {default_out.strip()}")
    expected_ss01 = "zero.slash=" if is_sans else "zero.plain="
    if expected_ss01 not in ss01_out:
        errors.append(f"Expected `ss01` feature to emit `{expected_ss01}`, got: {ss01_out.strip()}")

    if is_sans:
        for seq, expected_glyph in (("rifle", "fl="), ("field", "fi=")):
            out = subprocess.run(
                ["hb-shape", str(vf_path), "--", seq],
                capture_output=True,
                text=True,
                check=True,
            ).stdout
            if expected_glyph not in out:
                errors.append(f"Expected `liga` on '{seq}' to emit `{expected_glyph}`, got: {out.strip()}")

    if is_mono:
        ss02_out = subprocess.run(
            ["hb-shape", str(vf_path), "--features=ss02", "0"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        if "zero.dot=" not in ss02_out:
            errors.append(f"Expected `ss02` feature to swap `zero` -> `zero.dot`, got: {ss02_out.strip()}")

        calt_cases = [
            ("->", "hyphen_greater.liga"),
            ("<-", "less_hyphen.liga"),
            ("=>", "equal_greater.liga"),
            ("!=", "exclam_equal.liga"),
            ("==", "equal_equal.liga"),
            ("<=", "less_equal.liga"),
            (">=", "greater_equal.liga"),
            ("::", "colon_colon.liga"),
            ("&&", "amp_amp.liga"),
            ("||", "bar_bar.liga"),
            ("..", "period_period.liga"),
            ("//", "slash_slash.liga"),
            ("===", "equal_equal_equal.liga"),
            ("!==", "exclam_equal_equal.liga"),
            ("<->", "less_hyphen_greater.liga"),
            ("...", "period_period_period.liga"),
        ]
        for seq, expected_glyph in calt_cases:
            out = subprocess.run(
                ["hb-shape", str(vf_path), "--", seq],
                capture_output=True,
                text=True,
                check=True,
            ).stdout
            if expected_glyph not in out:
                errors.append(f"Expected `calt` on '{seq}' to emit `{expected_glyph}`, got: {out.strip()}")
    return errors


def check_monospace_pitch(ds_path: Path) -> list[str]:
    errors: list[str] = []
    ds = DesignSpaceDocument.fromfile(ds_path)
    for src in ds.sources:
        ufo_path = Path(src.path) if src.path else (ds_path.parent / src.filename)
        ufo = Font.open(ufo_path)
        widths = {g.width for g in ufo}
        if len(widths) != 1:
            errors.append(f"{ufo_path.name}: non-uniform advance widths in monospace master: {sorted(widths)}")
    return errors


def run_fontbakery(vf_path: Path, report_path: Path) -> tuple[int, dict[str, int]]:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    json_report = report_path.with_suffix(".json")
    cmd = [
        sys.executable,
        "-m",
        "fontbakery",
        "check-opentype",
        str(vf_path),
        "--json",
        str(json_report),
        "--no-progress",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    counts: dict[str, int] = {}
    if json_report.exists():
        data = json.loads(json_report.read_text(encoding="utf-8"))
        counts = data.get("result", {})
        lines = [
            f"# FontBakery OpenType Report — `{vf_path.name}`",
            "",
            "## Summary",
            "",
            "| Status | Count |",
            "|---|---:|",
        ]
        for k in ("FAIL", "ERROR", "WARN", "INFO", "PASS", "SKIP"):
            if k in counts:
                lines.append(f"| {k} | {counts[k]} |")
        lines.append("")
        findings: list[str] = []
        for section in data.get("sections", []):
            for check in section.get("checks", []):
                status = check.get("result", "")
                if status in ("FAIL", "ERROR", "WARN"):
                    findings.append(f"- **{status}** `{check.get('key', [''])[0]}`: {check.get('description', '')}")
        if findings:
            lines.extend(["## Warnings & Failures", "", *findings, ""])
        else:
            lines.extend(["## Findings", "", "No warnings or failures.", ""])
        report_path.write_text("\n".join(lines), encoding="utf-8")
    return res.returncode, counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Run structural + FontBakery QA on an Outlaw family.")
    parser.add_argument("--family", default="display", help="Family slug (default: display)")
    parser.add_argument("--skip-fontbakery", action="store_true", help="Run fast structural checks only")
    args = parser.parse_args()

    family_dir = FAMILIES_DIR / args.family
    cfg = tomllib.loads((family_dir / "family.toml").read_text(encoding="utf-8"))
    ds_path = family_dir / cfg["family"]["designspace"]
    manifest_path = BUILD_ROOT / args.family / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"Build missing for '{args.family}'. Run `make build FAMILY={args.family}` first.")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    vf_path = BUILD_ROOT / manifest["variable"]["ttf"]

    is_mono = bool(cfg["family"].get("is_mono", False))
    is_sans = cfg["family"].get("role") == "sans"
    print(f"[{args.family}] 1. Checking UFO master interpolation compatibility...")
    interp_errors = check_ufo_interpolation(ds_path)
    if is_mono:
        interp_errors.extend(check_monospace_pitch(ds_path))
    if interp_errors:
        for err in interp_errors:
            print(f"  FAIL: {err}")
        raise SystemExit(1)
    print(
        "  PASS: All masters have 100% matching contour/point topology"
        + (" and strict fixed-pitch widths." if is_mono else ".")
    )

    print(f"[{args.family}] 2. Checking OpenType shaping & features (HarfBuzz)...")
    hb_errors = check_harfbuzz_features(vf_path, is_mono=is_mono, is_sans=is_sans)
    if hb_errors:
        for err in hb_errors:
            print(f"  FAIL: {err}")
        raise SystemExit(1)
    print(
        "  PASS: OpenType `zero`/`ss01`"
        + (", `ss02`, and all 16 `calt` coding ligatures shape cleanly." if is_mono else " features shape cleanly.")
    )

    if not args.skip_fontbakery:
        report_md = PROOFS_ROOT / args.family / "fontbakery-report.md"
        print(f"[{args.family}] 3. Running FontBakery OpenType specification suite...")
        _, counts = run_fontbakery(vf_path, report_md)
        summary = ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) if counts else "completed"
        print(f"  FontBakery summary: {summary}")
        print(f"  Full report: {report_md.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
