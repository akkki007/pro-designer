# Typography

## Identify the family

1. Look at distinctive glyphs at high zoom: `a` (single or double storey), `g`, `R` leg, `t` top, `1`, `%`, `&`, digits.
2. Shortlist 2-3 families (system UI stacks, Inter, Geist, SF Pro, Roboto, Figtree, Manrope, DM Sans, Söhne lookalikes and so on).
3. Confirm by width. Run `fit_text.py` with the same line for each candidate at a fixed letter-spacing of 0. The right family gives a plausible round size (15.0, 16.0) for every block. A wrong family gives odd sizes that disagree between blocks.
4. If the exact font is commercial or unavailable, say so. Pick the closest licensed alternative and fit widths so wraps still match.

## Fit widths

`fit_text.py` measures **ink** width (first to last inked pixel), the same thing `bands.py` measures. Targets are CSS px: `band width / dpr`.

```json
{
  "family": "Inter",
  "fontFile": "/path/to/InterVariable.ttf",
  "items": [
    {"id": "lead", "text": "exact text of the widest line", "weight": 400, "width": 450.5, "fontSize": 15},
    {"id": "h2", "text": "exact text of a heading line", "weight": 600, "width": 388.5, "letterSpacing": -0.014}
  ]
}
```

- Copy the line's text exactly as it appears in the reference, including punctuation.
- With `fontSize`, it solves letter-spacing (em). With `letterSpacing`, it solves font-size.
- Typical loop: solve the size with ls 0, round the size, then solve ls at the rounded size.
- Load the font the build will use, via `fontFile` or `stylesheet`. If the script cannot load it, it stops instead of measuring a fallback font.
- Variable fonts with an optical-size axis (Inter `opsz`) change shape with size. Fit at the final size, and make the build use the same axis settings (`font-optical-sizing`, `font-variation-settings`).

## Line-height and vertical rhythm

- Line pitch = difference between consecutive band tops, ÷ dpr. That is the `line-height` in px.
- The first line's band top sits below the box top by (line-height − cap/x-height ink)/2 plus the font's ascent offset. Match it by comparing band tops after rendering, and adjust margins rather than the line-height.
- Paragraph spacing = gap between the last band of one block and the first band of the next, minus the half-leading on each side.

## When wraps still differ

- A line is too long by a word: reduce letter-spacing by 0.001-0.003em or the container width by under 1.5px. Never insert `<br>`.
- One block wraps early only in the render: check `padding` sub-pixels, scrollbar width (`--hide-scrollbars` in the render) and `text-wrap: balance/pretty` (these change wraps).
- Weight looks right but widths are off: check `font-synthesis`, the loaded weight, and `font-feature-settings` (tabular numbers, `ss01`).
