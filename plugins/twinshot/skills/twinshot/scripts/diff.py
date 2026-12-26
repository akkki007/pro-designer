#!/usr/bin/env python3
"""Compare a render with its reference image.

Prints the mean absolute difference (0-255), the share of pixels that differ by
more than --strong, and the worst horizontal strips so you know where to look.
Writes an amplified heatmap and a side-by-side image when asked.

  diff.py REF.png RENDER.png [--heatmap diff.png] [--side-by-side sbs.png]
          [--region X0 Y0 X1 Y1] [--strip 40] [--top 6] [--strong 40] [--json]

Images of different sizes are compared over their shared top-left area, with a warning.
"""
import argparse
import json
import sys

from PIL import Image, ImageChops, ImageOps


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ref")
    p.add_argument("render")
    p.add_argument("--region", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--strip", type=int, default=40, help="strip height in image px (default 40)")
    p.add_argument("--top", type=int, default=6, help="worst strips to list (default 6)")
    p.add_argument("--strong", type=int, default=40, help="per-pixel difference counted as strong (default 40)")
    p.add_argument("--heatmap")
    p.add_argument("--side-by-side")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    ref = Image.open(a.ref).convert("RGB")
    ren = Image.open(a.render).convert("RGB")
    warnings = []
    if ref.size != ren.size:
        warnings.append(f"size differs: reference {ref.width}x{ref.height}, render {ren.width}x{ren.height}; comparing the shared area")
        w, h = min(ref.width, ren.width), min(ref.height, ren.height)
        ref, ren = ref.crop((0, 0, w, h)), ren.crop((0, 0, w, h))
    if a.region:
        x0, y0, x1, y1 = a.region
        ref, ren = ref.crop((x0, y0, x1, y1)), ren.crop((x0, y0, x1, y1))
    offset_y = a.region[1] if a.region else 0

    diff = ImageChops.difference(ref, ren).convert("L")
    w, h = diff.size
    hist = diff.histogram()
    total = w * h
    mean = sum(i * c for i, c in enumerate(hist)) / total
    strong = sum(hist[a.strong + 1:]) / total

    strips = []
    for y in range(0, h, a.strip):
        s = diff.crop((0, y, w, min(h, y + a.strip)))
        sh = s.histogram()
        n = s.width * s.height
        strips.append({"y0": y + offset_y, "y1": min(h, y + a.strip) + offset_y,
                       "mean": round(sum(i * c for i, c in enumerate(sh)) / n, 2),
                       "strong_pct": round(100 * sum(sh[a.strong + 1:]) / n, 2)})
    worst = sorted(strips, key=lambda s: s["mean"], reverse=True)[: a.top]

    if a.heatmap:
        ImageOps.autocontrast(diff, cutoff=0).point(lambda v: min(255, v * 4)).save(a.heatmap)
    if a.side_by_side:
        sbs = Image.new("RGB", (w * 2 + 10, h), "white")
        sbs.paste(ref, (0, 0))
        sbs.paste(ren, (w + 10, 0))
        sbs.save(a.side_by_side)

    result = {"size": [w, h], "mean_abs_diff": round(mean, 3), "strong_pct": round(100 * strong, 3),
              "strong_threshold": a.strong, "worst_strips": worst, "warnings": warnings}
    if a.json:
        print(json.dumps(result))
        return
    for m in warnings:
        print(f"warning: {m}", file=sys.stderr)
    print(f"compared {w}x{h}px")
    print(f"mean abs diff: {mean:.3f} / 255")
    print(f"pixels differing by more than {a.strong}: {100 * strong:.3f}%")
    print("worst strips (image px):")
    for s in worst:
        print(f"  y {s['y0']}-{s['y1']}: mean {s['mean']:.2f}, strong {s['strong_pct']:.2f}%")


if __name__ == "__main__":
    main()
