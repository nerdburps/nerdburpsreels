"""12.14.26 Tortoise reel, PHOTO version (test of the real-photo format).
Same voiceover and timing as example_tortoise.py; real photos for the story beats, the existing
cartoon diagrams (DNA helix, gene switches) for the parts a photo can't show.
Photos (engine/photos/12.14.26/credits.json):
  jonathan_1886.png  Unknown photographer, 1886, public domain (Jonathan is the tortoise on the left)
  jonathan_2021.jpg  Xben911 / Wikimedia Commons, CC BY-SA 4.0
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back, caption, pill, progress, bg_dots
import photo_helpers as ph
import example_tortoise as et

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.14.26")
CR = json.load(open(os.path.join(PD, "credits.json")))
T = et.T

OLD = ph.sepia(ph.load(os.path.join(PD, "jonathan_1886.png")))
NOW = ph.load(os.path.join(PD, "jonathan_2021.jpg"))
C_OLD = CR["jonathan_1886.png"]["onscreen"]
C_NOW = "Photo: Xben911 / Wikimedia Commons, CC BY-SA 4.0"

BG_OLD = ph.blurred_bg(OLD, dark=0.38)
BG_NOW = ph.blurred_bg(NOW, dark=0.32)
PRINT_W = 880
PRINT_OLD = ph.framed_print(OLD, PRINT_W)
PRINT_NOW = ph.framed_print(NOW, 500, rot=-4)
# where Jonathan sits inside the 1886 photo (fractions) and the print geometry
J_OLD = (0.35, 0.78)
PR_CX, PR_CY = 540, 1000

def old_point(scale):
    oh, ow = OLD.shape[:2]
    phh = PRINT_W * oh / ow
    # photo centre sits 20px above the card centre (the card has a 40px caption strip at the bottom)
    px = PR_CX + (J_OLD[0] - 0.5) * PRINT_W * scale
    py = PR_CY - 20 * scale + (J_OLD[1] - 0.5) * phh * scale
    return px, py

def panel(d, y0, y1):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, 205))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    if t < c["alive"]:
        im = BG_OLD.copy()
        sc = 1.0 + 0.07 * ph.smooth(t / c["alive"])
        pa = ease(t / 0.35)
        ph.place(im, PRINT_OLD, PR_CX, PR_CY, scale=sc, alpha=pa)
        d = ImageDraw.Draw(im, "RGBA")
        jx, jy = old_point(sc)
        ph.ring(d, jx, jy, 130 * sc, (t - 0.9) / 0.5, t)
        ph.label_tag(d, jx + 40, jy + 115 * sc, "JONATHAN · 1886", back((t - 1.3) / 0.4), size=38)
        caption(d, "This tortoise hatched around *1832...*", 290, 0.0, t, size=84)
        ph.credit(d, C_OLD)
    else:
        lt = t - c["alive"]
        im = ph.kenburns(NOW, lt, 5.0, z0=1.25, z1=1.15, c0=(0.53, 0.42), c1=(0.53, 0.40))
        im = ph.shade(im, top=False, bottom=True)
        d = ImageDraw.Draw(im, "RGBA")
        # quick white flash on the cut
        if lt < 0.18:
            d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(200 * (1 - lt / 0.18))))
        caption(d, "...and he's *still alive!*", 1380, c["alive"], t, size=90)
        ph.credit(d, C_NOW)
    return im

def s_meet(t):
    c = T["meet"]
    im = ph.kenburns(NOW, t, T["_dur"]["meet"], z0=1.0, z1=1.08, c0=(0.55, 0.45), c1=(0.53, 0.42))
    im = ph.shade(im)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Meet *Jonathan*", 290, 0.0, t, size=104)
    caption(d, "an Aldabra giant tortoise", 420, 0.6, t, size=54, fnt=FONT_M)
    if t > c["island"]:
        caption(d, "on the island of *St Helena*", 1380, c["island"], t, size=66)
        caption(d, "South Atlantic Ocean", 1480, c["island"] + 0.3, t, size=44, fnt=FONT_M, col=(200, 220, 240))
    ph.credit(d, C_NOW)
    return im

def s_oldest(t):
    c = T["oldest"]
    im = ph.kenburns(NOW, t, T["_dur"]["oldest"], z0=1.35, z1=1.5, c0=(0.47, 0.40), c1=(0.47, 0.38))
    im = ph.shade(im, strength=1.15)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "About", 290, 0.0, t, size=64, fnt=FONT_M)
    if t > c["num"] - 0.2:
        pa = clamp((t - c["num"] + 0.2) / 0.3)
        et.counter(d, 540, 360, 194, (t - c["num"] + 0.2) / 1.0, 230, a=int(255 * pa))
        caption(d, "years old", 630, c["num"] + 0.3, t, size=70)
    if t > c["land"]:
        panel(d, 1320, 1530)
        caption(d, "The *oldest known living* land animal", 1350, c["land"], t, size=64, maxw=940)
    ph.credit(d, C_NOW, y=1560 if False else 200)
    return im

def _no_tortoise(*a, **k):
    return None

def s_dna(t):
    real = et.tortoise
    et.tortoise = _no_tortoise  # diagram scene: drop the cartoon tortoise
    try:
        return et.s_dna(t)
    finally:
        et.tortoise = real

def s_weird(t):
    return et.s_weird(t)

def s_secret(t):
    c = T["secret"]
    im = ph.kenburns(NOW, t, T["_dur"]["secret"], z0=1.0, z1=1.06, c0=(0.5, 0.5), c1=(0.5, 0.47))
    im = ph.shade(im)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Is that his *secret?*", 290, 0.0, t, size=96)
    pq = back((t - 0.3) / 0.4)
    if pq > 0:
        et.qbubble(d, 880, 620 + 10 * math.sin(t * 3), 90 * max(0.2, pq), t, a=int(255 * clamp(pq)))
    if t > c["prove"]:
        panel(d, 1320, 1520)
        caption(d, "Scientists can't prove it *yet*", 1360, c["prove"], t, size=68, maxw=940)
    ph.credit(d, C_NOW)
    return im

def s_end(t):
    c = T["end"]
    im = BG_NOW.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Jonathan: about *194 years* and counting", 270, 0.05, t, size=66)
    ph.place(im, PRINT_NOW, 540, 800 + 8 * math.sin(t * 1.5), scale=0.80 + 0.03 * ease(t / 3), alpha=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1180, W - 150, 1340], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1213), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1360, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Vaisvil et al., Science Advances (2026)", 1460, c["follow"] + 0.4, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    caption(d, "Photos: public domain (1886) · Xben911, CC BY-SA 4.0", 1510, c["follow"] + 0.5, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=980)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "oldest": s_oldest, "dna": s_dna, "weird": s_weird, "secret": s_secret, "end": s_end}
ORDER = ["hook", "meet", "oldest", "dna", "weird", "secret", "end"]
DUR = T["_dur"]
TOTAL = sum(DUR[k] for k in ORDER)
XF = 0.25

def frame(gt):
    acc = 0
    for i, k in enumerate(ORDER):
        dur = DUR[k]
        if gt < acc + dur or i == len(ORDER) - 1:
            lt = gt - acc
            im = FUNCS[k](lt).convert("RGB")
            if i + 1 < len(ORDER) and lt > dur - XF:
                nxt = FUNCS[ORDER[i + 1]](lt - dur).convert("RGB")
                im = Image.blend(im, nxt, (lt - (dur - XF)) / XF)
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"pstill_{ts:05.2f}.png")
    else:
        out, audio = sys.argv[2], sys.argv[3]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
