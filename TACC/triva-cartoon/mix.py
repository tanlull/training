#!/usr/bin/env python3
"""Build the film's Thai voice, original light jazz score and small foley cues."""
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
SR = 48000
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
DUR = float(TL["duration"])
N = int(DUR * SR)


def tone(buf, t0, dur, hz, gain, partials=(1, .26, .08), vib=0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, int((t0 + dur) * SR))
    if i1 <= i0:
        return
    t = np.arange(i1 - i0, dtype=np.float32) / SR
    attack = np.minimum(1, t / .018)
    decay = np.exp(-t * (2.2 if dur > .45 else 4.6))
    release = np.minimum(1, (dur - t) / .06)
    env = attack * decay * np.clip(release, 0, 1)
    phase = 2 * np.pi * hz * (t + (vib * np.sin(2*np.pi*5*t) / max(hz,1)))
    sig = sum(a * np.sin(phase * k) for k, a in enumerate(partials, 1))
    buf[i0:i1] += (sig * env * gain).astype(np.float32)


def noise_hit(buf, t0, dur, gain, color="bright"):
    i0=max(0,int(t0*SR)); i1=min(N,int((t0+dur)*SR))
    if i1<=i0: return
    rng=np.random.default_rng(int(t0*10000)+19)
    x=rng.normal(0,1,i1-i0).astype(np.float32)
    if color=="soft":
        x=np.convolve(x,np.ones(32,dtype=np.float32)/32,mode="same")
    t=np.arange(i1-i0,dtype=np.float32)/SR
    env=np.exp(-t*(16 if dur<.2 else 8))*np.minimum(1,t/.004)
    buf[i0:i1]+=x*env*gain


def frequency(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


# Warm, restrained cool-jazz combo: vibraphone-like bells, walking pluck bass,
# and brush pulses. Chords turn with each scene and settle for the product hold.
music=np.zeros(N,dtype=np.float32)
chords=[(57,[69,72,76,79]),(54,[66,69,73,76]),(50,[62,66,69,73]),(55,[67,71,74,78]),(52,[64,67,71,74]),(57,[69,72,76,79])]
bar=60.0/float(TL["bpm"])*4
for bi,(root,notes) in enumerate(chords):
    start=bi*bar
    if start>=DUR: break
    # Soft vibraphone chord, then two-note answer on the following bar.
    for k,note in enumerate(notes): tone(music,start+.02*k,1.65,frequency(note),.028,(1,.48,.17,.05),.0015)
    for beat in range(4):
        bt=start+beat*bar/4
        n=notes[(beat+bi)%len(notes)]
        tone(music,bt+.05,.44,frequency(n+12),.022,(1,.32,.1),.001)
        tone(music,bt,.46,frequency(root+12+(beat%3)*2),.055,(1,.22,.04),0)
        if beat in (1,3): noise_hit(music,bt+.015,.16,.006,"soft")

# Music ducks under speech; the scripted silences mute score and room noise.
voice=np.zeros(N,dtype=np.float32)
cues=[]
for cue in TL["voice"]:
    p=HERE/"out"/"voice"/Path(cue["file"]).with_suffix(".wav").name
    data,sr=sf.read(p,dtype="float32",always_2d=True)
    mono=data.mean(axis=1)
    if sr!=SR:
        raise RuntimeError(f"voice sample rate {sr} does not match {SR}: {p}")
    # Keep the supplied performances; bring each clip to a consistent, clean level.
    rms=float(np.sqrt(np.mean(mono**2))+1e-8)
    mono=mono*min(2.4,.13/rms)
    at=int(float(cue["start"])*SR); end=min(N,at+len(mono))
    if end>at:
        fade=min(int(.012*SR),end-at)
        mono=mono[:end-at].copy()
        if fade>1:
            mono[:fade]*=np.linspace(0,1,fade,dtype=np.float32)
            mono[-fade:]*=np.linspace(1,0,fade,dtype=np.float32)
        voice[at:end]+=mono
    cues.append({"t0":float(cue["start"]),"t1":min(DUR,float(cue["start"]+cue["duration"]-.1)),"text":cue["text"]})

env_n=int(.18*SR)
voice_env=np.sqrt(np.convolve(voice*voice,np.ones(env_n,dtype=np.float32)/env_n,mode="same"))
duck=np.clip(1-voice_env/.075,0,1)
music_gain=.48*(.34+.66*duck)
for silence in TL["silences"]:
    a=max(0,int(silence["start"]*SR)); b=min(N,int(silence["end"]*SR))
    music_gain[a:b]=0
music*=music_gain

# Material-based foley, synthesized with short pitched and brushed sounds.
fx=np.zeros(N,dtype=np.float32)
for t,hz,gain in [(2.65,96,.12),(3.55,660,.055),(7.35,520,.045),(10.85,440,.04),(14.58,790,.05),(21.9,520,.045),(25.55,330,.055),(28.9,880,.05)]:
    tone(fx,t,.12,frequency(45),gain,(1,.18,.04))
    tone(fx,t+.01,.09,hz,gain*.23,(1,.3,.08))
for t,d,g in [(0.0,.22,.038),(3.45,.20,.04),(7.3,.11,.03),(10.9,.35,.025),(21.8,.22,.026),(25.5,.24,.035)]:
    noise_hit(fx,t,d,g,"soft")
# A gentle circular stir: three quiet, evenly spaced glass taps.
for t in (11.15,11.72,12.29,12.86): tone(fx,t,.075,frequency(84),.022,(1,.3,.07))

mix=voice+music+fx
peak=float(np.max(np.abs(mix)))
if peak>.92: mix*=.92/peak
sf.write(HERE/"out"/"mix.wav",mix,SR,subtype="PCM_16")
(HERE/"out"/"cues.json").write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Wrote {DUR:.1f}s mix; voice {float(np.sqrt(np.mean(voice**2))):.3f}, peak {float(np.max(np.abs(mix))):.3f}")
