import os
from PIL import Image, ImageDraw, ImageFont

BLUE1 = (59, 130, 246)
BLUE2 = (29, 78, 216)
WHITE = (255, 255, 255)
GOLD = (251, 191, 36)
EDGE = (37, 99, 235)

os.makedirs("assets/play", exist_ok=True)


def gradient(w, h):
    small = Image.new("RGB", (64, 64))
    px = small.load()
    for y in range(64):
        for x in range(64):
            t = (x + y) / 126.0
            px[x, y] = tuple(int(BLUE1[i] + (BLUE2[i] - BLUE1[i]) * t) for i in range(3))
    return small.resize((w, h), Image.BICUBIC)


def draw_cap(img, k, ss=1):
    # k = how big the cap is compared with the canvas (0.8 = big, 0.5 = small)
    S = img.size[0]
    d = ImageDraw.Draw(img)

    def P(u, v):
        return (S / 2 + (u - 0.5) * k * S, S / 2 + (v - 0.47) * k * S)

    def pts(lst):
        return [P(u, v) for u, v in lst]

    body = [(0.29, 0.51), (0.50, 0.59), (0.71, 0.51), (0.71, 0.63), (0.62, 0.69), (0.50, 0.715), (0.38, 0.69), (0.29, 0.63)]
    board = [(0.14, 0.40), (0.50, 0.24), (0.86, 0.40), (0.50, 0.56)]
    d.polygon(pts(body), fill=WHITE)
    d.polygon(pts(board), fill=WHITE)
    d.line(pts([(0.14, 0.40), (0.50, 0.56), (0.86, 0.40)]), fill=EDGE, width=max(2, int(0.016 * k * S)), joint="curve")
    d.line(pts([(0.86, 0.40), (0.86, 0.665)]), fill=GOLD, width=max(2, int(0.022 * k * S)))
    d.polygon(pts([(0.832, 0.665), (0.888, 0.665), (0.90, 0.745), (0.820, 0.745)]), fill=GOLD)
    cx, cy = P(0.86, 0.665)
    r = 0.03 * k * S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def icon_full(size, k):
    big = gradient(size * 2, size * 2)
    draw_cap(big, k)
    return big.resize((size, size), Image.LANCZOS)


# 1) Full icon (older phones) and the Play Store icon
icon = icon_full(1024, 0.82)
icon.save("assets/icon-only.png")
icon.resize((512, 512), Image.LANCZOS).save("assets/play/store-icon-512.png")

# 2) Adaptive icon parts (newer phones): cap on a transparent layer + blue background
fg = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
draw_cap(fg, 0.66)
fg.resize((1024, 1024), Image.LANCZOS).save("assets/icon-foreground.png")
gradient(1024, 1024).save("assets/icon-background.png")

# 3) Splash screen (shown while the app starts)
for name in ("splash.png", "splash-dark.png"):
    sp = gradient(2732, 2732)
    draw_cap(sp, 0.34)
    sp.save("assets/" + name)

# 4) Play Store feature graphic 1024 x 500
fgimg = gradient(1024, 500)
d = ImageDraw.Draw(fgimg)
d.text((60, 165), "StudyConnect", font=font(70), fill=WHITE)
d.text((62, 262), "Connect. Learn. Grow. Together.", font=font(29), fill=(219, 234, 254))
T = 260
x0, y0 = 710, 120
d.rounded_rectangle([x0 - 6, y0 - 6, x0 + T + 5, y0 + T + 5], radius=66, fill=WHITE)
tile = icon_full(T, 0.82)
mask = Image.new("L", (T, T), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, T - 1, T - 1], radius=60, fill=255)
fgimg.paste(tile, (x0, y0), mask)
fgimg.save("assets/play/feature-graphic-1024x500.png")
print("icons done")
