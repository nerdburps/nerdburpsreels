"""12.02.26 SuperIce reel: WWII pykrete ice carrier -> BioPykrete 'super ice' (Hebrew University, 2026)."""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots, bubbles)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_superice_timing.json")))

BG_SEA = grad((12, 30, 72), (28, 22, 66))
ICE = (170, 225, 255)
ICE_L = (225, 245, 255)
ICE_D = (100, 170, 220)
WOOD = (196, 140, 80)
WOOD_D = (140, 92, 48)
GREEN = (140, 225, 120)
PINK = (255, 120, 190)
GRAY = (150, 150, 160)
RED = (255, 107, 107)

# ---------------- reusable drawing helpers ----------------
def ice_cube(d, cx, cy, s, a=255, fibers=0, seed=0, t=0.0):
    """Rounded ice cube with a highlight; fibers>0 draws wood/plant strands frozen inside."""
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=int(s * 0.28), fill=ICE + (a,), outline=ICE_D + (a,), width=max(3, int(s * 0.06)))
    d.rounded_rectangle([cx - s * 0.72, cy - s * 0.72, cx + s * 0.2, cy - s * 0.48], radius=int(s * 0.12), fill=ICE_L + (int(a * 0.85),))
    d.rounded_rectangle([cx - s * 0.72, cy - s * 0.38, cx - s * 0.5, cy + s * 0.1], radius=int(s * 0.1), fill=ICE_L + (int(a * 0.6),))
    rnd = random.Random(seed)
    for _ in range(fibers):
        x, y = rnd.uniform(-0.65, 0.65) * s + cx, rnd.uniform(-0.6, 0.7) * s + cy
        ang, L = rnd.uniform(0, math.pi), rnd.uniform(0.25, 0.5) * s
        dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=WOOD_D + (a,), width=max(3, int(s * 0.07)))

def wood_pile(d, cx, cy, s, a=255, seed=2):
    rnd = random.Random(seed)
    for _ in range(26):
        x, y = cx + rnd.uniform(-1, 1) * s, cy + rnd.uniform(-0.45, 0.45) * s * (1 - 0.3 * rnd.random())
        ang, L = rnd.uniform(0, math.pi), rnd.uniform(0.25, 0.5) * s
        dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(WOOD if rnd.random() > 0.4 else WOOD_D) + (a,), width=max(4, int(s * 0.09)))

def waves(d, y0, t, col=(40, 90, 160), a=255):
    for row in range(3):
        y = y0 + row * 60
        pts = [(x, y + 14 * math.sin(x / 70 + t * 2 + row)) for x in range(-20, W + 40, 20)]
        d.polygon(pts + [(W + 40, H), (-20, H)], fill=tuple(int(c * (1 - 0.18 * row)) for c in col) + (a,))

def ice_ship(d, cx, cy, s, t, a=255):
    """Aircraft carrier hull made of ice blocks, with little planes on deck."""
    bob = 8 * math.sin(t * 1.6)
    cy += bob
    hull = [(cx - 1.0 * s, cy - 0.18 * s), (cx + 1.0 * s, cy - 0.18 * s), (cx + 0.82 * s, cy + 0.2 * s), (cx - 0.86 * s, cy + 0.2 * s)]
    d.polygon(hull, fill=ICE + (a,), outline=ICE_D + (a,))
    d.line(hull + [hull[0]], fill=ICE_D + (a,), width=6)
    # block grid
    for k in range(1, 9):
        x = cx - 1.0 * s + k * 0.222 * s
        d.line([(x, cy - 0.18 * s), (x - 0.02 * s, cy + 0.2 * s)], fill=ICE_D + (int(a * 0.7),), width=3)
    d.line([(cx - 0.94 * s, cy + 0.01 * s), (cx + 0.92 * s, cy + 0.01 * s)], fill=ICE_D + (int(a * 0.7),), width=3)
    d.line([(cx - 0.9 * s, cy - 0.13 * s), (cx + 0.2 * s, cy - 0.13 * s)], fill=ICE_L + (int(a * 0.9),), width=6)
    # island tower
    d.rounded_rectangle([cx + 0.45 * s, cy - 0.42 * s, cx + 0.62 * s, cy - 0.18 * s], radius=8, fill=ICE_L + (a,), outline=ICE_D + (a,), width=4)
    # planes
    for px in (-0.7, -0.35, 0.0):
        x, y = cx + px * s, cy - 0.21 * s
        d.polygon([(x - 0.08 * s, y), (x + 0.08 * s, y), (x + 0.1 * s, y - 0.025 * s), (x - 0.06 * s, y - 0.03 * s)], fill=WHITE + (a,))
        d.polygon([(x - 0.02 * s, y - 0.02 * s), (x + 0.03 * s, y - 0.02 * s), (x - 0.01 * s, y - 0.09 * s)], fill=WHITE + (a,))
    # sparkle
    for k, (sx, sy) in enumerate([(-0.6, -0.05), (0.3, 0.08), (0.75, -0.3)]):
        tw = 0.5 + 0.5 * math.sin(t * 5 + k * 2)
        x, y, r = cx + sx * s, cy + sy * s, 8 + 10 * tw
        d.line([(x - r, y), (x + r, y)], fill=(255, 255, 255, int(a * tw)), width=4)
        d.line([(x, y - r), (x, y + r)], fill=(255, 255, 255, int(a * tw)), width=4)

def concrete_block(d, cx, cy, s, a=255):
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=int(s * 0.12), fill=GRAY + (a,), outline=(100, 100, 112, a), width=5)
    rnd = random.Random(5)
    for _ in range(26):
        x, y, r = cx + rnd.uniform(-0.85, 0.85) * s, cy + rnd.uniform(-0.85, 0.85) * s, rnd.uniform(3, 8)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(115, 115, 128, a))

def protein(d, x, y, s, a=255, ang=0.0):
    """Two-headed 'molecular glue' protein: pink body with an ice-binding end and a fiber-binding end."""
    ca, sa = math.cos(ang), math.sin(ang)
    p1 = (x - ca * s, y - sa * s); p2 = (x + ca * s, y + sa * s)
    d.line([p1, p2], fill=PINK + (a,), width=max(6, int(s * 0.35)))
    r = s * 0.42
    d.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=ICE + (a,), outline=PINK + (a,), width=max(3, int(s * 0.14)))
    d.ellipse([p2[0] - r, p2[1] - r, p2[0] + r, p2[1] + r], fill=GREEN + (a,), outline=PINK + (a,), width=max(3, int(s * 0.14)))

def big_text(d, s, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    x = (W - f.getlength(s)) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_SEA.copy(); d = ImageDraw.Draw(im, "RGBA")
    bg_dots(d, t)
    p = ease((t - 0.2) / 1.0)
    ice_ship(d, 540 - 300 * (1 - p), 1080, 430, t, a=int(255 * clamp(p * 1.5)))
    waves(d, 1150, t)
    y = caption(d, "World War II:", 290, 0.05, t, size=70, fnt=FONT_M)
    y = caption(d, "Britain planned an *aircraft carrier*", y, 1.2, t, size=78)
    if t > c["ice"]:
        pp = back((t - c["ice"]) / 0.45)
        big_text(d, "...made of ICE", 1330, int(110 * max(0.2, pp)), a=int(255 * clamp(pp)))
    return im

def s_pykrete(t):
    c = T["pykrete"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "The secret ingredient:", 290, 0.0, t, size=64, fnt=FONT_M)
    pp = back((t - 0.6) / 0.45)
    if pp > 0:
        big_text(d, "PYKRETE", 380, int(150 * max(0.2, pp)), a=int(255 * clamp(pp)))
    tt = t - c["mix"]
    if tt > -0.3:
        a1 = int(255 * ease((tt + 0.3) / 0.3))
        ice_cube(d, 250, 900, 120, a=a1)
        f = font(FONT_B, 110)
        d.text((540 - f.getlength("+") / 2, 830), "+", font=f, fill=WHITE + (a1,))
        a2 = int(255 * ease((tt - 0.4) / 0.3))
        if a2 > 0:
            wood_pile(d, 830, 900, 130, a=a2)
        f2 = font(FONT_M, 44)
        d.text((250 - f2.getlength("ice") / 2, 1045), "ice", font=f2, fill=ICE + (a1,))
        if a2 > 0:
            d.text((830 - f2.getlength("wood pulp") / 2, 1045), "wood pulp", font=f2, fill=WOOD + (a2,))
    # arrow + result block
    tr = t - c["mix"] - 1.0
    if tr > 0:
        pa = ease(tr / 0.3)
        d.polygon([(510, 1150), (570, 1150), (540, 1200)], fill=WHITE + (int(255 * pa),))
        pb = back(tr / 0.45)
        ice_cube(d, 540, 1350, 120 * max(0.1, pb), a=int(255 * clamp(pb)), fibers=16, seed=3)
    return im

def s_bullet(t):
    c = T["bullet"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "In one demo, a *bullet*", 290, 0.0, t, size=74)
    caption(d, "*bounced right off it!*", 390, c["shot"] - 0.1, t, size=80)
    shake = 0
    tt = t - c["shot"]
    if 0 < tt < 0.3:
        shake = 10 * math.sin(tt * 90) * (1 - tt / 0.3)
    ice_cube(d, 700 + shake, 1000, 210, fibers=22, seed=3)
    # bullet path
    if tt < 0:
        x = 80 + 300 * ease((t - 0.3) / max(0.1, c["shot"] - 0.3))
        y = 1000
        ang = 0
    else:
        x = 470 - 520 * ease(tt / 0.9)
        y = 1000 - 420 * ease(tt / 0.9)
        ang = -2.5 - tt * 8
    if t > 0.3:
        L, R = 60, 18
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x - ca * L / 2 - sa * R, y - sa * L / 2 + ca * R), (x + ca * L / 4 - sa * R, y + sa * L / 4 + ca * R),
               (x + ca * L / 2, y + sa * L / 2), (x + ca * L / 4 + sa * R, y + sa * L / 4 - ca * R), (x - ca * L / 2 + sa * R, y - sa * L / 2 - ca * R)]
        d.polygon(pts, fill=(205, 165, 80, 255), outline=(120, 90, 40, 255))
        if tt < 0:
            for k in range(1, 6):
                d.line([(x - 40 - k * 30, y - 8 + k * 3), (x - 60 - k * 30, y - 8 + k * 3)], fill=(255, 255, 255, 120 - k * 18), width=4)
    if 0 < tt < 0.5:
        sp = 1 - tt / 0.5
        for k in range(10):
            th = k / 10 * math.tau
            r1, r2 = 30, 30 + 110 * (1 - sp)
            d.line([(490 + r1 * math.cos(th), 1000 + r1 * math.sin(th)), (490 + r2 * math.cos(th), 1000 + r2 * math.sin(th))], fill=YEL + (int(255 * sp),), width=8)
    if tt > 0.25:
        pp = back((tt - 0.25) / 0.4)
        d.rounded_rectangle([300, 1330, 780, 1440], radius=55, fill=YEL + (int(255 * clamp(pp)),))
        f = font(FONT_B, 62)
        d.text((540 - f.getlength("PING!") / 2, 1345), "PING!", font=f, fill=INK + (int(255 * clamp(pp)),))
    return im

def s_never(t):
    im = BG_SEA.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ice_ship(d, 540, 1000, 400, t, a=int(255 * (1 - 0.55 * ease(t / 0.8))))
    waves(d, 1070, t, a=230)
    caption(d, "The ship was", 300, 0.0, t, size=74)
    p = back((t - 0.4) / 0.4)
    if p > 0:
        a = int(255 * clamp(p))
        s = "NEVER BUILT"
        f = font(FONT_B, int(110 * max(0.3, p)))
        tw = f.getlength(s)
        layer = Image.new("RGBA", (int(tw) + 80, 200), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([0, 10, layer.width - 1, 190], radius=24, outline=RED + (a,), width=10)
        ld.text((40, 30), s, font=f, fill=RED + (a,))
        layer = layer.rotate(-8, expand=True, resample=Image.BICUBIC)
        im.paste(layer, (540 - layer.width // 2, 1330 - layer.height // 2), layer)
    return im

def flask(d, cx, cy, s, t, a=255):
    neck = [(cx - 0.18 * s, cy - s), (cx + 0.18 * s, cy - s), (cx + 0.18 * s, cy - 0.45 * s), (cx + 0.75 * s, cy + 0.7 * s),
            (cx - 0.75 * s, cy + 0.7 * s), (cx - 0.18 * s, cy - 0.45 * s)]
    d.polygon(neck, fill=(255, 255, 255, int(a * 0.12)))
    lvl = [(cx - 0.45 * s, cy + 0.1 * s), (cx + 0.45 * s, cy + 0.1 * s), (cx + 0.75 * s, cy + 0.7 * s), (cx - 0.75 * s, cy + 0.7 * s)]
    d.polygon(lvl, fill=ICE + (int(a * 0.85),))
    d.line(neck + [neck[0]], fill=WHITE + (a,), width=8)
    for k in range(5):
        ph = (t * 0.8 + k * 0.23) % 1
        x = cx + 0.3 * s * math.sin(k * 2.1)
        y = cy + 0.6 * s - ph * 1.6 * s
        r = 8 + 6 * (k % 2)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, int(a * (1 - ph))), width=3)

def s_now(t):
    c = T["now"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    pp = back((t - 0.05) / 0.4)
    if pp > 0:
        big_text(d, "But now...", 290, int(100 * max(0.2, pp)), a=int(255 * clamp(pp)))
    flask(d, 540, 950, 250 * max(0.1, back((t - 0.3) / 0.5)), t)
    if t > c["hebrew"]:
        caption(d, "scientists at the *Hebrew University of Jerusalem*", 1200, c["hebrew"], t, size=58, maxw=960)
    if t > c["recipe"]:
        pq = back((t - c["recipe"]) / 0.45)
        d.rounded_rectangle([180, 1420, 900, 1540], radius=60, fill=YEL + (int(255 * clamp(pq)),))
        f = font(FONT_B, 58)
        s = "upgraded the recipe"
        d.text(((W - f.getlength(s)) / 2, 1442), s, font=f, fill=INK + (int(255 * clamp(pq)),))
    return im

def s_recipe(t):
    c = T["recipe"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "The new recipe:", 290, 0.0, t, size=66, fnt=FONT_M)
    # ingredient rows
    # row 1: ice
    a = int(255 * ease((t - 0.2) / 0.3))
    ice_cube(d, 180, 480, 55, a=a)
    f = font(FONT_B, 54)
    if a > 0:
        d.text((270, 448), "frozen water", font=f, fill=WHITE + (a,))
    # row 2: fibers
    a2 = int(255 * ease((t - c["fibers"]) / 0.3))
    if a2 > 0:
        for k in range(5):
            x = 140 + k * 20
            d.line([(x, 590 + (k % 2) * 14), (x + 12, 680 - (k % 2) * 14)], fill=GREEN + (a2,), width=9)
        f2 = font(FONT_B, 50)
        d.text((270, 582), "plant fibers:", font=f2, fill=WHITE + (a2,))
        d.text((270, 642), "cellulose nanocrystals", font=f2, fill=YEL + (a2,))
    # row 3: protein
    a3 = int(255 * ease((t - c["protein"]) / 0.3))
    if a3 > 0:
        protein(d, 180, 790, 50, a=a3, ang=-0.4)
        f3 = font(FONT_B, 50)
        d.text((270, 752), "engineered protein", font=f3, fill=WHITE + (a3,))
        d.text((270, 812), "= molecular glue", font=f3, fill=PINK + (a3,))
    # diagram: lattice of ice + fibers, glued by proteins
    ax, ay = 540, 1220
    lattice_a = int(255 * ease((t - 0.6) / 0.5))
    rnd = random.Random(8)
    cubes = [(ax + (i - 1.5) * 190, ay + (j - 0.5) * 190) for i in range(4) for j in range(2)]
    for i, (x, y) in enumerate(cubes):
        ice_cube(d, x, y, 66, a=lattice_a)
    if a2 > 0:
        fib = []
        for i in range(3):
            for j in range(2):
                fib.append((ax + (i - 1) * 190, ay + (j - 0.5) * 190, 0.0))
        for j in range(1):
            for i in range(4):
                fib.append((ax + (i - 1.5) * 190, ay, math.pi / 2))
        for k, (x, y, ang) in enumerate(fib):
            pk = ease((t - c["fibers"] - 0.3 - k * 0.08) / 0.35)
            if pk > 0:
                L = 110 * pk
                d.line([(x - math.cos(ang) * L / 2, y - math.sin(ang) * L / 2), (x + math.cos(ang) * L / 2, y + math.sin(ang) * L / 2)], fill=GREEN + (255,), width=12)
    if a3 > 0:
        spots = [(ax - 190 - 50, ay - 95 + 40, 0.6), (ax + 50, ay - 95 - 40, -0.6), (ax + 190 + 50, ay + 95 - 40, 0.6),
                 (ax - 50, ay + 95 + 40, -0.6), (ax - 285 + 40, ay + 50, 1.0), (ax + 285 - 40, ay - 50, 1.0)]
        for k, (x, y, ang) in enumerate(spots):
            pk = back((t - c["glue"] + 0.4 - k * 0.12) / 0.4)
            if pk > 0:
                protein(d, x, y, 30 * pk, ang=ang)
    if t > c["glue"]:
        caption(d, "gluing *ice* to *fibers*", 1480, c["glue"], t, size=56)
    return im

def s_result(t):
    c = T["result"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    pp = back((t - 0.6) / 0.45)
    caption(d, "The result?", 290, 0.0, t, size=66, fnt=FONT_M)
    if pp > 0:
        big_text(d, "SUPER ICE", 370, int(118 * max(0.2, pp)), a=int(255 * clamp(pp)))
    # bar chart (compression strength vs ordinary ice)
    base = 1270
    bars = [("ice", 1, ICE, 0.9), ("super ice", 10, YEL, c["ten"])]
    xs = [330, 750]
    for (lab, v, col, tin), x in zip(bars, xs):
        pk = ease((t - tin) / 0.9)
        if pk <= 0:
            continue
        h = 58 * v * pk
        d.rounded_rectangle([x - 90, base - max(h, 12), x + 90, base], radius=18, fill=col + (255,))
        f = font(FONT_M, 46)
        d.text((x - f.getlength(lab) / 2, base + 20), lab, font=f, fill=WHITE + (255,))
        if v == 10:
            n = max(1, int(round(10 * pk)))
            fb = font(FONT_B, 72)
            s = f"~{n}x"
            d.text((x - fb.getlength(s) / 2, base - h - 92), s, font=fb, fill=YEL + (255,))
        else:
            fb = font(FONT_B, 60)
            d.text((x - fb.getlength("1x") / 2, base - h - 80), "1x", font=fb, fill=ICE + (255,))
    d.line([(160, base), (920, base)], fill=(255, 255, 255, 120), width=4)
    f = font(FONT_M, 38)
    cap = "strength under compression"
    d.text(((W - f.getlength(cap)) / 2, base + 82), cap, font=f, fill=(190, 195, 230, int(255 * ease((t - 0.9) / 0.4))))
    if t > c["concrete"]:
        pq = back((t - c["concrete"]) / 0.45)
        d.rounded_rectangle([200, 1435, 880, 1525], radius=45, fill=(255, 255, 255, int(40 * clamp(pq))), outline=YEL + (int(230 * clamp(pq)),), width=4)
        caption(d, "close to *concrete!*", 1443, c["concrete"], t, size=56)
        concrete_block(d, 940, 760, 52 * max(0.05, pq), a=int(255 * clamp(pq)))
        fl = font(FONT_M, 34)
        d.text((940 - fl.getlength("concrete") / 2, 830), "concrete", font=fl, fill=(200, 200, 215, int(255 * clamp(pq))))
    return im

def s_energy(t):
    c = T["energy"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "And it absorbs", 290, 0.0, t, size=66, fnt=FONT_M)
    tt = t - c["seventy"]
    if tt > 0:
        n = int(round(70 * ease(tt / 1.0)))
        big_text(d, f"{n}x more energy", 380, 100)
    caption(d, "before it breaks", 510, c["seventy"] + 0.6, t, size=66, fnt=FONT_M)
    # hammer smashing repeatedly, block holds
    ph = (t * 1.5) % 1
    lift = 1 - ease(ph / 0.25) if ph < 0.25 else ease((ph - 0.25) / 0.75)
    hit = 0.22 < ph < 0.34
    sq = 6 if hit else 0
    cy = 1290
    ice_cube(d, 540, cy + sq, 190, fibers=20, seed=11)
    hy = cy - 190 - 60 - 170 * lift
    hx = 540 + 40 * lift
    d.line([(hx, hy), (hx + 300, hy - 220)], fill=WOOD + (255,), width=28)
    d.rounded_rectangle([hx - 120, hy - 60, hx + 120, hy + 60], radius=14, fill=(120, 125, 140, 255), outline=(70, 72, 85, 255), width=5)
    if hit:
        for k in range(8):
            th = math.pi + k / 7 * math.pi
            d.line([(540 + 220 * math.cos(th) * -1, cy - 190 + 30 * math.sin(th)), (540 + 300 * math.cos(th) * -1, cy - 190 + 90 * math.sin(th))], fill=YEL + (230,), width=7)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    p = back((t - 0.0) / 0.5)
    ice_cube(d, 540, 820, 180 * max(0.1, p), fibers=18, seed=3)
    for k in range(3):
        tw = 0.5 + 0.5 * math.sin(t * 5 + k * 2)
        x, y, r = 540 + (k - 1) * 220, 600 + 40 * (k % 2), 10 + 12 * tw
        d.line([(x - r, y), (x + r, y)], fill=(255, 255, 255, int(255 * tw)), width=5)
        d.line([(x, y - r), (x, y + r)], fill=(255, 255, 255, int(255 * tw)), width=5)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Adar et al., Colloids and Surfaces B (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    caption(d, "From WWII ice ships to *super ice*", 330, 0.05, t, size=66)
    return im

FUNCS = {"hook": s_hook, "pykrete": s_pykrete, "bullet": s_bullet, "never": s_never, "now": s_now,
         "recipe": s_recipe, "result": s_result, "energy": s_energy, "end": s_end}
ORDER = ["hook", "pykrete", "bullet", "never", "now", "recipe", "result", "energy", "end"]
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
            frame(ts).save(f"sistill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
