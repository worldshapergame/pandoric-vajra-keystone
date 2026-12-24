"""Soundtrack, synthesised from nothing but numpy: drone, organ, wordless voices, temple bell, singing bowls and the machine itself.
Every mechanical sound is timed from film.state(), so a tick is heard when that tooth, tier or leaf really arrives.
python3 scripts/sound.py out.wav [stem_dir]"""
import sys, os, math
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
SR = 48000; N = int(film.TOTAL * SR); C, S = film.CUE, film.S; R = np.random.default_rng(1830)
NOTE = {n: i for i, n in enumerate(('C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))}
def hz(s): return 440 * 2 ** ((NOTE[s[:-1]] + 12 * (int(s[-1]) + 1) - 69) / 12)
def bus(): return np.zeros((N, 2), np.float32)
def put(b, t, x, g=1.0, pan=0.0):
    i = int(t * SR); j = max(0, -i); x = x[j:]; i += j; n = min(len(x), N - i)
    if n > 0: a = (pan + 1) * math.pi / 4; b[i:i + n, 0] += x[:n] * g * math.cos(a) * 1.414; b[i:i + n, 1] += x[:n] * g * math.sin(a) * 1.414
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(n, a, r): e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.sin(np.linspace(0, math.pi / 2, a)) ** 2; e[n - r:] *= np.cos(np.linspace(0, math.pi / 2, r)) ** 2; return e
def curve(fn, k=200):
    """sample a function of film time at k Hz and stretch it to audio rate"""
    t = np.arange(0, film.TOTAL + 1 / k, 1 / k); return np.interp(np.arange(N) / SR, t, [fn(min(x, film.RENDER_LEN - 1e-4)) for x in t]).astype(np.float32)

# ------------------------------------------------------------------ struck metal
def modal(fr, dec, amp, dur, strike=.0008):
    t = np.arange(int(dur * SR)) / SR; x = np.zeros_like(t)
    for f, d, a in zip(fr, dec, amp):
        if f < 18000: x += a * np.exp(-t / d) * np.sin(2 * math.pi * f * t + R.uniform(0, .6))
    return x * np.minimum(1, t / strike)
def bell(f, dur=11, bright=1.0):
    """cast temple bell: hum, prime, minor tierce, quint, nominal and a cloud of high partials, every mode slightly doubled so it beats"""
    P = [(.5, 1.0, .75), (1, .62, .9), (1.19, .42, .62), (1.51, .30, .30), (2.0, .34, .62), (2.52, .18, .30), (2.66, .16, .22), (3.01, .14, .26), (4.03, .10, .20), (5.2, .07, .13), (6.7, .045, .09), (8.4, .03, .06)]
    fr, de, am = [], [], []
    for r, d, a in P:
        for k in (-1, 1): fr.append(f * r + k * (.16 + .11 * r)); de.append(dur * .42 * d); am.append(a * .5 * (bright if r > 2 else 1))
    x = modal(fr, de, am, dur, .004); n = int(.03 * SR); x[:n] += .22 * bright * bp(R.standard_normal(n), 500, 3500) * np.exp(-np.arange(n) / (SR * .006)); return x * env(len(x), .001, 1.5) * .55
def bowl(f, dur=9, soft=1.0):
    P = [(1, 1, 1), (2.71, .5, .42), (5.12, .26, .17), (8.03, .13, .06)]; fr, de, am = [], [], []
    for r, d, a in P:
        for k in (-1, 1): fr.append(f * r + k * (.35 + .25 * r)); de.append(dur * .38 * d); am.append(a * .5 * (soft if r > 1 else 1))
    return modal(fr, de, am, dur, .006) * env(int(dur * SR), .004, 1.2) * .5
def click(size=1.0, bright=1.0, ring=1.0, seed=0):
    """a small steel part arriving: contact noise, a handful of stiff plate modes, a little body"""
    q = np.random.default_rng(seed + 77); n = 9; fr = np.sort(q.uniform(1100, 7600, n)) / size ** .6; de = q.uniform(.008, .045, n) * ring * size ** .4; am = q.uniform(.25, 1, n) * np.linspace(1, .35, n) * bright
    bf = np.array((172, 263, 418, 655)) * q.uniform(.94, 1.06, 4) / size ** .8; x = modal(list(fr) + list(bf), list(de) + [.05 * size, .045 * size, .035 * size, .03], list(am) + [.9, .8, .6, .5], .7 * max(1, size), .0003)
    k = int(.012 * SR); x[:k] += 1.6 * bright * hp(q.standard_normal(k), 1800) * np.exp(-np.arange(k) / (SR * .0016)); return x * .22
def thud(size=1.0, seed=0):
    """bronze leaf meeting stone"""
    q = np.random.default_rng(seed + 5); d = 1.6; t = np.arange(int(d * SR)) / SR; f = 47 / size + 34 * np.exp(-t / .035); x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / .24) * 1.1
    x += .5 * lp(q.standard_normal(len(t)), 260) * 4 * np.exp(-t / .07); x += .30 * modal([143, 211, 337, 489, 742, 1180, 1710], [.34, .30, .26, .2, .16, .09, .06], [.9, .8, .7, .5, .4, .25, .15], d)
    return x * np.minimum(1, t / .002) * .5
def noise(n): return R.standard_normal(n).astype(np.float32)

# ------------------------------------------------------------------ sustained voices
def organ(f, dur, a=2.0, r=2.4, bright=.5):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros((n, 2))
    for h, g in ((.5, .55), (1, 1), (2, .62), (3, .46 * bright * 2), (4, .36 * bright * 2), (6, .17 * bright * 2), (8, .09 * bright * 2)):
        for c in (0, 1): p = R.uniform(0, 6.28); d = R.uniform(-.0011, .0011); x[:, c] += g * np.sin(2 * math.pi * f * h * (1 + d) * t + p + .25 * np.sin(2 * math.pi * R.uniform(.07, .16) * t + p))
    return x * env(n, a, r)[:, None] * .16
def saw(f0):
    p = np.cumsum(f0) / SR; d = f0 / SR; u = p % 1.0; x = 2 * u - 1; m = u < d; v = u[m] / d[m]; x[m] -= v + v - v * v - 1; m = u > 1 - d; v = (u[m] - 1) / d[m]; x[m] -= v * v + v + v + 1; return x
VOWEL = dict(oo=((300, 60, 1), (780, 80, .22), (2350, 140, .012), (3100, 180, .006)), ah=((680, 85, 1), (1090, 95, .55), (2520, 140, .13), (3300, 190, .07)), oh=((430, 70, 1), (800, 85, .42), (2450, 140, .03), (3200, 180, .015)))
def formant(x, v):
    y = np.zeros_like(x)
    for f, w, g in VOWEL[v]:
        r = math.exp(-math.pi * w / SR); th = 2 * math.pi * f / SR; y += g * lfilter([(1 - r * r) * .5, 0, -(1 - r * r) * .5], [1, -2 * r * math.cos(th), r * r], x)
    return y
def choir(f, dur, a=2.0, r=2.5, vowels=('oo', 'oo'), n=3, vib=.0045):
    """n singers on one pitch, each with their own drift, vibrato and place in the room; the vowel opens from the first to the second"""
    m = int(dur * SR); t = np.arange(m) / SR; o = np.zeros((m, 2)); w = np.clip(t / max(dur * .6, .1), 0, 1); w = w * w * (3 - 2 * w)
    for i in range(n):
        dr = gaussian_filter1d(R.standard_normal(int(dur * 20) + 8), 9); dr = np.interp(t * 20, np.arange(len(dr)), dr / (dr.std() + 1e-9)); f0 = f * (1 + R.uniform(-.0035, .0035) + .0022 * dr + vib * np.minimum(1, t / 1.6) * np.sin(2 * math.pi * R.uniform(4.6, 5.5) * t + R.uniform(0, 6)))
        s = lp(saw(f0), 2600, 1) + .02 * R.standard_normal(m); y = formant(s, vowels[0]); y = y if vowels[1] == vowels[0] else y * (1 - w) + formant(s, vowels[1]) * w
        g = env(m, a * R.uniform(.8, 1.2), r * R.uniform(.7, 1)); pn = (R.uniform(-.8, .8) + 1) * math.pi / 4; j = int(R.uniform(0, .02) * SR); y = np.roll(y * g, j); o[:, 0] += y * math.cos(pn); o[:, 1] += y * math.sin(pn)
    return o * .55 / math.sqrt(n)
def chant(f, dur, a=1.6, r=2.2):
    """very low throat voice: a subharmonic buzz under a slowly moving overtone"""
    m = int(dur * SR); t = np.arange(m) / SR; o = np.zeros((m, 2))
    for i in range(3):
        f0 = f * (1 + R.uniform(-.004, .004) + .003 * np.sin(2 * math.pi * R.uniform(.2, .5) * t + i)); s = saw(f0) * (1 + .35 * np.sin(np.pi * np.cumsum(f0) / SR)); y = formant(lp(s, 1800, 1), 'oh') + .6 * lp(s, 190)
        k = .5 + .5 * np.sin(2 * math.pi * t / R.uniform(5, 8) + i * 2); y += .5 * k * bp(s, f * 7.6, f * 8.4) + .5 * (1 - k) * bp(s, f * 5.6, f * 6.4); y *= env(m, a, r); c = (-.5, 0, .5)[i]; o[:, 0] += y * (1 - c) * .5; o[:, 1] += y * (1 + c) * .5
    return o * .5
def lay(b, t, x, g=1.0):
    i = int(t * SR); n = min(len(x), N - i); b[i:i + n] += (x[:n] * g).astype(np.float32)

# ------------------------------------------------------------------ the score (D, minor and phrygian; major only when the stone opens)
def score():
    m, v, b = bus(), bus(), bus(); T = film.TOTAL
    t = np.arange(N) / SR; sub = np.zeros(N)                                      # ground: D0+D1 with slow beating, always there
    for f, g in ((hz('D1'), 1), (hz('D1') * 1.0035, .8), (hz('D2'), .55), (hz('D2') * .9972, .5), (hz('A2') * 1.001, .16), (hz('D3') * 1.0012, .12)): sub += g * np.sin(2 * math.pi * f * t + R.uniform(0, 6))
    lev = np.interp(t, (0, .4, 4, 8, 19, 23, 32, 40, 58, 63.4, 65.0, 66, 69, 72, 82, 86, 92, T - .2, T), (0, .25, .8, .9, .75, .7, .85, .9, .95, .75, .35, .9, 1.15, .9, .8, .6, .42, 0, 0))
    m += (sub * lev * .11)[:, None].astype(np.float32); air = lp(bp(noise(N), 90, 700, 1), 900, 1) * lev * (.6 + .4 * np.sin(2 * math.pi * t / 11)); m[:, 0] += .05 * air; m[:, 1] += .05 * np.roll(air, 1733)
    O = [(4.2, 9.4, 'D2 A2', .55, .3), (7.6, 17.2, 'D2 A2 D3 F3', .55, .35), (15.4, 20.8, 'D2 Bb2 Eb3', .55, .4), (20.95, 24.4, 'D2 A2', .35, .25), (23.0, 29.2, 'D2 A2 C3 F3', .5, .4), (28.0, 33.6, 'D2 Bb2 D3 G3', .55, .45),
         (32.2, 36.8, 'D2 A2 Eb3 G3', .62, .5), (35.8, 41.2, 'D2 Bb2 F3 D4', .68, .5), (39.6, 47.0, 'D2 C3 E3 A3', .55, .45), (45.6, 53.2, 'D2 A2 F3 A3 C4', .55, .4), (52.0, 55.8, 'D2 Bb2 F3 Bb3', .6, .45),
         (54.8, 58.9, 'D2 C3 G3 C4', .66, .5), (57.6, 63.9, 'D2 A2 Eb3 Bb3', .66, .6), (65.6, 72.4, 'D2 A2 D3 F#3 A3 D4', .95, .75), (71.0, 75.8, 'D2 Bb2 F3 A3 D4', .7, .5), (74.6, 79.0, 'D2 G2 Bb3 D4', .6, .45), (77.6, 84.6, 'D2 A2 F3 A3', .55, .35), (83.0, 91.5, 'D2 A2', .35, .2)]
    for a, z, ns, g, br in O:
        for q in ns.split(): lay(m, a, organ(hz(q), z - a, min(2.2, (z - a) * .4) if a != 65.6 else 3.2, min(2.4, (z - a) * .4), br), g * (.42 if q[-1] in '34' else .62))
    V = [(8.6, 16.8, 'D3 A3', ('oo', 'oo'), .30), (11.0, 17.0, 'F3', ('oo', 'oh'), .26), (16.0, 20.6, 'Eb3 Bb3', ('oo', 'oh'), .32), (28.4, 33.0, 'G3 D4', ('oo', 'oh'), .26), (33.2, 41.0, 'D3 G3', ('oo', 'oh'), .30), (36.0, 41.0, 'Bb3 D4', ('oh', 'ah'), .26),
         (40.2, 46.8, 'E3 A3 E4', ('oo', 'oh'), .26), (46.6, 53.0, 'F3 A3 C4', ('oo', 'ah'), .28), (52.8, 56.0, 'F3 Bb3', ('oh', 'oh'), .30), (55.0, 58.6, 'G3 C4 E4', ('oh', 'ah'), .30), (58.0, 63.6, 'Eb3 Bb3 A3', ('oo', 'oh'), .32),
         (65.7, 72.2, 'D3 F#3 A3 D4 F#4', ('oo', 'ah'), .62), (67.0, 72.4, 'A4 E5', ('oo', 'ah'), .26), (71.2, 77.4, 'Bb3 D4 F4', ('ah', 'oh'), .34), (76.2, 84.0, 'A3 D4 F4', ('oh', 'oo'), .26), (84.0, 92.8, 'D3 A3', ('oo', 'oo'), .20)]
    for a, z, ns, vw, g in V:
        for q in ns.split(): lay(v, a, choir(hz(q), z - a, 3.0 if a in (65.7, 67.0) else min(2.2, (z - a) * .38), min(2.6, (z - a) * .4), vw, 4 if a == 65.7 else 3), g)
    for a, z, g in ((4.6, 9.0, .42), (22.9, 28.8, .30), (37.6, 46.4, .40), (57.8, 63.4, .42), (65.6, 71.6, .55), (77.6, 84.0, .34), (86.0, 93.0, .26)): lay(v, a, chant(hz('D2') if a != 57.8 else hz('Eb2'), z - a), g)
    for a, f, g, p in ((.9, 'D3', .55, -.1), (4.55, 'D2', .7, 0), (8.1, 'A2', .45, .2), (16.05, 'Eb3', .34, -.2), (28.5, 'D3', .42, .1), (40.05, 'A2', .40, -.2), (58.05, 'D2', .55, 0), (65.55, 'D2', .85, 0), (74.55, 'D3', .5, .1), (82.0, 'D2', .7, 0), (88.6, 'D3', .36, -.1)): put(b, a, bell(hz(f), 12 if f[-1] == '2' else 9, .8), g, p)
    for a, f, g, p in ((2.6, 'A4', .22, .4), (6.3, 'D5', .16, -.4), (12.0, 'F4', .22, .35), (18.0, 'Bb4', .18, -.3), (20.97, 'D4', .40, 0), (24.6, 'A4', .16, .4), (30.4, 'G4', .20, -.35), (43.0, 'E5', .16, .4), (63.6, 'A5', .20, 0), (64.5, 'D6', .12, .1), (68.4, 'F#5', .20, -.4), (69.6, 'A5', .16, .4), (72.6, 'D5', .20, .3), (79.0, 'F4', .24, -.3), (85.2, 'D4', .34, .2), (91.0, 'A3', .26, -.2)): put(b, a, bowl(hz(f), 9), g, p)
    return m, v, b

# ------------------------------------------------------------------ the machine
def crossings(fn, step, a, b, k=480):
    t = np.arange(a, b, 1 / k); q = np.floor(np.array([fn(x) for x in t]) / step + 1e-6); i = np.nonzero(np.diff(q))[0]; return t[i + 1]
def speed(fn, k=200):
    """how fast a part is moving, smoothed at the control rate"""
    t = np.arange(0, film.TOTAL + 1 / k, 1 / k); c = np.array([fn(min(x, film.RENDER_LEN - 1e-4)) for x in t]); return np.interp(np.arange(N) / SR, t, np.abs(gaussian_filter1d(np.gradient(c) * k, 5))).astype(np.float32)
def machine():
    b, ev = bus(), []
    def hit(t, x, g, p=0, name=None):
        put(b, t, x, g, p)
        if name: ev.append((round(float(t), 3), name))
    st = film.state; near = lambda t: 1.0 if S['key'] <= t < S['faces'] else .42 if t < S['gimbal'] else .22     # how close the camera is to the gears
    w = speed(lambda t: st(t)['turn'] if S['orbit'] <= t < S['sun'] else 0); w[:int(S['orbit'] * SR) + 4800] = np.minimum(w[:int(S['orbit'] * SR) + 4800], 5); w[int(S['sun'] * SR) - 4800:] = 0    # the block turning on its stone bed
    q = lp(noise(N), 150) * np.sqrt(np.clip(w / 45, 0, 1)); b[:, 0] += .22 * q; b[:, 1] += .22 * np.roll(q, 500)
    # keystone: scrape in, stop, click; then four latches turn
    a, z = C['key'], C['click']; n = int((z - a) * SR); q = bp(noise(n), 700, 3800) * (.6 + .4 * np.sin(np.arange(n) / SR * 2 * math.pi * 37)); vv = np.abs(np.gradient([st(a + i / 200)['key'] for i in range(int((z - a) * 200) + 1)])); q *= np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(vv)), vv / vv.max()) ** .8; put(b, a, q, .10)
    hit(z, click(1.9, 1.0, 1.8, 1), 1.5, 0, 'keystone click'); hit(z + .012, thud(.62, 1), .75); hit(z + .10, click(.8, .8, 1, 2), .34)
    for i in range(7): hit(C['latch'] + .10 + .115 * i, click(.55, .8, .7, 20 + i), .22 + .02 * i, .25, 'latch ratchet' if i == 0 else None)
    hit(C['latch'] + 1.0, click(1.3, .9, 1.4, 31), .85, .35, 'latch home'); hit(C['latch'] + 1.03, click(1.2, .9, 1.4, 32), .55, -.35)
    # gears: one tick for every tooth of the 60-tooth ring, a finer patter from the pinions, a whir that follows the speed
    tk = crossings(lambda t: st(t)['gear'], 6.0, C['gear0'], C['gear1'] + .05)
    for i, t in enumerate(tk): hit(t, click(.95 if i % 5 else 1.35, .75, 1.0, 40 + i % 5), (.42 if i % 5 else .62) * near(t), .3 if i % 2 else .12, 'ring tooth' if i == 0 else None)
    for i, t in enumerate(crossings(lambda t: st(t)['gear'], 2.0, C['gear0'], C['gear1'])): hit(t, click(.40, .6, .5, 60 + i % 7), .17 * near(t), -.25 + .5 * (i % 2))
    lid = lambda t: st(t)['lidgear'] - st(t)['gear']
    for i, t in enumerate(crossings(lid, 6.0, S['lotus'] - 1, C['fade'] + .5)): hit(t, click(.7, .55, .8, 80 + i % 5), (.20 if t < S['hive'] else .09) * (.3 if C['lock'] - 2 < t < C['lock'] + 5 else 1), .1 - .2 * (i % 2))
    g = np.clip(speed(lambda t: st(t)['gear']) / 13, 0, 1.2); t = np.arange(N) / SR; mod = 1 + .5 * np.sin(2 * math.pi * np.cumsum(g * 24) / SR); clos = np.interp(t, (S['key'], S['gears'], S['faces'] - .1, S['faces'] + .1, S['shell'] + 1), (.8, 1, 1, .45, .3))
    q = (bp(noise(N), 340, 1250, 1) * .11 + bp(noise(N), 2300, 5200, 1) * .035 + .05 * np.sin(2 * math.pi * np.cumsum(92 * (.35 + .65 * g)) / SR) + .025 * np.sin(2 * math.pi * np.cumsum(231 * (.35 + .65 * g)) / SR)) * g * mod * clos; b[:, 0] += .62 * q; b[:, 1] += .62 * np.roll(q, 311)
    # four walls: pins release, hinges groan, the leaf lands
    for i, a in enumerate(C['fold']):
        p = (-.1, -.55, .55, .1)[i]; hit(a, click(1.6, .8, 1.3, 100 + i), .55, p, f'wall {i + 1} released'); n = int(3.3 * SR); f0 = 58 + 6 * i; u = np.linspace(0, 1, n); q = saw(f0 * (1 + .5 * u ** 2) * (1 + .02 * np.sin(u * 60 + i))) * (R.standard_normal(n) * .5 + .6)
        put(b, a + .05, (bp(q, 160, 760, 1) * .5 + bp(noise(n), 60, 320, 1) * .55) * np.sin(math.pi * u ** 1.5) ** 1.4, .15, p); L = a + .86 * C['fold_d']; hit(L, thud(1.15, i), 1.25 - .1 * i, p, f'wall {i + 1} lands'); hit(L + .004, click(2.6, .55, 2.2, 110 + i), .75, p); hit(L + .27, thud(.9, 9 + i), .22, p); hit(L + .27, click(1.6, .5, 1, 120 + i), .2, p)
    # gimbal: each ring sings like a rubbed bowl while it turns, and breathes once per half turn
    for key, f, p in (('r2', hz('D4'), -.45), ('r1', hz('A4'), .45), ('rc', hz('E5'), 0)):
        an = curve(lambda t: st(t)[key]); sp = np.clip(speed(lambda t: st(t)[key]) / 40, 0, 1); lv = np.interp(t, (S['gimbal'] - 2.2, S['gimbal'], S['lotus'], S['lotus'] + 1.5, S['prongs'], C['lock'] - .3, C['lock']), (.2, 1, 1, .34, .26, .5, 0)); am = .55 + .45 * np.cos(np.radians(an) * 2)
        q = (np.sin(2 * math.pi * f * t) + np.sin(2 * math.pi * (f * 1.0021) * t) + .25 * np.sin(2 * math.pi * f * 2.71 * t)) * .5 * am + bp(noise(N), 260, 900, 1) * .9 * am ** 2; q *= sp * lv; pn = (p + 1) * math.pi / 4; b[:, 0] += .052 * q * math.cos(pn); b[:, 1] += .052 * q * math.sin(pn)
    hit(C['spin0'], click(1.5, .8, 1.6, 130), .4, 0, 'gimbal freed')
    # iris, petals, tiers, prongs
    n = int(1.7 * SR); u = np.linspace(0, 1, n); put(b, C['iris'], bp(noise(n), 1500, 6500, 1) * np.sin(math.pi * u) ** 1.5 * (.5 + .5 * np.sin(2 * math.pi * 26 * u * 1.7) ** 2), .085)
    for i in range(8): hit(C['iris'] + .22 + .16 * i, click(.5, .8, 1.1, 140 + i), .20, .5 * math.sin(i), 'iris blades' if i == 0 else None)
    hit(C['iris'] + 1.68, click(1.0, .9, 1.4, 150), .42, 0, 'iris open')
    for i, f in enumerate(('D5', 'F5', 'A5', 'C6', 'E5', 'G5', 'C6', 'D6')):
        t0 = C['petals'] + .07 * (i % 4 + i // 4 * .5); hit(t0 + .28, click(.7, .8, 1.2, 160 + i), .26, .7 * math.cos(i * .785), 'lotus, outer petals' if i == 0 else None); put(b, C['petals'] + .5 + .21 * i, bowl(hz(f), 5), .13, .7 * math.cos(i * .785)); hit(C['petals'] + .75 + .07 * i + .3, click(.5, .7, 1, 170 + i), .17, .7 * math.sin(i * .785)); hit(t0 + 2.72, click(.9, .6, 1, 180 + i), .15, .7 * math.cos(i * .785))
    rise = lambda t: st(t)['rise']; q = speed(rise); q /= q.max(); b += (bp(noise(N), 110, 620, 1) * q * .13 + .05 * np.sin(2 * math.pi * np.cumsum(50 + 70 * curve(rise)) / SR) * q)[:, None]
    tt = np.linspace(C['rise0'], C['rise1'], 4000); rr = np.array([rise(x) for x in tt])
    for k, f in enumerate(('D4', 'F4', 'G4', 'A4', 'C5', 'D5')):                 # tier k+1 is caught and lifted by the collar of the one inside it
        x = float(tt[np.searchsorted(rr, max(k / 6, .004))]); hit(x, click(1.5 - .1 * k, .8, 1.5, 190 + k), .62, .15 * (-1) ** k, f'tier {k + 1} lifts'); put(b, x, bowl(hz(f), 6), .20, .3 * (-1) ** k)
    hit(C['rise1'] - .25, click(1.9, .8, 1.8, 199), .55, 0, 'tower seated')
    for i in range(4): hit(C['prong'] + .22 + .05 * i, click(1.2, .8, 1.4, 200 + i), .36, (-.6, .6, -.3, .3)[i], 'prongs unfold' if i == 0 else None); hit(C['prong'] + 2.55 + .04 * i, click(1.5, .7, 1.6, 210 + i), .34, (-.6, .6, -.3, .3)[i])
    n = int(2.9 * SR); u = np.linspace(0, 1, n); put(b, C['prong'], bp(noise(n), 170, 800, 1) * np.sin(math.pi * u) ** 2, .16)
    for i, x in enumerate(crossings(lambda t: st(t)['curl'], .055, C['curl'], C['clasp'])): hit(x, click(.6, .8, .8, 220 + i % 6), .17 + .010 * i, .4 * (-1) ** i, 'ratchet draws the prongs in' if i == 0 else None)
    hit(C['clasp'] - .1, click(1.7, .9, 1.8, 230), .95, 0, 'tips meet'); hit(C['clasp'] - .1, bowl(hz('Bb4'), 6), .16)
    # core: rings lock, the inner cube opens
    hit(C['lock'], thud(1.35, 40), 1.35, 0, 'gimbal locks'); hit(C['lock'], click(2.4, .8, 2.4, 240), .9); hit(C['lock'] + .16, click(1.4, .8, 1.6, 241), .4)
    for i in range(8): hit(C['part'] + .06 * i, click(.8, .8, 1.4, 250 + i), .22, .6 * math.cos(i * 2.4), 'inner cube parts' if i == 0 else None)
    n = int(3.0 * SR); u = np.linspace(0, 1, n); put(b, C['part'], bp(noise(n), 90, 420, 1) * np.sin(math.pi * u ** .8) ** 2, .26)
    # gates
    for i, x in enumerate(crossings(lambda t: st(t)['gate'], .05, C['gate'], C['gate1'])): hit(x, click(.75, .7, .9, 260 + i % 6), .15, .6 * math.cos(i * 1.57), 'gates rise' if i == 0 else None)
    for i in range(4): hit(C['gate1'] - .22 + .055 * i, click(1.8, .7, 1.8, 270 + i), .50, (-.5, .5, -.5, .5)[i], 'gates stand' if i == 0 else None)
    hit(C['gate1'] - .2, thud(1.0, 50), .55); hit(C['fade'], click(2.2, .6, 2.2, 280), .32, 0, 'light withdrawn'); return b, sorted(ev)

def shimmer():
    """the stone: a rising cloud of high bowls and one slow breath of brightness"""
    b = bus(); a, z = C['glow'], S['palace'] + 1.5; n = int((z - a) * SR); t = np.arange(n) / SR; e = np.interp(t, (0, 3.2, 4.8, z - a), (0, 1, .8, 0)) ** 2
    for f in ('D5', 'F#5', 'A5', 'D6', 'E6', 'A6'):
        for c in (0, 1): b[int(a * SR):int(a * SR) + n, c] += (np.sin(2 * math.pi * hz(f) * (1 + R.uniform(-.0015, .0015)) * t + R.uniform(0, 6)) * (.6 + .4 * np.sin(2 * math.pi * R.uniform(.3, 1.3) * t + R.uniform(0, 6))) * e * .016).astype(np.float32)
    for c in (0, 1): b[int(a * SR):int(a * SR) + n, c] += (hp(R.standard_normal(n), 3500) * e * .006).astype(np.float32)
    r = int(1.9 * SR); x = np.sum([bell(hz(f), 2.2)[:r][::-1] for f in ('D4', 'A4')], 0) * np.linspace(0, 1, r) ** 1.5; put(b, C['lock'] - 1.9, x, .20); return b          # reversed bell draws breath before the lock
def hall(rt=(5.2, 3.8, 1.7), pre=.028):
    n = int(6 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for c in (0, 1):
        w = R.standard_normal(n)
        for (lo, hi), r in zip(((60, 380), (380, 2600), (2600, 9500)), rt): ir[:, c] += bp(w, lo, hi, 1) * 10 ** (-3 * t / r) * (.8 if hi > 5000 else 1)
        ir[:, c] *= np.minimum(1, t / .05)
        for k in range(7): j = int(R.uniform(.008, .07) * SR); ir[j, c] += R.choice((-1, 1)) * 6 * (1 - j / SR / .09)
    ir = np.vstack([np.zeros((int(pre * SR), 2)), ir]); return ir / np.sqrt((ir ** 2).sum(0))
def wet(x, ir): return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)

if __name__ == '__main__':
    ir = hall(); m, v, b = score(); k, ev = machine(); sh = shimmer()
    duck = np.ones(N, np.float32); tt = np.arange(N) / SR
    for c, d in ((C['click'], .45), (C['lock'], .35)): duck *= 1 - d * np.exp(-np.maximum(tt - c, 0) / .5) * (tt >= c - .02)
    bed = np.interp(tt, (0, 4, 9, 16, 19.3, 20.4, 28, 33, 40, 52, 58, 63.2, 65.0, 65.6, 68.8, 71.5, 75, 82, 86, film.TOTAL), (.55, .62, .60, .56, .42, .34, .40, .56, .56, .60, .72, .62, .26, .6, 1.42, 1.08, .72, .60, .62, .60)) * duck      # the score makes room for the machine, and is only ever loud once
    bed = bed[:, None].astype(np.float32); stems = dict(music=(m * .62 + wet(m, ir) * .22) * bed, voices=(v * 1.25 + wet(v, ir) * 1.5) * bed, bells=b * .34 + wet(b, ir) * .26, machine=k * .85 + wet(k, ir) * .20, shimmer=sh * .8 + wet(sh, ir) * 1.1)
    x = sum(stems.values()); x = np.stack([hp(x[:, c], 26) for c in (0, 1)], 1); fade = np.interp(tt, (0, .3, film.TOTAL - 2.2, film.TOTAL - .1), (0, 1, 1, 0)) ** 1.5; x *= fade[:, None]
    rms = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9); g = 10 ** ((-20.0 - rms(x)) / 20); x = np.tanh(x * g * 1.15) / 1.15; pk = np.abs(x).max(); x = x * min(1, .84 / pk)
    wavfile.write(sys.argv[1], SR, (x * 32767 * 65536).astype(np.int32)); print('peak %.2f dBFS, rms %.1f dBFS' % (20 * np.log10(np.abs(x).max()), rms(x)))
    if len(sys.argv) > 2:
        for n, s in stems.items(): wavfile.write(f'{sys.argv[2]}/{n}.wav', SR, np.clip(s * g * 32767, -32767, 32767).astype(np.int16))
        open(f'{sys.argv[2]}/events.txt', 'w').write('\n'.join('%7.3f  %s' % e for e in ev))
    small = lambda q: np.stack([hp(q[:, c], 220, 4) for c in (0, 1)], 1); y = {n: small(s * g) for n, s in stems.items()}; print('above 220 Hz, what a phone speaker can play:')
    for n, (a, z) in list(film.SHOTS.items()) + [('end', (film.RENDER_LEN, film.TOTAL))]: q = slice(int(a * SR), int(z * SR)); print('%-7s mix %6.1f  ' % (n, rms(small(x[q]))) + '  '.join('%s %6.1f' % (s, rms(v[q])) for s, v in y.items()))
