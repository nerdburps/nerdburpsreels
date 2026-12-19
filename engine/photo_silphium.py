"""12.19.26 Silphium reel: the ancient "miracle plant" of Cyrene (modern Libya) that the Romans may have used up.
Stamped on Cyrene's coins, used as seasoning and medicine (and maybe contraception); Julius Caesar kept a stock in
the treasury; Pliny the Elder says the last stalk went to Emperor Nero. A rare giant fennel in Turkey, Ferula
drudeana, looks like it, but that is unproven. Sources: T. J. Derrick (Macquarie Univ.), The Conversation /
ScienceDaily Dec 18 2026; National Geographic (Miski, Plants 2021).
Real photos (engine/photos/12.19.26/credits.json): Cyrene coins, Julius Caesar (Tusculum portrait), Nero bust.
Cartoon diagrams for the map, the uses, supply vs demand and the Turkish fennel. Missing photos fall back to cartoons.
Adds reusable med_map() (lon/lat outline of the central-eastern Mediterranean with pins and an arc arrow) and
fennel() (a giant-fennel plant that grows in with p=0..1).
Usage: python3 photo_silphium.py stills 1.0 9.5 ...   |   python3 photo_silphium.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.19.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

def opt(name):
    p = os.path.join(PD, name)
    return (ph.load(p), CR[name]["onscreen"]) if os.path.exists(p) and name in CR else (None, None)

MUNICH, C_MUN = opt("coin_munich.jpg")   # Kyrene silver tetradrachm with silphium plant
BNF, C_BNF = opt("coin_bnf.jpg")         # Cyrene tetradrachm, silphium stalk (BnF)
SEED, C_SEED = opt("coin_seed.jpg")      # Cyrene coin showing the silphium seed/fruit
CAESAR, C_CAE = opt("caesar.jpg")        # Tusculum portrait of Julius Caesar
NERO, C_NERO = opt("nero.jpg")           # Bust of Nero, Capitoline Museums
# the main coin: prefer the big Munich photo, else the BnF one
COIN, C_COIN = (MUNICH, C_MUN) if MUNICH is not None else (BNF, C_BNF)
COIN2, C_COIN2 = (BNF, C_BNF) if BNF is not None else (COIN, C_COIN)
LBL_COIN2 = ("silver coin of Cyrene with a silphium stalk" if BNF is not None
             else "silver coin of Cyrene, 435-375 BC")

DARKBG = grad((40, 26, 62), (14, 16, 40))
BG_COIN = ph.blurred_bg(COIN, dark=0.40) if COIN is not None else DARKBG
PR_COIN = ph.framed_print(COIN, 760, rot=-2.5) if COIN is not None else None
PR_COIN2 = ph.framed_print(COIN2, 860, rot=2.0) if COIN2 is not None else None
PR_SEED = ph.framed_print(SEED, 560, rot=-3) if SEED is not None else None
GREEN = (120, 190, 90); DGREEN = (50, 110, 50)

DUR = {"hook": 4.90, "libya": 3.45, "coins": 3.45, "uses": 4.65, "caesar": 2.75, "decline": 3.30,
       "nero": 4.50, "turkey": 5.65, "end": 4.0}
ORDER = ["hook", "libya", "coins", "uses", "caesar", "decline", "nero", "turkey", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

# ---------- cartoon bits ----------
LANDS = {
    "africa": [(8, 37), (10, 37.2), (11.1, 35.2), (10.2, 34), (11, 33.3), (13, 32.9), (15.2, 32.3), (17, 31.2),
               (19.6, 30.4), (20.1, 31.6), (20.2, 32.5), (21.6, 32.95), (23.2, 32.6), (25, 31.7), (27, 31.4),
               (29.5, 31), (32, 31.3), (34.3, 31.4), (35, 33), (35.8, 35.2), (36, 36.6), (38.5, 36.8), (38.5, 28), (8, 28)],
    "anatolia": [(26.2, 40.1), (26.6, 38.4), (27.3, 37.1), (28.3, 36.7), (30.5, 36.3), (32.5, 36.1), (34.5, 36.8),
                 (36, 36.6), (38.5, 36.8), (38.5, 43.5), (33, 42), (29, 41.2), (26.5, 40.8)],
    "greece": [(19.5, 40.5), (21, 38.5), (21.6, 36.8), (22.6, 36.5), (23, 37.8), (24, 38.3), (22.9, 39.5),
               (24, 40.9), (26.2, 40.9), (26.2, 43.5), (19.3, 43.5)],
    "italy": [(8, 44.5), (10, 44), (12.5, 41.8), (15.5, 40.1), (16, 38.1), (16.6, 38.6), (17.2, 39.4), (18.5, 40.2),
              (16, 41.5), (13.5, 43.5), (12.3, 44.5), (13.5, 45.8), (8, 45.8)],
    "sicily": [(12.4, 38.1), (15.6, 38.3), (15.1, 36.7)],
    "crete": [(23.5, 35.6), (26.3, 35.3), (26.1, 35.0), (24.0, 35.2)],
}

def proj(lon, lat, box):
    x0, y0, x1, y1 = box  # lon 8..38.5, lat 28.5..44
    return (x0 + (lon - 8) / 30.5 * (x1 - x0), y0 + (44 - lat) / 15.5 * (y1 - y0))

def med_map(d, box, t, pins=(), arrow=None, a=255):
    """Cartoon map of the central/eastern Mediterranean. pins: [(lon, lat, label, p)]; arrow: (from, to, p)."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=36, fill=(36, 92, 150, a))
    for i in range(5):  # little wave marks
        wx = x0 + 120 + i * 170 + 20 * math.sin(t * 2 + i); wy = y0 + 0.62 * (y1 - y0) + (i % 2) * 40
        d.arc([wx - 26, wy - 10, wx + 26, wy + 10], 200, 340, fill=(130, 190, 240, int(a * 0.7)), width=5)
    for k, pts in LANDS.items():
        P = [proj(lo, la, box) for lo, la in pts]
        P = [(min(max(px, x0), x1), min(max(py, y0), y1)) for px, py in P]
        d.polygon(P, fill=(214, 186, 128, a), outline=(120, 95, 55, a))
    if arrow:
        (alo, ala), (blo, bla), p = arrow
        if p > 0:
            A = proj(alo, ala, box); B = proj(blo, bla, box)
            mx, my = (A[0] + B[0]) / 2 - 120, (A[1] + B[1]) / 2 - 60
            n = 30; pts = []
            for i in range(int(n * clamp(p)) + 1):
                u = i / n
                pts.append(((1 - u) ** 2 * A[0] + 2 * (1 - u) * u * mx + u * u * B[0],
                            (1 - u) ** 2 * A[1] + 2 * (1 - u) * u * my + u * u * B[1]))
            if len(pts) > 1:
                for j in range(0, len(pts) - 1, 2):
                    d.line([pts[j], pts[j + 1]], fill=YEL + (a,), width=9)
            if p >= 1:
                ex, ey = pts[-1]; px, py = pts[-3]
                ang = math.atan2(ey - py, ex - px)
                L = 34
                d.polygon([(ex, ey), (ex - L * math.cos(ang - 0.5), ey - L * math.sin(ang - 0.5)),
                           (ex - L * math.cos(ang + 0.5), ey - L * math.sin(ang + 0.5))], fill=YEL + (a,))
    for lo, la, label, p in pins:
        if p <= 0: continue
        q = back(p)
        x, y = proj(lo, la, box)
        r = 18 * q
        d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(255, 204, 41, int(90 * clamp(p))))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 60, 60, a), outline=WHITE + (a,), width=5)
        if label:
            f = font(FONT_B, 40); tw = f.getlength(label)
            lx = min(max(x - tw / 2, x0 + 16), x1 - tw - 16); ly = y + 30
            d.rounded_rectangle([lx - 14, ly - 4, lx + tw + 14, ly + 52], radius=24, fill=(20, 18, 30, int(220 * clamp(p))))
            d.text((lx, ly), label, font=f, fill=WHITE + (int(255 * clamp(p)),))

def fennel(d, cx, base, h, p, t, a=255):
    """Giant fennel: a tall stalk with yellow umbrella flower heads; grows in with p 0..1."""
    q = ease(p)
    if q <= 0: return
    top = base - h * q
    sway = 8 * math.sin(t * 1.5)
    d.line([(cx, base), (cx + sway, top)], fill=DGREEN + (a,), width=22)
    d.line([(cx, base), (cx + sway, top)], fill=GREEN + (a,), width=14)
    # feathery leaves at the base
    for i in range(7):
        ang = math.radians(200 + i * 22)
        L = 150 * q
        ex, ey = cx + math.cos(ang) * L, base - 10 + math.sin(ang) * L * 0.55
        d.line([(cx, base - 10), (ex, ey)], fill=GREEN + (a,), width=7)
        for j in range(1, 5):
            u = j / 5; bx, by = cx + (ex - cx) * u, base - 10 + (ey - base + 10) * u
            d.line([(bx, by), (bx + 18 * math.cos(ang + 1.2), by - 18)], fill=GREEN + (a,), width=4)
    # umbels: one main head and side heads
    heads = [(0, 0, 1.0), (-1, 0.28, 0.6), (1, 0.42, 0.55), (-1, 0.55, 0.45)]
    for k, (side, fy, sc) in enumerate(heads):
        hq = clamp((p - 0.5 - k * 0.08) / 0.3)
        if hq <= 0: continue
        sx = cx + sway * (1 - fy); sy = top + fy * h * q
        hx = sx + side * 90 * sc; hy = sy - 40 * sc
        if side: d.line([(sx, sy), (hx, hy)], fill=GREEN + (a,), width=8)
        R = 90 * sc * back(hq)
        for i in range(9):
            ang = math.pi + i * math.pi / 8
            ux, uy = hx + math.cos(ang) * R, hy + math.sin(ang) * R * 0.55
            d.line([(hx, hy + 30 * sc), (ux, uy)], fill=GREEN + (a,), width=4)
            d.ellipse([ux - 14 * sc, uy - 14 * sc, ux + 14 * sc, uy + 14 * sc], fill=YEL + (a,), outline=(200, 150, 20, a))

def heart_seed(d, cx, cy, s, a=255):
    pts = []
    for i in range(60):
        u = i / 60 * 2 * math.pi
        x = 16 * math.sin(u) ** 3
        y = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
        pts.append((cx + x * s, cy + y * s))
    d.polygon(pts, fill=(196, 160, 90, a), outline=(110, 80, 40, a))
    d.line([(cx, cy - 6 * s), (cx, cy + 14 * s)], fill=(110, 80, 40, a), width=max(2, int(s / 2)))

def coin_scene_bg(t, dur, z=(1.0, 1.12)):
    if COIN is None:
        im = Image.new("RGB", (W, H)); im.paste(DARKBG); return im
    im = ph.kenburns(COIN, t, dur, z0=z[0], z1=z[1], c0=(0.5, 0.5), c1=(0.5, 0.46))
    return ph.shade(im, strength=1.15)

# ---------- scenes ----------
PR_HOOK = ph.framed_print(COIN, 820, rot=-2.0) if COIN is not None else None

def s_hook(t):
    if PR_HOOK is not None:
        im = BG_COIN.copy()
        ph.place(im, PR_HOOK, 540, 1005, scale=0.68 + 0.04 * ph.smooth(t / DUR["hook"]))
    else:
        im = coin_scene_bg(t, DUR["hook"])
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "The Romans may have eaten a *plant...*", 270, 0.0, t, size=80)
    caption(d, "...into *EXTINCTION!*", 470, 1.3, t, size=104)
    if t > 3.5:
        panel(d, 1290, 1530)
        caption(d, "It was called", 1310, 3.5, t, size=54, fnt=FONT_M)
        caption(d, "*SILPHIUM*", 1385, 3.65, t, size=112)
    if C_COIN: ph.credit(d, C_COIN)
    return im

MAPBOX = (60, 640, 1020, 1160)

def s_libya(t):
    im = Image.new("RGB", (W, H)); im.paste(DARKBG)
    d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It only grew *wild*", 280, 0.0, t, size=84)
    caption(d, "near *Cyrene...*", 400, 0.5, t, size=84)
    med_map(d, MAPBOX, t, pins=[(21.86, 32.82, "Cyrene", clamp((t - 0.6) / 0.4)),
                                 (12.9, 41.9, "Rome", clamp((t - 1.0) / 0.4) * 0.999)])
    if t > 1.9:
        panel(d, 1300, 1500)
        caption(d, "in what's now *LIBYA*", 1345, 1.9, t, size=86)
    return im

def s_coins(t):
    if BNF is not None:
        im = BG_COIN.copy()
        ph.place(im, PR_COIN2, 540, 900, scale=0.88 + 0.05 * ph.smooth(t / DUR["coins"]), alpha=ease(t / 0.3))
    else:
        im = coin_scene_bg(t, DUR["coins"], z=(1.15, 1.0))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "So *valuable,* the city", 270, 0.0, t, size=76)
    caption(d, "stamped it on its *COINS*", 375, 0.8, t, size=76)
    if t > 1.4:
        panel(d, 1290, 1470)
        caption(d, LBL_COIN2, 1320, 1.4, t, size=40, fnt=FONT_M, maxw=900)
    if C_COIN2: ph.credit(d, C_COIN2)
    return im

def s_uses(t):
    im = BG_COIN.copy(); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Used as a *seasoning,*", 270, 0.0, t, size=80)
    caption(d, "a *medicine...*", 385, 1.0, t, size=80)
    if PR_SEED is not None:
        ph.place(im, PR_SEED, 540, 830 + 6 * math.sin(t * 2), scale=back(clamp((t - 0.3) / 0.5)) * 0.76 + 0.04, alpha=clamp((t - 0.3) / 0.3))
        d = ImageDraw.Draw(im, "RGBA")
        if t > 1.6:
            caption(d, "silphium's seed, on a Cyrene coin", 1170, 1.6, t, size=36, fnt=FONT_M, col=(215, 215, 230))
        if C_SEED: ph.credit(d, C_SEED)
    else:
        heart_seed(d, 540, 820, 14 * back(clamp((t - 0.3) / 0.5)))
    if t > 2.75:
        panel(d, 1290, 1520)
        caption(d, "...and maybe even", 1310, 2.75, t, size=56, fnt=FONT_M)
        caption(d, "*birth control*", 1390, 2.9, t, size=100)
    return im

def s_caesar(t):
    if CAESAR is not None:
        im = ph.kenburns(CAESAR, t, DUR["caesar"], z0=1.0, z1=1.1, c0=(0.5, 0.42), c1=(0.5, 0.38))
        im = ph.shade(im, strength=1.15)
    else:
        im = Image.new("RGB", (W, H)); im.paste(DARKBG)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "*Julius Caesar*", 280, 0.0, t, size=104)
    if t > 0.9:
        panel(d, 1300, 1520)
        caption(d, "kept a stash in", 1320, 0.9, t, size=56, fnt=FONT_M)
        caption(d, "the *TREASURY!*", 1395, 1.1, t, size=96)
    if C_CAE: ph.credit(d, C_CAE)
    return im

def s_decline(t):
    im = Image.new("RGB", (W, H)); im.paste(DARKBG)
    d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It *resisted farming...*", 280, 0.0, t, size=84)
    caption(d, "...and *demand* kept growing", 400, 1.7, t, size=62, maxw=1000)
    base = 1180
    # wild plants disappearing
    f = font(FONT_B, 44)
    gone = clamp((t - 0.5) / 2.4)
    for i in range(5):
        x = 180 + i * 85
        q = 1 - clamp(gone * 5 - (4 - i))
        if q > 0:
            fennel(d, x, base, 330 * q, 1.0, t + i, a=int(255 * q))
    d.text((140, base + 30), "WILD SILPHIUM", font=f, fill=GREEN + (255,))
    # demand bar
    dq = ease((t - 1.7) / 1.2)
    bh = 120 + 360 * dq
    d.rounded_rectangle([700, base - bh, 900, base], radius=20, fill=YEL + (255,))
    d.text((715, base + 30), "DEMAND", font=f, fill=YEL + (255,))
    if dq > 0.3:
        ax = 800; ay = base - bh - 40 - 10 * math.sin(t * 6)
        d.polygon([(ax - 50, ay + 40), (ax + 50, ay + 40), (ax, ay - 30)], fill=YEL + (255,))
    return im

def s_nero(t):
    if NERO is not None:
        im = ph.kenburns(NERO, t, DUR["nero"], z0=1.0, z1=1.08, c0=(0.6, 0.45), c1=(0.63, 0.40))
        im = ph.shade(im, strength=1.45)
    else:
        im = Image.new("RGB", (W, H)); im.paste(DARKBG)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Roman writer *Pliny* said", 270, 0.0, t, size=72)
    caption(d, "the very *LAST stalk*", 375, 1.3, t, size=92)
    if t > 2.6:
        panel(d, 1300, 1520)
        caption(d, "was given to", 1320, 2.6, t, size=56, fnt=FONT_M)
        caption(d, "*Emperor Nero*", 1395, 2.9, t, size=100)
    if C_NERO: ph.credit(d, C_NERO)
    return im

MAPBOX2 = (60, 520, 1020, 1000)

def s_turkey(t):
    im = Image.new("RGB", (W, H)); im.paste(DARKBG)
    d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Now a rare *giant fennel*", 270, 0.0, t, size=76)
    caption(d, "in *Turkey* looks a lot like it", 375, 1.1, t, size=68)
    med_map(d, MAPBOX2, t, pins=[(21.86, 32.82, "Cyrene", 1.0), (34.17, 38.13, "Turkey", clamp((t - 1.1) / 0.4))],
            arrow=((21.86, 32.82), (33.6, 37.7), clamp((t - 0.9) / 1.0)))
    if t < 4.0:
        fennel(d, 470, 1490, 360, clamp((t - 1.5) / 1.3), t)
        ph.label_tag(d, 800, 1290, "Ferula drudeana", clamp((t - 2.6) / 0.3), size=40)
    else:
        fq = font(FONT_B, 260)
        q = back((t - 4.0) / 0.45)
        d.text((540 - fq.getlength("?") / 2, 980 - 40 * (1 - clamp(q))), "?", font=fq, fill=YEL + (int(255 * clamp(q)),))
        panel(d, 1330, 1520)
        caption(d, "but nobody can *prove* it yet", 1380, 4.0, t, size=66, maxw=1000)
    return im

def s_end(t):
    im = BG_COIN.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The plant the *Romans* used up?", 270, 0.0, t, size=58, maxw=1000)
    if PR_COIN is not None:
        ph.place(im, PR_COIN, 540, 760 + 8 * math.sin(t * 1.5), scale=0.70 + 0.03 * ease(t / 3))
    else:
        fennel(d, 540, 1050, 500, 1.0, t)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1180, W - 150, 1340], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1213), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1360, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Sources: T. Derrick, The Conversation (2026); National Geographic", 1455, 0.5, t, size=29, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, CR["_endcard"], 1500, 0.6, t, size=21, fnt=FONT_M, col=(170, 175, 205), maxw=1040)
    return im

FUNCS = {"hook": s_hook, "libya": s_libya, "coins": s_coins, "uses": s_uses, "caesar": s_caesar,
         "decline": s_decline, "nero": s_nero, "turkey": s_turkey, "end": s_end}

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
