#!/usr/bin/env python3
"""Generate canonical UFO 3 masters and Designspace for Outlaw Mono."""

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

from glyphs_mono import MONO_GLYPH_SPECS  # noqa: E402
from metrics import (  # noqa: E402
    ADVANCE,
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    INSTANCES,
    MASTERS,
    UPM,
    X_HEIGHT,
    MonoMaster,
)

FAMILY_NAME = "Outlaw Mono"
POSTSCRIPT_PREFIX = "OutlawMono"
VERSION_MAJOR = 0
VERSION_MINOR = 1


def build_ufo(m: MonoMaster, features_text: str) -> Font:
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

    # Vertical metrics matching Outlaw Display so mixed-line baselines align seamlessly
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
    # Monospace PANOSE (proportion = 9) + fixed pitch flag
    info.openTypeOS2Panose = [2, 11, 5 if m.weight_value <= 500 else 8, 9, 2, 2, 3, 2, 2, 4]
    info.postscriptIsFixedPitch = True

    info.copyright = "Copyright (c) 2026 Jordan (0utlaw.xyz), with Reserved Font Name Outlaw."
    info.openTypeNameDesigner = "Jordan (0utlaw.xyz)"
    info.openTypeNameDesignerURL = "https://0utlaw.xyz"
    info.openTypeNameManufacturer = "0utlaw.xyz"
    info.openTypeNameManufacturerURL = "https://0utlaw.xyz"
    info.openTypeNameLicense = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    info.openTypeNameDescription = (
        "Outlaw Mono: a fixed-pitch coding & terminal typeface crafted for 0utlaw.xyz and muse.0utlaw.xyz."
    )
    info.postscriptFontName = f"{POSTSCRIPT_PREFIX}-{m.style_name}"
    info.postscriptFullName = f"{FAMILY_NAME} {m.style_name}"
    info.postscriptUnderlinePosition = -110
    info.postscriptUnderlineThickness = round(m.bar * 0.72)

    glyph_order: list[str] = []
    for spec in MONO_GLYPH_SPECS:
        glyph = font.newGlyph(spec.name)
        pen = glyph.getPen()
        spec.builder(pen, m)
        glyph.width = ADVANCE
        if spec.unicode is not None:
            glyph.unicode = spec.unicode
        glyph_order.append(spec.name)

    font.lib["public.glyphOrder"] = glyph_order
    font.features.text = features_text
    return font


def write_designspace(master_files: list[tuple[MonoMaster, Path]]) -> Path:
    doc = DesignSpaceDocument()

    axis = AxisDescriptor()
    axis.tag = "wght"
    axis.name = "Weight"
    axis.minimum = 400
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

    master_files: list[tuple[MonoMaster, Path]] = []
    for m in MASTERS:
        ufo_path = SOURCES_DIR / f"{POSTSCRIPT_PREFIX}-{m.style_name}.ufo"
        if ufo_path.exists():
            shutil.rmtree(ufo_path)
        font = build_ufo(m, features_text)
        font.save(ufo_path, overwrite=True)
        master_files.append((m, ufo_path))
        print(f"Wrote {ufo_path.relative_to(FAMILY_DIR.parent.parent)} ({len(font)} glyphs, fixed width={ADVANCE})")

    ds_path = write_designspace(master_files)
    print(f"Wrote {ds_path.relative_to(FAMILY_DIR.parent.parent)}")


if __name__ == "__main__":
    main()
