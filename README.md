# Ovelepare

**Ovelepare** is an original constructed script (conscript) and geometric display typeface project designed by **Kkitut**, accompanied by **Overlepare-Latin**, a matching inline/geometric Latin display family sharing Ovelepare's visual DNA, numerals, and punctuation.

Both font families span **9 weights (`100 Thin` to `900 Black`)**, include full **`A–Z` / `a–z`**, **`0–9`**, and **83 shared punctuation/symbol glyphs**, and are released under the **SIL Open Font License 1.1**. `Overlepare-Latin` adds **191 accented and extra Latin letters**.

---

## Font Families

### 1. `Ovelepare` (Constructed Script)
A dual-case conscript built from a unified geometric grammar:
- **Uppercase (`A–Z`)**: Mostly rounded, closed silhouettes built from true `1:1` circular arcs and companion concentric curves/bars.
- **Lowercase (`a–z`)**: Angular, open forms echoing their uppercase counterparts using strict `0° / 45° / 90°` straight strokes.
- **Phonetic & Compound Roots**: Letters sharing initial pronunciation or articulatory families share structural motifs (e.g., `E` / `F`, `F` / `V`, `P` / `B`, `M` / `N`, `S` / `Z`, `T` / `D`), while rare/compound letters like `J` abstract multiple motifs into minimal strokes (`<= 4` strokes, `<= 1` round loop, `<= 2` disconnected parts per glyph).
- **Shared Digits & Symbols**: `0–9` built from a consistent circular bowl radius (`R`) and `0° / 45° / 90°` straights, paired with square-dot punctuation (`. , ! ? : ; …`) and line-only quotation marks (`' " ‘ ’ “ ”`).
- **Full Symbol Set (83)**: Basic punctuation plus the rest of ASCII, currency (`$ € £ ¥ ¢`), typographic marks (`« » ¡ ¿ § ¶ † ‡ © ® ™ № ‰`), maths (`± × ÷ ≠ ≈ ≤ ≥ ∞`), arrows (`← → ↑ ↓`) and shapes (`◆ ◇ ★ ☆`). `$` and `№` contain the `S` and `N` of `Overlepare-Latin`.

![Ovelepare Board](assets/Ovelepare/design.png)

![Ovelepare Weights Specimen](assets/Ovelepare/weights_specimen.png)

<details>
<summary>More Ovelepare Previews (700 Bold, 900 Black, &amp; Quotes Showcase)</summary>

![Ovelepare 700 Bold](assets/Ovelepare/uppercase_04_700_bold.png)

![Ovelepare 900 Black](assets/Ovelepare/uppercase_06_900_black.png)

![Ovelepare Quotes Showcase](assets/Ovelepare/quotes_showcase.png)

</details>

---

### 2. `Overlepare-Latin` (Inline Geometric Latin Display)
A readable Latin display counterpart translating Ovelepare's inline double-stroke, crescent, and geometric cutout personality directly into `A–Z`:
- **Uppercase (`A–Z`)**: True `1:1` circular curves, inline companion double strokes/crescents (with inner weight compensation above Bold so channels stay open through `900 Black`), `Ovelepare`-inspired `G`, `T`, and `V`, and optically proportioned diagonal angles on `V`, `X`, and `Z`.
- **Lowercase (`a–z`)**: Strictly angular forms built exclusively from `0° / 45° / 90°` straight strokes (zero curves), pairing user-sketched inline double walls (`a–l`) with `Ovelepare`-inspired `m–z` geometry and square dots on `i` and `j`.
- **Shared Numerals & Punctuation**: Identical `0–9` numerals and all 83 symbols of `Ovelepare` across all 9 weights.
- **Accented Letters (191)**: All Latin-1 letters, Latin Extended-A (except the rarely used `ĸ`, `ŉ`, `ſ`) and the Romanian `Ș ș Ț ț`. Marks use the font's own shapes: square dots, 45° slashes and square commas, with true circles on capitals and angular forms on lowercase. Accented letters keep the spacing and kerning of their base letter.

![Overlepare-Latin Board](assets/Overlepare-Latin/design.png)

![Overlepare-Latin Weights Specimen](assets/Overlepare-Latin/weights_specimen.png)

<details>
<summary>More Overlepare-Latin Previews (700 Bold, 900 Black, &amp; Quotes Showcase)</summary>

![Overlepare-Latin 700 Bold](assets/Overlepare-Latin/uppercase_04_700_bold.png)

![Overlepare-Latin 900 Black](assets/Overlepare-Latin/uppercase_06_900_black.png)

![Overlepare-Latin Quotes Showcase](assets/Overlepare-Latin/quotes_showcase.png)

</details>

---

## Weights & Metrics

Both families ship 9 weights, as static fonts and as one variable font with a `wght` axis from `100` to `900` (`unitsPerEm = 1000`, `capHeight = 700`, `xHeight = 560`, `ascent = 900`, `descent = -250`) with optical sidebearings and GPOS kerning:

| Weight | Name | Stroke (160-unit cap) |
|---|---|---|
| `100` | Thin | `4.0` |
| `200` | ExtraLight | `6.5` |
| `300` | Light | `9.5` |
| `400` | Regular | `13.0` |
| `500` | Medium | `16.0` |
| `600` | SemiBold | `19.0` |
| `700` | Bold | `22.0` |
| `800` | ExtraBold | `25.0` |
| `900` | Black | `28.0` |

---

## Font Files

Each family has the same `fonts/` folder, with four kinds of font. `<Family>` is `Ovelepare` or `Overlepare-Latin`:

```text
fonts/
├── static/
│   ├── otf/                                # <Family>-100-Thin.otf ... <Family>-900-Black.otf
│   └── ttf/                                # <Family>-100-Thin.ttf ... <Family>-900-Black.ttf
├── variable/
│   └── <Family>Variable.ttf                # wght 100-900, default 400, 9 named weights
└── web/
    ├── static/
    │   ├── woff2/                          # <Family>-100-Thin.woff2 ... <Family>-900-Black.woff2
    │   └── <family>.css                    # ovelepare.css or overlepare-latin.css
    └── variable/
        ├── woff2/<Family>Variable.woff2
        └── <family>-variable.css           # ovelepare-variable.css or overlepare-latin-variable.css
```

| Format | Use it for |
|---|---|
| Static `.otf` | Design and print apps (cubic CFF outlines) |
| Static `.ttf` | Office apps and general system use (TrueType outlines) |
| Variable `.ttf` | Apps with variable font support: any weight from one file |
| `.woff2` + CSS | Websites, static or variable |

### Use on a Website

Copy the `web/static/` or `web/variable/` folder and link its stylesheet:

```html
<link rel="stylesheet" href="fonts/web/variable/overlepare-latin-variable.css">
<style>
  h1 { font-family: "Overlepare-Latin Variable", sans-serif; font-weight: 650; }
</style>
```

The static stylesheets use the family names `Ovelepare` and `Overlepare-Latin`; the variable ones use `Ovelepare Variable` and `Overlepare-Latin Variable`.

---

## Repository Structure

```text
.
├── LICENSE.md                  # SIL Open Font License 1.1 (Copyright 2026 Kkitut)
├── README.md
├── requirements.txt
├── .gitignore
├── Ovelepare/
│   ├── design.figcraft         # Native FigCraft vector board
│   ├── fonts/                  # static/ (otf, ttf), variable/ and web/ (woff2, css)
│   └── src/                    # Parametric stroke, font, FigCraft, and check scripts
├── Overlepare-Latin/
│   ├── design.figcraft         # Native FigCraft vector board
│   ├── fonts/                  # static/ (otf, ttf), variable/ and web/ (woff2, css)
│   └── src/                    # Latin glyph definitions, builder, and geometry checks
├── assets/                     # Tracked showcase visuals used in README.md
│   ├── Ovelepare/
│   └── Overlepare-Latin/
└── previews/                   # Git-ignored local QA & per-section build renders
    ├── Ovelepare/
    └── Overlepare-Latin/
```

---

## Building from Source

Install the Python dependencies listed in `requirements.txt`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional tools for regenerating `.figcraft` boards and headless PNG specimens:
- `figcraft-cli` (or set `FIGCRAFT_CLI=/path/to/figcraft-cli`)
- `google-chrome` (headless specimen rendering)

### Build & Verify `Ovelepare`

```bash
python Ovelepare/src/fam.py              # outlines of all weights (outlines.json, git-ignored)
python Ovelepare/src/mkfont.py           # every font format, written to Ovelepare/fonts/
python Ovelepare/src/build_figcraft.py   # design board
python Ovelepare/src/render_showcase.py  # specimen images
python Ovelepare/src/check.py            # glyph geometry and all font files
```

### Build & Verify `Overlepare-Latin`

```bash
python Overlepare-Latin/src/build.py        # everything
python Overlepare-Latin/src/build.py fonts  # or only the fonts (also: board, showcase)
python Overlepare-Latin/src/check.py        # glyph geometry and all font files
```

In the variable fonts all 9 static weights are masters, so the named weights match the static fonts. `Ovelepare/src/interpolate.py` puts matching points on the outlines of all weights so that they blend cleanly.

---

## License & Author

- **Designer / Author**: **Kkitut**
- **License**: [SIL Open Font License, Version 1.1](LICENSE.md)
  - Reserved Font Names: `Ovelepare`, `Overlepare-Latin`
