#!/usr/bin/env python3
"""Find horizontal ink bands (text lines, rules, boxes) inside a region.

A row belongs to a band when any pixel differs from the region's background by
more than THRESHOLD (sum of RGB differences). Each band prints its top, bottom,
height and left/right ink edges, in image pixels and (with --dpr) CSS px.

  bands.py IMAGE --region X0 Y0 X1 Y1 [--threshold 60] [--dpr 1.4517] [--gap 1]
  bands.py REF --against RENDER --region ...   # pairs bands and prints deltas
  bands.py IMAGE ... --json                    # machine-readable

The background is sampled at the region's left edge on each row, so pick a
region whose left column is plain background.
"""
import argparse
import json
import sys

from PIL import Image


def scan(path, region, threshold, gap):
    im = Image.open(path).convert("RGB")
    px = im.load()
    x0, y0, x1, y1 = region
    if x1 > im.width or y1 > im.height:
        sys.exit(f"{path}: region {region} exceeds image {im.width}x{im.height}")
    bands, cur, blank = [], None, 0
    for y in range(y0, y1):
        bg = px[x0, y]
        xs = [x for x in range(x0, x1) if sum(abs(a - b) for a, b in zip(px[x, y], bg)) > threshold]
        if xs:
            if cur is None:
                cur = [y, y, min(xs), max(xs)]
            else:
                cur[1] = y
                cur[2] = min(cur[2], min(xs))
                cur[3] = max(cur[3], max(xs))
            blank = 0
        elif cur is not None:
            blank += 1
            if blank > gap:
                bands.append(cur)
                cur, blank = None, 0
    if cur is not None:
        bands.append(cur)
    return [{"top": t, "bottom": b, "height": b - t + 1, "left": l, "right": r, "width": r - l + 1} for t, b, l, r in bands]


def css(v, dpr):
    return f"{v / dpr:.1f}" if dpr else ""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image")
    p.add_argument("--region", nargs=4, type=int, required=True, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--threshold", type=int, default=60)
    p.add_argument("--gap", type=int, default=0, help="blank rows allowed inside one band (default 0)")
    p.add_argument("--dpr", type=float, default=0, help="also print CSS px (image px / dpr)")
    p.add_argument("--against", help="second image (your render) to pair bands with")
    p.add_argument("--tolerance", type=int, default=8, help="max top offset (px) for two bands to pair (default 8, or the band height)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    ref = scan(a.image, a.region, a.threshold, a.gap)
    if not a.against:
        if a.json:
            print(json.dumps(ref))
            return
        for b in ref:
            extra = f"   css top {css(b['top'], a.dpr)} h {css(b['height'], a.dpr)} w {css(b['width'], a.dpr)}" if a.dpr else ""
            print(f"y {b['top']}-{b['bottom']} (h {b['height']})  x {b['left']}-{b['right']} (w {b['width']}){extra}")
        return

    other = scan(a.against, a.region, a.threshold, a.gap)
    # Pair bands by position, not by index, so one extra or missing line does not
    # shift every pair after it. Two bands pair when their tops are close.
    rows, i, j = [], 0, 0
    while i < len(ref) or j < len(other):
        r = ref[i] if i < len(ref) else None
        o = other[j] if j < len(other) else None
        if r and o and abs(o["top"] - r["top"]) <= max(a.tolerance, r["height"]):
            rows.append({"ref": r, "render": o, "delta": {k: o[k] - r[k] for k in ("top", "height", "left", "width")}})
            i, j = i + 1, j + 1
        elif o is None or (r and r["top"] < o["top"]):
            rows.append({"ref": r, "render": None, "delta": None})
            i += 1
        else:
            rows.append({"ref": None, "render": o, "delta": None})
            j += 1
    if a.json:
        print(json.dumps(rows))
        return
    if len(ref) != len(other):
        print(f"BAND COUNT DIFFERS: reference {len(ref)}, render {len(other)} (a line wrap or a missing element)")
    print("  #  ref top  h    left  width |  dTop  dH  dLeft  dWidth")
    worst = 0
    for i, row in enumerate(rows, 1):
        r, d = row["ref"], row["delta"]
        if r is None:
            o = row["render"]
            print(f"{i:3}  {'-':>7} {'':3} {'':6} {'':6} |  only in render: top {o['top']} h {o['height']} left {o['left']} w {o['width']}  <--")
            continue
        if d is None:
            print(f"{i:3}  {r['top']:7} {r['height']:3} {r['left']:6} {r['width']:6} |  (missing in render)")
            continue
        worst = max(worst, *(abs(v) for v in d.values()))
        flag = "  <--" if max(abs(v) for v in d.values()) > 2 else ""
        print(f"{i:3}  {r['top']:7} {r['height']:3} {r['left']:6} {r['width']:6} | {d['top']:+5} {d['height']:+3} {d['left']:+6} {d['width']:+7}{flag}")
    print(f"worst delta: {worst} px")


if __name__ == "__main__":
    main()
