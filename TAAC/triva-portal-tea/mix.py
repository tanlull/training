"""Mix: synthesized foley (from events.json) + voice (voices/) + score (out/score.wav, ducked under the voice) + ambience per world → out/mix.wav
Usage: LIB=<library> python mix.py   (after events.mjs, voice.py, score.py)"""
import sys, os, json, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')), 'core/audio'))
from sfx import SR, t_, env_exp, bp, lp, hp, norm, click, whoosh, pop, thump, creak, compress, limit, add
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import fftconvolve
E = json.load(open(os.path.join(HERE, 'events.json'))); DUR = E['dur']; N = int(DUR * SR)
rng = np.random.default_rng(5)
def nz(d): return rng.standard_normal(int(round(d * SR)))
def brown_(d): w = np.cumsum(nz(d)); w -= np.linspace(w[0], w[-1], len(w)); return norm(hp(w, 20))
def sweep(f0, f1, d, curve=1.0): tt = t_(d); f = f0 * (f1 / f0) ** ((tt / d) ** curve); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def fade(x, a=.005, r=.02):
    n = len(x); x = x.copy(); A, R = min(n, int(a * SR)), min(n, int(r * SR)); x[:A] *= np.linspace(0, 1, A); x[n - R:] *= np.linspace(1, 0, R); return x
def bpsweep(x, f0, f1, q=.35):
    out = np.zeros_like(x); n = len(x)
    for i in range(0, n, 480):
        f = f0 * (f1 / f0) ** (i / n); s = bp(x[max(0, i - 2400):i + 480], f * (1 - q), min(f * (1 + q), 20000)); out[i:i + 480] = s[-len(out[i:i + 480]):]
    return out
sfxb, vob, amb = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))

# —— foley ——
def boil(d):
    out = lp(brown_(d), 600) * .3
    for k in range(int(d * 14)):
        b = sweep(180 + rng.random() * 200, 500 + rng.random() * 600, .05) * np.sin(np.pi * t_(.05) / .05); s = int(rng.random() * (d - .1) * SR); out[s:s + len(b)] += b * .5
    return fade(norm(lp(out, 2500)), .1, .3)
def sputter(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 6)):
        z = bp(nz(.06), 1500, 7000) * env_exp(.06, .01) * (rng.random() > .3); s = int(rng.random() * (d - .1) * SR); out[s:s + len(z)] += z
    tt = t_(d); out += np.sin(2 * np.pi * 110 * tt) * .05 * (np.sin(2 * np.pi * 6 * tt) > 0)
    return norm(out)
def zap(d=.7):
    tt = t_(d); x = np.sign(np.sin(2 * np.pi * (300 + 600 * rng.random(len(tt)) ** 8) * tt)) * .3 + bp(nz(d), 2000, 8000)
    return norm(x * (rng.random(len(tt)) > .4) * env_exp(d, .3))
def portal_open():
    d = 1.4; tt = t_(d)
    boom = np.sin(2 * np.pi * np.cumsum(42 + 60 * np.exp(-tt / .12)) / SR) * env_exp(d, .45)
    down = bpsweep(nz(d), 6000, 300, .4) * env_exp(d, .5)
    swirl = np.sin(2 * np.pi * np.cumsum(260 + 500 * (tt / d) + 120 * np.sin(2 * np.pi * 7 * tt)) / SR) * np.sin(np.pi * np.minimum(tt / d, 1)) * .35
    return norm(boom + down * .7 + swirl)
def portal_close(): d = .45; x = bpsweep(nz(d), 300, 3000, .4)[::-1] * np.linspace(0, 1, int(d * SR)) ** 2; return norm(np.concatenate([x, thump(1, 58) * .8]))
def swirl(d): x = bpsweep(nz(d), 400, 4000, .3) * np.sin(np.pi * t_(d) / d) ** 2; return norm(x + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 900, len(x))) / SR) * np.sin(np.pi * t_(d) / d) * .3)
def suck(): d = .35; x = bpsweep(nz(d), 3000, 250, .4) * np.linspace(.3, 1, int(d * SR)); return norm(np.concatenate([x, pop(.8)[:int(.12 * SR)] * .6]))
def boing(): d = .7; tt = t_(d); f = 180 * (1 + .35 * np.sin(2 * np.pi * 16 * tt) * np.exp(-tt / .25)) * (1 + .6 * np.exp(-tt / .04)); return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, .22))
def thud(): return norm(thump(1, 70) + np.pad(lp(nz(.15), 1200) * env_exp(.15, .03), (0, int(.2 * SR))))
def squeak(p=1.): d = .12; tt = t_(d); return norm(np.sin(2 * np.pi * (1800 * p + 600 * np.sin(2 * np.pi * 25 * tt)) * tt) * np.sin(np.pi * tt / d))
def glorp():
    d = .5; tt = t_(d); f = 260 + 500 * np.sin(np.pi * tt / d)
    return norm(lp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .6 * np.sin(2 * np.pi * 28 * tt)) * np.sin(np.pi * tt / d), 1800))
def rustle(d): return norm(bp(nz(d), 1500, 7000) * np.abs(np.sin(2 * np.pi * 7 * t_(d))) ** 2 * np.sin(np.pi * t_(d) / d))
def tap(): d = .08; tt = t_(d); return norm(sum(np.sin(2 * np.pi * f * tt) * env_exp(d, .02) for f in (1900, 3100, 4700)) + hp(nz(d), 3000) * env_exp(d, .003))
def whip(): return whoosh(.25)
def clank(): d = .5; tt = t_(d); return norm(sum(a * np.sin(2 * np.pi * f * tt) * env_exp(d, tau) for f, a, tau in [(420, 1, .2), (1130, .6, .1), (2270, .4, .06)]) + lp(nz(d), 2000) * env_exp(d, .02))
def gauge_tick(d):
    out = np.zeros(int(d * SR)); k, step = 0., .25
    while k < d - .05: c = click(1.4, .6); s = int(k * SR); out[s:s + len(c)] += c[:len(out) - s]; k += step; step = max(.05, step * .9)
    return out
def alarm(d): tt = t_(d); return norm(np.sign(np.sin(2 * np.pi * (880 + 220 * (np.sin(2 * np.pi * 4 * tt) > 0)) * tt)) * .4) * .7
def boom():
    d = 2.2; tt = t_(d)
    sub = np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-tt / .1)) / SR) * env_exp(d, .5)
    crack = hp(nz(d), 1500) * env_exp(d, .08); body = lp(brown_(d), 900) * env_exp(d, .6)
    return norm(sub + crack * .7 + body)
def debris(d):
    out = np.zeros(int(d * SR))
    for k in range(14): c = click(.6 + rng.random(), .5 + rng.random() * .5); s = int((k / 14) ** 1.3 * (d - .1) * SR); out[s:s + len(c)] += c[:len(out) - s]
    return out
def blip(): d = .08; return norm(np.sin(2 * np.pi * 1500 * t_(d)) * env_exp(d, .02))
def crinkle():
    d = .55; out = np.zeros(int(d * SR))
    for k in range(40): z = hp(nz(.012), 2500) * env_exp(.012, .002) * rng.random(); s = int(rng.random() * (d - .02) * SR); out[s:s + len(z)] += z
    return norm(out)
def tink(): d = .4; tt = t_(d); return norm(sum(a * np.sin(2 * np.pi * f * tt) * env_exp(d, tau) for f, a, tau in [(2840, 1, .12), (5200, .5, .06), (7400, .3, .03)]))
def powder(d): return norm(bp(nz(d), 3000, 9000) * np.sin(np.pi * t_(d) / d) ** .5) * .6
def bloom(d):
    out = lp(nz(d), 900) * .2
    for k in range(int(d * 10)): b = sweep(250 + rng.random() * 200, 600 + rng.random() * 500, .06) * np.sin(np.pi * t_(.06) / .06); s = int(rng.random() * (d - .1) * SR); out[s:s + len(b)] += b * .4
    return fade(norm(out), .2, .4)
def slurp(d): tt = t_(d); return norm(bp(nz(d), 500, 2500) * (1 + np.sin(2 * np.pi * 18 * tt)) * np.sin(np.pi * tt / d) + sweep(300, 900, d) * .2 * np.sin(np.pi * tt / d))
def ahh(): d = .6; tt = t_(d); return norm(lp(sweep(320, 220, d) + .4 * sweep(640, 440, d), 1500) * np.sin(np.pi * tt / d) ** 2) * .5
def sparkle(d):
    out = np.zeros(int(d * SR))
    for k in range(10): s = int(rng.random() * (d - .3) * SR); b = np.sin(2 * np.pi * (2500 + rng.random() * 2500) * t_(.3)) * env_exp(.3, .08); out[s:s + len(b)] += b
    return norm(out) * .6
def switch(): return norm(click(.7) + np.pad(click(1.2, .6), (int(.03 * SR), 0))[:len(click(.7))])
def fwump(): d = .6; tt = t_(d); return norm(sweep(400, 60, d, .5) * env_exp(d, .15) + lp(nz(d), 400) * env_exp(d, .1))
def clink(): d = .7; tt = t_(d); return norm(sum(a * np.sin(2 * np.pi * f * tt) * env_exp(d, tau) for f, a, tau in [(2100, 1, .3), (3350, .6, .2), (5600, .3, .1)]))
def star(): return norm(np.concatenate([sweep(900, 2400, .08) * np.sin(np.pi * t_(.08) / .08), np.zeros(int(.22 * SR))]))
def pouch_pop(): return norm(pop(1) + np.pad(crinkle()[:int(.2 * SR)] * .5, (0, max(0, len(pop(1)) - int(.2 * SR))))[:len(pop(1))])
def slam(): return norm(thump(1, 80) + hp(nz(.35), 2000) * env_exp(.35, .02))

ONE = {'portalOpen': portal_open, 'portalClose': portal_close, 'suck': suck, 'whooshBig': lambda: whoosh(.4), 'pop': lambda: pop(1), 'thud': thud,
       'boing': boing, 'squeak': squeak, 'glorp': glorp, 'tap': tap, 'whip': whip, 'clank': clank, 'boom': boom, 'blip': blip, 'crinkle': crinkle,
       'tink': tink, 'ahh': ahh, 'switch': switch, 'fwump': fwump, 'clink': clink, 'star': star, 'pouchPop': pouch_pop, 'slam': slam,
       'click': lambda: click(1.1), 'zap': zap}
DURF = {'boil': boil, 'sputter': sputter, 'swirl': swirl, 'rustle': rustle, 'creak': lambda d: norm(np.concatenate([creak(1), creak(.7)])), 'gaugeTick': gauge_tick,
        'alarm': alarm, 'debris': debris, 'powder': powder, 'bloom': bloom, 'slurp': slurp, 'sparkle': sparkle}
GAIN = {'boil': .35, 'sputter': .25, 'portalOpen': .8, 'portalClose': .55, 'swirl': .6, 'suck': .55, 'whooshBig': .5, 'pop': .5, 'thud': .7, 'boing': .5,
        'squeak': .35, 'glorp': .5, 'rustle': .3, 'tap': .5, 'whip': .5, 'clank': .7, 'creak': .4, 'gaugeTick': .35, 'alarm': .22, 'boom': 1.0, 'debris': .45,
        'blip': .3, 'crinkle': .7, 'tink': .45, 'powder': .4, 'bloom': .35, 'slurp': .55, 'ahh': .3, 'sparkle': .25, 'switch': .6, 'fwump': .6, 'clink': .5,
        'star': .35, 'pouchPop': .6, 'slam': .45, 'click': .5, 'zap': .4}
cut = None
for e in E['ev']:
    ty = e['type']
    if ty == 'cutAll': cut = e['t']; continue
    if ty in ONE: x = ONE[ty]()
    elif ty in DURF: x = DURF[ty](e.get('d', .5))
    else: continue
    add(sfxb, x, e['t'], GAIN[ty] * e.get('v', 1), (hash(ty) % 7 - 3) / 12)

# —— ambience per world ——
def amb_night(d): tt = t_(d); return lp(brown_(d), 250) * .05 + (np.sin(2 * np.pi * 100 * tt) + .4 * np.sin(2 * np.pi * 200 * tt)) * .006
def amb_mountain(d):
    x = lp(brown_(d), 800) * .06 * (1 + .4 * np.sin(2 * np.pi * .3 * t_(d)))
    for k in range(int(d * 1.2)):   # little bird-like chirps (synth)
        s = int(rng.random() * (d - .3) * SR); ch = sweep(2800, 4200, .08) * np.sin(np.pi * t_(.08) / .08); x[s:s + len(ch)] += ch * .02; x[s + 3000:s + 3000 + len(ch)] += ch[::-1] * .015
    return x
def amb_factory(d): tt = t_(d); return lp(brown_(d), 400) * .06 + np.sin(2 * np.pi * 58 * tt) * .02 + bp(nz(d), 2000, 6000) * .008 * (np.sin(2 * np.pi * .7 * tt) > .6)
def amb_day(d):   # room tone: fridge hum + a clock tick every second
    tt = t_(d); x = np.sin(2 * np.pi * 60 * tt) * .008 + np.sin(2 * np.pi * 180 * tt) * .003 + lp(brown_(d), 300) * .02
    for k in range(int(d)):
        s = int(k * SR); tk = hp(nz(.02), 2500) * env_exp(.02, .003) * .05; x[s:s + len(tk)] += tk[:len(x) - s]
    return x
AMB = {'night': amb_night, 'mountain': amb_mountain, 'factory': amb_factory, 'day': amb_day}
for e in E['ev']:
    if e['type'] != 'amb' or e['w'] not in AMB: continue
    # J-cut: the next world's ambience leads by 0.3 s
    t0 = max(0, e['t'] - .3); add(amb, fade(AMB[e['w']](e['d'] + .3), .25, .2), t0, 1.0)

# —— voice ——
for e in E['ev']:
    if e['type'] != 'vo': continue
    y, sr = sf.read(os.path.join(HERE, 'voices', e['id'] + '.wav'))
    y = compress(y / np.abs(y).max(), .28, 3.0)
    y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * .12
    add(vob, y, e['t'], 1.0, .05)
er = np.zeros(int(.08 * SR)); er[0] = 1
for dly, gdb in [(.011, .2), (.019, .14), (.031, .1), (.047, .06)]: er[int(dly * SR)] += gdb
vob = np.stack([fftconvolve(vob[:, c], er)[:N] for c in range(2)], 1)

# —— score, ducked ~7 dB under the voice ——
mus, _ = sf.read(os.path.join(HERE, 'out/score.wav'))
mus = mus[:N] if len(mus) >= N else np.pad(mus, ((0, N - len(mus)), (0, 0)))
act = (np.abs(vob).max(1) > .01).astype(float)
duck = 1 - .55 * np.clip(uniform_filter1d(maximum_filter1d(act, int(.3 * SR)), int(.15 * SR)), 0, 1)
mus = mus * .42 * duck[:, None]
# dead air: from the crash-landing to the crinkle only room tone survives (the boom's tail is cut at the cut point)
if cut is not None:
    a = int(cut * SR); b = int(24.6 * SR)
    fl = int(.03 * SR); sfxb[a:a + fl] *= np.linspace(1, 0, fl)[:, None]
    # keep the landing foley (spit/thud) quiet but present; the boom tail and debris go
    tail = np.zeros((N, 2));
    for e in E['ev']:
        if e['type'] in ONE and cut <= e['t'] < 24.6: add(tail, ONE[e['type']](), e['t'], GAIN[e['type']] * e.get('v', 1))
    sfxb[a:b] = tail[a:b]
    mus[a:b] = 0
mix = mus + sfxb * .8 + vob + amb * .9
for c in range(2): mix[:, c] = limit(mix[:, c], .95)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out/mix.wav'), mix.astype(np.float32), SR)
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print('mix peak %.3f rms %.1f dB | voice %.1f music %.1f sfx %.1f amb %.1f' % (np.abs(mix).max(), rms_db(mix), rms_db(vob), rms_db(mus), rms_db(sfxb * .8), rms_db(amb)))
