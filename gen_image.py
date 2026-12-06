#!/usr/bin/env python3
"""Render the 6 December 2026 world-news front page (1024x1024 PNG).

Pure PIL drawing: masthead, Doha lead with a drawn Gulf scene, F1 finale
panel with a drawn car, a dot-grid world map with 12 numbered points, a
3x3 story-card grid, briefs, a numbers strip and a UTC timeline.
Deterministic: same pixels every run, PIL PNG carries no timestamp.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 242, 231)
INK = (26, 24, 22)
MUTED = (92, 86, 76)
RED = (176, 42, 32)
NAVY = (29, 58, 95)
GOLD = (178, 132, 38)
TEAL = (18, 110, 110)
PANEL = (240, 234, 220)
RULE = (60, 55, 48)

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/noto"]


def font(names, size):
    for name in names:
        for d in FONT_DIRS:
            path = os.path.join(d, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


SERIF_B = ["DejaVuSerif-Bold.ttf"]
SERIF = ["DejaVuSerif.ttf"]
SANS_B = ["NotoSans-CondensedBold.ttf", "DejaVuSans-Bold.ttf"]
SANS = ["NotoSans-Condensed.ttf", "NotoSans-Regular.ttf", "DejaVuSans.ttf"]
SANS_XB = ["NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"]


def tw(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w, max_lines=None):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and tw(draw, last + "…", fnt) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "…"
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def draw_brief(draw, x, y, title, rest, bold_f, reg_f, max_w, leading=14):
    """Draw 'TITLE — rest' with the title bold, wrapping across lines."""
    words = [("B", w) for w in (title + " —").split()] + [("R", w) for w in rest.split()]
    lines, cur, cur_w = [], [], 0.0
    space = tw(draw, " ", reg_f)
    for kind, word in words:
        fnt = bold_f if kind == "B" else reg_f
        ww = tw(draw, word, fnt)
        add = ww if not cur else space + ww
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(kind, word)], ww
        else:
            cur.append((kind, word))
            cur_w += add
    if cur:
        lines.append(cur)
    for line in lines[:2]:
        cx = x
        for kind, word in line:
            fnt = bold_f if kind == "B" else reg_f
            draw.text((cx, y), word, font=fnt, fill=INK)
            cx += tw(draw, word, fnt) + space
        y += leading
    return y


def fit_font(draw, text, names, size, max_w, min_size=14):
    while size > min_size:
        fnt = font(names, size)
        if tw(draw, text, fnt) <= max_w:
            return fnt
        size -= 2
    return font(names, min_size)


def kicker(draw, x, y, text, color=RED, size=14):
    fnt = font(SANS_B, size)
    draw.rectangle([x, y + 2, x + 8, y + size - 1], fill=color)
    draw.text((x + 13, y), text, font=fnt, fill=color)
    return y + size + 4


# ---------------------------------------------------------------- scenes

def draw_doha_scene(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # sky bands (dusk over the Gulf)
    bands = [(250, 214, 160), (244, 190, 130), (232, 160, 110), (196, 128, 96)]
    bh = h // len(bands)
    for i, c in enumerate(bands):
        draw.rectangle([x0, y0 + i * bh, x1, y0 + (i + 1) * bh + 1], fill=c)
    # sun disc low on the horizon
    sx, sy, sr = x0 + w * 0.78, y0 + h * 0.52, h * 0.20
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(252, 236, 180))
    # sea strip
    sea_y = y0 + h * 0.74
    draw.rectangle([x0, sea_y, x1, y1], fill=(38, 92, 120))
    for i in range(7):
        yy = sea_y + 4 + i * (h * 0.24 / 7)
        draw.line([x0 + 8 + (i % 3) * 14, yy, x0 + w * 0.42, yy], fill=(120, 180, 205), width=2)
    # Doha skyline silhouettes
    base = sea_y
    towers = [(0.04, 0.34, 0.05), (0.10, 0.52, 0.045), (0.16, 0.40, 0.06),
              (0.24, 0.62, 0.05), (0.31, 0.46, 0.055), (0.38, 0.70, 0.05),
              (0.45, 0.50, 0.06), (0.53, 0.58, 0.045)]
    for fx, fh, fw in towers:
        tx = x0 + w * fx
        draw.rectangle([tx, base - h * fh, tx + w * fw, base], fill=(40, 44, 62))
    # torch-like spire
    spx = x0 + w * 0.60
    draw.polygon([(spx, base), (spx + w * 0.035, base - h * 0.78),
                  (spx + w * 0.07, base)], fill=(40, 44, 62))
    draw.ellipse([spx + w * 0.028, base - h * 0.82, spx + w * 0.042, base - h * 0.74],
                 fill=(255, 190, 80))
    # jet silhouette crossing the sky
    jx, jy, js = x0 + w * 0.30, y0 + h * 0.20, w * 0.16
    jet = [(jx, jy), (jx + js * 0.55, jy + js * 0.10), (jx + js, jy + js * 0.16),
           (jx + js * 0.72, jy + js * 0.30), (jx + js * 0.86, jy + js * 0.52),
           (jx + js * 0.62, jy + js * 0.40), (jx + js * 0.30, jy + js * 0.42),
           (jx + js * 0.10, jy + js * 0.58), (jx + js * 0.16, jy + js * 0.34),
           (jx + js * 0.02, jy + js * 0.24)]
    draw.polygon(jet, fill=(30, 32, 48))
    # missile arc arcing from the right toward the skyline
    arc_box = [x0 + w * 0.34, y0 + h * 0.06, x1 - w * 0.02, y0 + h * 0.86]
    draw.arc(arc_box, start=200, end=320, fill=(120, 30, 24), width=3)
    mx, my = x0 + w * 0.965, y0 + h * 0.40
    draw.polygon([(mx, my), (mx - 12, my - 5), (mx - 12, my + 5)], fill=(120, 30, 24))
    # badge
    bf = font(SANS_B, 15)
    label = "DOHA · DAY 2"
    bw = tw(draw, label, bf) + 16
    draw.rectangle([x0 + 8, y0 + 8, x0 + 8 + bw, y0 + 32], fill=RED)
    draw.text((x0 + 16, y0 + 12), label, font=bf, fill=(255, 250, 240))


def draw_f1_scene(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # twilight sky
    bands = [(38, 44, 86), (70, 62, 110), (128, 84, 104), (196, 116, 84)]
    bh = (h * 0.62) / len(bands)
    for i, c in enumerate(bands):
        draw.rectangle([x0, y0 + i * bh, x1, y0 + (i + 1) * bh + 1], fill=c)
    # floodlight pylons
    for fx in (0.08, 0.88):
        px = x0 + w * fx
        draw.line([px, y0 + h * 0.62, px, y0 + h * 0.16], fill=(220, 220, 225), width=3)
        draw.rectangle([px - 9, y0 + h * 0.08, px + 9, y0 + h * 0.16], fill=(250, 246, 210))
    # track
    ty = y0 + h * 0.62
    draw.rectangle([x0, ty, x1, y1], fill=(52, 52, 58))
    draw.line([x0, ty + h * 0.16, x1, ty + h * 0.16], fill=(240, 240, 240), width=3)
    for i in range(6):
        rx = x0 + i * w / 6
        draw.rectangle([rx, ty + h * 0.30, rx + w / 12, ty + h * 0.38],
                       fill=RED if i % 2 == 0 else (240, 240, 240))
    # F1 car, side profile
    cy = ty + h * 0.20
    cx = x0 + w * 0.16
    cw = w * 0.68
    body = [(cx, cy), (cx + cw * 0.10, cy - h * 0.05), (cx + cw * 0.34, cy - h * 0.07),
            (cx + cw * 0.46, cy - h * 0.16), (cx + cw * 0.60, cy - h * 0.16),
            (cx + cw * 0.68, cy - h * 0.08), (cx + cw * 0.86, cy - h * 0.06),
            (cx + cw, cy), (cx + cw * 0.96, cy + h * 0.05), (cx + cw * 0.06, cy + h * 0.05)]
    draw.polygon(body, fill=(32, 84, 160))
    draw.polygon([(cx + cw * 0.44, cy - h * 0.16), (cx + cw * 0.56, cy - h * 0.24),
                  (cx + cw * 0.62, cy - h * 0.16)], fill=(20, 50, 96))  # airbox
    draw.arc([cx + cw * 0.40, cy - h * 0.20, cx + cw * 0.62, cy - h * 0.04],
             start=180, end=360, fill=(240, 240, 240), width=3)  # halo
    # rear wing + front wing
    draw.rectangle([cx - 4, cy - h * 0.20, cx + cw * 0.06, cy - h * 0.13], fill=(20, 50, 96))
    draw.line([cx + cw * 0.02, cy - h * 0.13, cx + cw * 0.08, cy], fill=(20, 50, 96), width=3)
    draw.rectangle([cx + cw * 0.92, cy + h * 0.02, cx + cw + 6, cy + h * 0.07], fill=(20, 50, 96))
    # wheels
    for fx in (0.16, 0.82):
        wx, wy, wr = cx + cw * fx, cy + h * 0.06, h * 0.085
        draw.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=(18, 18, 20))
        draw.ellipse([wx - wr * 0.45, wy - wr * 0.45, wx + wr * 0.45, wy + wr * 0.45],
                     fill=(200, 200, 205))
    # speed lines
    for i, fy in enumerate((0.02, 0.07, 0.12)):
        draw.line([x0 + 6, cy - h * fy, cx - 8 - i * 6, cy - h * fy], fill=(200, 210, 230), width=2)
    bf = font(SANS_B, 14)
    label = "YAS MARINA · 13:00 UTC"
    bw = tw(draw, label, bf) + 14
    draw.rectangle([x0 + 8, y0 + 8, x0 + 8 + bw, y0 + 30], fill=(20, 50, 96))
    draw.text((x0 + 15, y0 + 11), label, font=bf, fill=(255, 250, 240))


# ------------------------------------------------------------------- map

# Coarse continent shapes as (lon0, lat0, lon1, lat1) rectangles; a grid of
# dots inside any rectangle reads as a world map at small size.
LAND = [
    (-168, 66, -140, 71), (-140, 58, -125, 70), (-125, 48, -95, 62),
    (-125, 32, -110, 48), (-110, 25, -97, 48), (-97, 26, -82, 46),
    (-82, 26, -66, 44), (-100, 14, -86, 25), (-92, 7, -77, 18),
    (-77, 4, -60, 11), (-80, -12, -66, 4), (-70, -22, -52, -10),
    (-66, -35, -55, -22), (-72, -40, -62, -35), (-73, -50, -66, -40),
    (-58, 76, -22, 83), (-46, 60, -30, 70),
    (-17, 15, -6, 27), (-10, 27, 10, 34), (10, 31, 32, 34),
    (-17, 4, 8, 15), (8, -2, 24, 8), (24, -6, 38, 6), (36, -12, 42, 4),
    (12, -18, 28, -6), (24, -27, 34, -18), (16, -35, 28, -27),
    (44, -26, 51, -12),
    (-10, 36, -2, 44), (-2, 43, 8, 49), (0, 49, 14, 55), (5, 55, 18, 58),
    (12, 54, 24, 59), (18, 58, 30, 66), (22, 66, 32, 70), (8, 58, 22, 63),
    (14, 45, 24, 52), (24, 46, 34, 52), (30, 50, 45, 58), (40, 54, 60, 62),
    (34, 40, 46, 48), (44, 38, 54, 44), (36, 28, 44, 38), (44, 24, 56, 32),
    (54, 24, 60, 30), (56, 32, 66, 40), (60, 40, 78, 48), (66, 46, 86, 56),
    (78, 52, 100, 62), (100, 56, 128, 66), (128, 60, 158, 68), (158, 62, 180, 68),
    (66, 22, 78, 34), (78, 20, 90, 28), (72, 8, 80, 20), (90, 22, 98, 28),
    (92, 10, 100, 22), (100, 2, 108, 8), (100, 24, 114, 34), (114, 28, 124, 38),
    (108, 18, 122, 28), (122, 38, 132, 46), (128, 34, 140, 42), (140, 36, 146, 44),
    (95, -2, 108, 4), (108, -4, 122, 2), (122, -8, 140, -2), (140, -8, 150, -2),
    (112, -22, 130, -12), (130, -26, 146, -14), (114, -34, 130, -26),
    (130, -36, 146, -28), (146, -38, 150, -30), (166, -46, 178, -34),
    (-22, 63, -14, 66), (-6, 50, 0, 54), (-4, 53, 2, 59),
]

POINTS = [
    ("★", "Doha — lead", 25.3, 51.5), ("1", "Abu Dhabi", 24.4, 54.6),
    ("2", "Banjul", 13.4, -16.6), ("3", "Geneva", 46.2, 6.1),
    ("4", "London", 51.5, -0.1), ("5", "Fort Hood", 31.1, -97.7),
    ("6", "Fujian", 27.3, 120.2), ("7", "Reko Diq", 29.1, 62.2),
    ("8", "Kyiv", 50.4, 30.5), ("9", "Riyadh", 24.6, 46.7),
    ("10", "Hormuz", 26.5, 56.5), ("11", "Papua", -4.1, 138.9),
]


def project(lat, lon, box):
    x0, y0, x1, y1 = box
    px = x0 + (lon + 180) / 360 * (x1 - x0)
    py = y0 + (75 - lat) / 130 * (y1 - y0)
    return px, py


# Display offsets (px) that fan the crowded Europe/Gulf badges apart so
# every number stays readable on its own; a short leader line ties each
# shifted badge back to a small dot at its true map position.
BADGE_OFFSETS = {
    "★": (16, -22), "1": (16, 26), "3": (0, 24), "4": (-20, -6),
    "7": (46, 16), "8": (2, -4), "9": (-30, 22), "10": (44, -18),
}


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(233, 238, 240), outline=RULE, width=1)
    step = 6
    yy = y0 + 4
    while yy < y1 - 3:
        xx = x0 + 4
        while xx < x1 - 3:
            lon = (xx - x0) / (x1 - x0) * 360 - 180
            lat = 75 - (yy - y0) / (y1 - y0) * 130
            if any(a <= lon <= c and b <= lat <= d for a, b, c, d in LAND):
                draw.ellipse([xx - 1.6, yy - 1.6, xx + 1.6, yy + 1.6], fill=(120, 140, 150))
            xx += step
        yy += step
    # leader lines and true-position dots first, badges on top
    placed = []
    for num, _name, lat, lon in POINTS:
        px, py = project(lat, lon, box)
        dx, dy = BADGE_OFFSETS.get(num, (0, 0))
        r = 14
        bx = min(max(px + dx, x0 + r + 2), x1 - r - 2)
        by = min(max(py + dy, y0 + r + 2), y1 - r - 2)
        placed.append((num, px, py, bx, by, r))
        if dx or dy:
            draw.line([px, py, bx, by], fill=RED, width=2)
            draw.ellipse([px - 4, py - 4, px + 4, py + 4],
                         fill=(255, 250, 240), outline=RED, width=2)
    nf = font(SANS_B, 17)
    for num, _px, _py, bx, by, r in placed:
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                     outline=(255, 250, 240), width=2)
        if num == "★":
            star = []
            for k in range(10):
                ang = -math.pi / 2 + k * math.pi / 5
                rad = r * 0.62 if k % 2 == 0 else r * 0.26
                star.append((bx + rad * math.cos(ang), by + rad * math.sin(ang)))
            draw.polygon(star, fill=(255, 250, 240))
        else:
            draw.text((bx - tw(draw, num, nf) / 2, by - 8), num, font=nf,
                      fill=(255, 250, 240))


# ------------------------------------------------------------------ icons

def draw_icon(draw, kind, cx, cy, s):
    """Tiny pictograms, roughly s px across, centred on (cx, cy)."""
    if kind == "drum":
        draw.rectangle([cx - s * 0.32, cy - s * 0.05, cx + s * 0.32, cy + s * 0.42], fill=NAVY)
        draw.ellipse([cx - s * 0.32, cy - s * 0.18, cx + s * 0.32, cy + s * 0.08], fill=(70, 100, 140))
        for dx, dy in ((-0.16, -0.34), (0.05, -0.42), (0.2, -0.3)):
            draw.ellipse([cx + s * dx - 3, cy + s * dy - 3, cx + s * dx + 3, cy + s * dy + 3], fill=RED)
    elif kind == "chess":
        cell = s / 4
        for r in range(4):
            for c in range(4):
                col = (40, 40, 44) if (r + c) % 2 else (240, 238, 230)
                draw.rectangle([cx - s / 2 + c * cell, cy - s / 2 + r * cell,
                                cx - s / 2 + (c + 1) * cell, cy - s / 2 + (r + 1) * cell], fill=col)
        draw.ellipse([cx - 4, cy - s * 0.34, cx + 4, cy - s * 0.14], fill=RED)
    elif kind == "ball":
        draw.ellipse([cx - s * 0.36, cy - s * 0.36, cx + s * 0.36, cy + s * 0.36],
                     fill=(245, 245, 242), outline=INK, width=2)
        draw.polygon([(cx, cy - s * 0.14), (cx + s * 0.13, cy - s * 0.04),
                      (cx + s * 0.08, cy + s * 0.12), (cx - s * 0.08, cy + s * 0.12),
                      (cx - s * 0.13, cy - s * 0.04)], fill=INK)
    elif kind == "stars":
        for i in range(13):
            a = i * (2 * math.pi / 13)
            sx, sy = cx + math.cos(a) * s * 0.34, cy + math.sin(a) * s * 0.34
            draw.ellipse([sx - 2.4, sy - 2.4, sx + 2.4, sy + 2.4], fill=GOLD)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=NAVY)
    elif kind == "tunnel":
        draw.rectangle([cx - s * 0.42, cy - s * 0.05, cx + s * 0.42, cy + s * 0.42], fill=(70, 70, 76))
        draw.pieslice([cx - s * 0.30, cy - s * 0.42, cx + s * 0.30, cy + s * 0.20],
                      start=180, end=360, fill=(20, 20, 24))
        draw.rectangle([cx - s * 0.30, cy - s * 0.12, cx + s * 0.30, cy + s * 0.42], fill=(20, 20, 24))
        draw.polygon([(cx - 3, cy + s * 0.05), (cx + 4, cy - s * 0.16), (cx + 6, cy + s * 0.05)],
                     fill=(240, 140, 40))
    elif kind == "mine":
        draw.polygon([(cx - s * 0.44, cy + s * 0.38), (cx - s * 0.10, cy - s * 0.30),
                      (cx + s * 0.08, cy - s * 0.05), (cx + s * 0.24, cy - s * 0.36),
                      (cx + s * 0.44, cy + s * 0.38)], fill=(120, 96, 70))
        draw.line([cx - s * 0.2, cy + s * 0.1, cx + s * 0.05, cy - s * 0.28], fill=GOLD, width=3)
    elif kind == "drones":
        for dx, dy in ((-0.3, -0.25), (0.0, -0.38), (0.3, -0.2), (-0.15, 0.0), (0.18, 0.05)):
            px, py = cx + s * dx, cy + s * dy
            draw.line([px - 5, py, px + 5, py], fill=RED, width=2)
            draw.line([px, py - 5, px, py + 5], fill=RED, width=2)
        draw.rectangle([cx - s * 0.4, cy + s * 0.22, cx + s * 0.4, cy + s * 0.42], fill=NAVY)
    elif kind == "missile":
        draw.arc([cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45],
                 start=200, end=330, fill=RED, width=3)
        draw.polygon([(cx + s * 0.38, cy - s * 0.05), (cx + s * 0.24, cy - s * 0.14),
                      (cx + s * 0.26, cy + s * 0.04)], fill=RED)
        draw.ellipse([cx - s * 0.42, cy + s * 0.2, cx - s * 0.22, cy + s * 0.4], fill=NAVY)
    elif kind == "jet":
        js = s * 0.9
        jx, jy = cx - js / 2, cy - js * 0.1
        draw.polygon([(jx, jy), (jx + js * 0.55, jy + js * 0.08), (jx + js, jy + js * 0.14),
                      (jx + js * 0.7, jy + js * 0.28), (jx + js * 0.84, jy + js * 0.5),
                      (jx + js * 0.6, jy + js * 0.38), (jx + js * 0.28, jy + js * 0.4),
                      (jx + js * 0.1, jy + js * 0.56), (jx + js * 0.16, jy + js * 0.32),
                      (jx + js * 0.02, jy + js * 0.22)], fill=NAVY)
        draw.line([jx, jy + js * 0.62, jx + js * 0.5, jy + js * 0.62], fill=(120, 170, 200), width=3)


# ---------------------------------------------------------------- content

CARDS = [
    ("AFRICA", "SUN", "GAMBIA COUNTS MARBLES",
     "Result tonight: Barrow seeks a third term; 1.15M voted with marbles in drums.", "drum"),
    ("SPORT · CHESS", "SUN 14:00", "GUKESH MUST WIN TODAY",
     "Game 10, Geneva: Sindarov leads 5.5–3.5; the champion has White.", "chess"),
    ("SPORT · FOOTBALL", "SUN", "DERBY SUNDAY IN ENGLAND",
     "Tottenham–Arsenal 16:30 UTC; Newcastle–Sunderland 14:00. Sat: Chelsea 3–0 Liverpool.", "ball"),
    ("AMERICAS · JUSTICE", "SAT", "FORT HOOD FIRING SQUAD",
     "First US military execution since 1961; Hasan killed 13 in 2009.", "stars"),
    ("ASIA · DISASTER", "SAT", "TUNNEL FIRE KILLS 26",
     "Fujian expressway inferno: 58 vehicles trapped; five detained.", "tunnel"),
    ("ASIA · SECURITY", "SAT", "REKO DIQ ATTACK ENDS",
     "8 hostages killed, incl. Australian & South African; 1,000+ evacuated.", "mine"),
    ("EUROPE · WAR", "SAT", "KYIV UNDER BARRAGE",
     "123 drones, 25 cruise missiles; MI6 chief: 600,000+ Russian troops killed.", "drones"),
    ("MIDDLE EAST", "SAT", "MISSILE AT RIYADH DOWNED",
     "Saudi coalition intercepts Houthi strike; Farasan pier hit.", "missile"),
    ("MIDDLE EAST", "FRI", "F-16 DOWN IN HORMUZ",
     "US pilot rescued off Oman; Tehran taunts Washington.", "jet"),
]

BRIEFS = [
    ("WALTZ TO PRESS SECRETARY", "UN envoy Mike Waltz named White House press secretary from Jan 1"),
    ("BOLTON JAILED 6 MONTHS", "ex-Trump adviser sentenced over classified material"),
    ("MANGIONE PLEA", "lawyers ask no more than 25 years for healthcare CEO killing"),
    ("MI6: AI 'CATASTROPHIC RISK'", "spy chief urges leaders to act now"),
    ("LAGARDE TO LEAD WEF", "Christine Lagarde elected World Economic Forum chair"),
    ("US LOSES 6,000 JOBS", "November payrolls fall unexpectedly"),
    ("PAPUA: 62 DEAD", "11,111 displaced after unrest and floods"),
    ("TUNISIA BOAT: 23 DEAD", "migrant boat sinks off coast"),
    ("LEAFLETS OVER HAVANA", "Cuba condemns plane dropping 'freedom' leaflets"),
    ("GREECE TAX SITE DOWN", "cyber-attack takes tax portal offline"),
    ("CHINA MISSILE TEST", "satellite-based interception test reported"),
    ("HENNA JOINS UNESCO LIST", "India's 17th intangible heritage entry"),
    ("MODI AT DGP CONFERENCE", "police chiefs meet in Tirupati"),
    ("BALI: $194B PIPELINE", "Indonesia pitches investment at New Asia Forum"),
    ("SAROV BLAST: 5 DEAD", "explosion at Russian nuclear research centre"),
    ("STARLINK CLEARED IN INDIA", "meets security requirements, firm says"),
    ("EL NIÑO +3.6°C", "strongest Pacific warming on record into 2027"),
    ("SPACEX BOOSTER LANDED", "Falcon 9 flight Saturday; booster recovered"),
]

NUMBERS = [
    ("26", "Fujian tunnel dead"), ("8", "Reko Diq hostages"),
    ("58", "laps at Yas Marina"), ("5.5–3.5", "chess score, Geneva"),
    ("1.15M", "Gambia voters"), ("600,000", "MI6 war-dead claim"),
    ("2.4 km", "Jikeng tunnel"), ("13", "Fort Hood victims"),
    ("123", "drones over Kyiv"), ("$194B", "Bali pipeline"),
]


def render(path):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 16
    right = W - M
    d.rectangle([6, 6, W - 7, H - 7], outline=RULE, width=2)

    # ---- masthead
    y = 10
    top = font(SANS_B, 13)
    left_txt = "WORLD NEWS FRONT PAGE"
    right_txt = "29 STORIES · AP · REUTERS · AFP · FIDE · FORMULA 1"
    d.text((M, y), left_txt, font=top, fill=MUTED)
    d.text((right - tw(d, right_txt, top), y), right_txt, font=top, fill=MUTED)
    y += 18
    title = "SUNDAY 6 DECEMBER 2026"
    tf = fit_font(d, title, SERIF_B, 50, right - M)
    d.text(((W - tw(d, title, tf)) / 2, y), title, font=tf, fill=INK)
    y += 50
    sub = "T H E   W O R L D   I N   O N E   D A Y"
    sf = font(SANS_B, 23)
    d.text(((W - tw(d, sub, sf)) / 2, y), sub, font=sf, fill=RED)
    y += 26
    check = ("Date check: 6 December 2026 is a Sunday · Day 340 of 2026 · "
             "25 days left in the year · Finland's Independence Day · Saint Nicholas Day")
    cf = fit_font(d, check, SANS, 16, right - M, min_size=11)
    d.text(((W - tw(d, check, cf)) / 2, y), check, font=cf, fill=NAVY)
    y += 18
    d.line([M, y, right, y], fill=RULE, width=3)
    d.line([M, y + 5, right, y + 5], fill=RULE, width=1)
    y += 10

    # ---- lead + F1 row
    lead_w = 612
    f1_x = M + lead_w + 12
    f1_w = right - f1_x
    row_top = y
    yy = kicker(d, M, y, "MIDDLE EAST · WAR & DIPLOMACY — SUN")
    hf = fit_font(d, "NO MILITARY SOLUTION", SERIF_B, 42, lead_w)
    d.text((M, yy), "NO MILITARY SOLUTION", font=hf, fill=INK)
    yy += 44
    bf = font(SANS, 18)
    yy = draw_lines(d, M, yy, wrap(d, "Iran at Doha: ready to talk, warns the Gulf could "
                                    "spiral — US seeks an exit from the war.", bf, lead_w, 2),
                    bf, INK, 20)
    yy += 2
    sf2 = font(SANS, 14)
    yy = draw_lines(d, M, yy, wrap(d, "Doha Forum, day 2: Foreign Minister Abbas Araghchi "
                                    "says Iran will negotiate without preconditions but does "
                                    "not trust Washington — “at any moment things can go out "
                                    "of control.” Vice-President Vance met Qatari and Emirati "
                                    "officials on Thursday to revive talks.", sf2, lead_w, 2),
                    sf2, MUTED, 15)
    scene_h = 46
    draw_doha_scene(d, (M, yy + 4, M + lead_w, yy + 4 + scene_h))
    lead_bottom = yy + 4 + scene_h

    yy = kicker(d, f1_x, y, "SPORT · F1 FINALE — SUN 13:00 UTC", color=NAVY)
    f1h = font(SANS_B, 27)
    yy = draw_lines(d, f1_x, yy, wrap(d, "HADJAR ON POLE FOR THE FINALE", f1h, f1_w, 2),
                    f1h, INK, 27)
    bf = font(SANS, 15)
    yy = draw_lines(d, f1_x, yy + 2, wrap(d, "Abu Dhabi, round 23 of 23, 58 laps. Champion "
                                            "Kimi Antonelli (427 pts) starts 2nd. P3 fight: "
                                            "Russell 282 · Hamilton 275 · Norris 274.",
                                          bf, f1_w, 3), bf, INK, 16)
    sf2 = font(SANS, 13)
    yy = draw_lines(d, f1_x, yy + 1, wrap(d, "Hadjar's first pole: 1:23.956 at Yas Marina.",
                                          sf2, f1_w, 1), sf2, MUTED, 14)
    draw_f1_scene(d, (f1_x, yy + 4, right, yy + 4 + scene_h))
    y = max(lead_bottom, yy + 4 + scene_h) + 8
    d.line([M, y, right, y], fill=RULE, width=1)
    y += 7

    # ---- map strip
    mh = font(SANS_B, 16)
    d.text((M, y), "WHERE TODAY'S NEWS HAPPENED", font=mh, fill=NAVY)
    y += 16
    map_box = (M, y, M + 648, y + 116)
    draw_map(d, map_box)
    leg_x = M + 660
    leg_w = right - leg_x
    lf = font(SANS, 13)
    col_w = leg_w / 2
    for i, (num, name, _la, _lo) in enumerate(POINTS):
        cx = leg_x + (i % 2) * col_w
        cy = y + (i // 2) * 18
        r = 9
        d.ellipse([cx, cy + 1, cx + 2 * r, cy + 1 + 2 * r], fill=RED)
        nf = font(SANS_B, 12)
        if num == "★":
            star = []
            for k in range(10):
                ang = -math.pi / 2 + k * math.pi / 5
                rad = r * 0.62 if k % 2 == 0 else r * 0.26
                star.append((cx + r + rad * math.cos(ang), cy + 1 + r + rad * math.sin(ang)))
            d.polygon(star, fill=(255, 250, 240))
        else:
            d.text((cx + r - tw(d, num, nf) / 2, cy + 3), num, font=nf, fill=(255, 250, 240))
        d.text((cx + 23, cy + 3), name, font=lf, fill=INK)
    y += 116 + 6
    d.line([M, y, right, y], fill=RULE, width=1)
    y += 7

    # ---- 3x3 cards
    gap = 6
    card_w = (right - M - 2 * gap) / 3
    card_h = 76
    for idx, (region, day, head, subline, icon) in enumerate(CARDS):
        cx = M + (idx % 3) * (card_w + gap)
        cy = y + (idx // 3) * (card_h + gap)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=PANEL, outline=RULE, width=1)
        tx = cx + 40
        tw_ = card_w - 47
        kf = font(SANS_B, 12)
        d.text((tx, cy + 4), region, font=kf, fill=RED)
        d.text((cx + card_w - 6 - tw(d, day, kf), cy + 4), day, font=kf, fill=NAVY)
        hf2 = font(SANS_B, 21)
        hy = draw_lines(d, tx, cy + 18, wrap(d, head, hf2, tw_, 2), hf2, INK, 22)
        sf3 = font(SANS, 13)
        room = int((cy + card_h - 3 - (hy + 1)) // 13)
        draw_lines(d, tx, hy + 1, wrap(d, subline, sf3, tw_, max(1, room)), sf3, MUTED, 13)
        draw_icon(d, icon, cx + 20, cy + card_h / 2, 32)
    y += 3 * card_h + 2 * gap + 4
    d.line([M, y, right, y], fill=RULE, width=1)
    y += 7

    # ---- briefs
    bh = font(SANS_B, 16)
    d.text((M, y), "AROUND THE WORLD IN BRIEF", font=bh, fill=NAVY)
    y += 15
    col_w = (right - M - 2 * 12) / 3
    per_col = 6
    row_h = 22
    tbf = font(SANS_B, 12)
    brf = font(SANS, 12)
    for i, (t, rest) in enumerate(BRIEFS):
        cx = M + (i // per_col) * (col_w + 12)
        cy = y + (i % per_col) * row_h
        draw_brief(d, cx, cy, t, rest, tbf, brf, col_w, leading=12)
    y += per_col * row_h + 6
    d.line([M, y, right, y], fill=RULE, width=1)
    y += 7

    # ---- numbers panel
    nh = font(SANS_B, 16)
    d.text((M, y), "THE DAY IN NUMBERS", font=nh, fill=NAVY)
    y += 15
    cell_w = (right - M) / 10
    cell_h = 43
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + i * cell_w
        cy = y
        d.rectangle([cx, cy, cx + cell_w - 3, cy + cell_h], fill=(255, 252, 246),
                    outline=RULE, width=1)
        nf2 = fit_font(d, num, SANS_XB, 21, cell_w - 10, min_size=11)
        d.text((cx + (cell_w - 3 - tw(d, num, nf2)) / 2, cy + 3), num, font=nf2, fill=RED)
        lf2 = font(SANS, 11)
        lines = wrap(d, label, lf2, cell_w - 8, 2)
        ly = cy + 23
        for line in lines:
            d.text((cx + (cell_w - 3 - tw(d, line, lf2)) / 2, ly), line, font=lf2, fill=MUTED)
            ly += 11
    y += cell_h + 6

    # ---- today strip + footer, anchored to the page foot so the footer
    # line always sits clear of the border with a safe bottom margin
    strip_h = 28
    strip_y = H - 66
    d.rectangle([M, strip_y, right, strip_y + strip_h], fill=NAVY)
    tf2 = font(SANS_B, 15)
    strip = ("TODAY IN UTC — 13:00 F1 Abu Dhabi start · 14:00 Chess Game 10 + "
             "Newcastle–Sunderland · 16:30 Tottenham–Arsenal · Tonight: Gambia result")
    tf2 = fit_font(d, strip, SANS_B, 15, right - M - 16, min_size=10)
    d.text(((W - tw(d, strip, tf2)) / 2, strip_y + 6), strip, font=tf2, fill=(255, 250, 240))
    foot = ("AMERICAS · AFRICA · EUROPE · MIDDLE EAST · ASIA · PACIFIC · SPORT · CLIMATE"
            " — 29 stories from Sunday 6 December 2026")
    ff = fit_font(d, foot, SANS_B, 13, right - M, min_size=9)
    d.text(((W - tw(d, foot, ff)) / 2, H - 32), foot, font=ff, fill=MUTED)

    img.save(path, format="PNG")
    return path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = render(os.path.join(here, "entry.png"))
    print("wrote", out, os.path.getsize(out), "bytes")
