# Outlaw

A custom open-source typeface superfamily designed for **[0utlaw.xyz](https://0utlaw.xyz)** (*Outlaw Holler*) and **[muse.0utlaw.xyz](https://muse.0utlaw.xyz)**.

- **Outlaw Display** *(v0.1.0)*: Variable slab-serif (`wght` 400–900) inspired by Blue Ridge trailhead timber signs, field-guide typography, and clean engineering — featuring a signature slashed `0` built natively into the default numeral (with unslashed `zero.plain` via OpenType `ss01`).
- **Outlaw Sans** *(v0.1.0)*: 3-master variable humanist editorial & UI sans-serif (`wght` 300–800: Light, Regular, ExtraBold) with full printable ASCII, smart quotes & ellipsis, `fi`/`fl` editorial ligatures (`liga`), optical round/straight kerning, and Outlaw slashed `0` via `zero`/`ss01`.
- **Outlaw Mono** *(v0.1.0)*: Strict 600-unit fixed-pitch variable coding & terminal monospace (`wght` 400–800) with full printable ASCII, slashed/plain/dotted zero alternates (`ss01`/`ss02`), and 16 grid-locked `calt` coding ligatures (`->`, `<-`, `<->`, `=>`, `!=`, `!==`, `==`, `===`, `<=`, `>=`, `::`, `&&`, `||`, `..`, `...`, `//`).

See [docs/DESIGN-BRIEF.md](docs/DESIGN-BRIEF.md) for the typographic specification, shared 1000 UPM vertical metrics, and brand direction.

---

## Install

### macOS via Homebrew (tracks GitHub Releases)

```sh
brew tap captjt/0utlaw-font https://github.com/captjt/0utlaw-font
brew trust captjt/0utlaw-font
brew install --cask font-outlaw
```

To update whenever a new release ships:

```sh
brew upgrade --cask font-outlaw
```

### Manual Download

Download the latest archives (`outlaw-v*.zip` or individual family zips) from **[GitHub Releases](https://github.com/captjt/0utlaw-font/releases/latest)**.

---

## Specimens (v0.1.0)

Each family includes a 4-page HarfBuzz-rendered PDF specimen (brand sheet, size/weight waterfall, spacing & kerning proof, and complete glyph repertoire).

### Outlaw Display — [Full 4-page Specimen PDF](docs/specimens/display-specimen.pdf)

![Outlaw Display v0.1.0 Specimen](docs/specimens/display-specimen.png)

### Outlaw Sans — [Full 4-page Specimen PDF](docs/specimens/sans-specimen.pdf)

![Outlaw Sans v0.1.0 Specimen](docs/specimens/sans-specimen.png)

### Outlaw Mono — [Full 4-page Specimen PDF](docs/specimens/mono-specimen.pdf)

![Outlaw Mono v0.1.0 Specimen](docs/specimens/mono-specimen.png)

---

## Local Font-Dev Setup

### Requirements

- **Python 3.12+** & **[uv](https://docs.astral.sh/uv/)** (manages `fontmake`, `fonttools`, `ufoLib2`, `skia-pathops`, `fontbakery`, `pillow`, `watchfiles`)
- **[Bun](https://bun.sh/)** (runs the live type-tester & Bezier inspector)
- **HarfBuzz CLI** (`hb-view`, `hb-shape`, e.g. `brew install harfbuzz`) for CLI proof rendering

### Quickstart

```sh
make setup                  # Install Python font toolchain into .venv via uv
make sources FAMILY=display # Generate canonical UFO 3 masters + Designspace
make build   FAMILY=display # Compile Variable (TTF/WOFF2) + Static (OTF/TTF/WOFF2)
make proof   FAMILY=display # Render HarfBuzz PNG & PDF proof sheets into proofs/
make specimens              # Refresh published PNG & PDF specimens in docs/specimens/
make release VERSION=0.1.0  # Build, QA, and package downloadable zips into dist/
make qa      FAMILY=display # Run interpolation checks, HarfBuzz feature checks & FontBakery
make dev                    # Start watch-rebuild + live type-tester at http://127.0.0.1:4390
```

Swap `FAMILY=display` for `FAMILY=sans` or `FAMILY=mono` to target any sibling family. Pushing a `v*` git tag (e.g. `git tag v0.1.0 && git push origin v0.1.0`) triggers [`.github/workflows/release.yml`](.github/workflows/release.yml) to build, QA, and publish downloadable archives automatically.

---

## Repository Layout

```
0utlaw-font/
├── docs/
│   ├── DESIGN-BRIEF.md          # Brand & typographic spec
│   └── specimens/               # Published PNG & multi-page PDF specimens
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
│   ├── proof.py                 # HarfBuzz hb-view/hb-shape proof & specimen publisher
│   ├── qa.py                    # Master interpolation checks + FontBakery QA
│   └── watch.py                 # Live rebuild watcher
└── tools/tester/                # Bun live type-tester, Bezier inspector & 0utlaw.xyz preview
```

---

## Licenses

- **Font files & UFO sources**: [SIL Open Font License 1.1](OFL.txt) (Reserved Font Name: `Outlaw`)
- **Build scripts, generators & type-tester tooling**: [MIT License](LICENSE-CODE)
