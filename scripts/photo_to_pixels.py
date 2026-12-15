#!/usr/bin/env python3
"""Photo -> red pixel-squares portrait SVG fragment (reel-style).

Shivansh's hoodie photo v2 (sent 15 Dec 2026, picked as final) -> contribution-squares portrait:
crop head/shoulders, grayscale, autocontrast + unsharp (glasses/curls),
downsample to 48x55 grid, map brightness to a red monochrome ramp
(bright red squares for highlights on near-black). Squares light up
row by row (SMIL). Light theme reuses the same dark portrait as an
inset tile so likeness is identical in both modes.

Usage standalone: python3 photo_to_pixels.py [photo.jpg]
Writes assets/portrait.svg. generate_panels.py imports portrait_squares().
"""
import os, sys
try:
    from PIL import Image, ImageOps, ImageFilter
except ImportError:  # CI regen uses APPROVED_GRID, no PIL needed
    Image = ImageOps = ImageFilter = None

ROOT = os.path.expanduser("~/workspace/github-profile-squares")
PHOTO = os.path.expanduser(
    "~/workspace/user/media_library/image/f9/"
    "f9098aae2c3d48f71e4dc1548b28340a5a10edb5e90dba28fc368187ae939594.jpg")
# Hoodie crop in the 1200x1600 source (v2, Shivansh picked 15 Dec 17:28 IST).
CROP = (110, 340, 1090, 1475)
COLS, ROWS = 48, 55
# Brightness -> red ramp (dark bg, LED-red highlights).
RAMP = [(0.10, "#171717"), (0.22, "#450a0a"), (0.38, "#7f1d1d"),
        (0.55, "#dc2626"), (0.72, "#ff2b2b"), (0.88, "#ff7a66"),
        (2.0, "#ffc4b8")]

# Approved v2 hoodie portrait grid (Shivansh picked 15 Dec 17:28 IST,
# "Cool this one") — exact cell shades from preview/hero-dark-v2.svg so
# regeneration reproduces the approved portrait byte-for-byte in shade.
APPROVED_GRID = [
    "222222222222221111111111111111111111111111100000",
    "222222222222222222111121100000011111111110000000",
    "222222222222222222222100000000000001111001000000",
    "222222222222222222110000000000000000010010000000",
    "222222222221111111000000000000000000001100000000",
    "222222222222211100000000000000000000000110100000",
    "222222222211111100000000000000000000000010000000",
    "222222222112111000000000000000000000000001000000",
    "222221221111110000000000000000000000000001100000",
    "222211111112320000000100000010000000000000110000",
    "222222222114300000000020000001000000000000120000",
    "000001111144100000000010021200000000000000120000",
    "000000000252000001100000011100000000000000021000",
    "000000000542000100001000000000111110000000021000",
    "000000003530000000123410000000010011000000023000",
    "000000005300000013455543430001011000000000044000",
    "000000044100000045455555563132143000000000015100",
    "000000252000000244555566665554446200000000014200",
    "000000440000000554555556665666666633100000014300",
    "000001520000001422211214565444455555300000002400",
    "000003400000003222231003565301002223430000013400",
    "000005200000014344554333565311232110140000014410",
    "000024100001126443300333565343345433231000203410",
    "000043000001035532223442443233202335442001303401",
    "000151000000045554344342221354432124432102223301",
    "000530000000235445555442565234444445532001223401",
    "003410000000132666655544666245566654332301234301",
    "034100000000143666666435666346556654432221124201",
    "252000000000164555555446666434666665531441134111",
    "520000000000155455443465665453344555422550234211",
    "300000000000146545566433553556544444412530134211",
    "100000000000635666665434332236666643203420144111",
    "000000000000645666664445345356666655302130043011",
    "000000000000045565554446553466666654202130033311",
    "000000000011045565556445555545655554242130014421",
    "000000001323235565543233333565555544212221003431",
    "000000123322225555433333222235555544002221001332",
    "000002322232225555564455555423455443002222000234",
    "000132222222223545554345554355454441032222000034",
    "000222322322222545554433333445544430031222100013",
    "001222222222222355555443333455444410132222300002",
    "012211000111111345556666665555444200232232220001",
    "222221111211100434656666666555442001232222222000",
    "222233332333332453555665665555410002222222323100",
    "222323322222210454354555554454101012222322322310",
    "233233222221002555433455544531122122222222322331",
    "322322223110001565542111222211343222223222322332",
    "223223313001002566555421000123543122233323323332",
    "233223212001034456655555554456544223333323323332",
    "332223211020263456666555556665544223333333323333",
    "222333202021254456666666666665554320233333323323",
    "233232121022045556666666666655554321223333223233",
    "332332230112036556666666666666554311332333323223",
    "333333310111215656666666666666663112332333323322",
    "111112110011113556666666666666621112423233323333",
]

def brightness_grid(photo=PHOTO, cols=COLS, rows=ROWS):
    img = Image.open(photo).convert("L").crop(CROP)
    img = ImageOps.autocontrast(img)
    img = img.filter(ImageFilter.UnsharpMask(radius=6, percent=260, threshold=2))
    small = img.resize((cols, rows), Image.LANCZOS)
    px = small.load()
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            b = min(1.0, max(0.0, (px[c, r] - 5) / 235.0))
            b = b ** 1.7  # gamma: harsh sunlight, keep glasses/face detail
            row.append(b)
        grid.append(row)
    return grid

def _shade(b):
    for lim, col in RAMP:
        if b < lim:
            return col
    return RAMP[-1][1]

def portrait_squares(x=36, y=36, w=237, h=274, photo=PHOTO):
    """SVG fragment: dark inset tile + animated red squares portrait."""
    if photo == PHOTO:
        grid = [[int(ch) for ch in row] for row in APPROVED_GRID]
        shade = lambda v: RAMP[v][1]
    else:
        grid = brightness_grid(photo)
        shade = _shade
    rows, cols = len(grid), len(grid[0])
    pitch_x, pitch_y = w / cols, h / rows
    cell = min(pitch_x, pitch_y) * 0.78
    out = [f'<rect x="{x-6}" y="{y-6}" width="{w+12}" height="{h+12}" rx="10" fill="#050505"/>']
    for r in range(rows):
        for c in range(cols):
            sx = x + c * pitch_x + (pitch_x - cell) / 2
            sy = y + r * pitch_y + (pitch_y - cell) / 2
            delay = (r * cols + c) * 0.00045
            out.append(
                f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                f'rx="0.8" fill="{shade(grid[r][c])}" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{delay:.2f}s" dur="0.25s" fill="freeze"/>'
                f'<animate attributeName="opacity" values="1;0.72;1" '
                f'keyTimes="0;0.5;1" calcMode="spline" '
                f'keySplines="0.42 0 0.58 1;0.42 0 0.58 1" '
                f'begin="{2.0 + c*0.045:.2f}s" dur="3.0s" repeatCount="indefinite"/></rect>')
    return "".join(out)

if __name__ == "__main__":
    photo = sys.argv[1] if len(sys.argv) > 1 else PHOTO
    frag = portrait_squares(photo=photo)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="309" height="346" '
           f'viewBox="0 0 309 346"><rect width="309" height="346" fill="#050505"/>'
           f'{frag}</svg>')
    out = os.path.join(ROOT, "assets", "portrait.svg")
    with open(out, "w") as f:
        f.write(svg)
    print("wrote", out, len(svg), "bytes")
