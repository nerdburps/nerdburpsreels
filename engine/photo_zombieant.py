"""12.31.26 Zombie Ant reel: ants killed by the zombie-ant fungus Ophiocordyceps unilateralis stay clamped to plants
for at least 10 months in the rainforests of Malaysian Borneo, longer than other fungus-killed invertebrates.
Seven censuses over ten months in three 25 m2 plots, plants surveyed up to 2.2 m; >60% of infected specimens were
ants; corpses higher up lasted longer; often clustered in "graveyards".
Q. Q. Koid (Biology Centre, Czech Academy of Sciences), K. M. Yusah (RBG Kew), T. M. Fayle (Queen Mary University
of London), PeerJ (2026), doi:10.7717/peerj.22065.
Photo: engine/photos/12.31.26/hughes.png (a two-panel figure; both panels are used as separate shots).
Adds reusable band() (a zoomed photo strip over a blurred copy, for small or landscape photos), cartoon ant(),
spores() and a census_calendar().
Usage: python3 photo_zombieant.py stills 1.0 9.5 ...   |   python3 photo_zombieant.py video silent.mp4
"""
import math, os, subprocess, sys, json, random
import cv2
import numpy as np
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.31.26")
CR = json.load(open(os.path.join(PD, "credits.json")))
FIG = ph.load(os.path.join(PD, "hughes.png"))
TOP = FIG[0:712]          # ant hanging under a leaf, stalk pointing down, rainforest behind
BOT = FIG[724:1434]       # close-up: dead ant on a leaf vein, stalk from the back of its head
C1 = CR["hughes.png"]["onscreen"]

BG_TOP = ph.blurred_bg(TOP, dark=0.40)
BG_BOT = ph.blurred_bg(BOT, dark=0.40)
BG_JUNGLE = grad((10, 38, 28), (24, 22, 58))
BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_END = grad((40, 28, 80), (14, 18, 42))
PR_END = ph.framed_print(BOT, 560, rot=2)

ANT = (70, 44, 34); ANT_D = (36, 22, 18); LEAF = (70, 150, 70); LEAF_D = (34, 90, 40); FUNG = (226, 170, 110)

# scene starts follow the voiceover's word timings
DUR = {"hook": 4.25, "meet": 2.90, "spore": 3.00, "takeover": 6.35, "grip": 1.20, "stalk": 5.10,
       "borneo": 4.60, "still": 2.30, "height": 2.65, "end": 3.35}
ORDER = ["hook", "meet", "spore", "takeover", "grip", "stalk", "borneo", "still", "height", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def band(im, img, t, dur, y0=540, h=800, z0=1.0, z1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.5), edge=YEL):
    """Zoomed strip of a photo (1080 x h) pasted at y0 over an existing background."""
    ih, iw = img.shape[:2]
    p = ph.smooth(t / dur) if dur > 0 else 1.0
    z = z0 + (z1 - z0) * p
    cw = iw / z; chh = cw * h / W
    if chh > ih:
        chh = ih / z; cw = chh * W / h
    cx = (c0[0] + (c1[0] - c0[0]) * p) * iw; cy = (c0[1] + (c1[1] - c0[1]) * p) * ih
    cx = min(max(cx, cw / 2), iw - cw / 2); cy = min(max(cy, chh / 2), ih - chh / 2)
    crop = img[int(cy - chh / 2):int(cy + chh / 2), int(cx - cw / 2):int(cx + cw / 2)]
    strip = Image.fromarray(cv2.resize(crop, (W, h), interpolation=cv2.INTER_CUBIC))
    im.paste(strip, (0, y0))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, y0 - 6, W, y0], fill=edge + (230,)); d.rectangle([0, y0 + h, W, y0 + h + 6], fill=edge + (230,))
    return im

def ant(d, cx, cy, s, t, a=255, walk=0.0, ang=0.0, stalk=0.0, glow=0.0):
    """Cartoon ant in side view facing right, ~s long. walk animates legs, stalk 0..1 grows a fungal stalk
    from the back of the head, glow tints the body (infection)."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(x, y):
        return (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)
    body = tuple(int(ANT[i] * (1 - glow) + FUNG[i] * glow * 0.8) for i in range(3))
    lw = max(3, int(s * 0.03))
    for i, lx in enumerate((-0.05, 0.05, 0.15)):
        ph_ = math.sin(t * 14 * walk + i * 2.1) * 0.08 * (1 if walk else 0)
        hip = P(lx, 0.02)
        for side in (-1, 1):
            knee = P(lx + 0.10 * side * 0.6 + ph_ * side, -0.10)
            foot = P(lx + 0.18 * side * 0.6 + ph_ * side * 1.5, 0.20)
            d.line([hip, knee, foot], fill=ANT_D + (a,), width=lw, joint="curve")
    def ell(x, y, rx, ry):
        pts = [P(x + rx * math.cos(u), y + ry * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 28)]
        d.polygon(pts, fill=body + (a,), outline=ANT_D + (a,))
    ell(-0.30, 0.0, 0.20, 0.13)   # gaster
    ell(0.05, -0.02, 0.14, 0.07)  # thorax
    ell(0.31, -0.06, 0.12, 0.10)  # head
    d.line([P(0.38, -0.13), P(0.48, -0.30), P(0.60, -0.24)], fill=ANT_D + (a,), width=lw, joint="curve")
    d.line([P(0.41, -0.02), P(0.52, 0.03)], fill=ANT_D + (a,), width=lw + 2)   # jaws
    d.line([P(0.41, 0.02), P(0.50, 0.08)], fill=ANT_D + (a,), width=lw + 2)
    e = P(0.35, -0.09); r = s * 0.022
    d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=(250, 250, 250, a))
    if stalk > 0:
        base = P(0.24, -0.12); top = P(0.24 - 0.10 * stalk, -0.12 - 0.75 * stalk)
        d.line([base, top], fill=FUNG + (a,), width=max(4, int(s * 0.04)))
        if stalk > 0.6:
            k = P(0.24 - 0.06 * stalk, -0.12 - 0.45 * stalk); rr = s * 0.05 * (stalk - 0.6) / 0.4
            d.ellipse([k[0] - rr, k[1] - rr, k[0] + rr, k[1] + rr], fill=(200, 120, 70, a))

SP = [(random.Random(i).uniform(-1, 1), random.Random(i + 99).uniform(0, 1), random.Random(i + 7).uniform(3, 8)) for i in range(70)]
def spores(d, x0, y0, spread, fall, t, a=230, t0=0.0):
    for i, (u, v, r) in enumerate(SP):
        tt = (t - t0) * 0.45 + v
        if tt < 0: continue
        f = (tt % 1.0)
        x = x0 + u * spread * (0.2 + f) + 10 * math.sin(t * 2 + i)
        y = y0 + f * fall
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 190, int(a * (1 - f * 0.6))))

def leaf(d, x, y, wdt, a=255, flip=False):
    s = -1 if flip else 1
    d.chord([x - wdt / 2, y - wdt * 0.22, x + wdt / 2, y + wdt * 0.22], 0, 360, fill=LEAF + (a,), outline=LEAF_D + (a,), width=4)
    d.line([(x - wdt / 2, y), (x + wdt / 2, y)], fill=LEAF_D + (a,), width=4)

def census_calendar(d, x0, y0, t, t0):
    """10 month boxes; 7 survey ticks appear one by one."""
    months = ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10"]
    visits = [0, 1, 3, 4, 6, 8, 9]
    bw, gap = 172, 18
    f = font(FONT_B, 34)
    for i, m in enumerate(months):
        col, row = i % 5, i // 5
        x = x0 + col * (bw + gap); y = y0 + row * (bw + gap + 30)
        d.rounded_rectangle([x, y, x + bw, y + bw], radius=26, fill=(250, 247, 238, 235), outline=(40, 36, 60, 255), width=4)
        d.rectangle([x + 4, y + 4, x + bw - 4, y + 44], fill=(200, 60, 60, 255))
        d.text((x + bw / 2 - f.getlength(m) / 2, y + 2), m, font=f, fill=(255, 255, 255, 255))
        if i in visits:
            k = visits.index(i)
            p = ease((t - t0 - k * 0.28) / 0.25)
            if p > 0:
                cxx, cyy = x + bw / 2, y + 108
                d.line([(cxx - 40 * p, cyy), (cxx - 10 * p, cyy + 32 * p), (cxx + 46 * p, cyy - 36 * p)], fill=(40, 160, 70, 255), width=16, joint="curve")

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(TOP, t, DUR["hook"] + 0.3, z0=1.0, z1=1.08, c0=(0.50, 0.42), c1=(0.50, 0.44))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    caption(d, "Zombie ants hang on for *10 MONTHS*", 290, 0.05, t, size=96)
    panel(d, 1290, 1500) if t > 2.7 else None
    caption(d, "...after they *die!*", 1330, 2.8, t, size=110)
    return im

def s_meet(t):
    im = BG_BOT.copy()
    im = band(im, BOT, t, DUR["meet"] + 0.3, z0=1.0, z1=1.1, c0=(0.42, 0.55), c1=(0.40, 0.5))
    im = ph.shade(im, bottom=False, strength=0.8); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    caption(d, "Meet the fungus that inspired", 290, 0.0, t, size=74)
    caption(d, "*The Last of Us*", 1380, 0.9, t, size=110)
    return im

def s_spore(t):
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "A *spore* lands on an ant...", 290, 0.0, t, size=86)
    d.rounded_rectangle([60, 1140, W - 60, 1180], radius=20, fill=(90, 70, 50, 255))
    ant(d, 540, 1000, 560, t, walk=0.3 if t < 1.0 else 0.0)
    sx, sy = 420, 560 + 280 * ease(t / 0.9)
    if t < 1.6:
        r = 22; d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 236, 190, 255), outline=(150, 110, 60, 255), width=4)
    if t > 1.3:
        p = ease((t - 1.3) / 1.0)
        for j in range(6):
            ang = -math.pi / 2 + (j - 2.5) * 0.45
            x1 = 420 + math.cos(ang) * 200 * p * (0.6 + 0.4 * math.sin(j * 1.7))
            y1 = 860 - math.sin(ang) * 120 * p + 60 * p
            d.line([(420, 860), (x1, y1)], fill=FUNG + (230,), width=6)
        panel(d, 1290, 1480)
        caption(d, "...and *drills inside*", 1320, 1.4, t, size=96)
    return im

def s_takeover(t):
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Then it *takes over*", 290, 0.0, t, size=96)
    # stem with a leaf at the top
    sx = 700
    d.line([(sx, 1260), (sx, 600)], fill=LEAF_D + (255,), width=18)
    leaf(d, sx + 150, 610, 320)
    d.rounded_rectangle([60, 1250, W - 60, 1290], radius=20, fill=(90, 70, 50, 255))
    g = 0.6
    if t < 2.0:        # wander along the ground
        p = ease(t / 2.0); ant(d, 220 + 420 * p, 1200, 300, t, walk=1.0, glow=g)
    elif t < 4.2:      # climb the stem
        p = ease((t - 2.0) / 2.2); ant(d, sx - 40, 1160 - 470 * p, 300, t, walk=1.0, ang=-math.pi / 2, glow=g)
    else:              # bite the leaf
        p = ease((t - 4.2) / 0.6)
        ant(d, sx + 90, 690 + 10 * (1 - p), 300, t, ang=-0.3 * p, glow=g)
        if t > 4.5:
            for j in range(3):
                r = 30 + 40 * ((t * 1.6 + j / 3) % 1)
                d.ellipse([sx + 190 - r, 660 - r, sx + 190 + r, 660 + r], outline=YEL + (int(200 * (1 - (r - 30) / 40)),), width=5)
    steps = [(0.0, "*wanders* off"), (2.0, "*climbs* a plant"), (4.0, "*clamps* its jaws on a leaf")]
    y = 1340
    cur = ([s for s in steps if t >= s[0]] or steps[:1])[-1]
    panel(d, 1320, 1500)
    caption(d, cur[1], 1360, cur[0] + 0.05, t, size=88, maxw=940)
    return im

def s_grip(t):
    im = ph.kenburns(TOP, t, DUR["grip"] + 0.2, z0=1.6, z1=1.9, c0=(0.53, 0.42), c1=(0.53, 0.42))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    p = back(t / 0.3)
    f = font(FONT_B, int(150 * max(0.05, p)))
    for i, w in enumerate(("DEATH", "GRIP")):
        x = (W - f.getlength(w)) / 2; y = 300 + i * 170
        d.text((x + 6, y + 8), w, font=f, fill=(0, 0, 0, 160)); d.text((x, y), w, font=f, fill=YEL + (255,))
    return im

def s_stalk(t):
    im = BG_BOT.copy()
    im = band(im, BOT, t, DUR["stalk"] + 0.3, z0=1.0, z1=1.25, c0=(0.42, 0.6), c1=(0.36, 0.35))
    im = ph.shade(im, bottom=False, strength=0.8); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    caption(d, "The ant dies, and a *stalk* bursts from its *head*", 290, 0.0, t, size=74, maxw=980)
    if t > 2.7:
        spores(d, 470, 560, 380, 760, t, t0=2.7)
        panel(d, 1370, 1545)
        caption(d, "...raining *spores* on new victims", 1395, 2.75, t, size=70, maxw=940)
    return im

def s_borneo(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "In *Borneo,* scientists checked the corpses", 290, 0.0, t, size=76, maxw=960)
    census_calendar(d, 70, 640, t, 1.6)
    if t > 2.4:
        caption(d, "*7 times* over *10 months*", 1240, 2.45, t, size=92)
    return im

def s_still(t):
    im = ph.kenburns(TOP, t, DUR["still"] + 0.3, z0=1.15, z1=1.25, c0=(0.5, 0.45), c1=(0.5, 0.43))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    caption(d, "Many were *still clinging on*", 290, 0.0, t, size=96)
    panel(d, 1300, 1480) if t > 0.9 else None
    caption(d, "at the end!", 1335, 1.0, t, size=100)
    return im

def s_height(t):
    im = BG_JUNGLE.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "The *higher* they hung...", 290, 0.0, t, size=90)
    # height ruler
    x = 170; yb, yt = 1300, 560
    d.line([(x, yb), (x, yt)], fill=(250, 250, 250, 255), width=8)
    f = font(FONT_B, 34)
    for i, lab in enumerate(("0 m", "1 m", "2 m")):
        yy = yb - i * (yb - yt) / 2.2
        d.line([(x - 20, yy), (x + 20, yy)], fill=(250, 250, 250, 255), width=6)
        d.text((x - 140, yy - 22), lab, font=f, fill=(250, 250, 250, 255))
    d.line([(560, yb), (560, yt)], fill=LEAF_D + (255,), width=16)
    for j, (yy, bar) in enumerate(((1180, 0.30), (930, 0.62), (680, 1.0))):
        leaf(d, 680, yy, 240)
        ant(d, 650, yy + 55, 140, t, ang=math.pi)
        p = ease((t - 0.4 - j * 0.3) / 0.6)
        d.rounded_rectangle([820, yy - 22, 820 + 210 * bar * p, yy + 22], radius=20, fill=YEL + (255,))
    if t > 1.0:
        caption(d, "...the *longer* they lasted", 1380, 1.05, t, size=90)
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Zombies with a *death grip*", 270, 0.05, t, size=82)
    ph.place(im, PR_END, 540, 720, scale=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1100, W - 150, 1260], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1133), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1280, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Koid, Yusah & Fayle, PeerJ (2026) · Queen Mary Univ. of London", 1385, 0.5, t, size=28, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photo: " + CR["hughes.png"]["endcard"] + " · Diagrams: Nerd Burps", 1440, 0.6, t, size=23, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "spore": s_spore, "takeover": s_takeover, "grip": s_grip, "stalk": s_stalk,
         "borneo": s_borneo, "still": s_still, "height": s_height, "end": s_end}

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
