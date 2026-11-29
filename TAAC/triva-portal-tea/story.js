// story.js — the timeline (single source of truth). Act 1–3 are fixed; act 4 (the normal world) is laid out from the voice
// durations so every line gets its room, then snapped to the 120 bpm beat grid (0.5 s).
export const ANIM_FPS = 12;
export const q = t => Math.floor(t * ANIM_FPS + 1e-6) / ANIM_FPS;
export const BEAT = .5;
const up = x => Math.ceil(x / BEAT - 1e-6) * BEAT;

export function build(D) {
  const d = id => D[id] ?? 2.5;
  const HOME = 21.1;   // the swirl home; the dead air runs from here to 24.6
  const VO = { v1: .5, v2: 7.4, v3: 12.5, v4: 15.0, v5: 19.25, v6: 24.8 };
  const tPour = up(Math.max(28.0, VO.v6 + d('v6') + .15));
  VO.v7 = tPour + .3;
  VO.v8 = VO.v7 + d('v7') + .3;
  const tSip = up(VO.v8 + d('v8') + .2);
  VO.v9 = tSip + .9;
  const tWide = up(VO.v9 + d('v9') + .3);
  VO.v10 = tWide + 1.4;
  const tEnd = up(VO.v10 + d('v10') + .5);
  const DUR = tEnd + 4.6;

  const SHOTS = [
    [0, 3.6, 'kOpen', 'night'], [3.6, 5.6, 'dial', 'night'], [5.6, 6.8, 'kPortal', 'night'],
    [6.8, 10.6, 'mWide', 'mountain'], [10.6, 12.4, 'mTwo', 'mountain'], [12.4, 14.4, 'mReact', 'mountain'],
    [14.4, 18.6, 'fWide', 'factory'], [18.6, HOME, 'fGauge', 'factory'],
    [HOME, 24.6, 'hDead', 'day'], [24.6, tPour, 'hReveal', 'day'], [tPour, tSip, 'hPour', 'day'],
    [tSip, tWide, 'hSip', 'day'], [tWide, tEnd, 'hWide', 'day'], [tEnd, DUR, 'end', 'end'],
  ];
  const WIPES = [[6.8, .28], [14.4, .26], [HOME, .3]];
  const TAGS = [
    [.3, 3.55, 'มิติ 01', 'ห้องครัว ตีสอง', '#3f4d70', '#fff'],
    [7.1, 10.55, 'มิติ 07', 'ไร่ชาภาคเหนือ', '#2f7a4b', '#fff6c8'],
    [15.3, 18.55, 'มิติ 13', 'โลกเครื่องสกัด', '#1e1a1d', '#ffd36a'],
    [HOME + .4, 24.55, 'มิติ 01', 'ครัวเดิม', '#b39570', '#fff'],
  ];
  const T = {
    title: [1.0, 5.3], dialTurn: [4.0, 4.3], spark: 4.9, burst: 5.62, suck: [6.12, 6.45], rush: [6.45, 6.8],
    mSpit: 7.0, mLand: 7.45, norPop: 10.75, tap: 13.55, mOpen: 13.7, mSuck: [13.95, 14.2], mRush: [14.15, 14.4],
    fSpit: 14.5, fLand: 14.9, whip: [15.3, 15.55], lever: [16.55, 16.9], gauge: [16.9, 18.9], boom: 19.2, smoke: [19.55, HOME - .1],
    hSpitP: HOME + .05, hLandP: HOME + .4, hSpitN: HOME + .2, hLandN: HOME + .6, hClose: HOME + .9, nBlink: 22.35, nLook: 22.6, pBlink: 23.05, grab: [23.3, 23.7], lift: [23.7, 24.25],
    crinkle: 24.62,
    spoonIn: tPour + .15, tip: [tPour + .6, tPour + 1.0], bloom: [tPour + .9, tPour + 2.5], stir: [tPour + 2.6, Math.min(tSip - .1, tPour + 3.8)],
    sip: [tSip + .2, tSip + .8], eyesShut: tSip + .75, vanilla: tSip + 1.0,
    flip: tWide + 1.0, toast: [tWide + 1.3, tWide + 1.8],
    end: tEnd, stars: [tEnd + .6, tEnd + 1.25],
  };
  // music cues: first beat = cut
  const CUES = [
    { name: 'theme', t0: 0, t1: 5.6 },
    { name: 'riser', t0: 5.0, t1: 6.8 },
    { name: 'pluck', t0: 6.8, t1: 14.4 },
    { name: 'panic', t0: 14.4, t1: 19.2 },
    { name: 'bossa', t0: 24.6, t1: tWide },
    { name: 'finale', t0: tWide, t1: DUR, stars: T.stars, end: tEnd },
  ];
  return { HOME, VO, SHOTS, WIPES, TAGS, T, CUES, DUR, tPour, tSip, tWide, tEnd };
}
