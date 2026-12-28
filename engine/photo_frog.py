"""12.28.26 Frog reel: the endangered green and golden bell frog (Ranoidea aurea) has iridescent inner-thigh skin.
The hidden patch flashes blue when the frog kicks out its back legs, and shifts blue -> green/turquoise with the
viewing angle. Structural colour from ORDERED reflective platelets in iridophores ("similar to butterfly wings").
Spotted by John Gould during capture-mark-recapture fieldwork on Kooragang Island (Newcastle, NSW). Thought to be
"flash colouration" that startles or distracts predators.
J. Gould, "Shifty Frogs: Evidence of Iridescence Among Amphibians", Austral Ecology 51(7) (2026), doi:10.1111/aec.70259
(University of Newcastle).
Photos in engine/photos/12.28.26/ (credits.json); optional ones fall back to the main photo.
Adds reusable cartoon frog_side() (hind-leg kick with a coloured thigh patch), irid_col() and butterfly_wing().
Usage: python3 photo_frog.py stills 1.0 9.5 ...   |   python3 photo_frog.py video silent.mp4
"""
import math, os, subprocess, sys, json, colorsys
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots, grad)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.28.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

def opt(name, fallback=None):
    p = os.path.join(PD, name)
    if name in CR and os.path.exists(p):
        try:
            return ph.load(p), CR[name]["onscreen"], name
        except Exception:
            pass
    return fallback

MAIN = opt("frog_broughton.jpg")
P1, C1, N1 = MAIN
P2, C2, N2 = opt("frog_harrison.jpg", MAIN)
P3, C3, N3 = opt("frog_closeup2.jpg", MAIN)
P4, C4, N4 = opt("frog_harrison2.jpg", (P2, C2, N2))
USED = []
for n in (N1, N2, N3, N4):
    if n not in USED: USED.append(n)

BG_NIGHT = grad((14, 34, 36), (30, 24, 66))
BG_LAB = grad((18, 22, 48), (40, 30, 78))
BG_END = grad((40, 28, 80), (14, 18, 42))
BG_P1 = ph.blurred_bg(P1, dark=0.38)
PR_FIELD = ph.framed_print(P4, 860, rot=-2)
PR_END = ph.framed_print(P1, 600, rot=2)

GREEN = (96, 170, 60); GREEN_D = (44, 96, 34); GOLD = (214, 176, 92); BELLY = (232, 222, 190)

DUR = {"hook": 3.42, "meet": 4.58, "green": 2.27, "kick": 4.01, "shift": 4.10, "irid": 3.82,
       "found": 3.98, "crystal": 5.52, "flash": 2.95, "end": 3.35}
ORDER = ["hook", "meet", "green", "kick", "shift", "irid", "found", "crystal", "flash", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.22

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def irid_col(ang):
    """Iridescent colour for a viewing angle 0..1: blue -> turquoise -> green."""
    hue = 0.60 - 0.27 * clamp(ang)
    r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 0.98)
    return (int(r * 255), int(g * 255), int(b * 255))

# ---------- cartoon bits ----------
def frog_side(d, cx, cy, s, t, kick=0.0, patch=None, a=255):
    """Cartoon frog side view facing right, body ~s wide. kick 0..1 extends the hind leg backwards and shows the
    inner-thigh patch in colour `patch` (None = hidden)."""
    o = GREEN_D + (a,); lw = max(3, int(s * 0.016))
    k = ease(kick)
    # hind leg: hip -> knee -> ankle -> foot
    hip = (cx - s * 0.30, cy + s * 0.10)
    knee = (cx - s * (0.08 + 0.42 * k), cy + s * (0.22 + 0.02 * k))
    ankle = (cx - s * (0.40 + 0.40 * k), cy + s * (0.26 - 0.02 * k))
    foot = (cx - s * (0.18 + 0.80 * k), cy + s * (0.30 - 0.06 * k))
    thick = s * 0.11
    d.line([hip, knee], fill=GREEN + (a,), width=int(thick * 2)); d.ellipse([knee[0] - thick, knee[1] - thick, knee[0] + thick, knee[1] + thick], fill=GREEN + (a,))
    if patch is not None and k > 0.15:
        pa = int(a * clamp((k - 0.15) / 0.3))
        mx, my = (hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2 + thick * 0.35
        ln = math.hypot(knee[0] - hip[0], knee[1] - hip[1]) * 0.42
        d.ellipse([mx - ln, my - thick * 0.55, mx + ln, my + thick * 0.55], fill=patch + (pa,))
        for j in range(3):  # sparkle
            sx = mx + ln * math.cos(t * 3 + j * 2.1) * 0.7; sy = my + thick * 0.3 * math.sin(t * 4 + j)
            r = s * 0.012 * (1 + math.sin(t * 9 + j))
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, int(pa * 0.9)))
    d.line([knee, ankle], fill=GREEN + (a,), width=int(thick * 1.5))
    d.line([ankle, foot], fill=GOLD + (a,), width=int(thick * 0.9))
    for j in (-1, 0, 1):
        d.line([foot, (foot[0] - s * 0.10, foot[1] + j * s * 0.05)], fill=GOLD + (a,), width=max(3, int(s * 0.02)))
    # body
    d.ellipse([cx - s * 0.42, cy - s * 0.20, cx + s * 0.30, cy + s * 0.24], fill=GREEN + (a,), outline=o, width=lw)
    d.chord([cx - s * 0.36, cy + s * 0.0, cx + s * 0.28, cy + s * 0.24], 0, 180, fill=BELLY + (a,))
    # gold stripe
    d.arc([cx - s * 0.40, cy - s * 0.14, cx + s * 0.30, cy + s * 0.12], 200, 330, fill=GOLD + (a,), width=max(4, int(s * 0.022)))
    # spots
    for (sx, sy, r) in ((-0.20, -0.10, 0.04), (-0.02, -0.14, 0.03), (-0.30, -0.02, 0.03)):
        d.ellipse([cx + s * (sx - r), cy + s * (sy - r * 0.7), cx + s * (sx + r), cy + s * (sy + r * 0.7)], fill=(70, 100, 50, a))
    # head
    hx, hy = cx + s * 0.32, cy - s * 0.02
    d.ellipse([hx - s * 0.18, hy - s * 0.14, hx + s * 0.20, hy + s * 0.14], fill=GREEN + (a,), outline=o, width=lw)
    d.ellipse([hx - s * 0.04, hy - s * 0.20, hx + s * 0.10, hy - s * 0.06], fill=GOLD + (a,), outline=o, width=lw)
    d.ellipse([hx - s * 0.005, hy - s * 0.15, hx + s * 0.06, hy - s * 0.10], fill=(20, 18, 24, a))
    d.arc([hx - s * 0.06, hy - s * 0.02, hx + s * 0.20, hy + s * 0.10], 10, 90, fill=o, width=lw)
    # front leg
    d.line([(cx + s * 0.16, cy + s * 0.14), (cx + s * 0.22, cy + s * 0.30)], fill=GREEN + (a,), width=int(s * 0.07))
    d.line([(cx + s * 0.22, cy + s * 0.30), (cx + s * 0.30, cy + s * 0.32)], fill=GOLD + (a,), width=int(s * 0.04))

def eye_icon(d, x, y, s, a=255):
    d.ellipse([x - s, y - s * 0.55, x + s, y + s * 0.55], fill=(250, 250, 255, a), outline=INK + (a,), width=4)
    d.ellipse([x - s * 0.4, y - s * 0.4, x + s * 0.4, y + s * 0.4], fill=(60, 120, 200, a))
    d.ellipse([x - s * 0.18, y - s * 0.18, x + s * 0.18, y + s * 0.18], fill=INK + (a,))

def butterfly_wing(d, cx, cy, s, t, a=255):
    for side in (-1, 1):
        for j, (dy, rw, rh) in enumerate(((-0.25, 0.55, 0.42), (0.28, 0.40, 0.32))):
            x = cx + side * s * rw * 0.95; y = cy + s * dy
            col = irid_col(0.5 + 0.5 * math.sin(t * 2.2 + j + side))
            d.ellipse([x - s * rw, y - s * rh, x + s * rw, y + s * rh], fill=col + (a,), outline=INK + (a,), width=5)
            d.ellipse([x - s * rw * 0.4, y - s * rh * 0.4, x + s * rw * 0.4, y + s * rh * 0.4], fill=(255, 255, 255, int(a * 0.35)))
    d.rounded_rectangle([cx - s * 0.06, cy - s * 0.55, cx + s * 0.06, cy + s * 0.55], radius=int(s * 0.06), fill=INK + (a,))

def burst(d, cx, cy, r, t, text, col=YEL, a=255, tcol=INK):
    n = 14; pts = []
    for i in range(2 * n):
        ang = i * math.pi / n + t * 0.4
        rr = r if i % 2 == 0 else r * 0.78
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col + (a,))
    f = font(FONT_B, max(4, int(r * 0.38)))
    d.text((cx - f.getlength(text) / 2, cy - r * 0.26), text, font=f, fill=tcol + (a,))

# ---------- scenes ----------
def s_hook(t):
    im = ph.kenburns(P1, t, DUR["hook"] + 0.3, z0=1.0, z1=1.12, c0=(0.36, 0.55), c1=(0.32, 0.6))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C1)
    caption(d, "This frog hides a *shimmering secret...*", 290, 0.05, t, size=92)
    caption(d, "...on its *thighs!*", 1330, 1.6, t, size=110)
    return im

def s_meet(t):
    im = ph.kenburns(P2, t, DUR["meet"] + 0.3, z0=1.02, z1=1.14, c0=(0.42, 0.42), c1=(0.47, 0.40))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C2)
    caption(d, "Meet the *green and golden bell frog*", 290, 0.05, t, size=86)
    if t > 2.5:
        panel(d, 1260, 1500)
        caption(d, "*Endangered,* from *Australia*", 1300, 2.55, t, size=86, maxw=920)
    return im

def s_green(t):
    im = ph.kenburns(P3, t, DUR["green"] + 0.3, z0=1.05, z1=1.15, c0=(0.5, 0.45), c1=(0.5, 0.42))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C3)
    caption(d, "From above?", 290, 0.0, t, size=96)
    caption(d, "Just *green.*", 1330, 0.6, t, size=120)
    return im

def s_kick(t):
    im = BG_NIGHT.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "But when it *kicks* its back legs...", 290, 0.0, t, size=86)
    k = clamp((t - 0.9) / 0.5) if t < 3.6 else 1.0
    frog_side(d, 660, 880, 560, t, kick=k, patch=irid_col(0.0))
    if t > 1.5:
        burst(d, 260, 1110, 105 * max(0.05, back((t - 1.5) / 0.3)), t, "FLASH!", col=(90, 150, 255), tcol=WHITE)
    if t > 1.8:
        panel(d, 1260, 1500)
        caption(d, "...its inner thighs flash *blue!*", 1300, 1.85, t, size=84, maxw=920, hcol=(110, 170, 255))
    return im

def s_shift(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Turn the leg, and the color *shifts*", 290, 0.0, t, size=84)
    ang = 0.5 - 0.5 * math.cos(clamp((t - 0.6) / 3.0) * math.pi * 1.5)
    # thigh patch, big
    col = irid_col(ang)
    cx, cy = 540, 860
    rot = -25 + 50 * ang
    patch = Image.new("RGBA", (760, 420), (0, 0, 0, 0)); pd = ImageDraw.Draw(patch)
    pd.ellipse([10, 10, 750, 410], fill=GREEN + (255,), outline=GREEN_D + (255,), width=8)
    pd.ellipse([90, 90, 670, 330], fill=col + (255,))
    for j in range(7):
        x = 160 + j * 75; y = 210 + 50 * math.sin(j * 1.7 + t * 2)
        pd.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 255, 255, 170))
    patch = patch.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(patch, (int(cx - patch.width / 2), int(cy - patch.height / 2)), patch)
    d = ImageDraw.Draw(im, "RGBA")
    # viewer eye moving along an arc
    ea = math.radians(200 + 140 * ang)
    eye_icon(d, cx + 420 * math.cos(ea) * 0.95, cy + 330 * math.sin(ea) * -1 + 40, 46)
    # swatches
    names = [("Blue", 0.0), ("Turquoise", 0.5), ("Green", 1.0)]
    for i, (nm, v) in enumerate(names):
        x = 220 + i * 320
        on = abs(ang - v) < 0.2
        d.rounded_rectangle([x - 120, 1300, x + 120, 1380], radius=40, fill=irid_col(v) + (255 if on else 110,),
                            outline=(255, 255, 255, 255 if on else 0), width=5)
        f = font(FONT_B, 36); d.text((x - f.getlength(nm) / 2, 1318), nm, font=f, fill=INK + (255 if on else 150,))
    if t > 0.8:
        caption(d, "It depends on the *viewing angle*", 1430, 0.9, t, size=56, maxw=960)
    return im

def s_irid(t):
    im = BG_NIGHT.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "It's called...", 290, 0.0, t, size=84)
    if t > 0.5:
        f = font(FONT_B, 124); word = "IRIDESCENCE"
        x = (W - f.getlength(word)) / 2; p = ease((t - 0.5) / 0.4)
        for i, ch in enumerate(word):
            c = irid_col(0.5 + 0.5 * math.sin(t * 3 - i * 0.5))
            d.text((x + 5, 465 + 6), ch, font=f, fill=(0, 0, 0, int(140 * p)))
            d.text((x, 465 - (1 - p) * 40), ch, font=f, fill=c + (int(255 * p),))
            x += f.getlength(ch)
    if t > 1.7:
        butterfly_wing(d, 540, 960, 300 * max(0.02, back((t - 1.7) / 0.4)), t)
        panel(d, 1290, 1480)
        caption(d, "A trick like *butterfly wings*", 1320, 1.75, t, size=80, maxw=920)
    return im

def s_found(t):
    im = BG_P1.copy()
    ph.place(im, PR_FIELD, 540, 800, scale=0.95 + 0.04 * ease(t / DUR["found"]))
    im = ph.shade(im, bottom=False, strength=0.9); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C4)
    caption(d, "A scientist *spotted it...*", 290, 0.0, t, size=84)
    if t > 1.0:
        panel(d, 1200, 1520)
        caption(d, "...while *catching frogs* on Kooragang Island, near *Newcastle*", 1235, 1.05, t, size=72, maxw=930)
    return im

def s_crystal(t):
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "Tiny *crystal plates* in the skin...", 290, 0.0, t, size=82)
    # skin cross-section
    x0, x1, ytop = 120, 960, 680
    d.rounded_rectangle([x0, ytop, x1, ytop + 90], radius=20, fill=(214, 190, 70, 230))  # yellow pigment layer
    f = font(FONT_M, 30); d.text((x0 + 24, ytop + 26), "yellow pigment layer", font=f, fill=INK + (255,))
    d.rounded_rectangle([x0, ytop + 100, x1, ytop + 490], radius=20, fill=(60, 70, 110, 235))
    # ordered platelets drawing in
    order = ease((t - 0.6) / 1.4)
    for row in range(6):
        for col in range(7):
            px = x0 + 70 + col * 118; py = ytop + 150 + row * 52
            jx = (1 - order) * 40 * math.sin(row * 3.1 + col * 1.7); jy = (1 - order) * 18 * math.cos(row * 2.3 + col)
            ang = (1 - order) * 35 * math.sin(row + col * 2.2)
            pl = Image.new("RGBA", (90, 14), (210, 230, 255, 255))
            pl = pl.rotate(ang, expand=True)
            im.paste(pl, (int(px + jx), int(py + jy)), pl)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((x0 + 24, ytop + 440), "reflective platelets", font=f, fill=(220, 225, 255, 255))
    if t > 1.8:
        caption(d, "...are *neatly lined up*", 1168, 1.85, t, size=84)
    # light rays
    if t > 2.9:
        p = ease((t - 2.9) / 0.6)
        d.line([(330, 540), (330 + 290 * p, 540 + 240 * p)], fill=(255, 255, 255, 230), width=10)
        for i in range(3):
            c = irid_col(0.5 + 0.5 * math.sin(t * 2.5 + i * 1.3))
            sx, sy = 620, 780
            d.line([(sx, sy), (sx + (110 + i * 90) * p, sy - (250 - i * 30) * p)], fill=c + (240,), width=12)
        panel(d, 1290, 1520)
        caption(d, "so light bounces back as *shifting color*", 1320, 3.0, t, size=74, maxw=920)
    return im

def s_flash(t):
    im = ph.kenburns(P2, t, DUR["flash"] + 0.3, z0=1.0, z1=1.1, c0=(0.30, 0.50), c1=(0.27, 0.52))
    im = ph.shade(im); d = ImageDraw.Draw(im, "RGBA")
    ph.credit(d, C2)
    caption(d, "Why? Scientists think the flash may *startle predators*", 290, 0.0, t, size=78, maxw=960)
    if t > 0.9:
        burst(d, 540, 1300, 150 * max(0.05, back((t - 0.9) / 0.3)), t, "BOO!", col=(90, 150, 255), tcol=WHITE)
    return im

def s_end(t):
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "A frog with *secret shimmer*", 270, 0.05, t, size=80)
    ph.place(im, PR_END, 540, 740, scale=1.0)
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1100, W - 150, 1260], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66); s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1133), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1280, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "J. Gould, Austral Ecology (2026) · University of Newcastle", 1385, 0.5, t, size=30, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: " + " · ".join(CR[n]["endcard"] for n in USED), 1440, 0.6, t, size=25, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "meet": s_meet, "green": s_green, "kick": s_kick, "shift": s_shift, "irid": s_irid,
         "found": s_found, "crystal": s_crystal, "flash": s_flash, "end": s_end}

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
