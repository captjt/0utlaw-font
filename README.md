# Outlaw

A custom open-source typeface superfamily designed for **[0utlaw.xyz](https://0utlaw.xyz)** (*Outlaw Holler*) and **[muse.0utlaw.xyz](https://muse.0utlaw.xyz)**.

- **Outlaw Display** *(v0.2.0 — active)*: Variable slab-serif (`wght` 400–900) inspired by Blue Ridge trailhead timber signs, field-guide typography, and clean engineering — featuring a signature slashed `0` built natively into the default numeral (with unslashed `zero.plain` via OpenType `ss01`).
- **Outlaw Sans** *(v0.2.0 — active)*: 3-master variable humanist editorial & UI sans-serif (`wght` 300–800: Light, Regular, ExtraBold) with full printable ASCII, smart quotes & ellipsis, `fi`/`fl` editorial ligatures (`liga`), optical round/straight kerning, and Outlaw slashed `0` via `zero`/`ss01`.
- **Outlaw Mono** *(v0.2.0 — active)*: Strict 600-unit fixed-pitch variable coding & terminal monospace (`wght` 400–800) with full printable ASCII, slashed/plain/dotted zero alternates (`ss01`/`ss02`), and 16 grid-locked `calt` coding ligatures (`->`, `<-`, `<->`, `=>`, `!=`, `!==`, `==`, `===`, `<=`, `>=`, `::`, `&&`, `||`, `..`, `...`, `//`).

See [docs/DESIGN-BRIEF.md](docs/DESIGN-BRIEF.md) for the typographic specification, metrics, and brand direction.

---

## Local Font-Dev Setup

### Requirements

- **Python 3.12+** & **[uv](https://docs.astral.sh/uv/)** (manages `fontmake`, `fonttools`, `ufoLib2`, `skia-pathops`, `fontbakery`, `pillow`, `watchfiles`)
- **[Bun](https://bun.sh/)** (runs the live type-tester & Bezier inspector)
- **HarfBuzz CLI** (`hb-view`, `hb-shape`, e.g. `brew install harfbuzz`) for CLI proof rendering

### Quickstart

```sh
make setup      # Install Python font toolchain into .venv via uv
make sources    # Generate canonical UFO 3 masters + Designspace
make build      # Compile Variable (TTF/WOFF2) + Static (OTF/TTF/WOFF2) fonts
make proof      # Render HarfBuzz PNG & PDF proof sheets into proofs/display/
make qa         # Run interpolation checks, HarfBuzz feature checks & FontBakery
make dev        # Start watch-rebuild + live type-tester at http://127.0.0.1:4390
```

Target a sibling family later with `FAMILY=mono` or `FAMILY=sans` (e.g. `make build FAMILY=mono`).

---

## Repository Layout

```
0utlaw-font/
├── docs/DESIGN-BRIEF.md         # Brand & typographic spec
├── families/
│   ├── display/
│   │   ├── family.toml          # Family metadata, axes, proof strings
│   │   ├── features/main.fea    # OpenType features (ss01, zero, case, aalt)
│   │   ├── design/              # Parametric Python Bezier/UFO source generator
│   │   └── sources/             # Canonical UFO 3 masters + Designspace
│   ├── sans/                    # Outlaw Sans (3-master editorial & UI sans)
│   └── mono/                    # Outlaw Mono (600u coding monospace + 16 ligatures)
├── scripts/
│   ├── build.py                 # fontmake + woff2 + inspector JSON compiler
│   ├── proof.py                 # HarfBuzz hb-view/hb-shape proof sheet generator
│   ├── qa.py                    # Master interpolation checks + FontBakery QA
│   └── watch.py                 # Live rebuild watcher
└── tools/tester/                # Bun live type-tester, Bezier inspector & 0utlaw.xyz preview
```

---

## Licenses

- **Font files & UFO sources**: [SIL Open Font License 1.1](OFL.txt) (Reserved Font Name: `Outlaw`)
- **Build scripts, generators & type-tester tooling**: [MIT License](LICENSE-CODE)
