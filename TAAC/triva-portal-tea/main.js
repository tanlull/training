// ชาไทยข้ามมิติ — Sci-Fi Sitcom Toon
import { clamp, lerp, seg, ss, eo, ei, eio, back, spring, hash, TAU } from '/core/lib.js';
import { W, H, INK, init, frame, g, push, pop, translate, rotate, scale, shape, fillOnly, stroke, ell, arc, rr, rect, spline, dot, text, screenRect, reset } from './toon.js';
import { parn, nor, pouch, glass, spoon, riceCooker, portal, hand, leaf, PAL } from './chars.js';
import * as Wd from './worlds.js';
import { q, build } from './story.js';

init(document.getElementById('c'));
const J = async f => { try { const r = await fetch(f); if (r.ok) return await r.json(); } catch (e) { } return null; };
const LINES = await J('lines.json'), DURS = (await J('voices/dur.json')) || {}, LIPS = (await J('voices/lips.json')) || {};
const LINE = Object.fromEntries(LINES.map(l => [l.id, l]));
const { HOME, VO, SHOTS, WIPES, TAGS, T, CUES, DUR, tPour, tSip, tWide, tEnd } = build(DURS);
const vdur = id => DURS[id] ?? LINE[id].text.length * .08;
const shotAt = t => SHOTS.find(s => t >= s[0] && t < s[1]) || SHOTS[SHOTS.length - 1];

// —— lip sync (12 fps drawings) ——
function talk(t) {
  const tq = q(t);
  for (const [id, t0] of Object.entries(VO)) {
    if (tq >= t0 && tq < t0 + vdur(id)) {
      const k = Math.floor((tq - t0) * 24), lp = LIPS[id];
      const o = lp ? (lp.o[k] ?? 0) : .5 * (1 + Math.sin(tq * 20)) / 2, b = lp ? (lp.b[k] ?? .5) : .5;
      return { o, w: .8 + .4 * b - .2 * o, talking: true };
    }
  }
  return { o: 0, w: 1, talking: false };
}
const popOpen = x => x <= 0 ? 0 : back(clamp(x / .3), 1.6);
function cam(cx, cy, z, rot = 0, shake = 0, t = 0) {
  reset(); translate(W / 2, H / 2);
  if (shake) { const f = Math.floor(t * 24); translate((hash(f) - .5) * shake * 2, (hash(f + 77) - .5) * shake * 2); }
  scale(z); if (rot) rotate(rot); translate(-cx, -cy);
}
const landSq = (t, tl) => { const u = t - tl; if (u < 0 || u > .5) return 1; return 1 - .22 * Math.exp(-u * 9) * Math.cos(u * 30); };
const arcPos = (t, t0, t1, a, b, h) => { const u = clamp((t - t0) / (t1 - t0)); return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * h]; };
function spit(P, t, t0, tl, from, h = 160) {
  if (t < t0) return null;
  if (t < tl) { const [x, y] = arcPos(t, t0, tl, from, [P.x, P.y], h); const u = seg(t, t0, tl); return { ...P, x, y, sq: 1.2 - u * .2, lean: (P.lean || 0) + (1 - u) * .6, s: (P.s ?? 1) * lerp(.35, 1, eo(u * 2)), armR: { h: [60, -160], bend: 30 }, armL: { h: [-60, -160], bend: -30 } }; }
  return { ...P, sq: (P.sq ?? 1) * landSq(t, tl) };
}
function sucked(P, t, t0, t1, px, py) {
  const u = ei(seg(t, t0, t1)); if (u <= 0) return P;
  return { ...P, x: lerp(P.x, px, u), y: lerp(P.y, py + 200, u), s: (P.s ?? 1) * (1 - u * .95), sq: 1 + u * .6, lean: (P.lean || 0) + u * .5 };
}
const blinkAt = (t, list, d = .12) => list.some(b => t >= b && t < b + d);
const idleBlink = t => { const k = Math.floor(t * 12) % 40; return k === 0 || k === 1; };

// Parn's default pose: talking drives the mouth and a small nod; breathing on twos
function Pn(t, o = {}) {
  const m = talk(t), tq = q(t);
  const base = { x: 900, y: 1000, s: 1, face: 1, t, lid: .18, look: [-.25, .05], brow: .1, mouth: { o: m.o, w: m.w, sm: .35 }, sq: 1 + .008 * Math.sin(tq * 2.4), headTilt: .06 + (m.talking ? (m.o - .3) * .06 : 0), blink: idleBlink(t) };
  const r = { ...base, ...o };
  if (o.mouth) r.mouth = { o: m.o * (o.mouth.mul ?? 1), w: m.w, ...o.mouth, ...(m.talking && o.mouth.o == null ? { o: m.o * (o.mouth.mul ?? 1) } : {}) };
  return r;
}
// hand target in world space → arm vector for a Parn pose (front arm by default)
function reach(P, target, back_ = false) {
  const s = P.s ?? 1, f = P.face ?? 1, sh = back_ ? [-60, -342] : [54, -340];
  return [((target[0] - P.x) / (s * f)) - sh[0], ((target[1] - P.y) / s) - sh[1]];
}

const SH = {};
// ———— Act 1: the night kitchen ————
SH.kOpen = (t, tq) => {
  cam(lerp(880, 840, ss(seg(t, 0, 3.6))), lerp(560, 520, ss(seg(t, 0, 3.6))), lerp(1.0, 1.22, eio(seg(t, 0, 3.6))));
  Wd.kitchen(t, { pal: 'night', boil: 1, device: { on: .25 + .2 * (Math.floor(t * 12) % 3 === 0), dial: .3 } });
  // she points back at the mess with her thumb, frazzled
  const pt = ss(seg(tq, 1.6, 1.9)) * (1 - ss(seg(tq, 3.0, 3.3)));
  parn(Pn(t, { x: 860, worry: .7, brow: .3, sweat: t * 1.2, armL: { h: [lerp(-22, -150, pt), lerp(165, -10, pt)], bend: -30 }, armR: { h: [40, 120], bend: 30 }, look: [-.3, 0] }));
};
SH.dial = (t, tq) => {
  const sh = t > T.dialTurn[0] && t < T.dialTurn[1] + .2 ? 6 : 0;
  cam(1530, 535, 3.1, 0, sh, t);
  const turn = ss(seg(tq, T.dialTurn[0], T.dialTurn[1]));
  const on = t > T.spark ? .6 + .4 * (Math.floor(t * 24) % 2) : .25;
  Wd.kitchen(t, { pal: 'night', boil: 1, device: { on, dial: lerp(.3, 1, turn) } });
  // gloved hand on the dial (anticipation: slight back-turn first)
  const pre = Math.sin(seg(tq, 3.75, 4.0) * Math.PI) * .15;
  const ang = -2.2 + lerp(.3, 1, turn) * 2.9 - pre;
  const enter = eo(seg(t, 3.6, 3.85));
  hand(1530 + Math.cos(ang) * 20 - 40 * (1 - enter), 530 + Math.sin(ang) * 20 + 90 * (1 - enter), ang + 1.6, 24, PAL.glove, { fist: true });
  if (t > T.spark) for (let i = 0; i < 8; i++) { const a = hash(i + Math.floor(t * 12) * 9) * TAU, d = 40 + hash(i * 3 + Math.floor(t * 12)) * 60; stroke([[1500 + Math.cos(a) * 30, 400 + Math.sin(a) * 30], [1500 + Math.cos(a) * d, 400 + Math.sin(a) * d]], 4, { line: '#f0a8ff' }); }
};
SH.kPortal = (t, tq) => {
  const r = ei(seg(t, T.rush[0], T.rush[1]));
  const sh = t > T.burst && t < T.burst + .4 ? 12 * (1 - seg(t, T.burst, T.burst + .4)) : 0;
  cam(lerp(1180, 1500, r), lerp(540, 330, r), lerp(1.0, 7, r), 0, sh, t);
  Wd.kitchen(t, { pal: 'night', boil: 1, device: { on: 1, dial: 1 } });
  portal(1500, 330, 210, t, { open: popOpen(t - T.burst) });
  let P = Pn(t, { x: 1000, nerv: 1, lid: 0, brow: .8, worry: .3, look: [.6, -.4], mouth: { o: .7, sm: -.2 }, armR: { h: [80, -120], bend: 30 }, armL: { h: [-70, -110], bend: -30 } });
  P = sucked(P, t, T.suck[0], T.suck[1], 1500, 330);
  if (t < T.suck[1]) parn(P);
};
// ———— Act 2: the tea mountain ————
const LEAVES = [[180, 1320, -.35, 560, 0], [1760, 1360, .38, 600, 1], [1180, 1480, .12, 460, 2]];
SH.mWide = (t, tq) => {
  const cy = lerp(880, 560, eio(seg(t, 6.8, 8.6)));
  cam(960, cy, 1.0);
  Wd.teaMountain(t);
  const op = t < 7.6 ? popOpen(t - 6.85) : 1 - ei(seg(t, 7.6, 7.9));
  portal(560, 540, 150, t, { open: op });
  const awe = seg(tq, 7.9, 8.3);
  const P = spit(Pn(t, { x: 960, y: 1010, look: [lerp(.2, -.2, awe), -.3], brow: .6, lid: 0, mouth: { sm: .8, mul: 1 }, armR: { h: [lerp(30, 110, awe), lerp(150, 10, awe)], bend: 30 }, armL: { h: [lerp(-30, -110, awe), lerp(150, 10, awe)], bend: -30 } }), tq, T.mSpit, T.mLand, [560, 540], 160);
  if (P) parn(P);
  Wd.bigLeaves(t, LEAVES);
};
function bush(x, y, s = 1) { for (const [dx, dy, r] of [[-70, -20, 70], [0, -50, 80], [70, -20, 70]]) shape(ell(x + dx * s, y + dy * s, r * s, r * .8 * s, 26), { fill: '#3e8f52', lw: 7, shade: () => fillOnly(ell(x + dx * s + 30 * s, y + dy * s + 20 * s, r * s, r * .6 * s, 20), '#2f7a43', { boil: .3 }) }); }
SH.mTwo = (t, tq) => {
  cam(1010, 640, 1.35);
  Wd.teaMountain(t);
  const pp = back(seg(tq, T.norPop, T.norPop + .3), 2.2);
  if (t >= T.norPop) nor({ x: 1250, y: 1010 + (1 - pp) * 220, s: .9, face: -1, t, look: [-.7, -.3], drool: seg(t, 11.3, 12.2), blink: blinkAt(tq, [11.7]) });
  bush(1250, 1040, 1.1);
  const lookDown = seg(tq, T.norPop + .25, T.norPop + .5);
  parn(Pn(t, { x: 840, y: 1010, holdR: 'leaves', armR: { h: [60, 70], bend: 40 }, armL: { h: [80, 90], bend: -30 }, look: [lerp(-.2, .8, lookDown), lerp(-.1, .5, lookDown)], brow: lerp(.4, .8, lookDown), lid: 0, mouth: { sm: lerp(.8, .1, lookDown), o: lookDown > 0 && lookDown < 1 ? .4 : null } }));
};
SH.mReact = (t, tq) => {
  const r = ei(seg(t, T.mRush[0], T.mRush[1]));
  cam(lerp(975, 1220, r), lerp(470, 420, r), lerp(2.35, 7, r) + seg(t, 12.4, 13.7) * .1);
  Wd.teaMountain(t);
  portal(1220, 420, 200, t, { open: popOpen(t - T.mOpen) });
  const tap = Math.sin(seg(tq, T.tap - .1, T.tap + .25) * Math.PI);
  let P = Pn(t, { x: 900, y: 1010, holdR: 'leaves', armR: { h: [60, 70], bend: 40 }, lid: .55, look: [-.15, .1], brow: -.2, mouth: { sm: -.4 }, armL: { h: [lerp(80, 80, tap), lerp(90, -250, tap)], bend: -40 } });
  P = sucked(P, t, T.mSuck[0], T.mSuck[1], 1220, 420);
  if (t < T.mSuck[1]) parn(P);
  if (t > 13.0 && t < T.mSuck[1]) nor({ x: lerp(1080, 1220, ei(seg(t, T.mSuck[0] + .05, T.mSuck[1]))), y: lerp(800, 470, ei(seg(t, 13.0, 13.4))), s: .45, face: -1, t, look: [-.5, 0], lean: -.4 });
};
// ———— Act 3: the extraction-machine world ————
function factoryCast(t, tq, o = {}) {
  const pull = ss(seg(tq, T.lever[0], T.lever[1])), ant = Math.sin(seg(tq, T.lever[0] - .25, T.lever[0]) * Math.PI);
  const g_ = ss(seg(t, T.gauge[0], T.gauge[1]));
  Wd.factory(t, { press: pull, gauge: g_, shakeAmt: g_ });
  const handle = [1050 - 180 * Math.cos(-.9 + pull * 1.3), 450 - 180 * Math.sin(-.9 + pull * 1.3)];
  let P = Pn(t, { x: 760, y: 1000, s: .9, lid: 0, brow: .5, look: [.5, -.3], lean: -.06 * ant + .1 * pull, nerv: g_ > .5 ? g_ : 0, worry: g_, sweat: g_ > .4 ? t : null });
  if (tq > T.lever[0] - .4) { P.armR = { h: reach(P, handle), bend: 20, fist: true }; P.armL = { h: reach(P, [handle[0] - 20, handle[1] + 10], true), bend: -20, fist: true }; }
  else P.armR = { h: [40, 120], bend: 30 };
  P = spit(P, tq, T.fSpit, T.fLand, [400, 200], 100);
  if (P) parn(P);
  // Nor clings to the colander
  if (P && tq > T.fLand) nor({ x: P.x + 30 * .9, y: P.y - 600 * .9, s: .38, face: 1, t, look: [.6, .2], blink: g_ > .6 && Math.floor(t * 12) % 4 === 0, nerv: g_ });
}
SH.fWide = (t, tq) => {
  const w = eio(seg(t, T.whip[0], T.whip[1]));
  const blur = t > T.whip[0] && t < T.whip[1];
  cam(lerp(1380, 1080, w), lerp(430, 540, w), lerp(1.25, .95, w) + seg(t, 15.6, 18.6) * .08);
  factoryCast(t, tq);
  if (blur) for (let i = 0; i < 14; i++) { reset(); stroke([[-100, 60 + i * 75], [2100, 60 + i * 75 + 10]], 10, { line: 'rgba(27,20,34,.35)', boil: 0 }); }
};
SH.fGauge = (t, tq) => {
  const b = seg(t, T.boom, T.boom + .7);
  const sh = t > T.boom - .5 ? (t < T.boom ? 6 : 22 * (1 - seg(t, T.boom, T.boom + .9))) : 3;
  cam(1210, 350, lerp(2.8, 3.1, seg(t, 18.6, T.boom)), 0, sh, t);
  factoryCast(t, tq);
  reset();
  if (b > 0) { cam(1210, 350, 3.0, 0, sh, t); Wd.boom(1210, 350, b); }
  const sm = seg(t, T.smoke[0], T.smoke[1]);
  if (sm > 0) { reset(); for (let i = 0; i < 9; i++) shape(ell(200 + i * 200 + Math.sin(i) * 60, 540 + Math.cos(i * 2) * 200, 260 + sm * 120, 220 + sm * 80, 26), { fill: i % 2 ? '#4a4048' : '#5a5058', lw: 8 }); }
};
// ———— Act 4: the beige morning kitchen ("suspiciously normal") ————
const NOR_C = [1220, 616];
function dayKitchen(t, o = {}) { Wd.kitchen(t, { pal: 'day', boil: 0, showPot: true, device: { on: o.devOn ?? (.25 + .15 * (Math.floor(t * 8) % 3 === 0)), dial: o.dial ?? .2, lid: .35 } }); }
function pouchHeld(tq) {
  const g1 = ss(seg(tq, T.grab[0], T.grab[1])), l1 = back(seg(tq, T.lift[0], T.lift[1]), 1.4);
  return { x: lerp(1360, NOR_C[0] + 4, g1), y: lerp(616, NOR_C[1] - 150, l1), up: l1 };
}
SH.hDead = (t, tq) => {
  cam(lerp(1040, 1080, seg(t, HOME + .8, 24.6)), lerp(600, 580, seg(t, HOME + .8, 24.6)), lerp(1.0, 1.14, ss(seg(t, HOME + .8, 24.6))));
  dayKitchen(t);
  const op = t < T.hClose ? popOpen(t - HOME) : 1 - ei(seg(t, T.hClose, T.hClose + .3));
  portal(1500, 360, 170, t, { open: op });
  const P = spit(Pn(t, { x: 860, y: 1000, soot: 1, lid: .62, look: [0, 0], brow: -.1, mouth: { sm: -.1, o: 0 }, blink: blinkAt(tq, [T.pBlink], .25), armR: { h: [26, 168], bend: 10 }, armL: { h: [-26, 168], bend: -10 } }), tq, T.hSpitP, T.hLandP, [1500, 360], 140);
  if (P) parn(P);
  const ph = pouchHeld(tq);
  pouch(ph.x, ph.y, .55, {});
  const N = spit({ x: NOR_C[0], y: NOR_C[1], s: .55, face: 1, t, look: tq > T.nLook ? [.8, .2] : [-.3, .1], blink: blinkAt(tq, [T.nBlink], .17), armsUp: ph.up, drool: 0 }, tq, T.hSpitN, T.hLandN, [1500, 360], 120);
  if (N) nor(N);
};
SH.hReveal = (t, tq) => {
  cam(1230, lerp(462, 452, seg(t, 24.6, tPour)), lerp(1.95, 2.05, seg(t, 24.6, tPour)));
  dayKitchen(t);
  const cr = t > T.crinkle && t < T.crinkle + .5;
  nor({ x: NOR_C[0], y: NOR_C[1], s: .55, face: 1, t, look: [-.6, 0], armsUp: 1, happy: t > 25.8, o: 0 });
  pouch(NOR_C[0] + 4 + (cr ? Math.sin(t * 60) * 3 : 0), NOR_C[1] - 150, .55, { crinkle: cr ? 1 : 0, a: Math.sin(t * 2) * .03 });
  const wow = back(seg(tq, 24.75, 25.0), 2);
  parn(Pn(t, { x: 880, y: 1000, soot: 1, lid: 0, look: [.8, -.6], brow: lerp(0, 1, wow), mouth: { sm: .6 }, headTilt: -.05 }));
};
SH.hPour = (t, tq) => {
  cam(1100, lerp(470, 430, seg(t, tPour, tSip)), lerp(2.0, 2.25, ss(seg(t, tPour, tSip))));
  dayKitchen(t);
  pouch(1360, 616, .55);
  const bl = ss(seg(t, T.bloom[0], T.bloom[1])), st = seg(t, T.stir[0], T.stir[1]);
  glass(1100, 616, 1, { bloom: bl, t, stir: st });
  // spoon: in from the right, tip, then stir
  const ein = eo(seg(tq, T.spoonIn, T.spoonIn + .35)), tip = ss(seg(tq, T.tip[0], T.tip[1]));
  let sx = lerp(1500, 1170, ein), sy = lerp(300, 330, ein), sa = lerp(.15, -.9, tip);
  if (st > 0 && st < 1) { const a = q(t) * 14; sx = 1150 + Math.cos(a) * 20; sy = 420 + Math.sin(a) * 6; sa = -1.2; }
  if (t > T.stir[1]) { sx = lerp(1150, 1500, ei(seg(t, T.stir[1], T.stir[1] + .4))); sy = 330; sa = -.3; }
  if (sx < 1490) {
    spoon(sx, sy, sa, 1, { heap: 1 - tip });
    hand(sx + 150 * Math.cos(sa), sy + 150 * Math.sin(sa) + 8, sa + Math.PI, 22, PAL.glove, { fist: true });
  }
  // powder stream (flat orange dots)
  if (tip > .2 && t < T.tip[1] + .35) for (let i = 0; i < 16; i++) { const u = (t * 3 + i / 16) % 1; dot(1130 + hash(i) * 30 - 15, lerp(320, 560, u), 5 + hash(i + 3) * 3, PAL.tea); }
  // "2 กรัม" call-out
  const c = back(seg(t, tPour + .3, tPour + .45), 2) * (1 - seg(t, tPour + 2.6, tPour + 2.75));
  if (c > 0) { push(); translate(1340, 300); scale(c); shape(rr(-80, -40, 160, 80, 30), { fill: '#fff6dd', lw: 6 }); shape([[-30, 38], [-60, 80], [0, 38]], { fill: '#fff6dd', lw: 6 }); fillOnly(rect(-30, 30, 30, 14), '#fff6dd', { boil: 0 }); text('2 กรัม', 0, 0, { font: '700 40px Mitr', fill: PAL.teaS }); pop(); }
};
function vanilla(t, t0) {
  for (let i = 0; i < 7; i++) {
    const u = ((t - t0) * .35 + hash(i)) % 1; if (t < t0 + hash(i * 2) * .5) continue;
    const x = 700 + hash(i * 7) * 560 + Math.sin((t + i) * 2) * 30, y = 620 - u * 420, a = (1 - u) * Math.min(1, (t - t0) * 2);
    push(); translate(x, y); rotate(t * .8 + i);
    if (i % 2) stroke(spline([[0, 0], [20, -10], [10, -30], [-10, -20], [-4, -6]], false), 6, { line: `rgba(255,243,214,${a})`, boil: .6 });
    else { for (let k = 0; k < 5; k++) { const b = k / 5 * TAU; shape(ell(Math.cos(b) * 12, Math.sin(b) * 12, 10, 6, 10), { fill: `rgba(255,246,221,${a})`, lw: 4, line: `rgba(27,20,34,${a})` }); } dot(0, 0, 5, `rgba(240,192,80,${a})`); }
    pop();
  }
}
SH.hSip = (t, tq) => {
  const k = ss(seg(t, tSip, tWide));
  cam(lerp(980, 990, k), lerp(500, 520, k), lerp(2.35, 1.9, k));
  dayKitchen(t);
  const sip = ss(seg(tq, T.sip[0], T.sip[1]));
  const shut = tq > T.eyesShut;
  const P = Pn(t, { x: 880, y: 1000, soot: .45, holdR: 'glass', glassP: { bloom: 1, t, steam: 1 - sip * .6 }, armR: { h: [lerp(60, 70, sip), lerp(100, -12, sip)], bend: 40 }, lid: shut ? 0 : .1, closed: shut, brow: shut ? .9 : .4, blush: shut ? 1 : 0, look: [.3, .2], mouth: { sm: shut ? 1 : .5 }, headTilt: shut ? -.08 : .04 });
  parn(P);
  if (tq > T.vanilla) vanilla(t, T.vanilla);
};
SH.hWide = (t, tq) => {
  const k = ss(seg(t, tWide, tEnd));
  cam(lerp(1060, 1080, k), lerp(560, 560, k), lerp(1.12, 1.0, k));
  const fl = seg(tq, T.flip, T.flip + .25);
  const devOn = fl >= 1 ? 0 : .3 + .15 * (Math.floor(t * 8) % 3 === 0);
  dayKitchen(t, { devOn, dial: lerp(.2, 0, fl) });
  // after the flip, a little puff of violet dies out
  if (fl > 0 && fl < 1) shape(ell(1500, 470, 90 * (1 - fl), 60 * (1 - fl), 20), { fill: 'rgba(216,76,255,.35)', lw: 5 });
  pouch(1080, 616, .5);
  const walk = ss(seg(tq, tWide + .2, T.flip - .1));
  nor({ x: lerp(NOR_C[0], 1390, walk), y: NOR_C[1], s: .5, face: 1, t, look: [.7, 0], armsUp: fl > 0 && fl < 1 ? .5 : 0, happy: tq > T.flip + .3, sq: walk > 0 && walk < 1 ? 1 + .05 * Math.sin(tq * 30) : 1 });
  const toast = back(seg(tq, T.toast[0], T.toast[1]), 1.6);
  parn(Pn(t, { x: 820, y: 1000, soot: .45, holdR: 'glass', glassP: { bloom: 1, t, steam: .4 }, armR: { h: [lerp(60, 120, toast), lerp(100, -140, toast)], bend: 30 }, happy: tq > T.toast[0], brow: .6, look: [-.3, 0], mouth: { sm: .9 } }));
};
// ———— End card ————
function endCard(t) {
  const k = t - T.end;
  reset(); Wd.endBg(t);
  const ps = back(seg(q(t), T.end, T.end + .3), 1.8);
  push(); translate(560, 900); scale(ps); translate(-560, -900); pouch(560, 900, 1.55, { a: Math.sin(t * 1.5) * .02 }); pop();
  if (k > .9) nor({ x: 880, y: 960 + (1 - back(seg(k, .9, 1.2), 2)) * 140, s: 1.05, face: -1, t, look: [-.4, -.3], happy: k > 2.2, blink: blinkAt(k, [1.8]) });
  const a = back(seg(q(t), T.end + .2, T.end + .45), 2);
  push(); translate(1340, 360); scale(a); text('TRIVA', 0, 0, { font: '400 150px Bungee', fill: '#fff6dd', outlineW: 18 }); pop();
  const b = ss(seg(t, T.end + .4, T.end + .7));
  g.globalAlpha = b;
  text('ผงชาไทยสำเร็จรูป', 1340, 505, { font: '700 66px Mitr', fill: '#fff', outlineW: 12 });
  text('100 กรัม', 1340, 600, { font: '700 52px Mitr', fill: '#ffe08a', outlineW: 10 });
  g.globalAlpha = 1;
  for (let i = 0; i < 5; i++) {
    const s0 = T.stars[0] + i * .13, u = back(seg(q(t), s0, s0 + .17), 2.6);
    if (u <= 0) continue;
    const x = 1340 + (i - 2) * 118, y = 730, R = 48 * u, pts = [];
    for (let j = 0; j < 10; j++) { const an = -Math.PI / 2 + j * Math.PI / 5, r = j % 2 ? R * .45 : R; pts.push([x + Math.cos(an) * r, y + Math.sin(an) * r]); }
    shape(pts, { fill: '#ffd23f', lw: 7 });
  }
}

// —— overlays ——
function wipe(t) {
  for (const [tc, h] of WIPES) {
    const d = Math.abs(t - tc); if (d >= h) continue;
    const u = ss(1 - d / h);
    reset(); portal(960, 540, lerp(120, 1500, u), t * 1.6, { open: 1, sx: 1, spin: 2 });
  }
}
function titleCard(t) {
  const [a, b] = T.title; if (t < a || t >= b) return;
  const u = seg(q(t), a, a + .25), s = u < 1 ? back(u, 2.4) : 1, out = 1 - seg(t, b - .2, b);
  reset(); translate(960, 128); scale(s * out, s); rotate(-.03);
  text('ชาไทยข้ามมิติ', 10, 10, { font: '400 104px Chonburi', fill: '#d84cff', outlineW: 18, outlineCol: INK });
  text('ชาไทยข้ามมิติ', 0, 0, { font: '400 104px Chonburi', fill: '#fff3d6', outlineW: 18, outlineCol: INK });
}
function tag(t) {
  for (const [a, b, id, desc, bg, fg] of TAGS) {
    if (t < a || t >= b) continue;
    const u = t - a, n = Math.floor(u * 30), full = id + '  ' + desc, s1 = [...full].slice(0, n).join('');
    reset();
    const p = back(seg(t, a, a + .18), 2.2);
    push(); translate(56, 56); scale(p);
    g.font = '700 44px "Chakra Petch"'; const w1 = g.measureText(full).width + 70;
    shape(rr(0, 0, Math.max(300, w1), 78, 12), { fill: bg, lw: 6 });
    text('▶ ' + s1 + (n < full.length && Math.floor(t * 6) % 2 ? '█' : ''), 22, 42, { font: '700 44px "Chakra Petch"', fill: fg, align: 'left' });
    pop();
  }
}
const SUB_CUTS = [HOME, tEnd];
const SUBS = Object.entries(VO).map(([id, t0]) => {
  const L = LINE[id], d = vdur(id);
  let t1 = t0 + Math.max(1.8, d + .6);
  const nxt = Object.values(VO).filter(x => x > t0 + .1).sort((a, b) => a - b)[0];
  if (nxt && t1 > nxt - .05) t1 = nxt - .05;
  const cut = SUB_CUTS.find(c => c > t0 + .1); if (cut && t1 > cut) t1 = cut - .02;
  return { id, t0, t1, text: L.sub || L.text };
});
function wrapSub(str) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.font = '700 54px Mitr';
  if (g.measureText(str).width < 1300) return [str];
  const mid = str.length / 2; let best = -1;
  for (let i = 0; i < str.length; i++) if (str[i] === ' ' && (best < 0 || Math.abs(i - mid) < Math.abs(best - mid))) best = i;
  return [str.slice(0, best), str.slice(best + 1)];
}
function subs(t) {
  const s = SUBS.find(s => t >= s.t0 && t < s.t1); if (!s) return;
  const lines = wrapSub(s.text), pop_ = back(seg(t, s.t0, s.t0 + .12), 2);
  g.setTransform(1, 0, 0, 1, 0, 0); g.font = '700 54px Mitr';
  const tw = Math.max(...lines.map(l => g.measureText(l).width)); const nw = 104;
  const total = nw + 22 + tw, x0 = (W - total) / 2, y0 = H - 96 - (lines.length - 1) * 70;
  reset();
  push(); translate(x0 + nw / 2, y0 - 4); scale(pop_); translate(-nw / 2, 0);
  shape(rr(0, -24, nw, 48, 16), { fill: PAL.hood, lw: 5 });
  text('ป่าน', nw / 2, 0, { font: '700 30px Mitr', fill: '#fff' });
  pop();
  lines.forEach((l, k) => text(l, x0 + nw + 22, y0 + k * 70, { font: '700 54px Mitr', fill: '#fff', align: 'left', outlineW: 11 }));
}

function render(t) {
  frame(t);
  screenRect('#000');
  const [, , name] = shotAt(t), tq = q(t);
  if (name === 'end') endCard(t); else SH[name](t, tq);
  wipe(t);
  titleCard(t);
  tag(t);
  subs(t);
}

// —— on-screen texts for readcheck ——
function TEXTS(t) {
  const out = [];
  if (t >= T.title[0] + .25 && t < T.title[1] - .2) out.push({ id: 'title', text: 'ชาไทยข้ามมิติ', x0: 560, y0: 50, x1: 1360, y1: 210 });
  for (const [a, b, id, desc] of TAGS) if (t >= a + .2 && t < b) out.push({ id: 'tag' + a, text: id + ' ' + desc, x0: 56, y0: 56, x1: 700, y1: 134 });
  if (t >= tPour + .45 && t < tPour + 2.6) out.push({ id: 'gram', text: '2 กรัม', x0: 1200, y0: 220, x1: 1500, y1: 380 });
  if (t >= T.end + .7) { out.push({ id: 'brand', text: 'TRIVA', x0: 900, y0: 280, x1: 1780, y1: 440 }); out.push({ id: 'desc', text: 'ผงชาไทยสำเร็จรูป 100 กรัม', x0: 1000, y0: 460, x1: 1680, y1: 640 }); }
  return out;
}

// —— sound events ——
function events() {
  const ev = [], add = (type, t, o = {}) => ev.push({ type, t: +t.toFixed(3), ...o });
  for (const [id, t0] of Object.entries(VO)) add('vo', t0, { id });
  for (const s of SUBS) add('sub', s.t0, { t1: +s.t1.toFixed(3), text: s.text });
  for (const c of CUES) add('cue', c.t0, c);
  let cur = null;
  for (const [a, b, , w] of SHOTS) { if (cur && cur.w === w) cur.b = b; else { if (cur) add('amb', cur.a, { w: cur.w, d: +(cur.b - cur.a).toFixed(3) }); cur = { a, b, w }; } }
  add('amb', cur.a, { w: cur.w, d: +(cur.b - cur.a).toFixed(3) });
  // act 1
  add('boil', 0, { d: 6.8 }); add('sputter', .2, { d: 5.4 });
  add('slam', T.title[0], { v: .7 });
  add('click', T.dialTurn[0]); add('click', T.dialTurn[0] + .12); add('click', T.dialTurn[0] + .24); add('zap', T.spark, { d: .7 });
  add('portalOpen', T.burst); add('suck', T.suck[0]); add('whooshBig', T.rush[0]);
  for (const [tc, h] of WIPES) add('swirl', tc - h * .7, { d: h * 1.6 });
  // act 2
  add('pop', T.mSpit); add('thud', T.mLand); add('portalClose', 7.65, { v: .6 });
  add('rustle', 8.0, { d: 1.2 }); add('boing', T.norPop); add('squeak', T.norPop + .35); add('glorp', 11.4);
  add('tap', T.tap); add('portalOpen', T.mOpen, { v: .8 }); add('suck', T.mSuck[0]);
  // act 3
  add('pop', T.fSpit); add('thud', T.fLand); add('whip', T.whip[0]);
  add('clank', T.lever[1]); add('creak', T.lever[0], { d: .35 }); add('gaugeTick', T.gauge[0], { d: T.boom - T.gauge[0] }); add('alarm', 18.2, { d: 1.0 });
  add('boom', T.boom); add('debris', T.boom + .3, { d: 1.0 });
  // act 4: silence; then the pouch crinkle is the first sound
  add('portalOpen', HOME + .02, { v: .5 }); add('pop', T.hSpitP); add('thud', T.hLandP); add('pop', T.hSpitN, { v: .6 }); add('thud', T.hLandN, { v: .5 }); add('portalClose', T.hClose + .1, { v: .5 });
  add('cutAll', HOME + .05);
  add('blip', T.nBlink, { v: .6 }); add('blip', T.pBlink, { v: .5 });
  add('crinkle', T.crinkle); add('squeak', 25.9, { v: .5 });
  add('tink', T.spoonIn + .3, { v: .6 }); add('powder', T.tip[0], { d: .7 }); add('bloom', T.bloom[0], { d: 1.4 });
  for (let i = 0; i < 4; i++) add('tink', T.stir[0] + i * .3, { v: .7 });
  add('slurp', T.sip[0] + .2, { d: .55 }); add('ahh', T.eyesShut + .1); add('sparkle', T.vanilla, { d: 2.0 });
  add('switch', T.flip); add('fwump', T.flip + .03); add('glorp', T.flip + .4, { v: .6 }); add('clink', T.toast[1] - .1);
  for (let i = 0; i < 5; i++) add('star', T.stars[0] + i * .13);
  add('pouchPop', T.end, { v: .8 });
  return ev.sort((a, b) => a.t - b.t);
}

window.render = render; window.DUR = DUR; window.EV = events(); window.SUBS = SUBS; window.TEXTS = TEXTS;
for (const f of ['700 54px Mitr', '400 60px Chonburi', '700 40px "Chakra Petch"', '400 60px Bungee']) await document.fonts.load(f, 'ชาไทยABC');
render(parseFloat(new URLSearchParams(location.search).get('t') ?? '1.5'));
window.READY = true;
