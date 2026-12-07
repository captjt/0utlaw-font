"""Full printable ASCII + coding ligature glyph builders for Outlaw Mono (600u cell)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from metrics import (
    ADVANCE,
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    OVERSHOOT,
    X_HEIGHT,
    MonoMaster,
)
from primitives import (
    _round_pt,
    draw_bottom_left_hook,
    draw_bottom_right_hook,
    draw_brace,
    draw_c_arc,
    draw_chevron,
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
    draw_tilde,
    draw_top_left_arch,
    draw_u_arch,
)

GlyphFn = Callable[[object, MonoMaster], None]


@dataclass(frozen=True)
class MonoGlyphSpec:
    name: str
    unicode: int | None
    builder: GlyphFn


W = float(ADVANCE)
CX = W * 0.5


def _bounds(m: MonoMaster, extra: float = 0.0) -> tuple[float, float]:
    lx = m.pad + extra
    rx = W - m.pad - extra
    return lx, rx


# =============================================================================
# Control, Space & Ligature Spacer
# =============================================================================


def g_notdef(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m)
    t = 48.0
    draw_rect(pen, lx, 0, rx, CAP_HEIGHT)
    draw_rect(pen, lx + t, t, rx - t, CAP_HEIGHT - t, cw=True)


def g_empty(pen, m: MonoMaster) -> None:
    return


# =============================================================================
# Numerals 0–9 (Signature Slashed 0 + Plain + Dotted Alternates)
# =============================================================================


def g_zero_plain(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 4)
    draw_ring(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.stem * 0.96, m.bar, kappa=m.kappa)


def g_zero(pen, m: MonoMaster) -> None:
    """Signature Outlaw slashed zero in a crisp 600u coding cell."""
    g_zero_plain(pen, m)
    lx, rx = _bounds(m, 4)
    draw_diag_bar(
        pen,
        lx + m.stem * 0.72,
        m.bar * 0.85,
        rx - m.stem * 0.72,
        CAP_HEIGHT - m.bar * 0.85,
        m.slash_w,
        horizontal_ends=False,
    )


def g_zero_dot(pen, m: MonoMaster) -> None:
    """Alternate dotted zero (`ss02`) with a crisp vertical pill dot."""
    g_zero_plain(pen, m)
    rx_d = m.stem * 0.44
    ry_d = m.stem * 0.62
    cy = CAP_HEIGHT * 0.5
    draw_oval(pen, CX - rx_d, cy - ry_d, CX + rx_d, cy + ry_d, kappa=0.62)


def g_one(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    sx = CX + 14
    draw_rect(pen, sx - m.stem * 0.5, 0, sx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lx + 8, 0, rx - 4, m.serif_h)
    # Angled nose flag for instant disambiguation from I and l
    draw_diag_bar(
        pen,
        lx + 18,
        CAP_HEIGHT - 135,
        sx - m.stem * 0.15,
        CAP_HEIGHT,
        m.bar * 0.96,
        horizontal_ends=True,
    )


def g_two(pen, m: MonoMaster) -> None:
    """Curved-entry coding `2` flowing cleanly into diagonal neck and crisp base."""
    lx, rx = _bounds(m, 6)
    cx = (lx + rx) * 0.5
    arch_bot = CAP_HEIGHT * 0.50
    y_top = CAP_HEIGHT + OVERSHOOT
    y_entry = y_top - 150.0
    sx = m.stem * 0.94
    sy = m.bar * 0.94
    ix1 = rx - sx
    iy_top = y_top - sy
    # Single-contour curved top arch from upper-left entry over crown to right belly (CCW)
    pen.moveTo(_round_pt(rx, arch_bot))
    pen.curveTo(
        _round_pt(rx, y_top - (y_top - arch_bot) * 0.14),
        _round_pt(cx + (rx - cx) * 0.62, y_top),
        _round_pt(cx, y_top),
    )
    pen.curveTo(
        _round_pt(cx - (cx - lx) * 0.68, y_top),
        _round_pt(lx + 10, y_top - 32),
        _round_pt(lx + 10, y_entry),
    )
    pen.lineTo(_round_pt(lx + 10 + sx * 0.94, y_entry - 6))
    pen.curveTo(
        _round_pt(lx + 10 + sx * 0.94, iy_top - 16),
        _round_pt(cx - (cx - lx) * 0.44, iy_top),
        _round_pt(cx, iy_top),
    )
    pen.curveTo(
        _round_pt(cx + (ix1 - cx) * 0.58, iy_top),
        _round_pt(ix1, iy_top - (iy_top - arch_bot) * 0.22),
        _round_pt(ix1, arch_bot),
    )
    pen.closePath()
    draw_diag_bar(
        pen,
        lx + m.stem * 0.56,
        m.bar * 0.45,
        rx - m.stem * 0.47,
        arch_bot + m.bar * 0.38,
        m.stem * 0.94,
        horizontal_ends=True,
    )
    draw_rect(pen, lx, 0, rx, m.bar * 1.02)


def g_three(pen, m: MonoMaster) -> None:
    """Balanced curved double-bowl `3` with open left terminals."""
    lx, rx = _bounds(m, 6)
    mid = CAP_HEIGHT * 0.53
    draw_c_arc(
        pen,
        lx + 14,
        mid - m.bar * 0.44,
        rx - 10,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.90,
        m.bar * 0.94,
        open_right=False,
        gap_top=0.30,
        gap_bot=0.22,
        kappa=m.kappa,
    )
    draw_c_arc(
        pen,
        lx,
        -OVERSHOOT,
        rx,
        mid + m.bar * 0.44,
        m.stem * 0.94,
        m.bar * 0.96,
        open_right=False,
        gap_top=0.22,
        gap_bot=0.30,
        kappa=m.kappa,
    )
    draw_rect(pen, CX - 40, mid - m.bar * 0.42, rx - m.stem * 0.65, mid + m.bar * 0.42)


def g_four(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 2)
    sx = rx - m.stem * 0.5 - 56
    bar_y = CAP_HEIGHT * 0.27
    draw_rect(pen, sx - m.stem * 0.5, 0, sx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lx, bar_y, rx, bar_y + m.bar)
    draw_diag_bar(
        pen,
        lx + m.stem * 0.44,
        bar_y + m.bar * 0.5,
        sx - m.stem * 0.05,
        CAP_HEIGHT,
        m.stem * 0.88,
        horizontal_ends=True,
    )


def g_five(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    mid = CAP_HEIGHT * 0.57
    draw_rect(pen, lx + 12, CAP_HEIGHT - m.bar * 1.02, rx - 12, CAP_HEIGHT)
    draw_rect(pen, lx + 12, mid - m.bar * 0.30, lx + 12 + m.stem * 0.90, CAP_HEIGHT)
    draw_c_arc(
        pen,
        lx,
        -OVERSHOOT,
        rx,
        mid + m.bar * 0.42,
        m.stem * 0.94,
        m.bar * 0.96,
        open_right=False,
        gap_top=0.38,
        gap_bot=0.28,
        kappa=m.kappa,
    )


def g_six(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 6)
    bowl_top = CAP_HEIGHT * 0.60
    draw_ring(pen, lx, -OVERSHOOT, rx, bowl_top, m.stem * 0.94, m.bar * 0.94, kappa=m.kappa)
    draw_hook_arch(
        pen,
        lx,
        bowl_top * 0.42,
        rx - 18,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.94,
        m.bar * 0.96,
        kappa=m.kappa,
    )


def g_seven(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar * 1.04, rx, CAP_HEIGHT)
    draw_diag_bar(
        pen,
        lx + (rx - lx) * 0.28,
        0,
        rx - m.stem * 0.50,
        CAP_HEIGHT - m.bar * 0.35,
        m.stem * 0.96,
        horizontal_ends=True,
    )


def g_eight(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 6)
    mid = CAP_HEIGHT * 0.52
    draw_ring(
        pen,
        lx + 18,
        mid - m.bar * 0.44,
        rx - 18,
        CAP_HEIGHT + OVERSHOOT,
        m.stem * 0.90,
        m.bar * 0.92,
        kappa=m.kappa,
    )
    draw_ring(
        pen,
        lx,
        -OVERSHOOT,
        rx,
        mid + m.bar * 0.44,
        m.stem * 0.95,
        m.bar * 0.96,
        kappa=m.kappa,
    )


def g_nine(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 6)
    bowl_bot = CAP_HEIGHT * 0.40
    draw_ring(pen, lx, bowl_bot, rx, CAP_HEIGHT + OVERSHOOT, m.stem * 0.94, m.bar * 0.94, kappa=m.kappa)
    draw_bottom_left_hook(
        pen,
        lx + 18,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT * 0.64,
        m.stem * 0.94,
        m.bar * 0.96,
        kappa=m.kappa,
    )


# =============================================================================
# Uppercase A–Z
# =============================================================================


def g_A(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 0)
    x0 = lx + m.stem * 0.5
    x1 = rx - m.stem * 0.5
    draw_diag_bar(pen, x0, 0, CX - m.stem * 0.14, CAP_HEIGHT, m.stem * 0.94)
    draw_diag_bar(pen, x1, 0, CX + m.stem * 0.14, CAP_HEIGHT, m.stem * 0.94)
    draw_rect(pen, CX - m.stem * 0.54, CAP_HEIGHT - m.bar * 0.9, CX + m.stem * 0.54, CAP_HEIGHT)
    bar_y = CAP_HEIGHT * 0.27
    t = bar_y / CAP_HEIGHT
    draw_rect(pen, x0 + (CX - x0) * t, bar_y, x1 - (x1 - CX) * t, bar_y + m.bar * 0.92)


def g_B(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    mid = CAP_HEIGHT * 0.52
    draw_d_bowl(pen, lx, mid - m.bar * 0.44, rx - 18, CAP_HEIGHT, m.stem, m.bar * 0.94, kappa=m.kappa)
    draw_d_bowl(pen, lx, 0, rx, mid + m.bar * 0.44, m.stem, m.bar, kappa=m.kappa)


def g_C(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 6)
    draw_c_arc(
        pen,
        lx,
        -OVERSHOOT,
        rx,
        CAP_HEIGHT + OVERSHOOT,
        m.stem,
        m.bar,
        open_right=True,
        gap_top=0.27,
        gap_bot=0.27,
        kappa=m.kappa,
    )


def g_D(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 6)
    draw_d_bowl(pen, lx, 0, rx, CAP_HEIGHT, m.stem, m.bar, kappa=m.kappa)


def g_E(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    mid = CAP_HEIGHT * 0.52
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar, rx, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.46, rx - 34, mid + m.bar * 0.46)
    draw_rect(pen, lx, 0, rx, m.bar)


def g_F(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 16)
    mid = CAP_HEIGHT * 0.50
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar, rx, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.46, rx - 42, mid + m.bar * 0.46)


def g_G(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 4)
    draw_c_arc(
        pen,
        lx,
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
    spur_top = CAP_HEIGHT * 0.46
    draw_rect(pen, rx - m.stem, CAP_HEIGHT * 0.06, rx, spur_top)
    draw_rect(pen, CX - 10, spur_top - m.bar, rx, spur_top)


def g_H(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 10)
    mid = CAP_HEIGHT * 0.52
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem, 0, rx, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.48, rx, mid + m.bar * 0.48)


def g_I(pen, m: MonoMaster) -> None:
    """Capital I with crisp horizontal coding serifs for clear 1/I/l distinction."""
    lx, rx = _bounds(m, 34)
    draw_rect(pen, CX - m.stem * 0.5, 0, CX + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lx, CAP_HEIGHT - m.serif_h, rx, CAP_HEIGHT)
    draw_rect(pen, lx, 0, rx, m.serif_h)


def g_J(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    draw_bottom_left_hook(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT * 0.42, m.stem, m.bar, kappa=m.kappa)
    draw_rect(pen, rx - m.stem, CAP_HEIGHT * 0.34, rx, CAP_HEIGHT)
    draw_rect(pen, lx + 42, CAP_HEIGHT - m.serif_h, rx, CAP_HEIGHT)


def g_K(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.65, CAP_HEIGHT * 0.35, rx - m.stem * 0.42, CAP_HEIGHT, m.stem * 0.92)
    draw_diag_bar(pen, lx + m.stem * 1.15, CAP_HEIGHT * 0.52, rx - m.stem * 0.38, 0, m.stem * 0.96)


def g_L(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 16)
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, lx, 0, rx, m.bar * 1.02)


def g_M(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -8)
    draw_rect(pen, lx, 0, lx + m.stem * 0.92, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.92, 0, rx, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.55, CAP_HEIGHT, CX - m.stem * 0.12, CAP_HEIGHT * 0.16, m.stem * 0.84)
    draw_diag_bar(pen, rx - m.stem * 0.55, CAP_HEIGHT, CX + m.stem * 0.12, CAP_HEIGHT * 0.16, m.stem * 0.84)


def g_N(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, lx, 0, lx + m.stem * 0.94, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.94, 0, rx, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.52, CAP_HEIGHT, rx - m.stem * 0.52, 0, m.stem * 0.90)


def g_O(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 2)
    draw_ring(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.stem, m.bar, kappa=m.kappa)


def g_P(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 10)
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_d_bowl(pen, lx, CAP_HEIGHT * 0.42, rx, CAP_HEIGHT, m.stem, m.bar * 0.96, kappa=m.kappa)


def g_Q(pen, m: MonoMaster) -> None:
    g_O(pen, m)
    draw_diag_bar(pen, CX + 14, CAP_HEIGHT * 0.26, W - m.pad - 8, -90, m.stem * 0.84, horizontal_ends=True)


def g_R(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    bowl_bot = CAP_HEIGHT * 0.44
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_d_bowl(pen, lx, bowl_bot, rx - 8, CAP_HEIGHT, m.stem, m.bar * 0.96, kappa=m.kappa)
    draw_diag_bar(pen, lx + (rx - lx) * 0.52, bowl_bot + m.bar * 0.4, rx - m.stem * 0.44, 0, m.stem * 0.94)


def g_S(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_s_curve(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.stem * 0.94, m.bar * 0.96, kappa=m.kappa)


def g_T(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 2)
    draw_rect(pen, CX - m.stem * 0.5, 0, CX + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar * 1.02, rx, CAP_HEIGHT)


def g_U(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_u_arch(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT, m.stem, m.bar, arch_top=False, kappa=m.kappa)


def g_V(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 2)
    x0 = lx + m.stem * 0.48
    x1 = rx - m.stem * 0.48
    draw_diag_bar(pen, x0, CAP_HEIGHT, CX - m.stem * 0.14, 0, m.stem * 0.94)
    draw_diag_bar(pen, x1, CAP_HEIGHT, CX + m.stem * 0.14, 0, m.stem * 0.92)
    draw_rect(pen, CX - m.stem * 0.54, 0, CX + m.stem * 0.54, m.bar * 0.85)


def g_W(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -12)
    x0 = lx + m.stem * 0.42
    x1 = rx - m.stem * 0.42
    q1 = x0 + (CX - x0) * 0.56
    q3 = x1 - (x1 - CX) * 0.56
    draw_diag_bar(pen, x0, CAP_HEIGHT, q1, 0, m.stem * 0.82)
    draw_diag_bar(pen, q1, 0, CX, CAP_HEIGHT * 0.78, m.stem * 0.74)
    draw_diag_bar(pen, CX, CAP_HEIGHT * 0.78, q3, 0, m.stem * 0.76)
    draw_diag_bar(pen, q3, 0, x1, CAP_HEIGHT, m.stem * 0.80)
    draw_rect(pen, q1 - m.stem * 0.38, 0, q1 + m.stem * 0.38, m.bar * 0.74)
    draw_rect(pen, q3 - m.stem * 0.38, 0, q3 + m.stem * 0.38, m.bar * 0.74)


def g_X(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 4)
    x0 = lx + m.stem * 0.48
    x1 = rx - m.stem * 0.48
    draw_diag_bar(pen, x0, CAP_HEIGHT, x1, 0, m.stem * 0.94)
    draw_diag_bar(pen, x1, CAP_HEIGHT, x0, 0, m.stem * 0.92)


def g_Y(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 2)
    x0 = lx + m.stem * 0.48
    x1 = rx - m.stem * 0.48
    fork = CAP_HEIGHT * 0.42
    draw_rect(pen, CX - m.stem * 0.5, 0, CX + m.stem * 0.5, fork + m.bar * 0.45)
    draw_diag_bar(pen, x0, CAP_HEIGHT, CX - m.stem * 0.14, fork, m.stem * 0.92)
    draw_diag_bar(pen, x1, CAP_HEIGHT, CX + m.stem * 0.14, fork, m.stem * 0.90)


def g_Z(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 10)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar * 1.02, rx, CAP_HEIGHT)
    draw_rect(pen, lx, 0, rx, m.bar * 1.02)
    draw_diag_bar(pen, lx + m.stem * 0.52, m.bar * 0.4, rx - m.stem * 0.52, CAP_HEIGHT - m.bar * 0.4, m.stem * 0.96)


# =============================================================================
# Lowercase a–z (coding-optimized disambiguation: l, i, j, g, r, t)
# =============================================================================


def g_a(pen, m: MonoMaster) -> None:
    """Refined coding double-storey `a` with gentle curved top-left entry."""
    lx, rx = _bounds(m, 10)
    cx = (lx + rx) * 0.5
    y_top = X_HEIGHT + OVERSHOOT
    y_entry = y_top - 86.0
    arch_bot = X_HEIGHT * 0.46
    sx = m.lc_stem * 0.95
    sy = m.lc_bar * 0.94
    ix1 = rx - sx
    iy_top = y_top - sy
    # Smooth top arch curving gently down at upper-left terminal
    pen.moveTo(_round_pt(rx, arch_bot))
    pen.curveTo(
        _round_pt(rx, y_top - (y_top - arch_bot) * 0.16),
        _round_pt(cx + (rx - cx) * 0.62, y_top),
        _round_pt(cx + 8, y_top),
    )
    pen.curveTo(
        _round_pt(cx - (cx - lx) * 0.58, y_top),
        _round_pt(lx + 16, y_top - 22),
        _round_pt(lx + 16, y_entry),
    )
    pen.lineTo(_round_pt(lx + 16 + sx * 0.92, y_entry - 4))
    pen.curveTo(
        _round_pt(lx + 16 + sx * 0.92, iy_top - 10),
        _round_pt(cx - (cx - lx) * 0.36, iy_top),
        _round_pt(cx + 8, iy_top),
    )
    pen.curveTo(
        _round_pt(cx + (ix1 - cx) * 0.55, iy_top),
        _round_pt(ix1, iy_top - (iy_top - arch_bot) * 0.22),
        _round_pt(ix1, arch_bot),
    )
    pen.closePath()
    draw_rect(pen, rx - m.lc_stem, 0, rx, X_HEIGHT * 0.66)
    draw_d_bowl(pen, lx, -OVERSHOOT, rx, X_HEIGHT * 0.58, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa, flat_left=False)


def g_b(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, lx, 0, lx + m.lc_stem, ASCENDER)
    draw_ring(pen, lx + m.lc_stem * 0.12, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.92, kappa=m.kappa)


def g_c(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 12)
    draw_c_arc(pen, lx, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.95, m.lc_bar * 0.95, open_right=True, gap_top=0.30, gap_bot=0.28, kappa=m.kappa)


def g_d(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, rx - m.lc_stem, 0, rx, ASCENDER)
    draw_ring(pen, lx, -OVERSHOOT, rx - m.lc_stem * 0.12, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.92, kappa=m.kappa)


def g_e(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 10)
    draw_e_glyph(pen, lx, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.94, m.lc_bar * 0.92, kappa=m.kappa)


def g_f(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 18)
    x0 = CX - m.lc_stem * 0.65
    draw_rect(pen, x0, 0, x0 + m.lc_stem, ASCENDER - 130)
    draw_hook_arch(pen, x0, ASCENDER - 230, rx + 8, ASCENDER + OVERSHOOT * 0.5, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)
    draw_rect(pen, lx, X_HEIGHT - m.lc_bar, rx, X_HEIGHT)


def g_g(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_ring(pen, lx, -OVERSHOOT, rx - m.lc_stem * 0.10, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.92, kappa=m.kappa)
    draw_rect(pen, rx - m.lc_stem, -40, rx, X_HEIGHT)
    draw_bottom_left_hook(pen, lx + 18, DESCENDER - OVERSHOOT, rx, 70, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)


def g_h(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 12)
    draw_rect(pen, lx, 0, lx + m.lc_stem, ASCENDER)
    draw_u_arch(pen, lx, 0, rx, X_HEIGHT + OVERSHOOT, m.lc_stem, m.lc_bar, arch_top=True, kappa=m.kappa)


def g_i(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 34)
    sx = CX + 10
    draw_rect(pen, sx - m.lc_stem * 0.5, 0, sx + m.lc_stem * 0.5, X_HEIGHT)
    # Top-left flag + wide base bar so `i` balances the 600u cell
    draw_rect(pen, lx + 12, X_HEIGHT - m.serif_h * 0.92, sx + m.lc_stem * 0.5, X_HEIGHT)
    draw_rect(pen, lx, 0, rx, m.serif_h * 0.92)
    r = m.lc_stem * 0.60
    dot_cy = X_HEIGHT + (ASCENDER - X_HEIGHT) * 0.56
    draw_oval(pen, sx - r, dot_cy - r, sx + r, dot_cy + r, kappa=0.62)


def g_j(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 34)
    sx = CX + 34
    draw_rect(pen, sx - m.lc_stem * 0.5, -20, sx + m.lc_stem * 0.5, X_HEIGHT)
    draw_bottom_left_hook(pen, lx - 10, DESCENDER - OVERSHOOT, sx + m.lc_stem * 0.5, 70, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)
    draw_rect(pen, lx + 26, X_HEIGHT - m.serif_h * 0.92, sx + m.lc_stem * 0.5, X_HEIGHT)
    r = m.lc_stem * 0.60
    dot_cy = X_HEIGHT + (ASCENDER - X_HEIGHT) * 0.56
    draw_oval(pen, sx - r, dot_cy - r, sx + r, dot_cy + r, kappa=0.62)


def g_k(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    draw_rect(pen, lx, 0, lx + m.lc_stem, ASCENDER)
    draw_diag_bar(pen, lx + m.lc_stem * 0.62, X_HEIGHT * 0.34, rx - m.lc_stem * 0.40, X_HEIGHT, m.lc_stem * 0.90)
    draw_diag_bar(pen, lx + m.lc_stem * 1.05, X_HEIGHT * 0.54, rx - m.lc_stem * 0.36, 0, m.lc_stem * 0.94)


def g_l(pen, m: MonoMaster) -> None:
    """Lowercase `l` with top-left flag and curved right tail — unmistakable vs 1 and I."""
    lx, rx = _bounds(m, 26)
    x0 = CX - m.lc_stem * 0.62
    draw_rect(pen, x0, 190, x0 + m.lc_stem, ASCENDER)
    draw_rect(pen, lx, ASCENDER - m.serif_h * 0.92, x0 + m.lc_stem, ASCENDER)
    draw_bottom_right_hook(pen, x0, -OVERSHOOT, rx, 210, m.lc_stem, m.lc_bar * 0.95, kappa=m.kappa)


def g_m(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -18)
    st = m.lc_stem * 0.80
    draw_rect(pen, lx, 0, lx + st, X_HEIGHT)
    draw_u_arch(pen, lx, 0, CX + st * 0.5, X_HEIGHT + OVERSHOOT, st, m.lc_bar * 0.88, arch_top=True, kappa=m.kappa)
    draw_u_arch(pen, CX - st * 0.5, 0, rx, X_HEIGHT + OVERSHOOT, st, m.lc_bar * 0.88, arch_top=True, kappa=m.kappa)


def g_n(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 12)
    draw_rect(pen, lx, 0, lx + m.lc_stem, X_HEIGHT)
    draw_u_arch(pen, lx, 0, rx, X_HEIGHT + OVERSHOOT, m.lc_stem, m.lc_bar, arch_top=True, kappa=m.kappa)


def g_o(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_ring(pen, lx, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem, m.lc_bar, kappa=m.kappa)


def g_p(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, lx, DESCENDER, lx + m.lc_stem, X_HEIGHT)
    draw_ring(pen, lx + m.lc_stem * 0.12, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.92, kappa=m.kappa)


def g_q(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    draw_rect(pen, rx - m.lc_stem, DESCENDER, rx, X_HEIGHT)
    draw_ring(pen, lx, -OVERSHOOT, rx - m.lc_stem * 0.12, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.92, kappa=m.kappa)


def g_r(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 20)
    x0 = lx + 16
    draw_rect(pen, x0, 0, x0 + m.lc_stem, X_HEIGHT)
    draw_hook_arch(pen, x0, X_HEIGHT * 0.42, rx + 8, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.94, m.lc_bar * 0.96, kappa=m.kappa)


def g_s(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 12)
    draw_s_curve(pen, lx, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.94, kappa=m.kappa)


def g_t(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    x0 = CX - m.lc_stem * 0.62
    top_y = CAP_HEIGHT * 0.92
    draw_rect(pen, x0, 200, x0 + m.lc_stem, top_y)
    draw_bottom_right_hook(pen, x0, -OVERSHOOT, rx, 220, m.lc_stem, m.lc_bar * 0.95, kappa=m.kappa)
    draw_rect(pen, lx, X_HEIGHT - m.lc_bar, rx, X_HEIGHT)


def g_u(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 12)
    draw_u_arch(pen, lx, -OVERSHOOT, rx, X_HEIGHT, m.lc_stem, m.lc_bar, arch_top=False, kappa=m.kappa)
    draw_rect(pen, rx - m.lc_stem, 0, rx, X_HEIGHT)


def g_v(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    x0 = lx + m.lc_stem * 0.45
    x1 = rx - m.lc_stem * 0.45
    draw_diag_bar(pen, x0, X_HEIGHT, CX - m.lc_stem * 0.14, 0, m.lc_stem * 0.94)
    draw_diag_bar(pen, x1, X_HEIGHT, CX + m.lc_stem * 0.14, 0, m.lc_stem * 0.90)
    draw_rect(pen, CX - m.lc_stem * 0.50, 0, CX + m.lc_stem * 0.50, m.lc_bar * 0.80)


def g_w(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -12)
    x0 = lx + m.lc_stem * 0.40
    x1 = rx - m.lc_stem * 0.40
    q1 = x0 + (CX - x0) * 0.56
    q3 = x1 - (x1 - CX) * 0.56
    draw_diag_bar(pen, x0, X_HEIGHT, q1, 0, m.lc_stem * 0.82)
    draw_diag_bar(pen, q1, 0, CX, X_HEIGHT * 0.80, m.lc_stem * 0.74)
    draw_diag_bar(pen, CX, X_HEIGHT * 0.80, q3, 0, m.lc_stem * 0.76)
    draw_diag_bar(pen, q3, 0, x1, X_HEIGHT, m.lc_stem * 0.80)
    draw_rect(pen, q1 - m.lc_stem * 0.36, 0, q1 + m.lc_stem * 0.36, m.lc_bar * 0.74)
    draw_rect(pen, q3 - m.lc_stem * 0.36, 0, q3 + m.lc_stem * 0.36, m.lc_bar * 0.74)


def g_x(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 10)
    x0 = lx + m.lc_stem * 0.45
    x1 = rx - m.lc_stem * 0.45
    draw_diag_bar(pen, x0, X_HEIGHT, x1, 0, m.lc_stem * 0.94)
    draw_diag_bar(pen, x1, X_HEIGHT, x0, 0, m.lc_stem * 0.90)


def g_y(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 8)
    x0 = lx + m.lc_stem * 0.45
    x1 = rx - m.lc_stem * 0.45
    draw_diag_bar(pen, x0, X_HEIGHT, CX - m.lc_stem * 0.10, 0, m.lc_stem * 0.92)
    draw_diag_bar(pen, x1, X_HEIGHT, x0 + 18, DESCENDER, m.lc_stem * 0.92)


def g_z(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 12)
    draw_rect(pen, lx, X_HEIGHT - m.lc_bar * 1.02, rx, X_HEIGHT)
    draw_rect(pen, lx, 0, rx, m.lc_bar * 1.02)
    draw_diag_bar(pen, lx + m.lc_stem * 0.50, m.lc_bar * 0.4, rx - m.lc_stem * 0.50, X_HEIGHT - m.lc_bar * 0.4, m.lc_stem * 0.96)


# =============================================================================
# Full ASCII Coding Punctuation & Symbols
# =============================================================================


def g_period(pen, m: MonoMaster) -> None:
    r = m.lc_stem * 0.72
    draw_oval(pen, CX - r, -4, CX + r, r * 2 - 4, kappa=0.62)


def g_periodcentered(pen, m: MonoMaster) -> None:
    r = m.lc_stem * 0.64
    cy = X_HEIGHT * 0.54
    draw_oval(pen, CX - r, cy - r, CX + r, cy + r, kappa=0.62)


def g_comma(pen, m: MonoMaster) -> None:
    r = m.lc_stem * 0.70
    draw_oval(pen, CX - r, -4, CX + r, r * 2 - 4, kappa=0.62)
    draw_diag_bar(pen, CX + r * 0.34, r * 0.8, CX - r * 0.75, -145, r * 0.72)


def g_colon(pen, m: MonoMaster) -> None:
    r = m.lc_stem * 0.68
    draw_oval(pen, CX - r, -4, CX + r, r * 2 - 4, kappa=0.62)
    draw_oval(pen, CX - r, X_HEIGHT - r * 2, CX + r, X_HEIGHT, kappa=0.62)


def g_semicolon(pen, m: MonoMaster) -> None:
    r = m.lc_stem * 0.68
    draw_oval(pen, CX - r, -4, CX + r, r * 2 - 4, kappa=0.62)
    draw_diag_bar(pen, CX + r * 0.34, r * 0.8, CX - r * 0.75, -145, r * 0.72)
    draw_oval(pen, CX - r, X_HEIGHT - r * 2, CX + r, X_HEIGHT, kappa=0.62)


def g_exclam(pen, m: MonoMaster) -> None:
    r = m.lc_stem * 0.68
    draw_oval(pen, CX - r, -4, CX + r, r * 2 - 4, kappa=0.62)
    hw_bot = m.stem * 0.38
    hw_top = m.stem * 0.58
    draw_poly(pen, [(CX - hw_bot, r * 2.55), (CX + hw_bot, r * 2.55), (CX + hw_top, CAP_HEIGHT), (CX - hw_top, CAP_HEIGHT)])


def g_question(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    r = m.lc_stem * 0.66
    draw_oval(pen, CX - r, -4, CX + r, r * 2 - 4, kappa=0.62)
    draw_c_arc(pen, lx, CAP_HEIGHT * 0.42, rx, CAP_HEIGHT + OVERSHOOT, m.stem * 0.90, m.bar * 0.92, open_right=False, gap_top=0.26, gap_bot=0.24, kappa=m.kappa)
    draw_rect(pen, CX - m.lc_stem * 0.48, r * 2.55, CX + m.lc_stem * 0.48, CAP_HEIGHT * 0.52)


def g_hyphen(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 24)
    cy = X_HEIGHT * 0.54
    draw_rect(pen, lx, cy - m.bar * 0.50, rx, cy + m.bar * 0.50)


def g_endash(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 4)
    cy = X_HEIGHT * 0.54
    draw_rect(pen, lx, cy - m.bar * 0.48, rx, cy + m.bar * 0.48)


def g_emdash(pen, m: MonoMaster) -> None:
    cy = X_HEIGHT * 0.54
    draw_rect(pen, 20, cy - m.bar * 0.48, W - 20, cy + m.bar * 0.48)


def g_underscore(pen, m: MonoMaster) -> None:
    draw_rect(pen, 28, -145, W - 28, -145 + m.bar * 0.94)


def g_slash(pen, m: MonoMaster) -> None:
    draw_diag_bar(pen, 115, -100, W - 115, ASCENDER - 20, m.lc_stem * 0.90, horizontal_ends=True)


def g_backslash(pen, m: MonoMaster) -> None:
    draw_diag_bar(pen, 115, ASCENDER - 20, W - 115, -100, m.lc_stem * 0.90, horizontal_ends=True)


def g_bar(pen, m: MonoMaster) -> None:
    draw_rect(pen, CX - m.lc_stem * 0.46, DESCENDER, CX + m.lc_stem * 0.46, ASCENDER)


def g_parenleft(pen, m: MonoMaster) -> None:
    draw_paren(pen, 155, W - 195, -110, ASCENDER - 20, m.lc_stem * 0.88)


def g_parenright(pen, m: MonoMaster) -> None:
    draw_paren(pen, W - 155, 195, -110, ASCENDER - 20, m.lc_stem * 0.88)


def g_bracketleft(pen, m: MonoMaster) -> None:
    x0, x1 = 165.0, W - 145.0
    draw_rect(pen, x0, -110, x0 + m.lc_stem * 0.92, ASCENDER - 20)
    draw_rect(pen, x0, ASCENDER - 20 - m.lc_bar * 0.92, x1, ASCENDER - 20)
    draw_rect(pen, x0, -110, x1, -110 + m.lc_bar * 0.92)


def g_bracketright(pen, m: MonoMaster) -> None:
    x0, x1 = 145.0, W - 165.0
    draw_rect(pen, x1 - m.lc_stem * 0.92, -110, x1, ASCENDER - 20)
    draw_rect(pen, x0, ASCENDER - 20 - m.lc_bar * 0.92, x1, ASCENDER - 20)
    draw_rect(pen, x0, -110, x1, -110 + m.lc_bar * 0.92)


def g_braceleft(pen, m: MonoMaster) -> None:
    draw_brace(pen, 118, W - 140, -110, ASCENDER - 20, m.lc_stem * 0.90, m.lc_bar * 0.90)


def g_braceright(pen, m: MonoMaster) -> None:
    draw_brace(pen, W - 118, 140, -110, ASCENDER - 20, m.lc_stem * 0.90, m.lc_bar * 0.90)


def g_less(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    draw_chevron(pen, lx + 24, rx - 16, 120, CAP_HEIGHT - 120, m.lc_bar * 0.96)


def g_greater(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 14)
    draw_chevron(pen, rx - 24, lx + 16, 120, CAP_HEIGHT - 120, m.lc_bar * 0.96)


def g_quotesingle(pen, m: MonoMaster) -> None:
    hw_top = m.lc_stem * 0.54
    hw_bot = m.lc_stem * 0.34
    draw_poly(pen, [(CX - hw_bot, CAP_HEIGHT - 235), (CX + hw_bot, CAP_HEIGHT - 235), (CX + hw_top, CAP_HEIGHT), (CX - hw_top, CAP_HEIGHT)])


def g_quotedbl(pen, m: MonoMaster) -> None:
    gap = m.lc_stem * 0.70 + 36
    hw_top = m.lc_stem * 0.48
    hw_bot = m.lc_stem * 0.30
    for cx_q in (CX - gap, CX + gap):
        draw_poly(pen, [(cx_q - hw_bot, CAP_HEIGHT - 235), (cx_q + hw_bot, CAP_HEIGHT - 235), (cx_q + hw_top, CAP_HEIGHT), (cx_q - hw_top, CAP_HEIGHT)])


def g_grave(pen, m: MonoMaster) -> None:
    hw_top = m.lc_stem * 0.54
    hw_bot = m.lc_stem * 0.30
    draw_poly(
        pen,
        [
            (CX + 56 - hw_bot, CAP_HEIGHT - 155),
            (CX + 56 + hw_bot, CAP_HEIGHT - 155),
            (CX - 56 + hw_top, CAP_HEIGHT + 24),
            (CX - 56 - hw_top, CAP_HEIGHT + 24),
        ],
    )


def g_asciicircum(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 18)
    draw_diag_bar(pen, lx, CAP_HEIGHT - 225, CX, CAP_HEIGHT, m.lc_bar * 0.92, horizontal_ends=False)
    draw_diag_bar(pen, rx, CAP_HEIGHT - 225, CX, CAP_HEIGHT, m.lc_bar * 0.92, horizontal_ends=False)


def g_asciitilde(pen, m: MonoMaster) -> None:
    """Smooth single-contour sinusoidal tilde `~` — crisp for `~/0utlaw_`."""
    lx, rx = _bounds(m, 2)
    draw_tilde(pen, lx, rx, X_HEIGHT * 0.56, amp=68.0, stroke=m.lc_bar * 0.92)


def g_plus(pen, m: MonoMaster) -> None:
    cy = X_HEIGHT * 0.54
    span = 190.0
    draw_rect(pen, CX - span, cy - m.bar * 0.48, CX + span, cy + m.bar * 0.48)
    draw_rect(pen, CX - m.bar * 0.48, cy - span, CX + m.bar * 0.48, cy + span)


def g_equal(pen, m: MonoMaster) -> None:
    cy = X_HEIGHT * 0.54
    span = 195.0
    off = 96.0
    draw_rect(pen, CX - span, cy + off - m.bar * 0.46, CX + span, cy + off + m.bar * 0.46)
    draw_rect(pen, CX - span, cy - off - m.bar * 0.46, CX + span, cy - off + m.bar * 0.46)


def g_numbersign(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -4)
    draw_diag_bar(pen, lx + 95, 0, lx + 165, CAP_HEIGHT, m.lc_stem * 0.84)
    draw_diag_bar(pen, rx - 165, 0, rx - 95, CAP_HEIGHT, m.lc_stem * 0.84)
    draw_rect(pen, lx + 12, CAP_HEIGHT * 0.63, rx, CAP_HEIGHT * 0.63 + m.lc_bar * 0.88)
    draw_rect(pen, lx, CAP_HEIGHT * 0.27, rx - 12, CAP_HEIGHT * 0.27 + m.lc_bar * 0.88)


def g_dollar(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 10)
    draw_s_curve(pen, lx, 16, rx, CAP_HEIGHT - 16, m.stem * 0.88, m.bar * 0.90, kappa=m.kappa)
    draw_rect(pen, CX - m.thin * 0.52, -55, CX + m.thin * 0.52, CAP_HEIGHT + 55)


def g_percent(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -10)
    draw_diag_bar(pen, lx + 64, 0, rx - 64, CAP_HEIGHT, m.lc_stem * 0.82, horizontal_ends=True)
    r = 96.0
    draw_ring(pen, lx, CAP_HEIGHT - r * 2, lx + r * 2, CAP_HEIGHT, m.thin * 0.90, m.thin * 0.90, kappa=0.60)
    draw_ring(pen, rx - r * 2, 0, rx, r * 2, m.thin * 0.90, m.thin * 0.90, kappa=0.60)


def g_ampersand(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, 0)
    rx_b = rx - 36
    draw_ring(pen, lx + 46, CAP_HEIGHT * 0.49, rx_b - 24, CAP_HEIGHT + OVERSHOOT, m.stem * 0.78, m.bar * 0.82, kappa=m.kappa)
    draw_ring(pen, lx, -OVERSHOOT, rx_b, CAP_HEIGHT * 0.55, m.stem * 0.86, m.bar * 0.88, kappa=m.kappa)
    draw_diag_bar(pen, lx + 108, CAP_HEIGHT * 0.54, rx - 10, 0, m.stem * 0.82)


def g_at(pen, m: MonoMaster) -> None:
    lx, rx = _bounds(m, -8)
    draw_c_arc(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.thin * 0.95, m.thin * 0.95, open_right=True, gap_top=0.14, gap_bot=0.22, kappa=m.kappa)
    draw_ring(pen, lx + 112, 150, rx - 102, CAP_HEIGHT - 150, m.thin * 0.92, m.thin * 0.92, kappa=m.kappa)
    draw_rect(pen, rx - 102 - m.thin * 0.92, 150, rx - 102, CAP_HEIGHT - 150)


def g_asterisk(pen, m: MonoMaster) -> None:
    cy = CAP_HEIGHT - 165.0
    r = 135.0
    t = m.lc_bar * 0.72
    draw_diag_bar(pen, CX, cy - r, CX, cy + r, t, horizontal_ends=False)
    draw_diag_bar(pen, CX - r * 0.87, cy - r * 0.5, CX + r * 0.87, cy + r * 0.5, t, horizontal_ends=False)
    draw_diag_bar(pen, CX - r * 0.87, cy + r * 0.5, CX + r * 0.87, cy - r * 0.5, t, horizontal_ends=False)


# =============================================================================
# Strict-Grid 2-Cell Coding Ligatures (advance = 600, drawn over [-600..600])
# =============================================================================


def g_liga_arrow_right(pen, m: MonoMaster) -> None:
    """`->` spanning two 600u cells cleanly."""
    cy = X_HEIGHT * 0.54
    x0 = -W + m.pad + 24
    x_tip = W - m.pad - 24
    head_x = x_tip - 205
    draw_rect(pen, x0, cy - m.bar * 0.46, x_tip - 40, cy + m.bar * 0.46)
    draw_chevron(pen, x_tip, head_x, cy - 195, cy + 195, m.bar * 0.92)


def g_liga_arrow_left(pen, m: MonoMaster) -> None:
    """`<-` spanning two 600u cells cleanly."""
    cy = X_HEIGHT * 0.54
    x_tip = -W + m.pad + 24
    x1 = W - m.pad - 24
    head_x = x_tip + 205
    draw_rect(pen, x_tip + 40, cy - m.bar * 0.46, x1, cy + m.bar * 0.46)
    draw_chevron(pen, x_tip, head_x, cy - 195, cy + 195, m.bar * 0.92)


def g_liga_fat_arrow(pen, m: MonoMaster) -> None:
    """`=>` double-shaft fat arrow."""
    cy = X_HEIGHT * 0.54
    x0 = -W + m.pad + 24
    x_tip = W - m.pad - 24
    head_x = x_tip - 220
    off = 82.0
    t = m.bar * 0.44
    draw_rect(pen, x0, cy + off - t, x_tip - 96, cy + off + t)
    draw_rect(pen, x0, cy - off - t, x_tip - 96, cy - off + t)
    draw_chevron(pen, x_tip, head_x, cy - 215, cy + 215, m.bar * 0.92)


def g_liga_not_equal(pen, m: MonoMaster) -> None:
    """`!=` unified not-equal sign with Outlaw slash angle."""
    cy = X_HEIGHT * 0.54
    x0 = -W + m.pad + 48
    x1 = W - m.pad - 48
    off = 96.0
    t = m.bar * 0.46
    draw_rect(pen, x0, cy + off - t, x1, cy + off + t)
    draw_rect(pen, x0, cy - off - t, x1, cy - off + t)
    cx_mid = (x0 + x1) * 0.5
    draw_diag_bar(pen, cx_mid - 145, cy - 230, cx_mid + 145, cy + 230, m.bar * 0.90, horizontal_ends=True)


def g_liga_equal_equal(pen, m: MonoMaster) -> None:
    """`==` clean extended double-equals."""
    cy = X_HEIGHT * 0.54
    x0 = -W + m.pad + 36
    x1 = W - m.pad - 36
    off = 96.0
    t = m.bar * 0.46
    draw_rect(pen, x0, cy + off - t, x1, cy + off + t)
    draw_rect(pen, x0, cy - off - t, x1, cy - off + t)


def g_liga_less_equal(pen, m: MonoMaster) -> None:
    """`<=` mathematical less-or-equal."""
    x0 = -W + m.pad + 120
    x1 = W - m.pad - 120
    draw_chevron(pen, x0, x1, 225, CAP_HEIGHT - 75, m.bar * 0.92)
    draw_rect(pen, x0, 62, x1, 62 + m.bar * 0.92)


def g_liga_greater_equal(pen, m: MonoMaster) -> None:
    """`>=` mathematical greater-or-equal."""
    x0 = -W + m.pad + 120
    x1 = W - m.pad - 120
    draw_chevron(pen, x1, x0, 225, CAP_HEIGHT - 75, m.bar * 0.92)
    draw_rect(pen, x0, 62, x1, 62 + m.bar * 0.92)


def g_liga_colon_colon(pen, m: MonoMaster) -> None:
    """`::` tightened scope-resolution pair."""
    r = m.lc_stem * 0.68
    c1 = -W * 0.28
    c2 = W * 0.28
    for cx_pt in (c1, c2):
        draw_oval(pen, cx_pt - r, -4, cx_pt + r, r * 2 - 4, kappa=0.62)
        draw_oval(pen, cx_pt - r, X_HEIGHT - r * 2, cx_pt + r, X_HEIGHT, kappa=0.62)


def g_liga_amp_amp(pen, m: MonoMaster) -> None:
    """`&&` harmoniously spaced logical-AND pair across 2 cells."""
    # Two balanced ampersands pulled slightly closer toward cell seam x=0
    for offset in (-275.0, 275.0):
        lx = offset - 210.0
        rx = offset + 210.0
        rx_b = rx - 30
        draw_ring(pen, lx + 42, CAP_HEIGHT * 0.49, rx_b - 20, CAP_HEIGHT + OVERSHOOT, m.stem * 0.74, m.bar * 0.78, kappa=m.kappa)
        draw_ring(pen, lx, -OVERSHOOT, rx_b, CAP_HEIGHT * 0.55, m.stem * 0.82, m.bar * 0.84, kappa=m.kappa)
        draw_diag_bar(pen, lx + 96, CAP_HEIGHT * 0.54, rx - 6, 0, m.stem * 0.78)


def g_liga_bar_bar(pen, m: MonoMaster) -> None:
    """`||` tightened logical-OR double pipe across 2 cells."""
    hw = m.lc_stem * 0.46
    for cx_p in (-145.0, 145.0):
        draw_rect(pen, cx_p - hw, DESCENDER, cx_p + hw, ASCENDER)


def g_liga_dot_dot(pen, m: MonoMaster) -> None:
    """`..` balanced range operator across 2 cells."""
    r = m.lc_stem * 0.70
    for cx_p in (-180.0, 180.0):
        draw_oval(pen, cx_p - r, -4, cx_p + r, r * 2 - 4, kappa=0.62)


def g_liga_slash_slash(pen, m: MonoMaster) -> None:
    """`//` sleek tightened comment slashes across 2 cells."""
    for shift in (-185.0, 185.0):
        draw_diag_bar(pen, shift - 165, -100, shift + 165, ASCENDER - 20, m.lc_stem * 0.86, horizontal_ends=True)


# =============================================================================
# Strict-Grid 3-Cell Coding Ligatures (advance = 600, drawn over [-1200..600])
# =============================================================================


def g_liga_eq_eq_eq(pen, m: MonoMaster) -> None:
    """`===` strict equality triple bar spanning 3 cells (1800u)."""
    cy = X_HEIGHT * 0.54
    x0 = -2 * W + m.pad + 42
    x1 = W - m.pad - 42
    gap = 136.0
    t = m.bar * 0.42
    for dy in (-gap, 0.0, gap):
        draw_rect(pen, x0, cy + dy - t, x1, cy + dy + t)


def g_liga_neq_strict(pen, m: MonoMaster) -> None:
    """`!==` strict inequality slashed triple bar spanning 3 cells (1800u)."""
    g_liga_eq_eq_eq(pen, m)
    cy = X_HEIGHT * 0.54
    cx_mid = (-2 * W + W) * 0.5  # -300
    draw_diag_bar(pen, cx_mid - 165, cy - 260, cx_mid + 165, cy + 260, m.bar * 0.88, horizontal_ends=True)


def g_liga_bidir_arrow(pen, m: MonoMaster) -> None:
    """`<->` bidirectional arrow spanning 3 cells (1800u)."""
    cy = X_HEIGHT * 0.54
    x_left = -2 * W + m.pad + 24
    x_right = W - m.pad - 24
    draw_rect(pen, x_left + 44, cy - m.bar * 0.45, x_right - 44, cy + m.bar * 0.45)
    draw_chevron(pen, x_left, x_left + 205, cy - 195, cy + 195, m.bar * 0.92)
    draw_chevron(pen, x_right, x_right - 205, cy - 195, cy + 195, m.bar * 0.92)


def g_liga_ellipsis(pen, m: MonoMaster) -> None:
    """`...` balanced spread / ellipsis operator spanning 3 cells (1800u)."""
    r = m.lc_stem * 0.70
    cx_mid = (-2 * W + W) * 0.5  # -300
    for dx in (-380.0, 0.0, 380.0):
        c = cx_mid + dx
        draw_oval(pen, c - r, -4, c + r, r * 2 - 4, kappa=0.62)


# =============================================================================
# Registry (Full Printable ASCII + Alternates + Coding Ligatures)
# =============================================================================

MONO_GLYPH_SPECS: tuple[MonoGlyphSpec, ...] = (
    MonoGlyphSpec(".notdef", None, g_notdef),
    MonoGlyphSpec("space", 0x0020, g_empty),
    # Numerals & alternates
    MonoGlyphSpec("zero", 0x0030, g_zero),
    MonoGlyphSpec("zero.plain", None, g_zero_plain),
    MonoGlyphSpec("zero.dot", None, g_zero_dot),
    MonoGlyphSpec("one", 0x0031, g_one),
    MonoGlyphSpec("two", 0x0032, g_two),
    MonoGlyphSpec("three", 0x0033, g_three),
    MonoGlyphSpec("four", 0x0034, g_four),
    MonoGlyphSpec("five", 0x0035, g_five),
    MonoGlyphSpec("six", 0x0036, g_six),
    MonoGlyphSpec("seven", 0x0037, g_seven),
    MonoGlyphSpec("eight", 0x0038, g_eight),
    MonoGlyphSpec("nine", 0x0039, g_nine),
    # Uppercase A–Z
    MonoGlyphSpec("A", 0x0041, g_A),
    MonoGlyphSpec("B", 0x0042, g_B),
    MonoGlyphSpec("C", 0x0043, g_C),
    MonoGlyphSpec("D", 0x0044, g_D),
    MonoGlyphSpec("E", 0x0045, g_E),
    MonoGlyphSpec("F", 0x0046, g_F),
    MonoGlyphSpec("G", 0x0047, g_G),
    MonoGlyphSpec("H", 0x0048, g_H),
    MonoGlyphSpec("I", 0x0049, g_I),
    MonoGlyphSpec("J", 0x004A, g_J),
    MonoGlyphSpec("K", 0x004B, g_K),
    MonoGlyphSpec("L", 0x004C, g_L),
    MonoGlyphSpec("M", 0x004D, g_M),
    MonoGlyphSpec("N", 0x004E, g_N),
    MonoGlyphSpec("O", 0x004F, g_O),
    MonoGlyphSpec("P", 0x0050, g_P),
    MonoGlyphSpec("Q", 0x0051, g_Q),
    MonoGlyphSpec("R", 0x0052, g_R),
    MonoGlyphSpec("S", 0x0053, g_S),
    MonoGlyphSpec("T", 0x0054, g_T),
    MonoGlyphSpec("U", 0x0055, g_U),
    MonoGlyphSpec("V", 0x0056, g_V),
    MonoGlyphSpec("W", 0x0057, g_W),
    MonoGlyphSpec("X", 0x0058, g_X),
    MonoGlyphSpec("Y", 0x0059, g_Y),
    MonoGlyphSpec("Z", 0x005A, g_Z),
    # Lowercase a–z
    MonoGlyphSpec("a", 0x0061, g_a),
    MonoGlyphSpec("b", 0x0062, g_b),
    MonoGlyphSpec("c", 0x0063, g_c),
    MonoGlyphSpec("d", 0x0064, g_d),
    MonoGlyphSpec("e", 0x0065, g_e),
    MonoGlyphSpec("f", 0x0066, g_f),
    MonoGlyphSpec("g", 0x0067, g_g),
    MonoGlyphSpec("h", 0x0068, g_h),
    MonoGlyphSpec("i", 0x0069, g_i),
    MonoGlyphSpec("j", 0x006A, g_j),
    MonoGlyphSpec("k", 0x006B, g_k),
    MonoGlyphSpec("l", 0x006C, g_l),
    MonoGlyphSpec("m", 0x006D, g_m),
    MonoGlyphSpec("n", 0x006E, g_n),
    MonoGlyphSpec("o", 0x006F, g_o),
    MonoGlyphSpec("p", 0x0070, g_p),
    MonoGlyphSpec("q", 0x0071, g_q),
    MonoGlyphSpec("r", 0x0072, g_r),
    MonoGlyphSpec("s", 0x0073, g_s),
    MonoGlyphSpec("t", 0x0074, g_t),
    MonoGlyphSpec("u", 0x0075, g_u),
    MonoGlyphSpec("v", 0x0076, g_v),
    MonoGlyphSpec("w", 0x0077, g_w),
    MonoGlyphSpec("x", 0x0078, g_x),
    MonoGlyphSpec("y", 0x0079, g_y),
    MonoGlyphSpec("z", 0x007A, g_z),
    # Full ASCII coding punctuation & symbols
    MonoGlyphSpec("period", 0x002E, g_period),
    MonoGlyphSpec("periodcentered", 0x00B7, g_periodcentered),
    MonoGlyphSpec("comma", 0x002C, g_comma),
    MonoGlyphSpec("colon", 0x003A, g_colon),
    MonoGlyphSpec("semicolon", 0x003B, g_semicolon),
    MonoGlyphSpec("exclam", 0x0021, g_exclam),
    MonoGlyphSpec("question", 0x003F, g_question),
    MonoGlyphSpec("hyphen", 0x002D, g_hyphen),
    MonoGlyphSpec("endash", 0x2013, g_endash),
    MonoGlyphSpec("emdash", 0x2014, g_emdash),
    MonoGlyphSpec("underscore", 0x005F, g_underscore),
    MonoGlyphSpec("slash", 0x002F, g_slash),
    MonoGlyphSpec("backslash", 0x005C, g_backslash),
    MonoGlyphSpec("bar", 0x007C, g_bar),
    MonoGlyphSpec("parenleft", 0x0028, g_parenleft),
    MonoGlyphSpec("parenright", 0x0029, g_parenright),
    MonoGlyphSpec("bracketleft", 0x005B, g_bracketleft),
    MonoGlyphSpec("bracketright", 0x005D, g_bracketright),
    MonoGlyphSpec("braceleft", 0x007B, g_braceleft),
    MonoGlyphSpec("braceright", 0x007D, g_braceright),
    MonoGlyphSpec("less", 0x003C, g_less),
    MonoGlyphSpec("greater", 0x003E, g_greater),
    MonoGlyphSpec("quotesingle", 0x0027, g_quotesingle),
    MonoGlyphSpec("quotedbl", 0x0022, g_quotedbl),
    MonoGlyphSpec("grave", 0x0060, g_grave),
    MonoGlyphSpec("asciicircum", 0x005E, g_asciicircum),
    MonoGlyphSpec("asciitilde", 0x007E, g_asciitilde),
    MonoGlyphSpec("plus", 0x002B, g_plus),
    MonoGlyphSpec("equal", 0x003D, g_equal),
    MonoGlyphSpec("numbersign", 0x0023, g_numbersign),
    MonoGlyphSpec("dollar", 0x0024, g_dollar),
    MonoGlyphSpec("percent", 0x0025, g_percent),
    MonoGlyphSpec("ampersand", 0x0026, g_ampersand),
    MonoGlyphSpec("at", 0x0040, g_at),
    MonoGlyphSpec("asterisk", 0x002A, g_asterisk),
    # Strict-grid coding ligatures (unique 600u spacers per sequence)
    MonoGlyphSpec("hyphen.spacer", None, g_empty),
    MonoGlyphSpec("less.spacer", None, g_empty),
    MonoGlyphSpec("equal.spacer", None, g_empty),
    MonoGlyphSpec("exclam.spacer", None, g_empty),
    MonoGlyphSpec("greater.spacer", None, g_empty),
    MonoGlyphSpec("colon.spacer", None, g_empty),
    MonoGlyphSpec("amp.spacer", None, g_empty),
    MonoGlyphSpec("bar.spacer", None, g_empty),
    MonoGlyphSpec("period.spacer", None, g_empty),
    MonoGlyphSpec("slash.spacer", None, g_empty),
    MonoGlyphSpec("eq3a.spacer", None, g_empty),
    MonoGlyphSpec("eq3b.spacer", None, g_empty),
    MonoGlyphSpec("neq3a.spacer", None, g_empty),
    MonoGlyphSpec("neq3b.spacer", None, g_empty),
    MonoGlyphSpec("bi3a.spacer", None, g_empty),
    MonoGlyphSpec("bi3b.spacer", None, g_empty),
    MonoGlyphSpec("dot3a.spacer", None, g_empty),
    MonoGlyphSpec("dot3b.spacer", None, g_empty),
    # 2-cell ligatures (12)
    MonoGlyphSpec("hyphen_greater.liga", None, g_liga_arrow_right),
    MonoGlyphSpec("less_hyphen.liga", None, g_liga_arrow_left),
    MonoGlyphSpec("equal_greater.liga", None, g_liga_fat_arrow),
    MonoGlyphSpec("exclam_equal.liga", None, g_liga_not_equal),
    MonoGlyphSpec("equal_equal.liga", None, g_liga_equal_equal),
    MonoGlyphSpec("less_equal.liga", None, g_liga_less_equal),
    MonoGlyphSpec("greater_equal.liga", None, g_liga_greater_equal),
    MonoGlyphSpec("colon_colon.liga", None, g_liga_colon_colon),
    MonoGlyphSpec("amp_amp.liga", None, g_liga_amp_amp),
    MonoGlyphSpec("bar_bar.liga", None, g_liga_bar_bar),
    MonoGlyphSpec("period_period.liga", None, g_liga_dot_dot),
    MonoGlyphSpec("slash_slash.liga", None, g_liga_slash_slash),
    # 3-cell ligatures (4)
    MonoGlyphSpec("equal_equal_equal.liga", None, g_liga_eq_eq_eq),
    MonoGlyphSpec("exclam_equal_equal.liga", None, g_liga_neq_strict),
    MonoGlyphSpec("less_hyphen_greater.liga", None, g_liga_bidir_arrow),
    MonoGlyphSpec("period_period_period.liga", None, g_liga_ellipsis),
)
