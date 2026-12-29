"""12.29.26 Wood reel: Linkoping University turned balsa wood into a thin, transparent, flexible cellulose film.
Chemical baths remove lignin and hemicellulose, the cellulose skeleton is succinylated, rinsed and simply AIR-DRIED:
the structure collapses and "self-densifies" with no mechanical pressing. Films let through up to ~80% of visible
light (hazy, not glass-clear); tensile strength relative to density is comparable to aluminium and several times
higher than nylon or polypropylene. Basic research; the team hopes it could replace certain plastics.
L. Marcos Celada, ..., P. Olsen, "Chemical Insights Into Wood Self-Densification for the Design of High-Performance
Transparent Materials", Advanced Functional Materials (27 Nov 2026), doi:10.1002/adfm.79780.
Photos in engine/photos/12.29.26/ (credits.json). Process, light and strength beats are diagrams.
Adds reusable wood_block() (fibre-cell cross-section that can lose colour and collapse into a film) and plastic icons.
Usage: python3 photo_wood.py stills 1.0 9.5 ...   |   python3 photo_wood.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.29.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

P1 = ph.load(os.path.join(PD, "balsa_stock.jpg")); C1 = CR["balsa_stock.jpg"]["onscreen"]
P2 = ph.load(os.path.join(PD, "nasa_balsa_glider.jpg")); C2 = CR["nasa_balsa_glider.jpg"]["onscreen"]
USED = ["balsa_stock.jpg", "nasa_balsa_glider.jpg"]

BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_WARM = grad((48, 30, 22), (30, 22, 56))
BG_END = grad((40, 28, 80), (14, 18, 42))
BG_P1 = ph.blurred_bg(P1, dark=0.42)
BG_P2 = ph.blurred_bg(P2, dark=0.40)
PR1 = ph.framed_print(P1, 600, rot=-2)
PR2 = ph.framed_print(P2, 900, rot=2)
PR_END = ph.framed_print(P1, 420, rot=-3)

BROWN = (176, 128, 74); BROWN_D = (112, 74, 40); TAN = (226, 196, 150); CELL_W = (246, 244, 236)
FILMC = (200, 230, 255)

# scene boundaries follow the voiceover's pauses (silencedetect, -35 dB, 0.22 s)
DUR = {"hook": 4.24, "balsa": 3.59, "lignin": 4.61, "skeleton": 3.11, "dry": 2.87, "collapse": 6.75,
       "light": 2.42, "strong": 2.76, "plastics": 2.95, "end": 3.75}
ORDER = ["hook", "balsa", "lignin", "skeleton", "dry", "collapse", "light", "strong", "plastics", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def mix(c1, c2, p):
    return tuple(int(a + (b - a) * clamp(p)) for a, b in zip(c1, c2))

# ---------- cartoon bits ----------
def wood_block(d, cx, cy, w, h, t, brown=1.0, glue=1.0, squash=0.0, a=255):
    """Cross-section of wood: a grid of hollow fibre cells (cellulose walls) with lignin 'glue' between them.
    brown 1->0 fades the walls from brown to white; glue 1->0 dissolves the lignin; squash 0->1 collapses the
    empty cells so the block flattens into a thin film (height -> ~10%)."""
    s = ease(squash)
    hh = h * (1 - 0.9 * s)
    x0, y0 = cx - w / 2, cy - hh / 2
    cols, rows = 7, 5
    cw, chh = w / cols, hh / rows
    wall = mix(CELL_W, BROWN, brown)
    # lignin glue fills the gaps
    if glue > 0.02:
        d.rounded_rectangle([x0, y0, x0 + w, y0 + hh], radius=int(min(18, hh / 3)), fill=BROWN_D + (int(a * glue),))
    for r in range(rows):
        for c in range(cols):
            bx = x0 + c * cw; by = y0 + r * chh
            pad = max(1.5, cw * 0.06)
            d.rounded_rectangle([bx + pad, by + pad * (1 - s), bx + cw - pad, by + chh - pad * (1 - s)],
                                radius=int(max(1, min(cw, chh) * 0.3)), fill=wall + (a,))
            # hollow centre (empty space) shrinks as it collapses
            ih = (chh - 2 * pad) * 0.62 * (1 - s)
            iw = (cw - 2 * pad) * 0.62
            if ih > 2:
                mx, my = bx + cw / 2, by + chh / 2
                d.ellipse([mx - iw / 2, my - ih / 2, mx + iw / 2, my + ih / 2], fill=(26, 24, 48, a))
    if s > 0.6:  # glassy sheen on the finished film
        sa = int(a * (s - 0.6) / 0.4)
        d.rounded_rectangle([x0, y0, x0 + w, y0 + hh], radius=int(min(18, hh / 3)), fill=FILMC + (int(sa * 0.55),),
                            outline=(255, 255, 255, sa), width=4)
    return y0, y0 + hh

def bath_bubbles(d, x0, x1, ytop, ybot, t, a=200):
    for i in range(22):
        x = x0 + (i * 97 % (x1 - x0))
        y = ybot - ((t * 140 + i * 61) % (ybot - ytop))
        r = 6 + (i % 4) * 3
        d.ellipse([x - r, y - r, x + r, y + r], outline=(200, 255, 210, a), width=3)

def stamp(d, cx, cy, text, p, col=(235, 70, 70)):
    if p <= 0: return
    f = font(FONT_B, 96); tw = f.getlength(text)
    sc = 1 + 0.6 * (1 - ease(p)); a = int(255 * clamp(p * 2))
    f = font(FONT_B, int(96 * sc)); tw = f.getlength(text)
    box = Image.new("RGBA", (int(tw + 80), int(96 * sc * 1.6)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([4, 4, box.width - 4, box.height - 4], radius=24, outline=col + (a,), width=10)
    bd.text((40, box.height * 0.12), text, font=f, fill=col + (a,))
    box = box.rotate(-8, resample=Image.BICUBIC, expand=True)
    d._image.paste(box, (int(cx - box.width / 2), int(cy - box.height / 2)), box)

def press_icon(d, cx, cy, s, a=255):
    """A cartoon press (two plates and a screw), for 'no pressing'."""
    g = (150, 156, 176)
    d.rectangle([cx - s, cy + s * 0.55, cx + s, cy + s * 0.75], fill=g + (a,))
    d.rectangle([cx - s * 0.8, cy - s * 0.1, cx + s * 0.8, cy + s * 0.08], fill=g + (a,))
    d.rectangle([cx - s * 0.08, cy - s * 0.9, cx + s * 0.08, cy - s * 0.1], fill=g + (a,))
    d.rectangle([cx - s * 0.5, cy - s * 1.0, cx + s * 0.5, cy - s * 0.86], fill=g + (a,))
    for sx in (-0.9, 0.9):
        d.rectangle([cx + s * sx - s * 0.06, cy - s * 0.9, cx + s * sx + s * 0.06, cy + s * 0.6], fill=g + (a,))

def drop(d, x, y, r, a=255):
    d.polygon([(x, y - r * 1.6), (x - r * 0.85, y - r * 0.2), (x + r * 0.85, y - r * 0.2)], fill=(110, 180, 255, a))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 180, 255, a))

def bottle(d, cx, cy, s, a=255, col=(120, 200, 230)):
    d.rounded_rectangle([cx - s * 0.32, cy - s * 0.55, cx + s * 0.32, cy + s * 0.7], radius=int(s * 0.18), fill=col + (int(a * 0.8),), outline=WHITE + (a,), width=5)
    d.rectangle([cx - s * 0.13, cy - s * 0.8, cx + s * 0.13, cy - s * 0.55], fill=col + (a,), outline=WHITE + (a,), width=4)
    d.rectangle([cx - s * 0.16, cy - s * 0.95, cx + s * 0.16, cy - s * 0.8], fill=(60, 120, 220, a))
    d.rectangle([cx - s * 0.32, cy - s * 0.05, cx + s * 0.32, cy + s * 0.22], fill=(240, 240, 250, a))

def bag(d, cx, cy, s, a=255):
    col = (230, 232, 240)
    d.polygon([(cx - s * 0.5, cy - s * 0.4), (cx + s * 0.5, cy - s * 0.4), (cx + s * 0.6, cy + s * 0.7), (cx - s * 0.6, cy + s * 0.7)],
              fill=col + (int(a * 0.85),), outline=(160, 165, 190, a))
    d.arc([cx - s * 0.36, cy - s * 0.9, cx - s * 0.06, cy - s * 0.2], 180, 360, fill=col + (a,), width=10)
    d.arc([cx + s * 0.06, cy - s * 0.9, cx + s * 0.36, cy - s * 0.2], 180, 360, fill=col + (a,), width=10)

# ---------- scenes ----------
def s_hook(t):
    im = BG_P1.copy()
    ph.place(im, PR1, 540, 900, scale=0.96 + 0.05 * ease(t / DUR["hook"]))
    d = ImageDraw.Draw(im, "RGBA")
    # a see-through film sliding across the wood print
    if t > 2.2:
        p = ease((t - 2.2) / 0.7)
        fx = -420 + 960 * p
        film = Image.new("RGBA", (440, 560), (0, 0, 0, 0)); fd = ImageDraw.Draw(film)
        fd.rounded_rectangle([0, 0, 439, 559], radius=26, fill=FILMC + (95,), outline=(255, 255, 255, 230), width=6)
        fd.polygon([(40, 30), (150, 30), (60, 300)], fill=(255, 255, 255, 70))
        film = film.rotate(6, resample=Image.BICUBIC, expand=True)
        im.paste(film, (int(fx), 620), film)
    im = ph.shade(im, bottom=True, strength=0.95); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    caption(d, "Scientists turned *wood*...", 290, 0.05, t, size=100)
    if t > 2.1:
        panel(d, 1290, 1500)
        caption(d, "...into a *see-through film!*", 1325, 2.15, t, size=92, maxw=940)
    return im

def s_balsa(t):
    im = BG_P2.copy()
    ph.place(im, PR2, 540, 840, scale=0.97 + 0.05 * ease(t / DUR["balsa"]))
    im = ph.shade(im, bottom=False, strength=0.9); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C2)
    caption(d, "They started with *balsa*", 290, 0.0, t, size=96)
    ph.label_tag(d, 540, 1095, "a balsa wood model plane", clamp((t - 0.6) / 0.3), size=38)
    if t > 0.7:
        panel(d, 1250, 1500)
        caption(d, "one of the *lightest woods* on Earth", 1290, 0.75, t, size=84, maxw=930)
    return im

def s_lignin(t):
    im = BG_WARM.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*Chemical baths* stripped out *lignin*", 290, 0.0, t, size=84, maxw=960)
    # tank of liquid
    d.rounded_rectangle([110, 620, 970, 1180], radius=40, fill=(60, 140, 110, 120), outline=(190, 255, 220, 200), width=6)
    bath_bubbles(d, 140, 940, 660, 1160, t)
    g = 1 - ease((t - 1.0) / 2.6)
    wood_block(d, 540, 900, 640, 400, t, brown=0.35 + 0.65 * g, glue=g)
    # lignin labels floating away
    if t > 0.6:
        f = font(FONT_B, 40)
        for i in range(3):
            pp = clamp((t - 1.0 - i * 0.4) / 2.0)
            x = 230 + i * 300; y = 1090 - 420 * pp
            d.rounded_rectangle([x - 20, y - 6, x + f.getlength("lignin") + 20, y + 52], radius=26, fill=BROWN_D + (int(230 * (1 - pp * 0.7)),))
            d.text((x, y), "lignin", font=f, fill=TAN + (int(255 * (1 - pp * 0.7)),))
    if t > 2.0:
        panel(d, 1260, 1500)
        caption(d, "the *glue* that makes wood *brown and stiff*", 1290, 2.05, t, size=78, maxw=930)
    return im

def s_skeleton(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "What's left?", 290, 0.0, t, size=96)
    wood_block(d, 540, 880, 680 * (0.96 + 0.04 * ease(t / 3)), 430, t, brown=0.0, glue=0.0)
    if t > 0.5:
        ph.label_tag(d, 540, 1135, "cellulose walls + empty space", clamp((t - 0.5) / 0.3), size=40)
    if t > 0.4:
        panel(d, 1260, 1500)
        caption(d, "A *white skeleton* of cellulose", 1300, 0.45, t, size=88, maxw=930)
    return im

def s_dry(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Then they just *let it dry*", 290, 0.0, t, size=86)
    wood_block(d, 540, 830, 560, 330, t, brown=0.0, glue=0.0)
    for i in range(5):
        pp = (t * 0.9 + i * 0.2) % 1.0
        drop(d, 340 + i * 100, 650 - 90 * pp, 16, a=int(230 * (1 - pp)))
    if t > 1.6:
        press_icon(d, 540, 1160, 150)
        stamp(d, 540, 1170, "NO PRESSING!", (t - 1.65) / 0.35)
    return im

def s_collapse(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "As water leaves, the *empty spaces collapse*", 290, 0.0, t, size=80, maxw=960)
    sq = ease((t - 0.6) / 2.6)
    y0, y1 = wood_block(d, 540, 860, 760 + 120 * sq, 420, t, brown=0.0, glue=0.0, squash=sq)
    if 0.6 < t < 3.4:
        for i in range(4):  # rising vapour
            pp = (t * 0.8 + i * 0.25) % 1.0
            x = 300 + i * 160; y = y0 - 30 - 220 * pp
            drop(d, x, y, 12, a=int(170 * (1 - pp)))
    if t > 2.75:
        # wood squeezes itself: arrows inward from top and bottom
        p = ease((t - 2.75) / 0.4)
        for x in (300, 540, 780):
            d.polygon([(x - 26, y0 - 120), (x + 26, y0 - 120), (x, y0 - 70)], fill=YEL + (int(230 * p),))
            d.polygon([(x - 26, y1 + 120), (x + 26, y1 + 120), (x, y1 + 70)], fill=YEL + (int(230 * p),))
        panel(d, 1200, 1500)
        caption(d, "The wood *squeezes itself* into a film as *thin as paper*", 1235, 2.8, t, size=74, maxw=930)
    return im

def s_light(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It lets through up to...", 290, 0.0, t, size=84)
    # rays from a sun on the left, through a film, most coming out the other side
    sx, sy = 170, 820
    d.ellipse([sx - 70, sy - 70, sx + 70, sy + 70], fill=YEL + (255,))
    p = ease(t / 0.8)
    fx = 560
    d.rounded_rectangle([fx - 16, 600, fx + 16, 1060], radius=10, fill=FILMC + (150,), outline=(255, 255, 255, 240), width=4)
    for i in range(5):
        yy = 660 + i * 85
        d.line([(sx + 80, sy + (yy - sy) * 0.3), (fx - 18, yy)], fill=(255, 236, 140, int(230 * p)), width=10)
        if i != 2 or True:
            ln = (330 if i != 4 else 120) * ease((t - 0.4) / 0.6)
            aa = 230 if i != 4 else 90
            d.line([(fx + 18, yy), (fx + 18 + ln, yy + (yy - 830) * 0.15)], fill=(255, 236, 140, aa), width=10)
    if t > 0.5:
        f = font(FONT_B, 220); s = "80%"; pa = int(255 * ease((t - 0.5) / 0.35))
        d.text(((W - f.getlength(s)) / 2 + 6, 1130 + 8), s, font=f, fill=(0, 0, 0, int(pa * 0.5)))
        d.text(((W - f.getlength(s)) / 2, 1130), s, font=f, fill=YEL + (pa,))
        caption(d, "of light", 1415, 0.7, t, size=70)
    return im

def s_strong(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "For its weight, as strong as *aluminum!*", 290, 0.0, t, size=84, maxw=960)
    f = font(FONT_B, 40); fm = font(FONT_M, 32)
    d.text(((W - fm.getlength("Strength for its weight")) / 2, 560), "Strength for its weight", font=fm, fill=(200, 205, 230, 255))
    bars = [("Wood film", 1.0, YEL), ("Aluminum", 0.98, (180, 186, 204)), ("Nylon", 0.28, (120, 170, 230)), ("Polypropylene", 0.24, (120, 170, 230))]
    for i, (nm, v, col) in enumerate(bars):
        y = 650 + i * 160
        L = 600 * v * ease((t - 0.2 - i * 0.12) / 0.7)
        d.text((80, y + 20), nm, font=f if i < 2 else fm, fill=WHITE + (255,))
        d.rounded_rectangle([400, y + 10, 400 + max(20, L), y + 90], radius=24, fill=col + (255,))
    if t > 1.2:
        panel(d, 1310, 1500)
        caption(d, "...and *several times* stronger than nylon or polypropylene", 1335, 1.25, t, size=58, maxw=930)
    return im

def s_plastics(t):
    im = BG_P1.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "The team hopes it could one day...", 290, 0.0, t, size=80, maxw=960)
    p = ease((t - 0.3) / 0.5)
    bottle(d, 190, 900, 200, a=int(255 * p)); bag(d, 370, 990, 120, a=int(255 * p))
    if t > 0.8:
        q = ease((t - 0.8) / 0.4)
        d.polygon([(480, 900), (590, 900), (590, 860), (670, 940), (590, 1020), (590, 980), (480, 980)], fill=YEL + (int(255 * q),))
        film = Image.new("RGBA", (300, 420), (0, 0, 0, 0)); fd = ImageDraw.Draw(film)
        fd.rounded_rectangle([0, 0, 299, 419], radius=24, fill=FILMC + (110,), outline=(255, 255, 255, 240), width=6)
        fd.polygon([(30, 25), (110, 25), (40, 230)], fill=(255, 255, 255, 80))
        film = film.rotate(-6 + 4 * math.sin(t * 2), resample=Image.BICUBIC, expand=True)
        a = film.getchannel("A").point(lambda v: int(v * q)); film.putalpha(a)
        im.paste(film, (int(820 - film.width / 2), int(940 - film.height / 2)), film)
        d = ImageDraw.Draw(im, "RGBA")
        if t > 0.8:
            ph.label_tag(d, 820, 1180, "wood film", q, size=38)
    if t > 1.0:
        panel(d, 1290, 1500)
        caption(d, "*replace some plastics*", 1340, 1.05, t, size=84, maxw=960)
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Wood you *believe it?*", 270, 0.05, t, size=84)
    ph.place(im, PR_END, 540, 740, scale=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1100, W - 150, 1260], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1133), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1280, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Advanced Functional Materials (2026) · Linköping University", 1385, 0.5, t, size=28, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: " + " · ".join(CR[n]["endcard"] for n in USED) + " · Diagrams: Nerd Burps", 1440, 0.6, t, size=25, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "balsa": s_balsa, "lignin": s_lignin, "skeleton": s_skeleton, "dry": s_dry,
         "collapse": s_collapse, "light": s_light, "strong": s_strong, "plastics": s_plastics, "end": s_end}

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
