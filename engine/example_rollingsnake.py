"""12.03.26 RollingSnake reel: dwarf reed snakes cartwheel to escape (Kojima et al., Current Biology 2026).

Reusable drawings: snake_body(), snake_head(), slither_snake() (side-to-side snake) and
roller_snake() (snake curled into a rolling wheel with its head held steady and forward).
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_rollingsnake_timing.json")))

BG_JUNGLE = grad((14, 44, 52), (28, 22, 66))
SNK = (176, 118, 72)       # brown back
SNK_D = (120, 74, 44)      # darker band
BELLY = (255, 214, 120)
GREEN = (120, 210, 120)
GREEN_D = (60, 140, 90)
RED = (255, 107, 107)
SKIN = (255, 205, 170)
TRACK = (215, 190, 140)

# ---------------- snake helpers ----------------
def snake_body(d, pts, w_head, w_tail, phase=0.0, band=46, a=255):
    """pts run head -> tail. Draws overlapping discs, tail first, with sliding bands (phase shifts them)."""
    if len(pts) < 2:
        return
    s = [0.0]
    for i in range(1, len(pts)):
        s.append(s[-1] + math.dist(pts[i], pts[i - 1]))
    L = s[-1] or 1
    for i in range(len(pts) - 1, -1, -1):
        u = s[i] / L
        w = w_head + (w_tail - w_head) * (u ** 1.6)
        r = w / 2
        x, y = pts[i]
        col = SNK_D if int((s[i] - phase) // band) % 2 else SNK
        d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=(60, 36, 24, a))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    # shine stripe
    for i in range(0, len(pts), 3):
        u = s[i] / L
        w = w_head + (w_tail - w_head) * (u ** 1.6)
        x, y = pts[i]
        rr = max(2, w * 0.12)
        d.ellipse([x - rr, y - w * 0.3 - rr, x + rr, y - w * 0.3 + rr], fill=(255, 235, 200, int(a * 0.35)))

def snake_head(d, x, y, s, ang=0.0, a=255, t=0.0, worried=False):
    """Cute snake head facing angle `ang` (0 = right)."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(px, py):  # local -> screen
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    pts = [P(s * 1.15 * math.cos(th), s * 0.78 * math.sin(th)) for th in [k / 40 * math.tau for k in range(40)]]
    d.polygon([(px + 0, py + 0) for px, py in pts], fill=(60, 36, 24, a))
    pts2 = [P(s * 1.05 * math.cos(th), s * 0.68 * math.sin(th)) for th in [k / 40 * math.tau for k in range(40)]]
    d.polygon(pts2, fill=SNK + (a,))
    # yellow collar spot (dwarf reed snakes often have a pale collar; kept as a cartoon accent)
    cx, cy = P(-s * 0.75, 0)
    d.ellipse([cx - s * 0.22, cy - s * 0.5, cx + s * 0.22, cy + s * 0.5], fill=BELLY + (int(a * 0.9),))
    # eye
    ex, ey = P(s * 0.35, -s * 0.22)
    er = s * 0.3
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=WHITE + (a,))
    pr = er * 0.55
    px, py = P(s * 0.45, -s * 0.22)
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK + (a,))
    d.ellipse([px - pr * 0.35 + pr * 0.3, py - pr * 0.7, px + pr * 0.35 + pr * 0.3, py - pr * 0.05], fill=(255, 255, 255, a))
    if worried:
        b1, b2 = P(s * 0.1, -s * 0.62), P(s * 0.6, -s * 0.52)
        d.line([b1, b2], fill=INK + (a,), width=max(3, int(s * 0.1)))
    # smile
    m = [P(s * (0.55 + 0.35 * k / 6), s * (0.25 + 0.06 * math.sin(k / 6 * math.pi))) for k in range(7)]
    d.line(m, fill=INK + (a,), width=max(3, int(s * 0.08)))
    # tongue flick
    ph = (t * 1.3) % 1
    if ph < 0.18:
        L = s * 0.7 * math.sin(ph / 0.18 * math.pi)
        t0 = P(s * 1.05, s * 0.1); t1 = P(s * 1.05 + L, s * 0.1)
        d.line([t0, t1], fill=RED + (a,), width=max(3, int(s * 0.09)))
        d.line([t1, P(s * 1.05 + L + s * 0.18, s * 0.1 - s * 0.14)], fill=RED + (a,), width=max(3, int(s * 0.08)))
        d.line([t1, P(s * 1.05 + L + s * 0.18, s * 0.1 + s * 0.14)], fill=RED + (a,), width=max(3, int(s * 0.08)))

def slither_snake(d, hx, hy, L, s, t, a=255, speed=2.0):
    """Side-to-side slithering snake, head at (hx, hy) facing right, length L."""
    pts = []
    n = int(L / 5)
    for i in range(n + 1):
        u = i * 5
        amp = s * 0.9 * min(1.0, u / (s * 3))
        pts.append((hx - s * 0.7 - u, hy + amp * math.sin(u / (s * 4.2) * math.pi - t * speed * math.pi)))
    snake_body(d, pts, s * 0.95, s * 0.25, a=a)
    snake_head(d, hx, hy, s * 0.62, ang=0.0, a=a, t=t)

def roller_snake(d, cx, cy, R, w, rot, t, a=255, lines=True, head_scale=1.0, worried=False):
    """Snake curled into a wheel: the ring rotates (bands slide with `rot` radians), the head stays forward and up."""
    # shadow
    d.ellipse([cx - R * 1.05, cy + R + w * 0.25, cx + R * 1.05, cy + R + w * 0.75], fill=(0, 0, 0, int(a * 0.25)))
    if lines:
        for k in range(4):
            yy = cy - R * 0.6 + k * R * 0.42
            x0 = cx - R - w - 40 - 30 * (k % 2)
            d.line([(x0 - 120 - 40 * (k % 2), yy), (x0, yy)], fill=(255, 255, 255, int(a * 0.45)), width=7)
    th0 = math.radians(-35)
    span = math.radians(318)
    n = 120
    ring = [(cx + R * math.cos(th0 + span * k / n), cy + R * math.sin(th0 + span * k / n)) for k in range(n + 1)]
    # neck from ring start up to the head
    hx, hy = cx + R * 1.25, cy - R * 0.95
    p0 = ring[0]
    ctrl = (cx + R * 1.35, cy - R * 0.25)
    neck = []
    for k in range(18, -1, -1):
        u = k / 18
        neck.append(((1 - u) ** 2 * hx + 2 * (1 - u) * u * ctrl[0] + u * u * p0[0],
                     (1 - u) ** 2 * hy + 2 * (1 - u) * u * ctrl[1] + u * u * p0[1]))
    snake_body(d, neck + ring, w, w * 0.32, phase=rot * R, band=w * 1.1, a=a)
    snake_head(d, hx + w * 0.15, hy, w * 0.78 * head_scale, ang=0.0, a=a, t=t, worried=worried)

def big_text(d, s, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    x = (W - f.getlength(s)) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def plants(d, t, a=200):
    rnd = random.Random(4)
    for k in range(9):
        x = rnd.uniform(-40, W + 40); hgt = rnd.uniform(160, 300)
        sway = 10 * math.sin(t * 1.2 + k)
        base = 1600
        d.polygon([(x - 26, base), (x + 26, base), (x + sway, base - hgt)], fill=(GREEN_D if k % 2 else (40, 110, 80)) + (a,))

def ground(d, y, col=(52, 40, 70)):
    d.rectangle([0, y, W, H], fill=col + (255,))
    d.line([(0, y), (W, y)], fill=(120, 100, 150, 255), width=5)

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

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ground(d, 1200)
    y = caption(d, "This tiny snake doesn't *slither* away from danger...", 290, 0.05, t, size=78)
    if t < c["cart"]:
        slither_snake(d, 640 + 40 * t, 1100, 720, 74, t)
    else:
        tt = t - c["cart"]
        p = ease(tt / 0.25)
        R = 150
        x = 330 + 420 * tt
        roller_snake(d, x, 1200 - R - 40, R, 70, x / R, t, a=int(255 * p))
        pp = back(tt / 0.4)
        big_text(d, "IT CARTWHEELS!", 640, int(112 * max(0.2, pp)), a=int(255 * clamp(pp)))
    return im

def borneo(d, cx, cy, s, a=255):
    pts = [(-0.55, -0.85), (-0.1, -1.0), (0.25, -0.75), (0.55, -0.9), (0.75, -0.4), (0.95, 0.0), (0.7, 0.35),
           (0.55, 0.85), (0.1, 0.95), (-0.3, 0.7), (-0.7, 0.75), (-0.95, 0.3), (-0.8, -0.2), (-0.95, -0.55)]
    poly = [(cx + px * s, cy + py * s) for px, py in pts]
    d.polygon(poly, fill=GREEN_D + (a,), outline=GREEN + (a,))
    d.line(poly + [poly[0]], fill=GREEN + (a,), width=6)

def s_meet(t):
    c = T["meet"]
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Meet the", 290, 0.0, t, size=62, fnt=FONT_M)
    caption(d, "*dwarf reed snake*", 370, c["name"], t, size=92)
    # island map
    pa = back((t - c["borneo"] + 0.3) / 0.5)
    if pa > 0:
        borneo(d, 540, 1080, 300 * max(0.1, pa), a=int(230 * clamp(pa)))
        f = font(FONT_B, 70)
        a2 = int(255 * ease((t - c["borneo"]) / 0.3))
        d.text((540 - f.getlength("BORNEO") / 2, 1420), "BORNEO", font=f, fill=WHITE + (a2,))
    # snake sits on the island
    slither_snake(d, 720, 1050, 460, 50, t * 0.6)
    return im

def s_roll(t):
    c = T["roll"]
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ground(d, 1300)
    caption(d, "When it's *tapped,*", 290, 0.0, t, size=74)
    caption(d, "it arches into a *loop...*", 395, c["loop"], t, size=74)
    caption(d, "...and *rolls away* like a wheel", 500, c["wheel"], t, size=70, maxw=980)
    R, w = 120, 56
    base_y = 1300 - R - w * 0.5
    if t < c["loop"]:
        hx = 520
        slither_snake(d, hx, 1240, 460, 50, t * 0.5)
        # finger tapping the tail
        tp = t - c["tap"]
        fy = 900 if tp < 0 else 900 + 170 * math.sin(clamp(tp / 0.5) * math.pi)
        d.rounded_rectangle([170, fy - 220, 270, fy + 40], radius=48, fill=SKIN + (255,), outline=(200, 140, 110, 255), width=5)
        d.rounded_rectangle([190, fy - 10, 250, fy + 30], radius=14, fill=(255, 235, 220, 255))
        if 0.15 < tp < 0.6:
            for k in range(6):
                th = math.pi + k / 5 * math.pi
                d.line([(220 + 70 * math.cos(th), 1190 + 40 * math.sin(th)), (220 + 120 * math.cos(th), 1190 + 70 * math.sin(th))], fill=YEL + (230,), width=7)
    else:
        tt = t - c["loop"]
        roll_on = max(0.0, t - c["wheel"])
        x = 420 + 200 * roll_on + 20 * ease(tt / 0.4)
        rot = (x - 420) / R
        roller_snake(d, x, base_y, R * max(0.3, back(tt / 0.4)), w, rot, t, lines=roll_on > 0.05)
        if tt < 0.4:
            pp = 1 - tt / 0.4
            for k in range(8):
                th = k / 8 * math.tau
                d.line([(470 + 150 * math.cos(th), base_y + 150 * math.sin(th)), (470 + (150 + 80 * (1 - pp)) * math.cos(th), base_y + (150 + 80 * (1 - pp)) * math.sin(th))], fill=YEL + (int(230 * pp),), width=7)
    return im

def s_lab(t):
    c = T["lab"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists from", 290, 0.0, t, size=62, fnt=FONT_M)
    caption(d, "*Toho University* in Japan", 370, 0.15, t, size=78)
    caption(d, "filmed them on a *mini racetrack*", 1430, c["track"], t, size=62, maxw=980)
    # track
    ty = 1180
    d.rounded_rectangle([40, ty - 20, W - 40, ty + 90], radius=24, fill=TRACK + (255,), outline=(150, 120, 80, 255), width=6)
    rnd = random.Random(2)
    for _ in range(120):
        x, y = rnd.uniform(60, W - 60), rnd.uniform(ty - 5, ty + 75)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(170, 140, 95, 255))
    # finish line
    for k in range(6):
        for j in range(2):
            col = (255, 255, 255, 255) if (k + j) % 2 == 0 else (30, 30, 40, 255)
            d.rectangle([930 + j * 18, ty - 20 + k * 18.3, 948 + j * 18, ty - 2 + k * 18.3], fill=col)
    # camera
    cam_a = int(255 * ease((t - 0.6) / 0.4))
    d.rounded_rectangle([420, 640, 660, 790], radius=22, fill=(70, 74, 100, cam_a), outline=WHITE + (cam_a,), width=5)
    d.ellipse([490, 665, 590, 765], fill=(30, 32, 50, cam_a), outline=WHITE + (cam_a,), width=5)
    d.polygon([(660, 690), (730, 655), (730, 775), (660, 740)], fill=(70, 74, 100, cam_a))
    if int(t * 2) % 2 == 0:
        d.ellipse([440, 655, 470, 685], fill=RED + (cam_a,))
    d.polygon([(540, 790), (220, ty - 40), (860, ty - 40)], fill=(255, 255, 255, int(cam_a * 0.06)))
    # snake rolling down the track, looping
    R = 70
    prog = ((t - 0.3) * 330) % 1100
    x = 60 + prog
    roller_snake(d, x, ty - R - 30, R, 34, x / R, t, lines=True)
    return im

def gauge(d, cx, cy, r, v, vmax, a=255):
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(255, 255, 255, int(a * 0.25)), width=40)
    end = 180 + 180 * clamp(v / vmax)
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, end, fill=YEL + (a,), width=40)
    for k in range(9):
        th = math.radians(180 + k * 22.5)
        d.line([(cx + (r - 70) * math.cos(th), cy + (r - 70) * math.sin(th)), (cx + (r - 40) * math.cos(th), cy + (r - 40) * math.sin(th))], fill=WHITE + (a,), width=5)
    th = math.radians(end)
    d.line([(cx, cy), (cx + (r - 60) * math.cos(th), cy + (r - 60) * math.sin(th))], fill=RED + (a,), width=12)
    d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=WHITE + (a,))

def s_speed(t):
    c = T["speed"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The fastest hit", 290, 0.0, t, size=66, fnt=FONT_M)
    v = 3.69 * ease((t - c["num"] + 0.3) / 1.3)
    if t > c["num"] - 0.3:
        big_text(d, f"{v:.2f} m/s", 380, 120)
    gauge(d, 540, 950, 300, v, 4.0)
    # rolling snake zooming past under the gauge
    R = 62
    x = -150 + ((t * 700) % 1400)
    roller_snake(d, x, 1130, R, 30, x / R, t)
    pm = back((t - c["mph"]) / 0.45)
    yel_pill(d, "about 8 mph!", 1420, 74, pm)
    return im

def s_compare(t):
    c = T["compare"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Top rolling speed was", 290, 0.0, t, size=66, fnt=FONT_M)
    tt = t - c["four"]
    if tt > -0.2:
        pp = back((tt + 0.2) / 0.4)
        big_text(d, "~4x FASTER", 380, int(118 * max(0.2, pp)), a=int(255 * clamp(pp)))
    caption(d, "than its top slithering speed", 525, c["four"] + 0.5, t, size=56, fnt=FONT_M)
    # two horizontal bars with racers
    lanes = [("slither", 1, 900, (150, 200, 255)), ("roll", 4, 1220, YEL)]
    for lab, v, y, col in lanes:
        pk = ease((t - 0.6) / 1.6) if lab == "slither" else ease((t - 1.0) / 1.9)
        Lmax = 820
        L = Lmax * v / 4 * pk
        d.rounded_rectangle([130, y + 60, 130 + max(L, 20), y + 110], radius=25, fill=col + (255,))
        f = font(FONT_B, 54)
        d.text((130, y + 125), lab, font=f, fill=WHITE + (255,))
        if lab == "slither":
            slither_snake(d, 130 + max(L, 20) + 30, y + 10, 200, 26, t)
            fb = font(FONT_B, 54)
            d.text((W - 130 - fb.getlength("1x"), y + 125), "1x", font=fb, fill=col + (255,))
        else:
            R = 50
            xx = 130 + max(L, 20) + 30
            roller_snake(d, min(xx, W - 120), y - 10, R, 26, xx / R, t, lines=pk > 0.05)
            fb = font(FONT_B, 54)
            d.text((W - 130 - fb.getlength("~4x"), y + 125), "~4x", font=fb, fill=col + (int(255 * clamp(tt / 0.3)) if tt > 0 else 0,))
    return im

def s_head(t):
    c = T["head"]
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    pp = back((t - 0.05) / 0.4)
    if pp > 0:
        big_text(d, "The wildest part?", 290, int(96 * max(0.2, pp)), a=int(255 * clamp(pp)))
    caption(d, "The body *tumbles...*", 440, 1.5, t, size=72)
    R, w = 190, 80
    cx, cy = 450, 1040
    rot = t * 5.5
    roller_snake(d, cx, cy, R, w, rot, t, lines=True, head_scale=1.1)
    # spin arrows around the ring
    sa = int(220 * ease((t - 1.5) / 0.4))
    if sa > 0:
        for k in range(2):
            a0 = math.degrees(rot * 0.6) % 360 + k * 180
            d.arc([cx - R - 70, cy - R - 70, cx + R + 70, cy + R + 70], a0 + 60, a0 + 130, fill=WHITE + (sa,), width=10)
    hx, hy = cx + R * 1.25 + w * 0.15, cy - R * 0.95
    if t > c["head"]:
        ph = ease((t - c["head"]) / 0.4)
        # level guide line + forward arrow at eye height
        d.line([(hx - 30, hy), (hx - 30 + 330 * ph, hy)], fill=YEL + (230,), width=8)
        if ph > 0.9:
            d.polygon([(hx + 300, hy - 26), (hx + 345, hy), (hx + 300, hy + 26)], fill=YEL + (255,))
        d.ellipse([hx - w * 1.1, hy - w * 1.0, hx + w * 1.1, hy + w * 1.0], outline=YEL + (int(255 * ph),), width=7)
        caption(d, "but the head stays *steady,*", 1370, c["head"], t, size=64)
        caption(d, "pointed *straight ahead*", 1460, c["head"] + 1.3, t, size=64)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The snake that *cartwheels*", 300, 0.05, t, size=72)
    R = 120
    x = 540 + 260 * math.sin(t * 0.9)
    roller_snake(d, x, 820, R, 56, x / R + t * 2, t, lines=False)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Kojima et al., Current Biology (2026)", 1440, c["follow"] + 0.4, t, size=36, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "roll": s_roll, "lab": s_lab, "speed": s_speed,
         "compare": s_compare, "head": s_head, "end": s_end}
ORDER = ["hook", "meet", "roll", "lab", "speed", "compare", "head", "end"]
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
            frame(ts).save(f"rsstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
