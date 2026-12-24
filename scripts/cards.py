"""Title and end cards: bevelled gold blackletter over the film, lore in an old Fell type."""
import os, math
import numpy as np, cv2
from shapely.geometry import Polygon
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts'); W, H = 1920, 1080
TITLE = 'The Vajra Keystone'
LORE = ['Raised from beneath a temple that was never finished,', 'and claimed by a monastery that was never mapped.', None, 'Its builders called it the Keystone. Its keepers, the Thunderbolt.', None, 'Both left the same warning: it does not open.', 'It only shows that you were already inside.']

def font(n, s): return ImageFont.truetype(os.path.join(F, n), s)
def mask(draws, ss=2):
    im = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(im)
    for f in draws: f(d, ss)
    return np.asarray(im, np.float32) / 255
def text(s, fn, size, y, track=0, x=W / 2):
    def f(d, ss):
        ft = font(fn, int(size * ss)); w = sum(d.textlength(c, ft) + track * ss for c in s) - track * ss if track else d.textlength(s, ft); px = x * ss - w / 2
        if not track: d.text((px, y * ss), s, 255, ft, anchor='ls'); return
        for c in s: d.text((px, y * ss), c, 255, ft, anchor='ls'); px += d.textlength(c, ft) + track * ss
    return f
def shape(g, s, cx, cy):
    from art2d import polys
    def f(d, ss):
        for p in sorted(polys(g), key=lambda p: -Polygon(p.exterior).area):               # big rings first, so holes do not erase what sits inside
            d.polygon([((cx + x * s) * ss, (cy - y * s) * ss) for x, y in p.exterior.coords], fill=255)
            for h in p.interiors: d.polygon([((cx + x * s) * ss, (cy - y * s) * ss) for x, y in h.coords], fill=0)
    return f

def gild(m, depth=7.0, gain=1.0):
    """mask -> gold relief as a function of a light sweep: returns f(sweep) -> premultiplied linear colour, and the alpha. Everything but the sweep is worked out once"""
    b = (m > .5).astype(np.uint8); d = cv2.distanceTransform(b, cv2.DIST_L2, 5); h = np.sqrt(np.clip(1 - (1 - np.clip(d / depth, 0, 1)) ** 2, 0, 1)) * depth * .8
    h = cv2.GaussianBlur(h, (0, 0), 1.0); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * nz, -gy * nz; small = lambda x: cv2.resize(x.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    key = np.clip(-.52 * nx - .62 * ny + .58 * nz, 0, 1) ** 3; rim = np.clip(.7 * nx + .5 * ny + .3 * nz, 0, 1) ** 4; gold, wine = np.array((.95, .60, .20), np.float32), np.array((.42, .10, .04), np.float32) * .8
    still = (small((.05 + 1.05 * key) * m)[..., None] * gold + small(rim * m)[..., None] * wine) * gain; lit = small(nz * m)[..., None] * gold * .55 * gain
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / H; u = X - Y * .35
    return lambda sweep: still + lit * np.exp(-((u - sweep * 1.9) / .16) ** 2)[..., None], small(m)

def emblem():
    from art2d import U, visvavajra, ring, circ, sym, outline, polar, tr, star, fit_ring, HOLINESS, DES, MANI, TIB
    k = sym([(.30, -.40), (.46, .40)]); g = [outline(k, .035), tr(visvavajra(.62, .22), 0, .0), ring(.70, .725), ring(.95, .975)]
    g.append(fit_ring(HOLINESS, DES, .785, .890, 180 - 14, 152)); g.append(fit_ring(MANI * 3, TIB, .748, .926, 180 + 14, 152, inward=True)); g += [tr(star(8, .055, .022), s * .84, 0) for s in (1, -1)]
    return U(g)

_c = {}
def title_card(sweep):
    if 't' not in _c: _c['t'] = gild(mask([text(TITLE, 'UnifrakturMaguntia-Book.ttf', 190, 612)]), 9), gild(mask([text('PANDORIC', 'IMFeENsc28P.ttf', 64, 400, 34)]), 4, .9)
    (a, aa), (b, ba) = _c['t']; return a(sweep) + b(sweep), np.maximum(aa, ba)
def end_card(sweep):
    if 'e' not in _c:
        L, y = [], 700
        for s in LORE:
            if s is None: y += 18; continue
            L.append(text(s, 'IMFeENrm28P.ttf', 46, y)); y += 54
        la = cv2.resize(mask(L), (W, H), interpolation=cv2.INTER_AREA)
        _c['e'] = gild(mask([shape(emblem(), 178, W / 2, 262)]), 4), gild(mask([text(TITLE, 'UnifrakturMaguntia-Book.ttf', 104, 588)]), 6), la[..., None] * np.array((.62, .50, .34), np.float32), la
    (a, aa), (b, ba), l, la = _c['e']; return a(sweep) + b(sweep), np.maximum(aa, ba), l, la
