#!/usr/bin/env python3
"""Solve font-size or letter-spacing so text matches widths measured on the reference.

Measures real glyph ink in headless Chrome (canvas measureText), so it uses the
same font engine as your build. Widths are CSS px: divide reference image px by the DPR.

  fit_text.py SPEC.json [--json]

SPEC.json:
{
  "family": "Inter",                       # CSS family name to measure with
  "fontFile": "/abs/path/Inter.ttf",       # optional: load this file as the family
  "stylesheet": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500&display=swap",  # optional
  "items": [
    {"id": "h1", "text": "Your headline", "weight": 600, "width": 425.0, "letterSpacing": -0.02},
    {"id": "body", "text": "First line of the paragraph", "weight": 400, "width": 450.5, "fontSize": 15}
  ]
}

Per item, give the target "width" plus EITHER "letterSpacing" (em, solve the font size)
OR "fontSize" (px, solve the letter-spacing). Use the widest line of a block: its
ink width is the most reliable. The script refuses to answer if the font did not load,
so a silent fallback font can never produce fake numbers.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">__STYLESHEET__</head><body><pre id="out">pending</pre>
<script>
const SPEC = __SPEC__;
const out = document.getElementById('out');
const ctx = document.createElement('canvas').getContext('2d');
function ink(text, weight, size, lsEm) {
  ctx.font = `${weight} ${size}px "${SPEC.family}"`;
  ctx.letterSpacing = `${lsEm * size}px`;
  const m = ctx.measureText(text);
  return {ink: m.actualBoundingBoxLeft + m.actualBoundingBoxRight, advance: m.width};
}
function solve(it) {
  if (it.fontSize !== undefined) {
    let lo = -0.2, hi = 0.3;
    for (let i = 0; i < 60; i++) { const mid = (lo + hi) / 2; ink(it.text, it.weight, it.fontSize, mid).ink < it.width ? lo = mid : hi = mid; }
    const ls = (lo + hi) / 2;
    return {id: it.id, fontSize: it.fontSize, letterSpacingEm: +ls.toFixed(4), ...ink(it.text, it.weight, it.fontSize, ls)};
  }
  const ls = it.letterSpacing ?? 0;
  let lo = 2, hi = 400;
  for (let i = 0; i < 60; i++) { const mid = (lo + hi) / 2; ink(it.text, it.weight, mid, ls).ink < it.width ? lo = mid : hi = mid; }
  const fs = (lo + hi) / 2;
  return {id: it.id, fontSize: +fs.toFixed(2), letterSpacingEm: ls, ...ink(it.text, it.weight, fs, ls)};
}
(async () => {
  try {
    if (SPEC.fontFile) {
      const face = new FontFace(SPEC.family, `url("${SPEC.fontFile}")`, {weight: '1 1000'});
      document.fonts.add(await face.load());
    }
    const weights = [...new Set(SPEC.items.map(i => i.weight ?? 400))];
    for (const w of weights) await document.fonts.load(`${w} 40px "${SPEC.family}"`);
    const missing = weights.filter(w => !document.fonts.check(`${w} 40px "${SPEC.family}"`));
    const loaded = [...document.fonts].some(f => f.family.replace(/"/g, '') === SPEC.family && f.status === 'loaded');
    if (!loaded || missing.length) throw new Error(`font "${SPEC.family}" did not load (weights ${missing.join(',') || 'all'}); give fontFile or stylesheet`);
    const results = SPEC.items.map(it => {
      const r = solve({...it, weight: it.weight ?? 400});
      return {...r, ink: +r.ink.toFixed(2), advance: +r.advance.toFixed(2), target: it.width, error: +(r.ink - it.width).toFixed(2)};
    });
    out.textContent = JSON.stringify({ok: true, results});
  } catch (e) {
    out.textContent = JSON.stringify({ok: false, error: String(e && e.message || e)});
  }
})();
</script></body></html>"""


def find_chrome():
    env = os.environ.get("CHROME")
    if env:
        return env
    for c in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(c):
            return c
    for c in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"):
        if Path(c).exists():
            return c
    sys.exit("Chrome or Chromium not found. Set CHROME=/path/to/chrome.")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) > 1 else 2)
    spec = json.loads(Path(sys.argv[1]).read_text())
    as_json = "--json" in sys.argv[2:]
    if not spec.get("family") or not spec.get("items"):
        sys.exit("spec needs 'family' and a non-empty 'items' list")
    for it in spec["items"]:
        if "width" not in it or "text" not in it:
            sys.exit(f"item {it.get('id')!r} needs 'text' and 'width'")
        if ("fontSize" in it) == ("letterSpacing" in it) and "fontSize" in it:
            sys.exit(f"item {it.get('id')!r}: give fontSize OR letterSpacing, not both")
    if spec.get("fontFile"):
        f = Path(spec["fontFile"]).expanduser().resolve()
        if not f.exists():
            sys.exit(f"fontFile not found: {f}")
        spec["fontFile"] = f.as_uri()
    sheet = f'<link rel="stylesheet" href="{html.escape(spec["stylesheet"])}">' if spec.get("stylesheet") else ""

    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "fit.html"
        page.write_text(PAGE.replace("__STYLESHEET__", sheet).replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")))
        cmd = [find_chrome(), "--headless=new", "--disable-gpu", "--no-first-run", "--allow-file-access-from-files",
               f"--user-data-dir={tmp}/profile", "--virtual-time-budget=10000", "--dump-dom", page.as_uri()]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    m = re.search(r'<pre id="out">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        sys.exit(f"could not read Chrome output (exit {proc.returncode}): {proc.stderr[-500:]}")
    data = json.loads(html.unescape(m.group(1))) if m.group(1) != "pending" else {"ok": False, "error": "timed out before the font loaded"}
    if not data["ok"]:
        sys.exit(f"error: {data['error']}")
    if as_json:
        print(json.dumps(data["results"]))
        return
    print(f"{'id':<14}{'font-size':>10}{'letter-spacing':>16}{'ink':>9}{'target':>9}{'error':>8}")
    for r in data["results"]:
        print(f"{r['id']:<14}{r['fontSize']:>8.2f}px{r['letterSpacingEm']:>14.4f}em{r['ink']:>9.2f}{r['target']:>9.2f}{r['error']:>8.2f}")
    print("\nRound font-size to 0.5px and re-check line wraps in the render; then fine-tune letter-spacing.")


if __name__ == "__main__":
    main()
