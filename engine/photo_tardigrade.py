"""12.20.26 Tardigrade reel: dried ("tun") tardigrades could survive more than 1,000 years on Mars if shielded from UV.
Nearly 6,000 tuns were exposed to a simulated Martian atmosphere, Mars-like regolith simulant (MGS-1) and X-ray radiation.
The CO2 atmosphere had no significant effect; only a few survived the top dose of 6,000 grays (about double what Mars
delivers in ~39,000 years); the unwashed regolith simulant hurt them most.
Bakermans et al., "Survival of Anhydrobiotic Tardigrade Ramazzottius cf. varieornatus after Exposure to Martian
Environmental Conditions", Astrobiology (2026), doi:10.1177/15311074261507683 (Penn State Altoona, German Aerospace
Center, University of Parma, Aston University).
Real photos (engine/photos/12.20.26/credits.json): an SEM tardigrade (Schokraie et al. 2012), a live water bear
(Thomas Shahan), Mars globe (NASA/JPL/USGS), Gale Crater ground (NASA/JPL-Caltech/MSSS).
Cartoon diagrams for the tun, the lab "Mars" ingredients, the CO2 air and the radiation comparison.
Adds a reusable cartoon water_bear() (tun=0..1 curls it into a dried barrel-shaped tun) and hbar().
Usage: python3 photo_tardigrade.py stills 1.0 9.5 ...   |   python3 photo_tardigrade.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.20.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

SEM = ph.load(os.path.join(PD, "sem_milnesium.jpg"))        # 1572x1205 SEM, light grey background
WB = ph.load(os.path.join(PD, "waterbear_shahan.jpg"))      # 1130x760 live water bear on black
GLOBE = ph.load(os.path.join(PD, "mars_globe.jpg"))         # 1920x1920 Viking Mars globe
GROUND = ph.load(os.path.join(PD, "mars_ground.jpg"))       # 1850x500 Gale Crater ground
C_SEM = CR["sem_milnesium.jpg"]["onscreen"]
C_WB = CR["waterbear_shahan.jpg"]["onscreen"]
C_GLB = CR["mars_globe.jpg"]["onscreen"]
C_GRD = CR["mars_ground.jpg"]["onscreen"]

BG_SEM = ph.blurred_bg(SEM, dark=0.30, tint=(60, 40, 110))
BG_GLB = ph.blurred_bg(GLOBE, dark=0.40)
BG_GRD = ph.blurred_bg(GROUND, dark=0.42)
PR_WB = ph.framed_print(WB, 860, rot=-2)
PR_GRD = ph.framed_print(GROUND, 900, rot=1.5)
PR_SEM_S = ph.framed_print(SEM, 520, rot=-4)
PR_SEM_L = ph.framed_print(SEM, 900, rot=-2)
PR_GLB = ph.framed_print(GLOBE, 640, rot=2)

BODY = (236, 214, 190)
LINE = (120, 86, 70)
MARS = (214, 110, 60)

# scene lengths (s), matched to the voiceover's word timings / silences
DUR = {"hook": 4.40, "meet": 3.02, "dry": 6.40, "lab": 5.98, "air": 3.12, "rad": 7.90,
       "soil": 3.67, "shield": 4.52, "end": 4.10}
ORDER = ["hook", "meet", "dry", "lab", "air", "rad", "soil", "shield", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
def water_bear(d, cx, cy, s, t, tun=0.0, a=255, col=BODY, line=LINE, grey=0.0):
    """Cartoon tardigrade side view, body ~s wide, centred at (cx, cy). tun 0..1 pulls the legs in and
    squashes the body into a dried, barrel-shaped tun. grey 0..1 fades it to grey ('knocked out')."""
    if grey > 0:
        g = int(sum(col) / 3 * 0.75)
        col = tuple(int(c + (g - c) * grey) for c in col)
    c = col + (a,); o = line + (a,)
    lw = max(3, int(s * 0.03))
    k = clamp(tun)
    bw = s * (1 - 0.38 * k); bh = s * (0.42 + 0.08 * k)
    # legs (4 stubby legs with claws), retract as it becomes a tun
    legl = s * 0.16 * (1 - k)
    if legl > 2:
        for i in range(4):
            x = cx - bw * 0.36 + i * bw * 0.24
            sw = math.sin(t * 5 + i * 1.4) * s * 0.02 * (1 - k)
            y0 = cy + bh * 0.32
            d.rounded_rectangle([x - s * 0.05, y0, x + s * 0.05, y0 + legl], radius=int(s * 0.05), fill=c, outline=o, width=lw)
            for j in (-1, 0, 1):
                d.line([(x + sw, y0 + legl), (x + sw + j * s * 0.03, y0 + legl + s * 0.04)], fill=o, width=max(2, lw - 1))
    # body: overlapping segments
    for i in range(5):
        fx = -0.4 + i * 0.2
        sx = cx + fx * bw
        r = bh * (0.5 - 0.08 * abs(fx) * 2)
        d.ellipse([sx - bw * 0.16, cy - r, sx + bw * 0.16, cy + r], fill=c, outline=o, width=lw)
    d.ellipse([cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5], fill=c)
    for i in range(1, 5):
        sx = cx - bw * 0.5 + i * bw * 0.2
        d.arc([sx - bw * 0.06, cy - bh * 0.48, sx + bw * 0.06, cy + bh * 0.48], 250, 290, fill=o, width=lw)
        d.line([(sx, cy - bh * 0.42), (sx, cy + bh * 0.42)], fill=line + (int(a * 0.45),), width=max(2, lw - 1))
    d.ellipse([cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5], outline=o, width=lw)
    # head: snout + eye (gone when it is a tun)
    if k < 0.7:
        ea = int(a * (1 - k / 0.7))
        hx = cx - bw * 0.5
        d.ellipse([hx - s * 0.06, cy - s * 0.04, hx + s * 0.04, cy + s * 0.06], fill=col + (ea,), outline=line + (ea,), width=lw)
        d.ellipse([hx + s * 0.06, cy - bh * 0.22, hx + s * 0.1, cy - bh * 0.22 + s * 0.04], fill=(30, 20, 20, ea))

def check(d, cx, cy, r, p, col=(70, 200, 110)):
    if p <= 0: return
    a = int(255 * clamp(p))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
           fill=(255, 255, 255, a), width=int(r * 0.22), joint="curve")

def chip(d, cx, y, text, p, emoji_col=YEL, size=48):
    """A rounded label chip that pops in with progress p."""
    if p <= 0: return
    s = back(p)
    f = font(FONT_B, int(size * max(0.3, s)))
    tw = f.getlength(text)
    a = int(255 * clamp(p))
    hh = size * max(0.3, s)
    d.rounded_rectangle([cx - tw / 2 - 30, y - hh * 0.25, cx + tw / 2 + 30, y + hh * 1.25], radius=int(hh * 0.75), fill=(20, 18, 30, int(a * 0.85)), outline=emoji_col + (a,), width=5)
    d.text((cx - tw / 2, y - hh * 0.1), text, font=f, fill=WHITE + (a,))

def hbar(d, x0, y, wmax, frac, p, label, value, col, h=90):
    """Horizontal comparison bar growing with p; label above, value inside/right."""
    if p <= -0.2: return
    a = int(255 * clamp(p * 3))
    f = font(FONT_M, 40)
    d.text((x0, y - 58), label, font=f, fill=(225, 225, 240, a))
    d.rounded_rectangle([x0, y, x0 + wmax, y + h], radius=h // 2, fill=(255, 255, 255, int(a * 0.12)))
    ww = wmax * frac * ease(p)
    if ww > h:
        d.rounded_rectangle([x0, y, x0 + ww, y + h], radius=h // 2, fill=col + (a,))
    fb = font(FONT_B, 44)
    if value and p > 0.6:
        va = int(255 * clamp((p - 0.6) / 0.3))
        tw = fb.getlength(value)
        d.text((x0 + ww - tw - 30, y + (h - 56) / 2), value, font=fb, fill=INK + (va,))

def ray(d, x0, y0, x1, y1, t, a=255):
    """Zig-zag radiation ray."""
    n = 7
    pts = []
    for i in range(n + 1):
        f = i / n
        off = (16 if i % 2 else -16) * (1 if 0 < i < n else 0)
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        pts.append((x0 + dx * f - dy / L * off, y0 + dy * f + dx / L * off))
    d.line(pts, fill=(140, 255, 120, a), width=8, joint="curve")

# ---------- scenes ----------
def s_hook(t):
    im = BG_SEM.copy()
    sc = 1.0 + 0.06 * ph.smooth(t / DUR["hook"])
    ph.place(im, PR_SEM_L, 540, 975, scale=0.86 * sc, alpha=ease(t / 0.25))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "These tiny animals could survive on *Mars...*", 290, 0.05, t, size=84)
    if t > 2.7:
        panel(d, 1330, 1530)
        caption(d, "...for over *1,000 years!*", 1385, 2.8, t, size=78)
    ph.credit(d, C_SEM)
    return im

def s_meet(t):
    im = BG_SEM.copy()
    sc = 0.96 + 0.05 * ph.smooth(t / DUR["meet"])
    ph.place(im, PR_WB, 540, 960, scale=sc, alpha=ease(t / 0.3))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "*Tardigrades*", 300, 0.15, t, size=112)
    caption(d, "a.k.a. *water bears*", 1370, 1.85, t, size=84)
    ph.credit(d, C_WB)
    return im

def s_dry(t):
    im = BG_SEM.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Scientists dried out nearly", 290, 0.0, t, size=62, fnt=FONT_M)
    pc = clamp((t - 2.4) / 1.0)
    if t > 2.4:
        n = int(round(6000 * ease(pc) / 10) * 10)
        f = font(FONT_B, 200)
        s = f"{n:,}"
        a = int(255 * clamp((t - 2.4) / 0.3))
        d.text(((W - f.getlength(s)) / 2 + 6, 380 + 8), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
        d.text(((W - f.getlength(s)) / 2, 380), s, font=f, fill=YEL + (a,))
        caption(d, "of them", 610, 2.8, t, size=60, fnt=FONT_M)
    # cartoon water bear curls up into a tun (from "dormant balls" on)
    k = ease((t - 4.2) / 1.2)
    water_bear(d, 540, 1000 + 8 * math.sin(t * 2), 420, t, tun=k)
    if t > 0.3 and k < 0.05:
        ph.label_tag(d, 540, 1200, "ACTIVE", ease((t - 0.4) / 0.4), size=40)
    if k > 0.6:
        ph.label_tag(d, 540, 1200, "DRIED \"TUN\"", ease((t - 5.2) / 0.4), size=40)
    caption(d, "...into dormant balls called *tuns*", 1370, 3.95, t, size=70)
    return im

def s_lab(t):
    im = BG_GLB.copy(); d = ImageDraw.Draw(im, "RGBA")
    sc = 0.92 + 0.05 * ph.smooth(t / DUR["lab"])
    ph.place(im, PR_GLB, 540, 840, scale=sc, alpha=ease(t / 0.3))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Then they recreated *Mars* in the lab:", 290, 0.05, t, size=72)
    chip(d, 290, 1290, "Mars air", (t - 2.5) / 0.4)
    chip(d, 790, 1290, "Mars-like soil", (t - 3.5) / 0.4)
    chip(d, 540, 1420, "Radiation", (t - 4.9) / 0.4, emoji_col=(140, 255, 120))
    ph.credit(d, C_GLB)
    return im

def s_air(t):
    im = BG_GLB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, (255, 190, 150))
    caption(d, "Thin, *carbon dioxide* air?", 290, 0.05, t, size=80)
    # drifting CO2 molecules around a tun
    fm = font(FONT_B, 40)
    for i in range(7):
        ang = t * 0.6 + i * 2 * math.pi / 7
        x = 540 + math.cos(ang) * 330; y = 930 + math.sin(ang) * 230
        for dx, cc in ((-46, (210, 40, 40)), (0, (60, 60, 60)), (46, (210, 40, 40))):
            d.ellipse([x + dx - 22, y - 22, x + dx + 22, y + 22], fill=cc + (230,), outline=(255, 255, 255, 120), width=2)
    water_bear(d, 540, 930, 300, t, tun=1.0)
    check(d, 760, 780, 70, ease((t - 1.95) / 0.3))
    caption(d, "*No problem!*", 1370, 1.95, t, size=104)
    return im

def s_rad(t):
    im = BG_GLB.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "A *massive* radiation dose", 290, 0.1, t, size=82)
    x0, wmax = 100, 880
    hbar(d, x0, 620, wmax, 0.5, (t - 2.3) / 0.8, "Mars surface: ~39,000 years", "", (230, 140, 80))
    hbar(d, x0, 830, wmax, 1.0, (t - 3.5) / 1.0, "Lab: 6,000 grays", "2x", (140, 255, 120))
    # a row of tuns that get zapped and go grey
    g = ease((t - 6.0) / 0.9)
    for i in range(5):
        x = 180 + i * 180
        if 4.6 < t < 7.2 and (int(t * 8) + i) % 3 == 0:
            ray(d, x - 60, 1000, x, 1110, t)
        water_bear(d, x, 1150, 120, t, tun=1.0, grey=g if i != 2 else 0.0)
    if t > 6.0:
        panel(d, 1300, 1520)
        caption(d, "...knocked out *almost all* of them", 1340, 6.05, t, size=70, maxw=940)
    return im

def s_soil(t):
    im = ph.kenburns(GROUND, t, DUR["soil"] + 0.5, z0=1.0, z1=1.08, c0=(0.45, 0.5), c1=(0.5, 0.5))
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "The real *surprise?*", 290, 0.1, t, size=96)
    if t > 1.2:
        panel(d, 1300, 1520)
        caption(d, "Mars-like *soil* hurt them the *most*", 1335, 1.3, t, size=72, maxw=940)
    ph.label_tag(d, 540, 520, "Real Mars ground · Gale Crater", ease((t - 0.6) / 0.4), size=34)
    ph.credit(d, C_GRD)
    return im

def s_shield(t):
    im = BG_GRD.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    # cross-section: ground band with a tun hiding underground, UV rays stopped at the surface
    gy = 1000
    d.rectangle([0, gy, W, 1260], fill=MARS + (235,))
    for i in range(40):
        x = (i * 97) % W; y = gy + 30 + (i * 53) % 210
        d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(150, 70, 40, 220))
    d.line([(0, gy), (W, gy)], fill=(250, 170, 110, 255), width=6)
    fu = font(FONT_B, 44)
    for i in range(4):
        x = 180 + i * 240
        ph_ = (t * 1.2 + i * 0.25) % 1.0
        y1 = 560 + (gy - 20 - 560) * ph_
        d.line([(x, 560), (x, y1)], fill=(190, 120, 255, 200), width=10)
        d.text((x - 30, 500), "UV", font=fu, fill=(190, 120, 255, 230))
    water_bear(d, 540, 1150, 170, t, tun=1.0)
    caption(d, "Shielded from *UV...*", 290, 0.05, t, size=90)
    caption(d, "...dried water bears could last *1,000+ years*", 1330, 1.5, t, size=70, maxw=940)
    return im

def s_end(t):
    im = BG_SEM.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Water bears: tougher than *Mars*", 270, 0.05, t, size=74)
    ph.place(im, PR_SEM_S, 540, 790 + 8 * math.sin(t * 1.5), scale=0.95 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Bakermans et al., Astrobiology (2026)", 1425, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    caption(d, "Photos: Schokraie et al. CC BY 2.5 · T. Shahan CC BY 2.0 · NASA", 1480, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "dry": s_dry, "lab": s_lab, "air": s_air, "rad": s_rad,
         "soil": s_soil, "shield": s_shield, "end": s_end}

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
