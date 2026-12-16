"""12.16.26 PlesioVomit reel: fossil plesiosaur vomit (regurgitalites) found in drill cores off Norway.
Real photos for the story beats (engine/photos/12.16.26/credits.json), cartoon diagrams for the drill core,
clump sizes and the feed-then-vomit behaviour. Cue times come from the voiceover's word timings.
Usage: python3 photo_plesiovomit.py stills 1.0 9.5 ...   |   python3 photo_plesiovomit.py video silent.mp4
"""
import math, os, subprocess, sys, json, random
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, bubbles, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.16.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

def opt(name):
    p = os.path.join(PD, name)
    return ph.load(p) if name in CR and os.path.exists(p) else None

EXH = ph.load(os.path.join(PD, "plesiosaur_exhibit.jpg"))   # 1280x960, Oxford museum case
BEL = opt("belemnite.jpg")
CRI = opt("crinoid.jpg")
C_EXH = CR["plesiosaur_exhibit.jpg"]["onscreen"]

BG_EXH = ph.blurred_bg(EXH, dark=0.5)
BG_DEEP = grad((14, 64, 96), (8, 22, 44))
PR_BEL = ph.framed_print(BEL, 520, rot=4) if BEL is not None else None
PR_CRI = ph.framed_print(CRI, 420, rot=-5) if CRI is not None else None

# cue times (s), from ElevenLabs word timings / silencedetect
DUR = {"hook": 4.45, "cores": 3.85, "clumps": 5.05, "inside": 5.88, "suspect": 4.62, "behave": 6.23,
       "first": 3.28, "end": 3.4}
ORDER = ["hook", "cores", "clumps", "inside", "suspect", "behave", "first", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
def L(k, gt):  # global cue -> local scene time
    return gt - STARTS[k]

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
random.seed(7)
def blob_pts(cx, cy, r, n=22, seed=1, wob=0.16):
    rnd = random.Random(seed)
    offs = [1 + rnd.uniform(-wob, wob) for _ in range(n)]
    return [(cx + r * o * math.cos(2 * math.pi * i / n), cy + r * 0.82 * o * math.sin(2 * math.pi * i / n)) for i, o in enumerate(offs)]

def vomit_clump(d, cx, cy, r, seed=1, a=255):
    """A lumpy fossil pellet packed with shell bits."""
    d.polygon(blob_pts(cx + r * 0.05, cy + r * 0.08, r, seed=seed), fill=(40, 30, 24, int(a * 0.5)))
    d.polygon(blob_pts(cx, cy, r, seed=seed), fill=(150, 132, 104, a), outline=(90, 76, 58, a))
    rnd = random.Random(seed + 10)
    for _ in range(int(10 + r / 12)):
        ang = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, r * 0.7)
        x, y = cx + rr * math.cos(ang), cy + rr * 0.8 * math.sin(ang)
        s = rnd.uniform(r * 0.06, r * 0.16)
        kind = rnd.random()
        col = (235, 228, 210, a) if kind < 0.6 else (200, 190, 170, a)
        if kind < 0.45:
            d.pieslice([x - s, y - s, x + s, y + s], 200, 340, fill=col, outline=(110, 96, 76, a))
        elif kind < 0.75:
            d.line([x - s, y - s * 0.3, x + s, y + s * 0.3], fill=col, width=max(3, int(s * 0.35)))
        else:
            d.ellipse([x - s * 0.5, y - s * 0.5, x + s * 0.5, y + s * 0.5], fill=col, outline=(110, 96, 76, a), width=2)

def clam(d, cx, cy, s, a=255):
    d.pieslice([cx - s, cy - s * 0.9, cx + s, cy + s * 0.9], 180, 360, fill=(240, 226, 196, a), outline=(120, 100, 70, a), width=5)
    for k in range(-3, 4):
        d.line([cx, cy, cx + k * s * 0.28, cy - s * 0.85], fill=(160, 136, 100, a), width=4)
    d.rectangle([cx - s * 0.25, cy - 4, cx + s * 0.25, cy + s * 0.18], fill=(200, 180, 150, a))

def worm_tube(d, cx, cy, s, a=255):
    pts = [(cx - s + i * s / 10, cy + s * 0.35 * math.sin(i / 3.2)) for i in range(21)]
    d.line(pts, fill=(120, 96, 70, a), width=int(s * 0.36))
    d.line(pts, fill=(236, 222, 200, a), width=int(s * 0.26))
    x, y = pts[-1]
    d.ellipse([x - s * 0.15, y - s * 0.15, x + s * 0.15, y + s * 0.15], fill=(90, 70, 50, a))

def sea_lily(d, cx, cy, s, a=255):
    d.line([cx, cy + s, cx, cy - s * 0.2], fill=(180, 120, 160, a), width=int(s * 0.12))
    for i in range(6):
        y = cy + s * 0.9 - i * s * 0.2
        d.line([cx - s * 0.08, y, cx + s * 0.08, y], fill=(120, 70, 110, a), width=3)
    for k in range(7):
        ang = math.radians(-160 + k * 23)
        x2, y2 = cx + s * 0.75 * math.cos(ang), cy - s * 0.2 + s * 0.75 * math.sin(ang)
        d.line([cx, cy - s * 0.2, x2, y2], fill=(220, 150, 200, a), width=int(s * 0.09))
        d.ellipse([x2 - 7, y2 - 7, x2 + 7, y2 + 7], fill=(220, 150, 200, a))
    d.ellipse([cx - s * 0.18, cy - s * 0.38, cx + s * 0.18, cy - s * 0.02], fill=(200, 130, 180, a))

def belemnite(d, cx, cy, s, a=255):
    d.polygon([(cx - s, cy - s * 0.16), (cx + s * 0.6, cy - s * 0.13), (cx + s, cy), (cx + s * 0.6, cy + s * 0.13), (cx - s, cy + s * 0.16)],
              fill=(196, 140, 80, a), outline=(110, 70, 30, a))
    d.line([cx - s * 0.9, cy, cx + s * 0.7, cy], fill=(230, 180, 120, a), width=4)

def plesio(d, cx, cy, s, t, a=255, flip=False):
    """Simple cartoon plesiosaur silhouette (body, long neck, 4 flippers)."""
    f = -1 if flip else 1
    col = (70, 120, 120, a); dark = (40, 80, 84, a)
    sw = math.sin(t * 3) * 0.15
    for fx, fy, ang in [(0.35, 0.18, 30 + 20 * sw * 50), (-0.4, 0.2, 150 - 20 * sw * 50)]:
        x0, y0 = cx + f * fx * s, cy + fy * s
        x1 = x0 + f * 0.45 * s * math.cos(math.radians(ang)); y1 = y0 + 0.3 * s * math.sin(math.radians(abs(ang)))
        d.line([x0, y0, x1, y1], fill=dark, width=int(0.14 * s))
    d.ellipse([cx - 0.6 * s, cy - 0.25 * s, cx + 0.6 * s, cy + 0.28 * s], fill=col)
    d.polygon([(cx - f * 0.55 * s, cy), (cx - f * 1.0 * s, cy + 0.08 * s), (cx - f * 0.55 * s, cy + 0.12 * s)], fill=col)
    neck = [(cx + f * (0.5 + i * 0.07) * s, cy - 0.05 * s - math.sin(i / 10 * 1.4) * 0.45 * s) for i in range(11)]
    d.line(neck, fill=col, width=int(0.14 * s), joint="curve")
    hx, hy = neck[-1]
    d.ellipse([hx - 0.12 * s, hy - 0.08 * s, hx + 0.14 * s, hy + 0.07 * s], fill=col)
    d.ellipse([hx + f * 0.02 * s - 6, hy - 0.04 * s - 6, hx + f * 0.02 * s + 6, hy - 0.04 * s + 6], fill=(250, 250, 250, a))
    return hx, hy

# ---------------- scenes ----------------
SKEL = (0.72, 0.30)   # long-necked skeleton cast, top right of the museum case

def s_hook(t):
    im = ph.kenburns(EXH, t, DUR["hook"], z0=1.0, z1=1.12, c0=(0.62, 0.42), c1=(0.68, 0.36))
    im = ph.shade(im, strength=1.05)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Scientists found", 290, 0.0, t, size=70, fnt=FONT_M)
    caption(d, "*SEA MONSTER VOMIT*", 385, 1.4, t, size=104, maxw=1000)
    caption(d, "...from the *Jurassic!*", 1380, 2.85, t, size=86)
    ph.credit(d, C_EXH)
    return im

def s_cores(t):
    im = BG_DEEP.copy(); d = ImageDraw.Draw(im, "RGBA")
    # sea surface + seabed layers
    d.rectangle([0, 700, W, 760], fill=(40, 120, 170, 255))
    for i, c in enumerate([(120, 100, 76), (150, 126, 92), (98, 84, 70), (170, 146, 110), (110, 92, 74)]):
        y0 = 1000 + i * 110
        d.rectangle([0, y0, W, y0 + 110], fill=c + (255,))
        for x in range(0, W, 46):
            d.ellipse([x + (i * 17) % 40, y0 + 40, x + 10 + (i * 17) % 40, y0 + 50], fill=(0, 0, 0, 40))
    bubbles(d, t, n=10, alpha=60)
    # rig
    d.rectangle([380, 560, 700, 600], fill=(230, 230, 236, 255))
    d.polygon([(470, 560), (540, 420), (610, 560)], outline=(230, 230, 236, 255), fill=None, width=8)
    for x in (400, 680):
        d.rectangle([x - 10, 600, x + 10, 1000], fill=(200, 200, 210, 255))
    # drill string grows down
    p = ease(t / 1.6)
    dy = 600 + p * 800
    d.rectangle([530, 600, 550, dy], fill=(250, 210, 60, 255))
    # core sample pops out to the side
    pc = back((t - 1.7) / 0.5)
    if pc > 0:
        x0, y0 = 780, 760
        hgt = 440 * clamp(pc)
        d.rounded_rectangle([x0, y0, x0 + 150, y0 + hgt], radius=30, fill=(160, 140, 108, 255), outline=(250, 250, 250, 255), width=5)
        if pc > 0.8:
            vomit_clump(d, x0 + 75, y0 + 260, 52, seed=3)
        label_y = y0 + hgt + 20
        ph.label_tag(d, x0 + 75, min(label_y, 1240), "ROCK CORE", clamp(pc), size=34)
    caption(d, "Hidden in *rock cores*", 290, 0.05, t, size=88)
    if t > 1.5:
        panel(d, 1320 - 30, 1540)
        caption(d, "drilled under the seabed off *Norway*", 1330, 1.55, t, size=62, maxw=900)
    return im

def s_clumps(t):
    im = BG_EXH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    # count up to 20+
    n = int(min(20, max(0, (t - 0.1) / 1.2 * 20)))
    caption(d, f"*{n}{'+' if n >= 20 else ''}* clumps", 290, 0.0, t, size=110)
    caption(d, "of fossil puke", 430, 0.6, t, size=72, fnt=FONT_M)
    # walnut -> mango (2.56 s = "walnut", 3.75 s = "mango")
    pw = back((t - 2.7) / 0.4)
    if pw > 0:
        vomit_clump(d, 290, 960, 95 * clamp(pw, 0, 1.2), seed=5)
        ph.label_tag(d, 290, 1130, "WALNUT", clamp(pw), size=44)
    pm = back((t - 3.7) / 0.45)
    if pm > 0:
        vomit_clump(d, 720, 930, 215 * clamp(pm, 0, 1.15), seed=9)
        ph.label_tag(d, 720, 1200, "MANGO", clamp(pm), size=44)
    if t > 2.7:
        caption(d, "Walnut-size to *mango-size*", 1380, 2.7, t, size=72, maxw=960)
    ph.credit(d, C_EXH + " (blurred)")
    return im

def s_inside(t):
    im = BG_EXH.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "What's *inside?*", 280, 0.0, t, size=100)
    items = [(1.04, "Clam shells", clam), (2.04, "Worm tubes", worm_tube), (2.88, "Sea lilies", sea_lily), (3.76, "Belemnites", belemnite)]
    slots = [(290, 640), (790, 640), (290, 1060), (790, 1060)]
    show_photo = None
    for i, (c, lab, fn) in enumerate(items):
        p = back((t - c) / 0.4)
        if p <= 0: continue
        x, y = slots[i]
        a = int(255 * clamp(p))
        d.rounded_rectangle([x - 220, y - 190, x + 220, y + 190], radius=36, fill=(250, 246, 236, int(a * 0.92)))
        fn(d, x, y - 20, 110 * clamp(p, 0, 1.1), a=a)
        f = font(FONT_B, 46); tw = f.getlength(lab)
        d.text((x - tw / 2, y + 110), lab, font=f, fill=INK + (a,))
    # real photo of a fossil on top while it is named
    if PR_CRI is not None and 2.88 <= t < 3.76:
        show_photo = ("cri", t - 2.88)
    if PR_BEL is not None and t >= 3.76:
        show_photo = ("bel", t - 3.76)
    if show_photo:
        k, lt = show_photo
        pr = PR_CRI if k == "cri" else PR_BEL
        pa = ease(lt / 0.25)
        im = ph.place(im, pr, 540, 900, scale=0.9 + 0.05 * ease(lt / 1.5), alpha=pa)
        d = ImageDraw.Draw(im, "RGBA")
        ph.credit(d, CR["crinoid.jpg" if k == "cri" else "belemnite.jpg"]["onscreen"])
        tag = "A fossil sea lily (crinoid)" if k == "cri" else "A Jurassic belemnite fossil"
        ph.label_tag(d, 540, 1330, tag, pa, size=40)
    if t > 3.76:
        caption(d, "squid-like animals", 1440, 3.9, t, size=44, fnt=FONT_M, col=(220, 225, 240))
    return im

def s_suspect(t):
    im = ph.kenburns(EXH, t, DUR["suspect"], z0=1.55, z1=1.7, c0=SKEL, c1=(SKEL[0], SKEL[1] + 0.02))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "The prime *suspect?*", 290, 0.0, t, size=96)
    pr = (t - 1.3) / 0.6
    if pr > 0:
        ph.ring(d, 560, 860, 360, pr, t)
        ph.label_tag(d, 540, 1230, "A long-necked PLESIOSAUR", clamp(pr), size=48)
    if t > 3.3:
        panel(d, 1340, 1530)
        caption(d, "up to *8 meters* long", 1375, 3.3, t, size=80)
    ph.credit(d, C_EXH + " · fossil cast")
    return im

def s_behave(t):
    # 0.0 scooped shellfish (deep) -> 2.6 swam toward shore -> 4.1 threw up
    im = grad((40, 150, 190), (10, 40, 80)).copy(); d = ImageDraw.Draw(im, "RGBA")
    # sloping seabed: deep on left, shore on right
    sea_top = 560
    d.rectangle([0, sea_top - 6, W, sea_top + 6], fill=(200, 240, 255, 200))
    d.polygon([(0, 1450), (560, 1400), (880, 1060), (W, 900), (W, H), (0, H)], fill=(196, 172, 120, 255))
    d.polygon([(880, 1060), (W, 900), (W, 940), (900, 1090)], fill=(226, 206, 150, 255))
    for x, y in [(120, 1430), (220, 1425), (330, 1418), (420, 1410)]:
        clam(d, x, y, 26)
    bubbles(d, t, n=12, alpha=60)
    # plesiosaur path
    if t < 2.6:
        p = ease(t / 2.2); x, y = 220 + 120 * p, 1270
    else:
        p = ease((t - 2.6) / 1.3); x, y = 340 + 260 * p, 1270 - 300 * p
    hx, hy = plesio(d, x, y, 200, t)
    if t > 4.1:
        q = (t - 4.1)
        for j in range(5):
            r = 20 + 6 * j
            yy = hy + 40 + min(q, 1.2) * 150 + j * 26
            if yy < 1250:
                vomit_clump(d, hx + 20 + j * 8, yy, r * 0.6, seed=20 + j)
        f = font(FONT_B, 92); s = "BLEURGH!"
        pa = back((t - 4.1) / 0.35)
        if pa > 0:
            d.text((hx - 360, hy - 210), s, font=f, fill=YEL + (int(255 * clamp(pa)),))
    caption(d, "It probably *scooped shellfish* off the sea floor", 285, 0.0, t, size=62, maxw=960)
    if t > 2.6:
        ph.label_tag(d, 900, 820, "SHORE", clamp((t - 2.6) / 0.3), size=36)
    if t > 4.1:
        panel(d, 1330, 1540)
        caption(d, "and threw up the shells it *couldn't digest*", 1355, 4.1, t, size=60, maxw=920)
    return im

def s_first(t):
    im = ph.kenburns(EXH, t, DUR["first"], z0=1.1, z1=1.2, c0=(0.5, 0.45), c1=(0.52, 0.42))
    im = ph.shade(im, strength=1.25)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "The *first* plesiosaur vomit", 300, 0.0, t, size=92, maxw=960)
    caption(d, "ever identified!", 610, 0.6, t, size=80)
    caption(d, "Knaust, Geological Magazine (2026)", 1440, 0.9, t, size=38, fnt=FONT_M, col=(215, 215, 235))
    ph.credit(d, C_EXH)
    return im

def s_end(t):
    im = BG_EXH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Jurassic *sea monster* snack leftovers", 280, 0.05, t, size=66, maxw=960)
    for j, (x, y, r, sd) in enumerate([(330, 820, 110, 5), (700, 790, 170, 9), (520, 1000, 80, 12)]):
        vomit_clump(d, x, y + 8 * math.sin(t * 1.5 + j), r, seed=sd)
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1180, W - 150, 1340], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1213), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1360, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Knaust, Geological Magazine (2026), doi:10.1017/S0016756826100806", 1450, 0.5, t, size=26, fnt=FONT_M, col=(190, 190, 215), maxw=980)
    caption(d, END_CREDITS, 1500, 0.6, t, size=24, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

END_CREDITS = "Photos: " + " · ".join(CR[k]["short"] for k in CR if os.path.exists(os.path.join(PD, k)))

FUNCS = {"hook": s_hook, "cores": s_cores, "clumps": s_clumps, "inside": s_inside, "suspect": s_suspect,
         "behave": s_behave, "first": s_first, "end": s_end}
XF = 0.2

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
