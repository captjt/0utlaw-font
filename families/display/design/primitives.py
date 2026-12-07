"""Interpolation-safe Bezier drawing primitives for UFO 3 glyphs.

Every helper draws deterministic point counts and consistent contour winding:
- Filled/outer contours: counter-clockwise (CCW, positive signed area)
- Cutout/inner counters: clockwise (CW, negative signed area)

Because each helper produces an invariant segment topology regardless of weight
parameters, all masters generated from these primitives remain 100% compatible
for OpenType variable-font (`gvar`) interpolation.
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence

Point = tuple[float, float]


def _round_pt(x: float, y: float) -> Point:
    return (round(x), round(y))


def _signed_area(pts: Sequence[Point]) -> float:
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return 0.5 * area


def draw_poly(pen, pts: Sequence[Point], *, cw: bool = False) -> None:
    """Draw a closed straight-line polygon with guaranteed winding."""
    rpts = [_round_pt(x, y) for x, y in pts]
    area = _signed_area(rpts)
    want_reverse = (area > 0) if cw else (area < 0)
    if want_reverse:
        rpts = list(reversed(rpts))
    pen.moveTo(rpts[0])
    for pt in rpts[1:]:
        pen.lineTo(pt)
    pen.closePath()


def draw_rect(pen, x0: float, y0: float, x1: float, y1: float, *, cw: bool = False) -> None:
    """Draw an axis-aligned rectangle (CCW by default)."""
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    draw_poly(pen, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], cw=cw)


def draw_slab(
    pen,
    x_center: float,
    y0: float,
    y1: float,
    half_w: float,
    bevel: float = 0.0,
) -> None:
    """Draw a sturdy slab serif, optionally with subtle chiseled outer corners."""
    x0 = x_center - half_w
    x1 = x_center + half_w
    if y1 < y0:
        y0, y1 = y1, y0
    if bevel <= 0:
        draw_rect(pen, x0, y0, x1, y1)
        return
    b = min(bevel, (x1 - x0) * 0.25, (y1 - y0) * 0.35)
    pts = [
        (x0 + b, y0),
        (x1 - b, y0),
        (x1, y0 + b),
        (x1, y1 - b),
        (x1 - b, y1),
        (x0 + b, y1),
        (x0, y1 - b),
        (x0, y0 + b),
    ]
    draw_poly(pen, pts)


def draw_diag_bar(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    width: float,
    *,
    horizontal_ends: bool = True,
) -> None:
    """Draw a diagonal stroke between (x0, y0) and (x1, y1).

    When `horizontal_ends=True`, the ends are cut horizontally (ideal for A, V, W,
    X, Z, K, N, 7). When False, ends are perpendicular to the stroke vector.
    """
    if horizontal_ends:
        hw = width * 0.5
        pts = [
            (x0 - hw, y0),
            (x0 + hw, y0),
            (x1 + hw, y1),
            (x1 - hw, y1),
        ]
        draw_poly(pen, pts)
        return

    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy) or 1.0
    nx = -dy / length * (width * 0.5)
    ny = dx / length * (width * 0.5)
    pts = [
        (x0 - nx, y0 - ny),
        (x0 + nx, y0 + ny),
        (x1 + nx, y1 + ny),
        (x1 - nx, y1 - ny),
    ]
    draw_poly(pen, pts)


def draw_oval(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    kappa: float = 0.585,
    cw: bool = False,
) -> None:
    """Draw a 4-point cubic superellipse oval inside [x0, x1] x [y0, y1].

    Starts at bottom-center (cx, y0) and proceeds CCW (right -> top -> left)
    or CW (left -> top -> right) for counters.
    """
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = (x1 - x0) * 0.5
    ry = (y1 - y0) * 0.5
    kx = rx * kappa
    ky = ry * kappa

    bottom = _round_pt(cx, y0)
    right = _round_pt(x1, cy)
    top = _round_pt(cx, y1)
    left = _round_pt(x0, cy)

    if not cw:
        pen.moveTo(bottom)
        pen.curveTo(_round_pt(cx + kx, y0), _round_pt(x1, cy - ky), right)
        pen.curveTo(_round_pt(x1, cy + ky), _round_pt(cx + kx, y1), top)
        pen.curveTo(_round_pt(cx - kx, y1), _round_pt(x0, cy + ky), left)
        pen.curveTo(_round_pt(x0, cy - ky), _round_pt(cx - kx, y0), bottom)
    else:
        pen.moveTo(bottom)
        pen.curveTo(_round_pt(cx - kx, y0), _round_pt(x0, cy - ky), left)
        pen.curveTo(_round_pt(x0, cy + ky), _round_pt(cx - kx, y1), top)
        pen.curveTo(_round_pt(cx + kx, y1), _round_pt(x1, cy + ky), right)
        pen.curveTo(_round_pt(x1, cy - ky), _round_pt(cx + kx, y0), bottom)
    pen.closePath()


def draw_ring(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.585,
) -> None:
    """Draw a closed superellipse ring (CCW outer + CW inner counter)."""
    draw_oval(pen, x0, y0, x1, y1, kappa=kappa, cw=False)
    ix0 = x0 + stroke_x
    ix1 = x1 - stroke_x
    iy0 = y0 + stroke_y
    iy1 = y1 - stroke_y
    # Clamp inner counter to stay positive even at extreme Black weights
    if ix1 - ix0 < 24:
        mid = (x0 + x1) * 0.5
        ix0, ix1 = mid - 12, mid + 12
    if iy1 - iy0 < 24:
        mid = (y0 + y1) * 0.5
        iy0, iy1 = mid - 12, mid + 12
    draw_oval(pen, ix0, iy0, ix1, iy1, kappa=kappa, cw=True)


def draw_d_bowl(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.585,
    flat_left: bool = True,
) -> None:
    """Draw a D-shaped bowl (flat on one side, rounded on the other) with counter."""
    cy = (y0 + y1) * 0.5
    ry = (y1 - y0) * 0.5
    w = x1 - x0
    r_x = w * 0.62
    kx = r_x * kappa
    ky = ry * kappa

    if flat_left:
        cx_curve = x1 - r_x
        # Outer CCW
        pen.moveTo(_round_pt(x0, y0))
        pen.lineTo(_round_pt(cx_curve, y0))
        pen.curveTo(_round_pt(cx_curve + kx, y0), _round_pt(x1, cy - ky), _round_pt(x1, cy))
        pen.curveTo(_round_pt(x1, cy + ky), _round_pt(cx_curve + kx, y1), _round_pt(cx_curve, y1))
        pen.lineTo(_round_pt(x0, y1))
        pen.closePath()

        # Inner CW
        ix0 = x0 + stroke_x
        ix1 = max(ix0 + 28, x1 - stroke_x)
        iy0 = y0 + stroke_y
        iy1 = max(iy0 + 28, y1 - stroke_y)
        irx = max(16.0, (ix1 - ix0) * 0.58)
        iry = (iy1 - iy0) * 0.5
        icx = ix1 - irx
        ikx = irx * kappa
        iky = iry * kappa
        icy = (iy0 + iy1) * 0.5

        pen.moveTo(_round_pt(ix0, iy0))
        pen.lineTo(_round_pt(ix0, iy1))
        pen.lineTo(_round_pt(icx, iy1))
        pen.curveTo(_round_pt(icx + ikx, iy1), _round_pt(ix1, icy + iky), _round_pt(ix1, icy))
        pen.curveTo(_round_pt(ix1, icy - iky), _round_pt(icx + ikx, iy0), _round_pt(icx, iy0))
        pen.closePath()
    else:
        cx_curve = x0 + r_x
        # Outer CCW (flat on right)
        pen.moveTo(_round_pt(cx_curve, y0))
        pen.lineTo(_round_pt(x1, y0))
        pen.lineTo(_round_pt(x1, y1))
        pen.lineTo(_round_pt(cx_curve, y1))
        pen.curveTo(_round_pt(cx_curve - kx, y1), _round_pt(x0, cy + ky), _round_pt(x0, cy))
        pen.curveTo(_round_pt(x0, cy - ky), _round_pt(cx_curve - kx, y0), _round_pt(cx_curve, y0))
        pen.closePath()

        # Inner CW
        ix0 = x0 + stroke_x
        ix1 = max(ix0 + 28, x1 - stroke_x)
        iy0 = y0 + stroke_y
        iy1 = max(iy0 + 28, y1 - stroke_y)
        irx = max(16.0, (ix1 - ix0) * 0.58)
        iry = (iy1 - iy0) * 0.5
        icx = ix0 + irx
        ikx = irx * kappa
        iky = iry * kappa
        icy = (iy0 + iy1) * 0.5

        pen.moveTo(_round_pt(icx, iy0))
        pen.curveTo(_round_pt(icx - ikx, iy0), _round_pt(ix0, icy - iky), _round_pt(ix0, icy))
        pen.curveTo(_round_pt(ix0, icy + iky), _round_pt(icx - ikx, iy1), _round_pt(icx, iy1))
        pen.lineTo(_round_pt(ix1, iy1))
        pen.lineTo(_round_pt(ix1, iy0))
        pen.closePath()


def draw_c_arc(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    open_right: bool = True,
    gap_top: float = 0.28,
    gap_bot: float = 0.28,
    kappa: float = 0.585,
) -> None:
    """Draw a clean open C-like arc (or mirrored for 3/2/5/S pieces) as a single CCW contour."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = (x1 - x0) * 0.5
    ry = (y1 - y0) * 0.5
    irx = max(16.0, rx - stroke_x)
    iry = max(16.0, ry - stroke_y)

    # Use explicit sampled cubic-like smooth polyline? Better: true cubic Bezier quadrants!
    # We trace: top-right terminal -> top -> left -> bottom -> bottom-right terminal ->
    # inner bottom-right -> inner bottom -> inner left -> inner top -> inner top-right -> close.
    if open_right:
        y_top_end = y1 - (y1 - y0) * gap_top
        y_bot_end = y0 + (y1 - y0) * gap_bot
        x_end = x1
        ix_end = x1 - stroke_x * 0.92
        iy_top_end = min(y_top_end, y1 - stroke_y * 1.15)
        iy_bot_end = max(y_bot_end, y0 + stroke_y * 1.15)

        kx = rx * kappa
        ky = ry * kappa
        ikx = irx * kappa
        iky = iry * kappa

        pen.moveTo(_round_pt(x_end, y_top_end))
        pen.curveTo(
            _round_pt(x_end, y_top_end + (y1 - y_top_end) * 0.65),
            _round_pt(cx + kx * 0.92, y1),
            _round_pt(cx, y1),
        )
        pen.curveTo(_round_pt(cx - kx, y1), _round_pt(x0, cy + ky), _round_pt(x0, cy))
        pen.curveTo(_round_pt(x0, cy - ky), _round_pt(cx - kx, y0), _round_pt(cx, y0))
        pen.curveTo(
            _round_pt(cx + kx * 0.92, y0),
            _round_pt(x_end, y_bot_end - (y_bot_end - y0) * 0.65),
            _round_pt(x_end, y_bot_end),
        )
        # Step inward at bottom terminal
        pen.lineTo(_round_pt(ix_end, iy_bot_end))
        # Inner CW back up
        iy0 = y0 + stroke_y
        iy1 = y1 - stroke_y
        ix0 = x0 + stroke_x
        pen.curveTo(
            _round_pt(ix_end, iy_bot_end - (iy_bot_end - iy0) * 0.55),
            _round_pt(cx + ikx * 0.85, iy0),
            _round_pt(cx, iy0),
        )
        pen.curveTo(_round_pt(cx - ikx, iy0), _round_pt(ix0, cy - iky), _round_pt(ix0, cy))
        pen.curveTo(_round_pt(ix0, cy + iky), _round_pt(cx - ikx, iy1), _round_pt(cx, iy1))
        pen.curveTo(
            _round_pt(cx + ikx * 0.85, iy1),
            _round_pt(ix_end, iy_top_end + (iy1 - iy_top_end) * 0.55),
            _round_pt(ix_end, iy_top_end),
        )
        pen.closePath()
    else:
        # Mirrored open-left arc (CCW)
        y_top_end = y1 - (y1 - y0) * gap_top
        y_bot_end = y0 + (y1 - y0) * gap_bot
        x_end = x0
        ix_end = x0 + stroke_x * 0.92
        iy_top_end = min(y_top_end, y1 - stroke_y * 1.15)
        iy_bot_end = max(y_bot_end, y0 + stroke_y * 1.15)

        kx = rx * kappa
        ky = ry * kappa
        ikx = irx * kappa
        iky = iry * kappa
        iy0 = y0 + stroke_y
        iy1 = y1 - stroke_y
        ix1 = x1 - stroke_x

        pen.moveTo(_round_pt(x_end, y_bot_end))
        pen.curveTo(
            _round_pt(x_end, y_bot_end - (y_bot_end - y0) * 0.65),
            _round_pt(cx - kx * 0.92, y0),
            _round_pt(cx, y0),
        )
        pen.curveTo(_round_pt(cx + kx, y0), _round_pt(x1, cy - ky), _round_pt(x1, cy))
        pen.curveTo(_round_pt(x1, cy + ky), _round_pt(cx + kx, y1), _round_pt(cx, y1))
        pen.curveTo(
            _round_pt(cx - kx * 0.92, y1),
            _round_pt(x_end, y_top_end + (y1 - y_top_end) * 0.65),
            _round_pt(x_end, y_top_end),
        )
        pen.lineTo(_round_pt(ix_end, iy_top_end))
        pen.curveTo(
            _round_pt(ix_end, iy_top_end + (iy1 - iy_top_end) * 0.55),
            _round_pt(cx - ikx * 0.85, iy1),
            _round_pt(cx, iy1),
        )
        pen.curveTo(_round_pt(cx + ikx, iy1), _round_pt(ix1, cy + iky), _round_pt(ix1, cy))
        pen.curveTo(_round_pt(ix1, cy - iky), _round_pt(cx + ikx, iy0), _round_pt(cx, iy0))
        pen.curveTo(
            _round_pt(cx - ikx * 0.85, iy0),
            _round_pt(ix_end, iy_bot_end - (iy_bot_end - iy0) * 0.55),
            _round_pt(ix_end, iy_bot_end),
        )
        pen.closePath()


def draw_u_arch(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    arch_top: bool = False,
    kappa: float = 0.58,
) -> None:
    """Draw a U-bowl (arch_top=False) or n/h/m arch (arch_top=True) as one CCW contour."""
    cx = (x0 + x1) * 0.5
    rx = (x1 - x0) * 0.5
    h = y1 - y0
    arc_h = min(h * 0.48, rx * 1.05)
    kx = rx * kappa
    ky = arc_h * kappa

    ix0 = x0 + stroke_x
    ix1 = max(ix0 + 24.0, x1 - stroke_x)
    irx = (ix1 - ix0) * 0.5
    i_arc_h = max(20.0, arc_h - stroke_y * 0.75)
    ikx = irx * kappa
    iky = i_arc_h * kappa

    if not arch_top:
        # U shape: straight vertical legs down to y0 + arc_h, curved bottom to y0
        ym = y0 + arc_h
        iym = y0 + stroke_y + i_arc_h
        iy0 = y0 + stroke_y

        pen.moveTo(_round_pt(x0, y1))
        pen.lineTo(_round_pt(x0, ym))
        pen.curveTo(_round_pt(x0, ym - ky), _round_pt(cx - kx, y0), _round_pt(cx, y0))
        pen.curveTo(_round_pt(cx + kx, y0), _round_pt(x1, ym - ky), _round_pt(x1, ym))
        pen.lineTo(_round_pt(x1, y1))
        pen.lineTo(_round_pt(ix1, y1))
        pen.lineTo(_round_pt(ix1, iym))
        pen.curveTo(_round_pt(ix1, iym - iky), _round_pt(cx + ikx, iy0), _round_pt(cx, iy0))
        pen.curveTo(_round_pt(cx - ikx, iy0), _round_pt(ix0, iym - iky), _round_pt(ix0, iym))
        pen.lineTo(_round_pt(ix0, y1))
        pen.closePath()
    else:
        # n/h/m arch: straight legs up to y1 - arc_h, curved top to y1
        ym = y1 - arc_h
        iy1 = y1 - stroke_y
        iym = iy1 - i_arc_h

        pen.moveTo(_round_pt(x1, y0))
        pen.lineTo(_round_pt(x1, ym))
        pen.curveTo(_round_pt(x1, ym + ky), _round_pt(cx + kx, y1), _round_pt(cx, y1))
        pen.curveTo(_round_pt(cx - kx, y1), _round_pt(x0, ym + ky), _round_pt(x0, ym))
        pen.lineTo(_round_pt(x0, y0))
        pen.lineTo(_round_pt(ix0, y0))
        pen.lineTo(_round_pt(ix0, iym))
        pen.curveTo(_round_pt(ix0, iym + iky), _round_pt(cx - ikx, iy1), _round_pt(cx, iy1))
        pen.curveTo(_round_pt(cx + ikx, iy1), _round_pt(ix1, iym + iky), _round_pt(ix1, iym))
        pen.lineTo(_round_pt(ix1, y0))
        pen.closePath()


def draw_s_curve(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.58,
) -> None:
    """Draw a true single-contour cubic Bezier S-curve (CCW, interpolation-safe).

    Produces an unmistakable, balanced S with crisp open upper-right and lower-left
    apertures and a smooth diagonal spine transition.
    """
    w = x1 - x0
    h = y1 - y0
    cx = (x0 + x1) * 0.5
    mid = y0 + h * 0.51

    sx = stroke_x * 0.96
    sy = stroke_y * 0.94

    # Key horizontal bounds (upper loop slightly narrower than lower loop)
    ux0 = x0 + w * 0.04
    ux1 = x1 - w * 0.05
    lx0 = x0
    lx1 = x1

    # Outer/inner spine inflection points
    top_term_y = y1 - h * 0.25
    bot_term_y = y0 + h * 0.25
    spine_half = sy * 0.56

    p_tr_out = _round_pt(ux1, top_term_y)
    p_top_out = _round_pt(cx, y1)
    p_ul_out = _round_pt(ux0, y0 + h * 0.74)
    p_lr_out = _round_pt(lx1, y0 + h * 0.26)
    p_bot_out = _round_pt(cx, y0)
    p_bl_out = _round_pt(lx0, bot_term_y)

    p_bl_in = _round_pt(lx0 + sx * 0.94, bot_term_y + sy * 0.14)
    p_bot_in = _round_pt(cx, y0 + sy)
    p_lr_in = _round_pt(lx1 - sx, y0 + h * 0.26)
    p_ul_in = _round_pt(ux0 + sx, y0 + h * 0.74)
    p_top_in = _round_pt(cx, y1 - sy)
    p_tr_in = _round_pt(ux1 - sx * 0.94, top_term_y - sy * 0.14)

    pen.moveTo(p_tr_out)
    # Upper-right terminal up to top crown
    pen.curveTo(
        _round_pt(ux1, y1 - h * 0.06),
        _round_pt(cx + w * 0.28, y1),
        p_top_out,
    )
    # Top crown down to upper-left belly
    pen.curveTo(
        _round_pt(cx - w * 0.30, y1),
        _round_pt(ux0, y1 - h * 0.08),
        p_ul_out,
    )
    # Upper-left belly down & across underside of spine
    pen.curveTo(
        _round_pt(ux0, mid + sy * 0.10),
        _round_pt(cx - w * 0.14, mid - spine_half * 0.10),
        _round_pt(cx, mid - spine_half),
    )
    # Continue along underside of spine into inner lower-right bowl
    pen.curveTo(
        _round_pt(cx + w * 0.22, mid - spine_half * 1.45),
        _round_pt(lx1 - sx, y0 + h * 0.39),
        p_lr_in,
    )
    # Inner lower-right bowl down to inner bottom
    pen.curveTo(
        _round_pt(lx1 - sx, y0 + sy + h * 0.04),
        _round_pt(cx + w * 0.22, y0 + sy),
        p_bot_in,
    )
    # Inner bottom up to inner lower-left terminal
    pen.curveTo(
        _round_pt(cx - w * 0.24, y0 + sy),
        _round_pt(lx0 + sx * 0.94, y0 + sy + h * 0.05),
        p_bl_in,
    )
    # Bottom-left terminal cut to outer bottom-left
    pen.lineTo(p_bl_out)
    # Outer bottom-left down to outer bottom crown
    pen.curveTo(
        _round_pt(lx0, y0 + h * 0.05),
        _round_pt(cx - w * 0.30, y0),
        p_bot_out,
    )
    # Outer bottom crown up to outer lower-right belly
    pen.curveTo(
        _round_pt(cx + w * 0.32, y0),
        _round_pt(lx1, y0 + h * 0.07),
        p_lr_out,
    )
    # Outer lower-right belly up & across topside of spine
    pen.curveTo(
        _round_pt(lx1, mid - sy * 0.08),
        _round_pt(cx + w * 0.14, mid + spine_half * 0.15),
        _round_pt(cx, mid + spine_half),
    )
    # Topside of spine up into inner upper-left bowl
    pen.curveTo(
        _round_pt(cx - w * 0.22, mid + spine_half * 1.45),
        _round_pt(ux0 + sx, y0 + h * 0.61),
        p_ul_in,
    )
    # Inner upper-left bowl up to inner top
    pen.curveTo(
        _round_pt(ux0 + sx, y1 - sy - h * 0.04),
        _round_pt(cx - w * 0.22, y1 - sy),
        p_top_in,
    )
    # Inner top down to inner top-right terminal
    pen.curveTo(
        _round_pt(cx + w * 0.22, y1 - sy),
        _round_pt(ux1 - sx * 0.94, y1 - sy - h * 0.04),
        p_tr_in,
    )
    pen.closePath()


def draw_hook_arch(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.58,
) -> None:
    """Draw an open right-facing shoulder hook (used for `r`, `f`, `6` top)."""
    w = x1 - x0
    h = y1 - y0
    kx = w * kappa
    ky = h * kappa
    ix0 = x0 + stroke_x
    iy1 = y1 - stroke_y
    iw = max(16.0, x1 - ix0)
    ih = max(16.0, iy1 - y0)

    # CCW: bottom-left -> top-left curve -> top-right -> inner top-right -> inner curve -> inner bottom-left
    pen.moveTo(_round_pt(x1, iy1))
    pen.lineTo(_round_pt(x1, y1))
    pen.curveTo(
        _round_pt(x0 + kx * 0.45, y1),
        _round_pt(x0, y0 + ky),
        _round_pt(x0, y0),
    )
    pen.lineTo(_round_pt(ix0, y0))
    pen.curveTo(
        _round_pt(ix0, y0 + ih * kappa),
        _round_pt(ix0 + iw * 0.32, iy1),
        _round_pt(x1, iy1),
    )
    pen.closePath()


def draw_bottom_left_hook(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.58,
) -> None:
    """Draw an open bottom-left tail hook descending on the right (`g`, `j`, `J`, `9`)."""
    ix1 = x1 - stroke_x
    iy0 = y0 + stroke_y
    # CCW contour
    pen.moveTo(_round_pt(x0, iy0))
    pen.lineTo(_round_pt(x0, y0))
    pen.curveTo(
        _round_pt(x1 - (x1 - x0) * kappa * 0.45, y0),
        _round_pt(x1, y1 - (y1 - y0) * kappa),
        _round_pt(x1, y1),
    )
    pen.lineTo(_round_pt(ix1, y1))
    pen.curveTo(
        _round_pt(ix1, y1 - (y1 - iy0) * kappa),
        _round_pt(ix1 - (ix1 - x0) * 0.32, iy0),
        _round_pt(x0, iy0),
    )
    pen.closePath()


def draw_bottom_right_hook(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.58,
) -> None:
    """Draw an open bottom-right foot hook descending on the left (`t`)."""
    ix0 = x0 + stroke_x
    iy0 = y0 + stroke_y
    # CCW contour
    pen.moveTo(_round_pt(x0, y1))
    pen.curveTo(
        _round_pt(x0, y0 + (y1 - y0) * (1.0 - kappa)),
        _round_pt(x0 + (x1 - x0) * kappa * 0.45, y0),
        _round_pt(x1, y0),
    )
    pen.lineTo(_round_pt(x1, iy0))
    pen.curveTo(
        _round_pt(ix0 + (x1 - ix0) * 0.34, iy0),
        _round_pt(ix0, iy0 + (y1 - iy0) * (1.0 - kappa)),
        _round_pt(ix0, y1),
    )
    pen.closePath()


def draw_top_left_arch(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.58,
) -> None:
    """Draw an upper arch rising from left terminal across the crown down into right stem (`a`)."""
    ix1 = x1 - stroke_x
    iy1 = y1 - stroke_y
    # CCW contour
    pen.moveTo(_round_pt(x1, y0))
    pen.curveTo(
        _round_pt(x1, y1 - (y1 - y0) * (1.0 - kappa)),
        _round_pt(x1 - (x1 - x0) * kappa * 0.45, y1),
        _round_pt(x0, y1),
    )
    pen.lineTo(_round_pt(x0, iy1))
    pen.curveTo(
        _round_pt(ix1 - (ix1 - x0) * 0.35, iy1),
        _round_pt(ix1, iy1 - (iy1 - y0) * (1.0 - kappa)),
        _round_pt(ix1, y0),
    )
    pen.closePath()


def draw_e_glyph(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.585,
    bar_ratio: float = 0.44,
) -> None:
    """Draw a seamless lowercase `e` with a true curved upper eye and open lower-right aperture."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = (x1 - x0) * 0.5
    ry = (y1 - y0) * 0.5
    kx = rx * kappa
    ky = ry * kappa

    bar_bot = y0 + (y1 - y0) * bar_ratio
    bar_top = bar_bot + stroke_y * 0.88
    term_y = y0 + (y1 - y0) * 0.25

    ix0 = x0 + stroke_x
    ix1 = x1 - stroke_x * 0.94
    iy0 = y0 + stroke_y
    iy1 = y1 - stroke_y
    irx = max(16.0, (ix1 - ix0) * 0.5)
    iry = max(16.0, (iy1 - iy0) * 0.5)
    ikx = irx * kappa
    iky = iry * kappa

    # 1. Outer body (CCW): starts at crossbar right-bottom, goes UP over the top,
    #    down the left, around the bottom to lower-right aperture, steps inward,
    #    traces inner lower bowl up to crossbar underside, and returns across crossbar.
    pen.moveTo(_round_pt(x1, bar_bot))
    pen.curveTo(_round_pt(x1, cy + ky * 0.95), _round_pt(cx + kx, y1), _round_pt(cx, y1))
    pen.curveTo(_round_pt(cx - kx, y1), _round_pt(x0, cy + ky), _round_pt(x0, cy))
    pen.curveTo(_round_pt(x0, cy - ky), _round_pt(cx - kx, y0), _round_pt(cx, y0))
    pen.curveTo(
        _round_pt(cx + kx * 0.90, y0),
        _round_pt(x1 - stroke_x * 0.12, term_y - (term_y - y0) * 0.55),
        _round_pt(x1 - stroke_x * 0.08, term_y),
    )
    # Step inward at lower-right terminal
    pen.lineTo(_round_pt(ix1 - stroke_x * 0.05, term_y + stroke_y * 0.12))
    # Inner lower curve back to bottom -> left -> crossbar underside
    pen.curveTo(
        _round_pt(ix1 - stroke_x * 0.08, iy0 + (term_y - iy0) * 0.35),
        _round_pt(cx + ikx * 0.85, iy0),
        _round_pt(cx, iy0),
    )
    pen.curveTo(_round_pt(cx - ikx, iy0), _round_pt(ix0, cy - iky), _round_pt(ix0, bar_bot))
    pen.lineTo(_round_pt(x1, bar_bot))
    pen.closePath()

    # 2. Upper eye counter (CW): clean arch sitting directly on bar_top
    eye_h = max(24.0, iy1 - bar_top)
    eye_ky = eye_h * kappa * 1.15
    pen.moveTo(_round_pt(ix0, bar_top))
    pen.curveTo(_round_pt(ix0, bar_top + eye_ky), _round_pt(cx - ikx, iy1), _round_pt(cx, iy1))
    pen.curveTo(_round_pt(cx + ikx, iy1), _round_pt(ix1, bar_top + eye_ky), _round_pt(ix1, bar_top))
    pen.closePath()


def draw_paren(
    pen,
    x_outer: float,
    x_inner: float,
    y0: float,
    y1: float,
    stroke_x: float,
) -> None:
    """Draw a clean slender parenthesis curve (CCW).

    If `x_outer < x_inner`, draws `(`. If `x_outer > x_inner`, draws `)`.
    """
    cy = (y0 + y1) * 0.5
    h = y1 - y0
    if x_outer < x_inner:
        # Left paren '('
        pen.moveTo(_round_pt(x_inner, y1))
        pen.curveTo(
            _round_pt(x_outer, y1 - h * 0.22),
            _round_pt(x_outer, y0 + h * 0.22),
            _round_pt(x_inner, y0),
        )
        pen.lineTo(_round_pt(x_inner + stroke_x * 0.85, y0))
        pen.curveTo(
            _round_pt(x_outer + stroke_x, y0 + h * 0.24),
            _round_pt(x_outer + stroke_x, y1 - h * 0.24),
            _round_pt(x_inner + stroke_x * 0.85, y1),
        )
        pen.closePath()
    else:
        # Right paren ')'
        pen.moveTo(_round_pt(x_inner, y0))
        pen.curveTo(
            _round_pt(x_outer, y0 + h * 0.22),
            _round_pt(x_outer, y1 - h * 0.22),
            _round_pt(x_inner, y1),
        )
        pen.lineTo(_round_pt(x_inner - stroke_x * 0.85, y1))
        pen.curveTo(
            _round_pt(x_outer - stroke_x, y1 - h * 0.24),
            _round_pt(x_outer - stroke_x, y0 + h * 0.24),
            _round_pt(x_inner - stroke_x * 0.85, y0),
        )
        pen.closePath()


def draw_polyline_stroke(
    pen,
    pts: Iterable[Point],
    width: float,
) -> None:
    """Draw connected rectangular stroke segments for simple auxiliary marks."""
    plist = list(pts)
    for (x0, y0), (x1, y1) in zip(plist, plist[1:]):
        draw_diag_bar(pen, x0, y0, x1, y1, width, horizontal_ends=False)


def draw_three_glyph(
    pen,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.585,
) -> None:
    """Draw a true single-contour cubic-Bezier numeral `3` (CCW, interpolation-safe).

    Produces clean open left apertures, a slightly narrower upper bowl, a fuller
    grounded lower bowl, and a crisp waist transition with zero overlapping bar seams.
    """
    w = x1 - x0
    h = y1 - y0
    cx = (x0 + x1) * 0.5
    mid = y0 + h * 0.525

    sx = stroke_x * 0.96
    sy = stroke_y * 0.95
    wy = stroke_y * 0.46

    ux0 = x0 + w * 0.05
    ux1 = x1 - w * 0.04
    lx0 = x0
    lx1 = x1

    # Horizontal left tip of the inner waist bar and outer right waist pinch
    wx = x0 + w * 0.35
    pinch_x = x1 - w * 0.24

    y_bot_term = y0 + h * 0.21
    y_top_term = y1 - h * 0.21
    y_lo_belly = y0 + h * 0.255
    y_hi_belly = y0 + h * 0.755

    # Ensure inner vertical counters stay positive at Black 900
    iy0 = y0 + sy
    iy1 = y1 - sy
    w_bot = mid - wy
    w_top = mid + wy
    ix_lo = max(wx + 24.0, lx1 - sx)
    ix_hi = max(wx + 24.0, ux1 - sx)

    # Outer perimeter (CCW): bottom-left -> bottom -> lower-right -> pinch ->
    # upper-right -> top -> top-left -> step inward -> inner upper bowl ->
    # inner waist tip -> inner lower bowl -> bottom-left inner -> close.
    pen.moveTo(_round_pt(lx0, y_bot_term))
    # Bottom-left terminal down to bottom crown
    pen.curveTo(
        _round_pt(lx0, y0 + h * 0.05),
        _round_pt(cx - w * 0.32, y0),
        _round_pt(cx, y0),
    )
    # Bottom crown up to lower-right outer belly
    pen.curveTo(
        _round_pt(cx + w * 0.34, y0),
        _round_pt(lx1, y0 + h * 0.06),
        _round_pt(lx1, y_lo_belly),
    )
    # Lower-right belly inward to outer waist pinch
    pen.curveTo(
        _round_pt(lx1, mid - h * 0.08),
        _round_pt(pinch_x + w * 0.16, mid - h * 0.03),
        _round_pt(pinch_x, mid),
    )
    # Outer waist pinch outward to upper-right outer belly
    pen.curveTo(
        _round_pt(pinch_x + w * 0.14, mid + h * 0.03),
        _round_pt(ux1, mid + h * 0.08),
        _round_pt(ux1, y_hi_belly),
    )
    # Upper-right belly up to top crown
    pen.curveTo(
        _round_pt(ux1, y1 - h * 0.06),
        _round_pt(cx + w * 0.30, y1),
        _round_pt(cx, y1),
    )
    # Top crown down to top-left outer terminal
    pen.curveTo(
        _round_pt(cx - w * 0.30, y1),
        _round_pt(ux0, y1 - h * 0.05),
        _round_pt(ux0, y_top_term),
    )
    # Top-left terminal cut
    pen.lineTo(_round_pt(ux0 + sx * 0.94, y_top_term - sy * 0.10))
    # Inner top-left up to inner top crown
    pen.curveTo(
        _round_pt(ux0 + sx * 0.94, iy1 - h * 0.03),
        _round_pt(cx - w * 0.22, iy1),
        _round_pt(cx, iy1),
    )
    # Inner top crown down to inner upper-right belly
    pen.curveTo(
        _round_pt(cx + w * 0.22, iy1),
        _round_pt(ix_hi, iy1 - h * 0.04),
        _round_pt(ix_hi, y_hi_belly),
    )
    # Inner upper-right belly down & left onto upper waist shelf
    pen.curveTo(
        _round_pt(ix_hi, w_top + h * 0.04),
        _round_pt(cx + w * 0.14, w_top),
        _round_pt(wx, w_top),
    )
    # Crisp vertical inner cut at waist tip
    pen.lineTo(_round_pt(wx, w_bot))
    # Lower waist shelf right & down into inner lower-right belly
    pen.curveTo(
        _round_pt(cx + w * 0.16, w_bot),
        _round_pt(ix_lo, w_bot - h * 0.04),
        _round_pt(ix_lo, y_lo_belly),
    )
    # Inner lower-right belly down to inner bottom crown
    pen.curveTo(
        _round_pt(ix_lo, iy0 + h * 0.04),
        _round_pt(cx + w * 0.22, iy0),
        _round_pt(cx, iy0),
    )
    # Inner bottom crown up to inner bottom-left terminal
    pen.curveTo(
        _round_pt(cx - w * 0.22, iy0),
        _round_pt(lx0 + sx * 0.94, iy0 + h * 0.03),
        _round_pt(lx0 + sx * 0.94, y_bot_term + sy * 0.10),
    )
    pen.closePath()


def draw_question_hook(
    pen,
    x0: float,
    y0_neck: float,
    x1: float,
    y1: float,
    stroke_x: float,
    stroke_y: float,
    *,
    kappa: float = 0.585,
) -> None:
    """Draw a true single-contour cubic-Bezier question mark hook + neck (CCW).

    Starts at the bottom of the centered vertical neck, flares smoothly into the
    upper-right bowl, arches over the crown to a clean open upper-left terminal,
    and returns inside to the neck with zero disconnected seams.
    """
    w = x1 - x0
    h = y1 - y0_neck
    cx = (x0 + x1) * 0.5

    sx = stroke_x * 0.94
    sy = stroke_y * 0.94
    ns = stroke_x * 0.90

    cx_neck = cx - w * 0.02
    nx0 = cx_neck - ns * 0.5
    nx1 = cx_neck + ns * 0.5

    y_neck_out = y0_neck + h * 0.15
    y_neck_in = y0_neck + h * 0.22
    y_belly = y1 - h * 0.285
    y_term = y1 - h * 0.345

    iy1 = y1 - sy
    ix1 = max(nx1 + 18.0, x1 - sx)

    # CCW contour
    pen.moveTo(_round_pt(nx0, y0_neck))
    pen.lineTo(_round_pt(nx1, y0_neck))
    pen.lineTo(_round_pt(nx1, y_neck_out))
    # Smooth S-flare from right side of neck up into outer right belly
    pen.curveTo(
        _round_pt(nx1, y_neck_out + h * 0.22),
        _round_pt(x1, y_belly - h * 0.26),
        _round_pt(x1, y_belly),
    )
    # Outer right belly up to top crown
    pen.curveTo(
        _round_pt(x1, y1 - h * 0.06),
        _round_pt(cx + w * 0.30, y1),
        _round_pt(cx, y1),
    )
    # Top crown down to open upper-left terminal
    pen.curveTo(
        _round_pt(cx - w * 0.32, y1),
        _round_pt(x0, y1 - h * 0.08),
        _round_pt(x0, y_term),
    )
    # Upper-left terminal cut
    pen.lineTo(_round_pt(x0 + sx * 0.94, y_term - sy * 0.06))
    # Inner upper-left up to inner top crown
    pen.curveTo(
        _round_pt(x0 + sx * 0.94, iy1 - h * 0.05),
        _round_pt(cx - w * 0.22, iy1),
        _round_pt(cx, iy1),
    )
    # Inner top crown down to inner right belly
    pen.curveTo(
        _round_pt(cx + w * 0.22, iy1),
        _round_pt(ix1, iy1 - h * 0.05),
        _round_pt(ix1, y_belly),
    )
    # Inner right belly down & smoothly back into left edge of neck
    pen.curveTo(
        _round_pt(ix1, y_belly - h * 0.22),
        _round_pt(nx0, y_neck_in + h * 0.24),
        _round_pt(nx0, y_neck_in),
    )
    pen.closePath()
