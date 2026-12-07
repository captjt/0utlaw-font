# Outlaw Mono

A strict 600-unit fixed-pitch variable coding & terminal monospace (`wght` 400–800) built as the sibling to **Outlaw Display** for `0utlaw.xyz`, `muse.0utlaw.xyz`, and local terminals.

![Outlaw Mono v0.2.0 Specimen](../../docs/specimens/mono-specimen.png)

Download the full 4-page proof sheet: [mono-specimen.pdf](../../docs/specimens/mono-specimen.pdf)

## Highlights (v0.2.0)

- **Strict 600u cell width** on every glyph (`post.isFixedPitch = 1`, PANOSE monospace)
- **Full printable ASCII** (`U+0020`–`U+007E`) plus `·`, `–`, `—`
- **Zero alternates**: Outlaw slashed `0` by default, unslashed `zero.plain` (`ss01`), dotted `zero.dot` (`ss02`)
- **16 strict-grid `calt` coding ligatures**: 2-cell (`->`, `<-`, `=>`, `!=`, `==`, `<=`, `>=`, `::`, `&&`, `||`, `..`, `//`) and 3-cell (`===`, `!==`, `<->`, `...`) using unique 600u spacers so terminal columns never drift

## Commands

```sh
make sources FAMILY=mono
make build   FAMILY=mono
make proof   FAMILY=mono
make qa      FAMILY=mono
make dev     FAMILY=mono
```
