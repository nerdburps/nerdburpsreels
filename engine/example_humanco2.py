"""12.06.26 HumanCO2 reel: human metabolism produces about 2 billion tonnes of CO2 a year
(Gonzalez et al., University of Bath, The Lancet Planetary Health 2026).

Reusable drawings: person() (simple figure: kind "adult", "baby" or "grand"; returns the mouth point),
co2_puffs() (drifting CO2 breath bubbles), co2_text(), cloud(), plant(), apple(), smokestack(),
loop_arrow() (curved arrow between two points on a circle).
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_humanco2_timing.json")))

BG_AIR = grad((20, 26, 64), (48, 28, 86))
SKIN = [(241, 194, 150), (198, 134, 90), (141, 85, 56), (224, 172, 120)]
SHIRT = [(110, 160, 255), (255, 120, 140), (120, 210, 150), (190, 140, 255), (255, 170, 80)]
PUFF = (200, 215, 240)
GREEN = (110, 210, 120)
GREEN_D = (60, 150, 80)
RED = (255, 107, 107)
GREY = (120, 120, 140)

# ---------------- helpers ----------------
def co2_text(d, cx, cy, size, a=255, col=INK):
    f, f2 = font(FONT_B, size), font(FONT_B, int(size * 0.62))
    w = f.getlength("CO") + f2.getlength("2")
    x = cx - w / 2
    d.text((x, cy - size * 0.68), "CO", font=f, fill=col + (a,))
    d.text((x + f.getlength("CO"), cy - size * 0.2), "2", font=f2, fill=col + (a,))

def person(d, cx, base, h, a=255, kind="adult", skin=0, shirt=0, cheeks=0.0):
    """Simple friendly figure standing on y=base. Returns (mouth_x, mouth_y)."""
    hr = h * (0.24 if kind == "baby" else 0.17)
    hy = base - h + hr
    bw = h * (0.34 if kind == "baby" else 0.3)
    # body
    d.rounded_rectangle([cx - bw / 2, hy + hr * 0.9, cx + bw / 2, base], radius=int(bw * 0.4), fill=SHIRT[shirt % 5] + (a,))
    # head
    puff = 1 + 0.12 * cheeks
    d.ellipse([cx - hr * puff, hy - hr, cx + hr * puff, hy + hr], fill=SKIN[skin % 4] + (a,))
    if kind == "grand":
        d.chord([cx - hr * 1.02, hy - hr * 1.05, cx + hr * 1.02, hy + hr * 0.4], 180, 360, fill=(235, 235, 245, a))
        # cane
        d.line([(cx + bw * 0.9, hy + hr * 2.2), (cx + bw * 0.9, base)], fill=(150, 100, 60, a), width=max(4, int(h * 0.025)))
        d.arc([cx + bw * 0.6, hy + hr * 1.9, cx + bw * 0.9 + 1, hy + hr * 2.5], 180, 360, fill=(150, 100, 60, a), width=max(4, int(h * 0.025)))
    elif kind == "baby":
        d.ellipse([cx - hr * 0.15, hy - hr * 1.12, cx + hr * 0.15, hy - hr * 0.85], fill=(90, 60, 40, a))
    else:
        d.chord([cx - hr * 1.02, hy - hr * 1.08, cx + hr * 1.02, hy + hr * 0.1], 180, 360, fill=(60, 40, 30, a))
    # eyes
    er = max(2, hr * 0.11)
    for sx in (-0.35, 0.35):
        d.ellipse([cx + hr * sx - er, hy - hr * 0.05 - er, cx + hr * sx + er, hy - hr * 0.05 + er], fill=INK + (a,))
    if cheeks > 0:
        for sx in (-0.62, 0.62):
            d.ellipse([cx + hr * sx - hr * 0.22, hy + hr * 0.25 - hr * 0.18, cx + hr * sx + hr * 0.22, hy + hr * 0.25 + hr * 0.18], fill=(255, 110, 110, int(a * cheeks)))
        d.line([(cx - hr * 0.18, hy + hr * 0.45), (cx + hr * 0.18, hy + hr * 0.45)], fill=INK + (a,), width=max(3, int(hr * 0.08)))
        return cx, hy + hr * 0.45
    mx, my = cx + hr * 0.45, hy + hr * 0.42
    d.ellipse([mx - hr * 0.13, my - hr * 0.1, mx + hr * 0.13, my + hr * 0.1], fill=(110, 40, 50, a))
    return mx, my

def co2_puffs(d, mx, my, t, a=220, n=3, speed=0.45, rise=320, size=1.0, seed=0, labels=True):
    for k in range(n):
        ph = (t * speed + k / n + seed * 0.37) % 1
        x = mx + 20 + 90 * ph * size + 18 * math.sin(ph * 6 + seed)
        y = my - rise * ph * size
        r = (18 + 34 * ph) * size
        al = int(a * (1 - ph) * clamp(ph * 6))
        d.ellipse([x - r, y - r, x + r, y + r], fill=PUFF + (int(al * 0.85),))
        if labels and r > 26:
            co2_text(d, x, y, int(r * 0.62), a=al, col=(60, 70, 110))

def cloud(d, cx, cy, s, a=255, col=(225, 232, 248)):
    for dx, dy, r in [(-0.5, 0.1, 0.38), (0, -0.15, 0.5), (0.5, 0.1, 0.38), (0, 0.2, 0.4)]:
        d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=col + (a,))

def plant(d, cx, base, s, a=255, t=0.0):
    d.polygon([(cx - s * 0.35, base - s * 0.45), (cx + s * 0.35, base - s * 0.45), (cx + s * 0.27, base), (cx - s * 0.27, base)], fill=(200, 110, 70, a))
    sway = 0.06 * math.sin(t * 2)
    top = base - s * 1.3
    d.line([(cx, base - s * 0.45), (cx + s * sway, top)], fill=GREEN_D + (a,), width=max(4, int(s * 0.07)))
    for k, (side, fy) in enumerate([(-1, 0.65), (1, 0.85), (-1, 1.05), (1, 1.2)]):
        lx, ly = cx + s * sway * fy, base - s * fy
        ex = lx + side * s * 0.42
        d.ellipse([min(lx, ex), ly - s * 0.13, max(lx, ex), ly + s * 0.13], fill=GREEN + (a,))

def apple(d, cx, cy, s, a=255):
    d.ellipse([cx - s * 0.55, cy - s * 0.45, cx + s * 0.05, cy + s * 0.5], fill=(230, 70, 70, a))
    d.ellipse([cx - s * 0.05, cy - s * 0.45, cx + s * 0.55, cy + s * 0.5], fill=(230, 70, 70, a))
    d.line([(cx, cy - s * 0.4), (cx + s * 0.08, cy - s * 0.7)], fill=(110, 70, 40, a), width=max(3, int(s * 0.08)))
    d.ellipse([cx + s * 0.08, cy - s * 0.72, cx + s * 0.42, cy - s * 0.52], fill=GREEN + (a,))
    d.ellipse([cx - s * 0.38, cy - s * 0.25, cx - s * 0.2, cy - s * 0.05], fill=(255, 200, 200, int(a * 0.7)))

def smokestack(d, cx, base, s, t, a=255):
    d.rectangle([cx - s * 0.7, base - s * 0.6, cx + s * 0.7, base], fill=(90, 90, 110, a))
    d.polygon([(cx - s * 0.7, base - s * 0.6), (cx - s * 0.35, base - s * 0.85), (cx - s * 0.35, base - s * 0.6)], fill=(90, 90, 110, a))
    d.rectangle([cx + s * 0.15, base - s * 1.5, cx + s * 0.45, base - s * 0.6], fill=(110, 110, 130, a))
    d.rectangle([cx + s * 0.15, base - s * 1.3, cx + s * 0.45, base - s * 1.22], fill=RED + (a,))
    for k in range(4):
        ph = (t * 0.4 + k / 4) % 1
        x, y, r = cx + s * 0.3 + s * 0.4 * ph, base - s * 1.55 - s * 0.9 * ph, s * (0.12 + 0.25 * ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY + (int(a * 0.8 * (1 - ph)),))

def loop_arrow(d, cx, cy, R, a0, a1, a=255, col=YEL, width=10):
    """Arc on circle (cx, cy, R) from angle a0 to a1 (degrees, clockwise) with an arrowhead at a1."""
    d.arc([cx - R, cy - R, cx + R, cy + R], a0, a1, fill=col + (a,), width=width)
    th = math.radians(a1)
    px, py = cx + R * math.cos(th), cy + R * math.sin(th)
    tx, ty = -math.sin(th), math.cos(th)  # clockwise tangent
    nx, ny = math.cos(th), math.sin(th)
    L = width * 2.6
    d.polygon([(px + tx * L * 0.6, py + ty * L * 0.6), (px - tx * L * 0.5 + nx * L * 0.6, py - ty * L * 0.5 + ny * L * 0.6),
               (px - tx * L * 0.5 - nx * L * 0.6, py - ty * L * 0.5 - ny * L * 0.6)], fill=col + (a,))

def big_text(d, s, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    x = (W - f.getlength(s)) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def yel_pill(d, s, cy, size, p, w_pad=60, cx=540):
    if p <= 0:
        return
    f = font(FONT_B, size)
    tw = f.getlength(s)
    sc = max(0.2, p)
    hw, hh = (tw / 2 + w_pad) * sc, (size * 0.95) * sc
    d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], radius=int(hh), fill=YEL + (int(255 * clamp(p)),))
    f2 = font(FONT_B, max(8, int(size * sc)))
    d.text((cx - f2.getlength(s) / 2, cy - size * sc * 0.68), s, font=f2, fill=INK + (int(255 * clamp(p)),))

def fade_window(t, t0, t1, f=0.3):
    return clamp((t - t0) / f) * clamp((t1 - t) / f)

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_AIR.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Humans pump out more than *2 BILLION TONNES* of CO2 a year...", 290, 0.0, t, size=84)
    crowd = [(200, 1330, 420, "adult", 0, 0), (540, 1330, 470, "adult", 1, 1), (880, 1330, 400, "grand", 2, 2)]
    for i, (x, b, h, k, sk, sh) in enumerate(crowd):
        pa = ease((t - 0.2 - i * 0.15) / 0.4)
        if pa <= 0: continue
        bob = 6 * math.sin(t * 2.4 + i)
        mx, my = person(d, x, b + (1 - pa) * 120, h, a=int(255 * pa), kind=k, skin=sk, shirt=sh)
        co2_puffs(d, mx, my + bob, t, a=int(220 * pa), n=3, speed=0.5, rise=260, seed=i)
    d.rectangle([0, 1330, W, 1340], fill=(255, 255, 255, 40))
    if t > c["alive"]:
        caption(d, "...just by *staying alive!*", 1395, c["alive"], t, size=74)
    return im

def s_bath(t):
    c = T["bath"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists at the *University of Bath*", 290, 0.0, t, size=70)
    if t > c["thousands"]:
        caption(d, "used *thousands* of real measurements", 470, c["thousands"], t, size=58, fnt=FONT_M)
    # measurement dots raining onto a little chart grid
    wa = fade_window(t, c["thousands"], c["babies"] + 0.1)
    if wa > 0:
        rnd = random.Random(7)
        n = int(260 * clamp((t - c["thousands"]) / 1.4))
        d.line([(170, 1300), (910, 1300)], fill=(255, 255, 255, int(120 * wa)), width=5)
        d.line([(170, 1300), (170, 720)], fill=(255, 255, 255, int(120 * wa)), width=5)
        for i in range(n):
            x = rnd.uniform(190, 900)
            base = 1250 - (x - 190) / 710 * 380
            y = base + rnd.gauss(0, 55)
            col = YEL if i % 5 else (110, 220, 255)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=col + (int(220 * wa),))
    if t > c["babies"] - 0.1:
        fam = [(230, "baby", 260, 0, 3, "babies"), (540, "adult", 470, 3, 0, ""), (850, "grand", 430, 1, 4, "grandparents")]
        for i, (x, k, h, sk, sh, lab) in enumerate(fam):
            pa = back((t - c["babies"] - i * 0.25) / 0.4)
            if pa <= 0: continue
            al = int(255 * clamp(pa))
            mx, my = person(d, x, 1290, h * max(0.3, pa), a=al, kind=k, skin=sk, shirt=sh)
            co2_puffs(d, mx, my, t, a=int(200 * clamp(pa)), n=3, speed=0.5, rise=220, size=0.8 if k == "baby" else 1.0, seed=i + 3)
        d.rectangle([0, 1290, W, 1300], fill=(255, 255, 255, 40))
    if c["babies"] <= t < c["co2"]:
        caption(d, "from *babies* to *grandparents*", 1380, c["babies"], t, size=64)
    if t >= c["co2"]:
        caption(d, "to work out how much *CO2* our bodies make", 1360, c["co2"], t, size=60, maxw=980)
    return im

def s_years(t):
    c = T["years"]
    im = BG_AIR.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Human CO2, per year", 290, 0.0, t, size=64, fnt=FONT_M)
    base, scale, bw = 1340, 640 / 2.05, 260
    d.line([(100, base), (980, base)], fill=(255, 255, 255, 160), width=6)
    for (x, val, ty, tv, yr, vs) in [(300, 1.18, c["y1"], c["v1"], "1985", "1.18 billion t"), (780, 2.05, c["y2"], c["v2"], "2015", "2.05 billion t")]:
        if t < ty: continue
        py = back((t - ty) / 0.4)
        f = font(FONT_B, int(72 * max(0.2, py)))
        d.text((x - f.getlength(yr) / 2, base + 22), yr, font=f, fill=WHITE + (int(255 * clamp(py)),))
        # bar grows a little before the value is spoken, then the value lands
        g = ease((t - ty - 0.3) / max(0.4, tv - ty - 0.1))
        hgt = val * scale * g
        if hgt > 2:
            col = YEL if yr == "2015" else (110, 220, 255)
            d.rounded_rectangle([x - bw / 2, base - hgt, x + bw / 2, base - 3], radius=22, fill=col + (255,))
            # little CO2 puffs bubbling off the top
            co2_puffs(d, x - 40, base - hgt, t, a=150, n=2, speed=0.6, rise=120, size=0.6, seed=x, labels=False)
        if t > tv:
            pv = back((t - tv) / 0.35)
            fv = font(FONT_B, int(50 * max(0.2, pv)))
            d.text((x - fv.getlength(vs) / 2, base - val * scale - 80), vs, font=fv, fill=WHITE + (int(255 * clamp(pv)),))
    if t > c["jump"]:
        pj = ease((t - c["jump"]) / 0.4)
        # rising arrow from bar 1 top to bar 2 top
        x0, y0 = 300 + bw / 2 + 15, base - 1.18 * scale - 20
        xe, ye = 780 - bw / 2 - 25, base - 2.05 * scale + 50
        x1, y1 = x0 + (xe - x0) * pj, y0 + (ye - y0) * pj
        d.line([(x0, y0), (x1, y1)], fill=YEL + (255,), width=12)
        ang = math.atan2(y1 - y0, x1 - x0)
        L = 34
        d.polygon([(x1 + L * math.cos(ang), y1 + L * math.sin(ang)),
                   (x1 + L * 0.8 * math.cos(ang + 2.4), y1 + L * 0.8 * math.sin(ang + 2.4)),
                   (x1 + L * 0.8 * math.cos(ang - 2.4), y1 + L * 0.8 * math.sin(ang - 2.4))], fill=YEL + (255,))
        yel_pill(d, "+74%", 480, 80, back((t - c["jump"]) / 0.4))
    return im

def s_why(t):
    c = T["why"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    pw = back((t - c["why"]) / 0.35)
    if pw > 0:
        big_text(d, "WHY?", 280, int(130 * max(0.2, pw)), a=int(255 * clamp(pw)))
    if t > c["more"]:
        caption(d, "Mostly because there are *more of us!*", 470, c["more"], t, size=66)
    # crowd multiplies
    rnd = random.Random(11)
    n = 3 + int(37 * clamp((t - c["more"] + 0.3) / 1.4)) if t > c["more"] - 0.3 else 3
    spots = []
    for row in range(5):
        for col in range(8):
            spots.append((140 + col * 114 + (57 if row % 2 else 0), 860 + row * 145))
    order = list(range(len(spots))); rnd.shuffle(order)
    first = [18, 20, 21]
    seq = first + [o for o in order if o not in first]
    for j in seq[:n]:
        x, y = spots[j]
        if x > 1000: continue
        person(d, x, y + 120, 150, a=255, kind=["adult", "adult", "grand", "baby"][j % 4], skin=j, shirt=j)
    return im

def s_plant(t):
    c = T["plant"]
    im = BG_AIR.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < c["food"]:
        caption(d, "But don't *hold your breath!*", 290, 0.0, t, size=76)
        pa = ease((t + 0.1) / 0.4) * clamp((c["food"] - t) / 0.25)
        person(d, 540, 1380, 720, a=int(255 * pa), kind="adult", skin=0, shirt=4, cheeks=clamp(t / 0.6))
        return im
    if t < c["fossil"]:
        caption(d, "That carbon came from *food...*", 290, c["food"], t, size=70)
        if t > c["air"]:
            caption(d, "...and plants pulled it from the *air* recently", 480, c["air"], t, size=60, fnt=FONT_M)
        cx, cy, R = 540, 1090, 300
        nodes = {"air": 270, "plant": 0, "food": 90, "you": 180}
        hl = {"food": c["food"], "you": c["food"] + 0.4, "plant": c["air"], "air": c["air"] + 0.4}
        ga = ease((t - c["food"]) / 0.4) * clamp((c["fossil"] - t) / 0.25)
        for a0, a1 in [(270, 360), (0, 90), (90, 180), (180, 270)]:
            loop_arrow(d, cx, cy, R, a0 + 22, a1 - 22, a=int(200 * ga), col=(255, 255, 255), width=9)
        # travelling carbon dot
        th = math.radians(180 + (t - c["food"]) * 110)
        d.ellipse([cx + R * math.cos(th) - 16, cy + R * math.sin(th) - 16, cx + R * math.cos(th) + 16, cy + R * math.sin(th) + 16], fill=YEL + (int(255 * ga),))
        lab = font(FONT_B, 40)
        for k, ang in nodes.items():
            nx, ny = cx + R * math.cos(math.radians(ang)), cy + R * math.sin(math.radians(ang))
            on = clamp((t - hl[k]) / 0.3)
            r = 95 + 12 * on
            d.ellipse([nx - r, ny - r, nx + r, ny + r], fill=(40, 34, 84, int(255 * ga)), outline=(YEL if on > 0.5 else (150, 150, 200)) + (int(255 * ga),), width=7)
            if k == "air":
                cloud(d, nx, ny, 70, a=int(255 * ga)); co2_text(d, nx, ny + 10, 40, a=int(255 * ga), col=(60, 70, 110))
            elif k == "plant":
                plant(d, nx, ny + 70, 110, a=int(255 * ga), t=t)
            elif k == "food":
                apple(d, nx, ny + 8, 110, a=int(255 * ga))
            else:
                mx, my = person(d, nx, ny + 80, 160, a=int(255 * ga), skin=1, shirt=0)
            name = {"air": "AIR", "plant": "PLANTS", "food": "FOOD", "you": "YOU"}[k]
            col = YEL if on > 0.5 else WHITE
            if k == "air":
                tx, ty = nx + 120, ny - 24
            elif k == "food":
                tx, ty = nx - lab.getlength(name) / 2, ny + 112
            elif k == "plant":
                tx, ty = nx - r - 18 - lab.getlength(name), ny - 24
            else:
                tx, ty = nx + r + 18, ny - 24
            d.text((tx, ty), name, font=lab, fill=col + (int(255 * ga),))
        return im
    caption(d, "So it's *not like* burning fossil fuels", 290, c["fossil"], t, size=70)
    pa = ease((t - c["fossil"]) / 0.4)
    al = int(255 * pa)
    # left: recycled loop
    lx, ly = 280, 980
    for a0 in (0, 120, 240):
        loop_arrow(d, lx, ly, 150, a0 + 15, a0 + 105, a=al, col=GREEN, width=12)
    person(d, lx, ly + 75, 150, a=al, skin=2, shirt=1)
    f1 = font(FONT_B, 48); f2 = font(FONT_M, 38)
    for (x, l1, l2, l3, col) in [(280, "BREATH", "recent carbon,", "recycled", GREEN), (800, "FOSSIL FUELS", "buried for millions", "of years", RED)]:
        d.text((x - f1.getlength(l1) / 2, 1210), l1, font=f1, fill=col + (al,))
        d.text((x - f2.getlength(l2) / 2, 1280), l2, font=f2, fill=WHITE + (al,))
        d.text((x - f2.getlength(l3) / 2, 1328), l3, font=f2, fill=WHITE + (al,))
    # right: smokestack with buried carbon layer
    smokestack(d, 800, 1050, 170, t, a=al)
    d.rectangle([640, 1060, 960, 1150], fill=(70, 50, 40, al))
    for k in range(5):
        d.ellipse([665 + k * 60, 1090, 700 + k * 60, 1120], fill=(25, 22, 28, al))
    d.line([(540, 780), (540, 1380)], fill=(255, 255, 255, int(60 * pa)), width=4)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Our bodies make about *2 billion tonnes* of CO2 a year", 290, 0.05, t, size=64)
    mx, my = person(d, 470, 1080, 420, skin=3, shirt=1)
    co2_puffs(d, mx, my, t, a=220, n=3, speed=0.5, rise=240, seed=5)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Gonzalez et al., The Lancet Planetary Health (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "bath": s_bath, "years": s_years, "why": s_why, "plant": s_plant, "end": s_end}
ORDER = ["hook", "bath", "years", "why", "plant", "end"]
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
            frame(ts).save(f"co2still_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
