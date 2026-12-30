"""12.30.26 Bennu reel: every building block of ATP (adenine, ribose and a triphosphate chain) has now been found in
the asteroid Bennu samples returned by NASA's OSIRIS-REx (121.6 g, landed in the Utah desert on 24 Sept 2023).
Adenine and ribose were found earlier; triphosphate (with polyphosphate chains up to 7 units) is new. ATP itself was
NOT detected, and the findings are not evidence of life: they show the ingredients can form without life in space.
H. Naraoka et al., "Polyphosphates in samples from asteroid Bennu", Nature Astronomy (11 Dec 2026),
doi:10.1038/s41550-026-03037-8 (JAXA lead). Companion: Y. Hirakawa et al., "Evidence of abiotic phosphorylation in
samples from asteroid Bennu", Nature (2 Dec 2026), doi:10.1038/s41586-026-11329-2 (JAMSTEC lead).
Photos in engine/photos/12.30.26/ (credits.json, all NASA, public domain). Molecule and asteroid beats are diagrams.
Adds reusable atp_molecule() (adenine rings + ribose + phosphate chain, each part can fade/fly in or be ticked),
asteroid() (a spinning-top rubble asteroid with optional glowing brine veins) and cell_battery().
Usage: python3 photo_bennu.py stills 1.0 9.5 ...   |   python3 photo_bennu.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.30.26")
CR = json.load(open(os.path.join(PD, "credits.json")))
USED = ["capsule_close.jpg", "capsule_wide.jpg", "sample_tray.jpg", "sample_vial.jpg"]
P = {n: ph.load(os.path.join(PD, n)) for n in USED}
C = {n: CR[n]["onscreen"] for n in USED}

BG_SPACE = grad((10, 12, 34), (36, 26, 74))
BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_END = grad((40, 28, 80), (14, 18, 42))
BGB = {n: ph.blurred_bg(P[n], dark=0.42) for n in USED}
PR = {"capsule_close.jpg": ph.framed_print(P["capsule_close.jpg"], 860, rot=-2),
      "capsule_wide.jpg": ph.framed_print(P["capsule_wide.jpg"], 860, rot=2),
      "sample_tray.jpg": ph.framed_print(P["sample_tray.jpg"], 760, rot=-2),
      "sample_vial.jpg": ph.framed_print(P["sample_vial.jpg"], 640, rot=2)}
PR_END = ph.framed_print(P["sample_tray.jpg"], 520, rot=-3)

ADEN = (90, 160, 255); RIBO = (255, 150, 80); PHOS = YEL; ROCK = (92, 88, 96); ROCK_D = (58, 55, 64)

DUR = {"hook": 4.37, "atp": 3.00, "parts": 6.22, "landing": 6.97, "already": 3.21, "japan": 4.01,
       "triphos": 1.66, "notatp": 3.88, "space": 3.44, "end": 3.24}
ORDER = ["hook", "atp", "parts", "landing", "already", "japan", "triphos", "notatp", "space", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

_SCR = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
def pcap(d, text, t_in, t, size=80, y=1300, maxw=900, ymax=1530):
    """Caption in a dark panel sized to its line count, kept above the bottom UI zone."""
    if t < t_in: return
    h = caption(_SCR, text, 0, -10, 10, size=size, maxw=maxw)
    y = min(y, ymax - 34 - h)
    d.rounded_rectangle([40, y - 34, W - 40, y + h + 22], radius=40, fill=(20, 18, 30, 205))
    caption(d, text, y, t_in, t, size=size, maxw=maxw)

def stars(d, t, n=60):
    for i in range(n):
        x = (i * 173) % W; y = 220 + (i * 311) % 1500
        tw = 0.5 + 0.5 * math.sin(t * 2.2 + i)
        r = 2 + (i % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(70 + 120 * tw)))

# ---------- reusable cartoon bits ----------
def poly(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]

def tick(d, x, y, s, a=255, col=(90, 220, 120)):
    d.ellipse([x - s, y - s, x + s, y + s], fill=col + (a,))
    d.line([(x - s * 0.45, y), (x - s * 0.1, y + s * 0.4), (x + s * 0.5, y - s * 0.4)], fill=WHITE + (a,), width=max(4, int(s * 0.22)))

def atp_molecule(d, cx, cy, s, pa=1.0, pr=1.0, pp=1.0, fly=0.0, glow=0.0, labels=True, ticks=(0, 0, 0)):
    """Cartoon ATP: phosphate chain (3 yellow P balls) - ribose (orange pentagon) - adenine (blue 6+5 rings).
    pa/pr/pp = opacity of adenine / ribose / phosphates; fly 1->0 slides the phosphates in from the left;
    glow pulses a halo round the phosphates; ticks = per-part green tick opacities."""
    f = font(FONT_B, int(46 * s)); fl = font(FONT_B, int(34 * s))
    rx = cx + 40 * s; ry = cy
    ax = cx + 270 * s; ay = cy - 10 * s
    px0 = cx - 380 * s - 700 * s * ease(fly)
    # bonds
    if pr > 0 and pa > 0:
        d.line([(rx + 70 * s, ry), (ax - 110 * s, ay)], fill=(220, 220, 235, int(255 * min(pr, pa))), width=int(12 * s))
    if pp > 0 and pr > 0:
        d.line([(px0 + 300 * s, cy), (rx - 80 * s, ry)], fill=(220, 220, 235, int(255 * min(pp, pr))), width=int(12 * s))
    # ribose
    if pr > 0:
        d.polygon(poly(rx, ry, 92 * s, 5, -math.pi / 2), fill=RIBO + (int(255 * pr),), outline=WHITE + (int(255 * pr),))
        d.text((rx - f.getlength("R") / 2, ry - 30 * s), "R", font=f, fill=INK + (int(255 * pr),))
        if labels:
            d.text((rx - fl.getlength("ribose") / 2, ry + 110 * s), "ribose", font=fl, fill=RIBO + (int(255 * pr),))
        if ticks[1]: tick(d, rx + 70 * s, ry - 90 * s, 34 * s, int(255 * ticks[1]))
    # adenine: hexagon + pentagon
    if pa > 0:
        a = int(255 * pa)
        d.polygon(poly(ax, ay, 88 * s, 6, 0), fill=ADEN + (a,), outline=WHITE + (a,))
        d.polygon(poly(ax + 150 * s, ay, 74 * s, 5, math.pi), fill=ADEN + (a,), outline=WHITE + (a,))
        d.text((ax + 40 * s - f.getlength("A") / 2, ay - 30 * s), "A", font=f, fill=INK + (a,))
        if labels:
            d.text((ax + 70 * s - fl.getlength("adenine") / 2, ay + 110 * s), "adenine", font=fl, fill=ADEN + (a,))
        if ticks[0]: tick(d, ax + 190 * s, ay - 100 * s, 34 * s, int(255 * ticks[0]))
    # phosphates
    if pp > 0:
        a = int(255 * pp)
        if glow > 0:
            gr = 190 * s
            d.ellipse([px0 + 150 * s - gr * 1.4, cy - gr, px0 + 150 * s + gr * 1.4, cy + gr], fill=(255, 230, 120, int(55 * glow * pp)))
        for i in range(3):
            x = px0 + i * 110 * s + 40 * s
            if i < 2:
                d.line([(x, cy), (x + 110 * s, cy)], fill=(220, 220, 235, a), width=int(12 * s))
        for i in range(3):
            x = px0 + i * 110 * s + 40 * s
            d.ellipse([x - 46 * s, cy - 46 * s, x + 46 * s, cy + 46 * s], fill=PHOS + (a,), outline=WHITE + (a,), width=max(2, int(4 * s)))
            d.text((x - f.getlength("P") / 2, cy - 30 * s), "P", font=f, fill=INK + (a,))
        if labels:
            s3 = "3 phosphates"
            d.text((px0 + 150 * s - fl.getlength(s3) / 2, cy + 110 * s), s3, font=fl, fill=PHOS + (a,))
        if ticks[2]: tick(d, px0 + 260 * s, cy - 90 * s, 34 * s, int(255 * ticks[2]))

def asteroid(d, cx, cy, r, t, veins=0.0, a=255):
    """Bennu-ish spinning-top rubble asteroid with boulders; veins 0->1 adds glowing salty-water veins."""
    pts = []
    for i in range(40):
        ang = 2 * math.pi * i / 40
        rr = r * (1 + 0.06 * math.sin(ang * 5 + 1.3) + 0.04 * math.sin(ang * 9))
        yy = math.sin(ang) * rr * 0.86
        xx = math.cos(ang) * rr * (1 + 0.12 * (1 - abs(math.sin(ang))))
        pts.append((cx + xx, cy + yy))
    d.polygon(pts, fill=ROCK + (a,))
    d.line([(cx - r * 1.08, cy), (cx + r * 1.08, cy)], fill=ROCK_D + (a,), width=int(r * 0.05))  # equatorial ridge
    for i in range(14):
        ang = i * 2.39996 + t * 0.15
        rr = r * 0.75 * math.sqrt((i + 0.5) / 14)
        bx = cx + math.cos(ang) * rr; by = cy + math.sin(ang) * rr * 0.8
        br = r * (0.05 + 0.04 * (i % 3))
        d.ellipse([bx - br, by - br * 0.8, bx + br, by + br * 0.8], fill=ROCK_D + (a,))
        d.ellipse([bx - br * 0.6, by - br * 0.7, bx + br * 0.2, by - br * 0.1], fill=(130, 126, 136, a))
    if veins > 0:
        va = int(a * veins * (0.75 + 0.25 * math.sin(t * 4)))
        for k in range(4):
            x0 = cx - r * 0.7 + k * r * 0.45; y0 = cy - r * 0.55 + (k % 2) * r * 0.2
            seg = [(x0, y0)]
            for j in range(4):
                seg.append((seg[-1][0] + r * 0.12 * math.cos(k + j), seg[-1][1] + r * 0.22))
            d.line(seg, fill=(240, 240, 255, va), width=int(r * 0.045))
            d.line(seg, fill=(120, 220, 255, va), width=int(r * 0.02))

def cell_battery(d, cx, cy, s, charge, a=255):
    """A cell outline with a battery inside, labelled ATP (life's energy)."""
    d.ellipse([cx - 330 * s, cy - 260 * s, cx + 330 * s, cy + 260 * s], fill=(90, 200, 150, int(a * 0.35)), outline=(160, 255, 200, a), width=int(10 * s))
    d.ellipse([cx + 120 * s, cy - 170 * s, cx + 240 * s, cy - 60 * s], fill=(120, 90, 200, int(a * 0.8)))  # nucleus
    bw, bh = 300 * s, 150 * s
    d.rounded_rectangle([cx - bw / 2 - 40 * s, cy - bh / 2 + 20 * s, cx + bw / 2 - 40 * s, cy + bh / 2 + 20 * s], radius=int(24 * s), outline=WHITE + (a,), width=int(10 * s))
    d.rectangle([cx + bw / 2 - 40 * s, cy - 30 * s + 20 * s, cx + bw / 2 - 10 * s, cy + 30 * s + 20 * s], fill=WHITE + (a,))
    fw = (bw - 40 * s) * clamp(charge)
    d.rounded_rectangle([cx - bw / 2 - 20 * s, cy - bh / 2 + 40 * s, cx - bw / 2 - 20 * s + max(4, fw), cy + bh / 2], radius=int(14 * s), fill=YEL + (a,))
    f = font(FONT_B, int(54 * s))
    d.text((cx - 40 * s - f.getlength("ATP") / 2, cy + 120 * s), "ATP", font=f, fill=YEL + (a,))

def stamp(d, cx, cy, text, p, col=(235, 70, 70), size=96):
    if p <= 0: return
    sc = 1 + 0.6 * (1 - ease(p)); a = int(255 * clamp(p * 2))
    f = font(FONT_B, int(size * sc)); tw = f.getlength(text)
    box = Image.new("RGBA", (int(tw + 80), int(size * sc * 1.6)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([4, 4, box.width - 4, box.height - 4], radius=24, fill=(20, 18, 30, int(a * 0.7)), outline=col + (a,), width=10)
    bd.text((40, box.height * 0.12), text, font=f, fill=col + (a,))
    box = box.rotate(-7, resample=Image.BICUBIC, expand=True)
    d._image.paste(box, (int(cx - box.width / 2), int(cy - box.height / 2)), box)

# ---------- scenes ----------
def photo_scene(name, t, dur, cy=860, z=0.05):
    im = BGB[name].copy()
    ph.place(im, PR[name], 540, cy, scale=0.96 + z * ease(t / dur))
    return im

def s_hook(t):
    im = photo_scene("capsule_close.jpg", t, DUR["hook"], cy=880)
    im = ph.shade(im, bottom=True, strength=0.95); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C["capsule_close.jpg"])
    caption(d, "An *asteroid* just gave us every ingredient...", 280, 0.05, t, size=80, maxw=980)
    if t > 1.9:
        pcap(d, "...of *life's energy molecule!*", 1.95, t, size=84)
    return im

def s_atp(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Every cell in your body...", 290, 0.1, t, size=90)
    p = ease(t / 0.5)
    cell_battery(d, 540, 860, 1.25, 0.15 + 0.85 * ease((t - 1.4) / 1.0), a=int(255 * p))
    if t > 1.45:
        pcap(d, "...runs on *ATP*", 1.5, t, size=84)
    return im

def s_parts(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Built from *3 parts*", 290, 0.1, t, size=100)
    pa = ease((t - 1.95) / 0.4); pr = ease((t - 3.4) / 0.4); pp = ease((t - 4.75) / 0.4)
    atp_molecule(d, 470, 860, 0.9, pa=pa, pr=pr, pp=pp, fly=1 - pp)
    if t > 1.95:
        txt = "*adenine*" if t < 3.4 else ("*adenine* + a sugar, *ribose*" if t < 4.75 else "+ a chain of *3 phosphates*")
        start = 1.95 if t < 3.4 else (3.4 if t < 4.75 else 4.75)
        pcap(d, txt, start, t, size=80)
    return im

def s_landing(t):
    im = photo_scene("capsule_wide.jpg", t, DUR["landing"], cy=860)
    im = ph.shade(im, bottom=True, strength=0.95); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C["capsule_wide.jpg"])
    caption(d, "2023: *OSIRIS-REx* capsule lands", 290, 0.3, t, size=84, maxw=980)
    ph.label_tag(d, 540, 1100, "Utah desert, Sept 24, 2023", clamp((t - 5.8) / 0.3), size=38)
    if t > 3.3:
        pcap(d, "carrying about *120 g* of asteroid *Bennu*", 3.35, t, size=76)
    return im

def s_already(t):
    im = photo_scene("sample_tray.jpg", t, DUR["already"], cy=820)
    im = ph.shade(im, bottom=True, strength=0.95); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C["sample_tray.jpg"])
    caption(d, "Already found in it:", 280, 0.3, t, size=90)
    ph.label_tag(d, 540, 1150, "Bennu rocks and dust", clamp((t - 0.4) / 0.3), size=36)
    if t > 1.4:
        d.rounded_rectangle([40, 1270, W - 40, 1520], radius=40, fill=(20, 18, 30, 205))
        f = font(FONT_B, 76)
        for i, (nm, col, tt) in enumerate([("adenine", ADEN, 1.5), ("ribose", RIBO, 2.3)]):
            p = ease((t - tt) / 0.3)
            if p <= 0: continue
            y = 1300 + i * 100
            tick(d, 300, y + 44, 34, int(255 * p))
            d.text((360, y), nm, font=f, fill=col + (int(255 * p),))
    return im

def s_japan(t):
    im = photo_scene("sample_vial.jpg", t, DUR["japan"], cy=890)
    im = ph.shade(im, bottom=True, strength=0.95); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C["sample_vial.jpg"])
    caption(d, "Teams led by scientists in *Japan*...", 290, 0.3, t, size=80, maxw=980)
    if t > 2.6:
        pcap(d, "found the *last piece*", 2.65, t, size=84)
    return im

def s_triphos(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The *triphosphate* chain!", 290, 0.05, t, size=96)
    fl = ease(t / 0.55)
    atp_molecule(d, 470, 860, 0.9, pa=1, pr=1, pp=1, fly=1 - fl, glow=0,
                 ticks=(1, 1, ease((t - 0.6) / 0.3)))
    caption(d, "Nature Astronomy, 2026 (JAXA-led)", 1330, 0.4, t, size=46, fnt=FONT_M, col=(210, 210, 235))
    return im

def s_notatp(t):
    im = BGB["sample_tray.jpg"].copy(); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C["sample_tray.jpg"])
    caption(d, "But they did *NOT* find ATP itself", 280, 0.25, t, size=86, maxw=960)
    atp_molecule(d, 480, 820, 0.8, labels=False)
    d.line([(150, 640), (930, 1000)], fill=(235, 70, 70, int(255 * ease((t - 0.7) / 0.3))), width=18)
    if t > 2.2:
        stamp(d, 540, 1300, "NOT ALIEN LIFE", (t - 2.25) / 0.35, size=88)
    return im

def s_space(t):
    im = BG_SPACE.copy(); d = ImageDraw.Draw(im, "RGBA"); stars(d, t)
    caption(d, "But life's ingredients can *cook up in space*", 280, 0.25, t, size=82, maxw=960)
    asteroid(d, 540, 860, 300, t, veins=ease((t - 0.6) / 0.6))
    ph.label_tag(d, 540, 1210, "salty water drying out inside rock", clamp((t - 1.1) / 0.3), size=38)
    caption(d, "Illustration: Nerd Burps", 1330, 0.2, t, size=32, fnt=FONT_M, col=(180, 180, 210))
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Space chemistry is *wild*", 270, 0.05, t, size=84)
    ph.place(im, PR_END, 540, 720, scale=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1100, W - 150, 1260], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1133), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1280, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Naraoka et al., Nature Astronomy (2026) · OSIRIS-REx", 1385, 0.5, t, size=28, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: NASA (K. Barber, E. Blumenfeld & J. Aebersold, Goddard) · Diagrams: Nerd Burps", 1440, 0.6, t, size=25, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "atp": s_atp, "parts": s_parts, "landing": s_landing, "already": s_already,
         "japan": s_japan, "triphos": s_triphos, "notatp": s_notatp, "space": s_space, "end": s_end}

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
