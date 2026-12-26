# Gotchas seen in practice

| Symptom | Cause | Fix |
|---|---|---|
| Render did not change after an edit | Old server still serving (Next.js keeps `next-server` alive after `next start` is killed) | Kill the server process tree (for Next.js, both `next start` and `next-server`), rebuild, then confirm the change appears in the HTML or the screenshot |
| Lines wrap differently | Different font metrics, or size and letter-spacing guessed | `fit_text.py` per style; check that the same font file is loaded |
| One word jumps to the previous line | Container fractionally wider than the reference | Adjust padding by under 1.5px (for example add 1.4px right padding) |
| Arrow or symbol a different length | Glyph from the text font (`→`, `•`, `×`) | Inline SVG with measured length and stroke |
| Button label 0.5px low | Tailwind preflight sets `line-height: 1.5` on buttons and inputs | `leading-[normal]` or an explicit line-height on the button |
| Stroke too thick on an SVG `<use>` | `vector-effect` on `<use>` is not applied to the referenced shape | Put `vector-effect` and the stroke width on the shape itself, or inline the path |
| Fonts render as the fallback in the screenshot | Screenshot taken before webfonts loaded | Keep `--wait` (virtual time) ≥ 3000ms; self-host fonts (`next/font`, local files) |
| Render is a few px narrower or has a strip on the right | Scrollbar | `render.sh` passes `--hide-scrollbars`; also check `overflow` on the body |
| Diff stays at about 3-6 even when everything looks right | Anti-aliasing, JPEG noise, sub-pixel text positioning | Stop when band deltas are within 1-2 px and strips are flat; do not chase noise |
| Everything is offset by a constant | Wrong dpr or crop origin | Re-calibrate (step 2); compare the first band's top |
| Colours slightly off everywhere | Reference has a colour profile or JPEG shift | Sample flat areas and take the mode, not one pixel; compare in the same colour space (PNG, sRGB) |
| Traced logo looks blocky | Tiny source mark | Use the official SVG, or raise `--upsample`, or set the wordmark in the matching font |
| `bands.py` merges two lines into one band | Low threshold catching a gradient or guide lines | Raise `--threshold` or narrow the region so its left column is plain background |
| Hover and active states not covered | Diff only sees the static state | `visit.py` measures hover; check pressed and focus states manually and note what is unverified |
| `visit.py` says a canvas drag moved nothing | The movement is drawn inside the canvas, not made of elements | Read the drag film strip; time it from the frame stamps |
| `visit.py` finds nothing to drag, but the page has something | It only looks at the first screen, for grab cursors, sliders and `touch-action: none` | Drag it with your own browser tool, or ask for a recording |
