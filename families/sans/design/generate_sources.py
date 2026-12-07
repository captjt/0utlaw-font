#!/usr/bin/env python3
"""Generate canonical 3-master UFO 3 sources and Designspace for Outlaw Sans."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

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

from glyphs_sans import SANS_GLYPH_SPECS, SANS_KERNING  # noqa: E402
from metrics import (  # noqa: E402
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    INSTANCES,
    MASTERS,
    UPM,
    X_HEIGHT,
    SansMaster,
)

FAMILY_NAME = "Outlaw Sans"
POSTSCRIPT_PREFIX = "OutlawSans"
VERSION_MAJOR = 0
VERSION_MINOR = 2


def build_ufo(m: SansMaster, features_text: str) -> Font:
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

    # Identical vertical metrics to Outlaw Display & Outlaw Mono for seamless inline pairing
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
        "Outlaw Sans: a humanist editorial & UI sans-serif crafted for 0utlaw.xyz and muse.0utlaw.xyz."
    )
    info.postscriptFontName = f"{POSTSCRIPT_PREFIX}-{m.style_name}"
    info.postscriptFullName = f"{FAMILY_NAME} {m.style_name}"
    info.postscriptUnderlinePosition = -110
    info.postscriptUnderlineThickness = round(m.bar * 0.72)

    glyph_order: list[str] = []
    for spec in SANS_GLYPH_SPECS:
        glyph = font.newGlyph(spec.name)
        pen = glyph.getPen()
        width = spec.builder(pen, m)
        glyph.width = round(width)
        if spec.unicode is not None:
            glyph.unicode = spec.unicode
        glyph_order.append(spec.name)

    font.lib["public.glyphOrder"] = glyph_order

    kern_scale = 1.04 if m.weight_value <= 300 else (1.0 if m.weight_value <= 400 else 0.85)
    for pair, val in SANS_KERNING.items():
        if pair[0] in font and pair[1] in font:
            font.kerning[pair] = round(val * kern_scale)

    font.features.text = features_text
    return font


def write_designspace(master_files: list[tuple[SansMaster, Path]]) -> Path:
    doc = DesignSpaceDocument()

    axis = AxisDescriptor()
    axis.tag = "wght"
    axis.name = "Weight"
    axis.minimum = 300
    axis.default = 400
    axis.maximum = 800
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

    master_files: list[tuple[SansMaster, Path]] = []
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
