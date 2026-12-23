"""12.23.26 Planet reel: the "disappearing planet" TOI-2535 b.
A hot Jupiter ~1,000 light-years away with an ~8.2-day orbit. NASA's TESS saw it transit its star from April 2019
to March 2026; the transits got shorter and shallower and by early 2026 stopped entirely. A hidden, mutually
inclined neighbour (TOI-2535 c, probably Saturn-mass or more) is tilting its orbit out of our line of sight.
Transits should return in 30-50 years.
Yee, Petigura et al., "A TESS Disappearing Act: The Vanishing Transits of TOI-2535 b", The Astrophysical Journal
Letters (2026); arXiv:2611.13343. Lead institution: UCLA.
Real photos (engine/photos/12.23.26/credits.json, all NASA, public domain): SDO 2012 transit of Venus, TESS launch,
Cassini Jupiter portrait, Cassini Saturn portrait. The planet itself has never been photographed, so Jupiter and
Saturn are labelled "for comparison".
Cartoon diagrams for the light curve (dips getting shallower, then gone) and the tilting orbit.
Adds reusable star() (glowing cartoon star), light_curve() (transit dips with depth/width per dip) and
tilted_orbit() (edge-on orbit ellipse that tilts so the planet misses the star).
Usage: python3 photo_planet.py stills 1.0 9.5 ...   |   python3 photo_planet.py video silent.mp4
"""
import math, os, subprocess, sys, json
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, clamp, ease, back,
                              caption, pill, progress, bg_dots)
import photo_helpers as ph

HERE = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(HERE, "photos", "12.23.26")
CR = json.load(open(os.path.join(PD, "credits.json")))

VEN = ph.load(os.path.join(PD, "venus_transit.jpg"))    # 1920x1920, Venus dot at (0.202, 0.178)
TESS = ph.load(os.path.join(PD, "tess_liftoff.jpg"))    # 1920x1277
JUP = ph.load(os.path.join(PD, "jupiter.jpg"))          # 1536x1920
SAT = ph.load(os.path.join(PD, "saturn.jpg"))           # 1920x981
C_VEN = "Photo: NASA/SDO · Venus crossing the Sun, 2012"
C_TESS = "Photo: NASA/Tony Gray · TESS launch, 2018"
C_JUP = "Photo: NASA/JPL/Space Science Institute"
C_SAT = "Photo: NASA/JPL/Space Science Institute"

BG_VEN = ph.blurred_bg(VEN, dark=0.35)
BG_JUP = ph.blurred_bg(JUP, dark=0.30)
BG_SAT = ph.blurred_bg(SAT, dark=0.40, tint=(60, 40, 110))
PR_VEN = ph.framed_print(VEN, 700, rot=-2)
PR_VEN_S = ph.framed_print(VEN, 520, rot=-3)
PR_SAT = ph.framed_print(SAT, 900, rot=1.5)

SPACE = (14, 12, 34)
STARS = [((i * 211) % W, (i * 137 + 90) % H, 1 + (i * 7) % 3) for i in range(90)]

# scene lengths (s), matched to the voiceover's silences
DUR = {"hook": 3.25, "name": 6.00, "tess": 6.90, "dips": 6.80, "tilt": 4.02, "neighbor": 5.00,
       "back": 4.80, "end": 3.83}
ORDER = ["hook", "name", "tess", "dips", "tilt", "neighbor", "back", "end"]
STARTS = {}
_a = 0
for k in ORDER:
    STARTS[k] = _a; _a += DUR[k]
TOTAL = _a
XF = 0.25

def panel(d, y0, y1, a=205):
    d.rounded_rectangle([40, y0, W - 40, y1], radius=40, fill=(20, 18, 30, a))

def space_bg(t):
    im = Image.new("RGB", (W, H), SPACE)
    d = ImageDraw.Draw(im, "RGBA")
    for i, (x, y, r) in enumerate(STARS):
        a = int(120 + 100 * (0.5 + 0.5 * math.sin(t * 2 + i)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
    return im

# ---------- reusable cartoon bits ----------
def star(d, cx, cy, r, t, col=(255, 214, 120)):
    """Glowing cartoon star (sun-like)."""
    for k in range(6, 0, -1):
        rr = r * (1 + 0.12 * k) * (1 + 0.01 * math.sin(t * 3))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (16,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 236, 170, 255))
    d.ellipse([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], fill=(255, 248, 215, 255))

def light_curve(d, x0, x1, y, dips, prog, a=255, col=YEL, amp=150):
    """Brightness line from x0 to x1 at baseline y. dips = [(xfrac, depth 0..1, width frac)].
    Drawn left to right up to prog (0..1). Returns the pen position (x, y)."""
    n = 360
    pts = []
    last = (x0, y)
    for i in range(n + 1):
        f = i / n
        if f > prog: break
        v = 0.0
        for xf, dep, wd in dips:
            u = abs(f - xf) / (wd / 2)
            if u < 1:
                v = max(v, dep * min(1.0, (1 - u) * 3))   # flat-bottomed dip with sloped edges
        px = x0 + (x1 - x0) * f
        py = y + v * amp
        pts.append((px, py)); last = (px, py)
    if len(pts) > 1:
        d.line(pts, fill=col + (a,), width=9, joint="curve")
    return last

def tilted_orbit(d, cx, cy, R, tilt, phase, t, star_r=90, pcol=(230, 170, 110)):
    """Edge-on orbit seen from Earth: an ellipse whose vertical offset at the star grows with tilt.
    The planet sits at angle phase. When tilt is large the planet passes above the star (no transit)."""
    ry = 40 + 10 * tilt
    off = -tilt * (star_r + 70)          # how far above the star the orbit crosses
    # back half of the orbit (behind the star)
    box = [cx - R, cy + off - ry, cx + R, cy + off + ry]
    d.arc(box, 180, 360, fill=(255, 255, 255, 110), width=5)
    px = cx + R * math.cos(phase); py = cy + off + ry * math.sin(phase)
    behind = math.sin(phase) < 0
    if behind:
        d.ellipse([px - 34, py - 34, px + 34, py + 34], fill=pcol + (255,))
    star(d, cx, cy, star_r, t)
    d.arc(box, 0, 180, fill=(255, 255, 255, 170), width=6)
    if not behind:
        d.ellipse([px - 34, py - 34, px + 34, py + 34], fill=pcol + (255,), outline=(90, 60, 40, 255), width=3)
        for k in range(3):
            yy = py - 18 + k * 14
            d.line([(px - 28, yy), (px + 28, yy)], fill=(180, 110, 70, 200), width=5)

def eye(d, x, y, s, a=255):
    """Small 'Earth view' eye marker."""
    d.ellipse([x - s, y - s * 0.55, x + s, y + s * 0.55], fill=(255, 255, 255, a), outline=(20, 18, 30, a), width=4)
    d.ellipse([x - s * 0.35, y - s * 0.35, x + s * 0.35, y + s * 0.35], fill=(60, 120, 220, a))
    d.ellipse([x - s * 0.15, y - s * 0.15, x + s * 0.15, y + s * 0.15], fill=(10, 10, 20, a))

# ---------- scenes ----------
def s_hook(t):
    im = BG_VEN.copy()
    sc = 0.95 + 0.06 * ph.smooth(t / DUR["hook"])
    ph.place(im, PR_VEN, 540, 1010, scale=sc, alpha=ease(t / 0.25))
    d = ImageDraw.Draw(im, "RGBA")
    # ring the planet (Venus) in the print: photo is 820 wide, centred 20 px above the print centre (rot ignored)
    vx = 540 + (0.202 - 0.5) * 700 * sc
    vy = 1010 - 20 * sc + (0.178 - 0.5) * 700 * sc
    ph.ring(d, vx + 9, vy - 6, 60, ease((t - 0.5) / 0.6), t, width=8)
    caption(d, "A planet just *disappeared* from view!", 270, 0.05, t, size=80, maxw=1000)
    ph.label_tag(d, 540, 1440, "A planet crossing its star (Venus, 2012)", ease((t - 1.0) / 0.4), size=34)
    ph.credit(d, C_VEN)
    return im

def s_name(t):
    im = ph.kenburns(JUP, t, DUR["name"] + 0.5, z0=1.0, z1=1.1, c0=(0.55, 0.5), c1=(0.58, 0.45))
    im = ph.shade(im, strength=1.15)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "A giant planet:", 280, 0.1, t, size=64, fnt=FONT_M)
    caption(d, "*TOI-2535 b*", 370, 1.5, t, size=124)
    ph.label_tag(d, 540, 560, "Shown: Jupiter, for comparison", ease((t - 1.2) / 0.4), size=34)
    if t > 3.9:
        panel(d, 1320, 1520)
        caption(d, "about *1,000 light-years* away", 1385, 4.0, t, size=64, maxw=960)
    ph.credit(d, C_JUP)
    return im

def s_tess(t):
    im = ph.kenburns(TESS, t, DUR["tess"] + 0.5, z0=1.0, z1=1.12, c0=(0.47, 0.45), c1=(0.5, 0.4))
    im = ph.shade(im, strength=1.2)
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "NASA's *TESS* telescope watched it cross its star", 280, 0.1, t, size=70, maxw=980)
    if t > 3.4:
        panel(d, 1290, 1530)
        caption(d, "every *8 days*", 1320, 3.5, t, size=86)
        caption(d, "from *2019* to *2026*", 1425, 4.5, t, size=66, fnt=FONT_B)
    ph.label_tag(d, 540, 560, "TESS launch, April 2018", ease((t - 1.0) / 0.4), size=34)
    ph.credit(d, C_TESS)
    return im

def s_dips(t):
    im = space_bg(t); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "But the dips got...", 270, 0.05, t, size=78)
    # star-brightness chart
    x0, x1, y = 90, 990, 760
    d.text((x0, y - 120), "Star brightness", font=font(FONT_M, 38), fill=(200, 200, 225, 230))
    d.line([(x0, y + 230), (x1, y + 230)], fill=(255, 255, 255, 60), width=3)
    dips = [(0.08, 1.0, 0.08), (0.30, 0.75, 0.065), (0.52, 0.45, 0.05), (0.72, 0.18, 0.035), (0.92, 0.0, 0.02)]
    prog = clamp(t / 5.0)
    px, py = light_curve(d, x0, x1, y, dips, prog)
    d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=WHITE + (255,))
    caption(d, "*shorter...*", 1080, 0.9, t, size=78)
    caption(d, "*shallower...*", 1185, 2.3, t, size=78)
    if t > 5.1:
        panel(d, 1330, 1530)
        caption(d, "...then they *STOPPED*", 1385, 5.2, t, size=84)
        x = x0 + (x1 - x0) * 0.92
        d.text((x - 40, y - 100), "?", font=font(FONT_B, 90), fill=YEL + (int(255 * ease((t - 5.1) / 0.3)),))
    return im

def s_tilt(t):
    im = space_bg(t); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "It didn't explode...", 270, 0.05, t, size=80)
    tilt = ease((t - 1.6) / 1.6)
    phase = math.pi / 2 + t * 1.9            # starts in front of the star
    tilted_orbit(d, 540, 950, 400, tilt, phase, t)
    eye(d, 540, 1200, 46, int(255 * ease(t / 0.4)))
    d.text((540 - font(FONT_M, 32).getlength("our view") / 2, 1240), "our view", font=font(FONT_M, 32), fill=(220, 220, 240, 230))
    if t > 1.8:
        panel(d, 1330, 1530)
        caption(d, "Its orbit *tilted* out of our view!", 1365, 1.9, t, size=74, maxw=940)
    return im

def s_neighbor(t):
    im = BG_SAT.copy()
    sc = 0.9 + 0.05 * ph.smooth(t / DUR["neighbor"])
    ph.place(im, PR_SAT, 540 + 10 * math.sin(t * 2.4), 900, scale=sc, alpha=ease(t / 0.3))
    d = ImageDraw.Draw(im, "RGBA")
    caption(d, "A *hidden neighbor*", 270, 0.05, t, size=90)
    caption(d, "at least as heavy as *Saturn*", 390, 2.0, t, size=66, fnt=FONT_M)
    ph.label_tag(d, 540, 1150, "Shown: Saturn, for comparison", ease((t - 1.2) / 0.4), size=34)
    if t > 2.7:
        panel(d, 1320, 1530)
        caption(d, "tugging it like a *wobbling top*", 1370, 2.8, t, size=72, maxw=940)
    ph.credit(d, C_SAT)
    return im

def s_back(t):
    im = space_bg(t); d = ImageDraw.Draw(im, "RGBA")
    caption(d, "Back in view in", 270, 0.05, t, size=76, fnt=FONT_M)
    p = ease((t - 2.4) / 1.4)
    tilted_orbit(d, 540, 900, 380, 1.0 - p, math.pi / 2 + t * 2.1, t)
    f = font(FONT_B, 150)
    s = "30-50 years"
    a = int(255 * ease((t - 3.1) / 0.4))
    if a > 0:
        d.text(((W - f.getlength(s)) / 2 + 6, 1240 + 8), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
        d.text(((W - f.getlength(s)) / 2, 1240), s, font=f, fill=YEL + (a,))
    ph.label_tag(d, 540, 400, "UCLA astronomers' estimate", ease((t - 0.8) / 0.4), size=36)
    return im

def s_end(t):
    im = BG_VEN.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "Now you see it... now you *don't!*", 270, 0.05, t, size=64, maxw=1000)
    ph.place(im, PR_VEN_S, 540, 740 + 8 * math.sin(t * 1.5), scale=0.95 + 0.03 * ease(t / 3))
    d = ImageDraw.Draw(im, "RGBA")
    pf = ease((t - 0.1) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1130, W - 150, 1290], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1163), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1310, 0.3, t, size=50, fnt=FONT_M)
    caption(d, "Yee et al., The Astrophysical Journal Letters (2026)", 1410, 0.5, t, size=32, fnt=FONT_M, col=(190, 190, 215), maxw=1000)
    caption(d, "Photos: NASA/SDO · NASA/Tony Gray · NASA/JPL/SSI (public domain)", 1470, 0.6, t, size=26, fnt=FONT_M, col=(170, 175, 205), maxw=1000)
    return im

FUNCS = {"hook": s_hook, "name": s_name, "tess": s_tess, "dips": s_dips, "tilt": s_tilt,
         "neighbor": s_neighbor, "back": s_back, "end": s_end}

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
