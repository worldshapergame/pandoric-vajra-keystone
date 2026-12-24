"""Floor: the prayer circle drawn as a sand mandala (radii 1.2 .. 6)."""
from art2d import *

def polar_fret(r, h, n):
    g = []
    f = fret(0, 1, 1, 1)
    for p in polys(f):
        c = np.array(p.exterior.coords)
        for i in range(n):
            a = 2 * PI * (i + c[:, 0]) / n; q = r + h * c[:, 1]
            g.append(Polygon(np.c_[q * np.cos(a), q * np.sin(a)]).buffer(0))
    return U(g)

def floor_art():
    L = []; G = 'floorgold'; h = .008
    def add(g, m=G, z=h, b=.0025, z0=0): L.append((g, z0, z, b, m))
    add(ring(1.44, 1.47)); add(polar_fret(1.49, .13, 60)); add(ring(1.64, 1.67))
    # four coloured quarters of the court, scrollwork laid over the sand
    q = sector(1.72, 2.40, -42, 42)
    s = scrollfill(q.intersection(box(0, 0, 9, 9)), .17, .03, .010, 11, .02, 60)
    s = U([s, sc(s, 1, -1)])
    for k, col in enumerate(('sandw', 'sandy', 'sandr', 'sandg')):
        add(rot(q.buffer(-.012), 90 * k - 90), col, .003, 0); add(rot(s, 90 * k - 90), G, .010, z0=.003)
    add(polar(outline(q.buffer(.006), .014), 4))
    add(polar(tr(vajra(.62, .20), 0, 2.06), 4, 45))
    add(ring(2.44, 2.47))
    # lotus ring
    p = tr(ogee(.62, .58), 0, 2.50); n = 26
    under = polar(p, n, 180 / n).difference(polar(p.buffer(.012), n))
    add(outline(polar(p, 1), .0).__class__() if False else polar(outline(p, .022), n)); add(polar(tr(ogee(.40, .36), 0, 2.53), n), 'sandr', .004, 0)
    add(polar(outline(tr(ogee(.40, .36), 0, 2.53), .010), n), G, .009); add(outline(under, .012))
    # inscription ring
    add(ring(3.14, 3.17)); add(ring(3.175, 3.435), 'sandb', .003, 0); add(script_band(3.305, .22, 3), G, .010, z0=.003); add(ring(3.44, 3.47))
    # the prayer circle: thirty-six figures with raised arms, robes touching like petals
    add(polar(tr(orans(.62), 0, 3.52), 36)); add(polar(tr(star(5, .045, .018), 0, 3.80), 36, 5))
    add(polar(tr(outline(circ(.075), .012), 0, 4.015), 36))
    add(ring(4.20, 4.23)); add(ring(4.235, 4.485), 'sandg', .003, 0)
    add(polar(tr(rot(vajra(.42, .15), 90), 0, 4.36), 56), G, .010, z0=.003); add(ring(4.49, 4.52))
    # flames, then the starry heavens
    add(polar(tr(flame(.26, .52), 0, 4.55), 72)); add(polar(tr(flame(.16, .30), 0, 4.55), 72, 2.5), 'sandr', .005, .001)
    add(ring(5.16, 5.18))
    rnd = random.Random(4); st = []
    for i in range(150):
        a, r = rnd.random() * 2 * PI, rnd.uniform(5.25, 6.6); z = rnd.choice((.03, .04, .055, .08))
        st.append(tr(star(rnd.choice((5, 5, 8)), z, z * .4, rnd.random()), r * math.cos(a), r * math.sin(a)))
    add(U(st)); add(ring(5.68, 5.69)); add(ring(6.18, 6.195)); add(ring(6.68, 6.72))
    return L

def base_art():
    """inside floor of the cube: lotus court around the beehive"""
    L = [(box(-.80, -.80, .80, .80), -.02, 0, .002, 'lacquer')]
    L += [(ring(.565, .585), 0, .012, .003, 'gold'), (polar(outline(tr(ogee(.15, .16), 0, .592), .010), 24), 0, .010, .002, 'gold'), (polar(tr(ogee(.07, .08), 0, .605), 24), 0, .009, .002, 'silver')]
    c = box(.40, .40, .785, .785).difference(circ(.775))
    L += [(polar(scrollfill(c, .10, .02, .005, 2, .01, 20), 4), 0, .009, .002, 'gold'), (outline(box(-.795, -.795, .795, .795), .012), 0, .010, .002, 'gold')]
    return L
