#!/usr/bin/env python3
"""Build-time renderer for news-image-20261128 variant 2 (DENSE).

Draws a 1024x1024 infographic of Saturday 28 November 2026 world news:
44 dated stories, 10 regions, world map with numbered dots, UTC timeline,
date-check audit. Deterministic: fixed text, fonts and geometry; no clock,
no randomness, no network. Run: python3 render.py  -> writes entry.png
beside this file. Pillow + DejaVu Sans, build-time only.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (11, 29, 58)
PANEL = (18, 41, 77)
PANEL2 = (22, 48, 90)
WHITE = (255, 255, 255)
YELLOW = (255, 210, 63)
RED = (230, 57, 70)
GREY = (168, 184, 208)
LINE = (52, 84, 130)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def wrap(draw, text, font, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, font, max_w, max_lines=2):
    """Wrap text; if it still exceeds max_lines, shrink font until it fits."""
    size = font.size
    while size > 11:
        lines = wrap(draw, text, font, max_w)
        if len(lines) <= max_lines:
            return lines, font
        size -= 1
        font = f(size, bold=True)
    return wrap(draw, text, font, max_w)[:max_lines], font


# --- 44 stories, all dated Saturday 28 November 2026 -----------------------
# Lead + top 10 (numbered, shown on the map). Sources in PROGRESS.md.
TOP10 = [
    ("KUNAR BLAST KILLS 10", (70.9, 34.9)),
    ("1,246 DRONES DOWNED", (30.5, 50.5)),
    ("TAIWAN VOTES; 33 JETS", (121.6, 25.0)),
    ("VICTORIA: CONS. WIN", (145.0, -37.8)),
    ("CULT GUILTY: 123 DEAD", (39.7, -4.1)),
    ("HOUTHI MISSILE STOPPED", (46.7, 24.7)),
    ("SPAIN VOTES SUNDAY", (-3.7, 40.4)),
    ("GAZA: 2 MSF STAFF KILLED", (34.5, 31.5)),
    ("MYANMAR STRIKES KILL 30+", (97.0, 20.0)),
    ("US BANK SEIZED", (-77.0, 38.9)),
]

LEAD_HEAD = "BLAST BESIDE AFGHAN SCHOOL KILLS 10"
LEAD_BODY = (
    "Dynamite stored for mining beside a middle school in Asadabad, Kunar, "
    "explodes on Saturday morning — 10 pupils killed, 100+ hurt. Officials "
    "blame negligence at the depot."
)

CHIPS = [
    ("1,246", "UKRAINIAN DRONES RUSSIA SAYS IT DOWNED OVERNIGHT"),
    ("$13.1BN", "US BLACK FRIDAY ONLINE SALES, +11% ON 2025"),
    ("123", "CULT DEATHS: MACKENZIE GUILTY IN KENYA"),
]

# Region panels: (header, [one- or two-line items]); 34 items total.
PANELS = [
    ("NORTH AMERICA", [
        "Black Friday online sales $13.1bn, +11% on 2025",
        "Wall St: best week in a year; S&P 500 +1.6%",
        "Thanksgiving storm: ~1m lose power on US East Coast",
        "Macy's 100th parade: 100 balloons, 1,000 clowns",
        "OpenAI counter-sues Apple over 'stolen' trade secrets",
        "DEA cartel tip line sparks row with Mexico",
    ]),
    ("LATIN AMERICA", [
        "Peru army helicopter crash: 8 killed in VRAEM valley",
        "El Niño floods hit Peru and Ecuador",
        "Paraguay ex-minister held in Ueno Bank collapse",
        "Falklands oil ruling: UK drilling goes ahead",
    ]),
    ("EUROPE", [
        "Albania: student protests turn violent in Tirana",
        "EU delays hybrid emissions rating update to 2030",
        "UK benefits dept hit by cyberattack; systems off",
        "Saab wins $492m radar order from Ukraine",
        "France marches: turnout down sharply",
        "Canary Islands: 14 dead on migrant boat",
    ]),
    ("AFRICA", [
        "Khartoum clean-up as rubbish overwhelms streets",
        "Congo's deadliest Ebola outbreak deepens",
        "Hunger hotspots: Sudan, Yemen, Somalia at top risk",
    ]),
    ("MIDDLE EAST", [
        "US disables ship breaching Iran blockade",
        "Iran rial nears 3,000,000 per US dollar",
        "Netanyahu offers unity govt; rival PM first",
        "Pakistan, Turkey back Saudi against Houthi attacks",
        "Qatar GP: Russell takes pole ahead of Antonelli",
    ]),
    ("SOUTH ASIA", [
        "India police water-cannon Congress protest at Meta",
        "India bids for 2036 Olympics; Ahmedabad proposed",
        "Pakistan's first astronaut speaks to leaders in orbit",
    ]),
    ("EAST ASIA", [
        "TAIWAN VOTES — see top stories No. 3; China sends 33 jets",
    ]),
    ("SOUTHEAST ASIA", [
        "Boy, 12, rescued from 30m borehole in Indonesia",
        "Thailand to ban chemical exports for Myanmar mining",
    ]),
    ("OCEANIA", [
        "NZ election deadlocked; centrist newcomer decides",
        "Wrestler Bronson Reed dies aged 38, WWE says",
    ]),
    ("GLOBAL & SPORT", [
        "Markets: Nasdaq +2.3%, Nikkei +2.1%, gold $3,668",
        "Sport: Malinin wins NHK; Shiffrin 2nd at Killington",
        "Man Utd thrashed 4-0 by Brentford at Old Trafford",
    ]),
]

# UTC timeline through the day (times from BBC/Reuters same-day reports).
TIMELINE = [
    ("00:00", "Taiwan polls open"),
    ("07:31", "Reed dies, 38"),
    ("08:00", "Taiwan polls close"),
    ("10:34", "MSF staff killed"),
    ("11:35", "OpenAI sues Apple"),
    ("14:10", "Kunar: 10 killed"),
    ("16:53", "Myanmar strikes"),
    ("18:01", "Falklands ruling"),
    ("21:06", "Unity govt offer"),
]

# Simplified world outlines, (lon, lat) — coarse but recognisable.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-130, 54), (-125, 49),
     (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16),
     (-90, 14), (-83, 9), (-79, 9), (-84, 16), (-88, 18), (-90, 21),
     (-97, 26), (-93, 30), (-84, 30), (-81, 26), (-80, 32), (-76, 35),
     (-74, 40), (-70, 42), (-65, 44), (-60, 47), (-55, 47), (-60, 52),
     (-64, 58), (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69),
     (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35), (-52, -32),
     (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
     (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
     (-72, 12), (-77, 8)],
    # Africa
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (19, 32), (25, 32), (32, 31), (34, 28),
     (35, 23), (37, 18), (39, 15), (43, 12), (48, 11), (51, 12),
     (48, 5), (42, 0), (40, -5), (40, -10), (36, -18), (33, -26),
     (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -10),
     (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    # Europe
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
     (-2, 50), (0, 51), (3, 53), (5, 53), (8, 55), (8, 57), (10, 59),
     (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71), (30, 70),
     (32, 68), (35, 66), (40, 64), (44, 60), (40, 55), (35, 50),
     (30, 46), (28, 44), (23, 40), (19, 42), (15, 44), (12, 45),
     (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    # Asia
    [(30, 36), (36, 36), (36, 32), (40, 30), (43, 28), (48, 29),
     (50, 26), (54, 26), (57, 25), (62, 25), (68, 22), (72, 20),
     (75, 15), (77, 8), (80, 7), (80, 13), (85, 19), (88, 22),
     (92, 21), (94, 17), (97, 16), (100, 13), (103, 9), (105, 9),
     (107, 11), (109, 13), (109, 18), (106, 20), (108, 22), (110, 25),
     (114, 28), (118, 30), (120, 32), (122, 35), (124, 38), (127, 40),
     (130, 42), (132, 43), (135, 44), (138, 46), (140, 48), (142, 50),
     (142, 54), (140, 59), (138, 62), (135, 65), (132, 68), (130, 70),
     (128, 71), (125, 72), (120, 73), (115, 74), (110, 74), (105, 75),
     (100, 76), (95, 76), (90, 75), (85, 74), (80, 73), (75, 72),
     (70, 72), (65, 69), (60, 69), (55, 68), (50, 68), (45, 67),
     (42, 66), (40, 64), (35, 62), (32, 60), (30, 58), (28, 55),
     (25, 52), (22, 50), (20, 48), (18, 46), (15, 44), (12, 42),
     (10, 40), (8, 38), (5, 37), (2, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]


def draw_map(draw, box):
    """World outline + numbered dots for the top 10 stories."""
    x0, y0, w, h = box
    lat_top, lat_bot = 83.0, -58.0

    def proj(lon, lat):
        return (x0 + (lon + 180.0) / 360.0 * w,
                y0 + (lat_top - lat) / (lat_top - lat_bot) * h)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(24, 58, 104), outline=(96, 128, 168))
    for i, (_label, (lon, lat)) in enumerate(TOP10, start=1):
        cx, cy = proj(lon, lat)
        r = 7
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=WHITE, width=1)
        num = str(i)
        nf = f(8, bold=True)
        tw = draw.textlength(num, font=nf)
        draw.text((cx - tw / 2, cy - 5), num, font=nf, fill=WHITE)


def draw(img):
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, H], fill=NAVY)

    # --- masthead: 0-114 --------------------------------------------------
    draw.text((W / 2, 8), "THE WORLD TODAY", font=f(54, bold=True),
              fill=WHITE, anchor="ma")
    draw.text((W / 2, 68), "SATURDAY, 28 NOVEMBER 2026", font=f(22, bold=True),
              fill=YELLOW, anchor="ma")
    draw.text((W / 2, 94),
              "44 STORIES  •  10 REGIONS  •  EVERY STORY DATED 28 NOV 2026",
              font=f(13, bold=True), fill=GREY, anchor="ma")
    draw.rectangle([0, 114, W, 118], fill=RED)

    # --- lead + stat chips: 120-274 ----------------------------------------
    lx, ly, lw = 16, 120, 596
    draw.rectangle([lx, ly, lx + lw, 274], fill=PANEL, outline=LINE)
    draw.rectangle([lx + 12, ly + 10, lx + 66, ly + 32], fill=RED)
    draw.text((lx + 39, ly + 11), "LEAD", font=f(13, bold=True),
              fill=WHITE, anchor="ma")
    head_lines = wrap(draw, LEAD_HEAD, f(28, bold=True), lw - 24)
    y = ly + 36
    for line in head_lines:
        draw.text((lx + 12, y), line, font=f(28, bold=True), fill=WHITE)
        y += 31
    for line in wrap(draw, LEAD_BODY, f(14), lw - 24):
        draw.text((lx + 12, y), line, font=f(14), fill=(220, 228, 240))
        y += 16
    cx0, cw = 628, 380
    cy = ly
    for num, label in CHIPS:
        draw.rectangle([cx0, cy, cx0 + cw, cy + 48], fill=PANEL2, outline=LINE)
        draw.text((cx0 + 12, cy + 10), num, font=f(24, bold=True), fill=YELLOW)
        nw = draw.textlength(num, font=f(24, bold=True))
        lab_lines = wrap(draw, label, f(12, bold=True), cw - 24 - nw)
        ly2 = cy + 8
        for line in lab_lines[:2]:
            draw.text((cx0 + 20 + nw, ly2), line, font=f(12, bold=True),
                      fill=WHITE)
            ly2 += 14
        cy += 53

    # --- map + top 10: 280-430 ----------------------------------------------
    my = 280
    draw.rectangle([16, my, 640, my + 150], fill=PANEL, outline=LINE)
    draw_map(draw, (24, my + 6, 608, 138))
    tx = 656
    draw.text((tx, my), "TOP 10", font=f(16, bold=True), fill=YELLOW)
    y = my + 20
    for i, (label, _xy) in enumerate(TOP10, start=1):
        draw.text((tx, y), f"{i}.", font=f(13, bold=True), fill=RED)
        draw.text((tx + 22, y), label, font=f(13, bold=True), fill=WHITE)
        y += 13

    # --- UTC timeline: 436-492 ----------------------------------------------
    ty = 436
    draw.text((16, ty), "THE DAY IN UTC", font=f(14, bold=True), fill=YELLOW)
    draw.line([(16, ty + 32), (1008, ty + 32)], fill=LINE, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        x = 60 + i * (908 / (n - 1))
        draw.ellipse([x - 5, ty + 27, x + 5, ty + 37], fill=RED,
                     outline=WHITE, width=1)
        draw.text((x, ty + 10), t, font=f(12, bold=True), fill=WHITE,
                  anchor="ma")
        lx2 = min(max(x, 52), 972)
        lab = wrap(draw, label, f(11), 100)
        ly3 = ty + 40
        for line in lab[:2]:
            draw.text((lx2, ly3), line, font=f(11), fill=GREY, anchor="ma")
            ly3 += 13

    # --- region grid: 498-974, 5 cols x 2 rows -------------------------------
    gx, gy = 16, 498
    pw, ph, gap = 192, 236, 8
    for idx, (header, items) in enumerate(PANELS):
        col, row = idx % 5, idx // 5
        x = gx + col * (pw + gap)
        yy = gy + row * (ph + gap)
        draw.rectangle([x, yy, x + pw, yy + ph], fill=PANEL, outline=LINE)
        draw.text((x + 8, yy + 6), header, font=f(13, bold=True), fill=YELLOW)
        draw.line([(x + 8, yy + 24), (x + pw - 8, yy + 24)], fill=LINE)
        iy = yy + 30
        for item in items:
            lines, font = fit_lines(draw, item, f(13, bold=True), pw - 16)
            for line in lines:
                draw.text((x + 8, iy), line, font=font, fill=WHITE)
                iy += 15
            iy += 3

    # --- footer ---------------------------------------------------------------
    draw.rectangle([0, 980, W, 982], fill=LINE)
    draw.text((16, 986),
              "DATE CHECK: all 44 stories verified against same-day reports "
              "(28 Nov 2026) — events of the day or first reported that day.",
              font=f(13), fill=GREY)
    draw.text((16, 1004),
              "SOURCES: REUTERS  •  AP  •  BBC  •  AL JAZEERA  •  AFP  •  ABC  •  "
              "ANADOLU  •  SPA  •  FAO / WFP  •  ADOBE",
              font=f(13, bold=True), fill=GREY)
    return img


def main():
    img = Image.new("RGB", (W, H), NAVY)
    draw(img)
    img.save("entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
