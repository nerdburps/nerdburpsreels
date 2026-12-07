"""12.07.26 BlueSucker reel: blue suckers in Montana's Missouri River live up to about 130 years
(Lackmann, Holmquist, Andrews et al., Communications Biology 2026).

Reusable drawings: fish() (side-view river fish with a sail-like dorsal fin, swimming tail wiggle; set young=True
for a stubby juvenile), river() (wavy water band), otolith() (ear stone with growth rings), tree_rings(),
dam() (concrete dam wall), counter_text(), check().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots, bubbles)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_bluesucker_timing.json")))

BG_RIVER = grad((14, 40, 78), (26, 24, 70))
FISH = (78, 108, 160)
FISH_D = (52, 72, 118)
BELLY = (170, 190, 220)
WATER = (60, 140, 210)
RED = (255, 107, 107)
GREEN = (110, 210, 120)
STONE = (236, 226, 200)
WOOD = (196, 146, 96)
WOOD_D = (140, 96, 58)
CONC = (150, 152, 168)

# ---------------- helpers ----------------
TOP = [(0.5, 0.02), (0.46, -0.05), (0.38, -0.105), (0.27, -0.14), (0.12, -0.135), (-0.04, -0.105), (-0.2, -0.07), (-0.33, -0.042)]
BOT = [(-0.33, 0.045), (-0.2, 0.072), (-0.05, 0.095), (0.1, 0.102), (0.25, 0.095), (0.37, 0.078), (0.45, 0.058), (0.49, 0.045)]
DORSAL = [(0.24, -0.135), (0.22, -0.23), (0.18, -0.31), (0.145, -0.29), (0.11, -0.21), (0.03, -0.12)]

def fish(d, cx, cy, L, t, a=255, flip=False, young=False, wig=1.0, col=FISH):
    """Side-view blue sucker centred on (cx, cy), length L. Faces right unless flip."""
    sx = -1 if flip else 1
    ys = 1.25 if young else 1.0
    sw = math.sin(t * 7) * 0.04 * wig
    def P(x, y, tail=False):
        if tail:
            y += sw * (abs(x) - 0.3) * 4
        return (cx + sx * x * L, cy + y * L * ys)
    body = [P(x, y, x < -0.25) for x, y in TOP]
    tail = [P(-0.38, -0.036, True), P(-0.51, -0.15, True), P(-0.45, 0.0, True), P(-0.51, 0.14, True), P(-0.38, 0.04, True)]
    body += tail + [P(x, y, x < -0.25) for x, y in BOT]
    fd = tuple(int(c * 0.7) for c in col)
    d.polygon([P(x, y) for x, y in DORSAL], fill=fd + (a,))
    d.polygon(body, fill=col + (a,))
    # pale belly band
    d.polygon([P(0.42, 0.045), P(0.25, 0.085), P(0.05, 0.09), P(-0.2, 0.062), P(-0.2, 0.04), P(0.05, 0.055), P(0.25, 0.05)], fill=BELLY + (int(a * 0.7),))
    # fins
    d.polygon([P(0.3, 0.07), P(0.2, 0.15), P(0.17, 0.08)], fill=fd + (a,))
    d.polygon([P(0.02, 0.095), P(-0.06, 0.16), P(-0.08, 0.09)], fill=fd + (a,))
    d.polygon([P(-0.18, 0.07), P(-0.26, 0.13), P(-0.27, 0.05)], fill=fd + (a,))
    # gill line, eye, sucker mouth
    gx, gy = P(0.36, -0.07); gx2, gy2 = P(0.34, 0.06)
    d.line([(gx, gy), (gx2, gy2)], fill=fd + (a,), width=max(2, int(L * 0.008)))
    ex, ey = P(0.42, -0.035)
    er = L * (0.026 if young else 0.019)
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(250, 250, 255, a))
    d.ellipse([ex - er * 0.55, ey - er * 0.55, ex + er * 0.55, ey + er * 0.55], fill=INK + (a,))
    mx, my = P(0.455, 0.065)
    mr = L * 0.014
    d.ellipse([mx - mr, my - mr * 0.7, mx + mr, my + mr * 0.7], fill=(40, 30, 60, a))
    return P(0.42, -0.02)  # approx. ear/head point

def river(d, y0, y1, t, a=110):
    d.rectangle([0, y0, W, y1], fill=WATER + (int(a * 0.5),))
    for k in range(4):
        yy = y0 + (y1 - y0) * (k + 0.5) / 4
        pts = [(x, yy + 10 * math.sin(x / 70 + t * 2 + k)) for x in range(0, W + 30, 30)]
        d.line(pts, fill=(170, 220, 255, a), width=4)

def otolith(d, cx, cy, rx, ry, n, a=255, hl=0):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=STONE + (a,))
    for k in range(int(n)):
        f = (k + 1) / (n + 1)
        r1, r2 = rx * f, ry * f
        col = YEL if (hl and k >= n - hl) else (170, 150, 110)
        d.ellipse([cx - r1, cy - r2, cx + r1, cy + r2], outline=col + (a,), width=3)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(120, 100, 70, a), width=5)

def tree_rings(d, cx, cy, R, n, a=255):
    d.ellipse([cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14], fill=WOOD_D + (a,))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=WOOD + (a,))
    for k in range(int(n)):
        r = R * (k + 1) / (n + 1)
        d.ellipse([cx - r, cy - r * 0.94, cx + r, cy + r * 0.94], outline=WOOD_D + (a,), width=3)

def dam(d, x, y0, y1, w, a=255):
    d.polygon([(x - w * 0.3, y0), (x + w * 0.3, y0), (x + w * 0.5, y1), (x - w * 0.5, y1)], fill=CONC + (a,))
    for k in range(1, 5):
        yy = y0 + (y1 - y0) * k / 5
        d.line([(x - w * (0.3 + 0.2 * k / 5), yy), (x + w * (0.3 + 0.2 * k / 5), yy)], fill=(120, 122, 138, a), width=3)
    d.rectangle([x - w * 0.36, y0 - 18, x + w * 0.36, y0], fill=(120, 122, 138, a))

def big_text(d, s, y, size, a=255, col=YEL, cx=W / 2):
    f = font(FONT_B, size)
    x = cx - f.getlength(s) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def check(d, cx, cy, s, a=255, col=GREEN):
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=col + (a,))
    d.line([(cx - s * 0.45, cy + s * 0.02), (cx - s * 0.1, cy + s * 0.38), (cx + s * 0.5, cy - s * 0.35)], fill=(255, 255, 255, a), width=max(4, int(s * 0.18)), joint="curve")

def cross(d, cx, cy, s, a=255):
    for sgn in (1, -1):
        d.line([(cx - s, cy - s * sgn), (cx + s, cy + s * sgn)], fill=RED + (a,), width=max(6, int(s * 0.22)))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_RIVER.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t, alpha=60)
    caption(d, "This fish hatched in the *1800s...*", 300, 0.0, t, size=92)
    river(d, 820, 1290, t)
    px = -500 + ease((t + 0.2) / 2.0) * 1040
    fish(d, px, 1060 + 18 * math.sin(t * 2.2), 640, t)
    # calendar tag
    pa = back((t - 0.9) / 0.4)
    if pa > 0:
        s = max(0.2, pa)
        d.rounded_rectangle([760 - 130 * s, 620 - 70 * s, 760 + 130 * s, 620 + 70 * s], radius=int(24 * s), fill=WHITE + (int(255 * clamp(pa)),))
        d.rectangle([760 - 130 * s, 620 - 70 * s, 760 + 130 * s, 620 - 30 * s], fill=RED + (int(255 * clamp(pa)),))
        f = font(FONT_B, max(8, int(64 * s)))
        d.text((760 - f.getlength("18__") / 2, 620 - 34 * s), "18__", font=f, fill=INK + (int(255 * clamp(pa)),))
    if t > c["swim"]:
        caption(d, "...and it's *still swimming!*", 1380, c["swim"], t, size=78)
    return im

def s_meet(t):
    c = T["meet"]
    im = BG_RIVER.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t, alpha=50)
    caption(d, "Meet the *blue sucker*", 300, 0.0, t, size=92)
    river(d, 760, 1240, t)
    fish(d, 540, 990 + 14 * math.sin(t * 2.2), 760, t + 3)
    if t > 0.4:
        p = ease((t - 0.4) / 0.4)
        f = font(FONT_M, 40)
        s = "Cycleptus elongatus"
        d.text((540 - f.getlength(s) / 2, 520), s, font=f, fill=(190, 205, 240, int(255 * p)))
    if t > c["river"]:
        caption(d, "from Montana's *Missouri River*", 1350, c["river"], t, size=70)
    return im

def s_thought(t):
    c = T["thought"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists thought it lived about...", 300, 0.0, t, size=72)
    fish(d, 540, 760, 520, t + 5)
    if t > c["forty"]:
        p = back((t - c["forty"]) / 0.4)
        big_text(d, "40 YEARS", 950, int(150 * max(0.2, p)), a=int(255 * clamp(p)))
        # lifespan bar
        g = ease((t - c["forty"]) / 0.6)
        d.rounded_rectangle([140, 1250, 940, 1300], radius=25, fill=(255, 255, 255, 40))
        d.rounded_rectangle([140, 1250, 140 + 800 * 0.3 * g, 1300], radius=25, fill=(110, 220, 255, 255))
        f = font(FONT_M, 36)
        d.text((140, 1320), "0", font=f, fill=WHITE + (200,))
        d.text((140 + 240 - f.getlength("40") / 2, 1320), "40", font=f, fill=WHITE + (int(220 * g),))
    return im

def s_ears(t):
    c = T["ears"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < c["ears"]:
        caption(d, "Then researchers at the", 300, 0.0, t, size=64, fnt=FONT_M)
        if t > c["umd"]:
            caption(d, "*University of Minnesota Duluth*", 390, c["umd"], t, size=78, maxw=900)
        # microscope-ish lab scene: fish on a tray
        pa = ease(t / 0.4) * clamp((c["ears"] - t) / 0.25)
        d.rounded_rectangle([170, 1020, 910, 1100], radius=30, fill=(200, 210, 230, int(255 * pa)))
        fish(d, 540, 960, 600, 0, a=int(255 * pa), wig=0)
        return im
    caption(d, "looked *inside its ears!*", 300, c["ears"], t, size=86)
    # zoom: head on the left, magnifier on the right
    pa = ease((t - c["ears"]) / 0.4)
    fish(d, 1000, 880, 1200, 0, a=255, wig=0, flip=True)
    hx, hy = 1000 - 0.36 * 1200, 880 - 0.01 * 1200
    zx, zy, zr = 380, 1310, 170 * pa
    if zr > 4:
        d.line([(hx, hy), (zx + zr * 0.5, zy - zr * 0.85)], fill=(255, 255, 255, int(170 * pa)), width=5)
        d.ellipse([zx - zr, zy - zr, zx + zr, zy + zr], fill=(30, 26, 60, 255), outline=YEL + (255,), width=10)
        otolith(d, zx, zy, zr * 0.55, zr * 0.38, 6, a=int(255 * pa))
        d.line([(zx + zr * 0.72, zy + zr * 0.72), (zx + zr * 1.05, zy + zr * 1.05)], fill=YEL + (255,), width=22)
        f = font(FONT_B, 42)
        d.text((zx + zr + 40, zy - 24), "ear stone", font=f, fill=YEL + (int(255 * pa),))
    d.ellipse([hx - 26, hy - 26, hx + 26, hy + 26], outline=YEL + (int(255 * pa),), width=6)
    return im

def s_stones(t):
    c = T["stones"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Fish have tiny *ear stones*", 300, 0.0, t, size=70)
    if t > c["layer"]:
        caption(d, "that grow a new *layer every year*", 420, c["layer"], t, size=56, fnt=FONT_M)
    # otolith grows rings
    tree_on = t > c["tree"] - 0.1
    cx = 540 - 230 * ease((t - c["tree"] + 0.1) / 0.5) if tree_on else 540
    n = 2 + int(12 * clamp((t - c["layer"] + 0.2) / 1.4))
    s = ease(t / 0.4) * (1 - 0.25 * ease((t - c["tree"] + 0.1) / 0.5) if tree_on else 1)
    otolith(d, cx, 930, 300 * s, 210 * s, n, hl=1 if t > c["layer"] else 0)
    if t > c["layer"]:
        f = font(FONT_B, 44)
        lab = f"{n} layers"
        d.text((cx - f.getlength(lab) / 2, 930 + 210 * s + 30), lab, font=f, fill=YEL + (255,))
    if tree_on:
        p = back((t - c["tree"]) / 0.45)
        if p > 0:
            tree_rings(d, 800, 930, 170 * max(0.2, p), 9, a=int(255 * clamp(p)))
            caption(d, "...like *tree rings!*", 1330, c["tree"], t, size=74)
            f = font(FONT_B, 70)
            d.text((540 + 115 - f.getlength("=") / 2 - 40, 880), "=", font=f, fill=WHITE + (int(255 * clamp(p)),))
    return im

def s_count(t):
    c = T["count"]
    im = BG_RIVER.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t, alpha=50)
    if t < c["oldest"]:
        caption(d, "Count the layers...", 300, c["count"], t, size=84)
    else:
        caption(d, "The *oldest* fish was about", 300, c["oldest"], t, size=76)
    # ticking counter
    g = clamp((t - c["count"]) / (c["num"] - c["count"]))
    g = g ** 1.6
    val = int(round(130 * g))
    fin = t >= c["num"]
    if fin:
        val = 130
        p = back((t - c["num"]) / 0.4)
        sz = int(250 * (1 + 0.12 * (1 - clamp(p))))
    else:
        sz = 230
    big_text(d, str(val), 560, sz, col=YEL if fin else WHITE)
    if fin:
        caption(d, "*YEARS OLD!*", 860, c["num"], t, size=96)
    # lifespan bar: old estimate vs new
    bx0, bx1 = 120, 960
    d.rounded_rectangle([bx0, 1130, bx1, 1190], radius=30, fill=(255, 255, 255, 40))
    d.rounded_rectangle([bx0, 1130, bx0 + (bx1 - bx0) * val / 130, 1190], radius=30, fill=YEL + (255,))
    x40 = bx0 + (bx1 - bx0) * 40 / 130
    d.line([(x40, 1110), (x40, 1210)], fill=(110, 220, 255, 255), width=6)
    f = font(FONT_M, 34)
    d.text((x40 - f.getlength("old guess: 40") / 2, 1220), "old guess: 40", font=f, fill=(150, 225, 255, 255))
    if fin:
        fish(d, 560, 1400, 420, t, a=int(255 * clamp(p)))
    return im

def s_bomb(t):
    c = T["bomb"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "A *carbon signal* from", 300, 0.0, t, size=80)
    if t > c["nuclear"]:
        caption(d, "1950s *nuclear bomb tests*", 410, c["nuclear"], t, size=66, fnt=FONT_B)
    # graph: radiocarbon in the air over time, with the bomb spike
    gx0, gx1, gy0, gy1 = 140, 940, 1300, 720
    pa = ease(t / 0.4)
    d.line([(gx0, gy0), (gx1, gy0)], fill=(255, 255, 255, int(170 * pa)), width=5)
    d.line([(gx0, gy0), (gx0, gy1)], fill=(255, 255, 255, int(170 * pa)), width=5)
    f = font(FONT_M, 34)
    for yr, fx in [("1900", 0.05), ("1950", 0.42), ("2000", 0.8)]:
        x = gx0 + (gx1 - gx0) * fx
        d.text((x - f.getlength(yr) / 2, gy0 + 14), yr, font=f, fill=WHITE + (int(200 * pa),))
    d.text((gx0 + 16, gy1 - 10), "carbon-14 in the air", font=f, fill=(190, 200, 240, int(220 * pa)))
    def curve(u):
        yr = 1890 + 125 * u
        base = 0.08
        if yr < 1955: v = base
        elif yr < 1964: v = base + 0.8 * (yr - 1955) / 9
        else: v = base + 0.8 * math.exp(-(yr - 1964) / 16)
        return gx0 + (gx1 - gx0) * u, gy0 - 20 - (gy0 - gy1 - 80) * v
    prog = clamp((t - 0.3) / 1.6)
    pts = [curve(u / 100) for u in range(int(100 * prog) + 1)]
    if len(pts) > 1:
        d.line(pts, fill=YEL + (255,), width=10, joint="curve")
    if t > c["nuclear"] + 0.3:
        p = back((t - c["nuclear"] - 0.3) / 0.4)
        px, py = curve((1964 - 1890) / 125)
        d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=RED + (int(255 * clamp(p)),))
        f2 = font(FONT_B, 40)
        d.text((px + 30, py - 16), "bomb spike", font=f2, fill=RED + (int(255 * clamp(p)),))
    if t > c["confirmed"]:
        p = back((t - c["confirmed"]) / 0.4)
        check(d, 540, 1470 - 40, 70 * max(0.2, p), a=int(255 * clamp(p)))
        caption(d, "*confirmed* the ages", 1330 + 180, c["confirmed"], t, size=56)
    return im

def s_catch(t):
    c = T["catch"]
    im = BG_RIVER.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t, alpha=40)
    if t < c["thirty"]:
        p = back(t / 0.35)
        big_text(d, "But there's a catch...", 300, int(84 * max(0.2, p)), a=int(255 * clamp(p)), col=WHITE)
    elif t < c["dams"]:
        caption(d, "In *30 years,* almost *no young* blue suckers have shown up", 300, c["thirty"], t, size=70)
    else:
        caption(d, "*Dams* may be to blame", 300, c["dams"], t, size=86)
    river(d, 820, 1300, t)
    # a school of big old fish, no little ones
    olds = [(300, 930, 330), (700, 1010, 360), (360, 1170, 300), (800, 1190, 280)]
    da = ease((t - c["dams"]) / 0.5)
    for i, (x, y, L) in enumerate(olds):
        xx = x - 60 * da * (1 if x > 540 else 0) - 140 * da * (0 if x > 540 else 1)
        fish(d, xx, y + 10 * math.sin(t * 2 + i), L, t + i, col=(96, 116, 160))
    if t > c["young"] and t < c["dams"] + 0.3:
        p = back((t - c["young"]) / 0.4) * clamp((c["dams"] + 0.3 - t) / 0.3)
        al = int(255 * clamp(p))
        # ghost of a baby fish with a red X
        bx, by = 560, 1450
        fish(d, bx, by, 150 * max(0.3, clamp(p)), t, a=int(al * 0.45), young=True, col=(200, 210, 240))
        cross(d, bx, by, 70 * max(0.3, clamp(p)), a=al)
    if t > c["dams"]:
        p = ease((t - c["dams"]) / 0.4)
        dam(d, 920, 760 + 600 * (1 - p), 1320, 200, a=int(255 * p))
        # stuck arrows at the dam
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Blue suckers can live about *130 years*", 290, 0.05, t, size=72)
    fish(d, 540, 870 + 12 * math.sin(t * 2.4), 560, t)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Lackmann et al., Communications Biology (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "thought": s_thought, "ears": s_ears, "stones": s_stones,
         "count": s_count, "bomb": s_bomb, "catch": s_catch, "end": s_end}
ORDER = ["hook", "meet", "thought", "ears", "stones", "count", "bomb", "catch", "end"]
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
            frame(ts).save(f"bsstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
