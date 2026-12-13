"""Finish the README hero images from the base renders in images/src/.

See AGENTS.md for the look and the method. Commands:

  hero.py finish SRC OUT --far right|left [--screen X,Y X,Y X,Y X,Y]
      Match the off-white, draw the Silkscreen page onto the screen (front only;
      corners TL TR BR BL in SRC pixels), correct the perspective, and crop.

  hero.py transplant BASE PATCH OUT --box X0 Y0 X1 Y1
      Copy the box from PATCH onto BASE, aligned and feathered, to keep BASE's
      surface texture elsewhere after a targeted edit. Draw the box tightly
      around the changed part.

  hero.py all
      Rebuild every image in images/ from images/src/.

Needs Python 3 with Pillow and NumPy, and rsvg-convert for the logo.
"""
import argparse
import subprocess
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path.home() / ".cache" / "silkscreen-hero"

OFF_WHITE = np.array([227, 222, 218], float)  # target mean of the off-white parts
INK = np.array([38, 38, 42], float)  # e-paper ink
SCALE = 0.85  # the far side of the frame is drawn at this scale
OUT = 2  # output size relative to the render
SS = 3  # supersampling for the screen page
MARGIN = 0.08  # crop margin around the device

FONTS = {
    "roman": "https://github.com/google/fonts/raw/main/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf",
    "italic": "https://github.com/google/fonts/raw/main/ofl/ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf",
}
LOGO = "https://silkscreenreader.com/favicon.svg"

# Base renders, how they recede, and the front's screen corners (TL, TR, BR, BL)
IMAGES = {
    "hero-front.png": ("front.png", "right", [(770, 196), (1241, 330), (790, 716), (320, 582)]),
    "hero-back.png": ("back.png", "right", None),
    "hero-cover.png": ("cover.png", "right", None),
}


def fetch(url, name):
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})  # the site rejects Python's default
        path.write_bytes(urllib.request.urlopen(req).read())
    return path


def homography(frm, to):
    """Coefficients mapping points in frm to points in to, in PIL PERSPECTIVE order."""
    A, b = [], []
    for (x, y), (u, v) in zip(frm, to):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float))


def apply(c, p):
    x, y = p
    w = c[6] * x + c[7] * y + 1
    return ((c[0] * x + c[1] * y + c[2]) / w, (c[3] * x + c[4] * y + c[5]) / w)


def device_box(img):
    """Bounding box of the device: the backdrop is blue-tinted, the device is not."""
    a = np.asarray(img.convert("RGB")).astype(int)
    m = (a[..., 2] - a[..., 0] < 6) & (a.max(2) < 245)
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max(), ys.max()


def off_white_mask(a):
    """Soft mask of the warm off-white parts."""
    r, b = a[..., 0], a[..., 2]
    return np.clip((r - b - 6) / 10, 0, 1) * np.clip((r - 150) / 30, 0, 1)


def match_off_white(img):
    """Pull the off-white parts toward OFF_WHITE: reduce warmth and lighten, never darken."""
    a = np.asarray(img, float)
    m = off_white_mask(a)
    sel = m > 0.5
    if not sel.any():
        return img
    mean = a[sel].mean(0)
    chroma = min(1.0, (OFF_WHITE[0] - OFF_WHITE[2]) / max(mean[0] - mean[2], 1e-6))
    lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2])[..., None]
    new = lum + chroma * (a - lum)
    target_lum = OFF_WHITE @ [0.3, 0.59, 0.11]
    cur_lum = (new[sel] @ [0.3, 0.59, 0.11]).mean()
    lift = max(0.0, (target_lum - cur_lum) / (255 - cur_lum))
    new = new + (255 - new) * lift
    m = m[..., None]
    return Image.fromarray((a * (1 - m) + new * m).clip(0, 255).astype("uint8"))


def screen_page():
    """The Silkscreen page in EB Garamond, 0.6 aspect like the 800x480 panel in portrait."""
    W, H = 1800, 3000
    page = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(page)

    def font(style, size, wght):
        f = ImageFont.truetype(str(fetch(FONTS[style], f"EBGaramond-{style}.ttf")), size)
        f.set_variation_by_axes([wght])
        return f

    def centered(y, text, f):
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=0)

    logo_png = CACHE / "logo-720.png"
    if not logo_png.exists():
        subprocess.run(["rsvg-convert", "-w", "720", str(fetch(LOGO, "logo.svg")), "-o", str(logo_png)], check=True)
    mark = Image.open(logo_png).convert("RGBA")
    page.paste(0, ((W - mark.width) // 2, 240), mark.split()[3])

    centered(1000, "silkscreen", font("roman", 250, 500))
    centered(1400, "An open board for the reader", font("italic", 118, 400))
    centered(1560, "you want to build", font("italic", 118, 400))

    cy = 1830
    d.line([(W / 2 - 260, cy), (W / 2 - 40, cy)], fill=0, width=5)
    d.line([(W / 2 + 40, cy), (W / 2 + 260, cy)], fill=0, width=5)
    d.polygon([(W / 2, cy - 18), (W / 2 + 18, cy), (W / 2, cy + 18), (W / 2 - 18, cy)], fill=0)

    body = font("roman", 84, 400)
    para = ("Silkscreen is an open mainboard for building a pocket e-reader. "
            "Choose your buttons, touch and lighting, print a case, and read "
            "with open software such as CrossPoint.")
    left, right = 230, W - 230
    lines, cur = [], ""
    for w in para.split():
        trial = f"{cur} {w}".strip()
        if d.textlength(trial, font=body) > right - left:
            lines.append(cur); cur = w
        else:
            cur = trial
    lines.append(cur)
    y = 1980
    for line in lines:
        d.text((left, y), line, font=body, fill=0)
        y += 140

    centered(H - 190, "silkscreenreader.com", font("roman", 70, 400))
    return page


def finish(src, out, far, screen=None):
    img = match_off_white(Image.open(src).convert("RGB"))
    W0, H0 = img.size
    x0, y0, x1, y1 = device_box(img)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2)
    cy = centre[1]
    frame = [(0, 0), (W0, 0), (W0, H0), (0, H0)]

    # Shrink the far side about the device's middle. The left and right frame edges
    # stay vertical, so every vertical line does; a top-to-bottom keystone would flare them.
    def keyed(ox):
        far_top, far_bot = cy * (1 - SCALE), cy + SCALE * (H0 - cy)
        if far == "right":
            return [(ox, 0), (ox + W0 * SCALE, far_top), (ox + W0 * SCALE, far_bot), (ox, H0)]
        return [(ox, far_top), (ox + W0 * SCALE, 0), (ox + W0 * SCALE, H0), (ox, far_bot)]

    k = keyed(centre[0] - apply(homography(frame, keyed(0)), centre)[0])  # keep the device centred
    fwd = homography(frame, k)

    # Fill the uncovered edges by extending a blurred copy of the backdrop
    P = int(W0 * 0.2)
    soft = img.filter(ImageFilter.GaussianBlur(40))
    padded = Image.fromarray(np.pad(np.asarray(soft), ((P, P), (P, P), (0, 0)), mode="edge"))
    padded.paste(img, (P, P))
    size = (W0 * OUT, H0 * OUT)
    inv = homography([(x * OUT, y * OUT) for x, y in k], [(x + P, y + P) for x, y in frame])
    base = padded.transform(size, Image.PERSPECTIVE, tuple(inv), Image.BICUBIC)

    if screen:
        # Draw the page through the same perspective, supersampled, as ink over the screen's shading
        page = screen_page()
        dst = [(x * OUT * SS, y * OUT * SS) for x, y in (apply(fwd, p) for p in screen)]
        src_pts = [(0, 0), (page.width, 0), (page.width, page.height), (0, page.height)]
        big = (size[0] * SS, size[1] * SS)
        warped = page.transform(big, Image.PERSPECTIVE, tuple(homography(dst, src_pts)), Image.BICUBIC, fillcolor=255)
        alpha = np.asarray(warped.resize(size, Image.LANCZOS), float)[..., None] / 255
        base = Image.fromarray((np.asarray(base, float) * alpha + INK * (1 - alpha)).clip(0, 255).astype("uint8"))

    # Crop so the device fills the frame, keeping the render's aspect ratio
    x0, y0, x1, y1 = device_box(base)
    ar = W0 / H0
    bw, bh = (x1 - x0) * (1 + 2 * MARGIN), (y1 - y0) * (1 + 2 * MARGIN)
    if bw / bh < ar:
        bw = bh * ar
    else:
        bh = bw / ar
    cx, cyc = (x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.02  # a little extra room for the shadow
    box = [int(cx - bw / 2), int(cyc - bh / 2), int(cx + bw / 2), int(cyc + bh / 2)]
    base.crop(box).save(out)
    print(out, base.crop(box).size)


def transplant(base_path, patch_path, out, box):
    base = Image.open(base_path).convert("RGB")
    patch = Image.open(patch_path).convert("RGB")
    x0, y0, x1, y1 = box
    o = np.asarray(base, float)

    def edges(a):
        g = a[y0:y1, x0:x1].mean(2)
        return np.abs(np.diff(g, axis=0))[:, :-1] + np.abs(np.diff(g, axis=1))[:-1, :]

    # Find the small shift that best lines up the edges inside the box
    best = None
    for dx in range(-8, 9):
        for dy in range(-8, 9):
            w = np.asarray(patch.transform(base.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC), float)
            err = np.abs(edges(w) - edges(o)).mean()
            if best is None or err < best[0]:
                best = (err, w)
    w = best[1]

    # Replace the whole box, feathered at its edges, so no trace of the old part shows through
    F = 12
    m = np.zeros(o.shape[:2], "uint8")
    m[y0 + F:y1 - F, x0 + F:x1 - F] = 255
    a = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(F / 2)), float)[..., None] / 255
    Image.fromarray((o * (1 - a) + w * a).clip(0, 255).astype("uint8")).save(out)
    print(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("finish")
    f.add_argument("src"); f.add_argument("out")
    f.add_argument("--far", choices=["left", "right"], required=True)
    f.add_argument("--screen", nargs=4, metavar="X,Y")
    t = sub.add_parser("transplant")
    t.add_argument("base"); t.add_argument("patch"); t.add_argument("out")
    t.add_argument("--box", nargs=4, type=int, required=True, metavar=("X0", "Y0", "X1", "Y1"))
    sub.add_parser("all")
    args = p.parse_args()

    if args.cmd == "finish":
        screen = [tuple(map(float, s.split(","))) for s in args.screen] if args.screen else None
        finish(args.src, args.out, args.far, screen)
    elif args.cmd == "transplant":
        transplant(args.base, args.patch, args.out, args.box)
    else:
        for out, (src, far, screen) in IMAGES.items():
            finish(ROOT / "images" / "src" / src, ROOT / "images" / out, far, screen)


if __name__ == "__main__":
    main()
