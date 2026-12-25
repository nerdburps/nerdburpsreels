"""12.25.26 Volcano reel: eruptions as triggers of centuries-long cold snaps.
Paine, A. R. et al., "Evidence for volcanic forcing of Holocene cold events", Nature Communications (2026),
doi:10.1038/s41467-026-73492-4. University of Basel (lead), international team.
Over the Holocene (~12,000 years) there were ~22 abrupt cold phases lasting up to several centuries. The team
compiled 51 major eruptions; more than 80% of glacier advances coincided with at least one eruption. Mechanism:
sulfur particles reflect sunlight -> Arctic sea ice spreads -> ocean currents and the tropical rain belt shift ->
the cold reinforces itself ("snowball effect"). Tambora (erupted 1815; 1816 "Year Without a Summer") cooled Earth
for only about a year.
Real photos (engine/photos/12.25.26/credits.json, all NASA, public domain): Sarychev Peak eruption from the ISS,
Heimdal Glacier (IceBridge), Swiss Alps from the ISS, Arctic sea ice melt pond (IceBridge), Tambora caldera (STS-26).
Cartoon diagrams for the 22-cold-snap timeline, the eruption/glacier match, sulfur haze reflecting sunlight, the
feedback loop + snowball, and the 1-year vs centuries bars.
Adds reusable snowflake(), volcano_icon(), feedback_loop() and snowball_slope().
Usage: python3 photo_volcano.py stills 1.0 9.5 ...   |   python3 photo_volcano.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.25.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

ERU = ph.load(os.path.join(PD, "sarychev.jpg"))   # 1920x1219
GLA = ph.load(os.path.join(PD, "glacier.jpg"))    # 1280x853
ALP = ph.load(os.path.join(PD, "alps.jpg"))       # 1920x1280
ICE = ph.load(os.path.join(PD, "seaice.jpg"))     # 985x1260
TAM = ph.load(os.path.join(PD, "tambora.jpg"))    # 1920x1920
C = {k: CR[k + ".jpg"]["onscreen"] for k in ["sarychev", "glacier", "alps", "seaice", "tambora"]}

BG_COLD = grad((14, 30, 58), (10, 14, 34))
BG_TAM = ph.blurred_bg(TAM, dark=0.35)
BG_ERU = ph.blurred_bg(ERU, dark=0.35)
PR_ERU = ph.framed_print(ERU, 620, rot=-2)
ICEB = (150, 205, 255)
SKY = (120, 190, 255)

DUR = {"hook": 4.36, "snaps": 7.58, "glacier": 2.43, "why": 6.21, "match": 2.29, "sulfur": 3.23,
       "ice": 2.16, "snowball": 5.56, "tambora": 4.12, "centuries": 2.66, "end": 3.0}
ORDER = ["hook", "snaps", "glacier", "why", "match", "sulfur", "ice", "snowball", "tambora", "centuries", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def kb_point(img, z, cxf, cyf, u, v):
    """Frame position of image point (u, v) (fractions) for a static kenburns view (zoom z, centre cxf, cyf)."""
    h, w = img.shape[:2]
    zz = max(W / w, H / h) * z
    cx, cy = cxf * w, cyf * h
    hw, hh = W / 2 / zz, H / 2 / zz
    cx = min(max(cx, hw), w - hw); cy = min(max(cy, hh), h - hh)
    return W / 2 + zz * (u * w - cx), H / 2 + zz * (v * h - cy)

# ---------- reusable cartoon bits ----------
def snowflake(d, x, y, r, a=255, col=(235, 245, 255), rot=0.0):
    for k in range(6):
        ang = rot + k * math.pi / 3
        ex, ey = x + r * math.cos(ang), y + r * math.sin(ang)
        d.line([(x, y), (ex, ey)], fill=col + (a,), width=max(2, int(r / 6)))
        for f in (0.55,):
            bx, by = x + r * f * math.cos(ang), y + r * f * math.sin(ang)
            for s in (-1, 1):
                b2 = ang + s * 0.7
                d.line([(bx, by), (bx + r * 0.3 * math.cos(b2), by + r * 0.3 * math.sin(b2))],
                       fill=col + (a,), width=max(2, int(r / 8)))

def volcano_icon(d, x, y, s, a=255, puff=0.0):
    """Small cartoon volcano with base centre (x, y), height ~s."""
    d.polygon([(x - s * 0.8, y), (x - s * 0.18, y - s), (x + s * 0.18, y - s), (x + s * 0.8, y)], fill=(120, 80, 60, a))
    d.polygon([(x - s * 0.18, y - s), (x + s * 0.18, y - s), (x + s * 0.1, y - s * 0.8), (x - s * 0.1, y - s * 0.8)], fill=(255, 110, 40, a))
    if puff > 0:
        for i in range(3):
            rr = s * (0.22 + 0.1 * i) * puff
            d.ellipse([x - rr + i * s * 0.08, y - s * (1.25 + 0.3 * i) - rr, x + rr + i * s * 0.08, y - s * (1.25 + 0.3 * i) + rr],
                      fill=(190, 185, 180, int(a * 0.9)))

def arrow(d, p0, p1, col, a=255, w=10):
    d.line([p0, p1], fill=col + (a,), width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = w * 2.6
    d.polygon([p1, (p1[0] - L * math.cos(ang - 0.45), p1[1] - L * math.sin(ang - 0.45)),
               (p1[0] - L * math.cos(ang + 0.45), p1[1] - L * math.sin(ang + 0.45))], fill=col + (a,))

def feedback_loop(d, cx, cy, R, t, labels, appear):
    """Three labelled nodes on a circle, joined by arrows that light up in turn. appear[i] = 0..1."""
    f = font(FONT_B, 40)
    pos = [(cx + R * math.cos(-math.pi / 2 + i * 2 * math.pi / 3), cy + R * math.sin(-math.pi / 2 + i * 2 * math.pi / 3)) for i in range(3)]
    for i in range(3):
        a = appear[(i + 1) % 3]
        if a <= 0: continue
        a0 = -math.pi / 2 + i * 2 * math.pi / 3 + 0.42
        a1 = a0 + (2 * math.pi / 3 - 0.84) * a
        pts = [(cx + R * math.cos(a0 + (a1 - a0) * k / 20), cy + R * math.sin(a0 + (a1 - a0) * k / 20)) for k in range(21)]
        d.line(pts, fill=ICEB + (230,), width=10)
        if a > 0.95:
            arrow(d, pts[-3], pts[-1], ICEB, 230, 10)
    for i, (x, y) in enumerate(pos):
        a = appear[i]
        if a <= 0: continue
        lines = labels[i].split("\n")
        tw = max(f.getlength(s) for s in lines)
        hh = 52 * len(lines)
        sc = back(a)
        d.rounded_rectangle([x - tw / 2 * sc - 26, y - hh / 2 * sc - 16, x + tw / 2 * sc + 26, y + hh / 2 * sc + 16],
                            radius=30, fill=(245, 250, 255, int(255 * clamp(a))), outline=ICEB + (255,), width=4)
        if a > 0.6:
            for j, s in enumerate(lines):
                d.text((x - f.getlength(s) / 2, y - hh / 2 + j * 52), s, font=f, fill=INK + (255,))

def snowball_slope(d, x0, y0, x1, y1, p, t, a=255):
    """A snowy slope from (x0,y0) down to (x1,y1) with a snowball rolling down and growing (p 0..1)."""
    d.polygon([(x0, y0), (x1, y1), (x1, y1 + 40), (x0, y1 + 40)], fill=(225, 238, 255, a))
    x = x0 + (x1 - x0) * p
    y = y0 + (y1 - y0) * p
    r = 20 + 44 * p
    ang = math.atan2(y1 - y0, x1 - x0)
    cx, cy = x, y - r / math.cos(ang) - 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 252, 255, a), outline=(150, 180, 220, a), width=5)
    rot = p * 9
    for k in range(3):
        aa = rot + k * 2.1
        d.arc([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6], math.degrees(aa), math.degrees(aa) + 50,
              fill=(170, 195, 230, a), width=4)

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(ERU, t, DUR["hook"] + 0.5, z0=1.0, z1=1.12, c0=(0.56, 0.62), c1=(0.57, 0.64))
    im = ph.shade(im, strength=1.15)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "A *single* volcanic eruption...", 270, 0.05, t, size=82, maxw=1000)
    if t > 1.4:
        panel(d, 1320, 1530)
        caption(d, "may chill Earth for *centuries!*", 1370, 1.5, t, size=74, maxw=960)
    ph.credit(d, C["sarychev"])
    return im

def s_snaps(t):
    im = BG_COLD.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Over the last *12,000 years*", 270, 0.1, t, size=74, maxw=980)
    # temperature line with 22 cold dips
    x0, x1, yb = 90, 990, 820
    d.text((x0, yb - 170), "Temperature", font=font(FONT_M, 36), fill=(190, 205, 235, 230))
    prog = clamp((t - 0.6) / 4.6)
    dips = [0.03 + 0.94 * (i + 0.5) / 22 + 0.012 * math.sin(i * 2.3) for i in range(22)]
    n = 440; pts = []; shown = 0
    for i in range(n + 1):
        f = i / n
        if f > prog: break
        v = 0.0
        for k, xf in enumerate(dips):
            u = abs(f - xf) / 0.012
            if u < 1: v = max(v, (1 - u) * (0.55 + 0.45 * ((k * 7) % 5) / 4))
        pts.append((x0 + (x1 - x0) * f, yb + 4 * math.sin(f * 23) + v * 150))
    if len(pts) > 1:
        d.line(pts, fill=(255, 140, 90, 255), width=7, joint="curve")
    for k, xf in enumerate(dips):
        if xf <= prog:
            shown += 1
            a = int(255 * ease((prog - xf) * 30))
            snowflake(d, x0 + (x1 - x0) * xf, yb + 210 + (k % 2) * 46, 17, a, ICEB, rot=t)
    d.line([(x0, yb + 300), (x1, yb + 300)], fill=(255, 255, 255, 90), width=3)
    fm = font(FONT_M, 32)
    d.text((x0, yb + 312), "12,000 years ago", font=fm, fill=(200, 210, 235, 230))
    d.text((x1 - fm.getlength("today"), yb + 312), "today", font=fm, fill=(200, 210, 235, 230))
    # counter
    fb = font(FONT_B, 64)
    if t > 0.6:
        s = f"{shown}"
        fl = font(FONT_M, 36)
        d.text((W - 90 - fb.getlength(s) - 16 - fl.getlength("cold snaps:"), 444), "cold snaps:", font=fl, fill=(200, 215, 240, 230))
        d.text((W - 90 - fb.getlength(s), 420), s, font=fb, fill=ICEB + (255,))
    if t > 2.8:
        panel(d, 1270, 1540)
        caption(d, "about *22* sudden *cold snaps*", 1300, 2.9, t, size=62, maxw=1000)
        caption(d, "some lasting *hundreds of years*", 1420, 5.2, t, size=54, fnt=FONT_M, maxw=1000)
    return im

def s_glacier(t):
    im = ph.kenburns(GLA, t, DUR["glacier"] + 0.5, z0=1.0, z1=1.1, c0=(0.62, 0.55), c1=(0.66, 0.62))
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Glaciers pushed back *down the mountains*", 270, 0.0, t, size=76, maxw=980)
    ph.label_tag(d, 540, 1440, "A glacier in Greenland, 2015", ease((t - 0.4) / 0.4), size=34)
    ph.credit(d, C["glacier"])
    return im

def s_why(t):
    im = ph.kenburns(ALP, t, DUR["why"] + 0.5, z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.56, 0.46))
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "But *why?*", 270, 0.05, t, size=110)
    caption(d, "A *University of Basel* team...", 420, 1.1, t, size=60, fnt=FONT_M, maxw=980)
    ph.label_tag(d, 540, 560, "The Swiss Alps from space", ease((t - 1.6) / 0.4), size=34)
    if t > 2.8:
        panel(d, 1270, 1540)
        caption(d, "lined up *51 big eruptions*", 1300, 2.9, t, size=72, maxw=960)
        caption(d, "with *glacier advances*", 1410, 4.9, t, size=66, fnt=FONT_M, maxw=960)
    ph.credit(d, C["alps"])
    return im

def s_match(t):
    im = BG_COLD.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "More than", 270, 0.0, t, size=64, fnt=FONT_M)
    fb = font(FONT_B, 230)
    p = ease((t - 0.1) / 0.5)
    s = f"{int(80 * p)}%"
    if p > 0:
        d.text(((W - fb.getlength(s)) / 2 + 8, 360 + 10), s, font=fb, fill=(0, 0, 0, 120))
        d.text(((W - fb.getlength(s)) / 2, 360), s, font=fb, fill=YEL + (255,))
    # two rows: eruptions and glacier advances, lined up
    xs = [130 + i * 82 for i in range(11)]
    matched = [True, True, False, True, True, True, True, False, True, True, True]
    fm = font(FONT_M, 34)
    d.text((90, 760), "Glacier advances", font=fm, fill=(200, 215, 240, 230))
    d.text((90, 1060), "Eruptions", font=fm, fill=(200, 215, 240, 230))
    for i, x in enumerate(xs):
        ai = ease((t - 0.1 - i * 0.06) / 0.3)
        if ai <= 0: continue
        d.rounded_rectangle([x - 28, 830, x + 28, 900], radius=14, fill=ICEB + (int(255 * ai),))
        if matched[i]:
            volcano_icon(d, x, 1040, 70, int(255 * ai), puff=ai)
            al = ease((t - 0.8 - i * 0.05) / 0.3)
            if al > 0:
                for yy in range(910, 950, 14):
                    d.line([(x, yy), (x, yy + 7)], fill=YEL + (int(230 * al),), width=5)
    caption(d, "*matched!*", 1260, 0.9, t, size=110)
    return im

def s_sulfur(t):
    im = Image.new("RGB", (W, H), (20, 40, 80)); d = ImageDraw.Draw(im, "RGBA")
    # sky gradient
    for y in range(0, H, 8):
        f = y / H
        d.rectangle([0, y, W, y + 8], fill=(int(40 + 60 * f), int(80 + 70 * f), int(150 + 60 * f), 255))
    caption(d, "Here's the trick:", 270, 0.05, t, size=74, fnt=FONT_M)
    # sun
    sx, sy = 200, 520
    for k in range(5, 0, -1):
        rr = 80 * (1 + 0.15 * k)
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 220, 120, 22))
    d.ellipse([sx - 80, sy - 80, sx + 80, sy + 80], fill=(255, 232, 140, 255))
    # sulfur haze band
    ha = ease((t - 0.6) / 0.6)
    for i in range(26):
        x = (i * 53 + t * 30) % (W + 160) - 80
        y = 760 + 26 * math.sin(i * 1.7)
        d.ellipse([x - 70, y - 30, x + 70, y + 30], fill=(235, 215, 120, int(120 * ha)))
    if ha > 0.3:
        d.text((W - 90 - font(FONT_B, 40).getlength("sulfur haze"), 820), "sulfur haze", font=font(FONT_B, 40), fill=YEL + (int(255 * ha),))
    # rays bouncing off the haze
    for i in range(4):
        x0, y0 = sx + 60 + i * 40, sy + 60 + i * 10
        tx = 380 + i * 150
        pr = clamp((t - 0.3 - i * 0.15) / 0.6)
        if pr <= 0: continue
        ex = x0 + (tx - x0) * pr; ey = y0 + (740 - y0) * pr
        d.line([(x0, y0), (ex, ey)], fill=(255, 230, 130, 255), width=8)
        if pr >= 1 and ha > 0.5:
            pb = clamp((t - 1.0 - i * 0.15) / 0.5)
            arrow(d, (tx, 740), (tx + 160 * pb + 1, 740 - 260 * pb - 1), (255, 230, 130), 255, 8)
    # Earth surface
    d.ellipse([-600, 1080, W + 600, 2600], fill=(60, 120, 80, 255))
    d.ellipse([-600, 1080, W + 600, 2600], outline=(230, 245, 255, 255), width=10)
    if t > 1.0:
        panel(d, 1320, 1530)
        caption(d, "Volcanic *sulfur* blocks *sunlight*", 1365, 1.1, t, size=70, maxw=960)
    return im

def s_ice(t):
    im = ph.kenburns(ICE, t, DUR["ice"] + 0.5, z0=1.0, z1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.45))
    im = ph.shade(im, strength=1.25)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "so Arctic *sea ice spreads*", 270, 0.1, t, size=82, maxw=980)
    ph.label_tag(d, 540, 1440, "Arctic sea ice, 2016", ease((t - 0.4) / 0.4), size=34)
    ph.credit(d, C["seaice"])
    return im

def s_snowball(t):
    im = BG_COLD.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "That shifts *ocean currents*", 270, 0.1, t, size=70, maxw=1000)
    ap = [ease((t - 0.2) / 0.4), ease((t - 0.9) / 0.4), ease((t - 1.9) / 0.4)]
    feedback_loop(d, 540, 760, 230, t, ["More\nsea ice", "Currents\nshift", "Colder"], ap)
    if t > 1.8:
        caption(d, "...and the cold *feeds itself*", 1020, 1.9, t, size=64, maxw=980)
    if t > 3.7:
        snowball_slope(d, 120, 1150, 960, 1270, ease((t - 3.7) / 1.8), t)
        panel(d, 1360, 1540)
        caption(d, "like a *snowball* rolling downhill", 1405, 3.8, t, size=64, maxw=960)
    for i in range(10):
        snowflake(d, (i * 137 + 40) % W, (t * 60 + i * 190) % 1200 + 300, 10, 90, ICEB, rot=t + i)
    return im

TZ, TC = 1.12, (0.6, 0.43)
def s_tambora(t):
    z = TZ + 0.06 * ph.smooth(t / DUR["tambora"])
    im = ph.kenburns(TAM, t, DUR["tambora"] + 0.5, z0=TZ, z1=TZ + 0.06, c0=TC, c1=TC)
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy = kb_point(TAM, z, TC[0], TC[1], 0.61, 0.43)
    ph.ring(d, cx, cy, 150 * z, ease((t - 0.4) / 0.7), t, width=9)
    caption(d, "*Tambora* erupted in *1815*", 270, 0.05, t, size=68, maxw=1000)
    ph.label_tag(d, 540, 380, "Its crater from space, 1988", ease((t - 0.8) / 0.4), size=34)
    if t > 2.0:
        panel(d, 1270, 1540)
        caption(d, "1816: the *Year Without a Summer*", 1300, 1.2, t, size=58, fnt=FONT_M, maxw=960)
        caption(d, "cooled Earth for about *1 year*", 1405, 2.1, t, size=60, maxw=1000)
    ph.credit(d, C["tambora"])
    return im

def s_centuries(t):
    im = BG_TAM.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "These cold spells lasted", 270, 0.0, t, size=66, fnt=FONT_M)
    caption(d, "*CENTURIES!*", 360, 1.5, t, size=130)
    fb = font(FONT_B, 44)
    d.text((90, 640), "Tambora", font=fb, fill=WHITE + (255,))
    d.rounded_rectangle([90, 710, 90 + 26, 790], radius=10, fill=(255, 140, 90, 255))
    d.text((140, 722), "about 1 year", font=font(FONT_M, 42), fill=(255, 190, 160, 255))
    d.text((90, 870), "Holocene cold snaps", font=fb, fill=WHITE + (255,))
    p = ease((t - 0.3) / 1.6)
    d.rounded_rectangle([90, 940, 90 + 26 + 870 * p, 1020], radius=10, fill=ICEB + (255,))
    if p > 0.95:
        d.text((110, 1040), "up to several centuries", font=font(FONT_M, 42), fill=ICEB + (255,))
    for i in range(int(8 * p)):
        snowflake(d, 140 + i * 110, 980, 22, 230, (20, 40, 80), rot=t)
    return im

def s_end(t):
    im = BG_ERU.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "One eruption, *centuries* of cold?", 270, 0.05, t, size=64, maxw=1000)
    ph.place(im, PR_ERU, 540, 740 + 8 * math.sin(t * 1.5), scale=0.95 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1130, W - 150, 1290], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1163), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1310, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Paine et al., Nature Communications (2026)", 1410, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: NASA/ISS · NASA/Operation IceBridge · NASA/STS-26 (public domain)", 1470, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "snaps": s_snaps, "glacier": s_glacier, "why": s_why, "match": s_match,
         "sulfur": s_sulfur, "ice": s_ice, "snowball": s_snowball, "tambora": s_tambora,
         "centuries": s_centuries, "end": s_end}

def frame(gt):
    for i, k in enumerate(ORDER):
        dur = DUR[k]; acc = STARTS[k]
        if gt < acc + dur or i == len(ORDER) - 1:
            lt = gt - acc
            im = FUNCS[k](lt).convert("RGB")
            if i + 1 < len(ORDER) and lt > dur - XF:
                nxt = FUNCS[ORDER[i + 1]](lt - dur).convert("RGB")
                im = Image.blend(im, nxt, (lt - (dur - XF)) / XF)
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"pstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(round(TOTAL * FPS))
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
