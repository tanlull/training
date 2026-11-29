"""Speech-to-text check of each voices/<id>.wav (faster-whisper, Thai), padded with 0.6 s of silence; prints similarity to the script."""
import json, os, re, difflib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
H = os.path.dirname(os.path.abspath(__file__)); m = WhisperModel(os.environ.get('WHISPER_MODEL', 'small'), device='cpu', compute_type='int8')
norm = lambda s: re.sub(r'[\s.,…!?ๆ]', '', s.replace('2', 'สอง').replace('TRIVA', 'ทรีว่า'))
bad = 0
for L in json.load(open(os.path.join(H, 'lines.json'))):
    y, sr = sf.read(os.path.join(H, 'voices', L['id'] + '.wav')); y = resample_poly(y, 16000, sr); pad = np.zeros(9600)
    segs, _ = m.transcribe(np.concatenate([pad, y, pad]).astype(np.float32), language='th', beam_size=5)
    got = ''.join(s.text for s in segs); r = difflib.SequenceMatcher(None, norm(L['text']), norm(got)).ratio(); bad += r < .8
    print('OK  ' if r >= .8 else 'LOW ', L['id'], round(r, 2), '|', L['text'], '→', got, flush=True)
print('low:', bad)
