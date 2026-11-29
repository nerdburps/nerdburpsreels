import math, random, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                    clamp, ease, back, caption, pill, progress, bg_dots)

BG_PLAZA = grad((22, 26, 54), (34, 28, 70))
CYAN = (127, 212, 255)
PINK = (255, 143, 171)
COLS = [WHITE, CYAN, YEL, PINK, (183, 241, 113)]

# local cue times (seconds within each scene), filled from the voiceover
import os
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_crowds_timing.json")))

random.seed(11)
def make_crowd(n, cx, cy, rmax, seed):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        r = rmax * math.sqrt(rnd.uniform(0.08, 1))
        out.append(dict(r=r, th=rnd.uniform(0, math.tau), w=rnd.uniform(0.5, 0.9) * (1.0 if rnd.random() < 0.88 else -0.6),
                        ax=rnd.uniform(20, 60), ay=rnd.uniform(20, 60), f1=rnd.uniform(0.4, 1.1), f2=rnd.uniform(0.4, 1.1),
                        p1=rnd.uniform(0, 6.3), p2=rnd.uniform(0, 6.3), c=COLS[i % len(COLS)]))
    return out, cx, cy

def crowd_pos(p, cx, cy, t, swirl, speed=1.0):
    # wander position
    bx = cx + p["r"] * math.cos(p["th"]) + p["ax"] * math.sin(p["f1"] * t + p["p1"])
    by = cy + p["r"] * math.sin(p["th"]) + p["ay"] * math.sin(p["f2"] * t + p["p2"])
    # swirl (counterclockwise on screen = decreasing angle, since y points down)
    ang = p["th"] - p["w"] * speed * t
    sx = cx + p["r"] * math.cos(ang) + 8 * math.sin(p["f1"] * t + p["p1"])
    sy = cy + p["r"] * math.sin(ang) + 8 * math.sin(p["f2"] * t + p["p2"])
    return bx + (sx - bx) * swirl, by + (sy - by) * swirl

def draw_crowd(d, crowd, t, swirl, size=16, speed=1.0, trail=True, alpha=255):
    pts, cx, cy = crowd
    for p in pts:
        if trail:
            for k in (3, 2, 1):
                x, y = crowd_pos(p, cx, cy, t - k * 0.09, swirl, speed)
                d.ellipse([x - size * 0.5, y - size * 0.5, x + size * 0.5, y + size * 0.5], fill=p["c"] + (int(alpha * 0.12 * (4 - k)),))
        x, y = crowd_pos(p, cx, cy, t, swirl, speed)
        d.ellipse([x - size, y - size, x + size, y + size], fill=p["c"] + (alpha,))

def ccw_arrow(d, cx, cy, r, t0, t, col=YEL, width=14, sweep=290, start=-20):
    """Counterclockwise arc arrow that draws itself in."""
    p = ease((t - t0) / 0.8)
    if p <= 0: return
    a = int(255 * min(1, p * 2))
    # PIL arcs go clockwise from start to end in screen coords; draw a ccw arrow by
    # sweeping from (start - sweep*p) to start and putting the head at the low end.
    a0 = start - sweep * p
    d.arc([cx - r, cy - r, cx + r, cy + r], a0, start, fill=col + (a,), width=width)
    hx, hy = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    tang = math.radians(a0) - math.pi / 2  # direction of travel for ccw on screen
    L = width * 2.6
    left = (hx + L * math.cos(tang + 2.6), hy + L * math.sin(tang + 2.6))
    right = (hx + L * math.cos(tang - 2.6), hy + L * math.sin(tang - 2.6))
    tip = (hx + L * 0.9 * math.cos(tang), hy + L * 0.9 * math.sin(tang))
    d.polygon([tip, left, right], fill=col + (a,))

PLAZA = make_crowd(44, 540, 1060, 320, 3)

def plaza_floor(d):
    d.rounded_rectangle([110, 700, 970, 1420], radius=60, fill=(255, 255, 255, 14), outline=(255, 255, 255, 40), width=3)
    for gx in range(170, 970, 120):
        d.line([(gx, 720), (gx, 1400)], fill=(255, 255, 255, 12), width=2)
    for gy in range(760, 1420, 120):
        d.line([(130, gy), (950, gy)], fill=(255, 255, 255, 12), width=2)
    # camera icon top-left (filming)
    d.rounded_rectangle([140, 730, 216, 776], radius=10, fill=(255, 255, 255, 60))
    d.polygon([(216, 742), (246, 728), (246, 778), (216, 764)], fill=(255, 255, 255, 60))
    d.ellipse([152, 742, 174, 764], fill=(255, 90, 90, 200))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_PLAZA.copy(); d = ImageDraw.Draw(im, "RGBA")
    plaza_floor(d)
    draw_crowd(d, PLAZA, t, 0.0)
    y = caption(d, "Scientists filmed crowds to study *social distancing...*", 290, 0.1, t, size=64)
    caption(d, "...and noticed something *weird*", y + 10, c["weird"], t, size=64)
    return im

def s_swirl(t):
    c = T["swirl"]
    im = BG_PLAZA.copy(); d = ImageDraw.Draw(im, "RGBA")
    plaza_floor(d)
    sw = ease((t - 0.2) / 1.6)
    tt = T["_global"]["hook"] + t  # keep crowd motion continuous
    draw_crowd(d, PLAZA, tt, sw)
    ccw_arrow(d, 540, 1060, 400, c["arrow"], t)
    y = caption(d, "People kept turning", 300, 0.1, t, size=80)
    caption(d, "*COUNTERCLOCKWISE*", y, c["ccw"], t, size=82)
    if t > c["count"]:
        tt2 = t - c["count"]
        p = ease(tt2 / 0.3)
        n = int(round(32 * ease(tt2 / 0.9)))
        d.rounded_rectangle([240, 1440, 840, 1600], radius=40, fill=(20, 18, 40, int(230 * p)), outline=YEL + (int(220 * p),), width=4)
        fb = font(FONT_B, 92)
        s = f"{n} / 33"
        d.text(((W - fb.getlength(s)) / 2, 1442), s, font=fb, fill=YEL + (int(255 * p),))
        fm = font(FONT_M, 36)
        s2 = "trials"
        d.text(((W - fm.getlength(s2)) / 2, 1546), s2, font=fm, fill=WHITE + (int(255 * p),))
    return im

PANEL_CROWDS = [make_crowd(14, 0, 0, 95, s) for s in (21, 22, 23)]

def s_everywhere(t):
    c = T["everywhere"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "So they tested it *everywhere*", 300, 0.1, t, size=82)
    labels = [("Teens", "Spanish schoolyard"), ("Adults", "Spain & Japan"), ("Little kids", "Japanese nursery school")]
    for i, (a, b) in enumerate(labels):
        ti = c["p%d" % (i + 1)]
        p = back((t - ti) / 0.45)
        if p <= 0: continue
        y0 = 560 + i * 380
        x0 = 90 + (1 - p) * -500
        d.rounded_rectangle([x0, y0, x0 + 900, y0 + 330], radius=40, fill=(255, 255, 255, 18), outline=(255, 255, 255, 50), width=3)
        pts, _, _ = PANEL_CROWDS[i]
        crowd = (pts, x0 + 190, y0 + 165)
        sw = ease((t - ti - 0.3) / 1.0)
        draw_crowd(d, crowd, t, sw, size=11, speed=1.4 if i == 2 else 1.0, trail=False)
        ccw_arrow(d, x0 + 190, y0 + 165, 130, ti + 0.6, t, width=9)
        fb, fm = font(FONT_B, 60), font(FONT_M, 36)
        d.text((x0 + 380, y0 + 90), a, font=fb, fill=YEL + (255,))
        d.text((x0 + 380, y0 + 175), b, font=fm, fill=WHITE + (235,))
    if t > c["same"]:
        p = ease((t - c["same"]) / 0.3)
        f = font(FONT_B, 70)
        s = "Same result."
        d.text(((W - f.getlength(s)) / 2, 1690), s, font=f, fill=WHITE + (int(255 * p),))
    return im

KIDS = make_crowd(30, 540, 1040, 330, 41)

def s_kids(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    y = caption(d, "The kids had the", 300, 0.1, t, size=82)
    caption(d, "*strongest bias* of all", y, 0.9, t, size=82)
    sw = ease(t / 0.8)
    draw_crowd(d, KIDS, t + 3, sw, size=13, speed=2.0)
    ccw_arrow(d, 540, 1040, 400, 0.2, t, width=18)
    return im

def person_icon(d, cx, cy, s, col, a=255):
    d.ellipse([cx - s * 0.32, cy - s * 0.95, cx + s * 0.32, cy - s * 0.31], fill=col + (a,))
    d.rounded_rectangle([cx - s * 0.45, cy - s * 0.22, cx + s * 0.45, cy + s * 0.75], radius=int(s * 0.3), fill=col + (a,))

def s_individual(t):
    c = T["individual"]
    im = BG_PLAZA.copy(); d = ImageDraw.Draw(im, "RGBA")
    fb = font(FONT_B, 76)
    for i, (txt, ti) in enumerate([("Not culture.", 0.1), ("Not the crowd.", c["crowd"])]):
        p = ease((t - ti) / 0.35)
        if p <= 0: continue
        y = 330 + i * 120
        tw = fb.getlength(txt)
        x = (W - tw) / 2 + 40
        d.text((x, y), txt, font=fb, fill=WHITE + (int(255 * p),))
        # red X badge
        bx, by = x - 90, y + 44
        d.ellipse([bx - 36, by - 36, bx + 36, by + 36], fill=(255, 107, 107, int(255 * p)))
        d.line([(bx - 14, by - 14), (bx + 14, by + 14)], fill=(255, 255, 255, int(255 * p)), width=8)
        d.line([(bx + 14, by - 14), (bx - 14, by + 14)], fill=(255, 255, 255, int(255 * p)), width=8)
    if t > c["solo"]:
        tt = t - c["solo"]
        p = ease(tt / 0.4)
        # one person walking a counterclockwise loop
        ang = -tt * 1.6
        px, py = 540 + 230 * math.cos(ang), 1110 + 230 * math.sin(ang)
        d.ellipse([540 - 230, 1110 - 230, 540 + 230, 1110 + 230], outline=(255, 255, 255, int(40 * p)), width=4)
        ccw_arrow(d, 540, 1110, 300, c["solo"] + 0.1, t, width=14)
        person_icon(d, px, py, 70, YEL, int(255 * p))
        caption(d, "Each person carries the bias *on their own*", 1500, c["solo"] + 0.2, t, size=62)
    return im

def critter(d, cx, cy, s, a):
    # generic little bug: body + head + legs
    d.ellipse([cx - s, cy - s * 0.6, cx + s, cy + s * 0.6], fill=(183, 241, 113, a))
    d.ellipse([cx + s * 0.7, cy - s * 0.4, cx + s * 1.4, cy + s * 0.4], fill=(140, 200, 90, a))
    for k in (-0.5, 0, 0.5):
        d.line([(cx + k * s, cy - s * 0.5), (cx + k * s - s * 0.3, cy - s)], fill=(140, 200, 90, a), width=4)
        d.line([(cx + k * s, cy + s * 0.5), (cx + k * s - s * 0.3, cy + s)], fill=(140, 200, 90, a), width=4)

def s_why(t):
    c = T["why"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Most animals have *no preference*", 300, 0.1, t, size=76)
    p = ease((t - 0.3) / 0.4)
    if p > 0 and t < c["q"] + 0.4:
        a = int(255 * p * clamp(1 - (t - c["q"]) / 0.4) if t > c["q"] else 255 * p)
        rnd = random.Random(5)
        for i in range(9):
            bx, by = 200 + (i % 3) * 340, 640 + (i // 3) * 260
            critter(d, bx + 30 * math.sin(t * 1.3 + i), by + 20 * math.cos(t * 1.1 + i * 2), 34, a)
            # random-direction arrow
            ang = rnd.uniform(0, math.tau)
            ex, ey = bx + 90 * math.cos(ang), by + 90 * math.sin(ang)
            d.line([(bx, by), (ex, ey)], fill=(255, 255, 255, a // 2), width=5)
    if t > c["q"]:
        tt = t - c["q"]
        caption(d, "So why do *we?*", 720, c["q"], t, size=100)
        if t > c["nobody"]:
            pq = back((t - c["nobody"]) / 0.5)
            fq = font(FONT_B, int(360 * max(0.2, pq)))
            s = "?"
            d.text(((W - fq.getlength(s)) / 2, 1000 - (fq.size - 360) * 0.4), s, font=fq, fill=YEL + (255,))
            caption(d, "Nobody knows yet.", 1460, c["nobody"] + 0.1, t, size=72)
    return im

END_CROWD = make_crowd(40, 540, 950, 250, 77)

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    y = caption(d, "Next time you're in a crowd...", 300, 0.1, t, size=72)
    caption(d, "*watch which way it swirls*", y, c["watch"], t, size=78)
    draw_crowd(d, END_CROWD, t + 10, 1.0, size=12, speed=1.2, alpha=200)
    p = ease((t - c["follow"]) / 0.4)
    if p > 0:
        d.rounded_rectangle([150, 1250, W - 150, 1410], radius=80, fill=YEL + (int(255 * p),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1283), s, font=f, fill=INK + (int(255 * p),))
    caption(d, "for more weird science", 1430, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Echeverría-Huarte et al., Nature Communications (2026)", 1530, c["follow"] + 0.4, t, size=32, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    return im

FUNCS = {"hook": s_hook, "swirl": s_swirl, "everywhere": s_everywhere, "kids": s_kids,
         "individual": s_individual, "why": s_why, "end": s_end}
ORDER = ["hook", "swirl", "everywhere", "kids", "individual", "why", "end"]
DUR = T["_dur"]
TOTAL = sum(DUR[k] for k in ORDER)
XF = 0.3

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
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"cstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
