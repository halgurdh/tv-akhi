"""TV Akhi's logo: the shield with the play button centered on it, over the old one in each image (its text stays)."""
import sys
import numpy as np
from PIL import Image, ImageDraw

GOLD = (244, 190, 52)
DARK = (3, 40, 46)
WHITE = (255, 255, 255)
SS = 8
# the shield in a unit box: peak, top corners, where the sides start to narrow, and the point
SHIELD = [(0.5, 0.0), (1.0, 0.133), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5), (0.0, 0.133)]
BAND = 0.105  # the gold band, of the shield's width
PLAY = 0.36  # the play button's height, of the shield's width


def inset(points, d):
    """The polygon moved inward by d on every edge (mitred corners); points clockwise in screen coordinates."""
    n = len(points)
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        length = (dx * dx + dy * dy) ** 0.5
        nx, ny = -dy / length, dx / length  # inward for a clockwise polygon on screen
        lines.append(((x1 + nx * d, y1 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        cross = r[0] * s[1] - r[1] * s[0]
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / cross
        out.append((p[0] + t * r[0], p[1] + t * r[1]))
    return out


def centroid(points):
    area = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        f = x1 * y2 - x2 * y1
        area += f
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    return cx / (3 * area), cy / (3 * area)


def draw(img, box):
    """The shield in box (x0, y0, x1, y1) of img, with the play button's centroid on the inside's centroid."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    outer = [(x0 + px * w, y0 + py * h) for px, py in SHIELD]
    inner = inset(outer, BAND * w)
    cx, cy = centroid(inner)
    th = PLAY * w
    tw = th * 0.92
    play = [(cx - tw / 3, cy - th / 2), (cx + 2 * tw / 3, cy), (cx - tw / 3, cy + th / 2)]
    big = Image.new("RGBA", (img.width * SS, img.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    scale = lambda pts: [(x * SS, y * SS) for x, y in pts]
    d.polygon(scale(outer), fill=GOLD + (255,))
    d.polygon(scale(inner), fill=DARK + (255,))
    d.polygon(scale(play), fill=WHITE + (255,))
    layer = big.resize(img.size, Image.LANCZOS)
    return Image.alpha_composite(img, layer)


def rebuild(src, dst, box, clear):
    img = Image.open(src).convert("RGBA")
    a = np.array(img)
    # the old shield away: its rows get the background of a clean column
    cx0, cy0, cx1, cy1 = clear
    a[cy0:cy1, cx0:cx1] = a[cy0:cy1, 1:2]
    img = draw(Image.fromarray(a), box)
    img.convert("RGB").save(dst, optimize=True)


if __name__ == "__main__":
    kind, src, dst = sys.argv[1:4]
    if kind == "banner":  # 640 x 360
        rebuild(src, dst, (36, 60, 245, 301), (28, 52, 254, 310))
    else:  # the launcher icon, 192 x 192
        rebuild(src, dst, (58, 19, 134, 108), (50, 12, 142, 116))
