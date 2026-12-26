# twinshot

Rebuilds a UI from a reference image (screenshot, mockup, email or landing page)
and proves the match with numbers. The skill calibrates the image's device pixel
ratio, measures text lines and edges, fits font size and letter-spacing from real
glyph widths in Chrome, traces logos to SVG, then loops render, diff and fix until
line wraps, positions and pixels line up. Works with Next.js, React, HTML/CSS and Tailwind.

Give it a website link as inspiration and it visits the site first: it drags, hovers and
scrolls it, measures the motion, builds your page to those numbers and compares the two.

Needs Python 3 with Pillow and Google Chrome or Chromium. Ask Claude to "clone this
design pixel perfect" with an image attached, or to compare a running page with a
screenshot. Install:

    /plugin install twinshot --marketplace akkki007/twinshot

See the repository README for the full workflow and scripts.
