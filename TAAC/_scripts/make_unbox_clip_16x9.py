#!/usr/bin/env python3
"""TRIVA Thai Tea unboxing ad, 16:9 (1920x1080, 30fps) with Thai voice-over.

Scene timing follows the voice-over, so make that first:
    python3 _scripts/make_vo.py
    python3 _scripts/make_unbox_clip_16x9.py            # -> Output/Unboxing/TRIVA_ThaiTea_Unbox_16x9.mp4
    python3 _scripts/make_unbox_clip_16x9.py preview 3 9   # stills at t=3s, 9s
Graphics (box, lid, cards, badge, Thai text) come from make_unbox_clip.py (9:16 version).
"""
import math, random, subprocess, sys, tempfile, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_unbox_clip as b  # noqa: E402
from make_unbox_clip import (prog, lerp, ease_out, ease_in_out, ease_out_back, ease_in_back,  # noqa: E402
                             paste, paste_center, pouch_at, pouch_src, star, BROWN, ORANGE, TEAL)

ROOT, OUT = b.ROOT, b.OUT
VO_DIR = ROOT / "Resource" / "vo"
TMP = Path(tempfile.mkdtemp(prefix="unbox169_"))
W, H, FPS, SR = 1920, 1080, 30, 48000
CX = W // 2


# ---------- voice-over + timeline ----------
def load_vo(i):
    p = VO_DIR / f"vo{i}.mp3"
    if not p.exists():
        sys.exit(f"missing {p} - run: python3 _scripts/make_vo.py")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    idx = np.nonzero(np.abs(a) > 0.01)[0]  # trim silence the TTS adds at both ends
    if len(idx):
        a = a[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.08 * SR)]
    return a / (np.max(np.abs(a)) + 1e-9)


VO = [load_vo(i) for i in range(1, 9)]
D = [len(v) / SR for v in VO]

T = {}
T["vo1"] = 0.5
T["open"] = max(2.6, T["vo1"] + D[0] + 0.15)      # lid flies off
T["wig"] = T["open"] - 1.1                         # box wiggles before opening
T["rise"] = T["open"] + 0.8                        # pouch rises out of the box
T["vo2"] = T["open"] + 0.75
T["title"] = T["rise"] + 1.0
T["move"] = max(T["rise"] + 1.8, T["vo2"] + D[1] + 0.15)  # pouch to the left, box drops away
T["vo3"] = T["move"] + 0.9
for i in (4, 5, 6):
    T[f"vo{i}"] = T[f"vo{i - 1}"] + D[i - 2] + 0.3
CARD_T = [T[f"vo{i}"] for i in (3, 4, 5, 6)]
T["hero"] = T["vo6"] + D[5] + 0.5
T["vo7"] = T["hero"] + 0.9
T["end"] = T["vo7"] + D[6] + 0.5
T["vo8"] = T["end"] + 0.6
DUR = T["vo8"] + D[7] + 1.6
N = int(DUR * FPS)

# ---------- assets (16:9) ----------
S = 0.8  # box scale vs 9:16 version
BOX_FRONT = b.BOX_FRONT.resize((int(b.BOX_W * S), int(b.BODY_H * S)), Image.LANCZOS)
LID = b.LID.resize((int(b.LID.width * S), int(b.LID.height * S)), Image.LANCZOS)
BOX_W, BODY_H = BOX_FRONT.size
BOX_BOTTOM = 1030


def make_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    x = np.linspace(0, 1, W)[None, :, None]
    top, bot = np.array((255, 244, 228)), np.array((246, 186, 132))
    k = np.clip(y * 0.85 + x * 0.25, 0, 1)
    g = top * (1 - k) + bot * k
    return Image.fromarray(g.astype(np.uint8)).convert("RGBA")


BG = make_bg()
END_BG = Image.new("RGBA", (W, H), (255, 255, 255, 255))
random.seed(11)
BUBBLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(40, 150),
            random.choice([TEAL, (255, 255, 255), ORANGE]), random.uniform(0.2, 0.6),
            random.uniform(0, 6.28)) for _ in range(18)]


def draw_bubbles(canvas, t, alpha_scale=1.0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x, y, r, c, sp, ph in BUBBLES:
        yy = (y - t * 40 * sp) % (H + 300) - 150
        xx = x + math.sin(t * sp + ph) * 30
        a = int(38 * alpha_scale) if c != (255, 255, 255) else int(90 * alpha_scale)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=c + (a,))
    canvas.alpha_composite(layer)


SPARKS = [(random.uniform(-300, 300), random.uniform(-330, 260), random.uniform(16, 38),
           random.uniform(0, 0.8), random.choice([(255, 255, 255), (255, 214, 120)])) for _ in range(14)]
CARDS = b.CARDS
TITLE, HOOK1, HOOK2 = b.TITLE, b.HOOK1, b.HOOK2
TAG1, TAG2, END1, END2 = b.TAG1, b.TAG2, b.END1, b.END2
BADGE = b.BADGE
LOGO_END = b.logo.resize((int(b.logo.width * 2.1), int(b.logo.height * 2.1)), Image.LANCZOS)

# pouch poses: (scale, centre x, top y)
P_BOX = (1.25, CX, BOX_BOTTOM - BODY_H + 110 - pouch_src.height * 1.25)
P_LEFT = (1.55, 470, 175)
P_HERO = (1.75, 680, (H - pouch_src.height * 1.75) / 2 - 10)
CARD_X, CARD_Y0, CARD_DY = 1310, 255, 160
TITLE_RIGHT = (CARD_X, 165)


def pose_lerp(a, c, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, c))


# ---------- frame ----------
def frame(t):
    cv = BG.copy()
    draw_bubbles(cv, t)

    box_dy = 0.0
    if t < 0.9:
        box_dy = lerp(800, 0, ease_out_back(prog(t, 0.0, 0.9), 1.2))
    if t > T["move"] - 0.1:
        box_dy = lerp(0, 800, ease_in_back(prog(t, T["move"] - 0.1, T["move"] + 0.8)))
    wig = 0.0
    if T["wig"] < t < T["open"]:
        wig = math.sin(t * 38) * 12 * prog(t, T["wig"], T["open"])
    box_bottom = BOX_BOTTOM + box_dy
    body_top = box_bottom - BODY_H
    bx = CX + wig

    # pouch pose
    sc, pcx, ptop = P_BOX
    ptop_in = body_top + 25
    if t < T["rise"]:
        p = (sc, bx, ptop_in)
    elif t < T["move"]:
        k = ease_out_back(prog(t, T["rise"], T["rise"] + 1.2), 1.3)
        p = (sc, bx, lerp(ptop_in, ptop, k))
    else:
        p = pose_lerp(P_BOX, P_LEFT, ease_in_out(prog(t, T["move"], T["move"] + 1.0)))
        if t > T["hero"]:
            p = pose_lerp(P_LEFT, P_HERO, ease_in_out(prog(t, T["hero"], T["hero"] + 0.8)))
    p_scale, p_cx, p_top = p
    if t > T["rise"] + 1.2:
        p_top += math.sin((t - T["rise"]) * math.pi) * 8 * min(1, t - T["rise"] - 1.2)
    ph, pw = pouch_src.height * p_scale, pouch_src.width * p_scale

    # rays + glow behind the pouch
    ray_op = prog(t, T["open"] + 0.1, T["open"] + 0.7) * (1 - prog(t, T["end"] - 0.3, T["end"] + 0.1))
    if ray_op > 0:
        rx, ry = (bx, body_top - 30) if t < T["rise"] else (p_cx, lerp(body_top - 30, p_top + ph / 2,
                                                                   ease_in_out(prog(t, T["rise"], T["rise"] + 1.2))))
        if t >= T["rise"] + 1.2:
            rx, ry = p_cx, p_top + ph / 2
        rays = b.RAYS.rotate(t * 12, resample=Image.BILINEAR)
        paste_center(cv, rays, rx, ry, ray_op * 0.85)
        paste_center(cv, b.GLOW, rx, ry, ray_op)

    # floor shadow once the box is gone
    if t > T["move"] + 0.3:
        so = prog(t, T["move"] + 0.3, T["move"] + 1.0)
        sw = pw * 0.8
        sh = Image.new("RGBA", (int(sw) + 80, 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((40, 40, sw + 40, 80), fill=(120, 60, 20, 90))
        paste_center(cv, sh.filter(ImageFilter.GaussianBlur(14)), p_cx, p_top + ph + 8, so)

    lid_off = t >= T["open"]
    if lid_off and box_dy < 760:
        inner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(inner)
        hw = BOX_W / 2
        d.polygon([(bx - hw, body_top + 2), (bx + hw, body_top + 2),
                   (bx + hw - 40, body_top - 54), (bx - hw + 40, body_top - 54)], fill=(206, 196, 186, 255))
        d.polygon([(bx - hw + 24, body_top + 2), (bx + hw - 24, body_top + 2),
                   (bx + hw - 56, body_top - 43), (bx - hw + 56, body_top - 43)], fill=(150, 118, 96, 255))
        cv.alpha_composite(inner)

    pouch_front = t >= T["move"]  # once it leaves the box it passes in front of it
    pimg = None
    if lid_off:
        pimg = pouch_at(p_scale)
        if not pouch_front:
            clip_h = int(box_bottom - 16 - p_top)
            if clip_h < pimg.height:
                pimg = pimg.crop((0, 0, pimg.width, max(1, clip_h)))
            paste(cv, pimg, p_cx - pimg.width / 2, p_top)

    if box_dy < 800:
        paste(cv, BOX_FRONT, bx - BOX_W / 2, body_top)
    if pimg is not None and pouch_front:
        paste(cv, pimg, p_cx - pimg.width / 2, p_top)

    lid_cx, lid_cy = bx, body_top - 16
    if t < T["open"]:
        hop = abs(math.sin(t * 19)) * 13 * prog(t, T["wig"], T["open"]) if t > T["wig"] else 0.0
        paste_center(cv, LID, lid_cx, lid_cy - hop)
    else:
        k = prog(t, T["open"], T["open"] + 0.9)
        e = ease_out(k)
        lid = LID.rotate(lerp(0, 28, e), resample=Image.BICUBIC, expand=True)
        paste_center(cv, lid, lid_cx + lerp(0, 520, e), lid_cy - lerp(0, 1000, ease_in_out(k)) - math.sin(k * math.pi) * 100,
                     1 - prog(t, T["open"] + 0.6, T["open"] + 0.9))

    # sparkles as the pouch comes out
    s0 = T["rise"] + 0.7
    if s0 < t < s0 + 2.2:
        for sx, sy, ss, sd, col in SPARKS:
            k = prog(t, s0 + sd, s0 + 0.8 + sd)
            if 0 < k < 1:
                s = math.sin(k * math.pi)
                st = star(ss * s + 1, col).rotate(k * 90, resample=Image.BICUBIC)
                paste_center(cv, st, p_cx + sx, p_top + ph / 2 + sy, s)

    # hook
    if t < T["open"] + 0.5:
        out_k = 1 - prog(t, T["open"], T["open"] + 0.4)
        k = ease_out_back(prog(t, 0.3, 1.0))
        paste_center(cv, HOOK1, CX, lerp(40, 150, k), prog(t, 0.3, 0.7) * out_k)
        paste_center(cv, HOOK2, CX, lerp(330, 265, ease_out(prog(t, 0.7, 1.2))), prog(t, 0.7, 1.1) * out_k)

    # title: top centre during the reveal, then over the card column
    if T["title"] < t < T["hero"] + 0.4:
        k = ease_out_back(prog(t, T["title"], T["title"] + 0.7))
        tx, ty = CX, lerp(-20, 90, k)
        km = ease_in_out(prog(t, T["move"], T["move"] + 1.0))
        tx, ty = lerp(tx, TITLE_RIGHT[0], km), lerp(ty, TITLE_RIGHT[1], km)
        paste_center(cv, TITLE, tx, ty, prog(t, T["title"], T["title"] + 0.4) * (1 - prog(t, T["hero"], T["hero"] + 0.4)))

    # feature cards, one per voice line
    fade_all = 1 - prog(t, T["hero"] - 0.2, T["hero"] + 0.3)
    for i, (card, t0) in enumerate(zip(CARDS, CARD_T)):
        if t >= t0 - 0.15 and fade_all > 0:
            k = ease_out_back(prog(t, t0 - 0.15, t0 + 0.45), 1.1)
            x = lerp(W + 40, CARD_X - card.width / 2, k)
            y = CARD_Y0 + i * CARD_DY - (1 - fade_all) * 40
            paste(cv, card, x, y, prog(t, t0 - 0.15, t0 + 0.15) * fade_all)

    # hero: badge + tagline
    if T["hero"] < t < T["end"] + 0.6:
        k = ease_out_back(prog(t, T["hero"] + 0.3, T["hero"] + 0.9), 2.2)
        if k > 0.01:
            bd = BADGE.resize((max(1, int(BADGE.width * k)), max(1, int(BADGE.height * k))), Image.BICUBIC)
            bd = bd.rotate(lerp(-40, -12, min(1, k)), resample=Image.BICUBIC, expand=True)
            paste_center(cv, bd, p_cx + pw / 2 - 10, p_top + 130)
        paste_center(cv, TAG1, 1390, lerp(560, 500, ease_out(prog(t, T["vo7"] - 0.2, T["vo7"] + 0.4))),
                     prog(t, T["vo7"] - 0.2, T["vo7"] + 0.2))
        paste_center(cv, TAG2, 1390, lerp(680, 620, ease_out(prog(t, T["vo7"] + 0.3, T["vo7"] + 0.8))),
                     prog(t, T["vo7"] + 0.3, T["vo7"] + 0.7))

    # end card
    te = T["end"]
    if t > te:
        eo = ease_in_out(prog(t, te, te + 0.5))
        cv = Image.blend(cv, END_BG, eo)
        if eo > 0.5:
            draw_bubbles(cv, t, 0.6 * prog(t, te + 0.3, te + 0.8))
        pp = pouch_at(1.2)
        paste_center(cv, pp, 600, lerp(700, 560, ease_out_back(prog(t, te + 0.3, te + 0.9))), prog(t, te + 0.3, te + 0.6))
        k = ease_out_back(prog(t, te + 0.4, te + 1.1), 1.4)
        if k > 0.01:
            lg = LOGO_END.resize((max(1, int(LOGO_END.width * k)), max(1, int(LOGO_END.height * k))), Image.BICUBIC)
            paste_center(cv, lg, 1260, 400, prog(t, te + 0.4, te + 0.7))
        paste_center(cv, END1, 1260, lerp(660, 620, ease_out(prog(t, te + 0.9, te + 1.4))), prog(t, te + 0.9, te + 1.3))
        paste_center(cv, END2, 1260, lerp(760, 720, ease_out(prog(t, te + 1.2, te + 1.7))), prog(t, te + 1.2, te + 1.6))
    if t < 0.25:
        cv = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), cv, t / 0.25)
    return cv.convert("RGB")


# ---------- audio ----------
def synth_music():
    n = int(DUR * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    rng = np.random.default_rng(1)

    def note(f):
        return 440.0 * 2 ** ((f - 69) / 12)

    beat = 60 / 104
    chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
    bar = beat * 4
    for bi in range(int(DUR / bar) + 1):
        ch = chords[bi % 4]
        s0, s1 = int(bi * bar * SR), min(n, int((bi + 1) * bar * SR) + int(0.3 * SR))
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / SR
        env = np.clip(tt / 0.4, 0, 1) * np.clip((bar + 0.3 - tt) / 0.5, 0, 1)
        for m in ch:
            f = note(m - 12)
            out[s0:s1] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt))
        out[s0:s1] += 0.09 * env * np.sin(2 * np.pi * note(ch[0] - 24) * tt)
    st, k = 0.9, 0
    while st < DUR - 0.5:
        ch = chords[int(st / bar) % 4]
        m = (ch + [ch[0] + 12])[[0, 1, 2, 3, 2, 1, 0, 2][k % 8]] + 12
        s0 = int(st * SR)
        L = min(n - s0, int(0.5 * SR))
        tt = np.arange(L) / SR
        f = note(m)
        out[s0:s0 + L] += 0.07 * np.exp(-tt * 7) * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 20))
        st += beat / 2
        k += 1
    st = T["open"] + 0.9
    while st < DUR - 1.0:
        s0, L = int(st * SR), int(0.25 * SR)
        tt = np.arange(L) / SR
        out[s0:s0 + L] += 0.2 * np.exp(-tt * 18) * np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt)
        s1, L2 = int((st + beat / 2) * SR), int(0.06 * SR)
        if s1 + L2 < n:
            out[s1:s1 + L2] += 0.03 * rng.standard_normal(L2) * np.exp(-np.arange(L2) / SR * 60)
        st += beat
    fade = np.clip((DUR - t) / 1.6, 0, 1) * np.clip(t / 0.1, 0, 1)
    out *= fade
    return out / (np.max(np.abs(out)) + 1e-9)


def synth_sfx():
    n = int(DUR * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(2)

    def add(at, sig):
        s0 = int(at * SR)
        L = min(len(sig), n - s0)
        out[s0:s0 + L] += sig[:L]

    def whoosh(at, length=0.9, amp=0.5):
        L = int(length * SR)
        noise = rng.standard_normal(L)
        lp, a = np.zeros(L), 0.0
        for i in range(L):
            a += (0.02 + 0.25 * math.sin(math.pi * i / L)) * (noise[i] - a)
            lp[i] = a
        add(at, amp * lp * np.sin(np.linspace(0, math.pi, L)) ** 2)

    tt = np.arange(int(0.3 * SR)) / SR
    add(0.55, 0.35 * np.exp(-tt * 14) * np.sin(2 * np.pi * (60 + 60 * np.exp(-tt * 25)) * tt))
    for i in range(10):
        tt = np.arange(int(0.05 * SR)) / SR
        add(T["wig"] + 0.05 + i * 0.105, 0.06 * rng.standard_normal(len(tt)) * np.exp(-tt * 60))
    whoosh(T["open"] - 0.1)
    whoosh(T["move"] - 0.1, 0.8, 0.3)
    tt = np.arange(int(1.6 * SR)) / SR
    chime = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) * np.exp(-tt * 3) for m in (84, 88, 91, 96))
    add(T["rise"] + 0.3, 0.06 * chime)
    tt = np.arange(int(0.15 * SR)) / SR
    pop = np.sin(2 * np.pi * (900 * np.exp(-tt * 25) + 300) * tt) * np.exp(-tt * 30)
    for at in [c - 0.15 for c in CARD_T] + [T["hero"] + 0.3, T["end"] + 0.4]:
        add(at, 0.16 * pop)
    return out


def mix_audio(path):
    n = int(DUR * SR)
    vo = np.zeros(n)
    for i, a in enumerate(VO, 1):
        s0 = int(T[f"vo{i}"] * SR)
        L = min(len(a), n - s0)
        vo[s0:s0 + L] += a[:L]
    # duck the music under the voice (attack ~60ms, release ~350ms)
    win = int(0.05 * SR)
    env = np.sqrt(np.convolve(vo ** 2, np.ones(win) / win, mode="same"))
    active = (env > 0.03).astype(float)
    duck = np.zeros(n)
    g = 0.0
    up, down = 1 / (0.06 * SR), 1 / (0.35 * SR)
    for i in range(0, n, 64):  # block-wise envelope follower
        tgt = active[i]
        g = min(tgt, g + up * 64) if tgt > g else max(tgt, g - down * 64)
        duck[i:i + 64] = g
    music = synth_music() * (1 - 0.62 * duck) * 0.55
    mix = music + synth_sfx() * 0.8 + vo * 0.95
    mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    print("timeline:", {k: round(v, 2) for k, v in T.items()}, "dur", round(DUR, 2), flush=True)
    wav = TMP / "mix.wav"
    mix_audio(wav)
    silent = TMP / "video.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)],
        stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(frame(i / FPS).tobytes())
        if i % 90 == 0:
            print(f"frame {i}/{N}", flush=True)
    proc.stdin.close()
    proc.wait()
    final = OUT / "TRIVA_ThaiTea_Unbox_16x9.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", str(final)], check=True)
    print("done:", final)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for ts in sys.argv[2:]:
            frame(float(ts)).save(TMP / f"preview_{ts}.png")
            print(TMP / f"preview_{ts}.png")
    else:
        main()
