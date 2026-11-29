#!/usr/bin/env python3
"""Thai voice-over for the TRIVA Thai Tea ad -> Resource/vo/vo1..vo8.mp3

Tries Microsoft Edge neural voice (th-TH-PremwadeeNeural) for every line; if the
service refuses any line, the whole set is made with gTTS instead so the ad never
mixes two voices. Existing files are kept; pass --force to remake them.
Usage: python3 _scripts/make_vo.py [--force] [--engine edge|gtts]
"""
import asyncio, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VO_DIR = ROOT / "Resource" / "vo"

# "ทรีว่า" is how the TTS is told to say TRIVA.
LINES = [
    "มาแกะกล่องกัน! ของดีจากทรีว่า",
    "ว้าว! ผงชาไทยสำเร็จรูป ทรีว่า",
    "ใบชาคัดสรร จากแหล่งปลูกทางภาคเหนือของไทย",
    "หอมกลิ่นวนิลลาอ่อนๆ ละมุนแบบฉบับชาไทย",
    "ใช้แค่สองกรัม ก็เข้มข้น เหมือนออกจากเครื่องสกัดชา",
    "ชงง่าย ไม่ต้องต้มใบชา",
    "เข้มข้น หอม ละมุน สไตล์ชาไทยแท้ๆ",
    "ผงชาไทยสำเร็จรูป ทรีว่า ขนาดหนึ่งร้อยกรัม พร้อมชงแล้ววันนี้!",
]


def ok(p):
    return p.exists() and p.stat().st_size > 1000


async def edge_all(tmp, attempts=6):
    """Lines that came back are cached in Resource/vo/edge_cache (keyed by text), so a
    rerun after the service refuses a line only fetches the missing ones."""
    import edge_tts, hashlib, shutil
    cache = VO_DIR / "edge_cache"
    cache.mkdir(parents=True, exist_ok=True)
    for i, text in enumerate(LINES, 1):
        p = tmp / f"vo{i}.mp3"
        c = cache / (hashlib.sha1(text.encode()).hexdigest()[:12] + ".mp3")
        if ok(c):
            shutil.copy(c, p)
            print(f"edge-tts line {i} cached")
            continue
        for k in range(attempts):
            try:
                await edge_tts.Communicate(text, "th-TH-PremwadeeNeural", rate="+5%").save(str(p))
                if ok(p):
                    break
            except Exception:
                pass
            await asyncio.sleep(min(30, 2 + 3 * k))
        if not ok(p):
            print(f"edge-tts refused line {i}")
            return False
        shutil.copy(p, c)
        print(f"edge-tts line {i} ok")
    return True


def gtts_all(tmp):
    from gtts import gTTS
    for i, text in enumerate(LINES, 1):
        raw = tmp / f"raw{i}.mp3"
        gTTS(text, lang="th").save(str(raw))
        # gTTS speaks slowly; speed it up a little for an ad read
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "atempo=1.18",
                        "-c:a", "libmp3lame", "-q:a", "2", str(tmp / f"vo{i}.mp3")], check=True)
        print(f"gTTS line {i} ok")
    return True


def main():
    force = "--force" in sys.argv
    engine = sys.argv[sys.argv.index("--engine") + 1] if "--engine" in sys.argv else "auto"
    VO_DIR.mkdir(parents=True, exist_ok=True)
    if not force and all(ok(VO_DIR / f"vo{i}.mp3") for i in range(1, len(LINES) + 1)):
        print("voice-over already in", VO_DIR, "(use --force to remake)")
        return
    tmp = Path(tempfile.mkdtemp(prefix="vo_"))
    used = None
    # asked for edge explicitly: keep trying longer, and keep the old files if it still fails
    if engine in ("auto", "edge") and asyncio.run(edge_all(tmp, 15 if engine == "edge" else 6)):
        used = "edge-tts th-TH-PremwadeeNeural"
    elif engine in ("auto", "gtts") and gtts_all(tmp):
        used = "gTTS th (atempo 1.18)"
    if not used:
        sys.exit("no voice-over made")
    for i in range(1, len(LINES) + 1):
        os.replace(tmp / f"vo{i}.mp3", VO_DIR / f"vo{i}.mp3")
    (VO_DIR / "voice.txt").write_text(used + "\n" + "\n".join(LINES) + "\n", encoding="utf-8")
    print("voice-over:", used, "->", VO_DIR)


if __name__ == "__main__":
    main()
