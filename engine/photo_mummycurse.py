"""01.01.27 Mummy Curse reel: mummified human remains sold online may carry real health risks
(Aspergillus mold spores; arsenic, mercury and lead from embalming) - "the real mummy's curse".
K. Squires (University of Staffordshire) et al., "The real mummy's curse: Health risks associated with the sale
and trade of mummified remains", International Journal of Cultural Property (2026), doi:10.1017/S0940739126100393.
128 online posts and auction listings; hands and feet most often listed; more than half involved heads; little
safe-handling advice. Historical case: 10 of 12 conservation scientists who opened King Casimir IV Jagiellon's
tomb in Krakow in the 1970s died; Aspergillus exposure has been linked to / suggested for those deaths.
Photos (optional, used when present in engine/photos/01.01.27/): effigy.jpg (Casimir IV tomb effigy, 1855-58
lithograph, public domain), mummy1.jpg and aspergillus.jpg. Missing photos fall back to cartoon drawings.
Adds reusable phone_listing(), mummy() (cartoon wrapped mummy), element_tile(), aspergillus() (cartoon
conidiophore "mop head" with puffing spores) and people_row().
Usage: python3 photo_mummycurse.py stills 1.0 9.5 ...   |   python3 photo_mummycurse.py video silent.mp4
"""
import math, os, subprocess, sys, json, random
import numpy as np
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "01.01.27")
CR = json.load(open(os.path.join(PD, "credits.json")))
def opt(name):
    p = os.path.join(PD, name)
    return ph.load(p) if os.path.exists(p) and name in CR else None
EFF = opt("effigy.jpg"); MUM = opt("mummy1.jpg"); ASP = opt("aspergillus.jpg")

BG_TOMB = grad((38, 30, 22), (16, 12, 24))
BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_MOLD = grad((14, 40, 30), (18, 20, 44))
BG_END = grad((40, 28, 80), (14, 18, 42))
if EFF is not None:
    BG_EFF = ph.blurred_bg(EFF, dark=0.35)
    PR_EFF = ph.framed_print(EFF[180:1400, 330:960], 380, rot=-2)
if MUM is not None:
    BG_MUM = ph.blurred_bg(MUM, dark=0.35)
if ASP is not None:
    BG_ASP = ph.blurred_bg(ASP, dark=0.35)

BAND = (226, 212, 176); BAND_D = (150, 132, 96); MOLD = (140, 200, 120); MOLD_D = (70, 120, 70)
RED = (220, 60, 60)

# scene starts follow the voiceover's word timings (ElevenLabs word alignment)
DUR = {"hook": 5.75, "study": 6.50, "hands": 2.35, "heads": 2.30, "advice": 2.70, "mold": 2.70,
       "toxic": 4.40, "poland": 5.60, "linked": 2.40, "curse": 3.20, "end": 3.20}
ORDER = ["hook", "study", "hands", "heads", "advice", "mold", "toxic", "poland", "linked", "curse", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- drawings ----------
def mummy(d, cx, cy, s, t, a=255, mold=0.0):
    """Cartoon mummy bust (head + shoulders) in bandages, ~s tall. mold 0..1 adds green fuzz."""
    hw = s * 0.30
    d.rounded_rectangle([cx - hw, cy - s * 0.5, cx + hw, cy + s * 0.05], radius=int(hw), fill=BAND + (a,), outline=BAND_D + (a,), width=5)
    d.rounded_rectangle([cx - s * 0.5, cy, cx + s * 0.5, cy + s * 0.5], radius=int(s * 0.18), fill=BAND + (a,), outline=BAND_D + (a,), width=5)
    for i in range(9):
        y = cy - s * 0.44 + i * s * 0.105
        x0 = cx - (hw if y < cy else s * 0.48); x1 = cx + (hw if y < cy else s * 0.48)
        d.line([(x0 + 6, y), (x1 - 6, y + s * 0.03 * (1 if i % 2 else -1))], fill=BAND_D + (a,), width=4)
    ey = cy - s * 0.26
    d.rectangle([cx - hw + 10, ey - s * 0.05, cx + hw - 10, ey + s * 0.05], fill=(30, 24, 20, a))
    blink = 0.2 if (t % 3.0) < 0.12 else 1.0
    for ex in (-1, 1):
        r = s * 0.035
        d.ellipse([cx + ex * hw * 0.45 - r, ey - r * blink, cx + ex * hw * 0.45 + r, ey + r * blink], fill=(255, 250, 220, a))
    if mold > 0:
        rng = random.Random(3)
        for i in range(int(60 * mold)):
            x = cx + rng.uniform(-0.5, 0.5) * s; y = cy + rng.uniform(-0.5, 0.5) * s
            r = rng.uniform(6, 20) * (0.8 + 0.2 * math.sin(t * 3 + i))
            d.ellipse([x - r, y - r, x + r, y + r], fill=MOLD + (int(200 * mold),))

def phone_listing(d, cx, cy, t, a=255, price="$$$", sold=0.0):
    """Phone with an auction listing of a (cartoon) mummy."""
    w, h = 520, 900
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=60, fill=(24, 24, 32, a), outline=(90, 90, 110, a), width=6)
    d.rounded_rectangle([x0 + 24, y0 + 60, x0 + w - 24, y0 + h - 60], radius=30, fill=(245, 245, 250, a))
    f = font(FONT_B, 34); f2 = font(FONT_M, 28)
    d.text((x0 + 50, y0 + 80), "AUCTION", font=f, fill=(120, 120, 140, a))
    d.rounded_rectangle([x0 + 50, y0 + 140, x0 + w - 50, y0 + 520], radius=20, fill=(60, 52, 44, a))
    mummy(d, cx, y0 + 340, 300, t, a)
    d.text((x0 + 50, y0 + 545), "Real ancient mummy", font=f, fill=(30, 30, 40, a))
    d.text((x0 + 50, y0 + 595), "Ships worldwide!", font=f2, fill=(110, 110, 130, a))
    d.rounded_rectangle([x0 + 50, y0 + 680, x0 + w - 50, y0 + 770], radius=45, fill=YEL + (a,))
    s = "BUY NOW"; d.text((cx - f.getlength(s) / 2, y0 + 702), s, font=f, fill=INK + (a,))

def element_tile(d, x, y, sym, name, num, p, col):
    if p <= 0: return
    s = 320 * back(p)
    x0, y0 = x - s / 2, y - s / 2
    d.rounded_rectangle([x0, y0, x0 + s, y0 + s], radius=int(s * 0.12), fill=col + (255,), outline=(255, 255, 255, 255), width=6)
    f1 = font(FONT_B, max(8, int(s * 0.42))); f2 = font(FONT_M, max(8, int(s * 0.11))); f3 = font(FONT_B, max(8, int(s * 0.12)))
    d.text((x0 + 18, y0 + 12), str(num), font=f3, fill=(255, 255, 255, 255))
    d.text((x - f1.getlength(sym) / 2, y - s * 0.30), sym, font=f1, fill=(255, 255, 255, 255))
    d.text((x - f2.getlength(name) / 2, y0 + s * 0.76), name, font=f2, fill=(255, 255, 255, 255))

SP = [(random.Random(i).uniform(-1, 1), random.Random(i + 99).uniform(0, 1), random.Random(i + 7).uniform(4, 10)) for i in range(80)]
def spores(d, x0, y0, spread, rise, t, a=220, t0=0.0, col=MOLD):
    for i, (u, v, r) in enumerate(SP):
        tt = (t - t0) * 0.5 + v
        if tt < 0: continue
        f = tt % 1.0
        x = x0 + u * spread * (0.3 + f) + 14 * math.sin(t * 2 + i)
        y = y0 - f * rise
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(a * (1 - f * 0.7)),))

def aspergillus(d, cx, cy, s, t, p=1.0):
    """Cartoon Aspergillus conidiophore: stalk, swollen head, chains of spores."""
    top = cy - s * 0.35
    d.line([(cx, cy + s * 0.5), (cx, top)], fill=MOLD_D + (255,), width=int(s * 0.05))
    r = s * 0.13
    d.ellipse([cx - r, top - r, cx + r, top + r], fill=MOLD_D + (255,))
    for k in range(13):
        ang = math.pi + k * math.pi / 12
        for j in range(int(6 * p)):
            rr = r + 18 + j * s * 0.055
            x = cx + math.cos(ang) * rr; y = top + math.sin(ang) * rr
            q = s * 0.026 * (1 + 0.1 * math.sin(t * 4 + j + k))
            d.ellipse([x - q, y - q, x + q, y + q], fill=MOLD + (255,), outline=MOLD_D + (255,))

def person(d, x, y, s, col, a=255):
    r = s * 0.16
    d.ellipse([x - r, y - s * 0.5, x + r, y - s * 0.5 + 2 * r], fill=col + (a,))
    d.rounded_rectangle([x - s * 0.24, y - s * 0.12, x + s * 0.24, y + s * 0.5], radius=int(s * 0.18), fill=col + (a,))

def people_row(d, t, t0, y=880):
    """12 figures; 10 fade to grey one by one."""
    for i in range(12):
        col_i, row = i % 6, i // 6
        x = 160 + col_i * 152; yy = y + row * 250
        p = ease((t - t0 - i * 0.09) / 0.3)
        if p <= 0: continue
        dead = i < 10 and t > t0 + 1.4 + i * 0.12
        person(d, x, yy, 190, (110, 110, 120) if dead else YEL, int(255 * p))
        if dead:
            d.line([(x - 50, yy - 40), (x + 50, yy + 60)], fill=RED + (230,), width=10)

# ---------- scenes ----------
def s_hook(t):
    im = BG_TOMB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    phone_listing(d, 540, 935 + 30 * (1 - ease(t / 0.5)), t)
    caption(d, "Buying a *mummy* online could *curse* you!", 270, 0.05, t, size=72, maxw=1000)
    if t > 3.2:
        panel(d, 1330, 1545)
        caption(d, "Not magic...", 1355, 3.25, t, size=80, col=(200, 200, 215))
    if t > 4.35:
        spores(d, 540, 1100, 280, 700, t, t0=4.35)
        caption(d, "*MOLD!*", 1440, 4.4, t, size=92)
    return im

def s_study(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists studied", 290, 0.0, t, size=84)
    n = int(round(128 * ease((t - 0.9) / 1.6)))
    f = font(FONT_B, 260); s = str(max(0, n))
    d.text(((W - f.getlength(s)) / 2 + 6, 420 + 8), s, font=f, fill=(0, 0, 0, 150))
    d.text(((W - f.getlength(s)) / 2, 420), s, font=f, fill=YEL + (255,))
    caption(d, "online posts & auction listings", 760, 1.9, t, size=62, maxw=700)
    # mini listing cards
    for i in range(18):
        c, r = i % 6, i // 6
        x = 165 + c * 150; y = 1010 + r * 150
        p = ease((t - 2.4 - i * 0.05) / 0.3)
        if p <= 0: continue
        a = int(255 * p)
        d.rounded_rectangle([x - 60, y - 60, x + 60, y + 60], radius=16, fill=(245, 245, 250, a))
        d.rounded_rectangle([x - 48, y - 48, x + 48, y + 18], radius=10, fill=(60, 52, 44, a))
        d.rounded_rectangle([x - 48, y + 28, x + 20, y + 44], radius=8, fill=YEL + (a,))
    if t > 4.2:
        panel(d, 1380, 1545)
        caption(d, "selling *mummified human remains*", 1405, 4.25, t, size=62, maxw=960)
    return im

def hand(d, x, y, s, a=255):
    d.rounded_rectangle([x - s * 0.3, y - s * 0.1, x + s * 0.3, y + s * 0.45], radius=int(s * 0.15), fill=BAND + (a,), outline=BAND_D + (a,), width=4)
    for k in range(4):
        fx = x - s * 0.24 + k * s * 0.16
        d.rounded_rectangle([fx - s * 0.06, y - s * 0.45, fx + s * 0.06, y], radius=int(s * 0.06), fill=BAND + (a,), outline=BAND_D + (a,), width=4)
    d.rounded_rectangle([x + s * 0.22, y - s * 0.05, x + s * 0.45, y + s * 0.1], radius=int(s * 0.07), fill=BAND + (a,), outline=BAND_D + (a,), width=4)

def foot(d, x, y, s, a=255):
    d.rounded_rectangle([x - s * 0.15, y - s * 0.45, x + s * 0.15, y + s * 0.1], radius=int(s * 0.12), fill=BAND + (a,), outline=BAND_D + (a,), width=4)
    d.rounded_rectangle([x - s * 0.15, y - s * 0.05, x + s * 0.48, y + s * 0.2], radius=int(s * 0.12), fill=BAND + (a,), outline=BAND_D + (a,), width=4)

def s_hands(t):
    im = BG_TOMB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*Hands* and *feet* were the most common items", 290, 0.0, t, size=78, maxw=980)
    for j, (x, lab, fn) in enumerate(((300, "HANDS", hand), (780, "FEET", foot))):
        p = back((t - 0.1 - j * 0.35) / 0.4)
        if p <= 0: continue
        d.rounded_rectangle([x - 200, 640, x + 200, 1180], radius=30, fill=(245, 245, 250, 255))
        d.rounded_rectangle([x - 170, 670, x + 170, 1010], radius=20, fill=(60, 52, 44, 255))
        fn(d, x - (30 if lab == "FEET" else 0), 860, 260 * p)
        f = font(FONT_B, 54); d.text((x - f.getlength(lab) / 2, 1060), lab, font=f, fill=INK + (255,))
        if t > 0.9 + j * 0.3:
            q = back((t - 0.9 - j * 0.3) / 0.3)
            fs = font(FONT_B, int(46 * max(0.1, q)))
            d.rounded_rectangle([x + 40, 610, x + 230, 690], radius=20, fill=RED + (255,))
            d.text((x + 135 - fs.getlength("SOLD") / 2, 622), "SOLD", font=fs, fill=(255, 255, 255, 255))
    return im

def s_heads(t):
    im = BG_TOMB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*More than half* included...", 290, 0.0, t, size=86)
    cx, cy, r = 540, 860, 300
    p = ease((t - 0.2) / 0.9)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 56, 80, 255))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 200 * p, fill=YEL + (255,))
    mummy(d, cx, cy + 20, 300, t)
    if t > 1.35:
        caption(d, "*HEADS!*", 1260, 1.4, t, size=150)
    return im

def s_advice(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "...with almost *no safety advice*", 290, 0.0, t, size=80, maxw=980)
    x0, y0 = 160, 560
    d.rounded_rectangle([x0, y0, W - x0, y0 + 620], radius=30, fill=(250, 247, 238, 255))
    f = font(FONT_B, 44); d.text((x0 + 50, y0 + 40), "Handling instructions:", font=f, fill=INK + (255,))
    for i in range(4):
        d.line([(x0 + 50, y0 + 160 + i * 100), (W - x0 - 50, y0 + 160 + i * 100)], fill=(200, 196, 186, 255), width=4)
    f2 = font(FONT_M, 40)
    if t > 0.5:
        d.text((x0 + 60, y0 + 100), "(none)", font=f2, fill=(160, 150, 140, 255))
    p = back((t - 0.8) / 0.4)
    if p > 0:
        cx, cy, s = 540, 1270, 170 * p
        d.polygon([(cx, cy - s), (cx - s * 1.1, cy + s * 0.8), (cx + s * 1.1, cy + s * 0.8)], fill=YEL + (255,), outline=INK + (255,))
        fb = font(FONT_B, max(8, int(s * 1.0))); d.text((cx - fb.getlength("!") / 2, cy - s * 0.65), "!", font=fb, fill=INK + (255,))
    return im

def s_mold(t):
    if ASP is not None:
        im = ph.kenburns(ASP, t, DUR["mold"] + 0.3, z0=1.0, z1=1.1); im = ph.shade(im)
        d = ImageDraw.Draw(im, "RGBA"); ph.credit(d, CR["aspergillus.jpg"]["onscreen"])
    else:
        im = BG_MOLD.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
        aspergillus(d, 540, 1180, 640, t, p=ease(t / 0.8))
        spores(d, 540, 950, 260, 360, t, t0=0.6)
    caption(d, "Old mummies can carry", 290, 0.0, t, size=76)
    caption(d, "*Aspergillus* mold spores", 385, 0.6, t, size=76, maxw=1010)
    if ASP is None:
        caption(d, "(drawing of the mold)", 1500, 0.9, t, size=34, fnt=FONT_M, col=(190, 200, 210))
    return im

def s_toxic(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "...plus *toxic embalming chemicals*", 290, 0.0, t, size=80, maxw=980)
    element_tile(d, 250, 800, "As", "Arsenic", 33, (t - 2.1) / 0.35, (150, 70, 160))
    element_tile(d, 830, 800, "Hg", "Mercury", 80, (t - 2.85) / 0.35, (70, 120, 180))
    element_tile(d, 540, 1150, "Pb", "Lead", 82, (t - 3.55) / 0.35, (90, 96, 110))
    return im

def s_poland(t):
    if EFF is not None:
        im = BG_EFF.copy()
        ph.place(im, PR_EFF, 540, 930 + 20 * (1 - ease(t / 0.6)), scale=1.0 + 0.04 * ph.smooth(t / DUR["poland"]))
        im = ph.shade(im, strength=0.9); d = ImageDraw.Draw(im, "RGBA")
        ph.credit(d, CR["effigy.jpg"]["onscreen"])
    else:
        im = BG_TOMB.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "*1970s:* scientists open a *royal tomb* in Poland", 290, 0.0, t, size=74, maxw=980)
    if t > 0.2 and EFF is not None:
        ph.label_tag(d, 540, 1305, "King Casimir IV's tomb", ease((t - 0.6) / 0.4), size=42)
    if t > 1.4:
        panel(d, 1380, 1545)
        caption(d, "*10 of 12* of them *died*", 1400, 1.45, t, size=86)
    return im

def s_linked(t):
    im = BG_TOMB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*10 of 12* scientists died", 290, 0.0, t, size=86)
    people_row(d, t + 1.6, 0.0, y=720)
    spores(d, 540, 1250, 420, 700, t, t0=0.0)
    panel(d, 1330, 1545)
    caption(d, "*Mold spores* were *linked* to their deaths", 1350, 0.15, t, size=68, maxw=940)
    return im

def s_curse(t):
    im = BG_MOLD.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "The real *mummy's curse?*", 290, 0.0, t, size=90)
    mummy(d, 540, 880, 620, t, mold=ease((t - 0.8) / 1.2))
    spores(d, 540, 900, 300, 500, t, t0=1.0)
    if t > 1.9:
        p = back((t - 1.95) / 0.35)
        f = font(FONT_B, int(170 * max(0.05, p))); s = "FUNGUS"
        d.text(((W - f.getlength(s)) / 2 + 6, 1250 + 8), s, font=f, fill=(0, 0, 0, 160))
        d.text(((W - f.getlength(s)) / 2, 1250), s, font=f, fill=YEL + (255,))
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The *real* mummy's curse", 270, 0.05, t, size=84)
    mummy(d, 540, 720, 420, t, mold=0.5)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1060, W - 150, 1220], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1093), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1240, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Squires et al., Int. J. Cultural Property (2026) · Univ. of Staffordshire", 1350, 0.5, t, size=27, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    creds = " · ".join(CR[k]["endcard"] for k in ("mummy1.jpg", "aspergillus.jpg", "effigy.jpg")
                       if k in CR and os.path.exists(os.path.join(PD, k)))
    caption(d, "Image: " + creds + " · Drawings: Nerd Burps", 1400, 0.6, t, size=23, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "study": s_study, "hands": s_hands, "heads": s_heads, "advice": s_advice, "mold": s_mold,
         "toxic": s_toxic, "poland": s_poland, "linked": s_linked, "curse": s_curse, "end": s_end}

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
