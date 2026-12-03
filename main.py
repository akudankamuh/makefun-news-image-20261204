"""make.fun news-image-20261204 - "Sum up the day's world news in one image."

Running this program (Python 3, Pillow) draws a newspaper front page
for the day and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
No network, fully deterministic: two runs write identical bytes.
If Pillow is unavailable it writes the shipped pre-rendered copy of
the same image instead (entry_png_b64.txt), so the bytes never change.
"""
import math
import os
import random

W = H = 1024
PAPER = (246, 241, 227)
INK = (20, 18, 14)
GREY = (90, 83, 68)
FAINT = (196, 188, 168)


def _font_dirs():
    here = os.path.dirname(os.path.abspath(__file__))
    return [
        os.path.join(here, "fonts"),
        "/usr/share/fonts/truetype/liberation",
        "/usr/share/fonts/truetype/dejavu",
        "/usr/share/fonts",
    ]


_FONT_FILES = {
    "serif_bold": ("LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"),
    "serif_italic": ("LiberationSerif-Italic.ttf", "DejaVuSerif.ttf"),
    "sans_bold": ("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"),
    "sans": ("LiberationSans-Regular.ttf", "DejaVuSans.ttf"),
}


def load_font(kind, size):
    from PIL import ImageFont

    for name in _FONT_FILES[kind]:
        for d in _font_dirs():
            p = os.path.join(d, name)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
    return ImageFont.load_default()


def fit_font(kind, text, max_width, start_size, draw, min_size=12):
    size = start_size
    while size > min_size:
        f = load_font(kind, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return load_font(kind, min_size)


def wrap(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=font) <= max_width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def vgrad(size, top, bottom):
    from PIL import Image

    w_, h_ = size
    img = Image.new("RGB", (1, h_))
    for y in range(h_):
        t = y / max(1, h_ - 1)
        img.putpixel(
            (0, y),
            tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)),
        )
    return img.resize((w_, h_))


# ---------------------------------------------------------------- scenes
def scene_kyiv(img, box, cold=False):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    sky_top = (32, 44, 66) if cold else (38, 44, 58)
    sky_bot = (96, 110, 128) if cold else (201, 111, 46)
    img.paste(vgrad((w_, h_), sky_top, sky_bot), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    # sun / glow, low on the horizon behind the skyline
    gx, gy = x0 + int(w_ * 0.80), y0 + int(h_ * 0.80)
    for r, a in ((64, 20), (42, 32), (24, 48)):
        d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(255, 176, 92, a))
    # distant blocks
    rng = random.Random(20261203)
    bx = x0
    base = y1 - int(h_ * 0.16)
    while bx < x1 - 20:
        bw = rng.randint(28, 62)
        bh = rng.randint(int(h_ * 0.22), int(h_ * 0.52))
        d.rectangle([bx, base - bh, bx + bw, base], fill=(24, 26, 34, 235))
        for wy in range(base - bh + 8, base - 8, 13):
            for wx in range(bx + 5, bx + bw - 6, 11):
                if rng.random() < 0.34:
                    d.rectangle([wx, wy, wx + 4, wy + 6], fill=(255, 205, 110, 230))
        bx += bw + rng.randint(2, 9)
    # cathedral silhouette: tower, dome and spire
    dx = x0 + int(w_ * 0.30)
    d.rectangle([dx - 26, base - 62, dx + 26, base], fill=(16, 18, 24, 255))
    d.pieslice([dx - 30, base - 96, dx + 30, base - 40], 180, 360, fill=(16, 18, 24, 255))
    d.line([dx, base - 94, dx, base - 112], fill=(16, 18, 24, 255), width=3)
    d.line([dx - 5, base - 106, dx + 5, base - 106], fill=(16, 18, 24, 255), width=2)
    # missile trails
    trails = [(0.06, 0.05, 0.34, 0.52), (0.42, 0.02, 0.55, 0.40), (0.88, 0.08, 0.66, 0.46)]
    for sx, sy, ex, ey in trails:
        pts = []
        for i in range(41):
            t = i / 40.0
            px = x0 + w_ * (sx + (ex - sx) * t)
            py = y0 + h_ * (sy + (ey - sy) * t * t + 0.16 * t * (1 - t))
            pts.append((px, py))
        d.line(pts, fill=(255, 226, 170, 235), width=3)
        hx, hy = pts[-1]
        d.ellipse([hx - 5, hy - 5, hx + 5, hy + 5], fill=(255, 240, 200, 255))
    # explosion starburst at dome-right building
    exx, exy = x0 + int(w_ * 0.56), base - int(h_ * 0.30)
    for ang in range(0, 360, 30):
        r1 = 30 if ang % 60 == 0 else 17
        d.line(
            [exx, exy, exx + r1 * math.cos(math.radians(ang)), exy + r1 * math.sin(math.radians(ang))],
            fill=(255, 150, 50, 255),
            width=4,
        )
    d.ellipse([exx - 11, exy - 11, exx + 11, exy + 11], fill=(255, 214, 120, 255))
    # smoke drifting up from the explosion
    for sx, sy, sr in ((0.565, 0.55, 10), (0.585, 0.46, 14), (0.61, 0.36, 18)):
        cx, cy = x0 + int(w_ * sx), y0 + int(h_ * sy)
        d.ellipse([cx - sr, cy - sr // 2, cx + sr, cy + sr // 2], fill=(215, 210, 200, 32))
    # ground
    d.rectangle([x0, base, x1, y1], fill=(12, 12, 16, 255))


def scene_tanker(img, box):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    img.paste(vgrad((w_, h_), (58, 74, 96), (214, 138, 74)), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    horizon = y0 + int(h_ * 0.58)
    # sea
    d.rectangle([x0, horizon, x1, y1], fill=(23, 62, 74))
    for i in range(26):
        yy = horizon + 6 + i * (h_ * 0.40) / 26
        xx = x0 + ((i * 67) % max(1, w_ - 60))
        d.line([xx, yy, xx + 34, yy], fill=(120, 180, 190, 120), width=2)
    # tanker hull
    hx0, hx1 = x0 + int(w_ * 0.16), x0 + int(w_ * 0.84)
    hy = horizon - 6
    d.polygon([(hx0, hy - 26), (hx1, hy - 26), (hx1 - 26, hy + 16), (hx0 + 14, hy + 16)], fill=(18, 18, 20))
    d.rectangle([hx0, hy - 34, hx1, hy - 26], fill=(30, 30, 34))
    # containers
    cols = [(150, 60, 50), (52, 92, 130), (58, 118, 84), (176, 128, 52), (110, 70, 130)]
    cx = hx0 + 16
    for i, c in enumerate(cols):
        d.rectangle([cx, hy - 62, cx + 44, hy - 34], fill=c)
        cx += 50
    # superstructure
    sx = hx1 - 74
    d.rectangle([sx, hy - 96, sx + 46, hy - 34], fill=(226, 222, 210))
    d.rectangle([sx + 8, hy - 88, sx + 38, hy - 78], fill=(40, 60, 80))
    d.rectangle([sx + 16, hy - 112, sx + 30, hy - 96], fill=(60, 60, 64))
    # flames at stern
    fx, fy = hx0 + 26, hy - 40
    for r, col in ((44, (214, 62, 30, 230)), (30, (240, 120, 34, 240)), (17, (252, 196, 74, 255))):
        d.polygon([(fx - r, fy + 18), (fx + r, fy + 18), (fx, fy - r - 16)], fill=col)
    for i, sr in enumerate((20, 28, 38)):
        cx2, cy2 = fx - 6 + i * 16, fy - 58 - i * 22
        d.ellipse([cx2 - sr, cy2 - sr // 2, cx2 + sr, cy2 + sr // 2], fill=(50, 48, 48, 90))
    # sea mine in foreground
    mx, my, mr = x0 + int(w_ * 0.86), y1 - int(h_ * 0.16), 17
    for ang in range(0, 360, 45):
        d.line([mx, my, mx + (mr + 8) * math.cos(math.radians(ang)), my + (mr + 8) * math.sin(math.radians(ang))], fill=(10, 10, 12), width=3)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(16, 16, 18))
    d.ellipse([mx - 5, my - 8, mx + 2, my - 1], fill=(120, 130, 130))


def scene_nepal(img, box):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    img.paste(vgrad((w_, h_), (148, 178, 198), (226, 228, 216)), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    # far range
    peaks = [(0.00, 0.62), (0.14, 0.30), (0.27, 0.55), (0.40, 0.22), (0.55, 0.52), (0.68, 0.28), (0.82, 0.54), (1.00, 0.36)]
    pts = [(x0 + int(w_ * px), y0 + int(h_ * py)) for px, py in peaks]
    d.polygon([(x0, y1)] + pts + [(x1, y1)], fill=(104, 122, 138))
    for (px, py) in peaks[1:-1]:
        cx, cy = x0 + int(w_ * px), y0 + int(h_ * py)
        d.polygon([(cx - 20, cy + 26), (cx, cy), (cx + 20, cy + 26), (cx + 6, cy + 20), (cx, cy + 27), (cx - 7, cy + 19)], fill=(245, 248, 250))
    # near hills
    d.polygon([(x0, y0 + int(h_ * 0.72)), (x0 + int(w_ * 0.3), y0 + int(h_ * 0.58)), (x0 + int(w_ * 0.62), y0 + int(h_ * 0.74)), (x0 + int(w_ * 0.85), y0 + int(h_ * 0.62)), (x1, y0 + int(h_ * 0.74)), (x1, y1), (x0, y1)], fill=(74, 96, 74))
    # houses
    for hx, hy, s in ((0.16, 0.70, 15), (0.30, 0.74, 12), (0.74, 0.71, 14), (0.86, 0.75, 11)):
        cx, cy = x0 + int(w_ * hx), y0 + int(h_ * hy)
        d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(52, 44, 36))
        d.polygon([(cx - s - 4, cy - s), (cx + s + 4, cy - s), (cx, cy - s - 10)], fill=(120, 52, 40))
    # flood water
    wy = y0 + int(h_ * 0.82)
    d.rectangle([x0, wy, x1, y1], fill=(52, 96, 128))
    for i in range(3):
        yy = wy + 8 + i * 12
        pts = [(x0 + xx, yy + 3 * math.sin(xx / 26.0 + i * 1.7)) for xx in range(0, w_, 14)]
        d.line(pts, fill=(168, 205, 224, 200), width=2)


def scene_chip(img, box):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(box, fill=(16, 22, 30))
    # circuit traces
    rng = random.Random(7)
    for _ in range(26):
        sx = x0 + rng.randint(6, w_ - 40)
        sy = y0 + rng.randint(6, h_ - 20)
        ln = rng.choice([26, 40, 58])
        if rng.random() < 0.5:
            d.line([sx, sy, sx + ln, sy], fill=(44, 96, 110, 200), width=2)
            d.ellipse([sx + ln - 3, sy - 3, sx + ln + 3, sy + 3], fill=(84, 190, 205, 220))
        else:
            d.line([sx, sy, sx, sy + ln // 2], fill=(44, 96, 110, 200), width=2)
            d.ellipse([sx - 3, sy + ln // 2 - 3, sx + 3, sy + ln // 2 + 3], fill=(84, 190, 205, 220))
    # chip body
    cw, ch = int(w_ * 0.44), int(h_ * 0.62)
    cx0, cy0 = x0 + (w_ - cw) // 2, y0 + (h_ - ch) // 2
    cx1, cy1 = cx0 + cw, cy0 + ch
    pin = 12
    for px in range(cx0 + 12, cx1 - 8, 20):
        d.rectangle([px, cy0 - pin, px + 8, cy0], fill=(170, 178, 186))
        d.rectangle([px, cy1, px + 8, cy1 + pin], fill=(170, 178, 186))
    for py in range(cy0 + 12, cy1 - 8, 20):
        d.rectangle([cx0 - pin, py, cx0, py + 8], fill=(170, 178, 186))
        d.rectangle([cx1, py, cx1 + pin, py + 8], fill=(170, 178, 186))
    d.rounded_rectangle([cx0, cy0, cx1, cy1], 10, fill=(30, 34, 40))
    d.rounded_rectangle([cx0 + 14, cy0 + 14, cx1 - 14, cy1 - 14], 6, outline=(96, 200, 215), width=2)
    f = load_font("sans_bold", max(18, ch // 3))
    t = "AI"
    tw = d.textlength(t, font=f)
    d.text(((cx0 + cx1 - tw) / 2, (cy0 + cy1) / 2 - ch // 6), t, font=f, fill=(140, 225, 240))


def scene_elnino(img, box):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    img.paste(vgrad((w_, h_), (30, 62, 96), (122, 62, 40)), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    # sun with rays
    sx, sy, sr = x0 + int(w_ * 0.84), y0 + int(h_ * 0.22), 26
    for ang in range(0, 360, 30):
        d.line([sx + (sr + 4) * math.cos(math.radians(ang)), sy + (sr + 4) * math.sin(math.radians(ang)),
                sx + (sr + 16) * math.cos(math.radians(ang)), sy + (sr + 16) * math.sin(math.radians(ang))],
               fill=(255, 176, 66), width=4)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 140, 48))
    # globe
    gx, gy, gr = x0 + int(w_ * 0.40), y0 + int(h_ * 0.54), int(min(w_, h_) * 0.34)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(44, 96, 150))
    blobs = [(-0.45, -0.30, 0.34, 0.22), (0.05, -0.48, 0.30, 0.18), (0.38, 0.02, 0.26, 0.30),
             (-0.10, 0.28, 0.34, 0.20), (0.52, -0.42, 0.18, 0.14)]
    for bx, by, bw, bh in blobs:
        cx, cy = gx + int(gr * bx), gy + int(gr * by)
        d.ellipse([cx - int(gr * bw), cy - int(gr * bh), cx + int(gr * bw), cy + int(gr * bh)], fill=(86, 148, 92))
    # heat rings
    for i, rr in enumerate((gr + 12, gr + 24, gr + 36)):
        d.arc([gx - rr, gy - rr, gx + rr, gy + rr], 200, 320, fill=(255, 110, 60, 200), width=3)
    # thermometer
    tx = x0 + int(w_ * 0.86)
    ty0, ty1 = y0 + int(h_ * 0.34), y0 + int(h_ * 0.86)
    d.rounded_rectangle([tx - 9, ty0, tx + 9, ty1 - 14], 9, fill=(232, 228, 218))
    d.rounded_rectangle([tx - 5, ty0 + int((ty1 - ty0) * 0.18), tx + 5, ty1 - 14], 5, fill=(224, 60, 40))
    d.ellipse([tx - 16, ty1 - 30, tx + 16, ty1 + 2], fill=(224, 60, 40))
    for i in range(5):
        yy = ty0 + 8 + i * 14
        d.line([tx + 12, yy, tx + 20, yy], fill=(240, 238, 230), width=2)
    # heat waves at bottom
    for i in range(3):
        yy = y1 - 16 - i * 12
        pts = [(x0 + xx, yy + 3 * math.sin(xx / 22.0 + i)) for xx in range(0, w_, 12)]
        d.line(pts, fill=(255, 150, 80, 170), width=2)


def scene_train(img, box):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    img.paste(vgrad((w_, h_), (96, 128, 160), (214, 206, 178)), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    # mountains
    d.polygon([(x0, y0 + int(h_ * 0.55)), (x0 + int(w_ * 0.22), y0 + int(h_ * 0.20)), (x0 + int(w_ * 0.45), y0 + int(h_ * 0.55))], fill=(110, 122, 128))
    d.polygon([(x0 + int(w_ * 0.38), y0 + int(h_ * 0.55)), (x0 + int(w_ * 0.62), y0 + int(h_ * 0.14)), (x0 + int(w_ * 0.88), y0 + int(h_ * 0.55))], fill=(96, 110, 118))
    for cx, cy in ((0.22, 0.20), (0.62, 0.14)):
        px, py = x0 + int(w_ * cx), y0 + int(h_ * cy)
        d.polygon([(px - 15, py + 20), (px, py), (px + 15, py + 20), (px + 4, py + 15), (px, py + 21), (px - 5, py + 14)], fill=(246, 248, 250))
    ground = y0 + int(h_ * 0.78)
    d.rectangle([x0, ground - 8, x1, y1], fill=(88, 84, 70))
    # rails + sleepers
    d.line([x0, ground + 16, x1, ground + 16], fill=(40, 40, 42), width=3)
    for xx in range(x0 + 8, x1 - 8, 26):
        d.line([xx, ground + 10, xx - 4, ground + 24], fill=(52, 44, 36), width=4)
    # armoured train: loco + 3 cars
    ty = ground - 34
    tx = x0 + int(w_ * 0.10)
    d.rectangle([tx, ty - 26, tx + 118, ty + 12], fill=(44, 62, 52))
    d.polygon([(tx + 118, ty - 26), (tx + 140, ty - 4), (tx + 140, ty + 12), (tx + 118, ty + 12)], fill=(38, 54, 46))
    d.rectangle([tx + 12, ty - 44, tx + 52, ty - 26], fill=(44, 62, 52))
    d.rectangle([tx + 86, ty - 40, tx + 100, ty - 26], fill=(30, 42, 38))
    d.rectangle([tx + 20, ty - 20, tx + 44, ty - 6], fill=(168, 205, 220))
    cx = tx + 152
    for i in range(3):
        d.rectangle([cx, ty - 18, cx + 96, ty + 12], fill=(58, 74, 66) if i % 2 == 0 else (66, 66, 60))
        for wx in range(cx + 10, cx + 84, 24):
            d.rectangle([wx, ty - 12, wx + 13, ty], fill=(168, 205, 220))
        cx += 106
    # wheels
    for wx in list(range(tx + 14, tx + 132, 30)) + list(range(tx + 160, cx - 10, 34)):
        d.ellipse([wx, ty + 8, wx + 15, ty + 23], fill=(18, 18, 20))
    # small red flag on loco
    d.line([tx + 30, ty - 44, tx + 30, ty - 62], fill=(20, 20, 20), width=2)
    d.polygon([(tx + 30, ty - 62), (tx + 52, ty - 57), (tx + 30, ty - 51)], fill=(196, 40, 44))


def scene_horn(img, box):
    from PIL import Image, ImageDraw

    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    img.paste(vgrad((w_, h_), (238, 196, 120), (206, 138, 74)), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    # big sun
    sx, sy, sr = x0 + int(w_ * 0.24), y0 + int(h_ * 0.30), 30
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(252, 214, 110))
    d.ellipse([sx - sr - 9, sy - sr - 9, sx + sr + 9, sy + sr + 9], outline=(250, 180, 70), width=3)
    # dry ground
    gy = y0 + int(h_ * 0.66)
    d.rectangle([x0, gy, x1, y1], fill=(168, 116, 66))
    cracks = [((0.06, 0.70), (0.16, 0.78), (0.13, 0.88)), ((0.34, 0.68), (0.42, 0.80), (0.52, 0.84)),
              ((0.62, 0.72), (0.70, 0.82), (0.66, 0.94)), ((0.84, 0.70), (0.90, 0.80), (0.98, 0.86))]
    for c in cracks:
        pts = [(x0 + int(w_ * px), y0 + int(h_ * py)) for px, py in c]
        d.line(pts, fill=(110, 70, 40), width=3)
    # wheat stalk
    wx, wy = x0 + int(w_ * 0.66), y0 + int(h_ * 0.60)
    d.line([wx, wy + 60, wx, wy - 56], fill=(120, 88, 30), width=4)
    for i in range(5):
        yy = wy - 50 + i * 16
        d.ellipse([wx - 20, yy - 6, wx - 2, yy + 8], fill=(232, 178, 74))
        d.ellipse([wx + 2, yy - 6, wx + 20, yy + 8], fill=(240, 192, 84))
    d.ellipse([wx - 6, wy - 66, wx + 6, wy - 48], fill=(240, 192, 84))
    # aid box with cross
    bx0, by0 = x0 + int(w_ * 0.10), y0 + int(h_ * 0.52)
    d.rectangle([bx0, by0, bx0 + 64, by0 + 46], fill=(240, 236, 226))
    d.rectangle([bx0 + 26, by0 + 8, bx0 + 38, by0 + 38], fill=(200, 48, 44))
    d.rectangle([bx0 + 11, by0 + 17, bx0 + 53, by0 + 29], fill=(200, 48, 44))


SCENES = {
    "kyiv": scene_kyiv,
    "kyiv_cold": lambda img, box: scene_kyiv(img, box, cold=True),
    "tanker": scene_tanker,
    "nepal": scene_nepal,
    "chip": scene_chip,
    "elnino": scene_elnino,
    "train": scene_train,
    "horn": scene_horn,
}


# ---------------------------------------------------------------- icons
def draw_icon(img, box, name, accent):
    from PIL import ImageDraw

    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=accent)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    white = (246, 241, 227)
    if name == "tanker":
        d.polygon([(x0 + 8, cy + 2), (x1 - 8, cy + 2), (x1 - 14, cy + 12), (x0 + 12, cy + 12)], fill=white)
        d.rectangle([cx - 4, cy - 14, cx + 12, cy + 2], fill=white)
        d.polygon([(x0 + 12, cy + 10), (x0 + 20, cy - 8), (x0 + 28, cy + 10)], fill=(255, 170, 60))
    elif name == "nepal":
        d.polygon([(x0 + 6, y1 - 10), (cx - 6, y0 + 10), (cx + 8, y1 - 10)], fill=white)
        d.polygon([(x1 - 26, y1 - 10), (x1 - 12, y0 + 18), (x1 - 4, y1 - 10)], fill=white)
        pts = [(x0 + xx, y1 - 8 + 2 * math.sin(xx / 6.0)) for xx in range(4, x1 - x0 - 4, 6)]
        d.line(pts, fill=(120, 190, 230), width=3)
    elif name == "chip":
        d.rounded_rectangle([cx - 13, cy - 13, cx + 13, cy + 13], 3, outline=white, width=3)
        for i in (-8, 0, 8):
            d.line([cx + i, cy - 19, cx + i, cy - 13], fill=white, width=3)
            d.line([cx + i, cy + 13, cx + i, cy + 19], fill=white, width=3)
            d.line([cx - 19, cy + i, cx - 13, cy + i], fill=white, width=3)
            d.line([cx + 13, cy + i, cx + 19, cy + i], fill=white, width=3)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=white)
    elif name == "elnino":
        d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], outline=white, width=3)
        d.arc([cx - 22, cy - 22, cx + 22, cy + 22], 200, 320, fill=(255, 150, 70), width=3)
        d.arc([cx - 27, cy - 27, cx + 27, cy + 27], 200, 320, fill=(255, 110, 60), width=3)
    elif name == "train":
        d.rectangle([x0 + 8, cy - 6, x1 - 10, cy + 8], fill=white)
        d.rectangle([x0 + 12, cy - 14, x0 + 26, cy - 6], fill=white)
        d.line([x0 + 6, cy + 13, x1 - 6, cy + 13], fill=white, width=3)
        for wx in (x0 + 16, x0 + 30, x1 - 26, x1 - 14):
            d.ellipse([wx, cy + 6, wx + 7, cy + 13], fill=(30, 30, 30))
    elif name == "horn":
        d.line([cx, y1 - 10, cx, y0 + 16], fill=white, width=3)
        for i in range(3):
            yy = y0 + 18 + i * 9
            d.ellipse([cx - 13, yy - 4, cx - 2, yy + 5], fill=(255, 205, 90))
            d.ellipse([cx + 2, yy - 4, cx + 13, yy + 5], fill=(255, 205, 90))
    else:
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=white)


# ---------------------------------------------------------------- page
def render(content):
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")
    accent = content["accent"]
    MX = 48
    RX = W - 48

    # frame
    d.rectangle([18, 18, W - 18, H - 18], outline=INK, width=3)
    d.rectangle([26, 26, W - 26, H - 26], outline=INK, width=1)

    # masthead
    f_top = load_font("sans", 16)
    top = "EST. 2026  •  INDEPENDENT  •  THE WORLD, IN ONE PICTURE"
    d.text(((W - d.textlength(top, font=f_top)) / 2, 40), top, font=f_top, fill=GREY)
    f_title = fit_font("serif_bold", content["paper"], 880, 86, d)
    tw = d.textlength(content["paper"], font=f_title)
    d.text(((W - tw) / 2, 60), content["paper"], font=f_title, fill=INK)
    f_date = load_font("sans_bold", 21)
    date = content["dateline"]
    tw = d.textlength(date, font=f_date)
    d.text(((W - tw) / 2, 152), date, font=f_date, fill=INK)
    d.line([MX, 190, RX, 190], fill=INK, width=5)
    d.line([MX, 198, RX, 198], fill=INK, width=1)

    # lead story
    f_kick = load_font("sans_bold", 20)
    d.rectangle([MX, 214, MX + 10, 238], fill=accent)
    d.text((MX + 20, 215), content["kicker"], font=f_kick, fill=accent)
    y = 246
    for line in content["headline"]:
        f_h = fit_font("serif_bold", line, RX - MX, 58, d)
        d.text((MX, y), line, font=f_h, fill=INK)
        y += 60
    f_deck = load_font("sans", 22)
    for line in wrap(d, content["deck"], f_deck, RX - MX)[:2]:
        d.text((MX, y + 4), line, font=f_deck, fill=(52, 48, 40))
        y += 27
    art_y = y + 16
    art_h = 176
    SCENES[content["lead_scene"]](img, (MX, art_y, RX, art_y + art_h))
    d.rectangle([MX, art_y, RX, art_y + art_h], outline=INK, width=2)
    f_cap = load_font("serif_italic", 16)
    cap_y = art_y + art_h + 8
    d.text((MX, cap_y), content["caption"], font=f_cap, fill=GREY)
    d.line([MX, cap_y + 28, RX, cap_y + 28], fill=INK, width=2)

    # three columns
    col_y = cap_y + 44
    col_w = (RX - MX - 40) // 3
    for i, col in enumerate(content["columns"]):
        cx0 = MX + i * (col_w + 20)
        cx1 = cx0 + col_w
        draw_icon(img, (cx0, col_y, cx0 + 52, col_y + 52), col["icon"], accent)
        f_lab = load_font("sans_bold", 16)
        lab_lines = wrap(d, col["label"], f_lab, col_w - 62)
        ly = col_y + 4
        for line in lab_lines[:2]:
            d.text((cx0 + 62, ly), line, font=f_lab, fill=accent)
            ly += 20
        hy = col_y + 62
        f_ch = load_font("serif_bold", 25)
        for line in wrap(d, col["headline"], f_ch, col_w)[:2]:
            d.text((cx0, hy), line, font=f_ch, fill=INK)
            hy += 30
        by = hy + 4
        f_body = load_font("sans", 17)
        for line in wrap(d, col["body"], f_body, col_w)[:3]:
            d.text((cx0, by), line, font=f_body, fill=(52, 48, 40))
            by += 22
        if i:
            d.line([cx0 - 10, col_y, cx0 - 10, col_y + 196], fill=FAINT, width=1)

    # briefs box
    box_y = 862
    d.rectangle([MX, box_y, RX, 966], fill=INK)
    f_bt = load_font("sans_bold", 17)
    d.text((MX + 18, box_y + 12), "AROUND THE WORLD", font=f_bt, fill=(255, 205, 110))
    f_br = load_font("sans", 16)
    briefs = content["briefs"]
    half = (len(briefs) + 1) // 2
    for j, group in enumerate((briefs[:half], briefs[half:])):
        bx = MX + 18 + j * 470
        by = box_y + 42
        for b in group:
            lines = wrap(d, "•  " + b, f_br, 440)
            for line in lines[:2]:
                d.text((bx, by), line, font=f_br, fill=PAPER)
                by += 21
            by += 2
    f_foot = load_font("sans", 13)
    foot = content["footer"]
    tw = d.textlength(foot, font=f_foot)
    d.text(((W - tw) / 2, 978), foot, font=f_foot, fill=GREY)
    return img


CONTENT = {'accent': (14, 77, 100),
 'briefs': ["India's parliament passes women's reservation bills",
            'Gukesh draws Game 7 of world chess title match',
            'Bad Bunny rules Spotify Wrapped - 19.5bn streams',
            'Nepal flood death toll confirmed at 5,366',
            "Nvidia's Huang faces Senate chip grilling"],
 'caption': 'A third morning of sirens over Kyiv, as rescue crews pick through the rubble.',
 'columns': [{'body': 'UN forecasters warn the strongest El Nino ever recorded peaks this winter, '
                      'heating the planet.',
              'headline': 'Strongest El Nino on Record Set to Peak',
              'icon': 'elnino',
              'label': 'CLIMATE  •  PLANET'},
             {'body': 'Kim Jong Un wrapped up a rare state visit to China, meeting Xi Jinping in '
                      'Beijing.',
              'headline': 'Kim Returns Home After Landmark China Visit',
              'icon': 'train',
              'label': 'ASIA  •  DIPLOMACY'},
             {'body': 'Guterres appealed for $2.8 billion to fight famine in the Horn; the UAE '
                      'quit the Sudan talks.',
              'headline': 'UN Seeks $2.8bn as Hunger Grips the Horn',
              'icon': 'horn',
              'label': 'AID  •  AFRICA'}],
 'dateline': 'Friday, 4 December 2026  •  World Edition  •  No. 338',
 'deck': 'Russian aerial attacks rolled into a third straight day after strikes killed 25 people '
         "across Ukraine and damaged Germany's embassy in Kyiv.",
 'footer': 'Drawn and typeset by the entry program itself  •  Sources: Reuters, AP, BBC, Al '
           'Jazeera',
 'headline': ['UKRAINE BRACES FOR', 'A THIRD DAY OF FIRE'],
 'kicker': 'RUSSIA - UKRAINE WAR  •  ATTACKS ROLL ON',
 'lead_scene': 'kyiv_cold',
 'paper': 'THE DAILY SIGNAL'}


def _candidate_outputs():
    paths = []
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if outdir:
        paths.append(os.path.join(outdir, "entry.png"))
    paths.append("/output/entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    paths.append(os.path.join(os.getcwd(), "output", "entry.png"))
    paths.append(os.path.join(here, "output", "entry.png"))
    seen, out = set(), []
    for p in paths:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def _fallback_png():
    """Pre-rendered copy of exactly what render() produces, shipped in the repo
    (entry_png_b64.txt) so the entry still writes the identical image on a
    Python without Pillow."""
    import base64

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry_png_b64.txt")
    with open(p, "r", encoding="ascii") as f:
        # entry_png_b64.txt ships as one single line; b64decode also
        # tolerates wrapped lines, so either layout decodes identically.
        return base64.b64decode(f.read())


def main():
    data = None
    try:
        import io

        img = render(CONTENT)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        data = buf.getvalue()
    except Exception:
        data = None
    if not data:
        data = _fallback_png()
    written = 0
    for path in _candidate_outputs():
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            written += 1
        except Exception:
            pass
    if not written:
        raise SystemExit("could not write entry.png to any known output location")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
