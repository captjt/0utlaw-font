"""Interpolation-safe Bezier primitives for Outlaw Mono (600u cell grid).

Reuses proven core geometric primitives from Outlaw Display plus precision
single-contour coding-symbol helpers (mitered chevrons, smooth cubic braces,
sinusoidal tilde).
"""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path

_DISPLAY_PRIM = Path(__file__).resolve().parents[2] / "display" / "design" / "primitives.py"
_spec = importlib.util.spec_from_file_location("_outlaw_display_primitives", _DISPLAY_PRIM)
assert _spec is not None and _spec.loader is not None
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)

_round_pt = _base._round_pt
draw_bottom_left_hook = _base.draw_bottom_left_hook
draw_bottom_right_hook = _base.draw_bottom_right_hook
draw_c_arc = _base.draw_c_arc
draw_d_bowl = _base.draw_d_bowl
draw_diag_bar = _base.draw_diag_bar
draw_e_glyph = _base.draw_e_glyph
draw_hook_arch = _base.draw_hook_arch
draw_oval = _base.draw_oval
draw_paren = _base.draw_paren
draw_poly = _base.draw_poly
draw_question_hook = _base.draw_question_hook
draw_rect = _base.draw_rect
draw_ring = _base.draw_ring
draw_s_curve = _base.draw_s_curve
draw_three_glyph = _base.draw_three_glyph
draw_top_left_arch = _base.draw_top_left_arch
draw_u_arch = _base.draw_u_arch


def draw_chevron(
    pen,
    x_tip: float,
    x_open: float,
    y0: float,
    y1: float,
    stroke: float,
) -> None:
    """Draw a razor-sharp single-contour mitered chevron `<` or `>` (CCW).

    Eliminates overlapping-bar corner artifacts on `<`, `>`, `->`, `<-`, `=>`, `<=`, `>=`.
    """
    cy = (y0 + y1) * 0.5
    half_h = (y1 - y0) * 0.5
    dx = x_open - x_tip
    dy = half_h
    length = math.hypot(dx, dy) or 1.0
    # Horizontal offset at tip/open to keep perpendicular stroke thickness exact
    # For a segment with slope dy/dx, horizontal shift for thickness t is t * length / dy
    t_x = stroke * length / (dy if dy > 1 else 1.0)
    t_y = stroke * length / (abs(dx) if abs(dx) > 1 else 1.0)
    sign = 1.0 if x_open > x_tip else -1.0

    # Clamp inner vertex so it stays cleanly inside the chevron at ExtraBold weights
    max_shift = abs(dx) * 0.72
    hx = min(t_x, max_shift)
    vy = min(t_y, half_h * 0.65)

    pts = [
        (x_tip, cy),
        (x_open, y0),
        (x_open, y0 + vy),
        (x_tip + sign * hx, cy),
        (x_open, y1 - vy),
        (x_open, y1),
    ]
    draw_poly(pen, pts)


def draw_brace(
    pen,
    x_tip: float,
    x_back: float,
    y0: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
) -> None:
    """Draw a smooth single-contour cubic Bezier curly brace `{` or `}` (CCW)."""
    cy = (y0 + y1) * 0.5
    h = y1 - y0
    sx = stroke_x * 0.92
    sy = stroke_y * 0.86

    # Mid-stem horizontal position
    if x_tip < x_back:
        # Left brace '{'
        xm = x_tip + (x_back - x_tip) * 0.44
        # Outer left edge -> inner right edge (CCW):
        # Start at bottom-right outer -> bottom curve -> lower stem outer -> center tip ->
        # upper stem outer -> top curve -> top-right outer ->
        # top-right inner -> inner top curve -> inner upper stem -> inner center pinch ->
        # inner lower stem -> inner bottom curve -> bottom-right inner -> close.
        pen.moveTo(_round_pt(x_back, y0))
        pen.lineTo(_round_pt(x_back, y0 + sy))
        pen.curveTo(
            _round_pt(xm + sx * 0.65, y0 + sy),
            _round_pt(xm + sx * 0.5, y0 + sy + h * 0.04),
            _round_pt(xm + sx * 0.5, y0 + h * 0.17),
        )
        pen.lineTo(_round_pt(xm + sx * 0.5, cy - h * 0.13))
        pen.curveTo(
            _round_pt(xm + sx * 0.5, cy - sy * 0.15),
            _round_pt(x_tip + sx * 1.15, cy - sy * 0.45),
            _round_pt(x_tip + sx * 0.85, cy),
        )
        pen.curveTo(
            _round_pt(x_tip + sx * 1.15, cy + sy * 0.45),
            _round_pt(xm + sx * 0.5, cy + sy * 0.15),
            _round_pt(xm + sx * 0.5, cy + h * 0.13),
        )
        pen.lineTo(_round_pt(xm + sx * 0.5, y1 - h * 0.17))
        pen.curveTo(
            _round_pt(xm + sx * 0.5, y1 - sy - h * 0.04),
            _round_pt(xm + sx * 0.65, y1 - sy),
            _round_pt(x_back, y1 - sy),
        )
        pen.lineTo(_round_pt(x_back, y1))
        pen.curveTo(
            _round_pt(xm + sx * 0.10, y1),
            _round_pt(xm - sx * 0.5, y1 - h * 0.05),
            _round_pt(xm - sx * 0.5, y1 - h * 0.18),
        )
        pen.lineTo(_round_pt(xm - sx * 0.5, cy + h * 0.13))
        pen.curveTo(
            _round_pt(xm - sx * 0.5, cy + h * 0.04),
            _round_pt(x_tip + sx * 0.25, cy + sy * 0.48),
            _round_pt(x_tip, cy + sy * 0.44),
        )
        pen.lineTo(_round_pt(x_tip, cy - sy * 0.44))
        pen.curveTo(
            _round_pt(x_tip + sx * 0.25, cy - sy * 0.48),
            _round_pt(xm - sx * 0.5, cy - h * 0.04),
            _round_pt(xm - sx * 0.5, cy - h * 0.13),
        )
        pen.lineTo(_round_pt(xm - sx * 0.5, y0 + h * 0.18))
        pen.curveTo(
            _round_pt(xm - sx * 0.5, y0 + h * 0.05),
            _round_pt(xm + sx * 0.10, y0),
            _round_pt(x_back, y0),
        )
        pen.closePath()
    else:
        # Right brace '}' (exact mirror of '{', CCW)
        xm = x_tip - (x_tip - x_back) * 0.44
        pen.moveTo(_round_pt(x_back, y0))
        pen.curveTo(
            _round_pt(xm - sx * 0.10, y0),
            _round_pt(xm + sx * 0.5, y0 + h * 0.05),
            _round_pt(xm + sx * 0.5, y0 + h * 0.18),
        )
        pen.lineTo(_round_pt(xm + sx * 0.5, cy - h * 0.13))
        pen.curveTo(
            _round_pt(xm + sx * 0.5, cy - h * 0.04),
            _round_pt(x_tip - sx * 0.25, cy - sy * 0.48),
            _round_pt(x_tip, cy - sy * 0.44),
        )
        pen.lineTo(_round_pt(x_tip, cy + sy * 0.44))
        pen.curveTo(
            _round_pt(x_tip - sx * 0.25, cy + sy * 0.48),
            _round_pt(xm + sx * 0.5, cy + h * 0.04),
            _round_pt(xm + sx * 0.5, cy + h * 0.13),
        )
        pen.lineTo(_round_pt(xm + sx * 0.5, y1 - h * 0.18))
        pen.curveTo(
            _round_pt(xm + sx * 0.5, y1 - h * 0.05),
            _round_pt(xm - sx * 0.10, y1),
            _round_pt(x_back, y1),
        )
        pen.lineTo(_round_pt(x_back, y1 - sy))
        pen.curveTo(
            _round_pt(xm - sx * 0.65, y1 - sy),
            _round_pt(xm - sx * 0.5, y1 - sy - h * 0.04),
            _round_pt(xm - sx * 0.5, y1 - h * 0.17),
        )
        pen.lineTo(_round_pt(xm - sx * 0.5, cy + h * 0.13))
        pen.curveTo(
            _round_pt(xm - sx * 0.5, cy + sy * 0.15),
            _round_pt(x_tip - sx * 1.15, cy + sy * 0.45),
            _round_pt(x_tip - sx * 0.85, cy),
        )
        pen.curveTo(
            _round_pt(x_tip - sx * 1.15, cy - sy * 0.45),
            _round_pt(xm - sx * 0.5, cy - sy * 0.15),
            _round_pt(xm - sx * 0.5, cy - h * 0.13),
        )
        pen.lineTo(_round_pt(xm - sx * 0.5, y0 + h * 0.17))
        pen.curveTo(
            _round_pt(xm - sx * 0.5, y0 + sy + h * 0.04),
            _round_pt(xm - sx * 0.65, y0 + sy),
            _round_pt(x_back, y0 + sy),
        )
        pen.closePath()


def draw_tilde(
    pen,
    x0: float,
    x1: float,
    cy: float,
    amp: float,
    stroke: float,
) -> None:
    """Draw a smooth single-contour sinusoidal cubic-Bezier tilde `~` (CCW)."""
    w = x1 - x0
    half_s = stroke * 0.50
    xm = (x0 + x1) * 0.5

    # Bottom wave edge left -> right, then top wave edge right -> left (CCW)
    p_l_bot = _round_pt(x0, cy - amp * 0.35 - half_s)
    p_m_bot = _round_pt(xm, cy - half_s * 0.92)
    p_r_bot = _round_pt(x1, cy + amp * 0.35 - half_s)

    p_r_top = _round_pt(x1, cy + amp * 0.35 + half_s)
    p_m_top = _round_pt(xm, cy + half_s * 0.92)
    p_l_top = _round_pt(x0, cy - amp * 0.35 + half_s)

    pen.moveTo(p_l_bot)
    pen.curveTo(
        _round_pt(x0 + w * 0.18, cy + amp * 1.15 - half_s),
        _round_pt(xm - w * 0.16, cy + amp * 0.95 - half_s),
        p_m_bot,
    )
    pen.curveTo(
        _round_pt(xm + w * 0.16, cy - amp * 0.95 - half_s),
        _round_pt(x1 - w * 0.18, cy - amp * 1.15 - half_s),
        p_r_bot,
    )
    pen.lineTo(p_r_top)
    pen.curveTo(
        _round_pt(x1 - w * 0.18, cy - amp * 1.15 + half_s),
        _round_pt(xm + w * 0.16, cy - amp * 0.95 + half_s),
        p_m_top,
    )
    pen.curveTo(
        _round_pt(xm - w * 0.16, cy + amp * 0.95 + half_s),
        _round_pt(x0 + w * 0.18, cy + amp * 1.15 + half_s),
        p_l_top,
    )
    pen.closePath()
