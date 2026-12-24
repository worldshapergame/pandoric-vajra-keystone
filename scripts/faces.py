"""Artwork for each part, as layers: (geometry, z0, z1, chamfer, material)."""
from art2d import *

# ---- dimensions shared with the 3D build (cube half side = 1)
P = .79                      # panel half width
MOD, N_RING, N_PIN = .024, 60, 12
R_RING, R_PIN = N_RING * MOD / 2, N_PIN * MOD / 2      # .72 / .144 -> ratio 5:1
C_PIN = (R_RING + R_PIN) / math.sqrt(2)                # pinion centre on the diagonal
R_MED = .562                 # rotating medallion radius
WELL = .752                  # clearance well for the ring gear


def wells():
    return U([circ(WELL, n=200)] + [circ(R_PIN + MOD + .010, sx * C_PIN, sy * C_PIN) for sx in (1, -1) for sy in (1, -1)])

def spandrel():
    """fixed plate left between the gear wells and the square panel edge"""
    sq = box(-P, -P, P, P)
    plate = sq.difference(wells().buffer(.004))
    trim = outline(plate, .011)
    dots = U([circ(.0065, sx * (P - .021), y, 10).union(circ(.0065, y, sx * (P - .021), 10)) for sx in (1, -1) for y in np.linspace(-.76, .76, 77)]).intersection(plate.buffer(-.014))
    return [(plate, -.07, .0, .004, 'wood'), (trim, .0, .010, .003, 'gold'), (dots, .0, .007, .002, 'silver')]

def ring_gear():
    g = gear(N_RING, MOD).difference(circ(R_MED + .010, n=200))
    band = [(g, -.056, -.012, .003, 'gold')]
    band.append((ring(R_MED + .016, R_MED + .024), -.012, .004, .003, 'gold'))
    band.append((ring(.672, .682), -.012, .004, .003, 'gold'))
    band.append((ring(R_MED + .027, .669), -.012, -.008, .0, 'lacquer'))
    band.append((script_band(.629, .076, 2), -.008, .004, .0025, 'gold'))
    return band

def lid_ring():
    g = gear(N_RING, MOD).difference(circ(.632, n=200))
    return [(g, -.056, -.012, .003, 'gold'), (ring(.637, .643), -.012, .002, .002, 'gold'), (ring(.682, .690), -.012, .002, .002, 'gold'), (ring(.644, .681), -.012, -.008, 0, 'lacquer'), (fit_ring(MANI * 30, TIB, .6445, .6805, 90, 360), -.008, .001, .0015, 'gold')]

def pinion():
    g = gear(N_PIN, MOD, bore=.018)
    win = polar(sector(.050, .092, -22, 22, 10).buffer(-.004), 6, 0)
    return [(g.difference(win), -.056, -.008, .003, 'silver'), (ring(.020, .042, 40), -.008, .008, .004, 'gold'), (ring(.098, .108, 60), -.008, .001, .002, 'gold')]


# ================================================================ medallions (r < .562)
def rim(mat='gold'):
    return [(ring(R_MED - .014, R_MED), 0, .012, .004, mat), (beads(R_MED - .026, 120, .0075), 0, .009, .003, 'silver')]

def med_sun():
    """A. Nauvoo sunstone opened as a lotus mandala (the face itself is sculpted in 3D, r<.215)"""
    L = [(circ(R_MED, n=200), -.056, 0, .003, 'lacquer')] + rim()
    big = polar(tr(ogee(.118, .150), 0, .365), 20)
    cut = polar(tr(ogee(.074, .108), 0, .378), 20)
    vein = polar(tr(ogee(.026, .070), 0, .385), 20)
    rays = polar(tr(flame(.070, .185), 0, .335), 20, 9).difference(big.buffer(.006))
    L += [(rays, 0, .010, .003, 'silver'), (big.difference(cut), 0, .020, .004, 'gold'), (vein, 0, .014, .003, 'gold')]
    L += [(ring(.338, .356), 0, .024, .004, 'gold'), (beads(.347, 60, .0065), .024, .030, .002, 'silver')]
    sm = polar(tr(ogee(.082, .098), 0, .236), 16)
    L += [(ring(.222, .336), 0, .006, .002, 'enamel'), (outline(sm, .010), .006, .018, .003, 'gold'), (polar(tr(ogee(.034, .052), 0, .246), 16), .006, .016, .003, 'silver')]
    tiny = polar(tr(star(5, .013, .0055), 0, .312), 16, 11.25)
    L += [(tiny, .006, .014, .001, 'gold'), (ring(.206, .232), 0, .030, .006, 'gold')]
    return L

def med_hive():
    """B. Beehive as stupa: skep coils = dome tiers, harmika above, bees as attendants"""
    disc = circ(R_MED - .036, n=200)
    L = [(circ(R_MED, n=200), -.056, 0, .003, 'wood')] + rim()
    coils, y = [], -.235
    widths = [.250, .262, .262, .250, .226, .190, .138]
    for w in widths:
        coils.append(box(-w + .018, y + .005, w - .018, y + .043).buffer(.018, quad_segs=5)); y += .0455
    door = sym(bez([(.058, -.26), (.062, -.16), (.05, -.12), (0, -.095)], 10))
    dome = U(coils)
    twist = U([stroke([(x, yy), (x + .022, yy + .030)], .0045) for k, yy in enumerate(np.arange(-.232, .08, .0455)) for x in np.arange(-.25, .25, .026)]).intersection(dome.buffer(-.010))
    dome_c = dome.difference(door.buffer(.004)).difference(twist)
    har = box(-.062, y + .002, .062, y + .062); y2 = y + .066
    eyes = U([tr(sc(eye(.052), 1, .8), sx * .031, y + .034) for sx in (1, -1)])
    spire = U([box(-.050 + i * .0033, y2 + i * .0125, .050 - i * .0033, y2 + i * .0125 + .009) for i in range(13)])
    y3 = y2 + 13 * .0125 + .004
    moon = tr(circ(.032, 0, .030).difference(circ(.033, 0, .045)), 0, y3 - .004); sun = circ(.018, 0, y3 + .034)
    fin = tr(ogee(.018, .030), 0, y3 + .052)
    plinth = U([box(-.30 - i * .028, -.262 - i * .024, .30 + i * .028, -.243 - i * .024) for i in range(3)])
    pet = U([tr(rot(ogee(.056, .070, .5), 180), x, -.316) for x in np.arange(-.33, .34, .066)])
    body = U([dome, har, spire, moon, sun, fin, plinth, pet]).buffer(.010)
    hexes = []
    s = .034
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, yy = s * 1.732 * (i + .5 * (j % 2)), s * 1.5 * j
            if x * x + yy * yy < .5 ** 2: hexes.append(tr(ngon(6, s * .93, PI / 2).difference(ngon(6, s * .72, PI / 2)), x, yy))
    halo = ring(.300, .312).union(ring(.330, .336))
    halo = tr(halo, 0, .03)
    bees = U([tr(rot(bee(.20), -sx * 28), sx * .375, .10) for sx in (1, -1)] + [tr(rot(bee(.14), -sx * 55), sx * .285, .335) for sx in (1, -1)])
    rays = polar(tr(sym([(.012, 0), (.002, .15)]), 0, .345), 36, 5)
    rays = tr(rays, 0, .03).intersection(box(-1, -.02, 1, 1)).intersection(disc.buffer(-.012)).difference(bees.buffer(.012))
    field = U(hexes).intersection(disc.buffer(-.006)).difference(U([body.buffer(.008), tr(circ(.34), 0, .03), bees.buffer(.014), rays.buffer(.004)]))
    L += [(tr(circ(.299), 0, .03).difference(body), 0, .004, .0, 'lacquer'), (halo.difference(body), 0, .012, .003, 'gold'), (field, 0, .007, .002, 'gold'), (rays, 0, .010, .002, 'silver'), (bees, 0, .016, .003, 'gold')]
    L += [(dome_c, 0, .030, .006, 'gold'), (outline(door, .009), 0, .036, .003, 'silver'), (har.difference(eyes), 0, .030, .003, 'silver'), (spire, 0, .026, .003, 'gold'), (U([moon, fin]), 0, .024, .003, 'silver'), (sun, 0, .028, .004, 'gold'), (plinth, 0, .026, .004, 'gold'), (outline(pet, .010), 0, .022, .003, 'silver'), (pet.buffer(-.018), 0, .016, .003, 'gold')]
    return L

def palace(a, w):
    """mandala palace wall: square of half-side a with four T-gates"""
    s = box(-a, -a, a, a)
    g = U([box(-a * .30, a - w, a * .30, a + a * .16), box(-a * .44, a + a * .16, a * .44, a + a * .28)])
    s = s.union(polar(g, 4))
    return outline(s, w)

def med_palace():
    """C. Four-gate palace drawn with compass and square; the eye sits where they cross"""
    disc = circ(R_MED - .036, n=200)
    L = [(circ(R_MED, n=200), -.056, 0, .003, 'lacquer')] + rim()
    wall = palace(.300, .016); wall2 = palace(.258, .008)
    cs = tr(compass(.54, 62, .070), 0, .015); sq = tr(square(.42, .105), 0, -.085)
    cs_top = cs.difference(U([sq.buffer(.005)]).intersection(box(0, -1, 1, 1)))   # woven: over on one leg, under on the other
    sq_top = sq.difference(cs.buffer(.005).intersection(box(-1, -1, 0, 1)))
    both = U([cs, sq])
    ey = tr(eye(.115), 0, -.035); glory = tr(polar(tr(sym([(.004, 0), (.0008, .05)]), 0, .072), 24), 0, -.035)
    inner = box(-.25, -.25, .25, .25).difference(U([both.buffer(.010), tr(circ(.132), 0, -.035)]))
    out = disc.difference(U([box(-.300, -.300, .300, .300), palace(.300, .016)]).convex_hull.intersection(U([box(-.31, -.31, .31, .31), box(-.14, -.39, .14, .39), box(-.39, -.14, .39, .14)]))).buffer(-.008)
    q = out.intersection(Polygon([(0, 0), (.8, 0), (.8, .8)])).buffer(-.003)
    f = scrollfill(q, .058, .012, .004, 7, .008, 60)
    f = U([f, A.affine_transform(f, [0, 1, 1, 0, 0, 0])]); f = polar(f, 4)
    fi = scrollfill(inner.intersection(box(0, -1, 1, 1)), .050, .011, .004, 3, .008, 60)
    ring8 = polar(tr(star(5, .020, .008), 0, .505), 8, 22.5)
    f = f.difference(ring8.buffer(.008))
    L += [(f, 0, .009, .002, 'gold'), (U([fi, mirx(fi)]).difference(both.buffer(.008)), 0, .008, .002, 'gold'), (wall, 0, .022, .004, 'gold'), (wall2.difference(both.buffer(.008)), 0, .014, .002, 'silver'), (ring8, 0, .016, .003, 'silver')]
    L += [(cs_top, 0, .036, .005, 'silver'), (sq_top, 0, .030, .005, 'gold'), (ey, 0, .028, .003, 'gold'), (glory.difference(both.buffer(.005)), 0, .014, .001, 'gold')]
    return L

def med_circle():
    """D. Prayer circle as dharma wheel: sixteen figures, eight vajra spokes, knot at the hub"""
    L = [(circ(R_MED, n=200), -.056, 0, .003, 'enamel')] + rim()
    veil = polar(tr(rot(sector(0, .052, 200, 340, 14), 0), 0, .533), 32).intersection(circ(.53))
    veil = outline(veil, .008).union(polar(tr(rot(sector(0, .022, 200, 340, 10), 0), 0, .533), 32).intersection(circ(.53)))
    L += [(veil, 0, .010, .002, 'silver')]
    figs = polar(tr(orans(.122), 0, .352), 16)
    L += [(ring(.336, .350), 0, .020, .004, 'gold'), (figs, 0, .018, .004, 'gold'), (polar(tr(star(5, .0135, .0055), 0, .452), 16, 11.25), 0, .012, .001, 'silver')]
    sp = polar(tr(vajra(.200, .064), 0, .226), 8)
    L += [(ring(.322, .331), 0, .014, .003, 'silver'), (sp, 0, .022, .004, 'gold')]
    gap = polar(tr(ogee(.070, .100), 0, .205), 8, 22.5)
    L += [(outline(gap, .008), 0, .014, .002, 'silver'), (gap.buffer(-.018), 0, .010, .002, 'gold')]
    L += [(ring(.108, .124), 0, .024, .004, 'gold'), (circ(.108), 0, .006, .0, 'lacquer'), (endless_knot(.205, .10), .006, .024, .003, 'gold')]
    return L


# ================================================================ frame
def rinceau(x0, x1, y0, y1, seed=1):
    """running vine: a sine stem with a tendril curled inside every half wave"""
    h = y1 - y0; m = (y0 + y1) / 2; n = max(1, round((x1 - x0) / (h * .86))); lam = (x1 - x0) / n; A_ = h * .455
    xs = np.linspace(x0, x1, n * 14 + 1)
    g = [LineString([(x, m + A_ * math.copysign(abs(math.sin(PI * (x - x0) / lam)) ** .75, math.sin(PI * (x - x0) / lam))) for x in xs]).buffer(h * .036, quad_segs=3)]
    r = min(lam * .5, h * .5) * .86
    for i in range(n):
        up = 1 if i % 2 == 0 else -1; cx = x0 + (i + .5) * lam
        g.append(tr(scroll(r, up, PI, 1.55, .20, .12), cx, m - up * h * .055))
        for s in (1, -1):
            g.append(tr(rot(ogee(h * .15, h * .27, .4, 5), (0 if up < 0 else 180) + s * 34), cx + s * lam * .40, m + (-up) * h * .20))
    return U(g).intersection(box(x0, y0, x1, y1))

def beam_strip(x0, x1, w, seed=5, center=None):
    """filigree strip along x, y from 0..w"""
    r = box(x0, .012, x1, w - .012)
    edge = U([box(x0, .006, x1, .016), box(x0, w - .016, x1, w - .006)])
    h = (w - .052)
    hole = box(-center, 0, center, w) if center else Polygon()
    half = box(max(.004, (center or 0) + .010), .024, x1 - .004, w - .024)
    f = rinceau(half.bounds[0], x1 - .004, .022, w - .022)
    return [(U([f, mirx(f)]), 0, .008, .002, 'gold'), (edge.difference(hole), 0, .010, .003, 'silver')]

def keystone(h=.20):
    k = sym([(.050, 0), (.084, h)])
    e = outline(k, .009)
    v = tr(visvavajra(.105, .040), 0, h * .53)
    return [(k, -.05, 0, .004, 'gold'), (e, 0, .010, .003, 'silver'), (v, 0, .012, .003, 'silver')]

def latch():
    """quarter-turn catch: half a vajra on a pin"""
    b = U([box(-.060, -.012, .012, .012).buffer(.004), circ(.028), tr(rot(ogee(.050, .050), 90), -.052, 0)])
    return [(b, 0, .016, .005, 'gold'), (circ(.015, n=24), .016, .026, .004, 'silver')]


# ================================================================ lotus lid
R_HOLE, R_TIP, R_BOSS = .55, .235, .232      # R_HOLE: inradius of the octagon of petal hinges
def petal_top():
    """gold ogee petal, local frame: hinge on y=0, tip toward +y (cube centre)"""
    l = R_HOLE - R_TIP - .006
    o = ogee(.452, l, .97)
    veins = U([stroke(bez([(s * .012 * k, .02), (s * .050 * k, l * .3), (s * .045 * k, l * .62), (s * .006 * k, l * .90)], 8), .0045) for k in (1, 2, 3) for s in (1, -1)])
    eyel = tr(orans(.125), 0, .075)
    f = scrollfill(o.buffer(-.022).difference(tr(circ(.080), 0, .135)).intersection(box(0, 0, 1, 1)), .034, .008, .003, 9, .006, 40)
    return [(o, -.012, 0, .003, 'gold'), (outline(o.buffer(-.004), .010), 0, .010, .003, 'gold'), (o.buffer(-.016), 0, .0025, 0, 'lacquer'), (U([f, mirx(f)]), .0025, .009, .002, 'gold'), (outline(tr(circ(.074), 0, .135), .007), .0025, .012, .002, 'silver'), (eyel, .0025, .013, .003, 'silver')], [(outline(o.buffer(-.006), .008), .012, .016, .0015, 'silver'), (veins, .012, .0155, .001, 'silver')]

def petal_low():
    l = R_HOLE - R_TIP - .006
    o = ogee(.452, l, .97)
    i = [outline(sc(o, k, k, (0, 0)), .0065) for k in (.80, .60, .40)]
    return [(o, -.010, 0, .002, 'silver'), (o.buffer(-.012), 0, .002, 0, 'enamel'), (U(i), .002, .007, .002, 'silver'), (tr(star(5, .022, .009), 0, .055), .002, .010, .002, 'gold')], [(U(i), .010, .0135, .001, 'gold')]

def boss_top(ap=.105):
    """fixed face of the crown boss around the iris aperture"""
    L = [(ring(ap, R_BOSS), 0, .010, .004, 'gold')]
    L += [(polar(tr(ogee(.050, .070), 0, ap + .016), 16).intersection(ring(ap + .01, R_BOSS - .02)), .010, .020, .004, 'silver'), (ring(R_BOSS - .018, R_BOSS - .004), .010, .022, .004, 'gold'), (beads(R_BOSS - .026, 48, .005), .010, .018, .002, 'gold'), (ring(ap, ap + .012), .010, .024, .004, 'gold')]
    return L

def iris_blade(ra=.108, ro=.200, span=118):
    rp = (ra + ro) / 2
    b = sector(ra, ro, 0, span, 30).union(circ((ro - ra) / 2, rp, 0, 24))
    return tr(b, -rp, 0), rp          # pivot at origin


# ================================================================ inner cube, gates
def octant_face(a):
    """quarter of the inner cube face, corner of the cube at (a,a); stepped square crosses"""
    q = box(.004, .004, a, a)
    s = [outline(box(k * a, k * a, a - .012, a - .012), .010) for k in (.10,)]
    cr = U([outline(box(-.1, .30 * a, .30 * a, .70 * a), .011), outline(box(.30 * a, -.1, .70 * a, .30 * a), .011), outline(box(-.1, -.1, .30 * a, .30 * a), .011)]).intersection(q)
    d = tr(star(8, .15 * a, .065 * a), .66 * a, .66 * a)
    fl = scrollfill(q.buffer(-.016).difference(U([cr.buffer(.006), d.buffer(.008), box(0, 0, .31 * a, .72 * a), box(0, 0, .72 * a, .31 * a)])), .035, .008, .003, 4, .005, 40)
    return [(q, 0, .004, .001, 'enamel'), (outline(q, .009), .004, .013, .003, 'gold'), (cr, .004, .012, .003, 'silver'), (d, .004, .013, .003, 'gold'), (fl, .004, .010, .002, 'silver')]

def gate():
    """torana: temple front whose veil has parted; stands on y=0, height .84"""
    g = U([box(-.52, 0, .52, .05), box(-.46, .05, -.30, .50), box(.30, .05, .46, .50), box(-.54, .50, .54, .56), box(-.46, .56, .46, .62), box(-.36, .62, .36, .67)])
    arch = sym(bez([(.300, .05), (.300, .28), (.22, .42), (0, .482)], 14))
    g = g.difference(arch.buffer(0))
    wheel = tr(U([ring(.060, .078, 50), polar(box(-.006, 0, .006, .065), 8), circ(.020)]), 0, .755)
    tru = U([tr(rot(conch_trumpet(.30), 24), .235, .735), mirx(tr(rot(conch_trumpet(.30), 24), .235, .735))])
    top = U([wheel, tru, box(-.40, .665, .40, .682)])
    pil = U([tr(vajra(.36, .115), sx * .38, .275) for sx in (1, -1)])
    veil = U([Polygon(bez([(sx * .296, .06), (sx * .20, .16), (sx * .225, .30), (sx * .02, .468), (sx * .16, .43), (sx * .27, .37), (sx * .296, .30)], 12)) for sx in (1, -1)]).intersection(arch.buffer(.004))
    folds = U([stroke(bez([(sx * (.29 - .016 * k), .08 + .03 * k), (sx * (.225 - .010 * k), .20), (sx * (.24 - .022 * k), .30), (sx * (.10 - .02 * k), .440)], 10), .0055) for sx in (1, -1) for k in range(3)]).intersection(veil)
    marks = U([tr(sc(square(.07, .16), 1), -.205, .150).difference(Polygon()), tr(compass(.075, 60, .12), .205, .175)])
    txt = tr(text_line(HOLINESS, DES, .052, track=.006), 0, .512)
    fr = tr(fret(-.44, .44, .045, 17), 0, .568)
    steps = tr(fret(-.50, .50, .036, 20), 0, .007)
    return dict(plate=[(g, 0, .028, .004, 'gold'), (top, 0, .028, .005, 'gold'), (veil, .006, .020, .002, 'lacquer')],
                front=[(outline(g, .010), .028, .038, .003, 'gold'), (pil, .028, .042, .004, 'silver'), (txt, .028, .036, .002, 'silver'), (fr, .028, .035, .002, 'silver'), (steps, .028, .034, .002, 'silver'), (folds, .020, .027, .002, 'gold')])

def panel_inside(col):
    """inner face of a side panel: a quarter of the palace court (seen once the shell lies open)"""
    sq = box(-P + .01, -P + .01, P - .01, P - .01)
    L = [(outline(sq, .018), 0, .010, .003, 'gold'), (sq.buffer(-.018), 0, .003, 0, col)]
    t = Polygon([(-.60, -.76), (.60, -.76), (.30, -.05), (-.30, -.05)])
    L += [(U([outline(sq.buffer(-.04), .008)]), .003, .010, .002, 'silver')]
    side = box(.565, -.72, .735, .72)
    f = tr(rot(rinceau(0, .705, -.072, .072), 90), .65, 0); f = U([f, sc(f, 1, -1)]); L += [(U([f, mirx(f)]), .003, .010, .002, 'gold'), (U([outline(side, .007), mirx(outline(side, .007))]), .003, .010, .002, 'gold')]
    low = polar(tr(ogee(.10, .15), 0, .20), 12)
    under = scrollfill(box(.03, .02, .53, .70), .11, .02, .008, 31, .012, 60)
    L += [(U([under, mirx(under)]), .003, .008, .002, 'gold')]
    c = tr(U([low.difference(polar(tr(ogee(.06, .10), 0, .215), 12)), ring(.17, .185), visvavajra(.30, .11)]), 0, -.42)
    L += [(c, .003, .013, .003, 'gold')]
    return L
