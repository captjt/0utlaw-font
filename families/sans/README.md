# Outlaw Sans

A 3-master variable humanist editorial & UI sans-serif (`wght` 300–800: Light, Regular, ExtraBold) built to pair with **Outlaw Display** and **Outlaw Mono** across `0utlaw.xyz` and `muse.0utlaw.xyz`.

![Outlaw Sans v0.1.0 Specimen](../../docs/specimens/sans-specimen.png)

Download the full 4-page proof sheet: [sans-specimen.pdf](../../docs/specimens/sans-specimen.pdf)

## Highlights (v0.1.0)

- **3-master variable interpolation** (`Light 300` → `Regular 400` → `ExtraBold 800`, 6 static weights + variable TTF/WOFF2)
- **Shared superfamily vertical metrics** (`1000 UPM`, `asc 800`, `cap 710`, `desc -210`) so headings, body prose, and inline `Outlaw Mono` code align on one baseline
- **107 glyphs**: full printable ASCII (`U+0020`–`U+007E`), editorial punctuation (`–`, `—`, `·`, `‘`, `’`, `“`, `”`, `…`), standard `fi`/`fl` editorial ligatures (`liga`), and proportional kerning
- **Editorial zero**: unslashed `0` by default for prose, with Outlaw's slashed `zero.slash` via OpenType `zero` or `ss01`

## Commands

```sh
make sources FAMILY=sans
make build   FAMILY=sans
make proof   FAMILY=sans
make qa      FAMILY=sans
make dev     FAMILY=sans
```
