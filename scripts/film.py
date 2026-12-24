"""Timeline: shots, cameras and the choreography of the mechanism (24 fps)."""
import math
FPS = 24

def ss(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)            # smootherstep
def ramp(t, a, b): return ss((t - a) / (b - a))
def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * u
def soft(u): return .35 * u + .65 * ss(u)                                                # camera move that never quite stops
def spin(t, a, b, w, e=1.6):
    """angle travelled at w deg/s between a and b with eased start and stop"""
    def I(x): x = min(max(x, 0), e); return x - e / PI2 * math.sin(PI2 * x / e) if False else (x ** 3 / e ** 2 - x ** 4 / (2 * e ** 3))
    t = min(max(t, a), b); up = I(t - a) + max(0, min(t, b - e) - (a + e)); dn = 0
    if t > b - e: x = b - t; dn = e / 2 - I(x)
    return w * (up + dn)
PI2 = 2 * math.pi

DUR = [('floor', 4.0), ('title', 4.0), ('orbit', 8.0), ('sun', 3.5), ('key', 3.75), ('gears', 5.25), ('faces', 4.0), ('shell', 7.5), ('gimbal', 6.0),
       ('lotus', 6.5), ('hive', 5.5), ('prongs', 5.5), ('core', 7.0), ('palace', 7.0), ('final', 7.0)]
END_CARD = 11.0
SHOTS, _t = {}, 0.0
for _n, _d in DUR: SHOTS[_n] = (_t, _t + _d); _t += _d
RENDER_LEN = _t; TOTAL = _t + END_CARD
S = {k: v[0] for k, v in SHOTS.items()}
frame = lambda t: int(round(t * FPS))
NF = frame(RENDER_LEN)
def shot_at(f):
    for n, (a, b) in SHOTS.items():
        if frame(a) <= f < frame(b): return n
    return 'final'

# ---- moments that both the picture and the soundtrack use
CUE = dict(key=S['key'] + .55, click=S['key'] + 1.45, latch=S['key'] + 2.05, gear0=S['key'] + 3.0, gear1=S['shell'] + .5, fold=[S['shell'] + .9 + .38 * i for i in range(4)], fold_d=3.9,
           spin0=S['gimbal'] - 2.2, iris=S['lotus'] + .7, petals=S['lotus'] + 2.1, rise0=S['hive'] + .5, rise1=S['hive'] + 5.0, prong=S['prongs'] + .5, curl=S['prongs'] + 2.5, clasp=S['prongs'] + 4.9,
           lock=S['core'] + 2.0, part=S['core'] + 2.35, glow=S['core'] + 1.9, gate=S['palace'] + 1.0, gate1=S['palace'] + 4.0, fade=SHOTS['final'][1] - 2.4)
ORDER = (2, 0, 1, 3)                 # order in which the four walls fall
TURN = 145.0                        # palace face toward the key light; gates end up square to the last camera

def fall(u):
    """a heavy leaf: slow release, faster middle, damped landing with one small settle"""
    u = min(1, max(0, u)); v = ss(u / .86) if u < .86 else 1.0
    return v - (.010 * math.sin((u - .86) / .14 * math.pi) if u > .86 else 0)

def state(t):
    """mechanism parameters at time t"""
    n = shot_at(frame(t)); C = CUE; p = {}
    a, b = SHOTS[n]; u = (t - a) / (b - a)
    p['turn'] = {'floor': 24, 'title': 12 + 9 * u, 'orbit': -38 - 205 * soft(u), 'sun': 0, 'key': 0, 'gears': 180}.get(n, TURN)
    kx = min(1, max(0, (t - C['key']) / (C['click'] - C['key']))); p['key'] = .72 * ss(kx / .8) if kx < .8 else .72 + .28 * ((kx - .8) / .2) ** 2
    p['latch'] = ramp(t, C['latch'], C['latch'] + 1.0)
    p['gear'] = spin(t, C['gear0'], C['gear1'], 90 / (C['gear1'] - C['gear0'] - 1.6))
    p['lidgear'] = p['gear'] + spin(t, S['lotus'] - 1, 999, 7.0)
    f = [0] * 4
    for i, k in enumerate(ORDER): f[k] = fall((t - C['fold'][i]) / C['fold_d'])
    p['fold'] = f
    p['r2'] = 3 + spin(t, C['spin0'], C['lock'], 360 * 2 / (C['lock'] - C['spin0'] - 1.6)); p['r1'] = -spin(t, C['spin0'] + .4, C['lock'] - .1, 180 * 5 / (C['lock'] - C['spin0'] - 2.1))
    p['rc'] = spin(t, C['spin0'] + .8, C['lock'] - .2, 90 * 12 / (C['lock'] - C['spin0'] - 2.6))
    p['iris'] = ramp(t, C['iris'], C['iris'] + 1.7); p['ember'] = 2.6 * ramp(t, C['iris'] - .3, C['iris'] + 1.8) * (.9 + .1 * math.sin(t * 2.3))
    p['petA'] = tuple(ramp(t, C['petals'] + .07 * (i % 4 + i // 4 * .5), C['petals'] + 2.9 + .07 * (i % 4 + i // 4 * .5)) for i in range(8))
    p['petB'] = tuple(ramp(t, C['petals'] + .75 + .07 * i, C['petals'] + 3.6 + .07 * i) for i in range(8))
    p['rise'] = ramp(t, C['rise0'], C['rise1']); p['prong'] = ramp(t, C['prong'], C['prong'] + 2.9); p['curl'] = ramp(t, C['curl'], C['clasp'])
    p['part'] = ramp(t, C['part'], C['part'] + 2.8)
    g = ramp(t, C['glow'], C['glow'] + 3.4); breath = 1 + .07 * math.sin((t - C['glow']) * 1.5)
    p['glow'] = .60 * g * breath; p['rays'] = 1.5 * ramp(t, C['part'] + .5, C['part'] + 3.4) * breath
    p['gate'] = ramp(t, C['gate'], C['gate1'])
    # light levels: key, red fill, silver rim, front strip, top
    dim = 1 - .30 * ramp(t, C['glow'], C['glow'] + 3)
    k = dict(floor=(.75 * ramp(t, .1, 3.0), .6 * ramp(t, .4, 3.2), 1.1 * ramp(t, -.6, 2.2), .3 * ramp(t, 0, 3), .4 * ramp(t, 0, 3)), title=(.8, .7, .8, .5, .7), orbit=(1, 1, 1, .8, .8), sun=(1.0, 1.3, .8, .9, .6), key=(1, 1, 1, 1, .9), gears=(1.1, 1.2, .9, .8, .7), faces=(1, 1.1, 1, .8, .8), prongs=(1.25, 1.15, 1.7, 1.1, 1.0)).get(n, (1.05, .62, 1, .95, .85))
    fo = 1 - ramp(t, C['fade'], SHOTS['final'][1] - .15)
    p['L'] = tuple(x * dim * fo for x in k); p['glow'] *= fo; p['rays'] *= fo; p['studio'] = .8 * (dim if n != 'floor' else .45 * ramp(t, 0, 3.0)) * fo
    return p

def pol(r, az, z): a = math.radians(az); return (r * math.sin(a), -r * math.cos(a), z)

def cam(t):
    """(location, target, lens, fstop, focus point, roll)"""
    n = shot_at(frame(t)); a, b = SHOTS[n]; u = soft((t - a) / (b - a)); L = lambda x, y: lerp(x, y, u)
    if n == 'floor':
        q = L((-1.9, -5.7, .40), (-1.05, -4.9, .80)); return q, L((-1.0, -3.7, .02), (-.30, -2.0, .72)), 38, 2.0, L((-1.05, -4.0, 0), (-.62, -3.1, .0)), 0
    if n == 'title': return L((.10, -1.55, 4.5), (-.10, -1.25, 4.15)), (0, 0, 2.05), 58, 4, (0, -.1, 2.05), 0
    if n == 'orbit': return pol(L(8.0, 6.9), L(-14, 16), L(3.5, 2.75)), (0, 0, L(1.0, 1.02)), L(54, 55), 5.6, pol(1.25, L(-14, 16), 1.2), 0
    if n == 'sun': return L((-1.15, -2.55, 1.62), (.42, -2.35, 1.16)), L((-.20, -1, 1.10), (.03, -1, 1.03)), 56, 2.8, L((-.10, -1.05, 1.08), (.02, -1.06, 1.03)), 0
    if n == 'key':
        v = ramp(t, CUE['latch'] - .55, CUE['latch'] + .75)
        return lerp((-.42, -2.25, 2.12), (.30, -2.15, 1.78), v), lerp((.0, -1, 1.88), (.72, -1, 1.46), v), 72, 4, lerp((0, -1.03, 1.92), (.80, -1.02, 1.42), v), 0
    if n == 'gears': return L((1.02, -1.92, 1.98), (.18, -1.98, 1.72)), L((.60, -.96, 1.60), (.40, -.96, 1.52)), 60, 3.2, L((.60, -.97, 1.62), (.52, -.97, 1.58)), 0
    if n == 'faces': return pol(L(6.0, 5.4), L(-10, 6), L(2.9, 2.5)), (0, 0, 1.03), 50, 5.6, pol(1.2, L(-10, 6), 1.2), 0
    if n == 'shell': return pol(L(6.9, 7.9), L(2, 22), L(1.35, 2.9)), (0, 0, L(1.05, .86)), 42, 5.6, pol(1.1, L(2, 22), 1.0), 0
    if n == 'gimbal': return pol(L(3.55, 2.75), L(-52, -28), L(1.75, 1.28)), (0, 0, L(.94, 1.03)), 46, 2.8, pol(.40, L(-52, -28), 1.05), 0
    if n == 'lotus': return pol(L(2.9, 2.35), L(-24, 10), L(4.0, 4.05)), (0, 0, L(2.0, 2.06)), 48, 4, pol(.30, L(-24, 10), 2.05), 0
    if n == 'hive': return pol(L(5.0, 5.5), L(-42, -26), L(1.45, 2.35)), (0, 0, L(.98, 1.55)), 44, 4, pol(.45, L(-42, -26), L(1.0, 1.7)), 0
    if n == 'prongs':                                                                    # starts near the hinge, gives the arms room to swing, then leans in as the tips meet
        q = (t - a) / (b - a); d = 5.6 + 1.9 * ss(q / .40) - 1.62 * ss((q - .45) / .55); z = L(1.75, 2.75); tz = 1.80 + .34 * ss(q / .5) + .22 * ss((q - .4) / .6)
        return pol(d, L(-64, -36), z), (0, 0, tz), 38, 5.6, pol(1.0, L(-64, -36), 2.1), 0
    if n == 'core': return pol(L(3.5, 2.55), L(-54, -32), L(3.0, 2.72)), (0, 0, L(2.20, 2.19)), 55, 3.2, pol(.20, L(-54, -32), 2.16), 0
    if n == 'palace': return pol(L(7.8, 5.2), L(-62, -35), L(2.5, 8.6)), (0, 0, L(1.45, 1.0)), L(40, 35), 5.6, (0, 0, 1.9), 0
    u = soft(min(1, (t - a) / (b - a) / .78)); L = lambda x, y: lerp(x, y, u)          # comes to rest square to the front gate
    return pol(L(8.4, 7.7), L(-58, -35), L(2.3, 1.55)), (0, 0, L(1.42, 1.52)), 43, 4.0, (0, 0, 1.9), 0
