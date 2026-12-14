"""12.14.26 Tortoise reel: Jonathan, the ~194-year-old Aldabra giant tortoise on St Helena, and the
genome/epigenome study (Science Advances, Oct 2026; Kallel, Univ. of Cambridge and others).

Reusable drawings: tortoise() (side-view giant tortoise with domed, scuted shell; walking legs,
neck reach, blink, mirror), dna_helix() (animated double helix), magnifier(), island() (sea, island
with hills and a palm), switch_grid() (rows of on/off toggle switches; per-row "messiness"),
battery(), qbubble(), birthday_cake(), chip().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, BG_SEA, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_tortoise_timing.json")))

BG_SKY = grad((22, 26, 66), (52, 30, 90))
SHELL = (120, 96, 62)
SHELL_D = (84, 64, 40)
SHELL_L = (160, 132, 88)
SKIN = (150, 146, 128)
SKIN_D = (104, 100, 86)
GREEN = (110, 210, 120)
RED = (235, 80, 80)
BLUE = (110, 170, 255)
GREY = (150, 150, 175)

# ---------------- helpers ----------------
def tortoise(d, cx, cy, s, t, walk=0.0, neck=0.0, a=255, flip=False, blink=True):
    """Giant tortoise in side view, shell centre (cx, cy), shell width ~ s. walk: leg cycle speed (0 = still).
    neck 0..1 stretches the neck out. flip faces left."""
    sg = -1 if flip else 1
    def X(u): return cx + sg * u * s
    def Y(v): return cy + v * s
    ph = t * 6 * walk
    # legs (behind shell bottom)
    for k, (u, off) in enumerate([(-0.32, 0), (0.30, math.pi), (-0.18, math.pi), (0.40, 0)]):
        sw = math.sin(ph + off) * 0.05 * (1 if walk else 0)
        lift = max(0, math.sin(ph + off)) * 0.03 * (1 if walk else 0)
        col = SKIN_D if k >= 2 else SKIN
        x0 = X(u + sw)
        d.rounded_rectangle([x0 - s * 0.095, Y(0.08), x0 + s * 0.095, Y(0.30 - lift)], radius=int(s * 0.06), fill=col + (a,))
        d.ellipse([x0 - s * 0.12, Y(0.24 - lift), x0 + s * 0.12, Y(0.34 - lift)], fill=col + (a,))
        for nk in (-1, 0, 1):
            d.ellipse([x0 + nk * s * 0.06 - s * 0.018, Y(0.30 - lift), x0 + nk * s * 0.06 + s * 0.018, Y(0.335 - lift)], fill=(225, 220, 200, a))
    # tail
    d.polygon([(X(-0.5), Y(0.12)), (X(-0.62), Y(0.22)), (X(-0.48), Y(0.2))], fill=SKIN + (a,))
    # neck + head
    nx = 0.48 + 0.16 * neck
    ny = 0.02 - 0.08 * neck + 0.01 * math.sin(t * 2)
    d.line([(X(0.36), Y(0.1)), (X(nx - 0.04), Y(ny + 0.02))], fill=SKIN + (a,), width=int(s * 0.16))
    hx, hy = X(nx + 0.06), Y(ny - 0.02)
    hr = s * 0.11
    d.ellipse([hx - hr * 1.15, hy - hr * 0.85, hx + hr * 1.15, hy + hr * 0.85], fill=SKIN + (a,))
    # neck wrinkles
    for k in range(3):
        u = 0.4 + k * 0.05 + 0.04 * neck
        d.arc([X(u) - s * 0.04, Y(0.02) - s * 0.06, X(u) + s * 0.04, Y(0.12)], 60, 120, fill=SKIN_D + (a,), width=max(2, int(s * 0.01)))
    # eye
    ex, ey = hx + sg * hr * 0.35, hy - hr * 0.2
    er = hr * 0.22
    bl = blink and (t % 3.2) < 0.15
    if bl:
        d.line([(ex - er, ey), (ex + er, ey)], fill=INK + (a,), width=max(2, int(s * 0.012)))
    else:
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(250, 250, 250, a))
        d.ellipse([ex - er * 0.55 + sg * er * 0.25, ey - er * 0.55, ex + er * 0.55 + sg * er * 0.25, ey + er * 0.55], fill=INK + (a,))
    # smile
    d.arc([hx + sg * hr * 0.2 - hr * 0.6, hy - hr * 0.1, hx + sg * hr * 0.2 + hr * 0.6, hy + hr * 0.55], 20 if not flip else 100, 80 if not flip else 160,
          fill=INK + (a,), width=max(2, int(s * 0.012)))
    # shell dome
    d.pieslice([X(-0.5) if not flip else X(0.5), Y(-0.46), X(0.5) if not flip else X(-0.5), Y(0.36)], 180, 360, fill=SHELL + (a,))
    d.rounded_rectangle([cx - s * 0.52, Y(-0.06), cx + s * 0.52, Y(0.16)], radius=int(s * 0.08), fill=SHELL_D + (a,))
    # scutes: hexagon-ish plates
    for (u, v, r) in [(0, -0.22, 0.13), (-0.27, -0.14, 0.11), (0.27, -0.14, 0.11), (-0.13, -0.02, 0.0), (0.13, -0.02, 0.0)]:
        if r == 0:
            continue
        pts = [(X(u) + math.cos(math.radians(60 * i + 30)) * r * s, Y(v) + math.sin(math.radians(60 * i + 30)) * r * s * 0.85) for i in range(6)]
        d.polygon(pts, fill=SHELL_L + (a,), outline=SHELL_D + (a,))
    for k in range(7):
        u = -0.45 + k * 0.15
        d.line([(X(u), Y(-0.06)), (X(u), Y(0.15))], fill=SHELL + (a,), width=max(2, int(s * 0.012)))
    # shine
    d.arc([X(-0.36) if not flip else X(0.36), Y(-0.38), X(0.0) if not flip else X(0.0), Y(0.0)], 200, 250, fill=(220, 200, 160, int(a * 0.7)), width=max(3, int(s * 0.02)))

def dna_helix(d, cx, y0, y1, amp, t, a=255, col1=YEL, col2=BLUE, n=14, hl=None):
    """Vertical double helix from y0 to y1. hl: set of rung indices to highlight."""
    pts1, pts2 = [], []
    steps = 80
    for i in range(steps + 1):
        u = i / steps
        y = y0 + (y1 - y0) * u
        ph = u * 4 * math.pi + t * 2
        pts1.append((cx + amp * math.sin(ph), y, math.cos(ph)))
        pts2.append((cx + amp * math.sin(ph + math.pi), y, math.cos(ph + math.pi)))
    for i in range(n):
        u = (i + 0.5) / n
        y = y0 + (y1 - y0) * u
        ph = u * 4 * math.pi + t * 2
        xa, xb = cx + amp * math.sin(ph), cx + amp * math.sin(ph + math.pi)
        c = (255, 120, 140) if hl and i in hl else (200, 205, 235)
        d.line([(xa, y), (xb, y)], fill=c + (a,), width=10 if hl and i in hl else 6)
    for pts, col in ((pts1, col1), (pts2, col2)):
        for i in range(len(pts) - 1):
            z = (pts[i][2] + 1) / 2
            w = int(8 + 8 * z)
            d.line([pts[i][:2], pts[i + 1][:2]], fill=col + (int(a * (0.55 + 0.45 * z)),), width=w)

def magnifier(d, cx, cy, r, a=255):
    d.line([(cx + r * 0.7, cy + r * 0.7), (cx + r * 1.6, cy + r * 1.6)], fill=(170, 115, 60, a), width=int(r * 0.3))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(220, 225, 240, a), width=int(r * 0.16))
    d.ellipse([cx - r * 0.9, cy - r * 0.9, cx + r * 0.9, cy + r * 0.9], fill=(180, 220, 255, int(a * 0.18)))

def island(d, cx, cy, s, t, a=255):
    # sea
    for k in range(5):
        y = cy + s * 0.18 + k * s * 0.09
        pts = [(x, y + math.sin(x / 60 + t * 2 + k) * 8) for x in range(0, W + 20, 20)]
        d.line(pts, fill=(120, 190, 255, int(a * (0.6 - k * 0.1))), width=5)
    d.pieslice([cx - s * 0.6, cy - s * 0.35, cx + s * 0.6, cy + s * 0.55], 180, 360, fill=(90, 150, 90, a))
    d.pieslice([cx - s * 0.2, cy - s * 0.48, cx + s * 0.45, cy + s * 0.4], 180, 360, fill=(70, 125, 75, a))
    d.rectangle([cx - s * 0.62, cy + s * 0.08, cx + s * 0.62, cy + s * 0.16], fill=(230, 210, 150, a))
    # palm
    px, py = cx - s * 0.32, cy - s * 0.02
    d.line([(px, py + s * 0.12), (px + s * 0.04, py - s * 0.28)], fill=(150, 105, 60, a), width=int(s * 0.03))
    for ang in (-150, -110, -70, -30, 10):
        r = math.radians(ang + 5 * math.sin(t * 2))
        d.line([(px + s * 0.04, py - s * 0.28), (px + s * 0.04 + math.cos(r) * s * 0.16, py - s * 0.28 + math.sin(r) * s * 0.16 + s * 0.04)],
               fill=GREEN + (a,), width=int(s * 0.03))

def toggle(d, x, y, on, a=255, w=86, h=44, tilt=0.0, glow=False):
    """One toggle switch at (x, y) centre."""
    col = GREEN if on else (120, 120, 140)
    if glow:
        d.rounded_rectangle([x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8], radius=int(h / 2 + 8), fill=YEL + (int(a * 0.35),))
    d.rounded_rectangle([x - w / 2, y - h / 2 + tilt, x + w / 2, y + h / 2 - tilt], radius=int(h / 2), fill=col + (a,))
    kx = x + (w / 2 - h / 2) * (1 if on else -1)
    d.ellipse([kx - h / 2 + 5, y - h / 2 + 5, kx + h / 2 - 5, y + h / 2 - 5], fill=(250, 250, 255, a))

def switch_grid(d, cx, cy, rows, cols, t, messy, a=255, tidy_row=None, tidy_p=0.0, seed=7):
    """Grid of toggles. messy 0..1 scatters and randomises them; row tidy_row snaps tidy (by tidy_p) and glows."""
    rnd = random.Random(seed)
    gx, gy = 128, 96
    for r in range(rows):
        for c in range(cols):
            bx = cx + (c - (cols - 1) / 2) * gx
            by = cy + (r - (rows - 1) / 2) * gy
            jx, jy, rot = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()
            pattern_on = (c % 2 == 0)
            rand_on = rnd.random() < 0.5
            m = messy
            glow = False
            if tidy_row is not None and r == tidy_row:
                m = messy * (1 - tidy_p)
                glow = tidy_p > 0.5
            on = pattern_on if m < 0.5 else rand_on
            wob = math.sin(t * 3 + r + c) * 4 * m
            toggle(d, bx + jx * 28 * m + wob, by + jy * 22 * m, on, a=a, glow=glow)

def battery(d, cx, cy, s, level, a=255):
    d.rounded_rectangle([cx - s * 0.5, cy - s * 0.25, cx + s * 0.45, cy + s * 0.25], radius=int(s * 0.07), outline=WHITE + (a,), width=max(4, int(s * 0.05)))
    d.rectangle([cx + s * 0.45, cy - s * 0.1, cx + s * 0.53, cy + s * 0.1], fill=WHITE + (a,))
    iw = (s * 0.85) * clamp(level)
    d.rounded_rectangle([cx - s * 0.43, cy - s * 0.18, cx - s * 0.43 + iw, cy + s * 0.18], radius=int(s * 0.04), fill=GREEN + (a,))
    # bolt
    b = s * 0.16
    d.polygon([(cx + b * 0.1, cy - b), (cx - b * 0.6, cy + b * 0.15), (cx - b * 0.05, cy + b * 0.15), (cx - b * 0.2, cy + b),
               (cx + b * 0.6, cy - b * 0.15), (cx + b * 0.05, cy - b * 0.15)], fill=YEL + (a,))

def qbubble(d, cx, cy, r, t, a=255):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL + (a,))
    d.polygon([(cx - r * 0.5, cy + r * 0.75), (cx - r * 0.9, cy + r * 1.35), (cx - r * 0.05, cy + r * 0.95)], fill=YEL + (a,))
    f = font(FONT_B, int(r * 1.3))
    d.text((cx - f.getlength("?") / 2, cy - r * 0.95), "?", font=f, fill=INK + (a,))

def chip(d, cx, cy, label, a=255, size=46, col=(255, 255, 255)):
    f = font(FONT_B, size)
    w = f.getlength(label) + size * 1.2
    d.rounded_rectangle([cx - w / 2, cy - size * 0.85, cx + w / 2, cy + size * 0.85], radius=int(size * 0.85),
                        fill=(255, 255, 255, int(a * 0.12)), outline=col + (a,), width=4)
    d.text((cx - f.getlength(label) / 2, cy - size * 0.68), label, font=f, fill=col + (a,))

def counter(d, cx, y, val, prog, size, suffix="", a=255, col=YEL):
    v = int(round(val * ease(prog)))
    s = f"{v:,}{suffix}"
    f = font(FONT_B, size)
    d.text((cx - f.getlength(s) / 2 + 4, y + 5), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((cx - f.getlength(s) / 2, y), s, font=f, fill=col + (a,))

def year_card(d, cx, cy, s, label, a=255, col=YEL):
    d.rounded_rectangle([cx - s * 0.75, cy - s * 0.42, cx + s * 0.75, cy + s * 0.42], radius=int(s * 0.12), fill=WHITE + (a,))
    d.rounded_rectangle([cx - s * 0.75, cy - s * 0.42, cx + s * 0.75, cy - s * 0.18], radius=int(s * 0.12), fill=RED + (a,))
    d.rectangle([cx - s * 0.75, cy - s * 0.28, cx + s * 0.75, cy - s * 0.18], fill=RED + (a,))
    f = font(FONT_B, int(s * 0.42))
    d.text((cx - f.getlength(label) / 2, cy - s * 0.2), label, font=f, fill=INK + (a,))

def ground(d, top, a=255):
    d.rectangle([0, top, W, 1560], fill=(60, 110, 70, a))
    d.rectangle([0, top, W, top + 14], fill=(90, 160, 95, a))
    rnd = random.Random(5)
    for _ in range(30):
        x = rnd.uniform(0, W); y = rnd.uniform(top + 30, 1550)
        d.line([(x, y), (x + 8, y - 22)], fill=(90, 160, 95, a), width=4)

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "This tortoise hatched around *1832...*", 290, 0.0, t, size=84)
    # calendar flipping from 1832 to 2026
    pc = back((t - 0.4) / 0.4)
    if pc > 0:
        yr = 1832 if t < 1.9 else min(2026, 1832 + int((t - 1.9) / 1.0 * 194))
        year_card(d, 540, 700, 300 * max(0.2, pc), str(yr), a=int(255 * clamp(pc)))
    ground(d, 1290)
    tortoise(d, 260 + 90 * t, 1150, 430, t, walk=0.7, neck=0.3)
    if t > c["alive"]:
        caption(d, "...and he's *still alive!*", 1370, c["alive"], t, size=86)
    return im

def s_meet(t):
    c = T["meet"]
    im = BG_SEA.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Meet *Jonathan*", 290, 0.0, t, size=104)
    caption(d, "a giant tortoise", 420, 0.6, t, size=58, fnt=FONT_M)
    pt = back((t - 0.2) / 0.5)
    if t < c["island"]:
        if pt > 0:
            tortoise(d, 540, 900, 560 * max(0.2, pt), t, neck=0.6 * ease(t / 1.5), a=int(255 * clamp(pt)))
            # name tag
            pn = back((t - 0.5) / 0.4)
            if pn > 0:
                chip(d, 540, 1300, "JONATHAN", a=int(255 * clamp(pn)), size=56, col=YEL)
    else:
        pi = back((t - c["island"]) / 0.5)
        island(d, 540, 1030, 760 * max(0.2, pi), t, a=int(255 * clamp(pi)))
        tortoise(d, 650, 1062, 150 * max(0.2, pi), t, walk=0.4, a=int(255 * clamp(pi)))
        caption(d, "on the island of *St Helena*", 1330, c["island"], t, size=66)
        caption(d, "South Atlantic Ocean", 1430, c["island"] + 0.3, t, size=44, fnt=FONT_M, col=(190, 215, 240))
    return im

def s_oldest(t):
    c = T["oldest"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "About", 300, 0.0, t, size=64, fnt=FONT_M)
    if t > c["num"] - 0.2:
        pa = clamp((t - c["num"] + 0.2) / 0.3)
        counter(d, 540, 370, 194, (t - c["num"] + 0.2) / 1.0, 230, a=int(255 * pa))
        caption(d, "years old", 640, c["num"] + 0.3, t, size=70)
    tortoise(d, 540, 1000, 440, t, neck=0.4)
    # crown
    if t > c["land"]:
        pc = back((t - c["land"]) / 0.45)
        cx, cy, s = 540 + 0.64 * 440 * 0 + 0, 0, 0
        hx, hy = 540 + (0.48 + 0.16 * 0.4 + 0.06) * 440, 1000 + (0.02 - 0.08 * 0.4 - 0.02) * 440
        s = 110 * max(0.2, pc)
        cy = hy - 70 - 40 * (1 - clamp(pc))
        d.polygon([(hx - s / 2, cy), (hx - s / 2, cy - s * 0.55), (hx - s / 4, cy - s * 0.25), (hx, cy - s * 0.65),
                   (hx + s / 4, cy - s * 0.25), (hx + s / 2, cy - s * 0.55), (hx + s / 2, cy)], fill=YEL + (int(255 * clamp(pc)),))
        d.rounded_rectangle([40, 1290, W - 40, 1500], radius=40, fill=(20, 18, 30, 200))
        caption(d, "The *oldest known living* land animal", 1320, c["land"], t, size=64, maxw=940)
    return im

def s_dna(t):
    c = T["dna"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < c["variants"]:
        caption(d, "Scientists read his *DNA*", 290, 0.0, t, size=84)
        pd = ease(t / 0.6)
        dna_helix(d, 540, 480, 1420, 150, t, a=int(255 * pd))
        mx = 540 + 160 * math.sin(t * 1.6)
        magnifier(d, mx, 760 + 220 * math.sin(t * 1.1), 130, a=int(255 * pd))
        tortoise(d, 180, 1420, 200, t, neck=0.3, flip=False)
    else:
        lt = t - c["variants"]
        dna_helix(d, 170, 330, 1540, 90, t, hl={1, 4, 6, 9, 11})
        counter(d, 640, 300, 287, lt / 1.6, 200)
        caption(d, "unique gene variants", 540, c["variants"] + 0.3, t, size=56, maxw=700, fnt=FONT_M) if False else None
        f = font(FONT_B, 54)
        for i, s in enumerate(["unique gene", "variants linked", "to *aging*"]):
            pass
        # left-aligned block right of the helix
        pl = ease((lt - 0.3) / 0.4)
        for i, (s, col) in enumerate([("unique gene", WHITE), ("variants", WHITE), ("linked to aging", YEL)]):
            d.text((640 - f.getlength(s) / 2, 545 + i * 70), s, font=f, fill=col + (int(255 * pl),))
        for k, (lab, key) in enumerate([("DNA repair", "repair"), ("fighting cancer", "cancer")]):
            if t > c[key]:
                pk = back((t - c[key]) / 0.4)
                chip(d, 640, 900 + k * 170, lab, a=int(255 * clamp(pk)), size=int(50 * max(0.3, min(1.0, pk))), col=YEL if k == 0 else (255, 150, 170))
        # little sparkles on highlighted rungs
        if lt > 0.2:
            f2 = font(FONT_M, 36)
            s2 = "...and more"
            if t > c["cancer"] + 0.4:
                d.text((640 - f2.getlength(s2) / 2, 1230), s2, font=f2, fill=(190, 195, 225, 255))
    return im

def s_weird(t):
    c = T["weird"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    if t < c["old"]:
        caption(d, "Here's the *weird* part...", 290, 0.0, t, size=86)
    elif t < c["energy"]:
        caption(d, "Most of his gene switches look *old*", 290, c["old"], t, size=74)
    else:
        caption(d, "But the ones that run *energy* in his cells?", 290, c["energy"], t, size=68)
    # grid of switches
    messy = clamp((t - c["old"] + 0.3) / 0.8) if t > c["old"] - 0.3 else 0.0
    tidy_p = ease((t - c["energy"] - 0.4) / 0.8) if t > c["energy"] else 0.0
    switch_grid(d, 600, 930, 5, 6, t, messy, tidy_row=2, tidy_p=tidy_p)
    if t > c["energy"]:
        pb = back((t - c["energy"] - 0.2) / 0.4)
        battery(d, 100, 930, 110 * max(0.3, pb), 0.5 + 0.5 * clamp(tidy_p), a=int(255 * clamp(pb)))
    if c["old"] < t < c["energy"]:
        chip(d, 540, 1370, "MESSY = AGED", a=int(255 * ease((t - c["old"] - 0.3) / 0.4)), size=50, col=(255, 150, 170))
    if t > c["tidy"]:
        d.rounded_rectangle([40, 1290, W - 40, 1520], radius=40, fill=(20, 18, 30, 210))
        caption(d, "As *tidy* as a *young* tortoise's!", 1320, c["tidy"], t, size=68, maxw=940)
    return im

def s_secret(t):
    c = T["secret"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Is that his *secret?*", 290, 0.0, t, size=96)
    ground(d, 1240)
    tortoise(d, 470, 1060, 480, t, neck=0.5 + 0.1 * math.sin(t * 2))
    pq = back((t - 0.3) / 0.4)
    if pq > 0:
        qbubble(d, 860, 640 + 10 * math.sin(t * 3), 95 * max(0.2, pq), t, a=int(255 * clamp(pq)))
    if t > c["prove"]:
        d.rounded_rectangle([40, 1300, W - 40, 1500], radius=40, fill=(20, 18, 30, 210))
        caption(d, "Scientists can't prove it *yet*", 1340, c["prove"], t, size=68, maxw=940)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Jonathan: about *194 years* and counting", 290, 0.05, t, size=66)
    tortoise(d, 540, 820, 420, t, walk=0.3, neck=0.4)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Vaisvil et al., Science Advances (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "oldest": s_oldest, "dna": s_dna, "weird": s_weird, "secret": s_secret, "end": s_end}
ORDER = ["hook", "meet", "oldest", "dna", "weird", "secret", "end"]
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
            im = im.convert("RGB")
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"tstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
