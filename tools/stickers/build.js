// Draws the landing page's crayon stickers and writes site/stickers.js.
// Usage: node tools/stickers/build.js [preview.png]   (needs Playwright with Chromium)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const C = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`;
const R = (x, y, w, h, r) => `M${x + r} ${y}h${w - 2 * r}q${r} 0 ${r} ${r}v${h - 2 * r}q0 ${r} ${-r} ${r}h${-(w - 2 * r)}q${-r} 0 ${-r} ${-r}v${-(h - 2 * r)}q0 ${-r} ${r} ${-r}z`;
const red = ['#e2727a', '#b84d5c', '#f6b3b1'], gold = ['#eab257', '#c4812f', '#fbe0a0'], teal = ['#7cc6b0', '#46927f', '#c9ecdd'], plum = ['#ab90d6', '#7458a8', '#dccdf2'], blue = ['#84bbe2', '#457fb0', '#d3e9f8'], wood = ['#cf9367', '#8d5638', '#efc7a2'], cream = ['#faf1dc', '#d8c39a', '#ffffff'], ink = ['#4a4550', '#29252f', '#85808f'], orange = ['#ef8a55', '#c05c30', '#fcc6a0'], sky = ['#dff0f8', '#a4cbe0', '#ffffff'], pink = ['#eda0bf', '#c06a92', '#fbd6e4'];
// part: [path, [base, shade, light], options] | {l: path, c: colour, w: width} for a bare stroke
const art = {
  browser: { r: 0, p: [[R(14, 30, 172, 142, 14), cream], ['M28 30h144q14 0 14 14v20H14V44q0-14 14-14z', blue], { l: 'M32 47h.1M48 47h.1M64 47h.1', c: '#fff', w: 9 }, [R(28, 78, 82, 78, 8), gold], ['M28 148l26-34 20 22 12-14 24 26v2q0 6-8 6H36q-8 0-8-6z', teal], [C(88, 96, 8), cream], { l: 'M124 86h46M124 102h34', c: '#8d8794', w: 7 }, [R(122, 128, 50, 26, 11), red]] },
  type: { r: 0, p: [['M12 160L56 34h28l44 126h-28l-9-27H49l-9 27zM56 110h28L70 66z', plum], [C(150, 126, 34) + C(150, 126, 15), red], [R(166, 92, 20, 69, 6), red]] },
  ruler: { r: -24, p: [[R(8, 66, 184, 64, 9), gold], { l: 'M26 70v28M42 70v16M58 70v16M74 70v28M90 70v16M106 70v16M122 70v28M138 70v16M154 70v16M170 70v28', c: '#8a5520', w: 5 }, [C(174, 114, 6), cream]] },
  magnifier: { r: 0, p: [['M118 126l16-15 50 48q10 11 0 21t-21 0z', wood], [C(82, 82, 66) + C(82, 82, 48), teal], [C(82, 82, 47), sky], [R(52, 56, 42, 42, 6), blue], [R(66, 68, 42, 42, 6), red], { l: 'M50 74q5-20 22-27', c: '#fff', w: 7 }] },
  pencil: { r: -42, p: [[R(64, 78, 98, 44, 2), gold], { l: 'M66 92h92M66 107h92', c: '#c98a35', w: 4 }, ['M176 78q16 0 16 22t-16 22h-12V78z', pink], [R(150, 77, 18, 46, 3), blue], ['M65 78L14 100l51 22q8-11 0-22 8-11 0-22z', cream], ['M31 92.500L10 100l21 7.500q4-7 0-15z', ink]] },
  dropper: { r: 38, p: [['M80 18q20-20 40 0 11 26 3 52H77q-8-26 3-52z', red], [R(60, 66, 80, 20, 9), ink], ['M82 86h36v62l-13 24H95l-13-24z', sky], ['M83 118h34v30l-13 23h-8l-13-23z', orange], ['M100 178q13 16 0 20-13-4 0-20z', orange]] },
  palette: { r: 0, p: [['M100 26c52 0 86 30 86 70 0 27-22 36-42 33-17-3-27 5-22 20 5 17-6 27-26 27-48 0-82-34-82-76 0-42 36-74 86-74z', wood], [C(66, 70, 14), red], [C(106, 54, 14), gold], [C(146, 78, 14), blue], [C(48, 108, 14), teal], [C(74, 144, 13), plum]] },
  camera: { r: 0, p: [['M62 54l10-20h54l10 20z', plum], [R(14, 52, 172, 112, 18), plum], ['M14 84h172v44H14z', ink], [C(100, 106, 42), cream], [C(100, 106, 30), blue], [C(100, 106, 14), ink], { l: 'M86 94q4-8 13-9', c: '#fff', w: 6 }, [R(148, 62, 24, 14, 5), gold], [R(30, 42, 24, 12, 4), red]] },
  badge: { r: 0, p: [['M62 122l-18 66 28-13 18 23 16-60zM138 122l18 66-28-13-18 23-16-60z', red], ['M100 12l20 14 25-3 9 23 23 10-3 25 14 20-14 20 3 9-32 26-45 12-45-12-32-26 3-9-14-20 14-20-3-25 23-10 9-23 25 3z', gold], [C(100, 88, 46), cream], { l: 'M78 89l16 17 30-35', c: '#46927f', w: 13 }] },
  blocks: { r: 0, p: [[R(16, 20, 78, 96, 12), red], [R(106, 20, 78, 42, 12), blue], [R(106, 74, 78, 106, 12), gold], [R(16, 128, 78, 52, 12), teal]] },
  cursor: { r: 0, p: [['M44 16l116 92-54 8 32 54-28 14-29-56-37 36z', ink], { l: 'M58 46v66', c: '#8f8a98', w: 6 }] },
  star: { r: 0, p: [['M100 14l26 56 60 8-44 42 11 62-53-30-53 30 11-62-44-42 60-8z', gold]] },
  heart: { r: 0, p: [['M100 178C44 134 16 104 18 68c2-44 60-56 82-16 22-40 80-28 82 16 2 36-26 66-82 110z', red]] },
  bulb: { r: 0, p: [['M100 14c40 0 64 28 62 60-2 26-24 36-28 64H66c-4-28-26-38-28-64-2-32 22-60 62-60z', gold], { l: 'M84 134l-8-42 14 10 10-12 10 12 14-10-8 42', c: '#c4812f', w: 5 }, [R(66, 136, 68, 18, 7), blue], [R(70, 156, 60, 16, 7), blue], ['M84 174h32q-4 14-16 14t-16-14z', ink]] },
  note: { r: 6, p: [['M22 22h156v112l-44 44H22z', gold], ['M178 134l-44 44v-34q0-10 10-10z', cream], { l: 'M46 60h104M46 84h84M46 108h60', c: '#9c6424', w: 7 }] },
  layers: { r: 0, p: [['M100 88l88 44-88 44-88-44z', blue], ['M100 56l88 44-88 44-88-44z', gold], ['M100 22l88 44-88 44-88-44z', red]] },
  toggle: { r: -8, p: [[R(10, 52, 180, 96, 48), teal], [C(142, 100, 36), cream]] },
  button: { r: 5, p: [[R(8, 56, 184, 84, 38), orange], { l: 'M50 98h74M108 82l18 16-18 16', c: '#fff6e8', w: 10 }] },
  bezier: { r: 0, p: [{ l: 'M30 160C40 50 160 150 170 40', c: '#7458a8', w: 13 }, { l: 'M30 160L46 74M170 40l-14 84', c: '#9c97a5', w: 5 }, [R(14, 144, 32, 32, 6), red], [R(154, 24, 32, 32, 6), red], [C(46, 70, 14), gold], [C(156, 128, 14), gold]] },
  swatches: { r: 0, p: [['M84 156L160 32q6-8 14-3l16 11q8 5 3 13l-78 124z', blue], ['M64 158L96 18q3-9 12-7l22 5q9 3 7 12l-30 144z', gold], [R(22, 22, 58, 156, 10), red], [C(51, 154, 9), cream], { l: 'M36 62h30M36 98h30', c: '#fbe3e0', w: 6 }] },
  sparkle: { r: 0, p: [['M88 14c8 48 24 66 72 76-48 10-64 28-72 76-8-48-24-66-72-76 48-10 64-28 72-76z', plum], ['M160 126c4 20 10 28 30 32-20 4-26 12-30 32-4-20-10-28-30-32 20-4 26-12 30-32z', gold]] },
  dice: { r: 0, p: [['M100 18l74 36-74 38-74-38z', sky], ['M26 56l74 37v89l-74-40z', blue], ['M174 56l-74 37v89l74-40z', blue], ['M88 54a13 7 0 1 0 26 0a13 7 0 1 0-26 0z', red], ['M42 84a8 10 0 1 0 16 0a8 10 0 1 0-16 0z', cream], ['M68 146a8 10 0 1 0 16 0a8 10 0 1 0-16 0z', cream], ['M116 104a8 10 0 1 0 16 0a8 10 0 1 0-16 0z', cream], ['M129 122a8 10 0 1 0 16 0a8 10 0 1 0-16 0z', cream], ['M143 138a8 10 0 1 0 16 0a8 10 0 1 0-16 0z', cream]] },
};
let id = 0;
function svg(a, line) {
  const body = a.p.map((q) => {
    if (!Array.isArray(q)) return `<path d="${q.l}" fill="none" stroke="${line ? '#000' : q.c}" stroke-width="${line ? Math.min(q.w, 7) : q.w}" stroke-linecap="round" stroke-linejoin="round"/>`;
    const [d, [base, shade, light]] = q, k = 'c' + id++;
    if (line) return `<path d="${d}" fill="#fff" fill-rule="evenodd" stroke="#000" stroke-width="7.5" stroke-linejoin="round"/>`;
    return `<clipPath id="${k}"><path d="${d}" clip-rule="evenodd"/></clipPath><path d="${d}" fill="${shade}" fill-rule="evenodd" stroke="${shade}" stroke-width="3.5" stroke-linejoin="round"/><g clip-path="url(#${k})"><path d="${d}" fill="${base}" fill-rule="evenodd" transform="translate(-6 -7)" stroke="${base}" stroke-width="3"/><path d="${d}" fill="none" stroke="${light}" stroke-width="5" transform="translate(5 6)" opacity=".75" stroke-dasharray="46 30 18 60" stroke-linecap="round"/></g>`;
  }).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="-14 -14 228 228"><g filter="url(#${line ? 'wob' : 'wax'})"><g transform="rotate(${a.r} 100 100)">${body}</g></g></svg>`;
}
const defs = `<svg width="0" height="0" style="position:absolute"><filter id="wob" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="wax" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="4" seed="8" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="8" xChannelSelector="R" yChannelSelector="G" result="s"/>
<feTurbulence type="fractalNoise" baseFrequency=".055 .16" numOctaves="4" seed="21" result="g"/><feColorMatrix in="g" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  2.6 0 0 0 -1.35" result="w"/><feComposite in="w" in2="s" operator="in" result="wi"/>
<feColorMatrix in="g" values="0 0 0 0 .25  0 0 0 0 .13  0 0 0 0 .2  0 2.8 0 0 -1.5" result="b"/><feComposite in="b" in2="s" operator="in" result="bi"/><feComponentTransfer in="bi" result="bo"><feFuncA type="linear" slope=".2"/></feComponentTransfer><feComponentTransfer in="wi" result="wo"><feFuncA type="linear" slope=".42"/></feComponentTransfer>
<feMerge><feMergeNode in="s"/><feMergeNode in="bo"/><feMergeNode in="wo"/></feMerge></filter></svg>`;
(async () => {
  const b = await chromium.launch(), names = Object.keys(art), p = await b.newPage({ viewport: { width: 1260, height: 1890 } });
  const grid = (line) => `<!doctype html><style>body{margin:0;background:transparent;display:flex;flex-wrap:wrap;width:1260px}svg[viewBox]{width:210px;height:210px;display:block}</style>${defs}${names.map((n) => `<div id="${n}">${svg(art[n], line)}</div>`).join('')}`;
  const out = {};
  for (const line of [false, true]) {
    await p.setContent(grid(line));
    if (process.argv[2]) await p.screenshot({ path: process.argv[2].replace('.png', line ? '-line.png' : '.png'), clip: { x: 0, y: 0, width: 1260, height: 840 } });
    await p.evaluate(() => { for (const s of document.querySelectorAll('svg[viewBox]')) { s.style.width = s.style.height = '300px'; } document.body.style.width = '1200px'; });
    for (const n of names) (out[n] ||= []).push((await p.locator('#' + n).screenshot({ omitBackground: true })).toString('base64'));
  }
  // to webp; the line version turns white paper into transparency so it can be used as a mask
  const q = await b.newPage();
  for (const n of names) out[n] = await q.evaluate(async ([a, l]) => Promise.all([a, l].map(async (src, i) => {
    const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode();
    const c = document.createElement('canvas'); c.width = c.height = 300; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 300, 300);
    if (i) { const d = g.getImageData(0, 0, 300, 300); for (let k = 0; k < d.data.length; k += 4) { d.data[k + 3] = Math.round(d.data[k + 3] * (1 - d.data[k] / 255)); d.data[k] = d.data[k + 1] = d.data[k + 2] = 0; } g.putImageData(d, 0, 0); }
    return c.toDataURL('image/webp', .82);
  })), out[n]);
  const f = path.join(__dirname, '../../site/stickers.js');
  fs.writeFileSync(f, '// Built by tools/stickers/build.js. Each entry: [crayon picture, line-art mask].\nwindow.ART={\n' + names.map((n) => `${n}:${JSON.stringify(out[n])}`).join(',\n') + '\n};\n');
  console.log(names.length, 'stickers,', Math.round(fs.statSync(f).size / 1024), 'KB'); await b.close();
})();
