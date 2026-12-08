"""12.08.26 ShipwreckLock reel: micro-CT scans at Cardiff University revealed the code (ANCE) of a brass
combination padlock from the Ann Francis, wrecked off Wales in 1583 (Cardiff University / Amgueddfa Cymru, Nov 2026).

Reusable drawings: padlock() (brass ring-dial combination padlock, with letters, scrolling dials, open shackle and an
X-ray mode that shows the notched discs), ship() (rocking sailing ship), waves(), beach(), detector() (metal
detector with beep rings), ct_scanner() (ring scanner with sweeping beam), lightning(), qmark().
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots, bubbles)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_shipwrecklock_timing.json")))

BG_STORM = grad((16, 20, 52), (34, 26, 72))
BG_BEACH = grad((30, 34, 86), (60, 44, 96))
BG_XRAY = grad((6, 20, 40), (14, 18, 52))
BRASS = (214, 168, 74)
BRASS_D = (150, 108, 40)
BRASS_L = (246, 214, 130)
SEA = (40, 90, 170)
SEA_L = (120, 180, 240)
SAND = (222, 190, 130)
SAND_D = (190, 156, 100)
WOOD = (150, 98, 58)
WOOD_D = (100, 62, 36)
SAIL = (236, 230, 214)
XR = (120, 220, 255)
RED = (255, 107, 107)
ALPHA = "ABCDEFGHIKLMNOPRSTVX"

# ---------------- helpers ----------------
def big_text(d, s, y, size, a=255, col=YEL, cx=W / 2):
    f = font(FONT_B, size)
    x = cx - f.getlength(s) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def padlock(d, cx, cy, s, letters=None, scroll=None, open_amt=0.0, a=255, xray=0.0, notch_align=1.0, hl=None):
    """Ring-dial combination padlock centred on (cx, cy); s = scale (1 is ~620 px wide).
    letters: 4 strings shown in the dial windows; scroll: 4 floats (alphabet positions) instead.
    xray 0..1 fades to an X-ray view showing the internal notched discs; notch_align 0..1 lines them up."""
    def S(v): return v * s
    A = lambda al: int(al * a / 255)
    body_w, body_h = S(620), S(230)
    x0, y0 = cx - body_w / 2, cy - body_h / 2
    sol = 1 - xray
    # shackle (U shape) rises when opening
    lift = S(70) * open_amt
    sh_w = S(26)
    lx, rx = cx - S(210), cx + S(210)
    top = y0 - S(190) - lift
    col_sh = tuple(int(BRASS_D[i] * sol + XR[i] * xray) for i in range(3))
    d.line([(lx, y0 + S(10) - lift * 0.0), (lx, top + S(110))], fill=col_sh + (A(255),), width=int(sh_w))
    d.arc([lx, top, rx, top + S(220)], 180, 360, fill=col_sh + (A(255),), width=int(sh_w))
    d.line([(rx, top + S(110)), (rx, y0 + S(10) - lift)], fill=col_sh + (A(255),), width=int(sh_w))
    # body
    if sol > 0:
        d.rounded_rectangle([x0, y0, x0 + body_w, y0 + body_h], radius=int(S(60)), fill=BRASS + (A(255 * sol),))
        d.rounded_rectangle([x0 + S(16), y0 + S(14), x0 + body_w - S(16), y0 + S(50)], radius=int(S(20)), fill=BRASS_L + (A(150 * sol),))
    if xray > 0:
        d.rounded_rectangle([x0, y0, x0 + body_w, y0 + body_h], radius=int(S(60)), fill=(20, 60, 100, A(140 * xray)), outline=XR + (A(255 * xray),), width=max(2, int(S(6))))
        # central spindle
        d.rectangle([x0 + S(40), cy - S(14), x0 + body_w - S(40), cy + S(14)], fill=XR + (A(120 * xray),))
    # four ring dials
    rw = S(110); gap = S(22)
    total = 4 * rw + 3 * gap
    for i in range(4):
        rx0 = cx - total / 2 + i * (rw + gap)
        if sol > 0:
            d.rounded_rectangle([rx0, y0 - S(18), rx0 + rw, y0 + body_h + S(18)], radius=int(S(26)), fill=BRASS_D + (A(255 * sol),))
            for k in range(1, 6):
                yy = y0 - S(18) + (body_h + S(36)) * k / 6
                d.line([(rx0 + S(6), yy), (rx0 + rw - S(6), yy)], fill=(120, 84, 30, A(160 * sol)), width=max(1, int(S(3))))
            # window
            wy0, wy1 = cy - S(62), cy + S(62)
            d.rounded_rectangle([rx0 + S(12), wy0, rx0 + rw - S(12), wy1], radius=int(S(14)), fill=(250, 236, 196, A(255 * sol)))
            hcol = YEL if (hl and hl[i]) else None
            if hcol:
                d.rounded_rectangle([rx0 + S(6), wy0 - S(6), rx0 + rw - S(6), wy1 + S(6)], radius=int(S(18)), outline=hcol + (A(255 * sol),), width=max(3, int(S(8))))
            f = font(FONT_B, max(8, int(S(96))))
            if scroll is not None:
                p = scroll[i]
                k0 = int(math.floor(p)); fr = p - k0
                for kk, off in ((k0, -fr), (k0 + 1, 1 - fr)):
                    ch = ALPHA[kk % len(ALPHA)]
                    al = clamp(1 - abs(off) * 1.6)
                    if al > 0:
                        yy = cy + off * S(100) - S(66)
                        d.text((rx0 + rw / 2 - f.getlength(ch) / 2, yy), ch, font=f, fill=INK + (A(255 * sol * al),))
            elif letters is not None:
                ch = letters[i]
                d.text((rx0 + rw / 2 - f.getlength(ch) / 2, cy - S(66)), ch, font=f, fill=INK + (A(255 * sol),))
        if xray > 0:
            # internal disc with a notch; the notch rotates into line with the spindle slot
            dcx, dcy, dr = rx0 + rw / 2, cy, S(100)
            d.ellipse([dcx - rw / 2, dcy - dr, dcx + rw / 2, dcy + dr], outline=XR + (A(230 * xray),), width=max(2, int(S(6))))
            off = (1 - notch_align) * [0.9, -0.6, 0.5, -1.0][i]
            ny = dcy - dr + S(6) + off * S(70)
            d.rectangle([dcx - S(24), ny, dcx + S(24), ny + S(36)], fill=(YEL if notch_align > 0.98 else XR) + (A(255 * xray),))
    return (x0, y0, body_w, body_h)

def waves(d, y0, t, a=255, amp=24):
    for k in range(5):
        yy = y0 + k * 70
        col = tuple(int(SEA[i] * (1 - k * 0.12)) for i in range(3))
        pts = [(x, yy + amp * math.sin(x / 90 + t * 2.4 + k * 1.3)) for x in range(-20, W + 40, 20)]
        d.polygon(pts + [(W + 40, H), (-20, H)], fill=col + (a,))
        d.line(pts, fill=SEA_L + (int(a * 0.8),), width=5)

def ship(d, cx, cy, s, t, tilt=0.0, a=255):
    """Small sailing ship; tilt in radians (rocks it)."""
    ca, sa = math.cos(tilt), math.sin(tilt)
    def P(x, y): return (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)
    d.polygon([P(-1.0, 0), P(1.05, 0), P(0.8, 0.32), P(-0.75, 0.32)], fill=WOOD + (a,))
    d.line([P(-1.0, 0.1), P(1.0, 0.1)], fill=WOOD_D + (a,), width=max(2, int(s * 0.03)))
    d.line([P(0, 0), P(0, -1.25)], fill=WOOD_D + (a,), width=max(3, int(s * 0.05)))
    d.line([P(0.55, 0), P(0.55, -0.85)], fill=WOOD_D + (a,), width=max(3, int(s * 0.04)))
    d.polygon([P(-0.62, -1.1), P(0, -1.18), P(0.02, -0.22), P(-0.56, -0.26)], fill=SAIL + (a,))
    d.polygon([P(0.1, -0.8), P(0.52, -0.82), P(0.53, -0.2), P(0.12, -0.22)], fill=SAIL + (a,))
    d.polygon([P(0, -1.25), P(0.28, -1.17), P(0, -1.1)], fill=RED + (a,))

def lightning(d, x, y, s, a=255):
    pts = [(x, y), (x - 40 * s, y + 120 * s), (x + 10 * s, y + 120 * s), (x - 50 * s, y + 260 * s), (x + 60 * s, y + 90 * s), (x + 10 * s, y + 90 * s), (x + 50 * s, y)]
    d.polygon(pts, fill=YEL + (a,))

def beach(d, y0, t, a=255):
    d.rectangle([0, y0, W, H], fill=SAND + (a,))
    rnd = random.Random(4)
    for _ in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(y0 + 20, H)
        d.ellipse([x - 4, y - 2, x + 4, y + 2], fill=SAND_D + (a,))
    pts = [(x, y0 - 30 + 10 * math.sin(x / 80 + t * 1.5)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, y0 + 6), (-20, y0 + 6)], fill=SEA_L + (int(a * 0.8),))

def detector(d, x, y, s, t, a=255, beep=0.0):
    """Metal detector; (x, y) is the centre of the search coil."""
    hx, hy = x + 230 * s, y - 420 * s
    d.line([(x + 20 * s, y - 20 * s), (hx, hy)], fill=(70, 74, 90, a), width=max(3, int(16 * s)))
    d.rounded_rectangle([hx - 40 * s, hy - 30 * s, hx + 40 * s, hy + 30 * s], radius=int(12 * s), fill=(40, 44, 60, a))
    d.ellipse([hx - 12 * s, hy - 12 * s, hx + 12 * s, hy + 12 * s], fill=(RED if beep > 0 and int(t * 6) % 2 == 0 else (90, 90, 110)) + (a,))
    d.ellipse([x - 90 * s, y - 26 * s, x + 90 * s, y + 26 * s], outline=(50, 54, 70, a), width=max(4, int(18 * s)))
    if beep > 0:
        for k in range(3):
            ph = (t * 1.6 + k / 3) % 1
            r = 60 + 220 * ph
            d.ellipse([x - r, y + 60 - r * 0.35, x + r, y + 60 + r * 0.35], outline=YEL + (int(a * beep * (1 - ph)),), width=6)

def ct_scanner(d, cx, cy, R, t, a=255, beam=1.0):
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(226, 232, 244, a))
    d.ellipse([cx - R * 0.66, cy - R * 0.66, cx + R * 0.66, cy + R * 0.66], fill=(16, 22, 48, a))
    d.ellipse([cx - R * 0.95, cy - R * 0.95, cx + R * 0.95, cy + R * 0.95], outline=(180, 190, 214, a), width=6)
    if beam > 0:
        ang = t * 3.2
        bx, by = cx + math.cos(ang) * R * 0.8, cy + math.sin(ang) * R * 0.8
        ox, oy = cx - math.cos(ang) * R * 0.8, cy - math.sin(ang) * R * 0.8
        px, py = -math.sin(ang) * R * 0.35, math.cos(ang) * R * 0.35
        d.polygon([(bx, by), (ox + px, oy + py), (ox - px, oy - py)], fill=XR + (int(60 * beam * a / 255),))
        d.ellipse([bx - 18, by - 18, bx + 18, by + 18], fill=XR + (int(255 * beam * a / 255),))

def qmark(d, x, y, size, a=255, col=YEL):
    f = font(FONT_B, int(size))
    d.text((x - f.getlength("?") / 2, y - size * 0.6), "?", font=f, fill=col + (a,))

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "This lock stayed shut for *400+ years...*", 300, 0.0, t, size=86)
    p = back(t / 0.5)
    s = 1.0 * max(0.2, p)
    xr = ease((t - c["inside"]) / 0.5)
    padlock(d, 540, 960 + 10 * math.sin(t * 2), s * 1.2, letters=["?", "?", "?", "?"], a=int(255 * clamp(p)), xray=xr * 0.85, notch_align=0)
    if t > c["inside"]:
        caption(d, "...until scientists *looked inside it!*", 1330, c["inside"], t, size=74)
    return im

def s_wreck(t):
    c = T["wreck"]
    im = BG_STORM.copy(); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(int(t * 12))
    for _ in range(40):  # rain
        x, y = rnd.uniform(0, W), rnd.uniform(500, 1600)
        d.line([(x, y), (x - 14, y + 40)], fill=(170, 190, 240, 90), width=3)
    if c["storm"] < t < c["storm"] + 0.35 or c["storm"] + 0.7 < t < c["storm"] + 0.9:
        d.rectangle([0, 0, W, H], fill=(255, 255, 255, 40))
        lightning(d, 860, 700, 1.2)
    sink = ease((t - c["wales"] - 0.3) / 1.4)
    ship(d, 520 + 20 * math.sin(t), 1050 + 220 * sink, 230, t, tilt=0.28 * math.sin(t * 2.6) + 0.5 * sink, a=int(255 * (1 - 0.6 * sink)))
    waves(d, 1130, t, amp=34)
    big_text(d, "1583", 300, int(170 * max(0.2, back(t / 0.4))), a=int(255 * clamp(back(t / 0.4))))
    if t > c["ship"]:
        caption(d, "The *Ann Francis* wrecked in a storm", 520, c["ship"], t, size=66)
    if t > c["wales"]:
        caption(d, "off the coast of *Wales*", 1380, c["wales"], t, size=70)
    return im

def s_found(t):
    c = T["found"]
    im = BG_BEACH.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*Centuries* later...", 300, 0.0, t, size=86)
    beach(d, 1120, t)
    beep = clamp((t - c["detect"]) / 0.3)
    sweep = math.sin(t * 2.2) * 120 * (1 - ease((t - c["padlock"]) / 0.6))
    detector(d, 470 + sweep, 1190, 1.0, t, beep=beep * clamp((c["padlock"] + 0.6 - t) / 0.4))
    if t > c["detect"]:
        caption(d, "a *metal detectorist*", 430, c["detect"], t, size=66, fnt=FONT_B)
    if t > c["padlock"]:
        r = ease((t - c["padlock"]) / 0.9)
        padlock(d, 700, 1380 - 500 * r, 0.62, letters=["?", "?", "?", "?"], a=int(255 * clamp(r * 2)))
        caption(d, "pulled a *brass padlock* out of the sand", 520, c["padlock"] + 0.2, t, size=58, fnt=FONT_M)
    return im

def s_code(t):
    c = T["code"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "But nobody knew *the code*", 300, 0.0, t, size=84)
    sc = [t * 5 + i * 3.3 for i in range(4)]
    padlock(d, 540 + 8 * math.sin(t * 20) * clamp(1 - t), 960, 1.15, scroll=sc)
    for i, (x, y) in enumerate([(170, 640), (900, 650), (160, 1300), (910, 1290)]):
        p = back((t - 0.3 - i * 0.15) / 0.4)
        if p > 0:
            qmark(d, x, y + 10 * math.sin(t * 3 + i), 130 * max(0.2, p), a=int(255 * clamp(p)))
    return im

def s_scan(t):
    c = T["scan"]
    im = BG_XRAY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, XR)
    caption(d, "Researchers at *Cardiff University*", 300, 0.0, t, size=72)
    if t > c["ct"]:
        caption(d, "put it in a *micro-CT scanner*", 500, c["ct"], t, size=66)
    pa = ease(t / 0.4)
    ct_scanner(d, 540, 1010, 360, t, a=int(255 * pa), beam=clamp((t - c["ct"]) / 0.3))
    # lock slides into the ring
    slide = ease((t - c["ct"]) / 1.0)
    padlock(d, -200 + 740 * slide, 1040, 0.5, letters=["?", "?", "?", "?"], xray=clamp((t - c["ct"] - 0.8) / 0.5) * 0.9, notch_align=0)
    # tray
    d.rounded_rectangle([60, 1200, 1020, 1230], radius=14, fill=(200, 208, 226, int(200 * pa)))
    return im

def s_xray(t):
    c = T["xray"]
    im = BG_XRAY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, XR)
    caption(d, "*Thousands of X-rays*", 300, 0.0, t, size=86)
    if t > c["model"]:
        caption(d, "built a *3D model* of the inside", 420, c["model"], t, size=62, fnt=FONT_M)
    padlock(d, 540, 1030, 1.15, letters=["?", "?", "?", "?"], xray=1.0, notch_align=0)
    # sweeping scan line building the model
    sy = 700 + ((t * 420) % 700)
    d.rectangle([60, sy - 3, 1020, sy + 3], fill=XR + (200,))
    d.rectangle([60, sy - 40, 1020, sy], fill=XR + (30,))
    return im

def s_match(t):
    c = T["match"]
    im = BG_XRAY.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, XR)
    caption(d, "They matched the *hidden notches*", 300, 0.0, t, size=70)
    if t > c["letters"]:
        caption(d, "to the *letters on the dials*", 500, c["letters"], t, size=66)
    al = ease((t - 0.4) / 1.4)
    padlock(d, 540, 860, 0.95, letters=["?", "?", "?", "?"], xray=1.0, notch_align=al)
    # solid lock underneath with dials rolling into place
    tgt = [ALPHA.index(ch) for ch in "ANCE"]
    sc = [tgt[i] + 6 * (1 - ease((t - c["letters"] - i * 0.12) / 1.1)) for i in range(4)]
    pa = ease((t - c["letters"]) / 0.4)
    if pa > 0:
        padlock(d, 540, 1300, 0.8, scroll=sc, a=int(255 * pa))
        d.line([(540, 1060), (540, 1130)], fill=YEL + (int(255 * pa),), width=8)
        d.polygon([(515, 1110), (565, 1110), (540, 1140)], fill=YEL + (int(255 * pa),))
    return im

def s_reveal(t):
    c = T["reveal"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The code?", 300, 0.0, t, size=96)
    keys = [c["a"], c["n"], c["c"], c["e"]]
    shown = ["ANCE"[i] if t > keys[i] else "?" for i in range(4)]
    hl = [t > keys[i] for i in range(4)]
    op = ease((t - c["e"] - 0.3) / 0.4)
    padlock(d, 540, 1000, 1.1, letters=shown, hl=hl, open_amt=op)
    # big letters row
    f = font(FONT_B, 150)
    for i in range(4):
        if t > keys[i]:
            p = back((t - keys[i]) / 0.35)
            sz = max(10, int(150 * max(0.2, p)))
            fi = font(FONT_B, sz)
            x = 540 + (i - 1.5) * 190
            d.text((x - fi.getlength("ANCE"[i]) / 2 + 5, 1290 + 6), "ANCE"[i], font=fi, fill=(0, 0, 0, 120))
            d.text((x - fi.getlength("ANCE"[i]) / 2, 1290), "ANCE"[i], font=fi, fill=YEL + (int(255 * clamp(p)),))
    if op > 0.5:
        f2 = font(FONT_B, 54)
        s = "CLICK!"
        d.text((790 - f2.getlength(s) / 2, 620), s, font=f2, fill=WHITE + (int(255 * clamp((op - 0.5) * 2)),))
    return im

def s_mystery(t):
    c = T["mystery"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "And nobody knows if it *meant anything*", 300, 0.0, t, size=78)
    p = back(t / 0.4)
    big_text(d, "ANCE", 760, int(240 * max(0.2, p)), a=int(255 * clamp(p)))
    for i, (x, y) in enumerate([(200, 760), (880, 740), (250, 1260), (840, 1240), (540, 1330)]):
        q = back((t - 0.4 - i * 0.12) / 0.4)
        if q > 0:
            qmark(d, x, y + 12 * math.sin(t * 3 + i), 120 * max(0.2, q), a=int(230 * clamp(q)), col=WHITE)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A 400-year-old lock, cracked by *X-rays*", 290, 0.05, t, size=68)
    padlock(d, 540, 900 + 10 * math.sin(t * 2.4), 0.8, letters=list("ANCE"), open_amt=1.0, hl=[1, 1, 1, 1])
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Cardiff University & Amgueddfa Cymru (2026)", 1440, c["follow"] + 0.4, t, size=34, fnt=FONT_M, col=(170, 175, 210), maxw=960)
    return im

FUNCS = {"hook": s_hook, "wreck": s_wreck, "found": s_found, "code": s_code, "scan": s_scan, "xray": s_xray,
         "match": s_match, "reveal": s_reveal, "mystery": s_mystery, "end": s_end}
ORDER = ["hook", "wreck", "found", "code", "scan", "xray", "match", "reveal", "mystery", "end"]
DUR = T["_dur"]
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
            d = ImageDraw.Draw(im, "RGBA")
            pill(d, gt); progress(d, gt, TOTAL)
            return im
        acc += dur

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(f"slstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
