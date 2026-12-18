"""12.18.26 GiantScorpion reel: Praearcturus gigas, the largest known scorpion (~1 m, pincers ~16 cm), from the
Early Devonian (~415 million years ago) of England and Wales. Long mistaken for a giant crustacean (Howard et al.,
Palaeontology 2026; Natural History Museum London + University of Manchester).
Real photos (engine/photos/12.18.26/credits.json): a Praearcturus fossil fragment (Yale Peabody), a modern emperor
scorpion for comparison, a woodlouse. Cartoon diagrams for the 1 m size, the reveal and the lobster-like flaps.
Adds a reusable cartoon scorpion() (tail grows in with tail=0..1, belly flaps with flaps=0..1) and ruler().
Usage: python3 photo_giantscorpion.py stills 1.0 9.5 ...   |   python3 photo_giantscorpion.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.18.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

FOSSIL = ph.load(os.path.join(PD, "praearcturus.jpg"))   # 960x640 Praearcturus sp. fragment, YPM
EMP = ph.load(os.path.join(PD, "emperor.jpg"))           # 1280x881 modern emperor scorpion
LOUSE = ph.load(os.path.join(PD, "woodlouse.jpg"))       # 1280x960 common shiny woodlouse
C_FOS = CR["praearcturus.jpg"]["onscreen"]
C_EMP = CR["emperor.jpg"]["onscreen"]
C_LOU = CR["woodlouse.jpg"]["onscreen"]

BG_FOS = ph.blurred_bg(FOSSIL, dark=0.42)
BG_EMP = ph.blurred_bg(EMP, dark=0.40)
PR_FOS = ph.framed_print(FOSSIL, 860, rot=-2.5)
PR_FOS_S = ph.framed_print(FOSSIL, 600, rot=3)
SCORP = (196, 120, 70)
DARK = (110, 60, 30)

# scene lengths (s), matched to the voiceover's word timings
DUR = {"hook": 3.07, "size": 3.65, "pincer": 3.04, "name": 4.96, "time": 4.65, "mystery": 3.65,
       "louse": 4.80, "reveal": 3.14, "flaps": 4.62, "end": 4.0}
ORDER = ["hook", "size", "pincer", "name", "time", "mystery", "louse", "reveal", "flaps", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
def scorpion(d, cx, cy, L, t, tail=1.0, flaps=0.0, a=255, col=SCORP, line=DARK):
    """Side-on/top-down cartoon scorpion facing right, body length ~L (head to tail base) centred at (cx, cy).
    tail 0..1 grows the curled tail in segment by segment; flaps 0..1 pops lobster-like flaps under the belly."""
    c = col + (a,); o = line + (a,)
    lw = max(3, int(L * 0.012))
    # legs (4 pairs)
    for i in range(4):
        x = cx - L * 0.12 + i * L * 0.11
        sw = math.sin(t * 6 + i * 1.3) * L * 0.015
        for sg in (-1, 1):
            k1 = (x + L * 0.02, cy + sg * L * 0.14)
            k2 = (x - L * 0.03 + sw, cy + sg * L * 0.26)
            d.line([(x, cy + sg * L * 0.05), k1, k2], fill=o, width=lw + 4, joint="curve")
            d.line([(x, cy + sg * L * 0.05), k1, k2], fill=c, width=lw, joint="curve")
    # flaps under the abdomen
    if flaps > 0:
        for i in range(4):
            q = back((flaps * 5 - i) / 1.2)
            if q <= 0: continue
            x = cx - L * 0.30 + i * L * 0.075
            for sg in (-1, 1):
                fx, fy = x, cy + sg * L * 0.10
                r = L * 0.05 * q
                wob = math.sin(t * 8 + i) * 0.25
                d.ellipse([fx - r, fy - r * (0.6 + wob * 0.2), fx + r, fy + r * (0.6 + wob * 0.2)], fill=(120, 200, 255, a), outline=(30, 90, 150, a), width=4)
    # abdomen segments (back to front)
    for i in range(7):
        x = cx - L * 0.36 + i * L * 0.075
        rx = L * 0.06; ry = L * (0.085 + 0.02 * math.sin(i / 6 * math.pi))
        d.ellipse([x - rx, cy - ry, x + rx, cy + ry], fill=c, outline=o, width=lw)
    # carapace (head)
    hx = cx + L * 0.20
    d.rounded_rectangle([hx - L * 0.09, cy - L * 0.10, hx + L * 0.10, cy + L * 0.10], radius=int(L * 0.06), fill=c, outline=o, width=lw)
    d.ellipse([hx + L * 0.02, cy - L * 0.03, hx + L * 0.05, cy], fill=INK + (a,))
    d.ellipse([hx + L * 0.02, cy + L * 0.005, hx + L * 0.05, cy + L * 0.035], fill=INK + (a,))
    # pedipalps + pincers
    for sg in (-1, 1):
        p1 = (hx + L * 0.08, cy + sg * L * 0.07)
        p2 = (hx + L * 0.18, cy + sg * L * 0.20)
        p3 = (hx + L * 0.30, cy + sg * L * 0.17)
        d.line([p1, p2, p3], fill=o, width=lw * 3 + 4, joint="curve")
        d.line([p1, p2, p3], fill=c, width=lw * 3, joint="curve")
        px, py = hx + L * 0.36, cy + sg * L * 0.17
        d.ellipse([px - L * 0.08, py - L * 0.05, px + L * 0.06, py + L * 0.05], fill=c, outline=o, width=lw)
        snap = 0.25 + 0.15 * math.sin(t * 4)
        d.polygon([(px + L * 0.04, py - sg * L * 0.03), (px + L * 0.17, py - sg * L * 0.01), (px + L * 0.06, py + sg * L * 0.005)], fill=c, outline=o)
        d.polygon([(px + L * 0.04, py + sg * L * 0.02), (px + L * 0.15, py + sg * L * (0.02 + snap * 0.1)), (px + L * 0.05, py + sg * L * 0.045)], fill=c, outline=o)
    # tail: segments curling up and over to the right
    n = 6
    shown = tail * n
    tx, ty = cx - L * 0.40, cy
    ang = math.pi  # pointing left
    for i in range(n):
        q = clamp(shown - i)
        if q <= 0: break
        ang += 0.42  # curl up and over the back
        seg = L * 0.085
        nx, ny = tx + math.cos(ang) * seg, ty + math.sin(ang) * seg
        r = L * (0.045 - i * 0.003) * q
        d.ellipse([nx - r, ny - r, nx + r, ny + r], fill=c, outline=o, width=lw)
        tx, ty = nx, ny
    if shown >= n:
        sx, sy = tx + math.cos(ang - 0.5) * L * 0.07, ty + math.sin(ang - 0.5) * L * 0.07
        d.polygon([(tx, ty - L * 0.03), (tx + L * 0.01, ty + L * 0.03), (sx, sy)], fill=(230, 80, 60, a), outline=o)

def ruler(d, x0, x1, y, p, label="1 METER", a=255):
    x = x0 + (x1 - x0) * ease(p)
    d.rounded_rectangle([x0, y, x, y + 46], radius=10, fill=YEL + (a,))
    for i in range(11):
        tx = x0 + (x1 - x0) * i / 10
        if tx > x: break
        h = 34 if i % 5 == 0 else 20
        d.line([tx, y, tx, y + h], fill=INK + (a,), width=4)
    if p > 0.9:
        f = font(FONT_B, 54)
        d.text(((x0 + x1) / 2 - f.getlength(label) / 2, y + 60), label, font=f, fill=WHITE + (a,))

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(EMP, t, DUR["hook"], z0=1.0, z1=1.12, c0=(0.55, 0.5), c1=(0.6, 0.52))
    im = ph.shade(im, strength=1.15)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "The *BIGGEST*", 270, 0.0, t, size=120)
    caption(d, "scorpion ever found...", 425, 0.6, t, size=80)
    caption(d, "...wasn't this one", 1380, 1.6, t, size=70, fnt=FONT_M)
    caption(d, "(a modern emperor scorpion)", 1475, 1.6, t, size=36, fnt=FONT_M, col=(215, 215, 230))
    ph.credit(d, C_EMP)
    return im

def s_size(t):
    im = BG_FOS.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It was about *1 meter* long", 290, 0.0, t, size=78)
    sc = ease(t / 0.8)
    scorpion(d, 495, 800, 700 * (0.7 + 0.3 * sc), t, a=int(255 * clamp(t / 0.4)))
    ruler(d, 75, 1005, 1140, clamp((t - 0.3) / 1.0))
    if t > 1.95:
        panel(d, 1330, 1520)
        caption(d, "that's over *3 feet!*", 1365, 1.95, t, size=90)
    return im

def s_pincer(t):
    im = ph.kenburns(EMP, t, DUR["pincer"], z0=1.35, z1=1.6, c0=(0.78, 0.62), c1=(0.82, 0.64))
    im = ph.shade(im, strength=1.15)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Its *pincers* alone?", 290, 0.0, t, size=88)
    if t > 1.5:
        panel(d, 1290, 1530)
        caption(d, "*16 cm* (6 inches)", 1320, 1.5, t, size=96)
        caption(d, "pictured: a modern scorpion's claw", 1450, 1.7, t, size=34, fnt=FONT_M, col=(215, 215, 230))
    ph.credit(d, C_EMP)
    return im

def s_name(t):
    im = BG_FOS.copy()
    ph.place(im, PR_FOS, 540, 820, scale=0.95 + 0.05 * ph.smooth(t / DUR["name"]), alpha=ease(t / 0.3))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Meet", 270, 0.0, t, size=56, fnt=FONT_M)
    caption(d, "*Praearcturus gigas*", 345, 0.35, t, size=92)
    caption(d, "a real Praearcturus fossil fragment", 1150, 0.7, t, size=34, fnt=FONT_M, col=(215, 215, 230))
    if t > 2.3:
        panel(d, 1290, 1540)
        caption(d, "It prowled floodplains in", 1312, 2.3, t, size=54, fnt=FONT_M)
        caption(d, "*England & Wales*", 1395, 2.9, t, size=88)
    ph.credit(d, C_FOS)
    return im

def s_time(t):
    im = ph.kenburns(FOSSIL, t, DUR["time"], z0=1.0, z1=1.15, c0=(0.48, 0.45), c1=(0.5, 0.42))
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    panel(d, 260, 640, a=170)
    caption(d, "*415 million*", 290, 0.0, t, size=120)
    caption(d, "years ago", 450, 0.5, t, size=80)
    if t > 2.6:
        panel(d, 1300, 1530)
        caption(d, "before *trees* even existed!", 1335, 2.64, t, size=74, maxw=960)
    ph.credit(d, C_FOS)
    return im

def s_mystery(t):
    im = BG_FOS.copy()
    ph.place(im, PR_FOS_S, 540, 860 + 6 * math.sin(t * 2), scale=1.0, alpha=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "For *150+ years,*", 290, 0.0, t, size=92)
    caption(d, "its fossils were a *mystery*", 420, 0.9, t, size=72)
    fq = font(FONT_B, 150)
    for i, (x, y) in enumerate([(170, 700), (880, 760), (200, 1120), (860, 1150)]):
        q = back((t - 1.2 - i * 0.25) / 0.4)
        if q > 0:
            d.text((x - 40, y - 80 * q + 30 * math.sin(t * 3 + i)), "?", font=fq, fill=YEL + (int(240 * clamp(q)),))
    ph.credit(d, C_FOS)
    return im

def s_louse(t):
    im = ph.kenburns(LOUSE, t, DUR["louse"], z0=1.0, z1=1.12, c0=(0.45, 0.5), c1=(0.5, 0.48))
    im = ph.shade(im, strength=1.15)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Scientists thought:", 270, 0.0, t, size=60, fnt=FONT_M)
    caption(d, "a *giant crustacean*", 350, 0.0, t, size=88)
    caption(d, "...like a *woodlouse!*", 470, 2.35, t, size=72)
    if t > 3.45:
        panel(d, 1320, 1520)
        caption(d, "The *tail* was missing!", 1360, 3.45, t, size=80)
    ph.credit(d, C_LOU)
    return im

def s_reveal(t):
    im = Image.new("RGB", (W, H)); im.paste(grad((40, 24, 70), (14, 18, 42)))
    d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "New comparisons show...", 290, 0.0, t, size=70)
    scorpion(d, 500, 900, 640, t, tail=clamp((t - 0.6) / 1.4))
    if t > 2.1:
        panel(d, 1320, 1530)
        caption(d, "it was a *SCORPION!*", 1355, 2.1, t, size=96)
    return im

def s_flaps(t):
    im = Image.new("RGB", (W, H)); im.paste(grad((22, 28, 60), (40, 24, 70)))
    d = ImageDraw.Draw(im, "RGBA")
    # water (left) and land (right) behind the scorpion
    wa = int(150 * ease((t - 2.2) / 0.6))
    if wa > 0:
        d.rectangle([0, 1000, W // 2, 1260], fill=(40, 120, 200, wa))
        for i in range(6):
            x = i * 100 + (t * 60) % 100
            d.arc([x - 50, 990, x + 50, 1030], 200, 340, fill=(170, 220, 255, wa), width=6)
        d.rectangle([W // 2, 1000, W, 1260], fill=(120, 90, 50, wa))
        f = font(FONT_B, 44)
        d.text((150, 1185), "WATER", font=f, fill=WHITE + (wa,))
        d.text((W // 2 + 170, 1185), "LAND", font=f, fill=WHITE + (wa,))
    caption(d, "*Flaps* on its belly,", 280, 0.0, t, size=84)
    caption(d, "like a *lobster's*", 395, 1.05, t, size=74)
    shift = 40 * math.sin(t * 1.6) * ease((t - 2.2) / 0.6)
    scorpion(d, 500 + shift, 800, 640, t, flaps=clamp((t - 0.2) / 1.0))
    if t > 2.3:
        panel(d, 1300, 1540)
        caption(d, "hint it moved between", 1320, 2.3, t, size=58, fnt=FONT_M)
        caption(d, "*water and land*", 1405, 2.5, t, size=88)
    return im

def s_end(t):
    im = BG_FOS.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A *1-meter* scorpion, 415 million years ago", 270, 0.0, t, size=64)
    ph.place(im, PR_FOS_S, 540, 820 + 8 * math.sin(t * 1.5), scale=0.92 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1180, W - 150, 1340], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1213), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1360, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Howard et al., Palaeontology (2026)", 1460, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=960)
    caption(d, "Photos: J. Utrup/YPM, CC0 · Psychonaught, PD · Katja Schulz, CC BY 2.0", 1510, 0.6, t, size=25, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "size": s_size, "pincer": s_pincer, "name": s_name, "time": s_time, "mystery": s_mystery,
         "louse": s_louse, "reveal": s_reveal, "flaps": s_flaps, "end": s_end}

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
