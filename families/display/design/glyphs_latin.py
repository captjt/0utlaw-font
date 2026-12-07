"""Glyph builders for Outlaw Display (v0.1 Alpha prototype).

Covers Basic Latin (A-Z, a-z), numerals 0-9 (with Outlaw's signature slashed
zero as default plus `zero.plain` for `ss01`), and core punctuation/brand symbols.

Every builder receives `(pen, m: MasterParams)` and returns `(advance_width, unicode_int | None)`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from metrics import (
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    OVERSHOOT,
    X_HEIGHT,
    MasterParams,
)
from primitives import (
    draw_bottom_left_hook,
    draw_bottom_right_hook,
    draw_c_arc,
    draw_d_bowl,
    draw_diag_bar,
    draw_e_glyph,
    draw_hook_arch,
    draw_oval,
    draw_paren,
    draw_poly,
    draw_rect,
    draw_ring,
    draw_s_curve,
    draw_slab,
    draw_top_left_arch,
    draw_u_arch,
)

GlyphFn = Callable[[object, MasterParams], float]


@dataclass(frozen=True)
class GlyphSpec:
    name: str
    unicode: int | None
    builder: GlyphFn


def _w(base: float, m: MasterParams) -> float:
    """Scale glyph width slightly with weight so heavy counters breathe."""
    return round(base * m.width_scale)


def _cap_slab_top(pen, cx: float, m: MasterParams, half_w: float | None = None) -> None:
    hw = half_w if half_w is not None else (m.stem * 0.5 + m.slab_ext)
    draw_slab(pen, cx, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, hw, bevel=8)


def _cap_slab_bot(pen, cx: float, m: MasterParams, half_w: float | None = None) -> None:
    hw = half_w if half_w is not None else (m.stem * 0.5 + m.slab_ext)
    draw_slab(pen, cx, 0, m.slab_h, hw, bevel=8)


def _lc_slab_top(
    pen, cx: float, y_top: float, m: MasterParams, left_only: bool = False, half_w: float | None = None
) -> None:
    if left_only:
        x1 = cx + m.lc_stem * 0.5
        x0 = cx - m.lc_stem * 0.5 - m.lc_slab_ext
        draw_slab(pen, (x0 + x1) * 0.5, y_top - m.lc_slab_h, y_top, (x1 - x0) * 0.5, bevel=6)
    else:
        hw = half_w if half_w is not None else (m.lc_stem * 0.5 + m.lc_slab_ext)
        draw_slab(pen, cx, y_top - m.lc_slab_h, y_top, hw, bevel=6)


def _lc_slab_bot(pen, cx: float, m: MasterParams, half_w: float | None = None) -> None:
    hw = half_w if half_w is not None else (m.lc_stem * 0.5 + m.lc_slab_ext)
    draw_slab(pen, cx, 0, m.lc_slab_h, hw, bevel=6)


# =============================================================================
# Control / Space
# =============================================================================


def g_notdef(pen, m: MasterParams) -> float:
    w = 600.0
    pad = 60.0
    t = 52.0
    draw_rect(pen, pad, 0, w - pad, CAP_HEIGHT)
    draw_rect(pen, pad + t, t, w - pad - t, CAP_HEIGHT - t, cw=True)
    return w


def g_space(pen, m: MasterParams) -> float:
    return _w(260, m)


# =============================================================================
# Numerals (with signature Outlaw Slashed Zero)
# =============================================================================


def g_zero_plain(pen, m: MasterParams) -> float:
    w = _w(640, m)
    lsb = m.lsb_base + 12
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        w - lsb,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.96,
        m.bar * 1.02,
        kappa=m.kappa,
    )
    return w


def g_zero(pen, m: MasterParams) -> float:
    """Signature 0utlaw zero: sturdy slab-serif oval with an unmistakable diagonal slash."""
    w = g_zero_plain(pen, m)
    lsb = m.lsb_base + 12
    x0 = lsb + m.stem * 0.72
    x1 = w - lsb - m.stem * 0.72
    y0 = m.bar * 0.78
    y1 = CAP_HEIGHT - m.bar * 0.78
    draw_diag_bar(pen, x0, y0, x1, y1, m.slash_w, horizontal_ends=False)
    return w


def g_one(pen, m: MasterParams) -> float:
    w = _w(520, m)
    cx = w * 0.52
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, CAP_HEIGHT)
    # Sturdy base slab
    _cap_slab_bot(pen, cx, m, half_w=m.stem * 0.5 + m.slab_ext * 1.55)
    # Left flag / nose at top
    draw_rect(pen, cx - m.stem * 0.5 - m.slab_ext * 1.4, CAP_HEIGHT - m.slab_h * 1.15, cx + m.stem * 0.5, CAP_HEIGHT)
    return w


def g_two(pen, m: MasterParams) -> float:
    w = _w(600, m)
    lsb = m.lsb_base + 12
    rx = w - lsb
    # Clean open top arch sweeping smoothly into the right belly (no inward curl on left)
    arch_bot = CAP_HEIGHT * 0.52
    draw_top_left_arch(
        pen,
        lsb + 14,
        arch_bot,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.94,
        m.bar * 0.96,
        kappa=m.kappa,
    )
    # Diagonal neck descending smoothly from right belly to bottom-left base
    draw_diag_bar(
        pen,
        lsb + m.stem * 0.56,
        m.bar * 0.45,
        rx - m.stem * 0.47,
        arch_bot + m.bar * 0.35,
        m.stem * 0.94,
        horizontal_ends=True,
    )
    # Heavy flat base with carved vertical right spur
    draw_rect(pen, lsb, 0, rx, m.bar * 1.02)
    draw_rect(pen, rx - m.bar * 0.90, 0, rx, m.bar * 1.95)
    return w


def g_three(pen, m: MasterParams) -> float:
    w = _w(600, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    mid = CAP_HEIGHT * 0.53
    # Upper open-left lobe
    draw_c_arc(
        pen,
        lsb + 26,
        mid - m.bar * 0.44,
        rx - 14,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.88,
        m.bar * 0.92,
        open_right=False,
        gap_top=0.20,
        gap_bot=0.20,
        kappa=m.kappa,
    )
    # Lower open-left lobe
    draw_c_arc(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        mid + m.bar * 0.44,
        m.stem * 0.94,
        m.bar * 0.95,
        open_right=False,
        gap_top=0.20,
        gap_bot=0.22,
        kappa=m.kappa,
    )
    # Clean horizontal center tie tucked cleanly inside waist
    draw_rect(pen, w * 0.39, mid - m.bar * 0.42, rx - m.stem * 0.72, mid + m.bar * 0.42)
    return w


def g_four(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 4
    rx = w - lsb
    stem_x = w * 0.65
    bar_y = CAP_HEIGHT * 0.28
    # Vertical stem
    draw_rect(pen, stem_x - m.stem * 0.5, 0, stem_x + m.stem * 0.5, CAP_HEIGHT)
    _cap_slab_bot(pen, stem_x, m, half_w=m.stem * 0.5 + m.slab_ext * 1.15)
    # Crossbar
    draw_rect(pen, lsb, bar_y, rx, bar_y + m.bar)
    # Diagonal from top of stem to left of crossbar
    draw_diag_bar(
        pen,
        lsb + m.stem * 0.45,
        bar_y + m.bar * 0.5,
        stem_x - m.stem * 0.08,
        CAP_HEIGHT,
        m.stem * 0.85,
        horizontal_ends=True,
    )
    return w


def g_five(pen, m: MasterParams) -> float:
    w = _w(600, m)
    lsb = m.lsb_base + 12
    rx = w - lsb
    mid = CAP_HEIGHT * 0.57
    # Top bar & left vertical neck
    draw_rect(pen, lsb + 16, CAP_HEIGHT - m.bar * 1.02, rx - 16, CAP_HEIGHT)
    draw_rect(pen, lsb + 16, mid - m.bar * 0.30, lsb + 16 + m.stem * 0.88, CAP_HEIGHT)
    # Lower bowl
    draw_c_arc(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        mid + m.bar * 0.42,
        m.stem * 0.94,
        m.bar * 0.96,
        open_right=False,
        gap_top=0.38,
        gap_bot=0.30,
        kappa=m.kappa,
    )
    return w


def g_six(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 10
    rx = w - lsb
    bowl_top = CAP_HEIGHT * 0.60
    # Lower full ring
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        bowl_top,
        m.stem * 0.94,
        m.bar * 0.94,
        kappa=m.kappa,
    )
    # Open upper hook arching up from left side of lower bowl
    draw_hook_arch(
        pen,
        lsb,
        bowl_top * 0.42,
        rx - 22,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.94,
        m.bar * 0.96,
        kappa=m.kappa,
    )
    return w


def g_seven(pen, m: MasterParams) -> float:
    w = _w(580, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    # Top bar + left serif drop
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 1.08, rx, CAP_HEIGHT)
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 2.1, lsb + m.bar * 0.92, CAP_HEIGHT)
    # Diagonal leg
    draw_diag_bar(
        pen,
        lsb + (rx - lsb) * 0.28,
        0,
        rx - m.stem * 0.52,
        CAP_HEIGHT - m.bar * 0.35,
        m.stem * 0.98,
        horizontal_ends=True,
    )
    return w


def g_eight(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 10
    rx = w - lsb
    mid = CAP_HEIGHT * 0.52
    # Upper ring (slightly narrower)
    draw_ring(
        pen,
        lsb + 22,
        mid - m.bar * 0.45,
        rx - 22,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.90,
        m.bar * 0.92,
        kappa=m.kappa,
    )
    # Lower ring
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        mid + m.bar * 0.45,
        m.stem * 0.96,
        m.bar * 0.96,
        kappa=m.kappa,
    )
    return w


def g_nine(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 10
    rx = w - lsb
    bowl_bot = CAP_HEIGHT * 0.40
    # Upper ring
    draw_ring(
        pen,
        lsb,
        bowl_bot,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.94,
        m.bar * 0.94,
        kappa=m.kappa,
    )
    # Lower open curved tail descending on the right and hooking left at baseline
    draw_bottom_left_hook(
        pen,
        lsb + 22,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT * 0.64,
        m.stem * 0.94,
        m.bar * 0.96,
        kappa=m.kappa,
    )
    return w


# =============================================================================
# Uppercase A–Z
# =============================================================================


def g_A(pen, m: MasterParams) -> float:
    w = _w(700, m)
    cx = w * 0.5
    lx = m.lsb_base + m.slab_ext + m.stem * 0.45
    rx = w - lx
    draw_diag_bar(pen, lx, 0, cx - m.stem * 0.16, CAP_HEIGHT, m.stem * 0.92)
    draw_diag_bar(pen, rx, 0, cx + m.stem * 0.16, CAP_HEIGHT, m.stem * 0.98)
    # Top cap flat bridge
    draw_rect(pen, cx - m.stem * 0.62, CAP_HEIGHT - m.bar * 0.9, cx + m.stem * 0.62, CAP_HEIGHT)
    # Crossbar
    bar_y = CAP_HEIGHT * 0.27
    t = bar_y / CAP_HEIGHT
    xl = lx + (cx - lx) * t
    xr = rx - (rx - cx) * t
    draw_rect(pen, xl, bar_y, xr, bar_y + m.bar * 0.92)
    # Base slabs
    _cap_slab_bot(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.95)
    _cap_slab_bot(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.95)
    return w


def g_B(pen, m: MasterParams) -> float:
    w = _w(660, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 8
    mid = CAP_HEIGHT * 0.52
    # Upper bowl
    draw_d_bowl(pen, x0, mid - m.bar * 0.45, rx - 22, CAP_HEIGHT, m.stem, m.bar * 0.95, kappa=m.kappa)
    # Lower bowl
    draw_d_bowl(pen, x0, 0, rx, mid + m.bar * 0.45, m.stem, m.bar, kappa=m.kappa)
    # Left slabs
    draw_slab(pen, sx - m.slab_ext * 0.45, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    draw_slab(pen, sx - m.slab_ext * 0.45, 0, m.slab_h, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    return w


def g_C(pen, m: MasterParams) -> float:
    w = _w(650, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    draw_c_arc(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.stem,
        m.bar,
        open_right=True,
        gap_top=0.28,
        gap_bot=0.26,
        kappa=m.kappa,
    )
    # Flush carved top terminal slab (aligned with outer right arc edge)
    draw_rect(pen, rx - m.slab_h * 1.15, CAP_HEIGHT * 0.68, rx, CAP_HEIGHT * 0.86)
    return w


def g_D(pen, m: MasterParams) -> float:
    w = _w(690, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 8
    draw_d_bowl(pen, x0, 0, rx, CAP_HEIGHT, m.stem, m.bar, kappa=m.kappa)
    draw_slab(pen, sx - m.slab_ext * 0.45, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    draw_slab(pen, sx - m.slab_ext * 0.45, 0, m.slab_h, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    return w


def g_E(pen, m: MasterParams) -> float:
    w = _w(610, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 8
    mid = CAP_HEIGHT * 0.52
    # Main stem
    draw_rect(pen, x0, 0, x0 + m.stem, CAP_HEIGHT)
    # Top, middle, bottom arms
    draw_rect(pen, x0, CAP_HEIGHT - m.bar, rx, CAP_HEIGHT)
    draw_rect(pen, x0, mid - m.bar * 0.46, rx - 46, mid + m.bar * 0.46)
    draw_rect(pen, x0, 0, rx, m.bar)
    # Terminal brackets / vertical spurs
    draw_rect(pen, rx - m.slab_h, CAP_HEIGHT - m.bar * 2.15, rx, CAP_HEIGHT)
    draw_rect(pen, rx - m.slab_h, 0, rx, m.bar * 2.15)
    # Left slabs
    draw_slab(pen, sx - m.slab_ext * 0.45, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    draw_slab(pen, sx - m.slab_ext * 0.45, 0, m.slab_h, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    return w


def g_F(pen, m: MasterParams) -> float:
    w = _w(580, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 8
    mid = CAP_HEIGHT * 0.50
    draw_rect(pen, x0, 0, x0 + m.stem, CAP_HEIGHT)
    draw_rect(pen, x0, CAP_HEIGHT - m.bar, rx, CAP_HEIGHT)
    draw_rect(pen, x0, mid - m.bar * 0.46, rx - 58, mid + m.bar * 0.46)
    draw_rect(pen, rx - m.slab_h, CAP_HEIGHT - m.bar * 2.15, rx, CAP_HEIGHT)
    draw_slab(pen, sx - m.slab_ext * 0.45, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    _cap_slab_bot(pen, sx, m)
    return w


def g_G(pen, m: MasterParams) -> float:
    w = _w(690, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    draw_c_arc(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.stem,
        m.bar,
        open_right=True,
        gap_top=0.28,
        gap_bot=0.22,
        kappa=m.kappa,
    )
    # Vertical G-spur & horizontal crossbar shelf
    spur_top = CAP_HEIGHT * 0.46
    draw_rect(pen, rx - m.stem, CAP_HEIGHT * 0.06, rx, spur_top)
    draw_rect(pen, w * 0.50, spur_top - m.bar, rx + m.slab_ext * 0.35, spur_top)
    return w


def g_H(pen, m: MasterParams) -> float:
    w = _w(710, m)
    lx = m.lsb_base + m.slab_ext + m.stem * 0.5
    rx = w - lx
    mid = CAP_HEIGHT * 0.52
    draw_rect(pen, lx - m.stem * 0.5, 0, lx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.5, 0, rx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.48, rx, mid + m.bar * 0.48)
    _cap_slab_top(pen, lx, m)
    _cap_slab_bot(pen, lx, m)
    _cap_slab_top(pen, rx, m)
    _cap_slab_bot(pen, rx, m)
    return w


def g_I(pen, m: MasterParams) -> float:
    w = _w(380, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, CAP_HEIGHT)
    _cap_slab_top(pen, cx, m, half_w=m.stem * 0.5 + m.slab_ext * 1.25)
    _cap_slab_bot(pen, cx, m, half_w=m.stem * 0.5 + m.slab_ext * 1.25)
    return w


def g_J(pen, m: MasterParams) -> float:
    w = _w(510, m)
    rx = w - m.lsb_base - m.slab_ext - m.stem * 0.5
    x0 = m.lsb_base + 14
    x1 = rx + m.stem * 0.5
    draw_bottom_left_hook(
        pen,
        x0,
        -OVERSHOOT,
        x1,
        CAP_HEIGHT * 0.44,
        m.stem,
        m.bar,
        kappa=m.kappa,
    )
    draw_rect(pen, rx - m.stem * 0.5, CAP_HEIGHT * 0.34, rx + m.stem * 0.5, CAP_HEIGHT)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 1.15)
    return w


def g_K(pen, m: MasterParams) -> float:
    w = _w(680, m)
    lx = m.lsb_base + m.slab_ext + m.stem * 0.5
    rx = w - m.lsb_base - m.slab_ext - m.stem * 0.45
    draw_rect(pen, lx - m.stem * 0.5, 0, lx + m.stem * 0.5, CAP_HEIGHT)
    _cap_slab_top(pen, lx, m)
    _cap_slab_bot(pen, lx, m)
    # Upper arm & lower leg
    draw_diag_bar(pen, lx + m.stem * 0.35, CAP_HEIGHT * 0.35, rx, CAP_HEIGHT, m.stem * 0.94)
    draw_diag_bar(pen, lx + m.stem * 0.85, CAP_HEIGHT * 0.52, rx + 8, 0, m.stem * 0.98)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    _cap_slab_bot(pen, rx + 8, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    return w


def g_L(pen, m: MasterParams) -> float:
    w = _w(590, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 8
    draw_rect(pen, x0, 0, x0 + m.stem, CAP_HEIGHT)
    draw_rect(pen, x0, 0, rx, m.bar * 1.05)
    draw_rect(pen, rx - m.slab_h, 0, rx, m.bar * 2.25)
    _cap_slab_top(pen, sx, m)
    draw_slab(pen, sx - m.slab_ext * 0.45, 0, m.slab_h, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    return w


def g_M(pen, m: MasterParams) -> float:
    w = _w(840, m)
    lx = m.lsb_base + m.slab_ext + m.stem * 0.5
    rx = w - lx
    cx = w * 0.5
    draw_rect(pen, lx - m.stem * 0.5, 0, lx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.5, 0, rx + m.stem * 0.5, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.12, CAP_HEIGHT, cx - m.stem * 0.12, CAP_HEIGHT * 0.14, m.stem * 0.88)
    draw_diag_bar(pen, rx - m.stem * 0.12, CAP_HEIGHT, cx + m.stem * 0.12, CAP_HEIGHT * 0.14, m.stem * 0.88)
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    _cap_slab_bot(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    _cap_slab_bot(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    return w


def g_N(pen, m: MasterParams) -> float:
    w = _w(710, m)
    lx = m.lsb_base + m.slab_ext + m.stem * 0.5
    rx = w - lx
    draw_rect(pen, lx - m.stem * 0.5, 0, lx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.5, 0, rx + m.stem * 0.5, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.08, CAP_HEIGHT, rx - m.stem * 0.08, 0, m.stem * 0.94)
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_bot(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_bot(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    return w


def g_O(pen, m: MasterParams) -> float:
    w = _w(720, m)
    lsb = m.lsb_base + 8
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        w - lsb,
        CAP_HEIGHT + OVERSHOOT,
        m.stem,
        m.bar,
        kappa=m.kappa,
    )
    return w


def g_P(pen, m: MasterParams) -> float:
    w = _w(630, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 8
    bowl_bot = CAP_HEIGHT * 0.42
    draw_rect(pen, x0, 0, x0 + m.stem, CAP_HEIGHT)
    draw_d_bowl(pen, x0, bowl_bot, rx, CAP_HEIGHT, m.stem, m.bar * 0.96, kappa=m.kappa)
    draw_slab(pen, sx - m.slab_ext * 0.45, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    _cap_slab_bot(pen, sx, m)
    return w


def g_Q(pen, m: MasterParams) -> float:
    w = g_O(pen, m)
    # Outlaw carved tail cutting cleanly across bottom-right
    draw_diag_bar(
        pen,
        w * 0.52,
        CAP_HEIGHT * 0.24,
        w * 0.88,
        -95,
        m.stem * 0.85,
        horizontal_ends=True,
    )
    return w


def g_R(pen, m: MasterParams) -> float:
    w = _w(670, m)
    sx = m.lsb_base + m.slab_ext + m.stem * 0.5
    x0 = sx - m.stem * 0.5
    rx = w - m.lsb_base - 18
    bowl_bot = CAP_HEIGHT * 0.44
    draw_rect(pen, x0, 0, x0 + m.stem, CAP_HEIGHT)
    draw_d_bowl(pen, x0, bowl_bot, rx, CAP_HEIGHT, m.stem, m.bar * 0.96, kappa=m.kappa)
    # Right leg
    leg_x = w - m.lsb_base - m.slab_ext - m.stem * 0.4
    draw_diag_bar(pen, x0 + (rx - x0) * 0.54, bowl_bot + m.bar * 0.4, leg_x, 0, m.stem * 0.98)
    draw_slab(pen, sx - m.slab_ext * 0.45, CAP_HEIGHT - m.slab_h, CAP_HEIGHT, m.stem * 0.5 + m.slab_ext * 0.55, bevel=8)
    _cap_slab_bot(pen, sx, m)
    _cap_slab_bot(pen, leg_x, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    return w


def g_S(pen, m: MasterParams) -> float:
    w = _w(610, m)
    lsb = m.lsb_base + 12
    draw_s_curve(
        pen,
        lsb,
        -OVERSHOOT,
        w - lsb,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.94,
        m.bar * 0.96,
        kappa=m.kappa,
    )
    return w


def g_T(pen, m: MasterParams) -> float:
    w = _w(640, m)
    cx = w * 0.5
    lsb = m.lsb_base + 6
    rx = w - lsb
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 1.05, rx, CAP_HEIGHT)
    # Sturdy hanging slab brackets on T crossbar
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 2.15, lsb + m.slab_h, CAP_HEIGHT)
    draw_rect(pen, rx - m.slab_h, CAP_HEIGHT - m.bar * 2.15, rx, CAP_HEIGHT)
    _cap_slab_bot(pen, cx, m, half_w=m.stem * 0.5 + m.slab_ext * 1.25)
    return w


def g_U(pen, m: MasterParams) -> float:
    w = _w(700, m)
    lx = m.lsb_base + m.slab_ext + m.stem * 0.5
    rx = w - lx
    draw_u_arch(
        pen,
        lx - m.stem * 0.5,
        -OVERSHOOT,
        rx + m.stem * 0.5,
        CAP_HEIGHT,
        m.stem,
        m.bar,
        arch_top=False,
        kappa=m.kappa,
    )
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    return w


def g_V(pen, m: MasterParams) -> float:
    w = _w(680, m)
    cx = w * 0.5
    lx = m.lsb_base + m.slab_ext + m.stem * 0.45
    rx = w - lx
    draw_diag_bar(pen, lx, CAP_HEIGHT, cx - m.stem * 0.16, 0, m.stem * 0.96)
    draw_diag_bar(pen, rx, CAP_HEIGHT, cx + m.stem * 0.16, 0, m.stem * 0.92)
    draw_rect(pen, cx - m.stem * 0.58, 0, cx + m.stem * 0.58, m.bar * 0.85)
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    return w


def g_W(pen, m: MasterParams) -> float:
    w = _w(940, m)
    cx = w * 0.5
    lx = m.lsb_base + m.slab_ext + m.stem * 0.42
    rx = w - lx
    q1 = lx + (cx - lx) * 0.55
    q3 = rx - (rx - cx) * 0.55
    draw_diag_bar(pen, lx, CAP_HEIGHT, q1, 0, m.stem * 0.88)
    draw_diag_bar(pen, q1, 0, cx, CAP_HEIGHT * 0.82, m.stem * 0.80)
    draw_diag_bar(pen, cx, CAP_HEIGHT * 0.82, q3, 0, m.stem * 0.84)
    draw_diag_bar(pen, q3, 0, rx, CAP_HEIGHT, m.stem * 0.84)
    # Clean bottom vertex bridges for razor-sharp baseline alignment
    draw_rect(pen, q1 - m.stem * 0.44, 0, q1 + m.stem * 0.44, m.bar * 0.78)
    draw_rect(pen, q3 - m.stem * 0.44, 0, q3 + m.stem * 0.44, m.bar * 0.78)
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.48 + m.slab_ext * 0.8)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.48 + m.slab_ext * 0.8)
    return w


def g_X(pen, m: MasterParams) -> float:
    w = _w(680, m)
    lx = m.lsb_base + m.slab_ext + m.stem * 0.48
    rx = w - lx
    draw_diag_bar(pen, lx, CAP_HEIGHT, rx, 0, m.stem * 0.96)
    draw_diag_bar(pen, rx, CAP_HEIGHT, lx, 0, m.stem * 0.92)
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    _cap_slab_bot(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    _cap_slab_bot(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.85)
    return w


def g_Y(pen, m: MasterParams) -> float:
    w = _w(660, m)
    cx = w * 0.5
    lx = m.lsb_base + m.slab_ext + m.stem * 0.45
    rx = w - lx
    fork = CAP_HEIGHT * 0.42
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, fork + m.bar * 0.5)
    draw_diag_bar(pen, lx, CAP_HEIGHT, cx - m.stem * 0.14, fork, m.stem * 0.94)
    draw_diag_bar(pen, rx, CAP_HEIGHT, cx + m.stem * 0.14, fork, m.stem * 0.90)
    _cap_slab_top(pen, lx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_top(pen, rx, m, half_w=m.stem * 0.5 + m.slab_ext * 0.9)
    _cap_slab_bot(pen, cx, m, half_w=m.stem * 0.5 + m.slab_ext * 1.15)
    return w


def g_Z(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 10
    rx = w - lsb
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 1.05, rx, CAP_HEIGHT)
    draw_rect(pen, lsb, 0, rx, m.bar * 1.05)
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 2.05, lsb + m.slab_h, CAP_HEIGHT)
    draw_rect(pen, rx - m.slab_h, 0, rx, m.bar * 2.05)
    draw_diag_bar(
        pen,
        lsb + m.stem * 0.55,
        m.bar * 0.4,
        rx - m.stem * 0.55,
        CAP_HEIGHT - m.bar * 0.4,
        m.stem * 1.02,
    )
    return w


# =============================================================================
# Lowercase a–z
# =============================================================================


def g_a(pen, m: MasterParams) -> float:
    """Refined double-storey slab-serif `a` with crisp top crown and generous lower counter."""
    w = _w(575, m)
    lsb = m.lsb_base + 8
    rx = w - m.lsb_base - m.lc_slab_ext * 0.75
    stem_cx = rx - m.lc_stem * 0.5
    # Clean top arch curving smoothly from upper-left terminal across crown into right stem
    draw_top_left_arch(
        pen,
        lsb + 32,
        X_HEIGHT * 0.46,
        rx,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.96,
        m.lc_bar * 0.96,
        kappa=m.kappa,
    )
    # Right vertical stem
    draw_rect(pen, rx - m.lc_stem, 0, rx, X_HEIGHT * 0.68)
    # Lower bowl (flat on right joining stem cleanly, wide breathing counter)
    draw_d_bowl(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        X_HEIGHT * 0.58,
        m.lc_stem * 0.92,
        m.lc_bar * 0.90,
        kappa=m.kappa,
        flat_left=False,
    )
    # Sturdy right foot slab
    draw_slab(pen, stem_cx + m.lc_slab_ext * 0.35, 0, m.lc_slab_h, m.lc_stem * 0.5 + m.lc_slab_ext * 0.45, bevel=6)
    return w


def g_b(pen, m: MasterParams) -> float:
    w = _w(620, m)
    sx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    x0 = sx - m.lc_stem * 0.5
    rx = w - m.lsb_base - 8
    draw_rect(pen, x0, 0, x0 + m.lc_stem, ASCENDER)
    draw_ring(
        pen,
        x0 + m.lc_stem * 0.12,
        -OVERSHOOT,
        rx,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.92,
        m.lc_bar * 0.92,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, sx, ASCENDER, m, left_only=True)
    _lc_slab_bot(pen, sx - m.lc_slab_ext * 0.35, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.45)
    return w


def g_c(pen, m: MasterParams) -> float:
    w = _w(540, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    draw_c_arc(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.96,
        m.lc_bar * 0.96,
        open_right=True,
        gap_top=0.30,
        gap_bot=0.28,
        kappa=m.kappa,
    )
    return w


def g_d(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 8
    rx = w - m.lsb_base - m.lc_slab_ext
    sx = rx - m.lc_stem * 0.5
    draw_rect(pen, rx - m.lc_stem, 0, rx, ASCENDER)
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        rx - m.lc_stem * 0.12,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.92,
        m.lc_bar * 0.92,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, sx, ASCENDER, m, left_only=True)
    draw_slab(pen, sx + m.lc_slab_ext * 0.35, 0, m.lc_slab_h, m.lc_stem * 0.5 + m.lc_slab_ext * 0.45, bevel=6)
    return w


def g_e(pen, m: MasterParams) -> float:
    w = _w(565, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    draw_e_glyph(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.94,
        m.lc_bar * 0.92,
        kappa=m.kappa,
    )
    return w


def g_f(pen, m: MasterParams) -> float:
    w = _w(400, m)
    sx = w * 0.44
    x0 = sx - m.lc_stem * 0.5
    # Stem rising cleanly into open top arch hook (no dangling right stub)
    draw_rect(pen, x0, 0, x0 + m.lc_stem, ASCENDER - 140)
    draw_hook_arch(
        pen,
        x0,
        ASCENDER - 240,
        w - m.lsb_base + 16,
        ASCENDER + OVERSHOOT * 0.5,
        m.lc_stem * 0.94,
        m.lc_bar * 0.94,
        kappa=m.kappa,
    )
    # Crossbar at x-height
    draw_rect(pen, m.lsb_base, X_HEIGHT - m.lc_bar, w - m.lsb_base + 4, X_HEIGHT)
    _lc_slab_bot(pen, sx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 1.2)
    return w


def g_g(pen, m: MasterParams) -> float:
    w = _w(605, m)
    lsb = m.lsb_base + 8
    rx = w - m.lsb_base - m.lc_slab_ext * 0.7
    # Upper bowl
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        rx - m.lc_stem * 0.10,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.92,
        m.lc_bar * 0.92,
        kappa=m.kappa,
    )
    # Right descender stem + graceful open bottom-left hook (no left upward stub)
    draw_rect(pen, rx - m.lc_stem, -40, rx, X_HEIGHT)
    draw_bottom_left_hook(
        pen,
        lsb + 22,
        DESCENDER - OVERSHOOT,
        rx,
        70,
        m.lc_stem * 0.94,
        m.lc_bar * 0.94,
        kappa=m.kappa,
    )
    # Top-right ear slab
    draw_slab(pen, rx - m.lc_stem * 0.15, X_HEIGHT - m.lc_slab_h, X_HEIGHT, m.lc_stem * 0.5 + m.lc_slab_ext * 0.45, bevel=6)
    return w


def g_h(pen, m: MasterParams) -> float:
    w = _w(610, m)
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    rx = w - lx
    draw_rect(pen, lx - m.lc_stem * 0.5, 0, lx + m.lc_stem * 0.5, ASCENDER)
    draw_u_arch(
        pen,
        lx - m.lc_stem * 0.5,
        0,
        rx + m.lc_stem * 0.5,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem,
        m.lc_bar,
        arch_top=True,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, lx, ASCENDER, m, left_only=True)
    _lc_slab_bot(pen, lx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.9)
    _lc_slab_bot(pen, rx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.9)
    return w


def g_i(pen, m: MasterParams) -> float:
    w = _w(330, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.lc_stem * 0.5, 0, cx + m.lc_stem * 0.5, X_HEIGHT)
    _lc_slab_top(pen, cx, X_HEIGHT, m, left_only=True)
    _lc_slab_bot(pen, cx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 1.15)
    # Sturdy square-round tittle
    dot_r = m.lc_stem * 0.62
    dot_cy = X_HEIGHT + (ASCENDER - X_HEIGHT) * 0.56
    draw_oval(pen, cx - dot_r, dot_cy - dot_r, cx + dot_r, dot_cy + dot_r, kappa=0.62)
    return w


def g_j(pen, m: MasterParams) -> float:
    w = _w(340, m)
    cx = w * 0.58
    draw_rect(pen, cx - m.lc_stem * 0.5, -20, cx + m.lc_stem * 0.5, X_HEIGHT)
    draw_bottom_left_hook(
        pen,
        cx - m.lc_stem * 1.85,
        DESCENDER - OVERSHOOT,
        cx + m.lc_stem * 0.5,
        70,
        m.lc_stem * 0.94,
        m.lc_bar * 0.94,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, cx, X_HEIGHT, m, left_only=True)
    dot_r = m.lc_stem * 0.62
    dot_cy = X_HEIGHT + (ASCENDER - X_HEIGHT) * 0.56
    draw_oval(pen, cx - dot_r, dot_cy - dot_r, cx + dot_r, dot_cy + dot_r, kappa=0.62)
    return w


def g_k(pen, m: MasterParams) -> float:
    w = _w(580, m)
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    rx = w - m.lsb_base - m.lc_slab_ext - m.lc_stem * 0.4
    draw_rect(pen, lx - m.lc_stem * 0.5, 0, lx + m.lc_stem * 0.5, ASCENDER)
    _lc_slab_top(pen, lx, ASCENDER, m, left_only=True)
    _lc_slab_bot(pen, lx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.9)
    draw_diag_bar(pen, lx + m.lc_stem * 0.3, X_HEIGHT * 0.34, rx, X_HEIGHT, m.lc_stem * 0.92)
    draw_diag_bar(pen, lx + m.lc_stem * 0.72, X_HEIGHT * 0.55, rx + 8, 0, m.lc_stem * 0.96)
    _lc_slab_bot(pen, rx + 8, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    return w


def g_l(pen, m: MasterParams) -> float:
    w = _w(330, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.lc_stem * 0.5, 0, cx + m.lc_stem * 0.5, ASCENDER)
    _lc_slab_top(pen, cx, ASCENDER, m, left_only=True)
    _lc_slab_bot(pen, cx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 1.15)
    return w


def g_m(pen, m: MasterParams) -> float:
    w = _w(900, m)
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    rx = w - lx
    cx = w * 0.5
    draw_rect(pen, lx - m.lc_stem * 0.5, 0, lx + m.lc_stem * 0.5, X_HEIGHT)
    draw_u_arch(
        pen,
        lx - m.lc_stem * 0.5,
        0,
        cx + m.lc_stem * 0.5,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.96,
        m.lc_bar * 0.96,
        arch_top=True,
        kappa=m.kappa,
    )
    draw_u_arch(
        pen,
        cx - m.lc_stem * 0.5,
        0,
        rx + m.lc_stem * 0.5,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.96,
        m.lc_bar * 0.96,
        arch_top=True,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, lx, X_HEIGHT, m, left_only=True)
    _lc_slab_bot(pen, lx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    _lc_slab_bot(pen, cx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.75)
    _lc_slab_bot(pen, rx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    return w


def g_n(pen, m: MasterParams) -> float:
    w = _w(610, m)
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    rx = w - lx
    draw_rect(pen, lx - m.lc_stem * 0.5, 0, lx + m.lc_stem * 0.5, X_HEIGHT)
    draw_u_arch(
        pen,
        lx - m.lc_stem * 0.5,
        0,
        rx + m.lc_stem * 0.5,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem,
        m.lc_bar,
        arch_top=True,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, lx, X_HEIGHT, m, left_only=True)
    _lc_slab_bot(pen, lx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.9)
    _lc_slab_bot(pen, rx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.9)
    return w


def g_o(pen, m: MasterParams) -> float:
    w = _w(590, m)
    lsb = m.lsb_base + 8
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        w - lsb,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem,
        m.lc_bar,
        kappa=m.kappa,
    )
    return w


def g_p(pen, m: MasterParams) -> float:
    w = _w(620, m)
    sx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    x0 = sx - m.lc_stem * 0.5
    rx = w - m.lsb_base - 8
    draw_rect(pen, x0, DESCENDER, x0 + m.lc_stem, X_HEIGHT)
    draw_ring(
        pen,
        x0 + m.lc_stem * 0.12,
        -OVERSHOOT,
        rx,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.92,
        m.lc_bar * 0.92,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, sx, X_HEIGHT, m, left_only=True)
    draw_slab(pen, sx, DESCENDER, DESCENDER + m.lc_slab_h, m.lc_stem * 0.5 + m.lc_slab_ext, bevel=6)
    return w


def g_q(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lsb = m.lsb_base + 8
    rx = w - m.lsb_base - m.lc_slab_ext
    sx = rx - m.lc_stem * 0.5
    draw_rect(pen, rx - m.lc_stem, DESCENDER, rx, X_HEIGHT)
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        rx - m.lc_stem * 0.12,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.92,
        m.lc_bar * 0.92,
        kappa=m.kappa,
    )
    draw_slab(pen, sx + m.lc_slab_ext * 0.35, X_HEIGHT - m.lc_slab_h, X_HEIGHT, m.lc_stem * 0.5 + m.lc_slab_ext * 0.45, bevel=6)
    draw_slab(pen, sx, DESCENDER, DESCENDER + m.lc_slab_h, m.lc_stem * 0.5 + m.lc_slab_ext, bevel=6)
    return w


def g_r(pen, m: MasterParams) -> float:
    w = _w(430, m)
    sx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    x0 = sx - m.lc_stem * 0.5
    rx = w - m.lsb_base + 12
    draw_rect(pen, x0, 0, x0 + m.lc_stem, X_HEIGHT)
    # Crisp open shoulder hook (no dangling right leg)
    draw_hook_arch(
        pen,
        x0,
        X_HEIGHT * 0.42,
        rx,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.95,
        m.lc_bar * 0.98,
        kappa=m.kappa,
    )
    _lc_slab_top(pen, sx, X_HEIGHT, m, left_only=True)
    _lc_slab_bot(pen, sx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 1.15)
    return w


def g_s(pen, m: MasterParams) -> float:
    w = _w(500, m)
    lsb = m.lsb_base + 10
    draw_s_curve(
        pen,
        lsb,
        -OVERSHOOT,
        w - lsb,
        X_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.92,
        m.lc_bar * 0.94,
        kappa=m.kappa,
    )
    return w


def g_t(pen, m: MasterParams) -> float:
    w = _w(435, m)
    sx = w * 0.44
    x0 = sx - m.lc_stem * 0.5
    rx = w - m.lsb_base + 6
    top_y = CAP_HEIGHT * 0.90
    # Tall stem curving smoothly into bottom-right foot (tangent join at y=220)
    draw_rect(pen, x0, 200, x0 + m.lc_stem, top_y)
    draw_bottom_right_hook(
        pen,
        x0,
        -OVERSHOOT,
        rx,
        220,
        m.lc_stem,
        m.lc_bar * 0.96,
        kappa=m.kappa,
    )
    # Crossbar at x-height
    draw_rect(pen, m.lsb_base, X_HEIGHT - m.lc_bar, rx, X_HEIGHT)
    return w


def g_u(pen, m: MasterParams) -> float:
    w = _w(620, m)
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.5
    rx = w - lx
    draw_u_arch(
        pen,
        lx - m.lc_stem * 0.5,
        -OVERSHOOT,
        rx + m.lc_stem * 0.5,
        X_HEIGHT,
        m.lc_stem,
        m.lc_bar,
        arch_top=False,
        kappa=m.kappa,
    )
    # Right stem extends straight to baseline with flush foot slab (seamless at Black 900)
    draw_rect(pen, rx - m.lc_stem * 0.5, 0, rx + m.lc_stem * 0.5, X_HEIGHT)
    _lc_slab_top(pen, lx, X_HEIGHT, m, left_only=True)
    _lc_slab_top(pen, rx, X_HEIGHT, m, left_only=True)
    draw_slab(pen, rx + m.lc_slab_ext * 0.40, 0, m.lc_slab_h, m.lc_stem * 0.5 + m.lc_slab_ext * 0.42, bevel=6)
    return w


def g_v(pen, m: MasterParams) -> float:
    w = _w(580, m)
    cx = w * 0.5
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.42
    rx = w - lx
    draw_diag_bar(pen, lx, X_HEIGHT, cx - m.lc_stem * 0.14, 0, m.lc_stem * 0.94)
    draw_diag_bar(pen, rx, X_HEIGHT, cx + m.lc_stem * 0.14, 0, m.lc_stem * 0.90)
    draw_rect(pen, cx - m.lc_stem * 0.52, 0, cx + m.lc_stem * 0.52, m.lc_bar * 0.8)
    _lc_slab_top(pen, lx, X_HEIGHT, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.85)
    _lc_slab_top(pen, rx, X_HEIGHT, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.85)
    return w


def g_w(pen, m: MasterParams) -> float:
    w = _w(840, m)
    cx = w * 0.5
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.40
    rx = w - lx
    q1 = lx + (cx - lx) * 0.55
    q3 = rx - (rx - cx) * 0.55
    draw_diag_bar(pen, lx, X_HEIGHT, q1, 0, m.lc_stem * 0.86)
    draw_diag_bar(pen, q1, 0, cx, X_HEIGHT * 0.82, m.lc_stem * 0.78)
    draw_diag_bar(pen, cx, X_HEIGHT * 0.82, q3, 0, m.lc_stem * 0.82)
    draw_diag_bar(pen, q3, 0, rx, X_HEIGHT, m.lc_stem * 0.82)
    draw_rect(pen, q1 - m.lc_stem * 0.42, 0, q1 + m.lc_stem * 0.42, m.lc_bar * 0.75)
    draw_rect(pen, q3 - m.lc_stem * 0.42, 0, q3 + m.lc_stem * 0.42, m.lc_bar * 0.75)
    _lc_slab_top(pen, lx, X_HEIGHT, m, half_w=m.lc_stem * 0.48 + m.lc_slab_ext * 0.78)
    _lc_slab_top(pen, rx, X_HEIGHT, m, half_w=m.lc_stem * 0.48 + m.lc_slab_ext * 0.78)
    return w


def g_x(pen, m: MasterParams) -> float:
    w = _w(580, m)
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.45
    rx = w - lx
    draw_diag_bar(pen, lx, X_HEIGHT, rx, 0, m.lc_stem * 0.94)
    draw_diag_bar(pen, rx, X_HEIGHT, lx, 0, m.lc_stem * 0.90)
    _lc_slab_top(pen, lx, X_HEIGHT, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    _lc_slab_top(pen, rx, X_HEIGHT, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    _lc_slab_bot(pen, lx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    _lc_slab_bot(pen, rx, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.8)
    return w


def g_y(pen, m: MasterParams) -> float:
    w = _w(580, m)
    cx = w * 0.5
    lx = m.lsb_base + m.lc_slab_ext + m.lc_stem * 0.42
    rx = w - lx
    draw_diag_bar(pen, lx, X_HEIGHT, cx - m.lc_stem * 0.1, 0, m.lc_stem * 0.92)
    draw_diag_bar(pen, rx, X_HEIGHT, lx + 28, DESCENDER, m.lc_stem * 0.92)
    _lc_slab_top(pen, lx, X_HEIGHT, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.85)
    _lc_slab_top(pen, rx, X_HEIGHT, m, half_w=m.lc_stem * 0.5 + m.lc_slab_ext * 0.85)
    draw_slab(pen, lx + 28, DESCENDER, DESCENDER + m.lc_slab_h, m.lc_stem * 0.5 + m.lc_slab_ext * 0.65, bevel=6)
    return w


def g_z(pen, m: MasterParams) -> float:
    w = _w(530, m)
    lsb = m.lsb_base + 10
    rx = w - lsb
    draw_rect(pen, lsb, X_HEIGHT - m.lc_bar * 1.05, rx, X_HEIGHT)
    draw_rect(pen, lsb, 0, rx, m.lc_bar * 1.05)
    draw_rect(pen, lsb, X_HEIGHT - m.lc_bar * 1.9, lsb + m.lc_slab_h, X_HEIGHT)
    draw_rect(pen, rx - m.lc_slab_h, 0, rx, m.lc_bar * 1.9)
    draw_diag_bar(pen, lsb + m.lc_stem * 0.5, m.lc_bar * 0.4, rx - m.lc_stem * 0.5, X_HEIGHT - m.lc_bar * 0.4, m.lc_stem * 0.96)
    return w


# =============================================================================
# Punctuation & Brand Symbols
# =============================================================================


def g_period(pen, m: MasterParams) -> float:
    w = _w(270, m)
    cx = w * 0.5
    r = m.lc_stem * 0.68
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.62)
    return w


def g_periodcentered(pen, m: MasterParams) -> float:
    w = _w(290, m)
    cx = w * 0.5
    cy = X_HEIGHT * 0.52
    r = m.lc_stem * 0.62
    draw_oval(pen, cx - r, cy - r, cx + r, cy + r, kappa=0.62)
    return w


def g_comma(pen, m: MasterParams) -> float:
    w = _w(270, m)
    cx = w * 0.52
    r = m.lc_stem * 0.65
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.62)
    draw_diag_bar(pen, cx + r * 0.32, r * 0.8, cx - r * 0.65, -135, r * 0.72)
    return w


def g_colon(pen, m: MasterParams) -> float:
    w = _w(280, m)
    cx = w * 0.5
    r = m.lc_stem * 0.64
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.62)
    draw_oval(pen, cx - r, X_HEIGHT - r * 2, cx + r, X_HEIGHT, kappa=0.62)
    return w


def g_semicolon(pen, m: MasterParams) -> float:
    w = _w(280, m)
    cx = w * 0.52
    r = m.lc_stem * 0.64
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.62)
    draw_diag_bar(pen, cx + r * 0.3, r * 0.8, cx - r * 0.65, -135, r * 0.7)
    draw_oval(pen, cx - r, X_HEIGHT - r * 2, cx + r, X_HEIGHT, kappa=0.62)
    return w


def g_exclam(pen, m: MasterParams) -> float:
    w = _w(300, m)
    cx = w * 0.5
    r = m.lc_stem * 0.66
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.62)
    # Tapered carved exclamation stem
    hw_bot = m.stem * 0.36
    hw_top = m.stem * 0.58
    draw_poly(
        pen,
        [
            (cx - hw_bot, r * 2.55),
            (cx + hw_bot, r * 2.55),
            (cx + hw_top, CAP_HEIGHT),
            (cx - hw_top, CAP_HEIGHT),
        ],
    )
    return w


def g_question(pen, m: MasterParams) -> float:
    w = _w(520, m)
    cx = w * 0.5
    lsb = m.lsb_base + 14
    rx = w - lsb
    r = m.lc_stem * 0.64
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.62)
    draw_c_arc(
        pen,
        lsb,
        CAP_HEIGHT * 0.42,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.90,
        m.bar * 0.92,
        open_right=False,
        gap_top=0.26,
        gap_bot=0.24,
        kappa=m.kappa,
    )
    draw_rect(pen, cx - m.lc_stem * 0.48, r * 2.55, cx + m.lc_stem * 0.48, CAP_HEIGHT * 0.52)
    return w


def g_hyphen(pen, m: MasterParams) -> float:
    w = _w(360, m)
    lsb = m.lsb_base + 6
    cy = X_HEIGHT * 0.50
    draw_rect(pen, lsb, cy - m.bar * 0.5, w - lsb, cy + m.bar * 0.5)
    return w


def g_endash(pen, m: MasterParams) -> float:
    w = _w(540, m)
    lsb = m.lsb_base
    cy = X_HEIGHT * 0.50
    draw_rect(pen, lsb, cy - m.bar * 0.48, w - lsb, cy + m.bar * 0.48)
    return w


def g_emdash(pen, m: MasterParams) -> float:
    w = _w(820, m)
    lsb = m.lsb_base
    cy = X_HEIGHT * 0.50
    draw_rect(pen, lsb, cy - m.bar * 0.48, w - lsb, cy + m.bar * 0.48)
    return w


def g_underscore(pen, m: MasterParams) -> float:
    w = _w(560, m)
    draw_rect(pen, 20, -145, w - 20, -145 + m.bar * 0.95)
    return w


def g_slash(pen, m: MasterParams) -> float:
    w = _w(440, m)
    draw_diag_bar(pen, 65, -90, w - 65, ASCENDER - 20, m.lc_stem * 0.92, horizontal_ends=True)
    return w


def g_backslash(pen, m: MasterParams) -> float:
    w = _w(440, m)
    draw_diag_bar(pen, 65, ASCENDER - 20, w - 65, -90, m.lc_stem * 0.92, horizontal_ends=True)
    return w


def g_parenleft(pen, m: MasterParams) -> float:
    w = _w(340, m)
    draw_paren(pen, 68, w - 105, -110, ASCENDER - 20, m.lc_stem * 0.88)
    return w


def g_parenright(pen, m: MasterParams) -> float:
    w = _w(340, m)
    draw_paren(pen, w - 68, 105, -110, ASCENDER - 20, m.lc_stem * 0.88)
    return w


def g_bracketleft(pen, m: MasterParams) -> float:
    w = _w(350, m)
    x0 = 68.0
    x1 = w - 42.0
    draw_rect(pen, x0, -110, x0 + m.lc_stem * 0.92, ASCENDER - 20)
    draw_rect(pen, x0, ASCENDER - 20 - m.lc_bar * 0.95, x1, ASCENDER - 20)
    draw_rect(pen, x0, -110, x1, -110 + m.lc_bar * 0.95)
    return w


def g_bracketright(pen, m: MasterParams) -> float:
    w = _w(350, m)
    x0 = 42.0
    x1 = w - 68.0
    draw_rect(pen, x1 - m.lc_stem * 0.92, -110, x1, ASCENDER - 20)
    draw_rect(pen, x0, ASCENDER - 20 - m.lc_bar * 0.95, x1, ASCENDER - 20)
    draw_rect(pen, x0, -110, x1, -110 + m.lc_bar * 0.95)
    return w


def g_quotesingle(pen, m: MasterParams) -> float:
    w = _w(240, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.lc_stem * 0.45, CAP_HEIGHT - 235, cx + m.lc_stem * 0.45, CAP_HEIGHT)
    return w


def g_quotedbl(pen, m: MasterParams) -> float:
    w = _w(400, m)
    gap = m.lc_stem * 0.72 + 28
    cx = w * 0.5
    hw = m.lc_stem * 0.42
    draw_rect(pen, cx - gap - hw, CAP_HEIGHT - 235, cx - gap + hw, CAP_HEIGHT)
    draw_rect(pen, cx + gap - hw, CAP_HEIGHT - 235, cx + gap + hw, CAP_HEIGHT)
    return w


def g_asciitilde(pen, m: MasterParams) -> float:
    w = _w(560, m)
    cy = X_HEIGHT * 0.56
    t = m.lc_bar * 0.88
    draw_diag_bar(pen, 58, cy - 35, w * 0.34, cy + 48, t, horizontal_ends=False)
    draw_diag_bar(pen, w * 0.34, cy + 48, w * 0.66, cy - 48, t, horizontal_ends=False)
    draw_diag_bar(pen, w * 0.66, cy - 48, w - 58, cy + 35, t, horizontal_ends=False)
    return w


def g_plus(pen, m: MasterParams) -> float:
    w = _w(560, m)
    cx = w * 0.5
    cy = CAP_HEIGHT * 0.44
    span = 205.0
    draw_rect(pen, cx - span, cy - m.bar * 0.48, cx + span, cy + m.bar * 0.48)
    draw_rect(pen, cx - m.bar * 0.48, cy - span, cx + m.bar * 0.48, cy + span)
    return w


def g_equal(pen, m: MasterParams) -> float:
    w = _w(560, m)
    cx = w * 0.5
    cy = CAP_HEIGHT * 0.44
    span = 205.0
    off = 96.0
    draw_rect(pen, cx - span, cy + off - m.bar * 0.46, cx + span, cy + off + m.bar * 0.46)
    draw_rect(pen, cx - span, cy - off - m.bar * 0.46, cx + span, cy - off + m.bar * 0.46)
    return w


def g_numbersign(pen, m: MasterParams) -> float:
    w = _w(640, m)
    draw_diag_bar(pen, 155, 0, 235, CAP_HEIGHT, m.lc_stem * 0.86)
    draw_diag_bar(pen, 405, 0, 485, CAP_HEIGHT, m.lc_stem * 0.86)
    draw_rect(pen, 55, CAP_HEIGHT * 0.63, w - 55, CAP_HEIGHT * 0.63 + m.lc_bar * 0.9)
    draw_rect(pen, 40, CAP_HEIGHT * 0.27, w - 70, CAP_HEIGHT * 0.27 + m.lc_bar * 0.9)
    return w


def g_ampersand(pen, m: MasterParams) -> float:
    w = _w(720, m)
    lsb = m.lsb_base + 8
    rx = w - lsb - 52
    # Upper counter ring (slightly lighter stroke so Black 900 counter stays open)
    draw_ring(
        pen,
        lsb + 64,
        CAP_HEIGHT * 0.49,
        rx - 34,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.80,
        m.bar * 0.84,
        kappa=m.kappa,
    )
    # Lower bowl
    draw_ring(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT * 0.55,
        m.stem * 0.88,
        m.bar * 0.90,
        kappa=m.kappa,
    )
    # Diagonal crossing tail
    draw_diag_bar(pen, lsb + 135, CAP_HEIGHT * 0.54, w - m.lsb_base - 14, 0, m.stem * 0.86)
    return w


def g_at(pen, m: MasterParams) -> float:
    w = _w(760, m)
    lsb = m.lsb_base + 8
    rx = w - lsb
    draw_c_arc(
        pen,
        lsb,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.lc_stem * 0.86,
        m.lc_bar * 0.86,
        open_right=True,
        gap_top=0.14,
        gap_bot=0.22,
        kappa=m.kappa,
    )
    draw_ring(
        pen,
        lsb + 160,
        150,
        rx - 145,
        CAP_HEIGHT - 150,
        m.lc_stem * 0.82,
        m.lc_bar * 0.82,
        kappa=m.kappa,
    )
    draw_rect(pen, rx - 145 - m.lc_stem * 0.82, 150, rx - 145, CAP_HEIGHT - 150)
    return w


def g_asterisk(pen, m: MasterParams) -> float:
    w = _w(440, m)
    cx = w * 0.5
    cy = CAP_HEIGHT - 165.0
    r = 140.0
    t = m.lc_bar * 0.72
    draw_diag_bar(pen, cx, cy - r, cx, cy + r, t, horizontal_ends=False)
    draw_diag_bar(pen, cx - r * 0.87, cy - r * 0.5, cx + r * 0.87, cy + r * 0.5, t, horizontal_ends=False)
    draw_diag_bar(pen, cx - r * 0.87, cy + r * 0.5, cx + r * 0.87, cy - r * 0.5, t, horizontal_ends=False)
    return w


# =============================================================================
# Glyph Registry & Kerning Table
# =============================================================================

GLYPH_SPECS: tuple[GlyphSpec, ...] = (
    GlyphSpec(".notdef", None, g_notdef),
    GlyphSpec("space", 0x0020, g_space),
    # Numerals
    GlyphSpec("zero", 0x0030, g_zero),
    GlyphSpec("zero.plain", None, g_zero_plain),
    GlyphSpec("one", 0x0031, g_one),
    GlyphSpec("two", 0x0032, g_two),
    GlyphSpec("three", 0x0033, g_three),
    GlyphSpec("four", 0x0034, g_four),
    GlyphSpec("five", 0x0035, g_five),
    GlyphSpec("six", 0x0036, g_six),
    GlyphSpec("seven", 0x0037, g_seven),
    GlyphSpec("eight", 0x0038, g_eight),
    GlyphSpec("nine", 0x0039, g_nine),
    # Uppercase
    GlyphSpec("A", 0x0041, g_A),
    GlyphSpec("B", 0x0042, g_B),
    GlyphSpec("C", 0x0043, g_C),
    GlyphSpec("D", 0x0044, g_D),
    GlyphSpec("E", 0x0045, g_E),
    GlyphSpec("F", 0x0046, g_F),
    GlyphSpec("G", 0x0047, g_G),
    GlyphSpec("H", 0x0048, g_H),
    GlyphSpec("I", 0x0049, g_I),
    GlyphSpec("J", 0x004A, g_J),
    GlyphSpec("K", 0x004B, g_K),
    GlyphSpec("L", 0x004C, g_L),
    GlyphSpec("M", 0x004D, g_M),
    GlyphSpec("N", 0x004E, g_N),
    GlyphSpec("O", 0x004F, g_O),
    GlyphSpec("P", 0x0050, g_P),
    GlyphSpec("Q", 0x0051, g_Q),
    GlyphSpec("R", 0x0052, g_R),
    GlyphSpec("S", 0x0053, g_S),
    GlyphSpec("T", 0x0054, g_T),
    GlyphSpec("U", 0x0055, g_U),
    GlyphSpec("V", 0x0056, g_V),
    GlyphSpec("W", 0x0057, g_W),
    GlyphSpec("X", 0x0058, g_X),
    GlyphSpec("Y", 0x0059, g_Y),
    GlyphSpec("Z", 0x005A, g_Z),
    # Lowercase
    GlyphSpec("a", 0x0061, g_a),
    GlyphSpec("b", 0x0062, g_b),
    GlyphSpec("c", 0x0063, g_c),
    GlyphSpec("d", 0x0064, g_d),
    GlyphSpec("e", 0x0065, g_e),
    GlyphSpec("f", 0x0066, g_f),
    GlyphSpec("g", 0x0067, g_g),
    GlyphSpec("h", 0x0068, g_h),
    GlyphSpec("i", 0x0069, g_i),
    GlyphSpec("j", 0x006A, g_j),
    GlyphSpec("k", 0x006B, g_k),
    GlyphSpec("l", 0x006C, g_l),
    GlyphSpec("m", 0x006D, g_m),
    GlyphSpec("n", 0x006E, g_n),
    GlyphSpec("o", 0x006F, g_o),
    GlyphSpec("p", 0x0070, g_p),
    GlyphSpec("q", 0x0071, g_q),
    GlyphSpec("r", 0x0072, g_r),
    GlyphSpec("s", 0x0073, g_s),
    GlyphSpec("t", 0x0074, g_t),
    GlyphSpec("u", 0x0075, g_u),
    GlyphSpec("v", 0x0076, g_v),
    GlyphSpec("w", 0x0077, g_w),
    GlyphSpec("x", 0x0078, g_x),
    GlyphSpec("y", 0x0079, g_y),
    GlyphSpec("z", 0x007A, g_z),
    # Punctuation & symbols
    GlyphSpec("period", 0x002E, g_period),
    GlyphSpec("periodcentered", 0x00B7, g_periodcentered),
    GlyphSpec("comma", 0x002C, g_comma),
    GlyphSpec("colon", 0x003A, g_colon),
    GlyphSpec("semicolon", 0x003B, g_semicolon),
    GlyphSpec("exclam", 0x0021, g_exclam),
    GlyphSpec("question", 0x003F, g_question),
    GlyphSpec("hyphen", 0x002D, g_hyphen),
    GlyphSpec("endash", 0x2013, g_endash),
    GlyphSpec("emdash", 0x2014, g_emdash),
    GlyphSpec("underscore", 0x005F, g_underscore),
    GlyphSpec("slash", 0x002F, g_slash),
    GlyphSpec("backslash", 0x005C, g_backslash),
    GlyphSpec("parenleft", 0x0028, g_parenleft),
    GlyphSpec("parenright", 0x0029, g_parenright),
    GlyphSpec("bracketleft", 0x005B, g_bracketleft),
    GlyphSpec("bracketright", 0x005D, g_bracketright),
    GlyphSpec("quotesingle", 0x0027, g_quotesingle),
    GlyphSpec("quotedbl", 0x0022, g_quotedbl),
    GlyphSpec("asciitilde", 0x007E, g_asciitilde),
    GlyphSpec("plus", 0x002B, g_plus),
    GlyphSpec("equal", 0x003D, g_equal),
    GlyphSpec("numbersign", 0x0023, g_numbersign),
    GlyphSpec("ampersand", 0x0026, g_ampersand),
    GlyphSpec("at", 0x0040, g_at),
    GlyphSpec("asterisk", 0x002A, g_asterisk),
)

# Starter kerning pairs (scaled gently by weight)
BASE_KERNING: dict[tuple[str, str], int] = {
    # Signature brand combinations: 0utlaw.xyz / Outlaw Holler
    ("zero", "u"): -18,
    ("O", "u"): -14,
    ("w", "period"): -45,
    ("period", "x"): -20,
    ("t", "l"): -10,
    ("l", "a"): -12,
    ("a", "w"): -14,
    # Diagonal uppercase pairs
    ("A", "V"): -58,
    ("A", "W"): -46,
    ("A", "Y"): -64,
    ("A", "T"): -52,
    ("A", "v"): -30,
    ("A", "w"): -26,
    ("A", "y"): -30,
    ("V", "A"): -58,
    ("W", "A"): -46,
    ("Y", "A"): -64,
    ("T", "A"): -52,
    ("L", "T"): -54,
    ("L", "V"): -56,
    ("L", "W"): -42,
    ("L", "Y"): -62,
    # Uppercase + lowercase tuck-ins
    ("T", "a"): -44,
    ("T", "e"): -44,
    ("T", "o"): -46,
    ("T", "r"): -36,
    ("T", "u"): -34,
    ("T", "y"): -32,
    ("V", "a"): -46,
    ("V", "e"): -44,
    ("V", "o"): -48,
    ("W", "a"): -36,
    ("W", "e"): -34,
    ("W", "o"): -38,
    ("Y", "a"): -52,
    ("Y", "e"): -50,
    ("Y", "o"): -52,
    ("F", "a"): -36,
    ("F", "e"): -34,
    ("F", "o"): -38,
    ("P", "a"): -32,
    ("P", "e"): -26,
    ("P", "o"): -26,
    ("P", "period"): -68,
    ("F", "period"): -64,
    ("T", "period"): -54,
    ("V", "period"): -62,
    ("W", "period"): -48,
    ("Y", "period"): -68,
    # Lowercase rhythm
    ("r", "a"): -18,
    ("r", "e"): -16,
    ("r", "o"): -18,
    ("r", "period"): -48,
    ("v", "a"): -20,
    ("v", "e"): -18,
    ("v", "o"): -18,
    ("v", "period"): -46,
    ("w", "a"): -16,
    ("w", "e"): -14,
    ("w", "o"): -16,
    ("y", "a"): -18,
    ("y", "e"): -16,
    ("y", "o"): -18,
    ("y", "period"): -46,
    ("f", "a"): -16,
    ("f", "o"): -14,
    ("f", "period"): -36,
    ("o", "v"): -14,
    ("o", "w"): -14,
    ("o", "y"): -14,
    ("o", "x"): -14,
    ("x", "o"): -14,
    ("K", "o"): -26,
    ("K", "e"): -24,
    ("K", "a"): -20,
    ("R", "o"): -14,
    ("R", "e"): -14,
    ("Q", "u"): -10,
    ("seven", "period"): -54,
    ("zero", "period"): -18,
}
