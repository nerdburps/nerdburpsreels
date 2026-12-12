"""12.12.26 Blackbirds reel: red-winged blackbirds barely strike rattlesnake models they've likely never met
(Lawson, Zbaracki, Campbell, Fraser & Kikuchi, Behavioral Ecology 2026, doi:10.1093/beheco/arag089).

Reusable drawings: blackbird() (side-view songbird that flaps, tilts and mirrors; recolour it for other birds,
crest=True for a jay), nest() (cup nest with eggs), cattail(), squirrel(), gopher_snake() and rattlesnake()
(stationary S-shaped snakes; the rattlesnake has a spade-shaped viper head and a rattle), platform(),
oregon_map() (simplified Oregon with the Cascades), strike_burst() and qmark().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)
import example_rollingsnake as rs

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_blackbirds_timing.json")))

BG_MARSH = grad((16, 40, 58), (34, 26, 72))
RED = (230, 45, 45)
RED_L = (255, 107, 107)
BLACK = (28, 28, 38)
GREEN = (110, 190, 110)
GREEN_D = (50, 120, 80)
BROWN = (120, 84, 52)
EGG = (190, 225, 230)
JAY = (70, 120, 205)
SQ = (150, 140, 135)
MUTED = (190, 195, 230)

# ---------------- drawings ----------------
def _ell(cx, cy, rx, ry, n=36):
    return [(cx + rx * math.cos(k / n * math.tau), cy + ry * math.sin(k / n * math.tau)) for k in range(n)]

def blackbird(d, cx, cy, s, t, flap=0.0, face=1, ang=0.0, a=255, col=BLACK, patch=True, crest=False):
    """Side-view songbird. face=1 looks right, -1 left. ang tilts (radians, + = nose down for face=1).
    flap 0..1 animates the wing."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(px, py):
        px *= face
        return (cx + px * ca - py * sa * face, cy + px * sa * face + py * ca)
    def poly(pts, fill):
        d.polygon([P(x, y) for x, y in pts], fill=fill)
    dark = tuple(max(0, c - 14) for c in col)
    # tail
    poly([(-0.7 * s, -0.05 * s), (-1.45 * s, -0.25 * s), (-1.5 * s, 0.12 * s), (-0.7 * s, 0.2 * s)], dark + (a,))
    # body
    poly(_ell(0, 0, 0.85 * s, 0.45 * s), col + (a,))
    # head
    poly(_ell(0.72 * s, -0.32 * s, 0.36 * s, 0.34 * s), col + (a,))
    if crest:
        poly([(0.55 * s, -0.6 * s), (0.35 * s, -0.95 * s), (0.85 * s, -0.62 * s)], col + (a,))
    # beak
    poly([(1.0 * s, -0.42 * s), (1.42 * s, -0.3 * s), (1.0 * s, -0.2 * s)], (60, 60, 70, a))
    # eye
    ex, ey = P(0.8 * s, -0.4 * s)
    er = 0.075 * s
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=WHITE + (a,))
    d.ellipse([ex - er * 0.45, ey - er * 0.45, ex + er * 0.45, ey + er * 0.45], fill=INK + (a,))
    # legs (only when not flapping hard)
    if flap < 0.5:
        for lx in (-0.05, 0.2):
            x0, y0 = P(lx * s, 0.4 * s); x1, y1 = P(lx * s, 0.7 * s)
            d.line([(x0, y0), (x1, y1)], fill=(80, 70, 60, a), width=max(3, int(s * 0.06)))
    # wing (hinged at shoulder, tip swings up/down)
    ph = math.sin(t * 22) * flap
    tipy = -0.05 * s - 0.95 * s * max(0, ph) + 0.35 * s * max(0, -ph)
    wing = [(0.45 * s, -0.22 * s), (0.1 * s, -0.36 * s), (-0.55 * s, tipy - 0.1 * s), (-0.95 * s, tipy + 0.05 * s),
            (-0.4 * s, 0.12 * s), (0.25 * s, 0.1 * s)]
    poly(wing, tuple(min(255, c + 18) for c in col) + (a,))
    if patch:
        # red shoulder patch with a yellow lower edge (the "red wing")
        poly([(0.42 * s, -0.2 * s), (0.08 * s, -0.33 * s), (-0.12 * s, -0.18 * s), (0.12 * s, -0.02 * s), (0.4 * s, -0.04 * s)], RED + (a,))
        poly([(0.4 * s, -0.04 * s), (0.12 * s, -0.02 * s), (-0.12 * s, -0.18 * s), (-0.16 * s, -0.08 * s), (0.12 * s, 0.06 * s), (0.4 * s, 0.03 * s)], YEL + (a,))

def cattail(d, x, base, h, t, k=0, a=255):
    sway = 8 * math.sin(t * 1.3 + k)
    d.line([(x, base), (x + sway, base - h)], fill=GREEN_D + (a,), width=10)
    d.rounded_rectangle([x + sway - 16, base - h + 20, x + sway + 16, base - h + 130], radius=16, fill=BROWN + (a,))
    d.polygon([(x - 6, base), (x + 6, base), (x + 40 + sway * 2, base - h * 0.6)], fill=GREEN + (int(a * 0.8),))

def nest(d, cx, cy, s, a=255, eggs=3, chicks=0, t=0.0):
    d.chord([cx - s, cy - s * 0.7, cx + s, cy + s * 0.7], 0, 180, fill=BROWN + (a,))
    d.ellipse([cx - s, cy - s * 0.22, cx + s, cy + s * 0.22], fill=(80, 54, 34, a))
    for k in range(9):
        th = math.pi * (0.1 + 0.8 * k / 8)
        d.arc([cx - s * 0.95, cy - s * 0.55, cx + s * 0.95, cy + s * 0.62], math.degrees(th) - 20, math.degrees(th) + 18, fill=(170, 130, 80, a), width=4)
    for i in range(eggs):
        ex = cx + (i - (eggs - 1) / 2) * s * 0.42
        ey = cy - s * 0.12
        d.ellipse([ex - s * 0.17, ey - s * 0.24, ex + s * 0.17, ey + s * 0.12], fill=EGG + (a,), outline=(120, 150, 160, a), width=2)
        d.line([(ex - s * 0.06, ey - s * 0.1), (ex + s * 0.04, ey - s * 0.04)], fill=(70, 60, 80, a), width=3)
    for i in range(chicks):
        bx = cx + (i - (chicks - 1) / 2) * s * 0.45
        by = cy - s * 0.25 - 6 * abs(math.sin(t * 6 + i))
        d.ellipse([bx - s * 0.17, by - s * 0.17, bx + s * 0.17, by + s * 0.17], fill=(120, 110, 100, a))
        d.polygon([(bx - s * 0.1, by - s * 0.15), (bx + s * 0.1, by - s * 0.15), (bx, by - s * 0.42)], fill=YEL + (a,))

def squirrel(d, cx, cy, s, a=255):
    d.ellipse([cx - 1.25 * s, cy - 1.2 * s, cx - 0.25 * s, cy + 0.3 * s], fill=(175, 165, 160, a))  # tail
    d.ellipse([cx - 0.6 * s, cy - 0.5 * s, cx + 0.4 * s, cy + 0.4 * s], fill=SQ + (a,))
    d.ellipse([cx + 0.05 * s, cy - 0.85 * s, cx + 0.65 * s, cy - 0.25 * s], fill=SQ + (a,))
    d.polygon([(cx + 0.15 * s, cy - 0.75 * s), (cx + 0.22 * s, cy - 1.05 * s), (cx + 0.35 * s, cy - 0.8 * s)], fill=SQ + (a,))
    d.ellipse([cx + 0.38 * s, cy - 0.68 * s, cx + 0.48 * s, cy - 0.58 * s], fill=INK + (a,))

def _snake_pts(hx, hy, L, s, amp_k=0.9, per=4.2):
    pts = []
    for i in range(int(L / 5) + 1):
        u = i * 5
        amp = s * amp_k * min(1.0, u / (s * 3))
        pts.append((hx - s * 0.7 - u, hy + amp * math.sin(u / (s * per) * math.pi)))
    return pts

def _with_colors(back_col, band_col, fn):
    old = rs.SNK, rs.SNK_D
    rs.SNK, rs.SNK_D = back_col, band_col
    try:
        fn()
    finally:
        rs.SNK, rs.SNK_D = old

def gopher_snake(d, hx, hy, L, s, t, a=255):
    """Harmless gopher snake model: tan with brown blotches, rounded head."""
    pts = _snake_pts(hx, hy, L, s)
    def draw():
        rs.snake_body(d, pts, s * 0.95, s * 0.25, band=s * 1.1, a=a)
        rs.snake_head(d, hx, hy, s * 0.62, ang=0.0, a=a, t=t)
    _with_colors((214, 178, 110), (130, 86, 48), draw)

def rattlesnake(d, hx, hy, L, s, t, a=255, shake=0.0):
    """Rattlesnake model: grey-brown bands, spade-shaped viper head, rattle on the tail."""
    pts = _snake_pts(hx, hy, L, s)
    def draw():
        rs.snake_body(d, pts, s * 1.0, s * 0.4, band=s * 0.9, a=a)
    _with_colors((168, 150, 118), (92, 74, 56), draw)
    # rattle segments past the tail tip
    tx, ty = pts[-1]
    px, py = pts[-6]
    ang = math.atan2(ty - py, tx - px)
    sh = shake * 6 * math.sin(t * 70)
    for k in range(5):
        r = s * (0.26 - k * 0.025)
        cx = tx + math.cos(ang) * (k + 0.6) * s * 0.36
        cy = ty + math.sin(ang) * (k + 0.6) * s * 0.36 + sh
        d.ellipse([cx - r - 3, cy - r * 0.8 - 3, cx + r + 3, cy + r * 0.8 + 3], fill=(70, 55, 40, a))
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=(225, 205, 160, a))
    # spade head
    hs = s * 0.85
    head = [(hx - hs * 0.55, hy - hs * 0.35), (hx + hs * 0.25, hy - hs * 0.62), (hx + hs * 0.95, hy - hs * 0.2),
            (hx + hs * 1.05, hy + hs * 0.05), (hx + hs * 0.25, hy + hs * 0.55), (hx - hs * 0.55, hy + hs * 0.32)]
    d.polygon([(x, y) for x, y in head], fill=(60, 46, 34, a))
    inner = [(x * 0.92 + hx * 0.08, y * 0.9 + hy * 0.1) for x, y in head]
    d.polygon(inner, fill=(150, 132, 102, a))
    d.line([(hx - hs * 0.2, hy - hs * 0.28), (hx + hs * 0.8, hy - hs * 0.1)], fill=(92, 74, 56, a), width=max(3, int(s * 0.08)))
    ex, ey, er = hx + hs * 0.4, hy - hs * 0.22, hs * 0.13
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 214, 90, a))
    d.ellipse([ex - er * 0.25, ey - er * 0.85, ex + er * 0.25, ey + er * 0.85], fill=INK + (a,))
    return (tx + math.cos(ang) * 0.95 * s, ty + math.sin(ang) * 0.95 * s)  # centre of the rattle

def platform(d, cx, top, w, a=255):
    d.rectangle([cx - 10, top, cx + 10, top + 200], fill=(100, 72, 48, a))
    d.rounded_rectangle([cx - w / 2, top - 12, cx + w / 2, top + 14], radius=6, fill=(160, 118, 76, a))

def strike_burst(d, x, y, p, r0=40, col=YEL):
    if p <= 0 or p >= 1:
        return
    al = int(255 * (1 - p))
    for k in range(10):
        th = k / 10 * math.tau
        a0, a1 = r0 + 40 * p, r0 + 40 * p + 50
        d.line([(x + a0 * math.cos(th), y + a0 * math.sin(th)), (x + a1 * math.cos(th), y + a1 * math.sin(th))], fill=col + (al,), width=9)

def qmark(d, x, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    d.text((x + 4, y + 5), "?", font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), "?", font=f, fill=col + (a,))

def big_text(d, s, y, size, a=255, col=YEL):
    rs.big_text(d, s, y, size, a=a, col=col)

def label(d, s, cx, y, size=40, a=255, col=WHITE, fnt=FONT_B):
    f = font(fnt, size)
    d.text((cx - f.getlength(s) / 2 + 3, y + 4), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((cx - f.getlength(s) / 2, y), s, font=f, fill=col + (a,))

def counter_box(d, txt, sub, cx, cy, p, col=YEL, w=420):
    if p <= 0:
        return
    a = int(255 * clamp(p))
    sc = max(0.3, min(1.0, p))
    hw, hh = w / 2 * sc, 150 * sc
    d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], radius=int(40 * sc), fill=(255, 255, 255, int(28 * clamp(p))), outline=col + (a,), width=5)
    f = font(FONT_B, max(10, int(150 * sc)))
    d.text((cx - f.getlength(txt) / 2, cy - hh + 2), txt, font=f, fill=col + (a,))
    f2 = font(FONT_M, max(8, int(42 * sc)))
    d.text((cx - f2.getlength(sub) / 2, cy + hh - 66 * sc), sub, font=f2, fill=WHITE + (a,))

def marsh(d, t, base=1560, a=200):
    d.rectangle([0, base, W, H], fill=(22, 48, 50, 255))
    for k, x in enumerate([60, 150, 930, 1010, 860]):
        cattail(d, x, base + 20, 380 + 60 * (k % 2), t, k, a)

def oregon_map(d, x0, y0, w, h, a=255, west_col=(70, 140, 95), east_col=(150, 125, 85), cascade_frac=0.36):
    # simplified Oregon outline (unit coords 0..1)
    shape = [(0.0, 0.06), (0.04, 0.0), (0.42, 0.02), (0.58, 0.08), (0.82, 0.05), (1.0, 0.04), (0.95, 0.3), (1.0, 0.42),
             (1.0, 1.0), (0.08, 1.0), (0.04, 0.75), (0.0, 0.45)]
    pts = [(x0 + u * w, y0 + v * h) for u, v in shape]
    d.polygon(pts, fill=east_col + (a,))
    cx = x0 + w * cascade_frac
    west = [p for p in pts if p[0] <= cx] + [(cx, y0 + h), (cx, y0 + 0.02 * h)]
    west_poly = [(x0 + 0.0, y0 + 0.06 * h), (x0 + 0.04 * w, y0), (cx, y0 + 0.012 * h), (cx, y0 + h), (x0 + 0.08 * w, y0 + h),
                 (x0 + 0.04 * w, y0 + 0.75 * h), (x0, y0 + 0.45 * h)]
    d.polygon(west_poly, fill=west_col + (a,))
    d.line(pts + [pts[0]], fill=WHITE + (int(a * 0.85),), width=6)
    # Cascade peaks
    for k in range(7):
        my = y0 + h * (0.08 + k * 0.13)
        d.polygon([(cx - 34, my + 40), (cx, my - 30), (cx + 34, my + 40)], fill=(225, 230, 240, a))
        d.polygon([(cx - 12, my - 6), (cx, my - 30), (cx + 12, my - 6)], fill=WHITE + (a,))
    return cx

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_MARSH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    marsh(d, t)
    rattlesnake(d, 800, 1380, 470, 64, t)
    # bird hovers above, dips toward the snake, then pulls up short
    ph = (t * 0.9) % 1
    dip = math.sin(ph * math.pi)
    bx, by = 560 + 60 * math.sin(t * 1.3), 930 + 220 * dip
    blackbird(d, bx, by, 120, t, flap=1.0, face=1, ang=0.35 * dip)
    if t > c["why"] - 0.2:
        qmark(d, 800, 830, 150, a=int(255 * ease((t - c["why"]) / 0.3)))
    y = caption(d, "These birds have probably *never seen* a rattlesnake...", 290, 0.05, t, size=78)
    caption(d, "...so why won't they *hit one?*", y + 16, c["why"], t, size=86)
    return im

def s_meet(t):
    c = T["meet"]
    im = BG_MARSH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    marsh(d, t)
    # perch cattail
    cattail(d, 330, 1560, 820, 0, 0)
    nest(d, 680, 1300, 150, eggs=3)
    d.line([(560, 1320), (520, 1560)], fill=GREEN_D + (255,), width=10)
    d.line([(800, 1320), (840, 1560)], fill=GREEN_D + (255,), width=10)
    puff = 1.0 + 0.12 * ease((t - c["defend"]) / 0.3) if t > c["defend"] else 1.0
    flap = 1.0 if t > c["defend"] else 0.0
    blackbird(d, 360, 900, 150 * puff, t, flap=flap, face=1)
    if t > c["defend"]:
        for k in range(3):
            ph = (t * 1.6 + k / 3) % 1
            d.arc([360 - 200 - 60 * ph, 900 - 200 - 60 * ph, 360 + 200 + 60 * ph, 900 + 200 + 60 * ph], -60, 20, fill=YEL + (int(200 * (1 - ph)),), width=7)
    y = caption(d, "*Red-winged blackbirds*", 290, c["name"], t, size=84)
    caption(d, "fiercely *defend* their nests", y + 6, c["defend"], t, size=70)
    return im

def s_lab(t):
    c = T["lab"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists from", 290, 0.0, t, size=58, fnt=FONT_M)
    caption(d, "*Oregon State University*", 360, 0.1, t, size=66, maxw=1000)
    caption(d, "placed realistic *predator models* near nests", 460, c["models"], t, size=52, fnt=FONT_M, maxw=1000)
    cards = [("scrub jay", 0), ("squirrel", 1), ("gopher snake", 2), ("rattlesnake", 3)]
    for name, i in cards:
        p = back((t - c["models"] - 0.25 * i) / 0.45)
        if p <= 0:
            continue
        cx = 150 + (i % 2) * 0 + i * 260
        cx = 165 + i * 250
        cy = 820 + (1 - min(1, p)) * 120
        a = int(255 * clamp(p))
        d.rounded_rectangle([cx - 115, cy - 150, cx + 115, cy + 140], radius=28, fill=(255, 255, 255, int(26 * clamp(p))), outline=(255, 255, 255, int(90 * clamp(p))), width=3)
        if i == 0:
            blackbird(d, cx + 10, cy - 10, 62, t, col=JAY, patch=False, crest=True, a=a)
        elif i == 1:
            squirrel(d, cx + 20, cy, 80, a=a)
        elif i == 2:
            gopher_snake(d, cx + 85, cy - 15, 150, 26, t, a=a)
        else:
            rattlesnake(d, cx + 80, cy - 15, 130, 26, t, a=a)
        label(d, name, cx, cy + 82, size=34, a=a, col=YEL if i >= 2 else WHITE)
    # dozens of nests
    if t > c["dozens"] - 0.1:
        rnd = random.Random(3)
        for k in range(30):
            p = ease((t - c["dozens"] - k * 0.03) / 0.25)
            if p <= 0:
                continue
            col, row = k % 10, k // 10
            x = 108 + col * 96 + rnd.uniform(-8, 8)
            y = 1090 + row * 90
            nest(d, x, y, 34 * p, a=int(255 * p), eggs=2 if k % 2 else 3)
    caption(d, "...at *dozens* of nests in *western Oregon*", 1400, c["oregon"], t, size=58, maxw=1000)
    return im

def dive_cycle(t, period, start):
    """Returns phase 0..1 of a repeating dive, or None before start."""
    if t < start:
        return None
    return ((t - start) / period) % 1

def s_gopher(t):
    c = T["gopher"]
    im = BG_MARSH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    d.rectangle([0, 1330, W, H], fill=(36, 54, 48, 255))
    caption(d, "A *harmless* gopher snake?", 290, 0.05, t, size=80)
    sx, sy = 800, 1250
    gopher_snake(d, sx, sy, 500, 62, t)
    target = (600, 1225)
    # counter (drawn first so the diving bird passes over it)
    n = int(80 * ease((t - c["struck"]) / (c["eighty"] - c["struck"] + 0.3))) if t > c["struck"] else 0
    txt = f"{n}+" if n >= 80 else str(n)
    counter_box(d, txt, "strikes", 540, 650, back((t - c["struck"]) / 0.4))
    ph = dive_cycle(t, 0.55, c["struck"] - 0.3)
    if ph is None:
        blackbird(d, 560, 820, 115, t, flap=1.0, face=1)
    else:
        # swoop: from upper left down to the snake's back, then away up right
        if ph < 0.55:
            u = ease(ph / 0.55)
            bx, by = 260 + (target[0] - 260) * u, 760 + (target[1] - 110 - 760) * u
            ang = 0.6
        else:
            u = (ph - 0.55) / 0.45
            bx, by = target[0] + 420 * u, target[1] - 110 - 330 * ease(u)
            ang = -0.5
        blackbird(d, bx, by, 105, t, flap=1.0, face=1, ang=ang)
        strike_burst(d, target[0], target[1] - 20, (ph - 0.5) / 0.35)
    caption(d, "The blackbirds struck it", 1400, c["struck"], t, size=58, fnt=FONT_M)
    caption(d, "*more than 80 times!*", 1475, c["eighty"], t, size=66)
    return im

def s_rattle(t):
    c = T["rattle"]
    im = BG_MARSH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    d.rectangle([0, 1330, W, H], fill=(36, 54, 48, 255))
    caption(d, "But a *rattlesnake* model?", 290, 0.05, t, size=80)
    rattlesnake(d, 800, 1250, 460, 64, t)
    counter_box(d, "1", "strike", 540, 650, back((t - c["one"]) / 0.45), col=RED_L)
    if t > c["one"]:
        caption(d, "Just *ONE* strike", 840, c["one"], t, size=70)
    # swoops that pull up well above the snake
    ph = dive_cycle(t, 1.1, c["swoop"])
    if ph is None:
        blackbird(d, 300 + 30 * math.sin(t * 2), 1000, 105, t, flap=1.0, face=1)
    else:
        u = ph
        bx = 150 + 800 * u
        by = 1000 + 120 * math.sin(u * math.pi)  # lowest point stays ~1120, snake back at ~1210
        blackbird(d, bx, by, 105, t, flap=1.0, face=1, ang=0.4 * math.cos(u * math.pi))
        if t > c["never"]:
            gap_a = int(230 * ease((t - c["never"]) / 0.3))
            d.line([(560, 1135), (560, 1190)], fill=YEL + (gap_a,), width=6)
            d.polygon([(545, 1150), (560, 1128), (575, 1150)], fill=YEL + (gap_a,))
            d.polygon([(545, 1175), (560, 1197), (575, 1175)], fill=YEL + (gap_a,))
    caption(d, "They swooped... but almost *never* made contact", 1400, c["never"], t, size=56, maxw=1000)
    return im

def s_history(t):
    c = T["history"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    y = caption(d, "Rattlesnakes were mostly *wiped out*", 290, 0.1, t, size=68)
    caption(d, "west of the *Cascades*", y + 4, c["cascades"], t, size=68)
    x0, y0, w, h = 110, 600, 860, 600
    cx = oregon_map(d, x0, y0, w, h)
    label(d, "WEST", x0 + (cx - x0) / 2, y0 + h - 70, size=40)
    label(d, "EAST", cx + (x0 + w - cx) / 2, y0 + h - 70, size=40)
    label(d, "OREGON", cx + (x0 + w - cx) / 2, y0 + 70, size=44, col=WHITE)
    # little rattlesnake icons in the west fade and get crossed out
    fade = ease((t - c["cascades"]) / 0.9)
    for k, (sx, sy) in enumerate([(220, 760), (300, 930), (190, 1060), (330, 1110)]):
        a = int(255 * (1 - 0.75 * fade))
        rattlesnake(d, sx + 40, sy, 70, 13, t, a=a)
        if fade > 0:
            xa = int(255 * fade)
            d.line([(sx - 40, sy - 35), (sx + 70, sy + 35)], fill=RED_L + (xa,), width=9)
            d.line([(sx - 40, sy + 35), (sx + 70, sy - 35)], fill=RED_L + (xa,), width=9)
    rs.yel_pill(d, "in the 1800s", 1300, 62, back((t - c["1800s"]) / 0.45))
    if t > c["never"]:
        pb = back((t - c["never"]) / 0.45)
        blackbird(d, 260, 930 - 20 * math.sin(t * 3), 60 * max(0.2, pb), t, flap=1.0)
        qmark(d, 300, 800, 90, a=int(255 * clamp(pb)))
    caption(d, "So these birds likely *never met one*", 1410, c["never"], t, size=60, maxw=1000)
    return im

def s_mystery(t):
    c = T["mystery"]
    im = BG_MARSH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    hx, hy = 820, 950
    tail = rattlesnake(d, hx, hy, 440, 74, t, shake=1.0 if t > c["rattle"] else 0.0)
    pr = ease((t - c["rattle"]) / 0.3)
    if pr > 0:
        rx, ry = tail[0], tail[1]
        d.ellipse([rx - 110, ry - 90, rx + 110, ry + 90], outline=YEL + (int(255 * pr),), width=8)
        label(d, "the rattle?", max(160, rx), ry + 110, size=50, a=int(255 * pr), col=YEL)
    ps = ease((t - c["shape"]) / 0.3)
    if ps > 0:
        d.ellipse([hx - 110, hy - 110, hx + 140, hy + 110], outline=YEL + (int(255 * ps),), width=8)
        label(d, "the shape?", hx + 20, hy - 220, size=50, a=int(255 * ps), col=YEL)
    caption(d, "Was it the *rattle?*", 290, c["rattle"] - 0.1, t, size=80)
    caption(d, "The *body shape?*", 400, c["shape"] - 0.1, t, size=80)
    pn = back((t - c["nobody"]) / 0.45)
    if pn > 0:
        big_text(d, "Nobody knows yet!", 1320, int(96 * max(0.2, pn)), a=int(255 * clamp(pn)))
        for k, (qx, qy) in enumerate([(120, 1150), (900, 1180), (500, 1160)]):
            qmark(d, qx, qy - 10 * math.sin(t * 4 + k), 100, a=int(220 * clamp(pn)))
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Snake smarts... *or instinct?*", 300, 0.05, t, size=72)
    bx = 540 + 240 * math.sin(t * 0.9)
    blackbird(d, bx, 820 + 30 * math.sin(t * 3), 130, t, flap=1.0, face=1 if math.cos(t * 0.9) > 0 else -1)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Lawson et al., Behavioral Ecology (2026)", 1440, c["follow"] + 0.4, t, size=36, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "lab": s_lab, "gopher": s_gopher, "rattle": s_rattle,
         "history": s_history, "mystery": s_mystery, "end": s_end}
ORDER = ["hook", "meet", "lab", "gopher", "rattle", "history", "mystery", "end"]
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
            return im
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"bbstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
