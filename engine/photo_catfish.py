"""12.24.26 Catfish reel: a contagious (transmissible) melanoma spreading among brown bullhead catfish
(Ameiurus nebulosus) in Lake Memphremagog, on the Vermont-Quebec border.
Dark spots noticed from about 2012; about a third of the lake's bullheads now affected; whole-genome sequencing showed
the tumours are more closely related to each other than to their host fish, so the cancer cells themselves spread
between fish (possibly via spine scratches during spawning). First transmissible cancer found in a fish, the fourth
kind known in animals (after Tasmanian devils, dogs and bivalves). No known risk to people.
Curd, Hart, ... Henderson, Emerson & Dragon, "Brown bullhead catfish melanoma represents a novel transmissible cancer",
Nature (2026), doi:10.1038/s41586-026-10828-6 (University of Vermont, Vermont Fish & Wildlife, USGS).
Real photos are OPTIONAL (engine/photos/12.24.26/credits.json, key "bullhead.jpg"); on 12.24.26 Wikimedia rate-limited
every download, so the reel is all cartoon. Adds a reusable cartoon catfish() (spots, barbels, spines) and lake_map().
Usage: python3 photo_catfish.py stills 1.0 9.5 ...   |   python3 photo_catfish.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.24.26")
try:
    CR = json.load(open(os.path.join(PD, "credits.json")))
except Exception:
    CR = {}

def opt(name):
    p = os.path.join(PD, name)
    if name in CR and os.path.exists(p):
        try:
            return ph.load(p), CR[name]["onscreen"]
        except Exception:
            pass
    return None, None

BULL, C_BULL = opt("bullhead.jpg")
if BULL is not None:
    PR_BULL = ph.framed_print(BULL, 820, rot=-1.5)

BG_LAKE = grad((14, 58, 72), (8, 24, 44))
BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_WARM = grad((70, 28, 40), (28, 18, 50))
BG_END = grad((40, 28, 80), (14, 18, 42))

SKIN = (128, 104, 70)
SKIN_D = (78, 62, 40)
BELLY = (214, 196, 150)
SPOT = (28, 20, 18)
RED = (226, 70, 80)
BLUE = (110, 190, 255)
GREEN = (90, 210, 120)

# scene lengths (s), matched to the voiceover's word timings
DUR = {"hook": 3.85, "lake": 2.50, "spots": 6.05, "mela": 5.10, "dna": 6.35, "jump": 3.80,
       "spawn": 3.25, "first": 5.15, "end": 4.45}
ORDER = ["hook", "lake", "spots", "mela", "dna", "jump", "spawn", "first", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def bubbles(d, t, n=22, a=70):
    for i in range(n):
        x = (i * 173 + 60) % W + 12 * math.sin(t * 1.3 + i)
        y = H - ((t * (60 + (i * 37) % 90) + i * 211) % (H + 100))
        r = 5 + (i * 7) % 14
        d.ellipse([x - r, y - r, x + r, y + r], outline=(200, 235, 255, a), width=3)

# ---------- cartoon bits ----------
def catfish(d, cx, cy, s, t, a=255, flip=False, spots=0.0, swim=True, spine_glow=0.0, seed=0):
    """Cartoon brown bullhead, side view, body ~s long, centred at (cx, cy), facing right (flip faces left).
    spots 0..1 grows dark melanoma blotches; spine_glow highlights the pectoral spine."""
    sg = -1 if flip else 1
    X = lambda x: cx + sg * x
    o = SKIN_D + (a,); lw = max(2, int(s * 0.012))
    wag = math.sin(t * 6 + seed) * s * 0.04 if swim else 0
    bob = math.sin(t * 2.5 + seed) * s * 0.01
    cy = cy + bob
    # tail (squarish, slightly rounded)
    tx = X(-s * 0.46)
    d.polygon([(X(-s * 0.36), cy - s * 0.05), (X(-s * 0.56), cy - s * 0.15 + wag), (X(-s * 0.58), cy + s * 0.13 + wag),
               (X(-s * 0.36), cy + s * 0.07)], fill=SKIN_D + (a,), outline=o)
    # dorsal fin with spine, adipose fin
    d.polygon([(X(s * 0.02), cy - s * 0.11), (X(-s * 0.02), cy - s * 0.30), (X(-s * 0.16), cy - s * 0.11)], fill=SKIN_D + (a,), outline=o)
    d.chord([X(-s * 0.32) - s * 0.05, cy - s * 0.15, X(-s * 0.32) + s * 0.05, cy - s * 0.03], 180, 360, fill=SKIN_D + (a,))
    # body: tapered
    body = []
    for i in range(41):
        u = i / 40.0
        x = -s * 0.40 + u * s * 0.78
        th = s * (0.055 + 0.075 * math.sin(math.pi * min(1, u * 1.15)) ** 0.8)
        body.append((X(x), cy - th))
    for i in range(40, -1, -1):
        u = i / 40.0
        x = -s * 0.40 + u * s * 0.78
        th = s * (0.05 + 0.08 * math.sin(math.pi * min(1, u * 1.15)) ** 0.8)
        body.append((X(x), cy + th))
    d.polygon(body, fill=SKIN + (a,), outline=o)
    # belly band
    d.chord([X(-s * 0.05) - s * 0.36, cy + s * 0.02, X(-s * 0.05) + s * 0.36, cy + s * 0.13], 0, 180, fill=BELLY + (a,))
    # broad flat head
    hx = X(s * 0.30)
    d.ellipse([hx - s * 0.15, cy - s * 0.12, hx + s * 0.15, cy + s * 0.13], fill=SKIN + (a,), outline=o, width=lw)
    # mouth
    d.arc([X(s * 0.40) - s * 0.05, cy + s * 0.02, X(s * 0.40) + s * 0.05, cy + s * 0.08], 0 if not flip else 0, 180, fill=(60, 40, 30, a), width=lw)
    # barbels (whiskers)
    wig = math.sin(t * 5 + seed) * s * 0.02
    for (bx, by, ex_, ey_) in [(0.43, -0.03, 0.62, -0.16), (0.44, 0.02, 0.66, 0.06), (0.42, 0.06, 0.58, 0.20), (0.40, 0.08, 0.50, 0.24)]:
        d.line([(X(s * bx), cy + s * by), (X(s * (bx + ex_) / 2 + s * 0.02), cy + s * (by + ey_) / 2 + wig), (X(s * ex_), cy + s * ey_ + wig)],
               fill=(60, 44, 32, a), width=max(2, lw), joint="curve")
    # eye
    ex = X(s * 0.36)
    d.ellipse([ex - s * 0.022, cy - s * 0.07, ex + s * 0.022, cy - s * 0.026], fill=(240, 220, 120, a))
    d.ellipse([ex - s * 0.012, cy - s * 0.06, ex + s * 0.012, cy - s * 0.036], fill=(15, 12, 18, a))
    # pectoral fin + sharp spine
    px = X(s * 0.16)
    d.polygon([(px, cy + s * 0.05), (X(s * 0.02), cy + s * 0.17), (X(s * 0.10), cy + s * 0.07)], fill=SKIN_D + (a,), outline=o)
    sc = YEL if spine_glow > 0 else (235, 225, 200)
    d.line([(px, cy + s * 0.05), (X(s * -0.01), cy + s * 0.19)], fill=sc + (a,), width=max(3, int(s * 0.012) + int(4 * spine_glow)))
    # melanoma spots
    if spots > 0:
        rs = [(0.05, -0.05, 0.045), (-0.12, 0.0, 0.035), (0.18, -0.02, 0.03), (-0.24, -0.04, 0.028), (0.28, 0.05, 0.025),
              (-0.03, 0.05, 0.03), (0.10, 0.06, 0.022), (-0.30, 0.03, 0.02)]
        for j, (sx, sy, sr) in enumerate(rs):
            p = clamp(spots * len(rs) - j)
            if p <= 0: continue
            r = s * sr * ease(p)
            x = X(s * sx); y = cy + s * sy
            d.ellipse([x - r * 1.3, y - r, x + r * 1.3, y + r * 0.9], fill=SPOT + (int(a * 0.92),))

def burst(d, cx, cy, r, t, text, a=255, size=None):
    n = 14; pts = []
    for i in range(2 * n):
        ang = i * math.pi / n + t * 0.4
        rr = r if i % 2 == 0 else r * 0.78
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=YEL + (a,))
    f = font(FONT_B, size or max(4, int(r * 0.42)))
    d.text((cx - f.getlength(text) / 2, cy - f.size * 0.62), text, font=f, fill=INK + (a,))

def lake_map(d, t, a=255, p=1.0):
    """A long, narrow lake running north-south, with the Canada-US border crossing it."""
    land = (58, 96, 70)
    d.rectangle([0, 620, W, 1530], fill=land + (a,))
    # lake outline (wiggly ribbon)
    L, R = [], []
    for i in range(31):
        y = 650 + i * 29
        cxl = 540 + 70 * math.sin(i * 0.33) + 25 * math.sin(i * 1.1)
        wd = 55 + 35 * abs(math.sin(i * 0.5 + 0.7))
        L.append((cxl - wd, y)); R.append((cxl + wd, y))
    n = max(2, int(len(L) * p))
    poly = L[:n] + R[:n][::-1]
    d.polygon(poly, fill=(70, 150, 210, a))
    # ripples
    for i in range(0, n, 4):
        x, y = (L[i][0] + R[i][0]) / 2, L[i][1]
        d.arc([x - 22, y - 8 + 4 * math.sin(t * 3 + i), x + 22, y + 8 + 4 * math.sin(t * 3 + i)], 200, 340, fill=(220, 240, 255, int(a * 0.7)), width=3)
    # dashed border
    by = 1260
    for x in range(0, W, 50):
        d.line([(x, by), (x + 28, by)], fill=(255, 255, 255, a), width=7)
    f = font(FONT_B, 40)
    for txt, y in (("QUEBEC, CANADA", by - 70), ("VERMONT, USA", by + 25)):
        d.text((70, y), txt, font=f, fill=(245, 247, 255, a))

def dna_bar(d, x, y, w, cols, a=255, label=None, lab_col=WHITE):
    seg = w / len(cols)
    for i, c in enumerate(cols):
        d.rounded_rectangle([x + i * seg + 3, y, x + (i + 1) * seg - 3, y + 54], radius=10, fill=c + (a,))
    if label:
        f = font(FONT_B, 38)
        d.text((x, y - 50), label, font=f, fill=lab_col + (a,))

def check(d, x, y, r, col=GREEN, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=(255, 255, 255, a), width=max(4, int(r * 0.18)), joint="curve")

def cell(d, x, y, r, a=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(40, 26, 30, a), outline=RED + (a,), width=max(2, int(r * 0.25)))
    d.ellipse([x - r * 0.35, y - r * 0.35, x + r * 0.2, y + r * 0.2], fill=(120, 60, 80, a))

# ---------- scenes ----------
def s_hook(t):
    im = BG_LAKE.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t)
    caption(d, "A cancer that *spreads* between catfish...", 280, 0.05, t, size=88, maxw=980)
    sc = back(t / 0.5)
    catfish(d, 330 + 30 * t, 880, 520 * max(0.01, sc), t, spots=clamp((t - 0.4) / 1.2))
    catfish(d, 760 - 25 * t, 1120, 440 * max(0.01, back((t - 0.3) / 0.5)), t, flip=True, spots=clamp((t - 1.6) / 1.2), seed=2)
    if t > 2.7:
        panel(d, 1290, 1500)
        caption(d, "...like a *germ!*", 1320, 2.75, t, size=110)
    return im

def s_lake(t):
    im = BG_LAKE.copy(); d = ImageDraw.Draw(im, "RGBA")
    lake_map(d, t, p=ease(t / 0.8))
    caption(d, "A lake on the *Vermont-Canada border*", 280, 0.05, t, size=80, maxw=980)
    ph.label_tag(d, 540, 930, "Lake Memphremagog", ease((t - 0.5) / 0.4), size=44)
    return im

def s_spots(t):
    im = BG_LAKE.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t)
    caption(d, "Since about *2012*...", 280, 0.0, t, size=96)
    if BULL is not None and t < 2.6:
        ph.place(im, PR_BULL, 540, 860, scale=0.96 + 0.03 * ease(t / 2.6))
        d = ImageDraw.Draw(im, "RGBA")
        ph.label_tag(d, 540, 1120, "Brown bullhead catfish", ease((t - 0.4) / 0.4), size=40)
        ph.credit(d, C_BULL)
    else:
        catfish(d, 500, 880, 700, t, spots=clamp((t - 2.6) / 2.2))
        ph.label_tag(d, 540, 600, "Brown bullhead catfish", ease((t - 0.3) / 0.4), size=40)
    if t > 0.6 and t < 2.6:
        burst(d, 870, 640, 110 * max(0.05, back((t - 0.6) / 0.35)), t, "2012")
    if t > 2.6:
        panel(d, 1230, 1510)
        caption(d, "...anglers caught bullheads covered in *dark spots*", 1255, 2.65, t, size=70, maxw=940)
    return im

def s_mela(t):
    im = BG_WARM.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It's *melanoma,* a skin cancer", 280, 0.0, t, size=86)
    for i in range(3):
        y = 640 + i * 210
        catfish(d, 540, y, 430, t, spots=1.0 if i == 1 else 0.0, seed=i * 1.7, flip=(i % 2 == 1))
        if i == 1 and t > 2.8:
            r = 260
            d.rounded_rectangle([540 - r - 20, y - 120, 540 + r + 20, y + 120], radius=40, outline=YEL + (255,), width=8)
    if t > 2.6:
        panel(d, 1290, 1510)
        caption(d, "About *1 in 3* of these fish now have it", 1315, 2.65, t, size=72, maxw=940)
    return im

def s_dna(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*UVM* scientists read the tumors' DNA", 280, 0.0, t, size=76, maxw=980)
    TUM = [YEL, RED, BLUE, YEL, GREEN, RED, YEL, BLUE]
    FA = [GREEN, BLUE, BLUE, RED, YEL, GREEN, BLUE, RED]
    FB = [BLUE, YEL, GREEN, GREEN, RED, BLUE, RED, YEL]
    x0, w = 170, 740
    p1 = ease((t - 0.6) / 0.4)
    if p1 > 0:
        dna_bar(d, x0, 600, w, TUM, int(255 * p1), "Tumor in fish A", YEL)
        dna_bar(d, x0, 740, w, TUM, int(255 * p1), "Tumor in fish B", YEL)
    if t > 3.5:
        check(d, 960, 694, 52, a=int(255 * ease((t - 3.5) / 0.3)))
    p2 = ease((t - 4.7) / 0.4)
    if p2 > 0:
        dna_bar(d, x0, 920, w, FA, int(255 * p2), "Fish A itself", (200, 205, 230))
        dna_bar(d, x0, 1060, w, FB, int(255 * p2), "Fish B itself", (200, 205, 230))
        xa = int(255 * ease((t - 5.0) / 0.3))
        if xa > 0:
            d.ellipse([960 - 52, 1014 - 52, 960 + 52, 1014 + 52], fill=RED + (xa,))
            d.line([(935, 989), (985, 1039)], fill=(255, 255, 255, xa), width=12)
            d.line([(985, 989), (935, 1039)], fill=(255, 255, 255, xa), width=12)
    if t > 3.5:
        panel(d, 1240, 1520)
        y = caption(d, "The tumors *matched each other...*", 1265, 3.55, t, size=72, maxw=940)
        caption(d, "...not the fish carrying them", y + 6, 4.75, t, size=64, fnt=FONT_M, maxw=940)
    return im

def s_jump(t):
    im = BG_LAKE.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t)
    caption(d, "The *cancer cells themselves*...", 280, 0.0, t, size=86)
    catfish(d, 300, 900, 440, t, spots=1.0)
    catfish(d, 790, 1030, 440, t, flip=True, spots=clamp((t - 2.2) / 1.2), seed=3)
    for k in range(5):
        u = clamp((t - 0.5 - k * 0.25) / 1.4)
        if 0 < u < 1:
            x = 340 + (760 - 340) * u
            y = 880 + (1000 - 880) * u - 260 * math.sin(math.pi * u)
            cell(d, x, y, 24)
    if t > 1.7:
        panel(d, 1290, 1500)
        caption(d, "...jump from *fish to fish!*", 1320, 1.75, t, size=96)
    return im

def s_spawn(t):
    im = BG_LAKE.copy(); d = ImageDraw.Draw(im, "RGBA"); bubbles(d, t)
    caption(d, "Maybe via *spine scratches* during spawning", 280, 0.0, t, size=78, maxw=980)
    gap = 90 * (1 - ease(t / 1.4))
    catfish(d, 420 - gap, 900, 560, t, spots=1.0, spine_glow=1.0)
    catfish(d, 640 + gap, 1050, 560, t, flip=True, spots=0.25, seed=4, spine_glow=1.0)
    if t > 1.3:
        sx, sy = 520, 990
        for k in range(8):
            ang = k * math.pi / 4 + t * 2
            r1, r2 = 20, 55 + 10 * math.sin(t * 12)
            d.line([(sx + r1 * math.cos(ang), sy + r1 * math.sin(ang)), (sx + r2 * math.cos(ang), sy + r2 * math.sin(ang))], fill=YEL + (255,), width=6)
    ph.label_tag(d, 540, 1300, "Still being tested", ease((t - 0.8) / 0.4), size=40)
    return im

def s_first(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The *first* contagious cancer ever found in *fish*", 280, 0.0, t, size=80, maxw=980)
    catfish(d, 520, 800, 560, t, spots=1.0)
    if t > 0.6:
        burst(d, 880, 650, 105 * max(0.05, back((t - 0.6) / 0.35)), t, "1st!", size=58)
    caption(d, "Also known in: Tasmanian devils, dogs, clams", 1010, 1.4, t, size=44, fnt=FONT_M, col=(205, 208, 235), maxw=960)
    if t > 3.4:
        pa = ease((t - 3.4) / 0.35)
        panel(d, 1240, 1480, a=int(205 * pa))
        check(d, 200, 1360, 58, a=int(255 * pa))
        f = font(FONT_B, 74)
        d.text((290, 1312), "No risk to people", font=f, fill=WHITE + (int(255 * pa),))
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A cancer that's *catching*", 270, 0.05, t, size=84)
    catfish(d, 540, 860, 600, t, spots=1.0)
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1100, W - 150, 1260], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1133), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1280, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Curd, Dragon et al., Nature (2026)", 1385, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    if BULL is not None:
        caption(d, "Photo: " + CR["bullhead.jpg"]["endcard"], 1440, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    else:
        caption(d, "Illustrations: Nerd Burps", 1440, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "lake": s_lake, "spots": s_spots, "mela": s_mela, "dna": s_dna, "jump": s_jump,
         "spawn": s_spawn, "first": s_first, "end": s_end}

def frame(gt):
    for i, k in enumerate(ORDER):
        dur = DUR[k]; acc = STARTS[k]
        if gt < acc + dur or i == len(ORDER) - 1:
            lt = gt - acc
            im = FUNCS[k](lt).convert("RGB")
            if i + 1 < len(ORDER) and lt > dur - XF:
                nxt = FUNCS[ORDER[i + 1]](lt - dur).convert("RGB")
                im = Image.blend(im, nxt, (lt - (dur - XF)) / XF)
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"pstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(round(TOTAL * FPS))
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
