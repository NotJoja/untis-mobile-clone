"""Regenerates the Android launcher icons and splash logos from the "un" lettermark geometry below.
Usage: python tools/make-icons.py      (needs Pillow)
Geometry was measured from the app's own launch screen (coordinates in a 1080 px wide screenshot)."""
import math, os
from PIL import Image, ImageDraw

RES = os.path.join(os.path.dirname(__file__), '..', 'android', 'app', 'src', 'main', 'res')
ORANGE, PURPLE = (255, 94, 61), (53, 7, 44)
GX0, GY0, GX1, GY1 = 379, 1102, 704, 1324          # glyph bounding box
GW, GH = GX1 - GX0, GY1 - GY0


def glyph():
    """polygons of the 'un' lettermark (nonzero union)"""
    u_left = [(379, 1108), (433, 1108), (433, 1247), (379, 1247)]
    stem = [(512, 1108), (569, 1108), (569, 1318), (512, 1318)]
    # inner arc: left (433,1232) -> bottom -> right (512,1232): angles 180 -> 90 -> 0 in screen coordinates (y down)
    inner = [(472.5 + 39.5 * math.cos(math.radians(a)), 1232 + 39.5 * math.sin(math.radians(a))) for a in [180 - i * 180 / 64 for i in range(65)]]
    # outer arc: right (533,1247) -> bottom -> left (379,1247)
    outer = [(456 + 77 * math.cos(math.radians(a)), 1247 + 77 * math.sin(math.radians(a))) for a in [i * 180 / 64 for i in range(65)]]
    bowl = inner + [(512, 1247), (533, 1247)] + outer + [(379, 1232)]
    # n: right leg + arch (inner counter centre (609,1192) r40, outer centre (636,1170) r68)
    inner_n = [(609 + 40 * math.cos(math.radians(a)), 1192 - 40 * math.sin(math.radians(a))) for a in [i * 180 / 64 for i in range(65)]]
    outer_n = [(636 - 68 * math.cos(math.radians(a)), 1170 - 68 * math.sin(math.radians(a))) for a in [i * 180 / 64 for i in range(65)]]
    n = [(649, 1318), (649, 1192)] + inner_n[1:] + [(568, 1170)] + outer_n[1:] + [(704, 1170), (704, 1318)]
    return [u_left, stem, bowl, n]


def render_glyph(width, size, color, ss=4):
    """RGBA image size x size with the glyph centred, `width` px wide"""
    s = width * ss / GW
    big = Image.new('L', (size * ss, size * ss), 0)
    d = ImageDraw.Draw(big)
    ox, oy = size * ss / 2 - (GX0 + GX1) / 2 * s, size * ss / 2 - (GY0 + GY1) / 2 * s
    for poly in glyph():
        d.polygon([(ox + x * s, oy + y * s) for x, y in poly], fill=255)
    mask = big.resize((size, size), Image.LANCZOS)
    img = Image.new('RGBA', (size, size), color + (0,))
    img.putalpha(mask)
    return img


def save(img, *path):
    p = os.path.join(RES, *path)
    img.save(p)
    print('wrote', os.path.normpath(p))


def launcher():
    for dens, mul in [('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)]:
        fg = int(108 * mul)
        # adaptive foreground: glyph is 63 % of the 72dp visible area
        save(render_glyph(72 * mul * 0.633, fg, ORANGE), f'mipmap-{dens}', 'ic_launcher_foreground.png')
        sz = int(48 * mul)
        sq = Image.new('RGBA', (sz * 4, sz * 4), (0, 0, 0, 0))
        ImageDraw.Draw(sq).rounded_rectangle([0, 0, sz * 4 - 1, sz * 4 - 1], radius=sz * 4 * 0.24, fill=PURPLE + (255,))
        sq = sq.resize((sz, sz), Image.LANCZOS)
        sq.alpha_composite(render_glyph(sz * 0.633, sz, ORANGE))
        save(sq, f'mipmap-{dens}', 'ic_launcher.png')
        rd = Image.new('RGBA', (sz * 4, sz * 4), (0, 0, 0, 0))
        ImageDraw.Draw(rd).ellipse([0, 0, sz * 4 - 1, sz * 4 - 1], fill=PURPLE + (255,))
        rd = rd.resize((sz, sz), Image.LANCZOS)
        rd.alpha_composite(render_glyph(sz * 0.56, sz, ORANGE))
        save(rd, f'mipmap-{dens}', 'ic_launcher_round.png')


def splash():
    # the 960 px canvas is shown at 288dp; the logo is 108dp wide on screen
    save(render_glyph(960 * 108 / 288, 960, ORANGE), 'drawable-night-nodpi', 'splash_icon.png')
    save(render_glyph(960 * 108 / 288, 960, ORANGE), 'drawable-nodpi', 'splash_icon.png')


def svg():
    paths = []
    for poly in glyph():
        paths.append('M' + ' L'.join(f'{x - GX0 + 238:.1f} {y - GY0 + 289:.1f}' for x, y in poly) + 'Z')
    out = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800">\n'
           '  <rect width="800" height="800" rx="190" fill="#35072c"/>\n'
           f'  <path fill="#ff5e3d" d="{" ".join(paths)}"/>\n</svg>\n')
    open(os.path.join(os.path.dirname(__file__), '..', 'assets', 'icon.svg'), 'w', encoding='utf-8').write(out)
    print('wrote assets/icon.svg')


if __name__ == '__main__':
    launcher(); splash(); svg()
