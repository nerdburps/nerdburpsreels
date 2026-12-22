"""12.22.26 Shrew reel: Sorex miipuvuchi, the Miipʉvʉchi shrew, a new shrew species from Colorado's San Juan Mountains.
The first new US land mammal described from newly collected specimens since a pocket mouse in 1938 (88 years).
About 2 g (lighter than a nickel), about 3 in long; first caught in 2012, two more after a month of trapping in 2024
(nine known so far); confirmed with micro-CT skull scans and genome sequencing; about half the size of its look-alike,
the montane shrew (Sorex monticolus). Named by the Southern Ute Indian Tribe: Ute for "tiny".
McCain, Pittman, Li & St Laurent, "Describing a newly discovered mammal (Eulipotyphla, Soricidae, Sorex) from Southwest
Colorado", Journal of Mammalogy (2026), doi:10.1093/jmammal/gyag112 (University of Colorado Boulder / CU Museum).
No free photo of the new species exists. Real photos are OPTIONAL (engine/photos/12.22.26/credits.json); any that are
missing are skipped and the scene falls back to its cartoon version.
Adds a reusable cartoon shrew() and nickel().
Usage: python3 photo_shrew.py stills 1.0 9.5 ...   |   python3 photo_shrew.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.22.26")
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

LOOK, C_LOOK = opt("lookalike.jpg")   # a North American Sorex shrew (shown as "a related shrew")
FOREST, C_FOR = opt("sanjuan.jpg")    # San Juan National Forest

BG_NIGHT = grad((16, 28, 40), (34, 26, 70))
BG_FOREST = grad((18, 48, 44), (22, 30, 58))
BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_WARM = grad((70, 28, 40), (28, 18, 50))
BG_END = grad((40, 28, 80), (14, 18, 42))
if FOREST is not None:
    PR_FOR = ph.framed_print(FOREST, 880, rot=-1.5)
    BG_FOR_PH = ph.blurred_bg(FOREST, dark=0.40)
if LOOK is not None:
    PR_LOOK = ph.framed_print(LOOK, 620, rot=2)

FUR = (139, 108, 86)
FUR_D = (92, 68, 54)
BELLY = (196, 172, 150)
PINK = (236, 150, 160)

# scene lengths (s), matched to the voiceover's word timings / silences
DUR = {"hook": 6.10, "tiny": 6.70, "place": 5.20, "trap": 4.60, "confirm": 6.80, "eat": 3.00,
       "name": 3.70, "end": 4.50}
ORDER = ["hook", "tiny", "place", "trap", "confirm", "eat", "name", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
def shrew(d, cx, cy, s, t, a=255, flip=False, sniff=True, chew=0.0):
    """Cartoon shrew side view, body ~s wide, centred at (cx, cy), facing right (flip=True faces left).
    sniff wiggles the snout and whiskers; chew 0..1 opens a tiny mouth."""
    sg = -1 if flip else 1
    X = lambda x: cx + sg * x
    o = FUR_D + (a,); lw = max(2, int(s * 0.018))
    bob = math.sin(t * 7) * s * 0.012 if sniff else 0
    # tail
    pts = [(X(-s * 0.45 - i * s * 0.06), cy + s * 0.05 + math.sin(i * 0.6 + t * 2) * s * 0.02 + i * s * 0.008) for i in range(9)]
    d.line(pts, fill=FUR_D + (a,), width=max(3, int(s * 0.045)), joint="curve")
    # feet
    for fx in (-0.28, -0.05, 0.18, 0.32):
        x = X(s * fx); y = cy + s * 0.2
        d.ellipse([x - s * 0.05, y - s * 0.02, x + s * 0.05, y + s * 0.05], fill=PINK + (a,), outline=o, width=max(1, lw - 1))
    # body
    d.ellipse([cx - s * 0.5, cy - s * 0.2 + bob, cx + s * 0.5, cy + s * 0.24], fill=FUR + (a,), outline=o, width=lw)
    d.chord([cx - s * 0.42, cy - s * 0.02 + bob, cx + s * 0.42, cy + s * 0.24], 0, 180, fill=BELLY + (a,))
    # head + long pointed snout
    hx = X(s * 0.42); hy = cy - s * 0.02 + bob
    d.ellipse([hx - s * 0.16, hy - s * 0.15, hx + s * 0.16, hy + s * 0.14], fill=FUR + (a,), outline=o, width=lw)
    wig = math.sin(t * 14) * s * 0.012 if sniff else 0
    tip = (X(s * 0.78), hy + s * 0.04 + wig)
    d.polygon([(X(s * 0.50), hy - s * 0.09), tip, (X(s * 0.52), hy + s * 0.11)], fill=FUR + (a,), outline=o)
    d.ellipse([tip[0] - s * 0.03, tip[1] - s * 0.03, tip[0] + s * 0.03, tip[1] + s * 0.03], fill=PINK + (a,), outline=o, width=1)
    if chew > 0:
        mx = X(s * 0.62)
        d.ellipse([mx - s * 0.03, hy + s * 0.07, mx + s * 0.03, hy + s * 0.07 + s * 0.05 * chew], fill=(80, 30, 40, a))
    # whiskers
    for j in (-1, 0, 1):
        d.line([(X(s * 0.68), hy + s * 0.03 + wig), (X(s * 0.86), hy + s * 0.03 + j * s * 0.06 + wig * 2)], fill=(60, 50, 45, int(a * 0.8)), width=max(1, lw // 2))
    # ear + eye
    ex = X(s * 0.36)
    d.ellipse([ex - s * 0.05, hy - s * 0.17, ex + s * 0.05, hy - s * 0.07], fill=PINK + (a,), outline=o, width=max(1, lw - 1))
    ey = X(s * 0.50)
    d.ellipse([ey - s * 0.025, hy - s * 0.06, ey + s * 0.025, hy - s * 0.01], fill=(15, 12, 18, a))
    d.ellipse([ey - s * 0.008, hy - s * 0.052, ey + s * 0.006, hy - s * 0.038], fill=(255, 255, 255, a))

def nickel(d, cx, cy, r, a=255, label=True):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(196, 198, 204, a), outline=(120, 122, 130, a), width=max(3, int(r * 0.06)))
    d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], outline=(150, 152, 160, a), width=max(2, int(r * 0.03)))
    if label:
        f = font(FONT_B, max(4, int(r * 0.42)))
        s = "5¢"
        d.text((cx - f.getlength(s) / 2, cy - r * 0.3), s, font=f, fill=(110, 112, 120, a))

def mountains(d, t, a=255):
    cols = [(64, 86, 120), (44, 64, 96), (30, 46, 70)]
    for li, col in enumerate(cols):
        base = 1150 + li * 70
        pts = [(0, H)]
        for i in range(0, 12):
            x = i * W / 10 - 60 + li * 40
            y = base - (260 - li * 50) * abs(math.sin(i * 1.3 + li * 0.9)) - 40
            pts.append((x, y))
        pts += [(W + 100, H)]
        d.polygon(pts, fill=col + (a,))
        if li == 0:
            for (x, y) in pts[1:-1]:
                if y < base - 150:
                    d.polygon([(x - 50, y + 55), (x, y), (x + 50, y + 55)], fill=(235, 240, 250, a))
    # pine trees
    for i in range(16):
        x = (i * 71 + 30) % W; y = 1420 + (i * 37) % 120
        hgt = 90 + (i * 13) % 60
        d.polygon([(x - hgt * 0.3, y), (x, y - hgt), (x + hgt * 0.3, y)], fill=(24, 70, 52, a))

def pin(d, x, y, p, a=255):
    if p <= 0: return
    yy = y - (1 - ease(p)) * 120
    d.ellipse([x - 34, yy - 100, x + 34, yy - 32], fill=YEL + (a,), outline=INK + (a,), width=4)
    d.polygon([(x - 26, yy - 50), (x, yy), (x + 26, yy - 50)], fill=YEL + (a,))
    d.ellipse([x - 13, yy - 79, x + 13, yy - 53], fill=INK + (a,))

def burst(d, cx, cy, r, t, text, a=255):
    n = 14; pts = []
    for i in range(2 * n):
        ang = i * math.pi / n + t * 0.4
        rr = r if i % 2 == 0 else r * 0.78
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=YEL + (a,))
    f = font(FONT_B, max(4, int(r * 0.42)))
    d.text((cx - f.getlength(text) / 2, cy - r * 0.28), text, font=f, fill=INK + (a,))

def skull(d, cx, cy, s, a=255, scan=0.0, t=0.0):
    c = (236, 232, 220, a); o = (80, 76, 70, a)
    d.ellipse([cx - s * 0.5, cy - s * 0.3, cx + s * 0.1, cy + s * 0.25], fill=c, outline=o, width=4)
    d.polygon([(cx, cy - s * 0.2), (cx + s * 0.62, cy + s * 0.02), (cx + s * 0.6, cy + s * 0.12), (cx, cy + s * 0.2)], fill=c, outline=o)
    d.ellipse([cx - s * 0.12, cy - s * 0.12, cx + s * 0.04, cy + s * 0.02], fill=(40, 36, 50, a))
    for i in range(6):
        x = cx + s * 0.1 + i * s * 0.08
        d.polygon([(x, cy + s * 0.12), (x + s * 0.03, cy + s * 0.2), (x + s * 0.06, cy + s * 0.12)], fill=(150, 60, 40, a))
    if scan > 0:
        y = cy - s * 0.35 + (s * 0.7) * ((t * 0.8) % 1.0)
        d.rectangle([cx - s * 0.6, y - 4, cx + s * 0.7, y + 4], fill=(90, 220, 255, int(200 * scan)))

def dna(d, cx, cy, h, t, a=255):
    for i in range(16):
        y = cy - h / 2 + i * h / 15
        ph_ = i * 0.55 + t * 2
        x1 = cx + 60 * math.sin(ph_); x2 = cx - 60 * math.sin(ph_)
        d.line([(x1, y), (x2, y)], fill=(200, 200, 230, int(a * 0.7)), width=5)
        d.ellipse([x1 - 11, y - 11, x1 + 11, y + 11], fill=YEL + (a,))
        d.ellipse([x2 - 11, y - 11, x2 + 11, y + 11], fill=(120, 200, 255, a))

def bug(d, x, y, s, a=255):
    d.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=(120, 200, 90, a), outline=(250, 250, 240, a), width=3)
    for j in (-1, 0, 1):
        d.line([(x + j * s * 0.5, y), (x + j * s * 0.7, y + s)], fill=(230, 230, 220, a), width=3)
        d.line([(x + j * s * 0.5, y), (x + j * s * 0.7, y - s)], fill=(230, 230, 220, a), width=3)

# ---------- scenes ----------
def s_hook(t):
    im = BG_NIGHT.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A *brand-new mammal* found in the U.S.", 280, 0.05, t, size=92)
    sc = back(t / 0.6)
    shrew(d, 520, 980, 560 * max(0.01, sc), t)
    if t > 0.9:
        burst(d, 850, 760, 110 * max(0.05, back((t - 0.9) / 0.4)), t, "NEW!")
    if t > 3.9:
        panel(d, 1220, 1530)
        caption(d, "The first in *88 years!*", 1255, 4.0, t, size=100, maxw=900)
    return im

def s_tiny(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "It's a *shrew...* and it's *tiny*", 280, 0.0, t, size=84)
    shrew(d, 420, 900, 460, t)
    if t > 2.7:
        p = back((t - 2.7) / 0.4)
        nickel(d, 880, 1040, 95 * max(0.01, p))
    if t > 2.7:
        panel(d, 1180, 1510)
        y = caption(d, "About *2 grams,* lighter than a *nickel*", 1210, 2.8, t, size=70, maxw=940)
        caption(d, "About *3 inches* long", y + 10, 5.2, t, size=70)
    if t > 5.2:
        p = ease((t - 5.2) / 0.5)
        x0, x1 = 210, 210 + 560 * p
        d.line([(x0, 1110), (x1, 1110)], fill=YEL + (255,), width=8)
        d.line([(x0, 1090), (x0, 1130)], fill=YEL + (255,), width=8)
        if p > 0.95:
            d.line([(x1, 1090), (x1, 1130)], fill=YEL + (255,), width=8)
            f = font(FONT_B, 44); d.text((x0 + 230, 1040), "~3 in", font=f, fill=YEL + (255,))
    return im

def s_place(t):
    if FOREST is not None:
        im = BG_FOR_PH.copy(); d = ImageDraw.Draw(im, "RGBA")
        ph.place(im, PR_FOR, 540, 860, scale=0.96 + 0.04 * ease(t / DUR["place"]))
        d = ImageDraw.Draw(im, "RGBA")
        ph.label_tag(d, 540, 1120, "San Juan National Forest, Colorado", ease((t - 0.6) / 0.4), size=36)
        ph.credit(d, C_FOR)
    else:
        im = BG_FOREST.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
        mountains(d, t)
        pin(d, 600, 1000, (t - 0.8) / 0.5)
        ph.label_tag(d, 540, 1040, "San Juan Mountains, Colorado", ease((t - 1.0) / 0.4), size=40)
    caption(d, "*CU Boulder* scientists caught the first one...", 280, 0.1, t, size=78, maxw=960)
    if t > 4.2:
        burst(d, 540, 1330, 150 * max(0.05, back((t - 4.2) / 0.35)), t, "2012")
    return im

def s_trap(t):
    im = BG_FOREST.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*2024:* a month of trapping...", 280, 0.1, t, size=86)
    # calendar pages flipping
    pg = min(30, int(t / 2.2 * 29) + 1) if t > 0.3 else 1
    d.rounded_rectangle([340, 520, 740, 900], radius=30, fill=(250, 247, 238, 255))
    d.rounded_rectangle([340, 520, 740, 610], radius=30, fill=(214, 70, 70, 255))
    f = font(FONT_B, 56); s = "DAY"; d.text((540 - f.getlength(s) / 2, 528), s, font=f, fill=(255, 255, 255, 255))
    f2 = font(FONT_B, 200); s2 = str(pg); d.text((540 - f2.getlength(s2) / 2, 615), s2, font=f2, fill=INK + (255,))
    if t > 3.5:
        p = back((t - 3.5) / 0.4)
        shrew(d, 330, 1080, 260 * max(0.01, p), t)
        shrew(d, 750, 1080, 260 * max(0.01, p), t + 1, flip=True)
        panel(d, 1250, 1460)
        caption(d, "...just *2 more* shrews", 1290, 3.5, t, size=90)
    return im

def s_confirm(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < 2.9:
        caption(d, "*Skull scans* + its *genome...*", 280, 0.05, t, size=88)
        skull(d, 400, 820, 380 * max(0.01, back((t - 0.1) / 0.4)), scan=1.0, t=t)
        if t > 1.0:
            dna(d, 860, 820, 420 * ease((t - 1.0) / 0.4), t)
        if t > 2.0:
            burst(d, 540, 1250, 150 * max(0.05, back((t - 2.0) / 0.35)), t, "NEW!")
        return im
    lt = t - 2.9
    caption(d, "A whole *new species*", 280, 0.0, lt, size=92)
    if LOOK is not None:
        ph.place(im, PR_LOOK, 540, 800, scale=0.95 + 0.03 * ease(lt / 3))
        d = ImageDraw.Draw(im, "RGBA")
        ph.label_tag(d, 540, 1080, "A related shrew (not the new species)", ease((lt - 0.4) / 0.4), size=32)
        ph.credit(d, C_LOOK)
        shrew(d, 540, 1210, 300 * max(0.01, back((lt - 1.3) / 0.4)), t)
    else:
        shrew(d, 400, 800, 600, t)
        if lt > 1.2:
            shrew(d, 700, 1040, 300 * max(0.01, back((lt - 1.2) / 0.4)), t, flip=True)
            ph.label_tag(d, 400, 560, "Montane shrew", ease((lt - 0.3) / 0.4), size=36)
            ph.label_tag(d, 720, 1150, "New species", ease((lt - 1.3) / 0.4), size=36)
    if lt > 1.2:
        panel(d, 1310, 1520)
        caption(d, "About *half the size* of its closest look-alike", 1335, 1.2, lt, size=68, maxw=940)
    return im

def s_eat(t):
    im = BG_WARM.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It has to eat *almost nonstop...*", 280, 0.0, t, size=84)
    shrew(d, 470, 900, 480, t, chew=0.5 + 0.5 * math.sin(t * 16))
    for i in range(5):
        x = 860 + 60 * math.sin(i * 2.1 + t * 3); y = 640 + i * 110 + 15 * math.cos(t * 4 + i)
        bug(d, x, y, 26)
    caption(d, "...to stay *warm*", 1300, 1.0, t, size=92)
    return im

def s_name(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Its name?", 300, 0.0, t, size=90)
    if t > 0.9:
        panel(d, 520, 900)
        caption(d, "*Sorex miipuvuchi*", 560, 1.0, t, size=92)
        caption(d, "(\"Me-poo-vooch\")", 700, 1.2, t, size=64, fnt=FONT_M)
    shrew(d, 540, 1080, 340, t)
    caption(d, "Ute for *\"tiny\"*", 1300, 2.3, t, size=96)
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Tiny shrew, *big discovery*", 270, 0.05, t, size=80)
    shrew(d, 540, 860, 420, t)
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1100, W - 150, 1260], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1133), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1280, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "McCain et al., Journal of Mammalogy (2026)", 1385, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    pc = [CR[k]["endcard"] for k in ("sanjuan.jpg", "lookalike.jpg") if k in CR and
          ((k == "sanjuan.jpg" and FOREST is not None) or (k == "lookalike.jpg" and LOOK is not None))]
    if pc:
        caption(d, "Photos: " + " · ".join(pc), 1440, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    else:
        caption(d, "Illustrations: Nerd Burps (no free photos of the new species yet)", 1440, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "tiny": s_tiny, "place": s_place, "trap": s_trap, "confirm": s_confirm,
         "eat": s_eat, "name": s_name, "end": s_end}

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
