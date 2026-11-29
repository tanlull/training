"""Thai voice with edge-tts (th-TH-PremwadeeNeural), one line at a time, with a per-request timeout and retries
(the service sometimes hangs or refuses a Thai line). Same outputs as $LIB/core/tts/tts_zh.py:
out_dir/<id>.wav (24 kHz mono, silence trimmed) + out_dir/dur.json; mp3s cached in out_dir/.cache/.
Usage: python tts_th.py lines.json out_dir"""
import sys, os, io, json, asyncio, hashlib, subprocess
import numpy as np, soundfile as sf
import edge_tts
SR = 24000; VOICE = 'th-TH-PremwadeeNeural'; RATE = '+4%'
lines = json.load(open(sys.argv[1])); out = sys.argv[2]
cache = os.path.join(out, '.cache'); os.makedirs(cache, exist_ok=True)

async def fetch(text, rate, path):
    for k in range(8):
        part = path + '.part'
        try:
            await asyncio.wait_for(edge_tts.Communicate(text, VOICE, rate=rate).save(part), 25)
            if os.path.getsize(part) > 1000: os.replace(part, path); return True
        except Exception as e:
            print('  retry', k + 1, type(e).__name__, flush=True)
        if os.path.exists(part): os.remove(part)
        await asyncio.sleep(min(20, 2 + 3 * k))
    return False

def trim(a, thr=.012):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    s = max(0, idx[0] - int(.03 * SR)); e = min(len(a), idx[-1] + int(.08 * SR)); return a[s:e]

ENGINE = sys.argv[3] if len(sys.argv) > 3 else 'edge'   # 'edge' (Premwadee), 'gemini' (Gemini TTS, needs GEMINI_API_KEY) or 'kanya' (macOS, offline)

# Gemini TTS: the style is given in words before the line; the audio comes back as 24 kHz 16-bit mono PCM
GEMINI_MODEL = os.environ.get('GEMINI_TTS_MODEL', 'gemini-2.5-flash-preview-tts')
GEMINI_VOICE = os.environ.get('GEMINI_VOICE', 'Zephyr')
GEMINI_STYLE = ('Say this Thai line in natural, fluent Thai as a cheerful young Thai woman telling a friend about a drink she loves; '
                'warm, a little playful, conversational pace, clear Thai tones. Speak only the line: ')
def gemini(say, path, style=None):
    import urllib.request, base64
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not key: sys.exit('set GEMINI_API_KEY (Google AI Studio) in your shell first')
    body = {'contents': [{'parts': [{'text': (style or GEMINI_STYLE) + say}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': GEMINI_VOICE}}}}}
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent'
    import time, re as _re
    for k in range(8):
        try:
            req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': key})
            r = json.load(urllib.request.urlopen(req, timeout=90))
            pcm = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            a = np.frombuffer(pcm, dtype='<i2').astype(np.float32) / 32768
            if len(a) > SR * .2: sf.write(path, a, SR); time.sleep(21); return   # free tier: ~3 requests a minute
        except Exception as e:
            msg = e.read().decode() if hasattr(e, 'read') else str(e)
            if getattr(e, 'code', 0) == 429:
                if 'PerDay' in msg: sys.exit('Gemini TTS daily free quota used up: try again tomorrow, or enable billing in AI Studio. Lines made so far are cached.')
                m = _re.search(r'"retryDelay":\s*"(\d+)', msg); wait = int(m.group(1)) + 2 if m else 35
                print(f'  rate limit, waiting {wait}s', flush=True); time.sleep(wait); continue
            print('  retry', k + 1, type(e).__name__, msg[:200], flush=True); time.sleep(5)
    sys.exit('Gemini TTS gave no audio')

def kanya(say, rate, path):
    # `say` speaks ~175 wpm by default; map the edge rate (+4%) onto it
    pct = int(rate.strip('%')) if rate else 0
    subprocess.run(['say', '-v', 'Kanya', '-r', str(int(175 * 1.18 * (1 + pct / 100))), '-o', path.replace('.mp3', '.aiff'), say], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path.replace('.mp3', '.aiff'), path], check=True)
    os.remove(path.replace('.mp3', '.aiff'))

async def main():
    dur = {}
    for L in lines:
        say = L.get('say', L['text']); rate = L.get('rate', RATE)
        if ENGINE == 'gemini': say = L.get('gsay', say)
        tag = f'{GEMINI_MODEL}|{GEMINI_VOICE}|{L.get("gstyle", GEMINI_STYLE)}' if ENGINE == 'gemini' else f'{VOICE}|{L.get("krate", rate) if ENGINE == "kanya" else rate}'
        key = hashlib.sha1(f'{ENGINE}|{tag}|{say}'.encode()).hexdigest()[:16]
        mp3 = os.path.join(cache, key + ('.wav' if ENGINE == 'gemini' else '.mp3'))
        if not os.path.exists(mp3):
            print('fetch', L['id'], flush=True)
            if ENGINE == 'gemini': gemini(say, mp3, L.get('gstyle'))
            elif ENGINE == 'kanya': kanya(say, L.get('krate', rate), mp3)
            elif not await fetch(say, rate, mp3): sys.exit(f'edge-tts refused line {L["id"]}')
        r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ar', str(SR), '-ac', '1', '-f', 'wav', '-'], capture_output=True, check=True)
        a, _ = sf.read(io.BytesIO(r.stdout), dtype='float32'); a = trim(a)
        sf.write(os.path.join(out, L['id'] + '.wav'), a, SR); dur[L['id']] = round(len(a) / SR, 3)
        print(L['id'], dur[L['id']], flush=True)
    json.dump(dur, open(os.path.join(out, 'dur.json'), 'w'), indent=0)

asyncio.run(main())
