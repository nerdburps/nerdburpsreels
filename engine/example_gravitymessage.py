"""12.04.26 GravityMessage reel: physicists send a message through a brick wall using gravity
(Groszek, Woffinden, Harvey, White & Davis, University of Queensland, Science Advances 2026).

Reusable drawings: brick_wall(), shaft() (elevator shaft with a moving counterweight),
counterweight(), gravimeter() (box with a wobbling needle), envelope(), pull_rings()
(soft gravity ripples spreading out from a mass), radio_waves().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_gravitymessage_timing.json")))

BG_SPACE = grad((20, 18, 56), (44, 26, 84))
BRICK = (186, 84, 62)
BRICK_D = (140, 58, 44)
MORTAR = (90, 70, 90)
STEEL = (150, 160, 190)
STEEL_D = (90, 98, 130)
CYAN = (110, 220, 255)
RED = (255, 107, 107)
GREEN = (120, 220, 140)

# ---------------- helpers ----------------
def brick_wall(d, x0, y0, x1, y1, a=255, bw=110, bh=50):
    d.rectangle([x0, y0, x1, y1], fill=MORTAR + (a,))
    r = 0
    y = y0
    while y < y1:
        off = 0 if r % 2 == 0 else -bw / 2
        x = x0 + off
        while x < x1:
            bx0, bx1 = max(x0, x + 4), min(x1, x + bw - 4)
            by1 = min(y1, y + bh - 4)
            if bx1 > bx0 + 4 and by1 > y + 4:
                col = BRICK if (int((x - x0) / bw) + r) % 3 else BRICK_D
                d.rectangle([bx0, y + 4, bx1, by1], fill=col + (a,))
                d.line([(bx0, y + 6), (bx1, y + 6)], fill=(230, 130, 100, int(a * 0.5)), width=3)
            x += bw
        y += bh
        r += 1

def counterweight(d, cx, cy, w, h, a=255, label="1.8 t", lsize=None, cable_top=None):
    d.rounded_rectangle([cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10], radius=14, fill=(0, 0, 0, int(a * 0.35)))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=14, fill=STEEL_D + (a,), outline=STEEL + (a,), width=6)
    for k in range(1, 4):
        yy = cy - h / 2 + h * k / 4
        d.line([(cx - w / 2 + 12, yy), (cx + w / 2 - 12, yy)], fill=(70, 76, 104, a), width=4)
    # cable
    if cable_top is not None and cable_top < cy - h / 2:
        d.line([(cx, cy - h / 2), (cx, cable_top)], fill=(200, 205, 220, a), width=6)
    if label:
        f = font(FONT_B, lsize or int(h * 0.3))
        d.text((cx - f.getlength(label) / 2, cy - (lsize or int(h * 0.3)) * 0.68), label, font=f, fill=YEL + (a,))

def shaft(d, x0, y0, x1, y1, a=255):
    d.rectangle([x0, y0, x1, y1], fill=(16, 14, 34, a))
    for k in range(2):
        xx = x0 + 40 + k * (x1 - x0 - 80)
        d.line([(xx, y0), (xx, y1)], fill=(80, 80, 120, a), width=6)

def gravimeter(d, cx, cy, s, needle, a=255, glow=0.0):
    """Box gravimeter; needle in -1..1."""
    if glow > 0:
        for k in range(3):
            g = s * (0.8 + 0.18 * k)
            d.rounded_rectangle([cx - g, cy - g * 0.8, cx + g, cy + g * 0.8], radius=int(g * 0.2), outline=YEL + (int(a * glow * (0.5 - 0.15 * k)),), width=6)
    d.rounded_rectangle([cx - s * 0.7, cy - s * 0.55, cx + s * 0.7, cy + s * 0.55], radius=int(s * 0.14), fill=(60, 66, 100, a), outline=WHITE + (a,), width=6)
    # dial
    r = s * 0.42
    dy = cy + s * 0.2
    d.pieslice([cx - r, dy - r, cx + r, dy + r], 200, 340, fill=(230, 235, 250, a))
    for k in range(7):
        th = math.radians(205 + k * 21.6)
        d.line([(cx + r * 0.75 * math.cos(th), dy + r * 0.75 * math.sin(th)), (cx + r * 0.95 * math.cos(th), dy + r * 0.95 * math.sin(th))], fill=INK + (a,), width=4)
    th = math.radians(270 + 60 * clamp(needle, -1, 1))
    d.line([(cx, dy), (cx + r * 0.9 * math.cos(th), dy + r * 0.9 * math.sin(th))], fill=RED + (a,), width=7)
    d.ellipse([cx - 12, dy - 12, cx + 12, dy + 12], fill=INK + (a,))
    # little legs
    for sx in (-0.5, 0.5):
        d.line([(cx + s * sx, cy + s * 0.55), (cx + s * sx * 1.15, cy + s * 0.8)], fill=WHITE + (a,), width=7)

def envelope(d, cx, cy, s, a=255, ang=0.0):
    w, h = s, s * 0.66
    d.rectangle([cx - w / 2 + 6, cy - h / 2 + 8, cx + w / 2 + 6, cy + h / 2 + 8], fill=(0, 0, 0, int(a * 0.3)))
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=WHITE + (a,), outline=INK + (a,), width=5)
    d.line([(cx - w / 2, cy - h / 2), (cx, cy + h * 0.1), (cx + w / 2, cy - h / 2)], fill=INK + (a,), width=5)
    d.ellipse([cx - s * 0.09, cy - s * 0.02, cx + s * 0.09, cy + s * 0.16], fill=RED + (a,))

def pull_rings(d, cx, cy, t, a=200, rmax=520, n=4, speed=0.6, col=YEL):
    for k in range(n):
        ph = (t * speed + k / n) % 1
        r = 40 + rmax * ph
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(a * (1 - ph)),), width=6)

def radio_waves(d, x, cy, t, wall_x, a=220, blocked=True):
    for k in range(4):
        ph = (t * 0.8 + k / 4) % 1
        r = 60 + 360 * ph
        if blocked and x + r > wall_x:
            # bounce back: draw reflected arc instead
            continue
        d.arc([x - r, cy - r, x + r, cy + r], -40, 40, fill=CYAN + (int(a * (1 - ph * 0.6)),), width=8)

def big_text(d, s, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    x = (W - f.getlength(s)) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def yel_pill(d, s, cy, size, p, w_pad=60):
    if p <= 0:
        return
    f = font(FONT_B, size)
    tw = f.getlength(s)
    sc = max(0.2, p)
    hw, hh = (tw / 2 + w_pad) * sc, (size * 0.95) * sc
    d.rounded_rectangle([540 - hw, cy - hh, 540 + hw, cy + hh], radius=int(hh), fill=YEL + (int(255 * clamp(p)),))
    f2 = font(FONT_B, max(8, int(size * sc)))
    d.text((540 - f2.getlength(s) / 2, cy - size * sc * 0.68), s, font=f2, fill=INK + (int(255 * clamp(p)),))

def australia(d, cx, cy, s, a=255):
    pts = [(-0.95, -0.1), (-0.7, -0.45), (-0.35, -0.55), (-0.15, -0.8), (0.1, -0.6), (0.3, -0.95), (0.5, -0.5),
           (0.75, -0.25), (0.95, 0.15), (0.75, 0.6), (0.45, 0.8), (0.15, 0.6), (-0.2, 0.5), (-0.55, 0.65), (-0.9, 0.45)]
    poly = [(cx + px * s, cy + py * s * 0.85) for px, py in pts]
    d.polygon(poly, fill=(220, 130, 70, a))
    d.line(poly + [poly[0]], fill=(255, 190, 120, a), width=6)

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_SPACE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists sent a message through a *solid brick wall...*", 290, 0.05, t, size=76)
    brick_wall(d, 470, 760, 610, 1460)
    # envelope glides in and passes straight through the wall
    p = clamp((t - 0.6) / 3.2)
    x = 130 + 820 * ease(p)
    inside = 470 - 70 < x < 610 + 70
    envelope(d, x, 1080, 140, a=150 if inside else 255)
    if inside:
        brick_wall(d, 470, 1035, 610, 1125, a=120)
    if t > c["grav"]:
        pp = back((t - c["grav"]) / 0.4)
        big_text(d, "...using GRAVITY!", 610, int(100 * max(0.2, pp)), a=int(255 * clamp(pp)))
        pull_rings(d, x, 1080, t, a=160, rmax=260)
    return im

def s_uq(t):
    c = T["uq"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "At the *University of Queensland*", 290, 0.0, t, size=72)
    pa = back((t - 0.3) / 0.5)
    if pa > 0 and t < c["elev"] + 0.3:
        al = int(255 * clamp(pa)) if t < c["elev"] else int(255 * clamp(1 - (t - c["elev"]) / 0.3))
        australia(d, 540, 900, 330 * max(0.1, pa), a=al)
        # Brisbane dot on the east coast
        d.ellipse([540 + 0.78 * 330 - 18, 900 - 0.05 * 330 - 18, 540 + 0.78 * 330 + 18, 900 - 0.05 * 330 + 18], fill=YEL + (al,))
        f = font(FONT_B, 64)
        d.text((540 - f.getlength("AUSTRALIA") / 2, 1250), "AUSTRALIA", font=f, fill=WHITE + (al,))
    if t > c["elev"]:
        pe = ease((t - c["elev"]) / 0.45)
        a = int(255 * pe)
        # old elevator car with doors
        cx, top = 540, 720 + 60 * (1 - pe)
        d.rectangle([cx - 230, top, cx + 230, top + 560], fill=(120, 100, 70, a), outline=(220, 190, 120, a), width=8)
        d.rectangle([cx - 200, top + 90, cx + 200, top + 540], fill=(180, 160, 110, a))
        d.line([(cx, top + 90), (cx, top + 540)], fill=(110, 90, 60, a), width=6)
        # floor indicator dial
        d.pieslice([cx - 90, top + 10, cx + 90, top + 170], 180, 360, fill=(240, 230, 200, a))
        th = math.radians(180 + 90 + 70 * math.sin(t * 2))
        d.line([(cx, top + 90), (cx + 75 * math.cos(th), top + 90 + 75 * math.sin(th))], fill=RED + (a,), width=6)
        caption(d, "physicists borrowed an *old elevator*", 1360, c["elev"], t, size=64)
    return im

def s_weight(t):
    c = T["weight"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Its *counterweight* weighs about", 290, 0.0, t, size=68)
    pw = clamp((t - 0.3) / 0.6)
    y = -300 + 1300 * (1 - (1 - pw) ** 3)
    if pw >= 1 and t < 1.5:
        y += 18 * math.sin((t - 0.9) * 40) * max(0, 1 - (t - 0.9) / 0.5)
    counterweight(d, 540, y, 420, 330, label="")
    if pw >= 0.98:
        # impact lines
        dt = t - 0.9
        if 0 < dt < 0.5:
            for k in range(6):
                xx = 540 - 300 + k * 120
                d.line([(xx, 1200), (xx + (k - 2.5) * 30, 1250)], fill=YEL + (int(255 * (1 - dt / 0.5)),), width=7)
    d.rectangle([0, 1185, W, 1200], fill=(90, 80, 120, 255))
    if t > c["num"]:
        pp = back((t - c["num"]) / 0.4)
        big_text(d, "1.8 TONNES", 450, int(120 * max(0.2, pp)), a=int(255 * clamp(pp)))
        caption(d, "(nearly 4,000 lb)", 610, c["num"] + 0.4, t, size=54, fnt=FONT_M)
    return im

def s_bits(t):
    c = T["bits"]
    im = BG_SPACE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Counterweight *UP* = 1", 290, 0.0, t, size=66)
    caption(d, "Counterweight *DOWN* = 0", 385, c["down"], t, size=66)
    shaft(d, 330, 560, 750, 1500)
    up_y, dn_y = 720, 1330
    if t < c["down"]:
        y = dn_y + (up_y - dn_y) * ease((t - 0.2) / 0.9)
    else:
        y = up_y + (dn_y - up_y) * ease((t - c["down"] - 0.1) / 0.9)
    counterweight(d, 540, y, 260, 200, label="", cable_top=560)
    bit = "1" if t < c["down"] + 0.6 else "0"
    pb = back(((t - 0.9) if bit == "1" else (t - c["down"] - 0.7)) / 0.35)
    if pb > 0:
        f = font(FONT_B, int(170 * max(0.2, pb)))
        d.text((540 - f.getlength(bit) / 2, y - 170 * max(0.2, pb) * 0.68), bit, font=f, fill=YEL + (int(255 * clamp(pb)),))
    # arrow beside the shaft
    ay = 1000
    up = t < c["down"]
    col = YEL + (230,)
    d.line([(860, ay - 150), (860, ay + 150)], fill=col, width=14)
    if up:
        d.polygon([(820, ay - 140), (900, ay - 140), (860, ay - 210)], fill=col)
    else:
        d.polygon([(820, ay + 140), (900, ay + 140), (860, ay + 210)], fill=col)
    return im

def s_sensor(t):
    c = T["sensor"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "On the other side of the wall...", 290, 0.0, t, size=64, fnt=FONT_M)
    caption(d, "a super sensitive *gravimeter*", 375, c["meter"], t, size=64)
    shaft(d, 60, 560, 400, 1520)
    cw_y = 900 + 300 * math.sin(t * 1.1)
    counterweight(d, 230, cw_y, 220, 170, label="", cable_top=560)
    brick_wall(d, 420, 560, 540, 1520)
    pull_rings(d, 230, cw_y, t, a=150, rmax=700, n=5, speed=0.45)
    gm_a = int(255 * ease((t - c["meter"] + 0.2) / 0.4))
    needle = 0.55 * math.cos(t * 1.1) + 0.05 * math.sin(t * 9)
    gravimeter(d, 790, 1180, 240, needle, a=gm_a, glow=clamp((t - c["pull"]) / 0.4) if t > c["pull"] else 0)
    if t > c["pull"]:
        caption(d, "felt the tiny change in *pull*", 1440, c["pull"], t, size=62, maxw=1000)
    return im

def s_tiny(t):
    c = T["tiny"]
    im = BG_SPACE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "About", 300, 0.0, t, size=66, fnt=FONT_M)
    pp = back((t - c["five"]) / 0.4)
    if pp > 0:
        big_text(d, "5 BILLIONTHS", 400, int(118 * max(0.2, pp)), a=int(255 * clamp(pp)))
    caption(d, "of Earth's gravity!", 560, c["earth"], t, size=74)
    # Earth with a huge arrow vs a hair-thin arrow
    ex, ey, er = 540, 1150, 230
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(60, 140, 220, 255))
    rnd = random.Random(3)
    for _ in range(6):
        px, py, pr = ex + rnd.uniform(-150, 150), ey + rnd.uniform(-150, 150), rnd.uniform(40, 80)
        if math.dist((px, py), (ex, ey)) + pr < er:
            d.ellipse([px - pr, py - pr * 0.7, px + pr, py + pr * 0.7], fill=(90, 190, 110, 255))
    d.ellipse([ex - er, ey - er, ex + er, ey + er], outline=(180, 220, 255, 255), width=6)
    pa = ease((t - c["earth"] - 0.2) / 0.4)
    if pa > 0:
        f = font(FONT_B, 46)
        s = "0.000000005 g"
        d.text((540 - f.getlength(s) / 2, 1420), s, font=f, fill=WHITE + (int(255 * pa),))
    return im

def s_message(t):
    c = T["message"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*One bit* every minute", 290, 0.0, t, size=76)
    # clock
    cx, cy, r = 540, 760, 170
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 255, 255), outline=YEL + (255,), width=10)
    for k in range(12):
        th = k / 12 * math.tau
        d.line([(cx + r * 0.8 * math.cos(th), cy + r * 0.8 * math.sin(th)), (cx + r * 0.92 * math.cos(th), cy + r * 0.92 * math.sin(th))], fill=INK + (255,), width=6)
    spin = t * (1.6 if t < c["word"] else 0.2)
    th = spin * math.tau - math.pi / 2
    d.line([(cx, cy), (cx + r * 0.75 * math.cos(th), cy + r * 0.75 * math.sin(th))], fill=RED + (255,), width=8)
    th2 = spin / 12 * math.tau - math.pi / 2
    d.line([(cx, cy), (cx + r * 0.5 * math.cos(th2), cy + r * 0.5 * math.sin(th2))], fill=INK + (255,), width=12)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=INK + (255,))
    # bit stream (7-bit ASCII of "Gravity")
    bits = "".join(format(ord(ch), "07b") for ch in "Gravity")
    nshow = int(len(bits) * clamp((t - 0.4) / (c["word"] - 0.6)))
    f = font(FONT_B, 46)
    for i in range(nshow):
        row, col = divmod(i, 14)
        d.text((150 + col * 56, 1000 + row * 62), bits[i], font=f, fill=(GREEN if bits[i] == "1" else (150, 160, 200)) + (255,))
    if t > c["hour"]:
        caption(d, "After about an *hour...*", 1270, c["hour"], t, size=62)
    if t > c["word"]:
        word = "GRAVITY"
        fw = font(FONT_B, 130)
        tot = sum(fw.getlength(ch) for ch in word) + 14 * 6
        x = (W - tot) / 2
        for i, ch in enumerate(word):
            pc = back((t - c["word"] - i * 0.08) / 0.3)
            if pc > 0:
                sz = int(130 * max(0.2, pc))
                fc = font(FONT_B, sz)
                cw = fw.getlength(ch)
                d.rounded_rectangle([x - 6, 1360, x + cw + 6, 1540], radius=18, fill=YEL + (int(255 * clamp(pc)),))
                d.text((x + cw / 2 - fc.getlength(ch) / 2, 1450 - sz * 0.7), ch, font=fc, fill=INK + (int(255 * clamp(pc)),))
            x += fw.getlength(ch) + 14
    return im

def s_slow(t):
    c = T["slow"]
    im = BG_SPACE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "It's *painfully* slow...", 290, 0.0, t, size=78)
    brick_wall(d, 560, 760, 680, 1440)
    if t < c["block"]:
        # snail crawling with an envelope
        sx = 160 + 40 * t
        d.ellipse([sx - 20, 1330, sx + 150, 1400], fill=(200, 180, 140, 255))
        d.ellipse([sx + 10, 1220, sx + 130, 1340], fill=(190, 120, 80, 255), outline=(120, 70, 50, 255), width=6)
        d.arc([sx + 40, 1250, sx + 100, 1310], 0, 300, fill=(120, 70, 50, 255), width=6)
        d.line([(sx + 140, 1340), (sx + 160, 1290)], fill=(200, 180, 140, 255), width=6)
        envelope(d, sx + 70, 1180, 90)
    else:
        caption(d, "but walls *can't block* gravity", 400, c["block"], t, size=68, maxw=1000)
        # radio blocked (left top), gravity passes (left bottom)
        radio_waves(d, 200, 940, t, 560)
        if (t * 0.8) % 1 > 0.55:
            d.line([(520, 900), (560, 900)], fill=RED + (230,), width=10)
        f = font(FONT_B, 44)
        d.text((150, 810), "radio", font=f, fill=CYAN + (255,))
        d.text((720, 900), "BLOCKED", font=f, fill=RED + (255,))
        # gravity rings pass through
        for k in range(4):
            ph = (t * 0.5 + k / 4) % 1
            r = 40 + 760 * ph
            d.arc([200 - r, 1260 - r, 200 + r, 1260 + r], -25, 25, fill=YEL + (int(230 * (1 - ph * 0.7)),), width=9)
        brick_wall(d, 560, 1200, 680, 1320, a=90)
        d.text((150, 1130), "gravity", font=f, fill=YEL + (255,))
        d.text((720, 1340), "GETS THROUGH", font=f, fill=GREEN + (255,))
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A message sent with *gravity*", 300, 0.05, t, size=70)
    pull_rings(d, 540, 800, t, a=140, rmax=330)
    counterweight(d, 540, 800 + 60 * math.sin(t * 1.4), 200, 160, label="")
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Groszek et al., Science Advances (2026)", 1440, c["follow"] + 0.4, t, size=36, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    return im

FUNCS = {"hook": s_hook, "uq": s_uq, "weight": s_weight, "bits": s_bits, "sensor": s_sensor,
         "tiny": s_tiny, "message": s_message, "slow": s_slow, "end": s_end}
ORDER = ["hook", "uq", "weight", "bits", "sensor", "tiny", "message", "slow", "end"]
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
            frame(ts).save(f"gmstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
