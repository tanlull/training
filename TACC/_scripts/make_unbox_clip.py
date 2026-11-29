#!/usr/bin/env python3
"""TRIVA Thai Tea unboxing clip (1080x1920, 30fps, ~19s) from Resource/ images.

Thai text is shaped by ffmpeg drawtext (HarfBuzz) and composited with Pillow,
because this Pillow build has no libraqm (Thai marks would stack wrongly).
Usage: python3 _scripts/make_unbox_clip.py
"""
import math, os, random, subprocess, tempfile, wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "Resource"
OUT = ROOT / "Output" / "Unboxing"
OUT.mkdir(parents=True, exist_ok=True)
TMP = Path(tempfile.mkdtemp(prefix="unbox_"))
FONTS = Path.home() / "Library/Fonts"
F_BOLD, F_MED, F_LIGHT = (str(FONTS / f"Kanit-{w}.ttf") for w in ("Bold", "Medium", "Light"))

W, H, FPS, DUR = 1080, 1920, 30, 19.0
N = int(DUR * FPS)

BROWN = (90, 52, 32)
ORANGE = (232, 116, 59)
TEAL = (38, 160, 148)
CREAM = (255, 246, 230)


# ---------- helpers ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, t0, t1):
    return clamp((t - t0) / (t1 - t0))


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 4 * x**3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out_back(x, s=1.70158):
    x -= 1
    return 1 + (s + 1) * x**3 + s * x**2


def ease_in_back(x, s=1.70158):
    return (s + 1) * x**3 - s * x**2


def lerp(a, b, x):
    return a + (b - a) * x


def with_opacity(img, op):
    if op >= 0.999:
        return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * op)))
    return img


def paste(canvas, img, x, y, op=1.0):
    """Alpha-composite img at (x,y) with clipping and opacity."""
    if op <= 0.001:
        return
    x, y = int(round(x)), int(round(y))
    l, t = max(0, -x), max(0, -y)
    cw, ch = canvas.size
    r, b = min(img.width, cw - x), min(img.height, ch - y)
    if r <= l or b <= t:
        return
    part = img.crop((l, t, r, b)) if (l, t, r, b) != (0, 0, img.width, img.height) else img
    canvas.alpha_composite(with_opacity(part, op), dest=(x + l, y + t))


def paste_center(canvas, img, cx, cy, op=1.0):
    paste(canvas, img, cx - img.width / 2, cy - img.height / 2, op)


@lru_cache(maxsize=None)
def text_img(text, size, color, font=F_BOLD, shadow=True):
    """Render shaped Thai text via ffmpeg drawtext -> cropped RGBA (with soft shadow)."""
    key = abs(hash((text, size, color, font, shadow)))
    tf, png = TMP / f"{key}.txt", TMP / f"{key}.png"
    tf.write_text(text, encoding="utf-8")
    cw, ch = int(size * len(text) * 0.9) + 200, int(size * 2.2)
    hexc = "0x%02x%02x%02x" % color
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black@0.0:s={cw}x{ch},format=rgba",
         "-vf", f"format=rgba,drawtext=fontfile={font}:textfile={tf}:fontsize={size}:fontcolor={hexc}:x=60:y={int(size*0.45)}",
         "-frames:v", "1", str(png)], check=True)
    im = Image.open(png).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    if not shadow:
        return im
    pad = 24
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    a = Image.new("L", out.size, 0)
    a.paste(im.getchannel("A"), (pad, pad + 4))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.25)))
    out.alpha_composite(sh)
    out.alpha_composite(im, dest=(pad, pad))
    return out


# ---------- static assets ----------
pouch_src = Image.open(RES / "ผงชาไทย.png").convert("RGBA")
pouch_src = pouch_src.crop(pouch_src.getchannel("A").getbbox())
pouch_hi = pouch_src.resize((pouch_src.width * 2, pouch_src.height * 2), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
logo = Image.open(RES / "triva68_logo.png").convert("RGBA")
logo = logo.crop(logo.getchannel("A").getbbox())


def pouch_at(scale):
    w = int(pouch_src.width * scale)
    h = int(pouch_src.height * scale)
    return pouch_hi.resize((w, h), Image.BICUBIC)


def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array((255, 244, 228)), np.array((246, 186, 132))
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, axis=1)
    return Image.fromarray(g.astype(np.uint8)).convert("RGBA")


BG = make_bg()
END_BG = Image.new("RGBA", (W, H), (255, 255, 255, 255))

random.seed(7)
BUBBLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(40, 160),
            random.choice([TEAL, (255, 255, 255), ORANGE]), random.uniform(0.2, 0.6),
            random.uniform(0, 6.28)) for _ in range(14)]


def draw_bubbles(canvas, t, alpha_scale=1.0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x, y, r, c, sp, ph in BUBBLES:
        yy = (y - t * 40 * sp) % (H + 300) - 150
        xx = x + math.sin(t * sp + ph) * 30
        a = int(38 * alpha_scale) if c != (255, 255, 255) else int(90 * alpha_scale)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=c + (a,))
    canvas.alpha_composite(layer)


# Box geometry
BOX_W, BODY_H, CX = 760, 500, W // 2


def make_box_front():
    im = Image.new("RGBA", (BOX_W, BODY_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, BOX_W - 1, BODY_H - 1), 26, fill=(255, 255, 255, 255))
    # side shading
    shade = Image.new("L", (BOX_W, BODY_H), 0)
    sd = ImageDraw.Draw(shade)
    for i in range(60):
        sd.line((BOX_W - 1 - i, 0, BOX_W - 1 - i, BODY_H), fill=int(40 * (1 - i / 60)))
        sd.line((i, 0, i, BODY_H), fill=int(18 * (1 - i / 60)))
    dark = Image.new("RGBA", (BOX_W, BODY_H), (120, 90, 70, 255))
    dark.putalpha(Image.composite(shade, Image.new("L", shade.size, 0), im.getchannel("A")))
    im.alpha_composite(dark)
    d = ImageDraw.Draw(im)
    d.rectangle((0, BODY_H - 70, BOX_W, BODY_H - 26), fill=TEAL + (255,))
    d.rounded_rectangle((0, BODY_H - 60, BOX_W - 1, BODY_H - 1), 26, fill=TEAL + (255,))
    lg = logo.resize((int(logo.width * 1.45), int(logo.height * 1.45)), Image.LANCZOS)
    im.alpha_composite(lg, dest=((BOX_W - lg.width) // 2, 100))
    tx = text_img("ผงชาไทยสำเร็จรูป", 54, BROWN, F_MED, shadow=False)
    im.alpha_composite(tx, dest=((BOX_W - tx.width) // 2, 100 + lg.height + 24))
    return im


def make_lid():
    lw, top = BOX_W + 40, 80  # bow space above
    im = Image.new("RGBA", (lw, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # top face (trapezoid, seen from slightly above)
    d.polygon([(5, top + 80), (lw - 5, top + 80), (lw - 55, top), (55, top)], fill=(236, 236, 236, 255))
    # front band
    d.rounded_rectangle((5, top + 78, lw - 5, top + 145), 18, fill=(255, 255, 255, 255))
    d.line((5, top + 80, lw - 5, top + 80), fill=(215, 215, 215, 255), width=3)
    # ribbon
    c = lw // 2
    d.polygon([(c - 38, top + 80), (c + 38, top + 80), (c + 30, top), (c - 30, top)], fill=ORANGE + (255,))
    d.rectangle((c - 38, top + 80, c + 38, top + 145), fill=ORANGE + (255,))
    # bow
    d.ellipse((c - 150, top - 75, c - 10, top + 25), fill=(214, 96, 42, 255))
    d.ellipse((c + 10, top - 75, c + 150, top + 25), fill=(214, 96, 42, 255))
    d.ellipse((c - 128, top - 55, c - 32, top + 5), fill=ORANGE + (255,))
    d.ellipse((c + 32, top - 55, c + 128, top + 5), fill=ORANGE + (255,))
    d.ellipse((c - 26, top - 40, c + 26, top + 12), fill=(196, 84, 34, 255))
    return im


BOX_FRONT = make_box_front()
LID = make_lid()


def make_rays():
    s = 1800
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    for i in range(16):
        a0 = i * (2 * math.pi / 16)
        a1 = a0 + 2 * math.pi / 32
        d.polygon([(c, c), (c + math.cos(a0) * s, c + math.sin(a0) * s),
                   (c + math.cos(a1) * s, c + math.sin(a1) * s)], fill=(255, 255, 255, 255))
    yy, xx = np.mgrid[0:s, 0:s]
    rr = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (s / 2)
    fall = np.clip(1 - rr, 0, 1) ** 1.4 * 150
    a = (np.array(im.getchannel("A"), dtype=np.float32) / 255 * fall).astype(np.uint8)
    im.putalpha(Image.fromarray(a))
    return im.resize((s // 2, s // 2), Image.BILINEAR)


RAYS = make_rays()


def make_glow(r=420, color=(255, 255, 255), strength=230):
    s = r * 2
    yy, xx = np.mgrid[0:s, 0:s]
    rr = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    a = (np.clip(1 - rr, 0, 1) ** 2 * strength).astype(np.uint8)
    im = Image.new("RGBA", (s, s), color + (0,))
    im.putalpha(Image.fromarray(a))
    return im


GLOW = make_glow()


def star(size, color=(255, 255, 255)):
    s = int(size * 2) + 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    pts = []
    for i in range(8):
        r = size if i % 2 == 0 else size * 0.28
        a = i * math.pi / 4 - math.pi / 2
        pts.append((c + math.cos(a) * r, c + math.sin(a) * r))
    d.polygon(pts, fill=color + (255,))
    return im


SPARKS = [(random.uniform(-330, 330), random.uniform(-380, 300), random.uniform(18, 42),
           random.uniform(0, 0.8), random.choice([(255, 255, 255), (255, 214, 120)])) for _ in range(14)]

FEATURES = [
    ("ใบชาจากภาคเหนือ", "แหล่งปลูกชาคุณภาพของไทย"),
    ("หอมกลิ่นวนิลลาอ่อนๆ", "ละมุนแบบฉบับชาไทย TRIVA"),
    ("ใช้แค่ 2 กรัม", "เข้มข้นเหมือนออกจากเครื่องสกัดชา"),
    ("ชงง่าย ไม่ต้องต้มใบชา", "สะดวก ประหยัดเวลา"),
]
CARD_T = [7.0, 8.5, 10.0, 11.5]
NUM_FONT = ImageFont.truetype(F_BOLD, 58)


def make_card(i, head, sub):
    cw, chh = 940, 150
    im = Image.new("RGBA", (cw + 30, chh + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((15, 21, cw + 15, chh + 21), 34, fill=(120, 60, 20, 60))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, cw + 15, chh + 15), 34, fill=(255, 255, 255, 245))
    d.ellipse((45, 40, 145, 140), fill=ORANGE + (255,))
    d.text((95, 88), str(i + 1), font=NUM_FONT, fill="white", anchor="mm")
    h = text_img(head, 52, BROWN, F_BOLD, shadow=False)
    s = text_img(sub, 36, TEAL, F_MED, shadow=False)
    im.alpha_composite(h, dest=(175, 40))
    im.alpha_composite(s, dest=(175, 40 + h.height + 14))
    return im


CARDS = [make_card(i, *f) for i, f in enumerate(FEATURES)]


def make_badge():
    r = 140
    im = Image.new("RGBA", (r * 2 + 20, r * 2 + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = r + 10
    pts = []
    for i in range(48):
        rr = r if i % 2 == 0 else r - 14
        a = i * math.pi / 24
        pts.append((c + math.cos(a) * rr, c + math.sin(a) * rr))
    d.polygon(pts, fill=ORANGE + (255,))
    d.ellipse((c - r + 26, c - r + 26, c + r - 26, c + r - 26), outline=(255, 255, 255, 200), width=4)
    big = ImageFont.truetype(F_BOLD, 96)
    d.text((c, c - 18), "100", font=big, fill="white", anchor="mm")
    g = text_img("กรัม", 46, (255, 255, 255), F_MED, shadow=False)
    im.alpha_composite(g, dest=(c - g.width // 2, c + 34))
    return im


BADGE = make_badge()

HOOK1 = text_img("มาแกะกล่องกัน!", 104, BROWN)
HOOK2 = text_img("ของดีจาก TRIVA", 60, ORANGE, F_MED)
TITLE = text_img("ผงชาไทยสำเร็จรูป", 84, BROWN)
TAG1 = text_img("เข้มข้น หอม ละมุน", 80, BROWN)
TAG2 = text_img("สไตล์ชาไทยแท้ๆ ชงง่ายทุกวัน", 52, TEAL, F_MED)
END1 = text_img("ผงชาไทยสำเร็จรูป", 72, BROWN)
END2 = text_img("ขนาด 100 กรัม  •  พร้อมชงแล้ววันนี้", 48, ORANGE, F_MED)
LOGO_END = logo.resize((int(logo.width * 2.4), int(logo.height * 2.4)), Image.LANCZOS)


# ---------- frame ----------
def frame(t):
    cv = BG.copy()
    draw_bubbles(cv, t)

    # box position
    box_dy = 0.0
    if t < 0.9:
        box_dy = lerp(1000, 0, ease_out_back(prog(t, 0.0, 0.9), 1.2))
    if t > 5.4:
        box_dy = lerp(0, 1100, ease_in_back(prog(t, 5.4, 6.3)))
    wig = 0.0
    if 1.3 < t < 2.4:
        k = prog(t, 1.3, 2.4)
        wig = math.sin(t * 38) * 14 * k
    box_bottom = 1650 + box_dy
    body_top = box_bottom - BODY_H
    bx = CX + wig

    # rays + glow (behind everything)
    ray_op = prog(t, 2.5, 3.1) * (1 - prog(t, 13.4, 14.0))
    rx, ry = bx, body_top - 40
    # pouch pose
    lid_off = t >= 2.4
    if t < 3.2:
        p_scale, p_cx, p_top = 1.7, bx, body_top + 30
    elif t < 5.5:
        k = ease_out_back(prog(t, 3.2, 4.4), 1.3)
        p_scale = 1.7
        h = pouch_src.height * p_scale
        p_cx, p_top = bx, lerp(body_top + 30, body_top + 140 - h, k)
    else:
        h0 = pouch_src.height * 1.7
        start_top = body_top + 140 - h0 if box_dy == 0 else 1650 - BODY_H + 140 - h0
        k = ease_in_out(prog(t, 5.5, 6.5))
        p_scale, p_cx, p_top = lerp(1.7, 1.5, k), CX, lerp(start_top, 270, k)
        k2 = ease_in_out(prog(t, 13.6, 14.4))
        if k2 > 0:
            p_scale, p_top = lerp(1.5, 2.05, k2), lerp(270, 480, k2)
    if t > 4.4:
        p_top += math.sin((t - 4.4) * math.pi) * 10 * min(1, t - 4.4)

    if ray_op > 0:
        if t > 5.5:
            ph = pouch_src.height * p_scale
            k = ease_in_out(prog(t, 5.5, 6.5))
            rx, ry = lerp(rx, p_cx, k), lerp(ry, p_top + ph / 2, k)
        rays = RAYS.rotate(t * 12, resample=Image.BILINEAR)
        paste_center(cv, rays, rx, ry, ray_op * 0.9)
        paste_center(cv, GLOW, rx, ry, ray_op)

    # pouch shadow on floor after box leaves
    if t > 5.8:
        ph = pouch_src.height * p_scale
        sw = pouch_src.width * p_scale * 0.8
        so = prog(t, 5.8, 6.5)
        sh = Image.new("RGBA", (int(sw) + 80, 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((40, 40, sw + 40, 80), fill=(120, 60, 20, 90))
        paste_center(cv, sh.filter(ImageFilter.GaussianBlur(14)), p_cx, p_top + ph + 10, so)

    # box interior (visible once lid is off)
    if lid_off and box_dy < 1000:
        inner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(inner)
        d.polygon([(bx - BOX_W / 2, body_top + 2), (bx + BOX_W / 2, body_top + 2),
                   (bx + BOX_W / 2 - 50, body_top - 68), (bx - BOX_W / 2 + 50, body_top - 68)],
                  fill=(206, 196, 186, 255))
        d.polygon([(bx - BOX_W / 2 + 30, body_top + 2), (bx + BOX_W / 2 - 30, body_top + 2),
                   (bx + BOX_W / 2 - 70, body_top - 54), (bx - BOX_W / 2 + 70, body_top - 54)],
                  fill=(150, 118, 96, 255))
        cv.alpha_composite(inner)

    # pouch (clipped to above box bottom while inside)
    if t >= 2.4:
        pimg = pouch_at(p_scale)
        if box_dy < 1000 and t < 6.4:
            clip_h = int(box_bottom - 20 - p_top)
            if clip_h < pimg.height:
                pimg = pimg.crop((0, 0, pimg.width, max(1, clip_h)))
        paste(cv, pimg, p_cx - pimg.width / 2, p_top)

    # box front
    if box_dy < 1100:
        paste(cv, BOX_FRONT, bx - BOX_W / 2, body_top)

    # lid
    lid_cx, lid_cy = bx, body_top - 20
    if t < 2.4:
        hop = 0.0
        if 1.3 < t < 2.4:
            hop = abs(math.sin(t * 19)) * 16 * prog(t, 1.3, 2.4)
        paste_center(cv, LID, lid_cx, lid_cy - hop)
    else:
        k = prog(t, 2.4, 3.3)
        e = ease_out(k)
        lid = LID.rotate(lerp(0, 28, e), resample=Image.BICUBIC, expand=True)
        paste_center(cv, lid, lid_cx + lerp(0, 380, e), lid_cy - lerp(0, 1500, ease_in_out(k)) - math.sin(k * math.pi) * 120,
                     1 - prog(t, 3.0, 3.3))

    # sparkles
    if 3.9 < t < 6.0:
        ph = pouch_src.height * p_scale
        for sx, sy, ss, sd, col in SPARKS:
            k = prog(t, 3.9 + sd, 4.7 + sd)
            if 0 < k < 1:
                s = math.sin(k * math.pi)
                st = star(ss * s + 1, col).rotate(k * 90, resample=Image.BICUBIC)
                paste_center(cv, st, p_cx + sx, p_top + ph / 2 + sy, s)

    # hook text
    if t < 2.9:
        k = ease_out_back(prog(t, 0.3, 1.0))
        op = prog(t, 0.3, 0.7) * (1 - prog(t, 2.4, 2.8))
        paste_center(cv, HOOK1, CX, lerp(180, 360, k), op)
        k2 = ease_out(prog(t, 0.7, 1.2))
        paste_center(cv, HOOK2, CX, lerp(560, 480, k2), prog(t, 0.7, 1.1) * (1 - prog(t, 2.4, 2.8)))

    # title
    if 4.3 < t < 16.5:
        k = ease_out_back(prog(t, 4.3, 5.0))
        paste_center(cv, TITLE, CX, lerp(60, 170, k), prog(t, 4.3, 4.7))

    # feature cards
    fade_all = 1 - prog(t, 13.3, 13.8)
    for i, (card, t0) in enumerate(zip(CARDS, CARD_T)):
        if t >= t0 and fade_all > 0:
            k = ease_out_back(prog(t, t0, t0 + 0.6), 1.1)
            x = lerp(W + 40, (W - card.width) / 2, k)
            y = 965 + i * 168 - (1 - fade_all) * 40
            paste(cv, card, x, y, prog(t, t0, t0 + 0.3) * fade_all)

    # hero shot: badge + tagline
    if 14.0 < t < 16.6:
        ph = pouch_src.height * p_scale
        k = ease_out_back(prog(t, 14.3, 14.9), 2.2)
        if k > 0.01:
            b = BADGE.resize((max(1, int(BADGE.width * k)), max(1, int(BADGE.height * k))), Image.BICUBIC)
            b = b.rotate(lerp(-40, -12, min(1, k)), resample=Image.BICUBIC, expand=True)
            paste_center(cv, b, 850, p_top + 120)
        k = ease_out(prog(t, 14.6, 15.2))
        paste_center(cv, TAG1, CX, lerp(1520, 1450, k), prog(t, 14.6, 15.0))
        paste_center(cv, TAG2, CX, lerp(1620, 1560, ease_out(prog(t, 14.9, 15.4))), prog(t, 14.9, 15.3))

    # end card
    if t > 16.0:
        eo = ease_in_out(prog(t, 16.0, 16.5))
        cv = Image.blend(cv, END_BG, eo)
        if eo > 0.5:
            draw_bubbles(cv, t, 0.6 * prog(t, 16.3, 16.8))
        k = ease_out_back(prog(t, 16.4, 17.1), 1.4)
        if k > 0.01:
            lg = LOGO_END.resize((max(1, int(LOGO_END.width * k)), max(1, int(LOGO_END.height * k))), Image.BICUBIC)
            paste_center(cv, lg, CX, 760, prog(t, 16.4, 16.7))
        paste_center(cv, END1, CX, lerp(1160, 1110, ease_out(prog(t, 16.9, 17.4))), prog(t, 16.9, 17.3))
        paste_center(cv, END2, CX, lerp(1260, 1220, ease_out(prog(t, 17.2, 17.7))), prog(t, 17.2, 17.6))
        pp = pouch_at(0.85)
        paste_center(cv, pp, CX, lerp(1700, 1560, ease_out_back(prog(t, 17.4, 18.0))), prog(t, 17.4, 17.7))
    # fade in from black / out to white handled by music; quick fade-in
    if t < 0.25:
        cv = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), cv, t / 0.25)
    return cv.convert("RGB")


# ---------- audio ----------
def synth_audio(path, sr=44100):
    n = int(DUR * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    rng = np.random.default_rng(1)

    def note(f):
        return 440.0 * 2 ** ((f - 69) / 12)

    bpm, beat = 104, 60 / 104
    prog_ = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
    bar = beat * 4
    # pad
    for bi in range(int(DUR / bar) + 1):
        ch = prog_[bi % 4]
        s0, s1 = int(bi * bar * sr), min(n, int((bi + 1) * bar * sr) + int(0.3 * sr))
        if s0 >= n:
            break
        tt = np.arange(s1 - s0) / sr
        env = np.clip(tt / 0.4, 0, 1) * np.clip((bar + 0.3 - tt) / 0.5, 0, 1)
        for m in ch:
            f = note(m - 12)
            out[s0:s1] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt))
        # bass
        f = note(ch[0] - 24)
        out[s0:s1] += 0.09 * env * np.sin(2 * np.pi * f * tt)
    # pluck arpeggio (8ths) starting after intro
    step = beat / 2
    k = 0
    st = 0.9
    while st < DUR - 0.5:
        ch = prog_[int(st / bar) % 4]
        m = (ch + [ch[0] + 12])[[0, 1, 2, 3, 2, 1, 0, 2][k % 8]] + 12
        s0 = int(st * sr)
        L = min(n - s0, int(0.5 * sr))
        tt = np.arange(L) / sr
        f = note(m)
        out[s0:s0 + L] += 0.08 * np.exp(-tt * 7) * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 20))
        st += step
        k += 1
    # soft kick + shaker
    st = 3.3
    while st < DUR - 1.0:
        s0 = int(st * sr)
        L = int(0.25 * sr)
        tt = np.arange(L) / sr
        out[s0:s0 + L] += 0.22 * np.exp(-tt * 18) * np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt)
        s1 = int((st + beat / 2) * sr)
        L2 = int(0.06 * sr)
        if s1 + L2 < n:
            out[s1:s1 + L2] += 0.03 * rng.standard_normal(L2) * np.exp(-np.arange(L2) / sr * 60)
        st += beat

    def add(at, sig):
        s0 = int(at * sr)
        L = min(len(sig), n - s0)
        out[s0:s0 + L] += sig[:L]

    # box landing thump
    tt = np.arange(int(0.3 * sr)) / sr
    add(0.55, 0.35 * np.exp(-tt * 14) * np.sin(2 * np.pi * (60 + 60 * np.exp(-tt * 25)) * tt))
    # wiggle rattle
    for i in range(10):
        tt = np.arange(int(0.05 * sr)) / sr
        add(1.35 + i * 0.105, 0.06 * rng.standard_normal(len(tt)) * np.exp(-tt * 60))
    # whoosh (lid)
    L = int(0.9 * sr)
    noise = rng.standard_normal(L)
    lp = np.zeros(L)
    a = 0.0
    for i in range(L):
        c = 0.02 + 0.25 * math.sin(math.pi * i / L)
        a += c * (noise[i] - a)
        lp[i] = a
    add(2.3, 0.5 * lp * np.sin(np.linspace(0, math.pi, L)) ** 2)
    # reveal chime
    tt = np.arange(int(1.6 * sr)) / sr
    chime = sum(np.sin(2 * np.pi * note(m) * tt) * np.exp(-tt * 3) for m in (84, 88, 91, 96))
    add(3.5, 0.06 * chime)
    # pop for each card + badge
    tt = np.arange(int(0.15 * sr)) / sr
    pop = np.sin(2 * np.pi * (900 * np.exp(-tt * 25) + 300) * tt) * np.exp(-tt * 30)
    for at in CARD_T + [14.3, 16.4]:
        add(at, 0.18 * pop)
    # master fade
    fade = np.clip((DUR - t) / 1.6, 0, 1) * np.clip(t / 0.1, 0, 1)
    out *= fade
    out /= np.max(np.abs(out)) + 1e-9
    out *= 0.8
    pcm = (out * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def main():
    wav = TMP / "music.wav"
    synth_audio(wav)
    silent = TMP / "video.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)],
        stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(frame(i / FPS).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N}", flush=True)
    proc.stdin.close()
    proc.wait()
    final = OUT / "TRIVA_ThaiTea_Unbox_9x16.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", str(final)], check=True)
    print("done:", final)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for ts in sys.argv[2:]:
            frame(float(ts)).save(OUT / f"preview_{ts}.png")
    else:
        main()
