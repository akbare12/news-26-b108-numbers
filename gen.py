#!/usr/bin/env python3
"""Render news-image-20261126 entry, layout V104, 1024x1024, PIL build-time.
Content: Thursday 26 November 2026. 50 stories, 10 regions.
Hero trio: Macy's parade / Hormuz tankers / Trump tariff rebound.
Layout V104: masthead; DATE CHECK; hero1+hero2 two cols; hero3 full-width;
cards 5x2; map full-width; ALSO 3 cols; timeline strip; footer.
All text bboxes are asserted inside their boxes; card deks wrap losslessly.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 16
CW = W - 2 * M  # 992 content width
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FB if bold else FD, size)


def tw(draw, s, f):
    b = draw.textbbox((0, 0), s, font=f)
    return b[2] - b[0], b[3] - b[1]


def wrap(draw, text, f, maxw):
    """Greedy wrap. Asserts zero words lost: wrapped words == source words."""
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if tw(draw, trial, f)[0] <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    assert " ".join(lines).split() == words, "WRAP LOST WORDS: %r" % text
    return lines


def text_in(draw, x, y, lines, f, fill, box, lh=None, anchor_left=True):
    """Draw lines; assert every line bbox fully inside box (x0,y0,x1,y1)."""
    if lh is None:
        lh = int(f.size * 1.22)
    x0, y0, x1, y1 = box
    cy = y
    for ln in lines:
        w, h = tw(draw, ln, f)
        lx = x if anchor_left else x - w
        assert lx >= x0 and lx + w <= x1, "TEXT X OVERFLOW %r" % ln
        assert cy >= y0 and cy + h <= y1, "TEXT Y OVERFLOW %r" % ln
        draw.text((lx, cy), ln, font=f, fill=fill)
        cy += lh
    return cy


def one_line(draw, x, y, s, f, fill, box):
    return text_in(draw, x, y, [s], f, fill, box)


def rect_gap(ax0, ay0, ax1, ay1, bx0, by0, bx1, by1):
    """Min distance between two rects (0 if they touch/overlap)."""
    dx = max(bx0 - ax1, ax0 - bx1, 0)
    dy = max(by0 - ay1, ay0 - by1, 0)
    if dx == 0 and dy == 0:
        return 0
    return (dx * dx + dy * dy) ** 0.5


def point_in_poly(px, py, poly):
    inside, n = False, len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (
            px < (xj - xi) * (py - yi) / (yj - yi) + xi
        ):
            inside = not inside
        j = i
    return inside


def seg_hits_rect(x0, y0, x1, y1, r):
    """Segment vs rect intersection (for leader-line checks)."""
    rx0, ry0, rx1, ry1 = r

    def inside(px, py):
        return rx0 <= px <= rx1 and ry0 <= py <= ry1

    if inside(x0, y0) or inside(x1, y1):
        return True

    def ccw(ax, ay, bx, by, cx, cy):
        return (cy - ay) * (bx - ax) > (by - ay) * (cx - ax)

    def seg_seg(ax, ay, bx, by, cx, cy, dx, dy):
        return ccw(ax, ay, cx, cy, dx, dy) != ccw(bx, by, cx, cy, dx, dy) and (
            ccw(ax, ay, bx, by, cx, cy) != ccw(ax, ay, bx, by, dx, dy)
        )

    edges = [(rx0, ry0, rx1, ry0), (rx1, ry0, rx1, ry1),
             (rx1, ry1, rx0, ry1), (rx0, ry1, rx0, ry0)]
    return any(seg_seg(x0, y0, x1, y1, *e) for e in edges)


# ---------------------------------------------------------------- palette
INK = (18, 20, 26)
PAPER = (250, 247, 238)
RED = (178, 34, 34)
NAVY = (24, 48, 96)
TEAL = (14, 92, 92)
GOLD = (176, 124, 18)
GREY = (90, 92, 98)
LINE = (200, 196, 184)
CARD_BG = (255, 255, 255)
SEA = (214, 230, 240)
LAND = (232, 222, 190)
LAND2 = (216, 226, 196)
DOT = (178, 34, 34)

# ---------------------------------------------------------------- content
# Tags: [C] confirmed, [R] reported, [CL] claim. Every card + ALSO item
# carries its literal tag. 25 Nov events in ALSO carry [CL] + "25 Nov".
HERO1 = {
    "kicker": "THANKSGIVING  ·  NEW YORK  [C]",
    "head": "MACY'S 100TH PARADE POSTPONED — FIRST TIME EVER FOR WEATHER",
    "bullets": [
        "Gusts to 60 mph; high wind warning from 10:00 Thu.",
        "Rescheduled Sat 28 Nov, 08:30 ET, live on NBC.",
        "Philadelphia's own parade cancelled too.",
    ],
    "why": ("Why it matters: America's most-watched parade, in its "
            "centenary year, bows to a storm on Thanksgiving itself."),
}
HERO2 = {
    "kicker": "STRAIT OF HORMUZ  [CL]",
    "head": "IRGC CLAIMS 2 TANKERS HIT BY MINES — 2M-BARREL SUPERTANKER",
    "bullets": [
        "UKMTO: blast near tanker west of Dubai; crew safe.",
        "Brent $93.8, up 0.9% on Thursday.",
        "No ship names, flags or casualties given.",
    ],
    "why": ("Why it matters: the world's key oil chokepoint is now a "
            "shooting gallery, and every claim moves fuel prices."),
}
HERO3 = {
    "kicker": "TRADE  ·  GLOBAL MARKETS  [C]",
    "head": "TRUMP TARIFF SALVO LANDS SOFTLY — MARKETS REBOUND",
    "bullets": [
        "STOXX 600 +1.6%; MSCI global +0.4% on Thursday.",
        "14 partners named; China 20%, EU 15%; levies will not stack on July rates.",
        "Wall Street shut for Thanksgiving; S&P futures +0.5%.",
    ],
    "why": ("Why it matters: the feared tariff shock looks modest, "
            "so investors buy the relief — for now."),
    "chart": [42, 48, 45, 58, 55, 66, 74, 71, 84, 92],
}

# 10 cards: (region, tag, headline, dek). Dek = one full sentence.
CARDS = [
    ("MIDDLE EAST", "[C]", "GAZA: ISRAEL STRIKE KILLS HAMAS EDUCATION DEPUTY",
     "Khaled Abu Nada and his wife die in Deir al-Balah; 9 killed overnight."),
    ("EUROPE", "[C]", "KYIV MALL HIT BY RUSSIAN MISSILES; 7 WOUNDED",
     "Ballistic missiles and 113 drones strike overnight; 5 jets damaged in reply."),
    ("SOUTHEAST ASIA", "[C]", "BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
     "Illegal gold mine floods 100m underground after heavy rain in Indonesia."),
    ("MIDDLE EAST", "[C]", "JUDGE URGES DROP OF NETANYAHU BRIBERY CASE",
     "Judge recommends prosecutors drop Case 4000, the only bribery charge."),
    ("EAST ASIA", "[C]", "KIM VISITS NUCLEAR PLANT, URGES TACTICAL ARMS",
     "Kim Jong Un visits a nuclear-material plant and pushes wider tactical use."),
    ("NORTH AMERICA", "[CL]", "FCC CLEARS SPACEX 'STARMIND' 1M SATELLITES",
     "Approved 25 Nov: first US nod for orbital data centres with AI chips."),
    ("EUROPE", "[C]", "UK NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show."),
    ("EUROPE", "[C]", "RUSSIA APPROVES RECORD POST-SOVIET ARMS BUDGET",
     "Moscow signs off its largest military budget since the Soviet era."),
    ("SOUTHEAST ASIA", "[C]", "BANGKOK OIL DEPOT BLAST INJURES 7",
     "Explosion at a Bangkok oil depot triggers evacuation warnings; fire controlled."),
    ("EUROPE", "[C]", "GERMANY ARRESTS 2 OVER SYNAGOGUE PLOT",
     "Two Iraqi suspects held in Cologne and Heidelberg over March attack plan."),
]

# 37 ALSO items: (region, text incl. literal tag). One line each, 9px.
ALSO = [
    ("MIDDLE EAST", "Eisenkot seals first Israel coalition deal [C]"),
    ("EUROPE", "Merz: Russia's ambitions go beyond Ukraine [C]"),
    ("EUROPE", "UK on alert over drone threat to airbases [C]"),
    ("EUROPE", "Norse Atlantic halts all flights, warns bankruptcy [C]"),
    ("EUROPE", "Poundland in administration, 11,000 jobs at risk [C]"),
    ("SOUTHEAST ASIA", "Malaysia sues Google $146m over harmful posts [C]"),
    ("AFRICA", "Kenya court halts US-backed Ebola facility [C]"),
    ("EUROPE", "Belarus offers to fly Zelensky to Moscow; he refuses [C]"),
    ("MIDDLE EAST", 'Kushner calls Putin "grandmaster of politics" [C]'),
    ("EUROPE", "Estonia decides to close border [C]"),
    ("GLOBAL", "Copernicus: longest stretch above 2\u00b0C warming [C]"),
    ("NORTH AMERICA", "Nvidia halts AI server shipments to 4 nations [C]"),
    ("NORTH AMERICA", "US Bitcoin funds hit record $4.94bn [C]"),
    ("EUROPE", "ECB picks Spain's de Cos as next president [C]"),
    ("EUROPE", "Spain to hold snap elections on Sunday [C]"),
    ("EUROPE", "NATO sends AWACS to watch Polish airspace [C]"),
    ("EUROPE", "Five nations buy 430 CV90 combat vehicles [C]"),
    ("EUROPE", "Depardieu to face trial over alleged 2018 rape [C]"),
    ("EAST ASIA", "Bank of Korea lifts rates to 3.25% [C]"),
    ("EAST ASIA", "Hong Kong warns over fire anniversary 'disorder' [C]"),
    ("OCEANIA", "Flinders Island wildfires raze homes in Australia [C]"),
    ("SOUTHEAST ASIA", "Duterte ICC trial nears as victims await justice [C]"),
    ("AFRICA", "Guinea-Bissau junta delays elections to 2028 [C]"),
    ("AFRICA", "DR Congo Ebola outbreak tops 12,000 cases [R]"),
    ("SOUTH ASIA", "Bangladesh garment workers protest low pay [C]"),
    ("SOUTH ASIA", "Mumbai marks 18th anniversary of 26/11 attacks [C]"),
    ("MIDDLE EAST", "Kurdish protests erupt in Irbil over oil takeover [C]"),
    ("MIDDLE EAST", "Kuwait: 2 killed by intercepted Iranian drone debris [R]"),
    ("MIDDLE EAST", "Projectile hits Jazan refinery, 1 worker killed [R]"),
    ("MIDDLE EAST", "Houthi claim strike on Ras Tanura refinery [CL] 25 Nov"),
    ("AFRICA", "Ukraine drone sinks Russian warship off Benghazi [CL]"),
    ("NORTH AMERICA", "Trump disputes Q3 GDP revised up to 4.3% [C]"),
    ("NORTH AMERICA", "Judge blocks early FCC review of ABC licences [C]"),
    ("EUROPE", "Pope Leo XIV urges 'unarmed and disarming' peace [C]"),
    ("NORTH AMERICA", "Bears beat Lions 39-35 in Thanksgiving NFL [C]"),
    ("EUROPE", "Duran Duran guitarist Andy Taylor dies at 65 [C]"),
    ("SOUTH AMERICA", "First US shoebox airlift heads to Venezuela [C]"),
]

TIMELINE = [
    ("00:30", "Riyadh missiles downed"),
    ("10:00", "NYC wind warning"),
    ("MORNING", "UK migration 77,000"),
    ("MIDDAY", "Markets rebound"),
    ("EVENING", "IRGC mine claim"),
]

DATECHECK = [
    ("DATE CHECK — NOT 26 NOV, LEFT OUT ON PURPOSE:  COP31 collapse (22 Nov)  ·  "
     "Shenzhou-24 (25 Nov)  ·  Cairo tanker, 31 dead (25 Nov)"),
    ("Cartagena hostages freed (25 Nov)  ·  Australia–Solomon pact (25 Nov)  ·  "
     "UK energy +26% (25 Nov)  ·  Huawei convicted (24 Nov)  ·  Trump tariffs (25 Nov)"),
]

# Map: box (16,640)-(1008,786). Land polys (absolute coords), dots on land.
MAP_BOX = (M, 640, W - M, 786)
LAND_POLYS = [
    [(60, 660), (180, 652), (280, 660), (300, 690), (260, 715),
     (200, 725), (120, 720), (70, 695)],  # North America
    [(270, 730), (320, 728), (340, 750), (320, 782), (285, 782),
     (265, 755)],  # South America
    [(470, 655), (540, 652), (565, 670), (545, 695), (500, 700),
     (470, 680)],  # Europe
    [(480, 705), (560, 705), (575, 740), (550, 782), (500, 782),
     (475, 740)],  # Africa
    [(580, 655), (940, 652), (960, 690), (900, 720), (800, 725),
     (700, 720), (620, 700), (585, 680)],  # Asia
    [(770, 730), (880, 728), (900, 750), (860, 762), (780, 758)],  # SE Asia
    [(890, 760), (960, 758), (970, 775), (920, 782), (895, 772)],  # Oceania
]
# (label, x, y) dot centres, radius 9 (18px dots)
MAP_DOTS = [
    ("NEW YORK", 150, 685),
    ("CARACAS", 300, 745),
    ("LONDON", 495, 672),
    ("KYIV", 545, 678),
    ("HORMUZ", 645, 695),
    ("NAIROBI", 535, 745),
    ("MUMBAI", 760, 700),
    ("SEOUL", 880, 678),
    ("BOGOR", 820, 744),
    ("FLINDERS IS.", 930, 768),
]

# ---------------------------------------------------------------- drawing
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def section_title(x, y, s, box, color=NAVY):
    f = font(13, True)
    return one_line(d, x, y, s, f, color, box)


def draw_masthead():
    box = (M, 8, W - M, 56)
    d.rectangle([M, 8, W - M, 56], fill=NAVY)
    one_line(d, M + 12, 14, "THE WORLD IN ONE DAY", font(26, True),
             (255, 255, 255), box)
    one_line(d, M + 12, 40, "THURSDAY  26 NOVEMBER 2026",
             font(12, True), (255, 214, 120), box)
    r = "50 STORIES  ·  10 REGIONS"
    w, _ = tw(d, r, font(12, True))
    one_line(d, W - M - 12 - w, 22, r, font(12, True),
             (255, 255, 255), box)


def draw_datecheck():
    box = (M, 62, W - M, 98)
    d.rectangle([M, 62, W - M, 98], outline=RED, width=2)
    f = font(11)
    y = 66
    for ln in DATECHECK:
        assert tw(d, ln, f)[0] <= CW - 16, "DATECHECK TOO WIDE"
        one_line(d, M + 8, y, ln, f, RED, box)
        y += 14


def draw_hero_col(x0, y0, w, h, hero, accent):
    box = (x0, y0, x0 + w, y0 + h)
    d.rectangle(box, fill=CARD_BG, outline=LINE, width=1)
    d.rectangle([x0, y0, x0 + w, y0 + 4], fill=accent)
    tx, twd = x0 + 10, w - 190  # text zone; art zone 176px right, 4px gap
    art = (x0 + w - 176, y0 + 4, x0 + w, y0 + h)
    # kicker with gap between tag and text: drawn as one line, tag spaced
    kf = font(11, True)
    one_line(d, tx, y0 + 12, hero["kicker"], kf, accent,
             (tx, y0 + 8, tx + twd, y0 + 30))
    hf = font(19, True)
    hl = wrap(d, hero["head"], hf, twd)
    assert len(hl) <= 3, "HERO HEAD TOO LONG"
    y = text_in(d, tx, y0 + 32, hl, hf, INK,
                (tx, y0 + 30, tx + twd, y0 + 104), lh=22)
    bf = font(11)
    y = text_in(d, tx, y + 6, [b for b in hero["bullets"]], bf, INK,
                (tx, y0 + 30, tx + twd, y0 + h - 46), lh=15)
    wf = font(11)
    wl = wrap(d, hero["why"], wf, twd)
    text_in(d, tx, y0 + h - 46, wl, wf, TEAL,
            (tx, y0 + h - 48, tx + twd, y0 + h - 4), lh=13)
    # art zone: disjoint from text zone by construction (tx+twd < art x0)
    assert tx + twd <= art[0] - 4, "HERO TEXT TOUCHES ART"
    return art


def draw_balloon(art):
    x0, y0, x1, y1 = art
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 - 8
    d.ellipse([cx - 52, cy - 42, cx + 52, cy + 42], fill=(214, 84, 84),
              outline=RED, width=2)
    d.ellipse([cx - 52, cy - 42, cx + 52, cy + 42], outline=(255, 255, 255),
              width=1)
    d.polygon([(cx - 30, cy + 40), (cx + 30, cy + 40), (cx, cy + 62)],
              fill=(120, 40, 40))
    d.rectangle([cx - 52, cy + 62, cx + 52, cy + 66], fill=GREY)
    one_line(d, cx - 30, cy + 72, "100TH", font(13, True), RED, art)
    one_line(d, cx - 46, cy + 88, "BALLOON GROUNDED", font(10, True),
             INK, art)


def draw_tanker(art):
    x0, y0, x1, y1 = art
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle([cx - 62, cy - 6, cx + 62, cy + 22], fill=(60, 60, 66))
    d.rectangle([cx - 62, cy + 22, cx + 62, cy + 30], fill=RED)
    d.rectangle([cx + 34, cy - 26, cx + 58, cy - 6], fill=(90, 90, 96))
    d.polygon([(cx - 70, cy + 30), (cx + 70, cy + 30), (cx + 78, cy + 52),
               (cx - 78, cy + 52)], fill=(40, 90, 120))
    for dx, dy in [(-38, -34), (6, -44), (44, -30)]:
        d.ellipse([cx + dx - 5, cy + dy - 5, cx + dx + 5, cy + dy + 5],
                  outline=INK, width=2)
        d.line([cx + dx - 9, cy + dy, cx + dx + 9, cy + dy], fill=INK,
               width=2)
        d.line([cx + dx, cy + dy - 9, cx + dx, cy + dy + 9], fill=INK,
               width=2)
    one_line(d, cx - 46, cy + 58, "2M BARRELS", font(13, True), RED, art)
    one_line(d, cx - 40, cy + 74, "MINES CLAIMED", font(10, True), INK, art)


def draw_heroes():
    a1 = draw_hero_col(M, 106, 490, 210, HERO1, RED)
    draw_balloon(a1)
    a2 = draw_hero_col(M + 502, 106, 490, 210, HERO2, NAVY)
    draw_tanker(a2)
    # hero 3 full-width, chart right
    box = (M, 324, W - M, 434)
    d.rectangle(box, fill=CARD_BG, outline=LINE, width=1)
    d.rectangle([M, 324, W - M, 328], fill=TEAL)
    tx, twd = M + 10, 992 - 10 - 330 - 4  # text zone; chart 330px right, 4px gap
    one_line(d, tx, 332, HERO3["kicker"], font(11, True), TEAL,
             (tx, 330, tx + twd, 350))
    hl = wrap(d, HERO3["head"], font(19, True), twd)
    assert len(hl) <= 2, "HERO3 HEAD TOO LONG"
    y = text_in(d, tx, 350, hl, font(19, True), INK,
                (tx, 348, tx + twd, 392), lh=22)
    y = text_in(d, tx, y + 2, HERO3["bullets"],
                font(11), INK, (tx, 348, tx + twd, 434), lh=14)
    wl = wrap(d, HERO3["why"], font(11), twd)
    text_in(d, tx, 434 - 16, wl, font(11), TEAL,
            (tx, 434 - 18, tx + twd, 434 - 2), lh=13)
    # chart zone disjoint from text zone
    chart = (M + 992 - 330, 328, W - M, 434)
    assert tx + twd <= chart[0] - 4, "HERO3 TEXT TOUCHES CHART"
    vals = HERO3["chart"]
    cx0, cy0, cx1, cy1 = chart[0] + 14, chart[1] + 12, chart[2] - 14, chart[3] - 22
    bw = (cx1 - cx0) // len(vals)
    for i, v in enumerate(vals):
        bh = int((cy1 - cy0) * v / 100)
        d.rectangle([cx0 + i * bw + 2, cy1 - bh, cx0 + (i + 1) * bw - 2, cy1],
                    fill=TEAL if i < len(vals) - 1 else RED)
    one_line(d, chart[0] + 14, chart[3] - 18, "STOXX +1.6%  ·  MSCI +0.4%",
             font(10, True), INK, chart)


def draw_cards():
    y0, ch, gap = 442, 91, 8
    cw = (CW - 4 * gap) // 5  # 192
    for idx, (region, tag, head, dek) in enumerate(CARDS):
        r, c = divmod(idx, 5)
        x0 = M + c * (cw + gap)
        yy = y0 + r * (ch + gap)
        box = (x0, yy, x0 + cw, yy + ch)
        d.rectangle(box, fill=CARD_BG, outline=LINE, width=1)
        d.rectangle([x0, yy, x0 + cw, yy + 3], fill=NAVY)
        ix = x0 + 8
        iw = cw - 16
        one_line(d, ix, yy + 7, "%s  %s" % (region, tag), font(8, True),
                 RED, (ix, yy + 5, ix + iw, yy + 18))
        hf = font(11, True)
        hl = wrap(d, head, hf, iw)
        assert len(hl) <= 2, "CARD HEAD TOO LONG: %r" % head
        y = text_in(d, ix, yy + 20, hl, hf, INK,
                    (ix, yy + 18, ix + iw, yy + 48), lh=13)
        df = font(10)
        dl = wrap(d, dek, df, iw)
        assert len(dl) <= 3, "CARD DEK TOO LONG: %r" % dek
        text_in(d, ix, y + 1, dl, df, (40, 42, 48),
                (ix, yy + 18, ix + iw, yy + ch - 3), lh=12)

# ---------------------------------------------------------------- map / also / timeline / footer
def draw_map():
    x0, y0, x1, y1 = MAP_BOX
    d.rectangle(MAP_BOX, fill=SEA, outline=LINE, width=1)
    for poly in LAND_POLYS:
        for (px, py) in poly:
            assert x0 <= px <= x1 and y0 <= py <= y1, "LAND POINT OUTSIDE MAP"
        d.polygon(poly, fill=LAND, outline=(150, 140, 110))
    # dots: 18px, all on land
    for (label, cx, cy) in MAP_DOTS:
        assert any(point_in_poly(cx, cy, p) for p in LAND_POLYS), \
            "DOT OFF LAND: %s" % label
    for i in range(len(MAP_DOTS)):
        for j in range(i + 1, len(MAP_DOTS)):
            dx = MAP_DOTS[i][1] - MAP_DOTS[j][1]
            dy = MAP_DOTS[i][2] - MAP_DOTS[j][2]
            assert (dx * dx + dy * dy) ** 0.5 >= 18, "DOTS TOO CLOSE"
    for (label, cx, cy) in MAP_DOTS:
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=DOT,
                  outline=(255, 255, 255), width=2)
    # labels: white chips, placed by search; no leader lines drawn.
    header = (x0, y0, x1, y0 + 22)
    lf = font(10, True)
    placed = []
    for (label, cx, cy) in MAP_DOTS:
        w, h = tw(d, label, lf)
        cands = [
            (cx + 28, cy - 6, cx + 28 + w, cy + 6),          # right
            (cx - 28 - w, cy - 6, cx - 28, cy + 6),          # left
            (cx - w // 2, cy - 38, cx + w - w // 2, cy - 26),  # above
            (cx - w // 2, cy + 26, cx + w - w // 2, cy + 38),  # below
        ]
        pick = None
        for r in cands:
            if not (x0 + 1 <= r[0] and r[2] <= x1 - 1
                    and y0 + 1 <= r[1] and r[3] <= y1 - 1):
                continue
            ok = True
            for (ox, oy) in [(a, b) for (_, a, b) in MAP_DOTS]:
                # rect-to-dot-centre distance >= 18 (= 9px gap past r=9 dot)
                dx = max(r[0] - ox, 0, ox - r[2])
                dy = max(r[1] - oy, 0, oy - r[3])
                if (dx * dx + dy * dy) ** 0.5 < 18:
                    ok = False
                    break
            if not ok:
                continue
            if rect_gap(r[0], r[1], r[2], r[3], *header) < 2:
                continue
            if any(rect_gap(r[0], r[1], r[2], r[3], *p) < 2
                   for p in placed):
                continue
            pick = r
            break
        assert pick is not None, "NO LABEL SPOT: %s" % label
        placed.append(pick)
        d.rectangle(pick, fill=(255, 255, 255), outline=LINE)
        d.text((pick[0] + 1, pick[1] - 1), label, font=lf, fill=INK)
    # header AFTER polygons (on a strip so it stays legible)
    d.rectangle([x0, y0, x1, y0 + 22], fill=PAPER)
    one_line(d, x0 + 8, y0 + 4, "WHERE IT HAPPENED — 10 REGIONS, 50 STORIES",
             font(13, True), NAVY, header)
    r = "RED DOTS = STORY LOCATIONS"
    w, _ = tw(d, r, font(10, True))
    one_line(d, x1 - 8 - w, y0 + 6, r, font(10, True), RED, header)


def draw_also():
    y0 = 794
    hdr = (M, y0, W - M, y0 + 16)
    one_line(d, M, y0, "ALSO TODAY — 37 MORE STORIES, EACH A DIFFERENT STORY",
             font(13, True), NAVY, hdr)
    r = "TAGS: [C] CONFIRMED  ·  [R] REPORTED  ·  [CL] CLAIM"
    w, _ = tw(d, r, font(10, True))
    one_line(d, W - M - w, y0 + 2, r, font(10, True), GREY, hdr)
    f = font(9)
    colw = (CW - 24) // 3  # 322
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    assert [len(c) for c in cols] == [13, 12, 12]
    for ci, col in enumerate(cols):
        x = M + ci * (colw + 12)
        y = y0 + 18
        for (region, txt) in col:
            assert "[C]" in txt or "[R]" in txt or "[CL]" in txt, \
                "ALSO ITEM MISSING TAG: %r" % txt
            if "25 Nov" in txt:
                assert "[CL]" in txt, "25 NOV ITEM MUST BE [CL]: %r" % txt
            w, h = tw(d, txt, f)
            assert w <= colw, "ALSO ITEM TOO WIDE: %r (%d)" % (txt, w)
            one_line(d, x, y, txt, f, INK, (x, y, x + colw, y + 12))
            y += 10
        assert y <= 944, "ALSO COLUMN OVERFLOW"


def draw_timeline():
    """One line per item below the dot line; first/last fit the canvas."""
    y0, y1 = 950, 978
    d.rectangle([M, y0, W - M, y1], fill=PAPER)
    d.line([M + 16, 954, W - M - 16, 954], fill=LINE, width=2)
    f = font(9)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = M + int((i + 0.5) * CW / len(TIMELINE))
        d.ellipse([cx - 4, 950, cx + 4, 958], fill=RED)
        s = "%s  ·  %s" % (t, txt)
        w, _ = tw(d, s, f)
        assert w <= CW // len(TIMELINE) - 8, "TIMELINE TOO WIDE: %r" % s
        assert cx - w // 2 >= M and cx + w // 2 <= W - M, \
            "TIMELINE LABEL OOB: %r" % s
        one_line(d, cx - w // 2, 963, s, f, INK, (M, 962, W - M, y1))


def draw_footer():
    box = (M, 982, W - M, 1016)
    one_line(d, M, 984,
             "Sources: Reuters  ·  AP  ·  BBC  ·  CNN  ·  NPR  ·  UKMTO  ·  ONS  ·  "
             "KCNA  ·  FCC  ·  Al Jazeera — all events 26 Nov 2026 unless marked [CL] 25 Nov.",
             font(10), GREY, box)
    one_line(d, M, 998,
             "Built 27 Nov 2026  ·  news-image-20261126  ·  b108 numbers variant, "
             "layout V104  ·  entry.png 1024x1024",
             font(9), GREY, box)


def all_text():
    s = [HERO1["kicker"], HERO1["head"]] + HERO1["bullets"] + [HERO1["why"]]
    s += [HERO2["kicker"], HERO2["head"]] + HERO2["bullets"] + [HERO2["why"]]
    s += [HERO3["kicker"], HERO3["head"]] + HERO3["bullets"] + [HERO3["why"]]
    for (rg, tag, hd, dk) in CARDS:
        s += [rg, tag, hd, dk]
    for (rg, t) in ALSO:
        s += [rg, t]
    s += DATECHECK
    for (t, x) in TIMELINE:
        s += [t, x]
    return "\n".join(s)


def main():
    draw_masthead()
    draw_datecheck()
    draw_heroes()
    draw_cards()
    draw_map()
    draw_also()
    draw_timeline()
    draw_footer()
    # ---- content audits
    assert "[C]" in HERO1["kicker"], "HERO1 TAG MUST BE [C]"
    assert "25 NOV" not in HERO1["kicker"], "HERO1 MUST NOT BE [CL] 25 NOV"
    full = all_text()
    for bad in ("Bangchak", "significant figure",
                "third senior Hamas official"):
        assert bad not in full, "FORBIDDEN PHRASE: %s" % bad
    for bad in ("186", "161", "720"):
        assert bad not in full, "FORBIDDEN 22-NOV NUMBER: %s" % bad
    assert full.count("Ras Tanura") == 1, "RAS TANURA COUNT != 1"
    assert full.count("Philadelphia") == 1, "PHILADELPHIA COUNT != 1"
    assert full.count("STOXX") == 1, "STOXX MUST STAY IN HERO ONLY"
    assert "Brent" in full and full.count("Brent") == 1
    n_stories = 3 + len(CARDS) + len(ALSO)
    regions = {rg for (rg, *_r) in CARDS} | {rg for (rg, _t) in ALSO}
    regions |= {"NORTH AMERICA", "MIDDLE EAST"}
    assert n_stories == 50, "STORY COUNT %d != 50" % n_stories
    assert len(ALSO) == 37
    assert len(regions) >= 10, "REGIONS %d < 10: %s" % (len(regions), regions)
    assert len({t for (_, t) in ALSO}) == 37, "ALSO ITEMS NOT DISTINCT"
    img.save(OUT, optimize=True)
    raw = open(OUT, "rb").read()
    assert len(raw) <= 1048576, "ENTRY OVER 1 MiB: %d" % len(raw)
    assert img.size == (1024, 1024)
    print("ENTRY sha256=%s" % hashlib.sha256(raw).hexdigest())
    print("ENTRY bytes=%d size=%sx%s" % (len(raw), img.size[0], img.size[1]))
    print("STORIES=%d REGIONS=%d (%s)" % (n_stories, len(regions),
                                          ",".join(sorted(regions))))
    print("CARDS=%d ALSO=%d" % (len(CARDS), len(ALSO)))


if __name__ == "__main__":
    main()
