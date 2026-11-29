// worlds.js — kitchen (night / beige morning), the northern tea mountain, the extraction-machine world, the end card
import { clamp, lerp, hash, vnoise, TAU } from '/core/lib.js';
import { INK, push, pop, translate, rotate, scale, shape, fillOnly, stroke, ell, arc, spline, rr, rect, dot, text, bands } from './toon.js';
import { PAL, riceCooker, pouch, leaf } from './chars.js';

const X0 = -1400, X1 = 3400;

// ———————— Kitchen ————————
const KP = {
  night: { wall: ['#56688c', '#506185'], tile: '#48577a', cab: '#3f4d70', cabS: '#334062', top: '#8392b0', ctr: '#3a4565', ctrS: '#2e3854', floor: '#2b3450', sky: '#1d2545', win: '#6a7a9c', moon: '#eef2fa', pot: '#6c7690', stove: '#2c3248' },
  day:   { wall: ['#ecdcc0', '#e6d4b4'], tile: '#e2cfae', cab: '#d8c09a', cabS: '#c6aa80', top: '#f3e7d1', ctr: '#cbb08a', ctrS: '#b39570', floor: '#bb9c74', sky: '#f8efdb', win: '#c9b08a', moon: '#ffe9a8', pot: '#b6a690', stove: '#a8987e' },
};
export function kitchen(t, { pal = 'night', boil = 0, device = { on: 0, dial: 0 }, deviceX = 1500, showDevice = true, showPot = true } = {}) {
  const P = KP[pal];
  bands(P.wall, -900, 640);
  // tile backsplash band
  fillOnly(rect(X0, 470, X1 - X0, 170), P.tile, { boil: 0 });
  for (let x = -600; x < 3000; x += 90) stroke([[x, 470], [x, 640]], 3, { line: P.cabS, boil: .4 });
  stroke([[X0, 555], [X1, 555]], 3, { line: P.cabS, boil: .4 });
  // window
  shape(rr(860, 110, 400, 300, 12), {
    fill: P.sky, lw: 7, shade: () => {
      if (pal === 'night') { shape(ell(1150, 190, 34, 34, 24), { fill: P.moon, lw: 5 }); for (let i = 0; i < 7; i++) dot(890 + hash(i * 3) * 340, 130 + hash(i * 5) * 160, 3, '#dfe6ff'); }
      else { shape(ell(1160, 200, 46, 46, 28), { fill: P.moon, lw: 5 }); for (const yy of [300, 340]) stroke([[880, yy], [1240, yy]], 4, { line: '#f0d9a8', boil: .5 }); }
    }
  });
  stroke([[1060, 110], [1060, 410]], 6); stroke([[860, 260], [1260, 260]], 6);
  // upper cabinets
  for (const cx of [-200, 140, 1440, 1780]) shape(rr(cx, 60, 300, 300, 10), { fill: P.cab, lw: 7, shade: () => fillOnly(rect(cx + 210, 40, 120, 340), P.cabS, { boil: .3 }) });
  for (const cx of [-200, 140, 1440, 1780]) shape(rr(cx + 132, 260, 36, 14, 6), { fill: P.top, lw: 4 });
  // counter
  shape(rect(-400, 640, 2900, 300), { fill: P.ctr, lw: 7, shade: () => fillOnly(rect(-400, 640, 2900, 40), P.ctrS, { boil: .3 }) });
  for (const dx of [0, 420, 840, 1260, 1680, 2100]) { shape(rr(-340 + dx, 700, 360, 200, 8), { fill: P.ctr, lw: 5 }); shape(rr(-190 + dx, 720, 60, 14, 6), { fill: P.top, lw: 4 }); }
  shape(rect(-420, 616, 2940, 30), { fill: P.top, lw: 7 });
  fillOnly(rect(X0, 940, X1 - X0, 900), P.floor, { boil: 0 });
  stroke([[X0, 940], [X1, 940]], 7);
  // stove + pot (left)
  if (showPot) {
    shape(rr(140, 590, 360, 34, 6), { fill: P.stove, lw: 6 });
    if (pal === 'night') for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + t * 3; shape(spline([[320 + Math.cos(a) * 60, 592], [320 + Math.cos(a) * 66, 572 - hash(Math.floor(t * 12) + i) * 18], [320 + Math.cos(a) * 54, 592]]), { fill: '#6fb6ff', lw: 3 }); }
    shape(rr(200, 440, 240, 150, 18), { fill: P.pot, lw: 7, shade: () => fillOnly(rect(360, 430, 100, 170), '#555e78', { boil: .3 }) });
    shape(noodle2([200, 470], [130, 450]), { fill: P.pot, lw: 6 }); shape(noodle2([440, 470], [510, 450]), { fill: P.pot, lw: 6 });
    if (boil > 0) {
      // brown tea foam boiling over, leaves sticking out
      const bub = []; for (let i = 0; i <= 12; i++) { const u = i / 12, x = lerp(186, 454, u); bub.push([x, 446 - 30 * boil - Math.abs(Math.sin(u * 9 + t * 8)) * 26 * boil]); }
      shape([[186, 452], ...bub, [454, 452]], { fill: '#a35a2a', lw: 6 });
      for (let k = 0; k < 3; k++) { const u = ((t * .7 + k / 3) % 1); shape(spline([[220 + k * 100, 452], [236 + k * 100, 452], [232 + k * 100, 470 + u * 90 * boil], [226 + k * 100, 480 + u * 100 * boil], [220 + k * 100, 470 + u * 90 * boil]]), { fill: '#a35a2a', lw: 5 }); }
      leaf(270, 420 - 20 * boil, -.6, 60); leaf(380, 416 - 20 * boil, .5, 54);
      for (let k = 0; k < 4; k++) { const ph = (t * .8 + k / 4) % 1; const x0 = 230 + k * 60; stroke(spline([[x0, 400 - ph * 160], [x0 + 18, 370 - ph * 160], [x0 - 12, 340 - ph * 160], [x0 + 10, 310 - ph * 160]], false), 8, { line: `rgba(240,244,250,${.85 * (1 - ph) * boil})` }); }
    }
  }
  if (showDevice) riceCooker(deviceX, 616, 1, { on: device.on, dial: device.dial, t, lid: device.lid ?? .55 });
}
function noodle2(a, b) { const w = 18; return [[a[0], a[1] - w / 2], [b[0], b[1] - w / 2], [b[0], b[1] + w / 2], [a[0], a[1] + w / 2]]; }

// ———————— Tea mountain (the north) ————————
export function teaMountain(t) {
  bands(['#fff1b0', '#ffe590', '#ffd96e', '#ffcd58'], -1300, 420);
  shape(ell(1500, -260, 120, 120, 36), { fill: '#fff8dc', lw: 7 });
  // far ridges
  shape(spline([[X0, 520], [X0, 300], [-200, 160], [400, 250], [900, 120], [1500, 260], [2100, 140], [X1, 280], [X1, 520]], true, 6), { fill: '#8fcba0', lw: 6 });
  fillOnly(rect(X0, 300, X1 - X0, 40), 'rgba(255,255,255,.35)', { boil: .2 });
  // mid hill with tea rows
  const hill = spline([[X0, 1400], [X0, 520], [0, 390], [700, 440], [1300, 360], [2000, 450], [X1, 400], [X1, 1400]], true, 6);
  shape(hill, {
    fill: '#4fa36e', lw: 7, shade: () => {
      for (let k = 0; k < 9; k++) { const y = 470 + k * 70; stroke(spline([[X0, y + 60], [200, y - 10], [900, y + 30], [1600, y - 20], [X1, y + 40]], false), 14, { line: '#3a8456', boil: .5 }); }
    }
  });
  fillOnly(rect(X0, 640, X1 - X0, 30), 'rgba(255,255,255,.3)', { boil: .2 });
  // near slope
  shape(spline([[X0, 1600], [X0, 860], [500, 800], [1200, 840], [2200, 780], [X1, 820], [X1, 1600]], true, 6), { fill: '#2f7a4b', lw: 7 });
}
// giant foreground tea leaves (umbrella-size), sway
export function bigLeaves(t, list) {
  for (const [x, y, a, L, ph] of list) leaf(x, y, a + Math.sin(t * 1.6 + ph) * .05, L, { fill: '#3f9a4a', sh: '#2c7a37', lw: 7 });
}

// ———————— Extraction-machine world ————————
export function factory(t, { press = 0, gauge = 0, shakeAmt = 0 } = {}) {
  bands(['#b8432e', '#ad3c29', '#a23524'], -1000, 780);
  for (let x = -600; x < 3000; x += 240) { stroke([[x, -1000], [x, 780]], 5, { line: '#8a2a1c' }); for (let y = -900; y < 780; y += 120) dot(x + 20, y, 5, '#7a2418'); }
  fillOnly(rect(X0, 780, X1 - X0, 1000), '#2a1a17', { boil: 0 }); stroke([[X0, 780], [X1, 780]], 7);
  for (let x = -600; x < 3000; x += 180) stroke([[x, 780], [x - 200, 1400]], 4, { line: '#3e2721' });
  // pipes
  for (const [y, w] of [[-120, 46], [40, 36]]) { shape(rect(X0, y, X1 - X0, w), { fill: '#1e1a1d', lw: 6, shade: () => fillOnly(rect(X0, y, X1 - X0, w * .3), '#3b3438', { boil: .2 }) }); for (let x = -500; x < 3000; x += 300) shape(rr(x, y - 8, 30, w + 16, 4), { fill: '#d4a640', lw: 5 }); }
  // giant extraction machine
  push(); translate(1380, 780);
  const sh = shakeAmt ? (hash(Math.floor(t * 24)) - .5) * 14 * shakeAmt : 0;
  translate(sh, 0);
  shape(rr(-330, -620, 660, 620, 40), { fill: '#d4a640', lw: 8, shade: () => { fillOnly(rect(150, -640, 220, 660), '#b0852a', { boil: .3 }); for (let k = 0; k < 4; k++) fillOnly(rect(-340, -540 + k * 130, 700, 14), '#a37a22', { boil: .2 }); } });
  shape([[-200, -620], [200, -620], [120, -780], [-120, -780]], { fill: '#1e1a1d', lw: 8 });     // funnel
  shape(rr(-150, -830, 300, 60, 14), { fill: '#d4a640', lw: 7 });
  // big gauges
  for (const [gx, gy, r] of [[-170, -430, 86], [120, -440, 70]]) {
    shape(ell(gx, gy, r, r, 36), { fill: '#f4ead2', lw: 8, shade: () => fillOnly(arc(gx, gy, r * 1.1, r * 1.1, -Math.PI * .1, -Math.PI * .45, 10).concat([[gx, gy]]), '#e8392b', { boil: .2 }) });
    const ang = lerp(-Math.PI * 1.2, -Math.PI * .1, clamp(gauge)) + (gauge > .9 ? Math.sin(t * 60) * .08 : 0);
    push(); translate(gx, gy); rotate(ang); stroke([[0, 0], [r * .8, 0]], 7, { line: '#e8392b' }); pop(); dot(gx, gy, 10);
  }
  // spout + cup station
  shape(rr(-40, -260, 80, 120, 14), { fill: '#1e1a1d', lw: 7 });
  // lever (left side)
  push(); translate(-330, -330); rotate(-.9 + press * 1.3);
  stroke([[0, 0], [-170, 0]], 18); stroke([[0, 0], [-170, 0]], 8, { line: '#9aa3ad' }); shape(ell(-180, 0, 30, 30, 20), { fill: '#e8392b', lw: 7 });
  pop();
  shape(ell(-330, -330, 26, 26, 18), { fill: '#1e1a1d', lw: 6 });
  // steam vents
  for (let k = 0; k < 3; k++) { const ph = (t * (1 + gauge) + k / 3) % 1; const x0 = -260 + k * 260; shape(ell(x0 + ph * 30, -640 - ph * 220, 40 + ph * 50, 30 + ph * 40, 18), { fill: `rgba(240,232,220,${.8 * (1 - ph)})`, lw: 5, line: `rgba(27,20,34,${1 - ph})` }); }
  pop();
}
// explosion flash shapes (flat), u 0..1
export function boom(cx, cy, u) {
  if (u <= 0 || u >= 1) return;
  const R = 200 + u * 1500, n = 14;
  const pts = []; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, r = i % 2 ? R : R * .62; pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); }
  shape(pts, { fill: '#ffe27a', lw: 9 });
  const p2 = pts.map(([x, y]) => [cx + (x - cx) * .62, cy + (y - cy) * .62]);
  shape(p2, { fill: '#ff8a3d', lw: 8 });
  shape(ell(cx, cy, R * .3, R * .3, 30), { fill: '#ffffff', lw: 7 });
}

// ———————— End card ————————
export function endBg(t) {
  fillOnly(rect(-2000, -2000, 6000, 6000), '#2aa898', { boil: 0 });
  // flat sunburst rays
  for (let i = 0; i < 16; i++) { const a = i / 16 * TAU + t * .08; fillOnly([[960, 520], [960 + Math.cos(a) * 2200, 520 + Math.sin(a) * 2200], [960 + Math.cos(a + .13) * 2200, 520 + Math.sin(a + .13) * 2200]], 'rgba(255,255,255,.08)', { boil: .3 }); }
  shape(ell(560, 600, 330, 330, 48), { fill: PAL.tea, lw: 8 });
}
