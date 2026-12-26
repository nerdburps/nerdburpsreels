"""12.26.26 Worm reel: the roundworm that throws away 61% of its DNA.
Gonzalez de la Rosa, P., Strand, L. G., Stevens, L., ... Pires-daSilva, A., Villeneuve, A. M. & Blaxter, M.,
"Massive programmed DNA elimination during embryogenesis in the trioecious nematode Auanema rhodense",
PNAS 123(51) (2026), doi:10.1073/pnas.2632821123. University of Warwick, Wellcome Sanger Institute, Stanford.
Facts used: ~61% of the genome removed in body cells; starts at the 12-cell stage; 28 cuts turn 7 chromosomes
into 14; by ~30 cells only 2 cells keep the full genome (thought to give rise to eggs and sperm); relatives
remove 0.6% (Oscheius tipulae) to 0.7-2.3% (three Caenorhabditis species); the reason is unknown.
Real photos (engine/photos/12.26.26/credits.json, all NASA/KSC, public domain) show C. elegans, a relative
(no freely licensed photo of Auanema exists; labelled on screen). Cartoon diagrams for cells, chromosomes,
cuts and the 61% bar.
Adds reusable cell(), helix(), chromosome() (segmented bar with discard parts) and scissors_tick().
Usage: python3 photo_worm.py stills 1.0 9.5 ...   |   python3 photo_worm.py video silent.mp4
"""
import math, os, subprocess, sys, json, random
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.26.26")
CR = json.load(open(os.path.join(PD, "credits.json")))
BLUE = ph.load(os.path.join(PD, "worm_blue.jpg"))
RED = ph.load(os.path.join(PD, "worms_red.jpg"))
ONE = ph.load(os.path.join(PD, "worm_single.jpg"))
PET = ph.load(os.path.join(PD, "petri.jpg"))
C = {k: CR[k + ".jpg"]["onscreen"] for k in ["worm_blue", "worms_red", "worm_single", "petri"]}

BG_LAB = grad((26, 22, 60), (12, 10, 30))
BG_END = ph.blurred_bg(RED, dark=0.35)
PR_BLUE = ph.framed_print(BLUE, 640, rot=-2)
GREEN = (110, 215, 170)
GREY = (120, 118, 140)

DUR = {"hook": 5.0, "body": 4.25, "name": 4.35, "embryo": 5.6, "split": 2.35, "toss": 3.65,
       "keep": 4.5, "rel": 2.7, "why": 2.7, "end": 3.5}
ORDER = ["hook", "body", "name", "embryo", "split", "toss", "keep", "rel", "why", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

# ---------- reusable cartoon pieces ----------
def helix(d, cx, cy, w, h, a=255, col=YEL, t=0.0, width=5):
    """Tiny DNA double helix, horizontal, centred at (cx, cy)."""
    n = 28
    pts1, pts2 = [], []
    for i in range(n + 1):
        x = cx - w / 2 + w * i / n
        ph_ = i / n * math.pi * 3 + t * 2
        pts1.append((x, cy + h / 2 * math.sin(ph_)))
        pts2.append((x, cy - h / 2 * math.sin(ph_)))
    for i in range(0, n + 1, 3):
        d.line([pts1[i], pts2[i]], fill=(255, 255, 255, int(a * 0.6)), width=2)
    d.line(pts1, fill=col + (a,), width=width)
    d.line(pts2, fill=(130, 200, 255, a), width=width)

def cell(d, cx, cy, r, a=255, fill=GREEN, glow=0.0):
    if glow > 0:
        for k in range(4, 0, -1):
            rr = r + k * 9 * glow
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=YEL + (int(30 * glow),))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill + (int(a * 0.85),), outline=(255, 255, 255, int(a * 0.8)), width=3)
    rn = r * 0.38
    d.ellipse([cx - rn, cy - rn, cx + rn, cy + rn], fill=(40, 30, 80, int(a * 0.7)))

SEG = [0.08, 0.195, 0.45, 0.195, 0.08]      # end | keep | middle (discard) | keep | end
KEEP = [False, True, False, True, False]

def chromosome(d, x0, y, w, h, a=255, gap=0.0, drop=0.0, discard_col=None, idx=0):
    """A segmented chromosome bar. gap = spacing (px) opened between segments; drop = 0..1 for the discarded
    parts falling and fading; discard_col colours the parts that get thrown away."""
    x = x0
    tot = w - gap * 4
    for i, s in enumerate(SEG):
        sw = tot * s
        if KEEP[i]:
            d.rounded_rectangle([x, y, x + sw, y + h], radius=h // 2, fill=YEL + (a,))
        else:
            col = discard_col or YEL
            aa = int(a * (1 - drop))
            if aa > 0:
                dy = drop * drop * 380 + drop * 40 * math.sin(idx + i)
                d.rounded_rectangle([x, y + dy, x + sw, y + h + dy], radius=h // 2, fill=col + (aa,))
        x += sw + gap

def scissors_tick(d, x, y, h, p):
    if p <= 0: return
    a = int(255 * clamp(p))
    d.line([x, y - 14, x, y + h + 14], fill=(255, 80, 90, a), width=6)
    d.polygon([(x - 10, y - 26), (x + 10, y - 26), (x, y - 12)], fill=(255, 80, 90, a))

def bars(d, y0, spacing, h, w=860, gap=0.0, drop=0.0, discard_col=None, a=255, cuts=0.0):
    x0 = (W - w) / 2
    for i in range(7):
        y = y0 + i * spacing
        chromosome(d, x0, y, w, h, a=a, gap=gap, drop=drop, discard_col=discard_col, idx=i)
        if cuts > 0:
            tot = w - gap * 4
            cx = x0
            for j in range(4):
                cx += tot * SEG[j] + (gap if j else 0)
                k = i * 4 + j
                scissors_tick(d, cx + gap / 2, y, h, cuts * 28 - k)

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(BLUE, t, DUR["hook"], z0=1.05, z1=1.22, c0=(0.36, 0.5), c1=(0.37, 0.5))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "This tiny worm throws away *most of its own DNA*", 270, 0.05, t, size=80, maxw=980)
    caption(d, "...on *purpose!*", 1360, 3.7, t, size=96)
    ph.credit(d, C["worm_blue"])
    return im

CELL_POS = [(270 + 270 * (i % 3), 600 + 250 * (i // 3)) for i in range(9)]
def s_body(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Almost every cell in *your body*", 270, 0.05, t, size=74, maxw=980)
    for i, (x, y) in enumerate(CELL_POS):
        p = back((t - 0.3 - i * 0.08) / 0.4)
        if p <= 0: continue
        r = 100 * p
        cell(d, x, y, r, fill=(240, 150, 160))
        if t > 1.5:
            q = ease((t - 1.5 - i * 0.05) / 0.4)
            helix(d, x, y, 120 * q, 34, a=int(255 * q), t=t)
    caption(d, "carries the *same full set* of DNA", 1300, 1.6, t, size=66, maxw=960)
    return im

def s_name(t):
    im = ph.kenburns(RED, t, DUR["name"], z0=1.0, z1=1.12, c0=(0.55, 0.55), c1=(0.5, 0.5))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "But in a roundworm called", 270, 0.05, t, size=64, fnt=FONT_M)
    caption(d, "*Auanema rhodense*", 360, 0.9, t, size=92, maxw=1000)
    caption(d, "that changes *fast!*", 1360, 2.8, t, size=84)
    ph.label_tag(d, 540, 1480, "Shown: its cousin C. elegans", ease((t - 1.6) / 0.4), size=34)
    ph.credit(d, C["worms_red"])
    return im

def embryo(d, cx, cy, n, R, t, appear_t=0.0, glow_idx=(), dim=False):
    rnd = random.Random(7)
    pts = []
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        rr = R * math.sqrt((i + 0.5) / n)
        th = i * golden
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.85))
    r = R / math.sqrt(n) * 0.95
    d.ellipse([cx - R - r - 14, cy - R * 0.85 - r - 14, cx + R + r + 14, cy + R * 0.85 + r + 14],
              outline=(255, 255, 255, 90), width=4)
    for i, (x, y) in enumerate(pts):
        p = back((t - appear_t - i * 0.06) / 0.35) if appear_t is not None else 1
        if p <= 0: continue
        g = 1.0 if i in glow_idx else 0.0
        fill = YEL if g else (GREY if dim else GREEN)
        cell(d, x, y, r * p, fill=fill, glow=g * (0.7 + 0.3 * math.sin(t * 4)))

def s_embryo(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "When the embryo is just *12 cells*...", 270, 0.1, t, size=70, maxw=980)
    embryo(d, 540, 700, 12, 190, t, appear_t=0.3)
    if t > 2.2:
        a = int(255 * ease((t - 2.2) / 0.3))
        bars(d, 960, 34, 22, a=a, cuts=clamp((t - 2.6) / 2.2))
        n = int(clamp((t - 2.6) / 2.2) * 28 + 0.0001)
        ph.label_tag(d, 540, 1210 + 2, f"{n} cuts", ease((t - 2.6) / 0.3), size=40)
    caption(d, "it cuts its chromosomes in *28 places*", 1330, 2.45, t, size=62, maxw=960)
    return im

def s_split(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*7* chromosomes...", 270, 0.0, t, size=88)
    q = ease((t - 0.9) / 0.5)
    col = tuple(int(YEL[i] + (GREY[i] - YEL[i]) * q) for i in range(3))
    bars(d, 600, 62, 34, gap=34 * q, discard_col=col)
    caption(d, "become *14!*", 1250, 1.0, t, size=110)
    return im

def s_toss(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "About", 270, 0.0, t, size=60, fnt=FONT_M)
    p = ease((t - 0.15) / 1.2)
    if t > 0.15:
        f = font(FONT_B, 170); s = f"{int(round(61 * p))}%"
        d.text(((W - f.getlength(s)) / 2 + 5, 345 + 6), s, font=f, fill=(0, 0, 0, 140))
        d.text(((W - f.getlength(s)) / 2, 345), s, font=f, fill=YEL + (255,))
    caption(d, "of its DNA...", 560, 0.6, t, size=60, fnt=FONT_M)
    col = GREY
    bars(d, 700, 44, 26, gap=34, discard_col=col, drop=clamp((t - 2.2) / 1.2))
    # bin
    bx, by = 540, 1080
    d.polygon([(bx - 95, by), (bx + 95, by), (bx + 75, by + 150), (bx - 75, by + 150)], fill=(70, 68, 95, 255), outline=(200, 200, 220, 255))
    d.rounded_rectangle([bx - 110, by - 22, bx + 110, by], radius=8, fill=(90, 88, 120, 255))
    for k in (-40, 0, 40):
        d.line([bx + k, by + 20, bx + k * 0.8, by + 130], fill=(150, 150, 175, 255), width=6)
    caption(d, "gets *thrown out!*", 1330, 2.6, t, size=96)
    return im

def s_keep(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Only *2 cells* keep the full copy", 270, 0.1, t, size=74, maxw=980)
    embryo(d, 540, 790, 30, 290, t, appear_t=None, glow_idx=(3, 11) if t > 0.4 else (), dim=t > 0.4)
    caption(d, "the ones thought to become *eggs and sperm*", 1300, 2.28, t, size=62, maxw=960)
    return im

def s_rel(t):
    im = ph.kenburns(ONE, t, DUR["rel"], z0=1.0, z1=1.1, c0=(0.48, 0.48), c1=(0.5, 0.5))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Its relatives toss out", 270, 0.0, t, size=66, fnt=FONT_M)
    caption(d, "*less than 3%*", 370, 0.4, t, size=110)
    pa = ease((t - 0.3) / 0.4)
    if pa > 0:
        panel(d, 1080, 1440, int(205 * pa))
        a = int(255 * pa); f = font(FONT_B, 40); fm = font(FONT_M, 36)
        x0, x1 = 90, W - 90
        d.text((x0, 1110), "Auanema rhodense", font=f, fill=WHITE + (a,))
        d.text((x1 - f.getlength("61%"), 1110), "61%", font=f, fill=YEL + (a,))
        d.rounded_rectangle([x0, 1170, x1, 1210], radius=20, fill=(255, 255, 255, int(a * 0.15)))
        d.rounded_rectangle([x0, 1170, x0 + (x1 - x0) * 0.61 * ease((t - 0.5) / 0.8), 1210], radius=20, fill=YEL + (a,))
        d.text((x0, 1250), "Related worms", font=fm, fill=WHITE + (a,))
        d.text((x1 - fm.getlength("0.6-2.3%"), 1250), "0.6-2.3%", font=fm, fill=YEL + (a,))
        d.rounded_rectangle([x0, 1305, x1, 1345], radius=20, fill=(255, 255, 255, int(a * 0.15)))
        d.rounded_rectangle([x0, 1305, x0 + max(40, (x1 - x0) * 0.023), 1345], radius=20, fill=YEL + (a,))
    ph.credit(d, C["worm_single"])
    return im

def s_why(t):
    im = ph.kenburns(PET, t, DUR["why"], z0=1.0, z1=1.12, c0=(0.55, 0.5), c1=(0.52, 0.5))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Scientists still don't know", 270, 0.0, t, size=70, maxw=980)
    caption(d, "*WHY!*", 380, 1.5, t, size=170)
    ph.credit(d, C["petri"])
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A worm that deletes *61%* of its DNA", 270, 0.05, t, size=62, maxw=1000)
    ph.place(im, PR_BLUE, 540, 760 + 8 * math.sin(t * 1.5), scale=0.92 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1130, W - 150, 1290], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1163), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1310, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Gonzalez de la Rosa et al., PNAS (2026)", 1410, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: NASA/Kennedy Space Center (public domain), C. elegans", 1470, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "body": s_body, "name": s_name, "embryo": s_embryo, "split": s_split,
         "toss": s_toss, "keep": s_keep, "rel": s_rel, "why": s_why, "end": s_end}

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
