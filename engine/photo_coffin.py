"""12.27.26 Coffin reel: Westminster Abbey's Roman sarcophagus held a medieval abbot.
W. Rodwell, "Westminster Abbey's Roman Sarcophagus and its Afterlife", Journal of the British Archaeological
Association 179(1) (2026), doi:10.1080/00681288.2026.2675788 (Taylor & Francis release).
The limestone sarcophagus is inscribed for Valerius Amandinus (a wealthy Roman Briton, c. AD 300-400; RIB 16).
A large cross carved on its lid dates to the 10th/11th century. Radiocarbon (SUERC): bones AD 987-1052.
Skeleton (PCA, J. Y. Langthorne): man aged 35-49, about 5 ft 9 in. Candidates: Abbot Aelfwig (d. c. 1020),
the strongest, or his successor Wulnoth (d. 1049).
Photos: Wikimedia refused this cloud address (HTTP 429 robot policy) on the run day, so there are no photos of the
sarcophagus itself; the setting uses two NASA ISS photos of London (public domain, engine/photos/12.27.26).
Cartoon illustrations for the coffin, skeleton, radiocarbon dates, timeline, height and the abbot.
Adds reusable sarcophagus_front(), sarcophagus_top(), skeleton() and monk().
Usage: python3 photo_coffin.py stills 1.0 9.5 ...   |   python3 photo_coffin.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.27.26")
CR = json.load(open(os.path.join(PD, "credits.json")))
NIGHT = ph.load(os.path.join(PD, "london_night.jpg"))   # 1920x1280
DAY = ph.load(os.path.join(PD, "london_day.jpg"))       # 1920x1271
C = {k: CR[k + ".jpg"]["onscreen"] for k in ["london_night", "london_day"]}

BG_CRYPT = grad((44, 36, 30), (16, 13, 12))
BG_LAB = grad((18, 26, 52), (10, 12, 28))
BG_NIGHT = ph.blurred_bg(NIGHT, dark=0.55, tint=(60, 40, 90))
PR_NIGHT = ph.framed_print(NIGHT, 640, rot=-2)
STONE = (206, 192, 160)
STONE_D = (160, 146, 116)
STONE_L = (228, 216, 188)
BONE = (240, 232, 210)
RED = (255, 120, 90)

DUR = {"hook": 3.25, "abbey": 7.05, "roman": 2.4, "nothis": 2.6, "carbon": 5.12, "gap": 3.18,
       "cross": 3.9, "man": 4.12, "suspect": 4.8, "end": 3.5}
ORDER = ["hook", "abbey", "roman", "nothis", "carbon", "gap", "cross", "man", "suspect", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- reusable cartoon bits ----------
def sarcophagus_front(d, cx, cy, w, h, a=255, text=True):
    """Front view of a stone sarcophagus (box + lid) with an inscription panel. (cx, cy) = centre of the box."""
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    d.rounded_rectangle([x0 + 14, y1 - 6, x1 + 14, y1 + 22], radius=10, fill=(0, 0, 0, int(a * 0.35)))
    d.rectangle([x0, y0, x1, y1], fill=STONE + (a,), outline=STONE_D + (a,), width=5)
    lid_h = h * 0.22
    d.polygon([(x0 - 18, y0), (x1 + 18, y0), (x1 + 4, y0 - lid_h), (x0 - 4, y0 - lid_h)], fill=STONE_L + (a,), outline=STONE_D + (a,))
    # inscription tablet with "ears" (tabula ansata)
    tw, th = w * 0.56, h * 0.52
    tx0, ty0 = cx - tw / 2, cy - th / 2 + 6
    d.rectangle([tx0, ty0, tx0 + tw, ty0 + th], outline=STONE_D + (a,), width=6)
    for s in (-1, 1):
        ex = cx + s * (tw / 2 + 2)
        d.polygon([(ex, ty0 + th * 0.2), (ex + s * 46, ty0 + th / 2), (ex, ty0 + th * 0.8)], outline=STONE_D + (a,), fill=STONE + (a,))
        d.line([(ex, ty0 + th * 0.2), (ex + s * 46, ty0 + th / 2), (ex, ty0 + th * 0.8)], fill=STONE_D + (a,), width=6)
    if text:
        f = font(FONT_B, int(h * 0.1))
        for i, s in enumerate(["MEMORIAE", "VALERI", "AMANDINI"]):
            d.text((cx - f.getlength(s) / 2, ty0 + 16 + i * h * 0.135), s, font=f, fill=(110, 92, 66, a))
    # weathering speckles
    for i in range(26):
        px = x0 + 20 + (i * 97) % (w - 40); py = y0 + 14 + (i * 53) % (h - 28)
        if tx0 - 10 < px < tx0 + tw + 10 and ty0 - 10 < py < ty0 + th + 10: continue
        d.ellipse([px, py, px + 6, py + 6], fill=STONE_D + (int(a * 0.5),))

def sarcophagus_top(d, cx, cy, w, h, a=255, lid=1.0, cross=0.0, inner=None):
    """Top-down view: a stone box (w x h) whose lid slides off to the right as lid goes 1 -> 0.
    cross 0..1 draws the relief cross on the lid. inner(d) draws whatever lies inside (called before the lid)."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle([x0 + 16, y0 + 22, x1 + 16, y1 + 22], radius=24, fill=(0, 0, 0, int(a * 0.4)))
    d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=STONE + (a,), outline=STONE_D + (a,), width=6)
    b = 34
    d.rounded_rectangle([x0 + b, y0 + b, x1 - b, y1 - b], radius=14, fill=(52, 42, 34, a))
    if inner: inner(d)
    if lid > 0:
        off = (1 - lid) * (w + 120)
        lx0, ly0, lx1, ly1 = x0 - 8 + off, y0 - 8, x1 + 8 + off, y1 + 8
        d.rounded_rectangle([lx0 + 10, ly0 + 14, lx1 + 10, ly1 + 14], radius=26, fill=(0, 0, 0, int(a * 0.35)))
        d.rounded_rectangle([lx0, ly0, lx1, ly1], radius=26, fill=STONE_L + (a,), outline=STONE_D + (a,), width=6)
        if cross > 0:
            mx, my = (lx0 + lx1) / 2, (ly0 + ly1) / 2
            L = (lx1 - lx0) * 0.42; S = (ly1 - ly0) * 0.36
            cw = 30
            pv = clamp(cross / 0.6); ph_ = clamp((cross - 0.5) / 0.5)
            if pv > 0:
                d.rectangle([mx - L, my - cw / 2, mx - L + 2 * L * pv, my + cw / 2], fill=STONE_D + (a,))
            if ph_ > 0:
                d.rectangle([mx - L * 0.45 - cw / 2, my - S * ph_, mx - L * 0.45 + cw / 2, my + S * ph_], fill=STONE_D + (a,))
            if cross > 0.98:
                for (px, py) in [(mx - L, my), (mx + L, my), (mx - L * 0.45, my - S), (mx - L * 0.45, my + S)]:
                    d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=STONE_D + (a,))

def skeleton(d, cx, top, h, a=255, col=BONE):
    """A simple standing cartoon skeleton, head top at `top`, height h, centred on cx."""
    lw = max(4, int(h / 60))
    c = col + (a,)
    hr = h * 0.075
    hy = top + hr
    d.ellipse([cx - hr, top, cx + hr, top + hr * 2.1], fill=c)
    for s in (-1, 1):
        d.ellipse([cx + s * hr * 0.42 - hr * 0.22, hy - hr * 0.05, cx + s * hr * 0.42 + hr * 0.22, hy + hr * 0.42], fill=(30, 24, 20, a))
    d.rectangle([cx - hr * 0.5, top + hr * 1.9, cx + hr * 0.5, top + hr * 2.3], fill=c)
    neck = top + hr * 2.3
    pelvis = top + h * 0.5
    d.line([(cx, neck), (cx, pelvis)], fill=c, width=lw + 2)
    for i in range(5):
        ry = neck + h * 0.05 + i * h * 0.035
        rw = h * (0.11 - i * 0.008)
        d.arc([cx - rw, ry - h * 0.02, cx + rw, ry + h * 0.05], 180, 360, fill=c, width=lw)
        d.arc([cx - rw, ry - h * 0.02, cx + rw, ry + h * 0.05], 0, 180, fill=c, width=max(2, lw - 2))
    sh = neck + h * 0.03
    d.line([(cx - h * 0.12, sh), (cx + h * 0.12, sh)], fill=c, width=lw)
    for s in (-1, 1):
        ex, ey = cx + s * h * 0.15, sh + h * 0.17
        d.line([(cx + s * h * 0.12, sh), (ex, ey)], fill=c, width=lw)
        hx, hy2 = cx + s * h * 0.16, ey + h * 0.17
        d.line([(ex, ey), (hx, hy2)], fill=c, width=lw)
        d.ellipse([hx - lw * 1.6, hy2 - lw, hx + lw * 1.6, hy2 + lw * 2.2], fill=c)
    d.ellipse([cx - h * 0.08, pelvis - h * 0.02, cx + h * 0.08, pelvis + h * 0.06], fill=c)
    for s in (-1, 1):
        kx, ky = cx + s * h * 0.06, pelvis + h * 0.24
        d.line([(cx + s * h * 0.05, pelvis + h * 0.04), (kx, ky)], fill=c, width=lw + 1)
        d.ellipse([kx - lw, ky - lw, kx + lw, ky + lw], fill=c)
        fx, fy = cx + s * h * 0.065, top + h * 0.97
        d.line([(kx, ky), (fx, fy)], fill=c, width=lw + 1)
        d.line([(fx, fy), (fx + s * h * 0.05, fy + h * 0.02)], fill=c, width=lw + 1)

def skeleton_layer(h, a=255, rot=90):
    """Skeleton on its own RGBA layer, rotated (90 = lying down, head on the left)."""
    lay = Image.new("RGBA", (int(h * 0.5), int(h * 1.05)), (0, 0, 0, 0))
    skeleton(ImageDraw.Draw(lay, "RGBA"), lay.width / 2, 4, h, a)
    return lay.rotate(rot, expand=True, resample=Image.BICUBIC)

SKL_LYING = skeleton_layer(520)

def monk(d, cx, base, h, a=255, col=(92, 64, 44)):
    """Silhouette of a hooded medieval monk in a robe (base = feet y)."""
    top = base - h
    hr = h * 0.13
    d.polygon([(cx - h * 0.1, top + hr * 1.6), (cx + h * 0.1, top + hr * 1.6), (cx + h * 0.27, base), (cx - h * 0.27, base)], fill=col + (a,))
    d.ellipse([cx - hr * 1.2, top, cx + hr * 1.2, top + hr * 2.4], fill=col + (a,))
    d.ellipse([cx - hr * 0.72, top + hr * 0.55, cx + hr * 0.72, top + hr * 2.0], fill=(26, 18, 14, a))
    d.line([(cx - h * 0.15, top + h * 0.52), (cx + h * 0.15, top + h * 0.52)], fill=(200, 170, 110, a), width=max(4, int(h / 70)))
    d.line([(cx + h * 0.02, top + h * 0.52), (cx + h * 0.04, top + h * 0.74)], fill=(200, 170, 110, a), width=max(3, int(h / 90)))
    # sleeves
    d.polygon([(cx - h * 0.2, top + h * 0.4), (cx + h * 0.2, top + h * 0.4), (cx + h * 0.16, top + h * 0.5), (cx - h * 0.16, top + h * 0.5)],
              fill=tuple(max(0, v - 18) for v in col) + (a,))

def qmark(d, x, y, size, a, col=YEL):
    f = font(FONT_B, size)
    d.text((x + 4, y + 5), "?", font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), "?", font=f, fill=col + (a,))

def atom(d, x, y, r, t, a=255, col=(140, 220, 255)):
    for k in range(3):
        ang = t * 1.6 + k * math.pi / 3
        pts = []
        for i in range(33):
            u = 2 * math.pi * i / 32
            ex, ey = r * math.cos(u), r * 0.38 * math.sin(u)
            pts.append((x + ex * math.cos(ang) - ey * math.sin(ang), y + ex * math.sin(ang) + ey * math.cos(ang)))
        d.line(pts, fill=col + (int(a * 0.8),), width=4)
    d.ellipse([x - r * 0.22, y - r * 0.22, x + r * 0.22, y + r * 0.22], fill=YEL + (a,))

def bone_icon(d, x, y, L, a=255, ang=-0.4):
    ca, sa = math.cos(ang), math.sin(ang)
    p0 = (x - L / 2 * ca, y - L / 2 * sa); p1 = (x + L / 2 * ca, y + L / 2 * sa)
    d.line([p0, p1], fill=BONE + (a,), width=int(L * 0.16))
    for (px, py) in (p0, p1):
        for s in (-1, 1):
            ox, oy = -sa * L * 0.07 * s, ca * L * 0.07 * s
            d.ellipse([px + ox - L * 0.09, py + oy - L * 0.09, px + ox + L * 0.09, py + oy + L * 0.09], fill=BONE + (a,))

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(NIGHT, t, DUR["hook"] + 0.5, z0=1.05, z1=1.15, c0=(0.47, 0.52), c1=(0.46, 0.52))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "This *Roman coffin*", 280, 0.0, t, size=96, maxw=1000)
    caption(d, "had the *WRONG BODY* inside!", 1330, 1.25, t, size=84, maxw=980)
    ph.label_tag(d, 540, 520, "London from space", ease((t - 0.3) / 0.4), size=34)
    ph.credit(d, C["london_night"])
    return im

def s_abbey(t):
    im = ph.kenburns(DAY, t, DUR["abbey"] + 0.5, z0=1.0, z1=1.14, c0=(0.3, 0.5), c1=(0.24, 0.48))
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "At *Westminster Abbey* in London", 280, 0.1, t, size=74, maxw=980)
    ph.label_tag(d, 540, 540, "London from the ISS, 2005", ease((t - 0.5) / 0.4), size=34)
    if t > 2.2:
        panel(d, 1180, 1545)
        caption(d, "a stone coffin carved for", 1210, 2.3, t, size=56, fnt=FONT_M, maxw=960)
        caption(d, "a rich Roman Briton:", 1290, 3.6, t, size=56, fnt=FONT_M, maxw=960)
        caption(d, "*Valerius Amandinus*", 1385, 5.2, t, size=78, maxw=980)
    ph.credit(d, C["london_day"])
    return im

def s_roman(t):
    im = BG_CRYPT.copy(); d = ImageDraw.Draw(im, "RGBA")
    p = back((t + 0.15) / 0.5)
    sarcophagus_front(d, 540, 900, 820 * (0.85 + 0.15 * p), 420 * (0.85 + 0.15 * p))
    caption(d, "He lived about", 300, 0.0, t, size=62, fnt=FONT_M)
    caption(d, "*1,700 years ago*", 390, 0.5, t, size=96)
    caption(d, "\"To the memory of Valerius Amandinus\"", 1200, 0.9, t, size=40, fnt=FONT_M, col=(225, 210, 180), maxw=980)
    ph.label_tag(d, 540, 1300, "AD 300-400", ease((t - 1.2) / 0.3), size=44)
    return im

def s_nothis(t):
    im = BG_CRYPT.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "But the skeleton", 290, 0.0, t, size=78)
    caption(d, "*isn't his!*", 390, 1.6, t, size=110)
    lid = 1 - ease((t - 0.1) / 0.9)
    def inner(dd):
        im.paste(SKL_LYING, (int(540 - SKL_LYING.width / 2), int(900 - SKL_LYING.height / 2)), SKL_LYING)
    sarcophagus_top(d, 540, 900, 700, 300, lid=lid, inner=inner)
    d = ImageDraw.Draw(im, "RGBA")
    if t > 1.2:
        for i, (x, y) in enumerate([(160, 650), (860, 640), (880, 1060)]):
            qmark(d, x, y + 8 * math.sin(t * 4 + i), 120, int(255 * ease((t - 1.2 - i * 0.15) / 0.3)))
    return im

def s_carbon(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "*Radiocarbon* dating", 290, 0.05, t, size=88)
    bone_icon(d, 540, 700, 420, int(255 * ease(t / 0.4)))
    for i, (x, y) in enumerate([(250, 560), (830, 560), (300, 860), (800, 860)]):
        aa = ease((t - 0.3 - i * 0.15) / 0.3)
        if aa > 0: atom(d, x, y + 10 * math.sin(t * 2 + i), 62, t + i, int(255 * aa))
    if t > 0.9:
        d.text((540 - font(FONT_B, 40).getlength("carbon-14 clock") / 2, 960), "carbon-14 clock", font=font(FONT_B, 40),
               fill=(140, 220, 255, int(255 * ease((t - 0.9) / 0.3))))
    if t > 1.6:
        panel(d, 1130, 1545)
        caption(d, "puts the bones between", 1165, 1.7, t, size=56, fnt=FONT_M)
        fb = font(FONT_B, 120)
        p1 = ease((t - 2.55) / 0.35); p2 = ease((t - 3.8) / 0.35)
        if p1 > 0:
            s = "AD 987"
            d.text((540 - fb.getlength(s) / 2, 1250 + (1 - p1) * 30), s, font=fb, fill=YEL + (int(255 * p1),))
        if p2 > 0:
            s = "– 1052"
            d.text((540 - fb.getlength(s) / 2, 1380 + (1 - p2) * 30), s, font=fb, fill=YEL + (int(255 * p2),))
    return im

def s_gap(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "That's *600+ years*", 290, 0.0, t, size=92)
    caption(d, "after the Romans!", 410, 0.9, t, size=72, fnt=FONT_M)
    x0, x1, y = 90, 990, 960
    def X(yr): return x0 + (x1 - x0) * yr / 1100
    p = ease(t / 0.6)
    d.line([(x0, y), (x0 + (x1 - x0) * p, y)], fill=(255, 255, 255, 200), width=6)
    fm = font(FONT_M, 34)
    for yr in (0, 500, 1000):
        if X(yr) <= x0 + (x1 - x0) * p:
            d.line([(X(yr), y - 16), (X(yr), y + 16)], fill=(255, 255, 255, 200), width=4)
            s = f"AD {yr}" if yr else "AD 1"
            d.text((X(yr) - fm.getlength(s) / 2, y + 30), s, font=fm, fill=(200, 210, 235, 230))
    ar = ease((t - 0.3) / 0.4)
    if ar > 0:
        d.rounded_rectangle([X(300), y - 120, X(400), y - 30], radius=16, fill=RED + (int(255 * ar),))
        fb = font(FONT_B, 40)
        d.text((X(350) - fb.getlength("Valerius") / 2, y - 190), "Valerius", font=fb, fill=RED + (int(255 * ar),))
    br = ease((t - 0.7) / 0.4)
    if br > 0:
        d.rounded_rectangle([X(987), y - 120, X(1052), y - 30], radius=12, fill=YEL + (int(255 * br),))
        fb = font(FONT_B, 40)
        d.text((X(1020) - fb.getlength("bones") / 2 - 20, y - 190), "bones", font=fb, fill=YEL + (int(255 * br),))
    gp = ease((t - 1.1) / 0.8)
    if gp > 0:
        ya = y + 150
        xe = X(400) + (X(987) - X(400)) * gp
        d.line([(X(400), ya), (xe, ya)], fill=YEL + (255,), width=8)
        d.line([(X(400), ya - 20), (X(400), ya + 20)], fill=YEL + (255,), width=8)
        if gp > 0.98:
            d.line([(X(987), ya - 20), (X(987), ya + 20)], fill=YEL + (255,), width=8)
            fb = font(FONT_B, 54)
            s = "600+ years"
            d.text((540 - fb.getlength(s) / 2, ya + 30), s, font=fb, fill=YEL + (255,))
    return im

def s_cross(t):
    im = BG_CRYPT.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "A *Christian cross*", 290, 0.0, t, size=88)
    caption(d, "was carved into the *lid*", 400, 0.6, t, size=66, fnt=FONT_M)
    sarcophagus_top(d, 540, 880, 760, 330, lid=1.0, cross=ease((t - 0.5) / 1.6))
    if t > 2.0:
        panel(d, 1240, 1520)
        caption(d, "when the coffin got *recycled!*", 1275, 2.1, t, size=64, maxw=980)
        caption(d, "Lid cross: 10th or 11th century", 1395, 2.5, t, size=40, fnt=FONT_M, col=(215, 210, 230))
    return im

def s_man(t):
    im = BG_CRYPT.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "The man was", 290, 0.0, t, size=64, fnt=FONT_M)
    caption(d, "*35-49* years old", 380, 0.6, t, size=92)
    # ruler
    rx, rb, rt = 300, 1440, 740
    ra = int(255 * ease((t - 0.3) / 0.4))
    d.rectangle([rx - 30, rt - 20, rx, rb], fill=(235, 200, 90, ra))
    for i in range(0, 15):
        yy = rb - i * (rb - rt) / 14
        d.line([(rx - 30, yy), (rx - 30 + (26 if i % 2 == 0 else 14), yy)], fill=(80, 60, 20, ra), width=3)
    sp = ease((t - 0.2) / 0.5)
    if sp > 0:
        skeleton(d, 560, rb - (rb - 760) * 1.0, (rb - 760), int(255 * sp))
    hp = ease((t - 2.7) / 0.5)
    if hp > 0:
        d.line([(rx, 760), (760, 760)], fill=YEL + (int(255 * hp),), width=5)
        fb = font(FONT_B, 70)
        d.text((790, 712), "5'9\"", font=fb, fill=YEL + (int(255 * hp),))
        d.text((790, 795), "(~175 cm)", font=font(FONT_M, 38), fill=(230, 220, 200, int(255 * hp)))
    return im

def s_suspect(t):
    im = BG_NIGHT.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The *top suspect?*", 290, 0.0, t, size=92)
    mp = ease((t - 1.1) / 0.5)
    if mp > 0:
        # spotlight
        d.ellipse([290, 1270, 790, 1350], fill=(255, 230, 150, int(60 * mp)))
        monk(d, 540, 1310, 640 * (0.9 + 0.1 * back(clamp((t - 1.1) / 0.5))), int(255 * mp), col=(120, 86, 58))
        ph.label_tag(d, 540, 560, "Saxon abbot", ease((t - 1.3) / 0.3), size=44)
    if t > 2.3:
        panel(d, 1350, 1545)
        caption(d, "Abbot *Aelfwig* (died c. 1020)", 1375, 2.4, t, size=64, maxw=1000)
        caption(d, "(or his successor Wulnoth, died 1049)", 1470, 3.3, t, size=36, fnt=FONT_M, col=(215, 210, 230), maxw=1000)
    return im

def s_end(t):
    im = BG_NIGHT.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A Roman coffin, *a Saxon tenant*", 270, 0.05, t, size=62, maxw=1000)
    ph.place(im, PR_NIGHT, 540, 700 + 8 * math.sin(t * 1.5), scale=0.95 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1130, W - 150, 1290], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1163), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1310, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Rodwell, J. British Archaeological Association (2026)", 1410, 0.5, t, size=30, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: NASA/ISS (public domain) · Illustrations: Nerd Burps", 1465, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "abbey": s_abbey, "roman": s_roman, "nothis": s_nothis, "carbon": s_carbon,
         "gap": s_gap, "cross": s_cross, "man": s_man, "suspect": s_suspect, "end": s_end}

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
            if k in ("roman", "nothis", "carbon", "gap", "cross", "man", "suspect"):
                ph.credit(d, "Illustration: Nerd Burps")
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
