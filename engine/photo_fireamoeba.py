"""12.17.26 FireAmoeba reel: Incendiamoeba cascadensis, an amoeba from Lassen Volcanic NP hot springs that divides
at 63 C, a new heat record for eukaryotes (Rappaport et al., Cell 2026).
Real photos (engine/photos/12.17.26/credits.json) for the hot springs; a common pond amoeba as a labelled
lookalike; cartoon diagrams for the thermometer, cell division, the heat-record bars, the cyst and proteins.
Adds reusable thermometer(), amoeba() (wobbly cell, can split in two or round up into a cyst), protein().
Usage: python3 photo_fireamoeba.py stills 1.0 9.5 ...   |   python3 photo_fireamoeba.py video silent.mp4
"""
import math, os, subprocess, sys, json, random
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.17.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

SPRING = ph.load(os.path.join(PD, "boiling_spring.jpg"))   # 1280x960 boiling mud pool
ABOVE = ph.load(os.path.join(PD, "bumpass_above.jpg"))     # 1280x848 hydrothermal basin in snow
AMOEBA = ph.load(os.path.join(PD, "amoeba.jpg"))           # 1280x1377 Amoeba proteus, microscope
ah, aw = AMOEBA.shape[:2]
AMOEBA_C = AMOEBA[int(ah * 0.40):int(ah * 0.72), int(aw * 0.28):int(aw * 0.72)]
C_SPR = CR["boiling_spring.jpg"]["onscreen"]
C_ABV = CR["bumpass_above.jpg"]["onscreen"]
C_AMO = CR["amoeba.jpg"]["onscreen"]

BG_SPR = ph.blurred_bg(SPRING, dark=0.34, tint=(200, 60, 20))
BG_AMO = ph.blurred_bg(AMOEBA_C, dark=0.45)
BG_ABV = ph.blurred_bg(ABOVE, dark=0.36)
PR_AMO = ph.framed_print(AMOEBA_C, 760, rot=-3)
PR_SPR = ph.framed_print(SPRING, 560, rot=4)
HOT = (235, 70, 40)

# scene lengths (s), matched to the voiceover's word timings / silencedetect pauses
DUR = {"hook": 4.55, "place": 4.6, "name": 4.45, "lab": 6.2, "record": 3.6, "survive": 4.6,
       "proteins": 3.2, "hotter": 2.35, "end": 3.9}
ORDER = ["hook", "place", "name", "lab", "record", "survive", "proteins", "hotter", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
def thermometer(d, x, y0, y1, val, lo=20, hi=75, marks=(40, 60, 70), a=255):
    """Vertical thermometer from y0 (top) to y1 (bulb centre); val in deg C."""
    tw = 54
    d.rounded_rectangle([x - tw / 2, y0, x + tw / 2, y1], radius=tw // 2, fill=(245, 245, 250, a), outline=(60, 60, 80, a), width=5)
    d.ellipse([x - 62, y1 - 62, x + 62, y1 + 62], fill=(245, 245, 250, a), outline=(60, 60, 80, a), width=5)
    d.ellipse([x - 46, y1 - 46, x + 46, y1 + 46], fill=HOT + (a,))
    top = y0 + 30; bot = y1 - 40
    yv = bot - (bot - top) * clamp((val - lo) / (hi - lo))
    d.rounded_rectangle([x - 15, yv, x + 15, y1], radius=15, fill=HOT + (a,))
    f = font(FONT_B, 34)
    for m in marks:
        ym = bot - (bot - top) * (m - lo) / (hi - lo)
        d.line([x + tw / 2 + 4, ym, x + tw / 2 + 34, ym], fill=(255, 255, 255, a), width=5)
        d.text((x + tw / 2 + 44, ym - 22), f"{m}°", font=f, fill=(255, 255, 255, a))
    return yv

def _blob(cx, cy, rx, ry, t, seed, n=36, wob=0.10):
    rnd = random.Random(seed)
    ph_ = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        r = 1 + wob * (math.sin(3 * th + ph_[0] + t * 1.7) + 0.6 * math.sin(5 * th + ph_[1] - t * 2.3) + 0.4 * math.sin(2 * th + ph_[2] + t))
        pts.append((cx + rx * r * math.cos(th), cy + ry * r * math.sin(th)))
    return pts

def amoeba(d, cx, cy, r, t, seed=1, split=0.0, cyst=0.0, a=255, col=(255, 150, 90)):
    """Wobbly amoeba. split 0->1 pinches it into two daughter cells; cyst 0->1 rounds it up with a shell."""
    wob = 0.12 * (1 - cyst)
    if split > 0:
        s = ease(split)
        off = r * 0.95 * s
        rr = r * (1 - 0.25 * s)
        for k, sg in enumerate((-1, 1)):
            d.polygon(_blob(cx + sg * off, cy, rr * (1.1 - 0.1 * s), rr * 0.85, t, seed + k, wob=wob), fill=col + (int(a * 0.9),), outline=(150, 60, 30, a))
            d.ellipse([cx + sg * off - rr * 0.22, cy - rr * 0.22, cx + sg * off + rr * 0.22, cy + rr * 0.22], fill=(150, 60, 30, a))
        if s < 0.85:  # the bridge between the two halves
            bw = r * 0.5 * (1 - s / 0.85)
            d.rectangle([cx - off, cy - bw, cx + off, cy + bw], fill=col + (int(a * 0.9),))
        return
    rx = r * (1.25 - 0.25 * cyst); ry = r * (0.8 + 0.2 * cyst)
    if cyst > 0:
        sh = int(26 * cyst)
        d.ellipse([cx - rx - sh, cy - ry - sh, cx + rx + sh, cy + ry + sh], fill=(255, 220, 120, int(a * 0.85 * cyst)), outline=(200, 140, 40, int(a * cyst)), width=8)
    d.polygon(_blob(cx, cy, rx, ry, t, seed, wob=wob), fill=col + (int(a * 0.92),), outline=(150, 60, 30, a))
    d.ellipse([cx - r * 0.25, cy - r * 0.25, cx + r * 0.25, cy + r * 0.25], fill=(150, 60, 30, a))

def protein(d, cx, cy, s, t, p=1.0, a=255):
    """A folded protein chain (beads) with positive charges popping up on its surface."""
    pts = []
    for i in range(40):
        u = i / 39
        x = cx + s * (math.sin(u * 9.0) * 0.6 + 0.25 * math.sin(u * 23))
        y = cy + s * (u * 1.6 - 0.8) + s * 0.12 * math.sin(u * 15 + t)
        pts.append((x, y))
    d.line(pts, fill=(120, 200, 255, a), width=int(s * 0.12), joint="curve")
    for x, y in pts[::2]:
        d.ellipse([x - s * 0.07, y - s * 0.07, x + s * 0.07, y + s * 0.07], fill=(150, 215, 255, a))
    f = font(FONT_B, int(s * 0.2))
    for j, (x, y) in enumerate(pts[3::5]):
        q = back((p * 8 - j) / 1.0)
        if q <= 0: continue
        ox = (1 if j % 2 else -1) * s * 0.28
        r = s * 0.13 * q
        d.ellipse([x + ox - r, y - r, x + ox + r, y + r], fill=YEL + (a,), outline=INK + (a,), width=4)
        if q > 0.5:
            d.text((x + ox - f.getlength("+") / 2, y - s * 0.15), "+", font=f, fill=INK + (a,))

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(SPRING, t, DUR["hook"], z0=1.0, z1=1.12, c0=(0.42, 0.55), c1=(0.38, 0.5))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "This amoeba *thrives* in water", 290, 0.0, t, size=86)
    caption(d, "hot enough to *scald you*", 1360, 1.6, t, size=88)
    ph.credit(d, C_SPR)
    return im

def s_place(t):
    im = ph.kenburns(ABOVE, t, DUR["place"], z0=1.0, z1=1.1, c0=(0.42, 0.62), c1=(0.45, 0.6))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "It lives in *volcanic hot springs*", 290, 0.05, t, size=80)
    if t > 1.8:
        panel(d, 1330, 1545)
        caption(d, "Lassen Volcanic National Park,", 1352, 1.8, t, size=56)
        caption(d, "*California*", 1430, 2.0, t, size=76)
    ph.credit(d, C_ABV)
    return im

def s_name(t):
    im = BG_AMO.copy()
    ph.place(im, PR_AMO, 540, 860, scale=0.96 + 0.04 * ph.smooth(t / DUR["name"]), alpha=ease(t / 0.3))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "They named it", 280, 0.0, t, size=60, fnt=FONT_M)
    caption(d, "*Incendiamoeba cascadensis*", 360, 0.55, t, size=66, maxw=1000)
    caption(d, "lookalike: a common pond amoeba", 1232, 0.8, t, size=32, fnt=FONT_M, col=(215, 215, 230))
    if t > 2.9:
        panel(d, 1300, 1480)
        caption(d, "the *FIRE AMOEBA*", 1335, 2.9, t, size=96)
    ph.credit(d, C_AMO)
    return im

def s_lab(t):
    im = BG_SPR.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "In the lab, it kept *dividing*", 290, 0.0, t, size=72)
    pv = ease((t - 0.6) / 2.0)
    val = 25 + (63 - 25) * pv
    yv = thermometer(d, 250, 470, 1230, val)
    f = font(FONT_B, 54)
    d.rounded_rectangle([110, yv - 40, 210, yv + 30], radius=18, fill=(20, 18, 30, 200))
    s_ = f"{int(round(val))}°"
    d.text((160 - f.getlength(s_) / 2, yv - 40), s_, font=f, fill=WHITE + (255,))
    amoeba(d, 700, 840, 120, t, seed=3, split=clamp((t - 1.2) / 3.0))
    if t > 1.85:
        panel(d, 1290, 1545)
        caption(d, "*63°C*", 1300, 1.85, t, size=130)
        caption(d, "= *145°F!*", 1460, 3.75, t, size=62)
    return im

def s_record(t):
    im = Image.new("RGB", (W, H)); im.paste(BG_SPR)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Old record for *complex cells*", 280, 0.0, t, size=68)
    caption(d, "(like ours!)", 465, 0.6, t, size=50, fnt=FONT_M)
    base = 1280; top = 560; sc = (base - top) / 70.0
    bars = [(330, 60, (180, 185, 210), "OLD RECORD", 0.2), (750, 63, YEL, "FIRE AMOEBA", 0.5)]
    fl = font(FONT_B, 40); fv = font(FONT_B, 64)
    for x, v, col, lab, t0 in bars:
        p = ease((t - t0) / 1.6)
        if p <= 0: continue
        h = v * sc * p
        d.rounded_rectangle([x - 110, base - h, x + 110, base], radius=18, fill=col + (240,))
        d.text((x - fl.getlength(lab) / 2, base + 20), lab, font=fl, fill=WHITE + (255,))
        if p > 0.9:
            s_ = ("~" if v == 60 else "") + f"{v}°C"
            d.text((x - fv.getlength(s_) / 2, base - h - 86), s_, font=fv, fill=WHITE + (255,))
    caption(d, "just a few degrees, but a *new record*", 1420, 2.2, t, size=50)
    return im

def s_survive(t):
    im = BG_SPR.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "And at *70°C* (158°F)?", 290, 0.0, t, size=76)
    val = 63 + 7 * ease(t / 1.0)
    thermometer(d, 250, 470, 1230, val)
    cy_ = clamp((t - 1.7) / 1.0)
    amoeba(d, 690, 840, 130, t, seed=5, cyst=cy_)
    if t > 1.7:
        panel(d, 1300, 1540)
        caption(d, "It *changes shape...*", 1320, 1.7, t, size=62)
        caption(d, "...and *survives!*", 1420, 3.5, t, size=72)
    return im

def s_proteins(t):
    im = Image.new("RGB", (W, H)); im.paste(grad((22, 28, 60), (40, 24, 70)))
    d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Its *proteins...*", 290, 0.05, t, size=84)
    protein(d, 540, 860, 330, t, p=clamp((t - 0.6) / 1.4))
    if t > 1.1:
        panel(d, 1300, 1530)
        caption(d, "...share tricks with *heat-loving bacteria*", 1320, 1.1, t, size=60, maxw=940)
    return im

def s_hotter(t):
    im = ph.kenburns(ABOVE, t, DUR["hotter"] + 0.5, z0=1.25, z1=1.45, c0=(0.36, 0.56), c1=(0.34, 0.55))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    panel(d, 260, 480, a=170)
    caption(d, "There might be *even hotter* ones out there...", 290, 0.0, t, size=78, maxw=960)
    ph.credit(d, C_ABV)
    return im

def s_end(t):
    im = BG_ABV.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The fire amoeba: still dividing at *63°C*", 270, 0.0, t, size=64)
    ph.place(im, PR_SPR, 540, 800 + 8 * math.sin(t * 1.5), scale=0.92 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1180, W - 150, 1340], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1213), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1360, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Rappaport et al., Cell (2026)", 1460, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    caption(d, "Photos: NPS, public domain · Fritzmann2002, CC BY-SA 4.0", 1510, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=980)
    return im

FUNCS = {"hook": s_hook, "place": s_place, "name": s_name, "lab": s_lab, "record": s_record, "survive": s_survive,
         "proteins": s_proteins, "hotter": s_hotter, "end": s_end}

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
