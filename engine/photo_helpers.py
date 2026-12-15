"""Photo helpers for Nerd Burps reels: real (public-domain / CC) photos with slow pan-and-zoom,
blurred photo backgrounds, framed "prints", readability shades and on-screen photo credits.

Usage pattern (see photo_tortoise.py):
    P = load("photos/12.14.26/jonathan_2021.jpg")
    im = kenburns(P, t, dur, z0=1.0, z1=1.12, c0=(.6,.4), c1=(.62,.38))   # PIL RGB 1080x1920
    im = shade(im, top=True, bottom=True)
    credit(ImageDraw.Draw(im, "RGBA"), "Photo: ... CC BY-SA 4.0")
Photo rules: public domain, CC0, CC BY or CC BY-SA only, credited on screen and in the caption.
"""
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from nerdburps_render import W, H, font, FONT_M, FONT_B, YEL, WHITE, clamp

def load(path):
    a = cv2.imread(path, cv2.IMREAD_COLOR)
    return cv2.cvtColor(a, cv2.COLOR_BGR2RGB)

def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def kenburns(img, t, dur, z0=1.0, z1=1.1, c0=(0.5, 0.5), c1=(0.5, 0.5)):
    """Cover-fit img to the 1080x1920 frame, zoom z0->z1 (1 = just covers) while the centre moves
    c0->c1 (fractions of the image). Returns a PIL RGB image."""
    h, w = img.shape[:2]
    base = max(W / w, H / h)
    p = smooth(t / dur) if dur > 0 else 1.0
    z = base * (z0 + (z1 - z0) * p)
    cx = (c0[0] + (c1[0] - c0[0]) * p) * w
    cy = (c0[1] + (c1[1] - c0[1]) * p) * h
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), w - hw) if w > 2 * hw else w / 2
    cy = min(max(cy, hh), h - hh) if h > 2 * hh else h / 2
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if z > 1.3 else cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(out)

def blurred_bg(img, dark=0.45, tint=None):
    """Static cover-fit, heavily blurred, darkened background made from a photo (compute once)."""
    h, w = img.shape[:2]
    s = max(W / w, H / h) / 4
    small = cv2.resize(img, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 9)
    big = cv2.resize(small, (int(small.shape[1] * 4), int(small.shape[0] * 4)), interpolation=cv2.INTER_LINEAR)
    y0 = (big.shape[0] - H) // 2; x0 = (big.shape[1] - W) // 2
    big = big[max(0, y0):max(0, y0) + H, max(0, x0):max(0, x0) + W]
    big = cv2.resize(big, (W, H))
    big = (big.astype(np.float32) * dark)
    if tint is not None:
        big = big * 0.8 + np.array(tint, np.float32)[None, None, :] * 0.2 * dark
    return Image.fromarray(np.clip(big, 0, 255).astype(np.uint8))

def sepia(img):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    out = np.stack([g * 255 * 1.0 + 18, g * 255 * 0.9 + 10, g * 255 * 0.74], axis=-1)
    return np.clip(out, 0, 255).astype(np.uint8)

def framed_print(img, width, border=22, rot=0.0):
    """A photo 'print' with a white border and soft shadow, as an RGBA PIL image (compute once)."""
    h, w = img.shape[:2]
    ph = int(h * width / w)
    photo = Image.fromarray(cv2.resize(img, (width, ph), interpolation=cv2.INTER_AREA if width < w else cv2.INTER_CUBIC))
    card = Image.new("RGBA", (width + 2 * border, ph + 2 * border + 40), (250, 247, 238, 255))
    card.paste(photo, (border, border))
    pad = 60
    canvas = Image.new("RGBA", (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([pad + 10, pad + 18, pad + card.width + 10, pad + card.height + 18], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    canvas = Image.alpha_composite(canvas, sh)
    canvas.alpha_composite(card, (pad, pad))
    if rot:
        canvas = canvas.rotate(rot, resample=Image.BICUBIC, expand=True)
    return canvas

def place(im, rgba, cx, cy, scale=1.0, alpha=1.0):
    """Paste an RGBA layer centred at (cx, cy), scaled, with overall alpha."""
    if scale != 1.0:
        rgba = rgba.resize((max(1, int(rgba.width * scale)), max(1, int(rgba.height * scale))), Image.BILINEAR)
    if alpha < 1.0:
        a = rgba.getchannel("A").point(lambda v: int(v * alpha))
        rgba = rgba.copy(); rgba.putalpha(a)
    im.paste(rgba, (int(cx - rgba.width / 2), int(cy - rgba.height / 2)), rgba)
    return im

_SHADE = {}
def shade(im, top=True, bottom=True, strength=1.0):
    """Darken the top (captions) and bottom (platform UI / lower captions) bands for readable text."""
    k = (top, bottom, round(strength, 2))
    if k not in _SHADE:
        a = np.zeros((H, 1), np.float32)
        y = np.arange(H, dtype=np.float32)[:, None]
        if top:
            a = np.maximum(a, 0.72 * np.clip(1 - (y - 120) / 620, 0, 1))
        if bottom:
            a = np.maximum(a, 0.78 * np.clip((y - 1180) / 520, 0, 1))
        a = np.clip(a * strength, 0, 1)
        mask = np.repeat((255 * a).astype(np.uint8), W, axis=1)
        layer = Image.new("RGBA", (W, H), (12, 10, 24, 255))
        layer.putalpha(Image.fromarray(mask))
        _SHADE[k] = layer
    out = im.convert("RGBA")
    out.alpha_composite(_SHADE[k])
    return out.convert("RGB")

def credit(d, text, y=200, alpha=200):
    """Small photo credit under the NERD BURPS pill."""
    f = font(FONT_M, 24)
    tw = f.getlength(text)
    x = (W - tw) / 2
    d.rounded_rectangle([x - 14, y - 4, x + tw + 14, y + 34], radius=17, fill=(0, 0, 0, int(alpha * 0.45)))
    d.text((x, y), text, font=f, fill=(235, 235, 245, alpha))

def ring(d, cx, cy, r, p, t, col=YEL, width=10):
    """Animated highlight ring drawn on with progress p."""
    if p <= 0: return
    rr = r * (1 + 0.03 * math.sin(t * 5))
    d.arc([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8], -90, -90 + 360 * clamp(p), fill=col + (240,), width=width)

def label_tag(d, x, y, text, p, size=40):
    if p <= 0: return
    f = font(FONT_B, size)
    tw = f.getlength(text)
    a = int(255 * clamp(p))
    d.rounded_rectangle([x - tw / 2 - 22, y - 8, x + tw / 2 + 22, y + size + 14], radius=(size + 22) // 2, fill=YEL + (a,))
    d.text((x - tw / 2, y - 2), text, font=f, fill=(20, 18, 30, a))
