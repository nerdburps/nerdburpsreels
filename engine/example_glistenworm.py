"""11.30.26 Glistenworm reel: a deep-sea mollusc with 'dragon ball' organelles (dracosphera)."""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw, ImageFilter
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots, bubbles)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_glistenworm_timing.json")))

BG_DEEP = grad((10, 24, 58), (30, 20, 60))
MUD_TOP, MUD_BOT = (74, 56, 70), (42, 30, 46)
WORM = (255, 170, 140)
WORM_D = (214, 112, 100)
ORANGE = (255, 150, 40)
GREEN = (150, 235, 120)
CYAN = (127, 212, 255)
RED = (255, 107, 107)

# ---------------- drawing helpers ----------------
def mud(d, y0, t):
    for i in range(0, H - y0, 6):
        k = i / max(1, H - y0)
        c = tuple(int(MUD_TOP[j] * (1 - k) + MUD_BOT[j] * k) for j in range(3))
        d.rectangle([0, y0 + i, W, y0 + i + 6], fill=c + (255,))
    # wavy seafloor line
    pts = [(x, y0 + 10 * math.sin(x / 90 + t * 0.6)) for x in range(0, W + 20, 20)]
    d.line(pts, fill=(140, 110, 120, 255), width=8)
    rnd = random.Random(9)
    for _ in range(70):
        x, y, r = rnd.uniform(0, W), rnd.uniform(y0 + 30, H), rnd.uniform(3, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 95, 110, 120))

def worm_path(cx, cy, length, amp, t, n=48, phase=0.0, angle=0.0):
    pts = []
    for i in range(n):
        s = i / (n - 1)
        x = (s - 0.5) * length
        y = amp * math.sin(s * 2 * math.pi * 1.2 + t * 1.6 + phase)
        ca, sa = math.cos(angle), math.sin(angle)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts

def worm(d, cx, cy, length, thick, t, a=255, angle=0.0, amp=None, sparkle=True, inner=None):
    """Glistening worm-shaped mollusc built from overlapping discs. inner(d, pts, a) draws organs."""
    amp = thick * 0.9 if amp is None else amp
    pts = worm_path(cx, cy, length, amp, t, angle=angle)
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        s = i / (n - 1)
        r = thick * (0.55 + 0.45 * math.sin(math.pi * clamp(s * 1.05)))  # tapered ends
        d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=WORM_D + (a,))
    for i, (x, y) in enumerate(pts):
        s = i / (n - 1)
        r = thick * (0.55 + 0.45 * math.sin(math.pi * clamp(s * 1.05)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=WORM + (a,))
    for i, (x, y) in enumerate(pts):  # highlight stripe
        s = i / (n - 1)
        r = thick * (0.55 + 0.45 * math.sin(math.pi * clamp(s * 1.05)))
        d.ellipse([x - r * 0.45, y - r * 0.7, x + r * 0.15, y - r * 0.3], fill=(255, 225, 205, int(a * 0.8)))
    if inner:
        inner(d, pts, a)
    if sparkle:  # glistening spicules
        rnd = random.Random(int(cx + cy))
        for k in range(22):
            i = rnd.randrange(3, n - 3)
            x, y = pts[i]
            tw = 0.5 + 0.5 * math.sin(t * 5 + k * 1.7)
            s = 4 + 7 * tw
            ox, oy = rnd.uniform(-thick * 0.6, thick * 0.6), rnd.uniform(-thick * 0.6, thick * 0.6)
            col = (255, 255, 255, int(a * (0.35 + 0.65 * tw)))
            d.line([(x + ox - s, y + oy), (x + ox + s, y + oy)], fill=col, width=3)
            d.line([(x + ox, y + oy - s), (x + ox, y + oy + s)], fill=col, width=3)
    # eye-less head end: little mouth dot
    hx, hy = pts[-1]
    d.ellipse([hx + 4, hy - 6, hx + 16, hy + 6], fill=WORM_D + (a,))
    return pts

def rod(d, x, y, ang, L, col, a):
    dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
    d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=col + (a,), width=max(3, int(L * 0.45)))

def dragon_ball(d, cx, cy, r, t, a=255, rings=6, bact=12, ring_prog=1.0, bact_prog=1.0, glow=True, seed=1):
    """Concentric-membrane organelle with rod-shaped bacteria inside."""
    if glow:
        for k in range(5, 0, -1):
            rr = r * (1 + 0.12 * k)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=ORANGE + (int(a * 0.06),))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 196, 70, a))
    nr = int(round(rings * ring_prog))
    for k in range(nr):
        rr = r * (1 - 0.5 * k / rings)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(200, 110, 20, a), width=max(1, int(r / 45)))
    core = r * 0.5
    d.ellipse([cx - core, cy - core, cx + core, cy + core], fill=(255, 236, 170, a))
    rnd = random.Random(seed)
    nb = int(round(bact * bact_prog))
    for i in range(nb):
        rr = core * math.sqrt(rnd.uniform(0, 0.8))
        th = rnd.uniform(0, math.tau) + 0.15 * math.sin(t * 1.5 + i)
        rod(d, cx + rr * math.cos(th), cy + rr * math.sin(th), rnd.uniform(0, math.pi) + 0.3 * math.sin(t + i),
            max(6, core * 0.22), (70, 170, 70), a)
    # shine
    d.ellipse([cx - r * 0.55, cy - r * 0.6, cx - r * 0.2, cy - r * 0.3], fill=(255, 255, 255, int(a * 0.5)))

def cell(d, cx, cy, r, t, a=255):
    pts = []
    for k in range(60):
        th = k / 60 * math.tau
        rr = r * (1 + 0.04 * math.sin(3 * th + t * 1.2) + 0.03 * math.sin(5 * th - t))
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    d.polygon(pts, fill=(120, 200, 230, int(a * 0.18)), outline=(170, 230, 255, int(a * 0.8)))
    d.line(pts + [pts[0]], fill=(170, 230, 255, int(a * 0.8)), width=6)

def oxygen(d, x, y, r, a, crossed=False):
    d.ellipse([x - r, y - r, x + r, y + r], outline=CYAN + (a,), width=5)
    f = font(FONT_B, int(r * 0.9))
    s = "O₂" if False else "O2"
    d.text((x - f.getlength(s) / 2, y - r * 0.62), s, font=f, fill=CYAN + (a,))
    if crossed:
        d.line([(x - r, y + r), (x + r, y - r)], fill=RED + (a,), width=8)

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA")
    bubbles(d, t, n=16, alpha=60)
    mud(d, 900, t)
    # worm buried in the mud with glowing dots inside
    def inner(d, pts, a):
        for i in range(6, len(pts) - 6, 5):
            x, y = pts[i]
            g = 0.6 + 0.4 * math.sin(t * 4 + i)
            rr = 14 + 4 * g
            d.ellipse([x - rr * 1.8, y - rr * 1.8, x + rr * 1.8, y + rr * 1.8], fill=ORANGE + (int(70 * g),))
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 200, 70, 255))
    worm(d, 540, 1230, 760, 52, t, inner=inner if t > c["balls"] - 0.2 else None)
    # depth arrow
    d.line([(110, 920), (110, 1180)], fill=(255, 255, 255, 120), width=5)
    d.polygon([(96, 1170), (124, 1170), (110, 1200)], fill=(255, 255, 255, 120))
    y = caption(d, "Under the *seafloor...*", 300, 0.1, t, size=84)
    caption(d, "an animal hiding tiny *dragon balls* inside its cells", y + 10, c["balls"], t, size=68)
    return im

def s_meet(t):
    c = T["meet"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA")
    bubbles(d, t, n=20, alpha=60)
    p = back(t / 0.6)
    worm(d, 540, 1020, 820 * max(0.3, p), 70, t, angle=-0.12)
    y = caption(d, "Meet the", 290, 0.05, t, size=60, fnt=FONT_M)
    caption(d, "*Divine Dragon Glistenworm*", y, 0.15, t, size=86)
    # label tag
    if t > c["mollusk"]:
        pq = back((t - c["mollusk"]) / 0.45)
        d.rounded_rectangle([170, 1290, 910, 1400], radius=55, fill=(255, 255, 255, int(30 * pq)), outline=YEL + (int(220 * pq),), width=4)
        caption(d, "a *MOLLUSK* (not a worm!)", 1307, c["mollusk"], t, size=56)
        caption(d, "Chaetoderma shenloong", 1440, c["mollusk"] + 0.3, t, size=40, fnt=FONT_M, col=(190, 200, 235))
    return im

def s_mud(t):
    c = T["mud"]
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA")
    mud(d, 640, t)
    gut_a = 1 - ease((t - c["gut"] - 0.4) / 1.0)
    def inner(d, pts, a):
        # gut line that fades away
        if gut_a > 0.02:
            d.line(pts[4:-4], fill=(150, 60, 70, int(255 * gut_a)), width=14)
    worm(d, 540, 1120, 760, 60, t, sparkle=False, inner=inner)
    # oxygen bubbles that get crossed out
    for i, x in enumerate((250, 540, 830)):
        tt = t - 0.4 - i * 0.25
        if tt > 0:
            oxygen(d, x, 820 + 10 * math.sin(t * 2 + i), 58, int(255 * ease(tt / 0.3)), crossed=tt > 0.5)
    y = caption(d, "Buried in mud with", 290, 0.1, t, size=72)
    caption(d, "*almost no oxygen*", y, 0.5, t, size=80)
    if t > c["gut"]:
        caption(d, "Its gut has *nearly vanished*", 1380, c["gut"], t, size=70)
        # dashed outline arrow pointing at the gut
    return im

def s_eat(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "So how does it", 520, 0.05, t, size=88)
    p = back((t - 0.25) / 0.5)
    f = font(FONT_B, int(230 * max(0.1, p)))
    s = "EAT?"
    if p > 0:
        d.text(((W - f.getlength(s)) / 2 + 6, 760 + 8), s, font=f, fill=(0, 0, 0, 120))
        d.text(((W - f.getlength(s)) / 2, 760), s, font=f, fill=YEL + (255,))
    # little fork & knife
    a = int(255 * ease((t - 0.4) / 0.3))
    for sx in (-1, 1):
        x = 540 + sx * 170
        d.rounded_rectangle([x - 10, 1120, x + 10, 1360], radius=8, fill=WHITE + (a,))
        if sx < 0:
            for k in (-22, 0, 22):
                d.rounded_rectangle([x + k - 5, 1080, x + k + 5, 1150], radius=4, fill=WHITE + (a,))
        else:
            d.ellipse([x - 22, 1060, x + 22, 1170], fill=WHITE + (a,))
    return im

def s_zoom(t):
    c = T["zoom"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    z = ease((t - 0.1) / 1.4)
    # magnifier on the worm that grows into a cell
    if z < 1:
        worm(d, 540, 1010, 760, 55, t, a=int(255 * (1 - z)), sparkle=False)
    cr = 110 + 300 * z
    cell(d, 540, 1010, cr, t, a=int(255 * min(1, z * 1.5)))
    if z > 0.6:
        pa = ease((z - 0.6) / 0.4)
        rnd = random.Random(3)
        spots = [(540 - 170, 900), (540 + 150, 880), (540 - 30, 1040), (540 + 200, 1100), (540 - 210, 1130), (540 + 20, 800), (540 - 60, 1240), (540 + 120, 1250)]
        for i, (x, y) in enumerate(spots):
            pi = back((t - 1.2 - i * 0.12) / 0.4)
            if pi > 0:
                dragon_ball(d, x + 6 * math.sin(t + i), y + 6 * math.cos(t * 1.2 + i), 58 * pi, t, a=int(255 * pa), rings=4, bact=6, seed=i)
        d.ellipse([540 - 70, 1030 - 70, 540 - 10, 1030 - 10], fill=(0, 0, 0, 0))
    # magnifier ring outline
    if z < 1:
        d.ellipse([540 - cr - 14, 1010 - cr - 14, 540 + cr + 14, 1010 + cr + 14], outline=WHITE + (int(200 * (1 - z)),), width=10)
    y = caption(d, "Inside its cells:", 290, 0.1, t, size=70, fnt=FONT_M)
    caption(d, "newly discovered *dracosphera*", y, 0.5, t, size=76)
    if t > c["latin"]:
        p = back((t - c["latin"]) / 0.45)
        d.rounded_rectangle([140, 1430, 940, 1550], radius=60, fill=YEL + (int(255 * clamp(p)),))
        f = font(FONT_B, 60)
        s = "Latin for \"dragon ball\""
        d.text(((W - f.getlength(s)) / 2, 1451), s, font=f, fill=INK + (int(255 * clamp(p)),))
    return im

def s_layers(t):
    c = T["layers"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    ring_p = ease((t - 0.3) / 2.2)
    bact_p = ease((t - c["bact"]) / 1.4)
    dragon_ball(d, 540, 1000, 330, t, rings=22, bact=60, ring_prog=ring_p, bact_prog=bact_p, seed=7)
    # counter of layers
    n = int(round(20 * ring_p))
    caption(d, "Wrapped in", 290, 0.1, t, size=64, fnt=FONT_M)
    f = font(FONT_B, 96)
    s = f"{n}+ layers" if ring_p > 0.98 else f"{n} layers"
    a = int(255 * ease((t - 0.2) / 0.3))
    d.text(((W - f.getlength(s)) / 2 + 4, 375 + 5), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text(((W - f.getlength(s)) / 2, 375), s, font=f, fill=YEL + (a,))
    caption(d, "of membrane", 495, 0.3, t, size=64, fnt=FONT_M)
    yb = 1370
    if t > c["bact"]:
        yb = caption(d, "packed with *hundreds of bacteria*", 1370, c["bact"], t, size=56, maxw=1010)
    if t > c["sulfur"]:
        caption(d, "that use *sulfur* to make food", max(yb, 1445) + 8, c["sulfur"], t, size=52, fnt=FONT_M)
        for i, (x, y) in enumerate([(170, 760), (900, 820), (150, 1180), (920, 1220)]):
            p = back((t - c["sulfur"] - 0.15 * i) / 0.4)
            if p > 0:
                r = 46 * p
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 230, 60, 230))
                fs = font(FONT_B, max(8, int(50 * p)))
                d.text((x - fs.getlength("S") / 2, y - r * 0.72), "S", font=fs, fill=INK + (255,))
    return im

def s_count(t):
    c = T["count"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    cell(d, 540, 960, 340, t)
    rnd = random.Random(12)
    balls = []
    while len(balls) < 14:
        rr = 300 * math.sqrt(rnd.uniform(0, 1)) * 0.82
        th = rnd.uniform(0, math.tau)
        x, y = 540 + rr * math.cos(th), 960 + rr * math.sin(th)
        if all((x - bx) ** 2 + (y - by) ** 2 > 105 ** 2 for bx, by in balls):
            balls.append((x, y))
    for i, (x, y) in enumerate(balls):
        p = back((t - 0.1 - i * 0.05) / 0.35)
        if p > 0:
            dragon_ball(d, x, y, 50 * p, t, rings=3, bact=7, glow=False, seed=i + 20)
    caption(d, "ONE cell can hold", 290, 0.1, t, size=72)
    tt = t - c["num"]
    if tt > 0:
        n = int(round(1600 * ease(tt / 1.3)))
        f = font(FONT_B, 150)
        s = f"{n:,}+" if n >= 1600 else f"{n:,}"
        d.text(((W - f.getlength(s)) / 2 + 5, 1330 + 6), s, font=f, fill=(0, 0, 0, 130))
        d.text(((W - f.getlength(s)) / 2, 1330), s, font=f, fill=YEL + (255,))
        caption(d, "bacteria (on average)", 1505, c["num"] + 0.2, t, size=44, fnt=FONT_M)
    return im

def s_digest(t):
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA")
    bubbles(d, t, n=18, alpha=60)
    y = caption(d, "And the glistenworm", 290, 0.05, t, size=72)
    caption(d, "*may digest* some of them!", y, 0.3, t, size=76)
    # a dragon ball opening up and bacteria being 'eaten' by a chomping cell mouth
    open_p = ease((t - 0.5) / 0.6)
    dragon_ball(d, 540, 900, 170 * (1 - 0.4 * open_p), t, rings=8, bact=0, ring_prog=1 - open_p, glow=True, seed=3)
    rnd = random.Random(4)
    for i in range(14):
        th = rnd.uniform(0, math.tau)
        dist = 60 + 380 * ease((t - 0.6 - i * 0.03) / 1.0)
        x, y0 = 540 + dist * math.cos(th) * 0.8, 900 + dist * math.sin(th) * 0.5 + 260 * ease((t - 1.0) / 1.0)
        fade = 1 - ease((t - 1.5 - i * 0.03) / 0.5)
        if fade > 0:
            rod(d, x, y0, th, 30, (70, 170, 70), int(255 * fade))
    # chomp
    ch = abs(math.sin(t * 7)) * 0.6
    a = int(255 * ease((t - 0.5) / 0.3))
    d.pieslice([540 - 140, 1200 - 140, 540 + 140, 1200 + 140], -90 + 40 * ch, 270 - 40 * ch, fill=WORM + (a,))
    d.ellipse([540 + 30, 1100, 540 + 60, 1130], fill=INK + (a,))
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    worm(d, 540, 850, 640, 48, t, angle=-0.08)
    p = ease((t - c["follow"]) / 0.4)
    if p > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * p),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * p),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Li et al., Nature Communications (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    caption(d, "Tiny *dragon balls* hidden deep in the mud", 330, 0.05, t, size=66)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "mud": s_mud, "eat": s_eat, "zoom": s_zoom, "layers": s_layers,
         "count": s_count, "digest": s_digest, "end": s_end}
ORDER = ["hook", "meet", "mud", "eat", "zoom", "layers", "count", "digest", "end"]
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
            frame(ts).save(f"gstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
