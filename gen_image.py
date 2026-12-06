#!/usr/bin/env python3
"""Render the Sunday 6 December 2026 world-news front page (1024x1024).

Dense newspaper front page built only from the facts in the v3 spec /
midday research notes. Deterministic: fixed seed, sorted font search,
no timestamps in the PNG. Run: python3 gen_image.py -> entry.png
"""
import glob
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 18
CW = W - 2 * MARGIN  # 988

CREAM = (247, 240, 221)
PAPER = (252, 248, 236)
INK = (26, 23, 16)
RED = (176, 42, 30)
NAVY = (29, 58, 95)
TEAL = (18, 110, 105)
GOLD = (184, 134, 32)
GREY = (90, 84, 72)
RULE = (60, 54, 44)
OCEAN = (214, 230, 238)
LAND = (188, 214, 196)
LAND_EDGE = (110, 140, 120)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")


def find_font(*names):
    """Return first existing font whose basename matches a name, sorted."""
    cands = sorted(glob.glob("/usr/share/fonts/**/*.ttf", recursive=True))
    by_base = {}
    for p in cands:
        by_base.setdefault(os.path.basename(p), p)
    for n in names:
        if n in by_base:
            return by_base[n]
    return None


SERIF_B = find_font("DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf",
                    "LiberationSerif-Bold.ttf")
SERIF = find_font("DejaVuSerif.ttf", "NotoSerif-Regular.ttf",
                  "LiberationSerif-Regular.ttf")
SANS_B = find_font("DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf",
                   "LiberationSans-Bold.ttf")
SANS = find_font("DejaVuSans.ttf", "NotoSans-Regular.ttf",
                 "LiberationSans-Regular.ttf")
COND_B = find_font("DejaVuSansCondensed-Bold.ttf", "NotoSans-CondensedBold.ttf",
                   "NotoSansCondensed-Bold.ttf", "LiberationSansNarrow-Bold.ttf")
COND = find_font("DejaVuSansCondensed.ttf", "NotoSans-Condensed.ttf",
                 "NotoSansCondensed-Regular.ttf", "LiberationSansNarrow-Regular.ttf")
COND_B = COND_B or SANS_B
COND = COND or SANS
SERIF = SERIF or SERIF_B
SANS = SANS or SANS_B


def F(path, size):
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def tw(d, text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def wrap(d, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(d, x, y, text, font, fill, maxw, leading, max_lines=None):
    lines = wrap(d, text, font, maxw)
    if max_lines and len(lines) > max_lines:
        raise ValueError(f"text overflow ({len(lines)}>{max_lines}): {text!r}")
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def draw_lines(d, x, y, lines, font, fill, maxw, leading):
    for ln in lines:
        if tw(d, ln, font) > maxw:
            raise ValueError(f"line too wide: {ln!r}")
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def center_text(d, cx, y, text, font, fill):
    w = tw(d, text, font)
    d.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


def fit_size(d, text, path, start, maxw):
    size = start
    while size > 8 and tw(d, text, F(path, size)) > maxw:
        size -= 1
    return F(path, size), size


# ---------------------------------------------------------------- scenes
def scene_gaza(d, x, y, w, h):
    """Night skyline strip with a strike flash."""
    rng = random.Random(61206)
    bands = [(16, 22, 48), (24, 30, 62), (34, 38, 74), (46, 44, 82)]
    bh = h / len(bands)
    for i, c in enumerate(bands):
        d.rectangle([x, y + i * bh, x + w, y + (i + 1) * bh + 1], fill=c)
    for _ in range(50):
        sx = x + rng.randrange(4, int(w) - 4)
        sy = y + rng.randrange(2, max(3, int(h * 0.4)))
        d.point((sx, sy), fill=(220, 225, 240))
    bx = x + 6
    base = y + h - 15
    while bx < x + w - 14:
        bw = rng.choice([16, 22, 28, 34])
        bhgt = rng.choice([16, 22, 28, 34])
        bhgt = min(bhgt, h - 18)
        d.rectangle([bx, base - bhgt, bx + bw, base], fill=(10, 12, 26))
        for wy in range(int(base - bhgt + 3), int(base - 3), 6):
            for wx in range(int(bx + 3), int(bx + bw - 3), 6):
                if rng.random() < 0.45:
                    d.rectangle([wx, wy, wx + 3, wy + 3], fill=(240, 200, 90))
        bx += bw + rng.choice([3, 5, 8])
    fx, fy = x + w * 0.68, y + h * 0.40
    for r, c in [(20, (255, 140, 40)), (14, (255, 180, 60)),
                 (8, (255, 220, 120)), (4, (255, 250, 220))]:
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=c)
    for ang in range(0, 360, 30):
        r1, r2 = 20, 31
        d.line([fx + r1 * math.cos(math.radians(ang)),
                fy + r1 * math.sin(math.radians(ang)),
                fx + r2 * math.cos(math.radians(ang)),
                fy + r2 * math.sin(math.radians(ang))],
               fill=(255, 170, 70), width=2)
    for i in range(4):
        sx = fx + 12 + i * 11
        sy = fy - 10 - i * 4
        d.ellipse([sx - 8, sy - 5, sx + 8, sy + 5], fill=(70, 70, 86))
    d.rectangle([x, y + h - 15, x + w, y + h], fill=(8, 10, 22))
    d.text((x + 8, y + h - 13), "GAZA CITY · ~05:00 LOCAL",
           font=F(SANS_B, 11), fill=(255, 255, 255))


def scene_f1(d, x, y, w, h):
    """Dusk track with a stylised F1 car."""
    bands = [(88, 60, 110), (150, 80, 95), (205, 115, 80), (235, 160, 90)]
    bh = (h - 15) / len(bands)
    for i, c in enumerate(bands):
        d.rectangle([x, y + i * bh, x + w, y + (i + 1) * bh + 1], fill=c)
    sx, sy = x + w * 0.82, y + (h - 15) * 0.60
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(255, 210, 110))
    for px in (x + 24, x + w - 36):
        d.line([px, y + 6, px, y + h - 26], fill=(30, 28, 40), width=3)
        d.rectangle([px - 7, y + 3, px + 7, y + 8], fill=(255, 240, 180))
    ty = y + h - 29
    d.rectangle([x, ty, x + w, y + h - 15], fill=(38, 38, 46))
    for i in range(0, int(w), 24):
        d.rectangle([x + i, ty + 6, x + i + 12, ty + 8], fill=(235, 235, 235))
    # car: large silhouette with red livery stripe
    cw = w * 0.58
    cx, cy = x + w * 0.16, ty - 8
    car = (18, 18, 26)
    d.polygon([(cx, cy), (cx + cw * 0.22, cy - 9), (cx + cw * 0.50, cy - 10),
               (cx + cw * 0.74, cy - 4), (cx + cw, cy), (cx + cw, cy + 6),
               (cx, cy + 6)], fill=car)
    d.rectangle([cx + cw * 0.06, cy - 2, cx + cw * 0.94, cy + 1],
                fill=(200, 40, 35))
    d.rectangle([cx + cw * 0.38, cy - 19, cx + cw * 0.54, cy - 9], fill=car)
    d.rectangle([cx - 9, cy - 15, cx + 2, cy + 5], fill=car)
    d.rectangle([cx + cw - 4, cy + 1, cx + cw + 12, cy + 6], fill=car)
    for wx in (cx + cw * 0.14, cx + cw * 0.80):
        d.ellipse([wx - 10, cy - 5, wx + 10, cy + 13], fill=(8, 8, 10))
        d.ellipse([wx - 3, cy + 1, wx + 3, cy + 7], fill=(170, 170, 180))
    d.rectangle([x, y + h - 15, x + w, y + h], fill=(8, 10, 22))
    d.text((x + 8, y + h - 13), "YAS MARINA · 13:00 UTC",
           font=F(SANS_B, 11), fill=(255, 255, 255))


CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 40),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29),
     (-97, 26), (-97, 22), (-94, 17), (-87, 13), (-83, 9), (-79, 9),
     (-83, 15), (-90, 14), (-95, 16), (-105, 20), (-110, 24), (-114, 29),
     (-117, 33), (-122, 37), (-124, 46), (-130, 54), (-145, 60), (-160, 58)],
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -38),
     (-62, -41), (-65, -45), (-68, -50), (-68, -54), (-71, -54), (-73, -46),
     (-73, -37), (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1), (-77, 4)],
    [(-6, 35), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (41, -2),
     (40, -10), (36, -20), (33, -26), (27, -33), (20, -35), (17, -32),
     (14, -22), (12, -15), (13, -5), (9, 0), (9, 4), (-7, 4), (-13, 8),
     (-17, 15), (-16, 20), (-10, 29)],
    [(-9, 43), (-2, 44), (0, 46), (-4, 48), (0, 49), (5, 50), (8, 54),
     (8, 57), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (28, 66),
     (25, 71), (18, 69), (12, 65), (5, 61), (5, 58), (0, 52), (-2, 50),
     (-5, 48), (-2, 44)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (1, 51)],
    [(30, 62), (45, 68), (70, 72), (100, 77), (130, 72), (160, 70), (178, 66),
     (170, 60), (158, 52), (142, 50), (140, 40), (129, 33), (122, 30),
     (120, 25), (110, 20), (108, 12), (103, 6), (100, 8), (98, 14),
     (92, 16), (88, 22), (80, 15), (77, 8), (72, 20), (66, 25), (57, 26),
     (50, 29), (48, 30), (44, 29), (35, 28), (36, 36), (30, 36), (27, 37),
     (30, 41), (28, 45), (30, 50)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -30),
     (153, -25), (150, -22), (146, -19), (142, -11), (142, -14), (136, -15),
     (135, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
]

# (num, name, lon, lat, badge_dx, badge_dy)
POINTS = [
    (1, "Gaza", 34.3, 31.5, -24, 4),
    (2, "Jerusalem", 35.2, 31.8, 18, -14),
    (3, "Hormuz", 56.5, 26.5, 26, -12),
    (4, "Banjul", -16.6, 13.45, 0, 0),
    (5, "Abu Dhabi", 54.4, 24.45, 20, 16),
    (6, "Geneva", 6.14, 46.2, -16, 10),
    (7, "London", -0.13, 51.5, -8, -14),
    (8, "Kaniv", 31.45, 49.75, 16, -8),
    (9, "Fujian", 118.0, 25.5, 0, 0),
    (10, "Reko Diq", 62.0, 29.1, 2, -16),
    (11, "Fort Hood", -97.7, 31.1, 0, 0),
    (12, "Doha", 51.5, 25.3, -24, 14),
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=OCEAN, outline=RULE, width=1)

    def proj(lon, lat):
        # Cropped window (lon -140..160, lat -50..78) trims empty Pacific
        # so the continents read larger in the wide map strip.
        return (x + (lon + 140) / 300 * w, y + (78 - lat) / 128 * h)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    fnum = F(SANS_B, 11)
    for num, _name, lon, lat, dx, dy in POINTS:
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=RED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        r = 10
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        s = str(num)
        sw = tw(d, s, fnum)
        d.text((bx - sw / 2, by - 7), s, font=fnum, fill=(255, 255, 255))


# ---------------------------------------------------------------- icons
def icon_bars(d, x, y, w, h):
    # Four vote-share bars (49.9 / 27.9 / 10.5 / 9.9); values are stated
    # in the card subline, so the mini-chart stays label-free and clean.
    vals = [49.9, 27.9, 10.5, 9.9]
    cols = [NAVY, RED, GOLD, TEAL]
    bw = w / 4
    for i, (v, c) in enumerate(zip(vals, cols)):
        bh = h * v / 55
        d.rectangle([x + i * bw + 1, y + h - bh, x + (i + 1) * bw - 1,
                     y + h], fill=c)
    d.line([x, y + h, x + w, y + h], fill=INK, width=1)


def icon_clock(d, x, y, w, h):
    cx, cy, r = x + w / 2, y + h / 2, min(w, h) / 2 - 1
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    d.line([cx, cy, cx, cy - r + 3], fill=NAVY, width=2)
    d.line([cx, cy, cx + r - 4, cy + 2], fill=RED, width=2)


def icon_tanker(d, x, y, w, h):
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(90, 140, 170))
    d.polygon([(x + 2, y + h - 8), (x + w - 2, y + h - 8),
               (x + w - 8, y + h - 2), (x + 8, y + h - 2)], fill=(40, 40, 48))
    d.rectangle([x + 6, y + h - 13, x + w - 10, y + h - 8], fill=(120, 60, 40))
    for fx in (x + 12, x + w / 2, x + w - 14):
        d.polygon([(fx - 4, y + h - 12), (fx, y + 2), (fx + 4, y + h - 12)],
                  fill=(255, 140, 40))
        d.polygon([(fx - 2, y + h - 12), (fx, y + 7), (fx + 2, y + h - 12)],
                  fill=(255, 210, 90))


def icon_chess(d, x, y, w, h):
    s = min(w, h) / 4
    ox = x + (w - 4 * s) / 2
    oy = y + (h - 4 * s) / 2
    for r in range(4):
        for c in range(4):
            col = (240, 230, 205) if (r + c) % 2 == 0 else (110, 80, 55)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                         oy + (r + 1) * s], fill=col)
    d.rectangle([ox, oy, ox + 4 * s, oy + 4 * s], outline=INK, width=1)
    d.ellipse([ox + s * 1.2, oy + s * 0.3, ox + s * 2.8, oy + s * 1.9],
              fill=INK)


def icon_ball(d, x, y, w, h):
    cx, cy, r = x + w / 2, y + h / 2, min(w, h) / 2 - 1
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=INK, width=1)
    d.polygon([(cx, cy - 5), (cx + 5, cy - 1), (cx + 3, cy + 5),
               (cx - 3, cy + 5), (cx - 5, cy - 1)], fill=INK)
    d.line([cx, cy - 5, cx, cy - r + 1], fill=INK, width=1)
    d.line([cx + 5, cy - 1, cx + r - 1, cy - 3], fill=INK, width=1)
    d.line([cx - 5, cy - 1, cx - r + 1, cy - 3], fill=INK, width=1)


def icon_dam(d, x, y, w, h):
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 140, 170))
    d.polygon([(x + 4, y + h - 6), (x + 10, y + 6), (x + w - 10, y + 6),
               (x + w - 4, y + h - 6)], fill=(120, 118, 110))
    d.rectangle([x + 8, y + 3, x + w - 8, y + 7], fill=(80, 78, 72))
    d.line([x + w * 0.4, y + 8, x + w * 0.55, y + h - 10], fill=RED, width=2)


def icon_tunnel(d, x, y, w, h):
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(70, 68, 64))
    d.pieslice([x + 2, y + 2, x + w - 2, y + h + 14], 180, 360,
               fill=(40, 38, 36))
    d.polygon([(x + w / 2 - 4, y + h - 6), (x + w / 2, y + 8),
               (x + w / 2 + 4, y + h - 6)], fill=(255, 140, 40))
    d.polygon([(x + w / 2 - 2, y + h - 6), (x + w / 2, y + 13),
               (x + w / 2 + 2, y + h - 6)], fill=(255, 210, 90))


def icon_mine(d, x, y, w, h):
    d.polygon([(x, y + h), (x + w * 0.35, y + 6), (x + w * 0.6, y + h * 0.45),
               (x + w * 0.8, y + 12), (x + w, y + h)], fill=(150, 120, 85))
    d.polygon([(x + w * 0.28, y + 14), (x + w * 0.35, y + 6),
               (x + w * 0.42, y + 14)], fill=(240, 238, 230))
    d.rectangle([x + w * 0.44, y + h - 12, x + w * 0.56, y + h], fill=INK)


def icon_stars(d, x, y, w, h):
    cols, rows = 5, 3
    n = 0
    for r in range(rows):
        for c in range(cols):
            if n >= 13:
                return
            cx = x + (c + 0.5) * w / cols
            cy = y + (r + 0.5) * h / rows
            rr = 5
            pts = []
            for k in range(10):
                ang = -math.pi / 2 + k * math.pi / 5
                rad = rr if k % 2 == 0 else rr * 0.45
                pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
            d.polygon(pts, fill=NAVY)
            n += 1


ICONS = {
    "bars": icon_bars, "clock": icon_clock, "tanker": icon_tanker,
    "chess": icon_chess, "ball": icon_ball, "dam": icon_dam,
    "tunnel": icon_tunnel, "mine": icon_mine, "stars": icon_stars,
}

# (kicker, headline lines, subline, icon, kicker colour)
CARDS = [
    ("AFRICA · GAMBIA — SUNDAY", ["BARROW NEARS", "THIRD TERM"],
     "49.9% at 64% counted (10:00 GMT); Darboe 27.9%. Marbles into drums; declaration tonight.",
     "bars", RED),
    ("ISRAEL · POLITICS — SUNDAY", ["EISENKOT'S", "MIDNIGHT DEADLINE"],
     "Must tell Herzog tonight he can replace Netanyahu, or seek 14 more days; bloc holds 47 of 120.",
     "clock", NAVY),
    ("HORMUZ · ENERGY — SAT NIGHT", ["HORMUZ TANKERS", "ABLAZE"],
     "IRGC: 5 tankers exploded Sat night; UKMTO: 4 incidents off Fujairah, 3 crew evacuated.",
     "tanker", RED),
    ("CHESS · TITLE — PREVIEW 14:00 UTC", ["GUKESH MUST WIN", "TODAY"],
     "Game 10 in Geneva at 14:00 UTC; Sindarov leads 5.5–3.5; champion Gukesh has White.",
     "chess", NAVY),
    ("FOOTBALL · ENGLAND — SUNDAY", ["DERBY SUNDAY", "IN ENGLAND"],
     "Newcastle–Sunderland 14:00; Tottenham–Arsenal 16:30 UTC. Saturday: Chelsea 3–0 Liverpool.",
     "ball", TEAL),
    ("UKRAINE · WAR — SATURDAY", ["12 DEAD, KANIV", "DAM HIT"],
     "Russia: 25 cruise missiles + 123 drones Sat; ballistic hits on Kyiv and Dnipro dam; road closed.",
     "dam", RED),
    ("CHINA · DISASTER — FUJIAN", ["TUNNEL FIRE", "KILLS 26"],
     "Fujian Jikeng tunnel inferno: 58 vehicles trapped inside; five people detained.",
     "tunnel", RED),
    ("PAKISTAN · ATTACK — REKO DIQ", ["REKO DIQ ATTACK", "ENDS"],
     "8 hostages killed incl. an Australian & a South African; 1,000+ people evacuated.",
     "mine", NAVY),
    ("USA · JUSTICE — SATURDAY", ["FORT HOOD FIRING", "SQUAD"],
     "First US military execution since 1961; Hasan killed 13 soldiers in 2009.",
     "stars", NAVY),
]

BRIEFS = [
    ("GAZA CAMPS", "floods hit 12 camps, 4,000+ out"),
    ("DOHA", "Araghchi: 'no military solution', day 2"),
    ("GAIA", "ESA maps 2 billion stars"),
    ("HOUTHIS", "threaten Riyadh towers + Aramco HQ"),
    ("LEBANON", "Aoun urges calm; 80+ hurt"),
    ("CHINA", "expels Japanese fishing boat"),
    ("ZELENSKYY", "Trump invited Putin to G20, not Ukraine"),
    ("CANADA", "women beat Jamaica 3–1, CONCACAF"),
    ("AUSTRALIA", "under-16 ban hits 1.5M accounts"),
    ("NSW", "surfer killed by shark"),
    ("CHANNEL", "3 migrants dead in 2 days"),
    ("ECUADOR", "floods: 1 dead, 3 missing"),
    ("PAPUA", "62 dead, 11,111 displaced"),
    ("SENEGAL", "president visits Bargny families"),
    ("BILLIE HOLIDAY", "posthumous pardon granted"),
    ("BARCELONA", "beat Celta 4–1, Raphinha twice"),
    ("MI6", "chief urges AI hotline with China"),
    ("EUROPA CLIPPER", "spacecraft swings by Earth"),
]

NUMBERS = [
    ("5th", "Hamas leader"), ("5*", "tankers ablaze"), ("49.9%", "Barrow share"),
    ("64%", "Gambia counted"), ("47", "Eisenkot seats"), ("12", "Ukraine dead"),
    ("26", "tunnel deaths"), ("8", "hostages killed"), ("58", "F1 laps"),
    ("5.5–3.5", "chess score"),
]


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    cx = W / 2

    # --- top strip
    d.rectangle([0, 0, W, 21], fill=INK)
    f = F(SANS_B, 11)
    d.text((MARGIN, 4), "WORLD NEWS FRONT PAGE", font=f, fill=(255, 255, 255))
    right = "32 STORIES · AP · REUTERS · AFP · ESA · FIDE · FORMULA 1"
    d.text((W - MARGIN - tw(d, right, f), 4), right, font=f,
           fill=(255, 255, 255))

    # --- masthead
    f, _ = fit_size(d, "SUNDAY 6 DECEMBER 2026", SERIF_B, 52, CW)
    center_text(d, cx, 23, "SUNDAY 6 DECEMBER 2026", f, INK)
    center_text(d, cx, 77, "THE WORLD IN ONE DAY", F(SANS_B, 25), RED)
    dc = ("Date check: Sunday · Day 340 of 2026 · 25 days left · "
          "Finland Independence Day · Saint Nicholas Day")
    center_text(d, cx, 104, dc, F(SANS, 13), NAVY)
    d.line([MARGIN, 122, W - MARGIN, 122], fill=RULE, width=2)

    # --- lead + F1 row (height 192)
    ly = 128
    lead_w = 636
    f1_x = MARGIN + lead_w + 14
    f1_w = W - MARGIN - f1_x
    d.text((MARGIN, ly), "MIDDLE EAST · WAR — SUNDAY", font=F(SANS_B, 13),
           fill=RED)
    draw_lines(d, MARGIN, ly + 15, ["HAMAS CHIEF KILLED IN", "GAZA"],
               F(SERIF_B, 40), INK, lead_w, 39)
    sub = ("Israel says overnight Gaza City strike killed Nafez Sbeih, "
           "Hamas military chief, the fifth since 2023; Hamas has not "
           "confirmed; Gaza health sources report 3 dead.")
    draw_wrap(d, MARGIN, ly + 95, sub, F(SANS, 16), INK, lead_w, 18,
              max_lines=3)
    scene_gaza(d, MARGIN, ly + 151, lead_w, 41)

    # F1 panel
    d.rectangle([f1_x, ly, f1_x + f1_w, ly + 192], fill=PAPER,
                outline=RULE, width=1)
    d.text((f1_x + 8, ly + 5), "SPORT · F1 FINALE — PREVIEW",
           font=F(SANS_B, 12), fill=NAVY)
    draw_lines(d, f1_x + 8, ly + 20, ["HADJAR ON POLE", "FOR THE FINALE"],
               F(COND_B, 29), INK, f1_w - 16, 28)
    fsub = ("Starts today 13:00 UTC · round 23 of 23 · 58 laps. Champion "
            "Antonelli (427 pts) starts 2nd. P3 fight: Russell 282 · "
            "Hamilton 275 · Norris 274. Pole 1:23.956.")
    draw_wrap(d, f1_x + 8, ly + 78, fsub, F(COND, 15), INK, f1_w - 16, 16,
              max_lines=4)
    scene_f1(d, f1_x + 8, ly + 144, f1_w - 16, 42)

    # --- map row (title + 100px map)
    my = ly + 198
    d.text((MARGIN, my), "WHERE TODAY'S NEWS HAPPENED", font=F(SANS_B, 16),
           fill=INK)
    map_w = 688
    draw_map(d, MARGIN, my + 20, map_w, 100)
    leg_x = MARGIN + map_w + 12
    leg_w = W - MARGIN - leg_x
    col_w = leg_w / 2
    fleg = F(COND, 14)
    flegb = F(SANS_B, 11)
    for i, (num, name, *_rest) in enumerate(POINTS):
        col = 0 if i < 6 else 1
        row = i % 6
        lx = leg_x + col * col_w
        ly2 = my + 21 + row * 16
        d.ellipse([lx, ly2 + 1, lx + 12, ly2 + 13], fill=RED)
        s = str(num)
        d.text((lx + 6 - tw(d, s, flegb) / 2, ly2 + 1), s, font=flegb,
               fill=(255, 255, 255))
        d.text((lx + 15, ly2), name, font=fleg, fill=INK)

    # --- cards 3x3 (108px tall)
    cy0 = my + 126
    card_h = 108
    gap = 6
    card_w = (CW - 2 * gap) / 3
    fkick = F(SANS_B, 10)
    fhead = F(COND_B, 32)
    fsubc = F(COND, 15)
    for i, (kicker, head_lines, sub, icon, kcol) in enumerate(CARDS):
        r, c = divmod(i, 3)
        x = MARGIN + c * (card_w + gap)
        y = cy0 + r * (card_h + gap)
        d.rectangle([x, y, x + card_w, y + card_h], fill=PAPER,
                    outline=RULE, width=1)
        d.rectangle([x, y, x + 5, y + card_h], fill=kcol)
        tx = x + 11
        twd = card_w - 18
        d.text((tx, y + 4), kicker, font=fkick, fill=kcol)
        ICONS[icon](d, x + card_w - 54, y + 2, 46, 30)
        draw_lines(d, tx, y + 17, head_lines, fhead, INK, twd, 27)
        draw_wrap(d, tx, y + 73, sub, fsubc, INK, twd, 16, max_lines=2)
        if i == 2:  # Hormuz: unverified pill beside the kicker
            pill = "CLAIM UNVERIFIED"
            fp = F(SANS_B, 9)
            pw = tw(d, pill, fp) + 10
            px = tx + tw(d, kicker, fkick) + 8
            d.rectangle([px, y + 3, px + pw, y + 15], fill=RED)
            d.text((px + 5, y + 4), pill, font=fp, fill=(255, 255, 255))

    # --- briefs 3 cols x 6
    by = cy0 + 3 * card_h + 2 * gap + 6
    d.text((MARGIN, by), "AROUND THE WORLD IN BRIEF", font=F(SANS_B, 16),
           fill=INK)
    by += 19
    col_w = (CW - 16) / 3
    fbb = F(COND_B, 14)
    fbt = F(COND, 14)
    for i, (lead, rest) in enumerate(BRIEFS):
        col, row = divmod(i, 6)
        x = MARGIN + col * (col_w + 8)
        y = by + row * 15
        d.text((x, y), lead, font=fbb, fill=INK)
        lw = tw(d, lead, fbb)
        d.text((x + lw + 4, y), "— " + rest, font=fbt, fill=INK)
        total = lw + 4 + tw(d, "— " + rest, fbt)
        if total > col_w:
            raise ValueError(f"brief overflow: {lead} {rest} ({total}>{col_w})")
    plus = ("PLUS: Lula minor surgery Sat · US payrolls -6,000 in Nov · "
            "CENTCOM destroys Iranian mine-laying drone")
    center_text(d, cx, by + 6 * 15 + 1, plus, F(COND, 13), GREY)

    # --- numbers panel
    ny = by + 6 * 15 + 16
    d.text((MARGIN, ny), "THE DAY IN NUMBERS", font=F(SANS_B, 14), fill=INK)
    note = "*Iranian claim, unverified"
    fn = F(COND, 12)
    d.text((W - MARGIN - tw(d, note, fn), ny + 2), note, font=fn, fill=RED)
    ny += 16
    cell_w = CW / 10
    fbig = F(COND_B, 22)
    fsmall = F(COND, 11)
    for i, (big, small) in enumerate(NUMBERS):
        x = MARGIN + i * cell_w
        d.rectangle([x, ny, x + cell_w - 3, ny + 38], fill=PAPER,
                    outline=RULE, width=1)
        center_text(d, x + (cell_w - 3) / 2, ny + 2, big, fbig, RED)
        center_text(d, x + (cell_w - 3) / 2, ny + 25, small, fsmall, INK)

    # --- timeline strip
    ty = ny + 44
    d.rectangle([MARGIN, ty, W - MARGIN, ty + 22], fill=NAVY)
    tl = ("TODAY IN UTC: 13:00 F1 Abu Dhabi start · 14:00 Chess Game 10 + "
          "Newcastle–Sunderland · 16:30 Tottenham–Arsenal · "
          "Tonight: Eisenkot deadline + Gambia declaration")
    ftl, _ = fit_size(d, tl, COND_B, 14, CW - 16)
    center_text(d, cx, ty + 4, tl, ftl, (255, 255, 255))

    # --- footer
    foot = ("AMERICAS · AFRICA · EUROPE · MIDDLE EAST · ASIA · PACIFIC · "
            "SPORT · SCIENCE — 32 stories from Sunday 6 December 2026")
    ff, _ = fit_size(d, foot, COND, 13, CW)
    center_text(d, cx, ty + 26, foot, ff, GREY)

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    build()
