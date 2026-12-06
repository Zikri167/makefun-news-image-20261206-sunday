#!/usr/bin/env python3
"""Render the Sunday 6 December 2026 front page (1024x1024 PNG).

Written from scratch for the midday edition. Everything is drawn with
Pillow primitives at 2x supersampling, then downscaled once. All random
detail uses fixed seeds and the PNG encoder writes no timestamps, so
two renders are byte-identical.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersampling factor
W = H = 1024               # logical canvas
CREAM = (247, 241, 227)
CARD = (255, 253, 246)
INK = (26, 24, 21)
MUTED = (96, 88, 74)
RED = (176, 42, 30)
NAVY = (29, 53, 87)
GOLD = (176, 128, 20)
LINE = (201, 188, 158)

FD = "/usr/share/fonts/truetype/dejavu/"
FN = "/usr/share/fonts/truetype/noto/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"
COND_B = FN + "NotoSans-CondensedBold.ttf"
COND = FN + "NotoSans-Condensed.ttf"
BLACK = FN + "NotoSans-Black.ttf"

_cache = {}


def F(path, size):
    key = (path, int(round(size * S)))
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, key[1])
    return _cache[key]


def tw(d, text, font):
    return d.textlength(text, font=font) / S


def fit(d, text, path, size, max_w):
    """Largest font at or below `size` whose text fits max_w."""
    while size > 6 and tw(d, text, F(path, size)) > max_w:
        size -= 0.5
    return F(path, size), size


def text(d, x, y, s, font, fill=INK, anchor="la", tracking=0):
    if tracking:
        cx = x
        for ch in s:
            d.text((cx * S, y * S), ch, font=font, fill=fill, anchor="la")
            cx += tw(d, ch, font) + tracking
        return cx - x - tracking
    d.text((x * S, y * S), s, font=font, fill=fill, anchor=anchor)
    return tw(d, s, font)


def wrap(d, s, font, max_w):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle([v * S for v in box], fill=fill, outline=outline,
                width=max(1, int(width * S)))


def line(d, pts, fill=INK, width=1):
    d.line([(x * S, y * S) for x, y in pts], fill=fill,
           width=max(1, int(width * S)))


def ell(d, box, fill=None, outline=None, width=1):
    d.ellipse([v * S for v in box], fill=fill, outline=outline,
              width=max(1, int(width * S)))


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill,
              outline=outline, width=max(1, int(width * S)))


def vgrad(img, box, top, bottom):
    """Vertical gradient painted into box (logical coords)."""
    x0, y0, x1, y1 = [int(v * S) for v in box]
    strip = Image.new("RGB", (1, max(1, y1 - y0)))
    for i in range(strip.height):
        t = i / max(1, strip.height - 1)
        strip.putpixel((0, i), tuple(
            int(top[c] + (bottom[c] - top[c]) * t) for c in range(3)))
    img.paste(strip.resize((x1 - x0, y1 - y0)), (x0, y0))


def caption(d, x, y, s, size=12.5):
    """Dark caption chip with white text at bottom-left of a scene."""
    f = F(SANS_B, size)
    w = tw(d, s, f) + 14
    rect(d, (x, y, x + w, y + size + 8), fill=(12, 12, 16))
    text(d, x + 7, y + 4, s, f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
def scene_gaza(img, d, box):
    x0, y0, x1, y1 = box
    bh_total = y1 - y0
    vgrad(img, box, (10, 16, 38), (52, 30, 30))
    rng = random.Random(61206)
    for _ in range(70):  # stars
        sx, sy = rng.uniform(x0, x1), rng.uniform(y0, y0 + 22)
        ell(d, (sx, sy, sx + 1.4, sy + 1.4), fill=(200, 210, 235))
    base = y1
    # building silhouettes, back row then front row (heights scale to box)
    for tone, hmin, hmax, seed in (
            ((22, 26, 44), bh_total * 0.24, bh_total * 0.52, 7),
            ((8, 10, 20), bh_total * 0.34, bh_total * 0.74, 11)):
        r = random.Random(seed)
        x = x0
        while x < x1 - 8:
            bw = r.uniform(16, 34)
            bh = r.uniform(hmin, hmax)
            rect(d, (x, base - bh, min(x + bw, x1), base), fill=tone)
            for wy in range(int(base - bh) + 4, int(base) - 4, 6):
                for wx in range(int(x) + 3, int(min(x + bw, x1)) - 3, 6):
                    if r.random() < 0.34:
                        rect(d, (wx, wy, wx + 2.2, wy + 3),
                             fill=(255, 196, 92))
            x += bw + r.uniform(1, 4)
    # Al-Quds tower with the strike flash; plume kept inside the box
    tx, twd = x0 + (x1 - x0) * 0.60, 26
    th = bh_total * 0.80
    rect(d, (tx, base - th, tx + twd, base), fill=(5, 6, 14))
    fx, fy = tx + twd / 2, base - th + 9
    for r, c in ((15, (255, 122, 26)), (10.5, (255, 178, 44)),
                 (6.5, (255, 224, 130)), (3.2, (255, 250, 230))):
        ell(d, (fx - r, fy - r, fx + r, fy + r), fill=c)
    for a in range(0, 360, 30):  # sparks
        rad = math.radians(a + 9)
        line(d, [(fx + 13 * math.cos(rad), fy + 13 * math.sin(rad)),
                 (fx + 21 * math.cos(rad), fy + 21 * math.sin(rad))],
             fill=(255, 190, 80), width=1.4)
    for i in range(8):  # smoke plume drifting up-left, clamped to the box
        cx = fx - 8 - i * 8.5
        cy = max(y0 + 9, fy - 7 - i * 4.0)
        r = 6 + i * 1.5
        ell(d, (cx - r, cy - r * 0.6, cx + r, cy + r * 0.6),
            fill=(72, 68, 80))
    rect(d, (x0, base - 2, x1, base), fill=(4, 4, 8))
    caption(d, x0 + 6, y1 - 24,
            "GAZA CITY · ~05:00 LOCAL · AL-QUDS TOWER · 3 DEAD REPORTED")


def scene_tanker(img, d, box):
    x0, y0, x1, y1 = box
    sea_y = y0 + (y1 - y0) * 0.64
    vgrad(img, (x0, y0, x1, sea_y), (88, 52, 92), (232, 126, 58))
    vgrad(img, (x0, sea_y, x1, y1), (66, 62, 96), (24, 28, 54))
    ell(d, (x1 - 58, sea_y - 15, x1 - 40, sea_y + 3), fill=(255, 196, 96))
    rng = random.Random(415)
    for _ in range(26):  # sun-glitter on the water
        gx = rng.uniform(x0 + 6, x1 - 20)
        gy = rng.uniform(sea_y + 3, y1 - 3)
        line(d, [(gx, gy), (gx + rng.uniform(6, 18), gy)],
             fill=(240, 170, 110), width=1.2)
    # distant second tanker
    dx, dy = x0 + 14, sea_y - 7
    rect(d, (dx, dy, dx + 62, dy + 5), fill=(40, 34, 58))
    rect(d, (dx + 48, dy - 6, dx + 58, dy), fill=(40, 34, 58))
    # main tanker, hull + superstructure
    hx, hy, hw = x0 + (x1 - x0) * 0.20, sea_y - 11, (x1 - x0) * 0.72
    poly(d, [(hx, hy), (hx + hw, hy), (hx + hw - 10, hy + 12),
             (hx + 8, hy + 12)], fill=(18, 16, 30))
    rect(d, (hx + hw - 34, hy - 14, hx + hw - 16, hy), fill=(18, 16, 30))
    rect(d, (hx + 6, hy - 6, hx + 20, hy), fill=(18, 16, 30))
    line(d, [(hx + 8, hy - 6), (hx + 8, hy - 15)], fill=(18, 16, 30),
         width=2)
    # fire amidships, scaled to the sky band so nothing escapes the box
    fx = hx + hw * 0.42
    sky = hy - y0
    for fw, fh, c in ((30, sky * 0.72, (232, 84, 20)),
                      (22, sky * 0.88, (246, 130, 30)),
                      (14, sky * 0.74, (252, 182, 48)),
                      (7, sky * 0.5, (255, 226, 140))):
        poly(d, [(fx - fw / 2, hy), (fx - fw * 0.18, hy - fh * 0.6),
                 (fx, hy - fh), (fx + fw * 0.2, hy - fh * 0.55),
                 (fx + fw / 2, hy)], fill=c)
    for i in range(6):  # smoke column, clamped inside the box
        cx = fx + 5 + i * 5
        cy = max(y0 + 7, hy - sky * 0.8 - i * 3.4)
        r = 5 + i * 1.3
        ell(d, (cx - r, cy - r * 0.6, cx + r, cy + r * 0.6),
            fill=(52, 48, 64))
    for i in range(4):  # fire reflection
        ry = sea_y + 4 + i * 3.2
        line(d, [(fx - 12 + i * 2, ry), (fx + 12 - i * 2, ry)],
             fill=(250, 150, 60), width=1.6)
    fx2 = hx + hw * 0.64  # second, smaller fire aft
    for fw, fh, c in ((16, sky * 0.5, (232, 84, 20)),
                      (9, sky * 0.42, (252, 182, 48))):
        poly(d, [(fx2 - fw / 2, hy), (fx2, hy - fh), (fx2 + fw / 2, hy)],
             fill=c)
    caption(d, x0 + 6, y1 - 24, "EAST OF HORMUZ · SATURDAY NIGHT")


def scene_drum(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (250, 226, 168), (238, 196, 120))
    cx, top = (x0 + x1) / 2, y0 + 17
    # drum body
    poly(d, [(cx - 26, top), (cx + 26, top), (cx + 22, y1 - 15),
             (cx - 22, y1 - 15)], fill=(38, 92, 60))
    ell(d, (cx - 26, top - 5, cx + 26, top + 5), fill=(24, 64, 42))
    rect(d, (cx - 8, top - 2.4, cx + 8, top + 1.2), fill=(10, 30, 20))
    for i, c in enumerate(((255, 255, 255), (214, 48, 40), (246, 196, 60),
                           (52, 102, 196), (255, 255, 255))):
        mx = cx - 16 + i * 8
        ell(d, (mx - 3.4, y1 - 25, mx + 3.4, y1 - 18), fill=c,
            outline=(90, 70, 40), width=0.8)
    # marble dropping in
    ell(d, (cx - 4, y0 + 3, cx + 4, y0 + 11), fill=(214, 48, 40),
        outline=(90, 30, 30), width=0.8)
    line(d, [(cx, y0 + 11), (cx, top - 3)], fill=(120, 90, 50), width=1.2)
    lab = "Marbles into drums"
    lf = F(SANS_B, 10.5)
    text(d, (x0 + x1) / 2 - tw(d, lab, lf) / 2, y1 - 13, lab, lf,
         fill=(70, 50, 26))


def scene_f1(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (250, 196, 130), (240, 140, 84))
    track_y = y1 - 9
    rect(d, (x0, track_y, x1, y1), fill=(52, 50, 58))
    for i in range(9):
        rx = x0 + 8 + i * ((x1 - x0) / 9)
        rect(d, (rx, track_y + 3, rx + 16, track_y + 5),
             fill=(235, 235, 235))
    # grandstand dots
    rng = random.Random(23)
    for _ in range(46):
        gx = rng.uniform(x0 + 4, x1 - 4)
        gy = rng.uniform(y0 + 3, y0 + 11)
        ell(d, (gx, gy, gx + 2, gy + 2), fill=(120, 70, 60))
    # car, side profile
    cx, cy = x0 + (x1 - x0) * 0.16, track_y - 15
    L = (x1 - x0) * 0.68
    body = (176, 42, 30)
    poly(d, [(cx, cy + 11), (cx + L * 0.10, cy + 4), (cx + L * 0.34, cy + 3),
             (cx + L * 0.52, cy - 4), (cx + L * 0.66, cy + 3),
             (cx + L * 0.97, cy + 6), (cx + L, cy + 11)], fill=body)
    poly(d, [(cx + L * 0.40, cy + 3), (cx + L * 0.52, cy - 5),
             (cx + L * 0.60, cy + 3)], fill=(30, 30, 36))  # airbox/halo
    rect(d, (cx - 4, cy + 8, cx + 8, cy + 12), fill=(30, 30, 36))
    rect(d, (cx + L - 6, cy - 8, cx + L + 4, cy + 4), fill=(30, 30, 36))
    for wx in (cx + L * 0.14, cx + L * 0.84):
        ell(d, (wx - 8.5, cy + 5, wx + 8.5, cy + 22), fill=(16, 16, 20))
        ell(d, (wx - 3.8, cy + 10, wx + 3.8, cy + 17), fill=(210, 210, 210))


def scene_chess(img, d, box):
    x0, y0, x1, y1 = box
    rect(d, box, fill=(240, 230, 205))
    s = min(x1 - x0, y1 - y0) / 6
    ox, oy = x0 + ((x1 - x0) - 6 * s) / 2, y0 + ((y1 - y0) - 6 * s) / 2
    for r in range(6):
        for c in range(6):
            if (r + c) % 2:
                rect(d, (ox + c * s, oy + r * s, ox + (c + 1) * s,
                         oy + (r + 1) * s), fill=(150, 104, 62))
    pieces = {(0, 2): "♟", (1, 4): "♟", (2, 1): "♞", (3, 3): "♜",
              (4, 2): "♙", (5, 4): "♔", (5, 0): "♕", (2, 5): "♟"}
    f = F(SANS, s * 0.92)
    for (r, c), g in pieces.items():
        dark = g in "♟♞♜"
        px = (ox + c * s + s / 2) * S
        py = (oy + r * s + s / 2) * S
        if not dark:  # dark halo so white pieces read on light squares
            d.text((px + 1.4, py + 1.4), g, font=f, fill=(60, 48, 34),
                   anchor="mm")
        d.text((px, py), g, font=f,
               fill=(30, 24, 18) if dark else (252, 248, 240),
               anchor="mm")


def scene_derby(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (24, 34, 66), (40, 60, 110))
    for fx in (x0 + 8, x1 - 8):
        ell(d, (fx - 5, y0 + 3, fx + 5, y0 + 13), fill=(255, 246, 200))
        line(d, [(fx, y0 + 13), (fx, y0 + 26)], fill=(200, 200, 210),
             width=1.6)
    d.arc([v * S for v in (x0 - 6, y0 + 12, x1 + 6, y1 + 26)], 180, 360,
          fill=(210, 214, 224), width=int(3 * S))
    rng = random.Random(31)  # crowd dots under the stand arc
    for _ in range(38):
        gx = rng.uniform(x0 + 6, x1 - 6)
        gy = rng.uniform(y0 + 16, y1 - 24)
        ell(d, (gx, gy, gx + 2, gy + 2), fill=(200, 205, 225))
    rect(d, (x0 + 5, y1 - 20, x1 - 5, y1 - 4), fill=(44, 128, 62))
    ell(d, ((x0 + x1) / 2 - 7, y1 - 17, (x0 + x1) / 2 + 7, y1 - 7),
        outline=(240, 240, 240), width=1.2)
    bx, by = (x0 + x1) / 2, y1 - 12
    ell(d, (bx - 4.4, by - 4.4, bx + 4.4, by + 4.4), fill=(248, 248, 248),
        outline=(30, 30, 30), width=0.8)
    poly(d, [(bx - 1.8, by - 1.8), (bx + 1.8, by - 1.8), (bx + 2.6, by + 0.8),
             (bx, by + 2.2), (bx - 2.6, by + 0.8)], fill=(30, 30, 30))


def scene_dam(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (196, 216, 234), (150, 178, 205))
    wy = y0 + (y1 - y0) * 0.52
    rect(d, (x0, wy, x1, y1), fill=(70, 118, 168))
    poly(d, [(x0 + 4, wy + 4), (x1 - 4, wy + 4), (x1 - 10, y1 - 4),
             (x0 + 10, y1 - 4)], fill=(120, 118, 112))
    rect(d, (x0 + 4, wy, x1 - 4, wy + 4), fill=(70, 68, 64))
    fx, fy = (x0 + x1) / 2 + 8, wy - 2
    for r, c in ((9, (255, 140, 40)), (5.5, (255, 200, 90)),
                 (2.6, (255, 244, 200))):
        ell(d, (fx - r, fy - r, fx + r, fy + r), fill=c)
    line(d, [(fx, wy + 2), (fx - 3, wy + 10), (fx + 2, wy + 17),
             (fx - 2, y1 - 6)], fill=(40, 38, 34), width=1.6)
    for i in range(4):
        sx = fx - 10 + i * 6
        line(d, [(sx, wy + 6), (sx - 2, wy - 6 - i)], fill=(225, 240, 250),
             width=1.4)
    bx = x0 + 9
    rect(d, (bx, wy - 7, bx + 15, wy - 3), fill=(230, 230, 230))
    for i in range(3):
        rect(d, (bx + 1 + i * 5, wy - 7, bx + 3.4 + i * 5, wy - 3),
             fill=(200, 40, 30))


def scene_tunnel(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (90, 96, 110), (60, 62, 72))
    rect(d, (x0, y0 + 8, x1, y1), fill=(96, 92, 88))
    cx, base = (x0 + x1) / 2, y1 - 4
    d.pieslice([v * S for v in (cx - 20, base - 34, cx + 20, base + 6)],
               180, 360, fill=(12, 12, 16))
    rect(d, (cx - 20, base - 14, cx + 20, base), fill=(12, 12, 16))
    for fw, fh, c in ((20, 16, (232, 84, 20)), (13, 20, (250, 150, 40)),
                      (7, 14, (255, 220, 130))):
        poly(d, [(cx - fw / 2, base - 2), (cx, base - fh),
                 (cx + fw / 2, base - 2)], fill=c)
    for i in range(5):
        sx = cx + 6 + i * 5
        sy = max(y0 + 6, base - 26 - i * 4)
        r = 5 + i * 1.3
        ell(d, (sx - r, sy - r * 0.6, sx + r, sy + r * 0.6),
            fill=(58, 56, 62))
    rect(d, (cx - 9, base - 6, cx + 9, base - 1), fill=(20, 20, 26))
    rect(d, (cx - 6, base - 9, cx + 5, base - 6), fill=(20, 20, 26))


def scene_mine(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (244, 214, 164), (228, 178, 118))
    tones = ((196, 140, 84), (176, 118, 66), (156, 98, 54), (136, 80, 44))
    for i, t in enumerate(tones):
        inset = i * 6
        rect(d, (x0 + 4 + inset, y1 - 12 - i * 9, x1 - 4 - inset,
                 y1 - 3 - i * 9), fill=t)
    tx, ty = x0 + 10, y1 - 46
    rect(d, (tx, ty, tx + 16, ty + 7), fill=(52, 48, 44))
    rect(d, (tx + 12, ty - 4, tx + 17, ty), fill=(52, 48, 44))
    for wx in (tx + 4, tx + 13):
        ell(d, (wx - 2.6, ty + 6, wx + 2.6, ty + 11), fill=(20, 18, 16))
    for i in range(3):
        sx = x1 - 14 - i * 4
        sy = y0 + 8 + i * 3
        ell(d, (sx - 4, sy - 2.4, sx + 4, sy + 2.4), fill=(110, 96, 82))


def scene_stars13(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (16, 22, 48), (30, 38, 72))
    for i in range(3):
        rect(d, (x0, y1 - 12 + i * 4, x1, y1 - 10 + i * 4),
             fill=(150, 44, 44) if i % 2 == 0 else (220, 220, 220))
    pts = []
    for r, n in enumerate((5, 4, 4)):
        for i in range(n):
            pts.append((x0 + 10 + i * ((x1 - x0 - 20) / max(1, n - 1)),
                        y0 + 10 + r * 13))
    for cx, cy in pts:
        star = []
        for k in range(10):
            rad = math.radians(-90 + k * 36)
            rr = 5.2 if k % 2 == 0 else 2.2
            star.append((cx + rr * math.cos(rad), cy + rr * math.sin(rad)))
        poly(d, star, fill=(252, 214, 110))


def scene_doha(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (70, 60, 110), (238, 150, 90))
    base = y1 - 6
    rect(d, (x0, base, x1, y1), fill=(40, 44, 72))
    rng = random.Random(97)
    towers = ((6, 22), (14, 34), (24, 26), (34, 44), (46, 30), (56, 38))
    for off, th in towers:
        tx = x0 + off
        rect(d, (tx, base - th, tx + 7, base), fill=(26, 28, 52))
        for wy in range(int(base - th) + 3, int(base) - 2, 5):
            if rng.random() < 0.6:
                rect(d, (tx + 2, wy, tx + 4.4, wy + 2.4),
                     fill=(255, 210, 120))
    fx = x0 + 37.5
    ell(d, (fx - 2.6, base - 50, fx + 2.6, base - 44), fill=(255, 190, 80))


def scene_gaia(img, d, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (6, 8, 24), (14, 18, 44))
    rng = random.Random(2026)
    for _ in range(240):
        t = rng.random()
        bx = x0 + t * (x1 - x0)
        by = y1 - 6 - t * (y1 - y0 - 12) + rng.gauss(0, 5)
        by = min(max(by, y0 + 2), y1 - 2)
        r = rng.choice((0.7, 0.9, 1.2))
        ell(d, (bx - r, by - r, bx + r, by + r),
            fill=rng.choice(((230, 236, 255), (200, 214, 255),
                             (255, 240, 210))))
    for _ in range(40):
        bx, by = rng.uniform(x0, x1), rng.uniform(y0, y1)
        ell(d, (bx - 0.8, by - 0.8, bx + 0.8, by + 0.8),
            fill=(190, 200, 230))
    sx, sy = x0 + 12, y0 + 10
    rect(d, (sx - 2, sy - 2, sx + 2, sy + 2), fill=(230, 230, 230))
    rect(d, (sx - 8, sy - 1.2, sx - 3, sy + 1.2), fill=(90, 130, 200))
    rect(d, (sx + 3, sy - 1.2, sx + 8, sy + 1.2), fill=(90, 130, 200))


# ------------------------------------------------------------------- map
LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 44), (-74, 40),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 29), (-94, 29),
     (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16),
     (-83, 9), (-79, 9), (-77, 7), (-83, 15), (-90, 14), (-95, 16),
     (-102, 18), (-105, 20), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 42), (-124, 47), (-130, 54), (-135, 58),
     (-150, 60), (-158, 58), (-165, 60)],
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 82), (-50, 80),
     (-55, 72), (-53, 65)],
    [(-77, 7), (-72, 12), (-64, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-52, -33),
     (-58, -38), (-65, -41), (-67, -46), (-68, -50), (-68, -55),
     (-71, -54), (-73, -46), (-73, -37), (-71, -30), (-70, -20),
     (-70, -15), (-75, -10), (-79, -5), (-80, 1), (-77, 4)],
    [(-17, 15), (-16, 21), (-13, 27), (-9, 31), (-6, 35), (3, 37),
     (10, 37), (12, 34), (22, 33), (30, 31), (34, 27), (36, 22),
     (38, 18), (40, 15), (43, 12), (48, 11), (51, 10), (48, 5),
     (42, -2), (40, -8), (38, -15), (36, -20), (33, -26), (28, -33),
     (20, -35), (17, -32), (14, -25), (13, -18), (12, -12), (13, -6),
     (9, -1), (6, 4), (3, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
    [(44, -16), (49, -14), (50, -18), (47, -24), (45, -25), (44, -20)],
    [(-9, 37), (-9, 43), (-1, 44), (0, 46), (-4, 48), (0, 50), (3, 52),
     (7, 54), (8, 57), (12, 55), (18, 56), (21, 57), (24, 59), (28, 60),
     (30, 62), (28, 67), (24, 71), (30, 70), (40, 68), (50, 69), (60, 69),
     (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
     (130, 72), (140, 72), (150, 70), (160, 69), (170, 67), (178, 66),
     (170, 62), (162, 60), (157, 52), (150, 59), (142, 54), (141, 46),
     (135, 44), (130, 42), (127, 40), (122, 38), (120, 34), (122, 30),
     (118, 25), (110, 20), (108, 15), (105, 9), (103, 5), (100, 7),
     (98, 12), (95, 16), (92, 20), (88, 22), (85, 19), (80, 15), (77, 8),
     (72, 20), (68, 23), (66, 25), (61, 25), (57, 27), (59, 22),
     (55, 17), (52, 15), (45, 12), (43, 12), (42, 15), (40, 20), (38, 24),
     (36, 28), (34, 28), (36, 36), (30, 36), (27, 37), (22, 37), (19, 40),
     (15, 38), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36)],
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (139, 38), (136, 35), (132, 33)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (102, -4), (97, 2)],
    [(109, 1), (113, 4), (117, 6), (119, 2), (117, -2), (112, -3)],
    [(106, -6), (110, -7), (114, -8), (114, -9), (107, -8)],
    [(119, 0), (121, 1), (120, -2), (119, -1)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (136, -4), (132, -3)],
    [(114, -22), (113, -26), (115, -33), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (151, -24),
     (149, -20), (146, -19), (143, -15), (142, -11), (142, -14),
     (141, -17), (136, -15), (136, -12), (132, -11), (130, -12),
     (126, -14), (122, -17), (118, -20), (114, -22)],
    [(167, -45), (171, -42), (174, -39), (177, -37), (175, -40),
     (172, -43), (168, -46)],
]


def in_land(lon, lat):
    for poly_pts in LAND:
        inside = False
        n = len(poly_pts)
        for i in range(n):
            x1, y1 = poly_pts[i]
            x2, y2 = poly_pts[(i + 1) % n]
            if (y1 > lat) != (y2 > lat):
                xin = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
                if lon < xin:
                    inside = not inside
        if inside:
            return True
    return False


MARKERS = [  # (label, lon, lat, badge dx, badge dy)
    ("Gaza", 34.3, 31.5, -30, -16),
    ("Jerusalem", 35.4, 32.3, 14, -24),
    ("Hormuz", 56.4, 26.2, 22, -8),
    ("Doha", 51.5, 25.3, -6, 18),
    ("Abu Dhabi", 54.4, 24.4, 24, 14),
    ("Reko Diq", 62.0, 29.1, 18, -20),
    ("Banjul", -16.6, 13.5, -20, -6),
    ("Geneva", 6.1, 46.2, -22, -12),
    ("London", -0.1, 51.5, -24, 4),
    ("Kaniv", 31.5, 49.8, 16, -14),
    ("Fujian", 118.0, 26.0, 12, -10),
    ("Fort Hood", -97.8, 31.1, -18, -8),
]


def draw_map(img, d, box):
    x0, y0, x1, y1 = box
    rect(d, box, fill=(236, 240, 245), outline=LINE, width=1)
    mw, mh = x1 - x0, y1 - y0

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360 * mw,
                y0 + (78 - lat) / 140 * mh)

    step = 4.2
    gy = y0 + 3
    while gy < y1 - 2:
        gx = x0 + 3
        while gx < x1 - 2:
            lon = (gx - x0) / mw * 360 - 180
            lat = 78 - (gy - y0) / mh * 140
            if in_land(lon, lat):
                ell(d, (gx - 1.35, gy - 1.35, gx + 1.35, gy + 1.35),
                    fill=(105, 130, 165))
            gx += step
        gy += step
    for i, (label, lon, lat, dx, dy) in enumerate(MARKERS, 1):
        px, py = proj(lon, lat)
        bx = min(max(px + dx, x0 + 8), x1 - 8)
        by = min(max(py + dy, y0 + 8), y1 - 8)
        line(d, [(px, py), (bx, by)], fill=(150, 60, 50), width=0.9)
        ell(d, (px - 1.8, py - 1.8, px + 1.8, py + 1.8), fill=RED)
        ell(d, (bx - 7, by - 7, bx + 7, by + 7), fill=RED,
            outline=(255, 255, 255), width=1.1)
        d.text((bx * S, by * S), str(i),
               font=F(SANS_B, 9.5 if i < 10 else 7.5),
               fill=(255, 255, 255), anchor="mm")


# ---------------------------------------------------------------- layout
def kicker(d, x, y, s, color=RED):
    rect(d, (x, y + 2, x + 9, y + 11), fill=color)
    text(d, x + 14, y, s, F(SANS_B, 14.5), fill=color)


def main():
    img = Image.new("RGB", (W * S, H * S), CREAM)
    d = ImageDraw.Draw(img)
    M = 24
    R = W - M  # right edge 1000

    # ---- top strip + masthead
    text(d, M, 10, "WORLD NEWS FRONT PAGE", F(SANS_B, 12.5), fill=MUTED)
    s = "32 STORIES · AP · REUTERS · AFP · ESA · FIDE · FORMULA 1"
    text(d, R - tw(d, s, F(SANS_B, 12.5)), 10, s, F(SANS_B, 12.5),
         fill=MUTED)
    f, _ = fit(d, "SUNDAY 6 DECEMBER 2026", SERIF_B, 62, 940)
    w = tw(d, "SUNDAY 6 DECEMBER 2026", f)
    text(d, (W - w) / 2, 26, "SUNDAY 6 DECEMBER 2026", f)
    sub = "THE WORLD IN ONE DAY — MIDDAY EDITION"
    f2 = F(SANS_B, 24)
    w2 = tw(d, sub, f2) + 3.2 * len(sub)
    text(d, (W - w2) / 2, 92, sub, f2, fill=RED, tracking=3.2)
    dc = ("Date check: 6 December 2026 is a Sunday · Day 340 of 2026 · "
          "25 days left · Finland Independence Day · Saint Nicholas Day")
    f3, _ = fit(d, dc, SANS, 15, 960)
    text(d, (W - tw(d, dc, f3)) / 2, 122, dc, f3, fill=NAVY)
    line(d, [(M, 143), (R, 143)], fill=INK, width=2.2)
    line(d, [(M, 147), (R, 147)], fill=INK, width=0.8)

    # ---- lead (left) + Hormuz (right)
    LX, LW = M, 596
    RX, RW = 636, R - 636
    kicker(d, LX, 152, "MIDDLE EAST · WAR — SUNDAY")
    hf = F(SERIF_B, 45)
    text(d, LX, 165, "HAMAS CHIEF KILLED", hf)
    text(d, LX, 208, "IN GAZA", hf)
    sf = F(SERIF, 15.5)
    lines = wrap(d, "Israel says an overnight Gaza City strike killed "
                    "Nafez Sbeih, Hamas's military chief — the fifth "
                    "since 2023. Hamas has not confirmed.", sf, LW)
    for i, ln in enumerate(lines[:2]):
        text(d, LX, 256 + i * 18, ln, sf)
    scene_gaza(img, d, (LX, 294, LX + LW, 370))

    kicker(d, RX, 152, "ENERGY · SHIPPING — SUNDAY", color=NAVY)
    hf2, _ = fit(d, "HORMUZ TANKERS", BLACK, 38, RW)
    text(d, RX, 165, "HORMUZ TANKERS", hf2)
    text(d, RX, 203, "ABLAZE", hf2)
    scene_tanker(img, d, (RX, 240, RX + RW, 300))
    tf = F(SANS, 14.5)
    tlines = wrap(d, "IRGC: five tankers exploded Saturday night east "
                     "of Hormuz. UKMTO: four incidents off Fujairah, "
                     "three crew evacuated.", tf, RW)
    for i, ln in enumerate(tlines[:3]):
        text(d, RX, 304 + i * 17, ln, tf)
    nf, _ = fit(d, "Claim unverified · CENTCOM: mine-laying drone "
                   "destroyed", SANS_B, 12.5, RW)
    text(d, RX, 355, "Claim unverified · CENTCOM: mine-laying drone "
                     "destroyed", nf, fill=RED)

    # ---- Eisenkot strip
    EY = 376
    rect(d, (M, EY, R, EY + 56), fill=(253, 246, 226), outline=GOLD,
         width=1.4)
    rect(d, (M, EY, M + 6, EY + 56), fill=GOLD)
    text(d, M + 16, EY + 4, "EISENKOT'S MIDNIGHT DEADLINE",
         F(COND_B, 21))
    et = ("Gadi Eisenkot must tell President Herzog by midnight he can "
          "form a government: his Change bloc holds 47 of 120 seats and "
          "needs Arab (19) and/or UTJ (7) backing, or a 14-day "
          "extension. Confidence vote expected next week.")
    ef = F(SANS, 13)
    for i, ln in enumerate(wrap(d, et, ef, R - M - 32)[:2]):
        text(d, M + 16, EY + 27 + i * 15, ln, ef)

    # ---- Gambia + F1 row
    GY = 438
    GW = 488
    kicker(d, M, GY, "AFRICA · GAMBIA ELECTION — SUNDAY", color=NAVY)
    ghf, _ = fit(d, "BARROW NEARS THIRD TERM", COND_B, 30, 372)
    text(d, M, GY + 15, "BARROW NEARS THIRD TERM", ghf)
    gsf, _ = fit(d, "64.15% counted · 10:00 GMT · declaration expected "
                    "tonight", SANS_B, 13.5, 372)
    text(d, M, GY + 51, "64.15% counted · 10:00 GMT · declaration "
                        "expected tonight", gsf, fill=RED)
    bars = [("Barrow (NPP)", 49.90, NAVY), ("Darboe (UDP)", 27.94, RED),
            ("Gibba", 10.53, GOLD), ("Bensouda", 9.87, (90, 140, 90))]
    for i, (name, pct, col) in enumerate(bars):
        by = GY + 69 + i * 13
        text(d, M, by, name, F(SANS, 12))
        bx = M + 112
        bw = 250 * pct / 55
        rect(d, (bx, by + 1, bx + bw, by + 10.5), fill=col)
        text(d, bx + bw + 5, by, f"{pct:.1f}%", F(SANS_B, 12))
    scene_drum(img, d, (M + 396, GY + 40, M + GW, GY + 114))

    FX = 528
    FW = R - FX
    kicker(d, FX, GY, "SPORT · F1 FINALE — PREVIEW", color=NAVY)
    fhf, _ = fit(d, "HADJAR ON POLE", BLACK, 34, FW)
    text(d, FX, GY + 15, "HADJAR ON POLE", fhf)
    text(d, FX, GY + 51, "Pole 1:23.956 · Yas Marina · 13:00 UTC · "
                         "58 laps", F(SANS_B, 13.5), fill=RED)
    scene_f1(img, d, (FX, GY + 68, FX + FW, GY + 96))
    ftf = F(SANS, 12.5)
    flines = wrap(d, "Champion Antonelli (427 pts) starts 2nd · P3 "
                     "fight: Russell 282 · Hamilton 275 · Norris 274",
                  ftf, FW)
    for i, ln in enumerate(flines[:2]):
        text(d, FX, GY + 99 + i * 15, ln, ftf)

    # ---- scene cards, 4 x 2
    CY = 570
    cards = [
        (scene_chess, ["GUKESH MUST WIN", "TODAY"],
         "Sindarov leads 5.5–3.5 · Game 10, 14:00 UTC"),
        (scene_derby, ["DERBY SUNDAY", "IN ENGLAND"],
         "14:00 & 16:30 UTC · Chelsea won 3–0 Sat"),
        (scene_dam, ["KANIV DAM HIT;", "12 DEAD"],
         "25 cruise missiles · 123 drones, Sat"),
        (scene_tunnel, ["TUNNEL FIRE", "KILLS 26"],
         "Fujian · 58 vehicles trapped · 5 held"),
        (scene_mine, ["REKO DIQ", "ATTACK ENDS"],
         "8 hostages dead · 1,000+ evacuated"),
        (scene_stars13, ["FORT HOOD", "FIRING SQUAD"],
         "First US execution since 1961 · Sat"),
        (scene_doha, ["DOHA: 'NO MILITARY", "SOLUTION'"],
         "Araghchi: ready to talk · day 2"),
        (scene_gaia, ["GAIA MAPS", "2 BILLION STARS"],
         "ESA · half of 11-year survey out"),
    ]
    cw = (R - M - 24) / 4
    ch = 58
    for i, (scene, head, fact) in enumerate(cards):
        cx = M + (i % 4) * (cw + 8)
        cy = CY + (i // 4) * (ch + 7)
        rect(d, (cx, cy, cx + cw, cy + ch), fill=CARD, outline=LINE,
             width=1.1)
        scene(img, d, (cx + 3, cy + 3, cx + 61, cy + ch - 3))
        tx = cx + 67
        twd = cx + cw - tx - 6
        for j, hl in enumerate(head):
            f4, _ = fit(d, hl, COND_B, 20, twd)
            text(d, tx, cy + 3 + j * 21, hl, f4)
        f5, _ = fit(d, fact, SANS, 11, twd)
        text(d, tx, cy + ch - 14, fact, f5, fill=MUTED)

    # ---- map + legend
    MY = 699
    text(d, M, MY, "WHERE TODAY'S NEWS HAPPENED", F(SANS_B, 14), fill=NAVY)
    draw_map(img, d, (M, MY + 17, 648, MY + 76))
    lx = 664
    for i, (label, *_rest) in enumerate(MARKERS):
        col, row = i // 6, i % 6
        x = lx + col * 172
        y = MY + 19 + row * 12
        ell(d, (x, y, x + 12, y + 12), fill=RED)
        d.text(((x + 6) * S, (y + 6) * S), str(i + 1),
               font=F(SANS_B, 8.5 if i < 9 else 7), fill=(255, 255, 255),
               anchor="mm")
        text(d, x + 16, y - 1, label, F(SANS, 12))

    # ---- briefs, two columns
    BY = 782
    text(d, M, BY, "AROUND THE WORLD IN BRIEF", F(SANS_B, 15), fill=NAVY)
    briefs_a = [
        ("GAZA CAMPS", "floods hit 12 tent camps; 4,000+ displaced"),
        ("HOUTHIS", "threaten Riyadh tower and Aramco HQ"),
        ("LEBANON", "Aoun urges calm; 80+ soldiers hurt"),
        ("CHINA", "coast guard expels Japanese fishing boat"),
        ("ZELENSKYY", "Trump invited Putin to G20, not Ukraine"),
        ("CANADA", "women win CONCACAF title, beat Jamaica 3–1"),
        ("AUSTRALIA", "under-16 social ban hits 1.5M accounts"),
        ("CHANNEL", "three migrants die in two days off France"),
        ("SENEGAL", "president visits Bargny tragedy families"),
    ]
    briefs_b = [
        ("PAPUA", "62 dead, 11,111 displaced in floods"),
        ("ECUADOR", "floods, landslide: 1 dead, 3 missing"),
        ("NSW", "surfer killed in shark attack"),
        ("BILLIE HOLIDAY", "Trump grants posthumous pardon"),
        ("BARCELONA", "beat Celta 4–1, Raphinha scores twice"),
        ("MI6", "chief urges AI hotline with China"),
        ("US PAYROLLS", "November jobs fall by 6,000"),
        ("EUROPA CLIPPER", "spacecraft swings by Earth"),
    ]
    for col, briefs in enumerate((briefs_a, briefs_b)):
        bx = M + col * 496
        for i, (lead, rest) in enumerate(briefs):
            y = BY + 22 + i * 17
            size = 15
            while size > 10 and (tw(d, lead + " — ", F(SANS_B, size)) +
                                 tw(d, rest, F(SANS, size)) > 478):
                size -= 0.5
            w = text(d, bx, y, lead + " — ", F(SANS_B, size))
            text(d, bx + w, y, rest, F(SANS, size))

    # ---- numbers panel
    NY = 959
    text(d, M, NY, "THE DAY IN NUMBERS", F(SANS_B, 14), fill=NAVY)
    note = "32 stories · 6 continents · *Iranian claim, unverified"
    text(d, R - tw(d, note, F(SANS, 11)), NY + 2, note, F(SANS, 11),
         fill=MUTED)
    nums = [("5th", "Hamas chiefs killed"), ("5", "tankers ablaze*"),
            ("49.9%", "Barrow's share"), ("64%", "Gambia counted"),
            ("47", "Change bloc seats"), ("12", "dead in Ukraine"),
            ("26", "Fujian tunnel dead"), ("8", "Reko Diq hostages"),
            ("58", "laps at Yas Marina"), ("5.5–3.5", "chess score")]
    nw = (R - M) / 10
    for i, (num, lab) in enumerate(nums):
        x = M + i * nw
        rect(d, (x + 1, NY + 17, x + nw - 2, NY + 47), fill=CARD,
             outline=LINE, width=1)
        f6, _ = fit(d, num, BLACK, 17, nw - 10)
        text(d, x + (nw - tw(d, num, f6)) / 2, NY + 18, num, f6, fill=RED)
        f7, _ = fit(d, lab, SANS, 9.5, nw - 8)
        text(d, x + (nw - tw(d, lab, f7)) / 2, NY + 37, lab, f7,
             fill=MUTED)

    # ---- timeline strip
    TY = 1009
    rect(d, (M, TY, R, TY + 15), fill=NAVY)
    tl = ("TODAY (UTC) — 13:00 F1 start · 14:00 Chess G10 + Tyne–Wear "
          "derby · 16:30 N. London derby · TONIGHT: Eisenkot deadline, "
          "Gambia declaration")
    f8, _ = fit(d, tl, SANS_B, 12, R - M - 16)
    text(d, (W - tw(d, tl, f8)) / 2, TY + 2.5, tl, f8, fill=(255, 255, 255))

    out = img.resize((W, H), Image.LANCZOS)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "entry.png")
    out.save(path, format="PNG", optimize=False, compress_level=6)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
