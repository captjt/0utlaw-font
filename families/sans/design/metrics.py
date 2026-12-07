"""Shared vertical metrics and 3-master weight parameters for Outlaw Sans."""

from __future__ import annotations

from dataclasses import dataclass

UPM = 1000
ASCENDER = 800
CAP_HEIGHT = 710
X_HEIGHT = 535       # Generous editorial x-height (~75% of capHeight)
DESCENDER = -210
OVERSHOOT = 15


@dataclass(frozen=True)
class SansMaster:
    """Design parameters for a single Outlaw Sans interpolation master."""

    style_name: str
    weight_value: int
    weight_class: int

    stem: float          # Vertical stem width (uppercase)
    lc_stem: float       # Vertical stem width (lowercase)
    bar: float           # Horizontal stroke width (uppercase)
    lc_bar: float        # Horizontal stroke width (lowercase)
    thin: float          # Accent / join stroke width
    kappa: float         # Warm superellipse tension (shared Outlaw DNA)
    width_scale: float   # Optical width adjustment across Light -> Regular -> ExtraBold
    lsb: float           # Base sidebearing reference
    slash_w: float       # Slashed zero diagonal width (`zero.slash`)


LIGHT = SansMaster(
    style_name="Light",
    weight_value=300,
    weight_class=300,
    stem=58.0,
    lc_stem=54.0,
    bar=50.0,
    lc_bar=46.0,
    thin=42.0,
    kappa=0.575,
    width_scale=0.985,
    lsb=56.0,
    slash_w=38.0,
)

REGULAR = SansMaster(
    style_name="Regular",
    weight_value=400,
    weight_class=400,
    stem=86.0,
    lc_stem=80.0,
    bar=74.0,
    lc_bar=68.0,
    thin=60.0,
    kappa=0.585,
    width_scale=1.00,
    lsb=52.0,
    slash_w=52.0,
)

EXTRABOLD = SansMaster(
    style_name="ExtraBold",
    weight_value=800,
    weight_class=800,
    stem=164.0,
    lc_stem=150.0,
    bar=128.0,
    lc_bar=116.0,
    thin=98.0,
    kappa=0.605,
    width_scale=1.05,
    lsb=42.0,
    slash_w=74.0,
)

MASTERS: tuple[SansMaster, ...] = (LIGHT, REGULAR, EXTRABOLD)

INSTANCES: tuple[tuple[str, int], ...] = (
    ("Light", 300),
    ("Regular", 400),
    ("Medium", 500),
    ("SemiBold", 600),
    ("Bold", 700),
    ("ExtraBold", 800),
)
