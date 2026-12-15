# Fawzar Azhagu

**அழகு** (Azhagu, "beauty") is an ornamental Tamil display typeface in Bold. It has heavy verticals with fine horizontals, pointed top terminals, sweeping tails and a teardrop-shaped புள்ளி (pulli). It is made for big type: posters, logos, banners, titles and invitations.

![Fawzar Azhagu specimen](documentation/FawzarAzhagu-Specimen.png)

## Character set

- the full Tamil Unicode block (72 characters) with complete Tamil OpenType shaping: conjuncts, vowel signs, Grantha letters, க்ஷ, ஸ்ரீ and Tamil numerals
- Latin (including Vietnamese and many African languages), Greek and Cyrillic in a matching bold serif
- 1,948 characters, 2,404 glyphs

![Tamil shaping proof](documentation/FawzarAzhagu-Tamil-Shaping.png)

## Download

- [FawzarAzhagu-Bold.ttf](fonts/ttf/FawzarAzhagu-Bold.ttf) for desktop apps
- [FawzarAzhagu-Bold.woff2](fonts/webfonts/FawzarAzhagu-Bold.woff2) for websites

```css
@font-face {
  font-family: "Fawzar Azhagu";
  src: url("FawzarAzhagu-Bold.woff2") format("woff2");
  font-weight: 700;
  font-display: swap;
}
```

## Building

```bash
python -m pip install -r requirements.txt
python scripts/build.py          # sources/base -> fonts/
python scripts/test_font.py      # coverage and shaping checks
python scripts/make_specimen.py  # documentation images
```

`scripts/build.py` holds the design: it merges the two Noto Serif base fonts in `sources/base/`, then reshapes every outline (stroke contrast, pointed terminals, the edited letters and the teardrop pulli) and sets names and metrics. `test_font.py` needs the HarfBuzz library installed on the system.

## Credits and license

Designed by Fawzar. Based on **Noto Serif Tamil Bold** (Indian Type Foundry, Tom Grace and the Monotype Design Team, © 2017 Google Inc.) and **Noto Serif Bold** (Monotype Design Team, © 2015 Google LLC), both under the SIL Open Font License.

Fawzar Azhagu is licensed under the [SIL Open Font License 1.1](OFL.txt). You can use it free in personal and commercial work, and bundle, modify and share it. You can't sell the font on its own.
