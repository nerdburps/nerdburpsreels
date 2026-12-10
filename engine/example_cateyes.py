"""12.10.26 CatEyes reel: after brain surgery, a man sees his cat's eye features on human faces
(Duchaine, Mello Guarini & Nosker, Cortex 2026, Dartmouth College).

Reusable drawings: eye() (morphs a human eye into a cat eye: almond shape, iris colour, pupil size),
human_face() (cartoon face whose eyes can turn cat-like, with optional tabby stripes), cat_face()
(gray tabby that can take on human eyes), brain() (side-view brain with a highlighted temporal lobe,
a blood-vessel tangle and a removed patch), poodle(), bus(), thought_bubble(), big_text().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_cateyes_timing.json")))

BG_NIGHT = grad((24, 18, 60), (12, 14, 38))
SKIN = (240, 196, 160)
SKIN_D = (205, 150, 118)
HAIR = (70, 48, 40)
CAT = (150, 150, 162)
CAT_D = (92, 92, 106)
CAT_L = (205, 205, 215)
CAT_IRIS = (170, 210, 90)
HUM_IRIS = (120, 80, 50)
PINK = (240, 150, 170)
RED = (255, 90, 100)
BRAIN = (238, 170, 190)
BRAIN_D = (200, 120, 150)

def lerp(a, b, u): return a + (b - a) * u
def lerpc(c1, c2, u): return tuple(int(lerp(x, y, u)) for x, y in zip(c1, c2))

# ---------------- drawings ----------------
def eye(d, x, y, w, catness=0.0, pupil=0.0, a=255, side=1, iris_col=None, blink=0.0):
    """Eye centred at (x, y), half-width w. catness 0 = human (white, round, small iris) -> 1 = cat (almond,
    tilted, iris fills the eye). pupil 0..1 enlarges the pupil. side=+1 right eye (outer corner to the right)."""
    h = w * lerp(0.55, 0.62, catness) * (1 - blink)
    k = lerp(0.5, 0.95, catness)  # profile exponent: 0.5 = ellipse, ~1 = pointed almond
    tilt = lerp(0, 0.28, catness) * side
    up, lo = [], []
    n = 24
    for i in range(n + 1):
        u = -1 + 2 * i / n
        base = (1 - u * u) ** k if abs(u) < 1 else 0
        yy = y - tilt * u * w * 0.5
        up.append((x + u * w, yy - h * base))
        lo.append((x + u * w, yy + h * base * lerp(1.0, 0.85, catness)))
    poly = up + lo[::-1]
    sclera = lerpc((250, 250, 250), iris_col or CAT_IRIS, catness)
    d.polygon(poly, fill=sclera + (a,))
    if h > 2:
        ir = lerp(w * 0.42, w * 0.9, catness)
        ir = min(ir, h * 1.15) if catness < 0.5 else ir
        icol = lerpc(HUM_IRIS, iris_col or CAT_IRIS, catness)
        # clip iris to the eye by drawing on a mask
        m = Image.new("L", (int(w * 2 + 4), int(w * 2 + 4)), 0)
        md = ImageDraw.Draw(m)
        ox, oy = x - w - 2, y - w - 2
        md.polygon([(px - ox, py - oy) for px, py in poly], fill=255)
        layer = Image.new("RGBA", m.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        cx, cy = x - ox, y - oy
        ld.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=icol + (a,))
        pr = lerp(w * 0.18, w * 0.62, pupil)
        pw = pr * lerp(1.0, 0.7, catness * (1 - pupil))
        ld.ellipse([cx - pw, cy - pr, cx + pw, cy + pr], fill=(15, 12, 20, a))
        ld.ellipse([cx - pr * 0.55 - w * 0.08, cy - pr * 0.75 - w * 0.08, cx - pr * 0.55 + w * 0.08, cy - pr * 0.75 + w * 0.08], fill=(255, 255, 255, int(a * 0.9)))
        alpha = Image.composite(layer.getchannel("A"), Image.new("L", m.size, 0), m)
        layer.putalpha(alpha)
        d._image.alpha_composite(layer, (int(ox), int(oy))) if hasattr(d, "_image") else None
    d.line(up, fill=(40, 28, 30, a), width=max(4, int(w * 0.09)))
    if catness > 0.3:
        d.line(lo, fill=(40, 28, 30, int(a * catness)), width=max(3, int(w * 0.06)))

def stripes(d, cx, top, s, a):
    """Tabby 'M' stripes on a forehead."""
    col = (70, 70, 84, a)
    wd = max(5, int(s * 0.035))
    d.line([(cx - s * 0.05, top), (cx - s * 0.04, top + s * 0.2)], fill=col, width=wd)
    d.line([(cx + s * 0.05, top), (cx + s * 0.04, top + s * 0.2)], fill=col, width=wd)
    d.line([(cx - s * 0.2, top + s * 0.02), (cx - s * 0.14, top + s * 0.19)], fill=col, width=wd)
    d.line([(cx + s * 0.2, top + s * 0.02), (cx + s * 0.14, top + s * 0.19)], fill=col, width=wd)
    for sg in (-1, 1):
        for j in range(2):
            yy = top + s * (0.38 + j * 0.09)
            d.line([(cx + sg * s * 0.36, yy), (cx + sg * s * 0.45, yy + s * 0.03)], fill=col, width=wd)

def human_face(d, cx, cy, s, t, catness=0.0, pupil=0.0, stripe=0.0, a=255, hair=HAIR, skin=SKIN, smile=0.6):
    """Front-view cartoon face, s = head width."""
    hw, hh = s * 0.5, s * 0.62
    # ears
    for sg in (-1, 1):
        d.ellipse([cx + sg * hw - s * 0.08, cy - s * 0.06, cx + sg * hw + s * 0.08, cy + s * 0.14], fill=lerpc(skin, SKIN_D, 0.3) + (a,))
    # neck + shirt
    d.rectangle([cx - s * 0.16, cy + hh * 0.8, cx + s * 0.16, cy + hh * 1.15], fill=lerpc(skin, SKIN_D, 0.25) + (a,))
    d.rounded_rectangle([cx - s * 0.62, cy + hh * 1.08, cx + s * 0.62, cy + hh * 1.42], radius=int(s * 0.2), fill=(80, 120, 220, a))
    d.ellipse([cx - hw, cy - hh, cx + hw, cy + hh], fill=skin + (a,))
    # hair
    d.chord([cx - hw * 1.04, cy - hh * 1.08, cx + hw * 1.04, cy + hh * 0.2], 180, 360, fill=hair + (a,))
    d.ellipse([cx - hw * 1.0, cy - hh * 0.62, cx - hw * 0.55, cy - hh * 0.05], fill=hair + (a,))
    if stripe > 0:
        stripes(d, cx, cy - hh * 0.55, s, int(a * stripe * 0.8))
    # brows
    for sg in (-1, 1):
        d.line([(cx + sg * s * 0.28, cy - s * 0.16), (cx + sg * s * 0.1, cy - s * 0.19)], fill=hair + (a,), width=max(5, int(s * 0.03)))
    blink = 1.0 if (t % 3.1) < 0.1 else 0.0
    for sg in (-1, 1):
        eye(d, cx + sg * s * 0.2, cy - s * 0.04, s * 0.11, catness, pupil, a, side=sg, blink=blink)
    # nose + mouth
    d.line([(cx, cy + s * 0.02), (cx - s * 0.03, cy + s * 0.16), (cx + s * 0.02, cy + s * 0.17)], fill=SKIN_D + (a,), width=max(4, int(s * 0.022)))
    d.arc([cx - s * 0.15, cy + s * 0.18, cx + s * 0.15, cy + s * 0.18 + s * 0.16 * smile + 2], 15, 165, fill=(150, 60, 70, a), width=max(4, int(s * 0.025)))

def cat_face(d, cx, cy, s, t, human=0.0, a=255, pupil=0.3):
    """Front-view gray tabby head, s = head width. human 0..1 swaps in human eyes."""
    hw, hh = s * 0.5, s * 0.43
    for sg in (-1, 1):
        ear = [(cx + sg * s * 0.42, cy - hh * 0.35), (cx + sg * s * 0.36, cy - hh * 1.45), (cx + sg * s * 0.08, cy - hh * 0.85)]
        d.polygon(ear, fill=CAT + (a,))
        inner = [(cx + sg * s * 0.36, cy - hh * 0.5), (cx + sg * s * 0.34, cy - hh * 1.2), (cx + sg * s * 0.16, cy - hh * 0.85)]
        d.polygon(inner, fill=PINK + (a,))
    d.ellipse([cx - hw, cy - hh, cx + hw, cy + hh], fill=CAT + (a,))
    d.ellipse([cx - hw * 0.62, cy - hh * 0.1, cx + hw * 0.62, cy + hh * 0.98], fill=CAT_L + (a,))
    stripes(d, cx, cy - hh * 0.92, s, a)
    for sg in (-1, 1):
        e = eye  # cat eye that can become a human eye
        e(d, cx + sg * s * 0.2, cy - hh * 0.12, s * 0.12, catness=1 - human, pupil=pupil * (1 - human), a=a, side=sg)
    # nose, mouth, whiskers
    nx, ny = cx, cy + hh * 0.3
    d.polygon([(nx - s * 0.05, ny), (nx + s * 0.05, ny), (nx, ny + s * 0.05)], fill=PINK + (a,))
    d.arc([nx - s * 0.08, ny + s * 0.02, nx, ny + s * 0.1], 0, 180, fill=(70, 70, 84, a), width=max(3, int(s * 0.015)))
    d.arc([nx, ny + s * 0.02, nx + s * 0.08, ny + s * 0.1], 0, 180, fill=(70, 70, 84, a), width=max(3, int(s * 0.015)))
    for sg in (-1, 1):
        for j in range(3):
            wob = math.sin(t * 3 + j) * s * 0.01
            d.line([(nx + sg * s * 0.12, ny + s * 0.03 + j * s * 0.025), (nx + sg * s * 0.48, ny - s * 0.03 + j * s * 0.05 + wob)], fill=(250, 250, 255, int(a * 0.8)), width=max(2, int(s * 0.008)))

def brain(d, cx, cy, s, t, lobe=0.0, tangle=0.0, removed=0.0, a=255):
    """Side-view brain (facing left), s = width. lobe highlights the temporal lobe (lower middle)."""
    blobs = [(-0.3, -0.12, 0.26, 0.22), (0.0, -0.2, 0.3, 0.24), (0.28, -0.1, 0.24, 0.24), (0.32, 0.12, 0.2, 0.18),
             (-0.28, 0.1, 0.22, 0.18), (0.02, 0.06, 0.3, 0.22)]
    for bx, by, rx, ry in blobs:
        d.ellipse([cx + (bx - rx) * s, cy + (by - ry) * s, cx + (bx + rx) * s, cy + (by + ry) * s], fill=BRAIN + (a,))
    # cerebellum + stem
    d.ellipse([cx + 0.22 * s, cy + 0.14 * s, cx + 0.46 * s, cy + 0.32 * s], fill=BRAIN_D + (a,))
    d.rounded_rectangle([cx + 0.1 * s, cy + 0.2 * s, cx + 0.2 * s, cy + 0.46 * s], radius=int(0.05 * s), fill=BRAIN_D + (a,))
    # temporal lobe
    tl = [cx - 0.26 * s, cy + 0.04 * s, cx + 0.16 * s, cy + 0.27 * s]
    lc = lerpc(BRAIN, YEL, lobe * 0.8)
    d.ellipse(tl, fill=lc + (a,), outline=(YEL + (int(a * lobe),)) if lobe > 0 else None, width=8)
    # folds
    rnd = random.Random(4)
    for k in range(9):
        x0 = cx + rnd.uniform(-0.45, 0.4) * s
        y0 = cy + rnd.uniform(-0.32, 0.0) * s
        d.arc([x0, y0, x0 + 0.18 * s, y0 + 0.12 * s], rnd.choice([200, 220, 0]), rnd.choice([320, 340, 150]), fill=BRAIN_D + (a,), width=max(4, int(s * 0.012)))
    d.arc([cx - 0.3 * s, cy - 0.04 * s, cx + 0.22 * s, cy + 0.12 * s], 190, 350, fill=BRAIN_D + (a,), width=max(5, int(s * 0.016)))
    px, py = cx + 0.02 * s, cy + 0.16 * s
    if tangle > 0 and removed < 1:
        rr = random.Random(7)
        ta = int(a * tangle * (1 - removed))
        for k in range(7):
            pts = []
            ang0 = rr.uniform(0, 6.28)
            for j in range(10):
                ang = ang0 + j * 0.9 + math.sin(t * 2 + k) * 0.1
                rad = s * 0.055 * (0.4 + 0.6 * math.sin(j * 0.7 + k))
                pts.append((px + math.cos(ang) * rad * 1.4, py + math.sin(ang) * rad))
            d.line(pts, fill=RED + (ta,), width=max(4, int(s * 0.012)))
    if removed > 0:
        r = 0.09 * s
        d.ellipse([px - r * 1.3, py - r, px + r * 1.3, py + r], fill=(50, 30, 60, int(a * removed)))
        for k in range(14):
            ang = k / 14 * 6.28
            if k % 2: continue
            d.arc([px - r * 1.5, py - r * 1.2, px + r * 1.5, py + r * 1.2], math.degrees(ang), math.degrees(ang) + 12, fill=WHITE + (int(a * removed),), width=5)

def poodle(d, cx, cy, s, t, a=255, col=(250, 248, 245)):
    """Fluffy poodle head, s = head width."""
    dark = lerpc(col, (150, 140, 140), 0.35)
    for sg in (-1, 1):
        for j in range(3):
            d.ellipse([cx + sg * s * 0.42 - s * 0.15, cy - s * 0.05 + j * s * 0.17, cx + sg * s * 0.42 + s * 0.15, cy + s * 0.22 + j * s * 0.17], fill=dark + (a,))
    for k in range(7):
        ang = math.pi + k / 6 * math.pi
        x, y = cx + math.cos(ang) * s * 0.28, cy - s * 0.2 + math.sin(ang) * s * 0.18
        d.ellipse([x - s * 0.14, y - s * 0.14, x + s * 0.14, y + s * 0.14], fill=col + (a,))
    d.ellipse([cx - s * 0.34, cy - s * 0.3, cx + s * 0.34, cy + s * 0.32], fill=col + (a,))
    d.ellipse([cx - s * 0.17, cy + s * 0.06, cx + s * 0.17, cy + s * 0.42], fill=lerpc(col, (230, 225, 220), 0.5) + (a,))
    for sg in (-1, 1):
        d.ellipse([cx + sg * s * 0.14 - s * 0.045, cy - s * 0.04, cx + sg * s * 0.14 + s * 0.045, cy + s * 0.05], fill=INK + (a,))
    d.ellipse([cx - s * 0.06, cy + s * 0.18, cx + s * 0.06, cy + s * 0.27], fill=INK + (a,))
    d.arc([cx - s * 0.08, cy + s * 0.22, cx + s * 0.08, cy + s * 0.36], 20, 160, fill=INK + (a,), width=max(2, int(s * 0.02)))

def bus(d, x0, y0, wd, ht, t, a=255):
    """Side-view city bus. Returns window boxes."""
    d.rounded_rectangle([x0, y0, x0 + wd, y0 + ht], radius=int(ht * 0.12), fill=(250, 190, 40, a), outline=(180, 120, 20, a), width=6)
    d.rectangle([x0 + 10, y0 + ht * 0.72, x0 + wd - 10, y0 + ht * 0.78], fill=(200, 60, 60, a))
    for fx in (0.2, 0.8):
        wx = x0 + wd * fx
        d.ellipse([wx - ht * 0.15, y0 + ht * 0.86, wx + ht * 0.15, y0 + ht * 1.16], fill=(30, 30, 40, a))
        d.ellipse([wx - ht * 0.06, y0 + ht * 0.95, wx + ht * 0.06, y0 + ht * 1.07], fill=(160, 160, 170, a))
    wins = []
    n = 4
    gap = 18
    ww = (wd - 40 - gap * (n - 1)) / n
    for k in range(n):
        bx = x0 + 20 + k * (ww + gap)
        box = [bx, y0 + ht * 0.1, bx + ww, y0 + ht * 0.6]
        d.rounded_rectangle(box, radius=14, fill=(150, 200, 240, a))
        wins.append(box)
    return wins

def thought_bubble(d, cx, cy, r, a=255, tail=None):
    d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=(255, 255, 255, int(a * 0.95)))
    if tail:
        tx, ty = tail
        for k, f in enumerate((0.25, 0.55, 0.8)):
            x, y = lerp(cx, tx, f), lerp(cy + r * 0.6, ty, f)
            rr = r * (0.16 - k * 0.04)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, int(a * 0.95)))

def big_text(d, s, y, size, a=255, col=YEL, cx=W / 2):
    f = font(FONT_B, size)
    x = cx - f.getlength(s) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def label(d, s, x, y, a=255, size=48, col=YEL):
    f = font(FONT_B, size)
    tw = f.getlength(s)
    d.rounded_rectangle([x - tw / 2 - 22, y - 8, x + tw / 2 + 22, y + size + 14], radius=30, fill=(20, 16, 40, int(a * 0.85)), outline=col + (a,), width=4)
    d.text((x - tw / 2, y - 2), s, font=f, fill=col + (a,))

def new_canvas(bg):
    im = bg.copy().convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    d._image = im
    return im, d

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im, d = new_canvas(BG_NIGHT); bg_dots(d, t)
    caption(d, "After *brain surgery,*", 310, 0.0, t, size=88, maxw=1000)
    s = ease(t / 0.5)
    cat = ease((t - c["eyes"]) / 0.8)
    human_face(d, 540, 880, 520 * (0.7 + 0.3 * s), t, catness=cat, pupil=cat * 0.8, stripe=cat * 0.6, a=int(255 * s))
    if t > c["eyes"]:
        caption(d, "he sees his *cat's eyes* on human faces!", 1350, c["eyes"], t, size=74)
    return im

def s_meet(t):
    c = T["meet"]
    im, d = new_canvas(BG_LAB); bg_dots(d, t)
    caption(d, "Meet *Karl*", 300, 0.0, t, size=90)
    if t < c["doctors"]:
        human_face(d, 540, 870, 440, t, smile=0.8)
        return im
    caption(d, "Doctors removed part of his", 410, c["doctors"], t, size=54, fnt=FONT_M)
    caption(d, "*right temporal lobe*", 480, c["doctors"] + 0.2, t, size=78)
    lobe = ease((t - c["doctors"] - 0.6) / 0.5)
    tang = ease((t - c["tangle"]) / 0.4)
    rem = ease((t - c["tangle"] - 1.6) / 0.5)
    brain(d, 540, 960, 760, t, lobe=lobe, tangle=tang, removed=rem)
    if t > c["tangle"]:
        caption(d, "to fix a dangerous *tangle of blood vessels*", 1300, c["tangle"], t, size=62)
    return im

def s_luna(t):
    c = T["luna"]
    im, d = new_canvas(BG_END); bg_dots(d, t, YEL)
    caption(d, "Then his gray tabby cat...", 300, 0.0, t, size=70, fnt=FONT_M)
    p = back(t / 0.5)
    cat_face(d, 540, 860, 560 * max(0.2, p), t, a=int(255 * clamp(p)))
    if t > c["name"]:
        q = back((t - c["name"]) / 0.4)
        big_text(d, "LUNA", 1150, int(150 * max(0.2, q)), a=int(255 * clamp(q)))
    if t > c["everywhere"]:
        caption(d, "started showing up *everywhere*", 1380, c["everywhere"], t, size=66)
    return im

def s_features(t):
    c = T["features"]
    im, d = new_canvas(BG_NIGHT); bg_dots(d, t)
    alm = ease((t - c["almond"]) / 0.6)
    pup = ease((t - c["pupils"]) / 0.6)
    stp = ease((t - c["stripes"]) / 0.6)
    human_face(d, 540, 880, 540, t, catness=alm, pupil=pup, stripe=stp, hair=(40, 30, 28), skin=(225, 180, 140))
    if t > c["almond"]:
        label(d, "almond-shaped eyes", 540, 300, a=int(255 * ease((t - c["almond"]) / 0.3)), size=56)
    if t > c["pupils"]:
        label(d, "huge pupils", 300, 390, a=int(255 * ease((t - c["pupils"]) / 0.3)), size=50)
    if t > c["stripes"]:
        label(d, "stripes!", 790, 390, a=int(255 * ease((t - c["stripes"]) / 0.3)), size=50)
    if t > c["faces"]:
        caption(d, "...on *people's faces!*", 1400, c["faces"], t, size=80)
    return im

def s_reverse(t):
    c = T["reverse"]
    im, d = new_canvas(BG_LAB); bg_dots(d, t)
    caption(d, "And it works in *reverse!*", 300, 0.0, t, size=84)
    hum = ease((t - c["human"]) / 0.7)
    cat_face(d, 540, 900, 560, t, human=hum)
    # swap arrows
    p = ease(t / 0.5)
    f = font(FONT_B, 120)
    d.text((540 - f.getlength("⇄") / 2, 470), "", font=f)
    for sg in (-1, 1):
        ang0 = t * 2 * sg
        r = 360
        pts = [(540 + math.cos(ang0 + sg * u) * r, 900 + math.sin(ang0 + sg * u) * r * 0.9) for u in [i * 0.08 for i in range(10)]]
        d.line(pts, fill=YEL + (int(160 * p),), width=10)
    if t > c["human"]:
        caption(d, "*human eyes* can appear on his cat", 1390, c["human"], t, size=68)
    return im

def s_palin(t):
    c = T["palin"]
    im, d = new_canvas(BG_END); bg_dots(d, t, YEL)
    caption(d, "*Dartmouth* scientists call it", 300, 0.0, t, size=64, fnt=FONT_M)
    if t > c["word"]:
        q = back((t - c["word"]) / 0.4)
        big_text(d, "PALINOPSIA", 400, int(118 * max(0.2, q)), a=int(255 * clamp(q)))
    # brain with a memory bubble leaking into a new face
    brain(d, 300, 820, 380, t)
    thought_bubble(d, 330, 640, 120, tail=(320, 740))
    cat_face(d, 330, 655, 150, t)
    leak = ease((t - c["memory"]) / 1.2)
    human_face(d, 790, 880, 300, t, catness=leak, pupil=leak * 0.7, stripe=leak * 0.5)
    if t > c["memory"]:
        for k in range(10):
            ph = (t * 0.8 + k / 10) % 1
            x = lerp(420, 760, ph)
            y = lerp(640, 840, ph) - math.sin(ph * math.pi) * 120
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=YEL + (int(230 * math.sin(ph * math.pi)),))
        caption(d, "images from *memory* leak into what you see", 1300, c["memory"], t, size=62)
    return im

def s_poodle(t):
    c = T["poodle"]
    im, d = new_canvas(BG_NIGHT); bg_dots(d, t)
    caption(d, "Back in *1986*...", 300, 0.0, t, size=88)
    bx = lerp(-900, 90, ease(t / 0.9))
    wins = bus(d, bx, 640, 900, 470, t)
    pc = ease((t - c["poodle"]) / 0.3)
    for k, box in enumerate(wins):
        cx = (box[0] + box[2]) / 2
        cy = (box[1] + box[3]) / 2 + 10
        q = back((t - c["poodle"] - k * 0.18) / 0.35)
        if q > 0:
            poodle(d, cx, cy, (box[2] - box[0]) * 0.78 * max(0.2, q), t, a=int(255 * clamp(q)))
        else:
            human_face(d, cx, cy - 10, (box[2] - box[0]) * 0.5, t, a=255)
    if t > c["woman"]:
        caption(d, "a woman saw a *poodle's face* on every passenger", 1270, c["woman"], t, size=64)
    return im

def s_end(t):
    c = T["end"]
    im, d = new_canvas(BG_END); bg_dots(d, t, YEL)
    caption(d, "He sees his *cat's eyes* on human faces", 290, 0.05, t, size=68)
    human_face(d, 380, 800, 300, t, catness=1, pupil=0.8, stripe=0.5)
    cat_face(d, 720, 830, 300, t)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Duchaine et al., Cortex (2026), Dartmouth", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "luna": s_luna, "features": s_features, "reverse": s_reverse,
         "palin": s_palin, "poodle": s_poodle, "end": s_end}
ORDER = ["hook", "meet", "luna", "features", "reverse", "palin", "poodle", "end"]
DUR = T["_dur"]
TOTAL = sum(DUR[k] for k in ORDER)
XF = 0.25

def frame(gt):
    acc = 0
    for i, k in enumerate(ORDER):
        dur = DUR[k]
        if gt < acc + dur or i == len(ORDER) - 1:
            lt = gt - acc
            im = FUNCS[k](lt)
            if i + 1 < len(ORDER) and lt > dur - XF:
                nxt = FUNCS[ORDER[i + 1]](lt - dur)
                im = Image.blend(im, nxt, (lt - (dur - XF)) / XF)
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im.convert("RGB")
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        out = os.environ.get("STILLS", ".")
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(os.path.join(out, f"ce_{ts:05.2f}.png"))
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
