#!/usr/bin/env bash
# Render a page in headless Chrome at an exact CSS viewport and device pixel ratio,
# optionally cropping to the reference image's size.
#
#   render.sh URL OUT.png --width 1275 --height 1378 --dpr 1.4517 [--crop 1851x2000+0+0] [--wait 4000]
#
# URL may be http://, https:// or file:// (an absolute path also works).
# The window height should be at least the page height you need: Chrome captures the viewport only.
set -euo pipefail

usage() { sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
[[ $# -lt 2 ]] && usage
URL=$1; OUT=$2; shift 2
WIDTH=1440; HEIGHT=1000; DPR=1; CROP=""; WAIT=4000
while [[ $# -gt 0 ]]; do
  case $1 in
    --width) WIDTH=$2; shift 2 ;;
    --height) HEIGHT=$2; shift 2 ;;
    --dpr) DPR=$2; shift 2 ;;
    --crop) CROP=$2; shift 2 ;;
    --wait) WAIT=$2; shift 2 ;;
    -h|--help) usage ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done
[[ $URL == /* ]] && URL="file://$URL"

CHROME=${CHROME:-}
if [[ -z $CHROME ]]; then
  for c in google-chrome google-chrome-stable chromium chromium-browser chrome \
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
    if command -v "$c" >/dev/null 2>&1 || [[ -x $c ]]; then CHROME=$c; break; fi
  done
fi
[[ -z $CHROME ]] && { echo "Chrome or Chromium not found. Set CHROME=/path/to/chrome." >&2; exit 1; }

PROFILE=$(mktemp -d)
RAW=$(mktemp --suffix=.png 2>/dev/null || mktemp -t render).png
trap 'rm -rf "$PROFILE" "$RAW"' EXIT

"$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-first-run --no-default-browser-check \
  --force-device-scale-factor="$DPR" --window-size="$WIDTH,$HEIGHT" \
  --virtual-time-budget="$WAIT" --user-data-dir="$PROFILE" \
  --screenshot="$RAW" "$URL" >/dev/null 2>&1 || true
[[ -s $RAW ]] || { echo "Chrome produced no screenshot for $URL" >&2; exit 1; }

python3 -I - "$RAW" "$OUT" "$CROP" <<'PY'
import re, sys
from PIL import Image
raw, out, crop = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(raw).convert("RGB")
if crop:
    m = re.fullmatch(r"(\d+)x(\d+)\+(\d+)\+(\d+)", crop)
    if not m:
        sys.exit(f"--crop must look like WxH+X+Y, got {crop!r}")
    w, h, x, y = map(int, m.groups())
    if x + w > im.width or y + h > im.height:
        print(f"warning: crop {crop} exceeds render {im.width}x{im.height}; raise --height or --width", file=sys.stderr)
    im = im.crop((x, y, x + w, y + h))
im.save(out)
print(f"{out}: {im.width}x{im.height}")
PY
