#!/usr/bin/env python3
"""Trace a solid-colour logo or mark from a raster crop into an SVG path.

  trace_mark.py IMAGE --region X0 Y0 X1 Y1 [--threshold 128] [--invert]
                [--tolerance 0.8] [--scale 1.4517] [--svg out.svg]

Pixels darker than THRESHOLD are ink (use --invert for a light mark on a dark
background). Every outline, holes included, becomes one subpath; fill-rule
"evenodd" makes holes work. The crop is upscaled (--upsample) before tracing for smoother
edges, and points are simplified (Douglas-Peucker, --tolerance in source image px) and divided by --scale so the viewBox is in CSS px. Prints the viewBox and
the path "d"; --svg also writes a standalone SVG to inspect.

Best for flat marks with clean edges. For gradients or photos, crop a PNG instead.
"""
import argparse
import sys

from PIL import Image


def outlines(mask, w, h):
    """Boundary loops along pixel edges, ink kept on the right of travel."""
    edges = {}

    def add(a, b):
        edges.setdefault(a, []).append(b)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if y == 0 or not mask[y - 1][x]:
                add((x, y), (x + 1, y))
            if x == w - 1 or not mask[y][x + 1]:
                add((x + 1, y), (x + 1, y + 1))
            if y == h - 1 or not mask[y + 1][x]:
                add((x + 1, y + 1), (x, y + 1))
            if x == 0 or not mask[y][x - 1]:
                add((x, y + 1), (x, y))
    loops = []
    while edges:
        start = next(iter(edges))
        loop, cur = [start], start
        while True:
            nxt = edges[cur].pop()
            if not edges[cur]:
                del edges[cur]
            if nxt == start:
                break
            loop.append(nxt)
            cur = nxt
            if cur not in edges:
                break
        loops.append(loop)
    return loops


def corners(loop):
    """Drop points in the middle of straight runs."""
    n = len(loop)
    keep = []
    for i in range(n):
        a, b, c = loop[i - 1], loop[i], loop[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) != 0:
            keep.append(b)
    return keep or loop


def rdp(points, eps):
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    dx, dy = x2 - x1, y2 - y1
    norm = (dx * dx + dy * dy) ** 0.5 or 1e-9
    best, idx = 0.0, 0
    for i in range(1, len(points) - 1):
        px, py = points[i]
        d = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / norm
        if d > best:
            best, idx = d, i
    if best <= eps:
        return [points[0], points[-1]]
    return rdp(points[: idx + 1], eps)[:-1] + rdp(points[idx:], eps)


def simplify_closed(loop, eps):
    if len(loop) < 4:
        return loop
    # split at the point farthest from loop[0] so both halves are open polylines
    far = max(range(len(loop)), key=lambda i: (loop[i][0] - loop[0][0]) ** 2 + (loop[i][1] - loop[0][1]) ** 2)
    a = rdp(loop[: far + 1], eps)
    b = rdp(loop[far:] + [loop[0]], eps)
    return a[:-1] + b[:-1]


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image")
    p.add_argument("--region", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--threshold", type=int, default=128)
    p.add_argument("--invert", action="store_true", help="ink is lighter than the background")
    p.add_argument("--tolerance", type=float, default=0.8)
    p.add_argument("--scale", type=float, default=1.0, help="image px per CSS px (the DPR)")
    p.add_argument("--min-area", type=int, default=4, help="ignore specks smaller than this many source px")
    p.add_argument("--upsample", type=int, default=4, help="smooth edges by tracing an N-times upscaled crop (default 4; 1 = off)")
    p.add_argument("--svg")
    a = p.parse_args()

    im = Image.open(a.image).convert("L")
    if a.region:
        im = im.crop(tuple(a.region))
    up = max(1, a.upsample)
    if up > 1:
        im = im.resize((im.width * up, im.height * up), Image.LANCZOS)
    scale = a.scale * up
    w, h = im.size
    px = im.load()
    mask = [[(px[x, y] > a.threshold) if a.invert else (px[x, y] < a.threshold) for x in range(w)] for y in range(h)]
    ink = sum(map(sum, mask))
    if ink == 0:
        sys.exit("no ink found: adjust --region, --threshold or --invert")

    # tight bounding box of the ink, so the viewBox hugs the mark
    ys = [y for y in range(h) if any(mask[y])]
    xs = [x for x in range(w) if any(mask[y][x] for y in range(h))]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs) + 1, max(ys) + 1

    parts = []
    for loop in outlines(mask, w, h):
        area = abs(sum(loop[i][0] * loop[(i + 1) % len(loop)][1] - loop[(i + 1) % len(loop)][0] * loop[i][1] for i in range(len(loop)))) / 2
        if area < a.min_area * up * up:
            continue
        pts = simplify_closed(corners(loop), a.tolerance * up)
        if len(pts) < 3:
            continue
        coords = [(fmt((x - bx0) / scale), fmt((y - by0) / scale)) for x, y in pts]
        parts.append("M" + " L".join(f"{x} {y}" for x, y in coords) + "Z")
    d = "".join(parts)
    vw, vh = fmt((bx1 - bx0) / scale), fmt((by1 - by0) / scale)
    print(f'viewBox="0 0 {vw} {vh}"  ({len(parts)} subpaths, {len(d)} chars)')
    print(f'<path fill="currentColor" fill-rule="evenodd" d="{d}"/>')
    if a.svg:
        with open(a.svg, "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}">'
                    f'<path fill="#000" fill-rule="evenodd" d="{d}"/></svg>\n')
        print(f"wrote {a.svg}")


if __name__ == "__main__":
    main()
