"""12.13.26 Underpants reel: 1,000 Swiss citizen scientists buried 2,000+ pairs of cotton underwear
to measure soil life ("Proof by Underpants", UZH + Agroscope, Plants, People, Planet 2026).

Reusable drawings: underpants() (cotton briefs with seeded holes eaten away by `eaten` 0..1, drawn on a
layer so the holes are real see-through holes), tea_bag(), shovel(), soil() (ground cross-section with
pebbles), worm(), microbe(), calendar(), swiss_flag(), medal().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_underpants_timing.json")))

BG_SKY = grad((22, 26, 66), (52, 30, 90))
DIRT = (112, 74, 48)
DIRT_D = (78, 50, 34)
GRASS = (96, 190, 100)
COTTON = (246, 246, 252)
BAND = (110, 170, 255)
RED = (230, 60, 60)
PINK = (255, 150, 180)
GREEN = (110, 210, 120)

# ---------------- helpers ----------------
def underpants(im, cx, cy, s, a=255, eaten=0.0, seed=1, rot=0.0, col=COTTON, band=BAND):
    """Cotton briefs centred on (cx, cy), width ~ s. `eaten` 0..1 punches seeded holes and nibbles edges."""
    S = int(s * 1.5)
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    o = (S - s) / 2
    def P(x, y): return (o + x * s, o + y * s + s * 0.1)
    body = [P(0.0, 0.0), P(1.0, 0.0), P(1.0, 0.28), P(0.68, 0.72), P(0.32, 0.72), P(0.0, 0.28)]
    d.polygon(body, fill=col + (255,))
    # leg openings shading
    d.line([P(1.0, 0.28), P(0.68, 0.72)], fill=(205, 208, 225, 255), width=max(3, int(s * 0.03)))
    d.line([P(0.0, 0.28), P(0.32, 0.72)], fill=(205, 208, 225, 255), width=max(3, int(s * 0.03)))
    d.rectangle([P(0.0, 0.0), P(1.0, 0.11)], fill=band + (255,))
    d.line([P(0.5, 0.18), P(0.5, 0.42)], fill=(215, 218, 232, 255), width=max(2, int(s * 0.02)))
    # holes
    if eaten > 0:
        rnd = random.Random(seed)
        n = int(26 * eaten) + 1
        for k in range(n):
            x, y = rnd.uniform(0.05, 0.95), rnd.uniform(0.04, 0.68)
            r = s * rnd.uniform(0.03, 0.09) * (0.5 + eaten)
            px, py = P(x, y)
            d.ellipse([px - r, py - r * 0.85, px + r, py + r * 0.85], fill=(0, 0, 0, 0))
    if rot:
        lay = lay.rotate(rot, resample=Image.BICUBIC)
    if a < 255:
        al = lay.getchannel("A").point(lambda v: v * a // 255)
        lay.putalpha(al)
    im.paste(lay, (int(cx - S / 2), int(cy - S / 2)), lay)

def tea_bag(d, cx, cy, s, a=255):
    d.line([(cx, cy - s * 0.55), (cx, cy - s * 1.0)], fill=(230, 230, 230, a), width=max(2, int(s * 0.04)))
    d.rectangle([cx - s * 0.16, cy - s * 1.15, cx + s * 0.16, cy - s * 0.95], fill=YEL + (a,))
    d.rounded_rectangle([cx - s * 0.36, cy - s * 0.55, cx + s * 0.36, cy + s * 0.45], radius=int(s * 0.1), fill=(235, 220, 190, a))
    d.ellipse([cx - s * 0.18, cy - s * 0.15, cx + s * 0.18, cy + s * 0.2], fill=(150, 100, 60, int(a * 0.6)))

def shovel(d, x, y, s, a=255, ang=-30):
    """Shovel with blade tip at (x, y), handle pointing at angle ang (degrees from vertical)."""
    th = math.radians(ang)
    ux, uy = math.sin(th), -math.cos(th)
    hx, hy = x + ux * s * 1.6, y + uy * s * 1.6
    d.line([(x + ux * s * 0.45, y + uy * s * 0.45), (hx, hy)], fill=(170, 115, 60, a), width=max(6, int(s * 0.09)))
    px, py = -uy, ux
    d.line([(hx - px * s * 0.18, hy - py * s * 0.18), (hx + px * s * 0.18, hy + py * s * 0.18)], fill=(170, 115, 60, a), width=max(6, int(s * 0.09)))
    bw = s * 0.3
    bx, by = x + ux * s * 0.45, y + uy * s * 0.45
    d.polygon([(bx - px * bw, by - py * bw), (bx + px * bw, by + py * bw), (x + px * bw * 0.6, y + py * bw * 0.6), (x, y), (x - px * bw * 0.6, y - py * bw * 0.6)],
              fill=(190, 198, 215, a))

def soil(d, top, a=255, grass=True, seed=3, bottom=H):
    d.rectangle([0, top, W, bottom], fill=DIRT + (a,))
    rnd = random.Random(seed)
    for _ in range(60):
        x, y, r = rnd.uniform(0, W), rnd.uniform(top + 40, min(bottom, top + 900)), rnd.uniform(5, 18)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=DIRT_D + (a,))
    if grass:
        d.rectangle([0, top - 6, W, top + 22], fill=GRASS + (a,))
        for k in range(0, W, 26):
            d.polygon([(k, top), (k + 13, top - 30 - (k * 7) % 18), (k + 26, top)], fill=GRASS + (a,))

def worm(d, x, y, s, t, a=255, seed=0):
    pts = []
    for k in range(9):
        u = k / 8
        pts.append((x + u * s, y + math.sin(u * 5 + t * 5 + seed) * s * 0.08))
    d.line(pts, fill=PINK + (a,), width=max(6, int(s * 0.13)), joint="curve")
    hx, hy = pts[-1]
    r = s * 0.075
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=PINK + (a,))
    d.ellipse([hx - r * 0.2, hy - r * 0.55, hx + r * 0.25, hy - r * 0.1], fill=INK + (a,))

def microbe(d, x, y, r, t, a=255, col=(150, 230, 170), seed=0):
    wob = 1 + 0.08 * math.sin(t * 6 + seed)
    d.ellipse([x - r * wob, y - r / wob * 0.7, x + r * wob, y + r / wob * 0.7], fill=col + (a,))
    for sx in (-0.3, 0.3):
        d.ellipse([x + r * sx - r * 0.13, y - r * 0.2, x + r * sx + r * 0.13, y + r * 0.05], fill=INK + (a,))
    d.arc([x - r * 0.3, y - r * 0.15, x + r * 0.3, y + r * 0.35], 20, 160, fill=INK + (a,), width=max(2, int(r * 0.1)))

def calendar(d, cx, cy, s, label, a=255):
    d.rounded_rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], radius=int(s * 0.1), fill=WHITE + (a,))
    d.rounded_rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy - s * 0.22], radius=int(s * 0.1), fill=RED + (a,))
    d.rectangle([cx - s / 2, cy - s * 0.32, cx + s / 2, cy - s * 0.22], fill=RED + (a,))
    for sx in (-0.25, 0.25):
        d.rounded_rectangle([cx + s * sx - s * 0.03, cy - s * 0.6, cx + s * sx + s * 0.03, cy - s * 0.4], radius=4, fill=(90, 90, 110, a))
    f = font(FONT_B, int(s * 0.22))
    d.text((cx - f.getlength(label) / 2, cy - s * 0.08), label, font=f, fill=INK + (a,))

def swiss_flag(d, cx, cy, s, a=255):
    d.rounded_rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], radius=int(s * 0.08), fill=RED + (a,))
    w, l = s * 0.1, s * 0.31
    d.rectangle([cx - w, cy - l, cx + w, cy + l], fill=(255, 255, 255, a))
    d.rectangle([cx - l, cy - w, cx + l, cy + w], fill=(255, 255, 255, a))

def medal(d, cx, cy, r, col, label, a=255):
    d.polygon([(cx - r * 0.6, cy - r * 2.0), (cx - r * 0.1, cy - r * 2.0), (cx + r * 0.25, cy - r * 0.6), (cx - r * 0.25, cy - r * 0.6)], fill=(110, 170, 255, a))
    d.polygon([(cx + r * 0.6, cy - r * 2.0), (cx + r * 0.1, cy - r * 2.0), (cx - r * 0.25, cy - r * 0.6), (cx + r * 0.25, cy - r * 0.6)], fill=(80, 130, 230, a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    f = font(FONT_B, int(r * 1.0))
    d.text((cx - f.getlength(label) / 2, cy - r * 0.68), label, font=f, fill=INK + (a,))

def fade_window(t, t0, t1, f=0.3):
    return clamp((t - t0) / f) * clamp((t1 - t) / f)

def counter(d, cx, y, val, prog, size, suffix="", a=255, col=YEL):
    v = int(round(val * ease(prog)))
    s = f"{v:,}{suffix}"
    f = font(FONT_B, size)
    d.text((cx - f.getlength(s) / 2 + 4, y + 5), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((cx - f.getlength(s) / 2, y), s, font=f, fill=col + (a,))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Scientists asked *1,000 people* to bury their *underwear*...", 290, 0.0, t, size=82)
    soil(d, 1180, bottom=1560)
    # hole in the ground
    d.ellipse([330, 1150, 750, 1240], fill=(50, 32, 22, 255))
    # underpants falling into the hole
    pf = clamp((t - 0.5) / 1.3)
    y = 640 + 520 * ease(pf)
    if pf < 1:
        underpants(im, 540, y, 330, rot=12 * math.sin(t * 4) * (1 - pf), seed=4)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([300, 1196, 780, 1250], fill=DIRT + (255,))
    d.ellipse([330, 1150, 750, 1240], outline=DIRT_D + (255,), width=6)
    # shovel digging
    shovel(d, 860 + 10 * math.sin(t * 6), 1190, 260, ang=-25 + 8 * math.sin(t * 6))
    if t > c["purpose"]:
        caption(d, "...*on purpose!*", 1300, c["purpose"], t, size=96)
    return im

def s_swiss(t):
    c = T["swiss"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "A real experiment from *Switzerland*", 290, 0.0, t, size=74)
    pf = back((t - 0.15) / 0.45)
    if pf > 0:
        swiss_flag(d, 540, 760, 300 * max(0.2, pf), a=int(255 * clamp(pf)))
    if t > c["proof"]:
        pp = back((t - c["proof"]) / 0.45)
        sc = max(0.2, pp)
        d.rounded_rectangle([540 - 470 * sc, 1010 - 100 * sc, 540 + 470 * sc, 1010 + 100 * sc], radius=int(40 * sc), fill=YEL + (int(255 * clamp(pp)),))
        f = font(FONT_B, int(84 * sc))
        s = "PROOF BY UNDERPANTS"
        f2 = font(FONT_B, max(8, int(66 * sc)))
        d.text((540 - f2.getlength(s) / 2, 1010 - 48 * sc), s, font=f2, fill=INK + (int(255 * clamp(pp)),))
        underpants(im, 540, 1300, 260 * sc, a=int(255 * clamp(pp)), rot=6 * math.sin(t * 3), seed=2)
        d = ImageDraw.Draw(im, "RGBA")
    return im

def s_bury(t):
    c = T["bury"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    # row 1: underpants counter
    pa = ease(t / 0.4)
    underpants(im, 230, 520, 230, a=int(255 * pa), seed=5)
    d = ImageDraw.Draw(im, "RGBA")
    counter(d, 680, 400, 2000, (t - 0.2) / 1.4, 120, suffix="+", a=int(255 * pa))
    if t > 0.3:
        fm = font(FONT_M, 46); s1 = "pairs of cotton underwear"
        d.text((680 - fm.getlength(s1) / 2, 545), s1, font=fm, fill=WHITE + (int(255 * ease((t - 0.3) / 0.35)),))
    if t > c["tea"]:
        pt = ease((t - c["tea"]) / 0.4)
        tea_bag(d, 230, 870, 190, a=int(255 * pt))
        counter(d, 680, 770, 12000, (t - c["tea"]) / 1.2, 120, a=int(255 * pt))
        fm = font(FONT_M, 46); s1 = "tea bags too"
        d.text((680 - fm.getlength(s1) / 2, 915), s1, font=fm, fill=WHITE + (int(255 * ease((t - c["tea"] - 0.1) / 0.35)),))
    if t > c["spots"]:
        ps = (t - c["spots"])
        caption(d, "at about *1,000 spots*", 1080, c["spots"], t, size=66)
        # field of little flags across a ground strip
        soil(d, 1330, grass=True, bottom=1560, seed=8)
        rnd = random.Random(21)
        n = int(60 * clamp(ps / 1.2))
        for k in range(n):
            x = rnd.uniform(70, W - 70)
            y = rnd.uniform(1235, 1320)
            d.line([(x, y), (x, y + 45)], fill=(230, 230, 240, 255), width=4)
            d.polygon([(x, y), (x + 26, y + 9), (x, y + 18)], fill=(YEL if k % 3 else RED) + (255,))
    return im

def s_dig(t):
    c = T["dig"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < c["dug"]:
        caption(d, "*Two months* later...", 290, 0.0, t, size=84)
        pc = back((t - 0.1) / 0.4)
        if pc > 0:
            months = ["MONTH 1", "MONTH 2"]
            lab = months[0] if t < 0.1 + (c["dug"] - 0.1) * 0.5 else months[1]
            calendar(d, 540, 850, 380 * max(0.2, pc), lab, a=int(255 * clamp(pc)))
    else:
        caption(d, "...they *dug them up!*", 290, c["dug"], t, size=84)
    soil(d, 1150, bottom=1560, seed=5)
    # underpants coming up, full of holes
    if t > c["dug"] - 0.1:
        pu = ease((t - c["dug"]) / 0.9)
        y = 1350 - 420 * pu
        underpants(im, 540, y, 380, eaten=0.85, seed=9, rot=4 * math.sin(t * 3))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 1180, W, 1560], fill=DIRT + (int(255 * (1 - pu)),)) if pu < 1 and y > 1150 else None
        shovel(d, 860, 1150 - 40 * pu, 260, ang=-35)
    return im

def s_alive(t):
    c = T["alive"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "More fabric eaten = *more alive soil*", 290, 0.0, t, size=72)
    soil(d, 640, grass=True, bottom=1560, seed=11)
    d = ImageDraw.Draw(im, "RGBA")
    eaten = clamp(0.1 + (t / max(1.0, c["_end"])) * 0.95)
    underpants(im, 540, 980, 420, eaten=eaten, seed=13)
    d = ImageDraw.Draw(im, "RGBA")
    if t > c["microbes"]:
        pm = clamp((t - c["microbes"]) / 0.5)
        al = int(255 * pm)
        for k, (x, y, r) in enumerate([(230, 860, 40), (860, 900, 46), (300, 1190, 36), (800, 1230, 42), (540, 1330, 34), (170, 1050, 30), (920, 1080, 32)]):
            microbe(d, x + 8 * math.sin(t * 2 + k), y + 6 * math.cos(t * 2.3 + k), r * pm, t, a=al, seed=k,
                    col=[(150, 230, 170), (255, 200, 120), (170, 200, 255)][k % 3])
        worm(d, 120 + 40 * math.sin(t), 1430, 220, t, a=al)
        worm(d, 700 - 30 * math.sin(t), 1460, 200, t, a=al, seed=2)
    if t > c["microbes"]:
        d.rounded_rectangle([60, 1380, W - 60, 1500], radius=30, fill=(20, 18, 30, 190))
        caption(d, "*Microbes* & critters eat cotton", 1404, c["microbes"], t, size=58, maxw=960)
    return im

def s_rank(t):
    c = T["rank"]
    im = BG_SKY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    if t < c["lawn"]:
        caption(d, "The winner? *Private gardens*", 290, c["garden"], t, size=62, maxw=1010)
        if t > c["organic"]:
            caption(d, "packed with *organic matter*", 395, c["organic"], t, size=56, fnt=FONT_M)
    else:
        caption(d, "The loser? *Lawns*", 290, c["lawn"], t, size=76)
        if t > c["least"]:
            caption(d, "with the *least* soil life", 400, c["least"], t, size=56, fnt=FONT_M)
    rows = [("GARDENS", 0.98, (255, 205, 60), "1", c["garden"]),
            ("FIELDS & MEADOWS", 0.6, (205, 210, 225), "2", c["garden"] + 0.6),
            ("LAWNS", 0.15, (205, 130, 70), "3", c["lawn"])]
    for i, (name, eaten, mcol, lab, t0) in enumerate(rows):
        y = 640 + i * 300
        pr = back((t - t0) / 0.45)
        if pr <= 0:
            continue
        al = int(255 * clamp(pr))
        d.rounded_rectangle([70, y - 120, W - 70, y + 120], radius=40, fill=(255, 255, 255, int(28 * clamp(pr))),
                            outline=(YEL if (i == 0 and t < c["lawn"]) or (i == 2 and t >= c["lawn"]) else (255, 255, 255)) + (int(120 * clamp(pr)),), width=5)
        medal(d, 170, y + 30, 44 * max(0.2, pr), mcol, lab, a=al)
        f = font(FONT_B, 50 if len(name) < 10 else 40)
        d.text((260, y - 32), name, font=f, fill=WHITE + (al,))
        e = eaten * ease((t - t0 - 0.2) / 0.8)
        underpants(im, 860, y, 210 * max(0.2, min(1, pr)), a=al, eaten=e, seed=30 + i)
        d = ImageDraw.Draw(im, "RGBA")
    if t > c["garden"] + 0.6:
        f = font(FONT_M, 34)
        s = "fabric eaten: fastest to slowest"
        d.text((540 - f.getlength(s) / 2, 1500), s, font=f, fill=(190, 195, 225, 255))
    return im

def s_punch(t):
    c = T["punch"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "*Holey underpants* = *healthy dirt!*", 300, 0.0, t, size=92)
    soil(d, 1250, bottom=1560, seed=14)
    d = ImageDraw.Draw(im, "RGBA")
    pb = back((t - 0.2) / 0.5)
    underpants(im, 540, 960, 520 * max(0.2, pb), a=int(255 * clamp(pb)), eaten=0.9, seed=9, rot=5 * math.sin(t * 3))
    d = ImageDraw.Draw(im, "RGBA")
    # sparkles
    for k in range(6):
        ang = t * 1.5 + k * math.pi / 3
        x, y = 540 + 330 * math.cos(ang), 960 + 250 * math.sin(ang)
        r = 14 + 6 * math.sin(t * 6 + k)
        d.polygon([(x, y - r * 2), (x + r * 0.5, y), (x, y + r * 2), (x - r * 0.5, y)], fill=YEL + (230,))
        d.polygon([(x - r * 2, y), (x, y + r * 0.5), (x + r * 2, y), (x, y - r * 0.5)], fill=YEL + (230,))
    for k, x in enumerate((240, 820)):
        worm(d, x - 100, 1380 + k * 60, 200, t, seed=k)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "1,000 volunteers. *2,000+ pairs* of underpants.", 290, 0.05, t, size=62)
    underpants(im, 540, 820, 380, eaten=0.6, seed=9, rot=4 * math.sin(t * 2))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "UZH & Agroscope, Plants, People, Planet (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "swiss": s_swiss, "bury": s_bury, "dig": s_dig, "alive": s_alive, "rank": s_rank, "punch": s_punch, "end": s_end}
ORDER = ["hook", "swiss", "bury", "dig", "alive", "rank", "punch", "end"]
DUR = T["_dur"]
T["alive"]["_end"] = DUR["alive"]
TOTAL = sum(DUR[k] for k in ORDER)
XF = 0.25

def frame(gt):
    acc = 0
    for i, k in enumerate(ORDER):
        dur = DUR[k]
        if gt < acc + dur or i == len(ORDER) - 1:
            lt = gt - acc
            im = FUNCS[k](lt)
            if i + 1 < len(ORDER) and lt > dur - XF:
                nxt = FUNCS[ORDER[i + 1]](lt - dur)
                im = Image.blend(im, nxt, (lt - (dur - XF)) / XF)
            im = im.convert("RGB")
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"upstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
