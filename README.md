# twinshot

**Give Claude a screenshot. Get its twin in code.** [See the site](https://twinshot.akkki.tech)

A Claude Code skill that rebuilds a UI from a reference image and **proves** the
match with numbers. It doesn't eyeball the image: it measures it, fits fonts by
real text width, traces logos to SVG, and loops render → diff → fix until line
wraps, positions and pixels line up.

Give it a link instead of an image and it **visits the site first**: it watches the load, drags,
flings, hovers and scrolls, measures the motion, then builds your page to feel the same.

Works with any web stack: Next.js, React, plain HTML/CSS, Tailwind.

## Install

**Any agent ([skills.sh](https://skills.sh))**

```
npx skills add akkki007/twinshot
```

**Claude Code (plugin marketplace)**

```
/plugin install twinshot --marketplace akkki007/twinshot
```

On Claude Code older than 2.1.275, use two steps:

```
/plugin marketplace add akkki007/twinshot
/plugin install twinshot@twinshot
```

**Claude.ai / Claude Desktop (upload a skill)**

Zip the `plugins/twinshot/skills/twinshot` folder and upload it under
Settings → Capabilities → Skills.

**Manual (Claude Code, personal)**

```
cp -r plugins/twinshot/skills/twinshot ~/.claude/skills/
```

## Requirements

- Python 3 with Pillow (`pip install pillow`)
- Google Chrome or Chromium (set `CHROME=/path/to/chrome` if it is not on `PATH`)

## Use

Give Claude a design image and ask, for example:

> Clone this design pixel perfect in Next.js.

> How close is http://localhost:3000 to this screenshot?

> Build my landing page inspired by https://example.com. I love how the cards drag.

## The workflow

1. **Intake:** reference at full resolution, target stack, viewport, branding check.
2. **Calibrate:** device pixel ratio and CSS viewport from an element of known size.
3. **Measure:** ink bands, edges, colours, radii and shadows into a spec, before any code.
4. **Fit type:** identify the font, then solve font-size and letter-spacing from measured widths.
5. **Assets:** trace marks to SVG; draw icons as SVG instead of font glyphs.
6. **Build:** tokens, semantic markup, fixed sizes only where the reference is fixed.
7. **Render, diff, fix:** same DPR render, worst strips first, paired band deltas, side-by-side review.
8. **Verify and report:** build checks, narrow viewport, final numbers.

### From an inspiration site

1. **Visit:** open it in Chrome, film the load, move the pointer, drag and fling, scroll, hover, click.
2. **Analyse:** name what makes it feel that way, with durations, easings, glide and friction.
3. **Build:** your words, brand and artwork, on its rhythm and physics. No copied code or art.
4. **Compare:** visit your page the same way and fix what differs.

## Scripts

| Script | What it does |
|---|---|
| `render.sh` | Headless Chrome screenshot at an exact CSS viewport and DPR, cropped to the reference |
| `bands.py` | Text-line and box detection; pairs reference and render lines and prints deltas |
| `diff.py` | Mean diff, strong-difference %, worst strips, heatmap, side-by-side |
| `fit_text.py` | Solves font-size or letter-spacing to hit a measured width, using real glyph ink |
| `trace_mark.py` | Turns a flat-colour logo crop into an SVG path in CSS px |
| `visit.py` | Uses a live site like a person and measures its motion; `--compare` checks your page against it |

Every script has `--help`.

## Responsible use

Clone designs you own or have permission to use, or treat third-party designs as
private study. Do not publish a copy of someone else's brand as theirs or as yours.
From an inspiration site, take ideas, rhythm and motion, not its code, words or artwork. If a site
blocks automated visits, `visit.py` stops there.

## License

MIT
