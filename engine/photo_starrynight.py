"""12.15.26 Starry Night reel (real-photo format).
Story: Kim et al., Scientific Reports (2026), doi:10.1038/s41598-026-73025-5 -- the sky in Van Gogh's
The Starry Night may match the pre-dawn sky over Saint-Remy around 22 July 1889 (Hyades + crescent Moon + Venus).
Photos/paintings (engine/photos/12.15.26/credits.json): Starry Night (1889, PD), Self-Portrait (1887, PD),
NASA ISS photos of the Moon and Venus (2003) and a waning crescent Moon (2024), both PD.
Cartoon diagrams only for the sky simulation, the Hyades "V" and the date cards.
Cue times (seconds) come from the voiceover's word timings / silencedetect.
"""
import math, os, subprocess, sys, json, random
from PIL import Image, ImageDraw
from nerdburps_render import W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back, caption, pill, progress, bg_dots
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.15.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

STARRY = ph.load(os.path.join(PD, "starry_night.jpg"))
SELF = ph.load(os.path.join(PD, "selfportrait_1887.jpg"))
MV = ph.load(os.path.join(PD, "moon_venus_iss2003.jpg"))
WANE = ph.load(os.path.join(PD, "waning_moon_iss2024.jpg"))
C_ST = CR["starry_night.jpg"]["onscreen"]
C_SELF = CR["selfportrait_1887.jpg"]["onscreen"]
C_MV = CR["moon_venus_iss2003.jpg"]["onscreen"]
C_WANE = CR["waning_moon_iss2024.jpg"]["onscreen"]

BG_ST = ph.blurred_bg(STARRY, dark=0.40)
PRINT_SELF = ph.framed_print(SELF, 560, rot=-4)
PRINT_ST = ph.framed_print(STARRY, 760, rot=3)

# scene start times (abs, s) from the voiceover
STARTS = {"hook": 0.0, "painted": 5.45, "found": 10.75, "sim": 14.55, "hyades": 18.6, "moon": 23.85,
          "later": 29.35, "doubt": 32.25, "end": 35.95}
ORDER = ["hook", "painted", "found", "sim", "hyades", "moon", "later", "doubt", "end"]
TOTAL = 39.6
DUR = {k: (STARTS[ORDER[i + 1]] if i + 1 < len(ORDER) else TOTAL) - STARTS[k] for i, k in enumerate(ORDER)}
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def star(d, x, y, r, a=255, col=(255, 244, 200)):
    d.ellipse([x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2], fill=col + (int(a * 0.18),))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))

def tag(d, x, y, text, p, size=40):
    ph.label_tag(d, x, y, text, p, size=size)

# ---------------- scenes ----------------
def s_hook(t):
    im = ph.kenburns(STARRY, t, DUR["hook"] + 0.3, z0=1.0, z1=1.12, c0=(0.40, 0.42), c1=(0.62, 0.36))
    im = ph.shade(im)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Van Gogh's *Starry Night*", 280, 0.0, t, size=88)
    caption(d, "might show a *real sky...*", 515, 1.35, t, size=74)
    caption(d, "...from *one exact night*", 1390, 3.4, t, size=82)
    ph.credit(d, C_ST)
    return im

def s_painted(t):
    im = BG_ST.copy()
    d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    ph.place(im, PRINT_SELF, 540, 870 + 6 * math.sin(t * 1.4), scale=0.92 + 0.04 * ease(t / 4), alpha=ease(t / 0.35))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Painted in *1889*", 285, 0.9, t, size=96)
    if t > 2.2:
        panel(d, 1300, 1545)
        caption(d, "from his *hospital window*", 1325, 2.25, t, size=68, maxw=940)
        caption(d, "Saint-Rémy, France", 1430, 3.85, t, size=58, fnt=FONT_M, col=(215, 225, 255))
    ph.credit(d, C_SELF)
    return im

def s_found(t):
    im = ph.kenburns(STARRY, t, DUR["found"], z0=1.15, z1=1.45, c0=(0.55, 0.30), c1=(0.50, 0.28))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Astronomers in *South Korea*", 285, 0.15, t, size=76, maxw=980)
    if t > 1.9:
        panel(d, 1320, 1530)
        caption(d, "think they've *found the night*", 1355, 1.95, t, size=70, maxw=940)
    ph.credit(d, C_ST)
    return im

random.seed(7)
SKY = [(random.uniform(-1, 1), random.uniform(0.05, 1.0), random.uniform(1.5, 4.5)) for _ in range(140)]

def s_sim(t):
    im = Image.new("RGB", (W, H), (10, 12, 34))
    d = ImageDraw.Draw(im, "RGBA")
    # sky dome turning around a pole
    cx, cy, R = 540, 1180, 760
    ang = -0.35 * t
    for sx, sy, r in SKY:
        a0 = math.atan2(sy, sx) + ang
        rr = math.hypot(sx, sy) * R
        x, y = cx + rr * math.cos(a0), cy - rr * math.sin(a0) * 1.0
        if 470 < y < 1220:
            star(d, x, y, r, a=int(200 + 55 * math.sin(t * 3 + sx * 9)))
    # horizon
    d.rectangle([0, 1220, W, H], fill=(8, 10, 22))
    d.polygon([(0, 1240), (220, 1180), (420, 1225), (640, 1170), (860, 1215), (1080, 1190), (1080, 1300), (0, 1300)], fill=(18, 22, 48))
    caption(d, "They simulated the *1889 sky*", 285, 0.1, t, size=76, maxw=980)
    # ticking clock
    if t > 0.4:
        p = clamp((t - 0.4) / 0.35)
        secs = int(2 * 3600 + 30 * 60 + (t - 0.4) * 97)
        s = f"1889  ·  {secs // 3600:02d}:{(secs // 60) % 60:02d}:{secs % 60:02d}"
        f = font(FONT_B, 70)
        tw = f.getlength(s)
        d.rounded_rectangle([540 - tw / 2 - 36, 1330, 540 + tw / 2 + 36, 1440], radius=55, fill=YEL + (int(255 * p),))
        d.text((540 - tw / 2, 1343), s, font=f, fill=INK + (int(255 * p),))
    caption(d, "*second by second*", 1460, 2.7, t, size=64)
    return im

# Hyades "V" (schematic, not to scale): Aldebaran bottom-right of the V
HY = [(0.0, 0.0), (-0.55, -0.62), (-0.32, -0.36), (0.55, -0.70), (0.30, -0.40), (0.62, -0.05)]
def s_hyades(t):
    im = ph.kenburns(STARRY, t, DUR["hyades"], z0=1.05, z1=1.18, c0=(0.30, 0.30), c1=(0.33, 0.27))
    im = ph.shade(im, strength=1.1)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "A group of *painted stars?*", 285, 0.15, t, size=78, maxw=980)
    if t > 1.7:
        p = ease((t - 1.7) / 0.4)
        d.rounded_rectangle([110, 560, W - 110, 1260], radius=50, fill=(10, 12, 34, int(225 * p)))
        cx, cy, s = 540, 1050, 330
        pts = [(cx + x * s, cy + y * s) for x, y in HY]
        pl = clamp((t - 2.0) / 0.8)
        if pl > 0:
            for a, b in [(1, 2), (2, 0), (3, 4), (4, 0)]:
                (x1, y1), (x2, y2) = pts[a], pts[b]
                d.line([x1, y1, x1 + (x2 - x1) * pl, y1 + (y2 - y1) * pl], fill=YEL + (int(200 * p),), width=6)
        for i, (x, y) in enumerate(pts):
            star(d, x, y, 13 if i == 5 else 10, a=int(255 * p), col=(255, 190, 120) if i == 5 else (255, 244, 210))
        caption(d, "HYADES", 610, 1.9, t, size=58, col=YEL)
        caption(d, "star cluster in Taurus (diagram)", 685, 2.1, t, size=34, fnt=FONT_M, col=(200, 205, 235))
    if t > 1.75:
        panel(d, 1290, 1550)
        caption(d, "Their shape matches the *Hyades*", 1310, 1.8, t, size=64, maxw=940)
        caption(d, "a *V-shaped* star cluster", 1475, 3.65, t, size=52, fnt=FONT_M)
    ph.credit(d, C_ST)
    return im

def s_moon(t):
    im = ph.kenburns(MV, t, DUR["moon"], z0=1.0, z1=1.08, c0=(0.70, 0.40), c1=(0.71, 0.40))
    im = ph.shade(im)
    d = ImageDraw.Draw(im, "RGBA")
    # object positions on screen (computed from the cover-fit geometry)
    h, w = MV.shape[:2]
    p = ph.smooth(t / DUR["moon"])
    z = max(W / w, H / h) * (1.0 + 0.08 * p)
    cxi, cyi = (0.70 + 0.01 * p) * w, 0.40 * h
    hw = W / 2 / z; cxi = min(max(cxi, hw), w - hw)
    hh = H / 2 / z; cyi = min(max(cyi, hh), h - hh)
    def scr(fx, fy): return W / 2 + z * (fx * w - cxi), H / 2 + z * (fy * h - cyi)
    mx, my = scr(1548 / 1920, 497 / 1307)
    vx, vy = scr(1163 / 1920, 540 / 1307)
    ph.ring(d, mx, my, 95, (t - 0.4) / 0.4, t)
    tag(d, mx, my + 105, "MOON", back((t - 0.6) / 0.35))
    ph.ring(d, vx, vy, 75, (t - 1.2) / 0.4, t)
    tag(d, vx, vy + 85, "VENUS", back((t - 1.35) / 0.35))
    caption(d, "Add a *crescent Moon* and *Venus*", 285, 0.0, t, size=72, maxw=980)
    if t > 1.95:
        panel(d, 1290, 1545)
        caption(d, "Best fit: just *before dawn*", 1315, 2.0, t, size=66, maxw=960)
    pj = back((t - 4.1) / 0.4)
    if pj > 0:
        f = font(FONT_B, 76)
        s = "JULY 22, 1889"
        tw = f.getlength(s); a = int(255 * clamp(pj))
        sc = 0.6 + 0.4 * pj
        d.rounded_rectangle([540 - (tw / 2 + 40) * sc, 1425 - 10, 540 + (tw / 2 + 40) * sc, 1425 + 100 * sc], radius=50, fill=YEL + (a,))
        if sc > 0.95:
            d.text((540 - tw / 2, 1428), s, font=f, fill=INK + (a,))
    ph.credit(d, C_MV)
    caption(d, "(a modern photo, not 1889)", 240, 0.3, t, size=26, fnt=FONT_M, col=(200, 205, 230))
    return im

def date_card(d, cx, cy, top, big, sub, a, col, strike=0.0):
    x0, y0, x1, y1 = cx - 210, cy - 170, cx + 210, cy + 170
    d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(250, 247, 238, a))
    d.rounded_rectangle([x0, y0, x1, y0 + 80], radius=34, fill=col + (a,))
    d.rectangle([x0, y0 + 50, x1, y0 + 80], fill=col + (a,))
    f1, f2, f3 = font(FONT_B, 40), font(FONT_B, 92), font(FONT_M, 30)
    d.text((cx - f1.getlength(top) / 2, y0 + 16), top, font=f1, fill=WHITE + (a,))
    d.text((cx - f2.getlength(big) / 2, cy - 60), big, font=f2, fill=INK + (a,))
    d.text((cx - f3.getlength(sub) / 2, cy + 85), sub, font=f3, fill=(90, 90, 110, a))

def s_later(t):
    im = BG_ST.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "About *a month later*", 285, 0.05, t, size=90)
    caption(d, "than art historians thought", 405, 0.4, t, size=56, fnt=FONT_M)
    p1 = back((t - 0.3) / 0.35)
    if p1 > 0:
        date_card(d, 290, 880, "USUAL DATE", "JUNE", "mid-June 1889", int(255 * clamp(p1)), (110, 110, 140))
    p2 = back((t - 1.0) / 0.35)
    if p2 > 0:
        date_card(d, 790, 880, "NEW STUDY", "JULY 22", "1889, before dawn", int(255 * clamp(p2)), (200, 150, 20))
    pa = clamp((t - 0.8) / 0.4)
    if pa > 0:
        d.line([510, 880, 510 + 60 * pa, 880], fill=YEL + (255,), width=12)
        if pa >= 1: d.polygon([(574, 880), (548, 860), (548, 900)], fill=YEL)
    return im

def s_doubt(t):
    im = ph.kenburns(WANE, t, DUR["doubt"] + 0.4, z0=1.0, z1=1.12, c0=(0.60, 0.44), c1=(0.61, 0.43))
    im = ph.shade(im)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Some astronomers *aren't convinced* yet", 285, 0.05, t, size=74, maxw=960)
    if t > 2.15:
        panel(d, 1330, 1520)
        caption(d, "But what a *clue!*", 1365, 2.2, t, size=90)
    ph.credit(d, C_WANE)
    return im

def s_end(t):
    im = BG_ST.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The *real sky* behind The Starry Night?", 270, 0.05, t, size=64, maxw=960)
    ph.place(im, PRINT_ST, 540, 790 + 8 * math.sin(t * 1.5), scale=0.86 + 0.03 * ease(t / 3), alpha=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1180, W - 150, 1340], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1213), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1360, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Kim et al., Scientific Reports (2026)", 1455, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    caption(d, "Images: Van Gogh paintings (public domain) · NASA photos (public domain)", 1505, 0.6, t, size=24, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "painted": s_painted, "found": s_found, "sim": s_sim, "hyades": s_hyades, "moon": s_moon,
         "later": s_later, "doubt": s_doubt, "end": s_end}

def frame(gt):
    for i, k in enumerate(ORDER):
        acc, dur = STARTS[k], DUR[k]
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
        out = sys.argv[2]
        for ts in [float(x) for x in sys.argv[3:]]:
            frame(ts).save(os.path.join(out, f"still_{ts:05.2f}.png"))
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
