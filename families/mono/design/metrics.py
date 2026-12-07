"""Shared vertical metrics and weight-axis parameters for Outlaw Mono."""

from __future__ import annotations

from dataclasses import dataclass

UPM = 1000
ADVANCE = 600        # Strict fixed-pitch cell width (0.6em)
ASCENDER = 800
CAP_HEIGHT = 710
X_HEIGHT = 545       # Tall coding x-height (~77% of cap height) for crisp small-size legibility
DESCENDER = -210
OVERSHOOT = 14


@dataclass(frozen=True)
class MonoMaster:
    """Design parameters for a single Outlaw Mono interpolation master."""

    style_name: str
    weight_value: int
    weight_class: int

    stem: float          # Vertical stem width (uppercase)
    lc_stem: float       # Vertical stem width (lowercase)
    bar: float           # Horizontal stroke thickness (uppercase)
    lc_bar: float        # Horizontal stroke thickness (lowercase)
    thin: float          # Thin accent / brace / ligature stroke
    serif_h: float       # Disambiguation serif thickness (I, 1, i, l, j)
    kappa: float         # Warm superellipse tension (matches Outlaw Display DNA)
    pad: float           # Standard horizontal sidebearing inside 600u cell
    slash_w: float       # Outlaw zero diagonal slash thickness


REGULAR = MonoMaster(
    style_name="Regular",
    weight_value=400,
    weight_class=400,
    stem=80.0,
    lc_stem=76.0,
    bar=70.0,
    lc_bar=66.0,
    thin=56.0,
    serif_h=64.0,
    kappa=0.60,
    pad=66.0,
    slash_w=50.0,
)

EXTRABOLD = MonoMaster(
    style_name="ExtraBold",
    weight_value=800,
    weight_class=800,
    stem=144.0,
    lc_stem=136.0,
    bar=118.0,
    lc_bar=110.0,
    thin=94.0,
    serif_h=108.0,
    kappa=0.615,
    pad=46.0,
    slash_w=72.0,
)

MASTERS: tuple[MonoMaster, ...] = (REGULAR, EXTRABOLD)

INSTANCES: tuple[tuple[str, int], ...] = (
    ("Regular", 400),
    ("Medium", 500),
    ("SemiBold", 600),
    ("Bold", 700),
    ("ExtraBold", 800),
)
