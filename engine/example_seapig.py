"""12.09.26 SeaPig reel: a new bacterium dominates the body wall of deep-sea sea pigs
(Yoshida ... Yoshizawa, ISME Host Microbe 2026, University of Tokyo).

Reusable drawings: sea_pig() (Scotoplanes sea cucumber with walking tube feet and back papillae, no eyes),
seafloor(), marine_snow(), microbe() (blob bacterium), dna_ring() (circular genome), battery(), qmarks(),
big_text(), cross().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots, bubbles)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_seapig_timing.json")))

BG_DEEP = grad((10, 22, 58), (22, 14, 52))
PIG = (238, 160, 190)
PIG_D = (196, 112, 150)
PIG_L = (255, 210, 225)
SAND = (70, 62, 96)
GREEN = (120, 220, 140)
RED = (255, 107, 107)
CYAN = (110, 220, 255)

random.seed(9)
SNOW = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 5), random.uniform(20, 60)) for _ in range(70)]

# ---------------- helpers ----------------
def marine_snow(d, t, a=120):
    for x, y, r, sp in SNOW:
        yy = (y + t * sp) % H
        xx = x + 8 * math.sin(t + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(220, 230, 255, a))

def seafloor(d, y, a=255):
    pts = [(x, y + 14 * math.sin(x / 140) + 6 * math.sin(x / 47)) for x in range(0, W + 40, 40)]
    d.polygon(pts + [(W, H), (0, H)], fill=SAND + (a,))
    d.line(pts, fill=(110, 100, 140, a), width=5)

def sea_pig(d, cx, cy, L, t, a=255, walk=1.0, col=PIG, flip=False, cut=False):
    """Side-view sea pig centred on body (cx, cy), length L, facing right unless flip. Returns body box."""
    sx = -1 if flip else 1
    dark = tuple(int(c * 0.82) for c in col)
    hgt = L * 0.42
    # legs (tube feet) underneath: 5 visible, walking cycle
    for k in range(5):
        u = -0.34 + k * 0.17
        ph = t * 6 * walk + k * 1.3
        lx = cx + sx * (u * L + math.sin(ph) * L * 0.025 * walk)
        lift = max(0, math.cos(ph)) * L * 0.03 * walk
        top = cy + hgt * 0.3
        d.rounded_rectangle([lx - L * 0.035, top, lx + L * 0.035, cy + hgt * 0.62 - lift], radius=int(L * 0.035), fill=dark + (a,))
    # back papillae (the "antennae" on top)
    for u, ln, ang in ((0.22, 0.32, -1.25), (0.3, 0.28, -1.05), (0.12, 0.18, -1.45)):
        bx, by = cx + sx * u * L, cy - hgt * 0.4
        wob = math.sin(t * 2.5 + u * 9) * 0.12
        ex = bx + sx * math.cos(ang + wob) * L * ln * 0.6
        ey = by + math.sin(ang + wob) * L * ln
        d.line([(bx, by), (ex, ey)], fill=dark + (a,), width=max(6, int(L * 0.05)))
        r = L * 0.03
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=dark + (a,))
    # body
    box = [cx - L * 0.5, cy - hgt * 0.5, cx + L * 0.5, cy + hgt * 0.5]
    d.rounded_rectangle(box, radius=int(hgt * 0.5), fill=col + (a,))
    d.ellipse([cx - L * 0.32, cy - hgt * 0.42, cx + L * 0.2, cy - hgt * 0.05], fill=PIG_L + (int(a * 0.45),))
    # mouth tentacles at the front, low
    mx, my = cx + sx * L * 0.48, cy + hgt * 0.22
    for k in range(4):
        ang = 0.6 + k * 0.3 + math.sin(t * 4 + k) * 0.15
        d.line([(mx, my), (mx + sx * math.cos(ang) * L * 0.07, my + math.sin(ang) * L * 0.07)], fill=dark + (a,), width=max(3, int(L * 0.02)))
    if cut:
        # cross-section window into the body wall full of microbes
        wx0, wy0, wx1, wy1 = cx - L * 0.2, cy - hgt * 0.3, cx + L * 0.2, cy + hgt * 0.3
        d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=int(hgt * 0.15), fill=(120, 50, 90, a), outline=YEL + (a,), width=6)
    return box

def microbe(d, x, y, r, t, a=255, col=GREEN, face=False):
    wob = 1 + 0.06 * math.sin(t * 5 + x * 0.1)
    d.ellipse([x - r * 1.25 * wob, y - r / wob, x + r * 1.25 * wob, y + r / wob], fill=col + (a,), outline=tuple(int(c * 0.6) for c in col) + (a,), width=max(2, int(r * 0.15)))
    d.ellipse([x - r * 0.6, y - r * 0.55, x - r * 0.05, y - r * 0.15], fill=(255, 255, 255, int(a * 0.45)))
    if face:
        er = r * 0.14
        for dx in (-0.35, 0.35):
            d.ellipse([x + dx * r - er, y - er, x + dx * r + er, y + er], fill=INK + (a,))
        d.arc([x - r * 0.35, y, x + r * 0.35, y + r * 0.5], 20, 160, fill=INK + (a,), width=max(2, int(r * 0.1)))

def dna_ring(d, cx, cy, R, t, a=255, col=CYAN, w=14):
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=col + (a,), width=w)
    n = max(10, int(R / 9))
    for k in range(n):
        ang = k / n * 2 * math.pi + t * 0.4
        x1, y1 = cx + math.cos(ang) * (R - w * 1.6), cy + math.sin(ang) * (R - w * 1.6)
        x2, y2 = cx + math.cos(ang) * (R + w * 0.6), cy + math.sin(ang) * (R + w * 0.6)
        d.line([(x1, y1), (x2, y2)], fill=col + (int(a * 0.6),), width=max(2, w // 3))

def battery(d, cx, cy, s, level, a=255):
    d.rounded_rectangle([cx - s, cy - s * 0.5, cx + s, cy + s * 0.5], radius=int(s * 0.15), outline=WHITE + (a,), width=max(4, int(s * 0.08)))
    d.rectangle([cx + s, cy - s * 0.18, cx + s * 1.15, cy + s * 0.18], fill=WHITE + (a,))
    if level > 0:
        d.rectangle([cx - s * 0.85, cy - s * 0.35, cx - s * 0.85 + s * 1.7 * level, cy + s * 0.35], fill=RED + (a,))

def cross(d, cx, cy, s, a=255):
    for sgn in (1, -1):
        d.line([(cx - s, cy - s * sgn), (cx + s, cy + s * sgn)], fill=RED + (a,), width=max(6, int(s * 0.22)))

def big_text(d, s, y, size, a=255, col=YEL, cx=W / 2):
    f = font(FONT_B, size)
    x = cx - f.getlength(s) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def qmarks(d, t, pts, a=255, size=110):
    f = font(FONT_B, size)
    for i, (x, y) in enumerate(pts):
        p = back((t - i * 0.15) / 0.35)
        if p <= 0: continue
        bob = 12 * math.sin(t * 3 + i)
        ff = font(FONT_B, max(8, int(size * max(0.2, p))))
        d.text((x - ff.getlength("?") / 2, y + bob), "?", font=ff, fill=YEL + (int(a * clamp(p)),))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA"); marine_snow(d, t)
    caption(d, "Something *strange* is living...", 300, 0.0, t, size=88)
    seafloor(d, 1250)
    s = ease(t / 0.5)
    sea_pig(d, 540, 1000, 620 * (0.6 + 0.4 * s), t, a=int(255 * s), walk=0.6)
    # magnifier over the skin with tiny microbes
    if t > 0.8:
        p = back((t - 0.8) / 0.45)
        zx, zy, zr = 700, 880, 120 * max(0.2, p)
        al = int(255 * clamp(p))
        d.ellipse([zx - zr, zy - zr, zx + zr, zy + zr], fill=(120, 50, 90, al), outline=YEL + (al,), width=10)
        for k, (dx, dy) in enumerate([(-0.4, -0.3), (0.3, -0.35), (0.0, 0.1), (-0.35, 0.4), (0.4, 0.35)]):
            microbe(d, zx + dx * zr, zy + dy * zr, zr * 0.16, t + k, a=al)
        d.line([(zx + zr * 0.72, zy + zr * 0.72), (zx + zr * 1.15, zy + zr * 1.15)], fill=YEL + (al,), width=24)
    if t > c["skin"]:
        caption(d, "...under the skin of *sea pigs!*", 1390, c["skin"], t, size=76)
    return im

def s_meet(t):
    c = T["meet"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA"); marine_snow(d, t)
    caption(d, "Sea pigs are", 300, 0.0, t, size=72, fnt=FONT_M)
    if t > c["cuke"]:
        caption(d, "chubby *sea cucumbers*", 395, c["cuke"], t, size=86)
    seafloor(d, 1180)
    x = 250 + t * 95
    sea_pig(d, x, 1010, 560, t, walk=1.0)
    if t > c["walk"]:
        p = ease((t - c["walk"]) / 0.4)
        f = font(FONT_B, 44)
        s = "DEEP-SEA FLOOR"
        d.text((W / 2 - f.getlength(s) / 2, 1300), s, font=f, fill=(200, 190, 240, int(255 * p)))
    if t > c["feet"]:
        p = back((t - c["feet"]) / 0.4)
        al = int(255 * clamp(p))
        fx = x - 0.08 * 560
        d.ellipse([fx - 210, 1080, fx + 210, 1160], outline=YEL + (al,), width=6)
        caption(d, "walking on *tiny tube feet!*", 1400, c["feet"], t, size=66)
    return im

def s_tokyo(t):
    c = T["tokyo"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists at the", 300, 0.0, t, size=64, fnt=FONT_M)
    caption(d, "*University of Tokyo*", 390, 0.2, t, size=88)
    if t > c["eight"]:
        caption(d, "studied *8 sea pigs*", 1330, c["eight"], t, size=80)
    cols = [PIG, PIG, PIG, (190, 170, 240), (190, 170, 240), (190, 170, 240), (255, 190, 140), (255, 190, 140)]
    pos = [(250, 700), (540, 700), (830, 700), (250, 920), (540, 920), (830, 920), (395, 1140), (685, 1140)]
    for i, ((x, y), col) in enumerate(zip(pos, cols)):
        p = back((t - c["eight"] - i * 0.09) / 0.35)
        if p <= 0: continue
        use = col if t > c["three"] else PIG
        sea_pig(d, x, y, 230 * max(0.2, p), t + i, a=int(255 * clamp(p)), walk=0.5, col=use)
    if t > c["three"]:
        caption(d, "from *3 species*", 1440, c["three"], t, size=62, fnt=FONT_B)
    return im

def s_inside(t):
    c = T["inside"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA"); marine_snow(d, t, a=70)
    caption(d, "Inside their *body walls...*", 300, 0.0, t, size=76, maxw=1000)
    if t < c["pct"] - 0.2:
        # sea pig with a cut-away window, zoom bubble of microbes
        sea_pig(d, 540, 800, 640, t, walk=0.3, cut=True)
        p = ease((t - 0.5) / 0.5)
        if p > 0:
            zx, zy, zr = 540, 1180, 210 * p
            d.line([(540, 860), (540, zy - zr)], fill=YEL + (int(220 * p),), width=6)
            d.ellipse([zx - zr, zy - zr, zx + zr, zy + zr], fill=(110, 44, 82, 255), outline=YEL + (255,), width=10)
            rnd = random.Random(3)
            for k in range(16):
                ang, rr = rnd.uniform(0, 6.28), rnd.uniform(0, 0.78)
                mx, my = zx + math.cos(ang) * rr * zr, zy + math.sin(ang) * rr * zr
                col = GREEN if k < 12 or t < c["one"] else (150, 180, 255)
                microbe(d, mx, my, 22 * p, t + k, col=col if t > c["one"] else (170, 200, 190))
        if t > c["one"]:
            caption(d, "*one bacterium* ruled", 1440, c["one"], t, size=70)
        return im
    caption(d, "*one bacterium* made up", 420, c["pct"] - 0.2, t, size=66, fnt=FONT_M)
    # pie chart: >70% of the microbes
    g = ease((t - c["pct"]) / 0.9)
    cx, cy, R = 540, 960, 290
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(150, 180, 255, 200))
    if g > 0:
        d.pieslice([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * 0.72 * g, fill=GREEN + (255,))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=WHITE + (220,), width=6)
    microbe(d, cx - 70, cy - 60, 60, t, face=True)
    pv = back((t - c["pct"] - 0.3) / 0.4)
    if pv > 0:
        big_text(d, "70%+", 1290, int(150 * max(0.2, pv)), a=int(255 * clamp(pv)))
        caption(d, "of all the microbes", 1480, c["pct"] + 0.5, t, size=52, fnt=FONT_M)
    return im

def s_newsp(t):
    c = T["newsp"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "And it's a...", 300, 0.0, t, size=76, fnt=FONT_M)
    microbe(d, 540, 850 + 14 * math.sin(t * 3), 150, t, face=True)
    # sparkles
    for k in range(8):
        ang = k / 8 * 6.28 + t
        r = 250 + 20 * math.sin(t * 6 + k)
        x, y = 540 + math.cos(ang) * r, 850 + math.sin(ang) * r
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=YEL + (200,))
    if t > c["brand"]:
        p = back((t - c["brand"]) / 0.35)
        big_text(d, "NEW SPECIES!", 1110, int(120 * max(0.2, p)), a=int(255 * clamp(p)))
        caption(d, "Abyssoplasma scotoplanesicola", 1300, c["brand"] + 0.3, t, size=46, fnt=FONT_M, col=(200, 205, 240))
    return im

def s_genome(t):
    c = T["genome"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < c["missing"] - 0.1:
        caption(d, "Its *genome* is about", 300, 0.0, t, size=80)
        p = ease(t / 0.5)
        dna_ring(d, 330, 900, 230 * p, t, col=CYAN, w=14)
        f = font(FONT_B, 46)
        d.text((330 - f.getlength("E. coli") / 2, 900 - 28), "E. coli", font=f, fill=CYAN + (int(255 * p),))
        if t > c["seven"]:
            q = back((t - c["seven"]) / 0.4)
            dna_ring(d, 800, 960, 88 * max(0.2, q), t, col=GREEN, w=9)
            microbe(d, 800, 960, 28 * max(0.2, q), t, face=True)
            big_text(d, "7x smaller", 1260, int(118 * max(0.2, q)), a=int(255 * clamp(q)))
            caption(d, "than *E. coli's*", 1420, c["seven"] + 0.5, t, size=62, fnt=FONT_M)
        return im
    caption(d, "and it's *missing genes* for making *energy*", 300, c["missing"] - 0.1, t, size=74)
    p = ease((t - c["missing"]) / 0.4)
    battery(d, 520, 1000, 230, 0.15 * (0.5 + 0.5 * math.sin(t * 6)), a=int(255 * p))
    q = back((t - c["missing"] - 0.5) / 0.4)
    if q > 0:
        cross(d, 520, 1000, 160 * max(0.2, q), a=int(255 * clamp(q)))
    return im

def s_host(t):
    c = T["host"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA"); marine_snow(d, t, a=80)
    caption(d, "So it probably", 300, 0.0, t, size=70, fnt=FONT_M)
    if t > c["lives"]:
        caption(d, "*lives off its host*", 395, c["lives"], t, size=92)
    sea_pig(d, 540, 960, 700, t, walk=0.3)
    # nutrients flowing from the sea pig into the microbes
    mic = [(380, 960), (540, 940), (700, 975)]
    for k, (mx, my) in enumerate(mic):
        microbe(d, mx, my, 36, t + k, face=True)
    for k in range(10):
        ph = (t * 0.9 + k / 10) % 1
        tgt = mic[k % 3]
        sx0, sy0 = 540 + 300 * math.cos(k * 2.1), 960 + 80 * math.sin(k * 1.7)
        x, y = sx0 + (tgt[0] - sx0) * ph, sy0 + (tgt[1] - sy0) * ph
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=YEL + (int(230 * math.sin(ph * math.pi)),))
    f = font(FONT_M, 40)
    s = "food & building blocks from the host"
    al = int(230 * ease((t - c["lives"]) / 0.4))
    d.text((W / 2 - f.getlength(s) / 2, 1290), s, font=f, fill=(220, 215, 250, al))
    return im

def s_mystery(t):
    c = T["mystery"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA"); marine_snow(d, t, a=80)
    caption(d, "What does the *sea pig* get out of it?", 300, 0.0, t, size=78)
    seafloor(d, 1230)
    sea_pig(d, 540, 1060, 560, t, walk=0.4)
    qmarks(d, t - 0.3, [(300, 680), (540, 610), (780, 680)])
    if t > c["nobody"]:
        p = back((t - c["nobody"]) / 0.4)
        big_text(d, "Nobody knows yet!", 1350, int(92 * max(0.2, p)), a=int(255 * clamp(p)), col=WHITE)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A *brand-new bacterium* lives inside sea pigs", 290, 0.05, t, size=68)
    sea_pig(d, 540 + 40 * math.sin(t), 880, 520, t, walk=0.7)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Yoshida et al., ISME Host Microbe (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "tokyo": s_tokyo, "inside": s_inside, "newsp": s_newsp,
         "genome": s_genome, "host": s_host, "mystery": s_mystery, "end": s_end}
ORDER = ["hook", "meet", "tokyo", "inside", "newsp", "genome", "host", "mystery", "end"]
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
            frame(ts).save(f"spstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
