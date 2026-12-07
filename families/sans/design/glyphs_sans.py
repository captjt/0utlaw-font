"""Humanist editorial & UI glyph builders for Outlaw Sans (v0.1.0).

Covers full printable ASCII (U+0020–U+007E) plus editorial typography
(`–`, `—`, `·`, `‘`, `’`, `“`, `”`, `…`) and `zero.slash` (`zero` / `ss01`).
Every glyph is 100% interpolation-compatible across Light (300), Regular (400),
and ExtraBold (800).
"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from metrics import (
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    OVERSHOOT,
    X_HEIGHT,
    SansMaster,
)

# Load shared proven Bezier primitives cleanly without module-name collision
_MONO_PRIM = Path(__file__).resolve().parents[2] / "mono" / "design" / "primitives.py"
_spec = importlib.util.spec_from_file_location("_outlaw_shared_primitives", _MONO_PRIM)
assert _spec is not None and _spec.loader is not None
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

_round_pt = _p._round_pt
draw_bottom_left_hook = _p.draw_bottom_left_hook
draw_bottom_right_hook = _p.draw_bottom_right_hook
draw_brace = _p.draw_brace
draw_c_arc = _p.draw_c_arc
draw_chevron = _p.draw_chevron
draw_d_bowl = _p.draw_d_bowl
draw_diag_bar = _p.draw_diag_bar
draw_e_glyph = _p.draw_e_glyph
draw_hook_arch = _p.draw_hook_arch
draw_oval = _p.draw_oval
draw_paren = _p.draw_paren
draw_poly = _p.draw_poly
draw_rect = _p.draw_rect
draw_ring = _p.draw_ring
draw_s_curve = _p.draw_s_curve
draw_tilde = _p.draw_tilde
draw_top_left_arch = _p.draw_top_left_arch
draw_u_arch = _p.draw_u_arch

GlyphFn = Callable[[object, SansMaster], float]


@dataclass(frozen=True)
class SansGlyphSpec:
    name: str
    unicode: int | None
    builder: GlyphFn


def _w(base: float, m: SansMaster) -> float:
    return round(base * m.width_scale)


def _curved_top_entry_arch(
    pen,
    lx: float,
    rx: float,
    arch_bot: float,
    y_top: float,
    entry_drop: float,
    sx: float,
    sy: float,
    *,
    crown_shift: float = 0.0,
) -> None:
    """Clean curved upper arch with gentle downward left entry (used for `2` and `a`)."""
    cx = (lx + rx) * 0.5 + crown_shift
    y_entry = y_top - entry_drop
    ix1 = rx - sx
    iy_top = y_top - sy
    pen.moveTo(_round_pt(rx, arch_bot))
    pen.curveTo(
        _round_pt(rx, y_top - (y_top - arch_bot) * 0.15),
        _round_pt(cx + (rx - cx) * 0.62, y_top),
        _round_pt(cx, y_top),
    )
    pen.curveTo(
        _round_pt(cx - (cx - lx) * 0.62, y_top),
        _round_pt(lx, y_top - entry_drop * 0.22),
        _round_pt(lx, y_entry),
    )
    pen.lineTo(_round_pt(lx + sx * 0.92, y_entry - 4))
    pen.curveTo(
        _round_pt(lx + sx * 0.92, iy_top - entry_drop * 0.10),
        _round_pt(cx - (cx - lx) * 0.40, iy_top),
        _round_pt(cx, iy_top),
    )
    pen.curveTo(
        _round_pt(cx + (ix1 - cx) * 0.56, iy_top),
        _round_pt(ix1, iy_top - (iy_top - arch_bot) * 0.22),
        _round_pt(ix1, arch_bot),
    )
    pen.closePath()


# =============================================================================
# Control / Space
# =============================================================================


def g_notdef(pen, m: SansMaster) -> float:
    w = 560.0
    pad = 55.0
    t = 48.0
    draw_rect(pen, pad, 0, w - pad, CAP_HEIGHT)
    draw_rect(pen, pad + t, t, w - pad - t, CAP_HEIGHT - t, cw=True)
    return w


def g_space(pen, m: SansMaster) -> float:
    return _w(255, m)


# =============================================================================
# Numerals 0–9 (Editorial Unslashed Default + `zero.slash` via `zero`/`ss01`)
# =============================================================================


def g_zero(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lsb = m.lsb - 8
    draw_ring(pen, lsb, -OVERSHOOT, w - lsb, CAP_HEIGHT + OVERSHOOT, m.stem * 0.95, m.bar * 0.98, kappa=m.kappa)
    return w


def g_zero_slash(pen, m: SansMaster) -> float:
    """Outlaw slashed zero alternate (`zero` / `ss01`) for `0utlaw` in Sans."""
    w = g_zero(pen, m)
    lsb = m.lsb - 8
    draw_diag_bar(
        pen,
        lsb + m.stem * 0.72,
        m.bar * 0.85,
        w - lsb - m.stem * 0.72,
        CAP_HEIGHT - m.bar * 0.85,
        m.slash_w,
        horizontal_ends=False,
    )
    return w


def g_one(pen, m: SansMaster) -> float:
    w = _w(440, m)
    cx = w * 0.57
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, CAP_HEIGHT)
    draw_diag_bar(
        pen,
        m.lsb + 24,
        CAP_HEIGHT - 135,
        cx - m.stem * 0.14,
        CAP_HEIGHT,
        m.bar * 0.94,
        horizontal_ends=True,
    )
    return w


def g_two(pen, m: SansMaster) -> float:
    w = _w(570, m)
    lsb = m.lsb + 4
    rx = w - lsb
    arch_bot = CAP_HEIGHT * 0.50
    _curved_top_entry_arch(pen, lsb + 10, rx, arch_bot, CAP_HEIGHT + OVERSHOOT, 150.0, m.stem * 0.94, m.bar * 0.94)
    draw_diag_bar(
        pen,
        lsb + m.stem * 0.56,
        m.bar * 0.45,
        rx - m.stem * 0.47,
        arch_bot + m.bar * 0.38,
        m.stem * 0.94,
        horizontal_ends=True,
    )
    draw_rect(pen, lsb, 0, rx, m.bar * 1.02)
    return w


def g_three(pen, m: SansMaster) -> float:
    w = _w(570, m)
    lsb = m.lsb + 4
    rx = w - lsb
    mid = CAP_HEIGHT * 0.53
    draw_c_arc(
        pen,
        lsb + 14,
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
        lsb,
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
    draw_rect(pen, w * 0.41, mid - m.bar * 0.42, rx - m.stem * 0.65, mid + m.bar * 0.42)
    return w


def g_four(pen, m: SansMaster) -> float:
    w = _w(585, m)
    lsb = m.lsb
    rx = w - lsb
    sx = w * 0.66
    bar_y = CAP_HEIGHT * 0.27
    draw_rect(pen, sx - m.stem * 0.5, 0, sx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lsb, bar_y, rx, bar_y + m.bar)
    draw_diag_bar(pen, lsb + m.stem * 0.44, bar_y + m.bar * 0.5, sx - m.stem * 0.05, CAP_HEIGHT, m.stem * 0.88)
    return w


def g_five(pen, m: SansMaster) -> float:
    w = _w(570, m)
    lsb = m.lsb + 6
    rx = w - lsb
    mid = CAP_HEIGHT * 0.57
    draw_rect(pen, lsb + 14, CAP_HEIGHT - m.bar * 1.02, rx - 14, CAP_HEIGHT)
    draw_rect(pen, lsb + 14, mid - m.bar * 0.30, lsb + 14 + m.stem * 0.90, CAP_HEIGHT)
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
        gap_bot=0.28,
        kappa=m.kappa,
    )
    return w


def g_six(pen, m: SansMaster) -> float:
    w = _w(580, m)
    lsb = m.lsb + 4
    rx = w - lsb
    bowl_top = CAP_HEIGHT * 0.60
    draw_ring(pen, lsb, -OVERSHOOT, rx, bowl_top, m.stem * 0.94, m.bar * 0.94, kappa=m.kappa)
    draw_hook_arch(pen, lsb, bowl_top * 0.42, rx - 18, CAP_HEIGHT + OVERSHOOT, m.stem * 0.94, m.bar * 0.96, kappa=m.kappa)
    return w


def g_seven(pen, m: SansMaster) -> float:
    w = _w(545, m)
    lsb = m.lsb + 4
    rx = w - lsb
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 1.04, rx, CAP_HEIGHT)
    draw_diag_bar(pen, lsb + (rx - lsb) * 0.26, 0, rx - m.stem * 0.50, CAP_HEIGHT - m.bar * 0.35, m.stem * 0.96)
    return w


def g_eight(pen, m: SansMaster) -> float:
    w = _w(580, m)
    lsb = m.lsb + 4
    rx = w - lsb
    mid = CAP_HEIGHT * 0.52
    draw_ring(pen, lsb + 18, mid - m.bar * 0.44, rx - 18, CAP_HEIGHT + OVERSHOOT, m.stem * 0.90, m.bar * 0.92, kappa=m.kappa)
    draw_ring(pen, lsb, -OVERSHOOT, rx, mid + m.bar * 0.44, m.stem * 0.95, m.bar * 0.96, kappa=m.kappa)
    return w


def g_nine(pen, m: SansMaster) -> float:
    w = _w(580, m)
    lsb = m.lsb + 4
    rx = w - lsb
    bowl_bot = CAP_HEIGHT * 0.40
    draw_ring(pen, lsb, bowl_bot, rx, CAP_HEIGHT + OVERSHOOT, m.stem * 0.94, m.bar * 0.94, kappa=m.kappa)
    draw_bottom_left_hook(pen, lsb + 18, -OVERSHOOT, rx, CAP_HEIGHT * 0.64, m.stem * 0.94, m.bar * 0.96, kappa=m.kappa)
    return w


# =============================================================================
# Uppercase A–Z (Clean Neo-Humanist Proportions)
# =============================================================================


def g_A(pen, m: SansMaster) -> float:
    w = _w(660, m)
    cx = w * 0.5
    lx = m.lsb + m.stem * 0.45
    rx = w - lx
    draw_diag_bar(pen, lx, 0, cx - m.stem * 0.14, CAP_HEIGHT, m.stem * 0.94)
    draw_diag_bar(pen, rx, 0, cx + m.stem * 0.14, CAP_HEIGHT, m.stem * 0.96)
    draw_rect(pen, cx - m.stem * 0.54, CAP_HEIGHT - m.bar * 0.90, cx + m.stem * 0.54, CAP_HEIGHT)
    bar_y = CAP_HEIGHT * 0.27
    t = bar_y / CAP_HEIGHT
    draw_rect(pen, lx + (cx - lx) * t, bar_y, rx - (rx - cx) * t, bar_y + m.bar * 0.92)
    return w


def g_B(pen, m: SansMaster) -> float:
    w = _w(630, m)
    lx = m.lsb + 12
    rx = w - m.lsb
    mid = CAP_HEIGHT * 0.52
    draw_d_bowl(pen, lx, mid - m.bar * 0.44, rx - 20, CAP_HEIGHT, m.stem, m.bar * 0.94, kappa=m.kappa)
    draw_d_bowl(pen, lx, 0, rx, mid + m.bar * 0.44, m.stem, m.bar, kappa=m.kappa)
    return w


def g_C(pen, m: SansMaster) -> float:
    w = _w(620, m)
    lsb = m.lsb - 8
    rx = w - lsb
    draw_c_arc(pen, lsb, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.stem, m.bar, open_right=True, gap_top=0.26, gap_bot=0.26, kappa=m.kappa)
    return w


def g_D(pen, m: SansMaster) -> float:
    w = _w(675, m)
    lx = m.lsb + 12
    rx = w - m.lsb
    draw_d_bowl(pen, lx, 0, rx, CAP_HEIGHT, m.stem, m.bar, kappa=m.kappa)
    return w


def g_E(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lx = m.lsb + 12
    rx = w - m.lsb - 4
    mid = CAP_HEIGHT * 0.52
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar, rx, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.46, rx - 42, mid + m.bar * 0.46)
    draw_rect(pen, lx, 0, rx, m.bar)
    return w


def g_F(pen, m: SansMaster) -> float:
    w = _w(545, m)
    lx = m.lsb + 12
    rx = w - m.lsb - 4
    mid = CAP_HEIGHT * 0.50
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, lx, CAP_HEIGHT - m.bar, rx, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.46, rx - 48, mid + m.bar * 0.46)
    return w


def g_G(pen, m: SansMaster) -> float:
    w = _w(665, m)
    lsb = m.lsb - 8
    rx = w - m.lsb - 4
    draw_c_arc(pen, lsb, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.stem, m.bar, open_right=True, gap_top=0.27, gap_bot=0.22, kappa=m.kappa)
    spur_top = CAP_HEIGHT * 0.45
    # Grounded editorial G spur descending cleanly to baseline
    draw_rect(pen, rx - m.stem * 0.96, 0, rx, spur_top)
    draw_rect(pen, w * 0.52, spur_top - m.bar, rx, spur_top)
    return w


def g_H(pen, m: SansMaster) -> float:
    w = _w(685, m)
    lx = m.lsb + 12
    rx = w - lx
    mid = CAP_HEIGHT * 0.52
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem, 0, rx, CAP_HEIGHT)
    draw_rect(pen, lx, mid - m.bar * 0.48, rx, mid + m.bar * 0.48)
    return w


def g_I(pen, m: SansMaster) -> float:
    w = _w(275, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, CAP_HEIGHT)
    return w


def g_J(pen, m: SansMaster) -> float:
    w = _w(475, m)
    lx = m.lsb + 6
    rx = w - m.lsb - 10
    draw_bottom_left_hook(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT * 0.42, m.stem, m.bar, kappa=m.kappa)
    draw_rect(pen, rx - m.stem, CAP_HEIGHT * 0.34, rx, CAP_HEIGHT)
    return w


def g_K(pen, m: SansMaster) -> float:
    w = _w(635, m)
    lx = m.lsb + 12
    rx = w - m.lsb - 4
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.65, CAP_HEIGHT * 0.35, rx - m.stem * 0.45, CAP_HEIGHT, m.stem * 0.94)
    draw_diag_bar(pen, lx + m.stem * 1.15, CAP_HEIGHT * 0.52, rx - m.stem * 0.40, 0, m.stem * 0.98)
    return w


def g_L(pen, m: SansMaster) -> float:
    w = _w(540, m)
    lx = m.lsb + 12
    rx = w - m.lsb - 4
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_rect(pen, lx, 0, rx, m.bar * 1.02)
    return w


def g_M(pen, m: SansMaster) -> float:
    w = _w(820, m)
    cx = w * 0.5
    lx = m.lsb + 12
    rx = w - lx
    draw_rect(pen, lx, 0, lx + m.stem * 0.92, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.92, 0, rx, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.54, CAP_HEIGHT, cx - m.stem * 0.12, CAP_HEIGHT * 0.15, m.stem * 0.84)
    draw_diag_bar(pen, rx - m.stem * 0.54, CAP_HEIGHT, cx + m.stem * 0.12, CAP_HEIGHT * 0.15, m.stem * 0.84)
    return w


def g_N(pen, m: SansMaster) -> float:
    w = _w(695, m)
    lx = m.lsb + 12
    rx = w - lx
    draw_rect(pen, lx, 0, lx + m.stem * 0.95, CAP_HEIGHT)
    draw_rect(pen, rx - m.stem * 0.95, 0, rx, CAP_HEIGHT)
    draw_diag_bar(pen, lx + m.stem * 0.52, CAP_HEIGHT, rx - m.stem * 0.52, 0, m.stem * 0.92)
    return w


def g_O(pen, m: SansMaster) -> float:
    w = _w(690, m)
    lsb = m.lsb - 8
    draw_ring(pen, lsb, -OVERSHOOT, w - lsb, CAP_HEIGHT + OVERSHOOT, m.stem, m.bar, kappa=m.kappa)
    return w


def g_P(pen, m: SansMaster) -> float:
    w = _w(605, m)
    lx = m.lsb + 12
    rx = w - m.lsb
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_d_bowl(pen, lx, CAP_HEIGHT * 0.42, rx, CAP_HEIGHT, m.stem, m.bar * 0.96, kappa=m.kappa)
    return w


def g_Q(pen, m: SansMaster) -> float:
    w = g_O(pen, m)
    draw_diag_bar(pen, w * 0.54, CAP_HEIGHT * 0.24, w * 0.90, -88, m.stem * 0.86)
    return w


def g_R(pen, m: SansMaster) -> float:
    w = _w(635, m)
    lx = m.lsb + 12
    rx = w - m.lsb - 8
    bowl_bot = CAP_HEIGHT * 0.44
    draw_rect(pen, lx, 0, lx + m.stem, CAP_HEIGHT)
    draw_d_bowl(pen, lx, bowl_bot, rx - 8, CAP_HEIGHT, m.stem, m.bar * 0.96, kappa=m.kappa)
    draw_diag_bar(pen, lx + (rx - lx) * 0.54, bowl_bot + m.bar * 0.4, rx - m.stem * 0.42, 0, m.stem * 0.96)
    return w


def g_S(pen, m: SansMaster) -> float:
    w = _w(595, m)
    lsb = m.lsb + 6
    draw_s_curve(pen, lsb, -OVERSHOOT, w - lsb, CAP_HEIGHT + OVERSHOOT, m.stem * 0.94, m.bar * 0.96, kappa=m.kappa)
    return w


def g_T(pen, m: SansMaster) -> float:
    w = _w(595, m)
    cx = w * 0.5
    lsb = m.lsb - 4
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, CAP_HEIGHT)
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 1.02, w - lsb, CAP_HEIGHT)
    return w


def g_U(pen, m: SansMaster) -> float:
    w = _w(680, m)
    lx = m.lsb + 12
    rx = w - lx
    draw_u_arch(pen, lx, -OVERSHOOT, rx, CAP_HEIGHT, m.stem, m.bar, arch_top=False, kappa=m.kappa)
    return w


def g_V(pen, m: SansMaster) -> float:
    w = _w(645, m)
    cx = w * 0.5
    lx = m.lsb + m.stem * 0.45
    rx = w - lx
    draw_diag_bar(pen, lx, CAP_HEIGHT, cx - m.stem * 0.14, 0, m.stem * 0.96)
    draw_diag_bar(pen, rx, CAP_HEIGHT, cx + m.stem * 0.14, 0, m.stem * 0.92)
    draw_rect(pen, cx - m.stem * 0.54, 0, cx + m.stem * 0.54, m.bar * 0.84)
    return w


def g_W(pen, m: SansMaster) -> float:
    w = _w(915, m)
    cx = w * 0.5
    lx = m.lsb + m.stem * 0.42
    rx = w - lx
    q1 = lx + (cx - lx) * 0.56
    q3 = rx - (rx - cx) * 0.56
    draw_diag_bar(pen, lx, CAP_HEIGHT, q1, 0, m.stem * 0.86)
    draw_diag_bar(pen, q1, 0, cx, CAP_HEIGHT * 0.82, m.stem * 0.78)
    draw_diag_bar(pen, cx, CAP_HEIGHT * 0.82, q3, 0, m.stem * 0.80)
    draw_diag_bar(pen, q3, 0, rx, CAP_HEIGHT, m.stem * 0.84)
    draw_rect(pen, q1 - m.stem * 0.40, 0, q1 + m.stem * 0.40, m.bar * 0.76)
    draw_rect(pen, q3 - m.stem * 0.40, 0, q3 + m.stem * 0.40, m.bar * 0.76)
    return w


def g_X(pen, m: SansMaster) -> float:
    w = _w(640, m)
    lx = m.lsb + m.stem * 0.48
    rx = w - lx
    draw_diag_bar(pen, lx, CAP_HEIGHT, rx, 0, m.stem * 0.96)
    draw_diag_bar(pen, rx, CAP_HEIGHT, lx, 0, m.stem * 0.92)
    return w


def g_Y(pen, m: SansMaster) -> float:
    w = _w(620, m)
    cx = w * 0.5
    lx = m.lsb + m.stem * 0.45
    rx = w - lx
    fork = CAP_HEIGHT * 0.42
    draw_rect(pen, cx - m.stem * 0.5, 0, cx + m.stem * 0.5, fork + m.bar * 0.45)
    draw_diag_bar(pen, lx, CAP_HEIGHT, cx - m.stem * 0.14, fork, m.stem * 0.94)
    draw_diag_bar(pen, rx, CAP_HEIGHT, cx + m.stem * 0.14, fork, m.stem * 0.90)
    return w


def g_Z(pen, m: SansMaster) -> float:
    w = _w(595, m)
    lsb = m.lsb + 4
    rx = w - lsb
    draw_rect(pen, lsb, CAP_HEIGHT - m.bar * 1.02, rx, CAP_HEIGHT)
    draw_rect(pen, lsb, 0, rx, m.bar * 1.02)
    draw_diag_bar(pen, lsb + m.stem * 0.52, m.bar * 0.4, rx - m.stem * 0.52, CAP_HEIGHT - m.bar * 0.4, m.stem * 0.98)
    return w


# =============================================================================
# Lowercase a–z (Proportional Editorial Rhythm)
# =============================================================================


def g_a(pen, m: SansMaster) -> float:
    w = _w(540, m)
    lsb = m.lsb - 4
    rx = w - m.lsb - 10
    _curved_top_entry_arch(
        pen,
        lsb + 14,
        rx,
        X_HEIGHT * 0.48,
        X_HEIGHT + OVERSHOOT,
        84.0,
        m.lc_stem * 0.94,
        m.lc_bar * 0.92,
        crown_shift=8.0,
    )
    draw_rect(pen, rx - m.lc_stem, 0, rx, X_HEIGHT * 0.68)
    draw_d_bowl(pen, lsb, -OVERSHOOT, rx, X_HEIGHT * 0.61, m.lc_stem * 0.90, m.lc_bar * 0.88, kappa=m.kappa, flat_left=False)
    return w


def g_b(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lx = m.lsb + 10
    rx = w - m.lsb + 6
    draw_rect(pen, lx, 0, lx + m.lc_stem, ASCENDER)
    draw_ring(pen, lx + m.lc_stem * 0.12, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa)
    return w


def g_c(pen, m: SansMaster) -> float:
    w = _w(510, m)
    lsb = m.lsb - 8
    rx = w - lsb
    draw_c_arc(pen, lsb, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.94, m.lc_bar * 0.94, open_right=True, gap_top=0.30, gap_bot=0.28, kappa=m.kappa)
    return w


def g_d(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lsb = m.lsb - 6
    rx = w - m.lsb - 10
    draw_rect(pen, rx - m.lc_stem, 0, rx, ASCENDER)
    draw_ring(pen, lsb, -OVERSHOOT, rx - m.lc_stem * 0.12, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa)
    return w


def g_e(pen, m: SansMaster) -> float:
    w = _w(540, m)
    lsb = m.lsb - 8
    rx = w - lsb
    draw_e_glyph(pen, lsb, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa, bar_ratio=0.415)
    return w


def g_f(pen, m: SansMaster) -> float:
    w = _w(360, m)
    x0 = w * 0.37 - m.lc_stem * 0.35
    rx = w - m.lsb * 0.65
    draw_rect(pen, x0, 0, x0 + m.lc_stem, ASCENDER - 130)
    draw_hook_arch(pen, x0, ASCENDER - 225, rx + 8, ASCENDER + OVERSHOOT * 0.5, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)
    draw_rect(pen, m.lsb * 0.55, X_HEIGHT - m.lc_bar, rx, X_HEIGHT)
    return w


def g_g(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lsb = m.lsb - 6
    rx = w - m.lsb - 10
    draw_ring(pen, lsb, -OVERSHOOT, rx - m.lc_stem * 0.10, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa)
    draw_rect(pen, rx - m.lc_stem, -40, rx, X_HEIGHT)
    draw_bottom_left_hook(pen, lsb + 22, DESCENDER - OVERSHOOT, rx, 72, m.lc_stem * 0.94, m.lc_bar * 0.92, kappa=m.kappa)
    return w


def g_h(pen, m: SansMaster) -> float:
    w = _w(570, m)
    lx = m.lsb + 10
    rx = w - lx
    draw_rect(pen, lx, 0, lx + m.lc_stem, ASCENDER)
    draw_u_arch(pen, lx, 0, rx, X_HEIGHT + OVERSHOOT, m.lc_stem, m.lc_bar, arch_top=True, kappa=m.kappa)
    return w


def g_i(pen, m: SansMaster) -> float:
    w = _w(245, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.lc_stem * 0.5, 0, cx + m.lc_stem * 0.5, X_HEIGHT)
    r = m.lc_stem * 0.60
    dot_cy = X_HEIGHT + (ASCENDER - X_HEIGHT) * 0.55
    draw_oval(pen, cx - r, dot_cy - r, cx + r, dot_cy + r, kappa=0.60)
    return w


def g_j(pen, m: SansMaster) -> float:
    w = _w(265, m)
    cx = w * 0.58
    draw_rect(pen, cx - m.lc_stem * 0.5, -20, cx + m.lc_stem * 0.5, X_HEIGHT)
    draw_bottom_left_hook(pen, cx - m.lc_stem * 1.95, DESCENDER - OVERSHOOT, cx + m.lc_stem * 0.5, 70, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)
    r = m.lc_stem * 0.60
    dot_cy = X_HEIGHT + (ASCENDER - X_HEIGHT) * 0.55
    draw_oval(pen, cx - r, dot_cy - r, cx + r, dot_cy + r, kappa=0.60)
    return w


def g_k(pen, m: SansMaster) -> float:
    w = _w(535, m)
    lx = m.lsb + 10
    rx = w - m.lsb
    draw_rect(pen, lx, 0, lx + m.lc_stem, ASCENDER)
    draw_diag_bar(pen, lx + m.lc_stem * 0.60, X_HEIGHT * 0.30, rx - m.lc_stem * 0.42, X_HEIGHT, m.lc_stem * 0.86)
    draw_diag_bar(pen, lx + m.lc_stem * 1.12, X_HEIGHT * 0.50, rx - m.lc_stem * 0.36, 0, m.lc_stem * 0.94)
    return w


def g_l(pen, m: SansMaster) -> float:
    """Clean editorial lowercase `l` with compact humanist bottom-right foot curve."""
    w = _w(275, m)
    x0 = w * 0.38 - m.lc_stem * 0.36
    rx = w - m.lsb * 0.72
    draw_rect(pen, x0, 160, x0 + m.lc_stem, ASCENDER)
    draw_bottom_right_hook(pen, x0, -OVERSHOOT, rx, 180, m.lc_stem, m.lc_bar * 0.92, kappa=m.kappa)
    return w


def g_m(pen, m: SansMaster) -> float:
    w = _w(850, m)
    lx = m.lsb + 10
    rx = w - lx
    cx = w * 0.5
    st = m.lc_stem * 0.94
    draw_rect(pen, lx, 0, lx + st, X_HEIGHT)
    draw_u_arch(pen, lx, 0, cx + st * 0.5, X_HEIGHT + OVERSHOOT, st, m.lc_bar * 0.94, arch_top=True, kappa=m.kappa)
    draw_u_arch(pen, cx - st * 0.5, 0, rx, X_HEIGHT + OVERSHOOT, st, m.lc_bar * 0.94, arch_top=True, kappa=m.kappa)
    return w


def g_n(pen, m: SansMaster) -> float:
    w = _w(570, m)
    lx = m.lsb + 10
    rx = w - lx
    draw_rect(pen, lx, 0, lx + m.lc_stem, X_HEIGHT)
    draw_u_arch(pen, lx, 0, rx, X_HEIGHT + OVERSHOOT, m.lc_stem, m.lc_bar, arch_top=True, kappa=m.kappa)
    return w


def g_o(pen, m: SansMaster) -> float:
    w = _w(555, m)
    lsb = m.lsb - 8
    draw_ring(pen, lsb, -OVERSHOOT, w - lsb, X_HEIGHT + OVERSHOOT, m.lc_stem, m.lc_bar, kappa=m.kappa)
    return w


def g_p(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lx = m.lsb + 10
    rx = w - m.lsb + 6
    draw_rect(pen, lx, DESCENDER, lx + m.lc_stem, X_HEIGHT)
    draw_ring(pen, lx + m.lc_stem * 0.12, -OVERSHOOT, rx, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa)
    return w


def g_q(pen, m: SansMaster) -> float:
    w = _w(575, m)
    lsb = m.lsb - 6
    rx = w - m.lsb - 10
    draw_rect(pen, rx - m.lc_stem, DESCENDER, rx, X_HEIGHT)
    draw_ring(pen, lsb, -OVERSHOOT, rx - m.lc_stem * 0.12, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.90, kappa=m.kappa)
    return w


def g_r(pen, m: SansMaster) -> float:
    w = _w(375, m)
    lx = m.lsb + 10
    rx = w - m.lsb * 0.45
    draw_rect(pen, lx, 0, lx + m.lc_stem, X_HEIGHT)
    draw_hook_arch(pen, lx, X_HEIGHT * 0.42, rx + 10, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.94, m.lc_bar * 0.96, kappa=m.kappa)
    return w


def g_s(pen, m: SansMaster) -> float:
    w = _w(480, m)
    lsb = m.lsb - 4
    draw_s_curve(pen, lsb, -OVERSHOOT, w - lsb, X_HEIGHT + OVERSHOOT, m.lc_stem * 0.92, m.lc_bar * 0.94, kappa=m.kappa)
    return w


def g_t(pen, m: SansMaster) -> float:
    w = _w(380, m)
    x0 = w * 0.36 - m.lc_stem * 0.35
    rx = w - m.lsb * 0.65
    top_y = CAP_HEIGHT * 0.92
    draw_rect(pen, x0, 185, x0 + m.lc_stem, top_y)
    draw_bottom_right_hook(pen, x0, -OVERSHOOT, rx, 205, m.lc_stem, m.lc_bar * 0.94, kappa=m.kappa)
    draw_rect(pen, m.lsb * 0.55, X_HEIGHT - m.lc_bar, rx, X_HEIGHT)
    return w


def g_u(pen, m: SansMaster) -> float:
    w = _w(570, m)
    lx = m.lsb + 10
    rx = w - lx
    draw_u_arch(pen, lx, -OVERSHOOT, rx, X_HEIGHT, m.lc_stem, m.lc_bar, arch_top=False, kappa=m.kappa)
    draw_rect(pen, rx - m.lc_stem, 0, rx, X_HEIGHT)
    return w


def g_v(pen, m: SansMaster) -> float:
    w = _w(535, m)
    cx = w * 0.5
    lx = m.lsb + m.lc_stem * 0.42
    rx = w - lx
    draw_diag_bar(pen, lx, X_HEIGHT, cx - m.lc_stem * 0.14, 0, m.lc_stem * 0.94)
    draw_diag_bar(pen, rx, X_HEIGHT, cx + m.lc_stem * 0.14, 0, m.lc_stem * 0.90)
    draw_rect(pen, cx - m.lc_stem * 0.50, 0, cx + m.lc_stem * 0.50, m.lc_bar * 0.80)
    return w


def g_w(pen, m: SansMaster) -> float:
    w = _w(785, m)
    cx = w * 0.5
    lx = m.lsb + m.lc_stem * 0.40
    rx = w - lx
    q1 = lx + (cx - lx) * 0.56
    q3 = rx - (rx - cx) * 0.56
    draw_diag_bar(pen, lx, X_HEIGHT, q1, 0, m.lc_stem * 0.88)
    draw_diag_bar(pen, q1, 0, cx, X_HEIGHT * 0.82, m.lc_stem * 0.80)
    draw_diag_bar(pen, cx, X_HEIGHT * 0.82, q3, 0, m.lc_stem * 0.82)
    draw_diag_bar(pen, q3, 0, rx, X_HEIGHT, m.lc_stem * 0.84)
    draw_rect(pen, q1 - m.lc_stem * 0.40, 0, q1 + m.lc_stem * 0.40, m.lc_bar * 0.74)
    draw_rect(pen, q3 - m.lc_stem * 0.40, 0, q3 + m.lc_stem * 0.40, m.lc_bar * 0.74)
    return w


def g_x(pen, m: SansMaster) -> float:
    w = _w(530, m)
    lx = m.lsb + m.lc_stem * 0.44
    rx = w - lx
    draw_diag_bar(pen, lx, X_HEIGHT, rx, 0, m.lc_stem * 0.94)
    draw_diag_bar(pen, rx, X_HEIGHT, lx, 0, m.lc_stem * 0.90)
    return w


def g_y(pen, m: SansMaster) -> float:
    w = _w(535, m)
    cx = w * 0.5
    lx = m.lsb + m.lc_stem * 0.42
    rx = w - lx
    draw_diag_bar(pen, lx, X_HEIGHT, cx - m.lc_stem * 0.10, 0, m.lc_stem * 0.92)
    draw_diag_bar(pen, rx, X_HEIGHT, lx + 16, DESCENDER, m.lc_stem * 0.92)
    return w


def g_z(pen, m: SansMaster) -> float:
    w = _w(495, m)
    lsb = m.lsb + 4
    rx = w - lsb
    draw_rect(pen, lsb, X_HEIGHT - m.lc_bar * 1.02, rx, X_HEIGHT)
    draw_rect(pen, lsb, 0, rx, m.lc_bar * 1.02)
    draw_diag_bar(pen, lsb + m.lc_stem * 0.50, m.lc_bar * 0.4, rx - m.lc_stem * 0.50, X_HEIGHT - m.lc_bar * 0.4, m.lc_stem * 0.96)
    return w


# =============================================================================
# Editorial Punctuation, Smart Quotes & Symbols
# =============================================================================


def g_period(pen, m: SansMaster) -> float:
    w = _w(255, m)
    cx = w * 0.5
    r = m.lc_stem * 0.68
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    return w


def g_periodcentered(pen, m: SansMaster) -> float:
    w = _w(280, m)
    cx = w * 0.5
    cy = X_HEIGHT * 0.52
    r = m.lc_stem * 0.62
    draw_oval(pen, cx - r, cy - r, cx + r, cy + r, kappa=0.60)
    return w


def g_ellipsis(pen, m: SansMaster) -> float:
    w = _w(760, m)
    r = m.lc_stem * 0.66
    for cx in (w * 0.18, w * 0.50, w * 0.82):
        draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    return w


def g_comma(pen, m: SansMaster) -> float:
    w = _w(260, m)
    cx = w * 0.52
    r = m.lc_stem * 0.66
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    draw_diag_bar(pen, cx + r * 0.34, r * 0.8, cx - r * 0.72, -140, r * 0.70)
    return w


def g_colon(pen, m: SansMaster) -> float:
    w = _w(270, m)
    cx = w * 0.5
    r = m.lc_stem * 0.66
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    draw_oval(pen, cx - r, X_HEIGHT - r * 2, cx + r, X_HEIGHT, kappa=0.60)
    return w


def g_semicolon(pen, m: SansMaster) -> float:
    w = _w(270, m)
    cx = w * 0.52
    r = m.lc_stem * 0.66
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    draw_diag_bar(pen, cx + r * 0.34, r * 0.8, cx - r * 0.72, -140, r * 0.70)
    draw_oval(pen, cx - r, X_HEIGHT - r * 2, cx + r, X_HEIGHT, kappa=0.60)
    return w


def g_exclam(pen, m: SansMaster) -> float:
    w = _w(285, m)
    cx = w * 0.5
    r = m.lc_stem * 0.66
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    hw_bot = m.stem * 0.36
    hw_top = m.stem * 0.56
    draw_poly(pen, [(cx - hw_bot, r * 2.55), (cx + hw_bot, r * 2.55), (cx + hw_top, CAP_HEIGHT), (cx - hw_top, CAP_HEIGHT)])
    return w


def g_question(pen, m: SansMaster) -> float:
    w = _w(500, m)
    cx = w * 0.5
    lsb = m.lsb + 8
    rx = w - lsb
    r = m.lc_stem * 0.64
    draw_oval(pen, cx - r, -4, cx + r, r * 2 - 4, kappa=0.60)
    draw_c_arc(pen, lsb, CAP_HEIGHT * 0.42, rx, CAP_HEIGHT + OVERSHOOT, m.stem * 0.90, m.bar * 0.92, open_right=False, gap_top=0.26, gap_bot=0.24, kappa=m.kappa)
    draw_rect(pen, cx - m.lc_stem * 0.48, r * 2.55, cx + m.lc_stem * 0.48, CAP_HEIGHT * 0.52)
    return w


def g_hyphen(pen, m: SansMaster) -> float:
    w = _w(360, m)
    cy = X_HEIGHT * 0.52
    draw_rect(pen, m.lsb, cy - m.bar * 0.48, w - m.lsb, cy + m.bar * 0.48)
    return w


def g_endash(pen, m: SansMaster) -> float:
    w = _w(540, m)
    cy = X_HEIGHT * 0.52
    draw_rect(pen, m.lsb * 0.8, cy - m.bar * 0.46, w - m.lsb * 0.8, cy + m.bar * 0.46)
    return w


def g_emdash(pen, m: SansMaster) -> float:
    w = _w(860, m)
    cy = X_HEIGHT * 0.52
    draw_rect(pen, m.lsb * 0.6, cy - m.bar * 0.46, w - m.lsb * 0.6, cy + m.bar * 0.46)
    return w


def g_underscore(pen, m: SansMaster) -> float:
    w = _w(520, m)
    draw_rect(pen, 20, -145, w - 20, -145 + m.bar * 0.92)
    return w


def g_slash(pen, m: SansMaster) -> float:
    w = _w(415, m)
    draw_diag_bar(pen, 62, -95, w - 62, ASCENDER - 20, m.lc_stem * 0.88)
    return w


def g_backslash(pen, m: SansMaster) -> float:
    w = _w(415, m)
    draw_diag_bar(pen, 62, ASCENDER - 20, w - 62, -95, m.lc_stem * 0.88)
    return w


def g_bar(pen, m: SansMaster) -> float:
    w = _w(280, m)
    cx = w * 0.5
    draw_rect(pen, cx - m.lc_stem * 0.46, DESCENDER, cx + m.lc_stem * 0.46, ASCENDER)
    return w


def g_parenleft(pen, m: SansMaster) -> float:
    w = _w(330, m)
    draw_paren(pen, 62, w - 96, -110, ASCENDER - 20, m.lc_stem * 0.86)
    return w


def g_parenright(pen, m: SansMaster) -> float:
    w = _w(330, m)
    draw_paren(pen, w - 62, 96, -110, ASCENDER - 20, m.lc_stem * 0.86)
    return w


def g_bracketleft(pen, m: SansMaster) -> float:
    w = _w(330, m)
    x0, x1 = 68.0, w - 42.0
    draw_rect(pen, x0, -110, x0 + m.lc_stem * 0.90, ASCENDER - 20)
    draw_rect(pen, x0, ASCENDER - 20 - m.lc_bar * 0.90, x1, ASCENDER - 20)
    draw_rect(pen, x0, -110, x1, -110 + m.lc_bar * 0.90)
    return w


def g_bracketright(pen, m: SansMaster) -> float:
    w = _w(330, m)
    x0, x1 = 42.0, w - 68.0
    draw_rect(pen, x1 - m.lc_stem * 0.90, -110, x1, ASCENDER - 20)
    draw_rect(pen, x0, ASCENDER - 20 - m.lc_bar * 0.90, x1, ASCENDER - 20)
    draw_rect(pen, x0, -110, x1, -110 + m.lc_bar * 0.90)
    return w


def g_braceleft(pen, m: SansMaster) -> float:
    w = _w(360, m)
    draw_brace(pen, 46, w - 46, -110, ASCENDER - 20, m.lc_stem * 0.88, m.lc_bar * 0.88)
    return w


def g_braceright(pen, m: SansMaster) -> float:
    w = _w(360, m)
    draw_brace(pen, w - 46, 46, -110, ASCENDER - 20, m.lc_stem * 0.88, m.lc_bar * 0.88)
    return w


def g_less(pen, m: SansMaster) -> float:
    w = _w(520, m)
    draw_chevron(pen, m.lsb + 24, w - m.lsb - 16, 120, CAP_HEIGHT - 120, m.lc_bar * 0.94)
    return w


def g_greater(pen, m: SansMaster) -> float:
    w = _w(520, m)
    draw_chevron(pen, w - m.lsb - 24, m.lsb + 16, 120, CAP_HEIGHT - 120, m.lc_bar * 0.94)
    return w


def g_quotesingle(pen, m: SansMaster) -> float:
    w = _w(220, m)
    cx = w * 0.5
    hw_top = m.lc_stem * 0.52
    hw_bot = m.lc_stem * 0.32
    draw_poly(pen, [(cx - hw_bot, CAP_HEIGHT - 230), (cx + hw_bot, CAP_HEIGHT - 230), (cx + hw_top, CAP_HEIGHT), (cx - hw_top, CAP_HEIGHT)])
    return w


def g_quotedbl(pen, m: SansMaster) -> float:
    w = _w(370, m)
    cx = w * 0.5
    gap = m.lc_stem * 0.68 + 30
    hw_top = m.lc_stem * 0.46
    hw_bot = m.lc_stem * 0.28
    for qx in (cx - gap, cx + gap):
        draw_poly(pen, [(qx - hw_bot, CAP_HEIGHT - 230), (qx + hw_bot, CAP_HEIGHT - 230), (qx + hw_top, CAP_HEIGHT), (qx - hw_top, CAP_HEIGHT)])
    return w


def _draw_smart_quote(pen, cx: float, m: SansMaster, *, open_quote: bool) -> None:
    r = m.lc_stem * 0.60
    if open_quote:
        cy = CAP_HEIGHT - r - 90
        draw_oval(pen, cx - r, cy - r, cx + r, cy + r, kappa=0.60)
        draw_diag_bar(pen, cx - r * 0.34, cy, cx + r * 0.72, CAP_HEIGHT + 16, r * 0.68)
    else:
        cy = CAP_HEIGHT - r - 12
        draw_oval(pen, cx - r, cy - r, cx + r, cy + r, kappa=0.60)
        draw_diag_bar(pen, cx + r * 0.34, cy, cx - r * 0.72, CAP_HEIGHT - 220, r * 0.68)


def g_quoteleft(pen, m: SansMaster) -> float:
    w = _w(245, m)
    _draw_smart_quote(pen, w * 0.50, m, open_quote=True)
    return w


def g_quoteright(pen, m: SansMaster) -> float:
    w = _w(245, m)
    _draw_smart_quote(pen, w * 0.50, m, open_quote=False)
    return w


def g_quotedblleft(pen, m: SansMaster) -> float:
    w = _w(415, m)
    gap = m.lc_stem * 0.72 + 44
    _draw_smart_quote(pen, w * 0.50 - gap * 0.5, m, open_quote=True)
    _draw_smart_quote(pen, w * 0.50 + gap * 0.5, m, open_quote=True)
    return w


def g_quotedblright(pen, m: SansMaster) -> float:
    w = _w(415, m)
    gap = m.lc_stem * 0.72 + 44
    _draw_smart_quote(pen, w * 0.50 - gap * 0.5, m, open_quote=False)
    _draw_smart_quote(pen, w * 0.50 + gap * 0.5, m, open_quote=False)
    return w


def g_grave(pen, m: SansMaster) -> float:
    w = _w(340, m)
    cx = w * 0.5
    hw_top = m.lc_stem * 0.52
    hw_bot = m.lc_stem * 0.28
    draw_poly(pen, [(cx + 52 - hw_bot, CAP_HEIGHT - 155), (cx + 52 + hw_bot, CAP_HEIGHT - 155), (cx - 52 + hw_top, CAP_HEIGHT + 24), (cx - 52 - hw_top, CAP_HEIGHT + 24)])
    return w


def g_asciicircum(pen, m: SansMaster) -> float:
    w = _w(480, m)
    cx = w * 0.5
    draw_diag_bar(pen, m.lsb + 12, CAP_HEIGHT - 220, cx, CAP_HEIGHT, m.lc_bar * 0.90, horizontal_ends=False)
    draw_diag_bar(pen, w - m.lsb - 12, CAP_HEIGHT - 220, cx, CAP_HEIGHT, m.lc_bar * 0.90, horizontal_ends=False)
    return w


def g_asciitilde(pen, m: SansMaster) -> float:
    w = _w(540, m)
    draw_tilde(pen, m.lsb, w - m.lsb, X_HEIGHT * 0.56, amp=66.0, stroke=m.lc_bar * 0.90)
    return w


def g_plus(pen, m: SansMaster) -> float:
    w = _w(540, m)
    cx = w * 0.5
    cy = X_HEIGHT * 0.54
    span = 190.0
    draw_rect(pen, cx - span, cy - m.bar * 0.46, cx + span, cy + m.bar * 0.46)
    draw_rect(pen, cx - m.bar * 0.46, cy - span, cx + m.bar * 0.46, cy + span)
    return w


def g_equal(pen, m: SansMaster) -> float:
    w = _w(540, m)
    cx = w * 0.5
    cy = X_HEIGHT * 0.54
    span = 192.0
    off = 94.0
    draw_rect(pen, cx - span, cy + off - m.bar * 0.45, cx + span, cy + off + m.bar * 0.45)
    draw_rect(pen, cx - span, cy - off - m.bar * 0.45, cx + span, cy - off + m.bar * 0.45)
    return w


def g_numbersign(pen, m: SansMaster) -> float:
    w = _w(620, m)
    draw_diag_bar(pen, 150, 0, 225, CAP_HEIGHT, m.lc_stem * 0.84)
    draw_diag_bar(pen, 395, 0, 470, CAP_HEIGHT, m.lc_stem * 0.84)
    draw_rect(pen, 52, CAP_HEIGHT * 0.63, w - 52, CAP_HEIGHT * 0.63 + m.lc_bar * 0.88)
    draw_rect(pen, 38, CAP_HEIGHT * 0.27, w - 66, CAP_HEIGHT * 0.27 + m.lc_bar * 0.88)
    return w


def g_dollar(pen, m: SansMaster) -> float:
    w = _w(585, m)
    cx = w * 0.5
    lsb = m.lsb + 6
    draw_s_curve(pen, lsb, 16, w - lsb, CAP_HEIGHT - 16, m.stem * 0.88, m.bar * 0.90, kappa=m.kappa)
    draw_rect(pen, cx - m.thin * 0.52, -55, cx + m.thin * 0.52, CAP_HEIGHT + 55)
    return w


def g_percent(pen, m: SansMaster) -> float:
    w = _w(740, m)
    lsb = m.lsb
    rx = w - lsb
    draw_diag_bar(pen, lsb + 96, 0, rx - 96, CAP_HEIGHT, m.lc_stem * 0.84)
    r = 104.0
    draw_ring(pen, lsb, CAP_HEIGHT - r * 2, lsb + r * 2, CAP_HEIGHT, m.thin * 0.92, m.thin * 0.92, kappa=0.60)
    draw_ring(pen, rx - r * 2, 0, rx, r * 2, m.thin * 0.92, m.thin * 0.92, kappa=0.60)
    return w


def g_ampersand(pen, m: SansMaster) -> float:
    w = _w(680, m)
    lsb = m.lsb + 4
    rx_b = w - lsb - 48
    draw_ring(pen, lsb + 54, CAP_HEIGHT * 0.49, rx_b - 28, CAP_HEIGHT + OVERSHOOT, m.stem * 0.80, m.bar * 0.84, kappa=m.kappa)
    draw_ring(pen, lsb, -OVERSHOOT, rx_b, CAP_HEIGHT * 0.55, m.stem * 0.88, m.bar * 0.90, kappa=m.kappa)
    draw_diag_bar(pen, lsb + 120, CAP_HEIGHT * 0.54, w - m.lsb - 10, 0, m.stem * 0.84)
    return w


def g_at(pen, m: SansMaster) -> float:
    w = _w(760, m)
    lsb = m.lsb + 4
    rx = w - lsb
    draw_c_arc(pen, lsb, -OVERSHOOT, rx, CAP_HEIGHT + OVERSHOOT, m.thin * 0.95, m.thin * 0.95, open_right=True, gap_top=0.14, gap_bot=0.22, kappa=m.kappa)
    draw_ring(pen, lsb + 148, 150, rx - 138, CAP_HEIGHT - 150, m.thin * 0.92, m.thin * 0.92, kappa=m.kappa)
    draw_rect(pen, rx - 138 - m.thin * 0.92, 150, rx - 138, CAP_HEIGHT - 150)
    return w


def g_asterisk(pen, m: SansMaster) -> float:
    w = _w(430, m)
    cx = w * 0.5
    cy = CAP_HEIGHT - 165.0
    r = 134.0
    t = m.lc_bar * 0.72
    draw_diag_bar(pen, cx, cy - r, cx, cy + r, t, horizontal_ends=False)
    draw_diag_bar(pen, cx - r * 0.87, cy - r * 0.5, cx + r * 0.87, cy + r * 0.5, t, horizontal_ends=False)
    draw_diag_bar(pen, cx - r * 0.87, cy + r * 0.5, cx + r * 0.87, cy - r * 0.5, t, horizontal_ends=False)
    return w


def g_fi(pen, m: SansMaster) -> float:
    """Standard editorial `fi` ligature (f arch flows cleanly over dotless i)."""
    w = _w(565, m)
    x0 = m.lsb + 72
    ix = w - m.lsb - m.lc_stem - 26
    # f stem + extended top hook bridging gracefully toward i stem (no tittle collision)
    draw_rect(pen, x0, 0, x0 + m.lc_stem, ASCENDER - 130)
    draw_hook_arch(pen, x0, ASCENDER - 225, ix + m.lc_stem * 0.85, ASCENDER + OVERSHOOT * 0.5, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)
    # Crossbar & dotless i stem
    draw_rect(pen, m.lsb * 0.55, X_HEIGHT - m.lc_bar, ix + m.lc_stem, X_HEIGHT)
    draw_rect(pen, ix, 0, ix + m.lc_stem, X_HEIGHT)
    return w


def g_fl(pen, m: SansMaster) -> float:
    """Standard editorial `fl` ligature (harmonious twin ascenders)."""
    w = _w(585, m)
    x0 = m.lsb + 72
    lx = w - m.lsb - m.lc_stem - 42
    rx = w - m.lsb * 0.72
    # f stem + compact top hook stopping cleanly before l ascender
    draw_rect(pen, x0, 0, x0 + m.lc_stem, ASCENDER - 130)
    draw_hook_arch(pen, x0, ASCENDER - 225, lx - 14, ASCENDER + OVERSHOOT * 0.5, m.lc_stem * 0.94, m.lc_bar * 0.94, kappa=m.kappa)
    draw_rect(pen, m.lsb * 0.55, X_HEIGHT - m.lc_bar, lx + m.lc_stem * 0.4, X_HEIGHT)
    # l stem with compact humanist foot
    draw_rect(pen, lx, 160, lx + m.lc_stem, ASCENDER)
    draw_bottom_right_hook(pen, lx, -OVERSHOOT, rx, 180, m.lc_stem, m.lc_bar * 0.92, kappa=m.kappa)
    return w


# =============================================================================
# Registry & Editorial Kerning Table
# =============================================================================

SANS_GLYPH_SPECS: tuple[SansGlyphSpec, ...] = (
    SansGlyphSpec(".notdef", None, g_notdef),
    SansGlyphSpec("space", 0x0020, g_space),
    # Numerals
    SansGlyphSpec("zero", 0x0030, g_zero),
    SansGlyphSpec("zero.slash", None, g_zero_slash),
    SansGlyphSpec("one", 0x0031, g_one),
    SansGlyphSpec("two", 0x0032, g_two),
    SansGlyphSpec("three", 0x0033, g_three),
    SansGlyphSpec("four", 0x0034, g_four),
    SansGlyphSpec("five", 0x0035, g_five),
    SansGlyphSpec("six", 0x0036, g_six),
    SansGlyphSpec("seven", 0x0037, g_seven),
    SansGlyphSpec("eight", 0x0038, g_eight),
    SansGlyphSpec("nine", 0x0039, g_nine),
    # Uppercase A–Z
    SansGlyphSpec("A", 0x0041, g_A),
    SansGlyphSpec("B", 0x0042, g_B),
    SansGlyphSpec("C", 0x0043, g_C),
    SansGlyphSpec("D", 0x0044, g_D),
    SansGlyphSpec("E", 0x0045, g_E),
    SansGlyphSpec("F", 0x0046, g_F),
    SansGlyphSpec("G", 0x0047, g_G),
    SansGlyphSpec("H", 0x0048, g_H),
    SansGlyphSpec("I", 0x0049, g_I),
    SansGlyphSpec("J", 0x004A, g_J),
    SansGlyphSpec("K", 0x004B, g_K),
    SansGlyphSpec("L", 0x004C, g_L),
    SansGlyphSpec("M", 0x004D, g_M),
    SansGlyphSpec("N", 0x004E, g_N),
    SansGlyphSpec("O", 0x004F, g_O),
    SansGlyphSpec("P", 0x0050, g_P),
    SansGlyphSpec("Q", 0x0051, g_Q),
    SansGlyphSpec("R", 0x0052, g_R),
    SansGlyphSpec("S", 0x0053, g_S),
    SansGlyphSpec("T", 0x0054, g_T),
    SansGlyphSpec("U", 0x0055, g_U),
    SansGlyphSpec("V", 0x0056, g_V),
    SansGlyphSpec("W", 0x0057, g_W),
    SansGlyphSpec("X", 0x0058, g_X),
    SansGlyphSpec("Y", 0x0059, g_Y),
    SansGlyphSpec("Z", 0x005A, g_Z),
    # Lowercase a–z
    SansGlyphSpec("a", 0x0061, g_a),
    SansGlyphSpec("b", 0x0062, g_b),
    SansGlyphSpec("c", 0x0063, g_c),
    SansGlyphSpec("d", 0x0064, g_d),
    SansGlyphSpec("e", 0x0065, g_e),
    SansGlyphSpec("f", 0x0066, g_f),
    SansGlyphSpec("g", 0x0067, g_g),
    SansGlyphSpec("h", 0x0068, g_h),
    SansGlyphSpec("i", 0x0069, g_i),
    SansGlyphSpec("j", 0x006A, g_j),
    SansGlyphSpec("k", 0x006B, g_k),
    SansGlyphSpec("l", 0x006C, g_l),
    SansGlyphSpec("m", 0x006D, g_m),
    SansGlyphSpec("n", 0x006E, g_n),
    SansGlyphSpec("o", 0x006F, g_o),
    SansGlyphSpec("p", 0x0070, g_p),
    SansGlyphSpec("q", 0x0071, g_q),
    SansGlyphSpec("r", 0x0072, g_r),
    SansGlyphSpec("s", 0x0073, g_s),
    SansGlyphSpec("t", 0x0074, g_t),
    SansGlyphSpec("u", 0x0075, g_u),
    SansGlyphSpec("v", 0x0076, g_v),
    SansGlyphSpec("w", 0x0077, g_w),
    SansGlyphSpec("x", 0x0078, g_x),
    SansGlyphSpec("y", 0x0079, g_y),
    SansGlyphSpec("z", 0x007A, g_z),
    # Punctuation, smart quotes & symbols
    SansGlyphSpec("period", 0x002E, g_period),
    SansGlyphSpec("periodcentered", 0x00B7, g_periodcentered),
    SansGlyphSpec("ellipsis", 0x2026, g_ellipsis),
    SansGlyphSpec("comma", 0x002C, g_comma),
    SansGlyphSpec("colon", 0x003A, g_colon),
    SansGlyphSpec("semicolon", 0x003B, g_semicolon),
    SansGlyphSpec("exclam", 0x0021, g_exclam),
    SansGlyphSpec("question", 0x003F, g_question),
    SansGlyphSpec("hyphen", 0x002D, g_hyphen),
    SansGlyphSpec("endash", 0x2013, g_endash),
    SansGlyphSpec("emdash", 0x2014, g_emdash),
    SansGlyphSpec("underscore", 0x005F, g_underscore),
    SansGlyphSpec("slash", 0x002F, g_slash),
    SansGlyphSpec("backslash", 0x005C, g_backslash),
    SansGlyphSpec("bar", 0x007C, g_bar),
    SansGlyphSpec("parenleft", 0x0028, g_parenleft),
    SansGlyphSpec("parenright", 0x0029, g_parenright),
    SansGlyphSpec("bracketleft", 0x005B, g_bracketleft),
    SansGlyphSpec("bracketright", 0x005D, g_bracketright),
    SansGlyphSpec("braceleft", 0x007B, g_braceleft),
    SansGlyphSpec("braceright", 0x007D, g_braceright),
    SansGlyphSpec("less", 0x003C, g_less),
    SansGlyphSpec("greater", 0x003E, g_greater),
    SansGlyphSpec("quotesingle", 0x0027, g_quotesingle),
    SansGlyphSpec("quotedbl", 0x0022, g_quotedbl),
    SansGlyphSpec("quoteleft", 0x2018, g_quoteleft),
    SansGlyphSpec("quoteright", 0x2019, g_quoteright),
    SansGlyphSpec("quotedblleft", 0x201C, g_quotedblleft),
    SansGlyphSpec("quotedblright", 0x201D, g_quotedblright),
    SansGlyphSpec("grave", 0x0060, g_grave),
    SansGlyphSpec("asciicircum", 0x005E, g_asciicircum),
    SansGlyphSpec("asciitilde", 0x007E, g_asciitilde),
    SansGlyphSpec("plus", 0x002B, g_plus),
    SansGlyphSpec("equal", 0x003D, g_equal),
    SansGlyphSpec("numbersign", 0x0023, g_numbersign),
    SansGlyphSpec("dollar", 0x0024, g_dollar),
    SansGlyphSpec("percent", 0x0025, g_percent),
    SansGlyphSpec("ampersand", 0x0026, g_ampersand),
    SansGlyphSpec("at", 0x0040, g_at),
    SansGlyphSpec("asterisk", 0x002A, g_asterisk),
    # Standard editorial ligatures (`liga`)
    SansGlyphSpec("fi", 0xFB01, g_fi),
    SansGlyphSpec("fl", 0xFB02, g_fl),
)

SANS_KERNING: dict[tuple[str, str], int] = {
    ("zero", "u"): -14,
    ("zero.slash", "u"): -14,
    ("O", "u"): -12,
    ("w", "period"): -44,
    ("A", "V"): -56,
    ("A", "W"): -44,
    ("A", "Y"): -62,
    ("A", "T"): -50,
    ("A", "v"): -28,
    ("A", "w"): -24,
    ("A", "y"): -28,
    ("V", "A"): -56,
    ("W", "A"): -44,
    ("Y", "A"): -62,
    ("T", "A"): -50,
    ("L", "T"): -50,
    ("L", "V"): -54,
    ("L", "W"): -40,
    ("L", "Y"): -58,
    ("T", "a"): -46,
    ("T", "e"): -46,
    ("T", "o"): -48,
    ("T", "r"): -38,
    ("T", "u"): -34,
    ("T", "y"): -34,
    ("V", "a"): -44,
    ("V", "e"): -42,
    ("V", "o"): -46,
    ("W", "a"): -34,
    ("W", "e"): -32,
    ("W", "o"): -36,
    ("Y", "a"): -50,
    ("Y", "e"): -48,
    ("Y", "o"): -50,
    ("F", "a"): -38,
    ("F", "e"): -34,
    ("F", "o"): -38,
    ("P", "a"): -30,
    ("P", "e"): -24,
    ("P", "o"): -26,
    ("K", "o"): -24,
    ("K", "e"): -22,
    ("R", "o"): -14,
    ("P", "period"): -66,
    ("F", "period"): -62,
    ("T", "period"): -52,
    ("V", "period"): -58,
    ("W", "period"): -46,
    ("Y", "period"): -64,
    ("r", "a"): -18,
    ("r", "e"): -16,
    ("r", "o"): -18,
    ("r", "period"): -46,
    ("r", "comma"): -46,
    ("v", "a"): -18,
    ("v", "e"): -16,
    ("v", "o"): -16,
    ("v", "period"): -44,
    ("w", "a"): -14,
    ("w", "e"): -12,
    ("w", "o"): -14,
    ("y", "a"): -16,
    ("y", "e"): -14,
    ("y", "o"): -16,
    ("y", "period"): -44,
    ("f", "a"): -16,
    ("f", "o"): -14,
    ("o", "v"): -14,
    ("o", "w"): -14,
    ("o", "y"): -14,
    ("o", "x"): -14,
    ("x", "o"): -14,
    ("x", "y"): -14,
    ("y", "z"): -12,
    ("t", "e"): -10,
    ("t", "o"): -10,
    ("t", "a"): -10,
    ("k", "e"): -14,
    ("k", "o"): -16,
    ("f", "f"): -12,
    ("T", "h"): -14,
    ("seven", "period"): -52,
    ("quoteright", "s"): -28,
    ("quoteright", "t"): -22,
    ("quotedblleft", "A"): -36,
    ("A", "quotedblright"): -36,
    ("quotedblleft", "T"): -20,
    ("quotedblleft", "W"): -20,
}
