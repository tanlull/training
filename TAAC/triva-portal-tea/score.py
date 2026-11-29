"""Original score, synthesized with numpy (no samples): theremin lead + analog bass + square arp + drum machine,
a plucked pentatonic cue for the tea mountain, tremolo-strings/tuba panic for the extraction world, silence,
an elevator-bossa cue (Karplus–Strong nylon guitar, rim click, soft keys) for the normal world, and the theme in major.
Reads events.json (cues), writes out/score.wav (48 kHz stereo).  Usage: python score.py"""
import json, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
EV = json.load(open(os.path.join(HERE, 'events.json')))
DUR = EV['dur']; CUE = {e['name']: e for e in EV['ev'] if e['type'] == 'cue'}
N = int((DUR + 3) * SR); L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(11)
BEAT = .5
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def tt(d): return np.arange(int(d * SR)) / SR
def put(x, t, g=1., pan=0.):
    i = int(t * SR)
    if i >= N or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def env(n, a=.005, r=.05):
    e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

# —— instruments ——
def kick(v=1):
    t = tt(.32); f = 45 + 80 * np.exp(-t / .03); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t / .12) + .3 * hp(rng.standard_normal(len(t)), 3000) * np.exp(-t / .004)) * v
def snare(v=1):
    t = tt(.2); return (bp(rng.standard_normal(len(t)), 1200, 6000) * np.exp(-t / .07) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .04) * .5) * v
def hat(v=1):
    t = tt(.05); return hp(rng.standard_normal(len(t)), 7000, 4) * np.exp(-t / .012) * .5 * v
def rim(v=1):
    t = tt(.06); return (bp(rng.standard_normal(len(t)), 1500, 4500) * np.exp(-t / .006) + np.sin(2 * np.pi * 820 * t) * np.exp(-t / .015) * .6) * v
def handdrum(v=1, f0=150):
    t = tt(.35); f = f0 * (1 + .35 * np.exp(-t / .02)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t / .16) + .25 * bp(rng.standard_normal(len(t)), 800, 3000) * np.exp(-t / .01)) * v
def bass(m, d, v=1):
    t = tt(d); f = mtof(m); x = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .18 * np.sin(6 * np.pi * f * t)
    x = np.tanh(x * 1.6) / np.tanh(1.6); return lp(x, 900) * env(len(t), .006, .04) * np.exp(-t / (d * 1.5)) * v
def square(m, d, v=1):
    t = tt(d); f = mtof(m); x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 12, 2) if f * k < 9000)
    return lp(x, 3500) * env(len(t), .003, .03) * np.exp(-t / .12) * v
def pluck(m, d, v=1, bright=.5, decay=.996):
    """Karplus–Strong, vectorized one period at a time"""
    f = mtof(m); P = max(2, int(SR / f)); n = int(d * SR); y = np.zeros(n + P)
    y[:P] = lp(rng.standard_normal(P), 1500 + 7000 * bright) if P > 12 else rng.standard_normal(P)
    for k in range(1, (n + P) // P):
        a = y[(k - 1) * P:k * P]; b = np.concatenate([[y[k * P - P - 1] if k > 1 else 0], a[:-1]])
        y[k * P:(k + 1) * P] = (decay * .5 * (a + b))[:len(y[k * P:(k + 1) * P])]
    y = y[P:P + n]; return y / (np.abs(y).max() + 1e-9) * env(n, .001, .03) * v
def keys(m, d, v=1):
    t = tt(d); f = mtof(m); x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t / .3)) * (1 + .15 * np.sin(2 * np.pi * 4.5 * t))
    return x * env(len(t), .01, .2) * np.exp(-t / 1.2) * v
def bell(m, v=1):
    t = tt(1.4); f = mtof(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / tau) for r, a, tau in [(1, 1, .6), (2.76, .4, .25), (5.4, .2, .1)]) * v
def strings(ms, d, v=1, trem=8):
    t = tt(d); x = np.zeros(len(t))
    for m in ms:
        for det in (-.08, 0, .08):
            f = mtof(m + det); x += sum(np.sin(2 * np.pi * f * k * t + k) / k for k in range(1, 10) if f * k < 7000)
    x = lp(x, 2600) * (.55 + .45 * np.sign(np.sin(2 * np.pi * trem * t))) ; return x * env(len(t), .02, .05) / len(ms) * v * .3
def tuba(m, d, v=1):
    t = tt(d); f = mtof(m); x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 for k in range(1, 9))
    return lp(x, 700) * env(len(t), .03, .06) * v * .5
def theremin(notes, t0, t1, v=1, glide=.07):
    """notes: [(t, dur, midi)]. Legato portamento, vibrato fading in after each onset."""
    n = int((t1 - t0) * SR); tm = np.arange(n) / SR + t0
    target = np.full(n, np.nan); gate = np.zeros(n); vib = np.zeros(n)
    for (s, d, m) in notes:
        a, b = int((s - t0) * SR), int((s + d - t0) * SR); target[a:b] = m; gate[a:b] = 1
        k = np.arange(b - a) / SR; vib[a:b] = np.clip((k - .15) / .3, 0, 1)
    # hold the last pitch in the gaps, glide by one-pole smoothing
    last = notes[0][2]; tg = np.empty(n)
    for i in range(n):
        if not np.isnan(target[i]): last = target[i]
        tg[i] = last
    a = np.exp(-1 / (glide * SR)); from scipy.signal import lfilter
    pm = lfilter([1 - a], [1, -a], tg, zi=[tg[0] * a])[0]
    pm = pm + vib * .28 * np.sin(2 * np.pi * 5.6 * tm)
    f = mtof(pm); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + .22 * np.sin(2 * ph) + .1 * np.sin(3 * ph)
    ga = lfilter([1 - np.exp(-1 / (.03 * SR))], [1, -np.exp(-1 / (.03 * SR))], gate)
    return x * ga * v

def spring(x, wet=.25):
    t = tt(1.2); ir = bp(rng.standard_normal(len(t)), 600, 4500) * np.exp(-t / .35); ir += np.sin(2 * np.pi * 1800 * t) * np.exp(-t / .05) * .2
    ir /= np.abs(ir).sum() ** .5 * 6; y = fftconvolve(x, ir)[:len(x)]; return x + y * wet
def room(x, wet=.18, tau=.5):
    t = tt(1.6); ir = rng.standard_normal(len(t)) * np.exp(-t / tau); ir = lp(ir, 5000); ir /= np.sqrt((ir ** 2).sum()) * 4
    return x + fftconvolve(x, ir)[:len(x)] * wet

def beats(t0, t1): return np.arange(t0, t1 - 1e-6, BEAT)

# ——— A: theme (D minor) 0 → 5.6 ———
c = CUE['theme']; T0 = c['t0']
mel = [(69, 0, 1.5), (65, 1.5, .5), (67, 2, 1), (69, 3, 1), (74, 4, 1.5), (72, 5.5, .5), (69, 6, .5), (70, 6.5, 1.5), (69, 8, 1.5), (67, 9.5, .5), (65, 10, .6), (64, 10.6, .5)]
th = theremin([(T0 + b * BEAT, d * BEAT * .95, m) for m, b, d in mel], T0, c['t1'] + .4, .5)
put(spring(th), T0, .55, .1)
roots = [50, 50, 46, 46, 45, 45]
for i, b in enumerate(beats(T0, c['t1'])):
    r = roots[min(len(roots) - 1, int(b - T0))]
    put(bass(r, BEAT * .9, .8), b, .6, 0)
    put(bass(r + 12, BEAT * .4, .3), b + BEAT / 2, .4, 0)
    put(kick(.9) if i % 2 == 0 else snare(.7), b, .55, 0)
    put(hat(.7), b + BEAT / 2, .35, .3)
    for k, iv in enumerate([0, 3, 7, 10]): put(square(r + 24 + iv, .1, .5), b + k * BEAT / 4, .12, -.35)
# riser into the portal
c = CUE['riser']; t = tt(c['t1'] - c['t0']); f = 200 * 2 ** (t * 2.2); ph = 2 * np.pi * np.cumsum(f) / SR
rs = (np.sin(ph) * .4 + bp(rng.standard_normal(len(t)), 800, 5000) * .5) * (t / t[-1]) ** 2
put(rs, c['t0'], .35, 0)

# ——— B: tea mountain, plucked pentatonic (D major pentatonic) ———
c = CUE['pluck']; pent = [62, 64, 66, 69, 71, 74, 76, 78]
pat = [0, 2, 4, 3, 5, 4, 2, 3, 1, 3, 5, 6, 5, 3, 4, 2]
for i, b in enumerate(np.arange(c['t0'], c['t1'] - .1, BEAT / 2)):
    if i % 8 in (6,) : continue
    put(pluck(pent[pat[i % 16]], .9, .8, bright=.6), b, .32, -.25 + .5 * ((i % 4) / 3))
for i, b in enumerate(beats(c['t0'], c['t1'])):
    put(handdrum(.9, 150 if i % 2 == 0 else 210), b, .5, .15)
    if i % 4 == 0: put(bass(50 if (i // 4) % 2 == 0 else 45, BEAT * 1.8, .7), b, .45)
echo = theremin([(c['t0'] + 4.0 + b * BEAT, d * BEAT * .95, m + 12) for m, b, d in mel[:4]], c['t0'] + 4.0, c['t0'] + 6.5, .3)
put(spring(echo, .4), c['t0'] + 4.0, .3, .4)

# ——— C: panic, tremolo strings + tuba ostinato, accelerating, cut dead on the boom ———
c = CUE['panic']; t0, t1 = c['t0'], c['t1']
chords = [[62, 65, 69], [63, 66, 70], [64, 67, 71], [65, 68, 72]]
seg_ = (t1 - t0) / 4
for k, ch in enumerate(chords): put(strings(ch, seg_ + .05, .9, 8 + k * 2), t0 + k * seg_, .5, 0)
tb, step, i = t0, .5, 0
while tb < t1 - .05:
    m = [38, 45, 38, 44][i % 4]; put(tuba(m, min(step * .85, t1 - tb), .9), tb, .6, -.1)
    put(kick(.8), tb, .45)
    i += 1; step = max(.18, step * .93); tb += step
# hard cut at t1 (no tail): zero everything from t1 until the bossa cue
a, b = int(t1 * SR), int(CUE['bossa']['t0'] * SR); L[a:b] = 0; R[a:b] = 0

# ——— E: elevator bossa (the suspiciously normal world) ———
c = CUE['bossa']; t0, t1 = c['t0'], c['t1']
prog = [[62, 66, 69, 73], [64, 67, 71, 74], [66, 69, 73, 76], [64, 67, 71, 74]]   # Dmaj7 Em7 F#m7 Em7
broots = [38, 40, 42, 40]
gtr = np.zeros(int((t1 - t0 + 2) * SR)); bus = []
for bar in range(int(np.ceil((t1 - t0) / 2))):
    tb = t0 + bar * 2; ch = prog[bar % 4]
    for off in [0, .75, 1.5, 2.5, 3.25]:   # bossa comping, in beats
        if tb + off * BEAT >= t1: continue
        for j, m in enumerate(ch): put(pluck(m, .7, .55, bright=.35, decay=.993), tb + off * BEAT + j * .012, .16, -.2 + j * .12)
    for off, m in [(0, broots[bar % 4]), (1.5, broots[bar % 4] + 7), (2, broots[bar % 4]), (3.5, broots[bar % 4] + 7)]:
        if tb + off * BEAT < t1: put(bass(m + 12, BEAT * .9, .7), tb + off * BEAT, .38, 0)
    for off in [1.5, 3]:
        if tb + off * BEAT < t1: put(rim(.6), tb + off * BEAT, .25, .3)
    if bar % 2 == 1:
        for j, m in enumerate([78, 76, 73]):
            if tb + (j * .75) * BEAT < t1: put(keys(m, .8, .5), tb + j * .75 * BEAT, .22, .35)
    for b in beats(tb, min(tb + 2, t1)): put(hat(.35), b + BEAT / 2, .2, .3)

# ——— F: finale, the theme in D major + stinger on the stars + end hit ———
c = CUE['finale']; t0 = c['t0']
melM = [(69, 0, 1.5), (66, 1.5, .5), (67, 2, 1), (69, 3, 1), (74, 4, 1.5), (73, 5.5, .5), (69, 6, .5), (71, 6.5, 1.5), (74, 8, 3)]
thM = theremin([(t0 + b * BEAT, d * BEAT * .95, m) for m, b, d in melM], t0, t0 + 6.2, .5)
put(spring(thM), t0, .5, .1)
rootsM = [50, 50, 55, 55, 57, 57, 50, 50]
end = c['end']
for i, b in enumerate(beats(t0, end)):
    r = rootsM[(i // 2) % len(rootsM)]
    put(bass(r, BEAT * .9, .8), b, .55); put(bass(r + 12, BEAT * .4, .3), b + BEAT / 2, .35)
    put(kick(.9) if i % 2 == 0 else snare(.6), b, .5); put(hat(.6), b + BEAT / 2, .3, .3)
    for k, iv in enumerate([0, 4, 7, 11]): put(square(r + 24 + iv, .1, .5), b + k * BEAT / 4, .1, -.35)
# end hit (the card lands) + D major stab ringing out
put(kick(1), end, .7); put(snare(.8), end, .4)
for m in [50, 62, 66, 69, 74]: put(keys(m, 3.5, .8), end, .22, (m - 62) / 30)
put(spring(theremin([(end, 2.6, 74)], end, end + 3.2, .45), .5), end, .45, .1)
for i, s in enumerate(np.linspace(c['stars'][0], c['stars'][0] + .52, 5)): put(bell([74, 78, 81, 86, 90][i], .8), s, .25, -.4 + i * .2)

mix = np.stack([L, R], 1)[:int(DUR * SR)]
mix = np.stack([room(mix[:, 0]), room(mix[:, 1])], 1)
mix /= np.abs(mix).max() + 1e-9; mix *= .7
# the hard silence again after reverb (from the boom to the crinkle), so no tail leaks into the dead air
a, b = int(CUE['panic']['t1'] * SR), int(CUE['bossa']['t0'] * SR); mix[a:b] = 0
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out/score.wav'), mix.astype(np.float32), SR)
print('score', round(len(mix) / SR, 2), 's')
