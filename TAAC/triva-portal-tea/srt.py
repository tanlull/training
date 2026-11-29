"""Subtitles from events.json ('sub' events = the burned-in captions) → subtitles_th.srt"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
subs = [e for e in json.load(open(os.path.join(H, 'events.json')))['ev'] if e['type'] == 'sub']
def ts(s): ms = round(s * 1000); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
open(os.path.join(H, 'subtitles_th.srt'), 'w').write('\n'.join(f"{i + 1}\n{ts(e['t'])} --> {ts(e['t1'])}\n{e['text']}\n" for i, e in enumerate(subs)))
print('subtitles_th.srt', len(subs), 'cues')
