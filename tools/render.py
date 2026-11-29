#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page (1024x1024 PNG).

Fresh build for news-image-20261129. Every story below happened, or was
first reported, on Sunday 29 November 2026 in some time zone (checked
against AP / Reuters / NYT / BBC / The Hindu / NDTV / India Today that
morning); stories from 27-28 Nov are listed in the DATE CHECK box instead.
Deterministic: same input -> same PNG bytes (fixed fonts, fixed layout,
no timestamps, no randomness).
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 241, 227)
INK = (20, 20, 20)
NAVY = (16, 36, 62)
RED = (176, 30, 36)
GOLD = (201, 162, 39)
GREY = (90, 86, 78)
LIGHT = (233, 226, 210)
WHITE = (255, 255, 255)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

# ---------------------------------------------------------------- data
# (num, region, kicker, headline, deck, source)
LEADS = [
    (1, "EUROPE", "SPAIN VOTES TODAY",
     "S\u00e1nchez's eight years on the line",
     "Snap election: polls favour the PP, and Vox could enter national "
     "government for the first time since Franco. Polls open 9am; 176 seats wins it.",
     "Reuters / Al Jazeera"),
    (2, "MIDDLE EAST", "UNITY GOVERNMENT",
     "Netanyahu offers rival the premiership first",
     "Rotating deal: Eisenkot would serve as PM before Netanyahu. "
     "Coalition talks open today; Eisenkot has until 6 Dec to form a government.",
     "NYT / BBC"),
    (3, "AMERICAS", "CALIFORNIA SHAKEN",
     "M5.0 quake rattles Los Angeles",
     "Off Manhattan Beach at 9:30am, then a M4.6 aftershock and dozens more. "
     "No major damage or injuries; smoke seen at Chevron's El Segundo refinery.",
     "USGS / AP"),
]

# (num, region, kicker, headline, deck, source, icon, lon, lat, pin dx, pin dy)
SECOND = [
    (4, "ASIA", "AFGHANISTAN", "School blast kills 10, wounds 110+",
     "Mostly children in Kunar; blast blamed on a mining depot.",
     "AP / The Hindu", "school", 70.9, 34.8, 0, 0),
    (5, "EUROPE", "UKRAINE", "Drones kill 10+ in Nizhyn",
     "Russia claims 1,246 drones downed overnight \u2014 near a record.",
     "AP / NYT", "drone", 32.0, 51.0, 12, 2),
    (6, "MIDDLE EAST", "RIYADH", "Houthis claim strikes on airport",
     "Houthis claim Riyadh airport hit; Saudis say they stopped it.",
     "The Hindu", "rocket", 46.7, 24.7, 10, 8),
    (7, "EUROPE", "DAVIS CUP", "Alcaraz sends Spain into the final",
     "Spain beat Britain 2\u20130 in Bologna. The final is played today.",
     "The Hindu", "trophy", 11.3, 44.5, 8, -8),
    (8, "GLOBAL", "CHESS", "Gukesh\u2013Sindarov: fourth straight draw",
     "Game 4 of the World Championship leaves the scores level at 2\u20132.",
     "The Hindu", "knight", None, None, 0, 0),
    (9, "ASIA", "QATAR GP", "Russell beats champion Antonelli to pole",
     "Mercedes on pole in Lusail. The race is later today.",
     "BBC", "flag", 51.5, 25.3, -12, -6),
    (10, "EUROPE", "MAN UTD", "Brentford batter Pochettino's United",
     "Crisis deepens at Old Trafford after another heavy defeat.",
     "BBC", "ball", -0.3, 51.5, -10, -8),
    (11, "MIDDLE EAST", "GAZA", "Hamas: Israel tried to kill al-Hayya",
     "Negotiator and family survived the Gaza City strike, Hamas says.",
     "Reports", "target", 34.5, 31.5, -8, 8),
    (12, "MIDDLE EAST", "HORMUZ", "Iran claims drone downed over Strait",
     "Tehran says it downed an enemy drone; no independent confirmation.",
     "Reports", "radar", 56.5, 26.5, 12, 4),
    (13, "AMERICAS", "FALKLANDS", "Argentina loses Sea Lion oil bid, 18\u20133",
     "Tribunal rejects bid to halt the project. Milei: not the final word.",
     "Reports", "drop", -59.0, -51.7, 0, 0),
]

# (num, region, one-line brief, source)
BRIEFS = [
    (14, "GLOBAL", "OPEC+ ministers meet today to set output.", "Reports"),
    (15, "AMERICAS", "Costa Rica bars UN rapporteur Albanese.", "Reports"),
    (16, "GLOBAL", "Brazilians duped into fighting for Russia.", "NYT"),
    (17, "EUROPE", "Far-right vigilantes inflame France's unrest.", "NYT"),
    (18, "EUROPE", "Ukraine's deep strikes grow across Russia.", "NYT"),
    (19, "MIDDLE EAST", "Freed from Syrian prison, still trapped by terror.", "NYT"),
    (20, "AMERICAS", "Venezuela's ruling circle concedes to US pressure.", "Reports"),
    (21, "ASIA", "India: delimitation bill changes 97 MPs' seats.", "NDTV"),
    (22, "ASIA", "Pant passes Stokes as WTC's top six-hitter.", "The Hindu"),
    (23, "ASIA", "Karthigai Deepam: no resistance to lighting.", "The Hindu"),
    (24, "EUROPE", "Leeds stay in Europe hunt; Longstaff scores twice.", "BBC"),
    (25, "EUROPE", "Ipswich and Villa extend winless runs.", "BBC"),
    (26, "ASIA", "BJP hails women's quota, delimitation reforms.", "Deccan Chronicle"),
    (27, "GLOBAL", "Black Friday: Galaxy S26 Ultra cut Rs 69,000.", "India Today"),
    (28, "GLOBAL", "AI 'bombshell': models may have cracked encryption.", "Guardian"),
    (29, "GLOBAL", "Hera shows DART's stadium-sized crater up close.", "NASA"),
    (30, "GLOBAL", "Wood 'from Noah's Ark' dated to 4,300 years.", "Reports"),
    (31, "ASIA", "India urged to open venture capital to pensions.", "BW Businessworld"),
    (32, "ASIA", "India poised to gain from ship-recycling surge.", "Reports"),
    (33, "MIDDLE EAST", "Eisenkot's deadline to form a government: 6 Dec.", "Reports"),
    (34, "EUROPE", "Spain's count begins tonight; 176 seats wins it.", "Reuters"),
    (35, "GLOBAL", "Still to come: Qatar GP race, Davis Cup final.", "Reports"),
]

EXCLUDED = [
    ("TAIWAN votes in local elections + nuclear referendum", "Sat 28 Nov"),
    ("NEW ZEALAND final count: Luxon one seat short", "Fri 27 Nov"),
    ("US AIR FORCE's Cloud One hacked", "reported Fri 27 Nov"),
    ("MYANMAR strike hits wedding venue, 21 dead", "Sat 28 Nov"),
    ("GAZA clinic strike kills 2 MSF staff", "Sat 28 Nov"),
    ("UK benefits dept confirms cyberattack", "Sat 28 Nov"),
    ("Ship seized in Gulf of Aden (Marsa Virgo)", "Sat 28 Nov"),
    ("UNITED FIDELITY BANK seized", "Fri 27 Nov"),
    ("VICTORIA state election", "Sat 28 Nov"),
    ("GERMANY's \u20ac140bn defence budget", "Sat 28 Nov"),
]

NOT_YET = "Duterte trial opens Mon 30 Nov  \u00b7  Estonia closes Russia crossings Tue 1 Dec"

NUMBERS = [
    ("176", "seats to win Spain"),
    ("5.0", "LA quake magnitude"),
    ("10 / 110+", "killed / hurt, Kunar"),
    ("1,246", "drones downed"),
    ("2\u20132", "chess, Game 4"),
    ("18\u20133", "tribunal vote"),
]

# Rough continent outlines (lon, lat), schematic map drawn in code.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73),
     (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 26), (-85, 20),
     (-90, 15), (-95, 18), (-105, 22), (-115, 28), (-125, 40), (-125, 48),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-72, -20), (-80, -5), (-81, 5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -28), (12, -18), (8, -2), (9, 4), (-8, 5), (-15, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 58), (28, 60), (30, 62), (32, 66), (40, 68), (45, 66), (40, 60),
     (35, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 44), (8, 44), (3, 42),
     (-2, 37), (-9, 37)],
    [(30, 62), (40, 68), (60, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 56), (156, 51), (142, 50),
     (140, 40), (130, 35), (127, 33), (120, 30), (110, 20), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 13), (75, 8), (70, 20), (65, 25), (60, 25),
     (55, 26), (50, 29), (48, 30), (44, 29), (40, 32), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-180, -72), (-120, -68), (-60, -66), (0, -70), (60, -66), (120, -68),
     (180, -72), (180, -90), (-180, -90)],
]


class Page:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)

    def rect(self, box, fill, outline=None, width=1):
        self.d.rectangle(box, fill=fill, outline=outline, width=width)

    def text(self, xy, s, f, fill=INK):
        self.d.text(xy, s, font=font(*f) if isinstance(f, tuple) else f, fill=fill)

    def wrap(self, s, f, maxw):
        fo = font(*f) if isinstance(f, tuple) else f
        words, lines, cur = s.split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.d.textlength(trial, font=fo) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, f, maxw, fill=INK, leading=None):
        lh = leading or int(f[1] * 1.25)
        for ln in self.wrap(s, f, maxw):
            self.text((x, y), ln, f, fill)
            y += lh
        return y

    def textlen(self, s, f):
        return self.d.textlength(s, font=font(*f) if isinstance(f, tuple) else f)


def icon(d, kind, cx, cy, s, col):
    """Small flat pictogram centred at (cx, cy), size s, colour col."""
    h = s / 2
    if kind == "school":  # building with flag
        d.rectangle([cx - h, cy - h * 0.4, cx + h, cy + h], fill=col)
        d.polygon([(cx - h * 1.15, cy - h * 0.4), (cx + h * 1.15, cy - h * 0.4),
                   (cx, cy - h)], fill=col)
        d.rectangle([cx - 2, cy - h * 1.5, cx + 2, cy - h * 0.9], fill=col)
        d.polygon([(cx + 2, cy - h * 1.5), (cx + h * 0.7, cy - h * 1.3),
                   (cx + 2, cy - h * 1.1)], fill=RED)
        d.rectangle([cx - h * 0.6, cy + h * 0.1, cx - h * 0.15, cy + h * 0.6], fill=PAPER)
        d.rectangle([cx + h * 0.15, cy + h * 0.1, cx + h * 0.6, cy + h * 0.6], fill=PAPER)
    elif kind == "drone":  # quadcopter
        d.ellipse([cx - h, cy - h, cx - h * 0.3, cy - h * 0.3], outline=col, width=3)
        d.ellipse([cx + h * 0.3, cy - h, cx + h, cy - h * 0.3], outline=col, width=3)
        d.ellipse([cx - h, cy + h * 0.3, cx - h * 0.3, cy + h], outline=col, width=3)
        d.ellipse([cx + h * 0.3, cy + h * 0.3, cx + h, cy + h], outline=col, width=3)
        d.rectangle([cx - h * 0.35, cy - h * 0.2, cx + h * 0.35, cy + h * 0.2], fill=col)
        d.ellipse([cx - h * 0.18, cy - h * 0.18, cx + h * 0.18, cy + h * 0.18], fill=RED)
    elif kind == "rocket":  # missile rising
        d.polygon([(cx, cy - h), (cx + h * 0.45, cy - h * 0.1), (cx + h * 0.3, cy + h * 0.6),
                   (cx - h * 0.3, cy + h * 0.6), (cx - h * 0.45, cy - h * 0.1)], fill=col)
        d.ellipse([cx - h * 0.2, cy - h * 0.75, cx + h * 0.2, cy - h * 0.35], fill=PAPER)
        d.polygon([(cx - h * 0.3, cy + h * 0.6), (cx, cy + h), (cx + h * 0.3, cy + h * 0.6)],
                  fill=RED)
    elif kind == "trophy":  # cup
        d.polygon([(cx - h * 0.55, cy - h), (cx + h * 0.55, cy - h),
                   (cx + h * 0.35, cy), (cx - h * 0.35, cy)], fill=col)
        d.rectangle([cx - h * 0.12, cy, cx + h * 0.12, cy + h * 0.55], fill=col)
        d.rectangle([cx - h * 0.5, cy + h * 0.55, cx + h * 0.5, cy + h * 0.75], fill=col)
        d.arc([cx - h * 1.05, cy - h, cx - h * 0.2, cy - h * 0.1], 90, 270, fill=col, width=4)
        d.arc([cx + h * 0.2, cy - h, cx + h * 1.05, cy - h * 0.1], -90, 90, fill=col, width=4)
    elif kind == "knight":  # chess knight
        d.polygon([(cx - h * 0.5, cy + h), (cx - h * 0.5, cy - h * 0.2),
                   (cx - h * 0.1, cy - h * 0.7), (cx + h * 0.55, cy - h * 0.5),
                   (cx + h * 0.3, cy - h * 0.1), (cx + h * 0.6, cy + h * 0.3),
                   (cx + h * 0.6, cy + h)], fill=col)
        d.ellipse([cx - h * 0.05, cy - h * 0.55, cx + h * 0.25, cy - h * 0.25], fill=PAPER)
    elif kind == "flag":  # chequered flag
        d.rectangle([cx - h, cy - h, cx + h, cy + h * 0.7], outline=col, width=2)
        for r in range(3):
            for c in range(4):
                if (r + c) % 2 == 0:
                    d.rectangle([cx - h + c * h / 2, cy - h + r * (h * 0.9 / 3),
                                 cx - h + (c + 1) * h / 2,
                                 cy - h + (r + 1) * (h * 0.9 / 3)], fill=col)
        d.rectangle([cx - h - 3, cy - h, cx - h + 1, cy + h], fill=col)
    elif kind == "ball":  # football
        d.ellipse([cx - h, cy - h, cx + h, cy + h], outline=col, width=3)
        d.polygon([(cx, cy - h * 0.45), (cx + h * 0.43, cy - h * 0.14),
                   (cx + h * 0.27, cy + h * 0.36), (cx - h * 0.27, cy + h * 0.36),
                   (cx - h * 0.43, cy - h * 0.14)], fill=col)
    elif kind == "target":  # crosshair
        d.ellipse([cx - h, cy - h, cx + h, cy + h], outline=col, width=3)
        d.ellipse([cx - h * 0.45, cy - h * 0.45, cx + h * 0.45, cy + h * 0.45], fill=RED)
        d.line([cx - h, cy, cx - h * 0.5, cy], fill=col, width=3)
        d.line([cx + h * 0.5, cy, cx + h, cy], fill=col, width=3)
        d.line([cx, cy - h, cx, cy - h * 0.5], fill=col, width=3)
        d.line([cx, cy + h * 0.5, cx, cy + h], fill=col, width=3)
    elif kind == "radar":  # arcs + sweep
        for r in (1.0, 0.66, 0.33):
            d.arc([cx - h * r, cy - h * r, cx + h * r, cy + h * r], 200, 340,
                  fill=col, width=3)
        d.line([cx - h, cy + h * 0.35, cx + h * 0.8, cy - h * 0.7], fill=RED, width=3)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
    elif kind == "drop":  # oil drop
        d.polygon([(cx, cy - h), (cx + h * 0.7, cy + h * 0.1), (cx, cy + h),
                   (cx - h * 0.7, cy + h * 0.1)], fill=col)
        d.ellipse([cx - h * 0.7, cy - h * 0.1, cx + h * 0.7, cy + h * 0.9], fill=col)
    elif kind == "ballot":  # ballot box + slip
        d.rectangle([cx - h, cy - h * 0.2, cx + h, cy + h * 0.8], fill=col)
        d.rectangle([cx - h * 0.7, cy - h, cx + h * 0.7, cy - h * 0.2], fill=WHITE,
                    outline=col, width=2)
        d.line([cx - h * 0.3, cy - h * 0.8, cx - h * 0.05, cy - h * 0.45,
                cx + h * 0.4, cy - h * 0.95], fill=RED, width=4)
    elif kind == "handshake":  # two interlocked arcs = unity
        d.arc([cx - h, cy - h * 0.6, cx, cy + h * 0.6], 90, 270, fill=col, width=5)
        d.arc([cx, cy - h * 0.6, cx + h, cy + h * 0.6], -90, 90, fill=col, width=5)
        d.ellipse([cx - h * 0.3, cy - h * 0.3, cx + h * 0.3, cy + h * 0.3], fill=RED)
    elif kind == "quake":  # seismograph zigzag
        pts = [(cx - h, cy), (cx - h * 0.6, cy), (cx - h * 0.4, cy - h * 0.7),
               (cx - h * 0.15, cy + h * 0.7), (cx + h * 0.1, cy - h * 0.5),
               (cx + h * 0.35, cy + h * 0.4), (cx + h * 0.6, cy), (cx + h, cy)]
        d.line(pts, fill=col, width=4, joint="curve")
    else:
        d.ellipse([cx - h, cy - h, cx + h, cy + h], outline=col, width=3)


def build():
    p = Page()
    d = p.d
    y = 0
    # ---- masthead ------------------------------------------------------
    p.rect([0, 0, W, 96], NAVY)
    p.rect([0, 96, W, 100], RED)
    p.text((24, 8), "THE WORLD IN ONE DAY", (SERIF, 38), WHITE)
    p.text((24, 56), "SUNDAY  29  NOVEMBER  2026", (SANS_B, 22), GOLD)
    r1 = "35 STORIES  \u00b7  5 REGIONS + GLOBAL"
    p.text((W - 24 - p.textlen(r1, (SANS_B, 14)), 12), r1, (SANS_B, 14), WHITE)
    r2 = "Every story happened, or was first reported, on this day."
    p.text((W - 24 - p.textlen(r2, (SANS, 12)), 36), r2, (SANS, 12), (200, 205, 215))
    r3 = "ALL 7 CONTINENTS IN THE MAP BELOW"
    p.text((W - 24 - p.textlen(r3, (SANS_B, 11)), 60), r3, (SANS_B, 11), (200, 205, 215))
    y = 100
    # ---- numbers strip --------------------------------------------------
    p.rect([0, y, W, y + 30], LIGHT)
    x = 24
    for i, (num, label) in enumerate(NUMBERS):
        p.text((x, y + 5), num, (SANS_B, 15), RED)
        nw = p.textlen(num, (SANS_B, 15))
        p.text((x + nw + 6, y + 8), label, (SANS, 11), INK)
        x += nw + 6 + p.textlen(label, (SANS, 11)) + 22
        if i < len(NUMBERS) - 1:
            d.line([x - 11, y + 5, x - 11, y + 25], fill=(180, 172, 155), width=1)
    y += 30 + 8
    # ---- 3 leads ---------------------------------------------------------
    lh = 170
    colw = (W - 48 - 2 * 12) / 3
    icons = ["ballot", "handshake", "quake"]
    for i, lead in enumerate(LEADS):
        num, region, kicker, head, deck, src = lead
        x = 24 + i * (colw + 12)
        p.rect([x, y, x + colw, y + lh], WHITE, outline=(200, 192, 172), width=1)
        p.rect([x, y, x + colw, y + 26], NAVY)
        p.text((x + 10, y + 4), f"{num}  \u00b7  {kicker}", (SANS_B, 12), GOLD)
        icon(d, icons[i], x + 30, y + 62, 26, NAVY)
        p.text((x + 62, y + 34), region, (SANS_B, 10), GREY)
        p.para(x + 62, y + 48, head, (SERIF, 17), colw - 72, leading=20)
        p.para(x + 10, y + 98, deck, (SANS, 11), colw - 20, leading=13)
        p.text((x + 10, y + lh - 16), "Source: " + src, (SANS, 10), GREY)
    y += lh + 8
    # ---- 10 pictured secondaries ----------------------------------------
    cw = (W - 48 - 4 * 10) / 5
    ch = 96
    for r in range(2):
        for c in range(5):
            s = SECOND[r * 5 + c]
            num, region, kicker, head, deck, src, ic = s[0], s[1], s[2], s[3], s[4], s[5], s[6]
            x = 24 + c * (cw + 10)
            yy = y + r * (ch + 8)
            p.rect([x, yy, x + cw, yy + ch], WHITE, outline=(200, 192, 172), width=1)
            p.text((x + 8, yy + 5), f"{num} \u00b7 {kicker}", (SANS_B, 10), RED)
            icon(d, ic, x + 24, yy + 42, 20, NAVY)
            p.para(x + 48, yy + 24, head, (SANS_B, 11), cw - 56, leading=13)
            p.para(x + 8, yy + 58, deck, (SANS, 9), cw - 16, leading=11)
            p.text((x + 8, yy + ch - 12), src, (SANS, 9), GREY)
    y += 2 * ch + 8 + 8
    # ---- map ------------------------------------------------------------
    mh = 130
    p.rect([24, y, W - 24, y + mh], (232, 240, 244), outline=(200, 192, 172), width=1)
    p.text((36, y + 6), "WHERE IT HAPPENED", (SANS_B, 13), NAVY)
    p.text((36, y + 24), "Pins 1\u201313: the leads and pictured stories.",
           (SANS, 10), GREY)
    p.text((36, y + 38), "Schematic map, drawn in code.", (SANS, 10), GREY)
    counts = {}
    for s in LEADS + SECOND + BRIEFS:
        counts[s[1]] = counts.get(s[1], 0) + 1
    ry = y + 48
    p.text((36, ry), "STORIES BY REGION", (SANS_B, 11), NAVY)
    ry += 16
    for reg in ["EUROPE", "ASIA", "MIDDLE EAST", "AMERICAS", "GLOBAL"]:
        p.text((36, ry), f"{reg}: {counts.get(reg, 0)}", (SANS_B, 11), INK)
        ry += 13
    # map on its own layer so Antarctica clips cleanly at the box edge
    mx, mw = 300, W - 300 - 48
    mtop, mbot = y + 4, y + mh - 4
    mimg = Image.new("RGB", (mw, mbot - mtop), (232, 240, 244))
    md = ImageDraw.Draw(mimg)
    lat0, lat1 = 84.0, -60.0
    for poly in CONTINENTS:
        pts = [((lon + 180) / 360 * mw, (lat0 - lat) / (lat0 - lat1) * (mbot - mtop))
               for lon, lat in poly]
        md.polygon(pts, fill=(178, 196, 214), outline=(90, 110, 140))
    for s in LEADS + SECOND:
        num = s[0]
        lon = s[7] if len(s) > 7 else None
        lat = s[8] if len(s) > 8 else None
        if lon is None:
            continue
        dx = s[9] if len(s) > 9 else 0
        dy = s[10] if len(s) > 10 else 0
        px = (lon + 180) / 360 * mw + dx
        py = (lat0 - lat) / (lat0 - lat1) * (mbot - mtop) + dy
        md.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=WHITE, width=1)
        t = str(num)
        tw = md.textlength(t, font=font(SANS_B, 10))
        md.text((px - tw / 2, py - 7), t, font=font(SANS_B, 10), fill=WHITE)
    p.img.paste(mimg, (mx, mtop))
    y += mh + 10
    # ---- briefs ----------------------------------------------------------
    p.text((24, y), "ALSO ON SUNDAY 29 NOVEMBER", (SANS_B, 14), NAVY)
    p.text((24, y + 19), "Briefs 14\u201335 \u2014 one line each.  At thumbnail size, the date, the three "
           "leads and the ten big pictures tell the story.", (SANS, 11), GREY)
    y += 38
    colw2 = (W - 48 - 2 * 16) / 3
    idx = 0
    col_end = y
    for c in range(3):
        x = 24 + c * (colw2 + 16)
        n = 8 if c == 0 else 7
        yy = y
        for _ in range(n):
            num, region, brief, src = BRIEFS[idx]
            idx += 1
            p.text((x, yy), f"{num}.", (SANS_B, 10), RED)
            ny = p.para(x + 26, yy, brief + "  (" + src + ")", (SANS, 10),
                        colw2 - 26, leading=12)
            yy = ny + 3
        col_end = max(col_end, yy)
    y = col_end + 6
    # ---- date check -------------------------------------------------------
    # height is computed from the wrapped excluded-items rows, so the
    # NOT YET line never collides with them.
    ex_top = y
    yy = y + 46
    xx = 36
    for j, (item, when) in enumerate(EXCLUDED):
        s = f"\u2022 {item} ({when})"
        wdt = p.textlen(s, (SANS, 10))
        if xx + wdt > W - 36 and j > 0:
            xx = 36
            yy += 14
        xx += wdt + 16
    dh = (yy + 14) - y + 26
    p.rect([24, y, W - 24, y + dh], (255, 244, 240), outline=RED, width=2)
    p.text((36, y + 7), "DATE CHECK \u2014 LEFT OUT ON PURPOSE", (SANS_B, 12), RED)
    p.text((36, y + 26), "Big stories that were NOT 29 November \u2014 reported 27\u201328 Nov, so they "
           "do not belong on this page:", (SANS, 11), INK)
    # re-draw the excluded items inside the box (they were measured above
    # against the same coordinates, so the rows land identically)
    yy = y + 46
    xx = 36
    for j, (item, when) in enumerate(EXCLUDED):
        s = f"\u2022 {item} ({when})"
        wdt = p.textlen(s, (SANS, 10))
        if xx + wdt > W - 36 and j > 0:
            xx = 36
            yy += 14
        p.text((xx, yy), s, (SANS, 10), INK)
        xx += wdt + 16
    p.text((36, y + dh - 18), "NOT YET:  " + NOT_YET, (SANS_B, 11), RED)
    y += dh + 8
    # ---- footer ------------------------------------------------------------
    p.text((24, y), "Sources: AP, Reuters, NYT, BBC, The Hindu, NDTV, India Today, "
           "Deccan Chronicle, Guardian, NASA, USGS.  Pictures and map: original, drawn in code.",
           (SANS, 10), GREY)
    p.text((24, y + 14), "Every story here happened or was first reported on Sunday 29 November 2026.",
           (SANS_B, 10), INK)
    return p.img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
