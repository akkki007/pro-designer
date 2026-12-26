# Measuring the reference

## Calibration

1. Read the image size (`python3 -c "from PIL import Image; print(Image.open('ref.png').size)"`).
2. Find an anchor with a known CSS width:
   - an email card (usually 600px), a frame (1440, 1280, 1920), a phone (375, 390, 393, 430);
   - otherwise, assume a common viewport for the image width (for example 2880px → 1440 at dpr 2).
3. `dpr = anchor image px / anchor CSS px`. Check it against a second element: body text of 14-16px should come out at a plausible size.
4. The render command uses `--width image_w/dpr --height image_h/dpr --dpr dpr --crop image_w x image_h+0+0`. Chrome rounds the window size, so crop to the exact reference size.

Fractional dprs such as 1.4517 are normal for screenshots taken at browser zoom or scaled exports. Use the measured value, not a rounded one.

## Probing pixels

`bands.py` finds horizontal runs of rows that contain ink. Choose the region so that its **left column is plain background**, because the background is sampled there on each row.

```bash
scripts/bands.py ref.png --region 585 470 1290 760 --threshold 60 --dpr 1.4517
```

- Low threshold (15-30): light text, subtle borders, text on gradients. It can also catch gradients and guides, so narrow the region if bands merge.
- High threshold (60-90): dark text on light background, ignoring faint decorations.
- `--gap N` merges bands separated by up to N blank rows (useful for icons made of separate pieces).

For a single edge, probe one row or column inline:

```python
from PIL import Image
px = Image.open("ref.png").convert("RGB").load()
row = 1495
print([(x, px[x, row]) for x in range(600, 900) if px[x, row] != px[x - 1, row]])  # colour changes along a row
```

Colour changes along a row give box edges, borders and button sides. Along a column they give section boundaries, card tops and shadow falloff.

## Colours

- Sample the middle of flat areas. Several pixels agreeing beats a single sample.
- JPEG references shift colours by a few units; take the most common value in a 5x5 patch.
- For gradients, sample both ends and the midpoint, and note the direction.
- Shadows: measure how many px the darkening spans and its darkest value next to the box. Rebuild it as a `box-shadow` blur and opacity, then compare strips.

## Spec template

```markdown
# Spec: <name>   dpr 1.4517   viewport 1275 x 1378 CSS px

## Tokens
| token | value | source (image px) |
|---|---|---|
| --bg | #f5f5f4 | (20, 20) |
| --text | #0a0a0a | body glyph cores |
| --accent | #3b82f6 | button face (700, 1495) |

## Layout (CSS px)
| block | top | height | left | width | notes |
|---|---|---|---|---|---|
| card | 70 | 1240 | 337.5 | 600 | radius 12, 1px border #e5e5e5 |

## Text
| block | lines | line tops (css) | widest ink width | font | size | weight | ls | line-height |
|---|---|---|---|---|---|---|---|---|
| h1 | 2 | 172.2, 196.0 | 425.7 | Inter | fit | 600 | fit | 23.8 |

## Assets
| asset | how | notes |
|---|---|---|
| logo | trace_mark.py region ... | white on #08101f |
```
