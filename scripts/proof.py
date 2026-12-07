#!/usr/bin/env python3
"""Render HarfBuzz CLI specimen, waterfall, kerning, and glyph-grid proofs.

Outputs high-resolution PNG sheets + a combined multi-page PDF into `proofs/<family>/`.
Uses system `hb-view` / `hb-shape` (HarfBuzz) + Pillow for sheet layout.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
FAMILIES_DIR = REPO_ROOT / "families"
BUILD_ROOT = REPO_ROOT / "build"
PROOFS_ROOT = REPO_ROOT / "proofs"

# 0utlaw.xyz brand palette
PAPER = (243, 233, 210)
PAPER_2 = (231, 216, 182)
RULE = (205, 185, 143)
INK = (35, 25, 15)
INK_2 = (90, 70, 50)
RIDGE = (43, 58, 68)
BLAZE = (255, 106, 19)
HUD = (255, 250, 240)


def _hb_render(
    font_path: Path,
    text: str,
    *,
    font_size: int,
    variations: str | None = None,
    features: str | None = None,
    fg: str = "#23190f",
    bg: str = "#f3e9d2",
    margin: str = "12",
) -> Image.Image:
    """Render a text string with HarfBuzz `hb-view` to a PIL Image."""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        out_png = Path(tmp.name)

    cmd = [
        "hb-view",
        str(font_path),
        "--output-format=png",
        f"--output-file={out_png}",
        f"--font-size={font_size}",
        f"--foreground={fg}",
        f"--background={bg}",
        f"--margin={margin}",
        "--line-space=14",
    ]
    if variations:
        cmd.append(f"--variations={variations}")
    if features:
        cmd.append(f"--features={features}")
    cmd.extend(["--", text])

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        out_png.unlink(missing_ok=True)
        raise RuntimeError(f"hb-view failed: {res.stderr}")

    img = Image.open(out_png).convert("RGBA")
    out_png.unlink(missing_ok=True)
    return img


def _hb_shape(font_path: Path, text: str, features: str | None = None) -> str:
    cmd = ["hb-shape", str(font_path)]
    if features:
        cmd.append(f"--features={features}")
    cmd.extend(["--", text])
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _label_font(size: int = 18) -> ImageFont.ImageFont:
    for candidate in (
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ):
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def _paste_fit(canvas: Image.Image, img: Image.Image, x: int, y: int, max_w: int) -> int:
    if img.width > max_w:
        scale = max_w / img.width
        img = img.resize((max_w, max(1, int(img.height * scale))), Image.Resampling.LANCZOS)
    canvas.paste(img, (x, y), img)
    return y + img.height


def make_brand_specimen(vf_path: Path, cfg: dict, out_path: Path) -> Image.Image:
    if cfg["family"].get("is_mono"):
        return make_mono_specimen(vf_path, cfg, out_path)
    if cfg["family"].get("role") == "sans":
        return make_sans_specimen(vf_path, cfg, out_path)
    W, H = 1800, 1280
    canvas = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(canvas)
    mono_sm = _label_font(18)
    mono_xs = _label_font(15)

    # Dark Ridge header band (echoing Outlaw Holler title screen)
    header_h = 420
    draw.rectangle([0, 0, W, header_h], fill=RIDGE)
    draw.rectangle([0, header_h - 6, W, header_h], fill=BLAZE)
    draw.text(
        (72, 40),
        f"{cfg['family']['name'].upper()} v{cfg['family']['version']}  ·  0UTLAW.XYZ BRAND SPECIMEN  ·  VARIABLE WGHT 400–900",
        fill=HUD,
        font=mono_sm,
    )

    # Hero mark: 0 in blaze orange + utlaw in warm HUD cream
    zero_img = _hb_render(vf_path, "0", font_size=210, variations="wght=900", fg="#ff6a13", bg="#2b3a44", margin="4")
    rest_img = _hb_render(vf_path, "utlaw", font_size=210, variations="wght=900", fg="#fffaf0", bg="#2b3a44", margin="4")
    canvas.paste(zero_img, (68, 96), zero_img)
    canvas.paste(rest_img, (68 + zero_img.width - 14, 96), rest_img)

    sub_img = _hb_render(
        vf_path,
        "Outlaw Holler — Blue Ridge, Virginia",
        font_size=46,
        variations="wght=600",
        fg="#f3e9d2",
        bg="#2b3a44",
        margin="4",
    )
    _paste_fit(canvas, sub_img, 72, 326, W - 144)

    # Weight ramp on parchment field-guide surface
    y = header_h + 46
    draw.text((72, y), "VARIABLE WEIGHT AXIS (wght 400 → 900)", fill=INK_2, font=mono_sm)
    y += 34
    weights = [
        (400, "Regular 400", "0utlaw.xyz  ·  Trailhead & Cabin Workshop"),
        (500, "Medium 500", "Outlaw Holler  ·  Deer Stand & Overlook"),
        (600, "SemiBold 600", "muse.0utlaw.xyz  ·  ~/0utlaw_"),
        (700, "Bold 700", "Sphinx of black quartz, judge my vow."),
        (800, "ExtraBold 800", "BLUE RIDGE HOLLER  100–300 YDS"),
        (900, "Black 900", "0123456789  ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ]
    for w_val, label, sample in weights:
        draw.text((72, y + 18), label, fill=INK_2, font=mono_xs)
        line_img = _hb_render(vf_path, sample, font_size=50, variations=f"wght={w_val}", fg="#23190f", bg="#f3e9d2", margin="6")
        _paste_fit(canvas, line_img, 240, y, W - 300)
        y += max(line_img.height + 16, 76)
        draw.line([(72, y - 8), (W - 72, y - 8)], fill=RULE, width=1)

    # OpenType zero comparison pill at bottom
    y += 14
    draw.text((72, y + 12), "OPENTYPE FEATURES:", fill=INK_2, font=mono_sm)
    z_default = _hb_render(vf_path, "default: 0utlaw 0123", font_size=44, variations="wght=700", fg="#c84a06", bg="#f3e9d2", margin="6")
    z_ss01 = _hb_render(vf_path, "ss01: 0utlaw 0123", font_size=44, variations="wght=700", features="ss01", fg="#2f4a32", bg="#f3e9d2", margin="6")
    canvas.paste(z_default, (310, y), z_default)
    canvas.paste(z_ss01, (980, y), z_ss01)

    canvas.save(out_path)
    return canvas


def make_mono_specimen(vf_path: Path, cfg: dict, out_path: Path) -> Image.Image:
    """Render a dedicated terminal & coding specimen sheet for Outlaw Mono."""
    W, H = 1800, 1340
    canvas = Image.new("RGB", (W, H), (16, 18, 22))
    draw = ImageDraw.Draw(canvas)
    mono_sm = _label_font(18)
    mono_xs = _label_font(15)

    # Terminal dark header band
    header_h = 370
    draw.rectangle([0, 0, W, header_h], fill=(22, 26, 32))
    draw.rectangle([0, header_h - 6, W, header_h], fill=BLAZE)
    draw.text(
        (72, 36),
        f"{cfg['family']['name'].upper()} v{cfg['family']['version']}  ·  600u FIXED-PITCH CODING MONOSPACE  ·  VARIABLE WGHT 400–800",
        fill=HUD,
        font=mono_sm,
    )

    # Hero terminal prompt: ~/0utlaw_
    p1 = _hb_render(vf_path, "~/", font_size=150, variations="wght=500", fg="#8c96a4", bg="#161a20", margin="4")
    p2 = _hb_render(vf_path, "0", font_size=150, variations="wght=800", fg="#ff6a13", bg="#161a20", margin="4")
    p3 = _hb_render(vf_path, "utlaw", font_size=150, variations="wght=800", fg="#fffaf0", bg="#161a20", margin="4")
    p4 = _hb_render(vf_path, "_", font_size=150, variations="wght=800", fg="#ff6a13", bg="#161a20", margin="4")
    x = 68
    for piece in (p1, p2, p3, p4):
        canvas.paste(piece, (x, 96), piece)
        x += piece.width - 8

    sub = _hb_render(
        vf_path,
        "0O 1Il 5S 8B {}[]() <> -> <- <-> => != !== == === <= >= :: && || .. ... //",
        font_size=32,
        variations="wght=500",
        fg="#f3e9d2",
        bg="#161a20",
        margin="4",
    )
    _paste_fit(canvas, sub, 72, 286, W - 144)

    # Code block preview (with all 16 calt ligatures active!)
    y = header_h + 38
    draw.text((72, y), "CODE & LIGATURE SPECIMEN (wght=400 Regular · 16 calt ligatures ON)", fill=(160, 170, 184), font=mono_sm)
    y += 34
    code_lines = [
        ("fn", " track_ridge(pos: Vec3, ...rest) -> Result<f32, Error> {"),
        ("  ", "if pos.y >= 100 && pos.y <= 300 || tag !== \"fog\" {"),
        ("  ", "  let peak = Holler::elevation(0..10, pos) => Ok(peak);"),
        ("  ", "} else if pos.x === 0.0 && a <-> b { return Err(Error::OOB); }"),
        ("}", " // 0utlaw.xyz · 0123456789 · 1Il0O · ~/0utlaw_"),
    ]
    for prefix, rest in code_lines:
        line_img = _hb_render(
            vf_path,
            prefix + rest,
            font_size=34,
            variations="wght=400",
            fg="#ececef",
            bg="#101216",
            margin="4",
        )
        y = _paste_fit(canvas, line_img, 72, y, W - 144) + 10

    y += 18
    draw.line([(72, y), (W - 72, y)], fill=(45, 52, 62), width=2)
    y += 26
    draw.text((72, y), "VARIABLE WEIGHT RAMP (wght 400 → 800)", fill=(160, 170, 184), font=mono_sm)
    y += 34

    weights = [
        (400, "Regular 400", "const range = (d: number) => d >= 100 && d <= 300;"),
        (500, "Medium 500", "fn holler() -> Result<0utlaw, Error> { Ok(0) }"),
        (600, "SemiBold 600", "if (zero != 0 && count == 123456789) { fire(); }"),
        (700, "Bold 700", "~/0utlaw_ $ make build FAMILY=mono  # 1Il0O"),
        (800, "ExtraBold 800", "0123456789  ABCDEFGHIJKLMNOPQRSTUVWXYZ  -> => !="),
    ]
    for w_val, label, sample in weights:
        draw.text((72, y + 12), label, fill=(140, 150, 165), font=mono_xs)
        line_img = _hb_render(vf_path, sample, font_size=36, variations=f"wght={w_val}", fg="#fffaf0", bg="#101216", margin="4")
        _paste_fit(canvas, line_img, 240, y, W - 300)
        y += max(line_img.height + 16, 62)

    # Zero styles & calt comparison
    y += 16
    draw.text((72, y + 10), "ZERO ALTERNATES:", fill=(160, 170, 184), font=mono_sm)
    z0 = _hb_render(vf_path, "default: 0utlaw 0123", font_size=36, variations="wght=700", fg="#ff6a13", bg="#101216", margin="4")
    z1 = _hb_render(vf_path, "ss01: 0utlaw 0123", font_size=36, variations="wght=700", features="ss01", fg="#93c5fd", bg="#101216", margin="4")
    z2 = _hb_render(vf_path, "ss02: 0utlaw 0123", font_size=36, variations="wght=700", features="ss02", fg="#86efac", bg="#101216", margin="4")
    canvas.paste(z0, (290, y), z0)
    canvas.paste(z1, (820, y), z1)
    canvas.paste(z2, (1285, y), z2)

    canvas.save(out_path)
    return canvas


def make_sans_specimen(vf_path: Path, cfg: dict, out_path: Path) -> Image.Image:
    """Render an editorial & UI reading specimen for Outlaw Sans (wght 300–800)."""
    W, H = 1800, 1340
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    mono_sm = _label_font(18)
    mono_xs = _label_font(15)

    # Clean muse.0utlaw.xyz light editorial header
    header_h = 330
    draw.rectangle([0, 0, W, header_h], fill=(246, 246, 247))
    draw.rectangle([0, header_h - 5, W, header_h], fill=BLAZE)
    draw.text(
        (72, 36),
        f"{cfg['family']['name'].upper()} v{cfg['family']['version']}  ·  HUMANIST EDITORIAL & UI SANS  ·  3-MASTER VARIABLE WGHT 300–800",
        fill=(82, 82, 91),
        font=mono_sm,
    )

    h1 = _hb_render(vf_path, "Outlaw Sans", font_size=128, variations="wght=800", fg="#18181b", bg="#f6f6f7", margin="4")
    canvas.paste(h1, (68, 86), h1)
    sub = _hb_render(
        vf_path,
        "Warm, legible reading prose & UI copy for 0utlaw.xyz and muse.0utlaw.xyz — built on the exact same metrics as Display & Mono.",
        font_size=34,
        variations="wght=400",
        fg="#52525b",
        bg="#f6f6f7",
        margin="4",
    )
    _paste_fit(canvas, sub, 72, 244, W - 144)

    # Editorial reading paragraph columns (18px & 24px)
    y = header_h + 44
    draw.text((72, y), "EDITORIAL PROSE SETTING (Regular 400 · muse.0utlaw.xyz measure)", fill=(107, 107, 116), font=mono_sm)
    y += 34
    para = (
        "Outlaw Holler sits in the Blue Ridge Mountains of Virginia — a walk through oaks, pines, and\n"
        "ridgelines from the trailhead sign to the cabin workshop, deer stand, rifle range, and overlook.\n"
        "Every glyph in Outlaw Sans shares the exact 1000 UPM vertical grid of Outlaw Display and Outlaw\n"
        "Mono, so headlines, long-form essays, and inline code align naturally without optical friction."
    )
    p_img = _hb_render(vf_path, para, font_size=30, variations="wght=400", fg="#18181b", bg="#ffffff", margin="6")
    y = _paste_fit(canvas, p_img, 72, y, W - 144) + 28
    draw.line([(72, y), (W - 72, y)], fill=(230, 230, 233), width=2)
    y += 26

    draw.text((72, y), "3-MASTER VARIABLE WEIGHT RAMP (Light 300 → Regular 400 → ExtraBold 800)", fill=(107, 107, 116), font=mono_sm)
    y += 34
    weights = [
        (300, "Light 300", "The ridge haze lifts early over the Virginia holler. 2026"),
        (400, "Regular 400", "Trailhead sign, cabin workshop, deer stand, and overlook."),
        (500, "Medium 500", "“Sphinx of black quartz, judge my vow.” — 100–300 yds"),
        (600, "SemiBold 600", "Open apertures and balanced kerning keep small UI crisp."),
        (700, "Bold 700", "Outlaw Display · Outlaw Sans · Outlaw Mono"),
        (800, "ExtraBold 800", "0123456789  ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ]
    for w_val, label, sample in weights:
        draw.text((72, y + 12), label, fill=(107, 107, 116), font=mono_xs)
        line_img = _hb_render(vf_path, sample, font_size=38, variations=f"wght={w_val}", fg="#18181b", bg="#ffffff", margin="4")
        _paste_fit(canvas, line_img, 240, y, W - 300)
        y += max(line_img.height + 16, 62)

    y += 14
    draw.text((72, y + 12), "OPENTYPE ZERO:", fill=(107, 107, 116), font=mono_sm)
    z0 = _hb_render(vf_path, "default prose: 2026 · 0utlaw 0123", font_size=38, variations="wght=600", fg="#18181b", bg="#ffffff", margin="4")
    z1 = _hb_render(vf_path, "zero/ss01: 2026 · 0utlaw 0123", font_size=38, variations="wght=600", features="zero", fg="#ea580c", bg="#ffffff", margin="4")
    canvas.paste(z0, (290, y), z0)
    canvas.paste(z1, (1010, y), z1)

    canvas.save(out_path)
    return canvas


def make_waterfall(vf_path: Path, cfg: dict, out_path: Path) -> Image.Image:
    W, H = 1800, 1280
    canvas = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(canvas)
    mono_sm = _label_font(18)
    mono_xs = _label_font(15)

    is_mono = bool(cfg["family"].get("is_mono"))
    is_sans = cfg["family"].get("role") == "sans"
    max_w = 800 if (is_mono or is_sans) else 900
    max_lbl = f"EXTRABOLD (wght={max_w})" if max_w == 800 else f"BLACK (wght={max_w})"

    draw.text((72, 42), f"{cfg['family']['name'].upper()}  ·  SIZE & WEIGHT WATERFALL", fill=INK, font=mono_sm)
    draw.line([(72, 74), (W - 72, 74)], fill=BLAZE, width=3)

    col_w = (W - 180) // 2
    columns = [
        ("REGULAR (wght=400)", "wght=400", 72),
        (max_lbl, f"wght={max_w}", 72 + col_w + 36),
    ]
    sizes = [54, 42, 32, 24, 18, 15, 13] if is_mono else [72, 54, 42, 32, 26, 20, 16]
    sample = "0utlaw => fn(x != 0) -> 1Il0O" if is_mono else "0utlaw Holler: Pack my box with 50 jugs."

    for title, var_str, col_x in columns:
        y = 98
        draw.text((col_x, y), title, fill=INK_2, font=mono_sm)
        y += 38
        for sz in sizes:
            draw.text((col_x, y + 4), f"{sz}px", fill=INK_2, font=mono_xs)
            img = _hb_render(vf_path, sample, font_size=sz, variations=var_str, fg="#23190f", bg="#f3e9d2", margin="4")
            y = _paste_fit(canvas, img, col_x + 56, y, col_w - 60) + 18
            draw.line([(col_x, y - 9), (col_x + col_w, y - 9)], fill=RULE, width=1)

        # Full alphabet block
        y += 14
        alpha_block = (
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz\n0123456789 {}[]()<> != == => -> <= >= ::\n.,:;!?-–—_/\\|'\"`^~&$%@#+=*"
            if is_mono
            else "ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz\n0123456789  .,:;!?-–—_/()[]'\"~&@#+=*"
        )
        img = _hb_render(vf_path, alpha_block, font_size=30 if is_mono else 34, variations=var_str, fg="#23190f", bg="#f3e9d2", margin="8")
        _paste_fit(canvas, img, col_x, y, col_w)

    canvas.save(out_path)
    return canvas


def make_kerning_proof(vf_path: Path, cfg: dict, out_path: Path) -> Image.Image:
    W, H = 1800, 1180
    canvas = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(canvas)
    mono_sm = _label_font(18)
    mono_xs = _label_font(15)

    draw.text((72, 42), f"{cfg['family']['name'].upper()}  ·  SPACING, RHYTHM & KERNING PROOF", fill=INK, font=mono_sm)
    draw.line([(72, 74), (W - 72, 74)], fill=BLAZE, width=3)

    lines = [
        ("BRAND", "0utlaw  0utlaw.xyz  Outlaw Holler  muse.0utlaw.xyz"),
        ("CAPS RHYTHM", "HHHOHOOO  HHAVAWATAY  LLTLVLWL  TTaTeToTrTu"),
        ("LOWER RHYTHM", "nnnonooo  nnrnvnwnyn  ffafof  0123456789"),
        ("KERN PAIRS", "AV VA AW WA AY YA LT LV LW LY Ta Te To Va Ve Vo Wa We Wo"),
        ("PUNCTUATION", "P. F. T. V. W. Y. r. v. w. y.  ~/0utlaw_  [100–300]"),
    ]

    y = 104
    for label, text in lines:
        draw.text((72, y), f"{label}  (Regular 400 / Bold 700)", fill=INK_2, font=mono_xs)
        y += 24
        r_img = _hb_render(vf_path, text, font_size=46, variations="wght=400", fg="#23190f", bg="#f3e9d2", margin="4")
        y = _paste_fit(canvas, r_img, 72, y, W - 144) + 6
        b_img = _hb_render(vf_path, text, font_size=46, variations="wght=700", fg="#2b3a44", bg="#f3e9d2", margin="4")
        y = _paste_fit(canvas, b_img, 72, y, W - 144) + 22
        draw.line([(72, y - 10), (W - 72, y - 10)], fill=RULE, width=1)

    canvas.save(out_path)
    return canvas


def make_glyph_grid(vf_path: Path, inspect_path: Path, cfg: dict, out_path: Path) -> Image.Image:
    data = json.loads(inspect_path.read_text(encoding="utf-8"))
    master = data["masters"][0]
    LIGA_SAMPLES = {
        "zero.plain": ("0", "ss01"),
        "zero.slash": ("0", "ss01"),
        "zero.dot": ("0", "ss02"),
        "hyphen_greater.liga": ("->", "calt"),
        "less_hyphen.liga": ("<-", "calt"),
        "equal_greater.liga": ("=>", "calt"),
        "exclam_equal.liga": ("!=", "calt"),
        "equal_equal.liga": ("==", "calt"),
        "less_equal.liga": ("<=", "calt"),
        "greater_equal.liga": (">=", "calt"),
        "colon_colon.liga": ("::", "calt"),
        "amp_amp.liga": ("&&", "calt"),
        "bar_bar.liga": ("||", "calt"),
        "period_period.liga": ("..", "calt"),
        "slash_slash.liga": ("//", "calt"),
        "equal_equal_equal.liga": ("===", "calt"),
        "exclam_equal_equal.liga": ("!==", "calt"),
        "less_hyphen_greater.liga": ("<->", "calt"),
        "period_period_period.liga": ("...", "calt"),
    }

    glyph_names = [
        n for n in data["glyphOrder"]
        if n not in (".notdef", "space") and not n.endswith(".spacer")
    ]

    cols = 13
    cell_w, cell_h = 128, 134
    pad_x, pad_y = 68, 108
    rows = (len(glyph_names) + cols - 1) // cols
    W = pad_x * 2 + cols * cell_w
    H = pad_y + rows * cell_h + 64

    canvas = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(canvas)
    mono_sm = _label_font(18)
    mono_xs = _label_font(12)

    draw.text(
        (pad_x, 40),
        f"{cfg['family']['name'].upper()}  ·  GLYPH REPERTOIRE ({len(data['glyphOrder'])} GLYPHS · REGULAR 400)",
        fill=INK,
        font=mono_sm,
    )
    draw.line([(pad_x, 72), (W - pad_x, 72)], fill=BLAZE, width=3)

    for idx, gname in enumerate(glyph_names):
        g = master["glyphs"][gname]
        r, c = divmod(idx, cols)
        x0 = pad_x + c * cell_w
        y0 = pad_y + r * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4], fill=(250, 244, 230), outline=RULE, width=1)

        uni = g.get("unicode")
        if uni is not None:
            ch = chr(uni)
            feat = None
        elif gname in LIGA_SAMPLES:
            ch, feat = LIGA_SAMPLES[gname]
        else:
            ch = None
            feat = None

        if ch is not None:
            g_img = _hb_render(
                vf_path,
                ch,
                font_size=48 if len(ch) > 1 else 62,
                variations="wght=400",
                features=feat,
                fg="#23190f",
                bg="#faf4e6",
                margin="4",
            )
            gx = x0 + (cell_w - g_img.width) // 2
            gy = y0 + max(8, (cell_h - 32 - g_img.height) // 2)
            canvas.paste(g_img, (gx, gy), g_img)

        uni_lbl = f"U+{uni:04X}" if uni is not None else "alt"
        draw.text((x0 + 10, y0 + cell_h - 32), gname[:12], fill=INK, font=mono_xs)
        draw.text((x0 + 10, y0 + cell_h - 18), f"{uni_lbl}  w:{g['width']}", fill=INK_2, font=mono_xs)

    canvas.save(out_path)
    return canvas


def discover_families() -> list[str]:
    return sorted(p.parent.name for p in FAMILIES_DIR.glob("*/family.toml"))


def proof_family(family_slug: str, *, publish: bool = False) -> None:
    family_dir = FAMILIES_DIR / family_slug
    cfg = tomllib.loads((family_dir / "family.toml").read_text(encoding="utf-8"))
    manifest_path = BUILD_ROOT / family_slug / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"Build missing for '{family_slug}'. Run `make build FAMILY={family_slug}` first.")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    vf_path = BUILD_ROOT / manifest["variable"]["ttf"]
    inspect_path = BUILD_ROOT / family_slug / "ufo-inspect.json"

    out_dir = PROOFS_ROOT / family_slug
    out_dir.mkdir(parents=True, exist_ok=True)

    brand_png = out_dir / "specimen-brand.png"
    p1 = make_brand_specimen(vf_path, cfg, brand_png)
    p2 = make_waterfall(vf_path, cfg, out_dir / "waterfall.png")
    p3 = make_kerning_proof(vf_path, cfg, out_dir / "kerning-proof.png")
    p4 = make_glyph_grid(vf_path, inspect_path, cfg, out_dir / "glyph-grid.png")

    pdf_path = out_dir / "specimen.pdf"
    p1.save(pdf_path, save_all=True, append_images=[p2, p3, p4], resolution=144.0)

    print(f"[{family_slug}] Wrote proofs to {out_dir.relative_to(REPO_ROOT)}/")
    print("  - specimen-brand.png")
    print("  - waterfall.png")
    print("  - kerning-proof.png")
    print("  - glyph-grid.png")
    print("  - specimen.pdf")
    print(f"  hb-shape '0utlaw' (default): {_hb_shape(vf_path, '0utlaw')}")
    print(f"  hb-shape '0utlaw' (ss01)   : {_hb_shape(vf_path, '0utlaw', features='ss01')}")

    if publish:
        pub_dir = REPO_ROOT / "docs" / "specimens"
        pub_dir.mkdir(parents=True, exist_ok=True)
        pub_png = pub_dir / f"{family_slug}-specimen.png"
        pub_pdf = pub_dir / f"{family_slug}-specimen.pdf"
        shutil.copy2(brand_png, pub_png)
        shutil.copy2(pdf_path, pub_pdf)
        print(f"[{family_slug}] Published -> {pub_png.relative_to(REPO_ROOT)}, {pub_pdf.relative_to(REPO_ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate HarfBuzz visual proof sheets.")
    parser.add_argument("--family", default="display", help="Family slug (default: display)")
    parser.add_argument("--all", action="store_true", help="Proof all active families")
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Copy specimen PNG & multi-page PDF into tracked docs/specimens/ for README/docs",
    )
    args = parser.parse_args()

    if not shutil.which("hb-view") or not shutil.which("hb-shape"):
        raise SystemExit("HarfBuzz CLI (`hb-view` / `hb-shape`) is required. Install with `brew install harfbuzz`.")

    targets = discover_families() if args.all else [args.family]
    for slug in targets:
        proof_family(slug, publish=args.publish)


if __name__ == "__main__":
    main()
