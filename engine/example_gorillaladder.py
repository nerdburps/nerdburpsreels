"""12.05.26 GorillaLadder reel: two gorilla half-sisters form a "living ladder" (Levitzky & Hershkovitz, Primates 2026).

Reusable drawings: gorilla_front() (standing/sitting gorilla facing the viewer, arms posable),
gorilla_quad() (side-view gorilla on all fours; returns the point on its back where something can stand),
tree() (trunk, canopy and a high side branch), zap_band() (electric barrier around a trunk),
cctv_frame() (security-camera overlay with REC dot and timestamp), ruler() (vertical height marker).
"""
import math, random, subprocess, sys, json, os
from PIL import Image, ImageDraw
from nerdburps_render import (W, H, FPS, font, FONT_B, FONT_M, YEL, INK, WHITE, BG_LAB, BG_END, grad,
                              clamp, ease, back, caption, pill, progress, bg_dots)

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_gorillaladder_timing.json")))

BG_ZOO = grad((16, 40, 50), (32, 24, 70))
FUR = (70, 66, 80)
FUR_D = (44, 41, 52)
FUR_L = (98, 94, 110)
FACE = (128, 112, 118)
FACE_D = (92, 78, 86)
BARK = (122, 84, 58)
BARK_D = (86, 58, 40)
LEAF = (88, 182, 104)
LEAF_D = (54, 132, 84)
ROCK = (120, 116, 140)
ROCK_D = (84, 80, 104)
RED = (255, 107, 107)
GRASS = (44, 70, 64)

def thick(d, p0, p1, w, col):
    d.line([p0, p1], fill=col, width=int(w))
    r = w / 2
    for x, y in (p0, p1):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def gface(d, cx, cy, s, a=255, chew=0.0, look=0.0):
    """Gorilla head centred at (cx, cy), head height ~ s."""
    # head with a slight crest
    d.ellipse([cx - s * 0.5, cy - s * 0.55, cx + s * 0.5, cy + s * 0.45], fill=FUR_D + (a,))
    d.ellipse([cx - s * 0.3, cy - s * 0.72, cx + s * 0.3, cy - s * 0.2], fill=FUR_D + (a,))
    # face plate
    d.ellipse([cx - s * 0.38, cy - s * 0.32, cx + s * 0.38, cy + s * 0.4], fill=FACE + (a,))
    # brow ridge
    d.rounded_rectangle([cx - s * 0.36, cy - s * 0.3, cx + s * 0.36, cy - s * 0.14], radius=int(s * 0.08), fill=FACE_D + (a,))
    # eyes
    for sx in (-1, 1):
        ex, ey = cx + sx * s * 0.16, cy - s * 0.06
        r = s * 0.075
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=WHITE + (a,))
        pr = r * 0.62
        px = ex + look * r * 0.4
        d.ellipse([px - pr, ey - pr, px + pr, ey + pr], fill=INK + (a,))
        d.ellipse([px - pr * 0.3 + pr * 0.25, ey - pr * 0.7, px + pr * 0.3 + pr * 0.25, ey - pr * 0.1], fill=(255, 255, 255, a))
    # muzzle + nostrils
    my = cy + s * 0.17
    d.ellipse([cx - s * 0.24, my - s * 0.13, cx + s * 0.24, my + s * 0.2], fill=FACE_D + (a,))
    for sx in (-1, 1):
        d.ellipse([cx + sx * s * 0.08 - s * 0.045, my - s * 0.06, cx + sx * s * 0.08 + s * 0.045, my + s * 0.02], fill=INK + (a,))
    # mouth (opens a little when chewing)
    mo = s * 0.03 * (0.5 + 0.5 * math.sin(chew * 12)) if chew > 0 else 0
    d.rounded_rectangle([cx - s * 0.11, my + s * 0.08, cx + s * 0.11, my + s * 0.1 + mo + s * 0.02], radius=int(s * 0.02), fill=INK + (a,))

def gorilla_front(d, cx, feet_y, s, arms=(-30, -30), a=255, sitting=False, chew=0.0, look=0.0, tag=None, holding=None):
    """Front-view gorilla. s ~ total standing height. arms = angle (deg, 0 = straight down, 180 = straight up)
    for (left, right) arms; positive bends outward. holding: 'left'/'right' draws a leafy branch in that hand."""
    body_h = s * 0.5
    leg_h = 0 if sitting else s * 0.18
    by1 = feet_y - leg_h
    by0 = by1 - body_h
    bw = s * 0.36
    sh_y = by0 + body_h * 0.18
    arm_l = s * 0.42
    hands = []
    # arms behind the body first
    for side, ang in zip((-1, 1), arms):
        sx, sy = cx + side * bw * 0.82, sh_y
        th = math.radians(ang)
        hx, hy = sx + side * arm_l * math.sin(th), sy + arm_l * math.cos(th)
        thick(d, (sx, sy), (hx, hy), s * 0.15, FUR_D + (a,))
        thick(d, (sx, sy), (hx, hy), s * 0.11, FUR + (a,))
        r = s * 0.075
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=FACE_D + (a,))
        hands.append((hx, hy))
    # legs
    if sitting:
        for side in (-1, 1):
            d.ellipse([cx + side * bw * 0.55 - s * 0.16, by1 - s * 0.1, cx + side * bw * 0.55 + s * 0.16, by1 + s * 0.06], fill=FUR_D + (a,))
    else:
        for side in (-1, 1):
            lx = cx + side * bw * 0.45
            thick(d, (lx, by1 - s * 0.05), (lx + side * s * 0.03, feet_y - s * 0.04), s * 0.15, FUR_D + (a,))
            d.ellipse([lx + side * s * 0.03 - s * 0.09, feet_y - s * 0.07, lx + side * s * 0.03 + s * 0.09, feet_y + s * 0.01], fill=FACE_D + (a,))
    # body
    d.ellipse([cx - bw, by0, cx + bw, by1 + s * 0.02], fill=FUR + (a,))
    d.ellipse([cx - bw * 0.62, by0 + body_h * 0.25, cx + bw * 0.62, by1 - body_h * 0.05], fill=FUR_L + (int(a * 0.6),))
    # head
    gface(d, cx, by0 - s * 0.06, s * 0.3, a=a, chew=chew, look=look)
    if holding:
        hx, hy = hands[0 if holding == "left" else 1]
        leafy_branch(d, hx, hy, s * 0.35, -60 if holding == "left" else -120, a=a)
    if tag:
        name_tag(d, tag, cx, feet_y + 46, a)
    return hands

def gorilla_quad(d, x, feet_y, s, facing=1, a=255, tag=None, tag_dy=46, walk=0.0):
    """Side-view gorilla on all fours, facing right if facing=1. s ~ body length. Returns (back_x, back_y)."""
    f = facing
    h = s * 0.62  # shoulder height
    back_y = feet_y - h
    # far legs (darker)
    sw = math.sin(walk * 6) * s * 0.05
    thick(d, (x + f * s * 0.32, back_y + s * 0.12), (x + f * s * 0.38 + sw, feet_y - s * 0.05), s * 0.13, FUR_D + (a,))
    thick(d, (x - f * s * 0.32, back_y + s * 0.2), (x - f * s * 0.3 - sw, feet_y - s * 0.05), s * 0.13, FUR_D + (a,))
    # body (back slopes down toward the rear like a real gorilla)
    d.ellipse([x - s * 0.5, back_y - s * 0.02, x + s * 0.5, back_y + s * 0.42], fill=FUR + (a,))
    d.ellipse([x + f * s * 0.05 - s * 0.36, back_y - s * 0.08, x + f * s * 0.05 + s * 0.36, back_y + s * 0.26], fill=FUR + (a,))
    # near legs
    thick(d, (x + f * s * 0.26, back_y + s * 0.15), (x + f * s * 0.3 - sw, feet_y - s * 0.04), s * 0.15, FUR + (a,))
    thick(d, (x - f * s * 0.36, back_y + s * 0.24), (x - f * s * 0.36 + sw, feet_y - s * 0.04), s * 0.15, FUR + (a,))
    for fx in (x + f * s * 0.3 - sw, x - f * s * 0.36 + sw):
        d.ellipse([fx - s * 0.08, feet_y - s * 0.07, fx + s * 0.08, feet_y + s * 0.01], fill=FACE_D + (a,))
    # head at the front, slightly lower than the shoulders, turned to the viewer
    gface(d, x + f * s * 0.55, back_y + s * 0.1, s * 0.3, a=a, look=0.6 * f)
    if tag:
        name_tag(d, tag, x, feet_y + tag_dy, a)
    return (x + f * s * 0.05, back_y - s * 0.06)

def name_tag(d, s, cx, cy, a=255, size=46):
    f = font(FONT_B, size)
    tw = f.getlength(s)
    d.rounded_rectangle([cx - tw / 2 - 28, cy - size * 0.75, cx + tw / 2 + 28, cy + size * 0.75], radius=int(size * 0.75), fill=YEL + (a,))
    d.text((cx - tw / 2, cy - size * 0.68), s, font=f, fill=INK + (a,))

def leafy_branch(d, x, y, L, ang, a=255):
    th = math.radians(ang)
    x1, y1 = x + L * math.cos(th), y + L * math.sin(th)
    d.line([(x, y), (x1, y1)], fill=BARK + (a,), width=max(4, int(L * 0.08)))
    for k in range(5):
        u = 0.35 + k * 0.16
        px, py = x + (x1 - x) * u, y + (y1 - y) * u
        r = L * 0.13
        off = (-1) ** k * r * 0.8
        d.ellipse([px - r + off * math.sin(th), py - r * 0.7 - off * math.cos(th), px + r + off * math.sin(th), py + r * 0.7 - off * math.cos(th)], fill=(LEAF if k % 2 else LEAF_D) + (a,))

def tree(d, tx, ground_y, top_y, branch_y, branch_dir=-1, branch_len=330, t=0.0, a=255, branch=True, snap=0.0, small=False):
    """Trunk at tx from ground to top_y, canopy above, and one leafy side branch at branch_y.
    snap 0..1 makes the branch tip dip (being broken off)."""
    tw = 90
    d.rectangle([tx - tw / 2, top_y, tx + tw / 2, ground_y], fill=BARK + (a,))
    d.rectangle([tx - tw / 2, top_y, tx - tw / 2 + 22, ground_y], fill=BARK_D + (a,))
    rnd = random.Random(7)
    for _ in range(14):
        if small:  # low, wide canopy that stays clear of the captions
            cx = tx + rnd.uniform(-60, 240); cy = top_y + rnd.uniform(-60, 60)
            r = rnd.uniform(70, 110)
        else:
            cx = tx + rnd.uniform(-260, 260); cy = top_y + rnd.uniform(-170, 40)
            r = rnd.uniform(90, 150)
        sw = 6 * math.sin(t * 1.3 + cx)
        d.ellipse([cx - r + sw, cy - r, cx + r + sw, cy + r], fill=(LEAF_D if rnd.random() < 0.5 else LEAF) + (a,))
    if branch:
        bx1 = tx + branch_dir * branch_len
        by1 = branch_y - 40 + 70 * snap
        d.line([(tx, branch_y + 20), (bx1, by1)], fill=BARK + (a,), width=26)
        for k in range(6):
            u = 0.45 + k * 0.11
            px = tx + (bx1 - tx) * u; py = branch_y + 20 + (by1 - branch_y - 20) * u
            r = 54
            sw = 4 * math.sin(t * 2 + k)
            d.ellipse([px - r + sw, py - r * 0.75 - 30 * (k % 2), px + r + sw, py + r * 0.75 - 30 * (k % 2)], fill=(LEAF if k % 2 else LEAF_D) + (a,))
        return (bx1, by1)
    return None

def zap_band(d, tx, y0, y1, t, a=255, w=90):
    """Yellow/black electric barrier around a trunk with crackling sparks."""
    for k, yy in enumerate(range(int(y0), int(y1), 28)):
        col = YEL if k % 2 == 0 else (30, 28, 40)
        d.rectangle([tx - w / 2 - 14, yy, tx + w / 2 + 14, yy + 28], fill=col + (a,))
    rnd = random.Random(int(t * 12))
    for k in range(3):
        side = rnd.choice((-1, 1))
        sx = tx + side * (w / 2 + 14)
        sy = rnd.uniform(y0, y1)
        pts = [(sx, sy)]
        for j in range(4):
            pts.append((pts[-1][0] + side * rnd.uniform(18, 34), pts[-1][1] + rnd.uniform(-30, 30)))
        d.line(pts, fill=(255, 245, 160, a), width=6)

def bolt(d, cx, cy, s, a=255):
    pts = [(0, -1), (-0.45, 0.1), (-0.05, 0.1), (-0.25, 1), (0.45, -0.15), (0.05, -0.15), (0.3, -1)]
    d.polygon([(cx + px * s, cy + py * s) for px, py in pts], fill=YEL + (a,), outline=INK + (a,))

def rock(d, cx, top_y, w, h, a=255):
    d.rounded_rectangle([cx - w / 2, top_y, cx + w / 2, top_y + h], radius=int(h * 0.45), fill=ROCK + (a,))
    d.rounded_rectangle([cx - w / 2, top_y + h * 0.55, cx + w / 2, top_y + h], radius=int(h * 0.4), fill=ROCK_D + (a,))

def ground(d, y):
    d.rectangle([0, y, W, H], fill=GRASS + (255,))
    d.line([(0, y), (W, y)], fill=(90, 140, 110, 255), width=6)

def cctv_frame(d, t, a=255, label="CAM 03"):
    m = 60
    L = 90
    col = WHITE + (a,)
    for (x, y, dx, dy) in [(m, 270, 1, 1), (W - m, 270, -1, 1), (m, 1550, 1, -1), (W - m, 1550, -1, -1)]:
        d.line([(x, y), (x + dx * L, y)], fill=col, width=8)
        d.line([(x, y), (x, y + dy * L)], fill=col, width=8)
    f = font(FONT_B, 40)
    if int(t * 2) % 2 == 0:
        d.ellipse([m + 30, 1470, m + 62, 1502], fill=RED + (a,))
    d.text((m + 76, 1462), "REC", font=f, fill=WHITE + (a,))
    d.text((W - m - 30 - f.getlength(label), 1462), label, font=f, fill=WHITE + (a,))

def scanlines(d, a=40):
    for y in range(0, H, 6):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a), width=2)

def ruler(d, x, y_bot, y_top, p, a=255):
    """Vertical height marker drawn upward to fraction p."""
    yt = y_bot - (y_bot - y_top) * p
    d.line([(x, y_bot), (x, yt)], fill=YEL + (a,), width=10)
    n = 10
    for k in range(n + 1):
        yy = y_bot - (y_bot - y_top) * k / n
        if yy < yt - 1:
            break
        ln = 40 if k % 5 == 0 else 22
        d.line([(x - ln, yy), (x, yy)], fill=YEL + (a,), width=6)
    if p > 0.98:
        d.polygon([(x - 26, y_top + 30), (x, y_top - 8), (x + 26, y_top + 30)], fill=YEL + (a,))
        d.polygon([(x - 26, y_bot - 30), (x, y_bot + 8), (x + 26, y_bot - 30)], fill=YEL + (a,))

def big_text(d, s, y, size, a=255, col=YEL):
    f = font(FONT_B, size)
    x = (W - f.getlength(s)) / 2
    d.text((x + 5, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.5)))
    d.text((x, y), s, font=f, fill=col + (a,))

def yel_pill(d, s, cy, size, p, w_pad=60):
    if p <= 0:
        return
    f = font(FONT_B, size)
    tw = f.getlength(s)
    sc = max(0.2, p)
    hw, hh = (tw / 2 + w_pad) * sc, (size * 0.95) * sc
    d.rounded_rectangle([540 - hw, cy - hh, 540 + hw, cy + hh], radius=int(hh), fill=YEL + (int(255 * clamp(p)),))
    f2 = font(FONT_B, max(8, int(size * sc)))
    d.text((540 - f2.getlength(s) / 2, cy - size * sc * 0.68), s, font=f2, fill=INK + (int(255 * clamp(p)),))

def stack(d, cx, rock_top, t, climb, stand, reach, snap, scale=1.0, tags=True, a=255):
    """The living ladder: Lisha on all fours on a rock, Amelia climbing onto her back.
    climb/stand/reach/snap are 0..1 progress values. Returns Amelia's hand positions."""
    s = 300 * scale
    rock(d, cx, rock_top, 380 * scale, 90 * scale, a=a)
    bx, by = gorilla_quad(d, cx, rock_top + 6 * scale, s, facing=1, a=a, tag="Lisha" if tags else None, tag_dy=-s * 0.9 - 60 if False else 150 * scale)
    # Amelia: starts beside the rock, hops onto the back, then straightens up and reaches
    ah = 420 * scale
    start = (cx - 300 * scale, rock_top + 90 * scale)
    end = (bx, by + 8 * scale)
    c = ease(climb)
    fx = start[0] + (end[0] - start[0]) * c
    fy = start[1] + (end[1] - start[1]) * c - math.sin(c * math.pi) * 120 * scale
    st = ease(stand)
    rc = ease(reach)
    arms = (-25 + (165 + 25) * rc, -25 + (165 + 25) * rc) if stand > 0 else (-25, -25)
    hands = gorilla_front(d, fx, fy, ah * (0.8 + 0.2 * st), arms=arms, a=a, look=0.0,
                          holding="right" if snap > 0.6 else None)
    if tags:
        name_tag(d, "Amelia", fx - 210 * scale if c > 0.5 else fx, (fy - ah * 1.05) if c > 0.5 else fy + 50 * scale, a, size=int(46 * scale))
    return hands

# ---------------- scenes ----------------
def s_hook(t):
    c = T["hook"]
    im = BG_ZOO.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ground(d, 1420)
    caption(d, "Two gorillas just built a *ladder...*", 290, 0.05, t, size=80)
    rt = 1330
    climb = clamp((t - 0.5) / 1.0)
    stand = clamp((t - 1.4) / 0.5)
    reach = clamp((t - 1.6) / 0.6)
    stack(d, 470, rt, t, climb, stand, reach, 0, scale=0.9, tags=False)
    pp = back((t - c["out"]) / 0.4)
    if t > c["out"]:
        big_text(d, "OUT OF THEMSELVES!", 520, int(92 * max(0.2, pp)), a=int(255 * clamp(pp)))
    return im

def s_zoo(t):
    c = T["zoo"]
    im = BG_ZOO.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ground(d, 1420)
    caption(d, "*Ramat Gan Safari*", 290, 0.0, t, size=84)
    caption(d, "Israel", 395, 0.3, t, size=58, fnt=FONT_M)
    tree(d, 760, 1420, 960, 900, branch_dir=-1, branch_len=360, t=t)
    # two gorillas sitting under it, munching leaves
    pk = ease((t - c["munch"]) / 0.4)
    for gx, flip in ((300, -1), (520, 1)):
        hands = gorilla_front(d, gx, 1400, 300, arms=(-20, 150) if pk > 0 else (-20, -20), sitting=True,
                              chew=t if pk > 0 else 0, look=0.3 * flip, holding="right" if pk > 0 else None)
    if t > c["reach"]:
        pq = back((t - c["reach"]) / 0.4)
        f = font(FONT_B, int(140 * max(0.2, pq)))
        d.text((380, 720), "?", font=f, fill=YEL + (int(255 * clamp(pq)),))
        caption(d, "Leaves from a branch *way out of reach*", 500, c["reach"], t, size=60, maxw=980)
    return im

def s_barrier(t):
    c = T["barrier"]
    im = BG_ZOO.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ground(d, 1420)
    caption(d, "An *electric barrier* blocked the trunk", 290, 0.0, t, size=72)
    tree(d, 640, 1420, 960, 980, branch_dir=-1, branch_len=330, t=t)
    zap_band(d, 640, 1080, 1300, t)
    bolt(d, 880, 1180, 70, a=int(255 * ease(t / 0.4)))
    gorilla_front(d, 300, 1400, 320, arms=(-20, -20), look=0.6)
    if t > c["how"]:
        caption(d, "So how did they get up there?", 470, c["how"], t, size=62, fnt=FONT_M, maxw=980)
        pq = back((t - c["how"]) / 0.4)
        f = font(FONT_B, int(130 * max(0.2, pq)))
        d.text((250, 860), "?", font=f, fill=YEL + (int(255 * clamp(pq)),))
    return im

def s_camera(t):
    c = T["camera"]
    im = grad((26, 34, 40), (20, 22, 34)); d = ImageDraw.Draw(im, "RGBA")
    ground(d, 1420)
    # grainy security-cam view of the tree and rock
    tree(d, 760, 1420, 960, 940, branch_dir=-1, branch_len=360, t=t)
    zap_band(d, 760, 1060, 1300, t)
    rock(d, 420, 1330, 340, 80)
    gorilla_front(d, 250, 1400, 280, arms=(-20, -20), look=0.6)
    gorilla_quad(d, 440, 1336, 250, facing=-1, walk=t)
    scanlines(d)
    cctv_frame(d, t)
    pb = back((t - c["trick"]) / 0.4)
    yel_pill(d, "Security cameras", 380, 70, back(t / 0.4))
    caption(d, "revealed the *trick*", 480, c["trick"], t, size=72)
    f = font(FONT_M, 34)
    d.text((W - 290, 1405), "SEPT 2024", font=f, fill=WHITE + (200,))
    return im

def s_climb(t):
    c = T["climb"]
    im = BG_ZOO.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    ground(d, 1420)
    snap = clamp((t - c["snap"]) / 0.5)
    bx = tree(d, 890, 1420, 640, 640, branch_dir=-1, branch_len=420, t=t, snap=snap, small=True, branch=snap < 0.6)
    zap_band(d, 890, 1060, 1300, t)
    climb = clamp((t - c["climb"]) / 1.1)
    stand = clamp((t - c["stand"]) / 0.5)
    reach = clamp((t - c["stand"] - 0.2) / 0.6)
    stack(d, 400, 1330, t, climb, stand, reach, snap)
    # captions swap as each step is spoken
    if t < c["climb"]:
        caption(d, "*Lisha* stood on all fours on a rock", 290, 0.0, t, size=64, maxw=980)
    elif t < c["stand"]:
        caption(d, "Her half-sister *Amelia* climbed onto her back", 290, c["climb"], t, size=64, maxw=980)
    else:
        caption(d, "...stood up and *snapped off* a branch", 290, c["stand"], t, size=64, maxw=980)
    if snap > 0:
        sp = 1 - snap
        for k in range(7):
            th = k / 7 * math.tau
            x0, y0 = 600, 610
            d.line([(x0 + 60 * math.cos(th), y0 + 60 * math.sin(th)), (x0 + (60 + 70 * snap) * math.cos(th), y0 + (60 + 70 * snap) * math.sin(th))], fill=YEL + (int(230 * sp),), width=7)
    return im

def s_height(t):
    c = T["height"]
    im = BG_ZOO.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    ground(d, 1420)
    tree(d, 890, 1420, 640, 640, branch_dir=-1, branch_len=420, t=t, snap=1.0, small=True, branch=False)
    zap_band(d, 890, 1060, 1300, t)
    stack(d, 400, 1330, t, 1, 1, 1, 1, tags=False)
    p = ease(t / 0.9)
    ruler(d, 120, 1420, 640, p)
    fb = font(FONT_B, 92)
    if t > 0.3:
        a = int(255 * ease((t - 0.3) / 0.3))
        d.text((170 + 4, 290 + 5), "about 4.5 m", font=fb, fill=(0, 0, 0, a // 2))
        d.text((170, 290), "about 4.5 m", font=fb, fill=YEL + (a,))
    pf = back((t - c["feet"]) / 0.45)
    if pf > 0:
        f2 = font(FONT_B, int(80 * max(0.2, pf)))
        s = "= 15 FEET!"
        d.text((170, 410), s, font=f2, fill=WHITE + (int(255 * clamp(pf)),))
    return im

def s_coop(t):
    c = T["coop"]
    im = BG_LAB.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t)
    caption(d, "*Nobody* trained them", 290, 0.0, t, size=84)
    if t > c["three"]:
        caption(d, "Documented *3 times*", 420, c["three"], t, size=70)
        for k, yr in enumerate(("2021", "2024", "2025")):
            pk = back((t - c["three"] - 0.25 - k * 0.3) / 0.4)
            if pk <= 0:
                continue
            cx = 220 + k * 320
            r = 120 * max(0.2, pk)
            d.ellipse([cx - r, 720 - r, cx + r, 720 + r], fill=YEL + (int(255 * clamp(pk)),))
            f = font(FONT_B, int(62 * max(0.2, pk)))
            d.text((cx - f.getlength(yr) / 2, 720 - 62 * max(0.2, pk) * 0.68), yr, font=f, fill=INK + (int(255 * clamp(pk)),))
    if t > c["tau"]:
        caption(d, "Scientists at *Tel Aviv University* call it", 960, c["tau"], t, size=58, fnt=FONT_M, maxw=980)
        pq = back((t - c["true"]) / 0.45)
        yel_pill(d, "TRUE COOPERATION", 1210, 72, pq)
    # the two sisters sitting side by side
    pa = int(255 * ease((t - 0.3) / 0.5))
    gorilla_front(d, 400, 1540, 230, arms=(-20, 40), sitting=True, look=0.5, a=pa)
    gorilla_front(d, 680, 1540, 230, arms=(40, -20), sitting=True, look=-0.5, a=pa)
    return im

def s_end(t):
    c = T["end"]
    im = BG_END.copy(); d = ImageDraw.Draw(im, "RGBA"); bg_dots(d, t, YEL)
    caption(d, "The gorilla *living ladder*", 300, 0.05, t, size=74)
    stack(d, 520, 940, t, 1, 1, 0.5 + 0.5 * math.sin(t * 2), 0, scale=0.62, tags=False)
    pf = ease((t - c["follow"]) / 0.4)
    if pf > 0:
        d.rounded_rectangle([150, 1150, W - 150, 1310], radius=80, fill=YEL + (int(255 * pf),))
        f = font(FONT_B, 66)
        s = "Follow @nerdburps"
        d.text(((W - f.getlength(s)) / 2, 1183), s, font=f, fill=INK + (int(255 * pf),))
    caption(d, "for more weird science", 1330, c["follow"] + 0.2, t, size=50, fnt=FONT_M)
    caption(d, "Levitzky & Hershkovitz, Primates (2026)", 1440, c["follow"] + 0.4, t, size=36, fnt=FONT_M, col=(170, 175, 210), maxw=900)
    return im

FUNCS = {"hook": s_hook, "zoo": s_zoo, "barrier": s_barrier, "camera": s_camera, "climb": s_climb,
         "height": s_height, "coop": s_coop, "end": s_end}
ORDER = ["hook", "zoo", "barrier", "camera", "climb", "height", "coop", "end"]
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
            frame(ts).save(f"glstill_{ts:05.2f}.png")
    else:
        out = sys.argv[2]
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(k / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
