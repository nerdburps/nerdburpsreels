import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_B = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_M = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

YEL = (255, 204, 41)
INK = (20, 18, 30)
WHITE = (245, 247, 255)

def grad(top, bot):
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top)[None, None, :] * (1 - t) + np.array(bot)[None, None, :] * t
    a = np.repeat(a, W, axis=1).astype(np.uint8)
    return Image.fromarray(a, "RGB")

BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_SEA = grad((10, 70, 110), (6, 28, 58))
BG_END = grad((40, 28, 80), (14, 18, 42))

random.seed(4)
DOTS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 6), random.uniform(10, 40)) for _ in range(40)]
BUBS = [(random.uniform(80, W - 80), random.uniform(0, H), random.uniform(6, 22), random.uniform(80, 220)) for _ in range(34)]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- text ----------------
def tokens(s):
    out, hl = [], False
    for part in s.split("*"):
        for w in part.split():
            out.append((w, hl))
        hl = not hl
    return out

def caption(d, text, y, t_in, t, size=80, maxw=960, fnt=FONT_B, col=WHITE, hcol=YEL, center=True):
    """Pop-in caption. Returns bottom y."""
    p = ease((t - t_in) / 0.35)
    if p <= 0: return y
    a = int(255 * p)
    dy = int((1 - p) * 40)
    f = font(fnt, size)
    toks = tokens(text)
    space = f.getlength(" ")
    lines, cur, curw = [], [], 0
    for w, h in toks:
        ww = f.getlength(w)
        if cur and curw + space + ww > maxw:
            lines.append((cur, curw)); cur, curw = [], 0
        curw = curw + (space if cur else 0) + ww
        cur.append((w, h, ww))
    if cur: lines.append((cur, curw))
    lh = int(size * 1.22)
    for i, (ln, lw) in enumerate(lines):
        x = (W - lw) / 2 if center else 60
        yy = y + i * lh + dy
        for w, h, ww in ln:
            c = hcol if h else col
            d.text((x + 4, yy + 5), w, font=f, fill=(0, 0, 0, int(a * 0.55)))
            d.text((x, yy), w, font=f, fill=c + (a,))
            x += ww + space
    return y + len(lines) * lh

def pill(d, t):
    f = font(FONT_B, 34)
    txt = "NERD BURPS"
    tw = f.getlength(txt)
    x0 = (W - tw) / 2 - 34
    d.rounded_rectangle([x0, 120, x0 + tw + 68, 186], radius=33, fill=(255, 255, 255, 28), outline=(255, 255, 255, 70), width=2)
    d.text((x0 + 34, 128), txt, font=f, fill=YEL + (235,))

def progress(d, t, total):
    d.rounded_rectangle([60, 70, W - 60, 80], radius=5, fill=(255, 255, 255, 45))
    d.rounded_rectangle([60, 70, 60 + (W - 120) * clamp(t / total), 80], radius=5, fill=YEL + (230,))

# ---------------- bee ----------------
def bee(d, cx, cy, s, t, awake=False, flap=0.0, glow=0.0):
    if glow > 0:
        for k in range(4):
            r = 1 + 0.07 * k + 0.02 * math.sin(t * 4 + k)
            d.ellipse([cx - 1.15 * s * r, cy - 0.78 * s * r, cx + 1.25 * s * r, cy + 0.78 * s * r],
                      outline=(150, 240, 255, int(110 * glow / (k + 1))), width=max(2, int(s * 0.04)))
    # wings
    wh = s * (0.55 + 0.25 * math.sin(t * 60) * flap)
    for dx, alpha in ((0.05, 120), (0.35, 150)):
        wx = cx + dx * s
        d.ellipse([wx - 0.32 * s, cy - 0.45 * s - wh, wx + 0.32 * s, cy - 0.35 * s], fill=(210, 240, 255, alpha), outline=(255, 255, 255, 200), width=max(2, int(s * 0.025)))
    # body
    bx0, bx1, by0, by1 = cx - 0.85 * s, cx + 1.15 * s, cy - 0.62 * s, cy + 0.62 * s
    d.ellipse([bx0, by0, bx1, by1], fill=YEL)
    ecx, erx, ery = (bx0 + bx1) / 2, (bx1 - bx0) / 2, (by1 - by0) / 2
    def edge(x):
        v = 1 - ((x - ecx) / erx) ** 2
        return ery * math.sqrt(max(0, v))
    for a0, a1 in ((0.12, 0.30), (0.46, 0.64), (0.80, 0.93)):
        xs = np.linspace(bx0 + a0 * 2 * erx, bx0 + a1 * 2 * erx, 14)
        top = [(x, cy - edge(x)) for x in xs]
        bot = [(x, cy + edge(x)) for x in xs[::-1]]
        d.polygon(top + bot, fill=INK)
    # stinger
    d.polygon([(bx1 - 4, cy - 0.1 * s), (bx1 + 0.25 * s, cy), (bx1 - 4, cy + 0.1 * s)], fill=INK)
    # fuzz highlight
    d.ellipse([cx - 0.3 * s, cy - 0.5 * s, cx + 0.5 * s, cy - 0.25 * s], fill=(255, 240, 170, 110))
    # head
    hx, hy, hr = cx - 0.95 * s, cy + 0.05 * s, 0.48 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=INK)
    # antennae
    lw = max(3, int(s * 0.05))
    for ang in (-2.0, -2.5):
        ex, ey = hx + math.cos(ang) * s * 0.95, hy + math.sin(ang) * s * 0.95
        d.line([(hx - 0.1 * s, hy - 0.35 * s), (ex, ey)], fill=INK, width=lw)
        d.ellipse([ex - lw * 1.4, ey - lw * 1.4, ex + lw * 1.4, ey + lw * 1.4], fill=INK)
    # eye
    ex, ey, er = hx - 0.12 * s, hy - 0.08 * s, 0.17 * s
    if awake:
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=WHITE)
        d.ellipse([ex - er * 0.75, ey - er * 0.45, ex + er * 0.15, ey + er * 0.45], fill=INK)
        d.ellipse([ex - er * 0.5, ey - er * 0.35, ex - er * 0.2, ey - er * 0.05], fill=WHITE)
    else:
        d.arc([ex - er, ey - er * 0.7, ex + er, ey + er * 0.7], 20, 160, fill=WHITE, width=max(3, int(s * 0.05)))
    # cheek
    d.ellipse([hx + 0.05 * s, hy + 0.12 * s, hx + 0.28 * s, hy + 0.26 * s], fill=(255, 120, 150, 150))

def zzz(d, x, y, t, s=1.0):
    f = font(FONT_B, int(44 * s))
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        d.text((x + ph * 60 * s, y - ph * 120 * s), "z", font=f, fill=WHITE + (int(220 * math.sin(ph * math.pi)),))

# ---------------- props ----------------
def tube(d, x, y, w, h, water, t, beescale, awake=False, soilfrac=0.42, flap=0.0):
    # glass back
    d.rounded_rectangle([x, y, x + w, y + h], radius=w // 2, fill=(255, 255, 255, 25))
    soil_top = y + h * (1 - soilfrac)
    d.rounded_rectangle([x + 6, soil_top, x + w - 6, y + h - 6], radius=w // 2 - 6, fill=(110, 70, 45))
    for k in range(6):
        sx = x + 14 + (k * 37) % max(1, (w - 28))
        sy = soil_top + 20 + (k * 53) % max(1, int(h * soilfrac - 40))
        d.ellipse([sx, sy, sx + 8, sy + 8], fill=(80, 50, 30))
    bee(d, x + w / 2 + beescale * 0.1, soil_top - beescale * 0.55, beescale, t, awake=awake, flap=flap)
    if water > 0:
        wt = y + h - (h - 10) * water
        mid = y + h - w / 2
        wt = min(wt, mid - 8)
        pts = [(x + 6, mid)]
        for i in range(13):
            xx = x + 6 + (w - 12) * i / 12
            pts.append((xx, wt + 6 * math.sin(t * 5 + i * 0.9)))
        pts.append((x + w - 6, mid))
        d.polygon(pts, fill=(70, 170, 255, 120))
        d.pieslice([x + 6, y + h - w + 6, x + w - 6, y + h - 6], 0, 180, fill=(70, 170, 255, 120))
    # glass outline + shine
    d.rounded_rectangle([x, y, x + w, y + h], radius=w // 2, outline=(220, 240, 255, 200), width=5)
    d.rounded_rectangle([x + 14, y + 30, x + 26, y + h * 0.55], radius=6, fill=(255, 255, 255, 70))
    # cork
    d.rounded_rectangle([x + 8, y - 34, x + w - 8, y + 10], radius=10, fill=(190, 140, 90))

def bg_dots(d, t, col=(255, 255, 255)):
    for x, y, r, sp in DOTS:
        yy = (y - t * sp) % H
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=col + (40,))

def bubbles(d, t, n=34, alpha=90):
    for x, y, r, sp in BUBS[:n]:
        yy = (y - t * sp) % (H + 100) - 50
        xx = x + 12 * math.sin(t * 2 + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], outline=(200, 240, 255, alpha), width=3)
        d.ellipse([xx - r * 0.5, yy - r * 0.6, xx - r * 0.1, yy - r * 0.2], fill=(255, 255, 255, alpha))

# ---------------- scenes ----------------
def s_hook(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    fx0, fy0, fx1, fy1 = 300, 740, 780, 1520
    shake = 10 * math.sin(t * 50) * clamp(1 - abs(t - 2.3) / 0.4) if t > 1.9 else 0
    fx0 += shake; fx1 += shake
    d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=50, fill=(220, 230, 245))
    op = ease((t - 0.9) / 0.7)
    # interior
    ix0, iy0, ix1, iy1 = fx0 + 30, fy0 + 30, fx1 - 30, fy1 - 30
    d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=30, fill=(255, 246, 210))
    d.rectangle([ix0, iy0 + 420, ix1, iy0 + 432], fill=(200, 210, 225))
    for i in range(4):
        tube(d, ix0 + 40 + i * 98, iy0 + 120, 74, 290, 0.92 if op > 0 else 0, t, 22)
    # door (hinged left)
    dw = (fx1 - fx0) * (1 - 0.88 * op)
    d.rounded_rectangle([fx0, fy0, fx0 + dw, fy1], radius=50, fill=(235, 242, 252), outline=(190, 200, 220), width=4)
    if dw > 120:
        d.rounded_rectangle([fx0 + dw - 70, fy0 + 140, fx0 + dw - 46, fy0 + 380], radius=12, fill=(170, 180, 200))
    d.line([(fx0 + 10, fy0 + 300), (fx0 + dw - 10, fy0 + 300)], fill=(200, 210, 225, 160 if dw > 60 else 0), width=4)
    y = caption(d, "A scientist opened her lab fridge...", 300, 0.15, t, size=82)
    caption(d, "...and her bees were *UNDERWATER*", y + 20, 1.9, t, size=82)
    return im

def s_setup(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    y = caption(d, "She was keeping *hibernating queen bumblebees* in soil-filled tubes", 300, 0.1, t, size=74)
    caption(d, "Ecologist Sabrina Rondeau · Univ. of Guelph", y + 24, 0.6, t, size=40, fnt=FONT_M, col=(190, 195, 230))
    for i in range(4):
        p = back((t - 0.3 - i * 0.15) / 0.5)
        if p <= 0: continue
        x = 150 + i * 205
        yy = 820 + (1 - p) * 300
        tube(d, x, yy, 160, 660, 0, t, 50)
        zzz(d, x + 80, yy + 300, t + i * 0.3, 0.7)
    caption(d, "(the fridge fakes winter)", 1500, 1.6, t, size=46, fnt=FONT_M, col=(190, 195, 230))
    return im

def s_flood(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    y = caption(d, "Condensation dripped in.", 300, 0.1, t, size=82)
    caption(d, "*4 tubes flooded.*", y + 10, 2.0, t, size=96)
    lvl = ease((t - 0.6) / 2.4) * 0.92
    for i in range(4):
        x = 150 + i * 205
        tube(d, x, 820, 160, 660, lvl, t, 50)
        # drips
        for k in range(3):
            ph = (t * 1.3 + k / 3 + i * 0.21) % 1
            if t < 3.2:
                dx, dy = x + 80, 640 + ph * 200
                d.ellipse([dx - 9, dy - 14, dx + 9, dy + 10], fill=(110, 190, 255, 220))
    if lvl > 0.5:
        bubbles(d, t, 12, int(90 * (lvl - 0.5) * 2))
    return im

def s_dead(t):
    wake = t > 2.05
    im = BG_SEA.copy(); d = ImageDraw.Draw(im, "RGBA")
    bubbles(d, t, 20, 70)
    if not wake:
        bee(d, 560, 1050 + 10 * math.sin(t * 1.5), 230, t, awake=False)
        y = caption(d, "She was sure they were dead...", 340, 0.1, t, size=86)
    else:
        tt = t - 2.05
        drain = ease(tt / 0.25)
        im = Image.blend(im, BG_LAB, drain * 0.85); d = ImageDraw.Draw(im, "RGBA")
        sc = 230 * back(tt / 0.5) if tt < 0.5 else 230
        sc = max(sc, 180)
        jig = 14 * math.sin(tt * 40) * clamp(1 - tt / 1.0)
        bee(d, 560 + jig, 1050 - 40 * ease(tt / 0.6), sc, t, awake=True, flap=1.0)
        # burst lines
        for k in range(10):
            a = k / 10 * math.tau
            r0, r1 = 330 + 60 * ease(tt / 0.5), 400 + 90 * ease(tt / 0.5)
            al = int(220 * clamp(1 - tt / 1.4))
            d.line([(560 + math.cos(a) * r0, 1010 + math.sin(a) * r0), (560 + math.cos(a) * r1, 1010 + math.sin(a) * r1)], fill=YEL + (al,), width=10)
        caption(d, "...then they *WOKE UP*", 340, 2.05, t, size=100)
    return im

def s_experiment(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    y = caption(d, "She tested *143 queens*", 300, 0.1, t, size=78, maxw=1000)
    caption(d, "...and flooded most of them on purpose", y + 4, 0.5, t, size=42, fnt=FONT_M, col=(200, 205, 235))
    labels = ["8 HRS", "24 HRS", "7 DAYS"]
    f = font(FONT_B, 46)
    for c in range(3):
        cx = 200 + c * 340
        p = ease((t - 0.4 - c * 0.25) / 0.4)
        if p <= 0: continue
        lw = f.getlength(labels[c])
        d.text((cx - lw / 2, 540), labels[c], font=f, fill=YEL + (int(255 * p),))
        for r in range(2):
            x = cx - 120 + r * 130
            tube(d, x, 660 + (1 - p) * 200, 110, 440, 0.95, t, 34)
    if t > 4.6:
        tt = t - 4.6
        n = int(90 * ease(tt / 1.0))
        p = ease(tt / 0.3)
        d.rounded_rectangle([140, 1170, W - 140, 1520], radius=40, fill=(255, 255, 255, int(30 * p)), outline=YEL + (int(200 * p),), width=4)
        fb = font(FONT_B, 190)
        s = f"~{n}%"
        sw = fb.getlength(s)
        d.text(((W - sw) / 2, 1175), s, font=fb, fill=YEL + (int(255 * p),))
        caption(d, "were still alive 8 weeks later", 1420, 4.7, t, size=52, fnt=FONT_M)
    return im

def s_secret(t):
    im = BG_SEA.copy(); d = ImageDraw.Draw(im, "RGBA")
    bubbles(d, t, 34, 80)
    caption(d, "Their secret? They *breathe underwater*", 290, 0.1, t, size=84)
    g = ease((t - 0.8) / 0.8)
    bee(d, 560, 880 + 14 * math.sin(t * 1.4), 190, t, awake=False, glow=g)
    # tiny O2 bubbles going into bee
    fo = font(FONT_B, 34)
    for k in range(6):
        ph = (t * 0.5 + k / 6) % 1
        a = k / 6 * math.tau + 0.4
        r = 380 * (1 - ph)
        x, y = 560 + math.cos(a) * r, 880 + math.sin(a) * r * 0.6
        al = int(200 * math.sin(ph * math.pi) * g)
        d.ellipse([x - 28, y - 28, x + 28, y + 28], outline=(170, 240, 255, al), width=3)
        d.text((x - 22, y - 24), "O", font=fo, fill=(220, 250, 255, al))
        d.text((x + 3, y - 6), "2", font=font(FONT_B, 22), fill=(220, 250, 255, al))
    items = [
        ("Metabolism slows to *~5%* of normal", 2.8),
        ("They pull *oxygen from the water*", 5.2),
        ("Plus a backup *oxygen-free* mode", 7.5),
    ]
    y = 1180
    for txt, ti in items:
        y = caption(d, txt, y, ti, t, size=54, fnt=FONT_M, maxw=1000) + 14
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    y = caption(d, "Winter floods?", 330, 0.1, t, size=96)
    caption(d, "*Not a problem.*", y, 1.1, t, size=110)
    bx = -200 + ease((t - 0.2) / 1.6) * 760
    bee(d, bx, 900 + 40 * math.sin(t * 3), 170, t, awake=True, flap=1.0)
    p = ease((t - 2.2) / 0.4)
    if p > 0:
        d.rounded_rectangle([150, 1110, W - 150, 1270], radius=85, fill=YEL + (int(255 * p),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1143), s, font=f, fill=INK + (int(255 * p),))
    caption(d, "for more weird science", 1290, 2.4, t, size=50, fnt=FONT_M)
    caption(d, "Rondeau & Raine, Biology Letters (2024) · Darveau et al., Proc. R. Soc. B", 1400, 2.6, t, size=30, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    return im

SCENES = [(s_hook, 4.75), (s_setup, 6.15), (s_flood, 3.55), (s_dead, 3.3), (s_experiment, 8.25), (s_secret, 9.95), (s_end, 5.05)]
TOTAL = sum(dur for _, dur in SCENES)
XF = 0.3

def frame(gt):
    acc = 0
    for i, (fn, dur) in enumerate(SCENES):
        if gt < acc + dur or i == len(SCENES) - 1:
            lt = gt - acc
            im = fn(lt)
            if i + 1 < len(SCENES) and lt > dur - XF:
                nxt = SCENES[i + 1][0](lt - dur + XF * 0)  # next scene starts slightly early
                im = Image.blend(im, nxt, (lt - (dur - XF)) / XF)
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im
        acc += dur

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"/home/claude/reel/still_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
