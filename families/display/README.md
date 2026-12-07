# Outlaw Display

A variable slab-serif (`wght` 400–900) inspired by Blue Ridge trailhead timber signs and field-guide typography for `0utlaw.xyz`.

![Outlaw Display v0.1.0 Specimen](../../docs/specimens/display-specimen.png)

Download the full 4-page proof sheet: [display-specimen.pdf](../../docs/specimens/display-specimen.pdf)

## Highlights (v0.1.0)

- **Variable weight axis (`wght` 400–900)**: `Regular` → `Black`, 6 static weights + variable TTF/WOFF2
- **91 glyphs**: Basic Latin (`A–Z`, `a–z`, `0–9`), punctuation, brand symbols, and display kerning
- **Signature Outlaw Zero**: slashed `0` by default for native `0utlaw` typesetting, with unslashed `zero.plain` via `ss01`

## Commands

```sh
make sources FAMILY=display
make build   FAMILY=display
make proof   FAMILY=display
make qa      FAMILY=display
make dev     FAMILY=display
```
