# pixel-clone

Rebuilds a UI from a reference image (screenshot, mockup, email or landing page)
and proves the match with numbers. The skill calibrates the image's device pixel
ratio, measures text lines and edges, fits font size and letter-spacing from real
glyph widths in Chrome, traces logos to SVG, then loops render, diff and fix until
line wraps, positions and pixels line up. Works with Next.js, React, HTML/CSS and Tailwind.

Needs Python 3 with Pillow and Google Chrome or Chromium. Ask Claude to "clone this
design pixel perfect" with an image attached, or to compare a running page with a
screenshot. Install:

    /plugin install pixel-clone --marketplace akkki007/pro-designer

See the repository README for the full workflow and scripts.
