"""2D ornament toolkit: every engraved motif is built here as real polygons (shapely),
later extruded into chamfered relief by meshkit.py. Units: cube half-side = 1.0."""
import math, os, random
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity as A
from shapely.strtree import STRtree

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts')
PI = math.pi
U = unary_union


# ---------------------------------------------------------------- primitives
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    out = []
    for h in getattr(g, 'geoms', []): out += polys(h)
    return out

def circ(r, x=0, y=0, n=96): return Point(x, y).buffer(r, quad_segs=max(2, n // 4))
def ring(r0, r1, n=160): return circ(r1, n=n).difference(circ(r0, n=n))
def rot(g, deg, o=(0, 0)): return A.rotate(g, deg, origin=o)
def tr(g, x, y): return A.translate(g, x, y)
def sc(g, sx, sy=None, o=(0, 0)): return A.scale(g, sx, sx if sy is None else sy, origin=o)
def mirx(g): return A.scale(g, -1, 1, origin=(0, 0))
def polar(g, n, phase=0.0): return U([rot(g, phase + 360.0 * i / n) for i in range(n)])
def stroke(p, w, cap=1): return LineString(p).buffer(w / 2, cap_style=cap, quad_segs=5)
def outline(g, w): return g.difference(g.buffer(-w, join_style=2))
def ngon(n, r, ph=0): return Polygon([(r * math.cos(ph + 2 * PI * i / n), r * math.sin(ph + 2 * PI * i / n)) for i in range(n)])
def star(n, R, r, ph=PI / 2):
    return Polygon([((R if i % 2 == 0 else r) * math.cos(ph + PI * i / n), (R if i % 2 == 0 else r) * math.sin(ph + PI * i / n)) for i in range(2 * n)])

def sector(r0, r1, a0, a1, n=40):
    t = np.radians(np.linspace(a0, a1, n))
    o = [(r1 * math.cos(x), r1 * math.sin(x)) for x in t]
    i = [(r0 * math.cos(x), r0 * math.sin(x)) for x in t[::-1]]
    return Polygon(o + i)

def bez(p, n=16):
    """piecewise cubic bezier through control points [p0,c,c,p1,c,c,p2...]"""
    out = []
    for k in range(0, len(p) - 1, 3):
        a, b, c, d = [np.array(q, float) for q in p[k:k + 4]]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d))
    out.append(tuple(map(float, p[-1])))
    return out

def sym(half):
    """closed shape from the right-hand half outline (bottom to top)"""
    return Polygon(half + [(-x, y) for x, y in half[::-1]]).buffer(0)

def ogee(w, l, base=.62, n=14):
    """lotus petal pointing +y, base on y=0"""
    h = w / 2
    return sym(bez([(h * base, 0), (h * 1.05, .10 * l), (h * 1.12, .42 * l), (h * .62, .66 * l),
                    (h * .30, .82 * l), (h * .10, .88 * l), (0, l)], n))

def flame(w, l, n=12):
    p = bez([(w * .3, 0), (w * .75, .25 * l), (w * .1, .45 * l), (w * .28, .62 * l), (w * .42, .78 * l), (w * .02, .85 * l), (w * .18, l)], n)
    q = bez([(w * .18, l), (-w * .32, .85 * l), (-w * .02, .72 * l), (-w * .22, .55 * l), (-w * .45, .35 * l), (-w * .1, .2 * l), (-w * .3, 0)], n)
    return Polygon(p + q).buffer(0)

def beads(r, n, rb): return U([circ(rb, r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), 16) for i in range(n)])


# ---------------------------------------------------------------- filigree
def scroll(rho, chir=1, a0=0.0, turns=1.5, w0=.24, w1=.12, n=64):
    """one arabesque tendril filling a disc of radius rho"""
    t = np.linspace(0, 1, n)
    r = rho * (.80 - .62 * t ** .9)
    a = a0 + chir * 2 * PI * turns * t
    parts = []
    x, y = r * np.cos(a), r * np.sin(a)
    w = rho * (w0 * (1 - t) + w1 * t)
    for i in range(0, n - 1, 3):
        j = min(i + 4, n)
        parts.append(LineString(list(zip(x[i:j], y[i:j]))).buffer(w[i] / 2, quad_segs=3))
    parts.append(circ(rho * .17, x[-1], y[-1], 16))
    for k, z in ((.02, .40), (.20, .30), (.38, .30), (.56, .30), (.74, .26)):      # acanthus leaves, clipped to the disc
        i = int(k * n * .62)
        d = a[i] + chir * 1.0
        leaf = ogee(rho * .24, rho * z, .4, 5)
        leaf = tr(rot(leaf, math.degrees(d) - 90), x[i], y[i])
        parts.append(leaf)
    return U(parts)

def scrollfill(region, rmax=.09, rmin=.016, gap=.006, seed=1, step=.012, limit=140):
    """pack a region with tendrils: greedy largest-empty-circle packing"""
    rnd = random.Random(seed)
    out = []
    for poly in polys(region):
        x0, y0, x1, y1 = poly.bounds
        xs, ys = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
        P = np.c_[xs.ravel(), ys.ravel()]
        b = poly.boundary
        import shapely
        pt = shapely.points(P)
        ins = shapely.contains(poly, pt)
        P, pt = P[ins], pt[ins]
        if not len(P): continue
        d = shapely.distance(pt, b)
        for _ in range(limit):
            i = int(np.argmax(np.minimum(d, rmax) + 1e-5 * np.arange(len(d)) / len(d)))
            r = min(d[i], rmax)
            if r < rmin: break
            c = P[i]
            out.append(tr(scroll(r - gap, rnd.choice((-1, 1)), rnd.random() * 6.28), *c))
            d = np.minimum(d, np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r)
        for _ in range(limit):                             # seed pearls in what is left
            i = int(np.argmax(d)); r = d[i] - gap * 1.3
            if r < .0035: break
            c = P[i]; r = min(r, rmin * .6)
            out.append(circ(r, c[0], c[1], 12))
            d = np.minimum(d, np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r - gap)
    return U(out) if out else Polygon()

def fret(x0, x1, h, n):
    """stepped key fret (mandala wall / temple cornice) along x, height h"""
    w = (x1 - x0) / n
    t = h * .17
    g = []
    for i in range(n):
        u = x0 + i * w
        s = LineString([(u + .06 * w, h * .1), (u + .06 * w, h * .9), (u + .80 * w, h * .9), (u + .80 * w, h * .34), (u + .40 * w, h * .34), (u + .40 * w, h * .62)])
        g.append(s.buffer(t / 2, cap_style=3, join_style=2))
    return U(g)


# ---------------------------------------------------------------- lettering
_fonts = {}
def _font(name):
    if name not in _fonts:
        import uharfbuzz as hb
        from fontTools.ttLib import TTFont
        path = os.path.join(FONTS, name)
        _fonts[name] = (hb.Font(hb.Face(hb.Blob.from_file_path(path))), TTFont(path))
    return _fonts[name]

def _flat(contour_ops):
    rings, cur = [], []
    for op, a in contour_ops:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            pts = list(a)
            p0 = cur[-1] if cur else None
            on = pts[-1]; off = pts[:-1]
            seq = []
            for i, q in enumerate(off):
                e = on if i == len(off) - 1 else ((q[0] + off[i + 1][0]) / 2, (q[1] + off[i + 1][1]) / 2)
                seq.append((q, e))
            for q, e in seq:
                for t in (1 / 6, 1 / 3, .5, 2 / 3, 5 / 6, 1):
                    cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * q[0] + t * t * e[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * q[1] + t * t * e[1]))
                p0 = e
        elif op == 'curveTo':
            cur += bez([cur[-1]] + list(a), 9)[1:]
        elif op in ('closePath', 'endPath'):
            if len(cur) > 2: rings.append(cur)
            cur = []
    return rings

def glyphs(text, font, size):
    """shaped lettering, one entry per written cluster (a base with all its stacked letters and vowel signs): (geometry at origin, x, advance)"""
    import uharfbuzz as hb
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    hf, tt = _font(font)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(hf, buf)
    gs, order = tt.getGlyphSet(), tt.getGlyphOrder()
    k = size / tt['head'].unitsPerEm
    out, x, last = [], 0, None
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = DecomposingRecordingPen(gs); gs[order[info.codepoint]].draw(pen)
        g = Polygon()
        for r in _flat(pen.value):
            p = Polygon(r).buffer(0)
            g = g.symmetric_difference(p)                  # even-odd: counters become holes
        g = A.affine_transform(g, [k, 0, 0, k, pos.x_offset * k, pos.y_offset * k])
        if info.cluster == last: g0, x0, w0 = out[-1]; out[-1] = (U([g0, tr(g, x * k - x0, 0)]), x0, w0 + pos.x_advance * k)       # signs never leave their letter
        else: out.append((g, x * k, pos.x_advance * k))
        last = info.cluster
        x += pos.x_advance
    return out, x * k

def text_line(text, font, size, center=True, track=0.0):
    gl, w = glyphs(text, font, size)
    w += track * len(gl)
    return U([tr(g, x + i * track - (w / 2 if center else 0), 0) for i, (g, x, _) in enumerate(gl)])

def text_ring(text, font, size, r, a0=90.0, span=360.0, inward=False):
    """clusters evenly fitted on a circle from angle a0: clockwise with heads outward, or counter-clockwise with heads toward the centre"""
    gl, w = glyphs(text, font, size); q = -1 if inward else 1
    out = []
    for g, x, adv in gl:
        if g.is_empty: continue
        a = a0 - q * span * (x + adv / 2) / w
        out.append(tr(rot(tr(g, -adv / 2, 0), a - 90 * q), r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
    return U(out)

def fit_ring(text, font, r0, r1, a0=90.0, span=360.0, inward=False):
    """lettering scaled and centred so every stacked letter stays between two rings"""
    y0, y1 = text_line(text, font, 1.0).bounds[1::2]; s = (r1 - r0) / (y1 - y0); r = r1 + y0 * s if inward else r0 - y0 * s
    assert math.radians(span) * r / glyphs(text, font, s)[1] < 1.75, 'letters would be spread too thin to read: repeat the text'
    return text_ring(text, font, s, r, a0, span, inward)

DES, TIB = 'NotoSansDeseret-Regular.ttf', 'NotoSerifTibetan-Bold.ttf'
HOLINESS = '\U00010410\U00010404\U00010422\U00010406\U00010424\U00010407\U0001041D \U00010413\U00010405 \U0001041C \U00010422\U00010403\U00010421\U00010414'
MANI = '\u0F00\u0F0B\u0F58\u0F0B\u0F4E\u0F72\u0F0B\u0F54\u0F51\u0FA8\u0F7A\u0F0B\u0F67\u0F71\u0F74\u0F83\u0F0B'
OMAHHUM = '\u0F68\u0F7C\u0F7E\u0F0B\u0F68\u0F71\u0F7F\u0F0B\u0F67\u0F71\u0F74\u0F83'

def script_band(rm, h, rep=2):
    """Deseret inscription (as on the 1860 gold coin) alternating with the six-syllable mantra"""
    seg = 360.0 / (2 * rep); parts = []
    for i in range(rep):
        a = 90 + seg / 2 - i * 2 * seg
        parts.append(fit_ring(HOLINESS, DES, rm - h * .36, rm + h * .36, a - 3, seg - 9))
        parts.append(fit_ring(MANI * 3, TIB, rm - h * .48, rm + h * .48, a - seg - 4, seg - 8))
        for k in (0, 1):
            b = math.radians(a - k * seg)
            parts.append(tr(star(8, h * .30, h * .13), rm * math.cos(b), rm * math.sin(b)))
    return U(parts)


# ---------------------------------------------------------------- gears
def gear(N, m, pa=22.5, root=1.22, add=1.0, bore=0.0, backlash=.04, n=5):
    """external involute gear outline, a tooth centred on +x"""
    rp = N * m / 2; rb = rp * math.cos(math.radians(pa)); ra = rp + add * m; rr = rp - root * m
    inv = lambda r: math.sqrt(max((r / rb) ** 2 - 1, 0)) - math.atan(math.sqrt(max((r / rb) ** 2 - 1, 0)))
    half = PI / (2 * N) - backlash * m / rp / 2 + inv(rp)
    r0 = max(rb, rr)
    rs = np.linspace(r0, ra, n)
    pts = []
    for i in range(N):
        c = 2 * PI * i / N
        lo = [(rr, c - half - .0)] if rr < r0 else []
        up = [(r, c - (half - inv(r))) for r in rs]
        dn = [(r, c + (half - inv(r))) for r in rs[::-1]]
        hi = [(rr, c + half + .0)] if rr < r0 else []
        pts += lo + up + dn + hi
    g = Polygon([(r * math.cos(a), r * math.sin(a)) for r, a in pts]).buffer(0)
    return g.difference(circ(bore)) if bore else g


# ---------------------------------------------------------------- sacred emblems
def vajra(L=1.0, W=.30):
    """dorje silhouette along y, length L; also reads as a keystone cramp"""
    h = L / 2; w = W / 2
    core = [circ(.075 * L, 0, 0, 24)]
    for s in (1, -1):
        core += [box(-.055 * L, s * .075 * L - .012 * L, .055 * L, s * .075 * L + .012 * L), box(-.075 * L, s * .115 * L - .012 * L, .075 * L, s * .115 * L + .012 * L)]
        cen = sym([(p[0], p[1]) for p in bez([(.022 * L, .1 * L), (.012 * L, .2 * L), (.045 * L, .26 * L), (.03 * L, .34 * L), (.018 * L, .40 * L), (.02 * L, .44 * L), (0, h)], 8)])
        side = LineString(bez([(.05 * L, .125 * L), (w * 1.35, .15 * L), (w * 1.25, .30 * L), (w * .72, .36 * L), (w * .45, .40 * L), (w * .3, .42 * L), (.012 * L, .455 * L)], 10)).buffer(.017 * L, quad_segs=3)
        hook = Polygon([(w * .93, .17 * L), (w * 1.35, .13 * L), (w * 1.02, .245 * L)])
        g = U([cen, side, mirx(side), hook, mirx(hook)])
        core.append(sc(g, 1, s))
    return U(core)

def visvavajra(L=1.0, W=.30): return U([vajra(L, W), rot(vajra(L, W), 90), circ(.10 * L)])

def orans(h=1.0):
    """figure with arms raised (prayer circle); body tapers like a lotus bud / flame"""
    head = circ(.105 * h, 0, .80 * h, 20)
    body = sym(bez([(.17 * h, 0), (.15 * h, .2 * h), (.05 * h, .35 * h), (.12 * h, .60 * h), (.13 * h, .66 * h), (.06 * h, .68 * h), (0, .68 * h)], 8))
    arm = stroke(bez([(.09 * h, .60 * h), (.27 * h, .56 * h), (.22 * h, .82 * h), (.27 * h, 1.0 * h)], 8), .07 * h)
    return U([head, body, arm, mirx(arm)])

def endless_knot(s=1.0, w=.085):
    """shrivatsa on a diagonal lattice with over/under breaks"""
    a = [-.36, -.12, .12, .36]
    lines = []
    for i, v in enumerate(a[0:3]):
        v = (-.24, 0, .24)[i]
        lines += [LineString([(-.36, v), (.36, v)]), LineString([(v, -.36), (v, .36)])]
    loops = []
    for v0, v1, x, sgn in ((-.24, 0, .36, 1), (0, .24, -.36, -1)):
        m = (v0 + v1) / 2; r = (v1 - v0) / 2
        t = np.linspace(-PI / 2, PI / 2, 12)
        loops.append(LineString([(x + sgn * r * math.cos(q), m + r * math.sin(q)) for q in t]))
        loops.append(LineString([(m + r * math.sin(q), -x - sgn * r * math.cos(q)) for q in t]))
    end = [LineString([(-.36, -.24), (-.44, -.24), (-.44, -.44), (-.24, -.44), (-.24, -.36)]), LineString([(.36, .24), (.44, .24), (.44, .44), (.24, .44), (.24, .36)])]
    g = U([l.buffer(w / 2, quad_segs=3) for l in lines + loops + end])
    gaps = []
    for i, x in enumerate((-.24, 0, .24)):
        for j, y in enumerate((-.24, 0, .24)):
            o = 0 if (i + j) % 2 else 1
            for k in (-1, 1):
                d = k * w * .70
                gaps.append(box(x - w * .62, y + d - w * .10, x + w * .62, y + d + w * .10) if o else box(x + d - w * .10, y - w * .62, x + d + w * .10, y + w * .62))
    return sc(rot(g.difference(U(gaps)), 45), s)

def bee(s=1.0):
    body = U([sc(circ(.12, 0, 0, 24), 1, 1.9)]).difference(U([box(-.2, y - .018, .2, y + .018) for y in (-.12, -.04, .04)]))
    head = circ(.075, 0, .28, 16)
    w1 = tr(rot(ogee(.17, .46), -62), .06, .08); w2 = tr(rot(ogee(.13, .32), -100), .06, .02)
    ant = stroke([(.02, .33), (.09, .44)], .02)
    return sc(U([body, head, w1, mirx(w1), w2, mirx(w2), ant, mirx(ant)]), s)

def conch_trumpet(s=1.0):
    """Moroni's trumpet whose bell coils like the dharma conch, blowing toward +x"""
    tube = Polygon([(-.5, -.012), (-.1, -.018), (.12, -.05), (.34, -.15), (.36, .15), (.12, .06), (-.1, .018), (-.5, .012)])
    coil = tr(scroll(.13, 1, .3, 1.7), -.02, 0)
    bell = circ(.035, .345, 0).union(LineString([(.36, -.17), (.36, .17)]).buffer(.018))
    return sc(U([tube.difference(circ(.145, -.02, 0)), coil, ring(.12, .145, 40).buffer(0).__class__(tr(ring(.12, .145, 40), -.02, 0)), bell, circ(.025, -.5, 0)]), s)

def compass(s=1.0, spread=58, w=.05):
    leg = Polygon([(-w * .7, 0), (w * .7, 0), (w * .5, -.82), (0, -1.0), (-w * .5, -.82)])
    l1, l2 = rot(leg, spread / 2), rot(leg, -spread / 2)
    arc = sector(.52, .56, 270 - spread / 2, 270 + spread / 2)
    return tr(sc(U([l1, l2, arc, circ(.10), box(-.035, .06, .035, .20), circ(.05, 0, .22)]), s), 0, .5 * s)

def square(s=1.0, w=.10):
    g = U([box(0, 0, 1, w), box(0, 0, w, 1)])
    ticks = U([box(i * .1 + .1, w * .45, i * .1 + .115, w * 1.1) for i in range(9)] + [box(w * .45, i * .1 + .1, w * 1.1, i * .1 + .115) for i in range(9)])
    return tr(sc(rot(g.difference(ticks), 45), s), 0, -.5 * s)

def eye(s=1.0):
    lid = Polygon(bez([(-.5, 0), (-.25, .30), (.25, .30), (.5, 0), (.25, -.30), (-.25, -.30), (-.5, 0)], 14))
    return sc(U([outline(lid, .055), ring(.09, .155, 40), circ(.05)]), s)
