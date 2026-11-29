// chars.js — Parn (the reviewer), Nor (tea-sprout creature) and the props: pouch, glass, spoon, rice-cooker portal device
// Local coordinates: origin at the feet / bottom, y down; face=1 faces right (3/4 view), -1 mirrors
import { clamp, lerp, hash, vnoise, TAU } from '/core/lib.js';
import { INK, push, pop, translate, rotate, scale, shape, fillOnly, stroke, ell, arc, spline, rr, rect, noodle, quad, dot, text } from './toon.js';

export const PAL = {
  skin: '#f5c7a1', skinS: '#dda07a', blush: '#f2998a', hair: '#4a2448', hairS: '#331734',
  hood: '#ff6b57', hoodS: '#d94a3a', jeans: '#3a4775', jeansS: '#29335a', shoe: '#fbf7ef', shoeS: '#d9d2c4',
  glove: '#ffd23f', gloveS: '#e3ae16', col: '#c3ccd6', colS: '#8f9aa8',
  mouthIn: '#4a1a2a', tongue: '#e8637a', white: '#ffffff',
  nor: '#76b84f', norS: '#548f36', leaf: '#3b8f3e', leafS: '#2a6e2e',
  teal: '#35b8a8', tealS: '#24907f', tea: '#f08a2a', teaS: '#d66d16', cream: '#fbe7c6', soot: '#3a3140',
  glow: '#d84cff',
};

// —— face parts ——
export function eye(cx, cy, rx, ry, { lid = 0, look = [0, 0], pupil = 4.5, skin = PAL.skin, closed = false, happy = false, lw = 6, jitter = 0 } = {}) {
  if (closed) { stroke(arc(cx, cy + ry * .1, rx * .8, ry * .45, Math.PI * .1, Math.PI * .9, 14), lw); return; }
  if (happy) { stroke(arc(cx, cy + ry * .35, rx * .75, ry * .55, Math.PI * 1.1, Math.PI * 1.9, 14), lw); return; }
  shape(ell(cx, cy, rx, ry, 36), {
    fill: PAL.white, lw, shade: () => {
      dot(cx + look[0] * rx * .55 + jitter, cy + look[1] * ry * .5, pupil);
      if (lid > 0) {
        const yl = cy - ry + lid * 2 * ry;
        fillOnly([[cx - rx * 1.3, cy - ry * 1.4], [cx + rx * 1.3, cy - ry * 1.4], [cx + rx * 1.3, yl], [cx - rx * 1.3, yl + ry * .08]], skin, { boil: .5 });
        stroke([[cx - rx * 1.2, yl + ry * .08], [cx + rx * 1.2, yl]], lw);
      }
    }
  });
}
export function mouth(cx, cy, mw, { o = 0, w = 1, sm = 0, skew = 0, lw = 6, teeth = true, tongue = true } = {}) {
  const hw = mw * w / 2, k = mw * .22, lc = [cx - hw, cy - sm * k + skew * k], rc = [cx + hw, cy - sm * k - skew * k];
  if (o < .07) { stroke(quad(lc, [cx, cy + sm * k * 1.2], rc, 12), lw); return; }
  const h = o * mw * .62;
  const up = quad(lc, [cx, cy - h * .25 + sm * k * .4], rc, 12), dn = quad(rc, [cx, cy + h + sm * k * .6], lc, 14);
  shape([...up, ...dn], {
    fill: PAL.mouthIn, lw, shade: () => {
      if (teeth && o > .22) fillOnly(rect(cx - hw * 1.2, cy - h, hw * 2.4, h * .32 + 6), PAL.white, { boil: .3 });
      if (tongue) fillOnly(ell(cx + hw * .15, cy + h * .95, hw * .6, h * .45, 20), PAL.tongue, { boil: .3 });
    }
  });
}
export function hand(x, y, ang, r = 21, col = PAL.glove, { fist = false, lw = 6 } = {}) {
  push(); translate(x, y); rotate(ang);
  const pts = fist ? spline([[-r * .6, -r * .8], [r * .7, -r * .9], [r * 1.1, -r * .1], [r * .8, r * .8], [-r * .5, r * .9], [-r * .9, 0]])
    : spline([[-r * .5, -r * .85], [r * .5, -r * 1.05], [r * 1.35, -r * .75], [r * 1.05, -r * .3], [r * 1.5, -r * .1], [r * 1.1, r * .3], [r * 1.35, r * .7], [r * .6, r * .95], [-r * .6, r * .8], [-r * .95, 0]]);
  shape(pts, { fill: col, lw });
  stroke([[r * .2, -r * .15], [r * .75, -r * .45]], lw * .6);
  pop();
}
const sweat = (x, y, s = 1) => shape(spline([[x, y - 16 * s], [x + 9 * s, y + 4 * s], [x, y + 12 * s], [x - 9 * s, y + 4 * s]]), { fill: '#bfe9ff', lw: 5 });
function leafShape(len, wid) { return spline([[0, 0], [wid * .9, -len * .35], [wid * .5, -len * .8], [0, -len], [-wid * .5, -len * .8], [-wid * .9, -len * .35]]); }
export function leaf(x, y, a, len = 70, { fill = PAL.leaf, sh = PAL.leafS, lw = 5 } = {}) {
  push(); translate(x, y); rotate(a);
  shape(leafShape(len, len * .42), { fill, lw, shade: () => fillOnly(rect(0, -len * 1.1, len, len * 1.2), sh, { boil: .3 }) });
  stroke([[0, -len * .05], [0, -len * .88]], lw * .7);
  for (let k = 1; k <= 3; k++) { const yy = -len * k * .22; stroke([[0, yy], [len * .22, yy - len * .1]], lw * .5); stroke([[0, yy], [-len * .22, yy - len * .1]], lw * .5); }
  pop();
}

// —— props ——
export function pouch(x, y, s = 1, { a = 0, crinkle = 0 } = {}) {
  push(); translate(x, y); rotate(a); scale(s);
  const body = spline([[-112, 0], [-122, -70], [-114, -300], [-104, -332], [104, -332], [114, -300], [122, -70], [112, 0]]);
  shape(body, {
    fill: PAL.teal, lw: 7, shade: () => {
      fillOnly(spline([[60, -340], [130, -340], [140, 10], [70, 10], [86, -170]]), PAL.tealS, { boil: .3 });
      fillOnly(ell(-70, -60, 46, 46, 24), '#f4b9a6', { boil: .3 });     // doodle dots like the real pack, flat
      fillOnly(ell(84, -40, 40, 40, 24), '#f6e08e', { boil: .3 });
      fillOnly(rect(-130, -336, 260, 26), PAL.tealS, { boil: .2 });
    }
  });
  for (let i = 0; i < 9; i++) stroke([[-100 + i * 25, -332], [-88 + i * 25, -342], [-75 + i * 25, -332]], 4);   // zig-zag seal
  // cup-shaped label
  shape(rr(-92, -262, 184, 28, 10), { fill: PAL.white, lw: 6 });
  shape([[-80, -236], [80, -236], [66, -60], [-66, -60]], { fill: PAL.white, lw: 6, shade: () => fillOnly(rect(-90, -112, 180, 60), PAL.tea, { boil: .2 }) });
  text('ผงชาไทย', 0, -206, { font: '700 21px Mitr', fill: PAL.teaS });
  text('TRIVA', 0, -160, { font: '400 46px Bungee', fill: '#5a2f6e' });
  text('THAI TEA', 0, -126, { font: '700 20px Mitr', fill: PAL.teaS });
  text('100 g', 0, -84, { font: '700 22px Mitr', fill: PAL.white });
  if (crinkle) for (let i = 0; i < 3; i++) stroke([[-130 - i * 14, -300 + i * 30], [-150 - i * 14, -312 + i * 30]], 5);
  pop();
}
// Glass of hot water → Thai tea. bloom 0..1: orange blooms up from the bottom; level: liquid height 0..1; steam
export function glass(x, y, s = 1, { bloom = 0, level = .78, t = 0, steam = 1, stir = 0, a = 0 } = {}) {
  push(); translate(x, y); rotate(a); scale(s);
  const G = [[-58, -220], [58, -220], [47, 0], [-47, 0]];
  const top = -220 * level + (1 - level) * 0;
  shape(G, {
    fill: '#eaf6fb', lw: 7, shade: () => {
      const yl = -6 - 206 * level;
      fillOnly(rect(-70, yl, 140, 240), '#cfe7f0', { boil: .2 });                 // hot water
      if (bloom > 0) {
        // the colour rises in lumpy flat shapes, then fills the glass
        const hgt = 206 * level * clamp(bloom * 1.25), wob = Math.sin(t * 6) * 6;
        const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10, xx = lerp(-64, 64, u); pts.push([xx, -6 - hgt + Math.sin(u * 9 + t * 5) * 9 * (1 - bloom) + (i % 2 ? wob : -wob) * (1 - bloom)]); }
        fillOnly([[-70, 10], ...pts, [70, 10]], PAL.tea, { boil: .3 });
        fillOnly(rect(20, -240, 60, 260), PAL.teaS, { boil: .2 });
        if (bloom > .85) fillOnly(rect(-70, yl, 140, 16), PAL.cream, { boil: .2 });
        if (stir > 0) stroke(arc(0, yl + 40, 30, 8, 0, Math.PI * 2 * stir, 20), 3, { line: PAL.cream });
      }
      fillOnly(rect(-50, -214, 12, 200), 'rgba(255,255,255,.55)', { boil: .2 });     // glass highlight
    }
  });
  shape(ell(0, -220, 58, 10, 28), { fill: 'rgba(234,246,251,.6)', lw: 6 });
  if (steam) for (let k = 0; k < 2; k++) { const ph = t * 1.2 + k * .5, y0 = -240 - (ph % 1) * 50, x0 = -18 + k * 36; stroke(spline([[x0, y0], [x0 + 10, y0 - 18], [x0 - 6, y0 - 36], [x0 + 8, y0 - 54]], false), 5, { line: `rgba(255,255,255,${.85 * steam * (1 - (ph % 1))})` }); }
  pop();
}
export function spoon(x, y, a = 0, s = 1, { heap = 1 } = {}) {
  push(); translate(x, y); rotate(a); scale(s);
  shape(noodle([-150, -8], [-40, 0], 0, 14, 12), { fill: '#c9d2dc', lw: 5 });
  shape(ell(0, 0, 44, 26, 26), { fill: '#dfe6ee', lw: 6, shade: () => fillOnly(ell(10, 8, 40, 20, 20), '#b5c0cc', { boil: .2 }) });
  if (heap > 0) shape(spline([[-34, -2], [-16, -2 - 24 * heap], [10, -4 - 30 * heap], [32, -2]]), { fill: PAL.tea, lw: 5, shade: () => fillOnly(rect(4, -50, 40, 60), PAL.teaS, { boil: .2 }) });
  pop();
}
// Rice cooker with a desk fan bolted on: the portal device. on 0..1 glow, dial 0..1, t
export function riceCooker(x, y, s = 1, { on = 0, dial = 0, t = 0, lid = .5 } = {}) {
  push(); translate(x, y); scale(s);
  if (on > 0) { fillOnly(ell(0, -110, 170 * (1 + on * .2), 120, 40), `rgba(216,76,255,${.18 * on})`, { boil: .6 }); fillOnly(ell(0, -110, 130, 90, 40), `rgba(216,76,255,${.18 * on})`, { boil: .6 }); }
  // fan on the side
  push(); translate(118, -150);
  stroke([[-30, 40], [-12, 0]], 6);
  shape(ell(0, 0, 46, 46, 30), { fill: '#9fb4c8', lw: 6 });
  for (let k = 0; k < 3; k++) { const ang = k / 3 * TAU + t * 18 * (.3 + on); shape(spline([[0, 0], [Math.cos(ang) * 38, Math.sin(ang) * 38], [Math.cos(ang + .7) * 36, Math.sin(ang + .7) * 36]]), { fill: '#e7eef5', lw: 4 }); }
  for (let k = 0; k < 6; k++) { const ang = k / 6 * Math.PI; stroke([[Math.cos(ang) * 46, Math.sin(ang) * 46], [-Math.cos(ang) * 46, -Math.sin(ang) * 46]], 3); }
  dot(0, 0, 7);
  pop();
  // lid (hinged at the back, open)
  push(); translate(-80, -148); rotate(-lid * 1.1);
  shape(spline([[0, 0], [20, -26], [140, -30], [166, -4], [160, 6], [0, 6]]), { fill: '#f6f1e8', lw: 6, shade: () => fillOnly(rect(0, -10, 170, 20), '#ddd3c2', { boil: .2 }) });
  pop();
  shape(rr(-100, -156, 200, 156, 46), {
    fill: '#efe8dc', lw: 7, shade: () => { fillOnly(rect(40, -170, 80, 180), '#d7ccb9', { boil: .3 }); fillOnly(rect(-120, -40, 240, 14), '#c9bca6', { boil: .2 }); }
  });
  // wires + duct tape
  stroke(spline([[-90, -60], [-150, -40], [-140, 0], [-190, 10]], false), 5);
  shape(rr(-70, -128, 60, 24, 4), { fill: '#b9b4ac', lw: 4 });
  // dial
  shape(ell(30, -86, 30, 30, 28), { fill: '#59607a', lw: 6 });
  push(); translate(30, -86); rotate(-2.2 + dial * 2.9); stroke([[0, 0], [0, -24]], 6, { line: '#ffe27a' }); pop();
  dot(-6, -100, 5, on > .3 ? PAL.glow : '#7a6f62');
  pop();
}

// —— Portal (violet: the only glowing colour in the film) ——
export function portal(cx, cy, r, t, { open = 1, sx = .78, spin = 1 } = {}) {
  if (open <= .001) return;
  const R = r * open;
  push(); translate(cx, cy); scale(sx, 1);
  fillOnly(ell(0, 0, R * 1.55, R * 1.45, 48), 'rgba(216,76,255,.13)', { boil: .6 });
  fillOnly(ell(0, 0, R * 1.28, R * 1.22, 48), 'rgba(216,76,255,.17)', { boil: .6 });
  const rim = []; const N = 22;
  for (let i = 0; i < N; i++) { const a = i / N * TAU, k = 1 + .08 * (vnoise(i * 1.7 + t * 3) - .5) * 2 + .05 * Math.sin(a * 5 + t * 6); rim.push([Math.cos(a) * R * k, Math.sin(a) * R * k]); }
  shape(spline(rim), {
    fill: '#9a2fe0', lw: 8, shade: () => {
      fillOnly(ell(0, 0, R * .9, R * .9, 40), '#c55cf5', { boil: .3 });
      for (let k = 0; k < 5; k++) {
        const pts = [], pts2 = [];
        for (let j = 0; j <= 22; j++) { const u = j / 22, rr_ = R * (1 - u) * .95, a = k / 5 * TAU + u * 3.6 + t * 2.6 * spin; pts.push([Math.cos(a) * rr_, Math.sin(a) * rr_]); const a2 = a + .55 * (1 - u * .7); pts2.push([Math.cos(a2) * rr_, Math.sin(a2) * rr_]); }
        fillOnly([...pts, ...pts2.reverse()], k % 2 ? '#f0a8ff' : '#6f1aa8', { boil: .4 });
      }
      fillOnly(ell(0, 0, R * .3, R * .3, 24), '#f7d8ff', { boil: .5 });
      fillOnly(ell(0, 0, R * .13, R * .13, 16), '#ffffff', { boil: .5 });
    }
  });
  for (let i = 0; i < 12; i++) { const a = hash(i) * TAU + t * (1.5 + hash(i + 4) * 2), d = R * (1.05 + .25 * ((t * .8 + hash(i + 9)) % 1)); dot(Math.cos(a) * d, Math.sin(a) * d, 5 + hash(i + 2) * 4, i % 3 ? '#f0a8ff' : '#ffffff'); }
  pop();
}

// —— Parn ——
// P: {x,y,s,face,lean,bob,sq, lid,look,brow,worry,mouth:{o,w,sm},blink,closed,happy, armR:{h,bend}, armL, holdR, holdL, legL, legR, headTilt, soot, sweat, blush, glassP, nerv, t}
export function parn(P) {
  const f = P.face ?? 1, t = P.t || 0;
  const jit = P.nerv ? (hash(Math.floor(t * 12) * 3.3) - .5) * 6 * P.nerv : 0;
  push(); translate(P.x + jit, P.y + (P.bob || 0)); scale((P.s ?? 1) * f, (P.s ?? 1) * (P.sq ?? 1));
  const legL = P.legL || [0, 0], legR = P.legR || [0, 0];
  for (const [sx, lg] of [[-1, legL], [1, legR]]) {
    const hip = [sx * 26, -150], ank = [sx * 28 + lg[0], -26 + lg[1]];
    shape(noodle(hip, ank, sx * -5, 42, 34), { fill: PAL.jeans, lw: 7, shade: () => fillOnly(rect(sx > 0 ? 6 : -60, -160, 54, 160), PAL.jeansS, { boil: .3 }) });
    shape(spline([[ank[0] - 28, ank[1] + 26], [ank[0] - 24, ank[1] + 2], [ank[0] + 12, ank[1] - 2], [ank[0] + 48, ank[1] + 14], [ank[0] + 42, ank[1] + 28]]), { fill: PAL.shoe, lw: 7, shade: () => fillOnly(rect(ank[0] - 40, ank[1] + 16, 100, 20), PAL.hood, { boil: .3 }) });
  }
  push(); rotate(P.lean ?? 0);
  const shB = [-60, -342], shF = [54, -340];
  const armB = P.armL || { h: [-22, 165], bend: -16 }, armF = P.armR || { h: [24, 160], bend: 16 };
  const drawArm = (sh, arm, holding) => {
    const hp = [sh[0] + arm.h[0], sh[1] + arm.h[1]];
    shape(noodle(sh, hp, arm.bend ?? 0, 44, 36), { fill: PAL.hood, lw: 7 });
    const ang = Math.atan2(hp[1] - sh[1], hp[0] - sh[0]);
    shape(ell(hp[0] - Math.cos(ang) * 5, hp[1] - Math.sin(ang) * 5, 21, 21, 20), { fill: PAL.gloveS, lw: 6 });
    if (holding === 'glass') { glass(hp[0] + 8, hp[1] + 70, .62, P.glassP || {}); hand(hp[0], hp[1], ang, 20, PAL.glove, { fist: true }); return; }
    if (holding === 'leaves') { for (let k = 0; k < 5; k++) leaf(hp[0] - 20 + k * 14, hp[1] + 10, -.9 + k * .45, 110 + (k % 2) * 30); }
    hand(hp[0], hp[1], ang, 20, PAL.glove, { fist: !!holding || arm.fist });
  };
  drawArm(shB, armB, P.holdL);
  // hood collar behind the neck
  shape(ell(4, -372, 78, 30, 28), { fill: PAL.hoodS, lw: 7 });
  const body = spline([[-24, -374], [-80, -352], [-98, -260], [-102, -150], [0, -136], [102, -146], [98, -252], [82, -346], [30, -374]]);
  shape(body, {
    fill: PAL.hood, lw: 7, shade: () => {
      fillOnly(spline([[-130, -380], [-46, -360], [-64, -250], [-56, -120], [-140, -120]]), PAL.hoodS, { boil: .4 });
      if (P.soot) { for (let i = 0; i < 6; i++) fillOnly(ell(-70 + hash(i * 3.1) * 150, -340 + hash(i * 5.7) * 180, 22 + hash(i) * 20, 16, 14), `rgba(58,49,64,${.6 * P.soot})`, { boil: .4 }); }
    }
  });
  shape(spline([[-58, -232], [58, -236], [62, -178], [0, -166], [-62, -176]]), { fill: PAL.hood, lw: 6 });   // kangaroo pocket
  for (const dx of [-14, 22]) { stroke([[dx, -370], [dx - 4, -310]], 4); dot(dx - 4, -306, 6, PAL.white); }
  shape(noodle([10, -372], [22, -404], 4, 30, 30), { fill: PAL.skin, lw: 6 });
  push(); translate(34, -476); rotate(P.headTilt ?? .06); head_parn(P); pop();
  drawArm(shF, armF, P.holdR);
  pop();
  if (P.sweat != null) sweat(140, -560 + (P.sweat % 1) * 24, 1.1);
  pop();
}
function head_parn(P) {
  const t = P.t || 0;
  shape(ell(-70, -26, 52, 48, 26), { fill: PAL.hair, lw: 7, shade: () => fillOnly(ell(-84, -10, 34, 40, 20), PAL.hairS, { boil: .3 }) });    // bun
  shape(ell(-64, 10, 16, 24, 18), { fill: PAL.skin, lw: 6, shade: () => fillOnly(ell(-60, 12, 6, 12, 12), PAL.skinS, { boil: .3 }) });       // ear
  const HD = spline([[-6, -104], [52, -96], [82, -54], [86, 8], [72, 62], [38, 94], [0, 100], [-40, 86], [-70, 42], [-76, -18], [-54, -82]]);
  shape(HD, {
    fill: PAL.skin, lw: 7, shade: () => {
      fillOnly(spline([[-90, -10], [-60, -110], [-100, -120]]), PAL.skinS, { boil: .3 });
      fillOnly(ell(70, 40, 18, 11, 14), PAL.blush, { boil: .3, alpha: .7 + (P.blush || 0) * .3 });
      fillOnly(ell(-6, 44, 16, 10, 14), PAL.blush, { boil: .3, alpha: .55 + (P.blush || 0) * .3 });
      if (P.soot) for (const [sx, sy, r] of [[-36, -50, 20], [76, 6, 14], [-50, 26, 16], [20, -78, 18]]) fillOnly(ell(sx, sy, r, r * .6, 12), `rgba(58,49,64,${.5 * P.soot})`, { boil: .3 });
    }
  });
  // fringe
  shape(spline([[-80, -16], [-74, -86], [-16, -120], [58, -108], [92, -62], [72, -58], [44, -82], [24, -60], [-6, -78], [-34, -52], [-58, -26]]), { fill: PAL.hair, lw: 6, shade: () => fillOnly(ell(40, -70, 50, 30, 20), PAL.hairS, { boil: .3 }) });
  // eyes
  const lid = P.blink ? 1 : clamp(P.lid ?? .18, 0, 1), look = P.look || [0, 0];
  const pj = P.nerv ? (hash(Math.floor(t * 24) * 1.7) - .5) * 3 * P.nerv : 0;
  eye(10, -6, 30, 36, { lid, look, closed: P.closed, happy: P.happy, pupil: 4.6, jitter: pj });
  eye(58, -8, 23, 30, { lid, look, closed: P.closed, happy: P.happy, pupil: 4.2, jitter: pj });
  // brows: brow > 0 raised; worry > 0 inner ends up
  const br = P.brow ?? 0, wr = P.worry ?? 0;
  stroke([[-16, -56 - br * 12 + wr * 4], [30, -60 - br * 12 - wr * 10]], 8, { line: PAL.hair });
  stroke([[44, -60 - br * 12 - wr * 10], [78, -54 - br * 12 + wr * 4]], 7, { line: PAL.hair });
  stroke(spline([[36, 8], [44, 26], [38, 32]], false), 5);       // nose
  const m = P.mouth || {};
  mouth(40, 62, 52, { o: m.o || 0, w: m.w ?? 1, sm: m.sm ?? .35, skew: m.skew || 0, lw: 6 });
  // colander helmet + fork antennae
  push(); translate(8, -96);
  for (const [ax, a0] of [[-34, -.35], [42, .3]]) {
    push(); translate(ax, -62); rotate(a0 + Math.sin(t * 7 + ax) * .06);
    stroke([[0, 0], [0, -58]], 6, { line: '#8f9aa8' }); stroke([[0, -10], [0, -58]], 6);
    for (const tx_ of [-10, 0, 10]) stroke([[tx_, -58], [tx_, -84]], 4);
    stroke([[-10, -58], [10, -58]], 4);
    dot(0, -92, 9, ax < 0 ? '#ff5a4f' : '#35b8a8');
    pop();
  }
  const dome = [...arc(0, 6, 104, 92, Math.PI, TAU, 30)];
  shape(dome, {
    fill: PAL.col, lw: 7, shade: () => {
      fillOnly(ell(46, -40, 70, 60, 24), PAL.colS, { boil: .3 });
      for (let r = 0; r < 3; r++) for (let c = -3; c <= 3; c++) { const hx = c * 24 + (r % 2) * 12, hy = -14 - r * 24; if (Math.hypot(hx / 100, (hy - 6) / 88) < .9) dot(hx, hy, 4.5, '#5d6676'); }
      if (P.soot) fillOnly(ell(-30, -30, 50, 26, 16), `rgba(58,49,64,${.6 * P.soot})`, { boil: .3 });
    }
  });
  shape(rr(-114, -2, 228, 20, 8), { fill: PAL.colS, lw: 6 });
  for (const sx of [-1, 1]) shape(ell(sx * 120, 6, 16, 9, 14), { fill: PAL.colS, lw: 5 });
  if (P.soot) for (let k = 0; k < 2; k++) { const ph = (t * .9 + k * .5) % 1; stroke(spline([[-10 + k * 40, -90 - ph * 60], [6 + k * 40, -110 - ph * 60], [-8 + k * 40, -130 - ph * 60]], false), 6, { line: `rgba(90,80,96,${.7 * (1 - ph)})` }); }
  pop();
}

// —— Nor, the tea-sprout creature ——
// {x,y,s,face,look,blink,happy,o,drool,armsUp,hold:'pouch'|'glass',sq,t,lean}
export function nor(P) {
  const t = P.t || 0, f = P.face ?? 1;
  push(); translate(P.x, P.y); scale((P.s ?? 1) * f, (P.s ?? 1) * (P.sq ?? 1)); rotate(P.lean || 0);
  for (const sx of [-1, 1]) shape(ell(sx * 34, -8, 24, 14, 16), { fill: P.norS || PAL.norS, lw: 6 });
  // leaves on top (sway)
  leaf(-14, -146, -.45 + Math.sin(t * 3) * .08, 70);
  leaf(16, -148, .4 + Math.sin(t * 3 + 1) * .08, 82);
  const R = 76, pts = [];
  for (let i = 0; i < 26; i++) { const a = i / 26 * TAU, k = 1 + .06 * (i % 2 ? 1 : -.4); pts.push([Math.cos(a) * R * k, -76 + Math.sin(a) * R * .92 * k]); }
  shape(pts, {
    fill: PAL.nor, lw: 7, shade: () => {
      fillOnly(ell(30, -40, 70, 60, 24), PAL.norS, { boil: .3 });
      fillOnly(ell(-40, -110, 14, 9, 10), 'rgba(255,255,255,.45)', { boil: .2 });
    }
  });
  // arms
  const up = P.armsUp ?? 0;
  for (const sx of [-1, 1]) shape(noodle([sx * 62, -70], [sx * (86 - up * 10), -70 - lerp(-30, 150, up)], sx * 10, 16, 12), { fill: PAL.nor, lw: 6 });
  // eyes
  const look = P.look || [0, 0];
  for (const ex of [-26, 26]) {
    if (P.blink) stroke([[ex - 18, -94], [ex + 18, -94]], 6);
    else if (P.happy) stroke(arc(ex, -88, 16, 13, Math.PI * 1.1, Math.PI * 1.9, 10), 6);
    else shape(ell(ex, -94, 22, 27, 26), { fill: PAL.white, lw: 6, shade: () => { dot(ex + look[0] * 9, -94 + look[1] * 10, 6); dot(ex + look[0] * 9 + 3, -94 + look[1] * 10 - 4, 2.2, '#fff'); } });
  }
  mouth(0, -52, 30, { o: P.o || 0, sm: P.happy ? 1 : .6, lw: 5, teeth: false });
  if (P.drool) { const L = 14 + P.drool * 26; shape(spline([[6, -46], [12, -46], [11, -46 + L * .8], [8, -46 + L], [5, -46 + L * .8]]), { fill: PAL.tea, lw: 4 }); }
  pop();
}
