#!/usr/bin/env python3
"""Generate canonical UFO 3 masters and Designspace for Outlaw Display."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

# Allow running directly from repo root or design/
DESIGN_DIR = Path(__file__).resolve().parent
FAMILY_DIR = DESIGN_DIR.parent
SOURCES_DIR = FAMILY_DIR / "sources"
FEATURES_FILE = FAMILY_DIR / "features" / "main.fea"

if str(DESIGN_DIR) not in sys.path:
    sys.path.insert(0, str(DESIGN_DIR))

from fontTools.designspaceLib import (  # noqa: E402
    AxisDescriptor,
    DesignSpaceDocument,
    InstanceDescriptor,
    SourceDescriptor,
)
from ufoLib2 import Font  # noqa: E402

from glyphs_latin import BASE_KERNING, GLYPH_SPECS  # noqa: E402
from metrics import (  # noqa: E402
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    INSTANCES,
    MASTERS,
    UPM,
    X_HEIGHT,
    MasterParams,
)

FAMILY_NAME = "Outlaw Display"
POSTSCRIPT_PREFIX = "OutlawDisplay"
VERSION_MAJOR = 0
VERSION_MINOR = 1


def build_ufo(m: MasterParams, features_text: str) -> Font:
    font = Font()
    info = font.info
    info.familyName = FAMILY_NAME
    info.styleName = m.style_name
    info.versionMajor = VERSION_MAJOR
    info.versionMinor = VERSION_MINOR
    info.unitsPerEm = UPM
    info.ascender = ASCENDER
    info.descender = DESCENDER
    info.capHeight = CAP_HEIGHT
    info.xHeight = X_HEIGHT

    # Vertical metrics (explicit OS/2 + hhea so browsers, macOS, and Windows agree)
    info.openTypeOS2TypoAscender = ASCENDER
    info.openTypeOS2TypoDescender = DESCENDER
    info.openTypeOS2TypoLineGap = 90
    info.openTypeOS2WinAscent = ASCENDER + 140
    info.openTypeOS2WinDescent = abs(DESCENDER) + 60
    info.openTypeHheaAscender = ASCENDER + 140
    info.openTypeHheaDescender = DESCENDER - 60
    info.openTypeHheaLineGap = 0
    info.openTypeOS2Selection = [7]  # USE_TYPO_METRICS
    info.openTypeOS2WeightClass = m.weight_class
    info.openTypeOS2WidthClass = 5
    info.openTypeOS2VendorID = "0UTL"

    info.copyright = "Copyright (c) 2026 Jordan (0utlaw.xyz), with Reserved Font Name Outlaw."
    info.openTypeNameDesigner = "Jordan (0utlaw.xyz)"
    info.openTypeNameDesignerURL = "https://0utlaw.xyz"
    info.openTypeNameManufacturer = "0utlaw.xyz"
    info.openTypeNameManufacturerURL = "https://0utlaw.xyz"
    info.openTypeNameLicense = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    info.openTypeNameDescription = (
        "Outlaw Display: a variable slab-serif typeface crafted for 0utlaw.xyz (Outlaw Holler)."
    )
    info.postscriptFontName = f"{POSTSCRIPT_PREFIX}-{m.style_name}"
    info.postscriptFullName = f"{FAMILY_NAME} {m.style_name}"
    info.postscriptUnderlinePosition = -110
    info.postscriptUnderlineThickness = round(m.bar * 0.72)

    glyph_order: list[str] = []
    for spec in GLYPH_SPECS:
        glyph = font.newGlyph(spec.name)
        pen = glyph.getPen()
        width = spec.builder(pen, m)
        glyph.width = round(width)
        if spec.unicode is not None:
            glyph.unicode = spec.unicode
        glyph_order.append(spec.name)

    font.lib["public.glyphOrder"] = glyph_order

    # Kerning (slightly tighter ratio on Black master to keep display rhythm crisp)
    kern_scale = 1.0 if m.weight_value <= 400 else 0.85
    for pair, val in BASE_KERNING.items():
        if pair[0] in font and pair[1] in font:
            font.kerning[pair] = round(val * kern_scale)

    font.features.text = features_text
    return font


def write_designspace(master_files: list[tuple[MasterParams, Path]]) -> Path:
    doc = DesignSpaceDocument()

    axis = AxisDescriptor()
    axis.tag = "wght"
    axis.name = "Weight"
    axis.minimum = 400
    axis.default = 400
    axis.maximum = 900
    doc.addAxis(axis)

    for m, ufo_path in master_files:
        src = SourceDescriptor()
        src.path = str(ufo_path)
        src.filename = ufo_path.name
        src.familyName = FAMILY_NAME
        src.styleName = m.style_name
        src.name = f"{POSTSCRIPT_PREFIX}-{m.style_name}"
        src.location = {"Weight": m.weight_value}
        if m.weight_value == 400:
            src.copyLib = True
            src.copyInfo = True
            src.copyGroups = True
            src.copyFeatures = True
        doc.addSource(src)

    for style_name, weight_val in INSTANCES:
        inst = InstanceDescriptor()
        inst.familyName = FAMILY_NAME
        inst.styleName = style_name
        inst.name = f"{POSTSCRIPT_PREFIX}-{style_name}"
        inst.filename = f"instances/{POSTSCRIPT_PREFIX}-{style_name}.ufo"
        inst.postScriptFontName = f"{POSTSCRIPT_PREFIX}-{style_name}"
        inst.location = {"Weight": weight_val}
        doc.addInstance(inst)

    ds_path = SOURCES_DIR / f"{POSTSCRIPT_PREFIX}.designspace"
    doc.write(ds_path)
    return ds_path


def main() -> None:
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    features_text = FEATURES_FILE.read_text(encoding="utf-8") if FEATURES_FILE.exists() else ""

    master_files: list[tuple[MasterParams, Path]] = []
    for m in MASTERS:
        ufo_path = SOURCES_DIR / f"{POSTSCRIPT_PREFIX}-{m.style_name}.ufo"
        if ufo_path.exists():
            shutil.rmtree(ufo_path)
        font = build_ufo(m, features_text)
        font.save(ufo_path, overwrite=True)
        master_files.append((m, ufo_path))
        print(f"Wrote {ufo_path.relative_to(FAMILY_DIR.parent.parent)} ({len(font)} glyphs)")

    ds_path = write_designspace(master_files)
    print(f"Wrote {ds_path.relative_to(FAMILY_DIR.parent.parent)}")


if __name__ == "__main__":
    main()
