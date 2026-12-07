"""Shared vertical metrics and weight-axis parameters for Outlaw Display."""

from __future__ import annotations

from dataclasses import dataclass

UPM = 1000
ASCENDER = 800
CAP_HEIGHT = 710
X_HEIGHT = 520
DESCENDER = -210
OVERSHOOT = 16


@dataclass(frozen=True)
class MasterParams:
    """Design parameters for a single interpolation master."""

    style_name: str
    weight_value: int
    weight_class: int

    # Primary stroke weights
    stem: float           # Vertical stem width (uppercase)
    lc_stem: float        # Vertical stem width (lowercase)
    bar: float            # Horizontal bar / stroke thickness (uppercase)
    lc_bar: float         # Horizontal bar / stroke thickness (lowercase)
    thin: float           # Thinner horizontal / join strokes

    # Slab serif geometry
    slab_h: float         # Slab thickness
    slab_ext: float       # Slab overhang on each side of a stem
    lc_slab_h: float      # Lowercase slab thickness
    lc_slab_ext: float    # Lowercase slab overhang

    # Curves & proportions
    kappa: float          # Cubic Bezier tension (0.552 = circle; 0.58-0.60 = warm superellipse)
    width_scale: float    # Slight width expansion in heavier weights to preserve counters
    lsb_base: float       # Default sidebearing reference
    slash_w: float        # Diagonal slash thickness in the signature Outlaw zero


REGULAR = MasterParams(
    style_name="Regular",
    weight_value=400,
    weight_class=400,
    stem=88.0,
    lc_stem=80.0,
    bar=72.0,
    lc_bar=66.0,
    thin=56.0,
    slab_h=60.0,
    slab_ext=62.0,
    lc_slab_h=54.0,
    lc_slab_ext=54.0,
    kappa=0.585,
    width_scale=1.00,
    lsb_base=44.0,
    slash_w=54.0,
)

BLACK = MasterParams(
    style_name="Black",
    weight_value=900,
    weight_class=900,
    stem=180.0,
    lc_stem=162.0,
    bar=128.0,
    lc_bar=114.0,
    thin=94.0,
    slab_h=110.0,
    slab_ext=64.0,
    lc_slab_h=96.0,
    lc_slab_ext=54.0,
    kappa=0.605,
    width_scale=1.06,
    lsb_base=32.0,
    slash_w=76.0,
)

MASTERS: tuple[MasterParams, ...] = (REGULAR, BLACK)

INSTANCES: tuple[tuple[str, int], ...] = (
    ("Regular", 400),
    ("Medium", 500),
    ("SemiBold", 600),
    ("Bold", 700),
    ("ExtraBold", 800),
    ("Black", 900),
)
