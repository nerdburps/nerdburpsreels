"""12.11.26 AtomBlackHole reel: an atom-sized primordial black hole could destroy a star
(Gottlieb, Cantiello, Norton, Van Tilburg & Kleban, The Astrophysical Journal 2026; MIT, Flatiron, NYU, Stanford).

Reusable drawings: starfield(), star() (glowing sun-like star with optional cut-away core and spin streaks),
black_hole() (dark dot with a glowing ring), spiral_path(), asteroid(), balance() (scale with two pans),
accretion_disk(), jets(), explosion(), telescope(), big_text(), yel_pill().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw, ImageFilter
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_atomblackhole_timing.json")))

BG_SPACE = grad((12, 12, 40), (40, 22, 78))
SUN = (255, 170, 60)
SUN_L = (255, 220, 120)
SUN_D = (230, 110, 40)
CORE = (255, 250, 210)
CYAN = (110, 220, 255)
PURP = (190, 120, 255)
RED = (255, 107, 107)
ROCK = (140, 120, 110)
ROCK_D = (95, 80, 75)

rnd = random.Random(11)
STARS = [(rnd.uniform(0, W), rnd.uniform(220, 1700), rnd.uniform(1.5, 4.5), rnd.uniform(0, 6.28)) for _ in range(110)]

# ---------------- helpers ----------------
def starfield(d, t, a=255):
    for x, y, r, ph in STARS:
        tw = 0.55 + 0.45 * math.sin(t * 2.2 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(a * tw * 0.8)))

def glow(im, cx, cy, r, col, strength=0.6):
    """Soft additive-looking glow under everything else."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for k in range(10, 0, -1):
        rr = r * (1 + k * 0.09)
        gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (int(255 * strength * 0.08),))
    im.alpha_composite(g) if im.mode == "RGBA" else im.paste(g, (0, 0), g)

def star(d, cx, cy, r, t, a=255, cut=False, spin=0.0, shrink=0.0):
    for k in range(5, 0, -1):
        rr = r * (1 + 0.07 * k)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=SUN + (int(a * 0.07),))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SUN + (a,))
    d.ellipse([cx - r * 0.8, cy - r * 0.85, cx + r * 0.7, cy + r * 0.6], fill=SUN_L + (int(a * 0.55),))
    # granules
    rg = random.Random(5)
    for _ in range(18):
        ang, rad = rg.uniform(0, 6.28) + spin, rg.uniform(0.1, 0.85) * r
        px, py = cx + rad * math.cos(ang), cy + rad * math.sin(ang) * 0.95
        s = rg.uniform(0.05, 0.11) * r
        d.ellipse([px - s, py - s, px + s, py + s], fill=SUN_D + (int(a * 0.45),))
    if cut:
        # cut-away wedge showing layers to the core
        d.pieslice([cx - r, cy - r, cx + r, cy + r], -60, 30, fill=(200, 80, 40, a))
        d.pieslice([cx - r * 0.66, cy - r * 0.66, cx + r * 0.66, cy + r * 0.66], -60, 30, fill=(255, 150, 70, a))
        d.pieslice([cx - r * 0.33, cy - r * 0.33, cx + r * 0.33, cy + r * 0.33], -60, 30, fill=CORE + (a,))
    if spin:
        for k in range(4):
            ang0 = math.degrees(spin * 3) + k * 90
            d.arc([cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12], ang0, ang0 + 40, fill=WHITE + (int(a * 0.7),), width=8)

def black_hole(d, cx, cy, r, t, a=255, ring=True):
    if ring:
        for k in range(3):
            rr = r * (1.5 + 0.35 * k + 0.08 * math.sin(t * 6 + k))
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=PURP + (int(a * (0.6 - 0.18 * k)),), width=max(2, int(r * 0.18)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(4, 2, 10, a), outline=(255, 200, 120, a), width=max(2, int(r * 0.12)))

def asteroid(d, cx, cy, r, a=255, rot=0.0):
    pts = []
    rg = random.Random(9)
    for k in range(14):
        th = k / 14 * math.tau + rot
        rr = r * rg.uniform(0.78, 1.05)
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.8))
    d.polygon(pts, fill=ROCK + (a,), outline=ROCK_D + (a,))
    for k in range(4):
        px, py, s = cx + rg.uniform(-0.5, 0.5) * r, cy + rg.uniform(-0.4, 0.4) * r, rg.uniform(0.1, 0.2) * r
        d.ellipse([px - s, py - s, px + s, py + s], fill=ROCK_D + (a,))

def balance(d, cx, cy, tilt, a=255):
    """tilt in -1..1 (positive: left pan down)."""
    d.polygon([(cx - 70, cy + 360), (cx + 70, cy + 360), (cx, cy)], fill=(120, 130, 170, a))
    th = 0.2 * tilt
    L = 330
    lx, ly = cx - L * math.cos(th), cy + L * math.sin(th)
    rx, ry = cx + L * math.cos(th), cy - L * math.sin(th)
    d.line([(lx, ly), (rx, ry)], fill=WHITE + (a,), width=12)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=YEL + (a,))
    for px, py in ((lx, ly), (rx, ry)):
        d.line([(px, py), (px - 90, py + 150)], fill=(200, 205, 230, a), width=4)
        d.line([(px, py), (px + 90, py + 150)], fill=(200, 205, 230, a), width=4)
        d.chord([px - 120, py + 110, px + 120, py + 200], 0, 180, fill=(150, 160, 200, a))
    return (lx, ly + 150), (rx, ry + 150)

def spiral_path(d, cx, cy, r0, p, t, a=255):
    """Draws the black hole's shrinking orbit; returns its current position for progress p (0..1)."""
    pts = []
    n = 200
    turns = 4.5
    for k in range(int(n * p) + 1):
        q = k / n
        rr = r0 * (1 - q) ** 0.9
        th = q * turns * math.tau
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.55))
    if len(pts) > 1:
        d.line(pts, fill=(255, 255, 255, int(a * 0.55)), width=4)
    return pts[-1]

def accretion_disk(d, cx, cy, rx, t, a=255):
    for k in range(6, 0, -1):
        w = rx * k / 6
        col = (255, int(140 + 18 * k), int(60 + 20 * k))
        d.ellipse([cx - w, cy - w * 0.22, cx + w, cy + w * 0.22], outline=col + (int(a * 0.85),), width=10)
    # moving hot spots
    for k in range(5):
        th = t * 5 + k * 1.26
        d.ellipse([cx + rx * 0.7 * math.cos(th) - 10, cy + rx * 0.15 * math.sin(th) - 6, cx + rx * 0.7 * math.cos(th) + 10, cy + rx * 0.15 * math.sin(th) + 6], fill=WHITE + (a,))

def jets(d, cx, cy, length, t, a=255, width=60):
    for sgn in (-1, 1):
        tip = cy + sgn * length
        d.polygon([(cx - width / 2, cy), (cx + width / 2, cy), (cx + width * 0.15, tip), (cx - width * 0.15, tip)], fill=CYAN + (int(a * 0.75),))
        d.polygon([(cx - width / 5, cy), (cx + width / 5, cy), (cx, tip)], fill=WHITE + (a,))
        # knots
        for k in range(5):
            ph = (t * 1.8 + k / 5) % 1
            y = cy + sgn * length * ph
            s = width * 0.25 * (1 - ph * 0.5)
            d.ellipse([cx - s, y - s, cx + s, y + s], fill=WHITE + (int(a * (1 - ph)),))

def explosion(d, cx, cy, p, a=255):
    if p <= 0:
        return
    rg = random.Random(21)
    R = 120 + 620 * ease(p)
    al = int(a * clamp(1.2 - p))
    for k in range(3):
        rr = R * (1 - 0.22 * k)
        col = [(255, 120, 60), (255, 200, 90), (255, 250, 220)][k]
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (int(al * (0.35 + 0.2 * k)),))
    for k in range(26):
        th = rg.uniform(0, math.tau)
        r1, r2 = R * rg.uniform(0.6, 0.9), R * rg.uniform(1.0, 1.3)
        d.line([(cx + r1 * math.cos(th), cy + r1 * math.sin(th)), (cx + r2 * math.cos(th), cy + r2 * math.sin(th))], fill=YEL + (al,), width=8)

def telescope(d, x, y, s, a=255):
    """Telescope base at (x, y), tube pointing up-right."""
    d.line([(x, y), (x - s * 0.4, y + s * 0.8)], fill=WHITE + (a,), width=10)
    d.line([(x, y), (x + s * 0.4, y + s * 0.8)], fill=WHITE + (a,), width=10)
    d.line([(x, y), (x, y + s * 0.8)], fill=WHITE + (a,), width=10)
    th = math.radians(-35)
    ux, uy = math.cos(th), math.sin(th)
    px, py = -uy, ux
    L, w0, w1 = s * 1.3, s * 0.16, s * 0.24
    a0 = (x - ux * L * 0.3, y - uy * L * 0.3)
    a1 = (x + ux * L * 0.7, y + uy * L * 0.7)
    d.polygon([(a0[0] + px * w0, a0[1] + py * w0), (a1[0] + px * w1, a1[1] + py * w1), (a1[0] - px * w1, a1[1] - py * w1), (a0[0] - px * w0, a0[1] - py * w0)], fill=(120, 130, 180, a), outline=WHITE + (a,))
    d.line([(a1[0] + px * w1, a1[1] + py * w1), (a1[0] - px * w1, a1[1] - py * w1)], fill=YEL + (a,), width=10)

def big_text(d, s, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    x = (W - f.getlength(s)) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def label(d, s, x, y, size=44, col=WHITE, a=255, center=True):
    f = font(FONT_B, size)
    xx = x - f.getlength(s) / 2 if center else x
    d.text((xx + 3, y + 4), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((xx, y), s, font=f, fill=col + (a,))

def new(t, bg=None):
    im = (bg or BG_SPACE).copy()
    d = ImageDraw.Draw(im, "RGBA")
    starfield(d, t)
    return im, d

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im, d = new(t)
    caption(d, "A black hole the size of an *ATOM...*", 290, 0.05, t, size=82)
    star(d, 540, 1060, 300, t, spin=t * 0.15)
    # tiny black hole drifting in, then zoom ring around it
    bx = 120 + 260 * ease(t / 2.2)
    by = 1420 - 140 * ease(t / 2.2)
    black_hole(d, bx, by, 9, t)
    pz = ease((t - 0.8) / 0.5)
    if pz > 0 and t < c["star"]:
        d.ellipse([bx - 60, by - 60, bx + 60, by + 60], outline=YEL + (int(255 * pz),), width=6)
        label(d, "this big", bx + 40, by + 70, 40, YEL, int(255 * pz), center=False)
    if t > c["star"]:
        pp = back((t - c["star"]) / 0.4)
        big_text(d, "could destroy a STAR!", 560, int(84 * max(0.2, pp)), a=int(255 * clamp(pp)))
    return im

def s_bigbang(t):
    c = T["bigbang"]
    im, d = new(t)
    caption(d, "Tiny black holes may have formed", 290, 0.0, t, size=66, maxw=1010)
    caption(d, "right after the *Big Bang*", 480, c["bang"], t, size=70)
    pb = clamp((t - c["bang"]) / 2.5)
    cx, cy = 540, 1000
    if pb > 0:
        R = 40 + 420 * ease(pb)
        for k in range(4):
            rr = R * (1 - 0.2 * k)
            col = [(140, 60, 200), (220, 90, 140), (255, 170, 80), (255, 245, 200)][k]
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (int(200 * (1 - pb * 0.6)),))
        rg = random.Random(3)
        for k in range(14):
            th, sp = rg.uniform(0, math.tau), rg.uniform(0.5, 1.0)
            r = 60 + 500 * sp * ease(pb)
            black_hole(d, cx + r * math.cos(th), cy + r * math.sin(th) * 0.9, 9, t + k, a=int(255 * clamp(pb * 3)))
    else:
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=WHITE + (255,))
    return im

def s_asteroid(t):
    c = T["asteroid"]
    im, d = new(t)
    caption(d, "Each could weigh as much as an *asteroid*", 290, 0.0, t, size=72)
    tilt = 0.0 if t < 1.0 else ease((t - 1.0) / 0.8) * 0.0
    lp, rp = balance(d, 540, 900, tilt)
    pa = back((t - 0.3) / 0.5)
    if pa > 0:
        black_hole(d, lp[0], lp[1] + 20, 10, t, a=int(255 * clamp(pa)))
        label(d, "black hole", lp[0], lp[1] + 90, 42, WHITE, int(255 * clamp(pa)))
        asteroid(d, rp[0], rp[1] - 20 * max(0.2, pa), 120 * max(0.2, pa), a=int(255 * clamp(pa)), rot=t * 0.3)
        label(d, "asteroid", rp[0], rp[1] + 90, 42, WHITE, int(255 * clamp(pa)))
    if t > c["eq"]:
        pe = back((t - c["eq"]) / 0.4)
        big_text(d, "=", 560, int(150 * max(0.2, pe)), a=int(255 * clamp(pe)))
        caption(d, "about a *millionth* of Earth's mass", 1400, c["eq"] + 0.3, t, size=54, fnt=FONT_M)
    return im

def s_capture(t):
    c = T["capture"]
    im, d = new(t)
    caption(d, "*MIT* physicists simulated a sun-like star", 290, 0.0, t, size=66)
    star(d, 540, 1000, 220, t, spin=t * 0.15)
    # black hole flies by and gets caught into orbit
    if t < c["caught"]:
        q = clamp(t / c["caught"])
        bx = -60 + 820 * q
        by = 1500 - 420 * q
    else:
        th = (t - c["caught"]) * 2.2 + math.pi * 0.9
        bx, by = 540 + 380 * math.cos(th), 1000 + 200 * math.sin(th)
        d.ellipse([540 - 380, 1000 - 200, 540 + 380, 1000 + 200], outline=(255, 255, 255, 70), width=3)
    black_hole(d, bx, by, 14, t)
    if t > c["caught"]:
        caption(d, "...that *captures* one", 1340, c["caught"], t, size=72)
    return im

def s_sink(t):
    c = T["sink"]
    im, d = new(t)
    caption(d, "It slowly sinks to the *core*", 290, 0.0, t, size=74)
    cx, cy = 540, 960
    star(d, cx, cy, 380, t, cut=True)
    p = clamp(t / (DUR["sink"] - 0.3))
    pos = spiral_path(d, cx, cy, 360, p, t)
    black_hole(d, pos[0], pos[1], 13, t)
    if t > c["years"]:
        pp = back((t - c["years"]) / 0.4)
        big_text(d, "1,000s to 1,000,000s", 1390, int(72 * max(0.2, pp)), a=int(255 * clamp(pp)))
        caption(d, "of years", 1480, c["years"] + 0.3, t, size=56, fnt=FONT_M)
    return im

def s_eat(t):
    c = T["eat"]
    im, d = new(t)
    caption(d, "Within *several million years*", 290, 0.0, t, size=72)
    cx, cy = 540, 950
    star(d, cx, cy, 330, t, spin=t * 0.15)
    # 1% wedge being eaten
    pe = clamp((t - c["one"]) / 1.4)
    if pe > 0:
        d.pieslice([cx - 330, cy - 330, cx + 330, cy + 330], -90, -90 + 3.6 * pe, fill=(10, 8, 30, 255))
    # swirling matter into the hole at the center
    for k in range(10):
        ph = (t * 0.9 + k / 10) % 1
        r = 300 * (1 - ph)
        th = k * 0.63 + ph * 5
        d.ellipse([cx + r * math.cos(th) - 7, cy + r * math.sin(th) - 7, cx + r * math.cos(th) + 7, cy + r * math.sin(th) + 7], fill=WHITE + (int(200 * ph),))
    black_hole(d, cx, cy, 14 + 10 * pe, t)
    if t > c["one"]:
        pp = back((t - c["one"]) / 0.4)
        caption(d, "it swallows about", 1340, c["one"], t, size=58, fnt=FONT_M)
        big_text(d, "1% OF THE STAR", 1420, int(84 * max(0.2, pp)), a=int(255 * clamp(pp)))
    return im

def s_jets(t):
    c = T["jets"]
    im, d = new(t)
    cx, cy = 540, 960
    pj = clamp((t - c["jets"]) / 0.6)
    px = clamp((t - c["boom"]) / 1.4)
    if px < 0.55:
        sa = int(255 * clamp(1 - px * 2))
        star(d, cx, cy, 300, t, a=sa, spin=t * 2.5)
        accretion_disk(d, cx, cy, 110, t, a=sa)
        black_hole(d, cx, cy, 20, t, a=sa, ring=False)
    if pj > 0:
        jets(d, cx, cy, 160 + 300 * ease(pj), t, a=int(255 * clamp(1 - px)))
    explosion(d, cx, cy, px)
    caption(d, "If the star *spins* fast enough...", 290, 0.0, t, size=70)
    if t > c["jets"]:
        label(d, "JETS!", 800, 560, 64, CYAN, int(255 * pj))
    if t > c["boom"]:
        pp = back((t - c["boom"]) / 0.4)
        big_text(d, "BOOM!", 1260, int(130 * max(0.2, pp)), a=int(255 * clamp(pp)))
        caption(d, "in a *few dozen seconds*", 1430, c["boom"] + 0.35, t, size=64)
    return im

def s_flash(t):
    c = T["flash"]
    im, d = new(t)
    caption(d, "Astronomers now know what *flash* to look for", 290, 0.0, t, size=68)
    fx, fy = 760, 820
    pulse = 0.5 + 0.5 * math.sin(t * 7)
    for k in range(4):
        rr = 50 + 50 * k + 18 * pulse
        d.ellipse([fx - rr, fy - rr, fx + rr, fy + rr], fill=(180, 220, 255, int(70 - 14 * k)))
    d.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=WHITE + (255,))
    for k in range(8):
        th = k / 8 * math.tau + t * 0.4
        d.line([(fx + 60 * math.cos(th), fy + 60 * math.sin(th)), (fx + (140 + 30 * pulse) * math.cos(th), fy + (140 + 30 * pulse) * math.sin(th))], fill=WHITE + (200,), width=6)
    telescope(d, 300, 1180, 260)
    for i, (s, col) in enumerate([("X-rays", PURP), ("gamma rays", RED), ("visible light", YEL), ("radio", CYAN)]):
        pa = ease((t - 0.6 - 0.35 * i) / 0.3)
        if pa > 0:
            label(d, s, 760, 1060 + i * 90, 52, col, int(255 * pa))
    return im

def s_end(t):
    c = T["end"]
    im, d = new(t, BG_END)
    caption(d, "Tiny black hole, *big* trouble", 300, 0.05, t, size=70)
    star(d, 540, 800, 170, t, spin=t * 0.2)
    th = t * 2
    black_hole(d, 540 + 240 * math.cos(th), 800 + 90 * math.sin(th), 12, t)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Gottlieb et al., The Astrophysical Journal (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=940)
    return im

FUNCS = {"hook": s_hook, "bigbang": s_bigbang, "asteroid": s_asteroid, "capture": s_capture, "sink": s_sink,
         "eat": s_eat, "jets": s_jets, "flash": s_flash, "end": s_end}
ORDER = ["hook", "bigbang", "asteroid", "capture", "sink", "eat", "jets", "flash", "end"]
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
            frame(ts).save(f"abstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
