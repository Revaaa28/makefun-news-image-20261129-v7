"""draw.py — renders the ni29 v6 poster: Sunday 29 November 2026 in one page.

PIL + DejaVu, rendered at 2x supersample and downscaled with LANCZOS so the
type is smooth. Deterministic: fixed fonts, fixed layout, no randomness.
"""
import os
from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W, H = 1024, 1024          # final size
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

PAPER = (247, 242, 231)
CARD = (253, 251, 245)
INK = (22, 22, 28)
RED = (176, 32, 32)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)
GREY = (92, 92, 98)

NAVY = (24, 38, 66)
MAROON = (94, 27, 27)
DGREEN = (17, 72, 43)

CHIP_FILL = {
    "CONFIRMED": (21, 122, 62),
    "OFFICIAL": (28, 94, 178),
    "PROVISIONAL": (192, 116, 8),
    "REPORTED": (106, 76, 158),
    "CLAIM": (176, 32, 32),
}

_cache = {}


def F(path, size):
    """Font at final-scale `size` points (scaled internally)."""
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, int(round(size * S)))
    return _cache[key]


def X(v):
    return int(round(v * S))


class Pen:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def text(self, x, y, s, font, fill=INK):
        self.d.text((X(x), X(y)), s, font=font, fill=fill)
        return self.d.textlength(s, font=font) / S

    def text_r(self, xr, y, s, font, fill=INK):
        w = self.d.textlength(s, font=font) / S
        self.d.text((X(xr - w), X(y)), s, font=font, fill=fill)
        return w

    def text_c(self, cx, y, s, font, fill=INK):
        w = self.d.textlength(s, font=font) / S
        self.d.text((X(cx - w / 2), X(y)), s, font=font, fill=fill)
        return w

    def width(self, s, font):
        return self.d.textlength(s, font=font) / S

    def rect(self, x, y, w, h, fill=None, outline=None, ow=1):
        box = [X(x), X(y), X(x + w), X(y + h)]
        if fill:
            self.d.rectangle(box, fill=fill)
        if outline:
            self.d.rectangle(box, outline=outline, width=X(ow))

    def line(self, x, y, w, fill=INK, t=1):
        self.d.line([X(x), X(y), X(x + w), X(y)], fill=fill, width=X(t))

    def circle(self, cx, cy, r, fill=None, outline=None, ow=1):
        box = [X(cx - r), X(cy - r), X(cx + r), X(cy + r)]
        if fill:
            self.d.ellipse(box, fill=fill)
        if outline:
            self.d.ellipse(box, outline=outline, width=X(ow))


def wrap(p, s, font, maxw):
    """Greedy word wrap; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if p.width(t, font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(p, x, y, s, font, maxw, lh, fill=INK):
    """Draw wrapped text; returns y after the block."""
    for ln in wrap(p, s, font, maxw):
        p.text(x, y, ln, font, fill)
        y += lh
    return y


def chip(p, xr, y, label):
    f = F(SANS_B, 9.5)
    w = p.width(label, f) + 14
    p.rect(xr - w, y, w, 17, fill=CHIP_FILL[label])
    p.text_c(xr - w / 2, y + 3.2, label, f, WHITE)
    return w


def badge(p, cx, cy, n, fill, fg):
    p.circle(cx, cy, 10, fill=fill)
    p.text_c(cx, cy - 6.6, str(n), F(SANS_B, 12), fg)


# ---------------------------------------------------------------- content

NUMBERS = [
    ("140", "DRONES LAUNCHED\nAT UKRAINE"),
    ("101", "DRONES DOWNED\nBY AIR DEFENCES"),
    ("27", "LOCATIONS HIT\n13 DEBRIS SITES"),
    ("31.476s", "ANTONELLI'S WINNING\nMARGIN, QATAR GP"),
    ("2–1", "DAVIS CUP FINAL\nITALY OVER SPAIN"),
    ("79.56%", "SPAIN TURNOUT\nHIGHEST SINCE 1982"),
]

REGIONS = ("REGIONS — W EUROPE 14 · E EUROPE 2 · MIDEAST 10 · E ASIA 2 · "
           "SE ASIA 2 · S ASIA 2 · AFRICA 1 · N AMERICA 1 · OCEANIA 2 · GLOBAL 1")

TIMELINE = ("SUNDAY IN UTC — 05:30 Kyiv bulletin · 08:00 Spain polls open · "
            "12:00 F2: Dunne wins · 16:00 Qatar GP · 19:00 Spain polls close · "
            "22:00 Davis Cup decided")

HEROES = [
    dict(n=1, fill=NAVY, tag="KYIV · WAR", chip="OFFICIAL",
         big=[("27 HIT", 38), ("13 DEBRIS SITES", 18),
              ("140 LAUNCHED · 101 DOWNED", 13.5)],
         body=("Air Force bulletin to 05:30 UTC: 140 strike drones from 18:00 Sat "
               "(93 jet Shaheds); 101 downed; hits at 27 locations, debris at 13. "
               "At least 6 killed, 20+ wounded — Odesa, Kyiv, Zaporizhzhia, "
               "Vinnytsia. Russia claims 1,017 downed — CLAIM."),
         why="WHY IT MATTERS: 1,960 drones in a week; the winter energy war deepens.",
         src="UKRAINIAN AIR FORCE · AP · UKRINFORM"),
    dict(n=2, fill=MAROON, tag="MADRID · ELECTION", chip="PROVISIONAL",
         headline="Spain's right wins — Sánchez concedes",
         big=[("79.56%", 34)],
         body=("Turnout the highest since 1982. Feijóo to lead the next "
               "government; Sánchez conceded by phone before 23:00 — "
               "“a sad night”."),
         prov=("PROVISIONAL (98% counted): PP 134 · PSOE 116 · Vox 52 — "
               "PP+Vox 186 vs 176 needed. Overseas votes 4–7 Dec can move seats."),
         why="WHY IT MATTERS: far right in power, first time since Franco.",
         src="INTERIOR MINISTRY · REUTERS · AP"),
    dict(n=3, fill=DGREEN, tag="LUSAIL · SPORT", chip="CONFIRMED",
         big=[("31.476s", 38), ("ANTONELLI WINS QATAR", 17)],
         body=("Mercedes 1–2: Russell led from pole until marker-board debris "
               "cost him ~10s at his 2nd stop. Piastri 3rd; Verstappen 4th — "
               "and that seals 2nd in the drivers' title. Antonelli's 10th "
               "win of the season."),
         why="WHY IT MATTERS: Ferrari seal 2nd in the constructors', one race left.",
         src="REUTERS · BBC · FORMULA1.COM"),
]

CARDS = [
    dict(n=4, tag="BOLOGNA · TENNIS", chip="CONFIRMED",
         head="Italy win a 4th straight Davis Cup, 2–1",
         body=("Musetti/Vavassori took the doubles decider 6–2 7–5 after "
               "Alcaraz levelled it 1–1. First four in a row since the USA, "
               "1968–72. (Reuters/AP)")),
    dict(n=5, tag="VIENNA · ENERGY", chip="CONFIRMED",
         head="OPEC+ rolls over, 2027 quotas open",
         body=("Output targets held to Q1 2027, but no new 2027 quotas — "
               "Iraq blocked the capacity audit. Next decision 6 Jun 2027. "
               "(Reuters)")),
    dict(n=6, tag="TEL AVIV · POLITICS", chip="REPORTED",
         head="Netanyahu–Eisenkot: NO DEAL",
         body=("Two hours of talks end with no agreement and no more planned. "
               "Eisenkot's mandate expires 6 Dec; blocs 53 vs 48, 61 needed. "
               "(Reuters)")),
    dict(n=7, tag="ASADABAD · DISASTER", chip="OFFICIAL",
         head="Kunar blast: 10 dead, 110 hurt",
         body=("UNICEF speaks out for the child victims; the TTP-facility "
               "claim is disputed. (UNICEF)")),
    dict(n=8, tag="RAKHINE · KAYAH", chip="REPORTED",
         head="Myanmar: 49 killed in Sat strikes",
         body=("Reuters filed Sunday on Saturday's airstrikes and artillery; "
               "90+ wounded, toll unverified. (Reuters)")),
    dict(n=9, tag="HORMUZ · SHIPPING", chip="CLAIM",
         head="Iran claims 3 tankers hit mines",
         body=("Three separate claims on Sunday; no vessel named, none "
               "confirmed. (Xinhua)")),
]

ALSO = [
    (10, "Spain Senate:", "right takes the upper house too (El País)"),
    (11, "Vox jumps 33 to 52 seats,", "its best since 2019 (Reuters)"),
    (12, "Trump celebrates Sánchez's defeat:", "“He deserves to lose” (The Times)"),
    (13, "Arsenal 2–2 Man City", "— Timber 83', late penalty denied (Guardian)"),
    (14, "Everton 1–1 Liverpool,", "249th derby — Frimpong own goal (Reuters)"),
    (15, "Barça 5–1 Deportivo", "— Raphinha perfect hat-trick (AP)"),
    (16, "Como 3–0 Juventus", "— Kolo Muani sent off in 5' (Football Italia)"),
    (17, "Leverkusen 2–1 Dortmund", "— Dortmund's first defeat (AP)"),
    (18, "Roma 4–0 Monza;", "Napoli held 0–0 at Sassuolo (Guardian)"),
    (19, "Newcastle 1–0 Brighton · Spurs 2–0", "Sunderland · Bournemouth 2–1 Fulham (LiveScore)"),
    (20, "Zelensky: 1,960 drones in a week;", "offers a “big compromise” (Zelensky X)"),
    (21, "Gaza: 2 killed Sunday;", "1,723 killed since the ceasefire began (Xinhua/QNA)"),
    (22, "MSF fallout:", "WHO chief calls clinic attacks “outrageous” (Al Jazeera)"),
    (23, "Hamas accuses Board of Peace", "of delaying the plan (Xinhua)"),
    (24, "EU condemns Gaza violations;", "2 killed in Syria, 1 in Lebanon (Muslim News)"),
    (25, "Beijing: reunification “cannot be", "stopped”; Taipei replies (Reuters)"),
    (26, "Philippines protests Chinese", "survey vessel Tansuo 2 (PCG)"),
    (27, "Samsung presents", "its first humanoid robot (Reuters)"),
    (28, "Victoria: Wilson's first day", "— 50 seats secured, 45 needed (AAP)"),
    (29, "Christchurch, day 3:", "NZ lead India by 243 at stumps (ESPNcricinfo)"),
    (30, "F2: Dunne wins the feature race,", "takes title lead by 6 (FIA F2)"),
    (31, "DR Congo:", "Ebola vaccine trials start Monday (Reuters)"),
    (32, "India inflation warning", "— Saturday report, carried Sunday (Reuters)"),
    (33, "Hormuz:", "17 tankers struck since 1 Nov (JMIC count)"),
    (34, "Feijóo to be PM", "when the new Congress meets in December (Reuters)"),
]

TRAPS = [
    "“162 drones” was the 27–28 Nov night — Sunday's real figures are 140/101",
    "“Italy 2–0” Davis Cup pages were templates — the real final was 2–1, in the doubles",
    "Hormuz “two tankers hit mines” was Fri 27 Nov — Sunday brought three separate new claims",
    "LA quake M5.0 was Sat 28 Nov, 17:30 UTC — not Sunday 02:06",
    "Taiwan counts, Kunar blast, Myanmar wedding, Victoria vote: all Sat 28 Nov",
    "Palmeiras won the Libertadores on Sat 28 Nov — not a Sunday story",
]

# ------------------------------------------------------------- world map
# Rough continent outlines as (lon, lat) polygons, authored for this poster.
LAND = [
    [(-168, 65), (-158, 71), (-145, 70), (-135, 69), (-125, 71), (-115, 72),
     (-105, 73), (-95, 76), (-90, 74), (-86, 69), (-84, 66), (-82, 63),
     (-79, 60), (-76, 62), (-71, 60), (-66, 61), (-61, 57), (-56, 52),
     (-59, 49), (-64, 47), (-68, 44), (-70, 42), (-73, 40), (-74, 38),
     (-76, 35), (-78, 33), (-80, 31), (-80, 27), (-81, 24), (-83, 22),
     (-85, 20), (-87, 18), (-89, 15), (-91, 14), (-93, 16), (-95, 18),
     (-97, 16), (-97, 13), (-99, 11), (-102, 10), (-105, 10), (-108, 12),
     (-111, 14), (-113, 18), (-115, 22), (-118, 26), (-121, 30), (-123, 34),
     (-124, 39), (-124, 45), (-126, 49), (-130, 53), (-136, 57), (-145, 60),
     (-155, 59), (-162, 58), (-166, 61)],
    [(-46, 60), (-38, 62), (-32, 64), (-28, 66), (-24, 68), (-21, 70),
     (-20, 73), (-22, 76), (-28, 79), (-38, 81), (-50, 80), (-56, 76),
     (-56, 71), (-54, 66), (-52, 62)],
    [(-79, 9), (-75, 10), (-70, 11), (-64, 10), (-59, 9), (-54, 6),
     (-50, 4), (-46, 0), (-42, -3), (-37, -6), (-35, -8), (-37, -11),
     (-39, -14), (-40, -18), (-41, -22), (-46, -24), (-50, -28), (-53, -32),
     (-56, -35), (-59, -38), (-62, -40), (-63, -43), (-65, -46), (-66, -49),
     (-67, -52), (-68, -55), (-70, -54), (-72, -50), (-73, -44), (-73, -38),
     (-72, -32), (-71, -27), (-70, -21), (-71, -17), (-75, -15), (-77, -11),
     (-79, -7), (-80, -4), (-79, 0), (-78, 3), (-77, 6)],
    [(-9, 37), (-9, 43), (-3, 44), (-1, 46), (-4, 48), (-1, 50), (2, 51),
     (5, 53), (7, 55), (8, 57), (6, 59), (5, 61), (7, 63), (11, 65),
     (15, 67), (20, 69), (27, 71), (35, 70), (43, 68), (52, 68), (60, 69),
     (68, 70), (76, 72), (86, 73), (96, 76), (106, 77), (114, 74),
     (122, 73), (130, 72), (138, 72), (146, 71), (154, 70), (162, 70),
     (170, 67), (178, 65), (178, 62), (170, 61), (162, 59), (159, 55),
     (156, 51), (150, 50), (143, 49), (141, 44), (140, 40), (138, 36),
     (135, 34), (131, 33), (128, 31), (126, 29), (122, 30), (120, 27),
     (121, 24), (118, 21), (112, 19), (109, 15), (107, 11), (105, 7),
     (103, 5), (100, 7), (98, 11), (96, 15), (93, 16), (91, 20), (89, 22),
     (87, 21), (85, 19), (82, 16), (80, 13), (78, 9), (77, 8), (79, 11),
     (80, 14), (77, 17), (74, 20), (72, 21), (69, 23), (66, 25), (62, 25),
     (58, 26), (54, 27), (51, 29), (49, 30), (52, 28), (55, 26), (57, 25),
     (59, 23), (58, 21), (56, 19), (54, 17), (51, 15), (48, 14), (45, 12),
     (43, 13), (42, 16), (40, 19), (39, 21), (37, 23), (35, 26), (34, 29),
     (35, 31), (36, 34), (34, 36), (31, 36), (28, 37), (26, 38), (23, 37),
     (21, 38), (19, 40), (17, 41), (15, 39), (14, 41), (13, 44), (11, 44),
     (8, 44), (6, 43), (3, 42), (1, 40), (-1, 38)],
    [(-5, 50), (-3, 51), (-2, 53), (-3, 55), (-5, 57), (-4, 58), (-2, 58),
     (-1, 56), (0, 54), (1, 52)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 36), (141, 38),
     (141, 41), (142, 44), (141, 45), (139, 43), (138, 39), (136, 35),
     (133, 33), (131, 32)],
    [(95, 5), (98, 2), (101, -1), (104, -4), (107, -6), (110, -7),
     (113, -8), (116, -8), (119, -9), (122, -10), (126, -9), (130, -4),
     (134, -3), (138, -2), (142, -3), (146, -5), (147, -8), (143, -8),
     (138, -6), (133, -4), (129, -2), (124, -1), (120, -1), (117, 0),
     (113, -2), (109, -4), (104, -5), (99, 1), (95, 3)],
    [(117, 7), (119, 10), (120, 13), (121, 16), (122, 18), (121, 17),
     (120, 13), (119, 9), (118, 7)],
    [(-6, 35), (-2, 35), (3, 37), (9, 37), (11, 34), (15, 32), (20, 32),
     (26, 31), (31, 31), (33, 30), (35, 28), (37, 24), (39, 21), (41, 17),
     (43, 13), (46, 11), (50, 11), (51, 13), (49, 15), (45, 11), (43, 8),
     (41, 3), (40, -3), (40, -8), (39, -13), (37, -17), (36, -21),
     (34, -25), (32, -28), (29, -31), (26, -34), (21, -35), (19, -34),
     (17, -31), (16, -27), (14, -22), (13, -17), (12, -13), (13, -9),
     (12, -5), (9, -1), (9, 3), (6, 4), (2, 6), (-3, 5), (-7, 4),
     (-12, 7), (-15, 10), (-17, 13), (-17, 17), (-16, 21), (-15, 25),
     (-14, 28), (-11, 30), (-9, 32)],
    [(44, -13), (46, -14), (49, -15), (50, -17), (48, -20), (47, -23),
     (46, -25), (44, -25), (43, -22), (43, -18), (44, -15)],
    [(113, -22), (114, -26), (115, -30), (116, -34), (119, -35), (123, -34),
     (127, -33), (130, -32), (132, -32), (134, -33), (136, -35), (137, -36),
     (139, -37), (141, -38), (144, -38), (147, -39), (149, -38), (151, -37),
     (153, -33), (153, -29), (153, -26), (151, -24), (148, -20), (145, -17),
     (143, -14), (142, -11), (141, -14), (140, -18), (139, -21), (138, -24),
     (136, -27), (135, -30), (133, -32), (130, -32), (126, -33), (122, -34),
     (118, -35), (115, -34), (113, -29), (113, -25)],
    [(167, -45), (169, -44), (171, -43), (173, -42), (174, -40), (176, -38),
     (175, -37), (173, -38), (172, -40), (170, -42), (168, -44), (167, -46)],
]

# pin number -> (lon, lat, dx, dy display nudge in final px)
PINS = {
    1: (30.5, 50.4, 7, -4),    # Kyiv
    2: (-3.7, 40.4, -6, 3),    # Madrid
    3: (51.5, 25.4, 5, 5),     # Lusail
    4: (11.3, 44.5, -7, -3),   # Bologna
    5: (16.4, 48.2, 2, -7),    # Vienna
    6: (34.8, 32.1, 6, 6),     # Tel Aviv
    7: (71.2, 34.9, 0, -6),    # Asadabad
    8: (93.2, 20.6, 0, 4),     # Rakhine
    9: (56.3, 26.5, -6, -5),   # Hormuz
}


def draw_map(p, x, y, w, h):
    p.rect(x, y, w, h, fill=(232, 222, 196), outline=INK, ow=1)
    lon0, lon1, lat0, lat1 = -170, 190, 78, -58

    def mx(lon):
        return x + (lon - lon0) / (lon1 - lon0) * w

    def my(lat):
        return y + (lat0 - lat) / (lat0 - lat1) * h

    for poly in LAND:
        pts = [(X(mx(lon)), X(my(lat))) for lon, lat in poly]
        p.d.polygon(pts, fill=(198, 182, 138))
    for n, (lon, lat, dx, dy) in PINS.items():
        cx, cy = mx(lon), my(lat)
        p.circle(cx, cy, 1.6, fill=INK)
        p.circle(cx + dx, cy + dy, 6.2, fill=RED, outline=WHITE, ow=1.2)
        p.text_c(cx + dx, cy + dy - 4.4, str(n), F(SANS_B, 7.8), WHITE)


# ---------------------------------------------------------------- layout

def hero(p, x, y, w, h, hd):
    p.rect(x, y, w, h, fill=hd["fill"])
    badge(p, x + 22, y + 22, hd["n"], WHITE, hd["fill"])
    p.text(x + 38, y + 14, hd["tag"], F(SANS_B, 12.5), WHITE)
    chip(p, x + w - 12, y + 12, hd["chip"])
    cy = y + 40
    if "headline" in hd:
        cy = block(p, x + 14, cy, hd["headline"], F(SANS_B, 19), w - 28, 22, WHITE)
        cy += 1
    for txt, size in hd["big"]:
        p.text(x + 14, cy, txt, F(SERIF_B, size), CREAM)
        cy += size + 5
    cy = block(p, x + 14, cy + 1, hd["body"], F(SANS, 10), w - 28, 12.8,
               (238, 238, 240))
    if "prov" in hd:
        cy += 4
        lines = wrap(p, hd["prov"], F(SANS, 9.3), w - 36)
        ph = len(lines) * 12 + 9
        p.rect(x + 12, cy, w - 24, ph, fill=WHITE)
        ly = cy + 4.5
        for ln in lines:
            p.text(x + 18, ly, ln, F(SANS, 9.3), INK)
            ly += 12
        cy += ph
    cy += 4
    block(p, x + 14, cy, hd["why"], F(SANS_B, 9.8), w - 28, 12.8, (255, 214, 150))
    p.text(x + 14, y + h - 17, hd["src"], F(SANS_B, 8.3), (200, 200, 208))


def card(p, x, y, w, h, cd):
    p.rect(x, y, w, h, fill=CARD, outline=INK, ow=1)
    badge(p, x + 19, y + 19, cd["n"], INK, WHITE)
    p.text(x + 34, y + 12, cd["tag"], F(SANS_B, 9.3), RED)
    chip(p, x + w - 9, y + 9, cd["chip"])
    cy = block(p, x + 11, y + 34, cd["head"], F(SANS_B, 13), w - 22, 15.5, INK)
    cy += 1
    block(p, x + 11, cy, cd["body"], F(SANS, 9.8), w - 22, 12.6, (40, 40, 46))


def build(path):
    img = Image.new("RGB", (W * S, H * S), PAPER)
    p = Pen(img)
    M = 24                      # margin
    CW = W - 2 * M              # content width 976

    # kicker
    p.text(M, 11, "THE WORLD IN ONE DAY", F(SANS_B, 13), RED)
    p.text_r(W - M, 11, "37 DATED STORIES", F(SANS_B, 13), RED)
    p.line(M, 32, CW, INK, 2.2)

    # masthead — shrink serif to fit
    size = 60
    while p.width("SUNDAY 29 NOVEMBER 2026", F(SERIF_B, size)) > CW and size > 30:
        size -= 1
    p.text_c(W / 2, 38, "SUNDAY 29 NOVEMBER 2026", F(SERIF_B, size), INK)
    y = 38 + size + 8

    # strapline
    p.text(M, y, "Spain's right wins · Kyiv's real bulletin · Antonelli takes Qatar",
           F(SANS_B, 15), INK)
    p.text_r(W - M, y + 1, "10 REGIONS · 11 FIELDS", F(SANS_B, 11.5), GREY)
    y += 22
    p.line(M, y, CW, RED, 2.2)
    y += 6

    # numbers strip
    nh = 48
    p.rect(M, y, CW, nh, fill=INK)
    cell = CW / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + cell * i + cell / 2
        p.text_c(cx, y + 3, num, F(SERIF_B, 23), CREAM)
        for j, ln in enumerate(lab.split("\n")):
            p.text_c(cx, y + 30 + j * 9.5, ln, F(SANS_B, 7.4), (196, 196, 204))
        if i:
            p.d.line([X(M + cell * i), X(y + 6), X(M + cell * i), X(y + nh - 6)],
                     fill=(90, 90, 100), width=X(1))
    y += nh + 5

    # region strip + timeline
    p.text_c(W / 2, y, REGIONS, F(SANS_B, 10.3), RED)
    y += 17
    p.rect(M, y, CW, 20, fill=INK)
    p.text_c(W / 2, y + 4.2, TIMELINE, F(SANS_B, 9.8), CREAM)
    y += 27

    # heroes
    hh = 262
    hw = (CW - 24) / 3
    for i, hd in enumerate(HEROES):
        hero(p, M + i * (hw + 12), y, hw, hh, hd)
    y += hh + 8

    # cards row 1
    ch = 106
    cw3 = (CW - 24) / 3
    for i, cd in enumerate(CARDS[:3]):
        card(p, M + i * (cw3 + 12), y, cw3, ch, cd)
    y += ch + 8

    # cards row 2 + map
    cw4 = (CW - 36) / 4
    for i, cd in enumerate(CARDS[3:]):
        card(p, M + i * (cw4 + 12), y, cw4, ch, cd)
    mx = M + 3 * (cw4 + 12)
    p.rect(mx, y, cw4, ch, fill=CARD, outline=INK, ow=1)
    p.text(mx + 10, y + 7, "WHERE IT HAPPENED", F(SANS_B, 10.5), RED)
    draw_map(p, mx + 8, y + 26, cw4 - 16, 58)
    p.text(mx + 10, y + ch - 16, "pins = pictured stories 1–9", F(SANS, 8.6), GREY)
    y += ch + 10

    # ALSO
    p.line(M, y, CW, INK, 1.6)
    y += 5
    p.text(M, y, "ALSO ON SUNDAY 29 NOVEMBER", F(SANS_B, 13.5), INK)
    p.text_r(W - M, y + 1, "28 MORE DATED STORIES · EVERY ITEM NAMES ITS SOURCE",
             F(SANS_B, 9.3), GREY)
    y += 20
    colw = (CW - 24) / 3
    cols = [ALSO[0:9], ALSO[9:18], ALSO[18:25]]
    bottom = y
    for ci, items in enumerate(cols):
        cx = M + ci * (colw + 12)
        cy = y
        for n, lead, rest in items:
            full = "%d %s %s" % (n, lead, rest)
            for ln in wrap(p, full, F(SANS, 9.2), colw):
                p.text(cx, cy, ln, F(SANS, 9.2), (40, 40, 46))
                cy += 10.6
            cy += 2.2
        bottom = max(bottom, cy)
    y = bottom + 6

    # DATE CHECK
    p.rect(M, y, CW, 62, fill=(250, 236, 224), outline=RED, ow=1.4)
    p.text(M + 10, y + 6, "DATE CHECK — NOT SUNDAY, NOT PRINTED AS SUNDAY",
           F(SANS_B, 11), RED)
    tcol = (CW - 30) / 2
    for i, t in enumerate(TRAPS):
        tx = M + 10 + (i % 2) * (tcol + 10)
        ty = y + 25 + (i // 2) * 12.5
        p.text(tx, ty, "▪ " + t, F(SANS, 8.8), INK)
    y += 70

    # HOW SURE footer
    p.line(M, y, CW, INK, 1.6)
    y += 7
    fx = M
    p.text(fx, y, "HOW SURE:  ", F(SANS_B, 9.8), INK)
    fx += p.width("HOW SURE:  ", F(SANS_B, 9.8))
    legend = [("CONFIRMED", " several outlets · "), ("OFFICIAL", " one side's own count · "),
              ("REPORTED", " one outlet's account · "), ("CLAIM", " one side's word, unverified")]
    for lab, rest in legend:
        p.text(fx, y, lab, F(SANS_B, 9.8), CHIP_FILL[lab])
        fx += p.width(lab, F(SANS_B, 9.8))
        p.text(fx, y, rest, F(SANS, 9.8), INK)
        fx += p.width(rest, F(SANS, 9.8))

    img = img.resize((W, H), Image.LANCZOS)
    img.save(path, "PNG")
    return path


if __name__ == "__main__":
    build("/output/entry.png")
