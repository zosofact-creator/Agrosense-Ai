"""
Generate the AgroSense AI PWA icon set.

The prototype's manifest pointed both icons at a flaticon CDN URL, which means no
icon at all when offline and no icon on install. This draws a real sprout mark
from the app's own palette and writes every size a PWA install needs.

Run:  python tools/make_icons.py
"""

from PIL import Image, ImageDraw
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "icons")
os.makedirs(OUT, exist_ok=True)

S = 1024  # master render size; everything is downsampled with LANCZOS

EARTH_DARK = (31, 56, 16)
EARTH = (45, 80, 22)
EARTH_LIGHT = (61, 107, 30)
LEAF = (143, 211, 90)
LEAF_SOFT = (168, 224, 99)
AMBER = (224, 123, 42)
CREAM = (250, 247, 240)
SOIL = (107, 76, 42)


def gradient(size, top, bottom):
    """Vertical linear gradient, returned as a square image."""
    strip = Image.new("RGB", (1, size), top)
    px = strip.load()
    for y in range(size):
        f = y / max(1, size - 1)
        px[0, y] = (
            round(top[0] + (bottom[0] - top[0]) * f),
            round(top[1] + (bottom[1] - top[1]) * f),
            round(top[2] + (bottom[2] - top[2]) * f),
        )
    return strip.resize((size, size))


def rounded_mask(size, radius):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return mask


def leaf(length, width, colour, angle):
    """An almond leaf (pointed at both ends), rotated by `angle` degrees CCW."""
    pad = 48
    img = Image.new("RGBA", (length + pad * 2, width + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, x1 = pad, pad + length
    mid = pad + width / 2

    upper, lower = [], []
    steps = 72
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        bulge = (1 - (2 * t - 1) ** 2) ** 0.62
        upper.append((x, mid - (width / 2) * bulge))
        lower.append((x, mid + (width / 2) * bulge * 0.92))
    d.polygon(upper + lower[::-1], fill=colour)

    # Midrib, slightly darker so the leaf reads as a leaf at 96px.
    d.line([(x0 + length * 0.08, mid), (x1 - length * 0.06, mid)],
           fill=EARTH_LIGHT + (170,), width=max(3, width // 15))

    return img.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_centred(base, layer, cx, cy):
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def sprout(size, scale=1.0):
    """The mark: soil, a curved stem, two leaves and an amber bud. Transparent bg."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size / 2
    k = size / 1024 * scale

    # Soil bed.
    d.rounded_rectangle(
        [c - 250 * k, c + 300 * k, c + 250 * k, c + 352 * k],
        radius=int(26 * k), fill=SOIL,
    )
    for dx in (-160, 0, 160):
        d.ellipse([c + (dx - 24) * k, c + 380 * k, c + (dx + 24) * k, c + 412 * k], fill=SOIL)

    # Stem: quadratic Bezier sampled to a polyline.
    p0, p1, p2 = (c, c + 302 * k), (c - 30 * k, c + 40 * k), (c + 6 * k, c - 214 * k)
    stem = []
    for i in range(49):
        t = i / 48
        stem.append((
            (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1],
        ))
    d.line(stem, fill=LEAF, width=max(2, int(42 * k)), joint="curve")

    # Leaves. Negative angle tips the left leaf up-left, positive the right one up-right.
    left = leaf(int(400 * k), int(212 * k), LEAF, -32)
    paste_centred(img, left, c - 170 * k, c - 30 * k)

    right = leaf(int(400 * k), int(212 * k), LEAF_SOFT, 32)
    paste_centred(img, right, c + 172 * k, c - 122 * k)

    # Amber bud at the growing tip — the "harvest" accent from the palette.
    d.ellipse([c - 30 * k, c - 272 * k, c + 44 * k, c - 198 * k], fill=AMBER)
    return img


def compose(size, *, maskable=False):
    """Full app icon at `size`, rendered at S then downsampled."""
    bg = gradient(S, EARTH_LIGHT, EARTH_DARK).convert("RGBA")

    if maskable:
        # Launchers crop maskable icons to a circle, so the background is full-bleed
        # and the mark stays inside the inner 80% safe zone.
        canvas = bg
        canvas.alpha_composite(sprout(S, scale=0.64))
    else:
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bg.putalpha(rounded_mask(S, int(S * 0.22)))
        canvas.alpha_composite(bg)
        canvas.alpha_composite(sprout(S, scale=0.84))

    return canvas.resize((size, size), Image.LANCZOS)


def shortcut(kind, size=96):
    """Glyphs for the manifest `shortcuts` entries."""
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bg = gradient(S, EARTH_LIGHT, EARTH_DARK).convert("RGBA")
    bg.putalpha(rounded_mask(S, int(S * 0.22)))
    canvas.alpha_composite(bg)
    d = ImageDraw.Draw(canvas)
    c = S / 2

    if kind == "scan":
        arm, w, off = 160, 48, 300
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = c + sx * off, c + sy * off
                d.line([(x, y), (x - sx * arm, y)], fill=CREAM, width=w)
                d.line([(x, y), (x, y - sy * arm)], fill=CREAM, width=w)
        paste_centred(canvas, leaf(330, 180, LEAF, 32), c, c)

    elif kind == "market":
        for i, h in enumerate((190, 320, 450)):
            x = c - 250 + i * 180
            d.rounded_rectangle([x, c + 210 - h, x + 130, c + 210], radius=30,
                                fill=(AMBER if i == 2 else CREAM))

    elif kind == "chat":
        d.rounded_rectangle([c - 310, c - 270, c + 310, c + 130], radius=96, fill=CREAM)
        d.polygon([(c - 160, c + 110), (c - 50, c + 110), (c - 180, c + 300)], fill=CREAM)
        for dx in (-140, 0, 140):
            d.ellipse([c + dx - 36, c - 106, c + dx + 36, c - 34], fill=EARTH)

    return canvas.resize((size, size), Image.LANCZOS)


written = []


def save(img, name, **kw):
    path = os.path.join(OUT, name)
    img.save(path, optimize=True, **kw)
    written.append(path)


for px in (72, 96, 128, 144, 152, 180, 192, 256, 384, 512):
    save(compose(px), f"icon-{px}.png")

for px in (192, 512):
    save(compose(px, maskable=True), f"maskable-{px}.png")

# iOS applies its own rounding and does not honour transparency, so flatten.
touch = compose(180)
apple = Image.new("RGB", (180, 180), EARTH)
apple.paste(touch.convert("RGB"), (0, 0), touch.split()[3])
save(apple, "apple-touch-icon.png")

for px in (16, 32, 48):
    save(compose(px), f"favicon-{px}.png")

ico_path = os.path.join(OUT, "favicon.ico")
compose(64).save(ico_path, sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
written.append(ico_path)

for kind in ("scan", "market", "chat"):
    save(shortcut(kind), f"shortcut-{kind}.png")

print(f"wrote {len(written)} files to assets/icons/")
for p in written:
    print(f"   {os.path.relpath(p, ROOT):42} {os.path.getsize(p):>7} bytes")
