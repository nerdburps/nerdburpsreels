"""12.21.26 Static reel: why does static electricity "pick a side" when two grains of the same material touch?
ISTA (Institute of Science and Technology Austria) levitated a single silica glass grain with sound, bounced it on a plate
of the same material and measured its charge to ~500 electrons. The tie-breaker: "adventitious carbon", a thin layer of
carbon-based molecules from the air (a single monolayer already matters). Baking/plasma-cleaning it off made the grain
reliably charge negative against untreated surfaces; the layer comes back over about a day.
Grosjean ... Waitukaitis, "Adventitious carbon breaks symmetry in oxide contact electrification", Nature (2026),
doi:10.1038/s41586-025-10088-w.
Real photos (engine/photos/12.21.26/credits.json): Galunggung 1982 volcanic lightning (USGS, public domain), plus
optional acoustic levitation (Argonne/DOE, PD) and Rinjani 1994 lightning (Oliver Spalt, CC BY 2.0) when downloaded.
Cartoon diagrams for the colliding grains, the levitator, the electron counter, the carbon layer and baking.
Adds reusable grain() (a glassy grain with +/- charge signs) and levitator() (speaker + standing sound waves).
Usage: python3 photo_static.py stills 1.0 9.5 ...   |   python3 photo_static.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.21.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

def opt(name):
    p = os.path.join(PD, name)
    return ph.load(p) if os.path.exists(p) and name in CR else None

GAL = ph.load(os.path.join(PD, "galunggung.jpg"))     # 1000x667, USGS 1982
LEV = opt("levitation_argonne.jpg")                   # optional
RIN = opt("rinjani.jpg")                              # optional
C_GAL = CR["galunggung.jpg"]["onscreen"]
C_LEV = CR["levitation_argonne.jpg"]["onscreen"] if LEV is not None else ""
C_RIN = CR["rinjani.jpg"]["onscreen"] if RIN is not None else ""

BG_GAL = ph.blurred_bg(GAL, dark=0.45)
BG_LAB = ph.blurred_bg(GAL, dark=0.72, tint=(40, 40, 120))
PR_GAL = ph.framed_print(GAL, 960, rot=-2)
PR_GAL2 = ph.framed_print(GAL, 900, rot=1.5)
PR_LEV = ph.framed_print(LEV, 940, rot=-1.5) if LEV is not None else None
PR_RIN = ph.framed_print(RIN, 900, rot=2) if RIN is not None else None
PR_GAL_S = ph.framed_print(GAL, 560, rot=-3)

GLASS = (170, 215, 235)
GLASS_D = (90, 140, 170)
POS = (255, 110, 90)
NEG = (110, 190, 255)
CARB = (60, 60, 64)

# scene lengths (s), matched to the voiceover's word timings / silences
DUR = {"hook": 2.55, "same": 4.65, "decades": 2.85, "team": 2.50, "lev": 5.35, "count": 3.25,
       "culprit": 1.85, "carbon": 4.30, "bake": 3.25, "volcano": 3.60, "end": 4.10}
ORDER = ["hook", "same", "decades", "team", "lev", "count", "culprit", "carbon", "bake", "volcano", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
def grain(d, cx, cy, r, t, charge=0, a=255, coat=0.0, signs_p=1.0, seed=0):
    """A glassy, slightly lumpy grain. charge +n/-n draws n signs; coat 0..1 draws a dark carbon skin."""
    pts = []
    for i in range(28):
        ang = i / 28 * 2 * math.pi
        rr = r * (1 + 0.07 * math.sin(3 * ang + seed) + 0.05 * math.sin(5 * ang + seed * 2))
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    if coat > 0:
        cw = int(4 + 10 * coat)
        d.polygon(pts, fill=GLASS + (a,), outline=CARB + (int(a * coat),), width=cw)
    else:
        d.polygon(pts, fill=GLASS + (a,), outline=GLASS_D + (a,), width=6)
    d.ellipse([cx - r * 0.55, cy - r * 0.6, cx - r * 0.1, cy - r * 0.25], fill=(255, 255, 255, int(a * 0.55)))
    n = abs(charge)
    if n and signs_p > 0:
        col = POS if charge > 0 else NEG
        f = font(FONT_B, int(r * 0.42))
        sym = "+" if charge > 0 else "−"
        for i in range(n):
            ang = -math.pi / 2 + i * 2 * math.pi / n + 0.3 * math.sin(t * 2 + i)
            x = cx + math.cos(ang) * r * 0.48; y = cy + math.sin(ang) * r * 0.48
            pa = int(a * clamp(signs_p * 1.5 - i * 0.08))
            if pa <= 0: continue
            s = r * 0.2
            d.ellipse([x - s, y - s, x + s, y + s], fill=col + (pa,))
            tw = f.getlength(sym)
            d.text((x - tw / 2, y - r * 0.29), sym, font=f, fill=(255, 255, 255, pa))

def levitator(d, cx, top, bot, t, a=255):
    """Acoustic levitator: speaker at top, reflector at bottom, standing-wave bands between."""
    d.rounded_rectangle([cx - 170, top - 70, cx + 170, top], radius=18, fill=(70, 70, 90, a), outline=(200, 200, 220, a), width=5)
    d.ellipse([cx - 120, top - 20, cx + 120, top + 20], fill=(40, 40, 55, a))
    for i in range(6):
        y = top + 40 + (bot - top - 80) * i / 5
        w = 150 + 25 * math.sin(t * 9 + i * 1.3)
        d.arc([cx - w, y - 26, cx + w, y + 26], 0, 180, fill=(140, 220, 255, int(a * 0.7)), width=6)

def spark(d, x, y, s, t, a=255):
    pts = [(x, y - s), (x + s * 0.25, y - s * 0.15), (x - s * 0.1, y - s * 0.05), (x + s * 0.2, y + s), (x - s * 0.3, y + s * 0.05), (x + s * 0.05, y - s * 0.05), (x - s * 0.2, y - s * 0.1)]
    d.polygon(pts, fill=YEL + (a,))

def flame(d, cx, by, s, t, a=255):
    for k, (col, sc) in enumerate((((255, 120, 40), 1.0), ((255, 200, 60), 0.62), ((255, 250, 200), 0.3))):
        w = s * 0.45 * sc; h = s * sc * (1 + 0.08 * math.sin(t * 14 + k))
        d.polygon([(cx - w, by), (cx - w * 0.6, by - h * 0.5), (cx, by - h), (cx + w * 0.6, by - h * 0.5), (cx + w, by)], fill=col + (a,))
        d.ellipse([cx - w, by - w * 0.9, cx + w, by + w * 0.9], fill=col + (a,))

# ---------- scenes ----------
def s_hook(t):
    im = BG_GAL.copy()
    sc = 0.95 + 0.06 * ph.smooth(t / DUR["hook"])
    ph.place(im, PR_GAL, 540, 930, scale=sc, alpha=ease(t / 0.2))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Why does *static electricity*", 290, 0.0, t, size=86)
    panel(d, 1330, 1530)
    caption(d, "pick a *side?*", 1375, 0.9, t, size=96)
    ph.credit(d, C_GAL)
    return im

def s_same(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, (160, 210, 255))
    caption(d, "Bump two grains of the *SAME* material...", 290, 0.0, t, size=72)
    # grains fly in, collide at ~1.9s, separate with charges
    hit = 1.9
    if t < hit:
        p = ease(t / hit)
        xl = 150 + (420 - 150) * p; xr = 930 - (930 - 660) * p
    else:
        p = ease((t - hit) / 0.9)
        xl = 420 - 160 * p; xr = 660 + 160 * p
    yy = 900
    ch = t > hit
    grain(d, xl, yy, 120, t, charge=3 if ch else 0, signs_p=(t - hit) / 0.6, seed=1)
    grain(d, xr, yy, 120, t, charge=-3 if ch else 0, signs_p=(t - hit) / 0.6, seed=1)
    if hit - 0.05 < t < hit + 0.5:
        sa = int(255 * (1 - (t - hit) / 0.5))
        for i in range(6):
            ang = i * math.pi / 3 + 0.3
            spark(d, 540 + math.cos(ang) * 150, yy + math.sin(ang) * 150, 40, t, sa)
    if t > 0.4:
        ph.label_tag(d, 260 if t > hit else xl, 1080, "GLASS", ease((t - 0.4) / 0.3), size=36)
        ph.label_tag(d, 820 if t > hit else xr, 1080, "GLASS", ease((t - 0.4) / 0.3), size=36)
    if t > 2.6:
        panel(d, 1320, 1530)
        caption(d, "...and one still ends up *charged!*", 1360, 2.65, t, size=74, maxw=940)
    return im

def s_decades(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Scientists have puzzled over this", 290, 0.0, t, size=70, fnt=FONT_M)
    f = font(FONT_B, 380)
    s = back(clamp(t / 0.5)) if t < 0.5 else 1 + 0.04 * math.sin(t * 5)
    fq = font(FONT_B, max(10, int(380 * s)))
    tw = fq.getlength("?")
    d.text(((W - tw) / 2 + 10, 560 + 10), "?", font=fq, fill=(0, 0, 0, 120))
    d.text(((W - tw) / 2, 560), "?", font=fq, fill=YEL + (255,))
    caption(d, "for *DECADES*", 1360, 1.6, t, size=110)
    return im

def s_team(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A team in *Austria*", 290, 0.0, t, size=96)
    # cartoon padlock popping open
    p = ease((t - 1.1) / 0.5)
    cx, cy = 540, 900
    d.rounded_rectangle([cx - 190, cy - 60, cx + 190, cy + 230], radius=40, fill=YEL + (255,), outline=INK + (255,), width=10)
    d.ellipse([cx - 36, cy + 40, cx + 36, cy + 112], fill=INK + (255,))
    d.rectangle([cx - 14, cy + 100, cx + 14, cy + 170], fill=INK + (255,))
    lift = 90 * p
    d.arc([cx - 130, cy - 230 - lift, cx + 130, cy + 30 - lift], 180, 360, fill=(200, 200, 215, 255), width=40)
    d.line([(cx + 110, cy - 100 - lift), (cx + 110, cy - 60 - lift * 0.0)], fill=(200, 200, 215, 255), width=40) if p < 0.05 else None
    d.line([(cx - 110, cy - 100 - lift), (cx - 110, cy - 40)], fill=(200, 200, 215, 255), width=40)
    caption(d, "may have *cracked it!*", 1380, 1.05, t, size=84)
    ph.label_tag(d, 540, 520, "Institute of Science and Technology Austria", ease((t - 0.4) / 0.4), size=32)
    return im

def s_lev(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA")
    split = 2.9
    if PR_LEV is not None and t < split:
        ph.place(im, PR_LEV, 540, 900, scale=0.95 + 0.04 * ph.smooth(t / split), alpha=ease(t / 0.25))
        d = ImageDraw.Draw(im, "RGBA")
        caption(d, "They used *sound waves* to levitate", 290, 0.0, t, size=74)
        ph.label_tag(d, 540, 1230, "A real acoustic levitator (demo)", ease((t - 0.3) / 0.4), size=34)
        caption(d, "...a single *grain of glass*", 1370, 1.9, t, size=78)
        ph.credit(d, C_LEV)
        return im
    bg_dots(d, t, (160, 210, 255))
    caption(d, "They used *sound waves* to levitate a grain of glass", 290, 0.0, t, size=68)
    cx = 540
    levitator(d, cx, 620, 1060, t)
    # bounce the grain onto a plate of the same glass from 'then bounced' (~3.4s)
    tb = t - 3.3
    if tb < 0:
        gy = 840 + 10 * math.sin(t * 4)
    else:
        ph_ = (tb % 1.0)
        gy = 840 + (1150 - 840) * (1 - (2 * ph_ - 1) ** 2) if tb < 2.0 else 840 + 10 * math.sin(t * 4)
    d.rounded_rectangle([cx - 300, 1220, cx + 300, 1270], radius=12, fill=GLASS + (255,), outline=GLASS_D + (255,), width=6)
    grain(d, cx, gy, 48, t, seed=2)
    if t > 3.3:
        caption(d, "...then bounced it on a plate of the *same glass*", 1340, 3.35, t, size=64, maxw=940)
    return im

def s_count(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, (160, 210, 255))
    caption(d, "Measuring charge down to about", 290, 0.0, t, size=66, fnt=FONT_M)
    pc = clamp((t - 1.3) / 1.0)
    n = int(round(500 * ease(pc)))
    f = font(FONT_B, 250)
    s = f"{n}"
    d.text(((W - f.getlength(s)) / 2 + 8, 470 + 8), s, font=f, fill=(0, 0, 0, 120))
    d.text(((W - f.getlength(s)) / 2, 470), s, font=f, fill=YEL + (255,))
    caption(d, "*electrons*", 790, 2.2, t, size=100)
    # little electrons orbiting
    fe = font(FONT_B, 34)
    for i in range(14):
        ang = t * 1.2 + i * 2 * math.pi / 14
        x = 540 + math.cos(ang) * 360; y = 1150 + math.sin(ang) * 160
        d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=NEG + (230,))
        d.text((x - 9, y - 26), "−", font=fe, fill=(255, 255, 255, 255))
    return im

def s_culprit(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The culprit?", 560, 0.0, t, size=100)
    if t > 0.9:
        s = back(clamp((t - 0.9) / 0.4))
        f = font(FONT_B, max(10, int(220 * s)))
        tw = f.getlength("GRIME!")
        d.text(((W - tw) / 2 + 8, 800 + 8), "GRIME!", font=f, fill=(0, 0, 0, 140))
        d.text(((W - tw) / 2, 800), "GRIME!", font=f, fill=YEL + (255,))
    return im

def surface(d, y0, t, coat, n_mol=13, a=255):
    """Zoomed-in grain surface with a one-molecule-thick carbon layer (coat 0..1 = how much remains)."""
    d.rectangle([0, y0, W, y0 + 420], fill=GLASS + (a,))
    for i in range(10):
        x = i * 120 + 30
        d.line([(x, y0 + 60), (x + 60, y0 + 380)], fill=(255, 255, 255, 70), width=6)
    d.line([(0, y0), (W, y0)], fill=GLASS_D + (a,), width=6)
    for i in range(n_mol):
        x = 40 + i * (W - 80) / (n_mol - 1)
        vis = clamp(coat * n_mol - i)  # molecules vanish one by one
        if vis <= 0: continue
        ma = int(a * vis)
        wob = 4 * math.sin(t * 3 + i)
        d.line([(x - 26, y0 - 34 + wob), (x + 26, y0 - 34 - wob)], fill=CARB + (ma,), width=10)
        for dx in (-26, 0, 26):
            d.ellipse([x + dx - 16, y0 - 50 + wob * (dx / 26), x + dx + 16, y0 - 18 + wob * (dx / 26)], fill=CARB + (ma,), outline=(140, 140, 150, ma), width=3)

def s_carbon(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, (200, 200, 210))
    caption(d, "An *invisible* layer of *carbon* from the air", 290, 0.0, t, size=70)
    p = ease((t - 0.5) / 1.5)
    surface(d, 960, t, p)
    ph.label_tag(d, 540, 1180, "GLASS SURFACE (zoomed way in)", ease((t - 0.3) / 0.4), size=34)
    if t > 2.6:
        ph.ring(d, 540, 925, 90, ease((t - 2.6) / 0.6), t)
        panel(d, 1330, 1530)
        caption(d, "just *one molecule* thick!", 1375, 2.65, t, size=84)
    return im

def s_bake(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, (255, 170, 90))
    caption(d, "*Bake* it off...", 290, 0.0, t, size=100)
    coat = 1 - ease((t - 0.2) / 0.9)
    grain(d, 540, 760, 190, t, coat=coat, charge=-4 if t > 1.2 else 0, signs_p=(t - 1.2) / 0.6, seed=3)
    for i, x in enumerate((380, 540, 700)):
        flame(d, x, 1130, 150, t + i, a=int(255 * (1 - ease((t - 1.0) / 0.4))))
    if t > 1.0:
        panel(d, 1300, 1530)
        caption(d, "...and the grain reliably charges *negative*", 1340, 1.05, t, size=72, maxw=940)
    return im

def s_volcano(t):
    if PR_RIN is not None:
        im = ph.blurred_bg(RIN, dark=0.45) if not hasattr(s_volcano, "bg") else s_volcano.bg
        s_volcano.bg = im
        im = im.copy(); pr, cr = PR_RIN, C_RIN
    else:
        im = BG_GAL.copy(); pr, cr = PR_GAL2, C_GAL
    ph.place(im, pr, 540, 900, scale=0.94 + 0.06 * ph.smooth(t / DUR["volcano"]), alpha=ease(t / 0.25))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "It could even help explain", 290, 0.0, t, size=70, fnt=FONT_M)
    panel(d, 1310, 1530)
    caption(d, "*lightning* in volcanic ash clouds", 1355, 1.2, t, size=80, maxw=940)
    ph.credit(d, cr)
    return im

def s_end(t):
    im = BG_GAL.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Static's tie-breaker: *grime!*", 270, 0.05, t, size=76)
    ph.place(im, PR_GAL_S, 540, 790 + 8 * math.sin(t * 1.5), scale=0.95 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Grosjean et al., Nature (2026) · ISTA", 1425, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    caption(d, CR["_endcard"], 1480, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "same": s_same, "decades": s_decades, "team": s_team, "lev": s_lev, "count": s_count,
         "culprit": s_culprit, "carbon": s_carbon, "bake": s_bake, "volcano": s_volcano, "end": s_end}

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
