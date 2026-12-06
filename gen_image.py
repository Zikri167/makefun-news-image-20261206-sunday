#!/usr/bin/env python3
"""Render the Sunday 6 December 2026 world-news front page (1024x1024 PNG).

Pure PIL, fully deterministic: fixed layout arithmetic only, no random
numbers, no clock, no network. Every drawing is built from PIL shapes.
Running this file writes entry.png beside it.
"""
import glob
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 242, 231)
PAPER = (255, 253, 247)
NAVY = (20, 33, 61)
RED = (179, 35, 27)
INK = (26, 24, 22)
MUTED = (92, 86, 76)
LINE = (216, 207, 186)
GOLD = (196, 122, 18)
SKY = (205, 224, 238)
SEA = (140, 185, 214)
SAND = (238, 226, 196)
GREEN = (23, 114, 69)
BLUE = (31, 95, 166)
PURPLE = (122, 46, 143)
SLATE = (74, 101, 114)

CHIP_COLORS = {
    "CONFIRMED": GREEN,
    "COUNTING": BLUE,
    "DEADLINE": PURPLE,
    "CLAIM": GOLD,
    "REPORTED": SLATE,
    "TODAY": RED,
    "OFFICIAL": NAVY,
}


def find_font(filename):
    hits = sorted(glob.glob("/usr/share/fonts/**/" + filename, recursive=True))
    if not hits:
        raise FileNotFoundError(filename)
    return hits[0]


FONT_FILES = {
    "serif_b": find_font("DejaVuSerif-Bold.ttf"),
    "serif": find_font("DejaVuSerif.ttf"),
    "cond": find_font("NotoSans-Condensed.ttf"),
    "cond_b": find_font("NotoSans-CondensedBold.ttf"),
    "cond_sb": find_font("NotoSans-CondensedSemiBold.ttf"),
    "sans_b": find_font("DejaVuSans-Bold.ttf"),
}

_cache = {}


def F(kind, size):
    key = (kind, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONT_FILES[kind], size)
    return _cache[key]


def tw(d, text, font):
    return d.textlength(text, font=font)


def wrap(d, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(d, x, y, text, font, fill, max_w, lh, max_lines=None):
    lines = wrap(d, text, font, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=font, fill=fill)
    return y + len(lines) * lh


def centered(d, cx, y, text, font, fill):
    d.text((cx - tw(d, text, font) / 2, y), text, font=font, fill=fill)


def chip(d, x_right, y, label):
    font = F("cond_b", 10)
    w = tw(d, label, font) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], 4,
                        fill=CHIP_COLORS.get(label, NAVY))
    d.text((x_right - w + 6, y + 2), label, font=font, fill=(255, 255, 255))
    return w


def number_badge(d, cx, cy, n, r=13):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    font = F("cond_b", 13 if n < 10 else 11)
    s = str(n)
    d.text((cx - tw(d, s, font) / 2, cy - 8), s, font=font, fill=(255, 255, 255))


def card_box(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 7, fill=PAPER, outline=LINE, width=1)


# ---------------------------------------------------------------- scenes
def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 58))
    d.ellipse([x + w - 34, y + 6, x + w - 16, y + 24], fill=(240, 236, 210))
    heights = [0.55, 0.8, 0.45, 0.7, 0.5, 0.85, 0.6]
    bw = w / 7
    for i, hf in enumerate(heights):
        bx = x + i * bw + 2
        top = y + h - hf * h
        d.rectangle([bx, top, bx + bw - 4, y + h], fill=(10, 13, 28))
        for r in range(3):
            for c in range(2):
                if (i * 7 + r * 3 + c) % 3 != 0:
                    wx = bx + 4 + c * (bw - 12) / 2
                    wy = top + 5 + r * 9
                    if wy < y + h - 5:
                        d.rectangle([wx, wy, wx + 3, wy + 4], fill=(250, 205, 110))
    cx, cy = x + w * 0.52, y + h * 0.38
    d.ellipse([cx - 26, cy - 16, cx + 26, cy + 16], fill=(214, 92, 24))
    star = []
    for k in range(16):
        ang = k * math.pi / 8
        rad = 30 if k % 2 == 0 else 13
        star.append((cx + rad * math.cos(ang), cy + rad * 0.62 * math.sin(ang)))
    d.polygon(star, fill=(245, 150, 40))
    d.ellipse([cx - 8, cy - 6, cx + 8, cy + 6], fill=(255, 225, 150))
    d.line([cx, cy, cx - 30, y + 4], fill=(255, 190, 90), width=3)


def scene_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 226))
    dx, dy, dw, dh = x + 14, y + 8, 74, h - 26
    d.rounded_rectangle([dx, dy, dx + dw, dy + dh], 5, fill=(250, 248, 240),
                        outline=NAVY, width=2)
    d.rectangle([dx + 8, dy + 3, dx + dw - 8, dy + 8], fill=NAVY)
    marble_cols = [RED, BLUE, GOLD, GREEN, PURPLE, (40, 40, 40)]
    for r in range(3):
        for c in range(4):
            mx = dx + 12 + c * 16
            my = dy + dh - 12 - r * 13
            d.ellipse([mx, my, mx + 11, my + 11], fill=marble_cols[(r * 4 + c) % 6])
    bx = x + 100
    d.text((bx, y + 8), "BARROW 39.8%", font=F("cond_b", 11), fill=NAVY)
    d.rectangle([bx, y + 22, bx + w - 112, y + 31], fill=(220, 220, 214))
    d.rectangle([bx, y + 22, bx + (w - 112) * 0.398 / 0.5, y + 31], fill=RED)
    d.text((bx, y + 34), "DARBOE 34.2%", font=F("cond_b", 11), fill=NAVY)
    d.rectangle([bx, y + 48, bx + w - 112, y + 57], fill=(220, 220, 214))
    d.rectangle([bx, y + 48, bx + (w - 112) * 0.342 / 0.5, y + 57], fill=BLUE)
    d.text((bx, y + 60), "44 of 53 areas", font=F("cond", 11), fill=MUTED)


def scene_israel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    px, pw = x + 12, 96
    d.polygon([(px, y + 16), (px + pw / 2, y + 5), (px + pw, y + 16)], fill=NAVY)
    d.rectangle([px, y + 16, px + pw, y + 21], fill=NAVY)
    for i in range(5):
        cxp = px + 8 + i * (pw - 16) / 4
        d.rectangle([cxp - 3, y + 23, cxp + 3, y + h - 12], fill=(120, 110, 88))
    d.rectangle([px, y + h - 12, px + pw, y + h - 7], fill=NAVY)
    bx = x + 120
    d.text((bx, y + 6), "YASHAR 27", font=F("cond_b", 11), fill=NAVY)
    d.rectangle([bx, y + 19, bx + 62, y + 27], fill=BLUE)
    d.text((bx, y + 30), "LIKUD 27", font=F("cond_b", 11), fill=NAVY)
    d.rectangle([bx, y + 43, bx + 62, y + 51], fill=RED)
    d.text((bx, y + 54), "needs 61", font=F("cond", 11), fill=MUTED)
    cx, cy, r = x + w - 22, y + 18, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=NAVY, width=2)
    d.line([cx, cy, cx, cy - r + 3], fill=RED, width=2)
    d.line([cx, cy, cx + 6, cy - 4], fill=NAVY, width=2)


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 214, 170))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=SEA)
    hy = y + h * 0.52
    d.polygon([(x + 16, hy), (x + w - 18, hy), (x + w - 34, hy + 15),
               (x + 32, hy + 15)], fill=(52, 58, 70))
    d.rectangle([x + 30, hy - 9, x + 62, hy], fill=(90, 98, 112))
    d.rectangle([x + w - 52, hy - 14, x + w - 30, hy], fill=(90, 98, 112))
    for fx, fh in [(x + 78, 26), (x + 104, 34), (x + 130, 22)]:
        d.polygon([(fx, hy - 2), (fx + 7, hy - fh), (fx + 14, hy - 2)],
                  fill=(232, 96, 20))
        d.polygon([(fx + 4, hy - 2), (fx + 7, hy - fh * 0.55), (fx + 10, hy - 2)],
                  fill=(252, 190, 60))
        d.ellipse([fx - 2, hy - fh - 10, fx + 16, hy - fh + 2], fill=(110, 105, 100))
    for i in range(4):
        wy = y + h - 8 - i * 5
        d.arc([x + 10 + i * 40, wy - 6, x + 44 + i * 40, wy + 6], 180, 360,
              fill=(255, 255, 255), width=2)


def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    d.rectangle([x, y + h - 9, x + w, y + h], fill=(70, 74, 84))
    cy = y + h - 16
    d.polygon([(x + 18, cy), (x + 52, cy - 4), (x + 74, cy - 11), (x + 96, cy - 11),
               (x + 112, cy - 4), (x + w - 52, cy - 3), (x + w - 40, cy)],
              fill=RED)
    d.rectangle([x + w - 46, cy - 16, x + w - 34, cy - 3], fill=NAVY)
    d.rectangle([x + 12, cy - 3, x + 30, cy], fill=NAVY)
    d.ellipse([x + 78, cy - 15, x + 94, cy - 6], fill=NAVY)
    for wx in (x + 34, x + w - 62):
        d.ellipse([wx - 8, cy - 8, wx + 8, cy + 8], fill=(18, 18, 20))
        d.ellipse([wx - 3, cy - 3, wx + 3, cy + 3], fill=(200, 200, 200))
    fx = x + w - 26
    d.line([fx, y + 4, fx, y + h - 8], fill=NAVY, width=2)
    for r in range(3):
        for c in range(3):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + 1 + c * 6, y + 4 + r * 6, fx + 7 + c * 6, y + 10 + r * 6],
                        fill=col)


def scene_vatican(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    cx = x + w / 2
    dome_r = min(34, h * 0.66)
    base = y + h - 3
    d.pieslice([cx - dome_r, y + 1, cx + dome_r, y + 1 + dome_r * 1.5], 180, 360,
               fill=(96, 140, 130))
    d.rectangle([cx - dome_r, y + 1 + dome_r * 0.72, cx + dome_r, y + 1 + dome_r * 0.95],
                fill=(96, 140, 130))
    d.rectangle([cx - 3, y, cx + 3, y + 5], fill=(70, 110, 100))
    facade_top = y + 1 + dome_r * 0.95
    d.rectangle([cx - 46, facade_top, cx + 46, base], fill=(232, 222, 198))
    d.rectangle([cx - 46, facade_top, cx + 46, facade_top + 3], fill=(150, 138, 108))
    for i in range(5):
        px = cx - 38 + i * 19
        d.rectangle([px - 2, facade_top + 4, px + 2, base - 2], fill=(150, 138, 108))


def scene_shark(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.polygon([(x + w * 0.45, y + h * 0.55), (x + w * 0.58, y + h * 0.18),
               (x + w * 0.66, y + h * 0.55)], fill=(70, 90, 105))
    for r in range(3):
        wy = y + 10 + r * 11
        for i in range(5):
            d.arc([x + 8 + i * (w - 20) / 5, wy - 7, x + 38 + i * (w - 20) / 5, wy + 7],
                  180, 360, fill=(255, 255, 255), width=2)
    d.ellipse([x + 18, y + h - 12, x + 74, y + h - 6], fill=(250, 200, 80))


def scene_hoop(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 210))
    bx = x + w / 2 - 26
    d.rectangle([bx, y + 4, bx + 52, y + 26], fill=(255, 255, 255), outline=NAVY, width=2)
    d.rectangle([bx + 17, y + 12, bx + 35, y + 24], outline=RED, width=2)
    d.ellipse([bx + 14, y + 24, bx + 38, y + 31], outline=RED, width=3)
    for i in range(4):
        d.line([bx + 16 + i * 6, y + 30, bx + 20 + i * 4, y + 40], fill=(120, 120, 120), width=1)
    d.ellipse([x + 20, y + h - 22, x + 44, y + h + 2], fill=(225, 110, 30), outline=(120, 60, 10))
    d.arc([x + 20, y + h - 22, x + 44, y + h + 2], 0, 360, fill=(120, 60, 10))


def scene_chess(d, x, y, w, h):
    s = min(w, h) / 4
    ox, oy = x + (w - 4 * s) / 2, y + (h - 4 * s) / 2
    for r in range(4):
        for c in range(4):
            col = (240, 230, 205) if (r + c) % 2 == 0 else (90, 70, 50)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s], fill=col)
    d.ellipse([ox + s * 0.3, oy + s * 0.2, ox + s * 0.7, oy + s * 0.6], fill=(20, 20, 20))
    d.polygon([(ox + s * 0.25, oy + s * 0.95), (ox + s * 0.75, oy + s * 0.95),
               (ox + s * 0.6, oy + s * 0.55), (ox + s * 0.4, oy + s * 0.55)], fill=(20, 20, 20))
    d.ellipse([ox + s * 2.3, oy + s * 2.2, ox + s * 2.7, oy + s * 2.6], fill=(255, 255, 255),
              outline=(20, 20, 20))
    d.polygon([(ox + s * 2.25, oy + s * 2.95), (ox + s * 2.75, oy + s * 2.95),
               (ox + s * 2.6, oy + s * 2.55), (ox + s * 2.4, oy + s * 2.55)],
              fill=(255, 255, 255), outline=(20, 20, 20))


def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(205, 220, 232))
    hx, hy = x + w * 0.3, y + 4
    d.polygon([(hx - 4, hy + 12), (hx + 18, hy), (hx + 40, hy + 12)], fill=RED)
    d.rectangle([hx, hy + 12, hx + 36, hy + 28], fill=(250, 246, 235))
    d.rectangle([hx + 14, hy + 18, hx + 22, hy + 28], fill=NAVY)
    d.rectangle([x, y + h - 9, x + w, y + h], fill=(90, 150, 200))
    for i in range(4):
        d.arc([x + 6 + i * (w - 12) / 4, y + h - 13, x + 34 + i * (w - 12) / 4, y + h - 3],
              180, 360, fill=(255, 255, 255), width=2)


def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 234, 220))
    bx, by = x + w * 0.32, y + h * 0.42
    d.rectangle([bx, by, bx + w * 0.36, y + h - 4], fill=BLUE)
    d.rectangle([bx + 6, by + 4, bx + w * 0.36 - 6, by + 8], fill=(15, 30, 55))
    d.rectangle([bx + w * 0.12, y + 3, bx + w * 0.24, by + 5], fill=(255, 255, 255),
                outline=(140, 140, 140))
    d.line([bx + w * 0.15, y + 9, bx + w * 0.21, y + 15], fill=RED, width=2)
    d.line([bx + w * 0.21, y + 9, bx + w * 0.15, y + 15], fill=RED, width=2)


def scene_mountain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    d.polygon([(x + 4, y + h), (x + w * 0.38, y + 6), (x + w * 0.7, y + h)], fill=(110, 120, 135))
    d.polygon([(x + w * 0.38, y + 6), (x + w * 0.31, y + 14), (x + w * 0.38, y + 12),
               (x + w * 0.45, y + 14)], fill=(255, 255, 255))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.72, y + 12), (x + w - 4, y + h)],
              fill=(90, 105, 125))
    d.polygon([(x + w * 0.72, y + 12), (x + w * 0.66, y + 19), (x + w * 0.72, y + 17),
               (x + w * 0.78, y + 19)], fill=(255, 255, 255))


def scene_cannon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.6], fill=(215, 230, 242))
    d.rectangle([x, y + h * 0.6, x + w, y + h], fill=SEA)
    hy = y + h * 0.58
    d.polygon([(x + 6, hy), (x + w * 0.42, hy), (x + w * 0.36, hy + 9), (x + 12, hy + 9)],
              fill=(70, 78, 92))
    d.rectangle([x + 14, hy - 8, x + 30, hy], fill=(100, 108, 122))
    d.polygon([(x + w * 0.58, hy), (x + w - 6, hy), (x + w - 12, hy + 9),
               (x + w * 0.64, hy + 9)], fill=(150, 60, 50))
    d.rectangle([x + w * 0.66, hy - 7, x + w * 0.66 + 14, hy], fill=(110, 50, 42))
    for i in range(9):
        t = i / 8
        px = x + w * 0.42 + t * w * 0.2
        py = hy - 8 - math.sin(t * math.pi) * 10
        d.ellipse([px, py, px + 3, py + 3], fill=(90, 160, 220))


def scene_heat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 236, 196))
    cx, cy = x + w * 0.3, y + h * 0.42
    for k in range(8):
        ang = k * math.pi / 4
        d.line([cx + 11 * math.cos(ang), cy + 11 * math.sin(ang),
                cx + 16 * math.cos(ang), cy + 16 * math.sin(ang)], fill=(232, 150, 20), width=2)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(248, 180, 40))
    tx = x + w * 0.68
    d.rounded_rectangle([tx - 4, y + 3, tx + 4, y + h - 10], 4, fill=(255, 255, 255),
                        outline=NAVY, width=1)
    d.rectangle([tx - 2, y + 8, tx + 2, y + h - 8], fill=RED)
    d.ellipse([tx - 7, y + h - 13, tx + 7, y + h + 1], fill=RED, outline=NAVY)


SCENES = {
    "gaza": scene_gaza, "gambia": scene_gambia, "israel": scene_israel,
    "hormuz": scene_hormuz, "f1": scene_f1, "vatican": scene_vatican,
    "shark": scene_shark, "hoop": scene_hoop, "chess": scene_chess,
    "flood": scene_flood, "ballot": scene_ballot, "mountain": scene_mountain,
    "cannon": scene_cannon, "heat": scene_heat,
}

LEAD = [
    (1, "gaza", "GAZA · ISRAELI STRIKE", "Israel kills Hamas's military chief",
     "Overnight Gaza City strike kills Nafez Sbeih, the fifth Hamas military chief killed since 2023; 4 killed, 9 wounded.",
     "Tests the US-brokered ceasefire.", "AP · Al Jazeera", "CONFIRMED"),
    (2, "gambia", "THE GAMBIA · ELECTION COUNT", "Barrow leads as marbles are counted",
     "44 of 53 areas by 14:19 GMT: Barrow 242,317 (39.8%), Darboe 208,438 (34.2%); declaration due tonight.",
     "A third term within reach.", "IEC · The Standard", "COUNTING"),
    (3, "israel", "ISRAEL · POLITICS", "Eisenkot's midnight deadline",
     "He must show President Herzog a government by 23:59 or seek 14 more days; bloc holds 48 of 61 seats needed; Yashar level with Likud 27–27.",
     "Could end Netanyahu's long rule.", "Reuters · Al Jazeera", "DEADLINE"),
    (4, "hormuz", "STRAIT OF HORMUZ · ENERGY", "Iran claims five tankers ablaze",
     "IRGC says ships caught fire on 'unauthorised routes'; UKMTO logged four incidents off Fujairah; claim unverified.",
     "A fifth of world oil transits Hormuz.", "IRGC via AP", "CLAIM"),
]

SECOND = [
    (5, "f1", "FORMULA 1 · ABU DHABI", "Verstappen wins the finale",
     "Passes Piastri late; Piastri 2nd, champion Antonelli 3rd, Hadjar 8th.", "Reuters", "CONFIRMED"),
    (6, "vatican", "VATICAN · POPE LEO", "Pope condemns attacks on Ukraine's civilians",
     "At Sunday Angelus he urged an end to war and aid for flooded Gaza.", "Reuters", "REPORTED"),
    (7, "shark", "AUSTRALIA · SHARK ATTACK", "Surfer, 22, killed off NSW",
     "Phillip Davies dies at Narooma; beaches shut.", "AAP", "CONFIRMED"),
    (8, "hoop", "NBA CUP · BOSTON", "Celtics beat Pistons 117–103",
     "Boston reach Cup semi-finals; Tatum scores 27.", "Sportradar", "CONFIRMED"),
]

THIRD = [
    (9, "chess", "CHESS · GENEVA", "Game 10: Gukesh must win",
     "Sindarov leads 5.5–3.5; champion has White.", "FIDE", "TODAY"),
    (10, "flood", "AZORES · FLOODS", "Floods sweep São Miguel streets",
     "102 incidents, 13 hurt, 23 homeless.", "Al Jazeera", "CONFIRMED"),
    (11, "ballot", "NORTHERN CYPRUS · VOTE", "227,642 vote in twin polls",
     "50-seat parliament + councils elected.", "Anadolu", "TODAY"),
    (12, "mountain", "INDIA · LADAKH", "Congress leads first council count",
     "58 of 100 seats declared; turnout 71.85%.", "Times of India", "COUNTING"),
    (13, "cannon", "SOUTH CHINA SEA", "US rebukes China over water-cannon clash",
     "BRP Teresa Magbanua cannoned at 80 yards.", "Reuters", "REPORTED"),
    (14, "heat", "AUSTRALIA · HEAT", "Inland bakes above 40°C",
     "Extreme fire danger; cool change Monday.", "BoM", "OFFICIAL"),
]

BRIEFS = [
    "Ukraine drones hit missile-fuel plant, Redkino — Kyiv Ind.",
    "Saudi coalition downs 3 Houthi drones, Riyadh — Arab News",
    "Wall Street starts 23-hour trading tonight — Reuters",
    "Doha Forum closes: 6,750 delegates, 126 nations — QNA",
    "India: seven states ratify women's quota — Times of India",
    "Venezuela: Machado convoy attacked, none hurt — Reports",
    "US calls China space-weapon test 'brazen' — Official",
    "Beirut: Hezbollah backers protest weapons case — Reports",
    "NSA: AI models found encryption flaws — Confirmed",
    "Modi in Ottawa: India trade deal 'close' — Reported",
    "Georgia beats Texas for SEC title — NYT",
    "Japan M4.6 quake off Amami, 05:28 JST — USGS",
    "Iran lets women ride motorbikes, licensed — Anadolu",
    "Ecuador floods: 1 dead, 3 missing, El Niño grows — Wires",
    "Finland marks Independence Day, 109 years — Yle",
    "EU: Russian attacks may be war crimes — EU",
    "France halves tourist visas for Russians — Wires",
    "Snooker UK final: Trump v Wu Yize, York — BBC",
    "North London derby: Spurs host Arsenal 16:30 — Reports",
    "Indonesia M5.6 quake deep off East Java — USGS",
    "Senegal president visits Bargny families — Reports",
    "Australia: 15,000 mark Bondi memorial — AFP",
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-55, 47), (-65, 44), (-70, 42), (-74, 40), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-97, 22), (-94, 18),
     (-87, 15), (-83, 9), (-79, 9), (-83, 15), (-87, 21), (-90, 21), (-97, 16),
     (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46),
     (-130, 54), (-150, 60), (-165, 60)],
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -39), (-65, -41),
     (-67, -46), (-69, -52), (-71, -54), (-74, -50), (-73, -44), (-72, -37),
     (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    [(-17, 15), (-10, 5), (0, 5), (8, 4), (13, -1), (12, -6), (13, -12), (14, -18),
     (16, -28), (19, -34), (26, -34), (31, -29), (35, -24), (35, -18), (40, -12),
     (40, -5), (48, -1), (51, 10), (43, 12), (40, 15), (38, 20), (35, 24), (32, 31),
     (22, 33), (10, 34), (0, 36), (-6, 35), (-10, 31), (-16, 24), (-17, 20)],
    [(-9, 43), (-2, 49), (0, 51), (5, 53), (8, 55), (8, 57), (18, 56), (21, 60),
     (25, 60), (30, 60), (28, 66), (40, 64), (50, 68), (68, 69), (90, 75),
     (110, 74), (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (158, 52),
     (142, 50), (140, 40), (129, 33), (122, 30), (121, 25), (110, 20), (108, 12),
     (103, 6), (100, 8), (98, 15), (92, 16), (89, 22), (86, 20), (80, 15), (77, 8),
     (72, 20), (66, 25), (61, 25), (57, 27), (52, 26), (50, 29), (48, 30), (44, 29),
     (43, 12), (40, 15), (35, 28), (34, 31), (36, 36), (27, 37), (23, 36), (19, 40),
     (12, 44), (7, 44), (3, 43), (0, 39), (-2, 37), (-9, 37), (-9, 43)],
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42),
     (139, 38), (136, 35), (132, 33)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (141, -13), (142, -17), (140, -18), (136, -15), (135, -12),
     (132, -11), (126, -14), (122, -17), (117, -20), (113, -22)],
]

PINS = [  # number, lon, lat, badge dx, badge dy
    (1, 34.3, 31.5, -20, 16), (2, -15.5, 13.4, 0, 0), (3, 35.0, 31.8, 18, 10),
    (4, 56.5, 26.5, 18, -14), (5, 54.4, 24.4, 14, 16), (6, 12.45, 41.9, -16, -14),
    (7, 150.1, -36.2, 0, 0), (8, -71.0, 42.36, 0, 0), (9, 6.14, 46.2, 16, -14),
    (10, -25.7, 37.8, -14, 8), (11, 33.4, 35.2, -20, -14), (12, 77.5, 34.15, 6, -16),
    (13, 117.7, 15.1, 0, 0), (14, 133.0, -24.0, -12, -8),
]


def lead_card(d, x, y, w, h, item):
    n, scene, kicker, head, summary, why, source, tag = item
    card_box(d, x, y, w, h)
    SCENES[scene](d, x + 6, y + 6, w - 12, 92)
    number_badge(d, x + 18, y + 18, n)
    ix, iw = x + 9, w - 18
    d.text((ix, y + 103), kicker, font=F("cond_b", 11), fill=RED)
    yy = draw_wrap(d, ix, y + 117, head, F("serif_b", 17), NAVY, iw, 20, 3)
    yy = draw_wrap(d, ix, max(yy + 2, y + 159), summary, F("cond", 13), INK, iw, 16, 4)
    wy = y + h - 54
    d.line([ix, wy - 6, ix + iw, wy - 6], fill=LINE, width=1)
    d.rectangle([ix, wy, ix + 3, wy + 30], fill=RED)
    draw_wrap(d, ix + 8, wy, "WHY IT MATTERS: " + why, F("cond_sb", 12), NAVY, iw - 8, 14, 2)
    d.text((ix, y + h - 19), source, font=F("cond", 11), fill=MUTED)
    chip(d, x + w - 8, y + h - 20, tag)


def second_card(d, x, y, w, h, item):
    n, scene, kicker, head, summary, source, tag = item
    card_box(d, x, y, w, h)
    SCENES[scene](d, x + 6, y + 5, w - 12, 36)
    number_badge(d, x + 16, y + 15, n, r=11)
    ix, iw = x + 9, w - 18
    d.text((ix, y + 45), kicker, font=F("cond_b", 11), fill=RED)
    yy = draw_wrap(d, ix, y + 58, head, F("serif_b", 14), NAVY, iw, 16, 2)
    draw_wrap(d, ix, max(yy + 1, y + 92), summary, F("cond", 12), INK, iw, 14, 2)
    d.text((ix, y + h - 18), source, font=F("cond", 11), fill=MUTED)
    chip(d, x + w - 8, y + h - 19, tag)


def third_card(d, x, y, w, h, item):
    n, scene, kicker, head, summary, source, tag = item
    card_box(d, x, y, w, h)
    SCENES[scene](d, x + 5, y + 4, w - 10, 26)
    number_badge(d, x + 14, y + 13, n, r=10)
    ix, iw = x + 7, w - 14
    d.text((ix, y + 33), kicker, font=F("cond_b", 10), fill=RED)
    yy = draw_wrap(d, ix, y + 45, head, F("serif_b", 12), NAVY, iw, 13, 3)
    draw_wrap(d, ix, max(yy + 1, y + 84), summary, F("cond", 11), INK, iw, 13, 2)
    d.text((ix, y + h - 17), source, font=F("cond", 10), fill=MUTED)
    chip(d, x + w - 6, y + h - 18, tag)


def draw_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 7, fill=(222, 235, 244), outline=LINE)
    d.text((x + 10, y + 6), "WHERE SUNDAY HAPPENED — pins 1–14",
           font=F("cond_b", 12), fill=NAVY)
    mx, my, mw, mh = x + 8, y + 24, w - 16, h - 32

    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (78 - lat) / 133 * mh)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(196, 205, 178),
                  outline=(140, 150, 125))
    for n, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=RED, width=1)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=RED, outline=(255, 255, 255), width=1)
        font = F("cond_b", 11)
        s = str(n)
        d.text((bx - tw(d, s, font) / 2, by - 7), s, font=font, fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 12
    CW = W - 2 * M

    # 1. top navy band
    d.rectangle([0, 0, W, 42], fill=NAVY)
    d.text((M, 13), "THE WORLD IN ONE DAY · EVERY STORY DATED SUNDAY 6 DECEMBER 2026",
           font=F("cond_b", 13), fill=(255, 255, 255))
    badge = "36 DATED STORIES"
    bf = F("cond_b", 13)
    bw = tw(d, badge, bf) + 18
    d.rounded_rectangle([W - M - bw, 5, W - M, 24], 4, fill=RED)
    d.text((W - M - bw + 9, 8), badge, font=bf, fill=(255, 255, 255))
    sub = "EVENING EDITION · 6 CONTINENTS"
    d.text((W - M - tw(d, sub, F("cond_b", 11)), 27), sub,
           font=F("cond_b", 11), fill=(200, 212, 232))

    # 2. masthead
    centered(d, W / 2, 46, "Sunday 6 December 2026", F("serif_b", 40), NAVY)
    centered(d, W / 2, 90,
             "Hamas chief killed in Gaza · Barrow leads Gambia count · Eisenkot's midnight deadline · Verstappen wins Abu Dhabi finale",
             F("cond_sb", 13), INK)
    d.line([M, 108, W - M, 108], fill=NAVY, width=2)

    # 3. UTC strip
    d.rectangle([M, 112, W - M, 146], fill=RED)
    d.text((M + 8, 116), "SUNDAY IN UTC", font=F("cond_b", 12), fill=(255, 225, 150))
    d.text((M + 8, 130), "00:01 Hormuz claim · 05:28 Japan quake · 07:40 NSW shark attack · 08:27 Gambia first areas",
           font=F("cond", 12), fill=(255, 255, 255))
    right = "12:00 Pope's Angelus · 13:00 F1 finale · 14:00 Chess Game 10 · 21:59 Eisenkot deadline"
    d.text((W - M - 8 - tw(d, right, F("cond", 12)), 130), right,
           font=F("cond", 12), fill=(255, 255, 255))

    # 4. numbers strip
    numbers = [
        ("4 killed, 9 wounded", "GAZA STRIKE"),
        ("39.8% Barrow share", "44 OF 53 AREAS"),
        ("48 of 61 seats", "EISENKOT NEEDS 61"),
        ("5* tankers ablaze", "IRAN CLAIM · HORMUZ"),
        ("117–103 Celtics", "BEAT PISTONS · NBA CUP"),
        ("5.5–3.5 Sindarov", "LEADS GUKESH · CHESS"),
    ]
    ny, nh = 150, 42
    cell_w = CW / 6
    d.rectangle([M, ny, W - M, ny + nh], fill=PAPER, outline=LINE)
    for i, (big, small) in enumerate(numbers):
        cx = M + i * cell_w
        if i:
            d.line([cx, ny + 5, cx, ny + nh - 5], fill=LINE, width=1)
        centered(d, cx + cell_w / 2, ny + 5, big, F("cond_b", 15), NAVY)
        centered(d, cx + cell_w / 2, ny + 24, small, F("cond_b", 10), RED)

    # 5. lead row
    lead_y, lead_h = 196, 284
    gap = 6
    card_w = (CW - 3 * gap) / 4
    for i, item in enumerate(LEAD):
        lead_card(d, M + i * (card_w + gap), lead_y, card_w, lead_h, item)

    # 6. second row
    sec_y, sec_h = 486, 138
    for i, item in enumerate(SECOND):
        second_card(d, M + i * (card_w + gap), sec_y, card_w, sec_h, item)

    # 7. third row
    thi_y, thi_h = 630, 136
    mini_w = (CW - 5 * gap) / 6
    for i, item in enumerate(THIRD):
        third_card(d, M + i * (mini_w + gap), thi_y, mini_w, thi_h, item)

    # 8. bottom band: map + briefs
    bot_y, bot_h = 772, 168
    map_w = 348
    draw_map(d, M, bot_y, map_w, bot_h)
    px = M + map_w + gap
    pw = W - M - px
    d.rounded_rectangle([px, bot_y, px + pw, bot_y + bot_h], 7, fill=PAPER, outline=LINE)
    d.text((px + 10, bot_y + 6), "ALSO ON SUNDAY 6 DECEMBER", font=F("cond_b", 13), fill=NAVY)
    d.text((px + pw - 10 - tw(d, "briefs 15–36", F("cond", 11)), bot_y + 8),
           "briefs 15–36", font=F("cond", 11), fill=MUTED)
    col_w = (pw - 24) / 2
    for i, brief in enumerate(BRIEFS):
        col, row = divmod(i, 11)
        bx = px + 10 + col * (col_w + 4)
        by = bot_y + 26 + row * 13
        num = str(15 + i)
        d.text((bx, by), num, font=F("cond_b", 11), fill=RED)
        d.text((bx + 20, by), brief, font=F("cond", 11), fill=INK)

    # 9. date check
    dy = 946
    d.rounded_rectangle([M, dy, W - M, dy + 44], 5, fill=(246, 215, 168), outline=(205, 160, 95))
    draw_wrap(d, M + 10, dy + 5,
              "DATE CHECK — Compiled Sunday evening from reports filed 6 December 2026 (UTC). "
              "Left out as other days': Kyiv missiles kill 12 (Sat) · Fujian tunnel fire, 26 dead (Fri) · "
              "Reko Diq mine attack (Sat) · Fort Hood execution (Sat) · Chelsea 3–0 Liverpool (Sat). "
              "*Hormuz claim unverified.",
              F("cond_sb", 11), (58, 40, 18), CW - 20, 13, 3)

    # 10. legend
    centered(d, W / 2, 996,
             "CONFIRMED = two or more wires · REPORTED = one named outlet · CLAIM = one side, unverified · COUNTING / DEADLINE / TODAY = live on Sunday.",
             F("cond", 11), NAVY)
    centered(d, W / 2, 1010,
             "All drawings original, made in code — not photographs. · 36 stories, every one dated Sunday 6 December 2026.",
             F("cond", 11), MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()
