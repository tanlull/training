"""Voice post-processing: <src>/<id>.wav (24 kHz from tts_th.py) → voices/<id>.wav (48 kHz, gently compressed, presence EQ)
+ voices/dur.json + voices/lips.json (mouth openness o and brightness b per 1/24 s, for lip sync).
Usage: python voice.py [src_dir=out/raw]"""
import json, os, sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly, lfilter
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
SRC = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'out/raw')
L = json.load(open(os.path.join(HERE, 'lines.json')))
os.makedirs(os.path.join(HERE, 'voices'), exist_ok=True)

def peq(x, f, gain_db, q=1.0):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x)

def comp(x, thr=.25, ratio=3.0):
    env = np.zeros_like(x); e = 0; at, rl = np.exp(-1 / (.003 * SR)), np.exp(-1 / (.08 * SR))
    ax = np.abs(x)
    for i in range(len(x)):
        c = at if ax[i] > e else rl; e = c * e + (1 - c) * ax[i]; env[i] = e
    gain = np.where(env > thr, (thr + (env - thr) / ratio) / (env + 1e-9), 1.0)
    return x * gain

dur, lips = {}, {}
for l in L:
    y, sr = sf.read(os.path.join(SRC, l['id'] + '.wav'))
    if y.ndim > 1: y = y.mean(1)
    y = resample_poly(y, SR, sr)
    y = y / (np.abs(y).max() + 1e-9) * .9
    y = peq(y, 220, 1.5, .8); y = peq(y, 3500, 2.0, .9)
    y = comp(y)
    y = y / (np.abs(y).max() + 1e-9) * .9
    f = int(.01 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    sf.write(os.path.join(HERE, 'voices', l['id'] + '.wav'), y.astype(np.float32), SR)
    dur[l['id']] = round(len(y) / SR, 3)
    hop, win = SR // 24, int(.05 * SR)
    o, b, frames = [], [], []
    for i in range(0, len(y), hop):
        seg = y[max(0, i - win // 2): i + win // 2]
        if len(seg) < 64: seg = np.pad(seg, (0, 64 - len(seg)))
        frames.append(seg)
    rms = np.array([np.sqrt((s ** 2).mean()) for s in frames]); p = np.percentile(rms, 95) + 1e-9
    for s, r in zip(frames, rms):
        S = np.abs(np.fft.rfft(s * np.hanning(len(s)))); fr = np.fft.rfftfreq(len(s), 1 / SR)
        cen = (S * fr).sum() / (S.sum() + 1e-9)
        o.append(round(float(np.clip((r / p - .1) / .8, 0, 1)), 2)); b.append(round(float(np.clip((cen - 1200) / 2600, 0, 1)), 2))
    lips[l['id']] = {'o': o, 'b': b}
    print(l['id'], dur[l['id']])
json.dump(dur, open(os.path.join(HERE, 'voices/dur.json'), 'w'), indent=0)
json.dump(lips, open(os.path.join(HERE, 'voices/lips.json'), 'w'))
