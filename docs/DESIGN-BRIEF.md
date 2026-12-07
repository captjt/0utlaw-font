# Outlaw Type System — Design Brief

A custom open-source typeface superfamily designed for **0utlaw.xyz** (*Outlaw Holler*) and **muse.0utlaw.xyz**.

## Brand Roots

`0utlaw.xyz` blends two worlds:

1. **Blue Ridge Outdoors (*Outlaw Holler*)** — weathered timber trailhead signs, parchment field guides, topographic contours, blaze orange (`#ff6a13`), warm ink (`#23190f`), pine (`#2f4a32`), and ridge slate (`#2b3a44`).
2. **Crafted Software (`muse.0utlaw.xyz`)** — crisp engineering, terminal prompts (`~/0utlaw_`), technical writing, and sharp signal over noise.

The typeface should feel **carved, warm, and grounded** without turning into a novelty Western font — sturdy enough for a massive hero title (`0utlaw`) over the Blue Ridge sky, and crisp enough for HUD callouts, buttons, and section headings.

---

## Family Roadmap

| Family | Directory | Role | Target Replacement |
|---|---|---|---|
| **Outlaw Display** *(active)* | `families/display/` | Variable Slab Serif (`wght` 400–900) for hero titles, headings, HUD labels, field-guide headers | Replaces *Bitter Variable* on `0utlaw.xyz` |
| **Outlaw Mono** *(planned)* | `families/mono/` | Coding & terminal monospace with coding ligatures and matching slashed `0` | Replaces *JetBrains Mono* across `0utlaw.xyz`, `muse.0utlaw.xyz`, and terminals |
| **Outlaw Sans** *(planned)* | `families/sans/` | Humanist editorial & UI sans-serif for long-form posts and interface copy | Replaces *Inter Variable* across both sites |

---

## Outlaw Display — Typographic Specification (v0.1 Alpha)

### Vertical Metrics (1000 UPM)

| Metric | Value | Notes |
|---|---:|---|
| Units per Em (`UPM`) | `1000` | Clean decimal grid for parametric & manual editing |
| Ascender | `800` | Tall enough for crisp diacritics and generous line-box balance |
| Cap Height | `710` | Confident display presence |
| x-Height | `520` | High (~73% of cap height) for strong readability at HUD and button sizes |
| Descender | `-210` | Grounded descenders without excessive vertical spread |
| Optical Overshoot | `16` | Applied to curved tops/bottoms (`O, C, G, Q, S, U, 0, o, c, e, s`, etc.) |

### Variable Weight Axis (`wght`)

- **Masters**: `Regular` (`wght=400`) and `Black` (`wght=900`)
- **Named Instances**: `Regular (400)`, `Medium (500)`, `SemiBold (600)`, `Bold (700)`, `ExtraBold (800)`, `Black (900)`
- **Contrast**: Low-to-moderate sturdy slab contrast (horizontal strokes ~78–82% of vertical stems at Regular; ~72% at Black so bold counters stay open).

### Signature Details

1. **The Outlaw Zero (`0`)** — `0utlaw.xyz` currently styles the leading `0` in a separate monospace font so it never reads as an `O`. In **Outlaw Display**, the default `zero` (`U+0030`) carries an intentional diagonal slash directly in the slab-serif voice. An unslashed alternate (`zero.plain`) is available via OpenType `ss01`.
2. **Sturdy Slab Serifs** — Grounded rectangular slabs with crisp terminal weight that hold up both over 3D terrain HUDs and on parchment field-guide cards.
3. **Squarish Superellipse Bowls** — Rounds (`O, D, C, G, Q, o, b, d, p, q, 0`) use a warm superellipse tension (`kappa ≈ 0.58`) rather than sterile geometric circles, echoing carved trailhead lettering and vintage topo maps.
4. **Open Apertures** — Generous openings on `c, e, s, a, 3, 5, 6, 9` so heavy display weights (`800–900`) stay punchy instead of clogging up.

---

## Development Workflow

1. **Edit** parametric glyph definitions in `families/display/design/` (or edit canonical UFO 3 masters directly in `families/display/sources/`).
2. **Generate UFOs**: `make sources` writes clean UFO 3 masters + `.designspace`.
3. **Compile**: `make build` runs `fontmake` to produce Variable (`TTF` + `WOFF2`) and Static (`OTF`, `TTF`, `WOFF2`) binaries in `build/display/`.
4. **Inspect Live**: `make dev` watches sources, auto-rebuilds on save, and serves the interactive type-tester, Bezier node inspector, and `0utlaw.xyz` brand preview at `http://localhost:4390`.
5. **Proof & QA**: `make proof` renders HarfBuzz specimen sheets into `proofs/display/`; `make qa` runs structural interpolation checks + FontBakery.
